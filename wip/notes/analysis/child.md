### 6.7 Children's insurance (어린이보험) — `Child_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue: `t = 0` is the 계약일, the frame is `t = 0 …
proj_len() − 1` and `proj_len() = 12 × (term_age − issue_age) + 1`, its last row the terminal
계약해당일, on which the survivors mature at nil. Two ages run on that clock: `age(t) = issue_age
+ t // 12`, 보험나이 (insurance age, the registered basis), and `age_man(t)`, the insured's
만나이 (age last birthday) counted from `birth_month()`, −1 before birth. The ten shipped points
run 1,201 months (points 1, 4, 5 and 10), 1,141 (2 and 3), 1,321 (6, 110세만기 from 태아, the
longest cover the contract admits), 1,021 (7), 841 (8) and 361 (9). All ten are new business.
S has no in-force mechanism: no duration column, no `proj_start()`, its count
`pols_if_init()` the literal 1.0 rather than a column, and every recursion based at `t <= 0`.

What S carries from month to month is two count compartments and four ledgers:
- `pols_pay`, the paying policies, and `pols_waived`, the policies whose premium a waiver has
  stopped; `pols_if` is their sum. The waiver fires on the child's trigger (the 7대질병, 50%
  이상 후유장해, 중대한특정상해수술) or on the **계약자's** (policyholder's) death or 50% 장해,
  the second life read from the same mortality table at `payer_age + t // 12`, 33 at issue on
  the anchor. The 계약자's limb runs from the 계약일, before the insured exists.
- The four 최초 1회한 (once-only) diagnosis ledgers, `frac_open(t, cause)`, per policy and
  independent of the exits.

Everything else is a closed form of the policy month: the void before birth, both premium
streams, the 태아 module's two terms, the 계약자적립액 (`av_pp`, the account), both surrender
values and the surrender charge. The 표준해약공제액 (statutory surrender-charge cap) is fixed by a
loop over policy months 0 to 11.

A scratch E prototype restated S's ten points and eight variants 722 times, at months
straddling the product's events, beside 18 twins and 54 future rows. It is S's `Projection`
rewritten on the valuation clock: 42 cells replaced and 10 added. Opened with the six columns
below beside `policy_count`, it reproduced S **bit for bit** on all 794 rows, in 54,538,720
values: every report column, 46 state cells and the ten per-month residuals, at the shipped
References with inflation at 0. It did so again on 299 rows (26,558,250 values) with the
표준해약공제액's formula limb binding. Each state dropped still passes every S check:
- folding the waived strand into the paying one puts point 1's remaining premiums and lapses
  0.02 % high valued in utero (`d = 3`), 1.47 % at 120 and 4.52 % at 239;
- restarting the waived strand at 0 puts its deaths and diagnoses 6.3 to 6.8 % low from 239;
- restarting the ledgers at 1 puts point 1's diagnosis claims 0.10 % high at 120, 3.23 % at
  600 and 28.8 % at 900.

S recomputes the ledgers, the waived strand and the cap from today's tables, which no splice
can see (K14).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each column is S's
state entering month `d`, at the start of month `d` and before any month-`d` event:
- **The crux: the waived strand, a second count, the 계약자 as a second life.**
  `policy_count` is the paying strand, S's `pols_pay(d)`, and `pols_waived_init` the waived
  strand, S's `pols_waived(d)`: Endowment_JP_SEC's pair (JPLIB-SEC-PLAN.md §6.4), class (a).
  - The pair is the second life's whole state. A policy still paying has a 계약자 alive and
    under 50% 장해, or the module off. A waived one's premiums are deemed paid. No 계약자
    decrement runs on the waived strand or past `prem_end()`. So there is no 계약자-survival
    column. Nor does the strand record which life triggered it: S applies the same mortality,
    the same ledgers and no lapse to both.
  - The strand is live in utero: 0.000210 at point 1's month 3, all from the 계약자's limb. It
    is 4.36 % of the block at 납입완료 (paid-up completion) and 7.98 % on the terminal row.
  - New business enters the paying strand, and T4 scales both. A wholly waived point
    (`policy_count` 0) is a state SEC accepts, as Endowment's does. `Data` refuses
    `pols_waived_init > 0` where both waivers are off or the point is not in force.
  - It is history too (b): S rebuilds the strand from today's 계약자 mortality ×
    (1 + `payer_disab_ratio`) and the child's incidences. Read from S at a
    `payer_disab_ratio` of 1.0, point 1's strand at 200 is 0.03690 against today's 0.02415,
    and its remaining premiums run 1.625 % below S on today's tables.
- **Four once-only ledgers**, `frac_open_cancer_init`, `frac_open_minor_cancer_init`,
  `frac_open_cerebral_init` and `frac_open_cardiac_init`, S's `frac_open(d, cause)`: per
  policy in force, in [0, 1], non-increasing, and 1 on new business and before birth.
  - They are a state S carries (a), each one cell a month, and history (b), as Medical_JP_SEC's
    ledgers are (JPLIB §6.6). S rebuilds them from today's `incidence_table.csv` and
    `broad_def_factor`, where an extract carries which lines have paid.
  - Point 1's cancer ledger runs from 0.99875 at 120 to 0.96076 at 600 and 0.40233 at the
    terminal row.
  - K14: carried from S with cancer incidence doubled before month 360, 0.98788 against
    today's 0.99392, the prototype's remaining diagnosis claims run 0.457 % below S on
    today's tables.
  - Four columns rather than a companion: the set of causes is the model's, not the point's.
- **The 표준해약공제액 fixed at issue**, `surr_chg_cap_pp_init`, history (b), D6's "a quantity
  fixed at issue".
  - S's `surr_chg_cap_pp()` is `min(formula, 13 × premium_mth)`. The formula's second term is
    the notional 보험가입금액 of [별표 15] 제9호, the first policy year's risk premium over q(40,
    M). That premium is `risk_prem_ann_pp()`, a loop over policy months 0–11 that reads the
    ledgers, the incidences and the 태아 module.
  - At the shipped References the 13-month limb binds on all ten points. But `min` evaluates
    both, so a point in force at `d >= 1` would read its first year back before `t_entry()`
    (R1) and rebuild it from today's tables (K14).
  - The cap reaches the account while `cv_std + X < max(cv_std, 0.75 × cum_prem)`. At the
    shipped cap that is months 16–83 on every shipped point. At `surr_chg_cap_months` 100,
    where the formula limb binds, it is 74–83 on point 1 and 22–83 on point 8. It is read by
    `surr_chg_pp`, `acq_cost_pp` and the two cap checks.
  - K14: carried from S at `hosp_cap_factor` 0.5 under the formula limb, ₩1,033,953.93
    against today's ₩1,156,135.75, point 8's death claim in force at 24 runs ₩57.54 against
    ₩61.86 in its first month (−7.0 %).
  - New business keeps S's rule, which reads ahead over its own first year in one cell (R2's
    far read).
- **The pre-birth phase is the clock's.** A point valued in utero, `0 < d < birth_month`,
  needs nothing beyond the two counts and its static `birth_month`:
  - `born`, `age_man`, the void, both premium streams, `foetal_cover_end = b + 12` and the
    P코드 (perinatal) window are `duration_mth(t)` against `b`;
  - the void's refund, `cum_prem_pp + prem_foetal_paid_pp`, is a closed form;
  - the ledgers are 1;
  - the 태아 module's birth limb is month `b − d`'s event.

  The prototype reproduced point 1 at 1 to 4, variant 101 (`b = 6`) at 4 to 7 and every
  foetal point at `b − 2` to `b + 1` bit for bit.
- **Derivable (d), no column.**
  - The account and every value: `cum_prem_pp`, `refund_ratio`, `cv_std_pp`, `cv_pp`,
    `surr_chg_pp` and `av_pp`. These are closed forms of the policy month on today's
    `av_table.csv`, and S has no account recursion to restate through. The 공시이율
    (declared crediting rate) References `decl_rate`, `min_guar_rate` and `avg_decl_rate` are
    read by no cell. So a real 계약자적립액, credited at past 공시이율, has nowhere to go in
    S's mechanics; that is a decision, below.
  - Also derivable: `prem_foetal_paid_pp`; the 태아 module's costs; the 누수 (leak) gate,
    `u % 36`; the waiting and reduction windows from the 계약일; the 2026 discount window
    (S's, from issue; a decision, below); and acquisition and initial commission, charged at
    issue alone with no clawback.
- **No companion, no cohort share.** There is no pool, pipeline or cohort: lapse is
  absorbing, as `lapse_rate`'s docstring has it, with no 부활 (reinstatement). No selective
  lapse reads a share of the issued cohort, so there is no `cohort_frac_init`.

*E — rebase* (R1a): 55 sites in 44 cells, six of them, in six cells, the four `t < 0` guards
and the two pricing diagnostics; no `t − 12` look-back.
- *Frame* (2): `proj_len()` becomes `end_mth() − duration_mth_init()`, where `end_mth()` is S's
  frame from issue; and `runoff`'s divisor `proj_len() − 1` becomes `end_mth() − 1`.
- *Clock* (8): `age`, `age_man` (two), `born`, `policy_year`, `duration_years`, `runoff`,
  and `mort_rate_payer`'s `t // 12`.
- *Contract months* (23):
  - `lapse_rate`'s four (`t >= m`, `t < 120`, `t < 180`, `t / m`) and `void_rate_mth`'s
    `t >= b`;
  - `waiver_rate_child`'s two (`t > m − 1`, the P코드 window `t < b + 12`) and
    `waiver_rate_payer`'s `t > m − 1`;
  - `cover_open`'s `t < W` and `reduction_factor`'s `t < G`;
  - `benefit_pp`'s three (`t == b`, `b < t < b + 12`, `t % 36 < 3`);
  - `cum_prem_pp`'s `min(t, m)`, `cv_grade_ratio`'s two, `cv_pp`'s `t < m` and
    `surr_chg_pp`'s `t / n`;
  - `premium_mth_pp`'s two, `prem_discount_factor`'s `t < D` and `prem_foetal_paid_pp`'s
    `min(t, b + 12)`;
  - renewal commission's `12 <= t <= m − 1`.
- *Issue charges* (2): acquisition and initial commission at `t == 0` go on
  `pols_new_biz(t)`.
- *Bases* (3): `pols_pay`, `pols_waived` and `frac_open` at `t <= 0` move to `t_entry()`,
  read from the opening state.
- *Guards* (4): `t < 0` in `pols_waiver_entry`, `pols_void`, `pols_death` and `pols_lapse`
  becomes `t < t_entry()`.
- *Look-backs and ranges* (7):
  - `risk_prem_ann_pp`'s `range(0, min(12, n))`, history in force;
  - `check_once_only_resid`'s `t > 0`, whose `t − 1` read becomes `t > t_entry()`;
  - `check_cover_at_birth`'s `range(0, b + 1)`;
  - `check_neonatal_term_resid`'s `b <= t < b + 12`, `check_cv_floor_resid`'s `t < m` and
    `check_refund_grid_resid`'s nodes `t in (12, …, 720)`;
  - `epv_prem_unit_pp`'s `range(0, m)`.
- *Counts* (3):
  - `pols_if_at(t, "AFT_DECR")` and `check_pols_roll_fwd_resid` read `pols_if(t + 1)`, which
    holds month `t + 1`'s new business; each becomes `BEF_NB` at `t + 1`. The prototype's T3
    rows were built with it.
  - `check_exit_total_resid`'s base `pols_if_init()` becomes both strands' opening counts
    plus the new business.
- *D7* (1): `inflation_factor`'s `(1 + i)^(t/12)` stays on `t`.
- *Diagnostics* (2): `pv_factor`'s `t` from the 계약일, and `epv_outgo_pp`'s range from 0.

The thirteen other `range(0, proj_len())` loops stand, ten in the checks and three in the
reports. Before issue S raises nowhere: the lapse table is not keyed by policy year, and both
age reads clamp. Every read is silently wrong:
- `lapse_rate` is extrapolated (0.0618 at −13);
- `surr_chg_pp` stands above its cap (₩420,333 at −13 against ₩364,000);
- `reduction_factor` is 0.5 (`t < 0`);
- the void and the 계약자's waiver run;
- `cum_prem_pp` and `prem_foetal_paid_pp` go negative.

On a prototype row issued 13 months on, the reports and checks read 50 cells before issue, 51
on the graded point. `check_surr_chg_cap` failed on all 67 future rows of the two passes, and
on nothing else. `is_active(t)` guards each. On a row in force at 120, no cell was asked a
month before 0 or past `proj_len()`.

*E — inputs, counts and caps.*
- *Clocks* (D7). Only expense inflation moves, keeping its continuous exponent `t/12`, and the
  splice holds it at 0. There is no rate, FX or index path. `prem_int_rate` discounts only the
  pricing diagnostics.
  - On the policy clock: both lives' mortality (the insured's 만나이 from birth, the 계약자's
    `payer_age + u // 12`); incidence (14 만나이 pivots); lapse (the policy month against the
    premium term); the void (pre-birth months); the waivers; the module; the liability's
    36-month renewal cycle; the waiting and reduction windows; the surrender charge (84 months
    from issue); the values (duration in years, the fraction of the term run off); the premium
    schedules; renewal commission.
  - And the 2026 저출산 discount, whose S window is the first `prem_discount_mths` policy
    months. [R6] admits pre-existing contracts from a qualifying event, so a contract that
    qualifies after issue has a window starting then, which S cannot express (a decision,
    below).
- *Counts.*
  - S's `pols_if_at` has `BEF_DECR` (= `pols_if`), `BEF_LAPSE` (`(l − v)(1 − q_m)`, both
    strands after the void, the waiver and mortality) and `AFT_DECR`, all on the total. SEC
    adds `BEF_NB` and gives each strand its timings, as Endowment_JP_SEC's `pols_if_pay_at`
    and `pols_wv_at` do.
  - S charges acquisition (`acq_cost_pp − comm_init_pp`) and initial commission on
    `pols_if(0)`, the count issued, so with both on `pols_new_biz(t)` T1 holds at any count.
    Renewal commission runs from `duration_mth >= 12` to `m − 1`, with no clawback.
  - T4 measured on the prototype: both strands × 2.5 multiply every `result_cf` column to
    4.4e-15, and leave `result_val` unchanged bit for bit.
  - The roll-forward's absolute 1e-10 and the exit total's 1e-10 × `proj_len()` fail from
    1e8 policies (2.5e-8 and 2.1e-7), so SEC scales both by
    `max(policy_count() + pols_waived_init(), 1)`. `check_net_cf`, scaled by the sum assured,
    passes at 1e10 (0.5 against 10); it takes the count too.
- *Chains.* S's are already one cell a month: cold `pols_pay` and `pols_waived` run `T + 8`,
  `frac_open` `T + 5` and `net_cf` `T + 7` to `T + 10`. The prototype keeps that from
  `t_entry()`.
- *Caps.* S caps no rate: there is no `min(…, 1.0)` anywhere. Uncapped are the insured's
  `q × mort_be_factor`, the 계약자's `q × (1 + payer_disab_ratio)` (and `mort_be_factor` is
  not applied to the 계약자), each incidence (× `broad_def_factor` on two), the child's
  waiver sum, the void and lapse.
  - Past 1, `1 − (1 − r)^(1/12)` is complex, and S raises an unnamed `TypeError` at the next
    comparison. Measured: `mort_be_factor` 40, `payer_age` 110, a fracture incidence of 1.5,
    an ultimate lapse of 1.5, a void rate of 1.5, and a premium term of 120 years, whose
    계약자 reaches the clamped terminal q of 1.
  - `math.log` of a zero or negative rate raises an unnamed `ValueError`: a zero incidence
    pivot, a zero loglinear first-year lapse, negative hospital days.
  - The hospital causes are days, not probabilities: 2.40 a year at 만나이 0, and 20 (male)
    at the top pivot.
  - So M0 has no rate cap to put bound second on this model. SEC refuses what would carry a
    rate past 1, by bounds on the References and tables over the ages a frame reads: the
    insured reaches 만나이 109 at most, where male q is 0.519, and the 계약자
    `payer_age + 29`.
  - Bound first, and losing a NaN, are the floors `max(0.0, ·)`: `cv_pp` (three),
    `surr_chg_pp` and `expenses`' acquisition. A NaN `cv_floor_ratio` on the suppressed form
    pays nothing after 납입완료, every check True (measured, below). So are the residual floors
    of `check_cv_floor`, `check_av_bounds` (three), `check_surr_chg_cap`,
    `check_acq_cost_cap` and `check_once_only`'s outer `max(worst, …)`.
  - Already value first, but losing a NaN bound: `cv_grade_ratio`'s `min(…,
    cv_floor_ratio())`, and `surr_chg_cap_pp`'s `min(formula, surr_chg_cap_months ×
    premium)`. A NaN `surr_chg_cap_months` reads as no cap, and the formula limb (₩1,575,064)
    binds with every check True. SEC refuses both non-finite (*Settled by Term's E step*).
  - Flags are `bool(int(…))`: a blank raises an unnamed `ValueError`, and a fraction
    truncates. `foetal` 0.5 projects point 1 as an ordinary contract, every check True.

*Splice months* (S's months; `b` the birth month, `f = b + 12`, `m` the premium term, `n` the
terminal row):
- 1, 2, 11–13;
- 35–39: the 누수 gate on at 36–38 and off at 39;
- 83–85: the surrender charge ends at 84;
- 119–121 and 179–181: the `disclosed` lapse steps;
- `m − 1` to `m + 1`: premiums, both waivers and renewal commission end; lapse moves to its
  ultimate rate; the 무해지 (suppressed) cliff;
- `m + 23` to `m + 25` and `m + 216`: the graded ladder's first and last steps;
- 360 and 600;
- 0.85 `n`, 0.9 `n` and 0.95 `n`, each with the month after: the taper's nodes;
- `n − 1` and `n`: the terminal row, a one-row frame maturing at nil;
- on the 태아 points `b − 2` to `b + 1` (in utero, the birth), `f − 2` to `f + 1` (the
  block's last month, the module premium ending at `f − 1`, the P코드 carve-out lifting at
  `f`) and `b + 59`, `b + 60` (만나이 5, an incidence pivot);
- on points 7 and 8, 2–4, 11 and 12 (the 면책 and 감액 windows).

The prototype ran all of them on every point, 722 rows.

*Variants*, each a change of S's columns:
- 101: 110세만기, 30년납, `b = 6`, the longest cover;
- 102: the same issued at 0, not in utero;
- 103: issued at 15 with 면책 3 and 감액 12, the 계약자 waiver on;
- 104: issued at 5, 미지급형 (suppressed), the 2026 discount and the 계약자 waiver;
- 105: 태아, 미지급형Ⅲ (graded), 10년납;
- 106: a 30세만기 태아 point with both waivers;
- 107: broad definitions, the `disclosed` basis, a female 계약자 aged 40;
- 108: birth at month 1, the `flat` basis.

One Reference variant, `surr_chg_cap_months` 100, makes the formula limb bind and the cap
history. It ran on 13 points at 21 months from 1 to 240, with every module above on.

*C:*
- *Arrays:*
  - `mort_table` becomes `[sex, age]`, 2 × 121, with a sex code for each life; S clamps the
    age to 0..120.
  - The incidence becomes `[cause, sex, age]`, 11 × 2 × 101. `Data` precomputes it at every
    integer 만나이 0 to 100, with S's own expression in `math`, so that it stays bit-identical.
    This replaces `inc_pivots`' list of tuples and the per-call scan in `inc_rate_at`.
  - The 태아 module's nine limbs become arrays in file order. S's loop is already left to
    right.
  - Each `av_table` curve becomes key and value vectors in sorted order, scanned as S scans.
  - Each lapse basis becomes a row of three. The loglinear curve becomes a per-point
    `[idx, u]` vector for `u < m` (at most 360 wide), built in `Data` with S's `math`
    expression, since `prem_period_years` is a column `Data` can read.
  - Each `basis_table` parameter becomes a scalar.
- *Decodes:*
  - `sex` and `payer_sex` to codes; `cv_form` to a code family (`STD`, `SUSP`, `GRADED`);
    `lapse_basis` to a code family;
  - `foetal`, `waiver_child`, `waiver_payer` and `broad_def` to int64 0/1, refusing a blank
    or a value off {0, 1};
  - the eleven `sa_*` columns, which `sum_assured(cover)` reads by string concatenation, to
    a `[idx, cover]` array.
  - `policy_id` stays a label.
- *Codes:*
  - timings `BEF_NB` 0 to `AFT_DECR` 3, with the strands' own;
  - kinds `DISABILITY` 0 to `VOID` 10 and `ALL` 11;
  - the eleven incidence causes, the four diagnosis covers and the two module timings.
- *Sums:*
  - Up to nine of the eleven claim kinds are non-zero in a month. Over the 10,630 committed
    months there are 9 in 48 months, 8 in 9,714 and 7 in 840.
  - A left-to-right total parts from S's `sum` in 3,797 months: 21 with nine kinds, 3,538
    with eight, 238 with seven. So `claims`' total is R12's Neumaier loop, held to S by
    `float.hex`.
  - So is `benefit_cost_pp`, whose seven kinds part in 3,969 months.
  - So are the scalar sums: `risk_prem_ann_pp` parts on 5 of 10 points, `epv_outgo_pp` on 9,
    `epv_prem_unit_pp` on 8, and the exit total's sum on 8. `check_cover_at_birth_resid`'s
    sum is identically 0.
  - `benefit_pp`'s DIAGNOSIS and SURGERY loops and `claim_count_pp` are S's own
    left-to-right accumulations, kept as written.
- *Python left in projection cells:* 33 cells outside the reports and checks.
  - Per-call pandas in `model_point`, `mort_series` (a Series), `mort_rate_at_age`,
    `basis_param`, `lapse_param`, `lapse_basis` (a `set` of the index), `inc_pivots` (a list
    comprehension), `neonatal_cost_pp` (row iteration with `str()`), `refund_build` and
    `refund_taper`.
  - `import math` inside `lapse_rate` and `inc_rate_at`.
  - Generators and `sum` in `benefit_cost_pp`, `claims(t, kind=None)`, `risk_prem_ann_pp`,
    `epv_outgo_pp`, `epv_prem_unit_pp`, `check_exit_total_resid` and
    `check_cover_at_birth_resid`.
  - Float parameters: `refund_build(d)` in years and `refund_taper(r)` as a fraction. They
    are re-keyed by the policy month, their expressions kept (R14).
  - Fifteen cells take a text parameter, `cause`, `cover`, `kind`, `timing`, `name` or `s`,
    which become codes. `basis_param` and `lapse_param` become engine cells or scalars.
  - String concatenation in `sum_assured` and `benefit_pp` (`"surgery_rate_" + cause`), and
    tuple literals in twelve cells, three of them the text accessors' validation.
  - Text returns from `sex`, `cv_form`, `payer_sex` and `lapse_basis`.
  - There is no `round` and no keyword call.
- *Caches,* sized from the contract:
  - `t` takes 1,321 + 120 + 2 = 1,443: 태아 or 0 to 110세 is 1,321 months, a row issued 120
    months on, and the roll-forward's `t + 1`.
  - `(t, ·)` takes one inner width of 12, the kinds and their total.
  - The policy month `u` takes 0..1,320; the mortality age 0..120; the incidence age 0..100;
    the lapse vector 360.
- *Bounds S does not enforce*, each measured to project:
  - an issue age of 31, past both envelopes (태아~15, and the pre-2023 0~30), every check
    True;
  - a birth month of 7 (past [S8 제61조]'s six), −3, or 2,000 (never born), every check True;
  - a 면책기간 on a point issued below 보험나이 15, every check True;
  - a 면책기간 of 60 on a 태아 point, every check True. S disapplies `reduction_mths` on a
    foetal point but reads `waiting_mths` raw.
  - A premium term of 0 projects with only `check_equiv_premium` False. A term equal to the
    issue age raises `ZeroDivisionError` unnamed (`runoff` divides by 0), and a premium term
    past the cover a `TypeError`.

  `proj_len()` refuses each through a lower-case Reference: issue age 0–15 (30 for the
  historic generation), `term_age` within the 만기 ladder to 110, `prem_period_years` in {10,
  15, 20, 25, 30} and no longer than the term, `b` in 1–6 on a 태아 point and 0 otherwise,
  면책 only at 보험나이 15 or more and never on a 태아 point, `payer_age` in the band the
  contract states, and `2**53` on the int columns.
- *Never reached* by any formula: `policy_year`, `pols_if_at`, `policy_id`,
  `acq_cost_months` (run.py alone), and the References `decl_rate`, `min_guar_rate` and
  `avg_decl_rate`.
- *The stack.*
  - Every chain is one cell a month back to `t_entry()`, with no read past `t + 1`. The only
    look-back is the ledger check's `t − 1`, and the one far read is new business's first
    year in `risk_prem_ann_pp`.
  - The prototype's cold `net_cf` runs 1,330 levels at the longest cover, 1,321 months
    issued now or 120 months on: months on the books + 10. `pols_pay` and `pols_waived` run
    + 8, `frac_open` + 4, and `check_pols_roll_fwd_resid` + 10.
  - At jplib's 205 to 240 bytes a level that is 266 to 312 KiB compiled, 3.3 to 3.9 times
    inside the 1 MiB the tests assert: no policy-year blocking by the 2× rule.
  - At uklib's widest CI factor, 3.2, it is 850 to 998 KiB. So *Decided at the review of M12*
    applies: the C step measures first, and lands before the owner's dispatched `cython_kr`
    run only at 320 KiB or less, as Medical's 312 KiB did.

*S's own defects met:*
- `Data` validates nothing.
  - Silent, with every check True: a NaN `cv_floor_ratio` on the suppressed form. Point 4's
    surrender value after 납입완료 becomes nil, its lapse claims ₩2,504.95 (the 미경과보험료,
    unearned premium, alone), and Σ `net_cf` −10,614,648.21 against −11,586,834.04.
  - Also silent: a negative sum assured; a discount rate of 1.5 (negative premiums); a NaN
    `surr_chg_cap_months`; `foetal` 0.5; and the out-of-bounds points above.
  - Unnamed raises: a blank flag, text in a flag, `invalid sex` and `invalid cv_form` (no
    point named), every rate past 1, `math` domain errors, and `liability_cycle_mths` 0.
- Checks that cannot fail on finite inputs:
  - `check_waiver_split`: `pols_if` is the sum it checks, and the residual is exactly 0 at
    every count to 1e10.
  - `check_refund_grid` compares `refund_ratio` with the same interpolation, not with the
    published figures. The 10-year node moved from 0.737 to 0.9 projects
    `refund_ratio(120) = 0.9` with every check True; the S tests hold the published values.
  - `check_equiv_premium` is an identity of its own division, failing only where no premium
    unit remains.
  - Five checks' residual floors lose a NaN (above).
  - The roll-forward and exit-total tolerances are absolute and fail from 1e8 policies.
- Two of S's choices move numbers. Both follow from the void refunding the *scheduled*
  premium.
  - On point 10, under the 5 % discount, ₩267.28 is refunded against ₩253.91 collected
    (+5.26 %).
  - On every 태아 point with the 계약자 waiver, the waived strand's voids are refunded
    premiums never paid (point 1's strand is 0.00035 at birth).
  - Both are kept in both models and recorded (§9 item 8): point 10's `claims_void` is an
    S output a T1 twin pins.
- Also kept, as [std] choices, not defects: `mort_be_factor` is not applied to the 계약자;
  the 계약자 ages at the child's anniversaries; and the ledgers ignore that a child waived
  for cancer has paid its cancer line.

*Names:* none.
- The search covered every column of the seven CSVs, case-insensitively and NFKC-folded, for
  163 terms:
  - 94 drawn by hand from `sources.md`: the twelve carriers in Hangul and Latin, with brands,
    abbreviations and URL host labels (`hanalife`, `metlife`, `samsungfire`, `nhlife`,
    `kebhana`, `casenote`); the product names and form codes (내Mom같은, 굿앤굿, 금쪽같은,
    let:play, 도담도담, 아이맘헤아림, 하나1Q, 드림, 우리아이지킴이, `Hi2607`, `Hi2204`,
    `2404.17`, `mykids_zero`);
  - 85 drawn by `names_search.py`'s rule;
  - 11 document numbers.
- The only hits are 28 of `국민`, a former bank brand, inside 국민건강보험, a public body:
  false hits.
- `provenance` cites sources by key and says "one carrier" where it needs to.

*S tests:* with a `model_point_table_sec.csv` beside the model, on a scratch copy, three tests
fail:
- `test_child_kr.py::test_inputs_live_beside_the_model`, which pins the exact set of seven
  CSVs (line 2173);
- the conventions' `test_every_csv_beside_the_model_is_actually_read[Child_KR_S]`, which
  reads S's References alone;
- `test_every_assumption_csv_carries_provenance[Child_KR_S]`, which exempts
  `model_point_table.csv` alone.

The citation-tag test skips a file without the column. `edited_model` and
`test_round_trip_is_stable` copy every `*.csv` into `tmp_path`, which does no harm, and
`test_an_input_can_be_swapped_without_touching_a_formula` writes its `half_incidence.csv`
there, not beside the shipped model. With no companion, the SEC table is the only generated
file. Its first column is `point_id`, so KR5's exemption covers it. An SEC registry entry
fails the `_S`-suffix test and, at EC, the `point_id` test until KR5's port.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3,
on scratch copies of `products/child/` under `proto/child/`. Nothing under the repository was
written. The load ran from 0.7 at S's sweep to 9 beside other analyses. Each figure is from
`timed.py` (elapsed and peak RSS) or `time.perf_counter`. The scripts are in `proto/child/`:
`s_run.py`, `make_var.py` (the variants), `depth.py`, `build_proto.py` with `sec_cells.py`
(the prototype), `splice.py`, `drop.py`, `k14.py`, `counts.py`, `sums.py`, `before_issue.py`,
`rules_probe.py`, `proto_depth.py`, `xmatters.py`, `defects.py` and `names.py`.
- **S's run.** A read takes 0.26 s. The ten points through the three reports and the 13
  checks take 19.8 s: 10,630 rows, every check True, no NaN, every frame starting at `t = 0`.
  - The sweep caches 1,065,535 values, 36,174 (point 9) to 132,275 (point 6) a point; its
    peak is 1,593 MiB, load 0.7.
  - Frames: 1,201, 1,141, 1,141, 1,201, 1,201, 1,321, 1,021, 841, 361 and 1,201 rows on
    points 1 to 10.
  - On the scratch copy `test_child_kr.py` passes 139 in 8.0 s (11.6 s wall, 665 MiB). The
    conventions' `Child_KR_S` cases pass 29 and skip 1 in 20.0 s (24.5 s wall, 1,703 MiB).
- **Cold depths,** by modelx's stack trace, each on a model just read, `T = proj_len() − 1`:

  | Head | S | The prototype |
  |---|---|---|
  | `net_cf(T)`, shipped points | `T + 7` (points 8, 10) to `T + 10`: 1,210 on point 1, 1,330 on point 6 | — |
  | `net_cf(T)`, longest cover (101, 1,321 months) | 1,330 | 1,330 issued now or 120 months on; 727 in force at 600 |
  | `pols_pay(T)`, `pols_waived(T)` | `T + 8` | `+ 8` (`+ 7` in force at 600) |
  | `pols_if(T)` | `T + 9` | — |
  | `frac_open(T, cancer)` | `T + 5` | `+ 4` at `T − 1` |
  | `check_pols_roll_fwd_resid(T)` | `T + 10` | `+ 10` |
  | `premiums(m − 1)` | `m + 8` | — |
  | `surr_chg_cap_pp()` | 10 to 13 | — |
  | `result_cf()`, every check, `epv_outgo_pp()`, cold and ascending | 11, 13 to 16, 13 to 18 | — |

- **Restatement.** Both passes at inflation 0, the opening columns read with
  `float_precision='round_trip'`.
  - *Shipped References:* S's ten points and variants 101–108, 794 rows (18 twins, 722
    derived, 54 future rows issued 1, 13 and 120 months on), 54,538,720 values: every
    `result_cf`, `result_pols` and `result_val` column, 46 state cells (both strands, the
    waiver entry, `BEF_LAPSE`, `AFT_DECR`, the rates, the four ledgers, the four covers, the
    seven benefits, the eleven claim kinds and their total) and the ten per-`t` residuals.
    Every one is bit for bit. The 12 scalar checks are True on every in-force row and twin;
    on every future row `check_surr_chg_cap` alone fails, before issue. 3,249 s, peak 491 MiB,
    load 7.6 to 5.8.
  - *The cap's formula limb binding* (`surr_chg_cap_months` 100): 13 points (1–10, 101, 104,
    105) at 21 months from 1 to 240, 299 rows and 26,558,250 values, bit for bit, the same
    check failing on the 13 future rows alone. 1,324 s, 489 MiB.
  - *pandas' default parser* in place of round-trip, points 1, 4, 6 and 10 at ten months: 48
    rows, worst 7.0e-13 on `pols_waived` (point 6 at 5, `t = 0`) and 1.6e-15 elsewhere.
    148 s.
- **Each state dropped,** over the rest of the frame, against the full row (which is S):

  | Dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived strand folded into the paying one | 1 | 3 / 60 / 120 / 239 | premiums and lapses +0.021 / +0.609 / +1.468 / +4.522 %; deaths −0.021 / −0.423 / −0.873 / −2.477 %; `pols_if` up to 0.03 / 0.61 / 1.30 / 3.75 % off |
  | | 5 / 6 / 3 / 10 | 239 / 120 / 120 / 300 | premiums +5.444 / +0.660 / +0.182 / +0.668 % |
  | waived strand restarted at 0 | 1 | 60 / 239 / 600 | diagnoses −0.96 / −6.28 / −6.48 %; deaths −1.03 / −6.70 / −6.82 %; `net_cf` +1.03 / +5.42 / +5.99 % |
  | ledgers restarted at 1 | 1 | 120 / 360 / 600 / 900 | diagnoses +0.096 / +0.484 / +3.229 / +28.843 %; surgery +0.105 / +0.514 / +3.438 / +31.600 %; counts unmoved |
  | | 8 / 9 | 300 / 240 | diagnoses +4.422 / +0.276 % |
  | cap re-derived at 13 months' premium, the formula limb binding | 1 / 4 / 9 | 12–83 / 36 / 36 | deaths −0.002 % at most / −0.002 % / −0.459 %; nothing at 200 |

  Drop and K14 together took 106 s and 24 s, peak 360 and 537 MiB.
- **K14,** each column read from S on a scratch table of another vintage and projected on
  today's:
  - cancer ledger, incidence doubled, point 1 at 360: 0.98788 against 0.99392; remaining
    diagnoses −0.457 %, first month ₩418.36 against ₩420.18;
  - waived strand, `payer_disab_ratio` 1.0, point 1 at 200: 0.73532 / 0.03690 against
    0.74747 / 0.02415; premiums −1.625 %;
  - the cap, `hosp_cap_factor` 0.5 under the formula limb: point 8 at 24, ₩1,033,953.93
    against ₩1,156,135.75, its first month's death claim −7.0 %; point 1 at 36, ₩1,352,336.81
    against ₩1,575,064.09, its deaths ₩1.51 lower over the frame (the cap reaches point 1's
    account only in months 74–83); point 9 at 36, deaths −0.025 %.
- **T4,** on the prototype at shipped inflation, points 1 (at 0, 3 and 120), 6 (300) and 10
  (5):
  - × 2.5: every `result_cf` column within 4.4e-15 of 2.5 times, and `result_val` bit for bit.
  - × 1e8: `check_pols_roll_fwd` False on all five (2.5e-8), and `check_exit_total` False on
    three (2.1e-7).
  - × 1e10: both False on all five; `check_net_cf` True (0.5 against its 10); the split's
    residual exactly 0.
  - 113 s.
- **Claims:** over the 10,630 committed months, non-zero kinds number 0 in 10, 1 in 4, 2 in
  14, 7 in 840, 8 in 9,714 and 9 in 48. 37 s on Python 3.13.18.
- **Before issue,** S at `t = −1` and `−13` on points 1 and 2: no raise; 25 cells return a
  value that is not 0 on point 1. On a prototype row issued 13 months on, 50 cells hold keys
  before `t_entry()`, 51 on the graded point.
- **S's defects,** 49 malformed inputs and settings on one point each, beside the three
  shipped points as a baseline (`defects.py`), as *S's own defects met*.
- **Names:** 163 terms, 7 files, 28 false hits on `국민`.

#### For the orchestrator (not for the plan)

- **The analogue** is Endowment_JP_SEC for the two strands, the 계약자 as the second life and
  the count's timings per strand (JPLIB §6.4 and its M5 record). The ledgers take
  Medical_JP_SEC's form (§6.6), scalar history columns each with a K14 test.
  - *Departures from Endowment:* the 계약자's decrement moves every paying policy it reaches
    to the waived strand, ending none (Endowment's ends `1 − wv_frac`), and runs from the
    계약일, before the insured exists. The waived strand carries no lapse at all
    (Endowment's waived strand surrenders at `wv_lapse_mult`). There is no loan and no
    balance at two instants. The void is a fourth exit before birth, on both strands. The
    cap is a fixed-at-issue column.
  - *Departures from Medical/Cancer:* no waiting or reduction state, since both windows are
    the policy clock from the 계약일 and S never re-tests them. No pipeline. No cohort share.
- **A proposed SecSpec:**
  - `twin="Child_KR_S"`; `column_map` the default (`pols_if_init` to `policy_count`, after
    M0); `duration_of` the default.
  - `state`:
    - `policy_count`: `s.pols_pay(d)`;
    - `pols_waived_init`: `s.pols_waived(d)`;
    - `frac_open_<cause>_init`: `s.frac_open(d, cause)` for the four causes;
    - `surr_chg_cap_pp_init`: `s.surr_chg_cap_pp()`.

    `twin_state` none: twins and future rows hold blanks, read as 0, 1 and S's rule on new
    business. `companions` none.
  - `derived`, each with its reason:
    - (1, 3): in utero, the void and both streams at `t = 0`, the waived strand 0.00021 from
      the 계약자;
    - (1, 5): the birth month, the module's birth limb and first block month at `t = 0`,
      cover attaching;
    - (1, 17): the P코드 carve-out lifting at `t = 0`;
    - (1, 36): the 누수 gate at `t = 0..2`;
    - (1, 83): the surrender charge's last month, in the account;
    - (1, 240): 납입완료 at `t = 0`;
    - (1, 900): the ledgers draining, +28.8 % if dropped;
    - (1, 1020): the taper's first node;
    - (1, 1200): a one-row frame maturing at nil;
    - (4, 240): the 미지급형 cliff at `t = 0`;
    - (5, 264): the graded ladder's first step at `t = 0`, the 계약자 waiver on a point issued
      at 0;
    - (6, 14): `b = 3`, the module premium and block's last month, female, 110세;
    - (7, 2): the 면책 window's last month and the 감액 window open, issued at 15;
    - (8, 300): issued at 30, broad definitions, `flat` lapse, its ledgers +4.4 % if dropped;
    - (9, 359): the 30세만기 point's last month before maturity;
    - (10, 11): the discount's last month, `mort_be_factor` 1.1;
    - (10, 360): the 30년납 premium end.
  - `derived_refs`: `{(8, 24): {"surr_chg_cap_months": 100.0}}`. The formula limb binds and
    point 8's account reads the cap from month 22, so the cap history moves a number (−7.0 %
    in its first month at another vintage).
  - `future`:
    - (1, 13): the anchor issued 13 months on, off an anniversary, with its pre-birth months
      on the valuation clock;
    - (6, 120): the longest frame, 1,441 months, the stack's row.
  - `exempt`:
    - `result_pols`: it gains `pols_new_biz`;
    - if decision 1 drops them, `pv_factor`, `epv_outgo_pp`, `epv_prem_unit_pp`,
      `equiv_premium_mth_pp`, `check_equiv_premium_resid` and `check_equiv_premium`;
    - at EC, `mort_series` (a Series) and `inc_pivots` (a list), and `refund_build` and
      `refund_taper` unless re-keyed through `twin_arg_map`.
  - `c4_also`: each strand's count at every timing and the total; the claims at every kind
    and `ALL`; the four ledgers; and the seven benefits, every month.
- **M0 item 0 for this product:**
  1. `model_point_table.csv` gains `pols_if_init`, 1.0 on all ten points, which the
     `pols_if_init()` cell reads in place of its literal 1.0, every number bit for bit.
  2. No rate cap to put bound second: S caps nothing. The five `max(0.0, ·)` floors keep S's
     order, as jplib's M0 kept its floors.
  3. `test_child_kr.py::test_inputs_live_beside_the_model` moves to the subset form.
  4. No name to rename.
- **Decisions, each with a recommendation:**
  1. *The pricing diagnostics* (`pv_factor`, the two EPVs, `equiv_premium_mth_pp`,
     `check_equiv_premium`) are an at-issue calculation that no projection cell reads.
     - Kept unchanged on the valuation clock, they discount from the valuation date; a
       future row reads its premium term short; and an in-force row past 납입완료 fails
       `check_equiv_premium`, its premium units 0.
     - *Recommended:* drop them at E with T1's exemption, as `ULSG_US_SEC` dropped its
       funding-premium solve. S's tests keep their goldens.
     - *Alternative:* keep them for new business, discounted from `t_entry()`, and refused
       by name in force, with the check vacuous there.
  2. *The cap as history:* `surr_chg_cap_pp_init`, required on every row in force.
     *Recommended.* The alternative is to require it only where `d < surr_chg_period()`, or
     to derive it at the shipped 13-month limb, refusing a formula-binding Reference on an
     in-force row.
  3. *The 2026 discount window.*
     - *Recommended:* keep S's window, the first `prem_discount_mths` policy months.
       `model-sec.md` says that a contract qualifying after issue needs a start month S does
       not have.
     - A `prem_discount_start_mth` column would change S's definition, which T2 cannot see.
  4. *The account:* no column. It is S's closed form on today's published grid, and S has
     no crediting recursion. `model-sec.md` says that an extract's 계약자적립액 is not read.
     *Recommended.*
  5. *Four ledger columns, not a `(point_id, cause)` companion.* *Recommended.*
  6. *A wholly waived point is accepted* (`policy_count` 0). *Recommended,* as Endowment.
  7. *The void refund* overstates under the discount and on the waived strand. It is kept in
     both models and recorded. *Recommended* (§9 item 8).
  8. *SEC refuses points the contract does not issue:* a 면책기간 below 보험나이 15 or on a
     태아 point, `b` outside 1–6 on a 태아 point, and the issue-age, term and payment-term
     menus. *Recommended* (§9 item 7).
  9. *The stack:* measure at C before anything else. Block by policy year only past 320 KiB.
     *Recommended.*
  10. *J6:* the full grid's rows are long, 1.4 to 2.5 CPU-seconds a row here.
      - The default core should be about 60 to 80 rows chosen by the core-reach test: the
        variants, the foetal months, `m ± 1`, the charge's end and the terminal row. A
        five-minute default run holds about that many.
      - The full grid's 722 shipped-reference rows take about an hour on this machine.
- **Unexplained in S:**
  - why `waiting_mths` is read raw on a 태아 point when `reduction_mths` is disapplied;
  - why `mort_be_factor` does not reach the 계약자;
  - why the void refunds the undiscounted premium;
  - why `check_refund_grid` compares with itself;
  - three 공시이율 References that no cell reads.
