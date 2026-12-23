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
    """The longest frames the contract allows, from entry at 15 to an *Endalter* of 67: a
    level contract issued at the valuation date, and an escalating one, with a *Karenzzeit*
    of ten years and an *AU-Klausel* that costs something, issued 120 months after it."""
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
    # inside its Karenzzeit then, and still paying premium, on a contract without a
    # Wiedereingliederungshilfe whose benefits end seven years before cover.
    variants={101: (4, {"policy_id": "BU-V00101", "karenz_months": 15,
                        "prem_mode": "half_yearly", "beitragsdyn_rate": 0.05,
                        "au_klausel": True, "au_uplift": 1.25, "risk_factor": 1.2,
                        "benefit_end_age": 62}),
              102: (7, {"policy_id": "BU-V00102", "claim_duration_init": 139,
                        "leistungsdyn_rate": 0.03}),
              103: (7, {"policy_id": "BU-V00103", "karenz_months": 24,
                        "prem_mode": "quarterly", "benefit_end_age": 60,
                        "wiedereingliederung_months": 0})},
    splices=((1, 1), (1, 143), (2, 12), (3, 287), (5, 6), (6, 30), (7, 4), (8, 60),
             (9, 215), (9, 263), (10, 200), (12, 443), (13, 12), (13, 24), (101, 16),
             (102, 5), (103, 16), (103, 120),
             # the full grid's
             (1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7), (5, 215),
             (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12), (10, 13),
             (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27), (101, 443),
             (101, 444), (102, 2), (102, 100), (103, 15), (103, 99)),
    futures=((1, 1), (8, 5), (13, 11), (4, 120), (9, 13), (101, 40)),
    full=frozenset({(1, 443), (2, 299), (3, 132), (4, 35), (4, 36), (4, 503), (5, 7),
                    (5, 215), (6, 1), (6, 263), (7, 5), (7, 183), (8, 1), (8, 119), (9, 12),
                    (10, 13), (11, 13), (11, 347), (12, 1), (13, 203), (101, 15), (101, 27),
                    (101, 443), (101, 444), (102, 2), (102, 100), (103, 15), (103, 99),
                    (4, -120), (9, -13), (101, -40)}),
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
    # A quarter less of either is not a state: a surcharge is 1 or more, and the shares sum
    # to 1, within 1e-10.  The mixed group below says what the active share does.
    moves={"freq_load_init": (6, 1.05), "pols_actv_init": (6, 1.0 - 5e-11)},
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
        ("the last instalment due in month 0, and no premium",
         put(14, duration_mth=492, gross_prem_ann=0.0),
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
        ("a premium with no instalment left", 14, {"duration_mth": 493},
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


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="prem_mode_months"), "has no prem_mode_months column"),
    (lambda t: pd.concat([t, t.head(1)]),
     "prem_mode must appear once; it does not at prem_mode ['annual']"),
    (_cell("prem_mode_months", 5),
     "prem_mode_months must divide the 12 months of a year; it does not at prem_mode "
     "['annual']"),
    (_cell("freq_load", 0.05, 5),
     "freq_load must be a number from 1 to below 2; it is not at prem_mode ['monthly']"),
], ids=("no months", "a Zahlweise twice", "a bill every five months",
        "a surcharge without its 1"))
def test_the_payment_frequencies_are_checked_as_the_model_points_are_read(
        tmp_path, edit, message):
    """A policy in force is asked for its premium only while an instalment is still to come,
    which the months between two of them say.  So the model point table reads the payment
    frequencies, and a file that holds none it can run on is refused there."""
    file = "freq_loading_table.csv"
    with reading(CASES.inputs(tmp_path, edits={file: edit}), "frequency") as model:
        text = raised(model.Data.model_point_table)
        colon = "" if message.startswith("has no") else ":"
        assert text == f"ValueError: {file}{colon} {message}", text


# ---------------------------------------------------------------------------
# The claims, by onset and claim year, against S's lists by claim duration


def _year(listed, cy):
    """What one of S's lists by claim duration holds in claim year ``cy``, the eleventh
    being every duration from 121 on."""
    return listed[12 * cy - 12:None if cy == 11 else 12 * cy]


@pytest.mark.parametrize("kind, s_point, month", [
    ("twin", 5, None), ("twin", 7, None), ("twin", 102, None), ("derived", 1, 143),
    ("derived", 101, 16), ("derived", 103, 16)],
    ids=lambda value: str(value))
def test_the_claims_of_a_claim_year_are_s_s_over_its_durations(spliced, kind, s_point,
                                                               month):
    """``BU_DE_S`` lists a month's claims by claim duration, shifting the list each month;
    this model finds them by their onset.

    A claim year's count, and its count times the *BU-Rente* each claim is on, are the sums
    of S's lists over the year's durations; the *Karenzzeit* parts them where S cuts its
    list; and a group of claims enters each claim year as S's list has it there, the
    eleventh with every older group that is as many months from its next increase.
    """
    s = spliced.s_point(s_point)
    p, d = spliced.row(kind, s_point, month)
    karenz, last, found = p.karenz_months(), p.proj_len() - 1, []
    for t in sorted({*range(0, last, 7), last}):
        u, lists = p.duration_mth(t), s.dis_cohorts(t + d)
        for cells, listed in (("pols_dis_", lists[0]), ("dis_val_", lists[1])):
            unpaid = [n if z <= karenz else 0.0 for z, n in enumerate(listed, start=1)]
            paid = [0.0 if z <= karenz else n for z, n in enumerate(listed, start=1)]
            for cy in range(1, 12):
                for part, values in ((p.ALL, listed), (p.UNPAID, unpaid), (p.PAID, paid)):
                    want = sum(_year(values, cy))
                    got = p.cells[cells + "year"](t, cy, part)
                    if not close(want, got):
                        found.append(f"{cells}year({t}, {cy}, {part}): {got}, S's {want}")
                z = 12 * cy - 11
                if z <= u:
                    want = sum(listed[z - 1::12] if cy == 11 else listed[z - 1:z])
                    got = p.cells[cells + "coh"](u - z, cy)
                    if not close(want, got):
                        found.append(f"{cells}coh({u - z}, {cy}): {got}, S's {want}")
    assert not found, f"{len(found)} differ, first:\n  " + "\n  ".join(found[:10])


def test_the_claim_rates_are_s_s_by_claim_year(sec_model, s_model):
    """S returns a month's eleven rates as one tuple, and this model one number for an
    attained age and a claim year: the same, on both bases, at every age point 4 reaches."""
    s, p = projection(s_model, 4), point(sec_model, 4)
    for u in range(0, s.first_len(), 12):
        x = s.age(u)
        assert x == s.age_first(u) == p.age(u) == p.age_first(u)
        for cy in range(1, 12):
            want = (s.mort_rate_dis_mth_year(u)[cy - 1], s.recov_rate_mth_year()[cy - 1],
                    s.mort_rate_dis_first_mth_year(u)[cy - 1],
                    s.recov_rate_first_mth_year()[cy - 1])
            got = (p.mort_rate_dis_mth_year(x, cy), p.recov_rate_mth_year(cy),
                   p.mort_rate_dis_first_mth_year(x, cy), p.recov_rate_first_mth_year(cy))
            assert got == pytest.approx(want, rel=1e-13), (x, cy)
            assert p.dis_surv_mth(x, cy) == (1.0 - got[0]) * (1.0 - got[1])
            assert p.dis_surv_first_mth(x, cy) == (1.0 - got[2]) * (1.0 - got[3])


def test_the_survivors_leave_with_the_last_month(sec_model, s_model):
    """S's frame ends with every ledger still holding lives, which its cells carry one month
    further.  Here they leave each ledger as the last month's :func:`pols_maturity`, and
    the count's instants are S's in every month before."""
    for label in (1, 5, 7, 8):
        s, p = projection(s_model, label), point(sec_model, label)
        n = s.proj_len()
        last = p.proj_len() - 1
        assert last == n - 1
        want = (s.pols_actv(n), s.pols_dis(n), s.pols_runoff(n), s.pols_if(n))
        got = (p.pols_maturity_actv(last), p.pols_maturity_dis(last),
               p.pols_maturity_runoff(last), p.pols_maturity(last))
        assert min(want) > 0.0 and got == pytest.approx(want, rel=1e-9), label
        assert p.pols_if_at(last, p.AFT_DECR) == pytest.approx(0.0, abs=1e-14)
        for t in range(n):
            assert close(p.pols_if_at(t, p.BEF_DECR), s.pols_if_at(t, "BEG")), (label, t)
            if t < last:
                assert p.pols_maturity(t) == 0.0
                assert close(p.pols_if_at(t, p.AFT_DECR), s.pols_if_at(t, "END")), (label,
                                                                                    t)


@pytest.mark.parametrize("months", (1, 5, 11))
def test_a_run_off_of_another_length_is_s_s_too(months):
    """``runoff_months`` counts slots: with one, five or eleven of them the twin is S's, on
    both bases, whole."""
    refs = {"runoff_months": months}
    with (reading(model_path("BU_DE_S"), "slots", refs) as s_model,
          reading(model_path(SEC), "slots", refs) as model):
        s, p = projection(s_model, 8), point(model, 8)
        full_sweep(s)
        assert frame_mismatches(s.result_cf(), p.result_cf(), atol=0.0) == []
        assert CASES.twin_faults(s, p, 0) == []


@pytest.mark.parametrize("kind, s_point, month", [
    ("twin", 7, None), ("derived", 9, 215), ("derived", 101, 16), ("future", 8, -5)],
    ids=lambda value: str(value))
def test_the_transitions_go_on_and_the_profile_by_claim_duration_starts_anew(
        spliced, kind, s_point, month):
    """``result_states`` is S's from month ``d`` on, but for ``recov_rate``, which is no
    rate of a month: it lays the reactivation rates out by claim duration, from the first,
    on either model's frame."""
    s = spliced.s_point(s_point)
    p, d = spliced.row(kind, s_point, month)
    mine, theirs = p.result_states(), s.result_states()
    assert list(mine.columns) == list(theirs.columns)
    moved = [column for column in mine.columns if column != "recov_rate"]
    assert frame_mismatches(theirs, mine, t_offset=d, columns=moved, atol=0.0) == []
    assert mine["recov_rate"].tolist() == [s.recov_rate(t + 1) for t in range(len(mine))]


# ---------------------------------------------------------------------------
# What a policy in force brings with it


def test_in_force_no_cell_of_the_pricing_run_is_read():
    """The guaranteed premium of a policy in force is read, not struck again: neither
    report and no check of it evaluates a cell of the first-order run, whose basis is
    today's.  On new business they evaluate every one."""
    with reading(model_path(SEC), "pricing") as model:
        for label in (7, 14, 18, 22):
            p = point(model, label)
            sweep(p)
            read = [name for name, cells in p.cells.items()
                    if "_first" in name and list(cells.keys())]
            assert read == [], label
        p = point(model, 8)
        sweep(p)
        assert [name for name, cells in p.cells.items()
                if "_first" in name and not list(cells.keys())] == []


def _in_force(rows, claims=(), runoff=()):
    """The table of the points ``rows``, each ``(base label, {column: value})``, labelled
    from 1, and the edits that make the companions hold ``claims`` and ``runoff`` alone:
    ``(label, z or k, share, BU-Rente)`` each."""
    table = pd.concat([CASES.committed().loc[[base]].assign(**values)
                       for base, values in rows])
    table = table.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id"))
    held = {CLAIMS: pd.DataFrame(claims, columns=["point_id", "z", "pols_dis_init",
                                                  "rente_pay_pp_init"]),
            RUNOFF: pd.DataFrame(runoff, columns=["point_id", "k", "pols_runoff_init",
                                                  "rente_pay_pp_init"])}
    return table, {file: (lambda _, frame=frame: frame) for file, frame in held.items()}


def test_a_mixed_group_is_the_sum_of_its_parts(tmp_path):
    """A group in force opens with a share of its policies in each state, and pays what the
    parts would, each a point of its own.

    Nine tenths active; a claim five months old on 1,700 a month; one of 140 months, held
    with the younger claims of the ultimate year, on 2,000; and a claim that ended two
    months ago, still paid 1,650.  Every column of the cash flows and of the transitions is
    the shares' sum.
    """
    base = {"duration_mth": 200, "policy_count": 1.0}
    shares = {2: 0.90, 3: 0.06, 4: 0.03, 5: 0.01}
    table, edits = _in_force(
        [(14, base | {"pols_actv_init": active}) for active in (0.90, 1.0, 0.0, 0.0, 0.0)],
        claims=[(1, 5, 0.06, 1700.0), (1, 140, 0.03, 2000.0), (3, 5, 1.0, 1700.0),
                (4, 140, 1.0, 2000.0)],
        runoff=[(1, 2, 0.01, 1650.0), (5, 2, 1.0, 1650.0)])
    with reading(CASES.inputs(tmp_path, table, edits), "mixed") as model:
        assert model.Data.pols_dis_init()[3, 128] == 1.0       # 140, folded into the year
        paid = [point(model, label).claims(0, model.Projection.BU_RENTE)
                for label in range(1, 6)]
        assert paid == pytest.approx([178.5, 0.0, 1700.0, 2000.0, 1650.0], rel=1e-14)
        for report in ("result_cf", "result_states"):
            frames = {label: point(model, label).cells[report]() for label in range(1, 6)}
            per_policy = [c for c in frames[1].columns
                          if not c.startswith(("pols_", "premiums", "surplus", "claim",
                                               "expenses", "net_cf", "liability_cf"))]
            total = sum(share * frames[label] for label, share in shares.items())
            total[per_policy] = frames[2][per_policy]
            assert frame_mismatches(total, frames[1], rtol=1e-9, atol=1e-12) == []


def _nothing_ends():
    """The input files without a claim, a death, a recovery or a lapse to come: what is
    left of a claim is its contract."""
    return {"inception_table.csv": lambda t: t.assign(inc_rate=0.0),
            "claim_duration_table.csv": lambda t: t.assign(recov_rate=0.0),
            "mortality_table.csv": lambda t: t.assign(mort_rate_actv=0.0,
                                                      mort_rate_dis=0.0),
            "lapse_table.csv": lambda t: t.assign(lapse_rate=0.0)}


def test_an_open_claim_is_paid_as_its_contract_says(tmp_path):
    """With nothing to end it, a claim open at the valuation date is a closed form.

    Model point 7's is in its ninth month, on 1,800 a month.  It rises by 2 % in month 4,
    on the first anniversary of its onset, and every twelfth month after, whatever the
    policy's own anniversary, and pays to the end of the *Leistungsdauer*: at an
    *Endalter* of 60 for benefits, to month 99, while the claim is held to the end of cover.
    Under a *Karenzzeit* of 24 months it is first paid in month 16, its twenty-fifth, and
    pays premium until then.
    """
    table, edits = _in_force(
        [(7, {}), (7, {"benefit_end_age": 60}), (7, {"karenz_months": 24})],
        claims=[(label, 9, 1.0, 1800.0) for label in (1, 2, 3)])
    with reading(CASES.inputs(tmp_path, table, edits | _nothing_ends()), "claim") as model:
        for label, first, end in ((1, 0, 184), (2, 0, 100), (3, 16, 184)):
            p = point(model, label)
            df = p.result_cf()
            assert len(df) == 184 and (df["pols_dis"] == 1.0).all()
            for t in range(184):
                want = 1800.0 * 1.02 ** ((8 + t) // 12) if first <= t < end else 0.0
                assert df.at[t, "claims_bu_rente"] == pytest.approx(want, rel=1e-13), t
                assert df.at[t, "pols_prem"] == (1.0 if t < first else 0.0), (label, t)


def test_a_run_off_is_paid_to_its_end_and_then_pays_premium_again(tmp_path):
    """A claim that ended two months before the valuation date has two of its three months
    left: it is paid in months 0 and 1, the *Wiedereingliederungshilfe* of six *Renten*
    falls due as the run-off completes, and from month 2 the policy is active and pays
    its premium.  Nothing raises the amount."""
    table, edits = _in_force([(7, {})], runoff=[(1, 2, 1.0, 1836.0)])
    with reading(CASES.inputs(tmp_path, table, edits | _nothing_ends()), "runoff") as model:
        p = point(model, 1)
        df = p.result_cf()
        assert df["pols_runoff"].tolist() == [1.0, 1.0] + [0.0] * 182
        assert df["pols_actv"].tolist() == [0.0, 0.0] + [1.0] * 182
        assert df["claims_bu_rente"].tolist() == [1836.0, 1836.0] + [0.0] * 182
        assert df["claims_reintegration"].tolist() == [0.0, 6 * 1836.0] + [0.0] * 182
        assert df["premiums"].iloc[:2].tolist() == [0.0, 0.0]
        assert df["premiums"].iloc[2] == pytest.approx(2690.9313813791414 * 1.05 / 12)


def test_a_rente_no_payment_reads_is_not_asked_for(tmp_path):
    """Past the *Leistungsendalter* a claim is held and paid nothing.  On a contract without
    a *Wiedereingliederungshilfe* nothing reads what it was paid, so the amounts of point
    18's companions may be blank; on one with it, a run-off still ends in a payment, and
    they may not."""
    def blank(cut):
        return lambda frame: cut(frame).assign(rente_pay_pp_init=None)
    for case, months in (("without", 0), ("with", 6)):
        table = CASES.committed().loc[[18]].assign(wiedereingliederung_months=months)
        edits = {file: blank(cut) for file, cut in CASES.companions(table).items()}
        given = CASES.inputs(tmp_path / f"{case}-given", table)
        blanked = CASES.inputs(tmp_path / f"{case}-blank", table, edits)
        with reading(given, case) as was, reading(blanked, case) as now:
            text = raised(point(now, 18).result_cf)
            if months:
                assert text == f"ValueError: {RUNOFF}: {STILL_PAID} on line [2, 3, 4]", text
            else:
                assert text is None
                assert point(now, 18).result_cf().equals(point(was, 18).result_cf())


def test_a_rente_may_be_rounded_and_is_held_to_its_contract(tmp_path):
    """What a claim is paid passes to 1 per cent either way, so that an extract may round
    it, and is refused past that: here point 7's 1,800, and the run-off of point 15, from
    its insured 2,000 to the 2,343.32 its oldest claim was paid."""
    for file, line, column, low, high in ((CLAIMS, 2, PAID, 1800.0, 1800.0),
                                          (RUNOFF, 5, STILL_PAID, 2000.0,
                                           2000.0 * 1.02 ** 8)):
        for value, passes in ((0.992 * low, True), (0.988 * low, False),
                              (1.008 * high, True), (1.012 * high, False)):
            edits = {file: _cell("rente_pay_pp_init", value, line)}
            with reading(CASES.inputs(tmp_path / f"{file}{value}", edits=edits),
                         "rounded") as model:
                text = raised(model.Data.inforce_claims if file == CLAIMS
                              else model.Data.inforce_runoff)
                assert text == (None if passes else
                                f"ValueError: {file}: {column} on line [{line}]"), value


def test_a_run_off_is_no_longer_than_runoff_months(tmp_path):
    """``proj_len()`` refuses policies in a month of the run-off the contract does not have,
    and a Reference that is no count of months; new business, which brings none, runs on
    any it takes."""
    says = "ValueError: point_id {}: {} has policies in month {} of a run-off of " \
           "runoff_months, {}"
    with reading(CASES.inputs(tmp_path, edits={RUNOFF: _cell("k", 4, 4)}), "four") as model:
        assert raised(point(model, 14).proj_len) == says.format(14, RUNOFF, 4, 3)
        assert raised(point(model, 15).proj_len) is None
    with reading(model_path(SEC), "two", {"runoff_months": 2}) as model:
        for label in (14, 22):
            assert raised(point(model, label).proj_len) == says.format(label, RUNOFF, 3, 2)
        assert raised(point(model, 8).result_cf) is None
    for value in (0, 12, 2.5, float("nan"), float("inf")):
        with reading(model_path(SEC), "slots", {"runoff_months": value}) as model:
            assert raised(point(model, 8).proj_len) == (
                "ValueError: runoff_months must be a whole number of months from 1 to 11, "
                f"not {float(value)}")


# ---------------------------------------------------------------------------
# The tariff no premium can be struck on, and the caps


@pytest.mark.parametrize("refs, taken", [
    ({"admin_prem_rate": 1.0}, "acq_rate 0.025 and admin_prem_rate 1.0"),
    ({"acq_rate": 0.9}, "acq_rate 0.9 and admin_prem_rate 0.09"),
], ids=("administration", "acquisition"))
def test_a_tariff_no_premium_can_be_struck_on_is_refused_on_new_business(refs, taken):
    """Loadings that take the whole *Bruttobeitrag* are refused naming the point, where
    ``BU_DE_S`` struck a premium below 0; a policy in force, whose premium was struck long
    ago, and a point that overrides the tariff's still run."""
    with reading(model_path(SEC), "tariff", refs) as model:
        for label in (8, 24):
            assert raised(point(model, label).result_cf) == (
                f"ValueError: point_id {label}: no Bruttobeitrag can be struck, {taken} "
                "taking all of it")
        for label in (7, 13, 17):
            assert raised(point(model, label).result_cf) is None
    with reading(model_path("BU_DE_S"), "tariff", refs) as model:
        assert projection(model, 8).prem_gross_level_pp() < 0.0


# Rates that reach certainty in the last ages of an Endalter of 60, on both bases: annual
# rates of 1 in the tables, which the loadings and the select factors carry past it.
CERTAIN_REFS = {"recov_load_first": 1.2, "mort_actv_load_first": 1.3}


def _certain():
    """The input files :data:`CERTAIN_REFS` belongs with."""
    return {
        "inception_table.csv": lambda t: t.assign(
            inc_rate=t["inc_rate"].where(t["age"] < 58, 1.0)),
        "mortality_table.csv": lambda t: t.assign(
            mort_rate_dis=t["mort_rate_dis"].where(t["age"] < 58, 1.0),
            mort_rate_actv=t["mort_rate_actv"].where(t["age"] != 59, 1.0)),
        "claim_duration_table.csv": lambda t: t.assign(
            recov_rate=t["recov_rate"].where(t["dur_year"] != 1, 0.9))}


def test_each_rate_is_capped_at_certainty(tmp_path):
    """The rates a loading composes are capped at 1.  Past it the monthly root is a complex
    number, which ``BU_DE_S`` would return; and at it a month takes everyone.

    Point 8 is 50 at issue and insured to 60, in a class with a loading above 1.  From 58
    on every active life claims within the month and every claim ends in a death, and at 59
    every active life dies.
    """
    folder = CASES.inputs(tmp_path, edits=_certain())
    with reading(folder, "certain", CERTAIN_REFS) as model:
        p = point(model, 8)
        assert p.occ_factor() * 0.8 > 1.0
        assert [p.inc_rate(t) for t in (95, 96)][1] == 1.0 > p.inc_rate(95)
        assert p.inc_rate_mth(96) == p.inc_rate_first(96) == p.inc_rate_first_mth(96) == 1.0
        assert p.mort_rate_dis_mth_year(58, 1) == 1.0 > p.mort_rate_dis_mth_year(57, 1)
        assert p.mort_rate_dis_first_mth_year(58, 1) == 1.0
        assert p.recov_rate_first_mth_year(1) == 1.0 > p.recov_rate_mth_year(1)
        assert p.mort_rate_first_mth(108) == 1.0 == p.mort_rate_mth(108)
        assert p.pols_actv(97) == pytest.approx(p.pols_reactivation(96), rel=1e-12)
        assert p.pols_dis(98) == pytest.approx(p.pols_inception(97), rel=1e-12)
        assert p.pols_if(110) == pytest.approx(0.0, abs=1e-15)
        assert all(value is True for name, value in sweep(p).items()
                   if name.startswith("check_"))


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_bu_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months read each cache at
    its end, with the longest *Karenzzeit* and the longest run-off."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = CASES.compiled_inputs(build, tmp_path / "extremes", rows, edits)
    lines = compiled_mismatches(build, folder, refs={"runoff_months": 11},
                                also=_bu_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap bound, on new business and on points in force."""
    build = sec_build(SEC)
    table = CASES.committed().loc[[8, 13, 14, 16, 22]]
    folder = CASES.compiled_inputs(build, tmp_path / "caps", table, _certain())
    with reading(folder, "caps", CERTAIN_REFS) as model:
        rates = [max(p.inc_rate(t) for t in range(p.proj_len()))
                 for p in (projection(model, key) for key in point_keys(model))]
        assert rates == [1.0] * 5, rates
    lines = compiled_mismatches(build, folder, refs=CERTAIN_REFS, also=_bu_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: BU_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: BU_DE_SEC
