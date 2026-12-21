**Review and rework.**
- *The review.* A second agent reviewed the fifteen commits as they landed, `09beb37` to
  `d9dbec8` on `c62f280`, against the plan's §0, §2 (KR3, KR4, KR5, KR7), §3 items 1 to 6
  and the exit, §6 where it names M0's files, §7 and §9, the builder's brief and record,
  JPLIB-SEC-PLAN.md's *Record — M0* with its *Review and rework* and §4, and CLAUDE.md's
  two rules, injecting 34 faults into a copy of `d9dbec8`.
  - It re-derived, each by a route of its own, the harness copy and its statement counts,
    the toolchain test's sizes from every contract product-spec.md admits, the harness
    tests' expectations on Term_KR_S, the tools' lookups and the selector's examples, and
    audited every file the new modules open. Every count, size and expectation agreed with
    the record: no defect in the numbers.
  - Its eight findings: five gaps in what the tests hold, two in prose and one in the
    record. 22 of its faults were caught and 12 not: ten under findings 1 to 5 (H2, H4,
    B1, B3, TC1, TC2, TC3, W2, W9, V3); B2, a krlib-only edit to its build tool's
    docstring, which KR4 accepts, as the record's B4; and C1, a fault in the one test that
    holds what it would hide, which no test can hold, not a finding.
- *The base.* The rework's worktree could not fast-forward to `33c78f0`, the branch's tip:
  the landed commits are the build's cherry-picked, so the build's own are not among its
  ancestors. Its branch was reset to `33c78f0`, whose `d9dbec8` differs from the build's
  `b50fb4d` in KRLIB-SEC-PLAN.md alone, as the review found; nothing of the build's was
  lost. The rework is six commits on `33c78f0`, after item 0's.
- *How each finding was closed.*
  - *Finding 1.* The report hook fails a skip whatever skipped it, but every probe skipped
    in its body, so the hook narrowed to the call phase passed every test (H2); and no run
    set the shard without `KRLIB_REQUIRE_CYTHON`, so a shard keeping no compile test
    refused whatever the variable says passed too (H4). `4682bbd`: `PROBE_KR` gains two
    compile probes that skip before their bodies, one over an empty parameter set, as a
    test over the SEC models at stage `"EC"` is while the registry holds none, and one
    whose fixture skips; under krlib's variables each is an error, as pytest reports a
    failed setup, saying why it skipped, and under uslib's, uklib's and jplib's each is
    skipped. A seventh run,
    `test_a_shard_that_keeps_none_is_refused_under_the_variable_alone`, the `toolchain`
    shard without the variable and `-k` deselecting krlib's probes, exits 0. `_outcomes`
    reads a parametrized probe's case by its name.
  - *Finding 2.* The toolchain test held each compile line to the tool's own
    `NO_INCOMPATIBLE_POINTERS`, whatever its value, so a warning in its place compiled
    green, in krlib's copy (B1) and in all four (B3). `d3ac64e` asks for
    `-Werror=incompatible-pointer-types` as written, as the test asks for
    `-ffp-contract=off`.
  - *Finding 3.* Nothing held the contract's constants, or the sizes `cache_sizes()`
    computes from them, to the derivation: a 90세만기 dropped, `t`'s look-ahead dropped and
    a 40-year term admitted each compiled green (TC1, TC2, TC3). `d3ac64e` adds
    `test_the_spec_s_sizes_are_the_contract_s`: the constants equal `CONTRACT`,
    product-spec.md's menu written out (가입나이 19 to 65, 년만기 10, 20 or 30 years, 세만기 to
    60, 65, 70, 80 or 90, 갱신형 10-year cycles to 80, 납입기간 the whole term, 10 or 20);
    the longest frame, oldest age and most cycles equal `DERIVED`, 71, 94 and 7; and
    `cache_sizes()` equals `SIZES`, the docstring's 854, 9, 96 and (96, 73). It needs no
    compiler, so the `cython` mark moves from the module to the compile test, and it runs
    in the `test` job too; the module docstring says so.
  - *Finding 4.* The wiring test held `cython_kr`'s matrix of systems, not that a leg runs
    on its own (W2), nor its Python (W9). `97c110b`: each of krlib's two jobs, `cython_kr`
    and from M1 `sec_kr`, must run on `runs-on: ${{ matrix.os }}` and Python 3.13, read
    from its `actions/setup-python` step, through the matrix where the step reads it there
    (`_pythons`, which reads `cython_jp`'s, `sec_jp`'s and `cython_us`'s the same way).
  - *Finding 5.* Each exempt file of `GENERATED` carried no provenance column, which the tag
    test skips whatever the exemption says, so a tag test leaving out the two tables by name
    alone passed every test (V3). `68af25f`: `GENERATED` gains
    `premium_schedule_sec.csv`, a companion keyed by `point_id` that carries a provenance
    column, as uslib's does, its cell beginning with no tag, which both tests must pass.
  - *Finding 6.* `kr_registry.py` said which krlib product needs `closing_pols_if` was for
    §6 to find; §6 has found that none does. `8beefcc` says so: §6 finds `Immediate_KR_S`'s
    `pols_if` the obligation open at the start of the month, which a key of krlib's own,
    `obligation_pols_if`, marks from M15 (§6.10, *Decided* 1; §9 item 15). The
    conventions' `CLOSING_POLS_IF` comment says the same.
  - *Finding 7.* Four paragraphs kept a short line inside them. `e60abcf` rewraps each from
    its short line on, its words unchanged: `check_sec_harness.py`'s on what is compared and
    on its exit codes, the workflow header's on what a pull request runs, and
    `test_compiled_conventions_kr.py`'s comment on the `compiles` mark. `8beefcc` and
    `68af25f` rewrap their own paragraphs the same way, from the changed sentence on.
  - *Finding 8.* The record is corrected where the review names it. Its *Carried* entry
    leaving `closing_pols_if` to §6 is settled: §6.10 finds no krlib product needs it, and
    gives Immediate's opening count a key of its own (finding 6). Its *Carried* list lacked
    krlib's `index.md`, whose *Library contents* table lists no `build_sec_cy.py`; it is
    carried below, to KR8's documentation step, as jplib's M0 carried its own. And the
    suite's peak, 6,353 MiB in the build's run, was 7,582 MiB in the review's and 7,181 in
    item 0's, the collector's timing moving it: *Measured* and *Memory* read 6.4 to 7.6 GiB,
    the advice of 9 GB free standing. The record as it landed (`f8ec490`) cites the landed
    commits already.
- *The review's faults, re-run*: the ten it missed under findings 1 to 5, on a scratch copy
  of the rework's final tree, `68af25f`, each with the review's own edit and commands
  (`review/M0/scripts/run_fault.py`). Each now fails:
  - W2, `cython_kr` on `runs-on: ubuntu-latest`, and W9, on Python 3.11: the wiring test,
    "the cython_kr job's legs run on 'ubuntu-latest', not on the system each is named for"
    and "run on Python ['3.11'], not ['3.13']", the other 18 job tests of the four
    libraries passing;
  - B1, krlib's `NO_INCOMPATIBLE_POINTERS` a warning: the toolchain shard under
    `KRLIB_REQUIRE_CYTHON=1`, its compile line without the flag; the compiled conventions
    pass, reading no flag;
  - B3, the same in all four copies: krlib's toolchain shard fails; uslib's, uklib's and
    jplib's pass, their toolchain tests holding the constant still (*Carried*);
  - H2, the report hook narrowed to the call phase:
    `test_krlib_s_variables_fail_a_skip_of_krlib_s_tests_alone`, the two probes that skip
    before their bodies skipped; the toolchain shard and the compiled conventions pass;
  - H4, the shard refused whatever the variable says:
    `test_a_shard_that_keeps_none_is_refused_under_the_variable_alone`, a usage error; the
    toolchain shard passes;
  - V3, the tag test leaving out the two names alone: the exemption test,
    "premium_schedule_sec.csv line 2: provenance "the twin's premium at issue" names no
    authority", under the review's selection and under `-k provenance`;
  - TC1, TC2 and TC3: `test_the_spec_s_sizes_are_the_contract_s`, the constants or the
    sizes apart from the contract's (TC2's `t` 853), the compile test passing beside it.
- *The gate on the final tree*, `68af25f`, one heavy run at a time beside two other agents'
  runs:
  - krlib's suite module by module, each module alone, since `free -g` showed 8 available
    as it began (9,122 MB): 2,026 passed and 32 skipped, item 0's 2,024 and 32 with the two
    tests the rework adds, the seventh hook run and the sizes test. The changed modules
    among them: `test_conftest_kr.py` 7 passed in 4.1 s; `test_cython_toolchain_kr.py` 2
    passed in 40 s, nearly all of it the compile, peak RSS 381 MiB;
    `test_compiled_conventions_kr.py` 7 passed and 14 skipped in 0.4 s;
    `test_model_conventions_kr.py` 292 passed and 18 skipped in 247 s, peak RSS 6,759 MiB.
    The rest pass in the counts item 0 measured, within its times: the largest, CI's 161 in
    45 s, peak 3,185 MiB.
  - The toolchain shard, `pytest -m cython lifelib/libraries/krlib/tests` under
    `KRLIB_REQUIRE_CYTHON=1` and `KRLIB_CYTHON_SHARD=toolchain`: 1 passed and 2,057
    deselected in 37 s, peak RSS 373 MiB; the sizes test, carrying no mark, runs in the
    `test` job instead.
  - The four libraries' workflow tests, `-m "not cython" -k "job or workflow or
    harness_check"`: 19 passed and 2 skipped, the two krlib's 3.11 and `sec_kr` tests.
  - `python tools/check_sec_harness.py`: the three copies agree, uklib's over 149
    statements with 77 and 76 set aside, jplib's with 77 and 91, krlib's with 77 and 1;
    exit 0 under Python 3.13 and 3.11, which parses each of the six changed `.py` files.
    The workflow parses as YAML. The selector's doctest: 16 examples pass, under both.
    `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files.
  - Not run: doccheck, since no page changed, the files the rework changes being on none;
    and the other libraries' suites, whose files the rework does not change, but the
    workflow's header comment and `check_sec_harness.py`'s docstring, which their workflow
    tests and the check read as above.
- *Carried*, besides the record's own *Carried*:
  - the same gaps in the other libraries, whose files the rework leaves alone, for their
    owners: uslib's, uklib's and jplib's hook tests, whose probes all skip in their bodies
    and set no shard without the variable (finding 1); their toolchain tests, each holding
    its compile lines to its tool's `NO_INCOMPATIBLE_POINTERS` (finding 2, B3 above);
    jplib's toolchain test, whose constants and sizes nothing holds to its derivation
    (finding 3); and `cython_us`'s, `cython_uk`'s and `cython_jp`'s legs, held by no test to
    their systems or Python (finding 4);
  - krlib's `index.md`, whose *Library contents* table lists no `build_sec_cy.py`, for
    KR8's documentation step (finding 8);
  - *Memory*: krlib's suite peaks at 6.4 to 7.6 GiB in one process, and
    `test_model_conventions_kr.py` at 6.8 GiB alone; a whole-suite run wants 9 GB free;
  - not a finding: the build's stray `/nonexistent/x`, 21 MB, outside the repository, is
    still there, for the owner to delete.
