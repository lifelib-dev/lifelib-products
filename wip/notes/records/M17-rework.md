# Record — M17's rework: VA's E step after its review (`VA_KR_SEC`)

Built 2026-12-22, on the review `reviews/M17.md` and the coordinator's word: close findings
1 to 4, 6 and 7 in rework commits, in the *Review and rework* form of §6.1, §6.10 and §6.4,
and finding 5 as §4 decides it in `d1ee7aa`. Worktree
`/home/user/lifelib-products/.claude/worktrees/agent-a45c250da174cf208`, branch
`worktree-agent-a45c250da174cf208`, never pushed; KRLIB-SEC-PLAN.md not edited. Paths
below are under `/tmp/claude-0/s/320316467262/scratchpad/` but the repository's.

M17's commits had landed by fast-forward, so the worktree, clean at `c74f671`, was brought to
`f5804ac` by `git merge --ff-only`; the tip carries §4's *A check whose tolerance scales
with a month's own amounts* (`d1ee7aa`). The commits were built there (`c322dc5`,
`99df387`, `b591d71`) and rebased as the coordinator asked, each time without a conflict,
keeping both sides in every shared file: onto `062abb1` (Immediate's C step and LTC's E
step, touching the registry, the harness, both conventions modules, the workflow and
`index.md`), as `8e600c3`, `fd5b958` and `9745d61`; onto `380ee1e` (WholeLife's review
rework: its files, the conventions' `TWIN_FLOORS` and the `sec_kr` job's comment), as
`bb4b03a`, `aa27e6d` and `a341390`, the last amended with the job's time as `5d30f75`; onto
`ef26631` (Pension's E step: its entries in the registry, the harness, the conventions'
comments, the `sec_kr` matrix and `index.md`), as `3052538`, `b45d0bf` and `4a4906e`; and
onto `ad568a6` (CI's E step: the same files, and the conventions' `TWIN_FLOORS`), as
below. In the conventions module and the workflow, the files both sides touch, the
rework's VA comments and the tip's LTC, Pension and CI ones beside them all stand. VA's
files, the test module, conftest and `tools/` are byte for byte the same on `9745d61`,
`5d30f75`, `4a4906e` and the final tree, and the harness and the registry differ between
them by the other products' entries alone, added and nothing of VA's or of the shared
functions changed (`git diff`: insertions among the products' helpers and in `SEC_SPECS`,
and one comment line each time), none of which VA's module reads (it reads `SEC_SPECS["VA_KR_SEC"]` and the
registry's paths and keys); so each VA run on those trees holds of the final tree, and the
checks, the doccheck and the suite's parts that ran were made again on it (*The gate*).

| Finding | Commit |
|---|---|
| 1, a strike and withdrawals to date `VA_KR_S` never reaches, refused by `proj_len()` | `072fa0c` |
| 2 to 6, the tests: 5 as `d1ee7aa` decides it; of 4, the two rows through the opening state came with `072fa0c` | `6ee8788` |
| 7, the conventions' comment, and the `sec_kr` job's comment on the module's time | `b032e65` |
| 7, the record | below |

No formula of `VA_KR_SEC` moves but `proj_len()`'s, which gains its last stretch, and no
committed number moves: `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`
are clean on the final tree (*The gate*).

## How each was closed

- *Finding 1* (`072fa0c`). `VA_KR_S`'s strike, `prem_paid_pp(t)`, is its gross premiums
  paid, the same additions in the same order, until a 중도인출, and each withdrawal scales
  it by `(AV − W) / AV`, a factor of 1 or less (a quotient of floats `x / y` with `x ≤ y`
  rounds to 1 or less, and so does its product with the strike); its withdrawals to date
  are 0 until a 계약해당일 bears one. `proj_len()` now refuses, last, after the
  중도인출's limits, on a point in force (`duration_mth` above 0, every row `Data` asks the
  two columns of), by name:
  - a strike above the premiums paid before the valuation month: the schedule
    `prem_pp_pm(m)` summed from issue over `m < duration_mth`, as `prem_paid_gross_pp`
    sums it at `t_entry()`, the same additions in the same order;
  - a strike below them where nothing has been withdrawn, `wd_cum_pp_init` 0;
  - each by more than `1e-12` of them, relative, a literal in the formula, as `Data`'s
    allocations' sum is held to a literal `1e-9` (§6.9, *Record — M17*, departure 14):
    it admits the ulps by which pandas' default parser may read a 17-digit text back, the
    writer's "within two ulps", 4.4e-16 relative, and is no Reference an extract would
    tune;
  - withdrawals to date above 0 where none can have fallen: the first can fall at
    `12 max(wd_start_year, 1)` on the policy clock, and none from the 연금개시, so the
    point is refused unless that month is before both its valuation month and its
    연금개시.

  The order inside the stretch is the review's: the strike above, the strike below (which
  needs no withdrawal, so that it and the last never meet on one row), the withdrawals.
  Each message prints the values as the compiled model will hold them. The new lines hold
  no tuple, text or call C5 refuses at the C step (`kr_sec_support.static_faults` on the
  model: none in them). Every committed row in force passes, its margins exact: the strike
  equals the premiums on every row that never withdrew (11 to 22 and 25) and is 0.9 of
  them, 43,200,000 against 48,000,000, on rows 23 and 24 (`m17r/probe_state.py`). The
  every-state test passes on both grids (its default set and every month of every
  deferral), and now asks that some state restated there carry withdrawals at the month
  after its first 중도인출, `12 max(wd_start_year, 1) + 1`.
  - `NOT_ISSUED` gains, each refusal one float or one month past its edge: the anchor
    paid up at 120, 36,000,000 paid, with a strike one float above 36000000.000035994,
    the highest admitted, and one float below 35999999.999964006, the lowest
    (`_strike_edges`, each read back exactly by the default parser, which on the anchor
    at 84 it does not do); S point 9 at 144, withdrawing, with a strike a won above its
    48,000,000; S point 9's row at 133 moved to 132, its first 중도인출's own month; and
    S point 10 in payment at 200, the 중도인출 switched on from its tenth year, the
    120th month, its 연금개시. And two rows holding the order: the 중도인출's limits
    before the state (S point 9 at 144 under a 50% cap of 1.5, its strike above), and the
    strike before the withdrawals (S point 9 at 132, its strike above).
  - The edges test reads both strike edges, the highest on the anchor paid up and the
    lowest on it at 205, nothing withdrawn; the withdrawals' last edge, S point 10 in
    payment with its first 중도인출 at 108, the last 계약해당일 before its 연금개시; and
    the first is the committed row 23, a month after it, which every test projects. Its
    strike of 0, `Data`'s range edge, moves from the anchor at 84, which never withdrew,
    to S point 9 at 144, whose withdrawals scale it.
  - The by-value test moves its probes to states S can reach: the strike, 46,000,000,
    on S point 9 at 133, below its premiums and above its account, the death benefit's
    floor reading it; the anchor at its 연금개시 with its 중도인출 switched on and
    5,000,000 withdrawn, its strike 30,000,000 struck by the GMAB at 27,000,000; and the
    anchor at 84 withdrawing from its sixth anniversary, 25,000,000 to date, inside the
    ten-year limit of the 25,200,000 paid, the room of 500,000 the month's withdrawal.
  - The `Projection` docstring, `proj_len()`'s, `prem_paid_pp_init`'s and
    `wd_cum_pp_init`'s, and `model-sec.md`'s interface table and refusal list say so; the
    page's list, which put the 중도인출's limits before the frame, now has the code's order,
    the frame first.
- *Finding 2* (`6ee8788`). `_sweep_s`, the module's one sweep of S's points, evaluates
  `STATEMENT_CELLS` at every month of the frame in cover, `charge_income`, `prem_charges`,
  `annuity_charges`, `gmdb_charges`, `gmab_charges`, `gmab_claims`, `prem_alloc_ratio`,
  `prem_paid_gross_pp` and `wd_cum_pp`, and `STATEMENT_ARGS` there, `pols_if_at` at each
  of `VA_KR_S`'s three timings, `av_pp_at` at each instant and `claims_from_av` at each
  kind, through `_code`; so T2, T3 and the committed rows against S compare them (§6.9,
  *C*, *Never reached*, but `policy_id`, which the derived rows rename by design, and
  `credit_rate(k)` past `k = 0`, C4's also). Its docstring says so, as Immediate's does.
- *Finding 3* (`6ee8788`). Each threshold one float past, or the first float past it the
  default parser reads back:
  - `MALFORMED`, converting the far-off values: a fund one float below −0.01; the strike,
    the withdrawals to date, the annuity, the 추가납입 ratio and the 중도인출 ratio one
    float below 0 (−5e-324); an annuitised count one float below row 17's count; and
    withdrawals of one float, 5e-324, where the 중도인출 is off. 134 cases still.
  - `NOT_ISSUED`: the 기본보험료 at 1000000.0000000002, the first above 1,000,000 the
    parser reads back (1000000.0000000001 reads as 1,000,000); the 추가납입 at
    2.0000000000000004; twin 6's set, at the 80/20 rung, below a short rung raised one
    float; and the anchor under a long rung of 1, refused by the ladder, not the domain.
  - `UNREADABLE`, converting: a mortality, a lapse and a commission rate, an allocation and
    the surrender charge one float below 0; an annuity mortality rate, a lapse rate, an
    allocation, the acquisition charge and a risk rate one float past 1. New: an
    allocation one float below 0, allocations one float past their sum's tolerance
    (0.500000001 beside 0.5), and a floor of −1. 64 cases, 39 in the core.
  - `TABLE_EDGES`, new: a return, a declared rate and a floor one float above −1, each read
    and projected (the high path's 주식형 on point 5, the floor-only basis's declared rate
    on point 10, the representative basis's floor on the anchor); the allocations at their
    sum's tolerance, 0.5000000009999999 beside 0.5; the premium's three charges one float
    below 1, the acquisition charge at 0.9649999999999999. 12 cases, 6 in the core.
  - `NONFINITE_DOMAINS`: each share one float past 0 or 1. A new test,
    `test_a_reference_at_the_edge_of_its_domain_is_read` (`REFERENCE_EDGES`, 2 cases in
    the default run), reads every count of years at 0 and the target and the rungs at 0
    on the anchor and S point 9, and the target at 1 on the anchor, every check True, the
    target at 1 moving the whole account at `T − 36`.
  - The edges test projects a 7, a 12 and a 15년납 contract, on twins 5, 7 and 6.
- *Finding 4* (`6ee8788`, and the two rows of `072fa0c`). `NOT_ISSUED` gains the bounds
  before the frame (S point 10 in payment moved to 600, its frame's end, at a premium of
  1,000,001, named by the premium) and the frame before the 중도인출's limits (S point 9
  at 144 moved to 900, in payment, under a 50% cap of 1.5, named by the frame); the
  default run asks `issue_age_max` at minus infinity, at which the issue age refuses every
  point, so that the References' place before the bounds is held by default.
- *Finding 5* (`6ee8788`), as §4 decides in `d1ee7aa`. `_compare` compares the money
  residuals month by month (`_money_mismatches`), each at a tenth of its check's tolerance
  in that month of S's point, `0.1 val_tol max(1, scale)`, the scale S's own
  (`MONEY_SCALES`: `check_net_cf`'s two ledgers, `check_av_roll_fwd`'s and
  `check_charge_split`'s account, `check_gmdb_floor`'s death benefit; `_money_floor`); T4
  takes the same at the scaled count's scale. `MONEY_FLOOR` is gone; the comment above
  `RESIDUALS` states the rule and the partings. Over the full grid's 336 rows, 256,369
  months a residual (`m17r/gaps2.py`, 576 s):
  - `check_net_cf_resid`: at most 1.3e-6 of its month's floor, 1.46e-11 won against
    1.14e-5 (variant 16 at 120, S month 225); the most in won, 1.86e-9, is 8.1e-8 of its
    floor (S point 10 at 120, its 연금개시);
  - `check_av_roll_fwd_resid` and `check_charge_split_resid`: at most 3.9e-7 of theirs,
    1.49e-8 won (S point 5 at 84, months 125 and 126), the most in won 1.50e-8;
  - `check_gmdb_floor_resid`: none;
  - the absolute residuals, unchanged: `check_pols_roll_fwd_resid` 2.8e-17 against
    `ABSOLUTE_FLOOR`, the other three none.
  Each floor is over 700,000 times the largest parting, and a tenth of its check's
  tolerance, as §4 asks.
- *Finding 6* (`6ee8788`). The runner test's full grid prints point 24, S point 9 at 144,
  in place of point 12: its funds, account, strike 43,200,000 against the 48,000,000 paid,
  and withdrawals to date 4,869,839.49, each line asserted whole, and the test asserts the
  strike below the premiums and the withdrawals above 0 first.
- *Finding 7* (`b032e65`, and below). The conventions' comment over
  `EXTRA_POINT_ASSERTIONS` reads that the module holds the count and the account against
  the roll-forwards on every point, the annuitised count by its own test, and the strike
  and the funds against `VA_KR_S`, the strike within the premiums paid besides. And the
  default run's time is re-measured, per KR6 (*The gate*): the `sec_kr` job's comment
  gives the module as about seven minutes over its core and twenty-nine over its full
  grid, where it gave four and a half and twenty.
- The module's docstring and `model-sec.md`'s *Tests* name the new holds.

## Corrections to the record

`records/M17.md` and the plan's *Record — M17*, which this rework does not edit:
- *`proj_len()` refuses, in this order*: item 1, "each of the 23 References", reads 22 (the
  model holds 22 numeric References besides `point_id`, every one refused when not
  finite). Items 3 to 6 read: the issue age outside `issue_age_min` to `issue_age_max`; the
  연금개시나이 outside `annuity_age_min` to `annuity_age_max`; a 연금개시 at or past
  `omega_age`; the 기본보험료 above `basic_prem_pp_max`; the 추가납입 above its cap; a fund
  set below the ladder; the six new References as before. And a ninth item follows the
  eighth: on a point in force, a strike above the premiums paid, or below them with
  nothing withdrawn, and withdrawals to date where none can have fallen (finding 1).
- *The tests*: 724 cases read 745: 23 points the contract does not issue read 34, four of
  them holding `proj_len()`'s order past the References; 61 unreadable tables read 64,
  and 7 table edges 12; and two Reference edges besides. The malformed rows and the
  Reference cases stand at 134 and 88, their far-off values now one float past; the
  default run asks 28 Reference cases, 39 unreadable tables and 6 table edges, where it
  asked 27, 38 and 3.
- *Departures and precisions*, 13: the money residuals are floored month by month at a
  tenth of their check's tolerance in the month (finding 5, §4's `d1ee7aa`), not at
  `MONEY_FLOOR`, 1e-13 of the 보험료총액, whose partings measured against the 보험료총액
  stand as measured; and 11's default run is past KR6's five minutes (*The gate*).
- *Measured*, the module by default: see *The gate*; the module's default run passes five
  minutes after the rework, as the review found it at five before.
- The conventions' comment (above).
- *Carried into the C step*: `proj_len()`'s two loops over (value, name) pairs, the counts
  of years' and the shares' domains, are what C5 refuses in it, tuples holding text outside
  a refusal (`static_faults`); they are written out one Reference at a time at the C step.
  The opening state's refusals added here pass C5 as written.

## The faults

Each in a copy of its own of `git archive 5d30f75`, whose VA files are the final tree's, by
the review's runner with its own edits (`review/M17/faults/faults.py`, imported by
`m17r/faults/rework.py`, which sets only the base tree and the tests), hard links but for
the file the fault edits, unlinked and written afresh, never in the worktree. Each was run
against the tests meant to catch it, `-x`, by default but where named; the runs that read
the committed model swept (above 2 GB) took a slot of `heavy.sh`'s each, the rest stopped at
their first failure under 2 GB. Results in `m17r/faults/results.json`; the light runs were
made on the snapshots before each rebase too, `b591d71`'s and `9745d61`'s, alike.

- *The review's 31 missed, and O1*, which only its full grid caught, re-run as it wrote
  them: every one caught, all by the default run's tests but U2 and U3, whose runner case
  prints the 중도인출 point on the full grid (finding 6, as the review asked):
  - M1 (`annuity_charges` on the count in force), M3 (`charge_income` without the
    surrender charges), M4 (the count before lapses taken after them), M5 (the account
    released on a lapse as the surrender value) and M6 (the GMDB charges on the count at
    the month's end): T2 `point1-d1`, 21 to 27 s; M2 (`prem_alloc_ratio` over the whole
    premium): T2 `point11-d37`, the 추가납입's point, 75 s (finding 2);
  - F1, F5 to F9 and F16: `MALFORMED`'s case one float past each, a fund below a cent
    below 0, a strike, an annuitised count below the count, an annuity, a 추가납입 and a
    중도인출 below 0, and withdrawals of one float where the 중도인출 is off, 3 s each;
  - F2, F3 and F4: `NOT_ISSUED`'s 기본보험료 two floats above 1,000,000, 추가납입 one float
    above the cap and set one float below a raised rung, 4 to 7 s; F10 and F13:
    `UNREADABLE`'s allocations one float past their sum's tolerance and mortality rate one
    float below 0, 5 and 2 s; F11 and F12: `TABLE_EDGES`' return and floor one float above
    −1, 15 and 18 s; F14 and F15: the edges test's 7 and 12년납 twins, 46 and 60 s; F17:
    `NOT_ISSUED`'s rung raised to 1, refused by its domain under the fault, 6 s; F18: the
    Reference edges' counts of years at 0, 17 s (finding 3);
  - O1: the default run's `issue_age_max` at minus infinity, 2 s; O2 and O3: `NOT_ISSUED`'s
    bounds-then-frame and frame-then-limits rows, 9 s each (finding 4);
  - L2: T2 `point13-d114`, the account exhausted, 67 s; L4 and L5: T2 `point1-d1`, 22 s each
    (finding 5);
  - U2 and U3: the runner's full case, point 24's strike and withdrawals, 48 and 46 s
    (finding 6).
- *The rework's own nine*:
  - R1, the strike above the premiums refused only where nothing is withdrawn:
    `NOT_ISSUED`'s strike a won above on the 중도인출 point, 9 s;
  - R2 and R3, the strike above and below the premiums each given 1e-12 of slack: the
    strike one float above and one float below, 9 and 10 s;
  - R4, the withdrawals held to the valuation month alone, not the 연금개시: S point 10's
    first withdrawal at its 연금개시, 12 s;
  - R5, the withdrawals accepted in the first withdrawal's own month: S point 9 at 132,
    12 s;
  - R6, the premiums summed through the valuation month: the edges test, the anchor at 84
    refused, 25,500,000 counted against its strike of 25,200,000, 45 s;
  - R7, `gmab_charges` on the count at the month's end, and R9, `prem_charges` the same:
    T2 `point1-d1`, 21 s each (finding 2);
  - R8, `gmab_claims` on the count in force: an equivalent mutant, set aside. The cell is
    0 but in the 연금개시's month, where the count in force is the count annuitised, by
    `pols_annuitised()`'s definition, on every point valued at or before it; on one valued
    after it, 0 in every month. It ran the selection whole, outside a slot, to 3.9 GB for
    three minutes.

## The gate

On `5d30f75` and `4a4906e`, whose VA files are the final tree's, the module once more on the
latter, and on the final tree, `b032e65`, the checks, the doccheck and the suite's parts, on
the shared 4-CPU machine, Python 3.13, each run alone of this agent's but where said, other
agents' runs beside it, `free -g` and the conventions rule checked first, the heavy runs in
`heavy.sh`'s slots (`scratchpad/bin/timed_cpu.py`: elapsed, the children's CPU time, peak
resident memory, the 1-minute load at start and end; logs in `m17r/gate/`). At 18:03 another
agent's process spawned over a thousand subprocesses and the kernel killed processes for
memory, a doccheck and a timing run of this rework's among them; the coordinator stopped it,
and both were run again.

- *The module by default*, `-m "not cython"`, on `4a4906e`: 328 passed and 417
  skipped (M17's 310 and 414; the 18 more are `NOT_ISSUED`'s 11, the Reference edges' 2,
  `TABLE_EDGES`' 3 more in the core, `UNREADABLE`'s and `NONFINITE_DOMAINS`' one more
  each) in 345.4 s wall, 317.1 s CPU, peak 4,201 MiB, load 4.3 to 4.0. On `5d30f75`, paired
  with M17's module as landed, `062abb1`'s, run just before it the same way: 322.4 s wall,
  322.1 s CPU, 4,211 MiB, load 3.2 to 3.0, against 337.2 s wall (the runaway's tail at its
  start, load 162 to 5), 288.7 s CPU and 3,895 MiB; the rework adds about 30 s of CPU, a
  tenth, and 316 MiB. Two earlier runs of the same tests took 399.9 s wall and CPU at load
  1.9 to 2.0 on `b591d71`, before the rebases, and 612.6 s wall and 375.4 s CPU at load
  2.9 to 6.4 on `9745d61`, this rework's light faults beside it: the machine's CPU time
  moves by a fifth from run to run, so the tenth is read on the pair alone.
- *The full grid*, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on `5d30f75`: 745 passed (724 and the same
  21 more) in 1,726.4 s wall, 1,538.0 s CPU, peak 4,416 MiB, load 6.1 to 3.9, against the
  review's 1,535 s wall and 1,526 s CPU: the full grid's CPU moves by 1%, the 336 splices
  comparing the statement cells and the money floors month by month at that cost.
- *The conventions' `VA_KR` cases*, both models, one slot, on `5d30f75`: 66 passed and 2
  skipped (`test_net_cf_is_income_positive` on each, no notes-orientation companion cells,
  as at M17), 127.0 s, 114.4 s CPU, 2,413 MiB.
- *The compiled conventions*, `test_compiled_conventions_kr.py`, on `5d30f75`: 47 passed
  and 6 deselected as compiled (the tip's Immediate C step adds its cases), 15.8 s, 473
  MiB; and on the final tree within the suite's first part (below).
- *The checks*, on the final tree: `gen_sec_points.py --check VA_KR_SEC`, "the generated
  files are current", 10.0 s, 535 MiB; `gen_sec_fingerprint.py --check VA_KR_SEC`,
  "reproduces its fingerprint", 23.8 s, 1,406 MiB; `check_sec_harness.py`, exit 0, krlib's
  copy 149 statements compared, 77 and 77 set aside (the tip's LTC, Immediate, Pension and
  CI specs since M17's 37), uklib's and jplib's as before; `gen_scaffolding.py
  lifelib/libraries/krlib --dry-run`, 0 files, the rework adding no cell;
  `gen_citation_links.py lifelib/libraries/krlib --dry-run`, no change, and the worktree
  clean after. The same on `4a4906e` and `5d30f75`, their harnesses' 69 and 54 set aside.
- *`doccheck.py`*: on the final tree 621 pages, 0 warnings or errors, 296.6 s, 1,797 MiB,
  load 5.1 to 5.4 (617 on `4a4906e`, 311.4 s; 613 on `5d30f75`, 297.7 s).
- *krlib's suite without the SEC modules* (`--ignore-glob='*test_*_kr_sec.py'`), the rework
  changing two shared files, each in a comment alone (the conventions module's sentence on
  what VA's module holds, and VA's time in the `sec_kr` job's comment): the machine's memory
  too short for it whole, another agent's module holding 5.5 GB, it ran in parts through
  `heavy.sh`'s slots on the final tree. Every module but the conventions, the compiled
  conventions among them: 1,781 passed and 7 deselected as compiled, 414.4 s, 414.5 s CPU,
  3,397 MiB. The conventions' `Term_KR` and `WholeLife_KR` cases: 132 passed and 4 skipped,
  243.5 s, 203.4 s CPU, 3,805 MiB. The conventions' cases of the other products were not
  re-run: the rework changes only comments in the shared files, which no test of another
  product reads, and the coordinator had the parts still queued behind the other agents'
  runs withdrawn from `heavy.sh`'s line. The conventions' `VA_KR` cases passed on
  `5d30f75`, whose VA files are the final tree's (above).
- *The partings* at the money floors, the full grid's 336 rows (`m17r/gaps2.py`, on a copy
  of the working tree before `99df387` was committed, its tests the final ones but for the
  comment its numbers then went into, 598.8 s, 2,314 MiB): as under finding 5.
- *Names*: no CSV changes (`git diff --stat ad568a6..b032e65 -- '*.csv'`: none), so no
  input file is in CLAUDE.md's search; the 54 terms `names_search.py --terms-only` draws
  from `sources.md`, with §6.9 *Names*' 22 publishers, brands and document codes, searched
  NFKC-folded and case-insensitive, short Latin tokens as whole words, in the 633 lines the
  three commits add: no hit.

*KR6.* The module's default run, 322 to 345 s on the final tree's files, passes the five
minutes by 22 to 45 s, as the review found it at the five minutes before the rework. Where
the time goes, from the pair's `--durations=0` (`m17r/durations.py`): the every-state test
+5.8 s, each restated row summing its premiums from issue in `proj_len()`; the Reference
edges, new, 4.5 s; the table edges +4.1 s, three more in the core; the edges test +2.9 s,
its 7, 12 and 15년납 twins and the opening state's edges; `NOT_ISSUED` +2.7 s, eleven more;
the million test +2.3 s; S's sweep beside S, the statement cells in it, +1.7 s; and the
splice's comparisons of the statement cells and of the money residuals month by month, which
the pair cannot part from the noise of the earlier run's first minutes, slowed by the
runaway's tail, and which the full grid's CPU, 1% above the review's over its 336 splices,
bounds. What a cut would cost, read against the machine's hour: moving the Reference edges
and the three new core table edges to the full grid saves about 10 s and leaves F11, F12 and
F18 to the full grid alone, the default run passing them as it did; moving the every-state
test's default set there saves 18 s and leaves the opening state's refusals held by default
on the committed rows and `NOT_ISSUED` alone, not on any state S reaches besides; and
dropping the statement cells from the splice reopens finding 2. None is taken: the full
grid, at 29 minutes, is inside the machine's hour and the `sec_kr` job's 150 minutes, whose
comment now gives the module as about seven minutes over its core and twenty-nine over its
full grid.
