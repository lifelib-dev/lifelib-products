"""Riester_DE_SEC: the Riester-Rente in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the *Zulage* on its way across a valuation date, the inputs on the
valuation clock, the policy year under way, the conversion that is today's until the
*Rentenbeginn* and history after it, the *Rentengarantiezeit* that outlives its annuitants,
the running totals no cash flow reads, the reports by year and the caps; and C4, the
compiled model against modelx, on the splice grid, at the contract's extremes and where the
caps bind (DELIB-SEC-PLAN.md §5, §6.7).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.
"""
import math

import pandas as pd
import pytest

from de_registry import model_path, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, cases, close, point, put, raised, reading, s_model, sec_model, spliced)
from de_sec_support import (
    _riester_c4_also, compiled_case, compiled_mismatches, frame_mismatches)

SEC = "Riester_DE_SEC"
FILE = "model_point_table_sec.csv"
INCOME, ZULAGE, RATES = ("income_schedule.csv", "zulage_schedule.csv",
                         "surplus_scenario.csv")
MORT, ANNUITANTS = "mort_table_accum.csv", "annuity_mort_table.csv"
LAPSE, FREQ = "lapse_table.csv", "freq_loading.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    years, horizon = proj["omega_age"] - proj["issue_age_min"] + 1, data[
        "future_horizon_mth"]
    t, y, x = 12 * years + horizon + 2, years + 2, proj["omega_age"] + 1
    return {"t": t, ("t", "timing"): (t, 7), ("t", "kind"): (t, 7),
            "y": y, ("y", "timing"): (y, 3),
            "x": x, ("x", "j"): (x, years - (-horizon // 12))}


def _to(last, key):
    """An edit of a table: the row of each path's last ``key`` again up to ``last``."""
    def edit(table):
        ends = table[table[key] == table[key].max()]
        more = [ends.assign(**{key: n}) for n in range(int(table[key].max()) + 1, last + 1)]
        return pd.concat([table, *more], ignore_index=True)
    return edit


LONGER = {INCOME: _to(96, "t"), ZULAGE: _to(96, "t"), RATES: _to(96, "t"),
          LAPSE: _to(96, "duration")}


def _extremes():
    """The longest frames the contract allows, from the age of 16 to the end of the
    mortality table: a *Rentenbeginn* at 101, as late as ten years of *Rentengarantiezeit*
    leave room for, on a monthly payer; and one at 55, the first age of the annuitants'
    table, on a level contribution with a rider.  Each is issued at the valuation date and
    120 months after it."""
    table = CASES.committed()
    late = table.loc[[2]].assign(issue_age=16, rentenbeginn_age=101, prem_freq="monthly")
    early = table.loc[[2]].assign(issue_age=16, rentenbeginn_age=55, contrib_form="fixed",
                                  contrib_fixed_pp=1500.0, contrib_extra_pp=300.0,
                                  rider_prem_pp=400.0)
    rows = pd.concat([late, early, late.assign(duration_mth=-120),
                      early.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), LONGER


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven_income(table):
    """Earnings that move from year to year on every path, so that a year read out of place
    shows."""
    return table.assign(income=table["income"] * (0.8 + 0.06 * ((5 * table["t"]) % 7)))


def _uneven_zulage(table):
    """Children who come and go on every path, for the same reason."""
    return table.assign(
        n_kinder_pre2008=table["n_kinder_pre2008"] + (2 * table["t"]) % 3)


def _uneven_rates(table):
    """Declared rates of which no two years running are alike, and none below the
    *Rechnungszins* of a point that is credited it, which would take back surplus already
    granted."""
    return table.assign(
        decl_rate=table["decl_rate"] * (0.5 + 0.1 * ((7 * table["t"]) % 12)))


def _moved(table, key, label, name, years, before):
    """The path ``name`` of ``table`` under the label ``label``, moved ``years`` years
    earlier, or, below 0, later: the years that leaves without a number take ``before``, a
    list of values a column, whose last is the year before the path's first."""
    rows = table[table[key] == name].sort_values("t")
    rows = rows.assign(**{key: label, "t": rows["t"] - years})
    rows = rows[rows["t"] >= 0]
    ahead = pd.DataFrame({**before, key: label, "t": range(max(-years, 0))})
    return pd.concat([ahead, rows], ignore_index=True)[list(table.columns)]


def _own_paths(table):
    """The splice's table and paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads its paths by projection year and this model by the year after the valuation
    date, so the path of a row at S's month ``d`` is S's moved.  The earnings and the
    *Zulage* drivers are read as a contribution year begins, and move by the years begun
    before ``d``; the declared rate is read as the interest falls due, and moves by the
    credits made before it.  Below 0, on a policy issued later, the same two numbers move
    the paths on: the year before the first is then the earnings S's first contribution is
    struck on, and every other year ahead of it holds a number that would show.  A row past
    its *Rentenbeginn* reads none of them and keeps its labels.
    """
    income = _uneven_income(pd.read_csv(CASES.folder / INCOME))
    zulage = _uneven_zulage(pd.read_csv(CASES.folder / ZULAGE))
    rates = _uneven_rates(pd.read_csv(CASES.folder / RATES))
    more, ids = {INCOME: {}, ZULAGE: {}, RATES: {}}, {}
    for label, row in table.iterrows():
        d = int(row["source_mth"])
        begun, credited = -(-d // 12), d // 12
        ids[label] = {}
        if row["duration_mth"] >= 12 * (row["rentenbeginn_age"] - row["issue_age"]):
            continue
        n = max(-begun, 0)
        moves = (
            ("income_id", INCOME, income, begun,
             {"income": [987654.0] * (n - 1) + [row["income_init"]] * min(n, 1)}),
            ("zulage_id", ZULAGE, zulage, begun,
             {"unmittelbar": [9.0] * n, "n_kinder_pre2008": [9.0] * n,
              "n_kinder_post2008": [9.0] * n, "bonus": [9.0] * n}),
            ("scenario_id", RATES, rates, credited,
             {"decl_rate": [0.19] * max(-credited, 0)}))
        for key, file, paths, years, before in moves:
            if years == 0:
                continue
            own = f"{row[key]}{years:+d}"
            if years < 0 and key == "income_id":
                own += f"-{row['income_init']:g}"
            ids[label][key] = own
            if own not in more[file]:
                more[file][own] = _moved(paths, key, own, row[key], years, before)
    renamed = {key: [ids[label].get(key, was) for label, was in table[key].items()]
               for key in ("income_id", "zulage_id", "scenario_id")}
    return table.assign(**renamed), {
        file: pd.concat([paths, *more[file].values()], ignore_index=True)
        for file, paths in ((INCOME, income), (ZULAGE, zulage), (RATES, rates))}


# What converts the account is history on a policy past its Rentenbeginn, and 0 there: the
# annuity it bought is a column.  And its accounts are gone, where S, inside the policy year
# the annuity began in, still holds those of the year's first day.
CONVERSION = frozenset({
    "slueb_pp", "bewres_pp", "account_conv_pp", "capital_conv_pp", "garantieluecke_conv_pp",
    "ann_factor", "rentenfaktor_curr", "rentenfaktor_applied", "teilkapital_pp",
    "annuity_capital_pp"})
ACCOUNTS = frozenset({"surplus_acct_pp", "av_total_pp_at"})


class _Cases(Cases):
    """:class:`Cases`, leaving S's conversion on the rows past it and there alone, and the
    account a policy year opened with on the rows that opened it before the valuation
    date."""

    def arg_map(self, s_proj, sec_proj, offset):
        """:meth:`Cases.arg_map`, but for those cells."""
        mapped, past = super().arg_map(s_proj, sec_proj, offset), sec_proj.is_converted()
        begun = sec_proj.y_next() > sec_proj.y_start()
        def args_here(name, args):
            if past and name in CONVERSION:
                return None
            args = mapped(name, args)
            if args is not None and name in ACCOUNTS and begun:
                if args[0] == sec_proj.y_start() and (
                        past or args[1:] == ("BEF_PREM",)):
                    return None
            return args
        return args_here


AMOUNT = "a number, 0 or more"
YEARS = "a whole number of years, 0 or more"
NOT_IN_FORCE = "on a policy not in force, duration_mth 0 or less"
NOT_PAST = ("on a policy whose Rentenbeginn is not past, duration_mth 12 * "
            "(rentenbeginn_age - issue_age) or less")
ACCOUNT_COLUMNS = ("dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp",
                   "prem_freq_load_init")
TOTALS = ("zulage_cum_pp_init", "pool_gefoerdert_pp_init", "pool_ungefoerdert_pp_init")
ANNUITY_COLUMNS = ("annuity_month_pp_init", "pols_conv_init")


def _blank(*columns):
    """``{column: None}``, what :attr:`Cases.unread` writes."""
    return dict.fromkeys(columns)


FULL = frozenset({
    (1, 1), (1, 11), (1, 205), (1, 216), (1, 323), (1, 324), (1, 731), (2, 1), (2, 12),
    (2, 13), (2, 60), (2, 239), (2, 241), (3, 12), (3, 250), (4, 1), (4, 85), (5, 100),
    (5, 131), (6, 300), (6, 1043), (7, 100), (7, 210), (8, 30), (9, 60), (9, 203), (10, 12),
    (10, 35), (10, 37), (10, 205), (11, 6), (11, 200), (12, 100), (12, 204), (12, 500),
    (13, 1), (13, 13), (101, 36), (101, 47), (101, 49), (101, 190), (102, 12), (102, 60),
    (102, 240), (103, 1), (103, 100), (104, 23), (104, 25), (104, 400), (105, 11),
    (105, 13),
    (2, -12), (2, -119), (101, -1), (102, -24), (104, -40)})

CASES = _Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    refs={"expense_infl": 0.0},
    # The annuitants' mortality level through the calendar, which S reads by projection year
    # and this model by the year after the valuation date: a row restated inside a year
    # ages and is improved in different months than S.  Below,
    # test_the_annuitants_mortality_improves_to_the_calendar_year compares it as it ships.
    # And paths of which no two years are alike.
    edits={ANNUITANTS: lambda t: t.assign(improvement=0.0), INCOME: _uneven_income,
           ZULAGE: _uneven_zulage, RATES: _uneven_rates},
    sec_inputs=_own_paths,
    # S has one point of new business.  Four more, for the branches it leaves: a monthly
    # payer paid up while the acquisition charge runs, whose contract is commuted; a level
    # contribution with an unsubsidised one and a rider beside it, paid up in its tenth
    # year, on the low scenario, with a short Rentengarantiezeit; half the minimum in
    # quarterly instalments, on a pure lifelong annuity and on a Beitragssumme these
    # contributions never reach, whose charges keep both accounts below 0 for two years; and
    # a contract of two years.  And a rider on S's own monthly payer, in force.
    variants={101: (2, {"policy_id": "DE-RIE-V101", "prem_freq": "monthly", "bfs_year": 4,
                        "teilkapital_share": 0.2}),
              102: (2, {"policy_id": "DE-RIE-V102", "contrib_form": "fixed",
                        "contrib_fixed_pp": 1925.0, "contrib_extra_pp": 900.0,
                        "rider_prem_pp": 700.0, "bfs_year": 10, "scenario_id": "low",
                        "prem_freq": "half_yearly", "rentengarantie_years": 2}),
              103: (2, {"policy_id": "DE-RIE-V103", "contrib_ratio": 0.5,
                        "beitragssumme": 150000.0, "prem_freq": "quarterly",
                        "income_id": "grow2_60k",
                        "zulage_id": "k2_mixed", "rentengarantie_years": 0,
                        "teilkapital_share": 0.0}),
              104: (2, {"policy_id": "DE-RIE-V104", "issue_age": 60,
                        "rentenbeginn_age": 62, "prem_freq": "monthly"}),
              105: (3, {"policy_id": "DE-RIE-V105", "rider_prem_pp": 90.0,
                        "contrib_extra_pp": 60.0})},
    splices=((1, 100), (1, 203), (1, 204), (1, 215), (2, 7), (2, 59), (2, 150), (3, 101),
             (4, 80), (4, 83), (4, 84), (5, 71), (6, 170), (6, 516), (6, 520), (7, 13),
             (8, 330), (9, 5), (10, 24), (10, 36), (10, 150), (11, 83), (12, 205), (13, 11),
             (101, 31), (101, 48), (101, 53), (102, 119), (102, 120), (102, 131),
             (102, 262), (103, 5), (103, 24), (103, 77), (103, 243), (104, 12), (105, 100),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((2, 3), (2, 15), (101, 7), (102, 13), (103, 120), (104, 25),
             *sorted((p, -d) for p, d in FULL if d < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_DECR"),
           "claims": ("DEATH", "LAPSE", "TRANSFER", "LUMPSUM", "COMMUTATION", "ANNUITY")},
    # t_conv is S's month and this model's, counted from two dates, and bfs_year S's year
    # and this model's; the calendar year of a restated row is the valuation date's; the
    # path labels are the moved paths' own (_own_paths).  The balances, the Zulage in flight
    # and the earnings are those where the frame opens, S's at its month 0 and a restated
    # row's at its own.  test_where_the_frame_opens_moves_with_it compares the first three.
    splice_exempt=frozenset({
        "t_conv", "bfs_year", "calendar_year", "income_id", "zulage_id", "scenario_id",
        "dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp", "income_init"}),
    policy_years="k",
    # In the policy year under way the contributions, the Zulage and the charges are behind
    # the valuation date, and 0; the account and the guarantee are the balances after them;
    # and the two aggregates weigh the policies in force at that date.
    # test_the_policy_year_under_way_is_s_s_from_there_on compares each of them.
    year_exempt=frozenset({
        "income_ref", "zulage_entitlement_pp", "mindesteigenbeitrag_pp", "eigenbeitrag_pp",
        "eigenbeitrag_paid_pp", "zulage_granted_pp", "zulage_pp", "contrib_total_pp",
        "acq_charge_pp", "admin_charge_pp", "prem_to_av_pp", "guar_carve_out_pp", "dk_pp",
        "av_total_pp", "av_total_at", "int_credited", "guar_pp", "garantieluecke_pp"}),
    annual=frozenset({"result_cf_annual", "result_acct"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_transfer", "pols_commute", "pols_conv_init",
        "pols_conv", "pols_annuity_pay", "av_total_at", "int_credited", "exit_charge_pp",
        "premiums", "zulagen", "claims", "expenses", "commissions", "net_cf",
        "liability_cf"}),
    count_columns=("policy_count", "pols_conv_init"),
    valuation_clock=("calendar_year", "inflation_factor"),
    held=((FREQ, lambda t: t.assign(load=t["load"] + 0.04),
           ("prem_freq_load", ("eigenbeitrag_paid_pp", (3,)), ("premiums", (0,)))),
          ("expense_acq", 200.0, (("expenses", (0,)),)),
          ("expense_acq_rate", 0.03, (("expenses", (0,)),)),
          ("comm_rate_init", 0.03, (("commissions", (0,)),))),
    columns={
        "policy_count": (AMOUNT, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_age": (YEARS, (-1,)),
        "rentenbeginn_age": (YEARS, (-1,)),
        "rentengarantie_years": (YEARS, (-1,)),
        "bfs_year": ("a whole number, -1 or more", (-2,)),
        "rechnungszins": ("a number from 0 to 0.1", (-0.001, 0.25)),
        "beitragssumme": (AMOUNT, (-1.0,)),
        "contrib_fixed_pp": (AMOUNT, (-1.0,)),
        "contrib_ratio": (AMOUNT, (-0.5,)),
        "contrib_extra_pp": (AMOUNT, (-1.0,)),
        "rider_prem_pp": (AMOUNT, (-1.0,)),
        "teilkapital_share": ("a number from 0 to 1", (-0.1, 30.0)),
        "rentenfaktor_guar": (AMOUNT, (-1.0,)),
        "income_init": (AMOUNT, (-1.0,)),
        "dk_pp_init": ("a number", ()),
        "surplus_pp_init": ("a number", ()),
        "guar_pp_init": ("a number above 0", (0.0, -1.0)),
        "zulage_init_pp": (AMOUNT, (-1.0,)),
        "prem_freq_load_init": ("a number from 0.5 to 1.5", (0.0, 0.03, 3.0, 103.0)),
        "annuity_month_pp_init": ("a number above 0", (0.0, -1.0)),
        "pols_conv_init": (AMOUNT, (-0.5,)),
    },
    read_on={"contrib_fixed_pp": (5, 8), **dict.fromkeys(ACCOUNT_COLUMNS, (4, 14)),
             "annuity_month_pp_init": (21, 22), "pols_conv_init": (21, 23)},
    text_columns=TOTALS,                # numbers a blank is no fault in
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a Rentenbeginn at the age at issue", put(2, rentenbeginn_age=47),
         f"{FILE}: rentenbeginn_age must be above issue_age; it is not at point_id [2]"),
        ("a contract that never paid", put(1, bfs_year=0),
         f"{FILE}: bfs_year must be -1 for never, or the first policy year without a "
         "contribution, 1 or more; it is not at point_id [1]"),
        *((f"{column} on new business", put(2, **{column: 0.6}),
           f"{FILE}: {column} must be 0 {NOT_IN_FORCE}; it is not at point_id [2]")
          for column in (*ACCOUNT_COLUMNS, *TOTALS, *ANNUITY_COLUMNS)),
        *((f"{column} before the Rentenbeginn", put(20, **{column: 0.6}),
           f"{FILE}: {column} must be 0 {NOT_PAST}; it is not at point_id [20]")
          for column in ANNUITY_COLUMNS),
        ("a saver in force without an account", put(3, dk_pp_init=0.0),
         f"{FILE}: dk_pp_init must be other than 0 on a policy in force whose "
         "contributions are still to come; it is not at point_id [3]"),
        ("a surplus before any was credited", put(14, surplus_pp_init=1.0),
         f"{FILE}: surplus_pp_init must be 0 before the first anniversary, duration_mth "
         "12; it is not at point_id [14]"),
        ("fewer paid an annuity than live", put(21, pols_conv_init=0.7),
         f"{FILE}: pols_conv_init must be policy_count or more in the Rentengarantiezeit; "
         "it is not at point_id [21]"),
        *((f"{column} of {value!r}", put(1, **{column: value}),
           f"{FILE}: {column} must be {AMOUNT}; it is not at point_id [1]")
          for column in TOTALS for value in ("x1", -1.0)),
        ("a contribution form that is neither", put(5, contrib_form="flexibel"),
         f"{FILE}: contrib_form must be mindest or fixed; it is not at point_id [5]"),
        ("a payment frequency with no row", put(2, prem_freq="weekly"),
         f"{FREQ} has no row for the prem_freq of point_id [2]"),
        ("earnings with no path", put(3, income_id="flat30"),
         f"{INCOME} has no path for the income_id of point_id [3]"),
        ("Zulagen with no path", put(3, zulage_id="k3"),
         f"{ZULAGE} has no path for the zulage_id of point_id [3]"),
        ("a declaration with no path", put(3, scenario_id="high"),
         f"{RATES} has no path for the scenario_id of point_id [3]"),
    ),
    tables=(
        ("deaths without a rate column", MORT, lambda t: t.drop(columns="qx"),
         f"{MORT} has no qx column"),
        ("a death rate past 1", MORT, _cell("qx", math.nextafter(1.0, 2.0), 8),
         f"{MORT}: qx must be a number from 0 to 1; it is not on line [8]"),
        ("an age that is no whole number", MORT, _cell("age", 20.5, 6),
         f"{MORT}: age must be a whole number from 0 to 150; it is not on line [6]"),
        ("a gap in the ages", MORT, lambda t: t.drop(index=9),
         f"{MORT}: the ages must run without a gap or a repeat"),
        ("deaths that stop at 60", MORT, lambda t: t[t["age"] <= 60],
         f"point_id 1: {MORT} has no rate at age 61"),
        ("deaths that start at 30", MORT, lambda t: t[t["age"] >= 30],
         f"point_id 6: {MORT} has no rate at age 24"),
        ("annuitants without an improvement", ANNUITANTS,
         lambda t: t.drop(columns="improvement"),
         f"{ANNUITANTS} has no improvement column"),
        ("an annuitant's death rate below 0", ANNUITANTS, _cell("qx_base", -0.1, 3),
         f"{ANNUITANTS}: qx_base must be a number from 0 to 1; it is not on line [3]"),
        ("an improvement given in per cent", ANNUITANTS, _cell("improvement", 1.8, 4),
         f"{ANNUITANTS}: improvement must be a number from -0.5 to 0.5; it is not on line "
         "[4]"),
        ("an annuitant's age past 150", ANNUITANTS, _cell("age", 151, 5),
         f"{ANNUITANTS}: age must be a whole number from 0 to 150; it is not on line [5]"),
        ("an annuitant's age twice", ANNUITANTS, _cell("age", 55, 3),
         f"{ANNUITANTS}: the ages must run without a gap or a repeat"),
        ("annuitants that start at 68", ANNUITANTS, lambda t: t[t["age"] >= 68],
         f"point_id 1: {ANNUITANTS} has no rate at age 67"),
        ("annuitants that stop at 90", ANNUITANTS, lambda t: t[t["age"] <= 90],
         f"point_id 1: {ANNUITANTS} has no rate at age 91"),
        ("exits without a transfer rate", LAPSE, lambda t: t.drop(columns="transfer_rate"),
         f"{LAPSE} has no transfer_rate column"),
        ("a surrender rate past 1", LAPSE, _cell("lapse_rate", 1.01, 4),
         f"{LAPSE}: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a transfer rate that is no number", LAPSE, _cell("transfer_rate", "x", 5),
         f"{LAPSE}: transfer_rate must be a number from 0 to 1; it is not on line [5]"),
        ("a year of exits missing", LAPSE, lambda t: t.drop(index=0),
         f"{LAPSE}: the durations must run from 1 without a gap or a repeat"),
        ("exits that stop at year 10", LAPSE, lambda t: t.head(10),
         f"point_id 1: {LAPSE} has no rates for contract year 11"),
        ("Zulagen without a bonus", ZULAGE, lambda t: t.drop(columns="bonus"),
         f"{ZULAGE} has no bonus column"),
        ("a blank Zulage path", ZULAGE, _cell("zulage_id", None, 9),
         f"{ZULAGE}: zulage_id must be given; it is not on line [9]"),
        ("children below 0", ZULAGE, _cell("n_kinder_post2008", -1, 3),
         f"{ZULAGE}: n_kinder_post2008 must be a number, 0 or more; it is not on line [3]"),
        ("a year of Zulagen missing", ZULAGE, lambda t: t.drop(index=2),
         f"{ZULAGE}: the years of k1_2010 must run from 0 without a gap or a repeat"),
        ("Zulagen that stop after ten years", ZULAGE, lambda t: t[t["t"] < 10],
         f"point_id 1: {ZULAGE} has no entitlement for year 10"),
        ("earnings without their column", INCOME, lambda t: t.drop(columns="income"),
         f"{INCOME} has no income column"),
        ("a blank path of earnings", INCOME, _cell("income_id", None, 3),
         f"{INCOME}: income_id must be given; it is not on line [3]"),
        ("earnings below 0", INCOME, _cell("income", -1.0, 4),
         f"{INCOME}: income must be a number, 0 or more; it is not on line [4]"),
        ("a year of earnings twice", INCOME, _cell("t", 0, 3),
         f"{INCOME}: the years of flat20 must run from 0 without a gap or a repeat"),
        ("earnings that stop after ten years", INCOME, lambda t: t[t["t"] < 10],
         f"point_id 1: {INCOME} has no earnings for year 10"),
        ("a declaration without its rate", RATES, lambda t: t.drop(columns="decl_rate"),
         f"{RATES} has no decl_rate column"),
        ("a blank scenario", RATES, _cell("scenario_id", None, 4),
         f"{RATES}: scenario_id must be given; it is not on line [4]"),
        ("a rate declared in per cent", RATES, _cell("decl_rate", 2.3, 5),
         f"{RATES}: decl_rate must be a number from 0 to 0.2; it is not on line [5]"),
        ("a year of declarations missing", RATES, lambda t: t.drop(index=1),
         f"{RATES}: the years of base must run from 0 without a gap or a repeat"),
        ("declarations that stop after ten years", RATES, lambda t: t[t["t"] < 10],
         f"point_id 1: {RATES} has no rate for year 10"),
        ("instalments without their load", FREQ, lambda t: t.drop(columns="load"),
         f"{FREQ} has no load column"),
        ("a payment frequency twice", FREQ, lambda t: pd.concat([t, t.head(1)]),
         f"{FREQ}: prem_freq must appear once; it does not at prem_freq ['annual']"),
        ("a surcharge given without its 1", FREQ, _cell("load", 0.03, 5),
         f"{FREQ}: load must be a number from 0.5 to 1.5; it is not at prem_freq "
         "['monthly']"),
    ),
    not_issued=(
        ("a saver under 16", 2, {"issue_age": 15},
         "issue_age 15 is below issue_age_min, 16"),
        ("a Rentenbeginn past the table", 2, {"rentenbeginn_age": 111},
         "rentenbeginn_age 111 is above omega_age, 110"),
        ("a Rentengarantiezeit past the table", 2, {"rentengarantie_years": 45},
         "the Rentengarantiezeit ends at age 112, after the mortality table, omega_age "
         "110"),
        ("in force past the table", 22, {"duration_mth": 768},
         "duration_mth 768 is at or past the end of the mortality table, policy month 768"),
    ),
    # New business; in force on an anniversary; in its first year; with a rider; paid up,
    # which will be commuted; about to be; an annuity inside its Rentengarantiezeit, past
    # it, and in the year it began in; and one to be issued.
    sampled=(2, 1, 14, 15, 17, 19, 21, 22, 23, 25),
    # Of the pols_conv_init a guarantee pays, a quarter less would be fewer than live.
    moves={"pols_conv_init": (21, 0.9)},
    diagnostics={
        "zulage_cum_pp_init": lambda p: p.zulage_cum_pp(p.y_start()),
        "pool_gefoerdert_pp_init": lambda p: p.pool_gefoerdert_pp(p.y_start()),
        "pool_ungefoerdert_pp_init": lambda p: p.pool_ungefoerdert_pp(p.y_start())},
    unread=(
        ("the running totals", 15, {}, _blank(*TOTALS)),
        ("a stated amount on the statutory minimum", 1, {}, _blank("contrib_fixed_pp")),
        ("a share of the minimum on a stated amount", 5, {}, _blank("contrib_ratio")),
        ("a payment frequency today's table lacks", 3, {}, {"prem_freq": "weekly"}),
        ("the terms of a contribution on a contract paid up", 17, {},
         {**_blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                   "income_id", "income_init", "prem_freq", "prem_freq_load_init"),
          "zulage_id": "k3"}),
        ("a contribution year's terms on the Rentenbeginn", 20, {},
         _blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                "rider_prem_pp", "income_id", "income_init", "zulage_id", "prem_freq",
                "prem_freq_load_init", "bfs_year", "rechnungszins", "scenario_id")),
        ("a saver's terms on an annuity in payment", 22, {},
         _blank("contrib_form", "contrib_fixed_pp", "contrib_ratio", "contrib_extra_pp",
                "rider_prem_pp", "income_id", "income_init", "zulage_id", "prem_freq",
                "bfs_year", "rechnungszins", "beitragssumme", "scenario_id",
                "teilkapital_share", "rentenfaktor_guar", *ACCOUNT_COLUMNS,
                "pols_conv_init")),
        ("the earnings of now on a policy to be issued in two years", 25, {},
         _blank("income_init")),
        ("an opening state on new business", 2, {},
         _blank(*ACCOUNT_COLUMNS, *TOTALS, *ANNUITY_COLUMNS)),
    ),
    past="the end of the mortality table",
    sizes=_sizes,
    extremes=_extremes,
    stale=("expense_maint", 60.0, "net_cf", (0,)),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The valuation date inside a policy year


def _path(key, name, **columns):
    """An edit of a path table that adds the path ``name``, each column's list its years
    from 0."""
    def edit(table):
        rows = pd.DataFrame({key: name, "t": range(len(next(iter(columns.values())))),
                             **columns})
        return pd.concat([table, rows], ignore_index=True)
    return edit


def test_the_lags_and_the_paths_run_from_the_valuation_date(tmp_path):
    """The two lags of the *Zulage* across a valuation date, in figures worked by hand.

    One contract, paying half its minimum, in force 17 months, in force 24, and issued 3 and
    14 months later.  It earned 30,000 in the year before the valuation date, and earns
    40,000, 50,000 and 60,000 in the three after it, in which it has no child, one and two,
    born before 2008; and 1 %, 2 % and 3 % are declared.

    The first contribution is struck on the 30,000: ``0.5 x (1,200 - 175) = 512.50``; the
    second on the 40,000 and the entitlement of a year later, ``0.5 x (1,600 - 360) =
    620``; the next ``0.5 x (2,000 - 545) = 727.50`` and, at the ceiling, ``0.5 x (2,100 -
    730) = 685``.  Each earns half its year's entitlement, credited a policy year later.
    What is credited on the first anniversary is the *Zulage* in flight, whatever the first
    contribution earns.  A contract issued 14 months on begins in the second year, and reads
    the 40,000 of the first.
    """
    rows = pd.concat([CASES.committed().loc[[14]]] * 4).assign(
        duration_mth=[17, 24, -3, -14], contrib_ratio=0.5, prem_freq="annual",
        income_id="steps", zulage_id="steps", scenario_id="steps", income_init=30000.0)
    rows = rows.set_axis(pd.RangeIndex(1, 5, name="point_id"))
    for label in (1, 2):
        rows = put(label, zulage_init_pp=123.45, prem_freq_load_init=1.04)(rows)
    for label in (3, 4):
        rows = put(label, **dict.fromkeys((*ACCOUNT_COLUMNS, *TOTALS), 0.0))(rows)
    years = range(60)
    edits = {INCOME: _path("income_id", "steps", income=[40000.0 + 10000.0 * t
                                                         for t in years]),
             ZULAGE: _path("zulage_id", "steps", unmittelbar=[1.0] * 60,
                           n_kinder_pre2008=[float(t) for t in years],
                           n_kinder_post2008=[0.0] * 60, bonus=[0.0] * 60),
             RATES: _path("scenario_id", "steps", decl_rate=[0.01 + 0.01 * min(t, 9)
                                                             for t in years])}
    own = (512.5, 620.0, 727.5, 685.0)
    earned = (87.5, 180.0, 272.5)
    cases_here = {1: (7, 2, own, (123.45, *earned), 1.04, (0.02, 0.03, 0.04)),
                  2: (0, 2, own, (123.45, *earned), 1.04, (0.01, 0.02, 0.03)),
                  3: (3, 0, own, (0.0, *earned), 1.0, (0.02, 0.03, 0.04)),
                  4: (14, 0, own[1:], (0.0, *earned[1:]), 1.0, (0.03, 0.04, 0.05))}
    with reading(CASES.inputs(tmp_path, rows, edits), "steps") as model:
        for label, (first, y0, paid, zulagen, load, declared) in cases_here.items():
            p = point(model, label)
            assert (p.y_next(), p.t_year(y0)) == (y0, first)
            for n, (due, zulage) in enumerate(zip(paid, zulagen)):
                t = first + 12 * n
                assert p.premiums(t) == pytest.approx(due * load * p.pols_if(t), rel=1e-14)
                assert p.zulagen(t) == pytest.approx(zulage * p.pols_if(t), rel=1e-14)
                assert p.premiums(t + 1) == p.zulagen(t + 1) == 0.0
            for n, rate in enumerate(declared):
                assert p.decl_rate(y0 + n) == pytest.approx(rate, rel=1e-14), (label, n)
        p = point(model, 1)
        assert all(p.premiums(t) == p.zulagen(t) == 0.0 for t in range(7))
        assert (p.y_start(), p.decl_rate(1)) == (1, 0.01)
        assert p.int_credited_pp(1) == pytest.approx(
            0.01 * (p.dk_pp_init() + p.surplus_pp_init()), rel=1e-14)


def test_the_policy_year_under_way_is_s_s_from_there_on(spliced):
    """In the policy year under way each cell the splice leaves, :attr:`Cases.year_exempt`,
    is 0 where its event is past, and otherwise S's once that year's opening events are.

    The balances are S's after its contributions and charges, whose interest is S's whole;
    the guarantee is S's of the year after; and the two aggregates weigh the policies in
    force at the valuation date.  The *Zulage* in flight is the one S's year has earned.
    """
    seen = 0
    for key, label in enumerate(spliced.table.index):
        p, d = projection(spliced.sec, key), int(spliced.table.at[label, "source_mth"])
        y = p.y_start()
        if p.y_next() == y:
            continue
        s, k = spliced.s_point(spliced.ids[spliced.table.at[label, "source_policy_id"]]), (
            d // 12)
        kept, count = not p.is_converted(), p.pols_if(0)
        account = s.dk_pp(k) + s.prem_to_av_pp(k) if kept else 0.0
        total = account + (s.surplus_acct_pp(k) if kept else 0.0)
        after = s.av_total_pp(k + 1) if kept else 0.0
        interest = s.int_credited_pp(k) if kept else 0.0
        want = {**dict.fromkeys(
            ("income_ref", "zulage_entitlement_pp", "mindesteigenbeitrag_pp",
             "eigenbeitrag_pp", "eigenbeitrag_paid_pp", "zulage_granted_pp", "zulage_pp",
             "contrib_total_pp", "acq_charge_pp", "admin_charge_pp", "prem_to_av_pp",
             "guar_carve_out_pp"), 0.0),
                "dk_pp": account, "av_total_pp": total, "guar_pp": s.guar_pp(k + 1),
                "garantieluecke_pp": max(s.guar_pp(k + 1) - total, 0.0),
                "int_credited": interest * count,
                "av_total_at": (total * count, total * count, after * count)}
        assert set(want) == CASES.year_exempt
        for name, value in want.items():
            if name == "av_total_at":
                got = [p.av_total_at(y, at) for at in (p.BEF_PREM, p.AFT_PREM, p.AFT_INT)]
                assert all(map(close, got, value)), (label, name, got, value)
                continue
            assert close(p.cells[name](y), value), (label, name, p.cells[name](y), value)
        if kept:
            assert close(p.zulage_init_pp(), s.zulage_granted_pp(k)), label
        seen += 1
    assert seen >= 20


def test_where_the_frame_opens_moves_with_it(spliced):
    """The three cells the splice leaves because the two frames open at two dates: the
    *Rentenbeginn* is as many months nearer as the row is older, a *Beitragsfreistellung* is
    a policy year here and a projection year in S, and the calendar is that of the valuation
    date, whichever it is."""
    paid_up = 0
    for key, label in enumerate(spliced.table.index):
        p, row = projection(spliced.sec, key), spliced.table.loc[label]
        s = spliced.s_point(spliced.ids[row["source_policy_id"]])
        d, before = row["source_mth"], row["duration_mth"] - row["source_mth"]
        assert p.t_conv() == s.t_conv() - d, label
        assert before == 12 * s.duration_init(), label
        if s.bfs_year() < 0:
            assert p.bfs_year() == -1, label
        else:
            paid_up += 1
            assert p.bfs_year() == s.bfs_year() + s.duration_init(), label
        assert [p.calendar_year(t) for t in (0, 11, 12, 500)] == [2027, 2027, 2028, 2068]
    assert paid_up >= 8


def test_s_s_points_in_force_are_its_points_here():
    """Every point of S's, on the tables as they ship, is its twin here, in every cell and
    in both annual reports, whose rows are numbered from issue here and from the valuation
    date in S: where the expenses do not inflate.

    T1 compares the one point S issues at the valuation date.  The splice levels the
    annuitants' improvement, and this does not.  Where the expenses do inflate, S's
    maintenance is as many years ahead as the policy is old, and nothing else differs.
    """
    level = {"expense_infl": 0.0}
    with (reading(model_path(CASES.twin), "level", level) as theirs,
          reading(model_path(SEC), "level", level) as mine):
        for label in theirs.Data.model_point_table().index:
            s, p = projection(theirs, label), point(mine, label)
            years = s.duration_init()
            assert p.duration_mth_init() == 12 * years
            assert frame_mismatches(s.result_cf(), p.result_cf()) == [], label
            more = CASES.annual | {"policy_id"}
            assert CASES.twin_faults(s, p, 0, more) == [], label
            for name in sorted(CASES.annual):
                want, got = s.cells[name](), p.cells[name]()
                assert list(got.index) == [k + years for k in want.index], (label, name)
                assert list(got.columns) == list(want.columns)
                pd.testing.assert_frame_equal(
                    got.set_axis(want.index), want, check_dtype=False, rtol=1e-10,
                    atol=1e-10)
            for name in ("dk_pp_init", "surplus_pp_init", "guar_pp_init", "zulage_init_pp",
                         "income_init", "income_id", "zulage_id", "scenario_id", "t_conv"):
                assert p.cells[name]() == s.cells[name](), (label, name)
            del s, p, theirs.Projection[label]
            mine.Projection.clear_all()
    with (reading(model_path(CASES.twin), "inflated") as theirs,
          reading(model_path(SEC), "inflated") as mine):
        for label in (1, 3):
            s, p = projection(theirs, label), point(mine, label)
            years = s.duration_init()
            want, got = s.result_cf(), p.result_cf()
            flows = ["expenses", "net_cf", "liability_cf"]
            assert frame_mismatches(want.drop(columns=flows), got.drop(columns=flows)) == []
            for t in (0, 11, 12, s.t_conv() - 1, s.t_conv(), s.t_conv() + 500):
                ahead = (1.02 ** (t // 12 + years) - 1.02 ** (t // 12)) * (
                    30.0 / 12.0 * got["pols_if"].iloc[t] * (t < s.t_conv()))
                assert want["expenses"].iloc[t] - got["expenses"].iloc[t] == pytest.approx(
                    ahead, rel=1e-9, abs=1e-12), (label, t)
                assert (ahead > 0.0) == (t < s.t_conv())


def test_the_columns_of_a_year_under_way_hold_its_contributions(sec_model):
    """Point 14 is five months old: its first contribution, that year's charges and the
    guarantee they built are in its columns, in figures worked by hand.

    ``4 % x 42,000 - 475 = 1,205`` was paid, 168 of acquisition charge and ``4 % x 1,205 +
    12 = 60.20`` of administration charge were taken, and 475 of *Zulage* are earned.  The
    next contribution falls due in month 7, when the *Zulage* is credited; and a death
    before then is paid the account with the whole year's interest, 2.3 %.
    """
    p = point(sec_model, 14)
    assert (p.y_start(), p.y_next(), p.t_year(1)) == (0, 1, 7)
    assert p.dk_pp(0) == 976.8 and p.surplus_acct_pp(0) == 0.0 and p.guar_pp(0) == 1205.0
    assert p.contrib_total_pp(0) == p.acq_charge_pp(0) == p.admin_charge_pp(0) == 0.0
    assert [t for t in range(24) if p.premiums(t) > 0.0] == [7, 19]
    assert p.premiums(7) == pytest.approx(1205.0 * p.pols_if(7), rel=1e-14)
    assert p.zulagen(7) == pytest.approx(475.0 * p.pols_if(7), rel=1e-14)
    assert p.db_pp(0) == pytest.approx(1.023 * 976.8, rel=1e-14)
    assert p.dk_pp(1) == pytest.approx(1.0025 * 976.8, rel=1e-14)
    assert p.surplus_acct_pp(1) == pytest.approx(0.0205 * 976.8, rel=1e-14)
    assert p.guar_pp(2) == pytest.approx(2 * 1205.0 + 475.0, rel=1e-14)


# ---------------------------------------------------------------------------
# What of today reaches a policy in force


def test_the_annuitants_mortality_improves_to_the_calendar_year(sec_model):
    """The annuitants' rates and the annuity factor on the tables as they ship, worked from
    the file: the age steps on the policy anniversary, and the year the rate is improved to
    on the anniversary of the valuation date.

    The splice levels the improvement, because S, whose points all stand on an anniversary,
    steps both at once.  Point 21 is ten months into a policy year, so its age steps in
    month 2 and its calendar in month 12.
    """
    table = pd.read_csv(CASES.folder / ANNUITANTS, index_col="age")
    def rate(x, j):
        if x >= 110:
            return 1.0
        return table.at[x, "qx_base"] * (1.0 - table.at[x, "improvement"]) ** j
    for label in (14, 21, 23, 25):
        p = point(sec_model, label)
        begins = max(p.t_conv(), 0)
        for t in range(begins, p.proj_len()):
            x, j = 47 + (p.duration_mth_init() + t) // 12, t // 12
            x = x if label != 23 else x - 24
            assert p.mort_rate(t) == pytest.approx(min(1.15 * rate(x, j), 1.0), rel=1e-12)
        if p.is_converted():
            assert p.ann_factor() == 0.0
            continue
        alive, factor, j = 1.0, 0.0, p.t_conv() // 12
        for k in range(44):
            factor += alive * 1.01 ** -k
            alive *= 1.0 - rate(67 + k, j + k)
        assert p.ann_factor() == pytest.approx(factor - 11.0 / 24.0, rel=1e-12), label
    p = point(sec_model, 21)
    assert [p.age(t) for t in (0, 1, 2, 12, 13, 14)] == [70, 70, 71, 71, 71, 72]
    assert len({p.mort_rate(t) for t in range(2)}) == 1
    assert p.mort_rate(1) < p.mort_rate(2) == p.mort_rate(11) > p.mort_rate(12)


def test_today_s_payout_basis_strikes_a_conversion_ahead_and_none_behind(tmp_path):
    """The *Rentenfaktor*, the additions at the *Rentenbeginn*, the cap on the
    *Teilkapital*, the commutation test and the annuitants' table are today's: each moves
    the annuity a saver will draw and no flow of his before it, and no annuity in payment,
    however small it is.

    Point 14 is given no guaranteed *Rentenfaktor*, so that today's strikes its annuity.
    """
    table = put(14, rentenfaktor_guar=0.0)(CASES.committed())
    lighter = {ANNUITANTS: lambda t: t.assign(qx_base=0.8 * t["qx_base"])}
    today = [{"annuity_rechnungszins": 0.02}, {"rentenfaktor_margin": 0.1},
             {"woolhouse": 0.4}, {"slueb_rate": 0.05}, {"bewres_rate": 0.05},
             {"teilkapital_cap": 0.1}, {"kleinbetrag_threshold_mth": 1000.0}, lighter]
    paid = (21, 22, 23)
    with reading(CASES.inputs(tmp_path / "was", table), "was") as was:
        saver = point(was, 14)
        begins, before = saver.t_conv(), saver.result_cf()
        for i, change in enumerate(today):
            refs = {} if change is lighter else change
            folder = CASES.inputs(tmp_path / str(i), table,
                                  change if change is lighter else None)
            with reading(folder, "today", refs) as now:
                for label in paid:
                    p, q = point(was, label), point(now, label)
                    assert q.annuity_month_pp() == p.annuity_month_pp() > 0.0
                    assert not q.is_kleinbetrag() and q.teilkapital_pp() == 0.0
                    assert q.result_cf().equals(p.result_cf()) is bool(refs), label
                q = point(now, 14)
                assert q.annuity_month_pp() != saver.annuity_month_pp(), change
                assert q.result_cf().iloc[:begins].equals(before.iloc[:begins]), change
                assert q.is_kleinbetrag() is ("kleinbetrag_threshold_mth" in refs)
                assert (q.claims(begins, q.COMMUTATION) > 0.0) is q.is_kleinbetrag()


def test_a_new_surcharge_moves_no_cash_flow_of_a_policy_in_force(tmp_path, sec_model):
    """*freq_loading.csv* prices new business: a policy in force keeps the multiplier it was
    written with, in every flow."""
    dearer = {FREQ: lambda t: t.assign(load=t["load"] + 0.1)}
    with reading(CASES.inputs(tmp_path, edits=dearer), "dearer") as model:
        for label in CASES.sampled:
            now, was = (point(m, label).result_cf() for m in (model, sec_model))
            assert now.equals(was) is (point(sec_model, label).duration_mth_init() > 0)


def test_the_guarantee_is_paid_on_where_the_annuitant_has_died(tmp_path):
    """An extract holds annuities whose annuitant is dead and whose *Rentengarantiezeit*
    runs on: no policy in force, and an annuity to pay until it ends, ten years after the
    *Rentenbeginn* at policy month 240: month 74 of point 21's frame."""
    rows = put(21, policy_count=0.0, pols_conv_init=1.0)(CASES.committed().loc[[21]])
    with reading(CASES.inputs(tmp_path, rows), "dead") as model:
        p = point(model, 21)
        df = p.result_cf()
        assert (df["pols_if"] == 0.0).all()
        assert (df["pols_annuity_pay"] == [1.0] * 74 + [0.0] * (len(df) - 74)).all()
        assert (df["claims_annuity"].iloc[:74] == p.annuity_month_pp_init()).all()
        assert (df["expenses"].iloc[:74] == 2.0).all()
        assert (df.iloc[74:] == 0.0).all().all()
        assert all(p.cells[name]() is True for name in p.cells
                   if name.startswith("check_") and not name.endswith("_resid"))


# ---------------------------------------------------------------------------
# The reports


def test_the_annual_reports_open_on_the_year_under_way(sec_model):
    """The rows of both reports by year are the policy years in the projection: the first
    row of a policy in force is the year under way and holds the rest of it, a policy issued
    later begins with its own first year, and the twelve flows add up to the frame's."""
    first = {14: (0, 7), 15: (3, 7), 17: (4, 8), 21: (23, 2), 25: (0, 27), 1: (3, 12)}
    for label, (year, end) in first.items():
        p = point(sec_model, label)
        cash, by_year, accounts = p.result_cf(), p.result_cf_annual(), p.result_acct()
        begins = p.t_entry()
        years = list(range(year, 111 - p.issue_age()))
        assert list(by_year.index) == list(accounts.index) == years, label
        for y, (a, b) in ((year, (begins, end)), (year + 1, (end, end + 12)),
                          (year + 5, (end + 48, end + 60))):
            assert by_year.at[y, "pols_if"] == cash["pols_if"].iloc[a], (label, y)
            assert by_year.at[y, "pols_annuity_pay"] == cash["pols_annuity_pay"].iloc[a]
            for name in by_year.columns[2:]:
                assert by_year.at[y, name] == pytest.approx(
                    cash[name].iloc[a:b].sum(), rel=1e-12, abs=1e-12), (label, y, name)
            assert accounts.at[y, "mort_rate"] == p.mort_rate(a), (label, y)
            assert accounts.at[y, "age"] == p.age(a) == p.issue_age() + y
            assert accounts.at[y, "contract_year"] == p.contract_year(a) == y + 1
        assert by_year.iloc[:, 2:].sum().to_numpy() == pytest.approx(
            cash.iloc[:, 2:].sum().to_numpy(), rel=1e-12, abs=1e-9)
        under_way = accounts.loc[year]
        if p.y_next() > year:
            assert under_way["dk_pp"] == p.dk_pp_init(), label
            assert under_way["zulage_pp"] == under_way["prem_to_av_pp"] == 0.0


def test_the_statement_s_residual_is_that_of_the_report_s_row(sec_model):
    """``check_net_cf_resid`` is formed from cells, where ``Riester_DE_S`` reads
    ``result_cf``'s row: the two agree on every row."""
    outgo = ["claims_death", "claims_lapse", "claims_transfer", "claims_lumpsum",
             "claims_commutation", "claims_annuity", "expenses", "commissions"]
    for label in (2, 14, 19, 21):
        p = point(sec_model, label)
        df = p.result_cf()
        resid = df["net_cf"] - (df["premiums"] + df["zulagen"] - df[outgo].sum(axis=1))
        cells = [p.check_net_cf_resid(t) for t in df.index]
        assert abs(resid - cells).max() < 1e-9, label
        assert (df["liability_cf"] == -df["net_cf"]).all()


# ---------------------------------------------------------------------------
# The caps, and the two References that are no number of the tariff


def _caps():
    """Points, tables and References on which every cap of the model binds.

    A paid-up contract a month before its *Rentenbeginn*, whose guarantee of 20,000 buys
    60.00 a month, which is the commutation threshold, beside one of a cent more and one
    that elects half its capital; a rider above the cap of its carve-out and one at it; a
    saver who pays half as much again as the minimum; an account below the charge on a
    transfer; a contract year every saver surrenders in, one they all transfer in and an age
    they all die at; a *Rentenbeginn* at 62 on a table improved backwards to certain death;
    and a current *Rentenfaktor* above the guaranteed one.
    """
    table = CASES.committed()
    def row(label, **values):
        return table.loc[[label]].assign(**values)
    ending = dict(bfs_year=5, zulage_init_pp=0.0, dk_pp_init=1000.0, surplus_pp_init=0.0,
                  teilkapital_share=0.0, guar_pp_init=20000.0, rentenfaktor_guar=30.0)
    rows = pd.concat([
        row(18, **ending), row(18, **{**ending, "guar_pp_init": 20000.01}),
        row(18, **{**ending, "guar_pp_init": 40000.0, "teilkapital_share": 0.5}),
        row(15), row(15, rider_prem_pp=200.0), row(14, contrib_ratio=1.5), row(16), row(1),
        row(13), row(11), row(22), row(18, rentenfaktor_guar=20.0)])
    edits = {MORT: lambda t: t.assign(qx=t["qx"].where(t["age"] != 64, 0.6)),
             ANNUITANTS: lambda t: t.assign(
                 qx_base=t["qx_base"].where(t["age"] != 108, 0.9),
                 improvement=t["improvement"].where(t["age"] < 100, -0.2).where(
                     t["age"] != 108, 0.0)),
             LAPSE: lambda t: t.assign(
                 lapse_rate=t["lapse_rate"].where(t["duration"] != 25, 1.0),
                 transfer_rate=t["transfer_rate"].where(t["duration"] != 14, 1.0))}
    refs = {"kleinbetrag_threshold_mth": 60.0, "transfer_charge": 4000.0,
            "mort_be_factor": 2.0}
    return (rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), edits, refs)


def test_where_the_caps_bind_every_check_still_holds(tmp_path):
    """On :func:`_caps`: each cap is met, at the figure worked by hand, and no identity
    breaks on it."""
    rows, edits, refs = _caps()
    with reading(CASES.inputs(tmp_path, rows, edits), "caps", refs) as model:
        p = {label: point(model, label) for label in rows.index}
        assert p[1].is_kleinbetrag() and p[1].commutation_pp() == 20000.0
        assert p[1].garantieluecke_conv_pp() == pytest.approx(
            20000.0 - p[1].account_conv_pp()) and p[1].account_conv_pp() < 2000.0
        assert not p[2].is_kleinbetrag()
        assert p[2].annuity_month_pp() == pytest.approx(60.00003, rel=1e-14)
        assert p[3].teilkapital_pp() == pytest.approx(12000.0, rel=1e-14)
        assert p[3].annuity_month_pp() == pytest.approx(2.8 * 30.0, rel=1e-14)
        assert p[4].guar_carve_out_pp(4) == pytest.approx(240.0, rel=1e-14)
        assert p[5].guar_carve_out_pp(4) == pytest.approx(200.0, rel=1e-14)
        assert p[6].eigenbeitrag_pp(1) == pytest.approx(1807.5, rel=1e-14)
        assert p[6].zulage_granted_pp(1) == p[6].zulage_entitlement_pp(1) == 475.0
        assert 0.0 < p[6].db_pp(0) < 4000.0 and p[6].transfer_value_pp(0) == 0.0
        assert p[6].exit_charge_pp(0) == pytest.approx(p[6].db_pp(0) * (
            p[6].pols_transfer(0) + 0.02 * p[6].pols_lapse(0)), rel=1e-14)
        for label, leaves, end in ((7, "pols_lapse", 12 * 25 - 209 - 1),
                                   (8, "pols_transfer", 12 * 14 - 36 - 1),
                                   (10, "pols_death", 12 * 8 - 36 - 1)):
            q = p[label]
            assert q.pols_if(end) > 0.5 and q.pols_if(end + 1) == 0.0, label
            assert q.cells[leaves](end - 1) == 0.0 < q.cells[leaves](end), label
        assert p[10].mort_rate(end) == 1.0
        assert p[9].annuity_mort_rate(105, 45) == 1.0 > p[9].annuity_mort_rate(99, 39)
        old = 12 * (108 - 60) - 12
        assert p[9].annuity_mort_rate(108, 47) == 0.9 and p[9].mort_rate(old) == 1.0
        assert p[12].rentenfaktor_applied() == p[12].rentenfaktor_curr() > 20.0
        for label, q in p.items():
            failed = [name for name in q.cells if name.startswith("check_")
                      and not name.endswith("_resid") and q.cells[name]() is not True]
            assert not failed, (label, failed)


def test_a_reference_that_is_no_term_of_the_tariff_is_refused_by_name():
    """The *Zulage* in flight is one year's, so a lag of two years would credit a *Zulage*
    no column holds; and a charge is spread over whole contract years."""
    for ref, value, text in (
            ("zulage_lag", 2, "zulage_lag must be 1, not 2"),
            ("zulage_lag", 0, "zulage_lag must be 1, not 0"),
            ("acq_charge_years", 2.5,
             "acq_charge_years must be a whole number of years, not 2.5")):
        with reading(model_path(SEC), "tariff", {ref: value}) as model:
            for label in (2, 21):
                assert raised(point(model, label).result_cf) == f"ValueError: {text}"


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_riester_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_riester_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound (:func:`_caps`)."""
    build = sec_build(SEC)
    rows, edits, refs = _caps()
    folder = compiled_case(build, tmp_path / "caps", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, refs=refs, also=_riester_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: Riester_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Riester_DE_SEC
