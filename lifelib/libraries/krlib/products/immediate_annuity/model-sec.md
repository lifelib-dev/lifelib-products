# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Immediate_KR_SEC` is [`Immediate_KR_S`](model.md) taught
to project from a valuation date. Besides contracts bought at that date, it takes
contracts already in payment there, in any month of their payout, and contracts to be
bought in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models, the 즉시연금보험
(*jeuksi yeongeum boheom*, single-premium immediate annuity) in its three payout shapes;
this page says what running in force changes. The suffix adds lifelib's letters to `S`:
`E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`, which the model takes at its C step (KRLIB-SEC-PLAN.md KR2). At
this stage, `"E"`, it runs in modelx alone: its timings and kinds are `Immediate_KR_S`'s
strings, `Projection` takes a `point_id`, and its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Immediate_KR_S` on another time axis, and it reads `Immediate_KR_S`'s assumption tables
> in place, every assumption unchanged: the charges by shape and the declared rate are the
> anchor carrier's published figures [S1], and the floor schedule a second carrier's [S3];
> the surrender rate is a **[std]** standardization and the mortality table a
> documented construction, not the 경험생명표 (*gyeongheom saengmyeongpyo*, experience
> table). Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/immediate_annuity/run_sec.py            # point 1: the anchor, bought at t = 0
python products/immediate_annuity/run_sec.py 11         # point 11: the anchor in payment 14 months
python products/immediate_annuity/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Immediate_KR_S`'s point 1, with the
counts, the probabilities and the fund behind them. Three lines to the same thing for
point 11:

```python
import modelx as mx
model = mx.read_model("products/immediate_annuity/Immediate_KR_SEC")
model.Projection[11].result_cf()     # point 11, the anchor in payment 14 months
```

`Projection` takes a `point_id`, as `Immediate_KR_S`'s does: `Projection[11]` is point
11. `result_cf()` has `Immediate_KR_S`'s columns — `pols_if`, `premiums`,
`annuity_payments`, `claims_death`, `claims_lapse`, `claims_maturity`, `commissions`,
`expenses`, `liability_cf` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out what is behind it on the same rows:
`Immediate_KR_S`'s columns, with `pols_new_biz`, the contracts bought in the month,
second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jeuksi yeongeum", the
shapes "jongsin yeongeum-hyeong", "sangsok yeongeum-hyeong" and "hwakjeong-gigan
yeongeum-hyeong", the age basis "boheom nai", and amounts are in KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however long the contract has been in payment,
  and the frame runs `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months
  from the valuation date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months since inception at time `t`:
  `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read from the
  model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 + 1`, the
  year the 최저보증이율 (*choejeo bojeung iyul*, minimum guaranteed rate) steps on and the
  surrender rate is suppressed in, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, the
  보증지급기간 (*bojeung jigeup gigan*, guaranteed period) on the life shape, and the
  months left of the term on the other two. `end_mth()` is `Immediate_KR_S`'s frame from
  inception on that clock, the policy month the frame ends at. `BasicTerm_SE` reaches the
  same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 11 is the anchor in payment 14 months. At `t = 0` it is in policy year 2, at
attained 보험나이 61, and its frame has 598 rows, `t = 0 … 597`; `Immediate_KR_S`
projects the same months as its rows 14 to 611. Its guarantee's last instalment falls at
`t = 105`, policy month 119. Point 27 is the life shape from 45 to be bought 120 months
after the valuation date: `duration_mth(0) = −120`, it is on the books from
`t_entry() = 120`, rows 0 to 119 are zeros, and its frame has 912 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이, and its certain death at the limiting age spread over the months of that policy year; the floor of each policy year and the crediting rate, `Max[공시이율, 최저보증이율]`, with it; the surrender rate's suppression in the final policy year; the guarantee's end and the exit of the cohort dead inside it; the months left of the term, over which the certain annuity and the inheritance shape's retention are struck; the 만기보험금 (*mangi boheomgeum*, maturity benefit) in the term's last month; and the pricing at inception, keyed by the policy month from inception | nothing: the model has no expense inflation, nor any other input that moves with the calendar |

The single premium, the commission and the acquisition expense fall in the month of sale
on the contracts bought, `pols_new_biz(t)`, as in `basiclife/BasicTerm_SE`, and the
annuity-period charge in every month of payment on the contracts on the books.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point bought at `t = 0` the two clocks coincide, and the model computes what
`Immediate_KR_S` computes: every cell the two models share agrees at every argument
`Immediate_KR_S` evaluates, but three whose meaning changed, `pols_if_init()`, now the count
already in payment at the valuation date, 0 for new business, `av_pp_init()`, the fund at
the valuation date, the issue value on new business, and `model_point()`, a row of another
table; `result_pols()`, which gains `pols_new_biz`; and `pols_if` at `t = proj_len()`, the
obligation `Immediate_KR_S` closes its frame on, which its maturity and roll-forward read,
where this model's is 0.0, the contracts off the books from the frame's end, and reads that
obligation in the last month as `pols_if_at(t, BEF_DECR) × obligation_if(t + 1)`. `Immediate_KR_S` charges the premium, the commission and the acquisition on
its count at `t = 0`, which on such a point is the count bought, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Immediate_KR_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, and four columns of opening state. Each is measured at the **valuation instant**,
the start of month 0, before any month-0 event. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a contract bought then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): on a point in its guarantee's last month, the payment of month 0
and the exit of the cohort dead inside the guarantee fall at `t = 0`, and so does the
만기보험금 on a point in its term's last month. Each state column is what the contract has
had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | contracts, not necessarily whole | for a point in payment, the valuation date; for any other, its month of sale | the contracts in payment at the valuation date, for a point already in payment; the contracts bought, for one bought at or after it. Never decremented: mortality and surrender decrement the probabilities per contract below |
| `duration_mth` | whole months | the valuation date | the contract's age in months: positive in payment, 0 for a contract bought at the valuation date, `−k` for one to be bought `k` months later, with `k` at most 120 as shipped |
| `lives_if_init` | a probability per contract, 0 to 1 | the start of month 0 | the annuitant's survival: 1 on a real record, or 0 where the annuitant has died inside the guarantee on the life shape, or at any time on the certain shape, whose instalments outlive the annuitant; 1 on a contract not yet in payment |
| `surr_if_init` | a probability per contract, 0 to 1 | the start of month 0 | the persistency, the probability the contract has not been surrendered: 1 on every real record and on the life shape, which cannot be surrendered (KRLIB-SEC-PLAN.md §6.10, *Decided* 4: a column, not folded into the count) |
| `av_pp_init` | won per contract, finite | the start of month 0, before month 0's crediting | the 계약자적립액 (*gyeyakja jeongnimaek*, account value): history, credited at the rates declared since inception; 0 or more, within a cent, on the inheritance and certain shapes, and any finite number on the life shape, whose fund runs negative by design; blank on a contract not yet in payment, whose fund opens at the issue value |
| `annuity_pp_init` | won a month, above 0 | commencement | the 연금월액 (*yeongeum wolaek*, monthly annuity) the 종신연금형 (*jongsin yeongeum-hyeong*, life shape) struck at commencement, on the mortality table and the declared rate then in force, which a contract in payment keeps through a table revision; present on a life contract in payment alone, and blank on every other point, whose strike, if any, is its inception's event at the valuation date's tables |

The model reads every column of `model_point_table_sec.csv` but four, `policy_id` and
the three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `Immediate_KR_S`'s table each point was taken
from, and leaves that out where the table has none; a table with `row_kind` but without
either of the other two meets `KeyError` there. The report names each point by its
`policy_id`, and meets `KeyError` on a table without the column.

`pols_if` is not a count of contracts. It is `Immediate_KR_S`'s obligation measure, the
contracts with a payment obligation still open at the start of the month, on the count:
`pols_if(t) = pols_if_at(t, "BEF_DECR") × obligation_if(t)`, where `obligation_if(t)` is,
per contract, `max(l(t), 1{d(t) < 12g})` on the life shape, `σ(t)` on the certain shape
and `l(t) σ(t)` on the inheritance shape, `l` the survival, `σ` the persistency and `g` the
guarantee in years (KRLIB-SEC-PLAN.md §9 item 15). The registry marks the model
`obligation_pols_if`, which the conventions confine to it, as uslib confines
`closing_pols_if`, and the rule that `pols_if` is the `BEF_DECR` count does not apply.

Two of the contract's terms are read after inception from the charge table as the valuation
date has it, not as the contract's own issue had it, and are recorded rather than carried as
columns (KRLIB-SEC-PLAN.md §6.10, *Decided* 6): the 사망보험금's (*samang boheomgeum*, death
benefit's) share of the single premium, `db_rate()`, and the annuity-period charge,
`annuity_charge_rate()`, 0.80% of each payment. Every committed point was issued on the
shipped charges; a block holding contracts issued on other terms needs the two per point.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 19 rules in turn, the first that fails raising: a table
without one of the columns a formula or a check reads, `point_id` among them; a
`point_id` twice; a count that is not a number, zero or more; a `duration_mth` that is not
a whole number of months below `2**53` in size, or that buys a contract more than
`future_horizon_mth` months after the valuation date, a horizon itself refused unless it
is a whole number of months, 0 or more; a payout shape, a sex or a retention basis it does
not know, on every point, where `Immediate_KR_S` reads the retention basis on the
inheritance shape alone; an issue age or a term that is not a whole number below `2**53`
in size, which `Immediate_KR_S` truncates with `int`; a single premium that is not a
number above 0; a term the contract does not write (`product-spec.md`): a 연금지급기간
(*yeongeum jigeup gigan*, payment term) of 5, 10, 15, 20 or 30 years on the certain shape,
a 보험기간 (*boheom gigan*, benefit term) of 10, 15, 20 or 30 years on the inheritance
shape, and a guarantee of 5 years or more on the life shape, each held to its menu as a
code is to its set; a surrender rate that is not a probability, or one on the life shape,
which `Immediate_KR_S` never reads (§6.10, *Decided* 8); a survival or a persistency that
is not a probability, a persistency below 1 on the life shape, and either below 1 on a
contract not yet in payment; a contract in payment that owes nothing after the valuation
date, its annuitant dead past the guarantee, or on the inheritance shape dead or
surrendered, or on the certain shape surrendered, whose last payment was made before it; a
fund in payment that is not a finite number, or below 0 by more than a cent on the
inheritance and certain shapes, or present on a contract not yet in payment; and a strike
that is not a number above 0 on a life contract in payment, or present on any other point.
Each assumption table is checked before a value of it is read, in the cell the projection
asks first: a key that is not whole, gapped or repeated, a code no point holds, a band of
the crediting table out of order, and a value that is blank, text, infinite or outside its
range, a mortality rate past 1 and charges that leave no fund at inception among them,
each named with its lines; and a read past the mortality table's ages, a crediting basis
the table lacks and a policy year past a basis's bands are refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound on an age,
  `issue_age_min`, `issue_age_max` or `omega_age_max`, which only refusals read, not a
  finite number, at NaN bounding nothing and at an infinity bounding nothing or its
  refusal's `int()` raising `OverflowError` in place of the message, or not a whole number;
  `prem_pp_min` or `prem_pp_max` not a finite number; `omega_age`, the limiting age the
  life frame runs to, not a finite whole number, at which `Immediate_KR_S`'s `range`
  raised `TypeError`, or above `omega_age_max`, 110, the oldest the contract is projected
  to; and `roll_fwd_tol` or `val_tol` not finite, at infinity passing every check and at
  NaN or minus infinity failing each, every check reading `proj_len()` first. `Data`
  refuses `future_horizon_mth` not finite the same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 45 to 80, and a single premium outside `prem_pp_min` to `prem_pp_max`,
  ₩10,000,000 to ₩5,000,000,000 (`product-spec.md`), which `Immediate_KR_S` projects
  without a word; and a guarantee or a term that runs past the limiting age, `annuity_term
  > omega_age − age_at_entry + 1`, whose frame would read the mortality table past its last
  age, where `Immediate_KR_S` raises `KeyError`;
- a point whose frame ended at or before the valuation date.

No Reference of the model is left that a point reads and no point refuses: the model has
no expense, no inflation and no switch held in a Reference, its charges and its rates
being the tables'.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Immediate_KR_S` and its table by `tests/kr_sec_support.py`, from the `Immediate_KR_SEC`
entry in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Immediate_KR_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Immediate_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | bought at `t = 0`: `Immediate_KR_S`'s worked example, its three shapes, both retention bases, both crediting bases and the premium's floor and ceiling |
| 11 | derived | S point 1 at S month 14 | the anchor early in its guarantee, its strike of ₩403,369.60 carried |
| 12 | derived | S point 1 at S month 119 | the anchor in its guarantee's last month: the cohort dead inside it exits at `t = 0` |
| 13 | derived | S point 1 at S month 120 | the anchor at its guarantee's end: the payment weight turns to survival |
| 14 | derived | S point 1 at S month 330 | the anchor's fund below 0, which it carries |
| 15 | derived | S point 1 at S month 611 | the anchor in its last month, at the limiting age: a one-row frame |
| 16 | derived | S point 3 at S month 240 | the 20-year guarantee at its end |
| 17 | derived | S point 5 at S month 360 | female 80 entering the limiting age's year, its fund far below 0 |
| 18 | derived | S point 6 at S month 13 | the 상속연금형 (*sangsok yeongeum-hyeong*, inheritance shape) as designed, off an anniversary, every state column below 1 |
| 19 | derived | S point 6 at S month 108 | its final policy year, the surrender suppressed |
| 20 | derived | S point 6 at S month 119 | its last month: the 만기보험금 at `t = 0` |
| 21 | derived | S point 7 at S month 60 | the inheritance shape as ordered, its fund standing |
| 22 | derived | S point 8 at S month 60 | the female inheritance shape on the floor-only basis at the floor's first step |
| 23 | derived | S point 8 at S month 121 | a month past the floor's second step |
| 24 | derived | S point 9 at S month 60 | the 확정기간연금형 (*hwakjeong-gigan yeongeum-hyeong*, certain shape) mid-term |
| 25 | derived | S point 9 at S month 119 | its last instalment at `t = 0` |
| 26 | derived | S point 10 at S month 120 | the 30-year certain shape without surrender |
| 27 | future | S point 4, 120 months on | the life shape from 45 at the horizon: the longest frame, 912 months |
| 28 | future | S point 6, 13 months on | the inheritance shape, bought at `t = 13` |
| 29 | future | S point 9, 13 months on | the certain shape, bought at `t = 13` |

A derived row's `policy_count` is the count `Immediate_KR_S` carries, its
`pols_if_init`, never decremented, and its state what S carries into that month per
contract: its survival `lives_if(d)` and persistency `surr_if(d)` over its count, its fund
`av_pp(d)` and, on the life shape, its strike `annuity_pp(d)`; so the row continues the S
projection from there. Point 11 opens with a survival of 0.995855, a fund of ₩93,596,996
and the strike of ₩403,369.60. Its `policy_id` is the S row's with the month appended,
`IA-000001-M14`, and a future row's carries the months to purchase, `IA-000006-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`policy_count()` is the contracts the point stands for, `Immediate_KR_S`'s `pols_if_init`
renamed, and the count is `SPIA_US_SEC`'s chassis: it is never decremented, and every flow
is the count times `Immediate_KR_S`'s probabilities per contract. `pols_if_init()` is the
count in payment at the valuation date: `policy_count` for a point already in payment, 0
for any other. `pols_new_biz(t)` is `policy_count` in the month of sale, the month with
`duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` takes two timings:

- `BEF_NB`, the contracts carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and `policy_count()` after
  it, a closed form; 0 outside the frame;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, the count that weights every cash flow of
  month `t`.

Any other timing raises. The survival `lives_if(t)`, the persistency `surr_if(t)` and the
fund `av_pp(t)` are chains of their own, each one cell a month, based at `t_entry()` on
the opening state, 0 before it. On a model just read, a cold `net_cf` in the last month
runs 7 cells deeper than one a month on the life shape, 798 deep at the longest frame,
from issue age 45 to the limiting age, bought now or 120 months on, and 11 on the other
two, 370 deep at their longest terms of 30 years. The count opens once: `Immediate_KR_S`
opens both its survival and its persistency at its count, so that each product of the two
meets the count squared, which every shipped count of 1 hides (KRLIB-SEC-PLAN.md §6.10,
*Decided* 7); here the two are per contract, and the count enters once.

The obligations roll forward as

```
pols_if(t) − pols_exit(t) = pols_if_at(t, BEF_DECR) × obligation_if(t + 1)
```

at every `t` of every frame, `pols_exit(t)` the obligations ending in the month: on the
certain shape the surrenders; on the inheritance shape the deaths and the surrenders; and
on the life shape nothing inside the guarantee but in its last month, when the cohort dead
inside it exits at once, and the deaths after it. The left side's carried count is not
`pols_if(t + 1)`, which holds the next month's new business on a point bought then.

The frame is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Immediate_KR_S`'s own
frame from inception on the policy clock, and outside it, before inception and from the
frame's end on, every flow is zero. No cell reads a rate there, and no table is read at an
attained age or a policy year the contract does not have: the rates, the retention, the
annuity, the decrements and the payment weight are zero outside the frame, before any
table or rate is read. The cells on the books, the survival, the persistency, the fund and
the obligation, answer at the frame's closing time, `t = proj_len()`, which the
roll-forward and the maturity read.

The pricing at inception, the life annuity's factor, its survival and its discount, and the
inheritance shape's retention shortfall, are keyed by the policy month or the policy year
from inception, `lives_if_pm(k)`, `disc_factor(k)`, `crediting_rate_py(y)`, so that the
strike of a contract bought at the valuation date or later is the same at whatever month
of the valuation clock its inception falls, and reads no cell of the projection. A
contract in payment never asks them: its strike is the column it carries, and the inception
identity's residual, `check_annuity_basis_resid()`, is 0.0 on it, the exchange having
closed before the valuation date, where look-back stops (§6.10, *Decided* 2).

The checks whose residuals weigh the count scale their tolerances by it,
`max(policy_count(), 1)`: the obligations' roll-forward, the payment weight's and the cash
flow statement's, the last at `val_tol` times the single premium. A residual is rounding on
that many contracts. The checks of a probability or an amount per contract keep
`Immediate_KR_S`'s tolerances. At one contract or fewer the tolerances are
`Immediate_KR_S`'s.

## Departures from Immediate_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a month passed as `t` is a read keyed by the policy year or at the
policy month, and each recursion opens at `t_entry()` from the opening state. Nineteen
cells are new with running in force, and five References; none of `Immediate_KR_S`'s is
gone. The twin identity compares every cell the two share on the twins of
`Immediate_KR_S`'s points, and a cell of `Immediate_KR_S`'s that this model lacked would
fail it.

| Cells | `Immediate_KR_S` | `Immediate_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`, `proj_years`; `end_mth`, new | `12 N_y` from inception | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past the frame, and on a Reference outside its domain | The frame starts at the valuation date |
| `pols_if_init`; `policy_count`, `pols_if_at`, `pols_new_biz`, new | the column's count, opening the survival and the persistency | the count in payment, 0 unless in payment; the count carried, `BEF_NB` and `BEF_DECR`, never decremented | Contracts in payment open the count; new business joins it in its month of sale, once |
| `pols_if`; `obligation_if`, new | the obligation measure on the count squared where survival meets persistency | `pols_if_at(t, BEF_DECR) × obligation_if(t)`, the obligation per contract on the count | `obligation_pols_if` (§9 item 15); S's squared count left in S (§6.10, *Decided* 7) |
| `lives_if`, `surr_if`; `lives_if_init`, `surr_if_init`, new | from the count at `t = 0` | from the opening state per contract at `t_entry()`, 0 before it | The survival and the persistency carried in |
| `av_pp`, `av_pp_init`; `av_pp_issue`, new | from the issue value at `t = 0`, `av_pp_init()` the issue value | from `av_pp_init()` at `t_entry()`, the fund carried in payment, `av_pp_issue()` on new business | The fund is history (§6.10, *Decided* 3, the issue value renamed as `PA_UK_SEC` renames it) |
| `annuity_pp`; `annuity_pp_init`, new | the life strike recomputed from today's tables | the strike carried on a life contract in payment; struck at the valuation date's tables at inception | The strike is history (K14) |
| `annuity_factor`, `pricing_factor`, `disc_factor`; `lives_if_pm`, `mort_rate_mth_pm`, `crediting_rate_py`, `crediting_rate_mth_py`, `min_guar_rate_py`, new | keyed by months passed as `t`, through the projection's survival and crediting | keyed by the policy month or year from inception, one cell a month from inception | The pricing reads no month of the valuation clock |
| `min_guar_rate`, `crediting_rate`, `crediting_rate_mth`, `mort_rate`, `mort_rate_mth`; `mort_rate_at_age`, new | read at `t`; a band or an age the table lacks a `ValueError` naming no point or a `KeyError` | the policy year's or the policy month's, 0 outside the frame; a basis, a band or an age the tables lack refused naming the point | The schedules run on the policy clock |
| `lapse_rate`, `retention_pp`, `pols_death`, `pols_lapse`, `pols_exit`, `payment_factor`, `claims` | the final year, the guarantee, the term's months left and the maturity at `t` | at `duration_mth(t)`; 0 outside the frame, before any rate is read | Each event is a policy month |
| `premiums`, `commissions`, `expenses` | on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A contract in payment bears none, one bought later bears them in its month of sale |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t, BEF_DECR) × obligation_if(t + 1)` | The next month's new business is no part of month `t`'s movement |
| `check_lives_roll_fwd_resid`, `check_av_roll_fwd_resid` | rebuilt from the count or the issue value at `t = 0` | rebuilt from the opening state at `t_entry()`; 0 before it | No month before the books open is read |
| `check_surr_value` | over the frame from `t = 0` | from `t_entry()` | No month before the books open is read, and no rate before inception |
| `check_annuity_basis_resid` | the identity at inception | the same on a point bought at or after the valuation date; 0.0 on a point in payment | The exchange closed before the valuation date (§6.10, *Decided* 2) |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_payment_factor`, `check_net_cf` | `roll_fwd_tol` and `val_tol` absolute | the same times `max(policy_count(), 1)` | The residuals are rounding on that many contracts |
| every `check_*` | — | reads `proj_len()` first | No check answers on a point the frame refuses |
| `result_cf` | `range(proj_len())` from inception | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rate 0 outside the frame | The contracts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`Immediate_KR_S`'s own defects are left in it (§6.10, *S's own defects met*): its squared
count, which every shipped count of 1 hides; a surrender rate on the life shape, which it
never reads; and the states and the bounds the contract does not write, which it
projects. Here each is refused or does not arise. The life annuity factor raises
`Immediate_KR_S`'s own `ValueError` off the life shape, where no formula reads it.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Immediate_KR_S`'s ten points, every cell `Immediate_KR_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
so every golden of `tests/test_immediate_annuity_kr.py` holds here with no number copied.
It also holds the family's other rules: every frame opens at `t = 0`, new business enters
once, and nothing happens before inception; and it confines `obligation_pols_if` to this
model. Two of its conventions skip the model, each saying why: the count before decrements,
by the registry's `obligation_pols_if`, and the count that opens the period, by `pols_if`'s
docstring, its "payment obligation remains", the obligation measure being neither; the
model's own module holds `pols_if`'s definition, the opening obligation and its
roll-forward.

`tests/test_immediate_annuity_kr_sec.py` holds the rest:

- **The splice**: each S point and ten variants, restated in payment at months that
  straddle the product's events — the first month and the first anniversary, the floor's
  steps, the guarantee's last month, its end and the month after, a fund crossing 0, the
  limiting age's year, the final policy year, the term's last month and the frame's —
  continues its S projection from there, in every cell, the statement cells no report
  reads among them. The variants put the certain shape
  on the floor-only basis with surrender, the inheritance shape as ordered on it, the
  female life with a 20-year guarantee and from 45, the inheritance shape for 30 years
  from 45, the certain shape for 5 years, a guarantee ending with the frame at 75, the
  100세 guarantee at 60, the inheritance shape to 109 from female 80, and the certain shape
  for 30 years from 80.
- **Future new business**: bought `k` months on, a point is S's projection moved `k`
  months, with zeros before inception and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, no call of the pricing at inception reads a cell
  of `t`, the policy clock is a closed form, each chain, called cold, runs one cell a month
  at the longest frame of each shape, and no cell a chain recurses through formats a
  refusal.
- **The count algebra**: the count carried and the obligations' roll-forward,
  `result_pols` against S's, the count scaled by 2.5 scaling every flow and moving no
  per-contract value, the checks closing on a million contracts, where each of the
  three residuals the scale serves passes its unscaled tolerance, and the count entering
  once where `Immediate_KR_S` squares it.
- **Validation**: each malformed table or assumption table refused by name, each term off
  the contract's menus, a surrender rate on the life shape, a contract owing nothing and
  every int column's `2**53` bound among them, each table relabelled off its positions so
  that each refusal names the rows at fault by their labels, and `Data`'s rules held in
  their order; each range and threshold read at its edge and refused one float past it, rule
  15's guarantee among them, its last month still owing an instalment and the month after
  owing nothing; every member of the term menus read; each bound of the contract refusing
  the value one float past it, written as an int and as a float, the message whole, and a
  twin once the bound moves past it; each Reference refused alike on every point where a
  value would be read as another, a check vacuous or a refusal unformable; and every state
  `Immediate_KR_S` reaches accepted in payment, on the shipped inputs and on two more the
  module accepts, a surrender rate of 1 and a mortality rate of 1 at male 100, on which S
  reaches contracts owing nothing after the valuation date: `Data` refuses those, rightly,
  and the test sets them aside by name.
- **Regeneration**: the committed table is what the generator makes of `Immediate_KR_S`
  today, and a point S counts 2 contracts on gives a count twice S's at 1 and the state per
  contract the same.
- **History**: the life strike read and not recomputed by every cell that pays it, the
  annuity, the payments and the annuity-period charge, inside the guarantee and past it, a
  declared rate or a mortality table revised at the valuation date reaching back over no
  month already run; the fund, the survival and the persistency read at the valuation
  instant; and each opening column read by value.
- The contract's events on the policy clock; the inception identities; a NaN that reaches
  a `max` staying NaN; each check failing a residual or a state that is not a number, the
  state's other months its own; the values outside the frame; the block; an in-force extract without the generator's
  columns; the runner; the docstrings; and what the default run's core of the splice grid
  reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
