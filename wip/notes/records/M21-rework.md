**Review and rework.**
- *The review* (`reviews/M21.md`). A second agent reviewed the Close as it landed by
  fast-forward on `11f51bd`, its eighteen commits `7a5ea50` to `73426b4` (the ten C6s, the
  index, README.md and MERGE.md, the carried items, the citation definitions, and the two
  commits after the gate, `cc1b645` and `73426b4`), with its record as §7's *Record — M21*
  gives it, the dated C headings and §7's *Paused* (`65902f3`), against §0, KR8, §4, §5, the
  ten C records' *Remains*, *Decided* and *Carried*, §7, the Close's brief, the builder's
  scripts, logs and sampler, each product's bench and Term's shared runs, the precedent of
  JPLIB-SEC-PLAN.md's and UKLIB-SEC-PLAN.md's Closes, and CLAUDE.md's two rules.
  - No number is wrong. It recomputed every figure of the ten *Speed* sections, the index's
    table and paragraph, the record's C6 table and Term's quiet-against-shared comparison
    from the runs' JSON by scripts of its own, each a median of the three valid runs with
    their range and each ratio the median of the runs' own, each reading its product's
    valid runs alone; and the comparisons the pages cite, the frames the index names, the
    struct sizes and the sums over a copy. No valid run shared the machine with a heavy
    run, and each page's *Measured* says so truly. The two new conventions passed on 3.13,
    3.11 and pandas 3.1.2; `READ_LAST` and `UNHELD` hold the built model as it behaves,
    probed value by value on the gate's own Pension build; every item the plan carries to
    the Close is done or carried with its owner; the gate agreed with the record in every
    count.
  - Its nine findings: three gaps in what the tests hold, the UTF-8 convention holding the
    child's half of the pipe and not the reader's, 27 of the 40 children read in the ANSI
    code page on Windows, and an alias escaping it (1); the int convention exempting
    `proj_len` whole and reading no `Data` formula, no lambda cell and no assignment
    expression (2); `READ_LAST`'s float negative held by nothing (3); one in the gate,
    `check_anchors.py`, which finds a citation left as text, in no gate, and finding one
    more page, uklib's (4); and five in the record, the plan and the prose: `f2fe738`'s
    message on what the sampler saw (5), the record on Term's re-timing (6), the proposed
    Status line without the pauses (7), README's roadmap (8), and two pages' companions, a
    docstring's line and M12's heading (9). 35 faults: 12 caught by the gate's tests and
    checks, 1 by `check_anchors.py` alone, and 22 missed, 8 of them under findings 1 to 3
    (UD, UE, UF, IB, IC, IE, IF, PB) and 14 doc faults no check of the repository is meant
    to catch. All nine were accepted, with the coordinator's decisions (the rework's
    prompt): 1 and 2 as recommended, now, in a rework that changes the shared conventions
    module; 3's shape accepted and its last class, a fraction below −1, declined; 4
    accepted, the gate taking `check_anchors.py` and krlib's index held to the pages,
    uklib's page carried for the owner; 5 to 8 as recommended; 9 (a) and (b) here and (c)
    the coordinator's.
- *How each was closed*, in four commits on `65902f3`, the branch's tip, the clean worktree
  fast-forwarded to it (`git merge --ff-only`); the record's corrections are the
  coordinator's to land with this paragraph (*Record — M21*, as corrected).

  | Finding | Commit |
  |---|---|
  | 1, 2 and 9 (b): the two conventions, the 27 children's `encoding` (10 files, +420 −85) | `e2ac425` |
  | 3: `READ_LAST`'s shape and kinds (1 file, +49 −4) | `18cb6d0` |
  | 4: the index held to the pages (1 file, +67) | `b34584e` |
  | 8 and 9 (a): README.md's roadmap, Cancer's and LTC's companions (3 files, +7 −5) | `db5e26d` |
  | 4's gate line, 9 (c): §7's gate paragraph, M12's heading | the coordinator's, at landing |
  | 5, 6 and 7, and the carried items: the record | *Record — M21*, as corrected |

  - *Finding 1* (`e2ac425`). The 27 children read with `text=True` and no `encoding`, the
    compiled refusals', the unheld References' and the late Reference's of the nine
    modules but Pension's, each gain `encoding="utf-8", errors="replace"` after `text=True`,
    `run_compiled`'s form, which is Pension's too (no reason was found for another), by a
    script that checks each module, the two keywords taken out again, is the original's
    syntax tree (`scratchpad/m21r/scripts/utf8_encoding.py`). The convention,
    `test_every_child_the_module_reads_writes_utf_8`, now holds that the module names
    `subprocess` by that name alone; that it uses only `run`, `Popen`, `call`, `check_call`
    and `check_output`, each where a call calls it, and an exception class an `except`
    clause names, any other use failing, an alias by assignment, `getoutput` or
    `getstatusoutput`, a constant or the module passed on; that every such call passes the
    env, those two entries exactly, and no `**` keywords; that every such call that reads
    text, `text` or `universal_newlines` other than `False`, or `encoding` or `errors`,
    passes `encoding="utf-8"`; and that a child runs. Its docstring says exactly that. UD,
    UE and UF fail it, each naming its line (*Faults*).
  - *Finding 2* (`e2ac425`). The rule as first written for the rework, a read of an int
    Reference only inside a refusal, flagged besides `read_last_mth`'s eleven reads on the
    ten: `future_horizon_mth` in every model's `Data.model_point_table` and
    `holiday_max_years_max` in Pension's `Data.pricing_values`, each read through a local,
    `horizon = future_horizon_mth` and `bound = holiday_max_years_max`, that only refusals
    read: the Reference's own three refusals, and `bad = table.index[months < -horizon]` (or
    the holiday rows' `bad`) feeding the refusals past it, nothing reaching what the formula
    returns. The builder stopped and reported them before changing a model, with three
    options: (A) the convention follows each value through a formula's locals, statement by
    statement, no model changing; (B) the eleven formulas rewritten so that each Reference
    sits in its refusals; (C) each read exempted by name. The coordinator chose (A): (B)
    would rewrite eleven correct formulas only to suit a test, (C) would turn the rule into
    a list, and (A) holds what the rule means, that an int Reference reaches nothing but a
    refusal. `test_every_int_reference_is_a_bound_only_refusals_read` now reads every
    formula of `Projection` and of `Data`, each `def` and each `name = lambda`, and follows
    each int Reference's value, `Projection`'s by name and `Data`'s as `data.<name>` there
    and by name in `Data`'s own formulas: a refusal is an `if` whose body is only `raise`
    statements and which has no `else`, whose condition and messages may read the value, an
    assignment expression in the condition carrying it out and failing; an assignment whose
    value reads it makes each name it binds hold it, a subscript's or attribute's target the
    name it stores into, and such a name may feed only refusals and further assignments; a
    plain assignment of nothing held frees a name, an augmented one keeps what its name
    held; returned, a lambda's body, tested by an `if` that is not a refusal, looped on or
    read by any other statement, it fails; both branches of an `if` are followed and a
    loop's body until what it holds settles; and `proj_len` is read backwards, no int
    Reference reaching the frame it returns. Each int Reference of `Projection` is read
    somewhere, and `INT_REFERENCES` is held as before. The one Reference a formula computes
    with, Pension's `Data.read_last_mth`, which `decl_path_last` returns to size
    `decl_path_array`, is named in `INT_COMPUTED` with its guard, `proj_len`'s refusal of a
    frame that reads a path past it through `decl_path_beyond`, which the test reads too: an
    exemption whose read is gone (X2), or whose guard is gone (X1), fails. The ten models
    pass it unchanged on 3.13, on 3.11 and under pandas 3.1.2. IA, IB, IC, IE and IF fail
    it, and four faults on the path through locals, where the coordinator asked for two at
    least: a bound's local reaching the returned table (L1), passed to a call that returns
    into the table (L2), run as a loop (L3) and passed to a call as a statement of its own
    (L4); a local freed by a plain assignment and then stored in the returned table passes
    it (C1) (*Faults*). Its docstring says what counts as a refusal, what a local may feed,
    when a name is freed and what fails; the 130-character line went with the old docstring
    (9 (b)).
  - *Finding 3* (`18cb6d0`). Module-level asserts beside `READ_LAST`, as the module asserts
    its other lists: each kind of `decl_path_last`'s refusals present; the negative kind as
    an int and as a float; NaN and both infinities; a fraction above 0 and one between −1
    and 0, every fraction finite and not whole. `READ_LAST_REFUSALS`, the three messages the
    modelx test held in a local dict, moves beside it, and
    `test_read_last_takes_each_refusal_of_decl_path_last`, a static test beside them, holds
    the kinds to `decl_path_last`'s three refusals read from the model's code, the fixed
    text of each message, and no other. PB fails the module's collection, PF the new test.
    No fraction below −1 is added, and `UNHELD` records each value as set, for `READ_LAST`
    as for `HORIZONS` and `HOLIDAY_BOUNDS`: the review's probe set −1.5, which both engines
    refuse by different messages, modelx's "not whole … not -1.5" and the compiled model's
    "0 months or more, not -1" after its truncation, and nothing holds that.
  - *Finding 4* (`b34584e`; the gate). The rework's gate ran `tools/doccheck.py --keep` and
    then `tools/check_anchors.py doc/build/check`, which exits 1: 106,169 internal anchor
    links resolve and none is broken, krlib's 26,527 among them, and no bare regulatory tag
    is left on a krlib page, but one is on uklib's
    `products/income_protection/model-sec.html`, the exit's one cause. krlib's pages are
    clean. The one bare `[std]`, uklib's `products/income_protection/model-sec.md`, stays
    out of a krlib step, carried for the owner with its command,
    `tools/gen_citation_links.py lifelib/libraries/uklib` (*Record — M21*, *Carried*); the
    coordinator adds both commands to §7's gate paragraph at landing. And
    `test_the_index_s_compiled_speed_is_each_page_s`, in the compiled conventions beside the
    runner's page test, reads each row of the index's *Compiled speed* table and holds its
    link to the model's `model-sec.md` and its five figures to the page's *Speed* table's
    `net_cf` medians and ratio sentence, one row for each model that compiles; read
    statically, it runs in every suite. D4 and D7 fail it, naming the model and both sets of
    figures; A figure changed alike on a page and in the index, the review's D2, is beyond
    it, as the review said.
  - *Findings 5, 6 and 7* (*Record — M21*, as corrected). *Commits* says that `f2fe738`'s
    sentence, the sampler finding "nothing else above 3 % of a CPU", is wrong, and what the
    sampler saw: md_lint at 19:21:20 (98.9 %) in WholeLife's run 3, and an unnamed `python`
    of 8 s at 19:32:05 (104 %) and `item1_env.py`'s dry run at 19:32:20 (98.9 %) in run 4,
    the load at 1.47 at 19:32:35. *Departures* 3 gives Term's re-timing in the review's
    words: run 2 set aside for a start at 3.90, about 05:10, after a burst whose cause is
    unknown, the sampler having stopped; the load decayed by run 3's first start, 1.42; runs
    1, 3 and 4 with no heavy run beside them; and `73426b4`'s message, which says nothing
    but the bench and light commands ran beside them, corrected, both commits being pushed.
    The Status line *For the coordinator* gives the pauses after "(§7, *Record — M21*).":
    "The owner paused the work on 2026-12-20 and on 2026-12-22 and resumed it each time;
    every step either pause stopped inside is done (§7, *Paused*)." It keeps "the Tests
    workflow's run on the final tree is the owner's to dispatch".
  - *Findings 8 and 9* (`db5e26d`; `e2ac425`). README.md's roadmap: MERGE.md "has not been
    revised for frlib, delib or krlib, but for krlib's model pages in its §4". Cancer's and
    LTC's *Speed* say that the diagnosed cohorts' companion and the 간병연금 cohorts'
    companion are repeated with the table, each copy's rows under its own points, in the
    form of Term's, WholeLife's and CI's, filled again from the runs' JSON by the script
    that filled the ten, no figure changing. The 130-character docstring line is gone with
    the int convention's rewrite (9 (b)); M12's heading, "its C6 2026-12-24 and
    2026-12-25", is the coordinator's (9 (c)).
- *Departures and precisions.*
  - *An exception class in an `except` clause* is the one use of `subprocess` beside the
    five functions that the UTF-8 convention lets pass. The coordinator's rule fails "any
    attribute of `subprocess` that is not one of its five functions called directly";
    every module catches `subprocess.TimeoutExpired` from `run_compiled` in its stack test,
    which runs no child, so the rule as written would have failed the ten.
  - *A refusal is an `if` whose body only raises.* An `if` that binds a name before it
    raises (`if charges > 1: bad = …; raise …`, Pension's) is not one, so a held value
    tested there fails, as L2 shows; no held value of the ten is tested so.
  - *`proj_len`'s other reads pass*, as the coordinator's rule has it: Cancer's and LTC's
    table checks loop over the age bounds, and only the frame `proj_len` returns is held.
  - *`READ_LAST`'s shape is asserted at the module's top*, so that a list without a form
    fails the module's collection, every test of it with it, where a test of its own would
    fail alone; the module asserts `NONFINITE_CORE` and `UNREADABLE_CORE` so.
  - *The index test reads the page's figures as text*, as both write them; a page whose
    ratio sentence is reworded would fail it until the test follows, the ten writing one
    form.
  - *`errors="replace"`* replaces a byte the child did not write as UTF-8 where a strict
    decode would raise; the env makes the child write UTF-8, so the decode replaces
    nothing.
- *Gate*, on the final commit, `db5e26d`, from 06:59 to 08:20 on 2026-12-25, through
  `heavy.sh`, each pytest run with a `--basetemp` of its own, the machine otherwise idle; at
  most two heavy runs at a time, but for 08:06:54 to 08:12:49, when Pension's module, queued
  while two shards ran, found the slot the suite had freed and ran beside LTC's shard and
  Term's, then Immediate's: three at once for six minutes, the builder's slip, those runs'
  times the higher for it. Logs in `scratchpad/m21r/gate/`.

  | Item | Result | Time | Peak | Load | The Close's gate |
  |---|---|---|---|---|---|
  | krlib's suite without the ten SEC modules, `-m "not cython"`, `--big` | 2,525 passed, 21 skipped, 31 deselected: the Close's 2,515 and the index test's ten | 2,518.1 s | 6,990 MiB | 0.25 to 2.05 | 2,515 passed; 2,168.7 s, 7,260 MiB |
  | The two conventions, the index test and Pension's `read_last` tests, 3.13 | 32 passed | 7.4 s | 163 MiB | 1.22 to 1.36 | the conventions, 20 passed, 3.3 s |
  | The same on 3.11 (`venv311`) and under pandas 3.1.2 (`venv_pd31`) | 32 passed each | 9.4 s; 8.0 s | | | — |
  | Each product's `cython_kr` shard by default, `KRLIB_REQUIRE_CYTHON=1`, a build each | each passed, its count the Close's: Term 17, WholeLife 16, CI 15, Medical 25, Cancer 17, LTC 14, Child 15, Pension 16, VA 18, Immediate 16; each stack test's warning its record's bracket (Term, WholeLife, CI and Cancer 256 KiB and not 192, Medical 208, LTC 192 and not 160, Child 320 and not 256, Pension 288 and not 256, VA 320 and not 288, Immediate 160 and not 128) | 267.1 s (Medical) to 1,052.8 s (Cancer) | 922 MiB (Medical) to 4,011 MiB (VA) | 0.31 to 3.06 | the same counts and brackets; 220.5 to 952.5 s |
  | their compiled conventions' C4 on the committed points (item 4) | passed on every build | 7.1 s (Medical) to 115.9 s (Cancer) | | | 5.5 to 115.8 s |
  | Pension's module by default, `-m "not cython"` | 383 passed, 293 skipped, 13 deselected: the Close's 382 and the new static test | 397.6 s | 3,274 MiB | 2.33 to 2.54 | 382 passed; 293.9 s, 3,276 MiB |
  | The other nine modules collected by default (`--collect-only -q`) | Term 805, WholeLife 890, CI 1,013, Medical 1,051, Cancer 1,006, LTC 825, Child 1,627, VA 804, Immediate 514: each the Close's passed, skipped and deselected | 0.9 to 1.3 s each | 97 to 102 MiB | | the same counts |
  | `doccheck.py --keep` | 625 pages, 0 warnings or errors | 285.4 s | 1,813 MiB | 2.54 to 2.08 | 625, 0; 242.3 s, 1,813 MiB |
  | `check_anchors.py doc/build/check`, then the build removed | 106,169 resolve, 0 broken; no bare tag on a krlib page; uklib's one `[std]` (carried): exit 1 | 14.6 s | 122 MiB | | not run |
  | `md_lint.py` on krlib, and on the plan, README.md and MERGE.md each copied apart | 0 each | | | | 0 |
  | `check_sec_harness.py` | exit 0; 149 statements compared in each pair, uslib's 77 and krlib's 96 set aside; the `FINGERPRINT_RTOL` divergence allowed | 1.7 s | 54 MiB | | the same |
  | `gen_scaffolding.py lifelib/libraries/krlib --dry-run` | 0 files | | | | 0 files |
  | `gen_sec_points.py --check`, `gen_sec_fingerprint.py --check` | not run: no model file, no generator and no generator's input changed (`git diff --name-only 65902f3 db5e26d`: README.md, two `model-sec.md` and eleven test modules) | | | | each current, each reproduced |
  | CSVs | none changed, so no names search was due | | | | none |

  The suite's ten new tests are the index test's; the shards' and the modules' counts are
  the Close's but Pension's module's one. The worktree is clean after the runs, their
  bytecode caches and the kept build removed (`git status --ignored`).
- *Faults*, each in a copy of its own of the final tree (`git archive` of lifelib/,
  tools/, the requirements and the workflow), one at a time, by
  `scratchpad/m21r/scripts/faults_rework.py`, each held to the test meant to catch it: 21,
  19 faults and 2 controls, each as meant, in 22.3 s:

  | Fault | Held to | Result |
  |---|---|---|
  | C0 control: both conventions on the ten as committed | the two conventions | pass, 20 |
  | UD Child's late Reference's child through `_run = subprocess.run`, without the env | the UTF-8 convention | caught, "line 2807: subprocess.run" |
  | UE Immediate's module reads a child through `subprocess.getoutput` | the same | caught, "line 9146: subprocess.getoutput" |
  | UF Pension's late Reference's child with `text=True` and no `encoding`, the env kept | the same | caught, "line 11234: text read in the locale's encoding" |
  | IA Term's `renew_ceiling()` capped at `renew_ceiling_max` | the int convention | caught, "renew_ceiling … renew_ceiling_max returned" |
  | IB Child's `proj_len` capping the frame at `12 * term_age_max` | the same | caught, "term_age_max reaches the frame it returns" |
  | IC WholeLife's lambda cell `omega_months = lambda: 12 * omega_age_max` | the same | caught, "omega_months … returned" |
  | IE Term's `Data.prem_scale_pct`, 100, scaling `sum_assured()`, listed in `INT_REFERENCES` | the same | caught, "sum_assured … Data.prem_scale_pct returned" |
  | IF Pension's `omega_age` carrying `omega_age_max` out of its refusal by `:=` and computing with it | the same | caught, "an assignment expression carries it out of a refusal" and "returned" |
  | IF1 the same `:=` alone, the return as shipped | the same | caught, the assignment expression |
  | L1 Term's horizon local filtering the table it returns, `table = table[months >= -horizon]` | the same | caught, "Data.model_point_table … Data.future_horizon_mth returned" |
  | L2 Pension's holiday bound's local capping `holiday_max_years` by `np.minimum`, in place of the refusal | the same | caught: the capped values tested by an `if` that is not a refusal, read by its `raise`, and returned |
  | L3 WholeLife's horizon local running a loop, `for _ in range(horizon)` | the same | caught, "a loop runs on it" |
  | L4 CI's horizon local passed to `np.minimum` as a statement of its own | the same | caught, "Expr statement reads it" |
  | C1 control: Term's horizon local freed by `horizon = 0`, then stored in the table it returns | the same | pass |
  | X1 Pension's `read_last_mth` guard gone: `proj_len`'s refusal no longer reads `decl_path_beyond` | the same | caught, "its guard is gone" |
  | X2 Pension's exemption naming a read that is gone: `decl_path_last` returns 1573 | the same | caught, "an exemption names no read" |
  | PB `READ_LAST` without −1.0 | Pension's module, `-k read_last` | caught, the module's collection: the negative kind's forms `{int}` where `{int, float}` |
  | PF `decl_path_last`'s whole-number refusal dropped | `test_read_last_takes_each_refusal_of_decl_path_last` | caught, two refusals where three |
  | D4 the index's Cancer and LTC rows' figures swapped | the index test | caught, Cancer's row and LTC's, 2 failed |
  | D7 the index's Term row left at the shared runs' figures | the same | caught, Term's row |

---

*Draft §4 entry, for the coordinator to place after* Decided at M0 *(or where §4's order
puts it):*

- **Decided at the review of the Close** (2026-12-25; §7, *Review and rework*), for every
  later step:
  - *A test reads a child process's output as UTF-8, at both ends of the pipe* (finding
    1), extending *Decided at the first CI run*: the child is run with
    `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`, and a call that reads text, `text`
    or `universal_newlines` true or `encoding` or `errors` given, passes
    `encoding="utf-8"`, in `run_compiled`'s form, `encoding="utf-8", errors="replace"`; a
    call that reads bytes decodes them itself. On `windows-latest` the parent otherwise
    decodes the child's UTF-8 in the ANSI code page, garbling a Korean message or raising
    `UnicodeDecodeError` where the child's half was right. A module names `subprocess` by
    that name alone and uses only `run`, `Popen`, `call`, `check_call` and `check_output`,
    each where a call calls it, and an exception class an `except` clause names, so that no
    child escapes the read: no alias, no `getoutput`. The conventions hold it for every
    SEC module, `test_every_child_the_module_reads_writes_utf_8`.
  - *An int Reference reaches nothing but a refusal, followed through a formula's locals*
    (finding 2), the rule of JPLIB-SEC-PLAN.md §4's *Settled by Term's C step* in the form
    the conventions hold: in every formula of `Projection` and of `Data`, each `def` and
    each `name = lambda`, each int Reference's value, `Data`'s read as `data.<name>` in
    `Projection`, may be read in a refusal, an `if` whose body is only `raise` statements
    and which has no `else`, in its condition or its messages, and assigned to locals that
    feed only the same; a plain assignment of nothing held frees a name. Returned, a
    lambda's body, tested by an `if` that is not a refusal, looped on, read by any other
    statement or carried out of a refusal's condition by `:=`, it fails. `proj_len`, which
    computes the frame, is read backwards: no int Reference reaches the frame it returns.
    A Reference a formula must compute with is named, with the refusal that guards what it
    computes, in the conventions' `INT_COMPUTED`, which reads the guard too: Pension's
    `Data.read_last_mth`, guarded by `proj_len`'s refusal through `decl_path_beyond`, is the
    one. A bound read through a local that only refusals read, as every `Data` reads
    `future_horizon_mth`, keeps to the rule.
  - *A gate that builds the docs runs `check_anchors.py` on the build* (finding 4):
    `tools/doccheck.py --keep`, then `tools/check_anchors.py doc/build/check`, which reports
    a citation tag left as text, a page without its generated definitions, where doccheck,
    md_lint and the page tests pass it; the build is removed after. A library's pages come
    out clean; a tag left in another library's page is that library's owner's, carried
    with `tools/gen_citation_links.py` on that library.
  - *An index that restates its pages' figures is held to them* (finding 4, the review's
    *What no check could catch*): krlib's *Compiled speed* table is held, row by row, to
    each page's *Speed* table and ratio sentence by a static test in the compiled
    conventions, so that a row swapped with another, or left at earlier runs beside a
    re-timed page, fails in every suite; a figure the runs alone can show stays the
    review's to recompute. A library that adds such a table adds the test.
