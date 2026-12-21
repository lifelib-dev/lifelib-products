### 6.6 Long-term care (간병보험) — `LTC_KR_SEC` (E: M, C: M)

*Today:* the policy clock, `t = 0` the 계약일, `age(t) = x + t // 12` on 만나이,
`proj_len() = 12 (term_age − issue_age) + 1`, a row count whose last row,
`t = proj_len() − 1`, is the 만기 instant itself: it holds the surviving count, which
`pols_maturity` takes off, and no cash flow (every flow guards on `t >= proj_len() − 1`, every
count on `t >= proj_len()`). Frames run from 241 rows (point 7, M70 to 90) to 841 (point 5,
M30 to 100세만기, the longest cover the product admits: issue age 30 to 70, 90 / 95 / 100세만기
shipped). All nine points are new business, and **S has no in-force mechanism**: no duration
column, no `_init` column, and `pols_if_init()` returns the literal `1.0` (§9 item 14 makes
it a column). The model is three states — healthy, in care, dead — carried as three
compartments, `pols_healthy`, `pols_light` (certified below `benefit_grade`, still paying
and lapsing) and `pols_care` (absorbing: no lapse, no premium, care mortality), with the
rider's first-event counter `pols_dem` nested inside them. The 간병연금 is **not** a ledger on
`pols_care`: `ann_count(t)` and `ann_pay(t)` sum the cohorts certified in month `t` and the
`n_A − 1` months before it, each weighted 1 inside the guarantee and, after it, by its care-state
survival **to the anniversary of its 진단확정일 on or before `t`** (the annual test: a block
of twelve monthly instalments is released to the lives that passed it, alive or not since),
each valued at its own amount `ann_amount_at(s)`, the grade blend at the entry age times the
감액 factor at `s`, both frozen at certification. So a policy in force carries, beside its
compartments, two counts and an amount per cohort in payment, which S rebuilds from issue at
today's References. A scratch E prototype (S's formulas on the valuation clock, one cell a
month, every chain based at `t_entry()` on the state below) reproduced S from the restated
month on 212 rows of S's nine points to 2.3e-14 relative (8.1e-15 of each column's largest),
on 133 more with every module that ships off switched on to 1.3e-12, and on 188 of ten
variants to 6.4e-13 but one row at the rider's bound (below), every check True on every row,
the twins and the rows issued 13 months on bit for bit (*Measurements*). Opened on the count
and the clock alone, point 1 at month 120 pays 81.2% too little lump sum and 98.1% too
little annuity in its first year, and 1.9% and 5.1% too little over its frame from there;
without its cohorts alone it loses 88.7% of the first year's annuity, and without its light
share alone 81.2% of the first year's lump sum, the progression being the main route in.

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`) and `duration_mth`.
Each is S's state entering month `d`, at the start of month 0, before that month's
certifications, deaths, lapses, voids and maturity, and each is a share of `policy_count`:

- (a) **`pols_healthy_init`, `pols_light_init` and `pols_care_init`**, S's three
  compartments over `pols_if(d)`, summing to 1 within `state_sum_tol` (S's own three sum to
  1 within 2.2e-16 at every `d` measured). Each is a column: the care share rebuilt as
  `1 − healthy − light` cancels, 8.1e-10 of itself on point 2 at `d = 4` (care 1.19e-7),
  at T2's 1e-9. `pols_light_init` is 0 on a `g6` point, where S's light prevalence, its
  slope and so its entry rate are exactly 0.0; `pols_care_init` is 0 at `d ≤ W`
  (`wait_mths`), no certification paying before the 보장개시일.
- (a) **`pols_dem_init`**, the rider's ledger `pols_dem(d)` over `pols_if(d)`: 0 without the
  rider and at `d ≤ dementia_wait_mths` (15: the first diagnoses are month 15's, in the
  ledger from 16). §9 item 12 has nothing to keep with the rider off: S tracks no ledger
  then (`pols_dem` returns 0 before its recursion), and the rider is a column, a contract
  term no Reference turns on at the valuation date.
- (c) **The annuity cohorts in payment, the crux**: a sparse companion,
  `ann_cohorts_sec.csv`, keyed `(point_id, z)`, `z` the months since the cohort's
  진단확정일 at the valuation instant, one row for each `z` from 1 to
  `min(n_A − 1, d − W)`, 0 or not: a cohort certified before the 보장개시일 is a void, and
  one past `n_A − 1` took its last instalment before month 0. Its length is the point's
  (`annuity_max_mths` and `wait_mths`): 119 rows at the shipped 120-month cap, 59 on point
  7's 60, from `d = W + n_A − 1` (122 as shipped). Three columns, each of the cohort
  certified in month `s = d − z`, over `pols_if(d)`:
  - `ann_live_init`, S's `pols_entry_care(s) × care_surv(s, d)`: the cohort alive in care at
    the valuation instant. Every test from month 0 on is made on it, at today's care
    mortality: the instalments of the block opening at the cohort's anniversary `a`
    (`a ≥ z`, a multiple of 12 at or past the guarantee) are `ann_live_init(z) ×
    care_surv(0, a − z)`, and `ann_tests(t)` reads it at each anniversary the same way.
  - `ann_paid_init`, S's `pols_entry_care(s) × weight(z)`: the count the block under way is
    paid on, the entrants inside the guarantee (`weight = 1`) and, after it, those who
    passed the last test, `care_surv(s, s + 12 ⌊z / 12⌋)`. It is read from month 0 to the
    next anniversary (or the guarantee's end) and is history no splice of the live count
    can give: deaths since the last test do not stop the block. Blank where it is read
    nowhere, at `z` a multiple of 12 at or past the guarantee, whose test is month 0's event
    made at today's References (uklib's instant rule; DIA's frozen-weight shape). S's value
    there equals `ann_live_init` bit for bit (4,614 of 4,614 cases measured).
  - `ann_amount_init`, history (b), K14: the cohort's monthly amount, `ann_amount_at(s)`, the
    grade blend of `annuity_high` and `annuity_low` at `max(age(s), 65)` times
    `red_factor(s)`, both frozen at certification [S1]. S recomputes it from today's
    `grade_share_table.csv`, `red_fraction` and `disease_share`, and `age(s)` and
    `red_factor(s)` sit on the policy clock, so a model could rebuild it silently: its K14
    test carries the amounts of S read under `disease_share` 0.5, or of the shipped grade
    table where today's has the 1등급 shares 25% higher, and the month-0 annuity departs
    from S's rebuild by +1.33% on point 1 at 60 and +5.45% on point 3 at 30, or by −5.50%
    and −5.35%. One column holds both freezes, the product S's `ann_pay` reads, since no
    formula reads the blend or the 감액 factor alone (decision 9).

  Live ≤ paid in every cohort S reaches; the live shares sum to `pols_care_init` within
  9.4e-16 of it while every cohort since cover attached is in the window, and below it by
  0.18% to 35% after (care is absorbing and the window is not). `Data` holds `z` whole and
  exactly the window, each share from 0 to 1, paid at least live, the blank where the rule
  puts it, the amount finite from 0 to `max(annuity_high, annuity_low)`, no cohort on a point
  without the annuity or not yet in force, and the live sum at most `pols_care_init` within
  `state_sum_tol`, equal to it where `d − W ≤ n_A − 1`.
  Two columns suffice only where **the guarantee is a whole number of years**: at
  `annuity_guar_mths = 18` (variant point 19) a cohort 13 to 17 months past its
  진단확정일 is paid from month 18 on its survival to month 12, which neither column holds,
  and the prototype's annuity parts from S by up to 1.0e-3 relative from `d = 16` on. The
  product's guarantee is 12 [S1] and the market's other is 36 [S5], so SEC refuses one that
  is not a multiple of 12 (or past `n_A`) rather than carry a third column; at 0 it is S's 12
  bit for bit (variant point 16, matched to 7.8e-15).
- (b) **The basis fixed at issue** (K17, §9 item 11), which S holds model-wide:
  `prem_int_rate`, the 예정이율 at which the 계약자적립액 accumulates (a 2023-vintage 2.0%
  [S1] that "moves with the market"), and through it `net_prem_ratio()`; and `surr_chg_ratio`
  and `surr_chg_years`, the 표준형's 해약공제액. The 계약자적립액 is paid on every
  non-covered death, ₩326,784 of point 1's undiscounted outgo against ₩973,533 of premium,
  and is the 해약환급금's base. Point 1 accumulating at 2.5% (3.5%) where the Reference says
  2.0% holds a 계약자적립액 3.9% (11.5%) lower at month 60 and 2.7% (8.0%) lower at 120,
  the same at 납입완료 (the run-off's anchor), and pays 0.10% (0.29%) less on non-covered
  death over its frame. Each becomes a column equal to S's Reference on every generated row,
  with a K14 test projecting a point whose basis departs. `av_table.csv`, the run-off
  progression, stays the one file both models read, as WholeLife's mortality table did.
- (d) **Derivable**: the waiting and void window, the void's refund (`cum_prem_pp` from the
  level premium and the duration), the 감액 window for certifications from month 0 on, the
  계약자적립액 and 해약환급금 (the policy clock and the basis), the lapse year, the attained
  age and the 65 gate, each cohort's anniversaries and the guarantee's end (from `z`). The
  incidence needs no column: S's prevalence-to-incidence identity at the attained age, from
  the logistic's analytic slope and the piecewise-linear share's exact one, with no
  look-back. No share of the **issued** cohort is read (no selective lapse), so no
  `cohort_frac_init`; acquisition and the initial commission are charged on
  `pols_new_biz(t)`, with no clawback.

S rebuilds every column above from issue at today's References, so each takes a K14 test
(§4, *Decided at the review of M5*), the amount above all.

*E — rebase* (R1a): 52 sites in 37 cells, besides `range(proj_len())` in the six checks and
two reports:
- *Frame* (2 sites): `proj_len()`'s `12 (term_age − issue_age) + 1` becomes `end_mth() −
  duration_mth_init()`, S's frame from issue less the months behind; `av_pp`'s run-off
  denominator `proj_len() − 1 − n` reads `end_mth()`. The guards on `t >= proj_len() − 1`
  (flows) and `t >= proj_len()` (counts), and `pols_maturity`'s `t == proj_len() − 1`, stand
  on the rebased frame.
- *Clock* (17 sites): `t // 12` in `age` and `policy_year`; `dem_inc_rate_mth`'s
  `t < dementia_wait_mths`; `pols_entry_care`'s `t < wait_mths()` and `pols_void`'s
  `t >= wait_mths()`; `red_factor`'s `t >= red_mths()`; `cum_prem_pp`'s `min(t, n_P)`;
  `prem_accum_factor(t)`, which `av_pp` calls with the policy month and which becomes keyed
  by it; `av_pp`'s `t <= n`; `surr_chg_pp`'s `t >= n_chg` and `t / n_chg`; `cv_pp`'s two
  `t < n`; `premiums`' `t >= prem_period_mths()`; renewal commission's `t >= 12`;
  `check_av_continuity_resid`'s `t != n`; `check_cv_form_resid`'s `t < prem_period_mths()`.
- *Bases* (4): `pols_healthy` (`t <= 0`, `pols_if_init()`), `pols_light`, `pols_care` and
  `pols_dem` (`t <= 0`), each to `t_entry()` on the opening state.
- *Before issue* (18 sites): the `t < 0` half of the guards in `pols_if`, the three entry
  cells, `pols_entry_care`, `pols_void`, `pols_death_act`, `pols_death_care`,
  `pols_lapse`, `pols_entry_dem`, `premiums`, `expenses`, `claim_expenses`, `commissions`,
  `ann_count`, `ann_pay` and `check_ann_ledger_resid`, and `ann_tests`' `t <= 0`: each
  becomes `t < t_entry()` (`is_active`).
- *Look-backs across `t_entry()`* (6): `ann_count`'s and `ann_pay`'s `min(t, n_A − 1)` and
  their cohort `s = t − u`, `ann_tests`' `s < 0: continue` and `check_ann_ledger_resid`'s
  `max(0, t − n_A + 1)`, each reading the companion below `t_entry()`.
- *Counts* (2): `pols_if_at(t, "AFT_DECR")` and `check_pols_roll_fwd_resid` read `pols_if(t + 1)`,
  which would hold month `t + 1`'s new business: both read `BEF_NB` there.
- *Issue charges* (2): acquisition (`expenses`) and the initial commission (`commissions`) at
  `t == 0`, on `pols_new_biz(t)`.
- *Inflation* (1): `(1 + i)^(t // 12)`, S's expression, now on the valuation clock (D7).

Besides these, `result_pols` publishes five rates and two per-policy values on every row
(`mort_rate`, `lapse_rate`, `inc_rate_direct`, `inc_rate_light`, `prog_rate`, `av_pp`,
`cv_pp`), and `surr_chg_pp` extrapolates its run-off before issue (₩84,066.67 a month on
point 1 issued 13 months on, in the prototype's first cut): each is guarded by
`in_frame(t)` on a future row. Before issue `mort_rate_at_age` raises below age 30 (the
table's first), and above it every rate reads a younger age silently.

*E — inputs, counts and caps.* Only expense inflation moves to the valuation clock, as
`(1 + i)^(t // 12)`, which the splice zeroes. There is no interest, discount, FX, index or
improvement path: the 예정이율 is a basis fixed at issue (above). The policy clock carries
mortality, the three morbidity bases and the 65 gate by attained age, lapse by policy year
and paying period, the two waiting windows and the 감액 window by policy month, the account's
accumulation and run-off, the surrender charge's run-off and the cliff at 납입완료.

Counts keep S's `BEF_DECR` (`= pols_if`), `BEF_LAPSE` (after certification and mortality)
and `AFT_DECR`, and add `BEF_NB`, exact since new business enters `pols_healthy` on an
empty book; `pols_if = healthy + light + care` is D5's row weight. The prototype carries
each compartment as a count-free share (`pols_<x>_frac`, the count `policy_count()` times
it), as `LTC_JP_SEC` does, one cell a month, `pols_<x>_mid` inline; at a count of 1 these
are S's floats to the bit (every twin compared exactly). S charges `expense_acq_mths × P`
and `comm_init_pp()` once a point at `t == 0`, per policy only because its count is 1: both
go on `pols_new_biz(t)`, not inflated.

Caps written bound first in S, each binding on no shipped point at the shipped References
but where noted:
- `mort_rate_light` (line 502), `mort_rate_care` (528) and `mort_rate_dem_mth` (543),
  `min(1.0, m q)`: the care cap binds in frame only at `care_mort_mult ≥ 5.85` (M99), the
  notes' range being 1 to 4;
- the four force caps `min(0.999999, …)` in `mort_force_at` (728), `mort_force_light_at`
  (733), `mort_force_care_at` (739) and `dem_inc_rate_at` (998);
- `prog_rate_at`'s `min(prog_rate_cap, raw)` (789), whose bound is a Reference. **It binds
  on two shipped points**, where `technical-notes.md`, `model.md`'s standardization table
  and a comment of the S test module say it binds on none: point 4 (F55, `g5`) in all 480
  months of cover, its raw rate peaking at 6.30 a year, and point 9 (M45, `g4`) from month
  492 to 539, at 1.32. On those gates the light prevalence below the threshold is small and
  the identity's progression outruns it;
- `pols_dem`'s `min(pols_if(t), carried)` (1293), the rider's ledger. It binds on no
  shipped point (the ledger peaks at 0.557 of `pols_if` on point 5, at its maturity row, and
  0.261 on point 8), and on a heavy lapse table (a level 50%, the rider on): point 1 from
  month 157 to 600, point 5 from 607 to 840, point 8 from 150 to 480 (S's fourth defect,
  below).

M0 puts all nine bound second, `min(q, 1.0)`, every cached value of the nine points bit for
bit (*Measurements*). A NaN in the capped value then stays NaN; a NaN `prog_rate_cap` is
then lost (with the bound first it fails three checks), so SEC refuses a non-finite one, as
Term's `decline_max`; the ledger's bound `pols_if(t)` is NaN only on inputs SEC refuses.
Three floors keep S's order, `max(0.0, …)` in `inflow_care_at` (767), `inc_rate_light_at`
(821) and `dem_inc_rate_at` (1002), which bind on no age 65 to 100 of either sex and any
gate (the smallest pre-floor values 7.1e-5, 3.8e-4 and 3.4e-3 a year; on `g6` the light
inflow is exactly 0.0 either side of the floor); SEC keeps S's operands where each is a
number and the NaN where not (`LTC_JP_SEC`'s form). Uncapped, and refused outside
0 to 1 in `Data`: the mortality table's `q` and the lapse rates (past 1 the monthly rate is
complex and S raises a `TypeError` comparing it), and the monthly entry rates, `i_D / 12`,
`i_L / 12` and the dementia rate, which peak at 0.033 together (M `g6` at 100) and 0.195 a
year; the progression is capped. The value-first age clamps (`min(x, 120)`,
`max(float(x), float(sub65_age))`) and `cv_pp`'s `max(a − chg, 0.0)` stand. The table's
terminal rate of 1, at 120, lies past every frame (the 만기 is at most 100), so no frame
ends on it, unlike `LTC_JP_S`'s.

Flags: `annuity_on` and `dementia_rider` are read with `bool(...)`. A blank turns either on,
every check passing: a blank `annuity_on` on point 4 takes its total `net_cf` from −394,220
to −3,984,272, a blank `dementia_rider` on point 1 from −448,855 to −1,813,556. One `0` in
the rider's column makes the column text, and `bool("False")` turns the rider on for every
point. `Data` refuses both (§9 item 5).

*Splice months:* 1; `W − 1` to `W + 1` (the 보장개시일, the first void and the first paying
certification: 2 to 4, and 5 to 7 on point 9); 11 to 13 (the first anniversary: age, lapse
year, renewal commission; the 감액 ends at 12); `W + 11` to `W + 13` (14 to 16: the first
cohort's first test, the guarantee ending); 14 to 17 on the rider's points (its wait ends at
15, the ledger first non-zero at 16); 23 to 25 on point 9 (its two-year 감액); `W + n_A − 2`
to `W + n_A` (121 to 123: the first cohort's last instalment, the window full; 61 to 63 on
point 7, 124 to 126 on point 9); `n_P − 1` to `n_P + 1` (the premium's end, the account's
branch, the cliff, the ultimate lapse); 83 to 85 on point 7 (its 해약공제 run off); the month
of age 65 and either side (the sub-65 carry-down ends); 130 (mid-year, every residue of `z`
in payment); `T − 13` and `T − 12` (the last anniversary); `T − 2` (the last month of
cover); and `T − 1`, the 만기 instant, a frame of one row whose count matures (a decision,
below). No Reference of S's ships at 0 or off: the modules that ship off are columns, the
rider on seven points and the annuity on point 4, so T2's second pass is a change of S's
table. Variants, each a change of S's columns or a table: every module on (the rider on all
nine points, the annuity on point 4); guarantees of 0, 24 and 36 months; no waiting and no
감액; a 24-month cap (the window full at 26); F30 to 100 with a light state and every
module; 85세만기 15년납; the rider's point on the level lapse vector; a heavy level lapse of
50% with the rider on (its `min` binding, which no derived row can set); `care_mort_mult` 6
on point 5 (the care cap binding at M99, a Reference). A row restated where the rider's
`min` binds at the valuation date opens with S's ledger share at exactly 1.0 and the three
compartments' shares summing to an ulp either side of it, so its month-0 diagnoses are an
ulp of the count off S's 0: on the heavy variant, point 1 at 599, −3.8e-18 of a dementia
claim, 1.25e-8 of that month's claims total of 3.1e-10, the one value of the splice past
T2's 1e-9, and point 8 at 150 and 300, entries of −5.2e-24 and +1.1e-23 (both signs occur).
That is `LTC_JP_SEC`'s `AT_THE_BOUND`, which T2 holds at a few ulps of the count there and C4
bit for bit (decision 5). Two points SEC refuses, a guarantee of 18 months and a cap of 30,
go to T5 (above).

*C:*
- *Arrays.* `mort_table` to `[sex, age]` padded from 0 to 120, the table's last age, to
  which `min(x, 120)` clamps an older one. `prevalence_table` to `[sex, 3]` (ceiling, slope, midpoint),
  `dementia_table` to five scalars, `lapse_table` to four, `incidence_table` to a `[sex]`
  gradient and the three anchors per sex. `grade_share_table` to `[grade, 6]` over the six
  band ages (60, 67, 72, 77, 82, 88.5), the interpolation done at the age a cell reads, as S
  does. `av_table` to the four anchors. The companion to `[idx, z]`, `z` 1 to 119, three
  arrays, padded at 0 and past each point's count. The model point table to vectors.
- *Decodes.* `sex` (M 0, F 1), `benefit_grade` (`g1`..`g6` to 1..6, `g1` being the
  annuity blend's literal), `cv_form` (three codes), `lapse_form` (two), the two flags to
  int64 with a blank or text refused, `prem_mode` refused unless monthly (S never reads it),
  `policy_id` a label (`object`).
- *Codes.* Timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3. Kinds `LUMP` 0,
  `ANNUITY` 1, `DEMENTIA` 2, `DEATH` 3, `LAPSE` 4, `VOID` 5, `MATURITY` 6, in `result_cf`'s
  order, and `ALL` 7, S's `claims(t)` with `kind=None` (a keyword default), through T1's
  `twin_arg_map`.
- *Sums.* S's total is an explicit left-to-right `+` of seven kinds, not a `sum`. Up to five
  are non-zero together, three or more in 4,175 of the nine frames' 4,449 months, and
  Python's compensated `sum` and `math.fsum` part from S's total in 1,128 of them. SEC keeps
  S's order with no Neumaier loop, as `LTC_JP_SEC` kept its three (R12 follows S's form). The four
  cohort loops (`ann_count`, `ann_pay`, `ann_tests`, `check_ann_ledger_resid`) are explicit
  accumulations in S's order, the companion's cohorts last (the oldest, as S's `u` runs).
  `net_cf` is explicit. S calls no `sum()`.
- *Python in projection cells.* pandas per call in nine cells (`mort_rate_at_age`,
  `lapse_param`, `prev_param`, `dem_param`, `share_ge_at`, `share_slope_at`, `sub65_gradient`,
  `disclosed_inc_at`, `av_ratio_at`); `sorted`/`zip`/`next` generators in five, and a nested
  `def` in `disclosed_inc_at`; `math.exp` in `prev_rate_at`, `dem_prev_at`, `sub65_factor_at`
  and `disclosed_inc_at`, `math.log` in the three `mort_force_*_at`, `dem_inc_rate_at`,
  `sub65_gradient` and `disclosed_inc_at`; a keyword default (`claims`); six text
  accessors and two `bool`s; nine `raise ValueError`s with fixed messages. No `round`, no
  `sum`. **24 cells take a float parameter** (R14): the 23 cells of the age-keyed basis,
  `mort_rate_at_age` and the 22 `_at(x)` cells, `share_ge_at(grade, x)` and
  `sub65_factor_at` among them, and `av_ratio_at(fraction)`. Every age they read is whole
  (`age(t)`, or `xe = max(float(x), float(sub65_age))`), so each re-keys to an int age bit
  for bit (an int's float is exact), its cache 0 to 100; `av_ratio_at`'s argument is a true fraction
  and re-keys to the policy month, `av_ratio_m(m)`, with `net_prem_ratio` and
  `check_av_continuity_resid` reading the first anchor from `Data`. The prevalence and
  dementia logistics stay formulas of the age in their cells, `math.exp` admitted there by
  `"python_calls"` (*Decided at the review of M14*), as do the forces' `math.log`.
  `share_ge_at(grade, x)`, `share_slope_at(grade, x)`, `prev_param(name)`,
  `lapse_param(name)` and `dem_param(name)` take a text parameter and stay S's as `"engine"`
  cells, the projection reading per-grade int-keyed cells (`share_ge_g1(x)`,
  `share_ge_gb(x)`, `share_slope_gb(x)`) and `Data`'s scalars.
- *`care_surv(s, t)`*, 59% of a sweep's cache (58,908 of point 1's 99,516 entries), re-keys
  to `(t, k = t − s)`, `k` 0 to 108 (R15, as `LTC_JP_SEC`'s): every read is at
  `12 ⌊u/12⌋ ≤ 108` months past entry, and the companion's cohorts read
  `care_surv(t_entry(), t_entry() + a − z)` at `a − z ≤ 107`. S's product order kept.
- *Caches from the contract.* `t` 0 to 962: the longest frame from issue, 841 rows (issue
  age 30 to 100세만기), issued `future_horizon_mth` (120) on, 961 rows, the roll-forward's
  and the void refund's `t + 1`, and S's `pols_if(n + 1)`: 841 + 120 + 2. `(t, timing)` and
  `(t, kind)` one inner width, 8; `(t, k)` 109 in an outer size of its own; `z` 1 to 119;
  ages 0 to 120 for the table, 0 to 100 for the re-keyed basis; `s` of `ann_amount_at(s)`
  on `t`'s size.
- *Bounds S does not enforce,* refused in `proj_len()` through lower-case References: an
  issue age outside 30 to 70 (`issue_age_min`, `issue_age_max`; S raises a bare `KeyError`
  below 30, projects above 70, and at `issue_age = term_age` projects one row whose checks
  pass vacuously); a `term_age` above 100 (`term_age_max`; S projects 110 silently) or not
  above the issue age; a paying period of 0 (S divides by zero in `net_prem_ratio`) or past
  the cover (S charges premium to the 만기 and its continuity check never fires); an
  `annuity_max_mths` not a multiple of 12 or outside 12 to 120 (`instalments_max`; at 0 S's
  loop is empty, a second switch beside `annuity_on`, and at 30 `ann_tests` charges no test
  for the instalments past 24); an `annuity_guar_mths` not a multiple of 12 or past `n_A`
  (above); `wait_mths` and `red_mths` below 0 (S accepts −3 silently); `uw_loading` below 1
  (a negative one fails `check_cv_form`); `sub65_age` not whole (S's `KeyError` at
  `('M', 65.5)`); `dementia_wait_mths` not whole or below 0; `prem_int_rate` 0 or below (S
  divides by `j`); and every Reference not finite (the bound-first caps above; a `roll_fwd_tol`
  of +inf passes every check).
- *Never reached* by a report or check: `pols_if_at` (every timing), `disclosed_inc_at`,
  `disclosed_inc_ratio_at`, `policy_id` and `prem_mode`; `sample_sec.py` calls them.
- *The stack.* The prototype's chains run one cell a month: a cold `net_cf` in the last
  month of cover runs 854 deep at the longest cover (F30 to 100세만기, every module on), 839
  months of chain and 15 beyond, each compartment's share 849 or 850, `ann_pay` 852, and the
  same issued 120 months on, each chain stopping at `t_entry()`; S's runs 1,692 there, two
  cells a month. At the precedent's 240 bytes or so a level that would be about 200 KiB
  compiled, as `LTC_JP_SEC`'s 957 levels needed 200 to 208 KiB (*Record — M14*): five times
  inside 1 MiB and inside the 320 KiB of jplib's rule (*Decided at the review of M12*), so
  no chain need be blocked by policy year and the C step may land before a dispatched
  `cython_kr` run, once it has measured its own.

*S's own defects met:*
1. **A cap the documents say never binds binds on two shipped points.** `prog_rate_cap` = 1.0
   is "a guard rather than an assumption ... it does not bind on any shipped model point"
   (`technical-notes.md`, step 4 of the conversion; `model.md`'s table; the S test's
   comment "a guard that binds on no shipped point"). It binds on point 4 in every month of
   cover and on point 9 from month 492: there the model's progression is the cap, not the
   identity's, and care entry falls short of the stationary inflow the conversion derives.
   No number moves between S and SEC; the documents are wrong, and T2 meets both sides of
   the cap on shipped points.
2. **Bound-first caps lose a NaN with every check passing.** A NaN `care_mort_mult` reads as
   certain death in care (the force capped at 0.999999): point 1's total `net_cf` −6,011,308
   against −448,855, every check True; a NaN `light_mort_mult` −43,474; a NaN
   `dem_mort_mult` on point 5 −159,639,173 against −3,275,271. A `prog_rate_cap` of +inf
   removes the cap silently (point 4: −2,029,386 against −394,220); a NaN one fails three
   checks in S and, after M0, would pass. `roll_fwd_tol` at +inf makes every check vacuous.
3. **`Data` validates nothing,** and blank flags read True (above). `prem_mode` is read by no
   formula, so its own refusal never runs: a quarterly point projects as monthly, every
   number unchanged. An issue age below the table raises a bare `KeyError`; a zero paying
   period, a zero first-year lapse rate, a zero disclosed incidence rate (in
   `sub65_gradient`), a zero share at the gate (in `ann_amount_at`'s blend, through
   `ann_pay(0)`) and a 예정이율 of 0 (in `prem_accum_factor`'s `/ j`) each raise a bare
   `ZeroDivisionError`; a lapse or mortality rate past 1 a `TypeError` on a complex
   count; `benefit_grade` `g7` a `ValueError` naming no point; a prevalence ceiling of 1.2 or
   a dementia ceiling of 1.1 project with every check True.
4. **The rider's ledger is carried on the dementia mortality alone.** `pols_dem` takes no
   lapse and no care mortality off the paid lives, only `dem_mort_mult × q`, and is held at
   or below `pols_if` by its `min`. At the shipped lapse rates the `min` never binds; on a
   level 50% lapse it binds from month 157 on point 1, after which the ledger says every
   policy in force has been paid and no further diagnosis is paid. Kept in both models
   (§9 item 8), recorded in `model-sec.md`; the twins and the heavy variant hold it.
5. **Two checks cannot fail on a state.** `check_av_continuity` compares `net_prem_ratio() ×
   P × F(n)` with `av_ratio_at(0) × P × n`, an identity for any input, since
   `net_prem_ratio()` is that quotient (it guards the derivation, as its docstring says), and
   it fires only at `t = n_P`, never where the paying period runs past the 만기 (point 7 at
   30년납: every check True).
   `check_ann_ledger`'s "independent rebuild" reads the same `pols_entry_care` and
   `care_surv` with the same weights, summed in the other order: it catches an edit to
   `ann_count`'s loop, not a wrong cohort or survival.
6. **`annuity_max_mths` and `annuity_guar_mths` are open.** A cap that is not whole years
   pays its last part-year on a test `ann_tests` never counts: at 30 months (variant point
   20) the test at 24 releases instalments in 576 cohort-months whose 0.0174 expected tests
   `ann_tests` leaves out of its 0.0217, and the claim expense with them. A cap of 0 or below
   empties the loops, a second switch beside `annuity_on`. A guarantee of 0 is S's 12 bit
   for bit, and one of 18 pays months 18 to 23 on the test at 12 inside the guarantee. SEC
   refuses all but whole years within the cap (above).
7. **`BEF_LAPSE` on the 만기 row** applies a month's mortality that `pols_death` (0 there)
   does not take: on point 1, 0.20829 against `pols_if(600)` 0.21016. Nothing reads it.

Defect 4 moves numbers the twins pin and is kept in both models; defects 1 and 5 move
none; the rest are states S should never reach, refused in SEC alone (§9 items 7 and 8).

*Names:* one. A case-insensitive search of every column of the eight CSVs, NFKC-folded,
whole-word for Latin terms, for 97 terms (the five carriers [S1]–[S5] in Korean,
English and romanized, their sales channels and the bank mirror, every product and plan
name, document and product code and URL host label `sources.md` cites, and the media
publishers of [R15]–[R18]) finds twelve hits in one place: `incidence_table.csv`'s six
`provenance` cells read "[S1] yejeong-wiheomnyul of the **1jong (ilban-gaip)** form", which
names [S1]'s main-contract option, 주계약 1종(일반가입). M0 rewords it by design ("of the
fully underwritten form"), no number moving. (Two false hits fell to the whole-word rule:
`ABL` inside "table" in 182 rows of `mort_table.csv`, and `2309` inside a rate.)

*S tests:* `test_long_term_care_kr.py` pins no CSV set and writes nothing beside the model;
`variant_model` and `variant_table` copy the folder and every CSV (SEC's would travel,
unread) into `tmp_path`. The conventions break once SEC files sit beside S:
`test_every_csv_beside_the_model_is_actually_read` (`model_point_table_sec.csv` and
`ann_cohorts_sec.csv` are no S Reference), and the two provenance tests, whose exemption is
`model_point_table.csv` alone; under KR5 the SEC table and the companion, whose first
column is `point_id`, are exempt, and the companion needs nothing else. Registered, the SEC
model would also fail the `_S`-suffix test, the `point_id` parameter at EC, and
krlib's own `test_pols_if_is_the_start_of_period_count`, which holds `result_cf()`'s first
`pols_if` to `pols_if_init()`, 0 on an SEC point issued at `t = 0` (D5): KR5's port reads
`BEF_DECR` there.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx
0.33.0, pandas 3.0.5, numpy 2.5.3; each run alone of this analysis's processes, beside up
to five other analyses (the 1-minute load given with each). Peaks are `getrusage`'s of the
child, by the scratchpad's `timed.py`.

- *S's run.* The read takes 0.234 s; the nine points through both reports and all six checks
  16.0 s at a load of 1.3 to 2.0 (the whole script 26.4 s, its peak 1,603 MiB): 4,449 rows,
  every check True, 671,849 cache entries (99,516; 99,516; 57,176; 32,014; 142,579; 46,565;
  26,633; 78,919; 88,931). `care_surv` holds 58,908 of point 1's (59%). Frames 601, 601, 361,
  481, 841, 301, 241, 481 and 541 rows; every point new business (`pols_if(0) =
  pols_if_init() = pols_healthy(0) = 1`, the other states 0). `test_long_term_care_kr.py`:
  106 passed in 57.9 s, peak 1,696 MiB, load 4.4, run with no bytecode or pytest cache
  written.
- *Cold depths of S*, `net_cf` and each chain head on a model just read, by modelx's stack
  trace. The last row is the 만기 instant, whose flows return before any chain: `net_cf(T − 1)`
  is 6 deep on every point. The last month of cover, `net_cf(T − 2)`, runs `2T + 10`: 1,212
  (points 1, 2), 732 (3), 972 (4, 8), 612 (6), 492 (7), 1,092 (9), and 1,692 on F30 to
  100세만기 with every module on (variant 14); one less, 1,691, on point 5, whose `g6` gate
  has no light state. `pols_if(T − 1)` runs `2T + 9` and, on the annuity points,
  `ann_pay(T − 2)` `2T + 8` (`ann_tests(T − 2)` 1,186 and `check_ann_ledger_resid(T − 2)` 972
  on point 1), each one less on point 5, and `pols_dem(T − 1)` `T + 11` on the rider's
  points (852, 492), its own chain one cell a month.
  Each compartment's chain is two cells a month, `pols_<x>(t)` through `pols_<x>_mid(t − 1)`.
  The script took 3.8 s on point 1 and 19.9 s on the other eight, its peak 155 MiB.
- *Cold depths of the prototype*, the same way: 854 for `net_cf(839)` at the longest cover,
  F30 to 100세만기 with every module on, and 854 issued 120 months on (961 rows); `pols_if`
  851, the four shares 849 to 850, `ann_pay` 852, `ann_tests` 840, `check_ann_ledger_resid`
  733; 853 on M30 `g6`. 42.0 s, peak 157 MiB, load 5.4 to 6.1.
- *The prototype's cost*, both reports and six checks on a model just read: point 1's twin
  5.31 s against S's 3.55 s, 108,537 cache entries against 99,516; point 5's 9.52 s against
  7.47 s, 155,200 against 142,579. 34.5 s, peak 795 MiB, load 5.4 to 5.8.
- *T1 at the shipped References* (inflation 2% in both): every cell S caches on its nine
  points after its sweep, against the prototype's twin at the same arguments, 671,822 values:
  all equal in their bits but `model_point()`'s nine Series, which gain the SEC columns
  (`pols_if_init` and the reports set aside). 44.7 s, peak 809 MiB.
- *The splice* (inflation 0 in both; 52 cells a month compared: `result_cf`'s 17 columns,
  `result_pols`' 13 others, 16 state cells, 6 residuals; relative difference over entries
  above 1e-12 of the column's largest, and the difference over that largest):

  | Pass | Rows (derived) | Derived row-months | Worst relative | Of column max | Residuals (abs) | Time, peak, load |
  |---|---|---|---|---|---|---|
  | S's nine points, the months above | 230 (212) | 73,483 | 2.3e-14 | 8.1e-15 | 2.2e-11 | 1,257 s, 2,316 MiB, 7 to 9 |
  | every module that ships off on | 151 (133) | 49,887 | 1.3e-12 | 9.0e-15 | 2.2e-11 | 691 s |
  | variants 11 to 18 | 143 (127) | 58,810 | 7.8e-15 | 7.8e-15 | 1.5e-11 | 854 s |
  | heavy lapse, the rider's `min` | 44 (40) | 15,861 | 6.4e-13, but 1.25e-8 on the row at the bound | ulps where S is 0 | 1.8e-12 | 213 s |
  | `care_mort_mult` 6, point 5 | 23 (21) | 9,801 | 5.9e-14 | 6.9e-15 | 7.3e-12 | 159 s |
  | a 30-month cap (point 20) | 16 (15) | — | 7.7e-15 | — | — | with the next |
  | a guarantee of 18 (point 19) | 28 (27) | — | 1.0e-3 from `d = 16` | 1.3e-4 | 1.8e-12 | 246 s, 2,322 MiB |

  Every check True on every row; every twin and every row issued 13 months on bit for bit.
  The second pass's three runs together 1,068 s, peak 2,333 MiB, load 5.3 to 6.0. The first
  cut of the prototype read its SEC table with pandas' default parser, which reads the
  shortest `repr` `0.00011213249168269822` as `0.0001121324916826`, 8.8e-13 off, so the
  prototype read `float_precision="round_trip"`; the harness's writer avoids it by writing
  the 17-digit text pandas reads exactly (jplib's `_float_texts`, *Record — M13*).
- *Each state dropped*, totals from `d` against S (first year in brackets):

  | Dropped | Point 1 at 120 | Point 3 at 60 | Point 9 at 300 | Point 8 at 120 (rider) |
  |---|---|---|---|---|
  | all, count and clock only | lump −1.9% (−81.2%), annuity −5.1% (−98.1%), net −4.0% | lump −3.9% (−63.9%), annuity −9.0% (−94.4%) | annuity −8.8% (−95.9%), death +3.1% | annuity −2.9% (−97.4%), dementia +0.7% |
  | the light share, to healthy | lump −1.9% (−81.2%), annuity −3.9% (−9.5%) | annuity −6.9% | lump −1.2% (−51.7%) | annuity −1.6% |
  | the care share, to healthy | every flow +0.03%, premiums +0.03% | +0.05% | lump +2.7% | premiums +0.24% |
  | the cohorts | annuity −1.1% (−88.7%) | −2.1% (−83.6%) | −9.1% (−90.1%) | −1.6% (−89.6%) |
  | the paid share read as live | annuity (−0.08%) | (−0.30%) | (−0.52%) | (−0.14%) |
  | the rider's ledger | — | — | — | dementia +0.6% |

  Point 1 at 240 and 360: count and clock only, annuity −12.8% and −24.3%, cohorts −4.8%
  and −8.6%; point 5 at 420, the rider's ledger dropped, dementia +1.7%; point 8 at 240,
  +3.4%. 137.3 s and 140.6 s, peaks 1,357 and 1,201 MiB.
- *K14*, the history columns carried from S under References of their own and projected
  under today's, against S rebuilding them:

  | Carried | Row | Month 0 annuity | First year |
  |---|---|---|---|
  | amounts, `disease_share` 0.5 | point 1 at 60 | +1.33% | +1.12% |
  | amounts, `disease_share` 0.5 | point 3 at 30 | +5.45% | +4.04% |
  | amounts, `red_fraction` 0.3 | point 3 at 30 | −4.60% | −3.41% |
  | amounts, the grade table before its 1등급 shares rose 25% | point 1 at 60 | −5.50% | −4.63% |
  | the same | point 6 at 50 (`g1`, the amount always `annuity_high`) | 0 | 0 |
  | paid shares, S at `care_mort_mult` 2.0 (its entries and survival both) | point 1 at 130 | −1.92% | −0.89% |
  | the same | point 7 at 50 | −8.53% | −3.78% |

  Every check True on each. 42.6 s, peak 567 MiB.
- *The opening shares*, at every month to 40 and every seventh after on eight points (point 4
  has no annuity): the three compartment shares sum to 1 within 2.2e-16; the care share
  rebuilt as `1 − healthy − light` is off by up to 8.1e-10 of itself (point 2 at 4); the
  cohorts' live shares sum to the care share within 9.4e-16 while every cohort is in the
  window, and fall 0.18% to 35% below it after; live ≤ paid in every cohort; paid equals live
  in all 4,614 cohorts at a test month. 14.3 s, peak 230 MiB.
- *The rates over the ages a frame reads*, 30 to 100, each sex and gate: the raw progression
  passes `prog_rate_cap` on `g4` and `g5` (2.05 and 17.9 a year, M at 100; 1.26 and 8.81, F),
  binding on shipped points 4 (every month) and 9 (492 to 539); the pre-floor inflows stay
  above 7.1e-5 (care), 3.8e-4 (light, off `g6`) and 3.4e-3 (dementia) a year; the monthly
  entry rates sum to at most 0.033. The rider's carried ledger peaks at 0.557 of `pols_if`
  (point 5) and 0.261 (point 8), binding nowhere, and on a level 50% lapse from month 157,
  607 and 150 on points 1, 5 and 8.
- *M0's caps*, the nine written bound second in a copy of S: every cached value of the nine
  points after both reports, the six checks and every timing, 685,268, equal by
  `float.hex`. Each sweep 29.7 s and 27.0 s, peak 1,831 MiB, load 5.3 to 5.8. The same sweep
  counted the claim kinds non-zero a month (0: 9 months, the 만기 rows; 1: 9; 2: 256; 3:
  1,101; 4: 2,354; 5: 720) and 1,128 months where `sum` and `math.fsum` part from S's total.
- *T4*, the count scaled by 2.5 on point 8 at 130 and on point 5's twin, every module on:
  every count and flow scales by 2.5 within 2.0e-15, every check True.
- *S's defects*, each on a scratch copy of the model or its tables, the total `net_cf` of the
  point against the shipped (−448,855 on point 1, −394,220 on 4, −3,275,271 on 5): the NaN
  References and the open columns as listed above (98.5 s, 119.2 s and 68.5 s, peaks 895,
  1,003 and 1,045 MiB).
- *Names*: 97 terms over the eight CSVs, 12 hits, all one phrase in `incidence_table.csv`
  (above). Under a second of CPU. The terms: 우정사업본부, 우체국, 우체국보험, 체신관서,
  Korea Post, epost, epostlife, ucheguk, uchegug, woochegook, uchekuk, ujeong, ujeongsaeop,
  우체국간병비보험, 간병비보험, ganbyeongbi, P400059, P400060, yoyak_P4000; ABL, ABL생명,
  ABL생명보험, 에이비엘, abllife, 우리가족, THE케어, 케어간병보험, 우리가족THE케어간병보험,
  urigajok, uri gajok, the care, thecare, 2025-PA276, PA276, 준법감시인; 삼성, 삼성화재,
  삼성화재해상보험, samsung, samseong, samsungfire, 새시대, 간병파트너, 새시대 간병파트너,
  saesidae, ganbyeong partner, partner, ZPB214010, 1808.2, 장기상품개발; 한화, 한화손해보험,
  한화손보, hanwha, hanhwa, 골드클래스, gold class, goldclass, 골드 클래스, N02C14145,
  kebhana, 하나은행, hana bank, hanabank; 교보, 교보생명, kyobo, gyobo, 교보더안심, 더안심,
  안심치매, deoansim, the ansim, news.kyobo; 헤럴드경제, herald, 보험신보, 생생비즈,
  헬스코리아뉴스, healthkorea, 백세시대, 메디칼월드뉴스, medical world; 2309, 2504; 1종,
  2종, 일반가입, 간편가입, 1jong, 2jong, ilban-gaip, ganpyeon-gaip, 주계약 1종, jugyeyak,
  재가급여종신지원특약, 종신지원특약.

#### For the orchestrator (not for the plan)

- **The analogue** is `LTC_JP_SEC` (jplib §6.8, *Records* M13 and M14), the chassis to copy:
  the count-free share cells and counts `policy_count()` times them, the cohort companion
  keyed `(point_id, z)` with its `Data` rules and `proj_len()`'s count check, the rider's
  `min` held by a heavy-lapse T2 variant and C4 bit for bit (no derived row can bind it),
  `AT_THE_BOUND`, the claims total kept in S's explicit `+` order, `care_surv` re-keyed
  `(t, k)` at C with its own outer size, the prevalence's `math.exp` kept in its cell. Where
  krlib departs:
  - the 간병연금 is paid **monthly** on an **annual** test, so a cohort needs two counts, the
    live and the paid, and its frozen amount (K14), where jplib's annual instalments needed
    the live count alone; the guarantee must be whole years for two counts to suffice;
  - nothing terminates: the care state is absorbing and the annuity is not a ledger on it, so
    there is no `pols_term`, no ledger nested in the waiver's and no counterpart of jplib's
    first defect (the cohort leaving twice); and no selective lapse, so no `lapse_cum_init`
    or `cohort_frac_init`;
  - three compartments (healthy, light, care) with the rider's ledger nested, not jplib's
    active / waived split with three nested ledgers;
  - S's frame ends on a 만기 row with a count and no flow (decision 1);
  - the 계약자적립액 is paid on every non-covered death and its basis is fixed at issue
    (K17), with three surrender-value forms on the policy clock: Annuity's and WholeLife's
    K17 columns are the precedent there, not LTC's;
  - the void decrement and its refund inside the 보장개시일;
  - at C, 24 cells of a float parameter, the age-keyed morbidity basis, which jplib's
    `t`-keyed basis did not have.
- **A proposed `SecSpec`** (`kr_sec_support.py`):
  - `twin="LTC_KR_S"`; `pols_if_init` becomes `policy_count` (the default); every S point is
    new business, so `duration_of` is the default.
  - `state` and `twin_state`: `pols_healthy_init`, `pols_light_init`, `pols_care_init` and
    `pols_dem_init`, each S's cell at `d` over `pols_if(d)` (1, 0, 0, 0 at issue; a count of
    0 split as at issue, as jplib's extractors do); and in `twin_state` alone the basis fixed
    at issue, `prem_int_rate`, `surr_chg_ratio` and `surr_chg_years`, S's References, copied
    to the rows derived from each twin (decision 4).
  - `companions={"ann_cohorts_sec.csv": _ltc_cohorts}`, columns `point_id, z,
    ann_live_init, ann_paid_init, ann_amount_init`: for each in-force row, `z` from 1 to
    `min(n_A − 1, d − W)` on an annuity point, `s = d − z`: `pols_entry_care(s) ×
    care_surv(s, d) / pols_if(d)`, `pols_entry_care(s) × w(z) / pols_if(d)` with `w(z)` 1
    below the guarantee and `care_surv(s, s + 12 ⌊z/12⌋)` after (blank at a test month,
    decision 3), and `ann_amount_at(s)`.
  - `derived`, each with its reason: `(1, 4)`, one cohort in its guarantee and its 감액;
    `(1, 16)`, the first cohort's first test a month old, paid ≠ live, cohorts halved across
    the 감액's end; `(1, 122)`, the window full, the oldest cohort's last instalment at
    `t = 0`; `(1, 130)`, mid-year, every residue of `z`; `(1, 240)`, 납입완료, the premium's
    end, the cliff, the account's branch, the ultimate lapse; `(1, 300)`, age 65, the sub-65
    carry-down ending; `(1, 600)`, the 만기 instant, a frame of one row (decision 1);
    `(4, 120)`, the annuity off, the progression's cap binding, age 65; `(5, 16)`, the
    rider's ledger a month old on the `g6` gate (no light state); `(5, 420)`, the longest
    cover at 65, the ledger carried; `(6, 120)`, `half_during` at 납입완료 on `g1`;
    `(7, 63)`, the 60-month cap's window full, the level lapse; `(7, 84)`, the 해약공제 run
    off; `(8, 181)`, the loaded rider's point on `g3` past 65; `(9, 25)`, the two-year 감액
    just ended, `W = 6`; `(9, 500)`, the progression's cap binding (from 492).
  - `future`: `(1, 13)`, off a valuation anniversary; `(9, 13)`, its six-month wait rebased.
  - `derived_refs`: none needed for the paths at the shipped References. The rider's `min`
    binds only through a file (the heavy lapse table), so T2's variant holds it and C4
    compares it bit for bit, as jplib's sixth and seventh variants. The K14 tests read S
    under References of their own in the test module, not in the committed table.
  - `exempt`: `result_pols` if SEC adds `pols_new_biz` to it (jplib's choice), besides the
    harness's defaults; at E nothing else (T1 measured every other cell bit for bit).
  - `twin_arg_map` at EC: `claims(t, None)` to `ALL`; `care_surv(s, t)` to `(t, t − s)`; the
    23 age-keyed cells' whole-float ages to ints; `prem_accum_factor(t)` keeps its key (the
    policy month).
  - `c4_also`: the count at its four timings and the claims at every kind and `ALL`, in
    every month to `proj_len()`.
- **M0 item 0 for this product:**
  1. The nine caps bound second, lines 502 (`mort_rate_light`), 528 (`mort_rate_care`), 543
     (`mort_rate_dem_mth`), 728 (`mort_force_at`), 733 (`mort_force_light_at`), 739
     (`mort_force_care_at`), 789 (`prog_rate_at`, its bound the Reference `prog_rate_cap`),
     998 (`dem_inc_rate_at`) and 1293 (`pols_dem`, its bound `pols_if(t)`): 685,268 cached
     values bit for bit (measured). The three floors (767, 821, 1002) keep S's order.
  2. The count: `pols_if_init()` returns the literal `1.0` (line 431); the table gains the
     column `pols_if_init`, 1.0 on all nine, which the cell reads.
     `test_the_anchor_cell_is_the_worked_examples_model_point` still holds (`== 1.0`).
  3. Tests: none of `test_long_term_care_kr.py` moves (no CSV set pinned, nothing written
     beside the model); the conventions' three CSV tests take KR5's port.
  4. The name: `incidence_table.csv`'s six `provenance` cells, "the 1jong (ilban-gaip)
     form", reworded by design, for instance "the fully underwritten form"; no number moves.
  5. If the owner wants it: `technical-notes.md` (step 4), `model.md`'s standardization
     table and the S test's comment beside `prog_rate_cap` say it binds on no shipped point;
     it binds on points 4 and 9. A text change, no number moving.
- **Decisions**, each with a recommendation:
  1. *The 만기 instant.* A point valued at `d = end_mth − 1` holds S's surviving count, which
     matures in its one row with no flow. Recommend: accept it as a one-row frame (the prototype
     held all nine such rows, seven bit for bit and two to 1.4e-16), refusing
     `d ≥ end_mth`.
  2. *The annuity's shape.* Refuse `annuity_guar_mths` not a multiple of 12 or past `n_A`,
     and `annuity_max_mths` not a multiple of 12 or outside 12 to 120 (`instalments_max`),
     rather than carry a third companion column. Recommend refusing: the product's
     guarantee is 12 and its cap 120, the market's other guarantee 36.
  3. *`ann_paid_init` at a test month*, where it equals the live share and is read nowhere.
     Recommend blank there, `Data` holding it present exactly where it is read (DIA's frozen
     weight shape, Term's premium column); the alternative, present and held equal to the
     live share, is simpler and the same numbers.
  4. *The basis fixed at issue* (K17). Recommend `prem_int_rate`, `surr_chg_ratio` and
     `surr_chg_years` as columns, each S's Reference on every generated row, with a K14 test;
     `av_table.csv` the one file both read (it has no per-vintage rows to carry).
  5. *The rider's bound at the valuation date.* Recommend jplib's `AT_THE_BOUND`: T2 holds
     the month-0 diagnoses at a few ulps of the count where the `min` binds, C4 bit for bit.
     The alternative, opening the ledger at `min(pols_dem_init, the count's share)`, S's own
     `min` applied at the base, removes the negative ulps (point 1 at 599, point 8 at 150) but
     not the positive one (point 8 at 300).
  6. *S's fourth defect* (the rider's ledger on the dementia mortality alone) kept in both
     models and recorded, §9 item 8. Recommend.
  7. *The bounds as ranges, not menus*: `wait_mths` and `red_mths` whole and 0 or more,
     `term_age` above the issue age and at most 100, `uw_loading` 1 or more, every amount 0 or
     more. Recommend; the observed menus (none / 90 / 180 days, none / one / two years) are
     narrower than S's columns need.
  8. *Sizes.* E: M (`LTC_JP_SEC`'s shape, a companion of three columns, 52 rebase sites, all
     prototyped); C: M (24 float-parameter cells to re-key, all bit for bit on whole ages;
     the cohort loops explicit already). The E module's splice is dear, about 5.5 s a derived
     row at a load of 7 to 9 against S's whole sweep of 16 s, so its default core needs
     cutting to J6 as jplib's LTC's did (382 s, past J6 by its record).
  9. *The frozen amount and the frozen 감액 as one column or two.* Recommend one,
     `ann_amount_init`, S's `ann_amount_at(s)`, the blend times the factor: no formula reads
     either alone, and one column takes one K14 test per reader. Two columns, the amount and
     the factor, would describe a real block's cohort better (its 감액 decision is a fact,
     its amount a grade) at the cost of a column the projection only multiplies.
- **Not explained:** `model.md` says a cold sweep of the nine points takes about 40 s; it
  took 16.0 s here at a load of 1.3 to 2.0 and 29.7 s at 5.3. Everything else in S was
  accounted for by reading it and by the runs above.
