# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `TD_FR_SEC` is [`TD_FR_S`](model.md) taught to project from a
valuation date. Besides policies issued at that date, it takes policies already in force
there, in any month of their policy year, and policies to be written in the ten years after
it, as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is
the one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py`
beside the model (FRLIB-SEC-PLAN.md V2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `TD_FR_S` on another time axis, and it reads `TD_FR_S`'s assumption tables in place, every
> assumption unchanged: the contractual mechanics are sourced, as [`model.md`](model.md)
> sets out, and every behavioural and experience assumption is a **[std]** standardization,
> the mortality table a proxy where the homologated TH 00-02 and TF 00-02 tables are cited
> and not redistributed [REG-R22] [REG-R23]. Replace the decrement and expense tables with
> company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/temporaire_deces/run_sec.py             # point 1: the anchor cell at issue
python products/temporaire_deces/run_sec.py 13          # point 13: the same, in force
python products/temporaire_deces/run_sec.py --block     # every model point, summed by row
python products/temporaire_deces/run_sec.py 13 --cython # point 13 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and `.gitignore`
covers it.

The first prints the twelve rows `run.py` prints for `TD_FR_S`'s point 1, with the policy
counts behind them. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/temporaire_deces/TD_FR_SEC")
model.Projection[12].result_cf()      # point 13, the table's thirteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `TD_FR_S`'s takes a `point_id`: `Projection[12]` is point 13, and its
`point_id()` says so. `result_cf()` has `TD_FR_S`'s columns — `pols_if`, `premiums`,
`claims_death`, `claims_ptia`, `claims_lapse`, `expenses`, `commissions`, `net_cf` and
`liability_cf` — with one row per month from the valuation date, `t = 0 … proj_len() − 1`.
`result_cf_annual()` sums it into policy years, and on a point valued mid-year its first row
is the rest of the year under way. `result_pols()` sets out the counts behind it on the
monthly rows: `pols_if`, `pols_new_biz`, then the month's deaths, PTIA claims and lapses in
processing order, and `TD_FR_S`'s other columns, each annual rate beside its monthly one,
the card's rate, the year's cotisation, the month's instalment and the capital.

`--block` projects every point and releases its ItemSpace once its frame is read, so the run
holds the cells of one point at a time. Deleting it, `del model.Projection[12]`, is not
enough: an ItemSpace sits in reference cycles, which only Python's cyclic collector frees,
so the runner collects after each release. It freezes everything alive (`gc.freeze()`) once
the model and its table are read, and again once it has asked every point for its frame, so
that each collection scans only what the block has made since. It keeps the block's sum as
it goes, compensated as pandas sums a `groupby`, so that the block is, bit for bit, the
frames concatenated and summed by `t`.

The runner is uklib Term's, and `--build DIR` runs a build made elsewhere (*The compiled
model*). The tool goes with the library, into lifelib and into a `lifelib.create()` copy, so
`--cython` builds there as here. A product directory taken out of its library has no build
tool above it, and there `--cython` stops before building, saying so.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force at
  time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. It is the technical notes' `t`, and the contract runs on it:
  `duration(t) = duration_mth(t) // 12`, the completed policy years,
  `policy_year(t) = duration(t) + 1`, the key of the lapse table and the benefit schedule,
  and `age(t) = issue_age() + duration(t)`, that of the mortality table and the rate card,
  as in `TD_FR_S`. `BasicTerm_SE` reaches the same numbers by adding one a month, a
  recursion as long as the frame; the closed form needs no such chain of calls.

Point 13 is the anchor cell in force 54 months. At `t = 0` it is in policy year 5 at
attained age 62, it next pays at `t = 6`, its fifth anniversary, and its frame has 150 rows,
`t = 0 … 149`; `TD_FR_S` projects the same months as its rows 54 to 203. Point 19 is the
waiting-period point to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 289 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the attained age, and with it the rate card, the mortality table and the end of PTIA cover; the lapse table and the benefit schedule by policy year; the renewal, its drift and its premium shock; the instalments; the first-year suicide void and the first year's commission; the *délai d'attente*; the year-opening ratio of the selective lapsation; the final year without lapse and the end of cover | expense inflation, `inflation_factor(t) = 1.02^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in the euros of the valuation date for every point alike
(USLIB-SEC-PLAN.md D7). `TD_FR_S` inflates by the policy year from issue, which on a policy
in force would inflate today's charge by the years it has already run: the `constante` point
valued on its fifth anniversary would pay 2,30 € of maintenance a month where it pays
2,08 €. Acquisition, 250 € per policy issued, is charged in the issue month and not
inflated, as in `basiclife/BasicTerm_SE`.

A quantity that belongs to a policy *year* rather than to a month is asked by the year: five
cells are named `_py` and take `y`, 0-based, as `disc_factor(y)` and `pols_tariff(y)`
already do in `TD_FR_S`. The `constante` equivalence needs the rates and the tariff
cotisation of every year of cover from issue, and the premium shock the cotisation of the
year before, where `TD_FR_S` passes a policy month as `t`; on the valuation clock that is
another month, and on a point in force a month before the valuation date.

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

Two points' *annual* frames line up by policy year and not by date, so a block is summed on
the monthly ones.

On a point issued at `t = 0` the two clocks coincide, and the model computes what `TD_FR_S`
computes: every cell the two models share agrees, but two whose meaning changed,
`pols_if_init()`, now the count already in force at the valuation date, 0 for new business,
and `model_point()`, a row of another table.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `TD_FR_S`'s columns, one of
them renamed, and adds `duration_mth`, under `basiclife/BasicTerm_SE`'s names, and seven
columns of opening state. Each state column is an amount per policy or a ratio, so that
`policy_count` is the one weight on every flow, and each is measured at the valuation
instant, the start of month 0, before any month-0 event (USLIB-SEC-PLAN.md D6), but two that
look back from it: `lapse_cum_prev_anniv_init`, to the anniversary that opened the policy
year under way, and `prem_pp_prev_init`, to the year before that one. Each is history: what
the policy has been charged and has paid, and what its cohort has lost, never re-derived
from a Reference or a table, which is an assumption from the valuation date on, so that a
change made there reaches back over no month already run (FRLIB-SEC-PLAN.md H3, K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, before any month-0 event; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `lapse_cum_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the cumulative lapse ratio `w_cum`: the share of the issued cohort that has lapsed |
| `lapse_cum_prev_anniv_init` | a share of the policies issued, 0 to `lapse_cum_init` | the anniversary that opened the policy year under way; `lapse_cum_init` itself on an anniversary, 0 in the first policy year | the ratio the year's selective-lapsation loading is struck on, which the whole year keeps |
| `cohort_frac_init` | a share of the policies issued, 0 to 1 | the start of month 0 | the share of the issued cohort still in force, which turns each later month's lapses into a share of the cohort |
| `tariff_factor_init` | a factor above 0 | the start of month 0: mid-year the policy year under way's, on an anniversary that of the year it closes | the re-ratings given since issue that `premium_rate_table.csv` does not hold, as one factor on its rates: `1.02^5` beside the card the policy was issued on, where its class has been re-rated 2 % five times since, and 1 beside the card in force, which holds them already |
| `prem_pp_init` | euros a year, *frais d'échéance* included | as `tariff_factor_init` | the annual cotisation of that policy year, as its renewal struck it |
| `prem_pp_prev_init` | euros a year | the renewal before that one | the annual cotisation of the policy year before; read mid-year from the second policy year on, and blank on every other point |
| `prem_refund_pp_init` | euros | the start of month 0, month 0's own instalment not among them | the cotisations collected since issue, which a death inside the *délai d'attente* returns |
| `level_premium` | euros a year, the fee not included | issue | `TD_FR_S`'s own column: on a `constante` point in force the level cotisation struck when the policy was written, required above 0; on new business 0 derives it, as in `TD_FR_S`; not read on the `revisable` form |

**An anniversary at the valuation date is month 0's own event.** A renewal, a re-rating and
the shock they cause fall at `t = 0` on a point valued on its anniversary, and the model
makes them there, on the card, the drift and the fee of the valuation date, as it does on a
policy issued then (USLIB-SEC-PLAN.md D6). So on such a point the factor and the cotisation
carried in are those of the year the anniversary closes, and the closing year's cotisation
is what the rise at `t = 0` is measured against. `duration_init()` names that policy year.

So an extract written after the anniversary's renewal has run, which holds the new year's
factor and cotisation, must be put back to the year the anniversary closes. At month 12
`Data` refuses it, the total collected being the first year's. On a later anniversary it
passes every rule, and the renewal is made twice. On the anchor cell at month 60, under a
drift of 2 %, the cotisation of month 0 is then 3 327,81 € for 3 262,56 €; and at month 24,
under a `shock_lapse_beta` of 1,5, the renewal at age 60 is measured against itself, so that
its shock is 1 for 1,420796 and the premiums over the frame 28 939,69 € for 27 947,89 €.

**The card and its factor are read together.** A renewal from the valuation date on is
struck on the file's rate times `tariff_factor_init`, then one step of `tariff_drift` for
each anniversary from month 0 on. So the factor holds what the file does not. Replacing the
file by the card in force, whose rates already hold the re-ratings given since issue, takes
the factors of the points in force back to 1. Left as they were beside such a card, they
re-rate it a second time: the anchor cell in force 66 months, under a drift of 2 %, would
pay 3 991,23 € at its next renewal for 3 614,98 €, and 10,41 % more premium over its frame.
A policy issued at or after the valuation date is issued on the file's card as it stands, so
its factor is 1.

What `TD_FR_S` would do instead is the reason for each column. It projects from issue at one
set of assumptions, so a change made at the valuation date rewrites the past:

| Set at the valuation date | `TD_FR_S` rewrites | Here it is |
|---|---|---|
| `tariff_drift`, or a new rate card, or the loadings and fees of the payment modes | every cotisation since issue. A drift of 2 % set at month 66 lifts the anchor cell's cotisation of the year under way from 2 955,00 € to 3 262,56 €, and with it the instalments left of the year; set at month 30, it moves the shock of a rise already billed, at a `shock_lapse_beta` of 1,5, from 1,420796 to 1,462212; and a two-year window on point 9, paid monthly, returns 679,05 € at month 23 for the 672,48 € collected | `tariff_factor_init`, `prem_pp_init`, `prem_pp_prev_init`, `prem_refund_pp_init` |
| `tech_rate`, and the rates the equivalence reads | the level cotisation of the `constante` form. At 1 % point 2's 3 914,39 € becomes 3 875,19 € | `level_premium` |
| `lapse_table.csv`, `shock_lapse_beta`, `shock_lapse_g0`, `mort_table.csv`, `ptia_ratio`, `sel_lapse_lambda`, `sel_lapse_ref` | the decrements since issue, and so the share lapsed and the share in force. A `shock_lapse_beta` of 1,5 moves the anchor cell's ratio at month 60 by 6,6 % | `policy_count`, `lapse_cum_init`, `lapse_cum_prev_anniv_init`, `cohort_frac_init` |
| `expense_infl` | the charge of every month since issue, inflated from issue | nothing: inflation runs from the valuation date |
| `suicide_year1_factor`, `acc_share`, `benefit_schedule.csv`, `claim_expense`, `acq_expense`, `maint_expense`, `comm_rate_init`, `comm_rate_renew` | the claims, the expenses and the commissions of the months before it, which no later month reads: no claim is recovered, no commission clawed back, no expense deferred | nothing |

Five of the seven can matter only where a module that ships off is on, or was before the
valuation date: the drift, the shock and the selective lapsation. All seven are carried
whether or not it is, since a switch set at the valuation date would otherwise find no
history. A test holds each column to be read and not rebuilt, and another writes the product
out on its own, month by month, changes every assumption at the valuation date in turn, and
holds the model to it.

Nothing is carried for PTIA: the acceleration leaves no life behind, and its cover ends at
an attained age the policy clock gives. Nor for the suicide void, the first year's
commission, the window's end or the final year, which the same clock decides.

`lapse_cum_init` is the ratio as `TD_FR_S` defines it, a share of the policies issued, so
the count does not move it. Its increments are a share of the issued cohort too, which a
point in force does not count: `TD_FR_S` divides each month's lapses by the count issued.
Here `cohort_frac(t)` is the share of the issued cohort in force, the notes' `l(t)` from 1
at issue, and the ratio grows by `cohort_frac(t) (1 − q_dm − q_pm) w_m` a month, with no
count in it.

| `TD_FR_S` | `TD_FR_SEC` | Why |
|---|---|---|
| `pols_if_init` (1.0) | `policy_count` | The count, under BasicTerm_SE's name. `pols_if_init()` now means the count in force at the valuation date, 0 for a point issued at or after it |
| — | `duration_mth` | The policy clock, in months, any month of a policy year: every `TD_FR_S` point is new business |
| `level_premium` (0 derives it) | `level_premium`, above 0 on a `constante` point in force | The level was struck once, at issue |
| — | the seven state columns | `TD_FR_S` projects from issue and rebuilds each |

The columns carried over are read as `TD_FR_S` reads them. For a policy in force, the facts
they record are still those at issue:

| Column | Unit | Measured at |
|---|---|---|
| `point_id`, `policy_id` | labels | — |
| `issue_age` | years, *différence de millésime* | issue, not the valuation date: `age(0)` is the attained age there |
| `issue_date` | a date | issue; read by no formula, the clock opening from `duration_mth` |
| `premium_form`, `benefit_shape`, `sex`, `smoker` | codes, as in `TD_FR_S`'s table; `benefit_shape` is `constant` on every point, the one shape modelled | issue |
| `sum_assured`, `rating_factor`, `accident_multiplier` | euros; multiples | issue, level through the cover |
| `cover_end_age`, `ptia_end_age` | attained ages | the contract |
| `waiting_period_y` | whole policy years | issue: the window runs from issue on the policy clock |
| `premium_rate_id`, `benefit_schedule_id` | keys of the card and the schedule | the card the renewals from the valuation date on are struck on, times `tariff_factor_init` |
| `prem_freq` | a payment mode | the mode billed, since issue and over the frame |

Four more columns, `row_kind`, `source_policy_id`, `source_mth` and `source_refs`, record
where the generator took each shipped row from (below). No formula reads them, and an
in-force extract need not carry them: without them the model projects the same numbers, and
`run_sec.py` runs.

### What the table must hold

`Data.model_point_table()` checks the table as it reads it, over all rows at once. The first
check that fails raises `ValueError`, naming the missing column or every point that fails
it:

- the ten in-force columns are present, and no `point_id` appears twice;
- `policy_count` is a number, zero or more; `duration_mth` is a whole number of months,
  below `2**53`, and −120 or more, future new business being written over a horizon,
  `Data.future_horizon_mth`, 120 months as shipped, which set to 0 refuses future new
  business altogether;
- each state column is a number in its range, and a point not yet in force holds the issue
  values, 0 for the two ratios and the two amounts, 1 for the cohort's share and the factor,
  and no cotisation of a year before;
- a point in force has a cotisation and a total collected above 0, and, where it counts any
  policy, some of its cohort in force; the shares lapsed and in force come to at most 1, to
  1.5e-6, an extract carrying each to six decimals; the year-opening ratio is 0 in the first
  policy year, the ratio itself on an anniversary and no more than it on any point; the
  factor is 1 up to the first anniversary, whose re-rating is the projection's when it falls
  at the valuation date; and the cotisation of the year before is there exactly where a
  formula reads it;
- on a `constante` point in force the level is above 0, and neither cotisation below it, to
  a cent;
- the total collected is what the point's own cotisations make it: exactly in the first two
  policy years, and at least from the third, whose earlier cotisations the point does not
  carry. It may miss by a cent and a half, the rounding of the three columns, and by half a
  cent more for each instalment counted, since an insurer bills each to the cent: S point
  4's first year, 933,20 €, is billed as twelve instalments of 77,77 €, 933,24 €;
- each code is one `TD_FR_S` knows, each key one its table holds, the ages and the window
  whole numbers, and the amounts in their ranges. `TD_FR_S` meets some of these only where a
  projection reaches them and some never: a blank `level_premium` derives a level, a window
  of half a year reads as none, and a `decreasing` shape projects a constant capital.

A point whose cover had ended by the valuation date,
`duration_mth ≥ 12 × (cover_end_age − issue_age)`, reads, but `proj_len()` refuses it,
naming the point: the end of cover is the product's rule, not the table's. So does a point
the contract does not write ([`product-spec.md`](product-spec.md)) [S3]: one issued below
18, `Projection.issue_age_min`, or above 65, `issue_age_max`; one whose cover runs past
attained age 75, `cover_end_age_max`; or one whose cover covers no month. `TD_FR_S` projects
an issue age of 70, and cover to 75 issued at 75 as an empty frame on which every check
holds. Each is a Reference, the contract a compiled model's caches will be sized from: a
frame of at most 57 years and the horizon, ages from 18 to 74 on the mortality table and the
card. A loop over the block meets such a row only when it reaches it, after projecting the
points before it, so `run_sec.py --block` asks every point for its frame before it projects
any, and stops before it prints anything.

`proj_len()` holds every Reference of `Projection` to its domain too, naming it:
`ptia_ratio`, `shock_lapse_beta`, `sel_lapse_lambda`, the three expense amounts and the two
commission rates finite and 0 or more; `suicide_year1_factor`, `acc_share` and
`sel_lapse_ref` from 0 to 1; `tech_rate` and `tariff_drift` above −1; `expense_infl` −1 or
more. NaN is outside every one: `TD_FR_S` reads several of them through a `min` or a `max`
that loses it.

The assumption tables are checked before a value of them is read, each in the `Data` cell
that gives its extent: `card_age_first` and `card_age_last` for the rate card, whose ages
must run without a gap or a repeat on each card, each rate above 0 and at most 1;
`mort_age_first` and `mort_age_last` for the mortality table, each rate from 0 to 1;
`lapse_last_year` for the lapse table and `schedule_last_year` for the benefit schedule,
policy years from 1 without a gap; and `freq_loading_count` for the payment modes, whose
instalments must divide the year. A key is read by its value, so an age written `58.0` is
58. Each refusal names the file, the column and its lines. A read past a table, an attained
age the card or the mortality table lacks, is refused by the one cell that reads it, naming
the point, where `TD_FR_S`'s lookup raised `KeyError`; past the lapse table's last year and
the schedule's, the last is read, as in `TD_FR_S`.

## The model points

No row of `model_point_table_sec.csv` is typed by hand. Every one is generated from
`TD_FR_S` and its table by `tests/fr_sec_support.py`, from the `TD_FR_SEC` entry in its
`SEC_SPECS`, and the tests regenerate it and compare, so an edit to a `TD_FR_S` row reaches
it or fails the suite. In the source repository, `python tools/gen_sec_points.py TD_FR_SEC`
writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 12 | twin | S points 1 to 12 | issued at `t = 0`: `TD_FR_S`'s worked example and its forms, modes, covers and options |
| 13 | derived | S point 1 at S month 54 | the anchor cell mid-year, the first policy year whose loading the selective lapsation would reach |
| 14 | derived | S point 2 at S month 60 | the `constante` point on its fifth anniversary, with the level it was struck at |
| 15 | derived | S point 4 at S month 30 | the monthly payer mid-year, six instalments of its year behind it and six to come |
| 16 | derived | S point 9 at S month 6 | inside its *délai d'attente*, six months waited and six to wait |
| 17 | derived | S point 8 at S month 90 | the quarterly payer mid-year, its PTIA cover closed |
| 18 | derived | S point 1 at S month 203 | in its last covered month: a one-row frame |
| 19 | future | S point 9, 13 months on | to be issued at `t = 13`, its window to be waited from there |
| 20 | derived, `tariff_drift` 0.02 | S point 1 at S month 66 | the anchor cell mid-year on a card re-rated five times, `1.02^5` |
| 21 | derived, `tariff_drift` 0.02 | S point 10 at S month 72 | the half-yearly payer on its sixth anniversary, whose re-rating is month 0's and not in its `1.02^5` |

A derived row's `policy_count` is the count `TD_FR_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection from
there: point 13 opens with 0.647394 policies, 33,28 % of the cohort lapsed, 31,25 % at the
anniversary its year's loading would be struck on, and the 2 715,00 € of its fifth policy
year. Its `policy_id` is the S row's with the month appended, `TD-000001-M54`, and a future
row's carries the months to issue, `TD-000009-F13`. Row `t` of a generated point is month
`t + source_mth` of its S point.

At the shipped drift of 0 no card has been re-rated, so points 20 and 21 are read from
`TD_FR_S` run at 2 %, which `source_refs` records. The shipped model projects them at the
shipped drift: a re-rating in the past and none assumed to come.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`TD_FR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and the survivors of month
  `t − 1` after it;
- `"BEF_DECR"`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `"BEF_LAPSE"`, after the month's deaths and PTIA claims, before its lapses;
- `"AFT_DECR"`, the end of the month, after its lapses, which is `"BEF_NB"` at `t + 1`
  exactly.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`"BEF_DECR"` count, which `"BEF_NB"` forms itself, as its own value at `t − 1` plus that
month's new business, exactly the sum `"BEF_DECR"` returns. So the chain of calls from month
`t` back to `t_entry()` is one cell a month, where `TD_FR_S`'s `pols_if` chain runs three.
On a model just read, at the contract's longest cover, 57 years from issue age 18, issued
now and 120 months on, a cold `net_cf` in the last month runs 10 to 13 cells deeper than one
a month, and each other chain, the count, the lapse ratio, the cohort's share and the
cotisations collected, 6 to 10.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB") = pols_death(t) + pols_ptia(t) + pols_lapse(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on
the left. The closure holds the exits since `t_entry()` and the count carried on to the
policies that entered the books: those in force at the valuation date, or those issued after
it. Both tolerances scale with `policy_count()`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < expiry_mth()`, and outside it, before issue
and from the end of cover on, every rate, factor, amount and flow is zero and every flag
false, and no table is read at a policy year or an attained age the policy does not have.
`TD_FR_S` raises in 24 of its monthly cells in the month cover ends, where age 75 is in
neither table, and a month before issue would be silently wrong in most: Python's remainder
makes policy month −12 an anniversary, and every month before issue is below the length of a
window. One quantity runs on, as in `TD_FR_S`: at `t = proj_len()`, `pols_if`, `"BEF_NB"`
and `"BEF_DECR"` hold the expiring cohort, the survivors whose cover runs out, 27,887 % of
the worked configuration's.

## Departures from TD_FR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a schedule at a policy month passed as `t` is a read at the policy year, and each
recursion opens at `t_entry()` from the opening state. Twenty-one cells are new, and no cell
of `TD_FR_S`'s is gone: the twin identity fails a cell of `TD_FR_S`'s this model lacks.

| Cells | `TD_FR_S` | `TD_FR_SEC` | Why |
|---|---|---|---|
| `duration_mth`, `duration`, `policy_year`, `age` | `t`, and `t // 12` | `duration_mth_init() + t`, and `duration_mth(t) // 12` | The policy clock, opened from the model point |
| `proj_len` | `12 × proj_len_y()`, from issue | `expiry_mth() − duration_mth_init()`, from the valuation date; raises past cover, outside the contract's bounds and under a Reference off its domain | The frame starts at the valuation date |
| `prem_rate`, `prem_tariff_pp`; `prem_rate_py`, `prem_tariff_pp_py`, new | the card at `age(t)`, times `(1 + drift)^duration(t)` | the card at the policy year's age, times `tariff_factor_init()` and one step of the drift for each anniversary from month 0 on | The re-ratings already given are history, and the equivalence asks by the year |
| `prem_pp`; `prem_pp_py`, new | the tariff cotisation, or the level, plus the fee | the same for every policy year struck in the frame; `prem_pp_init()` for the year entering month 0 and `prem_pp_prev_init()` for the one before; an earlier year raises | A renewal before the valuation date was struck on the card of its day |
| `prem_due` | `t % prem_cycle() == 0` | `duration_mth(t) % prem_cycle() == 0`, and false outside cover | The instalments fall by months since issue |
| `pols_tariff`, `tariff_prem_pv`, `prem_level_pp` | the rates at `t = 12 (y − 1)` and the cotisation at `t = 12 y` | `mort_rate_base_py(y − 1)`, `ptia_rate_base_py(y − 1)`, `prem_tariff_pp_py(y)` | A policy month is another month on the valuation clock |
| `mort_rate_base`, `ptia_rate_base`, `ptia_rate`, `lapse_rate_base`, `lapse_rate`, `benefit_factor`, `suicide_factor`, `in_waiting`, `commissions` | read at `age(t)`, `policy_year(t)` or `duration(t)`, unguarded | the same, on the policy clock, and 0, or false, outside cover before any table is read; a read past a table refused by name | No `TD_FR_S` frame has a month before issue |
| `sel_lapse_factor`; `lapse_cum_prev_anniv`, new | `lapse_cum(12 × duration(t))` | the ratio at month `t − duration_mth(t) % 12`, or `lapse_cum_prev_anniv_init()` where that is before the valuation date | The anniversary that opened the year may precede the frame |
| `lapse_cum`; `cohort_frac`, new | 0 at issue, then each month's lapses over the count issued | `lapse_cum_init()` at `t_entry()`, then `cohort_frac(t − 1)` times the month's lapse probability | The ratio carried in, and a share of the cohort issued, which no count moves |
| `shock_lapse_factor` | `prem_pp(t) / prem_pp(t − 12)` | `prem_pp_py` of the policy year over that of the one before; a multiplier past the largest float refused | A look-back of twelve months reaches before the valuation date |
| `decr_rate` | `min(q_d + q_p, 1.0)` | the sum, refused past 1 or not a number, naming the point, the month, the two rates and `ptia_ratio` | Below |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"` and `"BEF_LAPSE"`, three cells a month, from the column at issue | `"BEF_DECR"`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `pols_death`, `pols_ptia`, `pols_lapse` | the count times the rate | the same, and 0 outside cover before any rate is read | The expiring cohort is still counted at `t = proj_len()` |
| `prem_refund_pp` | the instalments since issue | `prem_refund_pp_init()` at `t_entry()`, then the instalments | The cotisations already collected are history |
| `inflation_factor` | `1.02^duration(t)`, from issue | `1.02^(t // 12)`, from the valuation date | Unit costs in the euros of the valuation date |
| `expenses` | acquisition on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `check_pols_roll_fwd_resid`, `check_decrement_closure_resid` | `pols_if(t + 1)`; the exits from issue, less `pols_if_init()` | `pols_if_at(t + 1, "BEF_NB")`; the exits from `t_entry()`, less `policy_count()` | The next month's new business is no part of month `t`'s movement, and the exits before the valuation date are counted nowhere on the point |
| `check_pols_roll_fwd`, `check_decrement_closure` | tolerance on `pols_if_init()` | tolerance on `policy_count()` | `pols_if_init()` is 0 on new business here |
| `result_cf_annual` | whole policy years from the first | the same from the year of `t_entry()`, its first row part of a year on a point valued mid-year | The months before issue belong to no policy year |
| `result_pols` | — | `pols_new_biz` added | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |
| `benefit_shape` | any code | `constant` alone, `Data` refusing another | `TD_FR_S` projects a constant capital whatever the code says |

Of the cash flows, the change of clock moves the maintenance expense alone, and `net_cf` and
`liability_cf` with it. Every other column of a point in force is `TD_FR_S`'s from its month
on, and every other column of point 19 `TD_FR_S`'s point 9 thirteen months on.

**The insured decrement is refused past 1, where `TD_FR_S` caps it.** The technical notes
require `q_d + q_p < 1`. `TD_FR_S` caps each rate at 1 and their sum again, so that inputs
which break the rule project every policy out through a claim, every check holding. Here
`decr_rate(t)` refuses the first month whose sum passes 1, or is not a number, naming the
point, the month, the two rates and `ptia_ratio`; a sum of exactly 1 is accepted, and claims
every policy in force. `proj_len()` cannot see it: the sum depends on the table and, under
the selective-lapsation loading, on the lapse path. As shipped the largest is 0.0159, the
death rate at 74, and while PTIA cover is on 0.0081, at 64.

The two rates' own caps are `TD_FR_S`'s, `min(q, 1.0)`, the bound second, so that a NaN
stays NaN and the sum refuses it, where `min(1.0, q)` would read it as certain death. The
death rate's still binds past the end of PTIA cover, where the sum is the death rate alone,
and a test holds the two models alike there. The lapse rate's keeps `TD_FR_S`'s order,
`min(1.0, …)`: it is no cap on mortality, and no NaN reaches it.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py temporaire_deces                  # in place, beside the model
python build_sec_cy.py temporaire_deces --out /tmp/td    # elsewhere, with the CSVs
```

## Tests

- **The twin identity**, in `tests/test_model_conventions_fr.py`: on points 1 to 12, every
  cell of `TD_FR_S`'s agrees at every argument `TD_FR_S` evaluates in its own sweep, to 1e-9
  relative with no absolute floor, but for `pols_if_init` and `model_point`, and
  `result_pols`, whose frame gains a column, which the spec names with its reason; a cell
  this model lacked would fail it. So `TD_FR_S`'s worked example, which
  `tests/test_temporaire_deces_fr.py` asserts, holds here with no number restated. The same
  suite holds the model to the conventions every `_SEC` model meets: every frame starts at
  `t = 0`, `pols_if` is the `"BEF_DECR"` count, new business enters once at its
  `policy_count`, nothing happens before issue, and the in-force columns are present.
- **The splice**, in `tests/test_temporaire_deces_fr_sec.py`: each `TD_FR_S` point restated
  in force at months 1, 3, 6, 11, 12, 13, 24, 30, 36, 47, 48, 49 and 54, about its renewal
  at age 60, the end of its PTIA cover and the opening of its final year, and in its last
  covered month, continues the S projection in every cell the two share but `proj_len`, and
  in its three reports, to 1e-9 relative with no absolute floor. Every switch that ships off
  is on in both models: the selective lapsation at 0.25, the premium shock at 1.5, the drift
  at 2 % and an accidental share of 0.12; inflation, the one input on the valuation clock,
  is 0 in both; and every point takes a benefit schedule that steps each year, the shipped
  one being flat. Four variants of S's points, in a copy of S's table that is never
  committed, reach what S's own cannot: a two-year window on a monthly payer, the
  `constante` form paid quarterly, a second rate card with an accidental capital inside the
  window, and a point that stands for two and a half policies. A core of 37 of the 330
  splice cases and 8 of the 31 future ones runs by default, and the full grid with
  `FRLIB_SEC_FULL=1`; a test asserts the core reaches every branch, opening-state column,
  kind of valuation month and side of every `min` and `max` the full grid reaches, and what
  each of the splice's tables and variants is there for. The comparison is held too: it
  sees an error of 1e-11 in a rate, which a floor of 1e-9 would pass, and every cell it
  leaves out departs from S's.
- **Future new business**: issued 1 and 12 months after the valuation date, each S point is
  the S projection moved on, with zeros before issue and no table read there, and so is each
  variant issued a month on, two points 13 months on and the `constante` one 25.
- **History**: each of the seven columns, and the level, is read on a state `TD_FR_S`
  reached under References that are no longer today's, beside the same row with today's
  value in that column alone, and month 0 opens with the column; and the product, written
  out month by month in the test alone, with every month before the valuation date at the
  assumptions of then and every month after it at today's, agrees with the model on points
  in force when each of the fifteen References and five tables that are assumptions is
  changed in turn, and when all are. With one set of assumptions throughout it is `TD_FR_S`.
- **How it computes**: on every row of the splice's grid, after its reports, its checks and
  every monthly cell at every month, no cell has been called at a negative month, none on
  the books read a month before `t_entry()`, none read a month later than `t + 1`, and none
  raised. On a fresh read of the committed model, `duration_mth(500)` evaluates
  `duration_mth` once, the policy clock being a closed form, and every point's reports and
  checks run under modelx's recursion limit lowered to 40, which a recursion backward over
  the frame would exceed. And each chain, called cold in the last month at the contract's
  longest cover, runs one cell a month back to `t_entry()` and at most 16 more.
- **Counts**: the roll-forward closes; `result_pols()` is S's report with `pols_new_biz`
  beside it; multiplying `policy_count` by 2.5, with every switch that ships off on,
  multiplies every flow and counted cell and moves no per-policy value, bit for bit; a point
  restated a month on, with what the model carries into its month 1, continues its own
  flows; and both checks, their tolerances scaled by the count, close on ten million
  policies.
- **Validation and regeneration**: each malformed row of the table, 95 cases, is refused
  naming its point, on an extract's labels too; the horizon is a Reference; a point past its
  cover or outside the contract's bounds is refused by `proj_len()`, each bound just past it
  and each moved past a committed point, and `run_sec.py --block` refuses such a point
  before printing anything; each Reference is refused at the nearest value outside its
  domain, and at NaN and the infinities, and accepted at its edge; a decrement past 1 is
  refused in its month, and one of exactly 1 accepted; each assumption table a reader cannot
  read, 46 cases, is refused naming its lines, and a read beyond a table naming the point;
  keys written as floats, their lines in any order, read as the shipped tables do, and modes
  of three and six instalments a year project `TD_FR_S`'s numbers; the edges of the
  interface are accepted; every state `TD_FR_S` reaches, as shipped, under the splice's
  switches, where every policy has lapsed and where none has claimed, is accepted in force,
  and as an extract holds it, its instalments billed to the cent; and the committed table is
  what `TD_FR_S` generates.
- **The product's own facts**: the two clocks on the shipped points; the committed rows
  continuing their S points, the two read under a drift among them; the renewal at the
  valuation date on today's card, and made twice on an extract written after it; the card
  beside its factor, and beside the card in force with a factor of 1; a cotisation struck
  before those a point carries, refused; each check failing where what it guards is broken,
  and no other with it; expense inflation on the valuation clock at the shipped
  2 %, which only this test sees; acquisition on new business alone and the two commission
  rates on the policy clock; the instalments, the window and the end of PTIA cover on a
  point valued inside its year; the two caps binding alike in both models; a NaN that
  reaches a cap; every guarded cell's value outside cover; the block; an extract without the
  generator's columns, labelled otherwise, projecting the same numbers; `run_sec.py`'s
  numbers, for a point and for the block, and its `--cython` stopping where no library is
  above it; what the source's computed cells may hold; the docstrings, read through docutils
  as the docs build reads them where docutils is installed; and the shared input tables.

```bash
python -m pytest tests/test_temporaire_deces_fr_sec.py -q
FRLIB_SEC_FULL=1 python -m pytest tests/test_temporaire_deces_fr_sec.py -q   # the full grid
python -m pytest tests/test_model_conventions_fr.py -q -k TD_FR_SEC
```

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[REG-R22]: #frlib-reg-r22
[REG-R23]: #frlib-reg-r23
[std]: #frlib-std
<!-- END generated citation links -->
