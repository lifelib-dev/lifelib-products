# Brief: M21, the Close of krlib's SEC plan

You build M21, the Close of KRLIB-SEC-PLAN.md (§7's last row: "krlib's `index.md` speed table,
README and MERGE lines; the carried items settled | every gate of §7 on the final tree"), in a
worktree of your own, on the branch `claude/dreamy-newton-23mpnk` as it stands (`11f51bd`, the plan with M12's rework, the last step before you). Read
KRLIB-SEC-PLAN.md §0, §4, KR8 and §7 whole, and JPLIB-SEC-PLAN.md §7's *Record — M19* (jplib's
Close, its two parts), whose form this one follows. CLAUDE.md's two rules bind.

Every step before you is done: the ten products' E and C steps, each built, reviewed with
injected faults and reworked, each record in §6. What is left is what §7 and the records carry
to the Close.

## 0. The benches run beside you: no heavy run until the coordinator says so

The coordinator is running the ten benches (§1) on the main checkout, one at a time, each
needing the machine's 1-minute load below 2. Until the coordinator's message that every bench
has finished, run nothing heavy: no pytest, no build, no `doccheck.py`, no generator's
`--check`, nothing past a few seconds of CPU. Read, write, edit, commit and run short
scripts (a JSON reader, a grep) as you need. Work in this order: §2 and §3's edits; §4's
reading (each carried item read where it is written, and what each needs); §1's C6 commit
for each product whose bench has finished (its `driver.log` ends "done: three valid
runs"); and then, once the coordinator says the benches are done, §4's changes that need
runs, and §5.

## 1. The ten C6s (the speed benches)

The coordinator runs each product's bench on the final tree, one at a time:
`tools/bench_sec_cy.py krlib/<product> --build <build>` until three runs had every engine's run
start below a 1-minute load of 2. Each product's runs are in
`/tmp/claude-0/s/320316467262/scratchpad/<m>/bench/` (`run_<n>.json`, `run_<n>.md`,
`valid_<n>` marking the three valid runs, `build.log`), and its template is
`/tmp/claude-0/s/320316467262/scratchpad/<m>/speed_template.md`: the *Speed* subsection of its
`model-sec.md` and its row of `index.md`'s table, every figure to fill marked ⟪⟫, each the
median of the three valid runs with their range. The products and their folders:

| Product | Model | Folder |
|---|---|---|
| term_life | Term_KR_SEC | m2 |
| whole_life | WholeLife_KR_SEC | m4 |
| ci_insurance | CI_KR_SEC | m6 |
| child | Child_KR_SEC | m8 |
| indemnity_medical | Medical_KR_SEC | m10 |
| cancer | Cancer_KR_SEC | m12 |
| long_term_care | LTC_KR_SEC | m14 |
| immediate_annuity | Immediate_KR_SEC | m16 |
| variable_annuity | VA_KR_SEC | m18 |
| pension_savings | Pension_KR_SEC | m20 |

For each product, one commit, "<Model> docs: C6, the compiled model's speed": the *Speed*
subsection filled from its three valid runs, every figure read from the JSON (write a script
that reads them, not by hand), the page's status line saying the C step is done with its C6,
and any sentence of the page that says C6 is to come corrected. Where a template's sentence
no longer fits what the reworks changed (a cache, a need, a figure the page now states
otherwise), the page's current text wins: correct the template's sentence to it.

## 2. krlib's `index.md`

The **Compiled speed** paragraph and table, in jplib's form (`lifelib/libraries/jplib/index.md`,
its paragraph and table), after "The other products take their in-force models after them.",
from the ten rows; and every sentence of `index.md` that says a C step or its C6 is to come
corrected.

## 3. README.md and MERGE.md (KR8)

- README.md's status paragraph: each of uslib's twelve products, uklib's seven, jplib's nine
  and krlib's ten carries an `_SEC` model, with KRLIB-SEC-PLAN.md among the plans linked; and
  the organization tree's three lines (`build_sec_cy.py`, `model-sec.md  run_sec.py`,
  `sample_sec.py  spec_sec.py`) naming krlib beside uslib, uklib and jplib.
- MERGE.md's model-page note: a krlib product's `<Name>_KR_S` and the `<Name>_KR_SEC` beside it
  (KRLIB-SEC-PLAN.md KR1), beside the other three libraries'. Nothing else of MERGE.md, which
  README says was written for the first three libraries.

## 4. The carried items

Each is the plan's, named with where it was carried from. Read each where it is written before
changing anything.

1. *The int References' test and the UTF-8 test* (§6.6, M14's *Review and rework*, *Decided* 2;
   §6.7, M8's rework ported the first). LTC's `test_every_int_reference_is_a_bound_only_refusals_read`
   and `test_every_child_the_module_reads_writes_utf_8` become krlib conventions in
   `test_model_conventions_kr.py`, over the ten modules, if every module already keeps them.
   Run each over the ten first. Where a module does not keep one, that is a finding: an int
   Reference that a formula computes with ships as a float under JPLIB-SEC-PLAN.md §4's
   *Settled by Term's C step*, as LTC's and Child's reworks shipped theirs, and a child run
   without UTF-8 takes the env §4's first-CI-run rule gives. Bring the module into line, with
   a fault for it, or, where that would move a shipped number or a model's contract, stop and
   report it to the coordinator.
2. *Pension's `read_last_mth` NaN compiled* (§6.8, M20's *Review and rework*, *Decided* 5):
   what the compiled model does with it, which modelx refuses and no compiled case sets. Hold
   it as the refusal test holds `UNHELD`'s values, or refuse it alike, as Pension's other
   Reference refusals are.
3. *The sec_kr job's comment* (§6.3, M6's *Decided*; §6.8, M20's *Decided* 1): its times
   refreshed from each module's latest measured run (each rework's *Measured*), Pension's with
   both back-to-back times, and the 150 minutes still holding the longest full leg with room.
   The first CI run's own times (run 51343475437: the full legs on ubuntu took 6 to 72
   minutes, Child's the longest) may be given beside them.
4. *The chunked C4 on every model* (§6.5, M12's *Review and rework*, *Decided* 1): the
   compiled conventions' C4 on the committed points runs on every EC model's build in the
   gate (§5).
5. *Medical's Windows 1 MiB leg* (§6.4, M10's *Decided*) and *CI's default and full-grid times*
   (§6.3, M6's *Decided*): read against the dispatched run (§5), which only the owner makes.
6. Search the plan for every other item carried to the Close ("the Close", "at the close",
   *Remains*, *Carried into*) and list each with what was done or why nothing is.

## 5. The gate

On the final tree, here:
- krlib's suite without the SEC modules;
- each of the ten SEC modules by default, one slot each, each within 4.5 GiB, its time beside
  its record's;
- each product's `cython_kr` shard by default under `KRLIB_REQUIRE_CYTHON=1` (a build each,
  a slot each), the compiled conventions' C4 on the committed points among them (item 4);
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for all ten,
  `check_sec_harness.py`, `doccheck.py`, `md_lint.py`, the scaffolding's dry run, and the
  names search on any CSV you touch (CLAUDE.md).

The full grids run in the Tests workflow, dispatched on the final tree, which is the owner's to
make (§7): leave them to it, and say in the record that the coordinator asks for it.

## 6. The record

Write §7's *Record — M21* in the form of JPLIB-SEC-PLAN.md's *Record — M19*: what was done,
item by item, *Measured*, *Faults*, *Carried* (what is left after the Close, if anything), and
the text for the plan's **Status** line at its top, saying the plan is closed, every milestone of
§7 done, with the date, for the coordinator to set. Write it to `/tmp/claude-0/s/320316467262/scratchpad/records/M21.md`
for the coordinator to insert; do not edit the plan's §6.

Commits: the ten C6 commits, then `index.md`, README and MERGE.md, then one commit for each
carried item that changes code. Messages in the repository's style (`<Name>_KR_SEC docs: ...`,
`krlib SEC docs: ...`, `README.md: ...`), each ending with exactly:

```
Co-Authored-By: <the attribution line the session gives>
Claude-Session: https://claude.ai/code/session_01Namo1LmmTirkzZd7v1WDgp
```

Do **not** edit `KRLIB-SEC-PLAN.md`: the coordinator lands your record and the Status line. Hand back with a short report and anything for the
coordinator to decide. Do not push.

## The shared machine

Run every heavy command through /tmp/claude-0/s/320316467262/scratchpad/bin/heavy.sh, one
command a call, in the background with the longest timeout: a slot can take an hour or more
to come. Use `--big` for anything that can pass 4.5 GB; a run under 2 GB needs no slot, and one
past 2 GB takes one. Give each pytest run a `--basetemp` of its own, a new folder under your
scratch directory, and remove it when you are done with it; never pass
`-o tmp_path_retention_policy=none`. Check `df -h /` before long runs and remove your own
temporary trees when you are done with them. Never name a script after a standard-library
module, run each child with `python -I`, never edit a test file while a run of its module is
under way, and kill only processes you started, by pid.
