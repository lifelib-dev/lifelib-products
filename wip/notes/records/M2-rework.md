# M2's rework (Term's C step, the review's findings 1 to 10)

**Review and rework.**
- *The review* (`reviews/M2.md`). A second agent reviewed the C step's commit as it landed,
  `df94277`, and the record as `c3ebc9a` gives it, against the plan (§0, §2, §4, §5, §6.1
  with its *C:* list, *Record — M1* and its review, §7), the brief, the prompt,
  JPLIB-SEC-PLAN.md §4 whole with its *Record — M2*, USLIB-SEC-PLAN.md D11, and CLAUDE.md's
  two rules, and injected 33 faults into copies of its own.
  - It re-derived *no number moved* on 794 rows, 9,412,586 values, the committed points,
    the full splice grid twice, 86 rows of its own, the extremes, the capped rows, the rows
    counting no policy and the anchor past the caches: all identical but the blank
    premium's 198 rows (R8); the twins on two Pythons; every size of `spec_sec.py`; every
    `**` against the frame's domains; the stack; and the declarations. No number the model
    projects is wrong; one in the record is (finding 2).
  - Its ten findings: one defect in what the engines compute (1), five gaps in what the
    tests hold (3 to 7), three in the record and prose (2, 8 and 9) and one for the plan
    (10, the orchestrator's, decided: the floors at a tenth of the checks' tolerance). 27
    of its faults were caught, three of them by the compiled refusal test alone; six, U1,
    U2, D3, D4, M1 and M2, passed the default module, the conventions' Term cases, the full
    grid and the compiled shard alike, under findings 3 to 6.
- *How each was closed*, in three commits on `d1ee7aa`, the branch's tip, in the M1
  rework's form: the model and the sample, the tests, the prose. The C step having landed
  by fast-forward, the worktree was brought to `f7938af` (`git merge --ff-only`), and the
  rework, made there, rebased onto `000584b` and then `d1ee7aa`, each a change to the plan
  alone (§6.2's M3 finding; §4's floor rule where its two conditions part, which Term's
  floors meet: a tenth of 1e-12 lies 1,800 times above the larger parting). The heavy gate
  runs were cut off twice, by the container's restart and by the user's pause, and each was
  run again.

  | Finding | Commit |
  |---|---|
  | 1, the waiver's monthly rates off a waiver point, and 2, the sample's limit | `706a680` |
  | 1's cases, 3 to 7, the tests, and 10, the 3.11 floors | `9ab66ef` |
  | 8, prose, and the page for 1, 2, 7 and 10 | `22c4368` |
  | 9, the record | this record |

  - *Finding 1* (`706a680`, `9ab66ef`, `22c4368`). `wop_inc_rate_mth()` and
    `wop_rec_rate_mth()` answer 0.0 off a waiver point before their rates are read, as
    `reinstate_rate_eff()` does off a reinstatement point: `proj_len()` holds the two rates
    to 0 to 1 on a waiver point alone, no formula reads either cell off one, and C4's full
    sweep evaluates every parameterless cell on every point, where at 1.5 each was a
    complex number in modelx and NaN compiled. `Term_KR_S` computes them on waiver points
    alone, so T1, the splice and the fingerprint moved nothing; on the committed points the
    incidence rate moved from 6.669e-5 to 0.0 on exactly the 16 points without the waiver,
    and the recovery rate, 0.0 at the shipped rate of 0, stayed 0.0. Two cases hold it:
    `test_a_waiver_rate_past_1_moves_no_point_without_the_waiver`, on the committed points
    at both rates 1.5, the two cells the float 0.0, every check True and both reports the
    shipped model's on each point without the waiver, and each waiver point refused by
    `proj_len()` naming the rate; and the compiled C4 case at those rates on the points
    without the waiver. The page's departures gain the two cells.
  - *Finding 2* (`706a680`, `22c4368`). The export's need, every cell the last month reads
    that opens the count's chain bisected called cold (`m2/rework/recursion/need_bisect.py`,
    the review's script on this tree's export), is the review's to the cell: `pols_maturity`
    1,754 on the 세만기 point from 19 to 90, now and 120 months on, the count at `AFT_DECR`
    and the decline 1,752, the total and the roll-forward residual at `proj_len()` 1,750,
    the residual in the last month 1,747, the waived count and the expenses 1,746, the count
    carried into the month after 1,744, the count's head and the cash residual 1,742,
    `net_cf` and the commissions 1,740, the waived share 1,717 and the pool 1,682; on the
    갱신형 point `pols_maturity` 1,514 and `net_cf` 1,500. The guard of finding 1 moved
    none. The sample's comment names them and its limit is 8,000, four times 1,754, 7,016,
    rounded up to the thousand; the page's *What a compiled run needs* says so, the cold
    `pols_maturity` beside `net_cf` on the stack (240 KiB ran, 232 not, as `net_cf`), and
    the waived share on the 갱신형 point at about 64 to 72 KiB, where this record had 64 and
    the review's bracket 72 and not 64.
  - *Finding 3* (`9ab66ef`). `test_the_all_total_is_s_total_at_an_infinite_total`: on S
    point 1's twin at a count of 1e305, which `Data` accepts, the death claim is infinite in
    all 240 months and `claims(t, ALL)` is `Term_KR_S`'s `claims(t)`, the infinity, by
    `float.hex` and `repr` in each, on any Python (it passes on 3.11 too: S's `sum` gives
    the infinity either way); and C4 on the row, compiled.
  - *Finding 4* (`9ab66ef`). The all-total test reads the review's row, `ORDER_ROW`:
    variant 12 restated at 239 by the generator under `SPLICED_REFS`, on a mortality table
    whose accidental rate is its rate, read under `SPLICED_REFS` and `ORDER_REFS`
    (`mort_be_factor` 1.4760408385737431, `accel_take_up` 9.833586427267934e-30). Its four
    kinds paid are asserted non-zero, every check True, the total S's order written out,
    8,614,438.72515917, and the reverse asserted to part from it, 8,614,438.725159168;
    all before the guard, so `HELD_BEFORE_THE_GUARD` pins the test's four assertions. And
    C4 on the row, compiled.
  - *Finding 5* (`9ab66ef`). `test_each_premium_anchor_is_its_own_form_s_and_sex_s`, on a
    premium table whose four anchors are published cells differing in issue age and term
    form by form and sex by sex (`MOVED_ANCHORS`: the male 순수보장형 at (50, 20), the female
    at (60, 10), the male 만기환급형 at (30, 20), the female at (50, 20)): every element of
    `Data`'s three anchor arrays is its own form's and sex's anchor, read from the table as
    written, none of the issue age's or the term's arrays equal to its forms swapped, its
    sexes swapped or its transposition; every twin of S's points and the variants is priced
    as S prices it, `prem_rate_mth` to 1e-12 in every month (on Python 3.11, where S's mean
    adds left to right, the two part in their last bits, which the sums test holds); the
    extension prices twins off the 순수보장형 anchors of both sexes and the female
    만기환급형's, asserted; and some twin's premium moved from the committed twin's. No twin
    reads the male 만기환급형 anchor, which the arrays' elements hold.
  - *Finding 6* (`9ab66ef`). `MODULE_RATES` refuses `accel_prognosis_months` and
    `lapse_be_factor` at the int -1, each message whole, "not -1.0", which the compiled
    refusal test compares; its comment says each Reference has a case written as an int.
  - *Finding 7* (`9ab66ef`, `22c4368`). `COMPILED_ONLY` names
    `check_pols_roll_fwd_resid(973)` and `check_lapse_pool_resid(973)`, inside the `t`
    cache, which read 974, past it, modelx's 0.0 beside each; the refusal test's docstring
    and the page's *What it refuses* name them.
  - *Finding 8* (`22c4368`). `premium_mth_pp_k`'s docstring gives the kept `int` of a
    double its paragraph: the one call into Python a projection cell makes outside its
    refusals, exact at every finite value, raising as modelx raises at an infinity, once a
    cycle, the cell being cached by `k`.
  - *Finding 9* (this record). The default module's runs, each with its load, are below
    (*Measured*): it stands at KR6's edge, past five minutes in two of its three runs here,
    at loads of 2.4 to 3.2, beside other agents' heavy runs and none of this agent's.
  - *Finding 10*, decided by the orchestrator (§4, *Decided at the review of M15*, extended
    at the review of M9: the rule takes every residual a check holds), closed in
    `9ab66ef`: on Python 3.11 Term's two residuals are floored at 1e-13, a tenth of their
    checks' 1e-12 (`roll_fwd_tol` times one life on a twin), against the 5.51e-17 and
    4.34e-19 measured; `TERM_FLOORS_3_11` follows; and the floors' scope test holds each
    floor to a tenth of `roll_fwd_tol`, read from the model's source, on every Python, as
    well as to where `sum()` adds left to right. On 3.11 T1 passes with them (Term's
    conventions, 38 passed and 1 skipped). The page's two sentences say so.
  - *No number moved.* `gen_sec_points.py --check Term_KR_SEC`: "the generated files are
    current"; `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint".
    The E-to-C sweep on the committed points (`m2/sweep.py`, `m2/compare.py`, the E model
    as M1's review left it against this one): 299,128 values compared, all identical but
    the blank premium's 12 (R8) and `wop_inc_rate_mth()` on the 16 points without the
    waiver, 6.669112361223917e-05 at E and 0.0 here (finding 1); the keys either side lacks
    as the C step's record has them. Nothing else moved.
- *The rework's faults*, 9, each injected into a copy of the final tree (`m2/fault/tree`,
  refreshed from the worktree), never into the worktree, and run against the tests meant to
  catch it. All 9 were caught:
  - *The review's six, re-run as it wrote them* (`m2/rework/review_faults.py`, its fault
    list read from `review/M2/faults/faults.py`):
    - U1, the total's finite guard dropped: the infinite-total test, `nan` where S's
      `claims(t)` is `inf` in all 240 months;
    - U2, the total summed from `LAPSE` down: the all-total test, the order's row at
      8,614,438.725159168 where S's order gives 8,614,438.72515917;
    - D3, `prem_anchor_term_y` filled with the forms swapped: the anchors test,
      `term_y[pure, F]` 20 where the anchor's is 10, and twin 20's rate 346,931.32 where S's
      is 193,407.19;
    - D4, `prem_anchor_issue_age` transposed: the anchors test, `issue_age[pure, F]` 30
      where the anchor's is 60, and the twins' rates apart;
    - M1, the prognosis's refusal printing it as set: the module-rate test, "not -1" where
      the message is "not -1.0";
    - M2, the lapse factor's "0 or more" refusal printing it as set: the same, "not -1".
  - *The rework's own* (`m2/rework/own_faults.py`):
    - R1 and R2, each monthly waiver rate unguarded: the waiver test, the rate
      `(0.0882874246099088-0.244292648305074j)` on every point without the waiver;
    - R3, the 3.11 floors at the checks' own 1e-12: the floors' scope test, on Python 3.13.

**Measured.** On the shared 4-CPU machine (2.10 GHz), Python 3.13.18, gcc 13.3.0, modelx
0.33.0, modelx-cython 0.1.0, other agents' heavy runs beside every run; each figure
`scratchpad/bin/timed.py`'s:
- *The default module* (finding 9), `-m "not cython"`, 458 passed, 333 skipped and 14
  deselected, run alone of this agent's runs:

  | Run | Time | Peak | Load, start to end |
  |---|---|---|---|
  | 1 | 301.8 s | 1,173 MiB | 2.67 to 3.02 |
  | 2 | 321.2 s | 1,152 MiB | 2.75 to 3.22 |
  | 3 | 287.2 s | 1,152 MiB | 2.37 to 3.15 |

  With the C step's own runs, 214.9 s at 4 to 4.7, 240.4 s at 4.7 to 4.4 and 406.3 s at 5.3
  to 6.1, and the review's 339.6 s at 3.2 to 5.3 and nine of its fault runs at 228.1 to
  299.4 s, the module stands at KR6's edge: past five minutes under load, and inside the
  hour's spread of it at a quiet one. The rework added about 23 s: the anchors test 11.8 s,
  the order's row in the all-total test about 5 s, the waiver test 4.8 s, the infinite total
  0.6 s and the module rates' two int cases 0.8 s. The next cut would move to the full grid
  the module-rate cases but each Reference's refused float and its int case (49.3 s now,
  about 35 s saved), dropping from the default run each range's accepted edges and its
  second refused value; or the all-total and sums tests' comparisons on the variants' twins
  (21.0 and 18.0 s now, about 20 s saved), dropping by default the bits on the eleven
  variants while keeping them on S's points and the order's row. Neither is made here: that
  is the orchestrator's call under KR6 and §4's rule for a module at J6's edge.
- *The export's recursion need*, bisected on this tree's export: 667.4 s, peak 101 MiB, at a
  load of 1.5 to 9.0; every figure the review's (finding 2).
- *The review's six faults*: 248.5 s in all, the module-rate runs 64 s and 75 s, the
  others 4 to 40 s.

**Gate**, on the rework's tree, each heavy command in its own `heavy.sh` call: the module on
the full grid and the `toolchain` shard on `22c4368`'s, the rest before the last rebase on
`4884925`'s, which differs from it in the plan alone, no test reading the plan; after that
rebase the two `--check`s and `md_lint.py` again:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=term_life python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 17 passed, the C step's 14 and the rework's three
  compiled cases, in 8 min 52 s (532.2 s), its peak 1,188 MiB, at a load of 2.1 to 3.9; the
  stack test's chains ran on 256 KiB to 2,048 and not on 64 to 192, and on the main
  thread. With `KRLIB_SEC_FULL=1`: 17 passed, in 7 min 50 s (470.1 s), its peak
  1,223 MiB, at a load of 4.8 to 1.4, the splice grid's C4 131.6 s; the same stack
  bracket.
- The `toolchain` shard, by default and with `KRLIB_SEC_FULL=1`: 1 passed, each, in 56.4 s
  and 65.5 s, its peak 382 MiB.
- The module by default, `-m "not cython"`: 458 passed, 333 skipped and 14 deselected, in
  three runs (*Measured*). On the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`:
  791 passed and 14 deselected, in 6 min 56 s (416.4 s), its peak 1,140 MiB, at a load of
  4.1 to 4.4.
- krlib's whole suite without the SEC modules, `-m "not cython"`, one `--big` run, since the
  rework changes two shared files, the conventions and the compiled conventions: 2,278
  passed, 17 skipped and 4 deselected, in 24 min 51 s (1,491.0 s), its peak 6,999 MiB, at a
  load of 4.3 to 2.0.
- `test_compiled_conventions_kr.py` without a compiler: 38 passed, 3 deselected, 11.5 s.
- `gen_sec_points.py --check Term_KR_SEC`: "the generated files are current" (6.3 s);
  `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint" (11.4 s).
- `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 47 set
  aside.
- `doccheck.py`: 609 pages and 0 warnings or errors, in 5 min 39 s (338.9 s), its peak
  1,803 MiB; `md_lint.py` over krlib 0; `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run` 0 files.
- Python 3.11 (`m2/venv311`): Term's conventions cases and the floors' scope test, 38 passed
  and 1 skipped (the notes-orientation companion), T1 holding the 1e-13 floors; the three
  guarded tests by node id, 1 passed and 2 skipped at the guard naming 3.11, in 80.8 s,
  the all-total test's four assertions, the order's row among them, held before it; and
  the rework's three unguarded tests, the infinite total, the anchors and the waiver, pass
  there too.
- No CSV changed, so no names search on the inputs was due; the 78 terms of term life's
  `sources.md`, NFKC-normalised and case-insensitive, in the 532 lines the rework adds, find
  none.

**Carried.** Nothing new for later products beyond the findings, which the plan's §4 rules
already state: a cell a frame's refusal guards on one kind of point answers before its
input is read on every other (finding 1's form); the recursion need bisected on every cell
the last month reads that opens a chain; a total held at infinity and on a row where its
order shows; an input-keyed array held on a table whose keys differ by every index; every
Reference a refusal prints with a refused case written as an int; and every cell inside its
cache that reads past another's in the compiled-only list.
