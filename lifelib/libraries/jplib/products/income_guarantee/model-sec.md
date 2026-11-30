# In-Force Implementation Notes

**Status:** Draft, 2026-11-30. `IncomeTerm_JP_SEC` is [`IncomeTerm_JP_S`](model.md) taught to
project from a valuation date. Besides policies issued at that date, it takes policies
already in force there, at any month of their term or of the run-off of their claims past
the expiry date, and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and [`technical-notes.md`](technical-notes.md)
models, 収入保障保険 (*shūnyū hoshō hoken*, survivor income term): a death benefit paid as a
level monthly income from the insured event to a fixed expiry date, floored by the
最低支払保証期間 (*saitei shiharai hoshō kikan*, minimum payment guarantee period). This page
says what running in force changes. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`,
which the model's next step adds (JPLIB-SEC-PLAN.md J2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `IncomeTerm_JP_S` on another time axis, and it reads `IncomeTerm_JP_S`'s assumption tables
> in place, every assumption unchanged: the contractual mechanics are sourced, as is the
> anchor cell's published ¥2,565 premium, and every other quantitative assumption is a
> **[std]** standardization, the mortality table a documented proxy for
> 生保標準生命表2018（死亡保険用）. Replace them with company data before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/income_guarantee/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/income_guarantee/run_sec.py 10         # point 10: the anchor cell in force 130 months
python products/income_guarantee/run_sec.py 13         # point 13: the anchor cell at the expiry date
python products/income_guarantee/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `IncomeTerm_JP_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 10:

```python
import modelx as mx
model = mx.read_model("products/income_guarantee/IncomeTerm_JP_SEC")
model.Projection[10].result_cf()
```

`Projection` takes a `point_id`, as `IncomeTerm_JP_S`'s does, until the model's C step
indexes it by position. `result_cf()` has `IncomeTerm_JP_S`'s columns — `pols_if`,
`annuities_if`, `premiums`, `claims_annuity`, `claims_commutation`, `claims_living_needs`,
`claims_lapse`, `claim_expenses`, `annuity_expenses`, `expenses`, `commissions` and
`net_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_pols()` sets out the counts behind it on the same rows: `IncomeTerm_JP_S`'s columns,
with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything is printed.
Everything it prints is ASCII: the product is "shuunyuu hoshou hoken", the term "sai
manryo", and amounts are in JPY.

The runner is uklib's, `--cython` and `--build DIR` among its options; they run the
compiled model from the model's C step on, and until then `--cython` stops with the
library's `build_sec_cy.py`'s message that the model has no `sample_sec.py`.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of the frame.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = 1 + duration_mth(t) //
  12`, the lapse table's key, and `age(t) = issue_age() + duration_mth(t) // 12`, the
  mortality table's. It has two ends: cover, `term_m()`, `N = 12 (expiry_age − issue_age)`
  policy months, and the frame, `end_mth() = N + G − 1`, `IncomeTerm_JP_S`'s frame from
  issue, after the last instalment any claim can make, `G = guar_m()` the guarantee in
  months. `is_active(t)` is cover, `in_frame(t)` the frame. `BasicTerm_SE` reaches the same
  numbers by adding one a month, a recursion as long as the frame; the closed form needs no
  such chain of calls.

Point 10 is the anchor cell in force 130 months. At `t = 0` it is in policy year 11, at
attained age 40, and its frame has 313 rows, `t = 0 … 312`; `IncomeTerm_JP_S` projects the
same months as its rows 130 to 442. Its cover ends at `t = 290`, policy month 420, and the
23 months after carry the run-off of its claims alone. Point 21 is the waiver point to be
issued 13 months after the valuation date: `duration_mth(0) = −13`, it is on the books from
`t_entry() = 13`, rows 0 to 12 are zeros, and its frame has 156 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained age; the lapse table by policy year; the months a half-yearly or annual premium falls due, from issue; renewal commission from the second policy year; the living-needs bar in the last twelve months of cover; the instalments a claim makes, `max(N − m, G)` at its policy month `m`, and the lump sum that settles them; the 復活 lag back to a lapse; the end of cover and the end of the frame | expense inflation, `inflation_factor(t) = 1.01^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date yen, for every point alike. Acquisition,
¥15,000 per policy issued, and the initial commission, half the first year's annualized
premium, are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`IncomeTerm_JP_S` computes: every cell the two models share agrees, but two whose meaning
changed, `pols_if_init()`, now the count already in force at the valuation date, 0 for new
business, and `model_point()`, a row of another table; and `result_pols()`, which gains
`pols_new_biz`. `IncomeTerm_JP_S` charges acquisition and the initial commission on the
count in force at `t = 0`, which on such a point is the count issued, so the two agree at
any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `IncomeTerm_JP_S`'s
columns, its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s
names, and three columns of opening state; the streams the guarantee carries past the
expiry date go in a companion, `annuities_guar_sec.csv`, and the 復活 (*fukkatsu*,
reinstatement) pipeline in another, `reinst_pipeline_sec.csv`. Each is measured at the
**valuation instant**, the start of month 0, before any month-0 event, the reinstatements
returning at the start of month 0 among them. An event that falls at the valuation date
itself is month 0's, the projection's first, made at the References and the tables of the
valuation date, as it is on a policy issued then, and is not history (USLIB-SEC-PLAN.md
D6, precised at its M7): a lapse returning at `t = 0` returns at today's `reinst_rate`.
Each column is what the policy has had, never re-derived from a Reference or a table, which
is an assumption from the valuation date on, so that an assumption changed there reaches
back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, before its reinstatements; for any other, its issue month | the policies in cover at the valuation date, for a point already in force, `IncomeTerm_JP_S`'s end-of-month count of month −1; the policies issued, for one issued at or after it. A point in force may count 0 in cover, its policies having all claimed or lapsed: it still holds its streams in payment and, on a reinstatement point, the lapses yet to return, which come back into cover. 0 from the expiry date on |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `annuities_expiry_init` | streams, counted as the policies are, 0 or more | the start of month 0 | the streams in payment that end at the expiry date: those of the claims at policy months 0 to `min(d − 1, N − G)`, every one of whose last instalments falls at policy month `N − 1`. History: claims already made, at the election then in force. 0 on a point not yet in force, from the expiry date on, and where the guarantee outlasts the term |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived (*hokenryō haraikomi menjo*, 保険料払込免除); 0 without the waiver. The 180-day test sits in the trigger, so there is no deferral and no pipeline |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the share of the issued cohort in cover, `IncomeTerm_JP_S`'s count on its one policy issued, which loads mortality under selective lapsation; 1 on a point not yet in force, 0 from the expiry date on |

The companion `annuities_guar_sec.csv` is keyed `(point_id, j)` and holds, for each point
in force, one row for each stream the guarantee carries past expiry that it is paying at
the valuation date, `j` from `max(1, G − N, d − N + 1)` to `min(G − 1, d − 1 − N + G)`,
`d` its months in force:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `j` | whole months, 1 to `G − 1` | — | the months past expiry the stream's last instalment falls, at policy month `N + j − 1`: the stream of the claim at policy month `N − G + j`. A stream keeps its `j` at every valuation date, where a lag would move with it |
| `annuities_guar_init` | streams, counted as the policies are, 0 or more | the start of month 0 | the streams of that claim still paying at the valuation instant: `IncomeTerm_JP_S`'s `annuities_open(N − G + j)`, never decremented |

The companion `reinst_pipeline_sec.csv` is keyed `(point_id, lag)` and holds, for each
reinstatement point in force, one row for each of its last `min(L, duration_mth)` months,
`L` the 復活 lag, 6 months as shipped:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(L, duration_mth)` | — | the lapses of the policy month `lag` months before the valuation date |
| `reinst_pipeline_init` | lives, counted as the policies are, 0 or more | the start of month 0 | that month's lapses, yet to return, counted as `policy_count` counts the policies: nothing decrements them, and `reinst_rate` applies at their return, at `t = L − lag`, a future event. The count's reinstatements read it with no factor |
| `reinst_pipeline_frac_init` | lives per policy issued, 0 or more | the start of month 0 | the same lapses as a share of the issued cohort, as `cohort_frac_init` measures the policies in cover, which the cohort's share takes back. Scaling the policies leaves it alone |

`IncomeTerm_JP_S` tracks no pipeline on a point without the reinstatement module, and none
is carried there. The pipeline is held as the lapses, not as the returns: held as the
returns, a reinstatement rate changed at the valuation date would not reach the lapses
still to come back. The lapses, like the streams, are counts beside `policy_count`, never a
share of it, and their share of the issued cohort is a column of its own, so that neither
divides by the count: past expiry no policy is left to divide by, and a point in cover can
count 0, every policy having claimed or lapsed, while it still holds streams and, on a
reinstatement point, lapses that come back into cover (JPLIB-SEC-PLAN.md §9 item 13; §6.1,
*Record — M1*, *Carried*). Held per policy in force, as M15 first held them, the lapses of
such a point were lost, and its reinstatements with them.

The model reads every column; `row_kind`, `source_policy_id` and `source_mth`, which
record where the generator took each shipped row from, it never reads, and an
administration extract need not carry them.

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault: a table without a column the projection reads; a `point_id`
twice; a count that is not a number, zero or more; a `duration_mth` that is not a whole
number of months below `2**53` in size, or that issues a policy more than
`future_horizon_mth` months after the valuation date; a module flag, `commutation`,
`living_needs`, `wop` or `reinstatement`, that is not 0 or 1, True or False, since
`IncomeTerm_JP_S` reads each with `bool`, and `bool` of a blank is True: a blank
`commutation` commutes every claim; a `sex`, a premium mode or a rate class it does not
know; an issue age that is not a finite number below `2**53` in size, read with its
fraction discarded as `IncomeTerm_JP_S` reads it; an expiry age that is not a whole number
below `2**53` in size, or not above the issue age; a guarantee the contract does not
write, other than 24 or 60 months (`product-spec.md`), held to that menu as a code is to its
set, where `IncomeTerm_JP_S` read 24.5 as 24; a 年金月額 that is not a whole number of
¥10,000 steps from ¥50,000, where `IncomeTerm_JP_S` accepted ¥150,000.4; a premium that is
not a whole number of yen above 0; a share outside 0 to 1, or streams that are not a
number, zero or more; a point not yet in force with a share waived, a cohort's share other
than 1 or streams; a share waived without the waiver; and streams to the expiry date where
none can be paying, from expiry on or where the guarantee outlasts the term.
`Data.annuities_guar()` refuses a stream row naming a point the table lacks, a `j` twice or
outside 1 to `G − 1`, a stream whose claim fell before issue or not before the valuation
date, one that ended before the valuation date, a count that is not a number, zero or
more, and a point that does not hold one row for each stream it is paying past expiry.
`Data.reinst_pipeline()` refuses a pipeline row naming a point the table lacks, a lag twice,
a lag that predates issue, a point without the reinstatement module, and lapses, counted or
per policy issued, that are not a number, zero or more.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 20 to 70, a 歳満了 (*sai manryō*) expiry outside `expiry_age_min` to
  `expiry_age_max`, 45 to 90, and a 年金現価保険金額 at issue, the 年金月額 over the
  instalments a claim at issue makes valued at `commute_rate`, above `annuity_pv_max`,
  ¥300,000,000 (`product-spec.md`), which `IncomeTerm_JP_S` does not hold. Below a
  `commute_rate` of 0 the cap is compared by building `v^k` by multiplication, refusing as
  soon as the 年金月額 times `v^k` passes it, since the annuity-certain is at least `v^n`
  there: a rate near −1, at which `v ** n` would overflow and raise naming nothing, is
  refused by the cap, by name;
- a point whose frame ended at or before the valuation date, which owes nothing;
- a point valued at or past the expiry date with a policy in cover, a count or a cohort's
  share above 0;
- a `commute_rate` that is not a finite number above −1, on every point, which values a
  lump sum with the module on or off;
- on a living-needs point, a `ln_take_up` outside 0 to 1, a `ln_cap` that is not a finite
  number, zero or more, and a `ln_defer_m` that is not a whole number of months, zero or
  more: the payout's clamp, `max(0, min(ln_cap, gross))`, keeps `IncomeTerm_JP_S`'s order,
  in which no order of the cap keeps every NaN, so the inputs that would make either side
  NaN are refused;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, past which the
  monthly rate `1 − (1 − r)^(1/12)` has no real value, which `IncomeTerm_JP_S` projects as
  a complex premium;
- on a reinstatement point, a `reinst_rate` outside 0 to 1, a `reinst_lag_m` that is not a
  whole number of months, 1 or more, where `IncomeTerm_JP_S` raises `DeepReferenceError` at
  0 and projects 6.5 on float keys, and a `reinst_lag_m` past `reinst_window_m`, the
  three-year window;
- with selective lapsation on, a `sel_lapse_ref` that is not a finite number above 0, which
  the loading divides by;
- a reinstatement point in force whose pipeline does not hold exactly one lag for each of
  its last `min(L, duration_mth)` months.

## The model points

No row of `model_point_table_sec.csv` or of its companions is typed by hand. Every one is
generated from `IncomeTerm_JP_S` and its table by `tests/jp_sec_support.py`, from the
`IncomeTerm_JP_SEC` entry in its `SEC_SPECS`, and the tests regenerate all three and
compare, so an edit to an `IncomeTerm_JP_S` row reaches them or fails the suite. In the
source repository, `python tools/gen_sec_points.py IncomeTerm_JP_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 9 | twin | S points 1 to 9 | issued at `t = 0`: `IncomeTerm_JP_S`'s worked example, its classes, modes, guarantees and modules |
| 10 | derived | S point 1 at S month 130 | the anchor cell mid-term, 0.526802 in cover, its streams one column |
| 11 | derived | S point 1 at S month 398 | `N − G + 2`: its first stream past expiry, `j = 1` |
| 12 | derived | S point 1 at S month 419 | its last covered month, 22 streams past expiry, its survivors maturing at `t = 0` |
| 13 | derived | S point 1 at S month 420 | the expiry date: no policy in cover, 23 streams past expiry, the companion at its widest |
| 14 | derived | S point 1 at S month 442 | the last month of its frame: one stream, a one-row frame |
| 15 | derived | S point 8 at S month 7 | the reinstatement point, its guarantee its term: its pipeline full, six streams past expiry |
| 16 | derived | S point 8 at S month 61 | the same past expiry: 58 streams, its pipeline of no lapses |
| 17 | derived | S point 7 at S month 64 | the waiver point mid-year, a share waived |
| 18 | derived | S point 6 at S month 302 | the five-year guarantee at its `N − G + 2`, half-yearly, its next premium at `t = 4` |
| 19 | derived | S point 5 at S month 228 | the living-needs point in its final year, barred |
| 20 | derived | S point 4 at S month 100 | the commutation point, which opens no stream |
| 21 | future | S point 7, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `IncomeTerm_JP_S` carries into that month before
its reinstatements, its `pols_if_at(d − 1, "AFT_DECR")`, and its state what S carries
there, so the row continues the S projection from there. Its `policy_id` is the S row's
with the month appended, `IG-JP-0001-M130`, and a future row's carries the months to issue,
`IG-JP-0007-F13`. Row `t` of a generated point is month `t + source_mth` of its S point.
The streams hold 123 rows over eight points, and the pipeline 6 lags on each of the two
reinstatement points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`IncomeTerm_JP_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in, before month `t`'s new business: the survivors of
  month `t − 1`'s deaths and lapses plus the reinstatements returning at the start of month
  `t`, as `IncomeTerm_JP_S`'s `pols_if` adds them; at `t_entry()`, the first month on the
  books, `pols_if_init()` and that month's reinstatements; 0 from the expiry date on;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths, before its lapses;
- `"AFT_DECR"`, the end of the month, 0 in the last month of cover, whose survivors mature.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`"BEF_DECR"` count, which `"BEF_NB"` forms itself, and takes through the two decrements in
one product, in `IncomeTerm_JP_S`'s order: the same products, so the same numbers, and the
chain of calls from month `t` back to `t_entry()` is one cell a month, where
`IncomeTerm_JP_S`'s `pols_if` chain runs three. The share of the issued cohort in cover,
`cohort_frac(t)`, which loads mortality under selective lapsation, is a chain of its own
beside it, one cell a month too: `IncomeTerm_JP_S`'s count recursion on its one policy
issued, opening from `cohort_frac_init`, with its reinstatements, `cohort_reinst_frac(t)`,
out of the frame's lapses on the share or the pipeline times `cohort_frac_init`, with no
division. It holds no count, so a count scaled moves none of it, nor the mortality it
loads. On a model just read, at the contract's longest cover, 70 years from issue age 20
under the five-year guarantee, issued now and 120 months on, every module but commutation
and the loading on, each chain called cold runs one cell a month back to `t_entry()` and 3
to 12 cells more; `IncomeTerm_JP_S`'s cold `net_cf` in the last month of cover runs 2,524
deep there (JPLIB-SEC-PLAN.md §6.2).

The roll-forward closes as

```
pols_if(t) + pols_reinst(t + 1) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_lapse(t) + pols_maturity(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < term_m()`, and outside it, before issue and
from the expiry date on, every count of policies and every flow it carries is zero: no
decrement rate is evaluated there, and no table is read at an attained age or a policy year
the policy does not have in cover. The frame is `in_frame(t)`, `0 ≤ duration_mth(t) <
end_mth()`: the streams in payment, the lump sum a claim would take and the waived share
are defined over it, as `IncomeTerm_JP_S` evaluates them over its frame, and are zero
outside it.

## The streams in payment

The ledger is the product. A claim at policy month `m` opens a stream of `max(N − m, G)`
monthly instalments, its last at policy month `max(N − 1, m + G − 1)`, and
`annuities_if(t)`, the streams paying in month `t`, rolls forward as

```
annuities_if(t) = annuities_if(t − 1) − annuities_ended(t) + annuities_open(t)
```

from `annuities_if_init()` at `t_entry()`, the streams carried in: `annuities_expiry_init`
and every companion row. The streams that made their last instalment in month −1 are not
carried, so `annuities_ended` is 0 at `t_entry()`. At the expiry date, policy month `N`,
every stream of a claim up to `N − G` ends at once: the column's, and those opened on the
books since, summed in `IncomeTerm_JP_S`'s order. Past it, at policy month `N + j`, the
stream of the claim `G` months before ends: `annuities_open(t − G)` where that claim is on
the books, the companion's row `j` where it is carried in, none where it would predate
issue. A point valued at or past the expiry date is projected for the instalments its
streams still owe, and nothing on a policy. `annuities_cum(t)`, the instalments due to date,
restarts at the valuation date, and `check_annuity_total` reconciles it to the streams
carried in and the claims since.

## Departures from IncomeTerm_JP_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
claim month passed as `t` is a policy month, and each recursion opens at `t_entry()` from
the opening state. Nineteen cells are new; none of `IncomeTerm_JP_S`'s is gone. The twin
identity compares every cell the two share on the twins of `IncomeTerm_JP_S`'s points, and
a cell of `IncomeTerm_JP_S`'s that this model lacked would fail it.

| Cells | `IncomeTerm_JP_S` | `IncomeTerm_JP_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, `is_active`, `in_frame`, new | `N + G − 1` from issue | `end_mth() − duration_mth_init()` from the valuation date; raises outside the contract's bounds, past the frame, in cover past expiry, on a Reference outside its domain and on a short pipeline | The frame starts at the valuation date |
| `issue_age`, `expiry_age`, `guar_m`, `annuity_mth` | raise outside the envelope as first read, `int()` of the guarantee, the steps after rounding | the column; `Data` and `proj_len()` refuse a point the contract does not issue before anything is projected | A refusal names the point up front |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, three cells a month, from the column's 1.0 at `t = 0` | `"BEF_DECR"`, one cell a month from `t_entry()`, the reinstatements in `"BEF_NB"`; `pols_if_init()` is 0 unless in force | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `sel_lapse_factor`; `cohort_frac`, `cohort_reinst_frac`, new | `1 + λ max(0, 1 − l(t)/l_ref)`, `l(t)` the count | `1 + λ max(1 − l(t)/l_ref, 0)`, `l(t)` the cohort's share in cover, a count-free chain from `cohort_frac_init` | The loading reads the share of the cohort *issued*, which a point counted from its valuation date would otherwise read as whole; held as a ratio to the count, it would move with the count by an ulp and divide by zero at a count of 0, which a point in cover can have, every policy having claimed or lapsed; its reinstatements before the valuation date are the pipeline per policy issued, `reinst_pipeline_frac_init`, read with no factor; the `max` is written value first, so a NaN stays NaN |
| `pols_reinst`; `reinst_pipeline_init`, `reinst_pipeline_frac_init`, new | `reinst_rate × pols_lapse(t − L)` from `t ≥ L` | the same on the books; where the lapse precedes the valuation date, the pipeline's lag, counted as the policies are, with no factor; 0 where it precedes issue; the lag a float counted to | The lapses still to return, carried in, whatever the count at the valuation instant, 0 included |
| `wop_waived_frac` | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; on over the frame, as S's | The waived share carried in |
| `annuities_ended`, `annuities_if`, `annuities_cum`; `annuities_expiry_init`, `annuities_guar_init`, `annuities_guar_first`, `annuities_guar_last`, `annuities_if_init`, new | the ledger from issue, its sum at `N` from policy month 0 | the ledger from the streams carried in, the column ending at `N` with the frame's claims, the companion's row `j` at `N + j`; the instalments to date from the valuation date | The streams in payment are history (K14): a stream keeps its claim's election and its key |
| `commute_pp`, `ln_benefit_pp` | `pay_count(t)`, `t` the claim month; `t ≥ N − 12` | `pay_count(duration_mth(t))`; the bar `duration_mth(t) ≥ N − 12`, in cover; 0 before issue, where S's count would pass `N` | The claim month is a policy month |
| `annuity_certain_factor` | divides by `1 − v` | `n` at `v = 1` | At a `commute_rate` of 0 `IncomeTerm_JP_S` raises `ZeroDivisionError` on every point, all of which value a lump sum |
| `prem_due_pp`, `prem_mode_months` | `t % p == 0`; a dict | `duration_mth(t) % p == 0`, 0 outside cover; an if-chain | The payment clock runs from issue; the decode the C step takes |
| `inflation_factor` | `1.01^(policy_year(t) − 1)`, from issue | `1.01^(t // 12)`, from the valuation date | Unit costs in valuation-date yen |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0`; renewal from `t ≥ 12` | on `pols_new_biz(t)`; renewal from `duration_mth(t) ≥ 12` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `mort_rate`, `lapse_rate`, `pols_death`, `pols_lapse`, `pols_maturity`, `pols_payer` | guarded on `t` from issue | zero outside cover, before any table or rate is read | Before issue S's lookups raise at policy year 0 and below the table's ages |
| `mort_rate_base`, `lapse_rate`, `class_factor`, `rate_class` | the tables read as they stand | each table checked by `Data` before a value of it is read, the class factor at the point's class; a mortality read past the table's ages refused by name | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, "BEF_NB")` | The next month's new business is no part of month `t`'s movement |
| `check_annuity_ledger_resid`, `check_annuity_total_resid` | rebuilt from policy month 0 | rebuilt from the streams carried in and the claims since | The ledger and its total open at the valuation date |
| `check_pay_count_resid` | keyed `t`, a claim month | keyed `m`, the policy month | The same claim wherever the valuation date falls |
| `check_expired_cover_resid` | `t ≥ N` | `duration_mth(t) ≥ N` | Expiry is a policy month |
| `check_pols_roll_fwd`, `check_annuity_ledger`, `check_annuity_total`, `check_expired_cover`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count() + annuities_if_init(), 1)` | The residuals are rounding on the count on the books: the streams are in the scale for the ledger, its total and the cash flow statement, whose residuals round on them too, past expiry on them alone; the roll-forward's residual holds no stream, and they only loosen its tolerance, by at most `1 + streams / policies`; at one policy or fewer, `IncomeTerm_JP_S`'s tolerances |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of the contract's quantities, `reinst_lag_m` and `ln_defer_m`, ship as floats, 6.0,
where `IncomeTerm_JP_S`'s are ints: each is a count of months the projection computes with,
which a compiled model holding it as an int would truncate as it is set, 6.5 to 6, without
a word; as a float it is held as set and refused when not whole, in both engines. The
bounds, `issue_age_min`, `issue_age_max`, `expiry_age_min`, `expiry_age_max`,
`reinst_window_m` and `Data.future_horizon_mth`, stay ints: no formula but a refusal reads
one, so a float set on one changes which points are refused, never a number of a point both
engines accept. Set them as whole numbers.

`IncomeTerm_JP_S`'s own defects are refused here rather than fixed in it, so that the twin
identity and the splice hold without exemptions (JPLIB-SEC-PLAN.md §9 items 7 and 8): a
blank flag, which `IncomeTerm_JP_S` reads as True; a blank premium, NaN in every row; a
negative one, which projects; a blank mortality rate, certain death under its old cap; a
lapse rate past 1, which makes the counts complex; each Reference S projects outside its
domain, the reinstatement lag, the waiver's rates, the living-needs take-up and the
selective-lapse reference among them; and streams in payment below 0. With both settlement
modules on, `IncomeTerm_JP_S` opens `D - (D - LN) - LN` streams a month, 0 but for
rounding of either sign, so its ledger runs on rounding as low as -3.7e-20, which its
ledger check passes. This model computes the same rounding from the same formulas, so the
splice reproduces it, but an opening state holding streams below 0 is refused by name: a
count of streams below 0 is no state a policy holds, rounding or not. Set it to 0.

## Tests

`tests/test_model_conventions_jp.py` holds the twin identity: on the twin of each of
`IncomeTerm_JP_S`'s nine points, every cell `IncomeTerm_JP_S` caches agrees with this
model's at the same arguments, to 1e-9 relative with no absolute floor, the residuals
among them, so every golden of `tests/test_income_guarantee_jp.py` holds here with no
number copied. It also holds the family's other rules: every frame opens at `t = 0`,
`pols_if` is the `"BEF_DECR"` count, new business enters once, and nothing happens before
issue.

`tests/test_income_guarantee_jp_sec.py` holds the rest:

- **The splice**: each S point and seven variants, restated in force at months that
  straddle the product's events — the first month, the half-yearly premium and a full
  pipeline, the anniversary and the annual premium, the last lapse row, the last claim
  whose stream ends at expiry, the first past it and the companion's first row, the
  living-needs cap ceasing to bind, the final-year bar, maturity, the run-off past expiry
  and a one-row frame — continues its S projection from there, in every cell, with the
  selective-lapse loading switched on and expense inflation at 0. The variants put living
  needs on the anchor cell, the waiver and 復活 on an annual payer, the waiver on the
  five-year guarantee, 復活 on the anchor cell, living needs and the waiver where the
  guarantee is the term, both settlement modules together, and a guarantee longer than
  the term.
- **A point counting no policy in cover**: the reinstatement point restated at 25, 26
  and 29 under a mortality cap binding from policy month 24, and at 13 and 15 under a
  lapse rate of 1 in policy year 2, each counting no policy in cover and holding lapses
  yet to return, continues its S projection in every cell, those lapses coming back into
  cover.
- **Another lag**: the 復活 points restated under lags of 3 and 36 months, 36 the window,
  continue S's projection under that lag in every cell; a lag of 1, with one pipeline
  line, and a lag equal to the window are read.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the contract's longest cover, and no cell a chain
  recurses through formats a refusal, whose code a compiled frame would hold at every level
  of the chain.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count on the
  books, policies, streams and lapses yet to return, scaled by 2.5 with the loading on
  scaling every flow and moving no per-policy value, the pipeline per policy issued among
  them, bit for bit, and the checks closing on ten million policies.
- **Validation**: each malformed table, companion or assumption table refused by name, a
  guarantee off the contract's menu and a 年金月額 off its steps among them, each bound of
  the contract refusing the value just past it, and a twin once the bound moves past it,
  each module's Reference refused outside its domain, the reinstatement lag among them, a
  `commute_rate` near −1 refused by the 年金現価 cap rather than by an overflow, and
  every state `IncomeTerm_JP_S` reaches accepted in force, but the streams below 0 its
  rounding reaches with both settlement modules on, set aside and shown refused by name.
- **Regeneration**: the committed table and companions are what the generator makes of
  `IncomeTerm_JP_S` today.
- **History**: the streams in payment read and not recomputed, a commutation elected after
  them leaving them in payment, each stream past expiry keeping its key at every valuation
  date; the pipeline, the waived share and the cohort's share read at the valuation
  instant, a reinstatement or incidence rate changed at the valuation date reaching back
  over no month already run.
- The run-off past expiry; the zero discount; the cap on mortality binding through the
  product in both models, and a NaN that reaches a bound staying NaN; the values outside
  cover and outside the frame; the block; an in-force extract without the generator's
  columns; the runner; the docstrings; and what the default run's core of the splice grid
  reaches.

The default run covers a core of the splice grid; `JPLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.
