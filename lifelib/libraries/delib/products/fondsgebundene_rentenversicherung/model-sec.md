# In-Force Implementation Notes

**Status:** Draft, 2026-12-23. `FRV_DE_SEC` is [`FRV_DE_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there and policies to be written in the ten years after it, as lifelib's
`basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`.

> **This is a mechanics demonstration, not a pricing, reserving or disclosure result.** The
> model is `FRV_DE_S` on another time axis, and it reads `FRV_DE_S`'s assumption tables in
> place, every assumption unchanged: the contractual mechanics are sourced, and the levels
> of the charges, the lapses, the expenses and the fund's return are almost entirely
> **[std]** standardizations, as [`model.md`](model.md) sets out. Replace them with company
> data before drawing any conclusion from the numbers. Nothing here is an
> *Effektivkostenquote* or a PRIIPs performance scenario.

## Run it

```bash
python products/fondsgebundene_rentenversicherung/run_sec.py              # point 1, new
python products/fondsgebundene_rentenversicherung/run_sec.py 17           # in force
python products/fondsgebundene_rentenversicherung/run_sec.py --block      # all, summed
python products/fondsgebundene_rentenversicherung/run_sec.py 17 --cython  # compiled
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves is committed, and `.gitignore`
covers it.

Three lines to the same thing for point 17, from this directory:

```python
import modelx as mx
model = mx.read_model("FRV_DE_SEC")
model.Projection[16].result_cf()     # point 17, the table's seventeenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does: `Projection[16]` is point 17, and its `point_id()` says so. `result_cf()` has
`FRV_DE_S`'s nineteen columns with one row per month from the valuation date, `t = 0 …
proj_len() − 1`; `result_fund()` sets out the unit fund and the rates behind it, in
`FRV_DE_S`'s thirteen.

## Two clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and `proj_len()` is the
  number of months from the valuation date to *Rentenbeginn*.
- **`duration_mth(t)`, the policy clock**, counts policy months from issue:
  `duration_mth_init() + t`, with `duration_mth_init()` read from the model point, the
  policy months begun before the valuation date. It is `FRV_DE_S`'s `t`, and the contract
  runs on it, through `policy_year(t) = duration_mth(t) // 12 + 1` and `age(t) =
  entry_age() + policy_year(t) − 1`.

Point 17 is 40 months in force: at `t = 0` it is in policy year 4, at attained age 28, and
its frame has 464 rows. Point 6 is 96 months in, and `FRV_DE_S` runs the same policy from
its month 96 to its month 443, in rows labelled so; here they are rows 0 to 347. Point 23 is
point 9's contract issued three months after the valuation date: it is on the books from
`t_entry() = 3`, rows 0 to 2 are zeros, and its frame has 387.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the cycle of the premium, which starts at issue, its term and its *Beitragsdynamik*; the *Beitragsfreistellung*, the *Zuzahlung* and the *Teilentnahme*; the months the acquisition charge is spread over; both mortality rates; the lapse table with its tax step; the *Ablaufmanagement* glide; and the last month, in which nobody surrenders | the fund's return and TER, at `scenario_year(t) = t // 12 + 1`; expense inflation, `1.02 ^ (t / 12)` |

**A return path is the market's.** `fund_scenario_table.csv` keys its paths by year, and
`FRV_DE_S` reads year `k` in the contract's own policy year `k`. In a block of policies of
every age that would give each its own market. Here year 1 of a path is the twelve months
after the valuation date for every point. Points 12 and 22 are one contract on the `stress`
path, issued at the valuation date and thirty months in force, and both lose a fifth of
their unit price in their first twelve rows. The price point 22 opens at comes from a
projection that had the fall behind it. Nothing here ties the two together: an opening price
is data, and the path after it an assumption.

Expense inflation runs on `t` too, so the maintenance expense is in valuation-date euros for
every point alike; `FRV_DE_S` inflates it from issue. Because row `t` is the same month for
every point, the frames of a block line up and sum row by row, which is what `run_sec.py
--block` prints:

```python
import pandas as pd
frames = [model.Projection[i].result_cf()
          for i in range(len(model.Data.model_point_table()))]
block = pd.concat(frames).groupby(level="t").sum()
```

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `FRV_DE_S`'s columns but
two, and in their place the two of `basiclife/BasicTerm_SE`:

| Column | Measured at | Meaning |
|---|---|---|
| `policy_count` | the start of month 0 for a point in force, before any event of the month; the issue month for any other | the policies in force at the valuation date, or the policies issued; not necessarily whole |
| `duration_mth` | the valuation date | the policy months **begun before** it: positive in force, 0 for a policy issued on it, `−k` for one issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 |

Month 0 is the policy's first month to begin on the valuation date or after it. A policy
whose tenth anniversary is the valuation date is 120, and pays its eleventh annual premium
in month 0; one whose tenth anniversary was two weeks before it is 121, and has paid it; one
issued two weeks before it is 1, its first premium and its acquisition cost behind it.

Three columns are what a policy in force brings with it, per policy, before any event of
month 0. They are `FRV_DE_S`'s own, and each opens the cell it is named for:

| Column | What it is | On a policy not in force |
|---|---|---|
| `unit_price_init` | the *Anteilspreis* at the valuation date | the price at issue, 100.00 € on the shipped points |
| `units_init` | the *Anteileinheiten* the policy holds; 0 once its charges have used up its fund | 0 |
| `cum_prem_init` | the gross premiums it has paid, any *Zuzahlung* among them: what the *Beitragsrückgewähr* returns, and what the dynamic lapse compares the fund with | 0 |

**The acquisition charge already paid is no column.** The instalments a policy still owes
follow from its policy month: point 14, a year in force, pays 30.00 € to month 47 and
nothing from month 48, and point 17 its fifth and last annual instalment, 630.00 €, in month
8. No cash flow asks what was paid before. `cum_charge_acq_pp(t)`, the ledger, counts from
the valuation date on, as `FRV_DE_S`'s does on point 6.

**`prem_pp` is stated at the level of policy year 1**, as in `FRV_DE_S`, and the
*Beitragsdynamik* takes it to today's. Point 21 states 150.00 € and is billed 179.11 € in
month 0, its seventh policy year at 3 per cent. The *Beitragssumme*, the base of the
acquisition charge, is struck on the stated level.

`FRV_DE_S`'s `pols_if_init` is `policy_count` here, and its `duration_init_m` is
`duration_mth`. For a policy in force the columns carried over mean what they mean there:
`entry_age` is the age at **issue**, `prem_term_y` counts from issue, and `pup_month`,
`topup_month` and `wd_month` are policy months, whichever side of the valuation date they
fall on.

A column no cash flow of a point reads is not asked for there. It may be blank, and whatever
it holds is not refused:

| Column | The points that read it |
|---|---|
| `prem_term_y` | those with recurring premiums, `laufend` |
| `pup_month` | `laufend`, until the paying term is over |
| `prem_mode_months` | `laufend`, until the premiums stop |
| `prem_pp` | those with an instalment, or the *Einmalbeitrag*, still to pay |
| `dynamik_rate` | `laufend`, with an instalment still to pay |
| `db_pct` | those whose death benefit is a multiple of the fund, `pct_fund` |
| `sum_assured` | those whose death benefit has a fixed minimum, `sum_assured` |
| `topup_amount`, `wd_amount` | those whose *Zuzahlung* or *Teilentnahme* is still to come |
| `cum_prem_init` | those whose death benefit returns the premiums; and every policy in force where `lapse_dyn_beta` is above 0 |

Where `cum_prem_init` is left blank, `cum_prem_pp` is blank in `result_fund()`, and no other
column is.

`Data.model_point_table()` checks the whole table as it is read, and names every point at
fault: a column missing; a number that is not one its column can hold, a rate or a multiple
given in per cent among them; a paying term longer than the *Aufschubzeit*; units or
premiums paid on a policy that is not in force; and a policy in force whose death benefit
returns premiums it is said not to have paid. An administration extract needs none of the
three columns the generator adds, `row_kind`, `source_policy_id` and `source_mth`, which no
formula reads.

## What a policy in force keeps, and what of today reaches it

**Its tariff is its own, by name.** `charge_id` and `rentenfaktor_id` name the charge scale
and the *Rentenfaktoren* the contract was written on, so new business on new terms takes an
id of its own in `charge_table.csv` or `rentenfaktor_table.csv`, and moves no policy in
force. Editing the rows of an id moves every policy written on it.

**The first-order death table is not.** `mort_table.csv` is one file keyed by age alone, so
a new table moves the *Risikobeitrag* of the policies in force with that of new business. A
company whose tariffs stand on different tables needs a key to tell them apart.

**Its acquisition cost is behind it.** The issue expense and the *Abschlussprovision* fall
on `pols_new_biz(t)`, the policies issued in the month. A policy in force bears neither, and
what it still owes of the acquisition charge recovers a cost already spent.

**Everything else is today's**: the second-order mortality, the lapses, the expenses and the
return path.

**Its yield runs from the valuation date.** `irr_ann()`, `gross_return_ref()` and
`reduction_in_yield()` cover the whole contract on a policy issued at the valuation date or
later. The opening state of a policy in force does not say when its premiums were paid, so
its yield is that of the months it has left: the fund it holds and the premiums still to
come go in, and what it withdraws and the fund at *Rentenbeginn* come out. `FRV_DE_S` treats
point 6 so. The two do not compare. The charges cost point 2's *Einmalbeitrag* 1.23 per cent
a year from issue, and cost point 15, the same contract five years in, 0.82: the 2.5 per
cent taken on receipt is behind it.

## The model points

`model_point_table_sec.csv` is generated by `tools/gen_sec_points.py` from `FRV_DE_S` and
its table, and the tests regenerate it and compare, so no row is typed by hand:

| Points | What they are |
|---|---|
| 1–13 | the twins of `FRV_DE_S`'s thirteen points: twelve issued at the valuation date, and point 6, which `FRV_DE_S` already opened eight years in force |
| 14 | the anchor cell at its first anniversary, inside the sixty months of its acquisition charge |
| 15 | the *Einmalbeitrag* five years in |
| 16 | the half-yearly payer with a death benefit of 110 per cent of the fund, in its last month |
| 17 | the annual payer, 40 months in: between two premiums, on the tariff that carries a *Stornoabzug* |
| 18 | the *beitragsfrei* contract at month 150, thirty months after its premiums stopped |
| 19 | the *Ablaufmanagement* contract at month 200, twenty months into its glide |
| 20 | the contract with a *Zuzahlung* and a *Teilentnahme*, at month 130, between the two |
| 21 | the *Beitragsdynamik* contract at month 77, mid-year, its premium raised six times |
| 22 | the two-year paying term on the `stress` path at month 30, its premiums over |
| 23, 24 | point 9's contract issued 3 months after the valuation date, and the *Einmalbeitrag* issued 14 months after it |

A restated point opens with what S carries into that month, its count among it, 0.725 of a
policy on point 15. From there on its fund, its charges and its claims are S's, but for
point 22, whose path starts again. Its expenses are not: they inflate from the valuation
date, S's from issue.

## Counts and timings

| Instant | `pols_if_at(t, …)` | |
|---|---|---|
| the month opens | `BEF_NB` | what month `t − 1` carried in; at `t = 0`, `pols_if_init()` |
| new business joins | `BEF_DECR` | plus `pols_new_biz(t)`: this is `pols_if(t)`, which weights the row and every charge taken in it |
| deaths have left | `AFT_DEATH` | what lapses are taken from |
| the month closes | `AFT_DECR` | after deaths and lapses; in the last month, those who reach *Rentenbeginn* |

A point in force opens with its `policy_count` and has no new business. One issued at or
after the valuation date opens with none, and its `policy_count` arrives in its issue month
as `pols_new_biz(t)`. Before issue every count and every cash flow is an exact zero, the
fund holds no units, and their price stands at `unit_price_init`.

The fund's four balances inside a month, `av_pp_at(t, …)`, are `FRV_DE_S`'s: `BEF_CHARGE`
after the premium and the month's return, `AFT_CHARGE`, `AFT_WD`, and `BEF_DECR` less the
*Risikobeitrag*. The guaranteed minimum and the *riskiertes Kapital* are measured on the
third, before the *Risikobeitrag* they price, so nothing within a month is circular.

A fund its charges use up stays at zero, and the contract in force: the charges take what is
there, a surrender then pays nothing, and what a death pays above the fund is the insurer's
alone. `FRV_DE_S` does the same, and no shipped point comes to it.

## Departures from FRV_DE_S

On a point issued at `t = 0` for one policy the model computes what `FRV_DE_S` computes, in
every cell the two share, in every month of the frame. Past the frame S's rates and sums go
on as though the cover did, and here they are 0. What differs besides, and where:

| Cell | Here | Why |
|---|---|---|
| `proj_len()` | months from the valuation date; refuses a point at or past *Rentenbeginn*, one whose ages the contract does not admit, and a Reference that is no number | S counted from issue, and projected whatever it was given |
| `pols_if_init()` | the count in force at the valuation date, 0 for new business | `BasicTerm_SE`'s meaning |
| `prem_pp(t)` | the cycle of the premium starts at issue, and an *Einmalbeitrag* falls at issue alone | S starts the cycle again where a point in force opens, and takes the *Einmalbeitrag* there a second time; its one point in force opens on an anniversary and pays monthly |
| `check_acq_charge_resid(t)` | counts the instalments the policy's own calendar puts after the valuation date | the same |
| `fund_return_gross_ann(t)`, `fund_ter_ann(t)` | read at `scenario_year(t)` | the valuation clock |
| `expense_maint_pp(t)` | on `t` | the valuation clock |
| `expenses(t)`, `commissions(t)` | acquisition on `pols_new_biz(t)` | S charged it at its `t = 0` |
| `units_pp(t)`, `unit_price_open(t)`, `pols_if_at(t, BEF_NB)` | each steps from its own value a month before | one cell a month on the C stack |
| `mort_rate_mth(t)` | capped at 1 | past it the count falls below none; no shipped point comes near |
| `fund_return_net_ann(t)` | refuses a return of −100 per cent or less, naming the point | it leaves no price to buy units at |
| `acq_instalments()` | refuses a spread shorter than one payment period, naming the point | S divided by zero |
| `irr_ann()` | rolls the money up month by month, and halves its bracket until no rate lies inside | S raises each flow to its own power, and halves two hundred times |
| `claims(t, ALL)` | the three kinds together | S leaves the sum to the reader |
| the `check_…()` cells | allow a share of the amounts they add | S measures its check of the units against those held as the month opens, none at issue, and rounding alone fails it on a contract a million times the size |

S's `proj_start()`, `duration_init_m()` and `charge_row()` have no counterpart: the frame
always starts at 0, the second is a column this table does not carry, and the third is a row
of the charge scale, whose seven numbers each have a cell of their own.

On the twelve new-business twins the agreement is to the last bit, `irr_ann()` and
`reduction_in_yield()` apart, which agree to 1e-14.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas. Cell by cell, at every argument a full sweep
evaluates, the compiled model computes what modelx computes, bit for bit: on the committed
points, on every row of the splice, at the contract's longest frames and where the caps
bind. The compile tests hold it so on x86-64, and to 1e-12 relative elsewhere.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py fondsgebundene_rentenversicherung                 # in place
python build_sec_cy.py fondsgebundene_rentenversicherung --out /tmp/frv  # with the CSVs
```

It exports the model to `FRV_DE_SEC_nomx/`, which runs without modelx, then compiles that
into `FRV_DE_SEC_nomx_cy/`, whose spaces are C extension types. It needs
`pip install modelx-cython` and a C compiler, and takes about a minute. The result imports
as a package from the directory that holds it, and reads the CSVs beside it:

```
>>> from FRV_DE_SEC_nomx_cy import mx_model as model
>>> model.Projection[16].result_cf()              # point 17, compiled
```

**Compiled, no cache is ever cleared.** An ItemSpace takes the References when it is made
and keeps what it computes until it is deleted, so set every Reference on a model just
imported, before anything is computed, where modelx would recompute.

### What compiling changed, and why

- **Inputs are vectors.** No projection cell reads a DataFrame. `Data` hands each point's
  attributes over as int64 or float64 vectors read at `idx`, and each table as an array
  indexed by the integers that key it, padded from 0 so that the index is the attained age
  or the 1-based year. The cell that reads a table refuses an age or a year outside it.
- **Text is decoded in `Data`.** The premium form, the shape of the *Todesfallleistung* and
  the ids of a tariff and a return path become the numbers they select, and a text that
  selects nothing is refused there, naming every point that carries it. `sex`,
  `kapitalwahl` and `rentenfaktor_id` enter no cash flow, so one the model cannot use is
  refused by the cell that reads it, for its own point, and stops no projection.
- **Timings, kinds and shapes are int References** named as the strings they replace:
  `claims(t, DEATH)`, `av_pp_at(t, AFT_WD)`.
- **The chains run one cell a month.** S's fund went from one month to the next through five
  cells. Here `units_pp(t)` takes the month before's charges off itself, in S's order and to
  its last bit, and `av_pp_at` reads the month's four balances from the units that open it.
- **Sums are loops** and every branch of a cell returns one type, so every cell but the
  reports, `model_point()` and the seven label accessors is a C `double`, `long long` or
  `bint`. Those stay Python: only a reader calls them.

### The sample and the spec

`sample_sec.py` is the run mx2cy types each cell from. It calls every cell on every
committed point, and the labels once more on a copy whose labels are blank, so that they
compile to Python objects and return a blank as modelx does.

`spec_sec.py` sizes each cell's C-array cache from the contract the model's own References
state, `entry_age_min` 18, `annuity_age_max` 85 and `Data.future_horizon_mth` 120:

| Parameters | Size | The largest argument |
|---|---|---|
| `t` | 926 | 924, the month after the longest frame: 67 years of deferment issued 120 months on |
| `t`, `timing` | 926 by 7 | the seven codes the count and the fund share |
| `t`, `kind` | 926 by 7 | the four codes of a kind, in a cache of the same shape |
| `x` | 86 | attained age 84 |

`proj_len()` refuses a point outside those bounds in modelx as compiled, so no report runs
past a cache. Raise a bound, and the sizes must be derived again and the model rebuilt. The
issue limits of [`product-spec.md`](product-spec.md) that size no cache, the highest entry
age, the earliest *Rentenbeginn*, the shortest *Aufschubzeit* and the smallest premium, are
not enforced: a contract outside them is projected, as `FRV_DE_S` projects it.

### What a compiled run needs

**The release.** A compiled ItemSpace is one C struct that holds every cell's cache, and
`del model.Projection[idx]` frees nothing by itself: an ItemSpace sits in reference cycles
only Python's cyclic collector frees. `run_sec.py --block` therefore collects after each
release, and a test holds that no point outlives its turn.

**Stack, not recursion limit.** A compiled chain of cells runs on the C stack. The deepest
call the contract allows, a cold `net_cf` in the last month of the longest frame, runs one
cell a month back to `t_entry()`, and a test runs it on a thread of 1 MiB, the stack Windows
gives a program's main thread.

### What it refuses

The compiled model refuses what modelx refuses, with the same message, which names the point
by its label: every rule of the interface above; a file with a missing column, a rate that
is no rate, a scenario whose years leave a gap; an age, a policy year or a year of the path
a table does not give, `point_id 5: fund_scenario_table.csv has no return for year 41`; a
point past its cover, `point_id 6: duration_mth 444 is at or past Rentenbeginn, policy month
444`; one the contract does not admit, `point_id 13: annuity_age 86 is above
annuity_age_max, 85`; one in force without the premiums it has paid where the dynamic lapse
asks for them; and a Reference that is no number, or lies outside its domain, `lapse_cap
must be a number from 0 to 1, not nan`. An argument past a cache raises `IndexError` in the
compiled model alone.

### Speed

`python tools/bench_sec_cy.py delib/fondsgebundene_rentenversicherung` times one block run
on three engines: modelx, the export and the compiled model. Each runs the committed table
repeated, in a process of its own, projecting and releasing a point at a time as
`run_sec.py --block` does. `net_cf` is `net_cf(t)` summed over the frame, the projection
alone, as `basiclife/BasicTerm_SC` is timed on its `pv_net_cf()`; `result_cf` is the report,
which builds a DataFrame for each point.

SPEED-TABLE-PENDING

## Tests

`tests/test_fondsgebundene_rentenversicherung_de_sec.py` holds what this page says, and
`tests/test_model_conventions_de.py` and `tests/test_compiled_conventions_de.py` hold the
model to what every `_DE_SEC` model must do.

- **The twin identity**: on the twelve new-business twins every cell of `FRV_DE_S`'s agrees
  at every argument its reports evaluate, so the worked example of
  [`technical-notes.md`](technical-notes.md) holds here with no number restated.
- **The splice**: S's points, and five variants of them, are restated in force at chosen
  months and continue the S projection in every cell; with the dynamic lapse on, and expense
  inflation off, whose clocks part. The variants are two paid-up funds, one the
  *Risikobeitrag* uses up and one the *Stückkosten*; a four-year paying term billed by the
  quarter, under a glide; a single premium with a *Zuzahlung* and a *Teilentnahme* of all it
  holds; and a *Beitragsdynamik* on a path that changes every year. A row on a path that is
  not level reads one of its own, S's from the policy year the row opens in, so that the
  splice holds the market's clock too. And every eleventh month of every S point, or every
  month on the full grid, opens on S's.
- **The opening state** of the nine restated points is what a second account of each
  contract comes to at its month, kept from issue in euros and outside both models.
- **Future new business**: issued `k` months on, a point is the S projection `k` months on,
  behind exact zeros.
- **The count**: 2.5 times `policy_count` is 2.5 times every flow and moves nothing per
  policy; the checks close on no policy, on a million, and on contracts a million times the
  size.
- **The policy's calendar and the market's**: which month bills a policy valued between two
  premiums, which instalments of the acquisition charge it still owes, a single premium paid
  once, and one year of the path for every point.
- **The fund and the last month**: a fund used up stays in force, nobody surrenders in the
  month that ends at *Rentenbeginn*, and the two ways to a month's closing fund agree to the
  last bit.
- **The yield of a policy in force**, counted a second way, flow by flow.
- **What is refused**, each by its whole message, in modelx and compiled; and what is not
  asked for: each column is asked for on exactly the points whose cash flows read it.
- **The compiled model** against modelx, bit for bit, as above; its stack, its caches and
  its runner.
- **The committed table** is what `FRV_DE_S` generates, and every committed point computes
  what it computed when it was frozen.
