### Review — M0, items 1 to 6 (the shared SEC infrastructure)

**What was reviewed.** The fifteen commits `c62f280..d9dbec8` on `claude/dreamy-newton-23mpnk`,
`09beb37` to `d9dbec8`, which are the builder's `5cee4f8` to `b50fb4d` on
`worktree-agent-aa3dbfb237e69934d` cherry-picked: each pair's patch id is the same, and
`git diff b50fb4d d9dbec8` touches `KRLIB-SEC-PLAN.md` alone, `c62f280`'s findings. They were
read against KRLIB-SEC-PLAN.md §0, §2 (KR3, KR4, KR5, KR7), §3 items 1 to 6 and the exit,
§6 where it names M0's files, §7 and §9; the builder's brief and record; JPLIB-SEC-PLAN.md §3,
*Record — M0* with its *Review and rework*, and §4 whole; and CLAUDE.md's two rules.

Every run was made on a clone of the repository checked out at `d9dbec8`
(`review/M0/base`, tree `18202d1f`, the tree of the review's worktree since its
fast-forward to `d9dbec8`); nothing ran at `85a929a`. Each fault went into a copy of that
tree (`review/M0/ft`), or of it with a stand-in `Term_KR_SEC` (`review/M0/si`), one fault at
a time, each edited file restored after and compared byte for byte
(`review/M0/scripts/run_fault.py`, its outputs in `review/M0/faults/`). Nothing in the
repository or any worktree was changed but the review's own worktree's fast-forward, which
the coordinator asked for.

**In short.** No number is wrong: every count, size and expectation re-derived below agrees
with the record. Eight findings: five gaps in what the tests hold, two in prose and one in the
record. 34 faults were written and 33 run: 22 caught and 11 missed, nine under findings 1 to
5, B2, a krlib-only edit to its build tool's docstring, which KR4 accepts, and C1, a fault in
the one test that holds what it would hide, which no test can hold; B3, B1 in all four build
tools at once, was not run. The gate agrees with the record in every count; times and peaks
differ, krlib's suite's peak by 1.2 GiB (*The gate*).

**The findings.**

1. *A gap in what the tests hold: the report hook's skips before a test's body, and the
   shard without the variable* (H2, H4).
   - `pytest_runtest_makereport` turns a skip into a failure "whatever skipped it", and its
     docstring names the case it exists for: a compile test that skips before its body runs,
     "got empty parameter set", when the registry holds no model at stage `"EC"`. Every probe
     of `test_conftest_kr.py` skips in its body, so that half is held by nothing.
   - H2, the hook narrowed to `report.when == "call"`, passes `test_conftest_kr.py` (6
     passed), the toolchain shard under `KRLIB_REQUIRE_CYTHON=1` (1 passed, 1,971 deselected)
     and `test_compiled_conventions_kr.py` (7 passed, 14 skipped); the default suite sets no
     variable, so nothing else can see it. On a probe beside a copy of `conftest.py`
     (`review/M0/probe_h2`), a `cython` test over an empty parameter set and one whose
     fixture skips each fail as shipped, "KRLIB_REQUIRE_CYTHON=1 forbids a skip, and it
     skipped: Skipped: got empty parameter set for (model)", and are skipped under H2.
   - H4, the collection hook refusing a shard that keeps no compile test whether or not
     `KRLIB_REQUIRE_CYTHON=1` is set, passes `test_conftest_kr.py` and the toolchain shard,
     and the default suite sets no shard: no run sets the shard without the variable, where
     the docstrings make the refusal the variable's alone ("fails a shard that selects none
     under ``KRLIB_REQUIRE_CYTHON=1``").
   - The probes are jplib's, uklib's and uslib's, so the same two gaps are theirs.
   - *Fix:* `PROBE_KR` gains a `cython` test over an empty parameter set, and one whose
     fixture skips, each held failed in the run under `KRLIB_REQUIRE_CYTHON=1` (an error,
     as pytest reports a failed setup) and skipped under the other libraries' variables;
     and a seventh run, `KRLIB_CYTHON_SHARD=toolchain`, `-m cython`, `-k "not probe_kr"`,
     without the variable, exits 0. The other libraries' probes are carried for their
     owners.

2. *A gap in what the tests hold: the build tool's `-Werror=incompatible-pointer-types`*
   (B1, B3).
   - The toolchain test's docstring says the tool tells gcc and clang "to fail on a pointer
     of the wrong type, as gcc 14 does, and the test reads the compiler's command lines in
     the build's log for both". It holds `-ffp-contract=` to its literal, `off`, but each
     line to `build_sec_cy.NO_INCOMPATIBLE_POINTERS`, the tool's own constant, whatever its
     value.
   - B1, krlib's copy passing `-Wincompatible-pointer-types`, a warning, passes the
     toolchain shard and the compiled conventions. By `grep`, no test of any library holds
     the constant's value: uslib's, uklib's and jplib's toolchain tests read it as their
     own copies give it, so B3, the same edit in all four copies at once, which keeps them
     byte for byte as KR4 asks, would pass their shards too (not run, *The faults*). And
     uslib's and uklib's `spec_sec.py` comments and jplib's SEC modules lean on it: "gcc
     and clang refuse the build under `-Werror=incompatible-pointer-types`, which the
     library's `build_sec_cy.py` passes on Linux and macOS".
   - *Fix:* krlib's toolchain test asserts the literal `-Werror=incompatible-pointer-types`
     in each compile line, as it asserts `-ffp-contract=off`. uslib's, uklib's and jplib's
     toolchain tests have the same line, carried for their owners.

3. *A gap in what the tests hold: the toolchain test's sizes* (TC1, TC2, TC3).
   - The docstring derives the spec from `product-spec.md`'s contract, `("t",)` 854,
     `("k",)` 9, `("x",)` 96 and `("x", "m")` (96, 73), and the derivation is right (*What
     was re-derived*). The test holds every shipped point inside the contract its constants
     state, and every compiled cache at the sizes `cache_sizes()` computes from the same
     constants; neither holds the constants, or the sizes, to the derivation.
   - TC1, the 90세만기 dropped from `EXPIRY_AGES`, an option no shipped point takes, so the
     frame is 61 years and the spec's `t` 734 and `m` 63; TC2, `t`'s look-ahead dropped,
     853; and TC3, a 40-year term admitted, `x` 106: each compiles and passes. TC1's and
     TC2's caches are smaller than the contract needs (a 90세만기 point from 19 reads `t` to
     852 and `m` to 71), which a compiled cache refuses with `IndexError` (F4), and the
     sample's points, 480 months at most, cannot show it.
   - JPLIB-SEC-PLAN.md §4, *Settled by IncomeTerm's C step*: "The spec's derivation test
     holds every size, the inner widths among them, and a size fault is injected where the
     sample does not reach."
   - *Fix:* assert `cache_sizes()` equal to the derived literals, and the contract's
     constants equal to `product-spec.md`'s menu written out, so that a change to either is
     a reviewed change of both. jplib's toolchain test has the same shape, carried.

4. *A gap in what the tests hold: where `cython_kr`'s legs run* (W2; W9).
   - `test_the_workflow_wires_krlib_s_jobs_to_krlib` says `cython_kr` "compiles on
     `ubuntu-latest` and `windows-latest` ..., MSVC's build being half of what the compile
     tests hold", and holds the matrix's `os` list, not that a leg runs on its system.
   - W2, `runs-on: ubuntu-latest` with the matrix unchanged, passes the job tests of all
     four libraries (19 passed, 2 skipped): the leg named for Windows would build with gcc
     on Ubuntu, and MSVC would build nothing, every leg green. No test of any library reads
     `runs-on`.
   - W9, the job's Python at 3.11, passes too. At M0 its one test compiles an S model and
     passes there; from the first guarded compile test, at M2, a skip at the guard fails
     the leg under `KRLIB_REQUIRE_CYTHON=1`, so it is not silent for long.
   - *Fix:* the wiring test asserts `runs-on: ${{ matrix.os }}` for `cython_kr`, and for
     `sec_kr` from M1, and may assert the job's Python. `cython_us`, `cython_uk` and
     `cython_jp` are held no better, carried.

5. *A gap in what the tests hold: KR5's exemption from the tag test* (V3).
   - `test_the_generated_inputs_alone_are_exempt_from_provenance` holds the exemption both
     ways for the column test and one way for the tag test: each exempt file in `GENERATED`
     carries no `provenance` column, which the tag test skips whatever the exemption says.
   - V3, the tag test leaving out `PROVENANCE_EXEMPT`'s names alone, the module's loop
     before M0, passes the exemption test and every provenance test of the module (21
     passed under `-k provenance`). A generated companion keyed by `point_id` that carries
     a `provenance` column, as uslib's `premium_schedule_sec.csv` does, would then be exempt
     from the column test and held by the tag test, against the docstring: "The files
     exempt from the previous test are exempt from this one, for the same reason".
   - *Fix:* `GENERATED` gains an exempt companion keyed by `point_id` with a `provenance`
     column whose cells begin with no tag, which both tests must pass.

6. *Prose untrue to the plan: `kr_registry.py` on `closing_pols_if`.*
   - Its docstring says "which krlib product needs one, if any, is for the plan's §6 to
     find, and no entry carries it yet". At `c62f280`, under the commits, §6.10 has found
     it: "`closing_pols_if` does not fit (krlib's measure opens the month)", and its
     *Decided* 1 and §9 item 15 give `Immediate_KR_S`'s `pols_if`, the obligation open at
     the start of the month, a key of krlib's own, `obligation_pols_if`, confined to
     `Immediate_KR_SEC` from M15.
   - The build was made on `1ea747b`, whose §6 was a placeholder, and landed on
     `c62f280`, which writes it; jplib's M0 review found the same sentence stale in
     `jp_registry.py` (its finding 7).
   - *Fix:* "the plan's §6 finds no krlib product that needs one; it finds
     `Immediate_KR_S`'s `pols_if` the obligation open at the start of the month, which a key
     of krlib's own, `obligation_pols_if`, marks from M15 (§6.10, §9 item 15)". The
     conventions' `CLOSING_POLS_IF` comment may say the same.

7. *Prose: four paragraphs left broken mid-line.* The record says each paragraph whose words
   changed was rewrapped to 92 columns; four keep a short line inside them:
   `tools/check_sec_harness.py` line 48 ("``kr_registry``, ``KRLIB_`` and ``_kr_sec``
   (:data:`COPIES`).", the paragraph going on below it) and line 126 ("every copy compared
   agrees with"); the workflow's header, line 49 ("# no library runs no job but `changes`.
   A push to main and a"); and `test_compiled_conventions_kr.py` line 106, "# the" alone.
   *Fix:* rewrap the four, words unchanged.

8. *The record.*
   - *Carried*: "Whether a krlib product needs `closing_pols_if`, Immediate_KR_SEC's in
     particular, is §6's to find." §6.10 and §9 item 15 have found it (finding 6).
   - *Carried* leaves out krlib's `index.md`: its *Library contents* table lists no
     `build_sec_cy.py`, which M0 put at the library's root and which uslib's, uklib's and
     jplib's tables list (KR8, "`build_sec_cy.py` in its contents"). jplib's M0 record
     carried the same item to its documentation step.
   - *Measured* and *Carried, Memory*: the suite peaked at 7,582 MiB here, against the
     record's 6,353 (the coordinator's baseline before M0 peaked at 7.75 GiB), the
     collector's timing moving it, as JPLIB-SEC-PLAN.md §4, *Decided at the review of the
     Close's second part*, found. "krlib's suite peaks at 6.4 GiB in one process" is better
     6.4 to 7.6 GiB; the advice of 9 GB free stands.
   - The record names the build's commits and its base, `1ea747b`; they landed as
     `09beb37` to `d9dbec8` on `c62f280` (the coordinator's map). The record appended to
     the plan cites the landed ones.

Not findings, for the record:
- The builder's stray `/nonexistent/x`, 21 MB, outside the repository, is still there, for
  the owner to delete.
- Prose in other libraries that M0 could have made stale, checked as jplib's review did:
  jplib's `conftest.py` ("**Three libraries in one process.** uslib's and uklib's
  `conftest.py` register the same three markers") and its check tests' "the other copy"
  hold of what they name, and none says those are all; none is false.

**What was re-derived.** Each by a route of the review's own.
- *The harness copy.* `jp_sec_support.py` with the three spellings changed by `sed`, diffed
  with `kr_sec_support.py`: outside the product specs every difference is prose, the
  module docstring's first two paragraphs and thirteen lines of docstrings and comments
  naming `cython_kr`, `sec_kr`, `test_compiled_conventions_kr.py`,
  `test_cython_toolchain_kr.py`, `"Term_KR_SEC"` and `test_model_conventions_kr`; the
  region is jplib's opening comment read for krlib and `SEC_SPECS: dict[str, SecSpec] = {}`,
  10 lines; 1,158 + 1 + 10 + 1 + 2,411 = 3,581 lines, none past 92 columns. The builder's
  generator, run with `--check` on the tree, says the file is current. No word of jplib's or
  uklib's is left in krlib's prose but the citations.
- *The statement counts.* An `ast` count of the review's own: 149 top-level statements
  outside the markers in each file, 148 by name and the registry's import, compared once
  read as uslib's; 77 inside uslib's markers and 1 inside krlib's. `check_sec_harness.py`
  agrees, under Python 3.13.18 and 3.11.18: uklib's over 149 with 77 and 76, jplib's with
  77 and 91, krlib's with 77 and 1, exit 0.
- *The toolchain sizes.* Every contract `product-spec.md` admits, enumerated through
  Term_KR_S's formulas: issue at 19 to 65; 10, 20 or 30 년만기, 60, 65, 70, 80 or 90 세만기
  above the issue age, and 갱신형 10-year cycles to 80. The longest frame is 852 months, the
  cycle index at most 7, the oldest attained age 94, `mort_table_mean`'s start age at most
  79 (the anchor's 40 inside) and its length at most 71: `t` 854, `k` 9, `x` 96 and
  `(x, m)` (96, 73), the test's. No shipped point lies outside the contract.
- *The harness tests' expectations,* Term_KR_S run afresh: frames 240, 240, 480, 120, 240,
  240, 180, 360, 420 and 240 months; `pols_if(12)` 0.9534729149999999 and `pols_death(0)`
  4.605332987672739e-05 on point 1; `claims_lapse` 0 in every month; `expenses(0)` 122,000.0,
  and 122,001.0 under an `expense_maint` of 2,001, moving `expenses` in 240 of 240 months
  and, of `result_cf()`'s columns, `expenses` and `net_cf` alone; 11,818 cached values on
  point 1 after the sweep, 11,816 outside `TWIN_EXEMPT_DEFAULT`'s `model_point` and
  `pols_if_init`; S's `mort_be_factor` 0.85 and `expense_maint` 2,000; sums assured of 30,
  50, 100, 200 and 500 million won; the first-year lapse rate 0.046, whose two arithmetics,
  0.003916610622698213 and 0.003916610622698211, are 3 ulps apart; the fingerprint months
  (0, 59, 119, 179, 239) of 240 rows and (0, 60, 121, 181, 242) of 243; pandas 3.0.5's
  default parser reading "0.9534729149999999" as 0.953472915, an ulp off, and
  "9.5347291499999987e-01" exactly; and the SEC table's 24 columns, 17 of them S's values.
- *The tools.* On a scratch tree of stand-in `_system.json` folders, `tools/build_sec_cy.py`'s
  lookup refused `term_life` and `whole_life`, naming jplib and uslib, found `cancer` in
  jplib and `immediate_annuity` and `variable_annuity` in uslib; with five krlib SEC folders
  added it refused all five, naming each library. The selector's doctest runs 16 examples,
  under 3.13 and 3.11, and on `c62f280 d9dbec8` it writes `krlib=true`. The four
  `build_sec_cy.py` are byte for byte one file. `kr_registry`'s five helpers are
  `jp_registry`'s by `ast`, docstrings included, and `conftest.py`'s five functions,
  `REQUIRED` and `HERE` are jplib's by `ast` with the spellings read. The 22 changed `.py`
  files parse under 3.11.18, and the workflow as YAML. `cython_kr` is `cython_jp` with the
  spellings read, but for its shard list.
- *CLAUDE.md.* M0 adds and changes no CSV. An audit hook logged every file the new modules
  opened; none lay outside krlib, `tools/`, `.github/` and the requirements (*The gate*).
  M0 changes no krlib product file and no product test module.

**The gate**, on `d9dbec8`, one heavy run at a time, each by `timed.py`, the other builder's
analyses running beside them.

| Run | The record | Here |
|---|---|---|
| krlib's suite, `pytest lifelib/libraries/krlib/tests` | 1,940 passed, 32 skipped, 606 s, 6,353 MiB | 1,940 passed, 32 skipped, 641.6 s, **7,582 MiB** (load 2.6 to 3.8); the toolchain compile 37.7 s among them |
| uslib's, uklib's and jplib's suites in one process, `-m "not cython"`, the four SEC globs ignored | 4,269 passed, 61 skipped, 87 deselected, 2,499 s, 4,445 MiB; compared with `1ea747b`'s by collection and by the eight modules M0 reaches | 4,269 passed, 61 skipped, 87 deselected, the same two modelx warnings (`Term_US_S`, `VUL_US_S` renamed), 2,338 s, 4,875 MiB, a full run on `d9dbec8` |
| frlib's suite | 812 passed, 5 skipped, 166 s, 1,417 MiB | 812 passed, 5 skipped, 149 s, 1,602 MiB |
| delib's suite | 1,131 passed, 3 skipped, 346 s, 5,040 MiB | 1,131 passed, 3 skipped, 314 s, 5,338 MiB |
| `check_sec_harness.py`, Python 3.13.18 and 3.11.18 | exit 0: 149 with 77 and 76, 77 and 91, 77 and 1 | the same, under both |
| `python -m doctest tools/select_libraries.py`, 3.13 and 3.11 | 16 examples pass | 16 pass, under both |
| `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`, the 28 uslib, uklib and jplib SEC models | 56 exit 0, 569 s, 2,901 MiB, each output that of `1ea747b`'s run | 56 exit 0, 524 s, 2,884 MiB at most; each output byte for byte the builder's run on `1ea747b`, before the tools changed (`m0/gen_before`) |
| `python tools/doccheck.py` | 585 pages, 0 warnings, 242 s, 1,687 MiB (Sphinx from a scratch `PYTHONPATH`) | 585 pages, 0 warnings or errors, 201 s, 1,678 MiB (Sphinx 9.2 installed) |
| `gen_scaffolding.py lifelib/libraries/krlib --dry-run` | 0 files | 0 files, exit 0 |
| Each toolchain shard, `<LIB>_REQUIRE_CYTHON=1`, `<LIB>_CYTHON_SHARD=toolchain`, `-m cython` | krlib 1 passed and 1,971 deselected, 42 s, 382 MiB; uslib 1 and 5,902, 34 s, 349; uklib 1 and 5,475, 42 s, 381; jplib 1 and 7,856, 48 s, 368 | krlib 1 and 1,971, 41 s, 382 MiB; uslib 1 and 5,902, 30 s, 349; uklib 1 and 5,475, 35 s, 381; jplib 1 and 7,856, 43 s, 368 |
| The 22 changed `.py` files under 3.11; the workflow as YAML | parse | parse |
| CLAUDE.md's second rule, an audit hook on every file a test opens | — | `test_check_sec_harness_kr.py`, `test_compiled_conventions_kr.py`, `test_conftest_kr.py` and the exemption and `is_sec` tests, 144 passed and 14 skipped: no file opened outside krlib, `tools/`, `.github/` and the requirements |

Every count agrees with the record. The times differ with the machine's hour and load, as
expected. The peaks differ: krlib's suite by 1.2 GiB (finding 8), the three suites' by 430
MiB and delib's by 300 MiB, each the collector's timing.

Not run, the coordinator having asked to wrap up with the machine shared: B3 and TC0 (*The
faults*); the audit hook over `test_sec_support_kr.py` (143 s) and the toolchain test,
whose reads the light modules' audit and a `grep` of the module for other libraries' paths
cover, the module reading `tools/` alone outside krlib; and `test_model_conventions_kr.py`
alone (6.8 GiB), which the suite's run includes.

**The faults.** 34 written, 33 run, each in a copy of its own against the tests meant to
catch it and the rest that could: 22 caught, 11 missed, and B3 not run. Three more are
checks, not faults, below the table: S0, S3 and TC0.

| Fault | What it does | Caught by |
|---|---|---|
| T1 | `check_sec_harness.py`: krlib's copy read with jplib's prefix, `USLIB_` to `JPLIB_` | the check, exit 1, two findings; 22 of krlib's 129 check tests, the own-copy test among them; 12 of jplib's 110 |
| T2 | `foreign_spellings` reading only the copies before the one held | 10 of krlib's check tests, `test_another_copy_s_spelling_in_a_copy_s_code_fails` on jplib's and uklib's code holding krlib's spellings |
| T3 | `KRLIB` pointed at jplib's file, krlib's spellings kept | the check, exit 1, 25 findings; 102 of krlib's check tests; jplib's name test |
| T4 | `outputs()` writing no `krlib` flag, `GATED` as it is | the selector's doctest, 4 failures |
| T5 | `_KR_` mapped to krlib's folder and uklib's harness | `test_the_sec_tools_read_a_kr_name_as_krlib_s` |
| W1 | the `changes` job's `krlib` output reading jplib's flag | the wiring test |
| W2 | `cython_kr` on `runs-on: ubuntu-latest`, its matrix as it is | **missed** (finding 4) |
| W3 | the `test` job's fourth ignore misspelt, `*test_kr_*_sec.py` | the wiring test |
| W4 | `KRLIB_SEC_FULL` set on Windows, not Linux | the wiring test |
| W5 | the 3.11 step on Python 3.11 on every system | jplib's and uklib's 3.11-step tests; krlib's skips, having no guarded test |
| W6 | a uslib node id in the 3.11 step | krlib's 3.11-step test alone, as KR7 has it |
| W7 | `cython_kr`'s pytest without `-m cython` | `test_the_cython_job_fails_a_skip_and_collects_krlib_alone` |
| W8 | `cython_kr` needing nothing, on every event | the wiring test |
| W9 | `cython_kr` on Python 3.11 | **missed** (finding 4) |
| B1 | krlib's `NO_INCOMPATIBLE_POINTERS` a warning, `-Wincompatible-pointer-types` | **missed** (finding 2) |
| B2 | krlib's copy's usage line naming jplib's product | **missed**: a krlib-only edit to its copy, KR4's accepted cost, as the record's B4 |
| B3 | B1 in all four copies at once, byte for byte | not run (the wrap-up); by `grep`, no test of any library reads the constant's value, and each toolchain test reads it as its own copy gives it, as B1's run shows for krlib's |
| H1 | the collection hook without `trylast` | `test_a_shard_counts_krlib_s_compile_tests_alone` |
| H2 | the report hook failing a skip in the call phase alone | **missed** (finding 1) |
| H3 | the `docutils` marker's skip failed under `KRLIB_REQUIRE_CYTHON` | `test_krlib_s_variables_fail_a_skip_of_krlib_s_tests_alone` |
| H4 | a shard keeping no compile test refused without the variable | **missed** (finding 1) |
| K1 | `kr_sec_support.CYTHON_SHARD` reading `JPLIB_CYTHON_SHARD` | the check, exit 1; no krlib test reads it, the check being its holder |
| K2 | a product spec rebinding `TWIN_EXEMPT_DEFAULT` | the check, exit 1, naming line 1,168 |
| R1 | `projection` admitting the position one past the last | `test_projection_refuses_a_key_the_table_does_not_hold` |
| R2 | `_parameter` taking any one parameter | `test_the_helpers_refuse_a_parameter_they_do_not_know[policy_id]` |
| V1 | a generated companion exempt where `point_id` is any column | the exemption test, on `ann_cohorts_sec.csv` |
| V2 | the exemption by name read after the suffix's first column | the exemption test, on the keyed SEC table |
| V3 | the tag test leaving out `PROVENANCE_EXEMPT`'s names alone | **missed** (finding 5) |
| C1 | krlib's 3.11-step test holding the node ids after its skip, a uslib node id in the step | **missed**: the fault is in the one test that holds them since jplib's was narrowed (KR7), and no test holds another's order; not a finding |
| TC1 | the 90세만기 dropped from `EXPIRY_AGES` | **missed** (finding 3) |
| TC2 | `t`'s size without the look-ahead, 853 | **missed** (finding 3) |
| TC3 | a 40-year term admitted | **missed** (finding 3) |
| S1 | stand-in: a point in force at 12 booked as new business at `t = 0` | `test_new_business_enters_once_at_its_policy_count` |
| S2 | stand-in: `result_cf()` opening that point on its new business alone | `test_new_business_joins_the_count_before_decrements`, and the start-of-period test read for SEC |

The checks: S0, the stand-in (Term_KR_S read under the SEC name from the builder's
`make_standin.py`, with a derived row at month 12 added), 68 passed and 2 skipped, the
record's count; S3, the every-CSV test reading no sibling, which fails Term_KR_S and
Term_KR_SEC on the stand-in, each naming the other's table, so the siblings' read is what
lets an SEC model share its twin's directory; and TC0, the toolchain test at `rtol=0`, the
docstring's "with gcc on Linux it is exact", not run here (the wrap-up); the builder ran it
(its CT4), exact.

The runs that missed were each run against every test that reads what they change: the
workflow's faults against the four libraries' workflow tests (no other test reads the
workflow, by `grep`); the hooks' against `test_conftest_kr.py`, the toolchain shard under
`KRLIB_REQUIRE_CYTHON=1` and the compiled conventions (the default suite sets no
variable); the build tool's against the compiled conventions and the toolchain shard (no
other test reads `NO_INCOMPATIBLE_POINTERS`, by `grep`); the exemption's against every
provenance test of the module; and the toolchain test's own.
