### 6.1 Term life (정기보험) — `Term_KR_SEC` (E: M, C: M)

*Today:* policy clock, `age(t) = x + t // 12`, frame `0 .. proj_len() − 1` from issue: `12 N_y`,
`N_y = horizon_ceiling()`, which is `renew_ceiling − issue_age` on a 갱신형 (*gaengsinhyeong*,
renewable) point, renewing every `term_y` = 10 years at attained 보험나이 (insurance age) to the
ceiling of 80, and the term itself on a 비갱신형 (non-renewable) one (`term_y` on a 년만기 point,
`expiry_age − issue_age` on a 세만기, to-age, one); `min(N_y, n)` under `contract_boundary =
current_term`. All ten points are new business (240, 240, 480, 120, 240, 240, 180, 360, 420 and
240 months). S has no in-force mechanism: no duration column, no `proj_start()`, and
`pols_if_init()` returns the literal 1.0, read from no column (jplib's M0 item 0 put a
`pols_if_init` column on every S table; krlib has none yet). A scratch E prototype (S's source
rewritten, 14 cells added and 32 of its 87 replaced) restated S's ten points and six variants at
123 months in all, as shipped and then with every switch that ships at 0 or off on. Carrying the
three states below, and the premiums paid to date as a column that proved derivable, it
reproduced S from the restated month on 143 rows a pass, three passes: the 16 twins and 4 future
rows bit for bit, and the 123 derived rows bit for bit on 84 and to 4.3e-16 on the rest, the
pool's three cells alone, over 1,413,381 values a pass. Each state dropped still passes all
seven of S's checks. Without the waived share, premiums run up to 0.33% high in a month; without
the pool, the reinstatement point's in-force runs up to 1.58% low and its premiums up to 1.51%
low, and every point publishes an empty pool at `t = 0`. S recomputes the premium of the term
under way from today's inputs, which no splice can see (K14): the premium table, the class
table, the mortality table through `qbar` and a `Projection` Reference, `prem_int_rate`, each
reprice it. Term_KR_S has no selective lapsation, so no share of the issued cohort is read and
none is carried.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: the start of month 0, after month `d − 1`'s reinstatements.
- `premium_mth_pp_init`, history (b): the monthly premium of the 보험기간 (policy term) under way —
  one cycle on a 갱신형 point, the whole term on a 비갱신형 one — in whole won. It is fixed at the
  term's start, at issue for the first cycle and for every 비갱신형 point, on the scale then in
  force, and S recomputes it from today's `prem_rate_table.csv`, `rate_class_table.csv`, the
  shortened-pay factor at today's `prem_int_rate`, and, for every unpublished cell (points 7 to
  10), today's `mort_table.csv` through `qbar`. It takes DIA's frozen-weight shape: present
  exactly where the term under way began before the valuation month, `d > 0` and `d mod 12n ≠ 0`
  (every `d` in the term on a 비갱신형 point), blank on new business and in a cycle's first month,
  whose 갱신 is the projection's first event at today's scale (uklib's decided instant).
  `premium_mth_pp`, `prem_pp`, `premiums`, the renewal commission, the acceleration's premium
  deduction and `check_prem_level_resid` read it to the term's end; the decline's jump divides
  by it, so a premium of 0 is refused. Its K14 tests, each worked on the prototype
  (*Measurements*): point 3 at `d = 130` carries ₩21,000 where S, under a cycle-2 cell repriced
  to ₩23,000, gives ₩23,000, that term's 110 months of premiums 7.28% higher in S and the next
  elastic decline (β = 0.5) 0.3121 in S against 0.3266; point 5 at `d = 12` carries ₩6,620 where
  S at a 적용이율 (pricing interest rate) of 3.5% gives ₩6,350 (−4.08%), a Reference repricing
  history, which jplib's Term has no case of.
- `wop_waived_frac_init` (a): S's `u(d)`; 0 where the waiver is off, on new business, in a 갱신형
  cycle's first month (S resets it there [S6]) and from 납입완료 (the end of premium payment) on.
  The 장해 (disability) test sits in the trigger, so there is no deferral pipeline.
- **The 부활 (reinstatement) pool** (c). Lapses stay reinstatable for `W = reinstate_window` = 36
  months [S2 제28조], and `pols_lapse_pool` and `pols_lapse_expire` look back that far. The
  companion is `lapse_pool_sec.csv`, keyed `(point_id, lag)`, lags 1 to `min(W, d)` in IUL's
  ladder shape, each `L(d − k)(1 − ρ_m)^(k − 1)`, the lives counted as `policy_count` counts the
  policies, measured at the instant; vintage `k` expires at `t = W − k`. Every point in force
  carries it, the module on or off: S tracks the pool either way, `result_pols()` publishes it
  and `check_lapse_pool` closes it. Its length is a `Projection` Reference's (36), which `Data`
  cannot read, so `proj_len()` checks each point's count of lags and its last. **One column, not
  jplib's two:** no cohort share reads the pool here, so the per-policy-issued column of §4
  *Settled by Term's E step* has no reader. The lives are not taken per policy in force: S
  reaches a point in cover that counts no policy and holds a pool (a lapse table whose
  first-year rate is 1: point 8's `pols_if(1)` is 0.0 and its pool 0.99999), and the prototype
  restated it at 1, counting 0, and reproduced S exactly.
- (d), derivable: the cycle index, start age and length; later cycles' premiums at today's
  scale; the payment months (월납 alone), `prem_payable` on the policy clock, the decline and
  waiver-reset months; the issue premium `comm_init_pp()` reads, charged on new business alone
  with no clawback. **The premiums paid to date**, which the 만기환급형 (return-of-premium) form's
  maturity benefit returns, are derivable on a 비갱신형 point as `premium_mth_pp_init × min(d, 12
  n_p)`, equal to S's `cum_prem_pp(d − 1)` bit for bit in all 240 months of point 6 and of its
  variant with every module on; on a 갱신형 point they span cycles priced at scales no column
  holds. The contract writes the 만기환급형 on the 비갱신형 20-year form alone [S12]; S projects a 갱신형
  만기환급형 from an extended 10-year cell, a ₩71.8m maturity on point 3, every check True. Refused,
  no column is needed (§9). The suicide and contestability clocks and the 부활 arrears are not
  monetized.

*E — rebase* (R1a), 31 sites in 24 cells:
- *Frame,* through `end_mth()`, S's frame from issue: `proj_len()` and `proj_years()`, the
  bounds in `pols_if` and `pols_if_at`, `pols_maturity`'s `t != proj_len() − 1`,
  `renewal_decline_rate`'s `t >= proj_len() − 1`, `accel_available`'s `t < proj_len()` and
  `check_decline_timing`'s. Under `current_term` the frame is the cycle in force at the
  valuation date, `12 min(N_y, k0 n)`. S has a twin for it only in the first cycle, and S's 전기납
  (whole-term pay) resolves `pay_term()` to `proj_years()`, so the lapse curve's 납입기간 follows
  the frame: a row in force in cycle 2 (125, 130, 239) reproduced S's point 3 with its ceiling
  lowered to 60, a ceiling run ending with cycle 2, to 1.7e-16, and its first lapse rate is
  0.61%, where point 3 at the ceiling reads 1.72% (§9).
- *Clock:* `age`, `policy_year` and `term_index` (`t // 12`); the decline's and its check's `(t
  + 1) % 12n`; `prem_payable`'s and `wop_waived_frac`'s `12 n_p`; `comm_new_term`'s first month
  of cycle `k`; renewal commission's `t >= 12`; acquisition, initial commission and its count
  `pols_if_at(0, …)` at `t == 0`; `comm_init_pp()`'s `prem_pp(0)`, which becomes a cycle-keyed
  `premium_mth_pp_k(1)`; and the inflation exponent, whose text stays.
- *Bases:* `pols_if` at `t == 0`, `wop_waived_frac` at `t <= 0`, `check_prem_level_resid`'s `t
  <= 0` and `check_waiver_reset`'s `t == 0`; `cum_prem_pp`'s `range(int(t) + 1)` from issue; the
  pool's `range(max(0, t − W), t)` and the expiry's `t − W < 0` reach the companion.
- *Counts:* `check_pols_roll_fwd_resid` reads `pols_if(t + 1)`, which holds month `t + 1`'s new
  business, and so reads `pols_if_at(t + 1, BEF_NB)`.

The nine `range(proj_len())` loops stand. `is_active(t)` guards what S gets wrong before issue:
`mort_rate_at_age` raises `KeyError` below age 19, `lapse_rate` at policy year 0 or less
extrapolates the log-linear curve above 4.6% without a word, `term_index` reads term 0 and
`renewal_decline_rate` fires at `duration_mth = −1`, where `(t + 1) % 12n` is 0. Unlike jplib's
Term, S's `pols_if(T)` is 0.0, every survivor having left through `pols_maturity` at the end of
the last month, and E's `BEF_NB` at `proj_len()` is 0.0 too, the same floats subtracted. Over
308,632 cached calls on nine rows, the longest covers among them, no cell of `t` was called at a
negative month or past `proj_len() + 1`.

*E — inputs, counts and caps.* Only expense inflation moves (D7), `(1 + π)^(t // 12)`, which
keeps its text and steps on the valuation date's anniversaries; the splice holds it at 0 (left
on, a row restated at 1 parts from S at months 12, 24, …). There is no discount, interest, FX or
index path; `prem_int_rate` and `accel_disc_rate` are flat References. Mortality (attained 보험나이,
no improvement), lapse (policy year, stretched over the 납입기간, the premium-paying period), the
premium scale (form, sex, cycle start age and length, class, shortened-pay factor), the waiver
and the decline stay on the policy clock.

The counts are S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE`, `BEF_DECLINE` and `AFT_DECR`, plus
`BEF_NB`, which takes month `t − 1`'s reinstatements and, after the last month, its maturities.
Acquisition and initial commission go on `pols_new_biz(t)`. S charges both on the count at `t =
0`, so T1 holds at any count once M0's count column exists. Renewal commission runs from
`duration_mth >= 12`, and `comm_new_term` falls in a renewed cycle's first month. Nothing is
clawed back. T4 at 2.5× moved none of 362,184 per-policy values on the prototype's 143 rows, and
every counted value scaled to 3.2e-13.

Three caps are bound first, and SEC writes each bound second (M0 item 0): mortality, `min(1.0,
mort_be_factor × base)`; the accidental share, `min(1.0, acc / q)`; and the decline,
`min(renewal_decline_max, d0 × jump^β)`. None binds as shipped. The largest annual `q` on any
point read is 0.0220 (point 3 at 79), and the table's at the contract's oldest attained age, 94,
is 0.1334, so the mortality cap test needs a factor of 7.5 or a variant table; the largest
accidental share read is 0.169, and the table's below 95 is 0.351 (male 19), so that cap test
needs a variant table too; the decline's binds at β = 1 (0.2 × 21,000/9,000 = 0.467 on point 3
at 119) and not at 0.5 (0.379 at most, point 3's third renewal). Bound first, a NaN reads as the
bound with every check passing: a NaN `mort_be_factor`, or a NaN table rate, reads as certain
death (the anchor's net −₩100,515,496.00, against +₩108,809.94); a NaN accidental rate makes
every death accidental; a NaN `renewal_decline_base` reads as 0.4, and 0.6 is cut to it
silently. A NaN `renewal_decline_max` gives a NaN decline and fails five checks today; bound
second it gives the uncapped decline, so SEC refuses a non-finite one, as jplib's does.
Uncapped, and each refused outside [0, 1]: the lapse rate, `lapse_be_factor` times the table (at
30 the first year's 1.38 gives complex counts, every check True, `check_net_cf_resid`'s
`float()` discarding the imaginary part with a `ComplexWarning`); the waiver's incidence and
recovery and the reinstatement rate (complex past 1, every check True); `accel_take_up` (past 1
negative death claims, −₩6,093.82 at `t = 0` on point 7; below 0 death claims above the sum
assured); and `renewal_decline_base` and `_max`. There is no lapse bound to keep.

The four module flags are read with `bool()`: a blank reads as on, every check True (on the
anchor, net ₩86,902.62 with a blank `waiver`, ₩214,668.75 with `accel`, −₩168,197.63 with
`acc_death`, ₩104,402.08 with `reinstatement`), and one text value makes the column text, in
which `bool("0")` is True on every point.

*Splice months:* 1 (the first vintage), 11 to 13 (the anniversary; renewal commission from 12),
35 to 37 (the first expiry, a full companion), 48, 64 (a share waived on points 3 and 4), 118 to
121 (point 3's first 갱신: the decline at 119 reading the column over today's next price, today's
scale, the waiver's reset and `comm_new_term` at 120; point 5's 납입완료 at 120, its premium
stopping and its lapse stepping to 0.8%), 125 (point 8's pool reinstating), 130 (the column
carried into cycle 2), 238 to 241 (point 9's 납입완료; the anchor's last month, a maturity at `t =
0`; point 3's second 갱신), 300, 359 to 361, 400, `T − 1` on every point. Variants, changing S's
columns only: point 3 with every module (three claim kinds a month); point 6, the 만기환급형, with
every module (four at maturity); point 3 issued at 45, its final cycle five years; point 5 with
the waiver and the pool (the share zero from 납입완료); point 4 with every module; point 9 with the
waiver, the pool and the 재해사망 (accidental death) uplift. Reference passes: β 0.5 and 1.0, below
and at the decline cap; `comm_new_term_rate` 0.6; `wop_rec_rate` 0.1. Still to add: each cap
binding (mortality, the accidental share), the acceleration's full-payment branch
(`accel_full_limit` raised past a sum assured), a 세만기 90 point and a 30년만기 one from 65 (the
oldest attained age), and a point counting 0 in cover with a pool.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]` for both columns, padded from 0, with a sex code
  per point and its last age an int cell. `rate_class_table` becomes each point's two ratios in
  `Data`, and `lapse_table` three float cells (S reads three `.loc` per call). The premium
  scale's published cells are row vectors scanned, as Term_JP_SEC's are, each `(form, sex)`'s
  anchor its rate, issue age and term, and the anchor's mean a cell of its own reading the
  table, its key being an input's. The pool becomes `[idx, lag]`.
- *Decodes:* `sex`; `renewal_type`, `maturity_form` and `contract_boundary` to flags;
  `rate_class` to its ratios; `premium_mode` refused unless `monthly`; `term_y` and `expiry_age`
  to `policy_term`; `pay_term_y`, `renew_ceiling` and `issue_age` to ints (S truncates 40.7 to
  40: refused); the four module flags to int64; and `premium_mth_pp_init` to a value and a flag
  (R8).
- *Codes:* `BEF_NB` 0 to `AFT_DECR` 4; `DEATH` 0, `ACC_DEATH` 1, `ACCEL` 2, `MATURITY` 3,
  `LAPSE` 4 and `ALL` 5, so one inner width, 6, the timing 5 a code `pols_if_at` refuses.
- *Sums.* Up to four kinds are non-zero in a month (death, the accidental second sum assured,
  the acceleration and, at maturity, the 만기환급형's return). A left-to-right total parts from S's
  `sum` in 329 of 4,680 months on the shipped points and the six variants, and in 410 of 1,584
  at the longest covers with every module on; on the shipped points alone at most two are
  non-zero and it parts in none of 2,760. So `ALL` is a Neumaier loop held to S by `float.hex`,
  and so are the pool (a plain loop parts in 2,908 of 4,696 months) and `qbar` with the anchor's
  mean (1,314 and 1,604 of each sex's 3,896 keys, `x` 19 to 79 by `m` 1 to 71); Neumaier's
  equals `sum` on all of them. `cum_prem_pp` sums whole won, which a plain loop adds exactly,
  equal to `sum` in all 1,332 months read. `check_net_cf_resid` reads `result_cf()` (R17);
  written on cells, it is S's.
- *Python left in projection cells:* the pandas reads in `mort_rate_at_age`,
  `acc_mort_rate_at_age`, `class_mort_ratio`, `class_prem_ratio`, `lapse_rate` and
  `prem_rate_mth`; the generators in `claims(t, None)`, `mort_table_mean`, `cum_prem_pp` and the
  pool; six text accessors, nine cells comparing them and five keying a table by them; four
  `bool()` flags; seven constant `ValueError` messages, `pols_if_at`'s on the count's chain; and
  the premium's `int(raw / 10 + 0.5)`, an `int` of a double that stays (*No Python call kept*).
  There is no `round`, `math`, keyword call or float parameter. `pols_lapse_pool(0)` returns the
  int 0 (`sum` of nothing) on every point.
- *Caches,* from the contract. `t` takes 12 × (90 − 19) + 120 + 2 = 974: the 세만기 90 from 19, 852
  months, issued 120 months on, its month after and the roll-forward's `t + 1` there. `(t,
  timing)` and `(t, kind)` take 974 × 6. `k` takes 8, seven cycles from 19 to 80, the last of
  one year; `lag` 852, fewer than the months in force, `reinstate_window` having no contractual
  bound; `x` 95, the 30년만기 from 65 reaching 94; and `(x, m)` 80 × 72, as a term starts at 19 to
  79 and runs 1 to 71 years.
- *Bounds.* S enforces none of the product's: issue age 19 to 65; 년만기 10, 20 or 30 years; 세만기
  60, 65, 70, 80 or 90, above the issue age; the 갱신형's 10-year cycle and ceiling of 80; 전기납,
  10년납 or 20년납, shorter than the term, and 전기납 on a 갱신형; ₩30m to ₩500m of cover in ₩10m units;
  월납. `proj_len()` refuses each through a lower-case Reference, `Data` the menus as code sets,
  with `2**53` on the int columns. Two int References are computation parameters:
  `reinstate_window`, 36, which S needs whole (`range` of 30.0 raises `TypeError`) and which
  ships as 36.0, refused unless a whole number of months; and `accel_prognosis_months`, 12,
  which S takes at 6.5 without a word (point 7's net ₩1,072,099.19), refused unless whole.
- *Never reached:* `accel_cap_binds()` and `premium_mode()`, which no formula reads;
  `accel_amount`'s full payment below ₩10m, under the contract's ₩30m floor; `lapse_rate`'s `n_p
  <= 1`; `pay_factor`'s `m_p <= 0`; and the table's terminal rate of 1 (male 113, female 112),
  past every frame. M22's form covers `(1 + π)^(t // 12)` and `jump^β`.
- *The stack.* The prototype's count runs one cell a month, and so does the waived share, beside
  it and not inside it. Cold `net_cf` runs 860 deep at the longest cover issued now or 120
  months on, 852 months on the books, and 859 in force at 1; the count's `BEF_NB` 857 and the
  waived share 854. At about 240 bytes a level that is about 200 KiB compiled: a margin of about
  5 under the 1 MiB asserted here, and of 1.6 at uklib's widest CI factor, 3.2. No blocking by
  year is needed.

*S's own defects met:*
- The caps bound first and the `bool()` flags, above, each with every check passing.
- No bound is enforced. Issue age 85 on a 20-year point projects to 104, and 101 to 120, every
  check True; 18 raises `KeyError`. A 세만기 expiry at or below the issue age projects an empty
  frame (`proj_len()` −60) whose checks pass vacuously, and `term_y` 0 with no expiry −480 or,
  on a 갱신형, a frame of 480 months netting −₩13.5m. A ceiling of 85 projects 540 months, and 125
  raises `KeyError` at 121. Off-menu terms (37 years, 15-year cycles, a 75 expiry), a 30년납 on a
  20-year term, a 20년납 on a 갱신형 (cover free from month 240: net −₩6.86m), a sum assured of 0,
  and a 갱신형 만기환급형 all project, every check True; a blank sum assured raises `ValueError`.
- A premium mode other than `monthly` is read by no formula: `annual` projects as 월납.
- Zero divisors reached by inputs S accepts: `pay_factor` at a `prem_int_rate` of 0 or −1 on a
  shortened-pay point; `accel_payout_pp` at an `accel_disc_rate` of −1; `lapse_rate`'s `end /
  start` at a first-year rate of 0; `acc_mort_share` at a table rate of 0; and the decline's
  jump at a premium of 0, a sum assured of ₩1,000, whatever β. Each raises `ZeroDivisionError`.
- Checks that cannot fail: `check_waiver_reset` with the waiver off and `check_decline_timing`
  on a 비갱신형 point, each on eight of the ten points; and every check at an infinite tolerance.
- The acceleration deducts twelve months of premium wherever the month is payable, in the last
  eleven months before 납입완료 or expiry too, where fewer fall due: claims_accel on point 7 ₩169.06
  and on point 9 ₩21.05 lower than with the months due. A renewal inside the prognosis is
  ignored; no point reaches it. These move numbers S's goldens pin, and are kept in both models
  and recorded; every other defect above is a state S should never reach, refused in SEC alone.

*Names:* the four `provenance` cells of `prem_rate_table.csv`'s female 갱신형 rows (lines 12 to 15)
name [S6]'s two plan options, `1형(기본형)` and `2형(보장추가형)`, and line 8 names the male cell `online
갱신형_기본형`, the product's channel and option. They are option names in CLAUDE.md's sense, as
jplib's Endowment's `S型` and `J型` were, and M0 rewords them by design. A case-insensitive,
NFKC-normalised search of every column of the five CSVs (1,438 cells) for 144 terms — every
publisher, brand, product, plan option, document code, URL host label and file stem `sources.md`
cites, in Hangul and Latin — finds nothing else; the `model_point_table.csv` `note` column names
none. `provenance` names the supervisor's 계리가정 가이드라인, the 경험생명표 and the 완전생명표, public bodies'
tables.

*S tests:* the module pins no CSV set, but two of its tests write beside the shipped model,
`model_point_table_trunc.csv` (`test_pitfall_truncation_shortens_the_cycle_not_the_horizon`) and
`mort_table_doubled.csv` (`test_an_input_can_be_swapped_without_touching_formulas`). The
conventions' `test_every_csv_beside_the_model_is_actually_read` fails Term_KR_S once SEC CSVs
sit beside it, and so do krlib's two provenance tests, which every CSV but
`model_point_table.csv` must pass: neither `model_point_table_sec.csv` nor `lapse_pool_sec.csv`
has a `provenance` column. A generated file would need either an exemption beside
`model_point_table.csv`'s, as model points and their state, or a `provenance` column whose every
cell begins with `[std]`, `[unverified]`, `[S#]`, `[R#]` or `[REG-R#]`, none of which says
"restated from S" (§9). An SEC entry fails the `_S`-suffix test,
`test_pols_if_is_the_start_of_period_count` (SEC's `pols_if_init()` is 0 on new business) and,
at EC, the `point_id` test.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13.18, modelx
0.33.0, pandas 3.0.5, numpy 2.5.3 and modelx-cython 0.1.0 with gcc 13.3. The 1-minute load was
0.4 for S's timing and 2 to 9.5 later, beside other analyses; each figure is from
`scratchpad/bin/timed.py`, elapsed and the children's peak RSS.

- *S's run.* The read takes 0.20 s, and the ten points through both reports and seven checks
  1.93 s: 2,760 rows, every check True, 136,427 cache entries (5,931 on point 4 to 23,613 on
  point 3, about 49 a month), peak 277 MiB. The S module (119 tests) and Term's conventions (29
  and 1 skipped) give 148 passed and 1 skipped in 9.7 s, peak 328 MiB.
- *Cold depth,* by modelx's stack trace on a fresh read. S's count chain runs **four cells a
  month**: `pols_if`, then `pols_if_at` at `AFT_DECR`, `BEF_DECLINE` and `BEF_LAPSE`.
  - S's cold `net_cf` runs `4N + 4` or `4N + 5`: 965 on the 240-month points, 1,925 on point 3,
    and 3,412 at the longest cover the contract admits (세만기 90 from 19, 852 months), 2,932 on
    the 갱신형 from 19 (732); `pols_if(N)` the same or one more; the pool's at `N` 141 less.
  - S's waived share alone runs one a month back to its cycle's start: 121 on point 3, 852 on a
    세만기 90 point with the waiver on. An ascending `result_cf()` runs 10 and every check 11.
  - The prototype's cold `net_cf` runs 860 at the longest cover issued now and 120 months on,
    859 in force at 1, 740 on the 갱신형 from 19: months on the books plus 8, whatever is on. The
    count's `BEF_NB` runs plus 5, the waived share plus 2. 308,632 cached calls on the nine rows
    were all at `t` from 0 to `proj_len() + 1`. 67.7 s, peak 837 MiB.
- *Restatement,* inflation at 0 in both: 143 rows a pass (16 twins, 123 derived, 4 future),
  1,413,381 values, every report column, every count timing, every claim kind and the total, the
  state cells and the five residuals; 3,500 pool lines. The variants are 101 (point 3, every
  module), 102 (point 6, every module), 103 (point 3 at 45), 104 (point 5, the waiver and the
  pool), 105 (point 4, every module) and 106 (point 9, the waiver, the pool and the 재해사망
  uplift); the futures (3, 13), (8, 13), (101, 120) and (102, 7).
  - As shipped: 104 rows bit for bit; worst 3.6e-16 (`pols_reinstate`), residuals within
    2.8e-17; every check True on every row. 64.9 s, peak 463 MiB.
  - β 0.5, `comm_new_term_rate` 0.6, `wop_rec_rate` 0.1: 104 bit for bit, worst 4.3e-16
    (`pols_lapse_expire`). 80.6 s, 465 MiB. β 1.0, the decline at its cap: worst 3.7e-16. 91.5
    s, 465 MiB.
  - The non-zero differences are the pool's three cells only, `(1 − ρ)^(k−1)` carried and then
    `(1 − ρ)^t` applied where S raises once.
  - `current_term` in force in cycle 2, at 125, 130 and 239, against S's point 3 with its
    ceiling at 60: 1.7e-16, every check True.
  - A point counting no policy in cover with a pool, S's point 8 under a first-year lapse rate
    of 1, restated at 1 (count 0, pool 0.999989) and 2: exact and 1.5e-14.
- *Each state dropped,* over the remaining frame, the switches on, every check still True (18.8
  s, 270 MiB):

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived share | 3, 4, 104, 106 | 64, 130, 400; 64; 37; 37 | premiums +0.006 to +0.261% over the frame, +0.33% in a month; net +₩433 to +₩18,214 |
  | pool | 8 | 12 / 37 / 125 / 300 | premiums −1.05 / −1.51 / −0.54 / −0.07%; deaths −1.08 / −1.54 / −0.56 / −0.07%; in force −1.11 / −1.58 / −0.57 / −0.08% at worst |
  | pool, module off | 1, 3 | 120, 130 | counts unmoved; the pool 100% low at `t = 0`, 33.0 and 22.6% low summed |
  | premiums paid, derived | 6 | 12 / 120 / 238 | maturity −5.0 / −50.0 / −99.2%; net +₩0.40m / +₩4.01m / +₩7.95m |
  | premium of the term under way | 3, 5, 7, 9, 102 | 130, 130, 60, 400, 120 | nothing, at today's References (K14) |

- *K14,* an input moved at the valuation date, S read under it and E opened from S as it ran
  (8.0 s, 150 MiB):

  | Input moved | Point at `d` | Column | S | That term's premiums in S |
  |---|---|---|---|---|
  | cycle-2 cell (M, 50, 10), ₩21,000 to ₩23,000 | 3 at 130 | ₩21,000 | ₩23,000 | +7.28%; next decline (β 0.5) 0.3121, not 0.3266 |
  | `prem_int_rate`, 2.5% to 3.5% | 5 at 12 | ₩6,620 | ₩6,350 | −4.08% |
  | mortality ×1.2 from age 65 (an extended cell) | 7 at 60 | ₩40,040 | ₩48,050 | +19.27% |
  | (만기환급형, F, 50, 20), ₩147,500 to ₩160,000 | 6 at 120 | ₩44,250 | ₩48,000 | +8.48%; maturity ₩8,695,372.15, not ₩8,016,046.20 |
  | 건강체 male premium ratio, 0.7626 to 0.80 | 10 at 120 | ₩49,480 | ₩51,910 | +4.91% |

  A uniform ×1.1 on the mortality table moves no extended premium (40,040 both): the extension
  is a ratio of two means.
- *T4,* on the prototype's 143 rows, the switches on: at 2.5× no per-policy value moved
  (362,184), and counted values scaled to 3.2e-13; at 10⁶ policies S's absolute tolerances fail
  `check_pols_roll_fwd` on 134 rows, `check_lapse_pool` on 112, `check_pols_payer` on 70 and
  `check_net_cf` on 38. 197.9 s, peak 195 MiB.
- *Sums* (13.8 s, 283 MiB), *defects* (28.9 s, 164 MiB) and *names* as given above.
- *S compiled* for M0's toolchain test, on a scratch copy with jplib's `build_sec_cy.py`: the
  spec `t` 854, `k` 9, `x` 96 and `(x, m)` 96 × 73, a sample of `result_cf()` on all ten points.
  Built in 82 s; 41 `Projection` cells of C ints alone return C scalars, every one at its spec
  size and each size taken; compiled `result_cf()` equals modelx's on all ten points bit for
  bit. 88.4 s, peak 372 MiB, load 8.5.

#### For the orchestrator (not for the plan)

- **The analogue** is `Term_JP_SEC` after its pool step (jplib §6.1 and *Record — Term's pool*):
  the clocks, `end_mth()`, `BEF_NB` one cell a month, `premium_held` and the cycle-keyed
  `premium_mth_pp_k`/`prem_rate_mth_k`, the pool's held-then-own sum and its expiry, the premium
  scale as row vectors scanned and the anchor's mean as a cell, the float window, the W1
  refusals, and uklib's anniversary decision. Where Term_KR departs:
  - no cohort share and no `cohort_frac`/`cohort_pool_frac` chain (no selective lapsation), so
    the pool has one column, the lives counted, and the checks' tolerance is `max(policy_count()
    + pols_lapse_pool(t_entry()), 1)`;
  - S's frame ends in a maturity: `pols_if(T)` and `BEF_NB` at `proj_len()` are 0.0, so jplib's
    "survivors at `T`" sentences do not carry;
  - K14 reaches a `Projection` Reference: `prem_int_rate` prices the shortened-pay premium;
  - `current_term` couples 전기납 to the frame (decision 1);
  - the claims total needs Neumaier (up to four kinds), where jplib's was left to right;
  - the window is in months (36), not years; the acceleration has no bar near expiry, so no
    `current_term` refusal of it is needed;
  - krlib's provenance rulings reach the generated files (decision 3).
- **Proposed SecSpec** `"Term_KR_SEC"`:
  - `twin="Term_KR_S"`; `column_map` default (`pols_if_init` → `policy_count`, once M0 adds the
    column); `duration_of` default (all new business).
  - `derived`, each with its reason: (1, 130) the anchor mid-term, ₩15,080 carried, a full pool,
    module off; (1, 239) its last month, a one-row frame and a maturity at `t = 0`; (3, 130) the
    갱신형 anchor in cycle 2, ₩21,000 carried, a share waived, a full pool; (3, 120) a 갱신 at the
    valuation date, today's scale, the column blank, the waiver reset; (3, 119) the first
    decline at `t = 0` over the column; (4, 64) `current_term` mid-cycle, a share waived; (5,
    130) shortened pay past 납입완료, the column carried; (6, 120) the 만기환급형 mid-term, the premiums
    paid derived; (8, 125) the pool reinstating; (9, 235) the binding acceleration cap inside
    the deduction's last months; (7, 170) the oldest 세만기 point in its last year; (10, 120) the
    재해사망 split mid-term.
  - `future=((3, 13),)`: 13 months on, off an anniversary, where S's decline would fire at
    duration −1 without the guard.
  - `state` and `twin_state`: `premium_mth_pp_init` (S's `premium_mth_pp(d)` where `d > 0` and
    `d % (12 policy_term()) != 0`, else NaN) and `wop_waived_frac_init`
    (`s.wop_waived_frac(d)`); `cum_prem_pp_init` (S's `cum_prem_pp(d − 1)`) only if decision 2
    keeps the 갱신형 만기환급형.
  - `companions={"lapse_pool_sec.csv": _term_pool}`, columns `point_id`, `lag`,
    `lapse_pool_init`, `s.pols_lapse(d − k) × (1 − ρ_m)^(k − 1)` at `s.reinstate_rate_eff()`,
    every row in force.
  - `exempt={"result_pols"}` (it gains `pols_new_biz`); at EC the six labels stay S's (`sex`,
    `renewal_type`, `rate_class`, `maturity_form`, `premium_mode`, `contract_boundary`),
    `twin_arg_map` maps S's `claims(t, None)` to `"ALL"`, and `c4_also` asks `pols_if_at` at
    `BEF_NB` to `AFT_DECR` and `claims` at `DEATH` to `ALL` in every month `0 .. proj_len()`.
  - T2's full grid: the 123 derived and 4 future rows of *Measurements* with the three Reference
    passes, and the variants still to add (*Splice months*); a core near 30.
- **M0 item 0 for Term_KR_S:**
  - the caps bound second: `mort_rate` (Projection line 843), `acc_mort_share` (875),
    `renewal_decline_rate` (978–979), with krlib's caps test, its decline background β = 1
    (0.467 at 119 on point 3) and a factor or table past each other bound;
  - the count: `pols_if_init()` (1100–1106) returns the literal 1.0; a `pols_if_init` column,
    1.0 on every point, before `note`, read by it, and a count test at 2.5;
  - the two writers moved to a temporary copy; no CSV-set test to put in subset form;
  - `prem_rate_table.csv` lines 8 and 12 to 15 reworded off `1형(기본형)`, `2형(보장추가형)` and `online
    갱신형_기본형`;
  - no name to rename (`pols_lapse_expire` is not the retired `pols_expiry`).
- **Decisions,** each with a recommendation:
  1. *`current_term` in a later cycle:* frame `12 min(N_y, k0 n)` and 전기납 resolving to it, S's
     own formula; it equals S with the ceiling lowered (measured). Recommend it, with a test of
     its own, since no S row is its twin.
  2. *The 갱신형 만기환급형:* refuse it in `Data` (the contract does not write it) and derive the
     premiums paid from the premium column. Otherwise carry `cum_prem_pp_init`, history.
  3. *The provenance rulings:* exempt the files the spec generates, named from its
     `model_point_file` and `companions`, as model points and their state, and keep the rule for
     any companion that is an assumption (a re-based scenario elsewhere in krlib). A tag column
     would need a tag no vocabulary entry fits.
  4. *The premium column's grain:* a whole number of won above 0, as jplib's; 10-won multiples
     would match [S12]'s quote but not every scale.
  5. *Both int References as floats,* `reinstate_window` 36.0 and `accel_prognosis_months` 12.0,
     each refused unless whole.
  6. *The acceleration's deduction past 납입완료,* kept in both and recorded.
  7. *The oldest attained age:* the composite's scalar envelope admits a 30년만기 at 65, so `x` is
     95; bounding the expiry at 90 would make it 90.
- **Not explained in S:** why the acceleration deducts twelve months of premium past 납입완료 and
  expiry; why `premium_mode()` exists, unread and unvalidated; and why `pols_lapse_pool(0)` is
  the int 0. One slip in S's documents: `technical-notes.md`'s check table writes
  `check_decline_timing`'s test as `(t + 1) mod n = 0`, where the model tests `(t + 1) % (12
  n)`.
- **The names search's 144 terms** (NFKC, casefolded; Latin tokens of three letters or fewer,
  and `ca1` and the four-digit codes, matched as whole words): the nine carriers' legal names,
  short names and romanizations (한화생명보험(주), 한화, hanwha, 흥국생명보험, 흥국, heungkuk, 삼성생명보험, 삼성,
  samsung, 신한라이프생명보험, 신한, shinhan, KB라이프생명보험, KB, 교보라이프플래닛생명보험, 교보, kyobo, 라이프플래닛, lifeplanet,
  푸본현대생명보험, 푸본, fubon, 현대생명, 미래에셋생명, 미래에셋, mirae, AIA생명, AIA, 오렌지라이프, orange), the re-publisher
  and two news outlets (인스클레임, 보험저널, 보험매일); every product title ([S1] to [S24]: e정기보험, 온라인정기보험,
  인터넷정기보험, 내리사랑정기보험, 신한SOL, SOL, 착한정기보험Ⅱ, 교보라플, 라이프플래닛e정기보험Ⅱ, 원패스, 헤리티지, 경영인을 위한 정기보험, H종신보험,
  하나로, e종신보험, 더해주는 종신보험, 자유설계보장보험, 스마트 정기보험); the plan options (1형, 2형, 기본형, 보장추가형, 일반형, 걷기할인형,
  1종, 2종, 재해보장형, 슈퍼우량체, 건강고객, 갱신형_기본형, online); the document codes and file stems
  (제26-CA1-0030호, LO01011, LO01012, 2209-A01_A17, CM090101, HPPC61S0N, Form120, (2601), (2501),
  (2404), the 13 `fileNo`s, the three `cms_…` stems, 20260417, 20251003); and the URL host
  labels (hanwhalife, lifeplanet, aia.co.kr, insclaim, insjournal, casenote, glaw, scourt, kiri,
  insure.or.kr, fsc.go.kr, law.go.kr, kidi). Hits: `기본형` (5), `1형` (4), `2형` (4), `보장추가형` (4),
  `갱신형_기본형` (1) and `online` (1), all in `prem_rate_table.csv`'s `provenance`, lines 8 and 12 to
  15; nothing else in any column.
- **Cache sizes for M0's toolchain test** (`test_cython_toolchain_kr.py`, compiling `Term_KR_S`
  as jplib's compiles `Term_JP_S`): the longest frame is the longest cover `product-spec.md`
  admits, the 세만기 90 from the youngest issue age, 19: 71 years, 852 months, `t = 0 .. 851`.
  - `t`: 852, one more for the checks' `pols_if(t + 1)`, and one of headroom: **854**;
  - `k`, the cycle index `term_start_age`, `term_len`, `term_pay_years` and `pay_factor` take: a
    갱신형 from 19 renews to 80 in seven cycles, the last of one year, so 7, one to hold it and one
    of headroom: **9**;
  - `x`, `mort_rate_at_age`'s and `acc_mort_rate_at_age`'s attained age: at most 94, on a 30년만기
    from 65 (no age shift in krlib): **96**;
  - `(x, m)`, `mort_table_mean`'s start age and length: `x` takes the attained age's size, 96 (a
    term starts at 79 at the latest, or at the anchor's 40), and `m` at most 71 years: **(96,
    73)**.
  The constants: issue ages 19 to 65, the ceiling 80, a 10-year 갱신형 cycle, 년만기 10, 20 or 30, 세만기
  60, 65, 70, 80 or 90; every shipped point lies inside. Rehearsed on a scratch copy: 41 cells
  at these sizes, each size taken, compiled equal to modelx bit for bit; the sample's untyped
  cells are the seven checks, their residuals, `pols_decline`, `pols_lapse_expire`,
  `accel_cap_binds`, `premium_mode`, `model_point` and the two reports.
