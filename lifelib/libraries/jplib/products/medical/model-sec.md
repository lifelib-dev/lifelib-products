# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `Medical_JP_SEC` is [`Medical_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, in any month of their cover, and policies to be written in the ten
years after it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The
product is the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model's next step
adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Medical_JP_S` on another time axis, and it reads `Medical_JP_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and every
> quantitative assumption is a **[std]** standardization, the mortality table a documented
> proxy for 第三分野標準生命表2018 and the incidence and length-of-stay tables
> constructions on 患者調査 statistics. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/medical/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/medical/run_sec.py 10         # point 10: the anchor cell in force 60 months
python products/medical/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Medical_JP_S`'s point 1, with the
policy counts and the benefit-day ledgers behind them. Three lines to the same thing for
point 10:

```python
import modelx as mx
model = mx.read_model("products/medical/Medical_JP_SEC")
model.Projection[10].result_cf()
```

`Projection` takes a `point_id`, as `Medical_JP_S`'s does, until the model's C step indexes
it by position. `result_cf()` has `Medical_JP_S`'s columns — `pols_if`, `premiums`,
`claims_hosp`, `claims_surgery`, `claims_advanced`, `claims_lump`, `claims_lapse`,
`expenses`, `claim_expenses`, `commissions` and `net_cf` — with one row per month from the
valuation date, `t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on
the same rows: `Medical_JP_S`'s columns, with `pols_new_biz`, the policies issued in the
month, second. `result_days()` is `Medical_JP_S`'s too: the days per hospitalization and
the ledgers, per surviving policy.

For a point in force the runner prints, beside its frame, the ledgers it opens with: the
days spent against each limb's 通算 limit, the 先進医療 reimbursements paid, the 入院一時金
payments made, each rider's marked when it is exhausted, and the share waived.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "iryo hoken", the chassis "shushin" and
"teiki", and amounts are in JPY.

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
  1`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the attained
  満年齢, which keys the mortality table and the 受療率 and length-of-stay bands.
  `end_mth()` is `Medical_JP_S`'s frame from issue on that clock, the policy month cover
  ends at: the terminal age of the point's sex on the 終身 (*shūshin*) chassis, the final
  ten-year renewal on the 定期 (*teiki*) one. `BasicTerm_SE` reaches the same numbers by
  adding one a month, a recursion as long as the frame; the closed form needs no such chain
  of calls.

Point 10 is the anchor cell in force 60 months. At `t = 0` it is in policy year 6, at
attained age 45, and its frame has 864 rows, `t = 0 … 863`; `Medical_JP_S` projects the
same months as its rows 60 to 923. Point 17 is the waiver point to be issued 13 months
after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 577 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the 受療率 and length-of-stay bands at the attained age; the lapse table by policy year; the 65歳払済 premium end, where the premiums stop, the surrender value starts and the 特定三疾病 waiver's incidence closes; renewal commission from the second policy year; the end of cover, at the terminal age or the 定期 point's final expiry | expense inflation, `expense_maint_pp(t) = 250 × 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥20,000 per policy issued, and the initial commission, 1.5 times the annualized premium,
are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Medical_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Medical_JP_S` charges acquisition and the initial commission on the count
in force at `t = 0`, which on such a point is the count issued, so the two agree at any
count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Medical_JP_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
nine columns of opening state, each a scalar; there is no companion, since `Medical_JP_S`
resolves a hospitalization in full in the month it starts, so no stay straddles the
valuation date. Each is measured at the **valuation instant**, the start of month 0, before
any month-0 event: what `Medical_JP_S` carries into the month the point is valued at. An
event that falls at the valuation date itself is month 0's, the projection's first, made at
the References and the tables of the valuation date, as it is on a policy issued then, and
is not history (USLIB-SEC-PLAN.md D6, precised at its M7): on the 65歳払済 point valued in
its 240th policy month, the premium end falls at `t = 0`. Each column is what the policy has
had, never re-derived from a Reference or a table, which is an assumption from the
valuation date on, so that an assumption changed there reaches back over no month already
run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the issued cohort's lapses since issue, `Medical_JP_S`'s `lapse_cum`, which the selective-lapse loading on incidence compares with `sel_lapse_ref` |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the share of the issued cohort still in force, `Medical_JP_S`'s count on its one policy issued, from which the lapsed share goes on; 1 on a point not yet in force |
| `agg_days_dis_init`, `agg_days_acc_init` | days per surviving policy, 0 to the point's `limit_agg` | the days spent against the 疾病 (*shippei*, sickness) and 災害 (*saigai*, accident) limbs' 通算 (*tsūsan*, aggregate) limits, every spell begun before month 0 counted in full |
| `adv_paid_init` | yen per surviving policy, 0 or more | the 先進医療 (*senshin iryō*, advanced medicine) reimbursements paid toward the lifetime cap; 0 without the rider |
| `adv_exhausted_init` | 0 or 1 | whether the 先進医療 rider was exhausted before the valuation date, its reimbursements having reached the cap; 0 without the rider |
| `lump_count_init` | payments per surviving policy, 0 or more | the 入院一時金 (*nyūin ichijikin*, hospitalization lump sum) payments made toward their 通算 count; 0 without the rider |
| `lump_exhausted_init` | 0 or 1 | whether the 入院一時金 count was used up before the valuation date; 0 without the rider |
| `waived_init` | a share of the policies in force, 0 to 1 | the share on 保険料払込免除 (*hokenryō haraikomi menjo*, premium waiver), by the 特定三疾病 特則 or by the base contract's disability waiver, which `Medical_JP_S` gives no incidence |

A value standing for an event is carried with a flag beside it (UKLIB-SEC-PLAN.md §6.2,
*Record — M3*): read off the ledger alone, a rider exhausted before the valuation date would
reopen under a cap or a count limit raised at it, where `Medical_JP_S`'s room, `max(0, cap −
V)`, reads room again. An expected-value ledger reaches its cap only where a month's
frequency is 1, `adv_freq` at the 12 a year `proj_len()` allows, and otherwise approaches
it and never reaches it, so no `Medical_JP_S` run at the shipped frequency sets the 先進医療
flag; the 入院一時金 count reaches its limit exactly, once the room left is less than a
month's incidence. Two ledgers both at the point's `limit_agg` are a state the contract
ends: cover ceases when both limbs are exhausted [S9], and the model reads it as
`Medical_JP_S`'s timing reads it, month 0 the last month of cover and the policies leaving
at its close. [S9], read strictly, would end cover a month earlier: the contract is
extinguished when the second limit is reached, which under S's spell convention is by a stay
begun in month −1, so that at the valuation instant the contract would be gone and month 0's
premium and surgery not due. The model keeps S's month, as the technical notes' step 5
does, accepting a distortion confined to the termination's boundary, because the twin
identity and the splice compare the two models month by month. One limb at its limit ends
nothing, [S9] needing both.

The model reads every column; `row_kind`, `source_policy_id`, `source_mth` and
`source_refs`, which record where the generator took each shipped row from, it never reads,
and an administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the eleven in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a flag, `min_days_5`, `adv_rider`,
`lump_rider`, `tokusoku_3dis`, `waiver_3dis` or `surg_after_limit`, that is not True or
False, or 0 or 1, since `Medical_JP_S` reads each with `bool`, and `bool` of a blank or of
the text "False" is True; a chassis, a sex, a premium period or a premium mode it does not
know; an issue age that is not a finite number below `2**53` in size; a per-hospitalization
limit other than 60 or 120 days, or a daily amount other than ¥3,000, ¥5,000, ¥8,000,
¥10,000, ¥12,000 or ¥15,000, the contract's menus (`product-spec.md`), held as a code is to
its set; an aggregate limit or a premium that is not a number above 0, or a surgery multiple
that is not a number, zero or more; a share outside 0 to 1, a day ledger outside 0 to the
point's `limit_agg`, a rider's ledger that is not a number, zero or more, and a flag that is
not 0 or 1; a point not yet in force with any state but its issue values, nothing lapsed,
the whole cohort in force and every ledger, flag and share 0; and a rider's ledger or flag
other than 0 on a point without the rider. `Data` also checks each assumption table before
a value of it is read: each key whole, below `2**53` in size and unique, the mortality
table's ages running one row an age from its first to each sex's terminal age, every rate a
number in its range, and each length-of-stay band's probabilities summing to 1 within
`los_prob_tol`, `1e-12`.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 80; a terminal age of the point's sex above `omega_age_max`, 118;
  an aggregate limit other than `limit_agg_short` or `limit_agg_long`, 1,000 or 1,095 days,
  each of the two first refused by name unless it is a whole number of days, 1 or more; on
  a 定期 point, a `teiki_expiry_age` above `omega_age_max + 1`, 119, and an issue age that
  leaves no complete renewal term before it, above 70 as shipped; and a 65歳払済 point
  issued at or above `prem_period_end_age`, which pays no premium. So no frame on either
  chassis runs past age `omega_age_max + 1`, the 終身 point's to its terminal age and the
  定期 point's to its final expiry: from an issue age of `issue_age_min` or more, at most
  1,188 months, the contract's longest cover, which the compiled model's `t` cache is sized
  from. The 定期 bound is `omega_age_max + 1` and not the contract's 80, so that
  `teiki_expiry_age` stays a parameter the projection computes with, which a sensitivity can
  move within the mortality basis, under the one bound that sizes every frame.
  `Medical_JP_S` projects an issue age of 85, an aggregate limit of 30 days and a 定期
  expiry of 200, and refuses the last two of the contract's points deep in a formula, naming
  no point. T2 moves the two aggregate limits to 5 and 30 for its variants whose rooms bind
  from issue;
- a `teiki_expiry_age`, `teiki_renewal_term` or `prem_period_end_age` that is not a whole
  number of years, the second 1 or more: the projection computes with them, and a value not
  whole would move a frame or a premium end without a word;
- a point whose cover ended at or before the valuation date;
- a Reference outside its domain, on the points that read it: `mort_be_factor`,
  `sel_lapse_lambda` and the surgery frequencies, finite and zero or more; the age basis
  offset, the two limbs' shares, `sel_lapse_ref` and, on a 特則 point, `share_3dis`, from 0
  to 1, the limbs' shares summing to 1 within `limb_split_tol`; on a 先進医療 point, the
  frequency from 0 to 12, so that a month's frequency is at most 1 and the reimbursements
  never pass the room left, and the severity, the top-up's rate and cap and the lifetime
  cap, finite and zero or more; on a 入院一時金 point, the lump sum and the count limit,
  finite and zero or more; on a waiver point, `waiver_inc_mult` from 0 to 12, so that the
  monthly incidence is a probability; and on a 65歳払済 point, `cv_mult_short_pay`, finite
  and zero or more. A cap that bounds a `min` second, the top-up's, the lifetime cap and
  the count limit, would lose a NaN there without a word, `min(x, nan)` being `x`, and an
  infinity would bound nothing;
- a loading under which a month's incidence on a limb could pass 1: the incidence table's
  largest rate, `Data.inc_rate_max()`, loaded at a lapse ratio of 1, `1 +
  sel_lapse_lambda (1 − sel_lapse_ref)`, a twelfth of it a month, times the larger limb's
  share, must be 1 or less. A day ledger steps by `i s min(d_pay, room)`, which stays within
  its room while `i s` is 1 or less; past it, at `sel_lapse_lambda` 50, the 疾病 ledger of
  the row read at 600 under a loading of 3 reaches 1,097.17 days against 1,095. At the
  shipped tables and limbs the largest loading admitted is 24.021160741192464;
- a rider's opening ledger past its cap: `adv_paid_init` above `adv_cap`, or
  `lump_count_init` above `lump_max_count`, each a product-wide Reference.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`Medical_JP_S` and its table by `tests/jp_sec_support.py`, from the `Medical_JP_SEC` entry
in its `SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `Medical_JP_S`
row reaches it or fails the suite. In the source repository,
`python tools/gen_sec_points.py Medical_JP_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Medical_JP_S`'s worked example, both chassis, both limits of each kind, the floor, both riders, the 特則, the waiver and the 65歳払済 point |
| 10 | derived | S point 1 at S month 60 | the anchor cell five years in: its lapsed share, 0.2852, past the loading's reference, its ledgers under way |
| 11 | derived | S point 3 at S month 120 | the 120-day limit, the floor and the 入院一時金 rider, its count under way |
| 12 | derived | S point 7 at S month 60 | the waiver point, 2.6% of its policies waived |
| 13 | derived | S point 4 at S month 240 | the 65歳払済 point at its premium end: no premium, a surrender value of ¥50,000 from `t = 0`, the waiver closed, the 特則 elected |
| 14 | derived | S point 6 at S month 479 | the 定期 point in its last covered month: a one-row frame, its survivors maturing |
| 15 | derived | S point 9 at S month 180 | the point issued at 20, its stay band moving to the 35–64 row at `t = 0` |
| 16 | derived | S point 1 at S month 912 | the anchor cell at its mortality cap: every policy dies in month 0 |
| 17 | future | S point 7, 13 months on | to be issued at `t = 13` |
| 18 | derived, under `s_dis` 0, `s_acc` 1 and `sel_lapse_lambda` 3 | S point 3 at S month 590 | its 災害 ledger 1,093.79 days, its room binding in every month in force; its 疾病 ledger 0 |
| 19 | derived, under `adv_freq` 12 | S point 1 at S month 133 | its 先進医療 ledger ¥19,950,000, its room of ¥50,000 binding in every month in force |
| 20 | derived, under `lump_max_count` 2 | S point 3 at S month 200 | its 入院一時金 count used up at S month 189, and flagged |
| 21 | derived, under `sel_lapse_lambda` 3 | S point 3 at S month 600 | its 疾病 ledger 1,086.66 days, its room binding in every month in force |
| 22 | derived, under `s_dis` and `s_acc` 0.5 and `sel_lapse_lambda` 20 | S point 3 at S month 450 | both ledgers 1,094.89 days, both rooms binding in every month in force; its count used up and flagged |

A derived row's `policy_count` is the count `Medical_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.710016 policies, 71.0% of the cohort, 3.2596 days spent
against its 疾病 limit and 0.2834 against its 災害 limit, and ¥300 of 先進医療
reimbursements. Its `policy_id` is the S row's with the month appended, `MED-JP-0001-M60`,
and a future row's carries the months to issue, `MED-JP-0007-F13`. Row `t` of a generated
point is month `t + source_mth` of its S point.

At the shipped References no ledger binds on rows 10 to 17, so a ledger lost at the
valuation date would move no cash flow there. Rows 18 to 22 are read from `Medical_JP_S`
under References of their own, which `source_refs` records, each at a month where its path
binds, so that the model's fingerprint, which projects the committed rows at the shipped
References, holds every path on which a ledger decides the benefit: the 災害 room, the
先進医療 room, a count used up and flagged, the 疾病 room, and both rooms (UKLIB-SEC-PLAN.md
§6.2, *Record — M3*). Projected at the shipped References, each is a policy whose history
ran under another assumption, and each room, once binding, binds in every month after.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Medical_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and benefit-driven terminations; 0 carried
  into `t = proj_len()`, the survivors of the last month leaving by maturity, as
  `Medical_JP_S`'s `pols_if(proj_len())` is 0;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths, before its lapses;
- `"AFT_DECR"`, the end of the month, after the deaths, the lapses and the terminations, 0
  in the last month of cover, whose survivors mature.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`"BEF_DECR"` count, which `"BEF_NB"` forms itself, and takes through the three decrements
in one product, in `Medical_JP_S`'s order: the same products, so the same numbers, and the
chain of calls from month `t` back to `t_entry()` is one cell a month, where
`Medical_JP_S`'s `pols_if` chain runs three. The share of the issued cohort in force,
`cohort_frac(t)`, is a chain of its own beside it, one cell a month too: `Medical_JP_S`'s
count recursion on its one policy issued, opening from `cohort_frac_init`. The lapsed share
`lapse_cum(t)` adds each month the share's own lapses, `l(t)(1 − q(t)) w(t)` on
`cohort_frac`, where `Medical_JP_S` divides the month's lapses by its count at issue, as
`Term_UK_SEC` carries its lapse ratio. Neither holds a count, so a count scaled moves none of
them, nor the incidence their loading loads. The day ledgers, the 先進医療 ledger, the
入院一時金 count and the waived share each open at `t_entry()` from their columns, 0 on a
point issued at or after the valuation date, and run one cell a month. On a model just read,
a cold `net_cf` in the last month runs 12 cells deeper than one a month, the count's chain,
the cohort's share, the lapsed share and each day ledger 7, the 入院一時金 count 11, the
waived share 4 and the 先進医療 ledger 3, at the longest cover of each chassis, issued at
20, now and 120 months on, with every rider, 特則 and switch on; `Medical_JP_S`'s runs 3,568
deep on its 1,188 months.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_lapse(t) + pols_term(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Medical_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on, every
flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age or a policy year the policy does not have: the rates, the bands, the days per
hospitalization, the riders' payments, the waiver's incidence and the surrender value are
zero outside cover, before any table or rate is read.

## Departures from Medical_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read at an age or a policy year derived from `t` derives it from the policy clock, and each
recursion opens at `t_entry()` from the opening state. Seventeen cells are new; none of
`Medical_JP_S`'s is gone. The twin identity compares every cell the two share on the twins
of `Medical_JP_S`'s points, and a cell of `Medical_JP_S`'s that this model lacked would fail
it.

| Cells | `Medical_JP_S` | `Medical_JP_SEC` | Why |
|---|---|---|---|
| `age`, `policy_year`; `duration_mth_init`, `duration_mth`, new | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `t_entry`, `is_active`, new | `12 (ω − x + 1)` on 終身, `12 (expiry − x)` on 定期, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, a menu or computation Reference not whole, a 定期 expiry past `omega_age_max + 1`, past cover, on a Reference outside its domain, on a loading that would take a day ledger past its limit and on a rider's ledger past its cap | The frame starts at the valuation date, and no frame outruns the contract's longest cover |
| `expiry_age`, `omega_age` | `expiry_age` raises on 終身 and on a 定期 point with no renewal term; `omega_age` the table's last age | `expiry_age` the end of cover's age on either chassis, a float; the 定期 refusal in `proj_len()`, by name; `omega_age` read off the checked table | A refusal names its point, and sits where no chain recurses |
| `prem_end_month` | `min(12 (65 − x), proj_len())`, an int, raising on a 65歳払済 point issued at 65 or more | `min(12 (prem_period_end_age − x), end_mth())`, a float; the refusal in `proj_len()`, by name | `prem_period_end_age` is a float the projection computes with, held to whole years by `proj_len()`; the frame's end is the policy month cover ends at |
| `pols_if`, `pols_if_at`, `pols_if_init`; `policy_count`, `pols_new_biz`, new | a recursion through `"AFT_DECR"`, three cells a month, from the column's 1.0 at `t = 0` | `"BEF_DECR"`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `"BEF_NB"` added | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `lapse_cum`; `cohort_frac`, `lapse_cum_init`, `cohort_frac_init`, new | `lapse_cum(t − 1) + pols_lapse(t − 1) / pols_if_init()`, from 0 at `t = 0` | `lapse_cum(t − 1) + l(t − 1)(1 − q)(w)`, `l` the cohort's share in force, a count-free chain from `cohort_frac_init`; from `lapse_cum_init` at `t_entry()` | The loading reads the lapses of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; the chains hold no count |
| `sel_lapse_factor`, `room_dis`, `room_acc`, the five checks' residuals with an overflow term | `max(0.0, …)` | `max(…, 0.0)`, value first | A NaN stays NaN, and fails the check it reaches; the two agree in value, a zero's sign apart |
| `agg_days_dis`, `agg_days_acc`, `adv_paid`, `lump_count`, `waived`; their `_init` cells, new | from 0 at `t = 0` | from the column at `t_entry()` | The ledgers and the waived share carried in (K14) |
| `adv_pay_pp`, `lump_claims_pp`; `adv_exhausted_init`, `lump_exhausted_init`, new | the room against today's cap or count limit | 0 once the rider was exhausted before the valuation date, whatever today's cap; 0 outside cover | An exhausted rider stays closed under a cap raised at the valuation date |
| `premiums`, `cv_pp`, `waiver_inc_mth` | `t >= prem_end_month()` | `duration_mth(t) >= prem_end_month()`; 0 outside cover | The premium end is a policy month |
| `pols_maturity` | at `t == proj_len() − 1` | at `duration_mth(t) == end_mth() − 1`, in cover | The last month of cover is a policy month |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_at_age`, `inc_band`, `los_band`, `lapse_rate` | the tables read as they stand | each table checked by `Data` before a value of it is read; a read below the mortality, incidence or stay table refused naming the point and the age | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it, a band's probabilities off 1 stays scaled without a word |
| `mort_rate_base`, `lapse_rate`, `inc_band`, `inc_rate_base`, `inc_rate`, `los_band`, `d_raw`, `d_pay_capped`, `d_ben_capped`, `d_ben_raw`, `term_rate`, `surg_ih_eff`, `pols_*`, `pols_payer`, `claims`, `claim_expenses` | unguarded: no `Medical_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue `Medical_JP_S`'s lapse lookup raises `KeyError` at policy year 0, and its age reads fall below its tables |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_agg_days_resid`, `check_day_limits_resid` | read at every `t` of the frame | 0 outside cover | No incidence or stay is read before issue |
| `Data.inc_rate_max`, new | — | the incidence table's largest rate, as `inc_rate_base` computes it | The loading's bound in `proj_len()` |
| `check_pols_roll_fwd`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies; at one policy or fewer, `Medical_JP_S`'s tolerances |
| `result_cf`, `result_days` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date; the days per hospitalization 0 outside cover | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Every `max` that `Medical_JP_S` writes bound first, `max(0.0, …)`, is written value first,
in the projection's cells and in its checks' residuals alike, so that a NaN reaches what
reads it: a check's residual then fails the check. The two forms agree in value; they can
differ in the sign of a zero, as where a cap of `−0.0`, which the domain admits, gives
`adv_pay_pp` `−0.0` where `Medical_JP_S` gives 0.0. The mortality cap keeps
`Medical_JP_S`'s form, `min(q, 1.0)`, its bound second since M0. Each other `min` takes a
bound that is not a literal second — a limb's room, the 先進医療 room and top-up cap, the
入院一時金 room — and `proj_len()` holds every input of each to a finite number.

`los_days(band)` and `los_probs(band)` are `Medical_JP_S`'s, reading the stay table at a
band an input keys at every call; the C step turns them into arrays (JPLIB-SEC-PLAN.md
§6.6), and no lookup of that kind is added here. A blank flag, which `Medical_JP_S` reads as
True, is refused here by `Data`, `Medical_JP_S` left as it is, so that the twin identity
holds without exemptions.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Medical_JP_S`'s nine points, every cell `Medical_JP_S` caches agrees with this model's at
the same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so
every golden of `tests/test_medical_jp.py` holds here with no number copied. It also holds
the family's other rules: every frame opens at `t = 0`, `pols_if` is the `"BEF_DECR"`
count, new business enters once, and nothing happens before issue.

`tests/test_medical_jp_sec.py` holds the rest:

- **The splice**: each S point and five variants, restated in force at months that straddle
  the product's events — the first months, the anniversary, the lapsed share crossing the
  loading's reference, the ultimate lapse years, the 定期 renewals, the 65歳払済 premium
  end, the 受療率 and stay bands' edges, the riders' rooms binding, the mortality cap at the
  terminal age and the last two months — continues its S projection from there, in every
  cell, with every switch that ships off switched on, the riders' caps lowered so that they
  bind, and expense inflation at 0. The variants put the waiver on the 65歳払済 and 定期
  points and the floor on the youngest point, and hold the aggregate limit at 30 and 5
  days, where the 疾病 and 災害 rooms bind, on a second model whose menu holds them.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each of the
  eight chains, called cold, runs one cell a month at the longest cover of each chassis, and
  no cell a chain recurses through formats a refusal, whose code a compiled frame would hold
  at every level of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count scaled by
  2.5 with every switch on scaling every flow and moving no per-policy value, bit for bit,
  the ledgers among them, and the checks closing on a million policies.
- **Validation**: each malformed table or assumption table refused by name, a limit or a
  daily amount off the contract's menu among them, each range held one float past its edge;
  each bound of the contract refusing the value just past it, and a twin once the bound
  moves past it, a menu Reference not whole and a 定期 expiry past `omega_age_max + 1`
  among them, so that no frame outruns the contract's longest cover; a rider's ledger one
  float past its cap, a flagged one among them; each Reference refused outside its domain,
  NaN and infinity among it, and a loading that would take a day ledger past its limit,
  one float past its edge; each check failing a residual that is NaN; and every state
  `Medical_JP_S` reaches accepted in force, on each set of inputs on which those states
  differ.
- **Regeneration**: the committed table is what the generator makes of `Medical_JP_S` today.
- **History**: each opening column read and not recomputed, worked by hand where it departs
  from what the References give: the lapsed share and the cohort's share, each limb's ledger
  binding its room from `t = 0`, both limbs at their limit ending cover at the close of
  month 0 and one limb at its limit, the other one float short, ending nothing, the
  先進医療 ledger and the flag that keeps an exhausted rider closed under a raised cap, the
  入院一時金 count and its flag, and the waived share, the base waiver's among it.
- The policy clock under the premium end, the surrender value, the waiver's close, renewal
  commission and the 定期 final expiry; the mortality cap binding in both models and a NaN
  that reaches a bound staying NaN; the values outside cover; the block; an in-force extract
  without the generator's columns; the runner; the docstrings; and what the default run's
  core of the splice grid reaches.

The default run covers a core of the splice grid, and of the tests that project committed
rows or Reference edges one at a time; `JPLIB_SEC_FULL=1` runs every case. The model's
fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is frozen
at the end of the module, and every later version, the compiled one among them, must
reproduce it.
