### 6.5 Cancer (암보험) — `Cancer_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, `t = 0` the 보험계약일 (*boheom gyeyagil*, contract
date), `age(t) = x + t // 12` on 만나이 (*man nai*, age last birthday), and
`proj_len() = 12 × (expiry_age − x) + 1`, whose last row, `t = proj_len() − 1`, is the 100세
계약해당일 (the contract anniversary at 100): cover has ended, `pols_maturity` takes the lives
left and no cash flow moves. Frames run 421 to 1,021 rows on the ten shipped points (721 on the
anchor), and point 5, issued at 15, already has the longest cover the contract admits, 1,021
rows. All ten are new business, projected from issue. S has no in-force mechanism: no duration
column, no `proj_start()`, `pols_if_init()` returns `1.0 − void_prob()` from no column, every
recursion is based at `t <= 0`, and the two diagnosed states' select-duration buckets graduate
by look-backs that read the diagnosis history up to 61 months before the month asked. The one
restatement S admits, a new point at the attained age with the payment term remaining, drops
the diagnosed lives (0.10 % of point 1 at month 12, 0.67 % at 60, 1.68 % at 120, 4.93 % at 228),
re-runs the 면책기간 (*myeonchaekgigan*, the 90-day waiting period), the 감액기간
(*gamaekgigan*, reduced-benefit period) and the lapse curve from its first year, and charges the
₩624,000 of acquisition and initial commission again: per policy in force, claims over the
remaining frame run 5.2 to 18.2 % low, premiums 2.7 to 7.4 % low to month 120, and `pols_if`
0.9 to 4.3 % low twelve months on (*Measurements*). A paid-up policy cannot be written at all
(`pay_term_y = 0` is 전기납, payment for the whole term), nor anyone past 65.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`, before any month-`d` event. `W` below is `tier_wait_months("general")`, 3 on
nine points and 0 on the 갱신형 point 3.
- `pols_healthy_init` (a): the share of the count in force never diagnosed with an invasive
  cancer, S's `pols_healthy(d) / pols_if(d)`; 1 on new business and while `d ≤ W`.
- **The diagnosed cohorts, the crux** (c). Each diagnosed state — 특정소액암 (*teukjeong
  soaegam*, the minor-site tier, still paying and able to lapse) and 일반암 / 고액암 (*ilbanam*
  / *gohaegam*, the general and high-cost tiers, premium waived) — is six select-duration
  buckets, and S moves lives between them by a **delay keyed to the diagnosis month**:
  `waived_grad(t, 1)` carries the entrants of month `t − 13` forward on bucket 1's survival, and
  `waived_grad(t, k) = waived_grad(t − 12, k − 1) × Π s_w(u, k)` hands each later bucket the
  previous one's graduates twelve months on (`minor_grad` likewise, on `surv_minor`). A cohort
  diagnosed in month `s` is exposed to bucket 1 in its entry month, sits in bucket `k`'s stock
  from `s + 12(k − 1) + 1` to `s + 12k`, and graduates at `s + 12k + 1`, the ultimate taking it
  at `s + 61`. So at the valuation instant each of buckets 1 to 5 holds twelve vintages that
  leave on twelve different months, which no bucket total can say. The companion is
  `diag_cohorts_sec.csv`, keyed `(point_id, lag)`, lag 1 to 60 the months since a cohort's
  diagnosis, two columns, `pols_waived_init` and `pols_minor_init`: each the cohort carried to
  the instant on its own buckets' survival (S's `diag_*(d − lag)` or `*_grad(e, k − 1)`, times
  `Π s(u, k)` from the month `e` it entered its bucket), over S's `pols_if(d)`. The cohort at
  lag `ℓ` is in bucket `k = ⌈ℓ / 12⌉` and graduates at `t = 12k + 1 − ℓ`. Its length, 60, is
  five select years of twelve months, and S's formulas decide it (`range(1, 7)`, `k <= 5`,
  `t − 13`, `t − 12`, and the survival and care tables' `dur_year` 1 to 6, the sixth the
  ultimate); no Reference or column moves it. A point holds lags 1 to `min(60, d − W)`, since
  nothing is diagnosed inside the 면책기간: the vector fills over the first `W + 60` months, 63
  as shipped, 60 on point 3. A graduation at the valuation instant is in the opening state (S's
  `pols_*_dur(d, ·)` already holds `*_grad(d, ·)`), so SEC's graduation flows are 0 at `t = 0`
  on a point in force and T2 compares them from `t = 1`, as jplib's `unlock` (§6.7, *Record —
  M11*).
- `pols_waived_ult_init`, `pols_minor_ult_init` (a): each state's ultimate bucket, lags 61 and
  beyond together, S's `pols_*_dur(d, 6) / pols_if(d)`; 0 before `d = W + 61`. The healthy
  share, both companion columns and both ultimates sum to 1 (`Data` holds them to a
  `state_sum_tol`, as jplib's three shares).
- `similar_avail_init` (a): Z, the per-policy probability that the once-only 유사암 (*yusaam*,
  the "cancer-like" reduced tier: thyroid, other skin, colorectal intramucosal, in situ and
  borderline) benefit is unused, S's `similar_avail(d)`. `similar_used`, which only
  `check_similar_ledger` reads, is based at `1 − similar_avail_init()` and T2 compares its
  increments (S's own two part by 5.3e-16 at month 240 of point 1).
- `av_pp_init` (a): the 계약자적립액 (*gyeyakja jeongnipaek*, the policyholder's account) per
  policy in force, S's `av_pp(d)`: paid on death, and less the 해약공제액 (surrender charge) the
  base of the surrender value; floored at 0, which binds on the anchor from month 447.
- `premium_factor_init` (b): on the 10년 갱신형 (*gaengsinhyeong*, ten-year renewable) flag, the
  repricing the renewals before the valuation instant have given, S's `premium_factor(d − 1)`;
  a renewal at `d` is month 0's event at the valuation date's `renew_reprice_rate`. S
  recomputes `(1 + ρ)^(t // 120)` from a flat Reference, and returns 1 whenever ρ is 0, so a
  cell that copies S's short-circuit drops the history at today's shipped ρ of 0: the K14 test
  reads S at ρ 0.05 and projects at 0 (*Measurements*: premiums 9.3 % low without the column).

Every column is history S recomputes from today's tables and References — the incidence grid,
the tier shares, the survival, care and lapse tables, `prem_int_rate`, ρ — so each takes a K14
test reading S under References of its own and asserting the column by value: at month 240 of
point 1, S under an incidence loading of 1.3 gives a healthy share of 0.929465 where today's
gives 0.945379, Z 0.971242 against 0.977805 and an account of ₩7,067,199 against ₩8,157,074;
under `prem_int_rate` 0.04 an account of ₩9,774,690. Projected at today's References from the
history, `net_cf` over the frame moves 3.9 % and 4.8 % (*Measurements*).

(d), derivable, no column: `similar_used`; `treat_cum_pp(t)` and `treat_avail(k)`, pure
functions of the months since a diagnosis; the void adjustment, made at issue and so in an
in-force count (`void_prob()` becomes new business's, read at the issue age); acquisition
(₩300,000) and the initial commission (0.6 × 12P), with no clawback; the 면책기간, the
감액기간, the 납입기간 (payment period) end, the 해약공제기간 (surrender-charge period, 84 months)
and the 미지급형 (*mijigeuphyeong*, no surrender value while paying) cliff, all on the policy
clock; inflation on the valuation clock. S has no selective lapse, so nothing reads a share of
the issued cohort: no `lapse_cum`, no `cohort_frac`. With these columns alone a scratch
prototype reproduced S from every restated month, and each state dropped still passes all ten
of S's checks (*Measurements*).

*E — rebase* (R1a): 44 sites in 36 cells, besides `range(proj_len())` in nine checks,
`range(proj_len() − 1)` in `check_cancer_roll_fwd` and the two reports, which stand:
- *Frame* (11), S's frame from issue: `proj_len()`; `pay_months()`'s `proj_len() − 1` on
  전기납, which must become the cover from issue, `end_mth() − 1`, or an in-force 전기납 point
  stops paying early, and `surr_chg_months()` and `lapse_rate`'s `n` read it too; the
  `proj_len() − 1` tests in `in_force`, `cover`, `cover_similar`, `pols_death`, `pols_lapse`
  and `pols_maturity`; the `t >= proj_len()` bounds in `pols_healthy`, `pols_waived_dur` and
  `pols_minor_dur`.
- *Clock* (12): `age` and `policy_year` on `t // 12`; `cover`'s and `cover_similar`'s
  `W_j <= t`; `reduction_factor`'s `t < reduction_months()`; `premium_factor`'s
  `t // renewal_months`; `prem_payable`'s and `cv_pp`'s `t < pay_months()`;
  `surr_chg_pp`'s `1 − t / n`; the renewal commission's `t >= comm_renewal_start`;
  `check_waiting_period_resid`'s `t >= W` and `check_cv_floor_resid`'s `t < pay_months()`.
- *Bases* (6) at `t <= 0`: `pols_healthy`, `pols_waived_dur`, `pols_minor_dur`,
  `similar_avail`, `similar_used`, `av_pp`.
- *Look-backs floored at issue* (5): `waived_grad`'s and `minor_grad`'s `s < 0`, at `t − 13`
  for bucket 1 and `t − 12` after it, and `check_canc_dur_ledger_resid`'s
  `range(t − 1, max(t − 13, −1), −1)`; each reads the companion below `t_entry()`.
- *Issue-month reads* (4): `void_prob()`'s `inc_rate(0)`; `pols_if_init()`; acquisition at
  `t == 0` in `expenses` and the initial commission in `commissions`, onto `pols_new_biz(t)`.
- *Next month's new business* (2): `pols_if_at(t, "AFT_DECR")` and
  `check_pols_roll_fwd_resid` read `pols_if(t + 1)`, onto `pols_if_at(t + 1, BEF_NB)`.
- *Tolerances scaled by S's one issued policy* (3): `check_pols_roll_fwd`,
  `check_cancer_roll_fwd` and `check_canc_dur_ledger` read `pols_if_init()`, onto
  `policy_count()`.
- *Valuation clock* (1): `inflation_factor`'s `t // 12`, kept on `t` (D7).

`treat_cum_pp(t)` is no site: its `t` is the months since a diagnosis at month 0, a function of
the care table alone, which `check_treat_ledger` reads over `range(proj_len())`; the rules test
admits it by name. Before issue `mort_rate` raises (`KeyError` below the table's age 15, on a
point issued at 15), while `lapse_rate` extrapolates without a word (policy year 0 gives 5.63 %
on the anchor's curve) and `inc_rate` and `tier_share` clamp: all are guarded by
`is_active(t)`.

*E — inputs, counts and caps.* Expense inflation moves onto `t`; nothing else is on the
valuation clock. There is no interest, FX or index path (`prem_int_rate` is a flat Reference),
mortality and incidence read the attained age with no improvement or trend, the survival and
care tables the months since diagnosis, lapse the policy year and the payment term, and the
waiting, reduction, payment, surrender-charge and renewal events the policy clock. `pols_if` =
healthy + both diagnosed states is the row weight (D5); new business enters healthy at
`pols_new_biz(t) × (1 − void_prob())` on an empty book, so `BEF_NB` is exact; S's `BEF_DECR`,
`BEF_LAPSE` (each state and bucket on its own basis) and `AFT_DECR` stay. Acquisition and the
initial commission go on `pols_new_biz(t)`, unscaled by the void adjustment as in S, so T1
holds with `void_adjust` on; renewal commission from `duration_mth ≥ 12`.

Caps and floors written bound first: one cap, `mort_rate`'s `min(1.0, mort_be_factor × q)`
(line 657), which binds on no shipped point (the largest annual rate read in cover is 0.305,
male at 99; 0.332 at 100 is read by the report alone) and binds from `mort_be_factor` 3.28 on
male points at 99; M0 puts it bound second. The floors, which M0 leaves in S's order by
precedent: `av_pp`'s `max(0.0, ·)` (1718), binding on the anchor from 447 and losing a NaN
account; `surr_chg_pp`'s `max(0.0, 1 − t / n)` (1783), binding from month 84; and the residual
floors of `check_treat_ledger_resid` (1925), `check_tier_shares_resid` (1946, 1947),
`check_cv_floor_resid` (1987, two) and `check_hosp_cap_resid` (2034), each of which loses a NaN
and which SEC writes value first. Each of the nine, flipped, is S bit for bit on every shipped
point (*Measurements*). Three mins put a Reference second and so lose a NaN bound:
`surr_chg_months()`'s `min(·, surr_chg_period_y)`, `surr_chg_cap_pp()`'s
`min(formula, surr_chg_cap_months × P)` and `claims(t, "HOSP")`'s `min(days, hosp_day_cap())`;
SEC refuses each bound when not finite. Uncapped, and past their range without a word: the
incidence, `inc / 12` split as `inc × (1 − m) / 12` and its three siblings (an incidence loading
of 500 takes the monthly invasive rate past 1 from age 76 and the healthy count below 0 a month
later, every check True); the 유사암 ledger's draw, which takes Z below 0 once `inc × z > 12`;
the diagnosed lapse `w × lapse_canc_factor` on the no-waiver design, past 1 once the factor
passes 255.3 (300 takes `pols_waived` to −3.8e-5, every check True); a negative mortality or
loading. An excess hazard below 0 grows the diagnosed lives (−0.5 in bucket 1 gives a survival
of 1.042 a month), and only rounding fails `check_canc_dur_ledger`, from month 483 of point 1.
The lapse table past 1 goes complex (`TypeError` in `risk_prem_pp`'s comparison). SEC caps
none of them: it refuses what would carry one past its range, by a bound stated on the
References and the tables in each cell's own order (§4, *Decided at the review of M11*). One
flag is read truthily: `void_adjust` (`if not void_adjust`), which reads NaN and the text
`"False"` as on.
The model point's four module flags are read with `int()`: a blank raises an unnamed
`ValueError`, 0.5 reads 0, and 2 or −1 are taken as they are (`diag_module` 2 doubles every
diagnosis claim). No share of the issued cohort is read anywhere.

*Splice months:* 1 to 4 (inside the 면책기간; cover attaches at 3; the first stock at 4); 11
to 13 (the 감액기간's end, the anniversary, renewal commission); 15 to 17 (the thirteen-month
delay: the first graduation, of the month-3 cohort, at 16); 23 to 25 (the 24-month 감액기간 of
points 4 and 10); 27 to 29 and 52 (buckets 3 and 5 first entered); 62 to 65 (the companion
full at `W + 60` = 63, the ultimate opened at 64; 60 to 62 on point 3); 83 to 85 (the
surrender charge run off); 119 to 121 (point 6's 10년납 end; point 3's first renewal); 239 to
241 (the 20년납 end: premiums stop, lapse steps from 0.1 % to 0.8 %, the 미지급형 value jumps
from nil to half the 표준형); 359 to 361 (point 10's 30년납 end); 446 to 448 (the anchor's
account exhausted at 447); and the last two rows of each frame, the expiry row among them. Every
point reaches the months not named for one. Variants: the mortality cap, which no shipped
input reaches, under `mort_be_factor` 3.5 on male points (707 to 709 on point 1: the cap binds
at 708, every life dies, and later rows hold nobody, which S's checks accept); the 갱신형
repricing at ρ 0.05 on point 3 (119 to 121, 239 to 241, 245); the diagnosed lapse loading on
point 9; and `void_adjust` and the incidence loading on the twins. No column variant is needed:
the shipped points reach every branch the menu admits but `lapse_rate`'s `max(·, 2)`, which only
a one-year payment term, off the menu, reaches.

*C:*
- *Arrays:* mortality `[sex, age]` over the contract's ages, 15 to 100, a table lacking one
  refused (S reads `tbl.loc[sex()].index.max()` per call and clamps the age at it without a
  word); the incidence grid by its rows' positions, ten years apart from 0, and its log-linear
  interpolation formed in `Data` per `[sex, age]` with `math`, S's `exp(...)` before
  `inc_be_factor`, which `Projection` then multiplies in S's order; the three tier shares per
  `[sex, age]`, linear between the anchors 20, 40, 60 and 80 and clamped outside them, in
  `Data`; `exp(−μ / 12)` per `[sex, tier, k]` and `treat_avail(k)` per `k`, each with `math`
  in `Data`; the care table's five columns and the survival table by `k`, 1 to 6, padded at 0;
  the tier table by a tier code; the lapse table's three segments as scalars; the companion
  `[idx, lag]`, 61 wide, a column a state.
- *Decodes:* `sex` to its row; `chassis`, `waiver_trigger` and `cv_form` to flags; the four
  module flags to int64, refusing a blank or a value but 0 and 1; `pay_term_y` to the payment
  months on the cover from issue. `policy_id` stays a label.
- *Codes:* timings `BEF_NB` 0 to `AFT_DECR` 3; kinds `DIAG_GEN` 0 to `MATURITY` 9, and `ALL`
  10 for S's `claims(t)`; and two families S spells in lower case, the tier of
  `excess_hazard(tier, k)`, `benefit_ratio(tier)` and `tier_wait_months(tier)` and the column
  of `tier_share(col, t)`. `codes` maps only all-capital names, so the spec's `twin_arg_map`
  maps `"general"` to `GENERAL` and `"minor_share"` to `MINOR_SHARE`, as it maps `None` to
  `ALL`.
- *Sums:* four totals S forms with Python's `sum`, each a compensated loop at C, held to S by
  `float.hex`: the claims' ten kinds, up to nine non-zero in a month (2,988 of the 7,030
  committed months), where a left-to-right total parts from S's in 2,506; `risk_prem_pp`'s seven
  kinds, in 2,442; `pols_waived`'s six buckets, more than two non-zero in 6,753, in 1,249; and
  `pols_minor`'s, in 1,195. A Neumaier loop matches S's `sum` in every month of all four.
  `check_net_cf_resid` adds the report's numpy row, left to right on every Python (no month
  parts), and is rewritten on the cells.
- *Python in projection cells:* per-call pandas reads in `mort_rate`, `excess_hazard`,
  `lapse_rate`, `inc_rate`, `tier_share`, `tier_wait_months`, `treat_avail`, `treat_cum_pp`,
  `benefit_ratio`, `claims`, `claim_expenses` and `check_hosp_cap_resid`; `math.exp` and
  `math.log` in `inc_rate`, `mort_rate_waived_mth`, `mort_rate_minor_mth` and `treat_avail`;
  generators in `claims(t, None)`, `pols_waived`, `pols_minor`, `risk_prem_pp`, `inc_rate`,
  `tier_share` and `check_hosp_cap_resid`; `claims(t, kind=None)`; text parameters in `claims`,
  `pols_if_at`, `tier_share`, `excess_hazard`, `tier_wait_months` and `benefit_ratio`;
  `check_net_cf_resid` reading the report `result_cf()` (R17); five string accessors. No
  `round`, float parameter or uncached cell. Never reached by S's sweep: `pols_if_at`,
  `policy_id` and `prem_int_rate_used`.
- *Caches and bounds:* `t` 0..1,142 (1,021 + 120 + 2); the `(t, k)`, `(t, timing)` and
  `(t, kind)` caches one inner width, the kinds' 11, `k` running 1 to 6; `tier_share`'s
  `(col, t)` 3 × 1,143; `k` 7, `lag` 61, the tier 4. S enforces the issue age, 15 to 65, and its
  four text codes, and nothing else: SEC refuses an issue age that is not whole (S reads 40.5 as
  40), an `expiry_age` other than 100 (S projects 110 on tables clamped at 100, an expiry at the
  issue age as a one-row frame charging the ₩624,000 of outset strain, and one before it as an
  empty frame, each with its checks True), a payment term off the menu (0, 10, 20, 30; S takes
  −5, 1 and 90), a 면책기간 off {0, 3}, a 감액기간 off {0, 12, 24}, a `similar_ratio` outside 0
  to 1, a module flag but 0 or 1, and a sum assured or premium of 0 or less. `renewal_months`,
  `comm_renewal_start`, `surr_chg_period_y` and `hosp_day_cap_days`, ints in S, ship as floats
  refused when not whole (S takes 60.5 and 12.5); `void_adjust` ships as 0.0; `Data` refuses a
  `future_horizon_mth` that is not whole.
- *The stack.* S's diagnosed chains run **two cells a month** (`pols_*_dur(t, k)` →
  `pols_*_exp(t − 1, k)` → `pols_*_dur(t − 1, k)`), so its cold `net_cf` runs `2T + 10`, 2,050
  at the longest cover; the prototype written one cell a month runs `T + 10`, and `T + 12` on
  the no-waiver design, so the longest frame SEC admits, 1,141 months (issued at 15, 120 months
  on), should run about 1,152 levels. At the precedent's 240 bytes a level that is about 270
  KiB, 3.8 times inside the 1 MiB asserted, and inside the 320 KiB at which jplib let a C step
  land before a dispatched run: nothing is blocked by policy year. The graduations' look-back
  runs five cells deep (`*_grad(t, 5)` to `*_grad(t − 48, 1)`), each with a loop of 12 or 13
  months, and adds no depth by month.

*S's own defects met:* `Data` validates nothing. Of 78 malformed or off-menu inputs on one
point each, 41 projected with all ten checks True (27 moving the point's numbers, 14 moving
none: a NaN lost, or a cell no formula reads), 26 failed a check, and 11 raised, two of them by
S's own name (the issue age and the chassis). Bound-first caps and floors lose a NaN without a
word: a NaN or infinite `mort_be_factor`, or a blank mortality rate, is certain death (Σ
`net_cf` −₩581,687 against −₩7,466,785; a blank q(50) −₩499,819); a NaN `prem_int_rate` floors
the account at 0 throughout (−₩5,992,611), as does an allocation loading past 1; a NaN
`hosp_day_cap_days`, `surr_chg_period_y` or `surr_chg_cap_months` is lost and moves nothing. A
blank or text `void_adjust` reads as on. Silent too: an incidence loading of 500 and a
diagnosed lapse factor of 300 (counts below 0), a negative mortality factor or rate, a negative
premium or 유사암 ratio, `diag_module` 2 (−₩14,525,515), a mortality table cut at 90 (ages 91
to 100 read q(90)), and every out-of-menu term the bounds list names. Loud but unnamed: a lapse
rate past 1 or a `prem_int_rate` below −1 (complex, `TypeError`), a zero or negative incidence
grid rate (`math domain error`), a first-year lapse rate of 0, `renewal_months` 0 on a repriced
갱신형 point and `sa_ref` 0 (`ZeroDivisionError`), and a blank module flag (`cannot convert
float NaN to integer`). The checks hold S's wiring, not its inputs: the partition limb of
`check_tier_shares` is an identity of S's own formulas (`i_g + i_m ≡ inc / 12` for any `m`),
`check_pols_roll_fwd`, `check_cancer_roll_fwd` and `check_similar_ledger` close by construction
for any rate, and every opening state dropped passes all ten. `check_net_cf` scales its
tolerance by the sum assured, not the count: its residual over its tolerance is 0.0076 at a
million policies, 0.098 at ten million, 0.98 at 1.3 × 10⁸, and 1.56 at 2 × 10⁸, where it fails
on point 6. Parts of `tier_table.csv` are read by no cell: the `waives_premium` column (the
waiver is wired to 일반암 and 고액암 through `pols_payer`), the high and minor rows'
`wait_months` and the similar row's `benefit_ratio` (the model point's `similar_ratio` is read
instead). No defect moves a number S's goldens pin: each is a state S should never reach,
refused in SEC alone (§9 item 7).

*Names:* none. Every column of the eight CSVs, case-insensitive after NFKC, for 116 strings:
the seven carriers [S1]–[S11] cite and the other firms the citations name (three news outlets,
a portal, three mirrors and an insurer of the cross-product register), by legal name,
brand, English name and short form; their products and options (태평삼대, e암보험, e시그니처암보험,
e암치료비보험, 첫날부터라이나암보험, 퍼펙트케어암보험, 소문난NEW암보험, the robot-surgery brand and three drug
brands the docstrings name); file codes, editions and URL host labels. `provenance` names only
public bodies.

*S tests:* `test_inputs_live_beside_the_model_and_carry_their_provenance` (line 2388) pins the
exact set of eight CSVs and fails once the SEC table and the companion sit beside the model;
its loop over every CSV of the folder also asks each to be UTF-8 without a BOM, which the
generator's files must be. `test_an_input_can_be_swapped_without_touching_formulas` (2420)
writes `incidence_table_doubled.csv` beside the shipped model. In the conventions,
`test_every_csv_beside_the_model_is_actually_read` and
`test_every_assumption_csv_carries_provenance` fail `Cancer_KR_S` with the two SEC files beside
it (KR5's port and exemption, the companion's first column `point_id`), and, registered,
`Cancer_KR_SEC` fails the `_S` suffix test, the `point_id` parameter test at EC and the
read-once test without an `INPUT_FILES` entry. `test_round_trip_is_stable` copies every CSV of
the folder, which does no harm.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3,
on scratch copies of `products/cancer/` (nothing under `lifelib/` was written), one heavy
process at a time. Other analyses ran beside these: the 1-minute load was 1.0 for S's sweep
and 4.5 to 9.3 for everything after it, so times are long; each peak is `wait4`'s.
- *S's run.* A read takes 0.22 s. The ten points through `result_cf()` (19 columns),
  `result_pols()` (19) and the ten checks take 31.38 s (42.8 s wall, peak 1,793 MiB, the ten
  points' caches held together): 7,030 rows, every check True, 998,606 cache entries, 59,817
  to 145,017 a point. Frames 721, 721, 721, 841, 1,021, 421, 541, 661, 601 and 781 rows on
  points 1 to 10, each from `t = 0`, `pols_if_init()` 1.0: all new business. The S module, run
  on a scratch copy of krlib, 245 passed in 58.0 s (69.4 s wall, peak 1,815 MiB, load 6); the
  conventions for `Cancer_KR_S`, 29 passed and 1 skipped in 56.2 s.
- *Cold depths*, modelx's stack trace on a model just read, `T = proj_len() − 1`:

  | Call | Depth |
  |---|---|
  | `net_cf(T)`, composite designs | `2T + 10`: 1,450 on points 1 to 3, 2,050 at the longest cover (points 5, 101, 102: 1,021 months) |
  | `net_cf(T)`, no-waiver design | `2T + 11`: 1,211 on point 9, 2,051 at the longest cover (scratch 103, 104) |
  | `pols_healthy(T)` | `T + 6` |
  | `pols_*_dur(T, k)`, `pols_waived`, `pols_minor` | `2T + 4` to `2T + 7` |
  | `pols_if(T)`, `similar_used(T)`, `claims(T)`, the residuals | `2T + 4` to `2T + 9` |
  | `av_pp(T)`, `cv_pp(T)`, `claims(T, "DEATH")` | `T + 8` to `T + 10` |
  | `similar_avail(T)`, `treat_cum_pp(T)` | `T + 5`, `T + 1` |
  | `waived_grad(T, 5)`, `minor_grad(T, 5)` | 1,329 and 671 at `T` 720 (the healthy and diagnosed chains read at `T − 61`) |
  | prototype one cell a month, `net_cf(T)` | `T + 10` (composite), `T + 12` (no-waiver); the buckets `T + 5`, `T + 6`; `pols_if` and `similar_used` `T + 9`; `av_pp` and the cohort ledger's residual `T + 8` |

  The heads ran on points 1 and 103, the prototype on points 3, 5, 101 and 103. 78 s for the
  fourteen `net_cf` calls and 246 s for the 50 heads, peak 335 MiB; the prototype's 28 calls
  123 s, peak 317 MiB.
- *The prototype.* A scratch copy of S keeps the policy clock, keys `Projection` by
  `(point_id, d)` and bases its four recursions (the healthy count, Z, its use and the account)
  and twelve bucket chains at `d` on the opening state above, the shares times `pols_if(d)`,
  the repricing on its history, its graduation flows and the cohort ledger's residual reading
  the companion for cohorts diagnosed before `d`, and any read of a month before `d` raising
  or found by a scan of every cache. Every value every cell cached, at every key,
  was compared with S at the same key, and both reports row by row, from `d` to the frame's
  end; residuals absolutely, `similar_used` by its increments, everything else relatively with
  no floor:

  | References | Rows (twins) | Values | Largest difference | Time, peak |
  |---|---|---|---|---|
  | shipped | 92 (11) | 8,863,789 | 4.9e-13 (`net_cf`, point 7 at 64); residuals 5.8e-11 won | 788.6 s, 605 MiB |
  | void adjustment, ρ 0.05, diagnosed lapse 1.5, incidence 1.2, mortality 1.25 | 33 (8) | 3,146,811 | 2.4e-14 (`claims`, point 2 at 64); residuals 4.4e-11 won | 324.2 s, 605 MiB |
  | mortality 3.5 and the void adjustment (the cap binding at 99) | 13 (3) | 541,439 | 2.0e-15 | 90.8 s, 605 MiB |

  The rows: point 1 at 0 to 4, 11 to 13, 15 to 17, 27 to 29, 52, 62 to 65, 83 to 85, 239 to
  241, 446 to 448, 719 and 720; points 2 to 10 and scratch 103 at 3 to 12 months each, among
  the splice months above; under the second set point 3 at 0, 1, 119 to 121, 239 to 241, 245
  and 719, and points 1, 2, 5, 6, 9, 10 and 103 at 2 to 7 months each; under the third points
  1, 5 and 103 to their last row.
  Every twin matched bit for bit, every row closed all ten checks, no read fell before `d`, and
  each opening bucket, the companion's lags summed, matched S's `pols_*_dur(d, k)` to 3.6e-15.
  Sent through a CSV read back by pandas' default parser, five rows matched to 2.2e-12 (`av_pp`
  of point 9 at 240), the parser's, which the harness's writer avoids.
- *Each state dropped*, every check still True:

  | State dropped | Point, month | Effect over the remaining frame |
  |---|---|---|
  | the companion, its lives in the ultimate buckets | 1 at 64 | care claims to −84, −89 and −100 % a month; the account paid on death to +297 %; `net_cf` +0.02 %, to 6.8 % a month |
  | the companion, its lives as just diagnosed | 1 at 64 | care claims to +155, +207 and +266 % a month; `net_cf` −0.19 %, to 18 % a month |
  | the companion a month late (lag ℓ read as ℓ + 1) | 1 at 16; 1 at 64 | care claims to 4.5 to 7.0 % a month; `net_cf` to 0.28 % and 0.48 % a month |
  | the companion a month early | 1 at 16; 1 at 64 | `pols_minor` to 8.7 % and 2.5 % a month; care to 4.0 % |
  | the diagnosed lives (healthy share 1) | 1 at 64; 1 at 240 | premiums +0.59 % (at 64); 특정소액암 diagnoses +0.73 % and +5.8 %; `net_cf` to 8.0 % and 24 % a month |
  | the minor state folded into the waived | 1 at 64; 1 at 240; 9 at 64 | premiums −0.15 % (point 1 at 64); `pols_waived` +1.4 %, +11.6 % and +11.9 % |
  | Z (opened at 1) | 1 at 64; 1 at 240 | 유사암 claims +0.44 % and +2.27 % |
  | the account (opened at 0) | 1 at 64; 1 at 240; 9 at 64 | the account paid on death −63 %, −100 % and −69 %; `net_cf` +10.3 %, +9.7 % and +53.6 % |
  | the repricing (ρ 0.05, opened at 1) | 3 at 245 | premiums −9.30 %; `net_cf` +1.9 % |

  A companion a month late is refused by `Data`'s lag rule only while the vector fills (`d <
  W + 60`): at 16 it would hold lag 14 past `d − W` = 13. 26 rows, the undropped baseline
  among them, 196 s, peak 487 MiB.
- *History* (K14), the prototype at today's References opened from S read at its own:

  | S read under | Point, month | The column, from the history / from today's References | Σ `net_cf`, from the history / from today's, in won |
  |---|---|---|---|
  | incidence loading 1.3 | 1 at 64 | healthy 0.990558 / 0.992730; waived lags 0.007297 / 0.005617; Z 0.994371 / 0.995667; account ₩2,143,207 / ₩2,252,731 | −8,849,173 / −8,908,813 |
  | incidence loading 1.3 | 1 at 240 | healthy 0.929465 / 0.945379; waived ultimate 0.025578 / 0.019659; Z 0.971242 / 0.977805; account ₩7,067,199 / ₩8,157,074 | −11,427,786 / −11,869,802 |
  | `prem_int_rate` 0.04 | 1 at 240; 9 at 240 | account ₩9,774,690 / ₩8,157,074; ₩35,874,699 / ₩30,190,955 | −12,465,532 / −11,869,802; −34,460,523 / −28,805,545 |
  | ρ 0.05, the factor alone | 3 at 245 | 1.1025 / 1 | −11,323,518 / −11,127,793, today's premiums 9.297 % lower |
  | diagnosed lapse 3 | 9 at 120 | healthy 0.958571 / 0.956053; waived lags 0.012903 / 0.013472 | −21,109,485 / −21,112,756 |

  A prototype `premium_factor` copying S's `ρ == 0` short-circuit ignored the column: its first
  run of the ρ case gave premiums +0.000 %. 95 s, peak 397 MiB.
- *The restatement S admits*, point 1 as a new point at its attained age with the payment
  term remaining, per policy in force at `d`, in won:

  | d | diagnosed | S from issue | restated | restated, no outset strain | `pols_if` +12 | claims | premiums |
  |---|---|---|---|---|---|---|---|
  | 12 | 0.10 % | −7,683,086 | −7,684,406 | −7,060,406 | −0.86 % | −5.23 % | −2.68 % |
  | 60 | 0.67 % | −10,436,181 | −8,819,625 | −8,195,625 | −2.93 % | −15.56 % | −7.42 % |
  | 120 | 1.68 % | −13,080,867 | −10,653,096 | −10,029,096 | −3.93 % | −18.17 % | −6.66 % |
  | 228 | 4.93 % | −16,238,003 | −14,392,586 | −13,768,586 | −4.31 % | −13.22 % | +1.46 % |

  At 300 (age 65) the policy is paid up, which no S point can write. 36 s, peak 824 MiB.
- *Malformed inputs*, a model read for each case, one point each: 83 cases, three shipped
  baselines, two legitimate settings (the cap binding, the void adjustment on) and 78
  malformed or off-menu, of which 41 projected with every check True, 26 with some check
  failing and 11 raised (*S's own defects met*), 550.7 s, peak 317 MiB; and on their own, the
  eleven raises again for their messages, the incidence loading of 500 read month by month and
  the diagnosed lapse factor of 300.
- *The totals* over the 7,030 committed months: non-zero claim kinds 0 in 11 months, 1 in 11,
  2 in 16, 4 in 237, 5 in 964, 7 in 656, 8 in 2,147, 9 in 2,988. Left to right, the claims'
  total parts from S's `sum` in 2,506 months, `risk_prem_pp`'s in 2,442, `pols_waived` in 1,249
  and `pols_minor` in 1,195; a Neumaier loop in none. 49.5 s, peak 356 MiB.
- *The count scaled*, S's `pols_if_init()` patched to c × (1 − `void_prob()`), every point,
  each check's largest residual over its tolerance: at 2.5, 10⁶, 10⁷, 10⁸, 1.3 × 10⁸ and
  2 × 10⁸ the three count checks stay below 3.6e-6 and `check_similar_ledger` at 5.3e-5, while
  `check_net_cf` reaches 2.3e-8, 0.0076, 0.098, 0.78, 0.98 and 1.56, False at the last (point
  6, month 12). 244.8 s and 74.8 s, peak 364 MiB.
- *M0's items, bit for bit:* every value either model caches on every shipped point, by
  `float.hex` (a zero's sign among them), 998,576 values a sweep (998,432 under the cap's
  set), 0 differing in each case: the count as a column read times `1 − void_prob()`, at the
  shipped References and with the void adjustment on (280.5 s); the mortality cap bound second,
  shipped and with the cap binding (249.0 s); the account floor value first, the same two sets
  (314.0 s); the five residual floors of the treatment, tier and surrender-value checks value
  first, shipped (120.4 s); the surrender charge's floor and the stay check's value first,
  shipped (96.6 s); peaks 894 to 1,200 MiB.
- *Names:* 116 strings, 8 files, 1,258 cells, 0 hits.

#### For the orchestrator (not for the plan)

- *The analogue* is `Cancer_JP_SEC`: copy its clocks, its count-free shares (`*_frac` times
  `policy_count()`), its `BEF_NB` and void adjustment on new business, its pipeline's `Data`
  rules and accessor (`pols_locked_init(lag)` asking `proj_len()` first), its premium factor's
  history and M22 power, its W1-shaped refusals and its compiled forms. Where Cancer departs:
  (1) the companion is two columns, 60 lags, and its length is fixed by S's formulas, not by a
  column (jplib's `cycle_months`) or a Reference; (2) the graduations read it at twelve
  different months a bucket through a look-back five cells deep, where jplib's `unlock` read
  one lag; (3) twelve bucket chains, each two cells a month in S, must be rewritten one cell a
  month; (4) no selective lapse, no capped ledger, no 先進医療 flag; (5) a floored account
  (`av_pp`) and a surrender value on two forms; (6) frames end at 100 with lives left (no
  terminal rate of 1), so the stack is not jplib's K15 question; (7) four compensated sums,
  not one.
- *A proposed `SecSpec`:*
  - `derived` (S point, d): (1, 2) inside the 면책기간, cover attaching at `t = 1`; (1, 12)
    the first anniversary, the 감액기간's end at `t = 0`, nine lags; (1, 16) the first
    graduation at the valuation instant; (1, 63) the companion full, its oldest cohort leaving
    for the ultimate at `t = 1`; (1, 64) the ultimate opened; (1, 240) the 20년납 end at
    `t = 0`; (1, 447) the account exhausted at `t = 0`; (1, 720) the expiry row alone;
    (2, 64) the female anchor; (3, 120) the 갱신형 point's first renewal at `t = 0`, its 전기납
    payment on the cover from issue; (4, 24) the 24-month 감액기간's end; (5, 1020) the longest
    cover's expiry row; (6, 120) the 10년납 end; (7, 540) the diagnosis-only 전기납 point's
    expiry row; (8, 64) no diagnosis module; (9, 84) the 표준형 surrender charge run off; (9,
    240) the no-waiver 표준형 point's payment end, its diagnosed lives paying and lapsing;
    (10, 360) the 30년납 end at the 70 % 유사암 ratio.
  - `derived_refs`: (3, 245) under `renew_reprice_rate` 0.05, its two renewals' 1.1025 carried
    (C2 projects at ρ 0, so only this row freezes the column).
  - `future`: (9, 13), the no-waiver 표준형 point issued 13 months on, off a valuation
    anniversary.
  - `state` and `twin_state`: `pols_healthy_init`, `pols_waived_ult_init`,
    `pols_minor_ult_init`, `similar_avail_init`, `av_pp_init`, `premium_factor_init`, the
    shares over `pols_if(d)`, a count of 0 split as at issue.
  - `companions`: `diag_cohorts_sec.csv`, `(point_id, lag, pols_waived_init,
    pols_minor_init)`, one row a lag 1 to `min(60, d − W)` for each row in force, built by
    S's own `diag_*`, `*_grad` and `surv_*`; none for twins and future rows.
  - `exempt`: `result_pols` (SEC's gains `pols_new_biz`), as jplib's. T2 compares the
    graduation flows from `t = 1` and `similar_used` by its increments. At EC, a
    `twin_arg_map` mapping `None` to `ALL`, the tiers to `GENERAL`..`SIMILAR` and the share
    columns to their codes.
- *M0 item 0 for this product:* the cap at line 657 bound second, with
  `test_mortality_caps_kr.py`'s case through `mort_be_factor` (NaN, then 1e6: `mort_rate`
  NaN, then 1.0); the floors (1718, 1783 and the six residual floors) left in S's order, as
  jplib's M0 left its floors; the count, a `pols_if_init` column of 1.0 before `note`, read at
  line 941 as `float(model_point()["pols_if_init"]) * (1.0 - void_prob())`, with jplib's
  `test_the_count_in_force_at_issue_is_the_model_point_column` on a copy counting 2.5;
  `test_inputs_live_beside_the_model_and_carry_their_provenance` in subset form and
  `test_an_input_can_be_swapped_without_touching_formulas` writing into a temporary copy; no
  name to rename. The cap and the count were each measured bit for bit above, and so was every
  floor flipped.
- *Decisions, each with a recommendation:*
  1. *The companion's form.* One file, two share columns, 60 lags, sparse to
     `min(60, d − W)`, the ultimates as two scalar columns: recommended, over two files or
     bucket totals beside the lags, which would repeat what the lags sum to.
  2. *The graduation at the valuation instant* is in the opening state; SEC's flows read 0 at
     `t = 0` on a point in force and T2 compares from `t = 1`, as jplib's `unlock`.
     Recommended.
  3. *`treat_cum_pp`*: kept as S has it, keyed by months since a diagnosis and read by
     `check_treat_ledger` over `range(proj_len())`, admitted by name in the rules test.
     Recommended over re-keying it, which would cost T1 nothing but change the check's range.
  4. *What S's own checks refuse is refused by name in SEC:* `hosp_day_cap_days` below the
     care table's longest stay, a non-zero `cv_floor_ratio`, a `cv_post_pay_ratio` past 1, a
     non-zero ultimate treatment hazard, tier shares breaking the subset or additive rule, so
     that the stay cap's `min` binds on no accepted input and is recorded as never reached.
     Recommended, over letting the checks fail as S's do.
  5. *The account's floor* written value first in SEC, `max(x, 0.0)`, bit for bit as
     measured, and a non-finite `prem_int_rate` or an allocation loading past 1 refused.
     Recommended.
  6. *`check_net_cf`'s tolerance* scaled by `max(policy_count(), 1)` as well as by the sum
     assured, as the count checks already scale: S's fails at 2 × 10⁸ policies. Recommended.
  7. *The menus as literal sets in `Data`* (payment terms, waits, 감액기간, flags) and the ages
     as lower-case Reference bounds (`issue_age_min` 15, `issue_age_max` 65, `expiry_age_max`
     100). Recommended.
  8. *The mortality table held to the contract's ages,* 15 to 100 for each sex, a table
     without one of them refused, where S clamps the age at the table's last without a word.
     Recommended.
- *What I could not explain:* nothing in S's arithmetic. Two things are odd rather than
  wrong: parts of `tier_table.csv` no cell reads (the waiver is hard-wired to 일반암 and 고액암
  through `pols_payer`), and on every 미지급형 point paying for seven years or more the
  해약공제액 runs off at month 84, before the payment end, the first month the form pays any
  surrender value, so the 표준해약공제액 reaches a cash flow on the 표준형 point 9 alone.
- *Cost, for J6* (measured; the SEC module itself is not): at the loads here, 5 to 9, a
  spliced row took 0.1 to 15 s, 6 to 9 s on a remaining frame of 600 months or more; S's ten
  points sweep in 31 s at a load of 1 and hold 1.8 GiB together; the S module's 245 tests take
  58 s. jplib's Cancer module stood past J6 at 7 min 26 s with a T2 core of 18 splices and 5
  futures.
