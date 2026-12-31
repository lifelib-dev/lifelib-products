# In-Force Implementation Notes

**Status:** Draft, 2026-12-29. `Euro_FR_SEC` is [`Euro_FR_S`](model.md) taught to project
from a valuation date, a 31 December close. Besides contracts issued at that date, it takes
contracts already in force there, in any month of their policy year and with the state they
bring, and contracts to be issued on a 1 January of the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside
the model (FRLIB-SEC-PLAN.md V2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Euro_FR_S` opened on the state a contract brings, and it reads `Euro_FR_S`'s mortality
> and lapse tables in place and its scenario paths, every assumption unchanged: the
> crediting mechanics are sourced, as [`model.md`](model.md) sets out, and every rate is a
> **[std]** standardization, no insurer publishing its dotation or release policy [R5]
> [REG-R16] and no French euro-fund lapse experience being public [R15]; the mortality table
> is a proxy where the statutory tables are cited and not redistributed [REG-R23]. Replace
> the decrement and expense assumptions with company data before drawing any conclusion from
> the numbers.

## Run it

```bash
python products/assurance_vie_euro/run_sec.py             # point 1: the anchor cell
python products/assurance_vie_euro/run_sec.py 13          # point 13: it, five years on
python products/assurance_vie_euro/run_sec.py --block     # every model point, summed by row
python products/assurance_vie_euro/run_sec.py 13 --cython # point 13 on the compiled model
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and `.gitignore`
covers it.

The first prints the twelve months of cash flows and the twelve years of crediting
statement `run.py` prints for `Euro_FR_S`'s point 1, with the counts and balances behind
them. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/assurance_vie_euro/Euro_FR_SEC")
model.Projection[12].result_cf()      # point 13, the table's thirteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `Euro_FR_S`'s takes a `point_id`: `Projection[12]` is point 13, and its
`point_id()` says so. `result_pb()` is the crediting statement, a row a financial year, and
`result_cf_annual()` the cash flows summed into financial years, both as in `Euro_FR_S`.
`result_pols()`, a row a month, is this model's own: `pols_if`, `pols_new_biz`, the month's
deaths and surrenders in processing order, each annual rate beside its monthly one, the
`versement` credited and the `rachat partiel` paid, and the five balances the month opens
on: the account, the floor, the levies withheld, the participation credited and the PPB. Row
0 of a contract in force shows what it was opened with.

`--block` projects every point and releases its ItemSpace once its frame is read, so the run
holds the cells of one point at a time. Deleting it, `del model.Projection[12]`, is not
enough: an ItemSpace sits in reference cycles, which only Python's cyclic collector frees,
so the runner collects after each release. It freezes everything alive (`gc.freeze()`) once
the model and its table are read, and again once it has asked every point for its frame, so
that each collection scans only what the block has made since. It keeps the block's sum as
it goes, compensated as pandas sums a `groupby`, so that the block is, bit for bit, the
frames concatenated and summed by `t`.

`--build DIR` runs a build made elsewhere (*The compiled model*, below). The tool goes with
the library, into lifelib and into a `lifelib.create()` copy, so `--cython` builds there as
here. A product directory taken out of its library has no build tool above it, and there
`--cython` stops before building, saying so.

## Two clocks

`Euro_FR_S` already counts `t` from a valuation date: `t = 0` is the first projected month
of every point, and the years a contract has run are a number beside it, `duration_init`. So
running in force does not move the frame. What it adds is the contract's own clock, by the
month.

- **`t`, the valuation clock**, counts months from the valuation date, the same instant for
  every point, however old the contract. The frame is `t = 0 … proj_len() − 1`, with
  `proj_len() = 12 × proj_years = 480` for every point: the euro support has no term, and
  the frame's end is a truncation. `y = proj_year(t) = t // 12` is the **financial year**.
- **`duration_mth(t)`, the policy clock**, counts the months the contract has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. `duration(t) = duration_mth(t) // 12` is the completed policy years,
  `policy_year(t) = duration(t) + 1` the key of the lapse table, and
  `age(t) = issue_age() + duration(t)` that of the mortality table. `BasicTerm_SE` reaches
  the same numbers by adding one a month, a recursion as long as the frame; the closed form
  needs no such chain of calls.

Point 13 is the anchor cell in force 120 months. At `t = 0` it is in policy year 11 at
attained age 65, and its row `t` is `Euro_FR_S`'s row `t + 60` of point 1. Point 20 is the
new-business point to be issued 12 months after the valuation date: `duration_mth(0) = −12`,
it is on the books from `t_entry() = 12`, in financial year `y_entry() = 1`, and its rows 0
to 11 are zeros.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the attained age, and with it the mortality rate; the policy year, and with it the base surrender rate and its step at eight years | everything the insurer declares or closes at 31 December: the `compte de participation aux résultats`, the PPB and its eight years, the `taux servi`, the `frais de gestion`, the `prélèvements sociaux`, the floor's step; the scenario path; the programmed `versements` and `rachats partiels` and the year the latter start; the dynamic surrender term; expense inflation, `inflation_factor(y) = 1.015^y` |

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

So do the annual frames: a row of `result_cf_annual()` is a financial year, on every point
the same one.

**Expense inflation runs from the valuation date** (USLIB-SEC-PLAN.md D7), as it does in
`Euro_FR_S`, from its own. The maintenance charge is an amount in the euros of the valuation
date, EUR 24 a year as shipped, and it enters the `compte technique`; so a contract restated
five years on earns a little more participation than in the same year of `Euro_FR_S`, whose
charge has five more years of inflation in it: point 13's expense in its first month is
EUR 38.18 a contract where `Euro_FR_S`'s point 1 has EUR 38.34 at month 60, and its `taux
servi` for that year 2.360% for 2.359%. With inflation at 0 in both, the two agree in every
number.

## The financial year beside the policy year

`Euro_FR_S` makes three dates one: the valuation date, the opening of the financial year and
the policy anniversary. The first two are one here too (FRLIB-SEC-PLAN.md V10). The `taux
servi` is fixed for the closing financial year and credited at 31 December value date, the
levy is withheld as that interest is inscribed, and the PPB's eight years are the insurer's
financial years [R5]: calendar facts that every contract shares. So `t = 0` is a 31 December
close on every point, after that day's crediting and levy and before the first `versement`
of the new year, and `is_anniv(t)`, `t % 12 == 11`, is the next 31 December, `Euro_FR_S`'s
name for it kept.

The anniversary is the contract's own date, and `duration_mth` puts it in any month. Two
rates alone read it. On a contract valued on its anniversary each annual rate holds from
January to December, as in `Euro_FR_S`. On one valued between two anniversaries they step
inside the financial year:

| | Steps |
|---|---|
| `mort_rate(t)`, `lapse_rate_base(t)` | at the policy anniversary, the months where `duration_mth(t) % 12 == 0` |
| `lapse_dyn_add(t)`, struck on `ref_rate(y) − ts_net(y)` | on 1 January |
| `lapse_rate(t)`, the sum of the last two, capped | on both dates, and on no other |

The anchor cell valued on its fifth anniversary pays the eighth year's surrender rate, 8%,
in months `t = 24 … 35`, a financial year; valued five months later, `duration_mth = 65`, in
`t = 19 … 30`, the last five months of one year and the first seven of the next.

Three things follow.

- **No per-policy amount knows which month the anniversary falls in.** The account, the
  floor, the PPB and the rate are the same numbers whether a contract is valued on its
  anniversary or 1, 6 or 11 months past it: the crediting layer reads neither the age nor
  the policy year. What moves is the count, each month at the rates of the policy year it
  falls in.
- **A check of the rates looks at every month.** `check_decrements_compound()` compares
  twelve monthly decrements with the annual ones. `Euro_FR_S` samples the first month of
  each financial year, which would never see a rate that stepped in July; here it reads all
  480.
- **A contract is issued on a 1 January.** The crediting base `pm_avg_pp(y)` takes the
  balance its financial year opens on, so an initial `versement` paid in July would earn
  nothing until the next year; and neither the 4.5%-of-premiums limb nor the withdrawal cap
  has a form for part of a year in the notes. `Data` refuses a later issue off a 1 January,
  naming the point. A contract already in force may have been issued on any day: its first
  part year is closed, and what it was credited then is in the account it brings.

The dynamic term reads the rate its year's 31 December will declare, up to eleven months
ahead, in every month of the year, as in `Euro_FR_S`: savers are taken to know what the fund
is about to serve. It is the one read ahead of the month in the model beyond the balance a
month closes on.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Euro_FR_S`'s columns, two
of them replaced, and `duration_mth` and `policy_count` under `basiclife/BasicTerm_SE`'s
names. The opening state is five columns and a second file, `ppb_vintages_sec.csv`. Each is
an amount per policy, so that `policy_count` is the one weight on every flow, and all are
measured at one instant (USLIB-SEC-PLAN.md D6): the 31 December of the valuation date, after
that day's revalorisation and the levy on it, before the `versement` of month 0.

The instant matters, and no rule can check it. An extract taken that day before the
revalorisation is a year's credit short, which no later year makes good, and still holds the
vintage the year had to release: on the anchor cell five years on, an account of
EUR 121,849.25 for EUR 124,354.88, and a PPB of EUR 2,256.88 for EUR 1,756.88.

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the contracts in force at the valuation date, for a point already in force; the contracts issued, for one issued at or after it |
| `duration_mth` | whole months | the contract's age at the valuation date: positive in force, any month of its policy year; 0 for one issued at the valuation date; `−k` for one to be issued `k` months later, `k` a multiple of 12, at most 120 as shipped |
| `av_pp_init` | euros, above 0 | the `épargne acquise`; on a contract not yet in force, the account it opens with, its initial `versement` net of the entry charge |
| `ppb_pp_init` | euros | the PPB attributed to the contract: in force, the total its vintages come to; on one not yet in force, what is attributed to it at issue |
| `guar_floor_pp_init` | euros, of either sign | the contractual capital floor: the `versements` since issue net of entry charges, less the `rachats partiels` and, on the `garantie nette`, the `frais de gestion` of every year closed; `av_pp_init` on a contract not yet in force |
| `soc_levy_cum_pp_init` | euros | the `prélèvements sociaux` withheld since issue; 0 on a contract not yet in force |
| `pb_cum_pp_init` | euros | the `participation aux bénéfices` credited since issue, gross of the `frais de gestion`; 0 on a contract not yet in force |

The columns carried over are read as `Euro_FR_S` reads them:

| Column | Unit | Measured at |
|---|---|---|
| `point_id`, `policy_id` | labels | — |
| `sex`, `issue_age` | a code; years | issue, not the valuation date: `age(0)` is the attained age there |
| `prem_gross_pp`, `wd_pp` | euros a year | the programme from the valuation date on, level |
| `wd_start_year` | a financial year, 0 the one now opening | the first year the programmed `rachats partiels` are paid, 0 where they are under way; 98 is never |
| `prem_charge_rate`, `fee_rate`, `tmg_rate`, `ts_target`, `soc_levy_rate` | rates from 0 to 1 | the terms and the target from the valuation date on |
| `guarantee_form` | `net` or `gross` | the contract |
| `ppb_vintages_init` | whole, 1 to 8 | on a contract not yet in force, the equal vintages its PPB is split across; 0 in force |
| `avance_on` | 0 | any other value is refused |
| `scenario_id` | a path of `fin_rate_table_sec.csv` | the path from the valuation date on |

| `Euro_FR_S` | `Euro_FR_SEC` | Why |
|---|---|---|
| `pols_if_init` | `policy_count` | the count, under BasicTerm_SE's name. `pols_if_init()` now means the count in force at the valuation date, 0 for a point issued at or after it |
| `duration_init`, whole years | `duration_mth`, months | an anniversary need not be a 31 December. `duration_init()` is now derived, the notes' `d` |
| `ppb_vintages_init` on every point | on contracts not yet in force; in force, `ppb_vintages_sec.csv` | `Euro_FR_S` splits the balance equally; a contract in force knows each vintage |
| — | `guar_floor_pp_init`, `soc_levy_cum_pp_init`, `pb_cum_pp_init` | `Euro_FR_S` restarts the floor at the account and the two ledgers at 0 |

The model reads every column of `model_point_table_sec.csv` but three, `row_kind`,
`source_policy_id` and `source_mth`, which record where the generator took each shipped row
from (below): no cell or check reads them, and an in-force extract need not carry them.
`run_sec.py`'s report on a point reads them where the table has `row_kind`, to name the row
of `Euro_FR_S`'s table and the month it was taken at, and leaves that out where the table
has none. A table with `row_kind` but without one of the other two meets `KeyError` there.

One more is read by a label alone, `policy_id`: `Data` does not ask for it, as
`Euro_FR_S`'s does not, so a table without it projects every point, and only the label of
its name raises, `KeyError`. `run_sec.py` prints each point under its `policy_id`, as
`Euro_FR_S`'s `run.py` does, and stops at `KeyError` on a table without it.

### Why each is carried

`Euro_FR_S` opens on a contract's account and its PPB, and restarts what it has no column
for:

| `Euro_FR_S` restarts | On the anchor cell five years on |
|---|---|
| the floor, at the account **[std]** | EUR 124,354.88 for EUR 108,674.44, above the floor the contract gives by the interest it has been credited |
| the levies withheld, at 0 | EUR 0 for EUR 2,566.47, though the floor is stated before levies: `check_guar_floor()` adds them back to the account it compares |
| the participation credited, at 0 | EUR 0 for EUR 18,246.92 |
| the PPB's vintages, equal | EUR 219.61 in each of eight for the six there are, of which the three oldest hold EUR 500.00. Year 0 then releases EUR 425.13, what the target wants, and not the EUR 500.00 that fall due, and credits 2.30% for 2.36% |

The vintages move the most. On point 15, the four-vintage point four years on, EUR 962.97 of
a PPB of EUR 4,260.17 falls due in year 0 and EUR 1,000.00 in each of the next three. Eight
equal vintages of it would still serve the target of 2.30% in year 5, where the true ones,
spent, leave 1.59%.

Each column is history. It is what the contract was charged, withheld and credited, read
from the point and never rebuilt from a Reference or a table, which is an assumption from
the valuation date on, so that a change made there reaches back over no year closed
(FRLIB-SEC-PLAN.md H3, K14):

| What may have changed before the valuation date | What it moved | Where it is here |
|---|---|---|
| `fin_rate_table.csv`'s `r_fin`; `expense_maint`, `expense_prop_rate`, `expense_inflation` | the two accounts of each year closed, and so the participation, the dotations and releases, the account and the levies. On the low path since `Euro_FR_S`'s own valuation date, the anchor cell's account five years on is EUR 123,028.89 and its PPB EUR 1,041.73, for EUR 124,354.88 and EUR 1,756.88 | `av_pp_init`, the vintages, `soc_levy_cum_pp_init`, `pb_cum_pp_init`; and `guar_floor_pp_init`, whose charge is struck on the account |
| the contract's terms and programme: `prem_gross_pp`, `prem_charge_rate`, `wd_pp`, `wd_start_year`, `fee_rate`, `tmg_rate`, `ts_target`, `soc_levy_rate`, `guarantee_form` | the same, and the floor directly | the same |
| `mort_table.csv`, `mort_be_factor`, `omega_age`, `lapse_table.csv`, `lapse_dyn_a`, `lapse_dyn_tol`, `lapse_cap`, and `ref_rate` | the count alone: no amount per policy reads a decrement | `policy_count` |

**Nothing else is carried, because nothing else is read.** Every balance the projection runs
on opens on one of these columns, and no formula reads a rate, a charge, a payment or a
statement of a year before the valuation date. Three things a reader may expect are not
there:

- *The rate last declared.* No cell reads it. The dynamic surrender term compares the market
  rate with the rate of the year **under way**, `ts_net(t // 12)`, from month 0 on; and the
  next declaration is struck on the balances and the target, not on the rate before it.
- *A year's running totals, or its opening balance.* The financial year opens at the
  valuation date, so no annual statement is part way through, whichever month of its policy
  year the contract is in.
- *The `versements` paid and the gain within the account*, which the policyholder's own tax
  on a `rachat` needs. That tax is outside the model, as in `Euro_FR_S`.

## The PPB's vintages

A dotation to the PPB must be applied to mathematical provisions or paid to policyholders
within the eight financial years that follow the one it was carried in [R5, art. A132-16](#frlib-assurance_vie_euro-r5)
[REG-R16]. So the balance of a contract in force is not enough to project it: what it must
release, and when, is in the ages of its parts. `ppb_vintages_sec.csv` states them, one line
a vintage:

| Column | Meaning |
|---|---|
| `point_id` | the point, one in force; nothing else in the file names one |
| `age` | the financial years since the one the vintage was carried in, at the valuation date: 1 for a dotation of the year just closed, 8 for one due out by the end of the year now opening |
| `ppb_vintage_pp_init` | what is left of it per policy, in euros |

The vintage of age `a` falls due in the year `y = 8 − a`. A vintage the file does not list
is empty. Point 13's, five years after `Euro_FR_S`'s valuation date:

| Age | Carried in | Balance | Due out in |
|---|---|---|---|
| 1, 2 | years 4 and 3 of `Euro_FR_S`, which gave the PPB nothing | 0.00 | — |
| 3, 4, 5 | years 2, 1 and 0: the three dotations of the worked example | 32.52, 87.30, 137.06 | `y = 5`, `4`, `3` |
| 6, 7, 8 | before it: the last three of the eight equal vintages | 500.00 each | `y = 2`, `1`, `0` |

**Of the balance and its vintages, the projection reads the vintages.** On a contract in
force the opening balance `ppb_pp(0)` is their sum, so that the two recursions the model
keeps apart, the aggregate `ppb_pp(y)` and the ledger `ppb_ledger_pp(y)`, open as one
number, and `check_ppb_roll_fwd()` may hold them together to 1e-8 from the first year.
`ppb_pp_init` is the total beside them, which `Data` holds to that sum. An extract states
each amount to the cent, so the two may miss by half a cent an amount, the vintages listed
and the balance, and `Data` allows half a cent more. Opened on the column instead, a
contract whose rounded amounts are two cents apart would pass `Data` and fail the check.

A vintage is never below 0, since a release is bounded by what it draws on, and `Data`
refuses one that is. The balance can be, by dust: `Euro_FR_S`'s aggregate closes a PPB
released to its last euro at −4.5e-13. So `ppb_pp_init` may be as low as −0.01, a cent.

**Eight is the article's, not the contract's.** The PPB is collective, and a contract holds
no share of it in law; attributing one per policy is the device that shows the clock at the
model point **[std]**. So a contract is attributed the fund's vintages whatever its own age:
point 18, in force one year, opens with vintages up to seven years old. For the same reason
a contract not yet in force is attributed vintages at issue: `ppb_pp_init` in
`ppb_vintages_init` equal ones, the youngest a year old at its first 1 January, which is how
`Euro_FR_S` opens every contract **[std]**. They are counted from its issue year,
`y_entry()`, and `Data` refuses a line for such a point in the vintages' file.

`ppb_vintage_pp_init(a)` gives the opening vintage by age, and so does the ledger every
other: `ppb_vintage_pp(y, a)` is what the vintage `a` years old holds as year `y` opens, 1
to 8 of them, and a ninth age for what the year before left of the oldest, 0. `Euro_FR_S`
keys it by `v = y − a`, the financial year the vintage was carried in, −1 to −8 for the
opening ones of a contract in force, which no compiled cache holds (*The compiled model*,
below). Every contract has all eight ages, so an empty vintage is a zero and not a missing
key, and `ppb_vintage_first()`, the year of the oldest, is `y_entry() − 8` on every point.

The floor and the account before levies meet in the same way. `guar_floor_pp_init` may pass
`av_pp_init + soc_levy_cum_pp_init` by the rounding of the three, two cents, on a contract
credited nothing since issue; `check_guar_floor()` then holds the floor to the account from
there on, the shortfall `Data` admitted at the opening set aside.

## What the tables must hold

`Data` checks each table as it reads it, over all its rows at once. The first rule that
fails raises `ValueError`, naming the missing column, or every point or every line that
fails it.

**The model point table.**

- Every column a formula or a rule reads is present, the one a label alone reads apart
  (above), `point_id` first. Each `point_id` is a whole number, and none appears twice.
- `policy_count` is a number, 0 or more. `duration_mth` is a whole number of months below
  `2**53`, and −120 or more, future business being written over a horizon,
  `Data.future_horizon_mth`, 120 months as shipped, which set to 0 refuses it altogether;
  and a negative one is a multiple of 12.
- `sex` is `M` or `F`, `guarantee_form` `net` or `gross`. `avance_on` is 0: the terms of an
  `avance` are in a document no insurer publishes [S1] [S2] [S3]. `Euro_FR_S` refuses such a
  point in each of its reports and checks; here `Data` does, once.
- `issue_age`, `wd_start_year` and `ppb_vintages_init` are whole numbers, 0 or more, which
  `Euro_FR_S` reads with `int()`; the five rates are numbers from 0 to 1. A blank
  `ts_target` is refused: `Euro_FR_S` projects it with every check true, its `max` and `min`
  losing the NaN.
- `av_pp_init` is above 0: `Euro_FR_S` projects an account of −1,000 with every check true.
  The premiums, the withdrawals, the levies and the participation are numbers, 0 or more;
  `ppb_pp_init` is −0.01 or more; `guar_floor_pp_init` is finite.
- A contract not yet in force holds the values of its issue: the floor at the account, the
  two ledgers at 0, a PPB of 0 or more in one to eight equal vintages. One in force holds
  `ppb_vintages_init` 0.
- The floor is at most the account before levies, which is how the contract states it, to
  two cents. The account after them is no bound, what the levy is struck on being **[std]**.
- `scenario_id` names a path that is open by the first financial year the contract is on the
  books.

**The vintages.** Each `point_id` is a point in force of the table, each `age` a whole
number from 1 to 8, no pair repeated, each balance a number, 0 or more; and each point's
vintages come to its `ppb_pp_init`, as above.

**The assumption tables** are checked before a value of them is read, each in one cell of
`Data`, an int: `mort_sex_count()` for the mortality table, whose ages must run without a
gap or a repeat for each sex, each rate from 0 to 1; `lapse_last_year()` for the lapse
table, policy durations from 1 without a gap; and `scenario_count()` for the scenario paths,
the years of each without a gap, each rate finite and −1 or more. A key is read by its
value, so an age written `58.0` is 58. Each refusal names the file, the column and its
lines, whether or not a point reads them. Every cell of `Data` that reads a file asks first
the one that checks it, so a malformed file is refused in these words, and not in pandas',
whichever is asked. Past the last policy year and the last year of a path the last row is
read, as in `Euro_FR_S`.

**The frame.** `proj_len()` refuses, naming the point, a contract the product does not write
or the projection cannot carry: one issued below 18, `issue_age_min`; one whose attained age
at the valuation date is below the mortality table's first, or whose sex the table lacks;
and one issued at or past the end of a frame shortened by `proj_years`. It holds every
Reference of `Projection` to its domain too, naming it: `proj_years` a whole number of years
from 1 to `proj_years_max`, 40, the longest frame a compiled model's caches are sized for
(*The sample and the spec*, below); `omega_age` an age the mortality table rates;
`mort_be_factor`, the two expense amounts, `lapse_dyn_a` and `depletion_threshold` finite
and 0 or more; `expense_inflation` −1 or more; `lapse_dyn_tol` finite; `lapse_cap` from 0 to
1. NaN is outside every one: `Euro_FR_S` reads several of them through a `min` or a `max`
that loses it. So is an infinity, in numpy's single precision as in double: each finite
bound is met by the Reference as a double, since numpy would cast the bound itself to an
infinity beside a `float32`. A loop over the block meets a refused row only when it reaches
it, so `run_sec.py --block` asks every point for its frame before it projects any, and stops
before it prints anything.

## The model points

No row of the three files is typed by hand. Every one is generated from `Euro_FR_S` and its
tables by `tests/fr_sec_support.py`, from the `Euro_FR_SEC` entry in its `SEC_SPECS`, and
the tests regenerate them and compare, so an edit to a row of `Euro_FR_S`'s reaches them or
fails the suite. In the source repository, `python tools/gen_sec_points.py Euro_FR_SEC`
writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 11 | twin | S points 1 to 11 | `Euro_FR_S`'s own points, ten in force five or twelve years, on the state it gives them: equal vintages, the floor at the account, the ledgers at 0. Point 9 is issued at `t = 0` |
| 12 | derived | S point 1 at S month 36 | the anchor cell in its ninth policy year, its PPB draining: all eight vintages open, the three youngest dotations of the projection's own |
| 13 | derived | S point 1 at S month 60 | the year its withdrawals start |
| 14 | derived | S point 1 at S month 96 | its PPB exhausted, the market rate above its `taux servi` |
| 15 | derived | S point 6 at S month 48 | the four-vintage point in the year its first release is forced |
| 16 | derived | S point 7 at S month 72 | the low path, one vintage of EUR 22.67 left |
| 17 | derived | S point 8 at S month 108 | the high path: eight vintages, each a dotation of the projection's own, one due every year |
| 18 | derived | S point 9 at S month 12 | the new-business point a year old, a 0.50% entry charge on its `versements` |
| 19 | derived | S point 10 at S month 84 | the `garantie brute` in drawdown, on its oldest vintage; its floor, EUR 208,000.00, loses EUR 6,000 a year and is below 0 from `t = 417` |
| 20, 21 | future | S point 9, 12 and 24 months on | to be issued on the first and the second 1 January after the valuation date |

A derived row's `policy_count` is the count `Euro_FR_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection from
there: point 13 opens with 0.738099 policies, EUR 124,354.88 of account, a floor of
EUR 108,674.44, EUR 2,566.47 of levies and EUR 18,246.92 of participation. Its `policy_id`
is the S row's with the month appended, `FR-AVE-0001-M60`, and a future row's carries the
months to issue, `FR-AVE-0009-F12`. Row `t` of a generated point is month `t + source_mth`
of its S point.

**The paths are restated too.** A path is keyed by the financial year from the valuation
date, so an S point restated five years on is on the rest of S's path, renumbered from 0:
`base-M60` is `base` from its year 5, and `base-F24` is `base` put off by two years, which
opens at `y = 2`, since nothing reads a rate before a contract is on the books. The three
shipped paths are `Euro_FR_S`'s, row for row. A company's own block needs none of these:
every contract in it earns what the one fund earns, on one path. `wd_start_year` is
restated the same way.

A derived row is restated at whole years of S's, and `Euro_FR_S`'s points are all on their
anniversary, so every row shipped is on one too. The tests value them inside their policy
years.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Euro_FR_S`'s three timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`, each an int code
named as `Euro_FR_S`'s text (*The compiled model*, below):

- `BEF_NB`, 0, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and the survivors of month
  `t − 1` after it;
- `BEF_DECR`, 1, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, 2, after the month's deaths, before its surrenders;
- `AFT_DECR`, 3, the end of the month, after its surrenders, which is `BEF_NB` at `t + 1`
  exactly.

Any other timing raises. The account's four timings within a month, `av_pp_at(t, timing)`,
are `Euro_FR_S`'s: `BEF_PREM`, 4, `AFT_PREM`, 5, `AFT_WD`, 6, and `AFT_INT`, 7.

**The account and the count each run one cell a month.** `Euro_FR_S` reaches `av_pp(t)`
through the four timings of month `t − 1`, and `pols_if(t)` through three of the count's.
Here `av_pp(t)` is written out from `av_pp(t − 1)`, its movements taken in the same order,
and `BEF_NB` from its own value a month before: the numbers are `Euro_FR_S`'s, bit for bit,
on every one of its points, and the chain of calls is a third or a quarter as long. On a
model just read, a cold `net_cf(479)` runs 490 cells deep, a cold `pols_if(480)` 497, and
the floor, the levies and the participation 483 to 485, none more than 17 past its months;
`Euro_FR_S`'s run 1,930 and 1,457.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_death(t) + pols_lapse(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count on
the left. The account's roll-forward closes on the same count, before the next month's new
business: the account a contract is issued with is no `versement` of the frame's, in
`premiums()` neither here nor in `Euro_FR_S`. The tolerance of the one scales with
`policy_count()`, and that of the other with the fund.

`is_active(t)` says whether month `t` is on the books, `t_entry() ≤ t < proj_len()`, and
`is_active_year(y)` whether financial year `y` is. Outside them every rate, amount and flow
is 0 and no table is read. In a year before issue `Euro_FR_S`'s formulas would answer
without a word: a base with twelve `versements` in it, a fixed charge of EUR 24, a PPB
running from month 0. Balances alone run on past the frame, as in `Euro_FR_S`:
`pols_if(480)`, `av_pp(480)`, the floor, the two ledgers and `ppb_pp(40)` hold what the last
month closed on, since the frame's end is a truncation and pays nothing.

## Where the account runs out

The programmed `rachat partiel` is capped at the balance it comes out of, so an election the
account cannot bear empties it: twelve instalments leave 0, or a rounding of it, some 1e-13
of a euro of either sign. The contract does not end there. The euro support has no term, the
count runs on, and the vintages attributed to the contract still fall due.

`Euro_FR_S` credits any base above 0, so on such an account that last bit decides, and a
cent on the opening balance, which moves it, moves the flows by thousands of euros:

- *Where a vintage falls due.* On a base of 1e-13 it is credited whole, at a rate of some
  1e16, and refills the account, which is drawn out again. On one of 0 or less nobody is
  credited, and `check_pb_allocation()` fails. Point 5 of `Euro_FR_S`, which opens without a
  PPB, drawing EUR 20,000 a year from year 0 on a target of 0, pays EUR 88,822.80 of
  `rachats partiels` over the frame if it opens on EUR 100,000.03, and EUR 84,853.51 on a
  cent more.
- *Where none does.* The `taux servi` is one rounding over another, 0 or the target. The
  dynamic surrenders are struck on it, so the count follows it, and every flow with the
  count; and no check sees that. Point 1 of `Euro_FR_S`, drawing EUR 12,000 a year from year
  0, pays EUR 106,396.06 if it opens on EUR 100,000.00, EUR 107,580.08 on a cent more and
  EUR 108,345.24 on two.

Here the twins of the same contracts pay EUR 84,853.51 on both, and EUR 106,396.06,
EUR 106,396.07 and EUR 106,396.08.

**A base at or below `depletion_threshold` is credited nothing here.** The Reference is half
a cent **[std]**, as in uslib's `VA_US_SEC` and uklib's `ULB_UK_SEC` (UKLIB-SEC-PLAN.md §9
item 10; USLIB-SEC-PLAN.md §7.7, *Record — M9*): an account is kept to the cent, so half a
cent is no amount one can hold, and it is far above any rounding of an account in euros.
There `ts_stat(y)` and `ts_raw(y)` are 0, and the rate served is the TMG.

**What such a year allocates reaches nobody.** `pb_unalloc_pp(y)` is the year's
participation net of its charge where the base is at or below the threshold, and 0 in every
other year. The PPB is collective, and a contract holds no share of it: the vintages
attributed to one are the device that shows the clock (above). So a release the contract has
no account to take stays with the fund's other contracts, and is no cash flow of this
projection. `check_pb_allocation()` counts it, so that the year is accounted for whole; and
the participation credited since issue leaves it out, `pb_cum_pp()` and `check_cliquet()`
with it.

**`result_pb()` keeps `Euro_FR_S`'s columns**, and shows such a year as it is: a base,
`pm_avg_pp`, of 0 or dust; the year's minimum and its release, `pb_min_pp` and
`ppb_release_pp`, and the PPB falling by the release; and beside them a `ts_net` at the TMG
and no interest. What was allotted and not credited is `pb_unalloc_pp(y)`, which has no
column there.

No committed point comes near it: the least base any of them has in a year on the books is
EUR 5,597.00, the new-business point's in its first. So the twins are `Euro_FR_S`'s points
bit for bit as shipped. The splice runs with the threshold at 0, `Euro_FR_S`'s rule. Four
of its points are emptied inside the frame, and a row in force is compared with `Euro_FR_S`
up to the close that finds its account empty: from there on the numbers follow a rounding,
and a reader that hands the opening balance on a unit in the last place off, as pandas 3.0
does with some, changes it. One amount before that close is such a rounding too, and is left
out as well: on two of the four points, what the last instalment of the year before leaves
of an account it takes whole, an instant before that year's interest is credited. A contract
issued after the valuation date opens on the amounts typed into the table, and is
`Euro_FR_S`'s past that close too. Past it a contract in force is held, at the shipped
value, to the product written out month by month (*History*, below).

And a test holds, on two contracts, that at the shipped value a cent on the opening account
moves an emptied contract's flows by cents, where at 0 it moves them by hundreds of euros.
One cent still tells, as one does at any threshold: the cent that takes the base over it in
a year in which a vintage falls due, whose release is then credited whole.

## Departures from Euro_FR_S

Of `Euro_FR_S`'s 113 cells, running in force gives 49 a formula of their own, and compiling
19 more, which read the point's numbers from `Data`'s vectors, take a Reference as the float
it is, name a code or a vintage's age, write a sum out, or refuse an amount that is no
number. The other 45 are its text, four of them less the quotes of a timing or a kind.
Thirteen cells are new with running in force, and five with compiling, `point_id`,
`is_gross`, `sex_code`, `scenario_code` and `mort_age_cap` (*The compiled model*). None is
gone: the twin identity fails a cell of `Euro_FR_S`'s this model lacks.

| Cells | `Euro_FR_S` | `Euro_FR_SEC` | Why |
|---|---|---|---|
| `duration_mth`, `duration`; `duration_mth_init`, new | `t`; `duration_init() + t // 12` | `duration_mth_init() + t`; `duration_mth(t) // 12` | The contract's own clock, by the month; `age` and `policy_year` follow it |
| `duration_init` | the column | `max(duration_mth_init(), 0) // 12` | The notes' `d`, derived |
| `t_entry`, `y_entry`, `is_active`, `is_active_year`, new | — | the first month and year on the books, and whether one is | A contract may be issued after the valuation date |
| `av_pp` | opens at `t == 0`; then `av_pp_at(t − 1, "AFT_INT")` less the levy | opens at `t_entry()`; then the five terms written out from `av_pp(t − 1)` | The issue month, and one cell a month |
| `guar_floor_pp`, `soc_levy_cum_pp`, `pb_cum_pp`; their `_init`, new | open at `t == 0`, on the account and on 0 | open at `t_entry()` on the point's columns | History, which `Euro_FR_S` restarts |
| `ppb_pp`, `ppb_vintage_pp`; `ppb_vintage_pp_init`, new | open at `y == 0`: the column, and equal shares of it | open at `y_entry()`: the sum of the vintages, and each vintage | The vintages are the state |
| `ppb_vintage_first` | `−ppb_vintages_init()` | `y_entry() − 8` | Eight is the article's; an empty vintage is a zero |
| `ppb_vintages_init` | the column, refused below 1 | the column, which `Data` checks | It splits the PPB of a contract not yet in force |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column | `policy_count()` in force, 0 for any other | New business joins the count in its issue month |
| `pols_if`, `pols_if_at` | a recursion through `"AFT_DECR"` and `"BEF_LAPSE"`, three cells a month | `BEF_DECR`; `BEF_NB` added, one cell a month | The count algebra of `BasicTerm_SE` |
| `pm_avg_pp`, `prem_gross_pp`, `withdrawals_pp`, `expenses_pp`, `ppb_forced_pp`, `ts_guar`, `r_fin`, `ref_rate` | every year | the same, and 0 in a year not on the books | The statements of a year before issue; those that read them alone need no guard of their own |
| `ts_stat`, `ts_raw`; `pb_unalloc_pp`, new | a rate on any base above 0 | a rate on a base above `depletion_threshold`, and 0 at or below it; what the year then allots to nobody | An emptied account is 0 or a rounding of it (above) |
| `ts_guar` | the charge comes off the TMG on any base above 0, on the `garantie nette` | on a base above `depletion_threshold`; at or below it the TMG, as on the `garantie brute` | The same |
| `pb_cum_pp`, `check_cliquet_resid`; `check_pb_allocation_resid` | the year's participation, whoever takes it | less `pb_unalloc_pp(y)`; with it, as an amount of the year | The same |
| `mort_rate`, `lapse_rate_base`, `lapse_dyn_add`, `pm_ytd_pp`, `db_pp`, `cv_pp` | every month | the same, and 0 in a month not on the books, before a table is read | No age or policy year before issue, and nothing to charge or to pay off the books |
| `lapse_rate_base` | the table's largest key | `Data.lapse_last_year()` | The table is checked before it is read |
| `proj_len` | `12 × proj_years` | the same, once the point and every Reference are in their domains | The frame every formula is written for |
| `avance_on`; `result_cf`, `result_cf_annual` | raises; called by every report and check | the column as a flag, called by none | `Data` refuses the point, in one place |
| `check_av_roll_fwd_resid`, `check_pols_roll_fwd_resid` | close on `pols_if(t + 1)` | on `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_pols_roll_fwd` | tolerance on `pols_if_init()` | on `policy_count()` | `pols_if_init()` is 0 on new business here |
| `check_av_roll_fwd`, `check_pb_allocation` | 1e-9 of the account the point opens with | 1e-9 of the largest amount of the month or the year, and of that account, on `policy_count()`, at the least | Rounding grows with the amounts (below) |
| `check_ppb_roll_fwd`, `check_cliquet`, `check_guar_floor` | 1e-8, 1e-8 and 1e-6 of a euro | 1e-12 of the largest amount so far, and `Euro_FR_S`'s at the least | The same |
| `check_ppb_roll_fwd`, `check_ppb_clock`, `check_guar_floor` | up to the opening of the last year or month | and the close of the frame | The balances the frame closes on are held as every other is |
| `check_ppb_roll_fwd_resid` | every year | the same, and the tie of the two recursions alone in a year not on the books | `y_entry()` opens the PPB, which rolls from nothing |
| `check_ppb_roll_fwd` | false where a difference passes its tolerance | false unless each is within it | A NaN passes no comparison, and `Euro_FR_S`'s read one as no fault |
| `check_decrements_compound` | the first month of each financial year | every month | The rates step at the anniversary, in any month |
| `check_cliquet_resid` | `min(0.0, …)` | `min(…, 0.0)` | `min` keeps its first argument against a NaN |
| `check_guar_floor_resid` | the shortfall of the account before levies | the shortfall beyond the one the point opened with | `Data` takes a floor to two cents |
| `check_ppb_roll_fwd`, `check_ppb_clock`, `check_pb_allocation`, `check_cliquet`, `result_pb` | over `range(proj_years)` | over the years of `proj_len()` | The frame, once its Reference is checked |
| `result_pb` | `ppb_pp(y + 1)` | the same, and 0 in a year not on the books | The year before issue would show the PPB the contract opens with |
| `result_pols`, new | — | the counts, the rates and the balances by month | After `basiclife/BasicTerm_SE`'s `result_pols()` |
| `ppb_vintage_pp`, `ppb_vintage_release_pp` | by the financial year `v` a vintage was carried in | by its age, `a = y − v` | A year before the valuation date is negative, which no compiled cache holds (*The compiled model*); the twin identity compares each at the age its year makes |
| `check_ppb_clock_resid` | the sum of every vintage past its clock | the ninth age alone | What the release leaves of the oldest vintage, the one that can hold anything; an older one is 0 in both |
| `claims` | `claims(t, kind=None)`, the kinds by name and, with no kind, their total by `sum` | `claims(t, kind)`, no default: the codes `DEATH` and `LAPSE`, and the total `ALL`, written left to right | A default and `None` do not compile, and the total is `sum`'s to the last bit (*The compiled model*); the twin identity compares `Euro_FR_S`'s `claims(t)` with `claims(t, ALL)` |
| `pm_avg_pp`, `ppb_ledger_pp`, `ppb_vintage_release_pp` | `sum` of a generator | the same terms in the same order, summed in a loop compensated as `sum` compensates them from Python 3.12, Neumaier's | A compiled cell cannot run a generator, and the loop is `sum`'s float to the last bit |
| `net_cf` | an infinity, or a NaN, where an amount is past the largest float | refused, naming the point, the month, the premiums, the claims, the withdrawals and the expenses | No flow of money is one, and no check reads the net flow or the expenses |

Of the crediting rule, three formulas alone answer otherwise than `Euro_FR_S`'s in a year on
the books, `ts_stat`, `ts_raw` and `ts_guar`, and only on a base of half a cent or less. The
two accounts, the allocation, the dotation, the release and the target are `Euro_FR_S`'s
text, and the rate served, `max(ts_guar(y), ts_raw(y))`, is too, as are the reads of a
balance at `12 y`, a valuation month in both models; the FIFO draw is its formula, by age,
with its sum and that of the mean account written out. So a year whose PB does not cover the
charge is `Euro_FR_S`'s as well ([`model.md`](model.md)): the account of a `garantie nette`
bears what is left of it, as far as it goes, and the insurer that of a `garantie brute`.

So is the charge a contract bears that closes before 31 December, `fee_exit_pp(t)`, the
year's to date. It opens on nothing and takes no column of the model point table: the
valuation date is a 31 December close, with the year's charge taken, and a contract issued
after it comes on the books on a 1 January, so the base it is struck on, `pm_ytd_pp(t)`, is
run up in the projection from its first month.

**The two caps keep `Euro_FR_S`'s order.** `mort_rate` is `min(q, 1.0)`, whose NaN stays
NaN; `lapse_rate` is `min(lapse_cap, …)`, bound first, which would read one as the cap, and
no input the model accepts brings it one that the account does not show too. Every residual
and check, by contrast, takes the value first, so that a number that is not one fails it.

**The checks' tolerances grow with the amounts.** What a check allows is rounding, about
1e-16 of each amount added, so a bound fixed in euros, or in the account a point opens with,
is outgrown by a contract whose amounts are. `Euro_FR_S`'s are fixed so, and the size that
counts is the largest the contract reaches, not the one it opens on: the new-business point
opening on EUR 5,000 and paying in EUR 10,000,000 a year, whose account reaches EUR 507
million, fails `check_cliquet()` by them, with nothing wrong. Here the month's fund and the
year's allocation are held to 1e-9 of their own largest amount, and the PPB, the ratchet and
the floor, which carry the rounding of every year before, to 1e-12 of the largest amount so
far; and none to less than `Euro_FR_S` allows. On the anchor cell five years on no check
allows as much as a twentieth of a cent. An infinite tolerance would pass anything, so each
check asks that its own be a finite number too, as a double, and fails where the amount it
is a share of is infinite: past the largest float, or past 3.4e38 where it is computed with
a Reference given in numpy's single precision. Such a Reference can also lose a year's PB
to an infinity beside an account past 3.4e38 that is still a double, which no check may
see: set a rate as a Python number (*What it refuses*, below).

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas (FRLIB-SEC-PLAN.md V2, M12). Compiling changed
how each cell reads its inputs, spells its codes and names a vintage, and no number: what
its reports computed on each committed point was frozen before the change, and they still
compute it, to 1e-12 of each column's largest value (*Tests*, below); and every value the
in-force model cached on the committed points, on contracts valued inside their policy year
and on the full splice grid, 9,649,821 of them, was this one's, bit for bit, when the change
was made, but that 332 sums of no vintage, the whole number 0 then, are the float 0.0 now.
Cell by cell, at every argument a full modelx sweep evaluates, the compiled model computes
what modelx computes, bit for bit, on the committed points; on the points of the splice
grid, which take the branches they do not; on contracts valued inside their policy year; at
the longest frame and the oldest ages; where the bounds bind; on an account its withdrawals
have emptied, at `depletion_threshold` and a float either side of it; and on keys written as
floats. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere, where no
run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py assurance_vie_euro                # in place, beside the model
python build_sec_cy.py assurance_vie_euro --out /tmp/av  # elsewhere, with the CSVs
```

The tool exports the model to `Euro_FR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `Euro_FR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/assurance_vie_euro")  # the directory holding the build
from Euro_FR_SEC_nomx_cy import mx_model as model
model.Projection[12].result_cf()                   # point 13, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made, and
keeps the values it computes until it is deleted; the base `Projection` and `Data` keep
theirs for good. So a Reference set on `Projection` after it has computed,
`expense_inflation` say, leaves every value computed before as it was, in the base
`Projection` and in every ItemSpace made before, and only an ItemSpace made afterwards
computes with it. Set every Reference on a model just imported, before anything is computed,
where modelx would recompute; a test holds the compiled model to this.

A build takes about half a minute here, 37 s with MSVC, twice that beside other heavy work,
and needs modelx-cython, which needs a C compiler, so the models do not require it:
`pip install modelx-cython`, or `pip install -r requirements-cython.txt` in the source
repository, which pins the release the compile tests run. `run_sec.py --cython` builds in
place when it finds no build, or one older than the model, the sample, the spec or the tool,
and `--build DIR` runs a build made with `--out DIR`. Nothing a build writes is committed.
All of it derives from committed files, and an extension module is built for one operating
system, processor and Python (`_mx_classes.cp313-win_amd64.pyd` here); in place,
`.gitignore` covers all of it. The tool is the library's own, so lifelib and a
`lifelib.create()` copy build as the source repository does.

### What compiling changed, and why

A compiled cell is fast when its body is C, and types alone do not make it so: a cell whose
body still looks a value up in a DataFrame or compares text runs Python under its C
declaration. So each input now reaches a cell as a number, as uslib's `Term_US_SEC` was
taught first (USLIB-SEC-PLAN.md R1 to R17), and as `TD_FR_SEC` was here:

- **`idx`.** `Projection` is parameterized by the position of a point in the table, from 0,
  as `BasicTerm_SC` is: `Projection[12]` is point 13, and `point_id()` returns the label,
  which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element: `issue_age()`
  is `int(data.issue_age()[idx])`. Compiled, the vector is a typed memoryview, and the read
  is a load from memory. The five columns of opening state are vectors too, and the vintages
  a contract in force brings an array of them, `ppb_vintages_array`, by position and age.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column a
  formula uses into the number it selects, for every point at once: the sex into
  `sex_code`, the row of the mortality table it selects; the guarantee into the flag
  `is_gross`; and the scenario into `scenario_code`, the row of its path, the paths numbered
  in the order their file first names them. Each decodes as `Euro_FR_S` reads the column,
  which a test holds on every value a column can hold, and what a vector cannot hold is
  refused (below). `policy_id` selects no number: it is a label.
- **Tables indexed by integers.** The mortality table is `mort_table_array`, by sex and
  attained age, and the two rates of the paths `r_fin_array` and `ref_rate_array`, by path
  and financial year, each row held from its own first age or year, so that the index is the
  age or the year less the first: sized by the rows the file holds, one an age or a year
  without a gap, neither pads the keys below its first, so that a table moved whole to far
  ages is no wider. The surrender rates are `lapse_table_array`, by policy year, padded at
  year 0. The padding holds NaN, there, past the last key of a shorter row, and in the
  vintages' array at age 0 and on every contract not in force, and nothing reads it: the one
  cell that reads each array bounds its key first, `mort_rate` at `omega_age` and
  `lapse_rate_base`, `r_fin` and `ref_rate` at the table's or the path's last, as
  `Euro_FR_S` does, and in a month or a year on the books alone, `proj_len()` having held
  the point's age and `Data` its path to the first.
- **Codes.** A timing or a kind, which `Euro_FR_S` spells as text, is an int Reference named
  as the text: `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2` and `AFT_DECR = 3`, the count's
  four instants, then `BEF_PREM = 4`, `AFT_PREM = 5`, `AFT_WD = 6` and `AFT_INT = 7`, the
  account's, each in the order of the month; and `DEATH = 0` and `LAPSE = 1`. A call reads
  as before, less the quotes: `av_pp_at(t, AFT_WD)`. A string argument would give the cell a
  dictionary for a cache, where a code indexes a C array, so codes are numbered from 0
  without a gap, and the timings are one family, so that no number means two of them.
- **The PPB's vintages, by age.** `Euro_FR_S` names a vintage by the financial year `v` it
  was carried in, which for one carried before the valuation date is negative, and no C
  array has an element there. So the ledger is keyed by the age `a = y − v`, as the file and
  `ppb_vintage_pp_init(a)` are: `ppb_vintage_pp(y, a)` is the balance at the opening of year
  `y` of the vintage `a` years old, and `ppb_vintage_release_pp(y, a)` what the year draws
  on it. A vintage a year old is the dotation of the year before; one of 8 is due out by the
  year's end; and the ninth age is what a release left of the oldest, 0, which
  `check_ppb_clock()` reads. `Euro_FR_S` sums the vintages past their clock there, and finds
  every one of them 0 past the ninth year too.
- **The claims' total, a code of its own.** `Euro_FR_S` totals the two kinds as `claims(t)`,
  its `kind` defaulted to `None`, with Python's `sum`. A default compiles as a keyword
  parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)`, `ALL = 2`, which the refusal of a cash flow that is no number reads. Of
  two terms the plain sum is `sum`'s, to the last bit, which a test holds.
- **The sums, written out.** `Euro_FR_S` takes three sums of more than two terms with `sum`
  over a generator, which a compiled cell would run as a Python object: the year's mean
  account, `pm_avg_pp`, over its twelve months; the ledger's total, `ppb_ledger_pp`, over
  the vintages; and what the older vintages give of a release, in `ppb_vintage_release_pp`.
  Each adds the same terms in the same order in a loop compensated as `sum` compensates
  floats from Python 3.12, Neumaier's improvement of Kahan's summation, and returns
  `Euro_FR_S`'s number to the last bit, which a test holds by `float.hex` on every twin. On
  Python 3.11, whose `sum` adds left to right, `Euro_FR_S`'s sums part from these in their
  last bits: the mean account of one year on its point 9, and the ledger on its points 6 and
  8, by 2.2e-16 relative at the most. Two residuals that are roundings about zero part with
  the mean account, by at most 5.7e-14 of a euro, so the twin identity gives each a floor
  there and nowhere else; and the bit tests skip there, naming Python 3.11.
- **References computed with are floats.** `proj_years` and `omega_age` are whole numbers
  shipped as floats, `40.0` and `120.0`, since a formula reads them: compiled, an int is a C
  `long long`, which cuts a value that is not whole as it is set, and 40.5 years would run
  as 40 without a word, where a float holds it for `proj_len()` to refuse, by name, in both
  engines. An int Reference reaches nothing but a refusal: `issue_age_min`,
  `proj_years_max`, and `Data`'s `future_horizon_mth`.
- **Python calls, two a point.** No formula outside the reporting cells and the checks calls
  a Python builtin outside its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and
  `range`, which Cython turns into C on C numbers, and every `int` is of a C integer, an
  element of an int64 vector, but two: `proj_len()` and `mort_age_cap()` each take the whole
  number of a Reference that is a double, by Python, once a point.
- **Reporting cells stay Python.** `model_point()`, the four label accessors and the four
  reports return a table row, a column's own value and DataFrames, for a reader, for
  `run_sec.py` and for the comparison with `Euro_FR_S`. No other cell calls them, so they
  cost the projection nothing. `sex()` and `guarantee_form()` validate their column, as
  `Euro_FR_S`'s do, and `scenario_id()` is one of the paths' names, so each returns text or
  raises, and compiles to `str`. `policy_id()` returns a column that may hold a number, and
  `spec_sec.py` declares it a Python object. The eight checks compile to C, each a `bint`.

The `Data` docstring lists its 34 vectors, arrays, extents and counts, each with the column
or file it comes from. The nine readers stay Python, returning DataFrames and a path, and no
compiled cell of `Projection` reads one but in the words of three refusals, which name the
sex. Every other cell of `Projection`, 122 of its 131, returns a C `bint`, `long long` or
`double`, and caches a single value, or a C array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 482 by `t`, of `double`, `long long` or `bint` | the 42 cells of `t` alone: the account, the floor and the two ledgers, every count, rate, amount and cash flow of a month; the clocks, their years and the attained age; the checks' residuals by month; and the flags `is_active` and `is_anniv` |
| a C array of 482 by 8 | `pols_if_at(t, timing)`, `av_pp_at(t, timing)`, `av_at(t, timing)`, `claim_pp(t, kind)` and `claims(t, kind)` |
| a C array of 41 by financial year | the 35 cells of `y` alone: the two accounts and the participation, the PPB, its ledger and what moves it, the rates of the `taux servi`, the year's amounts, the paths' two rates, `inflation_factor` and the checks' residuals by year |
| a C array of 41 by 10 | `ppb_vintage_pp(y, a)` and `ppb_vintage_release_pp(y, a)` |
| a C array of 12, and one of 10 | `prem_wt_mth(k)`, by month of the year; `ppb_vintage_pp_init(a)`, by age |
| one `bint`, `long long` or `double` | the 36 other cells without a parameter: the point's numbers, flags, codes and opening state, the ends of its frame, and the eight checks |
| a Python object, or `str` | the 9 reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the four reports and
the eight checks on every committed point, and then the cells no report reaches, or few
points do: `model_point()` and the four label accessors, which only a reader asks for;
`point_id()`, which only a refusal names; `avance_on()`, which no formula asks, `Data`
refusing a point that elects one; `ppb_vintage_first()`, the year of the oldest vintage,
where the ledger is named by age; the account's ladder within the month, `av_pp_at` and
`av_at`, since the account takes the month's movements in one step; the count at `AFT_DECR`
and the claims at `ALL`; `check_ppb_roll_fwd_resid`, whose check asserts its two terms
apart; the PPB a contract not yet in force is attributed, read on three points alone; and
`Data`'s two readers of tables whose arrays the formulas read instead. The run takes the
committed points alone: the export reads the CSVs of the directory the build is made in,
which in place is the product directory. They leave branches untaken: a withdrawal the
balance caps, an account it empties, a guaranteed rate the insurer tops up, a charge the
account bears, the caps, and a power or a cash flow past the largest float. That still types
every cell, because every branch of a cell returns the one type its others return, an amount
a float in every branch, `0.0` off the books, and on points that take those branches the
compiled model computes modelx's numbers (above). The sample also raises the recursion
limit, which modelx raises and its export does not (*What a compiled run needs*, below).

`spec_sec.py` gives the length of each C array, one per parameter name, and each covers the
furthest argument a cell is called with on a point the contract allows, in its frame and in
the month after it. The contract is one Reference, `proj_years_max`: a frame longer than 40
financial years is refused, and it runs from the valuation date on every point, so how late
a contract may be issued bounds no cache, and nor does an age, which indexes `Data`'s arrays
alone.

| Parameter | Size | Derivation |
|---|---|---|
| `t` | 482 | `12 × 40 = 480` months, `t = 0 … 479`; the month after the frame, 480, where the last month's roll-forwards read the count and the balance; and 481, which the residuals and the exit charge asked at 480 read |
| `t` with `timing` | 482 by 8 | the eight codes of the count and of the account |
| `t` with `kind` | 482 by 8 | the three codes, `ALL` the last, held as wide as the timings |
| `y` | 41 | the 40 financial years, and the one the month after the frame opens, whose opening PPB, ledger and clock the last year's close is held to |
| `k` | 12 | the months of a financial year |
| `a` | 10 | the ages 1 to 8 a contract brings, and 9, the first past them, which `ppb_vintage_pp_init` refuses in both engines alike |
| `y` with `a` | 41 by 10 | the ages 1 to 9, the ninth what the clock's check reads |

None has headroom: an argument past its array raises `IndexError` rather than reading the
wrong memory, and a longer `proj_years_max` needs `t` and `y` recomputed and the model
rebuilt. A test asserts each size is still its derivation. The caches of `t` by a code
share one width: Cython's unpickle code converts them with one function, so a second width
would be refused by gcc 14 and write past the narrower array under others (USLIB-SEC-PLAN.md
§7.2). One return type is given, `policy_id()`'s, `object`: the column may hold a number.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `s` in `mort_rate(t)`, stays a Python object, though the cell is
typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every decrement
here, is a complex power, which gcc computes with `cpow` rather than `pow`, and its last
bits can differ from Python's; and gcc fuses a multiply and an add where the target has the
instruction, one rounding where Python rounds twice. The tool's docstring has the detail,
and uslib's [`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. The compile tests hold each directive in the module's
first line, and a static test holds the tool's line to the two and no other:
`cdivision=True` would make `//` on C integers truncate where Python floors, which only a
full sweep would meet, through `duration(t)` before point 20's issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of
498,680 bytes, the type's basic size, which holds every cell's cache, and deleting it,
`del model.Projection[idx]`, frees nothing by itself: an ItemSpace sits in reference cycles,
and only Python's cyclic collector frees it. That is why `run_sec.py --block` collects after
each release, in its frame pass and in its projections (*Run it*, above), and a test runs
the compiled runner on the committed points and finds no ItemSpace but the base alive after
each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised: the deepest call the contract allows runs under a limit of 22. What it needs is
stack. The deepest are a cold `net_cf(480)`, in the month after the frame, and the claims'
total there, which stand on the chain of the count: 480 months back to `t_entry()`, one cell
a month and at most 17 more in modelx, which a test holds, on a contract in force, on the
drawdown and on one issued 120 months on. Compiled with MSVC, each runs on a thread of
192 KiB and not on one of 128, and so does every other chain's head, the account's, the
floor's, the ledgers', the exit charge's base and the PPB's; Windows reserves a thread's
stack in steps of 64 KiB, so no size between measures the need more closely, and of the
stack `net_cf(480)` commits 156 KiB, the deepest of them. A test runs every chain's head at
the longest frame in a thread of 1 MiB, the stack Windows gives a program's main thread
unless the program is linked for more, and again on the main thread, which is where
`run_sec.py --cython` runs. gcc's frames differ from MSVC's, and the `cython_fr` CI job,
which runs the test on Linux and on Windows, is the check on them. The export recurses in
Python instead: `net_cf(480)` needs a recursion limit of 1,018 there, and the reports and
checks, which run in ascending `t`, 54 from a script's top level, so `sample_sec.py` sets
5,000.

### What it refuses

What modelx refuses of a table, a point or an assumption, the compiled model refuses with
the same message. On a model just imported, where every Reference is set (*Building it*,
above), the two part on three things, each said below: an argument outside a cache, a finite
argument that is not a whole number, and a Reference its C type does not hold as it was set.
modelx raises its `FormulaError`, which quotes the error; compiled, the `ValueError` itself
propagates. A test holds the in-force suite's refusals to modelx's, compiled, message for
message, on an extract labelled otherwise than by position: each malformed row of the table
and of the vintages, each assumption table a reader cannot read, each point the frame
refuses, each Reference off its domain, a cash flow that is not a finite number, a vintage
no contract brings, a code no cell takes, and what the vectors cannot hold.

A message prints each Reference as the compiled model holds it: a rate, an amount or a
factor as a float, and a bound that is an int as an int. So a rate written as an int, 2, or
a bound written as a float, 57.0, gives one message in both engines, which a test holds for
each Reference a refusal prints. The two bounds of the contract, `issue_age_min` and
`proj_years_max`, and `Data`'s `future_horizon_mth` are ints, C `long long`s compiled.
modelx refuses one that is not a whole number below `2**53`, by name, the two on every point
and the horizon in `Data`; the compiled model raises as NaN, an infinity or a number past
the C type is set, naming nothing, before anything computes, and truncates a float as it is
set: `issue_age_min` 57.5 runs compiled as 57, and the horizon 12.5 as 12, which modelx
refuses by name. A test holds what the compiled model does as each is set. No formula but
the refusals reads a bound, so it changes no number of a point both engines accept. So set
each bound as a whole number.

- What `Data` cannot decode or hold, naming every point at fault: a `point_id`, an age, a
  year or a duration that is not a whole number, or is `2**53` or more in size, which an
  int64 vector cannot hold and numpy would cast without a word. A key written as a float, an
  age `58.0`, is read by its value, as `Euro_FR_S`'s lookups match it, and an assumption
  table's key `2**53` or more in size is refused, naming the file, the column and its lines.
- A vintage of an age no contract brings, by `ppb_vintage_pp_init`, `point_id 1: a contract
  brings PPB vintages 1 to 8 financial years old, not 9`, where the reader's lookup raised
  `KeyError`.
- A power past the largest float, which Python's float power refuses with `OverflowError`
  where C's `pow` gives an infinity: `inflation_factor` calls Python's own power where its
  own is infinite from a finite base, so that the compiled model raises the platform's
  message as modelx does (uslib's *Record — M22* form), rather than carry an infinity on.
  Only an input far outside the product reaches it, an inflation of 1e10 from the year
  `y = 31`; a test does. From a base that is not finite, which `proj_len()` refuses, the
  power the cell gives when it is asked alone carries the NaN or the infinity on in both
  engines, as `Euro_FR_S`'s does.
- A cash flow that is not a finite number, by `net_cf`, naming the point, the month, the
  premiums, the claims, the withdrawals and the expenses: amounts past the largest float,
  which `Euro_FR_S` reports as an infinity or a NaN. A check fails where the account, the
  PPB or the count comes to hold one; no check reads the expenses, or the net flow.
- A timing or a kind no cell takes, by the cell, as `Euro_FR_S`'s are: `invalid timing`,
  `invalid kind`. A cell of the count takes none of the account's timings, nor the account's
  the count's.

No formula divides by a number that can be 0: the rates are struck on a base above
`depletion_threshold` alone, and the PPB of a contract not yet in force is split in the one
to eight vintages `Data` holds it to.

An argument outside a cache raises `IndexError` in the compiled model alone. modelx answers
0 where the month or the year is off the frame, `net_cf(482)`, `net_cf(-1)` or `ts_net(41)`,
and for an age the ledger does not hold, `ppb_vintage_pp(0, 10)`; computes the policy clock,
`duration_mth(482)`, the weight `prem_wt_mth(12)` and the factor `inflation_factor(41)`, and
what reads past its cache from an argument inside it: the ratchet's residual in the year the
frame closes into, `check_cliquet_resid(40)`, which reads the ledger twelve months on, and
at month 481 `check_av_roll_fwd_resid`, `check_pols_roll_fwd_resid` and `fee_exit_pp`, which
read the month after; and refuses a code past the arrays' width, `pols_if_at(0, 8)`, and
`ppb_vintage_pp_init(10)`, in its own words. An `idx` past the last row is refused in both,
with an `IndexError` at the first read of a vector, and `Projection[-1]` reads every vector
at its last element in both, so it is the table's last point, under that point's own
`point_id()`; the compiled refusal test holds both against modelx.

A finite argument that is not a whole number is cut to one, toward 0, as it is passed to the
compiled model, where each is a C `long long`: `net_cf(1.5)` and `ts_net(0.5)`, on which
modelx raises `IndexError`, are `net_cf(1)` and `ts_net(0)`; `av_pp(0.5)`, which modelx
answers with 0, is `av_pp(0)`; `claims(0, 1.5)`, which modelx refuses as a kind it does not
take, is the surrenders; `duration_mth(1.5)`, which modelx computes, is `duration_mth(1)`;
and `Projection[1.5]` is the table's second point, where modelx raises `IndexError`. And a
Reference is held in its C type whatever it is set to: a rate set as a numpy `float32` is
held in double precision, where modelx computes with it in single, as `Euro_FR_S` does, and
their numbers part, `mort_be_factor` so set among them, but for `expense_inflation`, which
is raised to a power and read in double in both; and a file's name set as a `pathlib.Path`,
which modelx reads, raises `TypeError` as it is set. So pass whole numbers, set a rate as a
Python number, and name a file by a `str`. The same tests hold what the compiled model does
with each.

An annual death rate above 1 and a surrender rate above `lapse_cap` are not refused but
capped, in both, as `Euro_FR_S`'s are, and a compile test holds the two engines equal on
points where each cap binds, and where every other bound of the product does.

### Speed

`python tools/bench_sec_cy.py frlib/assurance_vie_euro` builds the model into a temporary
directory and times one block run on three engines: modelx, the export and the compiled
model. Each engine runs the committed table repeated, in a process of its own, as
`run_sec.py --block` runs a block, each point projected and then released. `net_cf` is
`net_cf(t)` summed over the frame, the projection alone, as `basiclife/BasicTerm_SC` is
timed on its `pv_net_cf()`; `result_cf` is the report `run_sec.py` prints, which builds a
DataFrame for each point. Each run of the tool takes the fastest of three runs of each
engine and loop. The tool was run three times, on a build of its own each time, and each
time below is the median of those three, with their range beside it:

| Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak memory |
|---|---|---|---|---|
| compiled | 6,006 | 0.416 ms (0.393–0.428) | 0.870 ms (0.859–0.906) | 78–79 MB |
| export | 609 | 6.22 ms (6.09–6.45) | 7.04 ms (6.92–7.20) | 76 MB |
| modelx | 126 | 152 ms (151–158) | 164 ms (153–171) | 116–117 MB |

On `net_cf` the compiled model runs 15 times its export (14.9 to 15.5 over the three), and
on `result_cf`, where building the DataFrame takes about half of its time, 8 times (7.9 to
8.2); it runs 369 times modelx on `net_cf` (362 to 386) and 189 on `result_cf` (176 to 191).
The release keeps a block flat: the compiled model's peak grew by 0.8 to 0.9 MB over its
6,006 points, where modelx's grew by 24.6 to 24.7 MB over its 126. Reading the five files
and building every `Data` vector and array for those points took 0.037 s, and asking every
point for its frame, the runner's first pass, 0.052 s. Every engine, loop and run summed
`net_cf` over a copy of the table to the same −34,591,835.42, to 1e-9 relative.

Measured on 2026-12-29 on a desktop otherwise in light use, an Intel Core i7-12700KF of 12
cores and 20 logical processors. Eight of the cores are fast and four slow, where a Python
loop takes 1.8 times as long and where Windows may keep a process that runs in the
background, so every process was held to the eight, processors 0 to 15. Windows keeps no
load average, so what else ran was sampled every 2 s instead: over the three runs the
machine was 13 to 18 % busy, 5 % of it one engine's process, and the processes that were not
the tool's took 5.1 to 9.1 %, other Python scripts, a browser, a file synchroniser and the
antivirus scanner the most. Windows 11, Python 3.13.18 and MSVC 14.37, with modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.1, numpy 2.5.4 and pandas 3.1.1.

## Tests

- **The twin identity.** `tests/test_model_conventions_fr.py` holds point 9, the one
  `Euro_FR_S` issues at its valuation date, to `Euro_FR_S` in every cell at every argument
  its own sweep evaluates, to 1e-9 relative with no absolute floor.
  `tests/test_assurance_vie_euro_fr_sec.py` holds all eleven, bit for bit, `pols_if_init`,
  `model_point` and, in force, the cells that say how old the contract and its vintages are
  aside. So `Euro_FR_S`'s worked example, which `tests/test_assurance_vie_euro_fr.py`
  asserts, holds here with no number restated. The kinds and the timings are compared as
  the codes of the same names, each vintage at the age its year makes, and `Euro_FR_S`'s
  claims total, `claims(t)`, with `claims(t, ALL)`. On Python 3.11, whose `sum` adds left to
  right, two residuals that are roundings about zero, the ratchet's and the allocation's,
  are compared at an absolute floor of 1e-9 (*The compiled model*), which a test holds to
  where `sum` adds so and to those two cells; and the eleven twins, and the contracts of
  *The two dates*, as the splice is, below.
- **The splice**, in the same module, as are the rest: each point of `Euro_FR_S` restated in
  force at years 1 to 9, 16, 20, 30, 35, 36 and 39, about its tax step, its three dotations,
  each forced release, the start of its withdrawals and the end of its PPB, and point 10 at
  45, its floor below 0, continues the S projection in every cell and in its three reports.
  A core of 23 of the 223 splice cases and 6 of the 9 future ones runs by default, and the
  full grid with `FRLIB_SEC_FULL=1`; a test asserts that the core reaches every branch,
  opening column, vintage age and side of every `min` and `max` the full grid does.
  Inflation is 0 in both models, and what is shipped too low to bind binds: a mortality
  factor of 1.25, a dynamic surrender slope of 60, paths and a lapse table that step every
  year. `depletion_threshold` is 0 here, `Euro_FR_S`'s rule, and a row in force whose
  account runs out is compared up to the close that finds it empty (above). Five variants of
  S's points, in a copy of S's table that is never committed, reach what S's own cannot: a
  guaranteed rate of 2% the insurer has to top up, a withdrawal capped at the balance, new
  business that draws, an account the fixed charge outweighs, and one on the `garantie
  nette` that bears its management charge until its withdrawals leave less than that.
- **The comparison itself.** Every cell is compared to 1e-9 relative with no absolute floor,
  but the checks' residuals, whose value is 0, and the eight cells an emptied PPB leaves its
  dust in, a few 1e-13 of either sign, which are held to 2e-11: a test shows that both sides
  of every pair that floor lets pass are dust, another that the comparison sees an error of
  1e-10 of a euro in a cell that floor does not cover, and a third that a row opened on
  balances a unit in the last place off is still `Euro_FR_S`'s.
- **The two dates.** The anchor cell, the low path, the new-business point and the drawdown
  valued 1, 6 and 11 months into a policy year have the account, the PPB and the rate of the
  same contract valued on its anniversary, bit for bit, and in each month S's own rates of
  the policy year that month falls in.
- **Future new business**: issued one, two and ten years after the valuation date, a point
  is the S projection moved on, with zeros before issue and no table read there.
- **History**: each of the five columns, and the vintages, is read on a state S reached
  under other References than today's, beside the same row holding what S would restart, or
  reach under today's, and the cell it opens holds it; and the product, written out month by
  month in the test alone, with every year closed at the assumptions of then and every one
  from the valuation date at today's, agrees with the model on points in force when each
  Reference, each table and each term of the contract is changed in turn, when all are, when
  the paths earn nothing and leave most of the charge to the account or to the insurer, and
  when four terms are changed that empty the account, years before the frame ends.
- **How it computes**: on every row of the splice's grid no cell is called at a negative
  month, year or age, none on the books reads a month or a year before issue, none reads
  beyond `t + 1` but the dynamic term, and none raises. Every point's reports run under a
  recursion limit of 40, which a recursion backward over the frame would exceed; and each
  chain, called cold, runs one cell a month and at most 17 more, and no cell it recurses
  through builds text, whose code a compiled frame would hold at every level.
- **Counts**: the roll-forwards close; multiplying `policy_count` by 2.5 multiplies every
  flow and moves no per-policy value; a point restated a year on from what this model
  carries continues its own flows; and the checks close on ten million policies.
- **Validation and regeneration**: each malformed row of the model point table and of the
  vintages, and each assumption table a reader cannot read, is refused with its whole
  message, on an extract's labels too and whichever cell of `Data` is asked first, each
  rule at the next value past what it accepts; each table is read at the edges its rules
  accept; each Reference is refused at the nearest value outside its domain, at NaN and at
  the infinities, and accepted at its edge; every state `Euro_FR_S` reaches, on the shipped
  inputs and on the splice's, is accepted in force, as an administration holds it, each
  credit, levy and charge rounded to the cent since issue, and with the full grid to the
  last digit; and the three committed files are what `Euro_FR_S` generates.
- **The checks themselves**: each closes on contracts of a cent and of a thousand billion
  euros; holds its residual to the tolerance it states, a thousandth inside and a thousandth
  past it; fails where any number it reads is NaN, or where the amount its tolerance is a
  share of is infinite, in numpy's single precision as in double, beside which no formula
  meets a bound bare; and fails where what it guards is broken, with the checks that read
  the same number and no other.
- **An emptied account**: on two contracts a cent on the opening balance moves the flows by
  cents; a base at the threshold is credited nothing, and one a float above it in full.
- **The product's own facts**: the two caps; expense inflation from the valuation date;
  every cell's value off the books; the block; an extract without the generator's columns,
  labelled otherwise, and a table without `policy_id`; `run_sec.py`'s numbers, and where it
  stops; what the source's computed cells may hold; the docstrings, read through docutils as
  the docs build reads them; the columns this page names; and the shared input tables.
- **The C step's representation**, in modelx, in seconds: `claims(t, ALL)` is `Euro_FR_S`'s
  total by its bits in every month of every twin; the three sums, the year's mean account,
  the ledger's total and what the older vintages give of a release, are `Euro_FR_S`'s by
  their bits on every twin and on a contract whose first year draws on all eight vintages,
  each taken in its order, each bit test skipped on Python 3.11, whose `sum` adds left to
  right; every value each text column can hold decodes as `Euro_FR_S` reads it, from files
  that hold the paths in no sorted order and the women before the men, and each label is
  `Euro_FR_S`'s value of its column on a table whose policies are named by numbers; each
  padded array holds NaN where no file does and nowhere else, and no reader reads one there;
  the arrays of ages and years are held from their first, so that on tables moved whole by
  `2**40` they are the shipped arrays and the first point is refused by name; each `Data`
  vector is the int64 or float64, of the shape and from the column or file, the `Data`
  docstring's table states, and each code the value the `Projection` docstring's *Codes*
  states; each cell without a parameter returns a Python number, and a float Reference set
  to an int changes no cell's type; `spec_sec.py`'s sizes, which this page's tables state,
  and `sample_sec.py`'s recursion limit are what their comments derive; the runner rebuilds
  in place exactly when a source is newer than its build, stops where the build fails or its
  package is not compiled, and collects each point it releases in both its passes; a cash
  flow that is not a finite number is refused in its month, and a vintage no contract brings
  and a code no cell takes are refused; and expense inflation past the largest float raises
  what `Euro_FR_S` raises, and from a base that is not finite returns what it returns. And
  `tests/test_compiled_conventions_fr.py`, on every compiled model of the library, without a
  compiler: each computed cell returns one Python type at every argument the compiled
  comparison calls it with, none builds a text but to raise, and `sample_sec.py`, run on the
  model's export, gives every cell a value.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and at
  every code, year and vintage, on the committed points, on the splice grid, inside a policy
  year, at the longest frame and the oldest ages, where each bound decides, on either side
  of the threshold, on contracts of a cent to a thousand billion euros and past the largest
  float, and on keys written as floats, bit for bit on x86-64; the arrays of ages and years,
  on tables moved whole by `2**40`, and each label, on policies named by numbers and on a
  table without their column, are modelx's; every case the in-force suite refuses it refuses
  as modelx does, message for message, and it raises `IndexError` past its caches and past
  the table's last row; an int Reference set to NaN raises `ValueError`, and one set to an
  infinity `OverflowError`, as it is set, naming nothing, and one set to a value that is not
  whole is truncated, as an argument is; the deepest cold call of every chain at the longest
  frame runs on a stack of 1 MiB and on the main thread; a Reference set late clears no
  cache; and `run_sec.py --cython` prints what modelx prints, collecting each point in both
  its passes. A test with no compiler holds every C4 comparison's `also` to the codes, the
  years and the vintages each cell takes in modelx, row by row.
- **The fingerprint**: every committed point's `result_cf()` and `result_pols()` in brief,
  frozen as the in-force step left them, before anything was changed to compile, which every
  later version must reproduce, the compiled model by computing what modelx computes.

```bash
python -m pytest tests/test_assurance_vie_euro_fr_sec.py -q
# the full grid
FRLIB_SEC_FULL=1 python -m pytest tests/test_assurance_vie_euro_fr_sec.py -q
python -m pytest tests/test_model_conventions_fr.py -q -k Euro_FR_SEC
python -m pytest tests -q -m cython                     # frlib's compile tests alone
```

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[R15]: #frlib-assurance_vie_euro-r15
[R5]: #frlib-assurance_vie_euro-r5
[REG-R16]: #frlib-reg-r16
[REG-R23]: #frlib-reg-r23
[std]: #frlib-std
<!-- END generated citation links -->
