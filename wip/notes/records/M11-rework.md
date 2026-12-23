**Review and rework.**
- *The review* (`reviews/M11.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk` as cherry-picks, `5e96823` (the copy), `b52d5ee` (the E
  step) and `2122dfa` (the fingerprint), and the plan's *Record — M11*, against the brief,
  the plan, the analyst's notes, JPLIB-SEC-PLAN.md §4 and §6.7 with jplib's two Cancer
  records, and CLAUDE.md's two rules; it re-derived every committed column and all 943 lines
  of the cohorts, restated rows of its own in four sets (the last, d, under the mortality
  cap), and injected 35 faults into copies of its own (`review/M11/faults/`). No committed
  number is wrong, and the builder's seven decisions stand. Its twelve findings: one defect
  in what the model computes (1), eight gaps in what the tests hold (2 to 9), one in prose
  (10), one in the record (11) and one in the plan (12). Of its 35 faults the controls were
  caught; 23 passed every test meant for them (F08, F12 to F30, F33 to F35). Decision 1
  wanted the two kind-keeping cuts of the default run first, which the coordinator gave this
  rework.
- *How each was closed*, in three commits on `c638b1b` (Medical's C step's record). The
  worktree, clean, was reset to `ce387d1` (`git reset --hard`), the build's commits having
  landed as cherry-picks (`5e96823`, `b52d5ee`, `2122dfa`). The tip moved four times as the
  rework ran, each landing touching no file of Cancer's but the shared ones, in places of
  its own, and each move taken keeping both sides: to `ef26631` (Pension's E step), onto
  which the rework's first edits, not yet committed, were carried as a patch
  (`git apply --3way`); to `ad568a6` (CI's E step), onto which its first two commits, made
  on `ef26631` as `599c9ba` and `f10f963`, were rebased, and its prose carried as a patch,
  then committed as `7a9ec51`; to `aa14748` (VA's rework), onto which the three were
  rebased, the `sec_kr` job's comment meeting VA's new times on the line it shares with
  Cancer's, resolved by keeping VA's figures and Cancer's; and to `c638b1b` (Medical's C
  step), onto which they were rebased without a conflict, the job's comment then given the
  full grid's time. The hashes below are the final ones; the Cancer files of every tree
  the gate ran on are byte for byte the final tree's (*The gate*).

  | Finding | Commit |
  |---|---|
  | 1, the defect, with the tests that hold its fix, 12's cap variant among them | `3428e1d` |
  | 2 to 9, the tests, and decision 1's two cuts | `f2df0c5` |
  | 10, prose, and the job's times | `7c1ba6c` |
  | 11, the record | this record, below |
  | 12, the plan's | the cap variant in the module (`3428e1d`); §6.5's record of it and finding 1's decision, and *Departures* 12, the orchestrator's |

  - *Finding 1* (`3428e1d`), fix (a), the review's recommendation. `Data`'s rule 7 holds a
    point's healthy share, its lags' two shares and the two ultimates to sum to 1 within
    `state_sum_tol`, "or to 0 on a point counting 0", every share 0 then, and its message
    says so; the generator writes 0 where `Cancer_KR_S`'s count is 0
    (`_cancer_healthy_share`, the cohorts and the ultimates 0 there already), so that such a
    row's `pols_if_frac` is 0 and `risk_prem_pp`, `similar_used` and the account are S's: no
    위험보험료 charged and no 유사암 use booked on no life. The harness's docstring says jplib's
    Cancer harness keeps the split as at issue, `s.pols_healthy(d) / n if n > 0.0 else
    1.0`, outside this step: jplib's Cancer rows counting 0 open a hypothetical policy at
    issue. A new class, `TestTheCappedSplice`, holds T2 under the cap (§6.5's *Splice
    months*, finding 12): S and SEC under `SPLICED_REFS` and `CAPPED_REFS`, the anchor
    restated at 707 and 708, holding lives, and at 709, holding none, and the 30년납 point
    at 769, holding none (`CAPPED_GRID`; the anchor's 708 and 709 by default, all four on
    the full grid), each compared in every cell as T2 compares a row, the row counting 0
    asserted to carry every share 0 and the row holding lives a count and a healthy share
    above 0. The every-state test's capped set asserts that every row of S's under the cap
    counting 0 carries a healthy share and ultimates of 0. `model-sec.md`'s opening-state
    paragraph says what such a row holds. No committed row counts 0: `gen_sec_points.py
    --check Cancer_KR_SEC` is clean ("the generated files are current") and no committed
    number moves.
  - *Finding 2* (`f2df0c5`). `LATER_ORDER`, nine rows, and
    `test_proj_len_refuses_in_the_order_it_states_past_the_domains` hold `proj_len()`'s
    stretches past the References' domains in their order, each row breaking two
    neighbours and named by the earlier, the message whole: the expiry above a bound of 99
    before a mortality table cut at 90; that table before row 18, the anchor at its 100세
    계약해당일, moved to 721 past its frame; the frame's end before that row's lag 1
    dropped; the cohorts short on row 27, the no-waiver point at 240, before
    `lapse_canc_factor` −1; on row 20, the 갱신형 point at 120, made no-waiver, the loading
    −1 before `renew_reprice_rate` −1; the rate −1 before `inc_be_factor` 400, past its edge
    of 374.11; the renewal period 0 before a factor of 1.05 before the first 갱신; that
    factor before the loading past its edge; and the cohorts short, row 12 without its lag
    1, before the loading past its edge. The test's name holds the review's `-k`,
    `refuses_in_the_order`.
  - *Finding 3* (`f2df0c5`). `MALFORMED` gains four order rows, one in each stretch the review
    found unheld, and one for rules 1 and 2: no `premium` column beside a repeated
    `point_id` 16 (rule 1); the repeated 16 beside a negative count on 17 (rule 2); a
    duration of 240.5 beside a point issued 121 months on (rule 4); and that point beside a
    flag of 2 (rule 5): 14 order rows, one for each pair of rules 1 to 14 and rule 13's two
    alone. `COHORTS_MALFORMED` gains five: no `lag` column beside a blank `point_id` (rule
    1); a fractional lag beside a point the table lacks (rule 2); that point beside a lag
    twice (rule 3); a lag twice beside a lag of 0 (rule 4); and a share past 1 beside point
    13's states off 1 by twice the tolerance (rule 6): 7 order rows, one for each pair of
    rules 1 to 7 and the build's (2, 4).
  - *Finding 4* (`f2df0c5`). The states' sum is held at its edge and one float past it, each
    as the default parser reads back the writer's text (`_states_edge`, `_read_back`): on
    the anchor at 2, which holds no cohort and no ultimate, so that the states' sum is its
    healthy share alone and `1 − h` exact, the edge is 0.9999999999000002 (1 − h =
    9.99998e-11), which the edges test reads, the point projecting with every check True,
    and the first float past it that a table holds as itself is 0.9999999999 (1 − h =
    1.0000001e-10), which `COHORTS_MALFORMED` refuses on a table of its own
    (`COHORTS_TABLES`), naming the point. The mortality test cuts the table at 99 and from
    16 too, each refused on points 1, 6 and 16 by the whole message, and point 5, issued at
    15, by `mort_rate`'s own refusal on the table from 16.
  - *Finding 5* (`f2df0c5`). The loadings' edge test finds the diagnosed lapse loading's edge,
    float by float, on three lapse tables (`LAPSE_TABLES`): the shipped one, its first
    year's rate the largest; one whose post-payment rate, 0.3, is; and one whose rate at
    납입완료, 0.3, is, the curve rising to it. The largest rate is read from the file by the
    test (`_largest_lapse`, each branch formed as `lapse_rate` forms it), no longer from
    `Data.lapse_rate_max`, which a dropped branch would have moved with the test. The
    유사암 path is held, beside the share of 2.0 at 80, on an incidence table cut at 80 and
    a share table running to 100, the male ratio rising to 3.0 there (`_past_the_grid`):
    the rows `Data.incidence_by_age` gives hold every age 0 to 100 for each sex, and the
    edge is found at male 100, past the grid. A new test,
    `test_hosp_day_cap_days_below_a_later_year_s_stay_is_outside_its_domain`, reads a care
    table whose longest stay, 30 days, is in the fourth select year: a cap of 30 accepted,
    the anchor projecting with `check_hosp_cap` True, and 29 refused, whole. Its name holds
    the review's `-k`, `outside_its_domain and hosp_day_cap`.
  - *Finding 6* (`f2df0c5`). `FLOORS`, ten rows, each naming its point, sends each bound its
    NaN alone (`test_a_nan_that_reaches_a_bound_written_value_first_stays_nan`): the cash
    value's `max(CV − CV_std, 0.0)` by a NaN `cv_std_pp` on row 20, the 갱신형 point at 120,
    전기납 미지급형, whose `cv_pp` is 0 and reads no `cv_std_pp`; the surrender charge's
    run-off by `surr_chg_months` NaN, its formula replaced, on row 26, the no-waiver
    표준형 point at 84, `surr_chg_pp`, `cv_std_pp` and `cv_pp` then NaN and
    `check_cv_floor` False; and the stay cap's residual by `hosp_day_cap` NaN, its formula
    replaced, `check_hosp_cap_resid` NaN and `check_hosp_cap` False (§4, *Settled by
    WholeLife's E step*: a floor no accepted input reaches is held by setting the cell that
    feeds it). The cash value's `min(CV, 0.0)` takes a NaN only beside the `max`, `CV −
    CV_std` NaN whatever its other operand, so its order is unobservable while the `max` is
    written value first: the review's F08 is an equivalent mutant, as the comment above
    `FLOORS` says, and the row sending CV its NaN holds the pair.
  - *Finding 7* (`f2df0c5`). `_sweep_s` evaluates `pols_if_at(t, "BEF_LAPSE")` over the frame
    beside `"BEF_DECR"` and `"AFT_DECR"`, so that T2, T3, the capped splice and the
    committed rows compare it with S; its docstring, the comment above `STATEMENT_CELLS`, the
    splice test's docstring and the committed pass's say so.
  - *Finding 8* (`f2df0c5`). The cohorts test asks `pols_minor_init(1)` beside
    `pols_waived_init(1)` on each short point, for the frame's whole message.
  - *Finding 9* (`f2df0c5`). The every-state test gains a set of inputs, S and this model on
    a tier table whose general wait is 0 (`NO_WAIT`: the anchor by default, every point on
    the full grid), the rows generated from S there, each point's lags `min(60, d)`,
    asserted, and each accepted by `Data` and `proj_len()`. A new light test,
    `test_cohorts_that_fill_a_wait_the_tier_table_shortens_are_read`, holds it under the
    review's `-k` (`cohorts_that`): on that tier table the anchor at 12, its own wait 3
    months, holds lags 1 to 12, its lags 10 to 12 of shares 0 added, which `Data` reads and
    the frame accepts, every check True; and with lag 12 dropped the frame refuses the
    eleven, `W = 0`, whole.
  - *Finding 10* (`7c1ba6c`, the test module's in `f2df0c5`).
    - `model-sec.md`'s *Two clocks* and the package docstring: "every cell the two models
      share agrees at every argument `Cancer_KR_S` evaluates inside its frame", the page
      giving S's `mort_rate(-1)`, 0.00102747 on the anchor's twin, against this model's 0.0.
    - `result_pols`: "the rates are read in the frame alone, at its last row, the 100세
      계약해당일, too, outside cover as `Cancer_KR_S`'s report reads them there".
    - The splice test's docstring and the comment above `RESIDUALS`: each residual held to
      its floor, a tenth of its check's tolerance; the counts at `"BEF_DECR"`,
      `"BEF_LAPSE"` and `"AFT_DECR"` (finding 7).
    - The comment above `FLOORS`: `Cancer_KR_S` writes the account's floor, the run-off's
      and the stay cap's residual bound first; its 표준형 value it writes value first.
    - `model-sec.md`'s *Departures*: `av_pp` and `surr_chg_pp` (the floor value first, the
      run-off on the policy clock), `cv_pp` (the 미지급형 cliff on the policy clock) and
      `risk_prem_pp` (the shares, 0 where no policy is) each on a row of its own; and the
      checks' row: the count's three checks' tolerances scaled by `policy_count()`, where S
      read `pols_if_init()`, and `check_net_cf`'s by it too, beside the sum assured.
    - `proj_len()`'s docstring and the loadings' test: a month's incidence past 1 is
      refused, past which the lives would go below 0 by the month's own exit; at the edge
      they can round below 0 by hundreds of orders of magnitude, −3.7e-270 on the anchor,
      which no check reads the sign of. The page's sentence already said "past 1".
    - The `sec_kr` job's comment gives the final tree's times: about seventeen minutes over
      its core and an hour and forty-five over its full grid.
  - *Decision 1's two cuts* (`f2df0c5`). The runner's test runs, by default, the anchor cell
    and the anchor at 240, and the block on four rows of the committed table, a copy of the
    runner beside them, a row of each kind (`BLOCK_CORE`: twin 6, the anchor's one-row frame
    at 720, the no-waiver point issued 13 months on, and the K14 row at (3, 245)); the full
    grid the point issued 13 months on and the block on all 30. The NaN-residual test runs,
    by default, on six committed rows, a row of each kind (`NAN_ROWS`: the core's four, the
    anchor's one-row frame and twin 6), the full grid on the other 24. In the default run
    the runner's test took 17.1 s (129.5 s in the review), the NaN-residual test's
    `check_similar_ledger` case 11.1 s (178.8 s).
  - *The committed pass's fixture docstring* (`f2df0c5`, decision 7's form): the pass reads
    `sec_model` at the shipped References, which no test sets, so that every test moving a
    Reference reads a model of its own; a `grep` finds no assignment to it.
- *§4 as `ce387d1` refines it.* The floors stand. Each is a tenth of its check's
  tolerance, and none of Cancer's checks scales with a month's own amounts: each tolerance is
  one figure for the row, `roll_fwd_tol` times `max(policy_count(), 1)`, `max(sum_assured(),
  1)`, both, or neither, so a tenth of it is a tenth of each month's. A tenth of each lies at
  least ten times above the largest parting the full grid measures for its residual (the
  build's *Departures* 11: the statement's 5.8e-11 won against ₩5.0e-4, the count's 3.4e-16
  and the 유사암 ledger's 6.0e-15 against 1e-11), so none takes ten times its parting. No
  formula of the model moved in the rework, so the partings stand as the build measured
  them, and the review's 112 rows of its own part by at most 5.3e-15 (the 유사암 ledger);
  the capped splice's rows pass the comparison at the same floors.
- *Corrections to the record* (`records/M11.md`, the plan's *Record — M11*), which this
  rework does not edit:
  - *What exists now*, the model: "31 cells new, 71 of S's rewritten and 54 kept" reads 31
    new, 72 rewritten and 52 kept, 4 identical and 48 with a new docstring alone, of S's
    124 (`m11r/celldiff.py`, the review's `derive/celldiff.py` on this tree: unchanged by
    the rework, whose `Projection` edits are docstrings). `Data.diag_cohorts`' rule 7
    admits shares of 0 on a point counting 0 (finding 1).
  - *What exists now*, the tests: "913 cases, 380 by default" reads 913 cases, 428 passed
    and 485 skipped by default on the build's final tree (the plan's *Decided* 1); on the
    rework's, 951 cases, 453 passed and 498 skipped by default (*The gate*).
  - *Departures and precisions*: 12 stands as the builder wrote it, the held-values test's
    full grid on the core's points and the one-row frames, a departure from §4's "one test
    over every committed point holds it", the orchestrator's to decide (finding 12;
    recommended: accept, the seven Reference values each failing `check_net_cf` on every
    point arithmetically, a NaN times a count of 0 included); 20 reads "S's sweep caches
    every S cell but `policy_id`, `prem_int_rate_used` and `pols_if_at` at every timing, no S
    formula reading the count by a timing; `_sweep_s` evaluates the count at `"BEF_DECR"`,
    `"BEF_LAPSE"` and `"AFT_DECR"` over the frame and `prem_int_rate_used`, so that T2, T3
    and the committed rows compare them" (finding 7); and two more: "22. *A row counting 0
    carries every share 0*, the generator's where S holds no life, which `Data`'s rule 7
    admits (finding 1)"; "23. *The runner's block and the NaN-residual test run on four and
    six rows by default*, every committed row on the full grid (decision 1)".
  - *Measured*: the build's final tree was not measured by default ("still queued"); the
    plan's *Decided* 1 gives 1,252 s, the review 1,526.9 s wall and 1,087.6 s of CPU, 428
    passed and 485 skipped, peak 2,214 MiB, load 0.97 to 5.17. The rework's, every run
    alone with its CPU, below.
- *The rework's faults*, the review's 23 missed, each injected into a copy of its own
  (`m11r/faults/faults.py`, a copy of the review's runner pointed at `m11r/faults/base`,
  the rework's tree before its commits, `git archive ef26631` with the six changed files
  over it; hard links but for the file a fault edits, unlinked and written afresh), never
  into the worktree, each run by the review's `-k` on the default selection with `-x`, so
  that the first failing test is named, under a memory cap of 1.9 GB (`capped.py`, no
  slot); F27 adapted to rule 7's new line, the tolerance's factor 1.5 the same. 22 are
  caught, F08 is equivalent:
  - F12 to F15, `proj_len()`'s stretches moved: the order rows of finding 2, "the mortality
    table before a frame ended", "a frame ended before the cohorts' count", "the repricing
    rate before the incidence loading" and "the diagnosed lapse loading before the
    repricing rate", 25 s, 21 s, 97 s and 67 s;
  - F16 to F19, `Data`'s rules moved: the order rows of finding 3, (2, 3), (4, 5) of
    `MALFORMED` and (3, 4), (4, 5) of `COHORTS_MALFORMED`, 6 s each;
  - F20 and F21, the run-off's and the stay cap's floors bound first: `FLOORS`' "the
    run-off" and "the stay cap", 9 s each;
  - F24, `pols_minor_init` without its `proj_len()`: the cohorts test, 148 s;
  - F25 and F26, the mortality table a year short at either end: the mortality test, 10 s
    and 12 s;
  - F27, the states held to 1.5 times `state_sum_tol`: `COHORTS_MALFORMED`'s first float
    past, 6 s;
  - F28 and F29, `lapse_rate_max` without a branch: the loadings' test, on the table whose
    rate at 납입완료, or whose post-payment rate, is the largest, 75 s and 76 s;
  - F30, the lag range on the point's own wait: the wait test of finding 9, 8 s;
  - F33, the care table's first year's stay alone: the stay cap test, 10 s;
  - F34, `incidence_by_age` over the incidence table's ages: the loadings' test, the rows
    short of age 100 on the grid cut at 80, 70 s;
  - F35, the cash value's `max` bound first: `FLOORS`' "the 표준형 bound alone", 24 s;
  - F22 and F23, the count at `BEF_LAPSE` without the month's diagnoses or without the
    progression of the 특정소액암 lives: the review's `-k` for them, narrowed to the committed
    pass's tests once its first, with the splice beside them, passed the cap, names the
    committed rows' test `continues_their_s`, where it is
    `test_the_committed_rows_continue_their_s_points`, so that it selects the count's two
    tests over the pass alone, which F22 passes (2 passed, 164 s, as in the review); with
    the name as it stands, `-k continue_their_s`, each is caught there, the count at
    `BEF_LAPSE` on row 17, the anchor at 447, parting from S's first, by 6.9e-4 under F22,
    183 s and 211 s, peak 646 MiB (`m11r/faults/run_k.py`);
  - F08, the cash value's `min` bound first: passes, 10 passed, 28 s, equivalent (finding
    6).
- *The gate*, on the shared 4-CPU Linux machine, Python 3.13 with modelx, five other agents
  beside it, `free -g` checked first, each heavy run in its own `heavy.sh` call and alone of
  this agent's heavy runs (`scratchpad/bin/timed_cpu.py`: elapsed, CPU, the children's peak
  RSS and the load at start and end):
  - the module by default, `-m "not cython"`, on `f10f963` with the prose later committed
    as `7a9ec51` (`7c1ba6c` rebased) but the job's comment, before the rebases onto
    `ad568a6`, `aa14748` and `c638b1b`, its Cancer files byte for byte the final tree's (the
    rebases moved other products' files and their entries in the shared files): 453 passed
    and 498 skipped (the build's 428 and 485: the 25 more by default are `LATER_ORDER`'s 9,
    `MALFORMED`'s 4, `COHORTS_MALFORMED`'s 6, `FLOORS`' 2, the wait test, the stay cap test
    and the capped splice's 2; the 13 more skipped the capped splice's other 2, the
    NaN-residual test's 10 full-grid cases and the runner's), in 1,002.1 s wall and 925.8 s
    of CPU, peak 3,268 MiB, load 6.19 at start and 3.70 at end: within KR6's 4.5 GiB, and
    past its five minutes by 626 s of CPU, 0.257 of the machine's hour (the review's run of
    the build's tree, 1,087.6 s of CPU, 0.302). The dearest left: the committed pass,
    140.1 s, which the rule keeps; the guard test, 91.4 s; the every-state test, 57.2 s with
    its new set; T6, 51.5 s; the cold chains, 47.8 s; the history's fixture, 43.4 s; the
    capped splice's fixture, 38.7 s; the edges test, 34.6 s. Every kind of case stands in
    the default run; a further cut would move one to the full grid;
  - the full grid in two parts, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: the splice
    class, `-k TestTheSplice`, on `7a9ec51`, before the rebases onto `aa14748` and
    `c638b1b`: 449 passed (the build's 449) in 3,229.9 s wall and 3,094.7 s of CPU, peak
    4,840 MiB (the build's 4,779), load 4.29 to 4.15, the every-state test 487.0 s with its
    five sets, the guard test 193.8 s; the rest, `-k "not TestTheSplice"`, on `ec094e6`,
    before the rebase onto `c638b1b`: 502 passed (the build's 464; the 38 more are the
    cases the rework adds) in 3,010.2 s wall and 2,552.8 s of CPU, peak 1,761 MiB, load
    4.42 to 3.36, with numpy's 28 `RuntimeWarning`s, infinity less infinity, all from the
    held-values test's infinity cases (14 cases, run alone: the same 28), as the build's and
    the review's runs show; the
    full grid's two parts 6,240.1 s wall, an hour and forty-four minutes, and 5,647.5 s of
    CPU, 1.57 of the machine's hour (the build's 6,867 s wall);
  - `gen_sec_points.py Cancer_KR_SEC --check`: "the generated files are current", on
    `ef26631`, on `ad568a6` and on the final tree (72.3 s, 66.3 s of CPU, peak 1,532 MiB):
    finding 1's generator moves no committed file;
  - `gen_sec_fingerprint.py Cancer_KR_SEC --check`, in a slot, on the final tree:
    "Cancer_KR_SEC reproduces its fingerprint", 130.9 s, 129.8 s of CPU, peak 4,457 MiB: no
    committed number moved;
  - krlib's whole suite, once, the rework changing a shared file, `kr_sec_support.py`
    (`heavy.sh --big`, both big slots, 10 GB available at its start and no conventions run
    beside it): krlib's tests without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`,
    `-m "not cython"`), in one process, on the final tree: 2,412 passed, 20 skipped and 10
    deselected as compiled, in 2,291.4 s wall and 2,163.5 s of CPU, peak 7,038 MiB, load
    2.72 to 3.62; the conventions' `Cancer_KR` cases among them, 66 passed and 2 skipped
    (`test_net_cf_is_income_positive` on both models, as in the review), and the `sec_kr`
    job's wiring test;
  - the compiled conventions, `-m "not cython"`, on the final tree: 60 passed, the nine
    compiled tests deselected, in 27.7 s, peak 483 MiB;
  - `check_sec_harness.py`, on the final tree: exit 0, krlib's copy 149 statements
    compared, 77 and 78 set aside, uklib's 149, 77 and 76, jplib's 149, 77 and 91;
  - `doccheck.py`, on the final tree: 621 pages, 0 warnings or errors, in 281.8 s, 239.2 s
    of CPU, peak 1,802 MiB;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files; `md_lint.py
    lifelib/libraries/krlib`: 0;
  - the names search: no CSV changed; `names_search.py` over the product's ten CSVs, 74
    terms of `sources.md`, no hit; the 74, NFKC-normalised and casefolded, in the lines the
    three commits add: none.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *Finding 1's fix*, (a), taken: a row counting 0 carries every share 0, `Data`'s rule 7
     admitting it. Recommend recording it in §6.5 beside jplib's "as at issue" rule, which
     jplib's harness keeps, and saying in §5's T2 that a row S holds no life at continues S
     too.
  2. *Departures 12*, the held-values test's full grid on the core's points and the
     one-row frames: recommend accepting it in §4's form, as the review does, the seven
     Reference values each failing `check_net_cf` on every point arithmetically.
  3. *The default run* at 925.8 s of CPU after the two kind-keeping cuts: recommend letting
     it stand past KR6's five minutes, every kind of case kept; the next cut would move a
     kind (the guard test's 91.4 s, or the every-state test's sets) to the full grid.

