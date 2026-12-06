# In-Force Implementation Notes

**Status:** Draft, 2026-12-06. `Endowment_JP_SEC` is [`Endowment_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models, in its two cells: the endowment cell,
養老保険, and the education cell, 学資保険, whose premiums the 契約者's death waives. This page
says what running in force changes. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`,
which the model's next step adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Endowment_JP_S` on another time axis, and it reads `Endowment_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics and the two anchor
> cells' premiums are sourced, and every other quantitative assumption is a **[std]**
> standardization, the mortality table a documented proxy for 生保標準生命表2018（死亡保険用）.
> Replace them with company data, and the policy value with a real 算出方法書, before
> drawing any conclusion from the numbers.

## Run it

```bash
python products/endowment/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/endowment/run_sec.py 13         # point 13: the 学資 anchor in force 133 months
python products/endowment/run_sec.py --block    # every model point, summed row by row
```

The first prints the first twelve months of point 1, whose frame is `Endowment_JP_S`'s
point 1's month by month, which `run.py` groups into policy years, with the policy counts
behind them. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/endowment/Endowment_JP_SEC")
model.Projection[13].result_cf()
```

`Projection` takes a `point_id`, as `Endowment_JP_S`'s does, until the model's C step
indexes it by position. `result_cf()` has `Endowment_JP_S`'s columns — `pols_if`,
`pols_if_pay`, `pols_wv`, `premiums`, `claims_death`, `claims_staged`, `claims_maturity`,
`claims_lapse`, `claims_ph_death`, `expenses`, `claim_expenses`, `commissions` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts behind it on the same rows: `Endowment_JP_S`'s
columns, with `pols_new_biz`, the policies issued in the month, second. `result_val()`
keeps the anniversary key, from the anniversary on or before the valuation date.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the two cells are "yoro hoken" and "gakushi hoken", the
契約者 the "policyholder", the 自動振替貸付 "APL", the 契約者貸付 "policy loan", and amounts are
in JPY.

The runner is `WholeLife_JP_SEC`'s, `--cython` and `--build DIR` among its options; they
run the compiled model from the model's C step on, and until then `--cython` stops with
the library's `build_sec_cy.py`'s message that the model has no `sample_sec.py`.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the maturity date.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  anniversary that keys every contractual value, `policy_year(t) = duration(t) + 1`, the
  lapse table's key, and `age(t)` and `age_ph(t)`, the two lives' attained ages, the
  mortality table's. `end_mth()` is `Endowment_JP_S`'s frame from issue on that clock,
  `12 n`, the policy month cover ends at, and `maturity_mth()` its last month, `12 n − 1`,
  whose closing instant is the maturity date. The closed form needs no chain of calls.

The contractual values keep `Endowment_JP_S`'s **anniversary key** `k`, `k = 0` at issue:
`pol_val_pp(k)`, `cv_pp(k)`, `reserve_pp(k)`, the staged grid and their companions are
closed forms of `k`, on the point's own basis, and carry no state, so they are what
`Endowment_JP_S` computes at every anniversary. The balance on the same key carries state:
`loan_pp(k)` rolls forward from the balances the model point carries, from
`duration_init()`, `d0`, the anniversary on or before the valuation date, and reads no
anniversary before it. The first anniversary the projection makes is `anniv_first()`: `d0`
on a point valued on an anniversary, whose events there are month 0's, and `d0 + 1`
mid-year, where `d0`'s are history.

Point 13 is the 学資 anchor in force 133 months. At `t = 0` it is in policy year 12, the
child at attained age 11 and the 契約者 at 41; its frame has 131 rows, `t = 0 … 130`, and
`Endowment_JP_S` projects the same months as its rows 133 to 263. The 学資金 of
anniversaries 12, 15, 18 and 20 fall at `t = 10`, 46, 82 and 106, the premiums at
`t = 11` to 59, a year apart, the last before 払込満了 at policy month 204, and maturity at
`t = 130`. Point 24 is the same contract to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 277 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at each life's attained age; the lapse and default table by policy year; the anniversary months a 年払 premium, a premium default and an APL advance fall in; 払込満了, after which no premium falls and the 契約者's decrement stops; each staged 学資金 and maturity; the premiums the 学資 death benefit returns and the staged payments it deducts; renewal commission in policy years 2 to the last a premium is due; the elapsed month a surrender, a death or the 契約者's death is paid the value of; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; `i_loan`, applied to the balance from the valuation date on |

Expense inflation runs on `t`, stepping on each anniversary of the valuation date, so the
maintenance charge is in valuation-date yen, for every point alike. Acquisition, ¥50,000
per policy issued, and the initial commission, 90% of the annual premium, are charged in
the issue month and not inflated, as in `basiclife/BasicTerm_SE`. The loan rate is an
assumption from the valuation date on: a balance carried in grows at it from then, and the
growth before is history.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Endowment_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `Endowment_JP_S` charges acquisition and the initial commission on
the paying count at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Endowment_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, the basis fixed at issue and three columns of opening state, and no companion: the
balance is one a policy, with no cohort. Each is measured at the **valuation instant**,
the start of month 0, before any month-0 event. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): on a point valued on an anniversary, that anniversary's premium,
premium default and APL advance are month 0's. Each column is what the policy has had,
never re-derived from a Reference or a table, which is an assumption from the valuation
date on, so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force, 0 for one wholly waived; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `i_cv`, `alpha`, `i_std` | annual rates; a share of one annual premium | issue | the cash-value basis the 算出方法書 fixes at issue, the point's own, `Endowment_JP_S`'s References on every generated row (JPLIB-SEC-PLAN.md H3, §9 item 11) |
| `pols_wv_init` | policies, 0 or more | the start of month 0 | the waived strand: policies in force whose premiums the 契約者's death waived, `Endowment_JP_S`'s `pols_wv`; 0 on the endowment cell, without the waiver and on a point not yet in force |
| `loan_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its APL advance | the 契約者貸付 drawn at issue and every APL advance, interest to that anniversary capitalised, the balance `Endowment_JP_S` nets the year's benefits off |
| `loan_pp_init` | yen per policy, 0 or more | the start of month 0 | the same balance with that anniversary's APL advance added, mid-year, which the next anniversary capitalises; on an anniversary the two are equal |

The pair of counts is the second life's whole state: a paying policy has had no waiver
event, a waived one's premiums are deemed paid to 払込満了, and no 契約者 decrement runs on
the waived strand or after 払込満了, so the premiums the death benefit returns are a closed
form. What the contract fixed at issue is derived, and carries no column: the staged
学資金 already paid, from the schedule, and the values W, Wb, SC, CV and the reserve. A
real extract at a carrier that defers an unclaimed 学資金 would carry the deferred balance
(`product-spec.md`, note 15); this model carries none.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which
record where the generator took each shipped row from, it never reads, and an
administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the eight in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a flag, `waiver`, `apl_elected` or
`dyn_lapse`, that is not 0 or 1, since `Endowment_JP_S` reads each with `bool`, and `bool`
of a blank is True; a `cell`, a `sex` or a `dividend_type` it does not know, the five-year
dividend among them, which needs a 配当基準 no retrieved source publishes; an issue age or a
term that is not a finite number below `2**53` in size, and a negative issue age; on the
education cell, a 契約者 without a sex, or an issue age that is not a finite number, 0 or
more; a waiver on the endowment cell; a sum assured or a premium of 0 or less; a term
below 1, or a premium term outside 1 to the term; a staged schedule on the endowment cell,
and on the education cell a schedule `benefit_schedule_table.csv` lacks, one whose last
payment falls after maturity, or a term ending at a maturity age the contract does not
write, 17, 18, 20, 21 or 22; a mortality factor, a 契約者 loading, a waived-surrender
multiplier or a default multiplier that is not a finite number, 0 or more, and a share
waived or a loan utilization outside 0 to 1; a basis rate that is not a finite number, 0
or more, since no 算出方法書 of the product's took a negative rate, or an acquisition
deduction outside 0 to 1; a waived count that is not a finite number, 0 or more, or that
is not 0 on the endowment cell, without the waiver or on a point not yet in force; and a
balance that is not a finite number, 0 or more, a point not yet in force carrying one, a
pair apart on a point valued on an anniversary, a balance on a point that can draw none
and advance none, a pair apart where no advance can be made at the anniversary before, an
entry balance below the year-opening one, and a year-opening balance in the first policy
year on a point that draws no 契約者貸付 at issue. Each assumption table is checked before a
value of it is read: the mortality table's ages whole and one row an age, from its first
to its last, for each sex; the lapse table's policy years whole and one row a year from 1;
the schedule's anniversaries whole, from 1, once each; and every rate a number from 0 to
1, each fault named by its lines.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- on every point, first, a Reference any point reads, every point or some, that is not a
  finite number: a bound of the contract; `i_loan`, which every point reads, the balance's
  roll reading it at a balance of 0, which a NaN or an infinity turns to NaN past the
  first anniversary the projection makes, and every benefit net of the balance with it;
  `i_loan_max`; `dyn_lapse_beta` and `dyn_lapse_cap`, which the dynamic surrender's clamp
  reads on its points, reading a cap of NaN or +inf as none, and absorbing an infinite
  beta at the cap or the floor where the value passes the premiums paid; and a tolerance,
  `roll_fwd_tol` or `val_tol`. A value one point refuses every point refuses, a point that
  does not read it among them (JPLIB-SEC-PLAN.md §4). The bounds print in the refusals as
  whole numbers, so set them whole: `int()` would print 6.5 as 6;
- a point the contract does not issue: on the endowment cell an issue age outside
  `issue_age_min` to `issue_age_max`, 6 to 75 [S15], or a term outside `term_y_min` to
  `term_y_max`, 10 to 60 years [S4]; on the education cell a child's issue age above
  `child_age_max`, 12, or a 契約者's issue age outside `ph_age_min` to `ph_age_max`, 18 to
  65 [S5] [S14]. `Endowment_JP_S` projects each;
- a point whose cover reads `mort_table.csv` outside its ages: the insured's from the
  issue age to the last year of the term, and, where the waiver is written, the 契約者's
  over the premium term. `Endowment_JP_S` raises `KeyError` at its first read past the
  table;
- a point whose cover ended at or before the valuation date;
- `i_loan` off its range, outside 0 to `i_loan_max`, the 年8% the 約款 caps it at, on the
  points that read it as a rate, those that can hold a balance, `loan_active()`;
- a mid-year history the contract does not give: a 契約者貸付 drawn at issue above the
  elected share of the value at the first anniversary, `pol_loan_util × CV(1)`, to a cent,
  since the value it was drawn against is the point's own; and an APL advance made at the
  anniversary that opened the year under way above the premium then due, or above the
  value at the next anniversary free of the balance, `max(CV(d0 + 1) − L(d0), 0)`, to a
  cent, the most it can be at any default rate. The rate the balance grew at before is
  history, and is not checked against today's References.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Endowment_JP_S` and its table by `tests/jp_sec_support.py`, from the `Endowment_JP_SEC`
entry in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Endowment_JP_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Endowment_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Endowment_JP_S`'s worked example, its two cells and its modules |
| 10 | derived | S point 1 at S month 125 | the anchor cell mid-year in its eleventh policy year |
| 11 | derived | S point 1 at S month 120 | the anchor cell on the anniversary that opens its eleventh year: a premium at `t = 0` |
| 12 | derived | S point 1 at S month 359 | the anchor cell in its maturity month: a one-row frame paying maturity at `t = 0` |
| 13 | derived | S point 2 at S month 133 | the 学資 anchor the month after its death benefit's refund limb ends: 0.007240 waived policies carried |
| 14 | derived | S point 2 at S month 204 | the 学資 anchor at 払込満了, its waived strand carried: no premium and no 契約者 decrement from `t = 0` |
| 15 | derived | S point 3 at S month 215 | the one-payment schedule in the month its 学資金 falls, at `t = 0` |
| 16 | derived | S point 4 at S month 100 | the refused-waiver point mid-year: a share of the 契約者's decrements waived, the rest ended |
| 17 | derived | S point 5 at S month 250 | the halved waived-surrender point past 払込満了 |
| 18 | derived | S point 6 at S month 228 | the dynamic-surrender point on the anniversary opening its last year |
| 19 | derived | S point 7 at S month 180 | the short-pay point on its 払込満了 anniversary |
| 20 | derived | S point 8 at S month 186 | the APL point mid-year, the year's advance carried: ¥21,351.33 at anniversary 15, ¥22,438.17 entering month 0 |
| 21 | derived | S point 8 at S month 348 | the APL point on its last premium anniversary: the last premium's default and advance at `t = 0` |
| 22 | derived | S point 9 at S month 6 | the loan point in its first policy year: its issue draw, ¥50,138.88, carried |
| 23 | derived | S point 9 at S month 126 | the loan point mid-year in its eleventh policy year: ¥63,558.58 carried |
| 24 | future | S point 2, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `Endowment_JP_S` carries into that
month, its `pols_if_pay(d)`, its `pols_wv_init` the waived count, `pols_wv(d)`, and its
balances what S carries there, so the row continues the S projection from there: point 10
opens with 0.778851 policies. Its `policy_id` is the S row's with the month appended,
`EN-JP-0001-M125`, and a future row's carries the months to issue, `EN-JP-0002-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `Endowment_JP_S`: the paying strand, `pols_if_pay(t)`, which new business
joins, and the waived strand, `pols_wv(t)`, which opens at `t_entry()` from
`pols_wv_init()`. A point may be wholly waived, its `policy_count` 0 beside its waived
count. `pols_if_at(t, timing)`, and each strand's `pols_if_pay_at` and `pols_wv_at`, keep
`Endowment_JP_S`'s three timings and add `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` and `pols_wv_init()` at `t_entry()`; carried into `t = proj_len()`,
  where it is the survivors of the maturity month, 0, as `Endowment_JP_S`'s
  `pols_if(proj_len())` is;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after both lives' deaths, the waived strand with the month's waivers in,
  before the month's surrenders;
- `"AFT_DECR"`, the end of the month, 0 in the maturity month.

Any other timing raises, and so does a kind of claim other than `"DEATH"`, `"STAGED"`,
`"MATURITY"`, `"LAPSE"` and `"PH_DEATH"`. Each strand carried into month `t` is month
`t − 1`'s taken through the month's decrements in one product, in `Endowment_JP_S`'s order,
so the chain of calls from month `t` back to `t_entry()` is one cell a month, where
`Endowment_JP_S`'s runs three. The value construction's survival product, `surv_prob(z, k)`,
is a loop in one cell, the same products in the same order. On a model just read, at the
longest frame `proj_len()` admits, 720 months from issue at 6 for 60 years, read on a
mortality table carried to age 65, and 840 on a point issued 120 months on, a cold
`net_cf` in the last month runs 9 cells deeper than one a month back to `t_entry()`, 728
deep, each strand 5 and the balance 8 deeper than one a year back to `anniv_first()`;
`Endowment_JP_S`'s cold `net_cf` runs 2,165 deep on that cover (JPLIB-SEC-PLAN.md §6.4).

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_ph_term(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, the policies the 契約者's death waives moving from one strand
to the other, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on the left. The
checks' tolerances scale with the count on the books, `max(policy_count() +
pols_wv_init(), 1)`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Endowment_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have.

## Departures from Endowment_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, the
balance that ran the anniversary key back to issue starts from the opening state, and each
recursion opens at `t_entry()`. Nineteen cells of `Projection` are new, and four of
`Data`; none of `Endowment_JP_S`'s is dropped. The twin identity compares every cell the
two share on the twins of `Endowment_JP_S`'s points.

| Cells | `Endowment_JP_S` | `Endowment_JP_SEC` | Why |
|---|---|---|---|
| `duration`, and through it `policy_year`, `age` and `age_ph` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `maturity_mth`, new | `12 n`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a Reference not finite, outside the contract's issue ages and terms, on a cover the mortality table does not reach, past cover, on `i_loan` off its range and on a history the contract does not give | The frame starts at the valuation date |
| `pols_if_pay`, `pols_wv`, `pols_if_pay_at`, `pols_wv_at`, `pols_if_init`; `policy_count`, `pols_wv_init`, `pols_new_biz`, new | three cells a month from 1.0 and 0 at `t = 0` | one cell a month from `t_entry()`, reading the month before first; `pols_if_init()` the paying count in force; `"BEF_NB"` carried into `proj_len()` | Policies in force at the valuation date open both strands; new business joins the paying one in its issue month |
| `default_rate`, `apl_advance_pp`; `default_rate_py`, `apl_advance_py`, new | read at a policy month passed as `t`, `apl_advance_pp(12 (k − 1))` in `loan_pp` | keyed by the anniversary, and read in their month by the old cells | A policy month is no month from the valuation date (R1a) |
| `loan_pp`; `loan_pp_prev_anniv_init`, `loan_pp_init`, `loan_active`, new | rolled forward from the draw at issue at today's `i_loan` | from the balances carried, from `d0`, and at `anniv_first()` the balance entering month 0 with a year's interest mid-year | Every balance is history (K14) |
| `i_cv`, `alpha`, `i_std`, and `pol_val_pp`, `reserve_pp`, `prem_net_level_pp`, `surr_charge_pp`, `surr_charge_at_m` and `check_pol_val_roll_fwd_resid`, which read them | References | cells reading the point's columns | The basis is fixed at issue, and a block holds several vintages (K17) |
| `surv_prob` | a recursion over `k` | a loop in one cell, the same products in the same order | No chain of calls dozens deep under the first value read (R2) |
| `mort_rate_at_age`, `lapse_rate_base`, `default_rate_py`, `benefit_schedule`; `Data`'s `mort_age_first`, `mort_age_last`, `lapse_last_year`, `schedule_last`, new | the tables read as they stand; the schedule in the table's order | each table checked by `Data` before a value of it is read; a mortality read outside the table refused by name; the schedule in the order of its anniversaries | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `premiums`, `commissions`, `mort_rate_ph`, `claims`, `death_ben_pp`, `dyn_lapse_factor`, `lapse_rate`, `pols_maturity`, `pols_if_pay_at`, `pols_wv_at` | `t % 12`, `t + 1`, `t >= 12 m`, `t == proj_len() − 1` | the same tests of `duration_mth(t)`, and `maturity_mth()` | Each event falls in a policy month |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date; Python's own power where the power is infinite from a finite base | Unit costs in valuation-date yen; past the largest float Python raises where C gives an infinity (USLIB-SEC-PLAN.md M22) |
| `acq_expenses`, `commissions` | acquisition and the initial commission on `pols_if_pay(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `mort_rate`, `mort_rate_ph`, `lapse_rate_base`, `lapse_rate`, `dyn_lapse_factor`, `default_rate`, `apl_advance_pp`, `pols_*`, `premiums`, `claims`, `death_ben_pp`, the expenses, `commissions` | unguarded: no `Endowment_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `dyn_lapse_factor` 1 | Before issue S reads the tables at ages and policy years the policy does not have, raising at some cells and wrong without a word at others (JPLIB-SEC-PLAN.md §6.4) |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol` and `val_tol` absolute | the same times `max(policy_count() + pols_wv_init(), 1)` | The residuals are rounding on that many policies |
| `check_pol_val_roll_fwd`, `check_pol_val_terminal`, `check_surr_charge`, `check_staged_value` | — | read `proj_len()` first | A tolerance not finite is refused on every point before any check reads it |
| `result_val` | from `k = 0` | from `d0` | No balance before the valuation date's anniversary is known |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `claims`, `cv_at_m`, `surr_val_pp`, `surr_charge_pp`, `surr_charge_at_m`, `apl_advance_py`, `dyn_lapse_factor` | each floor at 0 written `max(0.0, x)`, and the clamp `min(cap, max(1.0, x))` | `max(x, 0.0)` and `min(max(x, 1.0), cap)`, the value first | A NaN reaches the checks, where `max(0.0, NaN)` is 0, and a NaN room bounds no APL advance, where it would make none; the order moves no number |
| `claims`, `pols_if_pay_at`, `pols_wv_at` | `"invalid kind: " + str(kind)`, `"invalid timing: " + str(timing)` | `"invalid kind"`, `"invalid timing"` | A message is one constant, formatted in no cell (UKLIB-SEC-PLAN.md K12) |
| `model_point_table` | read as it stands | checked as it is read | A blank flag is True to `bool`, and a typed-over code projects without a word |

`Endowment_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §6.4): the balance is never repaid,
is netted off neither the maturity benefit nor a staged one, and is tested against no
value, so that it grows past the value and, at the 約款's 8% ceiling on an APL point at a
high default rate, past the sum assured, where the death claim is floored at 0; an APL
advance nets off no benefit until the next anniversary; the waived strand's surrender in
`pols_lapse` is not capped as the strand's own count is, so at a multiplier whose rate
passes 1 the roll-forward fails. `check_surr_charge`, which holds where `i_std` is `i_cv`,
as shipped, fails on a point whose two rates differ, as `Endowment_JP_S`'s does under two
References apart. A blank flag, which `Endowment_JP_S` reads as True, a schedule
`benefit_schedule_table.csv` lacks, which it projects with no staged benefit, and a share
or a factor off its range are refused here by `Data`, `Endowment_JP_S` left as it is.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Endowment_JP_S`'s nine points, every cell `Endowment_JP_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them,
so every golden of `tests/test_endowment_jp.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`"BEF_DECR"` count, new business enters once, and nothing happens before issue.

`tests/test_endowment_jp_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first anniversary, each staged payment and the
  month after it, the refund limb's last month, 払込満了, the APL's and the loan's
  anniversaries, and each point's last months — continues its S projection from there, in
  every cell, the balance from the anniversary on or before the valuation date, with
  expense inflation at 0. The variants add a 学資 point paying to maturity, one with both
  loans, dynamic surrender off 1 and at its cap, the APL's cap binding, a staged payment
  at `k = n`, and a binding cap on each life's mortality.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest frame `proj_len()` admits on each
  cell, and no cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, both strands scaled
  by 2.5 scaling every flow and moving no per-policy value, and the checks closing on ten
  billion policies.
- **Validation**: each malformed table or assumption table refused by name, each bound of
  the contract refusing the value just past it, a cover past the mortality table, a
  history the contract does not give, and one it gives projected with the balance it
  carries, `i_loan` off its range, each Reference not finite refused on every point before
  anything else the frame refuses, and every state `Endowment_JP_S` reaches accepted in
  force, at the shipped loan rate and the 約款's 8% ceiling.
- **Regeneration**: the committed table is what the generator makes of `Endowment_JP_S`
  today.
- **History**: the waived strand and the balance read and not rebuilt, the balance at
  another loan rate and default multiplier; the basis the point's own.
- The caps on each life's mortality binding in both models, the death benefit floored
  where the balance passes the sum assured, a NaN that reaches a cap or a floor staying
  NaN, the claims' total in `Endowment_JP_S`'s order on a row where the order shows, a NaN
  residual failing its check, and a power past the largest float; the values outside
  cover; the block; an in-force extract without the generator's columns; the runner; the
  docstrings; and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.
