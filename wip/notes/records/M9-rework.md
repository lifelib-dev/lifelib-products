**Review and rework.**
- *The review* (`reviews/M9.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk`, `4a1f0cf` (the copy), `37b0049` (the E step) and
  `a69674f` (the fingerprint), and the plan's record of them as `2272cd0` gives it (§6.4,
  *Record — M9* with its *Decided* list, and §4's *Settled by Medical's E step*), against
  the brief, the prompt, the plan (§0, §1, §2, §4, §5, §6.4 with its note, *Decided* list
  and *Measurements*, §6.1's *Review and rework*), the analyst's notes, JPLIB-SEC-PLAN.md
  §4 whole with its §6.6 and *Record — M9*'s *Review and rework*, and CLAUDE.md's two
  rules, and injected 28 faults into copies of its own.
  - It re-derived every committed column from S's reports bit for bit, restated 60 rows
    of its own at months, on variants and under References the grid does not hold (a
    144-month frame and the shipped trends on a re-based S among them), 215,814 values,
    the worst 1.5e-14 relative, held the ten twins to S at rtol 0 and atol 0 in all 46,810
    values S caches, and re-ran the gate, with the record's counts. No number is wrong.
  - Its eight findings: one defect in what the model refuses (1), four gaps in what the
    tests hold (2 to 5), two in prose (6, 7) and one in the plan (8). Of its 28 faults, 16
    were caught, every one by the default run and a test meant for it, and 12, R01 to R03,
    R05, R16, R17 to R22 and R29, passed the default run, the full grid and the
    conventions' Medical cases alike, under findings 2 to 5. The builder's five decisions
    stand; decision 4, as §4 states it, takes finding 2's sharper bound.
- *How each was closed*, in three commits on `c3ebc9a`, the branch's tip, the hashes as
  rebased. M9's commits had landed by fast-forward, so the worktree, clean at `a69674f`,
  was fast-forwarded to `d9f4c69` (the plan's records, Immediate's review rework, §4's
  *Decided at the review of M15*, and the plan's finding 8 closed with §4's ledger rule
  restated), and, the rework then uncommitted in its working tree, to `0418ed4`
  (WholeLife's E step, `ecabaf1` to `3cf1ea3`, T1's release, `4f224e9`, and K21's note).
  The commits were built there, `70dd6dd`, `5ed5608` and `4d22ed3`, and rebased as the
  coordinator asked, onto `86ca469` (VA's E step, `2400e09` to `c74f671`, and its record),
  as `b9fba72`, `b7a5639` and `0db5dfe`, and onto `c3ebc9a` (Term's C step, `df94277`, and
  its record), each without a conflict: no tip touches a file the rework touches, so every
  shared file keeps both sides as the tip has them, and the rework's files are byte for
  byte as built. The tip's §4 rules met: *Decided at the review of M1* (no column of
  Medical's read with `int()` is accepted unless whole, rules 4 and 8, unchanged);
  *Settled by Medical's E step* as `d9f4c69` restates it (finding 2 below); and *Decided
  at the review of M15* (the floors below). No formula of `Projection` moves, and no
  committed number: `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` are
  clean on the final tree.

  | Finding | Commit |
  |---|---|
  | 1, a band mix or a 무사고 share a point without the rider cannot hold | `9a12722` |
  | 2 to 5, the tests, and §4's floor | `63614b3` |
  | 6 and 7, prose | `09acb0b` |
  | 8, the plan's | `d9f4c69`, the orchestrator's |

  - *Finding 1* (`9a12722`). Without the rider a point's rated 비급여 claim is 0 in every
    year, so from the second policy year `Medical_KR_S` holds every contract in 1단계,
    bands 2 to 5 at exactly 0 and band 1 at the claim-shape shares' sum, 1 on the shipped
    table, and, with the 무사고 할인, the 무사고 share from the third year at band 1's
    square. `Data` held the rider's base and the rated claim at 0 there (rules 16 and 19)
    but not the mix: row 22 with the discount and a year-2 mix of 0.5, 0.5, 0, 0, 0 was
    read, and its renewal at `t = 0` priced year 3 at ₩5,023.89 against S's ₩4,759.48,
    every check True. Rule 17 now refuses, on a point in force without the rider past its
    first policy year, a share of bands 2 to 5 other than 0 ("band_share_2_init to
    band_share_5_init must be 0 on a point without the rider past its first policy year,
    whose rated claim is 0, every contract at 1단계"), the sum then holding band 1 to 1
    within `band_share_tol`; and rule 18, on such a point holding the discount from the
    third year, a 무사고 share off band 1's square by more than `band_share_tol`. Each is
    the last refusal of its rule. The review offered the other way too, `noclaim_on` 1
    refused without the rider; the rules were taken instead, since S reaches that
    combination and `Data` holds what S holds in every state it reaches (JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M13*), where refusing it would decide a term of the
    contract nothing in the analysis decides. The square is held within the tolerance, not
    exactly: each band-1 share comes back from the CSV within an ulp, and a band 1 off 1 by
    half the tolerance has a square, 0.9999999999989999, that no text pandas' default
    parser reads back exactly. `MALFORMED` gains the review's mix, a 5단계 share one float
    above 0, a 무사고 share of 0.5 off the square and one off it by twice the tolerance
    (row 22 moved to 36, its third year's anniversary, with the discount), and five rows
    holding the two refusals in their order: after the sum and the first-year mix in rule
    17, before rule 18's first, after rule 18's 0 without the discount (two rows, the two
    unable to meet on one), and before rule 19. The edges test reads row 22 at 36 with the
    discount and a 무사고 share off the square by half the tolerance, every check True, its
    renewal at `t = 0` pricing year 4's at 1.0, band 1's square. The every-state test
    reads a fourth set of inputs, S as shipped with point 5, its one point without the
    rider, holding the discount, restated at its own months: no state refused, bands 2 to
    5 exactly 0 and band 1 exactly 1 from month 13, the 무사고 share 1 from month 25, and
    the 무사고 share and the year under way's office premium the only states apart from the
    shipped set's. `Data`'s docstring and `model-sec.md`'s interface table and rules say so.
  - *Finding 2* (`63614b3`). On a point valued on an anniversary, `policy_year_init()` is
    the year just ended and `entry_year()` the year renewing at `t = 0`; the rules test
    bounded every year-keyed cell at `max(1, policy_year_init())`, so the year just ended
    was open to all of them. Now (`LEDGER`, `_first_years`) the ledger's own cells, the two
    bases, the band mix and the rated claim, are bounded there, and every other year-keyed
    cell at `entry_year()`, as §4 restates the rule in `d9f4c69`; the comparisons with S
    skip what the rules forbid (`_ledger_map`), so that no comparison leaves the year just
    ended in a row's caches. On the committed rows a fresh model reads before
    `entry_year()` the ledger's cells alone, at the year just ended of the eight valued on
    an anniversary (`m9r/years_read.py`): both bases and the rated claim on each, and the
    band mix on the six whose renewal at `t = 0` prices a 무사고 share from band 1 (not row
    12, renewing into year 2, nor row 22, without the discount). A new test,
    `test_a_point_valued_on_an_anniversary_prices_from_the_year_it_renews`, reads those
    eight afresh: `result_prem()` opens at `entry_year()`, every check True, and no cell
    outside `LEDGER`, no check's residual among them, holds an earlier year, while both
    bases hold the year just ended. The NaN-residual test gives each check over policy
    years a residual NaN in the year before its range alone (`NAN_OUTSIDE`,
    `_nan_before_the_first_year`), and each is True on all 30 committed points, the eight
    anniversaries holding the NaN in the year just ended: the docstring's sentence now
    names what it holds.
  - *Finding 3* (`63614b3`). `NAN_MAXES` gains the corridor's two terms on the anchor
    valued at 60, row 16: each unit's base NaN in year 6, `entry_year()`, and the point's
    own re-rated inside the corridor in every other year, `check_renewal_corridor_resid(6)`
    NaN and the check False. The anniversary test asks besides that the corridor's
    residual at `entry_year()` read `prem_ge_base` and `prem_np_base` at the year just
    ended, as modelx's dependency graph records it. `NAN_MAXES` holds 19 cases: 16 of the
    residuals' 18 `max` terms on the anchor's twin, the band shares' and the claim shape's
    reached through their sums, `reld_one`'s floor, and the corridor's two again at the
    renewal at `t = 0`.
  - *Finding 4* (`63614b3`). Each of `Data`'s ranges the review found held far off is
    refused one float past its edge, every value read back exactly by pandas' default
    parser (`math.nextafter`): in `MALFORMED` the annual limit past ₩50,000,000 and the
    per-visit cap past ₩200,000, the clinic share and the utilisation multiplier below 0,
    the suspension rate past 1 and below 0, each of the five band shares below 0 and past
    1, the 무사고 share past band 1's (0.7290120000000001) and below 0, and the rated claim
    below 0; in `UNREADABLE` the admission rate, a claim amount and a shape share below 0,
    a severity probability and a shape share past 1, and a severity cost and a severity
    probability below 0. Each value held far off became the float past, but the severity
    cost of −1, kept for its comment (§6.4: +32.6% on point 1) beside the new case; the
    suspension rate below 0, the four band shares but band 3 below 0 and but band 1 past
    1, and the probability below 0 are cases new. Each edge stays read: the shipped
    ceilings, the edges test's mixes, shares and rates, and `TABLE_EDGES`.
  - *Finding 5* (`63614b3`). `NOT_ISSUED` gains four rows, each breaking two of
    `proj_len()`'s stretches either side of a boundary and named by the first: an issue
    age of 66 under a renewal decline not a number (the References not finite, then the
    issue age); an issue age of 66 under two and a half cycles (the issue age, then the
    frame's References); two and a half cycles on point 26 under `max_cover_age` 72, past
    its cover too (the frame's, then past cover); and point 26 past its cover under a
    renewal decline of 1.5 (past cover, then the domains).
  - *§4's money-residual floor* (*Decided at the review of M15*). The splice compared all
    ten residuals at the harness's 1e-9, above the 1e-10 to which `check_annual_limits`,
    `check_indemnity` and `check_oop_ceiling`, three of the four in money, hold theirs: the
    floor compared nothing their bools do not. Each residual is now compared, with S and in
    T4, at one tenth of its check's tolerance (`RESIDUAL_FLOORS`, `_residual_floor`):
    1e-11 for the seven checks at `roll_fwd_tol`, the roll-forward's times
    `max(policy_count(), 1)` as its check scales, 1e-7 for `check_net_cf` at `cash_tol`,
    and 1e-10 for `check_claim_shape` at `shape_tol`. §4 binds the money residuals; the
    module takes the rule for all ten, since every check holds its residual to a tolerance
    the old floor sat above or at, and the measured partings allow it. The largest parting
    the full grid measures (`m9r/partings_plugin.py` over every comparison with S under
    `KRLIB_SEC_FULL=1`, 957 tests, and `m9r/t4_partings.py` over T4's count against 2.5
    times it on every committed point) is the roll-forward's, 3.5e-18 against S (point 4
    restated at 1) and 6.2e-16 in T4 (point 9), each over a thousand times inside its
    floor; the other nine, the four in money among them, are S's to the bit wherever
    compared. The comment above `RESIDUALS` states the floors, the checks' tolerances and
    the partings, and `test_each_residual_floor_sits_inside_its_checks_tolerance` pins the
    floors to the shipped tolerances. A residual 5e-11 off inside its check's tolerance
    (O10 below) passes the pre-rework module's default run whole, 491 passed and 466
    skipped, and fails every core splice at the new floor.
  - *Finding 6* (`09acb0b`). `model-sec.md`'s *Two clocks*: "every cell the two models
    share agrees at every argument `Medical_KR_S` evaluates in projecting them, but ...",
    as Term's page and the `Projection` docstring read.
  - *Finding 7* (`09acb0b`). `premium_mth_pp`'s docstring: on a point in force the
    recursion runs from the bases of the year in force, and a year under way pays the
    office premium the point carries, "so this column, and `np_share`, are read by a point
    not yet in force alone".
  - *Finding 8*, the plan's, was closed by the orchestrator in `d9f4c69`, with §4's ledger
    rule restated as finding 2's fix gives it, which `63614b3` implements.
  - The module's docstring and `model-sec.md`'s *Tests* name the new holds.
- *Corrections to the record* (`records/M9.md`, the plan's *Record — M9*), which this
  rework does not edit:
  - *What exists now*, the test module: "5,378 lines before the fingerprint, 957 tests"
    reads 5,720 lines before the fingerprint and 7,490 with it, 985 tests; "133
    malformed rows, 18 of them holding the rules' order" reads 151 and 23; "18 points the
    contract or the frame's References do not issue" reads 22, four holding `proj_len()`'s
    order; "67 unreadable tables" reads 69; "17 value-first `max` terms each holding a NaN"
    reads 19 cases, 16 of the residuals' 18 `max` terms, `reld_one`'s floor and the
    corridor's two again at the renewal at `t = 0` (the review's count of the 17); "every
    state S reaches on the shipped, the spliced and the moved inputs" gains "and with the
    무사고 할인 on the point without the rider"; and the anniversary test and the floors'
    test are among them.
  - `Data`'s rules 17 and 18 gain the parts above (finding 1); the rule count stays 20.
  - *The rest*: "the rules test holds that no year-keyed cell is read before `max(1,
    policy_year_init())`" reads "before `entry_year()`, but the ledger's own cells, the
    bases, the band mix and the rated claim, before `max(1, policy_year_init())`, the year
    just ended on an anniversary" (finding 2; §4 as `d9f4c69` restates it).
  - *The rest*: "*Settled by Immediate's E step*'s money floor has no reader here ... the
    splice holds every residual at 1e-9" reads "each residual is compared at one tenth of
    its check's tolerance, §4's *Decided at the review of M15* taken for all ten, the
    largest parting 3.5e-18 (the roll-forward's), the four money residuals S's to the bit".
  - *Decisions asked of the orchestrator*, 4: decided as §4 restates it in `d9f4c69`.
- *The rework's faults*, 23, each injected into a copy of its own of the final tree, `git
  archive 09acb0b` (`m9r/faults/drive.py`, hard links but for the file it edits, which is
  unlinked and written afresh, the copy restored after each), never into the worktree,
  and run against the tests meant to catch it by `-k` on the default selection, without
  `-x`, so that every such test failing is listed. All 23 were caught by those tests, the
  same tests failing as on the trees before each rebase, `0db5dfe` and `4d22ed3`, and on
  `0ec6e8f`, the tests before their prose was tidied; the times are the final tree's, at
  loads of 5 to 6:
  - *The review's twelve, re-run as it wrote them*:
    - R01, the corridor's renewal at `t = 0` on an anniversary unmeasured (`y <=
      entry_year()`): `NAN_MAXES`' two corridor cases at year 6 ("loses a NaN:
      check_renewal_corridor_resid(6,) = 0.0") and the anniversary test, 8 s;
    - R02, `check_annual_limits` from `max(1, policy_year_init())`: the rules test (core:
      "years read before the first the row reads", `point1-d12` first), the NaN-residual
      test's year before the range, and the anniversary test, 22 s;
    - R03, the same for `check_band_shares`: the same three, 20 s;
    - R05, `result_prem` from `max(1, policy_year_init())`: the rules test and the
      anniversary test, row 12's report opening at year 1, the year just ended, 9 s;
    - R16, the issue age refused after the frame's References: `NOT_ISSUED`'s issue age of
      66 under two and a half cycles, named by the cycles, 12 s;
    - R17, the band shares accepted 1e-12 past 0 and 1: `MALFORMED`'s ten one-float band
      cases, 11 s;
    - R18, the 무사고 share accepted 1e-9 past band 1's: its float past band 1's, 11 s;
    - R19, the ceilings accepted half a won past: the annual limit's and the per-visit
      cap's floats past, 13 s;
    - R20, a rated claim accepted 1e-9 below 0: its float below 0, 13 s;
    - R21, a utilisation multiplier accepted 1e-12 below 0: its float below 0, 11 s;
    - R22, a claim-shape amount accepted 1e-9 below 0: `UNREADABLE`'s float below 0,
      23 s;
    - R29, the past-cover refusal after the domains: `NOT_ISSUED`'s point 26 past its
      cover under a decline of 1.5, named by the decline, 16 s.
  - *The rework's own eleven*:
    - O01, rule 17's rider check on band 2 alone: `MALFORMED`'s 5단계 share one float
      above 0, 17 s;
    - O02, rule 17's rider check from the third year: the review's mix at 24 and two of
      the order rows, 13 s;
    - O03, rule 18's square held exactly: the edges test, row 22 refused, 11 s;
    - O04, rule 18's square held to 1e-9: the share off it by twice the tolerance, 12 s;
    - O05, rule 18's square from the first year, the discount elected: the every-state
      test, S point 5's year-2 states refused, 26 s;
    - O06, rule 17's rider check made before its first-year check: the order row of the
      two, named by the rider's, 13 s;
    - O07, `check_relativity_neutral` from `max(1, policy_year_init())`: the rules test,
      the NaN-residual test and the anniversary test, 24 s;
    - O08, `check_oop_ceiling` from policy year 1: the same three, 25 s;
    - O09, the corridor measuring the year in force against the year before it, which
      moves no number: the rules test, `prem_ge_base` read a year before the ledger on
      the mid-year rows, 13 s;
    - O10, the band shares' residual 5e-11 off, inside its check's 1e-10: every core
      splice, 23, at the floor of 1e-11, 15 s; on the pre-rework tree, `0418ed4`, the
      module's default run passes it whole;
    - O11, the issue age refused before the References not finite: `NOT_ISSUED`'s issue
      age of 66 under a renewal decline not a number, 15 s.
- *The gate on `09acb0b`*, the rebased final tree, on the shared 4-CPU Linux machine,
  Python 3.13, each run alone of this agent's, other agents' runs beside them, loads 3 to
  8, `free -g` checked first, the full grid and the suite through the slots of
  `scratchpad/bin/heavy.sh` (`scratchpad/bin/timed.py`, and `timed_cpu.py`, which adds the
  run's CPU time; logs in `m9r/gate3/`, and the same runs on `0db5dfe` and `4d22ed3`,
  before the rebases, in `m9r/gate2/` and `m9r/gate/`, with the same counts):
  - the module by default, `-m "not cython"`: 519 passed and 466 skipped (M9's 491 and
    466; the 28 more are `MALFORMED`'s 18, `NOT_ISSUED`'s 4, `UNREADABLE`'s 2,
    `NAN_MAXES`' 2, the anniversary test and the floors' test) in 238.8 s wall and 166.0 s
    CPU, peak 457 MiB, load 4.71 to 5.57, within KR6's five minutes and 4.5 GiB (on
    `0db5dfe` 215.3 s and 178.4 s CPU, on `4d22ed3` 205.2 s and 156.0 s); the pre-rework
    module, `0418ed4`'s with O10 injected, a constant added to one residual, took 187.2 s
    at load 4.4 to 5.3;
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 985 passed (M9's 957, the
    same 28 more) in 359.4 s wall and 287.8 s CPU, peak 467 MiB, load 6.59 to 5.98 (on
    `0db5dfe` 325.7 s, on `4d22ed3` 414.2 s);
  - krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), in one
    process holding both of `heavy.sh`'s slots, 14 GB available at its start: 2,237 passed
    and 16 skipped, 4 deselected as compiled, in 1,195.8 s wall and 1,145.2 s CPU, peak
    7,160 MiB, load 2.66 to 3.20, the conventions' cases of every registered model,
    `Medical_KR_SEC`'s among them, and the `sec_kr` job's wiring test. On `4d22ed3`,
    before the slots, the suite in one process, started with 12 GB available, was killed
    by the kernel at 451.8 s (peak 4,769 MiB) as other agents' runs grew beside it, and
    the parts then run passed (every module but the conventions, 1,750 passed and 9 skipped
    in 577.1 s, peak 3,358 MiB; the conventions' cases of six models, each alone, before
    the rebase stopped them);
  - `gen_sec_points.py --check Medical_KR_SEC`: "the generated files are current", 4.3 s,
    128 MiB; `gen_sec_fingerprint.py --check Medical_KR_SEC`: "reproduces its
    fingerprint", 11.0 s, 238 MiB; no number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 38 set
    aside (22 at M9; WholeLife's, VA's and Term's C step's specs since), uklib's and
    jplib's as before;
  - `doccheck.py`: 605 pages, 0 warnings or errors, in 556.0 s, peak 1,762 MiB, load 7.70
    to 8.28 (601 on `4d22ed3`, 391.9 s);
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files, the rework adding no
    cell; `md_lint.py lifelib/libraries/krlib`: 0;
  - the twins against S at rtol 0 and atol 0 (`m9/exact.py`): none apart on all ten, the
    frames ending together, 10.0 s, 224 MiB;
  - the names search: no CSV changed (`c3ebc9a..09acb0b`); `names_search.py` over the
    product's eight CSVs, the generated one among them: 53 terms of `sources.md`, and 104
    with §6.4 *Names*' 26 by `--extra`, no hit; the 104, NFKC-normalised and casefolded, in
    the 490 lines the three commits add: one, 본인부담상한제, the public out-of-pocket
    ceiling scheme, in the floors' comment, as the review found it in the E step's files;
    no company or product.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *The floors taken for every residual.* §4's *Decided at the review of M15* binds the
     money residuals; this module compares all ten at a tenth of their checks'
     tolerances, the count's, the shares' and the inputs' among them, where Immediate's
     and WholeLife's modules keep their counts' at the harness's 1e-9, above
     `roll_fwd_tol`'s 1e-10. Recommend §4 extend the rule to every residual a check holds
     below 1e-9, as a floor at or above the tolerance compares nothing the check's bool
     does not (O10), as VA's E step holds its count's at 1e-11 (§6.9, *Record — M17*,
     *Departures and precisions*, 13). Taking the rule whole raises `check_net_cf`'s
     floor from 1e-9 to 1e-7, a tenth of `cash_tol`, on a residual that is an identity on
     the same values and parts by nothing.
  2. *Finding 1 by `Data`'s rules,* not by refusing `noclaim_on` 1 without the rider:
     recommend keeping it; should the product's analysis decide that the 무사고 할인 is
     the rider's alone, the refusal can follow in `Data` alone, no committed point holding
     the combination.
