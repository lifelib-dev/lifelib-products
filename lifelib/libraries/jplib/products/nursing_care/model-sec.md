# In-Force Implementation Notes

**Status:** Draft, 2026-12-12. `LTC_JP_SEC` is [`LTC_JP_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of their cover, and policies to be written in the ten years after
it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is
the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model's next step
adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `LTC_JP_S` on another time axis, and it reads `LTC_JP_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, the either/or
> public-certification and company-basis trigger, the once-only 介護一時金 that does not
> terminate the contract, the survival-tested 介護年金 in advance with its ten-instalment
> cap, the waiver firing one grade below the lump sum and the nil surrender value, which
> [`model.md`](model.md) cites, and the morbidity basis is built in public from the
> government's 認定率 and grade composition; everything else is a **[std]**
> standardization, the mortality table, a constructed proxy for 第三分野標準生命表2018, the
> care-state mortality multiple, the logistic through the 認定率, the lapse table, the
> expense scale and the premium among it. Replace the assumption tables with company data
> before drawing any conclusion from the numbers.

## Run it

```bash
python products/nursing_care/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/nursing_care/run_sec.py 11         # point 11: the anchor cell in force 240 months
python products/nursing_care/run_sec.py --block    # every model point, summed row by row
```

The first prints point 1's first twelve rows, `t = 0 … 11`, which are `LTC_JP_S`'s point
1's, with the policy counts behind them. Three lines to the same thing for point 11:

```python
import modelx as mx
model = mx.read_model("products/nursing_care/LTC_JP_SEC")
model.Projection[11].result_cf()
```

`Projection` takes a `point_id`, as `LTC_JP_S`'s does, until the model's C step indexes it
by position. `result_cf()` has `LTC_JP_S`'s columns — `pols_if`, `pols_act`, the three care
ledgers `care_w`, `care_l` and `care_n`, `premiums`, the four claim lines `claims_lump`,
`claims_annuity`, `claims_dementia` and `claims_lapse`, `expenses`, `claim_expenses`,
`commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`LTC_JP_S`'s columns, the count, the active lives, the deaths, lapses and terminations, the
entrants at each threshold, the instalments falling due and the three published rates, with
`pols_new_biz`, the policies issued in the month, second.

For a point in force the runner prints, beside its frame, the state it opens with: the
shares of its count active, on waiver, paid the lump sum, in the annuity ledger and paid
the 認知症一時金特約's benefit; the annuity cohorts in payment, how many and their share of
the count; the lapse ratio the selective loading reads; and the share of the issued cohort
still in force and active.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "kaigo hoken (nursing care)", the
certification grades are the codes the tables use, `care1` for 要介護1 and so on, and
amounts are in JPY.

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
  attained 満年齢, at which the mortality table, the certification prevalence, its
  derivative and the sub-65 特定疾病 gate are read. `end_mth()` is `LTC_JP_S`'s frame from
  issue on that clock, the policy month cover ends at: `12 (omega_age() − x + 1)`, to the
  end of the terminal age of the point's sex, 116 male and 118 female.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as the
  frame; the closed form needs no such chain of calls.

Point 11 is the anchor cell in force 240 months. At `t = 0` it is in policy year 21, at
attained age 80, and its frame has 444 rows, `t = 0 … 443`; `LTC_JP_S` projects the same
months as its rows 240 to 683. Point 23 is the simplified-underwriting point to be issued
13 months after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 961 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age, healthy and in care; the prevalence logistic, its derivative and the grade shares at the attained age; the sub-65 特定疾病 gate; the lapse table by policy year; the 1-year 不担保期間 and the rider's 認知症診断責任開始期; renewal commission from the second policy year; the end of cover at the terminal age | expense inflation, `expense_maint(t) = 250 × 1.01^(t // 12)` |

The annuity cohorts run on neither: each counts the months since its 介護年金支払基準日, a
difference of months both clocks measure alike. Expense inflation alone runs on `t`,
stepping on each anniversary of the valuation date, so the maintenance charge is in
valuation-date yen, for every point alike. Acquisition, ¥20,000 per policy issued, and the
initial commission, 1.5 times the annualized premium per policy issued, are charged in the
issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`LTC_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `LTC_JP_S` charges acquisition and the initial commission once a point, at
`t = 0`, whatever the point's count, where this model charges them per policy issued; the
two agree at a count of one policy, the count every `LTC_JP_S` point carries.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `LTC_JP_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and seven
columns of opening state, each a scalar; a companion, `ann_cohorts_sec.csv`, holds the
eighth, the annuity cohorts in payment, by the months since each one's
介護年金支払基準日. Each is measured at the **valuation instant**, the start of month 0,
before any month-0 incidence, death, lapse or termination: what `LTC_JP_S` carries into the
month the point is valued at. An event that falls at the valuation date itself is month
0's, the projection's first, made at the References and the tables of the valuation date,
as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md D6, precised at its
M7): on the anchor cell valued in its 108th policy month, its oldest cohort takes its tenth
and last instalment at `t = 0` and leaves the ledgers there. Each column is what the policy
has had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `pols_act_init` | a share of the policies in force, 0 to 1 | active: in force, not yet certified at the waiver grade `G_W`, paying premium and exposed to lapse; with `care_w_init` it sums to 1 within `state_sum_tol`, `1e-10` |
| `care_w_init` | a share of the policies in force, 0 to 1 | certified at `G_W` or above, the premium waived for life; read, never rebuilt as `1 − pols_act_init`, which cancels |
| `care_l_init` | a share of the policies in force, 0 to 1, no more than `care_w_init` | paid the 介護一時金 (*kaigo ichijikin*, care lump sum): a paid life is never paid again |
| `care_n_init` | a share of the policies in force, 0 to 1, no more than `care_l_init` | `LTC_JP_S`'s annuity ledger, the lives that entered the annuity grade `G_N`, which new 介護年金 entrants are drawn from the rest of; not its cohorts' sum (S's first defect, below) |
| `care_dem_init` | a share of the policies in force, 0 to 1 | paid the 認知症一時金特約's (*ninchishō ichijikin tokuyaku*, dementia lump-sum rider) benefit; 0 without the rider, and before its 認知症診断責任開始期 at policy month 6 |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses, `LTC_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort in force and active, `LTC_JP_S`'s active count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |

Every care share is 0 at a `duration_mth` of the waiting months or less, 12 under the
1-year 不担保期間 (*futanpo kikan*, exclusion period) and 0 without it, before any entry is
covered.

`ann_cohorts_sec.csv` holds, for each point in force, one row a `z`, the months since a
cohort's 介護年金支払基準日 (*kaigo nenkin shiharai kijunbi*, the annuity's reference date),
from 1 to `min(12 (n_A − 1), duration_mth − W)`, `n_A` the point's `annuity_max` and `W`
its waiting months: `ann_coh_init`, the lives that entered `G_N` in policy month
`duration_mth − z` and survive in the care state to the valuation instant, a share of the
policies in force, `LTC_JP_S`'s `pols_entry_n(d − z) × care_surv(d − z, d) / pols_if(d)`.
`LTC_JP_S` pays each cohort of the last `12 (n_A − 1)` months on its anniversaries, the
first instalment in advance on its entry date, and extinguishes it at its last permitted
instalment, so the cohorts are history no scalar holds. `z` fixes the instalments paid,
`(z − 1) // 12 + 1`, the next at `t = 12 ⌈z / 12⌉ − z` and the last at
`t = 12 (n_A − 1) − z`, where `pols_term` takes the cohort out of the ledgers, so the
companion needs no counter column. A point holds a row for each `z`, 0 or not, since no
cohort enters inside the waiting period, so the window fills over its first
`W + 12 (n_A − 1)` months, 108 on the anchor cell and 60 on the simplified-underwriting
point; a point not yet in force holds none. `point_id` is the only key to a point. Every
cohort survives from the valuation date on one product, `care_surv(t_entry(), t)`, since
the care-state mortality goes by attained age and recovery is flat.

The incidence needs no column. `LTC_JP_S` reads it as the prevalence-to-incidence identity
at the attained age,

```
i_G(x) = f_age(x) [ prev_G'(x) / (1 − prev_G(x)) + prev_G(x) (μ_C(x) − μ_H(x)) ]
```

from the logistic and its **analytic** derivative read at that age, with no difference of
prevalences, no far read and no look-back across ages, so a point in force reads the
incidence of any month at that month's age alone.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which record
where the generator took each shipped row from, it never reads, and an administration extract
need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the nine in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date, the horizon itself refused when it
is not a finite, whole number of months, 0 or more; a flag, `company_limb`,
`dementia_rider` or `waiting_1y`, that is not True or False, or 0 or 1, since `LTC_JP_S`
reads each with `bool`, and `bool` of a blank or of the text "False" is True; a
`policy_id` that is not text; a sex, an annuity test, a premium mode but monthly or a
premium period but whole of life, which `LTC_JP_S` reads nowhere (S's third defect); a
grade off the certification scale, one `grade_share_table.csv` gives no share for, or the
three thresholds out of their order, `G_W ≤ G_L ≤ G_N`; an issue age or an `annuity_max`
that is not a whole number below `2**53` in size, which `LTC_JP_S` reads with `int`; an
amount, a premium, a loading or the MCI fraction that is not a number, zero or more, and a
recovery rate outside 0 to 1; an opening share outside 0 to 1; an active and a waived share
not summing to 1 within `state_sum_tol`, `1e-10`; a lapsed share and a cohort's share
summing past 1, being shares of one cohort that no life is in twice; a point not yet in
force with any state but its issue values; a care share other than 0 at a `duration_mth`
of the waiting months or less; and the rider's share other than 0 without the rider.

`Data.ann_cohorts()` refuses a key that is not whole or is `2**53` or more in size, a
`point_id` that is no point of the table, a point and `z` twice, a cohort on a point not
yet in force, a `z` outside 1 to the point's `12 (n_A − 1)` and `duration_mth − W`, a share
outside 0 to 1, and a point whose cohorts do not sum to `care_n_init` or more, within
`state_sum_tol`. `LTC_JP_S` holds that in every state it reaches: its annuity ledger is its
cohorts' sum until the first termination and runs below it after (S's first defect, below).
Nothing holds the sum at or below `care_l_init`, nor at or below the count: the same defect
takes the lump-sum and waived ledgers below the cohorts too, every check of `LTC_JP_S`'s
closing. The generator's rows of S point 1 with its lump sum at its annuity's grade pass
`care_l_init` from month 109; of the rider's point at its own `sel_lapse_lambda` of 5, from
473 to 535, and `care_w_init` from 485 to 529; and of S point 7 with the rider and a
loading of 3 under a `sel_lapse_ref` of 0 and no rider's wait, the count in force from 738.
The ledgers' own order, `care_n ≤ care_l ≤ care_w`, the frame holds (below), and a state
the defect takes below 0, which no life is in, is refused by the first rule it breaks: S's
first defect, below, names the three.

`Data` also checks each assumption table before a value of it is read: each key whole,
below `2**53` in size and unique, the mortality table's ages running one row an age from
its first to each sex's last and the lapse table's policy years from 1, each without a gap,
every fault named from the keys it holds; every rate a number from 0 to 1; the
prevalence's three parameters present and finite, its ceiling above 0 and no more than 1
and its slope 0 or more, where `LTC_JP_S`'s incidence would turn negative; and each grade
share on the scale, from 0 to 1, not rising up it.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point, in this order:

- first, on every point, a Reference outside the domain it has on every point, so that
  every point refuses it alike: each bound of the contract, `issue_age_min`,
  `issue_age_max`, `omega_age_max`, `instalments_min` and `instalments_max`, and the gate's
  age, `sub65_age`, when it is not whole, since at NaN or an infinity it would bound
  nothing, and the rider's wait, `dementia_wait_mths`, a whole number of months, 0 or more,
  each printed as the float it is; each Reference any point reads, every point or some,
  when it is not a finite number, `f_sub65`, `f_sub65_no_limb` and `dementia_share`
  whichever points read them; and each Reference every point reads outside its domain:
  `mort_be_factor`, zero or more; `care_mort_mult`, 1 or more, where the identity's second
  term would turn the incidence negative; `sel_lapse_ref`, from 0 to 1; and `roll_fwd_tol`
  finite;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 40 to 79, where `LTC_JP_S` raises in the table below 40 and projects
  above 79; a terminal age of the point's sex, the mortality table's last for the sex,
  above `omega_age_max`, 118, or below the issue age; and an `annuity_max` outside
  `instalments_min` to `instalments_max`, 2 to 10, where at one instalment `LTC_JP_S`'s
  ledger goes negative and at none its termination reads ahead. So no frame runs past the
  end of age `omega_age_max`: from an issue age of `issue_age_min` or more, at most 948
  months, the contract's longest cover, which the compiled model's `t` cache will be sized
  from;
- a point whose cover ended at or before the valuation date;
- an annuity cohorts' companion that does not hold exactly the cohorts the point reads;
- a rate outside its range on the points that read it, each from 0 to 1: `f_sub65` on a
  point with the company-basis limb, `f_sub65_no_limb` on one without, and
  `dementia_share` on a point with the rider;
- an opening state `check_nesting` would fail in month 0: `care_l_init` above
  `care_w_init`, or `care_n_init` above `care_l_init`, by more than `roll_fwd_tol / 2`,
  half the check's tolerance, the other half bounding the rounding a frame adds; and a
  rider's ledger above 0 at a `duration_mth` of `dementia_wait_mths` or less, before the
  rider covers a diagnosis.

Expense and commission levels and expense inflation are not refused: a non-finite one
reaches `net_cf` and fails `check_net_cf`.

## The model points

No row of `model_point_table_sec.csv`, and no row of `ann_cohorts_sec.csv`, is typed by
hand. Every one is generated from `LTC_JP_S` and its table by `tests/jp_sec_support.py`,
from the `LTC_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare,
so an edit to an `LTC_JP_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py LTC_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8 | twin | S points 1 to 8 | issued at `t = 0`: `LTC_JP_S`'s worked example, the anchor cell, and its variants: both sexes, issue ages from 40 to 79, the company-basis limb written off, the state-tested annuity with recovery, the 認知症一時金特約, the five-instalment simplified-underwriting design with its 1-year 不担保期間, and the anti-selective lapse loading with the waiver and lump-sum thresholds at one grade |
| 9 | derived | S point 1 at S month 12 | the anchor cell at its first anniversary: twelve annuity cohorts, the oldest's second instalment at `t = 0`, renewal commission from `t = 0` |
| 10 | derived | S point 1 at S month 108 | the window full: 108 cohorts, the oldest taking its tenth and last instalment at `t = 0` |
| 11 | derived | S point 1 at S month 240 | at 80: 16.6% of its count on waiver, 11.5% paid the lump sum, 108 cohorts in payment |
| 12 | derived | S point 1 at S month 540 | at 105, the month the care-state mortality first reaches 1 |
| 13 | derived | S point 1 at S month 672 | the first month of its terminal age, 116: every policy dies in month 0 |
| 14 | derived | S point 2 at S month 120 | the female point at 65, the sub-65 gate lifting at `t = 0` |
| 15 | derived | S point 4 at S month 240 | the point without the company-basis limb at 65, its gate lifting from 0.05 at `t = 0` |
| 16 | derived | S point 5 at S month 240 | the state-tested point at 85, recovering: its annuity ledger below its cohorts by the recoveries |
| 17 | derived | S point 6 at S month 7 | the rider's point a month past its 認知症診断責任開始期: its first diagnoses paid |
| 18 | derived | S point 6 at S month 240 | the rider's point at 80: 4.68% of its count paid the rider's benefit |
| 19 | derived | S point 7 at S month 13 | the simplified-underwriting point a month past its 不担保期間: one cohort, entered in its first month of cover |
| 20 | derived | S point 7 at S month 60 | at its first termination: 48 cohorts, the oldest taking its fifth and last instalment at `t = 0` |
| 21 | derived | S point 8 at S month 43 | the selective-lapse point as its lapse ratio passes the loading's reference, 0.200273 against 0.20 |
| 22 | derived | S point 8 at S month 120 | at 89, its window full: 40.3% of its count on waiver and paid the lump sum, its two thresholds one grade |
| 23 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `LTC_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 11 opens with 0.234761 policies, 0.833893 of them active and 0.166107 on
waiver, 0.115406 paid the lump sum and 0.073560 in the annuity ledger, 108 annuity cohorts
summing to 0.073670 of the count, a lapsed share of 0.573647 of its issued cohort and
0.195765 of the cohort in force and active. Its `policy_id` is the S row's with the month
appended, `LTC-000001-M240`, and a future row's carries the months to issue,
`LTC-000007-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.

No row is read from `LTC_JP_S` under References of its own. The one path the shipped points
and References leave unbound is the rider's `min`, which bounds its ledger by the count in
force: at the shipped References the ledger peaks at 17% of the count on the rider's point,
and no state `LTC_JP_S` leaves there from 28 months on under a `dementia_share` of 1, with
a care-state mortality multiple of 1, 1.5 or the shipped 2.75, binds it when projected at
the shipped References. It binds on a heavy lapse table, a file and not a Reference, on
which the tests project the rider's point in both models; and through a point's own column:
the rider's point at a `sel_lapse_lambda` of 5, every other column, Reference and table
shipped, binds it from month 450 to 508, before the care-state mortality's cap at 540. A
derived row takes References alone, so no committed row holds either path: the tests
restate both in force, before the bind and inside it, and the compiled model is to be
compared with this one on both at the C step. The care-state mortality's cap binds on rows
12 and 13 and the healthy one at each terminal age; the incidence's cap at 1 binds on no
shipped row, the monthly entry rate peaking at 0.10.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other: the count issued, every policy
active, which acquisition and the initial commission are charged on.
`pols_if_at(t, timing)` keeps `LTC_JP_S`'s three timings and adds
`basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less the policies issued in month `t`, so 0 in a point's issue month and
  `pols_if(t)` in every other;
- `"BEF_DECR"`, that count plus the policies issued in month `t`, before month `t`'s
  incidence and decrements, which `pols_if(t)` returns: the active and the waived lives
  together, `pols_act(t) + care_w(t)`;
- `"BEF_LAPSE"`, after the month's incidence and deaths, before its lapses: the active
  lives not entering the waiver grade surviving the healthy mortality, and the waived lives
  with the month's entrants surviving the care-state mortality;
- `"AFT_DECR"`, the end of the month, after the deaths, the lapses and the terminations:
  `"BEF_NB"` at `t + 1`, so that next month's new business is no part of this month's
  survivors. In the last month of cover these are `LTC_JP_S`'s survivors: 0 at the shipped
  `mort_be_factor`, the terminal age's rate of 1 having taken every life in its first
  month, and above 0 at a factor below 1, where that rate is below 1 (S's fourth defect).

Any other timing raises. An entry into a care grade is not a decrement: it moves a life
from the active state to the waived one, or into a ledger nested inside it, leaving
`pols_if` the same at every timing. The three care ledgers are cumulative first-entry
counters, `care_n ≤ care_l ≤ care_w ≤ pols_if`, never added together.

Each state is carried **per policy counted**, as a share of the point's `policy_count`
that holds no count: `pols_act_frac`, `care_w_frac`, `care_l_frac`, `care_n_frac` and
`care_dem_frac`, with the month's entrants and terminations beside them,
`pols_entry_w_frac`, `pols_entry_l_frac`, `pols_entry_n_frac`, `pols_entry_dem_frac` and
`pols_term_frac`, run `LTC_JP_S`'s recursions in its own products and order, and each count
is `policy_count()` times its share. So a count scaled moves no per-policy value, and a
point that counts no policy carries its ledgers as one that counts one. The instalments
falling due, `ann_count(t)`, sum each cohort's entrants on its survival, `LTC_JP_S`'s
explicit loop, the companion's cohorts on `care_surv(t_entry(), t)` where a cohort entered
before the valuation date. The share of the issued cohort in force and active,
`cohort_frac(t)`, is a chain of its own beside them, `LTC_JP_S`'s active recursion on its
one policy issued, opening from `cohort_frac_init`. The lapsed share `lapse_cum(t)` adds
each month that share's own lapses, `(c(t) − c(t) i_W(t)) (1 − q_H(t)) w(t)` on
`cohort_frac`, where `LTC_JP_S` adds the month's lapses of its one policy issued, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves
neither, nor the incidence their loading loads.

On a model just read, a cold `net_cf` in the last month runs 10 cells deeper than one a
month back to `t_entry()`, the count before new business 9, the rider's ledger 7, the
active share and the three care ledgers 6, and the cohort's share and the lapsed share 5,
at the longest cover, issued at 40 with ten instalments, the rider, recovery and the
loading on, now and 120 months on, on either annuity test. The care-state survival
`care_surv(s, t)` is a product over the months from `s` to `t`, never a ratio of
cumulative products, as in `LTC_JP_S`: called cold for a cohort's entry month `s`, it runs
one cell a month from `t` back to `s`, at most `12 (n_A − 1)`, 108 cells, whatever the
frame.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB") = pols_death(t) + pols_lapse(t) + pols_term(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds the policies month `t + 1` issues to
the count on the left. The annuity ledger closes as `LTC_JP_S`'s does, `ann_count(t)`
against a rebuild that scans every month of the window and keeps those on an anniversary of
the entry month, the companion's cohorts standing in for the months before the valuation
date; and the ledgers' nesting is checked in every month, the closing state of the last
included.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `LTC_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the mortality, incidence and lapse
rates, every claim, the premium and the expenses are zero outside cover, before any table
or rate is read. The 不担保期間 is `duration_mth(t) < waiting_mths()`, the entry rates 0
inside it, and the rider's 認知症診断責任開始期 `duration_mth(t) < dementia_wait_mths`, on
the policy clock: a point in force past either has it behind it, as point 17 has the
rider's, a month on, and one inside it runs out the rest of it, as the splice's rows
restated at months 5 and 6 of the rider's point and at month 11 of the
simplified-underwriting point do.

## Departures from LTC_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, each
recursion opens at `t_entry()` from the opening state, and each count is the point's count
times a share: twenty sites in nineteen cells. Twenty-seven cells of the projection are
new, and seven of `Data`; none of `LTC_JP_S`'s is gone. The twin identity compares every
cell the two share on the twins of `LTC_JP_S`'s points, and a cell of `LTC_JP_S`'s that
this model lacked would fail it.

| Cells | `LTC_JP_S` | `LTC_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises on a bound not whole, on a Reference not finite or outside its domain, outside the contract's bounds, past cover, on a companion that does not hold the point's cohorts and on an opening state `check_nesting` would fail | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `omega_age` | the table's last age for the sex, read as it stands | the same, through `Data.mort_age_last()`, which checks the table first; held at or below `omega_age_max` in `proj_len()` | The terminal age lengthens cover, so it is bounded where the compiled model is sized |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column, the count at issue | `policy_count()` on a point in force, 0 on any other; new business enters active in its issue month | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_act`, `care_w`, `care_l`, `care_n`, `care_dem`, `pols_if`, `pols_entry_w`, `pols_entry_l`, `pols_entry_n`, `pols_entry_dem`, `pols_term`; each one's share, `_frac`, new; `pols_act_init`, `care_w_init`, `care_l_init`, `care_n_init`, `care_dem_init`, new | recursions on the counts, from `pols_if_init()` active at `t = 0` | `policy_count()` times a share that runs `LTC_JP_S`'s recursion, opening at `t_entry()` from the opening shares | The count enters once, and the per-policy values hold no count |
| `pols_term`, `ann_count`, `check_ann_ledger_resid`; `ann_coh_init`, new | the cohort of each month the window reaches back to, none before `t = 0` | where that month is before `t_entry()` on a point in force, the companion's cohort that many months before the valuation date, on `care_surv(t_entry(), t)` | The annuity cohorts in payment are history no scalar holds |
| `pols_if_at` | three timings; `"AFT_DECR"` is `pols_if(t + 1)` | `"BEF_NB"` added; `"AFT_DECR"` is `"BEF_NB"` at `t + 1` | The next month's new business is no part of month `t`'s survivors |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + pols_lapse(t − 1)`, the lapses of its one policy issued, from 0 at `t = 0` | `lapse_cum(t − 1)` plus the lapses of `cohort_frac`, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `inc_rate_mth`, `dem_inc_rate_mth` | from `t ≥ W` and `t ≥ dementia_wait_mths`; the entry rate unbounded | from `duration_mth(t) ≥ W` and `duration_mth(t) ≥ dementia_wait_mths`; the entry rate capped at 1 with the bound second, `min(r, 1.0)` | The waits run on the policy clock; a loading or a basis could carry a month's entry rate past 1, where the pool it draws from would go below 0, and the shipped points peak at 0.10, so the cap moves no shipped number |
| `sel_lapse_factor` | `max(0.0, w_cum − w_ref)`, the bound first | the same where the excess is a number, a zero's sign among it; the excess itself where it is NaN | `max(0.0, nan)` is 0, which would load nothing on a NaN lapse ratio; a NaN reaches the counts and fails the checks |
| `care_dem` | `min(carried, pols_if(t))` | the same where the bound is a number; the bound itself where it is NaN | `min(x, nan)` is `x`, which would lose a NaN count in force |
| `check_nesting_resid` | the `min` of the three slacks | the same where each is a number; NaN where one is not | `min` would lose a NaN slack in second or third place, and a NaN residual fails the check |
| `mort_rate_base`, `mort_rate`, `mort_rate_care`, `lapse_rate`, `inc_rate`, `inc_rate_mth`, `dem_inc_rate_mth`, `premiums`, `claims`, `claim_expenses`, `expenses`, `commissions`, `pols_death`, `pols_lapse`, the entrants' and the termination's shares, `ann_count`, and `pols_if_at`'s `"BEF_LAPSE"` and `"AFT_DECR"` | unguarded: no `LTC_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue `LTC_JP_S`'s lapse lookup reads policy year 0, where it raises, and its mortality an age below the table at issue age 40, a younger age silently above it, as the prevalence, the gate and the incidence do |
| `expenses`, `commissions` | acquisition and the initial commission once a point at `t = 0`, whatever its count; renewal from `t ≥ 12` | on `pols_new_biz(t)`, per policy issued; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `inflation_factor` | Python's power | the same power, raising Python's `OverflowError` where it is infinite from a finite base | The compiled model's power returns infinity there (USLIB-SEC-PLAN.md, *Record — M22*) |
| `mort_rate_base`, `lapse_rate`, `prev_param`, `grade_share`, `omega_age` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a `prev_ceil` above 1 a negative incidence, and a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd`, `check_nesting`, `check_ann_ledger`, `check_net_cf` | `roll_fwd_tol`, and 1e-6 yen for `check_net_cf` | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies, `pols_if_init()` being 0 on new business |
| `Data.mort_age_first`, `Data.mort_age_last`, `Data.lapse_last_year`, `Data.prevalence_params`, `Data.grade_shares`, `Data.ann_cohorts`, `Data.ann_cohorts_count`, new | — | each assumption table's check, the terminal ages and the lapse table's last year read from the checked tables, and the companion | A table is checked before a value of it is read, and the companion is read once per model |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Every `min` and `max` the projection takes keeps `LTC_JP_S`'s operands in its order wherever
they are numbers, and keeps a NaN that reaches it, so that a check reading it fails. The two
mortality caps, `min(q, 1.0)`, and the entry rate's new cap at 1 take their bound second,
so a NaN rate stays NaN there as it stands; `care_dem`'s bound, the count in force, and the
loading's bound, 0, are tested for NaN before the `min` or `max` reads them, `LTC_JP_S`'s
forms losing a NaN there, and `check_nesting_resid` is NaN wherever one of its slacks is.

`LTC_JP_S` has four defects this model meets:

1. **The terminating cohort leaves twice.** It is in `pols_death` in its last month, and
   `pols_term` then removes its whole start-of-month count, so the waived and lump-sum
   ledgers and the count lose the cohort's deaths twice, and the annuity ledger its
   recoveries too: the annuity ledger runs below its cohorts from the first termination
   on, and the lump-sum and waived ledgers can follow it below them, where the lump-sum
   and annuity grades are one, under a heavy selective lapse, or as the count collapses,
   every check passing. The twins keep it, as every formula of `LTC_JP_S` is kept;
   `care_n_init` is a column of its own for it, the cohorts summing to it or more, with no
   bound above. Three states it leaves hold no lives, and `Data` refuses each, by the first
   rule it breaks:
   - (a) the month after the care-state mortality first reaches 1, where the three ledgers
     are each `−pols_term`: the active share is above 1, or, where the waived ledger's
     `−pols_term` outweighs the active lives, the count itself below 0;
   - (b) the annuity ledger below 0, where the cohorts' deaths, taken out twice, outrun it:
     on S point 1 at two instalments with a care-state mortality multiple of 1, from month
     490 to its cap;
   - (c) the count collapsing before the cap, past (b): the lump-sum ledger below 0, then
     the waived ledger, the active share above 1, then the count itself, on S point 7 with
     the rider and a loading of 3 under a `sel_lapse_ref` of 0 and no rider's wait, from
     month 782 to 852.
2. **`Data` validates nothing.** This model's `Data` checks every table before a value of
   it is read, as the in-force interface above lists.
3. **`prem_mode` is never read,** and the premium period's check has no caller: `Data`
   refuses a premium mode but monthly and a premium period but whole of life, so neither
   can reach a projection that ignores it.
4. **Under the state test the cap counts per entry,** so a life that recovers and
   re-qualifies gets `n_A` more instalments, where the product allows `n_A` over the
   contract; and **the frame leaves its last lives in force.** At the shipped
   `mort_be_factor` the terminal age's rate is 1, which takes every life in its first
   month, so the frame ends empty; at a factor below 1, which the factor's domain accepts,
   that rate is below 1 and lives remain at the frame's end in both models, `LTC_JP_S`'s
   survivors in the last month's `"AFT_DECR"` count and in `pols_if(proj_len())`, with no
   cash flow after: 0.185 of a policy on point 8's twin at a factor of 0, and 1.7e-6 at
   0.5, every check closing. Both are kept: `LTC_JP_S` holds no state for the first, and
   the second is its frame.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`LTC_JP_S`'s eight points, every cell `LTC_JP_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_nursing_care_jp.py` holds here with no number copied. It also holds
the family's other rules: every frame opens at `t = 0`, `pols_if` is the `"BEF_DECR"`
count, new business enters once, and nothing happens before issue.

`tests/test_nursing_care_jp_sec.py` holds the rest:

- **The splice**: each S point and its variants, restated in force at months that straddle
  the product's events — the first months, the rider's wait, the 不担保期間's end and the
  anniversary, the month-0 cohort's second instalment, the selective-lapse ratio crossing
  the loading's reference, age 65 and the lapse years, the first termination and the
  window full, the care-state mortality's cap binding and the last months — continues its
  S projection from there, in every cell, with recovery, the loading and the rider
  switched on everywhere but the last variant and expense inflation at 0. The variants are
  the F40 point at ten instalments with every module on, two instalments, the rider inside
  the 不担保期間, the state test without the company-basis limb, a 要支援 threshold, the
  rider's `min` binding on a heavy lapse table, and the rider's `min` binding through the
  rider's point's own loading of 5, every other input shipped.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover, and no cell a chain recurses
  through formats a refusal, whose code a compiled frame would hold at every level of the
  chain.
- **The count algebra**: the roll-forwards, `result_pols` against S's, the count scaled
  with every module on scaling every flow and moving no per-policy value, bit for bit, the
  ledgers and the cohorts among them, and the checks closing on ten million policies.
- **Validation**: each malformed model point table, companion or assumption table refused
  by name, each range accepted at its edge and refused one float past it, each key held
  below `2**53` and refused at it, a key written as a float read as `LTC_JP_S` reads it,
  and each table read the same with its rows in any order; each bound of the contract
  refusing the value just past it, the terminal age among them; each Reference refused
  outside its domain, NaN and infinity among it, and each whole one refused at a fraction;
  each opening ledger past the one it nests in by more than half what its check allows
  refused, and one at the edge projecting and closing its check in every month; each check
  failing a residual that is NaN; every state `LTC_JP_S` reaches accepted in force, on its
  own inputs, the splice's, the heavy lapse table and four sets that take its first defect
  past the cohorts and below 0, but the three states that defect leaves no life in, each
  refused by name; and the lives left at the frame's end at a `mort_be_factor` of 0 and of
  0.5 `LTC_JP_S`'s.
- **Regeneration**: the committed table and its companion are what the generator makes of
  `LTC_JP_S` today.
- **History**: each opening column read and not recomputed, read from S under References
  of its own and asserted by value, and worked by hand where it departs from what the
  References give: the active and waived shares, the lump sum paid, the annuity ledger and
  each cohort, terminating at `t = 12 (n_A − 1) − z`, the oldest at `t = 0`, `z = 1` at its
  last instalment, and the window full; the rider's ledger; and the lapsed share and the
  cohort's share.
- The policy clock under the waits and renewal commission; the claims' total in
  `LTC_JP_S`'s order; the mortality caps binding in both models, the entry rate's cap and a
  NaN that reaches a bound staying NaN; the values outside cover; the block; an in-force
  extract without the generator's columns; the runner; the docstrings; and what the
  default run's core of the splice grid reaches.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it.
