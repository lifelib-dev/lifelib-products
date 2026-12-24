# M4's rework (Whole life's C step, the review's findings 1 to 7)

**Review and rework.**
- *The review* (`reviews/M4.md`). A second agent reviewed the C step as it landed by
  fast-forward on `8d6e351`, `ee6f87e` (the costed cut) and `d6fcb20` (the C step), and the
  plan's record of them, `b7c1c7d` (§6.2, *Record — M4*), against the brief and prompt as
  they stood, §4's rules (*Decided at M2*, *at the review of M15* as refined and extended,
  *at the first CI run*), §6.2's *C* list, *Record — M3* with its *Review and rework*, the
  C-step reviews before it, JPLIB-SEC-PLAN.md §4 whole (*Decided at the review of M5* above
  all), M5's review and CI's rework record, and CLAUDE.md's two rules, on the tip
  `b14b942`; and injected 32 faults into copies of its own.
  - It re-derived *no number moved* on 245 rows, 11,467,653 values, the E model (`8d6e351`)
    and this one swept as C4 sweeps, on the committed points, a third of the full grid's
    splices and every future, and 40 rows of its own: every one identical. Every size of
    `spec_sec.py` is the largest argument E reads plus one; the compiled-only `IndexError`s
    are the record's seven; the stack's deepest cold call runs on 248 KiB and not on 244;
    the cut moved what it said. Of the builder's three decisions the first was wrong, the
    second and third stand.
  - Its seven findings: one defect, from the E step, the 보험계약대출 balance carried past
    its draw held to nothing of the value it was drawn against (2, M5's finding 1 on
    WholeLife, in both engines); four gaps in what the tests hold, the claims total's
    order, which shows on an accepted row although the record decided no input could show
    it (1), the residual floors' share (3), WholeLife's twin floor in the conventions (4)
    and the terminal age held by sex on the male side alone (6); a number wrong, the
    recursion need, 2,474 where the record had 2,472, the limit standing (5); and stale
    prose since `13907a2`, C2's tolerance given as 1e-12 (7). 26 of its 32 faults were
    caught; the cut's two, K1 and K2, passed by default as the cut means and were caught
    on the full grid; four, U1, F1, F2 and D5, passed every test. All seven were accepted,
    finding 2 decided as CI's rework takes it: form A alone, form B, a bound by the most
    the draw could have lent, not made, the loan rate not being fixed at issue and no
    ceiling sourced (CI's rework, *Decisions asked* 1, option (a)).
- *How each was closed*, in three commits on `bbc7d0d`, the branch's tip, in the form of
  §6.1's *Review and rework* after *Record — M2*: the model and the sample, the tests, the
  prose. The C step having landed by fast-forward, the clean worktree was brought to
  `39d3dc3` (`git merge --ff-only`), which since the C step holds Cancer's, LTC's and
  Pension's C steps, Immediate's and Medical's C reworks, Child's E rework, the first CI
  run's fixes (pandas 3.1.2's parser, the runner's UTF-8, which `b14b942` gave WholeLife's
  `_run_sec`, and krlib's C2 at 1e-10) and the prose fix `39d3dc3`; the rework was made
  there; rebased onto `4a886d8`, CI's E-step rework and its record, without a conflict,
  those commits changing CI's files and the plan alone, among them CI's loan refusal, the
  form A this rework takes; and onto `2439522`, Child's C step and its record, keeping
  both sides of `test_model_conventions_kr.py`, where Child's floors test and WholeLife's
  scope test each follow Cancer's, the compiled conventions' pins merging alone (Child's
  beside WholeLife's 9); and onto `e07ed25`, CI's C step and its record, keeping, of
  `test_model_conventions_kr.py`, the tip's lines first and the rework's after: CI's
  floor out of the branch where `sum()` compensates, as CI's step moved it to Python 3.11
  alone, with the rework's comment naming WholeLife's scope test after WholeLife's entry,
  and CI's scope test, then WholeLife's, after Child's; the compiled conventions' pins
  merging alone (CI's beside WholeLife's 9); and onto `bbc7d0d`, VA's C-step rework and
  its record, keeping both pins of `test_compiled_conventions_kr.py`, the tip's VA 5 first
  and WholeLife's 9 after, the pins' comment merging with VA's sentence before
  WholeLife's. On the final tree the conventions' six floor scope tests pass on 3.13 and on
  3.11, the pins' tests (2), the rework's own light tests (18) and `check_sec_harness.py`
  pass, the scaffolding's dry run writes nothing, `gen_sec_points.py --check` and
  `gen_sec_fingerprint.py --check` are clean, and `doccheck.py` builds 625 pages with no
  warning (290.2 s, peak 1,803 MiB). Every child of the rework's scripts ran isolated
  (`python -I`), one at a time, none named after a standard-library module, and no test
  file was edited, and no rebase made, while a run of its module was under way.

  | Finding | Commit |
  |---|---|
  | 2 and 5: `proj_len()`'s refusal of a balance from a draw that lent nothing, its docstrings, `Data`'s rule 18's; the sample's need (3 files, +62 −22) | `9d8bacb` |
  | 1, 2, 3, 4 and 6: the tests, the guard's pin, the conventions' scope test (3 files, +323 −59) | `0e7fddf` |
  | 1, 2, 5 and 7: the page, the fingerprint's docstring (2 files, +67 −26) | `6c407f5` |
  | 1, 2 and 5: the record | this record, *The record corrected* below |

  - *Finding 1* (`0e7fddf`, `6c407f5`). The all-total test reads the order row,
    `ORDER_ROW` (the review's row): S point 10's committed twin, issued at the valuation
    date, at a 부활 rate of `1 − 2**-52`, which pandas' default parser reads exactly, and a
    감액 share of `1.3235352765795051e-19`, on a lapse table whose flat basis is 0.12% in
    all three columns (`_order_flat`), with S read on its point 10 at the same columns and
    table (`_order_models`). Every month of its frame is held as every twin's is, each kind
    0 or more and the total its kinds compensated in S's order; then, before the guard,
    the row is accepted (`proj_len()` 792, every check True), its three kinds are each
    above 0 in its 감액 month, `ORDER_MTH`, 179, the total there is the kinds in S's order
    added as `sum` adds them, `0x1.edb4e3df2c749p+18`, and the kinds reversed part from it,
    `0x1.edb4e3df2c74ap+18`, so that the row keeps its power; past the guard, S's
    `claims(t)` in every month of the row by `float.hex`, 179 among them. The test's
    docstring says so where it said no row could show the order. `HELD_BEFORE_THE_GUARD`'s
    pin for the test rises from 5 to 9, the four assertions added before the guard (the
    conventions' scan, 2 passed), the 3.11 step's node id unchanged, and its comment says
    what the four hold. The compiled plain-total case reads the row too, so that C4 holds
    the compiled loop's order (`test_the_compiled_model_computes_what_modelx_computes_where_a_plain_total_parts`).
    U1 now fails the all-total test (*The rework's faults*). The page's *What compiling
    changed* says the order shows, where and why random triples missed it, and that a test
    holds it, in modelx and compiled. The plan's *Departures*, *Term's review* item 4,
    *Faults*, *Decided* 1 and *Carried* are corrected below, and the C brief's "(a total of
    three kinds shows no order, M4)" is the coordinator's to withdraw.
  - *Finding 2* (`9d8bacb`, `0e7fddf`, `6c407f5`). `proj_len()` refuses, in a stretch of its
    own after the loan's limit and before the bonus-date spike, on a 금리확정형 loan point
    valued past its draw (`duration_mth > 12 (loan_year − 1)`), a balance above a won where
    the draw lent nothing: "point_id 11: loan_pp_init, 1000000.00, is carried from the draw
    at policy month-end 12, which lent nothing, the payable value there being 0", CI's
    message. The payable value at the draw's month-end is read as `cv_pp` reads it, but on
    the account the point's basis gives there, `prosp_val_pp(draw)`, the account at the
    draw being history no column carries (the review's form A), and at the top of
    `check_pol_val_prosp`'s tolerance, `12 val_tol max(SA, 1)`, 120 won on the anchor:
    `cv_mult(d) max((prosp_val_pp(d) + tol) sa_factor(d) − surr_chg_pp(d), 0) + bonus_pp(d)`
    (*Departures*, below). On a 금리연동형 point nothing is held. The cases:
    - `NOT_ISSUED` refuses committed row 11, the anchor at 15, drawing in full at year 2
      (`_LENT_NOTHING`, `_LOAN_AT_YEAR_2`), where the 해약공제 exceeds the account by
      561,489.62 won and S's `cv_pp(12)` is 0.0, at ₩1,000,000 and at the float above a won
      (`1.00`), each message whole; the compiled refusal test runs both compiled, as it
      runs every `NOT_ISSUED` case, and the labels' test names the extract's label.
    - `REFUSAL_ORDER` gains the stretch's two boundaries, the loan's limit at 1.5 before it
      and it before the bonus-date spike at 1.5 (row 11 at S point 8's bonus rate, 0.138,
      whose bonus at 납입완료 leaves the value at 12 at 0), and the spike before the
      pipeline (row 29 at that bonus rate, its pipeline short), which the stretch's split
      left unheld; the docstring's list and the page's split the loan's and the bonus's
      bullet in three.
    - `test_a_balance_carried_past_its_draw_is_read_at_the_edges_of_lending_nothing`: row
      11 carrying a won projects, 897 months, every check True; row 12, the anchor at 84
      drawing at year 3 (`_LENT_AT_24`), off a payable value of ₩1,015,152.82, S's
      `cv_pp(24)`, carries ₩1,000,000, within the ₩1,235,235 a cap of 1 lent accrued to 84,
      and projects, 828 months; row 26, the 금리연동형 point at 240, drawing at year 2,
      where the prospective payable value is 0, carries ₩1,000,000 and projects, 612
      months; and the tolerance's top is held at the gap: under `val_tol` at 1.001 of the
      value at which the tolerance meets the 561,489.62 won between the 해약공제 and the
      account at row 11's draw, its ₩1,000,000 projects, every check True, and at 0.999 it
      is refused, message whole.
    - `BEFORE_THE_BOOKS` names the closed forms the refusal reads at the draw's month-end
      before the books, `prosp_val_pp`, `epv_death_acc_mth`, `annuity_due_acc_mth`,
      `surr_chg_pp`, `cv_mult` and `bonus_pp`, each at that one month-end, `LOAN_DRAW`,
      `12 (loan_year() − 1)` on its row, which `_read_before_the_books` now reads off the
      row; the rules test would refuse them otherwise on the splice's loan rows valued
      past their draws.
    - `proj_len()`'s, `loan_pp_init()`'s and `Data`'s rule 18's docstrings say what is held
      and what is not; the page's interface table, `proj_len()`'s list and a paragraph of
      their own, *What a balance is held to*, say that the most a draw could have lent is
      not held, the loan rate of the months since being history and no ceiling sourced,
      and why a 금리연동형 point's balance is held to nothing.
    - B1 to B7, the refusal dropped, read at the prospective account alone, at twice the
      tolerance, after the spike, a won refused, on 금리연동형 points too and a year late,
      each fail a test meant for them (*The rework's faults*).
    - Measured in modelx (`m4r/probe/loan_cases.py`): every committed point projects; row
      11 at ₩1,000,000 and at the float above a won refused, at a won projecting, 897;
      row 12 at year 3 with ₩1,000,000, 828; row 20 at 1.3 times its balance, 612, every
      check True (the most not held); row 26 drawing at year 5 with ₩1,000,000,000, 612.
  - *Finding 3* (`0e7fddf`). The floors' test holds each floor ten times inside its
    check's tolerance, `floor * 10.0 <= tol * (1.0 + 1e-12)`, as Cancer's, Child's, CI's and
    LTC's floors tests bound theirs, beside its floor's equality with `FLOOR_SHARE` of the
    tolerance; `FLOOR_SHARE`'s comment names the test. F1 fails it: on twin 1,
    `check_pols_roll_fwd_resid`, the floor `1.0e-07` and the tolerance `1.0e-07`.
  - *Finding 4* (`0e7fddf`). `test_whole_life_s_floor_holds_exactly_where_sum_compensates`
    in `test_model_conventions_kr.py`, beside Term's, Immediate's, Cancer's, Child's and
    CI's:
    `SUM_COMPENSATES` is `sum()`'s own answer; `WHOLE_LIFE_FLOORS`,
    `{"check_decrement_sum_resid": 1e-11}`, is a tenth of `roll_fwd_tol` read from the
    model's source, to the float's rounding (`1e-10 / 10` being a float above 1e-11,
    `math.isclose` at 1e-15); and `TWIN_FLOORS` holds it for WholeLife exactly where
    `sum()` compensates and not at all where it adds left to right, where T1 holds the
    twins at atol 0. F2 fails it. A comment beside `TWIN_FLOORS` names the test. (CI's
    entry beside it, which the review found unheld the same way, CI's C step, `9eae588`,
    moved to Python 3.11 alone, with a scope test of its own.)
  - *Finding 5* (`9d8bacb`, `6c407f5`). Re-measured on the rework's model, each call cold
    in a child of its own, `python -I`, one at a time (`m4r/recursion/need_bisect.py`, the
    review's, on `need_setup.py`'s export): all 276 calls of the two longest rows, every
    cell of `t` at the last month and the closing time, of a code at every code, of `d` at
    the last two month-ends, of `u` at the last month and of `y` at the issue age, each the
    review's need exactly, 810 s: `pols_exit_cum` at the closing time 2,474 on both rows,
    in the last month 2,472. The refusal of finding 2 reads the value at the draw in
    `proj_len()`, which the pipeline's reader asks at the foot of a 부활 point's count
    chains, so a third row was measured (`need_setup3.py`): S point 1's longest cover, the
    waiver and the 부활 on, its loan at year 2, restated by the generator at month 13, past
    its draw: 138 calls, the deepest `pols_exit_cum` at its closing time, 2,448, its frame
    13 months shorter (436 s). The sample's own run needs 236, failing at 235 on point 3's
    draw (`sample_bisect.py`). So the need is 2,474 and the limit, four times it, 9,896,
    rounded up to the thousand, 10,000, stands. `sample_sec.py`'s comment lists the
    measured needs at the closing time and the last month, the in-force row's and the
    sample's, and the page's *What a compiled run needs* says 2,474.
  - *Finding 6* (`0e7fddf`). `TABLE_EDGES` carries each case's points with their frames
    and, where a terminal age moves, `Data.omega_age()`, M then F: the male rate of 1 at
    114, in order and reversed, reads point 4, a woman issued at 30, at 1,032 months beside
    point 1 at 900 and asserts `[114, 115]`; and a case of its own writes the female rate
    of 1 at 114 and reads point 4 at 1,020 and point 1 at 912, `[115, 114]`. D5 fails all
    three: `[114, 114]` where `[114, 115]` is due, and the women carried past their own
    terminal age.
  - *Finding 7* (`6c407f5`). The page's first paragraph of *The compiled model* and
    `test_the_phase_1_fingerprint_is_reproduced`'s docstring give C2's tolerance as
    1e-10, as `39d3dc3` made the other modules say.
  - *No number moved.* `gen_sec_points.py WholeLife_KR_SEC --check` ("the generated files
    are current", 6.4 s) and `gen_sec_fingerprint.py WholeLife_KR_SEC --check` ("reproduces
    its fingerprint", 20.5 s, peak 1,480 MiB) are clean on the rework's first commits and
    again on the final tree, `6c407f5`; the formula that changed, `proj_len()`, refuses more
    and computes nothing else, and every committed point projects.
- *Departures and precisions.*
  - *The payable value at the draw read at the top of the prospective check's tolerance,*
    where the review's form A read it at the prospective account. The account at the draw
    is history; `proj_len()` already accepts a carried account within `12 val_tol max(SA,
    1)` of the prospective value, so an account at the draw within the same tolerance is
    one the model accepts, and a draw where the 해약공제 and the account stand within it of
    each other may have lent: the refusal is held to the draws that lent nothing at every
    account the tolerance allows, the payable value rising with the account. On the
    review's cases the outcome is the same, the gap at row 11's draw being 561,489.62 won
    against a tolerance of 120; the edges test holds the top at the gap, a thousandth
    either side, and B2 and B3 fail it. The tolerance is read as `max(..., 0)`, so that a
    negative `val_tol`, which every check then fails, does not take the value below the
    prospective account and name a draw that lent as one that lent nothing.
  - *The spike before the pipeline,* a boundary of `proj_len()`'s list the split of the
    loan's and the bonus's stretch made, has a row of its own.
- *The record corrected* (§6.2, *Record — M4*, for the coordinator's edit):
  - *What exists now*, `sample_sec.py`: for "a recursion limit of 10,000, four times the
    export's measured 2,472, the deepest cold call, `pols_exit_cum` in the longest cover's
    last month, rounded up to the thousand" read "a recursion limit of 10,000, four times
    the export's measured 2,474, the deepest cold call, `pols_exit_cum` at the longest
    cover's closing time, rounded up to the thousand".
  - *Departures*, "The claims total is the one sum, and its order shows on no row": read
    "*The claims total is the one sum, and its order shows on a row of the test's own
    making.* ... The total is Neumaier's loop, Term's form, whose result is the plain sum
    with its two additions' exact errors added back, the same in every order wherever
    those errors sum to a float: it parts only where a kind lies near or below half an ulp
    of the total, beside a rounding tie, which none of 6,400,000 random triples met and an
    accepted row does (M4's review, finding 1): S point 10's twin at a 부활 rate of
    `1 − 2**-52`, a 감액 share of `1.3235352765795051e-19` and a flat lapse basis of 0.12%,
    in its 감액 month `0x1.edb4e3df2c749p+18` in S's order and `…74ap+18` reversed. The
    all-total test holds the order there (`ORDER_ROW`), and the plain sum on
    `PLAIN_POINT`."
  - *Term's review, read against this step*, 2: for 2,472 and "four times 2,472" read
    2,474, `pols_exit_cum` at `t = proj_len()`, which C4's full sweep evaluates, the last
    month's 2,472, every cell the closing time reads bisected (M4's review, finding 5).
    Item 4: for "three terms never show it" read "`ORDER_ROW` shows it, and the all-total
    test holds the loop's order there, in modelx and compiled (M4's review, finding 1)".
    Item 5: "the terminal ages by sex on a table whose male terminal age moves to 114"
    gains "and, since M4's review (finding 6), whose female terminal age does, each read
    by a man and a woman".
  - *Carried into later products*, for "*A three-term compensated total shows no order,*
    ... rather than searching for one" read "*A three-kind compensated total shows its
    order* where a kind lies near or below half an ulp of the total beside a rounding tie,
    which random draws do not meet: search rows of the test's own making, at extreme shares
    `Data` accepts (M4's review, finding 1; JPLIB-SEC-PLAN.md §4, *Decided at the review
    of M5*)."
  - *Faults*: "38 were caught, and the claims total's order passes every test, as it must"
    and "*The total's order reversed.* Passes every test ..." read: the order reversed
    passed every test at M4, a gap, and fails the all-total test since the rework.
  - *Measured*, *The recursion need*: 2,474 at the closing time, 276 calls (the rework's
    810 s and the review's 1,271 s), beside the record's 42.
  - *Decided* 1 is reversed: the order shows on an accepted row, and a test holds it there.
- *The rework's faults*, each injected into a tree of its own made from a copy of the
  rework's tree (`m4r/fault/rework_faults.py`, hard links to the copy but for the file it
  edits, never the worktree), run on the tests meant for it, one at a time, under `python
  -I`, the light ones outside the slots and U1 in one (`results.json`): the review's four
  that passed every test, now each failing a test meant for it, and seven of the rework's
  own on the new rule, each failing too. The light ones ran twice, on a copy taken before
  the commits and on one of `1072c56`, the commits before their last two rebases, whose
  WholeLife files are the final tree's, with the same outcome; U1 on the
  first, whose claims loop and all-total test are the final tree's.
  - *U1*, the claims total's loop reversed, `REDUCTION` down to `DEATH`: the all-total
    test, before its guard, the order row's 감액 month, "point 10, t = 179:
    505555.5604964389, the kinds' sum 505555.5604964388", `…74a` where `…749` is due, the
    one month of every committed point, twin and row apart; the infinite total's test
    passing, an infinity either way (81.7 s, peak 3,312 MiB, after 5,264 s in the
    queue). A probe on the same tree (`m4r/probe/order_on_tree.py`) gives the total
    `0x1.edb4e3df2c74ap+18` there, and on the rework's `…749p+18`, S's.
  - *F1*, `FLOOR_SHARE` at 1.0: the floors' test, `(1, 'check_pols_roll_fwd_resid',
    1.0e-07, 1.0e-07)`, the floor at its tolerance (1.9 s, 147 MiB).
  - *F2*, WholeLife's `TWIN_FLOORS` at 1e-9: the conventions' scope test, the entry
    `{'check_decrement_sum_resid': 1e-09}` where `WHOLE_LIFE_FLOORS`' 1e-11 is due (0.6 s).
  - *D5*, the terminal age of both sexes from the male rows: the table edges' test, all
    three terminal-age cases, `[114, 114]` where `[114, 115]` is due (9.8 s, 196 MiB).
  - *B1*, the balance's refusal dropped: `NOT_ISSUED`'s two cases, "DID NOT RAISE",
    `REFUSAL_ORDER`'s row before the spike and the edges test's refused side (10.8 s).
  - *B2*, the value read at the prospective account alone, the tolerance's margin
    dropped: the edges test, row 11's ₩1,000,000 refused at 1.001 of the gap (8.2 s).
  - *B3*, the margin at twice the tolerance: the edges test, "DID NOT RAISE" at 0.999 of
    the gap (7.9 s).
  - *B4*, the stretch after the bonus-date spike: `REFUSAL_ORDER`, the spike's message
    where the balance's is due (3.4 s).
  - *B5*, a won refused, the bound strict: the edges test, "loan_pp_init, 1.00" refused
    (2.5 s).
  - *B6*, a 금리연동형 point's balance held too: the edges test, row 26's ₩1,000,000 refused
    (4.8 s).
  - *B7*, the value read a year late, at the anniversary after the draw: `NOT_ISSUED`'s two
    cases, `REFUSAL_ORDER`'s row and the edges test (9.8 s).
- *Gate*, each heavy run in a `heavy.sh` slot through `timed_cpu.py` (elapsed, CPU, the
  children's peak RSS, the 1-minute load at start and end), one at a time; logs in
  `m4r/logs/`:
  - *The module by default* (`pytest test_whole_life_kr_sec.py -m "not cython"`), on the
    rework's commits before their rebase onto `4a886d8` and the reflow of four lines, which
    change no file the module reads: 410 passed, 467 skipped, 13 deselected, in 465.4 s,
    CPU 466.3 s, peak 3,720 MiB, load 2.12 to 2.63; the C step's 403 and the rework's
    seven, the order row and the infinite total among the all-total test's own. Past KR6's
    five minutes as *Decided* 2 records, the all-total test the dearer by its order row.
  - *The `whole_life` shard by default* (`KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=whole_life
    pytest -m cython lifelib/libraries/krlib/tests`), its session's build included, on
    `89512b6`, before the rebase onto CI's C step: 16 passed, 11,646 deselected, in
    401.1 s, CPU 411.5 s, peak 3,277 MiB, load 4.07 to 2.27. The compiled refusal test,
    every `NOT_ISSUED` and `REFUSAL_ORDER` case compiled, the balance's two and the three
    new rows among them, message for message, 53.1 s; C4 on the plain-total point and the
    order row, 4.1 s; C3's typing 101.7 s,
    the build compiling the new stretch, whose locals Cython infers each one type, as the
    C step's lesson asks (`tol` a double as the account rule's below it). The stack's
    warning as at the C step: the cold chains ran on a thread of 256 KiB and not of 192.
  - *The module on the full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`), on
    `89512b6`, before the rebase onto CI's C step, which changes no file the module reads
    but CI's block of the harness: 877 passed, 13 deselected, in 1,163.7 s, CPU 1,166.1 s,
    peak 4,020 MiB, load 1.93 to 2.96; the C step's 870 and the rework's seven. The rules
    test, its `BEFORE_THE_BOOKS` reading `LOAN_DRAW` off each row, passes on every splice
    row of the grid, the loan rows valued past their draws among them; the all-total test
    34.8 s.
  - *Python 3.11* (`m2/venv311`, 3.11.18), the 3.11 step's two node ids, on `89512b6`:
    the guard's test passed and the all-total test skipped at its guard, naming 3.11
    ("Python 3.11's sum() adds floats left to right ... the rest was held"), after its
    nine assertions, the order row's four among them; 1 passed, 1 skipped, 59.6 s, peak
    3,320 MiB.
  - *The module by default under pandas 3.1.2* (`ci/venv_pd31`: Python 3.13.18, pandas
    3.1.2, numpy 2.5.5, modelx 0.33.0), on `2471d1e`, before the rebase onto VA's
    rework: 409 passed, 468 skipped, 13 deselected, in 325.2 s, CPU 326.2 s, peak 3,713
    MiB, load 3.48 to 3.66.
    The one skip more than under 3.0.5 is the docstrings' parse, docutils being absent
    from that venv, as the review found; every other test passes as under 3.0.5: the
    order row's lapses are paid in its 감액 month, so its 부활 rate, `1 − 2**-52`, read back
    below 1, and the balance at the float above a won is refused, so it read back above
    1, under either parser.
  - *The shard on the full grid* (`KRLIB_SEC_FULL=1`), its build included, on `2471d1e`,
    before the rebase onto VA's rework: 16 passed, 11,695 deselected, in 1,031.0 s, CPU
    929.7 s, peak 3,291 MiB, load 3.77 to 6.52; C4 over the splice grid's 434 rows in
    chunks of ten 550.4 s, the compiled refusal test 84.2 s; the stack's warning the
    default run's.
  - *Python 3.11*, the conventions' WholeLife cases (`-k "WholeLife or whole_life"`), on
    `2471d1e`: 67 passed, 2 skipped (no notes-orientation companion cells), 619
    deselected, in 295.7 s, CPU 181.6 s, peak 4,373 MiB, load 8.47 to 6.21:
    `WholeLife_KR_SEC`'s and `WholeLife_KR_S`'s cases, T1 at atol 0 on every twin, the
    review's 66 and the new scope test, which on 3.11 holds WholeLife's floor absent.
  - *krlib's suite without the SEC modules*, `--big`, once, on `2471d1e`, before the
    rebase onto VA's rework, which changes VA's files and one pin of the compiled
    conventions (`pytest -m "not cython" lifelib/libraries/krlib/tests
    --ignore-glob='*test_*_kr_sec.py'`): 2,493 passed, 21 skipped, 31 deselected, in
    2,747.0 s, CPU 2,476.4 s, peak 7,563 MiB, load 4.33 to 3.15, the conventions' new
    WholeLife scope test and the pins' tests among them.
  - *The checks*: `gen_sec_points.py WholeLife_KR_SEC --check` current, 6.4 s, and
    `gen_sec_fingerprint.py WholeLife_KR_SEC --check` reproduced, 20.5 s, peak 1,480 MiB,
    on each tree; `check_sec_harness.py` exit 0; the scaffolding's dry run 0 files;
    `doccheck.py` 625 pages, 0 warnings, on the final tree, `6c407f5`, 290.2 s, peak 1,803
    MiB (and on `89512b6`, 251.3 s, and on the first commits, 303.1 s).
  - *Light runs*, outside the slots: the rework's own tests by `-k` (18 passed, 4 skipped
    on the full grid, 25.3 s, peak 283 MiB), and again on Python 3.11 (26.2 s); the
    conventions' floor scope tests on 3.13 and on 3.11, four on the first commits and six
    on the final tree, each passing; the compiled conventions' static tests that read the
    guard's pins, 2 passed, on each tree.

**Decisions asked, with recommendations.**
1. *The payable value at the draw read at the top of the prospective check's tolerance*
   (*Departures*), where the review's form A read it at the prospective account alone.
   Recommended: accept it. The refusal then refuses only what no account the model accepts
   could have lent against, and refuses the same on every case the review measured; read
   at the prospective account alone, it would refuse a balance S's own rounding of the
   account could have carried, wherever a draw falls where the account and the 해약공제
   stand within the tolerance of each other.
2. *The plan's record* (*The record corrected*): the passages of §6.2's *Record — M4*
   listed above, and *Decided* 1 reversed, are the coordinator's edit; and the C brief's
   "(a total of three kinds shows no order, M4)" its to withdraw, later C steps reading it.
3. *The gate's runs before the last rebases*: the module by default and on the full grid,
   the shard by default and the 3.11 node ids ran on the rework before the rebase onto
   `e07ed25`, whose changes reach no file they read but CI's block of the harness and the
   conventions' other entries; the module under pandas 3.1.2, the shard on the full grid,
   the 3.11 conventions and krlib's suite on `2471d1e`, before the rebase onto `bbc7d0d`,
   VA's rework, which changes VA's files and VA's pin alone; and on the final tree,
   `6c407f5`, the checks that rebase can reach: the pins' tests, the floor scope tests on
   both Pythons, the rework's own light tests, the harness, the scaffolding, the number
   checks and the docs. Recommended: take them as the gate, the heavy queue having run
   four to ten deep for the rework's whole run, each heavy run a slot's wait of up to an
   hour and a half.

