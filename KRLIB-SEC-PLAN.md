# Plan — `*_KR_SEC`: krlib models that run in force, then compile

**Status:** Draft, 2026-12-20. Written under the owner's instruction to develop krlib's
`_SEC` models by the uslib, uklib and jplib precedent; §9's decisions are taken as
recommended, each one the decision JPLIB-SEC-PLAN.md §9 confirmed for jplib where the two
libraries share it. §1's findings and §6's per-product notes are written from an analysis of
each S model, which this draft does not yet hold. Like the three plans before it, this
document is both the specification and the record: each milestone records what it actually
did, including where the implementation departed from the plan.

Every number in it was measured in this repository, under modelx 0.33.0, pandas 3.0.5,
numpy 2.5.3 and modelx-cython 0.1.0 with gcc 13.3 on Python 3.13, or is quoted from one of
the three earlier plans, and each is given with the experiment that produced it.

**Goal.** For each of the ten krlib products, add a model `<Name>_KR_SEC`, derived from its
`<Name>_KR_S`, with the two enhancements USLIB-SEC-PLAN.md made to uslib's twelve,
UKLIB-SEC-PLAN.md to uklib's seven and JPLIB-SEC-PLAN.md to jplib's nine, done in sequence:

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

## 0. How this plan relates to the three before it

uslib finished the two steps on 2026-11-15 (USLIB-SEC-PLAN.md §6.4, Tests run 33), uklib on
2026-11-25 (UKLIB-SEC-PLAN.md §7, *Record — M15*, Tests run 61) and jplib on 2026-12-16
(JPLIB-SEC-PLAN.md §7, *Record — M19*, the Tests workflow's 159 jobs). This plan **adopts
all three by reference**, jplib's where they differ, since jplib's is uklib's carried
forward and settled again on a third library, and uklib's uslib's on a second. Everything
they settled binds here, in its final form, unless this plan says otherwise:

- USLIB-SEC-PLAN.md's findings F1–F8, decisions D1–D13 and the rules R1–R17 of D11, its
  Phase 1 and Phase 2 recipes and templates, and the tests T1–T6 and C1–C6 with every
  precision its records made;
- UKLIB-SEC-PLAN.md's decisions U1–U8, its recipe (§4) and tests (§5), and every item its
  records carried to later products;
- JPLIB-SEC-PLAN.md's decisions J1–J8, its recipe (§4) **with every rule its reviews
  settled**, from *Settled by Term's E step* to *Decided at the review of the Close's second
  part*, and its tests (§5). Those rules are this plan's recipe as they stand: each was
  found by a fault a test missed, and a krlib product meets each from its first commit.

Where those plans name a uslib, uklib or jplib artefact, read its krlib counterpart:

| uslib | uklib | jplib | krlib |
|---|---|---|---|
| `<Name>_US_S`, `<Name>_US_SEC` | `<Name>_UK_S`, `<Name>_UK_SEC` | `<Name>_JP_S`, `<Name>_JP_SEC` | `<Name>_KR_S`, `<Name>_KR_SEC` |
| `tests/us_registry.py` | `tests/uk_registry.py` | `tests/jp_registry.py` | `tests/kr_registry.py` |
| `tests/sec_support.py` | `tests/uk_sec_support.py` | `tests/jp_sec_support.py` | `tests/kr_sec_support.py` (KR3) |
| `tests/test_sec_support.py` | `tests/test_sec_support_uk.py` | `tests/test_sec_support_jp.py` | `tests/test_sec_support_kr.py` |
| `tests/test_model_conventions.py` | `tests/test_model_conventions_uk.py` | `tests/test_model_conventions_jp.py` | `tests/test_model_conventions_kr.py` |
| `tests/test_compiled_conventions.py` | `tests/test_compiled_conventions_uk.py` | `tests/test_compiled_conventions_jp.py` | `tests/test_compiled_conventions_kr.py` |
| `tests/test_cython_toolchain.py` | `tests/test_cython_toolchain_uk.py` | `tests/test_cython_toolchain_jp.py` | `tests/test_cython_toolchain_kr.py` |
| `tests/test_mortality_caps.py` | `tests/test_mortality_caps_uk.py` | `tests/test_mortality_caps_jp.py` | `tests/test_mortality_caps_kr.py` |
| `tests/test_<product>_us_sec.py` | `tests/test_<product>_uk_sec.py` | `tests/test_<product>_jp_sec.py` | `tests/test_<product>_kr_sec.py` |
| `USLIB_SEC_FULL`, `USLIB_REQUIRE_CYTHON`, `USLIB_CYTHON_SHARD`, `USLIB_REQUIRE_DOCUTILS` | `UKLIB_…` | `JPLIB_…` | `KRLIB_SEC_FULL`, `KRLIB_REQUIRE_CYTHON`, `KRLIB_CYTHON_SHARD`, `KRLIB_REQUIRE_DOCUTILS` |
| the `cython_us` and `sec_us` jobs | `cython_uk`, `sec_uk` | `cython_jp`, `sec_jp` | `cython_kr`, `sec_kr` (KR7) |
| `build_sec_cy.py` at uslib's root | at uklib's root | at jplib's root | at krlib's root (KR4) |

A milestone this plan names bare, M0 to M21, is krlib's (§7). One of an earlier plan's is
always named as that library's, as in "jplib's M2" or "uklib's M15".

**What this plan adds** is what the earlier plans could not know: the shared files krlib
needs (§3), ten per-product notes (§6), the order (§7), and what is new in krlib's products
(§1).

**Why adopt the final form from the start.** As JPLIB-SEC-PLAN.md §0 has it, after
UKLIB-SEC-PLAN.md §0: uslib found its rules while it built its products and took each later
precision back into the products already landed; uklib and jplib each built every product
to the settled form once. krlib does the same, so it needs no retrofit milestone, and a
precision a krlib product finds binds the krlib products after it, as jplib's records did.

---

## 1. Findings that shape this plan

*Written from the ten analyses (§6), which this draft does not yet hold.*

---

## 2. Decisions

Each departs from, or adds to, JPLIB-SEC-PLAN.md's decision of the same number, J1–J8, and
through it UKLIB-SEC-PLAN.md's U1–U8 and USLIB-SEC-PLAN.md's decision of the same subject.
They are numbered KR1–KR8, so that none reads as one of the risks, which keep the earlier
plans' K-numbering (§8).

### KR1 — Name, place, derivation (J1, unchanged)

`<Name>_KR_SEC` lives in `products/<product>/` beside `<Name>_KR_S`. Its first commit is the
S folder copied without `__pycache__`, with `_name` changed and nothing else. It reads the S
model's assumption CSVs in place, and its own `model_point_table_sec.csv` and any
`*_sec.csv` companion, every row generated (D8). `tools/gen_scaffolding.py` pairs
`<Name>_S` with `<Name>_SEC` in any library and refuses an SEC folder without its
`model-sec.md`, and its titles are keyed by `(library, slug)` (MERGE.md §10), so the doc
pages need no tool change.

### KR2 — Sequence: E then C, product by product (J2, unchanged)

Each product runs its own two steps back to back: the S copy and the enhancement at stage
`"E"` with its test module, `model-sec.md`, `run_sec.py` and generated inputs; the Phase 1
fingerprint frozen alone; then the representation change at stage `"EC"`, `sample_sec.py`,
`spec_sec.py`, the compile tests, the product's `cython_kr` shard and C6. Term goes first,
through both steps, as the template (§7). A product lands each step rebased onto the branch
as it stands, its gate run on the rebased tree (§7).

### KR3 — The harness is a fourth copy, under a library-unique name (J3)

`kr_sec_support.py` is uslib's `sec_support.py` as it stands, which is jplib's
`jp_sec_support.py` outside the two libraries' product specs, with jplib's product specs
replaced by krlib's own between the two marker lines, three spellings changed,
`us_registry` → `kr_registry`, `USLIB_` → `KRLIB_` and `_us_sec` → `_kr_sec`, its module
docstring's opening paragraph rewritten, and the prose those spellings make krlib's naming
krlib's jobs and modules. `test_sec_support_kr.py` is jplib's harness tests re-pointed to
`Term_KR_S` where they read a real model, every expectation re-derived by running it.

`tools/check_sec_harness.py` holds krlib's copy to uslib's as it holds uklib's and jplib's:
a fourth entry of `COPIES`, the same rules for the shared code and for the product specs,
krlib's three spellings read as uslib's, a uslib spelling or another copy's left in krlib's
code a finding. It runs as the step of CI's `test` job it already is.

krlib's own tests read no other library's file (CLAUDE.md): `test_check_sec_harness_kr.py`
holds the tool's krlib spellings on synthetic pairs written to `tmp_path`, as jplib's tests
hold jplib's, and the comparison of the repository's files is CI's step alone.

*Why a copy, and why the check:* J3's reasons, with a fourth library: four modules named
`sec_support` would collide in `sys.modules`, and a fix to one copy reaching no other would be
found by nothing.

### KR4 — One set of tools for four libraries (J4)

- `tools/sec_libraries.py` gains the tag `_KR_`, krlib's harness and registry, so
  `gen_sec_points.py` and `gen_sec_fingerprint.py` serve krlib unchanged otherwise.
- `build_sec_cy.py` at krlib's root is jplib's copy byte for byte, which is uklib's and
  uslib's. A bare product name given to it names a product of krlib. Its docstring, shared
  by the four copies, names the four libraries, changed in all four at once; nothing holds
  the copies to each other (JPLIB-SEC-PLAN.md J4, decision 3 of its M0), and a change to
  one copy goes to all four.
- `tools/build_sec_cy.py` and `tools/bench_sec_cy.py` keep their lookup. Five of krlib's
  slugs are another SEC library's: `term_life` (uslib's and jplib's), `whole_life` (uslib's
  and jplib's), `cancer` (jplib's), `immediate_annuity` (uslib's) and `variable_annuity`
  (uslib's). So from each such krlib product's E step, its bare name names products with an
  SEC model in two or three libraries and the lookup refuses it, naming each, as it is
  written to. Their docstrings say so, and every page that times or builds one of those
  products through these two tools by its bare name names its library from M0, so that it
  stays true: uslib's SPIA and VA pages, `uslib/immediate_annuity` and
  `uslib/variable_annuity`. jplib's Cancer page names `jplib/cancer` already, and a
  library-root `build_sec_cy.py` resolves a bare name in its own library alone.
- `tools/select_libraries.py` gates krlib's two jobs as it gates the other three
  libraries': its `GATED` gains `krlib`, and the `changes` job's outputs a `krlib` flag.

Each tool's uslib, uklib and jplib behaviour is unchanged, and its existing tests and checks
still pass.

### KR5 — Registry and conventions (J5), and the generated inputs' provenance

`kr_registry.py` gains jplib's `meta`, `is_sec`, `point_keys` and `projection` and the same
SEC keys: `twin`, `stage`, `param`, `reporting`, `reporting_columns`, `python_calls` and
`engine`, and the count-semantics keys §6 finds a product needs (`closing_pols_if` among
them). `test_model_conventions_kr.py` takes jplib's generalization and its SEC section, with
`CHECK_EXEMPTIONS` and `EXTRA_POINT_ASSERTIONS` keyed by model name and empty until a
product needs one. krlib's module was written with the library, before any SEC model
existed, and has diverged from jplib's; it holds four rulings of its own besides: `check_net_cf()` required of every
model, a `provenance` column on every assumption CSV, each provenance cell beginning with a
citation tag, and the age basis registered and named in the `Projection` docstring. So the
port is by section, keeping krlib's own text and its four rulings, each applied to an SEC
model as to its twin. `test_compiled_conventions_kr.py` takes jplib's compiled conventions
whole.

**The generated inputs and krlib's provenance rulings.** krlib exempts one file from the
two provenance tests, `model_point_table.csv`, because a model point is configuration, one
policy's own terms, and not an assumption. The SEC model point table is the same thing,
generated from it (D8), and so is a companion holding each in-force point's opening state,
a pool, a pipeline or a cohort vector: each row is one point's state, keyed by its
`point_id`. So the exemption reads: `model_point_table.csv`, `model_point_table_sec.csv`,
and a generated `*_sec.csv` whose first column is `point_id`. A companion that copies an
assumption table re-based to each row, a rate or return path keyed by a scenario, is an
assumption, and its builder carries the S table's `provenance` cell onto each row it copies,
so that it passes both tests as the table it copies does.

### KR6 — Tests: the settled forms, a core by default (J6, unchanged)

Every product module holds T1–T6 and, at its C step, C1–C6 with the release, stack, refusal
and Reference tests, in the forms the three plans' records settled (§5). Each module runs a
**core** of its splice grid by default and the rest under `sec_full`, which skips unless
`KRLIB_SEC_FULL=1`, from its first commit; a test asserts the core reaches every branch,
opening-state column, kind of valuation month and side of every `min` and `max` the full
grid reaches. The default run of a module is budgeted at five minutes on the shared machine
and 4.5 GiB of peak memory (JPLIB-SEC-PLAN.md §4, *Decided at the review of M13*); a module
past either records why, and what a cut would cost, read against the machine's hour
(*Decided at the review of the Close's second part*).

### KR7 — CI: two more jobs, for krlib (J7)

- `test`: every library in one process, now leaving out `test_*_kr_sec.py` beside
  `test_*_us_sec.py`, `test_*_uk_sec.py` and `test_*_jp_sec.py`; krlib's SEC conventions,
  registry and harness tests stay in it, and the harness check's step holds the three
  copies. Where a krlib module holds a total to `sum`'s bits, its guarded tests join the
  Python 3.11 step, which runs them by node id. jplib's job test held every node id of that
  step to uklib's or jplib's guarded tests; from M0 it holds those under jplib's tests alone,
  as uklib's has held those under uklib's alone since jplib's M0, and krlib's holds those
  under krlib's.
- `sec_kr`: a copy of `sec_jp` over krlib's SEC modules, one to a leg, the core on Windows
  and macOS and the full grid on Linux, at Python 3.13, the full-grid legs installing
  docutils and setting `KRLIB_REQUIRE_DOCUTILS=1`. It comes with M1's first module.
- `cython_kr`: a copy of `cython_jp` over krlib's shards, `toolchain` and one per krlib
  model at stage `"EC"`, each leg setting `KRLIB_REQUIRE_CYTHON=1`, `KRLIB_CYTHON_SHARD`
  and, on Linux, `KRLIB_SEC_FULL=1`, and collecting `lifelib/libraries/krlib/tests` alone.
  `test_compiled_conventions_kr.py` holds the job's shard list to krlib's registry.
- Both run where the `changes` job selects krlib, as jplib's run where it selects jplib.

*Why copies:* J7's reasons. A job's legs take one library's variables, and each library's
job tests read the job of its own name.

### KR8 — Documentation (J8)

Each product gets `model-sec.md`, with the *In-Force Implementation Notes* and Term's
sections, and at its C step *The compiled model*. krlib's `index.md` gains the SEC
paragraph, a second model in each row of its models tables, `build_sec_cy.py` in its
contents, and at the close a compiled speed table in the earlier libraries' form.
`README.md`'s status and organization lines and `MERGE.md`'s model-page note name krlib's
SEC models beside the other three libraries'. Every `run_sec.py` prints ASCII alone, `KRW`
rather than the won sign and Korean romanized or glossed, as every krlib `run.py` does
(MERGE.md §10).

---

## 3. Phase 0 — shared infrastructure (M0)

One milestone, before any model, in commits each reviewable on its own. Items 1 to 6 need
no product analysis and are built first; item 0 is built from §6's notes, before any SEC
model, so that every SEC copy inherits it.

0. **S-side items** (§9 item 5), each in a commit of its own:
   - every krlib S model's caps on a mortality, morbidity, incidence or lapse rate put their
     bound second, `min(q, 1.0)`, and so do the other bound-first caps of the same form §6
     names, each change shown by a sweep of every cached value on every shipped point, bit
     for bit; `tests/test_mortality_caps_kr.py`, jplib's test on krlib's models;
   - the product modules' CSV-set tests in uslib's subset form, and a test that writes a
     table beside its model writing it into a temporary copy instead;
   - each S model point table's count, `pols_if_init`, 1.0 on every point, read by the
     model's `pols_if_init()` cell, every number bit for bit (§9 item 14): seven of the ten
     tables gain the column, `CI_KR_S`, `Immediate_KR_S` and `VA_KR_S` carrying it already;
   - any company or product name §6 finds in an input file, renamed by design (CLAUDE.md).
1. **Tools** (KR4): the `_KR_` tag in `tools/sec_libraries.py`; `tools/check_sec_harness.py`
   reading krlib's copy (KR3); `tools/select_libraries.py`'s `GATED`; the bare-name text in
   `tools/build_sec_cy.py` and `tools/bench_sec_cy.py`, and the bare names on other
   libraries' pages qualified; `build_sec_cy.py` at krlib's root, and the four copies'
   shared docstring.
2. **Registry** (KR5): `kr_registry.py`'s helpers and SEC keys, no SEC model registered.
3. **Harness** (KR3): `kr_sec_support.py`, with an empty `SEC_SPECS`,
   `test_sec_support_kr.py`, and `test_check_sec_harness_kr.py`.
4. **Conventions** (KR5): `test_model_conventions_kr.py` generalized, every S model passing
   unchanged, the SEC section inert until M1 and the provenance exemption of the generated
   inputs in place; `test_compiled_conventions_kr.py`, inert until M2;
   `test_cython_toolchain_kr.py`, which compiles `Term_KR_S` and holds it to modelx, so that
   `cython_kr`'s `toolchain` shard has a test from the start.
5. **Configuration**: krlib's `conftest.py` registers `cython`, `sec_full` and `docutils`,
   its `sec_build` fixture, and the two hooks of jplib's, scoped to krlib's directory and
   reading `KRLIB_*`, with `test_conftest_kr.py`. `.gitignore` already covers every
   library's build output.
6. **CI** (KR7): `test`'s fourth ignore and the harness step's comment; the `changes` job's
   `krlib` output; `cython_kr` with its `toolchain` shard; `sec_kr`, whose module list is
   empty until M1 and so is added with M1's first module; jplib's 3.11-step test narrowed to
   jplib's node ids.

*Exit:* every S model of the six libraries passes unchanged; uslib's, uklib's and jplib's
suites, their SEC conventions and harness tests, and `gen_sec_points.py --check` and
`gen_sec_fingerprint.py --check` on all twenty-eight of their SEC models, are unchanged; the
harness check passes on the three copies; doccheck reports zero; the scaffolding writes 0
files; `test_cython_toolchain_kr.py` passes here under `KRLIB_REQUIRE_CYTHON=1`.

---

## 4. Per product: the recipe

Each product follows JPLIB-SEC-PLAN.md §4 as its records settled it, and through it
UKLIB-SEC-PLAN.md §4 and USLIB-SEC-PLAN.md's recipes, **every rule of jplib's §4 included**:
*Settled by Term's E step* and *Settled by Term's C step*; *Settled by Medical's E step*,
*by WholeLife's E step* and *by IncomeTerm's C step*; and each *Decided at the review of …*,
from M10, M4 and Term's pool to the Close's second part. Those rules are not restated here.
What krlib adds to them is recorded as its steps find it, under *Settled by …* and *Decided
at the review of …* headings of this section, which bind every later krlib step as jplib's
bound its own.

---

## 5. Tests

Each product's `tests/test_<product>_kr_sec.py` holds, in the settled forms
(JPLIB-SEC-PLAN.md §5, which lists them), T1–T6, the product's own facts, the rules test,
the cold-depth bound, the caps and NaN tests, the runner's block, K14's history tests, the
committed rows compared with S, and C2's fingerprint; and at the C step C1, C3–C5 through the
compiled conventions, C4 on the splice grid with the model's `also`, the compiled refusals,
the 1 MiB stack and the main thread at the longest cover, a Reference set late, the compiled
runner, and C6 by `bench_sec_cy.py`, recorded in `model-sec.md`. krlib's conventions add one
assertion of their own to every SEC model: the four krlib rulings of KR5, each as the twin
meets it.

---

## 6. Per-product notes

*Written from the ten analyses, which this draft does not yet hold.*

---

## 7. Order and milestones

**The template first.** Term goes through both of its steps before any other product starts
(M1, M2), as jplib's did.

**Then three streams,** one product at a time in each, each product E then C (KR2); the
streams and their order are set from §6's sizes.

**Landing** is jplib's (§7 there). A product adds what it needs to the shared files
(`kr_sec_support.py`, `kr_registry.py`, `conftest.py`, the two conventions suites, krlib's
`index.md`, the workflow) where it belongs, and reformats nothing already there. Each step is
built in a worktree of its own, rebased onto the branch as it stands, and its gate run on the
rebased tree before it lands.

**How each step is built.** One agent builds a step; a second reviews it against this plan,
the three earlier plans' rules and the tests, and injects faults to check that the tests
catch them, as jplib's milestones did. Each step's record is appended to its product's note:
what exists now, the departures and precisions, what was measured and the faults injected.

**The gate.** Each step runs its gate here, on the rebased tree: the product's module by
default and on the full grid, its shard under `KRLIB_REQUIRE_CYTHON=1`, krlib's suite without
the SEC modules, the generators' and fingerprints' checks, the harness check, doccheck and
the scaffolding. A dispatch of the Tests workflow is the owner's to make, and each run made
is recorded where it falls.

---

## 8. Risks

uslib's K1–K9, uklib's K10–K14 and jplib's K15–K18 hold here as written: K1 (modelx-cython
0.1.0, pinned), K2 (memory), K3 (knife edges), K4 (future new business), K5 (wide
interfaces), K6 (CI time), K7 (tests that need modelx), K8 (packaging), K10 (harnesses
drift, now four), K11 (cohorts in C), K12 (a chain on the stack), K13 (bound-first caps),
K14 (history the splice cannot see), K15 (frames to the terminal age on the stack), K16 (the
splice's cost), K17 (the basis per point) and K18 (harness changes reach every copy, now
four). What krlib adds:

- **K19 — A parallel frlib branch.** `claude/frlib-sec-models-3b4948` holds frlib's M0, built
  on 2026-12-03 from a `main` before jplib's merge, and is not merged. It changes the shared
  tools M0 changes here (`sec_libraries.py`, `check_sec_harness.py`, `select_libraries.py`,
  the build tools and their copies). Whichever lands second merges the other's entries into
  each, a copy's line beside a copy's line; neither plan's decisions conflict.
- **K20 — The provenance rulings meet generated files** (KR5). krlib is the first SEC
  library whose conventions require a cited `provenance` cell in every CSV beside a model.
  The exemption is stated by what a file is, the model points or one point's state, so that
  a generated assumption path is held to the rulings as the table it copies is.

## 9. Decisions to confirm

Each has a recommendation, and each is taken as recommended (Status). Items 1 to 8 are
jplib's §9 items of the same number for a fourth library.

1. **Sequence (KR2).** Each product E then C, back to back, after Term's two steps as the
   template, in the three streams of §7. *Recommended.*
2. **The harness (KR3).** A fourth copy, `kr_sec_support.py`, held to uslib's by
   `tools/check_sec_harness.py` in CI; krlib's tests read no other library's harness.
   *Recommended.*
3. **Future new business (D4).** On all ten, with a horizon of 120 months. *Recommended.*
4. **The clocks of inputs (D7).** Expense inflation moves to the valuation clock on all ten;
   any rate, return or scenario path moves from S's policy clock to the valuation clock, each
   restated and future row reading its own re-based copy as FIA's do, the twins unchanged;
   every schedule, table and basis fixed at issue stays on the policy clock. *Recommended.*
5. **S-side items in M0**, each in a commit of its own: the caps bound second, bit for bit,
   with `test_mortality_caps_kr.py`; the product modules' CSV-set tests in subset form; any
   name in an input renamed; and S's count as a column (item 14). A blank flag is refused in
   each SEC model's `Data`, S left as it is. *Recommended.*
6. **Test depth (KR6).** The settled forms from each product's first commit, a core by
   default and the full grid under `KRLIB_SEC_FULL=1`. *Recommended.*
7. **S's other defects** are refused in the SEC models only, where they are states S should
   never reach. *Recommended.*
8. **The defects that move numbers** are kept in both models, so that T1 and T2 hold without
   exemptions, and each is recorded in its `model-sec.md`'s departures table; fixing an S
   model moves its technical notes' goldens and is the owner's decision. *Recommended.*
9. **The generated inputs' provenance** (KR5, K20). The SEC table and each companion of one
   point's state are exempt from krlib's two provenance tests as `model_point_table.csv` is;
   a companion copying an assumption table carries its provenance. *Recommended.*
10. **History as opening state** (K14), wherever a note finds it. *Recommended.*
11. **The basis fixed at issue is the point's** (K17), wherever a note finds one held model-
    wide. *Recommended.*
12. **A module that ships off keeps its state**, where S tracks and publishes it whatever a
    switch says. *Recommended.*
13. **A stock in payment is a count beside `policy_count`**, not a ratio to it.
    *Recommended.*
14. **S's count is a model-point column** (M0). Seven krlib S tables gain `pols_if_init`, 1.0
    on every point, read by the `pols_if_init()` cell each already has, every number bit for
    bit; `Cancer_KR_S`'s cell takes the voided share off it as it does now. The four copies
    of the harness stay as they are. *Recommended.*
