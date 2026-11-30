# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `Term_JP_SEC` is [`Term_JP_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of any term (*hoken kikan*, 保険期間), and policies to be written
in the ten years after it, as lifelib's `basiclife/BasicTerm_SE` extends
`basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what
running in force changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in
`BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the
model's next step adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Term_JP_S` on another time axis, and it reads `Term_JP_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, as is the anchor
> cell's published premium [S2], and every other quantitative assumption is a **[std]**
> standardization, the mortality table a documented proxy for
> 生保標準生命表2018（死亡保険用）. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/term_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/term_life/run_sec.py 10         # point 10: the anchor cell in force 130 months
python products/term_life/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Term_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/term_life/Term_JP_SEC")
model.Projection[10].result_cf()
```

`Projection` takes a `point_id`, as `Term_JP_S`'s does, until the model's C step indexes it
by position. `result_cf()` has `Term_JP_S`'s columns — `pols_if`, `premiums`,
`claims_death`, `claims_living_needs`, `claims_lapse`, `claim_expenses`, `expenses`,
`commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Term_JP_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "teiki hoken", the shapes "nen manryo" and
"sai manryo", and amounts are in JPY.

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
  from the model point. The contract runs on it: `duration(t) = duration_mth(t) // 12`,
  `policy_year(t) = duration(t) + 1`, the lapse table's key,
  `age(t) = age_at_entry() + duration(t)`, the mortality table's, and the term index
  `k = 1 + duration(t) // n` on a 年満了 (*nen manryō*) point. `end_mth()` is `Term_JP_S`'s
  frame from issue on that clock, the policy month cover ends at. `BasicTerm_SE` reaches
  the same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 10 is the anchor cell in force 130 months. At `t = 0` it is in policy year 11, its
second term, at attained age 40, and its frame has 470 rows, `t = 0 … 469`; `Term_JP_S`
projects the same months as its rows 130 to 599. Its second term ends at `t = 109`, policy
month 239, and its third, priced at today's scale, starts at `t = 110`. Point 18 is the
waiver point to be issued 13 months after the valuation date: `duration_mth(0) = −13`, it
is on the books from `t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 373 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the term index, and through it the premium of each term and the months it renews in; the renewal decline at a term's last month; the months a half-yearly or annual premium falls due, from issue; renewal commission from the second policy year; the commission at 更新 in a renewed term's first month; the living-needs bar in the last twelve months of cover; the end of cover | expense inflation, `inflation_factor(t) = 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥15,000 per policy issued, and the initial commission, half the first term's annualized
premium, are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Term_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `Term_JP_S` charges acquisition and the initial commission on the count in
force at `t = 0`, which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Term_JP_S`'s columns, its
count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and three
columns of opening state; the 復活 (*fukkatsu*, reinstatement) pool goes in a companion,
`lapse_pool_sec.csv`. Each is measured at the **valuation instant**, the start of month 0,
after month −1's reinstatements and before any month-0 event. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References and the
tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued in the first month of a
renewed term, that 更新 (*kōshin*, renewal) is priced at today's scale and its commission at
更新 falls at `t = 0`. Each column is what the policy has had, never re-derived from a
Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's reinstatements; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `premium_mth_pp_init` | whole yen a month, above 0 | the start of the term under way, at the scale then in force | the monthly premium of the 保険期間 under way: history, since rate cards are repriced; present only on a point in force whose term under way began before the valuation month, and blank elsewhere, where the term under way, if any, starts at the valuation date or later and is priced at today's scale |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived (*hokenryō no haraikomi no menjo*, 保険料の払込の免除); 0 without the waiver. The 180-day test sits in the trigger, so there is no deferral and no pipeline |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the share of the issued cohort still in force, `Term_JP_S`'s count on its one policy issued, which loads mortality under selective lapsation; 1 on a point not yet in force |

The companion `lapse_pool_sec.csv` is keyed `(point_id, lag)` and holds, for each point in
force, one row for each of its last `min(W, duration_mth)` months, `W` the 復活 window in
months, 36 as shipped:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(W, duration_mth)` | — | the vintage: the lapses of the policy month `lag` months before the valuation date |
| `lapse_pool_init` | lives per policy in force, 0 or more | the start of month 0 | that vintage's lives still in the 復活 window, after the reinstatements of the `lag − 1` months since, `L(d − lag)(1 − ρ_m)^(lag − 1)` |

Every point in force carries its pool, whether the reinstatement module is on or off, as
`Term_JP_S` tracks and publishes the pool either way, and a Reference can switch the module
on at the valuation date (JPLIB-SEC-PLAN.md §9 item 12). The pool is measured at the
valuation instant, not at each vintage's lapse: held as the lapses, the months already run
would be run again at today's reinstatement rate.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which
record where the generator took each shipped row from, it never reads, and an
administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without one of the five in-force columns; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a module flag, `living_needs`, `wop`
or `reinstatement`, that is not 0 or 1, since `Term_JP_S` reads each with `bool`, and
`bool` of a blank is True; a `sex`, a term shape, a premium mode or a contract boundary it
does not know; an issue age, a ceiling or the term's own column, `term_y` on a 年満了 point
and `expiry_age` on a 歳満了 (*sai manryō*) one, that is not a finite number below `2**53`
in size; a sum assured that is not a number above 0; a 歳満了 expiry the contract does not
write, other than 60, 65, 70 or 80 (`product-spec.md`), held to that menu as a code is to
its set; a 歳満了 expiry or a 年満了 ceiling at or below the issue age; a share outside 0
to 1; a point not yet in force with a share waived or a cohort's share other than 1; a
share waived without the waiver; and a premium of the term under way that is missing where
it is read, not a whole number of yen above 0, or present where it is not. Every premium
holds the ¥248 policy fee [S2], and the decline at the end of the term under way divides
by this one, so a premium of 0 is no state a policy can hold. `Data.lapse_pool()` refuses a pool row naming a point the table
lacks, a lag twice, a lag that predates issue, and lives that are not a number, zero or
more.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 65; and on a 年満了 point, a term other than the contract's 10
  years, below `term_y_min` or above `term_y_max`, both 10, or a ceiling above
  `renew_ceiling_max`, 80 (`product-spec.md`). T2 raises `term_y_max` to 20 for its 20-year
  variant. `Term_JP_S` projects an issue age of 85 or a 歳満了 expiry at the issue age as an
  empty frame whose checks pass vacuously, a term of 0 as `ZeroDivisionError`, a ceiling of
  85 as `KeyError`, and a 15-year term, or a 歳満了 expiry of 75, as the contract issues
  neither;
- a point whose cover ended at or before the valuation date;
- on a living-needs point, a sum assured above `ln_cap`, which would be accelerated in part,
  out of scope, where `Term_JP_S` raises only when `ln_amount()` is first reached; a
  年満了 point under `current_term`, where the frame's last twelve months, which
  `Term_JP_S` bars, are the last year of a term the contract renews; and a `ln_take_up`
  outside 0 to 1;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, and on a
  reinstatement point, `reinstate_rate`: past 1, the monthly rate `1 − (1 − r)^(1/12)` has
  no real value, which `Term_JP_S` projects as a complex number;
- on a 年満了 point, `decline_base` or `decline_max` outside 0 to 1, a share of the
  survivors past which the decline would take more lives than are left;
- a `reinstate_window` that is not a whole number of years, 0 or more;
- a point in force whose pool does not hold exactly one lag for each of its last
  `min(W, duration_mth)` months.

## The model points

No row of `model_point_table_sec.csv` or of `lapse_pool_sec.csv` is typed by hand. Every
one is generated from `Term_JP_S` and its table by `tests/jp_sec_support.py`, from the
`Term_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Term_JP_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Term_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `Term_JP_S`'s worked example, its shapes, modes, boundaries and modules |
| 10 | derived | S point 1 at S month 130 | the anchor cell in its second term, its premium of ¥1,823 carried, a full pool of 36 lags |
| 11 | derived | S point 1 at S month 120 | the anchor cell on its first renewal: the 更新 at `t = 0`, priced at today's scale, no premium carried |
| 12 | derived | S point 7 at S month 64 | the waiver point mid-year, a share waived, its next half-yearly premium at `t = 2` |
| 13 | derived | S point 8 at S month 125 | the reinstatement point in its second term, the pool reinstating |
| 14 | derived | S point 4 at S month 485 | the truncated five-year final term, 75 to 80, its premium carried |
| 15 | derived | S point 9 at S month 170 | the oldest 歳満了 point inside the living-needs bar, its last premium paid before the valuation date |
| 16 | derived | S point 5 at S month 60 | the `current_term` point mid-term: its frame ends with the first term, at policy month 120 |
| 17 | derived | S point 1 at S month 599 | in its last covered month: a one-row frame |
| 18 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `Term_JP_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 10 opens with 0.446804 policies, 44.7% of the cohort, and a premium of
¥1,823 to the end of its term. Its `policy_id` is the S row's with the month appended,
`JP-TL-0001-M130`, and a future row's carries the months to issue, `JP-TL-0007-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. The pool holds 36 lags
for each of the eight points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Term_JP_S`'s four timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and declines plus its reinstatements, as
  `Term_JP_S`'s `pols_if` adds them; carried into `t = proj_len()`, where it is the
  survivors whose cover expires, `Term_JP_S`'s `pols_if(proj_len())`;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths, before its ordinary lapses;
- `"BEF_DECLINE"`, after its lapses, before the renewal decline;
- `"AFT_DECR"`, the end of the month, after all three, before any reinstatement.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`"BEF_DECR"` count, which `"BEF_NB"` forms itself, and takes through the three decrements
in one product, in `Term_JP_S`'s order: the same products, so the same numbers, and the
chain of calls from month `t` back to `t_entry()` is one cell a month, where `Term_JP_S`'s
`pols_if` chain runs four. The share of the issued cohort in force, `cohort_frac(t)`, which
loads mortality under selective lapsation, is a chain of its own beside it, one cell a
month too: `Term_JP_S`'s count recursion on its one policy issued, opening from
`cohort_frac_init`, with its reinstatements out of a pool per policy issued,
`cohort_pool_frac(t)`. It holds no count, so a count scaled moves none of it, nor the
mortality it loads. On a model just read, a cold `net_cf` in the last month runs 9 cells
deeper than one a month on the 年満了 point and 10 on the 歳満了 point, at the longest cover
of each term shape, 60 years from issue age 20, issued now and 120 months on, with every
module and switch on; `Term_JP_S`'s runs 2,885 deep on its 720 months.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_lapse(t) + pols_decline(t) − pols_reinstate(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The pool's ledger closes over the opening vintages as over the frame's:

```
pols_lapse_pool(t) − pols_lapse_pool(t + 1)
    = pols_reinstate(t) + pols_lapse_expire(t) − pols_lapse(t)
```

where an opening vintage `k` leaves the window at `t = W − k`, carried on at
`(1 − ρ_m)^t` from the valuation instant.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Term_JP_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age, a policy year or a term the policy does not have: the term index, the rates,
the premiums, the waived share and the reinstatements are zero outside cover, before any
table or rate is read.

## Departures from Term_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a contractual schedule at a month passed as `t` is a read keyed by the term or at
the policy month, and each recursion opens at `t_entry()` from the opening state.
Sixteen cells are new; none of `Term_JP_S`'s is gone. The twin identity compares every
cell the two share on the twins of `Term_JP_S`'s points, and a cell of `Term_JP_S`'s that
this model lacked would fail it.

| Cells | `Term_JP_S` | `Term_JP_SEC` | Why |
|---|---|---|---|
| `duration`, `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 N`, or `12 min(N, n)` under `current_term`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; under `current_term` the term in force at the valuation date, `12 min(N, k0 n)`; raises outside the contract's bounds, past cover, on a living-needs point the clause does not fit, on a module rate outside 0 to 1 and on a short pool | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, four cells a month, from the column's 1.0 at `t = 0`; `pols_if_at` 0 from `proj_len()` | `"BEF_DECR"`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `"BEF_NB"` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `sel_lapse_factor`; `cohort_frac`, `cohort_pool_frac`, new | `1 + λ max(0, 1 − l(t)/l_ref)`, `l(t)` the count | `1 + λ max(1 − l(t)/l_ref, 0)`, `l(t)` the cohort's share in force, a count-free chain from `cohort_frac_init` | The loading reads the share of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; held as JPLIB-SEC-PLAN.md §6.1's `cohort_frac_init × pols_if(t) / policy_count()`, written left to right, the share moves the mortality it loads in 1,426 of the committed points' 5,940 months under T4's 2.5 times the count with its switches on, and divides by zero at a count of 0, where the chain moves none; the `max` is written value first, so a NaN stays NaN |
| `premium_mth_pp`; `premium_mth_pp_k`, `premium_held`, new | the scale of today's tables in every term | the term under way's `premium_mth_pp_init` where that term began before the valuation month, and today's scale in every later term | The premium of the term under way was fixed at its start, at the scale then in force, and rate cards are repriced (K14) |
| `prem_rate_m`; `prem_rate_m_k`, new | keyed by `t` | keyed by the term, read at `term_index(t)`; 0 outside cover | A term priced without a month passed as `t`; on the ceiling `Term_JP_S`'s `prem_rate_m(proj_len())` divides by zero |
| `comm_init_pp` | `comm_init_rate × prem_pp(0)` | `comm_init_rate × 12 P_m(1)`, term 1's premium at today's scale | S's month 0 is not the issue month on a point in force; the commission is charged on new business alone, and never clawed back |
| `decline_rate` | `(t + 1) % 12n == 0`, not at `t ≥ proj_len() − 1` | `(duration_mth(t) + 1) % 12n == 0`, not at `duration_mth(t) ≥ end_mth() − 1`; 0 outside cover | A boundary is a policy month; the first jump of a point in force divides by the premium carried |
| `prem_due_pp` | `t % p == 0`, from `t = 0` | `duration_mth(t) % p == 0`; 0 outside cover | The payment clock runs from issue |
| `ln_available` | `t < proj_len() − 12` | `duration_mth(t) < end_mth() − 12`, in cover | The bar is the year before the non-renewable expiry |
| `comm_new_term` | `t == (k − 1) 12n` | `duration_mth(t) == (k − 1) 12n`, in cover | A renewed term's first month is a policy month |
| `pols_lapse_pool`, `pols_lapse_expire`; `lapse_pool_init`, new | vintages from month 0, none before | the opening pool's vintages, `lapse_pool_init(k) pols_if_init() (1 − ρ_m)^t` while `k ≤ W − t`, then the frame's from `t_entry()`; a vintage expiring before the valuation date the opening pool's | The 復活 pool carried in, at the valuation instant |
| `wop_waived_frac` | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; 0 outside cover | The waived share carried in |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date | Unit costs in valuation-date yen |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `term_index`, `mort_rate_base`, `lapse_rate`, `prem_rate_m`, `premium_mth_pp`, `prem_due_pp`, `pols_*`, `pols_payer`, `pols_reinstate`, `ln_payout_pp`, `expenses` | unguarded: no `Term_JP_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue S raises `KeyError` below age 20 and at policy year 0, reads term index 0, and fires a decline at policy month −1 |
| `mort_rate_at_age`, `lapse_rate`, `policy_fee_m`, `prem_rate_m_k`, `omega_age` | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read past the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_prem_level_resid` | 0 at `t ≤ 0` | 0 at `t ≤ t_entry()` | No month before the books open is read |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_lapse_pool`, `check_pols_payer`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count(), 1)` | The residuals are rounding on that many policies; at one policy or fewer, `Term_JP_S`'s tolerances |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Three of `Term_JP_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (JPLIB-SEC-PLAN.md §9 items 7 and 8): the living-needs
payout's six months of premium ignore a renewal inside them, which [S1] charges at the
renewed rate, and no point reaches it; the reinstatement arrears and the suicide and
contestability clocks are not monetized; and a blank flag, which `Term_JP_S` reads as True,
is refused here by `Data`, `Term_JP_S` left as it is.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`Term_JP_S`'s nine points, every cell `Term_JP_S` caches agrees with this model's at the
same arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_term_life_jp.py` holds here with no number copied. It also holds the
family's other rules: every frame opens at `t = 0`, `pols_if` is the `"BEF_DECR"` count,
new business enters once, and nothing happens before issue.

`tests/test_term_life_jp_sec.py` holds the rest:

- **The splice**: each S point and five variants, restated in force at months that straddle
  the product's events — the first vintage, the half-yearly and annual premiums, the
  anniversary, the first expiry from the pool, the ultimate lapse, each renewal and the
  month before it, the truncated final term, the living-needs bar and the last covered
  month — continues its S projection from there, in every cell, with every switch that
  ships off switched on and expense inflation at 0. The variants put every module on a
  年満了 annual payer and the three on a 歳満了 half-yearly payer and on the truncated point,
  a 歳満了 point under `current_term` with living needs, and a 20-year term.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each term shape, and no cell a
  chain recurses through formats a refusal, whose code a compiled frame would hold at
  every level of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count scaled by
  2.5 with every switch on scaling every flow and moving no per-policy value, bit for bit,
  and the checks closing on a million policies.
- **Validation**: each malformed table, pool or assumption table refused by name, a
  歳満了 expiry off the contract's menu and a premium of 0 among them, each bound of the
  contract refusing the value just past it, and a twin once the bound moves past it, the
  年満了 term at 15 and 37 years among them, each module rate refused outside 0 to 1, a
  non-finite decline bound among them, and every state `Term_JP_S` reaches accepted in
  force.
- **Regeneration**: the committed table and pool are what the generator makes of
  `Term_JP_S` today.
- **History**: the premium of the term under way read and not recomputed, a repriced scale
  reaching back over no month of it, and the elastic decline at its end dividing by it; a
  renewal at the valuation date priced at today's scale; the pool, the waived share and the
  cohort's share read at the valuation instant, a reinstatement or incidence rate changed
  at the valuation date reaching back over no month already run.
- The caps on mortality and on the decline, binding through the product in both models,
  and a NaN that reaches a bound staying NaN; the values outside cover; `current_term` in a
  later term; the block; an in-force extract without the generator's columns; the runner;
  the docstrings; and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.
