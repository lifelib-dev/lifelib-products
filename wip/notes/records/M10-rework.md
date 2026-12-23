**Review and rework.**
- *The review* (`reviews/M10.md`). A second agent reviewed the C step's commit as it landed,
  `a3fd5ab`, and its record as `c638b1b` gives it, on the branch's tip `fea2bdb`, against
  the plan (§0, §2, §4, §5, §6.4 with its *C:* list, *Record — M9* and its review, §7 and
  §8's K22), the brief, the prompt, the record, JPLIB-SEC-PLAN.md §4 whole with its
  *Record — M10*, Term's C-step review and the plan's *Review and rework* after *Record —
  M2*, WholeLife's, Cancer's and VA's C records, and CLAUDE.md's two rules, and injected 41
  faults into copies of its own.
  - It re-derived *no number moved* on 1,221 rows (the committed table, the full splice grid
    under two sets of References, 207 rows the grid lacks, the longest cover): 4,027,762
    values, E's and C's bit for bit but R8's 2,760 blanks; every cell at each cache's last
    two indices compiled against modelx, the one compiled-only `IndexError` the tests list
    apart; the sizes, the codes, the floors, every `**` and the messages; and the
    recursion need, 2,445, under the sample's 10,000. No number the model computes is
    wrong.
  - On the stack, the coordinator's question, it measured the landed build: every call that
    runs the count's chain from the cover's last month needs more than 320 KiB and at most
    324, over K22's 320 by less than a page; read previous month first through `pols_if`
    (its variant A, three lines) the deepest needs 212 KiB, every test passing as written;
    blocked by policy year (B, six lines) 52 KiB, at the cost of the month's product written
    twice and two chain tests rewritten.
  - Its eight findings: one for the plan (1, the stack, recommending A, decided as A); one
    defect in what the model refuses (6, the utilisation table's gaps counted over its
    extent, from the E step); four gaps in what the tests hold (3, int-written refused
    cases; 4, the pool's infinity; 5, band 1's refusal asked compiled alone; 8, the two
    residuals' sums' order); one in the record and the page (2, the base premiums' stack);
    and prose (7, two `Data` docstrings). Three of the C step's record's statements are
    false as written, each under its finding: its item 6 (3), the pool's "cannot reach an
    infinity" (4) and item 4 on the loops' order (8). 31 of its faults were caught, C2, B1
    and B2 by the compiled shard alone; nine passed every test meant for them, M1 to M6
    (finding 3), U7 (4), U8 and U9 (8); one, G2, is equivalent.
- *How each was closed*, in three commits on `4eb2284`, the branch's tip, in M2's rework's
  form: the model, the tests, the prose. The C step having landed by fast-forward, the
  worktree was brought to `d2714a3` (`git merge --ff-only`), the rework made there and
  rebased four times without a conflict: onto `93de93f` (LTC's C step, `194a354`; a
  harness test's fix for pandas 3.1's parser, `6fdf7e9`; the plan's M14 record), where the
  one shared file both sides touched, `test_compiled_conventions_kr.py`, took LTC's
  sentence in the pins' comment and Medical's pin and sentence apart; onto `b14b942`
  (Immediate's C-step rework, the plan's *Decided at the first CI run*, and the UTF-8
  runner fix in six other modules); onto `13907a2` (krlib's C2 at 1e-10, the harness's
  `FINGERPRINT_RTOL` and `check_sec_harness.py`'s `DIVERGENCES`); and onto `4eb2284` (the
  plan's §7, the first CI run recorded). None of the four touched a file of Medical's. The CI run at `d2714a3` (51343475437, the
  coordinator's word) passed the `indemnity_medical` shard on `windows-latest` and
  `ubuntu-latest` with the landed stack of 324 KiB; variant A goes ahead for the margin K22
  asks, and the Windows leg is the Close's check, not the landing's condition.

  | Finding | Commit |
  |---|---|
  | 1, the count's chain through `pols_if`, and 6, the utilisation table's gaps | `390aab7` |
  | 1's test and bracket, 3, 4, 5, 6's cases and 8, the tests | `13fed9d` |
  | 1 and 2, the page's stack; 7, the two `Data` docstrings; the page for 3 to 6 and 8 | `84be587` |
  | the C step's record's three false statements and its stack, under 1 to 4 and 8 | this record |
  | the runner's UTF-8 on every platform, from CI's run at `d2714a3` (the coordinator's) | `13fed9d` |

  - *Finding 1* (`390aab7`, `13fed9d`, `84be587`), decided as the review's variant A. The
    count's chain ran through `pols_if_at`, whose compiled wrapper and formula take 256
    bytes of C stack a month with gcc. `pols_if(t)` now reads `pols_if(t - 1)` first, past
    `t_entry()`, and `pols_if_at`'s `BEF_NB` branch reads `pols_if(t - 1)` before its
    product, each dropping what it returns: a cold call opens the chain through `pols_if`,
    about 160 bytes a month, and takes each month's steps through `pols_if_at` above it,
    from caches. The code is the review's tree's (`review/M10/varA/tree`) line for line;
    each bare read's docstring says why it is there, `pols_if`'s at length and `BEF_NB`'s
    pointing to it. The same products in the same order, so the same numbers (*No number
    moved*). In modelx the chain stays one cell a month: cold, `net_cf` in the last month
    of the longest cover is 1,208 deep, the count's head 1,206 and the maturity, the
    deepest, 1,210, each under `CHAIN_OVERHEAD`'s 16. Its test,
    `test_the_count_s_chain_runs_through_pols_if`: each chain head that reads the count,
    `net_cf`, the count's own and the maturity, called cold in the last month of the
    longest cover, issued now and 120 months on, each on a read of its own, holds
    `pols_if` on its deepest path in one unbroken run, a call a month back to the month
    after `t_entry()`, and `pols_if_at` nowhere inside it, at most six times above it (the
    head's own month's steps) and twice below it (the foot); dropping either bare read
    fails it (R1, R2 below). `CHAIN_HEADS` gains the maturity, so the chain tests and the
    compiled stack test run it too, and `CHAIN_CELLS` `pols_if`. Remeasured on the rework's
    build (*Measured*): the maturity and the renewal decline at the cover's end touch 200
    KiB beyond their thread's start, 212 in all, and run on 212 KiB and not on 208; the
    rest of the chain's heads on 208 and not 204. `STACK_KIB` gains 208 and 224, which
    bracket that with gcc, and 288 and 320 for a compiler whose frames are larger, each a
    multiple of 16 KiB. The page's *Counts and timings*, its table of cells and *What a
    compiled run needs* say so. The step now rests under K22's 320 KiB rule by 108 KiB.
  - *Finding 2* (`84be587`, this record). The C step's "each base premium ... on 134 and
    not 128" was its bisection's floor, which `measure.py` never ran (`lo, hi = 128,
    512`). Measured with the floor run first: `prem_ge_base(100)` and `prem_np_base(100)`
    cold at the longest cover touch 20 KiB beyond their thread's start, 32 in all (12 and
    24 with `Data` read first), and run on 32 KiB, the smallest thread Python makes, issued
    now and 120 months on; the review ran them on 40 and up. The page and this record give
    it.
  - *Finding 3* (`13fed9d`, `84be587`). The C step's record, *Term's review, read against
    this step*, item 6, said "each Reference a refusal prints has a refused case written as
    an int (`DOMAINS`, `NOT_ISSUED`, since M9)". It was so for the rates, the amounts,
    `age_load`, `band_thr_3` and `band_thr_4` at their own refusals, the frame's References
    and the bounds, and not for seven References and two thresholds as the next one's
    refusal prints them. Now `DOMAINS` refuses `band_thr_5` at the int 1,000,000, below
    `band_thr_4`; `band_thr_4` at the int 3,500,000 and `band_thr_3` at the int 2,000,000,
    each above the next threshold, so that the next one's refusal prints it;
    `reld_start_year` at the int 0; and `med_trend_np` and `med_trend_ge` at the int -1, at
    which every point's `trend_mult`, 1.0 or 4.5, takes the trend to -1 or below, so each
    point is refused and its message prints its own multiplier (`_trend_each`; no int
    refuses the stressed points alone). `NOT_ISSUED` refuses `max_cover_age` at the int
    101. And `TOLERANCES_AT_0`, with its own test, sets `Data`'s `sev_prob_tol` and
    `band_share_tol` to the int 0 under a sum off 1 by 5e-13 (the ge_out stream's first
    probability, point 16's 2단계 share), within the shipped 1e-12: each refused by the
    `Data` cell that checks the sum and by the first point's report, the message whole, and
    each read again at 1e-12; the compiled refusal test compares both cases with the
    compiled model's. At 0 the severity table's refusal names every stream the running
    Python's `sum()` takes off 1: on 3.11, whose `sum()` adds left to right, the shipped
    np_out, physio and inject sum to 1 − 2⁻⁵³ and are named after ge_out, so the test makes
    the message as `Data` sums each stream (`_sev_sums_at_0`); the first gate run on 3.11
    found it. Each message is whole and prints the value as `float()` does; M1 to M6 now
    each fail a case meant for them.
  - *Finding 4* (`13fed9d`, `84be587`). The C step's record said "the pool and the
    residuals' sums cannot reach an infinity on an accepted input: the shares are 1 at
    most, the relativities finite". The residuals' sums cannot, each term being a share,
    or a share's claim over the mean, at most 1; the pool can. `INFINITE` gains the
    review's row: S point 1's twin on a claim-shape table of two buckets, shares 0.3 and
    0.7000000005 (within `shape_tol`), at claims of 1,000 and 2,000, the thresholds at
    1, 1 and 50,000 and every relativity at the largest float (`POOL_INF_REFS`), each a
    value the frame accepts. In policy years 2 to 6 the pool's four terms are finite, its
    two non-zero ones about 5.4e307 and 1.3e308, and S's `reld_surcharge(y)` infinite; the
    test compares the pool with S's in every year by `float.hex` and `repr` where either is
    not finite (to 1e-12 elsewhere) and asserts a year whose terms are all finite and pool
    infinite; on any Python. The compiled infinite test, parametrized over `INFINITE`, is
    its C4 case.
  - *Finding 5* (`13fed9d`, `84be587`). `NOT_HELD` asks `band_relativity(0)` and `(1)` in
    modelx, each refused `band 1 is solved, not tabulated`, the message whole, as the
    compiled refusal test asks them (`CODES_IN_CACHE`).
  - *Finding 6* (`390aab7`, `13fed9d`, `84be587`). `Data`'s rule 3 listed the bands a sex
    lacks as `[a for a in range(0, last + 1, 5) if a not in held]`, so a band far past the
    rest built a list as long as the extent and ran out of memory naming nothing. It now
    finds each span a sex lacks from the bands it holds, sorted, as `mort_age_first` finds
    the ages, and names a span as one, "no line holds sex M, age_start 85 to
    999999999999995", or one band, "age_start 85", where it wrote a list, "age_start [85]";
    its docstring says so. `UNREADABLE` gains "a band far past the table", the male band 85
    written as 10**15, "a band just below 2**53", written as 2**53 − 2, the last band's
    edge below the bound, and "bands missing", the female 20 to 30 and 50, two spans; its
    test now compares every message whole, `_refused_exactly`, the Data cell's and the
    report's, where it compared a substring. Under the old rule (R3 below) the two far
    bands raise `MemoryError` under an address-space cap of 4 GiB, and the three gaps'
    messages part.
  - *Finding 7* (`84be587`). `sev_table()` names `sev_count`, `sev_cost` and `sev_prob` as
    its readers and the `Projection` cells that read those: `sev_mean`, the six per-visit
    and per-act payments and `claims_np_in_pp`; `shape_table()` names `shape_count`,
    `shape_share`, `shape_amount` and `shape_mean`, and `band_share` and
    `check_claim_shape_resid`, which read the first three, and `Projection.shape_mean`,
    which reads the last.
  - *Finding 8* (`13fed9d`, `84be587`). The C step's record, item 4, said "each loop whose
    order can show is held on a row of the test's own where the reverse parts from S's
    order": the claims' two totals, the pool and a stream's mean were; the two residuals'
    sums were held on `_shares_apart`, where a plain sum parts, and nowhere their order
    did. The sums test now reads the review's table too: S point 1's twin on a claim-shape
    table of shares 1, 2⁻⁵³, 2⁻¹⁰⁶ and 2⁻¹⁰⁶ in the file's order, at claims of 0, 1,000,
    2,000 and 3,000, under thresholds of 8e20, 1.3e21 and 2e21 (`ORDER_RESID_REFS`), which
    put the last three buckets in bands 2, 3 and 4 in policy years 2 to 5, every check
    True. There `check_claim_shape_resid()` and `check_band_shares_resid(y)` in each of
    those years are S's by `float.hex`, 0.0, and the same sums taken from the last bucket,
    or from band 5, down, compensated (`_reversed_residual`), are 2⁻⁵² and asserted to part;
    and the band residual in every year joins the rows the bits hold after the guard. S's
    plain sum on 3.11 gives 0.0 in those four years too (in year 6 it gives 0.0 where the
    compensated 2⁻⁵², which the 1e-11 floor holds), so the two assertions come before the
    guard, and `HELD_BEFORE_THE_GUARD` pins the test's eight, where it pinned six, its
    comment naming the row. `ORDER_ROWS` gains the row, its compiled C4 case. U8 and U9 now
    fail it.
  - *The runner's encoding* (`62563ad`), asked by the coordinator from CI's run at
    `d2714a3`, where Child's and LTC's runner refusal tests failed on Windows, a child's
    piped stderr taking the ANSI code page and writing a refusal's Korean as backslash
    escapes: Medical's passed there, and is held the same way. `_run_sec` runs the runner
    with `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`, on a line of its own, and its
    docstring's second paragraph ends with the coordinator's sentence. The macOS core
    leg's fingerprint parting at that run, `pols_death` about 2e-12 relative past C2's
    1e-12, is the coordinator's harness question; nothing of it is in this rework.
  - *No number moved.* `gen_sec_points.py --check Medical_KR_SEC`: "the generated files are
    current"; `gen_sec_fingerprint.py --check Medical_KR_SEC`: "reproduces its fingerprint";
    on `d2714a3`'s tree and on the final tree. Swept by C4's expectation, its full sweep and
    the also (`m10/nomove/sweep.py`, `compare.py`), the landed model (`git archive
    d2714a3`) against the rework's, each on the same inputs: the 30 committed points,
    119,969 values, and the ten rows of the longest cover under 20 cycles (each chain
    head's row, issued now and 120 months on), 519,640 values, every one identical, and
    every `Data` cell but `input_dir`, the copy's own path (`m10/rework/nomove/`).
- *The rework's faults*, 14 runs of 12 faults, each injected into a copy of the final
  tree's krlib (`m10/rework/faults/trees/<id>`, refreshed from the worktree), never into
  the worktree, and run against the tests meant to catch it by `-k`, `-m "not cython"`,
  `python -I`, one at a time (`m10/rework/faults/rw_faults.py`). All were caught:
  - *The review's nine, as it wrote them*, their edits and `-k` read from
    `review/M10/faults/faults.py`, M1 to M5 on the full grid, M1 to M4 each in a heavy slot
    of its own; M5's wrapper waited in the heavy line past the two-hour limit of a
    background command and was stopped, and M5 ran without a slot, its peak 132 MiB:
    - M1, `band_thr_5`'s order refusal printing it as set: `band_thr_5 at the int
      1000000`, "1000000" where the message has "1000000.0" (1 failed, 150 passed);
    - M2, `reld_start_year`'s: `reld_start_year at the int 0` (1 failed, 150 passed);
    - M3, `med_trend_np`'s: `med_trend_np at the int -1` (1 failed, 154 passed);
    - M4, `max_cover_age`'s above its bound: `a cover age past its bound, written as an
      int` (1 failed, 29 passed);
    - M5, `band_thr_3` in `band_thr_4`'s refusal printing it as set: `band_thr_3 at the int
      2000000, above band_thr_4` (1 failed, 156 passed);
    - M6, `sev_prob_tol` in the severity sums' refusal: `sev_prob_tol at the int 0`,
      "within sev_prob_tol, 0;" (1 failed, 77 passed), run again on the final test;
    - U7, the pool's finite guard dropped: the infinite test's pool, `nan` where S's
      `reld_surcharge(y)` is `inf` in policy years 2 to 10 (1 failed, 24 passed);
    - U8, the shape's shares summed from the last bucket back: the sums test,
      `check_claim_shape_resid` 2⁻⁵² where S's is 0.0 (1 failed, 7 passed);
    - U9, the band shares summed from band 5 down: the sums test,
      `check_band_shares_resid(2 … 5)` 2⁻⁵² where S's are 0.0 (1 failed, 7 passed).
  - *The rework's own*:
    - R1, `pols_if`'s bare read dropped: the chain-through test, "pols_if held 1200
      times, not in one run, pols_if_at at [3, 4, 6, 7, 9, 10]", and the one-cell-a-month
      test, cold `net_cf` 3,604 deep where 1,199 and 16 are allowed;
    - R2, the `BEF_NB` branch's bare read dropped: the chain-through test alone, the
      count's head "pols_if held 0 times", now and 120 months on; the one-cell-a-month
      test passes it, the chain being `pols_if_at`'s, one cell a month;
    - R3, rule 3 counting the bands over the extent again, under `prlimit --as` of 4 GiB:
      the unreadable-table test, the three gaps' messages in the old list form and the two
      far bands `MemoryError` (5 failed; R3b, the two far bands alone, `MemoryError` each).

**Measured.** On the shared 4-CPU machine (2.10 GHz), Python 3.13.18, gcc 13.3.0, modelx
0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3, pandas 3.0.5; on 3.11.18 with
pandas 3.1.2 and numpy 2.4.6 (`m2/venv311`); the 1-minute load 3.5 to 7.7 throughout,
other agents' suites, fault runs and builds beside every run; each figure
`scratchpad/bin/timed.py`'s:
- *The build* (`m10/rework/build3`): 147.4 s, its peak 922 MiB, at a load of 3.9 to 3.5.
- *The stack* (`m10/rework/stack/measure2.py`, `stack_child.py`, `more.sh`), on that build,
  each call cold in a child of its own, `python -I` from `/`, one at a time, on the rows of
  `_every_head_rows()` under 20 cycles; touched, the KiB of an 8 MiB thread's stack
  mapping resident after the call less those before it (12 KiB, the thread's own start),
  first cold and then with every `Data` cell read first on the main thread; the thread, the
  smallest size it ran on in 4 KiB steps from 32 KiB, Python's least, the floor and 512
  run first:

  | Call | Touched | In all | `Data` first | Thread |
  |---|---|---|---|---|
  | `pols_maturity(T − 1)`, a head, now and 120 months on | 200 KiB | 212 | 188 (200) | 212, not 208 |
  | `pols_renewal_decline(T − 1)`, now | 200 | 212 | | 212, not 208 |
  | `net_cf(T − 1)` and the count's head `pols_if_at(T − 1, BEF_NB)`, heads, now and 120 months on | 196 | 208 | 184 (196) | 208, not 204 |
  | `pols_if(T − 1)`, `premiums(T − 1)`, `claims(T − 1, ALL)`, the roll-forward's residual at `T` and the cash's at `T − 1`, now | 196 | 208 | | 208, not 204 |
  | `prem_ge_base(100)` and `prem_np_base(100)`, heads, now and 120 months on | 20 | 32 | 12 (24) | runs on the floor, 32 |

  The heads' threads were bisected from the floor; the other calls' were asked at 204, 208
  and 212 KiB alone.

  Through `pols_if_at`, on the landed build, the review's 312 KiB touched and 324 in all,
  and the C step's own "322 and not 320" in 2 KiB steps. So a month of the chain takes
  about 160 bytes where it took 256, and the deepest call sits 108 KiB under K22's 320
  KiB; 1 MiB is 4.8 times it, and at uklib's widest CI factor, 3.2, it would need 678 KiB.
  Compiled, the cold calls need a recursion limit of 28 (the maturity, the count's head)
  and 29 (`net_cf`), as the page says (`climit2.py`). The export's need, bisected cold at a
  script's top level from a floor of 2,000 that failed and a ceiling of 3,000 that ran
  (`need2.py`, `need_child.py`), is the C step's: the maturity and the renewal decline
  2,445, now and 120 months on, `net_cf` 2,442, the roll-forward's residual at `T` 2,441
  and the count's head 2,437; the sample's 10,000 stands.
- *The module by default*, `-m "not cython"`, 563 passed, 466 skipped and 22 deselected in
  every run, its peak 464 to 466 MiB, each beside other agents' heavy runs and this
  agent's queued ones:

  | Run | Tree | Time | Load, start to end |
  |---|---|---|---|
  | 1 | the rework on `d2714a3` | 363.1 s | 4.2 to 5.4 |
  | 2 | `6c25839` (93de93f's base) | 297.4 s | 7.4 to 6.1 |
  | 3 | `6c25839` | 252.5 s | 6.1 to 5.3 |
  | 4 | `dda9e99` (93de93f's base) | 346.4 s | 7.0 to 4.9 |
  | 5 | `30bb102`, the gate's tree | 270.5 s | 6.1 to 4.9 |

  Each tree's Medical files and harness are the final tree's but for `_run_sec`'s
  environment before `dda9e99` and the harness's `FINGERPRINT_RTOL` before `30bb102`. The
  C step's runs were 184.3 to 208.6 s at loads of 3 to 5 and the review's 226.5 s; here
  the load stood at 4 to 7.4, and the module ran inside KR6's five minutes in three of the
  five runs and past them in two, at loads of 4.2 to 7.4. The rework adds about 15 s: its 16 new cases 12.0 s together, run alone at a
  load of 4 (the chain-through test 5.0 s, each int-written refusal 0.5 to 0.9 s, the rest
  under 0.5 s), and about a second each to the two chain tests, which run the maturity's
  head too, and to the sums test's order row. A run edited under it is not counted: the
  first on `fd8e107`'s tree failed three cases whose formulas modelx reads from this
  module's source once the file had moved (*Gate*).
- *The rework's faults*: M1 to M5 96.7, 102.3, 140.2, 24.4 and 76.0 s, the first four each
  after waiting for a slot; M6 37.9 s and 42.5 s, U7 39.6, U8 26.2, U9 35.1, R1 18.6, R2 19.2, R3
  29.4 and R3b 23.9.
- *No number moved*: each sweep 4.7 to 5.1 s on the committed points and 24.6 to 25.5 s on
  the longest cover.

**Gate**, on `30bb102`'s tree, which the final tree, `84be587`'s, differs from in the plan
alone, no test reading it; after that last rebase the two `--check`s,
`check_sec_harness.py`, the scaffolding's dry run and `md_lint.py` again, on the final
tree. Each heavy command in its own `heavy.sh` call; a run made before the rebases says on
which tree, each such tree's Medical files, the conventions, the workflow and the build
tool the final tree's byte for byte (`git diff dda9e99 84be587` on them: none), its
harness differing in `FINGERPRINT_RTOL` alone, a tolerance C2 loosened from 1e-12 to
1e-10, which only the fingerprint's test reads:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=indemnity_medical python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 25 passed, the C step's 23 and the rework's two
  compiled cases, the pool's infinite C4 and the residuals' order row, in 4 min 48 s
  (288.0 s), its peak 922 MiB, at a load of 2.3 to 3.3; the stack test's chains ran on 208
  KiB to 2,048 and not on 64 to 192, and on the main thread; the refusals 77.4 s. With
  `KRLIB_SEC_FULL=1`: 25 passed, in 4 min 55 s (294.9 s), its peak 922 MiB, at a load of
  3.1 to 3.2, the splice grid's C4 49.1 s; the same stack bracket.
  The first run by default, on `6c25839`'s tests, passed 24 and failed the two clocks' C4,
  whose `_rebased_s` sets S's trend formulas from this module's functions, which modelx
  reads by their source lines: the module was edited under it, `_run_sec`'s three lines
  (*The runner's encoding*), and the lines read were a comment's. It passed there every
  new compiled case: the refusals, `TOLERANCES_AT_0` and the int-written cases among them
  (111.7 s), the pool's infinite C4 and the residuals' order row; and the stack test's
  chains ran on 208 KiB to 2,048 and not on 64 to 192, and on the main thread: the first
  head read cold reads `Data`'s tables, so the maturity, later in the same child, needs
  its 200 KiB with `Data` read.
- The module by default, `-m "not cython"`: 563 passed, 466 skipped and 22 deselected, on
  `30bb102`'s tree and on four before it (*Measured*). On the full grid, `KRLIB_SEC_FULL=1
  KRLIB_REQUIRE_DOCUTILS=1`: 1,029 passed and 22 deselected, in 7 min 10 s (429.6 s), its
  peak 485 MiB, at a load of 7.2 to 4.2, on `dda9e99`'s tree.
- The conventions' Medical cases, `test_model_conventions_kr.py -k Medical_KR`, the S
  model's and the SEC model's: 66 passed and 2 skipped (no notes-orientation companion),
  in 13.8 s, its peak 288 MiB.
- krlib's suite without the SEC modules, `-m "not cython"` as the `test` job runs it,
  through `heavy.sh --big`, since the rework changes a shared file beyond a comment, the
  compiled conventions' pin: 2,475 passed, 21 skipped and 22 deselected, in 40 min 53 s
  (2,462.8 s), its peak 7,333 MiB, at a load of 2.1 to 3.4.
- `test_compiled_conventions_kr.py -m "not cython"`, its static checks, the workflow's
  shards and 3.11 node ids and the guarded tests' pins, Medical's 8 among them: 84 passed
  and 21 deselected, in 277.8 s on `1377cdb`'s tree and 384.3 s on the tree before the
  first rebase; its peak, 4,689 MiB, is past the 2 GB line, and both runs went outside
  `heavy.sh`, a slip: a later step runs it in a slot.
- `gen_sec_points.py --check Medical_KR_SEC`: "the generated files are current";
  `gen_sec_fingerprint.py --check Medical_KR_SEC`: "reproduces its fingerprint"; on
  `d2714a3`'s tree with the rework, on `93de93f`'s, `1377cdb`'s, `30bb102`'s and the final
  tree.
- `check_sec_harness.py`: exit 0; krlib's copy agrees with uslib's outside the product
  specs, 149 statements compared, 77 and 91 set aside, `FINGERPRINT_RTOL` allowed as
  `DIVERGENCES` enters it; uklib's and jplib's too; on `30bb102`'s and the final tree.
- `doccheck.py`: 625 pages and 0 warnings or errors, in 8 min 8 s (487.8 s), its peak
  1,806 MiB, on `1377cdb`'s tree, whose pages are the final tree's; and 9 min 15 s (555.3
  s) on `6c25839`'s. `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files;
  `md_lint.py` over krlib: 0; on `30bb102`'s and the final tree.
- Python 3.11 (`m2/venv311`, 3.11.18, pandas 3.1.2, whose parser reads floats exactly as
  CI's does): the three tests the 3.11 step names by node id, 1 passed and 2 skipped at the
  guard naming 3.11, in 28.6 s on `dda9e99`'s tree, the sums test's eight assertions held
  before it, the residuals' order row among them; the conventions' Medical cases, 66
  passed and 2 skipped (no notes-orientation companion), 9.6 s; and the rework's changed
  tests, `-k` the chain tests, the domains, the contract's refusals, the tolerances, what
  the C step cannot hold, the infinite totals and the unreadable tables, 230 passed and 30
  skipped (the full grid's), in 255.4 s on `6c25839`'s tests. Their first run, on
  `fd8e107`'s, failed `sev_prob_tol at the int 0`, which named ge_out alone where 3.11's
  `sum()` takes three shipped streams off 1 too (finding 3).
- No CSV changed, so no names search on the inputs was due. The 53 terms the names search
  draws from indemnity medical's `sources.md`, NFKC-normalised and case-insensitive, in the
  428 lines the rework adds: none. The test module writes CSVs only into temporary
  directories, each provenance "[std] a claim-shape table of the test's own making".

**Carried into later products.**
- A bisection of a stack or a recursion need runs its floor before it trusts it: a floor
  that is never run is reported as a need (finding 2's 128 KiB).
- A refusal's int-written case is asked of every Reference its message prints, the
  thresholds as the next one's refusal prints them and `Data`'s tolerances among them, and
  a tolerance's case under a sum `Data` takes with `sum()` names what the running Python's
  `sum()` takes off 1.
- No test file is edited while a run of it is under way, queued runs included: modelx
  reads a formula set from a test's function by its source lines, and three cases of a
  default run and the two clocks' C4 of a shard run here failed reading another function's
  lines once the file had moved under them (*Gate*).
- `test_compiled_conventions_kr.py -m "not cython"` peaks at 4.7 GiB with ten EC models:
  it is a heavy run, in a slot of its own.
- A background command's wait in the heavy line counts against its two hours: queue each
  heavy run as a command of its own, not several in one script.
