**Review and rework.**

Built 2026-12-23, on the review `reviews/M7.md` and the coordinator's word: close its nine
findings in rework commits, in the *Review and rework* form of §6.1, §6.10, §6.4, §6.2, §6.9,
§6.6 and §6.8, the model, the tests and the prose each its own commit; KR6 decided as the
review's first option, the second tried only inside the splice class's fixture and its
ordering. Built in a worktree of its own, never pushed. Paths below are under
`/tmp/claude-0/s/320316467262/scratchpad/` but the repository's.

The build's commits had landed as cherry-picks (`6f67589`, `45dda7a`, `b1f5b28`, the record
`0e3d8b2`), so the worktree, clean, was reset to the tip, `fea2bdb` (`git reset --hard`), as
the coordinator asked; it held LTC's and Pension's reworks and WholeLife's and Cancer's C
steps since the review. The rework's three commits were built there (`f1340ac`, `9913405`,
`de09560`); the second was amended for KR6's release (*KR6*), `3497126`, the third replayed
onto it unchanged, `671362a`.

They were rebased five times before the final gate as the branch moved, each time without a
conflict and every patch the same but where said below: onto `93de93f` (a plan note; LTC's C
step, touching the registry's LTC entry and comment, the harness's LTC spec, the workflow's
`cython_kr` matrix and comment, the compiled conventions' comment and `index.md`; a fix to
`test_sec_support_kr.py`; the plan's M14 record); onto `b14b942` (Immediate's C-step rework,
its files alone; the plan's M16 review and rework and §4's *Decided at the first CI run*; and
the runner's UTF-8 in Term's, Immediate's, LTC's, WholeLife's, Cancer's and VA's modules);
onto `13907a2` (the owner's decision that krlib's C2 holds a fingerprint to 1e-10,
`kr_sec_support.py`'s `FINGERPRINT_RTOL`, entered in `tools/check_sec_harness.py`'s
`DIVERGENCES`); onto `ba5a69b` (the plan's §7 record of the first CI run, Medical's C-step
rework, its files and its pin in the compiled conventions' `HELD_BEFORE_THE_GUARD`, and the
plan's M10 record); and onto `72412eb` (Pension's C step: its files, the workflow's
`cython_kr` matrix and 3.11 step, the registry's comment, the harness's Pension spec, the
compiled conventions' pins, the conventions' Pension lines and `index.md`), both sides of
the two shared files this rework touches kept, the hunks apart. Of the five, only `13907a2`
changed what Child's module reads of a shared file, C2's tolerance, loosened; the others
added other products' entries to the shared files, which Child's module does not read.

On `93de93f` the second commit was amended for one docstring, `_read_back`'s, which said
pandas' default parser cannot produce every double, true of 3.0 and not of 3.1, which reads
each exactly (the coordinator's word on CI's pandas 3.1.2), and the third for Child's times in
the `sec_kr` job's comment; and the second once more for `_run_sec`, as the coordinator
committed it to the six modules no agent holds: CI found the module failing on Windows (at
`d2714a3`, "SEC krlib child (core) on windows-latest", 1 failed, 537 passed), at
`test_a_point_past_its_frame_is_refused_by_proj_len`, a child's piped stderr taking the ANSI
code page there and `run_sec.py`'s refusal writing "계약해당일" as backslash escapes; the
helper now runs the runner with `PYTHONIOENCODING=utf-8`, the env on a line of its own, its
docstring saying why. Run here with `PYTHONIOENCODING=cp1252` in the environment, which the
child inherits as on Windows unless the helper overrides it, the test failed without the fix
(`assert message in done.stderr.decode(errors="replace")`, 4.7 s) and passed with it, the
runner's tests beside it (`-k "past_its_frame or run_sec"`: 4 passed, 1 skipped, 308.7 s,
702 MiB, under the cap). On `b14b942`, `_run_sec`'s docstring was rewrapped as the six
modules' is, its lines as many. Of §4's two rules *Decided at the first CI run*: no test of
this module rests on how pandas' parser reads a float (`_held` writes each edge a test needs
as a value the parser in use reads as written, and asserts nothing of how it reads another;
`_read_back` of the least positive float is that float under both); and every child process
the module reads, each a `run_sec.py` run through `_run_sec`, writes UTF-8. The hashes as
rebased, on `72412eb`:

| Finding | Commit |
|---|---|
| 1, an inflation below −1 refused; 2, `issue_age_min` below 0 refused, and a negative issue age in `Data`'s rule 8; with the tests that hold them | `a5eaf60` |
| 3 to 6, the tests; 7, KR6's release; 8's history assertion and the test module's prose; the runner's UTF-8 | `12d0ed5` |
| 7, KR6 | `12d0ed5`, and this record, *KR6* |
| 8, prose | `f299487`, and the docstrings and the page in `a5eaf60` for findings 1 and 2 |
| 9, the record | this record, *Corrections to the record* |

`a5eaf60` changes 4 files, 131 lines added and 73 removed; `12d0ed5` the test module alone,
440 and 134; `f299487` 3 files, 57 and 42, the workflow's comment among them. No committed
number moves: `gen_sec_points.py --check Child_KR_SEC` ("the generated files are current")
and `gen_sec_fingerprint.py --check Child_KR_SEC` ("reproduces its fingerprint") on the final
tree (*The gate*). No CSV changes (`git diff --stat 72412eb -- '*.csv'`: none). The formulas
that move: `Projection.proj_len`, two refusals of References, and `Data.model_point_table`'s
rule 8, an issue age below 0, neither of which any shipped value meets.

*How each was closed.*

- *Finding 1* (`a5eaf60`). `proj_len()` refuses, on every point and by name, last in its
  References' stretch, after `comm_renewal_rate`, an `inflation_rate` below −1: "inflation_rate
  must be -1 or more, below which (1 + inflation_rate) ** (t / 12) has no real value, not
  -1.5". The test is `inflation_rate < -1.0`, so NaN and plus infinity pass it and stay held
  as before (`check_net_cf` False on every point they reach, the 30세만기 point at 359 and the
  one-row frame unchanged), and minus infinity, which the review found held, is refused by the
  bound. `DOMAINS` gains −1 accepted, its twin of S's 30세만기 point compared with S by
  default (`DOMAINS_COMPARED`, 3.8 s: at −1 the factor is `0.0 ** (t / 12)`, 1 at `t = 0`
  and 0 after, in both models), and the float below −1, the int −2 and minus infinity refused,
  each message whole; `HELD_NONFINITE` loses the inflation's minus infinity; `ORDER` takes the
  refusal in its place, its pairs with `comm_renewal_rate` before it and the issue age's bound
  after it each named by the first. `proj_len()`'s docstring says why (Python's power complex
  in every month that is not a multiple of twelve, the complex expenses cancelling in
  `check_net_cf`'s residual, a compiled `pow` NaN, S's dropped pricing check the one place
  that raised), and so do `inflation_factor`'s, the module docstring's *What S lets leave
  its range* and the page.
- *Finding 2* (`a5eaf60`). `proj_len()`'s first refusal holds `issue_age_min` to a whole
  number of years, 0 or more: "issue_age_min must be a whole number of years, 0 or more, not
  -1.0", 0 the 계약나이 of a 태아 point [S8 제60조], a domain chosen and said to be chosen,
  below which an issue age the frame accepted would run a frame past the contract's longest
  cover. `ORDER`'s first pair stands, its message the new one; `DOMAINS` gains 0 accepted and
  the int −1 refused; the not-finite test's message for it is the new one. `Data`'s rule 8
  also refuses an issue age below 0, after every int column's wholeness and size, so that an
  extract carrying one is named by its column, "issue_age must be 0 or more; it is not at
  point_id [2]" (the review's parenthesis, taken): it keeps every order row of `MALFORMED`
  true, no row breaking rule 8 putting a negative issue age beside it, and `MALFORMED` gains
  the issue age at −1 and a row holding the new check after the columns' wholeness, named by
  a fractional `prem_discount_mths`. With both, `proj_len()`'s "no frame runs past the
  110세만기: at most 1,321 months from issue at 0" is true whatever the bounds are set to
  in their domains, the 만기 ladder's top being `Data`'s, and its docstring says so; the
  module docstring and `issue_age`'s say the domain.
- *Finding 3* (`12d0ed5`). The lapse-basis test is parametrized: its lapse table without the
  `flat` row alone, and beside row 11 holding the cancer ledger one float below 1 in utero,
  named by rule 17 (rule 18 needs a lapse table of its own, which the malformed fixture's
  shared one cannot be). `MALFORMED` gains three rows inside rule 14: a twin partly waived
  beside a twin carrying a cap and beside a twin with a ledger drained, each named by the
  waived strand, and the ledger beside the cap, named by the ledger. `UNREADABLE` gains 24
  rows, one in each stretch of each of the six checkers' lists, each breaking two rules and
  named by the first, and one inside the basis's fifth rule: the mortality table's (1, 2) to
  (4, 5), the incidence table's (1, 2) to (5, 6), the basis's (1, 2) to (4, 5) and its shares
  before its factors, the 태아 module's (1, 2) to (3, 4), the lapse table's (1, 2) to (3, 4)
  and the 환급률 progression's (1, 2) to (4, 5), on the lines the existing cases name.
- *Finding 4* (`12d0ed5`). `FLOORS` takes a seventh field, the calls that must stay a number.
  The run-off row, renamed "the surrender charge's run-off floor and the account's min", asks
  `av_pp(0)` and `check_av_bounds_resid(0)` NaN beside its own, with `cv_std_pp(0)` and
  `cum_prem_pp(0)` numbers, so that the account's NaN is its gross's alone, the cap a number;
  a new row, "the account's bounds' first floor", sends `cv_floor_ratio`'s formula a NaN on row
  20, S point 4 at 240, the 미지급형 at 납입완료, and asks `cv_pp(0)` and
  `check_av_bounds_resid(0)` NaN, `av_pp(0)` and `cv_std_pp(0)` numbers, and
  `check_av_bounds` False. The comment above `FLOORS` says which path each NaN takes, and
  names the three bounds no NaN of their own reaches, the account's `max` and its bounds'
  second and third floors, their order unobservable while the `min` and the first floor are
  written value first (N2 and N4 equivalent, as Cancer's review named F08).
- *Finding 5* (`12d0ed5`). The ten-billion test takes, on both grids, beside the committed
  points, the anchor at 납입완료 made wholly waived at ten billion policies (`policy_count` 0,
  `pols_waived_init` 1e10), asserting every check True and its largest roll-forward residual
  above `roll_fwd_tol`, the tolerance of the paying strand alone. The tolerance test reads,
  beside the anchor's twin, the anchor at 납입완료 with 10,000 paying policies and 10,000
  waived, for the three checks a count enters (`COUNT_SCALED`, asserted to be
  `check_pols_roll_fwd`, `check_exit_total` and `check_net_cf`), each residual at 0.9 and
  1.1 of the tolerance both strands give; the point is past its birth, where
  `check_cover_at_birth`'s range is empty, so it is read for those three alone.
- *Finding 6* (`12d0ed5`). A new test,
  `test_the_child_s_waiver_rate_past_1_is_refused_in_its_window_alone` (4 cases, by default),
  writes the male cancer and cerebral incidences at one 만나이, 0.9 and 0.2, adding the pivot
  where the table has none, asserts the waiver rate passes 1 there and at no other age from 0
  to 100, and holds the window's ends: on the point issued at 5, 20년납, its last paying 만나이,
  24, refused, the message whole, and 25 accepted, the point projecting finite numbers with
  every check True; on the 태아 anchor, 만나이 0, inside the P코드 carve-out, accepted, and 1,
  the window's first age, refused. Its name holds "rate_past_1", so the rates' selection the
  review ran reaches it.
- *Finding 7* (`12d0ed5`): *KR6* below.
- *Finding 8*. `proj_len()`'s docstring (`a5eaf60`, with findings 1 and 2); and in `f299487`
  `model-sec.md`'s *Tests*, rewritten to what the module holds now (the tolerance test's two
  points, the order rows in every stretch, the waiver window's ends, the floors each by a
  NaN of its own and the three no NaN reaches, the held values on the points read), its list
  of the columns the projection reads on some points alone, every one from a probe of the
  committed points under the harness's `sweep` (`m7r/probe/columns.py`, `model_point()`
  replaced on the read model by a recorder of the keys its readers index: `payer_age` and
  `payer_sex` where the 계약자's waiver is attached; `birth_month` and `premium_foetal_mth` on
  a 태아 point, `sa_neonatal` there when valued before the module's cover ends;
  `reduction_mths` off 태아 points; `cv_floor_ratio` on the 미지급형 and graded forms;
  `prem_discount_rate` inside a discount's window; `surr_chg_cap_pp_init` in force; and
  `waiting_mths`, `prem_discount_mths`, `hosp_daily` and the `sa_*` but `sa_disability` and
  `sa_neonatal` on every point with a month of cover; `policy_id` read by no formula), and
  the 납입기간 menu written out; the conventions' three comments the rebases merged, each entry
  now on lines of its own; and the `sec_kr` job's comment, Child's times as this rework
  measured them, "about eighteen over its core and nearly two hours over its full grid". In
  `12d0ed5`: the `FLOORS` comment (finding 4), the held test's docstring naming the points
  it reads, by default and on the full grid, the narrowing recorded below, and
  `TestHistory`'s first test asserting `claim_count_pp(0)` as its formula forms it from the
  ledgers, beside the diagnoses and the surgeries, the point born and in cover there.
- *Finding 9*: *Corrections to the record* below.

*Corrections to the record.*

`records/M7.md` and the plan's *Record — M7*, which this rework does not edit:
- "`45dda7a` changes 17 files, 9,229 lines added and 1,375 removed": as landed, 9,228 and
  1,374, the registry's header comment merged in the cherry-pick; the build's `1d31f62` had
  9,229 and 1,375.
- *Measured*, the full grid: it passes whole on the landed tree, every one of its 1,533
  cases, in two parts, the splice class in one process and the rest in another (the
  review's gate, 1 h 52 min); the record's run of 18 failures was the module edited under the
  run and C2 not yet frozen. On this rework's trees it passes whole again, in two parts,
  1 h 54 min of wall (*The gate*).
- *Measured*, the gate's default run: its peak, 4,767 MiB, was past KR6's 4.5 GiB, and the
  record said nothing of it: its cause the splice class, its fixture's two S models projected
  whole and the 17 S points T2 swept held to the class's end. The release takes it to 4,321
  MiB (*KR6*).
- *Departures* 16, the default run's time against KR6's five minutes: read against the
  machine's hour, with the next cut that keeps every kind costed (*KR6*).
- *Departures* gains 17, *the held test's points*: the test asks each value no point refuses
  on the 30세만기 point at 359, the anchor issued 13 months on and a one-row frame by
  default, and on the core's four points and the one-row frame on the full grid, not on every
  committed point as JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*,
  asks: every committed point would cost the full grid some three quarters of an hour more
  (its twenty full cases took 23 to 32 s each on five points in the review's run), as
  Cancer's *Departures* 12 was recorded and accepted. Recommend accept.
- *Departures* 12, "one floor no NaN reaches": three more, the account's `max` and its
  bounds' second and third floors (finding 4).
- *Carried into the C step* gains: the expense inflation's power is refused below −1 at E,
  so the compiled model meets no base below 0 and C's `pow` no NaN there; NaN and plus
  infinity reach it as before, and the overflow carried (a finite rate past about 1e2.5 a
  year over 1,441 months) stays carried. And `issue_age_min` 0 or more and `Data`'s issue age
  0 or more bound every frame from issue to 1,321 months whatever the References are set
  to, the 만기 ladder's top `Data`'s: the caches the C step sizes from the contract's bounds
  hold every frame the E step accepts, issued at most `future_horizon_mth` on.
- *What exists now*: "a 납입기간 off its menu (10 to 30 years)": the menu is 10, 15, 20, 25 or
  30 years, as `Data`'s rule 9 and its message say.
- *Faults*: "47 were caught by the test meant to catch them" held of the classes the build
  reached; findings 3 to 6 are the classes it did not: the order of rule 18, of rule 14's
  parts and of the six tables' checkers; the account's `min` and its bounds' first floor by a
  NaN of their own; the count checks' tolerances on the second strand; and the child's waiver
  window's two ends.

*The faults.*

Each in a copy of its own of `git archive de09560 lifelib/libraries/krlib tools .github`, by
the review's runner (`review/M7/faults/faults.py`, imported by `m7r/faults/rework.py`, which
sets only the base tree and adds the rework's own), hard links but for the file the fault
edits, never in the worktree; each against the tests the review named for it, `-x`, by
default, under `prlimit --as=6000000000`, outside the slots under the cap of 1,900 MiB
(`m7r/bin/capped.py`), one at a time, every one under 560 MiB. Results in
`m7r/faults/results.jsonl`, logs in `m7r/faults/logs/` and `light_log.txt`, `own_log.txt`.
`de09560`'s Child files are the final tree's but for the splice class's release and the
every-state test's place in it, which no fault's tests reach, `_read_back`'s docstring, and
`_run_sec`'s UTF-8, which changes nothing here, a Linux pipe taking UTF-8 already; and its
shared files the final tree's but for LTC's entries.

- *The review's ten missed*, each re-run as the review wrote it, with the tests it named:
  every one caught, each by a test meant for it, all by the default run's tests:
  - O1: the lapse-basis test's "beside a ledger drained in utero (rules 17, 18)", 8 s;
  - O2: `MALFORMED`'s "a twin partly waived and a twin carrying a cap (rule 14's order)",
    8 s;
  - O3: `UNREADABLE`'s "a mortality age missing and a rate past 1 (rules 4, 5)", 39 s;
  - T7: the waiver window's "the 태아 point's 만나이 inside the carve-out", refused under the
    fault, 28 s; T8: its "the ordinary point's last paying 만나이", accepted under it, 24 s;
  - N1: `FLOORS`' "the surrender charge's run-off floor and the account's min", the account
    the cap under the fault, 35 s; N3: its "the account's bounds' first floor", the
    residual 0.0 and the check True under it, 48 s;
  - L1, L2 and L3: the tolerance test on the anchor at 납입완료 with 10,000 policies a strand,
    each check True at 0.9 of both strands' tolerance as shipped and False under its fault
    (`check_net_cf` at 0.9 of ₩200,000; `check_exit_total` at 0.9 of 0.001922), 182 s, 193 s
    and 220 s (the selection runs the NaN-residual test's twelve cases first); and L1 again
    with `-k ten_billion`, the ten-billion test's core case failing on the wholly waived
    row, 11 s.
- *The rework's own seven*, each on a new refusal's edge, its order, or the window's far
  end, by default:
  - R1, the inflation refused at −1: `DOMAINS`' "inflation_rate at -1", 41 s;
  - R2, the inflation refused below −2 alone: `DOMAINS`' "inflation_rate at the float below
    -1", 50 s;
  - R3, `issue_age_min` held whole alone: `DOMAINS`' "issue_age_min at the int -1", 48 s;
  - R4, `Data`'s issue age held to −10 or more: `MALFORMED`'s "an issue age of -1", 6 s;
  - R5, the issue age's sign read before the columns' wholeness: `MALFORMED`'s "an issue age
    of -1 and prem_discount_mths fractional (rule 8's order)", 7 s;
  - R6, the inflation refused before `comm_renewal_rate`: `ORDER`'s pair "comm_renewal_rate
    below 0 before inflation_rate below -1", 48 s;
  - R7, the waiver window held a year past 납입완료: the window's "the 만나이 after the ordinary
    point's 납입완료", 22 s.
  Every one caught by default.

The review's three equivalent mutants (N2, N4, C6) were not run again: the rework adds no
NaN path to the account's `max` or its bounds' second and third floors, and rule 11's 태아
clause stays unobservable, rule 10 holding every 태아 point at issue age 0, below 15.

*The gate.*

On the shared 4-CPU machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, each heavy run in
a `heavy.sh` slot of its own, other agents' runs beside it, loads 1.9 to 7.0; timed by
`scratchpad/bin/timed_cpu.py` (elapsed, the children's CPU, their peak resident memory, the
1-minute load at start and end); logs in `m7r/final/`, and in `m7r/gate/` for the runs
before the first rebase. The tip moved four times while the final gate ran, each time by
files no Child run reads or as said, and each run is given with its tree: the final tree is
`f299487`; `e95ed3b` is it but for Pension's C step, its files and its entries in the shared
ones; `b5e3b7d` is `e95ed3b` but for Medical's files, the compiled conventions' Medical pin
and the plan; `ffa7152` is `b5e3b7d` but for the C2 tolerance's commit, `kr_sec_support.py`'s
`FINGERPRINT_RTOL`, 1e-12 there and 1e-10 since, which C2, passing at the first, passes at
the second, and the harness tool and its tests; and `aa8d68d` is `ffa7152` but for
Immediate's files, the six other modules' runner fix, the plan and two lines of Child's
`_run_sec` docstring, rewrapped into as many lines.

- *The module by default* (`-m "not cython"`), on `ffa7152`: 582 passed and 993 skipped
  (M7's 539 and 994), C2 among the passed; 1,026.8 s wall, 909.6 s of CPU, peak 4,320 MiB,
  load 7.0 to 2.1. Before the first rebase: on `671362a`, with the release, the same counts,
  1,443.6 s wall, 1,051.3 s of CPU, peak 4,321 MiB, load 3.7 to 7.4; on `de09560`, without
  it, 1,115.1 s, 1,016.3 s of CPU, peak 4,765 MiB, load 4.6 to 4.2.
- *The full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`), in two parts as the review
  ran it, every one of its 1,533 cases passed, 1 h 54 min of wall: the splice class, `-k
  TestTheSplice`, in the big slots, on `aa8d68d`: 983 passed, 592 deselected, 5,095.8 s wall,
  4,496.0 s of CPU, peak 5,437 MiB, load 5.3 to 2.1 (the review's 4,558.0 s, 4,512.2 s of CPU
  and 5,556 MiB); every state 378.0 s, run first now, the class's setup 108.7 s and its
  teardown 26.2 s, no point released on the full grid; the floors test, `-rP`, each
  residual's largest parting as the review found it, `check_net_cf_resid` 1.965e-11 at
  `cap7-d1` against its floor of 1.0, `check_pols_roll_fwd_resid` 2.220e-16 at `cap1-d12`
  against 1e-11, every other 0, each at least ten times inside its floor. The rest, `-k "not
  TestTheSplice"`, outside the slots under the cap of 1,900 MiB, on `b5e3b7d`: 592 passed,
  983 deselected, 1,765.4 s wall, 1,752.6 s of CPU, peak 1,441 MiB, load 2.6 to 3.8 (on
  `de09560` before the first rebase: the same counts, 2,159.9 s wall, 1,844.8 s of CPU, peak
  1,438 MiB, load 4.2 to 4.7).
- *The conventions' `Child_KR` cases* (`test_model_conventions_kr.py -k Child_KR`, the big
  slots), on the final tree, the module merged with Pension's lines: 66 passed, 2 skipped,
  617 deselected, as in the review (`Child_KR_SEC`'s 37 and 1, `Child_KR_S`'s 29 and 1);
  338.0 s, 314.4 s of CPU, peak 5,789 MiB, load 6.6 to 4.8 (on `b5e3b7d` the same counts,
  341.7 s, 5,878 MiB; on `de09560`, 309.3 s, 5,790 MiB).
- *The compiled conventions* (`test_compiled_conventions_kr.py -m "not cython"`, one slot),
  on the final tree: 89 passed, 24 deselected (the review's 69 and 12, the C steps since
  adding theirs, Pension's last), the `sec_kr` matrix's job cases among them, the merged
  workflow's comment read by them; 356.5 s, 233.1 s of CPU, peak 4,689 MiB, load 7.0 to 6.0.
  On `b5e3b7d`, before Medical's pin and Pension's C step, 84 passed and 21 deselected,
  198.8 s, 196.0 s of CPU, 4,689 MiB. A first run on `de09560`, outside the slots
  under the cap of 1,900 MiB, was ended by the cap at 1,922 MiB (the review's peaked at
  1,424 MiB) and ran again in a slot, 79 passed and 18 deselected, 4,691 MiB.
- *The checks*, on the final tree: `gen_sec_points.py --check Child_KR_SEC`, "the generated
  files are current", 30.8 s, 30.5 s of CPU, 1,357 MiB; `gen_sec_fingerprint.py --check
  Child_KR_SEC`, "Child_KR_SEC reproduces its fingerprint", 112.5 s, 94.1 s of CPU, 4,058
  MiB, load 4.8 to 4.9, in a slot; `check_sec_harness.py`, exit 0, krlib's copy 149 statements compared, 77
  and 93 set aside (the review's 85, the C steps since adding their helpers), krlib's
  `FINGERPRINT_RTOL` its one allowed divergence; `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run`, 0 files, the rework adding no cell; `gen_citation_links.py
  lifelib/libraries/krlib --dry-run`, no change, 460 source tags checked; `doccheck.py`,
  under the cap of 1,950 MiB, 625 pages, 0 warnings or errors, 360.9 s, 354.0 s of CPU,
  1,815 MiB; the worktree clean after each. On `b5e3b7d` the same,
  `gen_sec_points.py --check` 23.6 s, the fingerprint reproduced in 96.9 s, 96.7 s of CPU,
  4,058 MiB, load 3.3 to 3.1, the harness's 91 set aside; and `doccheck.py` on `e95ed3b`, 625
  pages, 0 warnings or errors, 379.8 s, 366.8 s of CPU, 1,808 MiB.
- *krlib's whole suite*: not run, as the coordinator's word has it: the rework changes two
  shared files, each in a comment alone, `test_model_conventions_kr.py`'s three entries and
  the `sec_kr` job's comment.
- *Names*: no CSV changes (`git diff --stat 72412eb -- '*.csv'`: none); `names_search.py`
  on the product's 8 CSVs, 85 terms from `sources.md`: no hits. In the 615 lines the three
  commits add, those 85 terms and 58 more, §6.7 *Names*' hosts, products and form codes and
  the market's carriers in Hangul and Latin, 143 terms searched NFKC-folded and
  case-insensitive, short Latin tokens as whole words: no hit.

*KR6.* Finding 7, decided as the review's first option; the second, tried as the coordinator
allowed, inside the splice class's fixture and its ordering, is taken in its second form.

- *The peak's cause*, measured: a plugin writing the process's resident memory after every
  phase of every test (`m7r/opt2/plugin/rss_log.py`), on the splice class alone, `-k
  TestTheSplice`, by default, on the tests of `de09560` (`m7r/opt2/rss.txt`). The class's
  fixture holds 4,106 MiB once set up: two S models, the main pair's 18 points and the
  formula pair's 13, each point projected whole by the generator, which reads every S
  point's `result_cf()` for its twin row, and the core's rows' states, beside the two SEC
  models. T2 then sweeps the 17 S points its core reads, some 35 MiB each, to 4,738 MiB at
  its end, the peak, 4,766 MiB, reached in the formula pair's cases; nothing after T2 adds
  to it. The class alone peaked at 4,768 MiB, as the whole default run did, 4,765 (the
  rest of the module stays under 1.5 GiB: the full grid's second part, 1,438 MiB).
- *The second option, first form* (`m7r/opt2/variant`, a scratch copy of the tree): T2
  releasing each S point once it has compared its last core row, but the points a later
  test of the class reads, 8, 9, 10, 16 and 18 of the main pair and 9 of the formula pair.
  The class alone peaked at 4,802 MiB and took 369.6 s, 351.3 s of CPU at load 4.7 to 5.7,
  against 4,768 MiB and 287.1 s, 285.3 s of CPU at 2.6 to 3.3 as it stands: the every-state
  test, after T2, took 58.1 s against 12.6 s, its generator projecting afresh every point T2
  had released, every S point's twin row reading its `result_cf()`. Not taken.
- *The second form*, taken (`3497126`): the every-state test moved first in the class, so
  that it reads the points the fixture projected before any is released, and T2 releases
  each S point once it has compared its last core row, but the two T3's core futures read
  after it, 9 and 16 of the main pair (the block reads 9); under `KRLIB_SEC_FULL=1` T3 reads
  every point and none is released (`_S_LATER`, `_T2_LAST`, `_done_with`). On the class
  alone (`m7r/opt2/rss_variant.txt`): peak 4,321 MiB, reached in T2's first case, after
  which the class's memory falls as T2 releases its points, to 3,204 MiB at T2's end; 267.7
  s, 246.7 s of CPU at load 4.6 to 3.9, against 287.1 s and 285.3 s, and 311.8 s and
  251.4 s at 5.6 to 4.7 with the plugin, as it stands: the class's teardown 10.8 s against
  26.7 to 31.2, the every-state test 18.4 s against 12.6 to 16.9. Under 4.5 GiB, the run
  no longer. The whole module by default with it, on `671362a`: peak 4,321 MiB against
  4,765 without it on `de09560`, the same 582 cases passed, 1,051.3 s of CPU against
  1,016.3 (loads 3.7 to 7.4 against 4.6 to 4.2); and on the final tree's tests, 4,320 MiB,
  909.6 s of CPU, the splice class's teardown 15.6 s against 31.2. Under 4.5 GiB, by
  288 MiB.
- *The time*, read against the machine's hour (JPLIB-SEC-PLAN.md §4, *Decided at the review
  of the Close's second part*). On the final tree's tests, 582 passed and 993 skipped (M7's
  539 and 994), 1,026.8 s wall, 909.6 s of CPU at loads 7.0 to 2.1; on `671362a`, 1,443.6 s
  wall at 3.7 to 7.4, 1,051.3 s of CPU; on `de09560`, before the release, 1,115.1 s wall,
  1,016.3 s of CPU at 4.6 to 4.2; the review's 943.6 s of CPU for M7's tests at 5.4 to
  3.1, the rework's new cases some 40 s of it. The same work ran between 910 and 1,051 s of
  CPU at the hours it met. The hour's factor,
  the same work at two loads: the fingerprint's check took 103.4 s of CPU at load 5.7 to
  4.9 here and 88.0 s at 2.0 in the review, 1.18, which puts the run at some 770 to 860 s
  of CPU at a quiet hour, 13 to 14 minutes, near three times KR6's five. Its slowest, by default: the
  committed pass's setup 157.8 s (*Decided at the review of M11* keeps it), the history's
  setup 116.1 s (three K14 rows, each read from S on tables of its own, the strands, the
  ledgers and the cap, a kind each), the splice's setup 106.3 s, the edges test 50.8 s (an
  edge a kind), T6 36.2 s, the splice class's teardown 31.2 s, which the release cut to 15.6,
  and T4's core scaling 29.1 s. The next cut that keeps every kind: the held test's three
  rates no cell reads, `decl_rate`, `min_guar_rate` and `avg_decl_rate`, at NaN by default
  (12.5, 12.7 and 9.7 s on `de09560`, 16.1, 14.2 and 13.4 s on the final tree's tests),
  the same kind asked three times, to one by default and the two others on the full grid,
  some 22 to 28 s, 3% of the run; the cut after it would drop a kind.
  Not taken: every fault of the review's and the rework's is caught by default as the module
  stands, and no cut that keeps every kind brings the run near five minutes at any hour.

*Decisions for the orchestrator*, each with a recommendation:

1. *KR6's second option, in its second form*: the every-state test moved first in the splice
   class and T2 releasing each S point it is done with, the default run's peak 4,320 MiB
   against 4,765, its time no longer. Recommend accept: it stays inside the class's fixture
   and its ordering, as the coordinator allowed, and no case moves out of the default run.
2. *The default run's time*, *Departures* 16, read against the hour: 910 to 1,051 s of CPU
   on the final tests, some 13 to 14 minutes at a quiet hour; the next cut that keeps every
   kind, the held test's three unread rates to one by default, costed at 22 to 28 s and not
   taken. Recommend accept, as Cancer's sixteen and CI's fifteen minutes were.
3. *Departures* 17, the held test's points, the core's four and the one-row frame on the full
   grid, not every committed point (some three quarters of an hour more). Recommend accept,
   as Cancer's *Departures* 12.
4. *`Data`'s rule 8 refusing an issue age below 0*, the review's parenthesis taken beside
   `issue_age_min`'s domain: the column named where an extract carries it, every order row
   kept. Recommend accept.
