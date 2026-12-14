# In-Force Implementation Notes

**Status:** Draft, 2026-12-14. `Annuity_JP_SEC` is [`Annuity_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their deferral or their payout, and policies to be
written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what
running in force changes. The suffix adds lifelib's letters to `S`: `E` for in force, as
in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the
model's next step adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Annuity_JP_S` on another time axis, and it reads `Annuity_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, the 死亡給付金
> as cumulative premiums paid, the 解約返戻金 capped at that same amount, the unavailability
> of surrender from the 年金支払開始日, the unconditional 確定年金 instalments, the 年金の一括払
> factor table, the 自動振替貸付 interest ceiling and the conditions of the 税制適格特約, which
> [`model.md`](model.md) cites; nearly everything quantitative is a **[std]**
> standardization, and the mortality basis is a documented proxy anchored to quoted rates,
> not a published table. Replace the assumption tables with company data, and the mortality
> basis with a licensed one, before drawing any conclusion from the numbers.

## Run it

```bash
python products/individual_annuity/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/individual_annuity/run_sec.py 12         # point 12: the anchor cell at its switch
python products/individual_annuity/run_sec.py --block    # every model point, summed row by row
```

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `Annuity_JP_S`'s
point 1's, with the policy counts and values behind them. Three lines to the same thing for
point 12:

```python
import modelx as mx
model = mx.read_model("products/individual_annuity/Annuity_JP_SEC")
model.Projection[12].result_cf()
```

`Projection` takes a `point_id`, as `Annuity_JP_S`'s does, until the model's C step indexes
it by position. `result_cf()` has `Annuity_JP_S`'s columns — `pols_if`, `premiums`, the
four claim lines `claims_annuity`, `claims_death`, `claims_lapse` and
`claims_commutation`, `expenses`, `claim_expenses`, `commissions`, `policy_loans` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts and values behind it on the same rows:
`Annuity_JP_S`'s columns, the count, the annuitant's survival, the deaths, lapses,
commutations and maturities, the two rates in their annual and monthly forms and the fund,
death benefit and surrender value at the month, with `pols_new_biz`, the policies issued
in the month, second.

For a point in force the runner prints, beside its frame, where it stands at the valuation
date, in its deferral or its payout, its policy year, its attained age and its count; the
basis it was issued on, the deferral and payout 予定利率 and the 契約者貸付's rate; and the
state it opens with: the annuitant's survival, the 保険料積立金 at the anniversary, or on a
point past the switch the fund at the switch, `av_pp(n_y)`, and each of the APL balance,
the loan, the dividends accumulated, the 基本年金額 and the survival at the switch that the
point holds.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue, or one whose policies have all left, stops
the run before anything is printed. Everything it prints is ASCII: the product is "kojin
nenkin hoken (individual annuity)", the payout forms "kakutei nenkin (annuity-certain)" and
"whole-life annuity with a guarantee", and amounts are in JPY.

The runner is uklib's, `--cython` and `--build DIR` among its options; they run the
compiled model from the model's C step on, and until then `--cython` stops with the
library's `build_sec_cy.py`'s message that the model has no `sample_sec.py`.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`, the
  completed policy years, so `age(t) = issue_age() + duration(t)`, the attained 保険年齢,
  stepping on the 契約応当日, at which both mortality tables are read, and the lapse table's
  segment and step. `end_mth()` is `Annuity_JP_S`'s frame from issue on that clock, the
  policy month cover ends at: `12 (n_y + k)` on the 確定年金, the month after the last
  instalment's year, and `12 (ω − x) + 1` on the 保証期間付終身年金, its last month the first
  of the payout table's terminal age, 122 male and 126 female. `BasicTerm_SE` reaches the
  same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 12 is the anchor cell in force 420 months, at its 年金支払開始日. At `t = 0` it is in
policy year 36, at attained age 65, and its frame has 120 rows, `t = 0 … 119`;
`Annuity_JP_S` projects the same months as its rows 420 to 539. Point 30 is the 契約者貸付
point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on
the books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 553 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| both mortality tables at the attained age; the lapse table by completed policy years, its 据置期間 segment and its zero in the year before the switch; the 年払 premium on each anniversary of the 保険料払込期間; the 死亡給付金 and the 解約返戻金 with its 解約控除 at the elapsed policy month; the switch at `n = 12 n_y`, where the mortality table, its best-estimate factor and the maintenance level change and the commutation is taken; the instalments at `n`, `n + 12`, …; the guarantee's end; the 自動振替貸付's anniversaries, the 契約者貸付's draw at anniversary 20 and the dividends' crediting; renewal commission from the second policy year; the end of cover | expense inflation, `(1 + π)^(t // 12)` on the maintenance charge, ¥4,000 a year a policy in deferral and ¥2,000 in payout |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike (D7); there is no
scenario table and no mortality improvement, so nothing else moves with the calendar.
Acquisition, ¥30,000 per policy issued, and the initial commission, 40% of a year's premium
per policy issued, are charged in the issue month and not inflated, as in
`basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Annuity_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Annuity_JP_S` charges acquisition and the initial commission on its count
at `t = 0`, which on a point issued then is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Annuity_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, the
basis the contract was issued on, and seven columns of opening state, each a scalar. Each
state is measured at the **valuation instant**, the start of month 0, before any month-0
death, lapse, commutation or payment: what `Annuity_JP_S` carries into the month the point
is valued at. An event that falls at the valuation date itself is month 0's, the
projection's first, made at the References and the tables of the valuation date, as it is
on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on
the anchor cell valued at its switch, point 12, the 基本年金額 is struck in month 0 and
the first instalment paid at `t = 0`; on the point without a 据置期間 valued at its last
premium, point 16, that premium is month 0's; and on the APL point valued at its 96th month,
point 24, the whole in force lapses in month 0. Each column is what the policy has had,
never re-derived from a Reference or a table, which is an assumption from the valuation
date on, so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force, `Annuity_JP_S`'s `pols_if(d)`, the contracts with an obligation open, on both forms; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `int_rate_defer` | a rate a year, 0 or more | the deferral 予定利率 the contract was issued on, at which the 保険料積立金 accumulates |
| `int_rate_payout` | a rate a year, 0 or more | the payout 予定利率 the contract was issued on, at which the 基本年金額 is struck and the life annuity's factor discounts |
| `loan_rate` | a rate a year, 0 or more | the 契約者貸付's rate the contract was issued on |
| `lives_if_init` | a share, 0 to 1 | the annuitant's survival from issue entering month 0, which weights no flow in deferral and only as a ratio in payout; 1 on a point not yet in force, and 0 on a point in payout inside its certain period or guarantee whose annuitant has died |
| `av_pp_prev_anniv_init` | JPY per policy | the 保険料積立金 at `d_0`, the anniversary on or before the valuation date, before its premium; on a point in payout the fund at the switch, `Annuity_JP_S`'s `av_pp(n_y)`, before the 契約者貸付 and the 自動振替貸付 are taken from it, that is the 年金原資 plus those balances, which `av_at_m`'s interpolation reads through the first payout year and the loan as its cap in payout; on every row, 0 at `d_0 = 0` |
| `apl_bal_init` | JPY per policy, 0 or more | the 自動振替貸付 balance at `d_0`, on a point with the APL valued at its first anniversary or later; blank elsewhere |
| `loan_pp_init` | JPY per policy, 0 or more | the 契約者貸付 at `d_0`, on a point with the loan valued after its draw at anniversary 20; blank elsewhere, a draw at the valuation date being month 0's |
| `div_acc_pp_init` | JPY per policy, 0 or more | the 契約者配当 accumulated at `d_0`, the declared-rate history behind the 基本年金額, on a point valued at its first anniversary or later and at or before the switch; blank elsewhere |
| `annuity_amount_pp_init` | JPY a year per policy, 0 or more | the 基本年金額 struck at the switch, on a point valued after it; blank elsewhere, a point valued at the switch striking it in month 0 |
| `surv_to_payout_init` | a share, above 0, at most 1 | the annuitant's survival to the switch, on a life-form point valued after it inside its guarantee, where the count's ratio `max(1, L(t) / L(n))` reads it; blank elsewhere |

Each of the last five is present exactly where a formula reads it, and blank everywhere
else. The fund is held on every row, 0 at `d_0 = 0`, as Endowment's and WholeLife's loan
columns are 0 before their first anniversary: in payout, whether a formula reads it turns on
the tables as well as the point, `av_at_m`'s interpolation reading it through the first
payout year, and the loan's cap at each anniversary past the draw the frame reaches, on a
point with the loan, where the pricing table's draw year and the payout table's terminal age
put them, so that its presence cannot follow the point alone, as the five columns' does.
`d_0` is `duration_init()`, `max(duration_mth, 0) // 12`, and the four balances carried from
year to year, the fund, the APL, the loan and the dividends, are based there: at and before
`d_0` each is the balance the model point holds, and no earlier anniversary is read. A point
in payout needs no 年金原資, F, no factor and no commuted value, which `Annuity_JP_S` reads only
at the switch. On a point valued after the switch `annuity_fund_pp()` is NaN, and so is
`div_acc_pp(s)` at every anniversary from 1, the declarations behind the 基本年金額 being history
the point does not hold; no formula reads either. The opening state would give the fund at
the switch where F is meant, wrong wherever a loan or the APL stood at the switch, and F
cannot be rebuilt, the loan at the switch not being held. Past the guarantee the count's
ratio reads `lives_if_init`, so that `policy_count` stays `Annuity_JP_S`'s count. No column
holds the payments to date, which nothing reads, nor the attained age, which the 契約応当日
steps.

**The basis fixed at issue.** `Annuity_JP_S` reads the deferral 予定利率, the payout
予定利率 and the 契約者貸付's rate from its pricing table, on the current issue cohort. A
contract keeps the rates it was issued on, and they move by cohort: the deferral rate moved
from 0.60% to 1.00% in 2025 [S8] and is banded by the years to annuitisation [S5], and the
loan rate goes by cohort [S11]. At 1.00%, a 0.60% contract's 年金原資 and 基本年金額 are
8.5% to 13.8% high. So each point carries its own, read by `int_rate_defer()`,
`int_rate_payout()` and `loan_rate()`; the three rows of the pricing table are
`Annuity_JP_S`'s alone, and the generator copies each twin's to the rows derived from it.
`rate_new`, the new-business rate the dynamic lapse compares with the deferral rate, stays
the point's one flat rate, as in `Annuity_JP_S`.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which record
where the generator took each shipped row from, it never reads, and an administration
extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the columns a formula or a check reads; a
`point_id` that is not a whole number below `2**53` in size, read by its value, so that a
label written `3.0` is 3, naming every label at fault, or one twice; a `policy_id` that is
not text; a count that is not a number, zero or more, or that is 0 on a point in force,
whose policies have all left and owe nothing; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, the horizon itself refused when it is not a finite, whole number
of months, 0 or more; a flag, `tax_rider`, `apl_on` or `loan_on`, that is not True or False,
or 0 or 1, since `Annuity_JP_S` reads each with `bool`, and `bool` of a blank or of the text
"0" is True; a sex but M or F, and a payout form but `certain` or `life_guar`; an issue age,
a premium term, a 据置期間, a start age, a payout term or a guarantee that is not a whole number
below `2**53` in size, which `Annuity_JP_S` reads with `int`, so that 30.6 would be 30; a
start age that is not the issue age plus the premium term and the 据置期間; a premium term, a
据置期間 or a guarantee below 0, and a payout term below 1, where the certain factor divides by
0; a premium that is not a number above 0, a death-benefit ratio or a commutation rate
outside 0 to 1, a dividend rate that is not a number, 0 or more, and a `rate_new` that is
not finite; the 税制適格特約 claimed where its conditions fail [S1]; a payout past the payout
table's terminal age for the sex, on either form, and a start age past the deferral table's;
a rate of the basis that is not a finite number, 0 or more; and an opening state no policy
can have: a survival outside 0 to 1, not 1 on a point not yet in force, or 0 on a point
valued at or before the switch or past its guarantee; a fund that is not finite, or not 0 at
`d_0 = 0`; and each of the five other columns blank where a formula reads it, outside its
range there, or present where none does, with the survival at the switch no less than the
survival at the valuation date, survival only falling.

`Data` also checks each assumption table before a value of it is read: each key read by its
value, so that an age written `35.0` is age 35, whole, below `2**53` in size and unique; the
mortality table's ages running one row an age from each table and sex's first to its last,
without a gap, and the anchor table's terminal ages at most one past them and its three
payout anchors a sex each, the graduation check's Makeham fit; those anchors at three
distinct ages, equally spaced, their forces of mortality rising or falling strictly, in a
ratio other than 1, and the law through them finite, with `B c^x` and the rate it gives, at
each age the check reads; the death-cover anchors holding the table's first age and one at
or past its last, and the death-cover rate above 0 at each anchor whose log the check takes;
the lapse table's three segments each holding year 0; every item the projection reads
present in the pricing and expense tables, each value finite and in its domain; and the
commutation factors running from one remaining instalment, without a gap. Every fault is
named from the file, the column and the lines it is on, and a value that is blank, text,
infinite or outside its range is refused whether or not a point reads it. A read below a
mortality table's first age is refused by the one projection cell that reads the table,
naming the point, where `Annuity_JP_S`'s lookup raised a bare `KeyError`.

The graduation check's domain is `Annuity_JP_S`'s defect, refused in this model only
(JPLIB-SEC-PLAN.md §9 item 7). Where its fit or its check would raise, naming nothing,
`ZeroDivisionError`, `OverflowError`, `TypeError` or `ValueError`, or would fit a law
through ages it does not take, its check passing, `Data` refuses the anchors by name before
a point reads them, and on no input on which `Annuity_JP_S`'s projection and its checks run
correctly on every point it projects, but one: a law whose `B c^x` is an infinity and whose
rate is a true 1, which only an age past 190 can give, where `omega_age_max` is 126. The
graduated rate stays a formula of its age in its cell, as `Annuity_JP_S`'s.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot
read, naming the point, in this order:

- first, on every point, a bound of the contract, `issue_age_min`, `issue_age_max`,
  `annuity_start_age_min` or `omega_age_max`, that is not a whole number, since at NaN or
  an infinity it would bound nothing, each printed as the float it is; and `roll_fwd_tol`
  when it is not a finite number;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 55, where `Annuity_JP_S` raises a bare `KeyError` below the death
  table's first age, 18; an annuity start age below `annuity_start_age_min`, 50, the payout
  table's first age; and a payout table whose terminal age for the sex is above
  `omega_age_max`, 126. So no frame runs past the end of the contract's longest cover:
  from an issue age of `issue_age_min` or more, at most 1,273 months, the life form issued
  at 20 to the female terminal age, which the compiled model's `t` cache will be sized
  from;
- a point whose cover ended at or before the valuation date;
- a point whose every policy left before the valuation date: one valued after the switch
  that commuted in full, and one with the APL valued after an anniversary inside the
  保険料払込期間 at which its balance was above the 解約返戻金, so that the whole in force
  lapsed in that anniversary's month, the test `lapse_rate` makes, in its order; on the
  anniversary itself the lapse is month 0's, and the point is projected;
- a 契約者貸付 above the value it is capped at, which `Annuity_JP_S` never reaches: above the
  解約返戻金 at `d_0` in deferral, or in payout above the fund at the switch, `av_pp(n_y)`,
  before the balances are taken from it.

Expense and commission levels and expense inflation are not refused there: `Data` holds each
finite, and a rate whose power passes the largest float, expense inflation or the payout
予定利率, raises Python's `OverflowError`, as `Annuity_JP_S`'s power does. The graduation
check's powers of `c` and its exponential `Data` holds finite at every age the check reads.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Annuity_JP_S` and its table by `tests/jp_sec_support.py`, from the `Annuity_JP_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to an
`Annuity_JP_S` row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Annuity_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Annuity_JP_S`'s worked example, the anchor cell, a male aged 30 paying ¥180,000 a year for 30 years, a 5-year 据置期間 and a 10-year 確定年金 from 65, and its variants: the female 15-year certain point, the point without a 据置期間, the 保証期間付終身年金 from 70, the point commuting in full, the 0.70 death-benefit ratio off the rider, the 自動振替貸付, the 契約者貸付 with a declared dividend, and the anchor cell's life form |
| 10 | derived | S point 1 at S month 125 | the anchor cell past its 解約控除's run-off, its lapse at 3%: a fund of ¥1,778,172 |
| 11 | derived | S point 1 at S month 360 | at its 払込満了: the last premium paid, the 死亡給付金 grown to the whole premium, the lapse at 1% |
| 12 | derived | S point 1 at S month 420 | at the switch: the 基本年金額, ¥638,100 a year, struck in month 0, and the first instalment paid at `t = 0` |
| 13 | derived | S point 1 at S month 431 | in payout, the 基本年金額 carried, the second instalment at `t = 1` |
| 14 | derived | S point 1 at S month 527 | a month before its last instalment, at `t = 1` |
| 15 | derived | S point 2 at S month 200 | the female certain point inside its premium term |
| 16 | derived | S point 3 at S month 168 | no 据置期間: its last premium in month 0 |
| 17 | derived | S point 4 at S month 245 | the life form inside its guarantee, its survival at the switch, 0.886066, carried, and ¥342,300 a year |
| 18 | derived | S point 4 at S month 365 | five months past its guarantee: the count the guarantee's survivors |
| 19 | derived | S point 4 at S month 864 | its last row, the first month of age 122, where the mortality cap binds: one month |
| 20 | derived | S point 5 at S month 120 | at its switch: every policy commuting in month 0 |
| 21 | derived | S point 6 at S month 250 | the 0.70 death-benefit ratio inside its 据置期間 |
| 22 | derived | S point 7 at S month 30 | the APL engaged, with no balance yet |
| 23 | derived | S point 7 at S month 50 | the APL's balance carried, ¥404,352 |
| 24 | derived | S point 7 at S month 96 | the balance, ¥1,426,105, past the cash value: the whole in force lapses in month 0 |
| 25 | derived | S point 8 at S month 241 | a month past its draw: the loan, ¥1,800,000, carried, and dividends of ¥71,553.75 accumulated |
| 26 | derived | S point 8 at S month 425 | in payout, the loan carried at ¥2,569,046 against its cap, the fund at the switch, `av_pp(n_y)` |
| 27 | derived | S point 9 at S month 430 | the anchor cell's life form inside its guarantee, its survival at the switch, 0.912683, carried |
| 28 | derived | S point 9 at S month 541 | a month past its guarantee |
| 29 | derived | S point 9 at S month 1,104 | its last row, the first month of age 122: one month |
| 30 | future | S point 8, 13 months on | to be issued at `t = 13`, more than a year on and off a valuation anniversary |

A derived row's `policy_count` is the count `Annuity_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection from
there: point 12 opens with 0.305526 policies, an annuitant's survival of 0.912683 and a fund
at the switch of ¥6,261,482.08, the 年金原資, no balance standing against it. Its `policy_id` is
the S row's with the month appended, `JP-ANN-0001-M420`, and a future row's carries the
months to issue, `JP-ANN-0008-F13`. Row `t` of a generated point is month `t + source_mth`
of its S point.

No row is read from `Annuity_JP_S` under References of its own. The paths the shipped points
leave unbound take a point's own columns, not References: the 契約者貸付, a declared dividend,
the dynamic lapse and a partial commutation, which the tests' splice switches on on every
point, and six variants of S's points in a copy of S's table, the life form with the APL in
its payout, a guarantee of five years and one of none, the female life form, the dynamic
lapse at its cap and five instalments off the rider. A seventh, on a pricing table that
draws the loan whole, holds the loan at its cap in the 据置期間, which no point's own columns
reach. The mortality cap binds on rows 19 and 29 and on each life-form twin's last row, the
terminal age's rate of 1 times the payout factor, 1.10.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, which
acquisition and the initial commission are charged on. `pols_if_at(t, timing)` keeps
`Annuity_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t`, so 0 in a point's issue month and
  `pols_if(t)` in every other;
- `"BEF_DECR"`, that count plus the policies issued in month `t`, before the month's
  deaths, lapses, commutation and maturity, which `pols_if(t)` returns, on both forms, in
  deferral and in payout;
- `"BEF_LAPSE"`, after the month's deaths, before its lapses;
- `"AFT_DECR"`, the end of the month, after the lapses, the commutation and the maturity:
  `"BEF_NB"` at `t + 1`, so that next month's new business is no part of this month's
  survivors; `Annuity_JP_S`'s deferral product and its payout `pols_if(t + 1)`.

Any other timing raises. The count is carried **per policy counted**, as a share of the
point's `policy_count` that holds no count, `pols_if_frac(t)`, and `pols_if(t)` is
`policy_count()` times it, so a count scaled moves no per-policy value. The share runs
`Annuity_JP_S`'s two chassis joined at the switch. Through the deferral it is
`Annuity_JP_S`'s decrement chain, death before lapse, in its products and order. From the
switch it is a closed form on the share at the switch, less its commutation, read back from
every payout month, times `max(1{guarantee}, L(t) / L(n))` on the life form: the switch's
share is the share at `max(n, t_entry)` on the valuation clock, the switch itself on a
point valued in deferral, and the valuation instant on a point valued in payout, which
holds no share of the switch and needs none. `L(n)` is the survival at the switch: the
annuitant's survival there on a point valued at or before it, `surv_to_payout_init` on one
valued inside its guarantee, and `lives_if_init` past it, where the count is the
guarantee's survivors.

The annuitant's survival `lives_if(t)` opens from `lives_if_init` at `t_entry()` and runs
`Annuity_JP_S`'s chain on the best-estimate monthly rates of each phase; it is 0 before
issue, where `Annuity_JP_S`'s is 1. The 保険料積立金 and the module balances keep
`Annuity_JP_S`'s anniversary index `s` in years, on the policy clock, based at `d_0`: the
fund recurses `Annuity_JP_S`'s three cells a year, `av_pp` through `av_pp_at`'s two
timings, from `d_0` to the switch, and a benefit between anniversaries reads a monthly
companion at the elapsed policy month `u`, `av_at_m`, `surr_charge_at_m`, `cv_at_m` and
`db_at_m`, as in `Annuity_JP_S`.

Called cold on a model just read, each chain runs one cell a month back to `t_entry()`, or
by anniversary back to `d_0`, and a few cells more: at the longest cover of each form,
issued at 20 with every module on, the APL on the life form, now and 120 months on, a cold
`net_cf` in the last month runs 10
cells beyond its chain, the count before new business 8, the APL's balance 7, the count's
share and the dividends 6, the annuitant's survival 5, the loan 4 and the fund 3. The
count's share in payout is a closed form on the share at the switch, so its chain runs from
the switch back to `t_entry()`, and on the life form the survival's, read first as the
ratio's denominator, from the switch back to `t_entry()` and then from `t` back to the
switch. The deepest is the annuitant's survival in the last month of the life form issued
at 20, 1,277 cells; on the certain form deferred to 113, `net_cf` in the last month, 1,126.
The committed points' sweep, every report and check of every point, each column in
ascending `t`, needs a recursion limit of 424, for the life-form anchor's survival, first
read by its first payout month at the switch, 420 months from `t_entry()`, as
`Annuity_JP_S`'s `lives_if(n)` is.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB") = pols_death(t) + pols_lapse(t) + pols_commute(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The annuitant's survival closes on its own deaths, the fund rolls
forward in every policy year from `d_0`, the first the projection makes, each guaranteed
instalment is the 基本年金額 and those due from the valuation date total it times their
number, the 解約返戻金 stays within the 死亡給付金 in every month of the deferral, and the
cash flow statement re-adds to `net_cf` in every month.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Annuity_JP_S`'s own frame
from issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality and lapse rates, the
deaths and lapses, the premium, the death and lapse claims, the expenses, the commissions
and the loan's draw are zero outside cover, before any table or rate is read.

## Departures from Annuity_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` or `d_0` from the opening state, and the count is the
point's count times a share. Sixty-one of `Annuity_JP_S`'s 104 projection cells are
rewritten and four of its eight `Data` cells; seventeen cells of the projection are new, and
nine of `Data`; none of `Annuity_JP_S`'s is gone. The twin identity compares every cell the
two share on the twins of `Annuity_JP_S`'s points, and a cell of `Annuity_JP_S`'s that
this model lacked would fail it.

| Cells | `Annuity_JP_S` | `Annuity_JP_SEC` | Why |
|---|---|---|---|
| `duration`; `duration_mth_init`, `duration_mth`, `duration_init`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t`; `d_0 = max(duration_mth_init(), 0) // 12` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (n_y + k)` or `12 (ω − x) + 1`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a bound not whole, a tolerance not finite, outside the contract's bounds, past cover, after every policy has left and on a loan past its cap | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `int_rate_defer`, `int_rate_payout`; `loan_rate`, new; `loan_pp` | the pricing table's rates on the current issue cohort | the model point's own, read by value | A contract keeps the basis it was issued on (K14) |
| `pols_if_init`, `pols_if`; `policy_count`, `pols_new_biz`, `pols_if_frac`, new | the column at `t = 0`; S's chain in deferral and its closed form on `pols_if(n)` in payout, on the counts | `policy_count()` on a point in force, 0 on any other; `policy_count()` times a share that runs S's two chassis, its switch at `max(n, t_entry)` | Policies in force at the valuation date open the count; new business joins it in its issue month; the per-policy values hold no count |
| `pols_if_at` | three timings; `"AFT_DECR"` S's deferral product and `pols_if(t + 1)` in payout | `"BEF_NB"` added; `"AFT_DECR"` is `"BEF_NB"` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `lives_if`; `lives_if_init`, `surv_to_payout_init`, new | 1 at `t = 0`, from issue | `lives_if_init()` at `t_entry()`, 0 before issue; `L(n)` from the model point on a point valued in payout | The annuitant's survival is history no rate rebuilds |
| `av_pp`, `apl_bal`, `loan_pp`, `div_acc_pp`, `div_credit_pp`; `av_pp_prev_anniv_init`, `apl_bal_init`, `loan_pp_init`, `div_acc_pp_init`, new | based at issue, `s = 0` | based at `d_0`, the model point's balances at and before it; no dividend credited before `d_0` | The five anniversary bases move to the static key `d_0`, the anniversary on or before the valuation date |
| `annuity_amount_pp`, `annuity_fund_pp`; `annuity_amount_pp_init`, new | B struck from F at the switch | the model point's B on a point valued after the switch; F NaN there, and `div_acc_pp` at each anniversary from 1, which no formula reads | The balances at the switch are history such a point does not hold: the opening state would give the fund at the switch where F is meant, wrong wherever a loan or the APL stood there, and F cannot be rebuilt, the loan at the switch not being held |
| `mort_table_name`, `mort_be_factor`, `annuity_pp`, `pols_death`, `pols_lapse`, `pols_commute`, `pols_maturity`, `policy_loans`, `premiums`, `check_annuity_total_resid`, `check_cv_cap_resid` | tests of `t`: the switch at `n`, the anniversaries, the instalments, the guarantee's end, the draw, the frame's last month | the same tests of `duration_mth(t)` | The contract runs on the policy clock |
| `claims` | the 死亡給付金 and the 解約返戻金 at `t + 1` | at `duration_mth(t) + 1`, 0 outside cover | The values are read at the elapsed policy month |
| `inflation_factor` | `(1 + π)^(policy_year(t) − 1)` | `(1 + π)^(t // 12)` | Expense inflation runs on the valuation clock, the maintenance charge in valuation-date yen (D7) |
| `expenses`, `commissions` | acquisition and the initial commission on the count at `t = 0`; renewal from `12 ≤ t < 12 m` | on `pols_new_biz(t)`, per policy issued; renewal from `12 ≤ duration_mth(t) < 12 m` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `mort_rate`, `lapse_rate_base`, `lapse_rate`, `pols_death`, `pols_lapse`, `premiums`, `claims`, `expenses`, `commissions`, `policy_loans`, `check_mort_graduation_resid`, `check_lives_roll_fwd_resid`, `check_cv_cap_resid`, `result_pols` | unguarded: no `Annuity_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read; `result_pols`'s rates and values 0 there, and its values at the elapsed policy month | Before issue `Annuity_JP_S`'s lapse lookup takes the `max` of no step and raises, its mortality reads below the table at issue age 18 and a younger age above it, its survival is 1, the 死亡給付金 and the 解約返戻金 go negative, −¥75,000 at `u = −5`, and an APL point's lapse rate is 1; where cover ends at the loan's draw, the month after it is the draw's month, at a policy year the policy does not have |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol`, and the premium's scale for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `check_fund`, `check_fund_resid` | every policy year from issue | every policy year from `d_0`; True on a point valued in payout; the frame asked first | The projection makes no year before `d_0`; a point in payout carries the amount the fund bought |
| `check_annuity_total` | the guarantee's instalments from the switch, against `g` B | those due from the valuation date, against their number times B | The instalments before the valuation date are history |
| `lapse_rate_mean` | every anniversary of the deferral from issue | those from the first at or after the valuation date | The projection makes no year before it |
| `lapse_dyn_factor`, `surr_charge_pp`, `surr_charge_at_m`, `cv_pp`, `cv_at_m`, `cv_pp_net`, `cv_net_at_m`, `db_pp_net`, `db_net_at_m`, `annuity_fund_pp`, `loan_pp`, `pols_death`, `annuity_due_life_factor`, `pols_if_frac` | `min` and `max` with the bound first, which lose a NaN | the same operands in the same order wherever they are numbers; a NaN that reaches the bound, or the bound that is NaN, kept | A NaN reaches the counts and the claims, and fails the checks |
| `pricing_basis`, `expense_basis`, `omega_age`, `mort_rate_at_age`, `lapse_rate_base`, `commute_factor`, `mort_anchor_ages`, `makeham_coeff` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality table refused naming the point | A blank rate is NaN, a key written as text or repeated a `KeyError` only where a projection reaches it, a step gapped a wrong rate, an anchor outside the graduation check's domain a bare error or a law the anchors do not give |
| `Data.model_point_table`; `Data.mort_ages`, `Data.omega_ages`, `Data.lapse_rates`, `Data.pricing_values`, `Data.expense_values`, `Data.commute_last_year`, new | the tables read as they stand | each checked, the model point table by its rules and each assumption table by its own | `Annuity_JP_S` projects what it should refuse, its third defect below |
| `Data.mort_table`, `Data.mort_anchor_table`, `Data.lapse_table`; `Data.mort_table_rows`, `Data.mort_anchor_table_rows`, `Data.lapse_table_rows`, new | each file read indexed by its keys and sorted | the rows of the file, read once in the order of its lines, indexed and sorted, the value unchanged | Each table's check names the file's lines, which the sorted table has lost |
| `result_pols` | — | `pols_new_biz` added | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `claims`, `pols_death` (S's first defect) | the 死亡給付金 on every death after the guarantee | the same, kept | `Annuity_JP_S` holds the formula; the fix goes to `Annuity_JP_S` first |
| `pols_death`, `pols_commute` (S's second defect) | with no guarantee, the commuted counted as deaths at the switch | the same, kept | As the first |
| `mort_rate`, `pols_if_frac` (S's fourth defect) | lives left at the frame's end at a payout factor below 1 | the same, kept | As the first |

Every `min` and `max` the projection takes keeps `Annuity_JP_S`'s operands in its order
wherever they are numbers, and keeps a NaN that reaches it, so that a check reading it
fails. The mortality cap, `min(q, 1.0)`, takes its bound second, so a NaN rate stays NaN
there as it stands; every other bound is tested for NaN before the `min` or `max` reads it,
`Annuity_JP_S`'s forms losing a NaN there: a NaN 死亡給付金 would otherwise read as no cap
on the 解約返戻金, a NaN survival as the guarantee's 1, and a NaN fall in the count as no
deaths.

`Annuity_JP_S` has four defects this model meets:

1. **The life form pays the deferral 死亡給付金 on every death after the guarantee.**
   `claims(t, "DEATH")` is the 死亡給付金 at the elapsed policy month, `ρ P m` in payout,
   net of the balances, times `pols_death`, which books every death of the guarantee in
   its last month: on point 4, ¥670,306.58 in month 359, and ¥3,112,343.56 over its
   payout against ¥3,496,190.60 of annuity; on point 9, ¥1,649,842.64. No check fails
   and no golden pins it. Both models keep it, so that the twins hold, and the rows past
   the guarantee, 18 and 28, pay it on each death.
2. **With no guarantee and a partial commutation, the commuted are paid as deaths.** At the
   switch the count falls by the commutation, which `pols_death`'s fall reads as deaths,
   so they are paid the 死亡給付金 and no lump sum. Both models keep it; the splice's
   variant without a guarantee, at its switch, holds it.
3. **`Annuity_JP_S` projects what it should refuse.** `tax_rider()` has no caller, so a
   point claiming the rider with five instalments projects; `bool` reads a blank flag, and
   any text in a flag column, as True; a blank `rate_new` is lost in `max(0.0, ·)`; a blank
   dividend rate or death-benefit ratio raises `int(nan)` naming nothing; `int()` truncates
   30.6 to 30; a commutation rate of 1.5 drives the count to −0.153 with every check
   passing; a guarantee past the terminal age pays 58 of 60 instalments while the instalment
   check, summing beyond the frame, passes; and its graduation check, on anchors outside its
   domain, raises naming nothing, `ZeroDivisionError`, `OverflowError`, `TypeError` or
   `ValueError`, or fits a law through ages it does not take and passes. `Data` refuses each
   by name, a model point by the first rule it breaks, on the rows S's run of it leaves, and
   an anchor before any point reads it.
4. **At a payout best-estimate factor below 1, lives are left at the frame's end.** The
   life form's frame ends in the first month of the terminal age, whose rate of 1 takes
   every life at the shipped factor, 1.10; below 1, which the factor's domain accepts, the
   last month's survivors are carried out of the frame with no cash flow after it. Both
   models keep it.

`Annuity_JP_S`'s published fund `av_at_m` falls to 0 over the first payout year from the
fund at the switch, `av_pp(n_y)`, ¥5,739,691.90 at month 421 on the anchor cell, and its
loan compounds on in payout, capped at `av_pp(n_y)`, the fund before the loan and the APL
are taken from it: both are its semantics, kept, a point in payout reading `av_pp(n_y)` from
`av_pp_prev_anniv_init` for both.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Annuity_JP_S`'s nine points, every cell `Annuity_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_individual_annuity_jp.py` holds here with no number copied. It
also holds the family's other rules: every frame opens at `t = 0`, `pols_if` is the
`"BEF_DECR"` count, new business enters once, and nothing happens before issue.

`tests/test_individual_annuity_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the first cash value and the second premium, the
  解約控除 run off, the crossover, the last premium and the 払込満了, the lapse at 0 before the
  switch, the switch, the instalments after it and the last, the guarantee's end and the
  mortality cap at the terminal age, the APL engaging and failing, the loan's draw, its
  first year and its cap, and the dividends — continues its S projection from there, in
  every cell, with the loan, a dividend, the dynamic lapse and a partial commutation
  switched on everywhere and expense inflation at 0. The variants are the life form with the
  APL in its payout, a guarantee of five years and one of none, the female life form, the
  dynamic lapse at its cap and five instalments off the rider; a seventh, on a pricing table
  that draws the loan whole, holds the loan at its cap in the 据置期間. The default run's core
  reaches both sides of the loan's cap on each of its branches.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, the count's share in payout
  from the switch, and no cell a chain recurses through formats a refusal, whose code a
  compiled frame would hold at every level of the chain.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every module on scaling every flow and moving no per-policy value, bit for bit, and
  the checks closing on ten million policies.
- **Validation**: each malformed model point table or assumption table refused by name, a
  row breaking two rules by the first, a `point_id` that is not a whole number below `2**53`
  naming every label at fault, the fund held 0 in the first policy year, and the graduation
  check's anchors outside its domain, its edge accepted and agreeing with `Annuity_JP_S`;
  each range held one float past its edge, each key held below `2**53` and refused at it, a
  key written as a float read as `Annuity_JP_S` reads it, and each table read the same with
  its rows in any order; each bound of the contract refusing the value just past it, the
  terminal age among them; each Reference refused outside its domain, NaN and infinity among
  it, and each whole one refused at a fraction; each state past a policy's leaving, and a
  loan past its cap, refused by the frame; each check failing a residual that is NaN, and
  passing no tolerance that is not a number; every state `Annuity_JP_S` reaches accepted in
  force, but the rows its policies have all left; and the states S's defects take out of
  range, each refused by the first rule it breaks.
- **Regeneration**: the committed table is what the generator makes of `Annuity_JP_S`
  today.
- **History**: each opening column and each rate of the basis read and not recomputed,
  read from S under a pricing table and a dividend of its own, projected at the shipped
  ones and asserted by value, and worked by hand where it departs from what the tables
  give: the fund and the APL's balance at `d_0`, the loan, the dividends and the
  基本年金額 carried, the survival at the switch, and the three rates.
- The policy clock under the premium, the switch and renewal commission; acquisition and
  the initial commission on new business alone; expense inflation on the valuation clock;
  the mean lapse rate over the anniversaries from the valuation date, at both weightings;
  the claims' total in `Annuity_JP_S`'s order; S's defects kept in both models; the
  mortality cap binding in both, the lives left at a payout factor below 1 and a NaN that
  reaches a bound staying NaN; the recursions at their edges; the values outside cover;
  the block; an in-force extract without the generator's columns; the runner; the
  docstrings; and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it.
