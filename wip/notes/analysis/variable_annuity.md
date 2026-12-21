### 6.9 Variable annuity (변액연금보험) — `VA_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue: `t = 0` the 계약일 and the first 기본보험료,
`age(t) = x + t // 12` on 보험나이, `proj_len() = 12 (omega_age − x)` to the table's terminal
age: 960 months on points 1 to 5, 780 (6), 864 (7), 1,020 (8), 900 (9) and 600 (10), and
1,260 at the youngest 보험나이 the contract admits, 15. The frame is two contracts joined at
`T = t_ann() = 12 (annuity_age − x)`: 240 on points 1 to 5, 120 (6, 10), 144 (7), 300 (8)
and 204 (9). Before `T` a fund per 특별계정 subaccount (two as shipped, 채권형 and 주식형)
takes the 특별계정 투입보험료 at the fixed allocation, gives up the 월공제액 and any 중도인출
pro rata on its `BEF_DEDUCT` weight, is topped up to an 80% 채권형 share by the de-risking at
`T − 36`, `T − 24` and `T − 12`, and grows at its own gross return less its own 운용보수
(0.40% / 0.60%). At `T` the account moves to the 일반계정 and buys a level annuity at the
공시이율 then, a 10-year 보증기간 owed to every contract that annuitised. All ten points are
new business: `pols_if(0) = pols_if_init()`, a column, 1.0 on every point; the funds open at
nil (`fund_pp_at(0, j, "BEF_PREM") = 0`); the premium falls at `t = 0`. S has no in-force
mechanism: no duration column, no opening fund, no annuity struck before the frame.

A scratch E prototype (S's folder copied, 56 of its `Projection` cells rewritten onto
`duration_mth(t)`, 16 new) reproduced S **bit for bit** from every restated month: 285 rows
(20 twins, 254 derived, 11 future) over S's ten points and six variants, the second pass
with every line that ships at 0 switched on and both modules on, 16.2 million cell values and
8.3 million report values, every one equal to S's by `==` and every check True. Each state
dropped still passes all eight of S's checks. Without the per-fund split, the account on a
path whose funds earn 3% and 7% runs 1.19% off within the deferral and the annuity with it;
without the strike, point 9's GMAB moves from nil to ₩9.71m per annuitant; without the
withdrawals to date a binding ten-year cap is lost and the account moves 22.7%; without the
annuitised count the guaranteed instalments fall 0.6% (point 1) to 5.2% (point 10). And S
recomputes the 연금 연액 from today's crediting table and 연금사망률, which no splice can see
(K14).

What the index leads one to expect does not arise in two places. **No return path:**
`return_scenario.csv` holds one constant annual gross return per `(scenario_id, fund_id)`,
read by `gross_return(j)` with no month, so a re-based copy per row is S's table itself; no
companion is needed, every row keeps S's `scenario_id`, and KR5's clause on a companion
copying an assumption path has nothing to apply to. **No inflation:** S's two unit
expenses are "held level with no inflation [std]", so D7 moves nothing (§9 item 4 is vacuous
here).

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`, the count at the start
of month `d`) and `duration_mth`. Each is what S carries into month `d`: the close of month
`d − 1`, before any month-`d` event.
- `fund_pp_init_<j>` (a), the crux: S's `fund_pp(d − 1, j)`, the fund's value entering month
  `d` (`BEF_PREM`), a column for every fund id S's fund table holds, through
  `SecSpec.model_state` as `VA_US_SEC`'s `sa_pp_init_<i>`; blank on a fund outside the
  point's set and on new business, S's 0.0 on a row valued after `T`. The funds' sum is the
  opening account, but the split is state: the two funds pay different fees and, where the
  paths differ, earn different returns, and the de-risking leaves an 80/20 mix where the
  allocation is 50/50. Split by the allocation, as a single-account column would be, the
  account moves up to 0.0036% (point 1 at 120) and the month's 운용보수 13.7% (at 239) on S's
  shipped paths, which earn the same gross return in both funds; on a path whose bond fund
  earns 3% and equity fund 7% the account moves up to 1.19% over the deferral from 120 and
  0.91% in ten months from 230, the fees 14.2%, the annuity with the account. A
  de-risking in month 0 (216 = `T − 24`) resets the mix and hides the drop (1e-14).
- `prem_paid_pp_init` (a): the 이미 납입한 보험료 entering month `d`, S's
  `prem_paid_pp(d − 1)`, the strike of both guarantees. It equals the gross premiums paid, bit
  for bit, until a 중도인출; each withdrawal scales it by `(AV − W) / AV`, a path-dependent
  factor. Read as the gross premiums on point 9 at 133, death claims rise 3.83% and the GMAB
  base 11.1%; at 180, the GMAB claim goes from nil to ₩9,714,078.29 per annuitant, the
  annuity 33.3%, `net_cf` −24.9%. On a point that never withdraws it is derivable, and
  dropping it moves nothing.
- `wd_cum_pp_init` (a): 중도인출 to date, S's `wd_cum_pp(d − 1)`, read by the ten-year
  cumulative cap `prem_paid_gross_pp(t) − wd_cum_pp(t − 1)` while the policy month is below
  `12 × wd_cum_cap_years`. No shipped point reads it, nor `prem_paid_gross_pp`: point 9's
  first withdrawal falls at 132, after the window closes at 120. On variant V102 (a 15%
  path, 80% withdrawn a year from the first anniversary), where the cap binds at 84,
  dropping it moves the account up to 22.7% (`net_cf` +2.05% from 84); on V101, where the
  cap is read but the 10% ratio binds, nothing moves.
- The gross premiums paid to date, S's `prem_paid_gross_pp(d − 1)`, (d): S's running sum
  of a deterministic schedule (기본보험료 to `min(pay_months, T)`, 추가납입 at its ratio
  under the 200% cap). Rebuilt from the schedule it moves nothing on point 1 at 120, point
  8 at 200 or V102 at 84, so it takes SPIA's `cum_annuity_pp(k)` form, one loop keyed by
  policy month summing in S's order, rather than a column (decision below).
- The payout pair, on every row valued after `T`, blank before:
  - `annuity_ann_pp_init` (b, K14): the gross 연금 연액 struck at `T` from the account and
    the GMAB top-up at the 공시이율, 최저보증이율 and 연금사망률 then. S recomputes it from
    today's `crediting_table.csv` and `mort_table.csv`. Struck at 3.00% where the table now
    says 2.50%, it is 6.43% higher on point 1, 7.05% on point 2 and 5.65% on point 6; at
    2.00%, 5.55% to 6.88% lower; on an annuitant table 10% lighter, 2.04% to 3.59% lower;
    point 10, on the `min_guar` basis, moves only with mortality. Its K14 test carries an
    amount struck at 3.00% and asserts the instalments pay it.
  - `pols_annuitised_init` (a): S's `pols_if(T)`, the count owed each instalment inside the
    보증기간 whether the annuitant lives or not — a count beside `policy_count`, not a ratio
    to it (§9 item 13), scaled by T4 with it and at least it. A guarantee whose annuitant has
    died is `policy_count` 0 with this count 1, a state S never reaches and `Data` must
    accept. Read as `policy_count`, the annuity claims fall 0.013% from 241, 0.604% from
    300, 0.316% from 348 (point 1) and 5.21% from 200 (point 10, annuitised at 80).
  `guar_period_years` is a `Projection` Reference, so `Data` cannot tell which payout rows
  read the count: it is required on every row valued after `T` (*Decided at the review of
  M17*).
- A row valued at `T` takes the deferral set, and 연금개시 is month 0's first event at
  today's References (uklib's instant): the transfer, the GMAB top-up and the annuity are
  struck in month 0 from the opening funds and strike. Rows at `T` on all ten points'
  shapes matched bit for bit.
- (d), derivable: the 보험료총액 base and the 추가납입's room (closed forms in the policy
  month), the surrender charge (completed years), every charge window, the de-risking and
  withdrawal anniversaries, the annuity anniversaries and the 보증기간; the de-risking's
  past moves live in the fund values. No share of the issued cohort is read: lapse is
  static by policy year, with no selective or dynamic form.
- No (c): no companion. The funds are a vector the fund table sizes, but a row's width is
  its set's few funds, so they are columns (`model_state`), not a keyed file; the return
  table has no month to re-base.
- Struck at `T` and read by no cell after it: `av_ann_pp()`, `gmab_base_pp()`,
  `gmab_claim_pp()` and `annuity_fund_pp()`. On a row valued after `T` they are NaN, as
  `Annuity_JP_SEC`'s `annuity_fund_pp()` is, and T2 skips them there by name. S's
  bound-first `max(0.0, K − AV)` would turn a NaN account into a GMAB of 0.0, so SEC writes
  it value first.

*E — rebase* (R1a): 65 sites in 52 cells, besides `range(0, proj_len())` in the four reports
and eight checks, which stand.
- *Frame:* `proj_len()` (from issue) and `pols_maturity`'s `t == proj_len() − 1`.
- *Clock:* `age`, `policy_year` and `yrs_completed` on `t // 12` and `(t + 1) // 12`,
  feeding both mortality bases, the risk premium, lapse, commission and the surrender
  charge.
- *The deferral's end tested on `t`* (25 sites): `t >= t_ann()` in `prem_to_av_pp`,
  `risk_prem_pp`, `gmdb_charge_pp`, `gmab_charge_asset_pp`, `mth_deduct_pp`, `wd_pp`,
  `fund_pp_at`, `derisk_amount_pp`, `fund_pp`, `av_pp`, `bond_weight`, `inv_income_pp`,
  `mgmt_fee_pp`, `fund_expense_pp`, `db_pp`, `gmdb_claim_pp`, `surr_chg_pp`, `cv_pp`,
  `lapse_rate`, `is_annuity_month` and the four deferral residuals; `t < t_ann()` in
  `mort_rate`. And `t_ann()` read as a month of the frame: `av_ann_pp()`'s
  `av_pp(t_ann() − 1)`, `gmab_base_pp()`'s `prem_paid_pp(t_ann() − 1)`,
  `pols_annuitised()`'s `pols_if(t_ann())`, `t != t_ann()` in `av_transfer` and
  `gmab_claims`, `t == t_ann()` in `check_av_roll_fwd_resid`, `(t − t_ann()) % 12` and
  `pols_annuity_oblig`'s `t − t_ann() < 12 × guar_period_years`.
- *Premium windows:* `premium_mth_pp`, `addl_prem_pp` (the window and `paid = r P t`),
  `acq_charge_pp`, `maint_charge_in_pp`, `other_charge_pp`, `maint_charge_after_pp`,
  `gmab_prem_base_pp`'s `min(t, …)`, `gmab_charge_prem_pp` and `check_prem_alloc_resid`'s
  `t >= 12 × acq_charge_years`.
- *Anniversaries:* `wd_pp`'s `t % 12`, `t == 0`, `t < 12 × wd_start_year()` and
  `t < 12 × wd_cum_cap_years`; `derisk_amount_pp`'s `t % 12`, `t == 0` and
  `0 < t_ann() − t <= 36`.
- *Bases:* `pols_if`'s `t == 0`; `fund_pp_at`'s `BEF_PREM` at `t == 0`; `t > 0` in
  `prem_paid_pp`, `prem_paid_gross_pp`, `wd_cum_pp` and `check_av_roll_fwd_resid`'s
  opening; `wd_pp`'s `wd_cum_pp(t − 1)` and `av_transfer`'s `av_pp(t − 1)`, which reach the
  opening state on a row valued at the window's start or at `T`.
- *Counts and acquisition:* `check_pols_roll_fwd_resid`'s `pols_if(t + 1)`, which would
  count the next month's new business (onto `pols_if_at(t + 1, BEF_NB)`); `expenses`' ₩300,000
  at `t == 0`, onto `pols_new_biz(t)`.

Before issue, guarded by `is_active(t)`: S's `premium_mth_pp(−5)` charges ₩300,000,
`addl_prem_pp` another ₩300,000, `acq_charge_pp` ₩15,510 and `prem_to_av_pp` ₩573,990 (point
V101); the GMAB premium base reads ₩34.5m and its charge ₩8,625; the surrender charge 8/7 of
its level (₩948,571); `age` a year young; `lapse_rate` raises (policy year 0, an empty band)
and, at issue age 15, `mort_rate_at_age(14)` raises a `KeyError` and `risk_prem_rate(14)` an
`IndexError`; `pols_if` and `fund_pp` recurse without a base (`t == 0` only), which S itself
meets as a `RecursionError` at `annuity_age = x`. `commissions` reads `comm_rate` at a policy
year of 0 or below, which returns 0 but breaks R1; it takes the guard too.

*E — inputs, counts and caps.* Nothing moves to the valuation clock (above). The policy clock
keeps both mortality bases by attained 보험나이 (the 보험사망률 before `T`, the 연금사망률 from
it), lapse by policy year, the risk-premium scale by attained age, the surrender charge by
completed years, commission by policy year, and every charge, premium, de-risking, withdrawal
and annuity window. `crediting_table.csv`'s `dur_from` counts completed years since 연금개시
and only its `k = 0` row is read: the annuity is struck once and held level.

The counts are S's `BEF_DECR` (`pols_if`), `BEF_LAPSE` and `AFT_DECR`, plus `BEF_NB`; S's
chain is already one cell a month, `pols_if(t − 1)` first. `pols_annuity_oblig` is
`pols_annuitised()` inside the 보증기간 and `pols_if(t)` after. Acquisition (₩300,000) goes on
`pols_new_biz(t)`, maintenance on `pols_if(t)`: S's `(3,000 + 300,000) × pols_if(0)` equals
`3,000 × pols_if + 300,000 × pols_new_biz` bit for bit at counts of 1 and 2.5. Commission is
1.34% to 0.11% of the 보험료총액 a twelfth a month by policy year, with no lump at issue and
no clawback, so nothing else moves onto `pols_new_biz`.

No rate is capped: mortality and lapse are read from their tables uncapped, and the
mortality table's `q(120) = 1` lies past every frame (the last row is age 119, the annuity
factor reads to 118). Past 1 the counts go complex without a word: a lapse rate of 1.5 makes
`lapse_rate_mth(0)` `0.0883 − 0.2443j`, `pols_if(12)` `−0.499 + 1.4e-16j`, `result_cf()`
`complex128` throughout, and all eight checks True. So M0 has no `min(1.0, q)` to turn. The
caps S writes are value first already: `mth_deduct_pp`'s `min(raw, max(0.0, AV))`,
`addl_prem_pp`'s `min(r P, room)`, `surr_chg_pp`'s `min(level, cap)`, `surr_charges`'
`min(C, max(0.0, AV))`. Bound first, and so losing a NaN, are the floors, which keep S's order
under jplib M0's rule: `max(0.0, …)` outside `addl_prem_pp`, four times in `wd_pp` (the
surrender value, the residual, the cumulative room, the result), in `cv_pp`, `gmdb_claim_pp`,
`gmab_claim_pp`, `derisk_amount_pp` and inside the two caps above; `db_pp`'s
`max(AV, K)` loses a NaN strike and `credit_rate`'s `max(decl, floor)` a NaN floor. Two
residuals clamp bound first, `check_bond_floor_resid`'s `min(0.0, w − b)` and
`check_surr_chg_cap_resid`'s `max(0.0, C − Cmax)`, so neither check can fail on a NaN; SEC
writes both value first (§4, *Settled by Medical's E step*). No flag is read with `bool()`:
`gmab` is read by `int()`, so a blank raises an unnamed `ValueError`, 0.5 reads as 미보증형
and 2 as 보증형, every check passing.

*Splice months:* every event of S's points. Points 1 to 5: 1, 11 to 13 (the first
anniversary: lapse and commission years, the surrender charge's first step, taken at 11), 59
and 60 (commission ends), 83 to 85 (the GMAB premium charge stops at 84, the surrender charge
has run off at 83), 119 to 121 (납입완료: the deduction steps up, the acquisition charge and
the withdrawal window end), 203 to 205 (`T − 36`, the only de-risking that moves money on
the 50/50 sets; at `T − 24` and `T − 12` the floor `max(0.0, …)` binds), 216, 228, 239 to 241
(연금개시), 252, 348 (the last guaranteed instalment), 359 to 361 (the 보증기간 ends), 600 and
959. Point 6: 11, 12, 59 to 61 (5년납, the surrender charge at its cap over `n = 5`), 83 to 85,
96 and 108 (the window's anniversaries, `T − 36` to `T − 12`, no money moving on an 80/20
set), 119 to 121, 239 to 241, 779. Point 7: 59 to 61, 83, 84, 107 to 109 (its one
de-risking at 108), 120, 132, 143 to 145, 263 to 265, 863. Point 8: 11, 12, 84, 119 to 121,
264 (de-risking), 276, 288, 299 to 301, 419 to 421, 1,019. Point 9: 119 to 121, 131 to 133
(the first 중도인출), 143 to 145, 156, 168 (de-risking), 180, 192, 203 to 205, 323 to 325, 899.
Point 10: 59 to 61, 84, 96, 108, 119 to 121, 239 to 241, 599. Future rows issued 1, 13 and 120
months on.

Variants, each a change of S's columns or tables (the second pass): the two lines that ship
at 0, `other_charge` at 1% and `fund_expense` at 0.3%, on every variant row; V101, the anchor
with both modules on, withdrawals from the third anniversary (the ten-year cap read); V102, a
15% path, ₩1m 5년납, 80% withdrawn from the first anniversary, binding the 50% cap from 12,
the cumulative cap at 84 and the ₩5m residual from 120; V103, a −60% path on a 5년납
contract, the account exhausted at 114 and the 월공제액 capped at it for 306 months, the
withdrawal's `base <= 0` branch; V104, 추가납입 at 3.0, the 200% cap reached at 80; V105, a set
of three funds, two of them 채권형, on the `low` path; V108, the longest cover, 보험나이 15
to 80, 20년납, both modules. Two branches no accepted state reaches: `derisk`'s `risky <= 0`
with money to move, and `prem_paid_pp`'s `av_bef <= 0` under a withdrawal. Two need inputs
SEC refuses: a 채권형 fund at nil (`bond > 0`'s other side; on a 0/100 set S's own
`check_bond_floor` fails from month 0) and a partial 추가납입 month (a ratio above 2 that the
months' payments do not divide, 2.7 say, which decision 6 refuses).

*C:*
- *Arrays.* `mort_table` to `mort_rate[sex, age − 15]` and `ann_mort_rate[sex, age − 15]`,
  ages 15 to 120, sized from the table's first age (the Close's form), S raising below it;
  `lapse_table`, a band on `dur_from` 1 to 8 searched per call, to a step vector by policy
  year with its last row held; `risk_prem_table`, a band on `age_from` 15 to 70, step-filled
  over attained ages 15 to 79; `fund_table` to `alloc[set, id]`, `mgmt_fee[set, id]` and
  `is_bond[set, id]` with each set's ids and count and a per-point set number;
  `return_scenario` to `gross_return[scenario, id]`, with no month (`VA_US_SEC`'s is
  `[scenario, id, month]`); `crediting_table` to `[basis, k]` step-filled; `charge_table`'s
  eighteen lines to scalars, and `comm_rate(y)`'s `"comm_yr%d" % y` to a vector, years 1 to
  5.
- *Decodes:* `sex` to its row; `fund_set`, `scenario_id` and `crediting_basis` to numbers;
  `asset_class == "bond"` to a flag (a `"Bond"` leaves the set with no 채권형 fund: see the
  defects); `gmab` to an int flag refused unless 0 or 1.
- *Codes:* the count's `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3 and the
  account's `BEF_PREM` 4, `BEF_DEDUCT` 5, `AFT_DEDUCT` 6, `AFT_DERISK` 7, one numbering and
  one inner width of 8, `VA_US_SEC`'s form; `DEATH` 0, `LAPSE` 1, `ANNUITY` 2, `MATURITY` 3
  and `ALL` 4 for S's `None`. At most two kinds are non-zero in any month (deaths and lapses
  before `T`, the annuity after; `MATURITY` pays 0 by construction), and S writes the total
  as a chain of `+`, so a left-to-right total is S's.
- *Sums.* S's fund aggregations are Python `sum` over generators, compensated since 3.12:
  `av_pp_at`, `av_pp`, `inv_income_pp`, `mgmt_fee_pp` and the bond totals in `fund_pp_at`,
  `derisk_amount_pp` and `bond_weight`. On two funds a sum is the plain total: none of 8,784
  differs on points 1, 9, V101, V102 and V103. On V105's three funds 219 of 1,224 differ from
  a left-to-right total (`av_pp_at` 104, `inv_income_pp` 40, `mgmt_fee_pp` 38, `av_pp` 37).
  The shipped sets hold two, but the fund table admits more, so each is a Neumaier loop held
  to S by `float.hex` on V105. `annuity_factor()` is an explicit loop already.
- *Python left in projection cells:* pandas reads per call in `fund_ids`, `fund_alloc`,
  `fund_mgmt_fee`, `fund_is_bond`, `gross_return`, `charge_rate`, `risk_prem_rate`,
  `decl_rate`, `min_guar_rate`, `mort_rate_at_age`, `ann_mort_rate_at_age` and
  `lapse_rate`; generator expressions in seven cells and a list comprehension in
  `fund_pp_at`; a list `caps` with `append` and `min(caps)` in `wd_pp`; `fund_ids()` a tuple;
  string parameters (`charge_rate(line)`, the timings and kinds); `claims(t, kind=None)`, a
  keyword default; formatted raises in `fund_pp_at` and `pols_if_at`, both on chains, and in
  `claim_pp` and `pols_decr`; `int()` in five accessors. No `math`, `round` or float
  parameter.
- *Caches,* sized from the contract: `t` 12 × (120 − 15) + 120 + 2 = 1,382; timings 8;
  kinds 5; fund ids to a `Projection` bound, `fund_id_max` (VA_US: `subaccount_id_max` 9; the
  research found menus of 5 to 51 funds), for `fund_pp(t, j)` and the 3-D
  `fund_pp_at(t, j, timing)`; attained ages 15 to 120; payout years `k` 0 to 74 (연금개시
  at 45); policy years 1 to 105; sets, scenarios and bases by count.
- *Bounds S does not enforce* (each refused in `proj_len()` through a lower-case Reference,
  or in `Data`): 가입나이 만15–70 (S raises an unnamed `IndexError` at 14 and projects an
  empty frame, every check vacuously True, at 120); 연금개시나이 45–80 (at `x` S raises a
  `RecursionError`); 납입기간 5, 7, 10, 12, 15 or 20 (at 0 S charges nothing and pays nothing,
  `net_cf` −₩598,836.73 of expenses, every check True; at 25 on a 20-year deferral it levies
  the GMAB charge and commission on ₩90m of 보험료총액 when ₩72m is paid, `net_cf`
  −₩5.29m against −₩3.15m, every check True); the minimum 거치기간, seven years, five on
  5년납; 기본보험료 above 0 and at most ₩1,000,000 per 구좌; `addl_prem_ratio` at most
  `addl_prem_cap_ratio` (decision below); `wd_ratio` in [0, 1]; a fund set holding a 채권형
  fund and meeting the ladder at issue, its allocations summing to 1.
- *Never reached* by the reports and checks on any shipped point: `charge_income`,
  `prem_charges`, `annuity_charges`, `gmdb_charges`, `gmab_charges`, `gmab_claims`,
  `prem_alloc_ratio`, `policy_id`, `prem_paid_gross_pp`, `wd_cum_pp`; `pols_if_at` at
  `BEF_DECR` and `BEF_LAPSE`, `av_pp_at` at `BEF_PREM`, `claims_from_av` but at `DEATH`; and
  `credit_rate(k)` past `k = 0`, which S's tests alone call: the spec's `c4_also`.
- *The stack.* S's fund chain runs **seven cells a month** (`fund_pp`, `fund_pp_at` at
  `AFT_DERISK`, `av_pp_at` at `AFT_DEDUCT`, `fund_pp_at` at `AFT_DEDUCT`, `av_pp_at` at
  `BEF_DEDUCT`, `fund_pp_at` at `BEF_DEDUCT` and `BEF_PREM`): a cold `net_cf(T)` runs
  `7T + 13` deep, 5,473 at the longest deferral. Read previous month first, the prototype's
  is one cell a month, 791 there, and the count, 1,267 at the longest frame, is the deepest
  chain. At about 240 bytes a level that is about 297 KiB: inside 1 MiB by 3.4×, so no
  blocking by policy year, and inside jplib's 320 KiB landing bound by 7%, close enough that
  the C step measures it before relying on it.

*S's own defects met:*
- *Unvalidated `Data`, and NaNs lost without a word* (each probe one edited cell, point 1
  but where named): a blank 표준해약공제액 rate leaves the surrender charge uncapped, point 6's
  ₩1,383,333 against ₩1,369,950, `check_surr_chg_cap` True through its bound-first residual,
  every check True; a blank `min_guar_rate` on point 10's `min_guar` basis strikes the
  annuity at 0% for 1.00% (`credit_rate`'s `max(0.0, NaN)`), Σ`net_cf` +₩176,431 against
  −₩940,986, every check True; a blank `wd_ratio` on point 9 takes no withdrawal
  (`max(0.0, min(caps))`), ₩4.02m of withdrawals gone, every check True; a blank surrender
  charge pays every surrender nil, `check_net_cf` alone failing. Blank mortality, lapse,
  risk-premium, fund-fee, return, allocation, acquisition or annuity-charge cells make NaNs
  one to four checks catch.
- *Bounds and types* (above): a blank `gmab` raises an unnamed `ValueError`; `int()`
  truncates `gmab` 0.5 to 미보증형 and an issue age of 40.6 to 40; `pols_if_init` −1 flips
  every sign with every check True; at 1e8 contracts `check_pols_roll_fwd` fails, its
  tolerance 1e-10 absolute on the count (SEC scales it by `max(policy_count(), 1)`, the
  annuitised count among the terms).
- *The fund table.* A set with no fund whose `asset_class` is exactly `"bond"` (a `"Bond"`,
  or an all-equity set) has the de-risking cancel 80% of the account three times into
  nothing: `check_av_roll_fwd` fails, the anchor's account at `T` ₩285,694 where the same
  set with a 채권형 fund at 0% keeps ₩42.85m. Allocations summing to 1.2 invest 120% of the
  premium, `check_av_roll_fwd` failing.
- *`check_bond_floor` fails on ordinary paths.* With no rebalancing a set sitting on its
  floor drifts below it whenever equity out-earns bonds by more than the 0.20% fee gap: the
  anchor's equity fund at 3.21% against 3.00% fails it (at 3.50%, from month 0), every other
  check True. S's three return paths give both funds one rate, which is why it holds as
  shipped.
- *The 추가납입 base past the cap* (S documents it): `gmab_prem_base_pp` adds `r P min(t, …)`
  uncapped, so above a ratio of 2 it outruns the premiums paid (V104: ₩110.7m at 83 against
  ₩108m paid), and the premium charge is overstated in months 80 to 83. No shipped point
  reaches it.
- *A residual that cannot fail:* the two bound-first residual clamps (above).

None of these moves a number S's goldens pin: every shipped point reads its inputs as written
and none reaches the 추가납입 cap. So none is kept in both models: each input is refused in SEC
alone (§9 item 7), but the paths that fail `check_bond_floor`, which SEC keeps as S's
(decision 8).

*Names:* none. Every cell of the eight CSVs, 1,504 cells, NFKC-normalised and case-folded, was
searched for 200 strings: the six carriers [S1]–[S11] cite and the twelve other insurers the
research note names, by legal name, brand, abbreviation (word-bounded where short: `kb`,
`kdb`, `aia`, `abl`, `dgb`, `db`, `ing`, `nh`, `ibk`) and romanization (`kyobo`, `gyobo`,
`mirae`, `hanwha`, `samsung`, …), the two banks hosting [S7] and [S8], [R10]'s news
publisher, the two legal mirrors, URL host labels (`kblife`, `kdblife`, `nkumho`, `abllife`, `kebhana`, `shinhan`,
`miraeassetlife`, `insjournal`); the eleven products, their riders, funds and options
(`VIP`, `행복드림`, `여유+`, `투자에강한`, `하모니`, `First`, `미리 보는 내 연금`, `투자의 힘`,
`미래를 보는`, `변액펀드MAP`, `가치주식형`, `글로벌MVP30`, `EMP`, the four 특약s) and every
document code (`SM-2212005-1`, `2022-05589`, `2025-06233`, `2025-06232`, `1-2312-10`,
`I40666`, `L05184361`, `Form107`, `2404`, `202004`, …), each also with its spaces,
underscores, dots and hyphens dropped. The 15 hits are none of them: `abl` inside "table"
and "variable" (7), `first` as the English "first-year" (7, word-bounded), `2312` inside a
mortality rate (1). `provenance` describes the sources as "the anchor carrier" and by key.

*S tests:* `test_the_inputs_live_beside_the_model_and_are_all_referenced` pins the exact CSV
set; no test writes a table beside the model. With a generated `model_point_table_sec.csv`
beside `VA_KR_S`, three tests fail: that one, and the conventions'
`test_every_csv_beside_the_model_is_actually_read[VA_KR_S]` and
`test_every_assumption_csv_carries_provenance[VA_KR_S]` (the citation-tag test passes,
skipping a file without the column). KR5's exemption covers the SEC table; VA has no
companion to exempt. `INPUT_FILES` for `VA_KR_SEC` is S's eight with the SEC table for
`model_point_table.csv`. `variable_annuity` is uslib's slug too (KR4).

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13, modelx
0.33.0 and pandas 3.0.5, beside other analyses: the load was 1.1 for S's run and 5 to 9
after.

- *S's run.* The read takes 0.22 s, and the ten points through the four reports and eight
  checks 8.02 s: 8,964 `result_cf` rows, all 80 checks True, 46,967 (point 10) to 81,116
  (point 8) cache entries a point, 705,225 in all; 15.3 s and 992 MiB for the process. The S
  module ran 113 passed in 6.73 s (602 MiB), VA's conventions 29 passed and 1 skipped in
  11.4 s.
- *Cold depths,* by modelx's stack trace, each head on a model just read:

  | Point (`N`, `T`) | `net_cf(N−1)` | `net_cf(T)` | `av_pp(T−1)` | `pols_if(N−1)` | `prem_paid_pp(T−1)` |
  |---|---|---|---|---|---|
  | 1 to 5 (960, 240) | 966 | 1,693 | 1,685 | 964 | 247 |
  | 6 (780, 120) | 786 | 853 | 845 | 784 | 127 |
  | 7 (864, 144) | 870 | 1,021 | 1,013 | 868 | 151 |
  | 8 (1,020, 300) | 1,026 | 2,113 | 2,105 | 1,024 | 307 |
  | 9 (900, 204) | 906 | 1,441 | 1,433 | 904 | 1,004 |
  | 10 (600, 120) | 606 | 853 | 845 | 604 | 127 |
  | 보험나이 15 to 80, 20년납 (1,260, 780) | 1,266 | 5,473 | 5,465 | 1,264 | 787; 1,580 with both modules |
  | 보험나이 15 to 45 (1,260, 360) | 1,266 | 2,533 | 2,525 | 1,264 | 367 |

  `net_cf(N − 1)` is the count alone (no last month is an annuity month), `N + 6`; `net_cf(T)`
  reads the account through the annuity, `7T + 13`. `ann_surv(k)`, one cell a year, runs 43
  to 78; a cold `result_cf()`, ascending, 17. The prototype, the fund chain read previous
  month first and the count `BEF_NB`: at the longest cover `net_cf(N − 1)` 1,267,
  `pols_if(N − 1)` 1,265, `net_cf(T)` 799, `av_pp(T − 1)` 791, `prem_paid_pp(T − 1)` 794,
  `wd_cum_pp(T − 1)` 794 (1,562 through a helper cell that made it two a month, now inlined),
  the gross premiums 784; issued 120 months on, the same; the twins `N + 7` and `T + 11`;
  ascending sweeps 17, 36 where the withdrawal window is first read.
- *Restatement.* Pass 1, S's ten points as shipped: 166 rows (10 twins, 149 derived, 7
  future), 8,956,012 cell values and 4,657,640 report values, in 438.7 s at 343 MiB. Pass 2,
  S points 1, 8, 9 and 10 and V101 to V105 and V108 with the two zero lines on: 119 rows
  (10 twins, 105 derived, 4 future), 7,237,838 and 3,679,680 values, in 409.0 s at 419 MiB.
  The prototype read its table with `float_precision="round_trip"`; every value equalled
  S's and every check was True on every row. The withdrawal rows were run again, 37 rows,
  after the helper was inlined: identical. Holding every swept row to the end instead took
  pass 1 to 8.2 GB in 259 s, when the kernel killed it; S's ten points swept hold about
  80 MB each (992 MiB in all).
- *pandas' default parser,* pass 1's table read as the SEC model would read it: 53 of the 999
  opening floats come back an ulp off however the harness's writer chooses the text
  (`policy_count` 32 of 166, the funds 10 of 298, the annuity 3 of 44, the annuitised count
  8 of 44). Then 79,484 values are not S's, the worst 1.7e-13 relative (`gmdb_claim_pp`,
  `K − AV`), and the residual cells part by up to 2.99e-8 KRW (`check_charge_split_resid` on
  point 8 at 120, an account of ₩100m): 422 residual values past T2's absolute floor of
  1e-9.
- *Each state dropped,* over the rest of the frame, every check still True:

  | State dropped | Row | Effect |
  |---|---|---|
  | fund split, by the allocation | point 1 at 120 / 239 | account −0.0036% / −0.005%; 운용보수 +0.079% / +13.7% |
  | the same, bond 3% equity 7% | point 1 at 120 / 230 | account up to −1.19% / +0.91%; annuity −1.19% / +0.91% |
  | the same | V105 at 133 | account −0.011%; GMAB claim +0.040% |
  | strike, as the gross premiums | point 9 at 133 / 180 | death claims +3.83% / +35.9%; GMAB claim 0 → ₩9.71m; annuity +33.3% |
  | the same | V101 at 100; V105 at 150 | GMAB claim 0 → ₩1.91m; +111% |
  | withdrawals to date, 0 | V102 at 60 / 84 | account up to 22.7%; `net_cf` +0.74% / +2.05% |
  | the same | V101 at 48 | nothing (the ratio binds) |
  | gross premiums, from the schedule | points 1 at 120, 8 at 200, V102 at 84 | nothing |
  | gross premiums, 0 | V102 at 84 | account up to 55.8% |
  | annuitised count, as `policy_count` | point 1 at 241 / 300 / 348; point 10 at 200 | annuity −0.013% / −0.604% / −0.316%; −5.21% |

- *K14,* S re-read at other References: the 공시이율 at 3.00% (2.00%) gives the anchor's
  annuity +6.43% (−6.29%), point 2 +7.05% (−6.88%), point 6 +5.65% (−5.55%), point 10 0
  (its basis declares nil); the 연금사망률 × 0.90 gives −2.28%, −2.04%, −2.58% and −3.59%.
- *Sums:* 8,784 two-fund sums equal to a left-to-right total; V105, 219 of 1,224 not.
- *S's defects:* 32 probes, one edited cell each, 59.8 s in all; three depletion paths of 21
  (7 crash rates on three fund sets) closed on a positive residue (2.7e-14 to 2.0e-13) for
  one month, none below 0.

#### For the orchestrator (not for the plan)

- *Analogue.* `VA_US_SEC` for the subaccounts as `model_state` columns, `Annuity_JP_SEC` for
  the payout's struck amount and the NaN scalars after the switch, `DIA_US_SEC`/SPIA's loop
  for an accumulation over a deterministic schedule. Departures from `VA_US_SEC`: no scenario
  companion (no month in the return table), no depletion status or threshold (the frame and
  no benefit turn on the account reaching 0: the 월공제액 is capped at it and the guarantees
  pay on from the 일반계정), no year-to-date state (one withdrawal a year, on the
  anniversary), no VIX or CMT path; and a payout phase `VA_US_S` lacks.
- *Proposed SecSpec* (`twin="VA_KR_S"`, the default `column_map`, every S row new business):
  - `model_state`: `fund_pp_init_<j>` for each fund id of the S model's fund table,
    `s.fund_pp(d − 1, j)`, NaN outside the point's set and at `d = 0`.
  - `state`: `prem_paid_pp_init` `s.prem_paid_pp(d − 1)`; `wd_cum_pp_init`
    `s.wd_cum_pp(d − 1)`; `annuity_ann_pp_init` `s.annuity_ann_pp()` and
    `pols_annuitised_init` `s.pols_annuitised()` where `d > s.t_ann()`, else NaN;
    `policy_count` the default `s.pols_if(d)`. No `twin_state` (twins blank).
  - `derived`: (1, 12) the first anniversary in month 0; (1, 84) the GMAB premium charge's
    first month off, the surrender charge run off; (1, 120) 납입완료 in month 0; (1, 205) the
    month after the de-risking, the funds 80/20 against a 50/50 allocation; (1, 240)
    연금개시 in month 0; (1, 300) inside the 보증기간; (1, 361) past it; (4, 240) the GMAB in
    the money struck in month 0; (6, 60) 5년납 paid up, the capped surrender charge; (7, 145)
    payout on the =12년 rung; (8, 121) 추가납입 paid, paid up; (9, 133) the strike re-based by
    the first withdrawal; (9, 144) a withdrawal in month 0; (10, 200) payout at a 1.00% floor
    inside the 보증기간. No shipped row reads the withdrawals to date or the gross premiums
    at the shipped References, so the cap is held by T2's variants (V101 reads it, V102
    binds it) and C4 on them, as *Decided at the review of M13* holds a path no derived row
    can bind; a `derived_refs` row (9, 145) under `wd_cum_cap_years` 14 would put a committed
    row inside the window (the withdrawal at 156), if the orchestrator wants one.
  - `future`: (1, 13); (9, 25).
  - `companions`: none. `exempt`: `result_pols` if SEC adds a column; the four scalars struck
    at `T` are a T2 skip on rows valued after `T`, not a T1 exemption. `c4_also`: the codes
    and cells under *Never reached*.
  - T2 variants (not committed): V101 to V105 and V108 with `other_charge` and
    `fund_expense` on, as above.
- *M0 item 0 for VA:* no cap to turn (no `min(1.0, q)`; S's caps are value first already);
  the floors keep S's order; the two residual clamps may go value first in S bit for bit,
  else SEC alone writes them so (recommended: SEC alone, the rule being SEC's). The count is
  a column already, `pols_if_init`, read by `pols_if_init()`. The S module's CSV-set test to
  uslib's subset form. No name to rename.
- *Decisions, each with a recommendation:*
  1. *No return companion,* against the brief's expectation: the table has no month, a
     re-based copy is S's. Record it; KR5's assumption-companion clause idles for VA.
  2. *D7 moves nothing on VA* (no inflation, no path). Word §9 item 4 so.
  3. *The gross premiums paid* as SPIA's loop in S's order (no column), held bit for bit to
     S's running sum at every key, rather than a column. Recommended: the loop.
  4. *Payout rows* carry `annuity_ann_pp_init` and `pols_annuitised_init`, both required on
     every row valued after `T`; `av_ann_pp`, `gmab_base_pp`, `gmab_claim_pp` and
     `annuity_fund_pp` NaN there, skipped by T2 by name. Recommended.
  5. *The parser's ulp* (53 of 999 opening floats): give VA's money residuals a floor scaled
     to the balance (1e-7 KRW covers the measured 2.99e-8 by 3.3× at ₩100m; 1e-15 × the
     account scales), or read the SEC table round-trip in SEC's `Data` (bit for bit,
     measured, but S's reader form departs). Recommended: the floor, keeping S's reader.
  6. *`addl_prem_ratio` above `addl_prem_cap_ratio`:* refuse it in `proj_len()` (S's own
     documented limitation; no shipped point; the closed forms are exact below it) rather
     than keep the overstated base in both models. Recommended: refuse.
  7. *K17:* the fee stack, risk-premium scale, fund fees and the 최저보증이율 ladder stay
     model-wide as S holds them, a block of another product generation being another table;
     the one quantity a contract fixes at a past date is the annuity, a column. Recommended.
  8. *`check_bond_floor`* fails on paths where equity out-earns bonds: keep S's check and
     record it, not refuse such paths. Recommended.
  9. *Depletion:* no threshold (nothing turns on it); `Data` holds each fund value to 0 or
     more within a cent, `VA_US_SEC`'s rule, for a residue of either sign. Recommended.
  10. *The stack:* measure the count chain at 보험나이 15 at C (estimated 297 KiB against
      jplib's 320 KiB); block by policy year only if it measures over. Recommended.
- *Not explained:* `crediting_table.csv`'s 최저보증이율 ladder past `k = 0` and `model.md`'s
  "model point 10 exercises the ladder — `credit_rate` 0.0100, 0.0075, 0.0050": the
  projection reads `k = 0` alone (the annuity is struck once and held level); only S's tests
  read 5, 10 and 20. Whether the ladder was meant to reprice the instalments is S's
  question, not SEC's.
