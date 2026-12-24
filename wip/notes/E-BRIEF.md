# Brief: build one krlib product's E step (`<Name>_KR_SEC` at stage "E")

You build the **E step** of one krlib product for `KRLIB-SEC-PLAN.md`, in
`/home/user/lifelib-products` (a staging repository for lifelib reference models): the
product's `<Name>_KR_SEC` model, which projects model points **already in force at a
valuation date** `t = 0` beside new business, derived from `<Name>_KR_S`. Your prompt names
the product, its milestone, its analogue and your worktree. You work in a **git worktree of
your own**; commit there, and **never push**. The orchestrator lands your commits.


**First, your worktree's base.** The worktree the tool gives you is created at `main`
(85a929a), not at the branch this plan lives on. Before reading anything, fast-forward it to
the commit your prompt names: `git merge --ff-only <commit>`, then check `git log --oneline
-3`. Everything you read and run must be at that commit.

## The specification, in the order to read it

1. `CLAUDE.md` (two house rules: no company or product name in any input CSV, generated
   ones included; a library's tests read no other library's files).
2. `KRLIB-SEC-PLAN.md`: §0, §2 (KR1–KR8), §4, §5, §7, §8, §9, **your product's §6 note**
   (its analysis: the opening state, the rebase sites, the clocks, counts and caps, the
   splice months and variants, S's defects, the names and S tests, the measurements), and
   every *Record* already in the plan (M0's, and each earlier product's: what they built,
   their departures, and what they carried to later products binds you).
3. `JPLIB-SEC-PLAN.md`: **§4 whole** (lines 1112–1578: the recipe and every rule the
   reviews settled — each binds you from your first commit, because each was found by a
   fault a test missed), §5 (1581–1605), and the **Term template**: §6.1's note and its
   E record, *Record — M1* (1642–2234), which says exactly what an E step delivers, how it
   was measured, which faults it injected and what its review found. Then your analogue's
   note and E record (your prompt gives the lines), and skim its C record for what the C
   step will need of your E model.
4. `USLIB-SEC-PLAN.md` for the vocabulary the rules use: D3–D8 (306–668), D11's R1–R17
   (712–988), the Phase 1 recipe §5.1 (1206–1330) and tests §5.2 (1331–1497).
5. The code: your S model `<Name>_KR_S` (every cell), its CSVs, `model.md`,
   `technical-notes.md`, `product-spec.md` (the contract's bounds), its S test module; the
   harness `lifelib/libraries/krlib/tests/kr_sec_support.py` (`SecSpec`, `build_sec_table`,
   `write_generated`, `twin_mismatches`, `frame_mismatches`, `temp_inputs`, `fingerprint`),
   `kr_registry.py`, `test_model_conventions_kr.py` (its SEC section is what your model must
   pass), `conftest.py`; the tools `tools/gen_sec_points.py` and
   `tools/gen_sec_fingerprint.py`; and your analogue's built model, `model-sec.md`,
   `run_sec.py`, `SecSpec` (in its library's `*_sec_support.py`) and **test module** — the
   jplib modules (`lifelib/libraries/jplib/tests/test_<slug>_jp_sec.py`) are the settled
   form your module ports: adapt each test to your product rather than inventing new forms,
   and leave out (recording why) only what cannot apply. The tree holds the analogues at
   stage EC; your model is stage E (string timings, `point_id` parameter, pandas lookups),
   so take their in-force design and their tests, not their C representation.

## What to deliver, in three commits (KR2; jplib's *Record — M1*)

1. **The copy.** `products/<slug>/<Name>_KR_S` copied to `<Name>_KR_SEC` without
   `__pycache__`, with `_name` changed in its `__init__.py` and nothing else.
2. **The enhancement**, at stage `"E"`:
   - the model: the clocks (`policy_count`, `duration_mth_init`, `duration_mth(t) =
     duration_mth_init() + t`, `t_entry()`, `is_active(t)`, S's frame from issue as
     `end_mth()` or the like, `proj_len()` refusing a point outside cover by name,
     `pols_new_biz(t)`); every policy month S reads as `t` rebased (R1a); one cell a month
     for every chain, based at `t_entry()` on the opening state for a point in force and
     the issue values for new business, zeros before issue, no backward recursion (R2);
     the count's timings with `BEF_NB`; acquisition and initial commission on
     `pols_new_biz(t)`; expense inflation and any path on the valuation clock (D7); the
     opening state's accessors and companions' readers; `Data` reading
     `model_point_table_sec.csv` and each companion, refusing by name every malformed
     value it or a cap reads (blank, text, infinite, out of range, a key at `2**53`), its
     rules in a stated order; the contract's bounds refused in `proj_len()` through
     lower-case References; the caps bound second; NaN kept to the checks (value-first
     `max`/`min` on residuals); checks' tolerances scaled by the counts their residuals
     carry; `future_horizon_mth` 120; every docstring on the valuation clock; compile-neutral
     writing (uslib M14's list: numbers, bools and int codes for switches; no new strings,
     tuples, lists, Series or `None` returns; positional calls; `bool(...)` around
     comparisons that can meet a numpy scalar);
   - its `SecSpec` in `kr_sec_support.py`'s product specs (between the markers): derived and
     future rows (the §6 note proposes them), state extractors, companions' builders,
     `exempt` cells with a reason each, `c4_also`; and the long comment above the entry in
     the precedent's form;
   - the generated inputs, written by `python tools/gen_sec_points.py <Name>_KR_SEC`
     (never typed), and checked clean by `--check`; the names search (CLAUDE.md) on them;
   - `tests/test_<slug>_kr_sec.py`: T1 (in the conventions), T2 on a **core** by default and
     the full grid under `sec_full`, T3, T4, T5 (table-driven malformed rows, the contract's
     points refused, every-state, the edges), T6, the product's own facts, the rules test,
     the cold-depth bound, K14's history tests, the caps and NaN tests, the outside-cover
     guards, the block, the extract and the runner, the committed rows against S, the
     docstring and RST tests, the core-reach test, C4's also, and the module's place for
     C2's fingerprint; module-scoped models released as each class closes; the default run
     within five minutes and 4.5 GiB, measured alone;
   - `run_sec.py` (one point or `--block`, ASCII alone, `KRW`, romanized Korean as every
     krlib `run.py` prints; at E `--cython` stops with `build_sec_cy.py`'s message);
   - `model-sec.md`, *In-Force Implementation Notes*, in the sections of jplib's pages (read
     your analogue's and Term_JP_SEC's), every column with the instant it is measured at,
     the departures table, the tests;
   - the registry entry directly after the twin, stage `"E"`, with its `INPUT_FILES`;
   - the conventions' entries the model needs (`CLOSING_POLS_IF`, `TWIN_FLOORS`,
     `TWIN_FRAME_ENDS`, `EXTRA_POINT_ASSERTIONS`, `CHECK_EXEMPTIONS`), each comment saying
     why, or why none;
   - the `sec_kr` job (Term's step creates it, `sec_jp`'s copy; each later step adds its
     module to the list) and the job test that holds it;
   - krlib's `index.md`: the product's row names its SEC model (Term's step also adds the SEC
     paragraph, the time index's SEC sentence and the files table's rows, as jplib's M1
     did); the doc pages by `python tools/gen_scaffolding.py lifelib/libraries/krlib`
     (`model-sec.md`'s stub and the model's autodoc pages).
3. **The fingerprint**, frozen alone: `python tools/gen_sec_fingerprint.py <Name>_KR_SEC`
   writes C2's literal into the module (read the tool's usage), and nothing else changes.

## The gate (on your final tree, heavy runs one at a time; time them with
`python /tmp/claude-0/s/320316467262/scratchpad/bin/timed.py <command>`)

- the module by default (`-m "not cython"`), and on the full grid under
  `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`;
- krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), the
  conventions holding your model;
- `python tools/gen_sec_points.py --check <Name>_KR_SEC` and `python
  tools/gen_sec_fingerprint.py --check <Name>_KR_SEC`;
- `python tools/check_sec_harness.py` (exit 0, four copies' worth: uslib's against three);
- `python tools/doccheck.py` (zero) and `python tools/gen_scaffolding.py
  lifelib/libraries/krlib --dry-run` (0 files);
- the twins against S at rtol 0 and atol 0, and the names search on every CSV of the
  product: `python /tmp/claude-0/s/320316467262/scratchpad/bin/names_search.py
  lifelib/libraries/krlib/products/<slug>` (terms drawn from `sources.md`), plus a run with
  `--extra` and the plan options and brands your §6 note's *Names* lists, which the script's
  rules do not draw; both runs recorded.

Memory: krlib's whole suite peaks near 6.5 GiB in one process, almost all of it the
conventions module (§8 K21). Check `free -g` before a whole-suite run (≥ 9 GB available);
otherwise run it module by module and say so in the record. Python 3.11.18 is at
`/usr/bin/python3.11` (no modelx there unless you make a venv); the C steps use it for the
guarded-sum tests.

**No names in what you author.** CLAUDE.md bars company and product names from every input
file, generated ones included. Beyond it: some krlib S docstrings name carriers (Term's and
WholeLife's, among others), which is recorded for the owner and left in S. Where your SEC
docstrings or pages keep or adapt such text, cite the carrier by its source tag instead
("one carrier [S6]"), as jplib's docstrings do, and say in your record which you reworded.

## Faults

Inject faults into **copies** of your work, one at a time, never committed, and confirm each
fails the test meant to catch it (jplib's *Record — M1* injected 49: an opening column
ignored, history recomputed from References, a contractual test on the wrong clock, a bound
first, a refusal removed or misplaced, a chain made two cells a month, the count's algebra,
and the rest). A fault that passes every test means a test is missing: add it and record
it.

## Commit style and record

Messages in the repository's style (`<Name>_KR_SEC: ...`, `<Name>_KR_SEC tests: ...`,
`<Name>_KR_SEC docs: ...`), each ending with exactly:

```
Co-Authored-By: <the attribution line the session gives>
Claude-Session: https://claude.ai/code/session_01Namo1LmmTirkzZd7v1WDgp
```

Do **not** edit `KRLIB-SEC-PLAN.md`; the orchestrator lands your record. Write it to
`/tmp/claude-0/s/320316467262/scratchpad/records/<milestone>.md` in the form of
JPLIB-SEC-PLAN.md's *Record — M1*: the commits table; *What exists now*; *Departures and
precisions* (each place you left the §6 note, and why); *Measured* (every number from a
run, with its time, peak and load); *Faults*; *Carried into the C step and after*. Reply with
your worktree path and branch, the commits, the gate, the fault tally, and the decisions you
need from the orchestrator, each with your recommendation. Use they/them for any person you
refer to. The machine has 4 CPUs and 15 GB shared with other agents: run one heavy process
at a time.

## Memory on the shared machine

Several agents share this machine, and runs started with 9 GB free have been killed by the
kernel as others grew beside them. Run every heavy command through
`/tmp/claude-0/s/320316467262/scratchpad/bin/heavy.sh`, which holds machine-wide slots so at
most two heavy runs share the machine: krlib's suite or the conventions module with `--big`
(both slots: `heavy.sh --big python -m pytest ...`), and a full grid, a compiled shard or a
module run of more than 2 GB with one slot (`heavy.sh python -m pytest ...`). It waits for a
slot by itself. Smaller runs need no slot.

Wrap one test command in each heavy.sh call, never a pipeline or a sequence of several runs, so a slot frees between steps: the line, first come first served, has stalled for an hour behind slots held through long scripts. A third slot takes ordinary heavy runs beside a big one.

Give each pytest run a `--basetemp` of its own, a new folder under your scratch directory, and remove it
when you are done with it; never pass `-o tmp_path_retention_policy=none`. In pytest 9.1.1 that flag removes
no test's folder, takes no lock on its session's folder in /tmp/pytest-of-root, and at its exit removes every
unlocked numbered folder there, other agents' among them (LTC's C-step rework lost a run's folder to it).
The disk filled once during a full-grid run: check `df -h /` before one, and remove your temporary trees.

Big runs and ordinary runs now wait in two lines, ordinary ones taking slot 3 first, so a big run waiting for its two slots no longer holds them back. And krlib's whole suite (the 7 GB `--big` run) is run once per step, by the builder: a reviewer runs the module by default and on the full grid, the conventions' cases of the model (`-k <Model>`), the compiled conventions and the checks, not the whole suite; a rework runs the whole suite only if it changes a shared file (the registry, the harness, the conventions, the workflow), and otherwise the same as a reviewer.
