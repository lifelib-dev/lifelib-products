# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `VA_KR_SEC` is [`VA_KR_S`](model.md) taught to project from
a valuation date. Besides contracts issued at that date, it takes contracts already in
force there, in any month of their 연금개시 전 보험기간 (*yeongeum gaesi jeon boheom gigan*,
the deferral) or of their payout after the 연금개시 (*yeongeum gaesi*, annuitisation), and
contracts to be issued in the ten years after it, as lifelib's `basiclife/BasicTerm_SE`
extends `basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models, the 변액연금보험
(*byeonaek yeongeum boheom*, variable annuity) written on a 특별계정 (*teukbyeol gyejeong*,
separate account) with its two guarantees; this page says what running in force changes.
The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`, and `C`
for the compiled form, as in `basiclife/BasicTerm_SC`, which the model takes at its C step
(KRLIB-SEC-PLAN.md KR2). At this stage, `"E"`, it runs in modelx alone: its timings,
instants and kinds are `VA_KR_S`'s strings, `Projection` takes a `point_id`, and its tables
are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `VA_KR_S` on another time axis, and it reads `VA_KR_S`'s assumption tables in place,
> every assumption unchanged: the fee stack is the anchor carrier's published figures
> [S2], the guarantee design and its charges a second carrier's [S1]; every return
> assumption is a **[std]** standardization, the lapse scale a calibration and the
> mortality table a documented construction, not the 경험생명표 (*gyeongheom
> saengmyeongpyo*, experience table); and no number the model prints is a reserve. Replace
> them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/variable_annuity/run_sec.py            # point 1: the anchor, issued at t = 0
python products/variable_annuity/run_sec.py 12         # point 12: the anchor in force 84 months
python products/variable_annuity/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `VA_KR_S`'s point 1, with the account
behind them. Three lines to the same thing for point 12:

```python
import modelx as mx
model = mx.read_model("products/variable_annuity/VA_KR_SEC")
model.Projection[12].result_cf()     # point 12, the anchor in force 84 months
```

`Projection` takes a `point_id`, as `VA_KR_S`'s does: `Projection[12]` is point 12.
`result_cf()` has `VA_KR_S`'s columns — `pols_if`, `premiums`, `claims_death`,
`claims_lapse`, `claims_annuity`, `claims_maturity`, `withdrawals`, `fund_expenses`,
`expenses`, `commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows,
`VA_KR_S`'s columns with `pols_new_biz`, the contracts issued in the month, second; and
`result_av()` and `result_charges()` are `VA_KR_S`'s, per contract.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "byeonaek yeongeum
boheom", the accounts "teukbyeol gyejeong" and "ilban gyejeong", the account value
"gyeyakja jeongnibaek", the strike "imi nabiphan boheomnyo", the withdrawal "jungdo
inchul", the annuity "yeongeum yeonaek", the age basis "boheom nai", and amounts are in
KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however long the contract has been in force, and
  the frame runs `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from
  the valuation date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months since the 계약일 (*gyeyagil*,
  contract date) at time `t`: `duration_mth(t) = duration_mth_init() + t`, with
  `duration_mth_init()` read from the model point. The contract runs on it:
  `policy_year(t) = duration_mth(t) // 12 + 1`, the year the lapse scale and the
  commission are read in, `yrs_completed(t) = (duration_mth(t) + 1) // 12`, `VA_KR_S`'s
  count of the whole years the surrender charge runs off by, and `age(t) = age_at_entry()
  + duration_mth(t) // 12`, the attained 보험나이 (*boheom nai*, insurance age) the
  mortality table and the 위험보험료 (*wiheom boheomnyo*, risk premium) are read at.
  `end_mth()` is `VA_KR_S`'s frame from issue on that clock, `12 (omega_age −
  age_at_entry)`, and `t_ann()` its 연금개시, `12 (annuity_age − age_at_entry)`.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 12 is the anchor in force 84 months. At `t = 0` it is in policy year 8, at attained
보험나이 47, and its frame has 876 rows, `t = 0 … 875`; `VA_KR_S` projects the same months
as its rows 84 to 959. Its 납입완료 (*napip wallyo*, end of premium payment) falls at
`t = 36`, policy month 120, its de-risking at `t = 120`, and its 연금개시 at `t = 156`.
Point 26 is the anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros
but the 채권형 (*chaegwonhyeong*, bond fund) weight, which is 1 outside the deferral as
`VA_KR_S` gives it, and its frame has 973 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table and the 위험보험료 at the attained 보험나이, the lapse scale and the commission at the policy year; the premium to 납입완료 and the 추가납입 (*chuga napip*, additional premium) with its cumulative cap; the 계약체결비용 (*gyeyak chegyeol biyong*, acquisition charge) for ten years, the GMAB premium charge for seven, the 납입 후 계약관리비용 from 납입완료; the surrender charge's run-off over seven whole years; the de-risking at the three 계약해당일 before the 연금개시; the 중도인출 (*jungdo inchul*, partial withdrawal) at each anniversary from its first year, and its cumulative limit inside the first ten; the 연금개시, the transfer to the 일반계정 (*ilban gyejeong*, general account) and the strike; the instalments, the 보증기간 (*bojeung gigan*, guaranteed period) and the frame's end at `omega_age` | nothing: the model has no expense inflation, nor any other input that moves with the calendar |

The acquisition expense falls in the month of issue on the contracts issued,
`pols_new_biz(t)`, as in `basiclife/BasicTerm_SE`; the premiums, the charges and the
maintenance expense in every month on the contracts on the books.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`VA_KR_S` computes: every cell the two models share agrees, at every argument `VA_KR_S`
evaluates, but `pols_if_init()`, now the count already in force at the valuation date, 0
for new business, `model_point()`, a row of another table, and `result_pols()`, which
gains `pols_new_biz`. `VA_KR_S` charges the acquisition expense on its count at `t = 0`,
which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `VA_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, a column
for the value of each fund and four columns of opening state. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event. An event that falls
at the valuation date itself is month 0's, the projection's first, made at the References
and the tables of the valuation date, as it is on a contract issued then, and is not
history (USLIB-SEC-PLAN.md D6, precised at its M7): on a point at its 연금개시, the transfer
of the account and the strike of the annuity fall at `t = 0`, from the funds it carries,
at the tables of the valuation date; and so do a de-risking, a 중도인출 and the premium of a
point valued in their month. Each state column is what the contract has had, never
re-derived from a Reference or a table, which is an assumption from the valuation date on,
so that an assumption changed there reaches back over no month already run
(UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | contracts, not necessarily whole | for a point in force, the valuation date; for any other, its month of issue | the contracts in force at the valuation date, for a point already in force; the contracts issued, for one issued at or after it. Carried, and decremented by the month's deaths, lapses and maturity |
| `duration_mth` | whole months | the valuation date | the contract's age in months: positive in force, 0 for a contract issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `fund_pp_init_<j>` | won per contract | the start of month 0, before month 0's premium | the value of fund `j` of the point's set, one column for each fund the fund table holds: history, which the de-risking and the funds' own returns move apart from the allocation (KRLIB-SEC-PLAN.md §6.9, *Decided* 9); 0 or more, within a cent, a depletion closing on a rounding of either sign, in the deferral; 0 after the 연금개시, the account having moved to the 일반계정; blank on a contract not yet in force, and in the column of a fund the set does not hold |
| `prem_paid_pp_init` | won per contract, 0 or more | the start of month 0 | the 이미 납입한 보험료 (*imi nabiphan boheomnyo*, premiums paid), the strike of both guarantees, re-based in proportion by every 중도인출 since issue: at most the premiums paid before the valuation month, and equal to them where none has been withdrawn, each within `1e-12` of them; blank on a contract not yet in force |
| `wd_cum_pp_init` | won per contract, 0 or more | the start of month 0 | the 중도인출 taken to date, which the ten-year cumulative limit reads; 0 where the 중도인출 is off, and until a 계약해당일 before the valuation month and the 연금개시 has borne one, the first at `12 max(wd_start_year, 1)`; blank on a contract not yet in force |
| `annuity_ann_pp_init` | won a year per contract, 0 or more | the 연금개시 | the 연금 연액 (*yeongeum yeonaek*, annual annuity) struck at the 연금개시, on the 연금사망률 and the 공시이율 then in force, which a contract in payment keeps through a table revision; present on a contract valued after its 연금개시 alone, and blank on every other point, whose annuity, if any, is struck in the projection at the valuation date's tables |
| `pols_annuitised_init` | contracts, at least `policy_count` | the 연금개시 | the contracts that annuitised, each owed the 보증기간's instalments whether its annuitant lives or not, of whom `policy_count` are alive; present on every contract valued after its 연금개시, since whether a formula reads it turns on the 보증기간, a Reference `Data` cannot see, and blank on every other point |

The gross premiums paid, which the 중도인출's cumulative limit reads, need no column: the
premiums are a deterministic schedule, so at `t_entry()` one loop sums the premiums of the
policy months before it from issue, in `VA_KR_S`'s order, and adds the month's, to the
last bit of `VA_KR_S`'s running sum (KRLIB-SEC-PLAN.md §6.9, *Decided* 3). And the four
quantities struck at the 연금개시 — the account then, the GMAB's base, its claim and the
annuity fund — are NaN on a point valued after it, which carries no account or strike to
strike them from, and which no cell reads; the annuity they struck is the column.

The model reads every column of `model_point_table_sec.csv` but three, those that record
where the generator took each shipped row from, `row_kind`, `source_policy_id` and
`source_mth`: no cell or check reads them, and an administration extract need not carry
them. `run_sec.py`'s report reads them where the table has `row_kind`, to name the row of
`VA_KR_S`'s table each point was taken from, and leaves that out where the table has none;
a table with `row_kind` but without either of the other two meets `KeyError` there. The
report names each point by its `policy_id`, which `VA_KR_S`'s `policy_id` cell reads, so
that `Data` refuses a table without it.

`pols_if` is `pols_if_at(t, "BEF_DECR")`, the contracts in force at the start of the month
with the month's new business, which every flow of the month is weighted by; the
annuitised count beside it, `pols_annuitised()`, is the count an instalment is owed to
inside the 보증기간.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 20 rules in turn, the first that fails raising: a table
without one of the columns a formula or a check reads, `point_id` and `policy_id` among
them; a `point_id` twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a contract more than
`future_horizon_mth` months after the valuation date, a horizon itself refused unless it
is a whole number of months, 0 or more; a `gmab` that is not 0 or 1, which `VA_KR_S` reads
with `int`, so that 0.5 would be the 미보증형 (*mibojeunghyeong*, the form without the GMAB);
a sex it does not know; an issue age, a 연금개시나이, a 납입기간 (*napip gigan*, premium
term) or a 중도인출's first year that is not a whole number, 0 or more, below `2**53` in
size, which `VA_KR_S` reads with `int`, cutting 40.5 to 40 (KRLIB-SEC-PLAN.md §4,
*Decided at the review of M1*), a blank, a text or an infinity refused there too, as not
whole; a 납입기간 the contract does not write, 5, 7, 10, 12, 15 or 20 years
(`product-spec.md`), held to its menu as a code is to its set; a deferral after 납입완료
below the contract's minimum 거치기간 (*geochigigan*), seven years or five on a 5년납; a
기본보험료 (*gibon boheomnyo*, basic premium) that is not a number above 0; a 추가납입
ratio that is not a number, 0 or more, and a 중도인출 ratio that is not a number from 0 to
1; a strike or a withdrawals to date that is not a number, 0 or more, on a contract in
force, or present on one not yet in force, and a withdrawal to date where the 중도인출 is
off; an annuitised count that is not a number at least the count, or an annuity that is
not a number, 0 or more, on a contract valued after its 연금개시, or either present on any
other point; a fund set, a return path or a crediting basis the tables do not hold, or a
path that sets no return for a fund of the point's set; and a fund's value that is not a
number, 0 or more within a cent, on a contract in force, or not 0 after the 연금개시, or
present on a contract not yet in force or in the column of a fund its set does not hold,
and a fund's column missing where a point's set holds the fund. Each assumption table is
checked before a value of it is read, in the cell the projection asks first: a key that is
not whole, gapped or repeated, a code no point holds, a band out of order, a fund set
without a 채권형 fund or whose allocations do not sum to 1, charges that leave no premium for
the 특별계정, and a value that is blank, text, infinite or outside its range, a mortality or
lapse rate past 1 and a return of −100% or below among them, each named with its lines;
and a read past the mortality table's ages or below the 위험보험료's first band is refused
naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4): a contract bound on an age,
  `issue_age_min`, `issue_age_max`, `annuity_age_min`, `annuity_age_max` or
  `omega_age_max`, which only refusals read, not a finite number, at NaN bounding nothing
  and at an infinity bounding nothing or its refusal's `int()` raising `OverflowError` in
  place of the message, or not a whole number; `basic_prem_pp_max` not a finite number;
  `omega_age`, the age the frame runs to, not a finite whole number, or above
  `omega_age_max`, 120; each count of years a window runs, `acq_charge_years`,
  `gmab_charge_years`, `surr_chg_years`, `guar_period_years`, `derisk_lead_years` and
  `wd_cum_cap_years`, not a finite whole number, 0 or more; the de-risking's target and
  each rung of the 채권형 ladder not a finite number from 0 to 1; the 추가납입's cap and the
  중도인출's two limits not finite; and `roll_fwd_tol` or `val_tol` not finite, at infinity
  passing every check and at NaN or minus infinity failing each, every check reading
  `proj_len()` first. `Data` refuses `future_horizon_mth` not finite the same way, and not a
  whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 15 to 70; a 연금개시나이 outside `annuity_age_min` to `annuity_age_max`,
  45 to 80, or at or past `omega_age`; a 기본보험료 above `basic_prem_pp_max`, ₩1,000,000 a
  구좌 (*gujwa*, unit); a 추가납입 ratio above `addl_prem_cap_ratio`, 200%, which the cap
  then reaches only at equality (§6.9, *Decided* 6); and a fund set that puts less of the
  premium in the 채권형 than the ladder's floor for the point's deferral; each of which
  `VA_KR_S` projects without a word (`product-spec.md`);
- a point whose frame ended at or before the valuation date;
- on a point that withdraws, a `wd_max_cv_ratio` outside 0 to 1 or a `wd_min_residual_pp`
  below 0;
- on a point in force, an opening state `VA_KR_S` never reaches, which `Data` holds only to
  a number, 0 or more (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*): a strike
  above the premiums paid before the valuation month, the premium schedule summed from
  issue as the gross premiums paid are, which each 중도인출 only lowers, or below them
  where nothing has been withdrawn, each by more than `1e-12` of them, the ulp by which
  pandas' default parser may read a 17-digit text back admitted; and withdrawals to date
  above 0 on a point valued at or before its first 중도인출's 계약해당일, or whose first
  falls at or after its 연금개시, where none falls.

Each stretch is refused before the next, and the tests hold the order.

No Reference of the model is left that a point reads and no point refuses: the model has
no expense inflation and no switch held in a Reference, its charges, its rates and its
returns being the tables'.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`VA_KR_S` and its tables by `tests/kr_sec_support.py`, from the `VA_KR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `VA_KR_S` row or to
its fund table reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py VA_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `VA_KR_S`'s worked example, both sexes, both guarantee forms, the three return paths, the three rungs of the 채권형 ladder, the 추가납입, the 중도인출, both crediting bases and the issue envelope |
| 11 | derived | S point 1 at S month 12 | the anchor at its first anniversary, the surrender charge's first step |
| 12 | derived | S point 1 at S month 84 | the GMAB premium charge stopped and the surrender charge run off, in the deferral |
| 13 | derived | S point 1 at S month 120 | 납입완료 at `t = 0`, the deduction stepping up |
| 14 | derived | S point 1 at S month 205 | a month after the de-risking: the funds at about 80/20 against a 50/50 allocation |
| 15 | derived | S point 1 at S month 240 | the 연금개시 at `t = 0`, struck from the funds it carries |
| 16 | derived | S point 1 at S month 300 | in payment, the annuity and the annuitised count carried |
| 17 | derived | S point 1 at S month 361 | a month past the 보증기간's end |
| 18 | derived | S point 1 at S month 959 | the anchor's last month, at attained age 119: a one-row frame |
| 19 | derived | S point 4 at S month 240 | the low path at its 연금개시, the GMAB in the money |
| 20 | derived | S point 6 at S month 60 | a 5년납 at 납입완료 on the 80/20 rung |
| 21 | derived | S point 7 at S month 145 | a month into payment on the 70/30 rung |
| 22 | derived | S point 8 at S month 121 | the 추가납입 paid, a month past 납입완료 |
| 23 | derived | S point 9 at S month 133 | a month after a 중도인출, the strike re-based and the withdrawals to date carried |
| 24 | derived | S point 9 at S month 144 | a 중도인출 at `t = 0` |
| 25 | derived | S point 10 at S month 200 | the issue envelope in payment, on the floor-only crediting basis |
| 26 | future | S point 1, 13 months on | the anchor, issued at `t = 13` |
| 27 | future | S point 9, 25 months on | the 중도인출 point, issued at `t = 25` |

A derived row's `policy_count` is the count `VA_KR_S` carries into that month, its
`pols_if(d)` before the month's decrements, and its state what S carries into it per
contract: each fund `fund_pp(d − 1, j)`, the strike `prem_paid_pp(d − 1)` and the
withdrawals to date `wd_cum_pp(d − 1)`; and after the 연금개시 the annuity S struck,
`annuity_ann_pp()`, and the count that annuitised, `pols_if(T)`; so the row continues the S
projection from there. Point 12 opens with a count of 0.286063, funds of ₩12,057,093.28
and ₩11,971,243.19 and a strike of ₩25,200,000; point 16 with an annuity of
₩2,178,961.61 a year on 0.092584 contracts annuitised. Its `policy_id` is the S row's with
the month appended, `VA-000001-M84`, and a future row's carries the months to issue,
`VA-000001-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`policy_count()` is the contracts the point stands for, `VA_KR_S`'s `pols_if_init`
renamed, and the count is Term's chassis (KRLIB-SEC-PLAN.md §6.1). `pols_if_init()` is the
count in force at the valuation date: `policy_count` for a point already in force, 0 for
any other. `pols_new_biz(t)` is `policy_count` in the month of issue, the month with
`duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` takes four timings:

- `BEF_NB`, the contracts carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the month
  before's count at `BEF_DECR` less its deaths, its lapses and, in the frame's last month,
  its maturity, one cell a month; 0 outside the frame;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, the count that weights every cash flow of
  month `t`, which is `pols_if(t)`;
- `BEF_LAPSE` and `AFT_DECR`, `VA_KR_S`'s, the count after the month's deaths and after
  all its decrements.

Any other timing raises. Each fund, `fund_pp(t, j)`, and the strike, the withdrawals to date
and the gross premiums paid are chains of their own, each one cell a month, based at
`t_entry()` on the opening state, 0 before it; each fund reads its month before first, and
its instants after, so that the chain is the fund's alone. On a model just read, a cold
`net_cf` in the 연금개시's month runs 15 cells deeper than one a month, 795 deep at the
longest cover, issued at 15 with its 연금개시 at 80 and run to `omega_age`, issued now or
120 months on; in the frame's last month 9 deeper; and each chain head alone 5 to 11.

The count rolls forward as

```
pols_if_at(t, BEF_DECR) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, and the count carried into `t + 1` is exactly the
end-of-month count, `pols_if_at(t, AFT_DECR)`. The carried count is not `pols_if(t + 1)`,
which holds the next month's new business on a point issued then. The annuitised count is
struck once: the count in force at the 연금개시 on a point valued before it or at it, and
the column on a point valued after it; inside the 보증기간 every instalment is owed to it,
and after it to the survivors, `pols_if(t)`.

The frame is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `VA_KR_S`'s own frame from
issue on the policy clock, and the deferral `in_deferral(t)`, `0 ≤ duration_mth(t) <
t_ann()`. Outside the frame, before issue and from the frame's end on, every flow is zero,
and outside the deferral every fund, every charge on the account and every guarantee of
it. No cell reads a rate there, and no table is read at an attained age or a policy year
the contract does not have. The cells on the books, the strike, the withdrawals to date
and the gross premiums paid, answer at the frame's closing time, `t = proj_len()`, which
the roll-forward reads.

Each floor and cap `VA_KR_S` writes with its bound first, `max(0.0, v)` and `min(raw,
cap)`, which turns a NaN into the bound, is written here to keep a NaN of either operand,
`v if v != v else max(0.0, v)`, and otherwise `VA_KR_S`'s own (KRLIB-SEC-PLAN.md §4,
*Settled by Immediate's E step*): the 추가납입's cap, the 월공제액 (*wolgongjeaek*, monthly
deduction) at the account, the 중도인출's four limits and its floor, the de-risking's floor,
the surrender charge's statutory cap, the surrender value's floor, the death benefit's
floor at the strike, the GMDB's and the GMAB's claims, the crediting rate's floor and the
residuals of the 채권형 floor's and the surrender cap's checks. No input the frame accepts
gives any of them a NaN; the tests replace a formula to send one.

The check whose residual weighs the count scales its tolerance by it,
`max(policy_count(), 1)`: the count's roll-forward. A residual is rounding on that many
contracts. `check_net_cf`'s tolerance is `VA_KR_S`'s, relative to the month's flows, which
scale with the count, and the checks of an amount per contract keep `VA_KR_S`'s tolerances.
At one contract or fewer the tolerances are `VA_KR_S`'s.

## Departures from VA_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a month passed as `t` is a read at the policy month or the policy
year, and each recursion opens at `t_entry()` from the opening state. Seventeen cells are
new with running in force, and six References; none of `VA_KR_S`'s is gone. The twin
identity compares every cell the two share on the twins of `VA_KR_S`'s points, and a cell
of `VA_KR_S`'s that this model lacked would fail it.

| Cells | `VA_KR_S` | `VA_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age`, `yrs_completed` | `t // 12`, `(t + 1) // 12` | the same on `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `duration_mth_init`, `duration_mth`, `t_entry`, `is_active`, `in_deferral`, new | `12 (omega_age − age_at_entry)` from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a Reference outside its domain, outside the contract's bounds, past the frame, and on an opening state `VA_KR_S` never reaches | The frame starts at the valuation date |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column's count, at `t = 0` | the count in force, 0 unless in force; new business in its month of issue | Contracts in force open the count; new business joins it once |
| `pols_if`, `pols_if_at` | `BEF_DECR` the base at `t = 0` and a recursion through `pols_if(t − 1)` | `BEF_NB` one cell a month from `pols_if_init()` at `t_entry()`; `BEF_DECR` it plus the month's new business | Term's chassis |
| `pols_maturity` | at `t == proj_len() − 1` | at `duration_mth(t) == end_mth() − 1` | The frame's end is a policy month |
| `premium_mth_pp`, `addl_prem_pp`, `prem_pp`; `premium_mth_pp_pm`, `addl_prem_pp_pm`, `prem_pp_pm`, new | the windows and the 추가납입's room at `t` | at the policy month, keyed by it, 0 outside the frame | The premium schedule runs on the policy clock |
| `acq_charge_pp`, `maint_charge_in_pp`, `maint_charge_after_pp`, `other_charge_pp`, `gmab_charge_prem_pp`, `gmab_prem_base_pp`, `surr_chg_pp` | windows at `t` | at `duration_mth(t)` | Each window is a policy month |
| `fund_pp`, `fund_pp_at`, `av_pp`, `av_pp_at`; `fund_pp_init`, `av_pp_init`, new | from 0 at `t = 0`, every fund rebuilt by the allocation | from each fund's value carried at `t_entry()`, the month before read first | The funds are history (§6.9, *Decided* 9) |
| `prem_paid_pp`, `wd_cum_pp`; `prem_paid_pp_init`, `wd_cum_pp_init`, new | from 0 at `t = 0` | from the strike and the withdrawals carried at `t_entry()` | The strike and the withdrawals are history |
| `prem_paid_gross_pp` | a running sum from `t = 0` | at `t_entry()`, the premiums of the policy months before it summed in S's order | No column: a schedule (§6.9, *Decided* 3) |
| `wd_pp`, `derisk_amount_pp` | anniversaries at `t` | at `duration_mth(t)` | Each event is a policy month |
| `av_ann_pp`, `gmab_base_pp`, `gmab_claim_pp`, `annuity_fund_pp` | read at `t_ann()` | read at the 연금개시's month on the valuation clock, the opening state where it is `t_entry()`; NaN on a point valued after it | No month before the valuation date is read (R1a) |
| `annuity_ann_pp`, `pols_annuitised`; `annuity_ann_pp_init`, `pols_annuitised_init`, new | struck from today's tables at `t_ann()` | the column on a point valued after the 연금개시; struck at the valuation date's tables on any other | The annuity and the annuitised count are history (K14) |
| `av_transfer`, `gmab_claims`, `is_annuity_month`, `pols_annuity_oblig` | at `t == t_ann()` and after | at `duration_mth(t) == t_ann()` and after | The 연금개시 is a policy month |
| `expenses` | the acquisition expense on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A contract in force bears none, one issued later bears it in its month of issue |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_av_roll_fwd_resid` | rebuilt from 0 at `t = 0` | rebuilt from the funds carried at `t_entry()`; 0 before it | No month before the books open is read |
| `check_pols_roll_fwd` | `roll_fwd_tol` absolute | the same times `max(policy_count(), 1)` | The residual is rounding on that many contracts |
| every floor and cap, `check_bond_floor_resid`, `check_surr_chg_cap_resid` | the bound first | the value first, a NaN of either operand kept | A NaN is not read as the bound |
| every `check_*` | — | reads `proj_len()` first | No check answers on a point the frame refuses |
| `result_cf`, `result_av`, `result_charges` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added | The contracts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

`VA_KR_S`'s own defects are left in it (§6.9, *S's own defects met*): its tables and its
model points unchecked, a blank rate lost through a bound-first floor, `int()` cutting a
column that is not whole, a fund set with no 채권형 fund de-risked into nothing, and the
bounds the contract does not write, which it projects. Here each is refused or does not
arise. `check_bond_floor` is `VA_KR_S`'s in both models: with no rebalancing, a set on its
floor drifts below it wherever the 주식형 (*jusikhyeong*, equity fund) out-earns the 채권형
by more than the fee gap, and the check fails there, as `VA_KR_S`'s does (§6.9, *Decided*
8).

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`VA_KR_S`'s ten points, every cell `VA_KR_S` caches agrees with this model's at the same
arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_variable_annuity_kr.py` holds here with no number copied. It also
holds the family's other rules: every frame opens at `t = 0`, `pols_if` is `BEF_DECR`,
which is `BEF_NB` plus the month's new business, new business enters once, and nothing
happens before issue.

`tests/test_variable_annuity_kr_sec.py` holds the rest:

- **The splice**: each S point and eight variants, restated in force at months that
  straddle the product's events — the first month and the first anniversary, the GMAB
  premium charge's and the surrender charge's ends, 납입완료, the three de-riskings, the
  deferral's last month, the 연금개시 and the month after, the instalments and the
  보증기간's end, the 중도인출's anniversaries and the frame's last month — continues its S
  projection from there, in every cell and in each of its four reports: the statement cells
  no report or check reads, the charges by kind, the GMAB's claims, the premium's share in
  the 특별계정, the count at each timing, the account at each instant and released at each
  kind, among them; and each residual within a tenth of its check's tolerance, the money
  residuals', whose checks scale with the month's flows, the account or the death benefit,
  month by month (KRLIB-SEC-PLAN.md §4). The variants put
  both modules on the anchor; a 15% path binding the 중도인출's 50%, cumulative and
  residual limits; a −60% path exhausting the account; the 추가납입 at its 200% cap; a set
  of three funds; the longest cover the contract issues, from 15 to 80 over 20 years; and
  two paths on which the funds earn apart, the floor holding on one and failing on the
  other. The two charge lines `VA_KR_S` ships at 0 are switched on throughout.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, and no cell a chain recurses
  through formats a refusal.
- **The count algebra**: the count's roll-forward and the annuitised count owed through the
  보증기간, `result_pols` against S's, the counts scaled by 2.5 scaling every flow and moving
  no per-contract value, and the checks closing on a million contracts, where the count's
  residual passes its unscaled tolerance.
- **Validation**: each malformed table or assumption table refused by name, each column
  `VA_KR_S` reads with `int()` at a half, the 납입기간 off the menu, a deferral below the
  minimum, a state no contract holds and every int column's `2**53` bound among them, each
  table relabelled off its positions so that each refusal names the rows at fault by their
  labels, and `Data`'s rules held in their order; each range read at its edge and refused
  one float past it, or the first float past it pandas' default parser reads back, in the
  table, in the assumption tables, a set's allocations' sum and the premium's charges'
  among them, and in the References' domains; each bound of the contract refusing the
  value just past it, written as an int and as a float, the message whole, and a twin once
  the bound moves past it; each 납입기간 the contract writes projected; an opening state
  `VA_KR_S` never reaches refused, a strike above the premiums paid or below them with
  nothing withdrawn, and withdrawals to date where none can have fallen, each one float or
  one month past its edge; `proj_len()`'s order held by rows each breaking two of its
  stretches; each Reference refused alike on every point where a value would be read as
  another, a check vacuous or a refusal unformable, and read at the edge of its domain;
  and every state `VA_KR_S` reaches accepted in force.
- **Regeneration**: the committed table is what the generator makes of `VA_KR_S` today,
  and points S counts 2 contracts on give counts twice S's at 1 and the state per contract
  the same.
- **History**: the annuity and the annuitised count read and not recomputed, a declared
  rate or a mortality table revised at the valuation date reaching back over no month
  already run; each fund read at the valuation instant, a return path revised there
  growing it from then on; each opening column read by value by every cell that reads it;
  and the gross premiums paid summed from issue as S sums them, bit for bit.
- The contract's events on the policy clock; a NaN that reaches a floor or a cap staying
  NaN; each check failing a residual that is not a number; the values outside the frame;
  the block; an in-force extract without the generator's columns; the runner, the
  중도인출 point's carried state among its lines; the docstrings; C4's cells beyond the
  sweep; and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
