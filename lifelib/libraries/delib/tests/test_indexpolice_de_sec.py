"""Index_DE_SEC: the Indexpolice in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the policy year under way, whose premium is behind and whose credits are
ahead; what of today's declaration reaches a policy, and when; the index path every policy
shares and the election each keeps; the floor under the surrender value, the guarantee and
the caps; and C4, the compiled model against modelx, on the splice grid, at the contract's
extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.5).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import dataclasses
import math

import numpy as np
import pandas as pd
import pytest

from de_registry import model_path, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    SEC_FULL, Cases, SecTests, Spliced, cases, close, point, put, raised, reading, s_model,
    sec_model, spliced)
from de_sec_support import (
    _index_c4_also, compiled_case, compiled_mismatches, frame_mismatches)

SEC = "Index_DE_SEC"
FILE = "model_point_table_sec.csv"
RETURNS, PARAMS = "index_return_table.csv", "index_param_table.csv"
SURPLUS, ELECTION = "surplus_rate_table.csv", "election_table.csv"
MORT, LAPSE, FREQ = "mort_table.csv", "lapse_table.csv", "freq_load_table.csv"
MONTHS = [f"m{m:02d}" for m in range(1, 13)]


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * proj["proj_len_y_max"] + data["future_horizon_mth"] + 2
    k = proj["proj_len_y_max"] + 2
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 13), ("k", "m"): (k, 13)}


def _ten_more_years(table):
    """An edit of a table on the valuation clock: its first ten years again after its last,
    for a policy issued ten years after the valuation date."""
    more = table[table["t"] < 10]
    return pd.concat([table, more.assign(t=more["t"] + table["t"].max() + 1)],
                     ignore_index=True)


LONGER = {name: _ten_more_years for name in (RETURNS, PARAMS, SURPLUS)}


def _extremes():
    """The longest frames the contract allows: forty years to *Rentenbeginn*, from 25 to 65
    under a Cap and from 30 to 70 under a Quote, each issued at the valuation date and 120
    months after it."""
    table = CASES.committed()
    cap = table.loc[[1]].assign(entry_age=25, ann_start_age=65, prem_term_y=40)
    quote = table.loc[[3]].assign(entry_age=30, ann_start_age=70, prem_term_y=40)
    rows = pd.concat([cap, quote, cap.assign(duration_mth=-120),
                      quote.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), LONGER


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _by_year(table):
    """The Caps and Quotes with a level of their own each year, so that a year read out of
    place shows: the shipped ones are level."""
    step = 1.0 + 0.05 * (table["t"] % 7)
    return table.assign(cap=table["cap"] * step, quote=table["quote"] * step)


def _own_paths(table):
    """Each row whose month 0 is not S's on the index path S carries there, and the two
    files with those paths added.

    S reads a path from issue and SEC from the valuation date, so the path of a row at S's
    month ``d`` is S's moved ``d`` months, and its Caps and Quotes are S's moved by the
    *Indexjahre* begun before the valuation date.  What the move leaves without a number, a
    month S has not reached or one before issue, holds one that would show.
    """
    returns = pd.read_csv(CASES.folder / RETURNS)
    params = _by_year(pd.read_csv(CASES.folder / PARAMS))
    paths = {name: rows.sort_values("t")[MONTHS].to_numpy().ravel()
             for name, rows in returns.groupby("index_id")}
    declared = {name: rows.sort_values("t")[["cap", "quote"]].to_numpy()
                for name, rows in params.groupby("index_id")}
    ids, more_returns, more_params = [], {}, {}
    for name, d in zip(table["index_id"], table["source_mth"]):
        own = name if d == 0 else f"{name}-{'M' if d > 0 else 'F'}{abs(d)}"
        ids.append(own)
        if d == 0 or own in more_returns:
            continue
        path, by_year = paths[name], declared[name]
        years = len(by_year) + max(-d // 12 + 1, 0)
        month, year = np.arange(12 * years) + d, np.arange(years) - (-d // 12)
        there = (month >= 0) & (month < len(path))
        months = np.full(12 * years, 0.5)
        months[there] = path[month[there]]
        there = (year >= 0) & (year < len(by_year))
        shifted = np.full((years, 2), 0.9)
        shifted[there] = by_year[year[there]]
        more_returns[own] = pd.DataFrame(months.reshape(-1, 12), columns=MONTHS).assign(
            index_id=own, t=range(years))
        more_params[own] = pd.DataFrame(shifted, columns=["cap", "quote"]).assign(
            index_id=own, t=range(years))
    return table.assign(index_id=ids), {
        RETURNS: pd.concat([returns, *more_returns.values()], ignore_index=True),
        PARAMS: pd.concat([params, *more_params.values()], ignore_index=True)}


IN_FORCE, LATER = "on a policy in force", "part-way through a policy year after the first"
BY_CAP = "part-way through an Indexjahr its Cap pays"
BY_QUOTE = "part-way through an Indexjahr its Quote pays"
YEARS_0, YEARS_1 = ("a whole number of years, 0 or more",
                    "a whole number of years, 1 or more")
ACCOUNT = ("av_pp_init", "av_min_pp_init", "guar_locked_init", "prem_paid_init",
           "freq_load_init")
YEAR = ("index_base_pp_init", "surplus_rate_init", "index_cap_init", "index_quote_init",
        "index_sum_init", "index_return_year_init")


def _blank(*columns):
    """``{column: None}``, what :attr:`Cases.unread` writes."""
    return dict.fromkeys(columns)


CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).  The
    # acquisition charge above its cap, and taken over three years, so that the § 169 Abs. 3
    # account, which takes it over five, stands above the policy's own and floors its
    # surrender value.  And a current Rentenfaktor above the guaranteed one.
    refs={"exp_infl": 0.0, "acq_cost_rate": 0.03, "zill_years": 3.0,
          "rentenfaktor_curr": 30.0},
    edits={PARAMS: _by_year, SURPLUS: _ten_more_years},
    sec_inputs=_own_paths,
    # Branches S's own points leave: a paying term shorter than either spread, half of each
    # arm under the Quote, and a death benefit its floor sets for years; a single premium
    # part-way to the sichere Verzinsung, taken as an annuity; and a guarantee that binds
    # under a Stornoabzug, on a policy issued at the shortest Aufschubdauer.
    variants={101: (4, {"policy_id": "IDX-V00101", "payoff_form": "quote",
                        "index_id": "houseidx_vol5", "elect_id": "half_half",
                        "prem_term_y": 2, "death_min_rate": 1.25, "surr_charge_on": 0}),
              102: (7, {"policy_id": "IDX-V00102", "elect_id": "switch_at_15",
                        "entry_age": 45, "ann_option": "annuity"}),
              103: (6, {"policy_id": "IDX-V00103", "ann_start_age": 62, "prem_term_y": 12,
                        "guar_level": 1.0, "elect_id": "always_safe", "guar_rate": 0.0})},
    splices=((1, 1), (1, 11), (1, 101), (2, 34), (3, 41), (4, 12), (5, 100), (6, 13),
             (7, 30), (8, 100), (9, 71), (9, 143), (10, 185), (12, 443), (13, 150),
             (101, 7), (101, 25), (102, 185), (103, 71),
             # the full grid's
             (1, 12), (1, 13), (1, 59), (2, 125), (2, 323), (3, 12), (4, 3), (4, 383),
             (5, 263), (6, 179), (7, 1), (7, 12), (7, 143), (8, 323), (9, 60), (10, 179),
             (10, 180), (11, 17), (12, 6), (13, 71), (101, 24), (102, 180), (103, 143)),
    futures=((1, 1), (4, 120), (3, 13), (7, 5), (12, 24), (101, 40)),
    full=frozenset({(1, 12), (1, 13), (1, 59), (2, 125), (2, 323), (3, 12), (4, 3),
                    (4, 383), (5, 263), (6, 179), (7, 1), (7, 12), (7, 143), (8, 323),
                    (9, 60), (10, 179), (10, 180), (11, 17), (12, 6), (13, 71), (101, 24),
                    (102, 180), (103, 143), (7, -5), (12, -24), (101, -40)}),
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_LAPSE"),
           "claims": ("DEATH", "LAPSE", "MATURITY")},
    # A restated row has an index path of its own (_own_paths); it opens on S's state at its
    # own month and not at S's month 0, and in a policy year of its own.  The ratio is over
    # the policy years of each model's own frame.  And S's sweep reads the index by policy
    # year in the month after Rentenbeginn too, where SEC has none.  Two tests below compare
    # the last three with S's, year by year.
    splice_exempt=frozenset({"index_id", "av_pp_init", "guar_locked_init", "prem_paid_init",
                             "k_start", "index_budget_ratio", "index_return",
                             "index_return_capped"}),
    policy_years="k",
    # In the policy year under way the premium, the charges on it and the charge on the
    # account are behind the valuation date; the accounts, the premiums paid and the
    # guarantee on them are at that date and no longer at the anniversary; and the policies
    # are those in force at it, their exits those after it.
    # test_the_policy_year_under_way_is_s_s_from_there_on compares each of them.
    year_exempt=frozenset({
        "prem_base_pp", "prem_gross_pp", "prem_charge_acq_pp", "prem_charge_acq_min_pp",
        "prem_charge_adm_pp", "prem_to_av_pp", "prem_to_av", "av_charge_pp", "av_charge",
        "av_pp", "av_pp_at", "av_min_pp", "av_min_pp_at", "prem_paid_pp", "guar_floor_pp",
        "guar_cap_pp", "av", "av_at", "guar_int", "pols_death_year", "pols_lapse_year",
        "av_released"}),
    annual=frozenset({"result_cf_annual", "result_index"}),
    # av_at counts policies too, and no report or check reads it: a test below does.
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_if_y", "pols_death", "pols_lapse", "pols_maturity", "pols_death_year",
        "pols_lapse_year", "pols_surv_year_end", "premiums", "claims", "expenses", "net_cf",
        "liability_cf", "prem_to_av", "av_charge", "guar_int", "surplus_credit",
        "index_credit", "av", "av_released"}),
    valuation_clock=("inflation_factor",),
    held=((FREQ, lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_gross_pp", (0,)), ("premiums", (0,)))),
          ("acq_expense_rate", 0.03, (("exp_acq_pp", (0,)), ("expenses", (0,))))),
    columns={
        "policy_count": ("a number, 0 or more", (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS_0, (-1,)),
        "ann_start_age": (YEARS_0, (-1,)),
        "prem_gross_pp": ("a number above 0", (0.0, -1.0)),
        "prem_term_y": (YEARS_1, (0,)),
        "guar_level": ("a number from 0 to 1", (-0.1, 1.1, 90.0)),
        "guar_rate": ("a number from 0 to 1", (-0.1, 1.1, 2.75)),
        "death_min_rate": ("a number from 0 to 2", (-0.1, 2.1, 50.0)),
        "surr_charge_on": ("0 or 1", (-1, 2, 0.5)),
        "av_pp_init": (f"a number above 0 {IN_FORCE}", (0.0, -1.0)),
        "av_min_pp_init": (f"a number above 0 {IN_FORCE}", (0.0, -1.0)),
        "guar_locked_init": (f"a number, 0 or more, {IN_FORCE}", (-1.0,)),
        "prem_paid_init": (f"a number above 0 {IN_FORCE} with a guar_level", (0.0, -1.0)),
        "freq_load_init": ("a number from 1 to 2 while a premium is still to fall due",
                           (0.0, 0.05, 2.1, 105.0)),
        "index_base_pp_init": (f"a number above 0 {LATER}", (0.0, -1.0)),
        "surplus_rate_init": (
            "a number from 0 to 1 part-way through a policy year with a sichere Verzinsung",
            (-0.1, 1.1, 2.5)),
        "index_cap_init": (f"a number above 0 and at most 1 {BY_CAP}", (0.0, 1.1, 3.0)),
        "index_quote_init": (f"a number above 0 and at most 10 {BY_QUOTE}",
                             (0.0, 10.1, 60.0)),
        "index_sum_init": (f"a number from -1 to 1 {BY_CAP}", (-1.1, 1.1, 5.85)),
        "index_return_year_init": (f"a number from -1 to 1 {BY_QUOTE}", (-1.1, 1.1, 7.57)),
    },
    read_on={**dict.fromkeys(ACCOUNT, (8, 13)), "index_base_pp_init": (15, 16),
             "surplus_rate_init": (21, 22), "index_cap_init": (15, 20),
             "index_quote_init": (16, 17), "index_sum_init": (15, 20),
             "index_return_year_init": (16, 17)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past Rentenbeginn", put(1, prem_term_y=28),
         f"{FILE}: prem_term_y must be at most ann_start_age less entry_age; it is not at "
         "point_id [1]"),
        ("credits the account does not hold", put(8, guar_locked_init=50_501.0),
         f"{FILE}: guar_locked_init must be at most av_pp_init, which holds every credit; "
         "it is not at point_id [8]"),
        ("a shadow no spread explains", put(8, av_min_pp_init=58_601.0),
         f"{FILE}: av_min_pp_init must be at most av_pp_init and a twentieth of the "
         "Beitragssumme; it is not at point_id [8]"),
        ("more premiums than have fallen due", put(15, prem_paid_init=24_000.0),
         f"{FILE}: prem_paid_init and the premiums still to fall due must be at most the "
         "Beitragssumme, prem_gross_pp times prem_term_y; it is not at point_id [15]"),
        ("a base the account does not hold", put(15, index_base_pp_init=23_051.0),
         f"{FILE}: index_base_pp_init must be at most av_pp_init, which holds it; it is "
         "not at point_id [15]"),
        ("capped months that sum past their Cap", put(15, index_sum_init=0.1501),
         f"{FILE}: index_sum_init must be at most index_cap_init for each month of the "
         "Indexjahr behind the valuation date; it is not at point_id [15]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in ACCOUNT + YEAR),
        *((f"{column} in the first policy year", put(18, **{column: 0.5}),
           f"{FILE}: {column} must be 0 in the first policy year; it is not at point_id "
           "[18]")
          for column in ("guar_locked_init", "index_base_pp_init")),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a premium form that is neither", put(5, prem_form="flexible"),
         f"{FILE}: prem_form must be level or single; it is not at point_id [5]"),
        ("a single premium paid twice", put(7, prem_term_y=2),
         f"{FILE}: prem_term_y must be 1 on a single point; it is not at point_id [7]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         f"{FREQ} has no row for the prem_freq of point_id [5]"),
        ("a payoff design that is neither", put(5, payoff_form="corridor"),
         f"{FILE}: payoff_form must be cap or quote; it is not at point_id [5]"),
        ("an index with no path", put(5, index_id="eqidx"),
         f"{RETURNS} has no path for the index_id of point_id [5]"),
        ("an election with no path", put(5, elect_id="never"),
         f"{ELECTION} has no election for the elect_id of point_id [5]"),
    ),
    tables=(
        ("returns without a month", RETURNS, lambda t: t.drop(columns="m07"),
         f"{RETURNS} has no m07 column"),
        ("no returns at all", RETURNS, lambda t: t.iloc[:0], f"{RETURNS} has no rows"),
        ("a blank index id", RETURNS, _cell("index_id", None, 5),
         f"{RETURNS}: index_id must not be blank; it is on line [5]"),
        ("a return below -1", RETURNS, _cell("m03", math.nextafter(-1.0, -2.0), 6),
         f"{RETURNS}: m03 must be a number from -1 to 1; it is not on line [6]"),
        ("a return in per cent", RETURNS, _cell("m12", 1.37, 7),
         f"{RETURNS}: m12 must be a number from -1 to 1; it is not on line [7]"),
        ("a year of returns missing", RETURNS, lambda t: t.drop(index=9),
         f"{RETURNS}: the years t of index eqidx_vol17 must run from 0 without a gap or a "
         "repeat"),
        ("returns that stop at year 20", RETURNS, lambda t: t[t["t"] < 20],
         f"point_id 1: {RETURNS} has no return of its index at month t = 240"),
        ("no Quotes", PARAMS, lambda t: t.drop(columns="quote"),
         f"{PARAMS} has no quote column"),
        ("no Caps and Quotes at all", PARAMS, lambda t: t.iloc[:0],
         f"{PARAMS} has no rows"),
        ("Caps for a blank index", PARAMS, _cell("index_id", None),
         f"{PARAMS}: index_id must not be blank; it is on line [2]"),
        ("a Cap of nothing", PARAMS, _cell("cap", 0.0, 3),
         f"{PARAMS}: cap must be a number above 0 and at most 1; it is not on line [3]"),
        ("a Quote in per cent", PARAMS, _cell("quote", 60.0, 4),
         f"{PARAMS}: quote must be a number above 0 and at most 10; it is not on line [4]"),
        ("a year of Caps twice", PARAMS, _cell("t", 2, 5),
         f"{PARAMS}: the years t of index eqidx_vol17 must run from 0 without a gap or a "
         "repeat"),
        ("an index without Caps", PARAMS, lambda t: t[t["index_id"] != "houseidx_vol5"],
         f"{PARAMS} has no Cap and Quote for the index_id of point_id [3, 17]"),
        ("Caps that stop at year 20", PARAMS, lambda t: t[t["t"] < 20],
         f"point_id 1: {PARAMS} has no Cap of its index at t = 20"),
        ("Quotes that stop at year 20", PARAMS,
         lambda t: t[(t["index_id"] != "houseidx_vol5") | (t["t"] < 20)],
         f"point_id 3: {PARAMS} has no Quote of its index at t = 20"),
        ("a declaration without its column", SURPLUS,
         lambda t: t.drop(columns="surplus_rate"), f"{SURPLUS} has no surplus_rate column"),
        ("no declaration at all", SURPLUS, lambda t: t.iloc[:0], f"{SURPLUS} has no rows"),
        ("a declaration in per cent", SURPLUS, _cell("surplus_rate", 2.5, 4),
         f"{SURPLUS}: surplus_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of the declaration missing", SURPLUS, lambda t: t.drop(index=3),
         f"{SURPLUS}: the years t must run from 0 without a gap or a repeat"),
        ("a declaration that stops at year 20", SURPLUS, lambda t: t.head(20),
         f"point_id 1: {SURPLUS} has no rate at t = 20"),
        ("elections without their share", ELECTION, lambda t: t.drop(columns="w"),
         f"{ELECTION} has no w column"),
        ("no elections at all", ELECTION, lambda t: t.iloc[:0], f"{ELECTION} has no rows"),
        ("a blank election id", ELECTION, _cell("elect_id", None),
         f"{ELECTION}: elect_id must not be blank; it is on line [2]"),
        ("a share past 1", ELECTION, _cell("w", math.nextafter(1.0, 2.0), 3),
         f"{ELECTION}: w must be a number from 0 to 1; it is not on line [3]"),
        ("a year of an election missing", ELECTION, lambda t: t.drop(index=0),
         f"{ELECTION}: the policy years t of election always_index must run from 0 without "
         "a gap or a repeat"),
        ("elections that stop at year 20", ELECTION, lambda t: t[t["t"] < 20],
         f"point_id 1: {ELECTION} has no share of its election at t = 20"),
        ("mortality without a rate column", MORT, lambda t: t.drop(columns="qx"),
         f"{MORT} has no qx column"),
        ("no mortality at all", MORT, lambda t: t.iloc[:0], f"{MORT} has no rows"),
        ("a mortality sex that is neither", MORT, _cell("sex", "X", 6),
         f"{MORT}: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", MORT, _cell("age", 151, 7),
         f"{MORT}: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", MORT, _cell("qx", math.nextafter(1.0, 2.0), 8),
         f"{MORT}: qx must be a number from 0 to 1; it is not on line [8]"),
        ("a gap in the ages", MORT, lambda t: t.drop(index=9),
         f"{MORT}: the ages of sex M must run from 20 to 100 without a gap or a repeat"),
        ("mortality that stops at 60", MORT, lambda t: t[t["age"] <= 60],
         f"point_id 1: {MORT} has no rate at age 61"),
        ("mortality that starts at 31", MORT, lambda t: t[t["age"] > 30],
         f"point_id 12: {MORT} has no rate at age 30"),
        ("surrenders without their column", LAPSE, lambda t: t.drop(columns="lapse_rate"),
         f"{LAPSE} has no lapse_rate column"),
        ("no surrenders at all", LAPSE, lambda t: t.iloc[:0], f"{LAPSE} has no rows"),
        ("a surrender rate below 0", LAPSE, _cell("lapse_rate", -0.01, 4),
         f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of surrenders missing", LAPSE, lambda t: t.drop(index=0),
         f"{LAPSE}: the policy years t must run from 0 without a gap or a repeat"),
        ("surrenders that stop at year 20", LAPSE, lambda t: t.head(20),
         f"point_id 1: {LAPSE} has no rate at t = 20"),
        ("surcharges without their column", FREQ, lambda t: t.drop(columns="freq_load"),
         f"{FREQ} has no freq_load column"),
        ("a Zahlweise twice", FREQ, lambda t: pd.concat([t, t.head(1)]),
         f"{FREQ}: prem_freq must appear once; it does not at prem_freq ['annual']"),
        ("a surcharge without its 1", FREQ, _cell("freq_load", 0.02, 3),
         f"{FREQ}: freq_load must be a number from 1 to 2; it is not at prem_freq "
         "['half_yearly']"),
    ),
    # Point 7 pays a single premium, so no paying term is in the way of its ages.
    not_issued=(
        ("a life under 25", 7, {"entry_age": 24},
         "entry_age 24 is below entry_age_min, 25"),
        ("a life past 55", 7, {"entry_age": 56},
         "entry_age 56 is above entry_age_max, 55"),
        ("a Rentenbeginn before 62", 7, {"ann_start_age": 61},
         "ann_start_age 61 is below ann_start_age_min, 62"),
        ("a Rentenbeginn past 70", 7, {"ann_start_age": 71},
         "ann_start_age 71 is above ann_start_age_max, 70"),
        ("an Aufschubdauer of eleven years", 7, {"ann_start_age": 66},
         "an Aufschubdauer of 11 years is below proj_len_y_min, 12"),
        ("an Aufschubdauer of forty-one", 7, {"entry_age": 25, "ann_start_age": 66},
         "an Aufschubdauer of 41 years is above proj_len_y_max, 40"),
        ("in force past its Rentenbeginn", 8, {"duration_mth": 324},
         "duration_mth 324 is at or past Rentenbeginn, policy month 324"),
    ),
    # At an anniversary and part-way; the Cap, the Quote, both arms and the safe one; the
    # first policy year; a premium that is over; and one issued later.
    sampled=(1, 8, 15, 16, 18, 19, 21, 22, 23, 24),
    # A quarter less of these is no state, or moves nothing where it is: the account may not
    # stand below its shadow by that much, which floors a surrender value only from above;
    # the ledger and the premiums paid matter where the guarantee binds; no surcharge is
    # below 1; and the declared rate is a cash flow's under the sichere Verzinsung alone.
    moves={"av_pp_init": (8, 49_000.0), "av_min_pp_init": (8, 51_000.0),
           "guar_locked_init": (8, 50_000.0), "prem_paid_init": (20, 16_200.0),
           "freq_load_init": (8, 1.1), "surplus_rate_init": (21, 0.02),
           "index_quote_init": (16, 0.45), "index_return_year_init": (16, 0.05)},
    unread=(
        ("a surcharge on a single premium paid", 19, {}, _blank("freq_load_init")),
        ("a surcharge past the paying term", 23, {}, _blank("freq_load_init")),
        ("an Indexjahr at an anniversary", 14, {}, _blank(*YEAR)),
        ("an Indexjahr in the first policy year", 18, {}, _blank(*YEAR)),
        ("the Quote of a Cap policy", 15, {},
         _blank("surplus_rate_init", "index_quote_init", "index_return_year_init")),
        ("the Cap of a Quote policy", 16, {},
         _blank("surplus_rate_init", "index_cap_init", "index_sum_init")),
        ("either under the sichere Verzinsung", 21, {}, _blank(*YEAR[2:])),
        ("a text where nothing is read", 15, {}, {"index_quote_init": "n/a"}),
        ("premiums paid without a guarantee", 8, {"guar_level": 0.0},
         _blank("prem_paid_init")),
        ("an opening state on new business", 1, {}, _blank(*ACCOUNT, *YEAR)),
        ("an opening state before issue", 24, {}, _blank(*ACCOUNT, *YEAR)),
        ("a Zahlweise today's tariff has not", 8, {}, {"prem_freq": "weekly"}),
    ),
    past="Rentenbeginn",
    sizes=_sizes,
    extremes=_extremes,
    stale=("exp_infl", 0.5, "expenses", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The policy year under way


def _restated(spliced, futures=False):
    """``(case, S's ItemSpace, SEC's, S's month at t = 0)`` of the splice's restated rows,
    and of its points issued later: those of the default grid, or of the full one."""
    cases_ = [("derived", p, d) for p, d in CASES.splices]
    cases_ += [("future", p, -k) for p, k in CASES.futures if futures]
    for kind, p, d in cases_:
        if SEC_FULL or (p, d) not in CASES.full:
            yield (p, d), spliced.s_point(p), spliced.row(kind, p, d)[0], d


def test_the_policy_year_under_way_is_s_s_from_there_on(spliced):
    """In the policy year a policy is valued part-way through, what fell due as it began is
    zero, every balance stands where S's stood after it, and what is to come is S's.

    S gives that year whole.  Its premium, the charges on it and the charge on the account
    are behind the valuation date, so both accounts are S's after them at the three instants
    up to them, and S's own at the two still to come; the premiums paid and the guarantee on
    them hold that year's; the interest is the year's whole, on the policies in force at the
    valuation date; and the exits are those of the months left.  These are the cells of
    ``Cases.year_exempt``.
    """
    behind = ("prem_base_pp", "prem_gross_pp", "prem_charge_acq_pp",
              "prem_charge_acq_min_pp", "prem_charge_adm_pp", "prem_to_av_pp", "prem_to_av",
              "av_charge_pp", "av_charge")
    found, years = [], 0
    for case, s, p, d in _restated(spliced):
        k = d // 12
        assert p.k_start() == k and p.is_opening_year_y(k) is (d % 12 > 0), case
        assert not any(p.is_opening_year_y(y) for y in (k - 1, k + 1)), case
        if d % 12 == 0:
            continue
        years += 1
        n, left = s.pols_if(d), range(d, 12 * k + 12)
        deaths, lapses = (sum(s.cells[c](t) for t in left)
                          for c in ("pols_death", "pols_lapse"))
        want = {(name,): 0.0 for name in behind}
        for timing in ("BEF_PREM", "AFT_PREM", "AFT_CHARGE", "AFT_GUAR", "AFT_CREDIT"):
            then = "AFT_CHARGE" if timing in ("BEF_PREM", "AFT_PREM") else timing
            code = getattr(p, timing)
            want["av_pp_at", code] = s.av_pp_at(k, then)
            want["av_at", code] = s.av_pp_at(k, then) * n
            want["av_min_pp_at", code] = s.av_min_pp_at(k, then)
        want |= {
            ("av_pp",): s.av_pp_at(k, "AFT_CHARGE"),
            ("av_min_pp",): s.av_min_pp_at(k, "AFT_CHARGE"),
            ("av",): s.av_pp_at(k, "AFT_CHARGE") * n,
            ("prem_paid_pp",): s.prem_paid_pp(k + 1),
            ("guar_floor_pp",): s.guar_floor_pp(k + 1),
            ("guar_cap_pp",): s.guar_floor_pp(k + 1) + s.credit_cum_pp(k),
            ("pols_if_y",): n, ("guar_int",): s.guar_int_pp(k) * n,
            ("pols_death_year",): deaths, ("pols_lapse_year",): lapses,
            ("av_released",): (s.av_pp_at(k, "AFT_GUAR") * (deaths + lapses)
                               + s.av_pp(k + 1) * s.pols_maturity(12 * k + 11))}
        assert {name for name, *_ in want} - {"pols_if_y"} == CASES.year_exempt
        for (name, *code), value in want.items():
            got = p.cells[name](k, *code)
            if not close(got, value):
                found.append(f"{case}: {name}{(k, *code)} is {got!r}, S's {value!r}")
    assert years > 10 and not found, "\n".join(found)


def test_the_account_in_force_is_the_account_per_policy_on_its_own_count(spliced):
    """``av_at``, which no report reads, is ``av_pp_at`` on the policies the policy year
    opens with, S's at every instant of every later year."""
    for case, s, p, d in _restated(spliced, futures=True):
        for k in range(p.k_start() + (d > 0), p.proj_len_y()):
            for timing in ("BEF_PREM", "AFT_PREM", "AFT_CHARGE", "AFT_GUAR", "AFT_CREDIT"):
                got = p.av_at(k, getattr(p, timing))
                assert got > 0.0 or (k, timing) == (0, "BEF_PREM"), (case, k, timing)
                assert close(got, s.av_at(k, timing)), (case, k, timing)


def test_the_index_months_are_s_s_and_those_behind_are_refused(spliced):
    """By policy year and month of the *Indexjahr*, the index and the capped index are S's
    from the valuation date to *Rentenbeginn*; and a month behind it, which the path does
    not hold, is refused by name rather than read from the path's own first year."""
    for case, s, p, d in _restated(spliced, futures=True):
        label = p.point_id()
        for k in range(p.k_start(), p.proj_len_y()):
            for m in range(1, 13):
                if 12 * k + m - 1 < d:
                    for cell in (p.index_return, p.index_return_capped):
                        assert raised(cell, k, m) == (
                            f"ValueError: point_id {label}: month {m} of Indexjahr {k} is "
                            "behind the valuation date"), (case, k, m)
                    continue
                assert p.index_return(k, m) == s.index_return(k, m), (case, k, m)
                assert p.index_return_capped(k, m) == s.index_return_capped(k, m), (
                    case, k, m)


def test_the_budget_ratio_is_of_the_policy_years_left(spliced):
    """``index_budget_ratio`` divides the credits of the projection's policy years by their
    budgets, the one under way whole; S's by the whole contract's."""
    parted = 0
    for case, s, p, d in _restated(spliced, futures=True):
        years = range(p.k_start(), p.proj_len_y())
        budget = sum(s.opt_budget_pp(k) for k in years)
        credit = sum(s.index_credit_pp(k) for k in years)
        want = credit / budget if budget > 0.0 else 0.0
        assert close(p.index_budget_ratio(), want), (case, p.index_budget_ratio(), want)
        parted += not close(want, s.index_budget_ratio(), 1e-3)
    assert parted > 5
    for label, s_point in ((8, 8), (13, 13)):
        twin = spliced.row("twin", s_point, None)[0]
        assert close(twin.index_budget_ratio(),
                     spliced.s_point(s_point).index_budget_ratio()), label


@pytest.mark.parametrize("label", (15, 16, 17, 19))
def test_an_opening_state_is_what_the_files_give(label):
    """The opening columns of four rows, worked out here from the input files and the tariff
    of ``technical-notes.md``, no cell of either model read.

    The generator reads them off ``Index_DE_S``, so what the splice compares them with is
    the model they come from.  The four are valued part-way through an *Indexjahr*, under
    the Cap and the Quote, on level premiums and a single one.
    """
    row = CASES.committed().loc[label]
    k0, behind = divmod(int(row["duration_mth"]), 12)
    def path(name, columns):
        table = pd.read_csv(CASES.folder / name)
        return table[table["index_id"] == row["index_id"]].sort_values("t")[columns]
    returns, declared = path(RETURNS, MONTHS), path(PARAMS, ["cap", "quote"])
    premium, term = row["prem_gross_pp"], int(row["prem_term_y"])
    account = ledger = paid = base = 0.0
    for k in range(k0 + 1):
        base, due = account, premium if k < term else 0.0
        spread = min(5, term)
        charge = 0.025 * premium * term / spread if k < spread else 0.0
        account = (account + due - charge - 0.03 * due) * (1.0 - 0.0025)
        paid += due
        if k < k0:
            months, (cap, quote) = returns.iloc[k], declared.iloc[k]
            rate = (max(sum(min(r, cap) for r in months), 0.0)
                    if row["payoff_form"] == "cap"
                    else max(quote * (math.prod(1.0 + r for r in months) - 1.0), 0.0))
            ledger += rate * base
            account = account * (1.0 + row["guar_rate"]) + rate * base
    months, (cap, quote) = returns.iloc[k0, :behind], declared.iloc[k0]
    want = {"av_pp_init": account, "av_min_pp_init": account, "guar_locked_init": ledger,
            "prem_paid_init": paid, "freq_load_init": 1.0, "index_base_pp_init": base,
            "surplus_rate_init": 0.025, "index_cap_init": cap, "index_quote_init": quote,
            "index_sum_init": sum(min(r, cap) for r in months),
            "index_return_year_init": math.prod(1.0 + r for r in months) - 1.0}
    assert behind and ledger > 0.0 and set(want) == set(CASES.spec.state)
    for column, value in want.items():
        assert row[column] == pytest.approx(value, rel=1e-12, abs=1e-15), column


def test_an_extract_s_amounts_may_be_rounded_to_the_cent(tmp_path):
    """Every restated row runs with its amounts in cents and its rates to six decimals: the
    relations ``Data`` asks for leave a rounded amount room."""
    table = CASES.committed()
    amounts = [*ACCOUNT[:4], "index_base_pp_init"]
    rounded = table.assign(**{c: table[c].round(2) for c in amounts},
                           **{c: table[c].round(6) for c in YEAR[1:]})
    with (reading(model_path(SEC), "whole") as whole,
          reading(CASES.inputs(tmp_path, rounded), "cents") as cents):
        for label in table.index[table["row_kind"] == "derived"]:
            p, was = point(cents, label), point(whole, label)
            assert p.check_av_roll_fwd() and p.check_index_credit(), label
            assert frame_mismatches(was.result_cf(), p.result_cf(), rtol=1e-4) == [], label


# ---------------------------------------------------------------------------
# What is declared for a date, and what is the policyholder's own


def test_what_is_declared_today_reaches_a_policy_at_its_next_anniversary(tmp_path):
    """The declared surplus, the Cap and the Quote of an *Indexjahr* are fixed as it begins:
    halved today, they are halved for every *Indexjahr* that begins from the valuation date
    on, and the one under way closes as it would have.

    An exit is paid the balance before the year's credits, so a cash flow moves from the
    second anniversary after the valuation date on, and from the first on a policy whose
    anniversary the valuation date is.  Points 15 and 16 are under a Cap and a Quote, 21 is
    in a year of the *sichere Verzinsung*, and 8 and 14 are at an anniversary.
    """
    halved = {SURPLUS: lambda t: t.assign(surplus_rate=t["surplus_rate"] / 2),
              PARAMS: lambda t: t.assign(cap=t["cap"] / 2, quote=t["quote"] / 2)}
    with (reading(model_path(SEC), "declared") as old,
          reading(CASES.inputs(tmp_path, edits=halved), "halved") as new):
        for label in (8, 14, 15, 16, 21):
            was, now = point(old, label), point(new, label)
            k0 = was.k_start()
            begun = was.is_opening_year_y(k0)
            assert begun is (label > 14), label
            for k in range(k0, k0 + 4):
                kept = begun and k == k0
                for cell in ("surplus_rate", "index_cap", "index_quote"):
                    assert now.cells[cell](k) == was.cells[cell](k) * (
                        1.0 if kept else 0.5), (label, cell, k)
                if kept:
                    credit = was.index_credit_pp(k) + was.surplus_credit_pp(k)
                    assert credit > 0.0 and credit == (
                        now.index_credit_pp(k) + now.surplus_credit_pp(k)), label
            before, after = was.result_cf(), now.result_cf()
            first = was.t_year(k0 + 1 + begun)
            assert before.iloc[:first].equals(after.iloc[:first]), label
            assert not before.iloc[first:first + 24].equals(after.iloc[first:first + 24])


def test_a_declaration_is_read_in_the_year_an_indexjahr_begins_in(tmp_path):
    """The surplus, the Cap and the Quote are read by the year from the valuation date the
    *Indexjahr* begins in, whatever the policy's age.

    On a table that gives each year ``y`` its own level: issued at the valuation date, a
    policy's *Indexjahre* read years 0, 1, 2; at its eighth anniversary, the ninth reads
    year 0; five months past one, the next reads year 0 too, seven months on; and issued 11,
    12 and 24 months later, the first reads years 0, 1 and 2.
    """
    by_year = {SURPLUS: lambda t: t.assign(surplus_rate=0.01 + 0.001 * t["t"]),
               PARAMS: lambda t: t.assign(cap=0.02 + 0.001 * t["t"],
                                          quote=0.5 + 0.01 * t["t"])}
    table = CASES.committed()
    for label, mth in ((2, -11), (24, -12), (25, -24)):
        table = put(label, duration_mth=mth)(table)
    with reading(CASES.inputs(tmp_path, table, by_year), "by_year") as model:
        for label, k, y in ((1, 0, 0), (1, 1, 1), (1, 2, 2), (8, 8, 0), (8, 9, 1),
                            (15, 9, 0), (15, 10, 1), (2, 0, 0), (2, 1, 1), (24, 0, 1),
                            (24, 1, 2), (25, 0, 2)):
            p = point(model, label)
            assert p.val_year(k) == y, (label, k)
            assert p.surplus_rate(k) == pytest.approx(0.01 + 0.001 * y), (label, k)
            assert p.index_cap(k) == pytest.approx(0.02 + 0.001 * y), (label, k)
            assert p.index_quote(k) == pytest.approx(0.5 + 0.01 * y), (label, k)


def test_a_declaration_that_changes_each_year_splices_too(tmp_path):
    """The splice on a declared surplus that rises every year.

    The file gives it by year alone, one schedule for every policy, so the splice above
    leaves it level, where its place in the file does not show.  Here each row is run alone,
    on the file moved by its own *Indexjahre* begun before the valuation date: the safe arm,
    the switch to it, and both arms at once.
    """
    def rising(years):
        return lambda t: _ten_more_years(t).assign(
            surplus_rate=lambda t: 0.02 + 0.0005 * (t["t"] + years))
    changing = dataclasses.replace(
        CASES, edits={**CASES.edits, SURPLUS: rising(0)}, variants={}, full=frozenset(),
        splices=((10, 149), (11, 30), (12, 90), (12, 96)), futures=((11, 25),))
    pair = Spliced(changing, tmp_path / "rising")
    try:
        rows = [("derived", *case) for case in changing.splices] + [("future", 11, -25)]
        for i, (kind, s_point, d) in enumerate(rows):
            label = pair.label(kind, s_point, d)
            folder = changing.inputs(
                tmp_path / str(i), pair.table.loc[[label]],
                {**pair.edits, SURPLUS: rising(-(-d // 12))})
            s = pair.s_point(s_point)
            with reading(folder, "moved", changing.refs) as model:
                p = projection(model, 0)
                assert sum(p.surplus_credit_pp(k) for k in range(p.k_start(), 20)) > 0.0
                assert frame_mismatches(s.result_cf(), p.result_cf(), t_offset=d) == []
                more = {"policy_id", "proj_len", *changing.annual}
                assert changing.twin_faults(s, p, d, more) == []
    finally:
        pair.close()


def test_every_policy_reads_one_month_of_the_index_at_one_t(sec_model):
    """The index path is the market's: month ``t`` of the projection is month ``t`` of the
    file for every policy, whatever month of its *Indexjahr* it is in, and past
    *Rentenbeginn* none is read."""
    returns = pd.read_csv(CASES.folder / RETURNS)
    paths = {name: rows.sort_values("t")[MONTHS].to_numpy().ravel()
             for name, rows in returns.groupby("index_id")}
    months = set()
    for label, name in CASES.committed()["index_id"].items():
        p = point(sec_model, label)
        for t in range(p.t_entry(), p.proj_len()):
            assert p.index_return_mth(t) == paths[name][t], (label, t)
        assert p.index_return_mth(p.proj_len()) == 0.0
        months.add(p.index_month(p.t_entry()))
    assert len(months) > 5


def test_the_election_is_by_policy_year(sec_model, tmp_path):
    """The *Wahlrecht* is the policyholder's own path: ``switch_at_15`` leaves the index
    after fifteen policy years, whenever the valuation date falls.

    Point 10, issued at it, switches in month 180, and point 21, 185 months in, has.  The
    same policy 170 months in keeps the index for the ten months left of its fifteenth year.
    """
    table = put(21, duration_mth=170, prem_paid_init=36_000.0)(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "election") as model:
        for p, t in ((point(sec_model, 10), 180), (point(model, 21), 10)):
            assert [p.duration(t - 1), p.duration(t)] == [14, 15]
            assert [p.elect_index(k) for k in (13, 14, 15, 16)][-3:] == [1.0, 0.0, 0.0]
            assert p.opt_budget_pp(14) > 0.0 == p.surplus_credit_pp(14)
            assert p.surplus_credit_pp(15) > 0.0 == p.opt_budget_pp(15)
    p = point(sec_model, 21)
    assert p.duration(0) == 15 and p.elect_index(15) == 0.0
    assert p.index_credit_pp(15) == 0.0 < p.surplus_credit_pp(15)


def test_the_maintenance_expense_is_in_valuation_date_euros(sec_model):
    """36.00 EUR a year at the valuation date for every policy, 1.5 per cent more each year
    after it, whatever its age."""
    for label in (1, 8, 15, 22, 24):
        p = point(sec_model, label)
        for t in range(p.t_entry(), min(p.proj_len(), 40)):
            assert p.exp_maint_pp(t) == pytest.approx(36.0 * 1.015 ** (t // 12), rel=1e-14)
            if p.duration_mth(t) != 0:
                assert p.expenses(t) == pytest.approx(
                    3.0 * 1.015 ** (t // 12) * p.pols_if(t), rel=1e-14)


# ---------------------------------------------------------------------------
# The premium, the floors and the caps


def test_a_single_premium_is_billed_once(sec_model, tmp_path):
    """An *Einmalbeitrag* is due in the first policy year, so a policy in force has paid it,
    also where the valuation date is an anniversary.

    ``Index_DE_S`` bills it in the first year of its frame, so an in-force point of its own
    would pay it, and the charge on it, a second time; none of its points is one.
    """
    new = point(sec_model, 7)
    assert new.premiums(0) == 50_000.0 == new.result_cf()["premiums"].sum()
    with reading(CASES.inputs(tmp_path, put(19, duration_mth=24)(CASES.committed())),
                 "anniversary") as model:
        for p in (point(sec_model, 19), point(model, 19)):
            years = range(p.k_start(), p.proj_len_y())
            assert (p.result_cf()["premiums"] == 0.0).all()
            assert all(p.prem_charge_acq_pp(k) == p.prem_charge_acq_min_pp(k) == 0.0
                       for k in years)
            assert p.prem_paid_pp(p.proj_len_y()) == 50_000.0
            assert p.av_pp(p.k_start()) == p.av_pp_init()


def test_a_rate_of_one_falls_in_the_last_month_of_the_policy_year(tmp_path):
    """A certain death or surrender falls whole in the last month of its policy year, by the
    policy's months and not the projection's.

    Deaths are made certain at age 52, point 1's and point 15's thirteenth policy year,
    whose last month is ``t = 155`` on the one and ``t = 54``, 101 months less, on the
    other; surrenders in the eleventh, which ends at ``t = 131`` and ``t = 30``.
    """
    for case, edits, mth in (
            ("death", {MORT: lambda t: t.assign(qx=t["qx"].mask(t["age"] == 52, 1.0))},
             155),
            ("surrender", {LAPSE: lambda t: t.assign(
                lapse_rate=t["lapse_rate"].mask(t["t"] == 10, 1.0))}, 131)):
        with reading(CASES.inputs(tmp_path / case, edits=edits), case) as model:
            for label, d in ((1, 0), (15, 101)):
                p, last = point(model, label), mth - d
                rate = p.mort_rate_mth if case == "death" else p.lapse_rate_mth
                exits = p.pols_death if case == "death" else p.pols_lapse
                assert [rate(t) for t in range(last - 11, last + 1)] == [0.0] * 11 + [1.0]
                assert exits(last) > 0.0 == p.pols_if(last + 1), (case, label)
                assert p.check_pols_roll_fwd() and p.check_av_roll_fwd(), (case, label)


def test_the_five_year_spread_floors_the_surrender_value(tmp_path):
    """§ 169 Abs. 3 VVG: a surrender is paid on the higher of the policy's account and the
    account with the acquisition cost spread over five years, less the *Stornoabzug*.

    On a tariff that takes the whole charge from the first premium, 2.5 per cent of 64,800,
    point 1's account holds 708.00 after it, less the charge on the account, and the
    statutory one 2,004.00.  Point 15 brings a statutory account 700 above its own, and is
    paid on it; and one 700 below, and is not.
    """
    with reading(model_path(SEC), "zillmered", {"zill_years": 1.0}) as model:
        p = point(model, 1)
        assert p.av_pp_at(0, p.AFT_PREM) == pytest.approx(708.0)
        assert p.av_min_pp_at(0, p.AFT_PREM) == pytest.approx(2_004.0)
        assert p.cv_pp(0) == pytest.approx(0.98 * 2_004.0 * 0.9975 * 1.01, rel=1e-12)
        assert p.cv_pp(20) == pytest.approx(0.98 * p.av_min_pp_at(20, p.AFT_GUAR))
    own = CASES.committed().at[15, "av_pp_init"]
    for more, paid in ((700.0, own + 700.0), (-700.0, own)):
        table = put(15, av_min_pp_init=own + more)(CASES.committed())
        with reading(CASES.inputs(tmp_path / str(more), table), "shadow") as model:
            p = point(model, 15)
            assert p.cv_pp(8) == pytest.approx(0.98 * paid * 1.01, rel=1e-12), more
            assert p.db_pp(8) == pytest.approx(max(own * 1.01, 32_400.0), rel=1e-12)


def test_the_guarantee_at_rentenbeginn_holds_the_premiums_and_the_ledger(sec_model,
                                                                         tmp_path):
    """At *Rentenbeginn* the capital is the higher of the account and the guarantee: the
    *Garantieniveau* on every premium paid, before the valuation date and after it, and
    every credit locked in.

    On the flat path of point 20 it binds at the premiums, 12 of 2,400.  Point 8's ledger is
    raised to its whole account, 50,000, and binds with 0.9 of 27 premiums of 6,000.
    """
    p = point(sec_model, 20)
    assert p.mat_pp(11) == p.guar_cap_pp(12) == pytest.approx(28_800.0)
    assert p.av_pp(12) < 28_800.0 and p.credit_cum_pp(12) == 0.0
    with reading(CASES.inputs(tmp_path, put(8, guar_locked_init=50_000.0)(
            CASES.committed())), "locked") as model:
        p = point(model, 8)
        credits = sum(p.index_credit_pp(k) for k in range(8, 27))
        assert credits > 0.0
        assert p.mat_pp(26) == pytest.approx(0.9 * 162_000.0 + 50_000.0 + credits)
        assert p.mat_pp(26) > p.av_pp(27)
        assert p.claims(p.proj_len() - 1, p.MATURITY) == (
            p.mat_pp(26) * p.pols_maturity(p.proj_len() - 1))


def test_a_kapitalwahlrecht_that_is_neither_is_refused_where_it_is_read(tmp_path):
    """``ann_option`` selects a report of the terminal capital and no cash flow, so another
    text in it stops :func:`ann_monthly_pp` alone."""
    table = put(5, ann_option="half")(CASES.committed())
    with reading(CASES.inputs(tmp_path, table), "option") as model:
        assert point(model, 5).check_net_cf()
        assert raised(point(model, 5).ann_monthly_pp) == (
            f"ValueError: {FILE}: ann_option must be annuity or cash; it is not at "
            "point_id [5]")


def test_each_cap_of_the_tariff_binds_past_its_bound_and_not_at_it():
    """The acquisition charge is capped at ``zill_cap_rate``, and the *Rentenfaktor* is the
    greater of the two."""
    for rate, taken in ((0.02, 0.02), (0.025, 0.025), (0.04, 0.025)):
        with reading(model_path(SEC), "alpha", {"acq_cost_rate": rate}) as model:
            p = point(model, 1)
            for cell in (p.prem_charge_acq_pp, p.prem_charge_acq_min_pp):
                assert [cell(k) for k in (0, 4, 5)] == pytest.approx(
                    [taken * 64_800.0 / 5] * 2 + [0.0]), rate
    for curr, factor in ((24.0, 25.0), (25.0, 25.0), (30.0, 30.0)):
        with reading(model_path(SEC), "factor", {"rentenfaktor_curr": curr}) as model:
            p = point(model, 1)
            assert p.rentenfaktor() == factor
            assert p.ann_monthly_pp() == pytest.approx(p.mat_pp(26) / 10_000.0 * factor)
            assert point(model, 7).ann_monthly_pp() == 0.0


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_index_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_index_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 on every committed point where each cap and floor binds: a death certain at 66 for
    a woman, a surrender certain in the sixteenth policy year, the acquisition charge above
    its cap and taken at once, a death benefit above the account to the end, and a current
    *Rentenfaktor* above the guaranteed one."""
    build = sec_build(SEC)
    certain = {
        MORT: lambda t: t.assign(qx=t["qx"].mask((t["sex"] == "F") & (t["age"] == 66),
                                                 1.0)),
        LAPSE: lambda t: t.assign(lapse_rate=t["lapse_rate"].mask(t["t"] == 15, 1.0))}
    refs = {"acq_cost_rate": 0.04, "zill_years": 1.0, "rentenfaktor_curr": 30.0}
    folder = compiled_case(build, tmp_path / "caps", edits=certain,
                           model_points=CASES.committed().assign(death_min_rate=2.0))
    lines = compiled_mismatches(build, folder, refs=refs, also=_index_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Index_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Index_DE_SEC
