# Brief: review one step of KRLIB-SEC-PLAN.md

You review one built step of `KRLIB-SEC-PLAN.md` (M0's items, or one product's E or C
step) in `/home/user/lifelib-products`, as a second agent reviewed each step of jplib's
(JPLIB-SEC-PLAN.md §7, *How each step is built*). Your prompt names the step, the commits
(a range on a branch or worktree), the builder's brief and record, and the worktree to
read them in. You change **nothing** in that worktree: you read, run and inject faults on
**copies** under `/tmp/claude-0/s/320316467262/scratchpad/review/<step>/`.


**First, your worktree's base.** The worktree the tool gives you is created at `main`
(85a929a), not at the branch this plan lives on. Before reading anything, fast-forward it to
the commit your prompt names: `git merge --ff-only <commit>`, then check `git log --oneline
-3`. Everything you read and run must be at that commit.

## Read

The step's brief, the plan's sections it builds (KRLIB-SEC-PLAN.md §0, §2, §4, §5, its §6
note or §3, §7), the builder's record, the commits themselves, and the precedent the brief
cites: JPLIB-SEC-PLAN.md §4 whole (lines 1112–1578) — each rule there binds the step — and
the analogous jplib record with its *Review and rework* (Term's: M1 1845–2234, M2
2235–2721; M0's: 380–817; M0 item 0's: 818–1110), which shows what a review finds.

## Do

1. **Re-run the gate** the brief lists, on the step's final tree, one heavy run at a time,
   timed with `python /tmp/claude-0/s/320316467262/scratchpad/bin/timed.py <command>`.
   Report any count, time or peak that differs from the record.
2. **Re-derive the numbers independently**: for an E step, re-implement the opening
   state's extraction from S your own way and compare every committed column and companion
   line; restate a few rows of your own choosing (months and variants the grid does not
   hold) and compare SEC with S from there; compare every cached value of the twins at
   rtol 0. For a C step, sweep the E and C models on the committed points and part of the
   grid and compare bit for bit. For M0, re-derive the harness copy, the statement counts,
   the toolchain sizes and the harness tests' expectations.
3. **Inject faults** (at least 25), each into a copy of its own, each a defect a careless
   later edit could plausibly make, chosen from every class the precedent's reviews used;
   run the tests meant to catch it. Each fault that passes every test is a **finding**.
4. **Read for the rules**: each rule of JPLIB-SEC-PLAN.md §4 that applies, and each
   statement the step's docstrings, `model-sec.md`, comments and record make; each that is
   false, unheld by a test, or untrue to the plan is a finding. Also CLAUDE.md's two rules
   (names in any CSV, generated ones included; no test reading another library's file).

## Write

Your findings to `/tmp/claude-0/s/320316467262/scratchpad/reviews/<step>.md`, in the form
of the precedent's *Review and rework* bullets: each finding numbered, its class (a defect
in what the model computes or refuses, a gap in what the tests hold, prose, the record,
the plan), the evidence (the command and its output, the fault and the tests it passed),
and the fix you recommend. Then the gate's results and the faults table (each fault, what
caught it or "missed"). Reply with a summary: the number of findings by class, the
faults caught and missed, and whether any number is wrong. Use they/them for any person you
refer to. The machine has 4 CPUs and 15 GB shared with other agents: one heavy process at
a time.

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
