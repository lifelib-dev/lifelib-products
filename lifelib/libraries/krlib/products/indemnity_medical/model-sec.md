# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Medical_KR_SEC` is [`Medical_KR_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year of the two five-year 재가입
(*jaegaip*, re-entry) cycles, and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes. The suffix adds lifelib's letters to
`S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`, which the model takes at its C step (KRLIB-SEC-PLAN.md KR2). At
this stage, `"E"`, it runs in modelx alone: its timings and kinds are `Medical_KR_S`'s
strings, `Projection` takes a `point_id`, and its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Medical_KR_S` on another time axis, and it reads `Medical_KR_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are the supervisor's
> 표준약관 [S1], and the anchor cell's ₩11,982 a month is published [R1]; every frequency,
> severity, expense and persistency input is a **[std]** standardization, the mortality
> table a documented construction. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/indemnity_medical/run_sec.py            # point 1: the anchor, issued at t = 0
python products/indemnity_medical/run_sec.py 17         # point 17: the anchor in force 65 months
python products/indemnity_medical/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Medical_KR_S`'s point 1, with the
policy counts behind them and the renewal ledger. Three lines to the same thing for point
17:

```python
import modelx as mx
model = mx.read_model("products/indemnity_medical/Medical_KR_SEC")
model.Projection[17].result_cf()     # point 17, the anchor mid-way through policy year 6
```

`Projection` takes a `point_id`, as `Medical_KR_S`'s does: `Projection[17]` is point 17.
`result_cf()` has `Medical_KR_S`'s columns — `pols_if`, `premiums`, `claims_ge_in`,
`claims_ge_out`, `claims_np_in`, `claims_np_out`, `claims_np_three`, `expenses`,
`claim_expenses`, `commissions` and `net_cf` — with one row per month from the valuation
date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same
rows: `Medical_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month,
second. `result_prem()`, the renewal and experience-rating ledger, has one row a policy year
from the year under way at the valuation date, or renewing at it, to the frame's last.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "silson uiryo boheom",
the priced units "geubyeo" and "bigeubyeo", the age basis "man nai", and amounts are in
KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the 연간 (*yeongan*, contract year) that every limit, counter and renewal runs on and
  resets at, and `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man
  nai*, age last birthday) the mortality and utilisation tables are read at. `end_mth()` is
  `Medical_KR_S`'s frame from issue on that clock, the policy month cover ends at.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 17 is the anchor cell in force 65 months. At `t = 0` it is in policy year 6, at
attained 만나이 45, and its frame has 55 rows, `t = 0 … 54`; `Medical_KR_S` projects the
same months as its rows 65 to 119. Its sixth policy year ends at `t = 6`, policy month 71,
where the renewal decline falls, and its seventh, renewed at the valuation date's
References, starts at `t = 7`. Point 27 is the same cell to be issued 13 months after the
valuation date: `duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0
to 12 are zeros, and its frame has 133 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 만나이; the lapse table by policy year; the renewal decline in the twelfth month of each policy year; the utilisation band, five years of attained age; every limit, counter and cap, each a policy year's; the renewal recursion and its corridor; the 요율 상대도's deferral to `reld_start_year`, a policy year; the 무사고 할인's two-year lookback; the end of cover | the medical cost trend, `trend_ge(y) = (1 + med_trend_ge × trend_mult)^(y − entry_year())` and `trend_np(y)` |

The medical cost trend alone runs on the valuation clock (KRLIB-SEC-PLAN.md §6.4, *Decided*
1). `Medical_KR_S` reads it from each contract's first policy year, `(1 + g k)^(y − 1)`, its
tables "the anchor cell's first-year level", so a block of mixed vintages would sit at
different cost levels on one date. Here its step stays at the policy anniversary, which
every annual quantity of the contract needs, and its anniversaries are counted from the
valuation date, `y − entry_year()`, `entry_year()` being the policy year of the first month
on the books: the tables are the valuation date's cost level, for every point alike. On a
point issued at or after the valuation date `entry_year()` is 1 and the trend is
`Medical_KR_S`'s; on a point in force, the year under way, or renewing at `t = 0`, is at the
tables' level. The anchor restated at 65, point 17, claims 21.4% less over its remaining
frame than `Medical_KR_S` from month 65 at the shipped trend, and collects 0.35% less in
premium, through the band mix alone, by design (§6.4, *D7*). The re-rate of
each renewal, `b = clip(g k, ±25%)`, is a rate, not a level, and reads no clock. Nothing is
charged on new business alone: the commission is a level rate on every premium, and there
is no acquisition expense and no expense inflation, so nothing else moves.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Medical_KR_S` computes: every cell the two models share agrees at every argument
`Medical_KR_S` evaluates in projecting them, but two whose meaning changed,
`pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Medical_KR_S` charges nothing on the count at `t = 0`, so the two agree at
any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Medical_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and ten
columns of opening state, with no companion. All of this contract's memory is in its
premium: every limit and counter resets at the 계약해당일 (*gyeyak haedangil*, policy
anniversary) and is applied to the year's expectation, so there is no benefit ledger to
carry, and the opening state is the **renewal ledger of the policy year in force entering
the valuation month**, the year of policy month `duration_mth − 1`, `policy_year_init()`.
Each column is measured at the **valuation instant**, the start of month 0, after month
−1's renewal decline and before any month-0 event, and is what `Medical_KR_S` holds of that
year, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no renewal already
made (UKLIB-SEC-PLAN.md K14).

Two cases follow from the instant. **Mid-year**, `duration_mth` not a whole number of
years, the year under way began before the valuation month: the columns hold it, and its
office premium, fixed at the renewal that opened it, is a column too; the next renewal
re-rates from its bases and draws its band mix from the year's expected rated claim. **On
an anniversary**, `duration_mth` a whole number of years above 0, the renewal into the next
year is the projection's first event, month 0's, made at the References and the tables of
the valuation date, as on a policy issued then (USLIB-SEC-PLAN.md D6, precised at its M7):
the columns hold the year just ended, the renewal re-rates its bases at `t = 0`, and its
band mix is drawn from that year's rated claim, a column too.

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's renewal decline; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `prem_ge_base_init` | won a month, above 0 | the renewal that opened the year in force, at the References then in force | the 급여 (*geubyeo*, covered) unit's 기준보험료 (*gijun boheomryo*, base premium) of the year in force: the issue premium re-rated at every renewal since; blank on a point not yet in force |
| `prem_np_base_init` | won a month, above 0 with the rider, 0 without | as `prem_ge_base_init` | the 비급여 (*bigeubyeo*, non-covered) rider's base premium of the year in force, before the 요율 상대도 (*yoyul sangdaedo*, experience relativity); blank on a point not yet in force |
| `band_share_1_init` to `band_share_5_init` | shares of the contracts, 0 to 1, summing to 1 | the renewal that opened the year in force | the 요율 상대도 band mix of the year in force, drawn at its renewal from the year before's rated claim against the claim-shape table and the thresholds then in force; 0, 1, 0, 0 and 0 in the first policy year, every contract at 2단계 (*idangye*, band 2); past it, on a point without the rider, whose rated claim is 0 in every year, bands 2 to 5 at 0, every contract at 1단계 (*ildangye*, band 1); blank on a point not yet in force |
| `noclaim_share_init` | a share of the contracts, 0 to `band_share_1_init` | the renewal that opened the year in force | the share on the 10% 무사고 할인 (*musago halin*, no-claim discount) in the year in force, the product of its and the year before's band-1 shares; 0 without the discount and before the third policy year; band 1's share squared on a point without the rider holding the discount, from the third; blank on a point not yet in force |
| `claims_np_rated_init` | won per policy a year, 0 or more | the close of the year just ended, at the valuation date | the rated 비급여 claim of the policy year that closed at the valuation date, which the renewal at `t = 0` draws its band mix from; 0 without the rider; present only on a point in force valued on an anniversary, and blank elsewhere |
| `prem_gross_mth_init` | won a month, above 0 | the renewal that opened the year under way, at the References then in force | the office premium a month of the policy year under way: history, since a discount, a relativity or a cap moved at the valuation date reprices no month of a year already renewed (§6.4, *Decided* 2); present only on a point in force valued mid-year, and blank elsewhere, where the year at `t = 0`, if any, is priced at the valuation date's References |

On an anniversary the year just ended's five shares and its 무사고 share are carried too,
the mix being one state, and `Data` holds them to `Medical_KR_S`'s rules as it holds the
year under way's; the renewal at `t = 0` reads band 1 alone, through the next year's 무사고
share, `noclaim_share(y) = band_share(y − 1, 1) × band_share(y, 1)`.

There is no limit used to date (§6.4, *Decided* 3). `Medical_KR_S` spreads each year's
limited claim evenly over its twelve months and carries no state a year-to-date ledger
would hold, so a point valued mid-year whose limits bind continues as `Medical_KR_S` does
without one. An administration extract's year-to-date usage could enter only through a
formula `Medical_KR_S` lacks, and the within-year spread is the model's limitation, as
`Medical_KR_S`'s page says of the limits on an expectation.

The model reads every column of `model_point_table_sec.csv` but six, `policy_id`, `label`
and the four that record where the generator took each shipped row from, `row_kind`,
`source_policy_id`, `source_mth` and `source_refs`: no cell or check reads them, and an
administration extract need not carry the generator's four. `run_sec.py`'s report reads the
first three of those where the table has `row_kind`, to name the row of `Medical_KR_S`'s
table each point was taken from, and leaves that out where the table has none; a table with
`row_kind` but without either of the other two meets `KeyError` there. `source_refs`, the
References a row was read under where they are not `Medical_KR_S`'s own, the report does
not read. The report names each point by its `policy_id`, and meets `KeyError` on a table
without the column; `label`, the description `Medical_KR_S`'s table gives each point for its
reader, nor does the report read.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 20 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice;
a count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months,
0 or more; a flag, `np_rider`, `three_np`, `nhi_covered`, `reld_on` or `noclaim_on`, that is
not 0 or 1, since `Medical_KR_S`'s `bool(int(...))` raises unnamed at a blank, reads 0.5 as
off and 2 as on; a `sex` it does not know; an issue age or a decile that is not a whole
number below `2**53` in size, which `int` truncates, or a decile outside 1 to 10; a
first-year premium that is not a number above 0; a rider's share that is not above 0 and
below 1 with the rider, or other than 0 without it; an annual limit or a per-visit cap that
is not above 0, or past the 표준약관's ceilings, ₩50,000,000 and ₩200,000 [S1]; a provider
mix or a suspension rate outside 0 to 1, a `trend_mult` that is not a finite number and a
`util_mult` that is not a number, zero or more; an opening state on a point not yet in
force; bases that are not above 0, but the rider's 0 without the rider; band shares outside
0 to 1, not summing to 1 within `band_share_tol`, 1e-12, other than 0, 1, 0, 0 and 0 in the
first policy year, or, on a point without the rider, whose rated claim is 0 in every year,
with a share of bands 2 to 5 other than 0 past it; a 무사고 share outside 0 to band 1's,
other than 0 without the discount or before the third policy year, or, on a point without
the rider holding the discount, other than band 1's share squared, within
`band_share_tol`, from the third; and a rated claim or a year's office premium
missing where it is read, not a number in its range, or present where it is not. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, a rate that is
blank, text, infinite or outside its range, a severity cost below 0 or a stream's
probabilities not summing to 1 within `sev_prob_tol`, 1e-12, and a 본인부담상한액
(*bonin budam sanghanaek*, out-of-pocket ceiling) not above 0, each named with its lines;
and a read below the mortality table's ages is refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound, `issue_age_min`, `issue_age_max` or
  `max_cover_age_max`, which only refusals read, not a finite number, at NaN bounding nothing
  and at an infinity bounding nothing or its refusal's `int()` raising `OverflowError` in
  place of the message, or not a whole number; `roll_fwd_tol`, `cash_tol` or `shape_tol`
  not finite, at infinity passing every check and at NaN or minus infinity failing each,
  every check reading `proj_len()` first; and every other Reference the projection reads
  not finite, the frame's three, the co-payments, deductibles, caps, limits and counters,
  the cost trends, which the corridor's clamp would read as a re-rate of 25%, and the
  relativity's, on every point, where their ranges below are refused on the points that
  read them. `comm_rate`, `expense_maint_rate`, `expense_claim_rate` and
  `expense_total_rate` are held instead: every point reads them, and not finite each fails
  `check_net_cf` or `check_expense_split` on every point, no cap, floor or switch reading
  one as another value. `Data` refuses `future_horizon_mth` not finite the same way, and not
  a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 0 to 65 (`product-spec.md`). `Medical_KR_S` projects an issue age of 95
  over 60 months and of 100 over none, every check True;
- the frame's References outside their domains: `reentry_cycles` or `reentry_period` not a
  whole number, 1 or more, at which `Medical_KR_S` truncates 2.5 cycles to 144 months
  without a word; `max_cover_age` not a whole number of years, above `max_cover_age_max`,
  100, or at or below the point's issue age, where `Medical_KR_S` projects an empty frame,
  every check True. Each of the three ships as a float, 2.0, 5.0 and 100.0, so that a value
  that is not whole is refused as set, where an int Reference would be truncated once the
  model compiles (§6.4, *Decided* 4), and every frame ends by age 100, at most 1,200 months
  from issue at 0;
- a point whose cover ended at or before the valuation date;
- a Reference outside its domain, on the points that read it: `renewal_decline_rate`, a
  share of the survivors, outside 0 to 1, past which `Medical_KR_S`'s count goes below 0
  with every check True; the retentions outside 0 to 1, `retain_rate_ge_base` and
  `retain_rate_np_base` on a point inside 국민건강보험 (*gungmin geongang boheom*, National
  Health Insurance) and `retain_rate_nonhi` on one outside it; a deductible, the inpatient
  cap, a counter or a sub-limit below 0; `room_rate` outside 0 to 1 and `room_cap_day` below
  0 on a point holding the rider; `physio_cont_prob`, `inject_carve_share`, `share_injury`,
  `reld_disc_cap`, `reld_exempt_share` and `noclaim_disc` outside 0 to 1; `age_load` at or
  below −1 and `renewal_corridor` below 0, a domain chosen; the band thresholds out of
  order or `band_thr_3` not above 0; a relativity below 0; `reld_start_year` not a whole
  number of policy years, 1 or more, a domain chosen, shipped as the float 4.0; and a cost
  trend that the point's `trend_mult` takes to −100% or below, a domain chosen.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: the commission and the three expense rates at NaN or
either infinity make the cash flow statement's residual and the expense split's NaN
wherever they reach, and every point reads them. A test holds each such value on every
committed point.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Medical_KR_S` and its table by `tests/kr_sec_support.py`, from the `Medical_KR_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Medical_KR_S`
row reaches it or fails the suite. In the source repository, `python tools/gen_sec_points.py
Medical_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Medical_KR_S`'s worked example, its elections, rungs, modules and the corridor's clip |
| 11 | derived | S point 1 at S month 6 | the anchor mid-year 1: every contract at 2단계, the bases the issue split |
| 12 | derived | S point 1 at S month 12 | the anchor's first renewal at `t = 0`, re-rating the year-1 bases, its band mix drawn from year 1's rated claim, a column |
| 13 | derived | S point 1 at S month 30 | mid-year 3, the first 무사고 year, its share a column |
| 14 | derived | S point 1 at S month 36 | the relativity live at `t = 0`, year 4's 무사고 share from band 1 of year 3, a column |
| 15 | derived | S point 1 at S month 47 | the decline at `t = 0`, the last month of policy year 4, and the renewal into year 5 at `t = 1`, the relativity in operation |
| 16 | derived | S point 1 at S month 60 | the first 재가입 and the utilisation band's step at `t = 0` |
| 17 | derived | S point 1 at S month 65 | mid-year 6, bands 4 and 5 held and the discount cap binding in the year under way, its office premium of ₩18,059.36 carried |
| 18 | derived | S point 1 at S month 119 | the anchor's last month: a one-row frame and the maturity at `t = 0` |
| 19 | derived | S point 8 at S month 30 | the top-decile cell, the 본인부담상한제 (*bonin budam sanghanje*, the out-of-pocket ceiling scheme) truncation binding |
| 20 | derived | S point 10 at S month 61 | the cell outside 국민건강보험, its rider's re-rate clipped by the corridor at every renewal |
| 21 | derived | S point 9 at S month 13 | 중지 (*jungji*, suspension) with the loop off |
| 22 | derived | S point 5 at S month 24 | the 급여-only cell on an anniversary: its rider base 0 and every contract at 1단계 |
| 23 | derived | S point 6 at S month 48 | the cell without the 3대비급여 (*samdae bigeubyeo*, the three sub-limited classes), on an anniversary |
| 24 | derived | S point 7 at S month 72 | the lower limit rung, on an anniversary |
| 25 | derived | S point 3 at S month 60 | the cell issued at 0, at its band step |
| 26 | derived | S point 4 at S month 100 | the cell issued at 65, late |
| 27 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 28 | future | S point 10, 120 months on | to be issued at `t = 120`, the longest frame, 240 months |
| 29 | derived | S point 1 at S month 66, under a 15% 비급여 trend, a 3% 급여 trend and a 6% age loading | mid-year 6, its bases, mix, 무사고 share and office premium of ₩25,537.61 carried from that history |
| 30 | derived | S point 1 at S month 48, under the same | on an anniversary, its bases and rated claim carried from that history |

A derived row's `policy_count` is the count `Medical_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds of the year in force there, so the row continues
the S projection from there: point 17 opens with 0.705855 policies, bases of ₩6,128.62 and
₩12,911.47 and an office premium of ₩18,059.36 to the end of its sixth year. Its
`policy_id` is the S row's with the month appended, `KR-MED-0001-M65`, and a future row's
carries the months to issue, `KR-MED-0001-F13`. Row `t` of a generated point is month `t +
source_mth` of its S point. Points 29 and 30 are read from `Medical_KR_S` run under
References of their own, which `source_refs` names, and projected at the shipped ones: their
bases and their office premium are the history of another basis, which no row restated at
the shipped References holds, and the model's fingerprint holds the premium path each
carries.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Medical_KR_S`'s five timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the survivors
  of month `t − 1`'s deaths, lapses, suspensions and renewal declines, less its maturities;
  carried into `t = proj_len()`, where it is 0.0, every survivor of the last month having
  matured, as `Medical_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its lapses;
- `BEF_SUSPEND`, after its lapses, before the 개인실손 중지 (*gaein silson jungji*,
  suspension);
- `BEF_RENEWAL`, after the suspension, before the renewal decline, which acts in the
  twelfth month of each policy year alone;
- `AFT_DECR`, the end of the month, after all four, before the maturity, and 0 in the last
  covered month, where the horizon ends.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the four decrements in
one product, in `Medical_KR_S`'s order: the same products, so the same numbers, and the chain
of calls from month `t` back to `t_entry()` is one cell a month, where `Medical_KR_S`'s
`pols_if` chain runs five. The renewal recursion, `prem_ge_base(y)` and `prem_np_base(y)`,
is a chain of its own, one cell a year, opening at the year in force at the valuation date
on the point's own bases. On a model just read, a cold `net_cf` in the last month runs a
handful of cells deeper than one a month, at the contract's longest cover, 1,200 months
from issue at 0, issued now and 120 months on; `Medical_KR_S`'s runs 6,000 deep there.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_suspend(t) + pols_renewal_decline(t)
      + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. Its check scales `roll_fwd_tol` by `max(policy_count(), 1)`, the residual being
rounding on that many policies, where `Medical_KR_S`'s absolute 1e-10 fails at a million
(§6.4, *Counts*); at one policy or fewer it is `Medical_KR_S`'s. The cash flow statement's
residual recomputes `net_cf`'s own expression, so it is exactly 0 at any count, and its
tolerance stays `Medical_KR_S`'s.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Medical_KR_S`'s own frame from
issue on the policy clock, two five-year 재가입 cycles or the run to `max_cover_age` if
that comes first, and outside it, before issue and from the end of cover on, every flow is
zero. No count evaluates a decrement rate there, and no table is read at an attained age or
a policy year the policy does not have: the rates, the premiums and the claims are zero
outside cover, before any table is read.

## Departures from Medical_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
recursion opens at `t_entry()` or at the year in force at the valuation date from the
opening state, and each piece of the renewal ledger before the valuation date is read
rather than rebuilt. Twenty cells of `Projection` are new with running in force, and three
of its References, the contract's bounds; `Data` adds `future_horizon_mth` and the two
tolerances its rules read, and a checking cell before each table; none of `Medical_KR_S`'s
is gone. The twin identity compares every cell the two share on the
twins of `Medical_KR_S`'s points, and a cell of `Medical_KR_S`'s that this model lacked would
fail it.

| Cells | `Medical_KR_S` | `Medical_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `entry_year`, `policy_year_init`, new | `12 min(cycles × period, ω − x)` from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover and on a Reference outside its domain | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, five cells a month, from the column's count at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `prem_ge_base`, `prem_np_base`; their `_init`, new | the recursion from the issue premium at today's References | from the year in force at the valuation date, on the point's own bases | The bases were set at each renewal, at the References then in force (K14) |
| `band_share`, `noclaim_share`; `band_share_1_init` to `band_share_5_init`, `noclaim_share_init`, new | rebuilt from the year before's claim at today's tables | the year in force's the point's own; each later year's drawn as S draws it | The band mix was drawn at its renewal (K14) |
| `claims_np_rated_pp`; `claims_np_rated_init`, new | the year's expectation from today's tables | the year that closed at the valuation date the point's own; every later year's expected | The renewal at `t = 0` draws its mix from a year already run (K14) |
| `prem_gross_mth`; `prem_gross_mth_init`, `prem_gross_held`, new | today's References in every year | the year under way's the point's own office premium, mid-year | A year renewed before the valuation date is repriced by no Reference moved at it (§6.4, *Decided* 2) |
| `trend_ge`, `trend_np` | `(1 + g k)^(y − 1)`, from issue | `(1 + g k)^(y − entry_year())`, from the valuation date | The tables are the valuation date's cost level, for every vintage alike (§6.4, *Decided* 1) |
| `renewal_decline` | `(t + 1) % 12 == 0` | `(duration_mth(t) + 1) % 12 == 0`, in cover | A renewal is a policy month; before issue S's form fires at policy month −1 |
| `pols_maturity` | `t == proj_len() − 1` | `duration_mth(t) == end_mth() − 1`, in cover | The scheduled end is a policy month |
| `mort_rate`, `lapse_rate`, `pols_*`, `premiums`, `claims` | unguarded: no `Medical_KR_S` frame has a month outside cover | zero outside cover, before any table is read | Before issue S raises `KeyError` at policy year 0 and reads the year-0 premium and utilisation band |
| `mort_rate`, `lapse_rate`, `util_band`, `sev_points`, `shape_*`, `oop_ceiling`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read below the table's ages refused by name | A blank rate is NaN in every flow, a severity summing to 0.95 or a negative ceiling passes every check, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd` | `roll_fwd_tol` absolute | times `max(policy_count(), 1)` | The residual is rounding on that many policies |
| `check_renewal_corridor_resid` | 0 at `y ≤ 1` | 0 at a renewal made before the valuation date too | No prior premium is carried for it |
| the six per-year checks, `result_prem` | policy years from 1 | from `entry_year()` | The years before it are history the point carries |
| the residuals' `max` | `max(0.0, x)`, a NaN read as 0 | `max(x, 0.0)`, a NaN reaching the check | No check passes a residual that is not a number (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*) |
| every check | the frame alone | `proj_len()` read first | A tolerance not finite is refused before any check answers |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of `Medical_KR_S`'s own features are kept rather than changed, so that the twin identity
and the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.4, *S's own defects met*, and
§9 item 8): the annual-limit factors round to 1 − 2⁻⁵³ where nothing binds, which the twins
hold to `Medical_KR_S`'s bits; and the solved band-1 relativity falls below 0 on heavy
users, the surcharge pool past 1, which the discount cap absorbs. The renewal decline is
taken in the horizon's last month before the maturity count, as `Medical_KR_S` takes it. The
bound-first floors and the corridor's clamp in the projection's cells keep
`Medical_KR_S`'s order, their non-finite inputs refused instead. `reld_start_year`, a
calendar date the contract writes as a policy year, stays on the policy clock: for a
valuation after 2024-07-01, when the relativity commenced, set it to 1, year 1's mix being
all 2단계, so that 1 and 2 agree (§6.4, *Decided* 5). A blank flag, which `Medical_KR_S`'s
`int` raises on unnamed, and the states the contract does not write, which it projects, are
refused here, `Medical_KR_S` left as it is.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Medical_KR_S`'s ten points, every cell `Medical_KR_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_indemnity_medical_kr.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR`
count, new business enters once, and nothing happens before issue.

`tests/test_indemnity_medical_kr_sec.py` holds the rest:

- **The splice**: each S point and nine variants, restated in force at months that
  straddle the product's events — the first year, each renewal and the months either side
  of it, the first 무사고 year, the relativity's commencement, the discount cap's first
  binding, the 재가입 and the utilisation band's step, mid-year, and the last covered month
  — continues its S projection from there, in every cell and in the renewal ledger, each
  residual to a tenth of its check's tolerance, with both cost trends at 0 and
  `max_cover_age` at 72, so that a frame ends at the age ceiling.
  The variants lower the annual limit and the per-visit cap, take the cell outside
  국민건강보험 to 1,000 and 2,000 times the frequencies, put the anchor on 중지, take the
  relativity without the 무사고 할인 and the reverse, and drive the public truncation
  deep.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **The two clocks**: at the shipped cost trend, a row restated in force continues
  `Medical_KR_S` with its trend's level re-based to the valuation date's year, in every
  cell, the corridor's two clips among them, and a future row continues `Medical_KR_S`
  itself.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, nor a policy year past the frame or before the
  first it prices, `entry_year()`, but the ledger's own bases, band mix and rated claim,
  which on an anniversary read the year just ended; there the report and every check run
  from the year renewing at `t = 0`, and the corridor check measures that renewal against
  the bases the point carries. The policy clock is a closed form, each chain, called cold,
  runs one cell a month, or a year, at the contract's longest cover, and no cell a chain
  recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count scaled by
  2.5, scaling every flow and moving no per-policy value, and the checks closing on a
  million policies.
- **Validation**: each malformed table or assumption table refused by name, every int
  column's `2**53` bound among them, each table relabelled off its positions so that each
  refusal names the rows at fault by their labels, and `Data`'s rules held in their order;
  each range read at its edge and refused one float past it; each bound of the contract
  refusing the value just past it, written as an int and as a float, the message whole, and
  a twin once the bound moves past it, and `proj_len()`'s refusals held in their order;
  each Reference held to its domain; each Reference refused alike on every point where a
  value would be read as another, a check vacuous or a refusal unformable, and each value
  no point refuses failing a check on every committed point; and every state
  `Medical_KR_S` reaches accepted in force, the point without the rider holding the
  무사고 할인 among them.
- **Regeneration**: the committed table is what the generator makes of `Medical_KR_S`
  today, and a point S counts 2 policies issued on gives a count twice S's at 1 and the
  state the same.
- **History**: the bases, the band mix, the 무사고 share, the rated claim and the year's
  office premium read and not recomputed, a cost trend, an age loading or a discount moved
  at the valuation date reaching back over no renewal already made; a renewal at the
  valuation date made at today's References.
- The uncapped rates refused past 1; each floor and clamp held to its inputs; each
  value-first `max` keeping a NaN, the corridor's at the renewal at `t = 0` among them, and
  each check failing a residual that is not a number in its range and passing one in the
  year before it; the values outside cover; the block; an in-force extract without the
  generator's columns; the runner; the docstrings; and what the default run's core of the
  splice grid reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R1]: #krlib-indemnity_medical-r1
[std]: #krlib-std
<!-- END generated citation links -->
