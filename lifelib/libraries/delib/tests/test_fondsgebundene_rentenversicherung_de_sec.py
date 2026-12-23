"""FRV_DE_SEC: the fondsgebundene Rentenversicherung in force at a valuation date, and
compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: what a point is asked for, the premium and the acquisition charge on the
policy's own calendar, the return path on the market's, a fund its charges use up, the last
month, the caps, the yield of a policy in force, and what stands beside the cash flows; and
C4, the compiled model against modelx, on the splice grid, at the contract's extremes and
where the caps bind (DELIB-SEC-PLAN.md §5, §6.4).

**The return paths.**  ``FRV_DE_S`` reads a path at the contract's policy year and this
model at the years after the valuation date, so a row restated in force at S's month ``d``
reads S's path only where that path is the same ``d // 12`` years on.  Three of the four
shipped paths are level, where it is.  On the others the splice gives each row a path of its
own, S's moved by those years (:func:`_own_paths`): S's to the month on an anniversary,
which is where the path that changes every year is spliced.

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    SEC_FULL, Cases, SecTests, cases, close, point, put, raised, reading, s_model,
    sec_model, spliced)
from de_sec_support import _frv_c4_also, compiled_case, compiled_mismatches

SEC = "FRV_DE_SEC"
FILE, PATHS = "model_point_table_sec.csv", "fund_scenario_table.csv"
MOVING = "changing"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * (proj["annuity_age_max"] - proj["entry_age_min"]) + 2
    t += data["future_horizon_mth"]
    return {"t": t, ("t", "timing"): (t, 7), ("t", "kind"): (t, 7),
            "x": proj["annuity_age_max"] + 1}


def _longer(year, to, *keys):
    """An edit of a table keyed by ``year`` that repeats its last row, or the last of each
    of ``keys``, to the year ``to``."""
    def edit(t):
        last = t.sort_values(year).groupby(list(keys), sort=False).tail(1) if keys else (
            t.sort_values(year).tail(1))
        more = [last.assign(**{year: y}) for y in range(int(t[year].max()) + 1, to + 1)]
        return pd.concat([t, *more], ignore_index=True)
    return edit


def _extremes():
    """The longest frames the contract allows: 67 years, from 18 to 85, on a monthly payer
    whose last sixty months glide and on a single premium, each issued at the valuation date
    and 120 months after it; with a return, a lapse rate and a *Rentenfaktor* for every year
    and age they reach."""
    table = CASES.committed()
    ages = {"entry_age": 18, "annuity_age": 85}
    monthly = table.loc[[8]].assign(prem_term_y=67, **ages)
    single = table.loc[[2]].assign(**ages)
    rows = pd.concat([monthly, single, monthly.assign(duration_mth=-120),
                      single.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), {
        PATHS: _longer("policy_year", 77, "scenario_id"),
        "lapse_table.csv": _longer("policy_year", 67),
        "rentenfaktor_table.csv": _longer("annuity_age", 85, "factor_id")}


def _moving(t):
    """*fund_scenario_table.csv* with a path whose return and TER change every year."""
    y = pd.Series(range(1, 51))
    return pd.concat([t, pd.DataFrame({
        "scenario_id": MOVING, "policy_year": y, "gross_return_ann": 0.09 - 0.03 * (y % 7),
        "ter_ann": 0.001 * (1 + y % 4)})], ignore_index=True)


def _own_paths(table):
    """A return path of its own for each generated row on a path that moves: S's, begun
    ``source_mth // 12`` years on, so that the row's first year is the policy year its
    month 0 lies in; or, before issue, S's after as many years as no formula reads.

    The row's ``scenario_id`` names its path, which is why the splice does not compare it.
    """
    paths = _moving(pd.read_csv(CASES.folder / PATHS))
    rates = paths.groupby("scenario_id")[["gross_return_ann", "ter_ann"]]
    level = rates.nunique().max(axis=1) == 1
    names, own = table["scenario_id"].astype(object).copy(), {}
    for label in table.index:
        scenario, years = names[label], int(table.at[label, "source_mth"]) // 12
        if level[scenario] or years == 0:
            continue
        names[label] = f"{scenario}{years:+d}"
        path = paths[paths["scenario_id"] == scenario]
        moved = path.assign(policy_year=path["policy_year"] - years)
        ahead = [path.head(1).assign(policy_year=y) for y in range(1, 1 - years)]
        moved = pd.concat([*ahead, moved[moved["policy_year"] >= 1]])
        own[names[label]] = moved.assign(scenario_id=names[label])
    edited = pd.concat([paths, *own.values()], ignore_index=True)
    return table.assign(scenario_id=names), {PATHS: lambda t: edited}


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


NUMBER, MONTHS = "a number, 0 or more", "a whole number of months, 0 or more"
YEARS = "a whole number of years, 0 or more"
RATE = "a number from 0 to 1"

CASES = Cases(
    sec=SEC,
    # The dynamic lapse on, so that every policy in force is compared with the premiums it
    # has paid; and no expense inflation, whose two clocks part on a policy in force (D7).
    refs={"expense_infl": 0.0, "lapse_dyn_beta": 0.15},
    edits={PATHS: _moving},
    sec_inputs=_own_paths,
    # Branches S's own points leave: a paid-up fund the Risikobeitrag empties, in month 115;
    # one the Stueckkosten empty, in month 89; a paying term shorter than five years, billed
    # by the quarter, under a glide; a single premium with a Zuzahlung and a Teilentnahme of
    # all it holds; and a path that changes every year, under a Beitragsdynamik billed by
    # the half-year.
    variants={101: (7, {"policy_id": "DE-FRV-V101", "entry_age": 50, "prem_pp": 60.0,
                        "prem_term_y": 17, "pup_month": 26, "charge_id": "std_high",
                        "sum_assured": 15000.0}),
              102: (7, {"policy_id": "DE-FRV-V102", "entry_age": 55, "prem_pp": 40.0,
                        "prem_term_y": 12, "pup_month": 14, "charge_id": "std_high",
                        "db_form": "fund", "sum_assured": 0.0}),
              103: (8, {"policy_id": "DE-FRV-V103", "prem_pp": 1200.0,
                        "prem_mode_months": 3, "prem_term_y": 4, "charge_id": "std_high",
                        "db_form": "pct_fund", "db_pct": 1.05, "scenario_id": "etf"}),
              104: (2, {"policy_id": "DE-FRV-V104", "db_form": "prem_return",
                        "charge_id": "std_high", "topup_month": 30, "topup_amount": 5000.0,
                        "wd_month": 50, "wd_amount": 1e6}),
              105: (10, {"policy_id": "DE-FRV-V105", "prem_pp": 900.0,
                         "prem_mode_months": 6, "scenario_id": MOVING})},
    splices=((1, 1), (1, 59), (1, 306), (2, 61), (3, 31), (4, 100), (5, 49), (6, 97),
             (7, 119), (7, 120), (8, 181), (9, 120), (9, 241), (10, 77), (12, 12), (12, 23),
             (13, 335), (101, 116), (102, 89), (103, 47), (104, 50), (105, 132),
             # the full grid's
             (1, 60), (1, 300), (2, 1), (2, 203), (3, 57), (3, 443), (4, 263), (5, 11),
             (5, 48), (6, 200), (7, 1), (7, 150), (8, 180), (8, 239), (9, 121), (9, 240),
             (10, 119), (11, 61), (12, 24), (12, 30), (13, 14), (101, 25), (101, 115),
             (102, 40), (102, 90), (103, 48), (103, 200), (104, 29), (104, 30), (104, 51),
             (105, 12), (105, 24)),
    futures=((1, 1), (3, 120), (9, 3), (12, 12), (105, 24), (2, 14), (5, 13), (7, 5),
             (103, 7), (104, 40)),
    full=frozenset({(1, 60), (1, 300), (2, 1), (2, 203), (3, 57), (3, 443), (4, 263),
                    (5, 11), (5, 48), (6, 200), (7, 1), (7, 150), (8, 180), (8, 239),
                    (9, 121), (9, 240), (10, 119), (11, 61), (12, 24), (12, 30), (13, 14),
                    (101, 25), (101, 115), (102, 40), (102, 90), (103, 48), (103, 200),
                    (104, 29), (104, 30), (104, 51), (105, 12), (105, 24), (2, -14),
                    (5, -13), (7, -5), (103, -7), (104, -40)}),
    coded={"pols_if_at": ("BEF_DECR", "AFT_DEATH", "AFT_DECR"),
           "av_pp_at": ("BEF_CHARGE", "AFT_CHARGE", "AFT_WD", "BEF_DECR"),
           "av_at": ("BEF_CHARGE", "AFT_CHARGE", "AFT_WD", "BEF_DECR"),
           "claims": ("DEATH", "LAPSE", "MATURITY")},
    # A row on a path that moves names a path of its own; and the acquisition ledger counts
    # from the valuation date, whatever the policy's age, which a test below holds.
    splice_exempt=frozenset({"scenario_id", "cum_charge_acq_pp"}),
    # Of the frame, not of a month, and compared on the twins alone: the state S opens its
    # own frame on, and the yield of the months a frame holds, which on a restated row run
    # from the valuation date.
    annual=frozenset({"unit_price_init", "units_init", "cum_prem_init", "gross_return_ref",
                      "irr_ann", "reduction_in_yield"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_maturity", "premiums", "prem_to_av", "charge_acq",
        "charge_admin_prem", "charge_admin_fund", "charge_policy_fee", "charge_risk",
        "stornoabzug", "withdrawals", "claims", "av_releases", "death_strain", "expenses",
        "commissions", "net_cf", "liability_cf"}),
    valuation_clock=("expense_maint_pp", "scenario_year"),
    held=(("expense_issue", 500.0, (("expense_acq_pp", (0,)),)),
          ("comm_acq_rate", 0.04, (("comm_acq_pp", (0,)),))),
    past="Rentenbeginn",
    text_columns=("ablauf_flag", "kapitalwahl"),
    # One of each state: issued, by the month, by the year with a Stornoabzug, and with both
    # events to come; in force, S's own; a single premium; between two annual bills; paid-up
    # over a fixed benefit; between its two events; past its paying term on the path that
    # moves; and a single premium to be issued.
    sampled=(1, 5, 9, 6, 15, 17, 18, 20, 22, 24),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": (YEARS, (-1,)),
        "annuity_age": (YEARS, (-1,)),
        "prem_term_y": ("a whole number of years, 1 or more", (0,)),
        "pup_month": (MONTHS, (-1,)),
        "prem_mode_months": ("1, 3, 6 or 12", (0, 2, 4, 24)),
        "prem_pp": (NUMBER, (-1.0,)),
        "dynamik_rate": ("a number from 0 to below 1", (-0.01, 1.0, 3.0)),
        "db_pct": ("a number from 0 to 10", (-0.1, 110.0)),
        "sum_assured": (NUMBER, (-1.0,)),
        "topup_month": (MONTHS, (-1,)),
        "topup_amount": (NUMBER, (-1.0,)),
        "wd_month": (MONTHS, (-1,)),
        "wd_amount": (NUMBER, (-1.0,)),
        "unit_price_init": ("a number above 0", (0.0, -1.0)),
        "units_init": (NUMBER, (-1.0,)),
        "cum_prem_init": (NUMBER, (-1.0,)),
    },
    read_on={"prem_term_y": (1, 4), "pup_month": (1, 4), "prem_mode_months": (1, 4),
             "dynamik_rate": (1, 4), "db_pct": (4, 12), "sum_assured": (7, 18),
             "topup_amount": (9, 23), "wd_amount": (9, 20)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past Rentenbeginn", put(1, prem_term_y=31),
         f"{FILE}: prem_term_y must be at most annuity_age less entry_age; it is not at "
         "point_id [1]"),
        ("in force without the premiums its benefit returns", put(14, cum_prem_init=0.0),
         f"{FILE}: cum_prem_init must be above 0 on a policy in force whose db_form is "
         "prem_return; it is not at point_id [14]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in ("units_init", "cum_prem_init")),
        ("a premium form that is neither", put(5, prem_form="flexibel"),
         f"{FILE}: prem_form must be laufend or einmal; it is not at point_id [5]"),
        ("a death benefit of no shape", put(5, db_form="keine"),
         f"{FILE}: db_form must be fund, prem_return, pct_fund or sum_assured; it is not "
         "at point_id [5]"),
        ("a glide that is neither on nor off", put(5, ablauf_flag="ja"),
         f"{FILE}: ablauf_flag must be True or False; it is not at point_id [5]"),
        ("a tariff with no row", put(5, charge_id="std_2027"),
         "charge_table.csv has no row for the charge_id of point_id [5]"),
        ("a return path with no rows", put(5, scenario_id="boom"),
         "fund_scenario_table.csv has no scenario for the scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="qx_tariff"), "mort_table.csv has no qx_tariff column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("qx_tariff", math.nextafter(1.0, 2.0), 8),
         f"mort_table.csv: qx_tariff must be {RATE}; it is not on line [8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages must run from 18 to 100 without a gap or a repeat"),
        ("mortality that stops at 60", "mort_table.csv", lambda t: t[t["age"] <= 60],
         "point_id 1: mort_table.csv has no rate at age 61"),
        ("mortality that starts at 31", "mort_table.csv", lambda t: t[t["age"] > 30],
         "point_id 3: mort_table.csv has no rate at age 30"),
        ("lapses without their column", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         f"lapse_table.csv: lapse_rate must be {RATE}; it is not on line [4]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("lapses that stop at year 20", "lapse_table.csv", lambda t: t.head(20),
         "point_id 1: lapse_table.csv has no rate for policy year 21"),
        ("charges without a column", "charge_table.csv",
         lambda t: t.drop(columns="stornoabzug_rate"),
         "charge_table.csv has no stornoabzug_rate column"),
        ("a blank tariff id", "charge_table.csv", _cell("charge_id", None, 3),
         "charge_table.csv: charge_id must not be blank; it is on line [3]"),
        ("a spread of no month", "charge_table.csv", _cell("alpha_spread_months", 0),
         "charge_table.csv: alpha_spread_months must be a whole number of months, 1 or "
         "more; it is not on line [2]"),
        ("Stueckkosten below 0", "charge_table.csv", _cell("policy_fee_mth", -3.0),
         f"charge_table.csv: policy_fee_mth must be {NUMBER}; it is not on line [2]"),
        ("a charge in per cent", "charge_table.csv", _cell("beta_rate", 4.0),
         f"charge_table.csv: beta_rate must be {RATE}; it is not on line [2]"),
        ("a tariff twice", "charge_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "charge_table.csv: charge_id ['std_gross'] appears more than once"),
        ("a spread shorter than a quarter", "charge_table.csv",
         _cell("alpha_spread_months", 2),
         "point_id 3: an acquisition charge spread over 2 months has no instalment on a "
         "premium paid every 3 months"),
        ("paths without a column", PATHS, lambda t: t.drop(columns="ter_ann"),
         f"{PATHS} has no ter_ann column"),
        ("a blank path id", PATHS, _cell("scenario_id", None),
         f"{PATHS}: scenario_id must not be blank; it is on line [2]"),
        ("a return of -100 per cent", PATHS, _cell("gross_return_ann", -1.0, 3),
         f"{PATHS}: gross_return_ann must be a number above -1; it is not on line [3]"),
        ("a TER in per cent", PATHS, _cell("ter_ann", 45.0, 3),
         f"{PATHS}: ter_ann must be {RATE}; it is not on line [3]"),
        ("a year of returns missing", PATHS, lambda t: t.drop(index=3),
         f"{PATHS}: the policy years of scenario base must run from 1 without a gap or a "
         "repeat"),
        ("returns that stop at year 20", PATHS, lambda t: t[t["policy_year"] <= 20],
         f"point_id 1: {PATHS} has no return for year 21"),
        ("a TER that eats the fund", PATHS,
         lambda t: _cell("ter_ann", 0.25)(_cell("gross_return_ann", -0.75)(t)),
         "point_id 1: the fund's return net of its TER in month 0, -1.0, is not above -1"),
    ),
    not_issued=(
        ("a life under 18", 1, {"entry_age": 17},
         "entry_age 17 is below entry_age_min, 18"),
        ("a Rentenbeginn past 85", 13, {"annuity_age": 86},
         "annuity_age 86 is above annuity_age_max, 85"),
        ("in force past Rentenbeginn", 6, {"duration_mth": 444},
         "duration_mth 444 is at or past Rentenbeginn, policy month 444"),
        ("a single premium with no Aufschubzeit", 2, {"annuity_age": 50},
         "duration_mth 0 is at or past Rentenbeginn, policy month 0"),
    ),
    unread=(
        ("a premium once the paying term is over", 22, {},
         {"prem_pp": None, "prem_mode_months": None, "dynamik_rate": None,
          "pup_month": None}),
        ("a premium on a paid-up policy", 18, {},
         {"prem_pp": None, "prem_mode_months": 0, "dynamik_rate": "n/a"}),
        ("a premium with no bill left", 16, {}, {"prem_pp": None, "dynamik_rate": None}),
        ("a single premium long paid", 15, {},
         {"prem_pp": None, "prem_mode_months": None, "prem_term_y": None,
          "dynamik_rate": None, "pup_month": None}),
        ("the terms of instalments on a single premium", 2, {},
         {"prem_mode_months": None, "prem_term_y": 99, "dynamik_rate": -1.0,
          "pup_month": 12}),
        ("the terms of a death benefit it has not", 1, {},
         {"db_pct": None, "sum_assured": None}),
        ("a Zuzahlung it has made", 20, {}, {"topup_amount": None}),
        ("the amounts of events it has not", 1, {},
         {"topup_amount": None, "wd_amount": "-"}),
        ("a Teilentnahme after Rentenbeginn", 1, {"wd_month": 360}, {"wd_amount": None}),
        ("what stands beside the cash flows", 1, {},
         {"sex": None, "rentenfaktor_id": None, "kapitalwahl": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_infl", 0.5, "expenses", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# What a point is asked for

# The columns some points alone read, each with the Projection cell that reads it.
ASKED = {"prem_term_y": "prem_term_y", "pup_month": "pup_month",
         "prem_mode_months": "prem_mode_months", "prem_pp": "prem_pp_base",
         "dynamik_rate": "dynamik_rate", "db_pct": "db_pct", "sum_assured": "sum_assured",
         "topup_amount": "topup_amount", "wd_amount": "wd_amount",
         "cum_prem_init": "cum_prem_init"}


def test_a_column_is_asked_for_exactly_where_a_cash_flow_reads_it(spliced, tmp_path):
    """A blank is refused on the points whose cash flows read the column, on all of them and
    on no other; and with every blank they allow, the points project as they did.

    What a cash flow reads is what ``result_cf()`` has evaluated on a fresh read, so the
    rule ``Data`` states of each column is held to the formulas and not to itself, on the
    rows of the splice: at, before and past the end of a paying term, a
    *Beitragsfreistellung*, a *Zuzahlung* and a *Teilentnahme*.  A policy not in force is
    asked for its 0 premiums paid whatever its benefit, as every opening column is.
    """
    table = spliced.table
    if not SEC_FULL:
        cut = [(spliced.ids[policy], mth) not in CASES.full
               for policy, mth in zip(table["source_policy_id"], table["source_mth"])]
        table = table[cut]
    folder = CASES.inputs(tmp_path / "asked", table, spliced.edits)
    read, was = {}, {}
    with reading(folder, "asked") as model:
        for key, label in zip(point_keys(model), table.index):
            p = projection(model, key)
            was[label] = p.result_cf()
            for column, cell in ASKED.items():
                if len(p.cells[cell]) or (column == "cum_prem_init"
                                          and table.at[label, "duration_mth"] <= 0):
                    read.setdefault(column, []).append(label)
            del p, model.Projection[key]
        for column in ASKED:
            table.assign(**{column: None}).to_csv(folder.parent / "blank.csv")
            model.Data.model_point_file = "blank.csv"
            text = raised(model.Data.model_point_table)
            assert text.startswith(f"ValueError: blank.csv: {column} must be "), text
            assert text.endswith(f"it is not at point_id {read[column]}"), text
    blank = table.astype(object)
    for column, labels in read.items():
        blank.loc[~blank.index.isin(labels), column] = None
    folder = CASES.inputs(tmp_path / "blank", blank, spliced.edits)
    with reading(folder, "blank") as model:
        for key, label in zip(point_keys(model), table.index):
            assert projection(model, key).result_cf().equals(was[label]), label
            del model.Projection[key]


def test_the_premiums_paid_are_asked_for_where_the_dynamic_lapse_reads_them(
        sec_model, tmp_path):
    """A policy in force whose benefit does not return its premiums need not say what it has
    paid while ``lapse_dyn_beta`` is 0, and is refused by name without it once that is on:
    a Reference decides it, so ``proj_len()`` and not the table's reader."""
    folder = CASES.inputs(tmp_path, put(22, cum_prem_init=None)(CASES.committed()))
    with reading(folder, "off") as model:
        assert point(model, 22).result_cf().equals(point(sec_model, 22).result_cf())
    with reading(folder, "on", {"lapse_dyn_beta": 0.15}) as model:
        assert raised(point(model, 22).result_cf) == (
            "ValueError: point_id 22: cum_prem_init must be above 0 on a policy in force "
            "where lapse_dyn_beta is, not nan")
        assert raised(point(model, 12).result_cf) is None


def test_what_no_cash_flow_reads_is_refused_by_the_cell_that_reads_it(tmp_path):
    """A sex, a *Kapitalwahl* or a *Rentenfaktor* the model cannot use stops no projection
    and no other point: the cell a reader asks for it refuses, naming its own point."""
    table = put(1, sex="D", kapitalwahl="ja", rentenfaktor_id="std_2031")(
        put(3, annuity_age=80, prem_term_y=37)(CASES.committed()))
    none = "rentenfaktor_table.csv has no factor for its rentenfaktor_id at annuity_age"
    with (reading(CASES.inputs(tmp_path / "odd", table), "odd") as model,
          reading(model_path(SEC), "shipped") as was):
        p = point(model, 1)
        assert p.result_cf().equals(point(was, 1).result_cf())
        assert p.irr_ann() == point(was, 1).irr_ann()
        for cell, message in (
                ("sex", "sex must be M or F, not D"),
                ("kapitalwahl", "kapitalwahl must be True or False"),
                ("rentenfaktor_guar", f"{none} 67"), ("rentenfaktor_curr", f"{none} 67"),
                ("annuity_mth_pp", f"{none} 67")):
            assert raised(p.cells[cell]) == f"ValueError: point_id 1: {message}", cell
        assert raised(point(model, 3).rentenfaktor_curr) == (
            f"ValueError: point_id 3: {none} 80")
        assert point(model, 2).annuity_mth_pp() == point(was, 2).annuity_mth_pp()


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="rentenfaktor_curr"), " has no rentenfaktor_curr column"),
    (lambda t: t.iloc[:0], " has no rows"),
    (_cell("factor_id", None, 4), ": factor_id must not be blank; it is on line [4]"),
    (_cell("annuity_age", 67.5, 4), ": annuity_age must be a whole number from 0 to 150; "
                                    "it is not on line [4]"),
    (_cell("rentenfaktor_guar", -1.0, 4), f": rentenfaktor_guar must be {NUMBER}; it is "
                                          "not on line [4]"),
    (_cell("rentenfaktor_curr", None, 4), f": rentenfaktor_curr must be {NUMBER}; it is "
                                          "not on line [4]"),
    (lambda t: t.drop(index=20), ": the ages of factor rich_current must run from 60 to 75 "
                                 "without a gap or a repeat"),
], ids=("a column missing", "no rows", "a blank id", "half an age", "a factor below 0",
        "a blank factor", "a gap in the ages"))
def test_the_rentenfaktoren_are_checked_when_they_are_read(tmp_path, edit, message):
    """A *Rentenfaktor* file no factor can be read from stops no projection, and every cell
    that needs a factor says what is wrong with it."""
    file = "rentenfaktor_table.csv"
    with reading(CASES.inputs(tmp_path, edits={file: edit}), "factors") as model:
        p = point(model, 1)
        assert raised(p.result_cf) is None
        for cell in ("rentenfaktor_guar", "rentenfaktor_curr", "annuity_mth_pp"):
            assert raised(p.cells[cell]) == f"ValueError: {file}{message}", cell


# ---------------------------------------------------------------------------
# The policy's own calendar


def test_a_policy_is_billed_on_its_own_calendar(tmp_path):
    """The cycle of a premium's frequency starts at issue, so a policy valued between two
    bills pays its next one where its own calendar puts it.

    ``duration_mth`` is the policy months begun before the valuation date.  An annual payer
    issued on that date pays in month 0, with its commission and its issue expense; one
    issued two weeks before it, at 1, has paid all three and pays next in month 11; one
    whose tenth anniversary the date is, at 120, pays in month 0; and one whose tenth
    anniversary was two weeks before it, at 121, in month 11.  ``FRV_DE_S`` starts the cycle
    again at its valuation date.
    """
    table = CASES.committed()
    held = {"units_init": 25.0, "cum_prem_init": 3000.0}
    for months, first in ((0, 0), (1, 11), (120, 0), (121, 11), (-3, 3)):
        row = put(5, duration_mth=months, **(held if months > 0 else {}))(table)
        with reading(CASES.inputs(tmp_path / str(months), row), "billed") as model:
            p = point(model, 5)
            due = [t for t in range(40) if p.prem_pp(t) > 0.0]
            assert due == list(range(first, 40, 12)), months
            new = months <= 0
            assert (p.comm_acq_pp(first) > 0.0) is (p.expense_acq_pp(first) > 0.0) is new
            assert p.commissions(first) == pytest.approx(
                (0.025 * 3000.0 * 42 * new + 0.015 * 3000.0) * p.pols_if(first), rel=1e-14)
    for label, mode, first in ((17, 12, 8), (16, 6, None)):
        with reading(model_path(SEC), "between") as model:
            p = point(model, label)
            due = [t for t in range(p.proj_len()) if p.prem_pp(t) > 0.0]
            assert due == ([] if first is None else list(range(first, 464, mode)))


def test_a_single_premium_is_paid_once(sec_model):
    """A single premium falls at issue.  Point 15, five years in force, pays nothing and is
    charged nothing on a premium, and its units only fall; ``FRV_DE_S``, whose premium falls
    in the first month of its frame, would take the 50,000 EUR a second time."""
    p = point(sec_model, 15)
    df = p.result_cf()
    assert not df[["premiums", "prem_to_av", "charge_acq", "charge_admin_prem"]].any().any()
    assert p.units_pp(0) == p.units_init() > p.units_pp(143) > 0.0
    late = point(sec_model, 24)
    assert [t for t in range(late.proj_len()) if late.prem_pp(t) > 0.0] == [14]


def test_the_acquisition_charge_goes_on_where_it_stood(sec_model):
    """The charge a policy still owes is the instalments its own calendar has left.

    Point 14, a year in force, has paid twelve of sixty monthly instalments of 30 EUR and
    pays the other forty-eight; point 17, 40 months in force, has paid four of five annual
    ones of 630 EUR and pays the last in month 8, its policy month 48; and points 15, 18 and
    22, a single premium, a policy past its sixtieth month and one past its paying term,
    owe nothing.
    """
    p = point(sec_model, 14)
    assert [p.charge_acq_pp(t) for t in range(60)] == [30.0] * 48 + [0.0] * 12
    assert p.cum_charge_acq_pp(p.proj_len() - 1) == 48 * 30.0
    p = point(sec_model, 17)
    assert [t for t in range(464) if p.charge_acq_pp(t) != 0.0] == [8]
    assert p.charge_acq_pp(8) == p.cum_charge_acq_pp(463) == pytest.approx(630.0, rel=1e-14)
    for label in (15, 18, 22):
        p = point(sec_model, label)
        assert p.cum_charge_acq_pp(p.proj_len() - 1) == 0.0, label


def test_the_acquisition_ledger_is_s_s_from_the_valuation_date_on(spliced):
    """The splice leaves ``cum_charge_acq_pp``, which counts from the valuation date where
    S's counts from issue: on every row it is what S's has gained since S's month ``d``, and
    on a point issued at the valuation date or after it, S's whole ledger."""
    for label in spliced.table.index:
        p, d = point(spliced.sec, label), int(spliced.table.at[label, "source_mth"])
        s = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]])
        began = s.proj_start()
        before = s.cum_charge_acq_pp(d - 1) if d > began else 0.0
        for t in range(p.t_entry(), p.proj_len()):
            assert close(p.cum_charge_acq_pp(t), s.cum_charge_acq_pp(d + t) - before,
                         floor=1e-9), (label, t)
        assert p.check_acq_charge() is True


# ---------------------------------------------------------------------------
# The market's calendar


def test_the_market_s_next_year_is_every_policy_s(sec_model):
    """A return path starts at the valuation date, whatever the policy's age.

    Points 12 and 22 are one contract on the stressed path, issued now and thirty months in
    force.  Both lose a fifth of the unit price in the twelve months after the valuation
    date and earn 5 per cent a year after them; ``FRV_DE_S`` gives the fall to the
    contract's own first year, which point 22 has behind it.
    """
    new, held = point(sec_model, 12), point(sec_model, 22)
    for p in (new, held):
        assert [p.scenario_year(t) for t in (0, 11, 12, 113)] == [1, 1, 2, 10]
        assert [p.fund_return_net_ann(t) for t in (0, 11, 12)] == pytest.approx(
            [-0.2045, -0.2045, 0.0455], abs=1e-15)
        assert p.unit_price(11) == pytest.approx(0.7955 * p.unit_price_open(0), rel=1e-14)
    assert held.unit_price_open(0) == pytest.approx(85.0405851, rel=1e-8)


def test_expenses_are_in_valuation_date_euros(sec_model):
    """The maintenance expense starts at its Reference in month 0 on a policy of any age,
    and inflates from there."""
    for label in CASES.sampled:
        p = point(sec_model, label)
        assert p.expense_maint_pp(0) == 4.0
        assert p.expense_maint_pp(p.proj_len() - 1) == pytest.approx(
            4.0 * 1.02 ** ((p.proj_len() - 1) / 12), rel=1e-14)


# ---------------------------------------------------------------------------
# The fund, and the last month


def test_the_two_ways_to_a_month_s_closing_fund_agree_to_the_last_bit(spliced):
    """``units_pp(t + 1)`` takes month ``t``'s charges off itself, one cell a month, and
    ``av_pp_at`` tells the same month instant by instant: the closing balance over the
    closing price is the units carried on, bit for bit.  ``av_at`` is each balance times the
    count that weights the month."""
    for label in (*spliced.table.index[:18], 109, 117, 124, 126):
        p = point(spliced.sec, label)
        for t in range(p.t_entry(), p.proj_len()):
            assert p.units_pp(t + 1) == p.av_pp_at(t, p.BEF_DECR) / p.unit_price(t)
            for timing in (p.BEF_CHARGE, p.AFT_CHARGE, p.AFT_WD, p.BEF_DECR):
                assert p.av_at(t, timing) == p.av_pp_at(t, timing) * p.pols_if(t)


def test_a_fund_its_charges_use_up_stays_in_force(spliced):
    """The charges take what is there and no more.  Then the units are 0 for good and the
    contract stays in force: nothing more is charged, a surrender pays nothing, and what a
    death still pays is the insurer's alone, with no *Risikobeitrag* to meet it.

    Variant 101 loses its last units to the *Risikobeitrag*, in month 115; 102 to the
    *Stueckkosten*, in month 89; and 104 to a *Teilentnahme* of more than it holds, in month
    50.  A policy that opens with no units, 101 restated at month 116, goes on so; it has no
    yield, and gives the end of the bracket it is sought in.
    """
    charges = ("charge_admin_fund", "charge_policy_fee", "charge_risk", "stornoabzug")
    for variant, t, taken, asked in (
            (101, 115, lambda p: p.charge_risk_pp(115),
             lambda p: p.mort_rate_tariff_mth(115) * p.nar_pp(115)),
            (102, 89, lambda p: p.charge_policy_fee_pp(89), lambda p: p.policy_fee_mth()),
            (104, 50, lambda p: p.withdrawals_pp(50), lambda p: p.wd_amount())):
        p, _ = spliced.row("twin", variant, None)
        assert 0.0 < taken(p) < asked(p)
        assert p.units_pp(t) > 0.0 == p.units_pp(t + 1) == p.units_pp(p.proj_len())
        after = p.result_cf().iloc[t + 1:]
        assert not after[[*charges, "claims_lapse", "claims_maturity"]].any().any()
        assert (after["pols_if"] > 0.0).all()
        assert after["claims_death"].equals(after["death_strain"].rename("claims_death"))
        assert bool((after["death_strain"] > 0.0).all()) is (variant != 102)
        assert p.check_net_cf() and p.check_units_roll_fwd() and p.check_benefit_funding()
    p, _ = spliced.row("derived", 101, 116)
    assert p.duration_mth_init() == 116 and p.units_init() == 0.0 < p.death_strain(0)
    assert p.irr_ann() == 5.0


def test_nobody_surrenders_in_the_last_month(sec_model):
    """The end of the last month is *Rentenbeginn*: whoever is left matures, whatever the
    lapse table says of the policy year and with the dynamic lapse on, and nobody is
    carried past it."""
    with reading(model_path(SEC), "dynamic", {"lapse_dyn_beta": 0.15}) as model:
        for m in (sec_model, model):
            for key in point_keys(m):
                p = projection(m, key)
                last = p.proj_len() - 1
                assert p.duration_mth(last) == p.end_mth() - 1 and p.lapse_rate(last) > 0.0
                assert p.lapse_rate_mth(last) == p.pols_lapse(last) == 0.0
                left = p.pols_if(last) * (1.0 - p.mort_rate_mth(last))
                assert p.pols_maturity(last) == left > 0.0
                assert not any(p.pols_maturity(t) for t in range(last))
                assert p.pols_if_at(last + 1, p.BEF_NB) == 0.0
                assert p.claims(last, p.MATURITY) == left * p.av_maturity_pp()


# ---------------------------------------------------------------------------
# The caps, and amounts of any size


def test_each_cap_binds_past_its_bound_and_not_at_it():
    """A monthly death rate is capped at 1 and an annual lapse rate at ``lapse_cap``.

    ``mort_be_factor`` is set where point 8's last monthly rate comes to 1 or a rounding
    below it, and to twice that: past the cap everyone left dies, where ``FRV_DE_S`` would
    count fewer than none, and the checks close.  The dynamic lapse at a hundredfold is past
    the shipped cap on point 6, which opens below its premiums; and with the cap at 1
    everyone surrenders in month 0.
    """
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 8).mort_rate(239)
    for factor, dead in ((0.75 * 12.0 / q, False), (1.5 * 12.0 / q, True)):
        with reading(model_path(SEC), "deaths", {"mort_be_factor": factor}) as model:
            p = point(model, 8)
            assert p.mort_rate_mth(239) == pytest.approx(1.0) and p.mort_rate_mth(239) <= 1
            if dead:
                assert p.mort_rate(239) > 12.0 and p.pols_maturity(239) == 0.0
            assert p.check_pols_roll_fwd() and p.check_net_cf()
            assert p.check_benefit_funding()
    for cap in (0.4, 1.0):
        refs = {"lapse_dyn_beta": 100.0, "lapse_cap": cap}
        with reading(model_path(SEC), "lapses", refs) as model:
            p = point(model, 6)
            assert p.lapse_rate_base(0) + p.lapse_dyn_add(0) > 1.0
            assert p.lapse_rate(0) == cap
            assert p.lapse_rate_mth(0) == 1.0 - (1.0 - cap) ** (1.0 / 12.0)
            assert (p.pols_if(1) == 0.0) is (cap == 1.0)
            assert p.check_pols_roll_fwd() and p.check_net_cf()


def test_the_checks_close_on_a_contract_of_any_size(tmp_path):
    """Every tolerance is a share of the amounts it adds, so a contract a million times the
    size, whose roundings are too, closes every check."""
    table = CASES.committed()
    money = ["prem_pp", "sum_assured", "topup_amount", "wd_amount", "units_init",
             "cum_prem_init"]
    table = table.assign(**{column: 1e6 * table[column] for column in money})
    with reading(CASES.inputs(tmp_path, table), "large") as model:
        for key in point_keys(model):
            p = projection(model, key)
            failed = [name for name in p.cells
                      if name.startswith("check_") and not name.endswith("_resid")
                      and p.cells[name]() is not True]
            assert not failed, (p.point_id(), failed)


# ---------------------------------------------------------------------------
# The yield of a policy in force


def test_the_yield_of_a_policy_in_force_is_of_the_months_it_has_left(spliced):
    """``irr_ann`` is the rate at which the fund held at the valuation date and the money
    still to come in grow to what the policy withdraws and the fund at *Rentenbeginn*;
    ``gross_return_ref`` the path's geometric mean over the same months; and
    ``reduction_in_yield`` the one less the other.

    Counted here flow by flow, each at its own power of the rate, on S points restated in
    force: at a first anniversary, on a single premium, between a *Zuzahlung* and a
    *Teilentnahme*, and on the path that changes every year.  Point 1's charges cost 1.34
    per cent a year from issue and 1.04 from month 59 on: what is taken by then is not in
    it.
    """
    for case in ((1, 59), (2, 61), (9, 120), (10, 77), (105, 132)):
        p, _ = spliced.row("derived", *case)
        n, rate = p.proj_len(), p.irr_ann()
        growth = (1.0 + rate) ** (1.0 / 12.0)
        paid = p.av_pp(0) * growth ** n + math.fsum(
            (p.prem_pp(t) + p.topup_pp(t)) * growth ** (n - t)
            - p.withdrawals_pp(t) * growth ** (n - t - 1) for t in range(n))
        assert paid == pytest.approx(p.av_maturity_pp(), rel=1e-11), case
        logs = [math.log1p(p.fund_return_gross_ann(t)) for t in range(n)]
        assert p.gross_return_ref() == pytest.approx(math.expm1(math.fsum(logs) / n),
                                                     rel=1e-11), case
        assert p.reduction_in_yield() == p.gross_return_ref() - rate
    issued, _ = spliced.row("twin", 1, 0)
    late, _ = spliced.row("derived", 1, 59)
    assert issued.reduction_in_yield() == pytest.approx(0.013407, abs=1e-6)
    assert late.reduction_in_yield() == pytest.approx(0.010384, abs=1e-6)


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_frv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_frv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, deaths certain and lapses at their cap, on a glide that is
    no whole number of months, and with every cell blank that no cash flow of the point
    reads."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[1, 6, 8, 12, 15, 18, 20, 22]].astype(object)
    paid = ["prem_pp", "prem_mode_months", "dynamik_rate"]
    table.loc[[15, 18, 22], paid] = None
    table.loc[15, ["prem_term_y", "pup_month"]] = None
    table.loc[[1, 6, 8, 12, 15, 20, 22], "sum_assured"] = None
    table.loc[20, "topup_amount"] = None
    folder = compiled_case(build, tmp_path / "caps", model_points=table)
    refs = {"mort_be_factor": 2000.0, "lapse_dyn_beta": 50.0, "lapse_cap": 0.35,
            "glide_months": 36.5, "expense_infl": -0.5}
    with reading(folder, "caps", refs) as model:
        points = [projection(model, key) for key in point_keys(model)]
        assert {p.mort_rate_mth(p.proj_len() - 1) for p in points} == {1.0}
        assert point(model, 6).lapse_rate(0) == 0.35
        assert not point(model, 8).fund_return_gross_ann(239 - 36) == 0.05
    lines = compiled_mismatches(build, folder, refs=refs, also=_frv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: FRV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: FRV_DE_SEC
