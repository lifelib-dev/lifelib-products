### Record — M0, items 1 to 6, done 2026-12-20

Built as §3 lists them, items 1 to 6, in fifteen commits, `5cee4f8` to `b50fb4d`, on the
plan's commit `1ea747b`, on the branch `worktree-agent-aa3dbfb237e69934d`. Item 0, the
S-side items, was left for its own builder, as the brief has it. One agent built the six in
a worktree of its own and injected faults into scratch copies of its own work: 95 in all,
of which 94 fail the test meant to catch them, and one, a krlib-only edit to krlib's copy of
the build tool, passes every test, as KR4 accepts. So no fault called for a new test;
`6a870d2` adds one the port showed missing, before the faults were run (*Departures*).

| Item | Commits |
|---|---|
| 1, tools | `9c3b045`, `85ef49b`, `3a9c284`, `7b3f740` (with item 3), `070ab4a` |
| 2, registry | `5cee4f8` |
| 3, harness | `c141d4f`, `7b3f740`, `22f0981`, `6a870d2` |
| 4, conventions | `18410ad`, `f3d1fa3`, `b50fb4d` |
| 5, configuration | `c7c6cc3` |
| 6, CI | `1b649d4`, `3ca529d` |

In order: `5cee4f8` the registry; `9c3b045` the build tool at krlib's root; `85ef49b` the
folder names krlib shares; `3a9c284` the selector; `c141d4f` the harness copy; `7b3f740`
the check and its krlib tests; `070ab4a` the tag and the generators' prose; `22f0981` the
harness tests; `c7c6cc3` the configuration; `18410ad` the conventions; `f3d1fa3` the
toolchain test; `6a870d2` the tag's test; `1b649d4` the workflow; `3ca529d` jplib's 3.11
test narrowed; `b50fb4d` the compiled conventions. 25 files, 11,259 lines added and 313
removed.

**What exists now.**
- *The tools* (item 1).
  - `tools/sec_libraries.py` maps `_KR_` to krlib, `kr_sec_support` and `kr_registry`
    (`070ab4a`). `gen_sec_points.py` and `gen_sec_fingerprint.py` read a `_KR_` name through
    it and change in their prose and the fingerprint tool's help alone. On `Term_KR_SEC`,
    which no spec or registry entry names yet, each exits 2, saying so: the points tool "no
    SecSpec is registered ... (registered: none yet)", the fingerprint tool "'Term_KR_SEC'
    is not a model kr_registry.MODELS registers"; a name with no tag, `Term_XX_SEC`, exits 2
    naming the four tags.
  - `tools/check_sec_harness.py` holds krlib's copy, the fourth file and the third copy
    (`7b3f740`): `KRLIB`, and a `COPIES` entry with krlib's three spellings, `kr_registry`,
    `KRLIB_` and `_kr_sec`. With no argument it compares the three copies and reports each
    on its own; its first line, prose and usage name three copies, and its description
    KR3. krlib's copy agrees with uslib's over 149 statements, with 77 and 1 set aside.
  - `build_sec_cy.py` at krlib's root is jplib's byte for byte (`9c3b045`). The docstring
    the four copies share names four libraries, gives krlib's usage line
    (`python build_sec_cy.py term_life  # krlib's Term_KR_SEC, from M2`), says `term_life`
    names krlib's product in krlib's copy, and cites KR4; the argparse description cites
    KR2. The four stay byte for byte (`cmp`), changed in all four at once; nothing holds
    them to each other (KR4).
  - `tools/build_sec_cy.py` and `tools/bench_sec_cy.py` keep their lookup and change in
    text alone (`85ef49b`): the five slugs krlib shares, and from which krlib SEC model's E
    step each bare name is refused. On a scratch tree with stand-in `_system.json` folders,
    the lookup refused `term_life` and `whole_life`, naming jplib and uslib, and found
    `cancer` in jplib and `immediate_annuity` and `variable_annuity` in uslib; with five
    krlib SEC folders added, it refused all five, naming each library. uslib's SPIA and VA
    pages time `uslib/immediate_annuity` and `uslib/variable_annuity`.
  - `tools/select_libraries.py` gates krlib (`3a9c284`): `GATED` gains it, so `outputs()`
    writes a `krlib` flag; its examples gain a krlib-only selection, krlib's flag on a
    jplib-only selection and on a shared file's, and on an empty one: 16 examples, from 13.
    Run on `1ea747b..HEAD` it writes `krlib=true`.
- *The registry* (item 2, `5cee4f8`). `kr_registry.py` gains jplib's `meta`, `is_sec`,
  `_parameter`, `point_keys` and `projection`, each the same as `jp_registry`'s by `ast`,
  docstrings included, with `import operator`; the docstring paragraphs on the SEC keys and
  on why `point_keys` exists, `closing_pols_if` left to §6 to find; and the `MODELS`
  comment's example entry, `Term_KR_SEC` at stage E. No SEC model is registered.
- *The harness* (item 3).
  - `kr_sec_support.py` (`c141d4f`) is generated from `jp_sec_support.py` by a script kept
    in the scratchpad, `m0/gen_kr_sec_support.py`, whose `--check` says the committed file
    is its output. Of jplib's 5,381 lines it keeps the 1,157 before the product specs (1,158
    in krlib's, whose docstring is a line longer) and the 2,411 after; the 1,811 between
    become 10, an opening comment and `SEC_SPECS: dict[str, SecSpec] = {}`. It spells
    `kr_registry`, `KRLIB_` and `_kr_sec`, and its prose names krlib's modules, jobs and
    model: ``cython_kr`` five times, `test_cython_toolchain_kr.py`,
    `test_compiled_conventions_kr.py` three times, ``sec_kr``, `"Term_KR_SEC"` and
    `test_model_conventions_kr.test_every_model_point_projects`. 3,581 lines, none past 92
    columns.
  - `test_sec_support_kr.py` (`22f0981`, `6a870d2`): jplib's 93 harness tests on Term_KR_S,
    every expectation derived again (*Departures*), with the generator run on a counted copy
    of Term_KR_S's table; and one more, `test_the_sec_tools_read_a_kr_name_as_krlib_s`: 94.
  - `test_check_sec_harness_kr.py` (`7b3f740`): 129 tests, jplib's 88 shared cases in
    krlib's spellings and 41 of the fourth file: a name that gives no library; krlib's own
    copy held to its file and spellings, reading no other library's; another copy's
    spelling in a copy's code, five placements for each of four pairs, krlib's in uklib's
    and jplib's and theirs in krlib's (20); the two spelt names; with no argument, each of
    three synthetic copies compared, a finding in one hiding none in another, a refused copy
    hiding nothing, a missing copy refused (12); and five `DIVERGENCES` cases.
- *The conventions* (item 4).
  - `test_model_conventions_kr.py` (`18410ad`) is generalized by section, krlib's rulings
    kept: the docstring's two families; the suffix test through `is_sec`, and
    `test_is_sec_is_the_twin_s_presence` on entries of its own; the companions beside an
    SEC model (`run_sec.py`, `model-sec.md`, `model_point_table_sec.csv`, and from stage EC
    `sample_sec.py` and `spec_sec.py`); KR5's provenance exemption and its test; the age
    basis read through `meta`, and every point reached through `point_keys` and
    `projection`; `test_projection_is_parameterized_as_registered`; the start-of-period test
    read for SEC; `CHECK_EXEMPTIONS`, empty, which the sweep applies and fails when stale;
    and jplib's SEC section, eight tests, in M0's shape: `CLOSING_POLS_IF`, `TWIN_FLOORS`
    and `TWIN_FRAME_ENDS` empty, and no test of a floor's scope or of `sum`'s bits. 310
    tests, from 300: 292 pass and 18 skip, from 290 and 10.
  - KR5's exemption, `provenance_exempt(path)`: `model_point_table.csv` and
    `model_point_table_sec.csv` by name, and a generated companion by what it is, a
    `*_sec.csv` whose first column, read as written in UTF-8, is `point_id`. The two
    provenance tests read through `_held_to_provenance`, and
    `test_the_generated_inputs_alone_are_exempt_from_provenance` holds the exemption both
    ways on files in `tmp_path`: five files whose exemption it states, a keyed SEC table
    whose `point_id` is second, exempt by name, and seven files each failing the test it
    breaks, with its provenance missing, empty or naming no authority, a `_sec.csv` behind a
    byte-order mark among them.
  - `test_compiled_conventions_kr.py` (`b50fb4d`) is jplib's whole, read for krlib and
    inert until M2: 21 tests, 7 passing (the build tool's directives and pin, C4's `also`
    comparison, the cython job's shards and its skip and collection, the harness step, and
    the wiring of krlib's jobs) and 14 skipping, 12 on empty parameter sets and the 3.11 and
    `sec_kr` job tests, which wait for a krlib SEC module. `HELD_BEFORE_THE_GUARD` is empty.
    Its 3.11 test holds the step's krlib node ids to krlib's guarded tests and every node id
    to uklib's, jplib's or krlib's tests.
  - `test_cython_toolchain_kr.py` (`f3d1fa3`) compiles Term_KR_S with krlib's build tool
    and holds every frame of every point to modelx's, within `rtol=1e-12`, as jplib's does.
    Its spec's sizes come from product-spec.md's contract: issue at 19 to 65 in 보험나이; a
    년만기 term of 10, 20 or 30 years or a 세만기 term to 60, 65, 70, 80 or 90; 갱신형
    10-year cycles to the ceiling at 80; a 납입기간 of the whole term, 10 or 20 years. So the
    longest frame is 71 years, the oldest age 94 and the most cycles 7, and the sizes are
    `("t",)` 854, `("k",)` 9, `("x",)` 96 and `("x", "m")` (96, 73). A shipped point
    outside the contract is refused before anything compiles, saying how.
- *The configuration* (item 5, `c7c6cc3`). krlib's `conftest.py` registers the `cython`,
  `sec_full` and `docutils` markers, and gains jplib's `sec_build` fixture and two hooks
  read for krlib: the shard (`KRLIB_CYTHON_SHARD`, a usage error for no shard and, under
  `KRLIB_REQUIRE_CYTHON=1`, for one that keeps no compile test of krlib's, counted by
  directory) and the skips `KRLIB_REQUIRE_CYTHON` and `KRLIB_REQUIRE_DOCUTILS` fail. Its
  five functions, `REQUIRED` and `HERE` are jplib's by `ast` with the spellings read as
  jplib's; every krlib fixture is kept. `test_conftest_kr.py` runs the hooks on probes in
  six runs, the last under uslib's, uklib's and jplib's variables in turn.
- *CI* (item 6).
  - The workflow (`1b649d4`): the `changes` job outputs `krlib`; the `test` job leaves out
    `*test_*_kr_sec.py`, a fourth ignore; the harness step is named for three copies and
    its comment says it reads four files; the 3.11 step's comment says krlib's suite holds
    krlib's node ids and every node id to one of three suites; and `cython_kr`, jplib's job
    read for krlib: its shard `toolchain` alone, on ubuntu and windows, Python 3.13,
    `KRLIB_REQUIRE_CYTHON: '1'`, `KRLIB_SEC_FULL` on Linux, `KRLIB_CYTHON_SHARD` from the
    matrix, `needs: changes`, on krlib's flag, running `pytest -q -m cython --durations=10
    lifelib/libraries/krlib/tests`. The header paragraph says `sec_kr` comes with M1.
  - jplib's 3.11-step test holds the node ids under jplib's tests alone (`3ca529d`), as the
    brief asks, so that krlib's guarded tests can join the step; its words unchanged but
    for the check it drops.

**Departures and precisions.**
- *The base.* The worktree's branch started at `85a929a`, before the plan; it was
  fast-forwarded to `1ea747b`, the plan's commit, so that the plan is in the tree, and every
  before-and-after here is `1ea747b`'s. The clone is shallow, so jplib's M0 commits are
  cited from JPLIB-SEC-PLAN.md, not resolved.
- *The count.* Term_KR_S's table has no count column, its `pols_if_init()` a constant 1.0,
  so the generator refuses the table as it ships ("no S column becomes policy_count"). As
  jplib's M0 did, `test_sec_support_kr.py` runs the generator on a counted copy:
  `_with_count` puts `pols_if_init`, 1.0, before `note`, through `_counted_inputs` and the
  `counted_dir` and `counted` fixtures, and
  `test_the_generator_refuses_an_s_table_without_a_count` holds
  the refusal on the shipped table. Item 0 adds the column, and the module then drops the
  copy, its docstring's paragraph with it.
- *The harness tests' expectations, derived again on Term_KR_S.* 11,816 values compared on
  the anchor point (held to more than 11,000); `expense_maint` moved from 2,000 to 2,001
  moves `expenses`, `net_cf` and `result_cf` alone ("expenses(0): S 122000.0, SEC
  122001.0, diff +1", 240 of 240 months); the anchor's frame of 240 months, and the
  points' {1: 240, 2: 240, 3: 480, 4: 120, 5: 240, 6: 240, 7: 180, 8: 360, 9: 420, 10:
  240}; `pols_if(12)` 0.9534729149999999 and `pols_death(0)` 4.605332987672739e-05; the
  fingerprint months (0, 59, 119, 179, 239) of 240 rows and (0, 60, 121, 181, 242) of 243;
  the lapse rates three ulps apart; the SEC table's 24 columns, `point_id`, Term_KR_S's 18
  others with `policy_count` before `note`, and the four after, of which 17 are S's values
  for the source row, all but the policy id and the count; policy ids `KR-TL-0001` to
  `KR-TL-0010`; and the underlying-assumption overrides `{(1, 24): {"mort_be_factor":
  0.9, "expense_maint": 2100.0}, (2, 12): {"mort_be_factor": 0.8}}`, away from S's 0.85 and
  2,000. Term_KR_S's notes hold commas, so the regeneration test reads rows with `csv` and
  splits a row only before `note`. And the derived row's count, 0.9534729149999999, is one
  pandas' default parser reads an ulp off in its shortest text, so the writer spells it
  with 17 digits, `9.5347291499999987e-01`, which is jplib's other spelling
  (`f"{count:.16e}"`); krlib's test spells it otherwise with the shortest, `repr(count)`,
  with a comment. Two lines of the module past 92 columns are jplib's verbatim.
- *A test jplib has not* (`6a870d2`). No test of any library read
  `tools/sec_libraries.py`, so a tag mapped to another library's harness or registry passed
  every test, and nothing ran the generators on a krlib name.
  `test_the_sec_tools_read_a_kr_name_as_krlib_s` loads the tool by its path and holds `_KR_`
  and `library("Term_KR_SEC")` to krlib's name, tests folder, harness and registry. It
  reads `tools/`, which CLAUDE.md lets a library's tests read. uslib's, uklib's and jplib's
  tags have no such test; their files are left as they are.
- *jplib's check test* (`7b3f740`). `test_a_copy_whose_name_gives_no_library_is_refused`
  took `kr_sec_support.py` for a name that gives no library, which M0 makes false: with it
  the test failed, 1 of uklib's and jplib's 199 check tests. It now takes
  `xx_sec_support.py`, and its expected message lists krlib's copy; its docstring says why.
- *jplib's 3.11-step test* (`3ca529d`), narrowed as the brief asks: `UK_TESTS` and the
  check that every node id lies under uklib's or jplib's tests are gone, and the docstring's
  last sentences say so, rewrapped, their words otherwise unchanged. krlib's copy holds
  every node id to the three libraries' suites, so a uslib or frlib node id in the step
  fails krlib's test alone, and a krlib one fails krlib's and passes jplib's and uklib's.
  Before `3ca529d`, a krlib node id in the step failed jplib's test, which held every node
  id to uklib's or jplib's tests (run on a scratch copy with `1ea747b`'s module).
- *uslib's pages* (`85ef49b`): two lines, one each, as KR4 has it, each within 92 columns.
- *Prose beyond the brief*: `gen_sec_points.py`'s and `gen_sec_fingerprint.py`'s
  docstrings, and the fingerprint tool's help, name krlib's tag, harness and registry.
  Neither tool's behaviour changed.
- *The start-of-period test*, read for SEC: an SEC model opens at `pols_if_init() +
  pols_new_biz(0)`, an S model at `pols_if_init()`, the S message kept word for word. Held
  on the stand-in below (a frame publishing the end-of-period count fails it).
- *Line widths.* A paragraph whose words changed is rewrapped to 92 columns, its other
  words unchanged, in the tools' docstrings and in the workflow's comments; one sentence
  more changed in the `test` job's comment, where jplib's `_JP_SEC` modules join uslib's
  and uklib's, and "from M1's first on", now history for jplib, qualifies krlib's. Lines
  past 92 in `test_model_conventions_kr.py` are krlib's own, there before.
- *Item 0* is left out, as the brief has it.
- *Python 3.11 is installed* on this machine, at `/usr/bin/python3.11` (3.11.18), though the
  brief said it was not; the check and the selector's doctest were run under it as well.
- *A stray directory.* Running `tools/build_sec_cy.py cancer --out /nonexistent/x` to see
  the lookup's message started a real build of jplib's Cancer_JP_SEC; it was stopped, and
  left `/nonexistent/x`, 21 MB of CSV copies, an export and a half build. Removing it was
  refused by a safety check, so it is still there, for the owner to delete. It is outside
  the repository, and nothing reads it; the lookups were then tested by importing the tool.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas
3.0.5, numpy 2.5.3, pytest 9.1.1, modelx-cython 0.1.0, gcc 13.3, other agents' work running
beside it. Each gate run is of the final tree, `b50fb4d`, one at a time.
- krlib's suite went from 1,701 passed and 10 skipped in 436 s, peak RSS 7.75 GiB (the
  coordinator's baseline, of `1ea747b`), to 1,940 passed and 32 skipped in 606 s, peak RSS
  6,353 MiB, one process, 12,179 MB available as it started.
  - The 239 new passes are the harness tests (94), the check's tests (129), the hook tests
    (6), the compiled conventions' 7, the toolchain compile (1, 41 s) and the conventions'
    2, the `is_sec` and provenance-exemption tests. The 22 new skips are the 8 SEC
    conventions and the 12 compiled conventions on empty parameter sets, and the 3.11 and
    `sec_kr` job tests. Every S model passes, unchanged.
  - The slowest: the sweep of `CI_KR_S`, 43 s; the toolchain compile, 41 s; the sweep of
    `WholeLife_KR_S`, 34 s; the start-of-period test of `CI_KR_S` and `Cancer_KR_S`, 30 s
    and 29 s; the harness's regeneration round trip, 26 s.
- krlib's new modules, run alone while the work went on: `test_sec_support_kr.py` 93 passed
  in 143 s, peak 508 MiB, before `6a870d2`, whose test and its neighbours then passed;
  `test_check_sec_harness_kr.py` with uklib's 89 and jplib's 110, 328 passed in one process;
  `test_model_conventions_kr.py` 292 passed and 18 skipped in 486 s, peak RSS 6,769 MiB,
  alone (the bulk of the suite's peak); `test_compiled_conventions_kr.py` 7 passed and 14
  skipped in 1.0 s; `test_conftest_kr.py` 6 passed in 13.5 s.
  - The workflow-reading tests of uslib, uklib and jplib, `-m "not cython" -k "job or
    workflow or harness_check"`, on the final workflow: 15 passed.
- uslib's, uklib's and jplib's suites in one process, as the `test` job runs them, their
  SEC modules ignored, under `-m "not cython"`: 4,269 passed, 61 skipped and 87 deselected
  in 2,499 s, peak RSS 4,445 MiB. The 2 warnings are modelx's, renaming an open `Term_US_S`
  and an open `VUL_US_S` when uslib's round-trip tests read each model again.
  - Unchanged from `1ea747b`'s, compared two ways rather than by a second 42-minute run.
    The same command's collection, on both trees: 4,330 of 4,417 tests collected, 87
    deselected, the node ids the same, one for one. And the eight modules that read a file
    M0 changes (the workflow, `tools/`, the library's `build_sec_cy.py` or uslib's two
    pages), uslib's `test_compiled_conventions.py` and `test_sec_support.py`, uklib's
    `test_check_sec_harness_uk.py`, `test_compiled_conventions_uk.py` and
    `test_sec_support_uk.py`, and jplib's `test_check_sec_harness_jp.py`,
    `test_compiled_conventions_jp.py` and `test_sec_support_jp.py`, run on each tree under
    `-m "not cython"`: 730 passed and 84 deselected on both, in 526 s on `1ea747b` and 554
    s on the final tree, peak RSS 3,258 MiB on each. Every other module of the three
    suites is the same file on both trees, and of the files M0 changes reads none but to
    see that uslib's two pages exist.
- frlib's suite: 812 passed and 5 skipped in 166 s, peak RSS 1,417 MiB. delib's: 1,131
  passed and 3 skipped in 346 s, peak RSS 5,040 MiB.
- `check_sec_harness.py`: the three copies agree, uklib's over 149 statements with 77 and
  76 set aside, jplib's over 149 with 77 and 91, krlib's over 149 with 77 and 1; exit 0
  under Python 3.13.18 and under 3.11.18, which parses every changed `.py` file, 22. The
  workflow parses as YAML. `python -m doctest tools/select_libraries.py`: 16 examples
  pass, under both.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` exit 0 on all 28 uslib,
  uklib and jplib SEC models: 56 runs in 569 s, peak RSS 2,901 MiB, each output byte for
  byte that of the same run on `1ea747b`, before the tools changed (944 s there).
- `python tools/doccheck.py`: 585 pages, 0 warnings or errors, in 242 s, peak RSS 1,687
  MiB. Sphinx is installed for neither Python here, so it ran with Sphinx 9.2.0,
  myst-parser 5.2.1, sphinx-design 0.8.0 and pydata-sphinx-theme 0.25.0 installed into a
  scratch folder put on `PYTHONPATH`, the machine's packages untouched; the first run,
  without them, built nothing, which the tool says is no pass.
- `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files.
- Each library's toolchain test under its `REQUIRE_CYTHON` variable and the `toolchain`
  shard, each compiling with its own copy of the build tool: krlib's 1 passed and 1,971
  deselected in 42 s, peak RSS 382 MiB; uslib's 1 and 5,902 in 34 s, 349 MiB; uklib's 1
  and 5,475 in 42 s, 381 MiB; jplib's 1 and 7,856 in 48 s, 368 MiB.

**Faults.** 95 injected, each into a scratch copy of the worktree, `m0/ft`, refreshed from
the worktree before each and never committed, by a runner kept in the scratchpad
(`m0/faults/run_fault.py`, its specs and outputs beside it). 94 fail the test meant to catch
them, most that test alone; one, B4, passes every test, as KR4 accepts.
- *The tools* (10). `_KR_` missing from `TAGS`, mapped to `jp_sec_support`, and to
  `jp_registry`: the tag test. `COPIES` without krlib: 112 of the 129 check tests, the
  own-copy test among them. `KRLIB` in a wrong directory: the own-copy test, and the check,
  exit 2, refusing krlib's copy. krlib's `_kr_sec` spelt `_jp_sec` in `COPIES`: 20 check
  tests, the own-copy test among them, and the check, exit 1. `jp_registry` left in
  `cython_shards` in krlib's copy: the check, exit 1, two findings. `foreign_spellings`
  skipping krlib: `test_another_copy_s_spelling_in_a_copy_s_code_fails`. A divergence
  naming no library left unreported: `test_a_divergence_reaches_the_copies_it_names`. The
  no-argument run skipping krlib's copy:
  `test_with_no_argument_each_copy_the_tree_holds_is_compared`.
- *The selector* (2): `GATED` without krlib, 4 examples fail; krlib's flag left `true`, 2.
- *The build tool* (4): a third directive, `cdivision=True`, and a `MODELX_CYTHON` the pin
  does not name: the compiled conventions' two build-tool tests. krlib's copy deleted: the
  directives test and the `require_cython` test. B4, a krlib-only edit to its copy (a
  comment on `NO_INCOMPATIBLE_POINTERS`): every test passes, the accepted cost (KR4,
  JPLIB-SEC-PLAN.md decision 3).
- *The hooks* (7), each failing its `test_conftest_kr.py` test: `_ours`' directory filter
  removed (C1); `REQUIRED` read for jplib's variables (C2: the test of krlib's variables,
  and the last test's JPLIB case); the shard read from `JPLIB_CYTHON_SHARD`; `REQUIRED`
  without docutils; no usage error for a shard that is no shard; none for a shard that
  keeps no compile test; a skip reported as skipped under the variable.
- *The harness* (5): `require_cython` reading jplib's variable, and uslib's: the
  `require_cython` test, and the check, exit 1; the count refusal removed:
  `test_the_generator_refuses_an_s_table_without_a_count`, "DID NOT RAISE"; T1's frame a
  month short: `test_only_the_s_frame_is_compared`; the fingerprint's months off by one:
  `test_fingerprint_months_are_the_first_last_and_quartile_months`.
- *The registry* (5): `projection` taking any label, `meta` handing out the entry, `is_sec`
  never true, `_parameter` guessing `point_id`, each failing its test; and `point_keys`
  giving labels on an `idx` model, which a narrow selection passed and the whole module
  fails, three harness tests on idx toy models raising `KeyError`.
- *The workflow* (19), each failing its job test: `cython_kr` without
  `KRLIB_REQUIRE_CYTHON`, collecting jplib's tests too, without `-m cython`, listing a shard
  no model makes, not passing its shard, setting `KRLIB_SEC_FULL` everywhere, on ubuntu
  alone, on jplib's flag, needing nothing, and gone; the `changes` job without the `krlib`
  output; the `test` job without the fourth ignore; the harness step on Linux alone, and
  under `|| true`; in the 3.11 step a krlib node id (krlib's test fails it, jplib's and
  uklib's pass it), a frlib one and a uslib one (krlib's test alone); a krlib SEC module in
  no job (the `sec_kr` test); and a guarded krlib test outside the 3.11 step (the 3.11 test,
  and the `sec_kr` test).
- *The compiled conventions* (2): a pin with no guarded test; and `compiles` marking C3, C4
  and the release with no model at EC, three errors in the toolchain shard under
  `KRLIB_REQUIRE_CYTHON=1`, as uklib's M0 found.
- *KR5's exemption* (6), each failing the exemption test: by name alone (a keyed companion
  held); by the suffix alone (a scenario-keyed path exempt); by the first column alone (an
  S table keyed by `point_id` exempt); `model_point_table_sec.csv`'s name dropped (the keyed
  SEC table held); the header read past a byte-order mark (a BOM'd companion exempt); and
  `model_point_table.csv`'s name dropped.
- *The toolchain test* (12). Nine refused before any compile, each saying how: a shipped
  point on a 25-year term; the oldest age 70, the longest frame 30 years, an expiry at 80
  not admitted, the youngest issue age 20, the ceiling at 75, 5-year cycles, a 10-year
  납입기간 not admitted, a 30-year term not admitted. Three after a compile: the spec's
  `("k",)` misspelt `("kk",)`, which leaves `pay_factor`, `term_len` and the other
  `k`-cells at the sample's 5 in place of 9 (the cache check); a `("kk",)` size beside
  `("k",)`, which no cell takes; and `NO_CONTRACT` set to `-ffp-contract=fast` in krlib's
  copy (the compile lines). Run once more at `rtol=0`, the compiled Term_KR_S agrees with
  modelx exactly, every column of every frame.
- *The SEC section, on a stand-in* (23). A scratch copy held Term_KR_S and a crude
  `Term_KR_SEC` at stage E: Term_KR_S read under the SEC name, reading
  `model_point_table_sec.csv`, the S rows as twins with the in-force columns, with
  `pols_new_biz(t)` and a `BEF_NB` timing added; the registry cut to the two, with the SEC
  model's read-once set (`m0/standin/make_standin.py`). The module passed there, 68 passed
  and 2 skipped, the eight SEC tests and the generalized start-of-period test among them.
  Each fault failed the test meant for it, and some others too:
  - a frame from `t = 1` (the valuation date test); `BEF_DECR` without the month's new
    business (the count before decrements); new business joining before `BEF_NB` (joining
    before decrements); new business twice, and none (entering once); a future row
    projected from `t = 0`, before its issue at 12 (nothing before issue); the table
    without `source_mth`, and a `row_kind` of `splice` (the in-force columns);
  - an S cell changed by 1e-6 (`expense_maint`), an S cell missing
    (`pols_lapse_expire`, renamed), every row `derived`, the count entered twice
    (`pols_if_init()` the count on a new-business twin), and a `TWIN_FRAME_ENDS` entry on a
    twin whose frames end together (T1);
  - an unregistered twin, stage `C`, `idx` at stage E, and `closing_pols_if` (the registry
    entry, and the parameter test for `idx`); Term_KR_S registered with a twin (the suffix,
    and nine more);
  - no `run_sec.py` (the files beside the model), an orphan `stray_sec.csv` (every CSV read,
    for both models), the read-once set short of `model_point_table_sec.csv`, and a stale
    `CHECK_EXEMPTIONS` entry (the sweep); and the end-of-period count published as
    `pols_if` (the start-of-period test, and T1).

**Carried into M1 and after.**
- *The count* is item 0's: each krlib S table gains a count column, read by
  `pols_if_init()`, and `test_sec_support_kr.py` then drops its counted copy (`_with_count`,
  `_counted_inputs`, `counted_dir`, `counted`), holds the refusal on a copy without the
  column, and changes its docstring's paragraph; this record's *Departures* entry with it.
- `sec_kr` comes with M1's first module, `test_term_life_kr_sec.py`, and
  `test_the_sec_kr_job_runs_every_sec_module` fails from then until the job lists it; the
  test job's fourth ignore is in place already. `cython_kr`'s matrix gains `term_life` with
  M2, and `test_the_cython_job_runs_every_shard` fails until it does.
- `CLOSING_POLS_IF`, `TWIN_FLOORS`, `TWIN_FRAME_ENDS`, `CHECK_EXEMPTIONS`,
  `EXTRA_POINT_ASSERTIONS` for SEC models and `HELD_BEFORE_THE_GUARD` start empty; each
  product enters its own with its E or C step. Whether a krlib product needs
  `closing_pols_if`, Immediate_KR_SEC's in particular, is §6's to find.
- *The four build tools.* Nothing holds them to each other (KR4); a krlib-only edit passes
  every test (B4). A tool under `tools/` that the `test` job runs, as `check_sec_harness.py`
  holds the harnesses, is the owner's to add.
- *Bare product names on pages.* Nothing holds a page's `tools/bench_sec_cy.py` or
  `tools/build_sec_cy.py` command to its library: uslib's SPIA and VA pages name theirs from
  M0, and from the E step of each krlib product with a shared slug its bare name is refused.
  A page added with a bare shared name fails only when it is run.
- uslib's, uklib's and jplib's tags in `tools/sec_libraries.py` are held by no test of
  theirs, where krlib's now is.
- No library's suite holds `SEC_SPECS`' names to its registry: a spec for a model no entry
  registers is dead, and nothing says so. Each product module reads its own spec, so a
  misnamed one fails there.
- The toolchain test's sizes rest on Term_KR_S's contract; a change to it in §6 or M1
  moves them, and a shipped point outside it is refused, saying how.
- *Memory.* krlib's suite peaks at 6.4 GiB in one process, `test_model_conventions_kr.py`
  at 6.8 GiB alone; with five analysts on the machine a whole-suite run wants 9 GB free.
