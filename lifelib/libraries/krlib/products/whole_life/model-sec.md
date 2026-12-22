# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `WholeLife_KR_SEC` is [`WholeLife_KR_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their life, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model takes at its
C step (KRLIB-SEC-PLAN.md KR2). At this stage, `"E"`, it runs in modelx alone: its timings
and kinds are `WholeLife_KR_S`'s strings, `Projection` takes a `point_id`, and its tables
are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `WholeLife_KR_S` on another time axis, and it reads `WholeLife_KR_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, and so are
> the anchor cell's premium and the surrender forms' shape; everything else is a **[std]**
> standardization, the mortality table a documented construction. Replace them with company
> data before drawing any conclusion from the numbers.

## Run it

```bash
python products/whole_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/whole_life/run_sec.py 20         # point 20: the loan point in force 300 months
python products/whole_life/run_sec.py --block    # every model point, summed row by row
```

The first prints the anchor cell's first twelve rows of cash flows, with the policy counts
and the values behind them. Three lines to the same thing for point 20:

```python
import modelx as mx
model = mx.read_model("products/whole_life/WholeLife_KR_SEC")
model.Projection[20].result_cf()     # point 20, the loan point in its 26th policy year
```

`Projection` takes a `point_id`, as `WholeLife_KR_S`'s does: `Projection[20]` is point 20.
`result_cf()` has `WholeLife_KR_S`'s columns — `pols_if`, `premiums`, `claims_death`,
`claims_lapse`, `claims_reduction`, `claim_expenses`, `expenses`, `commissions` and `net_cf`
— with one row per month from the valuation date, `t = 0 … proj_len() − 1`. `result_pols()`
sets out the counts behind it on the same rows: `WholeLife_KR_S`'s columns, with
`pols_new_biz`, the policies issued in the month, second. `result_val()` sets out the
계약자적립액 (*gyeyakja jeongnibaek*, the policy account), the surrender charge, the two
surrender values, the premiums paid and the 환급률 at the month-end that closes each row, and
the loan at the month-end that opens it.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jongsin boheom", the
surrender forms "pyojunhyeong", "jeohaeji hwangeuphyeong" and "muhaeji hwangeuphyeong",
the interest bases "geumni hwakjeonghyeong" and "geumni yeondonghyeong", the age basis
"boheom nai", and amounts are in KRW.

The runner is jplib Term's, `--cython` and `--build DIR` included, so that the C step
changes nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover, the last month of the terminal year of the mortality table.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse curve's year, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, the months
  a premium is due in, the 감액's month and the 부활's lag. `end_mth()` is `WholeLife_KR_S`'s
  frame from issue on that clock, the policy month cover ends at. `BasicTerm_SE` reaches
  the same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

The values keep `WholeLife_KR_S`'s second index, the **month-end** `d` on the policy clock,
`d = 0` at issue: the account, the surrender charge and values, the premiums paid, the
유지보너스 (*yuji boneoseu*, the maintenance bonus) and the 보험계약대출 (*boheom gyeyak
daechul*, the policy loan) are values at a policy month-end, and the flows of month `t` read
`d = duration_mth(t)`, the month-end that opens it, and `d = duration_mth(t) + 1`, the one
that closes it. On a point in force they run from `d_base()`, the month-end of the
valuation date, where the balances the point carries open them; a month-end before it is
history the point does not carry, which the account and the loan refuse to compute.

Point 20 is the anchor cell with the loan drawn at year 10, in force 300 months. At `t = 0`
it is in policy year 26, at attained 보험나이 65, past its 20-year 납입기간 (*nabip gigan*,
premium-paying period), and its frame has 612 rows, `t = 0 … 611`; `WholeLife_KR_S`
projects the same months as its rows 300 to 911. Point 32 is the 감액 (*gamaek*, reduction)
point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on the
books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 805 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이, its terminal year's uniform spread; the lapse curve by policy year over the 납입기간 and the ultimate rate after it, and the 유지보너스's lapse spike in the month whose end is 납입완료 (*nabip wallyo*, the end of premium payment); the months the premium is due in; the account's net premium to 납입완료 and the cliff of the suppressed forms there; the surrender charge's run-off; the 납입면제 (*nabip myeonje*, premium waiver) to the policy year after 납입완료; the loan's draw at its year; the 감액 at its anniversary; the 부활 (*buhwal*, reinstatement) twelve months after each lapse; renewal commission from the second policy year to 납입완료 | expense inflation, `inflation_factor(t) = 1.02^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date won, for every point alike. Acquisition, the
계약체결비용 (*gyeyak chegyeol biyong*) not paid away as the initial commission, and the
initial commission are charged per policy issued, in the issue month, and not inflated, as
in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`WholeLife_KR_S` computes: every cell the two models share agrees at every argument
`WholeLife_KR_S` evaluates in projecting them, but two whose meaning changed,
`pols_if_init()`, now the count already in force at the valuation date, 0 for new business,
and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `WholeLife_KR_S` charges acquisition and the initial commission on the count
in force at `t = 0`, which on such a point is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `WholeLife_KR_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, three columns of opening state and three of the basis fixed at issue; the 부활
pipeline goes in a companion, `reinstate_pipeline_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event, the 부활 at the start
of month 0 among them. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References, the tables and the point's columns of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6,
precised at its M7): on a point valued at its loan's draw month the draw is month 0's, made
off the value there, and on one valued at its 감액's month the reduction is month 0's. Each
column is what the policy has had, never re-derived from a Reference or a table, which is an
assumption from the valuation date on, so that an assumption changed there reaches back over
no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, before its 부활; for any other, its issue month | the premium-paying policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_waived_init` | policies, 0 or more | the start of month 0 | the policies whose premium is waived under the 보험료 납입면제, the second strand of the count, which pays no premium and is paid every benefit; 0 where `waiver_rate` is 0 |
| `loan_pp_init` | won per policy, 0 or more | the month-end opening month 0, before any draw made then | the 보험계약대출 balance, history: drawn off the value at its year and compounded since at the loan rate of the years it ran, which a 가산금리 (*gasan geumni*, loan spread) or, on a 금리연동형 point, a declared rate revised since would not rebuild; 0 without the loan, at or before its draw month, and on a 무해지 point whose draw fell inside its 납입기간, there having been no value to lend against |
| `pol_val_init` | won per policy, of either sign | the month-end opening month 0 | the 계약자적립액 on the issue 보험가입금액 (*boheom gaipgeumaek*, sum assured), before any 감액: history on a 금리연동형 (*geumni yeondonghyeong*, rate-linked) point, accrued at each month's declared rate; on a 금리확정형 (*geumni hwakjeonghyeong*, fixed-rate) point the prospective value on the point's basis, which `proj_len()` holds it to (KRLIB-SEC-PLAN.md §6.2, *Decided* 1) |
| `prem_int_rate` | a rate a year, 0 or more | issue | the 예정이율 (*yejeong iyul*, pricing rate) the contract was priced at, which fixes its net premium, its 표준해약공제액 (*pyojun haeyak gongjeaek*, statutory surrender charge cap) and its account |
| `min_guar_rate` | a rate a year, 0 or more | issue | the 최저보증이율 (*choejeo bojeung iyul*, minimum guaranteed rate) a 금리연동형 account accrues at when the declared rate falls below it |
| `loan_spread` | a rate a year, 0 or more | issue | the 보험계약대출's 가산금리 over the account's rate |

The three of the basis are `WholeLife_KR_S`'s References, one value for the block, made each
point's own, as a block holds contracts of several vintages: a contract issued at 5.0%
projected at the shipped 2.50% carries its account at 납입완료 75.6% high (§6.2, *Decided* 2;
§9 item 11). The 별표 14 parameters of the 표준해약공제액 stay References, the regulation in
force at issue, and the mortality table is the one file both models read.

The companion `reinstate_pipeline_sec.csv` is keyed `(point_id, lag)` and holds, for each
point in force with the 부활 module, one row for each of its last `min(12, duration_mth)`
policy months, the 12 being `WholeLife_KR_S`'s literal lag:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(12, duration_mth)` | — | the policy month `lag` months before the valuation date |
| `pols_lapse_init` | lives, counted as the policies are, 0 or more | the start of month 0, before its 부활 | that month's lapses, both strands', a share `reinstate_rate` of which returns to the paying strand at the start of month `12 − lag`, lag 12 being month 0's 부활 |

The pipeline holds the lapses themselves, not the reinstatements to come: held as those, a
reinstatement rate changed at the valuation date would return them at the old rate. It is
not a ratio to the count in force, so a point in cover that counts no paying policy keeps
the lapses it may yet take back, and reinstates them (KRLIB-SEC-PLAN.md §6.2, *Decided* 5,
after jplib's IncomeTerm).

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and the
three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `WholeLife_KR_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column. The model reads every
column of `reinstate_pipeline_sec.csv`.

The premiums paid to date, the 유지보너스 and the surrender charge need no column: each is a
schedule fixed at issue, read from the point's own premium and basis, a closed form or a
loop over the policy months from issue, `WholeLife_KR_S`'s sums exactly.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 19 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice; a
count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months, 0
or more; a `sex`, an interest basis or a lapse basis it does not know; an issue age, a
premium term, a loan year or a 감액 year that is not a whole number below `2**53` in size,
since `WholeLife_KR_S` reads each with `int`; a sum assured or a premium that is not a
number above 0; a share or a probability outside 0 to 1, each module's switch among them,
which `WholeLife_KR_S` compares with 0, so that a blank would turn a module on in one cell
and off in the next, and a 감액 of the whole cover; a mortality factor below 0; a rate of the
basis or a declared rate that is not a number, 0 or more; a premium term the contract does
not write (`product-spec.md`): 전기납 (*jeongi-nap*, whole-of-life premium), 5, 7, 10, 15, 20
or 30 years, or a 세납 term running from issue to 60, 65 or 70; cover in units other than
₩1,000,000; a loan in its first policy year, or a 감액 year below 0; a loan drawn at or before
the anniversary of the point's 감액, `loan_year` at most `reduce_year + 1`, which
`WholeLife_KR_S` nets twice before it and lends against the unreduced value at it (§6.2,
*Decided* 3, as M3's review found it); and an opening state other than one `WholeLife_KR_S`
reaches: on a policy not yet in force, any but 0; a waived strand that is not a number, zero
or more, or other than 0 without the waiver; a balance that is not a number, zero or more,
or other than 0 where `WholeLife_KR_S` holds it 0; and an account that is not a finite
number. `Data.reinstate_pipeline()` refuses a row naming a point the table lacks, a lag
twice, a lag outside 1 to 12 or past its point's months in force, a pipeline on a point
without the 부활, and lives that are not a number, zero or more, each naming its lines. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, a rate that is
blank, text, infinite or outside its range, and a sex that never reaches the terminal age's
rate of 1, each named with its lines; and a read below the mortality table's ages is refused
naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound on an age, `issue_age_min`,
  `issue_age_max` or `omega_age_max`, which only refusals read, not a finite number, at
  NaN bounding nothing and at an infinity bounding nothing or its refusal's `int()` raising
  `OverflowError` in place of the message, or not a whole number; `sum_assured_min` or
  `sum_assured_max` not a finite number; `roll_fwd_tol` or `val_tol` not finite, at
  infinity passing every check and at NaN or minus infinity failing each, every check
  reading `proj_len()` first; and the loading, the 표준해약공제액's parameters, the
  acquisition cost's and the commission's, the loan's limit and the bonus-date spike not
  finite, on every point, where their ranges below are refused. `Data` refuses
  `future_horizon_mth` not finite the same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 65; and a sum assured outside `sum_assured_min` to
  `sum_assured_max`, ₩10,000,000 to ₩1,000,000,000 (`product-spec.md`). `WholeLife_KR_S`
  raises `KeyError` at issue age 14, below its table, and projects a sum assured of 0, every
  check True;
- a mortality table whose terminal age for the point's sex is past `omega_age_max`, 115, the
  last age the compiled model's caches will be sized from;
- a point whose cover ended at or before the valuation date;
- on every point alike, a Reference off its domain, each a domain chosen: the
  표준해약공제액's `surr_chg_prem_years` or `surr_chg_max_years` not a whole number of years,
  1 or more, an annuity of a fraction of a year or a run-off over none, which divides by 0;
  the loading, the 표준해약공제액's rates, the acquisition cost's ratio and tolerance and the
  commission's cap below 0, or the commission's share of the acquisition cost outside 0 to
  1; and the 해약공제계수, `surr_chg_coef`, an int, not a whole number, 0 or more, which a
  compiled model holding it as an int would cut as it is set;
- a 납입기간 that does not end before cover does, on which `WholeLife_KR_S` charges premiums
  for life and never reaches its cliff; a loan drawn, or a 감액 made, past cover, which it
  projects as none;
- on a loan point, a `loan_limit` outside 0 to 1, a share of the value; on a bonus point, a
  `lapse_bonus_spike` outside 0 to 1, a rate added to the year's;
- a reinstatement point in force whose pipeline does not hold exactly one lag for each of
  its last `min(12, duration_mth)` months, or any other point holding one;
- on a 금리확정형 point in force, an account that is not, to `check_pol_val_prosp`'s
  tolerance, `12 val_tol max(SA, 1)`, the prospective value on the point's basis at
  `d_base()`: the account accrued at the point's 예정이율 is that value whatever its history,
  so an account of another basis or table edition is refused rather than projected
  (§6.2, *Decided* 1).

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: the expense inflation, the three expenses and the renewal
commission rate at NaN or either infinity make the cash flow statement's residual NaN
wherever they reach. Where one reaches no month nothing changes: the inflation on the
committed point whose frame ends within a year, NaN or an infinity to the power 0 being 1,
and the renewal commission on the points past their premium term. A test holds each such
value on every committed point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `reinstate_pipeline_sec.csv` is typed by hand.
Every one is generated from `WholeLife_KR_S` and its table by `tests/kr_sec_support.py`, from
the `WholeLife_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to a `WholeLife_KR_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py WholeLife_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `WholeLife_KR_S`'s worked example, its surrender forms, premium terms, interest and lapse bases and modules |
| 11 | derived | S point 1 at S month 15 | the anchor cell in its second policy year, its surrender charge running |
| 12 | derived | S point 1 at S month 84 | the surrender charge run off at `t = 0`, its 해약공제기간 (*haeyak gongje gigan*) of seven years ended |
| 13 | derived | S point 1 at S month 239 | its last paying month: the cliff at the month-end that closes `t = 0` |
| 14 | derived | S point 1 at S month 240 | past 납입완료: no premium, the ultimate lapse |
| 15 | derived | S point 1 at S month 911 | the last covered month, at the terminal age: a one-row frame in which every life dies |
| 16 | derived | S point 3 at S month 108 | the 무해지 (*muhaeji*, no surrender value) point at its loan's draw month, inside its 납입기간: nothing lent |
| 17 | derived | S point 4 at S month 360 | the 30년납 at its 납입완료 |
| 18 | derived | S point 5 at S month 300 | the 전기납 point at 보험나이 90, paying for life |
| 19 | derived | S point 6 at S month 108 | the loan drawn at `t = 0`, off the value at month-end 108 |
| 20 | derived | S point 6 at S month 300 | the loan carried, ₩15,480,771 against an account of ₩57,411,045 |
| 21 | derived | S point 6 at S month 871 | the loan past the sum assured, its death claims floored at 0 |
| 22 | derived | S point 7 at S month 120 | the waived strand carried, entrants to come |
| 23 | derived | S point 7 at S month 240 | the waived strand past 납입완료, no entrant |
| 24 | derived | S point 8 at S month 83 | the 유지보너스's lapse spike at `t = 0`, its 7년납's last month |
| 25 | derived | S point 8 at S month 85 | past the bonus date, the bonus credited |
| 26 | derived | S point 9 at S month 240 | the 금리연동형 account carried, at 납입완료 |
| 27 | derived | S point 10 at S month 12 | the first 부활 at `t = 0`, out of a full pipeline |
| 28 | derived | S point 10 at S month 30 | the pipeline full, mid-frame |
| 29 | derived | S point 10 at S month 179 | the 감액 at `t = 0` |
| 30 | derived | S point 10 at S month 180 | the month-end of the 감액: the cover halved from `t = 0` |
| 31 | derived | S point 10 at S month 191 | a 부활 into the reduced contract |
| 32 | future | S point 10, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `WholeLife_KR_S` carries into that month
before its 부활, its state what S carries there, and its pipeline S's lapses of the twelve
months before it, so the row continues the S projection from there: point 20 opens with
0.554092 policies, a balance of ₩15,480,771 and an account of ₩57,411,045 a policy. Its
`policy_id` is the S row's with the month appended, `WL-KR-0006-M300`, and a future row's
carries the months to issue, `WL-KR-0010-F13`. Row `t` of a generated point is month
`t + source_mth` of its S point. The pipeline holds 12 lags for each of the five 감액 points
in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: for a point already in force,
`policy_count`, the 부활 at the start of month 0 and the waived strand; 0 for any other.
`pols_new_biz(t)` is `policy_count` in the issue month, the month with `duration_mth(t) =
0`, and 0 in every other. The count runs in `WholeLife_KR_S`'s two strands, the paying,
`pols_if_pay(t)`, and the waived, `pols_waived(t)`, and `pols_if_at(t, timing)` keeps
`WholeLife_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business, the
  month's 부활 in it: `pols_if_init()` at `t_entry()`, the first month on the books, and after
  it the two strands, each the survivors of month `t − 1`'s deaths and lapses, the paying
  one less its entrants to the waived one and plus its 부활, as `WholeLife_KR_S` adds and
  takes them; carried into `t = proj_len()`, where it is 0.0, every life of the last month
  having died, as `WholeLife_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its lapses;
- `AFT_DECR`, the end of the month, after both, before the next month's 부활.

Any other timing raises. Each strand's survivors are formed of the month before in
`WholeLife_KR_S`'s operations, so the same numbers, and each strand's chain of calls from
month `t` back to `t_entry()` is one cell a month, where `WholeLife_KR_S`'s strands ran two,
each through its exposure. The 부활 of month `t` returns a share of the lapses of the policy
month twelve before it: of the frame's own from `t_entry() + 12` on, and of the pipeline the
point carries before. A lapse is paid its surrender value unless it will be reinstated, which
`WholeLife_KR_S` reads twelve months ahead as that month's 부활 and this model writes as what
it reads, the same float, so that no month reads a month ahead. On a model just read, a cold
`net_cf` in the last month runs 9 cells deeper than one a month, 1,220 deep, at the longest
cover, 101 years from issue age 15, issued now and 120 months on, with every module on.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) − pols_reinstate(t + 1)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on
the left. The decrement sum closes over the frame as `WholeLife_KR_S`'s does over its life:

```
pols_if(t_entry()) + pols_reinstate_cum(t + 1) − pols_exit_cum(t) − pols_if(t + 1) = 0
```

where `pols_exit_cum(t)` is every death and lapse from `t_entry()` to month `t` and
`pols_reinstate_cum(t + 1)` every 부활 after `t_entry()`'s to month `t + 1`, each a running
total, one cell a month, added left to right. `WholeLife_KR_S` re-adds the whole history at
every month with `sum`, which modelx holds in memory as the square of the frame's months,
318 MiB on the anchor cell alone; so this keeps the totals instead, §6.2's alternative to
its *Decided* 6. They are `sum`'s bits on Python 3.11, where `sum` adds left to right, and
part from them in their last bits from 3.12, where it compensates, by 2e-15 at most on the
committed twins, which the conventions' twin identity floors there at 1e-11, a tenth of the
check's tolerance.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `WholeLife_KR_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the rates, the waiver, the 부활 and
every flow are zero outside cover, before any table or rate is read.

The checks of the counts and the cash flows scale their tolerances by the lives on the books
at the valuation instant, `max(pols_on_books(), 1)`, the paying policies, the waived strand
and the pipeline's lapses: a residual is rounding on that many lives, and a point counting
no paying policy can carry a pipeline. At one life or fewer the tolerances are
`WholeLife_KR_S`'s. The checks of the account, the surrender charge and values and the loan
hold per-policy amounts, over the month-ends of the frame, from `d_base()`.

## Departures from WholeLife_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
value read at a month-end keeps it, each recursion opens at `t_entry()` or `d_base()` from
the opening state, and each recursion over the frame's end becomes a loop. Eighteen cells
are new with running in force, three of them the basis, which replace three References;
none of `WholeLife_KR_S`'s cells is gone. The twin identity compares every cell the two
share on the twins of `WholeLife_KR_S`'s points, and a cell of `WholeLife_KR_S`'s that this
model lacked would fail it.

| Cells | `WholeLife_KR_S` | `WholeLife_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 T_y`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover, on a Reference outside its domain, on a short pipeline and on an account off its basis | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init`, `pols_if_pay`, `pols_waived` | each strand two cells a month from `pols_if_init` at `t = 0` | `BEF_DECR`; each strand one cell a month from `t_entry()`; `pols_if_init()` 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_reinstate`; `pols_lapse_init`, new | `pols_lapse(t − 12)` from month 12 | the pipeline's lag `12 − t` while that month is before `t_entry()`; 0 outside cover | The 부활 of lapses before the valuation date (§6.2, *Decided* 5) |
| `pols_surr` | `pols_lapse(t) − pols_reinstate(t + 12)` | `pols_lapse(t) − reinstate_rate() pols_lapse(t)` where `duration_mth(t) + 12 < end_mth()` | No read twelve months ahead (R2); the same float |
| `pol_val_base_pp`; `pol_val_init`, new | from `V(0) = 0` at issue | from `pol_val_init()` at `d_base()`; raises before it | The account carried in |
| `loan_pp`; `loan_pp_init`, new; `loan_draw` | from 0 at issue; the draw keyed by `t` | from `loan_pp_init()` at `d_base()`, raising before it; the draw keyed by the policy month `u` | The balance carried in, history (K14) |
| `prem_int_rate`, `min_guar_rate`, `loan_spread`, new | References | cells reading the point's columns | The basis fixed at issue is each point's (§6.2, *Decided* 2) |
| `epv_death`, `annuity_due`, `epv_death_mth`, `annuity_due_mth`, `epv_death_acc_mth`, `annuity_due_acc_mth` | recursions forward to the end of cover | loops in one cell, the monthly ones reading the table's annual rate once an age | No chain over the frame (R2, *Decided* 7); a dependency a month, not an age |
| `cum_prem_pp` | a recursion back to issue | a loop from issue over the two amounts before and after the 감액, the second read only where a premium falls after it | No chain back to issue and no month-end past the frame's last; the same floats in the same order |
| `check_decrement_sum_resid`; `pols_exit_cum`, `pols_reinstate_cum`, new | `sum` re-adding the history at every month | running totals from `t_entry()` | Memory as the frame, not its square; §6.2's alternative to *Decided* 6 |
| `pols_on_books`, new; `check_pols_roll_fwd`, `check_decrement_sum`, `check_net_cf` | `roll_fwd_tol` and `val_tol max(SA, 1)` per policy | the same times `max(pols_on_books(), 1)` | The residuals are rounding on that many lives |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pol_val_roll_fwd`, `check_pol_val_prosp`, `check_surr_chg_cap`, `check_cv_cliff`, `check_loan_roll_fwd` | over the month-ends from issue | from `d_base()`; the cliff's check where 납입완료 is not before it | The month-ends before the valuation date are history |
| `check_pol_val_prosp_resid` | 0 where `acc_int_rate() != prem_int_rate` | 0 on every 금리연동형 point | A 금리연동형 account is history, accrued at the rates declared before the valuation date; S's test computes the identity on a point declared, or floored, at its 예정이율, where it holds in S, accruing from issue at that one rate, and not here |
| `omega_age` | the first age of rate 1 in the file's order | the least age of rate 1 | `Data` accepts a sex's rows in any order; the same age on a table listed by age |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_rate`, `waiver_rate`, `pols_death`, `pols_lapse`, `premiums`, `claims`, `commissions` | unguarded, or guarded by `t < 0` | 0 outside cover, before any table or rate is read; each policy month on the policy clock | Before issue S's lookup raises `KeyError` below its table |
| `mort_rate_at_age`, `omega_age`, `lapse_rate_base`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read below the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `surr_chg_pp`, `cv_std_pp`, `claims`, `expenses`, `loan_draw`, `check_surr_chg_cap_resid`, `check_acq_cost_cap_resid` | floors written `max(0.0, x)`, the surrender charge's run-off `max(0.0, 1 − d / n_sc)` among them | `max(x, 0.0)` | A NaN reaches the checks, where `max(0.0, x)` reads it as 0; no number moves |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears neither, one issued later both in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor` | from issue | from the valuation date | Valuation-date won for every point (D7) |
| `result_cf`, `result_val` | from issue | from the valuation date; `result_val`'s values 0 outside cover | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

One of `WholeLife_KR_S`'s own defects is kept rather than fixed, so that the twin identity and
the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.2, *Decided* 4, and §9 item 8): the
benefits of the loan's draw month are settled net of the balance before the draw, not after
it. Another is refused rather than projected: a 감액 with a loan outstanding, which
`WholeLife_KR_S` pays net of a share of the loan and then keeps the whole balance against the
reduced contract, netting it twice, and a loan drawn at the 감액's anniversary, which it lends
against the value before the reduction it has just paid, 160% of what is left at a 감액 of
half (*Decided* 3, as M3's review found it). A waived policy that lapses returns to the
paying strand if reinstated, as in `WholeLife_KR_S`, and pays premiums again. A blank switch,
which `WholeLife_KR_S` reads as on in one cell and off in the next, and the states the
contract does not write, which it projects, are refused here, `WholeLife_KR_S` left as it is.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`WholeLife_KR_S`'s ten points, every cell `WholeLife_KR_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
but the decrement sum's on Python 3.12 and later, floored at 1e-11, a tenth of its check's
tolerance, where `sum` compensates; so every golden of `tests/test_whole_life_kr.py` holds
here with no number copied. It also holds the family's other rules: every frame opens at
`t = 0`, `pols_if` is the `BEF_DECR` count, new business enters once, and nothing happens
before issue.

`tests/test_whole_life_kr_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that straddle
  the product's events — the pipeline's first months, the first anniversary and the first
  부활, the surrender charge's end, the bonus spike and 납입완료 of the 7년납, the loan's draw, the
  10년납, 20년납 and 30년납 cliffs, the 감액 and the 부활 after it, and the terminal year — continues
  its S projection from there, in every cell and every report, with expense inflation at 0,
  each check's residual compared at a tenth of the check's own tolerance, the largest
  parting the full grid measures ten times inside it or more. The variants put every module
  a 전기납 point takes on the 전기납 point, every module on the 30년납 on the 금리연동형 basis, a 감액 and
  a loan after the cliff on the 무해지 point, the 금리연동형 floor and a loan inside 납입기간 on the
  금리연동형 point, a loan after the bonus date on the bonus point, the mortality cap below the
  terminal age on the anchor cell, the longest cover from issue age 15, and the 감액 point on
  the female table.
- **Future new business**: issued `k` months on, a point is S's projection moved `k` months,
  with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, and no cell keyed by the policy month, a ledger,
  a value or a check's residual, at a month-end before the one the point carries or past the
  frame's last, but the closed forms of the contract's terms read before it by design, the
  감액's factor, the premiums paid and the premium's pricing at issue; the values open at the
  month-end the point carries; every check closes on every row of the splice, the policy
  clock is a closed form, each chain, called cold, runs one cell a month at the longest
  cover, and no cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count, the waived
  strand and the pipeline's lives scaled by 2.5, scaling every flow and moving no per-policy
  value; the checks closing on a trillion policies, and on a pipeline and on a waived
  strand carried at a paying count of 0, where each of the three residuals the scale serves
  passes its unscaled tolerance; and a reinstatement point counting no paying policy taking
  its lapses back, and continuing its S projection in every cell.
- **Validation**: each malformed table, pipeline or assumption table refused by name, each
  premium term and unit of cover off the contract's menus, a loan at or before the 감액's
  anniversary, each column `WholeLife_KR_S` reads with `int()` at a half and every int
  column's `2**53` bound among them, each table relabelled off its positions so that each
  refusal names the rows at fault by their labels, and `Data`'s rules held in their order;
  each member of the menus read, a 15-year term and 세납 terms to 60 and to 70 among them, and
  a 무해지 loan drawn at 납입완료 carrying its balance; each range read at its edge and refused one
  float past it; the terminal age read with a table's rows out of order; `proj_len()`'s
  refusals held in their order; each bound of the contract refusing the value just past it,
  written as an int and as a float, the message whole, and a twin once the bound moves past
  it; a premium term, a loan and a 감액 past cover; an account off its point's basis; each
  Reference held to its domain; each Reference refused alike on every point where a value
  would be read as another, a check vacuous or a refusal unformable, and each value no point
  refuses failing a check or changing no number on every committed point; and every state
  `WholeLife_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and pipeline are what the generator makes of
  `WholeLife_KR_S` today, and a point S counts 2 policies issued on gives counted columns
  twice S's at 1 and the per-policy ones the same.
- **History**: the loan's balance, the 금리연동형 account, the waived strand and the pipeline
  read and not recomputed, a 가산금리, a declared rate, an incidence or a reinstatement rate
  changed at the valuation date reaching back over no month already run; the basis fixed at
  issue read from each point; an event in the valuation month made then; the schedules
  fixed at issue derived from it; and the decrement sum's totals added left to right.
- The values outside cover, an unknown kind of claim and an unknown timing refused there
  too; a NaN reaching each cap and floor staying NaN, and each floor no accepted input
  reaches holding where a test reaches it; each residual's floor a tenth of its check's
  tolerance; a 금리연동형 point declared at its 예정이율 closing every check; the premium, the cliff
  and renewal commission on the policy clock; expense inflation on the valuation clock; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
