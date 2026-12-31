# In-Force Implementation Notes

**Status:** Draft, 2026-12-31. `PER_FR_SEC` is [`PER_FR_S`](model.md) taught to project from
a valuation date in any month. `PER_FR_S` runs plans in force already, but in whole years
since the first *versement*; this model takes a plan in any month of its plan year, one
opened at the valuation date, and one to be opened in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in `BasicTerm_SE`,
and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the model's next step
adds (FRLIB-SEC-PLAN.md V2). Until then it runs in modelx alone.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `PER_FR_S` on another time axis, and it reads `PER_FR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, as
> [`model.md`](model.md) sets out, and every rate is a **[std]** standardization. The
> *encadré* requires charge **maxima** to be disclosed and caps no level [REG-R30], no
> insurer publishes an annuity rate card, and the homologated TH 00-02 / TF 00-02 and
> TGH05 / TGF05 are cited and not redistributed [REG-R21] [REG-R22] [REG-R23]. Replace the
> shipped tables with a licensed basis before drawing any conclusion from the numbers.

## Run it

```bash
python products/per_assurance/run_sec.py          # point 1: the anchor cell, as in PER_FR_S
python products/per_assurance/run_sec.py 13       # point 13: the same plan, 83 months on
python products/per_assurance/run_sec.py --block  # every model point, summed by row
```

The first prints the first twelve rows of the point's cash flows, with the plan counts
behind them. They are `PER_FR_S`'s for its point 1, of which `run.py` prints months 0, 1 and
11. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/per_assurance/PER_FR_SEC")
model.Projection[13].result_cf()
```

`result_cf()`, `result_state()` and `result_settlement()` keep `PER_FR_S`'s columns, and so
do the two annual reports, whose rows are [their own subject](#the-two-annual-reports).
`result_pols()`, a row a month, is this model's own: the count and the new business in it,
the three exits in processing order and the survivors the horizon settles; then, per plan,
what each exit is paid and the management charge it has borne, which no cash flow shows.

`--block` projects every point and releases its ItemSpace once its frame is read, so the run
holds the cells of one point at a time. Deleting it, `del model.Projection[13]`, is not
enough: an ItemSpace sits in reference cycles, which only Python's cyclic collector frees,
so the runner collects after each release. It freezes everything alive (`gc.freeze()`) once
the model and its tables are read, and again once it has asked every point for its frame, so
that each collection scans only what the block has made since. It keeps the block's sum as
it goes, compensated as pandas sums a `groupby`, so that the block is, bit for bit, the
frames concatenated and summed by `t`. `av_pp` is left out of it: it is the account of one
plan, which no count weights.

The runner already takes `--cython`, which runs the compiled model in place of modelx,
building it first with the library's `build_sec_cy.py`, at the library's root, and
`--build DIR`, which runs a build made elsewhere. The model compiles from its next step on,
which brings the build's `sample_sec.py` and `spec_sec.py`; until then a build stops, saying
why. A product directory taken out of its library has no build tool above it, and there
`--cython` stops before building, saying so.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the plan, and the frame runs
  `t = 0 … proj_len() − 1`, where
  `proj_len() = 12 × (retirement_age() − age_at_entry()) − duration_mth_init()` counts the
  months to the plan anniversary at which the holder reaches the declared age.
- **`duration_mth(t)`, the plan's clock**, counts the months since the first *versement* at
  time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. `duration(t) = duration_mth(t) // 12` is the completed years,
  `plan_year(t) = duration(t) + 1` the key of the exit table, `age(t) = age_at_entry() +
  duration(t)` that of the mortality table, and `years_to_horizon(t) = retirement_age() −
  age(t)` that of the glide path. `BasicTerm_SE` reaches the same months by adding one at a
  time, a recursion as long as the frame; the closed form needs no such chain of calls.

Point 13 is the anchor cell 107 months in: at `t = 0` it is in the last month of its ninth
plan year, at attained age 58, 0.805940 of it in force, and its frame has 61 rows,
`PER_FR_S`'s rows 83 to 143 of point 1. The year's charge is month 0's; the *versement* and
the step of the euro share from 20 % to 50 % are month 1's. Point 25 is a plan to be opened
15 months after the valuation date: `duration_mth(0) = −15`, it is on the books from
`t_entry() = 15`, rows 0 to 14 are zeros, and its frame has 243 rows.

| Read on the plan's clock | Read on the valuation clock |
|---|---|
| the month a plan year opens, `duration_mth(t) % 12 == 0`: the *versement*, the rebalancing and its arbitrage charge | the credit: the two returns are flat annual rates **[std]**, earned a month at a time by every point alike |
| the month it closes, `% 12 == 11`: the management charge, and the plan's liquidation in the last | expense inflation, `inflation_factor(t) = 1.018^(t / 12)` |
| the months an exit's charge runs for, `duration_mth(t) % 12 + 1` | the projection years `result_cf_annual()` sums, `t // 12` |
| the plan year, and with it the *déblocage* and transfer rates and the five years of the transfer indemnity, plan months 0 to 59 | |
| the attained age, and with it mortality, the years to the horizon, the glide path and the cessation of the *garantie plancher* | |

**No point of `PER_FR_S` tells the two apart.** Each is a whole number of years old at its
valuation date, so its plan years and its projection years turn together, and a formula left
on `t` gives every one of its numbers. Only a plan valued between two anniversaries shows
it, as each of points 13 to 24 is.

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
frames = [model.Projection[p].result_cf() for p in model.Data.model_point_table().index]
block = pd.concat(frames).groupby(level="t").sum()
```

**Expense inflation runs from the valuation date** (USLIB-SEC-PLAN.md D7), as `PER_FR_S`'s
does from its own, so the EUR 30 a plan a year is in the euros of the valuation date for
every point alike. With inflation at 0 in both, a plan restated in force agrees with
`PER_FR_S` in every number.

On a plan opened at `t = 0` the two clocks coincide, and on one valued on an anniversary
they turn together: on all twelve of `PER_FR_S`'s points the model computes what `PER_FR_S`
computes, bit for bit, but for `pols_if_init()`, now the count already in force at the
valuation date, 0 for new business; `duration_mth(t)`, which `PER_FR_S` counts from its own
valuation date; and `model_point()`, a row of another table.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `PER_FR_S`'s columns, six
of them renamed or replaced: `policy_count` and `duration_mth` under
`basiclife/BasicTerm_SE`'s names, the age at adhesion, and the three opening amounts, each
named for the cell it opens with `_init` added. The three are measured at one instant
(USLIB-SEC-PLAN.md D6): the start of month 0, **before any month-0 event**, so before the
rebalancing and the *versement* of a plan year that opens then, and after the charge of one
that closed the month before.

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | plans, not necessarily whole | the plans in force at the valuation date, for a point already in force; the plans opened, for one opened at or after it |
| `duration_mth` | whole months | the months since the first *versement* at the valuation date: positive in force; 0 for a plan opened at the valuation date; `−k` for one to be opened `k` months later, `k` at most `Data.future_horizon_mth`, 120 as shipped |
| `age_at_entry` | whole years | the holder's age when the plan's years started, so that `age_at_entry + duration_mth // 12` is the attained age |
| `av_euro_pp_init`, `av_uc_pp_init` | EUR a plan | the balance of each support, gross of the management charge run up since the last plan anniversary; on a plan not yet in force, the money it is opened with |
| `death_floor_pp_init` | EUR a plan | the *garantie plancher* base: every *versement* since the first, net of its loading, and every transfer received, less every benefit already paid; no charge comes off it [S1]; on a plan not yet in force, what the guarantee counts of the money it is opened with, all of it as shipped |

| `PER_FR_S` | `PER_FR_SEC` | Why |
|---|---|---|
| `pols_if_init` | `policy_count` | the count, under BasicTerm_SE's name. `pols_if_init()` now means the count in force at the valuation date, 0 for a point opened at or after it |
| `duration_ifo`, whole years | `duration_mth` | a plan may be valued in any month of its plan year |
| `age`, at the valuation date | `age_at_entry` | the age steps on the plan's anniversaries, whichever month the plan is valued in |
| `av_euro_init`, `av_uc_init`, `death_floor_init` | `av_euro_pp_init`, `av_uc_pp_init`, `death_floor_pp_init` | the same three amounts, a plan |

`retirement_age` is the age declared **now**, and `premium` the *versement* of the plan
years to come: the one of the year under way is paid already, and in the balances.

The model reads every column of `model_point_table_sec.csv` but three, `row_kind`,
`source_policy_id` and `source_mth`, which record where the generator took each shipped row
from (below): no cell or check reads them, and an in-force extract need not carry them.
`run_sec.py`'s report on a point reads them where the table has `row_kind`, to name the row
of `PER_FR_S`'s table and the month it was taken at, and leaves that out where the table has
none. A table with `row_kind` but without one of the other two meets `KeyError` there.

Two more are read by a label alone, `policy_id` and `deduction_elected`: `Data` does not ask
for them, as `PER_FR_S`'s does not, so a table without them projects every point, and only
the label of its name raises, `KeyError`. `run_sec.py` prints each point under its
`policy_id`, as `PER_FR_S`'s `run.py` does, and stops at `KeyError` on a table without it.
The deduction changes what the holder keeps and not what the insurer pays.

### Why each is carried

A plan valued between two anniversaries can be put to `PER_FR_S` only as though it stood on
one of them, and neither gives its flows. The undiscounted sums over the frame of point 13,
the anchor cell 107 months in, with the balances and the base it holds:

| | Months | *Versements*, EUR | Net outgo, EUR |
|---|---|---|---|
| `PER_FR_SEC` | 61 | 11,339.50 | 43,711.05 |
| `PER_FR_S`, as on its last anniversary, at 58 and 8 years in | 72 | 13,437.69 | 45,757.76 |
| `PER_FR_S`, as on its next, at 59 and 9 years in | 60 | 11,369.02 | 43,864.38 |

The second pays a sixth *versement* and settles eleven months late. The third loses the
ninth year's charge, EUR 323.46 a plan, which falls in the month it leaves out, and takes
the *versement* and the step of the glide path a month early.

The two balances and the base are history: what was paid in, and in the balances what was
switched, credited and charged, read from the point and never rebuilt from a Reference or a
table, which is an assumption from the valuation date on (FRLIB-SEC-PLAN.md H3, K14).

| What may have changed before the valuation date | The anchor cell 107 months in, for EUR 9,102.02 on the euro support, EUR 36,930.38 on units and a base of EUR 36,475.00 |
|---|---|
| the entry loading | at a `load_rate` of 0.045 since month 24, EUR 9,004.35, EUR 36,534.11 and EUR 36,055.00 |
| the management charges | at a `charge_euro` and a `charge_uc` of 0.012, EUR 8,897.46, EUR 36,100.42 and EUR 36,475.00 |
| the arbitrage charge | at an `arb_rate` of 0.01, EUR 9,093.46, EUR 36,894.91 and EUR 36,475.00 |
| the returns | at a `return_euro` and a `return_uc` of 0.02, EUR 7,981.64, EUR 31,926.55 and EUR 36,475.00 |

The base says it plainest. No charge and no return is in it, but it is a **sum** of
*versements*, each net of the loading of its own year, less what has been released, and no
Reference of today gives it back: `PER_FR_S` restarted at today's loading would open the
plan on another floor. It moves no cash flow until the floor bites, and no check sees it:
`check_floor_identity()` closes on any opening base. On point 13 nothing but the base itself
would show the difference, `death_floor_pp` of `result_state()`, `result_state_annual()` and
`result_settlement()`.

**Nothing else is carried, because nothing else is read.** The glide path, the exit and
mortality rates and the conversion factor are read at the month they apply to. The transfer
indemnity reads the plan's months. The euro support is credited at the asset return, with no
*participation aux bénéfices* held back **[std]**, so its balance is all of its state. And
the charge run up since the last anniversary needs no column, because the balances are gross
of it.

### What an extract writes, and at which instant

**The balances are what an exit on the valuation date would be struck on, before the year's
management charge.** The euro support includes the return run up since it was last credited,
at the rate the contract would credit an exit that day.

**They are gross of the charge for the plan months since the last anniversary, and net of it
for every month before.** The model levies the year's charge whole at the plan's
anniversary, and an exit bears it to date for each plan month gone by, those before the
valuation date among them. The contracts levy on the calendar, each its own way, so an
extract **adds back what has been taken for the plan months since the last anniversary, and
takes off what has run up for the months before it and not yet been taken**. It does so
support by support, and leaves the base as it is, since no charge is in it. For a plan
opened on a 1 September and valued on 1 November of a later year, whose contract levies at
31 December [S3], that is eight twelfths of the calendar year's charge taken off, January's
to August's, and nothing added back. For a plan whose anniversary is 1 January, valued
during the year, nothing has run up before the anniversary:

| The contract levies | On the extract date its records are | So the extract |
|---|---|---|
| at the end of every month, on both supports [S1] | net of the months gone by | adds back what each support has borne since 1 January |
| by the calendar quarter on units, and at 31 December, *pro rata temporis*, on the euro fund [S2] | net of the quarters gone by on units, gross on the euro fund | adds back the units' charges |
| daily, taken by the month on units and by the year on the euro fund [S7] | net of the months gone by on units; on the euro fund gross, or net of what has run up, as the statement is drawn | adds back the units' charges, and on the euro fund whatever the statement has deducted |
| at 31 December on both [S3] | gross | writes them as they stand |

Point 19, five months into its plan year, holds EUR 64,056.01, of which five months' charge
is EUR 186.83. Entered net of it, the plan would bear those five months twice: the
anniversary takes the whole year's from what is left, and an exit before it the months to
date. What is added back is short of the gross balance by the return the charges would have
earned since, less than 0.02 % of it by the eleventh month.

- **A plan valued in its anniversary month** enters the charge of the year that month closes
  as still to come: it is month 0's own event. One valued the month after enters its
  balances net of the whole year, and before the rebalancing and the *versement* that open
  the next.
- **The base is no amount paid**, so nothing bounds it. A release from a balance that has
  grown can pass the *versements* it came from and take it to 0 and below, which is
  accepted. So is one above the balances on a plan with no loss behind it: the charges come
  off the balances and not off it, and a transfer may bear one on its way in [S2] that the
  guarantee does not take off. It may be left blank where no claim reads it, on a plan
  without the cover or whose holder is past the age it ceases at; it is then 0 at the
  valuation date, and `result_state()` shows what has been added since.
- **A plan that has released a part of its savings.** A *déblocage* may be partial
  [R5 D. 224-4](#frlib-per_assurance-r5), and the guarantee is less by what was paid [S1]
  [S7]: the extract takes it off the base, as it has left the balances. The model itself
  releases a plan whole.
- **A plan that has received a transfer** enters it in the base like a *versement*, net of
  what it bore on the way in **[std]**, or in full where the guarantee does not take that
  off. `duration_mth` counts from the opening of this plan, not of the one the money came
  from: the five years of the transfer indemnity run from the first *versement* into the
  plan [R3 L. 224-6](#frlib-per_assurance-r3).
- **A plan paid into during the year.** The model has the year's *versement* fall whole on
  the anniversary **[std]**. What a holder who pays by the month has paid is in the balances
  and the base; what is still to come of the plan year under way is outside the projection,
  whose next *versement* falls at the next anniversary.
- **A plan rolled forward.** Where the holder has passed the age first declared and has not
  asked for the plan, one contract puts the date back a year at a time, past 80 too [S1].
  Its `retirement_age` is the age at the end of the year under way.
- **Two tables of annuity.** The model converts every plan at the one table its file holds
  **[std]**. One contract converts the *versements* deducted from income, and the money a
  plan was opened with, at the table in force the day it was opened, and everything else at
  the one in force at the liquidation [S1]. Plans written on such terms are run in a model
  whose `Data.annuity_factor_file` names their table, and a plan that holds both kinds of
  money is a row in each.
- **Two compartments are two rows** of one `duration_mth`, one age, one horizon and one
  profile: `compartment` selects the exit rates and forces the annuity on compartment 3, and
  a balance is of a support, not of a compartment. The rows' flows add to the plan's, but
  for what is not a sum: the larger of the account and the floor on a death, and the floor's
  cap; the size of a switch, where the two rows rebalance in opposite senses; the
  *quittance* the commutation tests, each row on its own; and the count, which has the plan
  twice in a block, and the maintenance load, which each row bears.
- **A plan whose holder chooses the allocation**, or on a profile the grid lacks, is outside
  the model, as it is outside `PER_FR_S`.

### What `Data` refuses

`Data` checks each table as it reads it, over all its rows at once. The first rule that
fails raises `ValueError`, naming the missing column, or every point or every line that
fails it.

**The model point table.**

- Every column a formula or a rule reads is present, the two a label alone reads apart
  (above), `point_id` first. Each `point_id` is a whole number, and none appears twice.
- `policy_count` is a number, 0 or more. `duration_mth` is a whole number of months, and
  −120 or more, `Data.future_horizon_mth` as shipped, which set to 0 refuses future business
  altogether.
- `sex`, `compartment`, `exit_form` and `mort_basis` are each one of their codes;
  `death_floor_flag` is true or false, where `PER_FR_S` reads a blank as a cover;
  `allocation_profile` is a profile of the glide path, `compartment` one the exit table
  rates, and `sex` one the mortality table does where it is read.
- `age_at_entry`, `retirement_age` and `capital_instalments` are whole numbers, where
  `PER_FR_S` reads a year and a half as one.
- `exit_form` is `annuity` in compartment 3 [R3 L. 224-5](#frlib-per_assurance-r3);
  `annuity_share` is between 0 and 1 where the exit is `mixed`, and elsewhere what the form
  says, or blank; `capital_instalments` is 1 but for a staged capital.
- `retirement_age` is an age `annuity_factor.csv` rates for the sex, 55 to 80 as shipped,
  where a share of the plan is converted. A plan paid wholly in capital may retire at any
  age, and a conversion past 80 takes a table that rates it.
- `premium` and the two balances are numbers, 0 or more: `PER_FR_S` projects the anchor cell
  on a balance of −100 with every check true. The base is finite, or blank.
- `mort_rate_flat` is from 0 to 1 where `mort_basis` is `flat`, and may be blank elsewhere.

**The assumption tables** are checked before a value of them is read. The glide path and the
exit table hold, for each profile and each compartment, the years from 1 without a gap or a
repeat; the mortality table the ages of each sex from its first to its last, and the factors
any ages, none twice. A key is read by its value, so an age written `55.0` is 55. Each share
and each rate is a number from 0 to 1, and each factor finite and above 0. Each refusal
names the file, the column and its lines, whether or not a point reads them. That a year's
two shares come to 1 is `check_glide_path_closes()`'s to say, as in `PER_FR_S`.

### What `proj_len()` refuses

Whether a plan still has a month, and whether the tables rate the ages it runs through, are
rules of the projection and not of the table, so the frame applies them, naming the point,
before any formula reads it, and every report and every check asks for the frame first. A
loop over the block meets a refused row only when it reaches it, so `run_sec.py --block`
asks every point for its frame first, and stops before it projects or prints anything.

- **A plan opened from the valuation date on** below `issue_age_min`, 18, the least age the
  law opens a plan at [R4 L. 224-28](#frlib-per_assurance-r4), or for a declared age above
  `retirement_age_max`, 80, the latest the anchor contract takes [S1].
- A plan with no month left, `duration_mth` at or past its horizon: one rolled forward is
  entered with the age it now runs to.
- A plan of more than `proj_len_max`, 744, months to its horizon, those from 18 to 80, from
  which a compiled model's caches will be sized. A Reference may raise it here.
- On the mortality table, a plan that reads it at an age it does not rate, from the attained
  age on the day the plan comes onto the books to the last before the horizon, 18 to 120 as
  shipped.
- A base left blank where the *garantie plancher* is in force.
- A Reference off its domain, NaN and both infinities outside every one, on every point,
  naming it:

| Reference | Domain | Off it |
|---|---|---|
| the three bounds above | a whole number below `2**53`, 0 or more, the months 1 or more | a NaN bound refuses nothing |
| `load_rate`, `charge_euro`, `charge_uc`, `arb_rate`, `arrear_charge_rate`, `transfer_indemnity` | from 0 to 1 | a charge that pays, or takes more than there is: past an `arb_rate` of 1, the support a switch arrives at could not bear what the other lacks of its charge |
| `return_euro`, `return_uc`, `inflation_rate` | finite, −1 or more | a root of a negative number |
| `mort_be_factor` | finite, 0 or more | a negative rate |
| `death_floor_cap`, `commute_threshold_mth`, `expense_maint` | finite, 0 or more | a NaN cap caps nothing |
| `omega_age`, `transfer_indemnity_years`, `floor_cease_age` | a whole number below `2**53`, 0 or more | half a year more changes nothing, without a word |
| `payment_mths` | the same, 1 or more | a division by zero |
| `roll_fwd_tol` | finite, 0 or more | at an infinity `PER_FR_S`'s check passes anything |

**No plan in force is refused for the age it was opened at.** The two ages bind the plans to
be opened alone. The law itself speaks of holders under 18, who may pay in nothing of their
own [R3 L. 224-2](#frlib-per_assurance-r3) and may ask for their savings
[R3 L. 224-4](#frlib-per_assurance-r3), so plans opened for a minor are in force, and one is
projected from the attained age it has. So are a plan paid in capital at 50, one rolled
forward past 80 and paid in capital, a compartment 3 plan its employer still pays into, and
one with no money and no *versement*.

### Plans that exist and are refused

A table or a Reference lifts each of these refusals but the last, which costs nothing:

| The plan | Why it is refused | What lifts it |
|---|---|---|
| opened from the valuation date on, for a declared age past 80 | 80 is the latest the anchor contract takes [S1] | a `retirement_age_max` raised |
| of a holder still under 18, on the mortality table | the shipped table starts at 18 | a `mort_table.csv` that starts earlier, or a level rate |
| more than 744 months from its horizon: that of a child of 3 whose declared age is 67 is 768 from it | a compiled model's caches will be sized from `proj_len_max` | a `proj_len_max` raised |
| with a share converted to an annuity past 80, or before 55 | the shipped factors run from 55 to 80 | an `annuity_factor.csv` that rates the age |
| paid as a capital in instalments beside an annuity, which [S2] offers | `capital_instalments` is 1 but for a staged capital, as in `PER_FR_S` | nothing: the extract writes 1. Nothing is lost, since the instalments fall after the horizon and move no cash flow; `capital_instalment_pp()` is then the whole capital leg |

## The model points

No row of the file is typed by hand. Every one is generated from `PER_FR_S` and its table by
`tests/fr_sec_support.py`, from the `PER_FR_SEC` entry in its `SEC_SPECS`, and the tests
regenerate it and compare, so an edit to a row of `PER_FR_S`'s reaches it or fails the
suite. In the source repository, `python tools/gen_sec_points.py PER_FR_SEC` writes it.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1, 2, 4 to 10 | twin | S points 1, 2, 4 to 10 | in force 1 to 12 whole years |
| 3, 11, 12 | twin | S points 3, 11, 12 | opened at `t = 0`, on money transferred in |
| 13 | derived | S point 1 at S month 83 | the anchor cell in its 108th month, whose charge is month 0's, the step of its euro share from 20 % to 50 % month 1's |
| 14 | derived | S point 1 at S month 85 | the same a month after that step |
| 15 | derived | S point 2 at S month 50 | the compartment 3 plan, on two supports, no *versement* |
| 16 | derived | S point 3 at S month 5 | the prudent plan in its first year |
| 17 | derived | S point 4 at S month 47 | the *dynamique* plan in its 60th month, the last whose transfers bear the 1 % |
| 18 | derived | S point 4 at S month 49 | the same past it |
| 19 | derived | S point 6 at S month 125 | an annuity that is not commuted, in the last band of the glide path |
| 20 | derived | S point 7 at S month 43 | a single capital, five months from its horizon, with no rebalancing to come |
| 21 | derived | S point 9 at S month 35 | the holder who retires at 70, in the last month his floor covers |
| 22 | derived | S point 9 at S month 37 | the same past it |
| 23 | derived | S point 10 at S month 25 | a base above the balance, whose floor bites for five months, in the last by the charge a closing plan bears alone |
| 24 | derived | S point 11 at S month 100 | the compartment 2 plan, with no floor and no *versement* |
| 25 | future | S point 3, 15 months on | to be opened at `t = 15`, on the same money |

A derived row's `policy_count` is the count `PER_FR_S` carries into that month, its
`pols_if(d)`, and its three amounts what S carries there, `av_euro_pp_at(d, "BEF_REBAL")`,
`av_uc_pp_at(d, "BEF_REBAL")` and `death_floor_pp_at(d, "BEF_REBAL")`. So the row continues
the S projection from there. Its `policy_id` is the S row's with the month appended,
`PER-000001-M83`, and a future row's carries the months to its opening, `PER-000003-F15`.
Row `t` of a generated point is month `t + source_mth` of its S point.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the month the plan
is opened, the one with `duration_mth(t) = 0`, and 0 in every other. `pols_if(t)`, the
weight of row `t`, is the count before the month's decrements. `pols_if_at(t, timing)` keeps
`PER_FR_S`'s four timings and adds `basiclife/BasicTerm_SE`'s `"BEF_NB"`:

- `"BEF_NB"`, the count carried in from month `t − 1`, before month `t`'s new business;
- `"BEF_DECR"`, the count before month `t`'s decrements, `pols_if(t)`;
- `"BEF_RELEASE"`, `"BEF_TRANSFER"` and `"AFT_DECR"`, the count after the deaths, after the
  releases too, and after the transfers out.

Any other timing raises. The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, "BEF_NB")
    = pols_death(t) + pols_release(t) + pols_transfer(t) + pols_maturity(t)
```

at every `t` of every frame, `pols_maturity(t)` being the survivors the last month settles.

`is_active(t)` says whether month `t` is on the books, `t_entry() ≤ t < proj_len()`. Outside
them every rate, amount, count and flow is 0, no table is read, and no plan year or age is
asked for that the plan does not have. Without it a plan opened at `t = 15` would take a
*versement* at `t = 3`, since Python's remainder makes plan month −12 the opening of a year.

**The money a plan is opened with** is no *versement*: it bears no loading, it is in no
premium, and it is rebalanced onto the year's target in the month it enters, as `PER_FR_S`
has it on points 3, 11 and 12. On a plan to be opened, no report shows it before that month.

**Each balance runs one cell a month.** `PER_FR_S` reaches a support's balance through its
four timings, five cells a month, and the count through four. Here a month of `av_euro_pp`,
`av_uc_pp`, `death_floor_pp` and the count is formed from its own value the month before,
its operations in the same order, so the numbers are `PER_FR_S`'s, bit for bit, on each of
its twelve points; the two supports meet at the rebalancing. `av_euro_pp_at` and
`av_uc_pp_at` still answer at every timing, and `check_av_roll_fwd()` holds the two forms to
each other. On a model just read, a cold `net_cf(143)` of point 1 runs 158 cells deep,
`PER_FR_S`'s 752; on the longest frame, 744 months, no cell's chain is longer than 758.

## The charge on a plan that closes during its year

A plan a death, a *déblocage* or a transfer closes before its anniversary bears the year's
management charge to date, `mgmt_charge_exit_pp(t)`: `k / 12` of what the year's charge
would be on the month's balances, `k = duration_mth(t) % 12 + 1`, and 0 in the anniversary
month, which bears the whole ([`model.md`](model.md)). `k` is counted on the plan's clock,
so an exit from a plan valued in the course of its year bears the months before the
valuation date too, which is why the balances are gross of them: point 14, valued in the
second month of its plan year, pays an exit in month 0 net of two twelfths, EUR 57.29. Read
on `t` it would be one. The charge comes off the account and not off what the *garantie
plancher* guarantees, so a death the floor pays bears none of it.

## The two annual reports

They answer two questions, and off the anniversary their rows are not the same years.

**`result_cf_annual()` sums projection years**, `t // 12`, from the valuation date, so its
rows are the same twelve months for every point and sum over a block. On a plan valued on
its anniversary a row is a plan year. On any other it holds the end of one and the start of
the next, `pols_if` the count of its first month and `av_pp` the balance of its last, and
the last row is short: six rows for the 61 months of point 13, the last of one month. In the
year a plan is opened `pols_if` is 0 where that is not its first month: point 25's first row
is all zeros, and its second has 0 plans, EUR 2,400.00 of *versement* and nine months of
flows.

**`result_state_annual()` reads plan years**, the technical notes' own table: the target,
the *versement* and the switch of the month a plan year opens, the balances, the base and
the count of the month it closes. It has a row for each plan year that **starts on the
frame**, `proj_years()` of them, `t_year` counting from the first. The year under way at the
valuation date has none: it was opened, rebalanced and paid into before `t = 0`, and its
last months are in `result_state()` alone. So a plan in its last eleven months, points 20
and 22, has a report of no rows; and a plan yet to be opened none for the months before.

## Departures from PER_FR_S

Of `PER_FR_S`'s 99 cells 37 have a formula of their own here, and 57 are its text. Five are
gone, `age_init()`, `av_euro_init()`, `av_uc_init()`, `death_floor_init()` and
`duration_ifo()`, whose columns were renamed or replaced, and eleven are new.

| Cells | `PER_FR_S` | `PER_FR_SEC` | Why |
|---|---|---|---|
| `duration_mth`, `duration`, `age`; `duration_mth_init`, `age_at_entry`, new | `t`; `duration_ifo + t // 12`; `age_init + t // 12` | `duration_mth_init() + t`; `duration_mth(t) // 12`; `age_at_entry() + duration(t)` | The plan's clock; `plan_year` follows it |
| `proj_len`, `proj_years` | `12 × proj_years()`; the years to the horizon | `12 × (retirement_age() − age_at_entry()) − duration_mth_init()`, once the point and every Reference are in their domains; the plan years that start on the frame | The frame starts at the valuation date, in any month |
| `t_entry`, `is_active`, new | — | the first month on the books, and whether one is | A plan may be opened after the valuation date |
| `years_to_horizon` | `max(0, proj_years() − t // 12)` | `retirement_age() − age(t)`, and 0 off the books | The glide path steps on the plan's anniversaries |
| `is_plan_boy`, `is_anniv` | `t % 12` | `duration_mth(t) % 12`, and False off the books | The plan year opens and closes on its own clock |
| `premium_pp` | the frame tested on `t` | on `is_plan_boy(t)` alone, which is False off the books | The books start at `t_entry()` |
| `alloc_euro`, `alloc_uc`, `mort_rate`, `early_release_rate`, `transfer_out_rate`, `transfer_indemnity_rate`, `floor_in_force` | at every `t` | the same, and 0 or False off the books, before a table or an age is read; and `mort_rate`'s age made an `int` where the omega age bounds it | No age and no plan year before the plan is opened |
| `av_euro_pp_at`, `av_uc_pp_at`; `av_euro_pp_init`, `av_uc_pp_init`, new | the opening balance at `t <= 0`; the balance at the month's end | the same at `t_entry()`, and 0 off the books; the month's end read from `av_euro_pp` and `av_uc_pp` | The opening state, one cell a month |
| `av_euro_pp`, `av_uc_pp` | the last of the four timings | the month formed from its own value the month before, in `PER_FR_S`'s order | One cell a month, where the four timings run five |
| `death_floor_pp_at`, `death_floor_pp`; `death_floor_pp_init`, new | the month formed in the first, which the second reads | in the second, from its own value the month before, which the first reads; the opening base at `t_entry()`, and 0 off the books | The same |
| `mgmt_charge_exit_pp` | the months counted on `t` | on `duration_mth(t)`, and 0 off the books | The months before the valuation date are borne too |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column | `policy_count()` in force, 0 for any other | New business joins the count in the month it is opened |
| `pols_if`, `pols_if_at` | `pols_if(t)` is `"AFT_DECR"` a month before | `"BEF_DECR"`, `"BEF_NB"` plus the new business; `"BEF_NB"` one cell a month, and 0 at `proj_len()` | Next month's new business is not this month's survivors, and those the horizon settled are carried nowhere |
| `annuity_factor`, `rente_gross_pp` | the factor asked of every plan | 0 where the table does not rate the age, and no annuity where nothing is converted | A plan paid wholly in capital needs no factor, at any age |
| `check_pols_roll_fwd_resid` | on the month's own `"AFT_DECR"` | on that, and from it on `pols_maturity(t)` and `pols_if_at(t + 1, "BEF_NB")` | The count is carried in one step, which nothing else would hold to the month's exits; and the horizon's survivors settle |
| `check_pols_roll_fwd` | tolerance on `pols_if_init()` | on `policy_count()`, struck in double however `roll_fwd_tol` is given, the frame asked for first, and none where that tolerance is infinite; and the whole of `policy_count()` on the books in the plan's first month | `pols_if_init()` is 0 on new business here; and `check_horizon` no longer asks for a survivor, so a plan opened with nobody is caught here |
| `check_av_roll_fwd`, `check_floor_identity`, `check_euro_share_min`, `check_commutation_identity`; `rounding_pp`, new | 1e-8 of a euro | 1e-12 of the largest amount, 1e-8 at the least, and none where that is infinite, met as a double; and that the whole of what is converted is handed over where an annuity is paid, and none of it where it is commuted | Rounding alone passes 1e-8 on a large plan, and an infinite tolerance passes anything; and `PER_FR_S`'s check passes a capital commuted and handed over too, paid twice |
| `check_horizon` | somebody settles in the last month, and nobody before | every survivor of the last month settles, however many, nobody before, and nobody is in force after | A mortality of 1 leaves nobody to settle |
| `result_cf_annual` | `duration_mth(t) // 12`, which there is `t // 12` | `t // 12` | The projection year, whatever plan years it holds parts of |
| `result_state_annual` | `12 y` and `12 y + 11` | the first month that opens a plan year, and twelve on from there | The plan year is not the projection year |
| `result_pols`, new | — | the counts and movements by month, and what an exit is paid | After `basiclife/BasicTerm_SE`'s `result_pols()` |

**The caps are `PER_FR_S`'s, value first**: `min(q, 1.0)` on mortality, on a death the
account first and the floor second, and on a switch the balance its charge leaves first and
0 second. None binds as shipped but the floor itself, on point 10 and the row made from it,
and a NaN stays one through each.

**An infinite tolerance passes nothing**, in numpy's single precision as in double. A
Reference given as `numpy.float32` computes what it touches in single precision, whose
largest number is 3.4e38, and beside such a number numpy casts a bound written as the
largest double to an infinity, which an infinite one is not past. So each of the five checks
that scale meets its tolerance as a double, `float()` of it, and is False where a base, an
account or a converted capital passes 3.4e38 there, on a plan whose numbers in double are
ordinary ones.

**What this model refuses, and `PER_FR_S` projects.** Beside the balance below 0, the blank
cover and the year and a half, all above, a charge of more than the whole: a `load_rate` of
2.5, for 2.5 %, is there a *versement* that takes money out of the plan, and no check sees
it before the account itself is below 0. A charge of 1 % or less written in per cent is
refused by neither model, since 0.7 is a share like any other: a `charge_euro` of 0.7 takes
70 % of the balance a year, and no check sees it. Nor is a `return_uc` of 5, a return of
500 %.

**What is left to the compiled step.** An amount past the largest float is an infinity here,
or Python's `OverflowError` where a power makes it: `inflation_factor` at rates near the
edge of its domain, over the longest frames, as in `PER_FR_S`. The next step, whose engine
would carry the infinity in silence, decides what to refuse.

## Tests

- **The twin identity.** `tests/test_model_conventions_fr.py` holds the three twins opened
  at the valuation date to `PER_FR_S` in every cell at every argument its own sweep
  evaluates, to 1e-9 relative. `tests/test_per_assurance_fr_sec.py` holds all twelve, bit
  for bit. So `PER_FR_S`'s worked example, which `tests/test_per_assurance_fr.py` asserts,
  holds here with no number restated.
- **The splice**, in the same module, as are the rest: each point of `PER_FR_S` restated in
  force at the months where a plan year closes and opens, the glide path steps, the transfer
  indemnity ends, the floor ceases or last bites, and the last *versement* falls, and at the
  frame's last two, continues the S projection in every cell and in S's two monthly reports.
  A core of the cases runs by default, and with `FRLIB_SEC_FULL=1` every case and every
  month of every point; a test asserts that the core reaches every branch, opening column
  and side of every `min` and `max` the full grid does. Inflation is 0 in both models, the
  two charges, the loading and the indemnity are parted, and the glide path and the exit
  table step every year, the exit table by compartment too. Nine variants of S's points, in
  a copy of S's table that is never committed, reach what S's own cannot.
- **The clocks**: each of `PER_FR_S`'s month and year reads, moved to the other clock in
  this model's own formula, leaves the twins as they were and parts the rows valued off the
  anniversary.
- **The comparison itself.** Every cell is compared to 1e-9 relative with no absolute floor,
  but four of the checks' residuals, each held to a tenth of what its check tolerates.
- **Future new business**: a plan opened one month to ten years after the valuation date is
  the S projection moved on, with zeros before it is opened and no table read there.
- **History**: each opening amount is read on a state S reached under other References than
  today's, and the cell it opens holds it; and the product, written out month by month in
  the test alone, with the months before the valuation date at the assumptions of then and
  those from it on at today's, agrees with the model on plans in force when each Reference
  and each table is changed in turn, and when all are.
- **How it computes**: on every row of the splice's grid no cell on the books reads a month
  before the plan is opened, none reads beyond `t + 1`, and none raises; and each chain,
  called cold on the 744 months from 18 to 80, runs one cell a month and a few more.
- **Counts**: the roll-forward closes; multiplying `policy_count` by 2.5 multiplies every
  flow and moves no amount a plan; a plan restated a month on from what this model carries
  continues its own flows; and the checks close on ten million plans and on ten billion
  euros.
- **Validation and regeneration**: each malformed row of the model point table, named by an
  extract's label, and each assumption table a reader cannot read, is refused with its whole
  message, each rule just past what it accepts; each Reference at the nearest value outside
  its domain, at NaN and at the infinities; the plans that exist and look odd are accepted,
  and so is every state `PER_FR_S` reaches, in every month, to the last digit and to the
  cent; the plans that exist and are refused project once what this page names has lifted
  the refusal; and the committed file is what `PER_FR_S` generates.
- **The checks themselves**: each holds its residual to the tolerance it states, a
  thousandth inside and a thousandth past it; fails where any number it reads is NaN, or
  where its tolerance is infinite, in numpy's single precision as in double, beside which no
  formula meets a bound bare; and fails where what it guards is broken.
- **The product's own facts**: the charge on an exit, from any valuation month; a balance
  entered net of the year's charge, and the same with it added back; the money at adhesion;
  the two annual reports; a switch that sells a support out, whose charge carries neither
  below 0, on grids of 0s and 1s too; a plan in two rows; the commutation on either side of
  its threshold; a second table of factors; the caps; expense inflation from the valuation
  date; every cell's value off the books; the block; an extract without the generator's
  columns and without the two a label reads; `run_sec.py`'s numbers, and what stops it; what
  the source's computed cells may hold; the docstrings; and the columns, the rewritten cells
  and the amounts this page states.

```bash
python -m pytest tests/test_per_assurance_fr_sec.py -q
# the full grid
FRLIB_SEC_FULL=1 python -m pytest tests/test_per_assurance_fr_sec.py -q
python -m pytest tests/test_model_conventions_fr.py -q -k PER_FR_SEC
```

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[REG-R21]: #frlib-reg-r21
[REG-R22]: #frlib-reg-r22
[REG-R23]: #frlib-reg-r23
[REG-R30]: #frlib-reg-r30
[std]: #frlib-std
<!-- END generated citation links -->
