# In-Force Implementation Notes

**Status:** Draft, 2026-12-06. `Cancer_JP_SEC` is [`Cancer_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their cover, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model's next step
adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Cancer_JP_S` on another time axis, and it reads `Cancer_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and so is the
> incidence basis, the 罹患率 of 全国がん登録 by five-year age band, which
> [`model.md`](model.md) cites; everything else is a **[std]** standardization, the sex
> split of that basis, the mortality table, a documented proxy for 第三分野標準生命表2018,
> the post-diagnosis survival, the relapse hazard, the care frequencies, the expense scale
> and the premium among it. Replace the assumption tables with company data before drawing
> any conclusion from the numbers.

## Run it

```bash
python products/cancer/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/cancer/run_sec.py 10         # point 10: the anchor cell in force 27 months
python products/cancer/run_sec.py --block    # every model point, summed row by row
```

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `Cancer_JP_S`'s
point 1's, with the policy counts and the ledgers behind them. Three lines to the same
thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/cancer/Cancer_JP_SEC")
model.Projection[10].result_cf()
```

`Projection` takes a `point_id`, as `Cancer_JP_S`'s does, until the model's C step indexes
it by position. `result_cf()` has `Cancer_JP_S`'s columns — `pols_if`, `pols_healthy`,
`pols_cancer`, `premiums`, the nine claim lines from `claims_diag` to `claims_lapse`,
`expenses`, `claim_expenses`, `commissions` and `net_cf` — with one row per month from the
valuation date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on
the same rows: `Cancer_JP_S`'s columns, the three states, the decrements, the triggers, the
in-situ allowance, the two ledgers and the rates, with `pols_new_biz`, the policies issued
in the month, second.

For a point in force the runner prints, beside its frame, the state it opens with: the
shares of its count never diagnosed, locked in a two-year cycle and out of one; the
上皮内新生物 allowance per never-diagnosed policy; the treatment months and the 先進医療
reimbursements paid per diagnosed policy, the rider marked when it is exhausted; the lapse
ratio the selective loading reads; and the 定期 repricing so far.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "gan hoken (cancer insurance)", the chassis
"shushin" and "teiki", and amounts are in JPY.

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
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  attained 満年齢, which keys the mortality table, the 罹患率 band and its sex factor, and
  the stay table's band. `end_mth()` is `Cancer_JP_S`'s frame from issue on that clock, the
  policy month cover ends at: `12 (omega_age() − x + 1)`, to the end of the terminal age of
  the point's sex. `BasicTerm_SE` reaches the same numbers by adding one a month, a
  recursion as long as the frame; the closed form needs no such chain of calls.

Point 10 is the anchor cell in force 27 months. At `t = 0` it is in policy year 3, at
attained age 42, and its frame has 897 rows, `t = 0 … 896`; `Cancer_JP_S` projects the
same months as its rows 27 to 923. Point 21 is the no-waiver point to be issued 13 months
after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 901 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the 罹患率 band, its sex factor and the stay table's band at the attained age; the lapse table by policy year; the 90-day waiting period; the 65歳払済 premium end; the ten-year renewals of the 定期 flag; renewal commission from the second policy year; the end of cover at the terminal age | expense inflation, `expense_maint(t) = 250 × 1.01^(t // 12)` |

The two-year cycle runs from each payment trigger, a difference of months both clocks
measure alike. Expense inflation alone runs on `t`, stepping on each anniversary of the
valuation date, so the maintenance charge is in valuation-date yen, for every point alike.
Acquisition, ¥20,000 per policy issued, and the initial commission, 1.5 times the
annualized premium per policy issued, are charged in the issue month and not inflated, as
in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Cancer_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Cancer_JP_S` charges acquisition and the initial commission once a point,
in its first month, whatever the point's count, where this model charges them per policy
issued; the two agree at a count of one policy, the count every `Cancer_JP_S` point
carries.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Cancer_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
nine columns of opening state, each a scalar; a companion, `locked_pipeline_sec.csv`,
holds the tenth, the lives inside a two-year cycle, by the months since its trigger. Each
is measured at the **valuation instant**, the start of month 0, before any month-0 event:
what `Cancer_JP_S` carries into the month the point is valued at. An event that falls at
the valuation date itself is month 0's, the projection's first, made at the References and
the tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on the 定期 point valued in its 120th policy
month, its first renewal falls at `t = 0` and reprices at the valuation date's
`renew_reprice_rate`. A cycle that runs out at the valuation instant is open, as
`Cancer_JP_S`'s state entering that month already holds the cohort it releases. Each
column is what the policy has had, never re-derived from a Reference or a table, which is
an assumption from the valuation date on, so that an assumption changed there reaches back
over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_healthy_init` | a share of the policies in force, 0 to 1 | never diagnosed with an 悪性新生物: the lives that pay premium on the composite and still carry the first-diagnosis benefit |
| `pols_open_init` | a share of the policies in force, 0 to 1 | diagnosed, the cycle run out: eligible for a repeat payment; 0 before policy month `C + W`, 27 as shipped |
| `insitu_avail_init` | a probability per never-diagnosed policy, 0 to 1 | that the once-only 上皮内新生物 (*jōhinai shinseibutsu*, carcinoma in situ) tier is unused |
| `treat_months_init` | months per diagnosed life, zero or more, to the point's `treat_cap` within what its check allows | the がん治療給付金 months paid toward the lifetime cap, the cohort average first diagnoses have diluted |
| `adv_paid_init` | yen per diagnosed life, zero or more, to the cap it draws on within what its check allows | the 先進医療 (*senshin iryō*, advanced medicine) 技術料 paid toward the lifetime cap, diluted likewise; 0 without the rider |
| `adv_capped_init` | 0 or 1 | whether the 先進医療 rider was exhausted before the valuation date, its ledger having reached the cap; 0 without the rider |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses while never diagnosed, `Cancer_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort in force and never diagnosed, `Cancer_JP_S`'s count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |
| `premium_factor_init` | a factor, above 0 | the repricing the 定期 flag's renewals before the valuation date have given; 1 on the 終身 chassis |

`locked_pipeline_sec.csv` holds, for each point in force, one row a `lag`, the months since
the payment trigger that started a cohort's cycle, from 1 to `cycle_months − 1`:
`pols_locked_init`, the cohort carried to the valuation instant on the diagnosed survival,
a share of the policies in force. The diagnosis benefit repeats at most once in `C` months
from the previous trigger, and `Cancer_JP_S` writes that as a delay, each cohort unlocking
`C` months after its trigger, carried on the diagnosed decrements alone, so the locked
lives are history no scalar holds: the cohort at lag `k` unlocks at `t = C − k`. A point
holds a row for each lag from 1 to `min(C − 1, duration_mth − W)`, 0 or not, since no
trigger falls inside the waiting period, so the pipeline fills over the first `C + W − 1`
months, 26 as shipped; a point not yet in force holds none. `point_id` is the only key to
a point. Diagnosed lives are not carried by the months since diagnosis: the excess hazard
is flat over the diagnosed lifetime, so the diagnosed state needs no cohorts but the
cycle's.

A value standing for an event is carried with a flag beside it (UKLIB-SEC-PLAN.md §6.2,
*Record — M3*): read off the ledger alone, a 先進医療 rider exhausted before the valuation
date would reopen under a cap raised at it, where `Cancer_JP_S`'s room, `max(0, cap − V)`,
reads room again. The ledger is an expected value per diagnosed life, diluted each month
by the month's first diagnoses, so it reaches its cap only where a month's frequency is 1,
`adv_freq` at the 12 a year `proj_len()` allows, and nobody is newly diagnosed, as on a
female point past 100, where the sex limb is 0; no `Cancer_JP_S` run at the shipped
frequency sets the flag. The treatment ledger needs none: its cap is the point's
`treat_cap`, a term of the contract no Reference moves.

The model reads every column; `row_kind`, `source_policy_id`, `source_mth` and
`source_refs`, which record where the generator took each shipped row from, it never reads,
and an administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the eleven in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a flag, `adv_rider`, `disch_rider` or
`repeat_conditioned`, that is not True or False, or 0 or 1, since `Cancer_JP_S` reads each
with `bool`, and `bool` of a blank or of the text "False" is True; a chassis, a sex, a
premium period, a premium mode or a waiver trigger it does not know; an issue age, a cycle,
a waiting period or a treatment cap that is not a whole number below `2**53` in size, which
`Cancer_JP_S` reads with `int`, so that a cycle of 2.5 would be 2; an amount that is not a
number, zero or more, a premium that is not a number above 0, and an in-situ grading
outside 0 to 1; an opening share outside 0 to 1, a treatment or 先進医療 ledger below 0,
which `proj_len()` holds to its cap, a flag that is not 0 or 1 and a repricing factor
that is not above 0; a lapsed share and a cohort's share summing past 1, being
shares of one cohort that no life is in twice; a point not yet in force with any state but
its issue values; a 先進医療 ledger or flag other than 0 without the rider, and a repricing
factor other than 1 off the 定期 chassis; and a share out of its cycle before policy month
`C + W`. `Data.locked_pipeline()` refuses a key that is not whole, a `point_id` that is no
point of the table, a point and lag twice, a lag outside 1 to the point's `C − 1` and
`duration_mth − W`, a share outside 0 to 1, and a point whose three states do not sum to 1
within `state_sum_tol`, `1e-10`. `Data` also checks each assumption table before a value of
it is read: each key whole, below `2**53` in size and unique, the mortality table's ages
running one row an age from its first to each sex's last, the lapse table's policy years
from 1 and the 罹患率 bands five years apart, each without a gap, every rate a number in its
range, the sex factor among them, which `Cancer_JP_S`'s clamp would read blank as 0.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point, in this order:

- first, on every point, a Reference outside the domain it has on every point, so that
  every point refuses it alike: each Reference any point reads, every point or some, when
  it is not a finite number, `cancer_death_share` whatever `net_of_cancer`; each bound of
  the contract, `issue_age_min`, `issue_age_max`, `omega_age_max` and `cycle_months_max`,
  when it is not whole, since at NaN or an infinity it would bound nothing; a terminal age
  that is not a whole number of years, 0 or more; and each Reference every point reads
  outside its domain: `mort_be_factor`, the incidence, stay, surgery and outpatient
  frequencies and `sel_lapse_lambda`, zero or more; `mort_age_offset`, `sel_lapse_ref` and
  `treat_prob`, from 0 to 1; each switch, `net_of_cancer`, `hosp_age_gradient` and
  `void_adjust`, True or False, or 0 or 1; `rel_rate` from 0 to 12, so that a month's
  relapse is a probability; `adv_topup_cap` and `adv_cap`, zero or more, since every
  point's claim and ledger residual read them; `comm_renewal_start` a whole number of
  months, zero or more; and `roll_fwd_tol` finite;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 75, as `Cancer_JP_S` refuses, naming no point; a terminal age of
  the point's sex above `omega_age_max`, 118, above the mortality table's last age for the
  sex, or below the issue age; a cycle outside 1 to `cycle_months_max`, 24, the pipeline's
  width, where `Cancer_JP_S`'s look-back recurses without end at 0; and a 65歳払済 point
  issued at 65 or later, which pays no premium. So no frame runs past the end of age
  `omega_age_max`: from an issue age of `issue_age_min` or more, at most 1,188 months, the
  contract's longest cover, which the compiled model's `t` cache will be sized from;
- a point whose cover ended at or before the valuation date;
- a cycle pipeline that does not hold exactly the lags the point reads;
- a Reference outside its range on the points that read it: `cancer_death_share`, from 0
  to 1, where `net_of_cancer` is on; on a 先進医療 point, `adv_freq` from 0 to 12, so that
  a month's frequency is at most 1 and the reimbursements never pass the room left, and
  `adv_sev` and `adv_topup_rate` zero or more; on a 退院一時金 point, `disch_mult` zero or
  more and `disch_qual_share` from 0 to 1; `lapse_canc_factor`, zero or more, on a point
  whose waiver does not fire on diagnosis; and on a 定期 point, `renew_reprice_rate` above
  −1, and `renewal_months` a whole number of months, 1 or more. A cap that bounds a `min`
  second would lose a NaN there without a word, `min(x, nan)` being `x`, and an infinity
  would bound nothing;
- a ledger opened past the cap it draws on by more than half what its check allows in the
  valuation month, where the draw is 0: `treat_months_init` above the point's `treat_cap`
  by more than `roll_fwd_tol / 2`, and on a 先進医療 point `adv_paid_init` above
  `adv_cap_eff()` by more than `roll_fwd_tol` times `adv_cap`, halved. The other half is
  the rounding's: a ledger past its cap draws nothing and moves only by its dilution, whose
  two roundings carry it up by at most 2⁻⁵² of itself a month, so over a frame of at most
  1,308 months by 3.5e-12 months on a 12-month cap and 1.7e-11 on a 60-month one, under
  half the shipped tolerance on any cap of 172 months or less, and by 2.9e-13 of the
  先進医療 cap. So a ledger the frame accepts closes its check in every month; every state
  `Cancer_JP_S` reaches is accepted, a ledger a few ulps past its cap among them; and a
  ledger flagged capped, which draws on itself, is not refused, a cap lowered below it
  leaving the rider closed;
- a diagnosed lapse loading under which a month's lapse could pass 1: `lapse_canc_factor`
  times the lapse table's largest monthly rate, `Data.lapse_rate_mth_max()`, must be 1 or
  less on a point that reads it;
- a loading under which a month's incidence could pass 1, each path bounded in its cell's
  own order, so that the bound is the largest value the cell can take, float for float:
  the incidence table's largest rate on either sex limb, `Data.inc_rate_max()`, times the
  loading at a lapse ratio of 1, `1 + sel_lapse_lambda (1 − sel_lapse_ref)`, and a twelfth
  of that, as `inc_rate_mth` takes it, must be 1 or less, where the never-diagnosed lives
  would go below 0; and `insitu_share` times the loaded rate, and a twelfth of that, as
  `insitu_rate_mth` takes it, must be 1 or less, where the in-situ tier would go below 0.

Expense and commission levels and expense inflation are not refused: a non-finite one
reaches `net_cf` and fails `check_net_cf`.

## The model points

No row of `model_point_table_sec.csv`, and no row of `locked_pipeline_sec.csv`, is typed by
hand. Every one is generated from `Cancer_JP_S` and its table by `tests/jp_sec_support.py`,
from the `Cancer_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and
compare, so an edit to a `Cancer_JP_S` row reaches them or fails the suite. In the source
repository, `python tools/gen_sec_points.py Cancer_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `Cancer_JP_S`'s worked example, the anchor cell, and its variants: both sexes, both chassis, the three in-situ gradings, the 12-month treatment cap, the 65歳払済 period, the oldest issue age, the no-waiver design and both riders |
| 9 | derived | S point 1 at S month 12 | the anchor cell at its first anniversary: its pipeline nine lags deep, no cycle yet run out, renewal commission from `t = 0` |
| 10 | derived | S point 1 at S month 27 | at `C + W`: the pipeline full and the first cycles run out at the valuation instant |
| 11 | derived | S point 1 at S month 51 | at `W + 2C`: the first repeats' cycles running out at the valuation instant |
| 12 | derived | S point 6 at S month 2 | the oldest point, issued at 75, inside its waiting period: cover attaching at `t = 1` |
| 13 | derived | S point 3 at S month 120 | the 定期 point at its first renewal, at `t = 0`, its repeats conditioned on treatment |
| 14 | derived | S point 4 at S month 276 | its 12-month treatment cap binding at `t = 0`: 11.9471 months paid, 0.0529 left |
| 15 | derived | S point 4 at S month 481 | past 100, where the female limb is 0 and nobody is newly diagnosed: its treatment ledger at the cap |
| 16 | derived | S point 5 at S month 540 | the 65歳払済 point issued at 20 at its premium end: no premium from `t = 0` |
| 17 | derived | S point 8 at S month 120 | the 退院 rider's 65歳払済 point at its premium end |
| 18 | derived | S point 7 at S month 60 | the no-waiver point: its diagnosed lives paying premium and lapsing |
| 19 | derived | S point 1 at S month 720 | the anchor cell at 100, the 100+ band, where the sex factor's clamp binds |
| 20 | derived | S point 1 at S month 912 | the anchor cell in the first month of its terminal age: every policy dies in month 0 |
| 21 | future | S point 7, 13 months on | to be issued at `t = 13` |
| 22 | derived, under `adv_freq` 12 | S point 1 at S month 240 | its 先進医療 ledger ¥19,806,837.88, its room of ¥193,162.12 binding at `t = 0` and reopening as first diagnoses dilute it |
| 23 | derived, under `adv_freq` 12 | S point 7 at S month 660 | its 先進医療 ledger ¥19,981,903.12, nobody newly diagnosed past 100, its room binding in every month in force |
| 24 | derived, under `adv_freq` 12 | S point 7 at S month 700 | its 先進医療 ledger at the cap since S month 661, and flagged |
| 25 | derived, under `renew_reprice_rate` 0.05 | S point 3 at S month 245 | its two renewals' repricing, 1.1025, carried, the third falling at `t = 115` |

A derived row's `policy_count` is the count `Cancer_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.831357 policies, 0.997110 of them never diagnosed,
0.002770 locked in a cycle and 0.000120 out of one, an in-situ allowance of 0.999640,
1.1457 treatment months and ¥6,874.50 of 先進医療 reimbursements per diagnosed life, and a
lapsed share of 0.166323 of its cohort, 0.828955 of which is in force and never
diagnosed. Its `policy_id` is the S row's with the month appended, `CA-000001-M27`, and a
future row's carries the months to issue, `CA-000007-F13`. Row `t` of a generated point is
month `t + source_mth` of its S point.

At the shipped References the 先進医療 ledger peaks at ¥299,764 of its ¥20,000,000 cap and
the 定期 renewals do not reprice, so on rows 9 to 21 a 先進医療 ledger or a repricing lost at
the valuation date would move no cash flow; the treatment cap, a column of the point,
binds on rows 14 and 15. Rows 22 to 25 are read from `Cancer_JP_S` under References of
their own, which `source_refs` records, each at a month where its path decides the cash
flow, so that the model's fingerprint, which projects the committed rows at the shipped
References, holds each: the 先進医療 room binding and reopening, the room binding in every
month, the rider exhausted and flagged, and the repricing carried (UKLIB-SEC-PLAN.md
§6.2, *Record — M3*). Projected at the shipped References, each is a policy whose history
ran under another assumption.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, before the
validity adjustment, which acquisition and the initial commission are charged on.
`pols_if_at(t, timing)` keeps `Cancer_JP_S`'s three timings and adds
`basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t` that enter it, so 0 in a point's
  issue month and `pols_if(t)` in every other;
- `"BEF_DECR"`, that count plus the policies issued in month `t`, less the validity
  adjustment where `void_adjust` is on, before month `t`'s decrements, which `pols_if(t)`
  returns;
- `"BEF_LAPSE"`, after the month's deaths, before its lapses, summed over the two states,
  each decremented on its own mortality basis;
- `"AFT_DECR"`, the end of the month, after the deaths and the lapses: `"BEF_NB"` at
  `t + 1`, so that next month's new business is no part of this month's survivors. In the
  last month of cover these are `Cancer_JP_S`'s survivors, 0 at the shipped rates, the
  terminal age's rate of 1 having taken every life in its first month.

Any other timing raises. A first diagnosis is not a decrement: it moves a life from the
never-diagnosed state to the diagnosed one before the month's decrements, leaving
`pols_if` the same at every timing.

Each state is carried **per policy counted**, as a share of the point's `policy_count`
that holds no count: `pols_healthy_frac`, `pols_locked_frac` and `pols_open_frac`, with
the month's transitions beside them, `diag_first_frac`, `diag_rep_frac`, `trig_frac`,
`insitu_ev_frac` and `unlock_frac`, run `Cancer_JP_S`'s recursions in its own products and
order, and each count is `policy_count()` times its share. So a count scaled moves no
per-policy value: the treatment and 先進医療 ledgers, diluted by first diagnoses, and the
in-situ tier's consumption, which `Cancer_JP_S` writes as ratios of its counts, read the
shares, and a point that counts no policy carries its ledgers as one that counts one. The
share of the issued cohort in force and never diagnosed, `cohort_frac(t)`, is a chain of
its own beside them, `Cancer_JP_S`'s never-diagnosed recursion on its one policy issued,
opening from `cohort_frac_init`. The lapsed share `lapse_cum(t)` adds each month that
share's own lapses, `(c(t) − c(t) i(t) cover(t)) (1 − q(t)) w(t)` on `cohort_frac`, where
`Cancer_JP_S` divides the month's never-diagnosed lapses by its count at issue, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves
neither, nor the incidence their loading loads. The in-situ allowance, the treatment
months and the 先進医療 ledger each open at `t_entry()` from their columns, at their issue
values on a point issued at or after the valuation date, and run one cell a month. On a
model just read, a cold `net_cf` in the last month runs 12 cells deeper than one a month,
the count's chain 10, the locked share, the treatment months and the 先進医療 ledger 9, the
never-diagnosed share and the in-situ allowance and its use 7, and the open share, the
cohort's share and the lapsed share 5, at the longest cover of each design, issued at 20,
now and 120 months on, with both riders and every switch on.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB") = pols_death(t) + pols_lapse(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The diagnosed state closes as `Cancer_JP_S`'s does,

```
pols_cancer(t + 1) = (pols_cancer(t) + diag_first(t)) × sc(t)
```

against the separate locked and open recursions, the pipeline's cohorts among them, and the
locked state as the triggers of the last `C` months carried on the diagnosed survival, the
pipeline's cohorts standing in for the months before the valuation date.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Cancer_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality, incidence, relapse
and lapse rates, the stay, the treatment and 先進医療 draws, every claim, the premium and
the expenses are zero outside cover, before any table or rate is read. The waiting period
is `cover(t)`, 1 from policy month `W` inside cover: a point in force past it has it
behind it, and one inside it runs out the rest of it on the policy clock, as point 12
does, its cover attaching at `t = 1`.

## Departures from Cancer_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` from the opening state, and each count is the point's count
times a share. Twenty-seven cells of the projection are new, and fourteen of `Data`; none of
`Cancer_JP_S`'s is gone. The twin
identity compares every cell the two share on the twins of `Cancer_JP_S`'s points, and a
cell of `Cancer_JP_S`'s that this model lacked would fail it.

| Cells | `Cancer_JP_S` | `Cancer_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, on a bound or computation Reference not whole, past cover, on a pipeline that does not hold the lags the point reads, on a Reference outside its domain, on a loading that would carry a month's incidence or diagnosed lapse past 1 and on a ledger past its cap by more than its check allows | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `issue_age`, `omega_age` | `issue_age` raises outside 20 to 75, naming no point; `omega_age` the Reference as it stands | `issue_age` the column, its bounds refused in `proj_len()` by name; `omega_age` an int, its Reference refused in `proj_len()` when not whole | A refusal names its point, and sits where no chain recurses |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column times `1 − void_prob()`, at `t = 0` | `policy_count()` on a point in force, 0 on any other; new business enters in its issue month, less the validity adjustment | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_healthy`, `pols_locked`, `pols_open`, `diag_first`, `diag_rep`, `trig`, `unlock`, `insitu_ev`; each one's share, `_frac`, new; `pols_healthy_init`, `pols_open_init`, `pols_locked_init`, new | recursions on the counts, from `pols_if_init()` never diagnosed at `t = 0` | `policy_count()` times a share that runs `Cancer_JP_S`'s recursion, opening at `t_entry()` from the opening shares and the pipeline | The count enters once, and the per-policy values hold no count |
| `unlock` | the trigger cohort of month `t − C`, none before `t = C` | where `t − C` is before the valuation date, the pipeline's cohort at lag `C − t`, carried on from month 0; 0 at `t = 0` on a point in force, the cohort whose cycle runs out at the valuation instant being in `pols_open_init` already | The cycle's locked cohorts are history no scalar holds |
| `pols_if_at` | three timings; `"AFT_DECR"` is `pols_if(t + 1)` | `"BEF_NB"` added; `"AFT_DECR"` is `"BEF_NB"` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `void_prob` | the incidence of month 0, on every point | the incidence of the issue month, on new business; 0 on a point in force | The validity adjustment is made at issue, and a count in force has had it |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + lapsed(t − 1) / pols_if_init()`, from 0 at `t = 0` | `lapse_cum(t − 1)` plus the lapses of `cohort_frac`, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `insitu_avail`, `insitu_used`, `treat_months`, `adv_paid`; `insitu_avail_init`, `treat_months_init`, `adv_paid_init`, new | from 1 and 0 at `t = 0`, the ledgers diluted by the counts | from the column at `t_entry()`, the ledgers diluted by the shares | The ledgers carried in (K14) |
| `adv_pay`, `check_adv_cap_resid`; `adv_capped_init`, `adv_cap_eff`, new | the room against today's `adv_cap` | the room against `adv_cap_eff()`, the ledger itself once the rider was exhausted before the valuation date, whatever today's cap; 0 outside cover | An exhausted rider stays closed under a cap raised at the valuation date |
| `premium_factor`; `premium_factor_init`, new | `(1 + r)^(t // 120)`, 1 at `r = 0` | `premium_factor_init()` times `(1 + r)` for each renewal from the valuation instant on, on the policy clock; 1 outside cover | The repricing so far is history, and a renewal at the valuation instant is month 0's |
| `sel_lapse_factor`, `paid_months`, `adv_pay`, `sex_factor`, the cap checks' residuals | `max(0.0, …)`, `min(2.0, max(0.0, …))` | `max(…, 0.0)`, `min(max(…, 0.0), 2.0)`, value first | A NaN stays NaN, and fails the check it reaches; the two agree in value, a zero's sign apart |
| `paid_months`, `adv_pay` | `min(p, room)` | the room itself where it is NaN, else `min(p, room)` | `min(p, nan)` is `p`, which would pay a NaN ledger in full; a NaN draw fails the ledger's check |
| `cover`, `premiums`, `expenses`, `commissions`, `claims`, `claim_expenses`, `maint_expenses`, `mort_rate`, `mort_rate_canc_mth`, `lapse_rate`, `lapse_rate_canc_mth`, `inc_rate`, `inc_rate_both`, `relapse_rate_mth`, `hosp_rate_mth`, `hosp_stay_days`, `surv_canc`; `pols_death`, `pols_lapse`, `pols_if_at`'s `"BEF_LAPSE"` and `"AFT_DECR"`, `diag_first_frac`, `diag_rep_frac`, `insitu_ev_frac` and `check_net_cf_resid` | unguarded: no `Cancer_JP_S` frame has a month outside cover | zero outside cover, and `surv_canc` 1, before any table or rate is read; `cover` from policy month `W` | Before issue `Cancer_JP_S`'s lapse lookup reads policy year 0, and its age reads fall below its tables |
| `expenses`, `commissions` | acquisition and the initial commission once a point at `t = 0`, whatever its count; renewal from `t ≥ 12` | on `pols_new_biz(t)`, per policy issued; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor`, `premium_factor` | Python's power | the same power, raising `OverflowError` where it is infinite from a finite base, as modelx's power does first | The compiled model's power returns infinity there (USLIB-SEC-PLAN.md, *Record — M22*) |
| `mort_rate_at_age`, `inc_band_at_age`, `sex_factor`, `surv_5y`, `lapse_rate`, `hosp_stay_days` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality or stay table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a blank sex factor 0 under the clamp, and a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_cycle_ledger_resid` | the triggers of the last `C` months | the same from `t_entry()`, and the pipeline's cohorts for the months before the valuation date | The locked lives at the valuation date are the pipeline's |
| `check_pols_roll_fwd`, `check_cancer_roll_fwd`, `check_cycle_ledger`, `check_net_cf` | `roll_fwd_tol` times `max(pols_if_init(), 1)`, and the premium for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `check_insitu_ledger` | the months with `pols_healthy(t) > 0` | the months with `pols_healthy_frac(t) > 0` | A point that counts no policy is checked as one that counts one |
| `Data.inc_rate_max`, `Data.lapse_rate_mth_max`, new | — | the largest incidence and monthly lapse the tables give | The loadings' bounds in `proj_len()` |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Every `max` that `Cancer_JP_S` writes bound first, `max(0.0, …)`, is written value first,
in the projection's cells and in its checks' residuals alike, so that a NaN reaches what
reads it: a check's residual then fails the check. The two forms agree in value; they can
differ in the sign of a zero. The mortality cap keeps `Cancer_JP_S`'s form, `min(q, 1.0)`,
its bound second since M0. Each other `min` takes a bound that is not a literal second —
the treatment room, the 先進医療 room and the top-up cap — and `proj_len()` holds every
input of each to a finite number. And a room that is NaN is the draw, which `min` would
lose, so that a ledger that were NaN would draw NaN and fail its check.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Cancer_JP_S`'s eight points, every cell `Cancer_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_cancer_jp.py` holds here with no number copied. It also holds
the family's other rules: every frame opens at `t = 0`, `pols_if` is the `"BEF_DECR"`
count, new business enters once, and nothing happens before issue.

`tests/test_cancer_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the waiting period's end, the anniversary, the
  pipeline filling and the first cycles running out, the lapsed share crossing the
  loading's reference, the 定期 renewals, the 65歳払済 premium end, the 罹患率 bands' edges
  and the 100+ band, the caps binding, the mortality cap at the terminal age and the last
  months — continues its S projection from there, in every cell, with every switch that
  ships off switched on and expense inflation at 0.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each design, and no cell a
  chain recurses through formats a refusal, whose code a compiled frame would hold at
  every level of the chain.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every switch on scaling every flow and moving no per-policy value, bit for bit, the
  ledgers among them, and the checks closing on ten million policies.
- **Validation**: each malformed model point table, pipeline or assumption table refused by
  name, each range held one float past its edge, a key written as a float read as
  `Cancer_JP_S` reads it, and each table read the same with its rows in any order; each
  bound of the contract refusing the value just past it; each Reference refused outside its
  domain, NaN and infinity among it, and each loading that would carry a month's incidence
  or diagnosed lapse past 1, one float past its edge, each path in its cell's order; each
  ledger opened past its cap by more than half what its check allows refused, and one at
  the edge projecting and closing its check in every month; each check failing a residual
  that is NaN; and every state `Cancer_JP_S` reaches accepted in force.
- **Regeneration**: the committed table and its pipeline are what the generator makes of
  `Cancer_JP_S` today.
- **History**: each opening column read and not recomputed, read from S under References
  of its own and asserted by value, and worked by hand where it departs from what the
  References give: the three states and the pipeline, each cohort unlocking at
  `t = C − lag`; the in-situ allowance; the treatment ledger binding its room from `t = 0`;
  the 先進医療 ledger and the flag that keeps an exhausted rider closed under a raised cap;
  the lapsed share and the cohort's share; and the repricing carried.
- The policy clock under the premium end, the waiting period, renewal commission and the
  定期 renewals; the claims' total in `Cancer_JP_S`'s order; the mortality cap binding in
  both models and a NaN that reaches a bound staying NaN, a NaN ledger drawing NaN among
  them; the values outside cover; the block; an in-force extract without the generator's
  columns; the runner; the docstrings; and what the default run's core of the splice grid
  reaches.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it.
