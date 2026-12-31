# In-Force Implementation Notes

**Status:** Draft, 2026-12-31. `ADE_FR_SEC` is [`ADE_FR_S`](model.md) taught to project from
a valuation date. Besides contracts issued at that date, it takes contracts already in force
there, in any month of their policy year, with lives in health, in ITT payment at any claim
duration and in IPT payment, and contracts to be issued in the ten years after it, as
lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the one
[`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes, and how the model compiles. The suffix adds lifelib's letters to `S`: `E` for in
force, as in `BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`:
the same formulas compile under modelx-cython, from `sample_sec.py` and `spec_sec.py` beside
the model (FRLIB-SEC-PLAN.md V2).

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `ADE_FR_S` on another time axis, and it reads `ADE_FR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, as
> [`model.md`](model.md) sets out, and every rate is a **[std]** standardization. No French
> decrement, incidence or termination table for this product was retrieved, the homologated
> TH 00-02 and TF 00-02 tables are cited and not redistributed [REG-R22] [REG-R23], and the
> tables shipped are proxies. Replace them with a licensed basis before drawing any
> conclusion from the numbers.

## Run it

```bash
python products/assurance_emprunteur/run_sec.py             # point 1: the anchor cell
python products/assurance_emprunteur/run_sec.py 13          # point 13: it, 18 months on
python products/assurance_emprunteur/run_sec.py --block     # every point, summed by row
python products/assurance_emprunteur/run_sec.py 13 --cython # point 13, compiled
```

`--cython` runs the compiled model and prints the same lines. The runner builds it beside
the model with the library's own `build_sec_cy.py` the first time, in about a minute, and
again whenever the model, `sample_sec.py`, `spec_sec.py` or the tool is newer than the
build, and says so on stderr. Nothing the build leaves there is committed, and `.gitignore`
covers it.

The first prints the first twelve of the rows `run.py` prints for `ADE_FR_S`'s point 1, with
the policy counts behind them. Three lines to the same thing for point 13:

```python
import modelx as mx
model = mx.read_model("products/assurance_emprunteur/ADE_FR_SEC")
model.Projection[12].result_cf()      # point 13, the table's thirteenth row
```

`Projection` takes `idx`, the position of a point in the table, as `basiclife/BasicTerm_SC`
does, where `ADE_FR_S`'s takes a `point_id`: `Projection[12]` is point 13, and its
`point_id()` says so. `result_cf()` and `result_states()` keep `ADE_FR_S`'s columns.
`result_pols()`, a row a month, is this model's own: the count and the new business in it,
the three states, what the end of the ITT/IPT cover moves back into health, every movement
of the month in processing order, and the premium and the capital insured per policy. Row 0
of a contract in force shows the state it was opened with.

`--block` projects every point and releases its ItemSpace once its frame is read, so the run
holds the cells of one point at a time. Deleting it, `del model.Projection[12]`, is not
enough: an ItemSpace sits in reference cycles, which only Python's cyclic collector frees,
so the runner collects after each release. It freezes everything alive (`gc.freeze()`) once
the model and its tables are read, and again once it has asked every point for its frame, so
that each collection scans only what the block has made since. It keeps the block's sum as
it goes, compensated as pandas sums a `groupby`, so that the block is, bit for bit, the
frames concatenated and summed by `t`. `crd` is left out of it: it is the balance of one
loan, which no count weights.

`--build DIR` runs a build made elsewhere (*The compiled model*, below). The tool goes with
the library, into lifelib and into a `lifelib.create()` copy, so `--cython` builds there as
here. A product directory taken out of its library has no build tool above it, and there
`--cython` stops before building, saying so.

## Three clocks

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the contract, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len() = loan_term_months() − duration_mth_init()`
  counts the months from the valuation date to the loan's last instalment.
- **`duration_mth(t)`, the policy clock**, counts the months the contract has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. `duration(t) = duration_mth(t) // 12` is the completed policy years,
  `policy_year(t) = duration(t) + 1` the key of the lapse table, and
  `age(t) = age_at_entry() + duration(t)` that of the mortality and inception tables and of
  the CRD premium's scale. `BasicTerm_SE` reaches the same numbers by adding one a month, a
  recursion as long as the frame; the closed form needs no such chain of calls.
- **`z`, the claim clock**, counts a claim's monthly payments. The lives in ITT payment at
  the start of month `t` are held by claim duration, `pols_itt_dur(t, z)`: cohort `z`
  incepted at the end of month `t − z`, and month `t` is its `z`-th payment. The three exits
  from ITT read `z` and nothing else. It is `ADE_FR_S`'s, unchanged.

Point 13 is the anchor cell in force 18 months: at `t = 0` it is in policy year 2 at
attained age 53, 0.895122 of it in force, and its frame has 222 rows, `ADE_FR_S`'s rows 18
to 239 of point 1. Point 22 is a contract to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are zeros,
and its frame has 253 rows.

| Read on the policy clock | Read on the claim clock | Read on the valuation clock |
|---|---|---|
| the attained age, and with it mortality, PTIA, ITT inception, IPT mortality, the CRD premium's scale and the ends of the three covers; the policy year, and with it the *résiliation* rate; the anniversaries the CRD premium is struck on; the loan's expiry | recovery, the transition to IPT and death in ITT, by claim year; the 1 095-day cap, at `z = itt_max_months()` | expense inflation, `inflation_factor(t) = 1.018^(t // 12)`; the discount factor, `disc_factor(t) = 1.025^(−(t + 1) / 12)` |

Because row `t` is the same month for every point, the frames of a block line up and sum row
by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
points = range(len(model.Data.model_point_table()))
frames = [model.Projection[i].result_cf() for i in points]
block = pd.concat(frames).groupby(level="t").sum()
```

**Expense inflation runs from the valuation date** (USLIB-SEC-PLAN.md D7). `ADE_FR_S`
inflates from adhesion, `1.018^(y − 1)` on the policy year; here the two loads, EUR 30 a
contract and EUR 250 a claim a year, are in the euros of the valuation date for every point
alike. Point 14's expense in its first month is EUR 3.04 a contract where `ADE_FR_S`'s point
1 has EUR 3.32 at month 60, the same amounts five years of inflation apart. With inflation
at 0 in both, the two agree in every number. The present values are values at the valuation
date.

On a contract issued at `t = 0` the policy clock and the valuation clock coincide, and the
model computes what `ADE_FR_S` computes: every cell the two share agrees, but two whose
meaning changed, `pols_if_init()`, now the count already in force at the valuation date, 0
for new business, and `model_point()`, a row of another table.

## The loan's clock beside the policy's

The loan is on none of the three clocks. `crd(k)` is the balance at a **time point**, after
the `k`-th instalment from adhesion, `crd(0)` the capital borrowed and `crd(T)` zero, so an
index a month out is a balance wrong by a month's capital. The loan and the contract start
together, so its `k` is counted on the policy clock:

| Month `t` | Reads |
|---|---|
| opens on | `crd(duration_mth(t))` |
| pays on death and PTIA, and shows in `result_cf`'s `crd` column | `crd(duration_mth(t) + 1)`, the balance it closes on |
| takes the CRD premium struck at the start of its policy year | `crd(12 × (policy_year(t) − 1))` |

No formula passes `crd` a valuation month. `crd(t + 1)`, right on a contract issued at the
valuation date, is on point 14 the balance of 60 instalments before.

**The loan needs no opening balance.** It is a closed form of the capital borrowed, the rate
and the term, three terms fixed at adhesion, whatever the valuation date, so
`capital_initial` and `loan_term_months` stay those of the loan as borrowed, `entry_age` and
`premium_rate_annual` those of adhesion, and `duration_mth` alone says how far along it is.
The CRD premium's base is one more balance of it: valued between two anniversaries, it is
the balance at the last one, before the valuation date, `crd(24)` on point 15 at 30 months.
Two consequences:

- A contract substituted for another in the course of a loan is new business on the loan as
  it stands at its adhesion: the balance then as `capital_initial`, the instalments left as
  `loan_term_months`.
- A loan modified after adhesion is outside the model. A partial prepayment would need the
  balance, and a premium struck again on it; `ADE_FR_S` holds the schedule fixed, and so
  does this model.

**A loan at a rate near 0.** `ADE_FR_S` writes the *échéance* and the balance on
`1 − (1 + i)^(−n)`, over the monthly rate `i`. At a rate of 0 that divides by zero, and near
0 the difference keeps few digits or none: on the anchor cell's capital and term, at an
annual rate of 1.4e-15, the *échéance* it gives is EUR 437.85 for EUR 833.33, and its own
`check_crd()` fails there, at 1e-12 and at 1e-9. Taking the limit only where `1 + i` rounds
to 1 would leave those rates in. So below a monthly rate of 0.0001, 0.12 % a year, both read
`loan_annuity(n)`, the same quantity summed instalment by instalment, whose error stays
below 1e-13 of it down to a rate of 0, where it is `n`. At and above it the closed form is
kept as `ADE_FR_S` writes it, its error below 2e-12 of the instalment, so a loan at any
shipped rate, 2.2 % the least, is `ADE_FR_S`'s bit for bit.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `ADE_FR_S`'s columns, three
of them replaced, `duration_mth` and `policy_count` under `basiclife/BasicTerm_SE`'s names,
and the opening state: two columns, and a companion, `inforce_cohorts_sec.csv`, for the
claims in ITT payment. Every state is a share of the count, so that `policy_count` is the
one weight on every flow, and each is measured at one instant (USLIB-SEC-PLAN.md D6): the
start of month 0, before any month-0 event, the instalment and the benefits of month −1 paid
and its recoveries back in health.

| Column | Unit | Meaning |
|---|---|---|
| `policy_count` | policies, not necessarily whole | the contracts in force at the valuation date, in health, in ITT and in IPT together, for a point already in force; the contracts issued, for one issued at or after it |
| `duration_mth` | whole months | the contract's age at the valuation date: positive in force; 0 for one issued at the valuation date; `−k` for one to be issued `k` months later, `k` at most `Data.future_horizon_mth`, 120 as shipped |
| `pols_healthy_init` | a share of the count | the lives in health, those off work but still inside their *franchise* among them; 1 on a contract not yet in force, which is issued healthy |
| `pols_ipt_init` | a share of the count | the lives in IPT payment; 0 on a contract not yet in force, and on the `crd` IPT basis, where IPT is a capital paid once and no state |

| `inforce_cohorts_sec.csv` | | |
|---|---|---|
| `point_id`, `z` | whole numbers, the key | a point in force, and a claim duration at which it holds lives in ITT payment |
| `pols_itt_dur_init` | a share of the count | the lives in ITT payment whose `z`-th payment is month 0's |

The columns carried over are read as `ADE_FR_S` reads them, each measured at adhesion:
`entry_age` is the age then, not the attained age at the valuation date, which is `age(0)`.

| `ADE_FR_S` | `ADE_FR_SEC` | Why |
|---|---|---|
| `pols_if_init` | `policy_count` | the count, under BasicTerm_SE's name. `pols_if_init()` now means the count in force at the valuation date, 0 for a point issued at or after it |
| `status`: a point is `healthy`, `itt` or `ipt`, all of it | `pols_healthy_init`, `pols_ipt_init` | a contract in force for a time is expected to hold a part of each |
| `claim_duration_months`, one | `inforce_cohorts_sec.csv`, a line a claim duration | and claims of every age |
| — | `duration_mth` | `ADE_FR_S` starts every clock at `t = 0`, on a claim in payment too |

The model reads every column of `model_point_table_sec.csv` but three, `row_kind`,
`source_policy_id` and `source_mth`, which record where the generator took each shipped row
from (below): no cell or check reads them, and an in-force extract need not carry them.
`run_sec.py`'s report on a point reads them where the table has `row_kind`, to name the row
of `ADE_FR_S`'s table and the month it was taken at, and leaves that out where the table has
none. A table with `row_kind` but without one of the other two meets `KeyError` there.

One more is read by a label alone, `policy_id`: `Data` does not ask for it, as `ADE_FR_S`'s
does not, so a table without it projects every point, and only the label of its name raises,
`KeyError`. `run_sec.py` prints each point under its `policy_id`, as `ADE_FR_S`'s `run.py`
does, and stops at `KeyError` on a table without it.

### Why each is carried

A contract in force can be put to `ADE_FR_S` in two ways, on the loan as at the valuation
date, and neither gives its value. The present value of `net_cf` at `disc_rate`, on the
anchor cell five years on, point 14:

| | Rows | Value, EUR |
|---|---|---|
| `ADE_FR_SEC` | 1 | −703.22 |
| `ADE_FR_S`, a healthy row, a row for each claim duration in ITT and one in IPT | 38 | −767.52 |
| `ADE_FR_S`, the whole count healthy | 1 | +416.27 |

The second loses the policy year: every row starts again in the first, at 4 % of
*résiliation* where the contract is in its sixth, at 7 %. Off an anniversary the age, the
end of the covers and the CRD premium's anniversaries fall late too. The third loses the
claims in payment.

Each share is history: what the lives have done, read from the point and never rebuilt from
a Reference or a table, which is an assumption from the valuation date on, so that a change
made there reaches back over no claim incepted and no recovery made (FRLIB-SEC-PLAN.md H3,
K14):

| What may have changed before the valuation date | What it moved | The anchor cell five years on, for 0.590909 in force, 0.974040 of it healthy, 0.020064 in ITT and 0.005896 in IPT |
|---|---|---|
| `lapse_table.csv`, `market_prem_ratio`, `lapse_beta`, `subst_acceptance`, `lapse_rate_max` | the count, and the shares through it, since a life in claim does not lapse | at a `market_prem_ratio` of 0.8 since adhesion, 0.411613 in force, 0.970412 healthy, 0.021756 in ITT and 0.007832 in IPT |
| `itt_inception_table.csv`, `franchise_table.csv`, `selection_load` | the claims | at a `selection_load` of 0.25, 0.024971 in ITT and 0.007351 in IPT |
| `itt_termination_table.csv`, `ipt_share_at_cap` | their ages, and how many turned to IPT | at an `ipt_share_at_cap` of 0.7, 0.008310 in IPT |
| `mort_table.csv`, `ptia_ratio`, `ipt_mort_factor` | the count, and the shares a little | at an `ipt_mort_factor` of 6, 0.005766 in IPT |

**Nothing else is carried, because nothing else is read.** `ADE_FR_S`'s path to a month
reads its other assumptions, and leaves nothing of them in the state:

- *`claim_admission`, the two expense loads, `inflation_rate` and `disc_rate`* scale the
  flows of a month and move no life. The first scales the claims in payment at the valuation
  date as well as later ones, so it is kept at 1.00 on an extract of admitted claims, and
  the refusals to come are carried in the inception (below).
- *The premium paid so far.* The level premium is a rate on the capital borrowed, both fixed
  at adhesion. The CRD premium is read on the scale of `crd_rate_table.csv` at the attained
  age of each anniversary: a month from the valuation date on reads the scale at today's age
  and later ones, and never at an earlier one. The gap that drives the *résiliation* is a
  ratio of the premium to the market's, itself a multiple of it, so the scale cancels there.
- *The scale itself.* One contract that charges on the balance guarantees its premium, net
  of tax, for the whole term [S2 §11.2], as two that charge a level one do [S1] [S11]. In
  the others that charge on the balance no such guarantee was found [S5] [S7] [S8] [S10],
  and for them it is the base model's assumption that no premium is revised **[std]**. A
  contract in force therefore reads one scale at every anniversary, the last before the
  valuation date among them, and `crd_rate_table.csv` must be the scale it pays on now. The
  premium under way has no column of its own, so a scale changed at the valuation date
  restates it too, up to the next anniversary: on one a tenth dearer, point 15's premiums
  over its first six months come to EUR 675.16, for the EUR 613.78 its last anniversary
  fixed. Contracts written on another scale are run in a model of their own, whose
  `Data.crd_rate_file` names their file.

### The claims in ITT payment, and what an extract writes

`inforce_cohorts_sec.csv` holds a line for each claim duration at which a point has lives in
ITT payment, its share of the point's count. It is sparse: a duration with no line holds
nobody, a point with no claim has no line, and a file of a header alone is one of no claims.

**`z` is one more than the monthly payments a claim has received.** For a claim that
incepted, its *franchise* over, at the end of month `−z`, payments fell at the end of months
`−z + 1` to `−1`, and month 0 makes the `z`-th:

| Payments received | `z` | Month 0 |
|---|---|---|
| none: the *franchise* ran out at the end of the month before the valuation date | 1 | pays the first |
| 18: `ADE_FR_S`'s point 9, `claim_duration_months` 18 | 19 | pays the nineteenth |
| 35 | 36 | pays the thirty-sixth, the last the 1 095-day cap allows; at its end the claim is assessed, `ipt_share_at_cap` of it passing to IPT and the rest back to health |

Where a line belongs:

- **A life still inside its *franchise*** is in health. The inception basis is one of claims
  that reach payment, so `ADE_FR_S` has no state for it: it pays premiums, and it may yet
  incept. An extract counts it in `pols_healthy_init`, whatever its sick leave.
- **A claim that has passed to IPT** is in `pols_ipt_init`, one share whatever its age: IPT
  has no recovery, and its mortality reads the attained age. On the `crd` IPT basis it was
  paid its capital and has left the count.
- **A claim that has had every payment its cap allows, and awaits its assessment,** is
  entered at the cap, `z` 36 as shipped, on both IPT bases: the model assesses a claim at
  the end of the month its cap is reached, and refuses a `z` of 37. The run's own
  `ipt_share_at_cap` then decides it at the end of month 0, and month 0 pays it one
  instalment more than its cap allows and takes it through one more month of a claim, its
  exits and its expense. Splitting it between IPT and health instead would write that ratio
  into the opening state. Once the decision is known, the claim is entered as it was
  decided, in health or in IPT; on the `crd` basis, where IPT is no state, it leaves the
  count, and a capital still to be paid at the valuation date is outside the model.
- **A claim refused** is a life in health, and pays its premium.
- **A relapse** that starts no new *franchise*, the return to work having run under 90 days
  [S9] [S10], is the same claim, and its `z` counts on from the payments it has had
  **[std]**. After a longer return it is a new claim, at `z` 1 once its own *franchise* has
  run out.
- **Two claims at one claim duration** are one line, their shares added: a `point_id` and
  `z` given twice are refused.
- **A claim that came to the end of its cover** is back in health, where the contract's
  death cover runs on. On the very anniversary the ITT/IPT cover ends, the claims are still
  held at the valuation date, and month 0 moves them (below). An extract that has already
  counted them in health projects the same contract.

**An extract holds admitted claims, and `claim_admission` stays at 1.00 for them.**
`ADE_FR_S` puts every claim that incepts in ITT, waives its premium, and pays it
`claim_admission` of the benefit, so a share it reaches counts the claims refused too, and
each month of it pays that part, on the claims a contract opens with as on those to come. An
extract holds the claims the insurer pays, whose admission is a fact and no assumption: a
ratio of 0.90 would take a tenth of the benefit from each of them, EUR 94.31 of present
value on point 14. So the ratio stays at its shipped 1.00, and refusals to come are carried
in the inception: at a ratio `a`, a `selection_load` of `a − 1`, or `a × (1 + s) − 1` where
the load is `s`. The shares are then entered as extracted, on a contract wholly in claim
too, and the claims in payment are paid in full.

At a ratio below 1 the value is then not the one `ADE_FR_S`'s rule gives: that rule takes a
refused claim out of health and waives its premium, where here the life stays in health and
pays, and it cuts the claims in payment too. At 0.90 point 13 is worth EUR 627.29 this way,
and EUR 600.19 by that rule.

**The shares come to 1**, to half a millionth for each the point can hold: a healthy share,
an IPT share and a claim duration for each month in force up to its cap, 38 of them from the
36th month, so to 19 millionths. An extract may carry each share to six decimals, and leave
out a claim that rounds to none. The projection opens on the shares as they stand,
`pols_states_init()`, and `check_states()` holds the population to them, so no check sees a
miss inside that allowance: one claim left out of a point of 52,632 contracts or more, in
force 36 months or longer, passes. Such a point's shares are written in full, and their sum
held to the count by the extract.

### What `Data` refuses

`Data` checks each table as it reads it, over all its rows at once. The first rule that
fails raises `ValueError`, naming the missing column, or every point or every line that
fails it.

**The model point table.**

- Every column a formula or a rule reads is present, the one a label alone reads apart
  (above), `point_id` first. Each `point_id` is a whole number, and none appears twice.
- `policy_count` is a number, 0 or more. `duration_mth` is a whole number of months, and
  −120 or more, `Data.future_horizon_mth` as shipped, which set to 0 refuses future business
  altogether.
- The two shares are numbers from 0 to 1; 1 and 0 on a contract not yet in force.
- `sex` is `M` or `F`, and one the mortality and inception tables rate; `premium_basis`,
  `indemnity_basis` and `ipt_benefit_basis` each one of its two codes; `franchise_days` a
  deferred period of `franchise_table.csv`.
- The columns `ADE_FR_S` reads with `int()`, the ages, the loan's term, the *franchise* and
  the ITT cap, are whole numbers, 0 or more. `itt_max_days` is 16 or more: fewer round to no
  month, and `ADE_FR_S` then builds a vector of the wrong length.
- `capital_initial` is above 0: `ADE_FR_S` projects a capital of −200,000 with every check
  true. `loan_rate_annual` is from 0 to 1, so that 3 for 3 % is refused; `quotite` above 0
  and at most 1. `premium_rate_annual` and `income_loss_ratio` are from 0 to 1 on the points
  whose basis reads them, and may be blank on the others.
- `pols_ipt_init` is 0 where nobody can be in IPT: on the `crd` basis, on which `ADE_FR_S`
  loses such a life without an exit and two of its checks fail; on a contract fewer than two
  months in force, since a claim incepts at the end of a month and turns to IPT at the end
  of the next at the earliest; and past the end of the ITT/IPT cover.

**The claims.** Each `point_id` is a point in force of the table; each `z` from 1 to its
months in force and to its cap in months; no pair twice; each share a number from 0 to 1,
and 0 past the end of the cover; and each point's three shares come to 1, as above.

**The assumption tables** are checked before a value of them is read. The tables keyed by an
age, mortality, ITT inception and the CRD scale, hold any whole ages, none of them twice, or
twice for a sex; the two keyed by a year, the termination and the lapse tables, run from 1
without a gap or a repeat; the *franchise* table holds one line a deferred period. A key is
read by its value, so an age written `55.0` is 55. Each rate is a number from 0 to 1, and
each *franchise* factor finite and 0 or more. Each refusal names the file, the column and
its lines, whether or not a point reads them.

**The extents of its arrays.** `Data` hands `Projection` the tables kept by age as arrays,
one element a whole age from `rate_age_min`, 18, to `rate_age_max`, 98, and the claims as
one by point and claim duration, over the months of its own `itt_max_days_max`, 1,095 days.
The three are what the contract's bounds below make: 98 is the last age of the longest loan
of a borrower of 64. `Data` cannot read those bounds, which are `Projection`'s, so whoever
moves one past them moves its own beside it. Until then an age outside the arrays is refused
where the rate is read, and an ITT cap of more months by `proj_len()`, naming the point and
the Reference. Each of the three is refused off its domain: whole numbers, the ages in their
order and below 1,000, the days at most 36,525.

### What `proj_len()` refuses

Whether the contract admits a point, and whether its loan still runs, are rules of the
product and not of the table, so the frame applies them, naming the point, before any
formula reads it, and every report and every check asks for the frame first. A loop over the
block meets a refused row only when it reaches it, and refused claims only at the first
point in force, so `run_sec.py --block` reads the claims first, where a point is in force,
then asks every point for its frame, and stops before it projects or prints anything.

- An age at adhesion below `issue_age_min`, 18, or above `issue_age_max`, 64: the full
  guarantee set is written from 18 to before the 65th birthday [S1] [S13] [S6].
- A loan of fewer than `loan_term_min`, 12, or more than `loan_term_max`, 420 months, the
  sourced band of 1 to 35 years [S1] [S9], short of the 40 years one insurer lets a loan be
  extended to [S1]; an `itt_max_days` above `itt_max_days_max`, 1,095 [S1] [S11] [S12]. A
  compiled model's caches are sized from these.
- A loan that outlives its death cover. `ADE_FR_S` projects one with no cover at all: the
  anchor cell's terms issued at 64 over 420 months carry EUR 957.20 of expected premium over
  the 168 months from age 85, no claim, and every check true. In some contracts the death
  cover ends at 75 [S13] or 80 [S10], which may be before the loan does. One whose loan
  outlasts it is outside this model, and that loan cut short at the cover's end is no
  stand-in, since its balance falls faster.
- A contract with no month left, `duration_mth` at or past the loan's term.
- A Reference off its domain, NaN and both infinities outside every one, on every point,
  naming it:

| Reference | Domain | Off it |
|---|---|---|
| the five bounds above | a whole number, 0 or more, below `2**53` | a NaN bound refuses nothing, and an infinite one bounds nothing |
| `ptia_ratio`, `ipt_mort_factor`, `lapse_beta`, `expense_maint`, `expense_claim` | finite, 0 or more | a negative rate or load |
| `ipt_share_at_cap`, `claim_admission`, `subst_acceptance`, `lapse_rate_max` | from 0 to 1 | a share or a rate of more than the whole |
| `selection_load` | finite, −1 or more | a negative inception rate |
| `market_prem_ratio` | finite, above 0 | `ADE_FR_S` reads a market premium of 0 or less, or of NaN, as no gap |
| `inflation_rate` | finite, −1 or more | a load that changes sign each year |
| `disc_rate` | finite, above −1 | a division by zero |

## The model points

No row of the two files is typed by hand. Every one is generated from `ADE_FR_S` and its
table by `tests/fr_sec_support.py`, from the `ADE_FR_SEC` entry in its `SEC_SPECS`, and the
tests regenerate them and compare, so an edit to a row of `ADE_FR_S`'s reaches them or fails
the suite. In the source repository, `python tools/gen_sec_points.py ADE_FR_SEC` writes
them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 8, 11, 12 | twin | S points 1 to 8, 11, 12 | issued at `t = 0` |
| 9 | twin | S point 9 | a claim in ITT, eighteen payments received, on a contract given an adhesion 24 months before |
| 10 | twin | S point 10 | a claim in IPT, on a contract given one 12 months before |
| 13 | derived | S point 1 at S month 18 | the anchor cell mid-year, its vector of claims filling: 18 durations |
| 14 | derived | S point 1 at S month 60 | the same on its fifth anniversary, the vector full, IPT in payment |
| 15 | derived | S point 2 at S month 30 | the CRD premium, struck six months before |
| 16 | derived | S point 5 at S month 42 | the `crd` IPT basis, with claims in ITT payment |
| 17 | derived | S point 9 at S month 16 | the claim in the last month but one of its cap, 0.251820 of it back in health and some of that claiming again |
| 18 | derived | S point 10 at S month 12 | the claim in IPT a year on |
| 19 | derived | S point 8 at S month 84 | the older borrower on the very anniversary his PTIA and ITT/IPT covers end, his claims to be moved |
| 20 | derived | S point 8 at S month 90 | the same six months past it: every life in health |
| 21 | derived | S point 12 at S month 45 | the *indemnitaire* cell, *quotité* 0.75, on the CRD premium mid-year |
| 22 | future | S point 12, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `ADE_FR_S` carries into that month, its
`pols_if(d)`, and its shares are what S carries there over it: `pols_healthy_close(d − 1)`,
`itt_cohorts_raw(d)` and `pols_ipt_raw(d)`, before the transfer a cover's end makes in month
`d`. So the row continues the S projection from there: point 14 opens with 0.590909
policies, 0.974040 of them healthy, 0.020064 in ITT over 36 claim durations and 0.005896 in
IPT. Its `policy_id` is the S row's with the month appended, `ADE-FR-0001-M60`, and a future
row's carries the months to issue, `ADE-FR-0012-F13`. Row `t` of a generated point is month
`t + source_mth` of its S point. Where S carries no policy into a month, the generator would
write a point of no policies, all healthy, which projects nothing, as S does; no committed
row is one.

**The two claims in payment.** `ADE_FR_S` opens points 9 and 10 in claim at the valuation
date and starts every clock there: the loan at the capital still owed, the age at the
attained age, the policy year at 1. Its rows record no adhesion, so each twin is given one,
the least whole number of years before that holds the claim (FRLIB-SEC-PLAN.md §4): two for
a claim in its nineteenth month, one for an IPT. Its anniversaries are then S's, a year or
two on, and what is measured at adhesion is restated:

| Column | Point 9 | Point 10 | What it is |
|---|---|---|---|
| `duration_mth` | 24 | 12 | the adhesion given to it |
| `entry_age` | 50 | 51 | S's 52, less those years, so that every attained age is S's |
| `loan_term_months` | 264 | 252 | S's 240 left, and the instalments since |
| `capital_initial` | 214,173.52 | 207,192.92 | the capital whose balance at the valuation date is S's EUR 200,000, on the same *échéance*, EUR 1,109.20 |
| `premium_rate_annual` | 0.7844 % | 0.8108 % | the rate that makes S's premium, EUR 140.00 a month, of that capital |

That adhesion is the generator's choice and not the contract's. The twins equal S in every
cell but the ones that say when the contract began, once the lapse table is flat. On the
shipped one, point 9's recovered lives lapse at the policy year the contract is in, 12 % in
its third and 7 % from its sixth, where S has them start again in the first, at 4 % and then
12 %: 0.9553 of the twin is in force after a year for S's 0.9657, and 0.7457 after five for
0.7088. Point 10 has no life to lapse until its ITT/IPT cover ends, at month 216, when both
are at the lapse table's last rate.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other; every contract is issued
healthy. `pols_if(t)` is the lives in health, in ITT and in IPT together, the weight of row
`t`; premiums fall on those in health alone. `pols_if_at(t, timing)` keeps `ADE_FR_S`'s two
timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if(t)` less `pols_new_biz(t)`, exactly, since new business arrives on an empty book;
- `BEF_DECR`, the count before month `t`'s transitions, `pols_if(t)`;
- `AFT_DECR`, the count after them: `BEF_NB` at `t + 1`, which counts none of that month's
  new business, and 0 in the loan's last month and off the books.

Each is an int code, a Reference of `Projection`'s named as `ADE_FR_S` spells it, and any
other raises. The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB) = pols_exit(t) + pols_maturity(t)
```

at every `t` of every frame, `pols_maturity(t)` being the lives the last month closes on,
whose cover, and any claim in payment, ends with the loan [S1] [S9]. The exits since the
start, `pols_exit_cum(t)`, which only the population identity reads, start at `t_entry()`,
and the identity is stated on the shares the contract opened with. The tolerances of both
checks scale with `policy_count()`.

`is_active(t)` says whether month `t` is on the books, `t_entry() ≤ t < proj_len()`. Outside
them every rate, amount, state and flow is 0, no table is read, and no policy year or age is
asked for that the contract does not have. Before issue `ADE_FR_S`'s formulas would answer
without a word, a premium of EUR 140 among them, until its lapse table raised. The claims
and the IPT population run on for one month, `t = proj_len()`: they are what the last month
closes on.

**Each population runs one cell a month.** `ADE_FR_S` reaches `pols_healthy(t)` through
three cells of month `t − 1`, the claims through two and IPT through four. Here a month of
`pols_healthy`, `pols_itt_dur_raw` and `pols_ipt_raw` is formed from its own value the month
before, its movements in the same order, so the numbers are `ADE_FR_S`'s, bit for bit, on
each of its ten contracts issued at the valuation date. On a model just read, a cold
`net_cf(239)` of point 1 runs 252 cells deep, `ADE_FR_S`'s 942; at the longest loan, 420
months, no cell's chain is longer than 433.

## The end of the covers

At the first month whose attained age reaches `itt_ipt_end_age`, any claim in payment moves
into health before the month's other events: `pols_itt_transfer(t)` and
`pols_ipt_transfer(t)`. Those lives are alive, still covered for death, and pay premiums
again. The month is found on the policy clock,
`duration_mth(t) = 12 × (itt_ipt_end_age − entry_age)`, at any `t`.

A contract valued on that very anniversary, point 19, still holds its claims at the
valuation instant, 0.034567 of the count in ITT and 0.017923 in IPT, and their move is month
0's first event (FRLIB-SEC-PLAN.md H10): `pols_healthy(0)` is the opening healthy share and
what moves, the whole count. A month later, point 20's state six months on, the shares are
1, 0 and nothing, and `Data` refuses any other.

## Departures from ADE_FR_S

Of `ADE_FR_S`'s 121 cells 75 have a formula of their own here, and 41 are its text. Five are
gone: `status()` and `claim_duration_months()`, which the shares replace, and the three that
return a list or a tuple of them, `itt_cohorts_raw()`, `itt_cohorts()` and
`itt_rate_vectors()`, whose elements are cells of a claim duration here. Nineteen are new,
eleven of them with running in force and eight with compiling.

What running in force changed:

| Cells | `ADE_FR_S` | `ADE_FR_SEC` | Why |
|---|---|---|---|
| `duration_mth`, `duration`; `duration_mth_init`, new | `t`, `t // 12` | `duration_mth_init() + t`, `duration_mth(t) // 12` | The policy clock; `policy_year` and `age` follow it |
| `proj_len` | `loan_term_months()` | that less `duration_mth_init()`, once the point and every Reference are in their domains | The frame starts at the valuation date |
| `t_entry`, `is_active`, new | — | the first month on the books, and whether one is | A contract may be issued after the valuation date |
| `pols_if_init`; `policy_count`, `pols_new_biz`, new | the column | `policy_count()` in force, 0 for any other | New business joins the count in its issue month |
| `pols_healthy`; `pols_healthy_init`, new | the whole count at `t == 0` on a `healthy` point; then `pols_healthy_close(t − 1)` and the transfer | at `t_entry()` the healthy share and the new business; then the month formed from `pols_healthy(t − 1)`; the transfer in the first month too | The opening state, one cell a month, and an anniversary at the valuation date |
| `pols_itt_dur`; `pols_itt_dur_init`, new | the whole count in cohort `claim_duration_months() + 1` at `t == 0`; then from `itt_cohorts(t − 1)` | at `t_entry()` the shares of the companion; then from the claims of month `t − 1` before the cover's end moved them, or from nobody past it | The same |
| `pols_ipt_raw`; `pols_ipt_init`, new | the whole count at `t == 0` on an `ipt` point; then `pols_ipt_close(t − 1)` | at `t_entry()` the IPT share; then the month formed from `pols_ipt_raw(t − 1)`; 0 on the `crd` IPT basis | The same |
| `pols_ipt`, `pols_itt_transfer`, `pols_ipt_transfer`, `pols_itt_close`, `pols_ipt_close` | the frame tested on `t` | on `is_active(t)`, or on the cover, which is 0 off the books | The books start at `t_entry()` |
| `pols_maturity` | in the month `proj_len() − 1` | in the month `duration_mth(t) = loan_term_months() − 1` | The loan's last month is one of the policy clock |
| `pols_if_at` | `"AFT_DECR"` is `pols_if(t + 1)` | `BEF_NB` added, and `AFT_DECR` is that at `t + 1` | Next month's new business is not this month's survivors |
| `pols_exit_cum` | from `t = 0` | from `t_entry()` | The identity is stated on the books |
| `cover_deces`, `cover_ptia`, `cover_itt` | on the age, at every `t` | the same, and 0 off the books | No age before issue |
| `mort_rate`, `itt_inception_rate`, `lapse_rate_base`, `crd_rate`, `prem_pp` | at every `t` | the same, and 0 off the books, before a table is read | The same |
| `benefit_deces_pp`, `result_cf` | `crd(t + 1)` | `crd(duration_mth(t) + 1)`, and 0 off the books | The loan's own time point |
| `prem_gap` | `max(0.0, …)` | `max(…, 0.0)` | `max` keeps its first argument against a NaN, which `ADE_FR_S` reads as no gap |
| `lapse_rate` | `min(lapse_rate_max, …)` | `min(…, lapse_rate_max)` | The same, as the bound; and 0 times an uplift past the largest float is one |
| `echeance`, `crd`; `loan_annuity`, new | a closed form at every rate | the same, and summed below a monthly rate of 0.0001 | A rate near 0 (above) |
| `inflation_factor` | `(1 + π)^(y − 1)`, on the policy year | `(1 + π)^(t // 12)` | Loads in the euros of the valuation date |
| `check_crd_resid` | at `t` and `t + 1` | at `duration_mth(t)` and one more, and 0 off the books | The loan's own time point |
| `check_crd` | the instalments of the frame | those before the valuation date too, the frame asked for first, and no comparison a NaN passes | The balances of a point in force would otherwise be held to one another, and not to the capital |
| `check_states_resid`; `pols_states_init`, new | on `pols_if_init()` | on the shares the point opened with and its new business, and 0 off the books | The shares come to 1 but for their rounding |
| `check_states`, `check_pols_roll_fwd` | tolerance on `pols_if_init()` | on `policy_count()` | `pols_if_init()` is 0 on new business here |
| `check_pols_roll_fwd_resid` | on `pols_if(t + 1)` | on `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_benefit_split` | tolerance on `pols_if_init()` | on `policy_count()`, the frame asked for first, and none where that tolerance is infinite | The same; and an infinite tolerance passes anything |
| `result_pols`, new | — | the counts, the states and the movements by month | After `basiclife/BasicTerm_SE`'s `result_pols()` |

What compiling changed, which moves no number:

| Cells | `ADE_FR_S` | `ADE_FR_SEC` | Why |
|---|---|---|---|
| `age_at_entry`, `capital_initial`, `loan_rate_annual`, `loan_term_months`, `quotite`, `premium_rate_annual`, `income_loss_ratio`, `franchise_days`, `itt_max_days`, `deces_end_age`, `ptia_end_age`, `itt_ipt_end_age`; `sex_code`, `is_prem_on_crd`, `is_ipt_capital`, new | a column of the point's row, a text compared wherever it is read | the point's element of a `Data` vector, a text decoded once into a code or a flag | A compiled cell reads a number from memory, and holds no text |
| `franchise_factor`, `indemnity_ratio`, `itt_max_months` | a line of a table, a branch on a text, a rounding | the same, taken once for every point in `Data` | The same |
| `mort_rate`, `itt_inception_rate`, `crd_rate`, `lapse_rate_base`, `claim_dur_year`, `itt_recovery_rate`, `itt_to_ipt_rate`, `itt_mort_rate` | the table looked up, and interpolated, in the cell | an element of a `Data` array, filled once by the same arithmetic; an age or a claim duration no element holds is refused by name | A DataFrame is read in Python |
| `pols_itt_dur`, `pols_itt`; `pols_itt_dur_raw`, `pols_itt_raw`, `itt_dur_live`, `itt_dur_init_max`, new | an element of the month's list, and the sum of it | a cell of the month and the claim duration, and the sum of those a claim can have reached | A compiled cell cannot return a list |
| `pols_itt_recovery`, `pols_itt_to_ipt`, `pols_itt_death`, `pols_itt_stay`, `pols_itt_transfer`, `pols_itt_close`, `itt_annuity_months`, `pv_premiums`, `pv_claims`, `pv_expenses` | `sum` of a list or of a generator | the same terms in the same order, summed in a loop compensated as `sum` compensates them from Python 3.12, Neumaier's | A compiled cell cannot run a generator, and the loop is `sum`'s float to the last bit |
| `claims`, `liability_cf`, `pv_outgo` | `claims(t, kind=None)`, the kinds by name and, with no kind, their total by `sum` | `claims(t, kind)`, no default: a code for each kind, and `ALL` for the total, the same loop | A default and `None` do not compile; the twin identity compares `claims(t)` with `claims(t, ALL)` |
| `pols_if_at`, `pols_ipt_raw`, `pols_ipt_close`, `pols_ipt_capital`, `prem_pp`, `check_pols_roll_fwd_resid`, `check_benefit_split_resid`, `check_cover_end_resid`, `result_cf` | a timing, a kind or a basis compared as text | the code or the flag | A compiled cell holds no text |
| `check_crd`, `check_states`, `check_pols_roll_fwd`, `check_benefit_split`, `check_cover_end` | `all` of a generator | a loop that returns `False` at the first month that parts | A generator is a Python object |
| `inflation_factor`, `disc_factor` | a power, which raises `OverflowError` past the largest float | the same, raised by Python's own power, the rate read in double precision; `disc_factor` asks for the frame first | C's power gives an infinity, and Python's own takes no numpy single |
| `net_cf` | an infinity, or a NaN, where an amount is past the largest float | refused, naming the point, the month, the premiums, the claims and the expenses | No flow of money is one, and no check reads it |
| `lapse_rate` | the bound as it was given | as a float | A cell returns one type, whatever its References are given as |
| `proj_len` | — | an ITT cap of more months than `Data` tables the claims for is refused | An array has an end |
| `model_point`; `point_id`, new | the row labelled `point_id`, the point's key | the row at `idx`, and its label | `Projection` takes a position, which indexes a vector |

**The caps are `ADE_FR_S`'s, value first**, `min(q, 1.0)`, on the three rates a factor
scales: PTIA, ITT inception and IPT mortality. None binds as shipped, and a NaN stays one
through each. The gap's floor and the *résiliation* bound are turned to the same order
(above): what they keep is now refused as an input, and shows if a formula ever makes it.

**What this model refuses, and `ADE_FR_S` projects.** Beside the loan that outlives its
cover, the capital below 0, the IPT on the `crd` basis and the ITT cap of no month, all
above:

- an `itt` point at 36 payments or more opens in the last cohort, whatever its duration;
- a blank rate in a table is NaN in every flow it reaches, and one written as text or
  missing raises pandas' error only where a projection reaches it;
- a market premium that is not a number, or a rate above 1, 2.2 for 2.2 %, is read as it
  stands.

A rate of 1 % or less written in per cent is refused by neither model: a
`premium_rate_annual` of 0.84 for 0.84 % is a premium of EUR 14,000 a month on the anchor
cell, and no check sees it.

## The compiled model

The model compiles under modelx-cython into C-typed code, as `basiclife/BasicTerm_SC` does,
and modelx reads and runs the same formulas (FRLIB-SEC-PLAN.md V2, M4). Compiling changed
how each cell reads its inputs and spells its codes, and what a month's claims are kept in,
and no number: what its reports computed on each committed point was frozen before the
change, and they still compute it, to 1e-12 of each column's largest value (*Tests*, below);
and every value the in-force model cached on the committed points, on the full splice grid
and on 246 contracts beside them, 8,552,078 of them, and every element of the lists it kept
the claims in, 6,267,470 more, was this one's, bit for bit, when the change was made, but
that an exit from ITT in a month without a claim, the whole number 0 then, is the float 0.0
now. Cell by cell, at every argument a full modelx sweep evaluates, the compiled model
computes what modelx computes, bit for bit, on the committed points; on the points of the
splice grid, which take the branches they do not; on the longest loans at the oldest ages;
on loans either side of the rate below which one is summed; where the bounds bind; past the
largest float; and on keys written as floats. The compile tests hold it so on x86-64, and to
1e-12 relative elsewhere, where no run has shown it yet.

### Building it

The library carries the tool at its root, so a model builds wherever the library is: in the
source repository, in lifelib or in a `lifelib.create()` copy. From the library's folder:

```bash
python build_sec_cy.py assurance_emprunteur                 # in place, beside the model
python build_sec_cy.py assurance_emprunteur --out /tmp/ade  # elsewhere, with the CSVs
```

The tool exports the model to `ADE_FR_SEC_nomx/`, the Python package modelx's `export`
writes, which runs without modelx. It copies the CSVs beside the export when it builds
anywhere but here, because the package reads the CSVs of the directory that holds it. It
then runs mx2cy, modelx-cython's compiler, on the export, with `sample_sec.py` and
`spec_sec.py` (below). The result is `ADE_FR_SEC_nomx_cy/`, whose spaces are C extension
types, and it is imported as the export is:

```python
import sys
sys.path.insert(0, "products/assurance_emprunteur")  # the directory holding the build
from ADE_FR_SEC_nomx_cy import mx_model as model
model.Projection[12].result_cf()                     # point 13, compiled
```

Compiled, no cache is ever cleared. An ItemSpace takes the References when it is made, and
keeps the values it computes until it is deleted; the base `Projection` and `Data` keep
theirs for good. So a Reference set on `Projection` after it has computed, `inflation_rate`
say, leaves every value computed before as it was, in the base `Projection` and in every
ItemSpace made before, and only an ItemSpace made afterwards computes with it. Set every
Reference on a model just imported, before anything is computed, where modelx would
recompute; a test holds the compiled model to this.

A build takes about half a minute here, with MSVC, twice that beside other heavy work, and
needs modelx-cython, which needs a C compiler, so the models do not require it:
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
declaration, and one that returns a list is a Python object. So each input now reaches a
cell as a number, as `TD_FR_SEC` and `Euro_FR_SEC` were taught (USLIB-SEC-PLAN.md R1 to
R17), and first, each claim is one:

- **The claims in ITT payment, a cell each.** `ADE_FR_S` keeps a month's claims in a list,
  an element a claim duration, `itt_cohorts_raw(t)`, and in a second one after the cover's
  end has moved them, `itt_cohorts(t)`, and ages them by four lists of rates,
  `itt_rate_vectors()`. Here each is a cell of its month and its duration,
  `pols_itt_dur_raw(t, z)`: at `t_entry()` the share the companion gives; then at `z = 1`
  the claims the month before incepted, and at any other the claim one month younger one
  month earlier, less the month's exits,
  `pols_itt_dur_raw(t − 1, z − 1) × itt_surv_step(z − 1)`, the product `ADE_FR_S` forms. The
  claims after the transfer, `pols_itt_dur(t, z)`, are the same where the cover runs and 0
  past it, and recurse through nothing of their own. A test holds every element of the three
  lists to its cell, on every twin and every row of the splice, with the duration 0 and the
  one past the cap, which the lists do not have.
- **The seven sums over them, written out.** `ADE_FR_S` takes them with `sum`: the claims in
  payment, those the cover's end moves and those the month closes on, which are one sum
  here, `pols_itt_raw(t)`, read in the months of each; and the four exits, a claim that
  recovers, one that turns IPT, one that dies and one that stays. A compiled cell would run
  `sum` and its generator as Python objects, so each is a loop over the same terms in the
  same order, the youngest claim first, compensated as `sum` compensates floats from Python
  3.12, Neumaier's improvement of Kahan's summation, and it returns `ADE_FR_S`'s number to
  the last bit, which a test holds by `float.hex` on the ten twins of new business. An exit
  leaves out a claim that holds no life, as `ADE_FR_S`'s generators do, so that a rate that
  is not a number beside it never reaches the sum; reads its rates once a claim year, in
  which they are one number; and stops at the oldest claim the month can hold,
  `itt_dur_live(t)`: the cap, or the oldest the point opened with and the months since. So
  are the five sums `ADE_FR_S` takes elsewhere: the claims' total over the six kinds, the
  months of annuity a claim is worth, `itt_annuity_months`, and the three present values. On
  Python 3.11, whose `sum` adds left to right, `ADE_FR_S`'s sums part from these in their
  last bits, the recoveries in most months, and with them the healthy lives and every flow,
  by at most 1.2e-12 relative on its ten points of new business. Three residuals that are
  roundings about zero part too, by at most 1.1e-14, so the twin identity gives each a floor
  there and nowhere else; and the bit tests skip there, naming Python 3.11.
- **`idx`.** `Projection` is parameterized by the position of a point in the table, from 0,
  as `BasicTerm_SC` is: `Projection[12]` is point 13, and `point_id()` returns the label,
  which every refusal names. The position is what indexes the vectors below.
- **`Data`'s vectors.** Each model point attribute a formula uses is a `Data` vector of
  int64 or float64, one element a point, and a cell reads its point's element:
  `age_at_entry()` is `int(data.entry_age()[idx])`. Compiled, the vector is a typed
  memoryview, and the read is a load from memory. The two opening shares are vectors too,
  and the claims a contract in force brings an array of them, `pols_itt_dur_init_array`, by
  position and claim duration.
- **Text, decoded once.** A C cell holds no text, so `Data` decodes each text column a
  formula uses into the number it selects, for every point at once: the sex into `sex_code`,
  the row of the mortality and of the inception table it selects; the basis of the premium
  and that of the IPT into the flags `is_prem_on_crd` and `is_ipt_capital`; and the basis of
  the indemnity, with the share of income lost, into the one ratio it makes of the
  instalment, `indemnity_ratio`. The *franchise* factor and the ITT cap in whole months,
  which `Data` alone rounds, half to even as Python's `round` does, are vectors for the same
  reason. Each decodes as `ADE_FR_S` reads the column, which a test holds on every value a
  column can hold. `policy_id` selects no number: it is a label.
- **Tables indexed by integers.** `ADE_FR_S` interpolates mortality and ITT inception
  between a table's pivot ages, for the sex, and the CRD premium's scale, in every month.
  Here each is an array, `mort_table_array` and `itt_inception_table_array` by sex and
  attained age and `crd_rate_table_array` by age, interpolated once at every whole age from
  18 to 98 by the same arithmetic, held flat past the table's ends as `ADE_FR_S` holds it,
  so that the index is the age less 18. The three exits from ITT are arrays by claim year,
  and the *résiliation* rates one by policy year, a row of the file an element, from year 1;
  past its last year the cell that reads one bounds its key first, as `ADE_FR_S` does. No
  key a file gives sizes an array: the ages are those the contract admits, `Data`'s
  `rate_age_min` and `rate_age_max`, and the claims' durations the months of its
  `itt_max_days_max` (*What `Data` refuses*, above), whatever pivot ages a table names or
  durations an extract writes. The row of a sex a table does not rate holds NaN, and so does
  the claims' array at duration 0, and nothing reads either.
- **Codes.** A timing or a kind, which `ADE_FR_S` spells as text, is an int Reference named
  as the text: `BEF_NB = 0`, `BEF_DECR = 1` and `AFT_DECR = 2`, in the order of the month;
  and `DEATH = 0`, `PTIA = 1`, `ITT = 2`, `IPT = 3`, `LAPSE = 4` and `MATURITY = 5`, in the
  order `ADE_FR_S` adds them. A call reads as before, less the quotes: `claims(t, ITT)`. A
  string argument would give the cell a dictionary for a cache, where a code indexes a C
  array, so codes are numbered from 0 without a gap.
- **The claims' total, a code of its own.** `ADE_FR_S` totals the six kinds as `claims(t)`
  and `pv_claims()`, their `kind` defaulted to `None`. A default compiles as a keyword
  parameter the typing guard refuses, and `None` is no C integer, so the total is
  `claims(t, ALL)` and `pv_claims(ALL)`, `ALL = 6`.
- **The checks, loops.** `all` runs a generator, so each check is a loop over its months
  that returns `False` at the first that parts, and `check_crd()` a second one over the
  instalments before the valuation date, once `proj_len()` has been asked.
- **References computed with are floats.** An int Reference is a C `long long` compiled,
  which cuts a value that is not whole as it is set, and it reaches nothing but a refusal:
  the five bounds of the contract, and `Data`'s `future_horizon_mth`. `Data`'s
  `rate_age_min`, `rate_age_max` and `itt_max_days_max` size its arrays, so they ship as
  floats, `18.0`, `98.0` and `1095.0`, for `Data` to refuse one that is not whole by name in
  both engines.
- **No Python call.** No formula outside the reporting cells calls a Python builtin outside
  its refusals but `int`, `float`, `bool`, `abs`, `min`, `max` and `range`, which Cython
  turns into C on C numbers, and every `int` is of a C integer, an element of an int64
  vector or a bound.
- **Reporting cells stay Python.** `model_point()`, the five label accessors and the three
  reports return a table row, a column's own value and DataFrames, for a reader, for
  `run_sec.py` and for the comparison with `ADE_FR_S`. No other cell calls them, so they
  cost the projection nothing. `sex()`, `premium_basis()`, `indemnity_basis()` and
  `ipt_benefit_basis()` validate their column, as `ADE_FR_S`'s do, so each returns text or
  raises, and compiles to `str`. `policy_id()` returns a column that may hold a number, and
  `spec_sec.py` declares it a Python object. The five checks compile to C, each a `bint`.

The `Data` docstring lists its 37 vectors, arrays, extents and counts, each with the column
or file it comes from. The nine readers stay Python, returning DataFrames, a Series and a
path, and no compiled cell of `Projection` reads one. Every other cell of `Projection`, 126
of its 135, returns a C `bint`, `long long` or `double`, and caches a single value, or a C
array the spec sizes from the contract:

| Compiled to | Cells |
|---|---|
| a C array of 542 by `t`, of `double`, `long long` or `bint` | the 67 cells of `t` alone: every count, rate, amount and cash flow of a month; the clocks, the years and the attained age; the covers and `is_active`; and the checks' residuals |
| a C array of 542 by 7 | `pols_if_at(t, timing)` and `claims(t, kind)` |
| a C array of 543 by 37 | `pols_itt_dur_raw(t, z)` and `pols_itt_dur(t, z)`, the claims in ITT payment before the transfer and after it |
| a C array of 37 by claim duration | the 10 cells of `z` alone: the claim year, the three exit rates by year and by month, what is left of a claim, and the opening share |
| a C array of 421 | `crd(k)`, by instalment, and `loan_annuity(n)`, by their number |
| a C array of 7 | `pv_claims(kind)` |
| one `bint`, `long long` or `double` | the 42 other cells without a parameter: the point's numbers, flags and opening state, the ends of its frame, the instalment, the present values and the five checks |
| a Python object, or `str` | the 9 reporting cells |

The declarations the build generates, `_mx_classes.pxd` in the compiled package, are the
record of it, and none of `Projection`'s caches there is a dictionary.

modelx keeps a node for every cell it evaluates, and an edge for every read, where a list is
one of each whatever it holds. So a claim a cell costs more there than a list does, the
anchor cell's 240 months of `net_cf` taking 0.21 s where `ADE_FR_S`'s take 0.12; compiled,
reading one is a load from the array.

### The sample and the spec

mx2cy types each cell from the values the sample run passes it and gets back, and a cell the
run never calls compiles as a Python object. So `sample_sec.py` runs the three reports and
the five checks on every committed point, and then the cells no report reaches, or few
points do: `model_point()` and the five label accessors, which only a reader asks for;
`point_id()`, which only a refusal names; `franchise_days()` and `income_loss_ratio()`, read
through the factor and the ratio they make; `loan_annuity`, which a loan at a rate near 0
alone reads; `loan_interest_total()`; the annuity a claim is worth and the present values;
the count at `BEF_DECR` and `AFT_DECR`; the claims after the transfer at every duration; and
the CRD premium's scale, read by six points alone. The run takes the committed points alone:
the export reads the CSVs of the directory the build is made in, which in place is the
product directory. They leave branches untaken: a loan at a rate near 0, a *résiliation* a
dearer premium drives and its bound, the caps, and a power or a cash flow past the largest
float. That still types every cell, because every branch of a cell returns the one type its
others return, an amount a float in every branch, `0.0` off the books, and on points that
take those branches the compiled model computes modelx's numbers (above). The sample also
raises the recursion limit, which modelx raises and its export does not (*What a compiled
run needs*, below).

`spec_sec.py` gives the length of each C array, one per parameter name, and each covers the
furthest argument a cell is called with on a point the contract allows, in its frame and in
the month after it. The contract is three References: a loan of more than `loan_term_max`,
420 months, is refused, and so are a claim paid for more than `itt_max_days_max`, 1,095
days, and a contract issued more than `Data.future_horizon_mth`, 120 months, after the
valuation date. An age or a policy year bounds no cache: each indexes `Data`'s arrays.

| Parameter | Size | Derivation |
|---|---|---|
| `t` | 542 | `420 + 120 = 540` months, `t = 0 … 539`; the month after the frame, 540, whose count the last month's roll-forward reads; and 541, which that month's own residual reads |
| `t` with `timing` | 542 by 7 | the three codes of the count, held as wide as the kinds |
| `t` with `kind` | 542 by 7 | the seven codes, `ALL` the last |
| `kind` | 7 | the same |
| `k` | 421 | the instalments of the longest loan, and the capital borrowed at 0 |
| `n` | 421 | a number of them, up to all |
| `z` | 37 | the 36 months of the longest cap, and 0, where a claim's survival opens |
| `t` with `z` | 543 by 37 | every month of `t`, and one more to be no other cache's outer size, at each of the same durations |

An argument past its array raises `IndexError` rather than reading the wrong memory, and a
change to one of the three References needs its sizes recomputed and the model rebuilt. A
test asserts each size is still its derivation, and none has headroom but the claims by
month and duration, a month longer than the others, which keeps the two widths apart: Cython
reads each two-dimensional cache back, as a point is unpickled, through a temporary it
shares among the caches of one outer size, whatever their widths, so that at 542 the claims,
37 wide, would be read into one of 542 by 7. gcc and clang refuse that C and MSVC only warns
(UKLIB-SEC-PLAN.md §6.3), so a test reads the generated C on every platform. One width of 37
for all four would do as well, at 390,240 bytes more a point. One return type is given,
`policy_id()`'s, `object`: the column may hold a number.

### Two compiler directives

The library's `build_sec_cy.py` puts `# cython: infer_types=True, cpow=True` at the top of
the module mx2cy translates, before it compiles it, and on Linux and macOS compiles with
`-ffp-contract=off` and `-Werror=incompatible-pointer-types`. Without `infer_types` an
integer local, such as `y` in `itt_recovery_rate(z)`, stays a Python object, though the cell
is typed `double`; without `cpow`, `1 − (1 − q)^(1/12)`, the monthly rate of every decrement
here, is a complex power, which gcc computes with `cpow` rather than `pow`, and its last
bits can differ from Python's; and gcc fuses a multiply and an add where the target has the
instruction, one rounding where Python rounds twice. The tool's docstring has the detail,
and uslib's [`term_life/model-sec.md`](../../../uslib/products/term_life/model-sec.md) the
measurements that put each there. The compile tests hold each directive in the module's
first line, and a static test holds the tool's line to the two and no other:
`cdivision=True` would make `//` on C integers truncate where Python floors, which only a
full sweep would meet, through `duration(t)` before point 22's issue, and
`boundscheck=False` or `wraparound=False` would change what an `idx` outside the table
reads.

### What a compiled run needs

**Memory, and the release.** A compiled `Projection` ItemSpace is a C struct of 1,022,640
bytes, the type's basic size, which holds every cell's cache, 482,184 of them the two caches
of the claims, and deleting it, `del model.Projection[idx]`, frees nothing by itself: an
ItemSpace sits in reference cycles, and only Python's cyclic collector frees it. That is why
`run_sec.py --block` collects after each release, in its frame pass and in its projections
(*Run it*, above), and a test runs the compiled runner on the committed points and finds no
ItemSpace but the base alive after each collection.

**Stack, not recursion limit.** A compiled chain of cells calls C to C, on the C stack,
which the interpreter's recursion limit does not count, so the compiled model needs no limit
raised: the deepest call the contract allows runs under a limit of 18. What it needs is
stack. The deepest is a cold `net_cf` in the last month of the longest loan, on a borrower
of 35 whose covers run all of it: 420 months back to `t_entry()`, one cell a month and at
most 14 more in modelx, which a test holds, whether the IPT is a state or a capital and
whether the loan is drawn now or 120 months on. Compiled with MSVC, it commits 136 KiB of
its thread's stack, as the heads of the healthy count's chain and of the claims' do, and
those of the IPT's and of the exits' some 104; so it runs on a thread of 192 KiB and not on
one of 128, Windows reserving a thread's stack in steps of 64 KiB, so that no size between
measures the need more closely. A test runs every chain's head at the longest loan in a
thread of 1 MiB, the stack Windows gives a program's main thread unless the program is
linked for more, and again on the main thread, which is where `run_sec.py --cython` runs.
gcc's frames differ from MSVC's, and the `cython_fr` CI job, which runs the test on Linux
and on Windows, is the check on them. The export recurses in Python instead: `net_cf(419)`
needs a recursion limit of 881 there, and the reports and checks, which run in ascending
`t`, 35 from a script's top level, so `sample_sec.py` sets 4,000.

### What it refuses

What modelx refuses of a table, a point or an assumption, the compiled model refuses with
the same message. On a model just imported, where every Reference is set (*Building it*,
above), the two part on three things, each said below: an argument outside a cache, a finite
argument that is not a whole number, and a Reference its C type does not hold as it was set.
modelx raises its `FormulaError`, which quotes the error; compiled, the `ValueError` itself
propagates. A test holds the in-force suite's refusals to modelx's, compiled, message for
message, on an extract labelled otherwise than by position: each malformed row of the table
and of the claims, each assumption table a reader cannot read, each point the frame refuses,
each Reference off its domain, in double precision and in single, a contract past an array
of `Data`'s, a cash flow that is not a finite number, a claim of no month and a code no cell
takes.

A message prints each Reference as the compiled model holds it: a rate, an amount or a
factor as a float, and a bound that is an int as an int. So a rate written as an int, 2, or
a bound written as a float, 19.0, gives one message in both engines, which a test holds for
each Reference a refusal prints. The five bounds of the contract and `Data`'s
`future_horizon_mth` are ints, C `long long`s compiled. modelx refuses one that is not a
whole number below `2**53`, by name, the five on every point and the horizon in `Data`; the
compiled model raises as NaN, an infinity or a number past the C type is set, naming
nothing, before anything computes, and truncates a float as it is set: `issue_age_min` 18.5
runs compiled as 18, and the horizon 12.5 as 12, which modelx refuses by name. A test holds
what the compiled model does as each is set. No formula but the refusals reads a bound, so
it changes no number of a point both engines accept. So set each bound as a whole number.

- What `Data` cannot decode or hold, naming every point at fault: a `point_id`, an age, a
  term or a duration that is not a whole number, or is `2**53` or more in size, which an
  int64 vector cannot hold and numpy would cast without a word. A key written as a float, an
  age `55.0`, is read by its value, as `ADE_FR_S`'s lookups match it, and an assumption
  table's key `2**53` or more in size is refused, naming the file, the column and its lines.
- An attained age or an ITT cap past the end of an array of `Data`'s, on a contract one of
  the bounds has been moved to admit, naming the point, the file and `Data`'s Reference; and
  a claim of no month, by the cells of a claim duration,
  `the months of a claim count from 1, and 0 is none`, where `ADE_FR_S`'s lookup raises
  `KeyError`.
- A power past the largest float, which Python's float power refuses with `OverflowError`
  where C's `pow` gives an infinity: `inflation_factor` and `disc_factor` call Python's own
  power where their own is infinite, so that the compiled model raises the platform's
  message as modelx does (uslib's *Record — M22* form), rather than carry an infinity on.
  Only an input far outside the product reaches either: an inflation above 10,134,187 a
  year, or a discount rate within 1.4e-7 of −1, over the longest frame. An inflation that is
  not finite, which `proj_len()` refuses, gives the cell asked alone the NaN or the infinity
  `ADE_FR_S`'s gives, in both engines.
- A cash flow that is not a finite number, by `net_cf`, naming the point, the month, the
  premiums, the claims and the expenses: amounts past the largest float, which `ADE_FR_S`
  reports as an infinity or a NaN. `check_benefit_split` fails where its own tolerance is
  infinite; no check reads the premiums, the expenses or the net flow.
- A timing or a kind no cell takes, by the cell, as `ADE_FR_S`'s are: `invalid timing`,
  `invalid kind`.

No formula divides by a number that can be 0: the instalment is a capital over an annuity,
which is above 0 at every rate and term the frame admits, and the premium's gap a ratio to a
market premium that is.

An argument outside a cache raises `IndexError` in the compiled model alone. modelx answers
0 where the month is off the frame, `net_cf(542)` or `net_cf(-1)`, where no claim is,
`pols_itt_dur(5, 37)`, or `pols_itt_dur(542, 1)`, whose month its own cache holds and the
others do not, and past the last instalment, `crd(421)`; answers `crd(-1)` with the capital
borrowed; computes the policy clock, `duration_mth(542)`, the two factors,
`inflation_factor(542)` and `disc_factor(542)`, the annuity `loan_annuity(421)`, and what is
left of a claim past the cap, `itt_surv(37)`; and refuses a code past the arrays' width,
`pols_if_at(0, 7)`, and a claim's month below 0, `itt_mort_rate_mth(-1)`, in its own words.
`check_pols_roll_fwd_resid(541)`, inside its own cache, reads the month after it. An `idx`
past the last row is refused in both, with an `IndexError` at the first read of a vector,
and `Projection[-1]` reads every vector at its last element in both, so it is the table's
last point, under that point's own `point_id()`; the compiled refusal test holds both
against modelx.

A finite argument that is not a whole number is cut to one, toward 0, as it is passed to the
compiled model, where each is a C `long long`: `net_cf(1.5)`, on which modelx raises
`IndexError`, is `net_cf(1)`; `loan_annuity(1.5)`, on which it raises `TypeError`, is
`loan_annuity(1)`; `duration_mth(1.5)` and `crd(0.5)`, which modelx computes between two
months, are `duration_mth(1)` and the capital borrowed; `itt_surv(1.5)` and
`claims(0, 1.5)`, which modelx refuses, as a claim of no month and as a kind it does not
take, are `itt_surv(1)` and the PTIA's; and `Projection[1.5]` is the table's second point,
where modelx raises `IndexError`. And a Reference is held in its C type whatever it is set
to: a rate set as a numpy `float32` is held in double precision, where modelx computes with
it in single, as `ADE_FR_S` does, and their numbers part, but for `inflation_rate`,
`disc_rate` and `lapse_rate_max`, which are read in double in both. A single holds seven
digits, fewer than a check allows: at a `claim_admission` of `float32(0.9)`,
`check_benefit_split()` is false on point 14 in modelx, and true compiled. And a file's name
set as a `pathlib.Path`, which modelx reads, raises `TypeError` as it is set. So pass whole
numbers, set a rate as a Python number, and name a file by a `str`. The same tests hold what
the compiled model does with each.

A rate a factor carries above 1, the PTIA's, the ITT inception's or the IPT mortality's, and
a *résiliation* rate above `lapse_rate_max` are not refused but capped, in both, as
`ADE_FR_S`'s are, and a compile test holds the two engines equal on points where each cap
binds, and where the gap to a dearer market is floored at 0.

### Speed

`python tools/bench_sec_cy.py frlib/assurance_emprunteur` builds the model into a temporary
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
| compiled | 6,006 | 0.573 ms (0.569–0.580) | 0.999 ms (0.989–1.00) | 87–88 MB |
| export | 616 | 14.2 ms (14.1–14.4) | 14.5 ms (14.4–14.6) | 78–79 MB |
| modelx | 132 | 220 ms (219–223) | 221 ms (221–226) | 144–145 MB |

On `net_cf` the compiled model runs 25 times its export (24.7 to 24.9 over the three), and
on `result_cf`, where building the DataFrame takes about two fifths of its time, 15 times
(14.4 to 14.7); it runs 384 times modelx on `net_cf` (384 to 385) and 221 on `result_cf`
(221 to 226). The release keeps a block flat: the compiled model's peak grew by 0.4 to 1.1
MB over its 6,006 points, where modelx's grew by 52.6 to 53.2 MB over its 132. Reading the
eight files and building every `Data` vector and array for those points took 0.055 s, and
asking every point for its frame, the runner's first pass, 0.094 s. Every engine, loop and
run summed `net_cf` over a copy of the table to the same −629,382.79, to 1e-9 relative.

Measured on 2026-12-31 on a desktop otherwise in light use, an Intel Core i7-12700KF of 12
cores and 20 logical processors. Eight of the cores are fast and four slow, where a Python
loop takes 1.8 times as long and where Windows may keep a process that runs in the
background, so every process was held to the eight, processors 0 to 15. Windows keeps no
load average, so what else ran was sampled every 2 s instead: over the three runs the
machine was 8.5 to 10.0 % busy, 5 % of it one engine's process, and the processes that were
not the tool's took 1.3 to 2.4 %, the antivirus scanner, the file indexer and Windows' own
the most. Windows 11, Python 3.13.18 and MSVC 14.37, with modelx 0.33.0, modelx-cython
0.1.0, Cython 3.3.1, numpy 2.5.4 and pandas 3.1.1.

## Tests

- **The twin identity.** `tests/test_model_conventions_fr.py` holds the ten twins issued at
  the valuation date to `ADE_FR_S` in every cell at every argument its own sweep evaluates,
  to 1e-9 relative with no absolute floor. `tests/test_assurance_emprunteur_fr_sec.py` holds
  them bit for bit, and holds points 9 and 10, S's two claims, to S under a flat lapse
  table, the cells that say when the contract began aside. So `ADE_FR_S`'s worked example,
  which `tests/test_assurance_emprunteur_fr.py` asserts, holds here with no number restated.
  The kinds and the timings are compared as the codes of the same names, `ADE_FR_S`'s
  totals, `claims(t)` and `pv_claims()`, with `claims(t, ALL)` and `pv_claims(ALL)`, and
  every element of the lists it keeps a month's claims in with its cell. On Python 3.11,
  whose `sum` adds left to right, three residuals that are roundings about zero are compared
  at an absolute floor (*The compiled model*), which a test holds to where `sum` adds so and
  to those three cells; and the ten twins, bit for bit elsewhere, to 1e-9.
- **The splice**, in the same module, as are the rest: each point of `ADE_FR_S` restated in
  force at the months where a cohort first incepts, an IPT is first reached, a policy year
  turns, the vector fills and the covers end, and at the loan's last two, continues the S
  projection in every cell and in S's two reports. A core of the cases runs by default,
  and the full grid with `FRLIB_SEC_FULL=1`; a test asserts that the core reaches every
  branch, opening share and side of every `min` and `max` the full grid does. Inflation is 0
  in both models, and what ships neutral is on: a market premium of half, on which the
  *résiliation* bound binds in some years and not in others, a selection load and an
  admission below 1. Five variants of S's points, in a copy of S's table that is never
  committed, reach what S's own cannot: two and a half policies; covers that end a year
  apart, past the last age a table rates; claims paid for a year at most; an age below the
  first rated; and an IPT paid as a capital beside a *quotité* and an indemnity, on a loan
  and a cap that end inside a year.
- **The comparison itself.** Every cell is compared to 1e-9 relative with no absolute floor,
  but four of the checks' residuals, whose value is 0, each held to a tenth of what its
  check tolerates, which no parting comes within a tenth of.
- **Future new business**: issued one month to ten years after the valuation date, a point
  is the S projection moved on, with zeros before issue and no table read there.
- **History**: each opening share is read on a state S reached under other References than
  today's, and the cell it opens holds it; and the product, written out month by month in
  the test alone, with the months before the valuation date at the assumptions of then and
  those from it on at today's, agrees with the model on points in force when each Reference
  and each table is changed in turn, and when all are.
- **How it computes**: on every row of the splice's grid no count is negative, no cell on
  the books reads a month before issue, none reads beyond `t + 1`, and none raises. Every
  point's reports run under a recursion limit of 40, which a recursion backward over the
  frame would exceed; and each chain, called cold on the longest loan, runs one cell a month
  and at most 14 more, and no cell it recurses through builds text, whose code a compiled
  frame would hold at every level.
- **Counts**: the roll-forwards close; multiplying `policy_count` by 2.5 multiplies every
  flow and moves no per-policy value; a point restated a month on from what this model
  carries continues its own flows; and the checks close on ten million policies.
- **Validation and regeneration**: each malformed row of the model point table and of the
  claims, and each assumption table a reader cannot read, is refused with its whole message,
  on an extract's labels too, each rule just past what it accepts; each Reference at the
  nearest value outside its domain, at NaN and at the infinities, in double and in single
  precision; every state `ADE_FR_S` reaches is accepted, to the last digit and as an
  extract carries it, each share to six decimals and the claims that round to none left
  out; and the two committed files are what `ADE_FR_S` generates.
- **The checks themselves**: each holds its residual to the tolerance it states, a
  thousandth inside and a thousandth past it; fails where any number it reads is NaN, or
  where its tolerance is infinite; and fails where what it guards is broken, with the checks
  that read the same number and no other.
- **The product's own facts**: the three caps, the gap's floor and the *résiliation* bound;
  a loan at a rate of 0, near it and on both sides of the threshold, against exact
  arithmetic; the CRD premium struck on the policy's anniversaries and on another scale; a
  claim's stay to its cap; the transfer at the covers' end, by an extract of either side of
  it; an extract of admitted claims, the refusals to come a load on the inception; expense
  inflation from the valuation date; every cell's value off the books; the block; an extract
  without the generator's columns, labelled otherwise, and a table without `policy_id`;
  `run_sec.py`'s numbers, what stops it before it prints, and a block of new business, which
  needs no claims; what the source's computed cells may hold; the docstrings, read through
  docutils as the docs build reads them; the columns and the rewritten cells this page
  names, each row of its two tables of departures read against the formulas as they stand,
  and, in the full grid, the values and the shares of its two tables under *Why each is
  carried*, and the five amounts in euros that follow them; and the shared input tables.
- **The C step's representation**, in modelx, in seconds: the seven sums over the claims,
  the kinds' total, the months of a claim's annuity and the three present values are
  `ADE_FR_S`'s by their bits on the ten twins of new business, each taken in its order, each
  compensated, and a claim that holds no life left out, and none formed older than the month
  can hold, each bit test skipped on Python 3.11, whose `sum` adds left to right; every
  value each column can hold decodes as `ADE_FR_S` reads it, from tables whose keys stand in
  no order, and a rate no formula reads may hold words; every ITT cap from 16 to 1,095 days
  rounds to its months; every rate, at every age from 18 to 98 and every claim and policy
  year, is `ADE_FR_S`'s by its bits, on the shipped tables and on others; each label is
  `ADE_FR_S`'s value of its column on a table whose policies are named by numbers; `Data`'s
  three extents are those of the contract's bounds, are refused off their domains, and a
  contract past one is refused until it is moved, and no other point with it, and is
  `ADE_FR_S`'s once it is; the padding is NaN, and no reader reads it; each `Data` vector is
  the int64 or float64, of the shape and from the column or file, the `Data` docstring's
  table states, and each code the value the `Projection` docstring's *Codes* states; a table
  whose every amount is a whole number is read alike; each cell without a parameter returns
  a Python number, and a float Reference set to an int changes no cell's type;
  `spec_sec.py`'s sizes, which this page's tables state, and `sample_sec.py`'s recursion
  limit are what their comments derive; the runner rebuilds in place exactly when a source
  is newer than its build, stops where the build fails, where its package is not compiled
  and where its library carries no build tool, and collects each point it releases in both
  its passes; a cash flow that is not a finite number is refused in its month; and the two
  powers past the largest float raise what `ADE_FR_S` raises. And
  `tests/test_compiled_conventions_fr.py`, on every compiled model of the library, without a
  compiler: each computed cell returns one Python type at every argument the compiled
  comparison calls it with, none builds a text but to raise, and `sample_sec.py`, run on the
  model's export, gives every cell a value.
- **The compiled model**, where modelx-cython and a C compiler are installed: compiled,
  every cell computes what modelx computes, at every argument a full sweep evaluates and at
  every code, claim duration and instalment, on the committed points, on the splice grid, on
  the longest loans at the oldest ages, at a cap of 36 months, of 25 and of 12, on loans
  either side of the rate below which one is summed, where each bound decides, past the
  largest float, and on keys written as floats, bit for bit on x86-64; each label, on
  policies named by numbers and on a table without their column, is modelx's; every case the
  in-force suite refuses it refuses as modelx does, message for message, and it raises
  `IndexError` past its caches and past the table's last row; an int Reference set to NaN
  raises `ValueError`, and one set to an infinity `OverflowError`, as it is set, naming
  nothing, and one set to a value that is not whole is truncated, as an argument is; the
  deepest cold call of every chain at the longest loan runs on a stack of 1 MiB and on the
  main thread; each cache is read back through a temporary of its own shape; a Reference set
  late clears no cache; and `run_sec.py --cython` prints what modelx prints, stops at claims
  the model refuses before it prints any, and collects each point in both its passes. A test
  with no compiler holds every C4 comparison's `also` to the codes, the claim durations and
  the instalments each cell takes in modelx, row by row.
- **The fingerprint**: every committed point's `result_cf()` and `result_pols()` in brief,
  frozen as the in-force step left them, before anything was changed to compile, which every
  later version must reproduce, the compiled model by computing what modelx computes.

```bash
python -m pytest tests/test_assurance_emprunteur_fr_sec.py -q
# the full grid
FRLIB_SEC_FULL=1 python -m pytest tests/test_assurance_emprunteur_fr_sec.py -q
python -m pytest tests/test_model_conventions_fr.py -q -k ADE_FR_SEC
python -m pytest tests -q -m cython                      # frlib's compile tests alone
```

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[REG-R22]: #frlib-reg-r22
[REG-R23]: #frlib-reg-r23
[std]: #frlib-std
<!-- END generated citation links -->
