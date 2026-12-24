# M6's rework (Critical illness's C step, the review's findings 1 to 9)

**Review and rework.**
- *The review* (`reviews/M6.md`). A second agent reviewed the C step as it landed by
  fast-forward, `9eae588` on `2439522`, and the plan's record of it, `e07ed25` (§6.3,
  *Record — M6*, with its *Decided* items), against the builder's brief and prompt, §4's
  rules (*Decided at M2*, *at the review of M15* as refined and extended, *at the first CI
  run*), §6.3's *C* list, *Record — M5* with its *Carried* and its *Review and rework*,
  the C-step reviews before it, JPLIB-SEC-PLAN.md §4 whole (*Decided at the review of M5*
  and *of M8* above all), WholeLife's C-step review and CLAUDE.md's two rules; and
  injected 47 faults into copies of its own.
  - It found no projected number wrong and no defect. It re-derived *no number moved* on
    250 rows, 13,924,157 values, the E model (`4a886d8`) and this one swept as C4 sweeps:
    every value identical but 229,852 of the decrement sum's, apart by at most 1.7e-15 of
    a life, the record's one number moved, and that number right, `CI_KR_S`'s `sum` to
    the bit on every twin where `sum` compensates. The sizes are each E's largest argument
    plus one; the stack's deepest cold call runs on 240 KiB, 80 under K22's 320; T1
    compares every cell S has at every key it caches.
  - Its nine findings: six gaps in what the tests hold, five with a fault passing every
    test it reaches (the decrement sum's finite guard, 1; the cohort loops' order between
    their four blocks, 2; the carried cohorts' totals, plain sums whose order shows on
    committed rows, and the causes' total, 3; the compiled-only list stopping short of the
    caches' near ends and of the codes below 0, 4; each sex's terminal age held on the
    male side alone, 5; `ci_cover_end_age` at its least value, 0, 7); one claim false as
    written, that the splice grid's core reaches every branch the full grid does, four
    branches reached by no compiled comparison (6); one number wrong, the export's
    recursion need, 2,507 where the record had 2,505, the limit standing (8); and small
    prose (9). Of its 47 faults 36 were caught, one is equivalent and ten passed every test
    they reached: G1 (with its runs G2 and G2i), U5, U6, U8, U9, O1, O2, N2, D1 and E1. Of
    the builder's decisions: take the costed cut; C4 on the core stands, with three rows
    added; the decrement sum's last bits are right.
  - Every finding was accepted, each as the review recommends, with the coordinator's
    decisions: finding 1's row, the anchor at 13 at 1e308 policies and as many post-CI
    lives, in the infinite-total test and its compiled C4; finding 2's block row, and a
    search of up to two hours for a row holding the blocks carried and formed since,
    or the order stated unheld with its reason; finding 3 on point 10 or 11 and the
    causes' total at an age where they part; finding 4's calls below every cache and
    every code below the codes, and `NOT_HELD`'s codes among the compiled refusal cases;
    finding 5 as WholeLife's rework did; finding 6's three rows in the core unless they
    added more than 60 s to the default run, and the four branches named in `IN_FRAME`;
    finding 7's two cases; finding 8 measured as the review did, the limit standing; and
    the costed cut of the C step's *Departures* 11, S's sums on the anchor's and the loan
    point's twins by default, the other seven on the full grid, the refusals' labels and
    the infinite totals staying in the default run.
- *How each was closed*, in three commits, in the form of §6.1's *Review and rework* after
  *Record — M2*: the model and the sample, the tests, the prose. The C step and its record
  being ancestors of the branch's tip, the clean worktree was brought to `5a634b5` and
  then to `1692de8`, LTC's C-step rework and its plan commit (`git merge --ff-only`), on
  which the rework was made; and rebased onto `3fe6c7c`, Pension's C-step rework and its
  plan commit, before the gate's last runs, without a conflict: in the shared files the
  tip's lines and the rework's sit apart, `test_compiled_conventions_kr.py`'s pins
  Pension's 7 and CI's 29, their comment Pension's sentences and then CI's, and
  `kr_sec_support.py` Pension's spec comment beside CI's `_CI_CODED` comment. Every child
  of the rework's scripts ran isolated (`python -I`) but the repository's tools, which
  import their siblings, none named after a standard-library module, and no test file was
  edited while a run of its module was under way. The gate's first runs and the faults ran
  on a snapshot of the commits as first made on `1692de8`, `cf104ed` (each fault on a copy
  of it); the two last commits were then made again, to rewrap six prose paragraphs whose
  edits had left them ragged, two of the module docstring, the sums test's, the compiled
  refusal test's, and two bullets of the page, `git diff --word-diff` showing no word
  changed; and once the rework was rebased, the snapshot was brought to the final tree,
  `b31bdab`, its twelve files that differ, Pension's and the rewrapped among them, while no
  run used it, so that the gate's last runs ran on it (*Gate* names each run's tree). The
  rework's light tests, the collection (1,001 tests not compiled), the pins' test, the
  conventions' seven floor scope tests on 3.13 and 3.11, `check_sec_harness.py`,
  `md_lint.py`, the scaffolding's dry run and `doccheck.py` ran again on the final tree.

  | Finding | Commit |
  |---|---|
  | 8 and 9: `ci_rate_at_age`'s docstring; the sample's need (2 files, +21 −14) | `ec5f1ec` |
  | 1 to 7 and 9, and the cut: the tests, the pin, the also's comment (3 files, +779 −199) | `dc545d1` |
  | 1 to 5, 7 and 8: the page (1 file, +87 −51) | `b31bdab` |
  | 6, 8 and 9: the record | this record, *The record corrected* below |

  - *Finding 1* (`dc545d1`). `_infinite_total_rows()` gains committed row 10, the anchor at
    13, at `INFINITE_LIVES`, 1e308 pre-CI policies, its 23 cohorts' counts scaled to as
    many lives in all, every column finite, beside the twins of S points 1 and 7 at 1e305.
    `test_each_sum_is_s_sum_at_an_infinite_total` then holds the row's `pols_exit_cum` in
    each of its 839 months, by `float.hex` and by `repr`, to the months' exits from
    `t_entry()` added as `sum` adds them from 3.12, written out with its finite guard
    (`_prefixes`), and asserts the count on the books infinite and the carried error not
    finite in some month: the exits' running sum overflows at month 578, and the error is
    minus infinity in the 261 months from there, where `pols_exit_cum` is `inf` and the
    guard dropped makes it NaN. It rests on no `sum` and runs on any Python (24.3 s, peak
    1,171 MiB, the whole test). The compiled infinite-total C4 takes the row with the
    others, so the compiled guard is held there too; the page's *What compiling changed*
    says a total past the largest float keeps its error unadded, the decrement sum's
    among them. G1 now fails the infinite test (*The rework's faults*).
  - *Finding 2* (`dc545d1`, `b31bdab`). The loops' terms are taken in their four blocks
    (`_payable_blocks`, `_death_ci_blocks`, `_in_order`), and the order rows are four
    (`_order_rows`), each read under `ORDER_REFS`, a `lapse_ci_factor` of 0:
    - `ORDER_LABEL`, the review's: the order row's second cohort, 1 − 2⁻⁵³ of the lives, a
      감액 cohort paid at month-end 3, so that `Data` reads it first. At `t = 0` each loop is
      `0x1.0000000000001p+30` (payable) and `+28` (post-CI deaths), its terms in `CI_KR_S`'s
      order added as `sum` adds them, and parts from the terms reversed and from its full
      blocks taken before its 감액 ones (`…0000p`): U6 and U9.
    - The search for the blocks carried and formed since, inside CI cover, after
      `t_entry()`, as the order row was found (§4's lesson: rows at extreme accepted inputs
      and tables that let the order through; `m6r/order/`, about forty minutes). A
      row's entrants take one of the three roles where they are counted exactly: a
      `ci_adj` of 10⁶ caps the projection's CI rate at 1, the pricing basis untouched, so
      every pre-CI life accelerates in month 0 and the entrants are the pre-CI count, a
      power of two; with no death (`mort_adj` 0) and no post-CI surrender, the post-CI
      survival is exactly 1. An incidence of 1 written in the table would do as much for
      the entrants but moves the pricing's reserve, the floor with it, below 0 past the
      year: refused as a design. In Neumaier's loop the order `[A, B, F]` parts from `[F,
      A, B]`, `F` the entrants' term, `F = 2^(m−53) (1 + φ)`, where `A = 2^m (1 − 2⁻⁵³)` and
      `B = 2^(m−53) (1 − φ) + 2^(m−106)`, for every `φ` in `(0, ½]`, and for `φ` above ½
      neither a structured family (eight `A`s near a power of two, 70 `B`s, 17 offsets, at
      three scales, on 4,000 mantissas) nor 200,000 random pairs on each of 40 mantissas
      found a pair that parts (`order/family*.py`): so the row sets `F`'s mantissa, and
      the counts `A` and `B`.
    - `FORMED_LABEL`: the anchor at 24, its pre-CI count 2⁻⁵², carried full cohorts at
      labels 13 to 15 of 2⁻²⁰⁰ at 1,000 won, below the floor, and of 1 − 2⁻⁵³ and `FORMED_B`
      at 2²⁵ won: at `t = 1` the payable residual is `0x1.0000000000001p+25` in `CI_KR_S`'s
      order and `…0000p+25` with the full cohorts formed since first (U5). Every term is a
      product of exact floats, no libm call, but the 2⁻²⁰⁰ cohort's, its count times the
      floor, 200 binades below the rest: moved by a million ulps, a factor of 2 or a half,
      it leaves both sums as they are (`order/perturb.py`), so the row shows the order on
      every platform.
    - `DEATHS_LABEL`: the post-CI deaths' terms carry the month's post-CI mortality, `1 −
      (1 − q')^(1/12)` by the platform's `pow`, wherever a cohort formed since stands
      above the floor, which is early in the policy, where `q'` is below 1 (a `q'` of 1
      there is refused), and the floor near the end of cover stands above every formed
      nominal; so no row of exact rates shows that loop's order. The row's loan and its
      two carried counts are solved on the platform the test runs on
      (`_deaths_order_row`): the anchor at 35 at the same CI rate and a pre-CI count of
      2⁻⁵⁰, a loan carried from a draw at year 2 at a loan rate of 0, two full cohorts at
      labels 13 and 14 at a nominal of the loan plus 2²⁴; a provisional read gives the
      survival, the mortality, the floor and the entrants, which the carried cohorts do
      not move; the first whole loan from the floor up, in steps of 9,973 won, at which
      the entrants' `φ` lies in `(1/16, 7/16)` and two counts that pandas' parser reads
      back exactly give `A` and `B` is the row. On this machine it is a loan of
      12,270,277 won (counts 2.5455567801251817 and 1.5594384690814983e-16) where the probe
      stepped by 10,007, and the deaths at `t = 1` are `0x1.0000000000001p+13` in
      `CI_KR_S`'s order and `…0000p+13` with the entrants first (U8). The test asserts the
      counts read back, the loop run and both sums.
    - `REDUCED_LABEL`, beyond the review's ask: S point 4's twin, all, at a 50%
      acceleration, restated at 6 as `FORMED_LABEL` is at 24, its month-0 entrants every
      pre-CI life and all 감액 (the share 1 exactly), carried 감액 cohorts at labels 3 to 5:
      at `t = 1` the payable residual is `0x1.0000000000001p+26` and `…0000p+26` with the
      감액 cohorts formed since first (the rework's R2). The 80% point's entrants' `φ` is
      0.79, past ½; the 50% point's 0.12.
    - Unheld, stated in the sums test's docstring and on the page: where the 감액 cohorts
      formed since stand against the full blocks, and the post-CI deaths' two 감액 blocks
      against each other. A month forms a 감액 cohort in a first policy year alone, where
      only an all point's 감액 share is exact, 1, a breast point's being libm's; an all
      point forms and carries no full cohort there, its full cohort in a first year being
      refused, and a loan lends from month-end 12 on. No fault the review injected moves
      them.
    - Each row is accepted, every check True, under pandas 3.0.5 and 3.1.2
      (`order/check_rows.py`, the sums test's order-row part alone); the compiled
      order C4 takes the four rows under `ORDER_REFS`. The 17 assertions added before the
      guard raise the sums test's pin from 12 to 29 (`test_compiled_conventions_kr.py`,
      its comment saying why), the 3.11 step's node id unchanged. The page says the loops'
      order is held block by block in modelx and compiled, and what is not, and why.
  - *Finding 3* (`dc545d1`, `b31bdab`).
    `test_the_carried_totals_and_the_causes_total_add_in_s_order` holds, on the committed
    rows where each shows (`CARRIED_TOTALS`), `pols_if_ci(t_entry())` on point 11, the
    무해지 point at 98 (`0x1.fa4acab0169f3p-7`, reversed `…9ecp-7`), and
    `resid_nom_total_pp(t_entry())` on point 10, the anchor at 13 (`0x1.9b5d333432388p+15`,
    reversed `…38ap+15`), each against its terms added from 0 in the companion's order by
    `float.hex`, and the terms reversed parting; and the anchor's `ci_rate_base(0)`, at its
    issue age, 40, where the five causes part (`0x1.6cd697fcb6748p-9`, reversed
    `…747p-9`), against S's order likewise and against `CI_KR_S`'s own `ci_rate_base(0)` by
    `float.hex`. It rests on no `sum` (0.2 s light). Point 10's count and point 11's
    nominal total show no order; point 12, the anchor at 211, shows both. The
    page's *What compiling changed* names the two carried totals and the causes' as plain
    sums of the model's own, in `CI_KR_S`'s order, beside `sum`'s three.
  - *Finding 4* (`dc545d1`, `b31bdab`). `COMPILED_ONLY` gains, on the extract's first row,
    a call at −1 of every cache the spec sizes but `t`'s, which `net_cf(-1)` held already:
    `pols_if_at(-1, 0)`, `claims(-1, 0)`, `pols_ci_in(-1, 0)` (each 0.0 in modelx),
    `pol_val_pp(-1)` and `annuity_due(-1)` (0.0), `lapse_rate_base(-1)` (0.09, the first
    year's), `accel_benefit_pp(-1, 0)` (80,000,000.0), `mort_rate_at_age(-1)`,
    `ci_rate_at_age(-1, 0)` and `pols_if_ci_init(-1)` (refused by name); and every cell of
    a code at the code −1, the three of a month and a code, the label's two and the cause,
    each refused by modelx as a code it does not take. `_refusal_cases` takes `NOT_HELD`'s
    codes inside their caches, the timings 4 and 5 and the month's flags 2 and 5, on the
    extract's first row, so that the compiled refusal test compares each with modelx's
    message, and the `NOT_HELD` test's docstring, "refused alike in both engines", holds as
    written. `test_the_compiled_only_calls_meet_every_cache_below_and_every_code_outside`,
    with no compiler, reads the spec's caches and `PARAM_CELLS` and holds `COMPILED_ONLY`
    to a call below every cache and at the code −1 of every cell of a code, and each code
    `NOT_HELD` asks to the compiled refusal cases inside its cache and to `COMPILED_ONLY`
    outside it (0.9 s). The page's *What it refuses* says a key below a cache raises
    `IndexError` compiled, as one past it does, naming the calls.
  - *Finding 5* (`dc545d1`). `TABLE_EDGES` carries each case's points with their frames
    and, where a terminal age moves, `Data.omega_age()`, M then F: the male rate of 1 at
    109, in order and reversed, reads point 2, the anchor cell female, at 852 beside point
    1 at 840, `[109, 110]`; and a case of its own writes the female rate of 1 at 109,
    point 2 at 840 and point 1 at 852, `[110, 109]`. D1 fails all three (*The rework's
    faults*).
  - *Finding 6* (`dc545d1`). Measured first, as the coordinator asked: the three rows'
    T2 cases, by default, on a snapshot, `point25-d60` 22.3 s, `point25-k1` 12.5 s and
    `point26-d1` 10.8 s, 45.6 s in all (46.7 s with the session, peak 1,354 MiB, load 2.1
    to 2.6), the guards test's one future row more and the records' readers adding
    about a second: under 60 s, so the rows joined the core. `CORE_SPLICES` gains
    ("derived", 25, 60) and ("derived", 26, 1), `CORE_FUTURES` (25, 1), each with what it
    is there for, and `IN_FRAME` names the four branches: "a one-year 납입기간's lapse in
    payment, at the curve's target" (`lapse_rate`'s `m <= 1`), and the post-CI deaths
    paid cohort by cohort taking a carried 감액 cohort's, a 감액 cohort's formed since and
    a full cohort's formed since nominal above the floor (`_cohort_by_cohort`,
    `_formed_above_floor`, a running greatest nominal of the cohorts formed, by flag, read
    once a row and cleared by `_branches`). Probed on the three rows
    (`m6r/probe/reach4.py`): (25, 60) reaches the carried 감액 and the formed full, (25, 1)
    the formed 감액 and the formed full, (26, 1) the one-year lapse. The module docstring,
    the reach test's and the splice C4's say what the predicates hold, coarser than the
    model's branches, and that the core reaches each the full grid does; the compiled C4
    on the core takes the three rows (*Gate*). R6 shows the rows' power (*The rework's
    faults*).
  - *Finding 7* (`dc545d1`). `test_ci_cover_end_age_at_its_least_value_is_read`, two
    cases (`CI_COVER_AT_0`): at 0 the anchor's twin projects its 852 months, its CI cover
    ending at policy month 0 and no life accelerating, every check True; and the anchor
    at 13, point 10, is refused by its cohorts past CI cover, "point_id 10:
    ci_cohort_sec.csv carries a cohort paid at policy month-end 13, past CI cover, which
    ends at policy month 0", the message whole. The refusal joins the compiled refusal
    cases, and so the labels' test on the extract. E1 fails both.
  - *Finding 8* (`ec5f1ec`, `b31bdab`). Measured as the review measured it, on the export
    of the model read on `_longest_rows` (`m6r/recursion/`, the review's
    `depth_m6.py` and `limit_search_m6.py` taken whole): every cell the last month and the
    closing month-end read, and every cell of `d` and `u` at the last two month-ends or
    months, on all three rows, each called cold in a child of its own under a profile
    hook, 774 calls, 21 of them raising, 429 s, peak 76 MiB; the deepest eight bisected
    from a script's top level, 31 s: on the early draw `check_loan_roll_fwd_resid(1152)`
    2,507 (2,506 raises), at 1,151 2,505, `loan_pp(1152)` 2,503 and `loan_pp(1151)`
    2,501; `pols_exit_cum` at the frame's close 2,356 on each row, `ci_surv(1152)` 2,354:
    the review's figures, each the profile's depth plus 1. The sample's own calls, its
    body run on an export of the committed model at each limit, bisected: 210, 209
    raising. So 4 × 2,507 = 10,028 and the limit, 11,000, stands. `sample_sec.py`'s comment
    and the page's *What a compiled run needs* read 2,507 and 2,503, at the closing
    month-end on the early draw, which reads the loan at the month-end past the frame.
  - *Finding 9* (`ec5f1ec`, `dc545d1`). `kr_sec_support.py`'s comment above `_CI_CODED`
    says the entrants are read at both flags in every month of the frame, outside cover
    too, by `check_accel_complement_resid`, and by C4's full sweep in the month after the
    frame, so that the also's flags add no key the sweep did not compare.
    `ci_rate_at_age`'s docstring says refusing an unknown cause at every age is this
    model's rule (§6.3, *Record — M5*, *Departures* 21), where `CI_KR_S` returns 0.0 above
    `ci_cover_end_age` at any cause and raises only inside cover. The record's line count
    and claims are corrected below.
  - *The cut* (`dc545d1`). `_twin_points()` is `TWIN_POINTS`, S points 1 and 7, by default,
    and S's nine with the variants on the full grid; the all-total and sums tests compare
    S's own bits past the guard there, what rests on no `sum` staying on every committed
    point, the order rows and the infinite totals. The refusals' labels and the infinite
    totals stay in the default run.
  - *No number moved.* The model's code is as it was, its one change a docstring:
    `gen_sec_points.py CI_KR_SEC --check` and `gen_sec_fingerprint.py CI_KR_SEC --check`
    are clean (*Gate*).
- *Departures and precisions.*
  - *The post-CI deaths' order row solved at run time* (finding 2): a row whose terms all
    rest on exact floats cannot show that loop's carried and formed blocks, so the test
    builds the row from the model's own rates on the platform it runs on, and asserts what
    it read. It reads the model twice, about four seconds.
  - *The order rows at extreme accepted inputs*: a `ci_adj` of 10⁶ and a `mort_adj` of 0 on
    the rows, a `lapse_ci_factor` of 0 on their model, counts from 2⁻²⁰⁰ to 2.5 and a
    pre-CI count of 2⁻⁵²; each is inside `Data`'s rules and the References' domains, and
    every check closes on each row.
  - *A fourth order row*, `REDUCED_LABEL`, for the 감액 blocks carried and formed since,
    which the review did not ask for: it narrows what is unheld to the 감액 cohorts formed
    since against the full blocks, for which no exact row exists.
  - *The compiled refusal cases gained the cover at 0*: finding 7's refusal, compiled
    beside modelx's, message for message.
  - *A structural test of the compiled-only list* (finding 4): the list's completeness is
    held without a compiler, so a cache added later without its call below fails in
    seconds on every leg.
- *The record corrected* (§6.3, *Record — M6*, for the coordinator's edit):
  - *What exists now*, *The module*: for "from 8,140 lines to 10,923" read "to 10,925"
    (M6's review, finding 9), now 11,499 since the rework.
  - *Departures* 3: for "The row (`_order_row`) carries four full cohorts ... in the
    labels' order and one ulp less reversed" add "Since M6's review (finding 2), four rows
    (`_order_rows`): the order row's second cohort a 감액 cohort at month-end 3, each loop
    parting with its full cohorts first; and rows at `t = 1` holding the full cohorts
    carried before those formed since, in the payable residual exactly and in the post-CI
    deaths on counts solved on the platform's rates, and the payable residual's 감액
    cohorts carried before those formed since; the 감액 cohorts formed since against the
    full blocks unheld, no row of exact rates showing it."
  - *Departures* 10 and *Decided* 2: for "The core reaches every branch the full grid
    does, which the reach test holds" read "The core reaches every predicate of the reach
    test the full grid does; M6's review found four branches only the full grid reached,
    since named among the predicates and reached by three rows added to the core,
    (25, 60), variant 25 issued a month on and (26, 1), 45.6 s of the default run."
  - *Departures* 11 and *Decided* 1: the cut is taken: S's sums on the anchor's and the
    loan point's twins by default, the other seven on the full grid.
  - *Carried into later products*, *A loop over a companion's cohorts*: add "and its
    blocks' order on rows that carry each block, the month's entrants counted exactly
    where the CI rate is capped at 1 by its lever, and solved on the platform's rates
    where a term carries libm's (M6's review, finding 2)". *The deepest export recursion
    can be the loan's*: for 2,505 read 2,507, at the closing month-end, which reads the
    loan past the frame. *The flags' cache shares the codes' width*: for "C4's also asks
    it at both flags in every month, which the E step's also did not" read "the model
    reads it at both flags in every month, outside cover too, by
    `check_accel_complement_resid`, and C4's full sweep in the month after the frame".
  - *Measured*, *The export's recursion*: every cell of `d` and `u` at the last two on all
    three rows, 774 calls; `check_loan_roll_fwd_resid(1152)` on the early draw 2,507,
    `loan_pp(1152)` 2,503; so 4 × 2,507 = 10,028, the limit 11,000.
  - *Faults*: the review's ten that passed (findings 1, 2, 3, 5 and 7) are caught since the
    rework (*The rework's faults*, below).
- *The rework's faults*, each injected into a tree of its own made from a copy of the
  commits' tree as first made, `cf104ed`, by hard links but for the file it edits, never
  the worktree (`m6r/fault/inject_r.py`, the review's edits verbatim from its
  `inject_m6.py`), run on the tests meant for it, one at a time, `python -I`, outside the
  slots under an RSS guard of 1,950 MiB (`m6r/fault/results.json`):
  - *G1* (with its runs G2 and G2i), the decrement sum's error added back when not
    finite: the infinite totals' test, "t = 578: pols_exit_cum nan, the exits inf", in
    each of the 261 months (35.3 s, peak 1,187 MiB). On its own review run, the decrement
    test, whose committed exits stay finite, it passes as it must (25.0 s); G2's run, the
    bits tests' comparisons on the committed points and twins, is finite too, and the
    infinite test is its catch.
  - *U5*, the payable residual's full cohorts formed since before those carried:
    `FORMED_LABEL`'s sum `0x1.0000000000000p+25` where `…0001p+25` is due (2.8 s).
  - *U6*, the payable residual's full cohorts before the 감액 ones: `ORDER_LABEL`'s (2.5 s).
  - *U8*, the post-CI deaths' full cohorts formed since before those carried:
    `DEATHS_LABEL`'s 8,192.0 where an ulp more is due (5.6 s).
  - *U9*, the post-CI deaths' full cohorts before the 감액 ones: `ORDER_LABEL`'s (3.1 s).
  - *O1*, the carried count summed from the last: the carried totals' test on point 11
    (2.1 s). *O2*, the carried nominals from the last: point 10 (1.5 s). *N2*, the five
    causes from the last: the anchor's `ci_rate_base(0)` (2.2 s).
  - *D1*, each sex's terminal age from the male rows: `TABLE_EDGES`' three terminal-age
    cases (18.2 s).
  - *E1*, `ci_cover_end_age` at 0 refused: both cases at 0, point 10 refused by the domain
    where its cohorts' refusal is due (1.9 s).
  - The rework's own, one for each of findings 2, 4 and 6:
    - *R2*, the payable residual's 감액 cohorts formed since before those carried:
      `REDUCED_LABEL`'s (7.6 s).
    - *R4*, `COMPILED_ONLY` without its call below the `j` cache: the compiled-only list's
      test, `['j']` (1.2 s).
    - *R6*, the post-CI deaths' carried 감액 cohorts paid at the floor alone, in that loop:
      T2 on (25, 60), "result_cf: column 'claims_death_ci' ... S 0.006885420561670917,
      SEC 0.0" among eight cells apart (49.8 s); and the same tree on the core's six loan
      rows before the rework, (11, 252), (12, 1,020), (22, 60), (13, 61), (20, 60) and 13
      issued 13 months on, passes, 6 passed (124.8 s, peak 1,482 MiB): only the rows added
      reach it.
- *Gate*, each heavy run in a `heavy.sh` slot through `timed_cpu.py` (elapsed, CPU, the
  children's peak RSS, the 1-minute load at start and end), one after another in three
  lines, the big runs and two of the others, on one snapshot: `cf104ed` for the runs that
  started before the rebase, the final tree but for the wrapping of six paragraphs and
  Pension's files, and from 15:30 the final tree, `b31bdab`, each run's tree named; each
  pytest run with a `--basetemp` of its own, removed after; logs in `m6r/logs/`:
  - *The `ci_insurance` shard by default* (`KRLIB_REQUIRE_CYTHON=1
    KRLIB_CYTHON_SHARD=ci_insurance pytest -m cython lifelib/libraries/krlib/tests`), its
    session's build included, on `cf104ed`: 15 passed, 11,727 deselected, in 927.2 s, CPU
    939.7 s, peak
    3,564 MiB, load 2.19 to 2.05; the C step's 630.5 s, the splice C4 on the core 351.4 s
    with its three rows more (233.7 s), the compiled refusal test 199.9 s with its five
    cases and 16 compiled-only calls more (130.3 s), the order C4 on its four rows 22.6 s
    (2.3 s), the infinite-total C4 14.6 s (8.4 s), the rest at the C step's times and up to
    a third over, the machine shared with five others. The stack's warning as at the C
    step: the cold chains ran on a thread of 256 KiB and not of 192, and on the main thread.
  - *The module on the full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, `--big`),
    on `cf104ed`: 1,001 passed, 12 deselected (the compiled tests), in 6,476.3 s, CPU 6,369.4 s, peak
    5,446 MiB, load 4.41 to 2.20, inside the `sec_kr` job's 150 minutes, in one run, the
    disk at 40 GB free; the review's 996 and the rework's five, the reach test asking the
    full grid's rows the four new predicates among them. The slowest the C step's: the
    every-state test 1,529.4 s, the all-total test 553.2 s with its twins' fixture 146.3 s,
    the sums test 163.2 s.
  - *The shard on the full grid* (`KRLIB_SEC_FULL=1`), its build included, on `cf104ed`:
    15 passed in
    942.3 s, CPU 955.8 s, peak 3,545 MiB, load 2.01 to 2.05, inside the `cython_kr` job's
    hour (the C step's 674.3 s); the splice C4 on the core 366.5 s, the refusals 170.2 s;
    the stack's warning the default run's.
  - *Python 3.11* (`m2/venv311`: Python 3.11.18, pandas 3.1.2, modelx 0.33.0), the 3.11
    step's three node ids, CI's, on `cf104ed`: the guard's test passed and the all-total and sums tests
    skipped at the guard, naming 3.11 ("Python 3.11's sum() adds floats left to right ...
    the rest was held"), after their 7 and 29 assertions, the four order rows', the
    deaths row solved on 3.11's own rates, among them: 1 passed, 2 skipped, in 100.5 s,
    CPU 100.9 s, peak 3,738 MiB. And the order rows' part alone on 3.11, outside the slots:
    every assertion held.
  - *The module by default* (`pytest test_ci_insurance_kr_sec.py -m "not cython"`), on
    `cf104ed`: 490 passed, 511 skipped, 12 deselected, in 1,206.2 s, CPU 1,198.7 s, peak
    4,382 MiB, load 2.85 to 2.46, two other agents' heavy runs beside it: the C step's 482
    and the rework's eight. Each of the C step's slowest tests ran 8 to 45% over its time
    in the C step's 888.9 s run, on the same code, so the machine's share sets the total.
    What the rework moved, test by test: the all-total test 30.7 s, where it took 87.1 s,
    S's sums on two twins (the cut); the sums test 22.0 s, the four order rows read in it;
    the three rows added to the core, `point25-d60` 28.1 s here and 45.6 s for the three
    alone at a load of 2; the infinite totals' test 30.0 s with its 1e308 row (19.5 s).
  - *`gen_sec_points.py CI_KR_SEC --check`*, on `cf104ed`: "the generated files are
    current", 40.4 s, CPU 40.5 s, peak 2,210 MiB.
  - *The module by default under CI's pandas* (`ci/venv_pd31`: Python 3.13.18, pandas
    3.1.2, numpy 2.5.5, modelx 0.33.0), on `b31bdab`: 489 passed, 512 skipped, 12
    deselected, in 1,150.2 s, CPU 1,147.4 s, peak 4,378 MiB, load 2.10 to 3.10. The one skip
    more than under 3.0.5 is the docstrings' parse, docutils being absent from that venv,
    as the review found; every other test passes as under 3.0.5, the order rows' counts read
    back exactly under that parser too and the deaths row's solved there.
  - *`gen_sec_fingerprint.py CI_KR_SEC --check`*, on `b31bdab`: "CI_KR_SEC reproduces its
    fingerprint", 60.7 s, CPU 60.5 s, peak 2,538 MiB.
  - *The conventions' CI cases on Python 3.11* (`-k CI_KR`, `--big`), on `b31bdab`: 66
    passed, 2 skipped (no notes-orientation companion cells), 621 deselected, in 323.2 s,
    CPU 332.4 s, peak 7,092 MiB, load 2.02 to 2.00: T1 on the nine twins with the 3.11
    floors among them, the review's counts. The conventions' CI cases on 3.13 and the
    compiled conventions' static tests, queued beyond the gate's list, were withdrawn
    from the big line's queue behind two other agents' runs; the pins' test among the
    latter passed on the final tree outside the slots (*Light runs*).
  - *The checks*, on `cf104ed` and again on the final tree, `b31bdab`:
    `check_sec_harness.py` exit 0 (krlib's harness against uslib's: 149 statements
    compared, 77 and 96 set aside as each library's own); `md_lint.py
    lifelib/libraries/krlib` 0; the scaffolding's dry run, 0 files; `doccheck.py`, 625
    pages, 0 warnings or errors, outside the slots, 431.5 s, CPU 340.6 s, peak 1,806 MiB,
    and on the final tree 352.4 s, CPU 345.0 s, peak 1,801 MiB.
  - *CLAUDE.md*: no CSV changed; the 84 publishers and products `sources.md` cites,
    searched case-insensitively in the product's six CSVs (`bin/names_search.py`): no hit.
    No krlib test reads another library's file.
  - *Light runs*, outside the slots: the rework's own light tests (the carried totals, the
    compiled-only list, the cover at 0, `TABLE_EDGES`, the sample's and the spec's,
    `NOT_HELD`: 25 cases, all passed, peak 361 MiB), the infinite totals' and the labels'
    tests (24.3 s and 30.8 s, peak 1,171 MiB), the order rows' part under pandas 3.0.5 and
    3.1.2 and on Python 3.11, and the four predicates on the three rows; and on the final
    tree, `b31bdab`, the rework's light tests again, the collection (1,001 tests not
    compiled), the compiled conventions' pins test (1 passed) and the conventions' seven
    floor scope tests, Pension's new one among them, on 3.13 and on 3.11 (7 passed each).

**Decisions asked, with recommendations.**
1. *The post-CI deaths' order row solved at run time* (*Departures*). Recommended: accept
   it. Its loan and counts follow the platform's own `pow`, so it shows the order on
   Windows and macOS as on Linux, where a row fixed on Linux could show none there; the
   alternative is to state that loop's carried and formed blocks unheld, as its 감액 blocks
   are.
2. *The blocks left unheld*: the 감액 cohorts formed since against the full blocks, in
   both loops, and the post-CI deaths' 감액 blocks against each other. Recommended: accept,
   with the reason the test and the page state; a row for them would rest on a breast
   point's libm share, solved at run time as `DEATHS_LABEL` is, if a later review wants it.
3. *The gate's runs on `cf104ed`*: the shard by default and on the full grid, the module
   by default and on the full grid, the 3.11 node ids and the points check ran before the
   rebase onto `3fe6c7c` and the rewrapping, whose changes reach no file those runs read
   but Pension's lines of the shared files and the wrapping of six paragraphs; the pins'
   and the floor scope tests that read Pension's lines, the harness check and the docs ran
   again on the final tree, and the module under pandas 3.1.2, the fingerprint and the
   3.11 conventions ran on it. Recommended: take them as the gate, each heavy run a slot's
   wait of up to two hours.
4. *The plan's record* (*The record corrected*): the passages of §6.3's *Record — M6*
   listed above are the coordinator's edit.
