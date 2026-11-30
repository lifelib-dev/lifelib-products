# Plan — `*_JP_SEC`: jplib models that run in force, then compile

**Status:** Draft, 2026-11-30, written and accepted the same day under the owner's instruction
to develop jplib's `_SEC` models by the uslib and uklib precedent; §9's decisions are taken
as recommended, each one the decision UKLIB-SEC-PLAN.md §9 confirmed for uklib where the two
libraries share it. Like USLIB-SEC-PLAN.md and UKLIB-SEC-PLAN.md, this document is both the
specification and the record: each milestone records what it actually did, including where
the implementation departed from the plan.

Every number in it was measured in this repository, under modelx 0.33.0, pandas 3.0.5,
numpy 2.5.3 and modelx-cython 0.1.0 with gcc 13.3 on Python 3.13, or is quoted from one of
the two earlier plans, and each is given with the experiment that produced it.

**Goal.** For each of the nine jplib products, add a model `<Name>_JP_SEC`, derived from its
`<Name>_JP_S`, with the two enhancements USLIB-SEC-PLAN.md made to uslib's twelve and
UKLIB-SEC-PLAN.md to uklib's seven, done in sequence:

1. **E — in force at time 0.** Besides new-business model points, the model projects model
   points already in force at the valuation date `t = 0`, as lifelib's
   `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
2. **C — compilable.** The model's exported pure-Python form compiles under modelx-cython
   into C-typed code, as `basiclife/BasicTerm_SC` is derived from `basiclife/BasicTerm_S`:
   `Projection` indexed by `idx`, inputs as numpy vectors read by element, and projection
   logic in C scalars and C arrays.

The `_S` models are not touched, but for the S-side items §9 lists. They remain the
reference: their worked-example goldens pin the SEC models through the twin identity (T1).

---

## 0. How this plan relates to the two before it

uslib finished the two steps on 2026-11-15 (USLIB-SEC-PLAN.md §6.4, Tests run 33) and uklib
on 2026-11-25 (UKLIB-SEC-PLAN.md §7, *Record — M15*, Tests run 61). This plan **adopts both
by reference**, uklib's where the two differ, since uklib's is uslib's carried forward and
settled again on a second library. Everything they settled binds here, in its final form,
unless this plan says otherwise:

- USLIB-SEC-PLAN.md's findings F1–F8, decisions D1–D13 and the rules R1–R17 of D11, its
  Phase 1 and Phase 2 recipes and templates (§5.1, §6.1, §7.1's *Records*), and the tests
  T1–T6 and C1–C6 with every precision its records made;
- UKLIB-SEC-PLAN.md's decisions U1–U8, its recipe (§4) and tests (§5), and every item its
  records carried to later products, among them:
  - history as opening state, each column with a K14 test whose column departs from what
    the References give (§6.1, *Record — M1*, *Carried*);
  - a pipeline or cohort companion measured at the valuation instant (the same);
  - an anniversary, renewal or review falling at the valuation date is the projection's
    first event, made at today's References, each opening column holding the state before
    it (§6.1, *Record — the anniversary at the valuation date*);
  - a recursive chain's cells hold no `raise` with a formatted message; each refusal on a
    chain lives in a cell of its own that only the error path calls (§6.1, *Record — the
    waiver's incidence base*, *Carried*);
  - the compile template of §6.1, *Record — M2*, *Carried into M3 and after*: one inner
    width for every 2-D cache, a `2**53` bound on every int64 column, a check on both sides
    of every array read, a total written left to right only where at most two kinds can be
    non-zero and a compensated sum held to S by `float.hex` otherwise, M22's form for every
    power an accepted input can overflow, `idx` −1 and past the table compared across the
    engines, measured limits and derived sizes written in comments and held by tests;
  - `SecSpec.c4_also`, every C4 call passing the model's own `also`, and `source_refs` on a
    `derived_refs` row (§7, *Record — M15*);
  - the Python 3.11 guards on every test that holds a total to `sum`'s bits, and the `test`
    job's step that runs them there (the same).

Where those plans name a uslib or uklib artefact, read its jplib counterpart:

| uslib | uklib | jplib |
|---|---|---|
| `<Name>_US_S`, `<Name>_US_SEC` | `<Name>_UK_S`, `<Name>_UK_SEC` | `<Name>_JP_S`, `<Name>_JP_SEC` |
| `tests/us_registry.py` | `tests/uk_registry.py` | `tests/jp_registry.py` |
| `tests/sec_support.py` | `tests/uk_sec_support.py` | `tests/jp_sec_support.py` (J3) |
| `tests/test_sec_support.py` | `tests/test_sec_support_uk.py` | `tests/test_sec_support_jp.py` |
| `tests/test_model_conventions.py` | `tests/test_model_conventions_uk.py` | `tests/test_model_conventions_jp.py` |
| `tests/test_compiled_conventions.py` | `tests/test_compiled_conventions_uk.py` | `tests/test_compiled_conventions_jp.py` |
| `tests/test_cython_toolchain.py` | `tests/test_cython_toolchain_uk.py` | `tests/test_cython_toolchain_jp.py` |
| `tests/test_<product>_us_sec.py` | `tests/test_<product>_uk_sec.py` | `tests/test_<product>_jp_sec.py` |
| `USLIB_SEC_FULL`, `USLIB_REQUIRE_CYTHON`, `USLIB_CYTHON_SHARD`, `USLIB_REQUIRE_DOCUTILS` | `UKLIB_…` | `JPLIB_SEC_FULL`, `JPLIB_REQUIRE_CYTHON`, `JPLIB_CYTHON_SHARD`, `JPLIB_REQUIRE_DOCUTILS` |
| the `cython_us` and `sec_us` jobs | `cython_uk`, `sec_uk` | `cython_jp`, `sec_jp` (J7) |
| `build_sec_cy.py` at uslib's root | at uklib's root | at jplib's root (J4) |

A milestone this plan names bare, M0 to M19, is jplib's (§7). One of the earlier plans' is
always named as that library's, as in "uklib's M2" or "uslib's M14".

**What this plan adds** is what the earlier plans could not know: the shared files jplib
needs (§3), nine per-product notes (§6), the order (§7), and what is new in jplib's products
(§1).

**Why adopt the final form from the start.** As UKLIB-SEC-PLAN.md §0 has it: uslib found its
rules while it built its products and took each later precision back into the products
already landed; uklib built each product to the settled form once. jplib does the same, so
it needs no retrofit milestone, and a precision a jplib product finds binds the jplib
products after it, as uklib's records did.

---

## 1. Findings that shape this plan

*To be written from the nine analyses of §6, each a read of its S model, notes and tests, a
run of every shipped point with every check, and cold depths measured on a model just read.*

---

## 2. Decisions

Each departs from, or adds to, UKLIB-SEC-PLAN.md's decision of the same number, U1–U8, and
through it USLIB-SEC-PLAN.md's of the same subject.

### J1 — Name, place, derivation (U1, unchanged)

`<Name>_JP_SEC` lives in `products/<product>/` beside `<Name>_JP_S`. Its first commit is the
S folder copied without `__pycache__`, with `_name` changed and nothing else. It reads the S
model's assumption CSVs in place, and its own `model_point_table_sec.csv` and any
`*_sec.csv` companion, every row generated (D8). `tools/gen_scaffolding.py` already pairs
`<Name>_S` with `<Name>_SEC` in any library and refuses an SEC folder without its
`model-sec.md`, and its titles are keyed by `(library, slug)` (MERGE.md §10), so the doc
pages need no tool change.

### J2 — Sequence: E then C, product by product (U2, unchanged)

Each product runs its own two steps back to back: the S copy and the enhancement at stage
`"E"` with its test module, `model-sec.md`, `run_sec.py` and generated inputs; the Phase 1
fingerprint frozen alone; then the representation change at stage `"EC"`, `sample_sec.py`,
`spec_sec.py`, the compile tests, the product's `cython_jp` shard and C6. Term goes first,
through both steps, as the template (§7). A product lands each step rebased onto the branch
as it stands, its gate run on the rebased tree (§7).

### J3 — The harness is a copy, under a library-unique name (U3)

`jp_sec_support.py` is uslib's `sec_support.py` as it stands, which is uklib's
`uk_sec_support.py` outside the two libraries' product specs, with uslib's product specs
replaced by jplib's own between the two marker lines, three spellings changed,
`us_registry` → `jp_registry`, `USLIB_` → `JPLIB_` and `_us_sec` → `_jp_sec`, its module
docstring's opening paragraph rewritten, and the prose those spellings make jplib's naming
jplib's jobs and modules. `test_sec_support_jp.py` is uslib's harness tests re-pointed to
`Term_JP_S` where they read a real model, every expectation re-derived by running it.

`tools/check_sec_harness.py` holds jplib's copy to uslib's as it holds uklib's: the same
rules for the shared code and for the product specs, jplib's three spellings read as
uslib's, a uslib spelling left in jplib's code a finding. It reads each copy present beside
uslib's; given two paths it reads those, the second's library known by its file name. It
runs as the step of CI's `test` job it already is.

jplib's own tests read no other library's file (CLAUDE.md): `test_check_sec_harness_jp.py`
holds the tool's jplib spellings on synthetic pairs written to `tmp_path`, as uklib's tests
hold uklib's, and the comparison of the repository's files is CI's step alone.

*Why a copy, and why the check:* UKLIB-SEC-PLAN.md U3's reasons, with a third library: three
modules named `sec_support` would collide in `sys.modules`, and a fix to one copy reaching
neither other would be found by nothing.

### J4 — One set of tools for three libraries (U4)

- `tools/sec_libraries.py` gains the tag `_JP_`, jplib's harness and registry, so
  `gen_sec_points.py` and `gen_sec_fingerprint.py` serve jplib unchanged otherwise.
- `build_sec_cy.py` at jplib's root is uklib's copy byte for byte, which is uslib's, and
  jplib's suite holds its `MODELX_CYTHON` to `requirements-cython.txt`'s pin, as each other
  library's does. A bare product name given to it names a product of jplib.
- `tools/build_sec_cy.py` and `tools/bench_sec_cy.py` keep their lookup. Two of jplib's
  slugs are uslib's, `term_life` and `whole_life` (MERGE.md §10), so from jplib's Term step
  on, a bare `term_life` names products with an SEC model in two libraries and the lookup
  refuses it, naming both, as it is written to; and from its WholeLife step, `whole_life`.
  Their docstrings' examples name `uslib/term_life` from M0, so that they stay true.
- `tools/select_libraries.py` gates jplib's two jobs as it gates uslib's and uklib's: its
  `GATED` gains `jplib`, and the `changes` job's outputs a `jplib` flag.

Each tool's uslib and uklib behaviour is unchanged, and its existing tests and checks still
pass.

### J5 — Registry and conventions (U5)

`jp_registry.py` gains uslib's and uklib's `meta`, `is_sec`, `point_keys` and `projection`
and the same SEC keys: `twin`, `stage`, `param`, `reporting`, `reporting_columns`,
`python_calls` and `engine`, and the count-semantics keys §6 finds a product needs.
`test_model_conventions_jp.py` takes uklib's generalization and its SEC section, with
`CHECK_EXEMPTIONS` and `EXTRA_POINT_ASSERTIONS` keyed by model name and empty until a
product needs one; jplib's module is a copy of uklib's from before uklib's M0 that has
diverged in wording, so the port is by section, keeping jplib's own text where only its
wording differs. `test_compiled_conventions_jp.py` takes uklib's compiled conventions whole.

### J6 — Tests: the settled forms, a core by default (U6, unchanged)

Every product module holds T1–T6 and, at its C step, C1–C6 with the release, stack, refusal
and Reference tests, in the forms the two plans' records settled (§5). Each module runs a
**core** of its splice grid by default and the rest under `sec_full`, which skips unless
`JPLIB_SEC_FULL=1`, from its first commit; a test asserts the core reaches every branch,
opening-state column, kind of valuation month and side of every `min` and `max` the full
grid reaches. The default run of a module is budgeted at five minutes on the shared machine;
a module past it records why, and what a cut would cost.

### J7 — CI: two more jobs, for jplib (U7)

- `test`: every library in one process, now leaving out `test_*_jp_sec.py` beside
  `test_*_us_sec.py` and `test_*_uk_sec.py`; jplib's SEC conventions, registry and harness
  tests stay in it, and the harness check's step holds both copies. Where a jplib module
  holds a total to `sum`'s bits, its guarded tests join the Python 3.11 step, which runs
  them by node id.
- `sec_jp`: a copy of `sec_uk` over jplib's SEC modules, one to a leg, the core on Windows
  and macOS and the full grid on Linux, at Python 3.13, the full-grid legs installing
  docutils and setting `JPLIB_REQUIRE_DOCUTILS=1`. It comes with M1's first module.
- `cython_jp`: a copy of `cython_uk` over jplib's shards, `toolchain` and one per jplib
  model at stage `"EC"`, each leg setting `JPLIB_REQUIRE_CYTHON=1`, `JPLIB_CYTHON_SHARD`
  and, on Linux, `JPLIB_SEC_FULL=1`, and collecting `lifelib/libraries/jplib/tests` alone.
  `test_compiled_conventions_jp.py` holds the job's shard list to jplib's registry.
- Both run where the `changes` job selects jplib, as uklib's run where it selects uklib.

*Why copies:* U7's reasons. A job's legs take one library's variables, and each library's
job tests read the job of its own name.

### J8 — Documentation (U8)

Each product gets `model-sec.md`, with the H1 *In-Force Implementation Notes* and Term's
sections, and at its C step *The compiled model*. jplib's `index.md` gains the SEC
paragraph, a second model in each row of its models tables, and at the close a compiled
speed table in uslib's and uklib's form. The convention table jplib's index carries gains
the SEC column uslib's has. `README.md`'s status and organization lines and `MERGE.md`'s
model-page note name jplib's SEC models beside uslib's and uklib's. Every `run_sec.py`
prints ASCII alone, `JPY` and `USD` rather than currency signs, as every jplib `run.py` does
(MERGE.md §10).

---

## 3. Phase 0 — shared infrastructure (M0)

One milestone, before any model, in commits each reviewable on its own:

0. **S-side items** (§9 item 6), each in a commit of its own and first, so that every SEC
   copy inherits them: *to be listed from §1.*
1. **Tools** (J4): the `_JP_` tag in `tools/sec_libraries.py`; `tools/check_sec_harness.py`
   reading jplib's copy (J3); `tools/select_libraries.py`'s `GATED`; the bare-name examples
   in `tools/build_sec_cy.py` and `tools/bench_sec_cy.py`; `build_sec_cy.py` at jplib's root.
2. **Registry** (J5): `jp_registry.py`'s helpers and SEC keys, no SEC model registered.
3. **Harness** (J3): `jp_sec_support.py`, with an empty `SEC_SPECS`, `test_sec_support_jp.py`,
   and `test_check_sec_harness_jp.py`.
4. **Conventions** (J5): `test_model_conventions_jp.py` generalized, every S model passing
   unchanged and the SEC section inert until M1; `test_compiled_conventions_jp.py`, inert
   until M2; `test_cython_toolchain_jp.py`, which compiles `Term_JP_S` and holds it to
   modelx, so that `cython_jp`'s `toolchain` shard has a test from the start.
5. **Configuration**: jplib's `conftest.py` registers `cython`, `sec_full` and `docutils`,
   its `sec_build` fixture, and the two hooks of uklib's, scoped to jplib's directory and
   reading `JPLIB_*`, with `test_conftest_jp.py`. `.gitignore` already covers every
   library's build output.
6. **CI** (J7): `test`'s third ignore and the harness step's comment; the `changes` job's
   `jplib` output; `cython_jp` with its `toolchain` shard; `sec_jp`, whose module list is
   empty until M1 and so is added with M1's first module.

*Exit:* every S model of the three libraries passes unchanged; uslib's and uklib's suites,
their SEC conventions and harness tests, and `gen_sec_points.py --check` and
`gen_sec_fingerprint.py --check` on all nineteen of their SEC models, are unchanged; the
harness check passes on both copies; doccheck reports zero; the scaffolding writes 0 files;
`test_cython_toolchain_jp.py` passes here under `JPLIB_REQUIRE_CYTHON=1`.

---

## 4. Per product: the recipe

Each product follows UKLIB-SEC-PLAN.md §4 as its records settled it, and through it
USLIB-SEC-PLAN.md's recipes: Phase 1 by §5.1, the 14 items of Term's template and *Precised
at M3*, and the *Carried into Phase 1* list of uslib's M14; Phase 2 by §6.1 and Term's
Phase 2 template; and every item §0 lists. In short:

- **The clocks.** `duration_mth(t) = duration_mth_init() + t`, never a recursion;
  `t_entry() = max(0, -duration_mth_init())`; `is_active(t)` from S's frame from issue,
  named for the event that ends cover; `proj_len()` that frame less `duration_mth_init()`,
  refusing a point outside cover by name.
- **No policy month as `t`** (R1a). Every test of `t` against a contractual event becomes a
  test of `duration_mth(t)` or `policy_year(t)`; every schedule read at a policy month passed
  as `t` becomes a `<cell>_py(y)` cell; acquisition and initial commission are charged on
  `pols_new_biz(t)`, never on `t == 0`.
- **One cell a month** for every chain, its base at `t_entry()` reading the opening state for
  a point in force and the issue values for new business; zeros before issue; a far read as a
  loop in one cell, never a backward recursion (R2).
- **Caps and refusals.** An annual decrement built as a product of factors is capped
  `min(q, 1.0)`, the bound second; `Data` refuses by name a blank, text or infinite value
  wherever a cap, a `min` or a `max` reads it, and a value outside its own range; a value S
  lets leave its range is refused in a cell of its own, naming the References.
- **Valuation-clock inputs** (D7): expense inflation, and any rate or FX path, on `t`;
  schedules, and anything dated by the calendar from the contract's start, on the policy
  clock.
- **History is opening state** (K14): what the contract has already given or fixed — a
  renewal's repriced premium, a benefit already paid toward a limit, a stream in payment, a
  commission paid at issue — is a column or a companion, measured at the valuation instant,
  each with a test whose column departs from what the References give.
- **Compile-neutral writing** (uslib M14's list): no new string, tuple, list, Series or
  `None` return; numbers, bools and int codes for every switch; positional calls; no float
  parameter; `bool(...)` around every comparison that can meet a numpy scalar.

---

## 5. Tests

Each product's `tests/test_<product>_jp_sec.py` holds, in the settled forms
(UKLIB-SEC-PLAN.md §5, which lists them):

- **T1**, in the conventions suite: every new-business twin agrees with S in every cell S
  caches; at stage `"EC"` through `codes` and the spec's `twin_arg_map`.
- **T2**: every S new-business point restated at months that straddle the product's events
  (§6), and S's own in-force rows, reproduce S from the restated month, every result column
  and state cell, to 1e-9 relative; every assumption that ships at zero switched on; variants
  for every branch the shipped points leave unreached, each a change of S's columns.
- **T3**: future new business issued up to the horizon reproduces the S frame shifted.
- **T4**: the count algebra, and the count scaled by 2.5 with every zero-shipped assumption
  on.
- **T5**: each malformed table refused by name, through a projection too; each window rule
  refused just inside both ends and read just outside; the every-state test.
- **T6**: the committed table and companions equal what `gen_sec_points.py` generates.
- The product's own facts, the rules test, the cold-depth bound, the caps and NaN tests, the
  runner's block, K14's history tests, and the committed rows compared with S.
- **C2**: the fingerprint, frozen at J2's step and reproduced to 1e-12 relative.
- At the C step: **C1**, **C3–C5** through the compiled conventions, C4 on the splice grid
  with the model's `also`, the compiled refusals, the 1 MiB stack and the main thread at the
  longest cover, a Reference set late, the compiled runner, and **C6** by `bench_sec_cy.py`,
  recorded in `model-sec.md`.

---

## 6. Per-product notes

*To be written from the nine analyses: each note in UKLIB-SEC-PLAN.md §6's form, what S does
today, what E needs (the opening state, the rebase, the inputs' clocks, counts and caps, the
splice months) and what C needs.*

---

## 7. Order and milestones

*To be fixed once §6 sizes the products.*

**How each step is built.** One agent builds a step; a second reviews it against this plan,
the two earlier plans' rules and the tests, and injects faults to check that the tests catch
them, as uklib's milestones did. Each step's record is appended to its product's note: what
exists now, the departures and precisions, what was measured and the faults injected.

**The gate.** The two earlier plans' gates ended in a dispatched run of the Tests workflow.
This plan's steps run their gates here, on the rebased tree: the product's module by default
and on the full grid, its shard under `JPLIB_REQUIRE_CYTHON=1`, jplib's suite without the SEC
modules, the generators' and fingerprints' checks, the harness check, doccheck and the
scaffolding. A dispatch of the workflow is the owner's to make, and each run made is recorded
where it falls.

---

## 8. Risks

uslib's K1–K9 and uklib's K10–K14 hold here as written. *What jplib changes or adds is to be
written from §1.*

## 9. Decisions to confirm

*To be written with §1 and §6: each with a recommendation, taken as recommended (Status).*
