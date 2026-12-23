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

from de_registry import model_path, point_keys, projection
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
    (2, -12), (2, -119), (102, -24), (104, -40), (105, -1)})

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
    # quarterly instalments, on a pure lifelong annuity; and a contract of two years.  And
    # a rider on S's own monthly payer, in force.
    variants={101: (2, {"policy_id": "DE-RIE-V101", "prem_freq": "monthly", "bfs_year": 4,
                        "teilkapital_share": 0.2}),
              102: (2, {"policy_id": "DE-RIE-V102", "contrib_form": "fixed",
                        "contrib_fixed_pp": 1925.0, "contrib_extra_pp": 900.0,
                        "rider_prem_pp": 700.0, "bfs_year": 10, "scenario_id": "low",
                        "prem_freq": "half_yearly", "rentengarantie_years": 2}),
              103: (2, {"policy_id": "DE-RIE-V103", "contrib_ratio": 0.5,
                        "prem_freq": "quarterly", "income_id": "grow2_60k",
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
             (102, 262), (103, 77), (103, 243), (104, 12), (105, 100),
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
        "surplus_pp_init": (AMOUNT, (-1.0,)),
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
        *((f"{column} on new business", put(2, **{column: 0.6}),
           f"{FILE}: {column} must be 0 {NOT_IN_FORCE}; it is not at point_id [2]")
          for column in (*ACCOUNT_COLUMNS, *TOTALS, *ANNUITY_COLUMNS)),
        *((f"{column} before the Rentenbeginn", put(20, **{column: 0.6}),
           f"{FILE}: {column} must be 0 {NOT_PAST}; it is not at point_id [20]")
          for column in ANNUITY_COLUMNS),
        ("two accounts below 0 together", put(1, dk_pp_init=-150.49),
         f"{FILE}: dk_pp_init and surplus_pp_init must be 0 or more together; it is not at "
         "point_id [1]"),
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
         f"{FREQ}: prem_freq must appear once; it does not at prem_freq ['annual', "
         "'annual']"),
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


# BEGIN generated fingerprint: Riester_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Riester_DE_SEC
