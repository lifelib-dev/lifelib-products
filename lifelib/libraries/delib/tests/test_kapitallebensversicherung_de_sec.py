"""KLV_DE_SEC: the kapitalbildende Lebensversicherung in force at a valuation date, and
compiled.

The tests every delib SEC model takes are :class:`de_sec_cases.SecTests`'s, run here on
:data:`CASES`: what this product issues and refuses, which months of which S points the
splice restates in force, and which cells count policies.  Below them are the tests only
this product needs: the declaration on the valuation clock, and when it reaches a policy;
what the contract keeps of the tariff it was written on, its reserve compared with one
formed here; the paid-up sum already bought; the one flow in which the twin of S's in-force
point parts from S; the caps and the floors; two things S does that a reader would not
expect; and C4, the compiled model against modelx, on the splice grid, at the contract's
extremes and where the caps bind (DELIB-SEC-PLAN.md §5, §6.2).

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
from de_sec_support import (_klv_c4_also, compiled_case, compiled_mismatches,
                            frame_mismatches, temp_inputs)

SEC, S = "KLV_DE_SEC", "KLV_DE_S"
FILE = "model_point_table_sec.csv"
RATES = "surplus_rate_table.csv"


def _sizes(proj, data):
    """``spec_sec.py``'s sizes, from the contract's bounds as its comment derives them."""
    t = 12 * proj["policy_term_max"] + data["future_horizon_mth"] + 2
    k = proj["policy_term_max"] + 2
    x = proj["issue_age_max"] + proj["policy_term_max"] + 1
    return {"t": t, ("t", "timing"): (t, 4), ("t", "kind"): (t, 4),
            "k": k, ("k", "timing"): (k, 5), "x": x, ("sex_code", "x"): (2, x)}


def _extremes():
    """The longest frames the contract allows: forty years of cover, from 25 on a monthly
    payer who saves the surplus up, and from 60 on one who buys a bonus with it and is made
    paid-up a year before the end, each issued at the valuation date and 120 months after
    it."""
    table, term = CASES.committed(), {"policy_term": 40, "prem_term": 40}
    young = table.loc[[4]].assign(issue_age=25, **term)
    old = table.loc[[8]].assign(issue_age=60, bfz_year=39, **term)
    rows = pd.concat([young, old, young.assign(duration_mth=-120),
                      old.assign(duration_mth=-120)])
    return rows.set_axis(pd.RangeIndex(1, 1 + len(rows), name="point_id")), None


def _cell(column, value, line=2):
    """An edit of an input file that writes ``value`` into ``column`` on ``line``, the
    header being line 1."""
    return lambda t: t.assign(**{column: t[column].astype(object).where(
        t.index != line - 2, value)})


# ---------------------------------------------------------------------------
# The splice's inputs


def _uneven(rates):
    """The declarations of the splice: no two years of a path alike, so that a rate read a
    year early or late shows, and in some years below the guarantee, so that the interest
    surplus is floored; and a path of 9 per cent, whose credit outgrows the premium."""
    high = rates[rates["scenario_id"] == "base"].assign(
        scenario_id="high", decl_rate=0.09, term_rate=0.01, ans_rate=0.03)
    rates = pd.concat([rates, high], ignore_index=True)
    factor = 0.2 + 0.05 * ((7 * rates["policy_year"]) % 23)
    return rates.assign(**{column: rates[column] * factor
                           for column in ("decl_rate", "term_rate", "ans_rate")})


def _level_costs(costs):
    """The tariff's row with expenses that do not inflate, whose two clocks part on a policy
    in force (D7), and beside it a tariff of 2005, of 40 per mille *Zillmersatz*."""
    costs = costs.assign(expense_infl=0.0)
    return pd.concat([costs, costs.assign(cost_id="std_2005", alpha_rate=0.04)],
                     ignore_index=True)


def _moved(rates, path, years):
    """The path ``path`` as a policy finds it on the valuation clock ``years`` policy years
    after S's first, or, below 0, that many before it.

    Year ``v`` of the valuation clock is S's policy year ``v + years``, held at the path's
    ends as S holds it.  A row restated from S's month ``d`` has ``d // 12`` whole years
    behind it, and the credit that closes the year under way falls in valuation year 1.  One
    issued ``j`` months later has its first credit in month ``j + 11``, of valuation year
    ``1 + ceil(j / 12)``, and ``-j // 12`` is less by that ceiling.
    """
    was = rates[rates["scenario_id"] == path].set_index("policy_year").sort_index()
    last = int(was.index.max())
    years_now = range(1, last + max(-years, 0) + 1)
    now = was.loc[[min(max(v + years, 1), last) for v in years_now]]
    return now.assign(scenario_id=f"{path}{years:+d}", policy_year=list(years_now))


def _own_paths(table):
    """The splice's table and paths on the valuation clock (DELIB-SEC-PLAN.md §4).

    S reads a declaration by the policy year and this model by the year counted from the
    valuation date, so a row restated in force, the twin of a point S has in force, and one
    issued later each read S's path moved by their ``source_mth``: :func:`_moved`.
    """
    years = table["source_mth"] // 12
    ids = [path if move == 0 else f"{path}{move:+d}"
           for path, move in zip(table["scenario_id"], years)]
    moves = sorted({(path, int(move)) for path, move in zip(table["scenario_id"], years)
                    if move != 0})
    def paths(rates):
        rates = _uneven(rates)
        return pd.concat([rates, *(_moved(rates, *move) for move in moves)],
                         ignore_index=True)
    return table.assign(scenario_id=ids), {RATES: paths}


# ---------------------------------------------------------------------------
# What the tests every SEC model takes need to know of this one

NUMBER, WHOLE_YEARS = "a number, 0 or more", "a whole number of years, 1 or more"
IN_FORCE = "on a policy in force"
PAYING = f"{IN_FORCE} whose premiums run"
STATE = ("prem_gross_pp_init", "prem_freq_load_init", "unisex_share_1st_init",
         "av_sur_pp_init", "bonus_si_init", "term_bonus_pp_init", "surplus_credit_pp_init",
         "bfz_si_pp_init")
BALANCES = STATE[3:6]
NO_BALANCES = dict.fromkeys(BALANCES, 0.0)

FULL = frozenset({
    (1, 1), (1, 299), (2, 11), (2, 13), (3, 36), (3, 191), (4, 1), (5, 35), (5, 200),
    (6, 5), (6, 150), (7, 100), (8, 12), (8, 239), (9, 1), (9, 299), (10, 180), (11, 108),
    (11, 299), (12, 34), (13, 60), (14, 35), (14, 143), (101, 12), (101, 299), (102, 41),
    (102, 200), (103, 1), (103, 13), (103, 479), (104, 180), (104, 299),
    (9, -13), (102, -40), (103, -12)})

CASES = Cases(
    sec=SEC,
    # What ships off, on: a share of the terminal bonus paid on surrender and of the
    # Bewertungsreserven at the Ablauf, and the parameters of the two lapse constructions
    # no cell reads.  The declarations and the expenses are the edited files'.
    refs={"term_surr_share": 0.4, "bwr_rate": 0.05, "beta_shock": 1.5, "lapse_gap_a": 3.0},
    edits={RATES: _uneven, "cost_table.csv": _level_costs},
    sec_inputs=_own_paths,
    # Branches S's own points leave: Beitragsverrechnung in monthly bills, on a credit that
    # outgrows them; a woman's Bonussystem made paid-up, on two unequal sums and a loaded
    # death leg; a tariff of 2005, whose 40 per mille over forty premiums leave the first
    # year's reserve below 0, where the surplus and the § 169 value are both floored; and an
    # election after the last premium, which buys the whole sum.
    variants={101: (9, {"policy_id": "DE-KLV-V101", "prem_freq": "monthly",
                        "scenario_id": "high"}),
              102: (8, {"policy_id": "DE-KLV-V102", "sex": "F", "death_ratio": 0.8,
                        "prem_freq": "quarterly", "bfz_year": 8, "rating_factor": 1.25}),
              103: (1, {"policy_id": "DE-KLV-V103", "issue_year": 2005,
                        "rechnungszins": 0.0275, "cost_id": "std_2005",
                        "policy_term": 40, "prem_term": 40}),
              104: (3, {"policy_id": "DE-KLV-V104", "bfz_year": 18})},
    splices=((1, 11), (1, 12), (1, 126), (2, 60), (3, 179), (3, 180), (4, 30), (5, 100),
             (6, 77), (7, 299), (8, 90), (9, 108), (9, 113), (9, 288), (10, 200), (11, 119),
             (11, 120), (11, 125), (12, 30), (12, 35), (13, 40), (14, 100), (101, 100),
             (101, 252), (102, 40), (102, 95), (102, 96), (102, 101), (103, 5), (103, 12),
             (104, 215), (104, 216),
             *sorted(case for case in FULL if case[1] > 0)),
    futures=((1, 3), (5, 7), (8, 1), (11, 12), (101, 25),
             *sorted((p, -d) for p, d in FULL if d < 0)),
    full=FULL,
    coded={"pols_if_at": ("BEF_DECR", "AFT_MORT", "AFT_LAPSE"),
           "claims": ("DEATH", "MATURITY", "LAPSE")},
    policy_years="k",
    annual=frozenset({"result_cf_annual", "result_surplus"}),
    # k_start is the year S's frame opens in, and here the one the policy is in.
    # av_sur_pp_init and bonus_si_init are the balances where the frame opens, S's at issue
    # and a restated row's at its own month.  scenario_id names the moved path.
    splice_exempt=frozenset({"k_start", "av_sur_pp_init", "bonus_si_init", "scenario_id"}),
    # S counts the renewal commission's policy years from the first of its frame, so its
    # in-force point pays none on the premium of month 168, the only one its first projected
    # year bills; here it is due (§6.2).  What the difference is, the first test below says.
    twin_departs={10: {"commissions": (168,), "net_cf": (168,), "liability_cf": (168,),
                       "result_cf_annual": None}},
    counted=frozenset({
        "policy_count", "pols_if_init", "pols_new_biz", "pols_if", "pols_if_at",
        "pols_death", "pols_lapse", "pols_maturity", "pols_exit_cum", "premiums", "claims",
        "claim_expenses", "expenses", "commissions", "net_cf", "liability_cf"}),
    held=(("unisex_share", 0.9, ("unisex_share_1st", ("mort_rate_at_age", (60,)),
                                 "prem_gross_pp", "prem_net_level_pp", "prem_zill_pp",
                                 ("res_zill_pp", (15,)), ("surr_value_pp", (11,)))),
          ("freq_loading_table.csv",
           lambda t: t.assign(prem_freq_load=t["prem_freq_load"] + 0.01),
           ("prem_freq_load", ("prem_charged_pp", (0,)), ("prem_charged_inst_pp", (0,)),
            ("premiums", (0,)))),
          ("cost_table.csv", lambda t: t.assign(beta_rate=0.05, gamma_rate=0.002),
           ("prem_gross_pp", "beitragssumme", "alpha_cost", "prem_zill_pp",
            ("premiums", (0,))))),
    columns={
        "policy_count": (NUMBER, (-0.5,)),
        "duration_mth": ("a whole number of months, -120 or more", (-121,)),
        "issue_year": ("a whole number", ()),
        "issue_age": ("a whole number of years, 0 or more", (-1,)),
        "policy_term": (WHOLE_YEARS, (0,)),
        "prem_term": (WHOLE_YEARS, (0,)),
        "sum_assured": ("a number above 0", (0.0, -1.0)),
        "death_ratio": (NUMBER, (-0.1,)),
        "rechnungszins": ("a number from 0 to 1", (-0.01, 1.01, 1.75)),
        "zillmer_on": ("0 or 1", (-1, 0.5, 2)),
        "rating_factor": ("a number above 0", (0.0, -1.0)),
        "bfz_year": ("a whole number of years, 0 or more", (-1,)),
        "prem_gross_pp_init": (f"a number above 0 {PAYING}", (0.0, -1.0)),
        "prem_freq_load_init": (f"a number from 1 to below 2 {PAYING}",
                                (0.0, 0.05, 0.99, 2.0, 105.0)),
        "unisex_share_1st_init": (f"a number from 0 to 1 {IN_FORCE}", (-0.1, 1.01, 50.0)),
        "av_sur_pp_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "bonus_si_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "term_bonus_pp_init": (f"{NUMBER}, {IN_FORCE}", (-1.0,)),
        "surplus_credit_pp_init": (f"{NUMBER}, where beitragsverrechnung takes it off a "
                                   "bill to come", (-1.0,)),
        "bfz_si_pp_init": (f"a number above 0 {IN_FORCE} past its bfz_year", (0.0, -1.0)),
    },
    read_on={**dict.fromkeys(STATE[:6], (10, 15)), "surplus_credit_pp_init": (21, 22),
             "bfz_si_pp_init": (23, 24)},
    # A quarter less than no surcharge is none a policy pays.
    moves={"prem_freq_load_init": (18, 1.1)},
    malformed=(
        ("a point_id that is no whole number", lambda t: t.rename(index={3: 3.5}),
         f"{FILE}: point_id must be a whole number; it is not at point_id [3.5]"),
        ("a paying term past the cover", put(1, prem_term=26),
         f"{FILE}: prem_term must be policy_term or less; it is not at point_id [1]"),
        ("an election past the cover", put(1, bfz_year=26),
         f"{FILE}: bfz_year must be policy_term or less; it is not at point_id [1]"),
        ("a premium given per instalment", put(18, prem_gross_pp_init=167.0),
         f"{FILE}: prem_gross_pp_init must be a year's premium, and times prem_term at "
         "least the smaller guaranteed sum, discounted over policy_term at rechnungszins; "
         "it is not at point_id [18]"),
        ("a surcharge on an annual payer", put(15, prem_freq_load_init=1.05),
         f"{FILE}: prem_freq_load_init must be 1 where prem_freq is one premium a year or "
         "unterjaehrig_form is echt; it is not at point_id [15]"),
        ("a surcharge on an echt payer", put(18, unterjaehrig_form="echt"),
         f"{FILE}: prem_freq_load_init must be 1 where prem_freq is one premium a year or "
         "unterjaehrig_form is echt; it is not at point_id [18]"),
        *((f"{case} on women's rates alone", put(label, unisex_share_1st_init=0.0),
           f"{FILE}: unisex_share_1st_init must be above 0 {IN_FORCE}, but a woman's of an "
           f"issue_year before 2013; it is not at point_id [{label}]")
          for case, label in (("a man's tariff", 10), ("a unisex tariff", 19))),
        *((f"{column} before the first anniversary",
           put(15, **{"duration_mth": 11, **NO_BALANCES, column: 1.0}),
           f"{FILE}: {column} must be 0 before the first anniversary, duration_mth 12; it "
           "is not at point_id [15]")
          for column in BALANCES),
        *((f"a paid-up sum {case}", put(label, bfz_si_pp_init=900.0),
           f"{FILE}: bfz_si_pp_init must be 0 on a policy whose bfz_year is 0 or lies "
           f"ahead; it is not at point_id [{label}]")
          for case, label in (("without an election", 15), ("before its election", 25))),
        ("a paid-up sum above the one it replaces", put(24, bfz_si_pp_init=50_501.0),
         f"{FILE}: bfz_si_pp_init must be sum_assured or less; it is not at point_id [24]"),
        *((f"{column} on new business", put(3, **{column: 0.5}),
           f"{FILE}: {column} must be 0 on a policy not in force, duration_mth 0 or less; "
           "it is not at point_id [3]")
          for column in STATE),
        ("a sex that is neither", put(5, sex="D"),
         f"{FILE}: sex must be M or F; it is not at point_id [5]"),
        ("a surplus use that is none of the three", put(5, surplus_use="fonds"),
         f"{FILE}: surplus_use must be ansammlung, bonus or beitragsverrechnung; it is not "
         "at point_id [5]"),
        ("a legal form that is neither", put(5, unterjaehrig_form=None),
         f"{FILE}: unterjaehrig_form must be echt or unecht; it is not at point_id [5]"),
        ("a Zahlweise with no row", put(5, prem_freq="weekly"),
         "freq_loading_table.csv has no row for the prem_freq of point_id [5]"),
        ("a Zahlweise with no row, in force", put(15, prem_freq="weekly"),
         "freq_loading_table.csv has no row for the prem_freq of point_id [15]"),
        ("a tariff with no row", put(5, cost_id="std_2005"),
         "cost_table.csv has no row for the cost_id of point_id [5]"),
        ("a declaration with no rows", put(5, scenario_id="high"),
         "surplus_rate_table.csv has no scenario for the scenario_id of point_id [5]"),
    ),
    tables=(
        ("mortality without a rate column", "mort_table.csv",
         lambda t: t.drop(columns="mort_rate_1st"),
         "mort_table.csv has no mort_rate_1st column"),
        ("no mortality at all", "mort_table.csv", lambda t: t.iloc[:0],
         "mort_table.csv has no rows"),
        ("a mortality sex that is neither", "mort_table.csv", _cell("sex", "X", 6),
         "mort_table.csv: sex must be M or F; it is not on line [6]"),
        ("a mortality age past 150", "mort_table.csv", _cell("age", 151, 7),
         "mort_table.csv: age must be a whole number from 0 to 150; it is not on line [7]"),
        ("a mortality rate past 1", "mort_table.csv",
         _cell("mort_rate_1st", math.nextafter(1.0, 2.0), 8),
         "mort_table.csv: mort_rate_1st must be a number from 0 to 1; it is not on line "
         "[8]"),
        ("a gap in the ages", "mort_table.csv", lambda t: t.drop(index=9),
         "mort_table.csv: the ages of sex M must run from 0 to 120 without a gap or a "
         "repeat"),
        ("mortality that stops at 60", "mort_table.csv", lambda t: t[t["age"] <= 60],
         "point_id 1: mort_table.csv has no rate at age 61"),
        ("mortality that starts at 38", "mort_table.csv", lambda t: t[t["age"] > 37],
         "point_id 1: mort_table.csv has no rate at age 37"),
        ("certain death on the first order", "mort_table.csv",
         lambda t: t.assign(mort_rate_1st=t["mort_rate_1st"].where(t["age"] != 50, 1.0)),
         "point_id 1: the first-order death rate at age 50, 1.0, is not below 1"),
        ("lapses without the Stornoabzug", "lapse_table.csv",
         lambda t: t.drop(columns="storno_rate"),
         "lapse_table.csv has no storno_rate column"),
        ("no lapses at all", "lapse_table.csv", lambda t: t.iloc[:0],
         "lapse_table.csv has no rows"),
        ("a lapse rate below 0", "lapse_table.csv", _cell("lapse_rate", -0.01, 4),
         "lapse_table.csv: lapse_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a Stornoabzug in per cent", "lapse_table.csv", _cell("storno_rate", 7.5, 7),
         "lapse_table.csv: storno_rate must be a number from 0 to 1; it is not on line "
         "[7]"),
        ("a year of lapses missing", "lapse_table.csv", lambda t: t.drop(index=0),
         "lapse_table.csv: the policy years must run from 1 without a gap or a repeat"),
        ("declarations without a rate column", RATES, lambda t: t.drop(columns="ans_rate"),
         f"{RATES} has no ans_rate column"),
        ("a blank scenario", RATES, _cell("scenario_id", None, 3),
         f"{RATES}: scenario_id must not be blank; it is on line [3]"),
        ("a declaration in per cent", RATES, _cell("decl_rate", 2.7, 4),
         f"{RATES}: decl_rate must be a number from 0 to 1; it is not on line [4]"),
        ("a year of a path missing", RATES, lambda t: t.drop(index=3),
         f"{RATES}: the years of scenario base must run from 1 without a gap or a repeat"),
        ("costs without a loading", "cost_table.csv",
         lambda t: t.drop(columns="gamma_rate"), "cost_table.csv has no gamma_rate column"),
        ("a blank cost_id", "cost_table.csv", _cell("cost_id", None),
         "cost_table.csv: cost_id must not be blank; it is on line [2]"),
        ("a tariff twice", "cost_table.csv", lambda t: pd.concat([t, t]),
         "cost_table.csv: cost_id must appear once; it does not at cost_id ['std_2026']"),
        ("a Zillmersatz in per mille", "cost_table.csv", _cell("alpha_rate", 25.0),
         "cost_table.csv: alpha_rate must be a number from 0 to 1; it is not at cost_id "
         "['std_2026']"),
        ("an expense below 0", "cost_table.csv", _cell("maint_expense", -45.0),
         "cost_table.csv: maint_expense must be a number, 0 or more; it is not at cost_id "
         "['std_2026']"),
        ("an inflation in per cent", "cost_table.csv", _cell("expense_infl", 1.8),
         "cost_table.csv: expense_infl must be a number from -1 to 1; it is not at cost_id "
         "['std_2026']"),
        ("loadings past the annuity", "cost_table.csv", _cell("alpha_rate", 1.0),
         "point_id 1: degenerate premium equivalence: loadings exceed the annuity"),
        ("instalments without their column", "freq_loading_table.csv",
         lambda t: t.drop(columns="instalments"),
         "freq_loading_table.csv has no instalments column"),
        ("a Zahlweise twice", "freq_loading_table.csv", lambda t: pd.concat([t, t.head(1)]),
         "freq_loading_table.csv: prem_freq must appear once; it does not at prem_freq "
         "['annual']"),
        ("five instalments a year", "freq_loading_table.csv", _cell("instalments", 5),
         "freq_loading_table.csv: instalments must divide the 12 months of a year; it does "
         "not at prem_freq ['annual']"),
        ("a surcharge of nothing", "freq_loading_table.csv", _cell("prem_freq_load", 0.0),
         "freq_loading_table.csv: prem_freq_load must be a number above 0; it is not at "
         "prem_freq ['annual']"),
    ),
    not_issued=(
        ("a cover past forty years", 1, {"policy_term": 41},
         "policy_term 41 is above policy_term_max, 40"),
        ("a life under 25", 1, {"issue_age": 24},
         "issue_age 24 is below issue_age_min, 25"),
        ("a life past 60", 1, {"issue_age": 61},
         "issue_age 61 is above issue_age_max, 60"),
        ("in force past its cover", 10, {"duration_mth": 360},
         "duration_mth 360 is at or past the end of cover, policy month 360"),
    ),
    # New business, and one issued later; the paying term over; monthly bills inside the
    # § 161 window; the Bonussystem; Beitragsverrechnung; a contract paid up; and one whose
    # election lies ahead and fails.
    sampled=(1, 17, 18, 20, 21, 24, 25, 26),
    unread=(
        ("a premium once the paying term is over", 17, {},
         {"prem_gross_pp_init": None, "prem_freq_load_init": None, "prem_freq": None,
          "unterjaehrig_form": None}),
        ("a single premium two years ago", 16, {"duration_mth": 24},
         {"prem_gross_pp_init": 0.0, "prem_freq_load_init": 0.0}),
        ("a premium on a contract paid up", 24, {},
         {"prem_gross_pp_init": None, "prem_freq_load_init": 1.05, "prem_freq": None}),
        ("the last credit where it went into an account", 15, {},
         {"surplus_credit_pp_init": 301.25}),
        ("no last credit where it went into an account", 20, {},
         {"surplus_credit_pp_init": None}),
        ("the last credit once the year's bill is paid", 21, {"duration_mth": 113},
         {"surplus_credit_pp_init": None}),
        ("the paid-up sum of a contract no one holds", 25,
         {"duration_mth": 40, "policy_count": 0.0}, {"bfz_si_pp_init": None}),
        ("a smoker status", 15, {}, {"smoker": None}),
    ),
    sizes=_sizes,
    extremes=_extremes,
    stale=("mort_be_factor", 0.5, "mort_rate", [13]),
)


class TestSec(SecTests):
    """The tests every delib SEC model takes, on :data:`CASES`."""


# ---------------------------------------------------------------------------
# The declaration, on the valuation clock


def test_a_policy_is_credited_the_declaration_of_the_year_its_credit_falls_in(tmp_path):
    """Two policies credited in one month are credited one declaration, whatever their ages.

    Each path is given a rate of its own for every year of the valuation clock.  Policy year
    k closes in month ``anniv_mth(k)``, and the three rates are those of the year that month
    lies in, 1 for months 0 to 11.  Point 15, 126 months in, closes its eleventh policy year
    in month 5 and its twelfth in month 17; point 21, on its ninth anniversary, closes its
    tenth in month 11; and point 26, issued three months on, its first in month 14, so the
    declaration of the first twelve months credits it nothing.  Past the last year of a path
    its last rate is held.
    """
    def paths(rates):
        rates = rates[rates["policy_year"] <= 20]
        year = rates["policy_year"]
        return rates.assign(decl_rate=0.02 + 0.001 * year, term_rate=0.0001 * year,
                            ans_rate=0.01 + 0.001 * year)
    folder = CASES.inputs(tmp_path, edits={RATES: paths})
    with reading(folder, "paths") as model:
        credited = {15: (10, 5, 1), 21: (9, 11, 1), 26: (0, 14, 2)}
        for label, (k, month, year) in credited.items():
            p = point(model, label)
            assert (p.anniv_mth(k), p.decl_year(k)) == (month, year), label
            assert p.is_anniv(month) and p.duration(month) == k
            assert p.decl_rate(k) == pytest.approx(0.02 + 0.001 * year, rel=1e-14)
            assert p.decl_rate(k + 1) == pytest.approx(0.021 + 0.001 * year, rel=1e-14)
        for key in point_keys(model):
            p = projection(model, key)
            for k in range(p.k_start(), p.policy_term()):
                year = min(p.anniv_mth(k) // 12 + 1, 20)
                got = (p.decl_rate(k), p.term_rate(k), p.ans_rate(k))
                assert got == pytest.approx((0.02 + 0.001 * year, 0.0001 * year,
                                             0.01 + 0.001 * year), rel=1e-14), (key, k)
            if p.k_start() > 0:
                assert p.decl_rate(p.k_start() - 1) == 0.0


def test_the_splice_reads_s_s_path_moved_to_the_valuation_clock():
    """:func:`_moved`, on its own: the first year of the valuation clock is the S policy
    year whose credit falls in it, and past S's last year S's last rate is held.

    At S's month 126 the policy year under way is the eleventh, and its credit is the first;
    at month 108, the ninth anniversary, the tenth's.  A policy issued three or twelve
    months on is credited first in valuation year 2, and one issued thirteen in year 3.
    """
    rates = pd.DataFrame({"scenario_id": "p", "policy_year": range(1, 41),
                          "decl_rate": [0.001 * year for year in range(1, 41)]})
    for d, first in ((126, 11), (108, 10), (11, 1), (12, 2), (479, 40)):
        moved = _moved(rates, "p", d // 12).set_index("policy_year")["decl_rate"]
        assert moved[1] == 0.001 * first, d
        assert moved[2] == 0.001 * min(first + 1, 40) and moved[40] == 0.001 * 40, d
    for late, year in ((3, 2), (12, 2), (13, 3)):
        moved = _moved(rates, "p", -late // 12).set_index("policy_year")["decl_rate"]
        assert moved[year] == 0.001 and moved[year + 1] == 0.002, late
        assert moved.index[-1] == 39 + year and moved.iloc[-1] == 0.001 * 40, late


def test_today_s_declaration_reaches_a_policy_at_its_next_anniversary(tmp_path):
    """What the policy year under way fixed when it began holds until it ends.

    A declaration of nothing and one of twice today's are read beside today's.  Point 15,
    six months short of its anniversary, is paid the balances it brought, whatever is
    declared, on every claim before the anniversary month, and today's credit from it on.
    And a bill is net of the credit already made: point 21, on its anniversary, pays its
    2,004.04 € less the 267.70 € credited that day, and point 21 as a quarterly payer five
    months later still pays two instalments net of it, in months 1 and 4; today's
    declaration is in the bills of the next policy year.
    """
    table = put(22, duration_mth=113, prem_freq="quarterly", prem_freq_load_init=1.03)(
        CASES.committed().loc[[15, 21, 21]].set_axis(
            pd.Index([15, 21, 22], name="point_id")))
    paid, annual, quarterly = {}, {}, {}
    for scale in (0.0, 1.0, 2.0):
        folder = CASES.inputs(tmp_path / str(scale), table, {RATES: lambda t: t.assign(
            **{rate: scale * t[rate] for rate in ("decl_rate", "term_rate", "ans_rate")})})
        with reading(folder, "declared") as model:
            p = point(model, 15)
            paid[scale] = [(p.benefit_full_pp(t), p.surr_value_pp(t)) for t in range(12)]
            annual[scale], quarterly[scale] = (
                [point(model, label).prem_inst_pp(t) for t in range(20)]
                for label in (21, 22))
    row = table.loc[15]
    assert paid[1.0][0][0] == pytest.approx(
        50_000.0 + row["av_sur_pp_init"] + row["term_bonus_pp_init"], rel=1e-14)
    for scale in (0.0, 2.0):
        assert paid[scale][:5] == paid[1.0][:5]
        assert all(a != b for a, b in zip(paid[scale][5:], paid[1.0][5:]))
    charge, credit = table.loc[21, ["prem_gross_pp_init", "surplus_credit_pp_init"]]
    assert (charge, credit) == pytest.approx((2004.04, 267.70), abs=0.005)
    for scale in paid:
        assert annual[scale][0] == pytest.approx(charge - credit, rel=1e-14)
        assert [t for t in range(20) if quarterly[scale][t]] == [1, 4, 7, 10, 13, 16, 19]
        for t in (1, 4):
            assert quarterly[scale][t] == pytest.approx((1.03 * charge - credit) / 4,
                                                        rel=1e-14)
    assert annual[0.0][12] == pytest.approx(charge, rel=1e-14)
    assert annual[2.0][12] < annual[1.0][12] < annual[0.0][12]
    assert quarterly[2.0][7] < quarterly[1.0][7] < quarterly[0.0][7]


# ---------------------------------------------------------------------------
# What the contract keeps of the tariff it was written on


@pytest.mark.parametrize("label, share, sex", [(10, 1.0, "M"), (15, 0.5, "M"),
                                               (19, 0.0, "F")],
                         ids=("a man's tariff", "a unisex tariff", "a woman's tariff"))
def test_a_reserve_in_force_is_struck_on_the_contract_s_own_basis(tmp_path, label, share,
                                                                  sex):
    """The § 169 value of a policy in force, against one formed here.

    By the recursion a *Deckungskapital* follows from its last year back, ``V(k) + P =
    v (q D + (1 - q) V(k + 1))``, on the first-order table and nothing of the model's: on
    the men's rates alone or the women's, as tariffs priced before 21 December 2012, and on
    the blend; at the policy's own *Rechnungszins*; and with the acquisition cost of the
    premium the policy was written at, spread over five years, or over all its premiums
    where that leaves more.
    """
    table = put(label, unisex_share_1st_init=share, issue_year=2012,
                rechnungszins=0.0175)(CASES.committed())
    row = table.loc[label]
    assert row["sex"] == sex
    n, m, x0 = int(row["policy_term"]), int(row["prem_term"]), int(row["issue_age"])
    rates = pd.read_csv(CASES.folder / "mort_table.csv").set_index(["sex", "age"])
    q = [share * rates.at[("M", x0 + k), "mort_rate_1st"]
         + (1.0 - share) * rates.at[("F", x0 + k), "mort_rate_1st"] for k in range(n)]
    v, total = 1.0 / 1.0175, row["sum_assured"]

    def back(end, claim, premium):
        values = [end]
        for k in range(n - 1, -1, -1):
            values.append(v * (q[k] * claim + (1.0 - q[k]) * values[-1])
                          + premium * (k < m))
        return values[::-1]
    benefit, annuity = back(total, total, 0.0), back(0.0, 0.0, 1.0)
    net = [b - benefit[0] / annuity[0] * a for b, a in zip(benefit, annuity)]
    cost = 0.025 * row["prem_gross_pp_init"] * m
    want = [max(net[k] - cost * max(1.0 - k / 5.0, 0.0),
                net[k] - cost * annuity[k] / annuity[0], 0.0) for k in range(n + 1)]
    with reading(CASES.inputs(tmp_path, table), "basis") as model:
        p = point(model, label)
        for k in range(p.k_start(), n):
            assert p.res_guar_pp(k) == pytest.approx(want[k + 1], rel=1e-10), k
            assert p.res_net_pp(k) == pytest.approx(net[k], rel=1e-10), k


def test_the_equivalence_is_asserted_where_this_model_strikes_the_premium(tmp_path):
    """The premium of a policy in force is given, and rounded to the cent: the check says
    nothing of it, and the residual says how far it lies from the contract's own basis.

    A cent on the year's premium of point 15 is a cent times ``(1 - β) ä - α m`` in present
    value at issue.  The amounts of an extract are cents throughout, and every check of
    every point still closes; on point 17 too, once its last premium is paid made paid-up
    at a sum a cent above the 50,000 € it replaces, as a rounding may leave it.
    """
    table = CASES.committed()
    amounts = [column for column in STATE if column.endswith(("pp_init", "si_init"))]
    cents = table.assign(**{column: table[column].round(2) for column in amounts})
    folder = CASES.inputs(tmp_path, put(17, bfz_year=15, bfz_si_pp_init=50_000.01)(cents))
    with reading(folder, "cents") as model:
        p = point(model, 15)
        rounding = cents.at[15, "prem_gross_pp_init"] - table.at[15, "prem_gross_pp_init"]
        assert 0.0 < abs(rounding) < 0.005
        assert p.check_equivalence_resid(0) == pytest.approx(
            rounding * ((1.0 - 0.03) * p.ann_due_prem_1st() - 0.025 * 25), rel=1e-6)
        for key in point_keys(model):
            p = projection(model, key)
            for name in p.cells:
                if name.startswith("check_") and not name.endswith("_resid"):
                    assert p.cells[name]() is True, (name, p.point_id())
    with reading(model_path(SEC), "own") as model:
        assert abs(point(model, 1).check_equivalence_resid(0)) < 1e-9


def test_today_s_minimum_sum_tests_no_contract_already_paid_up():
    """The *Mindestversicherungsleistung* is asked when the election falls, and once.

    Raised to 30,000 €, it lets points 23 and 24 run on the 21,403.08 € they bought, and
    turns the election point 11 has ahead of it, which would buy the same sum, into a
    surrender at the end of the tenth policy year.  An election that buys the minimum
    exactly succeeds, and one a hair short of it does not.  Lowered to nothing, it lets the
    897.49 € of point 25's election stand, which fails as shipped.
    """
    with reading(model_path(SEC), "shipped") as was:
        bought = point(was, 11).bfz_si_pp()
        assert bought == pytest.approx(21_403.0767, abs=1e-4)
        assert bought == CASES.committed().at[24, "bfz_si_pp_init"]
        assert point(was, 25).bfz_fails() and point(was, 25).pols_if(6) == 0.0
        with reading(model_path(SEC), "raised", {"bfz_min_si": 30_000.0}) as model:
            for label in (23, 24):
                p = point(model, label)
                assert p.is_paid_up(p.k_start()) and p.premiums(0) == 0.0
                assert p.result_cf().equals(point(was, label).result_cf())
            p = point(model, 11)
            assert p.bfz_fails() and p.pols_if(119) > 0.0 and p.pols_if(120) == 0.0
            assert p.pols_lapse(119) == pytest.approx(
                p.pols_if(119) - p.pols_death(119), rel=1e-14)
    for least, paid_up in ((bought, True), (math.nextafter(bought, math.inf), False)):
        with reading(model_path(SEC), "bound", {"bfz_min_si": least}) as model:
            p = point(model, 11)
            assert p.is_paid_up(10) is paid_up and p.bfz_fails() is not paid_up
    with reading(model_path(SEC), "none", {"bfz_min_si": 0.0}) as model:
        p = point(model, 25)
        assert p.bfz_si_pp() == pytest.approx(897.49, abs=0.005)
        assert p.is_paid_up(3) and p.pols_if(6) > 0.0 == p.premiums(6)
        assert p.benefit_full_pp(6) == pytest.approx(
            p.bfz_si_pp() + p.av_sur_pp(3) + p.term_bonus_pp(3), rel=1e-14)


def test_the_suicide_window_runs_on_the_policy_clock(sec_model):
    """§ 161 VVG's three years are counted from issue: point 18, 30 months in, serves six
    more, and point 26 is inside it for 36 months from its issue in month 3."""
    for label, inside in ((18, range(6)), (26, range(3, 39)), (15, ())):
        p = point(sec_model, label)
        for t in range(p.t_entry(), min(p.proj_len(), 45)):
            full, value = p.benefit_full_pp(t), p.surr_value_pp(t)
            want = 0.98 * full + 0.02 * value if t in inside else full
            assert p.benefit_death_pp(t) == pytest.approx(want, rel=1e-14), (label, t)


# ---------------------------------------------------------------------------
# Where the twin of S's in-force point parts from S


def test_a_policy_in_force_owes_the_renewal_commission_of_the_year_under_way(spliced,
                                                                             tmp_path):
    """What :attr:`CASES.twin_departs` leaves out, stated whole.

    The *Bestandsprovision* is owed on every instalment from the second policy year on.
    ``KLV_DE_S`` counts that year from the first of its frame, so its point 10, which opens
    in its fifteenth, pays none on that year's premium.  Here the policy clock says it is
    due, 1.5 per cent of 1,531.21 €, 22.97 €, and the net cash flow of month 0 is less by
    it, and the total of the year's row.  The same point paying monthly would pay none in S
    for twelve months, and pays it here in each.
    """
    s, (p, d) = spliced.s_point(10), spliced.row("twin", 10, None)
    due = 0.015 * p.prem_charged_inst_pp(0) * p.pols_if(0)
    assert d == 168 and due == pytest.approx(22.9682, abs=1e-4)
    assert s.commissions(168) == 0.0 and p.commissions(0) == pytest.approx(due, rel=1e-14)
    assert p.net_cf(0) == pytest.approx(s.net_cf(168) - due, rel=1e-13)
    assert p.liability_cf(0) == pytest.approx(s.liability_cf(168) + due, rel=1e-13)
    apart = s.result_cf_annual() - p.result_cf_annual()
    assert apart.index[0] == 15 and apart.iloc[1:].abs().max().max() < 1e-9
    first = apart.iloc[0].abs()
    assert first.drop(["commissions", "net_cf", "liability_cf"]).max() < 1e-9
    assert first[["commissions", "net_cf", "liability_cf"]].tolist() == pytest.approx(
        [due] * 3, rel=1e-9)
    table = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S),
                         model_points=put(10, prem_freq="monthly")(table))
    monthly = put(10, prem_freq="monthly", prem_freq_load_init=1.05)(CASES.committed())
    with (reading(folder, "monthly") as theirs,
          reading(CASES.inputs(tmp_path / "sec", monthly), "monthly") as mine):
        s, p = projection(theirs, 10), point(mine, 10)
        for t in range(24):
            due = 0.015 * p.prem_charged_inst_pp(t) * p.pols_if(t)
            assert due > 0.0 and p.commissions(t) == pytest.approx(due, rel=1e-14), t
            assert s.commissions(168 + t) == pytest.approx(0.0 if t < 12 else due,
                                                           rel=1e-12), t


# ---------------------------------------------------------------------------
# The caps, the floors and the tables' ends


def test_each_cap_and_floor_binds_past_its_bound_and_not_at_it(tmp_path):
    """Mortality is capped at 1; the interest surplus and the premium are floored at 0.

    ``mort_be_factor`` is set to the reciprocal of point 19's rate, where the product rounds
    to 1 or below it, and to twice that, where every policy dies in the month and the checks
    still close.  The declaration is set to the guarantee, a hair above it and below it: at
    the guarantee nothing is credited, and the reserve goes on at the full *Rechnungszins*.
    And a credit of the bill itself leaves no bill, and one above it pays nothing back.
    """
    with reading(model_path(SEC), "rate") as model:
        q = point(model, 19).mort_rate_base(0)
    for factor, dead in ((1.0 / q, False), (2.0 / q, True)):
        with reading(model_path(SEC), "cap", {"mort_be_factor": factor}) as model:
            p = point(model, 19)
            assert p.mort_rate(0) == pytest.approx(1.0) and p.mort_rate(0) <= 1.0
            if dead:
                assert p.mort_rate_mth(0) == 1.0 and p.pols_maturity(0) == 0.0
            assert p.check_pols_roll_fwd() and p.check_decrement_closure()
    for n, (rate, credited) in enumerate(((0.01, False), (0.005, False),
                                          (math.nextafter(0.01, 1.0), True))):
        folder = CASES.inputs(tmp_path / str(n), edits={
            RATES: lambda t: t.assign(decl_rate=rate)})
        with reading(folder, "floor") as model:
            p = point(model, 1)
            assert [p.surplus_credit_pp(k) > 0.0 for k in range(25)] == [credited] * 25
            assert p.check_res_roll_fwd() and p.check_surplus_roll_fwd()
    charge = CASES.committed().at[21, "prem_gross_pp_init"]
    for n, (credit, bill) in enumerate(((charge - 1.0, 1.0), (charge, 0.0),
                                        (charge + 1000.0, 0.0))):
        folder = CASES.inputs(tmp_path / f"credit{n}", put(
            21, surplus_credit_pp_init=credit)(CASES.committed()))
        with reading(folder, "offset") as model:
            p = point(model, 21)
            assert p.prem_paid_pp(9) == pytest.approx(bill, abs=1e-9), credit
            assert p.premiums(0) >= 0.0 and p.check_surplus_roll_fwd()


def test_a_reserve_below_zero_earns_nothing_and_is_worth_nothing(spliced):
    """At 40 per mille over forty premiums the *Zillmerung* outweighs the first year's
    savings: the reserve that year closes at is below 0.  A rate on it would be a charge,
    so the surplus is struck on 0; and the § 169 value, which both of the statute's
    constructions leave below 0 here, is 0 too, in the anniversary month and before it."""
    p, _ = spliced.row("twin", 103, 0)
    assert p.res_pp_at(0, p.AFT_INT) < 0.0 == p.surplus_base_pp(0)
    assert p.surplus_credit_pp(0) == p.term_bonus_pp(1) == 0.0 < p.term_rate(0)
    assert max(p.res_zill_pp(1), p.res_min_pp(1)) < 0.0 == p.res_guar_pp(0)
    assert [p.res_guar_close_pp(t) for t in range(13)] == [0.0] * 13
    assert p.res_guar_close_pp(23) > 0.0 < p.surplus_base_pp(1)
    p, _ = spliced.row("derived", 103, 5)
    assert [p.surr_value_pp(t) for t in range(7)] == [0.0] * 7


def test_a_table_is_held_at_its_ends_where_s_holds_it(tmp_path, s_model):
    """The surrender table is read at its last policy year past its end, a declared path at
    its last year, and the DeckRV ceilings at the file's first and last issue years."""
    table = put(2, issue_year=1950)(put(3, issue_year=2080)(CASES.committed()))
    folder = CASES.inputs(tmp_path, table, {
        "lapse_table.csv": lambda t: t.head(12), RATES: lambda t: t[t["policy_year"] <= 3]})
    with reading(folder, "short") as model:
        p = point(model, 1)
        assert [p.lapse_rate(12 * k) for k in (10, 11, 12, 23)] == [0.02] + [0.06] * 3
        assert p.storno_rate(24) == p.storno_rate(11) == 0.05
        assert p.decl_rate(24) == p.decl_rate(2) == 0.027
        assert (point(model, 2).hrz_max(), point(model, 2).zillmer_max()) == (0.035, 0.04)
        ends = pd.read_csv(CASES.folder / "deckrv_table.csv").iloc[-1]
        assert point(model, 3).hrz_max() == ends["hoechstrechnungszins"]
        assert point(model, 3).zillmer_max() == ends["hoechstzillmersatz"]


@pytest.mark.parametrize("edit, message", [
    (lambda t: t.drop(columns="hoechstzillmersatz"), "has no hoechstzillmersatz column"),
    (lambda t: t.iloc[:0], "has no rows"),
    (_cell("hoechstrechnungszins", 3.5),
     ": hoechstrechnungszins must be a number from 0 to 1; it is not on line [2]"),
    (lambda t: t.drop(index=20),
     ": the issue years must be whole numbers that run without a gap or a repeat"),
], ids=("a column missing", "no rows", "a ceiling in per cent", "a year missing"))
def test_the_ceilings_are_refused_by_the_checks_that_read_them(tmp_path, edit, message):
    """No cash flow reads a DeckRV ceiling, so a ``deckrv_table.csv`` the model cannot read
    stops the two checks on it and no projection."""
    folder = CASES.inputs(tmp_path, edits={"deckrv_table.csv": edit})
    want = f"ValueError: deckrv_table.csv{message if message[0] == ':' else ' ' + message}"
    with reading(folder, "ceilings") as model:
        p = point(model, 1)
        assert raised(p.result_cf) is None
        assert raised(p.check_rechnungszins_cap) == raised(p.check_zillmer_cap) == want


def test_a_guarantee_or_a_zillmersatz_above_its_ceiling_is_reported(tmp_path):
    """A contract of 2026 that guarantees 4 per cent, and one zillmered at 40 per mille, run
    and fail their check, as in ``KLV_DE_S``; the same two contracts of 1995 pass."""
    table = put(2, rechnungszins=0.04)(put(3, cost_id="std_2005")(CASES.committed()))
    for year, within in ((2026, False), (1995, True)):
        folder = CASES.inputs(tmp_path / str(year), table.assign(issue_year=year),
                              {"cost_table.csv": _level_costs})
        with reading(folder, "caps") as model:
            assert point(model, 2).check_rechnungszins_cap() is within
            assert point(model, 3).check_zillmer_cap() is within
            assert point(model, 1).check_zillmer_cap()


# ---------------------------------------------------------------------------
# What S publishes beside the cash flows, and two things it does


def test_the_account_of_the_whole_point_is_weighted_at_the_anniversary(s_model, sec_model,
                                                                       spliced):
    """``av_sur`` and ``av_sur_at``, which no report reads: on new business S's, and on a
    policy in force S's from its next anniversary on, the year under way weighted by the
    policies in force at the valuation date and a year behind it by none."""
    s, p = projection(s_model, 1), point(sec_model, 1)
    for k in range(25):
        assert close(s.av_sur(k), p.av_sur(k), 1e-12), k
        for text in ("BEF_INT", "AFT_INT", "AFT_CREDIT"):
            assert close(s.av_sur_at(k, text), p.av_sur_at(k, p.refs[text]), 1e-12), k
    s, (p, d) = spliced.s_point(1), spliced.row("derived", 1, 126)
    assert d == 126 and p.av_sur(9) == p.pols_if_y(9) == 0.0
    assert p.av_sur(10) == p.av_sur_pp_init() * p.policy_count() > 0.0
    for k in range(11, 25):
        assert close(s.av_sur(k), p.av_sur(k), 1e-12), k


@pytest.mark.parametrize("name", ("beta_shock", "lapse_gap_a", "ref_rate"))
def test_the_parameters_of_the_dynamic_lapses_move_nothing_in_either_model(name):
    """``KLV_DE_S`` ships the parameters of a premium-shock and of a rate-gap lapse, and no
    cell of either model reads them: point 9, whose bills move with the declaration, lapses
    at the table's rates whatever they are."""
    for model_name in (S, SEC):
        with (reading(model_path(model_name), "was") as was,
              reading(model_path(model_name), "now", {name: 0.9}) as now):
            frames = [(projection(model, 9) if model_name == S
                       else point(model, 9)).result_cf() for model in (was, now)]
            assert frames[0].equals(frames[1]), model_name


def test_an_election_that_fails_at_the_ablauf_counts_the_cohort_out_twice(tmp_path):
    """``KLV_DE_S`` surrenders a failed election's cohort at the end of the election year,
    and pays the *Ablauf* to the survivors of the last month's deaths.  Where the two fall
    in one month, ``bfz_year`` equal to ``policy_term``, it pays both, and its count does
    not close.  This model computes the same, and says so: two of its checks are False."""
    edit = put(1, sum_assured=2000.0, bfz_year=25)
    theirs = pd.read_csv(CASES.folder / "model_point_table.csv", index_col="point_id")
    folder = temp_inputs(tmp_path / "s", model_path(S), model_points=edit(theirs))
    with (reading(folder, "ablauf") as s_read,
          reading(CASES.inputs(tmp_path / "sec", edit(CASES.committed())), "ablauf") as c):
        s, p = projection(s_read, 1), point(c, 1)
        assert p.pols_lapse(299) == p.pols_maturity(299) > 0.44
        assert p.claims(299, p.LAPSE) == pytest.approx(1085.17, abs=0.005)
        assert p.claims(299, p.MATURITY) == pytest.approx(1150.04, abs=0.005)
        assert frame_mismatches(s.result_cf(), p.result_cf(), atol=0.0) == []
        assert not s.check_decrement_closure()
        assert not p.check_decrement_closure() and not p.check_pols_roll_fwd()


# ---------------------------------------------------------------------------
# C4: the compiled model against modelx


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_on_the_splice_grid(
        spliced, sec_build, tmp_path):
    """C4 on every row of the splice, its References set: every value, bit for bit."""
    build = sec_build(SEC)
    folder = spliced.compiled(build, tmp_path / "splice")
    lines = compiled_mismatches(build, folder, refs=dict(CASES.refs), also=_klv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_at_the_contract_s_extremes(
        sec_build, tmp_path):
    """C4 on the longest frames the contract allows, whose last months and last policy years
    read each cache at its end."""
    build = sec_build(SEC)
    rows, edits = _extremes()
    folder = compiled_case(build, tmp_path / "extremes", model_points=rows, edits=edits)
    lines = compiled_mismatches(build, folder, also=_klv_c4_also)
    assert not lines, "\n".join(lines)


@pytest.mark.cython
def test_the_compiled_model_computes_modelx_s_numbers_where_the_caps_bind(
        sec_build, tmp_path):
    """C4 with every cap, floor and table's end met: death certain past sixty, a credit
    above the bill, a declaration below the guarantee, a first reserve below 0, a minimum
    sum that fails one election and finds another behind it, tables that end after twelve
    years and after three, an issue year before the first ceiling, and each share paid
    whole."""
    build = sec_build(SEC)
    table = CASES.committed()
    for label, values in ((2, {"issue_year": 1950}),
                          (3, {"issue_year": 2005, "rechnungszins": 0.0275,
                               "cost_id": "std_2005", "policy_term": 40, "prem_term": 40}),
                          (21, {"surplus_credit_pp_init": 5000.0})):
        table = put(label, **values)(table)
    folder = compiled_case(
        build, tmp_path / "caps", model_points=table.loc[[1, 2, 3, 8, 11, 15, 21, 24, 25]],
        edits={"cost_table.csv": _level_costs, "lapse_table.csv": lambda t: t.head(12),
               RATES: lambda t: _uneven(t)[lambda rates: rates["policy_year"] <= 3]})
    refs = {"mort_be_factor": 100.0, "suicide_share": 1.0, "bfz_min_si": 21_500.0,
            "term_surr_share": 1.0, "bwr_rate": 1.0}
    with reading(folder, "caps", refs) as model:
        assert point(model, 1).mort_rate(299) == 1.0
        assert point(model, 21).prem_paid_pp(9) == 0.0
        assert point(model, 3).zins_ueberschuss_rate(0) == 0.0
        assert point(model, 3).surplus_base_pp(0) == point(model, 3).res_guar_pp(0) == 0.0
        assert point(model, 11).bfz_fails() and point(model, 24).is_paid_up(10)
    lines = compiled_mismatches(build, folder, refs=refs, also=_klv_c4_also)
    assert not lines, "\n".join(lines)


# BEGIN generated fingerprint: KLV_DE_SEC -- tools/gen_sec_fingerprint.py
FINGERPRINT = {}
# END generated fingerprint: KLV_DE_SEC
