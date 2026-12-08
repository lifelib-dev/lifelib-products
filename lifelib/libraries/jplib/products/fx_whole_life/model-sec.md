# In-Force Implementation Notes

**Status:** Draft, 2026-12-08. `FXWholeLife_JP_SEC` is [`FXWholeLife_JP_S`](model.md) taught
to project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models, 外貨建終身保険 in US dollars, in its two
shapes: the level-premium LEVEL shape, with its 増加死亡保険金額, its 低解約返戻金特則 and its
自動振替貸付, and the single-premium SINGLE shape, with its 積立利率適用期間, its 市場価格調整
and its 目標値 rider. This page says what running in force changes. The suffix adds
lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled
form, as in `basiclife/BasicTerm_SC`, which the model's next step adds (JPLIB-SEC-PLAN.md
J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `FXWholeLife_JP_S` on another time axis, and it reads `FXWholeLife_JP_S`'s assumption
> tables in place, every assumption unchanged: the contractual mechanics are sourced, the
> three charge rates are back-solved from one carrier's published guaranteed
> surrender-value run, and the mortality table is a **[std]** construction anchored to
> individual published rates, as [`model.md`](model.md) explains. Replace all of it with
> company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/fx_whole_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/fx_whole_life/run_sec.py 15         # point 15: the APL point in force 5 months
python products/fx_whole_life/run_sec.py --block    # every model point, summed row by row
```

The first prints the first twelve months of point 1, whose frame is `FXWholeLife_JP_S`'s
point 1's month by month, with the policy counts behind them. Three lines to the same thing
for point 15:

```python
import modelx as mx
model = mx.read_model("products/fx_whole_life/FXWholeLife_JP_SEC")
model.Projection[15].result_cf()
```

`Projection` takes a `point_id`, as `FXWholeLife_JP_S`'s does, until the model's C step
indexes it by position. `result_cf()` has `FXWholeLife_JP_S`'s columns — `pols_if`,
`premiums`, `claims_death`, `claims_lapse`, `conversions`, `claim_expenses`, `expenses`,
`commissions`, `net_cf`, the yen translation `net_cf_jpy` and `fx_spread_jpy`, and the
end-of-month `av_pp` and `cv_pp` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`FXWholeLife_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month,
second. `result_av()` keeps the per-policy fund and the values between it and the
解約返戻金, on the same rows.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "gaika-date shushin hoken", its options are
named in English, the 自動振替貸付 "APL", and amounts are in USD, the yen columns in JPY.

The runner is `Endowment_JP_SEC`'s, `--cython` and `--build DIR` among its options; they
run the compiled model from the model's C step on, and until then `--cython` stops with
the library's `build_sec_cy.py`'s message that the model has no `sample_sec.py`.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover, the end of the terminal age.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  mortality table's. `end_mth()` is `FXWholeLife_JP_S`'s frame from issue on that clock,
  `12 (ω − x + 1)`, where `ω` is the sex's terminal age, the first whose rate is 1, 109
  male and 113 female; its last twelve months are the terminal age, in whose first every
  policy dies. The closed form needs no chain of calls.

The fund, `av_pp(t)`, its 予定利率 benchmark, `av0_pp(t)`, and the surrender value,
`cv_pp(t)`, keep `FXWholeLife_JP_S`'s **time-point** reading: the value at time `t`, the
start of month `t`, before the month's premium, so the value at `t = proj_len()` is the
closing value of the frame's last month, which `result_cf()` publishes.

Point 9 is the anchor cell in force 125 months. At `t = 0` it is in policy year 11, the
insured at attained age 50; its frame has 715 rows, `t = 0 … 714`, and `FXWholeLife_JP_S`
projects the same months as its rows 125 to 839. It pays its premium at `t = 0` to 114, to
払込満了 at policy month 240. Point 28 is the path point to be issued 13 months after the
valuation date: `duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0
to 12 are zeros, and its frame has 913 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age and the lapse table by policy year; the 契約初期費用's step, at policy month 24 on the LEVEL shape and on the single premium on the SINGLE; the premium term and 払込満了, 終身払 paying to the end of cover; the 自動振替貸付's window; the 特別積立金 at the tenth and twentieth anniversaries; the 解約控除, stepping down each anniversary to policy month 119; the 市場価格調整's place in its 積立利率適用期間, 0 at each 積立利率計算基準日; the 低解約返戻金 ramp in the four years before 払込満了; the 目標値's one-year dead zone; the renewal commission from policy month 12 to 払込満了 and the trail for seven years; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; the FX path, `fx_rate(t)`; `apl_int_rate`, applied to the advance from the valuation date on; the declared rate, the floor and the rate move, held flat |

Expense inflation runs on `t`, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date dollars, for every point alike. Acquisition, $300
per policy issued, and the initial commission, 90% of a year's premium on the LEVEL shape
and 5.5% of the single premium on the SINGLE, are charged in the issue month and not
inflated, as in `basiclife/BasicTerm_SE`. The APL's loan rate is an assumption from the
valuation date on: an advance carried in grows at it from then, and the growth before is
history.

The FX path moves to the valuation clock too (D7, D8). `FXWholeLife_JP_S` reads its one
path, `fx_path_table.csv`, by policy year from issue, a step a year. This model reads
`fx_path_sec.csv` by month from the valuation date, a step function, its last level
carried forward, each point on the path naming its own copy in `fx_path_id`: the twins read
`FXWholeLife_JP_S`'s path, policy year `y` at month `12 (y − 1)`, as `strengthening`; a
point restated at month `d` a copy re-based by `d`, `strengthening-M125`; and one issued
`k` months on a copy re-based by `−k`, `strengthening-F13`, which holds no level before
its issue month. So the two models agree on the rate of exchange in every month, and the
yen columns of a point in force translate its dollars at the rate its own month reads.
`fx_ttm` stays each point's flat TTM where the path is off; every point ships ¥159.43.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`FXWholeLife_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `FXWholeLife_JP_S` charges acquisition and the initial commission on
the count in force at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `FXWholeLife_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, six columns of opening state and the point's path, beside `fx_path_sec.csv`, the
paths. Each state is measured at the **valuation instant**, the start of month 0, before
any month-0 event. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References and the tables of the valuation date, as it is
on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on
a point valued on its tenth or twentieth anniversary, that anniversary's 特別積立金 is month
0's first event, made at today's rate on the fund and its benchmark carried in. Each column
is what the policy has had, never re-derived from a Reference or a table, which is an
assumption from the valuation date on, so that an assumption changed there reaches back
over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force, the 自動振替貸付 cohort apart; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_if_apl_init` | policies, 0 or more | the start of month 0 | the 自動振替貸付 cohort: the policies in force whose premiums the APL advances, `FXWholeLife_JP_S`'s `pols_if_apl`; 0 without the APL |
| `loan_pp_init` | US dollars a policy of the cohort, 0 or more | the start of month 0 | the cohort's average advance, every premium advanced and its interest to the valuation date, `FXWholeLife_JP_S`'s `loan_pp`: count-free, so that `loan_total` opens at its product with the cohort |
| `av_pp_init` | US dollars a policy, 0 or more | the start of month 0, before the month's premium and any 特別積立金 due then | the 積立金, `FXWholeLife_JP_S`'s `av_pp_bef_sr` |
| `av0_pp_init` | US dollars a policy, 0 or more | the same | the 予定利率 benchmark the 増加死亡保険金額 and the 特別積立金 are measured against, `FXWholeLife_JP_S`'s `av0_pp` |
| `idb_pp_init` | US dollars a policy, 0 or more | the end of the month before | the 増加死亡保険金額 the ratchet holds, its running maximum, `FXWholeLife_JP_S`'s `idb_pp(d − 1)`; 0 on the SINGLE shape and without the ratchet |
| `premium_jpy0_init` | yen, 0 or more | issue | the yen paid for the single premium at the issue date's TTM and spread, the base of the 目標額 and of the dynamic surrender; 0 on the LEVEL shape |
| `fx_path_id` | text | — | the path of `fx_path_sec.csv` a point with `fx_path` reads; blank on any other |

The two strands are the APL's whole state: a paying policy has had no premium advanced, and
the cohort's advances are one aggregate, so no companion table is needed. What the contract
fixed at issue and the clock gives is derived, and carries no column: the 契約初期費用 rate
in force, the 解約控除, the 市場価格調整's place in its period, the 低解約返戻金 step, the
dead zone, the commission windows, the top-up dates and the prospective benchmark
`av0_pro_pp`. `credit_rate`, `guar_floor` and `mva_delta` keep `FXWholeLife_JP_S`'s names,
the declared rate in force, the floor fixed at issue and the rate move since the rate was
set, as at the valuation date. A point in force has not converted.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which
record where the generator took each shipped row from, it never reads, and an
administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the nine in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a flag, `low_cv`, `idb_ratchet`,
`target_on`, `dyn_lapse`, `apl_on`, `yen_in`, `yen_out` or `fx_path`, that is not True or
False, 1 or 0, since `FXWholeLife_JP_S` reads each with `bool`, and `bool` of a blank is
True; a `shape`, a `sex`, a `currency`, an `idb_basis` or a `target_action` it does not
know, an AUD point among them, which `FXWholeLife_JP_S` projects as if it were USD; an
issue age, a premium term or a 積立利率適用期間 that is not a whole number, 0 or more; a sum
assured of 0 or less; on the LEVEL shape a monthly premium of 0 or less or a single
premium, and on the SINGLE shape a single premium of 0 or less, a monthly premium or a
premium term other than 1; each election off the shape that writes it, the target and the
dynamic surrender on the SINGLE shape alone and the APL on the LEVEL shape alone; the
低解約返戻金特則 on a 終身払 point, which has no 払込満了 to release it at; a target without
an action; a declared rate or a floor that is not a finite number, 0 or more, or a declared
rate below the floor; a rate move that is not finite; a 積立利率適用期間 on the LEVEL shape,
or none on the SINGLE; a target multiple, a TTM, a spread or a mortality factor that is not
a finite number in its range, a blank mortality factor among them, which
`FXWholeLife_JP_S` reads as certain death; a point on the FX path whose `fx_path_id` names
no path; and an opening state that is not a finite number, 0 or more, a state on a point
not yet in force, an APL state on a point without the APL, an advance without a cohort, an
uplift on the SINGLE shape or without the ratchet, a yen premium on the LEVEL shape, and
none on a SINGLE point in force. Each assumption table is checked before a value of it is
read: the mortality table's ages whole and one row an age, from its first to its last, for
each sex, each with a terminal age; the lapse table's policy years whole and one row a year
from 1, for each shape; each charge once for each shape, in its range; the paths' months
whole, 0 or more, once each in a path; and every rate a number in its range, each fault
named by its lines.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- on every point, first, a Reference any point reads, every point or some, that is not a
  finite number: a bound of the contract, `issue_age_min_level` and the rest, which must
  also be whole, since they print in the refusals as whole numbers; a tolerance,
  `roll_fwd_tol`; the dead zone, `target_dead_zone_mths`; the dynamic surrender's
  `dyn_lapse_beta`, `dyn_lapse_floor` and `dyn_lapse_cap`, whose clamp would read a cap or
  a floor of NaN as none; the APL's `apl_nonpay_share`, `apl_int_rate` and
  `apl_int_rate_max`; the commission rates, `comm_init_rate` and `comm_renewal_rate`,
  which the LEVEL shape alone reads, and `comm_init_single_rate` and `comm_trail_rate`,
  which the SINGLE shape alone reads, so that an extract of the other shape would take a
  rate that is not finite without a word; and the commission windows,
  `comm_renewal_start` and `comm_trail_years`. A value one point refuses every point
  refuses, a point that does not read it among them (JPLIB-SEC-PLAN.md §4). The three
  expenses and the expense inflation are not refused: an expense reaches every point, and
  the inflation every point whose frame reaches the valuation date's first anniversary,
  and a value that is not finite fails the cash flow statement's check wherever it
  reaches;
- a point the contract does not issue: an issue age outside `issue_age_min_level` to
  `issue_age_max_level`, 6 to 80, on the LEVEL shape, or outside `issue_age_min_single` to
  `issue_age_max_single`, 0 to 90, on the SINGLE; and a 積立利率適用期間 outside
  `rate_period_y_min` to `rate_period_y_max`, 15 years, the one period whose 市場価格調整
  table is published. `FXWholeLife_JP_S` projects each;
- a terminal age past `omega_age_max`, 113, the last age the model's arrays will hold, or
  below the issue age; a cover that reads `mort_table.csv` below its first age, 18; and a
  premium term past the end of cover;
- a point whose cover ended at or before the valuation date;
- a Reference off its range, on the points that read it: the dead zone a whole number of
  months, 0 or more, on the target points; `dyn_lapse_floor` from 0 to `dyn_lapse_cap` on
  the dynamic surrender's; `apl_nonpay_share` from 0 to 1, and `apl_int_rate` from 0 to
  `apl_int_rate_max`, the 年8% the 約款 caps it at, on the APL points; the renewal
  commission's start a whole number of months on the LEVEL shape, and the trail's years a
  whole number on the SINGLE;
- a 市場価格調整 with no real value: on the SINGLE shape with a period longer than a year,
  the factor's base, `1 + (mva_delta + mva_spread) / (1 + mva_base_rate)`, at or below 0,
  which `FXWholeLife_JP_S` takes to a fractional power;
- a path that opens after the point's first month on the books, which would leave
  `fx_rate` nothing to read there;
- a history the contract does not give: an APL advance above the premiums due from policy
  month 2 to the month before the valuation date, each advanced and compounded at
  `apl_int_rate_max`, to a cent, the most any month's interception and any rate the 約款
  allows can have advanced; on the SINGLE shape, a benchmark that is not the single premium
  net of the 契約初期費用 rolled up at the floor over the months in force, to a cent, which
  the shape's benchmark, charged no maintenance and no cost of insurance, is; and a target
  point whose yen surrender value meets the 目標額 at the valuation instant, past the dead
  zone, which `FXWholeLife_JP_S` converts, or surrenders, in the month before.

No bound tied to the surrender value holds of the advance: `FXWholeLife_JP_S`'s own APL
cohort borrows past its value from policy month 10 on point 6 (*S's own defects*, below),
and the value at each advance is not carried, so the bound is the premiums the cohort can
have had advanced. They start at policy month 2: the fund is 0 at issue, so the surrender
value at policy month 0 covers no premium, nothing is intercepted then, the cohort is
empty at policy month 1, and the first premium any cohort owes is policy month 2's. The
rate the advance grew at before the valuation date is history, and is checked only
against the ceiling.

## The model points

No row of `model_point_table_sec.csv` or `fx_path_sec.csv` is typed by hand. Every one is
generated from `FXWholeLife_JP_S` and its tables by `tests/jp_sec_support.py`, from the
`FXWholeLife_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to an `FXWholeLife_JP_S` row or path reaches them or fails the suite. In the
source repository, `python tools/gen_sec_points.py FXWholeLife_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `FXWholeLife_JP_S`'s eight points, its two shapes and its modules |
| 9 | derived | S point 1 at S month 125 | the anchor cell mid-year in its eleventh policy year |
| 10 | derived | S point 1 at S month 740 | the anchor cell past 払込満了, its fund past the sum assured |
| 11 | derived | S point 2 at S month 228 | the 低解約返戻金 point in its last year before 払込満了, its value 0.925 of the fund |
| 12 | derived | S point 2 at S month 657 | the 低解約返戻金 point at 94, its fund all but spent on the cost of insurance |
| 13 | derived | S point 5 at S month 120 | the 終身払 point on its tenth anniversary: the 特別積立金 at `t = 0`, its uplift of $277.95 carried |
| 14 | derived | S point 5 at S month 240 | the 終身払 point on its twentieth: the second 特別積立金 at `t = 0`, $1,495.27 carried |
| 15 | derived | S point 6 at S month 5 | the APL point mid-interception: 0.004042 policies on the APL, $280.93 advanced |
| 16 | derived | S point 6 at S month 10 | the APL point, its advance of $2,256.35 past the surrender value |
| 17 | derived | S point 6 at S month 241 | the APL point past 払込満了, its cohort carried with $173,307.38 advanced |
| 18 | derived | S point 7 at S month 125 | the path point mid-year, on its path re-based by 125 |
| 19 | derived | S point 7 at S month 300 | the path point at 払込満了 |
| 20 | derived | S point 7 at S month 876 | the path point in the first month its mortality is capped, at 108 |
| 21 | derived | S point 3 at S month 24 | the converting target point in its third year, ¥15,993,000 paid at issue |
| 22 | derived | S point 3 at S month 51 | the converting target point the month before its hit: converting at `t = 0` |
| 23 | derived | S point 4 at S month 32 | the surrendering target point the month before its hit, the dynamic surrender on |
| 24 | derived | S point 8 at S month 84 | the SINGLE point without a target as its trail commission ends |
| 25 | derived | S point 8 at S month 180 | the SINGLE point on its 積立利率計算基準日 |
| 26 | derived | S point 8 at S month 361 | the month after its second |
| 27 | derived | S point 8 at S month 396 | the SINGLE point at its terminal age: a frame of 12 rows, every policy dying at `t = 0` |
| 28 | future | S point 7, 13 months on | to be issued at `t = 13`, on its path re-based by −13 |

A derived row's `policy_count` is the paying count `FXWholeLife_JP_S` carries into that
month, its `pols_payer(d)`, its `pols_if_apl_init` the cohort, `pols_if_apl(d)`, and its
state what S carries there, so the row continues the S projection from there: point 9
opens with 0.541780 policies. Its `policy_id` is the S row's with the month appended,
`FXWL-JP-0001-M125`, and a future row's carries the months to issue, `FXWL-JP-0007-F13`.
Row `t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `FXWholeLife_JP_S`: the paying strand, `pols_payer(t)`, which new business
joins, and the 自動振替貸付 cohort, `pols_if_apl(t)`, which opens at `t_entry()` from
`pols_if_apl_init()`, and which a premium the APL intercepts joins in the month after.
`pols_if(t)` is their sum. `pols_if_at(t, timing)` keeps `FXWholeLife_JP_S`'s three timings
and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init() + pols_if_apl_init()` at `t_entry()`; carried into `t = proj_len()`,
  where it is the survivors of the terminal age, 0, as `FXWholeLife_JP_S`'s
  `pols_if(proj_len())` is;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths, before its surrenders;
- `"AFT_DECR"`, the end of the month, after the surrenders and any conversion or surrender
  on the target.

Any other timing raises, and so does a kind of claim other than `"DEATH"` and `"LAPSE"`.
Each strand carried into month `t` is month `t − 1`'s taken through the month's decrements
in one product, in `FXWholeLife_JP_S`'s order, so each chain from month `t` back to
`t_entry()` is one cell a month. The fund is too: `av_pp(t)` rolls `av_pp(t − 1)` through
the month's premium, charges and credit in one cell, where `FXWholeLife_JP_S`'s runs five
cells a month, through `av_pp_bef_sr` and three timings of `av_pp_at`. The prospective
benchmark, `av0_pro_pp(t)`, which `FXWholeLife_JP_S` recurses backward from the end of
cover, is one loop in one cell, the same products in the same order. On a model just read,
at the longest frame `proj_len()` admits, 1,416 months on the LEVEL shape and 1,488 on the
SINGLE, issued to a woman at the youngest age each writes, 120 months on, read on a
mortality table carried down to age 0, a cold `net_cf` in the last month runs 11 cells
deeper than one a month back to `t_entry()` on the LEVEL shape, 1,306 deep, and 8 on the
SINGLE, 1,375 deep; each strand and the fund run at most 10 deeper. `FXWholeLife_JP_S`'s
cold `net_cf` runs 5,762 deep over 1,152 months from issue at 18, and 6,907 on the
prospective basis (JPLIB-SEC-PLAN.md §6.5).

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_lapse(t) + pols_target(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The checks' tolerances scale with the count on the books, `max(policy_count()
+ pols_if_apl_init(), 1)`, where `FXWholeLife_JP_S`'s are a policy's, so that the yen
ledger's check, which `FXWholeLife_JP_S` fails on point 4 at 10⁸ policies, closes at 10¹⁰.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `FXWholeLife_JP_S`'s own
frame from issue on the policy clock, and outside it, before issue and from the end of
cover on, every flow is zero. No count evaluates a decrement rate there, and no table is
read at an attained age or a policy year the policy does not have.

## Departures from FXWholeLife_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
balance that ran back to issue starts from the opening state, and each recursion opens at
`t_entry()`. Thirteen cells of `Projection` are new, and three of `Data`; none of
`FXWholeLife_JP_S`'s is dropped. The twin identity compares every cell the two share on
the twins of `FXWholeLife_JP_S`'s points.

| Cells | `FXWholeLife_JP_S` | `FXWholeLife_JP_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`, `prem_months_eff`; `end_mth`, `duration_mth`, `duration_mth_init`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue; 終身払 paying for `proj_len()` | `end_mth() − duration_mth_init()`, from the valuation date, raising on a Reference not finite or off its range, outside the contract's issue ages and period, on a terminal age past the bound or a cover the mortality table does not reach, past cover, on an MVA without a real value, a path opening late and a history the contract does not give; 終身払 paying for `end_mth()` | The frame starts at the valuation date |
| `pols_payer`, `pols_if_apl`, `loan_total`, `pols_if_at`, `pols_if_init`; `policy_count`, `pols_new_biz`, `pols_if_apl_init`, `loan_pp_init`, new | from `pols_if_init` and 0 at `t = 0` | one cell a month from `t_entry()`, reading the month before; `pols_if_init()` the paying count in force; `"BEF_NB"` carried into `proj_len()` | Policies in force at the valuation date open both strands; new business joins the paying one in its issue month |
| `av_pp`, `av_pp_bef_sr`, `av0_pp`, `idb_pp`; `av_pp_init`, `av0_pp_init`, `idb_pp_init`, new | from 0 at issue, today's tables charged since; `av_pp` five cells a month | from the state carried, at `t_entry()`; `av_pp` one cell a month | The fund, the benchmark and the ratchet's maximum are history (K14); no chain five cells a month (F7) |
| `av0_pro_pp` | a recursion through `t + 1` from the end of cover | a loop in one cell, the same products in the same order; 0 before issue | No chain of calls a frame deep under the first value read (R2) |
| `charge_coi` | the monthly rate read in every month of the frame | 0 before issue, before the rate is read | No rate is read at a month the policy does not have (R1) |
| `premium_jpy0`; `premium_jpy0_init`, new | the single premium at `fx_rate(0)` and the spread | read on a point in force; at `fx_rate(t_entry())` on new business | The yen paid at issue is history (K14) |
| `fx_rate` | `fx_path_table.csv` by policy year | `fx_path_sec.csv` by valuation month, the point's own path; 0 before issue | The path is an input on the valuation clock (D7, D8) |
| `inflation_factor`, `mva_rate` | `(1 + π)^(t // 12)` from issue; the 市場価格調整's power | `(1 + π)^(t // 12)` from the valuation date; each power Python's own where it is infinite from a finite base | Unit costs in valuation-date dollars; past the largest float Python raises where C gives an infinity (USLIB-SEC-PLAN.md M22) |
| `prem_charge_rate`, `prem_due_pp`, `apl_intercept`, `special_reserve_pp`, `surr_charge_rate`, `mva_rem`, `mva_rate`, `low_cv_rate`, `target_hit` | `t < 24`, `t >= n`, `t == 120`, `t // 12`, `t % 180`, `n − t`, `t < 12` | the same tests of `duration_mth(t)` | Each event falls in a policy month (R1a) |
| `expenses`, `commissions` | acquisition and the initial commissions on `pols_if(t)` at `t = 0`; the trail to `t < 84`, the renewal at `12 ≤ t < n` | on `pols_new_biz(t)`; the windows on `duration_mth(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `target_month` | a scan from `target_dead_zone_mths` | a scan from `t_entry()`, `target_hit` testing the dead zone on the policy clock | A point in force may be past its dead zone at `t = 0` |
| `coi_rate`, `lapse_rate_base`, `lapse_dyn_factor`, `prem_charge_rate`, `prem_due_pp`, `pols_*`, `premiums`, `claims`, `conversions`, `claim_expenses`, `expenses`, `commissions`, `check_cv_ledger_resid` | `t >= proj_len()`; unguarded before issue | zero outside cover, before any table or rate is read; the dynamic factor 1 | Before issue S reads the tables at ages and policy years the policy does not have, raising at some cells and wrong without a word at others (JPLIB-SEC-PLAN.md §6.5) |
| `omega_age`, `lapse_rate_base`, `charge_param`, `fx_path_table`, `model_point_table`; `Data`'s `mort_age_first`, `lapse_last_year`, `charge_item_count`, new | the tables read as they stand | each table checked by `Data` before a value of it is read | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it, a blank flag True to `bool` |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_cv_ledger`, `check_net_cf`, `check_fx_ledger` | tolerances a policy's; the decrements' total against `pols_if_init()`; the yen ledger at `fx_rate(0)` | the same times `max(policy_count() + pols_if_apl_init(), 1)`; the total against the count on the books; the yen ledger at `fx_rate(t_entry())` | The residuals are rounding on that many policies (H9) |
| `charge_coi`, `av0_pp`, `benefit_pp`, `idb_pp`, `special_reserve_pp`, `surr_charge_rate`, `claims`, `lapse_dyn_factor` | each floor `max(0.0, x)`, the death benefit `max(av, cv)`, the ratchet `max(prev, raw)`, the clamp `min(cap, max(floor, v))` | `FXWholeLife_JP_S`'s operands in its order where the value is a number, and the value itself where it is NaN | A NaN reaches the checks, where `max(0.0, NaN)` is 0; the order moves no number (JPLIB-SEC-PLAN.md §4, M11) |
| `apl_intercept`, `target_hit` | a comparison | the comparison's `bool` | The cell's value is the bool in both engines |
| `claims`, `pols_if_at`, `av_pp_at` | `"invalid kind: " + str(kind)`, `"invalid timing: " + str(timing)` | `"invalid kind"`, `"invalid timing"` | A message is one constant, formatted in no cell (UKLIB-SEC-PLAN.md K12) |
| `result_pols` | — | `pols_new_biz` added; the rates asked in cover alone, 0 outside it | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`FXWholeLife_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §6.5, *S's own defects met*): the
APL cohort keeps borrowing once its net surrender value no longer covers the premium, its
advance past the value from policy month 10 on point 6, where the contract would lapse
it; the declared rate and the rate move stay flat across each 積立利率計算基準日; the dynamic
surrender converts the value at the TTM less the spread whether or not the 円支払特約 is
attached, where the target reads it; and the SINGLE shape's 契約初期費用 is 4.5% at every
age. A blank flag, an AUD point, a fractional issue age, a blank mortality factor and a
declared rate below its floor, each of which `FXWholeLife_JP_S` projects without a word,
are refused here by `Data`, `FXWholeLife_JP_S` left as it is.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`FXWholeLife_JP_S`'s eight points, every cell `FXWholeLife_JP_S` caches agrees with this
model's at the same arguments, to 1e-9 relative with no absolute floor, the residuals among
them, so every golden of `tests/test_fx_whole_life_jp.py` holds here with no number copied.
It also holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`"BEF_DECR"` count, new business enters once, and nothing happens before issue.

`tests/test_fx_whole_life_jp_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first anniversary, the 契約初期費用's step, the tenth
  and twentieth anniversaries, 払込満了, each step of the 低解約返戻金 ramp, the APL's
  interceptions, the months before each target hit, the end of the trail commission, each
  積立利率計算基準日, the mortality cap and each point's last month — continues its S
  projection from there, in every cell, with expense inflation at 0. The variants add the
  SINGLE shape on the FX path, converting and surrendering, the APL without the
  低解約返戻金特則, the yen paid out at the plain TTM, a target never met, the dynamic
  surrender at its cap, a one-year 積立利率適用期間 and the prospective uplift under the
  ratchet.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, on its path re-based by `−k`, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond the reads `FXWholeLife_JP_S`'s own formulas make ahead,
  the policy clock is a closed form, each chain, called cold, runs one cell a month at the
  longest frame `proj_len()` admits on each shape, and no cell a chain recurses through
  formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, both strands scaled
  by 2.5 scaling every flow and moving no per-policy value, and the checks closing on ten
  billion policies.
- **Validation**: each malformed table or assumption table refused by name, each bound of
  the contract refusing the value just past it, a cover past the mortality table or the
  terminal age's bound, an MVA without a real value and a path opening late, a history the
  contract does not give, and one it gives projected with the state it carries, each
  Reference off its range, each Reference not finite refused on every point before
  anything else the frame refuses, and every state `FXWholeLife_JP_S` reaches accepted in
  force, at the shipped APL rate and the 約款's 8% ceiling.
- **Regeneration**: the committed table and paths are what the generator makes of
  `FXWholeLife_JP_S` today.
- **History**: the APL's cohort and advance read and not recompounded at today's rate; the
  fund and its benchmark read and not rebuilt on today's mortality table; the ratchet's
  maximum held above today's excess; the yen paid at issue read and not rebuilt at today's
  TTM.
- The path and expense inflation on the valuation clock; the mortality cap binding in both
  models; a NaN that reaches a cap or a floor staying NaN; a NaN residual failing its
  check; a power past the largest float; the values outside cover; the block; an in-force
  extract without the generator's columns; the inputs read out of order; the runner; the
  docstrings; and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.
