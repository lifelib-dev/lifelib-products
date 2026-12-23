"""Basis_DE_SEC: the Basisrente in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the opening state against a projection from issue written here from the
notes; the policy year that closes less than a month after the valuation date, and the
instalments still due in one under way; one contract given as two points; the bounds an
older book widens, and how far an amount may lie from the model's own; what no cash flow
reads, handed on as given; the policy year under way; today's declaration, and the unit
costs, on the valuation clock; *Rentenbeginn* on the valuation date and either side of it;
what of today reaches a policy in force, input by input; the *Rentengarantiezeit* of an
annuity in payment; what ``Basis_DE_S`` leaves out of a point in force; each check on the
faults it is for; the caps; and C4, the compiled model against modelx, on the splice grid,
at the contract's extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.6).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math
import re

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import (
    _basis_c4_also, compiled_case, compiled_mismatches, frame_mismatches, temp_inputs)

SEC = "Basis_DE_SEC"
FILE = "model_point_table_sec.csv"
SURPLUS, CHARGES, BEHAVIOUR = ("surplus_table.csv", "charge_table.csv",
                               "behaviour_table.csv")


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years = proj["omega_age_max"] - proj["entry_age_min"] + 1
    t, y = 12 * years + data["future_horizon_mth"] + 2, years + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "y": y, ("y", "timing"): (y, 3)}


def _young(rates):
    """The mortality table, which starts at 20, from the youngest age the contract takes."""
    first = rates.head(1)
    return pd.concat([first.assign(age=18), first.assign(age=19), rates], ignore_index=True)


def _late(factors):
    """The *Rentenfaktoren*, which stop at 75, with one at the last age of mortality."""
    return pd.concat([factors, factors[factors["age"] == 75].assign(age=121)],
                     ignore_index=True)


def _extremes():
    """The longest frames the contract allows: from 18 through 121, on an *Aufschubzeit*
    that runs to the last age and on one that ends at 60, with both options; each issued at
    the valuation date and 120 months after it."""
    table = CASES.committed()
    late = table.loc[[12]].assign(entry_age=18, ret_age=121)
    soon = table.loc[[3]].assign(entry_age=18, ret_age=60, guarantee_period_y=20)
    rows = pd.concat([late, soon, late.assign(duration_mth=-120),
                      soon.assign(duration_mth=-120)])
    return (rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")),
            {"mort_table.csv": _young, "rentenfaktor_table.csv": _late})


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven(rates):
    """The surplus path of the splice: no two valuation years alike, so that a rate read a
    year early or late shows; declared in some years below every guarantee; and at an end in
    year 60, whose rates the later years take."""
    rates = rates[rates["t"] <= 60]
    return rates.assign(decl_rate=0.004 + 0.0017 * ((7 * rates["t"]) % 23),
                        ann_bonus_rate=0.002 + 0.0009 * ((5 * rates["t"]) % 19))


def _uneven_behaviour(rates):
    """The behaviour of the splice: no two policy years alike, and an end in year 30."""
    rates = rates[rates["dur"] <= 30]
    return rates.assign(bf_rate=0.01 + 0.004 * ((5 * rates["dur"]) % 11),
                        zuz_take_up=0.5 + 0.03 * ((3 * rates["dur"]) % 13))


def _level_costs(charges):
    """The tariffs with unit costs that do not inflate, whose two clocks part on a policy in
    force (D7); and the older one, which S's points in force are on, without the renewal
    commission S leaves out of their first month
    (:func:`test_the_first_month_of_a_policy_in_force_pays_its_renewal_commission`)."""
    renewal = charges["comm_renew_rate"].where(charges["tariff_id"] != "de_basis_zill40",
                                               0.0)
    return charges.assign(expense_infl=0.0, comm_renew_rate=renewal)


def _moved(rates, scenario, years):
    """``scenario`` as a policy finds it ``years`` valuation years after S's first, or,
    below 0, that many before it: row ``v`` is S's row ``v + years``, held at the path's
    ends as S holds it.

    A row restated from S's month ``d`` has ``d // 12`` whole years of the path behind it.
    One issued ``k`` months later is credited its first policy year in month ``k + 11``, of
    valuation year ``ceil(k / 12)``, where S reads row 0: ``-k // 12`` is less by that
    ceiling.
    """
    was = rates[rates["scenario_id"] == scenario].set_index("t").sort_index()
    last = int(was.index.max())
    now = range(last + max(-years, 0) + 1)
    rows = was.loc[[min(max(v + years, 0), last) for v in now]].reset_index(drop=True)
    return rows.assign(scenario_id=f"{scenario}{years:+d}", t=list(now))


def _own_paths(table):
    """The splice's table and surplus paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads its path by the year counted from its own month 0 and this model by the year
    counted from the valuation date, so a row restated in force and one issued later each
    read S's path moved by their ``source_mth``: :func:`_moved`.
    """
    years = table["source_mth"] // 12
    ids = [scenario if move == 0 else f"{scenario}{move:+d}"
           for scenario, move in zip(table["surplus_scenario_id"], years)]
    moves = sorted({(scenario, int(move)) for scenario, move
                    in zip(table["surplus_scenario_id"], years) if move != 0})
    def paths(rates):
        rates = _uneven(rates)
        return pd.concat([rates, *(_moved(rates, *move) for move in moves)],
                         ignore_index=True)
    return table.assign(surplus_scenario_id=ids), {SURPLUS: paths}


# ---------------------------------------------------------------------------
# What the tests every SEC model takes need to know of this one

NUMBER, ABOVE_0 = "a number, 0 or more", "a number above 0"
SHARE, YEARS = "a number from 0 to 1", "a whole number of years, 0 or more"
PAST_1 = math.nextafter(1.0, 2.0)
ACCOUNTS = ("av_pp_init", "av_pu_pp_init")
PAYMENT = ("ann_pp_init", "pols_gtd_init")
WRITTEN = ("beitragssumme_pp_init", "prem_freq_load_init", "rf_option_factor_init")
STATE = ("pols_paidup_init", *ACCOUNTS, *PAYMENT, *WRITTEN)
PREMIUM = ("prem_base_pp", "prem_mode", "prem_dyn_rate", "zuzahlung_pp",
           "zuzahlung_end_dur", "buz_prem_share", "prem_freq_load_init")
UP_TO_67 = [1, 2, 3, 4, 5, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 20, 21, 23, 24]


def _blank(*columns):
    """``{column: None}``: what an extract leaves out."""
    return dict.fromkeys(columns)


FULL = frozenset({
    (1, 1), (1, 12), (1, 923), (2, 383), (2, 700), (3, 227), (3, 229), (4, 179), (4, 180),
    (4, 298), (5, 60), (5, 107), (5, 108), (6, 1), (6, 35), (7, 203), (7, 204), (8, 12),
    (8, 647), (9, 5), (9, 863), (10, 444), (10, 445), (11, 299), (11, 300), (12, 60),
    (12, 419), (12, 420), (13, 251), (13, 600), (101, 12), (101, 155), (102, 48),
    (102, 107), (103, 204), (103, 443), (104, 24), (104, 35), (105, 36), (105, 37),
    (2, -40), (12, -11), (104, -12)})

CASES = Cases(
    sec=SEC,
    edits={SURPLUS: _uneven, BEHAVIOUR: _uneven_behaviour, CHARGES: _level_costs},
    sec_inputs=_own_paths,
    policy_years="k",
    # A year's row totals what is left of the year under way, and S numbers its years from
    # its own month 0.
    annual=frozenset({"result_cf_annual", "result_pols"}),
    # Branches S's own points leave.  101: in force with both options and a Zuzahlung.
    # 102: an Einmalbeitrag with the survivor's rider and Zuzahlungen of its own.  103: all
    # paid up, with both options.  104: a Rentenbeginn inside the Zillmerung's five years.
    # 105: in force with three of the five instalments still to come.
    variants={101: (6, {"policy_id": "DE-BAS-V101", "surv_annuity_rate": 0.6,
                        "guarantee_period_y": 10, "zuzahlung_pp": 2500.0,
                        "zuzahlung_end_dur": 19}),
              102: (5, {"policy_id": "DE-BAS-V102", "surv_annuity_rate": 0.6,
                        "zuzahlung_pp": 3000.0, "zuzahlung_end_dur": 4}),
              103: (7, {"policy_id": "DE-BAS-V103", "surv_annuity_rate": 0.6,
                        "guarantee_period_y": 20}),
              104: (4, {"policy_id": "DE-BAS-V104", "entry_age": 64,
                        "surv_annuity_rate": 0.6}),
              105: (6, {"policy_id": "DE-BAS-V105", "conclusion_year": 2024,
                        "duration_init": 2, "ret_age": 67, "av_pp_init": 4200.0})},
    splices=((1, 11), (1, 59), (1, 60), (1, 125), (1, 263), (1, 264), (1, 265), (2, 12),
             (3, 100), (3, 228), (4, 181), (4, 250), (4, 299), (4, 300), (5, 30), (6, 13),
             (6, 36), (7, 100), (8, 7), (9, 500), (11, 250), (12, 300), (101, 11),
             (101, 100), (102, 20), (103, 50), (103, 300), (104, 18), (104, 36), (105, 5),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((1, 1), (4, 7), (5, 13), (3, 120), (102, 3),
             *sorted((p, -k) for p, k in FULL if k < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_FREEZE"),
           "claims": ("DEATH", "ANNUITY", "SURVIVOR")},
    # S counts these from its own month 0, or prices a conversion a policy in payment has
    # behind it: test_every_date_and_a_conversion_ahead_are_s_s compares them.
    splice_exempt=frozenset({"proj_len_y", "ret_y", "proj_year", "rentenfaktor_curr",
                             "rentenfaktor_applied", "fund_at_conv"}),
    # What a policy year takes as it opens, and the balances before it, are behind a
    # valuation date inside the year; and the funds of the year are weighted by the policies
    # in force then, not by those of the anniversary.
    # test_the_policy_year_under_way_has_had_its_contribution_and_its_charges holds both.
    year_exempt=frozenset({
        "prem_pp", "prem_total_pp", "zuz_pp", "alpha_amort_pp", "alpha_zuz_pp",
        "unit_cost_pp", "prem_to_av_pp", "av_pp", "av_pp_at", "av_pu_at", "av_at", "av"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_gtd_init", "pols_new_biz", "pols_if",
        "pols_if_at", "pols_paying", "pols_paidup", "pols_death", "pols_death_paying",
        "pols_death_paidup", "pols_freeze", "pols_gtd", "premiums", "zuzahlungen", "claims",
        "expenses", "commissions", "net_cf", "liability_cf", "av_pu_at", "av_at", "av",
        "fund_at_conv"}),
    count_columns=("policy_count", "pols_gtd_init"),
    valuation_clock=("proj_year", "inflation_factor"),
    held=(("option_table.csv", lambda t: t.assign(factor=t["factor"] * 0.99),
           ("prem_freq_load", "rf_option_factor", "rentenfaktor_applied",
            ("prem_pp", (18,)))),),
    # Three quarters of a block all paid up would need the account of its paying policies;
    # and point 16 is the first with an instalment of its Zillmerung to come.
    moves={"pols_paidup_init": (14, 0.25), "beitragssumme_pp_init": (16, 120_000.0)},
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS, (-1,)),
        "ret_age": ("a whole number of years above entry_age", (35, 0, -1)),
        "guarantee_period_y": (YEARS, (-1,)),
        "conclusion_year": ("a whole number from 1900 to 2200", (1899, 2201)),
        "pols_paidup_init": (SHARE, (-0.1, PAST_1, 30.0)),
        "av_pp_init": ("a number other than 0", (0.0,)),
        "av_pu_pp_init": ("a number other than 0", (0.0,)),
        "ann_pp_init": (ABOVE_0, (0.0, -1.0)),
        "pols_gtd_init": (NUMBER, (-0.5,)),
        "prem_freq_load_init": ("a number from 0.5 to 1.5",
                                (0.0, 0.05, math.nextafter(1.5, 2.0), 105.0)),
        "rf_option_factor_init": ("a number from 0.5 to 1", (0.0, 0.005, PAST_1, 99.5)),
        "prem_base_pp": (ABOVE_0, (0.0, -1.0)),
        "prem_dyn_rate": ("a number from 0 to 0.2", (-0.01, 0.2001, 1.0)),
        "zuzahlung_end_dur": (YEARS, (-1,)),
        "zuzahlung_pp": (NUMBER, (-1.0,)),
        "buz_prem_share": ("a number from 0 to below 1", (-0.1, 1.0, 49.0)),
        "gtd_rate": ("a number from 0 to 0.1", (-0.01, 0.1001, 0.25, 2.25)),
        "surv_annuity_rate": (SHARE, (-0.1, PAST_1, 60.0)),
        "rentenfaktor_gtd": (ABOVE_0, (0.0, -28.0)),
    },
    read_on={"pols_paidup_init": (6, 7), "av_pp_init": (6, 14), "av_pu_pp_init": (7, 14),
             "ann_pp_init": (8, 18), "pols_gtd_init": (18, 19),
             "prem_freq_load_init": (6, 14), "rf_option_factor_init": (6, 7),
             "zuzahlung_pp": (1, 3)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in STATE),
        ("no Beitragssumme", lambda t: t.drop(columns="beitragssumme_pp_init"),
         f"{FILE} has no beitragssumme_pp_init column"),
        ("a share past Rentenbeginn that is none", put(18, pols_paidup_init=37.0),
         f"{FILE}: pols_paidup_init must be a number from 0 to 1; it is not at point_id "
         "[18]"),
        ("paid up inside the first policy year", put(16, duration_mth=11),
         f"{FILE}: pols_paidup_init must be 0 before the first anniversary, duration_mth "
         "12; it is not at point_id [16]"),
        *((f"an annuity {when} its Rentenbeginn", put(label, ann_pp_init=5.0),
           f"{FILE}: ann_pp_init must be 0 up to Rentenbeginn, duration_mth 12 * (ret_age "
           f"- entry_age); it is not at point_id [{label}]")
          for when, label in (("before", 14), ("on", 15))),
        *((f"continuations {when}", put(label, **values),
           f"{FILE}: pols_gtd_init must be 0 where no Rentengarantiezeit runs; it is not "
           f"at point_id [{label}]")
          for when, label, values in (
              ("before Rentenbeginn", 14, {"pols_gtd_init": 0.1}),
              ("without a guarantee", 22, {"pols_gtd_init": 0.1}),
              ("past the guarantee", 18, {"duration_mth": 300}))),
        ("a premium form that is neither", put(5, prem_form="flexibel"),
         f"{FILE}: prem_form must be regular or single; it is not at point_id [5]"),
        ("a Zahlweise with no factor", put(3, prem_mode="weekly"),
         "option_table.csv has no factor for the prem_mode of point_id [3]"),
        ("a guarantee with no factor", put(4, guarantee_period_y=15),
         "option_table.csv has no factor for the guarantee_period_y of point_id [4]"),
        ("a survivor's annuity with no factor", put(3, surv_annuity_rate=0.5),
         "option_table.csv has no factor for the surv_annuity_rate of point_id [3]"),
        ("a tariff with no row", put(5, tariff_id="de_basis_zill15"),
         "charge_table.csv has no tariff for the tariff_id of point_id [5]"),
        ("a behaviour table with no rows", put(3, beh_table_id="low"),
         "behaviour_table.csv has no table for the beh_table_id of point_id [3]"),
        ("a surplus scenario with no rows", put(5, surplus_scenario_id="mid"),
         "surplus_table.csv has no scenario for the surplus_scenario_id of point_id [5]"),
        ("Rentenfaktoren guaranteed on 1,000 euros and for a year",
         lambda t: put(14, rentenfaktor_gtd=336.0)(put(6, rentenfaktor_gtd=2.6)(t)),
         f"{FILE}: rentenfaktor_gtd must be from a third of the rf_curr of its ret_age to "
         "three times it; it is not at point_id [6, 14]"),
        ("a Rentenfaktor scenario with no rows", put(5, rf_scenario_id="mid"),
         "rentenfaktor_table.csv has no factor for the rf_scenario_id and ret_age of "
         "point_id [5]"),
    ),
    tables=(
        ("mortality without its improvement", "mort_table.csv",
         lambda t: t.drop(columns="trend"), "mort_table.csv has no trend column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv", _cell("qx", PAST_1, 8),
         "mort_table.csv: qx must be a number from 0 to 1; it is not on line [8]"),
        ("an improvement in per cent", "mort_table.csv", _cell("trend", 1.5, 9),
         "mort_table.csv: trend must be a number from -0.5 to 0.5; it is not on line [9]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages must run without a gap or a repeat"),
        ("mortality that starts at 41", "mort_table.csv", lambda t: t[t["age"] > 40],
         "point_id 2: mort_table.csv has no rate at age 35"),
        ("mortality that stops at 66", "mort_table.csv", lambda t: t[t["age"] <= 66],
         "point_id 1: ret_age 67 is above the last age of mort_table.csv, 66"),
        ("mortality that runs to 122", "mort_table.csv",
         lambda t: pd.concat([t, t.tail(1).assign(age=122)]),
         "mort_table.csv runs to attained age 122, above omega_age_max, 121"),
        ("surplus without its uplift", SURPLUS, lambda t: t.drop(columns="ann_bonus_rate"),
         "surplus_table.csv has no ann_bonus_rate column"),
        ("a blank surplus scenario", SURPLUS, _cell("scenario_id", None),
         "surplus_table.csv: scenario_id must be given; it is not on line [2]"),
        ("a declaration in per cent", SURPLUS, _cell("decl_rate", 0.9, 4),
         "surplus_table.csv: decl_rate must be a number from 0 to 0.2; it is not on line "
         "[4]"),
        ("an uplift below 0", SURPLUS, _cell("ann_bonus_rate", -0.01, 5),
         "surplus_table.csv: ann_bonus_rate must be a number from 0 to 0.2; it is not on "
         "line [5]"),
        ("an uplift in per cent", SURPLUS, _cell("ann_bonus_rate", 1.0, 6),
         "surplus_table.csv: ann_bonus_rate must be a number from 0 to 0.2; it is not on "
         "line [6]"),
        ("a declaration missing", SURPLUS, lambda t: t.drop(index=5),
         "surplus_table.csv: the years t of scenario base must run from 0 without a gap or "
         "a repeat"),
        ("Rentenfaktoren without their column", "rentenfaktor_table.csv",
         lambda t: t.drop(columns="rf_curr"), "rentenfaktor_table.csv has no rf_curr "
                                              "column"),
        ("a blank Rentenfaktor scenario", "rentenfaktor_table.csv",
         _cell("rf_scenario_id", None),
         "rentenfaktor_table.csv: rf_scenario_id must be given; it is not on line [2]"),
        ("a Rentenfaktor age past 150", "rentenfaktor_table.csv", _cell("age", 151, 3),
         "rentenfaktor_table.csv: age must be a whole number from 0 to 150; it is not on "
         "line [3]"),
        ("a Rentenfaktor of nothing", "rentenfaktor_table.csv", _cell("rf_curr", 0.0, 4),
         "rentenfaktor_table.csv: rf_curr must be a number above 0; it is not on line [4]"),
        ("a Rentenfaktor age twice", "rentenfaktor_table.csv",
         lambda t: pd.concat([t, t.head(1)]),
         "rentenfaktor_table.csv: age must be new to its scenario; it is not on line [34]"),
        ("Rentenfaktoren that stop at 66", "rentenfaktor_table.csv",
         lambda t: t[t["age"] <= 66],
         "rentenfaktor_table.csv has no factor for the rf_scenario_id and ret_age of "
         f"point_id {UP_TO_67}"),
        ("charges without their column", CHARGES, lambda t: t.drop(columns="gamma_av"),
         "charge_table.csv has no gamma_av column"),
        ("a blank tariff", CHARGES, _cell("tariff_id", None),
         "charge_table.csv: tariff_id must be given; it is not on line [2]"),
        ("a tariff twice", CHARGES, lambda t: pd.concat([t, t.head(1)]),
         "charge_table.csv: tariff_id must be new to the file; it is not on line [4]"),
        ("a charge in per cent", CHARGES, _cell("beta_prem", 7.5),
         "charge_table.csv: beta_prem must be a number from 0 to 1; it is not on line [2]"),
        ("a unit cost below 0", CHARGES, _cell("unit_cost_pp", -36.0, 3),
         "charge_table.csv: unit_cost_pp must be a number, 0 or more; it is not on line "
         "[3]"),
        ("an inflation in per cent", CHARGES, _cell("expense_infl", 1.0),
         "charge_table.csv: expense_infl must be a number from -0.2 to 0.2; it is not on "
         "line [2]"),
        ("a reserve charge in per cent", CHARGES, _cell("gamma_av", 0.35, 3),
         "charge_table.csv: gamma_av must be a number from 0 to 0.1; it is not on line "
         "[3]"),
        ("charges that take more than a Zuzahlung", CHARGES, _cell("alpha_zuz_rate", 0.93),
         "charge_table.csv: alpha_zuz_rate must be at most what beta_prem leaves of a "
         "Zuzahlung; it is not on line [2]"),
        ("behaviour without its take-up", BEHAVIOUR,
         lambda t: t.drop(columns="zuz_take_up"),
         "behaviour_table.csv has no zuz_take_up column"),
        ("a blank behaviour table", BEHAVIOUR, _cell("beh_table_id", None),
         "behaviour_table.csv: beh_table_id must be given; it is not on line [2]"),
        ("a Beitragsfreistellung in per cent", BEHAVIOUR, _cell("bf_rate", 4.0),
         "behaviour_table.csv: bf_rate must be a number from 0 to 1; it is not on line "
         "[2]"),
        ("a take-up below 0", BEHAVIOUR, _cell("zuz_take_up", -0.1, 3),
         "behaviour_table.csv: zuz_take_up must be a number from 0 to 1; it is not on line "
         "[3]"),
        ("a year of behaviour missing", BEHAVIOUR, lambda t: t.drop(index=0),
         "behaviour_table.csv: the policy years dur of table base must run from 1 without "
         "a gap or a repeat"),
        ("options without their factor", "option_table.csv",
         lambda t: t.drop(columns="factor"), "option_table.csv has no factor column"),
        ("a blank option", "option_table.csv", _cell("option_id", None),
         "option_table.csv: option_id must be given; it is not on line [2]"),
        ("a blank key", "option_table.csv", _cell("option_key", None, 3),
         "option_table.csv: option_key must be given; it is not on line [3]"),
        ("a key twice", "option_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "option_table.csv: option_key must be new to its option; it is not on line [11]"),
        ("a surcharge in per cent", "option_table.csv", _cell("factor", 105.0, 5),
         "option_table.csv: factor must be a number from 0.5 to 1.5; it is not on line "
         "[5]"),
        ("a surcharge given as a rate", "option_table.csv", _cell("factor", 0.05, 5),
         "option_table.csv: factor must be a number from 0.5 to 1.5; it is not on line "
         "[5]"),
    ),
    not_issued=(
        ("a life under 18", 1, {"entry_age": 17},
         "entry_age 17 is below entry_age_min, 18"),
        ("a Rentenbeginn past the last age", 1, {"ret_age": 122},
         "ret_age 122 is above the last age of mort_table.csv, 121"),
        ("in force past the table", 22, {"duration_mth": 864},
         "duration_mth 864 is at or past the end of the mortality table, policy month 864"),
        *((f"a Zillmerung under way on {what}", label, {"beitragssumme_pp_init": value},
           "beitragssumme_pp_init must be a number above 0 while the Zillmerung runs")
          for what, label, value in (("no sum", 20, None), ("a sum of 0", 16, 0.0),
                                     ("a sum without end", 16, math.inf))),
        *((f"a Zillmerung under way on {what}", 16, values,
           "beitragssumme_pp_init must be a tenth or more of prem_base_pp over the years "
           "to Rentenbeginn")
          for what, values in (
              ("a year's Beitrag for the sum", {"beitragssumme_pp_init": 3000.0}),
              ("the sum for a year's Beitrag", {"prem_base_pp": 157_508.28}))),
    ),
    # New business; in force before Rentenbeginn, mid-year, on an anniversary, all paid up
    # and on the day of the conversion; an annuity in its guarantee, and one past any; the
    # Einmalbeitrag; and a policy still to be issued.
    sampled=(1, 5, 7, 8, 14, 15, 16, 17, 18, 24),
    unread=(
        ("the opening columns of new business", 3, {}, _blank(*STATE)),
        ("the Zahlweise and the Dynamik of an Einmalbeitrag", 5, {},
         _blank("prem_mode", "prem_dyn_rate", "beh_table_id", "zuzahlung_pp")),
        ("a Zuzahlung nobody plans", 2, {}, _blank("zuzahlung_pp")),
        ("the paid-up account of a point without a paid-up policy", 6, {},
         _blank("av_pu_pp_init", *PAYMENT)),
        ("the premium of a point all paid up", 7, {},
         _blank(*PREMIUM, "prem_form", "av_pp_init", "beitragssumme_pp_init",
                "beh_table_id", *PAYMENT)),
        ("the Zahlweise of a policy in force, and the sum of a Zillmerung past", 14, {},
         _blank("prem_mode", "beitragssumme_pp_init", *PAYMENT)),
        ("the premium of the last policy year before Rentenbeginn", 21, {},
         _blank(*PREMIUM)),
        ("the premium, the interest and the rider on the day of the conversion", 15, {},
         _blank(*PREMIUM, "prem_form", "beh_table_id", "gtd_rate", "surv_annuity_rate")),
        ("an Einmalbeitrag paid", 20, {}, _blank(*PREMIUM[:4], *PREMIUM[5:])),
        ("the sum of its Zillmerung after the last instalment", 20, {"duration_mth": 49},
         _blank("beitragssumme_pp_init")),
        ("the Aufschubphase of an annuity in payment", 22, {},
         _blank(*PREMIUM, *ACCOUNTS, *WRITTEN, "prem_form", "beh_table_id", "gtd_rate",
                "surv_annuity_rate", "rentenfaktor_gtd", "rf_scenario_id",
                "pols_gtd_init")),
    ),
    past="the end of the mortality table",
    text_columns=("policy_id", "sex", "prem_form", "prem_mode", "tariff_id",
                  "beh_table_id", "surplus_scenario_id", "rf_scenario_id"),
    sizes=_sizes,
    extremes=_extremes,
    stale=("mort_be_factor", 1.0, "pols_if", [120]),
)


@pytest.fixture(autouse=True)
def released(request):
    """Release what a test has compared with S, once it has run.

    A frame here runs to 1,104 months, so a point compared whole holds about 50 MB, and the
    splice's rows would take the module past four gigabytes.  The committed points, which
    many tests read, stay, and so do the S points of the splice, which one row after another
    is compared with.
    """
    held = [request.getfixturevalue(name) for name in ("s_model", "spliced")
            if name in request.fixturenames]
    yield
    for model in held:
        getattr(model, "sec", model).Projection.clear_items()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The opening state and what follows it, against a projection written from the notes


def _basis(row, **then):
    """What the input files hold for one contract, as the notes read them, with ``then`` in
    place of its own: the *Beitragssumme* its *Zillmerung* was struck on, of the one its
    contributions add up to; the two factors of *option_table.csv*, the *aktueller
    Rentenfaktor* and the best-estimate factor on mortality; the *Stückkosten*, the declared
    rate and the *Überschussrente* uplift by valuation year; and the *Beitragsfreistellung*
    and the take-up of the *Zuzahlung* by policy year."""
    def read(name, *keys):
        return pd.read_csv(CASES.folder / f"{name}.csv").set_index(list(keys))
    fee = read("charge_table", "tariff_id").loc[row["tariff_id"]]
    factor = read("option_table", "option_id", "option_key")["factor"]
    path, behaviour = read("surplus_table", "t"), read("behaviour_table", "dur")
    regular = row["prem_form"] == "regular"
    return {
        "fee": fee, "struck": lambda s: s,
        "load": factor["prem_mode", row["prem_mode"]] if regular else 1.0,
        "option": (factor["guarantee_period", str(row["guarantee_period_y"])]
                   * factor["survivor", f"{row['surv_annuity_rate']:.2f}"]),
        "curr": read("rentenfaktor_table", "rf_scenario_id", "age").loc[
            (row["rf_scenario_id"], row["ret_age"]), "rf_curr"],
        "be": 0.85,
        "unit": lambda v: fee["unit_cost_pp"] * (1.0 + fee["expense_infl"]) ** v,
        "decl": lambda v: path.at[min(v, 94), "decl_rate"],
        "bonus": lambda v: path.at[min(v, 94), "ann_bonus_rate"],
        "bf": lambda y: behaviour.at[min(y + 1, 95), "bf_rate"] if regular else 0.0,
        "take": lambda y: behaviour.at[min(y + 1, 95), "zuz_take_up"],
        **then}


def _by_hand(row, d, **then):
    """One policy of ``row``'s contract from its issue, month by month, and what
    ``result_cf`` must say of it from policy month ``d``, the valuation date, on:
    ``(the opening columns, the frame)``.

    Written from the notes and from neither model.  The months before the valuation date run
    on ``then``, where it says something else than today's basis, the ones from it on
    today's, its two clocks as the page has them.  Every policy that goes *beitragsfrei*
    keeps the account it left with: what the model carries as an average is a sum here.
    """
    mort = pd.read_csv(CASES.folder / "mort_table.csv").set_index("age")
    today, was = _basis(row), _basis(row, **then)
    fee, single = today["fee"], row["prem_form"] == "single"
    deferred = int(row["ret_age"] - row["entry_age"])
    growth, base = 1.0 + row["prem_dyn_rate"], row["prem_base_pp"]
    beitragssumme = was["struck"](base if single else math.fsum(
        base * growth ** u for u in range(deferred)))
    load, option = was["load"], was["option"]
    lives, share, account, frozen, annuity, running = 1.0, 1.0, 0.0, [], 0.0, 0.0
    opening, rows = None, []
    for m in range(12 * (122 - int(row["entry_age"]))):
        year, month = divmod(m, 12)
        t, end = m - d, 12 * year + 11 - d
        now, v = (was, year) if t < 0 else (today, t // 12)
        closing, w = (was, year) if end < 0 else (today, end // 12)
        reserve = share * account + math.fsum(n * a for n, a in frozen)
        if t == 0:
            block = math.fsum(n for n, _ in frozen)
            saving, paid = m <= 12 * deferred, m > 12 * deferred
            opening = {
                "policy_count": lives, "pols_paidup_init": block,
                "av_pp_init": account if saving else 0.0,
                "av_pu_pp_init": (reserve - share * account) / block
                if saving and block else 0.0,
                "ann_pp_init": annuity if paid else 0.0,
                "pols_gtd_init": running if paid else 0.0,
                "beitragssumme_pp_init": beitragssumme,
                "prem_freq_load_init": load, "rf_option_factor_init": option}
        age = int(row["entry_age"]) + year
        q = now["be"] * mort.at[age, "qx"] * (1.0 - mort.at[age, "trend"]) ** (
            row["conclusion_year"] + year - 2005)
        # The last age's deaths all fall in its last month.
        dead = lives * (1.0 - (1.0 - q) ** (1.0 / 12.0)) if age < 121 else (
            lives if month == 11 else 0.0)
        flow = dict.fromkeys(("premiums", "zuzahlungen", "claims_death", "claims_annuity",
                              "claims_survivor", "expenses", "commissions"), 0.0)
        flow["pols_if"], flow["pols_paying"] = lives, lives * share
        inflated = (1.0 + fee["expense_infl"]) ** (t // 12) / 12.0
        if m == 0:
            flow["expenses"] = fee["acq_expense_pp"]
            flow["commissions"] = fee["comm_init_rate"] * beitragssumme
        if year < deferred:
            if month == 0:
                premium = (base if year == 0 else 0.0) if single else base * growth ** year
                topped = (row["zuzahlung_pp"] * now["take"](year)
                          if year < row["zuzahlung_end_dur"] else 0.0)
                account += ((premium * load + topped) * (1.0 - fee["beta_prem"])
                            - fee["alpha_zuz_rate"] * topped - now["unit"](v))
                if year < 5:
                    account -= fee["zill_rate"] * beitragssumme / 5.0
                frozen = [(n, a - now["unit"](v)) for n, a in frozen]
                reserve = share * account + math.fsum(n * a for n, a in frozen)
                flow["premiums"] = premium * load * lives * share
                flow["zuzahlungen"] = topped * lives * share
                if m:
                    flow["commissions"] = fee["comm_renew_rate"] * (
                        flow["premiums"] + flow["zuzahlungen"])
            credit = 1.0 + max(row["gtd_rate"], closing["decl"](w)) - fee["gamma_av"]
            if row["surv_annuity_rate"] > 0.0:
                flow["claims_death"] = 0.55 * reserve * credit * dead
            flow["expenses"] += fee["maint_expense_pp"] * inflated * lives
            if month == 11:
                account, gone = account * credit, share * now["bf"](year)
                frozen = [(n, a * credit) for n, a in frozen] + [(gone, account)]
                share -= gone
        else:
            if m == 12 * deferred:
                annuity = (reserve * (1.0 + fee["terminal_bonus_rate"]) / 10_000.0 * option
                           * 12.0 * max(row["rentenfaktor_gtd"], now["curr"]))
            flow["claims_annuity"] = annuity / 12.0 * lives
            flow["claims_survivor"] = annuity / 12.0 * running
            flow["expenses"] += fee["annuity_admin_pp"] * inflated * (lives + running)
            guaranteed = m + 1 < 12 * (deferred + row["guarantee_period_y"])
            running = running + 0.55 * dead if guaranteed else 0.0
            if month == 11:
                annuity *= 1.0 + closing["bonus"](w)
        lives -= dead
        if t >= 0:
            rows.append(flow)
    frame = pd.DataFrame(rows)
    frame["net_cf"] = frame["premiums"] + frame["zuzahlungen"] - frame[
        ["claims_death", "claims_annuity", "claims_survivor", "expenses", "commissions"]
    ].sum(axis=1)
    return opening, frame


def test_each_opening_column_is_what_the_contract_left_since_issue():
    """Every derived row's count and opening state is what a projection written from the
    notes, and from no model, leaves at its month.

    ``Basis_DE_S`` wrote the columns and this model reads them, so the two would agree on a
    column that means something else than its description.  This says what each one is: a
    share, an account a policy, an annuity a life, a count of annuities, a multiplier.
    """
    rows = CASES.of_kind("derived")
    assert len(rows) == 9
    for label, row in rows.iterrows():
        for column, want in _by_hand(row, int(row["source_mth"]))[0].items():
            assert row[column] == pytest.approx(want, rel=1e-10, abs=1e-12), (label, column)
    # The anchor after ten whole policy years: five at 4 per cent and five at 3.
    assert rows.at[14, "pols_paidup_init"] == pytest.approx(1.0 - 0.96 ** 5 * 0.97 ** 5)


def test_a_policy_is_projected_from_what_its_own_past_left(tmp_path):
    """A past that ran on another basis than today's: other declared rates and uplifts,
    other *Stückkosten*, freezes, take-ups and deaths, another surcharge, another price of
    the options and another *Rentenfaktor*; and a *Zillmerung* struck on more than the
    contributions still to come add up to, as where increases were declined.  Every cash
    flow from the valuation date on is what the projection written from the notes has.

    S's past is today's basis, so on every row S generates a model that rebuilt a policy's
    past from today's tables would agree with S, and with this one.
    """
    then = {"struck": lambda s: 1.25 * s, "load": 1.11, "option": 0.88, "curr": 41.0,
            "be": 1.3, "unit": lambda v: 21.0, "decl": lambda v: 0.045 - 0.001 * (v % 7),
            "bonus": lambda v: 0.03, "bf": lambda y: 0.07, "take": lambda y: 0.4}
    table = CASES.of_kind("derived")
    opened, frames = {}, {}
    for label, row in table.iterrows():
        # Nobody takes an Einmalbeitrag beitragsfrei.
        past = then if row["prem_form"] == "regular" else {**then, "bf": lambda y: 0.0}
        opened[label], frames[label] = _by_hand(row, int(row["duration_mth"]), **past)
    opened = pd.DataFrame.from_dict(opened, orient="index")
    for column in STATE:
        apart = (opened[column] / table[column] - 1.0).abs() > 0.03
        assert apart.any(), f"the past of no point departs from S's in {column}"
    given = table.assign(**opened)
    with reading(CASES.inputs(tmp_path, given), "own_past") as model:
        for label in given.index:
            p, want = point(model, label), frames[label]
            assert frame_mismatches(want, p.result_cf()[list(want.columns)], rtol=1e-10,
                                    atol=1e-12) == [], label
            assert p.check_pols_roll_fwd() and p.check_av_roll_fwd()


def test_the_year_before_an_anniversary_is_closed_in_what_a_policy_brings(tmp_path):
    """A policy two weeks before its tenth anniversary has 120 months begun, as it has on
    the day.  Month 0 is the anniversary's, so the policy brings what the year before
    leaves: its interest and its *Beitragsfreistellungen*, which on that valuation date are
    still to be made, and which no month here makes.

    An extract of the accounts as they stand gives 119 instead: month 0 closes the year, and
    from month 1 on every cash flow is the other's a month on.  So it is at a *Rentenbeginn*
    two weeks ahead, 264 months begun or 263.  Given as they stand at 264, the accounts
    convert without the year's interest.  An annuity in payment brings its uplift at 252: at
    251 month 0 would pay the instalment of the month under way again.
    """
    contracts, held = CASES.committed(), ("pols_paidup_init", *ACCOUNTS)
    credit, rows = 1.0 + 0.026 - 0.0035, []
    for label, d, rate in ((14, 120, 0.03), (14, 264, 0.02), (18, 252, 0.0)):
        closed, standing = (_by_hand(contracts.loc[label], m, decl=lambda v: 0.026)[0]
                            for m in (d, d - 1))
        share, av, frozen_av = (standing[column] for column in held)
        now = share + (1.0 - share) * rate
        if d == 252:
            assert closed["ann_pp_init"] == pytest.approx(1.01 * standing["ann_pp_init"])
        else:
            assert [closed[column] for column in held] == pytest.approx([
                now, av * credit, credit * (share * frozen_av + (now - share) * av) / now])
        rows += [(label, d, closed), (label, d - 1, standing)]
    as_they_stand = {column: rows[3][2][column] for column in held}
    rows.append((14, 264, {**rows[2][2], **as_they_stand}))
    table = pd.concat([put(label, duration_mth=d, **state)(contracts.loc[[label]])
                       for label, d, state in rows])
    table = table.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    level = {SURPLUS: lambda t: t.assign(decl_rate=0.026),
             CHARGES: lambda t: t.assign(expense_infl=0.0)}
    with reading(CASES.inputs(tmp_path, table, edits=level), "closing") as model:
        for closed in (1, 3, 5):
            cf, month_more = (point(model, label).result_cf()
                              for label in (closed, closed + 1))
            assert frame_mismatches(cf, month_more.iloc[1:].reset_index(drop=True),
                                    rtol=1e-12, atol=1e-12) == [], closed
            assert (month_more.loc[0, ["premiums", "zuzahlungen"]] == 0.0).all()
            assert (month_more.at[0, "claims_annuity"] > 0.0) == (closed == 5)
        assert point(model, 7).ann_mth_pp(0) == pytest.approx(
            point(model, 3).ann_mth_pp(0) / credit, rel=1e-13)


def test_a_monthly_payer_brings_the_whole_contribution_of_the_year_under_way(tmp_path):
    """A *Zahlweise* moves the amount of the *Beitrag* and not its day.  Five months into
    its second year, point 16's contract has the year's twelve instalments in its account,
    net of their charge, those still to fall due among them; and no month collects one
    before the next anniversary, month 7."""
    row = CASES.committed().loc[16]
    opened = _by_hand(row, 17)[0]
    twelve, struck = 3000.0 * 1.03 * 1.05, 0.025 * row["beitragssumme_pp_init"] / 5.0
    assert opened["av_pp_init"] == pytest.approx(
        row["av_pp_init"] + twelve * (1.0 - 0.075) - struck - 36.0 * 1.015, rel=1e-13)
    table = put(16, duration_mth=17, **opened)(CASES.committed().loc[[16]])
    with reading(CASES.inputs(tmp_path, table), "instalments") as model:
        cf = point(model, 16).result_cf()
        assert [t for t in range(20) if cf.at[t, "premiums"] > 0.0] == [7, 19]
        assert cf.at[7, "premiums"] == pytest.approx(
            twelve * 1.03 * cf.at[7, "pols_paying"], rel=1e-14)


def test_a_declined_increase_is_stated_by_the_contributions_to_come(tmp_path):
    """The page's restatement: a policy whose next *Beitrag*, of policy year ``y``, is ``P``
    with its surcharge and grows by ``r`` a year from there has ``prem_dyn_rate`` ``r`` and
    ``prem_base_pp`` ``P / prem_freq_load_init / (1 + r) ** y``.

    Point 16 declines its first increase, so that its second year costs what its first did,
    3,150 euros with the surcharge.  Its *Zillmerung* runs on in the four instalments it was
    struck in, which the pair would make 3 per cent smaller.
    """
    given = CASES.committed().loc[[16]]
    row = given.loc[16]
    declined = put(16, prem_base_pp=3150.0 / row["prem_freq_load_init"] / 1.03)(given)
    with reading(CASES.inputs(tmp_path, declined), "declined") as model:
        p = point(model, 16)
        for y in range(1, 6):
            assert p.prem_pp(y) == pytest.approx(3150.0 * 1.03 ** (y - 1), rel=1e-14), y
        struck = math.fsum(3000.0 * 1.03 ** u for u in range(32))
        assert row["beitragssumme_pp_init"] == pytest.approx(struck, rel=1e-14)
        assert [p.alpha_amort_pp(y) for y in range(1, 6)] == pytest.approx(
            [0.025 * struck / 5.0] * 4 + [0.0], rel=1e-14)
        rebuilt = math.fsum(p.prem_base_pp(y) for y in range(32))
        assert rebuilt == pytest.approx(struck / 1.03, rel=1e-14)
        assert p.check_av_roll_fwd()


def test_the_points_of_a_contract_pay_together_what_it_pays(tmp_path):
    """An increase on terms of its own is a point of its own, on a tariff that charges and
    costs nothing a policy.  Where its terms are the contract's, one point holds them both,
    so the two must pay what the one does.

    Here a third of point 16's contract, with a *Zuzahlung* and both options, is the second
    point, so that every flow is on.  Each counts the policy.
    """
    whole = put(16, zuzahlung_pp=900.0, zuzahlung_end_dur=8, guarantee_period_y=10,
                surv_annuity_rate=0.6)(CASES.committed().loc[[16]])
    amounts = ["prem_base_pp", "zuzahlung_pp", "beitragssumme_pp_init", *ACCOUNTS]
    first, increase = (whole.assign(**{c: share * whole[c] for c in amounts})
                       for share in (2 / 3, 1 / 3))
    table = pd.concat([whole, first, increase.assign(tariff_id="increase")])
    table = table.set_axis(pd.RangeIndex(1, 4, name="point_id"))

    def tariffs(t):
        return pd.concat([t, t[t["tariff_id"] == whole.at[16, "tariff_id"]].assign(
            tariff_id="increase", unit_cost_pp=0.0, maint_expense_pp=0.0,
            annuity_admin_pp=0.0)])
    counts = ["pols_if", "pols_paying"]
    with reading(CASES.inputs(tmp_path, table, edits={CHARGES: tariffs}), "parts") as model:
        one, *parts = (point(model, label).result_cf() for label in table.index)
        assert all(part[counts].equals(one[counts]) for part in parts)
        one, *parts = (cf.drop(columns=counts) for cf in (one, *parts))
        assert (one.abs().sum() > 0.0).all()
        assert frame_mismatches(parts[0] + parts[1], one, rtol=1e-12, atol=1e-9) == []


def test_an_older_book_widens_the_bounds_as_the_page_says(tmp_path):
    """A policy that entered at 16 and is 26 today takes ``entry_age_min`` alone; one that
    is 17 takes rows of *mort_table.csv* too; and a *Rentenbeginn* at 80 takes a row of
    *rentenfaktor_table.csv*."""
    book = CASES.committed().loc[[14]]
    ages = {"mort_table.csv": lambda t: pd.concat(
        [*(t.head(1).assign(age=age) for age in (17, 18, 19)), t])}
    factors = {"rentenfaktor_table.csv": lambda t: pd.concat(
        [t, t[t["age"] == 75].assign(age=80)])}

    def refusal(case, edits=None, refs=None, **values):
        inputs = CASES.inputs(tmp_path / case, book.assign(**values), edits=edits)
        with reading(inputs, "book", refs) as model:
            return raised(point(model, 14).result_cf)
    lower, young = {"entry_age_min": 16}, {"entry_age": 16, "duration_mth": 17}
    assert refusal("16", entry_age=16) == (
        "ValueError: point_id 14: entry_age 16 is below entry_age_min, 18")
    assert refusal("16-lower", refs=lower, entry_age=16) is None
    assert refusal("17", refs=lower, **young) == (
        "ValueError: point_id 14: mort_table.csv has no rate at age 17")
    assert refusal("17-rows", ages, lower, **young) is None
    assert refusal("80", ret_age=80) == (
        "ValueError: rentenfaktor_table.csv has no factor for the rf_scenario_id and "
        "ret_age of point_id [14]")
    assert refusal("80-row", factors, ret_age=80) is None


def test_an_amount_far_from_the_model_s_own_number_is_refused_and_no_nearer_one(tmp_path):
    """A guaranteed *Rentenfaktor* is taken from a third of today's 31.50 € to three times
    it, and a *Beitragssumme* from a tenth of 32 years of point 16's 3,000 €.  An
    *Einmalbeitrag* is its own sum, however far ahead *Rentenbeginn* is."""
    table = CASES.committed()
    rows = [table.loc[[14]].assign(rentenfaktor_gtd=value)
            for value in (10.5, 94.5, 10.49, 94.51)]
    rows += [table.loc[[16]].assign(beitragssumme_pp_init=value)
             for value in (9600.0, 9599.9)]
    rows += [table.loc[[20]].assign(entry_age=40)]
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 8, name="point_id"))
    with reading(CASES.inputs(tmp_path, table), "far") as model:
        assert raised(model.Data.rentenfaktor_curr).endswith("not at point_id [3, 4]")
        assert [raised(point(model, label).proj_len) for label in (5, 6, 7)] == [
            None, "ValueError: point_id 6: beitragssumme_pp_init must be a tenth or more "
                  "of prem_base_pp over the years to Rentenbeginn", None]


def test_a_number_nothing_asks_for_is_handed_on_as_given(tmp_path):
    """What a column holds on a point it is not asked of reaches no cash flow, whatever it
    is, and stands in ``Data`` as the file has it: a report that shows it shows that, and
    not a 0 nobody wrote.

    A *Rechnungszins* of 175 on an annuity in payment is credited by no account, and
    ``result_pols`` prints it.  Its share of *beitragsfreie* policies moves ``pols_paying``
    alone, and is 0 where it is blank.
    """
    numbers = [*CASES.columns, "beitragssumme_pp_init"]
    cases = [(label, given, [c for c in unread if c not in PAYMENT])
             for case, label, given, unread in CASES.unread
             if label in (6, 7, 15, 22)]
    assert len(cases) == 4
    rows = []
    for label, given, columns in cases:
        row = put(label, **given)(CASES.committed().loc[[label]])
        rows += [row, put(label, **dict.fromkeys(columns, 175.0))(row),
                 put(label, **dict.fromkeys(columns, "n. v."))(row)]
    rows.append(put(22, pols_paidup_init=None)(CASES.committed().loc[[22]]))
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    with reading(CASES.inputs(tmp_path, table), "as_given") as model:
        for i, (label, _, columns) in enumerate(cases):
            was, number, text = (projection(model, 3 * i + j) for j in range(3))
            want = was.result_cf()
            assert number.result_cf().equals(want) and text.result_cf().equals(want), label
            for column in columns:
                if column in numbers:
                    got = model.Data.cells[column]()[3 * i:3 * i + 3]
                    assert got[1] == 175.0, (label, column)
                    # The one int among them has no NaN to hold.
                    assert (got[2] == 0 if column == "zuzahlung_end_dur"
                            else math.isnan(got[2])), (label, column)
        assert set(projection(model, 10).result_pols()["cred_rate"]) == {175.0}
        cf = projection(model, 12).result_cf()
        assert cf["pols_paying"].equals(cf["pols_if"]) and label == 22
        assert cf.drop(columns="pols_paying").equals(want.drop(columns="pols_paying"))


# ---------------------------------------------------------------------------
# The two clocks, on a policy in force


def test_the_policy_year_under_way_has_had_its_contribution_and_its_charges(sec_model):
    """Point 14 is five months into its eleventh policy year: nothing of the year is billed
    or charged again, and what is to come of it falls at its end, in month 6.

    The account the point opens with takes the year's whole interest net of the reserve
    charge, 2.6 less 0.35 per cent, and the year's 2 per cent of *Beitragsfreistellungen*
    carry it into the paid-up block; month 7 pays the twelfth year's contribution.  Point
    20, midway through the third of the five years of its *Zillmerung*, has two instalments
    to come.
    """
    row, p = CASES.committed().loc[14], point(sec_model, 14)
    assert p.y_start() == 10 and p.is_opening_year(10) and not p.is_opening_year(11)
    for cell in ("prem_pp", "zuz_pp", "prem_total_pp", "alpha_amort_pp", "alpha_zuz_pp",
                 "unit_cost_pp", "prem_to_av_pp"):
        assert p.cells[cell](10) == 0.0, cell
    credit = 1.0 + 0.026 - 0.0035
    av, frozen_av, share = (row[c] for c in ("av_pp_init", "av_pu_pp_init",
                                             "pols_paidup_init"))
    for timing in (p.BEF_PREM, p.AFT_PREM):
        assert p.av_pp_at(10, timing) == av and p.av_pu_pp_at(10, timing) == frozen_av
    assert p.av_pp(11) == p.db_pp(10) == pytest.approx(av * credit, rel=1e-14)
    assert p.db_pu_pp(10) == pytest.approx(frozen_av * credit, rel=1e-14)
    now = share + (1.0 - share) * 0.02
    assert p.pols_paidup_share(11) == pytest.approx(now, rel=1e-14)
    assert p.av_pu_pp_at(11, p.BEF_PREM) == pytest.approx(
        (share * frozen_av + (1.0 - share) * 0.02 * av) * credit / now, rel=1e-13)
    assert [t for t in range(20) if p.pols_freeze(t) > 0.0] == [6, 18]
    cf = p.result_cf()
    assert [t for t in range(20) if cf.at[t, "premiums"] > 0.0] == [7, 19]
    assert [t for t in range(20) if cf.at[t, "zuzahlungen"] > 0.0] == [7, 19]
    assert cf.at[7, "premiums"] == pytest.approx(6000.0 * 1.02 ** 11 * p.pols_paying(7))
    p = point(sec_model, 20)
    assert p.is_opening_year(2) and p.alpha_total_pp() > 0.0
    assert [p.alpha_amort_pp(y) for y in range(7)] == [
        0.0, 0.0, 0.0, p.alpha_total_pp() / 5.0, p.alpha_total_pp() / 5.0, 0.0, 0.0]


def test_a_policy_year_is_credited_what_is_declared_for_the_month_it_ends_in(tmp_path):
    """Row ``v`` of the surplus path is valuation year ``v``, and a policy year is credited
    at its end: the year under way takes row 0, and so does one that begins on the valuation
    date; the first year of a policy issued three months later ends in valuation year 1.

    An annuity in payment holds to its next policy anniversary, month 2 of point 18, and
    rises there by row 0's uplift, a year later by row 1's.
    """
    path = {SURPLUS: lambda t: t.assign(decl_rate=0.05 + 0.001 * t["t"],
                                        ann_bonus_rate=0.02 + 0.001 * t["t"])}
    with reading(CASES.inputs(tmp_path, edits=path), "path") as model:
        for label, y, v in ((14, 10, 0), (14, 11, 1), (14, 21, 11), (16, 1, 0), (16, 2, 1),
                            (1, 0, 0), (1, 1, 1), (23, 0, 1), (23, 1, 2), (24, 0, 1)):
            p = point(model, label)
            assert p.decl_year(y) == v, (label, y)
            assert p.cred_rate(y) == pytest.approx(0.05 + 0.001 * v, rel=1e-14), (label, y)
            assert p.decl_rate(p.y_start() - 1) == 0.0
        p, paid = point(model, 18), CASES.committed().at[18, "ann_pp_init"] / 12.0
        for months, want in ((range(2), paid), (range(2, 14), paid * 1.02),
                             (range(14, 26), paid * 1.02 * 1.021)):
            for t in months:
                assert p.ann_mth_pp(t) == pytest.approx(want, rel=1e-14), t


def test_unit_costs_inflate_from_the_valuation_date_on_every_point(sec_model):
    """A policy in force and one issued now bear the same euros in the same month: the
    account's *Stückkosten* at the valuation year of the month they are struck in, and the
    insurer's own at that of every month."""
    p = point(sec_model, 14)
    for y, factor in ((10, 0.0), (11, 1.0), (12, 1.015), (13, 1.015 ** 2)):
        assert p.unit_cost_pp(y) == pytest.approx(36.0 * factor, rel=1e-14), y
    assert point(sec_model, 1).unit_cost_pp(1) == pytest.approx(36.0 * 1.015, rel=1e-14)
    for label, amount in ((14, 60.0), (16, 60.0), (22, 36.0)):
        p = point(sec_model, label)
        for t in range(min(p.proj_len(), 30)):
            want = amount / 12.0 * 1.015 ** (t // 12) * p.pols_if(t)
            assert p.expenses(t) == pytest.approx(want, rel=1e-13), (label, t)


def test_a_report_by_policy_year_opens_with_what_is_left_of_the_one_under_way(sec_model):
    """The two reports by policy year have a row for the year under way and one for each
    after it, numbered from issue.  A row's flows and movements are those of its months
    from the valuation date on; its counts and its rates stand at the first of them.

    S numbers its rows from its own month 0, so the splice leaves them to this test.
    """
    for label, y_first, months in ((14, 10, 7), (16, 1, 12), (18, 20, 2), (24, 0, 12)):
        p = point(sec_model, label)
        cf, annual, state = p.result_cf(), p.result_cf_annual(), p.result_pols()
        begins = [p.t_entry(), *range(p.t_entry() + months, p.proj_len(), 12)]
        years = range(y_first, y_first + len(begins))
        assert list(annual.index) == list(state.index) == list(years), label
        assert years[-1] == p.omega_age() - p.entry_age()
        for y, t, end in zip(years, begins, [*begins[1:], p.proj_len()]):
            rows, got = cf.loc[t:end - 1], state.loc[y]
            assert p.t_year(y) == t and p.duration(t) == p.duration(end - 1) == y
            for column in cf.columns:
                counts = column in ("pols_if", "pols_paying")
                want = rows[column].iloc[0] if counts else math.fsum(rows[column])
                assert close(annual.at[y, column], want), (label, y, column)
            assert (got["policy_year"], got["age"]) == (y + 1, p.entry_age() + y)
            for column in ("pols_if", "pols_paidup", "pols_gtd", "mort_rate", "ann_mth_pp"):
                assert got[column] == p.cells[column](t), (label, y, column)
            for column in ("pols_death", "pols_freeze"):
                want = math.fsum(p.cells[column](u) for u in range(t, end))
                assert close(got[column], want), (label, y, column)
            for column in ("cred_rate", "prem_pp", "zuz_pp", "prem_to_av_pp", "av_pp", "av",
                           "ann_pp"):
                assert got[column] == p.cells[column](y), (label, y, column)


# ---------------------------------------------------------------------------
# Rentenbeginn, on either side of the valuation date


def test_a_rentenbeginn_on_the_valuation_date_converts_in_month_0(sec_model):
    """Point 15 reaches 67 on the valuation date: it brings its accounts, converts them in
    month 0 with the *Schlussüberschussanteil*, at today's 31.50, and pays its first
    instalment there.  Point 21, in the last month of its deferment, converts a month on."""
    row, p = CASES.committed().loc[15], point(sec_model, 15)
    assert p.duration_mth(0) == p.ret_mth()
    share = row["pols_paidup_init"]
    fund = ((1.0 - share) * row["av_pp_init"] + share * row["av_pu_pp_init"]) * 1.04
    rente = fund / 10_000.0 * 31.5
    assert p.fund_at_conv() == pytest.approx(fund * row["policy_count"], rel=1e-14)
    assert p.ann_mth_pp(0) == pytest.approx(rente, rel=1e-13)
    assert p.ann_mth_pp(12) == pytest.approx(rente * 1.01, rel=1e-13)
    cf = p.result_cf()
    assert cf.at[0, "claims_annuity"] == pytest.approx(rente * row["policy_count"])
    assert (cf[["premiums", "zuzahlungen", "claims_death"]] == 0.0).all().all()
    p = point(sec_model, 21)
    assert p.ann_mth_pp(0) == 0.0 < p.ann_mth_pp(1)


def test_a_conversion_ahead_takes_today_s_rentenfaktor_and_the_option_as_written(tmp_path):
    """The *aktueller Rentenfaktor* is the insurer's at *Rentenbeginn*, so today's reaches a
    policy in force; the reduction for its options is the contract's own; and the guaranteed
    factor holds where today's is below it."""
    edits = {"rentenfaktor_table.csv": lambda t: t.assign(rf_curr=1.1 * t["rf_curr"]),
             "option_table.csv": lambda t: t.assign(factor=0.9 * t["factor"])}
    with reading(CASES.inputs(tmp_path, edits=edits), "factors") as model:
        for label, applied in ((17, 1.1 * 31.5 * 0.93), (21, 34.0), (3, 1.1 * 31.5
                                                                    * 0.9 * 0.93 * 0.9)):
            p = point(model, label)
            assert p.rentenfaktor_applied() == pytest.approx(applied, rel=1e-14), label
            assert p.ann_pp(p.ret_y()) == pytest.approx(
                p.fund_at_conv_pp() / 10_000.0 * applied * 12.0, rel=1e-14), label


def test_the_page_s_examples_are_the_model_s(sec_model, tmp_path):
    """What ``model-sec.md`` says today's tables reach, and what they do not, to the cent:
    the next *Beitrag* and the annuity a month at *Rentenbeginn*, on the tables as shipped
    and on each change of them the page makes."""
    def figures(p):
        due = [p.prem_pp(y) for y in range(p.y_start(), p.ret_y()) if p.prem_pp(y) > 0.0]
        return round(due[0], 2), round(p.ann_mth_pp(p.t_year(p.ret_y())), 2)
    assert {label: figures(point(sec_model, label)) for label in (3, 14, 17)} == {
        3: (7416.00, 539.39), 14: (7460.25, 642.33), 17: (8862.81, 546.40)}
    changes = (
        ("option_table.csv", lambda t: t.replace({"factor": {1.03: 1.02, 0.93: 0.92}}),
         {3: (7344.00, 529.36), 17: (8862.81, 546.40)}),
        (SURPLUS, lambda t: t.assign(decl_rate=t["decl_rate"] / 2.0),
         {14: (7460.25, 570.09)}),
        ("rentenfaktor_table.csv", lambda t: t.assign(rf_curr=0.9 * t["rf_curr"]),
         {14: (7460.25, 578.10)}),
        ("rentenfaktor_table.csv", lambda t: t.assign(rf_curr=0.8 * t["rf_curr"]),
         {14: (7460.25, 570.96)}))
    for i, (file, change, want) in enumerate(changes):
        folder = CASES.inputs(tmp_path / str(i), edits={file: change})
        with reading(folder, "page") as model:
            assert {label: figures(point(model, label)) for label in want} == want, file
    p = point(sec_model, 18)
    assert [round(p.ann_mth_pp(t), 2) for t in range(4)] == [449.76, 449.76, 454.26, 454.26]
    assert (round(p.pols_if(0), 4), round(p.pols_gtd(0), 4)) == (0.8946, 0.0241)
    assert [point(sec_model, label).proj_len() for label in (14, 23)] == [799, 927]


def test_each_input_does_to_a_policy_in_force_what_the_page_lists(tmp_path):
    """The page's three lists hold every column of the tables and, with the bounds it names
    after them, every Reference; and each, changed alone, moves the cash flows of a policy
    in force where the page says that it reaches it or rewrites its contract, and nowhere
    else.  What is new business's alone moves the same contract issued today.

    The contract has all there is: both options, a *Zuzahlung*, and three instalments of its
    *Zillmerung* to come.  Beside it stands point 18, an annuity in its guarantee, whose
    instalment is its annuity over ``ann_freq``; one still to be struck is struck by
    ``ann_freq`` too, which moves no instalment of it.  The mortality table ends at 80, to
    keep the frames short.
    """
    page = (CASES.folder / "model-sec.md").read_text(encoding="utf-8")
    section = page.split("**Input by input**")[1].split("\n## ")[0]
    lists, bounds = section.split("\n\n")[1:3]
    named = [re.findall(r"`(\w+)`", part) for part in (*lists.split("\n- "), bounds)]
    reaches, rewrites, alone, bounds = named
    keys = {"mort_table_file": ("sex", "age"), "surplus_file": ("scenario_id", "t"),
            "rentenfaktor_file": ("rf_scenario_id", "age"), "charge_file": ("tariff_id",),
            "behaviour_file": ("beh_table_id", "dur"),
            "option_file": ("option_id", "option_key")}
    row = put(16, entry_age=55, ret_age=65, conclusion_year=2024, zuzahlung_pp=1000.0,
              zuzahlung_end_dur=8, guarantee_period_y=10, surv_annuity_rate=0.6)(
                  CASES.committed().loc[[16]])
    opening = _by_hand(row.loc[16], 14)[0]
    table = pd.concat([row.assign(duration_mth=14, **opening), CASES.committed().loc[[18]],
                       row.assign(duration_mth=0, policy_count=1.0,
                                  **dict.fromkeys(STATE, 0.0))])
    table = table.set_axis(pd.RangeIndex(1, 4, name="point_id"))
    folder = CASES.inputs(tmp_path, table, edits={
        "mort_table.csv": lambda t: t[t["age"] <= 80]})
    with reading(folder, "inputs") as model:
        def frames():
            return [point(model, label).result_cf() for label in table.index]
        shipped = frames()
        assert (shipped[0].loc[:, ["claims_survivor", "zuzahlungen", "claims_death"]].sum()
                > 0.0).all()
        moved = {}
        for file, key in keys.items():
            name = getattr(model.Data, file)
            data = pd.read_csv(folder.parent / name)
            for column in data.columns.difference([*key, "provenance"]):
                data.assign(**{column: 1.1 * data[column]}).to_csv(
                    folder.parent / "changed.csv", index=False)
                setattr(model.Data, file, "changed.csv")
                moved[column] = [not a.equals(b) for a, b in zip(frames(), shipped)]
                setattr(model.Data, file, name)
        for space in (model.Projection, model.Data):
            for name, value in list(space.refs.items()):
                if type(value) in (int, float) and name == name.lower() and name != "idx":
                    more = 1.1 * value if value < 1.0 else value + 1
                    setattr(space, name, more)
                    moved[name] = [not a.equals(b) for a, b in zip(frames(), shipped)]
                    setattr(space, name, value)
        assert all(a.equals(b) for a, b in zip(frames(), shipped))
    assert sorted(sum(named, [])) == sorted(moved)
    assert {name for name, (saving, paid, _) in moved.items() if saving or paid} == {
        *reaches, *rewrites}
    assert all(moved[name][2] for name in alone) and not any(moved[n][2] for n in bounds)


def test_every_date_and_a_conversion_ahead_are_s_s(spliced):
    """What the splice leaves to this test: on every row, S's months of *Rentenbeginn*, of
    the last age and of the guarantee's end, counted from its own month 0, fall where this
    model's policy months put them; and up to *Rentenbeginn* the fund converted and the
    *Rentenfaktoren* are S's."""
    ahead = 0
    for label, policy, d in zip(spliced.table.index, spliced.table["source_policy_id"],
                                spliced.table["source_mth"]):
        s = spliced.s_point(spliced.ids[policy])
        p = point(spliced.sec, label)
        begun = p.duration_mth_init()
        assert p.ret_mth() - begun == s.ret_t() - d, label
        assert p.end_mth() - begun == p.proj_len() == s.proj_len() - d, label
        if s.ret_t() >= 0:
            assert p.gtd_end_mth() - begun == s.gtd_end_t() - d, label
        if begun <= p.ret_mth():
            ahead += 1
            for cell in ("rentenfaktor_curr", "rentenfaktor_applied", "fund_at_conv"):
                assert close(p.cells[cell](), s.cells[cell]()), (label, cell)
        else:
            assert p.rentenfaktor_curr() == p.fund_at_conv() == p.fund_at_conv_pp() == 0.0
    assert 0 < ahead < len(spliced.table)


def test_the_guarantee_of_an_annuity_in_payment_runs_from_its_rentenbeginn(
        sec_model, s_model, tmp_path):
    """Point 18 drew its first instalment in policy month 180 and is guaranteed to month
    299: in month 49 the survivors of 55 per cent of the deaths since then are paid beside
    those it opened with, and from month 50 nobody is.

    ``Basis_DE_S`` starts the guarantee of a point in payment on the valuation date, with no
    annuity running on: its point 8, three years into its annuity, would be guaranteed ten
    years more, not seven.
    """
    row, p = CASES.committed().loc[18], point(sec_model, 18)
    assert p.pols_gtd(0) == row["pols_gtd_init"] > 0.0
    dead = row["policy_count"] - p.pols_if(49)
    assert p.pols_gtd(49) == pytest.approx(row["pols_gtd_init"] + 0.55 * dead, rel=1e-13)
    assert p.pols_gtd(50) == 0.0 and p.claims(50, p.SURVIVOR) == 0.0
    assert p.claims(49, p.SURVIVOR) == pytest.approx(p.pols_gtd(49) * p.ann_mth_pp(49))
    s_table = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    s_folder = temp_inputs(tmp_path / "s", model_path("Basis_DE_S"),
                           model_points=put(8, guarantee_period_y=10)(s_table))
    table = put(8, guarantee_period_y=10, pols_gtd_init=0.02)(CASES.committed())
    with (reading(s_folder, "guaranteed") as s,
          reading(CASES.inputs(tmp_path / "sec", table), "guaranteed") as sec):
        s, p = projection(s, 8), point(sec, 8)
        assert s.gtd_end_t() == 119 and s.pols_gtd(0) == 0.0 and s.pols_gtd(119) > 0.0
        assert p.gtd_end_mth() - p.duration_mth_init() == 83
        assert p.pols_gtd(0) == 0.02 and p.pols_gtd(83) > 0.0 == p.pols_gtd(84)
        assert p.check_annuity_roll_fwd()


# ---------------------------------------------------------------------------
# What Basis_DE_S leaves out, or no report of it reads


def test_the_first_month_of_a_policy_in_force_pays_its_renewal_commission(sec_model,
                                                                          s_model):
    """S pays the *Bestandsprovision* from its month 1, which leaves out the first policy
    year's and, on a point in force, that of the *Beitrag* its month 0 collects.  Here it is
    paid: 1.5 per cent of point 6's eighteenth premium; and nothing else of S's three points
    in force differs."""
    for label, premium in ((6, 3600.0 * 1.02 ** 17 * 1.05), (7, 0.0), (8, 0.0)):
        want = projection(s_model, label).result_cf()
        assert want.at[0, "premiums"] == pytest.approx(premium, rel=1e-14)
        assert want.at[0, "commissions"] == 0.0
        want.loc[0, ["commissions", "liability_cf"]] += 0.015 * premium
        want.loc[0, "net_cf"] -= 0.015 * premium
        assert frame_mismatches(want, point(sec_model, label).result_cf(), atol=0.0) == []


def test_every_cell_of_a_year_is_s_s_whether_a_report_reads_it_or_not(sec_model, s_model):
    """The contribution with the BUZ, the reserves a death releases and the accounts inside
    a year enter no report where the riders are off, so no sweep asks S for them: here every
    policy year of every new-business twin does."""
    table = CASES.of_kind("twin")
    for label in table.index[table["duration_mth"] == 0]:
        s, p = projection(s_model, label), point(sec_model, label)
        for y in range(p.proj_len_y()):
            for cell in ("prem_total_pp", "prem_base_pp", "zuz_take_up", "alpha_zuz_pp",
                         "db_pp", "db_pu_pp", "cal_year_y"):
                assert close(p.cells[cell](y), s.cells[cell](y)), (label, cell, y)
            for timing in ("BEF_PREM", "AFT_PREM", "AFT_INT"):
                for cell in ("av_pp_at", "av_pu_at", "av_at"):
                    assert close(p.cells[cell](y, getattr(p, timing)),
                                 s.cells[cell](y, timing)), (label, cell, y, timing)
    assert point(sec_model, 11).prem_total_pp(3) == pytest.approx(
        (3600.0 * 1.02 ** 3 * 1.03 + 1500.0 * 0.7) / 0.51, rel=1e-14)


def test_a_spread_of_part_of_a_year_is_refused():
    """Instalments over four and a half years would be five, a ninth more than the charge
    they spread; S strikes them, and here the Reference is refused by name."""
    with reading(model_path(SEC), "spread", {"zill_spread_y": 4.5}) as model:
        for label in (1, 8):
            assert raised(point(model, label).proj_len) == (
                "ValueError: zill_spread_y must be a whole number of years, not 4.5")


# ---------------------------------------------------------------------------
# The checks, on a million policies

_FAULTS = (
    # The survivors' instalments are left out of the net cash flow.
    ("check_net_cf", 18, "net_cf", " - claims(t, SURVIVOR)", ""),
    # A Beitragsfreistellung takes the month's dead along; or it falls at the rate of the
    # year after.
    ("check_pols_roll_fwd", 14, "pols_freeze", " * (1.0 - mort_rate_mth(t))", ""),
    ("check_pols_roll_fwd", 14, "pols_paidup_share", "* bf_rate_y(y - 1)",
     "* bf_rate_y(y)"),
    # Who stops paying leaves the year's interest behind, or is counted in both funds.
    ("check_av_roll_fwd", 14, "av_pu_pp_at", "bf_rate_y(y - 1) * av_pp_at(y - 1, AFT_INT)",
     "bf_rate_y(y - 1) * av_pp_at(y - 1, AFT_PREM)"),
    ("check_av_roll_fwd", 14, "av_at", "* pols_paying(t_year(y))", "* pols_if(t_year(y))"),
    # The fund a policy converts lacks the Schlussueberschussanteil.
    ("check_conversion", 14, "fund_at_conv_pp", " * (1.0 + terminal_bonus_rate())", ""),
    # A death before Rentenbeginn is paid for without the rider; or something is paid that
    # is none of the three kinds.
    ("check_no_capital", 14, "claims", "\n                or surv_annuity_rate() <= 0.0",
     ""),
    ("check_no_capital", 17, "claims", "(claims(t, DEATH) + claims(t, ANNUITY)",
     "(claims(t, DEATH) + 1.01 * claims(t, ANNUITY)"),
    # The guarantee runs a month too long; or an instalment is rounded to the cent.
    ("check_annuity_roll_fwd", 18, "pols_gtd", "duration_mth(t) > gtd_end_mth()",
     "duration_mth(t) > gtd_end_mth() + 1"),
    ("check_annuity_roll_fwd", 18, "ann_mth_pp", "return ann_pp(duration(t)) / ann_freq",
     "return round(ann_pp(duration(t)) / ann_freq, 2)"),
)
"""``(check, point, cell, right, wrong)``: a fault each check is for, as the text of one
formula."""


def test_a_check_is_false_on_its_fault_for_a_million_policies(tmp_path):
    """A flow and a fund are held to a tolerance of the block's size, and what is per policy
    to one of a policy's, so that a million policies hide no fault one of them shows.

    Each fault of :data:`_FAULTS` is written into the formula of its cell, on a model read
    for the test.  An instalment rounded to the cent is wrong by less than half of one.
    """
    table = CASES.committed().loc[[14, 17, 18]]
    table = table.assign(**{c: 1e6 * table[c] for c in CASES.count_columns})
    with reading(CASES.inputs(tmp_path, table), "faulty") as model:
        checks = {name for name in model.Projection.cells
                  if name.startswith("check_") and not name.endswith("_resid")}
        assert checks == {check for check, *_ in _FAULTS}
        for label in table.index:
            p = point(model, label)
            assert all(p.cells[check]() is True for check in checks), label
        for check, label, name, right, wrong in _FAULTS:
            cells = model.Projection.cells[name]
            shipped = cells.formula.source
            assert shipped.count(right) == 1, (name, right)
            cells.formula = shipped.replace(right, wrong)
            assert point(model, label).cells[check]() is False, (check, name, wrong)
            cells.formula = shipped


# ---------------------------------------------------------------------------
# The caps


def test_mortality_is_capped_at_certain_death():
    """The table rate is clipped at 1, and the best estimate capped there, before the
    terminal age as at it: a life certain to die in a policy year dies in its last month,
    having had the year's instalments.

    ``mort_be_factor`` is set to twice the reciprocal of point 1's rate at 90;
    ``mort_base_year`` to a year the improvement runs backward from, past 1; and a factor
    that kills every block in its policy year under way leaves a *Rentenbeginn* ahead with
    nobody to convert for, and point 18's *Rentengarantiezeit* paying the survivors alone.
    """
    month = 12 * (90 - 45)
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 1).mort_rate_base(month)
    with reading(model_path(SEC), "cap", {"mort_be_factor": 2.0 / q}) as model:
        p = point(model, 1)
        rates = [p.mort_rate(t) for t in range(p.proj_len())]
        first = rates.index(1.0)
        assert first % 12 == 0 and 264 < first < month and max(rates) == rates[-1] == 1.0
        assert [p.mort_rate_mth(t) for t in range(first, first + 12)] == [0.0] * 11 + [1.0]
        assert p.pols_if(first + 11) == p.pols_if(first) > 0.0 == p.pols_if(first + 12)
        assert p.check_pols_roll_fwd() and p.check_net_cf()
    with reading(model_path(SEC), "backward", {"mort_base_year": 2200.0}) as model:
        p = point(model, 14)
        assert p.mort_rate_base(540) == 1.0 and p.mort_rate(540) == 0.85
        assert p.check_pols_roll_fwd() and p.check_annuity_roll_fwd()
    with reading(model_path(SEC), "dead", {"mort_be_factor": 1e6}) as model:
        for label, last, paid in ((1, 11, 11), (14, 6, 6), (18, 1, 49), (15, 11, 11),
                                  (24, 18, 18)):
            p, cf = point(model, label), point(model, label).result_cf()
            assert p.pols_if(last) == p.pols_death(last) == p.policy_count(), label
            assert (cf["pols_if"].iloc[last + 1:] == 0.0).all(), label
            assert (cf.iloc[paid + 1:] == 0.0).all().all(), label
            assert all(p.cells[c]() is True for c in p.cells
                       if c.startswith("check_") and not c.endswith("_resid")), label
        assert point(model, 1).ann_pp(22) == 0.0 == point(model, 1).fund_at_conv()
        p, opening = point(model, 18), CASES.committed().loc[18]
        assert [p.pols_gtd(t) for t in (2, 49)] == pytest.approx(
            [opening["pols_gtd_init"] + 0.55 * opening["policy_count"]] * 2, rel=1e-14)


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice: every value, bit for bit.

    A dozen rows at a time: the comparison holds every value of every row it is given, and
    those of the whole splice take 6 GB.
    """
    build, lines = sec_build(SEC), []
    for first in range(0, len(spliced.table), 12):
        folder = compiled_case(build, tmp_path / f"from{first}", edits=spliced.edits,
                               model_points=spliced.table.iloc[first:first + 12])
        lines += compiled_mismatches(build, folder, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months and years read each
    cache at its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 where every cap and guard binds: the table rate clipped and the best estimate
    capped; every survivor eligible; a *Zillmerung* of one instalment; a *Beitragsfrei-
    stellung* that leaves nobody paying, so that the paid-up share is 1; tables that have
    run out; and a point that stands for no policy."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[1, 5, 7, 12, 14, 15, 17, 18, 24]]
    table = put(12, policy_count=0.0)(table)
    edits = {BEHAVIOUR: lambda t: t[t["dur"] <= 13].assign(
                 bf_rate=t["bf_rate"].where(t["dur"] < 13, 1.0)),
             SURPLUS: lambda t: t[t["t"] <= 2]}
    folder = compiled_case(build, tmp_path / "caps", model_points=table, edits=edits)
    refs = {"mort_be_factor": 1.6, "mort_base_year": 2120.0, "elig_surv_prob": 1.0,
            "zill_spread_y": 1.0}
    with reading(folder, "caps", refs) as model:
        p = point(model, 14)
        rates = [(p.mort_rate_base(t), p.mort_rate(t)) for t in range(p.proj_len())]
        assert max(rates) == (1.0, 1.0) and any(b < 1.0 == q for b, q in rates)
        assert p.pols_paidup_share(13) == 1.0 and p.pols_paying(200) == 0.0
        assert point(model, 12).ann_pp(15) == 0.0
    lines = compiled_mismatches(build, folder, refs=refs, also=_basis_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Basis_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Basis_DE_SEC
