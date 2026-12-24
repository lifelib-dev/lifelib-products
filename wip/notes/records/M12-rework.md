# M12's rework (Cancer's C step, the review's findings 1 to 8)

**Review and rework.**
- *The review* (`reviews/M12.md`). A second agent reviewed the C step as it landed,
  `868bfc6`, and the plan's record of it (§6.5, *Record — M12*, `fea2bdb`, with its four
  *Decided* items and the line on the other EC models' chunked C4, `d2714a3`), on the tip
  `ba5a69b`, against KRLIB-SEC-PLAN.md §0, §2, §4, §5, §6.5, §7 and §8's K22, the brief and
  prompt as they stood, JPLIB-SEC-PLAN.md §4 whole and *Record — M12*, Term's, Medical's and
  Immediate's C-step reviews, the records of WholeLife's, VA's and LTC's C steps, and
  CLAUDE.md's two rules; and injected 34 faults into trees of its own.
  - It re-derived *no number moved* on 376 rows of its own sweep, the E model (`b7c1c7d`)
    and the C step's agreeing on 42,244,411 values by their bits, the only values apart,
    752, at `treat_avail(0)` and `treat_avail(7)`, arguments no formula reads, where E and
    S computed a number and the C step refuses; every size, code, floor and `**` as
    derived; the sample's limit four times a need of 2,298, which it reproduced; the
    compiled-only list whole; the stack's deepest a thread of 247 KiB, inside the record's
    bracket.
  - Its eight findings: a defect in what the model refuses, a far age in either grid
    exhausting memory unnamed, from E (2); four gaps in what the tests hold, the chunked
    C4's companions (1), two tiers alike on the shipped tier table (3), the risk premium's
    infinite total (4) and four refusal messages with no int case (5); and prose and the
    record, the refusals the page called S's and the new bucket refusal (6), the stack's
    deepest row not the one the page and the stack test named (7), and the core's reach
    (8). Three of the record's statements were false as written: item 3 of *Term's review,
    read against this step*, item 6, and *Departures*' "the core reaches every branch the
    full grid reaches", on which *Decided* 1 rested. 27 of its 34 faults were caught; D3
    is equivalent on every table a test reads; six were missed, D1, U2, M1, M2, M3 and Q1b,
    each a finding.
  - Every finding was accepted, each as the review recommends, with the coordinator's
    decisions on 1, 2, 3, 4, 5, 6, 7 and 8 (the brief of this rework).
- *How each was closed*, in three commits on the branch's tip, `fc75194` since the
  rebases, in the form of §6.1's *Review and rework* after *Record — M2*: the model and
  the sample, the tests, the prose. The worktree was fast-forwarded from `868bfc6` to
  `1692de8` (`git merge --ff-only`), which since the C step holds the C steps of LTC,
  Pension, Child and CI (M14, M20, M8, M6), the reworks of the Immediate, Medical, VA,
  WholeLife and LTC C steps and of CI's and Child's E steps (M16, M10, M18, M4, M14; M5,
  M7), the chunked C4 on the four other EC models' builds (`d2714a3`), krlib's C2 at 1e-10
  (`13907a2`) and the runner's UTF-8 child (`b14b942`); of Cancer's files three passages
  moved since `868bfc6`, the C2 tolerance in `model-sec.md` and in the fingerprint test's
  docstring, and `_run_sec`'s UTF-8 child. The sample needed no change: the rework moves
  no formula it traces but `proj_len()`'s and two readers' reads of `Data`, which it
  reaches as before.

  Pension's C-step rework landed first, and the three commits were rebased onto the tip it
  left, `3fe6c7c`, before the last gate runs: in memory, `git merge-tree --write-tree` a
  commit at a time and `git commit-tree`, the worktree moved once by `git reset --hard`
  onto the result while my runs waited for their slots (`m12r/rebase/`), so that none read
  a tree half moved, but the full grid's splice part, whose slot came 3 s before the move
  and which reads no file the move changed but a comment (*Gate*). The tip changed
  Pension's files and, of the shared ones, Pension's lines alone; one conflict, in
  `HELD_BEFORE_THE_GUARD`, whose Cancer line this rework changes and whose Pension line,
  the next, the tip moved from 3 to 7: both kept, the keys in their order, the tip's 7 and
  this rework's pin. Each commit's patch is the one it was, but that file's, which carries
  both sides' changes whole (each side's diff, read against the other's, the same):
  `bc12112`, `d600a34` and `d3dc875` on `3fe6c7c` (before it `d5355e9`, `903b9a3` and
  `aa213bb`, on `1692de8`). Then CI's C-step rework landed, `50c9fa9`, its shared lines
  CI's alone, its `HELD_BEFORE_THE_GUARD` pin three lines past Cancer's, and the three
  were rebased onto it the same way, without a conflict, each commit's changed lines the
  ones they were and the tip's carried whole (`m12r/rebase2/`): `72998d4`, `53a883d` and
  `c4797c3`, the worktree moved at 16:23, while the one run of mine under way, the full
  grid's other part, read no file the move changed but `kr_sec_support.py`, imported
  before it, whose change is CI's comments. Then Child's C-step rework landed, `fc75194`,
  its shared lines Child's alone, its pin two lines past Cancer's, and the three were
  rebased onto it the same way, without a conflict, each commit's changed lines the ones
  they were and the tip's carried whole (`m12r/rebase3/`): `f9d1d07`, `f125254` and
  `fad8c4d`, the worktree moved at 18:37, no run of mine reading it, the suite run on
  `c4797c3` just ended and run again on the final tree; the three messages' trailing blank
  lines, which `commit-tree` keeps, stripped after, the trees the same.

  | Finding | Commit |
  |---|---|
  | 2: each grid's check refuses a far age, each grid's array its own span; the scaffolding's `Data` page (3 files, +131 −72) | `f9d1d07` |
  | 1, 2, 3, 4, 5, 7 and 8: the tests, the compiled conventions' chunks and the 3.11 step's pin, the workflow's 3.11 step (3 files, +621 −117) | `f125254` |
  | 2, 4, 6, 7 and 8: the page (1 file, +81 −57) | `fad8c4d` |
  | 4, 5, 6, 7 and 8: the record | this record, *The record corrected* below |

  - *Finding 1* (`f125254`). The compiled conventions' C4 on the committed points
    (`test_compiled_conventions_kr.py`, shared by every EC model) writes each chunk's
    table and companions as the committed files' own records (`_chunk_texts`): the header
    and the records of the chunk's points, as written, in the file's order, a record being
    the chunk's where its `point_id` field, as written, is one of the chunk's labels; a
    companion whose header holds no `point_id` passes whole, the branch Pension's two rate
    tables take. A record's end is found by its quotes (`_csv_records`), so that a record
    whose quoted field holds a line end, which the writer allows and no committed file
    has, stays one, and its `point_id` is read by `csv`, so that a quoted field with
    commas, as Cancer's `source_refs` and Pension's `provenance` are, is read whole. So a
    chunk reads the committed values on any parser, where the house writer's files read
    back 17 of Cancer's committed cohort values and 7 of LTC's annuity cohorts' an ulp or
    two off under pandas 3.0.5, here, and none under 3.1.2, CI's (the review's
    `chunk/reread.py`). And C4 asserts, before each chunk's comparison, that the chunk's
    table holds its points and that each projects in modelx (`_refused_in`), so that a
    chunk refused whole, alike in both engines, fails where it passed. The static test,
    `test_c4_on_the_committed_points_passes_the_spec_s_also`, runs C4 with the build and
    the comparison standing in and the case a copy of the inputs, and holds, on every EC
    model's spec, each chunk's files to the committed records, every point's records in
    its chunk, all of them and no other point's, the `point_id`-less companion whole
    (`_chunk_faults`), and every point projecting in its chunk; a test of its own,
    `test_the_chunks_hold_each_companion_as_its_committed_records`, holds every branch on
    a product of its own (23 points, floats written otherwise than a writer would write
    them afresh, a quoted field across lines, a companion keyed by `point_id` out of table
    order with three rows of one point and none of another, and one with no `point_id`),
    and that `_chunk_faults` names a companion record an ulp off. The module's own chunked
    C4, `_chunked_mismatches`, asserts the same of its rows (`_refused_rows`), under the
    comparison's References, beyond the review's fix. Q1b and the rework's R1 fail.
  - *Finding 2* (`f9d1d07`, `f125254`, `fad8c4d`). `Data.incidence_grid` and
    `Data.tier_share_grid` refuse, by line, two consecutive ages of a sex more than 20
    years apart, the published grid being ten years apart and the shares' anchors twenty,
    before any array is made, a rule of their own after the duplicates':
    "incidence_table.csv: the ages of each sex must lie at most 20 years apart, one row to
    the next; sex M age 1000000000 on line 24 lies 999999900 years past age 100 on line
    12". And each grid's array now spans its own table's ages (*Departures* 1, *Decisions
    asked* 1): `inc_age_first`, `inc_age_last`, `share_age_first` and `share_age_last`
    replace `grid_age_first` and `grid_age_last`; `inc_rate_by_age` is 2 by 101 as shipped
    and `tier_share_by_age` 3 by 2 by 61; `inc_rate` and `tier_share` hold the attained
    age to their own table's span, reading its end where `Cancer_KR_S` clamps, and
    `proj_len()`'s bound reads each array at its own clamp over the ages it read before,
    in the same order. `UNREADABLE` gains "an incidence age far past the grid" and "a
    share age far past the grid", each message whole, the file, the line and the age
    named, which the compiled refusal test runs compiled too; and
    `test_a_grid_moved_whole_to_far_ages_is_read_at_its_own_span` moves each grid by
    `2**40` and holds its array the shipped one at the moved ages, the anchor's twin
    projecting its 721 months and its incidence and three shares S's on the same table.
    The tests that read the arrays read each at its own clamp (`_at_age`, `_by_age`). The
    page says so. R2, the rule dropped, fails, under `prlimit --as`.
  - *Finding 3* (`f125254`). The moved tier table, beside its rows reversed, gives 고액암
    a benefit ratio of 2.0 and a wait of 1 month (`_tiers_apart`), so that its four ratios
    differ, and its waits but 일반암's and 특정소액암's, which the wait test's table moves
    apart; 일반암's wait, the cohorts' window, stays 3. The moved-tables test asserts the
    four ratios differ, holds `tier_benefit_ratio` and `tier_wait` at each tier's code
    against S's table, the twins on it against S, and the compiled C4 on the moved tables
    reads it. D1 fails.
  - *Finding 4* (`f125254`, `fad8c4d`).
    `test_the_risk_premium_is_s_sum_at_an_infinite_total` reads the review's row
    (`_risk_infinite_row`): S point 6's committed row restated at 120, taken in force at
    400 instead, at attained age 98, every life healthy, its sixty lags and ultimates 0,
    its sum assured the largest float and its 유사암 ratio 1, under the incidence loading at
    its edge, 374.11148522259634, and the four module bases at 0 (`RISK_INF_REFS`). In
    every month `risk_prem_pp` is held to `sum()` of its seven kinds over `pols_if_frac`,
    by `float.hex` and `repr` where either is not finite, by `float.hex` elsewhere where
    `sum()` compensates and to 1e-15 where it adds left to right; it must pass the largest
    float in a month whose kinds are each finite; and `av_pp(1)` is 0.0. The compiled C4
    at an infinite total reads the row too. The infinite total's comment says which sums
    sum shares and which money. The test reads `SUM_COMPENSATES`, so it is one of the
    tests that reach the sums' guard, and the compiled conventions' 3.11 test failed on it
    until the `test` job's 3.11 step ran it by node id, beside Cancer's two, and
    `HELD_BEFORE_THE_GUARD` pinned it at 0, no assertion coming before its loop; it skips
    nothing on 3.11, holding the finite months there to 1e-15 and the infinite by their
    bits, and passes there (*Gate*). U2 fails.
  - *Finding 5* (`f125254`). Each loading's refused value is held written as an int,
    message whole: the incidence loading at 400, past the invasive path's edge, and at 188,
    the first int past the 유사암 path's edge, 187.05574261129817, on the share table of
    2.0 at 80, where the invasive path at 188 takes a month to 0.5025, and the diagnosed
    lapse loading at 1,000,000 on the no-waiver point, in the edge test
    (`INVASIVE_INT`, `SIMILAR_INT`, `LAPSE_INT`); and `prem_load_acq` at the int 1 beside
    the shipped maintenance loading and `prem_load_maint` at the int 1 beside the shipped
    acquisition loading, in `DOMAINS`. The compiled refusal test runs each compiled, its
    three loading cases now at those ints. M1, M2 and M3 fail.
  - *Finding 6* (`fad8c4d`, this record). The page's *What it refuses* says that a
    timing's and a kind's refusals are `Cancer_KR_S`'s and a tier's, a share's and a
    bucket's this model's, `Cancer_KR_S` reading a tier's and a share's row by `.loc`, a
    `KeyError`, and computing the treatment benefit still unused at any bucket, as stage
    "E" did; *The compiled model*'s first paragraph says its comparison was a full sweep's,
    with every code a cell takes, and that `treat_avail` is refused outside 1 to 6 where
    `Cancer_KR_S` and stage "E" computed it, 1.0 at 0 and 0.20804518235702046 at 7, which
    no formula reads. The record's *No number moved* is corrected below.
  - *Finding 7* (`f125254`, `fad8c4d`). The stack test runs S point 5 restated in force at
    4 by the generator (`_restated_at_4`), inside its 감액기간, its one cohort, lag 1, read
    at its chains' foot, 1,017 months, beside the longest cover's four rows and its 100세
    계약해당일, each head of `STACK_HEADS` on a row of its own, and asserts its rows are
    those (`_stack_rows_faults`) before it runs them; its docstring and the page name the
    row as it is and give the review's 247 KiB, the record's bracket of 246 to 248 standing.
    R3 fails.
  - *Finding 8* (`f125254`, `fad8c4d`, this record). The core gains S point 3 issued a month
    on, the 갱신형 point before its first 갱신 (`CORE_FUTURES`), and `IN_FRAME` names the two
    paths it reaches, which only the full grid reached: "the 갱신형 refusal's second
    operand, before the first 갱신" and "the second side of max(duration_mth_init() - 1,
    0)". The reach test's docstring says so, and that the list is named by hand. Measured,
    the row adds 13.4 s to the splice class by default, 265.0 s against 251.6 s on the
    tip's tree (CPU 265.3 s against 246.3 s), under the 60 s the coordinator set: so it
    stays in the core, and the splice grid's compiled C4, which compares the core in both
    runs, compares it compiled. R4 fails.
  - *Not a finding:* D3, `excess_surv_array` as `exp(-mu * (1/12))` for S's `exp(-mu /
    12)`, equivalent on every table a test reads, the shipped survival table and the moved
    one, the moved-tables test holding the array to S's formula exactly (the review: an
    ulp apart on 0.6% of random hazards, which a moved table holding one would show). Left
    as it is.

- *Departures and precisions.*
  1. *Each grid's array spans its own table, beyond the gaps rule.* The coordinator's
     decision has the gaps rule bound each array by its file's own rows and still accept a
     table moved whole to far ages. With the C step's joint span, from the first age of
     the two tables to the last of either, a grid moved whole away from the other would
     stretch both arrays as far as the two lie apart, the gaps inside each table being
     whole: so each array is sized by its own table, the readers holding the age to it, as
     `Cancer_KR_S`'s clamp does. The values a projection reads are the same floats (the
     clamped columns of the joint span held each table's end): on the committed points
     every report is the landed model's bit for bit, and each array's value at every age
     of the former joint span is the landed array's (`m12r/probe_grids.py`). *Decided* 3
     is amended so (*The record corrected*).
  2. *The module's chunked C4 asserts each row projects* (`_refused_rows`), beside the
     conventions' C4 the review's fix names, the same gap: each of the module's compiled
     comparisons, at the extremes, the edges, the infinite totals, the orders, the moved
     tables, the float keys, the splice core and the cap, reads rows each of which a modelx
     test accepts on its own table, and a chunk filter that lost a row's cohorts would have
     been refused alike in both engines and passed.
  3. *The stack test's rows are held inside the compiled test.* A test of their own with no
     compiler cost 52 s by default, the generator's run that restates S point 5 at 4, so
     the check runs where the rows are built, in the shard.
  4. *The gaps bound is 20 years*, the widest gap any shipped table or table a test writes
     holds (the shares' anchors and `_past_the_grid`'s age 100), a literal in each check and
     its message, as each table's other rules are, not a Reference.

- *The record corrected* (§6.5, *Record — M12*, for the coordinator's edit):
  - *What exists now*, `Data`: for "65 cells ... and 50 int64 or float64 vectors" read 67
    cells and 52 vectors; for "the incidence and the three tier shares `[sex, grid age]`
    and `[share, sex, grid age]`, 2 × 101 and 3 × 2 × 101, every whole age from the first
    of the two tables to the last of either, 0 to 100, ... with the span's ends
    `grid_age_first` and `grid_age_last`" read "... `[sex, grid age]` and `[share, sex,
    share age]`, 2 × 101 and 3 × 2 × 61, every whole age from each table's own first age
    to its last, 0 to 100 and 20 to 80, ... with each table's ends `inc_age_first`,
    `inc_age_last`, `share_age_first` and `share_age_last`, each table's check refusing two
    consecutive ages of a sex more than 20 years apart (M12's review, finding 2)".
  - *Departures*, *No number moved*: read "swept by C4's expectation, the full sweep and
    the also, with every code a cell takes", as it says, and add: "Beyond C4's
    expectation, the C step refuses `treat_avail(k)` outside 1 to 6, `invalid bucket`,
    where E and `Cancer_KR_S` computed it, 1.0 at 0 and 0.20804518235702046 at 7, which no
    formula reads: in the review's sweep of 376 rows beyond C4, 752 values apart, those, and
    42,244,411 identical (M12's review, finding 6)."
  - *Departures*, "The incidence and tier share arrays run over the two grids' ages": read
    "The incidence and tier share arrays run over each table's own ages, from its first to
    its last, ... a far age among the others refused by line, two consecutive ages of a
    sex more than 20 years apart, before any array is made, and a table moved whole to far
    ages read as it stands (M12's review, finding 2; the rework, *Departures* 1)", in place
    of "a far key widens the arrays as it widened E's rows, and refusing a spacing would
    refuse tables E projects".
  - *Departures*, "The splice grid's compiled C4 compares the core, in both runs": for "the
    core reaches every branch the full grid reaches" read "the core reaches every branch
    the full grid reaches, since M12's review the 갱신형 point issued a month on among its
    rows, reaching the two paths the full grid alone reached, the 갱신형 refusal's second
    operand and the second side of `max(duration_mth_init() - 1, 0)`, which `IN_FRAME`
    names (finding 8); before it the committed points' C4 compared them compiled, on twin
    3".
  - *Term's review, read against this step*, 3: for "The other three sums sum shares a
    policy, which no accepted input takes past the largest float" read "The two states'
    buckets, `pols_waived_frac` and `pols_minor_frac`, sum shares of a policy, which no
    input takes past 1; the risk premium sums money a policy, which an accepted sum assured
    takes past the largest float, and since M12's review (finding 4) is held there, on S
    point 6 restated in force at 400 with the largest sum assured under the incidence
    loading at its edge, against `sum()` by its bits, the account taking it at its floor,
    in modelx and compiled".
  - *Term's review, read against this step*, 6: for "`DOMAINS` now has one for every
    Reference a refusal prints" read "every message that prints a Reference has a refused
    case written as an int: each domain's message in `DOMAINS`, the loadings together at
    `prem_load_acq` and at `prem_load_maint` the int 1 among them, and the two loadings'
    bounds in the edge test, the incidence loading at 400 and at 188 and the diagnosed
    lapse loading at 1,000,000 (M12's review, finding 5)".
  - *Measured*, the stack: for "the claims total and `net_cf` on the row in force at 4 run
    at 248 KiB and not at 246" add "(247 and not 246 in the review's 1 KiB steps), a row
    the stack test runs since M12's review (finding 7)".
  - *Tests*: the module collects 1,006 cases, the C step's 999 and seven: two far ages, a
    grid moved whole for each grid, two loadings at the int 1 and the risk premium's
    infinite total; and the 갱신형 point issued a month on, a case of the full grid's,
    runs by default where it was skipped. By default 494 pass, where 486 did, 498 skip,
    where 499 did, and 14 compiled are deselected. The compiled conventions gain
    `test_the_chunks_hold_each_companion_as_its_committed_records`.
  - *What exists now*, beside the model: for "`HELD_BEFORE_THE_GUARD` pins Cancer's two
    guarded tests, 1 and 9" read "... Cancer's three guarded tests, 1, 9 and, since M12's
    review, the risk premium's past the largest float at 0", and for "the `test` job's 3.11
    step runs Cancer's two guarded tests by node id" read "... Cancer's three ...";
    `test_compiled_conventions_kr.py`'s C4 on the committed points writes each chunk as the
    committed files' records and asserts each point projects in its chunk, and its static
    test holds each chunk's files to the committed records (M12's review, finding 1).
  - *Decided* 1: read "... the core reaching every branch the full grid reaches, since M12's
    review with the 갱신형 point issued a month on (finding 8)".
  - *Decided* 3: read "The incidence and the three tier shares' arrays each span its own
    table's ages, each table's check refusing a gap of more than 20 years between a sex's
    consecutive ages (M12's review, finding 2), not §6.5's ten-year refusal; no number
    moved."

- *Measured* (the shared machine, 4 CPUs, Python 3.13.18, pandas 3.0.5, numpy 2.5.3, modelx
  0.33.0, modelx-cython 0.1.0, Cython 3.3.2, gcc 13.3, three other agents' runs beside
  each; logs in `m12r/logs/`):
  - *No number moved* (`m12r/probe_grids.py`, the rework's model against the tip's,
    `1692de8`, each read in modelx, Cancer's files the same at `fc75194`): the arrays'
    values at every age of the former joint span, 2 by 101 ages and 3 by 2 by 101, all the
    landed arrays' (0 apart); every committed point's `proj_len()` and `result_cf()` the
    landed model's (`DataFrame.equals`, 0 of 30 apart); `gen_sec_points.py Cancer_KR_SEC
    --check` current and the fingerprint reproduced (*Gate*). The formulas that changed,
    `proj_len()`, `inc_rate` and `tier_share`, read the same floats at the same ages, and
    `Data`'s checks refuse more.
  - *The edges*, found as the tests find them (`m12r/probe_edges.py`): the invasive path's
    374.11148522259634 on the shipped tables, the 유사암 path's 187.05574261129817 on the
    share table of 2.0 at 80, the first int past it 188, the invasive path there taking a
    month to 0.5025.
  - *The far ages*, refused by name on the anchor in modelx, the incidence at 10**9 on line
    24 and the share at 10**9 on line 10, at once, where the landed model raised numpy's
    `_ArrayMemoryError` for an array of 14.9 GiB within 0.1 s, naming no file, line or
    point (the review's `probe/far_age.py`).
  - *The core's new row*, the splice class by default (`-k TestTheSplice`), one after the
    other in slots: 23 passed and 427 skipped in 265.0 s, 265.3 s of CPU, peak 3,270 MiB,
    on the rework's tests; 22 passed and 428 skipped in 251.6 s, 246.3 s of CPU, peak
    3,268 MiB, on the tip's: 13.4 s more, of which the row's own case of
    `test_future_new_business_is_the_s_projection_k_months_on` is 6.8 s and the two tests
    that loop over every core row 7.0 s, the other cases' times moving by a second or so
    either way: under the 60 s past which it would have gone to the shard instead.
  - *The stack test's rows* (`m12r/probe_stackrows.py`): 54 rows, each of the six (the
    longest cover's four, its 100세 계약해당일 and the row in force at 4) once for each of
    the nine heads of `STACK_HEADS`, `_stack_rows_faults` finding none; `_restated_at_4()`
    reads S and runs the generator, about 50 s of the stack test's 146.0 s in the shard by
    default.
  - *The default run*: 494 passed and 498 skipped in 1,259.1 s, 1,165.7 s of CPU, peak 3,270
    MiB, at a load of 2.2 to 3.1, where the C step's record had 486 and 499 in 843.5 s and
    842.2 s of CPU at 2.1 to 3.0, and the review found times 0.7 to 1.7 times the record's
    at the machine's load. What the rework adds, measured side by side on the two trees,
    one run after the other outside the slots: the new cases and the tests the rework
    changed (`-k` the far ages, the moved-whole grids, the int cases, the risk premium, the
    edge test, the moved tables and the docstring tables), 51 cases in 43.2 s against the
    tip's 44 in 38.8 s, the seven new 3.4 s of it; and the core's row, 13.4 s: about 18 s
    in all, each a case the review's fix asks for by default.
  - *The shard by default*: 1,115.2 s, 1,128.1 s of CPU, against the C step's 856.3 s and
    869.3 s (`m12/gate/shard_default.log`), test by test: the tests the rework leaves alone
    ran about a fifth slower at this load (the runner's 95.3 s against 80.2 s, the refusal
    test's 73.2 s against 59.3 s, the extremes' 69.5 s against 57.5 s); beyond that the
    stack test's row at 4, 146.0 s against 68.2 s, about 64 s of it the row's, its
    generator's run about 50 s; the splice grid's compiled C4, 281.9 s against 215.2 s,
    about 24 s of it the core's new row and the chunks' projecting in modelx
    (`_refused_rows`); and the conventions' C4 on the committed points, 143.8 s against
    123.3 s, `_refused_in` within the load's fifth. With `KRLIB_SEC_FULL=1`, 1,441.7 s
    against 1,325.1 s. The `cython_kr` job runs a shard in under sixty minutes.

- *The rework's faults*, each injected into a tree of its own made from a copy of the
  rework's krlib (`m12r/fault/rework_faults.py`, hard links to the copy but for the file
  it edits, unlinked and written afresh, never the worktree), run on the tests meant for
  it, one at a time, each child under `python -I`, the light ones outside the slots and R3
  and R4 in one (`results.jsonl` and, for R3 and R4, `results_run4.jsonl`, a log a fault,
  `run4_R3.log` and `run4_R4.log` theirs; the earlier runs' as `run<n>_`): the review's
  six missed, now each failing a test meant for it, and the rework's four, one for each of
  items 1, 2, 7 and 8. The light ones ran on each tree the rework stood on, each caught
  each time, the times below the final tree's; R3 and R4, in a slot each, on `c4797c3`'s,
  whose Cancer files and harness are the final tree's.
  - *D1*, `tier_benefit_ratio` filling 고액암's and 일반암's ratios from each other's rows:
    the moved-tables test, the vectors against the table of 2.0 and the twins against S
    (13.4 s).
  - *U2*, `risk_prem_pp` adding back an error that is not finite: the risk premium's
    infinite test (1.3 s).
  - *M1*, the diagnosed lapse loading's edge printing `lapse_canc_factor` as set: the edge
    test, "lapse_canc_factor, 1000000" where "1000000.0" is due (9.4 s).
  - *M2*, the invasive edge printing `inc_be_factor` as set: the edge test at the int 400
    (2.7 s).
  - *M3*, the loadings together printing `prem_load_maint` as set: `DOMAINS`'
    "prem_load_maint at the int 1, the loadings past 1" (4.5 s).
  - *Q1b*, each chunk's companion without its last point's records: the static test, on
    the first EC model it reads, CI's, stopping there under `-x`, "chunk 0's
    ci_cohort_sec.csv is not the committed file's records of points [...]" (1.2 s).
  - *R1* (item 1), each chunk's companion written again from parsed values, as the C step
    wrote it: the static test on Cancer's spec, "chunk 1's diag_cohorts_sec.csv is not the
    committed file's records of points ['11', ... '20']" (1.1 s).
  - *R2* (item 2), the gaps rule dropped from both grids' checks, under `prlimit
    --as=6000000000`: `UNREADABLE`'s "an incidence age far past the grid", "DID NOT RAISE"
    (1.3 s).
  - *R3* (item 7), the row in force at 4 dropped from the stack test's rows, in the
    `cancer` shard (a build): the stack test, "['the rows are in force at [-120, 0,
    1020]', '0 heads run on the row in force at 4']" from `_stack_rows_faults`, before any
    head runs (314.6 s, the build included).
  - *R4* (item 8), the 갱신형 row dropped from the core: the reach test, "no core row
    reaches: ["the 갱신형 refusal's second operand, before the first 갱신", 'the second
    side of max(duration_mth_init() - 1, 0)']" (79.1 s).

- *Gate*, each pytest run with a `--basetemp` of its own, every heavy one through
  `heavy.sh`, one command a call. The runs before the first rebase, the shard both ways,
  the module by default, LTC's C4 and the docs' build, ran on `1692de8`'s tree with the
  rework, whose files differ from the rebased tree's in Pension's files and Pension's
  lines of the shared ones alone, which none of those runs' Cancer and LTC tests reads;
  and the shard and the module by default ran before the 3.11 step's node id and pin were
  added, which only the conventions' static 3.11 test reads. Pension's C4, the full grid
  in its two parts and the docs' second build ran on the tree rebased onto `3fe6c7c`,
  `d3dc875`, the splice part's slot coming 3 s before the worktree moved, every file it
  reads, the module, `conftest.py`, `kr_sec_support.py` and Cancer's two models, the same
  in the two trees but a comment of Pension's in `kr_sec_support.py`, and it imported
  whole. The 3.11 runs, the fingerprint's check, the run under pandas 3.1.2, the faults R3
  and R4 and a first run of krlib's suite ran on the tree rebased onto `50c9fa9`,
  `c4797c3`, which differs from `d3dc875`'s in CI's files and CI's lines of the shared
  ones alone; and krlib's suite again, the docs' build, the points' and the harness's
  checks, the lint and the scaffolding's dry run on the final tree, `fad8c4d` on
  `fc75194`, which differs from `c4797c3`'s in Child's files and Child's lines of the two
  conventions modules alone:
  - the `cancer` shard by default, `KRLIB_REQUIRE_CYTHON=1` (a build): 17 passed in
    1,115.2 s, 1,128.1 s of CPU, peak 3,595 MiB, the stack test's warning the C step's
    (the thread sizes it ran on), the splice grid's compiled C4 282 s, the stack test 146
    s, the conventions' C4 on the committed points 144 s; with `KRLIB_SEC_FULL=1` (a build
    of its own), 17 passed in 1,441.7 s, 1,453.9 s of CPU, peak 3,590 MiB, the warning the
    same, the splice grid's compiled C4 228 s, the stack test 166 s, the interface's edges
    164 s, the float keys 152 s, the moved tables 146 s and the conventions' C4 on the
    committed points 134 s;
  - the compiled conventions' C4 on the committed points on LTC's build
    (`KRLIB_CYTHON_SHARD=long_term_care`, `-k` the comparison and LTC, the build
    included), 1 passed in 337.4 s, peak 2,386 MiB; on Pension's, from the rebased tree
    (`pension_savings`), 1 passed in 246.7 s, peak 1,094 MiB;
  - the module by default: 494 passed and 498 skipped in 1,259.1 s, 1,165.7 s of CPU, peak
    3,270 MiB; on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts:
    the splice class, `-k TestTheSplice`, `--big`, 450 passed in 3,007.1 s, 2,992.7 s of
    CPU, peak 4,853 MiB, the C step's 2,509.8 s; all but the splice class, 542 passed in
    2,154.9 s, 2,147.7 s of CPU, peak 1,743 MiB, the C step's 525 and its 10 fixed after;
    by default under pandas 3.1.2 (`ci/venv_pd31`, numpy 2.5.5), 493 passed and 499
    skipped in 1,086.0 s, 1,084.0 s of CPU, peak 3,240 MiB, the one more skip the
    docstrings' rendering test's, the venv holding no docutils;
  - Python 3.11 (`m2/venv311`): Cancer's three node ids of the 3.11 step, 2 passed and 1
    skipped, the four sums' with the guard's reason, in 176.9 s, peak 641 MiB; Cancer's
    cases of the model and compiled conventions, `-k "Cancer_KR_SEC or cancer"`, `--big`,
    76 passed and 2 skipped (no notes-orientation companion cells), the C step's count, in
    296.6 s, peak 5,856 MiB;
  - `gen_sec_points.py Cancer_KR_SEC --check`: current, on each tree, on the final one in
    45.1 s, peak 1,532 MiB; `gen_sec_fingerprint.py Cancer_KR_SEC --check`, `--big`, on
    `c4797c3`: "Cancer_KR_SEC reproduces its fingerprint", 81.3 s, peak 4,610 MiB;
    `check_sec_harness.py`, on each tree: the harnesses agree, 149 statements compared;
    `doccheck.py`, on each tree: 625 pages, 0 warnings or errors, on the final one in
    242.1 s, peak 1,803 MiB; `md_lint.py lifelib/libraries/krlib`, on each tree: 0; the
    scaffolding's dry run, on each tree: 0 files;
  - krlib's suite but its SEC modules, `--ignore-glob='*test_*_kr_sec.py'`, `--big`: on
    `c4797c3`, 2,495 passed, 21 skipped and 31 deselected in 2,548.2 s, peak 7,267 MiB; on
    the final tree, 2,495 passed, 21 skipped and 31 deselected in 1,979.0 s, peak
    6,713 MiB;
  - the names search: no CSV is touched by the rework (`git diff --name-only fc75194 --
    '*.csv'`: none).

**Decisions asked, with recommendations.**
1. *Each grid's array over its own table's ages* (*Departures* 1), beyond the gaps rule the
   coordinator decided. Recommended: accept it. With the joint span, a grid moved whole
   away from the other still stretches both arrays past any memory, the gaps inside each
   table being whole, so that the decision's "a table moved whole to far ages is still
   accepted" holds only with each array sized by its own table; the projected numbers are
   the same floats.
2. *The module's chunked C4 asserts each row projects* (*Departures* 2), beyond the
   committed points' C4. Recommended: accept it, the same gap in the module's own chunks,
   at a model read a chunk.
3. *The plan's record* (*The record corrected*): the passages of §6.5's *Record — M12*
   above, and *Decided* 1 and 3 amended, are the coordinator's edit.
