"""BU_DE_SEC: the Berufsunfaehigkeitsversicherung in force at a valuation date, compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the claims, which this model holds by onset and claim year, against
``BU_DE_S``'s lists by claim duration; the opening state, a share of the policies in force
in each of three ledgers; the claims and the run-off open at the valuation date, in closed
form; the caps, and the tariff no premium can be struck on; and C4, the compiled model
against modelx, on the splice grid, at the contract's extremes and where the caps bind
(DELIB-SEC-PLAN.md §5, §6.9).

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
    _bu_c4_also, compiled_case, compiled_mismatches, frame_mismatches, full_sweep, sweep)

SEC = "BU_DE_SEC"
FILE = "model_point_table_sec.csv"
CLAIMS, RUNOFF = "inforce_claims_sec.csv", "inforce_runoff_sec.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    cover = 12 * (proj["cover_end_age_max"] - proj["entry_age_min"])
    t, s, ages = cover + data["future_horizon_mth"] + 2, cover + 2, (
        proj["cover_end_age_max"] + 1)
    return {"t": t, ("t", "timing"): (t, 12), ("t", "kind"): (t, 12), ("t", "k"): (t, 12),
            ("t", "cy", "part"): (t, 12, 4),
            "s": s, ("s", "k"): (s, 12), ("s", "cy", "part"): (s, 12, 4),
            ("onset", "cy"): (s, 12),
            "z": t, "x": ages, ("x", "cy"): (ages, 12), "cy": 12}


def _extremes():
    """The longest frames the contract allows, from entry at 15 to an *Endalter* of 67, on a
    level contract and on an escalating one with a *Karenzzeit* of ten years: issued at the
    valuation date, 120 months after it, and in force with its cover's last month to run."""
    table = CASES.committed()
    level = table.loc[[1]].assign(entry_age=15)
    steep = table.loc[[4]].assign(entry_age=15, karenz_months=120, au_klausel=True,
                                  au_uplift=1.5)
    rows = pd.concat([level, steep.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


NUMBER, WHOLE_YEARS = "a number, 0 or more", "a whole number of years, 1 or more"
DUE = "on a policy in force with an instalment still to come"
PAID = ("rente_pay_pp_init must be the point's bu_rente_mth, raised by its "
        "leistungsdyn_rate at each anniversary of the onset, or more on a dynamik point; "
        "it is not")
STILL_PAID = ("rente_pay_pp_init must be the point's bu_rente_mth or more, and on a level "
              "point no more than its oldest claim was paid; it is not")
SHARES = (f"{FILE}: pols_actv_init and the shares of {CLAIMS} and {RUNOFF} must sum to 1 "
          "on a policy in force; they do not at point_id ")

CASES = Cases(
    sec=SEC,
    # Branches S's own points leave: an escalating contract whose Karenzzeit ends in the
    # second claim year, with an AU-Klausel that costs something, a Risikozuschlag and
    # benefits that end five years before cover; a claim eleven and a half years old at the
    # valuation date, which the ultimate claim year holds beside younger ones; and one still
    # inside its Karenzzeit then, and still paying premium.
    variants={101: (4, {"policy_id": "BU-V00101", "karenz_months": 15,
                        "prem_mode": "half_yearly", "beitragsdyn_rate": 0.05,
                        "au_klausel": True, "au_uplift": 1.25, "risk_factor": 1.2,
                        "benefit_end_age": 62}),
              102: (7, {"policy_id": "BU-V00102", "claim_duration_init": 139,
                        "leistungsdyn_rate": 0.03}),
              103: (7, {"policy_id": "BU-V00103", "karenz_months": 24,
                        "prem_mode": "quarterly"})},
    splices=((1, 1), (1, 143), (2, 12), (3, 287), (5, 6), (6, 30), (7, 4), (8, 60),
             (9, 215), (9, 263), (10, 200), (12, 443), (13, 12), (13, 24), (101, 16),
             (102, 5), (103, 15), (103, 16),
             # the full grid's
             (1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7), (5, 215),
             (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12), (10, 13),
             (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27), (101, 443),
             (101, 444), (102, 2), (102, 100), (103, 99)),
    futures=((1, 1), (8, 5), (13, 11), (4, 120), (9, 13), (101, 40)),
    full=frozenset({(1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7),
                    (5, 215), (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12),
                    (10, 13), (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27),
                    (101, 443), (101, 444), (102, 2), (102, 100), (103, 99), (4, -120),
                    (9, -13), (101, -40)}),
    # S's 0 in this column asks for the tariff's premium, which a policy in force brings;
    # and result_states publishes the reactivation rate by claim duration laid out along t,
    # which no restated row moves: the module compares its other columns below.
    splice_exempt=frozenset({"gross_prem_ann", "result_states"}),
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_if", "pols_if_at", "pols_new_biz",
        "pols_actv", "pols_death_actv", "pols_lapse", "pols_inception", "pols_dis_coh",
        "dis_val_coh", "pols_dis_year", "dis_val_year", "pols_dis", "pols_dis_paid",
        "dis_val_paid", "pols_death_dis", "pols_recovery", "runoff_value_in",
        "pols_runoff_slot", "runoff_val", "pols_runoff", "pols_death_runoff",
        "pols_reactivation", "pols_death", "pols_maturity_actv", "pols_maturity_dis",
        "pols_maturity_runoff", "pols_maturity", "pols_prem", "premiums", "surplus_credit",
        "claims", "expenses", "claim_expenses", "net_cf", "liability_cf"}),
    held=(("rechnungszins", 0.0025, ("prem_gross_level_pp", ("prem_gross_pp", (0,)))),
          ("inc_load_first", 1.5, ("prem_gross_level_pp",)),
          ("acq_rate", 0.02, ("prem_gross_level_pp",)),
          ("admin_flat_ann", 24.0, ("prem_gross_level_pp",)),
          ("inception_table.csv", lambda t: t.assign(inc_rate=1.1 * t["inc_rate"]),
           ("prem_gross_level_pp",)),
          ("freq_loading_table.csv", lambda t: t.assign(freq_load=t["freq_load"] + 0.01),
           ("freq_load", ("prem_gross_pp", (0,)), ("prem_zahl_pp", (0,))))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "entry_age": ("a whole number of years, 0 or more", (-1,)),
        "bu_rente_mth": ("a number above 0", (0.0, -1.0)),
        "cover_end_age": (WHOLE_YEARS, (0,)),
        "benefit_end_age": (WHOLE_YEARS, (0,)),
        "karenz_months": ("a whole number of months from 0 to 120", (-1, 121)),
        "leistungsdyn_rate": ("a number from 0 to below 1", (-0.01, 1.0, 2.0)),
        "beitragsdyn_rate": ("a number from 0 to below 1", (-0.01, 1.0, 3.0)),
        "gross_prem_ann": (NUMBER, (-1.0,)),
        "beitragsverrechnung": ("a number from 0 to 1", (-0.1, 1.01, 70.0)),
        "risk_factor": ("a number above 0", (0.0, -1.0)),
        "au_uplift": ("a number above 0", (0.0, -1.0)),
        "wiedereingliederung_months": ("a whole number of months, 0 or more", (-1,)),
        "freq_load_init": ("a number from 0 to below 2", (-0.1, 2.0, 105.0)),
        "pols_actv_init": ("a number from 0 to 1", (-0.1, 1.01, 99.1)),
    },
    # A level premium has no Beitragsdynamik, and a point without the AU-Klausel no uplift.
    read_on={"beitragsdyn_rate": (4, 14), "au_uplift": (10, 19)},
    # A quarter less of the active share is not a state: the shares sum to 1, within 1e-10.
    # The mixed group below says what the share does.
    moves={"pols_actv_init": (6, 1.0 - 5e-11)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("benefits that end at entry", put(9, benefit_end_age=45),
         f"{FILE}: benefit_end_age must be above entry_age; it is not at point_id [9]"),
        ("benefits past the cover", put(9, benefit_end_age=68),
         f"{FILE}: benefit_end_age must be cover_end_age or less; it is not at point_id "
         "[9]"),
        ("in force without its premium", put(14, gross_prem_ann=0.0),
         f"{FILE}: gross_prem_ann must be above 0 {DUE}; it is not at point_id [14]"),
        ("in force without its surcharge", put(14, freq_load_init=0.0),
         f"{FILE}: freq_load_init must be 1 or more {DUE}; it is not at point_id [14]"),
        ("a surcharge given without its 1", put(15, freq_load_init=0.03),
         f"{FILE}: freq_load_init must be 1 or more {DUE}; it is not at point_id [15]"),
        ("a surcharge on new business", put(3, freq_load_init=1.05),
         f"{FILE}: freq_load_init must be 0 on a policy not in force, duration_mth 0 or "
         "less; it is not at point_id [3]"),
        ("a share on new business", put(3, pols_actv_init=1.0),
         f"{FILE}: pols_actv_init must be 0 on a policy not in force, duration_mth 0 or "
         "less; it is not at point_id [3]"),
        ("shares that do not sum to 1", put(14, pols_actv_init=0.99),
         f"{SHARES}[14]"),
        ("shares that sum to 1 and a hair", put(6, pols_actv_init=1.0 - 2e-10),
         f"{SHARES}[6]"),
        ("a premium form that is neither", put(5, premium_form="steigend"),
         f"{FILE}: premium_form must be level or dynamik; it is not at point_id [5]"),
        ("a Zahlweise with no row", put(5, prem_mode="weekly"),
         "freq_loading_table.csv has no row for the prem_mode of point_id [5]"),
        ("a Berufsgruppe with no row", put(5, berufsgruppe="BG6"),
         "occupation_table.csv has no row for the berufsgruppe of point_id [5]"),
        ("a clause that is neither", put(5, au_klausel="ja"),
         f"{FILE}: au_klausel must be True or False; it is not at point_id [5]"),
        ("a blank clause", put(5, au_klausel=None),
         f"{FILE}: au_klausel must be True or False; it is not at point_id [5]"),
    ),
    tables=(
        ("claims without their Rente", CLAIMS,
         lambda t: t.drop(columns="rente_pay_pp_init"),
         f"{CLAIMS} has no rente_pay_pp_init column"),
        ("a claim of no point", CLAIMS, _cell("point_id", None),
         f"{CLAIMS}: point_id must be a whole number; it is not on line [2]"),
        ("a claim of half a month", CLAIMS, _cell("z", 1.5, 5),
         f"{CLAIMS}: z must be a whole number; it is not on line [5]"),
        ("a claim of a point the table lacks", CLAIMS, _cell("point_id", 99),
         f"{CLAIMS}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a claim on new business", CLAIMS, _cell("point_id", 1),
         f"{CLAIMS}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one duration", CLAIMS, _cell("z", 1, 4),
         f"{CLAIMS}: a point must have one row for a z; it has more on line [4]"),
        ("a claim that has not begun", CLAIMS, _cell("z", 0, 3),
         f"{CLAIMS}: z must be from 1 to the point's duration_mth; it is not on line [3]"),
        ("a claim older than its policy", CLAIMS, _cell("z", 201),
         f"{CLAIMS}: z must be from 1 to the point's duration_mth; it is not on line [2]"),
        ("a share above 1", CLAIMS, _cell("pols_dis_init", 100.0),
         f"{CLAIMS}: pols_dis_init must be a number from 0 to 1; it is not on line [2]"),
        ("a claim without a Rente", CLAIMS, _cell("rente_pay_pp_init", 0.0),
         f"{CLAIMS}: {PAID} on line [2]"),
        ("a Rente a year", CLAIMS, _cell("rente_pay_pp_init", 21600.0),
         f"{CLAIMS}: {PAID} on line [2]"),
        ("an endless Rente", CLAIMS, _cell("rente_pay_pp_init", math.inf, 3),
         f"{CLAIMS}: {PAID} on line [3]"),
        ("a run-off without its share", RUNOFF,
         lambda t: t.drop(columns="pols_runoff_init"),
         f"{RUNOFF} has no pols_runoff_init column"),
        ("a run-off of no month", RUNOFF, _cell("k", None),
         f"{RUNOFF}: k must be a whole number; it is not on line [2]"),
        ("a run-off of a point the table lacks", RUNOFF, _cell("point_id", 99),
         f"{RUNOFF}: point_id must be one of {FILE}; it is not on line [2]"),
        ("a run-off on new business", RUNOFF, _cell("point_id", 1),
         f"{RUNOFF}: point_id must be of a policy in force, duration_mth above 0; it is "
         "not on line [2]"),
        ("two rows for one month", RUNOFF, _cell("k", 1, 3),
         f"{RUNOFF}: a point must have one row for a k; it has more on line [3]"),
        ("a run-off of a year", RUNOFF, _cell("k", 12, 4),
         f"{RUNOFF}: k must be from 1 to 11 and below the point's duration_mth; it is not "
         "on line [4]"),
        ("a run-off as old as its policy", RUNOFF, _cell("point_id", 19),
         f"{RUNOFF}: k must be from 1 to 11 and below the point's duration_mth; it is not "
         "on line [2]"),
        ("a share below 0", RUNOFF, _cell("pols_runoff_init", -0.1),
         f"{RUNOFF}: pols_runoff_init must be a number from 0 to 1; it is not on line [2]"),
        ("a run-off below the insured Rente", RUNOFF, _cell("rente_pay_pp_init", 1900.0, 5),
         f"{RUNOFF}: {STILL_PAID} on line [5]"),
        ("a run-off above any claim's Rente", RUNOFF, _cell("rente_pay_pp_init", 2400.0, 5),
         f"{RUNOFF}: {STILL_PAID} on line [5]"),
        ("inception without its rate", "inception_table.csv",
         lambda t: t.drop(columns="inc_rate"),
         "inception_table.csv has no inc_rate column"),
        ("no inception at all", "inception_table.csv", lambda t: t.iloc[:0],
         "inception_table.csv has no rows"),
        ("an inception age past 150", "inception_table.csv", _cell("age", 151, 7),
         "inception_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[7]"),
        ("an inception rate past 1", "inception_table.csv",
         _cell("inc_rate", math.nextafter(1.0, 2.0), 8),
         "inception_table.csv: inc_rate must be a number from 0 to 1; it is not on line "
         "[8]"),
        ("a gap in the inception ages", "inception_table.csv", lambda t: t.drop(index=9),
         "inception_table.csv: the ages must run without a gap or a repeat"),
        ("claim years without their factor", "claim_duration_table.csv",
         lambda t: t.drop(columns="mort_dis_sel_factor"),
         "claim_duration_table.csv has no mort_dis_sel_factor column"),
        ("a reactivation rate past 1", "claim_duration_table.csv",
         _cell("recov_rate", 25.0),
         "claim_duration_table.csv: recov_rate must be a number from 0 to 1; it is not on "
         "line [2]"),
        ("a select factor below 0", "claim_duration_table.csv",
         _cell("mort_dis_sel_factor", -1.0, 3),
         "claim_duration_table.csv: mort_dis_sel_factor must be a number, 0 or more; it is "
         "not on line [3]"),
        ("ten claim years", "claim_duration_table.csv", lambda t: t.iloc[:10],
         "claim_duration_table.csv: the claim years must run from 1 to 11, each once, the "
         "last the ultimate"),
        ("a twelfth claim year", "claim_duration_table.csv",
         lambda t: pd.concat([t, t.tail(1).assign(dur_year=12)]),
         "claim_duration_table.csv: the claim years must run from 1 to 11, each once, the "
         "last the ultimate"),
        ("mortality without the claims' rate", "mortality_table.csv",
         lambda t: t.drop(columns="mort_rate_dis"),
         "mortality_table.csv has no mort_rate_dis column"),
        ("no mortality at all", "mortality_table.csv", lambda t: t.iloc[:0],
         "mortality_table.csv has no rows"),
        ("half a year of age", "mortality_table.csv", _cell("age", 20.5, 4),
         "mortality_table.csv: age must be a whole number from 0 to 150; it is not on line "
         "[4]"),
        ("an active death rate below 0", "mortality_table.csv",
         _cell("mort_rate_actv", -0.001, 5),
         "mortality_table.csv: mort_rate_actv must be a number from 0 to 1; it is not on "
         "line [5]"),
        ("a claims' death rate that is no number", "mortality_table.csv",
         _cell("mort_rate_dis", "x", 6),
         "mortality_table.csv: mort_rate_dis must be a number from 0 to 1; it is not on "
         "line [6]"),
        ("a mortality age twice", "mortality_table.csv", _cell("age", 19, 2),
         "mortality_table.csv: the ages must run without a gap or a repeat"),
        ("occupations without their loading", "occupation_table.csv",
         lambda t: t.drop(columns="occ_factor"),
         "occupation_table.csv has no occ_factor column"),
        ("a Berufsgruppe twice", "occupation_table.csv", _cell("berufsgruppe", "BG1", 3),
         "occupation_table.csv: berufsgruppe must appear once; it does not at berufsgruppe "
         "['BG1']"),
        ("a loading of nothing", "occupation_table.csv", _cell("occ_factor", 0.0, 3),
         "occupation_table.csv: occ_factor must be a number above 0; it is not at "
         "berufsgruppe ['BG2']"),
        ("lapses without their rate", "lapse_table.csv",
         lambda t: t.drop(columns="lapse_rate"),
         "lapse_table.csv has no lapse_rate column"),
        ("no lapses at all", "lapse_table.csv", lambda t: t.iloc[:0],
         "lapse_table.csv has no rows"),
        ("a lapse rate past 1", "lapse_table.csv", _cell("lapse_rate", 4.0, 3),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [3]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=2),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("instalments without their months", "freq_loading_table.csv",
         lambda t: t.drop(columns="prem_mode_months"),
         "freq_loading_table.csv has no prem_mode_months column"),
        ("a Zahlweise twice", "freq_loading_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_loading_table.csv: prem_mode must appear once; it does not at prem_mode "
         "['annual']"),
        ("a bill every five months", "freq_loading_table.csv", _cell("prem_mode_months", 5),
         "freq_loading_table.csv: prem_mode_months must divide the 12 months of a year; it "
         "does not at prem_mode ['annual']"),
        ("a surcharge without its 1", "freq_loading_table.csv", _cell("freq_load", 0.05, 5),
         "freq_loading_table.csv: freq_load must be a number from 1 to below 2; it is not "
         "at prem_mode ['monthly']"),
    ),
    not_issued=(
        ("an Eintrittsalter under 15", 1, {"entry_age": 14},
         "entry_age 14 is below entry_age_min, 15"),
        ("a cover past 67", 1, {"cover_end_age": 68},
         "cover_end_age 68 is above cover_end_age_max, 67"),
        ("in force past its cover", 17, {"duration_mth": 120},
         "duration_mth 120 is at or past the end of cover, policy month 120"),
    ),
    # New business, a claim alone, every state at once, a last month, benefits over before
    # cover, a Karenzzeit of twelve months, and a policy issued later.
    sampled=(8, 7, 14, 17, 18, 22, 24),
    unread=(
        ("a Beitragsdynamik on a level premium", 7, {}, {"beitragsdyn_rate": None}),
        ("the uplift of a clause not elected", 7, {}, {"au_uplift": None}),
        ("a premium with no instalment left", 14, {"duration_mth": 500},
         {"gross_prem_ann": None, "freq_load_init": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("claim_maint_cost_mth", 24.0, "claim_expenses", [13]),
)


@pytest.fixture(autouse=True)
def _release(request):
    """Drop the points a test projected on a model the module shares, whose claims are up to
    two hundred megabytes a point in modelx."""
    yield
    for name in ("sec_model", "s_model", "spliced"):
        if name in request.fixturenames:
            model = request.getfixturevalue(name)
            model = model.sec if name == "spliced" else model
            model.Projection.clear_items()


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""
