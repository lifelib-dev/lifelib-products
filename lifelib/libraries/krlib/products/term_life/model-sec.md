# In-Force Implementation Notes

**Status:** Draft, 2026-12-20. `Term_KR_SEC` is [`Term_KR_S`](model.md) taught to project
from a valuation date. Besides policies issued at that date, it takes policies already in
force there, in any month of any 보험기간 (*boheom gigan*, policy term) or 갱신형
(*gaengsinhyeong*, renewable) cycle, and policies to be written in the ten years after it,
as lifelib's `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`. The product is the
one [`product-spec.md`](product-spec.md) specifies and
[`technical-notes.md`](technical-notes.md) models; this page says what running in force
changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in
`BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the
model takes at its C step (KRLIB-SEC-PLAN.md KR2). At this stage, `"E"`, it runs in
modelx alone: its timings and kinds are `Term_KR_S`'s strings, `Projection` takes a
`point_id`, and its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `Term_KR_S` on another time axis, and it reads `Term_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced, and so are the
> anchor cell's ₩15,080 a month and the 갱신형 renewal ladder [S12] [S7]; everything
> else is a **[std]** standardization, the mortality table a documented construction.
> Replace them with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/term_life/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/term_life/run_sec.py 15         # point 15: the 갱신형 anchor in force 130 months
python products/term_life/run_sec.py --block    # every model point, summed row by row
```

The first prints the twelve rows `run.py` prints for `Term_KR_S`'s point 1, with the
policy counts behind them. Three lines to the same thing for point 15:

```python
import modelx as mx
model = mx.read_model("products/term_life/Term_KR_SEC")
model.Projection[15].result_cf()     # point 15, the 갱신형 anchor in its second cycle
```

`Projection` takes a `point_id`, as `Term_KR_S`'s does: `Projection[15]` is point 15.
`result_cf()` has `Term_KR_S`'s columns — `pols_if`, `premiums`, `claims_death`,
`claims_acc_death`, `claims_accel`, `claims_maturity`, `claims_lapse`, `claim_expenses`,
`expenses`, `commissions` and `net_cf` — with one row per month from the valuation date,
`t = 0 … proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`Term_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "jeonggi boheom", the
renewal structures "gaengsin" and "bi-gaengsin", the age basis "boheom nai", and amounts
are in KRW.

The runner is jplib Term's, `--cython` and `--build DIR` included, so that the C step
changes nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

The model runs on two clocks, and each formula reads the one its quantity belongs to.

- **`t`, the valuation clock**, counts months from the valuation date. `t = 0` is the
  valuation month for every model point, however old the policy, and the frame runs
  `t = 0 … proj_len() − 1`, where `proj_len()` is the number of months from the valuation
  date to the end of cover.
- **`duration_mth(t)`, the policy clock**, counts the months the policy has been in force
  at time `t`: `duration_mth(t) = duration_mth_init() + t`, with `duration_mth_init()` read
  from the model point. The contract runs on it: `policy_year(t) = duration_mth(t) // 12 +
  1`, the lapse curve's year, `age(t) = age_at_entry() + duration_mth(t) // 12`, the
  attained 보험나이 (*boheom nai*, insurance age) the mortality table is read at, and the
  renewal index `k = 1 + (duration_mth(t) // 12) // n` on a 갱신형 point. `end_mth()` is
  `Term_KR_S`'s frame from issue on that clock, the policy month cover ends at.
  `BasicTerm_SE` reaches the same numbers by adding one a month, a recursion as long as
  the frame; the closed form needs no such chain of calls.

Point 15 is the 갱신형 anchor in force 130 months. At `t = 0` it is in policy year 11,
its second cycle, at attained 보험나이 50, and its frame has 350 rows, `t = 0 … 349`;
`Term_KR_S` projects the same months as its rows 130 to 479. Its second cycle ends at
`t = 109`, policy month 239, and its third, priced at today's scale, starts at
`t = 110`. Point 23 is the same anchor to be issued 13 months after the valuation date:
`duration_mth(0) = −13`, it is on the books from `t_entry() = 13`, rows 0 to 12 are
zeros, and its frame has 493 rows.

| Read on the policy clock | Read on the valuation clock |
|---|---|
| the mortality table at the attained 보험나이; the lapse curve by policy year over the 납입기간 (*nabip gigan*, premium-paying period); the renewal index, and through it the premium of each cycle and the months it renews in; the renewal decline in a cycle's last month; the months the premium is payable in, to 납입완료 (*nabip wallyo*, the end of premium payment); the waiver's reset in a renewed cycle's first month; renewal commission from the second policy year; the commission at 갱신 in a renewed cycle's first month; the maturity at the end of cover | expense inflation, `inflation_factor(t) = 1.02^(t // 12)` |

Expense inflation alone runs on `t`, stepping on each anniversary of the valuation date, so
the maintenance charge is in valuation-date won, for every point alike. Acquisition,
₩120,000 per policy issued, and the initial commission, 60% of the first cycle's annualized
premium, are charged in the issue month and not inflated, as in `basiclife/BasicTerm_SE`.

Because row `t` is the same month for every point, the frames of a block line up and sum
row by row, which is what `run_sec.py --block` prints:

```python
import pandas as pd
labels = model.Data.model_point_table().index
frames = [model.Projection[label].result_cf() for label in labels]
block = pd.concat(frames).groupby(level="t").sum()
```

On a point issued at `t = 0` the two clocks coincide, and the model computes what
`Term_KR_S` computes: every cell the two models share agrees at every argument `Term_KR_S`
evaluates in its sweep, but two whose meaning changed, `pols_if_init()`, now the count
already in force at the valuation date, 0 for new business, and `model_point()`, a row of
another table; and `result_pols()`, which gains `pols_new_biz`. Beyond those arguments one
cell departs where no formula reads it: on a 갱신형 point, `cum_prem_pp(t)` from the first
갱신 on, which `Term_KR_S` sums over the premiums each cycle was priced at and this model,
reading it on a 만기환급형 alone, takes as the month's premium times the months.
`Term_KR_S` charges acquisition and the initial commission on the count in force at
`t = 0`, which on such a point is the count issued, so the two agree at any count.

## The in-force interface

The model point table is `model_point_table_sec.csv`. It carries `Term_KR_S`'s columns,
its count restated as the in-force interface under `basiclife/BasicTerm_SE`'s names, and
two columns of opening state; the 부활 (*buhwal*, reinstatement) pool goes in a companion,
`lapse_pool_sec.csv`. Each is measured at the **valuation instant**, the start of month 0,
after month −1's reinstatements and before any month-0 event. An event that falls at the
valuation date itself is month 0's, the projection's first, made at the References and the
tables of the valuation date, as it is on a policy issued then, and is not history
(USLIB-SEC-PLAN.md D6, precised at its M7): on a point valued in the first month of a
renewed cycle, that 갱신 is priced at today's scale, the waiver resets and the commission
at 갱신 falls at `t = 0`. Each column is what the policy has had, never re-derived from a
Reference or a table, which is an assumption from the valuation date on, so that an
assumption changed there reaches back over no month already run (UKLIB-SEC-PLAN.md K14):

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `policy_count` | policies, not necessarily whole | for a point in force, the start of month 0, after month −1's reinstatements; for any other, its issue month | the policies in force at the valuation date, for a point already in force; the policies issued, for one issued at or after it |
| `duration_mth` | whole months | the valuation date | the policy's age in months: positive in force, 0 for a policy issued at the valuation date, `−k` for one to be issued `k` months later, with `k` at most 120 as shipped |
| `premium_mth_pp_init` | whole won a month, above 0 | the start of the 보험기간 under way, at the scale then in force | the monthly premium of the 보험기간 under way, one cycle on a 갱신형 point and the whole term on a 비갱신형 (*bigaengsinhyeong*, non-renewable) one: history, since rate cards, the class table, the mortality table behind the unpublished cells and the 적용이율 (*jeogyong iyul*, pricing rate) are repriced; present only on a point in force whose term under way began before the valuation month, and blank elsewhere, where the term under way, if any, starts at the valuation date or later and is priced at today's scale |
| `wop_waived_frac_init` | a share of the policies in force, 0 to 1 | the start of month 0 | the share whose premium is waived under the 보험료 납입면제 (*boheomryo nabip myeonje*, premium waiver); 0 without the waiver, in a 갱신형 cycle's first month, where it resets [S6], and from 납입완료 on. The 장해 (*janghae*, disability) test sits in the trigger, so there is no deferral and no pipeline |

The companion `lapse_pool_sec.csv` is keyed `(point_id, lag)` and holds, for each point in
force, one row for each of its last `min(W, duration_mth)` months, `W` the 부활 window in
months, 36.0 as shipped [S2]:

| Column | Unit | Measured at | Meaning |
|---|---|---|---|
| `lag` | whole months, 1 to `min(W, duration_mth)` | — | the vintage: the lapses of the policy month `lag` months before the valuation date |
| `lapse_pool_init` | lives, counted as the policies are, 0 or more | the start of month 0 | that vintage's lives still in the 부활 window, after the reinstatements of the `lag − 1` months since, `L(d − lag)(1 − ρ)^(lag − 1)`, `L` the lapses as `policy_count` counts the policies and `ρ` the monthly reinstatement rate |

Every point in force carries its pool, whether the reinstatement module is on or off, as
`Term_KR_S` tracks and publishes the pool either way, and a Reference can switch the module
on at the valuation date (KRLIB-SEC-PLAN.md §9 item 12). The pool is measured at the
valuation instant, not at each vintage's lapse: held as the lapses, the months already run
would be run again at today's reinstatement rate. It is not a ratio to the count in force,
so a point in cover that counts no policy in force keeps the lapses its pool can take back,
and reinstates them. It has one column where jplib's Term carries two: `Term_KR_S` has no
selective lapsation, so no share of the issued cohort reads the pool, and the same lives per
policy issued would have no reader.

The model reads every column of `model_point_table_sec.csv` but five, `policy_id`, `note`
and the three that record where the generator took each shipped row from, `row_kind`,
`source_policy_id` and `source_mth`: no cell or check reads them, and an administration
extract need not carry the generator's three. `run_sec.py`'s report reads those three where
the table has `row_kind`, to name the row of `Term_KR_S`'s table each point was taken from,
and leaves that out where the table has none; a table with `row_kind` but without either of
the other two meets `KeyError` there. The report names each point by its `policy_id`, and
meets `KeyError` on a table without the column; `note`, the description `Term_KR_S`'s table
gives each point for its reader, it does not read. The model reads every column of
`lapse_pool_sec.csv`.

The premiums paid to date, which the 만기환급형's (*mangi hwangeuphyeong*, return of
premium) maturity benefit returns, need no column: a 만기환급형 point is 비갱신형, which
`Data` holds, so they are the premium of its one term times the months it has fallen due,
`premium_mth_pp(t) × min(duration_mth(t) + 1, 12 n_p)`, `Term_KR_S`'s sum over the months
from issue exactly, each premium a whole number of won (KRLIB-SEC-PLAN.md §6.1, *Decided*
2).

`Data.model_point_table()` checks the table as it reads it, and refuses, naming the column
or every point at fault, by 18 rules in turn, the first that fails raising: a table without
one of the columns a formula or a check reads, `point_id` among them; a `point_id` twice;
a count that is not a number, zero or more; a `duration_mth` that is not a whole number of
months below `2**53` in size, or that issues a policy more than `future_horizon_mth` months
after the valuation date, a horizon itself refused unless it is a whole number of months,
0 or more; a module flag, `acc_death`, `waiver`, `accel` or `reinstatement`, that is not 0
or 1, since `Term_KR_S` reads each with `bool`, and `bool` of a blank is True; a `sex`, a
renewal structure, a rate class, a maturity form, a premium mode or a contract boundary it
does not know, `premium_mode` other than `monthly` among them, which `Term_KR_S` projects as
월납 (*wollap*, monthly payment) whatever the column says; an issue age, a term, a payment
period or a ceiling that is not a whole number below `2**53` in size, and an `expiry_age`
on a 세만기 (*semangi*, to-age) point, `term_y` 0, each of which `Term_KR_S` reads with
`int`, cutting a fraction off without a word (JPLIB-SEC-PLAN.md §4, *Decided at the review
of M17*); a sum assured that is not a number above 0; a term, an expiry, a payment period
or a unit of cover the contract does not write (`product-spec.md`): a 년만기 (*nyeonmangi*,
fixed-year) term of 10, 20 or 30 years, a 세만기 expiry of 60, 65, 70, 80 or 90, the
갱신형's 10-year cycle, 전기납 (*jeongi-nap*, whole-term pay) or 10 or 20 years, 전기납 on a
갱신형 point, and cover in units of ₩10,000,000, each held to its menu as a code is to its
set; a 갱신형 만기환급형, which the contract does not write (§6.1, *Decided* 2); a 세만기
expiry or a 갱신형 ceiling at or below the issue age, and a shortened payment period not
shorter than the term; a waived share outside 0 to 1, or other than 0 where `Term_KR_S`
holds it 0; and a premium of the term under way that is missing where it is read, not a
whole number of won above 0, or present where it is not. The decline at the end of the
cycle under way divides by that premium, so a premium of 0 is no state a policy can hold
(§6.1, *Decided* 4). `Data.lapse_pool()` refuses a pool row naming a point the table lacks,
a lag twice, a lag that predates issue, and lives that are not a number, zero or more. Each
assumption table is checked before a value of it is read, in the cell the projection asks
first: a key that is not whole, gapped or repeated, a code no point holds, and a rate that
is blank, text, infinite or outside its range, a mortality rate of 0 and a first-year lapse
rate of 0 among them, which the accidental share and the lapse curve divide by, each named
with its lines; and a read past the mortality table's ages is refused naming the point.

`proj_len()` refuses what depends on the projection's References, which `Data` cannot read,
naming the point:

- on every point alike, first, a Reference set to a value some point would read as another,
  by which a check would pass whatever its residual, or whose refusal could not be formed
  (KRLIB-SEC-PLAN.md §4, after JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and
  Term's pool*, *of M5* and *of M7*): a contract bound on an age, `issue_age_min`,
  `issue_age_max` or `renew_ceiling_max`, which only refusals read, not a finite number, at
  NaN bounding nothing and at an infinity bounding nothing or its refusal's `int()` raising
  `OverflowError` in place of the message, or not a whole number; `sum_assured_min` or
  `sum_assured_max` not a finite number; an infinity of `mort_be_factor`, which the
  mortality cap would read as certain death, NaN in it staying accepted; `roll_fwd_tol` or
  `cash_tol` not finite, at infinity passing every check and at NaN or minus infinity
  failing each, every check reading `proj_len()` first; and every Reference a module, the
  renewal structure or a payment period reads not finite, the elasticity of the decline
  and the commission at 갱신 among them, on every point, where their ranges below are
  refused on the points that read them. `Data` refuses `future_horizon_mth` not finite the
  same way, and not a whole number of months;
- a point the contract does not issue: an issue age outside `issue_age_min` to
  `issue_age_max`, 19 to 65; a 갱신형 ceiling above `renew_ceiling_max`, 보험나이 80; and a
  sum assured outside `sum_assured_min` to `sum_assured_max`, ₩30,000,000 to ₩500,000,000
  (`product-spec.md`). `Term_KR_S` projects an issue age of 85 on a 20-year point to 104,
  every check True, raises `KeyError` at 18, and projects a ceiling of 85 over 540 months;
- a point whose cover ended at or before the valuation date;
- a `lapse_be_factor` below 0, or one that takes the lapse table's largest rate past 1,
  where `Term_KR_S`'s monthly rate `1 − (1 − w)^(1/12)` has no real value and its counts go
  complex with every check passing;
- on a shortened-pay point, a `prem_int_rate` at or below −1, where the uplift's discount
  factor is not positive;
- on a 갱신형 point, `renewal_decline_base` or `renewal_decline_max` outside 0 to 1, a
  domain chosen, a share's range: past 1 the decline would take more lives than are left,
  and below 0 it would add lives;
- on an acceleration point, `accel_cap` or `accel_full_limit` below 0; `accel_share_max` or
  `accel_take_up` outside 0 to 1, a take-up past 1 paying negative death claims;
  `accel_disc_rate` at or below −1; and `accel_prognosis_months` that is not a whole number
  of months, 0 or more, a domain chosen, where `Term_KR_S` takes 6.5 without a word;
- on a waiver point, `wop_inc_rate` or `wop_rec_rate` outside 0 to 1, and on a
  reinstatement point, `reinstate_rate`: past 1, the monthly rate `1 − (1 − r)^(1/12)` has
  no real value, which `Term_KR_S` projects as a complex number, and below 0 it is real
  and negative, refused as a domain chosen, a probability's range;
- a `reinstate_window` that is not a whole number of months, 0 or more: a domain chosen,
  the contract's window being 36 months [S2], where 30.5 would project, and below 0 no
  pool could hold its lags. It ships as the float 36.0, and `accel_prognosis_months` as
  12.0, so that a value that is not whole is refused as set, where an int Reference would
  be truncated once the model compiles (§6.1, *Decided* 5);
- a point in force whose pool does not hold exactly one lag for each of its last
  `min(W, duration_mth)` months.

A Reference the frame accepts at a value that is not finite changes a number only on a
point where a check then fails: NaN of `mort_be_factor`, and the expense inflation, the
three expenses and the initial and renewal commission rates at NaN or either infinity,
make the cash flow statement's residual NaN wherever they reach. Where one reaches no month
nothing changes: the inflation on the two committed points whose frames end within a year,
NaN or an infinity to the power 0 being 1. A test holds each such value on every committed
point, naming those points.

## The model points

No row of `model_point_table_sec.csv` or of `lapse_pool_sec.csv` is typed by hand. Every
one is generated from `Term_KR_S` and its table by `tests/kr_sec_support.py`, from the
`Term_KR_SEC` entry in its `SEC_SPECS`, and the tests regenerate both and compare, so an
edit to a `Term_KR_S` row reaches them or fails the suite. In the source repository,
`python tools/gen_sec_points.py Term_KR_SEC` writes them.

| Point | Kind | From | At the valuation date |
|---|---|---|---|
| 1 to 10 | twin | S points 1 to 10 | issued at `t = 0`: `Term_KR_S`'s worked example, its renewal structures, boundaries, payment periods, forms and modules |
| 11 | derived | S point 1 at S month 130 | the anchor cell mid-term, its premium of ₩15,080 carried, a full pool of 36 lags, the module off |
| 12 | derived | S point 1 at S month 239 | the anchor cell in its last month: a one-row frame and a maturity at `t = 0` |
| 13 | derived | S point 3 at S month 119 | the 갱신형 anchor in its first cycle's last month: the decline at `t = 0` divides the renewed premium by the ₩9,000 carried |
| 14 | derived | S point 3 at S month 120 | the 갱신형 anchor's first 갱신 at `t = 0`, at today's scale: no premium carried, the waived share reset |
| 15 | derived | S point 3 at S month 130 | the 갱신형 anchor in its second cycle, its ₩21,000 carried, a share waived and the pool full |
| 16 | derived | S point 4 at S month 64 | the `current_term` point mid-cycle, a share waived: its frame ends with the first cycle, at policy month 120 |
| 17 | derived | S point 5 at S month 130 | the shortened payer past 납입완료: its ₩6,620 carried, and no premium payable |
| 18 | derived | S point 6 at S month 120 | the 만기환급형 mid-term, its premiums paid derived from its ₩44,250 |
| 19 | derived | S point 7 at S month 170 | the 세만기 point from 65 in its last year |
| 20 | derived | S point 8 at S month 125 | the reinstatement point, the pool reinstating |
| 21 | derived | S point 9 at S month 235 | the 세만기 20년납 payer in its last paying months, its acceleration at the cap deducting premium |
| 22 | derived | S point 10 at S month 120 | the 재해사망 (*jaehae samang*, accidental death) point mid-term |
| 23 | future | S point 3, 13 months on | to be issued at `t = 13` |

A derived row's `policy_count` is the count `Term_KR_S` carries into that month, its
`pols_if(d)`, and its state what S carries there, so the row continues the S projection
from there: point 15 opens with 0.571606 policies and a premium of ₩21,000 to the end of
its second cycle. Its `policy_id` is the S row's with the month appended,
`KR-TL-0003-M130`, and a future row's carries the months to issue, `KR-TL-0003-F13`. Row
`t` of a generated point is month `t + source_mth` of its S point. The pool holds 36 lags
for each of the twelve points in force.

## Counts and timings

`pols_if_init()` is the count in force at the valuation date: `policy_count` for a point
already in force, 0 for any other. `pols_new_biz(t)` is `policy_count` in the issue month,
the month with `duration_mth(t) = 0`, and 0 in every other. `pols_if_at(t, timing)` keeps
`Term_KR_S`'s four timings and adds `basiclife/BasicTerm_SE`'s `BEF_NB`:

- `BEF_NB`, the count carried in from month `t − 1`, before month `t`'s new business:
  `pols_if_init()` at `t_entry()`, the first month on the books, and after it the
  survivors of month `t − 1`'s deaths, lapses and declines plus its reinstatements, less
  its maturities, as `Term_KR_S`'s `pols_if` adds and takes them; carried into
  `t = proj_len()`, where it is 0.0, every survivor of the last month having matured, as
  `Term_KR_S`'s `pols_if(proj_len())` is;
- `BEF_DECR`, that count plus `pols_new_biz(t)`, before month `t`'s decrements, which
  `pols_if(t)` returns;
- `BEF_LAPSE`, after the month's deaths, before its ordinary lapses;
- `BEF_DECLINE`, after its lapses, before the renewal decline;
- `AFT_DECR`, the end of the month, after all three, before any reinstatement and before
  the maturity.

Any other timing raises. The survivors carried into month `t` are those of month `t − 1`'s
`BEF_DECR` count, which `BEF_NB` forms itself, and takes through the three decrements in
one product, in `Term_KR_S`'s order: the same products, so the same numbers, and the chain
of calls from month `t` back to `t_entry()` is one cell a month, where `Term_KR_S`'s
`pols_if` chain runs four. The waived share, `wop_waived_frac(t)`, is a chain of its own
beside it, one cell a month too, based at `t_entry()` on `wop_waived_frac_init` and at each
renewed cycle's first month, where it resets. On a model just read, a cold `net_cf` in the
last month runs 9 cells deeper than one a month, 740 and 860 deep, at the longest cover of
each renewal structure, 61 and 71 years from issue age 19, issued now and 120 months on,
with every module and switch on; `Term_KR_S`'s runs 3,412 deep on the 852 months of the
longest.

The roll-forward closes as

```
pols_if(t) − pols_if_at(t + 1, BEF_NB)
    = pols_death(t) + pols_lapse(t) + pols_decline(t) + pols_maturity(t) − pols_reinstate(t)
```

at every `t` of every frame, and `pols_if(t + 1)` adds `pols_new_biz(t + 1)` to the count
on the left. The pool's ledger closes over the opening vintages as over the frame's:

```
pols_lapse_pool(t) − pols_lapse_pool(t + 1)
    = pols_reinstate(t) + pols_lapse_expire(t) − pols_lapse(t)
```

where an opening vintage `k` leaves the window at `t = W − k`, carried on at `(1 − ρ)^t`
from the valuation instant. The window is a float, so each loop over it counts to it
rather than taking its `int`.

Cover is `is_active(t)`, `0 ≤ duration_mth(t) < end_mth()`, `Term_KR_S`'s own frame from
issue on the policy clock, and outside it, before issue and from the end of cover on,
every flow is zero. No count evaluates a decrement rate there, and no table is read at an
attained age, a policy year or a cycle the policy does not have: the renewal index, the
rates, the premiums, the waived share and the reinstatements are zero outside cover,
before any table or rate is read. Under `current_term` the frame is the cycle in force at
the valuation date, `12 min(N_y, k0 n)`, `k0` the renewal index then, and 전기납 resolves to
it, `Term_KR_S`'s own formula: a point in force in its second cycle continues
`Term_KR_S`'s 갱신형 anchor with its ceiling lowered to that cycle's end (§6.1, *Decided*
1).

The checks of the counts and the cash flows scale their tolerances by the lives on the
books at the valuation instant, `max(policy_count() + pols_lapse_pool(t_entry()), 1)`: a
residual is rounding on that many lives, and a point counting no policy can carry a pool.
At one life or fewer the tolerances are `Term_KR_S`'s.

## Departures from Term_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
read of a contractual schedule at a month passed as `t` is a read keyed by the cycle or at
the policy month, and each recursion opens at `t_entry()` from the opening state. Thirteen
cells are new with running in force, and five References; none of `Term_KR_S`'s is gone.
The twin identity compares every cell the two share on the twins of `Term_KR_S`'s points,
and a cell of `Term_KR_S`'s that this model lacked would fail it.

| Cells | `Term_KR_S` | `Term_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age`, `term_index` | `t // 12` | `duration_mth(t) // 12`, `duration_mth(t) = duration_mth_init() + t`; `term_index` 0 outside cover | The policy clock, opened from the model point |
| `proj_len`, `proj_years`; `end_mth`, new | `12 N_y`, or `12 min(N_y, n)` under `current_term`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; under `current_term` the cycle in force at the valuation date, `12 min(N_y, k0 n)`; raises outside the contract's bounds, past cover, on a Reference outside its domain and on a short pool | The frame starts at the valuation date |
| `pols_if`, `pols_if_at`, `pols_if_init` | a recursion through `"AFT_DECR"`, four cells a month, from the column's count at `t = 0` | `BEF_DECR`, one cell a month from `t_entry()`; `pols_if_init()` is 0 unless in force; `BEF_NB` carried into `proj_len()` | Policies in force at the valuation date open the count; new business joins it in its issue month |
| `premium_mth_pp`; `premium_mth_pp_k`, `premium_held`, `premium_mth_pp_init`, new | today's scale in every cycle | the term under way's `premium_mth_pp_init` where that term began before the valuation month, and today's scale in every later cycle | The premium of the term under way was fixed at its start, at the scale then in force, and rate cards and the 적용이율 are repriced (K14) |
| `prem_rate_mth`; `prem_rate_mth_k`, new | keyed by `t` | keyed by the cycle, read at `term_index(t)`; 0 outside cover | A cycle priced without a month passed as `t` |
| `comm_init_pp` | `comm_init_rate × prem_pp(0)` | `comm_init_rate × 12 P_m(1)`, cycle 1's premium at today's scale | S's month 0 is not the issue month on a point in force; the commission is charged on new business alone, and never clawed back |
| `renewal_decline_rate` | `(t + 1) % 12n == 0`, not at `t ≥ proj_len() − 1` | `(duration_mth(t) + 1) % 12n == 0`, not at `duration_mth(t) ≥ end_mth() − 1`; 0 outside cover | A boundary is a policy month; the first jump of a point in force divides by the premium carried; before issue S's form fires at policy month −1 |
| `prem_payable`, `cum_prem_pp` | `t < 12 n_p`; the sum of the premiums from month 0 | `duration_mth(t) < 12 n_p`; `premium_mth_pp(t) × min(duration_mth(t) + 1, 12 n_p)` | The payment clock runs from issue; the premiums paid are derived from the premium column (§6.1, *Decided* 2) |
| `comm_new_term`, `commissions` | `t == (k − 1) 12n`; renewal from `t ≥ 12` | `duration_mth(t) == (k − 1) 12n`, in cover; renewal from `duration_mth(t) ≥ 12` | A renewed cycle's first month and the second policy year are policy months |
| `pols_lapse_pool`, `pols_lapse_expire`; `lapse_pool_init`, new | vintages from month 0, none before | the opening pool's vintages, `lapse_pool_init(k) (1 − ρ)^t` while `k ≤ W − t`, then the frame's from `t_entry()`; a vintage expiring before the valuation date the opening pool's | The 부활 pool carried in, at the valuation instant, in counts, so that a point counting no policy keeps its pool |
| `wop_waived_frac`; `wop_waived_frac_init`, new | 0 at `t ≤ 0` | `wop_waived_frac_init()` at `t_entry()`; reset at each renewed cycle's first month on the policy clock; 0 outside cover | The waived share carried in |
| `expenses` | acquisition on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears no acquisition, one issued later bears it in its issue month, per policy issued and not inflated, as in `basiclife/BasicTerm_SE` |
| `mort_rate_base`, `acc_mort_share`, `lapse_rate`, `pols_*`, `pols_payer`, `pols_reinstate`, `accel_available`, `accel_payout_pp` | unguarded: no `Term_KR_S` frame has a month outside cover | zero outside cover, before any table or rate is read | Before issue S raises `KeyError` below age 19 and extrapolates the lapse curve at policy year 0 |
| `mort_rate_at_age`, `acc_mort_rate_at_age`, `class_mort_ratio`, `class_prem_ratio`, `lapse_rate`; `Data`'s checks | the tables read as they stand | each table checked by `Data` before a value of it is read; a mortality read past the table's ages refused by name; the lapse curve's three rates read once each | A blank rate is NaN, an infinite one certain death under the cap, a key gapped or repeated a `KeyError` only where a projection reaches it |
| `check_pols_roll_fwd_resid` | `pols_if(t + 1)` | `pols_if_at(t + 1, BEF_NB)` | The next month's new business is no part of month `t`'s movement |
| `check_prem_level_resid` | 0 at `t ≤ 0` | 0 at `t ≤ t_entry()` | No month before the books open is read |
| `check_net_cf_resid` | raises at `t = proj_len()`, a row `result_cf()` lacks | 0 at and past `proj_len()` | Every cell of `t` answers in the month after the frame |
| `check_pols_roll_fwd`, `check_lapse_pool`, `check_pols_payer`, `check_net_cf` | `roll_fwd_tol` and `cash_tol` absolute | the same times `max(policy_count() + pols_lapse_pool(t_entry()), 1)` | The residuals are rounding on that many lives |
| `check_decline_timing`, `check_waiver_reset` | the boundary and the reset on `t`; a decline compared `d > 0`, a share `abs(u) > tol` | on the policy clock, in cover; a decline or a share that is not a number fails | A NaN passed S's comparisons (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*) |
| `result_cf` | `range(proj_len())` from issue | `range(proj_len())` from the valuation date | Row 0 is the valuation month |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s `result_pols()` |

Two of `Term_KR_S`'s own defects are kept rather than fixed, so that the twin identity and
the splice hold without exemptions (KRLIB-SEC-PLAN.md §6.1, *Decided* 6, and §9 item 8):
the acceleration deducts twelve months of premium wherever the month is payable, in the
last eleven months before 납입완료 or expiry too, where fewer fall due, and it ignores a
갱신 inside the prognosis. The 부활 arrears and the suicide and contestability clocks are not
monetized, a scope `Term_KR_S` states and this model keeps (KRLIB-SEC-PLAN.md §6.1, *E —
the opening state*). A blank flag, which `Term_KR_S` reads as True, and the states the
contract does not write, which it projects, are refused here, `Term_KR_S` left as it is. A
zero divisor an input brings, a `prem_int_rate` of 0 on a shortened-pay point or a premium
that rounds to 0 at a 갱신, raises Python's `ZeroDivisionError` as `Term_KR_S` does.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`Term_KR_S`'s ten points, every cell `Term_KR_S` caches agrees with this model's at the same
arguments, to 1e-9 relative with no absolute floor, the residuals among them, so every
golden of `tests/test_term_life_kr.py` holds here with no number copied. It also holds the
family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new
business enters once, and nothing happens before issue.

`tests/test_term_life_kr_sec.py` holds the rest:

- **The splice**: each S point and nine variants, restated in force at months that straddle
  the product's events — the first vintage, the anniversary, the first expiry from the pool,
  the ultimate lapse, a share waived, each 갱신 and the months either side of it, 납입완료,
  the 만기환급형's maturity, the acceleration's last year and the last covered month —
  continues its S projection from there, in every cell, with every switch that ships off
  switched on and expense inflation at 0. The variants put every module on the 갱신형
  anchor, on the 만기환급형, on the `current_term` point and on the 세만기 20년납 payer, the
  waiver, the pool and the acceleration on the shortened payer, issue the 갱신형 anchor at
  45, take a 세만기 term to 90 and a 30-year term from 65 to attained age 94, read the
  female 갱신형 ladder, and price a 만기환급형 cell off the published grid, female 45 over
  30 years paid over 20, whose premiums paid stop at 납입완료.
- **Future new business**: issued `k` months on, a point is S's projection moved `k`
  months, with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month, none reads a month
  before the books open or beyond `t + 1`, the policy clock is a closed form, each chain,
  called cold, runs one cell a month at the longest cover of each renewal structure, and no
  cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward, `result_pols` against S's, the count and the
  pool's lives scaled by 2.5 with every switch on, scaling every flow and moving no
  per-policy value; the checks closing on a million policies, and on a pool carried at a
  count of 0 on a point with every module on, where each of the four residuals the scale
  serves passes its unscaled tolerance; and a reinstatement point counting no policy in
  force taking its lapses back, and continuing its S projection in every cell.
- **Validation**: each malformed table, pool or assumption table refused by name, an issue
  age, a term or a ceiling that is not a whole number, each term, expiry, payment period
  and unit of cover off the contract's menus, a 갱신형 만기환급형, a premium of 0 and every
  int column's `2**53` bound among them, each table relabelled off its positions so that
  each refusal names the rows at fault by their labels, and `Data`'s rules held in their
  order; each range read at its edge and refused one float past it, and each threshold at
  equality, the waived share at 납입완료 among them; each bound of the contract refusing
  the value just past it, written as an int and as a float, the message whole, and a twin
  once the bound moves past it; each module rate, the decline's shares, the acceleration's
  amounts, discount rate and prognosis, the 적용이율 and the lapse factor held to their
  domains; a 부활 window refused one float below 0 or past a whole number of months, at NaN
  and at an infinity; each Reference refused alike on every point where a value would be
  read as another, a check vacuous or a refusal unformable, and each value no point refuses
  failing a check or changing no number on every committed point; and every state
  `Term_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and pool are what the generator makes of
  `Term_KR_S` today, and a point S counts 2 policies issued on gives counted columns twice
  S's at 1 and the per-policy ones the same.
- **History**: the premium of the term under way read and not recomputed, by the premiums,
  the renewal commission and the acceleration, a repriced scale or a changed 적용이율
  reaching back over no month of it, and the elastic decline at its end dividing by it; a
  갱신 at the valuation date priced at today's scale; the pool and the waived share read at
  the valuation instant, a reinstatement or incidence rate changed at the valuation date
  reaching back over no month already run; and the premiums paid derived from the premium
  column.
- The caps on mortality, on the accidental share and on the decline, binding through the
  product in both models, each held at its bound and one float either side of it, and a NaN
  that reaches a bound staying NaN; each check failing a residual or a state that is not a
  number; a premium at a half of 10 won rounded half up; the values outside cover;
  `current_term` in a later cycle, and capped at the ceiling in a truncated final one; the
  block; an in-force extract without the generator's columns; the runner; the docstrings;
  and what the default run's core of the splice grid reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
