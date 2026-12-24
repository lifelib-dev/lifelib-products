# M14's rework (LTC's C step, the review's findings 1 to 6)

**Review and rework.**
- *The review* (`reviews/M14.md`). A second agent reviewed the C step's commit as it landed,
  `194a354`, and the record as `93de93f` gives it (§6.6, *Record — M14*), against §4's
  rules it was built under (each *Settled by* and *Decided at* item, *Decided at M2*, *at
  the review of M15* as refined and extended, *at the first CI run*), the C-step reviews
  before it, JPLIB-SEC-PLAN.md §4 whole and its *Record — M14*, and CLAUDE.md's two rules,
  and injected 40 faults into copies of its own.
  - It re-derived *no number moved* on 24,122,835 values, the record's counts exactly (the
    committed points, 2,137,881, and the full splice grid's three pairs, 21,984,954), every
    key on one side alone the record's; E's engine cells at every argument E cached, 129,043
    values, and E's run-off and parameters against this model's `av_ratio_m` and `Data`
    numbers, 89,199; and the twin map on S's nine points, 693,560 values, bit for bit but
    142 apart by design. The declarations, the ItemSpace's size, the sample's reach and own
    need, the codes, the floors and every `**` are the record's. No number the model
    projects is wrong.
  - Its six findings: one defect in what the compiled model refuses (1, `sub65_age` and
    `dementia_wait_mths`, computation parameters, shipped as int References, so that a
    fraction modelx refuses runs compiled at its cut, against JPLIB-SEC-PLAN.md §4,
    *Settled by Term's C step*); three gaps in what the tests hold (2, seven References a
    refusal prints without a refused case in the form the compiled model does not hold; 5,
    the disclosed incidence by sex held against S on the shipped table alone; 6, the
    rider's-bound floor held by no test); and two in the record and prose (3, the export's
    need of a cold call 1,738, not 1,717, and the compiled stack 182 KiB, not 180; 4, the
    `s` and kinds' caches with room the comment and the page deny). 32 of its 40 faults
    were caught; the eight missed were M1 to M5 (finding 2), D5 and D6 (5) and F1 (6).
  - The coordinator accepted every finding as the review recommends: 1, the two shipped as
    floats, 65.0 and 15.0, refused when not whole in both engines, the ledger's refusal
    printing `int()` of the wait as before, `sub65_age`'s whole age read once through one
    kept `int` of a double; 2, each printed Reference refused in its other form, each
    message whole; 3, the two measures in the sample's comment, the page and the record,
    the limit and the 1 MiB standing, and the 만기 instant's heads in the stack test's
    chains; 4, no size moving, the prose corrected and `EXTREME_REACH` asserting `s` at
    959; 5 and 6, a test each. And from §4's first-CI-run rule (the review's Windows note):
    each child run of the module that reads a child's output passes
    `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`. The review's note on its question 1,
    `_committed_chunks` re-writing the committed table from pandas' parse, is Cancer's
    shared test's, which the coordinator takes up with Cancer's review: left as it is.
- *How each was closed*, in three commits, in the form of §6.1's *Review and rework* after
  *Record — M2*: the model and the sample, the tests, the prose. The C step having landed
  by fast-forward, the clean worktree was brought to `6c21130` and then `bbc7d0d` (`git
  merge --ff-only`), and the rework made there; then rebased onto `f64ec09`, WholeLife's
  C-step rework and its record, the page's edits then uncommitted set aside in a `WIP:`
  commit and taken back after (`git reset --mixed`), never with `git stash`, without a
  conflict: the rework changes no shared file, and the incoming change touches none of
  LTC's files or entries. Every gate run below ran on the rebased tree, the light
  faults' on a copy of the tree before the rebase, whose files of LTC's are the same. The
  splice grid's compiled comparison was changed while the gate ran, the disk having
  filled (*Gate*; *For the coordinator*, 3), and the change folded into the tests' commit:
  both shards ran again on the final tree, and the module's runs that select no compiled
  test, which the change does not reach, stand.
  Every child of the rework's scripts ran isolated (`python -I`), one at a time, and none
  is named after a standard-library module.

  | Finding | Commit |
  |---|---|
  | 1, 3 and 4: the two parameters as floats, `sub65_age_int()`, the sample's need, the spec's comment | `3980750` |
  | 1 to 6, and §4's UTF-8 rule: the tests | `e75c7bf` |
  | 1 to 6: the page | `5a634b5` |
  | 1 to 4: the record | this record |

  - *Finding 1* (`3980750`, `e75c7bf`, `5a634b5`). `sub65_age` ships as 65.0 and
    `dementia_wait_mths` as 15.0, each a float Reference, which the compiled model holds as a
    C `double` (`cdef public double` in the build's declarations), so that 64.5, 14.5, NaN
    and the infinities reach `proj_len()`'s refusals compiled as in modelx, which refuse
    each by name, the message printing the float; the ledger's refusal inside the rider's
    wait prints `int()` of the wait, as before. Their checks were already written for a
    float (`x % 1.0 == 0.0`, which no NaN or infinity passes in either engine). The whole
    age is read once a point through a new cell, `sub65_age_int()`, `int(sub65_age)`, the
    one `int` of a double the model keeps (its docstring and the page's *No other Python
    call kept but one* say so, as Immediate's `omega_age`'s are said): the six cells that
    took `max(x, sub65_age)` or compared and subtracted `sub65_age` as an age,
    `inc_rate_direct_at`, `inc_rate_light_at`, `disclosed_inc_ratio_at`, `dem_inc_rate_at`,
    `ann_amount_at` and `sub65_factor_at`, and `proj_len()`'s walk, after its refusal of
    `sub65_age`, read `sub65_age_int()`, since Cython will not pass a `double` where an
    age-keyed cell takes its `long long` (the review's `probe/cy/t.pyx`). The cell compiles
    to a `long long` cached once a point; the C step's nine cells are ten, `Projection`'s
    166 are 167, 152 of them compiled, the scalars 46, and an ItemSpace 2,508,288 bytes,
    16 more. `dem_inc_rate_mth` compares a `long long` month with the double, unchanged.
    The tests: `INT_REFERENCES` and `UNHELD` lose the two, so that the compiled refusal
    test compares their fractions, NaNs and infinities message for message through
    `DOMAINS`, `NONFINITE_DOMAINS`, `ORDER` and its pairs; and a new test,
    `test_every_int_reference_is_a_bound_only_refusals_read`, reads the model's References
    and every formula's code and holds each int Reference but the codes and `idx` to a
    bound only `proj_len()` reads, and `INT_REFERENCES` to them and the horizon, so that a
    parameter shipped as an int again fails in modelx, in seconds, where only a build
    would show the cut (I1, below). The record's *Faults* item, "an int bound shipped as a
    float, `dementia_wait_mths` 15.0", is now the model as it ships (*The record
    corrected*).
  - *Finding 2* (`e75c7bf`). Each Reference a refusal prints is now refused in the form the
    compiled model does not hold it in, each message whole: `DOMAINS` gains each share,
    `direct_entry_share`, `disease_share` and `red_fraction`, at the int 2 (`_zero_to_one`),
    the message printing 2.0, and `term_age_max` at 121.0, printing 121; `NOT_ISSUED` the
    issue age above `issue_age_max` written 69.0, printing 69; the ledger test the nesting
    refusal at `roll_fwd_tol` the int 0, a ledger one float past the edge refused, printing
    0.0, its edge found by a helper the compiled refusal test shares
    (`_ledger_above_the_sum`, `_nesting_refusal`), which adds the same case to
    `_refusal_cases`. The wait's refusal in the ledger test reads the shipped wait, now
    the float 15.0, printing 15, and `ORDER` holds it at the int 16, which the compiled
    refusal test compares: after finding 1 the int is the case wanted, and both forms are
    there. M1 to M5 are each caught in modelx (*The rework's faults*).
  - *Finding 3* (`3980750`, `e75c7bf`, `5a634b5`). Measured again on the reworked model,
    each call cold, the point's labels read and nothing else, so that the first table is
    read at the chain's foot (the review's `recursion/` tools, run on an export of the
    reworked tree: `m14rw/recursion/`): `check_net_cf_resid(T − 2)` needs 1,738 on both
    rows, `net_cf(T − 2)` 1,736, and `pols_care_mid(T − 1)`, the count after the
    decrements, the care state's deaths, the claims at `ANNUITY` and their total 1,734, the
    review's figures exactly; the reworked cell, a leaf, moves no depth (678 calls
    profiled, the review's 676 and the new cell's two). The sample's comment gives 1,738
    and the protocol; 4 × 1,738 = 6,952, so the limit stays 7,000, which the sample's test
    derives from the comment. The stack, on a build of the reworked model
    (`m14rw/build1`, the review's `stack/stack_probe.py` pointed at it): 516 calls of the
    closing months screened at 176 and 180 KiB, 16 failing at 176 and none at 180, and
    the 16 bisected in 2 KiB: the light grade's share, its count and its count after the
    month's certifications in the last month of cover, the progression's entrants there,
    and the share, count and count after certifications at the 만기 instant, each on 180
    KiB and not 178, on both rows. The review's 182 for `pols_light_mid(T − 1)` holds for
    the C step's build: on the review's copy of it, measured again here, 182 and not 180 at
    840 and at 960, and 180 at 839. So the reworked build is 2 KiB shallower at the 만기
    instant, its age-keyed cells reading a cached cell where they read the Reference and
    took its `max`; the page gives 180 for the model as it stands and says that the count
    at the 만기 instant ran on 182 before (*For the coordinator*, 1). The stack test runs
    the 만기 instant's heads, the count before lapses and the light grade's count after the
    month's certifications there (`MATURITY_HEADS`, each on a row of its own, `_chain_args`
    taking the months before `proj_len()`), beside `CHAIN_HEADS` in the last month of
    cover, and asserts that it runs `DEEPEST_COMPILED`, the count before lapses at the
    만기 instant, so that its bracket runs the deepest compiled call (I3, below).
  - *Finding 4* (`3980750`, `e75c7bf`, `5a634b5`). No size moves. The spec's comment and
    the page say that `s` takes `t`'s size, 963, three months past its largest argument,
    959, the last month of cover; that `(t, kind)` takes the count's outer size, a month
    past the kinds' 961; that `care_surv`'s outer size is four months past its need; and
    `ann_carried`'s outer size leaves the exceptions. They also say what mx2cy takes from
    the sample (the C step's record's finding on the missed fault): a size is raised to the
    sample's largest argument and one where that is larger, and the sample reaches every
    size but the months', `t` to 842 and `s` to 839, and the timings' width, so a size one
    short of the contract shows compiled in the months alone. `EXTREME_REACH` asserts `s`
    at 959.
  - *Finding 5* (`e75c7bf`). `test_the_disclosed_incidence_is_s_for_each_sex_on_a_table_that_moves_it`
    reads S and this model on the incidence table without the women's row at 50, which both
    accept (`Data.inc_table_count()` `[3, 2]`), and holds the twins of S's first woman and
    first man, S points 2 and 1, to S's points: `disclosed_inc_at` and
    `disclosed_inc_ratio_at` at every whole age from `issue_age_min` to `term_age_max`, 284
    values, by `float.hex`, NaN to NaN, 0.4 s. D5 and D6 fail it, 120 and 140 apart.
  - *Finding 6* (`e75c7bf`). `test_the_rider_s_bound_floor_is_a_few_times_the_parting_it_covers`
    makes the heavy pair as the splice makes it, every month of it at once (`_splice_pair`'s
    new `whole`), and on each row whose rider's ledger is at its bound at the valuation
    date reads this model's room in month 0, the opening shares' sum less the ledger, in
    ulps of 1, and `_floored`'s floor there in the same ulps of the count. Measured: the
    eight rows at the bound part by 0 (six), one ulp (point 7's variant at policy month
    101) and half an ulp (point 1's at 599); `BOUND_PARTING`, two, records the comment's
    "ulp or two"; the test holds the largest parting above 0 and at most the record, and
    the floor, four, at least the record and at most four times it. F1, the floor widened
    to `2**-30`, fails it, 16,777,216 ulps. 3.1 s.
  - *§4's first-CI-run rule* (`e75c7bf`). The refusals', the unheld References' and the
    late Reference's children pass `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`, as
    the runner's child and the harness's `run_compiled` do, and
    `test_every_child_the_module_reads_writes_utf_8` reads the module's own code and holds
    every `subprocess` call to it (four calls; I7, below).
- *The record corrected* (§6.6, *Record — M14*, for the coordinator's edit):
  - *What exists now*, `sample_sec.py` (finding 3): for "four times the export's measured
    1,717, the deepest cold call" read "four times the export's measured 1,738, the
    deepest cold call, called with the point's labels read and nothing else".
  - *Measured*, *The stack, first* (finding 3): the bracket ran each head in the last month
    of cover alone, so it did not reach the deepest call: the light grade's count after
    the month's certifications at the 만기 instant, `pols_light_mid(T − 1)`, which the
    count before lapses there reads, ran on 182 KiB and not 180 on the C step's build,
    the deepest, two KiB past the last month's light share, 180; 182 is under K22's 320 by
    43%, and 1 MiB is 5.6 times it (the review's question 5, measured again here on its
    copy of the build). On the reworked build both run on 180 (*Review and rework*,
    finding 3).
  - *Measured*, *The export's recursion need*, and *Term's review, read against this
    step*, 2 (finding 3): the children asked `proj_len()` before the call, which read the
    tables first, so the needs were 21 short of a cold call's: `check_net_cf_resid(T − 2)`
    1,738 on both rows; `net_cf(T − 2)` 1,736; the claims' kinds and total, the care
    state's deaths, the count after the decrements and `pols_care_mid(T − 1)` 1,734
    (*Review and rework*, finding 3). The limit, 7,000, is still four times it, rounded up
    to the thousand, by 48.
  - *Term's review, read against this step*, 6 (finding 2): for "each Reference a refusal
    prints has a refused case written as an int: `DOMAINS`' "the int −1" of each multiple,
    share and wait and `term_age_max` at 121, `NOT_ISSUED`'s bounds at 31, 69, 99 and 108
    beside the float, `ORDER`'s `issue_age_max` 39, `term_age_max` 89 and
    `instalments_max` 108" read: "each Reference a refusal prints had a refused case in the
    form the compiled model does not hold but seven: the three shares, which have no "the
    int −1" (their domain is 0 to 1, `_zero_to_one`), and `roll_fwd_tol` none written as
    an int, and `issue_age_max`, `term_age_max` past 120 and the wait in the ledger's
    refusal, printed with `int()`, none written as a float (M14's review, finding 2; each
    has one since the rework, and the wait is a float)."
  - *Faults*, *On a build of their own* (finding 1): "an int bound shipped as a float,
    `dementia_wait_mths` 15.0, ... caught there by `UNHELD`" is withdrawn as a fault: the
    wait, a parameter `dem_inc_rate_mth` computes with, ships as 15.0 since the rework, and
    the int was the defect. The faults are 26, 25 caught and the one that changes no
    build.
  - *What exists now* (findings 1 and 4): since the rework, `Projection` has 167 cells, 152
    compiled, 46 scalars, 19 of them `long long`, the C step's nine new cells ten with
    `sub65_age_int()`, and an ItemSpace is 2,508,288 bytes; `sub65_age` and
    `dementia_wait_mths` are float References; and `s`'s size, `t`'s, is three months past
    its largest argument, the kinds' outer size one, the survival's four.
- *The rework's faults*, eleven, I1 in modelx and on a build, each injected into a copy of
  the rework's tree as its three commits first held it (`git archive` of the tests'
  commit, `m14rw/fault/base`; hard links but for the file a fault edits), never into the
  worktree, one at a time
  (`m14rw/fault/rework_faults.py`, `results.json`, `light.log`), the light ones outside the
  slots under a cap of 1.9 GB, the build through `heavy.sh`. All were caught by the test
  meant for each:
  - *The review's eight it missed, as it wrote them* (its `faults/inject.py`), each now
    caught in modelx, by default:
    - M1, `issue_age_max` printed as set in the issue age's refusal: `NOT_ISSUED`'s case at
      69.0, "30 to 69.0" where "30 to 69" is due, 13.6 s;
    - M2, `direct_entry_share` printed as set: `DOMAINS`' int 2, "not 2" where "not 2.0" is
      due, 32.6 s;
    - M3, `term_age_max` printed as set past 120: `DOMAINS`' 121.0, "not 121.0" where "not
      121" is due, 39.2 s;
    - M4, the wait printed as set in the ledger's refusal: the shipped 15.0, "15.0, or
      less" where "15, or less" is due, 10.1 s;
    - M5, `roll_fwd_tol` printed as set in the nesting refusal: the int 0, "roll_fwd_tol,
      0," where "0.0" is due, 7.8 s;
    - D5, the disclosed incidence's count read for the men: the incidence by sex, 120 of
      284 apart, NaN from 41 where S's are numbers, 4.6 s;
    - D6, its ages read for the men: the same test, 140 apart, the ratio at 30 1.43 where
      S's is 0.275, 3.2 s;
    - F1, the rider's-bound floor widened to `2**-30`: the floor's test, 16,777,216 ulps
      where at most eight are allowed, 7.3 s.
  - *The rework's own*, one for each of findings 1 and 3 and the UTF-8 rule:
    - I1, `sub65_age` shipped as the int 65 again: the int References' test, in modelx,
      `sub65_age` read by `sub65_age_int` beside `proj_len`, 3.4 s; and on a build of its
      own, with I3 (`XB`, 385.4 s, peak 998 MiB, two failed), the compiled refusal test,
      whose child raised "ValueError: cannot convert float NaN to integer" setting NaN on
      the compiled int, a case the test now compares as held;
    - I3, the 만기 instant's heads dropped from the stack test (`MATURITY_HEADS` empty): on
      the same build, the stack test, the second failure; run again alone on the same
      tree, its output kept, it fails at `assert DEEPEST_COMPILED in ran`, the heads it
      ran the last month of cover's alone, 247.6 s with its build;
    - I7, the late Reference's compiled child read without UTF-8: the children's test,
      "line 11608: env None", 3.4 s.

**Measured.** On the shared 4-CPU machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, pandas 3.0.5, other agents' heavy runs beside every run; each figure
`scratchpad/bin/timed.py`'s or `timed_cpu.py`'s:
- *The export's need, cold* (`m14rw/recursion/`, the review's tools pointed at the
  reworked tree): the export made beside the longest rows in 8.3 s; 678 calls profiled
  with the point's labels alone read, none raising, the deepest at a profile depth of
  1,711, 13.1 s; the 14 within four of it bisected in 121.0 s, one child at a time, each
  `python -I` from `/`: 1,738, 1,736 and 1,734, as above.
- *The stack* (`m14rw/stack/`, on `m14rw/build1`, the reworked model built in 184.3 s, its
  peak 998 MiB): 516 calls screened at 176 and 180 KiB in 683.9 s, the 16 failing at 176
  bisected in 92.7 s; the C step's build, the review's copy, at the 만기 instant's count
  and the last month's, 19.3 s.
- *The bound's parting* (`m14rw/probe/bound_parting.py`, the full grid's heavy pair): its
  eleven rows restated in force, eight at the bound, 6.4 s, 311 MiB; its other four are
  issued after the valuation date (`row_kind` `future`).
- *The struct*: `type(model.Projection).__basicsize__` 2,508,288 bytes on the reworked
  build, 2,508,272 on the C step's.
- *No number moved* (`m14rw/nomove/`, the C step's sweep and comparison,
  `m14/nomove/sweep.py` and `compare.py`): the C step's model, `194a354`'s, as the review's
  tree holds it, and the reworked one, each read beside the committed inputs and swept by
  C4's expectation, the full sweep and the also, on the 28 committed points: 2,145,745
  values compared, every one identical by `float.hex`, the only key on one side alone the
  new cell, `sub65_age_int()`, 65 on every point; 116.8 s a sweep, 544 MiB. The
  fingerprint is reproduced (*Gate*).

**Gate**, each heavy command in its own `heavy.sh` call, in the background, other agents'
runs beside every one; on the rebased tree, the three commits on `f64ec09` (`3980750`,
`e75c7bf`, `5a634b5`):
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=long_term_care python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`, a build of its own, one slot, on the final tree: 14
  passed, 725.3 s, 736.3 s CPU, its peak 2,461 MiB, at a load of 2.0 to 2.2 (C3's call
  with the build 213.6 s, the splice grid's C4 165.2 s, the refusals 120.2 s, the
  conventions' C4 101.0 s, the extremes 38.6 s, the stack 17.4 s), the splice grid's
  test folder holding its pairs alone once compared; the stack's warning: ran on 192 KiB
  to 2,048, not on 64 to 160, and on the main thread. Its first run, on the tests'
  commit before the comparison's change: 14 passed, 733.8 s, 733.1 s CPU, its peak 2,488
  MiB, at a load of 4.3 to 3.3 (C3's call with the build 230.2 s, the splice grid's C4
  164.4 s, the refusals 101.6 s, the conventions' C4 98.3 s, the extremes 43.1 s, the
  stack 14.9 s), the same warning.
- The same with `KRLIB_SEC_FULL=1`, one slot, on the final tree: 14 passed, 1,514.7 s,
  1,538.9 s CPU, its peak 2,471 MiB, at a load of 2.1 to 3.2 (the splice grid's C4 on its
  348 rows in 70 chunks, its pairs' making among it, 964.9 s; C3's call with the build
  173.1 s; the refusals 103.3 s; the float keys on every committed point 90.9 s; the
  conventions' C4 79.7 s; the extremes 32.4 s; the stack 15.2 s), one chunk's folder on
  disk at a time and the test's folder its pairs alone after, 3.3 MB; the same warning.
  Its third run, each chunk's copy removed once compared but not its run: 14 passed,
  1,665.6 s, 1,690.9 s CPU, its peak 2,461 MiB, at a load of 2.0 (the splice grid's C4
  1,014.6 s; C3's call with the build 237.5 s; the refusals 106.7 s; the float keys
  106.4 s; the conventions' C4 86.4 s; the extremes 37.0 s), the 70 runs left in the
  test's folder, 574 MB; the same warning.
- The module by default, `-m "not cython"`, one slot: 463 passed, 353 skipped and 11
  deselected, the C step's 454 and the rework's nine (the three shares at the int 2,
  `term_age_max` at 121.0, `issue_age_max` at 69.0, and its four tests), 477.0 s, 472.9 s
  CPU, its peak 3,232 MiB, at a load of 3.2; its slowest the committed pass 80.4 s, the
  splice's three pairs 33.9 s, the count scaled by 2.5 20.4 s. The rework's tests cost
  about 5 s by default: the bound's floor 3.1 s, the incidence by sex 0.4 s, the two
  static tests 0.2 s, the new refusal cases about 1 s. The module collects 827, 11 marked
  `cython`.
- The same under pandas 3.1.2 (`ci/venv_pd31`: Python 3.13.18, pandas 3.1.2, numpy
  2.5.5), one slot: 462 passed, 354 skipped and 11 deselected, 657.1 s, 656.2 s CPU, its
  peak 3,201 MiB, at a load of 2.7 to 2.1; the one more skip the docstrings' test, docutils
  absent from the venv, as the review found.
- The module on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts:
  `-k "not TestTheSplice"`, run without a slot under a cap of 1.95 GB, its peak 1,382 MiB:
  481 passed and 346 deselected, the C step's 472 and the rework's nine, 1,169.4 s, 1,148.9
  s CPU, at a load of 2.2 to 3.1, the docstrings parsed by docutils among them; its
  slowest the count scaled by 2.5 on every point 201.4 s and the float keys' setup 160.8
  s. `-k TestTheSplice`, `--big`, on the final tree: 335 passed and 492 deselected,
  1,535.5 s, 1,529.9 s CPU, its peak 5,918 MiB, at a load of 2.1 to 2.0; its slowest
  every state S reaches accepted in force, 344.7 s. Its first run, queued before the
  disk filled, was stopped at its two-hour background limit with nothing written, the
  big slot not reached.
- Python 3.11 (`m2/venv311`: 3.11.18, modelx 0.33.0, pandas 3.1.2, numpy 2.4.6): LTC's
  conventions, `test_model_conventions_kr.py` and `test_compiled_conventions_kr.py` with
  `-k "LTC_KR_SEC or long_term_care"`, `--big`, on the final tree: 46 passed and 4 skipped
  (no notes-orientation companion cells; the three compile tests, modelx-cython absent),
  the C step's counts, 177.1 s, its peak 5,228 MiB (its first run, like the splice's,
  stopped at the limit with nothing written); and the module's tests of the
  total and the loops, `-k "all_total or cohort_loops or claims_total"`, no slot: 4 passed
  and 1 skipped, the full grid's, 193.3 s, its peak 578 MiB. No test of LTC's reaches the
  3.11 guard, so the 3.11 step runs no node id of LTC's, and none changed.
- `gen_sec_points.py LTC_KR_SEC --check`: "the generated files are current", 22.3 s, 1,115
  MiB, no slot; `gen_sec_fingerprint.py LTC_KR_SEC --check`, one slot: "LTC_KR_SEC
  reproduces its fingerprint", 78.6 s, 4,083 MiB; `check_sec_harness.py`, exit 0, krlib's
  copy 149 statements compared, 77 and 96 set aside (the C step's 91 and the later steps'
  five; the rework changes no harness); `doccheck.py`, no slot: 625 pages, 0 warnings or
  errors, 322.6 s, 1,779 MiB; `md_lint.py lifelib/libraries/krlib`, 0;
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run`, 0 files.
- krlib's whole suite was not run: the rework changes no shared file.
- No CSV changed, so no names search on the inputs was due; the 60 terms of long-term
  care's `sources.md` (the names tool's `--terms-only`), NFKC-normalised and
  case-insensitive, in the 591 lines the rework adds, on the final tree: none.
- The disk filled while the gate ran, `No space left on device` on every heavy run then
  under way or starting, this agent's among them (the full shard, the full grid's first part
  and the run under pandas 3.1.2, each failing at its setup). This agent deleted the C
  step's sweep pickles, C4 cases, builds and fault trees from its scratch, about 1.7 GB;
  changed the splice grid's comparison so that each chunk's folder is removed once compared
  (*For the coordinator*, 3); and ran the three again with the option
  `tmp_path_retention_policy=none`, meant to remove each test's folder as it ends, which in
  pytest 9.1.1 it does not: only the policy `failed` removes a passed test's folder
  (`_pytest/tmpdir.py`), and `none` keeps no numbered session folder, so its session takes
  no lock on its own (`keep = 0`; `pathlib.py`, the lock only `if keep != 0`). Another
  session's cleanup at its exit, under the same user, so removed the second full shard's
  folder, `/tmp/pytest-of-root/pytest-3717`, mid-run (`FileNotFoundError` there: the
  conventions' three tests passed, the splice grid's C4 failed in its folder and the ten
  after it at their setup). Every run after it took a `--basetemp` of this agent's own,
  which no session's cleanup reads, as the review's runs did, deleted once read. The flag's
  three sessions without one ran the same cleanup at their exits keeping none, which removes
  every numbered folder then unlocked, other agents' finished sessions' among them, which
  pytest keeps three of by default (*For the coordinator*, 5).

**For the coordinator.**
1. *The stack's figure.* The decision gave 182 KiB at the 만기 instant, the review's
   measure, which holds for the C step's build (measured again here on the review's copy
   of it: 182 and not 180 at both rows). The reworked model's build runs the same call on
   180 and not 178, tied with the last month of cover's light share: reading
   `sub65_age`'s whole age through a cached cell, where each age-keyed cell read the
   Reference and took its `max`, made those cells' frames smaller. So the page gives 180
   for the model as it stands and says the 만기 instant's count ran on 182 before; the
   record's correction (*The record corrected*) gives 182 for the C step. If 182 is to
   stand on the page, as the larger and the review's, it is one sentence.
2. *The rule as a test.* `test_every_int_reference_is_a_bound_only_refusals_read` holds
   JPLIB-SEC-PLAN.md §4's *Settled by Term's C step* from the model's own code, in
   seconds, where the C step's only guard was a build; and
   `test_every_child_the_module_reads_writes_utf_8` holds §4's first-CI-run rule the
   same way. Each reads its own library's files alone. Either could be a convention for
   every SEC model, which is a shared file's change and not this rework's.
3. *Each chunk's folder removed once compared.* The splice grid's compiled comparison now
   puts each chunk's copy of the package and the inputs, 16 MB, and the comparison's run
   beside it, up to 21 MB (`run_compiled` makes it in the copy's parent), in a folder of
   its own, removed once compared, so that the full grid's 70 chunks, 1.7 GB, are never
   on disk together; the disk filled while the gate ran. It is the tests' commit's, no
   finding's. The conventions' `_committed_chunks`, Cancer's, keeps its three chunks,
   which this rework leaves as the brief says.
4. *The review's question 3, said nowhere yet:* the page says a lower `issue_age_min`
   runs past the caches compiled, and on the shipped mortality table, which starts at 30,
   the frame refuses 29 by name in both engines first. Not changed: no finding asked it.
5. *`-o tmp_path_retention_policy=none` on the shared machine.* In pytest 9.1.1 it removes
   no test's folder; its session takes no lock on its numbered folder and at its exit
   removes every unlocked one. So a long run under it can lose its folder to another
   session's exit, as this rework's did, and its own exit removes the folders other
   sessions keep. A `--basetemp` of each run's own avoids both, if the other agents'
   briefs suggest the flag.

**Carried.** Nothing new for later products beyond what the findings state, which §4's rules
already hold: a parameter a formula computes with ships as a float, refused when not whole
in both engines, and one kept `int` of it named where it is read as an index; every
Reference a refusal prints refused in the form the compiled model does not hold; an
export's need measured on calls made with nothing read before them; the stack bracket's
heads at every month the deepest compiled call is measured at; every array by sex held on
a table whose sexes differ in the key the array is read by; a floor held to the parting
its comment records; and every child a test reads writes UTF-8.
