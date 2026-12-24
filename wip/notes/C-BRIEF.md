# Brief: build one krlib product's C step (`<Name>_KR_SEC` to stage "EC")

You build the **C step** of one krlib product for `KRLIB-SEC-PLAN.md`, in
`/home/user/lifelib-products`: the product's `<Name>_KR_SEC`, at stage `"E"` since its E
step, made to compile under modelx-cython into C-typed code, as lifelib's
`basiclife/BasicTerm_SC` is derived from `BasicTerm_S`, **moving no number**. Your prompt
names the product, its milestone, its analogue and your worktree. You work in a **git
worktree of your own**; commit there, and **never push**.


**First, your worktree's base.** The worktree the tool gives you is created at `main`
(85a929a), not at the branch this plan lives on. Before reading anything, fast-forward it to
the commit your prompt names: `git merge --ff-only <commit>`, then check `git log --oneline
-3`. Everything you read and run must be at that commit.

## The specification, in the order to read it

1. `CLAUDE.md`.
2. `KRLIB-SEC-PLAN.md`: §0, §2, §4 (krlib's own settled rules, if any), §5, §7, your
   product's §6 note (its *C:* list: arrays, decodes, codes, sums, Python left in projection
   cells, caches and bounds, the stack) and its E record (what your model is, what the E
   step carried to you), and every earlier C record in the plan.
3. `JPLIB-SEC-PLAN.md` §4 whole (1112–1578), with particular care for *Settled by Term's C
   step*, *Settled by IncomeTerm's C step* and each *Decided at the review of* a C step
   (M10, M4, M6, M12, M8, M14, M18, the Close); and the **C template**, jplib Term's
   *Record — M2* (2235–2721), which says what a C step delivers, how it was measured and
   what its review found. Then your analogue's C record (your prompt gives the lines).
4. `USLIB-SEC-PLAN.md` D11's rules R1–R17 (712–988), the Phase 2 recipe §6.1 (2002–2044) and
   tests §6.2 (2045–2117), and Term's Phase 2 template (USLIB §7.1, *Record — M14*,
   2560–3139).
5. The code: your model at stage E; your analogue's built model at stage EC with its
   `sample_sec.py`, `spec_sec.py`, `model-sec.md`'s *The compiled model* and its module's
   representation and compiled sections; `kr_sec_support.py` (`SecBuilds`,
   `compiled_case`, `run_compiled`, `compiled_mismatches`, `full_sweep`, `typing_faults`,
   `spec_faults`, `c_faults`, `static_faults`, `release_faults`, `cython_shard`),
   `test_compiled_conventions_kr.py`, krlib's `build_sec_cy.py`, and `tools/bench_sec_cy.py`.

## What to deliver, in two commits (jplib's *Record — M2*)

1. **The C step**: `Projection` keyed by `idx`; every model point attribute a projection
   cell reads a C number from a `Data` vector at `idx`; every table an array indexed by
   ints, padded, with one reader each, refused at both ends; text decoded into numbers and
   flags in `Data`; timings and kinds int codes (all-capital int References); a total over
   more than two kinds that can be non-zero a Neumaier loop held to S's `sum` by
   `float.hex`; caches sized from the contract in `spec_sec.py`, each size derived in a
   comment and held by a test; `sample_sec.py` calling every cell, its recursion limit four
   times the export's measured need; the label accessors left Python (`"reporting"`), any
   kept builtin or module function under `"python_calls"`, S's cells kept for a reader
   under `"engine"`; the registry at `"EC"` with `"param": "idx"`; the spec's
   `twin_arg_map` and C4's also on int codes; the module's **representation section**
   (sums' guard, decodes on every value, padding and readers, dtypes against the docstring
   tables, parameterless cells Python numbers, the spec's sizes and the sample's limit
   against their comments, the runner's rebuild, what the vectors cannot hold, zero
   divisors and overflows against S's own errors) and **compiled section** (C4 on the
   splice grid in chunks with the model's `also`, at the contract's extremes, where the
   caps bind, counting no policy, on float keys, at an anchor past the caches; the compiled
   refusals message for message and the compiled-only `IndexError`s; the deepest cold call
   of each chain head on a 1 MiB thread and on the main thread; a Reference set late; the
   runner compiled); the product's shard in `cython_kr` and the 3.11 step's guarded tests
   by node id where a sum's bits are held; `run_sec.py --cython`/`--build`; `model-sec.md`'s
   *The compiled model* but its *Speed*; `index.md`'s `sample_sec.py`/`spec_sec.py` row
   where the product's is the first.
2. **Its docs, with C6**: `python tools/bench_sec_cy.py krlib/<slug>` (three runs on one
   build, each started below a load of 2 as the tool reports, medians and ranges, one bench
   at a time on the machine), recorded in `model-sec.md`'s *Speed* and the row `index.md`'s
   compiled-speed table gives the product. **Not made in your step** (KRLIB-SEC-PLAN.md §7
   and §6.1's *Record — M2*, *Decided* 5): while six agents share the machine its load stays
   above 2, so your C step lands without this commit, and the benches run together later on
   a quiet machine. Leave, as Term's builder did in
   `/tmp/claude-0/s/320316467262/scratchpad/m2/`, a bench driver (rebuild from the tip's
   model, wait for the load, run until three valid runs) and a filled-in template of the
   *Speed* subsection and the `index.md` row, and say in your record's *Remains* how to
   finish.

"No number moved": sweep the E model and the C model by C4's expectation, the full sweep
and the also, on the committed points and on the full splice grid, and compare every value
bit for bit; name every value that differs and why (a blank's NaN that became 0.0 beside a
flag, R8). The fingerprint is reproduced.

## The gate

- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=<slug> python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`, by default and with `KRLIB_SEC_FULL=1`; the
  `toolchain` shard the same;
- the module by default (`-m "not cython"`, five minutes and 4.5 GiB alone) and on the full
  grid; krlib's suite without the SEC modules;
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`;
  `check_sec_harness.py`; `doccheck.py` zero; the scaffolding's dry run 0 files;
- Python 3.11 is installed here, `/usr/bin/python3.11` (3.11.18), without modelx: make a venv
  (`/usr/bin/python3.11 -m venv <scratch>/venv311`, then `<scratch>/venv311/bin/pip install
  -r requirements.txt` from the repository's root; Term's builder kept one at
  `/tmp/claude-0/s/320316467262/scratchpad/m2/venv311`, which you may reuse), run there the
  conventions' cases of your model and each test that guards a sum's bits, and say which
  they are; a compensated loop that parts from 3.11's plain `sum` takes a `TWIN_FLOORS`
  entry under `if not SUM_COMPENSATES`, as Term's do.

## Rules the C template settled

Read §4's *Decided at M2* and §6.1's *Record — M2* before writing: each table is held from
its first age (not "padded from 0" as §6's C lists say); every `**` of your model is read
against the frame's domains and takes M22's form where an input the frame accepts overflows
it, your note's list of powers a floor; the 3.11 floors share `SUM_COMPENSATES`; the
representation and compiled sections port Term's (`test_term_life_kr_sec.py`), krlib's own
template, before jplib's.

## Rules the later C steps settled (read each record's *Carried into later products*)

Every C record in the plan ends with *Carried into later products*: Term's review (§6.1,
after *Record — M2*), Immediate's (§6.10, M16), Medical's (§6.4, M10), VA's (§6.9, M18),
WholeLife's (§6.2, M4), Cancer's (§6.5, M12), and LTC's and Pension's as they land. Read
each; they bind your step. In short:
- *Term's review* (M2): a cell reached only under a module but swept on every point by C4's
  full sweep is guarded off it; the sample's limit is four times the export's need,
  bisected on every cell the closing time reads (not the chain heads alone), one child at a
  time; a total is held at an infinite total and in its order, whatever its kinds
  (`ORDER_ROW`: search rows of your own making for one where the order shows, as JPLIB §4 asks; M4 took a three-kind total to show none, and its review found one, a 감액 month with one kind near 2⁻⁵³ of the total beside a rounding tie); every array is held on inputs
  that move it; each Reference a refusal names has a case written as an int; every
  compiled-only `IndexError` is listed.
- *The stack, first* (M18, M12): measure the deepest cold call of every chain on the first
  build, before any test, a chain on its own clock (a ledger from month 0) and the month
  after the frame included; over K22's 320 KiB, read a chain previous-month-first (VA's way,
  376 KiB to 296) or block it by policy year, and say which.
- *Every cell called compiled at the last index of each of its caches* (M4, M12), on rows of
  the shortest and the longest cover: the compiled-only `IndexError`s the plan names are not
  all, and a cache read by a cell of a wider width must share that width.
- *Sizes from your own E model's largest argument* (M4), each held by C4 at the extremes
  (VA's `k` was held by nothing else).
- *Each local typed once* (M4); *a loop counted from a cell that holds the int,* not from
  `int()` of a double (M18).
- *Every array element read with `float()` or `int()`, in a message too* (M12): a numpy
  element prints `np.float64(...)` in modelx and a plain float compiled.
- *A record kept by label is read by label* (M12): at EC the projection's key is a position.
- *The compiled conventions' C4 takes the committed points ten at a time* (`C4_POINTS`, M12),
  each companion's rows with them; measure each compiled comparison's time before the full
  grid takes it, and keep the `cython_kr` shard inside its hour on ubuntu (M12, *Decided* 1).
- *Never edit a test file while its module runs* (M12): modelx reads replaced formulas'
  source from the file as it is.
- *The first CI run* (§4, *Decided at the first CI run*): CI installs pandas 3.1.2, whose
  parser reads a float's text exactly where this machine's 3.0.5 reads some an ulp off, so
  no test may assert that a value read back from a CSV differs from the value written; and
  a test that reads a child process's output passes it
  `env={**os.environ, "PYTHONIOENCODING": "utf-8"}`, since a Windows pipe writes Korean as
  backslash escapes otherwise. A venv with CI's versions is at
  `/tmp/claude-0/s/320316467262/scratchpad/ci/venv_pd31`: run your module there by default
  once, in a slot.

## Memory

Run every heavy command through `/tmp/claude-0/s/320316467262/scratchpad/bin/heavy.sh`,
which holds machine-wide slots so at most two heavy runs share the machine: krlib's suite or
the conventions module with `--big` (both slots), a compiled shard, a full grid or a module
run of more than 2 GB with one. It waits for a slot by itself. Lower `C4_CHUNK` if a shard
nears 4 GB.

## Faults, commits, record

As the E brief (`/tmp/claude-0/s/320316467262/scratchpad/E-BRIEF.md`, last three sections),
with jplib's *Record — M2* faults as the pattern (a size one short where the sample does not
reach it, an int Reference set to a fraction, a reader one past its end, a code no cell
takes, a plain sum where the order shows, …). Record to
`/tmp/claude-0/s/320316467262/scratchpad/records/<milestone>.md` in the form of
*Record — M2*.

Wrap one test command in each heavy.sh call, never a pipeline or a sequence of several runs, so a slot frees between steps: the line, first come first served, has stalled for an hour behind slots held through long scripts. A third slot takes ordinary heavy runs beside a big one.

Give each pytest run a `--basetemp` of its own, a new folder under your scratch directory, and remove it
when you are done with it; never pass `-o tmp_path_retention_policy=none`. In pytest 9.1.1 that flag removes
no test's folder, takes no lock on its session's folder in /tmp/pytest-of-root, and at its exit removes every
unlocked numbered folder there, other agents' among them (LTC's C-step rework lost a run's folder to it).
The disk filled once during a full-grid run: check `df -h /` before one, and remove your temporary trees.

Big runs and ordinary runs now wait in two lines, ordinary ones taking slot 3 first, so a big run waiting for its two slots no longer holds them back. And krlib's whole suite (the 7 GB `--big` run) is run once per step, by the builder: a reviewer runs the module by default and on the full grid, the conventions' cases of the model (`-k <Model>`), the compiled conventions and the checks, not the whole suite; a rework runs the whole suite only if it changes a shared file (the registry, the harness, the conventions, the workflow), and otherwise the same as a reviewer.
