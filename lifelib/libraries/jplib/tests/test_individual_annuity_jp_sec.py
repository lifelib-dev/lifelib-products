"""In-force tests for Annuity_JP_SEC: the splice, future business, counts, regeneration.

``Annuity_JP_SEC`` is ``Annuity_JP_S`` taught to run in force at a valuation date
(JPLIB-SEC-PLAN.md, milestone M17, after UKLIB-SEC-PLAN.md's and USLIB-SEC-PLAN.md's Phase
1).  It runs on two clocks: ``t`` counts months from the valuation date, the same month for
every model point, and ``duration_mth(t)`` counts the months the policy has been in force,
``duration_mth_init() + t``.  A model point may be a policy already in force at the
valuation date, in its deferral or its payout, one issued at it, or one to be issued after
it, as in ``basiclife/BasicTerm_SE``.  A policy in force opens with seven columns of state
beside its count, each measured at the valuation instant: the annuitant's survival; the
保険料積立金 at the anniversary on or before the valuation date, before its premium, or on
a point past the switch the fund there, ``av_pp(n_y)``, before the loan and the APL are
taken from it; the 自動振替貸付 balance, the 契約者貸付 and the declared dividends
accumulated, each at that anniversary, where a formula reads them; the 基本年金額 struck at
the switch, on a point past it; and the survival at the switch, on a life-form point
inside its guarantee.  Three more columns hold the basis the contract was issued on: the
deferral and payout 予定利率 and the 契約者貸付's rate.

The worked example is not restated here.  On a point issued at the valuation date the two
clocks coincide and the model is ``Annuity_JP_S``, and ``test_model_conventions_jp.py``
asserts that cell by cell on the twins of S's nine new-business points (T1), so every
golden of ``test_individual_annuity_jp.py`` holds on this model with no number copied.  The
conventions also hold the SEC family's other rules: every frame opens at ``t = 0``,
``pols_if`` is the ``BEF_DECR`` count, ``BEF_DECR`` is ``BEF_NB`` plus the month's new
business, new business enters once, and nothing happens before issue.  This module holds
the rest of the plan's tests (its §5) and the product's own facts:

* T2, the splice: an S point restated in force at month ``d``, opened with the state S
  carries into ``d``, continues S's projection from ``d`` on, in every cell of S's and in
  ``result_pols``.  The months straddle the product's events (JPLIB-SEC-PLAN.md §6.9): the
  first months, the first cash value, the second premium and renewal commission; the
  surrender charge run off; the crossover; the last premium and the 払込満了; the lapse at
  0 before the switch; the switch, the instalments after it and the last; the guarantee's
  end on the life form and the mortality cap at ω; the APL engaging and failing; the loan's
  draw, its first year and its cap; the dividends.  The 契約者貸付, a declared dividend, a
  new-business rate above the rate at issue and a partial commutation, each a column that
  ships off on most points, are switched on on every point, and six variants of S's points,
  in a copy of S's table, add the life form with the APL in its payout, a guarantee of five
  years and one of none, the female life form, the dynamic lapse at its cap and five
  instalments off the 税制適格特約.  A seventh, on a pricing table that draws the loan
  whole, read by a pair of models of its own, holds the loan at its cap in the 据置期間.
* T3, future new business: a point issued ``k`` months after the valuation date is S's
  projection ``k`` months on, with zeros before issue and no rate evaluated there.
* D11's R1 and R2, and D3's and D5's chains: on the splice's grid no cell is called at a
  negative month, none on the books reads a month before them, and none reads beyond
  ``t + 1``; on the committed points no recursion runs backward over the frame; the policy
  clock is a closed form; each chain, called cold, runs one cell a month back to
  ``t_entry()``, the count's share in payout from the switch, or by anniversary back to
  ``d_0``, at the longest cover of each payout form; and no cell a chain recurses through
  formats a refusal.
* T4, the count algebra: the count rolls forward through new business and decrements,
  ``result_pols`` is S's report with the new business beside it, multiplying
  ``policy_count`` by 2.5 with every module that ships off switched on multiplies every
  flow and every counted cell by 2.5 and moves no per-policy value, and the checks whose
  tolerances scale with the count close on ten million policies.
* T5, validation: each malformed row of the table is refused as it is read, naming its
  point, by the first rule it breaks, and a label not a whole number below ``2**53``
  naming every label at fault; each assumption table, malformed, holding a value that is
  not a number in its range, or anchors outside the domain of the graduation check's
  Makeham law, is refused before a value of it is read, naming its lines, and a read below
  the mortality table is refused naming the point; each table reads the same with its keys
  written as floats, or its rows in any order; the future horizon is a Reference that bounds
  future business; a point past its cover, one the contract does not issue, a state S would
  have lapsed or capped, a row after every policy has left and a Reference outside its
  domain are refused by the frame, each value one float past a bound, the bounds'
  References refused when not whole; the edges of the interface, of each range ``Data``
  holds, of the graduation check's domain and of each bound are accepted; and so is every
  state ``Annuity_JP_S`` reaches, on each set of inputs on which those states differ, but
  the rows its policies have all left, after the APL's lapse and a commutation of every
  policy, which are refused by name; and the states S's defects take out of range, each
  refused by the first rule it breaks.
* T6, regeneration: the committed ``model_point_table_sec.csv`` is what the generator makes
  of ``Annuity_JP_S`` and its table as they stand.
* Then the product's own facts: the two clocks on the shipped points; the committed rows
  continuing their S points; each opening column and each rate of the basis read rather
  than recomputed, read from S under a pricing table of its own, projected at the shipped
  one and asserted by value, each reader held, and worked by hand where it departs from what
  the tables give (UKLIB-SEC-PLAN.md K14); the anniversary recursions at their edges, at
  the valuation anniversary, at the switch and at the guarantee's end, and the commutation
  at the switch; a guarantee whose annuitant has died paying on; expense inflation on the
  valuation clock; acquisition and the initial commission on new business, renewal
  commission and the premium on the policy clock; the claims' total in S's order; S's own
  defects, kept in both models; the mortality cap, the lives left at the frame's end at a
  best-estimate factor below 1, a NaN that reaches a bound, and each check failing a
  residual that is NaN; the values outside cover; the block; an in-force extract; the
  runner; the docstrings; the shared input tables; the names the product has no use for;
  and what the default grid reaches.
* C4's also: the spec's ``c4_also``, which C4 passes from the C step on, asks the count at
  every timing and the claims at every kind in every month, and the fund at every timing
  of every anniversary, which the full sweep leaves partly unasked (UKLIB-SEC-PLAN.md,
  M15).
* C2, the fingerprint: every committed point computes what the model computed when its E
  step ended, frozen below its test, in a commit of its own, before its C step changes
  anything (USLIB-SEC-PLAN.md §5.4).

SEC month ``t`` is S month ``t + source_mth`` throughout, the direction in which
``jp_sec_support`` takes its ``t_offset``: ``d`` for a point restated at S month ``d``,
``-k`` for one issued ``k`` months on.

**The core grid and the full one** (JPLIB-SEC-PLAN.md J6).  T2 and T3 over every S point
at every month, run by default on a core, chosen so that between them they reach every
branch, every opening-state column, every kind of valuation month and both sides of every
``min`` and ``max`` the full grid reaches, which
``test_the_core_grid_reaches_every_branch`` asserts.  The other cases, and the rules test's
scan of their rows, carry the ``sec_full`` marker and are skipped, with the reason shown,
unless ``JPLIB_SEC_FULL=1`` is set.  So do the tests that project committed rows one at a
time beyond a core of them (:data:`GRIDS`), and the Reference edges beyond a core of every
kind (:func:`_domain_params`).  The other cases are never dropped: one leg of the CI matrix
sets it, and ``JPLIB_SEC_FULL=1 python -m pytest -m sec_full
lifelib/libraries/jplib/tests/test_individual_annuity_jp_sec.py`` runs them alone.

**What the module holds** (JPLIB-SEC-PLAN.md J6).  The splice's models are read for the
class of tests that read them (``TestTheSplice``), first, and closed as it ends, before the
committed model is swept; the cold chains' calls (``TestTheColdChains``), the malformed
tables' model (``TestMalformed``) and the extract's folder (``TestOnTheExtract``) are each
made for the class that reads them and dropped as it ends.  The committed model, swept
once, serves every test before the last two classes.  S as shipped, swept once, is read for
each class that reads it (``s_model``): the splice's every-state test, and
``TestAgainstS``, which holds every other test that reads S and runs after every other
test but ``TestHistory``.  ``TestAgainstS`` releases the committed model's points as it
opens, so that S's sweep never stands beside the committed sweep.  Each splice row is
released once it has been read (``_release``), as ``run_sec.py --block`` releases its
points.  The splice's S points are swept as the cases first need them (``_swept``), so the
default run sweeps only the core's.  Each swept model is frozen out of the collector
(``_freeze``), and a class's fixture releases its models' points as it closes them
(``_release_all``), so that their memory serves the tests after it.

Every test keeps four rules.  Each model is read under a name of its own and closed:
``conftest.individual_annuity`` reads S under its default name, and reading a model under a
name in use renames the open one.  No test writes inside the library tree: every changed
input goes through ``jp_sec_support.temp_inputs`` into a temporary directory, because a CSV
added beside the models, even briefly, would fail a concurrent
``test_every_csv_beside_the_model_is_actually_read``.  No test indexes ``Projection`` by
hand: the keys come from ``jp_registry.point_keys`` and the ItemSpaces from
``jp_registry.projection``, and a generated row is found by what it is, its kind, its S
policy and its month (``_row``), so neither a renumbered table nor the C step's positions
can point a test at the wrong row.  And a timing or a kind is passed through ``_code``,
which gives the model's int Reference of its name where the model has one, as at stage
``"EC"`` it will, and the string at stage ``"E"``; every comparison with S passes
``jp_sec_support.codes``, ``{}`` at stage ``"E"``, and the splice's argument map
(:func:`_arg_map`).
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
import unicodedata
import warnings

import modelx as mx
import numpy as np
import pandas as pd
import pytest

from jp_registry import model_path, point_keys, projection
from jp_sec_support import (
    SEC_SPECS, TWIN_EXEMPT_DEFAULT, build_sec_table, check_generated, codes,
    fingerprint_mismatches, frame_mismatches, full_sweep, generated_columns, sweep,
    temp_inputs, twin_mismatches)
from jp_sec_support import _ANNUITY_CODED, _annuity_c4_also, _default_reads, _float_texts

SEC, TWIN = "Annuity_JP_SEC", "Annuity_JP_S"
TABLE = "model_point_table_sec.csv"
MORT, ANCHOR, LAPSE = "mort_table.csv", "mort_anchor_table.csv", "lapse_table.csv"
PRICING, EXPENSE = "pricing_table.csv", "expense_table.csv"
COMMUTE = "commute_factor_table.csv"
SPEC = SEC_SPECS[SEC]

# S's nine new-business points, each with the 年払 premium and a 10-year 確定年金 but where
# said, every module off but where said: the anchor cell, M30, 30 premiums, a 5-year
# 据置期間, the annuity from 65 (1); F35, 25 premiums, 15 instalments (2); M45, 15 premiums,
# no 据置期間 (3); M50, ten premiums, a 10-year 据置期間, the 保証期間付終身年金 with a
# 10-year guarantee (4); F55, ten premiums, every policy commuting at the switch (5); M40,
# a 0.70 death-benefit ratio, off the 税制適格特約 (6); the anchor cell with the 自動振替貸付
# (7); its female twin with the 契約者貸付, a declared dividend of 0.2% and a new-business
# rate of 1.5% (8); and the anchor cell on the life form (9).
S_POINTS = (1, 2, 3, 4, 5, 6, 7, 8, 9)

# T2's months (JPLIB-SEC-PLAN.md §6.9, *Splice months*): 1; 11 to 13, the first cash
# value at u = 12, the second premium, renewal commission and the lapse's second year;
# 24 and 36; 119 to 121, the surrender charge run off and the lapse at 3%; 148 to 150, the
# crossover at u = 149; 239 to 241 and 252, the 契約者貸付's draw at anniversary 20 and its
# first year, which the splice switches on on every point; 347 to 349, the last premium of
# 30; 359 to 361, the 払込満了, where the death benefit stops growing and the lapse falls
# to 1%; 407 to 409, the lapse at 0 from the year before the switch; 419 to 421, the switch
# at n = 420; 431 and 432, an instalment after the first; 527 and 528, the last of ten; and
# 539, the certain form's last month.  Then each point's own (:data:`POINT_MTHS`), its last
# month, cover's end less 1, and none at or past its cover.  Not the months after point
# 7's APL lapses every policy, at 96, nor after point 5's policies all commute, at 120,
# which owe nothing: Data refuses their count of 0 (MALFORMED), and proj_len() their state
# (test_a_state_after_every_policy_has_left_is_refused_by_proj_len).
# T3's: issued one month on, which puts the policy anniversaries a month off the valuation
# years, and twelve, which puts them back on; and later, more than a year after the
# valuation date (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Splice grid*).
SPLICE_MTHS = (1, 11, 12, 13, 24, 36, 119, 120, 121, 148, 149, 150, 239, 240, 241, 252,
               347, 348, 349, 359, 360, 361, 407, 408, 409, 419, 420, 421, 431, 432, 527,
               528, 539)
END_MTHS = (1,)
FUTURE_MTHS = (1, 12)
LATE_FUTURES = ((8, 13), (9, 25))

# Each point's own months, where its events fall apart from the anchor's: point 2's last
# premium at 288, its 払込満了 at 300 and its switch at 360; point 3's last premium at 168
# and its switch, with no 据置期間, at 180, and its second instalment at 192; point 4's last
# premium at 108, its switch at 240, where the loan's draw meets no cash value, 245, inside
# its guarantee and off its anniversaries, its guarantee's end at 360 and its first month
# of age 122, 864, where the payout mortality's cap binds; point 5's last premium at 108
# and its switch at 120, its every policy commuting at t = 0; point 6's last premium at
# 228, its draw in its 据置期間 at 240 and its switch at 300; point 7's APL engaging at 24
# and failing at 96; and point 9's guarantee's end at 540, its death benefit net of the
# loan at 0 from anniversary 67, the loan's cap binding from anniversary 73, and its first
# month of age 122, 1,104.
POINT_MTHS = {2: (287, 288, 289, 299, 300, 301),
              3: (167, 168, 169, 179, 180, 181, 191, 192),
              4: (107, 108, 109, 245, 864),
              5: (107, 108, 109, 119, 120),
              6: (227, 228, 229, 299, 300, 301),
              7: (23, 24, 25, 95, 96),
              9: (539, 540, 541, 803, 804, 805, 875, 876, 877, 1103, 1104)}

# The months after which a point's policies have all left, by S point: point 7's APL
# lapses every policy in month 96, and point 5's commute at 120.  No row of the splice is
# restated past them.
EVERY_POLICY_LEFT = {5: 120, 7: 96}

# Six more S points, in the splice's copy of S's table and never in the committed one, each
# one of S's points changed in its columns alone, to reach what S's own points cannot
# (JPLIB-SEC-PLAN.md §6.9, *Splice months*, the variants):
#
# 10, S point 4 with the 自動振替貸付, seven premiums and no 据置期間, its annuity from 57,
#   off the 税制適格特約 (seven premiums are too few for it): the life form with the APL in
#   its payout, the advances engaged from anniversary 2 and the balance carried past the
#   switch at 84, where it is taken from the fund, and on, compounding, against the death
#   benefit; the loan switched on draws nothing, the switch coming first;
# 11, S point 9 with a guarantee of five years, off the rider: the guarantee's end at 480;
# 12, S point 9 with no guarantee, off the rider: the commuted paid as deaths at the switch
#   and given no lump sum, the roll-forward failing in both models (S's own defect, kept);
# 13, S point 4 female: the life form on the female tables, to her terminal age, 126;
# 14, S point 8 at a new-business rate of 10%: the dynamic lapse at its cap of 2;
# 15, S point 1 at five instalments, off the rider: the certain form's shortest payout.
#
# Each variant is (the S point it changes, the columns it changes); the policy_id keeps the
# generated ids apart.
VARIANTS = {
    10: (4, {"policy_id": "JP-ANN-9010", "apl_on": 1, "premium_term_y": 7,
             "defer_gap_y": 0, "annuity_start_age": 57, "tax_rider": 0}),
    11: (9, {"policy_id": "JP-ANN-9011", "guar_term_y": 5, "tax_rider": 0}),
    12: (9, {"policy_id": "JP-ANN-9012", "guar_term_y": 0, "tax_rider": 0}),
    13: (4, {"policy_id": "JP-ANN-9013", "sex": "F"}),
    14: (8, {"policy_id": "JP-ANN-9014", "rate_new": 0.10}),
    15: (1, {"policy_id": "JP-ANN-9015", "payout_term_y": 5, "tax_rider": 0}),
}
VARIANT_MTHS = {10: (23, 24, 25, 35, 36, 37, 83, 84, 85, 203, 204, 205, 864),
                11: (419, 420, 421, 479, 480, 481, 1104),
                12: (419, 420, 421, 431),
                13: (239, 240, 241, 359, 360, 361, 912),
                14: (1, 12, 13, 119, 120, 121, 239, 240, 241),
                15: (419, 420, 421, 467, 468, 469, 479),
                16: (239, 240, 241, 252, 253, 264, 288, 299, 300, 301, 419)}

# What the splice switches on in every row of its copy of S's table, the variants' among
# them, in both models alike, before the variants' own columns: the 契約者貸付, a declared
# dividend of 0.2%, a new-business rate of 1.5%, half a point above the rate at issue, so
# that the dynamic lapse loads every lapse by 1.1, and a partial commutation of 30% where
# none ships, point 5 keeping its 100%.  Each ships off on all points but one, and each
# hides some of the state from any comparison: the loan its balance, the dividend the
# accumulation, the dynamic lapse the count, and the commutation the payout's count and
# its lump sum (UKLIB-SEC-PLAN.md §6.2, *Record — M3*).  The identity does not depend on the
# values, only on both models having the same ones.  The 自動振替貸付 is not switched on:
# it lapses every point's whole in force at anniversary 8, so that no payout would be left;
# it is point 7's and variant 10's.
SWITCHED_ON = {"loan_on": 1, "div_rate": 0.002, "rate_new": 0.015}
SWITCHED_COMMUTATION = 0.3


def _s_table():
    """S's committed table, indexed by point_id."""
    return pd.read_csv(model_path(TWIN).parent / "model_point_table.csv",
                       index_col="point_id")


def _switched_on(table):
    """``table`` with :data:`SWITCHED_ON` written into every row, and the commutation at
    :data:`SWITCHED_COMMUTATION` where it is 0."""
    commute = table["commute_rate"].where(table["commute_rate"] != 0.0,
                                          SWITCHED_COMMUTATION)
    return table.assign(**SWITCHED_ON, commute_rate=commute)


def _with(table, variants):
    """``table`` with ``variants`` appended, each under its own point_id, each a row of
    ``table`` with its columns changed."""
    rows = []
    for point_id, (base, changes) in variants.items():
        row = table.loc[[base]].assign(**changes)
        row.index = pd.Index([point_id], name="point_id")
        rows.append(row)
    return pd.concat([table, *rows])


def _s_table_with_variants():
    """S's committed table, every module switched on, with the :data:`VARIANTS` appended,
    under their own point_ids: the splice's S table."""
    return _with(_switched_on(_s_table()), VARIANTS)


def _zero_inflation(table):
    """The expense table with ``inflation_rate`` at 0, every other item as it is."""
    return table.assign(value=table["value"].where(table["item"] != "inflation_rate", 0.0))


# What the splice changes in both models' inputs, S and SEC alike, before either evaluates
# anything.  Expense inflation is the one input Annuity reads on the valuation clock (D7):
# S inflates from issue and SEC from the valuation date, so at the shipped 1% the expenses
# of a point opened at d differ by 1.01^(d // 12), by design, and at 0 both factors are 1.
# It is an item of the expense table, not a Reference, so the splice writes it into both
# copies.  The clock itself is then asserted on its own, at the shipped rate.  There is no
# scenario table and no mortality improvement, so no input table moves with d.
SPLICED_EDITS = {EXPENSE: _zero_inflation}

# One more S point on a pricing table of its own, which reaches what no point reaches on
# the shipped one: the 契約者貸付 at its cap in the 据置期間, the deferral branch of
# loan_pp's cap, which no derived row of S's points binds, the largest loan in any
# 据置期間 being 0.55 of the cash value (JPLIB-SEC-PLAN.md §4, *Decided at the review of
# M13*: a path no derived row can bind is held by a T2 variant, and at C by C4 bit for bit
# on it).  A pricing edit is the whole model's, so the variant runs in a pair of models of
# its own (spliced_drawn), S on a table that holds it alone:
#
# 16, S point 6, every module switched on, on a pricing table that draws the loan whole,
#   loan_draw_frac 1.0: drawn at anniversary 20, its 払込満了, at the cash value, the loan
#   compounds at the loan rate past the fund's growth, and stands at its cap, the cash
#   value, at anniversaries 21 to 24, and below its payout cap, av_pp(n_y), from the
#   switch at 25.
#
# Each is (the S point it changes, the columns it changes); PRICED_PRICING is the pricing
# table's items it changes, each the variant's.
PRICED_VARIANTS = {16: (6, {"policy_id": "JP-ANN-9016"})}
PRICED_PRICING = {"loan_draw_frac": 1.0}


def _pricing_with(items):
    """An edit of the pricing table that writes each of ``items``' values into its row."""
    def edit(table):
        values = table["value"].astype(object)
        for item, value in items.items():
            values = values.where(table["item"] != item, value)
        return table.assign(value=values)
    return edit


PRICED_EDITS = {**SPLICED_EDITS, PRICING: _pricing_with(PRICED_PRICING)}


def _priced_table():
    """The priced variants' S table: each a row of S's table, every module switched on,
    its columns changed, under its own point_id, and no other row."""
    return _with(_switched_on(_s_table()), PRICED_VARIANTS).loc[list(PRICED_VARIANTS)]


_SHIPPED = {}


def _cover_of(row):
    """The months of cover from issue of an S row: Annuity_JP_S's proj_len(), on its
    columns and the payout table's terminal ages as shipped, 122 male and 126 female."""
    years = int(row["annuity_start_age"]) - int(row["issue_age"])
    if row["payout_form"] == "certain":
        return 12 * (years + int(row["payout_term_y"]))
    omega = 122 if row["sex"] == "M" else 126
    return 12 * (omega - int(row["issue_age"])) + 1


COVER = {p: _cover_of(row)
         for p, row in pd.concat([_s_table_with_variants(), _priced_table()]).iterrows()}


def _owing(p, d):
    """Whether S point ``p`` restated at month ``d`` still holds a policy: inside its cover
    and not past the month its every policy left (:data:`EVERY_POLICY_LEFT`)."""
    return 0 < d < COVER[p] and d <= EVERY_POLICY_LEFT.get(p, d)


# T2's cases, as (row_kind, S point, source_mth): each S point restated in force at each
# of its months and its own last one, then each variant at its months.  T3's cases, as
# (S point, k).
SPLICES = (tuple(("derived", p, d) for p in S_POINTS
                 for d in sorted({*SPLICE_MTHS, *POINT_MTHS.get(p, ()),
                                  *(COVER[p] - e for e in END_MTHS)})
                 if _owing(p, d))
           + tuple(("derived", p, d) for p, mths in VARIANT_MTHS.items() for d in mths))
FUTURES = (tuple((p, k) for p in S_POINTS for k in FUTURE_MTHS)
           + tuple((p, 1) for p in VARIANTS) + LATE_FUTURES)

# The default run's cases (the module docstring), each with what it is there for.  The
# rest of SPLICES and FUTURES run with JPLIB_SEC_FULL=1.
CORE_SPLICES = {
    ("derived", 1, 13): "a month past the first anniversary: renewal commission on",
    ("derived", 1, 121): "the surrender charge run off, the lapse at 3%",
    ("derived", 1, 241): "a month past the loan's draw, the dividends carried",
    ("derived", 1, 360): "the 払込満了: the death benefit grown to the whole premium",
    ("derived", 1, 420): "the switch: B struck and the commutation in month 0",
    ("derived", 1, 431): "in payout, B carried, an instalment at t = 1",
    ("derived", 2, 300): "the female certain point at its 払込満了, on an anniversary",
    ("derived", 3, 168): "no 据置期間: the last premium in month 0",
    ("derived", 4, 245): "the life form inside its guarantee, its survival at n carried",
    ("derived", 4, 864): "the life form's last month: every life dies in month 0",
    ("derived", 5, 120): "every policy commuting at the switch, in month 0",
    ("derived", 6, 240): "the draw in the 据置期間, on the anniversary",
    ("derived", 7, 25): "the APL engaged, no balance yet",
    ("derived", 7, 96): "the APL failing: every policy lapses in month 0",
    ("derived", 8, 12): "the first dividend credited at t = 0",
    ("derived", 9, 541): "the life form a month past its guarantee",
    ("derived", 9, 876): "the loan at its cap from t = 0",
    ("derived", 10, 36): "the APL balance carried on the life form",
    ("derived", 10, 85): "the life form in payout with the APL balance taken from F",
    ("derived", 11, 479): "a five-year guarantee ending at t = 1",
    ("derived", 12, 420): "no guarantee: the commuted paid as deaths at t = 0",
    ("derived", 13, 360): "the female life form at its guarantee's end",
    ("derived", 14, 13): "the dynamic lapse at its cap",
    ("derived", 15, 468): "five instalments: the last at t = 0",
    ("derived", 16, 252): "the loan drawn whole, at its cap in the 据置期間 at t = 0",
}
CORE_FUTURES = {
    (1, 12): "the anchor cell issued a year on, on the valuation anniversaries",
    (5, 1): "cover ending at the loan's draw, 240 months from issue, a month on",
    (8, 13): "the loan and the dividend, more than a year on, off the anniversaries",
    (10, 1): "the APL on the life form, issued a month on",
}

# The splice's future rows whose outside-cover values the default run scans: the loan
# point issued 13 months on, the longest wait before issue of the core's, and point 5
# issued a month on, whose cover ends at the loan's draw, so that the month after cover is
# the draw's month on the policy clock; the full grid scans every other (J6).
GUARD_FUTURES_CORE = frozenset({(5, 1), (8, 13)})

# The core is a subset of the grid, each case one the full grid runs too.
assert set(CORE_SPLICES) <= set(SPLICES) and set(CORE_FUTURES) <= set(FUTURES)
assert GUARD_FUTURES_CORE <= set(CORE_FUTURES)

SEC_FULL = os.environ.get("JPLIB_SEC_FULL") == "1"
FULL_ONLY = (pytest.mark.sec_full,
             pytest.mark.skipif(not SEC_FULL, reason="the full splice grid runs with "
                                "JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6)"))

# The cells T2 and T3 skip beyond T1's, which already drop result_pols as a whole.
# proj_len counts from the valuation date on SEC and from issue on S, so it differs by d,
# or by -k, by design; frame_mismatches asserts what it must get right, that both frames
# end at the same instant.  Both tests compare result_pols column by column instead.
SPLICE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}
FUTURE_EXEMPT = TWIN_EXEMPT_DEFAULT | SPEC.exempt | {"proj_len"}

# S's verdicts that a row valued after the month deciding them cannot share, by S point and
# check, at that month: variant 12's roll-forward, which S's second defect fails at its
# switch, 420.  A row valued after the switch holds no month that fails, so its verdict is
# True where S's is False.  T2 compares its residual month by month from d on, as on every
# row, and asserts S's residual past S's tolerance at that month and the row's verdict
# True; every row that holds the month compares the verdict with S's.
DECIDED_BEFORE = {(12, "check_pols_roll_fwd"): 420}

# The result_cf columns that expense inflation moves, and the cells they are made of: on
# the committed points, at the shipped 1%, the only places an in-force row departs from S.
INFLATED = ("expenses", "net_cf")
INFLATION_CELLS = frozenset({"inflation_factor", "expenses", "net_cf", "result_cf",
                             "check_net_cf_resid"})

# The S cells whose exact value is 0 and whose computed value is rounding about it, the
# residuals: a comparison with S holds them at the harness's absolute floor of 1e-9, and
# every other cell at none (_compare).
RESIDUALS = frozenset({"check_pols_roll_fwd_resid", "check_lives_roll_fwd_resid",
                       "check_fund_resid", "check_cv_cap_resid",
                       "check_annuity_total_resid", "check_net_cf_resid",
                       "check_mort_graduation_resid"})

# The anniversary cells a row in force holds at its opening values below d_0, the
# anniversary on or before the valuation date, where S holds its history: the fund, at its
# three timings, the module balances and the values read from them.  And the monthly
# readings between anniversaries that read them, below 12 d_0.  A comparison with S skips
# those keys (_arg_map); every key from d_0 on is compared.
HELD_BELOW_D0 = frozenset({"av_pp", "av_pp_at", "apl_bal", "loan_pp", "div_acc_pp",
                           "div_credit_pp", "cv_pp", "db_pp_net", "cv_pp_net",
                           "apl_engaged", "check_fund_resid"})
HELD_BELOW_12D0 = frozenset({"av_at_m", "cv_at_m", "db_net_at_m", "cv_net_at_m"})

# The decrement rates and the reads keyed by an attained age or a policy year, none of
# which may be evaluated before issue (R1, D4).
DECREMENT_RATES = ("mort_rate_base", "mort_rate", "mort_rate_mth", "lapse_rate_base",
                   "lapse_rate", "lapse_rate_mth")

# The cells that scale with policy_count.  Every other cell is a per-policy amount, a rate,
# a share, a clock or a flag, and must not move when the count does.
COUNTED = frozenset({
    "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
    "pols_death", "pols_lapse", "pols_commute", "pols_maturity", "premiums", "claims",
    "claim_expenses", "expenses", "commissions", "policy_loans", "net_cf",
    "check_pols_roll_fwd_resid", "check_net_cf_resid", "result_cf", "result_pols"})

# result_pols' columns, in its order: the count, the new business within it, the
# annuitant's survival, the month's deaths, lapses, commutations and maturities, then S's
# rates and the fund, death benefit and cash value, which no count moves.
RESULT_POLS = ["pols_if", "pols_new_biz", "lives_if", "pols_death", "pols_lapse",
               "pols_commute", "pols_maturity", "mort_rate", "mort_rate_mth", "lapse_rate",
               "lapse_rate_mth", "av_at_m", "db_at_m", "cv_at_m"]
OUTFLOWS = ("pols_death", "pols_lapse", "pols_commute", "pols_maturity")
PER_POLICY = {"result_cf": (), "result_pols": ("lives_if", *RESULT_POLS[7:])}

# S's three timings and BEF_NB, the one running in force adds; and the kinds, in
# result_cf's order.
TIMINGS = ("BEF_NB", "BEF_DECR", "BEF_LAPSE", "AFT_DECR")
KINDS = ("ANNUITY", "DEATH", "LAPSE", "COMMUTATION")

# What each cell holds outside cover, before issue and from the month cover has ended, as
# its docstring says: no flow, no rate read at an age or a policy year the policy does not
# have.  The type is part of the value.  A count is a float in every branch and a flag a
# bool, because the C step types a cell by the values it returns (USLIB-SEC-PLAN.md F3).
# The guard test also calls pols_if_at at each timing and claims at each kind and at None,
# all 0.0, the count and its share 0 before issue and at t = proj_len(), where every life
# has left by then: the certain form's at its maturity, and the life form's at the payout
# table's terminal age, whose rate is 1 at the shipped best-estimate factor, S's
# pols_if(proj_len()) being 0 there.
OUTSIDE_COVER = {
    "is_active": False, "mort_rate_base": 0.0, "mort_rate": 0.0, "lapse_rate_base": 0.0,
    "lapse_rate": 0.0, "premiums": 0.0, "expenses": 0.0, "commissions": 0.0,
    "check_mort_graduation_resid": 0.0, "pols_death": 0.0, "pols_lapse": 0.0,
    "pols_commute": 0.0, "pols_maturity": 0.0, "policy_loans": 0.0, "claim_expenses": 0.0,
    "net_cf": 0.0, "pols_new_biz": 0.0}

# The cells of t a guarded cell may not evaluate at a month outside cover: the clocks of the
# contract and the rates, each keyed by a policy year or an attained age the policy does
# not have there.  The reads that guard themselves are held by their values in
# OUTSIDE_COVER instead.
IN_COVER_ONLY = ("age", "policy_year", "duration", "mort_rate_mth", "lapse_rate_mth",
                 "lapse_dyn_factor", "mort_table_name", "mort_be_factor")

# The cells of an elapsed policy month u, and of an anniversary s, which no month reads
# outside cover, as claims' docstring says of the death and the lapse claims: so none may
# hold a month or an anniversary before issue, below 0, nor a month past the end of the
# last month in cover, above end_mth(), which that month's claims read.
BY_POLICY_MONTH = ("av_at_m", "db_at_m", "db_net_at_m", "surr_charge_at_m", "cv_at_m",
                   "cv_net_at_m")
BY_ANNIVERSARY = ("prem_to_av_pp", "av_pp", "av_pp_at", "db_pp", "db_pp_net",
                  "surr_charge_pp", "cv_pp", "cv_pp_net", "apl_engaged", "apl_bal", "loan_pp",
                  "div_credit_pp", "div_acc_pp", "mort_rate_pricing", "check_fund_resid")

# The opening state, in the table's order, the basis fixed at issue before it, and the
# cells running in force adds to Annuity_JP_S's, each of which the symbol map must name.
BASIS = ("int_rate_defer", "int_rate_payout", "loan_rate")
STATE = ("lives_if_init", "av_pp_prev_anniv_init", "apl_bal_init", "loan_pp_init",
         "div_acc_pp_init", "annuity_amount_pp_init", "surv_to_payout_init")
NEW_CELLS = (*STATE, "policy_count", "duration_mth_init", "duration_mth", "duration_init",
             "t_entry", "is_active", "end_mth", "pols_new_biz", "pols_if_frac",
             "loan_rate")

INFLATION = 0.01        # the shipped inflation_rate, which the inflation test reads

# The recursion limit, as mx.set_recursion takes it, under which the committed points are
# first swept (R2, F7).  A report evaluates each column in ascending t, so a forward
# recursion, through t - 1, finds the month before already cached.  But two chains are
# first read ahead of the month that asks: the fund recurses by anniversary from d_0 to
# the switch, three cells a year, and a cell of month 0 reads it, the 年金原資 at the
# switch, which the commutation's claim asks in month 0 on a point in deferral; and on the
# life form the annuitant's survival L, which no deferral month reads, is first read at the
# switch by the count of the first payout month, max(1, L(t) / L(n)), a chain of one cell
# a month from n back to t_entry(), by design, as Annuity_JP_S's lives_if(n) is.  The
# payout table's annuity-due factor loops over its ages in one cell.  The committed
# points' sweep needs a limit of 424, for the life-form anchor's survival from its switch,
# month 420, and the three cells above it, passing under 424 and failing under 423,
# measured at M17.  A backward recursion over the frame, through t + 1, opens a chain as
# long as the frame, which fails under this limit on the 14 committed frames longer than
# 440 months, the shortest 444.
CALL_DEPTH = 440

# The reads beyond t + 1 the model makes, as (reader, cell read): none.  The count in
# payout reads the count at the switch, and its annuitant's survival there, both behind it;
# the fund, the balances and the values read from them are keyed by an anniversary or an
# elapsed policy month, not by t, so no monthly chain runs through them, and the 年金原資
# a point in deferral asks in month 0, for the commutation's claim, is a cell of no month
# (R2 admits it; V holds no count).  The rules test admits no other read.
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
    the S policy is the twin's; a variant's S policy is its own, which the S table that
    holds it names (:data:`VARIANTS`, :data:`PRICED_VARIANTS`).
    """
    policy = _policy_of(s_point)
    hit = table.index[(table["row_kind"] == kind) & (table["source_policy_id"] == policy)
                      & (table["source_mth"] == month)].tolist()
    assert len(hit) == 1, f"{kind} rows of S point {s_point} at month {month}: {hit}"
    return hit[0]


def _policy_of(s_point):
    """The S ``policy_id`` of S point ``s_point``, a variant's among them."""
    for variants in (VARIANTS, PRICED_VARIANTS):
        if s_point in variants:
            return variants[s_point][1]["policy_id"]
    return _s_table().at[s_point, "policy_id"]


def _row_key(model, kind, s_point, month):
    """The registry's key for that row of ``model``'s table (:func:`_label`)."""
    return _key(model, _label(model.Data.model_point_table(), kind, s_point, month))


def _row(model, kind, s_point, month):
    """The ItemSpace of that row of ``model``'s table (:func:`_label`)."""
    return projection(model, _row_key(model, kind, s_point, month))


def _release(model, key, collect=False):
    """Drop the ItemSpace at ``key``, the registry's key, and every value it has cached.

    Each splice row is needed once, so each is released when read, as ``run_sec.py
    --block`` releases its points (USLIB-SEC-PLAN.md F5).  Asked for again, the ItemSpace
    is made afresh and recomputes.  With ``collect``, the collector runs at once, as it
    does for each splice row; the swept models the module holds are frozen out of it
    (:func:`_freeze`), so the collection scans only what the row made.
    """
    del model.Projection[key]
    if collect:
        gc.collect()


def _release_all(model):
    """Release every ItemSpace ``model`` holds (:func:`_release`), as a class's fixture
    does as it closes its model, so that each point's caches are freed though they are
    frozen (:func:`_freeze`) and though pytest still holds the model while the fixture's
    teardown runs."""
    for key in point_keys(model):
        if key in model.Projection.itemspaces:
            _release(model, key)


def _freeze():
    """Collect what is garbage, then freeze everything still alive out of the collector,
    so that the collections after it no longer scan the objects a swept model holds, as
    uslib's SEC modules freeze theirs.  :func:`_collector` undoes the freezes as the
    module ends."""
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


def _sec_inputs(tmp_path, table, edits=None):
    """A copy of the product directory whose SEC table is ``table``, other inputs changed
    by ``edits``, as :func:`jp_sec_support.temp_inputs` takes them; its SEC folder.
    ``table`` is indexed by ``point_id``, or holds it as a column on a default index, as
    the generator writes it."""
    return temp_inputs(tmp_path, model_path(SEC), model_points=table,
                       model_point_file=TABLE, edits=edits)


def _read_edited(tmp_path, edit, edits=None):
    """Annuity_JP_SEC read from a copy whose SEC table is ``edit(_committed())``."""
    folder = _sec_inputs(tmp_path, edit(_committed()), edits)
    return mx.read_model(folder, name=_name("edited"))


# The labels an extract gives the committed rows, in their order: no row's position plus
# one, so that a refusal naming a point by ``idx + 1`` names another.
EXTRACT_LABELS = tuple(range(140, 110, -1))
assert len(EXTRACT_LABELS) == len(_committed())


def _extract_label(point):
    """The label committed point ``point`` takes in an extract labelled
    :data:`EXTRACT_LABELS`, otherwise than by position."""
    return dict(zip(_committed().index, EXTRACT_LABELS))[point]


def _read_extract(tmp_path, edit=None, edits=None):
    """Annuity_JP_SEC read from a copy whose SEC table is ``edit(_committed())``, edited
    by its own labels and then labelled :data:`EXTRACT_LABELS`, so that a refusal naming a
    point by its position, ``idx + 1``, names another (:func:`_on_extract`)."""
    table = edit(_committed()) if edit is not None else _committed()
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    folder = _sec_inputs(tmp_path, table.rename(index=labels), edits)
    return mx.read_model(folder, name=_name("extract"))


def _on_extract(message, point):
    """``message``, a refusal naming committed point ``point``, as it names the point on
    the extract :func:`_read_extract` reads, by its label there."""
    prefix = f"point_id {point}: "
    assert message.startswith(prefix), (message, point)
    return f"point_id {_extract_label(point)}: " + message[len(prefix):]


def _relabelled(message):
    """``message`` with each committed label it names after ``point_id`` written as the
    extract's, :data:`EXTRACT_LABELS`, a label it does not hold left as it is."""
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))

    def named(found):
        labels = [relabel.get(int(n), int(n)) for n in re.findall(r"-?\d+", found.group(1))]
        return "point_id [" + ", ".join(str(n) for n in labels) + "]"
    return re.sub(r"point_id \[([-\d, ]+)\]", named, message)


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
    """``call()`` raises ``ValueError`` with ``message``, whole, inside modelx's wrapper.

    modelx re-raises an error inside a formula as ``FormulaError``, with the original type
    and message on a line of its text (:func:`_raised`), so that line is asserted, whole,
    rather than a modelx class: a message that only begins with ``message``, a bound
    printed ``55.0`` where the compiled model will print ``55`` among them, fails
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*).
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
    """Evaluate on an S point what the splice compares: the sweep, and the cells it leaves.

    :func:`jp_sec_support.sweep` reaches ``Annuity_JP_S``'s ``pols_if_at`` at
    ``"BEF_DECR"`` nowhere, nor at the other timings past the switch, nor its two
    anniversary values net of the module balances, ``cv_pp_net`` and ``db_pp_net``, nor
    ``tax_rider()``, which no formula calls; a cell a model never evaluates is compared
    nowhere.  Each is evaluated here, ``pols_if_at`` at S's three timings over the frame,
    and the two net values at every anniversary of it, so the splice, the future comparison
    and the scaling test see them too.  The timing is passed through :func:`_code`, so the
    same sweep serves both models.
    """
    sweep(proj)
    timings = [_code(proj, timing) for timing in ("BEF_DECR", "BEF_LAPSE", "AFT_DECR")]
    for t in range(proj.proj_len()):
        for timing in timings:
            proj.pols_if_at(t, timing)
    first = proj.duration_init() if "duration_init" in proj.cells else 0
    for s in range(first, proj.proj_years()):
        proj.cv_pp_net(s)
        proj.db_pp_net(s)
    proj.tax_rider()


def _arg_map(s_proj, month):
    """The argument map of a comparison with S point ``s_proj`` from S month ``month`` on.

    Only the parameter named ``t`` moves onto SEC's clock in
    :func:`jp_sec_support.twin_mismatches`.  A row in force holds its anniversary values at
    the opening state below ``d_0``, the anniversary on or before the valuation date, where
    S holds their history (:data:`HELD_BELOW_D0`), and so the monthly readings that
    interpolate or net them below ``12 d_0`` (:data:`HELD_BELOW_12D0`): those keys are
    skipped, and every key from ``d_0`` on is compared.  On a row valued after the switch,
    S's 年金原資, ``annuity_fund_pp()``, and its accumulated dividends at the switch are
    history the 基本年金額's column holds, which SEC refuses to rebuild: skipped too, and
    B, the commutation and every instalment compared.  Every other cell takes the spec's
    ``twin_arg_map``, ``None`` at stage ``"E"``.
    """
    d0 = max(month, 0) // 12
    payout = month > s_proj.annuitisation_t()

    def arg_map(name, args):
        if name in HELD_BELOW_D0 and args[0] < d0:
            return None
        if name in HELD_BELOW_12D0 and args[0] < 12 * d0:
            return None
        if payout and (name == "annuity_fund_pp"
                       or (name == "div_acc_pp" and args[0] <= d0)):
            return None
        return args if SPEC.twin_arg_map is None else SPEC.twin_arg_map(name, args)
    return arg_map


def _mismatches(s_proj, sec_proj, month, **kwargs):
    """:func:`jp_sec_support.twin_mismatches` of an S point and an SEC row from S month
    ``month`` on, the one place this module calls it, with the SEC Space's
    :func:`jp_sec_support.codes`, ``{}`` at stage ``"E"``, and the splice's argument map
    (:func:`_arg_map`), the spec's ``twin_arg_map`` within it (USLIB-SEC-PLAN.md §7.1,
    *Record -- M14*, *Carried into Phase 1*)."""
    return twin_mismatches(s_proj, sec_proj, codes=codes(sec_proj),
                           arg_map=_arg_map(s_proj, month), t_offset=month, **kwargs)


REPORTS = ("result_cf", "result_pols")


def _compare(s_proj, sec_proj, month, exempt, columns=None):
    """Where SEC's row departs from S's point from S month ``month`` on, in two passes.

    First the frames, ``result_cf`` (over ``columns``, or every column both hold) and
    ``result_pols``, SEC row ``t`` against S row ``t + month``, frames ending together;
    then every cell of S's but ``exempt`` and :data:`RESIDUALS`, at every argument S cached
    inside its frame from ``month`` on, moved onto SEC's clock (:func:`_mismatches`).  Both
    to 1e-9 relative with no absolute floor (USLIB-SEC-PLAN.md §5.2, T2, precised at M11):
    a floor of 1e-9 passes an error of 1% in any value below 1e-7, and the counts late in
    a long frame fall below 1e-8.  Then the cells of :data:`RESIDUALS` alone, at the floor
    of 1e-9: their exact value is 0, and the computed one moves by an ulp of what it closes
    when an opening state comes back from the CSV one ulp off.  Returns the mismatch lines,
    empty when the row is S's.
    """
    found = []
    for report in REPORTS:
        keep = columns if report == "result_cf" else None
        found += [f"{report}: {line}" for line in frame_mismatches(
            s_proj.cells[report](), sec_proj.cells[report](), t_offset=month,
            columns=keep, atol=0.0)]
    found += _mismatches(s_proj, sec_proj, month, exempt=exempt | RESIDUALS, atol=0.0)
    found += _mismatches(s_proj, sec_proj, month,
                         exempt=exempt | (set(s_proj.cells) - RESIDUALS))
    return found


def _continues_s(s_proj, sec_proj, month):
    """Where a committed row departs from S's point ``s_proj`` from S month ``month`` on.

    The splice's comparison (:func:`_compare`), at the assumptions both models are read
    under: frame by frame, then cell by cell over every cell of S's but
    :data:`SPLICE_EXEMPT`.  The shipped 1% expense inflation runs from issue in S and from
    the valuation date here (D7), so :data:`INFLATED`'s two columns, and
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


# The two grids of a test that projects committed rows one at a time: the default run's
# core, and the rest, which run with JPLIB_SEC_FULL=1 (JPLIB-SEC-PLAN.md J6).
GRIDS = [pytest.param("core", id="core"), pytest.param("full", id="full", marks=FULL_ONLY)]


def _rows_of(table, core, grid):
    """The labels of ``table`` a test of :data:`GRIDS` projects in ``grid``: on the core the
    rows ``core`` names, as (row_kind, S point, source_mth) (:func:`_label`), and on the
    full grid every other row, so that the two grids together project every row once."""
    rows = {_label(table, *row) for row in core}
    return [label for label in table.index if (label in rows) == (grid == "core")]


# Every row the splice compares, as (row_kind, S point, source_mth), T3's included, and the
# default run's among them.
GRID = (*SPLICES, *(("future", p, -k) for p, k in FUTURES))
CORE_GRID = frozenset({*CORE_SPLICES, *(("future", p, -k) for p, k in CORE_FUTURES)})


# ---------------------------------------------------------------------------
# Fixtures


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
    """Annuity_JP_SEC read in place, as committed, and swept once, cold; what it met.

    The model is first asked for ``duration_mth(500)`` on the twin of S point 1, and for
    ``pols_if_frac(12)`` on the life-form anchor valued past its guarantee, at 541, and
    the keys each call leaves in its cell are kept.  Then every committed point is swept
    (:func:`jp_sec_support.sweep`: ``result_cf``, the other reports and the checks), in
    table order and each column in ascending ``t``, under a recursion limit lowered to
    :data:`CALL_DEPTH`, and whatever that raises is kept, point by point, rather than
    raised.  So the record says what a cold model does, which the clock and depth test
    asserts (D3, R2), and every test on the committed model reads a model already swept:
    the sweep is paid once, not once for each.  The swept model is then frozen out of the
    collector (:func:`_freeze`).  Returns ``(model, record)``.
    """
    model = mx.read_model(model_path(SEC), name=_name("sec"))
    first = _row(model, "twin", 1, 0)
    record = {"duration_mth(500)": first.duration_mth(500),
              "keys": list(first.cells["duration_mth"].keys()), "deep": []}
    payout = _row(model, "derived", 9, 541)
    record["pols_if_frac(12)"] = payout.pols_if_frac(12)
    record["payout keys"] = list(payout.cells["pols_if_frac"].keys())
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
    yield model, record
    model.close()


@pytest.fixture(scope="module")
def sec_model(sec_read):
    """Annuity_JP_SEC read in place, as committed, with every point swept (sec_read)."""
    return sec_read[0]


@pytest.fixture(scope="class")
def s_model():
    """Annuity_JP_S read in place, as committed, with every point swept.

    T6 regenerates the SEC inputs from it, which would otherwise project every S point
    again (USLIB-SEC-PLAN.md §4, *Carried into Phase 1*), and the in-force tests read S's
    months off it.  The swept model is then frozen out of the collector (:func:`_freeze`).
    Scoped to a class, so that S's sweep and the committed model's never stand together:
    the every-state test of :class:`TestTheSplice` reads one, and :class:`TestAgainstS`,
    which holds every other test that reads S as shipped, another, each closed as its class
    ends, its points released first (:func:`_release_all`).
    """
    model = mx.read_model(model_path(TWIN), name=_name("s"))
    for key in point_keys(model):
        _sweep_s(projection(model, key))
    _freeze()
    yield model
    _release_all(model)
    model.close()


@pytest.fixture(scope="class")
def spliced(tmp_path_factory):
    """S and SEC on the splice's inputs, expense inflation at 0 in each: ``(s, sec)``.

    S is read from a copy of the product directory whose table has every module switched
    on and the variants appended (:func:`_s_table_with_variants`), and SEC from a second
    copy, on a model point table built by the generator from the registered spec with its
    rows replaced by the cases this run selects (:func:`_selected`), out of this S model,
    so each row opens with the state of the very run it is compared with, but the priced
    variants', which :func:`spliced_drawn` reads.  Both copies carry
    :data:`SPLICED_EDITS`.  Each S point is swept by the first case that compares a
    row of it (:func:`_swept`), and stays swept, frozen out of the collector, so the
    default run sweeps only the points its core reads; each SEC row is projected by the
    case that compares it and released once compared, and collected (:func:`_settle`).

    Scoped to :class:`TestTheSplice`, which holds every test that reads it, so that its
    models are closed before the committed model is swept, their points released first
    (:func:`_release_all`).
    """
    root = tmp_path_factory.mktemp("spliced")
    models = []
    try:
        s_folder = temp_inputs(root / "s", model_path(TWIN),
                               model_points=_s_table_with_variants(), edits=SPLICED_EDITS)
        s = mx.read_model(s_folder, name=_name("s_splice"))
        models.append(s)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                   if p not in PRICED_VARIANTS]
        futures = list(_selected(FUTURES, CORE_FUTURES))
        spec = dataclasses.replace(SPEC, derived=tuple(derived), future=tuple(futures),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
        assert companions == {}
        sec_folder = _sec_inputs(root / "sec", table, SPLICED_EDITS)
        models.append(mx.read_model(sec_folder, name=_name("sec_splice")))
        _freeze()
        yield tuple(models)
    finally:
        for model in reversed(models):
            _release_all(model)
            model.close()


@pytest.fixture(scope="class")
def spliced_drawn(tmp_path_factory):
    """S and SEC on the splice's inputs and the priced variants' pricing table, read as
    :func:`spliced` reads its pair: ``(s, sec)`` (:data:`PRICED_VARIANTS`).

    A pricing edit is the whole model's, so the priced variants run in a pair of their
    own: S on a table of the variants alone, every module switched on
    (:func:`_priced_table`), and SEC on the generator's table out of that S, the variants'
    twins and the rows of theirs this run selects (:func:`_selected`).  Both copies carry
    :data:`PRICED_EDITS`, :data:`SPLICED_EDITS` and the pricing edit.  A row's case reads
    it through :func:`_pair`, so that a case of another point never reads it, and the
    every-state test reads its S, whose states the splice's do not repeat.  Scoped to
    :class:`TestTheSplice`, as :func:`spliced` is, and closed as it ends.
    """
    root = tmp_path_factory.mktemp("spliced_drawn")
    models = []
    try:
        s_folder = temp_inputs(root / "s", model_path(TWIN), model_points=_priced_table(),
                               edits=PRICED_EDITS)
        s = mx.read_model(s_folder, name=_name("s_drawn"))
        models.append(s)
        derived = [(p, d) for kind, p, d in _selected(SPLICES, CORE_SPLICES)
                   if p in PRICED_VARIANTS]
        spec = dataclasses.replace(SPEC, derived=tuple(derived), future=(),
                                   derived_refs={})
        table, companions = build_sec_table(spec, s)
        assert companions == {}
        sec_folder = _sec_inputs(root / "sec", table, PRICED_EDITS)
        models.append(mx.read_model(sec_folder, name=_name("sec_drawn")))
        _freeze()
        yield tuple(models)
    finally:
        for model in reversed(models):
            _release_all(model)
            model.close()


def _pair(request, s_point):
    """The splice's pair of models, ``(s, sec)``, that holds S point ``s_point``:
    :func:`spliced_drawn`'s for a priced variant, :func:`spliced`'s for every other."""
    return request.getfixturevalue("spliced_drawn" if s_point in PRICED_VARIANTS
                                   else "spliced")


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
    "ahead": [...], "raised": [...]}``: every cached call with a negative argument, an
    anniversary or an elapsed policy month among them; every precedent keyed by a month
    before ``t_entry()`` of a call keyed by a month at or after it; every precedent keyed
    by a month beyond ``t + 1`` of a call keyed by ``t``, but :data:`LOOK_AHEAD`'s, which
    is empty; and every call the full sweep found raising, a blank state's reader and the
    年金原資 of a row in payout among what it calls, each NaN there.  A precedent is a
    call's as modelx's dependency graph records it.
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


def _anniv(x, t):
    """The anniversary opening the policy year of month ``t``, ``duration(t)``."""
    return x.duration_mth(t) // 12


def _loan_cap(x, s):
    """The 契約者貸付's cap at anniversary ``s``: the cash value in deferral, and from the
    switch ``av_pp(n_y)``, the fund at the switch before the balances are taken from it."""
    return x.cv_pp(s) if s < x.annuitisation_y() else x.av_pp(x.annuitisation_y())


def _loan_by_cap(x, t, payout, at_cap):
    """Whether, at the anniversary opening month ``t``'s policy year, past the draw, the
    loan stands on its cap's payout branch or its 据置期間 one, as ``payout`` says, and at
    its cap or below it, as ``at_cap`` says: the two sides of ``loan_pp``'s ``min`` on
    each branch of its cap, which only an anniversary past the draw reads."""
    if not (x.loan_on() and x.is_active(t)):
        return False
    s = _anniv(x, t)
    if s <= x.pricing_basis("loan_draw_year") or (s >= x.annuitisation_y()) != payout:
        return False
    loan, cap = x.loan_pp(s), _loan_cap(x, s)
    return loan > 0.0 and (loan == cap if at_cap else loan < cap)


def _payout(x, t):
    """Whether month ``t`` is in payout, its policy month at or after the switch."""
    return x.duration_mth(t) >= x.annuitisation_t()


def _guaranteed(x, t):
    """Whether month ``t`` is in the life form's guarantee, from the switch."""
    u, n = x.duration_mth(t), x.annuitisation_t()
    return x.payout_form() == "life_guar" and n <= u < n + 12 * x.guar_term_y()


# What test_the_core_grid_reaches_every_branch asks of the core's rows in the model's own
# values, which no column of the table shows: each holds of some core row, or of a core row
# in some month of its frame.  At the valuation date, every opening-state column in use and
# each kind of valuation instant: in deferral between anniversaries and on one, a premium
# due in month 0, at the switch and in payout, an instalment due in month 0 after the
# first, the fund, the APL balance, the loan and the dividends carried, the APL engaged
# with no balance yet, B and the survival at the switch read, past the guarantee, and
# each policy leaving in month 0: every life dying at ω, every policy lapsing as its APL
# fails, every policy commuting; the loan at its cap, on each branch of the cap, and the
# dynamic lapse at its cap.  Later in the frame, every branch and both sides of each min
# and max the full grid reaches: a premium paid and one the APL carries, the APL failing,
# the APL balance taken from the 年金原資, the loan drawn, below its cap and at it on each
# branch of the cap, the 据置期間's and payout's, a dividend credited, the death
# benefit net of the balances at 0 and above, a surrender paid and one at no value, the
# lapse at 0 before the switch, the switch and its commutation, an instalment, the certain
# form's maturity, the guarantee in payout and past it, a death benefit paid in payout
# after the guarantee (S's defect, kept), the mortality capped at 1 with lives, and the
# dynamic lapse below its cap and at it.
AT_VALUATION = {
    "in deferral between anniversaries at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.annuitisation_t() and x.duration_mth_init() % 12),
    "on an anniversary in deferral at t = 0": lambda x: (
        0 < x.duration_mth_init() < x.annuitisation_t()
        and x.duration_mth_init() % 12 == 0),
    "a premium due at t = 0": lambda x: x.duration_mth_init() > 0 and x.premiums(0) > 0.0,
    "at the switch at t = 0": lambda x: x.duration_mth_init() == x.annuitisation_t(),
    "in payout at t = 0": lambda x: x.duration_mth_init() > x.annuitisation_t(),
    "an instalment after the first at t = 0": lambda x: (
        x.duration_mth_init() > x.annuitisation_t() and x.annuity_pp(0) > 0.0),
    "the fund carried at d_0": lambda x: x.av_pp_prev_anniv_init() > 0.0,
    "an APL balance carried": lambda x: x.apl_on() and x.apl_bal_init() > 0.0,
    "the APL engaged with no balance yet at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.apl_on() and x.apl_bal_init() == 0.0
        and x.apl_engaged(x.duration_init())),
    "a loan carried": lambda x: x.loan_pp_init() > 0.0,
    "dividends carried": lambda x: x.div_acc_pp_init() > 0.0,
    "B read from the row": lambda x: x.annuity_amount_pp_init() > 0.0,
    "the survival at the switch read": lambda x: x.surv_to_payout_init() > 0.0,
    "past the guarantee at t = 0": lambda x: (
        x.duration_mth_init() > 0 and x.payout_form() == "life_guar"
        and not _guaranteed(x, 0) and _payout(x, 0)),
    "every life dying in month 0": lambda x: (
        x.duration_mth_init() > 0 and x.mort_rate(0) == 1.0),
    "every policy lapsing in month 0": lambda x: (
        x.duration_mth_init() > 0 and x.lapse_rate(0) == 1.0),
    "every policy commuting in month 0": lambda x: (
        x.duration_mth_init() == x.annuitisation_t() and x.commute_rate() == 1.0),
    "the loan at its cap in the 据置期間 at t = 0": lambda x: (
        x.loan_pp_init() > 0.0 and x.duration_init() < x.annuitisation_y()
        and x.duration_init() > x.pricing_basis("loan_draw_year")
        and x.loan_pp_init() == _loan_cap(x, x.duration_init())),
    "the loan at its cap in payout at t = 0": lambda x: (
        x.loan_pp_init() > 0.0 and x.duration_init() >= x.annuitisation_y()
        and x.loan_pp_init() == _loan_cap(x, x.duration_init())),
    "the dynamic lapse at its cap at t = 0": lambda x: (
        x.duration_mth_init() > 0
        and x.lapse_dyn_factor(0) == x.pricing_basis("lapse_dyn_cap")),
}
IN_FRAME = {
    "a premium paid": lambda x, t: x.premiums(t) > 0.0,
    "a premium the APL carries": lambda x, t: (
        x.apl_on() and x.is_active(t) and x.duration_mth(t) % 12 == 0
        and _anniv(x, t) < x.premium_term_y() and x.apl_engaged(_anniv(x, t))),
    "the APL failing": lambda x, t: (
        x.apl_on() and x.is_active(t) and _anniv(x, t) < x.premium_term_y()
        and x.apl_bal(_anniv(x, t)) > x.cv_pp(_anniv(x, t))),
    "the APL balance taken from the 年金原資": lambda x, t: (
        x.apl_on() and x.duration_mth(t) == x.annuitisation_t()
        and x.apl_bal(x.annuitisation_y()) > 0.0),
    "the loan drawn": lambda x, t: x.policy_loans(t) > 0.0,
    "the loan below its cap in the 据置期間": lambda x, t: _loan_by_cap(x, t, False, False),
    "the loan at its cap in the 据置期間": lambda x, t: _loan_by_cap(x, t, False, True),
    "the loan below its cap in payout": lambda x, t: _loan_by_cap(x, t, True, False),
    "the loan at its cap in payout": lambda x, t: _loan_by_cap(x, t, True, True),
    "a dividend credited": lambda x, t: (
        x.is_active(t) and x.duration_mth(t) % 12 == 0
        and x.div_credit_pp(_anniv(x, t)) > 0.0),
    "the death benefit net of the balances at 0": lambda x, t: (
        x.pols_death(t) > 0.0 and x.db_at_m(x.duration_mth(t) + 1) > 0.0
        and x.db_net_at_m(x.duration_mth(t) + 1) == 0.0),
    "the death benefit net of the balances above 0": lambda x, t: (
        x.claims(t, _code(x, "DEATH")) > 0.0),
    "a surrender paid": lambda x, t: x.claims(t, _code(x, "LAPSE")) > 0.0,
    "a surrender at no value": lambda x, t: (
        x.pols_lapse(t) > 0.0 and x.cv_net_at_m(x.duration_mth(t) + 1) == 0.0),
    "the lapse at 0 before the switch": lambda x, t: (
        x.is_active(t) and not _payout(x, t) and x.lapse_rate(t) == 0.0),
    "the switch": lambda x, t: x.duration_mth(t) == x.annuitisation_t(),
    "a commutation paid": lambda x, t: x.claims(t, _code(x, "COMMUTATION")) > 0.0,
    "an instalment paid": lambda x, t: x.claims(t, _code(x, "ANNUITY")) > 0.0,
    "the certain form's maturity": lambda x, t: x.pols_maturity(t) > 0.0,
    "inside the guarantee in payout": lambda x, t: _guaranteed(x, t) and x.pols_if(t) > 0,
    "past the guarantee in payout": lambda x, t: (
        x.payout_form() == "life_guar" and _payout(x, t) and not _guaranteed(x, t)
        and x.pols_if(t) > 0.0),
    "a death benefit paid past the guarantee, S's defect": lambda x, t: (
        x.payout_form() == "life_guar" and _payout(x, t) and not _guaranteed(x, t)
        and x.claims(t, _code(x, "DEATH")) > 0.0),
    "the mortality capped at 1 with lives": lambda x, t: (
        x.is_active(t) and x.mort_rate(t) == 1.0 and x.pols_if(t) > 0.0),
    "the dynamic lapse below its cap": lambda x, t: (
        x.is_active(t) and 1.0 < x.lapse_dyn_factor(t) < x.pricing_basis("lapse_dyn_cap")),
    "the dynamic lapse at its cap": lambda x, t: (
        x.is_active(t) and x.lapse_dyn_factor(t) == x.pricing_basis("lapse_dyn_cap")),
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
    ``model``, the splice's SEC model.  A T2 or T3 case calls this once it has compared the
    row, whatever the comparison found, so the row is released either way.  The record is
    :func:`_rule_breaches`'s, with the row's :func:`_branches`, and a row that raises is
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
        _release(model, key, collect=True)
    records[case] = record
    return record


def _record_of(request, records, case):
    """The record of ``case``, from the case that compared its row or, failing it, now,
    on the pair of models that holds its S point (:func:`_pair`)."""
    if case not in records:
        sec = _pair(request, case[1])[1]
        _settle(records, case, sec, _row_key(sec, *case))
    return records[case]


# ---------------------------------------------------------------------------
# What the splice's other tests read


# The count's share and the annuitant's survival, each 0 before issue, which the guard
# test asks there; and the count and its share at t = proj_len() too, at the shipped
# mort_be_factor_payout alone, at which the terminal age's rate is 1: below 1, lives are
# left at the frame's end in both models (S's defect, LEFT_AT_END).
BEFORE_ISSUE = ("pols_if_frac", "lives_if")
CARRIED = ("pols_if", "pols_if_frac")


def _outside_cover_faults(p, where):
    """Where ``p``, an ItemSpace, departs from OUTSIDE_COVER.

    Every cell of :data:`OUTSIDE_COVER`, ``pols_if_at`` at each of its four timings, and
    ``claims`` at each kind and its total, ``None``, in every month before issue and at
    ``t = proj_len()``, the first month after cover, which the count's look-ahead reads,
    against :data:`OUTSIDE_COVER`; :data:`CARRIED`, the count and its share, 0 there too,
    the certain form's matured and every life on the life form having died in the terminal
    age, whose rate is 1 on the shipped table at the shipped best-estimate factor alone
    (below 1, lives are left at the frame's end, :data:`LEFT_AT_END`); and
    :data:`BEFORE_ISSUE` 0 before issue.  Then whether any of :data:`IN_COVER_ONLY` was
    evaluated at a month outside cover, and any of :data:`BY_POLICY_MONTH` and
    :data:`BY_ANNIVERSARY` at a policy month or an anniversary the policy does not have,
    by these calls or by whatever the ItemSpace evaluated before them: on a swept point its
    reports and its checks.  A cell that raises is reported as a fault too, so the scan
    goes on.
    """
    faults = []

    def ask(name, args, want):
        try:
            got = p.cells[name](*args)
        except Exception as err:            # reported, so the scan goes on
            faults.append(f"{where}: {name}{args} raised {_raised(err)}")
            return None
        if got != want or type(got) is not type(want):
            faults.append(f"{where}: {name}{args} = {got!r}, not {want!r}")
        return got

    end = p.proj_len()
    for t in range(p.t_entry()):
        for name in BEFORE_ISSUE:
            ask(name, (t,), 0.0)
    for t in [*range(p.t_entry()), end]:
        calls = [(name, (t,), want) for name, want in OUTSIDE_COVER.items()]
        calls += [(name, (t,), 0.0) for name in CARRIED]
        calls += [("pols_if_at", (t, _code(p, timing)), 0.0) for timing in TIMINGS]
        calls += [("claims", (t, _code(p, kind)), 0.0) for kind in KINDS]
        calls += [("claims", (t, None), 0.0)]
        for name, args, want in calls:
            ask(name, args, want)
    read = {name: sorted(t for t in p.cells[name].keys()
                         if not p.t_entry() <= t < end)
            for name in IN_COVER_ONLY}
    read = {name: months for name, months in read.items() if months}
    if read:
        faults.append(f"{where}: evaluated outside cover: {read}")
    last = p.end_mth()
    held = {name: sorted(u for u in p.cells[name].keys() if not 0 <= u <= last)
            for name in BY_POLICY_MONTH}
    held.update({name: sorted(s for s in (k[0] if isinstance(k, tuple) else k
                                          for k in p.cells[name].keys()) if s < 0)
                 for name in BY_ANNIVERSARY})
    held = {name: keys for name, keys in held.items() if keys}
    if held:
        faults.append(f"{where}: evaluated at a policy month it does not have: {held}")
    return faults


def _every_state_months(p):
    """The S months S point ``p``, an ItemSpace of S, is restated at.

    By default the edges of its windows (USLIB-SEC-PLAN.md §5.2, T5): every month to 25,
    through which the first premium's year, the first cash value and the second premium
    run; each anniversary and the month before it and after it to the switch, every fifth
    past it; the last premium, the 払込満了, the switch and the guarantee's end, each with
    the months either side; and the last 13 months.  With ``JPLIB_SEC_FULL=1``, every
    month.  Never a month after every policy has left, past the APL's lapse or a
    commutation of every policy, which :func:`_states` sets aside.
    """
    end, n, paid = p.proj_len(), p.annuitisation_t(), 12 * p.premium_term_y()
    if SEC_FULL:
        months = set(range(1, end))
    else:
        guarantee = n + 12 * p.guar_term_y() if p.payout_form() == "life_guar" else n
        events = (paid - 12, paid, n, guarantee)
        months = {*range(1, 26), *range(end - 13, end),
                  *(at + e for at in events for e in (-1, 0, 1)),
                  *(a + e for a in range(12, end, 12) if a <= n or a % 60 == 0
                    for e in (-1, 0, 1))}
    return sorted(d for d in months if 0 < d < end)


def _left(p, d):
    """Whether every policy of S point ``p`` has left by its month ``d``: its count 0."""
    return p.pols_if(d) == 0.0


def _states(s, points):
    """Each ``(S point, month)`` of :func:`_every_state_months` on ``points`` of ``s``
    whose count is above 0, and each that every policy has left, set aside: ``(reached,
    aside)``."""
    labels = s.Data.model_point_table().index
    reached, aside = [], []
    for key, point_id in zip(point_keys(s), labels):
        if point_id not in points:
            continue
        p = projection(s, key)
        for d in _every_state_months(p):
            (aside if _left(p, d) else reached).append((point_id, d))
    return reached, aside


def _restated(root, s, states, points, edits=None):
    """The twins of ``points`` of ``s`` and a row in force at each of ``states``, ``(S
    point, month)``, built by the generator out of ``s`` into a copy of the product
    directory whose other inputs ``edits`` changes: ``(folder, table)``."""
    spec = dataclasses.replace(SPEC, derived=tuple(states), future=(), derived_refs={})
    table, _ = build_sec_table(spec, s)
    policies = s.Data.model_point_table().loc[list(points), "policy_id"]
    table = table[table["source_policy_id"].isin(policies)]
    return _sec_inputs(root, table, edits), table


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


def _refusals(model):
    """What ``Data`` and ``proj_len()`` refuse of the table ``model`` reads: ``Data``'s
    refusal of the table, or each row's ``proj_len()``'s, each by the line that names it.
    Each row is released once asked (:func:`_release`)."""
    try:
        model.Data.model_point_table()
    except Exception as err:                    # reported, with the rows' states
        return [f"Data: {_raised(err)}"]
    refused = []
    for key in point_keys(model):
        try:
            projection(model, key).proj_len()
        except Exception as err:                # reported, so every row is asked
            refused.append(_raised(err))
        _release(model, key)
    return refused


def _refused_in_force(folder):
    """What ``Data`` and ``proj_len()`` refuse of the table in ``folder``
    (:func:`_refusals`), on a model read for it and closed."""
    model = mx.read_model(folder, name=_name("every"))
    try:
        return _refusals(model)
    finally:
        model.close()


_LEFT = ("policy_count must be above 0 on a policy in force, duration_mth above 0: a "
         "point whose policies have all lapsed, commuted or died owes nothing")


# ---------------------------------------------------------------------------
# The splice: T2, T3 and what their rows show
#
# Every test that reads the splice's models is in this class, whose fixtures they are, so
# that the two models are closed before the committed model is swept (spliced).


class TestTheSplice:
    """T2 and T3 on the splice's grid, and the tests that read its models or its rows'
    records: the rules, the guards on its future rows, the block, the core's reach and
    every state S reaches."""

    # ---------------------------------------------------------------------------
    # T2 -- the splice

    @pytest.mark.parametrize(
        "kind, s_point, month",
        [_case(case, CORE_SPLICES, _case_id(*case)) for case in SPLICES])
    def test_an_in_force_point_continues_its_s_projection(self, request, splice_records,
                                                          kind, s_point, month):
        """Opened with S's state at month d, the point is S from d on, in every cell of S's.

        This is the test that says the opening state is complete: a state column the SEC row
        did not carry, or carried from the wrong instant, would make SEC part from S here,
        and nowhere else, because on a point issued at ``t = 0`` the two clocks coincide and
        the opening state is the issue value.  For the same reason it is the test that
        catches a policy month passed as ``t`` (R1a) and a recursion based at the wrong
        month.  A priced variant's row is compared on the pair of models read on its
        pricing table (:func:`_pair`).  The frame comparisons read SEC row ``t`` against S
        row ``t + d`` in every
        column of ``result_cf`` and ``result_pols`` both reports hold, and fail frames that
        end apart.  The cell comparison then evaluates every cell of S's but
        :data:`SPLICE_EXEMPT`, at every argument S cached inside its own frame from month
        ``d`` on, moved onto SEC's clock: the count at every timing, the annuitant's
        survival, the fund at every anniversary from ``d_0`` and its three timings, the
        balances of the APL, the loan and the dividends, the values net of them, the
        基本年金額, its factors and the commuted value, and every instalment, among them;
        each anniversary value below ``d_0``, and S's 年金原資 on a row valued after the
        switch, is history the row holds at its opening value (:func:`_arg_map`).  Each
        compares to 1e-9 relative with no absolute floor, but the residuals, which keep the
        floor of 1e-9 (:func:`_compare`).  An S cell this model lacked would fail it.  A
        check is a verdict on its frame, and the row's frame is S's from ``d`` on: where S
        decides a verdict at a month before ``d`` (:data:`DECIDED_BEFORE`), S's residual
        is asserted past S's tolerance at that month, and the row's verdict True.

        The months straddle the product's events (:data:`SPLICE_MTHS`,
        :data:`POINT_MTHS`): a balance based at the wrong anniversary moves the next
        anniversary's value and every value read from it; a count carried wrong at the
        switch moves every instalment after it; and a basis read from today's pricing table
        rather than the row would move nothing here, the splice's rows being issued on
        today's, which :class:`TestHistory` holds.  The row is then recorded for the rules
        test and released (:func:`_settle`).
        """
        s, sec = _pair(request, s_point)
        s_proj = _swept(s, s_point)
        key = _row_key(sec, kind, s_point, month)
        sec_proj = projection(sec, key)
        decided = {name: at for (point, name), at in DECIDED_BEFORE.items()
                   if point == s_point and at < month}
        try:
            assert _compare(s_proj, sec_proj, month, SPLICE_EXEMPT | set(decided)) == []
            for name, at in decided.items():
                assert abs(s_proj.cells[f"{name}_resid"](at)) > s_proj.roll_fwd_tol, name
                assert (s_proj.cells[name](), sec_proj.cells[name]()) == (False, True), name
        finally:
            _settle(splice_records, (kind, s_point, month), sec, key)

    # ---------------------------------------------------------------------------
    # T3 -- future new business

    @pytest.mark.parametrize(
        "s_point, k",
        [_case(case, CORE_FUTURES, _case_id("future", case[0], -case[1]))
         for case in FUTURES])
    def test_future_new_business_is_the_s_projection_k_months_on(
            self, spliced, splice_records, s_point, k):
        """Issued k months after the valuation date, the point is S's projection k months
        on.

        SEC rows ``k ..`` are S rows ``0 ..``, ending together at the end of cover, in
        ``result_cf`` and every column of ``result_pols`` S's has, and every cell of S's
        but :data:`FUTURE_EXEMPT` agrees at every argument S cached inside its own frame,
        moved ``k`` later.  Each compares as the splice compares, with no absolute floor
        but on the residuals (:func:`_compare`).  Before issue every column of
        ``result_cf`` and ``result_pols`` is an exact zero, and the policies arrive in
        month ``k`` as new business.

        The last assertions are R1 and D4's base rule made testable.  After the reports, no
        decrement rate or read keyed by an attained age or a policy year has been evaluated
        at a month before issue.  A recursion based at ``t == 0`` rather than at
        ``t_entry()``, or a decrement count that evaluates its rate before asking whether
        the month is in cover, still gives the right numbers.  This is the only test that
        sees the first, and the guard test sees the second too.  The pre-issue rows are
        asserted present before they are asserted zero, in both reports: a frame that opened
        at issue would have none, and its zeros would hold of nothing.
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
    def test_no_cell_is_called_before_the_valuation_date_or_reads_far_ahead(
            self, request, splice_records, grid):
        """R1, its look-back and R2's look-ahead, on the rows T2 and T3 compare: core or
        rest.

        Each is a rule of how the model computes, not of what, so no number shows a breach,
        and on a point issued at ``t = 0`` the two clocks coincide and hide it from T1 too.
        The splice's rows are points in force at every month T2 names, the variants among
        them, and points issued later, and on each the reports, the checks and the full
        sweep are run first (:func:`_rule_breaches`):

        * R1: no cell holds a negative argument, an anniversary ``s`` or an elapsed policy
          month ``u`` among them.  modelx evaluates one without complaint, and a compiled
          cache raises ``IndexError`` below 0 (USLIB-SEC-PLAN.md F4).  A policy month
          turned into ``t`` by subtracting ``duration_mth_init()`` (R1a) goes negative on
          a point in force past it, and a death benefit read at ``duration_mth(t) + 1``
          goes negative before issue.
        * R1's look-back stops at ``t_entry()``: no cell evaluated at a month from
          ``t_entry()`` on read a month before it.  On a point issued later a recursion
          based at ``t == 0`` reads the pre-issue zeros, so no number shows it and no
          argument goes negative.
        * R2's look-ahead: no cell evaluated at month ``t`` read a cell keyed by a month
          beyond ``t + 1``, as modelx's dependency graph records each cached call's
          precedents; this model admits none (:data:`LOOK_AHEAD`).
        * And no call of the full sweep raised: a blank state's reader and the 年金原資 of
          a row in payout, which the full sweep calls where no formula does, are NaN there.

        Each row was scanned by the T2 or T3 case that compared it (:func:`_settle`), and a
        row no case has scanned is scanned here.  The core case covers the core's rows, the
        full case every other row of the full grid, with ``JPLIB_SEC_FULL=1``.  The
        new-business twins in the splice's table are no case's, and are left out: on them
        the clocks coincide, and T1 compares them with S cell by cell.
        """
        cases = [case for case in GRID if (case in CORE_GRID) == (grid == "core")]
        negative, early, ahead, raised, failed = [], [], [], [], []
        for case in cases:
            record, where = _record_of(request, splice_records, case), _case_id(*case)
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
    # Outside cover and the block, on the splice's rows

    @pytest.mark.parametrize("grid", GRIDS)
    def test_the_splice_s_future_rows_hold_their_outside_cover_values(self, spliced, grid):
        """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate,
        on the splice's rows issued after the valuation date
        (:func:`_outside_cover_faults`).

        The committed table's one point issued after the valuation date is the loan point
        issued 13 months on, which
        :func:`test_every_guarded_cell_holds_its_outside_cover_value` scans, so the same
        scan runs on the splice's future rows, every module switched on: by default that
        point and point 5 issued a month on, whose cover ends at the loan's draw, so that
        the draw's month is the month after cover (:data:`GUARD_FUTURES_CORE`), and with
        ``JPLIB_SEC_FULL=1`` every other, the life form issued 25 months on and the
        variants, the APL in payout among them.  Each row is made afresh, on a model that
        evaluates nothing else of it, and released after.
        """
        sec = spliced[1]
        futures = [case for case in _selected(FUTURES, CORE_FUTURES)
                   if (case in GUARD_FUTURES_CORE) == (grid == "core")]
        faults = []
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

        S point 1's twin, the point restated at month 13 and the point issued 12 months on,
        summed as ``run_sec.py --block`` sums them, are indexed 0..551 and equal S's frame
        added to itself moved 13 months earlier and 12 months later.  A model whose frames
        sat on the policy clock would fail it.
        """
        s, sec = spliced
        cases = (("derived", 1, 13), ("future", 1, -12))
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
        expected = pd.concat([sdf, sdf.set_axis(sdf.index - 13).loc[0:],
                              sdf.set_axis(sdf.index + 12)]).groupby(level=0).sum()
        assert list(block.index) == list(range(552))
        assert frame_mismatches(expected, block) == []

    # ---------------------------------------------------------------------------
    # The core grid's reach

    def test_the_core_grid_reaches_every_branch(self, request, splice_records):
        """What the default run's T2 and T3 cases reach, which the full grid only
        multiplies.

        The default run thins the splice to a core (the module docstring), and this test is
        what keeps the thinning from costing a branch.  First, statically, over S's table
        with the variants, each property below holds of some core case: both sexes, both
        payout forms, each certain period and each guarantee, the 税制適格特約 on and off,
        the APL, a death-benefit ratio below 1, every policy commuting and a share of them,
        a 据置期間 and none; and each kind of valuation month: on an anniversary and a
        month off one, inside the premium term, inside the 据置期間, at the switch, in
        payout inside the guarantee and past it, and the last covered month.  And of some
        core future case: issued off the valuation anniversaries and on them, more than a
        year on, both sexes, both payout forms and the APL.

        Then, on the splice's models, of some core row, each of :data:`AT_VALUATION` and
        :data:`IN_FRAME`, what no column of the table shows: every opening-state column in
        use and each kind of valuation instant, and every branch and both sides of every
        ``min`` and ``max`` the full grid reaches, the loan's on each branch of its cap,
        the 据置期間's, which the priced variant alone binds, and payout's.

        Each core row's branches were recorded by the T2 or T3 case that compared it
        (:func:`_settle`), and a row no case has recorded is evaluated here.  With
        ``JPLIB_SEC_FULL=1`` it asks the same of the full grid's rows, which must reach
        nothing the core does not.
        """
        s_table = pd.concat([_s_table_with_variants(), _priced_table()])

        def at(p, column):
            return s_table.at[p, column]

        def life(p):
            return at(p, "payout_form") == "life_guar"

        def n(p):
            return 12 * (int(at(p, "annuity_start_age")) - int(at(p, "issue_age")))

        def paid(p):
            return 12 * int(at(p, "premium_term_y"))

        def guarantee_end(p):
            return n(p) + 12 * int(at(p, "guar_term_y"))

        splices = {
            **{f"sex {x}": (lambda k, p, d, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the certain form": lambda k, p, d: not life(p),
            "the life form": lambda k, p, d: life(p),
            **{f"{y} instalments": (lambda k, p, d, y=y: not life(p)
                                    and int(at(p, "payout_term_y")) == y)
               for y in (5, 10, 15)},
            **{f"a guarantee of {g} years": (lambda k, p, d, g=g: life(p)
                                             and int(at(p, "guar_term_y")) == g)
               for g in (0, 5, 10)},
            "the 税制適格特約": lambda k, p, d: bool(at(p, "tax_rider")),
            "no 税制適格特約": lambda k, p, d: not bool(at(p, "tax_rider")),
            "the APL": lambda k, p, d: bool(at(p, "apl_on")),
            "a death-benefit ratio below 1": lambda k, p, d: at(p, "db_ratio") < 1.0,
            "every policy commuting": lambda k, p, d: at(p, "commute_rate") == 1.0,
            "a share commuting": lambda k, p, d: 0.0 < at(p, "commute_rate") < 1.0,
            "a 据置期間": lambda k, p, d: int(at(p, "defer_gap_y")) > 0,
            "no 据置期間": lambda k, p, d: int(at(p, "defer_gap_y")) == 0,
            "on an anniversary": lambda k, p, d: d % 12 == 0,
            "a month off one": lambda k, p, d: d % 12 != 0,
            "inside the premium term": lambda k, p, d: d < paid(p),
            "inside the 据置期間": lambda k, p, d: paid(p) <= d < n(p),
            "at the switch": lambda k, p, d: d == n(p),
            "in payout": lambda k, p, d: d > n(p),
            "inside the guarantee": lambda k, p, d: life(p) and n(p) < d < guarantee_end(p),
            "past the guarantee": lambda k, p, d: life(p) and d >= guarantee_end(p),
            "in the last covered month": lambda k, p, d: d == COVER[p] - 1,
        }
        futures = {
            "issued off the anniversaries": lambda p, k: k % 12 != 0,
            "issued on them": lambda p, k: k % 12 == 0,
            "issued more than a year on": lambda p, k: k > 12,
            **{f"sex {x}": (lambda p, k, x=x: at(p, "sex") == x) for x in ("M", "F")},
            "the certain form": lambda p, k: not life(p),
            "the life form": lambda p, k: life(p),
            "the APL": lambda p, k: bool(at(p, "apl_on")),
        }
        missing = [what for what, holds in splices.items()
                   if not any(holds(*case) for case in CORE_SPLICES)]
        missing += [what for what, holds in futures.items()
                    if not any(holds(*case) for case in CORE_FUTURES)]
        assert not missing, f"no core case reaches: {missing}"

        reached = set()
        for case in sorted(CORE_GRID):
            reached |= _record_of(request, splice_records, case)["branches"]
        missing = [what for what in (*AT_VALUATION, *IN_FRAME) if what not in reached]
        assert not missing, f"no core row reaches: {missing}"
        if SEC_FULL:
            beyond = set()
            for case in GRID:
                if case not in CORE_GRID:
                    beyond |= _record_of(request, splice_records, case)["branches"]
            assert beyond <= reached, (
                f"the full grid alone reaches: {sorted(beyond - reached)}")

    # ---------------------------------------------------------------------------
    # T5 -- every state S reaches

    def test_every_state_s_reaches_is_accepted_in_force(self, s_model, spliced,
                                                         spliced_drawn, tmp_path):
        """Every state ``Annuity_JP_S`` reaches is a valid opening state (T5), but a row
        every policy has left, which is refused.

        ``Data``'s rules and ``proj_len()``'s hold an opening state to what a policy in
        force can be, so they must accept each state the S model reaches: a rule exercised
        only on the rows the other tests choose could refuse a state S reaches elsewhere
        (D6).  So each point of S is restated in force by the generator at the edges of its
        windows, or with ``JPLIB_SEC_FULL=1`` at every month of its frame
        (:func:`_every_state_months`), into one table beside its twins: ``Data`` reads it,
        and no row's ``proj_len()`` refuses it (USLIB-SEC-PLAN.md §5.2, T5, precised at
        M10).  Every module the splice switches on moves the states, the loan its balance
        and the 基本年金額 it nets, the dividend its accumulation and the 基本年金額 it adds
        to, the dynamic lapse and the commutation the count; so the test runs on each set of
        inputs on which those states differ (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E
        step*), and asserts which states each moves:

        * S as shipped, its nine points, the modules off, as T1 and the committed rows
          read it (``s_model``);
        * the splice's, its points and the six variants with every module switched on, the
          life form's APL in payout among them, and the guarantee of none, whose commuted
          S pays as deaths;
        * the priced variant's, S point 6 on the pricing table that draws the loan whole
          (``spliced_drawn``), the loan at its cap in the 据置期間, which no state of the
          splice's repeats.

        A month every policy has left is set aside: past point 7's APL lapse, from 97, and
        past point 5's commutation of every policy, from 121, S's count is 0 and the row
        owes nothing; the priced variant's policies never all leave.  ``Data`` refuses
        each, naming every point restated there, by its rule that a policy in force counts
        above 0 policies.
        """
        s, drawn = spliced[0], spliced_drawn[0]
        sets = {"shipped": (s_model, list(S_POINTS), None),
                "spliced": (s, list(s.Data.model_point_table().index), SPLICED_EDITS),
                "drawn": (drawn, list(drawn.Data.model_point_table().index), PRICED_EDITS)}
        leaving = {"shipped": {5, 7}, "spliced": {5, 7}, "drawn": set()}
        found, states, aside = {}, {}, {}
        for tag, (model, points, edits) in sets.items():
            reached, left = _states(model, points)
            assert {p for p, _ in left} == leaving[tag], tag
            folder, rows = _restated(tmp_path / tag, model, reached, points, edits)
            assert len(rows) == len(points) + len(reached)
            states[tag] = rows.set_index(["source_policy_id", "source_mth"])
            refused = _refused_in_force(folder)
            if refused:
                found[tag] = f"{len(refused)} refused, first: {refused[:5]}"
            if not left:
                continue
            folder, rows = _restated(tmp_path / f"{tag}_left", model, left, points, edits)
            labels = rows.loc[rows["row_kind"] == "derived", "point_id"].tolist()
            policies = set(rows.loc[rows["row_kind"] == "derived", "source_policy_id"])
            assert policies == {_policy_of(p) for p in leaving[tag]}, tag
            aside[tag] = (_refused_in_force(folder), labels)
        assert not found, found
        assert set(aside) == {"shipped", "spliced"}
        for tag, (refused, labels) in aside.items():
            assert refused == [f"Data: ValueError: {TABLE}: {_LEFT}; it is not at "
                               f"point_id {labels}"], tag
        shipped, splice = states["shipped"], states["spliced"]
        assert _states_apart(shipped, splice) == {
            "policy_count", "loan_pp_init", "div_acc_pp_init", "annuity_amount_pp_init"}
        for column in STATE:
            assert splice[column].notna().any(), column
        # The priced variant against the splice's point 6, its S point, at the months they
        # share: the loan drawn whole moves its balance and the 基本年金額 it nets.
        priced = states["drawn"].rename(index={_policy_of(16): _policy_of(6)}, level=0)
        assert _states_apart(splice, priced) == {"loan_pp_init", "annuity_amount_pp_init"}


# ---------------------------------------------------------------------------
# T5 -- the states S's defects take out of range

# The inputs on which Annuity_JP_S takes a state out of the range a policy in force can
# have, or projects what its contract does not issue, each one of S's points changed in its
# columns alone (model-sec.md, S's own defects; JPLIB-SEC-PLAN.md §6.9, *S's own defects
# met*): as (S point, the columns it changes, the S months it is restated at, the rule of
# Data's that refuses it).  S reads each without a word; the generator restates each from
# S's own run; and Data refuses the restated table by the first of its rules the row
# breaks, naming the row.
#
# commute, point 1 commuting 150% of its policies at the switch, which drives S's count
#   below 0 with every check passing: a row in deferral breaks the commutation's range
#   first; a row in payout its count's, the count below 0;
# guarantee, point 9 guaranteed for 60 years from 65, past ω, of which S pays 58 of 60
#   instalments while its check passes;
# rider, point 1 at five instalments, the 税制適格特約 claimed where its conditions fail,
#   which S's tax_rider() would refuse but no formula calls;
# flag, point 7 with its apl_on blank, which S's bool reads as True;
# text, point 8 with its loan_on written "off", which S's bool reads as True;
# rate, point 8 with its rate_new blank, which S's max(0.0, ·) loses;
# whole, point 1 at an issue age of 30.6, which S's int reads as 30.
_RANGE = "{} must be a number from 0 to 1"
DEFECT_SETS = {
    "commute": (1, {"commute_rate": 1.5}, (300,), _RANGE.format("commute_rate")),
    "commute_paid": (1, {"commute_rate": 1.5}, (421,),
                     "policy_count must be a number, zero or more"),
    "guarantee": (9, {"guar_term_y": 60}, (430, 1000),
                  "annuity_start_age + guar_term_y must be at most the payout table's "
                  "terminal age for the sex, a guarantee that ends inside the frame"),
    "rider": (1, {"payout_term_y": 5}, (125, 425),
              "the zeisei tekikaku tokuyaku, where claimed, needs a premium_term_y of 10 or "
              "more, an annuity_start_age of 60 or more, and a payout_term_y on the certain "
              "form, or a guar_term_y on the life form, of 10 or more"),
    "flag": (7, {"apl_on": float("nan")}, (50,), "apl_on must be True or False, or 0 or 1"),
    "text": (8, {"loan_on": "off"}, (241,), "loan_on must be True or False, or 0 or 1"),
    "rate": (8, {"rate_new": float("nan")}, (125,), "rate_new must be a finite number"),
    "whole": (1, {"issue_age": 30.6}, (125,), "issue_age must be a whole number"),
}


@pytest.mark.parametrize("tag", sorted(DEFECT_SETS))
def test_a_state_s_s_defects_take_out_of_range_is_refused_by_the_first_rule_it_breaks(
        tmp_path, tag):
    """What S reads without a word, restated in force, is refused by name (T5, D6).

    Each set of :data:`DEFECT_SETS` changes one of S's points in its columns alone, and S
    projects it: no rule of S's refuses it, and each state the generator writes from S's
    run is the state S reached.  The SEC table of those rows, the point's twin among them,
    is refused by ``Data``, naming every row of the point, by the first of its rules the
    row breaks, which the set names: the commutation's range before the count it drives
    below 0, which only a row in payout carries.  So no state S's defects reach is read by
    this model, and none is refused by a rule other than the one that names its cause.
    """
    s_point, changes, months, message = DEFECT_SETS[tag]
    table = _s_table().loc[[s_point]]
    for column, value in changes.items():
        table = table.assign(**{column: table[column].astype(object)})
        table.loc[s_point, column] = value
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), model_points=table)
    s = mx.read_model(s_folder, name=_name("defect_s"))
    try:
        proj = _point(s, s_point)
        sweep(proj)
        spec = dataclasses.replace(SEC_SPECS[SEC], derived=tuple((s_point, d) for d in months),
                                   future=(), derived_refs={})
        rows, _ = build_sec_table(spec, s)
    finally:
        _release_all(s)
        s.close()
    if tag == "commute_paid":
        assert (rows.loc[rows["row_kind"] == "derived", "policy_count"] < 0.0).all()
    folder = _sec_inputs(tmp_path / "sec", rows)
    model = mx.read_model(folder, name=_name("defect"))
    try:
        labels = rows["point_id"].tolist()
        if tag == "commute_paid":
            labels = rows.loc[rows["row_kind"] == "derived", "point_id"].tolist()
        _refused(model.Data.model_point_table,
                 f"{TABLE}: {message}; it is not at point_id {labels}")
    finally:
        model.close()


# ---------------------------------------------------------------------------
# D3's closed-form clock and R2's recursions on the committed points, and D5's chains


def test_every_guarded_cell_holds_its_outside_cover_value(sec_model):
    """Outside cover each cell holds :data:`OUTSIDE_COVER`'s value, and reads no rate.

    On every committed point, in every month before issue and in the first month after
    cover, ``t = proj_len()``, which the count's look-ahead reads, the count and its share
    are 0 before issue and at ``t = proj_len()``, as ``Annuity_JP_S``'s
    ``pols_if(proj_len())`` is, and the annuitant's survival is 0 before issue
    (:func:`_outside_cover_faults`).  So afterwards none of :data:`IN_COVER_ONLY` may hold
    a value from outside cover: ``is_active``'s docstring promises that outside cover no
    cell evaluates a rate, and no table is read at an attained age or a policy year the
    policy does not have.  Nor may :data:`BY_POLICY_MONTH` and :data:`BY_ANNIVERSARY` hold
    a policy month or an anniversary before issue, or a month past cover: ``claims``'
    docstring promises that a death or a lapse outside cover reads no value at a policy
    month the policy does not have.  The scan runs on the committed model as swept, so it
    holds the reports and the checks to these promises too, and asks only what the sweep
    did not; the splice's future rows are scanned afresh
    (:meth:`TestTheSplice.test_the_splice_s_future_rows_hold_their_outside_cover_values`).

    Several of these guards change no number the frame shows: once the counts are zero
    outside cover, every cash flow is too, and an unguarded value multiplies a zero
    count.  They are held here because they are what the docstrings promise a caller,
    and because the C step needs them: a table read at an age or a policy year the
    policy does not have would wrap round in a compiled model rather than fail
    (USLIB-SEC-PLAN.md F4, R1).
    """
    table = sec_model.Data.model_point_table()
    faults = []
    for key, point_id in zip(point_keys(sec_model), table.index):
        faults += _outside_cover_faults(projection(sec_model, key), f"point {point_id}")
    assert not faults, (
        f"{len(faults)} faults outside cover, first:\n  " + "\n  ".join(faults[:20]))


# The payout best-estimate factors below 1, its domain's accepted edge and a half, at which
# the terminal age's rate is below 1, so that lives are left at the frame's end in both
# models (model-sec.md, S's own defects).
LEFT_AT_END = (0.0, 0.5)


def _payout_factor(factor):
    """The pricing table with ``mort_be_factor_payout`` at ``factor``."""
    def edit(table):
        return table.assign(value=table["value"].where(
            table["item"] != "mort_be_factor_payout", factor))
    return edit


@pytest.mark.parametrize("factor", LEFT_AT_END)
def test_the_lives_left_at_the_frame_s_end_are_s_below_the_shipped_factor(tmp_path, factor):
    """At a payout ``mort_be_factor`` below 1 the frame leaves lives in force at its end,
    as ``Annuity_JP_S`` does (``model-sec.md``, S's own defects).

    At the shipped factor, 1.10, the payout table's rate at its terminal age is 1, which
    takes every life in its first month, so the life form's frame ends empty
    (:data:`CARRIED`).  Below 1, which the factor's domain accepts, the rate is below 1 and
    the last month's survivors are carried out of the frame, with no cash flow after it:
    S keeps them, and so does this model, which keeps every formula of S's.  On S point 9,
    the life form, and its twin, each read with the pricing table at the factor and the
    expense table at no inflation: the last month's count, deaths and annuitant's survival,
    its ``"AFT_DECR"`` count, and the count and the survival at ``t = proj_len()``, what
    leaves the frame, are S's bit for bit, the count above 0 at 0.5 and the whole of the
    payout's count at 0, where no life dies; and the row restated at S month 1,104, the
    terminal age's first month, read from S at the factor by the generator, continues S as
    the splice compares it (:func:`_compare`).  Every check closes on S and on both rows
    that closes on S as shipped.
    """
    edits = {**SPLICED_EDITS, PRICING: _payout_factor(factor)}
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN),
                           model_points=_s_table().loc[[9]], edits=edits)
    s = mx.read_model(s_folder, name=_name("s_end"))
    try:
        s_proj = projection(s, _key(s, 9))
        _sweep_s(s_proj)
        spec = dataclasses.replace(SPEC, derived=((9, 1104),), future=(), derived_refs={})
        table, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                            name=_name("sec_end"))
        try:
            twin, row = _row(sec, "twin", 9, 0), _row(sec, "derived", 9, 1104)
            end = s_proj.proj_len()
            last = end - 1
            assert twin.proj_len() == end == 1105
            for name, t in (("pols_if", last), ("pols_death", last), ("lives_if", last),
                            ("pols_if", end), ("lives_if", end)):
                assert twin.cells[name](t) == s_proj.cells[name](t), (name, t)
            aft = (twin.pols_if_at(last, _code(twin, "AFT_DECR")),
                   s_proj.pols_if_at(last, _code(s_proj, "AFT_DECR")))
            assert aft[0] == aft[1] == s_proj.pols_if(end) > 0.0
            if factor == 0.0:
                assert s_proj.pols_if(end) == s_proj.pols_if(s_proj.annuitisation_t() + 120)
            assert _compare(s_proj, row, 1104, SPLICE_EXEMPT) == []
            for p in (s_proj, twin, row):
                assert (p.check_pols_roll_fwd(), p.check_lives_roll_fwd(),
                        p.check_net_cf(), p.check_annuity_total()) == (True,) * 4
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


def test_the_policy_clock_is_a_closed_form_and_no_recursion_runs_backward(sec_read):
    """D3 and R2's recursions, on the committed model as it was first swept, cold.

    Both need a model on which nothing had been evaluated yet, which is what the fixture
    held when it made the record asserted here:

    * D3: the policy clock is the closed form.  Called first, ``duration_mth(500)``
      evaluates ``duration_mth`` once, where ``BasicTerm_SE``'s recursion would evaluate
      it at all 501 months from 0.
    * R2: the count's share in payout is the closed form on the share at ``max(n,
      t_entry)``.  On the life-form anchor valued past its guarantee, whose share at the
      valuation date is 1, ``pols_if_frac(12)``, called first, evaluates ``pols_if_frac``
      at 12 alone, the survivors' ratio times 1, where a share read back a month at a time
      would evaluate it at every month from 0.
    * R2's recursions run forward: under modelx's recursion limit lowered to
      :data:`CALL_DEPTH`, every committed point is swept, each column in ascending ``t``.
      A forward recursion, through ``t - 1``, finds the month before already cached and
      stays shallow, but for the fund's chain by anniversary, which a cell of month 0
      opens, the life form's survival, which its first payout month opens at the switch,
      and the payout factor's loop, which :data:`CALL_DEPTH` allows.  A backward
      recursion over the frame, through ``t + 1``, keeps every step within the look-ahead
      but opens a chain as long as the frame, which a compiled model would run on the C
      stack (F7), and fails here.
    """
    record = sec_read[1]
    assert record["duration_mth(500)"] == 500
    assert record["keys"] == [500]
    assert 0.0 < record["pols_if_frac(12)"] < 1.0
    assert record["payout keys"] == [12]
    assert not record["deep"], f"under a recursion limit of {CALL_DEPTH}: {record['deep']}"


# How deep a cold call may run beyond its chain, one cell a month from its month back to
# t_entry() (D5), or three cells an anniversary back to d_0, the fund's own recursion
# through its timings: the cells above the chain and those below it, the first month's
# rates and Data's first reads of its tables.  Measured at M17 on a model just read, at
# the longest cover with every module on, on either form, issued now or 120 months on: a
# cold net_cf in the last month runs 10 cells beyond its chain, the count before new
# business 8, the APL's balance 7, the count's share and the dividends 6, the annuitant's
# survival 5, the loan 4 and the fund 3.  Term's 16, as for uslib's and uklib's Term
# (USLIB-SEC-PLAN.md D5).  Any chain of two cells a month runs a frame's length beyond.
CHAIN_OVERHEAD = 16

# Each chain of the model and the cell that heads it, called cold, each on an ItemSpace
# made afresh: (cell, the timing it takes, or None, and where it is called: "month", the
# frame's last month; "switch", the anniversary of the switch; "year", the last
# anniversary of the frame).  The count, its share recursing through the deferral and
# then reading the annuitant's survival, which recurses to t_entry() on its own; net_cf
# over them, which reaches the 年金原資 and so the fund's chain through the instalment; the
# fund at the switch, three cells a year, av_pp through av_pp_at's two timings, as S
# recurses; and the APL, the loan and the dividends, one cell a year, each reading the
# fund's.
CHAIN_HEADS = (("net_cf", None, "month"), ("pols_if_at", "BEF_NB", "month"),
               ("pols_if_frac", None, "month"), ("lives_if", None, "month"),
               ("av_pp", None, "switch"), ("apl_bal", None, "year"),
               ("loan_pp", None, "year"), ("div_acc_pp", None, "year"))

# The contract's longest covers (held by Data's terminal-age rules and proj_len()):
# issued at issue_age_min, 20, a female point, the life form to the payout table's terminal
# age, 126, 1,273 months, with the APL over seven premiums and a 据置期間 of 33 years, so
# that its balance runs through the payout too; and the certain form with the longest
# deferral, to a start at the deferral table's terminal age, 113, and 13 instalments, 1,272
# months, its fund's chain 93 years.  Every other module is switched on in both
# (SWITCHED_ON), and neither claims the 税制適格特約 where it fails.
YOUNGEST = 20
LONGEST = {"life": {"premium_term_y": 7, "defer_gap_y": 33, "annuity_start_age": 60,
                    "payout_form": "life_guar", "guar_term_y": 10, "apl_on": 1,
                    "tax_rider": 0},
           "certain": {"premium_term_y": 30, "defer_gap_y": 63, "annuity_start_age": 113,
                       "payout_form": "certain", "payout_term_y": 13, "tax_rider": 1}}


def _longest_rows():
    """The longest covers, every module on, issued now and 120 months on, and each row's
    frame and ``t_entry()``.

    S point 8's twin, the female anchor cell, issued at 20 on each form of :data:`LONGEST`
    and every module switched on, and issued now and 120 months on, the shipped
    ``future_horizon_mth``: frames of 1,273 and 1,393 months on the life form and 1,272
    and 1,392 on the certain, whose chains stop at ``t_entry()``.  The shipped tables
    serve each.  Returns ``(rows, frames)``.
    """
    committed = _committed()
    twin = _label(committed, "twin", 8, 0)
    top = committed.index.max()
    rows, frames = [], []
    for i, (form, columns) in enumerate(LONGEST.items()):
        now, later = top + 1 + 2 * i, top + 2 + 2 * i
        pair = committed.loc[[twin, twin]].assign(
            issue_age=YOUNGEST, **columns, **SWITCHED_ON,
            commute_rate=SWITCHED_COMMUTATION).set_axis([now, later])
        rows.append(_set("duration_mth", [later], -120)(pair))
        months = 1273 if form == "life" else 1272
        frames += [(now, months, 0), (later, months + 120, 120)]
    return pd.concat(rows).rename_axis("point_id"), tuple(frames)


# The rows of _longest_rows() the default run calls cold, by months to issue: the rows
# issued 120 months on, the longest frames and the deepest chains; with JPLIB_SEC_FULL=1
# the rows issued now too (J6, as M10 keeps it).
COLD_CORE = frozenset({120})


def _cold_frames():
    """The frames of :func:`_longest_rows` this run calls cold, as it gives them:
    :data:`COLD_CORE`'s by default, and every one with ``JPLIB_SEC_FULL=1`` (J6)."""
    _, frames = _longest_rows()
    return tuple(f for f in frames if SEC_FULL or f[2] in COLD_CORE)


def _deepest_stack(proj, cell, args):
    """The cells on modelx's stack where ``cell(*args)`` on ``proj`` runs deepest, from the
    call down, each by name, as many as the call runs deep; and the cells the stack held
    twice or more at any point of the call, each by name: ``(deepest, recursed)``.

    A chain's deepest path runs through the chain that recurses deepest, and a chain that
    calls another first finds it cached when it recurses through itself.
    """
    mx.start_stacktrace(maxlen=None)
    try:
        proj.cells[cell](*args)
        trace = mx.get_stacktrace(summarize=False)
    finally:
        mx.stop_stacktrace()
    stack, deepest, recursed = [], [], set()
    for event, *rest in trace:
        if event == "ENTER":
            text = next(x for x in rest if isinstance(x, str))
            name = re.search(r"\.(\w+)\(", text).group(1)
            if name in stack:
                recursed.add(name)
            stack.append(name)
            if len(stack) > len(deepest):
                deepest = list(stack)
        else:
            stack.pop()
    return deepest, recursed


def _chain_length(p, cell, args):
    """The length of the chain ``cell(*args)`` heads on ``p``, called cold.

    The annuitant's survival runs one cell a month back to ``t_entry()``.  The count's
    share, and the count and ``net_cf`` over it, run one cell a month back to
    ``t_entry()`` through the deferral; in payout the share is a closed form on the share
    at the switch, month ``tn`` on the valuation clock, so its chain runs from ``tn`` back
    to ``t_entry()``, and on the life form the survival's too, read first as the ratio's
    denominator, then from ``t`` back to ``tn``: the longer of the two.  A point valued in
    payout reads no share of the switch, and on the life form the survival runs from ``t``
    back to ``t_entry()``.  The fund at the switch runs three cells a year back to ``d_0``;
    the APL's balance, on a point with the APL, and the dividends one a year back to
    ``d_0``; and the loan, whose cap from the switch is the 年金原資, read first, the longer
    of the fund's chain to the switch and its own, one a year back to its draw.
    ``net_cf`` reaches the fund's chain through the instalment, shorter than the count's on
    every row it is called on.
    """
    s, d0, n = args[0], p.duration_init(), p.annuitisation_y()
    if cell == "av_pp":
        return 3 * (min(s, n) - d0)
    if cell == "apl_bal":
        return s - d0 if p.apl_on() else 0
    if cell == "div_acc_pp":
        return s - d0
    if cell == "loan_pp":
        return max(3 * (n - d0), s - int(p.pricing_basis("loan_draw_year")))
    entry, life = p.t_entry(), p.payout_form() == "life_guar"
    tn = p.annuitisation_t() - p.duration_mth_init()
    if cell == "lives_if" or s <= tn:
        return s - entry
    if tn < 0:
        return s - entry if life else 0
    return max(tn - entry, s - tn) if life else tn - entry


@pytest.fixture(scope="class")
def cold_calls(tmp_path_factory):
    """Each of :data:`CHAIN_HEADS` called cold in the last month, or at the last
    anniversary, of each row of :func:`_longest_rows` this run calls
    (:func:`_cold_frames`), under modelx's stack trace: ``{(label, cell): (proj_len,
    t_entry, args, chain, stack, recursed)}``, ``chain`` its length
    (:func:`_chain_length`), ``stack`` the cells on the call's deepest path, from the call
    down, and ``recursed`` the cells the stack held twice or more at any point of the call
    (:func:`_deepest_stack`).

    One model is read for each row, and each call is made on an ItemSpace of its own, made
    afresh and released once called (:func:`_release`), so that nothing of the row is
    cached as the call starts and its chain runs its whole length; the first call on each
    model pays Data's first reads of its tables too, which :data:`CHAIN_OVERHEAD` allows,
    and the model is closed once its row's calls are made.  Scoped to
    :class:`TestTheColdChains`, whose two tests read the same calls, which are made once
    and dropped as the class ends.
    """
    rows, _ = _longest_rows()
    folder = _sec_inputs(tmp_path_factory.mktemp("cold"), rows)
    calls = {}
    limit = mx.get_recursion()
    mx.set_recursion(5000)
    with warnings.catch_warnings():
        # modelx warns as its stack trace starts and stops, which is all this does with it.
        warnings.filterwarnings("ignore", "call stack trace", UserWarning)
        try:
            for label, _, _ in _cold_frames():
                model = mx.read_model(folder, name=_name("cold"))
                try:
                    key = _key(model, label)
                    for cell, timing, where in CHAIN_HEADS:
                        p = projection(model, key)
                        last = {"month": p.proj_len() - 1, "switch": p.annuitisation_y(),
                                "year": p.proj_years() - 1}[where]
                        args = (last,) if timing is None else (last, _code(p, timing))
                        calls[label, cell] = (p.proj_len(), p.t_entry(), args,
                                              _chain_length(p, cell, args),
                                              *_deepest_stack(p, cell, args))
                        del p
                        _release(model, key, collect=True)
                finally:
                    model.close()
        finally:
            mx.set_recursion(limit)
    return calls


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
    formula may format text, the docstring and those constants apart: no f-string, no call
    of :data:`TEXT_CALLS` or :data:`TEXT_METHODS` and no name of the first, and no ``+``
    or ``%`` with text either side (:func:`_is_text`).  A ``+`` on numbers,
    ``duration_mth_init() + t``, formats none.  uklib's form also refuses every other
    string constant.  At stage E this model's timings and kinds are strings,
    ``"BEF_NB"`` and ``"DEATH"``, which its chain cells compare, so that half waits for
    the C step, which makes them int codes.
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


# The cells the chains recurse through: the count's share, the annuitant's survival, the
# fund and its timings, and the three balances.  Each must be among those the test below
# checks.
CHAIN_CELLS = frozenset({"pols_if_frac", "lives_if", "av_pp", "av_pp_at", "apl_bal",
                         "loan_pp", "div_acc_pp"})


class TestTheColdChains:
    """The chains called cold (:func:`cold_calls`): how deep each runs, and that no cell
    one recurses through formats a refusal."""

    def test_every_chain_runs_one_cell_a_month_from_a_cold_start(self, cold_calls):
        """Called cold, each chain runs one cell a month back to ``t_entry()``, or three an
        anniversary back to ``d_0``, no more (D5); the count's share in payout runs its
        chain from the switch, a closed form on the share there.

        No number shows how deep a chain runs, and a compiled model runs it on the C stack,
        so a chain of two cells a month, which gives the same numbers, needs twice the stack
        on every platform (F7).  On an ItemSpace made afresh nothing is cached, so modelx's
        stack trace counts how deep a call runs, against its chain's length
        (:func:`_chain_length`) and :data:`CHAIN_OVERHEAD` more: each of
        :data:`CHAIN_HEADS` in the last month of the frame, or at the last anniversary,
        each on an ItemSpace of its own, at the longest cover of each payout form, issued
        at 20 with every module on, now and 120 months on (:func:`_longest_rows`,
        :func:`cold_calls`), each row's frame asserted first, as uslib's §7.5 *Record —
        M5* and uklib's M1 ask: by default the rows issued 120 months on, the longest
        frames (:data:`COLD_CORE`).  The fund's chain is three cells a year, ``av_pp``
        through ``av_pp_at``'s two timings, :mod:`~.Annuity_JP_S`'s own recursion.
        """
        found = []
        for label, months, entry in _cold_frames():
            for cell, _, _ in CHAIN_HEADS:
                frame, first, args, chain, stack, _ = cold_calls[label, cell]
                assert (frame, first) == (months, entry), label
                depth = len(stack)
                if not chain <= depth <= chain + CHAIN_OVERHEAD:
                    found.append(f"point {label}: {cell}{args} cold runs {depth} cells "
                                 f"deep, where its chain is {chain} and "
                                 f"{CHAIN_OVERHEAD} more are allowed")
        assert not found, found

    def test_no_cell_a_chain_recurses_through_formats_a_refusal(self, cold_calls,
                                                                sec_model):
        """No cell a cold call's deepest path holds more than once formats a refusal
        (JPLIB-SEC-PLAN.md §0, after UKLIB-SEC-PLAN.md's M10).

        A compiled cell's C frame holds the code that formats each of its messages, whether
        a run reaches it or not, and a chain holds a frame of each cell it recurses through
        at each level.  On CI's Ubuntu runner, a refusal formatted inside ``Term_UK_SEC``'s
        recursive waiver cell had its cold call at the longest cover need 512 KiB to 1 MiB
        of C stack, and 256 to 384 once the cell held none (UKLIB-SEC-PLAN.md K12).  So
        every refusal of this model whose message is formatted sits in a cell no chain
        recurses through: ``proj_len()``, which every report reads first, and
        ``mort_rate_at_age``, which names an age below its table, held once at a chain's
        foot.  At the longest covers, each of :data:`CHAIN_HEADS` is called cold
        (:func:`cold_calls`).  A cell the stack held twice or more at any point of the call
        is one a chain recurses through, on the deepest path or on a chain that runs once
        the deepest is cached; none of them may raise other than one exception on one
        string constant, nor format text anywhere in its formula (:func:`_text_faults`):
        the frame holds a message's code whether or not its branch runs.
        :data:`CHAIN_CELLS` must be among the cells checked, or the test would check less
        than it says.
        """
        found, checked = [], set()
        for label, _, _ in _cold_frames():
            for cell, _, _ in CHAIN_HEADS:
                _, _, args, chain, stack, recursed = cold_calls[label, cell]
                assert len(stack) >= chain, (label, cell, len(stack))
                checked |= recursed
                for name in sorted(recursed):
                    faults = _text_faults(sec_model.Projection.cells[name])
                    if faults:
                        found.append(f"point {label}: {cell}{args}: {name}, which the call "
                                     f"recurses through, formats text: {faults}")
        assert CHAIN_CELLS <= checked, sorted(checked)
        assert not found, found


# ---------------------------------------------------------------------------
# T4 -- the count algebra
#
# BEF_DECR == BEF_NB + pols_new_biz, at every t of every point, is a convention
# (test_new_business_joins_the_count_before_decrements), and is not repeated here.


def test_the_count_rolls_forward_through_new_business_and_decrements(sec_model):
    """The count leaves month t by its deaths, lapses, commutations and maturities, and by
    nothing else.

    On every committed point and at every ``t`` of its frame, the count weighting month
    ``t``, ``pols_if_at(t, "BEF_DECR")``, less the count carried into ``t + 1``,
    ``pols_if_at(t + 1, "BEF_NB")``, is the four outflows of month ``t``, to 1e-12 of a
    policy: on the life form the guarantee's deaths fall in its last month, and the
    certain form's last instalment matures the contract.  The count carried into the next
    month is exactly the end-of-month count, ``pols_if_at(t, "AFT_DECR")``, in every month,
    the last among them, where at the shipped References it is 0: the certain form has
    matured, and on the life form the mortality cap binds at the terminal age, every life
    dying in its first month.

    ``result_pols()`` sets the same movement out row by row, in :data:`RESULT_POLS`'s
    columns, indexed by ``t`` over the frame: ``pols_if`` at ``t + 1`` is ``pols_if`` less
    the outflows at ``t``, plus the new business of ``t + 1``, and row 0 opens from
    ``pols_if_init()``.
    """
    table = sec_model.Data.model_point_table()
    for key, point_id in zip(point_keys(sec_model), table.index):
        p = projection(sec_model, key)
        bef_nb, bef_decr, aft = (_code(p, c) for c in ("BEF_NB", "BEF_DECR", "AFT_DECR"))
        last = p.proj_len() - 1
        for t in range(p.proj_len()):
            out = (p.pols_death(t) + p.pols_lapse(t) + p.pols_commute(t)
                   + p.pols_maturity(t))
            moved = p.pols_if_at(t, bef_decr) - p.pols_if_at(t + 1, bef_nb)
            assert moved == pytest.approx(out, abs=1e-12), (point_id, t)
            assert p.pols_if_at(t, aft) == p.pols_if_at(t + 1, bef_nb), (point_id, t)
        assert p.pols_if_at(last, aft) == 0.0 and p.pols_if_at(last + 1, bef_nb) == 0.0
        pols = p.result_pols()
        assert list(pols.columns) == RESULT_POLS, point_id
        assert pols.index.name == "t" and list(pols.index) == list(range(p.proj_len()))
        carried = (pols["pols_if"] - pols[list(OUTFLOWS)].sum(axis=1)).shift(1)
        expected = carried.fillna(p.pols_if_init()) + pols["pols_new_biz"]
        assert ((pols["pols_if"] - expected).abs() <= 1e-12).all(), point_id


# What T4 multiplies policy_count by: not a whole number, because a count of policies need
# not be one, so that a flow which read the count as whole policies would not follow it.
COUNT_FACTOR = 2.5

# The rows T4 scales by default, as (row_kind, S point, source_mth), between them nonzero
# in every counted cell with every module switched on that needs no state the row lacks:
# the anchor cell at 125, in its premium term, its loan drawn at t = 115, its switch, its
# commutation and its ten instalments and its maturity all in the frame, nonzero in every
# one but pols_new_biz, as every row in force before its draw is; and the loan point issued
# 13 months on, nonzero in every one but pols_if_init, as every row issued at or after the
# valuation date is, a twin among them.  Every other row, the twins among them, is scaled
# on the full grid (J6).
COUNT_CORE = (("derived", 1, 125), ("future", 8, -13))

# The counted cells that are a difference of scaled amounts, whose sides round apart where
# they nearly cancel, so that T4 holds them to 1e-12 of their largest magnitude on the
# point rather than of each value (USLIB-SEC-PLAN.md §5.2, T4, precised at its M4): net_cf,
# premiums less outgo, which crosses 0 where the instalments overtake the premiums.
CANCELLING = frozenset({"net_cf"})


def _switched(table):
    """The committed ``table`` with every module that ships off switched on where the row
    needs no state it lacks: a declared dividend, the new-business rate above the rate at
    issue and a partial commutation on every row, and the 契約者貸付 on every row valued at
    or before its draw, the loan point's rows keeping theirs."""
    loan = table["loan_on"].astype(bool) | (table["duration_mth"] <= 12 * 20)
    commute = table["commute_rate"].where(table["commute_rate"] != 0.0,
                                          SWITCHED_COMMUTATION)
    return table.assign(div_rate=SWITCHED_ON["div_rate"], rate_new=SWITCHED_ON["rate_new"],
                        commute_rate=commute, loan_on=loan.astype(int))


@pytest.mark.parametrize("grid", GRIDS)
def test_scaling_the_count_scales_every_flow_and_no_per_policy_value(tmp_path, grid):
    """``policy_count`` is a weight: 2.5 times the count, 2.5 times every flow, the same per
    policy.

    The committed table with every module that ships off switched on (:func:`_switched`),
    and a copy of it with every count multiplied by :data:`COUNT_FACTOR`, are read side by
    side: the modules are columns, so that every flow is nonzero on some point, the loan is
    drawn, the dividends add to the 基本年金額 and a share commutes.  On every point
    ``result_cf`` and the counts of ``result_pols`` are 2.5 times the switched table's,
    element by element, to 1e-12 relative: a scaled count is a computed float, which may
    come back from the CSV within two ulps (``jp_sec_support``'s module docstring).  The
    per-policy columns, :data:`PER_POLICY`, are the switched table's exactly: the
    annuitant's survival, the four rates and the three values.  So is every other cell of
    :data:`COUNTED`, at every argument the sweep of the switched table's point cached,
    :data:`CANCELLING`'s to 1e-12 of its largest magnitude on the point, where it crosses
    0: the count at each timing and the claims of each kind, which no report shows, and the
    residuals, a rounding about 0 on that many policies, to the residuals' floor of 1e-9;
    and the count in force at the valuation date, ``pols_if_init()``, which no formula of
    this model reads, asked once.
    And every cell outside :data:`COUNTED` (the share, the survival, the fund and the
    balances, the 基本年金額 and its factors, every rate, both clocks, the flags) agrees bit
    for bit at every argument that sweep cached.  So a flow that dropped the count, or read
    it as whole policies, which a table of counts of 1 hides from every comparison with S
    and a count doubled hides here, fails.  Each counted cell but the residuals is nonzero
    on some point of the core.  The default run scales the core's rows and
    ``JPLIB_SEC_FULL=1`` every other (:data:`GRIDS`).
    """
    table = _switched(_committed())
    rows = _rows_of(table, COUNT_CORE, grid)
    base = mx.read_model(_sec_inputs(tmp_path / "base", table), name=_name("counted"))
    scaled = mx.read_model(_sec_inputs(tmp_path / "scaled", table.assign(
        policy_count=COUNT_FACTOR * table["policy_count"])), name=_name("scaled"))
    counted = sorted(COUNTED - set(REPORTS))
    nonzero = set()
    try:
        for key, scaled_key, label in zip(point_keys(base), point_keys(scaled),
                                          table.index):
            if label not in rows:
                continue
            one, many = projection(base, key), projection(scaled, scaled_key)
            _sweep_s(one)
            one.pols_if_init()          # which no formula reads, asked so that it is held
            for report in REPORTS:
                b, d = one.cells[report](), many.cells[report]()
                assert d.index.equals(b.index) and list(d.columns) == list(b.columns)
                flows = [c for c in b.columns if c not in PER_POLICY[report]]
                want = COUNT_FACTOR * b[flows]
                scale = want.abs().copy()
                for c in CANCELLING & set(flows):
                    scale[c] = scale[c].max()
                bad = ((d[flows] - want).abs() > 1e-12 * scale).any()
                assert not bad.any(), (key, report, list(bad[bad].index))
                rates = list(PER_POLICY[report])
                assert d[rates].equals(b[rates]), (key, report)
            for name in counted:
                floor = 1e-9 if name in RESIDUALS else 0.0
                keys = _cached_args(one.cells[name])
                wants = [COUNT_FACTOR * one.cells[name](*args) for args in keys]
                largest = max((abs(w) for w in wants), default=0.0)
                for args, want in zip(keys, wants):
                    got = many.cells[name](*args)
                    scale = largest if name in CANCELLING else abs(want)
                    assert abs(got - want) <= floor + 1e-12 * scale, (
                        key, name, args, got, want)
                    if want != 0.0 and name not in RESIDUALS:
                        nonzero.add(name)
            assert twin_mismatches(one, many, exempt=TWIN_EXEMPT_DEFAULT | COUNTED,
                                   rtol=0.0, atol=0.0) == []
            _release(base, key)
            _release(scaled, scaled_key)
    finally:
        scaled.close()
        base.close()
    if grid == "core":
        want = set(counted) - RESIDUALS
        assert want <= nonzero, f"0 on every point: {sorted(want - nonzero)}"


# The rows the ten-million-policy test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the life-form anchor's twin, its frame the longest of
# the table's; the anchor cell at 420, its switch and its commutation in month 0; and the
# loan point issued 13 months on.  On the core each scaled residual's largest exceeds its
# unscaled tolerance.  Every other row runs on the full grid (J6).
TEN_MILLION_CORE = (("twin", 9, 0), ("derived", 1, 420), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_the_checks_close_on_ten_million_policies(tmp_path, grid):
    """The checks whose residuals count policies scale their tolerances with the count,
    and close at 1e7.

    A residual is rounding on that many policies, so ``check_pols_roll_fwd`` holds its
    residual to ``roll_fwd_tol``, 1e-10, times ``max(policy_count(), 1)``, and
    ``check_net_cf`` to ``roll_fwd_tol`` times ``max(premium_pp(), 1)`` times the same,
    where ``Annuity_JP_S``'s tolerances are a policy's: at the counts the other tests use,
    one policy or less, the two are one.  The other checks are per policy, and do not
    move.  So the committed points are projected from a copy where each counts ten million
    policies, the core's rows by default and every other with ``JPLIB_SEC_FULL=1``
    (:data:`TEN_MILLION_CORE`, :data:`GRIDS`): every check closes on each, and on some
    point of the core the largest residual of each of the two exceeds its unscaled
    tolerance, so the scaling is what closes it (USLIB-SEC-PLAN.md §5.2, T4, precised at
    M10).
    """
    table = _committed()
    rows = _rows_of(table, TEN_MILLION_CORE, grid)
    model = mx.read_model(_sec_inputs(tmp_path, table.assign(policy_count=1e7)),
                          name=_name("ten_million"))
    checks = ("check_pols_roll_fwd", "check_lives_roll_fwd", "check_fund", "check_cv_cap",
              "check_annuity_total", "check_net_cf", "check_mort_graduation")
    past = set()
    try:
        for key, point_id in zip(point_keys(model), table.index):
            if point_id not in rows:
                continue
            p = projection(model, key)
            assert p.policy_count() == 1e7
            for check in checks:
                assert getattr(p, check)() is True, (point_id, check)
            n, tol = p.proj_len(), p.roll_fwd_tol
            worst = {
                "check_pols_roll_fwd_resid": max(
                    abs(p.check_pols_roll_fwd_resid(t)) for t in range(n)) - tol,
                "check_net_cf_resid": max(
                    abs(p.check_net_cf_resid(t)) for t in range(n))
                - tol * max(p.premium_pp(), 1.0)}
            past |= {check for check, over in worst.items() if over > 0.0}
            _release(model, key)
    finally:
        model.close()
    if grid == "core":
        assert past == {"check_pols_roll_fwd_resid", "check_net_cf_resid"}, past


# ---------------------------------------------------------------------------
# T5 -- validation
#
# Each malformed table is the committed one with one fault.  The checks run over the whole
# table as it is read, in Data, and the message names the file it read and the column or
# every point at fault.  A blank cell reads as NaN, and so does a text cell once the checks
# coerce the column to numbers, so each is refused as a count, a duration or a state that
# is not a number.  The repeated point_id holds another policy under the same label, as a
# bad extract would, so that the check must look at the labels and not at whole rows.  The
# point_ids are the committed table's: 1 to 9 the twins of S's points; 10 to 14 the anchor
# cell at 125, 360, 420, 431 and 527; 15, point 2 at 200; 16, point 3 at 168; 17 to 19, the
# life-form point 4 at 245, inside its guarantee, 365, past it, and 864, its last month;
# 20, point 5 at its switch, 120; 21, point 6 at 250; 22 to 24, the APL point at 30, 50 and
# 96; 25 and 26, the loan point at 241 and 425; 27 to 29, the life-form anchor at 430, 541
# and 1,104; and 30, the loan point issued 13 months on.  A {file} in a message is the
# file's name: every case is read by one model, from a file of its own, labelled otherwise
# than by position (the malformed fixture).  Each range is held one float past its edge,
# ``math.nextafter``, which pandas' default parser reads back exactly here.

ALL_POINTS = list(range(1, 31))
assert ALL_POINTS == list(_committed().index)

# The float next below 0 and next above 1, the first values outside a share's range or a
# domain from 0 (the parser reads each back exactly).
_BELOW = math.nextafter(0.0, -1.0)
_ABOVE = math.nextafter(1.0, 2.0)


def _drop(column):
    return lambda table: table.drop(columns=column)


def _rule(what, points):
    return f"{{file}}: {what}; it is not at point_id {points}"


def _flag(column, points):
    return _rule(f"{column} must be True or False, or 0 or 1", points)


def _present(column, domain, what, points):
    return _rule(f"{column} must be {domain} {what}", points)


def _blank(column, what, points):
    return _rule(f"{column} must be blank but {what}, where no formula reads it", points)


_FINITE = "a finite number, 0 or more"
_APL = ("on a point with apl_on valued at its first anniversary or later, duration_mth 12 "
        "or more")
_LOAN = ("on a point with loan_on valued after the draw, duration_mth above 12 "
         "loan_draw_year, 240")
_DIV = ("on a point valued at its first anniversary or later, duration_mth 12 or more, "
        "and at or before the switch, 12 (annuity_start_age - issue_age)")
_AMOUNT = ("on a point valued after the switch, duration_mth above 12 (annuity_start_age "
           "- issue_age)")
_SURV = ("on a life-form point valued after the switch inside its guarantee, duration_mth "
         "above 12 (annuity_start_age - issue_age) and below that plus 12 guar_term_y")
_RIDER = ("the zeisei tekikaku tokuyaku, where claimed, needs a premium_term_y of 10 or "
          "more, an annuity_start_age of 60 or more, and a payout_term_y on the certain "
          "form, or a guar_term_y on the life form, of 10 or more")
_SUM_AGE = "annuity_start_age must be issue_age + premium_term_y + defer_gap_y"

MALFORMED = [
    *[(f"no {column} column", _drop(column), f"{{file}} has no {column} column")
      for column in ("policy_count", "duration_mth", *BASIS, *STATE)],
    # A label is read by its value, as the family's compiled models read it: each that is
    # not a whole number below 2**53 in size is named, as the file writes it.
    ("a point_id with a fraction", lambda t: t.rename(index={12: 12.5}),
     "{file}: point_id must be a whole number; [12.5] is not"),
    ("two point_ids with fractions", lambda t: t.rename(index={12: 12.5, 20: 20.25}),
     "{file}: point_id must be a whole number; [12.5, 20.25] is not"),
    ("a text point_id", lambda t: t.rename(index={13: "p13"}),
     "{file}: point_id must be a whole number; ['p13'] is not"),
    ("a blank point_id", lambda t: t.rename(index={14: float("nan")}),
     "{file}: point_id must be a whole number; [nan] is not"),
    ("a point_id of 2**53", lambda t: t.rename(index={15: 2 ** 53}),
     f"{{file}}: point_id must be below 2**53 in size; [{2 ** 53}] is not"),
    ("a repeated point_id",
     lambda t: pd.concat([t, t.loc[[10]].assign(policy_id="JP-ANN-9099")]),
     "{file}: point_id [10] appears more than once"),
    ("a blank policy_id", _set("policy_id", [5], float("nan")),
     _rule("policy_id must be text", [5])),
    ("policy_ids written as numbers",
     lambda t: t.assign(policy_id=range(1001, 1001 + len(t))),
     _rule("policy_id must be text", ALL_POINTS)),
    ("a negative count", _set("policy_count", [10], _BELOW),
     _rule("policy_count must be a number, zero or more", [10])),
    ("a blank count", _set("policy_count", [11], float("nan")),
     _rule("policy_count must be a number, zero or more", [11])),
    ("two bad counts", _set("policy_count", [10, 12], -1.0),
     _rule("policy_count must be a number, zero or more", [10, 12])),
    ("a text count", _set("policy_count", [13], "abc"),
     _rule("policy_count must be a number, zero or more", [13])),
    ("an infinite count", _set("policy_count", [13], float("inf")),
     _rule("policy_count must be a number, zero or more", [13])),
    ("a fractional duration", _set("duration_mth", [10], 125.5),
     _rule("duration_mth must be a whole number of months", [10])),
    ("a blank duration", _set("duration_mth", [30], float("nan")),
     _rule("duration_mth must be a whole number of months", [30])),
    ("a text duration", _set("duration_mth", [12], "x2"),
     _rule("duration_mth must be a whole number of months", [12])),
    # numpy casts a float past int64 to the least int64, a policy issued 2**63 months on,
    # without a word: the table refuses it first.
    ("a duration past int64", _set("duration_mth", [10], 1e19),
     _rule("duration_mth must be below 2**53 months", [10])),
    ("durations of 2**53 months at two points", _set("duration_mth", [10, 12], 2.0 ** 53),
     _rule("duration_mth must be below 2**53 months", [10, 12])),
    # Every policy of the point has left: past point 7's APL lapse, or point 5's
    # commutation of every policy, S's count is 0, and the row owes nothing.
    ("a count of 0 in force", _set("policy_count", [24, 26], 0.0), _rule(_LEFT, [24, 26])),
    ("issued beyond the horizon", _set("duration_mth", [30], -121),
     _rule("duration_mth must be -120 or more, a policy issued at most 120 months after "
           "the valuation date", [30])),
    # Annuity_JP_S reads each flag with bool(), which reads a blank, NaN, as True and any
    # text, "0" and "False" among it, as True too.  A blank or a number leaves the column's
    # other cells numbers as read; a text cell makes the whole column text as it is read,
    # every cell of which bool() would misread, so every point is named.
    ("a blank flag", _set("apl_on", [7], float("nan")), _flag("apl_on", [7])),
    ("a flag written yes", _set("tax_rider", [3], "yes"), _flag("tax_rider", ALL_POINTS)),
    ("a flag of 2", _set("loan_on", [4], 2), _flag("loan_on", [4])),
    # A row breaking two rules is refused by the first, so that the rules' order is held.
    ("a flag of 2 and an unknown sex",
     _then(_set("loan_on", [4], 2), _set("sex", [4], "X")), _flag("loan_on", [4])),
    ("a flag of a half", _set("apl_on", [1], 0.5), _flag("apl_on", [1])),
    ("an unknown sex", _set("sex", [2], "X"), _rule("sex must be M or F", [2])),
    ("an unknown payout form", _set("payout_form", [3], "joint"),
     _rule("payout_form must be certain or life_guar", [3])),
    ("a fractional issue age", _set("issue_age", [1], 30.5),
     _rule("issue_age must be a whole number", [1])),
    ("a blank issue age", _set("issue_age", [2], float("nan")),
     _rule("issue_age must be a whole number", [2])),
    ("an issue age of 2**53", _set("issue_age", [1], 2.0 ** 53),
     _rule("issue_age must be below 2**53 in size", [1])),
    ("a text premium term", _set("premium_term_y", [2], "ten"),
     _rule("premium_term_y must be a whole number", [2])),
    ("a fractional guarantee", _set("guar_term_y", [4], 9.5),
     _rule("guar_term_y must be a whole number", [4])),
    ("a payout term of 2**53", _set("payout_term_y", [1], 2.0 ** 53),
     _rule("payout_term_y must be below 2**53 in size", [1])),
    ("a start age that is not the sum", _set("annuity_start_age", [1], 66),
     _rule(_SUM_AGE, [1])),
    ("a negative premium term",
     _then(_set("premium_term_y", [3], -1), _set("defer_gap_y", [3], 16)),
     _rule("premium_term_y must be 0 or more", [3])),
    ("a negative 据置期間",
     _then(_set("defer_gap_y", [1], -1), _set("premium_term_y", [1], 36)),
     _rule("defer_gap_y, the sueoki kikan, must be 0 or more", [1])),
    ("no instalment", _set("payout_term_y", [2], 0),
     _rule("payout_term_y must be 1 or more", [2])),
    ("a negative guarantee", _set("guar_term_y", [4], -1),
     _rule("guar_term_y must be 0 or more", [4])),
    ("a premium of 0", _set("premium_pp", [1], 0.0),
     _rule("premium_pp must be a number above 0", [1])),
    ("a blank premium", _set("premium_pp", [2], float("nan")),
     _rule("premium_pp must be a number above 0", [2])),
    ("an infinite premium", _set("premium_pp", [3], float("inf")),
     _rule("premium_pp must be a number above 0", [3])),
    ("a death-benefit ratio past 1", _set("db_ratio", [6], _ABOVE),
     _rule("db_ratio must be a number from 0 to 1", [6])),
    ("a blank death-benefit ratio", _set("db_ratio", [1], float("nan")),
     _rule("db_ratio must be a number from 0 to 1", [1])),
    ("a commutation past 1", _set("commute_rate", [5], _ABOVE),
     _rule("commute_rate must be a number from 0 to 1", [5])),
    ("a negative commutation", _set("commute_rate", [1], _BELOW),
     _rule("commute_rate must be a number from 0 to 1", [1])),
    ("a negative dividend", _set("div_rate", [8], _BELOW),
     _rule("div_rate must be a number, 0 or more", [8])),
    ("a blank dividend", _set("div_rate", [2], float("nan")),
     _rule("div_rate must be a number, 0 or more", [2])),
    ("an infinite dividend", _set("div_rate", [2], float("inf")),
     _rule("div_rate must be a number, 0 or more", [2])),
    ("a blank new-business rate", _set("rate_new", [3], float("nan")),
     _rule("rate_new must be a finite number", [3])),
    ("an infinite new-business rate", _set("rate_new", [1], -float("inf")),
     _rule("rate_new must be a finite number", [1])),
    ("the rider at five instalments", _set("payout_term_y", [1], 5), _rule(_RIDER, [1])),
    ("the rider at nine premiums",
     _then(_set("premium_term_y", [5], 9), _set("defer_gap_y", [5], 1)),
     _rule(_RIDER, [5])),
    ("the rider on a guarantee of five years", _set("guar_term_y", [9], 5),
     _rule(_RIDER, [9])),
    ("the rider from 59",
     _then(_set("premium_term_y", [3], 14), _set("annuity_start_age", [3], 59)),
     _rule(_RIDER, [3])),
    ("a guarantee past the payout table's terminal age", _set("guar_term_y", [9], 58),
     _rule("annuity_start_age + guar_term_y must be at most the payout table's terminal "
           "age for the sex, a guarantee that ends inside the frame", [9])),
    ("a certain period past the payout table's terminal age", _set("payout_term_y", [1], 58),
     _rule("annuity_start_age + payout_term_y must be at most the payout table's terminal "
           "age for the sex, so that the certain form's cover is no longer than the life "
           "form's", [1])),
    ("a start past the deferral table's terminal age",
     _then(_set("defer_gap_y", [1], 50), _set("annuity_start_age", [1], 110)),
     _rule("annuity_start_age must be at most the death_cover_2018 table's terminal age "
           "for the sex, past which the fund's recursion divides by 0", [1])),
    ("a negative deferral rate", _set("int_rate_defer", [1], _BELOW),
     _rule(f"int_rate_defer must be {_FINITE}", [1])),
    ("a blank payout rate", _set("int_rate_payout", [2], float("nan")),
     _rule(f"int_rate_payout must be {_FINITE}", [2])),
    ("an infinite loan rate", _set("loan_rate", [8], float("inf")),
     _rule(f"loan_rate must be {_FINITE}", [8])),
    ("a survival past 1", _set("lives_if_init", [10], _ABOVE),
     _rule("lives_if_init must be a number from 0 to 1", [10])),
    ("a negative survival", _set("lives_if_init", [11], _BELOW),
     _rule("lives_if_init must be a number from 0 to 1", [11])),
    ("a blank survival", _set("lives_if_init", [12], float("nan")),
     _rule("lives_if_init must be a number from 0 to 1", [12])),
    ("a survival below 1 on new business", _set("lives_if_init", [1, 30], 0.9),
     _rule("lives_if_init must be 1 on a policy not yet in force, duration_mth 0 or less",
           [1, 30])),
    ("an annuitant dead in deferral and past the guarantee",
     _set("lives_if_init", [10, 12, 18], 0.0),
     _rule("lives_if_init must be above 0 on a point valued at or before the switch, 12 "
           "(annuity_start_age - issue_age), and on a life-form point valued at or after "
           "its guarantee's end, where an annuitant who has died leaves no contract",
           [10, 12, 18])),
    ("an annuitant dead at the guarantee's end",
     _then(_set("duration_mth", [28], 540), _set("lives_if_init", [28], 0.0)),
     _rule("lives_if_init must be above 0 on a point valued at or before the switch, 12 "
           "(annuity_start_age - issue_age), and on a life-form point valued at or after "
           "its guarantee's end, where an annuitant who has died leaves no contract",
           [28])),
    ("an infinite fund", _set("av_pp_prev_anniv_init", [10], float("inf")),
     _rule("av_pp_prev_anniv_init must be a finite number", [10])),
    ("a blank fund", _set("av_pp_prev_anniv_init", [11], float("nan")),
     _rule("av_pp_prev_anniv_init must be a finite number", [11])),
    ("a fund at the issue anniversary", _set("av_pp_prev_anniv_init", [1, 30], 1.0),
     _rule("av_pp_prev_anniv_init must be 0 at the issue anniversary, duration_mth below "
           "12", [1, 30])),
    ("a fund in the first policy year",
     _then(_set("duration_mth", [1], 11), _set("av_pp_prev_anniv_init", [1], 1.0)),
     _rule("av_pp_prev_anniv_init must be 0 at the issue anniversary, duration_mth below "
           "12", [1])),
    ("a blank APL balance", _set("apl_bal_init", [22], float("nan")),
     _present("apl_bal_init", _FINITE, _APL, [22])),
    ("a negative APL balance", _set("apl_bal_init", [23], _BELOW),
     _present("apl_bal_init", _FINITE, _APL, [23])),
    ("an APL balance without the APL", _set("apl_bal_init", [10], 0.0),
     _blank("apl_bal_init", _APL, [10])),
    ("a blank loan", _set("loan_pp_init", [25], float("nan")),
     _present("loan_pp_init", _FINITE, _LOAN, [25])),
    ("a negative loan", _set("loan_pp_init", [26], _BELOW),
     _present("loan_pp_init", _FINITE, _LOAN, [26])),
    ("a loan before its draw", _set("loan_pp_init", [30], 0.0),
     _blank("loan_pp_init", _LOAN, [30])),
    ("blank dividends", _set("div_acc_pp_init", [10], float("nan")),
     _present("div_acc_pp_init", _FINITE, _DIV, [10])),
    ("negative dividends", _set("div_acc_pp_init", [11], _BELOW),
     _present("div_acc_pp_init", _FINITE, _DIV, [11])),
    ("dividends in payout", _set("div_acc_pp_init", [13], 0.0),
     _blank("div_acc_pp_init", _DIV, [13])),
    ("dividends in payout and a blank 基本年金額",
     _then(_set("div_acc_pp_init", [13], 0.0),
           _set("annuity_amount_pp_init", [13], float("nan"))),
     _blank("div_acc_pp_init", _DIV, [13])),
    ("a blank 基本年金額", _set("annuity_amount_pp_init", [13], float("nan")),
     _present("annuity_amount_pp_init", _FINITE, _AMOUNT, [13])),
    ("an infinite 基本年金額", _set("annuity_amount_pp_init", [14], float("inf")),
     _present("annuity_amount_pp_init", _FINITE, _AMOUNT, [14])),
    ("a 基本年金額 at the switch", _set("annuity_amount_pp_init", [12], 1.0),
     _blank("annuity_amount_pp_init", _AMOUNT, [12])),
    ("a blank survival to the switch", _set("surv_to_payout_init", [17], float("nan")),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [17])),
    ("a survival to the switch of 0", _set("surv_to_payout_init", [27], 0.0),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [27])),
    ("a survival to the switch past 1", _set("surv_to_payout_init", [27], _ABOVE),
     _present("surv_to_payout_init", "a number above 0 and at most 1", _SURV, [27])),
    ("a survival to the switch past the guarantee", _set("surv_to_payout_init", [18], 0.9),
     _blank("surv_to_payout_init", _SURV, [18])),
    ("a survival rising after the switch", _set("lives_if_init", [17], 1.0),
     _rule("lives_if_init must be at most surv_to_payout_init, survival only falling",
           [17])),
]


# The cases the default run asks of a kind it asks in another case too; the full grid asks
# every one (J6).
MALFORMED_FULL = frozenset({"two point_ids with fractions", "a text point_id",
                            "a blank point_id"})
assert MALFORMED_FULL <= {case[0] for case in MALFORMED}


@pytest.fixture(scope="class")
def malformed(tmp_path_factory):
    """One model, and beside it every table of :data:`MALFORMED`, each a file of its own.

    Reading the model costs more than every check it makes, so the cases share one read:
    each case points ``Data.model_point_file`` at its own file, which clears what was read
    from it, and reads it afresh.  Each table is edited by its committed labels and then
    relabelled as an extract is, :data:`EXTRACT_LABELS`, no row's position plus one, so
    that a refusal naming a row by its position names another (:func:`_relabelled`).
    Returns ``(model, {case: filename})``.  Scoped to :class:`TestMalformed`, which holds
    the test that reads it, so that the model is closed as the class ends; its cases ask
    ``Data`` alone, so it holds no point to release.
    """
    root = tmp_path_factory.mktemp("malformed")
    relabel = dict(zip(_committed().index, EXTRACT_LABELS))
    files = {}
    for number, (case, edit, _) in enumerate(MALFORMED):
        files[case] = f"malformed_{number:02d}_sec.csv"
        temp_inputs(root, model_path(SEC),
                    model_points=edit(_committed()).rename(index=relabel),
                    model_point_file=files[case])
    model = mx.read_model(root / SEC, name=_name("malformed"))
    yield model, files
    model.close()


class TestMalformed:
    """Each malformed table, refused as it is read (:func:`malformed`)."""

    @pytest.mark.parametrize(
        "case, edit, message",
        [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in MALFORMED_FULL else ())
         for c in MALFORMED])
    def test_a_malformed_in_force_row_is_refused_naming_its_point(self, malformed, case,
                                                                  edit, message):
        """``Data.model_point_table()`` refuses the table, naming the fault (D6, T5).

        Each table is relabelled off its positions (:func:`malformed`), and each message
        names the rows at fault by the labels the file gives them, a label that is not a
        whole number below ``2**53`` named as the file writes it.  Every state S's defects
        take out of range, and every state S should never reach, is among them by the rule
        that names it: a blank or text flag, a blank ``rate_new``, ``div_rate`` or
        ``db_ratio``, a whole number written otherwise, a ``commute_rate`` past 1, a
        guarantee past ω and the rider claimed where its conditions fail.  A row breaking
        two rules is refused by the first, the flags' before the sex's and each state
        column's before the next one's, and the fund's rule at ``d_0 = 0`` holds on every
        month of the first policy year.  The full grid asks the cases of
        :data:`MALFORMED_FULL` too.
        """
        model, files = malformed
        model.Data.model_point_file = files[case]
        _refused(model.Data.model_point_table,
                 _relabelled(message.format(file=files[case])))


def test_the_future_horizon_is_a_reference_that_bounds_future_business(tmp_path):
    """``Data.future_horizon_mth`` refuses a policy issued later than it, and 0 refuses all.

    The committed table's one future point is issued 13 months on.  It reads at the shipped
    120 months and at 13, the shortest horizon that admits it, and is refused at 12, by
    name.  At 0 the model takes no future new business, D4's fallback for a product that
    cannot support it, and the message says so.  A negative horizon is itself refused, and
    so is one that is not whole, printed as ``float()`` prints it, as the compiled model
    will hold it.  Setting the Reference clears the table, so each value is read afresh.  A
    horizon that is not a finite number is refused by name, which every point reads alike:
    at NaN or infinity no point would be refused, and at minus infinity the message's
    ``int()`` would raise ``OverflowError`` in its place (JPLIB-SEC-PLAN.md §4, *Decided at
    the reviews of M10, M4 and Term's pool* and *Decided at the review of M12*).
    """
    future = _label(_committed(), "future", 8, -13)
    later = (f"{TABLE}: duration_mth must be -12 or more, a policy issued at most 12 "
             f"months after the valuation date; it is not at point_id [{future}]")
    no_future = (f"{TABLE}: duration_mth must be 0 or more: this model takes no future new "
                 f"business; it is not at point_id [{future}]")
    model = mx.read_model(_sec_inputs(tmp_path, _committed()), name=_name("horizon"))
    try:
        assert model.Data.future_horizon_mth == 120
        negative = "future_horizon_mth must be 0 months or more, not -1"
        nonfinite = "future_horizon_mth must be a finite number of months, not {}"
        fraction = "future_horizon_mth must be a whole number of months, not 12.5"
        for horizon, refusal in ((13, None), (12, later), (0, no_future), (-1, negative),
                                 (12.0, later), (-1.0, negative), (12.5, fraction),
                                 *[(value, nonfinite.format(value))
                                   for value in (math.nan, math.inf, -math.inf)],
                                 (13.0, None), (120, None)):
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


def test_a_point_past_its_cover_is_refused_by_proj_len(tmp_path):
    """A point whose cover has ended has no frame, and ``proj_len()`` refuses it by name.

    The anchor cell at 527 is moved on to ``duration_mth`` 540, the month its cover ends.
    That is a rule of the product, not of the table: it needs the frame the point's own
    columns give, read where the frame is defined, so the table reads, and the point is
    refused on its first projection, rather than projecting nothing.  A loop over the block
    would meet the point only when it reached it, after projecting the points before it, so
    ``run_sec.py --block``, run beside the table, asks every point for its frame first: it
    fails naming the point, and prints nothing before.
    """
    moved = _label(_committed(), "derived", 1, 527)
    model = _read_edited(tmp_path, _set("duration_mth", [moved], 540))
    message = (f"point_id {moved}: duration_mth 540 is at or past the end of cover, policy "
               f"month 540")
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


def test_a_state_after_every_policy_has_left_is_refused_by_proj_len(sec_model, tmp_path):
    """A row in force whose state says every policy left before the valuation date is
    refused by name, where its count does not (§6.9, the rows after a lapse or a
    commutation).

    ``Data`` refuses a count of 0 on a point in force (:data:`MALFORMED`); a count above 0
    beside a state that leaves no policy is the frame's to refuse, from the point's own
    columns, as :mod:`~.Annuity_JP_S` would have left it: the APL point at 96 moved a
    month on, mid-year, its balance above the cash value at anniversary 8, every policy
    having lapsed in month 96; point 5 at its switch moved a month on, its every policy
    commuted there, its 基本年金額 carried and its dividends blanked so that ``Data``
    reads it; and the loan point at 241, its balance above the cash value it is capped at.
    Each is refused on its first projection, the balances printed by ``repr``, every digit
    the extract holds.
    """
    committed = _committed()
    lapse = _label(committed, "derived", 7, 96)
    commute = _label(committed, "derived", 5, 120)
    loan = _label(committed, "derived", 8, 241)
    apl = float(committed.at[lapse, "apl_bal_init"])
    cv = _point(sec_model, lapse).cv_pp(8)
    amount = _point(sec_model, commute).annuity_amount_pp()
    cap = _point(sec_model, loan).cv_pp(20)
    model = _read_edited(tmp_path, _then(
        _set("duration_mth", [lapse], 97), _set("duration_mth", [commute], 121),
        _set("annuity_amount_pp_init", [commute], amount),
        _set("div_acc_pp_init", [commute], float("nan")),
        _set("loan_pp_init", [loan], math.nextafter(cap, math.inf))))
    try:
        assert len(model.Data.model_point_table()) == len(committed)
        _refused(_point(model, lapse).result_cf,
                 f"point_id {lapse}: apl_bal_init, {apl!r}, is above the cash value at "
                 f"anniversary 8, {cv!r}, so every policy lapsed in policy month 96, before "
                 f"duration_mth 97")
        _refused(_point(model, commute).result_cf,
                 f"point_id {commute}: commute_rate is 1, so every policy commuted at the "
                 f"switch, policy month 120, before duration_mth 121")
        _refused(_point(model, loan).result_cf,
                 f"point_id {loan}: loan_pp_init, {math.nextafter(cap, math.inf)!r}, is "
                 f"above the value it is capped at, {cap!r}, at anniversary 20")
    finally:
        model.close()


# What the contract does not issue, refused by proj_len() as a point past its cover is, as
# (case, the table's edit, the References set, the point, the message).  Data reads an age
# as Annuity_JP_S does, so each reads.  The product issues from 20 to 55 and annuitises
# from 50, and the compiled caches will be sized from the ages and the payout table's
# terminal age, an input that lengthens cover, so a table carried past omega_age_max, 126,
# is refused by it; each bound is a Reference, held at its edge by moving it.  Each of the
# four is moved once, written as a float, so that a refusal printing a bound as it is set,
# 49.0 where the compiled model prints 49, fails (JPLIB-SEC-PLAN.md §6.8, *Record — M14*,
# *Carried into later products*).
NOT_ISSUED = [
    ("an issue age of 19", _then(_set("issue_age", [1], 19),
                                 _set("defer_gap_y", [1], 16)), {}, 1,
     "point_id 1: the issue age, 19, is outside issue_age_min to issue_age_max, 20 to 55"),
    ("an issue age of 56", _then(_set("issue_age", [3], 56),
                                 _set("annuity_start_age", [3], 71)), {}, 3,
     "point_id 3: the issue age, 56, is outside issue_age_min to issue_age_max, 20 to 55"),
    ("an issue age below a moved bound", lambda t: t, {"issue_age_min": 31.0}, 1,
     "point_id 1: the issue age, 30, is outside issue_age_min to issue_age_max, 31 to 55"),
    ("an issue age past a moved bound", lambda t: t, {"issue_age_max": 49.0}, 4,
     "point_id 4: the issue age, 50, is outside issue_age_min to issue_age_max, 20 to 49"),
    ("a start at 49", _then(_set("premium_term_y", [3], 4), _set("annuity_start_age", [3], 49),
                            _set("tax_rider", [3], 0)), {}, 3,
     "point_id 3: the annuity start age, 49, is below annuity_start_age_min, 50"),
    ("a start below a moved bound", lambda t: t, {"annuity_start_age_min": 61.0}, 3,
     "point_id 3: the annuity start age, 60, is below annuity_start_age_min, 61"),
    ("a payout table past a moved bound", lambda t: t, {"omega_age_max": 125.0}, 2,
     "point_id 2: the terminal age of annuity_payout_2007 for sex F, 126, is above "
     "omega_age_max, 125"),
]


@pytest.mark.parametrize("case, edit, refs, point, message", NOT_ISSUED,
                         ids=[c[0] for c in NOT_ISSUED])
def test_a_point_the_contract_does_not_issue_is_refused_by_proj_len(
        tmp_path, case, edit, refs, point, message):
    """Each point the contract does not issue reads, and is refused on its first
    projection, naming it (§6.9, *the contract's bounds*).

    An issue age below 20, where :mod:`~.Annuity_JP_S` raises a bare ``KeyError`` from 18
    down, or above 55; a start below 50, the payout table's first age; and a terminal age
    above ``omega_age_max``, which lengthens the life form's cover past the caches.  Each
    bound is a lower-case Reference, and a test variant that moves it moves the refusal,
    the bound printed as the int it is: each is moved once written as a float, so that a
    refusal printing it as set fails.  At the edges, 20, 55, 50 and 126, every committed
    point projects (:func:`test_the_edges_of_the_in_force_interface_are_accepted`).
    """
    model = _read_edited(tmp_path, edit)
    try:
        for ref, value in refs.items():
            setattr(model.Projection, ref, value)
        assert len(model.Data.model_point_table()) == len(_committed())
        _refused(_point(model, point).result_cf, message)
    finally:
        model.close()


# Each bound and the tolerance, which every point reads alike in proj_len(), not finite or
# not whole: each is refused on every point, by name, first (JPLIB-SEC-PLAN.md §4,
# *Decided at the reviews of M10, M4 and Term's pool* and *Decided at the review of M5*).
# At NaN a bound bounds nothing, no comparison with NaN holding, and at an infinity it
# bounds nothing or its refusal's int() raises OverflowError; the tolerance at infinity
# passes whatever a check compares, and at NaN or minus infinity fails whatever it
# compares.  Every other input is a table's, whose checks refuse a value not finite
# (UNREADABLE), so no Reference reaches a number unchecked: Annuity has no Reference some
# points read and others do not, nor one no point refuses.  As (case, the References set,
# the refusal, after the point's label).
_YEARS = "a whole number of years"
NONFINITE_REFS = {"issue_age_min": _YEARS, "issue_age_max": _YEARS,
                  "annuity_start_age_min": _YEARS, "omega_age_max": _YEARS,
                  "roll_fwd_tol": "a finite number"}
DOMAINS = [
    *[(f"{ref} at {case}", {ref: value}, f"{ref} must be {what}, not {value}")
      for ref, what in NONFINITE_REFS.items()
      for case, value in (("NaN", math.nan), ("infinity", math.inf),
                          ("minus infinity", -math.inf))],
    *[(f"{ref} at a fraction", {ref: value}, f"{ref} must be {_YEARS}, not {value}")
      for ref, value in (("issue_age_min", 20.5), ("issue_age_max", 55.5),
                         ("annuity_start_age_min", 49.5), ("omega_age_max", 126.5))],
]

# The default run asks each Reference at one value, and the full grid at every one (J6):
# the tolerance at infinity, the value that would make each check vacuous.
DOMAIN_CORE = frozenset({"issue_age_min at NaN", "issue_age_max at infinity",
                         "annuity_start_age_min at minus infinity", "omega_age_max at NaN",
                         "roll_fwd_tol at infinity", "omega_age_max at a fraction"})
assert DOMAIN_CORE <= {case[0] for case in DOMAINS}


@pytest.fixture(scope="class")
def extract_folder(tmp_path_factory):
    """A copy of the product directory whose SEC table is the committed one labelled
    :data:`EXTRACT_LABELS`, which each case reads afresh, closing the model it reads.
    Scoped to :class:`TestOnTheExtract`, which holds the tests that read it."""
    root = tmp_path_factory.mktemp("extract")
    labels = dict(zip(_committed().index, EXTRACT_LABELS))
    return _sec_inputs(root, _committed().rename(index=labels))


class TestOnTheExtract:
    """The tests that read the committed table labelled as an extract
    (:func:`extract_folder`): a Reference outside its domain."""

    @pytest.mark.parametrize(
        "case, refs, message",
        [pytest.param(*c, id=c[0], marks=() if c[0] in DOMAIN_CORE else FULL_ONLY)
         for c in DOMAINS])
    def test_a_reference_outside_its_domain_is_refused_on_every_point(
            self, extract_folder, case, refs, message):
        """A bound or the tolerance outside its domain is refused on every point, first.

        Each is set as the model is read, before it computes anything, the form that runs
        compiled unchanged (K7).  The frame refuses every point, naming the point and the
        Reference, the value printed by ``float()``, as the compiled model will hold it,
        before it asks whether the contract issues the point: the case is read with
        ``issue_age_max`` at 19, or ``issue_age_min`` at 56 where it sets
        ``issue_age_max``, so that the frame would otherwise refuse every point as one the
        contract does not issue (JPLIB-SEC-PLAN.md §4, *Decided at the review of M5*).
        The SEC table is labelled otherwise than by position (:func:`extract_folder`), so
        that a refusal naming its point by ``idx + 1`` names another and fails.
        """
        sec = mx.read_model(extract_folder, name=_name("domain"))
        first = {"issue_age_min": 56} if "issue_age_max" in refs else {"issue_age_max": 19}
        try:
            for ref, value in {**refs, **first}.items():
                setattr(sec.Projection, ref, value)
            for label in sec.Data.model_point_table().index:
                _refused(_point(sec, label).result_cf, f"point_id {label}: {message}")
        finally:
            sec.close()


def test_no_frame_outruns_the_contract_s_longest_cover(tmp_path):
    """No frame runs past age ``omega_age_max + 1`` (§6.9, the C step's caches).

    A frame ends at the payout table's terminal age for the sex plus one, which
    ``proj_len()`` holds to ``omega_age_max``, 126; from an issue age of
    ``issue_age_min``, 20, it is 1,273 months at the most, the contract's longest cover,
    from which the C step sizes the ``t`` cache with the horizon.  So the female life-form
    point issued at 20 has a frame of 1,273 months, the certain form to the same age one
    fewer, and the oldest start the deferral table allows, 113 for her, holds the fund's
    chain at 93 years (:func:`_longest_rows`).
    """
    rows, frames = _longest_rows()
    model = mx.read_model(_sec_inputs(tmp_path, rows), name=_name("longest"))
    try:
        for label, months, entry in frames:
            p = _point(model, label)
            assert (p.proj_len(), p.t_entry()) == (months, entry), label
        assert max(months for _, months, entry in frames if entry == 0) == 1273
    finally:
        model.close()


def test_the_edges_of_the_in_force_interface_are_accepted(sec_model, tmp_path):
    """A zero count on new business, whole numbers in any type, the horizon and each
    bound's edge are read.

    A count of 0 issued at or after the valuation date is a point that projects zeros, its
    policies never issued; ``125.0`` is a whole number of months, read back as the int the
    policy clock counts in; a policy issued 120 months after the valuation date, the
    shipped ``future_horizon_mth``, is the last one the table admits.  Flags written
    ``True`` and ``False`` read as 1 and 0 do.  The life-form point at 245, inside its
    guarantee, holds an annuitant who has died, a survival of 0, and pays on; the
    payout's survival equal to the switch's, at 1; and the edges of the contract: an issue
    age of 20 and of 55, a start of 50, a guarantee to the payout table's terminal age
    and a certain period to it, a start at the deferral table's terminal age, a
    死亡給付金 ratio and a commutation of 0, and a 据置期間 of 0.  The APL point at 50
    and the loan point at 241, with their flags written as ``True`` and ``False``, project
    what the committed table projects, exactly.
    """
    committed = _committed()
    future = _label(committed, "future", 8, -13)
    dead = _label(committed, "derived", 4, 245)
    apl = _label(committed, "derived", 7, 50)
    loan = _label(committed, "derived", 8, 241)
    flags = ("tax_rider", "apl_on", "loan_on")
    table = committed.copy()
    table = _set("policy_count", [1, future], 0.0)(table)
    table = table.assign(duration_mth=table["duration_mth"].astype(float))
    table = _set("duration_mth", [future], -120.0)(table)
    table = table.assign(**{f: table[f].astype(bool) for f in flags})
    table = _set("lives_if_init", [dead], 0.0)(table)
    edges = {2: {"issue_age": 20, "premium_term_y": 40, "defer_gap_y": 5},
             3: {"issue_age": 55, "premium_term_y": 10, "defer_gap_y": 0},
             5: {"issue_age": 40, "premium_term_y": 10, "defer_gap_y": 0,
                 "annuity_start_age": 50, "tax_rider": False},
             4: {"guar_term_y": 52, "db_ratio": 0.0},
             6: {"payout_term_y": 57, "commute_rate": 0.0},
             9: {"defer_gap_y": 49, "annuity_start_age": 109, "guar_term_y": 13}}
    for point, columns in edges.items():
        for column, value in columns.items():
            table = _set(column, [point], value)(table)
    for point in (2, 3):
        x, m, d = (table.at[point, c] for c in ("issue_age", "premium_term_y",
                                                  "defer_gap_y"))
        table = _set("annuity_start_age", [point], int(x) + int(m) + int(d))(table)
    model = mx.read_model(_sec_inputs(tmp_path, table), name=_name("edges"))
    try:
        read = model.Data.model_point_table()
        assert read["duration_mth"].dtype == float
        assert all(read[f].dtype == bool for f in flags)
        df = _point(model, 1).result_cf()
        assert len(df) == 540 and (df == 0.0).all().all()
        p = _point(model, _label(committed, "derived", 1, 125))
        assert p.duration_mth(0) == 125 and type(p.duration_mth(0)) is int
        late = _point(model, future)
        assert (late.t_entry(), late.proj_len(), late.pols_new_biz(120)) == (120, 660, 0.0)
        gone = _point(model, dead)
        assert gone.lives_if(0) == 0.0 and gone.pols_if(0) == gone.policy_count() > 0.0
        amount = gone.annuity_amount_pp_init()
        assert amount > 0.0 and all(
            gone.claims(t, _code(gone, "ANNUITY")) == amount * gone.policy_count()
            for t in range(7, 115, 12))
        for point, months in ((2, 12 * 60), (3, 12 * 20), (5, 12 * 20), (4, 865),
                              (6, 12 * 82), (9, 1105)):
            assert _point(model, point).proj_len() == months, point
        for point in (apl, loan):
            assert frame_mismatches(_point(sec_model, point).result_cf(),
                                    _point(model, point).result_cf(),
                                    rtol=0, atol=0) == [], point
    finally:
        model.close()


# ---------------------------------------------------------------------------
# T5 -- the assumption tables


def _written(column, value, where):
    """An edit of a table that writes ``value`` into ``column`` on the rows ``where``
    picks."""
    def edit(table):
        cells = table[column].astype(object)
        cells[where(table)] = value
        return table.assign(**{column: cells})
    return edit


def _mort(table, sex, age):
    return lambda t: (t["table"] == table) & (t["sex"] == sex) & (t["age"] == age)


def _death_row(sex, age):
    return _mort("death_cover_2018", sex, age)


def _payout_row(sex, age):
    return _mort("annuity_payout_2007", sex, age)


def _key_is(column, value):
    return lambda t: t[column] == value


def _segment(segment, year):
    return lambda t: (t["segment"] == segment) & (t["from_year"] == year)


def _anchors(table, sex):
    return lambda t: (t["table"] == table) & (t["sex"] == sex)


def _dropped(where):
    return lambda table: table[~where(table)].reset_index(drop=True)


def _repeated(where):
    return lambda table: pd.concat([table, table[where(table)]], ignore_index=True)


def _anchored(sex, ages, rates):
    """An edit of the anchor table that writes ``ages`` and ``rates`` into the three
    ``annuity_payout_2007`` anchors of ``sex``, in the order of their lines."""
    def edit(table):
        rows = table.index[_anchors("annuity_payout_2007", sex)(table)]
        assert len(rows) == 3, rows
        table = table.astype({"age": object, "mort_rate": object})
        for row, age, rate in zip(rows, ages, rates):
            table.at[row, "age"], table.at[row, "mort_rate"] = age, rate
        return table
    return edit


def _held(x, toward):
    """The float nearest ``x`` toward ``toward``, ``x`` itself first, that a table the tests
    write gives the models back as itself: pandas' default parser, the models' reader, can
    read no text as some doubles, and the writer then writes the text it reads nearest
    (:func:`jp_sec_support._float_texts`)."""
    while _default_reads(_float_texts([x])) != [x]:
        x = math.nextafter(x, toward)
    return x


RATE = f"{MORT}: mort_rate must be a number from 0 to 1; it is not on line "
ANCHOR_RATE = f"{ANCHOR}: mort_rate must be a number from 0 to 1; it is not on line "
LAPSE_RATE = f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line "
VALUE = "{}: value must be a finite number; it is not on line "
YEARS = f"{LAPSE}: each segment must hold from_year 0 and no year twice; "
COUNTS = (f"{COMMUTE}: the remaining years must run from 1, one row a count, without a gap "
          f"or a repeat; ")


def _ages_apart(*faults):
    """The message of a mortality table whose tables and sexes do not run one row an age,
    naming ``faults``: each age below 0 with its lines, each repeat with its lines, and
    each span a table and sex lacks."""
    return (f"{MORT}: each table and sex must run from its first age to its last, one row "
            f"an age, none below 0; " + "; ".join(faults))


def _priced(item, what, line):
    return f"{PRICING}: {item} must be {what}; it is not on line [{line}]"


# The messages of omega_ages' rules 6 to 10, which hold the anchors inside the graduation
# check's domain: the payout anchors' lines are 49 to 51 for the male, 52 to 54 for the
# female.
PAYOUT_LINES = {"M": [49, 50, 51], "F": [52, 53, 54]}


def _spaced(sex):
    return (f"{ANCHOR}: annuity_payout_2007 sex {sex} must hold its anchors at three "
            f"distinct ages, equally spaced, where the graduation check fits its Makeham "
            f"law; it does not on lines {PAYOUT_LINES[sex]}")


def _forces(sex):
    return (f"{ANCHOR}: the forces of mortality at the annuity_payout_2007 sex {sex} "
            f"anchors must rise or fall strictly, the second step's ratio to the first "
            f"other than 1, for the graduation check's Makeham law; they do not on lines "
            f"{PAYOUT_LINES[sex]}")


def _law(sex, last):
    return (f"{ANCHOR}: the Makeham law through the annuity_payout_2007 sex {sex} anchors "
            f"must be finite, and so must B * c ** x and the rate it gives at each age x "
            f"from 50 to {last}, which the graduation check reads; it is not on lines "
            f"{PAYOUT_LINES[sex]}")


def _bracketed(sex, first, last, lines):
    return (f"{ANCHOR}: the death_cover_2018 sex {sex} anchors must hold its first age, "
            f"{first}, and an age at or above {last}, so that the graduation check has an "
            f"anchor on either side of each age it reads; they do not on lines {lines}")


def _logged(sex, lines):
    return (f"{MORT}: the death_cover_2018 sex {sex} mort_rate must be above 0 at each "
            f"anchor the graduation check interpolates from, where it takes the rate's "
            f"log; it is not on line {lines}")


# Three anchor rates, each read back from the file as itself, whose forces of mortality,
# -log(1 - q), step by exactly the same amount twice: the ratio of the steps is 1.0, at
# which Annuity_JP_S's Makeham fit divides by 0.
RATIO_ONE = (0.006420000000000647, 0.03356999999999999, 0.05997811459570379)
# Three anchor rates a year apart whose forces fall by a ratio of 5e-6: c ** 60 is below
# the least normal float, B = (mu1 - mu0) / (c ** 60 (ch - 1)) is infinite and A minus
# infinity, and every rate the law gives is NaN, Annuity_JP_S's check failing on it
# without a word.
NOT_A_NUMBER = (0.5034146962085905, 0.1812692469220182, 0.1812672000925769)


# A table a reader cannot read, or whose value is not a number in its range, as (case, the
# file, its edit, the Data cell that refuses it, its message).  The lines are the shipped
# files', the header line 1: mort_table.csv holds the 死亡保険用 table's male ages 18 to
# 109 on lines 2 to 93 and its female ages 18 to 113 on 94 to 189, then the 年金開始後用
# table's male ages 50 to 122 on 190 to 262 and its female ages 50 to 126 on 263 to 339;
# mort_anchor_table.csv the 死亡保険用 anchors, 25 male and 22 female, on lines 2 to 48,
# then the three male and the three female 年金開始後用 anchors on 49 to 54; lapse_table.csv
# the five premium_paying steps from year 0, 1, 2, 3 and 10 on 2 to 6, defer_gap on 7 and
# pre_annuitisation on 8; the two bases one item a line; and commute_factor_table.csv the
# count j on line j + 1.  A repeated row is appended as the file's last line.  Every point
# reads every table, the mortality table through proj_len(), the lapse table, both bases
# and the commutation factors in month 0, so a projection of the anchor cell's twin meets
# each.  A value no point reads is refused too: Annuity_JP_S's three rates on the current
# issue cohort, which this model reads from each point instead.  Each range is held one
# float past its edge, which the next test accepts at it
# (test_each_range_data_holds_is_read_at_its_edge).
UNREADABLE = [
    ("a blank mortality rate", MORT, _written("mort_rate", float("nan"), _death_row("M", 50)),
     "mort_ages", RATE + "[34]"),
    ("a text mortality rate", MORT, _written("mort_rate", "low", _death_row("F", 45)),
     "mort_ages", RATE + "[121]"),
    ("an infinite mortality rate", MORT,
     _written("mort_rate", float("inf"), _payout_row("F", 118)), "mort_ages", RATE + "[331]"),
    ("a negative mortality rate", MORT, _written("mort_rate", _BELOW, _payout_row("M", 60)),
     "mort_ages", RATE + "[200]"),
    ("a mortality rate past 1", MORT, _written("mort_rate", _ABOVE, _death_row("M", 60)),
     "mort_ages", RATE + "[44]"),
    ("two lines at fault", MORT, _then(
        _written("mort_rate", float("nan"), _death_row("F", 18)),
        _written("mort_rate", float("nan"), _death_row("M", 18))),
     "mort_ages", RATE + "[2, 94]"),
    ("an age not whole", MORT, _written("age", 45.5, _death_row("M", 45)), "mort_ages",
     f"{MORT}: age must be a whole number; it is not on line [29]"),
    ("an age written as text", MORT, _written("age", "x", _death_row("F", 40)), "mort_ages",
     f"{MORT}: age must be a whole number; it is not on line [116]"),
    # numpy casts a number past int64 to the least int64, without a word: each table
    # refuses a key of 2**53 or more in size, which an int64 key cannot hold whole.
    ("an age of 2**53", MORT, _written("age", 2.0 ** 53, _death_row("M", 45)), "mort_ages",
     f"{MORT}: age must be below 2**53 in size; it is not on line [29]"),
    # A whole age far past the rest is named at once, its span found from the ages each
    # table and sex holds rather than counted out, which at 10**15 would not end: the age
    # it left, and the ages between the table's last age and it.
    ("an age far past the table", MORT, _written("age", 10 ** 15, _death_row("M", 60)),
     "mort_ages", _ages_apart(
         "no line holds death_cover_2018 sex M, age 60",
         "no line holds death_cover_2018 sex M, ages 110 to 999999999999999")),
    ("an age below 0", MORT, _written("age", -1, _death_row("M", 18)), "mort_ages",
     _ages_apart("age -1, below 0, is on lines [2]")),
    ("an unknown sex", MORT, _written("sex", "X", _death_row("F", 41)), "mort_ages",
     f"{MORT}: sex must be M or F; it is not on line [117]"),
    ("an unknown table", MORT, _written("table", "death_cover_2019", _death_row("M", 18)),
     "mort_ages",
     f"{MORT}: table must be death_cover_2018 or annuity_payout_2007; it is not on line "
     f"[2]"),
    ("an age missing", MORT, _dropped(_death_row("M", 50)), "mort_ages",
     _ages_apart("no line holds death_cover_2018 sex M, age 50")),
    ("two ages missing", MORT,
     _dropped(lambda t: _payout_row("F", 70)(t) | _payout_row("F", 71)(t)), "mort_ages",
     _ages_apart("no line holds annuity_payout_2007 sex F, ages 70 to 71")),
    ("an age twice", MORT, _repeated(_death_row("F", 60)), "mort_ages",
     _ages_apart("death_cover_2018 sex F, age 60 repeats on lines [136, 340]")),
    ("a table and sex missing", MORT,
     _dropped(_anchors("annuity_payout_2007", "F")), "mort_ages",
     _ages_apart("no line holds annuity_payout_2007 sex F")),
    ("an unknown anchor table", ANCHOR,
     _written("table", "life_2018", _death_row("M", 18)), "omega_ages",
     f"{ANCHOR}: table must be death_cover_2018 or annuity_payout_2007; it is not on "
     f"line [2]"),
    ("an omega age not whole", ANCHOR,
     _written("omega_age", 122.5, _payout_row("M", 60)), "omega_ages",
     f"{ANCHOR}: omega_age must be a whole number; it is not on line [49]"),
    ("an anchor age of 2**53", ANCHOR, _written("age", 2.0 ** 53, _payout_row("M", 80)),
     "omega_ages", f"{ANCHOR}: age must be below 2**53 in size; it is not on line [50]"),
    ("two omega ages for a table", ANCHOR,
     _written("omega_age", 123, _payout_row("M", 80)), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold one omega_age; it holds [122, 123] "
     f"on lines [49, 50, 51]"),
    ("an omega age past the rates", ANCHOR,
     _written("omega_age", 128, _anchors("annuity_payout_2007", "F")), "omega_ages",
     f"{ANCHOR}: the omega_age of annuity_payout_2007 sex F, 128, must be above 50 and at "
     f"most 127, one past the last age {MORT} holds for it; it is not on lines "
     f"[52, 53, 54]"),
    ("an omega age at the table's first age", ANCHOR,
     _written("omega_age", 50, _anchors("annuity_payout_2007", "M")), "omega_ages",
     f"{ANCHOR}: the omega_age of annuity_payout_2007 sex M, 50, must be above 50 and at "
     f"most 123, one past the last age {MORT} holds for it; it is not on lines "
     f"[49, 50, 51]"),
    ("a payout anchor missing", ANCHOR, _dropped(_payout_row("M", 100)), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [49, 50]"),
    ("a payout anchor of 1", ANCHOR, _written("mort_rate", 1.0, _payout_row("F", 104)),
     "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex F must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [52, 53, 54]"),
    ("a fourth payout anchor", ANCHOR,
     lambda t: pd.concat([t, t[_payout_row("M", 80)(t)].assign(age=90)],
                         ignore_index=True), "omega_ages",
     f"{ANCHOR}: annuity_payout_2007 sex M must hold three anchors whose mort_rate is "
     f"above 0 and below 1; it does not on lines [49, 50, 51, 55]"),
    ("a blank anchor rate", ANCHOR, _written("mort_rate", float("nan"), _death_row("M", 30)),
     "omega_ages", ANCHOR_RATE + "[6]"),
    # The anchors outside the graduation check's domain, on which Annuity_JP_S's Makeham
    # fit or its log-linear interpolation raises naming nothing, or fits a law through an
    # age it does not take, the check passing: the third anchor at 110, fitted at 100, the
    # law the shipped one and q(110) 0.3672 against the anchor's 0.17469.  A law past the
    # largest float leaves it at age 81, where S's residual raises OverflowError on the
    # life form, its fit finite; one whose fit leaves it, at the first age S reads.
    ("payout anchors unequally spaced", ANCHOR,
     _written("age", 110, _payout_row("M", 100)), "omega_ages", _spaced("M")),
    ("two payout anchors at one age", ANCHOR,
     _written("age", 60, _payout_row("M", 80)), "omega_ages", _spaced("M")),
    ("payout forces neither rising nor falling", ANCHOR,
     _written("mort_rate", 0.02, _payout_row("M", 100)), "omega_ages", _forces("M")),
    ("a payout force repeated", ANCHOR,
     _written("mort_rate", 0.00642, _payout_row("M", 80)), "omega_ages", _forces("M")),
    ("payout forces stepping in a ratio of 1", ANCHOR,
     _anchored("F", (64, 84, 104), RATIO_ONE), "omega_ages", _forces("F")),
    ("a Makeham law past the largest float", ANCHOR,
     _anchored("M", (60, 61, 62), (1e-4, 2e-4, 0.5)), "omega_ages", _law("M", 121)),
    ("a Makeham fit past the largest float", ANCHOR,
     _anchored("M", (60, 61, 62), (1e-15, 2e-15, 0.9)), "omega_ages", _law("M", 121)),
    ("a Makeham law that is not a number", ANCHOR,
     _anchored("M", (60, 61, 62), NOT_A_NUMBER), "omega_ages", _law("M", 121)),
    ("no death-cover anchor at the table's first age", ANCHOR,
     _dropped(_death_row("M", 18)), "omega_ages",
     _bracketed("M", 18, 108, list(range(2, 26)))),
    ("no death-cover anchor at the table's last age", ANCHOR,
     _dropped(_death_row("M", 109)), "omega_ages",
     _bracketed("M", 18, 108, list(range(2, 26)))),
    ("a death-cover rate of 0 the check takes the log of", MORT,
     _written("mort_rate", 0.0, _death_row("M", 60)), "omega_ages", _logged("M", [44])),
    ("a death-cover rate of 0 at the table's first age", MORT,
     _written("mort_rate", 0.0, _death_row("F", 18)), "omega_ages", _logged("F", [94])),
    ("a blank lapse rate", LAPSE,
     _written("lapse_rate", float("nan"), _segment("premium_paying", 2)), "lapse_rates",
     LAPSE_RATE + "[4]"),
    ("a lapse rate past 1", LAPSE,
     _written("lapse_rate", _ABOVE, _segment("defer_gap", 0)), "lapse_rates",
     LAPSE_RATE + "[7]"),
    ("a negative lapse rate", LAPSE,
     _written("lapse_rate", _BELOW, _segment("premium_paying", 0)), "lapse_rates",
     LAPSE_RATE + "[2]"),
    ("a text lapse rate", LAPSE,
     _written("lapse_rate", "high", _segment("premium_paying", 10)), "lapse_rates",
     LAPSE_RATE + "[6]"),
    ("a year not whole", LAPSE,
     _written("from_year", 2.5, _segment("premium_paying", 2)), "lapse_rates",
     f"{LAPSE}: from_year must be a whole number; it is not on line [4]"),
    ("a year of 2**53", LAPSE,
     _written("from_year", 2.0 ** 53, _segment("premium_paying", 2)), "lapse_rates",
     f"{LAPSE}: from_year must be below 2**53 in size; it is not on line [4]"),
    ("a year below 0", LAPSE, _written("from_year", -1, _segment("premium_paying", 3)),
     "lapse_rates", f"{LAPSE}: from_year must be 0 or more; it is not on line [5]"),
    ("a year twice", LAPSE, _repeated(_segment("premium_paying", 3)), "lapse_rates",
     YEARS + "segment premium_paying, from_year 3 repeats on lines [5, 9]"),
    ("no year 0 for the premium term", LAPSE, _dropped(_segment("premium_paying", 0)),
     "lapse_rates", YEARS + "no line holds segment premium_paying, from_year 0"),
    ("a segment missing", LAPSE, _dropped(_key_is("segment", "pre_annuitisation")),
     "lapse_rates", YEARS + "no line holds segment pre_annuitisation, from_year 0"),
    ("an unknown segment", LAPSE, _written("segment", "deferral", _segment("defer_gap", 0)),
     "lapse_rates",
     f"{LAPSE}: segment must be premium_paying, defer_gap or pre_annuitisation; it is not "
     f"on line [7]"),
    ("a pricing item twice", PRICING, _repeated(_key_is("item", "apl_rate")),
     "pricing_values",
     f"{PRICING}: each item must have one row; item apl_rate is on lines [13, 19]"),
    ("a pricing item missing", PRICING, _dropped(_key_is("item", "lapse_dyn_cap")),
     "pricing_values", f"{PRICING}: no line holds item lapse_dyn_cap"),
    ("a blank loading", PRICING,
     _written("value", float("nan"), _key_is("item", "expense_loading")),
     "pricing_values", VALUE.format(PRICING) + "[4]"),
    ("an infinite cohort rate no cell reads", PRICING,
     _written("value", float("inf"), _key_is("item", "int_rate_defer")),
     "pricing_values", VALUE.format(PRICING) + "[2]"),
    ("a text dividend rate", PRICING,
     _written("value", "high", _key_is("item", "div_int_rate")),
     "pricing_values", VALUE.format(PRICING) + "[11]"),
    ("a loading past 1", PRICING,
     _written("value", _ABOVE, _key_is("item", "expense_loading")), "pricing_values",
     _priced("expense_loading", "a number from 0 to 1", 4)),
    ("a negative draw share", PRICING,
     _written("value", _BELOW, _key_is("item", "loan_draw_frac")), "pricing_values",
     _priced("loan_draw_frac", "a number from 0 to 1", 14)),
    ("a run-off not whole", PRICING,
     _written("value", 10.5, _key_is("item", "surr_charge_years")), "pricing_values",
     _priced("surr_charge_years", "a whole number of years, below 2**53, 1 or more", 6)),
    ("a run-off of 0", PRICING,
     _written("value", 0, _key_is("item", "surr_charge_years")), "pricing_values",
     _priced("surr_charge_years", "a whole number of years, below 2**53, 1 or more", 6)),
    ("a draw year not whole", PRICING,
     _written("value", 20.5, _key_is("item", "loan_draw_year")), "pricing_values",
     _priced("loan_draw_year", "a whole number of years, below 2**53, 0 or more", 15)),
    ("a draw year of 2**53", PRICING,
     _written("value", 2.0 ** 53, _key_is("item", "loan_draw_year")), "pricing_values",
     _priced("loan_draw_year", "a whole number of years, below 2**53, 0 or more", 15)),
    ("a rounding step of 0", PRICING,
     _written("value", 0.0, _key_is("item", "annuity_round_to")), "pricing_values",
     _priced("annuity_round_to", "a number above 0", 10)),
    ("a commutation rate of 0", PRICING,
     _written("value", 0.0, _key_is("item", "commute_int_rate")), "pricing_values",
     _priced("commute_int_rate", "a number above 0", 18)),
    ("a lapse cap below 1", PRICING,
     _written("value", math.nextafter(1.0, 0.0), _key_is("item", "lapse_dyn_cap")),
     "pricing_values", _priced("lapse_dyn_cap", "a number, 1 or more", 17)),
    ("a negative best-estimate factor", PRICING,
     _written("value", _BELOW, _key_is("item", "mort_be_factor_payout")),
     "pricing_values", _priced("mort_be_factor_payout", "a number, 0 or more", 9)),
    ("a negative APL rate", PRICING,
     _written("value", _BELOW, _key_is("item", "apl_rate")), "pricing_values",
     _priced("apl_rate", "a number, 0 or more", 13)),
    ("a blank inflation", EXPENSE,
     _written("value", float("nan"), _key_is("item", "inflation_rate")), "expense_values",
     VALUE.format(EXPENSE) + "[8]"),
    ("an infinite inflation", EXPENSE,
     _written("value", float("inf"), _key_is("item", "inflation_rate")), "expense_values",
     VALUE.format(EXPENSE) + "[8]"),
    ("a negative commission rate", EXPENSE,
     _written("value", _BELOW, _key_is("item", "comm_init_rate")), "expense_values",
     f"{EXPENSE}: comm_init_rate must be a number, 0 or more; it is not on line [3]"),
    ("an expense item missing", EXPENSE, _dropped(_key_is("item", "expense_claim")),
     "expense_values", f"{EXPENSE}: no line holds item expense_claim"),
    ("an expense item twice", EXPENSE, _repeated(_key_is("item", "inflation_rate")),
     "expense_values",
     f"{EXPENSE}: each item must have one row; item inflation_rate is on lines [8, 9]"),
    ("a count not whole", COMMUTE, _written("remaining_years", 2.5,
                                             _key_is("remaining_years", 2)),
     "commute_last_year",
     f"{COMMUTE}: remaining_years must be a whole number; it is not on line [3]"),
    ("a count of 2**53", COMMUTE, _written("remaining_years", 2.0 ** 53,
                                            _key_is("remaining_years", 2)),
     "commute_last_year",
     f"{COMMUTE}: remaining_years must be below 2**53 in size; it is not on line [3]"),
    ("a count missing", COMMUTE, _dropped(_key_is("remaining_years", 5)),
     "commute_last_year", COUNTS + "no line holds remaining_years 5"),
    ("two counts missing", COMMUTE,
     _dropped(lambda t: t["remaining_years"].isin([5, 6])), "commute_last_year",
     COUNTS + "no line holds remaining_years 5 to 6"),
    ("a count twice", COMMUTE, _repeated(_key_is("remaining_years", 4)),
     "commute_last_year", COUNTS + "remaining_years 4 repeats on lines [5, 16]"),
    ("a count of 0", COMMUTE, _written("remaining_years", 0,
                                        _key_is("remaining_years", 1)),
     "commute_last_year",
     COUNTS + "remaining_years 0, below 1, is on lines [2]; no line holds remaining_years 1"),
    ("a blank factor", COMMUTE, _written("factor", float("nan"),
                                          _key_is("remaining_years", 10)),
     "commute_last_year",
     f"{COMMUTE}: factor must be a finite number, 0 or more; it is not on line [11]"),
    ("a negative factor", COMMUTE, _written("factor", _BELOW,
                                             _key_is("remaining_years", 1)),
     "commute_last_year",
     f"{COMMUTE}: factor must be a finite number, 0 or more; it is not on line [2]"),
]


# The cases the default run asks of a rule it asks in another case too, the graduation
# domain's; the full grid asks every one (J6).
UNREADABLE_FULL = frozenset({
    "two payout anchors at one age", "a payout force repeated",
    "payout forces stepping in a ratio of 1", "a Makeham fit past the largest float",
    "a Makeham law that is not a number", "no death-cover anchor at the table's last age",
    "a death-cover rate of 0 at the table's first age"})
assert UNREADABLE_FULL <= {case[0] for case in UNREADABLE}


@pytest.mark.parametrize(
    "case, file, edit, cell, message",
    [pytest.param(*c, id=c[0], marks=FULL_ONLY if c[0] in UNREADABLE_FULL else ())
     for c in UNREADABLE])
def test_a_table_a_reader_cannot_read_is_refused_naming_its_lines(
        tmp_path, case, file, edit, cell, message):
    """``Data`` refuses an assumption table before a value of it is read (§4, T5).

    ``Annuity_JP_S`` reads a blank mortality rate as NaN, which its cap keeps and every
    flow carries, and an infinite one as certain death; a key that is not whole, gapped or
    repeated as a ``KeyError`` only where a projection reaches it, or as a wrong row; a
    lapse rate past 1 as a complex monthly rate; a run-off of 0 years as a division by 0;
    a commutation rate of 0 as a division by 0 past the factor table; a terminal age past
    the rates as a rate it has not; and anchors outside the domain of its graduation check,
    or a rate of 0 whose log the check takes, as ``ZeroDivisionError``, ``OverflowError``,
    ``TypeError`` or ``ValueError`` naming nothing, as a NaN, or as a law fitted through an
    age the anchor is not at, the check passing.  Here the cell the projection asks first
    refuses each, naming the file, the column and its lines (:data:`UNREADABLE`), and so
    does a projection of the anchor cell's twin, which reads every table.  The full grid
    asks the cases of :data:`UNREADABLE_FULL` too.
    """
    folder = _sec_inputs(tmp_path, _committed(), edits={file: edit})
    model = mx.read_model(folder, name=_name("edited"))
    try:
        _refused(model.Data.cells[cell], message)
        _refused(lambda: _point(model, 1).result_cf(), message)
    finally:
        model.close()


def test_each_range_data_holds_is_read_at_its_edge(tmp_path):
    """Every range ``Data`` holds is read at its edge, and the survival's bound refused one
    float past it (T5; M13's review, finding 3).

    A rule off at an edge, ``<`` for ``<=``, refuses a value its range admits, so each range
    is held at its edge as well as one float past it, which :data:`MALFORMED` and
    :data:`UNREADABLE` refuse.  On one copy of the product directory, the model point
    table holds a death-benefit ratio of 0, a commutation of 1 and of 0, a dividend of 0,
    each rate of the basis at 0, a premium at the least float above 0, each module's
    balance at 0, a 基本年金額 of 0, an annuitant's survival of 0 inside the guarantee and
    a survival to the switch of 1, and an annuitant's survival equal to the survival to
    the switch, the edge of survival only falling; and the assumption tables a mortality
    rate of 0, at 31, an anchor whose log the graduation check never takes, its
    neighbours each an anchor a year away, lapse rates of 0 and of 1, every pricing item at
    its edge, each share at 0
    or 1, the counts of years at their least, the cap at 1, the rounding step and the
    commutation rate at the least float above 0, each expense at 0, a commutation factor
    of 0, and a terminal age one past the table's last.  Each reader reads it and gives
    each edge back as written.  Then the survival one float above the survival to the
    switch is refused, naming its point.  Each value is the float the table gives back
    nearest the turn on its side (:func:`_held`).
    """
    committed = _committed()
    life = _label(committed, "derived", 4, 245)
    surv = float(committed.at[life, "surv_to_payout_init"])
    least = _held(math.nextafter(0.0, 1.0), 1.0)
    at_edges = {(6, "db_ratio"): 0.0, (3, "commute_rate"): 1.0, (2, "div_rate"): 0.0,
                (10, "int_rate_defer"): 0.0, (2, "int_rate_payout"): 0.0,
                (8, "loan_rate"): 0.0, (1, "premium_pp"): least,
                (_label(committed, "derived", 7, 30), "apl_bal_init"): 0.0,
                (_label(committed, "derived", 8, 425), "loan_pp_init"): 0.0,
                (_label(committed, "derived", 2, 200), "div_acc_pp_init"): 0.0,
                (_label(committed, "derived", 1, 431), "annuity_amount_pp_init"): 0.0,
                (_label(committed, "derived", 9, 430), "lives_if_init"): 0.0,
                (_label(committed, "derived", 9, 430), "surv_to_payout_init"): 1.0,
                (life, "lives_if_init"): surv}
    table = _then(*[_set(c, [p], v) for (p, c), v in at_edges.items()])(committed)
    temp_inputs(tmp_path, model_path(SEC), model_point_file="past_sec.csv",
                model_points=_set("lives_if_init", [life],
                                  _held(math.nextafter(surv, 2.0), 2.0))(table))
    pricing = {"expense_loading": 1.0, "annuitisation_charge": 0.0, "surr_charge_years": 1,
               "surr_charge_prems": 0.0, "mort_be_factor_defer": 0.0,
               "mort_be_factor_payout": 0.0, "annuity_round_to": least, "div_int_rate": 0.0,
               "apl_rate": 0.0, "loan_draw_frac": 1.0, "loan_draw_year": 0,
               "lapse_dyn_phi": 0.0, "lapse_dyn_cap": 1.0, "commute_int_rate": least}
    expense = {"expense_acq": 0.0, "comm_init_rate": 0.0, "comm_renewal_rate": 0.0,
               "expense_maint_defer": 0.0, "expense_maint_payout": 0.0,
               "expense_claim": 0.0}
    edits = {
        MORT: _written("mort_rate", 0.0, _death_row("M", 31)),
        ANCHOR: _written("omega_age", 123, _anchors("annuity_payout_2007", "M")),
        LAPSE: _then(_written("lapse_rate", 0.0, _segment("premium_paying", 1)),
                     _written("lapse_rate", 1.0, _segment("premium_paying", 2))),
        PRICING: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in pricing.items()]),
        EXPENSE: _then(*[_written("value", v, _key_is("item", k))
                         for k, v in expense.items()]),
        COMMUTE: _written("factor", 0.0, _key_is("remaining_years", 1)),
    }
    model = mx.read_model(_sec_inputs(tmp_path, table, edits), name=_name("ranges"))
    try:
        read = model.Data.model_point_table()
        assert {key: read.at[key] for key in at_edges} == at_edges
        assert model.Data.mort_table().at[("death_cover_2018", "M", 31), "mort_rate"] == 0.0
        assert model.Data.omega_ages()[("annuity_payout_2007", "M")] == 123
        rates = model.Data.lapse_rates()["lapse_rate"]
        assert (rates[("premium_paying", 1)], rates[("premium_paying", 2)]) == (0.0, 1.0)
        values = model.Data.pricing_values()
        assert {k: values[k] for k in pricing} == pricing
        values = model.Data.expense_values()
        assert {k: values[k] for k in expense} == expense
        assert model.Data.commute_last_year() == 14
        assert model.Data.commute_factor_table().at[1, "factor"] == 0.0
        model.Data.model_point_file = "past_sec.csv"
        _refused(model.Data.model_point_table,
                 f"past_sec.csv: lives_if_init must be at most surv_to_payout_init, "
                 f"survival only falling; it is not at point_id [{life}]")
    finally:
        model.close()


# The inputs at the edge of the graduation check's domain that Data accepts (omega_ages'
# rules 6 to 10): the male payout anchors a year apart, the least spacing, their forces
# falling, so that the law's c is below 1; the male death-cover anchors ending at 108,
# one below ω, the anchor at 109 moved there; and a death-cover rate of 0 at 31, an
# anchor whose neighbours are anchors a year away, whose log the check never takes.
DOMAIN_EDGE = {
    ANCHOR: _then(_anchored("M", (60, 61, 62), (0.03, 0.02, 0.015)),
                  _written("age", 108, _death_row("M", 109))),
    MORT: _written("mort_rate", 0.0, _death_row("M", 31)),
}


def test_the_graduation_check_s_domain_is_accepted_at_its_edge(tmp_path):
    """An input at the edge of the graduation check's domain is accepted, and read as
    ``Annuity_JP_S`` reads it (JPLIB-SEC-PLAN.md §9 item 7).

    ``Data`` refuses the anchors on which ``Annuity_JP_S``'s graduation check raises or
    fits a law it does not mean (:data:`UNREADABLE`), and no more: on the inputs of
    :data:`DOMAIN_EDGE`, each at the edge of a rule, S's check and its projection run, and
    so do this model's.  The twin of S point 1, a male issued at 30, which reads the
    death-cover rate at 31 in its fund's recursion and its best estimate, and the payout
    law from 65 in its check, agrees with S: the check's verdict, its residual in every
    month, bit for bit, and ``result_cf``.  The rates the law gives are not the table's,
    so the check fails in both models.
    """
    s = mx.read_model(temp_inputs(tmp_path / "s", model_path(TWIN), edits=DOMAIN_EDGE),
                      name=_name("edge_s"))
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", _committed(), DOMAIN_EDGE),
                        name=_name("edge"))
    try:
        assert sec.Data.omega_ages()[("death_cover_2018", "M")] == 109
        s_proj, sec_proj = _point(s, 1), _row(sec, "twin", 1, 0)
        assert sec_proj.mort_rate_at_age("death_cover_2018", 31) == 0.0
        resid = [[p.check_mort_graduation_resid(t) for t in range(p.proj_len())]
                 for p in (s_proj, sec_proj)]
        assert resid[0] == resid[1]
        assert s_proj.check_mort_graduation() is sec_proj.check_mort_graduation() is False
        assert frame_mismatches(s_proj.result_cf(), sec_proj.result_cf()) == []
    finally:
        sec.close()
        s.close()


def test_a_read_below_the_mortality_table_is_refused_naming_its_point(tmp_path):
    """A read below the first age of a mortality table is refused by the one cell that
    reads it, naming the point and the age, on an extract, so that the point is named by
    its label (§6.9, *the contract's bounds*).

    ``Annuity_JP_S``'s lookup raises ``KeyError``, naming no point.  The 死亡保険用 table's
    male rows are cut to start at 31, so that the twin of the anchor cell, issued at 30,
    has no rate at its first attained age, in its 予定死亡率 or its best estimate; and the
    年金開始後用 table's male rows to start at 61, so that the twin of point 3, annuitising
    at 60, has none at its first payout age.  ``Data`` reads each table, whose ages run on
    from their first, and every point issued older, or annuitising later, reads on.
    Above a table no read is made: the frame ends at the terminal age.  The reader,
    ``mort_rate_at_age``, is asked first, and then the reports.
    """
    anchor, older = _extract_label(1), _extract_label(3)
    cut = (lambda t: ((t["table"] == "death_cover_2018") & (t["sex"] == "M")
                      & (t["age"] < 31))
           | ((t["table"] == "annuity_payout_2007") & (t["sex"] == "M") & (t["age"] < 61)))
    model = _read_extract(tmp_path, edits={MORT: _dropped(cut)})
    try:
        assert model.Data.mort_ages().at[("death_cover_2018", "M"), "first"] == 31
        message = (f"point_id {anchor}: mort_table.csv has no death_cover_2018 rate at "
                   f"attained age 30 for sex M; its first age is 31")
        p = _point(model, anchor)
        _refused(lambda: p.mort_rate_at_age("death_cover_2018", 30), message)
        _refused(lambda: p.mort_rate_base(0), message)
        _refused(p.result_cf, message)
        message = (f"point_id {older}: mort_table.csv has no annuity_payout_2007 rate at "
                   f"attained age 60 for sex M; its first age is 61")
        q = _point(model, older)
        assert q.mort_rate_base(179) > 0.0
        _refused(lambda: q.mort_rate_base(180), message)
        _refused(q.result_pols, message)
        assert len(_point(model, _extract_label(6)).result_cf()) == 420
    finally:
        model.close()


def _committed_text():
    """The committed SEC table read as text, every cell the string the file holds, indexed
    by ``point_id`` as ints.

    Written back through the harness (:func:`jp_sec_support.temp_inputs`), each cell is
    the file's own text, which the models read as they read the committed file: a float
    read and written again comes back as itself wherever pandas' parser can give it back,
    and a test that holds a copy to the committed numbers exactly writes the file's text.
    """
    table = pd.read_csv(model_path(SEC).parent / TABLE, dtype=str, keep_default_na=False)
    labels = pd.Index(table["point_id"].astype(int), name="point_id")
    return table.drop(columns="point_id").set_index(labels)


# The committed rows the float-key test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the life-form anchor's twin, whose frame reads the
# 死亡保険用 table from 30 and the 年金開始後用 table to its terminal age, the payout
# factor's loop over it, and every lapse step; point 5 at its switch, its commutation
# priced off the factor table in month 0; and the loan point issued 13 months on, its
# duration a negative float.  Every other row runs on the full grid (J6).
FLOAT_ROWS = (("twin", 9, 0), ("derived", 5, 120), ("future", 8, -13))

# The model point table's whole columns, and each assumption table's keys, written as
# floats by the float-key test.
WHOLE_COLUMNS = ("duration_mth", "issue_age", "premium_term_y", "defer_gap_y",
                 "annuity_start_age", "payout_term_y", "guar_term_y", "tax_rider",
                 "apl_on", "loan_on")


@pytest.mark.parametrize("grid", GRIDS)
def test_a_key_written_as_a_float_reads_as_annuity_jp_s_reads_it(sec_model, tmp_path,
                                                                 grid):
    """A key written ``65.0`` is the key 65, in every table and in every whole column,
    and a label written ``3.0`` is the point 3.

    ``Annuity_JP_S``'s lookups match a float key to the int the projection asks, and read
    the ages, the terms and the flags with ``int`` and ``bool``, so a table written by a
    tool that writes every number with a decimal point reads the same.  Each assumption
    table's keys, the mortality table's ages, the anchors' ages and terminal ages, the
    lapse steps' years and the commutation factors' counts, and the model point table's
    labels, whole columns and flags (:data:`WHOLE_COLUMNS`) are written as floats, and the
    table is read under the labels the file means, and the rows of
    :data:`FLOAT_ROWS`, which between them read every table at its first and last keys
    read, project what the committed tables project, exactly, and with
    ``JPLIB_SEC_FULL=1`` every other row: the model point table's other cells are written
    as the file's own text (:func:`_committed_text`).
    """
    def as_float(*columns):
        return lambda table: table.assign(**{c: table[c].astype(float) for c in columns})

    def floats(table, *columns):
        return table.assign(**{c: [repr(float(v)) for v in table[c]] for c in columns})

    edits = {MORT: as_float("age"), ANCHOR: as_float("age", "omega_age"),
             LAPSE: as_float("from_year"), COMMUTE: as_float("remaining_years")}
    table = floats(_committed_text(), *WHOLE_COLUMNS)
    table = table.rename(index=lambda p: repr(float(p)))
    folder = _sec_inputs(tmp_path, table, edits)
    model = mx.read_model(folder, name=_name("floats"))
    try:
        read = model.Data.model_point_table()
        assert all(read[c].dtype == float for c in WHOLE_COLUMNS)
        assert read.index.dtype == "int64"
        assert list(read.index) == list(_committed().index)
        for point_id in _rows_of(_committed(), FLOAT_ROWS, grid):
            for report in REPORTS:
                assert frame_mismatches(_point(sec_model, point_id).cells[report](),
                                        _point(model, point_id).cells[report](),
                                        rtol=0, atol=0) == [], (point_id, report)
            _release(model, _key(model, point_id))
    finally:
        model.close()


# The rows whose frames the order test compares by default, as (row_kind, S point,
# source_mth): the life-form anchor's twin, which reads the male rows of both mortality
# tables from 30 to the terminal age, the anchors' graduation and every lapse step; the
# female certain point's twin, the female rows; and point 5 at its switch, which reads the
# commutation factors.  Every other row runs on the full grid (J6).
ORDER_CORE = (("twin", 9, 0), ("twin", 2, 0), ("derived", 5, 120))


@pytest.mark.parametrize("grid", GRIDS)
def test_every_table_reads_the_same_in_any_row_order(tmp_path, grid):
    """Each table ``Data`` accepts in any row order reads the same with its rows reversed
    (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), and the
    anchor table with its lines interleaved.

    ``Data`` checks a table's keys as a set, so it accepts its rows in any order, and the
    model reads every row by its key: each table's first and last ages and each terminal
    age by ``min``, ``max`` and the sorted keys, the anchors in age order for the Makeham
    law and the log-linear graduation, the lapse step at or below the duration, the
    commutation factors by their count and the bases by item.  So from a copy whose model
    point table and five assumption tables are each reversed, and whose anchor table has
    every second line first, and from a copy of the committed tables, the readers give the
    same, the two that sort a table of unique keys, the mortality and lapse tables, the
    same frames, and the rows of :data:`ORDER_CORE` read the same anchors and the same
    Makeham law and project the same frames exactly, by default, and every other row with
    ``JPLIB_SEC_FULL=1``.  A scan that kept the last row it met would read another age's
    rate, and a fit through the anchors in the file's order another law.  The anchor table
    is interleaved, not reversed, because each sex's three payout anchors are equally
    spaced, and through three such anchors reversed the fit is the same law: interleaved,
    neither sex's are in age order or its reverse.
    """
    def backwards(table):
        return table.iloc[::-1].reset_index(drop=True)

    def interleaved(table):
        return pd.concat([table.iloc[1::2], table.iloc[::2]], ignore_index=True)

    edits = {name: backwards for name in (MORT, LAPSE, PRICING, EXPENSE, COMMUTE)}
    edits[ANCHOR] = interleaved
    shipped = _read_edited(tmp_path / "shipped", lambda table: table)
    turned = _read_edited(tmp_path / "turned", lambda table: table.iloc[::-1], edits=edits)
    try:
        assert list(turned.Data.model_point_table().index) == list(range(30, 0, -1))
        anchors = turned.Data.mort_anchor_table_rows()
        for sex in ("M", "F"):
            ages = list(anchors["age"][(anchors["table"] == "annuity_payout_2007")
                                       & (anchors["sex"] == sex)])
            assert ages not in (sorted(ages), sorted(ages, reverse=True)), (sex, ages)
        assert turned.Data.mort_ages().sort_index().equals(
            shipped.Data.mort_ages().sort_index())
        assert turned.Data.omega_ages().sort_index().equals(
            shipped.Data.omega_ages().sort_index())
        assert turned.Data.commute_last_year() == shipped.Data.commute_last_year() == 14
        for reader in ("mort_table", "lapse_table", "lapse_rates"):
            assert turned.Data.cells[reader]().equals(shipped.Data.cells[reader]()), reader
        found = []
        for label in _rows_of(_committed(), ORDER_CORE, grid):
            mine, want = _point(turned, label), _point(shipped, label)
            for report in REPORTS:
                found += [f"point {label}, {report}: {line}" for line in frame_mismatches(
                    want.cells[report](), mine.cells[report](), rtol=0, atol=0)]
            for cell in ("annuity_due_life_factor", "annuity_due_factor",
                         "commute_value_pp"):
                if mine.duration_mth_init() <= mine.annuitisation_t():
                    a, b = mine.cells[cell](), want.cells[cell]()
                    if a != b:
                        found.append(f"point {label}, {cell}: {a!r}, not {b!r}")
            for cell, table in (("makeham_coeff", "annuity_payout_2007"),
                                ("mort_anchor_ages", "death_cover_2018")):
                a, b = mine.cells[cell](table), want.cells[cell](table)
                if a != b:
                    found.append(f"point {label}, {cell}({table!r}): {a!r}, not {b!r}")
            _release(turned, _key(turned, label))
            _release(shipped, _key(shipped, label))
        assert not found, found[:10]
    finally:
        turned.close()
        shipped.close()


def test_a_payout_table_past_omega_age_max_is_refused_by_proj_len(tmp_path):
    """A payout table carried past ``omega_age_max`` is refused on every point of that sex,
    and admitted once the Reference is moved (§6.9, *an input that lengthens cover*).

    The anchor table's female terminal age of the 年金開始後用 table is written 127, one past
    the last age the rates hold, which ``Data`` admits (:data:`UNREADABLE` refuses 128).
    It would lengthen the female life form's cover past the caches the C step sizes from
    ``omega_age_max``, 126, so ``proj_len()`` refuses each female point by name, the
    certain form among them, whose own frame it does not lengthen, since the bound is the
    contract's and not the form's; each male point projects as committed.  With
    ``omega_age_max`` at 127 the female points project again.
    """
    edits = {ANCHOR: _written("omega_age", 127, _anchors("annuity_payout_2007", "F"))}
    model = mx.read_model(_sec_inputs(tmp_path, _committed(), edits), name=_name("omega"))
    try:
        assert model.Data.omega_ages()[("annuity_payout_2007", "F")] == 127
        table = model.Data.model_point_table()
        female = table.index[table["sex"] == "F"].tolist()
        assert female == [2, 5, 8, 15, 20, 25, 26, 30], female
        for label in female:
            _refused(_point(model, label).result_cf,
                     f"point_id {label}: the terminal age of annuity_payout_2007 for sex F, "
                     f"127, is above omega_age_max, 126")
        assert _point(model, 1).proj_len() == 540
        model.Projection.omega_age_max = 127
        assert [_point(model, label).proj_len() for label in (2, 5, 30)] == [540, 240, 553]
    finally:
        model.close()


# ---------------------------------------------------------------------------
# The two clocks


def test_the_two_clocks_on_the_shipped_points(sec_model):
    """``t`` counts from the valuation date; ``duration_mth(t)`` from issue (D3, D4).

    On a twin of S's new business the two coincide, and its policies enter as new business
    at ``t = 0``.  The life-form point valued at 245 is in payout, in policy year 21, at
    attained age 70 at ``t = 0``, has 620 months of cover left, and is on the books from
    ``t = 0`` with no new business.  The point issued 13 months on has nothing in force and
    nothing to do before ``t = 13``, and a frame of 553 months.  The life-form point valued
    in the first month of its terminal age, 122, loses every life in force at ``t = 0`` to
    the mortality cap, and nothing is carried into ``t = 1``, as S carries nothing into its
    ``pols_if(865)``.  A timing the model does not know is refused rather than answered
    with another count.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert [twin.duration_mth(t) for t in (0, 1, 539)] == [0, 1, 539]
    assert (twin.t_entry(), twin.pols_if_init(), twin.pols_new_biz(0), twin.pols_if(0)) == (
        0, 0.0, 1.0, 1.0)
    assert (twin.end_mth(), twin.proj_len()) == (540, 540)
    old = _row(sec_model, "derived", 4, 245)
    assert (old.duration_mth(0), old.policy_year(0), old.age(0)) == (245, 21, 70)
    assert old.duration_mth(0) > old.annuitisation_t() == 240
    assert (old.proj_len(), old.t_entry(), old.pols_new_biz(0)) == (620, 0, 0.0)
    assert old.is_active(619) and not old.is_active(620)
    assert old.pols_if_init() == old.pols_if(0) == old.policy_count() > 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert (fut.duration_mth(0), fut.t_entry(), fut.proj_len()) == (-13, 13, 553)
    assert not fut.is_active(12) and fut.is_active(13)
    assert (fut.pols_if_init(), fut.pols_new_biz(13), fut.pols_if(13)) == (0.0, 1.0, 1.0)
    last = _row(sec_model, "derived", 4, 864)
    assert (last.proj_len(), last.age(0), last.mort_rate(0)) == (1, 122, 1.0)
    assert last.pols_if(0) > 0.0 and last.pols_death(0) == last.pols_if(0)
    assert last.pols_if_at(1, _code(last, "BEF_NB")) == 0.0 and last.pols_if(1) == 0.0
    _refused(lambda: old.pols_if_at(0, "BEF_NOTHING"), "invalid timing")


def test_acquisition_and_initial_commission_are_charged_on_new_business_only(sec_model):
    """The acquisition expense and the initial commission fall in the issue month, on the
    policies issued, and on nothing else (§6.9).

    ``Annuity_JP_S`` charges them on the count at ``t = 0``, its issue month, which a point
    valued in force would read as a second issue.  Here each is charged on
    ``pols_new_biz(t)``: a twin pays both at ``t = 0``; the point with no 据置期間 valued at
    168, its last premium in month 0, pays neither, its first month's expense the
    maintenance alone and its commission the renewal alone; and the point issued 13 months
    on pays nothing before ``t = 13`` and both there, its maintenance a year inflated.
    """
    twin = _row(sec_model, "twin", 1, 0)
    assert twin.expenses(0) == 30000.0 + 4000.0 / 12.0 * twin.pols_if(0)
    assert twin.commissions(0) == 0.4 * twin.premium_pp() * twin.pols_new_biz(0) == 72000.0
    old = _row(sec_model, "derived", 3, 168)
    assert old.pols_new_biz(0) == 0.0
    assert old.expenses(0) == 4000.0 / 12.0 * 1.0 * old.pols_if(0)
    assert old.commissions(0) == 0.02 * old.premiums(0) > 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert all(fut.expenses(t) == fut.commissions(t) == 0.0 for t in range(13))
    assert fut.commissions(13) == 0.4 * fut.premium_pp() * fut.policy_count() > 0.0
    assert fut.expenses(13) == 30000.0 + 4000.0 / 12.0 * (1.0 + INFLATION) * fut.pols_if(13)


def test_the_premium_and_renewal_commission_run_on_the_policy_clock(sec_model):
    """The premium falls at each 契約応当日 of the 保険料払込期間, and renewal commission from
    policy year 2 to its end, on the policy clock (§6.9).

    The anchor cell valued at 125 pays no premium at ``t = 0``, five months past an
    anniversary, and pays its twelfth at ``t = 7``, policy month 132, with renewal
    commission on it.  The point with no 据置期間 valued at 168 pays its fifteenth and last
    at ``t = 0`` and none at ``t = 12``, its 払込満了.  The point issued 13 months on pays its
    first at ``t = 13``, with no renewal commission, none at ``t = 14`` or 24, and its second
    at ``t = 25``, its twelfth policy month, renewal commission on it.
    """
    anchor = _row(sec_model, "derived", 1, 125)
    assert anchor.premiums(0) == anchor.commissions(0) == 0.0
    assert anchor.premiums(7) == anchor.premium_pp() * anchor.pols_if(7) > 0.0
    assert anchor.commissions(7) == 0.02 * anchor.premiums(7)
    last = _row(sec_model, "derived", 3, 168)
    assert last.premiums(0) > 0.0 and last.premiums(12) == last.commissions(12) == 0.0
    fut = _row(sec_model, "future", 8, -13)
    assert fut.premiums(13) == fut.premium_pp() * fut.pols_if(13)
    assert fut.commissions(13) == 0.4 * fut.premium_pp() * fut.policy_count()
    assert [fut.premiums(t) for t in (12, 14, 24)] == [0.0, 0.0, 0.0]
    assert [fut.commissions(t) for t in (12, 14, 24)] == [0.0, 0.0, 0.0]
    assert fut.commissions(25) == 0.02 * fut.premiums(25) > 0.0


def test_the_switch_runs_on_the_policy_clock(sec_model, tmp_path):
    """The 年金支払開始日 falls at policy month ``n``, whatever month of the valuation clock
    it is, and the count in payout reads the count at ``max(n, t_entry)`` (§6.9; R2).

    The anchor cell valued at 360 reads the 死亡保険用 table, the deferral's best-estimate
    factor and its maintenance to ``t = 59``, and the 年金開始後用 table, the payout's
    factor and its maintenance from ``t = 60``, policy month 420, where B is struck, its
    first instalment paid on the count there, and its count carried on unchanged, no
    policy commuting.  The anchor cell valued at its switch strikes B in month 0 from the
    年金原資 it opens with, and the point whose every policy commutes, valued at its
    switch, pays the commuted value of B over its ten instalments on its whole count in
    month 0, from the 年金原資 it opens with, worked here: B is ``(F (1 - theta) +
    dividends) / adue(10)`` rounded down to the 100 yen, nothing after.  A point valued in
    payout carries its count, the certain form's in full to its last month, where it
    matures.  And the lapses stop at the switch on the policy clock, which the shipped
    rate of 0 from the anniversary before it hides: on a lapse table at 5% there, the
    anchor cell valued at 360 lapses to ``t = 59`` and from ``t = 60`` none, the rate read
    on.
    """
    early = _row(sec_model, "derived", 1, 360)
    assert [early.mort_table_name(t) for t in (59, 60)] == ["death_cover_2018",
                                                           "annuity_payout_2007"]
    factors = [early.pricing_basis(f"mort_be_factor_{phase}") for phase in ("defer", "payout")]
    assert [early.mort_be_factor(t) for t in (59, 60)] == factors and factors[0] != factors[1]
    assert [early.mort_rate(t) for t in (59, 60)] == [
        min(f * early.mort_rate_base(t), 1.0) for f, t in zip(factors, (59, 60))]
    assert early.expenses(59) == 4000.0 / 12.0 * early.inflation_factor(59) * early.pols_if(59)
    assert early.expenses(60) == 2000.0 / 12.0 * early.inflation_factor(60) * early.pols_if(60)
    b = early.annuity_amount_pp()
    assert early.claims(60, _code(early, "ANNUITY")) == b * early.pols_if(60) > 0.0
    assert early.pols_if(61) == early.pols_if(60) - early.pols_commute(60) == early.pols_if(60)
    at = _row(sec_model, "derived", 1, 420)
    assert at.annuity_fund_pp() == at.av_pp_prev_anniv_init() == at.av_pp(35)
    assert at.annuity_amount_pp() == b
    whole = _row(sec_model, "derived", 5, 120)
    f = whole.av_pp_prev_anniv_init()
    assert whole.annuity_fund_pp() == f
    gross = f * (1.0 - whole.annuitisation_charge()) + whole.div_acc_pp(10)
    want = float(int(gross / whole.annuity_due_factor() / 100.0)) * 100.0
    assert whole.annuity_amount_pp() == want > 0.0
    assert whole.pols_commute(0) == whole.pols_if(0) > 0.0
    assert whole.claims(0, _code(whole, "COMMUTATION")) == (
        want * whole.commute_factor(10) * whole.pols_if(0))
    assert whole.claims(0, _code(whole, "ANNUITY")) == 0.0
    assert all(whole.pols_if(t) == 0.0 for t in range(1, whole.proj_len()))
    carried = _row(sec_model, "derived", 1, 431)
    last = carried.proj_len() - 1
    assert all(carried.pols_if(t) == carried.policy_count() for t in range(last + 1))
    assert carried.pols_maturity(last) == carried.pols_if(last) > 0.0
    model = _read_edited(tmp_path, lambda t: t, {LAPSE: lambda t: t.assign(
        lapse_rate=t["lapse_rate"].where(t["segment"] != "pre_annuitisation", 0.05))})
    try:
        late = _row(model, "derived", 1, 360)
        assert late.lapse_rate(59) == late.lapse_rate(60) > 0.0
        assert late.pols_lapse(59) > 0.0 == late.pols_lapse(60)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# NaN at the bounds, and the checks


# A NaN sent to each bound, as (the bound, the S point whose twin reads it, the calls that
# must give the float NaN, and the cells whose value at the given arguments is set to NaN
# before any call).  Each bound is Annuity_JP_S's, its operands in its order wherever they
# are numbers, and a NaN in any operand kept: the mortality and lapse caps, min(x, 1.0),
# the bound second; the dynamic lapse's floor at 0 on the rate's excess, a NaN rate, and
# its floor at 1 and cap on the multiplier, a NaN phi, each of which S's max and min, their
# bounds first, would read as the multiplier's floor of 1; the floors at 0 of the death
# benefit and the cash value net of the balances, of the surrender charge's run-off, of the
# 年金原資, and of the deaths in payout; the cash value's floor and its cap at the death
# benefit, a NaN in the fund or in the cap; the loan's cap, a NaN in the balance carried
# or in the cash value capping it; the life form's count, max(1{guarantee}, L(t) / L(n)),
# and the annuity factor's weight, max(1{j < g}, survival), each of which S's max would
# read as the guarantee's 1.  No input the frame accepts sends a NaN to them, since Data
# refuses each input that is not a finite number in its range, so the values are set in a
# cell; the C step brings them to its form.
NAN_BOUNDS = [
    ("the mortality cap, min(q, 1.0)", 1,
     [("mort_rate", (0,)), ("mort_rate_mth", (0,)), ("lives_if", (1,)),
      ("pols_if_frac", (1,))], (("mort_rate_base", (0,)),)),
    ("the lapse cap, min(w M, 1.0)", 1,
     [("lapse_rate", (0,)), ("lapse_rate_mth", (0,)), ("pols_lapse", (0,)),
      ("pols_if_frac", (1,))], (("lapse_rate_base", (0,)),)),
    ("the dynamic lapse's floor at 1 and cap, a NaN phi", 8,
     [("lapse_dyn_factor", (0,)), ("lapse_rate", (0,))],
     (("pricing_basis", ("lapse_dyn_phi",)),)),
    ("the dynamic lapse's floor at 0, a NaN new-business rate", 8,
     [("lapse_dyn_factor", (0,)), ("lapse_rate", (0,))], (("rate_new", ()),)),
    ("the floors net of the balances, a NaN loan", 8,
     [("db_pp_net", (20,)), ("db_net_at_m", (241,)), ("cv_pp_net", (20,)),
      ("cv_net_at_m", (241,)), ("loan_pp", (21,)), ("annuity_fund_pp", ())],
     (("loan_pp", (20,)),)),
    ("the loan's cap, a NaN cash value", 8, [("loan_pp", (21,))], (("cv_pp", (21,)),)),
    ("the cash value's floor and cap, a NaN fund", 1,
     [("cv_pp", (5,)), ("cv_at_m", (61,)), ("cv_pp_net", (5,)), ("cv_net_at_m", (61,))],
     (("av_pp", (5,)),)),
    ("the cash value's cap, a NaN death benefit", 1, [("cv_pp", (5,))],
     (("db_pp", (5,)),)),
    ("the monthly cash value's cap, a NaN death benefit", 1, [("cv_at_m", (61,))],
     (("db_at_m", (61,)),)),
    ("the surrender charge's run-off floor", 1,
     [("surr_charge_pp", (5,)), ("surr_charge_at_m", (61,)), ("cv_pp", (5,)),
      ("cv_at_m", (61,))], (("pricing_basis", ("surr_charge_years",)),)),
    ("the 年金原資's floor", 1, [("annuity_fund_pp", ())], (("av_pp", (35,)),)),
    ("the annuity factor's weight, a NaN survival", 9, [("annuity_due_life_factor", ())],
     (("mort_rate_at_age", ("annuity_payout_2007", 70)),)),
    ("the life form's count, a NaN survival", 9,
     [("pols_if_frac", (425,)), ("pols_if", (425,))], (("lives_if", (425,)),)),
    ("the deaths' floor past the guarantee", 9, [("pols_death", (600,))],
     (("pols_if_frac", (601,)),)),
]


@pytest.mark.parametrize("bound, s_point, calls, put", NAN_BOUNDS,
                         ids=[c[0] for c in NAN_BOUNDS])
def test_a_nan_that_reaches_a_bound_stays_nan(bound, s_point, calls, put):
    """A NaN that reaches a bound stays NaN, and is not read as the bound (§6.9;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

    ``min`` keeps its first argument unless a later one compares smaller, and ``max`` unless
    a later one compares larger, in modelx and compiled alike, and no comparison with NaN
    holds, so with its bound first each would turn a NaN into the bound, and with its bound
    second a NaN bound into no bound.  Each of :data:`NAN_BOUNDS` keeps
    ``Annuity_JP_S``'s operands where they are numbers, and the NaN where one is not.  The
    value is set in a cell of the twin of the S point, on a model read for the test, and
    every call must give the float NaN.
    """
    model = mx.read_model(model_path(SEC), name=_name("nan"))
    try:
        p = _row(model, "twin", s_point, 0)
        for name, args in put:
            p.cells[name][args] = float("nan")
        lost = [f"{name}{args} = {value!r}" for name, args in calls
                for value in [p.cells[name](*args)]
                if not (type(value) is float and math.isnan(value))]
        assert not lost, f"{bound} loses a NaN: {lost}"
    finally:
        model.close()


# Each check and the residual it compares.
CHECKS = [("check_pols_roll_fwd", "check_pols_roll_fwd_resid"),
          ("check_lives_roll_fwd", "check_lives_roll_fwd_resid"),
          ("check_fund", "check_fund_resid"),
          ("check_cv_cap", "check_cv_cap_resid"),
          ("check_annuity_total", "check_annuity_total_resid"),
          ("check_net_cf", "check_net_cf_resid"),
          ("check_mort_graduation", "check_mort_graduation_resid")]


def _check_args(p, check):
    """The arguments ``check`` reads its residual at on ``p``: the frame, ``t = 0 ..
    proj_len() - 1``, and for the fund's, the anniversaries ``s = d_0 .. proj_years() -
    1``, none on a point valued in payout, where the check reads no year."""
    if check == "check_fund":
        if p.duration_init() >= p.annuitisation_y():
            return []
        return [(s,) for s in range(p.duration_init(), p.proj_years())]
    return [(t,) for t in range(p.proj_len())]


def test_no_check_passes_a_tolerance_that_is_not_a_number():
    """No check passes where its tolerance is not a number: each is refused it by name,
    before it compares (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11).

    A check is ``abs(resid) <= tolerance`` over its range, or ``resid >= -tolerance``, and
    no comparison with NaN holds, so a NaN tolerance would fail it, and the fund's on a
    point valued in payout, which compares nothing, would pass it.  ``roll_fwd_tol`` at
    NaN, set on a model read for the test before it computes anything, is refused by every
    check of every committed point of each kind, each asking the frame first, the fund's
    included; on the shipped tolerance each is the bool True.
    """
    rows = (("twin", 1, 0), ("derived", 4, 245), ("future", 8, -13))
    for tolerance in (math.nan, None):
        model = mx.read_model(model_path(SEC), name=_name("nan_check"))
        try:
            if tolerance is None:
                assert model.Projection.roll_fwd_tol == 1e-10
            else:
                model.Projection.roll_fwd_tol = tolerance
            for row in rows:
                p = _row(model, *row)
                label = _label(model.Data.model_point_table(), *row)
                for check, _ in CHECKS:
                    if tolerance is not None:
                        _refused(p.cells[check],
                                 f"point_id {label}: roll_fwd_tol must be a finite number, "
                                 f"not nan")
                    else:
                        assert p.cells[check]() is True, (row, check)
        finally:
            model.close()


def _nan_at_the_first_month(t):
    """A residual NaN at ``t = 0``, the first month of a check, and 0 at every other: one
    of the formulas a test puts in place of a residual's, each read in the Space's
    namespace."""
    return float("nan") if t == 0 else 0.0


def _nan_in_the_last_month(t):
    """A residual NaN in the frame's last month, ``proj_len() - 1``, and 0 elsewhere."""
    return float("nan") if t == proj_len() - 1 else 0.0              # noqa: F821


def _nan_at_the_first_anniversary(s):
    """The fund's residual NaN at ``d_0``, the first year its check reads, and 0 at every
    other."""
    return float("nan") if s == duration_init() else 0.0             # noqa: F821


def _nan_in_the_last_year(s):
    """The fund's residual NaN in the last year its check reads, ``proj_years() - 1``, and
    0 elsewhere."""
    return float("nan") if s == proj_years() - 1 else 0.0           # noqa: F821


# The committed rows the test below reads by default, a row of each kind, as (row_kind,
# S point, source_mth): the life form's twin; the anchor cell at its switch; the life form
# in payout inside its guarantee, whose fund's check reads no year; the APL point with a
# balance; and the point issued 13 months on.  The full grid reads every other row (J6).
NAN_RESID_CORE = (("twin", 9, 0), ("derived", 1, 420), ("derived", 4, 245),
                  ("derived", 7, 50), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
@pytest.mark.parametrize("check, resid", CHECKS, ids=[c[0] for c in CHECKS])
def test_a_check_fails_a_residual_that_is_not_a_number(sec_model, check, resid, grid):
    """Each check returns False where its residual is NaN at one argument of its range,
    either end (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11; JPLIB-SEC-PLAN.md §4,
    *Settled by Medical's E step*).

    No input the frame accepts gives a residual a NaN, so the residual's formula is
    replaced, on a model read for the test, by one that is NaN at one argument and 0 at
    every other: the first of the check's own range, then its last (:func:`_check_args`),
    the fund's its first and last years.  On each committed row the residual is
    NaN at that argument and at no other of the range, and the check is the bool False
    each time, where with its own formula it is True: by default on five rows, one of each
    kind (:data:`NAN_RESID_CORE`), and with ``JPLIB_SEC_FULL=1`` on every other.  A row
    valued in payout gives the fund's check no year to read, and its check is True.  A
    check that asked whether any residual was past its tolerance, ``not abs(r) > tol``,
    would pass NaN, and a loop that stopped a year short, or started a month late, would
    pass the argument it skips.
    """
    if check == "check_fund":
        formulas = (_nan_at_the_first_anniversary, _nan_in_the_last_year)
    else:
        formulas = (_nan_at_the_first_month, _nan_in_the_last_month)
    model = mx.read_model(model_path(SEC), name=_name("nan_resid"))
    try:
        table = model.Data.model_point_table()
        rows = set(_rows_of(table, NAN_RESID_CORE, grid))
        keys = [key for key, label in zip(point_keys(model), table.index) if label in rows]
        assert len(keys) == (5 if grid == "core" else len(table) - 5), keys
        for n, formula in enumerate(formulas):
            model.Projection.cells[resid].formula = formula
            for key in keys:
                p, shipped = projection(model, key), projection(sec_model, key)
                args = _check_args(p, check)
                if not args:
                    assert p.duration_init() >= p.annuitisation_y(), key
                    assert p.cells[check]() is True, key
                    continue
                index = args[0] if n == 0 else args[-1]
                where = (key, formula.__name__, index)
                assert math.isnan(p.cells[resid](*index)), where
                assert sum(math.isnan(p.cells[resid](*a)) for a in args) == 1, where
                assert shipped.cells[check]() is True, where
                assert p.cells[check]() is False, where
                _release(model, key)
    finally:
        model.close()


def test_the_instalment_check_fails_a_total_that_is_not_a_number(sec_model):
    """``check_annuity_total`` is False where the instalments' total from the valuation
    date is NaN and every instalment's residual a number (JPLIB-SEC-PLAN.md §4, *Settled by
    Medical's E step*).

    The check compares two things: each guaranteed instalment with B, its residual, which
    the test above holds, and the instalments due from the valuation date, summed over
    every month of the guarantee, with their number times B.  A NaN instalment in a month
    between two instalment dates, where the residual is 0 without reading it, leaves every
    residual a number and the total NaN: a check that asked whether the total was past its
    tolerance, ``not abs(total - due B) > tol``, would pass it.  On the anchor cell at its
    switch, whose ten instalments fall in months 0, 12, .. 108, the instalment of month 1
    is set to NaN on a model read for the test.
    """
    assert _row(sec_model, "derived", 1, 420).check_annuity_total() is True
    model = mx.read_model(model_path(SEC), name=_name("nan_total"))
    try:
        p = _row(model, "derived", 1, 420)
        p.cells["annuity_pp"][1] = float("nan")
        assert not any(math.isnan(p.check_annuity_total_resid(t))
                       for t in range(p.proj_len()))
        assert p.check_annuity_total() is False
    finally:
        model.close()


# A power an input the model accepts pushes past the largest float, as (case, the edits of
# the inputs both models read, the edit of the SEC table, the S point and the call that
# meets it): expense inflation of 1e20 a year, past it at t = 192, (1e20)^16, on the twin
# of the point whose every policy commutes, the shortest frame that reaches it (J6); and a
# payout 予定利率 of 1e10 on the life form, its annuity factor's discount past it at the
# 32nd year of the loop to ω, (1e10)^31, which S reads from its pricing table and this
# model from the point's column.  Python's float power raises OverflowError past the
# largest float, in both models, from a finite base; Data refuses an infinite base
# (UNREADABLE).  No other power of the model can leave the floats on an input Data
# accepts: each decrement's monthly rate raises a number from 0 to 1 to the power 1/12,
# each other discount is a power below 1, and the graduation check's Makeham law, its
# powers of c and its exponential, Data holds finite at every age the check reads, refusing
# the anchors on which they would leave the floats (omega_ages' rule 8, UNREADABLE).
OVERFLOWS = [
    ("expense inflation past the largest float",
     {EXPENSE: _written("value", 1e20, _key_is("item", "inflation_rate"))}, None, 5,
     "inflation_factor", (192,)),
    ("a payout rate past the largest float in the life annuity's factor",
     {PRICING: _written("value", 1e10, _key_is("item", "int_rate_payout"))},
     _set("int_rate_payout", [9], 1e10), 9, "annuity_due_life_factor", ()),
]


@pytest.mark.parametrize("case, edits, sec_edit, s_point, cell, args", OVERFLOWS,
                         ids=[c[0] for c in OVERFLOWS])
def test_a_power_past_the_largest_float_raises_python_s_overflow(tmp_path, case, edits,
                                                                 sec_edit, s_point, cell,
                                                                 args):
    """Each power an accepted input pushes past the largest float raises what
    ``Annuity_JP_S`` raises: Python's ``OverflowError``, on the twin of the S point,
    through the same call (:data:`OVERFLOWS`), and through its report."""
    s_folder = temp_inputs(tmp_path / "s", model_path(TWIN), edits=edits)
    s = mx.read_model(s_folder, name=_name("overflow_s"))
    table = sec_edit(_committed()) if sec_edit is not None else _committed()
    sec = mx.read_model(_sec_inputs(tmp_path / "sec", table, edits),
                        name=_name("overflow"))
    try:
        outcomes = []
        for proj in (_point(s, s_point), _row(sec, "twin", s_point, 0)):
            for call in (lambda: proj.cells[cell](*args), proj.result_cf):
                try:
                    call()
                    outcomes.append("returned")
                except Exception as err:            # the outcome compared
                    outcomes.append(_raised(err))
        assert outcomes[0].startswith("OverflowError") and len(set(outcomes)) == 1, (
            outcomes)
    finally:
        sec.close()
        s.close()


# ---------------------------------------------------------------------------
# An extract


# The rows of the extract the test projects by default, as (row_kind, S point,
# source_mth), a row of each kind: the twin of the point whose every policy commutes, the
# shortest frame issued now; the life form in payout inside its guarantee, its survival at
# the switch carried; and the point issued 13 months on.  Every other row is projected on
# the full grid (J6).
EXTRACT_ROWS = (("twin", 5, 0), ("derived", 4, 245), ("future", 8, -13))


def _extract():
    """The committed table as an administration extract would hold it: without the
    generator's columns, and labelled :data:`EXTRACT_LABELS`."""
    extract = _committed().drop(columns=list(generated_columns(SPEC)))
    extract.index = pd.Index(EXTRACT_LABELS, name="point_id")
    return extract


# How run_sec.py describes the life-form point 4's product.
LIFE_PRODUCT = ("M50 kojin nenkin hoken (individual annuity), premium 600,000 JPY a year "
                "for 10 years, 10-year deferral gap, annuity from age 70: whole-life annuity "
                "with a 10-year guarantee, tax rider")


@pytest.mark.parametrize("grid", GRIDS)
def test_an_in_force_extract_needs_none_of_the_generator_columns(sec_model, tmp_path, grid):
    """The model reads the in-force interface and S's columns, never where a row came from,
    and names each point by its label, wherever the row stands.

    ``row_kind``, ``source_policy_id`` and ``source_mth`` record how the generator made
    each shipped row, and an administration extract carries none of them.  Read without
    them, every label changed, a row of each kind (:data:`EXTRACT_ROWS`) projects what the
    committed table projects, in every report, exactly, and with ``JPLIB_SEC_FULL=1`` every
    other row; and ``run_sec.py``, run beside that extract, prints the point without
    saying where it came from.  On every shipped row ``source_mth`` equals
    ``duration_mth``, so a formula that read the one for the other would pass every test
    that leaves ``duration_mth`` as generated.  And a refusal names the extract's label.
    """
    extract = _extract()
    absent = ("row_kind", "source_policy_id", "source_mth")
    assert absent == generated_columns(SPEC), generated_columns(SPEC)
    assert not set(absent) & set(extract.columns), list(extract.columns)
    committed = _committed()
    assert (committed["source_mth"] == committed["duration_mth"]).all()
    folder = _sec_inputs(tmp_path / "extract", extract)
    model = mx.read_model(folder, name=_name("extract"))
    try:
        table = model.Data.model_point_table()
        assert not set(generated_columns(SPEC)) & set(table.columns)
        assert list(table.index) == list(EXTRACT_LABELS)
        keys, base_keys = point_keys(model), point_keys(sec_model)
        for at in [list(committed.index).index(label)
                   for label in _rows_of(committed, EXTRACT_ROWS, grid)]:
            mine, base = projection(model, keys[at]), projection(sec_model, base_keys[at])
            for report in REPORTS:
                assert frame_mismatches(base.cells[report](), mine.cells[report](),
                                        rtol=0, atol=0) == [], (keys[at], report)
            _release(model, keys[at])
    finally:
        model.close()
    if grid == "full":
        return
    runner = folder.parent / "run_sec.py"
    shutil.copy(model_path(SEC).parent / "run_sec.py", runner)
    label = extract.index[extract["policy_id"] == "JP-ANN-0004-M245"][0]
    out = _run_sec(runner, str(label))
    count = _row(sec_model, "derived", 4, 245).pols_if(0)
    assert out.splitlines()[:2] == [
        f"model point {label}: JP-ANN-0004-M245 - {LIFE_PRODUCT}",
        f"at the valuation date: in force 245 months, in payout: policy year 21, attained "
        f"age 70, {count:.6f} in force"]
    last = extract.index[extract["policy_id"] == "JP-ANN-0004-M864"][0]
    moved = _set("duration_mth", [last], 865)(extract)
    model = mx.read_model(_sec_inputs(tmp_path / "moved", moved), name=_name("moved"))
    try:
        _refused(_point(model, last).result_cf,
                 f"point_id {last}: duration_mth 865 is at or past the end of cover, "
                 f"policy month 865")
    finally:
        model.close()


# ---------------------------------------------------------------------------
# The runner


# How run_sec.py describes the anchor cell's product, S point 1's.
ANCHOR_PRODUCT = ("M30 kojin nenkin hoken (individual annuity), premium 180,000 JPY a year "
                  "for 30 years, 5-year deferral gap, annuity from age 65: 10-year kakutei "
                  "nenkin (annuity-certain), tax rider")

# The decimals run_sec.py prints result_cf's columns to: the count in force to six, every
# cash flow to 2; and the count a projection year takes at its first month.
DECIMALS = {"pols_if": 6}
YEAR_COUNTS = ("pols_if",)


def _rounded(frame):
    """``frame`` rounded as ``run_sec.py`` prints it (:data:`DECIMALS`)."""
    return frame.round({c: DECIMALS.get(c, 2) for c in frame.columns})


def _standing(p):
    """What ``run_sec.py`` says of point ``p`` at the valuation date, stated here."""
    d = p.duration_mth_init()
    if d < 0:
        return f"to be issued at t = {-d}, {-d} months after the valuation date"
    if d == 0:
        return "issued at the valuation date, t = 0"
    phase = "deferral" if d < p.annuitisation_t() else "payout"
    return (f"in force {d} months, in {phase}: policy year {p.policy_year(0)}, attained "
            f"age {p.age(0)}, {p.pols_if(0):.6f} in force")


# The rows the block runs on by default, a copy of the runner beside them, as (row_kind,
# S point, source_mth), a row of each kind: the twin of the point whose every policy
# commutes, the shortest frame issued now; the life form at its terminal age, the shortest
# frame in force, one month; and the point issued 13 months on.  The full grid runs the
# block on the committed table (J6).
BLOCK_CORE = (("twin", 5, 0), ("derived", 4, 864), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_run_sec_prints_a_point_and_the_block(sec_model, grid, tmp_path):
    """The runner prints one point, saying where it came from, and the block (D8).

    Each mode in an interpreter of its own, as a user runs it, with exit code 0 and ASCII
    output, so that it prints on a Windows console under any code page.  The numbers are
    the model's.  The anchor cell, the runner's default, with its lines at the valuation
    date, each asserted whole, so that a longer number cannot pass for the one asserted,
    and its first twelve rows of cash flows and counts.  Point 17, the life form in payout
    at 245, with its state at ``t = 0``; point 25, the loan point at 241; and point 30, to
    be issued 13 months on: each with the lines that say where its row came from and where
    it stands, which only the committed table's generator columns can say.  And the block:
    a line for each point, in table order, and no more, its first twelve rows, which must
    be the points' frames summed row by row, as this test sums them, and those frames
    summed into projection years, each year's count that in force in its first month.  The
    default run runs the anchor cell and point 17, and the block on three rows of the
    committed table, a copy of the runner beside them, a row of each kind
    (:data:`BLOCK_CORE`); ``JPLIB_SEC_FULL=1`` runs points 25 and 30, and the block on the
    committed table, its 30 points.
    """
    runner = model_path(SEC).parent / "run_sec.py"
    p = _row(sec_model, "derived", 4, 245)
    loan = _row(sec_model, "derived", 8, 241)
    points = {
        "17": [f"model point 17: JP-ANN-0004-M245 (S's JP-ANN-0004 at its month 245) - "
               f"{LIFE_PRODUCT}",
               f"at the valuation date: in force 245 months, in payout: policy year 21, "
               f"attained age 70, {p.pols_if(0):.6f} in force",
               "proj_len = 620 months from the valuation date (t = 0..619); cover ends at "
               "policy month 865",
               "basis fixed at issue: deferral rate 1.0000%, payout rate 0.6500%, loan rate "
               "2.4000%",
               f"state at t = 0: annuitant's survival {p.lives_if_init():.6f}, fund at the "
               f"switch JPY {p.av_pp_prev_anniv_init():,.2f}, annuity B JPY "
               f"{p.annuity_amount_pp_init():,.0f} a year, survival at the switch "
               f"{p.surv_to_payout_init():.6f}"],
        "25": ["model point 25: JP-ANN-0008-M241 (S's JP-ANN-0008 at its month 241) - F30 "
               "kojin nenkin hoken (individual annuity), premium 180,000 JPY a year for 30 "
               "years, 5-year deferral gap, annuity from age 65: 10-year kakutei nenkin "
               "(annuity-certain), tax rider, policy loan, dividend 0.200%",
               f"at the valuation date: in force 241 months, in deferral: policy year 21, "
               f"attained age 50, {loan.pols_if(0):.6f} in force"],
        "30": ["model point 30: JP-ANN-0008-F13 (S's JP-ANN-0008, issued 13 months on) - "
               "F30 kojin nenkin hoken (individual annuity), premium 180,000 JPY a year for "
               "30 years, 5-year deferral gap, annuity from age 65: 10-year kakutei nenkin "
               "(annuity-certain), tax rider, policy loan, dividend 0.200%",
               "at the valuation date: to be issued at t = 13, 13 months after the "
               "valuation date",
               "proj_len = 553 months from the valuation date (t = 0..552); cover ends at "
               "policy month 540"]}
    for point_id, lines in points.items():
        if (point_id == "17") == (grid == "core"):
            assert _run_sec(runner, point_id).splitlines()[:len(lines)] == lines, point_id
    table = sec_model.Data.model_point_table()
    labels = list(table.index)
    if grid == "core":
        out = _run_sec(runner)
        assert out.splitlines()[:4] == [
            f"model point 1: JP-ANN-0001 (S's JP-ANN-0001) - {ANCHOR_PRODUCT}",
            "at the valuation date: issued at the valuation date, t = 0",
            "proj_len = 540 months from the valuation date (t = 0..539); cover ends at "
            "policy month 540",
            "basis fixed at issue: deferral rate 1.0000%, payout rate 0.6500%, loan rate "
            "2.4000%"]
        anchor = _row(sec_model, "twin", 1, 0)
        assert _rounded(anchor.result_cf().head(12)).to_string() in out
        assert anchor.result_pols().head(12).round(6).to_string() in out
        labels = _rows_of(table, BLOCK_CORE, "core")
        assert len(labels) == 3, labels
        folder = _sec_inputs(tmp_path, _committed().loc[labels])
        runner = shutil.copy(runner, folder.parent / "run_sec.py")
    out = _run_sec(runner, "--block")
    keys = dict(zip(table.index, point_keys(sec_model)))
    points = [projection(sec_model, keys[label]) for label in labels]
    assert out.splitlines()[:len(points) + 2] == [
        "model points, t = 0 the valuation date for each:",
        *("  {:>2}  {:<15} {}; proj_len {}".format(
            label, table.at[label, "policy_id"], _standing(p), p.proj_len())
          for label, p in zip(labels, points)), ""]
    block = pd.concat([p.result_cf() for p in points]).groupby(level="t").sum()
    assert _rounded(block.head(12)).to_string() in out
    years = pd.Index(block.index // 12 + 1, name="proj_year")
    annual = block.drop(columns=list(YEAR_COUNTS)).groupby(years).sum()
    for i, count in enumerate(YEAR_COUNTS):
        annual.insert(i, count, block[count].groupby(years).first())
    assert _rounded(annual.head(12)).to_string() in out


# run_sec.py run as though it sat at /m/products/individual_annuity, in a products/ folder
# whose parent carries no build tool: the source compiled under that name, so that its own
# __file__ is it.
SHALLOW_RUN = """\
import sys
source = open(sys.argv[1], encoding="utf-8").read()
where = "/m/products/individual_annuity/run_sec.py"
sys.argv = [where, "--cython"]
exec(compile(source, where, "exec"), {"__name__": "__main__", "__file__": where})
"""


def test_run_sec_cython_stops_saying_why_at_stage_e(tmp_path):
    """``run_sec.py --cython`` stops with the build tool's message at stage E, and outside
    a library says it cannot build.

    The runner is Term's as it stands, ``--cython``, ``--build`` and ``_tool()`` included
    (USLIB-SEC-PLAN.md §7.1, *Record — M14*, *Carried into Phase 1*; UKLIB-SEC-PLAN.md
    §6.1, *Record — M1*), so that the C step changes nothing in it.  At stage E the model
    has no ``sample_sec.py``, and ``--cython`` runs the library's ``build_sec_cy.py``,
    which refuses, naming the missing sample; the runner then exits nonzero, having printed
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


# ---------------------------------------------------------------------------
# The docstrings, the names


def _docs(model):
    """``(where, docstring)`` for the model, each Space and each cells, blanks as ``""``."""
    yield "model", model.doc or ""
    for space in model.spaces.values():
        yield space.name, space.doc or ""
        for cells in space.cells.values():
            yield f"{space.name}.{cells.name}", cells.doc or ""


def _padded(line):
    """``line`` with a NUL after each wide character, so that a character's index is its
    column on the page.

    docutils reads a table's columns on the page, where a wide character, 保険料積立金 or
    基本年金額, takes two, and pads each such character before it slices a row by its
    rule's spans; the symbol map holds some.
    """
    return "".join(ch + "\0" if unicodedata.east_asian_width(ch) in "WF" else ch
                   for ch in line)


def _mapped_cells(doc):
    """The names in the Cells column of the symbol map in ``doc``, the Projection docstring.

    The map is an RST simple table whose header row starts ``Notes symbol``.  The runs of
    ``=`` in the border under the header give the column spans, on the page
    (:func:`_padded`).  A name is an identifier outside the parentheses of the column,
    ``av_pp`` of ``av_pp(s)``; a cell of two names maps both.
    """
    lines = doc.splitlines()
    head = next(i for i, line in enumerate(lines) if line.startswith("Notes symbol"))
    start, end = [m.span() for m in re.finditer("=+", lines[head + 1])][1]
    names = set()
    for line in lines[head + 2:]:
        if line.startswith("="):
            break
        bare = re.sub(r"\([^)]*\)", "", _padded(line)[start:end].replace("\0", ""))
        names.update(re.findall(r"[a-z_][a-z0-9_]*", bare))
    return names


_RULE = re.compile(r"^\s*=+(?:\s+=+)+\s*$")


def _table_overruns(doc):
    """The rows of the RST simple tables in ``doc`` that put text between two columns.

    A simple table's rule lines, runs of ``=`` apart, give its columns' spans, and a row
    whose text runs into the gap between two spans is what docutils rejects as a
    malformed table, dropping the whole table from the page.  Only the last column may run
    past its rule.  Each table runs from a rule line to the blank line that ends it, and
    each row is read on the page (:func:`_padded`).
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
            taken = {j for j, ch in enumerate(_padded(lines[i])) if ch != " "}
            if not _RULE.match(lines[i]) and taken & gaps:
                found.append(lines[i].strip())
            i += 1
    return found


# What only Annuity_JP_S's docstrings may say: a reference into its Spaces, which the SEC
# pages would link to the wrong model; its clock, t counting policy months from issue and
# t = 0 the first policy month; and its frame's events at policy months passed as t.
STALE = re.compile(r"~\.Annuity_JP_S\.|``t = 0`` is the first|\bpolicy month t\b"
                   r"|``t = n``|\bt = n - 1\b|0-based policy month|floor\(t / 12\)")


@pytest.mark.docutils
def test_the_docstrings_parse_as_rst(sec_model):
    """Every docstring of the model parses as reStructuredText, without a warning.

    The docs build reads each docstring through docutils, which reports a malformed table, a
    bad indentation or an unclosed inline markup and drops what it cannot read; a raw-text
    test sees none of it.  Each docstring, dedented as autodoc dedents it and its Sphinx
    roles read as plain interpreted text, which docutils alone does not know, is parsed
    here, and any warning or error is a fault.  docutils comes with the docs build, not with
    the models' requirements, so the test is skipped where it is absent, and fails there
    under ``JPLIB_REQUIRE_DOCUTILS=1``; the column check of ``TestAgainstS`` runs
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


def test_running_in_force_adds_none_of_the_names_the_product_has_no_use_for(sec_model):
    """The cells running in force adds keep ``Annuity_JP_S``'s absences
    (``test_individual_annuity_jp.py``): nothing is paid for reaching the scheduled end,
    so no maturity benefit, sum assured or benefit amount, and no claim kind for it; no
    outgo-positive cash flow, the notes' sign income-positive; and the dividends are
    accumulated into B, never paid in cash.

    ``pols_maturity`` is the count whose cover ends at the scheduled end, paid for or not,
    and ``end_mth`` the policy month cover ends at: neither names a benefit.
    """
    names = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
    assert "pols_maturity" in names and "end_mth" in names
    for absent in ("claims_maturity", "maturity_pp", "benefit_pp", "sum_assured",
                   "liability_cf", "claims_dividend"):
        assert absent not in names, absent
    assert not [n for n in NEW_CELLS if "maturity" in n or "benefit" in n]
    twin = _row(sec_model, "twin", 1, 0)
    assert not {"claims_maturity", "claims_dividend"} & set(twin.result_cf().columns)
    _refused(lambda: twin.claims(420, "MATURITY"), "invalid kind")


# ---------------------------------------------------------------------------
# C4's also


# The rows C4's also is asked of by default, as (row_kind, S point, source_mth), a row of
# each kind: the twin of the point whose every policy commutes, which pays the commutation
# kind; the life form at its terminal age, in force; and the point issued 13 months on,
# with months before issue.  Every other row runs on the full grid (J6).
ALSO_CORE = (("twin", 5, 0), ("derived", 4, 864), ("future", 8, -13))


@pytest.mark.parametrize("grid", GRIDS)
def test_c4_s_also_asks_every_code_in_every_month_and_raises_nothing(grid):
    """The spec's ``c4_also``, which C4 passes from the C step on, asks each cell of a code
    at every code it takes, in every month ``t = 0 .. proj_len()`` of every committed
    point, and the fund at each of its timings at every anniversary from ``d_0`` to the end
    of cover, and raises nothing (``jp_sec_support.SecSpec``): the rows of
    :data:`ALSO_CORE` by default, every other with ``JPLIB_SEC_FULL=1`` (:data:`GRIDS`).

    The full sweep reaches a cell of a code only at the codes some swept cell asks of it,
    and no formula reads the count at ``AFT_DECR`` in the frame's last month, nor at
    ``BEF_LAPSE`` or ``AFT_DECR`` outside cover, nor a claim kind past the frame, nor the
    fund at a timing past the switch: the compiled model's values there would go
    uncompared but for the also.  So on a model just read, where nothing else has asked,
    the also asks the count at each of :data:`TIMINGS` and the claims at each of
    :data:`KINDS`, the codes the model's cells take, read here and not from the also's own
    list, in every month, and the fund at its three timings: S's strings at stage E
    (``jp_sec_support._code_of``).
    """
    assert SPEC.c4_also is _annuity_c4_also, SPEC.c4_also
    assert _ANNUITY_CODED == {"pols_if_at": TIMINGS, "claims": KINDS}
    model = mx.read_model(model_path(SEC), name=_name("also"))
    try:
        table = model.Data.model_point_table()
        rows = _rows_of(table, ALSO_CORE, grid)
        for key, label in zip(point_keys(model), table.index):
            if label not in rows:
                continue
            p = projection(model, key)
            _annuity_c4_also(p)
            for cell, names in (("pols_if_at", TIMINGS), ("claims", KINDS)):
                asked = set(_cached_args(p.cells[cell]))
                want = {(t, _code(p, name)) for t in range(p.proj_len() + 1)
                        for name in names}
                assert want <= asked, (key, cell, sorted(want - asked)[:3])
            asked = set(_cached_args(p.cells["av_pp_at"]))
            want = {(s, _code(p, name)) for s in range(p.duration_init(), p.proj_years() + 1)
                    for name in ("BEF_PREM", "AFT_PREM", "AFT_INT")}
            assert want <= asked, (key, "av_pp_at", sorted(want - asked)[:3])
            _release(model, key)
    finally:
        model.close()


# ---------------------------------------------------------------------------
# C2 -- the Phase 1 fingerprint


def test_the_phase_1_fingerprint_is_reproduced(sec_model):
    """Every committed point computes what the model computed when its E step ended (C2).

    The C step changes how the model is represented and no number it computes
    (JPLIB-SEC-PLAN.md J2, after USLIB-SEC-PLAN.md D2), so before it changes anything the
    model as M17 commits it is frozen below (USLIB-SEC-PLAN.md §5.4): for each point, each
    column of ``result_cf()`` and ``result_pols()``, its sum, its largest absolute value and
    its values at five fixed months, the frame's first and last and the three quartiles
    between.  Every later version must reproduce it, to 1e-12 relative, floored at 1e-12 of
    the column's own magnitude (``jp_sec_support.fingerprint_mismatches``), with the same
    points, frames and columns exactly.  ``python tools/gen_sec_fingerprint.py
    Annuity_JP_SEC --check`` runs the same comparison from the command line.
    """
    assert fingerprint_mismatches(FINGERPRINT, sec_model) == []


# Annuity_JP_SEC's fingerprint, frozen from the model as M17 commits it and committed
# alone, before its C step changes anything.  Each point is keyed by its point_id; each
# column holds (its sum over the frame, its largest absolute value, (its values at the
# months)).  The block is written by tools/gen_sec_fingerprint.py, and is never edited by
# hand: a refreeze goes through the tool's --force, in a commit of its own that says why.
# BEGIN generated fingerprint: Annuity_JP_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {
    1: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (263.68553736351083, 1.0, (
                1.0, 0.613489750428586, 0.4267986276474598, 0.3097402746591153,
                0.30552641469223607)),
            "premiums": (3176375.0143499346, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511585, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (147569.610881323, 1098.28703280764, (
                0.7226914730018574, 112.69292542963498, 408.2479577341491,
                1011.5859864473244, 0.0)),
            "claims_lapse": (1282567.8752743, 4521.909269210382, (
                0.0, 3130.8989217980384, 4380.883912671274, 1399.4138669383242, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (126080.46495389806, 30333.333333333332, (
                30333.333333333332, 228.15036518559273, 177.08100691757372,
                143.37774948076483, 78.89290714080084)),
            "claim_expenses": (188.97419166077503, 1.0169324377848517, (
                0.2408971576672858, 0.27825413686329625, 0.504009824363147,
                0.93665369115493, 0.0)),
            "commissions": (131927.50028699872, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-461523.4633894048, 195035.29812225665, (
                77665.703078036, -3472.0204665501296, -4966.7168871473605,
                -2555.3142565575686, -78.89290714080084)),
        },
        "result_pols": {
            "pols_if": (263.68553736351083, 1.0, (
                1.0, 0.613489750428586, 0.4267986276474598, 0.3097402746591153,
                0.30552641469223607)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (511.8369245115983, 1.0, (
                1.0, 0.9919432496237511, 0.9721214337447582, 0.9221760067538907,
                0.7799542956268215)),
            "pols_death": (0.03779483833215501, 0.00020338648755697034, (
                4.817943153345716e-05, 5.565082737265925e-05, 0.00010080196487262941,
                0.000187330738230986, 0.0)),
            "pols_lapse": (0.6566787469756088, 0.00514276504438834, (
                0.00514276504438834, 0.0015550852638742125, 0.0010816997315237712,
                0.0002591507160996897, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (2.986492080226202, 0.02229973593971959, (
                0.0005780000000000001, 0.001088, 0.0028305, 0.0072335,
                0.02229973593971959)),
            "mort_rate_mth": (0.25027159448785063, 0.0018775796701168135, (
                4.817943153345716e-05, 9.07119105637566e-05, 0.00023618155809979058,
                0.0006047994192461825, 0.0018775796701168135)),
            "lapse_rate": (12.899999999999999, 0.06, (
                0.06, 0.03, 0.03, 0.01, 0.0)),
            "lapse_rate_mth": (1.0927203447758962, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688,
                0.0008371773591205889, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 1997526.3830906993, 4250316.735833576, 6168905.902760353, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 1997526.3830906993, 4035000.0, 5400000.0, 0.0)),
        },
    },
    2: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (275.64147544307036, 1.0, (
                1.0, 0.6132601464966658, 0.426515917588208, 0.3695231499233623,
                0.3695231499233623)),
            "premiums": (3794959.0176495146, 240000.0, (
                240000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2581303.9637896474, 172086.93091930985, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (107917.41716153239, 721.7911171178201, (
                0.8360255146855344, 157.24534955907967, 496.5410538154588, 0.0, 0.0)),
            "claims_lapse": (1348294.8915467735, 5968.868646382022, (
                0.0, 4172.918778059501, 5837.429606860668, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (124841.54097231635, 30333.333333333332, (
                30333.333333333332, 228.06497790588833, 176.96370901941978,
                85.52552243224366, 95.41811820966875)),
            "claim_expenses": (130.88875702076712, 0.6014925975981834, (
                0.2090063786713836, 0.29119509177607344, 0.4597602350143137, 0.0, 0.0)),
            "commissions": (167099.18035299028, 96000.0, (
                96000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-534628.8649307676, 220522.45548330137, (
                113665.6216347733, -4558.520300616246, -6511.394129930561,
                -85.52552243224366, -95.41811820966875)),
        },
        "result_pols": {
            "pols_if": (275.64147544307036, 1.0, (
                1.0, 0.6132601464966658, 0.426515917588208, 0.3695231499233623,
                0.3695231499233623)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (510.40562051983215, 1.0, (
                1.0, 0.9915720061429979, 0.9714775035858234, 0.9184812354786981,
                0.7635065745219423)),
            "pols_death": (0.026177751404153425, 0.00012029851951963668, (
                4.180127573427672e-05, 5.823901835521469e-05, 9.195204700286273e-05, 0.0,
                0.0)),
            "pols_lapse": (0.6042990986724841, 0.005142797847325458, (
                0.005142797847325458, 0.0015544966455549043, 0.0010810054827519757, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3695231499233623, 0.3695231499233623, (
                0.0, 0.0, 0.0, 0.0, 0.3695231499233623)),
            "mort_rate": (3.240430339397564, 0.024251109499742293, (
                0.0005015, 0.001139, 0.002584, 0.00974187197258352, 0.024251109499742293)),
            "mort_rate_mth": (0.27172492629606193, 0.0020437428739908947, (
                4.180127573427672e-05, 9.496625320903895e-05, 0.00021558878159300132,
                0.0008154701947959975, 0.0020437428739908947)),
            "lapse_rate": (11.1, 0.06, (
                0.06, 0.03, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.9406174279456949, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1355644897.1587334, 6747105.257235296, (
                0.0, 2663347.326800043, 5666981.341158896, 0.0, 0.0)),
            "db_at_m": (2337000000.0, 6000000.0, (
                0.0, 2680000.0, 5380000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (1239452298.1407857, 6000000.0, (
                0.0, 2663347.326800043, 5380000.0, 0.0, 0.0)),
        },
    },
    3: {"rows": 300, "months": (0, 74, 149, 224, 299),
        "result_cf": {
            "pols_if": (194.44929215372298, 1.0, (
                1.0, 0.7404170011365114, 0.5761694433475496, 0.5423494189718729,
                0.5423494189718729)),
            "premiums": (3957156.523993224, 360000.0, (
                360000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3023598.010768192, 302359.8010768192, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (91179.91574204674, 1243.9706239807977, (
                3.763846112697644, 363.8890386213501, 925.5948733993253, 0.0, 0.0)),
            "claims_lapse": (780109.5132681727, 7583.6280458046895, (
                0.0, 5143.292081788992, 6570.432541118893, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (89092.01643463118, 30333.333333333332, (
                30333.333333333332, 261.9891888513235, 216.4140501204076, 108.1216480738892,
                114.7733081466232)),
            "claim_expenses": (151.58466210454452, 1.1572177556053216, (
                0.6273076854496074, 0.8086423080474446, 1.0284387482214725, 0.0, 0.0)),
            "commissions": (215943.13047986449, 144000.0, (
                144000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-242917.64736178843, 330575.53463302844, (
                185662.27551286854, -5769.978951569713, -7713.469903386847,
                -108.1216480738892, -114.7733081466232)),
        },
        "result_pols": {
            "pols_if": (194.44929215372298, 1.0, (
                1.0, 0.7404170011365114, 0.5761694433475496, 0.5423494189718729,
                0.5423494189718729)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (286.5580930379314, 1.0, (
                1.0, 0.9880129732225917, 0.9677542098440629, 0.9285396608586052,
                0.8617216895547648)),
            "pols_death": (0.030316932420908903, 0.0002314435511210643, (
                0.00012546153708992147, 0.00016172846160948892, 0.0002056877496442945, 0.0,
                0.0)),
            "pols_lapse": (0.4273336486072177, 0.005142367581527792, (
                0.005142367581527792, 0.002513946286783191, 0.0014600961202486428, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5423494189718729, 0.5423494189718729, (
                0.0, 0.0, 0.0, 0.0, 0.5423494189718729)),
            "mort_rate": (1.7928083059645696, 0.014693626074320492, (
                0.0015045, 0.0026179999999999997, 0.0042755, 0.008982778425324882,
                0.014693626074320492)),
            "mort_rate_mth": (0.15000165228413298, 0.001232793373009966, (
                0.00012546153708992147, 0.00021842888718281994, 0.0003569917704230319,
                0.0007516645940824906, 0.001232793373009966)),
            "lapse_rate": (6.659999999999999, 0.06, (
                0.06, 0.04, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.5658064976814638, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (512977055.5715116, 5471269.209961324, (
                0.0, 2150848.554082229, 4469468.815638488, 0.0, 0.0)),
            "db_at_m": (1131300000.0, 5400000.0, (
                0.0, 2220000.0, 4470000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (456891756.1131403, 5370000.0, (
                0.0, 2012848.5540822288, 4469468.815638488, 0.0, 0.0)),
        },
    },
    4: {"rows": 865, "months": (0, 216, 432, 648, 864),
        "result_cf": {
            "pols_if": (282.741252995427, 1.0, (
                1.0, 0.5363141340019086, 0.3067077046831295, 0.022135936555176587,
                4.328143592322974e-08)),
            "premiums": (4818968.259563032, 600000.0, (
                600000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3496190.597548982, 177559.20036653336, (
                0.0, 0.0, 104986.04731303523, 7577.131082836946, 0.01481523551652154)),
            "claims_death": (3486138.50259265, 670306.5796255758, (
                10.104974592994864, 2989.7630208404753, 9648.219472260022,
                3315.9343996374614, 0.25968861553937844)),
            "claims_lapse": (1093662.7352695137, 12481.016077518589, (
                0.0, 2691.437340266397, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (116307.93877643418, 30333.333333333332, (
                30333.333333333332, 213.8369325204876, 73.13796825794118, 6.313945592812565,
                1.4766899617524923e-05)),
            "claim_expenses": (2968.718176569365, 558.5888163546465, (
                1.0104974592994864, 2.4914691840337295, 8.040182893550018,
                2.763278666364551, 0.0002164071796161487)),
            "commissions": (324379.36519126064, 240000.0, (
                240000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3700679.5979923788, 670980.5416239391, (
                329655.55119461427, -5897.528762811394, -114715.44493644674,
                -10902.142706733584, -0.27473502513513365)),
        },
        "result_pols": {
            "pols_if": (282.741252995427, 1.0, (
                1.0, 0.5363141340019086, 0.3067077046831295, 0.022135936555176587,
                4.328143592322974e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (425.1006836733224, 1.0, (
                1.0, 0.906951835278914, 0.5239073276084562, 0.037811829268242066,
                7.393182852391251e-08)),
            "pols_death": (0.593743635313873, 0.1117177632709293, (
                0.00020209949185989728, 0.0004982938368067459, 0.0016080365787100037,
                0.0005526557332729103, 4.328143592322974e-08)),
            "pols_lapse": (0.40625636468612697, 0.0051419734315430055, (
                0.0051419734315430055, 0.0004485728900443995, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (143.7137862750657, 1.0, (
                0.0024225, 0.0110925, 0.06113188076096938, 0.2616968517625908, 1.0)),
            "mort_rate_mth": (16.925661744965776, 1.0, (
                0.00020209949185989728, 0.000929108157356473, 0.005242895936935499,
                0.02496644909942458, 1.0)),
            "lapse_rate": (6.3, 0.06, (
                0.06, 0.01, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.5345393190023264, 0.005143012831822946, (
                0.005143012831822946, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "av_at_m": (1137567103.610022, 6575921.88746421, (
                0.0, 6431837.800329161, 0.0, 0.0, 0.0)),
            "db_at_m": (4827000000.0, 6000000.0, (
                0.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (1033514570.5573378, 6000000.0, (
                0.0, 6000000.0, 0.0, 0.0, 0.0)),
        },
    },
    5: {"rows": 240, "months": (0, 59, 119, 179, 239),
        "result_cf": {
            "pols_if": (95.1999578278709, 1.0, (
                1.0, 0.7786581841083964, 0.6477965550496699, 0.0, 0.0)),
            "premiums": (4021160.59797611, 500000.0, (
                500000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (60291.043839100035, 1050.3570813904246, (
                7.9771444398089395, 472.2043467248384, 1050.3570813904246, 0.0, 0.0)),
            "claims_lapse": (533005.4444457034, 9683.382506228027, (
                0.0, 5703.922678175262, 0.0, 0.0, 0.0)),
            "claims_commutation": (3232269.3391262335, 3232269.3391262335, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (62971.85824105299, 30333.333333333332, (
                30333.333333333332, 270.0916096008385, 236.16185065116258, 0.0, 0.0)),
            "claim_expenses": (117.02315883767373, 1.0541111599933781, (
                0.9572573327770728, 0.9444086934496767, 1.0503570813904246, 0.0, 0.0)),
            "commissions": (270423.2119595222, 200000.0, (
                200000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-137917.32279433915, 3232388.56218589, (
                269657.73226489406, -6447.1630431943895, -1287.5692891229776, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (95.1999578278709, 1.0, (
                1.0, 0.7786581841083964, 0.6477965550496699, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (229.30200511192018, 1.0, (
                1.0, 0.9873523378420108, 0.9704125521072804, 0.9278273088584026,
                0.8667194227640403)),
            "pols_death": (0.023404631767534746, 0.00021082223199867564, (
                0.00019145146655541456, 0.00018888173868993535, 0.0002100714162780849, 0.0,
                0.0)),
            "pols_lapse": (0.32900888459907307, 0.005142028194473781, (
                0.005142028194473781, 0.002643723164571762, 0.0, 0.0, 0.0)),
            "pols_commute": (0.6475864836333919, 0.6475864836333919, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.7238083103777948, 0.01596600036776866, (
                0.002295, 0.002907, 0.0038845, 0.01056936249033236, 0.01596600036776866)),
            "mort_rate_mth": (0.1443201086567112, 0.0013403367831255064, (
                0.00019145146655541456, 0.00024257336857791412, 0.00032428609667733976,
                0.0008850759990881585, 0.0013403367831255064)),
            "lapse_rate": (4.739999999999999, 0.06, (
                0.06, 0.04, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.4033715258302921, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.0, 0.0, 0.0)),
            "av_at_m": (321016282.7101094, 4937162.087592528, (
                0.0, 2366615.368556917, 4894153.882013632, 0.0, 0.0)),
            "db_at_m": (897500000.0, 5000000.0, (
                0.0, 2458333.333333333, 4958333.333333333, 5000000.0, 5000000.0)),
            "cv_at_m": (261803180.96067178, 4889987.215346965, (
                0.0, 2112448.7018902507, 4889987.215346965, 0.0, 0.0)),
        },
    },
    6: {"rows": 420, "months": (0, 104, 209, 314, 419),
        "result_cf": {
            "pols_if": (235.46017188152643, 1.0, (
                1.0, 0.6684416358369105, 0.49184354760156745, 0.41718624780507324,
                0.41718624780507324)),
            "premiums": (4063299.752450166, 300000.0, (
                300000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2863566.4049340226, 286356.64049340226, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (134685.9169178512, 1166.4136859367525, (
                1.4633811837477806, 205.51340268192956, 645.271563198149, 0.0, 0.0)),
            "claims_lapse": (889407.785845375, 4793.6421197521195, (
                0.0, 4170.54348160169, 4580.528045844798, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (109724.92981958702, 30333.333333333332, (
                30333.333333333332, 241.27550256233394, 194.16416432224057,
                90.06052033117973, 97.52263835297201)),
            "claim_expenses": (224.20086335460044, 1.388587721353277, (
                0.418108909642223, 0.5592201433521893, 0.8779204941471416, 0.0, 0.0)),
            "commissions": (195265.99504900334, 120000.0, (
                120000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-129575.48097902816, 286454.16313175525, (
                149664.78517657332, -4617.891606989305, -5420.841693859335,
                -90.06052033117973, -97.52263835297201)),
        },
        "result_pols": {
            "pols_if": (235.46017188152643, 1.0, (
                1.0, 0.6684416358369105, 0.49184354760156745, 0.41718624780507324,
                0.41718624780507324)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (394.9278549451438, 1.0, (
                1.0, 0.9878060361611631, 0.9620179026693275, 0.9075459680209524,
                0.7853580815369336)),
            "pols_death": (0.04484017267092009, 0.00027771754427065537, (
                8.36217819284446e-05, 0.00011184402867043786, 0.00017558409882942832, 0.0,
                0.0)),
            "pols_lapse": (0.5379735795240062, 0.005142582763925469, (
                0.005142582763925469, 0.00226968352740228, 0.0012464021893455232, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.41718624780507324, 0.41718624780507324, (
                0.0, 0.0, 0.0, 0.0, 0.41718624780507324)),
            "mort_rate": (2.9036680802262023, 0.02229973593971959, (
                0.001003, 0.002006, 0.0042755, 0.01147135312431306, 0.02229973593971959)),
            "mort_rate_mth": (0.24336735238221863, 0.0018775796701168135, (
                8.36217819284446e-05, 0.00016732055975299254, 0.0003569917704230319,
                0.000961009321485462, 0.0018775796701168135)),
            "lapse_rate": (9.3, 0.06, (
                0.06, 0.04, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.7885145111154936, 0.005143012831822946, (
                0.005143012831822946, 0.003396053198917559, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1160069101.3442042, 6735670.2177589685, (
                0.0, 2558379.3382513216, 5411194.043355871, 0.0, 0.0)),
            "db_at_m": (1257900000.0, 4200000.0, (
                0.0, 1820000.0, 3657500.0, 4200000.0, 4200000.0)),
            "cv_at_m": (750477691.1484636, 4200000.0, (
                0.0, 1820000.0, 3657500.0, 0.0, 0.0)),
        },
    },
    7: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (87.66333140671293, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (349102.20239999995, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1404.368054568387, 23.213662264006654, (
                0.7226914730018574, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (5199.41869425559, 755.1654023108698, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (60263.64425311233, 30333.333333333332, (
                30333.333333333332, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (23.52427588343816, 0.31162178615602315, (
                0.2408971576672858, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (75382.044048, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (206829.20307418023, 165299.39707277922, (
                77665.703078036, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (87.66333140671293, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (511.8369245115983, 1.0, (
                1.0, 0.9919432496237511, 0.9721214337447582, 0.9221760067538907,
                0.7799542956268215)),
            "pols_death": (0.004704855176687632, 6.232435723120463e-05, (
                4.817943153345716e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.995295144823312, 0.8883557270065439, (
                0.00514276504438834, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.986492080226202, 0.02229973593971959, (
                0.0005780000000000001, 0.001088, 0.0028305, 0.0072335,
                0.02229973593971959)),
            "mort_rate_mth": (0.25027159448785063, 0.0018775796701168135, (
                4.817943153345716e-05, 9.07119105637566e-05, 0.00023618155809979058,
                0.0006047994192461825, 0.0018775796701168135)),
            "lapse_rate": (253.79999999999998, 1.0, (
                0.06, 1.0, 1.0, 0.01, 0.0)),
            "lapse_rate_mth": (252.1530844925504, 1.0, (
                0.005143012831822946, 1.0, 1.0, 0.0008371773591205889, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 1997526.3830906993, 4250316.735833576, 6168905.902760353, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 1997526.3830906993, 4035000.0, 5400000.0, 0.0)),
        },
    },
    8: {"rows": 540, "months": (0, 134, 269, 404, 539),
        "result_cf": {
            "pols_if": (250.2712553990304, 1.0, (
                1.0, 0.5853711355422383, 0.3957324170537582, 0.2857659713308772,
                0.28326156763959615)),
            "premiums": (3040262.127128008, 180000.0, (
                180000.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (53711.02768466817, 266.6117824553082, (
                0.39318167872004484, 78.95524015886991, 135.2977500461484,
                257.79407783492337, 0.0)),
            "claims_lapse": (1050446.5850062263, 4339.435454759567, (
                0.0, 3290.9708751686026, 2389.4269738257963, 776.4361977788969, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (121091.93935651294, 30333.333333333332, (
                30333.333333333332, 217.69334899200263, 164.19147190812623,
                132.2801237026674, 73.14368734650759)),
            "claim_expenses": (110.56357428370882, 0.4610800058253733, (
                0.13106055957334828, 0.19495121026881462, 0.31281802549434945,
                0.43694400901851294, 0.0)),
            "commissions": (129205.24254256015, 72000.0, (
                72000.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (775783.5362469745, 775783.5362469745, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-219733.89902992756, 702225.7052729693, (
                77666.14242442837, -3587.8144155297437, -2689.229013805565,
                -1166.9473433255064, -73.14368734650759)),
        },
        "result_pols": {
            "pols_if": (250.2712553990304, 1.0, (
                1.0, 0.5853711355422383, 0.3957324170537582, 0.2857659713308772,
                0.28326156763959615)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (521.066927080014, 1.0, (
                1.0, 0.994254805529484, 0.9804381216201082, 0.950951956323645,
                0.8452787215375336)),
            "pols_death": (0.022112714856741766, 9.221600116507466e-05, (
                2.6212111914669656e-05, 3.899024205376292e-05, 6.256360509886989e-05,
                8.738880180370259e-05, 0.0)),
            "pols_lapse": (0.6946257175036613, 0.0056735978330478476, (
                0.0056735978330478476, 0.0016345355360767257, 0.0011049050376080551,
                0.00026320165913341453, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (2.0241983103777947, 0.01596600036776866, (
                0.0003145, 0.0007989999999999999, 0.0018955, 0.0036634999999999997,
                0.01596600036776866)),
            "mort_rate_mth": (0.1693676275598861, 0.0013403367831255064, (
                2.6212111914669656e-05, 6.660772915911828e-05, 0.0001580957293432217,
                0.00030580548620506853, 0.0013403367831255064)),
            "lapse_rate": (14.190000000000001, 0.066, (
                0.066, 0.033, 0.033, 0.011000000000000001, 0.0)),
            "lapse_rate_mth": (1.203995369672222, 0.0056737465539274945, (
                0.0056737465539274945, 0.0027924923467828044, 0.0027924923467828044,
                0.0009213209362890495, 0.0)),
            "av_at_m": (1414198919.0040202, 6240245.440809665, (
                0.0, 1997594.9498233749, 4249549.361886773, 6153178.609950294, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 2010000.0, 4035000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280145579.8159065, 5400000.0, (
                0.0, 1997594.9498233749, 4035000.0, 5400000.0, 0.0)),
        },
    },
    9: {"rows": 1105, "months": (0, 276, 552, 828, 1104),
        "result_cf": {
            "pols_if": (310.4091808212033, 1.0, (
                1.0, 0.41858960074801205, 0.25428454012431534, 0.03959687181796643,
                2.3933313710274128e-08)),
            "premiums": (3176375.0143499346, 180000.0, (
                180000.0, 75346.12813464217, 0.0, 0.0, 0.0)),
            "claims_annuity": (1988994.0655641346, 85944.580452926, (
                0.0, 0.0, 71530.24113696991, 11138.600042393957, 0.006732441146700113)),
            "claims_death": (1797412.250219398, 242578.4035905884, (
                0.7226914730018574, 445.36481502964625, 3055.247226536273,
                3454.9679523828427, 0.12923989403548028)),
            "claims_lapse": (1282567.8752743, 4521.909269210382, (
                0.0, 4407.928400120928, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (139473.56234515327, 30333.333333333332, (
                30333.333333333332, 175.4117886418784, 66.98104217558969,
                13.112467304842012, 9.96363870537631e-06)),
            "claim_expenses": (1716.6062651219554, 224.60963295424853, (
                0.2408971576672858, 0.5359384055711748, 2.8289326171632156,
                3.1990444003544836, 0.00011966656855137065)),
            "commissions": (131927.5002869987, 72000.0, (
                72000.0, 1506.9225626928435, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2165716.8456051718, 242881.90613068343, (
                77665.703078036, 68809.96462975131, -74655.29833829893, -14609.879506481997,
                -0.1361019653894371)),
        },
        "result_pols": {
            "pols_if": (310.4091808212033, 1.0, (
                1.0, 0.41858960074801205, 0.25428454012431534, 0.03959687181796643,
                2.3933313710274128e-08)),
            "pols_new_biz": (1.0, 1.0, (
                1.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (651.4119692604127, 1.0, (
                1.0, 0.9705153919713088, 0.7596106262329528, 0.1182856204463186,
                7.149470984906577e-08)),
            "pols_death": (0.3433212530243911, 0.0449219265908497, (
                4.817943153345716e-05, 0.00010718768111423496, 0.0005657865234326431,
                0.0006398088800708968, 2.3933313710274128e-08)),
            "pols_lapse": (0.6566787469756087, 0.00514276504438834, (
                0.00514276504438834, 0.0010608732611602715, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (144.1142596358558, 1.0, (
                0.0005780000000000001, 0.0030685, 0.02637582755599924, 0.1775605168717885,
                1.0)),
            "mort_rate_mth": (16.95916939193024, 1.0, (
                4.817943153345716e-05, 0.00025606866707317266, 0.002225013456012781,
                0.016158066299080454, 1.0)),
            "lapse_rate": (12.900000000000002, 0.06, (
                0.06, 0.03, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (1.0927203447758962, 0.005143012831822946, (
                0.005143012831822946, 0.002535048613836688, 0.0, 0.0, 0.0)),
            "av_at_m": (1415347331.7686076, 6261482.0756743075, (
                0.0, 4374205.740590549, 0.0, 0.0, 0.0)),
            "db_at_m": (4992300000.0, 5400000.0, (
                0.0, 4140000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280140166.769016, 5400000.0, (
                0.0, 4140000.0, 0.0, 0.0, 0.0)),
        },
    },
    10: {"rows": 415, "months": (0, 103, 207, 310, 414),
        "result_cf": {
            "pols_if": (165.19983584149765, 0.6281473494989582, (
                0.6281473494989582, 0.47761888796795016, 0.3570865480889468,
                0.30552641469223585, 0.30552641469223585)),
            "premiums": (1601766.1135291338, 111010.31177070338, (
                0.0, 85971.39983423102, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.052151157, 194956.4052151157, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (142133.54034848447, 1098.2870328076394, (
                99.27565328280417, 301.2897008669431, 636.7474101876286, 0.0, 0.0)),
            "claims_lapse": (1028764.3171375925, 4521.90926921038, (
                2980.767333654231, 4158.2899040677075, 4520.018449329739, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (55712.75995945769, 209.38244983298605, (
                209.38244983298605, 172.39760519024054, 140.96639376180153,
                65.30280825403779, 71.42071965237186)),
            "claim_expenses": (160.73780203835415, 1.0169324377848512, (
                0.26263400339366183, 0.4385585165457688, 0.6373847949826111, 0.0, 0.0)),
            "commissions": (32035.322270582674, 2220.2062354140676, (
                0.0, 1719.4279966846204, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1606604.6161401786, 195027.11879892994, (
                -3289.688070773415, 79619.55606890496, -5298.369638074152,
                -65.30280825403779, -71.42071965237186)),
        },
        "result_pols": {
            "pols_if": (165.19983584149765, 0.6281473494989582, (
                0.6281473494989582, 0.47761888796795016, 0.3570865480889468,
                0.30552641469223585, 0.30552641469223585)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (387.24572237289465, 0.9927041723382136, (
                0.9927041723382136, 0.980352866368935, 0.9543757366428851,
                0.9004352890965486, 0.7799542956268216)),
            "pols_death": (0.03214756040767083, 0.00020338648755697025, (
                5.2526800678732366e-05, 8.771170330915376e-05, 0.00012747695899652223, 0.0,
                0.0)),
            "pols_lapse": (0.2904733743990509, 0.0015922509096392738, (
                0.0015922509096392738, 0.0012105647464534812, 0.0009049085984644122, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223585, 0.30552641469223585, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223585)),
            "mort_rate": (2.8986530802262025, 0.02229973593971959, (
                0.001003, 0.0022015, 0.0042755, 0.01147135312431306, 0.02229973593971959)),
            "mort_rate_mth": (0.2429492434725764, 0.0018775796701168135, (
                8.36217819284446e-05, 0.0001836437073967634, 0.0003569917704230319,
                0.000961009321485462, 0.0018775796701168135)),
            "lapse_rate": (7.530000000000002, 0.03, (
                0.03, 0.03, 0.03, 0.0, 0.0)),
            "lapse_rate_mth": (0.6359209374894099, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.002535048613836688, 0.0,
                0.0)),
            "av_at_m": (1302248111.3202329, 6261482.0756743075, (
                1856400.5675666174, 3538056.6707553975, 5397245.69545176, 0.0, 0.0)),
            "db_at_m": (1825050000.0, 5400000.0, (
                1875000.0, 3420000.0, 4980000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1176804815.3315687, 5400000.0, (
                1856400.5675666174, 3420000.0, 4980000.0, 0.0, 0.0)),
        },
    },
    11: {"rows": 180, "months": (0, 44, 89, 134, 179),
        "result_cf": {
            "pols_if": (55.645301135538205, 0.3288868047928411, (
                0.3288868047928411, 0.30974027465911574, 0.3055264146922364,
                0.3055264146922364, 0.3055264146922364)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511605, 194956.40521511604, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (57015.12978817728, 1098.2870328076413, (
                823.5660348728121, 1011.5859864473259, 0.0, 0.0, 0.0)),
            "claims_lapse": (69130.97675508929, 1486.1280972666923, (
                1486.1280972666923, 1399.4138669383262, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (13172.238735925253, 109.62893493094703, (
                109.62893493094703, 106.37523824052055, 54.594278365675535,
                56.81102499037821, 58.53245585861167)),
            "claim_expenses": (52.79178684090488, 1.016932437784853, (
                0.7625611434007519, 0.9366536911549314, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2088935.189217193, 195014.93767097464, (
                -2420.0856282138525, -2518.3117453173277, -54.594278365675535,
                -56.81102499037821, -58.53245585861167)),
        },
        "result_pols": {
            "pols_if": (55.645301135538205, 0.3288868047928411, (
                0.3288868047928411, 0.30974027465911574, 0.3055264146922364,
                0.3055264146922364, 0.3055264146922364)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (158.1969305634985, 0.9437529072858499, (
                0.9437529072858499, 0.9221760067538907, 0.8880278502589224,
                0.8407204362295263, 0.7799542956268215)),
            "pols_death": (0.010558357368180976, 0.0002033864875569706, (
                0.00015251222868015038, 0.00018733073823098628, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.012802032732423944, 0.0002752089069012393, (
                0.0002752089069012393, 0.00025915071609969005, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3055264146922364, 0.3055264146922364, (
                0.0, 0.0, 0.0, 0.0, 0.3055264146922364)),
            "mort_rate": (2.292790080226202, 0.02229973593971959, (
                0.0055505, 0.0072335, 0.01245448028640827, 0.0173523284557931,
                0.02229973593971959)),
            "mort_rate_mth": (0.1923875705662872, 0.0018775796701168135, (
                0.0004637225527373001, 0.0006047994192461825, 0.0010438454269980912,
                0.0014576569767754677, 0.0018775796701168135)),
            "lapse_rate": (0.48000000000000004, 0.01, (
                0.01, 0.01, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.040184513237788266, 0.0008371773591205889, (
                0.0008371773591205889, 0.0008371773591205889, 0.0, 0.0, 0.0)),
            "av_at_m": (406063788.41759235, 6261482.0756743075, (
                5929599.045863905, 6168905.902760353, 0.0, 0.0, 0.0)),
            "db_at_m": (972000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (324000000.0, 5400000.0, (
                5400000.0, 5400000.0, 0.0, 0.0, 0.0)),
        },
    },
    12: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (36.663169763068325, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1949564.0521511585, 194956.40521511584, (
                194956.40521511584, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (6392.964574873359, 55.69162336082555, (
                50.921069115372674, 51.944582604591666, 52.98866871494396,
                54.59427836567547, 55.69162336082555)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1955957.016726032, 195012.09683847666, (
                -195007.3262842312, -51.944582604591666, -52.98866871494396,
                -54.59427836567547, -55.69162336082555)),
        },
        "result_pols": {
            "pols_if": (36.663169763068325, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (102.42772942686359, 0.9126827414738538, (
                0.9126827414738538, 0.8880278502589224, 0.8579149864271765,
                0.8219976001891377, 0.7799542956268215)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (1.8924400802262018, 0.02229973593971959, (
                0.01056936249033236, 0.01245448028640827, 0.014693626074320492,
                0.018862647670105252, 0.02229973593971959)),
            "mort_rate_mth": (0.15892100203181814, 0.0018775796701168135, (
                0.0008850759990881585, 0.0010438454269980912, 0.001232793373009966,
                0.0015856429251763782, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (40699633.491882995, 6261482.0756743075, (
                6261482.0756743075, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (648000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    13: {"rows": 109, "months": (0, 27, 54, 81, 108),
        "result_cf": {
            "pols_if": (33.30237920145374, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1754607.6469360427, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5780.3567179042775, 55.69162336082555, (
                50.921069115372674, 51.944582604591666, 52.98866871494396,
                54.05374095611434, 55.69162336082555)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1760388.0036539473, 195011.54543626518, (
                -50.921069115372674, -51.944582604591666, -52.98866871494396,
                -54.05374095611434, -55.69162336082555)),
        },
        "result_pols": {
            "pols_if": (33.30237920145374, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (92.43253015843514, 0.903836230495264, (
                0.903836230495264, 0.8795607718009492, 0.8511303402133851,
                0.8180936130299599, 0.7799542956268214)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (1.7761770928325462, 0.02229973593971959, (
                0.01056936249033236, 0.013525958090468781, 0.01596600036776866,
                0.018862647670105252, 0.02229973593971959)),
            "mort_rate_mth": (0.1491851660418484, 0.0018775796701168135, (
                0.0008850759990881585, 0.0011342118937421874, 0.0013403367831255064,
                0.0015856429251763782, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (521790.1729728592, 521790.1729728592, (
                521790.1729728592, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (588600000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    14: {"rows": 13, "months": (0, 3, 6, 9, 12),
        "result_cf": {
            "pols_if": (3.971843390999069, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (194956.40521511584, 194956.40521511584, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (662.4831091909986, 51.4302798065264, (
                50.921069115372674, 50.921069115372674, 50.921069115372674,
                50.921069115372674, 51.4302798065264)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-195618.8883243068, 195007.3262842312, (
                -50.921069115372674, -50.921069115372674, -50.921069115372674,
                -50.921069115372674, -51.4302798065264)),
        },
        "result_pols": {
            "pols_if": (3.971843390999069, 0.30552641469223607, (
                0.30552641469223607, 0.30552641469223607, 0.30552641469223607,
                0.30552641469223607, 0.30552641469223607)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (10.254517313828527, 0.797622052567665, (
                0.797622052567665, 0.7932587202006707, 0.7887988850492749,
                0.7843641238479927, 0.7799542956268215)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.30552641469223607, 0.30552641469223607, (
                0.0, 0.0, 0.0, 0.0, 0.30552641469223607)),
            "mort_rate": (0.2881046787962556, 0.02229973593971959, (
                0.02050784751962056, 0.02229973593971959, 0.02229973593971959,
                0.02229973593971959, 0.02229973593971959)),
            "mort_rate_mth": (0.024256220507868576, 0.0018775796701168135, (
                0.0017252644664668138, 0.0018775796701168135, 0.0018775796701168135,
                0.0018775796701168135, 0.0018775796701168135)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (70200000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    15: {"rows": 340, "months": (0, 84, 169, 254, 339),
        "result_cf": {
            "pols_if": (134.3822765818828, 0.5145429348637409, (
                0.5145429348637409, 0.4092144007256602, 0.3695231499233626,
                0.3695231499233626, 0.3695231499233626)),
            "premiums": (874351.9076477289, 122170.06445580689, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2581303.9637896493, 172086.93091930996, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (83738.53025056692, 721.7911171178206, (
                307.93582273752094, 532.6779650107102, 0.0, 0.0, 0.0)),
            "claims_lapse": (659630.0798293693, 5968.868646382028, (
                5242.872609938284, 5911.706511596274, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (37563.07013732002, 171.51431162124697, (
                171.51431162124697, 146.2444085364216, 70.79288867187421, 75.89955862289221,
                81.37460000892119)),
            "claim_expenses": (76.73138223215719, 0.6014925975981839, (
                0.38300475464865785, 0.4672613728164124, 0.0, 0.0, 0.0)),
            "commissions": (17487.03815295458, 2443.401289116138, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2505447.505894363, 172167.49983020988, (
                -5722.7057490517, -6591.096146516222, -70.79288867187421,
                -75.89955862289221, -81.37460000892119)),
        },
        "result_pols": {
            "pols_if": (134.3822765818828, 0.5145429348637409, (
                0.5145429348637409, 0.4092144007256602, 0.3695231499233626,
                0.3695231499233626, 0.3695231499233626)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (311.68330818408344, 0.983686238566526, (
                0.983686238566526, 0.9682416162749473, 0.9424770372465647,
                0.8742914164580294, 0.7635065745219423)),
            "pols_death": (0.01534627644643144, 0.00012029851951963676, (
                7.660095092973157e-05, 9.345227456328248e-05, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.12967350849394726, 0.0013041971666513145, (
                0.0013041971666513145, 0.0010371414932625043, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.3695231499233626, 0.3695231499233626, (
                0.0, 0.0, 0.0, 0.0, 0.3695231499233626)),
            "mort_rate": (3.043162339397564, 0.024251109499742293, (
                0.001785, 0.0027370000000000003, 0.007647791046749701, 0.013525958090468781,
                0.024251109499742293)),
            "mort_rate_mth": (0.2552774052417668, 0.0020437428739908947, (
                0.00014887183505885027, 0.00022836995569452956, 0.0006395608407498976,
                0.0011342118937421874, 0.0020437428739908947)),
            "lapse_rate": (3.4800000000000004, 0.03, (
                0.03, 0.03, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.29368937462145706, 0.002535048613836688, (
                0.002535048613836688, 0.002535048613836688, 0.0, 0.0, 0.0)),
            "av_at_m": (960153512.7907032, 6747105.257235296, (
                4088612.6107871663, 6022858.922424635, 1686776.314308824, 0.0, 0.0)),
            "db_at_m": (1939000000.0, 6000000.0, (
                4000000.0, 5680000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (859000000.0, 6000000.0, (
                4000000.0, 5680000.0, 0.0, 0.0, 0.0)),
        },
    },
    16: {"rows": 132, "months": (0, 32, 65, 98, 131),
        "result_cf": {
            "pols_if": (71.60811978322593, 0.5451202652802928, (
                0.5451202652802928, 0.5423494189718728, 0.5423494189718728,
                0.5423494189718728, 0.5423494189718728)),
            "premiums": (196243.2955009054, 196243.2955009054, (
                196243.2955009054, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3023598.010768191, 302359.80107681913, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (14504.959762598104, 1243.9706239807977, (
                1173.418804183796, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (13637.229785730971, 181.70675509343093, (
                181.70675509343093, 92.20844038220123, 95.00244833422234, 97.88111752119761,
                99.84852798337366)),
            "claim_expenses": (13.854231542099779, 1.1572177556053216, (
                1.1572177556053216, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (3924.865910018108, 3924.865910018108, (
                3924.865910018108, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2859435.624957175, 302459.6496048025, (
                190962.14681385446, -92.20844038220123, -95.00244833422234,
                -97.88111752119761, -99.84852798337366)),
        },
        "result_pols": {
            "pols_if": (71.60811978322593, 0.5451202652802928, (
                0.5451202652802928, 0.5423494189718728, 0.5423494189718728,
                0.5423494189718728, 0.5423494189718728)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (121.21464894084639, 0.9608418898524347, (
                0.9608418898524347, 0.9443612082674813, 0.9219825448648264,
                0.8947672411239503, 0.8617216895547648)),
            "pols_death": (0.002770846308419956, 0.0002314435511210643, (
                0.0002314435511210643, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.5423494189718728, 0.5423494189718728, (
                0.0, 0.0, 0.0, 0.0, 0.5423494189718728)),
            "mort_rate": (1.3142243059645695, 0.014693626074320492, (
                0.005083, 0.007647791046749701, 0.00974187197258352, 0.01245448028640827,
                0.014693626074320492)),
            "mort_rate_mth": (0.11006153184146594, 0.001232793373009966, (
                0.00042457337556889296, 0.0006395608407498976, 0.0008154701947959975,
                0.0010438454269980912, 0.001232793373009966)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (98675726.1933551, 5471269.209961324, (
                5080076.257510649, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (710460000.0, 5400000.0, (
                5040000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (62460000.0, 5370000.0, (
                5040000.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    17: {"rows": 620, "months": (0, 154, 309, 464, 619),
        "result_cf": {
            "pols_if": (117.68399192664249, 0.5187239274511638, (
                0.5187239274511638, 0.35543853053672186, 0.11440019201126476,
                0.0034298712891869493, 4.328143592322974e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (3318631.3971824488, 177559.20036653336, (
                0.0, 0.0, 0.0, 0.0, 0.01481523551652154)),
            "claims_death": (3112343.564706983, 670306.5796255758, (
                0.0, 8636.338757454841, 8547.586758585358, 795.3339167595229,
                0.25968861553937844)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (21873.2841173464, 94.5534533403881, (
                86.4539879085273, 66.75283881368411, 24.45174441189348, 0.8343317605048406,
                1.19823078470975e-05)),
            "claim_expenses": (2593.619637255819, 558.5888163546465, (
                0.0, 7.196948964545702, 7.122988965487798, 0.6627782639662692,
                0.0002164071796161487)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-6455441.865644033, 670959.7218952709, (
                -86.4539879085273, -8710.28854523307, -8579.16149196274, -796.831026783994,
                -0.2747322405433632)),
        },
        "result_pols": {
            "pols_if": (117.68399192664249, 0.5187239274511638, (
                0.5187239274511638, 0.35543853053672186, 0.11440019201126476,
                0.0034298712891869493, 4.328143592322974e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (190.81263640808584, 0.8801437546498072, (
                0.8801437546498072, 0.6071476125940748, 0.1954143895290698,
                0.005858785657228211, 7.393182852391251e-08)),
            "pols_death": (0.5187239274511638, 0.1117177632709293, (
                0.0, 0.0014393897929091404, 0.0014245977930975595, 0.00013255565279325383,
                4.328143592322974e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (142.18780027322683, 1.0, (
                0.01596600036776866, 0.047527517991756994, 0.13961155217289622,
                0.3768502988544678, 1.0)),
            "mort_rate_mth": (16.798033883386694, 1.0, (
                0.0013403367831255064, 0.004049616654490551, 0.012452757010733784,
                0.03864741315837428, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (15343817.73741649, 3835954.4343541223, (
                3835954.4343541223, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3720000000.0, 6000000.0, (
                6000000.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    18: {"rows": 500, "months": (0, 124, 249, 374, 499),
        "result_cf": {
            "pols_if": (56.00841133623489, 0.4006750715822453, (
                0.4006750715822453, 0.21493895986304737, 0.045764293388448556,
                0.0009526803885971524, 4.328143592322974e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1581280.383884754, 134173.60645826516, (
                0.0, 0.0, 0.0, 0.0, 0.01481523551652154)),
            "claims_death": (2404050.429493472, 10211.287197404106, (
                7526.10795754105, 9550.516571902866, 5279.395067437867, 263.3364673771852,
                0.25968861553937844)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (10069.886592578898, 66.77917859704088, (
                66.77917859704088, 39.57105511293216, 9.306855829640254,
                0.21615165345231654, 1.0847426981092732e-05)),
            "claim_expenses": (2003.3753579112265, 8.509405997836755, (
                6.271756631284209, 7.958763809919056, 4.399495889531556,
                0.21944705614765433, 0.0002164071796161487)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3997404.0753287165, 142267.08788064503, (
                -7599.158892769376, -9598.046390825717, -5293.101419157038,
                -263.7720660867852, -0.2747311056624972)),
        },
        "result_pols": {
            "pols_if": (56.00841133623489, 0.4006750715822453, (
                0.4006750715822453, 0.21493895986304737, 0.045764293388448556,
                0.0009526803885971524, 4.328143592322974e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (95.6716008718382, 0.6844190830121246, (
                0.6844190830121246, 0.3671511812105593, 0.07817295843220542,
                0.001627335175588674, 7.393182852391251e-08)),
            "pols_death": (0.4006750715822453, 0.001701881199567351, (
                0.0012543513262568418, 0.0015917527619838112, 0.0008798991779063112,
                4.388941122953087e-05, 4.328143592322974e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (139.20950940583208, 1.0, (
                0.03692699999999989, 0.08533548953185972, 0.20782107791608637,
                0.43219216885016637, 1.0)),
            "mort_rate_mth": (16.546798435266147, 1.0, (
                0.00313059487655043, 0.00740560372581156, 0.01922676201810225,
                0.0460693972027274, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3000000000.0, 6000000.0, (
                6000000.0, 6000000.0, 6000000.0, 6000000.0, 6000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    19: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.014815235516521542, 0.014815235516521542, (
                0.014815235516521542,)),
            "claims_death": (0.2596886155393785, 0.2596886155393785, (
                0.2596886155393785,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_commutation": (0.0, 0.0, (
                0.0,)),
            "expenses": (7.213572653871624e-06, 7.213572653871624e-06, (
                7.213572653871624e-06,)),
            "claim_expenses": (0.00021640717961614873, 0.00021640717961614873, (
                0.00021640717961614873,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "policy_loans": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-0.27472747180817003, 0.27472747180817003, (
                -0.27472747180817003,)),
        },
        "result_pols": {
            "pols_if": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (7.393182852391251e-08, 7.393182852391251e-08, (
                7.393182852391251e-08,)),
            "pols_death": (4.328143592322975e-08, 4.328143592322975e-08, (
                4.328143592322975e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_commute": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "av_at_m": (0.0, 0.0, (
                0.0,)),
            "db_at_m": (6000000.0, 6000000.0, (
                6000000.0,)),
            "cv_at_m": (0.0, 0.0, (
                0.0,)),
        },
    },
    20: {"rows": 120, "months": (0, 29, 59, 89, 119),
        "result_cf": {
            "pols_if": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (3232269.3391262335, 3232269.3391262335, (
                3232269.3391262335, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (107.93108060556531, 107.93108060556531, (
                107.93108060556531, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3232377.270206839, 3232377.270206839, (
                -3232377.270206839, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (110.917829174299, 0.9700978608085908, (
                0.9700978608085908, 0.9511188590797897, 0.9278273088584026,
                0.8998387098372768, 0.8667194227640403)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.6475864836333919, 0.6475864836333919, (
                0.6475864836333919, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (1.3600763103777949, 0.01596600036776866, (
                0.007647791046749701, 0.008982778425324882, 0.01056936249033236,
                0.013525958090468781, 0.01596600036776866)),
            "mort_rate_mth": (0.11396573113846564, 0.0013403367831255064, (
                0.0006395608407498976, 0.0007516645940824906, 0.0008850759990881585,
                0.0011342118937421874, 0.0013403367831255064)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (32091553.56935143, 4937162.087592528, (
                4937162.087592528, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (600000000.0, 5000000.0, (
                5000000.0, 5000000.0, 5000000.0, 5000000.0, 5000000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    21: {"rows": 170, "months": (0, 42, 84, 126, 169),
        "result_cf": {
            "pols_if": (71.517174310353, 0.4432777607870871, (
                0.4432777607870871, 0.41939700941547986, 0.41718624780507346,
                0.41718624780507346, 0.41718624780507346)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (2863566.4049340244, 286356.64049340243, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (51856.26601683746, 1166.413685936753, (
                863.3431581762217, 1163.3353738077772, 0.0, 0.0, 0.0)),
            "claims_lapse": (57728.08850761987, 1557.9060702118343, (
                1557.9060702118343, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (16364.285231663165, 147.7592535956957, (
                147.7592535956957, 144.0350527325928, 74.54668744744912, 76.80552662379428,
                79.9241389948821)),
            "claim_expenses": (61.73365002004459, 1.3885877213532773, (
                1.0277894740193116, 1.3849230640568775, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2989576.778340165, 286435.77330428845, (
                -2570.036271457771, -1308.7553496044268, -74.54668744744912,
                -76.80552662379428, -79.9241389948821)),
        },
        "result_pols": {
            "pols_if": (71.517174310353, 0.4432777607870871, (
                0.4432777607870871, 0.41939700941547986, 0.41718624780507346,
                0.41718624780507346, 0.41718624780507346)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (149.8098624208152, 0.9458940132638054, (
                0.9458940132638054, 0.9238761301042888, 0.8895232084396345,
                0.8440790840031382, 0.7853580815369336)),
            "pols_death": (0.012346730004008918, 0.0002777175442706555, (
                0.0002055578948038623, 0.0002769846128113755, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.01374478297800473, 0.0003709300167171034, (
                0.0003709300167171034, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.41718624780507346, 0.41718624780507346, (
                0.0, 0.0, 0.0, 0.0, 0.41718624780507346)),
            "mort_rate": (2.2372850802262017, 0.02229973593971959, (
                0.0055505, 0.007896499999999999, 0.01245448028640827, 0.0173523284557931,
                0.02229973593971959)),
            "mort_rate_mth": (0.1877503450389142, 0.0018775796701168135, (
                0.0004637225527373001, 0.0006604353550289099, 0.0010438454269980912,
                0.0014576569767754677, 0.0018775796701168135)),
            "lapse_rate": (0.38, 0.01, (
                0.01, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.03181273964658238, 0.0008371773591205889, (
                0.0008371773591205889, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (371346284.3663217, 6735670.2177589685, (
                6383004.009207804, 6675661.585085325, 0.0, 0.0, 0.0)),
            "db_at_m": (714000000.0, 4200000.0, (
                4200000.0, 4200000.0, 4200000.0, 4200000.0, 4200000.0)),
            "cv_at_m": (210000000.0, 4200000.0, (
                4200000.0, 4200000.0, 0.0, 0.0, 0.0)),
        },
    },
    22: {"rows": 510, "months": (0, 127, 254, 381, 509),
        "result_cf": {
            "pols_if": (59.63917165640697, 0.8916950065202811, (
                0.8916950065202811, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1091.6785960739226, 23.213662264006654, (
                20.564751775951088, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (20344.957749702546, 311.36587760639964, (
                297.2316688400937, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (16.696397568686095, 0.3116217861560232, (
                0.22112636318226975, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-21453.332743345156, 328.2337906358903, (
                -318.01754697922706, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (59.63917165640697, 0.8916950065202811, (
                0.8916950065202811, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (481.857992074174, 0.998538641120136, (
                0.998538641120136, 0.9897669504217519, 0.9685290242556984,
                0.9181256105109546, 0.7799542956268216)),
            "pols_death": (0.003339279513737219, 6.232435723120464e-05, (
                4.422527263645395e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065441, 0.8883557270065441, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.9689480802262023, 0.02229973593971959, (
                0.0005949999999999999, 0.0012835, 0.0030685, 0.007896499999999999,
                0.02229973593971959)),
            "mort_rate_mth": (0.2488092024302324, 0.0018775796701168135, (
                4.9596860263956266e-05, 0.00010702130544515409, 0.00025606866707317266,
                0.0006604353550289099, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323776, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1409161957.8465576, 6261482.0756743075, (
                428337.27287767455, 2363229.0192764103, 4517336.268549439,
                6209042.974753696, 0.0)),
            "db_at_m": (1934775000.0, 5400000.0, (
                450000.0, 2355000.0, 4260000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1277576161.8578935, 5400000.0, (
                293337.27287767455, 2355000.0, 4260000.0, 5400000.0, 0.0)),
        },
    },
    23: {"rows": 490, "months": (0, 122, 244, 366, 489),
        "result_cf": {
            "pols_if": (41.81378802810838, 0.8907907139751096, (
                0.8907907139751096, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (703.1743124165655, 22.4396089516258, (
                16.84433400288863, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (14143.769269898852, 305.30947900344034, (
                296.93023799170317, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (12.174934842827874, 0.3116217861560231, (
                0.23352873165647156, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-14859.118517158246, 322.15632263691134, (
                -314.00810072624824, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (41.81378802810838, 0.8907907139751096, (
                0.8907907139751096, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (461.8967562082181, 0.9975259954928442, (
                0.9975259954928442, 0.9881456055020302, 0.9659323410395249,
                0.9150977994324113, 0.7799542956268215)),
            "pols_death": (0.0024349869685655746, 6.232435723120461e-05, (
                4.670574633129431e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065437, 0.8883557270065437, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.9567760802262018, 0.02229973593971959, (
                0.000629, 0.0013855, 0.003315, 0.007896499999999999, 0.02229973593971959)),
            "mort_rate_mth": (0.2477945859674362, 0.0018775796701168135, (
                5.243178403024906e-05, 0.00011553171674605345, 0.0002766706184456069,
                0.0006604353550289099, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323776, 1.0, (
                0.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1397836734.3247695, 6261482.0756743075, (
                719616.7110703436, 2605739.616692155, 4697434.175487498, 6238175.80859848,
                0.0)),
            "db_at_m": (1922925000.0, 5400000.0, (
                750000.0, 2580000.0, 4410000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1268665938.3361053, 5400000.0, (
                614616.7110703436, 2580000.0, 4410000.0, 5400000.0, 0.0)),
        },
    },
    24: {"rows": 444, "months": (0, 110, 221, 332, 443),
        "result_cf": {
            "pols_if": (0.888418051363775, 0.888418051363775, (
                0.888418051363775, 0.0, 0.0, 0.0, 0.0)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (1.800886935653535, 1.800886935653535, (
                1.800886935653535, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (296.1393504545917, 296.1393504545917, (
                296.1393504545917, 0.0, 0.0, 0.0, 0.0)),
            "claim_expenses": (0.31162178615602315, 0.31162178615602315, (
                0.31162178615602315, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-298.25185917640124, 298.25185917640124, (
                -298.25185917640124, 0.0, 0.0, 0.0, 0.0)),
        },
        "result_pols": {
            "pols_if": (0.888418051363775, 0.888418051363775, (
                0.888418051363775, 0.0, 0.0, 0.0, 0.0)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (416.06767448733945, 0.9948690384812715, (
                0.9948690384812715, 0.98381493280882, 0.9593003088011509, 0.906240376206656,
                0.7799542956268215)),
            "pols_death": (6.232435723120463e-05, 6.232435723120463e-05, (
                6.232435723120463e-05, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.8883557270065439, 0.8883557270065439, (
                0.8883557270065439, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (2.924782080226202, 0.02229973593971959, (
                0.0008415, 0.0018189999999999999, 0.0039185, 0.01056936249033236,
                0.02229973593971959)),
            "mort_rate_mth": (0.24512756358803367, 0.0018775796701168135, (
                7.015206088567538e-05, 0.00015170985668344628, 0.0003271296011044811,
                0.0008850759990881585, 0.0018775796701168135)),
            "lapse_rate": (252.48, 1.0, (
                1.0, 1.0, 1.0, 0.0, 0.0)),
            "lapse_rate_mth": (252.04018451323782, 1.0, (
                1.0, 1.0, 1.0, 0.0, 0.0)),
            "av_at_m": (1349336491.0101404, 6261482.0756743075, (
                1408251.779921873, 3166521.8141251807, 5117977.362549173, 2087160.691891436,
                0.0)),
            "db_at_m": (1872900000.0, 5400000.0, (
                1440000.0, 3090000.0, 4755000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1223443195.0214765, 5400000.0, (
                1372251.779921873, 3090000.0, 4755000.0, 0.0, 0.0)),
        },
    },
    25: {"rows": 299, "months": (0, 74, 149, 223, 298),
        "result_cf": {
            "pols_if": (94.61575959350625, 0.4297272954949576, (
                0.4297272954949576, 0.34512430738425076, 0.2906899395683662,
                0.28326156763959615, 0.28326156763959615)),
            "premiums": (586980.8449733341, 74892.64986539162, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (35300.91198771946, 266.61178245530834, (
                109.8200094100206, 186.51711518265813, 252.43024125621406, 0.0, 0.0)),
            "claims_lapse": (336027.017794807, 2671.2492518144104, (
                2195.7119649524143, 2567.642190971835, 805.2026879117664, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (28431.300271829, 143.2424318316525, (
                143.2424318316525, 122.11880225019857, 109.18556663772823,
                56.47043484852507, 59.94450450491029)),
            "claim_expenses": (65.12632492790324, 0.46108000582537345, (
                0.300054670519182, 0.3499722764139898, 0.41968330378507307, 0.0, 0.0)),
            "commissions": (11739.616899466682, 1497.8529973078325, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-954230.2600521251, 113024.06416923026, (
                -2449.074460864607, -2876.628080681106, -1167.2381791094938,
                -56.47043484852507, -59.94450450491029)),
        },
        "result_pols": {
            "pols_if": (94.61575959350625, 0.4297272954949576, (
                0.4297272954949576, 0.34512430738425076, 0.2906899395683662,
                0.28326156763959615, 0.28326156763959615)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (281.45979435211274, 0.9844793430672619, (
                0.9844793430672619, 0.9724321131706909, 0.954934841296303,
                0.9167181824118926, 0.8452787215375336)),
            "pols_death": (0.013025264985580647, 9.22160011650747e-05, (
                6.00109341038364e-05, 6.999445528279796e-05, 8.393666075701462e-05, 0.0,
                0.0)),
            "pols_lapse": (0.13344046286978065, 0.0011998426037991335, (
                0.0011998426037991335, 0.000963561528078542, 0.00026774139469005673, 0.0,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (1.8365778103777948, 0.01596600036776866, (
                0.0016745, 0.002431, 0.0034595, 0.00974187197258352, 0.01596600036776866)),
            "mort_rate_mth": (0.15372587461563747, 0.0013403367831255064, (
                0.0001396488767014814, 0.00020280940456873786, 0.0002887497960254448,
                0.0008154701947959975, 0.0013403367831255064)),
            "lapse_rate": (4.455000000000001, 0.033, (
                0.033, 0.033, 0.011000000000000001, 0.0, 0.0)),
            "lapse_rate_mth": (0.3765299942090281, 0.0027924923467828044, (
                0.0027924923467828044, 0.0027924923467828044, 0.0009213209362890495, 0.0,
                0.0)),
            "av_at_m": (978042493.3407367, 6240245.440809665, (
                3760807.828220613, 5078549.178166468, 6078538.382612872, 0.0, 0.0)),
            "db_at_m": (1507500000.0, 5400000.0, (
                3615000.0, 4725000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (859500000.0, 5400000.0, (
                3615000.0, 4725000.0, 5400000.0, 0.0, 0.0)),
        },
    },
    26: {"rows": 115, "months": (0, 28, 57, 85, 114),
        "result_cf": {
            "pols_if": (32.575080278553564, 0.28326156763959615, (
                0.28326156763959615, 0.28326156763959615, 0.28326156763959615,
                0.28326156763959615, 0.28326156763959615)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1016682.4185720386, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (5668.919613382085, 51.63316747415187, (
                47.21026127326602, 48.159187524858666, 49.12718719410833,
                50.615790093277006, 51.63316747415187)),
            "claim_expenses": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-1022351.3381854206, 113015.83512266516, (
                -47.21026127326602, -48.159187524858666, -49.12718719410833,
                -50.615790093277006, -51.63316747415187)),
        },
        "result_pols": {
            "pols_if": (32.575080278553564, 0.28326156763959615, (
                0.28326156763959615, 0.28326156763959615, 0.28326156763959615,
                0.28326156763959615, 0.28326156763959615)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (103.44951797897393, 0.9430782335871543, (
                0.9430782335871543, 0.9248045002437094, 0.9023372397960586,
                0.8765833512646111, 0.8452787215375336)),
            "pols_death": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (1.321837355144046, 0.01596600036776866, (
                0.007647791046749701, 0.008982778425324882, 0.01147135312431306,
                0.013525958090468781, 0.01596600036776866)),
            "mort_rate_mth": (0.11076792693471615, 0.0013403367831255064, (
                0.0006395608407498976, 0.0007516645940824906, 0.000961009321485462,
                0.0011342118937421874, 0.0013403367831255064)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (14560572.695222553, 3640143.1738056378, (
                3640143.1738056378, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (621000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    27: {"rows": 675, "months": (0, 168, 337, 505, 674),
        "result_cf": {
            "pols_if": (80.33154907383843, 0.30552641469223607, (
                0.30552641469223607, 0.22636117742034823, 0.08529095056280031,
                0.0031425565461723286, 2.3933313710274128e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1903049.4851112084, 85944.580452926, (
                0.0, 0.0, 0.0, 0.0, 0.006732441146700113)),
            "claims_death": (1649842.6393380747, 242578.4035905884, (
                0.0, 3512.8468384755697, 4421.958224931163, 550.5037805532345,
                0.12923989403548028)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (15211.964995530341, 55.69162336082555, (
                50.921069115372674, 43.36605605379944, 18.78236042279889,
                0.7954805209400664, 6.963835680259344e-06)),
            "claim_expenses": (1527.6320734611802, 224.60963295424853, (
                0.0, 3.2526359615514533, 4.094405763825152, 0.5097257227344764,
                0.00011966656855137065)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-3569631.721518275, 242858.70484690345, (
                -50.921069115372674, -3559.4655304909206, -4444.8349911177875,
                -551.808986796909, -0.136098965586412)),
        },
        "result_pols": {
            "pols_if": (80.33154907383843, 0.30552641469223607, (
                0.30552641469223607, 0.22636117742034823, 0.08529095056280031,
                0.0031425565461723286, 2.3933313710274128e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (232.91221181015538, 0.9046369029059156, (
                0.9046369029059156, 0.6761966561200994, 0.2547851015139924,
                0.009387591337025075, 7.149470984906577e-08)),
            "pols_death": (0.30552641469223607, 0.0449219265908497, (
                0.0, 0.0006505271923102907, 0.0008188811527650303, 0.00010194514454689527,
                2.3933313710274128e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (142.91451401095244, 1.0, (
                0.01056936249033236, 0.03394624814974998, 0.1093190795974023,
                0.32681593947566107, 1.0)),
            "mort_rate_mth": (16.85896803948333, 1.0, (
                0.0008850759990881585, 0.002873846123809032, 0.009601032083258021,
                0.03244019416963728, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (1565370.5189185769, 1043580.3459457177, (
                1043580.3459457177, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3645000000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    28: {"rows": 564, "months": (0, 140, 281, 422, 563),
        "result_cf": {
            "pols_if": (46.46303896959108, 0.2600718795358991, (
                0.2600718795358991, 0.16176304102575306, 0.04330624635568813,
                0.0010802499314314258, 2.3933313710274128e-08)),
            "premiums": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1056240.2185319546, 71530.24113696991, (
                0.0, 0.0, 0.0, 0.0, 0.006732441146700113)),
            "claims_death": (1404388.149493855, 5081.877280670621, (
                2870.2082728450873, 4579.776668917401, 3464.22555651138, 246.11991727586354,
                0.12923989403548028)),
            "claims_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (8508.62578971265, 43.345313255983186, (
                43.345313255983186, 30.078984088792613, 9.0738352303096,
                0.25504750501139106, 6.304269595964321e-06)),
            "claim_expenses": (1300.3593976794955, 4.705441926546872, (
                2.65760025263434, 4.2405339527012975, 3.2076162560290555,
                0.22788881229246624, 0.00011966656855137065)),
            "commissions": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-2470437.3532132017, 74630.69805281074, (
                -2916.2111863537048, -4614.0961869588955, -3476.507007997719,
                -246.6028535931674, -0.13609830602032771)),
        },
        "result_pols": {
            "pols_if": (46.46303896959108, 0.2600718795358991, (
                0.2600718795358991, 0.16176304102575306, 0.04330624635568813,
                0.0010802499314314258, 2.3933313710274128e-08)),
            "pols_new_biz": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (138.79655487951658, 0.776898836174881, (
                0.776898836174881, 0.48322609323731097, 0.12936643689766025,
                0.003226972927656426, 7.149470984906577e-08)),
            "pols_death": (0.2600718795358991, 0.0009410883853093743, (
                0.000531520050526868, 0.0008481067905402595, 0.0006415232512058111,
                4.557776245849325e-05, 2.3933313710274128e-08)),
            "pols_lapse": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "mort_rate": (141.10351644612985, 1.0, (
                0.024251109499742293, 0.06113188076096938, 0.1639722922408473,
                0.40386826781861934, 1.0)),
            "mort_rate_mth": (16.7068540545684, 1.0, (
                0.0020437428739908947, 0.005242895936935499, 0.014813642492511825,
                0.04219186794865026, 1.0)),
            "lapse_rate": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "av_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "db_at_m": (3045600000.0, 5400000.0, (
                5400000.0, 5400000.0, 5400000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
        },
    },
    29: {"rows": 1, "months": (0,),
        "result_cf": {
            "pols_if": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "premiums": (0.0, 0.0, (
                0.0,)),
            "claims_annuity": (0.006732441146700113, 0.006732441146700113, (
                0.006732441146700113,)),
            "claims_death": (0.12923989403548028, 0.12923989403548028, (
                0.12923989403548028,)),
            "claims_lapse": (0.0, 0.0, (
                0.0,)),
            "claims_commutation": (0.0, 0.0, (
                0.0,)),
            "expenses": (3.988885618379021e-06, 3.988885618379021e-06, (
                3.988885618379021e-06,)),
            "claim_expenses": (0.00011966656855137065, 0.00011966656855137065, (
                0.00011966656855137065,)),
            "commissions": (0.0, 0.0, (
                0.0,)),
            "policy_loans": (0.0, 0.0, (
                0.0,)),
            "net_cf": (-0.1360959906363501, 0.1360959906363501, (
                -0.1360959906363501,)),
        },
        "result_pols": {
            "pols_if": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "pols_new_biz": (0.0, 0.0, (
                0.0,)),
            "lives_if": (7.149470984906577e-08, 7.149470984906577e-08, (
                7.149470984906577e-08,)),
            "pols_death": (2.3933313710274128e-08, 2.3933313710274128e-08, (
                2.3933313710274128e-08,)),
            "pols_lapse": (0.0, 0.0, (
                0.0,)),
            "pols_commute": (0.0, 0.0, (
                0.0,)),
            "pols_maturity": (0.0, 0.0, (
                0.0,)),
            "mort_rate": (1.0, 1.0, (
                1.0,)),
            "mort_rate_mth": (1.0, 1.0, (
                1.0,)),
            "lapse_rate": (0.0, 0.0, (
                0.0,)),
            "lapse_rate_mth": (0.0, 0.0, (
                0.0,)),
            "av_at_m": (0.0, 0.0, (
                0.0,)),
            "db_at_m": (5400000.0, 5400000.0, (
                5400000.0,)),
            "cv_at_m": (0.0, 0.0, (
                0.0,)),
        },
    },
    30: {"rows": 553, "months": (0, 138, 276, 414, 552),
        "result_cf": {
            "pols_if": (250.27125539903034, 1.0, (
                0.0, 0.6006325620506887, 0.4028064139653129, 0.28682032872056684,
                0.28326156763959615)),
            "premiums": (3040262.127128008, 180000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_annuity": (1129647.1317467096, 112964.71317467095, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "claims_death": (53711.027684668166, 266.6117824553082, (
                0.0, 70.78479280032224, 124.28442335216495, 258.74523059015735, 0.0)),
            "claims_lapse": (1050446.5850062263, 4339.435454759567, (
                0.0, 3139.826167405857, 2330.942135210138, 779.3009239005484, 0.0)),
            "claims_commutation": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "expenses": (122078.29672739987, 30336.666666666668, (
                0.0, 223.36891248548167, 168.79777573024668, 134.0958640763529,
                74.61387546217239)),
            "claim_expenses": (110.56357428370883, 0.4610800058253733, (
                0.0, 0.1872613566146091, 0.29983265010245513, 0.4385561503894526, 0.0)),
            "commissions": (129205.24254256015, 72000.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "policy_loans": (775783.5362469745, 775783.5362469745, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "net_cf": (-220720.2564008144, 702227.4582421251, (
                0.0, -3434.167134048276, -2624.324166942652, -1172.5805747174481,
                -74.61387546217239)),
        },
        "result_pols": {
            "pols_if": (250.27125539903034, 1.0, (
                0.0, 0.6006325620506887, 0.4028064139653129, 0.28682032872056684,
                0.28326156763959615)),
            "pols_new_biz": (1.0, 1.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "lives_if": (521.0669270800141, 1.0, (
                0.0, 0.9948214102826466, 0.9813596015399233, 0.9518249091528251,
                0.8452787215375336)),
            "pols_death": (0.022112714856741766, 9.221600116507466e-05, (
                0.0, 3.745227132292182e-05, 5.9966530020491026e-05, 8.771123007789052e-05,
                0.0)),
            "pols_lapse": (0.6946257175036614, 0.0056735978330478476, (
                0.0, 0.0016771572475740573, 0.001124666372157017, 0.00026417276361094717,
                0.0)),
            "pols_commute": (0.0, 0.0, (
                0.0, 0.0, 0.0, 0.0, 0.0)),
            "pols_maturity": (0.28326156763959615, 0.28326156763959615, (
                0.0, 0.0, 0.0, 0.0, 0.28326156763959615)),
            "mort_rate": (2.0241983103777947, 0.01596600036776866, (
                0.0, 0.000748, 0.001785, 0.0036634999999999997, 0.01596600036776866)),
            "mort_rate_mth": (0.1693676275598861, 0.0013403367831255064, (
                0.0, 6.235471349580468e-05, 0.00014887183505885027, 0.00030580548620506853,
                0.0013403367831255064)),
            "lapse_rate": (14.190000000000001, 0.066, (
                0.0, 0.033, 0.033, 0.011000000000000001, 0.0)),
            "lapse_rate_mth": (1.203995369672222, 0.0056737465539274945, (
                0.0, 0.0027924923467828044, 0.0027924923467828044, 0.0009213209362890495,
                0.0)),
            "av_at_m": (1414198919.0040202, 6240245.440809665, (
                0.0, 1856465.8897828287, 4143674.989488538, 6137068.370027989, 0.0)),
            "db_at_m": (1941300000.0, 5400000.0, (
                0.0, 1875000.0, 3945000.0, 5400000.0, 5400000.0)),
            "cv_at_m": (1280145579.8159065, 5400000.0, (
                0.0, 1856465.8897828287, 3945000.0, 5400000.0, 0.0)),
        },
    },
}
# END generated fingerprint: Annuity_JP_SEC


# ---------------------------------------------------------------------------
# Against Annuity_JP_S as shipped (JPLIB-SEC-PLAN.md J6)


@pytest.fixture(scope="class")
def _committed_released(sec_model):
    """Release every committed point and collect as :class:`TestAgainstS` opens, before S
    is read; and again as it ends."""
    _release_all(sec_model)
    gc.collect()
    yield
    _release_all(sec_model)


@pytest.fixture
def _each_releases(sec_model):
    """Release every committed point after each test of :class:`TestAgainstS`, so that the
    next reads only its own."""
    yield
    _release_all(sec_model)


@pytest.mark.usefixtures("_committed_released", "_each_releases")
class TestAgainstS:
    """The tests that read ``Annuity_JP_S`` as shipped (:func:`s_model`), after every other
    test of the module but :class:`TestHistory`.

    S is read and swept for this class, as for :class:`TestTheSplice`'s every-state test,
    and closed as the class ends, its points released first.  The committed model is swept
    by then, every test before this class having read it, so its points are released as
    the class opens (:func:`_committed_released`), and again after each of its tests
    (:func:`_each_releases`): S's sweep never stands beside the committed sweep, and each
    test here recomputes only the committed points it reads.
    """

    # ---------------------------------------------------------------------------
    # The count algebra (T4)

    def test_result_pols_is_s_report_with_the_new_business_beside_it(self, sec_model,
                                                                      s_model):
        """``result_pols()`` is S's, column for column, with ``pols_new_biz`` second (D5).

        T1 skips the report as a whole, because its frame has a column S's lacks (the spec's
        exempt), so it is compared here, on every twin, issued at the valuation date.  Every
        column S's report has agrees, to 1e-9 with no absolute floor, frames ending
        together, the four rates and three values, which this model reads in cover alone,
        among them; and ``pols_new_biz`` holds the count in the issue month and 0 in every
        other.  The counts, rates and values carry no inflation, so the shipped assumptions
        serve.
        """
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        assert twins == sorted(s_model.Data.model_point_table().index)
        for point_id in twins:
            p = _point(sec_model, point_id)
            mine, theirs = p.result_pols(), _point(s_model, point_id).result_pols()
            assert list(mine.columns) == RESULT_POLS, point_id
            assert list(mine.columns) == [theirs.columns[0], "pols_new_biz",
                                          *theirs.columns[1:]], point_id
            assert frame_mismatches(theirs, mine, atol=0.0) == [], point_id
            assert list(mine["pols_new_biz"]) == [
                p.policy_count() if t == 0 else 0.0 for t in mine.index], point_id

    # ---------------------------------------------------------------------------
    # T6 -- regeneration

    def test_the_committed_sec_inputs_are_what_s_generates(self, s_model):
        """``model_point_table_sec.csv`` is what Annuity_JP_S and its table generate today.

        Every row and column, the text cells, the three rates of the basis and the seven
        opening-state columns included: an edit to an S row the table copies or derives
        from, to an S formula a row's state is read from, or to S's pricing table, whose
        rates the twins carry, fails here until ``python tools/gen_sec_points.py
        Annuity_JP_SEC`` regenerates it, in the same commit.  Text and integers compare
        exactly, and a float by its value, to 1e-12, because the text the writer picks for a
        computed float depends on the platform's parser (§5).  The product has no
        companion.
        """
        assert not SPEC.companions
        assert check_generated(SEC, s_model=s_model) == []

    # ---------------------------------------------------------------------------
    # The product's own facts

    def test_the_committed_rows_continue_their_s_points(self, sec_model, s_model):
        """Each committed row in force, or issued later, is its S point from its month on.

        T6 compares a float to 1e-12, which pins a small count only to that much of itself,
        so each committed row is compared with its S point frame by frame and cell by cell
        (USLIB-SEC-PLAN.md §7.1, *Precised at M3*, item 11): the twenty derived rows from
        their months, and the row issued 13 months on from S's issue month, at the shipped
        assumptions, to 1e-9 relative with no absolute floor but on the residuals, every
        cell but those expense inflation moves (:func:`_continues_s`), which the inflation
        test holds.  S is the class's, swept once; each committed row is projected again,
        the class having released the committed model's points (:class:`TestAgainstS`), and
        released after.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        found, rows = [], 0
        for point_id in table.index:
            kind = table.at[point_id, "row_kind"]
            month = int(table.at[point_id, "source_mth"])
            if kind == "twin":
                continue
            rows += 1
            policy = table.at[point_id, "source_policy_id"]
            s_point = int(s_table.index[s_table["policy_id"] == policy][0])
            found += [f"point {point_id}: {line}" for line in _continues_s(
                _point(s_model, s_point), _point(sec_model, point_id), month)]
        assert rows == len(SPEC.derived) + len(SPEC.future) == 21
        assert not found, found[:20]

    def test_the_labels_are_s_values_of_their_columns(self, sec_model, s_model):
        """The model has no label cell, as ``Annuity_JP_S`` has none, and its two text
        codes, ``sex()`` and ``payout_form()``, return S's values of their columns and
        refuse what S refuses, by S's messages (JPLIB-SEC-PLAN.md §4, *Decided at the
        review of M6*).

        The runner reads each point's ``policy_id`` from the table, which ``Data`` holds to
        text (:data:`MALFORMED`), as it holds ``sex`` and ``payout_form`` to their codes,
        so the codes meet another value only past ``Data``'s checks, which a table set as
        an input value reaches: there ``sex()`` refuses ``X`` and ``payout_form()``
        ``joint``, as S's do, and the rider's check, which no formula calls, refuses a
        point that claims the rider where its conditions fail, by S's message.
        """
        assert "policy_id" not in sec_model.Projection.cells
        assert "policy_id" not in s_model.Projection.cells
        table = sec_model.Data.model_point_table()
        twins = table.index[table["row_kind"] == "twin"].tolist()
        for point_id in twins:
            mine, theirs = _point(sec_model, point_id), _point(s_model, point_id)
            assert (mine.sex(), mine.payout_form(), mine.tax_rider()) == (
                theirs.sex(), theirs.payout_form(), theirs.tax_rider()), point_id
            assert (mine.sex(), mine.payout_form()) == (
                table.at[point_id, "sex"], table.at[point_id, "payout_form"])
        model = mx.read_model(model_path(SEC), name=_name("label"))
        try:
            table = model.Data.model_point_table().astype({"sex": object,
                                                           "payout_form": object})
            for column, value, cell, message in (
                    ("sex", "X", "sex", "invalid sex"),
                    ("payout_form", "joint", "payout_form", "invalid payout_form"),
                    ("payout_term_y", 5, "tax_rider",
                     "model point does not satisfy the 税制適格特約 conditions")):
                edited = table.copy()
                edited.iloc[0, edited.columns.get_loc(column)] = value
                model.Data.model_point_table[()] = edited
                p = projection(model, point_keys(model)[0])
                _refused(p.cells[cell], message)
        finally:
            model.close()

    def test_expense_inflation_runs_on_the_valuation_clock(self, sec_model, s_model):
        """Maintenance inflates from the valuation date, the one input this model moves off
        Annuity_JP_S's clock (D7).

        ``inflation_factor(t)`` is ``1.01^(t // 12)`` on every point, stepping at each
        anniversary of the valuation date, so that maintenance is in valuation-date yen
        alike: on the anchor cell valued at 360, ``expenses(t)`` is the deferral's 4,000 yen
        a year, and from the switch at ``t = 60`` the payout's 2,000, a twelfth of it a
        month, times ``1.01^(t // 12)`` and ``pols_if(t)``, where S's at its month ``360 +
        t`` carries thirty years more, ``1.01^(30 + t // 12)``, on the same count.  On the
        point issued 13 months on the first anniversary of the valuation date has passed
        before issue, so its maintenance in its issue month is ``4000 / 12 x 1.01``, beside
        the acquisition expense, where S's at issue is ``4000 / 12``.
        """
        base = 1.0 + INFLATION
        old, s1 = _row(sec_model, "derived", 1, 360), _point(s_model, 1)
        for t in (0, 11, 12, 59, 60, 100, 179):
            level = 4000.0 if t < 60 else 2000.0
            assert old.inflation_factor(t) == base ** (t // 12)
            assert old.expenses(t) == level / 12.0 * old.inflation_factor(t) * old.pols_if(t)
            assert s1.inflation_factor(360 + t) == base ** (30 + t // 12)
            assert s1.expenses(360 + t) / s1.inflation_factor(360 + t) == pytest.approx(
                old.expenses(t) / old.inflation_factor(t), rel=1e-9)
        fut, s8 = _row(sec_model, "future", 8, -13), _point(s_model, 8)
        assert fut.inflation_factor(13) == base and s8.inflation_factor(0) == 1.0
        assert fut.expenses(13) == 30000.0 + 4000.0 / 12.0 * base * fut.pols_if(13)
        assert s8.expenses(0) == 30000.0 + 4000.0 / 12.0 * s8.pols_if(0)

    def test_the_mean_lapse_rate_averages_the_anniversaries_from_the_valuation_date(
            self, sec_model, s_model):
        """``lapse_rate_mean`` averages the deferral's anniversaries from the valuation
        date, where ``Annuity_JP_S``'s averages them from issue (JPLIB-SEC-PLAN.md §6.9,
        R1a).

        No formula reads it and the sweep reaches it nowhere, so T1 and T2 compare it
        nowhere: it is held here, on every committed row, at both weightings, against S's
        point at the row's month.  The anniversaries are the first at or after that month,
        ``ceil(max(d, 0) / 12)``, to ``n_y - 1``, each weighted by S's count or S's fund
        there, as S weights its own, to 1e-9 relative: a row's count is S's from its month
        on, times one constant, and its fund S's from ``d_0``.  On a twin and on the row
        issued 13 months on the range is S's whole deferral and the mean S's own, on a twin
        to the bit, its weights S's products in S's order, the count 1; on the eleven rows
        valued at or after the switch no anniversary of the deferral is left, and the mean
        is 0.0, as S's is over no weight: a float, its kind asserted, where the empty
        ``sum`` is the int 0 (JPLIB-SEC-PLAN.md §6.4, *Record — M6*, *Carried into later
        products*).  The fund weighting tells the anniversaries before the valuation date,
        where the fund holds its opening value, from those after, and the count weighting
        the policy months, where a mean read on ``t`` from issue reads the wrong year's
        rate.
        """
        table = sec_model.Data.model_point_table()
        s_table = s_model.Data.model_point_table()
        payout = 0
        for point_id in table.index:
            policy = table.at[point_id, "source_policy_id"]
            month = int(table.at[point_id, "source_mth"])
            s = _point(s_model, int(s_table.index[s_table["policy_id"] == policy][0]))
            p = _point(sec_model, point_id)
            ys = range(-(-max(month, 0) // 12), s.annuitisation_y())
            payout += not ys
            for weighting in ("count", "fund"):
                weights = ([s.pols_if(12 * y) for y in ys] if weighting == "count"
                           else [s.av_pp(y) for y in ys])
                num = sum(w * s.lapse_rate(12 * y) for w, y in zip(weights, ys))
                mean = num / sum(weights) if sum(weights) else 0.0
                if month <= 0:
                    assert mean == s.lapse_rate_mean(weighting), (point_id, weighting)
                if month == 0:
                    assert p.lapse_rate_mean(weighting) == mean, (point_id, weighting)
                assert p.lapse_rate_mean(weighting) == pytest.approx(mean, rel=1e-9,
                                                                     abs=0.0), (
                    point_id, weighting)
                assert type(p.lapse_rate_mean(weighting)) is float, (point_id, weighting)
        assert payout == 11

    def test_the_claims_total_is_s_sum_in_s_order(self, sec_model, s_model):
        """``claims(t)`` is ``Annuity_JP_S``'s ``sum()`` of its four kinds in its order, bit
        for bit, in every month (JPLIB-SEC-PLAN.md §4, *Decided at the review of M12*).

        A float sum depends on its order, and ``sum()`` on the Python it runs on, so the
        total is held to S's, and to the four kinds summed in S's order on the Python
        running, on the loan point's twin, which pays the death benefit, the cash value net
        of its loan and every instalment, and on the life form's twin, which pays the death
        benefit after its guarantee beside its instalments.  No month of theirs holds kinds
        whose sum another order changes, so on a fresh read of each model the loan point's
        kinds in month 0 are set to 1, half its last place, ``2**-53``, and two amounts
        below the half's own last place, ``2**-106`` and ``2**-113``.  In S's order the half
        ties and rounds to 1, and the two after it are lost, by a plain sum, Python 3.11's,
        and by the compensated one of 3.12 on alike: the total is 1.  Added right to left,
        or exactly, the two break the tie, and it is ``1 + 2**-52``.
        """
        for s_point in (8, 9):
            twin, s = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            for t in range(twin.proj_len()):
                kinds = [twin.claims(t, _code(twin, kind)) for kind in KINDS]
                assert twin.claims(t) == sum(kinds) == s.claims(t), (s_point, t)
        tie = (1.0, 2.0 ** -53, 2.0 ** -106, 2.0 ** -113)
        assert sum(tie) == 1.0 < sum(tie[::-1]) == math.fsum(tie) == 1.0 + 2.0 ** -52
        for path, point in ((model_path(SEC), lambda m: _row(m, "twin", 8, 0)),
                            (model_path(TWIN), lambda m: _point(m, 8))):
            model = mx.read_model(path, name=_name("order"))
            try:
                p = point(model)
                for kind, value in zip(KINDS, tie):
                    p.cells["claims"][0, _code(p, kind)] = value
                assert p.claims(0) == 1.0, path.name
            finally:
                model.close()

    def test_the_mortality_cap_binds_where_it_should_in_both_models(self, sec_model,
                                                                    s_model):
        """The mortality cap is ``min(q, 1.0)`` and binds where ``Annuity_JP_S``'s does
        (§6.9).

        The best-estimate payout rate is 1.10 times the 年金開始後用 table's, which reaches 1
        at the terminal age, 122 on the male life form: in its first month there, month
        1,104 of the life-form anchor and month 864 of point 4, the rate past it uncapped,
        ``1.10 x 1.0``, the cap binding in the same month in both models, at the same values
        a month before.
        """
        for s_point, terminal in ((9, 1104), (4, 864)):
            mine, theirs = _row(sec_model, "twin", s_point, 0), _point(s_model, s_point)
            assert mine.age(terminal) == 122 == mine.omega_age("annuity_payout_2007")
            assert mine.mort_be_factor(terminal) * mine.mort_rate_base(terminal) > 1.0
            for p in (mine, theirs):
                assert p.mort_rate(terminal - 1) < 1.0 == p.mort_rate(terminal)
            assert mine.mort_rate(terminal - 1) == theirs.mort_rate(terminal - 1)

    # ---------------------------------------------------------------------------
    # The docstrings and the shared tables

    def test_the_docstrings_describe_the_valuation_clock(self, sec_model, s_model):
        """The docstrings say what this model is, and none says what only Annuity_JP_S is.

        Whitespace is collapsed first, as ``test_model_conventions_jp`` collapses it, so
        that a phrase split across a line break still matches.  The Projection docstring
        names the valuation date, BasicTerm_SE, the policy clock and the SEC table.  The
        symbol map in it maps every cell running in force adds, which are exactly the cells
        ``Annuity_JP_S`` lacks, and names nothing the model lacks: every name in it is a
        cell or a Reference.  No row of a simple table in any docstring puts text between
        two of its columns (:func:`_table_overruns`), which would drop the table from the
        rendered page.  And no docstring says what :data:`STALE` matches.
        """
        flat = {where: re.sub(r"\s+", " ", doc) for where, doc in _docs(sec_model)}
        for phrase in ("valuation date", "BasicTerm_SE", "duration_mth", TABLE):
            assert phrase in flat["Projection"], phrase
        for phrase in ("external", "once per model"):
            assert phrase in flat["model"], phrase
        assert set(NEW_CELLS) == (set(sec_model.Projection.cells)
                                  - set(s_model.Projection.cells))
        mapped = _mapped_cells(sec_model.Projection.doc)
        missing = [cells for cells in NEW_CELLS if cells not in mapped]
        assert not missing, f"the symbol map does not map {missing}"
        known = set(sec_model.Projection.cells) | set(sec_model.Projection.refs)
        unknown = sorted(mapped - known)
        assert not unknown, f"the symbol map names what the model lacks: {unknown}"
        overruns = {where: rows
                    for where, rows in ((where, _table_overruns(doc))
                                        for where, doc in _docs(sec_model)) if rows}
        assert not overruns, f"table rows that run into a column gap: {overruns}"
        stale = sorted(where for where, doc in flat.items() if STALE.search(doc))
        assert not stale, f"docstrings that describe Annuity_JP_S: {stale}"

    def test_the_sec_model_reads_the_s_tables_in_place(self, sec_model, s_model):
        """One copy of each assumption table serves both models (D1).

        The two ``input_dir()`` s are one directory, and SEC's filename References are S's
        with ``model_point_file`` changed, to ``model_point_table_sec.csv``: an edit to a
        table reaches both models, and the two can never drift apart.
        """
        assert sec_model.Data.input_dir() == s_model.Data.input_dir()
        files = {r: v for r, v in s_model.Data.refs.items() if r.endswith("_file")}
        assert {r: v for r, v in sec_model.Data.refs.items() if r.endswith("_file")} == {
            **files, "model_point_file": TABLE}


# ---------------------------------------------------------------------------
# K14 -- the history a point carries


# The pricing table S reads its history under, other than the shipped one, so that a model
# rebuilding the history from the pricing table it projects under fails (JPLIB-SEC-PLAN.md
# §4, *Decided at the review of M5*; §6.9, *K14, the locked basis*): the deferral 予定利率
# at 0.60%, the rate of the cohort before the 2025 revision, which moves the fund, its
# cash value and the 年金原資; the payout rate at 0.30%, which moves B; and the 契約者貸付's
# rate at 3%, which moves the loan's balance.  And S's point 8 declares a dividend of
# 0.5% where it ships 0.2%: its accumulation is the declared-rate history behind B.  Each
# row of HISTORY_ROWS, as (S point, month), is read from S under them by the generator and
# projected at the shipped pricing table, where every check closes.
HISTORY_PRICING = {"int_rate_defer": 0.006, "int_rate_payout": 0.003, "loan_rate": 0.03}
HISTORY_DIVIDEND = 0.005
HISTORY_ROWS = ((1, 125), (4, 245), (7, 50), (8, 241), (8, 425))


@pytest.fixture(scope="class")
def history(tmp_path_factory):
    """S under :data:`HISTORY_PRICING`, its point 8 declaring :data:`HISTORY_DIVIDEND`,
    and SEC at the shipped pricing table on the rows the generator reads from it at
    :data:`HISTORY_ROWS`: ``(s, sec)``.

    S holds only the points of :data:`HISTORY_ROWS`, whose twins and rows the generator
    makes, so that it projects no other (J6).  Scoped to :class:`TestHistory`, which holds
    every test that reads it, so that its two models are closed as the class ends, their
    points released first (:func:`_release_all`).
    """
    points = _s_table().loc[sorted({p for p, _ in HISTORY_ROWS})]
    points = _set("div_rate", [8], HISTORY_DIVIDEND)(points)
    pricing = _then(*[_written("value", v, _key_is("item", k))
                      for k, v in HISTORY_PRICING.items()])
    s = mx.read_model(temp_inputs(tmp_path_factory.mktemp("history_s"), model_path(TWIN),
                                  model_points=points, edits={PRICING: pricing}),
                      name=_name("history_s"))
    try:
        spec = dataclasses.replace(SPEC, derived=HISTORY_ROWS, future=())
        rows, _ = build_sec_table(spec, s)
        sec = mx.read_model(_sec_inputs(tmp_path_factory.mktemp("history"), rows),
                            name=_name("history"))
        try:
            yield s, sec
        finally:
            _release_all(sec)
            sec.close()
    finally:
        _release_all(s)
        s.close()


# The opening columns each row of HISTORY_ROWS holds, and the S value each is read from.
def _history_state(sp, d):
    n_y = sp.annuitisation_y()
    return {"av_pp_prev_anniv_init": sp.av_pp(min(d // 12, n_y)),
            "apl_bal_init": sp.apl_bal(d // 12) if sp.apl_on() else None,
            "loan_pp_init": (sp.loan_pp(d // 12)
                             if sp.loan_on() and d > 12 * sp.pricing_basis("loan_draw_year")
                             else None),
            "div_acc_pp_init": (sp.div_acc_pp(d // 12)
                                if 12 <= d <= sp.annuitisation_t() else None),
            "annuity_amount_pp_init": (sp.annuity_amount_pp()
                                       if d > sp.annuitisation_t() else None)}


class TestHistory:
    """The basis and the balances a point carries, read and not recomputed
    (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.9).

    Each reads a row from S under :data:`HISTORY_PRICING` and projects it at the shipped
    pricing table, asserting each rate and balance by value, where a model rebuilding the
    history from the shipped table would hold S's under it; or writes a balance S would not
    reach into a committed row, and reads it back through the projection, worked by hand;
    or reads the recursions at their edges.
    """

    def test_the_basis_and_the_balances_are_read_from_the_model_point(self, history,
                                                                      sec_model):
        """The three rates of the basis and the opening balances are history, read and not
        recomputed (UKLIB-SEC-PLAN.md K14; JPLIB-SEC-PLAN.md §6.9).

        Each row of :data:`HISTORY_ROWS`, read from S under :data:`HISTORY_PRICING`, holds
        the rates the contract was issued on, 0.60%, 0.30% and 3%, which its projection
        reads where the shipped pricing table it projects under gives 1.00%, 0.65% and
        2.4%; and S's fund at the anniversary, or on a row in payout at the switch, its
        APL, loan and dividend balances and its B there, each by value, where the
        committed row of the same S point and month, read at the shipped table, holds
        another.  So each row continues its S point, from
        its month on, cell by cell, but ``pricing_basis``, which reads the table each model
        is given, and the cells expense inflation moves (:func:`_continues_s`); and every
        check closes at the shipped table.  A model reading a rate from the pricing table,
        or rebuilding a balance from the rates it projects on, departs from S here.
        """
        s, sec = history
        committed = _committed()
        found = []
        for s_point, month in HISTORY_ROWS:
            p, sp = _row(sec, "derived", s_point, month), _point(s, s_point)
            shipped = _point(sec_model, _label(committed, "derived", s_point, month))
            assert (p.int_rate_defer(), p.int_rate_payout(), p.loan_rate()) == (
                0.006, 0.003, 0.03), s_point
            assert [p.pricing_basis(k) for k in HISTORY_PRICING] == [0.01, 0.0065, 0.024]
            assert p.div_rate() == (HISTORY_DIVIDEND if s_point == 8 else 0.0)
            for column, want in _history_state(sp, month).items():
                mine = float(p.model_point()[column])
                if want is None:
                    assert math.isnan(mine), (s_point, column)
                    continue
                assert mine == pytest.approx(want, rel=1e-15), (s_point, column)
                theirs = float(shipped.model_point()[column])
                if want != 0.0 and column != "apl_bal_init":
                    assert mine != pytest.approx(theirs, rel=1e-6), (s_point, column)
            keep = [c for c in sp.result_cf().columns if c not in INFLATED]
            exempt = SPLICE_EXEMPT | INFLATION_CELLS | {"pricing_basis"}
            found += [f"S point {s_point} at {month}: {line}"
                      for line in _compare(sp, p, month, exempt, keep)]
            assert all(p.cells[check]() is True for check, _ in CHECKS), s_point
        assert not found, found[:20]

    def test_a_balance_written_into_a_row_is_read_back_by_the_projection(self, sec_model,
                                                                         tmp_path):
        """A balance S would not reach, written into a committed row, is what the
        projection reads, worked by hand (UKLIB-SEC-PLAN.md K14).

        * The anchor cell valued at 125, its fund at anniversary 10 written 1.5 times the
          committed: ``av_pp(10)`` is it, and ``av_pp(11)`` its recursion, ``((V + NP) (1 +
          i_d) - q' DB(11)) / (1 - q')``.
        * The APL point valued at 50, its balance at anniversary 4 written at half: the
          premium of anniversary 5 is carried, and ``apl_bal(5)`` is ``(W + P) (1 +
          apl_rate)``.
        * The loan point valued at 241, its loan written at half: ``loan_pp(21)`` is ``W (1 +
          i_L)``, below its cap, and the death benefit net of it at ``t = 0`` is ``DB(241) -
          W``.
        * The life form valued at 245, its survival at the switch written 0.95: past the
          guarantee, from ``t = 115``, its count is ``count x L(t) / 0.95``.
        * The anchor cell valued at 431, its B written 500,000: each instalment is it.
        * The female certain point valued at 200, its dividends written 1,000 yen: they
          accumulate at ``div_int_rate``, nothing declared at a ``div_rate`` of 0, into B
          at the switch, ``(F (1 - theta) + 1000 x 1.006^14) / adue(15)`` rounded down to
          the 100 yen.
        """
        committed = _committed()
        label = {key: _label(committed, "derived", *key)
                 for key in ((1, 125), (7, 50), (8, 241), (4, 245), (1, 431), (2, 200))}
        fund = 1.5 * float(committed.at[label[1, 125], "av_pp_prev_anniv_init"])
        apl = 0.5 * float(committed.at[label[7, 50], "apl_bal_init"])
        loan = 0.5 * float(committed.at[label[8, 241], "loan_pp_init"])
        model = _read_edited(tmp_path, _then(
            _set("av_pp_prev_anniv_init", [label[1, 125]], fund),
            _set("apl_bal_init", [label[7, 50]], apl),
            _set("loan_pp_init", [label[8, 241]], loan),
            _set("surv_to_payout_init", [label[4, 245]], 0.95),
            _set("annuity_amount_pp_init", [label[1, 431]], 500000.0),
            _set("div_acc_pp_init", [label[2, 200]], 1000.0)))
        try:
            p = _point(model, label[1, 125])
            fund = p.av_pp_prev_anniv_init()
            q = p.mort_rate_pricing(10)
            assert p.av_pp(10) == fund
            assert p.av_pp(11) == ((fund + p.prem_to_av_pp(10)) * (1.0 + p.int_rate_defer())
                                   - q * p.db_pp(11)) / (1.0 - q)
            p = _point(model, label[7, 50])
            assert p.apl_bal(4) == p.apl_bal_init() and p.apl_engaged(4)
            assert p.apl_bal(5) == ((p.apl_bal_init() + p.premium_pp())
                                    * (1.0 + p.pricing_basis("apl_rate")))
            p = _point(model, label[8, 241])
            w = p.loan_pp_init()
            assert p.loan_pp(20) == w and p.loan_pp(21) == w * (1.0 + p.loan_rate())
            assert p.loan_pp(21) < p.cv_pp(21)
            assert p.claims(0, _code(p, "DEATH")) == (
                (p.db_at_m(242) - w - 0.0) * p.pols_death(0))
            p = _point(model, label[4, 245])
            assert p.surv_to_payout_init() == 0.95
            assert all(p.pols_if(t) == p.policy_count() for t in range(115))
            for t in (115, 200, 600):
                assert p.pols_if(t) == p.policy_count() * (1.0 * (p.lives_if(t) / 0.95)), t
            p = _point(model, label[1, 431])
            assert p.annuity_amount_pp() == 500000.0
            assert p.claims(1, _code(p, "ANNUITY")) == 500000.0 * p.pols_if(1)
            p = _point(model, label[2, 200])
            assert p.div_acc_pp(16) == 1000.0
            want = 1000.0
            for _ in range(16, 30):
                want = (want + 0.0) * (1.0 + p.pricing_basis("div_int_rate"))
            assert p.div_acc_pp(30) == want
            gross = p.annuity_fund_pp() * (1.0 - p.annuitisation_charge()) + want
            assert p.annuity_amount_pp() == float(
                int(gross / p.annuity_due_factor() / 100.0)) * 100.0
            for key in label.values():
                assert all(_point(model, key).cells[check]() is True
                           for check, _ in CHECKS), key
        finally:
            model.close()

    def test_the_recursions_reach_their_edges(self, sec_model):
        """Each recursion runs to its edges (JPLIB-SEC-PLAN.md §4, *Decided at the review
        of M12*; §6.9).

        At the valuation anniversary, the fund and every balance are their columns at
        ``d_0``, and no anniversary before it is read: the anchor cell valued at 125 holds
        ``V(10)`` at its column and each year before, and ``V(0)`` at 0, and the APL
        point valued at 50 its balance; the year after is the recursion's.  The loan point
        valued at 241 declares no dividend before ``d_0``, 20, whose declarations its
        column holds, and declares its first at 20, accumulated into the year after.  At
        the switch, the 年金原資 of the anchor cell valued at 360 is its fund carried five
        years from the column, ``V(35)``, and B is struck from it in month 60.  At the
        guarantee's end, the life form valued at 245 pays no death inside its guarantee but
        in its last month, ``t = 114``, where every death of the guarantee falls,
        ``pols_if(114) - pols_if(115)``.  And the life annuity's factor loops over every
        age from the start to the terminal age, worked here: ``sum over j of max(1{j <
        10}, jp) / 1.0065^j``, 65 to 122.
        """
        p = _row(sec_model, "derived", 1, 125)
        v = p.av_pp_prev_anniv_init()
        assert p.duration_init() == 10
        assert [p.av_pp(s) for s in (0, 1, 9, 10)] == [0.0, v, v, v]
        assert p.av_pp(11) != v and p.check_fund_resid(9) == 0.0
        apl = _row(sec_model, "derived", 7, 50)
        assert apl.apl_bal(4) == apl.apl_bal(1) == apl.apl_bal_init() > 0.0
        assert apl.apl_engaged(4)
        assert apl.apl_bal(5) == ((apl.apl_bal_init() + apl.premium_pp())
                                  * (1.0 + apl.pricing_basis("apl_rate")))
        loan = _row(sec_model, "derived", 8, 241)
        assert loan.duration_init() == 20 and loan.div_rate() > 0.0
        assert [loan.div_credit_pp(s) for s in (0, 1, 19)] == [0.0, 0.0, 0.0]
        assert loan.div_acc_pp(20) == loan.div_acc_pp(1) == loan.div_acc_pp_init() > 0.0
        assert loan.div_credit_pp(20) == loan.div_rate() * loan.av_pp(20) > 0.0
        assert loan.div_acc_pp(21) == ((loan.div_acc_pp_init() + loan.div_credit_pp(20))
                                       * (1.0 + loan.pricing_basis("div_int_rate")))
        switch = _row(sec_model, "derived", 1, 360)
        f = switch.av_pp(35)
        for s in range(30, 35):
            assert switch.check_fund_resid(s) == pytest.approx(0.0, abs=1e-6)
        assert switch.annuity_fund_pp() == f
        assert switch.claims(60, _code(switch, "ANNUITY")) == (
            switch.annuity_amount_pp() * switch.pols_if(60))
        life = _row(sec_model, "derived", 4, 245)
        assert all(life.pols_death(t) == 0.0 for t in range(114))
        assert life.pols_death(114) == life.pols_if(114) - life.pols_if(115) > 0.0
        assert life.duration_mth(115) - life.annuitisation_t() == 12 * life.guar_term_y()
        twin = _row(sec_model, "twin", 9, 0)
        total, surv = 0.0, 1.0
        for j, age in enumerate(range(65, 123)):
            total += max(1.0 if j < 10 else 0.0, surv) / (1.0 + twin.int_rate_payout()) ** j
            surv = surv * (1.0 - twin.mort_rate_at_age("annuity_payout_2007", age))
        assert twin.annuity_due_life_factor() == total
        assert twin.omega_age("annuity_payout_2007") == 122
