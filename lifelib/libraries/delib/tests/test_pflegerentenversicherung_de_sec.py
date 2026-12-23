"""Pflege_DE_SEC: the Pflegerentenversicherung in force at a valuation date, and compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the opening state, a share of the policies in force in each of three
ledgers, and what each share brings; the lives inside the Karenzzeit at the valuation date
and when their annuity begins; the premiums a policy has paid, whatever its Beitrag is now;
the guaranteed premium, for which no policy in force consults today's tariff; each check on
the fault it is for; the lives that outlast the last month of cover; the caps, against
``Pflege_DE_S`` on the same tables; the tariff no premium can be struck on; and C4, the
compiled model against modelx, on the splice grid, at the contract's extremes and where the
caps bind (DELIB-SEC-PLAN.md §5, §6.10).

T1 on the committed points, the frame and count conventions, C3 and C5 are
``test_model_conventions_de.py``'s and ``test_compiled_conventions_de.py``'s, which run over
the registry.

The default run takes six to eight minutes, past the five of G6.  In modelx a point takes a
second or two, for its annuities run by Pflegegrad and the lives inside its Karenzzeit by
the month as well.  Half of the run is S's own sweeps and four of the tests every product
takes, each of which projects most of the points of a table.
"""
import gc
import math
import types

import pandas as pd
import pytest

from de_registry import model_path, point_keys, projection
from de_sec_cases import (  # noqa: F401 -- the fixtures are used by name
    Cases, SecTests, Spliced, cases, close, point, put, raised, reading, s_model,
    sec_model)
from de_sec_support import (
    _pflege_c4_also, codes, compiled_case, compiled_mismatches, full_sweep, sweep,
    temp_inputs, twin_mismatches)

SEC = "Pflege_DE_SEC"
FILE, KARENZ = "model_point_table_sec.csv", "inforce_karenz_sec.csv"
GRADES = (1, 2, 3, 4, 5)
SHARES = ("pols_act_init", *(f"pols_pg{g}_init" for g in GRADES))
UNITS = tuple(f"esc_pg{g}_init" for g in GRADES)


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    omega = proj["omega_age_max"]
    t = 12 * (omega - proj["age_at_entry_min"]) + data["future_horizon_mth"] + 2
    s, y, x, z = 12 * omega + 2, omega + 2, omega + 1, proj["karenz_months_max"] + 1
    return {"t": t, ("t", "g"): (t, 6), ("t", "timing"): (t, 6), ("t", "kind"): (t, 6),
            ("t", "g", "z"): (t, 6, z),
            "s": s, ("s", "g"): (s, 6), ("s", "g", "z"): (s, 6, z),
            "y": y, ("y", "g"): (y, 6), ("x", "g"): (x, 6), ("sex_code", "x"): (2, x),
            "g": 6, ("g", "z"): (6, z)}


def _extremes():
    """The longest frames the contract allows, cover from 18 to 110: issued at the valuation
    date, issued 120 months after it with a *Karenzzeit* of a year and every option, and in
    force, taken on at birth, whose policy months are the most there can be."""
    table = CASES.committed()
    plain = table.loc[[14]]
    born = table.loc[[15]].assign(age_at_entry=0, duration_mth=216)
    late = table.loc[[7]].assign(
        age_at_entry=18, wartezeit_months=60, karenz_months=12, leistungsdynamik=0.05,
        beitragsrueckgewaehr=True, staffel_id="bahr", duration_mth=-120)
    rows = pd.concat([plain, late, born])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


def _item(key, **values):
    """An edit of a table of named items that gives each its value: ``key`` is the column of
    the names."""
    return lambda t: t.assign(value=[values.get(name, value) for name, value in
                                     zip(t[key], t["value"])])


def _committed(label, column):
    """A number of the committed table."""
    table = pd.read_csv(model_path(SEC).parent / FILE, index_col="point_id")
    return float(table.at[label, column])


NUMBER, SHARE = "a number, 0 or more", "a number from 0 to 1"
MONTHS = "a whole number of months, 0 or more"
DUE = ("premium_mth must be above 0 on a policy in force with an instalment still to fall "
       "due")
BEHIND = ("cum_prem_max_pp_init must be above 0 on a policy in force whose premium term "
          "runs or whose beitragsrueckgewaehr is True")
SUM = (f"{FILE}: pols_act_init, pols_pg1_init to pols_pg5_init and the shares of {KARENZ} "
       "must sum to 1 on a policy in force; they do not at point_id ")
NEW = "must be 0 on a policy not in force, duration_mth 0 or less; it is not at point_id"
AGES = "must run from 18 to 109 without a gap or a repeat"

CASES = Cases(
    sec=SEC,
    # No expense inflation, whose two clocks part on a policy in force (D7).
    edits={"expense_table.csv": _item("item", expense_infl=0.0)},
    # Branches S's own points leave, on short frames: a Karenzzeit under a Leistungsdynamik
    # and a refund, on the schedule that pays grade 1, with a deduction from the
    # Rueckkaufswert and a premium term that ends inside the cover; and a year of Karenzzeit
    # after five years of Wartezeit, from the oldest entry age.
    variants={101: (13, {"policy_id": "PFL-V00101", "sex": "F", "age_at_entry": 55,
                         "staffel_id": "bahr", "karenz_months": 3,
                         "leistungsdynamik": 0.03, "beitragsrueckgewaehr": True,
                         "prem_end_age": 65, "prem_mode": "half_yearly",
                         "stornoabzug_rate": 0.25}),
              102: (7, {"policy_id": "PFL-V00102", "age_at_entry": 75,
                        "wartezeit_months": 60, "karenz_months": 12,
                        "prem_mode": "annual", "prem_end_age": 85})},
    splices=((1, 1), (3, 101), (4, 299), (5, 12), (6, 1), (7, 37), (8, 360), (9, 239),
             (10, 200), (12, 400), (13, 539), (101, 30), (101, 120), (102, 70),
             # the full grid's
             (1, 345), (1, 779), (2, 120), (2, 479), (3, 12), (3, 659), (4, 300), (4, 839),
             (5, 11), (5, 401), (6, 599), (7, 1), (7, 30), (7, 36), (7, 42), (7, 500),
             (8, 1), (8, 779), (9, 240), (9, 600), (10, 1), (11, 500), (13, 1), (13, 300),
             (14, 600), (14, 1103), (101, 3), (101, 4), (101, 119), (101, 500), (102, 5),
             (102, 60), (102, 419)),
    futures=((3, 1), (6, 13), (9, 5), (101, 40), (102, 120)),
    full=frozenset({(1, 345), (1, 779), (2, 120), (2, 479), (3, 12), (3, 659), (4, 300),
                    (4, 839), (5, 11), (5, 401), (6, 599), (7, 1), (7, 30), (7, 36),
                    (7, 42), (7, 500), (8, 1), (8, 779), (9, 240), (9, 600), (10, 1),
                    (11, 500), (13, 1), (13, 300), (14, 600), (14, 1103), (101, 3),
                    (101, 4), (101, 119), (101, 500), (102, 5), (102, 60), (102, 419),
                    (6, -13), (9, -5), (102, -120)}),
    coded={"pols_if_at": ("BEG", "END"), "claims": ("ANNUITY", "LAPSE", "DEATH")},
    # What a policy in force brings instead of S's: its policy month and its guaranteed
    # premium, and with that no equivalence to check.  And the dead and the lapsed, which
    # both count from their own frame's start: the module compares them below.
    splice_exempt=frozenset({"duration_mth_init", "premium_mth", "check_prem_equiv_resid",
                             "pols_dead_cum", "pols_lapse_cum"}),
    # S keys its tariff by t; here it is by the policy month or year, which 0 is not.
    first_month_exempt=frozenset({
        "disc_factor", "prem_units_at", "tar_mort_rate", "tar_inc_rate", "tar_pols_act",
        "tar_pols_if", "tar_pols_prem", "tar_pols_death"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_act", "pols_entry",
        "pols_karenz", "pols_grad", "pols_reactiv", "pols_pg", "esc_pg", "pols_care",
        "pols_if", "pols_if_at", "pols_in_term", "pols_waived", "pols_prem", "pols_death",
        "pols_lapse", "pols_maturity", "pols_dead_cum", "pols_lapse_cum", "premiums",
        "claims", "expenses", "claim_expenses", "net_cf", "liability_cf"}),
    valuation_clock=("expense_infl_factor",),
    held=(("basis_table.csv", _item("param", rechnungszins=0.0025),
           ("premium_mth_pp", ("premium_pp", (0,)))),
          ("basis_table.csv", _item("param", inc_margin=1.5), ("premium_mth_pp",)),
          ("expense_table.csv", _item("item", admin_prem_pct=0.1), ("premium_mth_pp",)),
          ("incidence_table.csv", lambda t: t.assign(inc_rate=0.9 * t["inc_rate"]),
           ("premium_mth_pp",))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "age_at_entry": ("a whole number of years, 0 or more", (-1,)),
        "rente_mth": ("a number above 0", (0.0, -1.0)),
        "prem_end_age": ("a whole number of years, 1 or more", (0,)),
        "premium_mth": (NUMBER, (-1.0,)),
        "cum_prem_max_pp_init": (NUMBER, (-1.0,)),
        "rating_factor": ("a number above 0 and at most 10", (0.0, -1.0, 150.0)),
        "wartezeit_months": (MONTHS, (-1,)),
        "karenz_months": (MONTHS, (-1,)),
        "leistungsdynamik": ("a number from 0 to 0.2", (-0.01, 0.5, 2.0)),
        "stornoabzug_rate": (SHARE, (-0.01, 1.01, 5.0)),
        **{column: (SHARE, (-0.1, 1.01, 98.6)) for column in SHARES},
        **{column: (NUMBER, (-0.1,)) for column in UNITS},
    },
    text_columns=("beitragsrueckgewaehr",),
    # A quarter less of a share is not a state, for the shares sum to 1, within 5e-11; nor
    # of the units, which are no less than the lives.  What each brings is tested below.
    moves={**{column: (21, _committed(21, column) - 4e-11) for column in SHARES},
           **{column: (21, 0.99 * _committed(21, column)) for column in UNITS}},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a premium term that ends at entry", put(9, prem_end_age=45),
         f"{FILE}: prem_end_age must be above age_at_entry; it is not at point_id [9]"),
        ("in force without its premium", put(15, premium_mth=0.0),
         f"{FILE}: {DUE}; it is not at point_id [15]"),
        ("in force without the premiums it has paid", put(15, cum_prem_max_pp_init=0.0),
         f"{FILE}: {BEHIND}; it is not at point_id [15]"),
        ("a refund of no premium", put(22, cum_prem_max_pp_init=0.0),
         f"{FILE}: {BEHIND}; it is not at point_id [22]"),
        ("an unread premium that is no number", put(19, premium_mth="x1"),
         f"{FILE}: premium_mth must be {NUMBER}; it is not at point_id [19]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} {NEW} [3]")
          for column in ("cum_prem_max_pp_init", *SHARES, *UNITS)),
        ("an annuity before the first Karenzzeit can end", put(20, duration_mth=6),
         f"{FILE}: pols_pg1_init must be 0 on a policy that is not older than its "
         "karenz_months; it is not at point_id [20]"),
        ("fewer units than lives", put(12, esc_pg3_init=0.9),
         f"{FILE}: esc_pg3_init must be pols_pg3_init where leistungsdynamik is 0 and no "
         "less than it anywhere; it is not at point_id [12]"),
        ("units that rose without a Dynamik", put(12, esc_pg3_init=1.1),
         f"{FILE}: esc_pg3_init must be pols_pg3_init where leistungsdynamik is 0 and no "
         "less than it anywhere; it is not at point_id [12]"),
        ("units in euros", put(21, esc_pg5_init=63.44),
         f"{FILE}: esc_pg5_init must be no more than pols_pg5_init raised by "
         "leistungsdynamik once for each year begun since the first annuity can have "
         "begun, karenz_months + 1 months after issue; it is not at point_id [21]"),
        ("shares that do not sum to 1", put(15, pols_act_init=0.5), f"{SUM}[15]"),
        ("shares that sum to 1 and a hair", put(11, pols_act_init=1.0 - 1e-10),
         f"{SUM}[11]"),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a Leistungsstaffel with no rows", put(5, staffel_id="linear"),
         "benefit_scale_table.csv has no schedule for the staffel_id of point_id [5]"),
        ("a blank Leistungsstaffel", put(5, staffel_id=None),
         "benefit_scale_table.csv has no schedule for the staffel_id of point_id [5]"),
        ("a Zahlweise that is none", put(5, prem_mode="weekly"),
         f"{FILE}: prem_mode must be monthly, quarterly, half_yearly, annual or single; it "
         "is not at point_id [5]"),
        ("a refund that is neither", put(5, beitragsrueckgewaehr="ja"),
         f"{FILE}: beitragsrueckgewaehr must be True or False; it is not at point_id [5]"),
        ("a blank refund", put(5, beitragsrueckgewaehr=None),
         f"{FILE}: beitragsrueckgewaehr must be True or False; it is not at point_id [5]"),
    ),
    tables=(
        ("a Karenzzeit without its share", KARENZ,
         lambda t: t.drop(columns="pols_karenz_init"),
         f"{KARENZ} has no pols_karenz_init column"),
        ("a Karenzzeit of no point", KARENZ, _cell("point_id", None),
         f"{KARENZ}: point_id must be a whole number; it is not on line [2]"),
        ("a Karenzzeit of half a month", KARENZ, _cell("z", 1.5, 5),
         f"{KARENZ}: z must be a whole number; it is not on line [5]"),
        ("a Karenzzeit of a point the table lacks", KARENZ, _cell("point_id", 99),
         f"{KARENZ}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a Karenzzeit on new business", KARENZ, _cell("point_id", 7),
         f"{KARENZ}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one month", KARENZ, _cell("z", 1, 4),
         f"{KARENZ}: a point must have one row for a pflegegrad and z; it has more on line "
         "[4]"),
        ("a sixth Pflegegrad", KARENZ, _cell("pflegegrad", 6, 3),
         f"{KARENZ}: pflegegrad must be from 1 to 5; it is not on line [3]"),
        ("a Karenzzeit past its end", KARENZ, _cell("z", 7, 7),
         f"{KARENZ}: z must be from 1 to the point's karenz_months and at most its "
         "duration_mth; it is not on line [7]"),
        ("a Karenzzeit that has not begun", KARENZ, _cell("z", 0),
         f"{KARENZ}: z must be from 1 to the point's karenz_months and at most its "
         "duration_mth; it is not on line [2]"),
        ("a share above 1", KARENZ, _cell("pols_karenz_init", 1.27),
         f"{KARENZ}: pols_karenz_init must be a number from 0 to 1; it is not on line [2]"),
        ("a share left out", KARENZ, lambda t: t.iloc[1:], f"{SUM}[20]"),
        ("schedules without their percentages", "benefit_scale_table.csv",
         lambda t: t.drop(columns="benefit_pct"),
         "benefit_scale_table.csv has no benefit_pct column"),
        ("no schedule at all", "benefit_scale_table.csv", lambda t: t.iloc[:0],
         "benefit_scale_table.csv has no rows"),
        ("a schedule of no name", "benefit_scale_table.csv", _cell("staffel_id", None, 7),
         "benefit_scale_table.csv: staffel_id must not be blank; it is on line [7]"),
        ("percentages given as such", "benefit_scale_table.csv",
         _cell("benefit_pct", 30.0, 3),
         "benefit_scale_table.csv: benefit_pct must be a number from 0 to 1; it is not on "
         "line [3]"),
        ("a schedule without grade 1", "benefit_scale_table.csv", lambda t: t.iloc[1:],
         "benefit_scale_table.csv: the schedule delib_std must give the pflegegrad 1 to 5, "
         "each once"),
        ("mortality without its rate", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate"), "mort_table.csv has no mort_rate column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality of 0", "mort_table.csv", _cell("mort_rate", 0.0, 8),
         "mort_table.csv: mort_rate must be a number from 1e-9 to 1; it is not on line "
         "[8]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate must be a number from 1e-9 to 1; it is not on line "
         "[8]"),
        ("a gap in the mortality ages", "mort_table.csv", lambda t: t.drop(index=9),
         f"mort_table.csv: the ages of sex F {AGES}"),
        ("lives that outlast the cover", "mort_table.csv", _cell("mort_rate", 0.99, 93),
         "mort_table.csv: the mort_rate of sex F must be 1 at age 109, the last before "
         "omega_age"),
        ("mortality from 46", "mort_table.csv", lambda t: t[t["age"] > 45],
         "point_id 1: mort_table.csv has no rate at age 45"),
        ("mortality to 100", "mort_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: mort_table.csv has no rate at age 101"),
        ("incidence without its rate", "incidence_table.csv",
         lambda t: t.drop(columns="inc_rate"),
         "incidence_table.csv has no inc_rate column"),
        ("no incidence at all", "incidence_table.csv", lambda t: t.iloc[:0],
         "incidence_table.csv has no rows"),
        ("an incidence sex that is neither", "incidence_table.csv", _cell("sex", None, 6),
         "incidence_table.csv: sex must be M or F; it is not on line [6]"),
        ("half a year of age", "incidence_table.csv", _cell("age", 20.5, 4),
         "incidence_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[4]"),
        ("an incidence below 0", "incidence_table.csv", _cell("inc_rate", -0.001, 5),
         "incidence_table.csv: inc_rate must be a number from 0 to 1; it is not on line "
         "[5]"),
        ("an incidence age twice", "incidence_table.csv", _cell("age", 19, 2),
         f"incidence_table.csv: the ages of sex F {AGES}"),
        ("incidence from 46", "incidence_table.csv", lambda t: t[t["age"] > 45],
         "point_id 1: incidence_table.csv has no rate at age 45"),
        ("incidence to 100", "incidence_table.csv", lambda t: t[t["age"] <= 100],
         "point_id 1: incidence_table.csv has no rate at age 101"),
        ("care without its multiples", "care_table.csv",
         lambda t: t.drop(columns="mort_mult"), "care_table.csv has no mort_mult column"),
        ("an entry share past 1", "care_table.csv", _cell("entry_share", 20.0),
         "care_table.csv: entry_share must be a number from 0 to 1; it is not on line [2]"),
        ("a deterioration below 0", "care_table.csv", _cell("det_rate", -0.1, 3),
         "care_table.csv: det_rate must be a number from 0 to 1; it is not on line [3]"),
        ("a recovery that is no number", "care_table.csv", _cell("rec_rate", "x", 4),
         "care_table.csv: rec_rate must be a number from 0 to 1; it is not on line [4]"),
        ("care nobody dies in", "care_table.csv", _cell("mort_mult", 0.0, 5),
         "care_table.csv: mort_mult must be a number from 0.001 to 50; it is not on line "
         "[5]"),
        ("a multiple in per cent", "care_table.csv", _cell("mort_mult", 150.0),
         "care_table.csv: mort_mult must be a number from 0.001 to 50; it is not on line "
         "[2]"),
        ("four grades", "care_table.csv", lambda t: t.iloc[:4],
         "care_table.csv: the pflegegrad must run from 1 to 5, each once"),
        ("entrants of no grade", "care_table.csv", _cell("entry_share", 0.1),
         "care_table.csv: the entry_share of the five grades must sum to 1, not 0.9"),
        ("a deterioration out of the last grade", "care_table.csv",
         _cell("det_rate", 0.1, 6),
         "care_table.csv: det_rate must be 0 at pflegegrad 5, which has no grade above it"),
        ("lapses without their rate", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("a lapse rate past 1", "lapse_table.csv", _cell("lapse_rate", 6.0),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [2]"),
        ("thirty-nine years of lapses", "lapse_table.csv", lambda t: t.iloc[:39],
         "lapse_table.csv: the policy years must run from 1 to 40, each once, the last the "
         "ultimate"),
        ("surrender without its ratio", "surrender_table.csv",
         lambda t: t.drop(columns="rkw_prem_ratio"),
         "surrender_table.csv has no rkw_prem_ratio column"),
        ("a surrender value below 0", "surrender_table.csv",
         _cell("rkw_prem_ratio", -0.1, 4),
         "surrender_table.csv: rkw_prem_ratio must be a number from 0 to 5; it is not on "
         "line [4]"),
        ("surrender values in per cent", "surrender_table.csv",
         _cell("rkw_prem_ratio", 70.0, 41),
         "surrender_table.csv: rkw_prem_ratio must be a number from 0 to 5; it is not on "
         "line [41]"),
        ("a year of surrender values twice", "surrender_table.csv",
         _cell("policy_year", 2),
         "surrender_table.csv: the policy years must run from 1 to 40, each once, the last "
         "the ultimate"),
        ("expenses without their value", "expense_table.csv",
         lambda t: t.drop(columns="value"), "expense_table.csv has no value column"),
        ("expenses without the claims cost", "expense_table.csv",
         lambda t: t[t["item"] != "claim_expense_pp"],
         "expense_table.csv: claim_expense_pp must be given once, not 0 times"),
        ("a charge of the whole premium", "expense_table.csv",
         _item("item", admin_prem_pct=1.0),
         "expense_table.csv: admin_prem_pct must be a number from 0 to below 1, not 1.0"),
        ("a charge of the whole Beitragssumme", "expense_table.csv",
         _item("item", acq_permille=1000.0),
         "expense_table.csv: acq_permille must be a number from 0 to below 1000, not "
         "1000.0"),
        ("an inflation in per cent", "expense_table.csv", _item("item", expense_infl=0.5),
         "expense_table.csv: expense_infl must be a number from -0.2 to 0.2, not 0.5"),
        ("a basis without its value", "basis_table.csv", lambda t: t.drop(columns="value"),
         "basis_table.csv has no value column"),
        ("a basis given twice", "basis_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "basis_table.csv: rechnungszins must be given once, not 2 times"),
        ("half a terminal age", "basis_table.csv", _item("param", omega_age=109.5),
         "basis_table.csv: omega_age must be a whole number of years from 1 to 150, not "
         "109.5"),
        ("a margin of nothing", "basis_table.csv", _item("param", care_mort_margin=0.0),
         "basis_table.csv: care_mort_margin must be a number from 0.001 to 10, not 0.0"),
        ("a margin in per cent", "basis_table.csv", _item("param", inc_margin=125.0),
         "basis_table.csv: inc_margin must be a number from 0 to 10, not 125.0"),
        ("a Rechnungszins in per cent", "basis_table.csv",
         _item("param", rechnungszins=0.25),
         "basis_table.csv: rechnungszins must be a number from 0 to 0.1, not 0.25"),
    ),
    not_issued=(
        ("a life under 18", 14, {"age_at_entry": 17},
         "age_at_entry 17 is below age_at_entry_min, 18"),
        ("a life past 75", 13, {"age_at_entry": 76},
         "age_at_entry 76 is above age_at_entry_max, 75"),
        ("in force on a life not yet 18", 15, {"age_at_entry": 7},
         "attained age 17 at the valuation date is below age_at_entry_min, 18"),
        ("a Karenzzeit past a year", 7, {"karenz_months": 13},
         "karenz_months 13 is above karenz_months_max, 12"),
        ("in force past its cover", 12, {"duration_mth": 660},
         "duration_mth 660 is at or past the end of cover, policy month 660"),
    ),
    # Every state a policy in force can be in, among them the Karenzzeit, with a
    # Leistungsdynamik, a refund and a premium term that is over; new business, and one
    # issued later.
    sampled=(13, 12, 17, 20, 21, 22, 24),
    # All but the last on point 21, 480 months in at 85.
    unread=(
        ("the premium terms of a contract made beitragsfrei", 21, {"prem_end_age": 85},
         {"premium_mth": None, "cum_prem_max_pp_init": None, "stornoabzug_rate": None,
          "rating_factor": None}),
        ("the premium of a refund that is paid up", 21,
         {"prem_end_age": 85, "beitragsrueckgewaehr": True}, {"premium_mth": None}),
        ("an Einmalbeitrag paid long ago", 21, {"prem_mode": "single"},
         {"premium_mth": None}),
        # In month 478 of 480: the last instalment fell due in 477.
        ("the premium of a policy in its last quarter", 21,
         {"duration_mth": 478, "prem_end_age": 85, "prem_mode": "quarterly"},
         {"premium_mth": None}),
        ("the loading of a premium the point gives", 13,
         {"age_at_entry": 75, "premium_mth": 300.0}, {"rating_factor": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=None,
)


class Swept:
    """An S point as the splice reads it: every value its sweep left, by cell, and none of
    modelx's record of which value read which, nine tenths of the 130 to 340 megabytes a
    swept point holds."""

    class Cell(dict):
        """The values of one cell, keyed as modelx keys them: by the argument where there is
        one, and otherwise by the tuple of them."""

        def __call__(self, *args):
            return self[args[0] if len(args) == 1 else args]

    def __init__(self, proj):
        self.cells = {}
        for name, cells in proj.cells.items():
            self.cells[name] = kept = self.Cell(cells)
            kept.parameters = tuple(cells.parameters)

    def __getattr__(self, name):
        return self.cells[name]


class SweptPoints(dict):
    """The points of S by label, in the place of its ``Projection``."""

    parameters = ("point_id",)


class SweptOnce(Spliced):
    """The splice, whose S points are swept once, one at a time, and kept as :class:`Swept`.

    The splice's rows, and every month's, are generated from them and compared with them.
    """

    def sec_table(self, derived, future=()):
        """The base's, the first of whose calls precedes every reading of S."""
        if not self._swept:
            for s_point in self.ids.values():
                self._swept[s_point] = Swept(self.s_point(s_point))
                self.s.Projection.clear_items()
            self.s = types.SimpleNamespace(Data=self.s.Data,
                                           Projection=SweptPoints(self._swept))
        return super().sec_table(derived, future)


@pytest.fixture(scope="module")
def spliced(cases, tmp_path_factory):  # noqa: F811 -- the fixture of the harness's name
    """S and SEC on the splice's inputs (:class:`SweptOnce`)."""
    pair = SweptOnce(cases, tmp_path_factory.mktemp("spliced"))
    yield pair
    pair.close()


@pytest.fixture(scope="module", autouse=True)
def _seldom_collected():
    """Fewer passes of the cyclic collector: a point in modelx is some 500,000 objects, and
    at the default threshold the passes over them take a third of the splice's time."""
    shipped = gc.get_threshold()
    gc.set_threshold(50_000, *shipped[1:])
    yield
    gc.set_threshold(*shipped)
    gc.unfreeze()


@pytest.fixture(autouse=True)
def _release(request):
    """Drop the points a test projected on a model the module shares, up to 140 megabytes
    each in modelx, and collect what the test left.

    ``sec_model`` alone keeps its points once every one has run to its end, until the
    fingerprint, the last of three tests that read the whole table.  They are frozen then,
    so that no later pass of the collector goes over them.
    """
    yield
    names, held = request.fixturenames, False
    if "s_model" in names:
        request.getfixturevalue("s_model").Projection.clear_items()
    if "spliced" in names:
        request.getfixturevalue("spliced").sec.Projection.clear_items()
    if "sec_model" in names:
        model = request.getfixturevalue("sec_model")
        points = model.Projection.itemspaces.values()
        held = (request.node.name != "test_the_fingerprint_is_reproduced"
                and len(points) == len(model.Data.model_point_table())
                and all(len(p.cells["result_cf"]) for p in points))
        if not held:
            gc.unfreeze()
            model.Projection.clear_items()
    gc.collect()
    if held:
        gc.freeze()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# Where the policies in force are, and what each state brings

PAID = {1: (0.05, 1.1), 2: (0.10, 1.2), 3: (0.15, 1.3), 4: (0.08, 1.4), 5: (0.02, 1.5)}
WAITING = {(1, 1): 0.02, (2, 3): 0.05, (3, 6): 0.08, (4, 2): 0.03, (5, 5): 0.02}


@pytest.fixture(scope="module")
def states(tmp_path_factory):
    """``(model, shares)``: a group in every state, its first point, and beside it a point
    whole in each of those states, with its share of the group.

    S's point 7 at age 100, whose *Karenzzeit* is six months, with a *Leistungsdynamik* and
    a refund: active; paid at each *Pflegegrad*, on units of its own (:data:`PAID`, the
    share and the units a life); and in a month of the *Karenzzeit* at each
    (:data:`WAITING`).
    """
    row = CASES.committed().loc[[20]].assign(
        duration_mth=600, leistungsdynamik=0.02, beitragsrueckgewaehr=True,
        policy_count=1.0, **dict.fromkeys((*SHARES, *UNITS), 0.0))

    def paid(g, share):
        return {f"pols_pg{g}_init": share, f"esc_pg{g}_init": share * PAID[g][1]}

    group = {"pols_act_init": 0.4}
    for g, (share, _) in PAID.items():
        group |= paid(g, share)
    rows = [row.assign(**group), row.assign(pols_act_init=1.0),
            *(row.assign(**paid(g, 1.0)) for g in PAID), *([row] * len(WAITING))]
    table = pd.concat(rows).set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    karenz = [(1, *at, share) for at, share in WAITING.items()]
    karenz += [(3 + len(PAID) + i, *at, 1.0) for i, at in enumerate(WAITING)]
    folder = CASES.inputs(tmp_path_factory.mktemp("states"), table, edits={
        KARENZ: pd.DataFrame(karenz, columns=["point_id", "pflegegrad", "z",
                                              "pols_karenz_init"])})
    with reading(folder, "states") as model:
        yield model, [0.4, *(share for share, _ in PAID.values()), *WAITING.values()]


def test_a_group_in_force_is_the_sum_of_its_states(states):
    """The opening state is a share of one count in each state, so a mixed group projects as
    its states do apart, each weighted by its share: every count and every flow of both
    reports, in every month to the end of cover.

    No share is another's, and none is scaled twice.
    """
    model, shares = states
    assert sum(shares) == pytest.approx(1.0, abs=1e-15)
    for report in ("result_cf", "result_states"):
        group, *parts = [point(model, label).cells[report]()
                         for label in range(1, 2 + len(shares))]
        for column in group.columns:
            want = sum(share * part[column] for share, part in zip(shares, parts))
            assert abs(group[column] - want).max() <= 1e-12 * abs(want).max(), column


def test_each_state_opens_on_its_own_annuity_premium_and_transitions(states):
    """Month 0 in closed form: a life past its *Karenzzeit* is paid 1,000 EUR times its
    grade's percentage times its units, and pays no *Beitrag* where that is above 0; an
    active one, one at a grade that pays nothing and one inside the *Karenzzeit* are paid
    nothing and pay.  Each opens in the ledger, and at the grade, its column names.
    """
    model, _ = states
    percentages = dict(zip(GRADES, (0.0, 0.3, 0.5, 0.75, 1.0)))
    premium = CASES.committed().at[20, "premium_mth"]
    places = [("act", None)] + [("pg", (g,)) for g in PAID] + [("karenz", at)
                                                               for at in WAITING]
    for label, (ledger, at) in enumerate(places, start=2):
        p = point(model, label)
        assert p.pols_act(0) == (ledger == "act"), label
        for g in GRADES:
            assert p.pols_pg(0, g) == (ledger == "pg" and at == (g,)), (label, g)
            for z in range(1, 7):
                assert p.pols_karenz(0, g, z) == (at == (g, z)), (label, g, z)
        annuity = 0.0
        if ledger == "pg":
            annuity = 1000.0 * percentages[at[0]] * PAID[at[0]][1]
        assert p.claims(0, p.ANNUITY) == pytest.approx(annuity, rel=1e-14), label
        assert p.premiums(0) == (0.0 if annuity else premium), label
        assert p.pols_if(0) == 1.0 and p.pols_prem(0) == (annuity == 0.0), label


def test_a_life_in_its_karenzzeit_is_paid_once_it_has_served_the_rest(states):
    """Month ``z`` of a *Karenzzeit* of six at the valuation date leaves ``6 - z`` more:
    nothing is paid in months 0 to ``6 - z``, the annuity begins in month ``7 - z``, and
    until then every life in care pays its *Beitrag*."""
    model, _ = states
    for label, (_, z) in enumerate(WAITING, start=3 + len(PAID)):
        annuity = point(model, label).result_cf()["claims_annuity"]
        assert (annuity.iloc[:7 - z] == 0.0).all() and annuity.iloc[7 - z] > 0.0, (label, z)
        frame = point(model, label).result_cf().iloc[:7 - z]
        assert abs(frame["pols_prem"] - frame["pols_if"]).max() < 1e-14, (label, z)


def test_a_companion_without_a_row_is_a_group_without_a_life_in_its_karenzzeit(tmp_path):
    """*inforce_karenz_sec.csv* may hold no row at all: a point with a *Karenzzeit* then
    opens with none of its lives in it, and runs."""
    table = CASES.committed().loc[[20]]
    table = table.assign(pols_act_init=1.0 - table[list(SHARES[1:])].sum(axis=1))
    folder = CASES.inputs(tmp_path, table, edits={KARENZ: lambda t: t.iloc[:0]})
    with reading(folder, "empty") as model:
        p = point(model, 20)
        assert model.Data.karenz_z_last() == 0 and p.karenz_months() == 6
        assert not any(p.pols_karenz(0, g, z) for g in GRADES for z in range(1, 7))
        assert p.pols_karenz(1, 2, 1) == p.pols_entry(0, 2) > 0.0
        assert p.check_states() and p.check_pols_roll_fwd()


def test_the_units_are_held_to_what_the_dynamik_can_have_raised(tmp_path):
    """The most a life can draw is an annuity begun as early as its contract allows, in
    policy month ``karenz_months + 1``, 393 and 479 months ago, raised at once, as a step on
    a fixed day of the year may be, and every twelve months after: units within 1 % of that
    are taken for rounded, and any beyond it are refused."""
    table = CASES.committed().loc[[20, 21]].assign(leistungsdynamik=0.02)
    most = pd.Series({20: 1.02 ** 33, 21: 1.02 ** 40})
    for factor, refused in ((1.009, False), (1.011, True)):
        rows = table.assign(**{f"esc_pg{g}_init": factor * most * table[f"pols_pg{g}_init"]
                               for g in GRADES})
        with reading(CASES.inputs(tmp_path / str(factor), rows), "units") as model:
            assert raised(model.Data.model_point_table) == (
                f"ValueError: {FILE}: esc_pg1_init must be no more than pols_pg1_init "
                "raised by leistungsdynamik once for each year begun since the first "
                "annuity can have begun, karenz_months + 1 months after issue; it is not "
                "at point_id [20, 21]"
                if refused else None), factor


def test_what_a_policy_has_paid_is_its_own_whatever_its_beitrag_is_now(tmp_path):
    """The *Rückkaufswert* and the *Beitragsrückgewähr* are struck on the 9,000 EUR a policy
    has paid, which 30 EUR a month, its *Beitrag* now, do not make; and each instalment from
    the valuation date on adds today's.

    One pays monthly to 60, and its tenth anniversary is at 55; the other quarterly to 70,
    issued at 55 and 100 months before the valuation date, so that its next instalment falls
    due in policy month 102.
    """
    rows = put(16, prem_end_age=70)(put(15, prem_end_age=60)(CASES.committed()))
    rows = rows.loc[[15, 16]].assign(
        premium_mth=30.0, cum_prem_max_pp_init=9000.0, beitragsrueckgewaehr=True)
    with reading(CASES.inputs(tmp_path, rows), "paid") as model:
        table = model.Data.surrender_table()
        ratio = dict(zip(table["policy_year"], table["rkw_prem_ratio"]))
        for label, due in ((15, range(60)), (16, range(2, 80, 3))):
            p = point(model, label)
            assert p.proj_len() > 80
            for t in range(p.proj_len()):
                paid = 9000.0 + p.prem_mode_months() * 30.0 * sum(m <= t for m in due)
                assert p.cum_prem_max_pp(t) == paid, (label, t)
                assert p.brg_pp(t) == paid, (label, t)
                year = min(p.duration_mth(t) // 12 + 1, 40)
                assert p.rkw_pp(t) == pytest.approx(ratio[year] * paid, rel=1e-14)


def test_a_number_no_cash_flow_reads_is_handed_on_as_it_is_given(tmp_path):
    """0 stands for a blank alone.  A number out of its column's range, on a point no cash
    flow of which reads it, comes back from its cell as the table has it, so that whoever
    reads the cell sees it, and moves no cash flow; point 17's *Beitrag* has ended."""
    odd = {"premium_mth": -76.11, "cum_prem_max_pp_init": -1.0, "stornoabzug_rate": 5.0,
           "rating_factor": 150.0}
    row = CASES.committed().loc[[17]]
    frames = []
    for values in (odd, dict.fromkeys(odd)):
        folder = CASES.inputs(tmp_path / str(len(frames)), row.assign(**values))
        with reading(folder, "handed_on") as model:
            p = point(model, 17)
            for column, value in values.items():
                assert p.cells[column]() == (0.0 if value is None else value), column
            frames.append(p.result_cf())
    assert frames[0].equals(frames[1])


@pytest.mark.parametrize("entry, mth", ((80, 100), (8, 120)), ids=("at 80", "at 8"))
def test_a_life_no_tariff_of_today_takes_is_in_force_all_the_same(tmp_path, entry, mth):
    """The entry ages bound what is issued: a policy in force that an older tariff wrote on
    a life of 80, or on one of 8 who is 18 now, runs to the end of its cover, and its checks
    close."""
    row = put(12, age_at_entry=entry, duration_mth=mth)(CASES.committed()).loc[[12]]
    with reading(CASES.inputs(tmp_path, row), "entry") as model:
        p = point(model, 12)
        assert p.proj_len() == 12 * (110 - entry) - mth
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))


def test_the_dead_and_the_lapsed_are_counted_from_the_valuation_date(spliced):
    """The two counts of exits open at 0 on a policy in force, whose dead and lapsed are no
    part of ``policy_count``: S's since the valuation date, S's at ``d + t`` less S's at
    ``d``."""
    for s_point, d in ((8, 360), (10, 200), (101, 30)):
        s = spliced.s_point(s_point)
        p, _ = spliced.row("derived", s_point, d)
        for cell in ("pols_dead_cum", "pols_lapse_cum"):
            assert p.cells[cell](0) == 0.0, cell
            for t in range(p.proj_len()):
                want = s.cells[cell](d + t) - s.cells[cell](d)
                assert close(p.cells[cell](t), want, floor=1e-12), (s_point, cell, t)


def test_the_costs_of_a_policy_in_force_are_in_the_euros_of_the_valuation_date(
        sec_model, s_model):
    """Two euros a month and 1.50 EUR an annuity payment, inflated from the valuation date:
    a claim 28 years after issue costs what a new one does, where S, whose clock runs from
    issue, has raised both by half."""
    p, s = point(sec_model, 12), projection(s_model, 12)
    assert (p.duration_mth(0), p.expenses(0), p.claim_expenses(0)) == (336, 2.0, 1.5)
    assert s.claim_expenses(336) == pytest.approx(1.5 * 1.015 ** 28, rel=1e-12)
    for t in range(p.proj_len()):
        factor = 1.015 ** (t / 12)
        admin = p.expenses(t) - 0.03 * p.premiums(t)
        assert admin == pytest.approx(2.0 * factor * p.pols_if(t), rel=1e-12), t
        paid = sum(p.pols_pg(t, g) for g in (2, 3, 4, 5))
        assert p.claim_expenses(t) == pytest.approx(1.5 * factor * paid, rel=1e-12), t
        assert s.expense_infl_factor(336 + t) == pytest.approx(
            factor * 1.015 ** 28, rel=1e-12), t


def test_a_policy_issued_later_is_priced_as_one_issued_today(sec_model):
    """The tariff inflates its costs from issue, whenever that is, so a policy issued months
    after the valuation date is charged today's premium, while its own costs, inflated from
    the valuation date, open that much higher.  The splice levels the inflation, and cannot
    tell the two apart."""
    for now, later, k in ((1, 24, 3), (7, 25, 5)):
        p, q = point(sec_model, now), point(sec_model, later)
        assert q.duration_mth(0) == -k
        assert q.premium_mth_pp() == p.premium_mth_pp() > 0.0
        assert q.expenses(k) - p.expenses(0) == pytest.approx(
            2.0 * (1.015 ** (k / 12) - 1.0), rel=1e-9)


# ---------------------------------------------------------------------------
# The first-order tariff


def test_no_policy_in_force_consults_the_tariff():
    """The guaranteed premium is read, and no cell of the pricing engine: today's basis
    prices new business alone.  Each point's reports and checks leave the engine empty."""
    engine = ("tar_", "epv_", "disc_factor", "prem_net_level_pp")
    with reading(model_path(SEC), "engine") as model:
        for label in (12, 17, 20, 22, 23):
            p = point(model, label)
            sweep(p)
            ran = [name for name, cells in p.cells.items()
                   if name.startswith(engine) and len(cells)]
            assert not ran, (label, ran)


def test_what_of_today_reaches_a_policy_in_force_is_what_the_page_lists(tmp_path):
    """Each column or item of the assumption files that reaches a policy in force, moved
    alone, moves its cash flows; the others, moved at once, move none; and the page names
    all of them, the five margins as such.

    The policy is point 20's group in its last forty months, with a refund: it pays, lapses,
    dies and is paid.
    """
    def rate(column, factor):
        return lambda t: t.assign(**{column: t[column].where(t[column] == 1.0,
                                                             factor * t[column])})

    home = model_path(SEC).parent
    given = [*pd.read_csv(home / "expense_table.csv")["item"],
             *pd.read_csv(home / "basis_table.csv")["param"]]
    reaches = {
        "mort_rate": {"mort_table.csv": rate("mort_rate", 0.9)},
        "inc_rate": {"incidence_table.csv": rate("inc_rate", 0.9)},
        "entry_share": {"care_table.csv": lambda t: t.assign(
            entry_share=t["entry_share"].tolist()[::-1])},
        **{column: {"care_table.csv": rate(column, 0.9)}
           for column in ("det_rate", "rec_rate", "mort_mult")},
        "lapse_rate": {"lapse_table.csv": rate("lapse_rate", 0.9)},
        "rkw_prem_ratio": {"surrender_table.csv": rate("rkw_prem_ratio", 0.9)},
        "benefit_pct": {"benefit_scale_table.csv": rate("benefit_pct", 0.9)},
        "omega_age": {"basis_table.csv": _item("param", omega_age=109),
                      "mort_table.csv": _rate("mort_rate", 1.0, 108)},
        "rec_age_ref": {"basis_table.csv": _item("param", rec_age_ref=90.0)},
        "rec_age_decay": {"basis_table.csv": _item("param", rec_age_decay=0.05)},
        **{item: {"expense_table.csv": _item("item", **{item: value})} for item, value in
           (("admin_mth_pp", 3.0), ("admin_prem_pct", 0.05), ("claim_expense_pp", 2.0),
            ("expense_infl", 0.03))}}
    priced = {"acq_permille": 10.0, "rechnungszins": 0.02, "unisex_mix_male": 0.4,
              "inc_cap": 0.4, "beitragssumme_cap_age": 80, "inc_margin": 1.5,
              "det_margin": 1.5, "rec_margin": 0.5, "care_mort_margin": 0.5,
              "act_mort_margin": 0.5}
    assert set(given) - set(reaches) == {*priced, "roll_fwd_tol"}
    row = put(20, duration_mth=680, beitragsrueckgewaehr=True)(CASES.committed()).loc[[20]]

    def flows(label, edits):
        with reading(CASES.inputs(tmp_path / label, row, edits=edits), "today") as model:
            return point(model, 20).result_cf()

    shipped = flows("shipped", {})
    for name, edits in reaches.items():
        assert not flows(name, edits).equals(shipped), name
    assert flows("priced", {
        "expense_table.csv": _item("item", **priced),
        "basis_table.csv": _item("param", **priced)}).equals(shipped)
    page = (home / "model-sec.md").read_text(encoding="utf-8")
    said = page.partition("**Today's assumptions project everyone.**")[2]
    said = said.partition("\n## ")[0]
    files = {file for edits in reaches.values() for file in edits}
    items = {item for item in given if not item.endswith("_margin")}
    assert [name for name in sorted(files | items) if f"`{name}`" not in said] == []


def test_each_number_of_s_s_tuples_has_a_cell_of_its_own(s_model, sec_model):
    """``Pflege_DE_S`` returns a month's first-order transitions as a tuple, which no
    compiled cell can: the cells that replace them are its elements, in every month."""
    s, p = projection(s_model, 7), point(sec_model, 7)
    for t in range(s.proj_len()):
        assert s.tar_p_act(t) == (
            p.tar_p_act_stay(t), p.tar_p_act_death(t), p.tar_p_act_care(t)), t
        y = t // 12
        for g in GRADES:
            assert s.tar_p_pg(t, g) == (
                p.tar_p_pg_stay(y, g), p.tar_p_pg_death(y, g), p.tar_p_pg_worse(y, g),
                p.tar_p_pg_better(y, g)), (t, g)


@pytest.mark.parametrize("edits, message", [
    ({"expense_table.csv": _item("item", admin_prem_pct=0.97)},
     "degenerate premium equivalence: the loadings exceed the premium"),
    ({"benefit_scale_table.csv": lambda t: t.assign(benefit_pct=0.0),
      "expense_table.csv": _item("item", admin_mth_pp=0.0, claim_expense_pp=0.0)},
     "the Beitrag is 0.0, not above 0"),
    ({"basis_table.csv": _item("param", rec_margin=10.0)},
     "the first-order recovery rate of pflegegrad 1 in policy year 1, 1.0, is not below 1"),
], ids=("loadings past the premium", "no benefit", "certain recovery"))
def test_a_tariff_no_premium_can_be_struck_on_is_refused_on_new_business(
        tmp_path, edits, message):
    """Such a tariff is refused naming the point, where ``Pflege_DE_S`` returns a premium
    below 0, or 0, or stops without naming one; and a policy in force, whose premium was
    struck long ago, still runs."""
    with reading(CASES.inputs(tmp_path, edits=edits), "tariff") as model:
        for label in (13, 24):
            text = raised(point(model, label).result_cf)
            assert text == f"ValueError: point_id {label}: {message}", text
        for label in (12, 23):
            assert raised(sweep, point(model, label)) is None, label


# ---------------------------------------------------------------------------
# The end of cover, the terminal age and the caps


def test_the_lives_that_outlast_the_last_month_are_counted_and_paid_nothing(
        tmp_path, sec_model, s_model):
    """The capped force of the last year of age lets a tenth of the active lives outlive a
    month, so a group in its last month at the valuation date leaves a tenth of itself, less
    the month's lapses: ``pols_maturity``, with which the exits make up ``policy_count``.

    ``Pflege_DE_S`` leaves the same lives past its frame, where nothing counts them.  One
    issued at the valuation date ends with 1e-23 of itself, so the group is a thousand
    policies in the state S reaches there.
    """
    s = projection(s_model, 13)
    row = CASES.committed().loc[[13]].assign(
        duration_mth=539, policy_count=1000.0,
        **{column: read(s, 539) for column, read in CASES.spec.state.items()})
    with reading(CASES.inputs(tmp_path, row), "last_month") as model:
        p = point(model, 13)
        assert p.proj_len() == 1 and p.duration_mth(0) == 539
        left = p.pols_maturity(0)
        assert left == pytest.approx(100.0 * (1.0 - p.lapse_rate_mth(0)), rel=1e-4)
        assert p.pols_if_at(0, p.AFT_DECR) == left == pytest.approx(
            1000.0 * s.pols_if(540) / s.pols_if(539), rel=1e-9)
        assert p.pols_death(0) + p.pols_lapse(0) + left == pytest.approx(
            1000.0, rel=1e-14)
        paid = (p.claims(0, p.ANNUITY) + p.rkw_pp(0) * p.pols_lapse(0)
                + p.brg_pp(0) * p.pols_death(0))
        assert p.net_cf(0) == pytest.approx(
            p.premiums(0) - paid - p.expenses(0) - p.claim_expenses(0), rel=1e-12)
        assert p.check_pols_roll_fwd() and p.check_states()
    new = point(sec_model, 13)
    assert 0.0 < new.pols_maturity(539) < 1e-22
    assert not any(new.pols_maturity(t) for t in range(539))


def _rate(column, value, from_age):
    """An edit of a biometric table: ``value`` in ``column`` from an attained age on."""
    return lambda t: t.assign(**{column: t[column].where(t["age"] < from_age, value)})


def _grades(**values):
    """An edit of *care_table.csv*: ``column=(grade, value)``."""
    return lambda t: t.assign(**{column: t[column].where(t["pflegegrad"] != g, value)
                                 for column, (g, value) in values.items()})


CAPPED = {
    "mort_table.csv": _rate("mort_rate", 1.0, 104),
    "incidence_table.csv": _rate("inc_rate", 1.0, 95),
    "care_table.csv": _grades(det_rate=(2, 1.0), rec_rate=(1, 1.0)),
    "basis_table.csv": _item("param", inc_cap=1.0, act_mort_margin=1.5,
                             care_mort_margin=1.2)}
"""Every rate at 1 somewhere, and every first-order one past it by its margin."""

NINETY = {"mort_table.csv": _rate("mort_rate", 1.0, 89),
          "basis_table.csv": _item("param", omega_age=90, beitragssumme_cap_age=70)}
"""A terminal age of 90."""

LEAST = {
    "mort_table.csv": lambda t: t.assign(
        mort_rate=t["mort_rate"].where(t["age"] == 109, 1e-9)),
    "incidence_table.csv": lambda t: t.assign(inc_rate=0.0),
    "care_table.csv": lambda t: t.assign(det_rate=0.0, rec_rate=0.0, mort_mult=0.001),
    "basis_table.csv": _item("param", act_mort_margin=0.001, care_mort_margin=0.001)}
"""The least death rates ``Data`` accepts, and no other way out of any state."""

FLOORED = {"check_net_cf_resid", "check_waiver_resid", "check_pols_roll_fwd_resid"}
"""The residuals in which the two models round apart, by design: ``TWIN_FLOORS`` in
*test_model_conventions_de.py* gives the reasons."""


@pytest.mark.parametrize("edits", (CAPPED, NINETY, LEAST), ids=(
    "the caps", "a cover to 90", "the least forces"))
def test_the_caps_and_the_terminal_age_are_pflege_de_s_s(tmp_path, edits):
    """On tables where every cap binds, on ones whose lives end at 90, and on ones where
    next to nothing leaves a state, a new-business point is still S's, cell by cell: a man
    of 65 on a *Risikozuschlag*.

    No committed input reaches a cap but the last year's certain death.  The caps are shown
    to bind: a rate of 1 is a force of 27.63 a year, ``-ln 1e-12``, and a margin takes no
    first-order rate past ``1 - 1e-12``, nor the incidence past ``inc_cap``.  The three
    residuals of :data:`FLOORED` are held to T1's floor on them, and every other cell to
    none.
    """
    s_folder = temp_inputs(tmp_path / "s", model_path(CASES.twin), edits=edits)
    folder = CASES.inputs(tmp_path / "sec", CASES.committed().loc[[13]], edits=edits)
    with reading(s_folder, "s") as s_model, reading(folder, "sec") as model:
        s, p = projection(s_model, 13), point(model, 13)
        full_sweep(s)
        for exempt, floor in ((CASES.exempt | FLOORED, 0.0),
                              (set(s.cells) - FLOORED, 1e-9)):
            assert twin_mismatches(s, p, exempt=exempt, codes=codes(p), atol=floor,
                                   arg_map=CASES.spec.twin_arg_map) == []
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))
        if edits is NINETY:
            assert p.proj_len() == 12 * (90 - 65)
        if edits is LEAST:
            assert 0.0 < p.tar_mort_force_care(0, 5) < 2e-15
        if edits is not CAPPED:
            return
        most = 1.0 - 1e-12
        old, very = 12 * (95 - 65), 12 * (104 - 65)
        for force in (p.mort_force(very), p.inc_force(old), p.det_force(0, 2),
                      p.rec_force(0, 1), p.tar_mort_force(39), p.tar_inc_force(old),
                      p.tar_mort_force_care(39, 5), p.tar_det_force(0, 2)):
            assert force == pytest.approx(27.6310, abs=1e-3)
        assert p.tar_mort_rate(39) == p.tar_mort_rate_care(39, 5) == most
        assert p.tar_det_rate(2) == most and p.tar_inc_rate(30) == p.inc_cap() == 1.0


def test_each_check_sees_the_fault_it_is_for(tmp_path):
    """With one formula a millionth out, the check that guards it is False, for one policy
    and for a million, on new business and on policies in force; with none out it is True.

    A check whose residual is 0 whatever the model does would say nothing, and one whose
    tolerance outgrew its block, or did not grow with it, would pass a faulty model or fail
    a right one.  The first-order equivalence says nothing of a policy in force; and with a
    *Leistungsdynamik*, point 21's, the units are held to no more than being no less than
    the lives.  The covers end at 90.
    """
    faults = {"check_net_cf": ("net_cf", "t", (13, 20, 21)),
              "check_pols_roll_fwd": ("pols_death", "t", (13, 20, 21)),
              "check_states": ("pols_dead_cum", "t", (13, 20, 21)),
              "check_waiver": ("pols_waived", "t", (13, 20, 21)),
              "check_esc_ledger": ("esc_pg", "t, g", (13, 20)),
              "check_prem_equiv": ("premium_mth_pp", "", (13,))}
    rows = CASES.committed().loc[[13, 20, 21]]
    folder = CASES.inputs(tmp_path, pd.concat([
        rows.assign(policy_count=1.0),
        rows.assign(policy_count=1e6).set_axis(rows.index + 1000)]), edits={
            **NINETY, KARENZ: lambda t: pd.concat([
                t[t["point_id"] == 20],
                t[t["point_id"] == 20].assign(point_id=1020)])})
    with reading(folder, "faults") as model:
        space = model.Projection
        for label in (13, 20, 21, 1013, 1020, 1021):
            p = point(model, label)
            assert all(p.cells[check]() is True for check in faults), label
        for check, (cell, names, seen) in faults.items():
            cells = space.cells[cell]
            shipped = cells.formula.source
            space.new_cells("shipped", formula=shipped)
            cells.formula = f"lambda {names}: 1.000001 * shipped({names})"
            for label in seen:
                for count in (0, 1000):
                    got = point(model, label + count).cells[check]()
                    assert got is False, (check, label + count)
            cells.formula = shipped
            del space.shipped


def test_a_terminal_age_past_the_caches_is_refused(tmp_path):
    """The compiled caches hold a cover to 110, which ``omega_age_max`` states."""
    edits = {"basis_table.csv": _item("param", omega_age=111)}
    with reading(CASES.inputs(tmp_path, edits=edits), "omega") as model:
        assert raised(point(model, 13).proj_len) == (
            "ValueError: point_id 13: omega_age 111 is above omega_age_max, 110")


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, on its inputs: every value, bit for bit.

    A dozen rows at a time, since a comparison holds each of its rows to its end, up to 140
    megabytes apiece, and the splice has sixty-eight.
    """
    build, karenz, lines = sec_build(SEC), spliced.edits[KARENZ], []
    for i in range(0, len(spliced.table), 12):
        rows = spliced.table.iloc[i:i + 12]
        folder = compiled_case(build, tmp_path / f"splice{i}", model_points=rows, edits={
            **spliced.edits, KARENZ: karenz[karenz["point_id"].isin(rows.index)]})
        lines += compiled_mismatches(build, folder, also=_pflege_c4_also)
        gc.collect()
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = CASES.compiled_inputs(build, tmp_path / "extremes", rows, edits)
    lines = compiled_mismatches(build, folder, also=_pflege_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, on new business and on policies in force in each ledger."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[13, 12, 20, 21, 22]]
    folder = CASES.compiled_inputs(build, tmp_path / "caps", table, CAPPED)
    lines = compiled_mismatches(build, folder, also=_pflege_c4_also)
    assert not lines, "\n".join(lines)



# BEGIN generated fingerprint: Pflege_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: Pflege_DE_SEC
