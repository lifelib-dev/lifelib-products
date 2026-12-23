# In-Force Implementation Notes

**Status:** Draft, 2026-12-21. `CI_KR_SEC` is [`CI_KR_S`](model.md) taught to project from
a valuation date. Besides policies issued at that date, it takes policies already in force
there, in any month of their life, pre-CI or with post-CI policies of their own, and
policies to be written in the ten years after it, as lifelib's `basiclife/BasicTerm_SE`
extends `basiclife/BasicTerm_S`. The product is the one [`product-spec.md`](product-spec.md)
specifies and [`technical-notes.md`](technical-notes.md) models; this page says what running
in force changes. The suffix adds lifelib's letters to `S`: `E` for in force, as in
`BasicTerm_SE`, and `C` for the compiled form, as in `basiclife/BasicTerm_SC`, which the
model takes at its C step (KRLIB-SEC-PLAN.md KR2). At this stage, `"E"`, it runs in modelx
alone: its timings and kinds are `CI_KR_S`'s strings, `Projection` takes a `point_id`, and
its tables are read with pandas.

> **This is a mechanics demonstration, not a pricing or reserving result.** The model is
> `CI_KR_S` on another time axis, and it reads `CI_KR_S`'s assumption tables in place,
> every assumption unchanged: the contractual mechanics are sourced; everything else is a
> **[std]** standardization, the decrement tables documented constructions. Replace them
> with company data before drawing any conclusion from the numbers.

## Run it

```bash
python products/ci_insurance/run_sec.py            # point 1: the anchor cell, issued at t = 0
python products/ci_insurance/run_sec.py 15         # point 15: the loan point in force 425 months
python products/ci_insurance/run_sec.py --block    # every model point, summed row by row
```

The first prints the anchor cell's first twelve rows of cash flows, with the policy counts
and the values behind them. Three lines to the same thing for point 15:

```python
import modelx as mx
model = mx.read_model("products/ci_insurance/CI_KR_SEC")
model.Projection[15].result_cf()     # point 15, the loan point in its 36th policy year
```

`Projection` takes a `point_id`, as `CI_KR_S`'s does: `Projection[15]` is point 15.
`result_cf()` has `CI_KR_S`'s columns — `pols_if`, `premiums`, `claims_ci`, `claims_death`,
`claims_death_ci`, `claims_lapse`, `claims_lapse_ci`, `claim_expenses`, `expenses`,
`commissions` and `net_cf` — with one row per month from the valuation date, `t = 0 …
proj_len() − 1`. `result_pols()` sets out the counts behind it on the same rows:
`CI_KR_S`'s columns, with `pols_new_biz`, the policies issued in the month, second.
`result_val()` sets out the 계약자적립액 (*gyeyakja jeongnibaek*, the policy account), the
surrender charge and values, the benefit, the acceleration and the nominal residual of a
claim in the month, and the payable residual per post-CI policy, at the month-end that
closes each row, and the loan at the month-end that opens it.

`--block` projects every point and releases its ItemSpace once its frame is read, so the
run holds the cells of one point at a time, collecting after each release, and keeps the
block's sum as it goes, compensated as pandas sums a `groupby`, so that the block is, bit
for bit, the frames concatenated and summed by `t`. It asks every point for its frame
first, so a point the contract does not issue stops the run before anything but its
header is printed. Everything it prints is ASCII: the product is "CI boheom (jungdae
jilbyeong boheom, critical illness)", the acceleration "seonjigeup biyul", the surrender
forms "gibon hwangeup-hyeong", "jeohaeji hwangeup-hyeong" and "muhaeji hwangeup-hyeong",
the age basis "boheom nai", and amounts are in KRW.

The runner is jplib Term's, `--cython` and `--build DIR` included, so that the C step
changes nothing in it. `--cython` builds the compiled model with the library's own
`build_sec_cy.py`; until the C step brings `sample_sec.py` and `spec_sec.py`, the tool
stops there, saying the model has no `sample_sec.py`, and so does the runner.

## Two clocks

`t` counts months from the valuation date, the same month for every model point, so row
`t` of one point's frame is the same calendar month as row `t` of any other's, and a block
is the frames summed row by row. `duration_mth(t) = duration_mth_init() + t` counts the
months the policy has been in force, and every contractual quantity reads it: the attained
보험나이, the policy year, the 90-day 보장개시일, the first-year 감액, the CI cover's end at
the 100세 계약해당일, the lapse curve, the premium's and the waiver's end at 납입완료, the
suppressed surrender value and the loan's draw. The values keep `CI_KR_S`'s second index,
the policy month-end `d`, from the month-end the point opens at, `d_base()`, and a post-CI
cohort its label `s`, the month-end its acceleration was paid at, with a flag, 1 for a
first-year 감액, where `CI_KR_S` writes the label negative.

A point issued at the valuation date has `duration_mth_init() = 0`, and the two clocks
coincide: it is `CI_KR_S`, cell by cell, at every argument `CI_KR_S` evaluates in projecting
it. One in force has `duration_mth_init() > 0`, and its
frame runs `t = 0 … proj_len() − 1`, `proj_len() = end_mth() − duration_mth_init()`, to the
same end of cover. One to be issued `k` months on has `duration_mth_init() = −k`: its frame
holds `k` months of zeros before issue, `t_entry() = k`, and its policies arrive in month
`k` as new business.

Expense inflation runs on the valuation clock: `inflation_factor(t) = (1 + inflation_rate)
** (t // 12)` on every point, in valuation-date won, where `CI_KR_S` inflates from issue
(KRLIB-SEC-PLAN.md D7).

## The in-force interface

Each row of `model_point_table_sec.csv` is a model point: `CI_KR_S`'s columns, with
`policy_count` for its `pols_if_init`, and five more. Each state is the one `CI_KR_S` holds
entering month `d`, at the month-end `d`, before month `d`'s events.

| Column | What it holds | At the instant |
|---|---|---|
| `policy_count` | the **pre-CI** policies, the count weighting the point; post-CI policies are the companion's | entering month `d`; on a point not yet in force, the count to be issued |
| `duration_mth` | the completed policy months at the valuation date | `d`; 0 issued then, `−k` issued `k` months on |
| `waived_frac_init` | the share of the pre-CI count whose premium the 장해 50%+ 납입면제 waives | entering month `d`, S's `pols_waived(d) / pols_if_pre(d)` |
| `loan_pp_init` | the 보험계약대출 balance per policy, interest accrued to it, history | entering month `d`, S's `loan_pp(d − 1)`; a draw at `d` is month 0's; 0 where the draw lent nothing, its value 0, `proj_len()` refusing more than a won |
| `prem_int_rate` | the 예정이율 fixed at issue, which fixes the net premium, the account, the benefit and both floors | the point's own (KRLIB-SEC-PLAN.md §6.3, *Decided* 4) |
| `i_loan` | the 보험계약대출이율 the balance accrues at | the point's own |

The post-CI policies are a stock of their own beside the pre-CI count, in a companion,
`ci_cohort_sec.csv`: one row for each cohort holding lives at the valuation instant,
`point_id`, `s`, the month-end its acceleration was paid at, `reduced`, 1 for a first-year
감액 cohort, `pols_if_ci_init`, its policies, counted as the policies are, and
`resid_nominal_pp_init`, the nominal residual its claim fixed, `r B(s)`, or `(1 − a f)
B(s)` on a 감액 cohort, history. A cohort carries its nominal from its claim: the residual
death benefit is `max(r B(s), c V(d + 1))`, the nominal at the claim's month-end and the
floor at the death's. `Data` reads the cohorts in `CI_KR_S`'s order, the 감액 cohorts first
and then the full ones, each by its label, whatever order the file holds them in, so that
the cohorts' sums add in `CI_KR_S`'s order; a point holds as many as its duration decides,
up to 1,032 under the contract's bounds, and a point of claimants alone, `policy_count` 0
and cohorts that hold lives, is a point.

The model reads every column of `model_point_table_sec.csv` but five, `policy_id` and the
four that record where the generator took each shipped row from, `row_kind`,
`source_policy_id`, `source_mth` and `source_refs`: no cell or check reads them, and an
administration extract need not carry the generator's four. `run_sec.py`'s report reads
the first three of those where the table has `row_kind`, to name the row of `CI_KR_S`'s
table each point was taken from, and leaves that out where the table has none; a table
with `row_kind` but without either of the other two meets `KeyError` there; nor does the
report read `source_refs`, which names the References a row was read from S under. The
report names each point by its `policy_id`, and meets `KeyError` on a table without the
column. The model reads every column of `ci_cohort_sec.csv`.

The premiums paid to date, the account and the surrender charge need no column: each is a
closed form of the contract's terms fixed at issue, read from the point's own premium and
basis, `CI_KR_S`'s formulas. The pricing, the net premium's expected values and annuity,
runs backward from the end of cover, as `CI_KR_S`'s does, but by policy year, a loop over
the year's months in each cell, so that its recursion is a cell a year, not a month
(*Decided* 3).

## The model points

`model_point_table_sec.csv` holds 20 points, each generated from `CI_KR_S` and its table by
`tools/gen_sec_points.py`, never typed: points 1 to 9 are the twins of `CI_KR_S`'s nine new
business points, issued at the valuation date; then the anchor cell at 13, past its first
anniversary, its 감액 cohorts carried; the 무해지 point at 98, every first-year claim a 감액;
the anchor at 211, where its 감액 cohorts' nominals meet the floor; the anchor at 240,
납입완료; the loan point at 145, a month past its draw, and at 425, where its loan passes the
least nominal and the post-CI deaths are netted cohort by cohort; the 110% point at 840, its
CI cover's end; the point issued at 15 at 1,020, its CI cover's end and the longest
companion; the anchor in its last month, 851, carrying no cohort; the loan point to be
issued 13 months on; and the loan point at 300 read from `CI_KR_S` at a loan rate of 6%,
which no row restated at the shipped References holds. `ci_cohort_sec.csv` holds their
3,372 cohorts.

## Counts and timings

The count is the pre-CI state and the post-CI state, each one cell a month from `t_entry()`:
`pols_if_pre(t)`, the waived count within it, `pols_waived(t)`, and `pols_if_ci(t)`, every
cohort's count summed, which an acceleration moves from the one to the other.
`pols_if_at(t, "BEF_NB")` is the count carried into month `t`; `"BEF_DECR"` adds the month's
new business, and is `pols_if(t)`, the count every flow weights; `"BEF_LAPSE"` and
`"AFT_DECR"` are `CI_KR_S`'s. `pols_if_init()` is `policy_count()` and the cohorts' count on a
point in force, and 0 on one not yet in force. Every count, flow and rate is 0 outside
cover, before any rate is read.

A cohort's count at month `t` is its count at the valuation date, or at its claim, times
`ci_surv(t) / ci_surv(u)`, the post-CI survival between, which this model bases at the
valuation date and `CI_KR_S` at issue; the ratio is the same.

## Departures from CI_KR_S

Each formula that tested `t` against a contractual event now tests the policy clock, each
value read at a month-end keeps it, each recursion opens at `t_entry()` or `d_base()` from
the opening state, and each recursion over the frame's end runs by policy year. Nineteen
cells are new with running in force, two of them the basis, which replace two References;
four of `CI_KR_S`'s cells, keyed by a month and a signed label, are gone, their counts
formed inside the loops that read them.

| Cells | `CI_KR_S` | `CI_KR_SEC` | Why |
|---|---|---|---|
| `policy_year`, `age` | `t // 12` | `duration_mth(t) // 12` | The policy clock, opened from the model point |
| `proj_len`; `end_mth`, new | `12 (ω − x + 1)`, from issue | `end_mth() − duration_mth_init()`, from the valuation date; raises outside the contract's bounds, past cover, on a Reference outside its domain, on a 납입기간, a CI cover or a loan that does not end before cover does, on a loan balance from a draw that lent nothing, where the post-CI mortality or surrender would reach 1, and on a cohort past CI cover or at a label `CI_KR_S` forms none at | The frame starts at the valuation date |
| `pols_if_pre`, `pols_waived`, `pols_if_ci`, `pols_if_at`, `pols_if_init`; `waived_frac_init`, `pols_if_ci_init`, `resid_nominal_pp_init`, `ci_cohorts_held`, `ci_cohorts_reduced_held`, new | from `pols_if_init` at `t = 0` | one cell a month from `t_entry()`, the pre-CI count, its waived share and the cohorts carried in | Policies in force at the valuation date open the count |
| `ci_cohort_ids`, `pols_if_ci_at`, `ci_cohort_entrants`, `resid_db_pp`, gone | a cohort's count and payable residual cached by month and signed label | formed inside the loops of `resid_db_total_pp` and `claims`, over the cohorts carried and those formed since, in `CI_KR_S`'s order | No cache keyed by a month and a cohort, the square of the frame (§6.3, *C*) |
| `check_resid_floor_resid` | both limbs over the total and, at each 계약해당일, each cohort's `resid_db_pp` against its own | both limbs over the total alone | With no `resid_db_pp`, a sweep cohort by cohort could compare only a maximum it took itself with its own operands, and fail on no input (M5's review, finding 8) |
| `resid_nom_total_pp`, `resid_db_total_pp`, `claims(t, "DEATH_CI")` | over every label formed from issue | over the cohorts carried and formed since | The cohorts the point holds |
| `resid_nom_min_pp`, `resid_nom_max_pp` | over every label formed from issue, a full label with no entrants included | over the cohorts carried and formed since | They choose among three exact forms and move no number (*Decided* 2) |
| `ci_surv` | 1 at issue | 1 at `t_entry()` | The survival between two months is the same ratio |
| `accel_benefit_pp`, `resid_nominal_pp`, `pols_ci_in` | a signed label | a label and a flag | No negative argument (R1, *Decided* 7) |
| `ci_reduced_share`; `ci_reduced_share_at`, new | of month `t` | of the policy month `duration_mth(t)` in cover, a closed form on the policy clock | `proj_len()` reads it at a carried cohort's claim month, before the valuation date (M5's review, finding 3) |
| `loan_pp`; `loan_pp_init`, new | from 0 at issue | from `loan_pp_init()` at `d_base()`, raising before it | The balance carried in, history (K14) |
| `prem_int_rate`, `i_loan`, new | References | cells reading the point's columns | The basis fixed at issue is each point's (*Decided* 4) |
| `epv_resid`, `epv_ben`, `annuity_due` | recursions a month at a time to the end of cover | recursions a policy year at a time, a loop over the year's months in each | The chain a cell a year (*Decided* 3) |
| `check_decrement_sum_resid`; `pols_exit_cum`, new | `sum` re-adding the history at every month | a running total from `t_entry()` | Memory as the frame, not its square |
| `pols_on_books`, new; `check_pols_roll_fwd`, `check_ci_state_roll_fwd`, `check_decrement_sum`, `check_resid_floor`, `check_net_cf` | per policy | times `max(pols_on_books(), 1)` | The residuals are rounding on that many lives |
| `check_pols_roll_fwd_resid`, `check_ci_state_roll_fwd_resid` | `pols_if(t + 1)`, `pols_if_pre(t + 1)` | the counts carried into `t + 1`, before its new business | The next month's new business is no part of month `t`'s movement |
| `check_pol_val_roll_fwd`, `check_cv_carve_out`, `check_loan_roll_fwd` | over the month-ends from issue | from `d_base()` | The month-ends before the valuation date are history |
| `mort_rate_at_age`, `ci_rate_at_age`, `omega_age`, `lapse_rate_base`; `Data`'s checks | the tables read as they stand, `omega_age` the first age at q = 1 in the file's order | each table checked by `Data` before a value of it is read; a read beyond a table refused by name; `omega_age` the least age at q = 1, whatever the file's order | A blank rate is NaN, a key gapped or repeated a `KeyError` only where a projection reaches it, and a table read out of order a longer frame |
| `cv_std_pp`, `claims`, `check_resid_floor_resid`, `check_cv_carve_out_resid`, `ci_wait_factor_mth` | floors written `max(0.0, x)`, residuals `min(0.0, x)`, the waiting period's clamp `min(1.0, max(0.0, x))` | the value first | A NaN reaches the checks; no number moves |
| `expenses`, `commissions` | acquisition and the initial commission on `pols_if(t)` at `t = 0` | on `pols_new_biz(t)` | A point in force bears neither, one issued later both in its issue month |
| `inflation_factor` | from issue | from the valuation date | Valuation-date won for every point (D7) |
| `result_pols` | — | `pols_new_biz` added; the rates 0 outside cover | The counts behind `result_cf()`, after `basiclife/BasicTerm_SE`'s |

Two of `CI_KR_S`'s own defects are refused rather than projected. Where the post-CI annual
mortality, `mort_adj × mort_ci_factor × q(a)`, reaches 1 at an attained age inside CI
cover, `CI_KR_S`'s closed form reads every cohort formed after it as empty, and
`proj_len()` refuses the point, naming the age, before anything is projected (*Decided*
6); the post-CI surrender reaching 1 likewise. And where CI cover does not end before
cover does, a terminal age below `ci_cover_end_age`, the accelerations of cover's last
month enter the post-CI count past the frame and leave the books by no decrement,
`CI_KR_S`'s roll-forward failing by them; `proj_len()` refuses the point, naming the
Reference and the terminal age (M5's review, finding 2). `CI_KR_S` is left as it is. A
blank switch and the states the contract does not write, which `CI_KR_S` projects, are
refused here too: a loan balance carried from a draw that lent nothing, its value 0, and
a post-CI cohort at a label `CI_KR_S` forms none at, a full cohort where every claim of
the month is a 감액 or a 감액 cohort where none is (M5's review, findings 1 and 3). At a
`first_year_factor` of 1, or a breast share of 0, `CI_KR_S` forms no 감액 cohort, so an
in-force point carrying one is refused, and the first year's References are held to
their domains on every point carrying a cohort paid in its first policy year, as on a
point in it. A balance above the most a draw could lend, the elected share of the value
at the draw accrued at the loan rate, is not refused: the loan rate is not fixed at
issue, the point's being today's, so that a history at a rate since revised runs above
it, as the K14 row's does (§6.3, *K14*), and no ceiling of the 보험계약대출이율 is sourced to
hold it to.

## Tests

`tests/test_model_conventions_kr.py` holds the twin identity: on the twin of each of
`CI_KR_S`'s nine points, every cell `CI_KR_S` caches agrees with this model's at the same
arguments, a signed label read as a label and a flag, to 1e-9 relative with no absolute
floor, the residuals among them, but the decrement sum's on Python 3.12 and later, floored
at 1e-11, a tenth of its check's tolerance, where `sum` compensates; so every golden of
`tests/test_ci_insurance_kr.py` holds here with no number copied. It also holds the
family's other rules: every frame opens at `t = 0`, `pols_if` is the `BEF_DECR` count, new
business enters once, and nothing happens before issue.

`tests/test_ci_insurance_kr_sec.py` holds the rest:

- **The splice**: each S point and seventeen variants, restated in force at months that
  straddle the product's events — the 90-day 보장개시일 and the first 감액 cohort, the first
  anniversary, the surrender charge's end, the cohorts' crossings of the floor, 납입완료, the
  CI cover's end, the value's passing of the cover and the post-CI mortality cap, the
  terminal year, and the loan's draw and its window — continues its S projection from
  there, in every cell and every report, with expense inflation at 0, the nominal bounds
  compared where the two models' label sets agree. The variants put a loan on every point
  and at an early year, the 감액 alone in the first year with a loan after 납입완료, 전기납
  from issue age 15, the premiums paid binding the benefit, the 110% floor with a 1% waiver
  on a 50% point, the post-CI factor at 5, the mortality cap below the terminal age, and
  a 납입기간 of one year on the log-linear curve, at its target rate. Each residual compares at a floor of a tenth of its check's tolerance, the counts' 1e-11
  of the lives on the books and the money's 1e-9 of the cover, on the lives too where the
  check's tolerance scales with them, each held at least ten times above the largest
  parting from `CI_KR_S` the grid measures.
- **Future new business**: issued `k` months on, a point is S's projection moved `k` months,
  with zeros before issue and no rate read there.
- **How the model computes**: no cell is called at a negative month or label, none reads a
  month before the books open or beyond `t + 1`, none a month-end or a label past the
  frame's last, and none but the pricing's closed forms one before the month-end the point
  carries, no check's residual and not the loan among them, `result_val`'s first row the
  month-end after it; every check closes on
  every row of the splice, the policy clock is a closed form, each chain, called cold, runs
  one cell a month, and the pricing one cell a policy year, at the longest cover, and no
  cell a chain recurses through formats a refusal.
- **The count algebra**: the roll-forward of both states, `result_pols` against S's, the
  pre-CI count and the cohorts' scaled by 2.5, scaling every flow and moving no per-policy
  value; the checks closing on a trillion policies, and on cohorts carried at a pre-CI count
  of 0; and a point of claimants alone carrying its cohorts, and continuing its S
  projection in every cell.
- **Validation**: each malformed table, companion or assumption table refused by name, each
  premium term, acceleration rate and floor multiple off the contract's menus among them,
  each table relabelled off its positions so that each refusal names the rows at fault by
  their labels, and `Data`'s rules held in their order, as `proj_len()`'s refusals are
  held in theirs, at each boundary of its list; each menu member and each range's edge
  read, and each range refused one float past it, every int column and key at `2**53`
  among them, the 보험계약대출 balance's rule at the draw's month-end and on each condition
  of the module alone, and each assumption table's rates one float past 1; the terminal
  age read from a table whose rows run in another order; each bound of the contract
  refusing the value just past it, written as an int and as a float, the message whole,
  and a twin once the bound moves past it; a premium term, a CI cover and a loan that do
  not end before cover does, each refused at the edge and projecting a year before it; a
  balance from a draw that lent nothing, refused a float above a won; a cohort past CI
  cover, and one at a label `CI_KR_S` forms none at; the cohort defect; each Reference
  held to its domain, accepted at its edges and refused one float past them, the first
  year's on a point in its first year and on one carrying a cohort paid in it, and at each
  value accepted the twin `CI_KR_S`'s cell by cell; each Reference refused alike on every
  point where a value would be read as another, a check vacuous or a refusal unformable,
  and each value no point refuses failing a check or changing no number on every
  committed point; and every state `CI_KR_S` reaches accepted in force.
- **Regeneration**: the committed table and companion are what the generator makes of
  `CI_KR_S` today, and a point S counts 2 policies issued on gives counted columns twice
  S's at 1 and the per-policy ones the same.
- **History**: the loan's balance, the cohorts' nominals and the waived share read and not
  recomputed, a loan rate or a waiver rate changed at the valuation date reaching back over
  no month already run; the basis fixed at issue read from each point; an event in the
  valuation month made then; and the decrement sum's total added left to right.
- The values outside cover, an unknown kind of claim and timing of the count refused there
  as inside; the premium and renewal commission on the policy clock; expense inflation on
  the valuation clock; each cap at its bound, each post-CI bound of the frame at its edge,
  and a NaN reaching every cap and floor by a path of its own, each limb of the post-CI
  floor's residual and each loop's floor of a cohort among them; each check True at its
  own tolerance and False one float above it, on a row of a thousand lives and at the
  largest cover, each floor a tenth of it; the block; an in-force extract without the
  generator's columns; the runner; the docstrings; and what the default run's core of the
  splice grid reaches.

The default run covers a core of the splice grid; `KRLIB_SEC_FULL=1` runs every case. The
model's fingerprint, every committed point's `result_cf()` and `result_pols()` in brief, is
frozen at the end of the module, and every later version, the compiled one among them, must
reproduce it.

<!-- BEGIN generated citation links -- regenerate with tools/gen_citation_links.py -->
[std]: #krlib-std
<!-- END generated citation links -->
