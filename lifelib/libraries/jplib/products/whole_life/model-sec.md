# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `WholeLife_JP_SEC` is [`WholeLife_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of any policy year, and policies to be written in the
ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
The product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model's next step
adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `WholeLife_JP_S` on another time axis, and it reads `WholeLife_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, and every
> quantitative assumption is a **[std]** standardization, the cash-value construction
> calibrated to one carrier's published surrender table and the mortality table a
> documented proxy for 生保標準生命表2018（死亡保険用）. Replace them with company data, and
> the policy value with a real 算出方法書, before drawing any conclusion from the numbers.

## Run it

```bash
python products/whole_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/whole_life/run_sec.py 14         # point 14: the APL point in force 167 months
python products/whole_life/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `WholeLife_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 14:

```python
import modelx as mx
model = mx.read_model("products/whole_life/WholeLife_JP_SEC")
model.Projection[14].result_cf()
```

`Projection` takes a `point_id`, as `WholeLife_JP_S`'s does, until the model's C step
indexes it by position. `result_cf()` has `WholeLife_JP_S`'s columns — `pols_if`,
`premiums`, `claims_death`, `claims_lapse`, `claim_expenses`, `expenses`, `commissions`,
`dividends` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`WholeLife_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.
`result_val()` keeps the anniversary key, from the anniversary on or before the valuation
date.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "shushin hoken", the suppressed-value form
"tei kaiyaku henreikin", the 自動振替貸付 "APL", the 契約者貸付 "policy loan", and amounts
are in JPY.

The runner is `Term_JP_SEC`'s, `--cython` and `--build DIR` among its options; they run the
compiled model from the model's C step on, and until then `--cython` stops with the
library's `build_sec_cy.py`'s message that the model has no `sample_sec.py`.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the first month of the terminal age, where every life still in force dies.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  anniversary that keys every contractual value, `policy_year(t) = duration(t) + 1`, the
  lapse table's key, and `age(t) = age_at_entry() + duration(t)`, the mortality table's.
  `end_mth()` is `WholeLife_JP_S`'s frame from issue on that clock, `12 (ω − x) + 1`, the
  policy month cover ends at. `BasicTerm_SE` reaches the same numbers by adding one a
  month, a recursion as long as the frame; the closed form needs no such chain of calls.

The contractual values keep `WholeLife_JP_S`'s **anniversary key** `d`, `d = 0` at issue:
`prosp_val_pp(d)`, `cv_pp(d)`, `reserve_pp(d)` and their companions are closed forms of
`d`, on the point's own basis, and carry no state, so they are what `WholeLife_JP_S`
computes at every anniversary. The balances on the same key carry state: `loan_pp(d)` and
`loan_apl_pp(d, s)` roll forward from the balances the model point carries, from
`duration_init()`, `d0`, the anniversary on or before the valuation date, and read no
anniversary before it. The first anniversary the projection makes is `anniv_first()`: `d0`
on a point valued on an anniversary, whose events there are month 0's, and `d0 + 1`
mid-year, where `d0`'s are history.

Point 11 is the anchor cell in force 175 months. At `t = 0` it is in policy year 15, at
attained age 44, five months before 払込満了; its frame has 774 rows, `t = 0 … 773`, and
`WholeLife_JP_S` projects the same months as its rows 175 to 948. Its 低解約返戻金型 value
steps up at the end of `t = 4`, policy month 179, and the cliff's surge falls at `t = 5`.
Point 23 is the ordinary APL point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 962 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the anniversary months a 年払 premium, a premium default and an APL advance fall in; the continuation tests, the draw and the loan-excess test at each anniversary; 払込満了, the step in the value and the cliff's surge; the 払済保険 conversion; the last month of a dividend year; renewal commission in policy years 2 to the last a premium is due; the elapsed month a surrender is paid the value of; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)`; `i_loan`, applied to every balance from the valuation date on |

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
`WholeLife_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the paying count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table; and `result_pols()`, which
gains `pols_new_biz`. `WholeLife_JP_S` charges acquisition and the initial commission on
the count in force at `t = 0`, which on such a point is the count issued, so the two agree
at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `WholeLife_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the
basis fixed at issue and three columns of opening state; the 自動振替貸付 (*jidō furikae
kashitsuke*, APL) cohorts go in a companion, `apl_cohort_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event. An event that falls
at the valuation date itself is month 0's, the projection's first, made at the References
and the tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued on an anniversary, that
anniversary's premium, premium default, continuation test and advance, draw, loan-excess
test and conversion are month 0's. Each column is what the policy has had, never re-derived
from a Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0; for any other, its issue month | the paying policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `i_cv`, `acq_dedn_rate`, `i_std` | annual rates; a share of the sum assured | issue | the cash-value basis the 算出方法書 fixes at issue, the point's own, `WholeLife_JP_S`'s References on every generated row (JPLIB-SEC-PLAN.md H3, §9 item 11) |
| `loan_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its draw | the 契約者貸付 of the paying cohort, interest to that anniversary capitalised, the balance `WholeLife_JP_S` nets the year's benefits off |
| `loan_pp_init` | yen per policy, 0 or more | the start of month 0 | the same balance with that anniversary's draw added, mid-year in the draw's year; on an anniversary the two are equal |
| `pua_sum_assured_init` | yen per policy | the conversion | the 払済保険金額, present only where the 払済保険 conversion was made before the valuation month, and blank elsewhere, where any conversion is the projection's |

The companion `apl_cohort_sec.csv` is keyed `(point_id, s)`, `s` the anniversary a premium
default moved the cohort onto the APL at. It holds, for each point in force that can hold a
cohort, one row for each anniversary it reached before the valuation month on which a
premium was due, `s = 0 … min(anniv_first(), prem_end()) − 1`, including a cohort already
exhausted, whose count is 0: `WholeLife_JP_S` keys each cohort by its entry and never
averages, since the APL exhausts at a duration that depends on when its loan started.

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `s` | whole anniversaries, `12 s` below `duration_mth` | — | the cohort's entry anniversary |
| `pols_apl_init` | policies, 0 or more | the start of month 0 | the cohort's count, `WholeLife_JP_S`'s `pols_apl_in(d, s)` |
| `loan_apl_pp_prev_anniv_init` | yen per policy, 0 or more | the anniversary on or before the valuation date, before its advance | the cohort's APL balance, `loan_apl_pp(d0, s)` |
| `loan_apl_pp_init` | yen per policy, 0 or more | the start of month 0 | the same with that anniversary's advance added, mid-year; on an anniversary the two are equal |

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which
record where the generator took each shipped row from, it never reads, and an
administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the eight in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a flag, `low_cv`, `apl_elected` or
`dyn_lapse`, that is not 0 or 1, since `WholeLife_JP_S` reads each with `bool`, and `bool`
of a blank is True; a `sex` or a `dividend_type` it does not know; an issue age, a premium
term, a conversion year or a loan year that is not a finite number below `2**53` in size; a
conversion or loan year of 1, the policy year of issue; a sum assured off the contract's
band, ¥2,000,000 to ¥50,000,000 in units of ¥1,000,000, and a premium of 0 or less; a
premium term off the contract's menu, 終身払, 5, 10, 15, 20 years to an issue age of 75, or
to an age from 50 to 80 at least 10 years on, a 5-year term below ¥10,000,000
(`product-spec.md`); a suppression factor outside 0 to 1, or other than 1 on the ordinary
form; a default rate, a loan utilization or a cliff surge outside 0 to 1, and a mortality
factor that is not a finite number, 0 or more; a basis rate that is not a finite number,
0 or more, since no 算出方法書 of the product's took a negative rate and at one the value can
pass the sum assured, or an acquisition deduction outside 0 to 1; a balance that is not a
finite number, 0 or more; a point not yet in force carrying a balance, a pair apart on a
point valued on an anniversary, a 契約者貸付 before its draw, a year-opening balance in the
draw's year other than 0, or a pair apart after it; a 払済保険金額 missing where the
conversion came before the valuation month, or present elsewhere; and a 契約者貸付 drawn
before a 払済保険 conversion, which the conversion would buy net of, and which would then be
tested again against a value already net of it, `WholeLife_JP_S`'s own defect
(JPLIB-SEC-PLAN.md §6.3).
`Data.apl_cohort()` refuses a cohort without one of its columns, a key that is not a whole
number, a point the table lacks or that does not elect the APL, a cohort twice, an entry
anniversary below 0 or at or after the valuation month, a value that is not a finite
number, 0 or more, and a pair apart on a point valued on an anniversary. Each assumption
table is checked before a value of it is read.

`proj_len()` refuses what depends on the projection's References or on the product's
rules, which `Data` cannot read, naming the point:

- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 80 [S5]. `WholeLife_JP_S` projects an issue age of 81, and below
  the table's first age raises `KeyError`;
- a point whose cover ended at or before the valuation date;
- a Reference off its domain, on the points that read it: `i_loan` not a finite number,
  on every point, since every point reads it (the 契約者貸付's roll reads it at a balance of
  0, which a NaN or an infinity turns to NaN past the first anniversary the projection
  makes, and every benefit net of the balance with it, where `WholeLife_JP_S`'s floors read
  each as 0); `i_loan` outside 0 to `i_loan_max`, the 年8% the 約款 caps it at, on a point
  with the APL or a loan; a loan cap outside 0 to 1 on a loan point; a non-finite
  `lapse_beta` or `lapse_dyn_cap` on a dynamic-surrender point, whose clamp keeps no NaN in
  either order; and a `div_period` that is not a whole number of years above 0, or a
  `div_spread` outside 0 to 1, on a dividend point. `div_period` is a float, so that 2.5 is
  refused rather than read as a five-year period cut short;
- APL cohorts other than one for each entry anniversary the point reached on which a
  premium was due, `0 … min(anniv_first(), prem_end()) − 1`, on a point in force that can
  hold a cohort, and none elsewhere: `prem_end()` is a rule of the product;
- a mid-year history the contract does not give: an APL cohort in force whose balance
  entering month 0 is not, to a cent, the year-opening balance plus the premium advanced at
  that anniversary; an APL cohort in force whose year-opening balance and that advance
  together pass the unsuppressed value at the next anniversary by more than a cent, which
  the continuation test it passed at that anniversary would have refused at any loan rate
  from 0 to 8%, under the clawback or without it; a cohort entered at that anniversary
  whose year-opening balance is not 0; a draw at that anniversary above the elected share
  of the value there, to a cent, since the cap it was made under is history no Reference
  gives; and a paying cohort in force whose 契約者貸付 at that anniversary exceeds the value
  there, which the loan-excess test made there would have ended. The rate the balances
  grew at before, and the continuation tests already made, are history too, and are not
  checked against today's References;
- a 払済保険金額 carried that is not, to a cent, the value the conversion buys on the point's
  own basis, `CV(p − 1) / A(x + p − 1)`.

## The model points

No row of `model_point_table_sec.csv` or of `apl_cohort_sec.csv` is typed by hand. Every one
is generated from `WholeLife_JP_S` and its table by `tests/jp_sec_support.py`, from the
`WholeLife_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so
an edit to a `WholeLife_JP_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py WholeLife_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `WholeLife_JP_S`'s worked example, its forms, premium terms and modules |
| 11 | derived | S point 1 at S month 175 | the anchor cell five months before 払込満了: the step and the cliff's surge in the frame |
| 12 | derived | S point 1 at S month 180 | the anchor cell at 払込満了: the cliff's surge at `t = 0` |
| 13 | derived | S point 5 at S month 30 | the suppressed APL point mid-year, three cohorts carried, the third entered at the anniversary opening the year |
| 14 | derived | S point 5 at S month 167 | the same late in its premium term: fourteen cohorts carried, nine in force |
| 15 | derived | S point 6 at S month 168 | the ordinary APL point on the anniversary its first cohort exhausts, at `t = 0` |
| 16 | derived | S point 7 at S month 474 | the loan point mid-year in its draw's year: ¥3,147,761 drawn at anniversary 39, carried |
| 17 | derived | S point 7 at S month 624 | the loan point on the anniversary its loan outgrows the value: the paying cohort leaves at `t = 0` |
| 18 | derived | S point 4 at S month 108 | the conversion point on its conversion anniversary: the conversion at `t = 0`, at today's basis |
| 19 | derived | S point 4 at S month 115 | after the conversion: the 払済保険金額 of ¥4,700,513.07 carried |
| 20 | derived | S point 9 at S month 59 | the dividend point in the last month of its fifth policy year: a dividend at `t = 0` |
| 21 | derived | S point 8 at S month 178 | the dynamic-surrender point before its cliff |
| 22 | derived | S point 1 at S month 948 | the anchor cell in its terminal month: a one-row frame |
| 23 | future | S point 6, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the paying count `WholeLife_JP_S` carries into that
month, its `pols_if_pay(d)`, and its state what S carries there, so the row continues the S
projection from there: point 11 opens with 0.711815 policies. Its `policy_id` is the S row's
with the month appended, `WL-JP-0001-M175`, and a future row's carries the months to issue,
`WL-JP-0006-F13`. Row `t` of a generated point is month `t + source_mth` of its S point. The
companion holds 31 rows: three cohorts for point 13 and fourteen each for points 14 and 15.

## Counts and timings

`pols_if_init()` is the paying count in force at the valuation date: `policy_count` for a
point already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue
month, the month with `duration_mth(t) = 0`, and 0 in every other. Two strands carry the
count, as in `WholeLife_JP_S`: the paying cohort, `pols_if_pay(t)`, and the APL cohorts,
`pols_apl_in(t, s)`. A cohort carried in opens at `t_entry()` from `pols_apl_init(s)`; one
entering in the frame opens from the month's defaults at its entry month,
`12 s − duration_mth_init()`. `pols_if_at(t, timing)` keeps `WholeLife_JP_S`'s four timings
and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  the paying cohort, `pols_if_init()` at `t_entry()`, and every APL cohort that entered at
  an earlier anniversary; carried into `t = proj_len()`, where it is the survivors of the
  terminal month, 0, as `WholeLife_JP_S`'s `pols_if(proj_len())` is;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths, before its surrenders;
- `"BEF_SPIKE"`, after its ordinary surrenders, before the cliff's surge;
- `"AFT_DECR"`, the end of the month.

Any other timing raises, and so does a kind of claim other than `"DEATH"` and `"LAPSE"`.
The paying cohort carried into month `t` is month `t − 1`'s, less its defaults, taken
through the month's decrements in one product, in `WholeLife_JP_S`'s order, so the chain of
calls from month `t` back to `t_entry()` is one cell a month, where `WholeLife_JP_S`'s runs
two; each APL cohort's runs one a month back to its entry. The value construction's age
recursions, `epv_death(y)` and `annuity_due(y, n)`, are loops in one cell, the same
products in the same order. On a model just read, at the longest cover the contract writes,
1,177 months from issue at 15 to the female terminal age, a cold `net_cf` in the last month
runs 9 cells deeper than one a month back to `t_entry()`, the cumulative exits 12, and an
APL cohort's chain 3; `WholeLife_JP_S`'s cold `net_cf` runs 2,359 deep.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_lapse(t) + pols_apl_exit(t) + pols_loan_exit(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The checks' tolerances scale with the count on the books,
`max(pols_if(t_entry()), 1)`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `WholeLife_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have.

## Departures from WholeLife_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
balance and search that ran the anniversary key back to issue starts from the opening
state, and each recursion opens at `t_entry()`. Twenty-one cells are new, and one of
`WholeLife_JP_S`'s, `apl_entry_years`, is replaced by `apl_entry_count`. The twin identity
compares every cell the two share on the twins of `WholeLife_JP_S`'s points.

| Cells | `WholeLife_JP_S` | `WholeLife_JP_SEC` | Why |
|---|---|---|---|
| `duration`, `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 (ω − x) + 1`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's issue ages, past cover, on a Reference off its domain, on cohorts not whole and on a history the contract does not give | The frame starts at the valuation date |
| `pols_if_pay`, `pols_if_at`, `pols_if_init`; `pols_new_biz`, new | two cells a month from the issued 1.0 at `t = 0` | one cell a month from `t_entry()`, reading the month before first; `pols_if_init()` the paying count in force; `"BEF_NB"` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_apl_in`, `pols_if_apl`, `pols_apl_exit_at`, `pols_apl_carried`; `pols_apl_init`, new | cohorts entering at policy month `12 s`, compared with `t` | cohorts carried open at `t_entry()` from the companion, the rest at month `12 s − duration_mth_init()`; exhaustion compared on the policy clock | The APL cohorts carried in |
| `apl_entry_years`, replaced by `apl_entry_count` | a `range` of entry anniversaries | its length, an int, 0 where no cohort can be in force | A range is no value a compiled cell returns |
| `apl_active` | elected and a default rate above 0 | or a cohort carried | A point whose defaults have stopped still carries its cohorts |
| `loan_pp`, `loan_apl_pp`; `loan_pp_prev_anniv_init`, `loan_pp_init`, `loan_apl_pp_prev_anniv_init`, `loan_apl_pp_init`, new | rolled forward from issue at today's `i_loan` | from the balances carried, from `d0`, and at `anniv_first()` the balance entering month 0 with a year's interest mid-year | Every balance is history (K14) |
| `loan_fail_year`, `apl_fail_year`, `apl_advances`, `loan_fail_month`, `apl_fail_month` | searched from issue, or from the entry; the month `proj_len()` where none fails | from `anniv_first()`; the month `end_mth()` where none fails | A test made before the valuation month is history, not made again at today's rate (D6) |
| `pua_sum_assured`; `pua_sum_assured_init`, `pua_held`, new | the value at the conversion net of the loan, over `A(x + p − 1)` | the column, where the conversion came before the valuation month | The 払済保険金額 is fixed at the conversion |
| `i_cv`, `acq_dedn_rate`, `i_std` | References | cells reading the point's columns | The basis is fixed at issue, and a block holds several vintages (K17) |
| `epv_death`, `annuity_due`, `epv_death_std`, `annuity_due_std` | recursions to `ω + 1` | loops in one cell, the same products in the same order | No chain of calls a hundred levels deep under the first value read (R2) |
| `mort_rate_at_age`, `omega_age`, `lapse_rate_base` | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read outside the table refused by name | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `default_rate`, `premiums`, `dividends`, `lapse_spike_rate`, `lapse_dyn_factor`, `claims` | `t % 12`, `(t + 1) % 12`, `t == 12 m`, `t + 1` | the same tests of `duration_mth(t)` | Each event falls in a policy month |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date | Unit costs in valuation-date yen |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)`; renewal commission in cover | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_dyn_factor`, `default_rate`, `pols_*`, `premiums`, `dividends`, `expenses`, `commissions`, `claims` | unguarded: no `WholeLife_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `lapse_dyn_factor` 1 | Before issue S raises `KeyError` below the issue age, fires a default and reads negative anniversaries |
| `pols_apl`, `pols_apl_exit` | `sum()` of the cohorts, the int 0 where there are none | the float 0.0 there | A cell returns one type in every month |
| `pols_exit_cum`, `check_decrement_sum_resid` | from `t = 0`, `pols_if(0)` | from `t_entry()`, `pols_if(t_entry())` | No month before the books open is read |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_loan_roll_fwd_resid`, `check_loan_roll_fwd` | from `d = 0`, at month `12 d` | from `anniv_first()`, at month `12 d − duration_mth_init()` | The roll the projection makes |
| `check_pols_roll_fwd`, `check_decrement_sum`, `check_net_cf` | `roll_fwd_tol` and `val_tol` absolute | the same times `max(pols_if(t_entry()), 1)` | The residuals are rounding on that many policies |
| `result_val` | from `d = 0` | from `d0` | No anniversary before the valuation date is read |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `div_period` | the int 5 | the float 5.0, refused where not a whole number above 0 | A count of years read as a float by the compiled model |
| `pol_val_pp`, `pol_val_base_pp`, `pua_sum_assured`, `claims`, `check_reserve_identity_resid` | each floor at 0 written `max(0.0, x)`, and the reserve identity's cap `min(SC, x)` | `max(x, 0.0)` and `min(x, SC)`, the value first | A NaN reaches the checks, where `max(0.0, NaN)` is 0; the order moves no number. The death benefits' floors bind nowhere the model accepts: at a basis rate of 0 or more the value never passes the sum assured, and every balance is held within the value, by the loan-excess and continuation tests and, carried in, by the history rules; the tests hold them with the sum assured in force put to 0 |

`WholeLife_JP_S`'s own defects are kept rather than fixed, so that the twin identity and the
splice hold without exemptions (JPLIB-SEC-PLAN.md §6.3): a draw or an advance goes
un-netted from the benefits of the year it opens; a default on the first premium leaves
with nothing after acquisition was charged on it; and an APL point that converts moves
every cohort onto the paid-up sum. A loan drawn before a conversion, which `WholeLife_JP_S`
nets twice, and a blank flag, which it reads as True, are refused here by `Data`,
`WholeLife_JP_S` left as it is.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`WholeLife_JP_S`'s ten points, every cell `WholeLife_JP_S` caches agrees with this model's
at the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_whole_life_jp.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`"BEF_DECR"` count, new business enters once, and nothing happens before issue.

`tests/test_whole_life_jp_sec.py` holds the rest:

- **The splice**: each S point and six variants, restated in force at months that straddle
  the product's events — the first anniversary and cohort, an exhaustion, the dividend, the
  conversion, the cliffs, the dynamic surrender, the draw and the loan excess, and each
  point's last months — continues its S projection from there, in every cell, the
  anniversary-keyed state from the anniversary on or before the valuation date, with
  expense inflation at 0. The variants add a 終身払 APL point issued female at 15, with up to
  44 cohorts in force, the APL with a conversion and with a loan that outgrows its value, a
  female APL point, mortality past its cap, and dynamic surrender with the APL.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each premium shape, and no cell
  a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count and every
  cohort's scaled by 2.5 scaling every flow and moving no per-policy value, and the checks
  closing on ten billion policies.
- **Validation**: each malformed table, companion or assumption table refused by name, each
  bound of the contract refusing the value just past it, cohorts not whole, a history the
  contract does not give, each Reference off its domain, and every state `WholeLife_JP_S`
  reaches accepted in force, at the shipped rate, the splice's and the 約款's 8% ceiling.
- **Regeneration**: the committed table and companion are what the generator makes of
  `WholeLife_JP_S` today.
- **History**: the 契約者貸付 and each APL balance read and not recompounded, at another loan
  rate; a continuation test made before the valuation month left made, and one at it made
  at today's 8%; the cohort counts and the 払済保険金額 read; the basis the point's own.
- The cap on mortality binding in both models, a NaN that reaches a cap staying NaN, a NaN
  residual failing its check, the clawback switched off; the values outside cover; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.
