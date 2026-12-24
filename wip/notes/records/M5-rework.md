#### M5's review and rework — Critical illness's E step (`CI_KR_SEC` at stage "E")

**Review and rework.**
- *The review* (`reviews/M5.md`). A second agent reviewed the three commits as they landed,
  `875b83c` (the copy), `f53c0e5` (the E step) and `eba8019` (the fingerprint), and the
  plan's record of them (§6.3, *Record — M5*, with its *Decided* items), on `0e3d8b2`. No
  committed number is wrong: every committed column of the 20 rows and the companion's 3,372
  lines re-derive bit for bit from `CI_KR_S`'s CSVs by its own re-run of S's recursions, the
  twins are S's in all 654,440 values a sweep wider than T1's caches (the decrement sum's
  residual apart, by 1.33e-15 of the lives at most), and 81 rows of its own continue S in
  all 5,548,033 values compared, every check True; the gate agreed with the record in every
  count and peak. Its eleven findings: three defects in what the model refuses (1, a loan
  balance held to nothing of its draw; 2, a CI cover reaching the frame's last month; 3,
  cohorts at labels S's 감액 share leaves empty), one in what a check computes (8, the
  post-CI floor check's anniversary sweep), five gaps in what the tests hold (4 to 7 and
  9), one in prose (10) and one in the record (11). Of its 50 faults the 18 controls were
  caught; of the 32 aimed, 27 passed every test meant for them (O1 to O7, T1 to T6, T10,
  T11, N1 to N6, U1, U5 to U7, B1, B2), N3 and N4 equivalent for the rule they test and B2
  nearly so. The builder's seven decisions stood.
- *How each was closed*, in three commits, all eleven findings accepted by the
  orchestrator, finding 8 as the review's first option (the sweep goes). The worktree,
  clean, was fast-forwarded to `d2714a3` (`git merge --ff-only`), M5's commits having landed
  as they were; the commits were built there and rebased as the branch moved, onto
  `93de93f` (LTC's C step, the harness tests' float spelling, the plan's M14 record),
  `b14b942` (Immediate's C-step rework, the plan's M16 review and *Decided at the first CI
  run*, the other modules' UTF-8 runner), `13907a2` (krlib's C2 at 1e-10), `ba5a69b`
  (Medical's C-step rework), `72412eb` (Pension's C step), `09fe59b` (Child's E-step
  rework) and `39d3dc3` (the other modules' fingerprint tolerance given as 1e-10), each
  without a conflict: none of the three touches a shared file and no tip touched CI's. Two
  rebases were made in a scratch worktree and the branch moved by `git reset --keep`, so
  that CI's files, identical on both sides, were never rewritten under a gate run. The
  hashes as rebased onto `39d3dc3`:

  | Finding | Commit |
  |---|---|
  | 1, 2, 3 and 8, the model: three refusals, the first year's References where a refusal reads them, the sweep gone, the new cell in the symbol map (2 files, +102 −59) | `807bbf0` |
  | 1 to 7 and 9, the tests; 10's sentences in the module; the runner's child on UTF-8; the parser's comments (1 file, +486 −67) | `3663e7b` |
  | 1, 2, 3, 8 and 10, the page and the `Projection` docstring's *Counts*; the doc stub of the new cell; the two decisions on the page; C2's tolerance in its test's docstring (4 files, +63 −31) | `9a9d5fd` |
  | 11, the record | this record, below |

  Two formulas move, `check_resid_floor_resid` (the sweep gone) and `ci_reduced_share`,
  which now reads the new `ci_reduced_share_at(u)`, S's closed form on the policy clock;
  `proj_len()` refuses more. No committed number moves: `gen_sec_points.py CI_KR_SEC --check`
  ("the generated files are current") and `gen_sec_fingerprint.py CI_KR_SEC --check`
  ("reproduces its fingerprint") are clean on the final tree, and every committed point
  projects with every check True (`m5r/sanity_points.py`).
  - *Finding 1* (`807bbf0`, `3663e7b`), **closed in part, as the orchestrator decided**
    (*Decided*, 1, below). The fix as written, a balance carried past
    the draw held to `pol_loan_util() × cv_pp(12 pol_loan_year())` accrued at `i_loan_mth()`
    to the month-end it is carried at, plus a won, refuses a committed row: point 20, the K14
    row (S point 7 at 300, `source_refs` "i_loan 0.06"), whose balance §6.3 records as
    carried at a 6% history where its `i_loan` column, the rate today, is 4% (the note on
    `loan_pp_init`: "carried at a 6 % history, point 7's balance entering month 240 is 1.165
    times S's at 4 %"). Its balance, ₩25,537,173.01, is S's draw under the 0.8 cap,
    ₩11,972,823.22, accrued at 6% for 156 months; the elected share of the value at 144,
    ₩14,966,029.03, accrued at 4% is ₩24,919,538.45, so the bound refused it by ₩617,634.56
    ("point_id 20: loan_pp_init, 25537173.01, is more than the draw at policy month-end 144
    could have lent, ... 24919538.45"); at 6% the most is ₩31,921,466.26. The loan rate is
    not fixed at issue, so no bound at the point's own rate holds every history, and keeping
    the K14 row inside it would move committed numbers, which the rework may not. So the
    model holds the part every history of the rate allows: `proj_len()`, in a stretch of
    its own after the loan's cap, refuses a balance above a won carried past a draw that
    lent nothing, `cv_pp(12 pol_loan_year())` not above 0: "point_id 10: loan_pp_init,
    1000000.00, is carried from the draw at policy month-end 12, which lent nothing, the
    payable value there being 0". It reads the value at the draw only on a loan point valued
    past it. `NOT_ISSUED` refuses the anchor at 13 drawing half its room at year 1 with
    ₩1,000,000 and with the float above a won; the new edges test reads it at a won (839
    months) and the anchor at 211 drawing at year 2, `cv_pp(24)` above 0, with ₩1,000,000
    (641 months), each with every check True. The review's two rows on point 14's most, a
    won past it refused and at it projecting, are not added, the bound they hold not made.
    Rule 17's docstring, `loan_pp_init`'s, `proj_len()`'s and the page's interface table and
    defects paragraph say what is held, and the page why the most is not.
  - *Finding 2* (`807bbf0`, `3663e7b`). `proj_len()` refuses, after the 납입기간 past cover, a
    CI cover that does not end before cover does, `ci_cover_end() >= end_mth()`: "point_id
    1: CI cover, to ci_cover_end_age, 100, does not end before cover does, at the mortality
    table's terminal age for the point's sex, 99: the accelerations of cover's last month
    would enter the post-CI count past the frame". The cohort bound's branch at `y >=
    omega_age()` goes, its loop running inside CI cover alone, where its message's cause is
    the one met. `test_a_ci_cover_that_does_not_end_before_cover_is_refused` reads the male
    table at 1 from 99 (the anchor refused at its post-CI factor of 3 and at 0.5) and from
    100 (732 months, CI cover ending at 720, every check True), and there
    `ci_cover_end_age` at 101, its domain's edge, refused, naming 100. Every committed point
    carries no life out of its frame (`m5r/frame_end.py`: the count out of the last month,
    and the pre-CI and post-CI counts at `proj_len()`, 0.0 on all 20).
  - *Finding 3* (`807bbf0`, `3663e7b`). `proj_len()` refuses, last, a carried cohort at a
    label `CI_KR_S` forms none at, by S's reduced share of the claim month, now a closed form
    on the policy clock of its own, `ci_reduced_share_at(u)` (S's formula, which
    `ci_reduced_share(t)` reads in cover): a full cohort where it is 1 ("carries a full
    cohort paid at policy month-end 5, where CI_KR_S pays every claim of the month at the
    reduced first-year rate") and a 감액 cohort where it is 0 ("carries a 감액 cohort paid at
    policy month-end 1, where CI_KR_S's reduced share of the month's claims is 0").
    `EMPTY_COHORTS` refuses a full cohort at 5 on the `all` point at 98, 감액 cohorts at 1 and
    at 2 on the anchor at 13, inside the wait, and at a `first_year_factor` of 1 the anchor's
    committed 감액 cohorts, the first at 3; every committed cohort is read. *A consequence the
    review did not name*: the refusal reads the first year's References at a carried
    cohort's claim month, so a point carrying a cohort paid in its first policy year reads
    them too, and `proj_len()` holds them to their domains there as on a point in its first
    year (without it, `first_year_factor` at 1.5 on the anchor at 13 was refused by the
    cohort's message, the domain's cause unnamed, and the domain test failed on it). The
    domain test reads them on those points (`_first_year_cohorts`); at the accepted edges, a
    factor of 1 and a breast share of 0, the committed points carrying 감액 cohorts, 10 to
    17 and 20, are refused by the first of them, as finding 3 has it: a model-wide factor of
    1, or a breast share of 0, no longer projects the in-force book carrying 감액 claims
    (*Decided*, 2, below). The symbol map names the new cell.
  - *Finding 4* (`3663e7b`). `REFUSAL_ORDER` holds 22 rows, one at each of the seventeen
    boundaries of `proj_len()`'s list as the rework leaves it (the review's fourteen, less
    the two that the CI cover's and the balance's stretches split, plus the four either side
    of them, and the empty cohort's after the cohort past CI cover), each refused by the
    earlier, and five spanning several: the E step's three the review named, and two of the
    review's own, which the new stretches now sit inside; a row may edit the assumption
    tables. The review's eight rows are each there:
    point 5 at 14 with a cover of 9,000,000; point 5 at 9,000,000 under `omega_age_max` 109;
    the loan point at 85 on 30 years drawing at year 30; at 107 on 전기납 under a cap of 1.5;
    its twin under a cap and a factor of 1.5; point 2's twin under a factor and
    `breast_share_f` of 1.5; under `breast_share_f` 1.5 and `lapse_ll_first` 2; and the
    anchor's twin under `lapse_ll_first` 2 and `lapse_ci_factor` 126. The new boundaries:
    the anchor at 85 on 30 years on the table from 99 (the 납입기간 before the CI cover); the
    loan point at 88 on 전기납 on it (the CI cover before its loan at 144); the anchor at 13
    drawing at year 1 with ₩1,000,000 under a cap of 1.5 (the cap before the balance); the
    loan point at 145 moved to year 1, under a factor of 1.5 (the balance before the first
    year's References, which its first-year cohorts read); and the anchor in its last month
    carrying a cohort at 800 and a 감액 at 1 (the cohort past CI cover first).
  - *Finding 5* (`3663e7b`). `MALFORMED` gains rule 17 at the loan point's draw month-end,
    144, with its balance, a share drawn in year 0 and a year drawn at a share of 0, each with
    a balance, refused; `NOT_ISSUED` a 납입기간 ending with cover (the anchor at 81 on 30 years,
    360 against 360) and a loan drawn at the end of cover (the loan point at 107 on 전기납 at
    year 4, 48 against 48), refused; `test_the_frames_last_bounds_are_held_at_their_edges`
    projects each a year before (from 80, 372 months; at year 3, 48 months), every check
    True, and reads the first year's References on the twin moved to 11 months (refused at a
    factor of 1.5) and not on the one at 12 (840 months); `UNREADABLE` the incidence and the
    lapse rate one float past 1.
  - *Finding 6* (`3663e7b`). `NAN_BOUNDS` gains the review's four rows, 19 in all:
    `resid_nom_total_pp` NaN on twin 1, `check_resid_floor_resid(211)`; `resid_floor_mult`
    NaN on twin 1, `check_resid_floor_resid(13)`; every formed nominal NaN on the loan point
    at 425, `claims(1, "DEATH_CI")`; the carried full cohorts' nominals alone NaN on the
    anchor at 13 (`_nan_of_full_cohort`), `resid_db_total_pp(65)`.
  - *Finding 7* (`3663e7b`). `test_each_residual_floor_is_a_tenth_of_its_checks_tolerance`,
    in WholeLife's form: on a model read for it, twin 1 counting 1,000 policies, each
    residual's formula replaced by one returning a Reference the test sets (by its own
    parameter, `t`, `u` or `d`), each check True at the tolerance `_tolerance` gives and
    False one float above it, on twin 1, twin 6 at the largest cover, 200,000,000, and the
    core's four points, each floor a tenth of it; the post-CI floor's on a row of a
    thousand lives.
  - *Finding 8* (`807bbf0`, `9a9d5fd`). The sweep goes: `check_resid_floor_resid` is the
    aggregate form alone, both limbs over the total. Its docstring says why (a cohort-wise
    sweep could compare only a maximum it took itself with its own operands) and that the
    aggregate form too holds by construction on every input `Data` accepts, up to the
    rounding of the cohorts' counts against the totals', catching an edit of the amounts
    paid, their maximum or their floor, and no input, as the carve-out's does;
    `check_resid_floor`'s says "summed over the cohorts on the books"; the page's departures
    table drops it from `resid_db_pp`'s row and gives it a row of its own. *For the plan*
    (§6.3, which this rework does not edit): the list of checks that "hold by construction
    on every accepted input ... so they catch a formula edit and no input",
    `check_cv_carve_out`, `check_accel_complement` and `check_loan_roll_fwd`, gains
    `CI_KR_SEC`'s `check_resid_floor` in its aggregate form (S's, whose sweep reads the
    `resid_db_pp` the claims pay from, is not one); *Record — M5*'s *Carried into the C
    step* drops "and the floor check's at anniversaries" from the loops over the cohorts,
    leaving the payable residual's three cases and the post-CI deaths' under the loan; and
    the note's lists of S's cells, *Clock tests* ("`check_resid_floor_resid`'s anniversary
    `t % 12 == 0`") and *Month-end reads* ("`check_resid_floor_resid`'s two"), stay S's, E
    reading one month-end there now, `pol_val_pp(d + 1)`.
  - *Finding 9* (`3663e7b`). `MENU_AND_EDGES` gains the loan point's future row moved to new
    business at 54 on a 세납 term to 55, one year: 684 months, every check True, the lapse at
    `lapse_ll_target` in months 0 and 11; `VARIANTS` gains 26, S point 1 at 54 on 55세납, its
    T2 rows at 1, 11, 12 and 13 and its T3 row at 1 (the grid 453 rows, 415 splices and 38
    futures). The domain test compares the twin with S by `_compare` at every value
    accepted, every cell of S's but the splice's exemptions, through the label-and-flag map,
    and every report, to 1e-9 relative: by default each Reference's first accepted edge, on
    the full grid every value, a factor of 1 among them, where S's 감액 split is 0.
  - *Finding 10* (`3663e7b`, `9a9d5fd`). The page's *Tests* says what the tests now hold
    (the order at each boundary, the thresholds of the rules, the tables and the frame's
    last bounds at their edges, the NaN of each limb alone, each check's own tolerance, the
    domains compared cell by cell, seventeen variants); the module docstring's T5 names the
    refusals and the edges in place of "each value just past a bound"; the comment above
    `SCALED_RESIDUALS` says the post-CI floor's residual is 0 on the committed points, a
    property of them, its scaling held by the new test; the `Projection` docstring's
    *Counts* gives the frame's empty end its cause, CI cover ending a year or more before
    cover, `proj_len()` refusing a point where it does not, not the guard alone; the cohort
    bound's message is now true where it is read, its loop inside CI cover.
  - *Finding 11*, this record, the corrections below.
- *The rules test.* `proj_len()` now reads two things before the month-end a row carries:
  `ci_reduced_share_at` at a carried cohort's claim month (a closed form of the pricing
  basis, beside `READ_BEFORE_BASE`'s) and the value at the loan's draw month-end, `cv_pp`
  and the four cells it is built from, on the loan points valued past it (14, 15 and 20,
  `READ_AT_DRAW`); each is allowed by name and month, a scan of every committed row finding
  no other (`m5r/scan_committed.py`).
- *The first CI run's two rules* (the coordinator's messages; §4, *Decided at the first CI
  run*, in `c090341`). No test of the module rests on how pandas' parser reads a float: the
  edges test writes the waiver rate two floats below 1, which both parsers read exactly, and
  asserts it read as written; the caps' cases write 1.25's neighbours, each read exactly by
  both. Two comments stated 3.0.5's misreads as the parser's; each now names the version.
  The floors sized from an ulp's parting stay upper bounds. And `_run_sec`, the one child
  the module reads, runs with `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`, its
  docstring saying why, as the coordinator committed to the other modules (`3663e7b`).
- *Corrections to the record* (`records/M5.md`, the plan's *Record — M5*), which this
  rework does not edit:
  - *Departures* 21, *The order of refusals*: "`proj_len()`'s, nine rows each breaking two
    in turn" held six of its fourteen boundaries directly, and three rows spanned several
    (the issue age to the terminal age, the 납입기간 to the loan's cap, the cap to the post-CI
    surrender), none of the boundaries between them held; it now reads 22 rows, one at each
    of seventeen boundaries and five spanning.
  - *Departures* 21, *Thresholds one float past*: "each of `Data`'s ranges" holds for the
    model point table's and the companion's, not the assumption tables' (the incidence and
    the lapse rate were refused at 1.5 alone), nor rule 17's edges, nor the frame's last
    bounds, the 납입기간's, the loan's and the first year's References' edge; each is now held
    at its edge and one float past it. Its "the first float below reading back as 1.0 under
    pandas' default parser" is 3.0.5's parser; 3.1.2's reads it exactly.
  - *Departures* 21, *Value-first caps and floors sent a NaN*: "every cap and floor of the
    model written value first and every residual's" were each reached by a NaN, not each
    alone: the post-CI floor residual's two limbs, a formed full cohort's floor under the
    loan in the post-CI deaths and a carried full cohort's floor in the benefit paid were
    reached only by a NaN that reached another limb or generator first; four rows now reach
    each alone, 19 in all.
  - *What exists now*: "It adds 18 cells" reads 19, `ci_reduced_share_at`; and departure
    17, "The domain tests compare the twin with S on the full grid", reads that they compare
    it cell by cell at every value accepted, by default at each Reference's first.
  - *Faults*, "74 ... 72 failed the test meant for them": the review's 27 that passed were
    in classes the step's faults did not reach: `proj_len()`'s inner boundaries (O1 to O7),
    the edges of rule 17 (T1 to T3) and of the frame's last bounds (T4 to T6), the
    assumption tables' ranges past 1 (T10, T11), the NaN of each limb and generator alone
    (N1, N2, N5, N6), the checks' own tolerances (U5 to U7) and two branches (B1, B2); and
    a check, the floor check's sweep, that could fail on no input (U1, N3, N4; finding 8).
- *What the rework adds*, counted on the final tree against `93de93f`: 968 tests where
  there were 930 (collected alike by default and on the full grid, the grid's five new
  cases running on the full grid alone); `REFUSAL_ORDER` 22 rows (9), `NOT_ISSUED` 22 (18),
  `MALFORMED` 118 (115), `UNREADABLE` 41 (39), `NAN_BOUNDS` 19 (15), `MENU_AND_EDGES` 19
  (18), `VARIANTS` 17 (16), the grid 453 rows (448), `EMPTY_COHORTS` 4 (new), and three new
  tests, the frame's last bounds at their edges, the CI cover past cover, and each check's
  own tolerance; the module 8,140 lines (7,721).

**The faults, re-run.** The review's tool restated on the rework's text
(`m5r/faults/refaults.py`): the base is `git archive` of the rework's krlib
(`m5r/faults/base`, built at `6a2618d`, the tests and model as they were before the symbol
map's row and the runner's encoding, which no fault's tests read), each fault in a copy of
its own (hard links but the edited file), its edit asserting the text it changes occurs
once, the module run on it with `-x`, `-m "not cython"` and `-k` the tests meant for it, each
child under `python -I`; results in `m5r/faults/results.jsonl`, logs in `m5r/faults/logs/`.
Every run went outside the slots, one at a time, under `prlimit --as=6000000000`, and B2's
full-grid case under a 1,950 MiB cap of its tree's resident memory too (226 MiB); a first
try of that case, its `-k` selecting nothing (pytest's exit 5, logged as caught), is not
counted.
- *Each of the 24 review faults that still have text to edit is caught, each by a test
  meant for it* (the review's edits, moved where the rework moved their text: the first
  year's marker, the floor check's two limbs, the reduced share's branch now in
  `ci_reduced_share_at`):
  - O1 to O7, the boundaries swapped, by `REFUSAL_ORDER`'s row at each: O1 "a cover below
    its bound and a terminal age past omega_age_max"; O2 "an issue age below its bound and
    a cover below its"; O3 "a CI cover past cover and a loan drawn past it" (the swap moves
    the loan's stretch before the 납입기간 and the CI cover both); O4 "a loan drawn past cover
    and a loan cap past 1"; O5 "a loan cap past 1 and a first-year factor past 1"; O6 "a
    first-year factor past 1 and a breast share past 1"; O7 "a breast share past 1 and a
    log-linear first rate past 1".
  - T1 to T3 by `MALFORMED`'s rule 17 rows, at the draw's month-end, a share drawn in year 0
    and a year drawn at a share of 0; T4 and T5 by `NOT_ISSUED`'s 납입기간 and loan ending with
    cover; T6 by the frame's last bounds' test, the twin at 11 not refused; T10 and T11 by
    `UNREADABLE`'s incidence and lapse rate one float past 1.
  - N1, N2, N5 and N6 by `NAN_BOUNDS`' four rows, each its own.
  - U5, U6 and U7 by the tolerance test.
  - B1 by the menu test's one-year 세납 term, its curve's slope dividing by 0; B2 by
    `EMPTY_COHORTS`' factor-of-1 case in the default run, the anchor's 감액 cohort at 3 no
    longer refused; and on the full grid by the domain test's case at a factor of 1,
    "first_year_factor at 1", whose committed points carrying a 감액 cohort are no longer
    refused (5 s, 226 MiB, outside the slots under a cap of 1,950 MiB,
    `m5r/capped_run.py`), and past that refusal by its comparison of the twin with S cell by
    cell, 30 values apart, `ci_reduced_share` in months 2 to 11 and `pols_ci_in`'s split
    (`m5r/b2cmp/b2_compare.py` on B2's tree, 211 MiB).
- *N3, N4 and U1 have no text to edit*: each was an edit of the anniversary sweep, which
  finding 8 removed. N3 and N4 were equivalent mutants for the NaN rule while the sweep
  stood; with it gone no value-first cap is left there to write bound first. B2 is no
  longer near an equivalent: the branch is told from its absence by a refusal in the
  default run, and on the full grid by the 감액 split.
- *The rework's own code*, twelve faults more, each caught by a test meant for it: the
  new boundaries swapped (W1, the CI cover before the 납입기간; W2, the loan past cover before
  the CI cover; W3, the balance before the cap; W4, the first year's References before the
  balance; W5, the empty cohort before the cohort past CI cover), each by its
  `REFUSAL_ORDER` row; the CI cover's `>=` as `>` (W6, the CI cover's test); the balance's
  won as `<` (W7, the edges test's balance of a won) and as two won (W8, `NOT_ISSUED`'s
  float above a won); the full and the 감액 cohort's refusals dropped (W9, W10,
  `EMPTY_COHORTS`); the share read at the cohort's label, a month late (W12,
  `EMPTY_COHORTS`, the `all` point's 감액 cohort at 12 refused first); and the first year's
  References not held on a point carrying a first-year cohort (W11, the domain test's
  refused cases, "first_year_factor at the float below 0": the anchor at 13 projects).
- 37 runs, 3.6 to 27.5 s each, about 7 minutes in all, every one caught; W11 and B2's
  full-grid case, first queued for a slot each, were run on the cases they fail, which read
  no S model, when the queue ran fourteen deep.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, pandas 3.0.5, each
figure from `scratchpad/bin/timed_cpu.py` (elapsed, the children's CPU, their peak RSS, the
1-minute load at start and end), every heavy run through `heavy.sh`, one of mine at a time,
five to eight other agents' runs beside them, each big run after `free -g` showed 9 GB and
no other agent's conventions run was active (`m5r/gate_chain3.sh`, its steps in
`m5r/gate/steps.log`, its logs beside it).
- The module by default, `-m "not cython"`, both slots, on `b7b09e6` (the final tree but
  the symbol map's row and the runner's encoding): 1 failed, 453 passed, 514 skipped in
  1,450.0 s, 988.5 s of CPU, peak 4,277 MiB, load 7.00 to 5.28. The one failure was the
  docstrings test, the symbol map not naming `ci_reduced_share_at`, fixed in `807bbf0`; it
  passes on the final tree in the full grid's second part, below, which runs every case the
  default run does. Its CPU is 64 s above the E step's 924.7 s, the domain cases'
  comparisons cell by cell the most of it ("lapse_post_paidup at 0" 50.1 s,
  "lapse_ll_target at 1" 37.2 s, "lapse_ll_first at 1" 32.3 s, "first_year_factor at 0"
  19.6 s, each comparing every cell of S's loan point or of point 6): the recorded
  departure from KR6 grows by about a minute of CPU.
- The full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts, both slots
  each, on CI's files as `c1ab3f7` holds them, the final tree but the prose commit's last
  two changes (the first part began on `6068a5d`, on `ba5a69b`, and ran through the move
  to `72412eb`, which rewrote no file of CI's; the second on `c1ab3f7`, on `09fe59b`):
  - the splice class, `-k TestTheSplice`: 461 passed, 507 deselected in 6,500.3 s, 4,443.9
    s of CPU, peak 1,918 MiB, load 3.78 to 6.63. The every-state test took 2,859.0 s of it,
    where the review's run took 580.1 s: `proj_len()` now reads the value at the loan's draw
    on a loan point valued past it, a cold pricing chain from the draw's policy year, 256 to
    323 ms a row against 6 to 47 ms for every other committed row (`m5r/time_projlen.py`),
    and the every-state test asks `proj_len()` alone of 2,839 such rows on the full grid,
    of its 6,451, fourteen loan points restated at every anniversary
    (`m5r/count_loan_rows.py`); a projection computes most of
    that chain anyway, the value being read from the valuation month-end on. The part's CPU
    is 1,246.6 s above the review's 3,197.3 s, the every-state test the most of it and
    variant 26's five rows the rest.
  - the rest, `-k "not TestTheSplice"`: 507 passed, 461 deselected in 1,478.0 s, 1,475.5 s
    of CPU, peak 5,382 MiB, load 3.78 to 2.11; the page's columns test 122.0 s, T4's scaling
    on the full grid 86.9 s, T6's fixture 65.6 s.
  - Together 968 passed, every case of the module, 5,919.4 s of CPU in two processes against
    the review's 4,661.4 s: about 99 minutes of CPU where the E step's single run took 67,
    still inside the `sec_kr` job's 150 (*Decided* 2), by a narrower margin.
- The conventions' CI cases, `test_model_conventions_kr.py -k CI_KR`, both slots, on
  `c1ab3f7`: 66 passed, 2 skipped (no notes-orientation companion cells), 617 deselected in
  297.4 s, 295.4 s of CPU, peak 6,546 MiB, load 2.11 to 4.27; T1 on the nine twins cell by
  cell 135.2 s, `CI_KR_S`'s every point 62.8 s, the SEC frames 54.0 s.
- The compiled conventions, `test_compiled_conventions_kr.py`, one slot, on `c1ab3f7`:
  113 passed in 2,017.7 s, 1,997.2 s of CPU, peak
  4,677 MiB, load 4.35 to 3.08, the products at stage C each built (Cancer's 244.3 s the
  longest); CI, at stage E, is among none of its compiled cases.
- On `c1ab3f7` (the final tree but the prose commit's last two changes, the decisions'
  sentences on the page and C2's tolerance in a test's docstring, which no check reads):
  `gen_sec_points.py CI_KR_SEC --check` current, 69.4 s, 50.6 s of CPU, 2,210 MiB;
  `gen_sec_fingerprint.py CI_KR_SEC --check` reproduces, 84.5 s, 59.0 s of CPU, 2,530 MiB;
  `check_sec_harness.py` exit 0. On the final tree, `9a9d5fd`: `doccheck.py` 625 pages, 0
  warnings or errors, 269.1 s, 265.5 s of CPU, 1,815 MiB; `gen_scaffolding.py
  lifelib/libraries/krlib --dry-run` 0 files (1 before the prose commit's doc stub);
  `md_lint.py lifelib/libraries/krlib` 0; and the module's tests that read the page, the
  docstrings or the fingerprint (`-k "page or docstrings or fingerprint"`), one slot: 4
  passed, 1 skipped (the page's full-grid case), in 62.4 s, 62.3 s of CPU, peak 2,997 MiB.
  The names search (`bin/names_search.py`) on the
  product's six CSVs: 84 terms of `sources.md`, no hits; the rework changes no CSV.
- krlib's whole suite not run: the rework changes no shared file.

**Decided** by the orchestrator during the rework, each as the builder recommended:
1. *Finding 1's bound by the draw's most: option (a).* The part every history of the loan
   rate allows, a draw that lent nothing carrying no balance; the review's two rows on point
   14's most not added; and the page says why the most is not held, the loan rate not fixed
   at issue and no ceiling of it sourced (`9a9d5fd`). As written, the bound refused the
   committed K14 row, point 20, whose balance ran at a 6% history where its `i_loan` is 4%
   today, the state §6.3 records K14 for, and holding it would have moved committed
   numbers; the options not taken were (b) a Reference bounding the rate's history, as
   jplib's `i_loan_max` holds the 約款's 年8% for WholeLife's APL, which wants a sourced
   ceiling of the 보험계약대출이율, the product's basis setting it at the 예정이율 plus 1.5% with
   none published for a CI product, and (c) the bound at the point's own rate with the K14
   row's history rewritten at 4%, which moves committed numbers and drops the K14 case.
   WholeLife's C-step rework takes the same form.
2. *The first year's References held on a point carrying a first-year cohort: it stands.*
   Finding 3's refusal reads them there, so the rework holds them to their domains there
   too; at a `first_year_factor` of 1, or a breast share of 0, every in-force point
   carrying a 감액 cohort is refused, `CI_KR_S` forming none at those values, and the page
   says so (`9a9d5fd`). The alternative, judging carried cohorts by the contract's terms
   alone (the scope, the wait, the first year), would have left a 감액 cohort under a factor
   of 1 accepted.
3. *From WholeLife's C-step review*: `test_the_phase_1_fingerprint_is_reproduced`'s
   docstring gives C2's tolerance as 1e-10, krlib's since `13907a2` (`9a9d5fd`).
