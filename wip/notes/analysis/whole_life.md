### 6.2 Whole life (종신보험) — `WholeLife_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, monthly: `t = 0` is the first policy month, the frame
`0 .. proj_len() − 1`, `proj_len() = 12 (ω − x + 1)` with ω = 115, the shipped table's
terminal age for both sexes. The terminal year is a projected year: `mort_rate_mth(t)` spreads
its certain death as `1 / (12 − t mod 12)`, so `pols_if(T) = 0` and a frame ends with no rows
of zeros (but under a `mort_be_factor` above 1.1145, *S's own defects*). The values sit on a
second index, the month-end `d = 0 … proj_len()`: `pol_val_pp(d)`, `surr_chg_pp(d)`,
`cv_std_pp(d)`, `cv_pp(d)`, `cum_prem_pp(d)`, `loan_pp(d)` and their companions; the flows of
month `t` read `d = t`, the loan every benefit is net of, and `d = t + 1`, the value a
surrender or a 감액 is paid. All ten points are new business, projected from issue: 912 months
on five (points 1, 2, 3, 6 and 8), 852 on two (7, 9), 1,032 (4), 792 (10) and 612 (5). S has
no in-force mechanism: no `duration_inforce`, no `proj_start()`, and `pols_if_init()` returns
the literal 1.0 (line 671). So E adds running in force from nothing.

In its place, a scratch E prototype (S read and rewritten in memory: 42 of S's 117 cells
re-set, two of them to S's own text, and 13 added) restated S's ten points, six variants and
nine copies of S's points with every module on, at 272 in-force months, beside 25 twins and 25
future rows. Carrying the five states below, it reproduced S **bit for bit**: all 12,220,161
values compared (every `result_cf()` and `result_pols()` column, every value cell at the
month-end, the loan and the draw, the count at every timing, the three kinds of claim and
their total) equal to S's, every residual within 3.2e-15 of S's, and all nine checks True on
all 322 rows. T1 in full, every key S caches after its sweep, found no difference on four
twins, point 1 in both forms (283,187 keys). Each state dropped still passes every check S
has, but where noted:
- without the waived strand, point 7 restated at 240 runs 7.70 % low in force, death claims
  and surrenders, in every month, and variant 101 at 600 runs 16.0 % low;
- without the 보험계약대출, point 6 restated a month after its draw pays deaths 9.0 % or more
  high and surrenders 32 % or more high, and from 871, where the loan has passed the sum
  assured, pays every claim S pays nothing;
- without the account, surrenders are paid nothing but point 8's bonus; S's prospective check
  catches it on a 금리확정형 point and, defined as 0 on a 금리연동형 one, passes it there;
- without the 부활 pipeline, point 10 restated at 180 runs 0.07 % to 0.84 % low in force and in
  claims.

And S compounds the loan, and on a 금리연동형 point the account, from issue at today's
References, which no splice can see (K14): a loan carried from a 2.5 % 가산금리 is 16.5 % above
the balance today's 1.5 % rebuilds, and an account carried from a declared 3.5 % 8.5 % above
the one today's 2.75 % rebuilds. And S holds the 예정이율, which fixes every value, as one
Reference for the whole block (H3): a contract issued at 5.0 % projected at the shipped 2.50 %
carries its 계약자적립액 at 납입완료 75.6 % high and pays 42.9 % more in surrenders.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`, at the start of month 0, before any month-0 event, the 부활 at the start of
month `d` among them, as IncomeTerm's pipeline settled it (JPLIB-SEC-PLAN.md §6.2,
*Record — M15*: "`policy_count` is measured before month d's reinstatements").
- `policy_count` (a): the **paying** cohort entering month `d` before its 부활, S's
  `pols_pay_exp(d − 1) (1 − q^m(d − 1)) (1 − w^m(d − 1))`, the first term of S's
  `pols_if_pay(d)` before it adds `pols_reinstate(d)`, so that `pols_if_pay(t_entry())` adds
  month 0's 부활 to it bit for bit. 1 on a twin, its `pols_if_init()`.
- `pols_waived_init` (a): S's `pols_waived(d)`, the 보험료 납입면제 strand, a second count
  beside `policy_count`, as Endowment_JP_SEC's waived strand is. It pays no premium, is paid
  every benefit and carries the paying strand's decrements. 0 where `waiver_rate` is 0. S
  reads no share of the issued cohort anywhere (no selective lapse, no ratio to
  `pols_if_init()`), so no `cohort_frac_init` is needed.
- `loan_pp_init` (a), history (b): S's `loan_pp(d)`, the 보험계약대출 balance at the
  month-end opening month `d`, before month `d`'s draw: the balance every benefit of month 0
  is net of. One instant suffices. S nets each month's benefits off that month's opening
  balance, so there is no year-opening balance and no `_prev_anniv_init`, unlike jplib's
  WholeLife (§6.3). The draw at `12 (loan_year − 1)` is history once past. At `d =
  12 (loan_year − 1)` it is month 0's event, made at today's limit off today's `cv_pp(d)`, and
  before it the column is 0. S compounds the balance from the draw at today's
  `loan_int_rate()`, `acc_int_rate() + loan_spread`. That is a vintage rate. One carrier's
  가산금리 runs +1.50 % (2026), +1.90 % (2020–2024), +2.00 % (2018–2020), +2.50 % (2013–2018),
  and fixed 8.50 % and 10.00 % in the 2000s [S12]. On a 금리연동형 contract the base is each
  month's declared 공시이율. Its K14 test: S point 6 restated at 300 from S at a 2.5 %
  가산금리 carries ₩18,042,135.71 where today's 1.5 % rebuilds ₩15,480,771.09; from it the
  loan passes the sum assured at `d = 824`, not 871, and the frame's death claims run 11.4 %
  and its surrenders 10.4 % below what the rebuilt balance gives.
- `pol_val_init` (a), history (b) on 금리연동형: S's `pol_val_base_pp(d)`, the 계약자적립액 at
  month-end `d` on the issue 보험가입금액, before any 감액, which `sa_factor(d)` applies in both
  models. An extract holding the reduced account divides by `1 − reduce_frac` after the 감액
  anniversary. On a 금리확정형 point the account is a recursion on the basis fixed at issue,
  and derivable (d) once that basis is the point's own (below): rebuilt from issue at S's
  References on points 1 and 10 it is S's to the bit. On a 금리연동형 point it accrues at each
  month's declared 공시이율 floored at the 최저보증이율 [S5], a path S flattens into one column,
  and the account carried is its history: rebuilt from issue it is S's only because S's rate
  is flat. Its K14 test: S point 9 restated at 240 from S at a declared 3.5 % carries
  ₩58,700,991.17 where today's 2.75 % rebuilds ₩54,077,741.85, and the frame's surrenders run
  19.8 % above what the rebuilt account gives. The plan carries it on every point in force
  (*For the orchestrator*, decision 1). S's own prospective identity then holds a
  금리확정형 point's column to its basis at the valuation date, to `check_pol_val_prosp`'s
  tolerance, and refuses an account of another table edition rather than projecting it.
- **The basis fixed at issue** (H3), per point, as jplib's WholeLife holds `i_cv`,
  `acq_dedn_rate` and `i_std`:
  - `prem_int_rate`, the 예정이율. It fixes `P`, `P^m` and `P₂₀`, so the 표준해약공제액, the
    surrender charge and the account, and it is the loan rate's base on 금리확정형;
  - `min_guar_rate`, the 최저보증이율 of a 금리연동형 contract;
  - `loan_spread`, the 가산금리.

  S holds all three as References. The 예정이율 this product's sources disclose runs from 2.25 %
  to 2.75 % over 2021–2025 [S1] [S2] [S7] [S8], and one carrier's live loan rates run
  연 3.5 % to 10.5 % across its in-force book [S11], so contracts of 예정이율 5 % and more are
  in force. Point 1 issued at 3.5 % has `P^m` 26.5 % and the account at 납입완료 21.0 % below
  the shipped basis's, and at 5.0 % 51.8 % and 43.0 % below. So, projected at the shipped
  2.50 %, a 5.0 % contract carries its account at 납입완료 75.6 % high and pays 42.9 % more
  in surrenders over its frame (a 3.5 % one, 26.6 % and 16.5 %). On point 9 at a declared
  0.5 %, a 최저보증이율 of 1.5 % in place of 0.75 % raises the account at 240 by 8.2 % and the
  frame's surrenders by 20.2 %. The 별표 14 parameters (`surr_chg_*`) are the regulation in
  force at issue and stay References unless the owner decides otherwise. The mortality table
  stays the one file both models read, as jplib's does.
- **The 부활 pipeline** (c), the crux of the count. `pols_reinstate(t)` returns
  `reinstate_rate()` of month `t − 12`'s lapses to the paying cohort, so a point in force holds
  up to twelve months of lapses still to come back.
  - The companion is `reinstate_pipeline_sec.csv`, keyed `(point_id, lag)`, `lag = 1 ..
    min(12, d)`. Its column `pols_lapse_init` is S's `pols_lapse(d − lag)`: both strands'
    lapses, all of which return to the paying strand.
  - It is counted as the policies are, read by the count with no factor and scaled by T4.
    Each lag returns at `t = 12 − lag`, at the point's `reinstate_rate`, lag 12 being month
    0's 부활.
  - It is carried on reinstatement points alone. No share reads it, so it is carried once, in
    counts, never per policy in force: a point can count 0 in cover and still hold lapses to
    take back (§4, *Settled by Term's E step*).
  - Its width is S's literal 12-month lag, which S writes in three places (`pols_reinstate`'s
    `t < 12` and `t − 12`, `pols_surr`'s `t + 12`), not a Reference. So C sizes it 12.
- (d), derivable:
  - the attained age, the policy year and the premium months;
  - `sa_factor(d)`, from `reduce_year` and `reduce_frac`, a 감액 made before `d` among them;
  - `cum_prem_pp(d)` and `bonus_pp(d)`, from the premium column and the 감액, waived months
    counting as paid (S's deemed-paid rule). They are a deterministic schedule from issue, R2's
    loop at any key, since `bonus_pp` reads `cum_prem_pp(12m)` from a point valued after the
    bonus date;
  - `surr_chg_pp(d)` and `cv_mult(d)`, closed forms of `d`;
  - `P`, `P^m` and `P₂₀`, from the per-point basis and the table;
  - acquisition and the initial commission, charged at issue with no clawback;
  - the 14-day 납입최고, the suicide and contestability clocks and the 부활 arrears, which S
    does not monetize.

*E — rebase* (R1a): 56 sites in 36 cells read a policy month as `t`, or S's frame from issue
as `proj_len()`:
- *Clock and frame* (5 sites in 5 cells):
  - `policy_year`'s and `age`'s `t // 12`;
  - `proj_len()`, S's frame from issue, which becomes `end_mth()`, SEC's `proj_len()` being
    `end_mth() − duration_mth_init()`;
  - `mort_rate_mth`'s terminal-year `t % 12`, the UDD spread on the policy month;
  - `inflation_factor`'s `t // 12`, whose text stays and whose clock moves (D7).
- *S's frame read as `proj_len()` where it means the end of cover from issue* (5 in 5): the
  bounds of `epv_death_mth`, `annuity_due_mth`, `epv_death_acc_mth`, `annuity_due_acc_mth` and
  `pol_val_base_pp`. The count cells' `t >= proj_len()` keep their text: on the valuation clock
  it is the end of the frame.
- *Bases* (10 in 8):
  - `pols_if_pay`'s `t < 0` and `t == 0`, `pols_waived`'s `t < 1`, and `pols_if`'s and
    `waiver_rate`'s `t < 0`;
  - `premiums`' `t < 0` and `t >= prem_period_mths()`;
  - `pol_val_base_pp`'s and `loan_pp`'s `d <= 0`, which become a base at `d_base() =
    max(duration_mth_init(), 0)` reading the column;
  - `pols_if_init()`'s literal.
- *Contractual months on `t`* (5 in 5):
  - the bonus spike's `t == prem_period_mths() − 1` in `lapse_rate_mth`;
  - the 감액's `t != 12 reduce_year() − 1` in `claims`;
  - acquisition's and the initial commission's `t == 0` in `expenses` and `commissions`,
    which go on `pols_new_biz(t)`. S charges both per policy issued, so T1 holds at any count;
  - `check_acq_cost_cap_resid`'s `t != 0`.

  `loan_draw(t)` keeps its key, which S already uses as a policy month (`loan_pp` calls it at
  `d − 1`), renamed `u`.
- *Month-ends read off `t`* (9 in 5):
  - `sa_factor(t + 1)` in `sum_assured_at`, `premium_at_pp` and `premium_mth_at_pp`;
  - `loan_pp(t)` and `cv_pp(t + 1)` in the three kinds of `claims`, five reads;
  - `cum_prem_pp(d)`'s `premium_mth_at_pp(d − 1)`, a policy month passed to a cell of `t`,
    which reads `premium_mth_pp() sa_factor(d)` instead, the same float.
- *Look-backs and look-aheads* (7 in 4):
  - `pols_reinstate`'s `t < 12` and `t − 12`, which reads the pipeline before `t_entry()`;
  - `pols_surr`'s `pols_reinstate(t + 12)`, a count twelve months ahead (R2). It is rewritten
    as what it reads, `pols_lapse(t) − reinstate_rate() pols_lapse(t)` where
    `duration_mth(t) + 12 < end_mth()`, S's float;
  - the roll-forward's `pols_if(t + 1)`, which holds month `t + 1`'s new business;
  - `check_decrement_sum_resid`'s `range(t + 1)`, `range(1, t + 2)` and `pols_if(0)`, from
    `t_entry()`.
- *The month-end checks' ranges* (7 in 5): `check_pol_val_roll_fwd`, `check_pol_val_prosp`,
  `check_surr_chg_cap`, `check_cv_cliff` and `check_loan_roll_fwd` run over `d` from
  `d_base()` to `end_mth()`. `check_cv_cliff` holds two ranges and reads `cv_pp(12m)`, which
  on a point valued after 납입완료 lies before the base.
- *The report* (8 in 1): `result_val()` reads seven values at `t + 1` and the loan at `t`.

The prototype guards with `is_active(t)` what S gets wrong before issue on a future row:
`mort_rate` (an attained age below 15 raises `KeyError`), `lapse_rate_base` (policy year 0
clamps to year 1's 10 %), `waiver_rate` (its `t < 0` no longer guards), `claims` (the loan and
the value read at a negative month-end) and renewal commission. Its future rows were then
exactly zero before issue, and S's frame shifted after it.

*E — inputs, counts and caps.* On the valuation clock (D7):
- expense inflation, S's `(1 + π)^(t // 12)`, 0 in the splice;
- on a 금리연동형 point, the declared rate, a column read as the rate in force at the
  valuation date and held flat after it, as S holds it from issue, and through it the loan
  rate.

There is no other path. On the policy clock: mortality by attained 보험나이; the lapse curve
by policy year, converging at 납입완료; the waiver to 납입완료; and every contractual date
(`12m`, `12 n_sc`, the bonus month, the draw, the 감액, the 12-month 부활 lag).

Counts run in two strands, paying (`pols_if_pay`) and waived (`pols_waived`), the pipeline
feeding the first. S's timings are `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` (S's "`l(t+1)`
before any 부활"). SEC adds `BEF_NB`, the count carried from `t − 1` before month `t`'s new
business and 부활, which at `t_entry()` on a point in force is `policy_count +
pols_waived_init`. `pols_if(t) = pols_if_at(t, BEF_DECR)` keeps S's definition. S's chains
run **two cells a month** each (`pols_if_pay → pols_pay_exp`, `pols_waived →
pols_waived_exp`). The prototype reads `pols_waived(t − 1)` first in both, so the waived chain
alone descends and each paying month is formed on its way up: one cell a month, bit for bit.

Caps written bound first, which M0 puts bound second in S:
- `mort_rate`'s `min(1.0, q × mort_be_factor)` (line 769);
- `lapse_rate`'s and `lapse_rate_mth`'s `min(1.0, w)` (lines 1339, 1361);
- `loan_draw`'s `min(1.0, loan_util())` (line 1406).

Floors written bound first keep S's order in S. SEC writes each value first wherever a NaN
must reach a check (§4, *Settled by Medical's E step*):
- `surr_chg_pp`'s `max(0.0, 1 − d / n_sc)` (line 1035) and `cv_std_pp`'s (1198);
- `loan_draw`'s (1406), the three in `claims` (1607, 1609, 1613) and `expenses`' acquisition
  (1655);
- the residual floors in `check_surr_chg_cap_resid` (1815) and `check_acq_cost_cap_resid`
  (1903, 1904).

Already value first: `acc_int_rate`'s `max(decl_rate, min_guar_rate)`, `surr_chg_period`'s
`min(m, 7)`, `comm_init_pp`'s `min` and the tolerances' `max(sum_assured(), 1.0)`.

What the caps lose, each with every check True:
- a blank `mort_be_factor` reads as certain death in the first policy year;
- a blank `first_year_rate` reads as certain lapse in month 0;
- a blank `loan_util` draws the contractual maximum, and 2.0 is cut to 1.

Uncapped, each past 1:
- `waiver_rate` makes every count complex, every check True;
- `reinstate_rate` reinstates more than lapsed and pays negative surrenders, every check True;
- a lapse parameter raises an unnamed `TypeError`;
- a negative `mort_be_factor`, below its range rather than past it, grows the in force, every
  check True.

So SEC refuses each rate outside 0 to 1, and a mortality factor below 0. The figures are
under *S's own defects*.

No flag is read with `bool(...)`. Every module switch is a number compared with 0
(`loan_util() <= 0.0`, `bonus_rate() > 0.0`, `reinstate_rate() <= 0.0`, `reduce_year() <= 0`,
`prem_term() == 0`). A blank reads NaN, which compares False both ways, so it turns a module
on in one cell and off in the next: a blank `bonus_rate` credits a NaN bonus without its spike
(*S's own defects*). `Data` refuses a blank, text or infinite value in every switch and rate
column, as a flag is refused in jplib.

*Splice months:* 1, the first month in force. 11–13, the first anniversary: point 10's first
부활 at 12, its pipeline full from 12. 15, where the anchor's value first becomes payable.
83–85: the 해약공제기간 ends at 84 for `m ≥ 7`, and point 8's spike falls at 83 and its cliff
and bonus at 84. 107–110: the draw at 108 on points 3 and 6. 118–121: point 10's cliff at 120.
178–181 and 191–192: point 10's 감액 paid at 179, the reduced contract from 180, and the
reduction month's lapses returning at 191. 238–241: every 20년납 point's cliff and the
waiver's end on point 7. 359–361: point 4's cliff. 300, 500, 600 and 700, mid-frame. 870–872:
point 6's loan passes the sum assured at 871. `T − 13` to `T − 11`: from `T − 12` a lapse is
paid whole, no 부활 of it falling inside the frame. `T − 1`, the last month, the UDD spread's
rate of 1. Future rows at 1, 12, 13 and 120 months on. The prototype ran 98 shipped splices at
these months, all bit for bit.

Variants, changing S's columns only:
- 101, male 15 전기납 with the waiver, a loan at year 10 and 부활: the longest cover, 1,212
  months;
- 102, female 15 30년납 with every module, its 감액 during 납입기간;
- 103, 무해지 with the waiver, 부활, a 감액 during 납입기간 paying nothing and a loan after the
  cliff;
- 104, 금리연동형 with a loan drawn in the suppressed period, and the waiver;
- 105, 7년납 with the bonus, the waiver, 부활, a loan after the bonus date and the `flat` basis;
- 106, the anchor at `mort_be_factor` 1.2, where the cap binds at 114;
- 201–210, each S point with every zero-shipped module on: waiver 0.004, 부활 0.2, a loan at
  year 10, a bonus of 0.138 on a term-pay point and a 감액 of 0.3 at year 15, where S's point
  has none.

S ships no Reference at 0 or off: its six modules are model point columns, so the second pass
is these copies. 201 to 210 draw their loan before their 감액, the combination SEC refuses
(*S's own defects*), so the plan's copies take the 감액 before the loan.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]`, padded to 115 from age 0, or from the table's
  first age, 15, under the Close's rule (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
  ω is an int `Data` vector per sex, which S finds per call with pandas. `lapse_table` becomes
  `[basis, parameter]`, 2 × 3, with each point's basis code. The pipeline becomes `[idx,
  lag]`, 12 wide, padded with NaN, with one reader checked at both ends.
- *Decodes:* `sex` to a code; `int_basis` to a 0/1 linked flag; `lapse_basis` to the row of
  the lapse table (S's check against the table's index); `prem_term`, `loan_year` and
  `reduce_year` to int64, `prem_term` 0 meaning 전기납; every rate, amount and basis column to
  float64.
- *Codes:* timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds `DEATH` 0,
  `LAPSE` 1, `REDUCTION` 2 and `ALL` 3, the total S spells `claims(t)`, its `kind` defaulting
  to `None` (R12).
- *Sums.*
  - **Three kinds can be non-zero in one month**, the 감액 month on a point outside 무해지's
    납입기간: 10 of the 22,380 months of the shipped points and variants (point 10, 102, and
    eight of the nine copies with every module on). A left-to-right total equals S's `sum` in
    all 10, and in every other month. R12 still asks a compensated total where three can be
    non-zero, held to S by `float.hex` on a row of the test's own making (§4, *Decided at the
    review of M5*).
  - `check_decrement_sum_resid`'s two prefix sums, the exits and the 부활 from issue, part from
    S's `sum` left to right in 19,788 and 11,510 of those months. A Neumaier loop in S's order
    equals it in every one. So the residual's sums are compensated loops held to S by
    `float.hex`, unless the residual is rewritten on cumulative chains (decision 6).
  - On Python 3.11 S's `sum` adds left to right, and T1 floors what parts.
- *Banded cells* (R15):
  - `annuity_due(y, n)` holds two bands, `n = m` from `P` (reached only through
    `prem_gross_calc_pp`) and `n = 20` from `P₂₀`. They coincide only at `m = 20`, so they
    become two cells of the age, not one;
  - `annuity_due_mth(u, n)`, asked at `(0, 12m)`, and `annuity_due_acc_mth(u, n)`, asked by
    `prosp_val_pp(d)` along `u + n = 12m`, are re-keyed to `u`.
- *Python left in projection cells:*
  - pandas reads per call: `model_point()` in 18 accessors; `mort_rate_at_age`'s `.loc`;
    `omega_age`'s `.loc`, boolean mask and `.index[...][0]`; `lapse_rate_base`'s `.loc` of the
    basis; and `lapse_basis`'s `tuple(data.lapse_table().index)`;
  - generators: `claims(t, None)`'s `sum` and `check_decrement_sum_resid`'s two. The nine
    checks' `all(...)` are reporting cells (R17);
  - text: `sex()`, `int_basis()`, `lapse_basis()`, `acc_int_rate`'s `int_basis() ==
    "linked"`, and the string keys of `pols_if_at` and `claims`;
  - the `**` of a fractional exponent in nine cells (`waiver_rate_mth`, `mort_rate_mth`,
    `mort_rate_mth_at`, `acc_int_rate_mth`, `prem_int_rate_mth`, `lapse_rate_base`,
    `lapse_rate_mth`, `loan_int_rate_mth`, `inflation_factor`). Under `cpow=True` a negative
    base gives C's NaN where Python gives a complex, so rates above 1, which make the base
    negative, are refused in `Data` (*E — inputs, counts and caps*). M22's form covers
    `(1 + π)^(t // 12)`;
  - nine `raise`s with constant messages, none formatted.

  There is no `round`, `math`, keyword call or float parameter.
- *Recursions:* the six EPV recursions, `epv_death`, `annuity_due` and the four monthly ones,
  become loops in one cell (R2), S's products in S's order. The prototype's loops are S's bit
  for bit on 13 rows (617,580 values) and in T1 on two twins. `cum_prem_pp` becomes a loop
  too.
- *Caches,* sized from the contract: issue age from `issue_age_min` 15, ω at most
  `omega_age_max` 115, and `future_horizon_mth` 120.
  - `t`: 0..1,333, the frame of a 1,212-month cover issued 120 months on, 1,332 months, its
    month after, and the roll-forward's `t + 1` there;
  - `(t, timing)` and `(t, kind)`: 1,334 × 4, one inner width;
  - `d`, the month-end, and `u`, the policy month: 0..1,212 each;
  - `y`, the attained age: 0..116, `epv_death(ω + 1)`;
  - `lag`: 0..12.

  By the cells' keys, an estimate: about 90,000 values a point, near 1 MB with their flags,
  against jplib WholeLife's 5.7 MB, which held cohort caches. `loan_draw`,
  `check_pol_val_roll_fwd_resid` and `check_loan_roll_fwd_resid` take a policy month-end under
  the name `t` in S. Since mx2cy sizes a cache by its parameter's name, they take `u` and `d`
  in SEC.
- *Bounds S does not enforce* (`product-spec.md`): issue age 15 to 65; the payment-term menu
  (5, 7, 10, 15, 20, 30년납, 60, 65 and 70세납, 전기납); a 보험가입금액 from ₩10,000,000 to
  ₩1,000,000,000 in ₩1,000,000 units. `proj_len()` refuses each through a lower-case Reference
  or `Data` through the menu. `omega_age_max` bounds the table's terminal age at E
  (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), and every int
  column has a `2**53` bound.
- *Never reached by a sweep*, so the sample calls them: `disc_factor()`, which no cell reads;
  `prem_gross_calc_pp()`, and through it `prem_net_level_pp()`, `annuity_due`'s `m` band and
  `prem_susp_ratio()`; `premium_at_pp(t)`; `pols_if_at(t, AFT_DECR)` on a point without a 감액;
  and SEC's `pols_if_at(t, BEF_NB)`.
- *The stack.* S's cold `net_cf` runs `2T + 7`: 1,831 on the anchor and 2,429 to 2,431 at the
  longest cover, 1,212 months from issue at 15. With S's EPV recursions kept, the prototype's
  runs 2,325 there. The loan chain reaches the draw, whose value reads the account's chain,
  whose first month reads `epv_death_mth(0)` cold, 1,213 deep. With them as loops it runs
  1,220 to 1,221, `T + 8` or 9, issued now or 120 months on, and no head runs deeper. At about 240
  bytes a level that is about 290 KiB, inside 1 MiB by 3.5 times and under jplib's 320 KiB line
  for landing before a dispatched run, so nothing is blocked by policy year. With the
  recursions kept it would be about 550 KiB, 1.85 times, under the 2× below which a chain is
  blocked by policy year. The loops are what keeps it inside.

*S's own defects met:*
- **Bound-first caps lose a NaN, with every check passing.**
  - A blank `mort_be_factor` reads as certain death: `mort_rate(0)` is 1, the whole point dies
    in its first policy year, and `Σ net_cf` is −₩97.33m against −₩30.06m.
  - A blank `first_year_rate` in `lapse_table.csv` reads as certain lapse in month 0.
  - A blank `loan_util` on a loan point draws the contractual maximum, ₩8,265,310.25, where 0.5
    draws ₩4,132,655.13; 2.0 is cut to 1.
- **Bound-first floors lose a NaN, and only two checks see it.** A blank `decl_rate` on the
  금리연동형 point makes the account and the loan NaN, and `max(0.0, NaN)` pays every death
  after month 0 and every surrender nothing: `Σ net_cf` is +₩33.65m against −₩29.31m. The
  account's and the loan's roll-forwards fail. The prospective check, defined as 0 on
  금리연동형, passes.
- **A blank module column turns its module on and off at once.**
  - A blank `bonus_rate` credits a NaN bonus (`bonus_rate() <= 0` is False) without its spike
    (`bonus_rate() > 0` is False): `lapse_rate_mth(83)` stays 0.0000834. That is the
    separation S says cannot happen by accident. Surrenders after 납입완료 pay 0 through the
    floor, and `check_cv_cliff` alone catches it.
  - A blank `reinstate_rate` or `waiver_rate` makes the counts NaN, which three checks catch.
- **Rates past 1 are uncapped.**
  - A `waiver_rate` of 1.5 makes the counts complex: `Σ net_cf` is −₩66.89m + ₩0.93m j, with
    every check True.
  - A `reinstate_rate` of 1.5 reinstates more than lapsed: `pols_surr` reaches −0.0022 and a
    month's surrenders −₩1.17m, with every check True.
  - A `first_year_rate` of 1.5 raises an unnamed `TypeError`, a complex compared with a float.
  - A `mort_be_factor` of −0.5 grows the in force to 24.46 policies, with every check True.
- **`Data` validates almost nothing, and no bound is enforced.**
  - Issue ages 66, 80 and 96 project, with every check True. 14 raises an unnamed `KeyError` at
    the table's first age, and so do 97 and 115, `P₂₀`'s annuity reading twenty ages past
    issue and so past ω from 97 on. 116 projects an empty frame, two of its checks raising
    `KeyError` and the rest passing vacuously.
  - A premium term past cover, 60 at 65, charges premiums for life and never reaches its
    cliff. A negative term reads as 전기납, premiums in all 912 months.
  - A negative `loan_year` reads as no loan, and a `reduce_year` past cover never reduces.
  - A blank `issue_age` or `loan_year` raises `int(NaN)`'s unnamed `ValueError`, and a text
    `cv_floor_ratio` raises `float()`'s.
  - A sum assured of 0 projects premiums against no benefit, with every check True.
- **The draw month is un-netted.** Each month's benefits are net of `loan_pp(t)`, the balance
  before that month's draw. So point 6 in month 108 pays each death ₩100,000,000, not
  ₩91,734,689.75, and each surrender ₩10,436,725.18, where net of the ₩8,265,310.25 draw it
  would pay ₩2,171,414.93. It is one month, which S's goldens and T1 pin: kept in both models
  and recorded.
- **A 감액 with a loan outstanding nets the loan twice.** The reduction pays `f (CV − L)`,
  netting `f L`, ₩3,127,238.51 on copy 201 at 179. The balance stays whole, ₩10,458,254.25 at
  180, and every later benefit is net of all of it. No shipped point reaches it, so SEC
  refuses the combination, as jplib's refused a loan drawn before a 払済保険 conversion
  (decision 3).
- **A 금리연동형 account at the floor goes negative.** Point 9 at a declared 0 % (floored at
  0.75 %) holds `V < 0` from `d = 583`, attained age 93, reaching −₩1.58e14 by `d = 851`,
  with every check True. That is S's state by design, so SEC's `Data` accepts an account of
  either sign on a 금리연동형 point, as uslib's IUL accepts its overdrawn account (D6), and
  the every-state test meets it.
- **A `mort_be_factor` above 1.1145** (male; 1.1211 female) caps the rate at age 114. Every
  life dies in that year, and the frame ends in 12 empty rows (copy 106 at 1.2). It is kept,
  since cover is the table's.
- **Reinstated waived lapses return to the paying strand** and pay premiums again, since
  `pols_reinstate` feeds `pols_if_pay` alone. It is kept and recorded.
- **Checks that cannot fail.** `check_pol_val_prosp` is defined as 0 on every 금리연동형
  point, so a zeroed account, a blank declared rate and a negative account all pass it there.
  `check_loan_roll_fwd` holds 0 = 0 on a point without a loan.
- **The count checks' tolerance is absolute**, `roll_fwd_tol` 1e-10. Both fail at 10⁸
  policies, their residuals 4.2e-9 to 2.3e-8. `check_net_cf`'s `val_tol × SA` passes at 10¹⁰
  on every row tried, but at 0.64 of its tolerance on point 10's future row. So each scales by
  the count on the books: policies, the waived strand and the pipeline (§4).
- **Memory.** `check_decrement_sum_resid(t)` sums from issue at every `t`, `O(T²)`: 3.7 s and
  +318 MiB on point 1 alone. S's ten points swept in one process peak at 3.66 GiB.

S's goldens pin point 6's draw and its loan's path (`POINT_6_LOAN_DRAW`, the crossing at 871),
and T1 holds SEC to the month-108 claims they imply: the un-netted month is kept in both models
and recorded. The double netting, the negative account, the 12 empty rows and the waived
strand's return are reached only off the shipped points. SEC refuses the double netting alone
and accepts the other three, which S reaches by design. Every input defect above is refused in
SEC's `Data` or `proj_len()` alone, S left as it is.

*Names:* none. A case-insensitive, NFKC-normalised search of every cell of the three CSVs,
1,047 cells, used 105 terms: every carrier `sources.md` cites by legal name, short name, brand
and abbreviation, in Hangul and Latin; every product and option name; every document and filing
code and file stem; and every URL host label. It finds no name. The only matches are 88 of
`abl` inside the word "table" in `mort_table.csv`'s provenance, which a word-boundary match
excludes. `provenance` cites `[S1]`, `[S2]`, `[S8]`, `[R3]`, `[REG-R27]`, `[REG-R33]`,
`[REG-R34]` and `[REG-R38]`, and names only public bodies (the FSS, 국가데이터처). A generated
table copies S's text columns (`policy_id`, `sex`, `int_basis`, `lapse_basis`), which hold no
name, and the prototype's 120-row table searched clean.

*S tests:* on a scratch copy of krlib with a `model_point_table_sec.csv` and a companion
beside the model, 3 of the 173 tests (the S module's 143 and WholeLife's 30 conventions) fail:
- `test_inputs_live_beside_the_model`, which pins the exact CSV set;
- the conventions' `test_every_csv_beside_the_model_is_actually_read[WholeLife_KR_S]`;
- `test_every_assumption_csv_carries_provenance[WholeLife_KR_S]`.

`test_provenance_cells_carry_a_citation_tag` skips a file without the column. A generated
`*_sec.csv` passes both provenance tests only with a `provenance` column populated on every
row, each cell beginning with a tag such as `[std]`. The model point table carries none
(`PROVENANCE_EXEMPT`), so the generator's files should be exempted by name, as configuration
of points rather than assumptions.

Unlike jplib's, `test_an_input_can_be_swapped_without_touching_formulas` already writes into a
`tmp_path` copy, as does the `flat`-basis test through `product_copy`, which copies the SEC
model and files too, harmlessly. `test_round_trip_reproduces_the_goldens` copies every CSV
beside the model.

For the SEC model itself, the conventions need D10's port: the `_S` suffix, the `point_id`
parameter at EC, `run.py`, `model.md`, `INPUT_FILES`, "every CSV is read", and
`test_pols_if_is_the_start_of_period_count`. That test opens `result_cf()` at
`pols_if_init()`, which SEC makes 0 on new business, and in force without the waived strand
and month 0's 부활. `whole_life` is uslib's and jplib's slug too, so the repository tools'
bare names go ambiguous (J4).

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13.18, modelx
0.33.0 and pandas 3.0.5. The load was 1.2 to 1.7 for S's run and 4 to 9 later, beside other
analyses, so each time is an upper bound.

- *S's run.* The read takes 0.22 s. The ten points through three reports and nine checks take
  36.9 s, 2.1 to 5.9 s a point: 8,700 rows, every check True, each point new business from
  issue.
  - Cache entries: 54,512 on the anchor, 37,511 to 61,852 a point.
  - The process peaks at 3.66 GiB holding all ten. Alone, point 1's `check_decrement_sum`
    takes 3.7 s and 318 MiB of it.
  - The S module (143 tests) and WholeLife's conventions (30) give 172 passed and 1 skipped in
    79.7 s, peak 3.65 GiB.
- *Cold depths in S* (stack trace, on a model just read):

  | Call | Depth |
  |---|---|
  | `net_cf(T − 1)`, points 1, 2, 3, 6, 8 (912 months) | 1,831 (`2T + 7`) |
  | `net_cf(T − 1)`, points 4, 5, 7, 9, 10 | 2,071, 1,229, 1,711, 1,711, 1,591 |
  | `net_cf(1211)`, 101 and 102, the longest cover | 2,429 and 2,431 |
  | `pols_if_pay`, `pols_waived`, `pols_if` (101, `T − 1`) | 2,428, 2,428, 2,429: two cells a month |
  | `pols_reinstate(T − 1)`, `pols_surr(T − 13)` (101) | 2,408 each |
  | `loan_pp(T)` (101) | 2,323: the loan's chain, then the account's and `epv_death_mth`'s at the draw |
  | `pol_val_base_pp(T − 1)`, `cum_prem_pp(T)` | 1,215, 1,214: one cell a month |
  | `epv_death_mth(0)`, `annuity_due_mth(0, 12m)`, `epv_death_acc_mth(1)` | 1,213, 1,213, 1,212 |
  | `epv_death(15)`, `annuity_due(15, m)` | 102 each |
  | `check_decrement_sum_resid(T − 1)` | 9, ascending |

- *Cold depths in the prototype*, one cell a month:

  | Call | Depth |
  |---|---|
  | `net_cf(T − 1)`, EPVs as loops, 101 and 102 issued now or 120 months on | 1,220, 1,221 |
  | `net_cf(T − 1)`, EPVs as loops, the anchor; point 1 at 240; point 10 at 12 | 922 (`T + 10`), 682, 789 |
  | heads at the longest cover: `pols_if_pay`, `pols_waived`, `pols_if`, `pols_reinstate` | 1,218, 1,217, 1,219, 1,210 |
  | `pol_val_base_pp`, `loan_pp`, `claims(T − 1, LAPSE)`, the roll-forward residual | 1,214, 1,218, 1,221, 1,220 |
  | `cum_prem_pp`, `prem_net_level_mth_pp`, `prosp_val_pp`, `check_decrement_sum_resid` | 4, 4, 5, 10 |
  | `net_cf(T − 1)` with S's recursions kept, 101; the anchor with its loan (point 6) | 2,325; 1,725 |

- *Restatement*, inflation 0 in both models, the proto table read by pandas'
  `float_precision="round_trip"`. pandas' default parser read 2 of its floats one or two ulps
  off, moving a value by 3.7e-14, which the harness's writer avoids. Each row compared 56
  cells (49 values, 7 residuals) in every month of its frame, S's at `t + d` or at the same
  month-end, and the decrement sum's residual at its first two and last two months alone,
  S's being `O(T²)` in memory.

  | Set | Rows (twins, in force, future) | Values | Worst relative | Worst residual | Time, peak |
  |---|---|---|---|---|---|
  | S's ten points | 120 (10, 98, 12) | 4,116,193 | 0 | 1.3e-15 | 856 s, 663 MiB |
  | variants 101–106 | 79 (6, 69, 4) | 3,141,407 | 0 | 3.2e-15 | 784 s, 860 MiB |
  | every module on, 201–210 | 123 (9, 105, 9) | 4,962,561 | 0 | 2.1e-15 | 1,005 s, 670 MiB |
  | EPVs and `cum_prem_pp` as loops | 13 (7, 5, 1) | 617,580 | 0 | 1.2e-15 | 191 s, 1,460 MiB |

  T1 in full, every key S caches after its sweep, held points 1, 6 and 10 equal at 54,506,
  54,507 and 47,168 keys of 102 to 103 cells (55.8 s, 871 MiB). With the loops it held points
  1 and 102 at 54,506 and 72,500 keys (78.2 s, 1,947 MiB). The loops cost modelx memory: a
  sweep of the prototype adds 512 MiB to a 912-month point and 881 MiB to a 1,212-month one,
  against 394 and 673 MiB with S's recursions.
- *Each state dropped*, against S from the month (171.6 s, 561 MiB):

  | State dropped | Row | Effect over the frame | Checks |
  |---|---|---|---|
  | waived strand | 7 at 60 / 120 / 240 / 500 | in force, deaths, surrenders −1.98 / −3.93 / −7.70 / −7.70 %; net +0.35 % to +7.70 % | pass |
  | waived strand | 101 at 600; 207 at 180 | in force −15.95 % to −15.98 %, premiums −0.003 % to −0.94 %, net +16 % to +50 %; in force −5.67 % | pass |
  | loan | 6 at 109 / 300 / 600 | deaths +9.0 % / +18.3 % / +70.3 % and up, surrenders +32 % / +37 % / +95 % and up | pass |
  | loan | 6 at 871; 104 (금리연동형) at 300 | every claim paid where S pays 0; deaths +19.4 % and up | pass |
  | account to 0 | 1 at 240; 10 at 180; 8 at 300 | surrenders −100 %; −100 %; −89.8 % to −93.9 % | `check_pol_val_prosp` fails |
  | account to 0 | 9 (금리연동형) at 240 | surrenders −100 %, net +5.3 % to +99.7 % | pass |
  | account rebuilt from issue | 1 at 240, 9 at 240, 10 at 180, 104 at 300 | nothing moves | pass |
  | pipeline | 10 at 12 / 24 / 180 / 300 | in force and claims −0.07 % to −0.85 %; at 12, the 감액 proceeds −0.84 % | pass |
  | pipeline | 105 at 300; 101 at 600 | in force −0.07 % to −0.85 %; −0.02 % to −0.21 % | pass |

- *K14 and H3* (15.4 s, 245 MiB): as in the note. Point 6 at 300: ₩18,042,135.71 carried
  against ₩15,480,771.09 rebuilt, +16.5 %; deaths −3.0 % to −100 % a month, −11.4 % in all.
  Point 9 at 240: ₩58,700,991.17 against ₩54,077,741.85, +8.55 %; `cv_pp(241)` +8.55 %;
  surrenders +8.6 % to +102 % a month, +19.8 % in all.

  The basis on point 1, against the shipped 2.5 %:

  | 예정이율 | `P^m` | `P₂₀` | cap | `V(240)` | `CV(120)` | `CV(480)` | loan rate | Σ surrenders | Σ net |
  |---|---|---|---|---|---|---|---|---|---|
  | 3.5 % | −26.5 % | −27.2 % | −18.4 % | −21.0 % | −24.4 % | −10.3 % | 5.0 % | −14.2 % | −6.5 % |
  | 5.0 % | −51.8 % | −52.9 % | −35.9 % | −43.0 % | −48.8 % | −23.1 % | 6.5 % | −30.0 % | −13.5 % |

- *T4* (83.9 s, 571 MiB): every count column × 2.5 scales every flow to 6.1e-15 and moves no
  per-policy value, on eight rows (in force, twins, a future row), every check True. × 10⁸
  fails both count checks on all eight; × 10¹⁰ leaves `check_net_cf` passing, worst at 0.64
  of its tolerance.
- *Sums* (17.3 s): as under *C*, over 22,380 months of 25 points.
- *Defects* (129.5 s, 567 MiB): as listed, each on a scratch table, S's formulas untouched.

#### For the orchestrator (not for the plan)

- **The analogue to copy from.** Three analogues apply:
  - jplib's WholeLife_JP_SEC for the frame and the C template: the policy-clock value key,
    the basis per point as `twin_state`, the EPVs as loops in one cell, the K14 tests of the
    balances, and the C items;
  - IncomeTerm_JP_SEC for the 부활 pipeline: counts, lags `1..min(lag, d)`, before month
    `d`'s reinstatements, on reinstatement points alone;
  - Endowment_JP_SEC for the waived strand beside `policy_count`.

  It departs from jplib's WholeLife in five ways: no APL cohorts and no companion of a length
  the point decides; no two instants, the loan being netted monthly; no continuation or
  loan-excess searches, since a Korean loan floors the payments and ends nothing; the value key
  is the month-end, not the anniversary; and the account is carried, a recursion rather than a
  closed form, path-dependent on 금리연동형, as FXWholeLife's is.
- **A proposed SecSpec:**
  - `twin="WholeLife_KR_S"`; `column_map` the default `{"pols_if_init": "policy_count"}`,
    once M0 makes it a column.
  - `derived`, each with its reason:
    - `(1, 15)`: the value first payable inside policy year 2;
    - `(1, 84)`: the surrender charge's last month-end;
    - `(1, 239)`: the last premium, the cliff at the end of `t = 0`;
    - `(1, 240)`: 납입완료, the full value and the 0.8 % ultimate lapse;
    - `(1, 911)`: a one-row frame, the UDD rate 1;
    - `(3, 108)`: 무해지's draw of 0 at `t = 0`;
    - `(4, 360)`: the 30년납 cliff;
    - `(5, 300)`: 전기납, premiums for life and no cliff;
    - `(6, 108)`: the draw at `t = 0`, month 0 un-netted;
    - `(6, 300)`: ₩15,480,771.09 carried;
    - `(6, 871)`: the loan past the sum assured, every benefit 0 from `t = 0`;
    - `(7, 120)`: the waived strand carried;
    - `(7, 240)`: the waiver's end at 납입완료;
    - `(8, 83)`: the 30-point spike at `t = 0` and the bonus at its close;
    - `(8, 85)`: the bonus carried as a closed form;
    - `(9, 240)`: the 금리연동형 account carried;
    - `(10, 12)`: the first 부활, lag 12 returning at `t = 0`;
    - `(10, 30)`: twelve lags carried;
    - `(10, 179)`: the 감액 at `t = 0`, three kinds non-zero;
    - `(10, 180)`: the reduced contract;
    - `(10, 191)`: the reduction month's lapses returning at `t = 0`.
  - `future=((10, 13),)`: 부활, the 감액 and the `flat` basis, more than a year on and off an
    anniversary.
  - `state`:
    - `policy_count`: `s.pols_pay_exp(d − 1) * (1 − s.mort_rate_mth(d − 1)) * (1 −
      s.lapse_rate_mth(d − 1))`, written in S's order;
    - `pols_waived_init`: `s.pols_waived(d)`;
    - `loan_pp_init`: `s.loan_pp(d)`;
    - `pol_val_init`: `s.pol_val_base_pp(d)`.
  - `twin_state`: `prem_int_rate`, `min_guar_rate` and `loan_spread` from S's References, and
    the state at 0.
  - `companions={"reinstate_pipeline_sec.csv": …}`: `(point_id, lag, pols_lapse_init)`, lags
    `1..min(12, d)` on in-force reinstatement points, from S's `pols_lapse(d − lag)`, 60 rows
    for the five point-10 rows.
  - `exempt`: `result_pols`, which gains `pols_new_biz`, and `pols_if_init`, whose meaning
    changes, beside the default.
  - `twin_arg_map` at EC: `claims(t, None)` to `ALL`, `annuity_due(y, n)` to its band's cell,
    and `annuity_due_mth` and `annuity_due_acc_mth` to `(u,)`.
  - `c4_also`: the count at its four timings and the claims at their four codes in every month
    `0..proj_len()`, `cum_prem_pp(d)` at every month-end, and `disc_factor`,
    `prem_gross_calc_pp` and `premium_at_pp`.
  - T2's grid is the months and variants above, in a temporary table.
- **M0 item 0 for this product.**
  - Caps bound second: `mort_rate` line 769 `min(q × f, 1.0)`; `lapse_rate` 1339 and
    `lapse_rate_mth` 1361 `min(w, 1.0)`; `loan_draw` 1406 `min(loan_util(), 1.0)`. No number
    moves on the shipped points: no blank there, and the cap binds only past a factor of 1.1145.
  - `pols_if_init()` (line 671) reads a `pols_if_init` column, 1.0 on every row of
    `model_point_table.csv`.
  - Tests: `test_inputs_live_beside_the_model` to the subset form;
    `test_every_csv_beside_the_model_is_actually_read` to "by some model in the directory";
    `PROVENANCE_EXEMPT` to the generator's files.
  - Nothing to rename in S.
- **Decisions, each with a recommendation:**
  1. The account: carry `pol_val_init` on every point in force (recommended), its 금리확정형
     column held by `proj_len()` to the prospective form on the point's basis at S's
     tolerance. The alternative carries it on 금리연동형 alone and rebuilds it by a loop
     elsewhere.
  2. The basis per point: `prem_int_rate`, `min_guar_rate` and `loan_spread` as columns
     (recommended). The 별표 14 parameters stay References, and the table stays one file.
  3. A 감액 with a loan outstanding: refuse it (recommended), since S nets the loan twice.
  4. The draw month un-netted: keep it in both models (T1).
  5. The pipeline: before month `d`'s 부활, in counts, S's literal 12 as its width
     (recommended, IncomeTerm's form).
  6. `check_decrement_sum_resid`: keep S's sums rebased, compensated at C and bit for bit on
     3.12+, at `O(T²)` memory in modelx, 318 MiB a point at 912 months (recommended for
     T1). The alternative is cumulative chains from `t_entry()`, `O(T)` memory, with T1
     flooring the residual.
  7. The EPV recursions as loops: required, not optional (2,325 levels against 1,221), and
     a point's modelx memory rises by 0.1 to 0.2 GiB with them.
  8. The accepted domain:
     - a negative 금리연동형 account, which S reaches, accepted;
     - rates refused outside 0 to 1, the mortality factor below 0;
     - the issue age bounded by `issue_age_min` 15 and `issue_age_max` 65;
     - the term to the menu, its 세납 forms as `m` with `x + m` in {60, 65, 70};
     - `omega_age_max` 115;
     - the declared rate as the column `decl_rate`, S's name, not `decl_rate_init`.
- **What I could not explain in S.**
  - `refund_ratio` and the bonus read `cum_prem_pp` unrestated after a 감액, where the 약관
    restates 이미 납입한 보험료 by the account ratio [S5 제20조]; `model.md` says the
    restatement matters only on designs paying premiums back.
  - `disc_factor()` is read by nothing.
  - `lapse_rate_base`'s `min(max(y, 1), m)` clamps a `y` its branch has already bounded,
    except before issue.
  - `model.md` calls point 7's waived 0.044660 "of the surviving book". It is per policy
    issued: 7.70 % of the 0.5798 in force at 240.
