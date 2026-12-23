# In-Force Implementation Notes

**Status:** Draft, 2026-12-22. `LTC_KR_SEC` is [`LTC_KR_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there, in any month from issue to the 만기 (*man-gi*, the end of cover), and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in
`BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the
model takes at its C step (KRLIB-SEC-PLAN.md KR2). At this stage, `"E"`, it runs in modelx
alone: its timings and kinds are `LTC_KR_S`'s strings, `Projection` takes a `point_id`, and
its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `LTC_KR_S` on another time axis, and it reads `LTC_KR_S`'s assumption tables in place,
> every assumption unchanged: the morbidity basis is built in public from the
> 노인장기요양보험 통계연보 [R4], the mortality table is a documented construction, and the
> care-state mortality, the lapse and the expenses are **[std]** standardizations. Replace
> them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/long_term_care/run_sec.py            # point 1: the anchor, issued at t = 0
python products/long_term_care/run_sec.py 14         # point 14: the anchor in force 240 months
python products/long_term_care/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows of `result_cf()` for `LTC_KR_S`'s point 1, with the policy
counts behind them. Three lines to the same thing for point 14:

```python
import modelx as mx
model = mx.read_model("products/long_term_care/LTC_KR_SEC")
model.Projection[14].result_cf()     # point 14, the anchor at the end of its 20년납
```

`Projection` takes a `point_id`, as `LTC_KR_S`'s does: `Projection[14]` is point 14.
`result_cf()` has `LTC_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`LTC_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "ganbyeong boheom", its
monthly benefit the "ganbyeong yeongeum", the end of cover the "man-gi", the age basis "man
nai", the grades the tables' codes, g1 to g6, and amounts are in KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the 만기 instant, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`; `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man nai*, age
  last birthday); the 보장개시일 (*bojang gaesiil*, the start of cover, 90 or 180 days),
  inside which a certification voids the policy and refunds its premiums; the 감액기간
  (*gamaek gigan*, the reduced first years); the lapse curve and the 납입기간 (*napip gigan*,
  the payment period); the 계약자적립액 (*gyeyakja jeoklipaek*, the account) and the
  해약공제 (*haeyak gongje*, surrender charge) run-off; the rider's wait,
  `dementia_wait_mths`; and renewal commission. `end_mth()` is `LTC_KR_S`'s frame from issue
  on that clock, `12 (term_age − issue_age) + 1` months, its last row the 만기 instant.

Point 14 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained 만나이 60, and its frame has 361 rows, `t = 0 … 360`; `LTC_KR_S` projects the same
months as its rows 240 to 600. Its 20년납 has just ended, so it pays no premium from `t = 0`.
Point 28 is the 180-day point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 554 rows.

A third clock is each 간병연금 cohort's own: the months since its 진단확정일 (*jindan
hwakjeongil*, the certification date), on which its instalments run, each of the first
`annuity_guar_mths` paid on every life certified and each after them on the lives alive in
care at the cohort's last anniversary of its certification, its survival test, up to
`annuity_max_mths` instalments. No valuation date moves it; the cohort's survival,
`care_surv(s, t)`, is `LTC_KR_S`'s partial product of its care-state survival from its
certification month `s` to `t`, both on the valuation clock.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality and morbidity tables at the attained 만나이; the 보장개시일 and its voids; the 감액기간; the lapse curve and the premium's end; the 미지급형 cliff at the 납입기간's end; the account and the 해약공제's run-off; the rider's wait; renewal commission from policy month 12; the 만기 instant | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t // 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`LTC_KR_S`'s, now stepping on each anniversary of the valuation date, so the maintenance
charge is in valuation-date won for every point of a block alike. Acquisition and the
initial commission are charged per policy issued, in the issue month, and not inflated, as
in `BasicTerm_SE`: a point in force at the valuation date pays neither.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`LTC_KR_S` computes: every cell the two models share agrees, bit for bit, at every argument
`LTC_KR_S` evaluates in its sweep, but `pols_if_init()`, now the count already in force at
the valuation date, 0 for new business, `model_point()`, a row of another table, and
`result_pols()`, which gains `pols_new_biz`. Outside the frame, at `t = −1` and at
`proj_len()`, which no report reads, `LTC_KR_S` reads its tables where this model answers 0.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `LTC_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the basis
each policy was priced on, and the opening state, each column measured at the valuation
instant, the start of month 0, before any month-0 event, a share per policy in force:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months in force, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `prem_int_rate` | the 예정이율 (*yejeong iyul*, pricing rate) the policy was priced on, fixed at issue: 2.0% 연단위 복리 on every shipped point, the rate one carrier discloses [S1] |
| `surr_chg_ratio`, `surr_chg_years` | the 해약공제's ratio to the monthly premium and the years it runs off over, fixed at issue |
| `pols_healthy_init` | the share never certified at a grade |
| `pols_light_init` | the share certified at a grade below the point's gate, the light state |
| `pols_care_init` | the share certified at the gate or above, in care, the annuity's lives |
| `pols_dem_init` | on the rider, the share already paid the 치매진단급여금 (*chimae jindan geubyeogeum*, the dementia benefit) |

The three compartments are every policy in force and sum to 1, within
`Data.state_sum_tol`, 1e-10; the rider's ledger runs beside them. A point not yet in force,
`duration_mth` 0 or less, holds the issue values: a healthy share of 1 and nothing else.
`LTC_KR_S` carries the basis as three References, one for every point; here each is the
point's, because a block holds policies priced in several years
(KRLIB-SEC-PLAN.md §6.6, *Decided* 4). `av_table.csv`, the account's run-off anchors, is the
one file both models read: it has no per-vintage rows to carry.

**The 간병연금 cohorts** are the companion `ann_cohorts_sec.csv`, one row a point and a cohort:
`point_id`, `z`, the months since the cohort's 진단확정일, and three columns:

| Column | What it holds at the valuation instant |
|---|---|
| `ann_live_init` | the cohort's lives alive in care, a count |
| `ann_paid_init` | the lives its instalments of the year under way are paid on, a count: every life certified inside the guarantee, the lives alive at its last survival test after it; blank where `z` is a whole number of years at or past `annuity_guar_mths`, its test the valuation month's own event, and read nowhere else |
| `ann_amount_init` | the monthly instalment per life, the 간병연금 amount and its 감액 both frozen at certification |

A point holds `z` 1 to `min(annuity_max_mths − 1, duration_mth − wait_mths)`, since nothing
is certified inside the 보장개시일 and a cohort's last instalment is its `annuity_max_mths`th;
a point without the annuity, or valued inside its 보장개시일, holds none. The two counts are
counts beside `policy_count`, not shares of it: inside the guarantee a cohort's paid lives
include those who have died since, so a point whose count has run to 0 can still owe
instalments, and a share of the count could pass 1 on inputs `Data` accepts. The cohorts'
live lives sum to the care lives, `policy_count × pols_care_init`, where every cohort since
cover attached is in the window, and to at most them where older ones have passed their
cap. The count the cohorts hold at the instant, `ann_held_init()`, scales the tolerances of
the two checks they enter.

Each column is history. `LTC_KR_S` rebuilds every one from issue on today's morbidity,
mortality and lapse tables, its References and its 예정이율; here they are read as the row
holds them, and a row read from `LTC_KR_S` under References of its own carries the history
of that basis (UKLIB-SEC-PLAN.md K14). An event that falls at the valuation date itself is
month 0's, made at the valuation date's References and tables, as on a point issued then: a
cohort whose survival test falls at the valuation instant is tested in month 0.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault, and a state `LTC_KR_S` never brings a point
to: the issue values on a point not yet in force, lives in care inside the 보장개시일, a light
state on a g6 point, whose gate leaves none, and a rider's ledger without the rider;
`Data.ann_cohorts` refuses the companion the same way, naming its lines, the cohorts' lives
past the care lives, and an amount below the smaller annuity on a cohort certified past the
감액기간, where `LTC_KR_S`'s blend never falls below it; and `Projection.proj_len` refuses a
point the contract does not issue, outside the issue ages 30 to 70 or past the 100세만기, an
annuity cap or guarantee off whole years or outside the contract's, a mortality table short
of the contract's ages, a prevalence, incidence or dementia table on which a logistic or the
sub-65 carry-down overflows, a prevalence rounds to 1 or a month's entry rate passes 1 at an
age of the contract, where `LTC_KR_S` raises a bare error or projects a share below 0, a
point past its frame, a point whose cohorts do not hold its window, a rider's ledger before
its first diagnosis or above the compartments, and a Reference outside its domain, naming
the point. The model reads every column of `model_point_table_sec.csv` but the three that
record where the generator took each shipped row from: `row_kind`, `source_policy_id` and
`source_mth`. An administration extract without them reads and projects the same numbers;
`run_sec.py` reads `policy_id`, and the generator's columns where the table carries them, to
say where a point came from.

## The model points

No row of `model_point_table_sec.csv` or `ann_cohorts_sec.csv` is typed by hand. Every one is
generated from `LTC_KR_S` and its table by `tests/kr_sec_support.py`, from the `LTC_KR_SEC`
entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an edit to an
`LTC_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py LTC_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `LTC_KR_S`'s worked example and its designs |
| 10 | derived | S point 1 at S month 4 | a month into cover: one cohort, in its guarantee and its 감액 |
| 11 | derived | S point 1 at S month 16 | the first cohort a month past its first test, and a cohort tested at the instant |
| 12 | derived | S point 1 at S month 122 | the window full, the oldest cohort's last instalment at `t = 0` |
| 13 | derived | S point 1 at S month 130 | mid-year, a cohort at every month of the year |
| 14 | derived | S point 1 at S month 240 | the 20년납's end at `t = 0`, premiums stopping |
| 15 | derived | S point 1 at S month 300 | 만나이 65, the sub-65 basis's end |
| 16 | derived | S point 1 at S month 600 | the 만기 instant: a one-row frame and the maturity at `t = 0` |
| 17 | derived | S point 4 at S month 120 | the point without the annuity, the progression's cap binding |
| 18 | derived | S point 5 at S month 16 | the rider's g6 point, its ledger a month old |
| 19 | derived | S point 5 at S month 420 | the longest cover at 만나이 65 |
| 20 | derived | S point 6 at S month 120 | the g1 point at its 10년납 end, every cohort since cover attached in the window |
| 21 | derived | S point 7 at S month 63 | the 60-month cap's point, its window full, on the level lapse |
| 22 | derived | S point 7 at S month 84 | the 표준형 point, its 해약공제 run off |
| 23 | derived | S point 8 at S month 181 | the loaded rider's point a month past 만나이 65 |
| 24 | derived | S point 9 at S month 3 | inside its 180-day 보장개시일: voids in months 0 to 2 |
| 25 | derived | S point 9 at S month 25 | its two-year 감액 just ended |
| 26 | derived | S point 9 at S month 500 | the progression's cap binding |
| 27 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 28 | future | S point 9, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `LTC_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds there, so the row continues the S projection from
there: point 14 opens with 0.645034 policies, 99.1551% healthy, 0.6757% light and 0.1692%
in care, its 119 cohorts holding 0.000911 lives paid on. Its `policy_id` is the S row's with
the month appended, `LTC-000001-M240`, and a future row's carries the months to issue,
`LTC-000009-F13`. Row `t` of a generated point is month `t + source_mth` of its S point. No
row is read from `LTC_KR_S` under References of its own: the rider's `min`, the one path the
shipped References leave unreached, binds only on a heavy lapse table, which the tests' splice
reads.

## Counts and timings

Every count of lives is `policy_count()` times a share per policy counted, a recursion that
holds no count, as in jplib's `LTC_JP_SEC`: the three compartments, `pols_healthy_frac`,
`pols_light_frac` and `pols_care_frac`; the rider's ledger, `pols_dem_frac`; and the month's
certifications, the `*_frac` entries. So the count enters the projection once, and no value
per policy, the account, the surrender value, an instalment, moves with it. The 간병연금 is
the one ledger in counts: the cohorts certified in the frame are its certifications, and the
cohorts certified before it are the companion's counts.

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`LTC_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`, the three compartments;
- `BEF_LAPSE`, after the month's deaths;
- `AFT_DECR`, after its lapses and voids, which is the count carried into `t + 1`.

The recursions' base is `t_entry()`, the first month on the books: 0 for a point in force or
issued at the valuation date, `k` for one issued `k` months on, and nothing is counted
before it. The months of cover are `in_cover(t)`, every row but the last; at the last, the
만기 instant, `pols_maturity` takes the lives left and no cash flow moves, so the count
carried into `t = proj_len()` is 0.0. A point valued at its 만기 instant is a frame of that
row alone.

Each check's tolerance that a count enters is scaled by `max(policy_count(), 1)`, and the
annuity ledger's and the statement's by `max(policy_count() + ann_held_init(), 1)`, where
`LTC_KR_S`'s are absolute: a residual is rounding on that many lives, and the checks close
on ten million policies.

## Departures from LTC_KR_S

Each rewritten formula, and why. A formula not named here is `LTC_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `in_cover`, `pols_new_biz` | the two clocks, the frame and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_healthy_init`, `pols_light_init`, `pols_care_init`, `pols_dem_init`, `ann_live_init`, `ann_paid_init`, `ann_amount_init`, `ann_window`, `ann_held_init` | the opening state's accessors, new; the cohorts read from the companion |
| `prem_int_rate`, `surr_chg_ratio`, `surr_chg_years` | the basis, the point's columns in place of `LTC_KR_S`'s References |
| the `*_frac` cells, and every count as `policy_count()` times one | count-free shares, as in `LTC_JP_SEC`; the rider's ledger's `min` keeping a NaN bound |
| `ann_carried`, `ann_count`, `ann_pay`, `ann_tests` | the cohorts certified before the valuation date carried from the companion, each added in `LTC_KR_S`'s order |
| `pols_if_at`, `pols_if_init`, `pols_void`, `pols_maturity`, `result_pols` | `BEF_NB`, the count in force at the valuation date, the outflows inside the frame, and the new business beside the count, `result_pols`' rates read inside the frame alone |
| `age`, `policy_year`, `red_factor`, `cum_prem_pp`, `prem_accum_factor` | the policy clock; the accumulation factor keyed by the policy month |
| `mort_rate`, `lapse_rate`, the incidence and progression rates, `mort_rate_at_age` | 0 outside the frame, and each table read through the `Data` cell that checked it; an age below the table refused by name |
| `prev_param`, `lapse_param`, `dem_param`, `share_ge_at`, `share_slope_at`, `sub65_gradient`, `disclosed_inc_at`, `av_ratio_at` | `LTC_KR_S`'s own arithmetic, each table read through the `Data` cell that checked it |
| `pols_death_act`, `pols_death_care`, `pols_lapse`, `ann_amount_at` | inside cover alone: `LTC_KR_S`'s frame guard, `t < 0 or t >= proj_len() - 1`, rebased to `in_cover(t)`, and the guard added to the amount |
| `inflow_care_at`, `inc_rate_light_at`, `dem_inc_rate_at` | each floor keeping a NaN, so that it fails a check |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `av_pp`, `surr_chg_pp`, `cv_pp` | on the policy clock, from the point's basis |
| `claims`, `claim_expenses`, `premiums` | inside cover alone; the total of the seven kinds in `LTC_KR_S`'s order |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| the six checks | their tolerances scaled with the count and the cohorts; the nesting's slacks keeping a NaN |
| `Data.model_point_table`, `Data.ann_cohorts` and the new `Data` cells | the in-force interface, the codes and the ranges; each assumption table checked before a value of it is read |

Kept, and recorded: the rider's ledger runs on the dementia mortality alone, as
`LTC_KR_S`'s does, not on the compartments' decrements, so on a heavy lapse table it would
pass the count, and its `min` holds it there (KRLIB-SEC-PLAN.md §6.6, *Decided* 6).

## Tests

`tests/test_long_term_care_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and the
product's facts: the splice, each S point restated in force at months that straddle the
product's events and continuing S's projection in every cell, the published incidence and
its ratio among them, on a heavy lapse table where the rider's `min` binds and under
mortality multiples at which the care-state, the light-grade and the rider's caps bind;
future new business, S's projection `k` months on; the recursions' rules and the chains one
cell a month; the count algebra on the committed points; the malformed tables and cohorts,
the tables whose rates leave their range, the contract's bounds and each Reference's domain,
each threshold at its edge and one float past it, and the refusals in their order; the state
read, not recomputed; regeneration; and the Phase 1 fingerprint. By default it runs a core
of the splice grid, which a test holds to reach every branch the full grid reaches; with
`KRLIB_SEC_FULL=1` it runs the rest. `tests/test_model_conventions_kr.py` holds the twins to
`LTC_KR_S` cell by cell.
