### 6.3 Critical illness (CI보험) — `CI_KR_SEC` (E: L, C: M)

*Today:* the policy clock from issue, monthly: `t = 0` is the first policy month, the frame
`0 .. proj_len() − 1`, `proj_len() = 12 (ω − x + 1)` with ω = 110, the shipped table's first
age at which `q = 1`, for both sexes. The terminal year is projected: `mort_rate_mth(t)` spreads
its certain death as `1 / (12 − t mod 12)`, so `pols_if(T) = 0`. A second index, the month-end
`0 .. proj_len()`, carries the contract's values (`pol_val_pp`, `cum_prem_pp`,
`base_benefit_pp`, `surr_chg_pp`, `cv_std_pp`, `cv_pp`, `cv_pp_ci`, the loan room and draw) and
the post-CI cohort label `s`, the month-end at which an acceleration was paid (`t + 1` for a
claim in month `t`), negative (`−(t + 1)`) for a first-year 감액 claim. All nine points are new
business, projected from issue: 852 months on three (1, 2, 3), 912 (4), 1,152 (5, issue age 15,
the longest cover the contract admits), 612 (6), 792 (7), 732 (8) and 972 (9). Every point opens
at `t = 0` with `pols_if(0) = pols_if_init() = 1.0`, read from the table's `pols_if_init` column
(line 401), so M0's count item is already met. S has no in-force mechanism: no
`duration_inforce`, no `proj_start()`, no `*_init` column but the count.

In its place, a scratch E prototype (a copy of S with 47 cells added on the valuation clock,
every chain re-based at `t_entry()`, S's closed forms read at the policy month
`duration_mth(t)` and the month-end `duration_mth(t) + 1`) restated S's nine points at 272
in-force months and four future ones beside the nine twins, and 17 variant points at 274
in-force months, four future ones and 17 twins. Carrying the pre-CI count, the waived share, the
loan and the cohort companion below, it reproduced S from the restated month on every count,
cash flow, value and residual: the twins and future rows bit for bit, the in-force rows to
1.6e-13 relative (9.8e-15 but on `net_cf`), the residual cells within 1.6e-10 absolute. Two
cells part from S by design (*the bounds*, below), and one variant meets an S defect (*S's own
defects*). Each state dropped still closes every check S has, restated in the prototype.
Without the post-CI cohorts, the anchor restated at 240 opens with 15.8 % fewer policies in
force and pays 21.4 % less in post-CI death claims over its frame. Without the
waived share, point 9 at 239 collects 1.00 % more premium. Without the loan, point 7 restated
after its draw pays its deaths 27 % to 87 % high over the frame. And S recomputes from today's
References two things the contract fixed in the past, the nominal residual each cohort was
paid at its claim and the loan's accrual (K14), and holds the 예정이율 that fixes the account
as one Reference for the block (K17).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: at the month-end `d`, before month `d`'s events.
- `policy_count` (a): the **pre-CI** count, S's `pols_if_pre(d)`, not the total. The harness's
  default, `s_proj.pols_if(d)`, is pre-CI plus post-CI here, so the spec's `state` sets it. A
  post-CI policy is a stock of its own beside it (KRLIB §9 item 13): an extract groups
  policies by state, and a point of claimants alone has a pre-CI count of 0 and cohorts that
  hold lives.
- `waived_frac_init` (a): the 장해 50%+ waived share of the pre-CI count, S's
  `pols_waived(d) / pols_if_pre(d)`, 0 at `d = 0` and where the count is 0. Only
  `pols_if_pay(t)` reads the waived count, and only while `duration_mth(t) < 12m`; S rolls it
  on past 납입완료, and E carries it there too so that its cell stays S's. A share, so T4 leaves
  it alone.
- `loan_pp_init` (a), history at `i_loan` (b): the 보험계약대출 balance per policy at the
  valuation instant, interest accrued to it, before any draw there: S's `loan_pp(d − 1)`, 0 for
  `d <= 1`. S writes `L(t) = (L(t − 1) + Δ(t))(1 + j_L)`, the balance a month's benefits are
  netted by, so `L(d − 1)` is the balance at the month-end `d`. A draw falling at the
  valuation date (`d = 12 × pol_loan_year`) is month 0's event, at today's room and rate, as
  jplib's anniversary rule has it; a draw before it is in the column. One balance per policy,
  pre-CI and post-CI alike: S draws `pol_loan_util × loan_avail_pp(12y)`, the **pre-CI**
  (suppressed) room, on every policy then in force and nets it off both strands' benefits.
  S compounds it from the draw at today's `i_loan` (예정이율 + 1.5 %), which a 금리연동형 loan
  or a revised rate would not have: carried at a 6 % history, point 7's balance entering
  month 240 is 1.165 times S's at 4 %, and 1.562 times entering 425 (*K14*, below).
- **The post-CI cohorts** (c), the crux: a companion `ci_cohort_sec.csv`, keyed
  `(point_id, s)`, `s` S's label, the month-end of the claim's payment, one row per cohort
  holding lives at the instant, in S's order (the reduced labels, then the full ones). Each
  row holds `pols_if_ci_init`, S's `pols_if_ci_at(d, s)`, a count (a stock beside
  `policy_count`, which T4 scales), and `resid_nominal_pp_init`, S's `resid_nominal_pp(s)`:
  `r B(s)`, or `(1 − a f) B(|s|)` on a reduced label, 「지급사유 발생 당시의 기본보험금」 fixed
  at the claim, history S recomputes from today's References (b). The residual death benefit
  `max(r B(s), c V(k + 1))` reads its limbs on two clocks: the nominal at the claim's
  month-end `s`, carried, and the floor at the death's month-end, a closed form. **S keys a
  cohort by the month-end of its payment, not by a policy year** (the docstring's "indexed by the month it
  accelerated in"; krlib's `index.md` and the S module's docstring still say policy year, from
  the annual-step model): twelve cohorts of a year carry twelve nominals wherever `B` is the
  premiums paid or `c V`, as on variant 104, so a policy-year key would merge different
  amounts. The point's duration decides the length: labels `1 .. min(d, n_CI)` and
  `−1 .. −min(d, 12)` with lives, at most `12 (100 − x) + 12` = 1,032 rows at issue age 15
  (CI cover ends at the 100세 계약해당일, so no label past `n_CI` holds lives). The shipped
  rows reach 730 on the anchor at 720 and 1,030 on point 5 at 1,020; the generator writes no
  row for a cohort S holds at 0, so a row restated after the post-CI cohort has died out
  (month 744 on the anchor, below) has none. Every shipped cohort's nominal is `r SA` or
  `(1 − a f) SA` (two distinct values a row) but point 9's, whose labels 806 to 840 carry
  `r × 1.10 V(s)`, 37 distinct at 840; variant 104 (premiums paid binding `B` from month-end 61)
  carries a nominal per label from 61 to 120, its 납입완료.
- **Not state, and why** (d). The account is S's one closed form, `V(k) = A0(k) − P^m ä(k)` on
  the pricing basis, read at the month-end by both strands (`κ W` pre-CI, the full `W`, the
  105 % floor `c V` and `B` post-CI): **no account per strand**, and no column — the prototype
  carried none and matched. The 저해지 suppression's two exits need none either: 납입완료 is
  `κ(k)`'s step at `12m`, and a CI claim moves the policy to the strand paid the full `W`.
  Nor are `cum_prem_pp` (`G^m min(k, 12m)`, waived premiums counted
  as paid), `B`, `SC`, `W`, `CV`, `CV'`, `κ`, `P^m` (solved at issue from the basis), the
  first-year reduced share, the 90-day wait, a draw after the valuation date, or `ci_surv`,
  which E bases at `t_entry()`: S's survival from issue is a normalisation that the closed
  form `entrants × ci_surv(t) / ci_surv(|s|)` divides out, and T2 compares the ratio
  (9.8e-15). No share of the issued cohort is read (no selective lapse), so no
  `cohort_frac_init`; no premium history (the premium is level and a column).
- **The bounds** `resid_nom_min_pp` and `resid_nom_max_pp` are not state. They choose among
  three exact forms of the payable post-CI residual (the nominal total, the floor times the
  count, the cohort loop) and of `"DEATH_CI"` under a loan, so they move no number past
  rounding. S takes them over every label formed (a full label with no entrants included, a
  reduced label only where its share is above 0); E over the cohorts the companion carries and
  those formed since, by S's rule. They part on 39 of the 272 shipped rows and 25 of the 274
  variant rows, and on no other cell: every row restated in the terminal year, its companion
  empty (S's bounds `r SA` and `(1 − a f) SA` against E's 0), and point 4's first year under
  `first_year_scope = all` (labels 1 to 12 hold no lives; E's least nominal 30,000,000 against
  S's 9,999,999.999999998).
- **K14 and K17.** Under S's References the companion's nominal equals `resid_nominal_pp(s)` to
  the bit, and the loan's history equals S's, so T2 cannot see either column: each takes a test
  with a column that departs. Carried at 90 % (as a 중도인출 before the claim would leave it, an
  argument of the 기본보험금 S holds at 0 [S1 별표1 주7]), the anchor at 13 pays 10.0 % less in
  post-CI death claims in month 0, falling as today's cohorts join and the floor takes over;
  point 4 at 98, 2.2 %. Carried from a 6 % loan history, point 7 at 240 pays 4.8 % less on its
  deaths over the frame, 32.5 % less in a month, and at 425 21.7 % less. And the basis (K17):
  `prem_int_rate`, 2.50 %, fixes `P^m` and so `V`, `B`, both floors, every surrender value and
  the floor's crossing, and is a model-wide Reference. [S3]'s 2011 vintage is at 4.0 % and the
  2021–2025 documents span 2.25–2.75 % (`disc_factor()`'s docstring): at 2.25 % the anchor's
  `V(240)` is 3.86 % higher and the crossing moves from month-end 79 to 75, at 4.0 % `V(240)`
  is 19.3 % lower, the crossing at 101 and `net_cf` 8.25 % less negative. `i_loan` is the
  예정이율 plus 1.5 % and moves with it. `mort_ci_factor` is both the pricing basis of `A1` and
  the projection's post-CI lever, so a best-estimate change to post-CI mortality moves the
  contractual account.

*E — rebase* (R1a): 107 sites in 50 cells read a policy month, or a month-end from issue, as
`t`, and three of the cells recurse backward to the frame's end.
- *Frame* (9 sites): `proj_len()`'s `12 proj_years()`; `t >= proj_len()` in `epv_resid`,
  `epv_ben`, `pols_if_pre`, `pols_waived`, `pols_ci_in` and `pols_if`; `t > proj_len()` in
  `pols_if_ci_at` and `pols_if_ci`. E's frame is S's from issue less `duration_mth_init()`.
- *Clock* (23): `policy_year`'s and `age`'s `t // 12`; the terminal-year `t % 12` in
  `mort_rate_base_mth`, `mort_rate_mth`, `mort_rate_ci_base_mth` and `mort_rate_ci_mth` (the
  last two also where a capped post-CI rate of 1 binds, below); `ci_wait_factor_mth`'s
  `(t + 1) × 365/12`; `ci_reduced_share`'s `t >= 12`; the premium term in `waiver_rate`,
  `pols_if_pay`, `cv_mult`, `annuity_due` and `check_pol_val_roll_fwd_resid`;
  `cum_prem_pp`'s `min(t, 12m)`; `surr_chg_pp`'s `t >= n` and `n − t`; the CI cover's end in
  `ci_wait_share`, `ci_rate_base` and `ci_rate_mth_base`; `pol_loan_draw`'s `12 pol_loan_year`;
  `commissions`' `12 <= t < 12m`; `check_resid_floor_resid`'s anniversary `t % 12 == 0`; and
  `lapse_rate_ult`'s `lapse_rate_base(prem_period_mths())`, a schedule read at a policy month
  passed as `t`.
- *Bases* (30): `t < 0` in 14 cells, `t <= 0` in eight (`pol_val_pp`, `loan_pp`, `ci_surv`,
  `pols_if_ci_at`, `pols_if_ci` and the three nominal running cells), `t == 0` in
  `pols_if_pre` and `pols_waived`, and `t == 1`, `t > 1` and `t <= 12` in `resid_nom_min_pp`
  and `resid_nom_max_pp`.
- *Labels* (16): `ci_cohort_ids`' two ranges from issue; `pols_ci_in`'s `s == t + 1` and
  `s != −(t + 1)`; `ci_cohort_entrants`' `|s| − 1`; `pols_if_ci_at`'s `|s| > t` and
  `ci_surv(|s|)`; the nominal bounds' `resid_nominal_pp(t)`, `(−t)` and `ci_reduced_share(t −
  1)`; `resid_nom_total_pp`'s `(t, −t)`; `claims("CI")`'s and `check_accel_complement_resid`'s
  `(t + 1, −(t + 1))`.
- *Month-end reads* (18): `claims`' `B(t + 1)`, `V(t + 1)`, `resid_db_pp(t + 1, s)`,
  `CV(t + 1)` and `CV'(t + 1)`; `resid_db_total_pp`'s two; `check_resid_floor_resid`'s two;
  `check_loan_roll_fwd_resid`'s `Δ(t + 1)`; and `result_val()`'s eight.
- *Issue* (8): `prem_net_level_mth_pp()`'s `epv_ben(0)` and `annuity_due(0)`; acquisition and
  the initial commission at `t == 0` on `pols_if(0)` (four); `check_decrement_sum_resid`'s
  `pols_if(0)` and `range(t + 1)`.
- *Counts* (3): `pols_if_at(t, "AFT_DECR")`'s `pols_if(t + 1)`, and the two roll-forwards'
  `pols_if(t + 1)` and `pols_if_pre(t + 1)`, which would hold month `t + 1`'s new business.
- *Backward recursions*: `epv_resid`, `epv_ben` and `annuity_due` read `t + 1` to the frame's
  end (R2).

34 of the sites, in 23 cells, sit in functions of the policy month alone: `policy_year`,
`age`, the monthly rates and their pricing bases, the wait, the reduced share, the waiver,
`lapse_rate_ult`, the three pricing recursions and `P^m`, `pol_val_pp`, `cum_prem_pp`,
`surr_chg_pp`, `cv_mult`, the draw and the pricing check. `P^m` is solved at issue, policy month
0, which an in-force point reaches only before `t_entry()`, so those cells keep S's key, the
policy month or month-end, as jplib's WholeLife keeps `prosp_val_pp(d)` and `cv_at_m(u)`, and
their callers read `duration_mth(t)` and `duration_mth(t) + 1`. The prototype did exactly
that, and rewrote the other 73 sites, in 27 cells, on `t`. Before issue a future row reads
nothing: every E chain is 0 before `t_entry()`, and S's own `t < 0` guards are met only at
negative policy months, which no E cell passes. The label cells take negative arguments (R1);
E keys a cohort by its positive month-end and a reduced flag, and T1 maps S's `−u` to
`(u, reduced)` (*C*). `check_decrement_sum_resid`'s cumulative restarts at `t_entry()`, IP's
form, the identity restated on the count on the books.

*E — inputs, counts and caps.* On the valuation clock (D7): expense inflation, S's
`(1 + π)^(t // 12)` from issue, becomes `(1 + π)^(t // 12)` on `t`, 0 in the splice; `i_loan`,
from the valuation date. No discount, rate, FX or index path. On the policy clock: mortality and
the five-cause incidence by attained 보험나이, the lapse table by policy year, the log-linear
원칙모형 by policy year against `prem_end()`, the waiver, the 90-day wait and the first-year
감액 by policy month, the surrender charge, the step at 납입완료, the CI cover's end, the draw's
anniversary, and the whole pricing basis from issue.

The counts are S's `BEF_DECR` (`pols_if`, pre plus post), `BEF_LAPSE` and `AFT_DECR`, plus
`BEF_NB`; the pre-CI chain is one cell a month, the post-CI aggregate another. New business
enters pre-CI. Acquisition (`expense_acq × pols_if(0)`) and the initial commission
(`comm_init_rate × G × pols_if(0)`) go on `pols_new_biz(t)`, so T1 holds at any count; renewal
commission runs from `duration_mth >= 12` to `12m`, on premiums collected. Nothing is clawed
back. The cohort sums (the nominal total, the payable total, the count) carry every cohort's
count, so a tolerance scaled by the count counts `policy_count` and the companion's counts.

Caps bound first, `min(1.0, x)`, ten: `mort_rate` (824), `mort_rate_ci_base` (856),
`mort_rate_ci` (880), `ci_rate_base` (1005), `ci_rate` (1044), `ci_rate_mth` (1055),
`ci_reduced_share` (1094), `lapse_rate` twice (1152 table, 1160 log-linear) and `lapse_rate_ci`
(1189). **Two bind on shipped points**: the post-CI mortality `3 q`, pricing (856) and
projection (880), reaches 1 at attained 101 on the male points (108 months each, from month 732
on the anchor) and at 107 on the female ones (36 months), point 9 (factor 2.0) only at ω. A
capped rate of 1 takes the UDD branch, `1 / (12 − t mod 12)`, so the post-CI cohort dies out
across that policy year: none is in force on the anchor from month 744, while pre-CI lives run
to ω. `ci_rate` (1044) is read by no cell: the projection applies `ci_be_factor` to the
**monthly** base (`ci_rate_mth`), so on point 9 (0.75) the twelve months compound to an annual
rate up to 0.60 % off the published `ci_rate`, where mortality's factors apply to the annual
rate (years 4 to 60). Kept in S's order (M0 item 0): the clamp
`min(1.0, max(0.0, …))` in `ci_wait_factor_mth` (961), the lapse table's key clamp (1114), the
floors `max(0.0, …)` in `cv_std_pp` (1488) and `claims` (2063, 2076, 2079, 2081), and the
residuals' `min(0.0, …)` in `check_resid_floor_resid` (2307–2313) and
`check_cv_carve_out_resid` (2337), which SEC writes value first (jplib §4: *Settled by
Medical's E step* for a residual's `min`, *Decided at the review of M5* for a floor).
Uncapped: `waiver_rate` (past 1 its monthly rate is complex, and point 1 at 1.5 projects a
complex `net_cf` with every check passing), `lapse_post_paidup` and
`lapse_ll_target` (past 1, a complex lapse raises an unnamed `TypeError` at a comparison), and
negative factors (`mort_adj` −0.5 pays −10.2m of deaths and −29.6bn of post-CI deaths, every
check passing). No flag is read with `bool()`: `sex`, `first_year_scope` and `lapse_basis` are
validated by membership and raise by name on a blank; `accel_rate` and `cv_floor_ratio` by
range. The numeric levers are not validated (*S's own defects*).

*Splice months:* 1, 2, 3, 4 (the 90-day 보장개시일: no 중대한 암 or 장기요양 cover in months 0
and 1, 0.0411 of month 2, and the first reduced cohort, −3); 6; 11, 12, 13 (the first
anniversary: the last reduced cohort, renewal commission from 12, lapse year 2); 83, 84, 85 (the
해약공제 run-off ends at `12 min(m, 7)`); the cohort loop's first and last months and the month
on each side (the full cohorts' floor crossing, 77/78 on the anchor, the reduced ones', 210/211);
`12m − 1 .. 12m + 1` (납입완료: premium, waiver and suppression end, the lapse ultimate);
`n_CI − 1 .. n_CI + 1` (CI cover ends); the first month-end at which `c V > SA` and the month
before (730 on the anchor); the post-CI cap's first month and its neighbours (732 on the
anchor); `T − 13 .. T − 11` (the terminal year); `T − 1`; and on point 7 the draw (143, 144,
145) and the loan window's ends (425, 683), where `"DEATH_CI"` loops cohort by cohort under the
loan. 27 to 35 months a point, 272 rows. No Reference of `CI_KR_S` ships at 0; the one module
that ships off is the loan (`pol_loan_util` 0 on eight points). Variants, changing S's columns
only: a loan on every shipped point (0.5 at year 5, nine rows); a loan at year 3 on the
anchor; `first_year_scope = all` on a female point with a loan after 납입완료 (full room);
전기납 (`prem_term = 0`) at issue age 15, so the suppression's only exit is a CI claim and
premiums and the waiver run for life; a point whose premiums paid exceed the sum assured from
month-end 61, so every label carries its own nominal, with a loan at year 2; the 110 % floor
and a 1 % waiver on a 50 % point; `mort_ci_factor` 5.0 with `all` on point 9; and `mort_adj`
and `ci_adj` 3.0 (the caps' far branches, and S's cohort defect). Inflation is 0 in both
models.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]` over 15 to 110, `omega_age` an int per sex (S
  finds it with pandas per call). The incidence becomes `[sex, age, cause]` over 15 to 99,
  causes coded 0 to 4 in S's summing order; the age-100 rows are never read (the largest age
  any sweep reads is 99, since cover ends at the 100세 계약해당일). `Data` may form the
  five-cause total and the waiting share element by element, left to right as S's loops do.
  `lapse_table` becomes `[policy_year]`, its last year an int cell (S reads
  `int(tbl.index.max())` per call). The companion becomes `[idx, j]` arrays (label, reduced
  flag, count, nominal) as wide as the most rows a point holds, 1,032 under the contract's
  bounds, with a row count per point.
- *Decodes:* `sex` (also read as `sex() == "F"` by `breast_share`), `first_year_scope` and
  `lapse_basis` to codes; `prem_term` 0 to 전기납; the label's sign to the reduced flag.
- *Codes:* `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3; `CI` 0, `DEATH` 1, `DEATH_CI`
  2, `LAPSE` 3, `LAPSE_CI` 4 and `ALL` 5, for S's `claims(t, kind=None)` total; the causes;
  full and reduced cohorts.
- *Sums.* All five kinds are non-zero together in most months (706 of the anchor's 852), but
  S's total is written left to right, `claims(t, "CI") + claims(t, "DEATH") + …`, so a
  left-to-right total is S's bit for bit, with no compensation. `claims(t, "CI")`'s `sum()` of
  two labels equals the left-to-right pair in every month on 13 points. Three of S's sums are
  long and compensated (3.12+): the payable residual in the cohort loop
  (`resid_db_total_pp`), where a left-to-right sum differs from S's in 48 to 278 of each
  point's loop months (109 of 133 on the anchor); `"DEATH_CI"`'s loop under a loan (215 of 259
  on point 7, 394 of 457 on variant 102); and `check_decrement_sum_resid`'s cumulative (526 to
  1,031 of the months). Each becomes a Neumaier loop held to S by `float.hex`.
- *Python left in projection cells:* the pandas reads in `omega_age`, `mort_rate_at_age`,
  `ci_rate_at_age` and `lapse_rate_base`; `math.log` and `math.exp` in the log-linear
  `lapse_rate` (a formula of its key on References `Data` cannot read: kept and admitted by
  `"python_calls"`, jplib M14's form); four generators in three cells (`claims`' two,
  `resid_db_total_pp`'s, `check_decrement_sum_resid`'s), a list built and returned by
  `ci_cohort_ids` (R10), and the nine checks' `all(...)` (reporting, R17); the keyword default
  `claims(t, kind=None)`; three accessors returning text that formulas read (`sex` in
  `breast_share`, `first_year_scope` in `ci_reduced_share`, `lapse_basis` in `lapse_rate` and
  `lapse_rate_ult`); and text keys in `pols_if_at`, `claims` and `ci_rate_at_age`. No `round`
  and no float parameter.
- *Caches,* from the contract's bounds (issue age 15 to 60, ω 110, CI cover to 100): `t`
  0..1,273 (1,152 + 120 + 2); the policy month and month-end 0..1,152; labels 1..1,020 and the
  reduced 1..12; policy years 1..96; ages 15..110. S's `(t, s)` cells
  (`pols_if_ci_at`, `resid_db_pp`, `pols_ci_in`) would make one inner width of 1,033 for every
  two-key cache, about 10.5 MB a cell a point: E keeps no `(t, s)` cell, computing a cohort's
  count and payable residual inside the loops, and `pols_ci_in` becomes `(t, reduced)`.
- *Bounds* S does not enforce: issue age 15 to 60 (S projects 111 as an empty frame whose checks
  pass, and raises unnamed `KeyError`s at 10 and at 100); the sum assured's ₩10m to ₩200m; the
  납입기간 menu (5 to 30년납 in fives, 55 to 80세납; 5 and 10 on the 기본환급형 only); a
  negative `prem_term`, read as 전기납; the floor multiple (1.05 or 1.10); `pol_loan_util` in
  0 to 1; `ci_cover_end_age` past the incidence table (105 raises `KeyError ('M', 101,
  'cancer')`); `omega_age` past a bound the caches rest on (`omega_age_max`, 110).
- *The stack.* S's three pricing recursions run backward from the frame's end, a month a cell:
  a cold chain head whose first month reads a value runs its chain and `T` more beneath it,
  2,308 levels at issue age 15 in S and in the prototype (`resid_nom_total_pp`), about 554 KB at
  240 bytes a level, under 2× inside 1 MiB and past it at uklib's CI factor 3.2. Blocked by
  policy year (each cell loops to the next anniversary and recurses there), the three
  reproduce S's at every key 0..T by `float.hex` on points 1, 5 and 9, a cold `pol_val_pp(1)`
  runs 100 deep at `T` = 1,152, and the prototype's deepest cold head falls to 1,253, about
  294 KB, inside jplib's 320 KiB. `net_cf` runs 1,162 at the longest cover either way.
- *Never reached:* `ci_rate`, `ci_wait_factor`, `disc_factor`, `prem_net_level_pp`,
  `loan_avail_ci_pp` and every timing of `pols_if_at` are read by no cell (reports and checks
  on points 1, 4, 5 and 7); `ci_rate_mth_base`'s `q >= 1` branch, `lapse_rate`'s `m <= 1`,
  every cap but the post-CI mortality's, and the 전기납 branch of `prem_period()`.

*S's own defects met:*
- **A blank or NaN in five inputs is lost, every check passing.** `resid_floor_mult` blank: `max()`
  keeps `r SA` and `SA` over NaN, so the 105 % floor vanishes and the anchor's post-CI death
  claims fall from 36.09m to 8.09m (`net_cf` −23.6m against −51.6m). `mort_adj` blank: the
  bound-first cap reads certain death (95.2m of death claims). `ci_adj` blank: every life
  accelerates in month 0 (exactly 80m). `ci_wait_days` NaN: the clamp reads 0, so no 중대한 암
  or 장기요양 cover ever (claims_ci 20.2m against 34.2m). `breast_share_f` NaN: every female
  first-year claim reduced. `mort_ci_factor` blank (certain post-CI death) and `lapse_ci_factor`
  NaN (certain post-CI surrender, 29.3m against 1.7m) fail `check_resid_floor` alone; a blank
  `pol_loan_util` or a NaN `i_loan` zeroes every loan-netted benefit after the draw
  (`max(0.0, B − NaN)`), point 7's deaths 1.55m or 0.01m against 17.58m, and fails
  `check_loan_roll_fwd` alone; a NaN `prem_int_rate` drops every surrender value to 0 and the
  floor, `check_pol_val_roll_fwd` alone failing.
- **`annuity_due` reads past the frame** where the premium term outlasts it: its guard is
  `t >= prem_period_mths()`, not the frame, so issue age 100 on 20년납 reads attained age 111
  and raises an unnamed `KeyError ('M', 111)`. The menu keeps it from every point S ships.
- **Rates past their range project with every check passing**: `waiver_rate` 1.5 (complex);
  `mort_adj` and `ci_adj` −0.5 (negative claims); `first_year_factor` 2.0 (a reduced claim
  pays 160 % of `B` and leaves a nominal of −60 %, `check_accel_complement` tautological);
  `pol_loan_util` 3.0 (a draw of 240 % of the room, benefits floored at 0).
- **S's cohort closed form loses lives** where CI cover outlasts a capped post-CI year. A capped
  rate of 1 ends its year on a monthly rate of exactly 1, so `ci_surv` reaches 0 and every
  cohort formed after it reads `entrants × ci_surv(t) / ci_surv(|s|)` as 0 (`base <= 0`),
  while `pols_if_ci`'s recursion carries those entrants. Variant 108 (`mort_adj` 3.0) caps
  from age 92 (month 624), `ci_surv` is 0 from month 636, and in 96 months from there the
  cohorts sum below the aggregate, by up to 1.2e-6 policies per policy issued, all in the floor
  branch,
  so no cash flow of S's moves; the generator, built on S's closed form, writes no cohort
  there, and E's count part from S's at 720, 729 and 730. No shipped point reaches it (the cap
  first binds at 101, after cover ends at 100). SEC refuses the inputs that reach it (below).
- `Data` validates nothing; no check scales by the count: at 1e5 policies
  `check_decrement_sum` fails, from 1e6 the three count checks, at 1e10 `check_net_cf`.
- Docstrings: `resid_db_total_pp` says the cohort loop covers "a window of a year or two" on
  every shipped point, where it runs 67 to 271 months (133 on the anchor), the reduced cohorts'
  60 % nominal crossing eleven years after the full ones' 20 %; `index.md` and the S module's
  docstring key the post-CI cohort by policy year and put the two payments a policy year
  apart, where the model keys it by month-end and lags a month.
- `check_cv_carve_out`, `check_accel_complement` and `check_loan_roll_fwd` hold by
  construction on every accepted input (`κ <= 1`, `r = 1 − a`, the same formula), so they catch
  a formula edit and no input.

Kept in both models, since changing them moves numbers S's goldens and twins pin (§9 item 8):
the draw off the pre-CI room, applied to post-CI policies too (`loan_avail_ci_pp`, the doubled
room, is published and never drawn on: point 7's draw); and `ci_be_factor` on the monthly rate
(point 9). Recorded, moving nothing: the age-100 incidence rows are never read. Refused in SEC
alone (§9 item 7): every blank, text or infinite lever, by name; `waiver_rate` outside
`[0, 1)`; `mort_adj` and `ci_adj` below 0; `resid_floor_mult` not finite or below 0;
`pol_loan_util` outside `[0, 1]`; `first_year_factor` with `a f > 1`; `ci_wait_days`,
`lapse_*`, `breast_share_*`, `i_loan` and `prem_int_rate` not finite or out of range; a premium
term ending past ω; and a point whose post-CI annual mortality, `mort_adj × mort_ci_factor × q`,
reaches 1 at an attained age inside CI cover.

*Names:* one borderline hit. A case-insensitive, NFKC-normalised search of all 5,260 cells and
the headers of the four CSVs for 126 terms (every carrier and publisher [S1] to [S8] and [R1] to
[R16] name in Hangul and Latin, their brands and abbreviations, the twelve product and
product-line names, the option and menu names, form marks 1904 and 1705, file and document
codes, and every URL host label), whole-word for Latin terms, finds only the 172 `other` rows of
`ci_incidence_table.csv`, whose `provenance` reads "[S4]'s published 3대-to-17대 office premium
step": `3대보장형` and `17대보장형` are [S4]'s cover menus (sources.md), here shortened to their
disease counts. `provenance` otherwise cites [S3], [S4], [R1], [REG-R27], [REG-R33],
[REG-R34], [REG-R38], [REG-R42] and [REG-R55], public bodies or keys.

*S tests:* `test_inputs_live_beside_the_model` pins the exact CSV set and fails once
`model_point_table_sec.csv` and `ci_cohort_sec.csv` sit beside the model.
`test_an_input_can_be_swapped_without_touching_formulas` writes `ci_incidence_doubled.csv` into
`model.Data.input_dir()`, the shipped product folder, though it takes `tmp_path`. The
conventions' `test_every_csv_beside_the_model_is_actually_read` fails `CI_KR_S` with the SEC
CSVs beside it, and both provenance tests fail the two SEC files unless KR5's exemption covers
them: the companion's first column is `point_id`. An SEC entry fails the `_S` suffix test and,
at EC, the `point_id` test, until KR5's port. The round-trip tests copy every CSV, SEC files
included, and pass.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13, modelx 0.33.0,
pandas 3.0.5, at a load of 2 to 9 beside other analyses.

- *S's run.* The read takes 0.25 s; the nine points through `result_cf`, `result_pols`,
  `result_val` and the nine checks 65.2 s: 7,728 rows, all 81 checks True. A point takes 2.1 s
  (point 6) to 15.0 s (point 5) and holds 72,890 (6) to 404,691 (7) cache entries, most of them
  the cohort cells `resid_db_pp` (49,692 on point 1, 178,438 on point 7) and `pols_if_ci_at`
  (20,748 and 165,346): the anniversary sweep of `check_resid_floor` and, on point 7, the loan
  loop. Holding all nine peaks at 6,198 MiB. The S module ran 160 passed in 73.6 s (2,265
  MiB), and the conventions on `CI_KR_S` 29 passed and 1 skipped (`net_cf_is_income_positive`,
  no `liability_cf`) in 112.7 s, peaking at 6,304 MiB, its one sweep holding every point.
- *Cold depth,* by modelx's stack trace on a model just read. Every S chain is **one cell a
  month**: `pols_if_pre`, `pols_waived`, `pols_if_ci`, `ci_surv`, `loan_pp` and the three
  nominal running cells each recurse on `t − 1` alone.

  | Call, cold | S | E prototype | E, pricing blocked by year |
  |---|---|---|---|
  | `net_cf(T − 1)`, the nine points | `T` + 10 (622 to 1,162) | | |
  | `net_cf(T − 1)`, issue age 15, at 0 / issued 120 on / in force at 360 | 1,162 | 1,162 / 1,162 / 1,162 | 1,162 / 1,162 / 802 |
  | `resid_nom_total_pp`, `resid_nom_min_pp`, last month, the same three | 2,308 | 2,308 / 2,308 / 1,588 | 1,253 / 1,253 / 863 |
  | `pols_if_pre` / `pols_if_ci` / `loan_pp`, last month, at 0 | 1,157 / 1,158 / 1,153 | 1,157 / 1,158 / 1,153 | — / 1,158 / — |
  | `epv_ben(0)`, `epv_resid(0)`, `pol_val_pp(1)` | 1,155 | | `pol_val_pp(1)` 100 |
  | `annuity_due(0)`, 30년납 / 전기납 | 363 / 1,155 | | |

  S's cold `net_cf` stays at `T` + 10 because its first value read, `pol_val_pp(T)`, asks
  `P^m` first and so runs the pricing recursion from the top; a head whose first month reads a
  value asks it at the chain's bottom. In the prototype a cold `net_cf` on a row in force at
  360 still runs 1,162, the recursion from issue that `P^m` needs.
- *Restatement,* inflation at 0. Shipped: 285 rows, 3,916,728 values: the nine twins and the
  four future rows (points 1 and 4 at 13, 5 at 120, 7 at 1) bit for bit; the 272 in-force rows
  to 9.8e-15 on every count, value and cash flow but `net_cf` (1.55e-13), the residuals within
  1.6e-10 absolute; 1,025 s, peak 582 MiB. Variants: 295 rows, the 17 twins and the four
  future rows (103 at 13, 104 at 120, 201 at 1, 207 at 13) bit for bit, and 271 of the 274
  in-force rows to 9.8e-15 on every count, value and cash flow (7.3e-15 on `net_cf`), 4,333,122
  values over 292 rows, the residuals within 1.2e-10; 1,145 s, peak 983 MiB. The other three
  are variant 108's at 720, 729 and 730, S's cohort defect: S's count 2.5e-11 against the
  companion's 0 at 720. The bound cells part on 39 and 25 rows (*the bounds*).
- *Each state dropped,* over the remaining frame (totals; the largest month in brackets):

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived share | 1 | 13 / 85 / 239 | premiums +0.033 / +0.21 / +0.60 %; `net_cf` up to +0.08 / +0.53 / +1.49 % a month |
  | waived share | 9 | 239 | premiums +1.00 % |
  | post-CI cohorts | 1 | 13 / 78 / 240 / 720 | in force down by up to 0.39 / 2.7 / 15.8 / 15.0 %; post-CI deaths −0.52 / −3.7 / −21.4 / −100 %; `net_cf` +0.42 / +2.4 / +10.3 / +14.9 % |
  | post-CI cohorts | 9 | 806 / 840 | in force −54 / −57 %; `net_cf` +50 / +56 % |
  | cohorts collapsed to one at the mean nominal | 4 | 98 | post-CI deaths −10.0 % in month 16 |
  | cohorts collapsed | 1 | 13 / 78 | post-CI deaths −0.038 % in a month |
  | loan | 7 | 145 / 240 / 425 / 659 | deaths +27 / +29 / +39 / +87 %; `net_cf` −24 / −21 / −31 / −84 % |
  | loan | 7 | 144 | none: the draw is month 0's |
  | nominals at 90 % (K14) | 1 / 4 | 13 / 98 | post-CI deaths −10.0 / −2.2 % in month 0 |
  | loan from a 6 % history (K14) | 7 | 240 / 425 | deaths −4.8 / −21.7 %; `net_cf` +3.4 / +17.5 % |

  Collapsing moves nothing where every cohort's nominal is on one side of the floor: point 9's
  37 nominals at 806 and 840 sit below it.
- *Basis* (K17), S rerun at the 예정이율: 2.25 % / 2.75 % / 4.0 % against 2.50 % move `P^m` by
  +5.30 / −4.94 / −25.1 %, `V(240)` by +3.86 / −3.65 / −19.3 %, post-CI deaths by +1.52 / −1.48 /
  −8.27 % and `net_cf` by −1.55 / +1.50 / +8.25 %; the floor's crossing to 75 / 82 / 101.
- *The pricing blocked by policy year,* in a copy of S: `epv_resid`, `epv_ben`, `annuity_due`
  and `pol_val_pp` equal S's by `float.hex` at every key `0 .. T` on points 1, 5 and 9
  (4 × 1,153 keys on point 5).
- *Branches,* S on the shipped points: the nominal branch for 36 to 188 months, the cohort loop
  for 67 to 271, the floor for 389 to 645; the loan loop on point 7 for 259 (425 to 683). The
  post-CI cap from month 732 (male) or 804 (female, point 2).

#### For the orchestrator (not for the plan)

- **Analogues.** jplib's WholeLife (§6.3) for the loan as a balance and a cohort companion
  whose length the point decides, and its pricing keyed by the policy clock; uklib's IP for
  cohorts in C (no `(t, s)` cache; the loop over a companion); uklib's CI for little else: its
  premiums, reviews and RPI are history columns and it has no cohort. Where CI_KR departs: the
  cohort's identity is its nominal alone (all cohorts share decrements), so the aggregates are
  S's own recursions and the vector is read only in the cohort loop, the loan loop and the
  anniversary check; the pricing recursions run backward from `T` and need blocking; `policy_count`
  is not the harness's default; two bound cells are not state.
- **Proposed SecSpec:**
  ```python
  "CI_KR_SEC": SecSpec(
      twin="CI_KR_S",
      derived=((1, 13),    # past the first anniversary: waived share, renewal commission,
                           #   23 cohorts, the ten reduced ones
               (4, 98),    # female, first_year_scope all, the cohort loop's first month:
                           #   twelve reduced cohorts at 0.6 SA beside full ones at 0.2 SA
               (1, 211),   # the reduced cohorts cross the floor: the loop closes
               (1, 240),   # 납입완료 at the valuation date, its step month 0's; 250 cohorts
               (7, 145),   # a month after the draw: a balance carried
               (7, 425),   # the loan passes the least nominal: "DEATH_CI" loops under a loan
               (5, 1020),  # the longest companion, 1,030 rows, at CI cover's end
               (1, 851)),  # the last month, a one-row frame, no post-CI life: no cohort row
      future=((7, 13),),   # off a valuation anniversary, the draw 157 months on
      state={"policy_count": lambda s, d: s.pols_if_pre(d),
             "waived_frac_init": lambda s, d: (s.pols_waived(d) / s.pols_if_pre(d)
                                               if s.pols_if_pre(d) > 0 else 0.0),
             "loan_pp_init": lambda s, d: s.loan_pp(d - 1) if d >= 1 else 0.0},
      twin_state={"waived_frac_init": lambda s, d: 0.0,
                  "loan_pp_init": lambda s, d: 0.0},
      companions={"ci_cohort_sec.csv": _ci_cohorts},   # point_id, s (>= 1), reduced (0/1),
                                                       # pols_if_ci_init, resid_nominal_pp_init:
                                                       # every cohort holding lives at d, S's order
      derived_refs={(7, 300): {"i_loan": 0.06}},       # a balance from a 6 % history (K14),
                                                       # projected at today's 4 %, so C2 freezes it
      exempt=frozenset({"result_pols",          # gains pols_new_biz
                        "ci_cohort_ids",        # a list (R10); E iterates labels in its loops
                        "pols_if_ci_at", "resid_db_pp", "ci_cohort_entrants",
                                                # (t, s) cells on negative labels: no 2-D
                                                # cache, computed inside the loops
                        }),
      twin_arg_map=_ci_labels,   # S's s < 0 to (|s|, reduced) on pols_ci_in, accel_benefit_pp,
                                 # resid_nominal_pp; at EC claims(t, None) to ALL
      c4_also=_ci_c4_also,
  )
  ```
  plus `prem_int_rate` (and `i_loan`) as `twin_state` columns if K17 is taken. T2's grid: the
  splice months above on the nine points and the variants, the bound cells compared only where
  E's and S's label sets agree (or exempted), `ci_surv` compared as a ratio.
- **M0 item 0 for CI:** the ten caps bound second (lines 824, 856, 880, 1005, 1044, 1055, 1094,
  1152, 1160, 1189), bit for bit; 856 and 880 bind on eight points, so the sweep shows them
  binding unchanged. The count: nothing (`pols_if_init()` reads the column). Tests:
  `test_inputs_live_beside_the_model` to the subset form;
  `test_an_input_can_be_swapped_without_touching_formulas` to write into a temporary copy of
  the product. Names: the owner's call on the 172 `other` rows' "3대-to-17대" (if an option
  name, "[S4]'s published step from its three-disease to its widest cover menu"); the S tests
  assert only the `[std]` prefix there.
- **Decisions, each with a recommendation.**
  1. *Companion key:* S's month-end label with a reduced flag, populated cohorts only.
     Recommended. (A key by nominal would compress every shipped row to two rows, exact in
     exact arithmetic but not bit for bit; a policy-year key merges different nominals.)
  2. *The bounds:* E's over the cohorts carried and formed since, a recorded departure in two
     cells T2 skips where the label sets differ. Recommended over two derived opening columns,
     which `Data` would have to hold at or below every carried nominal and at or above it.
  3. *The pricing basis blocked by policy year,* at E rather than C, so that the depth test
     bounds the E model as it will compile. Recommended.
  4. *K17:* `prem_int_rate` per point, `i_loan` with it (예정이율 + 1.5 %), the 표준해약공제액's
     parameters and `ci_cover_end_age` left model-wide and named. Recommended, §9 item 11.
  5. *`mort_ci_factor` as pricing basis and lever:* kept as S has it (one column), named.
  6. *S's cohort defect:* refused in SEC (a bound stated on the References and tables:
     `mort_adj × mort_ci_factor × q(a) < 1` for every attained age inside CI cover), not
     fixed. Recommended; fixing it in S moves no shipped number but is the owner's.
  7. *Labels' sign at E:* positive labels and a flag from the E step (R1), with
     `twin_arg_map`. Recommended.
- **Could not explain:** nothing in the model. Two things to know: variant 105 (`pol_loan_util`
  1.0 at year 1) draws nothing, the room at month-end 12 being 0 while the 해약공제 exceeds the
  account (the anchor's surrender value first passes 0 at month-end 15), so it is no loan
  variant and the plan's list drops it; and krlib's `index.md`, the S module's docstring and
  `resid_db_total_pp`'s docstring are stale on the cohort key, the lag and the loop's window.
