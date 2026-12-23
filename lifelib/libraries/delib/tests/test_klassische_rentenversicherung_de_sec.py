"""RV_DE_SEC: the klassische Rentenversicherung in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: what an annuity in payment keeps of what it was granted and what of
today's scale reaches it, the declaration of the policy year under way, the paid-up
conversion ahead and the one behind, the *Rentenbeginn* on either side of the valuation
date, the charge table, which the model point reader reads; and C4, the compiled model
against modelx, on the splice grid, at the contract's extremes and where the caps bind
(DELIB-SEC-PLAN.md §5, §6.3).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, Spliced, cases, close, point, put, raised, reading, s_model, sec_model)
from de_sec_support import _rv_c4_also, compiled_case, compiled_mismatches

SEC = "RV_DE_SEC"
FILE = "model_point_table_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years = proj["omega_age_max"] - proj["issue_age_min"]
    t = 12 * years + data["future_horizon_mth"] + 2
    k = years + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 3), "x": proj["omega_age_max"] + 1}


def _extremes():
    """The longest frames the contract allows: 103 years from issue at 18, on the longest
    *Aufschubzeit* the *Rentenfaktoren* reach, with a paid-up conversion in its last year
    whose test reads every account before it, and on the shortest; each issued at the
    valuation date and 120 months after it."""
    table = CASES.committed()
    late = table.loc[[12]].assign(issue_age=18, aufschub_y=57, prem_term_y=57, pup_year=57,
                                  payout_system="teildynamisch")
    soon = table.loc[[5]].assign(issue_age=18, aufschub_y=42, prem_term_y=42, pup_year=2)
    rows = pd.concat([late, soon, late.assign(duration_mth=-120),
                      soon.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _caps():
    """Points of each kind on inputs that bind every cap: deaths certain from the
    best-estimate loading, a cash-out of every paid-up conversion ahead, a *Stornoabzug*
    that takes the whole of both accounts, so that the § 169 floor is what a surrender is
    paid, and a guaranteed capital above every account."""
    rows = CASES.committed().loc[[1, 7, 13, 15, 17, 18, 20, 21, 23, 25]]
    edits = {"param_table.csv": _item("mort_be_factor", 40.0),
             "charge_table.csv": lambda t: _item("stornoabzug_rate", 1.0, "zillmer_25")(
                 _item("min_annuity_mth", 1e4, "zillmer_25")(t))}
    return rows.assign(guar_capital_pp=1e6), edits


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _item(item, value, charge_id=None):
    """An edit of *param_table.csv*, or of *charge_table.csv* and one charge set, that gives
    ``item`` this value."""
    def edit(table):
        hit = table["item"] == item
        if charge_id is not None:
            hit = hit & (table["charge_id"] == charge_id)
        assert hit.sum() == 1, (item, charge_id)
        return table.assign(value=table["value"].astype(object).where(~hit, value))
    return edit


ACCOUNTS = ("av_pp_init", "av_sur_pp_init", "spread_diff_pp_init", "prem_cum_pp_init",
            "alpha_amort_pp_init", "freq_load_init")
ANNUITY = ("annuity_guar_mth_pp_init", "annuity_sur_level_mth_pp_init",
           "annuity_sur_dyn_mth_pp_init", "pols_annuity_init")
PREMIUM = ("prem_gross_pp", "dynamik_rate", "premium_single_pp", "prem_freq",
           "freq_load_init", "alpha_amort_pp_init")
DEFERMENT = ("pup_year", "prem_term_y", "int_rate_guar", "annuity_rate_guar",
             "guar_capital_pp", "db_incl_surplus", "kapitalwahl_rate", "premium_form",
             "charge_id", "death_benefit_form", "decl_scenario_id", "rf_scenario_id")
NUMBER, ABOVE_0 = "a number, 0 or more", "a number above 0"
YEARS = "a whole number of years, 0 or more"
SOME_YEARS = "a whole number of years, 1 or more"


def _blank(*columns):
    """``{column: None}``: what an extract leaves out."""
    return dict.fromkeys(columns)


# What S sums afresh over every exit so far, in every month: as many additions as the square
# of a frame of 1032 months, and as many reads modelx keeps, seven tenths of the time of a
# sweep of S and nine of its memory.  SummedLess takes the two cells out of the copy of S it
# reads.  T1 compares them on S's own points.  Of each row of the splice, what they assert
# is asserted by test_every_restated_row_accounts_for_its_policies.
SUMMED = frozenset({"check_decrement_closure", "check_decrement_closure_resid"})

CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    edits={"param_table.csv": _item("expense_infl", 0.0)},
    policy_years="k",
    annual=frozenset({"result_cf_annual", "result_pols"}),
    # Branches S's own points leave.  101: a Beitragssumme of 45 premiums at 40 permille, so
    # that the acquisition charge outruns the first year's premium and is met over two.
    # 102: a Rentenbeginn before the § 169 spread is over.  103: a Rentengarantiezeit that
    # outlasts the terminal age.  104: paid up on the larger of two death benefits, with the
    # surplus.  105: half commuted and no guarantee.  106: paid up at the first anniversary,
    # with the spread still running after it.  107: paid up for the last policy year alone,
    # on a single premium.
    variants={101: (8, {"policy_id": "DE-RV-V101", "issue_age": 22, "aufschub_y": 45,
                        "prem_term_y": 45, "pup_year": 0, "charge_id": "zillmer_40",
                        "payout_system": "volldynamisch"}),
              102: (9, {"policy_id": "DE-RV-V102", "aufschub_y": 4, "prem_term_y": 4,
                        "kapitalwahl_rate": 0.0, "rgz_years": 3,
                        "payout_system": "teildynamisch"}),
              103: (10, {"policy_id": "DE-RV-V103", "rgz_years": 60}),
              104: (7, {"policy_id": "DE-RV-V104", "death_benefit_form": "max",
                        "db_incl_surplus": 1, "prem_freq": "monthly"}),
              105: (11, {"policy_id": "DE-RV-V105", "kapitalwahl_rate": 0.5,
                         "rgz_years": 0}),
              106: (3, {"policy_id": "DE-RV-V106", "prem_gross_pp": 20000.0,
                        "pup_year": 2}),
              107: (2, {"policy_id": "DE-RV-V107", "pup_year": 12})},
    splices=((1, 1), (1, 30), (1, 60), (1, 204), (1, 205), (1, 323), (1, 324), (2, 143),
             (4, 264), (4, 276), (5, 420), (6, 299), (7, 107), (7, 108), (8, 23), (11, 295),
             (14, 100), (101, 7), (101, 12), (102, 41), (102, 59), (103, 700), (105, 230),
             (106, 11), (106, 41), (107, 131),
             # the full grid's
             (1, 12), (1, 59), (1, 851), (2, 1), (2, 144), (3, 120), (3, 324), (4, 245),
             (4, 288), (5, 13), (5, 565), (6, 301), (7, 97), (8, 12), (9, 83), (10, 180),
             (10, 181), (12, 11), (12, 240), (13, 119), (13, 120), (14, 240), (101, 540),
             (101, 700), (102, 48), (103, 180), (104, 100), (104, 263), (105, 228),
             (106, 12), (107, 132)),
    futures=((1, 1), (3, 120), (7, 13), (8, 5), (102, 11), (10, 30), (107, 7)),
    full=frozenset({(1, 12), (1, 59), (1, 851), (2, 1), (2, 144), (3, 120), (3, 324),
                    (4, 245), (4, 288), (5, 13), (5, 565), (6, 301), (7, 97), (8, 12),
                    (9, 83), (10, 180), (10, 181), (12, 11), (12, 240), (13, 119),
                    (13, 120), (14, 240), (101, 540), (101, 700), (102, 48), (103, 180),
                    (104, 100), (104, 263), (105, 228), (106, 12), (107, 132),
                    (10, -30), (107, -7)}),
    coded={"pols_if_at": ("BEF_DECR", "BEF_LAPSE", "AFT_DECR"),
           "claims": ("DEATH", "LAPSE", "COMMUTATION")},
    # The first projected policy year, which is history's end; and the amounts of an event
    # behind the valuation date, which RV_DE_S rebuilds from issue and this model does not
    # hold.  Ahead of the event they are S's
    # (test_an_event_still_ahead_is_the_projection_s_own).
    splice_exempt=SUMMED | {"k_start", "pup_value_pp", "pup_cashout", "capital_gross_pp",
                            "val_reserve_pp", "capital_conv_pp", "pols_surv_rb"},
    # What a policy year takes as it opens, and the balances before it, are behind a
    # valuation date inside the year; and its movements at fund level are weighted by the
    # policies in force then, not by those of the anniversary.
    year_exempt=frozenset({
        "prem_pp", "charge_acq_pp", "charge_acq_spread_pp", "charge_prem_pp",
        "charge_admin_pp", "charge_risk_pp", "charge_due_pp", "charge_from_prem_pp",
        "charge_from_av_pp", "prem_to_av_pp", "nar_pp", "db_base_pp",
        "av_pp", "alpha_cum_pp", "prem_cum_pp", "spread_diff_pp", "av_spread_pp",
        "prem_to_av", "int_credited", "bonus_credited", "av", "av_at", "av_release",
        "av_sur", "av_sur_at", "av_sur_release"}),
    # Of the cells at fund level, all but av_at and av_sur_at, which no other cell and no
    # report reads: T2 compares them.
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_if_y", "pols_death", "pols_lapse", "pols_surv_rb", "pols_commutation",
        "pols_annuitization", "pols_annuitized", "pols_annuity_init", "pols_annuity",
        "pols_exit_cum", "premiums", "claims", "annuity_payments", "expenses", "net_cf",
        "liability_cf", "av", "av_sur", "prem_to_av", "int_credited", "bonus_credited",
        "av_release", "av_sur_release", "pup_uplift"}),
    count_columns=("policy_count", "pols_annuity_init"),
    valuation_clock=("inflation_factor",),
    held=(("freq_load_table.csv", lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_pp", (16,)))),),
    # A quarter fewer annuities than a guarantee pays are fewer than the lives.
    moves={"pols_annuity_init": (21, 0.35)},
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_age": (YEARS, (-1,)),
        "issue_year": ("a whole number from 1900 to 2200", (1899, 2201)),
        "aufschub_y": (SOME_YEARS, (0,)),
        "rgz_years": (YEARS, (-1,)),
        "pup_year": ("a whole number, 0 or more", (-1,)),
        "prem_term_y": (SOME_YEARS, (0,)),
        "int_rate_guar": ("a number from 0 to 0.1", (-0.001, 0.1001, 1.0)),
        "annuity_rate_guar": (NUMBER, (-28.0,)),
        "guar_capital_pp": (NUMBER, (-1.0,)),
        "db_incl_surplus": ("0 or 1", (-1, 0.5, 2)),
        "kapitalwahl_rate": ("a number from 0 to 1",
                             (-0.1, math.nextafter(1.0, 2.0), 30.0)),
        "prem_gross_pp": (ABOVE_0, (0.0, -3000.0)),
        "dynamik_rate": ("a number from 0 to 0.2", (-0.05, 0.2001, 5.0)),
        "premium_single_pp": (ABOVE_0, (0.0, -1.0)),
        "freq_load_init": ("a number from 0.5 to 1.5", (0.0, 0.05, 5.0, 105.0)),
        "av_pp_init": ("a number", ()),
        "av_sur_pp_init": ("a number", ()),
        "spread_diff_pp_init": ("a number", ()),
        "prem_cum_pp_init": (ABOVE_0, (0.0, -1.0)),
        "alpha_amort_pp_init": (ABOVE_0, (0.0, -1.0)),
        "annuity_guar_mth_pp_init": (ABOVE_0, (0.0, -1.0)),
        "annuity_sur_level_mth_pp_init": (NUMBER, (-1.0,)),
        "annuity_sur_dyn_mth_pp_init": (NUMBER, (-1.0,)),
        "pols_annuity_init": (NUMBER, (-0.5,)),
    },
    read_on={"prem_term_y": (1, 3), "prem_gross_pp": (1, 15), "dynamik_rate": (3, 16),
             "premium_single_pp": (2, 19), "freq_load_init": (6, 15),
             "av_pp_init": (14, 18), "av_sur_pp_init": (6, 19),
             "spread_diff_pp_init": (15, 20), "prem_cum_pp_init": (6, 18),
             "alpha_amort_pp_init": (14, 15), "annuity_guar_mth_pp_init": (21, 22),
             "annuity_sur_level_mth_pp_init": (21, 22),
             "annuity_sur_dyn_mth_pp_init": (21, 23), "pols_annuity_init": (21, 22)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        *((f"paid up in policy year {year}", put(3, pup_year=year),
           f"{FILE}: pup_year must be 0, or a policy year from 2 to aufschub_y; it is not "
           "at point_id [3]")
          for year in (1, 28)),
        ("in force without an account", put(18, av_pp_init=0.0),
         f"{FILE}: av_pp_init must be other than 0 on a policy in force before its "
         "Rentenbeginn; it is not at point_id [18]"),
        ("a surplus before the first anniversary", put(19, duration_mth=11),
         f"{FILE}: av_sur_pp_init must be 0 before the first anniversary, duration_mth 12; "
         "it is not at point_id [19]"),
        *((f"{column} before the Rentenbeginn", put(20, **{column: 5.0}),
           f"{FILE}: {column} must be 0 before the Rentenbeginn, duration_mth 12 * "
           "aufschub_y; it is not at point_id [20]")
          for column in ANNUITY[:3]),
        ("a level part on a growing annuity", put(23, annuity_sur_level_mth_pp_init=5.0),
         f"{FILE}: annuity_sur_level_mth_pp_init must be 0 where payout_system is "
         "volldynamisch; it is not at point_id [23]"),
        ("growth on a level annuity", put(22, annuity_sur_dyn_mth_pp_init=5.0),
         f"{FILE}: annuity_sur_dyn_mth_pp_init must be 0 where payout_system is konstant; "
         "it is not at point_id [22]"),
        ("growth in the first payout year", put(21, duration_mth=276),
         f"{FILE}: annuity_sur_dyn_mth_pp_init must be 0 through the first payout year, "
         "duration_mth 12 * (aufschub_y + 1) or less; it is not at point_id [21]"),
        ("fewer annuities than lives", put(21, pols_annuity_init=0.29),
         f"{FILE}: pols_annuity_init must be policy_count or more in the "
         "Rentengarantiezeit; it is not at point_id [21]"),
        ("no annuities in the guarantee", put(22, pols_annuity_init=0.0),
         f"{FILE}: pols_annuity_init must be policy_count or more in the "
         "Rentengarantiezeit; it is not at point_id [22]"),
        ("more annuities than lives at the Rentenbeginn", put(22, duration_mth=324),
         f"{FILE}: pols_annuity_init must be policy_count at the Rentenbeginn, "
         "duration_mth 12 * aufschub_y; it is not at point_id [22]"),
        ("annuities past the guarantee", put(23, pols_annuity_init=0.4),
         f"{FILE}: pols_annuity_init must be 0 where no Rentengarantiezeit runs; it is not "
         "at point_id [23]"),
        ("annuities before the Rentenbeginn", put(20, pols_annuity_init=0.5),
         f"{FILE}: pols_annuity_init must be 0 where no Rentengarantiezeit runs; it is not "
         "at point_id [20]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in (*ACCOUNTS, *ANNUITY)),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a blank sex in payment", put(22, sex=None),
         f"{FILE}: sex must be M or F; it is not at point_id [22]"),
        ("a premium form that is neither", put(5, premium_form="flexibel"),
         f"{FILE}: premium_form must be laufend or einmal; it is not at point_id [5]"),
        ("a death benefit that is none", put(5, death_benefit_form="summe"),
         f"{FILE}: death_benefit_form must be prem_refund, deckungskapital or max; it is "
         "not at point_id [5]"),
        ("a payout system that is none", put(23, payout_system="fallend"),
         f"{FILE}: payout_system must be konstant, teildynamisch or volldynamisch; it is "
         "not at point_id [23]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         "freq_load_table.csv has no row for the prem_freq of point_id [5]"),
        ("a charge set with no rows", put(5, charge_id="zillmer_0"),
         "charge_table.csv has no charge set for the charge_id of point_id [5]"),
        ("a Rentenfaktor scenario with no rows", put(5, rf_scenario_id="mid"),
         "rentenfaktor_table.csv has no scenario for the rf_scenario_id of point_id [5]"),
        ("a declaration with no rows", put(5, decl_scenario_id="mid"),
         "decl_rate_table.csv has no scenario for the decl_scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without its improvement", "mort_table.csv",
         lambda t: t.drop(columns="improve"), "mort_table.csv has no improve column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("q_base", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: q_base must be a number from 0 to 1; it is not on line [8]"),
        ("an improvement in per cent", "mort_table.csv", _cell("improve", 1.5, 9),
         "mort_table.csv: improve must be a number from -0.5 to 0.5; it is not on line "
         "[9]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of sex M must run from 18 to 120 without a gap or a "
         "repeat"),
        ("mortality that stops at 100", "mort_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: mort_table.csv has no rate at age 101"),
        ("mortality that starts at 41", "mort_table.csv", lambda t: t[t["age"] > 40],
         "point_id 3: mort_table.csv has no rate at age 40"),
        ("declarations without a year column", "decl_rate_table.csv",
         lambda t: t.drop(columns="calendar_year"),
         "decl_rate_table.csv has no calendar_year column"),
        ("a blank declaration scenario", "decl_rate_table.csv", _cell("scenario_id", None),
         "decl_rate_table.csv: scenario_id must be given; it is not on line [2]"),
        ("half a declaration year", "decl_rate_table.csv",
         _cell("calendar_year", 2005.5, 3),
         "decl_rate_table.csv: calendar_year must be a whole number from 1900 to 2200; it "
         "is not on line [3]"),
        ("a declaration in per cent", "decl_rate_table.csv", _cell("decl_rate", 2.55, 4),
         "decl_rate_table.csv: decl_rate must be a number from 0 to 0.2; it is not on line "
         "[4]"),
        ("a declaration year missing", "decl_rate_table.csv", lambda t: t.drop(index=5),
         "decl_rate_table.csv: the calendar years of scenario base must run without a gap "
         "or a repeat"),
        ("Rentenfaktoren without their column", "rentenfaktor_table.csv",
         lambda t: t.drop(columns="annuity_rate_curr"),
         "rentenfaktor_table.csv has no annuity_rate_curr column"),
        ("a blank Rentenfaktor scenario", "rentenfaktor_table.csv",
         _cell("rf_scenario_id", None),
         "rentenfaktor_table.csv: rf_scenario_id must be given; it is not on line [2]"),
        ("a Rentenfaktor age past 150", "rentenfaktor_table.csv", _cell("age", 151, 3),
         "rentenfaktor_table.csv: age must be a whole number from 0 to 150; it is not on "
         "line [3]"),
        ("a Rentenfaktor of nothing", "rentenfaktor_table.csv",
         _cell("annuity_rate_curr", 0.0, 4),
         "rentenfaktor_table.csv: annuity_rate_curr must be a number above 0; it is not on "
         "line [4]"),
        ("a Rentenfaktor age twice", "rentenfaktor_table.csv",
         lambda t: pd.concat([t, t.head(1)]),
         "rentenfaktor_table.csv: the ages of scenario base must run without a gap or a "
         "repeat"),
        ("Rentenfaktoren that stop at 66", "rentenfaktor_table.csv",
         lambda t: t[t["age"] <= 66],
         "point_id 1: rentenfaktor_table.csv has no factor at age 67"),
        ("Rentenfaktoren that start at 68", "rentenfaktor_table.csv",
         lambda t: t[t["age"] >= 68],
         "point_id 1: rentenfaktor_table.csv has no factor at age 67"),
        ("lapses without their column", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the durations must run from 1 without a gap or a repeat"),
        ("surcharges without their column", "freq_load_table.csv",
         lambda t: t.drop(columns="freq_load"),
         "freq_load_table.csv has no freq_load column"),
        ("a Zahlweise twice", "freq_load_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_load_table.csv: prem_freq must appear once; it does not at prem_freq "
         "['annual']"),
        ("a surcharge without its 1", "freq_load_table.csv", _cell("freq_load", 0.05),
         "freq_load_table.csv: freq_load must be a number from 0.5 to 1.5; it is not at "
         "prem_freq ['annual']"),
        ("assumptions without their column", "param_table.csv",
         lambda t: t.drop(columns="value"), "param_table.csv has no value column"),
        ("no terminal age", "param_table.csv", lambda t: t[t["item"] != "omega_age"],
         "param_table.csv: omega_age must be given once, not 0 times"),
        ("an assumption twice", "param_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "param_table.csv: expense_acq_pp must be given once, not 2 times"),
        *((f"{item} of {value}", "param_table.csv", _item(item, value),
           f"param_table.csv: {item} must be {rule}, not {value}")
          for item, value, rule in (
              ("expense_acq_pp", -1.0, NUMBER), ("expense_maint_pp", "x", NUMBER),
              ("expense_annuity_pp", float("inf"), NUMBER),
              ("expense_claim_pp", -120.0, NUMBER),
              ("expense_infl", 2.0, "a number from -1 to 1"),
              ("mort_be_factor", -1.15, NUMBER),
              ("mort_base_year", 2005.5, "a whole number from 1900 to 2200"),
              ("omega_age", 120.5, "a whole number, 1 or more"),
              ("val_reserve_rate", 1.5, "a number from 0 to 1"),
              ("sur_ann_rate", 12.0, "a number from 0 to 1"),
              ("sur_ann_growth", 1.5, "a number from 0 to 1"),
              ("sur_ann_theta", -0.5, "a number from 0 to 1"),
              ("roll_fwd_tol", -1e-09, "a number from 0 to 1"))),
    ),
    not_issued=(
        ("a life under 18", 8, {"issue_age": 17},
         "issue_age 17 is below issue_age_min, 18"),
        ("a Rentenbeginn at the terminal age", 13, {"issue_age": 111},
         "the Rentenbeginn falls at age 121, not before omega_age, 121"),
        ("in force past the terminal age", 23, {"duration_mth": 828},
         "duration_mth 828 is at or past the terminal age, policy month 828"),
    ),
    # New business; in force at an anniversary; a Beitragsfreistellung ahead, and one
    # behind; an annuity inside its guarantee, and one past it; and a single premium still
    # to come.
    sampled=(1, 6, 17, 18, 21, 23, 24),
    unread=(
        ("the opening columns of new business", 3, {}, _blank(*ACCOUNTS, *ANNUITY)),
        ("the annuity before the Rentenbeginn", 15, {},
         _blank(*ANNUITY, "premium_single_pp")),
        ("the premiums paid where the account is the benefit", 16, {},
         _blank("prem_cum_pp_init")),
        ("the premium of a policy paid up", 18, {}, _blank(*PREMIUM, "prem_term_y")),
        ("the premium past the paying term", 14, {"prem_term_y": 8}, _blank(*PREMIUM)),
        ("a paying term on a single premium", 19, {},
         _blank("prem_term_y", *(c for c in PREMIUM if c != "premium_single_pp"))),
        ("a Zahlweise in force", 6, {}, _blank("prem_freq")),
        ("the Aufschubzeit and the surplus of a level annuity on its anniversary", 22,
         {"duration_mth": 372},
         _blank(*DEFERMENT, *ACCOUNTS, *PREMIUM, "annuity_sur_level_mth_pp_init",
                "annuity_sur_dyn_mth_pp_init")),
        ("the level part of a growing annuity inside a policy year", 23,
         {"duration_mth": 425},
         _blank(*DEFERMENT, *ACCOUNTS, *PREMIUM, "annuity_sur_level_mth_pp_init",
                "pols_annuity_init")),
        ("the growth of a first payout year", 21,
         {"duration_mth": 270, "annuity_sur_dyn_mth_pp_init": 0.0},
         _blank("annuity_sur_dyn_mth_pp_init")),
    ),
    past="the terminal age",
    text_columns=("policy_id", "sex", "premium_form", "prem_freq", "charge_id",
                  "death_benefit_form", "decl_scenario_id", "rf_scenario_id",
                  "payout_system"),
    sizes=_sizes,
    extremes=_extremes,
    stale=None,
)


class SummedLess(Spliced):
    """The splice on a copy of S without :data:`SUMMED`, holding one SEC row at a time.

    The frames of this product run to 1032 months, and its splice to some sixty rows.
    """

    def sec_table(self, derived, future=()):
        """The base's, the first of whose calls precedes every projection of S."""
        for name in SUMMED & set(self.s.Projection.cells):
            delattr(self.s.Projection, name)
        return super().sec_table(derived, future)

    def s_point(self, point_id):
        """The base's, and the accounts inside a policy year at the timings no report
        reads."""
        if point_id not in self._swept:
            proj = projection(self.s, point_id)
            for k in range(proj.k_start(), proj.proj_len_y()):
                for cell in ("av_pp_at", "av_sur_pp_at", "av_at", "av_sur_at"):
                    for timing in ("AFT_PREM", "AFT_INT"):
                        proj.cells[cell](k, timing)
                for cell in ("spread_diff_pp_at", "av_spread_pp_at"):
                    proj.cells[cell](k, "AFT_INT")
        return super().s_point(point_id)

    def row(self, kind, s_point, month):
        """The base's, after letting go of the row before it."""
        for key in list(getattr(self, "_held", ())):
            del self.sec.Projection[key]
        label = self.label(kind, s_point, month)
        self._held = [list(self.table.index).index(label)]
        return super().row(kind, s_point, month)


@pytest.fixture(scope="module")
def spliced(cases, tmp_path_factory):  # noqa: F811 -- the fixture of the module's name
    """S and SEC on the splice's inputs (:class:`SummedLess`)."""
    pair = SummedLess(cases, tmp_path_factory.mktemp("spliced"))
    yield pair
    pair.close()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# What a policy in force brings, and what of today reaches it


def test_every_restated_row_accounts_for_its_policies(spliced):
    """On every row of the splice, opened part-way through a policy year, past a
    *Beitragsfreistellung* or in payment, the policies carried in are the exits of every
    month: what T2 leaves unread on S (:data:`SUMMED`)."""
    for key, label in enumerate(spliced.table.index):
        p = projection(spliced.sec, key)
        assert p.check_decrement_closure() is True, label
        assert p.pols_exit_cum(p.proj_len() - 1) == pytest.approx(
            p.policy_count(), rel=1e-12), label
        del p, spliced.sec.Projection[key]


def test_an_event_still_ahead_is_the_projection_s_own(spliced):
    """The conversion of a *Rentenbeginn* ahead, and the paid-up value of a
    *Beitragsfreistellung* ahead, are S's; of one behind the valuation date nothing is
    rebuilt.

    ``splice_exempt`` leaves these cells out of T2, because on a row past the event S still
    rebuilds it from issue.
    """
    conversion = ("capital_gross_pp", "val_reserve_pp", "capital_conv_pp", "pols_surv_rb")
    ahead = behind = freed = settled = 0
    for key, label in enumerate(spliced.table.index):
        s = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]])
        p = projection(spliced.sec, key)
        if p.in_payment():
            behind += 1
            assert all(p.cells[name]() == 0.0 for name in conversion), label
            assert p.annuity_guar_mth_pp() == p.annuity_guar_mth_pp_init() > 0.0, label
        else:
            ahead += 1
            for name in conversion:
                assert close(p.cells[name](), s.cells[name]()), (label, name)
        if p.pup_ahead():
            freed += 1
            assert close(p.pup_value_pp(), s.pup_value_pp()) and p.pup_value_pp() > 0.0
            assert p.pup_cashout() is s.pup_cashout()
        else:
            settled += p.pup_year() > 0
            assert p.pup_value_pp() == 0.0 and p.pup_cashout() is False, label
        del p, spliced.sec.Projection[key]
    assert min(ahead, behind, freed, settled) >= 3, (ahead, behind, freed, settled)


def test_an_annuity_in_payment_keeps_what_it_was_granted(tmp_path):
    """What has been granted is the policy's, what is declared next is today's: by each of
    the three systems, on a granted surplus that is not today's scale's.

    Every point is given a guaranteed annuity of 200.00 a month.  Today's scale is 12 % of
    it level, growth of 1.5 % a year, and the half of each on the *teildynamische Rente*.
    Point 21 is 295 months old, seven into its policy year: it draws the level part of
    20.00 and the growth of 5.00 it is given to month 4, and from month 5 the level part of
    today, 12.00, and the growth it had, grown with the guaranteed annuity by 0.75 %.  Point
    22, 378 months old, draws its 30.00 to month 5 and today's 24.00 from month 6.  For
    point 23 the valuation date is an anniversary, so its 40.00 has grown by 1.5 % in month
    0; seven months earlier the same annuity grows in month 7.
    """
    table = put(21, annuity_guar_mth_pp_init=200.0, annuity_sur_level_mth_pp_init=20.0,
                annuity_sur_dyn_mth_pp_init=5.0)(CASES.committed())
    table = put(22, annuity_guar_mth_pp_init=200.0,
                annuity_sur_level_mth_pp_init=30.0)(table)
    table = put(23, annuity_guar_mth_pp_init=200.0,
                annuity_sur_dyn_mth_pp_init=40.0)(table)
    earlier = put(23, duration_mth=425)(table)
    steps = {21: ((0, 225.0), (4, 225.0), (5, 218.5375), (16, 218.5375),
                  (17, 220.08653125)),
             22: ((0, 230.0), (5, 230.0), (6, 224.0), (593, 224.0)),
             23: ((0, 243.6), (11, 243.6), (12, 247.254))}
    with reading(CASES.inputs(tmp_path / "in", table), "granted") as model:
        for label, amounts in steps.items():
            p = point(model, label)
            for t, amount in amounts:
                assert p.annuity_pp(t) == pytest.approx(amount, rel=1e-14), (label, t)
                assert p.annuity_payments(t) == p.annuity_pp(t) * p.pols_annuity(t)
        p = point(model, 21)
        assert p.annuity_sur_level_mth_pp(25) == pytest.approx(12.0, rel=1e-14)
        assert p.annuity_sur_dyn_mth_pp(25) == pytest.approx(6.5375, rel=1e-14)
    with reading(CASES.inputs(tmp_path / "earlier", earlier), "granted") as model:
        p = point(model, 23)
        assert [p.annuity_pp(t) for t in (0, 6, 7, 18, 19)] == pytest.approx(
            [240.0, 240.0, 243.6, 243.6, 247.254], rel=1e-14)


def test_the_guarantee_is_paid_on_where_the_annuitant_has_died(tmp_path):
    """An extract holds annuities whose annuitant is dead and whose *Rentengarantiezeit*
    runs on: no policy in force, and an annuity to pay until it ends.

    Point 21's guarantee ends at policy month 384, month 89 of the frame.
    """
    rows = put(21, policy_count=0.0, pols_annuity_init=1.0)(CASES.committed().loc[[21]])
    with reading(CASES.inputs(tmp_path, rows), "dead") as model:
        p = point(model, 21)
        df = p.result_cf()
        assert (df["pols_if"] == 0.0).all()
        assert (df["pols_annuity"] == [1.0] * 89 + [0.0] * (len(df) - 89)).all()
        assert df["annuity_payments"].iloc[88] == p.annuity_pp(88) > 200.0
        assert (df["expenses"].iloc[:89] > 0.0).all()
        assert (df.iloc[89:] == 0.0).all().all()
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


def test_today_s_payout_basis_reaches_a_policy_where_it_still_can(tmp_path, sec_model):
    """Today's *Rentenfaktoren* strike a conversion still ahead, where they beat the
    guaranteed one, and move no annuity in payment; today's surplus scale moves an annuity
    in payment from its next anniversary."""
    richer = {"rentenfaktor_table.csv":
              lambda t: t.assign(annuity_rate_curr=1.1 * t["annuity_rate_curr"])}
    with reading(CASES.inputs(tmp_path / "f", edits=richer), "factor") as model:
        for label in (21, 22, 23):
            assert point(model, label).result_cf().equals(
                point(sec_model, label).result_cf()), label
        for label in (1, 6, 14, 15, 17, 18, 19, 20):
            now, was = point(model, label), point(sec_model, label)
            t = was.rb_mth() - was.duration_mth_init()
            factor = max(was.annuity_rate_guar(), 1.1 * was.annuity_rate_curr())
            assert factor > was.annuity_rate_appl(), label
            assert now.annuity_payments(t) == pytest.approx(
                was.annuity_payments(t) * factor / was.annuity_rate_appl(), rel=1e-12)
            assert (now.result_cf().iloc[:t] == was.result_cf().iloc[:t]).all().all()
    scale = {"param_table.csv": lambda t: _item("sur_ann_growth", 0.0)(
        _item("sur_ann_rate", 0.0)(t))}
    with reading(CASES.inputs(tmp_path / "s", edits=scale), "scale") as model:
        for label, first in ((21, 5), (22, 6), (23, 0)):
            now, was = point(model, label), point(sec_model, label)
            row = CASES.committed().loc[label]
            for t in range(30):
                want = (was.annuity_pp(t) if t < first
                        else row["annuity_guar_mth_pp_init"]
                        + row["annuity_sur_dyn_mth_pp_init"])
                assert now.annuity_pp(t) == pytest.approx(want, rel=1e-14), (label, t)


def test_a_declaration_reaches_a_policy_at_its_next_anniversary(tmp_path, sec_model):
    """The declared rate is read at the calendar year a policy year began in, so a cut from
    2035 on leaves the credit of the year begun in 2034, and takes the interest surplus of
    every year after it.

    Point 16, issued in 2026, is 101 months old, in its ninth policy year, begun in 2034.
    """
    cut = {"decl_rate_table.csv": lambda t: t.assign(
        decl_rate=t["decl_rate"].where(t["calendar_year"] < 2035, 0.0))}
    with reading(CASES.inputs(tmp_path, edits=cut), "cut") as model:
        now, was = point(model, 16), point(sec_model, 16)
        assert was.k_start() == 8
        assert [was.calendar_year(t) for t in (0, 6, 7)] == [2034, 2034, 2035]
        assert now.bonus_credited_pp(8) == was.bonus_credited_pp(8) > 0.0
        assert now.av_sur_pp(9) == was.av_sur_pp(9) == now.av_sur_pp(20)
        assert now.bonus_credited_pp(9) == 0.0 < was.bonus_credited_pp(9)
        assert now.result_cf().iloc[:7].equals(was.result_cf().iloc[:7])


def test_a_new_surcharge_moves_no_cash_flow_of_a_policy_in_force(tmp_path, sec_model):
    """*freq_load_table.csv* prices new business: a policy in force keeps the multiplier its
    premium was written with, in every flow."""
    dearer = {"freq_load_table.csv": lambda t: t.assign(freq_load=t["freq_load"] + 0.1)}
    with reading(CASES.inputs(tmp_path, edits=dearer), "dearer") as model:
        for label, row in CASES.committed().iterrows():
            now, was = (point(m, label).result_cf() for m in (model, sec_model))
            keeps = row["duration_mth"] > 0 or row["premium_form"] == "einmal"
            assert now.equals(was) is keeps, label


def test_a_conversion_behind_the_valuation_date_is_not_tested_again(tmp_path):
    """§ 165 VVG tests the *Mindestversicherungsleistung* when a contract is made premium
    free: a higher minimum of today cashes out point 17, eight months before it, whole at
    the end of that policy year, and not point 18, four years after."""
    dear = {"charge_table.csv": _item("min_annuity_mth", 1000.0, "zillmer_25")}
    with reading(CASES.inputs(tmp_path, edits=dear), "minimum") as model:
        p = point(model, 17)
        assert p.pup_ahead() and p.pup_cashout() and p.lapse_rate(0) == 1.0
        assert [p.lapse_rate_mth(t) for t in (0, 6, 7)] == [0.0, 0.0, 1.0]
        assert p.pols_if(7) > 0.0 == p.pols_if(8)
        assert p.claims(7, p.LAPSE) == pytest.approx(p.cv_pp(8) * p.pols_lapse(7))
        q = point(model, 18)
        assert not q.pup_ahead() and not q.pup_cashout() and q.pols_if(8) > 0.0
        assert q.paid_up(q.k_start()) and q.premiums(6) == 0.0


def test_the_columns_of_a_year_under_way_hold_its_premium(sec_model):
    """Point 15 is thirty months old: its third annual premium and that year's charges are
    behind it, in the columns, and the next premium falls at month 6.

    Its *Deckungskapital* then has the guaranteed interest of the whole year added, and is
    what a surrender is paid on: at the end of the third year the § 169 floor.
    """
    p, row = point(sec_model, 15), CASES.committed().loc[15]
    assert (p.k_start(), p.is_opening_year_y(2), p.is_opening_year_y(3)) == (2, True, False)
    assert p.prem_pp(2) == p.charge_due_pp(2) == p.charge_acq_spread_pp(2) == 0.0
    assert [t for t in range(20) if p.premiums(t) > 0.0] == [6, 18]
    assert p.premiums(6) == pytest.approx(1800.0 * 1.05 * p.pols_if(6), rel=1e-14)
    assert row["prem_cum_pp_init"] == pytest.approx(3 * 1800.0 * 1.05, rel=1e-14)
    assert p.db_pp(2) == row["prem_cum_pp_init"]
    assert p.av_pp_at(2, p.AFT_PREM) == row["av_pp_init"]
    assert p.av_pp(3) == pytest.approx(1.01 * row["av_pp_init"], rel=1e-14)
    assert p.cv_pp(2) == pytest.approx(
        1.01 * (row["av_pp_init"] + row["spread_diff_pp_init"]), rel=1e-14)


# ---------------------------------------------------------------------------
# The reports, and the cells no report prints


def test_the_annual_reports_open_on_the_year_under_way(sec_model, s_model):
    """A policy in force opens both reports of policy years on the one under way: its row
    holds the rest of that year, and every row after it is S's.

    T1 compares both reports on S's own points; T2 leaves them out of its rows, whose first
    year may be part of one, and whose expenses inflate from another date than S's.
    """
    inflated = ["expenses", "liability_cf", "net_cf"]
    rows = CASES.of_kind("derived")
    ids = s_model.Data.model_point_table()["policy_id"]
    for label, row in rows.iterrows():
        p, k0 = point(sec_model, label), row["duration_mth"] // 12
        s = projection(s_model, ids.index[ids == row["source_policy_id"]][0])
        have, want = p.result_pols(), s.result_pols()
        assert have.index[0] == k0 + 1 and have.index[-1] == want.index[-1], label
        cash, s_cash = p.result_cf_annual(), s.result_cf_annual()
        assert cash.index.equals(have.index), label
        if row["duration_mth"] % 12:
            first, months = have.iloc[0], 12 - row["duration_mth"] % 12
            assert first["prem_pp"] == first["charge_due_pp"] == 0.0, label
            assert first["av_pp"] == p.av_pp_init(), label
            assert cash.iloc[0]["annuity_payments"] == pytest.approx(
                p.result_cf()["annuity_payments"].iloc[:months].sum(), rel=1e-12), label
            have, cash = have.iloc[1:], cash.iloc[1:]
        pd.testing.assert_frame_equal(have, want.loc[have.index], rtol=1e-9)
        pd.testing.assert_frame_equal(cash.drop(columns=inflated),
                                      s_cash.loc[cash.index].drop(columns=inflated),
                                      rtol=1e-9)
    assert len(rows) == 9


def test_the_statement_s_residual_is_that_of_the_report_s_row(sec_model):
    """``check_net_cf_resid`` is formed from cells, where ``RV_DE_S`` reads ``result_cf``'s
    row: the two agree on every row."""
    outgo = ["claims_death", "claims_lapse", "claims_commutation", "annuity_payments",
             "expenses"]
    for label in (1, 21):
        p = point(sec_model, label)
        df = p.result_cf()
        resid = df["net_cf"] - (df["premiums"] - df[outgo].sum(axis=1))
        cells = [p.check_net_cf_resid(t) for t in df.index]
        assert abs(resid - cells).max() < 1e-9, label
        assert (df["liability_cf"] == -df["net_cf"]).all()


def test_the_opening_balances_are_the_accounts_before_the_premium(sec_model):
    """``BEF_PREM`` is the balance a policy year opens on, the cell of the account itself,
    and ``AFT_PREM`` that of the accounts no premium reaches."""
    for label in (3, 7, 17):
        p = point(sec_model, label)
        for k in range(p.k_start(), 30):
            assert p.av_pp_at(k, p.BEF_PREM) == p.av_pp(k)
            assert p.av_at(k, p.BEF_PREM) == p.av(k)
            assert p.av_sur_at(k, p.AFT_PREM) == p.av_sur_at(k, p.BEF_PREM) == p.av_sur(k)
            assert p.av_sur_pp_at(k, p.BEF_PREM) == p.av_sur_pp(k)
            assert (p.spread_diff_pp_at(k, p.AFT_PREM) == p.spread_diff_pp_at(k, p.BEF_PREM)
                    == p.spread_diff_pp(k))
            assert p.av_spread_pp_at(k, p.BEF_PREM) == p.av_spread_pp(k)


# ---------------------------------------------------------------------------
# The tables the model point reader and the frame read


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="value"), "charge_table.csv has no value column"),
    (_cell("charge_id", None, 3),
     "charge_table.csv: charge_id must be given; it is not on line [3]"),
    (lambda t: t[t["item"] != "gamma_rate"],
     "charge_table.csv: gamma_rate must be given once; it is not for charge_id "
     "['zillmer_25', 'zillmer_40']"),
    (lambda t: pd.concat([t, t.head(1)]),
     "charge_table.csv: alpha_rate must be given once; it is not for charge_id "
     "['zillmer_25']"),
    *((_item(item, value, "zillmer_25"), f"charge_table.csv: {item} must be {rule}; it is "
                                         "not on line")
      for item, value, rule in (
          ("alpha_rate", 25.0, "a number from 0 to 1"),
          ("alpha_spread_years", 0.0, SOME_YEARS), ("alpha_spread_years", 2.5, SOME_YEARS),
          ("beta_rate", 4.0, "a number from 0 to 1"),
          ("gamma_rate", -0.002, "a number from 0 to 1"),
          ("gamma_pup_rate", "x", "a number from 0 to 1"),
          ("stornoabzug_rate", math.nextafter(1.0, 2.0), "a number from 0 to 1"),
          ("min_annuity_mth", -30.0, NUMBER), ("min_annuity_mth", float("inf"), NUMBER))),
])
def test_a_charge_table_no_tariff_can_be_read_from_is_refused(tmp_path, edit, message):
    """The model point reader reads the charge sets, to know whose premium is still to be
    met by a charge, so what it refuses of them is refused before any point is projected."""
    folder = CASES.inputs(tmp_path, edits={"charge_table.csv": edit})
    with reading(folder, "charges") as model:
        text = raised(model.Data.model_point_table)
        assert text.startswith(f"ValueError: {message}"), text


def test_where_the_caps_bind_every_check_still_holds(tmp_path):
    """On :func:`_caps`: each cap is met, and no identity breaks on it."""
    rows, edits = _caps()
    with reading(CASES.inputs(tmp_path, rows, edits), "caps") as model:
        p, q, r = (point(model, label) for label in (1, 17, 20))
        assert p.mort_rate(p.proj_len() - 13) == 1.0 > p.mort_rate(0)
        assert q.pup_cashout() and q.lapse_rate(0) == 1.0
        assert p.cv_pp(16) == p.cv_floor_pp(16) > p.cv_tariff_pp(16) == 0.0
        assert r.capital_conv_pp() == 1e6 > r.capital_gross_pp()
        for label in rows.index:
            p = point(model, label)
            failed = [name for name in p.cells if name.startswith("check_")
                      and not name.endswith("_resid") and p.cells[name]() is not True]
            assert not failed, (label, failed)


def test_the_terminal_age_is_the_table_s_last_and_no_higher(tmp_path):
    """A terminal age past the bound the caches are sized from is refused, and one below the
    death table's last age leaves annuitants alive at the end, which
    ``check_decrement_closure`` fails and no other check does."""
    for age in (122, 100):
        edits = {"param_table.csv": _item("omega_age", float(age))}
        with reading(CASES.inputs(tmp_path / str(age), edits=edits), "omega") as model:
            p = point(model, 1)
            if age == 122:
                assert raised(p.proj_len) == ("ValueError: point_id 1: omega_age 122 is "
                                              "above omega_age_max, 121")
                continue
            assert p.proj_len() == 12 * 50 and p.pols_if(p.proj_len()) > 0.01
            failed = [name for name in p.cells if name.startswith("check_")
                      and not name.endswith("_resid") and p.cells[name]() is not True]
            assert failed == ["check_decrement_closure"]


def test_each_item_is_read_by_the_code_of_its_name(sec_model):
    """The codes that index ``Data.param_array`` are named as the items of *param_table.csv*
    they select."""
    p, table = sec_model.Projection, sec_model.Data.param_table()
    items = {name: value for name, value in p.refs.items()
             if name.isupper() and name.lower() in table.index}
    array = sec_model.Data.param_array()
    assert sorted(items.values()) == list(range(len(array)))
    for name, code in items.items():
        assert array[code] == table.at[name.lower(), "value"], name


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_rv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_rv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound (:func:`_caps`)."""
    build = sec_build(SEC)
    rows, edits = _caps()
    folder = compiled_case(build, tmp_path / "caps", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_rv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: RV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: RV_DE_SEC
