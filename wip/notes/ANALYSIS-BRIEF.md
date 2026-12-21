# Brief: analyse one krlib S model for its `_KR_SEC` model (KRLIB-SEC-PLAN.md §6)

You are one of ten analysts. Each takes one product of krlib, the Korean library of
`/home/user/lifelib-products` (a staging repository for lifelib reference models), and writes
the **per-product note** of a new plan, `KRLIB-SEC-PLAN.md`, *before any SEC code exists*.
Your prompt names your product. This file is the brief all ten share.

## The goal you are analysing for

The owner asked: "Develop `*_SEC` models for all krlib products by referring to the
precedents in uslib, uklib and jplib." Each krlib product has a model `<Name>_KR_S`. Beside
it will go `<Name>_KR_SEC`, derived from it in two steps, as was done for uslib's twelve,
uklib's seven and jplib's nine products:

1. **E — in force at time 0.** Besides new business, the model projects model points
   already in force at a valuation date `t = 0` (as lifelib's `basiclife/BasicTerm_SE`
   extends `BasicTerm_S`): `duration_mth`, `policy_count`, an **opening state** per point
   (columns of `model_point_table_sec.csv`, and companions `*_sec.csv` for vectors), every
   policy-month test rebased onto `duration_mth(t)`, new business entering through
   `pols_new_biz(t)`, future new business up to a horizon.
2. **C — compilable** under modelx-cython (`Projection` indexed by `idx`, inputs as numpy
   vectors, int codes for timings/kinds, C scalars and arrays).

The S model is the reference and is not changed (apart from "S-side items" of M0, below).
The SEC model point table is **generated** from S by the harness: twins of every S point,
**derived** rows (an S point restated in force at S month `d`, opened with S's own state
there), and **future** rows. Tests then hold SEC to S: T1 (new-business twins agree cell by
cell), T2 (each derived row continues S from month `d`, to 1e-9), T3 (future rows are S
shifted), T4 (count algebra), T5 (malformed inputs refused), T6 (regeneration).

## Read first (in this order; line numbers are exact)

1. `/home/user/lifelib-products/CLAUDE.md` — two house rules (no company/product name in
   any input CSV; a library's tests read no other library's files).
2. `JPLIB-SEC-PLAN.md` lines 1–111 (status, goal, §0), 113–213 (§1 findings H1–H9: the
   *kind* of finding your note feeds), 1112–1578 (§4, the recipe and every rule the earlier
   steps settled — your note must anticipate them), 1608–1640 (§6's introduction and table).
3. The jplib/uklib/uslib notes your prompt names as your product's analogues — read the
   note itself (from its `### 6.N` heading to its first `#### Record`), and skim the E and C
   records after it for what the build actually found. Also read jplib's §6.1 Term note,
   lines 1642–1844, the template every note follows.
4. `USLIB-SEC-PLAN.md` §3 decisions for the vocabulary the notes use: D3 (time axis) 306–355,
   D4 (new business) 356–374, D5 (counts) 375–473, D6 (opening state) 474–582, D7 (two
   clocks) 583–623, D8 (files) 624–668, D11 (C rules R1–R17) 712–988; §5.2 tests 1331–1497;
   §6.2 compile tests 2045–2117. `UKLIB-SEC-PLAN.md` §8 for K14 (history the splice cannot
   see) at 5095–5138.
5. Your krlib product, under `lifelib/libraries/krlib/products/<slug>/`: `model.md`,
   `technical-notes.md` (the model sections: state variables, recursions, processing order,
   worked example), the S model `<Name>_KR_S/Data/__init__.py` and
   `<Name>_KR_S/Projection/__init__.py` (read **every** cell), every CSV, `sources.md`, and
   `product-spec.md` for the contract's bounds (issue ages, terms, menus). Its S tests:
   `lifelib/libraries/krlib/tests/test_<slug>_kr.py`, and
   `lifelib/libraries/krlib/tests/test_model_conventions_kr.py`, `kr_registry.py`.
6. The analogue's built SEC model, for how E and C were realised:
   `lifelib/libraries/<lib>/products/<slug>/<Name>_<XX>_SEC/` and its `model-sec.md`, and
   its `SecSpec` in `lifelib/libraries/<lib>/tests/<xx>_sec_support.py` (search
   `SEC_SPECS`).

## What to do

All experiments run on **scratch copies** under
`/tmp/claude-0/s/320316467262/scratchpad/proto/<slug>/`. **Write nothing under
`/home/user/lifelib-products`**, run no `git` command that changes anything, commit nothing.

1. **S's run.** Read the model, run every shipped point through every `result_*` report and
   every `check_*` (they should all be True), and time the read and the sweep. Record each
   point's frame (`proj_len()`), whether it is new business (all krlib S points are expected
   to be, projected from issue — confirm), and the cache entries a point.
2. **Cold depths**, on a model just read (nothing cached), by modelx's stack trace — the
   precedent's method:
   ```python
   mx.start_stacktrace(maxlen=None)
   try:
       proj.net_cf(proj.proj_len() - 1); trace = mx.get_stacktrace(summarize=False)
   finally:
       mx.stop_stacktrace()
   level = deepest = 0
   for event, *_ in trace:
       level += 1 if event == "ENTER" else -1; deepest = max(deepest, level)
   ```
   For `net_cf` at the last month on each shipped point and at the **longest cover the
   contract admits** (a scratch point at the youngest issue age to the longest term), and
   for each chain head; say how many cells a month each chain runs (the E model must run
   **one cell a month**, D5/R2). Estimate the compiled stack (the precedent found about
   240 bytes a level; 1 MiB asserted; block by policy year if the margin is under 2×).
3. **The prototype**, the heart of the note. Build a scratch E prototype: S read from a
   scratch copy and rewritten in memory (e.g. `cells.formula = ...`, or a copy of the model
   folder edited) so that a point can open **in force at S month `d`** from an opening state
   you list, and compare its rows with S's own rows from month `d` on (every `result_cf()`
   column and every state cell), at several `d` per point that straddle the product's
   events (anniversaries, premium end, renewals, waiting periods, guarantee ends, the
   payout start, …), with every Reference that ships at 0 or off switched on in a second
   pass. Report rows compared and the largest relative difference. Then **drop each state
   in turn** and report what moves and by how much (this is what proves each column is
   needed). Where S recomputes history from today's tables (a premium fixed at an earlier
   renewal, a benefit amount frozen at a claim, a locked rate), say so: that is K14 history,
   which no splice can see, and the note names a test whose column departs from the
   References.
4. **Rebase sites (R1a).** Every place S reads `t` as a *policy* month (`t == 0`,
   `t < 12`, `t // 12`, `t % 12`, `range(...)` look-backs, `t >= wait`, `t == proj_len()-1`,
   bases at `t == 0`, `pols_if(t + 1)` reads that would count next month's new business,
   inflation exponents, acquisition charged at `t == 0`, …), counted, by cell.
5. **Inputs, counts and caps.** Which inputs move onto the valuation clock (D7: expense
   inflation, any rate/FX/index/scenario path) and which stay on the policy clock
   (schedules, tables by policy year or attained age). The count's timings (`BEF_NB`,
   `BEF_DECR`, …, `AFT_DECR`). Every **cap written bound first** (`min(1.0, q)`) — list
   each with its cell: M0 puts them bound second in S (bit for bit) — and each rate left
   uncapped and what happens past 1 (complex counts, negative claims). Every flag read
   with `bool(...)` (a blank reads True; `bool("0")` is True on a text column). Where a
   share of the **issued** cohort is read (a selective-lapse ratio, a `lapse_cum`),
   the count-free form the precedent requires (`cohort_frac_init`; §4 *Settled by Term's E
   step*).
6. **Splice months and variants**: the months T2 should restate at, and the variants (each
   a change of S's columns or References) needed for every branch the shipped points leave
   unreached.
7. **C**: arrays (each table as an array keyed by ints; padded), decodes (text columns →
   numbers/flags), codes (timings and claim kinds as int codes; how many claim kinds can
   be non-zero in a month — where more than two can be, a compensated (Neumaier) sum held
   to S's `sum` by `float.hex` is needed: count months where a left-to-right total differs
   from `sum`), Python left in projection cells (pandas reads per call, generators,
   `math`, `round`, keyword calls, float parameters, text accessors), cache sizes derived
   from `product-spec.md`'s contract bounds (`t` = longest frame + future horizon 120 + 2,
   and every other parameter's range), bounds S does not enforce (issue ages, terms, menus),
   anything never reached.
8. **S's own defects met** (bound-first caps losing a NaN with every check passing, blank
   flags read True, unvalidated `Data`, a check that cannot fail, a terminal rate of 1,
   divisions by zero, …): each with the experiment that showed it. Say which move numbers
   S's goldens pin (kept in both models and recorded) and which are states S should never
   reach (refused in SEC alone).
9. **Names** (CLAUDE.md): search every column of every CSV in the product directory,
   case-insensitively (NFKC-normalised for Korean), for every company and product name
   `sources.md` cites (legal names, brands, abbreviations, product names, document codes,
   URL host labels). Report the terms searched and every hit.
10. **S tests**: which S tests would break once SEC files sit beside the model
    (`test_inputs_live_beside_the_model`-style exact CSV sets, a test writing a CSV beside
    the shipped model, the conventions' `test_every_csv_beside_the_model_is_actually_read`,
    and krlib's two provenance tests, which every CSV beside a model but
    `model_point_table.csv` must pass — say what a generated `*_sec.csv` would need).
11. **M0's S-side items for this product**: the caps to put bound second (cell, line), the
    count (does `pols_if_init()` read a `pols_if_init` column of the model point table, or
    return a literal? The harness needs the column on every S table), tests to move to the
    subset form or a temporary copy, and any name to rename.

## What to write

One file, `/tmp/claude-0/s/320316467262/scratchpad/analysis/<slug>.md`, in English, in the
precedent's style (read jplib §6.1 and §6.7 for it): measured, exact, every number from an
experiment you ran and say how; Korean terms in Hangul with the English beside them as the
library does; no speculation presented as a finding. Sections, in this order:

```
### 6.N <English name> (<Korean name>) — `<Name>_KR_SEC` (E: S|M|L, C: S|M|L)

*Today:* …
*E — the opening state* (D6), beyond `policy_count` and `duration_mth`: … each item
   classed (a) a state S carries, (b) history S recomputes from today's References (K14),
   (c) a companion vector (its key, its length, who decides the length), (d) derivable.
*E — rebase* (R1a): N sites in M cells: …
*E — inputs, counts and caps.* …
*Splice months:* … Variants: …
*C:* arrays; decodes; codes; sums; Python in projection cells; caches and bounds; the stack.
*S's own defects met:* …
*Names:* …
*S tests:* …

#### Measurements
(each experiment: what was run, on what, the numbers, the time and peak memory)

#### For the orchestrator (not for the plan)
- the analogue to copy from, and where this product departs from it;
- a proposed SecSpec: `derived` pairs `(S point_id, d)` with a reason each, `future` pairs,
  state columns and companions (file name, key, columns), `exempt` cells with reasons;
- the M0 item-0 list for this product (item 11 above);
- decisions the owner or orchestrator must take, each with your recommendation;
- anything in the S model you could not explain.
```

Then reply with a summary of at most 40 lines: the opening state, the crux, the sizes
(E and C as S/M/L), the measurements that matter, and the decisions you recommend.

## Constraints

- The machine has 4 CPUs and 15 GB shared with up to five other agents: run **one heavy
  process at a time**, keep each under ~2.5 GB, and time heavy runs with
  `python /tmp/claude-0/s/320316467262/scratchpad/bin/timed.py <command>` (prints elapsed,
  peak RSS and load). Prefer a prototype over one or two points at many months to all
  points at all months.
- Python 3.13, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3, modelx-cython 0.1.0, gcc 13.3 are
  installed. Run models with the repository's own code; nothing needs installing.
- Write nothing under `/home/user/lifelib-products`; commit nothing; push nothing.
- Use they/them for any person you refer to.
