# In-Force Implementation Notes

**Status:** Draft, 2026-12-22. `Child_KR_SEC` is [`Child_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month from the 계약일 (*gyeyagil*, the contract date) to the terminal
계약해당일 (*gyeyak haedangil*, the contract anniversary the contract ends on), before the
child is born among them, and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes. The suffix adds lifelib's letters to
`S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`, which the model takes at its C step (KRLIB-SEC-PLAN.md KR2). At
this stage, `"E"`, it runs in modelx alone: its timings and kinds are `Child_KR_S`'s
strings, `Projection` takes a `point_id`, and its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Child_KR_S` on another time axis, and it reads `Child_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, the mortality table is a
> documented construction, and almost every incidence, the lapse and the expenses are
> **[std]** standardizations. Replace them with company data before drawing any conclusion
> from the numbers.

## Run it

```bash
python products/child/run_sec.py            # point 1: the anchor, issued at t = 0
python products/child/run_sec.py 11         # point 11: the anchor in force 3 months, in utero
python products/child/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows of `result_cf()` for `Child_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 11:

```python
import modelx as mx
model = mx.read_model("products/child/Child_KR_SEC")
model.Projection[11].result_cf()     # point 11, the anchor two months before its birth
```

`Projection` takes a `point_id`, as `Child_KR_S`'s does: `Projection[11]` is point 11.
`result_cf()` has `Child_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Child_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second; and
`result_val()` the account and the surrender values, each at its row's policy month.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "eorini boheom", the
foetal enrolment "taea gaip", the waiver "napip myeonje", the policyholder the "gyeyakja",
the ledgers "choecho 1hoehan", the cap the "pyojun haeyak gongjeaek", the age bases "boheom
nai" and "man nai", and amounts are in KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the terminal 계약해당일, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months since the 계약일 at time `t`:
  `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read from the
  model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 + 1`;
  `age(t) = issue_age() + duration_mth(t) // 12`, the attained 보험나이 (*boheom nai*,
  insurance age); the 만나이 (*man nai*, age last birthday) counted from `birth_month()`, the
  birth and the void before it; the 태아 module's two terms and its premium; the P코드
  (*P code*, perinatal) carve-out of the child's waiver; both waivers' end at 납입완료
  (*napip wallyo*, the end of the premium term); the 면책기간 (*myeonchaek gigan*, the cancer
  waiting period) and the 감액기간 (*gamaek gigan*, the reduced first year); the 누수 (*nusu*,
  water-leak) limb's gate in each 36-month cycle of the liability block; the lapse curve; the
  premium schedules and the 2026 저출산 discount's window; the premiums paid, the
  환급률's duration and run-off, the surrender charge's run-off; and renewal commission.
  `end_mth()` is `Child_KR_S`'s frame from issue on that clock, `12 (term_age − issue_age) +
  1` months, its last row the terminal 계약해당일.

Point 11 is the anchor cell in force 3 months, two months before its child is born. At
`t = 0` it is in policy year 1, at 보험나이 0 and 만나이 −1, unborn, and its frame has 1,198
rows, `t = 0 … 1,197`; `Child_KR_S` projects the same months as its rows 3 to 1,200. The child
is born at `t = 2`, where the module's birth limbs pay and cover attaches, and the void stops.
Point 28 is the anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros, and
its frame has 1,214 rows, its child born at `t = 18`. Point 29, the female 110세만기 태아 point
issued at the horizon, 120 months on, has the longest frame the contract admits, 1,441 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| both lives' mortality and the incidences, at the 만나이 from the birth and the 계약자's from issue; the birth, the void and the module's terms; both waivers, the P코드 window and their end at 납입완료; the 면책기간 and the 감액기간; the 누수 gate; the lapse curve; the premiums, the module's premium and the 2026 discount's window; the premiums paid, the 환급률 and the surrender charge's run-off; renewal commission from policy month 12; the terminal 계약해당일 | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t / 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`Child_KR_S`'s, now running from the valuation date, so the maintenance charge is in
valuation-date won for every point of a block alike. Acquisition and the initial commission
are charged per policy issued, in the issue month, and not inflated, as in `BasicTerm_SE`: a
point in force at the valuation date pays neither.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Child_KR_S` computes: every cell the two models share agrees, bit for bit, at every
argument `Child_KR_S` evaluates in projecting them, but `pols_if_init()`, now the count
already in force at the valuation date, 0 for new business, `model_point()`, a row of
another table, and `result_pols()`, which gains `pols_new_biz`. `Child_KR_S`'s pricing
diagnostics are not here: the discount factor at the 보장부분 적용이율, `pv_factor`, the two
expected present values, `epv_outgo_pp` and `epv_prem_unit_pp`, the equivalence premium,
`equiv_premium_mth_pp`, and its check, an equivalence calculation at issue that no
projection cell reads (KRLIB-SEC-PLAN.md §6.7, *Decided* 1), as uslib's `ULSG_US_SEC` left
out its funding-premium solve. Kept on the valuation clock they would discount from the
valuation date, read a future row's premium term short, and fail on a point in force past
납입완료, its premium units 0; `Child_KR_S` and its tests keep them, with
`prem_int_rate`, the 적용이율 they alone read.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Child_KR_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and the
opening state, each column measured at the valuation instant, the start of month 0, before
any month-0 void, waiver, death, lapse or maturity:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force still **paying** premium, `Child_KR_S`'s `pols_pay`; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months since the 계약일, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `pols_waived_init` | the policies whose premium a waiver has stopped, `Child_KR_S`'s `pols_waived`: a count, beside `policy_count` |
| `frac_open_cancer_init`, `frac_open_minor_cancer_init`, `frac_open_cerebral_init`, `frac_open_cardiac_init` | the four 최초 1회한 (*choecho 1hoehan*, once only) diagnosis ledgers: each the share of the policies in force whose line is still unclaimed, `Child_KR_S`'s `frac_open` |
| `surr_chg_cap_pp_init` | the 표준해약공제액 (*pyojun haeyak gongjeaek*, the statutory surrender-charge cap) fixed at the 계약일, per policy, `Child_KR_S`'s `surr_chg_cap_pp()`; blank on a point not yet in force |

**The two strands are the 계약자's whole state.** The premium stops on the earlier of two
events read from two rows of the mortality table: the child's trigger, and the
**계약자's** (*gyeyakja*, the policyholder's) death or 50% 이상 장해, a second life that runs
from the 계약일, before the insured exists. A policy still paying has a 계약자 alive and
under the threshold, or the module off; a waived one's premiums are deemed paid; and no
계약자 decrement runs on the waived strand or past 납입완료. So no column carries the
계약자's survival, and none records which life stopped a policy's premium: `Child_KR_S`
applies the same mortality, the same ledgers and no lapse to the waived strand whichever it
was. The waived strand is a count, not a share of the paying one, so a point every one of
whose policies is waived counts 0 in `policy_count` and is a point (KRLIB-SEC-PLAN.md §6.7,
*Decided* 6).

**The four ledgers are columns, not a companion,** the set of causes being the model's and
not the point's (*Decided* 5): each is 1 at issue and before the birth, and drains as its
diagnoses are paid. **The cap is carried on every point in force** (*Decided* 2): its
formula's second term is the notional 보험가입금액 of 감독규정 [별표 15] 제9호, the first
policy year's risk premium over the mortality of a man of 40, which reads that year's
ledgers, incidences and 태아 module, history before the valuation date; at the shipped
References the 13-month limb binds on every point, and a point priced where the formula
limb bound carries its own. On a point issued at or after the valuation date the model
computes the cap by `Child_KR_S`'s rule, over its own first year, in one cell. On a point
in force `risk_prem_ann_pp()` and `sa_notional_pp()`, which that rule alone reads, are
NaN, the year they sum lying before the valuation date.

**What is not carried.** The 계약자적립액 (*gyeyakja jeoklipaek*, the account) and every
value are `Child_KR_S`'s closed forms of the policy month on today's published 환급률
progression: `Child_KR_S` has no account recursion to restate through, and the three
공시이율 (*gongsi iyul*, declared crediting rate) References, `decl_rate`, `min_guar_rate`
and `avg_decl_rate`, are read by no cell. So an extract's 계약자적립액, credited at past
공시이율, has nowhere to go in these mechanics and is not read (*Decided* 4). The 2026
저출산 discount's window is `Child_KR_S`'s, the first `prem_discount_mths` policy months;
the discount admits contracts already in force from a qualifying event [R6], and a contract
that qualifies after issue needs a start month neither model has (*Decided* 3). And the
pre-birth months are the clock's: a point valued in utero needs nothing beyond its two
counts and its `birth_month`.

Each column is history. `Child_KR_S` rebuilds the waived strand from today's 계약자
mortality, `payer_disab_ratio` and the child's incidences, the ledgers from today's
incidence table and `broad_def_factor`, and the cap from today's first-year benefit cost;
here they are read as the row holds them, and a row read from `Child_KR_S` under References
of its own carries the history of that basis (UKLIB-SEC-PLAN.md K14). An event that falls
at the valuation date itself is month 0's, made at the valuation date's References and
tables, as on a point issued then.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault; a point the contract does not issue, issued
below 계약나이 0, off the 만기 ladder, 10 to 110세, or the 납입기간 menu, 10, 15, 20, 25 or 30 years
and no longer than the cover, a 태아 point not issued at 계약나이 0 or born at its 계약일, and a 면책기간
below 보험나이 15 or on a 태아 point (KRLIB-SEC-PLAN.md §6.7, *Decided* 8); and a state
`Child_KR_S` never brings a point to: the issue values on a point not yet in force, the cap
blank there and required on a point in force, a waived strand before any waiver of the point
can fire, and a ledger drained before the birth. `Projection.proj_len` refuses a point
outside the issue ages 0 to 30, past the 110세만기, born past six months, or, where the 계약자's
waiver is attached, with a 계약자 outside the ages 20 to 47; a point past its frame; a rate a
factor would carry past 1 at an age its cover reads, where `Child_KR_S`'s monthly rate would
be complex; and a Reference outside its domain, naming the point: `issue_age_min` below 0
among them, a domain chosen, below which a frame would outrun the contract's longest cover,
and `inflation_rate` below −1, where the expense inflation `(1 + r) ** (t / 12)` has no real
value and Python's power is complex in every month that is not a multiple of twelve, which
no check would catch. Each assumption table is checked before a value of it is read: a rate
past 1 or, on the incidence and the log-linear lapse, at or below 0, a key repeated or not
whole, and a table short of an age the clamp reads, naming the lines.

`Data` reads every column of `model_point_table_sec.csv` but the four that record where the
generator took each shipped row from: `row_kind`, `source_policy_id`, `source_mth` and
`source_refs`. The projection, its reports and its checks, reads `policy_id` nowhere, a
label, and these on some points alone: `payer_age` and `payer_sex` where the 계약자's waiver
is attached; `birth_month` and `premium_foetal_mth` on a 태아 point, and `sa_neonatal` there
when it is valued before its module's cover ends, `birth_month + 12`; `reduction_mths` on
a point that is not 태아; `cv_floor_ratio` on the 미지급형 and graded forms;
`prem_discount_rate` on a point valued inside its 2026 discount's window;
`surr_chg_cap_pp_init` on a point in force; and `waiting_mths`, `prem_discount_mths`,
`hosp_daily` and every `sa_*` column but `sa_disability` and `sa_neonatal` on every point
with a month of cover, not on a frame of one row at its terminal 계약해당일. An
administration extract without the generator's four reads and projects the same numbers;
`run_sec.py` reads `policy_id`, and the generator's columns where the table carries them, to
say where a point came from.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Child_KR_S` and its table by `tests/kr_sec_support.py`, from the `Child_KR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Child_KR_S` row
reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Child_KR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Child_KR_S`'s worked example and its designs |
| 11 | derived | S point 1 at S month 3 | in utero: the void and both premium streams, the waived strand from the 계약자 alone |
| 12 | derived | S point 1 at S month 5 | the birth at `t = 0`: the module's birth limbs and its block's first month, cover attaching |
| 13 | derived | S point 1 at S month 17 | the P코드 carve-out lifting at `t = 0`, the module's premium ended |
| 14 | derived | S point 1 at S month 36 | the 누수 gate shut at `t = 0` to 2 |
| 15 | derived | S point 1 at S month 83 | the surrender charge's last month |
| 16 | derived | S point 1 at S month 240 | 납입완료 at `t = 0`: the premium, both waivers and renewal commission ending |
| 17 | derived | S point 1 at S month 900 | the ledgers draining |
| 18 | derived | S point 1 at S month 1020 | the 환급률 taper's first node |
| 19 | derived | S point 1 at S month 1200 | the terminal 계약해당일: a one-row frame maturing at nil |
| 20 | derived | S point 4 at S month 240 | the 미지급형's cliff at `t = 0` |
| 21 | derived | S point 5 at S month 264 | the graded ladder's first step, the 계약자's waiver on a point issued at 0 |
| 22 | derived | S point 6 at S month 14 | the female 110세만기 태아 point at its module's last premium month |
| 23 | derived | S point 7 at S month 2 | issued at 15: the 면책기간's last month, the 감액기간 open |
| 24 | derived | S point 8 at S month 300 | issued at 30 on the broad definitions and the flat lapse basis |
| 25 | derived | S point 9 at S month 359 | the 30세만기 point in its last month of cover |
| 26 | derived | S point 10 at S month 11 | the 2026 discount's last month, at a mortality factor of 1.1 |
| 27 | derived | S point 10 at S month 360 | the 30년납's end at `t = 0` |
| 28 | future | S point 1, 13 months on | to be issued at `t = 13` |
| 29 | future | S point 6, 120 months on | to be issued at the horizon, the longest frame |
| 30 | derived | S point 8 at S month 24, under `surr_chg_cap_months` 100 | the cap's formula limb carried, ₩1,156,135.75 against the shipped 13 months' ₩923,000 |

A derived row's `policy_count` is the paying strand `Child_KR_S` carries into that month,
its `pols_pay(d)`, and its state what S holds there, so the row continues the S projection
from there: point 16 opens with 0.734029 paying policies and 0.033465 waived, 0.767495 in
force, its cancer line 0.997441 open. Its `policy_id` is the S row's with the month
appended, `CH-KR-0001-M240`, and a future row's carries the months to issue,
`CH-KR-0001-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

Point 30 is read from `Child_KR_S` run under a Reference of its own, `surr_chg_cap_months`
100, where the cap's formula limb binds, and `source_refs` names it: at the shipped
References no point's account reads a cap the formula gave, so this row holds the history
the column carries, and the Phase 1 fingerprint, projected at the shipped References,
freezes the path it gives (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Settled by
Medical's E step*).

## Counts and timings

The two strands run one cell a month each from `t_entry()`, the first month on the books:
`pols_pay(t)`, the paying policies, and `pols_waived(t)`, the waived ones, in `Child_KR_S`'s
operations and order, so the same floats. `pols_if(t)` is their sum, the count that weights
row `t`. `pols_if_init()` is the count in force at the valuation date, both strands, for a
point already in force, and 0 for any other; `pols_new_biz(t)` is `policy_count` in the
issue month, the month with `duration_mth(t) = 0`, entering the paying strand, and 0 in
every other.

Within a month the order is **void, waiver, mortality, lapse**, as in `Child_KR_S`. Each
strand has its timings, `pols_pay_at` and `pols_waived_at`, and `pols_if_at` keeps
`Child_KR_S`'s three on the total, adding `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`;
- `BEF_LAPSE`, after the void, the waiver and mortality: the paying strand lapses from it,
  the waived strand takes no lapse;
- `AFT_DECR`, `BEF_NB` at `t + 1`, the count carried into the next month, where
  `Child_KR_S`'s `pols_if(t + 1)` would hold month `t + 1`'s new business.

Nothing is counted before `t_entry()`. The months of cover are `in_cover(t)`, every row but
the last; at the last, the terminal 계약해당일, `pols_maturity` takes the lives left and the
residual 계약자적립액 is paid, so the count carried into `t = proj_len()` is 0.0. A point
valued at its terminal 계약해당일 is a frame of that row alone.

Each check's tolerance that a count enters is scaled by `max(pols_on_books(), 1)`, both
strands at the valuation instant, where `Child_KR_S`'s are absolute: the roll-forward's,
the exit total's and the cash flow statement's, whose residuals round on that many lives and
close on ten billion policies. The two that `Child_KR_S` writes as identities, the strands'
split and the pre-birth gate, and the 태아 module's term, are exactly 0 at any count and keep
`Child_KR_S`'s tolerances.

## Departures from Child_KR_S

Each rewritten formula, and why. A formula not named here is `Child_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `in_cover`, `pols_new_biz`, `pols_on_books` | the two clocks, the frame and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_waived_init`, the four `frac_open_*_init`, `surr_chg_cap_pp_init` | the opening state's accessors, new |
| `pols_pay`, `pols_waived`, `pols_waiver_entry`, `pols_if`, `pols_if_init`, `pols_if_at`, `pols_pay_at`, `pols_waived_at`, `pols_void`, `pols_death`, `pols_lapse`, `pols_maturity` | the strands based at `t_entry()` on the opening state and the new business, each strand's timings and `BEF_NB`, the decrements inside cover, the maturity at the terminal 계약해당일 on the policy clock |
| `frac_open` | based at `t_entry()` on the ledgers carried, 1 before it; an unknown cause refused in every month |
| `surr_chg_cap_pp`, `risk_prem_ann_pp`, `sa_notional_pp` | the cap carried on a point in force, `Child_KR_S`'s rule over the first year of a point not yet in force; the two inputs of that rule NaN in force |
| `age`, `age_man`, `born`, `policy_year`, `duration_years`, `runoff`, `mort_rate_payer`, `lapse_rate`, `void_rate_mth`, `waiver_rate_child`, `waiver_rate_payer`, `cover_open`, `reduction_factor`, `benefit_pp`, `cum_prem_pp`, `cv_grade_ratio`, `cv_pp`, `surr_chg_pp`, `premium_mth_pp`, `prem_discount_factor`, `prem_foetal_paid_pp`, `commissions`, `check_neonatal_term_resid`, `check_cv_floor_resid`, `check_refund_grid_resid` | the policy clock: every policy month `Child_KR_S` read as `t` read as `duration_mth(t)` |
| `inc_rate_by_age`, `waiver_rate_child_by_age` | new: `Child_KR_S`'s incidence and child's waiver rate keyed by the 만나이, the same floats, read by the monthly cells and by `proj_len`'s bounds |
| `mort_rate`, `inc_rate`, `lapse_rate`, `void_rate_mth`, the waivers, `refund_ratio`, `cv_std_pp`, `av_pp`, `cum_prem_pp`, `premium_mth_pp`, `prem_foetal_paid_pp` | 0 outside the frame, before a table is read, where `Child_KR_S` read before the 계약일 without a word |
| `mort_series`, `basis_param`, `lapse_param`, `lapse_basis`, `inc_pivots`, `neonatal_cost_pp`, `refund_build`, `refund_taper` | each table read through the `Data` cell that checks it |
| `cv_pp`, `surr_chg_pp`, `expenses`, `check_once_only_resid`, `check_cv_floor_resid`, `check_av_bounds_resid`, `check_surr_chg_cap_resid`, `check_acq_cost_cap_resid` | each floor `max(0.0, x)` keeping `Child_KR_S`'s operands where `x` is a number and the NaN where it is not, so that a NaN reaches the checks |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `claims`, `benefit_pp` | an unknown kind refused in every month, before any guard; 0 outside the frame, the maturity at its last row |
| `premiums`, `claim_expenses` | inside cover alone |
| `check_pols_roll_fwd_resid`, `check_exit_total_resid`, `check_cover_at_birth` | the count carried into `t + 1` before its new business; the exits against both strands' opening counts and the new business; the pre-birth gate over the frame's pre-birth months |
| `check_pols_roll_fwd`, `check_exit_total`, `check_net_cf` | the tolerances scaled with both strands |
| every check | reads `proj_len()` first, so that no check answers on a point the frame refuses |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| `result_pols`, `result_val` | `pols_new_biz` beside the count; the ages and rates read inside the frame alone |
| `pv_factor`, `epv_outgo_pp`, `epv_prem_unit_pp`, `equiv_premium_mth_pp`, `check_equiv_premium_resid`, `check_equiv_premium`, and the Reference `prem_int_rate` | not in this model: the pricing diagnostics, at issue, read by no projection cell (KRLIB-SEC-PLAN.md §6.7, *Decided* 1) |
| `Data.model_point_table` and the new `Data` cells | the in-force interface, the codes, the menus and the ranges; each assumption table checked before a value of it is read |

Kept, and recorded (KRLIB-SEC-PLAN.md §6.7, *Decided* 7; §9 item 8): the void refunds the
*scheduled* premium, so under the 2026 discount it returns more than was collected, ₩267.28
against ₩253.91 on point 10, and on a 태아 point with the 계약자's waiver the waived
strand's voids are refunded premiums never paid. And, as `Child_KR_S`'s choices rather than
defects: `mort_be_factor` is not applied to the 계약자, the 계약자 ages at the child's
anniversaries, and the ledgers take no account of a child waived for cancer having paid its
cancer line. Two of `Child_KR_S`'s checks cannot fail on finite inputs, as they cannot there:
the strands' split, `pols_if` being the sum it checks, and the 환급률 grid's, which
compares the interpolation with itself; `Child_KR_S`'s tests hold the published grid.

## Tests

`tests/test_child_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and the product's
facts: the splice, each S point and eight variants restated in force at months that straddle
the product's events and continuing S's projection in every cell, and again where the cap's
formula limb binds; future new business, S's projection `k` months on; the recursions' rules
and the chains one cell a month at the longest cover; the count algebra on the committed
points, both strands scaled together, a wholly waived point, and ten billion policies with a
wholly waived row beside them; each check's tolerance either side of its edge, on the
anchor's twin and, for the three a count enters, on a point whose strands part; the
malformed tables and the assumption tables, the rules' order held by a row in each stretch
of `Data`'s list and of each table checker's and inside the rules that read several columns;
the contract's points and menus; each Reference's domain, each edge accepted and the value
past it refused, and `proj_len`'s refusals in their order; each rate bound read at its edge
and refused one float past it, and the child's waiver at both ends of its window; every int
column's `2**53` bound; each floor and cap a NaN can reach keeping it, each by a NaN of its
own, the three that no NaN of their own reaches named, and each check failing one; each
value no point refuses failing a check or changing no number on the points the test reads,
three by default and five on the full grid; the state read, not recomputed, each column by
value and in each of its readers; regeneration; and the Phase 1 fingerprint. By default it
runs a core of the splice grid, which a test holds to reach every branch the full grid
reaches; with `KRLIB_SEC_FULL=1` it runs the rest.
`tests/test_model_conventions_kr.py` holds the twins to `Child_KR_S` cell by cell.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R6]: #krlib-child-r6
[std]: #krlib-std
<!-- END generated citation links -->
