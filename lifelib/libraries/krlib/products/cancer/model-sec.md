# In-Force Implementation Notes

**Status:** Draft, 2026-12-21. `Cancer_KR_SEC` is [`Cancer_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month from issue to the 100세 계약해당일 (*baeksse gyeyak haedangil*, the
contract anniversary at 100), and policies to be written in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models; this page says what running in force changes. The suffix adds lifelib's letters to
`S`: `E` for in force, as in `BasicTerm_SE`, and `C` for the compiled form, as in
`basiclife/BasicTerm_SC`, which the model takes at its C step (KRLIB-SEC-PLAN.md KR2). At
this stage, `"E"`, it runs in modelx alone: its timings and kinds are `Cancer_KR_S`'s
strings, `Projection` takes a `point_id`, and its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Cancer_KR_S` on another time axis, and it reads `Cancer_KR_S`'s assumption tables in
> place, every assumption unchanged: the incidence is the 보험개발원 참조순보험요율 grid
> [R5], the tier shares, the select survival, the care intensities, the lapse and the
> expenses **[std]** standardizations, and the mortality table a documented construction.
> Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/cancer/run_sec.py            # point 1: the anchor, issued at t = 0
python products/cancer/run_sec.py 16         # point 16: the anchor in force 240 months
python products/cancer/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Cancer_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 16:

```python
import modelx as mx
model = mx.read_model("products/cancer/Cancer_KR_SEC")
model.Projection[16].result_cf()     # point 16, the anchor at the end of its 20년납
```

`Projection` takes a `point_id`, as `Cancer_KR_S`'s does: `Projection[16]` is point 16.
`result_cf()` has `Cancer_KR_S`'s columns, one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Cancer_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "am boheom", the tiers
"ilban-am", "teukjeong soaek-am" and "yusa-am", the account "gyeyakja jeoklipaek", the age
basis "man nai", and amounts are in KRW.

The runner is Term's, `--cython` and `--build DIR` included, so that the C step changes
nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the 100세 계약해당일, the frame's last row.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`; `age(t) = issue_age() + duration_mth(t) // 12`, the attained 만나이 (*man nai*, age
  last birthday); the 면책기간 (*myeonchaek gigan*, the 90-day waiting period); the
  감액기간 (*gamaek gigan*, the reduced-benefit period); the lapse curve and the 납입기간
  (*napip gigan*, the payment period); the 해약공제액's run-off; the ten-year 갱신
  (*gaengsin*, renewal) repricing; and renewal commission. `end_mth()` is `Cancer_KR_S`'s
  frame from issue on that clock, `12 (100 − x) + 1` months.

Point 16 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained 만나이 60, and its frame has 481 rows, `t = 0 … 480`; `Cancer_KR_S` projects the
same months as its rows 240 to 720. Its 20년납 has just ended, so it pays no premium from
`t = 0`. Point 29 is the no-waiver point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 614 rows.

A third clock is each diagnosed cohort's own: the months since its diagnosis, on which the
excess hazard, the care intensities, the treatment ledger and the graduations between the
select buckets run. No valuation date moves it. `treat_cum_pp(t)` is `Cancer_KR_S`'s, its
`t` the months since a diagnosis at month 0, a function of the care table alone, read by
`check_treat_ledger` over the frame's months.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality and incidence tables at the attained 만나이; the 면책기간 and the 감액기간; the lapse curve and the premium's end; the 미지급형 cliff at the 납입기간's end; the 해약공제액's run-off; the 갱신 repricing every 120 policy months; renewal commission from policy month 12; the 100세 계약해당일 | the expense inflation, `inflation_factor(t) = (1 + inflation_rate)^(t // 12)` |

Expense inflation alone runs on the valuation clock (KRLIB-SEC-PLAN.md D7): its text is
`Cancer_KR_S`'s, now stepping on each anniversary of the valuation date, so the maintenance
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

On a point issued at `t = 0` the two clocks coincide, and every cell the two models share
agrees at every argument `Cancer_KR_S` evaluates inside its frame, but `pols_if_init()`, now
the count already in force at the valuation date, 0 for new business, `model_point()`, a
row of another table, and `result_pols()`, which gains `pols_new_biz`. Outside the frame,
at a month before issue or past its last row, this model's rates are 0 where
`Cancer_KR_S`'s lookups read its tables: on the anchor's twin S's `mort_rate(-1)` is
0.00102747, this model's 0.0.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Cancer_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
the opening state, each column measured at the valuation instant, the start of month 0,
before any month-0 event, a share or a value per policy in force:

| Column | What it holds at the valuation instant |
|---|---|
| `policy_count` | the policies in force; for a point not yet issued, the policies to be issued |
| `duration_mth` | the months in force, `0` for a policy issued at the valuation date, `−k` for one issued `k` months on, at most `Data.future_horizon_mth`, 120 |
| `pols_healthy_init` | the share never diagnosed with an invasive cancer |
| `pols_waived_ult_init` | the 일반암 / 고액암 (*ilban-am* / *gohaek-am*) lives more than 60 months from their diagnosis, premium waived |
| `pols_minor_ult_init` | the 특정소액암 (*teukjeong soaek-am*) lives more than 60 months from their diagnosis, still paying |
| `similar_avail_init` | the probability the once-only 유사암 (*yusa-am*) benefit is unused |
| `av_pp_init` | the 계약자적립액 (*gyeyakja jeoklipaek*, the policyholder's account) per policy in force |
| `premium_factor_init` | on the 10년 갱신형 (*gaengsinhyeong*, ten-year renewable) flag, the repricing the renewals before the valuation instant have given; 1 on every other point |

A point not yet in force, `duration_mth` 0 or less, holds the issue values: a healthy share
of 1, nothing diagnosed, the 유사암 benefit unused, no account and a factor of 1. The
healthy share, the cohorts and the two ultimates are every policy in force and sum to 1,
within `Data.state_sum_tol`, 1e-10. On a point counting 0 they may instead each be 0, as
the generator writes a row restated where every life has died or lapsed: `Cancer_KR_S`
holds no life there in any state, and its account is charged no 위험보험료 and its 유사암
tier used by no one, which shares of 0 reproduce and a split as at issue would not.

**The diagnosed cohorts** are the companion `diag_cohorts_sec.csv`, one row a point and a
lag: `point_id`, `lag`, the months since the cohort's diagnosis, 1 to 60, and its two
shares, `pols_waived_init` and `pols_minor_init`, each carried to the instant on its own
buckets' survival. The cohort at lag `l` is in select bucket `ceil(l / 12)` and graduates
to the next at `t = 12 ceil(l / 12) + 1 − l`: each bucket's twelve vintages leave on twelve
different months, which no bucket total can say, so the two columns of 60 lags are what
`Cancer_KR_S`'s formulas fix, and no Reference or column moves the length. A point holds
lags 1 to `min(60, duration_mth − W)`, `W` the 면책기간, three months on the shipped tier
table, since nothing is diagnosed inside it; a point valued in its first `W` months holds
none. A graduation at the valuation instant is in the opening state already: its cohort is
in the bucket it enters, so the graduation flows read 0 at `t = 0` on a point in force.

Each column is history. `Cancer_KR_S` rebuilds every one from issue on today's incidence,
tier, survival, care and lapse tables, `prem_int_rate` and the repricing rate; here they are
read as the row holds them, and a row read from `Cancer_KR_S` under References of its own
carries the history of that basis (UKLIB-SEC-PLAN.md K14). An event that falls at the
valuation date itself is month 0's, made at the valuation date's References and tables, as
on a point issued then: a 갱신 at the valuation instant reprices at today's rate.

`Data.model_point_table` refuses a table any formula could not read, as it is read, naming
the file, the column and every point at fault, and a state `Cancer_KR_S` never brings a
point to: the issue values on a point not yet in force, a repricing factor on a 비갱신형
point, the 유사암 tier used on a point without the diagnosis module, which pays it, and an
ultimate before the first cohort can leave its fifth select year; `Data.diag_cohorts`
refuses the companion the same way, naming its lines; and `Projection.proj_len` refuses a
point the contract does not issue, outside the issue ages 15 to 65 or past the 100세
계약해당일, a point past its frame, a point whose cohorts do not hold its lags, a 갱신형
point repriced before its first 갱신, and a Reference outside its domain, naming the
point. The model reads every column of `model_point_table_sec.csv` but `note`,
which describes the row for a reader, and the four that record where the generator took
each shipped row from: `row_kind`, `source_policy_id`, `source_mth` and `source_refs`. An
administration extract without them reads and projects the same numbers; `run_sec.py`
reads `policy_id`, and the generator's columns where the table carries them, to say where
a point came from.

## The model points

No row of `model_point_table_sec.csv` or `diag_cohorts_sec.csv` is typed by hand. Every one
is generated from `Cancer_KR_S` and its table by `tests/kr_sec_support.py`, from the
`Cancer_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Cancer_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Cancer_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Cancer_KR_S`'s worked example and its designs |
| 11 | derived | S point 1 at S month 2 | inside the 면책기간: no cohort, cover attaching at `t = 1` |
| 12 | derived | S point 1 at S month 12 | the 감액기간's end and the anniversary at `t = 0`, nine cohorts |
| 13 | derived | S point 1 at S month 16 | the first graduation, the month-3 cohort, at the instant |
| 14 | derived | S point 1 at S month 63 | the cohorts full, 60 lags, the ultimates still empty |
| 15 | derived | S point 1 at S month 64 | the ultimates opened at the instant |
| 16 | derived | S point 1 at S month 240 | the 20년납 end at `t = 0`, premiums stopping |
| 17 | derived | S point 1 at S month 447 | the account exhausted at `t = 0` |
| 18 | derived | S point 1 at S month 720 | the 100세 계약해당일: a one-row frame and the maturity at `t = 0` |
| 19 | derived | S point 2 at S month 64 | the female anchor, the ultimates opened |
| 20 | derived | S point 3 at S month 120 | the 갱신형 point's first 갱신 at `t = 0`, at today's rate |
| 21 | derived | S point 4 at S month 24 | the two-year 감액기간's end at `t = 0` |
| 22 | derived | S point 5 at S month 1020 | the youngest issue age's 100세 계약해당일, the longest cover's last row |
| 23 | derived | S point 6 at S month 120 | the oldest point at its 10년납 end |
| 24 | derived | S point 7 at S month 540 | the diagnosis-only point's 100세 계약해당일 |
| 25 | derived | S point 8 at S month 64 | the point without the diagnosis module |
| 26 | derived | S point 9 at S month 84 | the no-waiver 표준형 point, its surrender charge run off |
| 27 | derived | S point 9 at S month 240 | the no-waiver point at its 20년납 end |
| 28 | derived | S point 10 at S month 360 | the 30년납 point at the 70% 유사암 ratio, at its payment end |
| 29 | future | S point 9, 13 months on | to be issued at `t = 13` |
| 30 | derived | S point 3 at S month 245, under a 5% repricing | the 갱신형 point between its second and third 갱신, carrying 1.1025 |

A derived row's `policy_count` is the count `Cancer_KR_S` carries into that month, its
`pols_if(d)`, and its state what S holds there, so the row continues the S projection from
there: point 16 opens with 0.720477 policies, 94.5379% never diagnosed, 1.9659% and
0.8551% in the two ultimates, the 유사암 benefit unused at 97.7805%, and an account of
₩8,157,073.57 a policy. Its `policy_id` is the S row's with the month appended,
`KR-CA-0001-M240`, and a future row's carries the months to issue, `KR-CA-0009-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. Point 30 is read from
`Cancer_KR_S` run under a 5% repricing, which `source_refs` names, and projected at the
shipped 0%: its factor of 1.1025 is the history of another basis, which no row restated at
the shipped References holds, and the model's fingerprint holds the premiums it carries.

## Counts and timings

Every count of lives is `policy_count()` times a share per policy counted, a recursion that
holds no count, as in jplib's `Cancer_JP_SEC`: the never-diagnosed lives,
`pols_healthy_frac`; the two diagnosed states' twelve select buckets, `pols_waived_dur_frac`
and `pols_minor_dur_frac`, each one cell a month, reading the month before directly, where
`Cancer_KR_S`'s buckets ran two cells a month through their exposures; the month's
diagnoses and graduations, the `*_frac` cells; and the risk premium the account is charged,
`claims_frac`. So the count enters the projection once, and no value per policy, the
account, the surrender value, the 유사암 ledger, moves with it.

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Cancer_KR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if` less the month's new business as it enters, the policies voided by the
  validity adjustment left out where `void_adjust` is on;
- `BEF_DECR`, `pols_if(t)`, the count that weights row `t`, healthy plus diagnosed;
- `BEF_LAPSE`, after the month's deaths;
- `AFT_DECR`, after its lapses, which is the count carried into `t + 1`.

The recursions' base is `t_entry()`, the first month on the books: 0 for a point in force
or issued at the valuation date, `k` for one issued `k` months on, and nothing is counted
before it. At the frame's last row, the 100세 계약해당일, `pols_maturity` takes the lives
left and no cash flow moves, so the count carried into `t = proj_len()` is 0.0.

The validity adjustment, `void_adjust` on, voids at issue the policies diagnosed inside the
면책기간, on new business alone: a point in force at the valuation date carries its state.

Each check's tolerance that a count enters is scaled by `max(policy_count(), 1)`, and
`check_net_cf`'s by the sum assured too, where `Cancer_KR_S`'s are absolute: a residual is
rounding on that many lives, and the checks close on ten million policies.

## Departures from Cancer_KR_S

Each rewritten formula, and why. A formula not named here is `Cancer_KR_S`'s own.

| Cells | Why |
|---|---|
| `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`, `is_active`, `pols_new_biz` | the two clocks and the count, new; `duration_mth` a closed form, not `BasicTerm_SE`'s recursion |
| `pols_healthy_init`, `pols_waived_init`, `pols_minor_init`, `pols_waived_ult_init`, `pols_minor_ult_init`, `similar_avail_init`, `av_pp_init`, `premium_factor_init` | the opening state's accessors, new; the cohorts read from the companion |
| the `*_frac` cells, and every count as `policy_count()` times one | count-free shares, as in `Cancer_JP_SEC` |
| `pols_waived_dur`, `pols_minor_dur`, `waived_grad`, `minor_grad` | one cell a month, based at `t_entry()`; a graduation from the cohorts read at its own month |
| `pols_if_at`, `pols_if_init`, `pols_death`, `pols_lapse`, `pols_maturity`, `result_pols` | `BEF_NB`, the count in force at the valuation date, the outflows inside the frame, and the new business beside the count |
| `age`, `policy_year`, `cover`, `cover_similar`, `reduction_factor`, `in_force`, `prem_payable`, `pay_months` | the policy clock, each answering for a month outside the frame |
| `mort_rate`, `lapse_rate`, `inc_rate`, `tier_share`, `excess_hazard`, `benefit_ratio`, `tier_wait_months`, `mort_rate_waived_mth`, `mort_rate_minor_mth` | 0 outside the frame, and each table read through the `Data` cell that checked it; no rate is read before issue, the diagnosis shares, `result_pols`' rates and two residuals answering 0 there without reading one |
| `similar_avail`, `similar_used`, `treat_avail`, `treat_cum_pp` | the 유사암 ledger opening at the tier used before the valuation date; the treatment ledger on the cohort's clock |
| `premium_factor` | the factor read, and stepped at each 갱신 after the valuation date |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_new_biz(t)` alone |
| `av_pp`, `surr_chg_pp` | the account opened at `av_pp_init`, its floor written value first, `max(V, 0.0)`, so that a NaN stays NaN and fails a check, where `Cancer_KR_S` wrote `max(0.0, V)`; the surrender charge's run-off on the policy clock |
| `cv_pp` | the 미지급형 cliff at the 납입기간's end on the policy clock, `duration_mth(t)` |
| `risk_prem_pp` | the 위험보험료 the account is charged, read from the shares per policy counted, 0 where no policy is |
| `void_prob` | the validity adjustment on new business alone |
| `claims`, `claim_expenses`, `diag_*` | the claims on the shares, kind by kind |
| `proj_len` | the frame from the valuation date, and every refusal named above |
| the ten checks | the count's three checks' tolerances scaled with `policy_count()`, where `Cancer_KR_S`'s read `pols_if_init()`, and `check_net_cf`'s with it too, beside the sum assured; each floor value first; the duration ledger reading the companion's cohorts; the statement's residual 0 from `t = proj_len()` on, where `Cancer_KR_S`'s lookup raised `KeyError` |
| `Data.model_point_table`, and the new `Data` cells | the in-force interface, the menus and the ranges; each assumption table checked before a value of it is read |

What `Cancer_KR_S`'s own checks reject the frame refuses by name instead: a stay cap below
the longest mean stay, a 미지급형 value during the 납입기간 other than nil, a post-payment
ratio outside 0 to 1. And the loadings each have their bound, found float by float: the
incidence loading may not take a month's invasive or 유사암 incidence past 1, nor the
diagnosed lapse loading the largest monthly lapse rate.

## Tests

`tests/test_cancer_kr_sec.py` holds the plan's tests (KRLIB-SEC-PLAN.md §5) and the product's
facts: the splice, each S point restated in force at months that straddle the product's
events and continuing S's projection in every cell; future new business, S's projection
`k` months on; the recursions' rules and the chains one cell a month; the count algebra on
the committed points; the malformed tables and cohorts, the contract's bounds and each
Reference's domain; regeneration; and the Phase 1 fingerprint. By default it runs a core
of the splice grid, which a test holds to reach every branch the full grid reaches; with
`KRLIB_SEC_FULL=1` it runs the rest. `tests/test_model_conventions_kr.py` holds the twins
to `Cancer_KR_S` cell by cell.
