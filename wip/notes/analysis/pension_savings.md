### 6.8 Pension savings (연금저축보험) — `Pension_KR_SEC` (E: L, C: M)

*Today:* the policy clock from issue. `proj_len()` is `12 proj_years()`: `n + 12k` on the
확정기간연금형 and `12 (ω − x + 1)` on the 종신연금형 (ω = 120), its last row the last month of
age ω. All nine points are new business, projected from issue: frames of 972 months (points
1, 2, 7, 8, 9), 912 (3), 660 (4), 480 (5) and 240 (6), 7,152 rows, with the 연금개시일 `n` at
300, 300, 240, 420, 360, 60, 300, 300 and 324. S has no in-force mechanism: no
`duration_inforce`, no `proj_start()`, no `*_init` column, and `pols_if_init()` returns the
literal 1.0. S is two chassis joined at `n`. The deferral runs monthly: the count three cells
a month (`pols_if`, `pols_if_at(AFT_DECR)`, `pols_if_at(BEF_LAPSE)`), the 계약자적립액 three
(`av_pp`, `av_pp_at(AFT_INT)`, `av_pp_at(AFT_PREM)`), and `lives_if`, `cum_prem_pp`,
`loan_pp` and `div_acc_pp` one each. The payout is a closed form on `pols_if(n)`, read back
from every payout month, times `max(1{guarantee}, lives_if(t) / lives_if(n))` on the life
form. The fund is an account with no survivorship release, credited at `max(공시이율,
최저보증이율)`; the 공시이율 is a step function of policy year read by the point's
`rate_scenario`. A scratch E prototype (a copy of the model folder, rewritten on the valuation
clock) restated S 287 times: 103 on the shipped points, 113 with every module on and 71 on 11
variants. Carrying the states below, it reproduced S from each restated month in every
report column and state cell to 9.1e-13, over 18.96 million values. Each state dropped
passes every S check but one, and those that reach the 연금연액 move it by 0.23 to 84 %.

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`) and `duration_mth`.
Each is S's state entering month `d`, before any month-`d` event. A switch, a 납입완료, a
draw or the 계약체결비용's end falling at the valuation date is month 0's first event.
- **On a point in the deferral** (`d ≤ n`):
  - `av_pp_init` (a): S's `av_pp(d)`, the fund at `BEF_PREM`; 0 at issue, as S's `AV(0)`.
    It is blank past the switch, where S's fund is 0 and nothing reads it. The fund rolls
    monthly, so no `_prev_anniv_init` instant is needed. Dropped on point 1 at 60, 240 or
    299, F and B fall 25.06 % and deaths and surrenders 35 to 100 %, every check True.
  - `cum_prem_pp_init` (a, with a K14 edge): S's `cum_prem_pp(d)`, basic and additional
    premiums paid. It is the base of the 100.1 % floor at `n`, and `result_pols` publishes it
    in both phases, so it is required on every point in force. It is derivable on S's points
    (level premiums), but a holiday's months come from the model-wide `holiday_start_year`:
    moved from 8 to 10, S rebuilds point 9's `cum_prem_pp(110)` ₩7,000,000 higher and its
    `av_pp(110)` 13.87 % higher. Dropped on point 6, whose floor binds, F and B fall 1.52 %.
  - `loan_pp_init` (a): S's `loan_pp(d)`, on a loan point valued after the draw
    (`12 loan_draw_year < d ≤ n`). A valuation in the draw month draws in month 0. Dropped on
    point 9 at 200 or 323, B rises 72.64 %, every check True.
  - `div_acc_pp_init` (a): S's `div_acc_pp(d)`, on a 배당 point valued at `1 ≤ d ≤ n`. It is
    the declared-dividend history added to the fund as an 증액연금 at `n`. Dropped, B falls
    2.31 % (point 9 at 200) to 5.54 % (at 323).
- **On every point in force:** `lives_if_init` (a), S's `lives_if(d)`, 1 at issue. In the
  deferral only the published column reads it. In the payout it opens the survival chain
  whose ratio runs the life form off.
- **On a point in payout** (`d > n`), each history (b, K14) in DIA's frozen-weight shape. A
  valuation at `n` strikes them in month 0 from the deferral state.
  - `annuity_amount_pp_init`, B. It was struck from F, the 공시이율 at `n`, the vintage's
    table and θ, and S rebuilds it from today's References. At a declared rate 1 % higher,
    S's B is 35.30 % (point 1), 40.66 % (4) and 43.39 % (9) higher. At 0.5 % lower it is
    14.41, 15.79 and 17.02 % lower. θ at 0.6 % takes 0.10 % off it, and the issue table
    × 0.9 takes 1.95 % (1) and 2.07 % (9).
  - `annuity_fund_net_pp_init`, the 평가액 F + dividends − loan at `n`. Unlike jplib's
    Annuity, a formula reads the fund in payout: `annuity_limit_pp(t)` reads it every payout
    month, for `result_tax` and `check_annuity_limit`.
  - `surv_to_payout_init` (a): S's `lives_if(n)`, on a life-form point valued inside the
    guarantee (`n < d < n + 12g`), where `max(1, L(t) / L(n))` reads it after the guarantee.
    Past the guarantee the ratio reads `lives_if_init`, `policy_count` being the survivors,
    so `pols_if` stays `BEF_DECR` (jplib's Annuity form). Replaced by `L(d)`, the count after
    the guarantee is 0.024 % high (point 1 at 301) and 4.38 % high (at 419).
  - `mort_table_struck`: the table B was struck on, which also runs the payout decrement, on
    a `ratchet` point valued after `n`. S re-runs the ratchet from today's tables and the
    공시이율 at `n`, which on the valuation clock lies before `t = 0`. With a revised vintage
    heavier than the issue one, S strikes `annuitant_revised` on point 9: B 2.91 % higher, and
    the in-force 4.46 % lower at 600 and 21.85 % lower at 800.
- **The basis fixed at issue** (H3, K17), as model-point columns equal to S's on every
  generated row:
  - `mort_table_issue`, the 연금사망률 filed at 가입. A point struck on the other vintage
    pays 2.97 % less (S's points 1 and 7).
  - `guar_ladder`, the 최저보증이율 ladder. It goes by 판매개시일, with two ladders side by
    side on one shelf [S13] and seven observed. On the floor scenario, [S9]'s 2.0 / 1.5 %
    ladder moves point 1's F 16.31 % and B 38.01 %. On point 6, whose 100.1 % floor binds on
    the shipped ladder, it moves F 0.37 % and B 7.73 %.
  - The charges (1.5 % for 7 years, 3 % / 0.67 %, 2 % on the 추가납입, θ 0.5 %, the 100.1 %
    ratio) are one product's published schedule. They are left model-wide (decisions).
- **The declared-rate path** (D7), (c) a companion: `decl_path_id` names the row's path in
  `decl_rate_table_sec.csv`, keyed `(decl_path_id, from_mth)`. It holds S's three scenarios
  on the valuation clock (`from_mth = 12 from_year`) and each restated or future row's copy,
  re-based by `shift_months` (`base-M125`, `hybrid-F13`), as FXWholeLife's
  `fx_path_sec.csv`. A copy holds S's rows from `d` on (one or two here), so S's file
  decides its length; the array is sized to a `read_last_mth` the References decide (M8).
  The hybrid's 3.5 % 확정이율 for five contract years [S11] travels inside the copy.
- **No column**, (d) derivable or never read:
  - the payments to date: death in the guarantee is continuation at 100 % [std];
  - the attained age: 보험나이 steps on the 계약해당일, so `age(t) = x + duration(t)`;
  - the factors and F: read only at `n`;
  - the 연금수령연차 and the tax credit: by age and by year;
  - a cohort share: nothing reads a count ratio.

*E — rebase* (R1a): 70 sites in 48 cells, by a scan of every formula against the hand list.
The 13 `range(proj_len())` loops stand.
- *Frame:* `proj_len()`, now S's frame from issue less `duration_mth_init()`, and
  `pols_if`'s `t < 0 or t >= proj_len()`.
- *Clock* (`duration_mth(t)`, `duration(t)`):
  - `policy_year`, `age` and `min_guar_rate`'s `t // 12`;
  - `lapse_rate` (3) and `mort_rate_mth`'s `t % 12`, the terminal year's
    `1 / (12 − t mod 12)`;
  - `acq_charge_rate` (`t < 84`), `maint_charge_rate`, `on_holiday` (both bounds) and
    `prem_paying`;
  - `charge_from_av_pp` (2), `surr_chg_pp`'s `t / 12.0`, `cv_pp` and `db_pp`;
  - `loan_pp` (`t > n`, `t < 180`, `t == 180`), `div_credit_pp`, `annuity_pp` (2) and
    `pols_death` (2);
  - `pols_lapse`, `pols_maturity`, `claim_expenses` and the maintenance level in
    `expenses`;
  - `commissions`' `12 <= t < prem_end`, `policy_loans`' `t != 180`, `pension_tax_rate` and
    `annuity_limit_pp`;
  - the residuals' phase tests: `av_roll_fwd`, `cv_floor`, `min_fund`, `annuity_total` (2)
    and `annuity_limit`'s `t % 12 != n % 12`.
- *Bases:* `av_pp`, `cum_prem_pp`, `div_acc_pp` and `lives_if` at `t <= 0`, and `pols_if` at
  `t == 0`, move to `t_entry()` and the opening state. Acquisition and the initial commission
  at `t == 0` move to `pols_new_biz(t)`.
- *The switch read as `t`* (R1a with R2): `min_fund_pp`'s `cum_prem_pp(n)`,
  `annuity_fund_pp`'s `av_pp(n)`, `annuity_fund_net_pp`'s `div_acc_pp(n)` and `loan_pp(n)`,
  both factors' `credit_rate(n)`, `pols_if`'s `pols_if(n)` and `lives_if(n)`,
  `check_min_fund`'s `cum_prem_pp(n)` and `check_annuity_total`'s `range(n, n + 12y)`. Each
  becomes valuation month `n − d0` on a point valued at or before the switch and a history
  column past it. The payout count is read at `max(n, t_entry)` (R2).
- *A loop over policy months:* `surr_chg_cap_pp`'s `range(12m)` reads `acq_charge_rate(s)`
  and `maint_charge_rate(s)` with `s` passed as `t`. It becomes `_pm(s)` cells, or a value
  `Data` builds.
- *Counts:* the roll-forward's `pols_if(t + 1)` holds next month's new business. Undone in
  the prototype, a row issued 13 months on fails with a residual of −1.0 at `t = 12`. It
  reads `pols_if_at(t + 1, BEF_NB)`, as do `pols_if_at(AFT_DECR)` and `pols_death` in
  payout.
- *Clock moves* (D7): `decl_rate`'s `t // 12` becomes the row's path at `t`.
  `inflation_factor`'s `(1 + π)^(t // 12)` keeps S's text and now reads the valuation clock.
- *A cycle the prototype met:* under `ratchet` the life form's frame reads the annuity
  factors (`proj_years → omega_age(mort_table_name()) → annuity_due_factor_on →
  credit_rate(n)`). A rate cell guarded by `is_active(t)` therefore recursed through
  `proj_len()` (`RecursionError`). A cell the frame reads takes the issue guard,
  `duration_mth(t) < 0`, or `end_mth()` reads ω without the ratchet (both vintages' ω is
  120).
- *Before issue,* where `is_active(t)` guards. At `t = −5`, S's `prem_paying` is True, so
  `tax_credit_pp` is ₩82,500 and `prem_to_av_pp` ₩477,500. Point 8's `surr_chg_pp` is
  ₩520,200, `annuity_year_no` is 1 and `lives_if` 1.0, and `mort_rate` reads age 39.
  `lapse_rate`, `decl_rate` and `min_guar_rate` raise an empty `max()`.

*E — inputs, counts and caps.*
- *Clocks* (D7):
  - On the valuation clock: expense inflation and the 공시이율 path (above). At the shipped
    2 %, S's expense at month 300 is 1.6406 times the row's month 0, 1.02^25, so the splice
    holds π at 0. `div_int_rate` is flat. There is no FX, index or improvement path.
  - On the policy clock: the ladder, the charges, the lapse vector by segment and year,
    mortality by 보험나이, the 해지공제액's run-off, the holiday and the loan's draw, the tax
    bands and the 연금수령연차.
- *Counts:* S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE` and `AFT_DECR`, plus `BEF_NB`. That is
  one cell a month in the deferral and a closed form in payout. Acquisition (₩200,000) and
  the initial commission are charged on `pols_new_biz(t)`. S charges both per policy on
  `pols_if(0)`, so T1 holds at any count. No closing `pols_if`.
- *Caps:* one cap is written bound first: `mort_rate` (Projection line 885),
  `min(1.0, mort_be_factor() * mort_rate_base(t))`.
  - It binds in 72 months, the terminal year of the six life points.
  - M0 writes it `min(…, 1.0)`, bit for bit on 214,560 report values.
  - A blank `mort_be_factor` reads as certain death in S and stays NaN in M0's order.
- *Value first already:* `surr_chg_pp`'s `min(raw, cap)`, `loan_pp`'s `min(loan (1 + i),
  cv)`, `tax_credit_pp`'s `min` and `credit_rate`'s `max(decl, guar)`. The last loses a NaN
  guarantee: on the floor point with the first band blank, the credited rate is 0.0, every
  check True.
- *Floors bound first,* kept in S's order and tested for NaN first in SEC: `cv_pp` (1150),
  `cv_pp_net` (1160), `db_pp_net` (1180), `annuity_fund_net_pp` (1274), `surr_chg_pp`'s
  run-off (1131), `surr_chg_cap_pp` (1113), `pols_death` (1473), `pols_if`'s
  `max(guaranteed, ratio)` (1417), the life factor's `max(1{j < g}, surv)` (1325) and
  `mort_rate_law`'s age (839).
- *Uncapped:*
  - a lapse rate of 1.5 gives complex counts and a `TypeError` naming nothing; at 1.0 the
    point empties in its first year, every check True;
  - a negative table rate is caught by `check_mort_law`;
  - `loan_draw_frac` 1.5 draws ₩153.2m against a 해약환급금 of ₩102.1m in the draw month,
    which is uncapped, every check True;
  - a negative `div_rate` or `surr_chg_rate` passes (the latter puts the 해약환급금
    ₩2,250,000 above the fund at 24);
  - a credited rate below −1 goes complex.
- *Flags:* `min_fund_on`, `loan_on` and `par` are read with `bool()`.
  - A blank `loan_on` on point 1 draws ₩51.1m at 180, and the net_cf total is −₩32.94m
    against −₩66.45m, every check True. One text value in the column makes `"0"` read True,
    with the same effect.
  - A blank `par` moves the 별표 14 coefficient from 3 to 4 % (cap ₩2,091,228.72 against
    ₩1,421,988.72).
  - `div_rate()`'s `if v and not par()` reads a blank as a declared dividend, and raises "a
    dividend declared on a 무배당 contract".
- *Shares of the issued cohort:* none, so no `cohort_frac_init`.

*Splice months:*
- Point 1: 1, 11 to 13 (first anniversary), 59 to 61 (ladder 1.25 → 1.00), 83 to 85 (the
  계약체결비용 ends), 119 to 121 (ladder to 0.50, lapse 1.5 %), 239 to 241 (납입완료), 299 to
  301 (the switch), 419 to 421 (the guarantee's end), 959, 960, 965 and 971 (the terminal
  year's spread).
- Point 2 (female): 100, 300, 301, 420, 500.
- Point 3 (no gap, g = 20): 1, 239 to 241, 479 to 481, 911.
- Point 4: 239 to 241, 419 to 421, 600, 659 (its last instalment).
- Point 5: 119 to 121, 359 to 361, 479.
- Point 6 (the floor binds): 1, 12, 59 to 61, 120, 239.
- Point 7: 150, 299 to 301, 500, 971.
- Point 8 (hybrid, additional premium, front-end charge): 6, 11 to 13, 30, 48, 59 to 61 (the
  3.5 % and the charge end), 84, 239, 240, 299 to 301.
- Point 9: 95 to 97 and 119 to 121 (the holiday), 179 to 181 (the draw), 200, 263 to 265,
  323 to 325, 443 to 445 and 971.
- With every module on, also 179 to 181 (the draw) on points 1 and 3, and 180 and 181 on 4
  and 5.
- Future rows 1, 7, 13 and 25 months on.

*Variants*, each a change of S's columns or tables:
- every module on every point: loan, 배당 at 0.2 %, a 해지공제액 of 8.67 %, additional premium
  and commissions of 5 % / 2 %;
- the ratchet in the money (the revised vintage at κ 1.15);
- the loan at its cap (drawn whole at year 21; S's cap binds on no shipped or modules-on
  point);
- the 해지공제액 at its 별표 14 cap (`surr_chg_rate` 0.5);
- the certain form with a holiday;
- no guarantee;
- the floor scenario on the life form;
- the female ratchet with the floor on;
- `commencement` with g = 20;
- issue age 0 (the longest life cover), and 0 to 80 with a three-year holiday (the longest
  deferral);
- the hybrid path on the certain form.

*C:*
- *Arrays:*
  - `mort_table` becomes `[table × sex, age − first]`, ages 0 to 119, with ω an int per row
    from the anchor table, tested first, as S's reader is.
  - The law's five parameters per `(table, sex)`.
  - The lapse steps (keys 0, 1, 2, 3, 5, 10) become rows read by a loop, plus the paid-up
    and in-payment rates.
  - The paths become `[path, month]`, step-filled to a `read_last_mth` the References
    decide (M8's rule).
  - The ladder becomes `[ladder, year]` steps.
  - The pricing, expense and tax items become scalars, with `acq_charge_years`,
    `surr_chg_years`, `loan_draw_year`, `holiday_start_year` and the 연금수령 limbs as ints
    (S compares floats and calls `int()` per call).
- *Decodes:* `sex`, `payout_form` (to `is_life_form`), `mort_vintage`, `lapse_basis`, the
  path and the table keys become codes. The three flags become int64 by value.
- *Codes:*
  - Timings: `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3, then the fund's
    `BEF_PREM` 4, `AFT_PREM` 5, `AFT_INT` 6.
  - Kinds: `ANNUITY` 0, `DEATH` 1, `LAPSE` 2, `ALL` 3.
  - `mort_table_name()` returns a table code (R10, a T1 exemption).
- *Sums:*
  - `claims(t, None)`: at most two kinds are non-zero in each of 7,152 months, with every
    module off and with every module on. Left to right equals `sum` in every month, so the
    total is written left to right.
  - `check_annuity_limit_resid`'s 12 instalments, a per-`t` residual that compiles: left to
    right parts from `sum` at 249 of 379 payout anniversaries, and a Neumaier loop at none.
  - `surr_chg_cap_pp`'s 별표 14 주6 deduction: left to right parts on points 3 and 6, and
    Neumaier on none. Its loading sum parts nowhere. Both are compensated and held by
    `float.hex`.
  - On Python 3.11, whose `sum` is plain, the compensated loops part from S's `sum`
    instead (the floors under `if not SUM_COMPENSATES`).
- *Python in projection cells:*
  - pandas reads per call in `model_point`, `pricing_basis`, `expense_basis`, `tax_basis`,
    `decl_rate`, `min_guar_rate`, `lapse_rate`, `omega_age`, `mort_anchor` and
    `mort_rate_at_age`;
  - generators: three `max(k for k …)`, `surr_chg_cap_pp`'s two sums, `claims`' total and
    the limit's 12 instalments;
  - `math.exp` and two `round(·, 8)` in `mort_rate_law`, read by `check_mort_law_resid`.
    `Data` can read every one of its parameters; jplib's Annuity kept its graduated rate in
    the cell under `"python_calls"`;
  - text accessors, and cells of a text parameter (`item`, `table`);
  - no float parameter, and no keyword call outside the readers and reports.
- *Caches,* from product-spec (issue age 0 to Y − m, Y 55 to 80, `h` ≤ 3, ω 120):
  - `t`: 12 × 121 + 120 + 2 = 1,574, at issue age 0 on the life form.
  - `(t, timing)` and `(t, kind)`: one inner width, 7.
  - `(table, x)`: 2 × 121.
  - A policy month `s` to 1,452, where `_pm(s)` cells replace the loop.
- *Bounds S leaves open:*
  - issue age −1 raises `KeyError` on the table key, and 0 projects 1,452 rows;
  - `defer_gap_y` −5 annuitises at 180 while premiums run to 240 (₩352,543.80 at `n + 12`),
    every check True;
  - `k` 0 divides by zero, naming nothing;
  - `g` past ω fails the roll-forward;
  - the composite menus (k 10 / 15 / 20, g 10 / 20) are not enforced;
  - nor is a premium above 0, a non-negative `surr_chg_rate` or `div_rate`, frequencies of 12,
    `surr_chg_years ≥ 2` (1 divides by zero) or `loan_draw_frac ≤ 1`;
  - `int()` truncates.
- *Never reached* by the reports and checks: `policy_year`, `prem_freq`, `prem_int_rate`.
- *The stack:*
  - E's deepest cold chain is the survival at issue age 0: `lives_if(1451)` runs 1,457 deep
    and `net_cf` 1,460 (1,452 + 8), issued now or 120 months on.
  - At 240 bytes a level that is 342 KiB, and at Annuity's measured 220 to 226 bytes 314 to
    322 KiB: under 1 MiB by 3.0 to 3.3×, but at M12's 320 KiB landing bound. So measure at C
    first, and block the survival chain by policy year if it lies over.

*S's own defects met:*
- *Blank and text flags:* `bool()` reads a blank flag as True. A blank `loan_on` draws a
  loan, every check passing, and text in a flag column makes `"0"` True. `div_rate()` reads a
  blank as a dividend. `int(nan)` raises naming nothing.
- *Uncapped inputs and unenforced bounds:* `loan_draw_frac` above 1, a negative `div_rate` or
  `surr_chg_rate`, a negative gap, `k` 0 and `surr_chg_years` 1 all pass S's checks or raise
  without a name. `Data` validates nothing.
- *Four tautological checks:* `check_cv_floor`, `check_surr_chg_cap`, `check_min_fund` and
  `check_annuity_total`'s residual restate their own cells, so they fail only on a NaN.
  `check_annuity_total` sums `annuity_pp` past the frame.
- *Check tolerances not scaled by the count:* `check_pols_roll_fwd` fails from 10⁶ policies
  (1.12e-10 against 1e-10). `check_net_cf`, scaled by the premium, fails at 10⁶ on point 9
  (0.0039 against 6.0e-4) and 10⁸ on point 1.
- *Dividends compounding past the switch:* `div_acc_pp` compounds on after `n`, read by
  nothing: ₩5,428,967.54 at 324 on point 9 becomes ₩17,093,044.10 at 971. S's
  `annuity_freq` prices the factor while `annuity_pp` always pays B / 12, and `prem_freq` is
  read by nothing.
- *Kept, refused or recorded:*
  - No golden pins a defect, so none moves a number S's goldens fix.
  - `div_acc_pp` past `n` is kept, recorded, and compared by T2 to the switch.
  - The rest are refused in SEC alone (§9 item 7).

*Names:* none. The search covered 125 terms, 214 spellings, every cell of the nine CSVs
(3,074 cells): NFKC-folded, case-insensitive, short tokens as whole words. The terms were the
publishers, brands and products of S1 to S20 (ABL, 한화, 삼성, NH농협, 우체국, 현대해상,
교보, AIA, KDB, DB, 하나, 교보라이프플래닛), their document codes (PA474, 1772-029,
08L03014230, L42014209M, P210061, CM106N, Form 107) and the news and database hosts. The
scenario key `hybrid` describes the design and echoes [S11]'s product name.

*S tests:* with a `model_point_table_sec.csv` and a `decl_rate_table_sec.csv` beside the
model, measured on a scratch copy, three fail:
- `test_inputs_live_beside_the_model`, the exact nine CSVs;
- the conventions' `test_every_csv_beside_the_model_is_actually_read[Pension_KR_S]`;
- `test_every_assumption_csv_carries_provenance[Pension_KR_S]`: the SEC table has no
  `provenance`, as S's has none, so `PROVENANCE_EXEMPT` must name it.

A companion copying S's `provenance` passes both provenance tests: every copied cell begins
with S's tag, and the generator must prefix nothing. The `_S` suffix, `point_id`
(`idx` at EC) and the exact `INPUT_FILES` fail for an SEC entry. `alt_model_points` (four
tests) and the swap test write CSVs beside the shipped model and remove them in `finally`.
`pension_savings` is unique across libraries.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx
0.33.0, pandas 3.0.5. The load was 1.2 for S's timing, and 5 to 9 later beside other
analyses.

- *S's run:*
  - The read takes 0.23 s. The nine points through three reports and nine checks take
    6.38 s (peak 589 MiB): 7,152 rows, every check True.
  - Cache entries per point: 52,334 on the 972-month points (52,681 on point 9) and 12,852
    on point 6.
  - `test_pension_savings_kr.py`: 142 passed in 16.05 s. Pension's conventions: 29 passed
    and 1 skipped in 13.63 s.
- *S's cold depths:*
  - `net_cf(T − 1)`: 976 on points 1, 2, 7 and 8 (the survival, 972 + 4); 916 (3); 1,272
    (4: the fund, 3 × 420 + 12); 1,092 (5); 192 (6); 984 (9).
  - At issue age 0: 2,352 to 65, 2,892 to 80, and 3,000 to 80 with the holiday, on both
    forms.
  - Heads on point 1: `lives_if(971)` 978, `pols_if(300)` 906, `av_pp(300)` 905,
    `annuity_amount_pp()` 908, `div_acc_pp(300)` 308, `cum_prem_pp(300)` 302, `net_cf(0)`
    11, and point 9's `loan_pp(324)` 691.
- *E's cold depths,* one cell a month:
  - `net_cf(T − 1)`: 980 on the anchor twin; 1,460 at issue age 0, now and issued 120 on;
    1,011 at the longest deferral; 682 in force at 300 or 301.
  - `lives_if` 1,457. Beyond its chain, the count runs 6, the fund 4 and B 7; no head runs
    more than 11.
  - The ascending sweep needs `n − t_entry + 10` (310 to 1,006): `result_cf`'s annuity
    column reads the fund cold at the switch, as in S.
- *Restatement,* π at 0 in both models (largest relative difference in any report column
  or state cell):

  | Pass | Rows (twins, derived, future) | Values | Largest | Time, peak |
  |---|---|---|---|---|
  | shipped | 118 (9, 103, 6) | 6,585,131 | 9.12e-13 | 270 s, 2,176 MiB |
  | every module on | 128 (9, 113, 6) | 7,167,581 | 9.12e-13 | 327 s, 741 MiB |
  | 11 variants | 85 (11, 71, 3) | 5,210,570 | 7.65e-13 | 305 s + 23 s, 747 MiB |

  - Twins and futures match bit for bit, with zeros before issue. The largest difference is
    point 9's last row, `policy_count × L(t) / L(d)` against `pols_if(n) × L(t) / L(n)`.
  - `div_acc_pp` past the switch is set aside (relative difference 1).
  - With every module on, 44 rows are bit for bit, over 66,886 derived months.
  - An unchunked first attempt peaked at 7,457 MiB.
- *Each state dropped:*

  | State dropped | Point, d | Effect | Checks |
  |---|---|---|---|
  | `av_pp_init` | 1 at 60 / 240 / 299 | F, B −25.06 %; deaths −35 % / −100 % | all True |
  | `cum_prem_pp_init` | 6 at 12, 59; 1 at 120 | F, B −1.52 %; column only | all True |
  | `lives_if_init` | 1 at 120 / 301 / 500 | column +0.92 %; count +3.57 %; column +14.99 % | at 301 the roll-forward |
  | `surv_to_payout_init` | 1 at 301 / 419 | count after the guarantee +0.024 % / +4.38 % | all True |
  | `loan_pp_init` | 9 at 200, 323; 1 at 240 (on) | B +72.64 %, +84.26 % | all True |
  | `div_acc_pp_init` | 9 at 200 / 323; 1 at 240 (on) | B −2.31 %, −5.54 %, −3.81 % | all True |
- *K14 and H3* (above): S rebuilds B by up to 43.39 % at a declared rate 1 % higher. Under a
  heavier revised vintage, S re-strikes the table, moving the in-force 21.85 % at 800. A
  holiday or draw dated by today's pricing table moves `cum_prem_pp` by ₩7,000,000, and moves
  `loan_pp(200)` from ₩47,225,183 to 0 (B −6.47 %).
- *Faults undone in the prototype,* each passing S's checks:
  - `t % 12` in the terminal year, valued at 965: the count 31 % high at month 3;
  - the hybrid path read as from issue, valued at 30: the fund at the switch 1.22 % high;
  - the roll-forward's `pols_if(t + 1)`: −1.0 on a future row.

#### For the orchestrator (not for the plan)

- **Analogue:** jplib's `Annuity_JP_SEC` for the two phases (B struck at the switch, the
  survival at the switch, the payout count at `max(n, t_entry)`, the basis per point). Its
  departures here:
  - the fund rolls monthly, with no anniversary instant;
  - no APL, and no loan in payout;
  - a formula (the 연금수령한도) reads F in payout;
  - the vintage ratchet is history;
  - the 공시이율 path moves to the valuation clock as FXWholeLife's FX path.

  uslib's `MYGA_US_SEC` is the precedent for the declared rate on the valuation clock, and
  `DIA_US_SEC` for the frozen weights.
- **SecSpec:**
  - `derived`, each pair with its reason:
    - Point 1: (1, 12) the first anniversary; (1, 84) the 계약체결비용 ends in month 0;
      (1, 125) past the ladder's last step; (1, 240) 납입완료 in month 0; (1, 299) the last
      surrender month, paid CV(300); (1, 300) the switch in month 0; (1, 301) payout inside
      the guarantee; (1, 420) the first month past it; (1, 965) the terminal year.
    - Points 2 to 5: (2, 301) the female life form in payout; (3, 240) no gap, 납입완료 and
      the switch at once; (3, 481) past a 20-year guarantee; (4, 421) certain in payout;
      (4, 659) its last instalment and `pols_maturity`; (5, 125) the savings vector; (5, 361)
      certain, with the limit applying (연차 6).
    - Points 6 to 8: (6, 30) credited at the 1.25 % floor; (6, 60) the 100.1 % floor binding
      in month 0; (6, 61) the limit at 12 %; (7, 301) the commencement vintage in payout;
      (8, 30) inside the 3.5 % and the charge's run-off; (8, 61) past both.
    - Point 9: (9, 100) in the holiday; (9, 180) the draw in month 0; (9, 200) the loan and
      dividends carried; (9, 324) the switch with both netted and no floor; (9, 325) payout
      under the ratchet; (9, 444) the guarantee's end.
  - `future`: (8, 13), the hybrid path re-based; (9, 25), every module.
  - `state`: `lives_if_init`, `av_pp_init`, `cum_prem_pp_init`, `loan_pp_init`,
    `div_acc_pp_init`, `annuity_amount_pp_init`, `annuity_fund_net_pp_init`,
    `surv_to_payout_init`, `mort_table_struck` and `decl_path_id` (`{scenario}-M{d}`).
  - `twin_state`: `mort_table_issue`, `guar_ladder` and `decl_path_id`. `future_state`:
    `decl_path_id` `{scenario}-F{k}`.
  - `companions`: `decl_rate_table_sec.csv`, and `guar_rate_table_sec.csv` (`guar_ladder`,
    `from_year`), each copying S's `provenance` verbatim.
  - `exempt`: `result_pols` (gains `pols_new_biz`) and `mort_table_name` (a code at EC).
    At EC also the text-parameter cells as `"engine"` cells.
- **M0 item 0:**
  - `mort_rate`, line 885, bound second.
  - A `pols_if_init` column, 1.0 on every point, read by `pols_if_init()` (now the literal at
    lines 1386 to 1388).
  - `test_inputs_live_beside_the_model` (line 2334) to the subset form, the conventions'
    port and `PROVENANCE_EXEMPT`.
  - Optionally, `alt_model_points` and the swap test onto a temporary copy.
  - No rename.
- **Decisions,** each with the recommendation:
  - (1) The 공시이율 path on the valuation clock, re-based per row (FX form). *Recommended.*
    The alternative splits the hybrid's 확정이율 into a per-point policy-clock schedule.
  - (2) The ladder and the issue vintage as the point's; the charges, θ and the 100.1 %
    ratio model-wide (one product's schedule); the loan rate model-wide ([std], no cohort
    evidence). *Recommended.*
  - (3) Payout history as columns: B, the 평가액, L(n) and the struck table. *Recommended.*
  - (4) `div_acc_pp` past the switch blank on payout rows, T2 to the switch, S's defect
    recorded (jplib's D8). *Recommended.*
  - (5) `issue_age_min` 0, the composite's `0 ~ (Y − m)`; 19 [S11] would cut `t` to 1,346.
    *Recommended: 0.*
  - (6) Measure the survival chain's compiled stack before landing C. *Recommended.*
  - (7) The holiday's start and the loan's draw year stay model-wide, as jplib kept
    `loan_draw_year`, the carried balances K14-tested. *Recommended.*
  - (8) Refuse frequencies other than 12. *Recommended.*
  - (9) Keep the `hybrid` key. *Recommended.*
- **Not explained:** why `prem_freq` is read by nothing; and why `annuity_pp` ignores
  `annuity_freq`.
