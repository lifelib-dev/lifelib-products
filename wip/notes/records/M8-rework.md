# M8's rework (Children's insurance's C step, the review's findings 1 to 9)

**Review and rework.**
- *The review* (`reviews/M8.md`). A second agent reviewed the C step as it landed by
  fast-forward, `8cbddab`, and its record, `2439522` (§6.7, *Record — M8*, its four
  *Decided* items and *Landed*), under the tip `e07ed25`, CI's C step beside it, against the
  brief, the prompt and the record, §4's rules (*Decided at M2* and *at the first CI run*
  among them), §6.7's *C* list, *Record — M7* with its *Review and rework*, the C-step
  reviews before it, JPLIB-SEC-PLAN.md §4 whole and its Endowment C step, and CLAUDE.md's
  two rules; and injected 48 faults into copies of its own.
  - It re-derived *no number moved* with a sweep of its own, wider than C4's (every cell of
    a code at every code of its family, every reader at every key the contract allows), on
    579 rows, 70,328,958 values, E's model (`4a886d8`) against this one: apart only where C
    refuses `inc_rate_mth` at the two day counts, *Decided* 3, which the builder's sweep,
    asking the nine probabilities, did not meet (993,586 values with the record's blanks),
    and on the record's blanks, R8. The stack's deepest cold chain is the record's 292
    KiB, every size of `spec_sec.py` the largest argument plus one, the recursion need
    2,694; the three *Decided* items stand; the splice grid's compiled comparison out of the
    class compares what it compared in it; Child's lines in the shared files survived CI's
    merge whole.
  - Its nine findings, none in the numbers: seven gaps in what the tests hold, the finite
    guards of three sums at an infinite total (1), the risk premium's order on an accepted
    row (2), `ref_sex` at a value that is not whole (3), `comm_init_share`'s refusal with no
    int case (4), three bounds with no whole-float case (5), the rate bounds' last 만나이
    where the birth month moves it, from E (6), and the compiled-only list without the keys
    below the caches (7); and two in the record and prose, three statements that are not
    so, `Data`'s 79 cells among them (8), and the compiled power below an inflation of −1
    (9). One statement of the module's was false as written: the sums test's "No row of the
    test's making shows the order of the risk premium's … terms", which no row of its making
    was made to try. 37 of the 48 faults were caught; ten missed, each a finding (I1, U3c,
    U6, U7, U8, B3, P2, P3, P4 and P5); and U4, the exit identity's months reversed, passed
    every test, no row of the review's making showing that order.
  - The coordinator accepted every finding, each as the review recommends but finding 3:
    `ref_sex`, a parameter a formula computes with, ships as a float, 0.0, refused when not
    0 or 1 in both engines, read as an int through one kept `int` of the double, as LTC's
    rework shipped `sub65_age` (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*), where
    the review's form kept the int and listed its cuts in `UNHELD`.
- *How each was closed*, in three commits, in the form of §6.1's *Review and rework*
  after *Record — M2*: the model, the tests, the prose. The C step having landed by
  fast-forward, the clean worktree was brought to `3fe6c7c`, the branch's tip (`git merge
  --ff-only`), which since the C step holds Child's record, CI's C step and its record,
  and the C reworks of VA, WholeLife, LTC and Pension, each with its plan commit; the
  rework was made there, and rebased onto `50c9fa9`, CI's C-step rework and its record,
  without a conflict, keeping both sides of the two shared files CI changed, CI's spec
  comments in `kr_sec_support.py` and CI's pin and comment in
  `test_compiled_conventions_kr.py` beside Child's (*Gate*). The sample needed nothing: no
  cell was added, and the References' types are read from their values. Every child of the
  rework's scripts ran isolated (`python -I`), none named after a standard-library module,
  each pytest run with a `--basetemp` of its own under `scratchpad/m8r/bt`, removed after
  it. No test file was edited while a run of its module was under way but by the rebase,
  under the splice class's first run of the gate, which was then stopped and run again.

  | Finding | Commit |
  |---|---|
  | 3 and 9: `ref_sex` a float, read through `int(ref_sex)`, the docstrings of the module, `proj_len()`, `ref_mort_rate()` and `inflation_factor()` (1 file, +32 −10) | `11dc647` |
  | 1 to 8: the tests, the guard's pin, the 3.11 floors' comment (3 files, +351 −57) | `14895f3` |
  | 1, 2, 3, 7, 8 and 9: the page (1 file, +70 −34) | `bd922e0` |
  | 8: the record | this record, *The record corrected* below |

  - *Finding 1* (`14895f3`, `bd922e0`). `test_the_sums_are_s_sums_at_an_infinite_total`
    takes the review's three rows (`INFINITE_SUMS`, `_infinite_sum_rows`), each value
    written as the table holds it (`_held`), and S's point at the same columns: S point
    9's twin at an 입원일당 of the largest float and a 상해후유장해 sum assured of 1e308, the
    risk premium S's `risk_prem_ann_pp()`, an infinity, by `float.hex` and `repr`, and the
    cap the 13 months' limb, `surr_chg_cap_months` months of premium, 39,338 won, as S's
    is; S point 6's twin, the 110세만기 태아 point, at the same 입원일당, the benefit cost S's
    in every month in which either model's is not finite, 309 months from 1,011, an
    infinity in each; and S point 9's twin at a count of the largest float, the exit
    identity's residual S's infinity. On any Python, S's `sum` giving the infinity either
    way. The compiled section's C4 at an infinite total takes the three rows beside the
    claims total's, each in a case of its own, so that the compiled loops' guards are held.
    U6, U7 and U8 each fail their case, NaN where S's is `inf` (*The rework's faults*). The
    page's *What compiling changed* says that a sum reaches an infinite total wherever an
    amount or a count it adds can be the largest float, and that the four are held there.
  - *Finding 2* (`14895f3`, `bd922e0`). The sums test reads the review's row
    (`RISK_ORDER_POINT`, `RISK_ORDER_COLUMNS`, `_risk_order_row`): S point 7's twin, issued
    at 보험나이 15, its 면책기간 11 months and its 감액 off, every sum assured 0 but the cancer
    one, 19661881450.307903, its 입원일당 3.1373155361193354e-11, each asserted to read back
    as itself (`_read_back`), as both parsers read it. Before the guard: the first policy
    year's twelve benefit costs, months 0 to 10 the same float and month 11 above it, and
    the risk premium their sum in S's order by `float.hex`, `0x1.8000000000000p+17`, the
    reverse parting, `0x1.8000000000001p+17`; past the guard, S's `risk_prem_ann_pp()` on
    S's row of the same columns by `float.hex`. `HELD_BEFORE_THE_GUARD`'s pin for the sums
    test rises from 5 to 8, the three assertions added before the guard (the conventions'
    scan passes), the 3.11 step's node id unchanged, and its comment says what they hold.
    The compiled order test reads the row too
    (`test_the_compiled_model_computes_what_modelx_computes_where_a_total_s_order_shows`).
    The comment above `_benefit_order_row` and the sums test's docstring say where each
    order shows, on which row, and where none does: the exit identity's, which no row of
    the review's making shows, its terms counts of one magnitude, and the gate's, whose
    terms are 0 before the birth. U3c and the rework's R2b fail the sums test at the row,
    `0x1.8000000000001p+17` where `…000p+17` is due. The page says so.
  - *Finding 3* (`11dc647`, `14895f3`, `bd922e0`). `ref_sex` ships as 0.0;
    `ref_mort_rate()` reads `mort_rate_at_age(a, int(ref_sex))`, the one `int` of a double
    the model keeps, a Python int converted back to a C `long long` compiled, once a point,
    the cell being cached, inline in the one cell that reads the sex, where LTC's rework
    read `sub65_age` through a cell of its own for its six readers. `proj_len()`'s refusal
    is unchanged, "ref_sex must be 0, for M, or 1, for F, not 0.5" printing the float, and
    holds in both engines, the compiled model holding the double as set. `DOMAINS` holds it
    at 0.0, 1.0 and the int 1, accepted, and at 0.5, NaN, both infinities and the ints 2
    and −1, refused, each message whole, every refused case run compiled by the refusal
    test, `ref_sex` no longer in `INT_REFERENCES`, `UNHELD` unchanged; the domain test sets
    S's letter, `("M", "F")[int(value)]`, where it compares the twin. A new test,
    `test_every_int_reference_is_a_bound_only_refusals_read`, LTC's, holds every int
    Reference of `Projection`'s but the codes and `idx` to be a bound only `proj_len()`
    reads, and `INT_REFERENCES` to be those and `Data`'s horizon, so that `ref_sex` shipped
    as the int 0 fails in modelx, where only a build would show the cut. The module's,
    `proj_len()`'s and `ref_mort_rate()`'s docstrings, and the page's *Codes*, *The
    surrender charge's parameters, floats*, *No Python call kept but one* and *What it
    refuses*, say so. I1 now fails the domain test at 0.5, "DID NOT RAISE"; the rework's
    R3a, `ref_sex = 0` again, fails the new test in modelx and the compiled refusal test
    on a build of its own.
  - *Finding 4* (`14895f3`). `_zero_to_one`, `comm_init_share`'s cases, gains the int 2,
    refused, "comm_init_share must be a number from 0 to 1, not 2.0"; P2 fails it, "not 2".
  - *Finding 5* (`14895f3`). `DOMAINS` gains `term_age_max` at 121.0, refused, its
    message ending "not 121"; `NOT_ISSUED` gains "an issue age below a bound raised to 1,
    written as a float" (`issue_age_min` 1.0, point 9) and "a 계약자 below a bound raised to
    34, written as a float" (`payer_age_min` 34.0, point 1), each message whole and each run
    compiled too. P3, P4 and P5 fail them, "121.0", "1.0 to 30" and "34.0 to 47".
  - *Finding 6* (`14895f3`). `test_the_insured_s_rate_bound_ends_at_the_last_age_its_cover_reads`
    reads the committed twin of S point 1, the 100세만기 태아 point, male, born in policy
    month 1 (`BORN_FIRST`), as the splice grid's variant 18 is, whose cover reads 만나이 0
    to 99: at the insured's edge over those ages, the largest factor at which every rate of
    them times `mort_be_factor` is at most 1 in the cell's arithmetic, 3.5186830104331768,
    written as the table holds it, the rate at 만나이 100, the month after the frame's,
    times the factor is past 1, and the point projects, 1,201 months, every number finite
    and every check True; one float past the edge it is refused at 만나이 99, the message
    whole. B3 refuses it at the edge, "… past 1 at 만나이 100" (*Departures*).
  - *Finding 7* (`14895f3`, `bd922e0`). `COMPILED_ONLY` gains each cache's key one below
    its first, beside modelx's answer: a code of −1 in each of the nine cells of a code, and
    `sum_assured(-1)`, `neonatal_cost_pp(-1)`, `mort_rate_at_age(40, -1)` and
    `inc_rate_by_age(40, -1)`, each refused in modelx by its own words; and
    `mort_rate_at_age(-1, 0)` 0.0025, `inc_rate_by_age(-1, 2)` 0.00018,
    `waiver_rate_child_by_age(-1)` 0.0004380212, `refund_build_at(-1)` 0.0 and
    `refund_taper_at(-1)` 1.0, the numbers modelx reads at the clamp's foot and the
    progression's first values. Its comment says "either side" of every cache, and the
    page's paragraph names them. The rework's R7a, the mortality's clamp at 0 dropped,
    which no projection reads, fails the compiled refusal test on a build of its own,
    modelx refusing `mort_rate_at_age(-1, 0)` where 0.0025 is due.
  - *Finding 8* (`14895f3`, `bd922e0`, this record). `Data` has 77 cells (*The record
    corrected*); the page's table row reads "the nine reporting cells, a Python object or
    `str`; and the seven engine cells, five of them returning a C `double`, …, each with a
    dictionary for its cache"; the 3.11 floors' comment reads "3.6e-9 and 0.2 won at the
    least on the ten twins (8.4e-9 on the eight whose residual parts)".
  - *Finding 9* (`11dc647`, `bd922e0`). `proj_len()`'s and `inflation_factor()`'s
    docstrings and the page's *What it refuses* say that below an inflation of −1, in a
    month that is not a multiple of twelve, `inflation_factor` and `expenses`, asked on
    their own past the frame's refusal, return a complex number in modelx and raise
    `TypeError` compiled, C's `pow` giving NaN from the negative base, which the M22 guard
    reads as an overflow from a finite base, raising what Python's power returns there, a
    complex number, no exception; that no accepted setting reaches either, `proj_len()`
    refusing the rate first in both engines; and the guard stays as it is.
  - *No number moved.* `ref_sex` 0.0 reads the same row as 0; the formulas that changed,
    `ref_mort_rate()`'s int, compute the same number, and the rest is tests and prose.
    `gen_sec_points.py --check Child_KR_SEC` is current and `gen_sec_fingerprint.py --check
    Child_KR_SEC` reproduces it, on the final tree; the module's fingerprint test, the same
    comparison at 1e-10, passes in each of its runs (*Gate*).
- *Departures and precisions.*
  - *The kept `int` inline in `ref_mort_rate()`,* where LTC's rework made a cell of it:
    `ref_sex` is read by one cell, cached once a point, so the int is formed once a point
    either way, and no cell is added, the counts of the page and the record standing (155
    cells, 139 caching in C). On a build of the final tree (`build_sec_cy.py child`,
    278.8 s, peak 1,452 MiB, one slot), `ref_sex` is `cdef public double`, where the C
    step's was `long long`, the same eight bytes, and a `Projection` ItemSpace is
    2,909,928 bytes, as the page says; `ref_mort_rate()` 0.0011 on the first point, the
    male rate at 40, as before.
  - *The factor of finding 6 at the edge,* 3.5186830104331768, where the review's variant 18
    twin read 3.3722447310230397, a factor inside the same window: the edge is the largest
    factor the ages of cover allow, so that the case holds the bound's last age at both
    sides, accepted at it and refused one float past it at 99, and the month after the
    frame passes 1 at either factor. The row is the committed twin of S point 1 born in
    month 1, its lapse basis the twin's own, where variant 18 is flat: the bound reads the
    mortality alone.
  - *The readers' numbers below the caches written out,* the table's values at the clamp's
    foot, where the entries past the caches assert a float modelx computes (`None`): so
    that a reader reading −1 otherwise than as its clamp does fails, as R7a does.
- *The record corrected* (§6.7, *Record — M8*, for the coordinator's edit):
  - *What exists now*, `Projection`'s References: for "`ref_sex` is a sex's code, 0;
    `ref_age`, `surr_chg_max_coef`, `surr_chg_max_years` and `liability_cycle_mths` are
    floats, 40.0, 20.0, 7.0 and 36.0" read "`ref_age`, `ref_sex`, the 기준연령's sex's
    code, `surr_chg_max_coef`, `surr_chg_max_years` and `liability_cycle_mths` are floats,
    40.0, 0.0, 20.0, 7.0 and 36.0, `ref_sex` read as an int through `int(ref_sex)` in
    `ref_mort_rate()`, the one `int` of a double the model keeps (M8's review, finding 3)".
  - *What exists now*, the cells: for "and the seven engine cells, S's cells of a text or
    a float, …, each with a Python dict for its cache" read "and the seven engine cells, S's
    cells of a text or a float, …, five of them, `basis_param`, `lapse_param`,
    `inc_rate_at`, `refund_build` and `refund_taper`, returning a C `double` and
    `mort_series` and `inc_pivots` an object, each with a Python dict for its cache (M8's
    review, finding 8)".
  - *What exists now*: for "`Data` has 79 cells" read "`Data` has 77 cells".
  - *What exists now*, *Tests*: the doubled bullet "  - - The representation section"
    reads "  - The representation section"; and add: "Since M8's review the module
    collects 1,628, the rework's 15 cases, every one outside the `cython` mark: the three
    sums at an infinite total, the int References' test, the insured's bound at a birth in
    policy month 1, eight domain cases and two of `NOT_ISSUED`".
  - *What exists now*, *Tests*, the representation section: for "the benefit cost on a
    second row of the test's making, `_benefit_order_row`, its seven benefits in S's order
    and the reverse parting" add "and, since M8's review (finding 2), the risk premium on
    the review's row, `_risk_order_row`, its twelve months' benefit costs in S's order and
    the reverse parting"; and for "the total at an infinite total, S point 9's twin at a
    count of 1e308, …" add "and, since the review (finding 1), the risk premium, the
    benefit cost and the exit identity's residual each at its infinity on the review's
    rows".
  - *What exists now*, *Tests*, the module's other changes: for "`ref_sex`'s domain an int
    code, 2 and −1 refused, its message printing the float" read "`ref_sex`'s domain, a
    float since M8's review, 0.5, NaN, the infinities, 2 and −1 refused, its message
    printing the float".
  - *What exists now*, *Shared files*: for "`HELD_BEFORE_THE_GUARD` pins Child's three
    guarded tests, 1, 5 and 5" read "1, 5 and 5, the sums test's 8 since M8's review".
  - *Departures*, *Two code families named for their table*: for "`ref_sex` holds it, an
    int code, its domain refused as an int past 0 and 1, the message printing the float the
    compiled model holds" read "`ref_sex` holds it, a float, 0.0, refused unless it is 0 or
    1, a fraction and a value not finite among it, in both engines, the message printing
    the float, and read as an int through one kept `int` (M8's review, finding 3)".
  - *Faults*: after "19 in all, every one caught" add: "M8's review injected 48 more, of
    which ten passed every test, each a finding of the review's, each failing a test since
    the rework; and U4, the exit identity's months reversed, passes every test, no row of
    the review's making showing that order".
  - *Carried into later products*, the first bullet: for "and the benefit cost's alike, the
    tie's companions the surgery and the hospital benefits" read "the benefit cost's alike,
    the tie's companions the surgery and the hospital benefits; and, since M8's review
    (finding 2), the risk premium's, a point whose first eleven months each pay one small
    입원일당 and whose twelfth pays a cancer diagnosis beside it, the twelve months' sum
    rounding to the diagnosis in S's order and past it reversed. No row the review could
    make shows the exit identity's order"; and add a bullet: "*A sum reaches an infinite
    total wherever an amount or a count it adds can be the largest float,* and each
    compensated loop's finite guard is held there against S's infinity: here the claims
    total at a count of 1e308, the risk premium and the benefit cost at an 입원일당 of the
    largest float, and the exit identity's residual at a count of it (M8's review,
    finding 1)."
- *The rework's faults*, each injected into a copy of the worktree's library, never the
  worktree, run on the tests meant for it, `-x`, one at a time, `python -I`, each with a
  `--basetemp` of its own (`scratchpad/m8r/fault/rfaults.py`, its results `light1.jsonl`
  and `light2.jsonl`): the review's ten that passed every test, each now failing a test
  meant for it, and the rework's own, one for each of findings 2, 3 and 7, each failing a
  test too, the compiled ones on a build of their own copy through `heavy.sh`.
  - *I1*, `ref_sex`'s domain widened to 0 ≤ `ref_sex` ≤ 1, a fraction accepted: the domain
    test at 0.5, "DID NOT RAISE" (41.5 s).
  - *U3c*, the risk premium's months asked in order, then summed from the last down: the
    sums test at the order row, before the guard, `0x1.8000000000001p+17` where
    `0x1.8000000000000p+17` is due, 196608.00000000003 for 196608.0 (1.9 s).
  - *U6*, *U7* and *U8*, each loop's guard dropped, `if c != 0.0:`: the infinite sums
    test's own case, `risk_prem_ann_pp(): nan, S inf`; `benefit_cost_pp(1011,): nan, S inf`
    and in each of the 309 months; `check_exit_total_resid(): nan, S inf` (8.2, 8.9 and
    9.5 s).
  - *B3*, the rate bounds reading the 만나이 a month past the terminal 계약해당일: the
    insured's bound test, the point refused at its edge, "mort_be_factor,
    3.5186830104331768, carries the insured's annual mortality past 1 at 만나이 100"
    (17.3 s).
  - *P2*, `comm_init_share` printed as set: the domain test at the int 2, "not 2" where
    "not 2.0" is due (19.7 s).
  - *P3*, `term_age_max` printed as set in its domain refusal: the domain test at 121.0,
    "not 121.0" where "not 121" is due (50.5 s).
  - *P4* and *P5*, the issue age's and the 계약자's refusals printing the lower bound as
    set: `NOT_ISSUED`'s new cases, "1.0 to 30" and "34.0 to 47" where "1 to 30" and "34 to
    47" are due (7.2 and 7.5 s).
  - *R2b* (finding 2), the risk premium's compensation reading the smaller operand as the
    larger, `if abs(total) < abs(x):`: the sums test at the order row, before the guard,
    `0x1.8000000000001p+17` where `…000p+17` is due (2.2 s).
  - *R3a* (finding 3), `ref_sex` shipped as the int 0 again: in modelx, the int References'
    test, `ref_sex` an int read by `ref_mort_rate` beside `proj_len` (49.8 s); and on a
    build of its own (`ctree_R3a`, 342.6 s, peak 1,453 MiB, one slot), the compiled
    refusal test, whose child raised "ValueError: cannot convert float NaN to integer" in
    `_c_Projection.ref_sex.__set__`, setting `DOMAINS`' NaN on the compiled `long long`,
    which the test now compares as a refusal.
  - *R7a* (finding 7), the mortality's clamp at 0 dropped, `a = min(x, 120)`, which no
    projection reads: on a build of its own (`ctree_R7a`, 339.8 s, peak 1,450 MiB, one
    slot), the compiled refusal test, its one mismatch "compiled only: idx 0:
    mort_rate_at_age(-1, 0): modelx ('raised', 'ValueError: point_id 130: mort_table.csv
    has no rate at 만나이 -1'), not ('ok', 0.0025)", every other compiled-only call of the
    rework's `IndexError` compiled beside modelx's answer.
  - *R2a*, also tried for finding 2, the risk premium summed by Kahan's loop for
    Neumaier's: it passes the sums test, the one it was run against, Kahan's loop giving
    S's bits on every row the test reads, the order row among them, where it too rounds the
    twelve months to H (`0x1.8000000000000p+17`, worked out apart from the model on the
    row's terms). It changes no order, which U3c and R2b hold, but the loop's algorithm,
    where a row would have to part Kahan's sum from Neumaier's, which none of the rule's
    rows asks for (*Decisions asked*, 2).
- *Gate*, each heavy run in a `heavy.sh` slot through `timed_cpu.py` (elapsed, CPU, the
  children's peak RSS, the 1-minute load at start and end), detached so that a slot's wait
  outlasts no tool call, each with a `--basetemp` of its own, removed after; logs in
  `scratchpad/m8r/logs/`. The branch's tip moved to `50c9fa9`, CI's C-step rework and its
  record, while the gate's runs queued: the three commits were rebased onto it, without a
  conflict, CI's lines in `kr_sec_support.py` and `test_compiled_conventions_kr.py`
  merging beside the rework's (CI's pin 29 after Child's 8), as `1d9d35c` → `11dc647`,
  `ca56c91` → `14895f3` and `d4a0490` → `bd922e0`. The one run started before it, the
  splice class's, was stopped by its pid and run again; every run below is on the final
  tree, `bd922e0`, but the two compiled faults' builds, made from copies of the commits
  before the rebase, whose Child files are the final tree's byte for byte.
  - *The `child` shard by default* (`KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=child
    pytest -m cython lifelib/libraries/krlib/tests`), its build included: 15 passed,
    11,750 deselected, in 871.4 s wall, 879.3 s of CPU, peak 2,623 MiB, load 4.1 to 2.1;
    the extremes 288.6 s with the build, the splice grid's C4 192.6 s, the conventions'
    C4 134.0 s, the refusals 84.2 s, every new compiled-only call `IndexError` compiled
    beside modelx's answer; C4 at the infinite totals, the claims' and the three new rows,
    15.4 s; at the three order rows 17.7 s; the stack's warning as at the C step, the cold
    chains on a thread of 320 KiB and not of 256, and on the main thread.
  - *The shard with `KRLIB_SEC_FULL=1`*, its build included: 15 passed in 1,016.6 s wall,
    1,028.3 s of CPU, peak 2,620 MiB, load 1.9 to 2.0; the extremes 281.3 s, the splice
    grid's C4 184.1 s, the floats 130.5 s, the edges 127.6 s; the same stack bracket.
  - *The module by default* (`pytest test_child_kr_sec.py -m "not cython"`): 623 passed,
    993 skipped, 12 deselected, the C step's 608 and the rework's 15, in 911.6 s wall,
    910.2 s of CPU, peak 4,324 MiB, load 2.0 throughout; the committed pass's setup 109.9
    s, the every-state test's 97.4 s, the history's 80.0 s, the decode test 48.8 s, each
    of the rework's cases under 6 s. Past KR6's five minutes as M8's *Decided* 1 records,
    the peak under 4.5 GiB by 284 MiB.
  - *The module by default under pandas 3.1.2* (`ci/venv_pd31`: pandas 3.1.2, numpy
    2.5.5): 622 passed, 994 skipped, 12 deselected, in 800.3 s wall, 799.6 s of CPU, peak
    4,321 MiB, load 2.0 to 2.1, the one skip more the docstring tables' rendering, the venv
    having no docutils; the risk premium's order row reads back under it as written.
  - *The module on the full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`), in two
    parts as the C step ran it, `df -h /` 41 to 43 GB free before each: the splice class,
    `-k TestTheSplice`, in the big slots, 984 passed, 644 deselected, in 4,836.0 s wall,
    4,821.8 s of CPU, peak 5,480 MiB, load 3.5 to 2.1 (the review's 5,414.4 s and 5,481
    MiB); the rest, `-k "not TestTheSplice"`, in one slot, 632 passed, 996 deselected,
    the C step's 617 and the rework's 15, in 1,450.4 s wall, 1,447.0 s of CPU, peak 1,892
    MiB, load 1.9 to 2.1, the full scaling case 194.9 s the slowest; 1,616 in all, every
    case of the module outside the `cython` mark.
  - *Python 3.11*, the conventions' `Child_KR` cases and the floors' scope tests (`-k
    "Child_KR or floors_hold_exactly"`, the big slots): 71 passed, 2 skipped (no
    notes-orientation companion cells), 616 deselected, in 181.1 s, 180.6 s of CPU, peak
    4,946 MiB, load 2.5 to 3.9, the review's 71.
  - *Python 3.11* (`m2/venv311`, 3.11.18), the 3.11 step's three node ids: 1 passed and 2
    skipped at the guard, naming 3.11, in 10.4 s, peak 251 MiB, the sums test's eight
    assertions before it, the risk premium's order row's three among them.
  - *The checks*, on the final tree: `gen_sec_fingerprint.py --check Child_KR_SEC`
    "reproduces its fingerprint", 72.7 s, peak 3,993 MiB, in a slot;
    `gen_sec_points.py --check Child_KR_SEC` current, 32.6 s, peak 1,357 MiB;
    `check_sec_harness.py` exit 0, krlib's copy 149 statements compared, 77 and 96 set
    aside; the scaffolding's dry run 0 files; `doccheck.py` 625 pages, 0 warnings or
    errors, 338.2 s, peak 1,812 MiB; `md_lint.py lifelib/libraries/krlib` 0; the pins'
    scan and the shard list, 2 passed. Each light check ran before the rebase too, the
    same. No CSV was touched, so the names search has nothing to read.
  - *Light runs*, outside the slots, before the rebase: the rework's changed and new tests
    by `-k`, 83 passed in 89.1 s, peak 420 MiB; the floors' scope tests, 5 passed.

**Decisions asked, with recommendations.**
1. *The gate across the rebase* (*Gate*): the tip moved to `50c9fa9` while the runs
   queued; the commits were rebased onto it before any run but the splice class's had
   started, and that one was stopped and run again, so that every run is on the final
   tree, `bd922e0`, but the two compiled faults' builds, made from copies of the commits
   before the rebase, whose Child files are the final tree's byte for byte, the rebase
   changing CI's files and CI's lines alone. Recommended: take them as the gate.
2. *R2a, Kahan's loop for Neumaier's in the risk premium, passes the sums test*
   (*The rework's faults*). It changes the loop's algorithm and not its order or its guard,
   which the rework now holds where each shows; Kahan's loop gives S's bits on every row the
   module reads, the order row among them, and a row parting the two algorithms is of a
   kind no rule of §4 asks for. Recommended: no row for it; the loop is S's `sum`'s,
   written out, as each docstring says, and a review reads it so.
3. *The plan's record* (*The record corrected*): the passages of §6.7's *Record — M8*
   listed above are the coordinator's edit, *Decided* standing as it is.
