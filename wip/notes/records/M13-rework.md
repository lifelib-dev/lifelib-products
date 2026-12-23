**Review and rework.**
- *The review* (`reviews/M13.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk` as cherry-picks, `7e38582` (the copy), `69f730d` (the E
  step) and `7b20435` (the fingerprint), and the plan's *Record — M13* (`062abb1`), against
  the brief, the plan, the analyst's notes, JPLIB-SEC-PLAN.md §4 and §6.8 with jplib's
  *Record — M13*, and CLAUDE.md's two rules; it re-derived every committed column and all
  1,233 lines of the companion by an extraction of its own, compared the nine twins with S
  in 695,417 values, restated 125 rows of its own in three sets, and injected 48 faults into
  copies of its own (`review/M13/faults/`). No committed number is wrong, and the builder's
  four decisions stand, the third wanting its lower side (finding 1). Its eleven findings:
  two defects in what the model refuses (1, 2), seven gaps in what the tests hold (3 to
  9), one in prose (10) and one in the record (11). Of its 48 faults the 16 controls were
  caught; 31 of the 32 aimed at what the reading found unheld passed every test meant for
  them (O1 to O4 and O6, D1 to D5, T1 to T17, N1, N2, S1 and S2), and O5 was caught by a
  row meant for another bound.
- *How each was closed*, in three commits, on `0e3d8b2` (Child's E step's record) in the
  end. The
  worktree, clean, was reset to `c638b1b` (`git reset --hard`), the build's commits having
  landed as cherry-picks. The model's fix and the tests were made there; the container
  restarted once mid-way (every process killed, the worktree and the scratch files
  intact), and the runs it cut off were made again. The three commits were made on
  `c638b1b` (`5426084`, `6a48020`, `630455f`) and, at the coordinator's word that the tip
  had moved to `4b139b0` (Cancer's rework: Cancer's files, its two helpers in
  `kr_sec_support.py` and the `sec_kr` job's comment), rebased onto it without a conflict
  (`a35ac6a`, `f0da0e0`, `4b7cd11`). Two order rows for rule 6's new side were then folded
  into the tests commit and the model commit's message corrected (its largest entry rate
  read 0.0165 on point 1; it is 0.0334 on the g6 points), the trees otherwise unchanged,
  by `git commit-tree` and `git reset --soft` on the worktree's own branch (`bfe213f`,
  `e66d47a`, `9b5a415`); and the docs commit was amended with the job's time, measured on
  the tree (`2a62cf2`). At the coordinator's word that the tip had moved again, to
  `0e3d8b2` (VA's C step and Child's E step: the registry, the harness, both conventions
  modules, the workflow and `index.md`), the three were rebased onto it without a
  conflict, the `sec_kr` job's comment keeping LTC's new times beside Child's: `dff74dd`,
  `f46307d` and `7517951`, the final hashes, below. Cancer's rework touched no file of
  LTC's and no line the LTC module reads in the shared ones (`git diff c638b1b 4b139b0` on
  `kr_sec_support.py`: `_cancer_healthy_share` and `_cancer_cohorts`' docstring alone);
  nor did VA's C step and Child's E step (`git diff 4b139b0 0e3d8b2`: in the harness VA's
  and Child's helpers and specs alone, no shared function; in the registry their entries;
  in the conventions modules comments and their cases). LTC's product directory, its test
  module and conftest are byte for byte the same on `2a62cf2` and `7517951` (`git diff
  --stat` on them: empty). The gate below says which tree each run was made on.

  | Finding | Commit |
  |---|---|
  | 1, an amount below the blend refused by `Data`, and 2, the tables whose rates leave their range refused by `proj_len()`, option (a); the docstrings and the page's refusal paragraph | `dff74dd` |
  | 1 and 2's tests, and 3 to 9, the tests; 10, the module's sentences | `f46307d` |
  | 10, the page's sentences and the job's time | `7517951` |
  | 11, the record | this record, below |

  No committed number moves: `gen_sec_points.py --check LTC_KR_SEC` ("the generated files
  are current") is clean on the final tree and `gen_sec_fingerprint.py --check
  LTC_KR_SEC` on `2a62cf2`, whose inputs to it are the final tree's (*The gate*). `LTC_KR_SEC`'s formulas move in `Data.ann_cohorts`' rule 6 and in
  `proj_len()`'s new stretch alone.

  - *Finding 1* (`dff74dd`; tests in `f46307d`). `Data.ann_cohorts`' rule 6 now holds, on
    a cohort certified at or after its point's `red_mths`, `duration_mth − z ≥ red_mths`,
    where the 감액 factor is exactly 1 and S's amount the grade blend, a weighted mean of
    the two annuities, the amount at least `min(annuity_high, annuity_low) (1 − 2⁻⁵¹)`, the
    blend's rounding the other way, as its upper side holds `max(annuity_high,
    annuity_low) (1 + 2⁻⁵¹)` (decision 3). Inside the 감액기간 the factor runs from 0 to 1
    over the References' domains (`1 − (1 − red_fraction) disease_share`), and 0 stays the
    bound there. The check is rule 6's second side, after its range and before rule 7, with
    its own message ("ann_amount_init must be at least its point's min(annuity_high,
    annuity_low), within 2**-51 of it, on a cohort certified at or after red_mths, whose
    감액 factor is 1"). The committed companion holds 1,169 cohorts certified past the
    감액기간, the least amount ₩309,123.65 (point 26's z 45), 1.030 times its point's
    ₩300,000, and 64 inside it. `COHORTS_MALFORMED` gains the float below the edge,
    299999.9999999998, the first below 299999.9999999999 the default parser reads back,
    on the anchor at 16's z 4, certified at policy month 12, its `red_mths`, exactly; the
    review's ₩1 on the anchor at 130's z 1; and two order rows, rule 6's range before its
    new side (an amount past the larger annuity on z 3 beside ₩1 on z 4) and the new side
    before rule 7 (₩1 on z 4 beside paid lives at the test month z 12). The edges test
    reads the edge, 299999.9999999999, on the oldest point at 84's z 2 beside
    `AMOUNT_EDGE` on its z 1, both projected, and an amount of 0 inside the 감액기간 on the
    표준형 point at 63's z 59 (certified at 4) and on the anchor at 16's z 5 (certified at 11,
    the 감액기간's last month), the month boundary held from both sides. The every-state
    test passes on both grids: no state S reaches is refused. `Data`'s docstrings, the
    `Projection` module's and `model-sec.md`'s refusal paragraph say so.
  - *Finding 2* (`dff74dd`; tests in `f46307d`), option (a), as the coordinator decided.
    `proj_len()` refuses, after the mortality table and before the frame, on every point,
    at every whole age of the contract, `issue_age_min` to `term_age_max`, each in the
    cells' own arithmetic and naming the point, in this order:
    1. *prevalence_table.csv*'s logistic, its exponent `-prev_beta (x - prev_x_mid)` past
       709.782712893384, the largest `math.exp` takes, at any age `x` (the progression
       reads it at the attained age, the entry rates at `max(x, sub65_age)`);
    2. *incidence_table.csv*'s carry-down below `sub65_age`, its exponent
       `-sub65_gradient() (sub65_age - x)` past it;
    3. on a point with the rider, *dementia_table.csv*'s logistic past it at
       `max(x, sub65_age)`;
    4. the prevalence rounding to 1 at `max(x, sub65_age)`, where the entry rates divide by
       `1 - P` (S's bare `ZeroDivisionError`), and 5. on the rider the dementia prevalence
       the same;
    6. the month's entry rate from health, `(inc_rate_direct_at(x) + inc_rate_light_at(x))
       / 12`, past 1, where the healthy share falls below 0 with `check_nesting` alone
       failing; and 7. on the rider the month's dementia rate, `dem_inc_rate_at(x) / 12`,
       past 1.

    Each table is the point's own: its sex's logistic, its gate's shares, the rider's table
    on the rider alone. A NaN passes each comparison, to reach a check and fail it (the
    floors' NaN tests run through `proj_len()`). Every committed point passes far inside
    each: the largest exponent 11.93 (the female prevalence at 30), the carry-down's below 0
    on the shipped table (its gradient rises with age), the dementia's 3.06; the smallest
    `1 − P` 0.384 and `1 − P_dem` 0.573; the largest month's entry rate 0.0334 (the g6
    points at 100) and dementia rate 0.0162 (`m13r/` probes). `proj_len()`'s docstring, the
    `Projection` module's *What S lets leave its range* and `model-sec.md` say so.
    - `RATE_TABLES`, seven cases, each a table `Data` accepts, refused on the point that
      reads it by the whole message, and a point that does not (the other sex, or no
      rider) projecting: the male prevalence at a slope of 40 about 50 (its exponent 800.0
      at 30); the male incidence at 60 all but 0, 1e-300 (the carry-down's 1191.38 at 30);
      the dementia logistic at 40 about 90 (1000.0 at 65, point 5); the prevalence at a
      ceiling of 1 with a slope of 3 about 70 (rounding to 1 at 83), and the dementia's with
      the ceiling and both factors 1 (the same, point 5); the male prevalence at 0.9999
      with a slope of 15.7 about 75 (the month's entry rate 1.742 at 82); and the dementia
      at 0.999999 with a slope of 30 about 85 (its month's rate 1.253 at 85).
    - `test_each_rate_refusal_is_held_at_its_edge`, each refusal at its edge and one float
      past it, each table value one the default parser reads back: the male prevalence at
      a slope of 709.782712893384 about 31, its exponent at 30 exactly the edge, read and
      projected, and at 709.7827128933841 refused; the dementia's about 66 the same (at the
      edge its month's rate, 19.47 at 66, refuses next); the carry-down's gradient set on a
      model read for the test, `sub65_gradient` given its own formula with the edge's value
      (−20.279506082668114, the exponent at 30 709.782712893384, the entry rate refusing
      next) and the float past (refused); the prevalence's rounding to 1, the largest slope
      about 70 at a ceiling of 1 at which `1 − P(100)` is above 0, 1.2245600189892367,
      found by bisection to adjacent floats (the entry rate refusing next at 79), and
      1.224560018989237 refused at 100; the dementia's the same, the rider's point
      projecting at the edge; and the two months' rates at 1, `inc_rate_light_at` at 70
      and `dem_inc_rate_at` at 85 given formulas of their own with the largest value at
      which the month's rate is at most 1 (read) and the float past (refused).
  - *Finding 3* (`f46307d`). `PAST_THE_CAP`, fifteen rows, and
    `test_proj_len_refuses_past_the_cap_in_the_order_it_states`: each row breaks the two
    refusals either side of a boundary, on a copy of its own with its References set on the
    model just read, and is named by the earlier, the message whole: the cap, then the
    guarantee (point 1 at a cap of 30 and a guarantee of 18); the guarantee, then the
    mortality table (a guarantee of 18 on a table cut at 99); the issue age, then the table
    (`issue_age_max` 39 on a table cut at 90); the table, then the prevalence logistic; each
    of finding 2's seven before the next (the male prevalence and carry-down on point 1, the
    female sets on point 8, the rider's g3 point); the dementia rate, then the frame (the
    rider's g3 point at 181 moved to 481, its 만기 past); the table, then the frame (the
    anchor at 601 on a table cut at 90); the frame, then the cohorts (the anchor at 601,
    its z 50 dropped); the cohorts, then the rider's ledger inside its wait (the rider's g6
    point restated at 15, its ledger kept, z 13 and z 5 dropped, 11 cohorts where the window
    holds 12); and the ledger inside its wait, then above the compartments (the same point
    at 15 with its window whole, its healthy share 1e-11 down and its ledger 1.0). O5, which
    `NOT_ISSUED`'s cap of 0 held by accident, is held by the first row.
  - *Finding 4* (`f46307d`). `MALFORMED` gains a missing column beside a repeated
    `point_id` (1, 2), a repeated `point_id` 16 beside a negative count on 17 (2, 3), a
    duration of 600.5 beside a point issued 121 months on (4, 5), and a point issued 121
    months on beside a flag of 2 (5, 6); `COHORTS_MALFORMED` a missing column beside a
    fractional `z` (1, 2), a fractional `z` beside an unknown point (2, 3), an unknown point
    beside a `z` twice (3, 4), a `z` twice beside a `z` of 0 (4, 5), and rule 6's two rows
    (finding 1).
  - *Finding 5* (`f46307d`). Each threshold at its edge and one float past it, through the
    writer's read-back (`_read_back`, `_held_below`, `_held_above`, `_edge_of`):
    - the compartments' sum: the largest healthy share at which the three sum to 1 within
      `state_sum_tol` in `Data`'s own arithmetic, `((h + l) + c - 1).abs() <= tol` on the
      read-back shares, found float by float (`_sum_edge`): on the oldest point at 84,
      0.9502542628387658, read and projected; on the anchor at 130, 0.9977368233918428,
      the float past, refused (`MALFORMED`);
    - the cohorts' sum: the anchor at 16 at ten million policies, its oldest cohort's live
      lives at the largest value at which the cohorts sum to the care lives within the
      scaled tolerance, `pandas`' `groupby` sum on the read-back lives in the file's order
      (`_cohorts_sum_edge`), 2.816723369282378, read, and 2.8167233692823785 refused;
    - paid lives one float below the live ones (5.252818201628725e-07 against
      5.252818201628726e-07, line 3), refused;
    - an amount of 0 inside the 감액기간 read (finding 1);
    - the mortality table cut at 99 and from 31, each refused on points 1, 7 and 16 by the
      frame's message, and from 31 `mort_rate_at_age`'s own refusal asked directly;
    - a cap of 12 months with a guarantee of 12 (the 1등급 twin at 1, a year of cover, a
      frame of 12 rows) and a guarantee at a cap of 60 (the oldest point's twin), each
      read and projected;
    - in `UNREADABLE`: a mortality rate one float below 0, the prevalence ceiling one float
      past 1 (1.0000000000000002), the dementia factor one float past its edge
      (1.2051096649795134 against 1.2051096649795132 at the ceiling 0.8298, `FACTOR_EDGE`
      and `FACTOR_PAST` found float by float in `Data`'s product, the edge read in
      `TABLE_EDGES`), an incidence rate and a 계약자적립액 ratio one float below 0, the
      1등급 share one float above the 1~2등급 share (0.22200000000000003), and the
      incidence age at 2**53; and in `COHORTS_MALFORMED` a `point_id` at 2**53. 50 cases
      where there were 43. The comment above `TABLE_EDGES` says each is refused one float
      past its edge or past the same rule's edge on another line of the table.
  - *Finding 6* (`f46307d`). The capped pair gains variant 21, S point 5 (male, issued at
    30 to the 100세만기, the rider on) on g2, a gate with a light state, and `CAPPED_REFS`
    gains `light_mort_mult` and `dem_mort_mult` of 6 beside `care_mort_mult`, so that the
    light-grade and the rider's mortality caps bind from age 99, policy month 828, as the
    care cap does on variant 20; the full grid restates it at 827, 828, 829, 839 and 840,
    the core at 839. The reach test's statics name "the capped light-grade and rider
    mortality on a gate with a light state", and `IN_FRAME` "the light mortality's cap
    binding" and "the rider's mortality's cap binding".
  - *Finding 7* (`f46307d`). `FLOORS` gains two rows, each sending its bound a NaN of its
    own: the rider's `min` by a NaN carried, `pols_entry_dem_frac` NaN at month 1 on the
    rider's g6 point at 420, `pols_dem_frac(2)` asserted NaN, which `min(bound, carried)`
    would read as the bound; and `dem_inc_rate_at`'s cap by `mort_rate_at_age` NaN at 65 on
    the same row with `mort_force_at` given its own value from the table, asserted a number,
    so that the NaN reaches the inflow through the cap alone, `dem_inc_rate_at(65)`
    asserted NaN. The test takes the month from which a cell's own recursion carries the NaN
    and other cells' formulas of their own.
  - *Finding 8* (`f46307d`). `_sweep_s` evaluates `disclosed_inc_at` and
    `disclosed_inc_ratio_at` at each attained age of the frame from the month on the books,
    so T2, T3 and the committed rows compare them with S; its docstring says so.
  - *Finding 9* (`f46307d`). The core gains S point 3 at 59, age 64 at `t = 0`, the sub-65
    carry-down in its last year, and `IN_FRAME` gains "an age below sub65_age" and "a gate
    without a light state" (`prev_light_at(age) <= 1e-12`), which the core reaches on the
    g6 rows.
  - *Finding 10* (`f46307d` for the module, `7517951` for the page and the job).
    `model-sec.md`'s *Two clocks* agrees "bit for bit, at every argument `LTC_KR_S`
    evaluates in its sweep", and says that outside the frame, at `t = −1` and at
    `proj_len()`, S reads its tables where this model answers 0. Its departures table names
    the twelve rewritten cells no row named: the table readers through `Data`'s checked
    cells (`prev_param`, `lapse_param`, `dem_param`, `share_ge_at`, `share_slope_at`,
    `sub65_gradient`, `disclosed_inc_at`, `av_ratio_at`) and `pols_death_act`,
    `pols_death_care`, `pols_lapse` and `ann_amount_at`, S's frame guard rebased to
    `in_cover`. Its *Tests* name the new holds. In the module: the comment above
    `TABLE_EDGES`, the edges test's docstring, the state sum tolerance test's, the comment
    over `NOT_ISSUED` (each bound refused at the next value its unit allows past it, and
    where each is accepted) and the module docstring's T5 say where each threshold is
    held; *Memory* reads 1 to 841 months; `CALL_DEPTH`'s comment "every committed frame but
    the one-row 만기 frame runs 41 months or more"; the runner's test 1,549 of the block's
    11,930 rows, 13%. The policy clock test's sentence on the rider's wait is made true:
    it asserts the rider's g6 point in force at 16 diagnoses from `t = 0`, its wait behind
    it on the policy clock and 15 months ahead on the valuation clock (the review's C2, the
    wait on the valuation clock, now fails it, run against it alone). The `sec_kr` job's
    comment gives LTC's final times, eight minutes over its core and forty over its full
    grid, where it gave nine and fifty (*The gate*).
- *§4's floors.* Unchanged: each residual's floor is a tenth of its check's tolerance, and
  `d1ee7aa`'s refinements move none, each tolerance a count's or a constant. On the full
  grid, variant 21's rows among them, the floor test prints the largest partings: the
  count's roll-forward 5.6e-16 (variant 13, no wait and no 감액, at 1) against its floor
  of 1e-13, 180 times; the nesting's 2.2e-16 (point 9 at 4), 448 times; the ledger's
  1.1e-16 (point 8 at 14), 901 times; the statement's 2.2e-11 (point 8 at 179) against
  1e-7, 4,580 times; the account's continuity and the surrender form's 0.
- *Corrections to the record* (`records/M13.md`, the plan's *Record — M13*), which this
  rework does not edit (finding 11):
  - *Departures and precisions*, 13: `AT_THE_BOUND`'s floors apply to every key of
    `pols_entry_dem`, `claims`, `claim_expenses` and `net_cf`, and to the report's columns,
    over the whole frame of a row whose rider's ledger is at its bound at the valuation
    date (`_floored`), not in month 0 alone; harmless at the four ulps they admit (2.7e-9
    won), as the module's comment says ("there", the row).
  - *What exists now*, T5: "`proj_len()`'s order of refusals" held the domains and the
    contract's bounds as far as the cap; it is now held past it too (finding 3). "Each
    value just past a bound" held some thresholds at a distance; each is now held at its
    edge and one float past it (finding 5). And T5 gains the tables whose rates leave their
    range (finding 2).
  - *Measured*, "the core's reach held the full grid's": of the branches its lists named;
    they now name the four branches findings 6 and 9 add.
  - *Measured* gave no CPU time. The E step's final default run, 419.5 s wall at load 2.96
    to 2.17, was not timed for CPU; the review's, 394.6 s wall and about 395 s of CPU at
    load 3.7. This rework's runs each give their CPU time (*The gate*).
  - *What exists now*, the tests: 727 cases (379 passed and 348 skipped by default) read
    779 (427 and 352); `MALFORMED` 115 where it was 111, `COHORTS_MALFORMED` 39 where 29,
    `UNREADABLE` 50 where 43, `FLOORS` 11 where 9, the core 20 splices where 18, and
    `RATE_TABLES` 7, `PAST_THE_CAP` 15 and the rate edges' test new.
- *The rework's faults.* Each in a copy of its own of a snapshot of the rework's krlib on
  `4b139b0`, its LTC files the final tree's (`m13r/faults/`: the review's runner
  `review/M13/faults/faults.py` copied, its base set to the snapshot and its selections
  widened to the rework's tests; `results.jsonl`, `logs/`), never in the worktree, run
  `-x` against the tests meant to catch it; the light runs under 2 GB outside the slots,
  one at a time, and those reading the splice in a slot of `heavy.sh`'s each. The light
  runs were made before the two rule-6 order rows were folded in (and once before on
  `c638b1b`, through T5, cut off by the container's restart, alike); A6, A7, O5 and C2 and
  the heavy runs after, on the tree with them.
  - *The review's 31 missed*, every one caught:
    - O1 (the mortality table moved after the frame, with the new stretch): `PAST_THE_CAP`'s
      "the dementia rate, then the frame" and "the mortality table, then the frame", 39 s;
      O2, O3 and O4: its frame-cohorts, cohorts-ledger and ledger-ledger rows, 37 to 38 s;
      O6 (the table moved to the head of the bounds): its guarantee-table row, 41 s
      (finding 3);
    - D1 to D3: `MALFORMED`'s (2, 3), (4, 5) and (5, 6) rows, 9 to 16 s; D4 and D5:
      `COHORTS_MALFORMED`'s (3, 4) and (4, 5) rows, 12 and 13 s (finding 4);
    - T1: the compartments one float past the tolerance, 12 s; T2: the cohorts' sum test,
      13 s; T3: paid lives one float below the live ones, 12 s; T4: the mortality table
      test (cut at 99 and from 31), 7 s; T5 and T6: the edges test (the cap of 12, the
      guarantee at the cap), 65 s each; T12: the edges test (an amount of 0 inside the
      감액기간), 23 s; T7 to T11, T13 and T17: `UNREADABLE`'s mortality rate, prevalence
      ceiling, dementia factor, incidence rate, 계약자적립액 ratio, grade share and
      incidence age cases, 50 to 72 s; T16: `COHORTS_MALFORMED`'s `point_id` at 2**53,
      14 s (finding 5);
    - N1: `FLOORS`' "the rider's min, its carried operand", 13 s; N2: "the rider's
      mortality cap in its inflow", 18 s (finding 7);
    - T14 (the light-grade cap at 0.9) and T15 (the rider's at 0.9), each in a slot: T2's
      `point20-d839`, 95 s (92.7 s of CPU, 2,960 MiB) and 170 s; the capped pair's
      References now hold both multiples at 6, so the cells read on variant 20's row part
      from S first, ahead of variant 21's, whose light lives they move (finding 6);
    - S1 (`disclosed_inc_ratio_at` over `1 − P`), in a slot: T2's `point3-d59`, the core's
      new row, 48 s (47.3 s of CPU, 2,775 MiB); S2 (`disclosed_inc_at`'s lower
      extrapolation on the table's end ages): T2's `point20-d839`, the first core row from
      an S point issued below the table's first age, 40, whose sweep holds those ages, 97 s
      (78.2 s of CPU, 2,961 MiB) (finding 8).
  - Two of the review's controls against the rows meant for them alone: O5 (the guarantee
    refused before the cap), which `NOT_ISSUED`'s cap of 0 caught by accident, against
    `PAST_THE_CAP` alone: its first row, 3 s; and C2 (the rider's wait on the valuation
    clock) against the policy clock test alone: its point in force at 16, 1 s.
  - *The rework's own, 20*, on its two model changes, every one caught: A1 (the lower side
    removed), A3 (a cohort certified at `red_mths` taken as inside), A4 (the side held
    inside the 감액기간 too) and A5 (2**-50 of slack): `COHORTS_MALFORMED`'s row at
    `red_mths`, 13 to 16 s; A2 (the edge refused, `>` for `>=`): the edges test, 22 s; A6
    (the side after rule 7): its (6, 7) row, 15 s; A7 (before the range): "a blank amount",
    13 s; B1, B3, B5, B6, B7, B9 and B10 (each refusal removed): its `RATE_TABLES` case,
    3 to 9 s; B4 (the dementia table on a point without the rider): the dementia case's
    other point, 12 s; B2, B8 and B11 (each refused at its edge, `>=` for `>`): the rate
    edges' test, 8 to 18 s; B12 (the carry-down before the prevalence) and B13 (the entry
    rates before the roundings): `PAST_THE_CAP`'s prevalence-carry-down row and the
    rounding case, 3 and 4 s.
- *The gate*, on the shared 4-CPU Linux machine, Python 3.13 with modelx, five other agents
  running beside it, each run timed by `bin/timed_cpu.py` (elapsed, CPU, the children's
  peak RSS, the 1-minute load at start and end). On the final tree, `7517951`:
  - The module by default, `-m "not cython"`, in a slot: 427 passed and 352 skipped in
    763.1 s, 497.7 s of CPU, peak 3,233 MiB, load 5.93 to 6.49.
  - The conventions' `LTC_KR` cases, with `--big`: 66 passed and 2 skipped, 616
    deselected (Child's cases among them), in 238.3 s, 218.1 s of CPU, peak 5,159 MiB,
    load 3.52 to 4.92.
  - `gen_sec_fingerprint.py --check LTC_KR_SEC` was not made again here: issued twice,
    each waited about twenty minutes with four runs ahead of it in the slots' line, and was
    withdrawn. It reproduced on `2a62cf2` (below), and every input it reads is the same on
    the final tree: LTC's product directory, its test module (the fingerprint block among
    it), conftest and `tools/` unchanged (`git diff --stat 4b139b0 0e3d8b2` on them:
    empty), the harness changed in VA's and Child's helpers and specs alone (one line of a
    Child comment names a fingerprint). It wants a slot of 4 GB for 83 s, if the landing
    wants it on the final tree.
  - `gen_sec_points.py --check LTC_KR_SEC`: "the generated files are current", 33.0 s, 18.5
    s of CPU, 1,115 MiB; `check_sec_harness.py`: exit 0, krlib's copy 149 statements
    compared and 77 and 85 set aside (VA's and Child's helpers among them), uklib's 149, 77
    and 76, jplib's 149, 77 and 91, 4.5 s; `gen_scaffolding.py lifelib/libraries/krlib
    --dry-run`: 0 files; `doccheck.py`: 625 pages, 0 warnings or errors, 405.0 s, 290.1 s
    of CPU, peak 1,801 MiB; the compiled conventions, `-m "not cython"`, without a slot:
    69 passed and the 12 compiled deselected, the `sec_kr` job's wiring tests among them,
    71.2 s, 41.7 s of CPU, peak 1,424 MiB.

  On `2a62cf2`, the same commits on `4b139b0`, whose LTC files are the final tree's and
  whose shared files differ from it by VA's and Child's entries and comments alone (above),
  so that each holds of the final tree:
  - The module by default, in a slot, before the job's comment (a comment): 427 passed and
    352 skipped in 477.7 s, 436.7 s of CPU, peak 3,234 MiB, load 6.02 to 6.42. The review
    measured 394.6 s wall and about 395 s of CPU at load 3.7; the rework adds 52 cases, the
    splice's two core rows and the rate tables' among them (*Decisions*, 1).
  - The full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts, before the
    job's comment: outside the splice class, without a slot (under 2 GB), 445 passed and
    334 deselected in 836.2 s, 745.2 s of CPU, peak 1,161 MiB, load 5.17 to 6.60; the
    splice class with `--big` and `-rP`, 334 passed and 445 deselected in 1,565.3 s,
    1,538.1 s of CPU, peak 5,915 MiB, load 2.50 to 2.05. 2,401.5 s in all, 2,283.3 s of
    CPU, where the review measured 1,954 s; the job's comment says forty minutes.
  - The conventions' `LTC_KR` cases, with `--big`: 66 passed and 2 skipped, as at the E
    step and in the review, 578 deselected, in 247.7 s, 243.5 s of CPU, peak 5,159 MiB,
    load 5.18 to 3.32, T1 on the nine twins among them.
  - `gen_sec_fingerprint.py --check LTC_KR_SEC`, in a slot: "LTC_KR_SEC reproduces its
    fingerprint", 83.4 s, 83.2 s of CPU, peak 4,080 MiB, load 2.93 to 2.78;
    `gen_sec_points.py --check`, 16.5 s, 14.2 s of CPU; the compiled conventions, 60 passed
    and 9 deselected, 17.6 s; `check_sec_harness.py` exit 0; `doccheck.py` 621 pages, 0
    warnings, 245.9 s, 234.9 s of CPU, 1,790 MiB.
  - No input file changed, so the names search was not run again; krlib's whole suite was
    not run, the rework changing no shared file but the job's comment.
- *Carried into the C step.* `proj_len()`'s new stretch reads the logistics' parameters by
  name, `prev_param("prev_beta")` and the rest, as `prev_rate_at` and `dem_prev_at` read
  them: `kr_sec_support.static_faults` counts four texts there (lines 161, 162, 180, 181
  of the formula), of the 323 it counts in the stage-E model, which the C step's `Data`
  vectors replace with the rest; its loops are over `range` of the contract's bounds, and
  its messages are in `raise` statements alone.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *The default run, further past KR6's five minutes.* 436.7 s and 497.7 s of CPU, 477.7
     s and 763.1 s wall, at loads of 6 to 6.5, where the review measured 395 s of each at
     load 3.7; the 52 cases added are each a kind of hold the review asked for (the two
     splice rows, the order rows, the edges), so no cut keeps every kind. Recommended:
     stands, as decision 2 stood.
  2. *Finding 2's ages.* The refusals read the contract's ages, `issue_age_min` to
     `term_age_max`, on every point, not the point's own: a table that leaves its range at
     ages a given extract does not reach is refused all the same, as the mortality table
     is held to the contract's ages. Recommended: keep (the review's option (a), and the
     compiled model's caches are the contract's).
