# Plan — `*_JP_SEC`: jplib models that run in force, then compile

**Status:** Paused 2026-12-01 at the owner's instruction; the three steps it stopped inside
were each resumed at the owner's instruction and are done, M10 the same day and M4 and
Term's pool step on 2026-12-02 (§7, *Paused*). Done: M0, 2026-11-30 (§3, *Record — M0* and
*Record — M0 item 0*); M1 and M2, Term's E and C steps, 2026-11-30 (§6.1, *Record — M1* and
*Record — M2*); M15, M9 and M3, the E steps of IncomeTerm, Medical and WholeLife, and M16
and M10, the C steps of IncomeTerm and Medical, 2026-12-01 (§6.2, *Record — M15* and
*Record — M16*; §6.6, *Record — M9* and *Record — M10*; §6.3, *Record — M3*); M4,
WholeLife's C step, and Term's pool step, 2026-12-02 (§6.3, *Record — M4*; §6.1, *Record —
Term's pool*); M5 and M11, the E steps of Endowment and Cancer, 2026-12-06 and 2026-12-07
(§6.4, *Record — M5*; §6.7, *Record — M11*); M6, Endowment's C step, 2026-12-07 (§6.4,
*Record — M6*); M7 and M12, FXWholeLife's E step and Cancer's C step, 2026-12-08 (§6.5,
*Record — M7*; §6.7, *Record — M12*); M8, FXWholeLife's C step, 2026-12-10 (§6.5,
*Record — M8*). Not started: M13, M14, M17 to M19.
Written and accepted 2026-11-30 under the owner's instruction to develop jplib's `_SEC`
models by the uslib and uklib precedent; §9's decisions are taken as recommended, each one
the decision UKLIB-SEC-PLAN.md §9 confirmed for uklib where the two libraries share it.
Like USLIB-SEC-PLAN.md and UKLIB-SEC-PLAN.md, this document is both the specification and
the record: each milestone records what it actually did, including where the
implementation departed from the plan.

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

Each product note in §6 comes from a read of its S model, notes and tests; a run of every
shipped point with every check; cold depths by modelx's stack trace on a model just read; and
a scratch prototype of the E model, S read and rewritten in memory on the valuation clock,
whose restated rows were compared with S from the restated month. The prototypes were not
kept; the measurements are quoted where they are used, and each note ends with its own.

**H1 — No jplib S model runs in force.** All nine project new business from issue on the policy
clock: no `duration_inforce`, no `proj_start()`, and no `*_init` column but the count issued,
`pols_if_init`, 1.0 on every point (a column since M0 item 0, §9 item 14; the literal 1 before).
So E adds running in force to every product, as uklib's E did to CI, WOL, ULB and PA, and every
S point's twin is new business at `t = 0`. No S row is in force, so none is an in-force twin,
and T2's restated rows are the only check of an opening state.

**H2 — Every product carries state or history that S recomputes from issue.** Each prototype
reproduced S from the restated month once it carried the columns its note lists, and each
state dropped still passed every S check:

| Product | Opening state beyond `policy_count` and `duration_mth` | Companion | Prototype |
|---|---|---|---|
| Term | the premium of the 保険期間 under way (K14), the waived share, the cohort's share | the 復活 pool by vintage, 36 lags | 338 rows to 9.9e-15 |
| IncomeTerm | the streams ending at expiry, the waived share, the cohort's share | streams by month past expiry, ≤ 59; reinstatement pipeline, 6 lags | 652 rows, exact but for 4e-13 |
| WholeLife | the loan at the year's opening and now, the paid-up additions | 自動振替貸付 cohorts by entry anniversary, ≤ 99 | 131 rows to 4.7e-13 |
| Endowment | the waived strand's count, the loan, the year's APL advance | — | 190 rows to 1.4e-13 |
| FXWholeLife | the account value, its 予定利率 benchmark, the uplift's memory, the APL strand and loan, the yen premium at issue | the FX path re-based per row, an input | 49 cuts |
| Medical | the days used toward each limit, the advance and lump sums paid, the waiver, the lapse ratio, the cohort's share | — | 216 rows, bit for bit |
| Cancer | the healthy and open counts, the 上皮内 allowance, treatment months, the advance paid, the lapse ratio, the cohort's share, the 定期 premium factor | locked lives by lag since the last trigger, ≤ 23 | 714 rows to 1.6e-12 |
| LTC | the active count, three care ledgers, the lapse ratio, the cohort's share | annuities in payment by months since the 支払基準日, ≤ 108 | 161 rows to 2.6e-13 |
| Annuity | survival, the reserve at the anniversary, the APL, loan and dividend balances, the annuity amount, the survival to payout, the locked rates | — | — |

The shapes uklib met recur — a vector whose length a Reference decides (Term's pool, Cancer's
pipeline), one whose length the point decides (WholeLife's cohorts, LTC's annuities,
IncomeTerm's streams), a second count strand (Endowment's waived policies, FXWholeLife's APL
strand) — and so does history a splice cannot see (Term's premium of the term under way,
Medical's limits used, which no shipped point reaches).

**H3 — A basis fixed at issue is held model-wide.** WholeLife's surrender-value basis (`i_cv`,
`acq_dedn_rate`, `i_std`, the table), Endowment's (`i_cv`, `alpha`, `i_std`) and Annuity's
(`i_d`, `i_p` and the loan rate, from one pricing table) are References or one table row, the
same for every point. A real block holds contracts of several vintages: one straddling the
2025 予定利率 revision cannot be projected on one Reference. Projected at the shipped 1.00 %, an
Annuity contract of another published cohort is off by 4.6 to 13.8 % in its fund and its
annuity. D6 already names the case: "a quantity fixed at issue and not re-derivable from static
data (a payout amount, a locked rate, a solved premium …) is a column too" (§9 item 11).

**H4 — Chains several cells a month, on frames to the end of the table.** S's count chains run
two to four cells a month (Term four; IncomeTerm, Medical and Endowment's two strands three;
WholeLife two), and FXWholeLife's account value five, with a backward recursion
(`av0_pro_pp`) adding a sixth. Six products run to the table's terminal age, 1,152 to 1,188
months from the youngest issue. Cold `net_cf` depths in S reach 6,907 (FXWholeLife), 3,568
(Medical) and 2,885 (Term). D5's one cell a month and MYGA's inline month bring each prototype
to its frame plus an overhead of about 9: Term 729, Cancer 1,197, LTC 957 at their longest
covers. At C, uklib's WOL and WP chains at 1,236 months needed 292 KiB of stack and were blocked
by policy year (UKLIB-SEC-PLAN.md §6.4 and §6.5, *Records* M6 and M14); every jplib product
framed to the terminal age meets the same question (K15).

**H5 — Every jplib S model caps bound first and reads its flags with `bool()`.** `min(1.0, q)`
reads a NaN rate as certain death, the form uslib's §8.2 item 4 and uklib's M0 moved their S
models off, and Medical's cap binds at the terminal age on every 終身 point. `bool(NaN)` is
True, so a blank flag switches a module on, every check passing: a blank `wop` turns Term's
waiver on, a blank `low_cv` moves FXWholeLife's total `net_cf` by 19 %, a blank `commutation`
commutes every IncomeTerm claim; and one text value in a flag column makes the column text, in
which `bool("0")` is True on every point.

**H6 — The tests assume S alone, and two of jplib's slugs are uslib's.** The conventions assert
the `_S` suffix and the `point_id` parameter, and that every CSV beside a model is read by
that model, which every SEC table breaks; six of the nine product modules pin the exact set of
CSVs beside their model, and Term's writes a temporary table there. `term_life` and
`whole_life` are uslib's slugs too, so the repository tools' bare names go ambiguous (J4).

**H7 — One product's inputs name a source's options.** Endowment's
`benefit_schedule_table.csv` names [S10]'s plan options `S型` and `J型` in `provenance`, and the
keys `S_0_1` and `J` derived from them stand in both of its CSVs; four S tests assert them. The
other eight products' CSVs name no company or product (a case-insensitive search of every
publisher, product and document code each `sources.md` cites, 62 to 99 terms a product).

**H8 — The suites.** jplib's S suite ran 898 passed and 9 skipped in 237 s here (2026-11-30).
Splicing is dearer than in uklib: Medical's 174-row splice took 522 s, so a default core must
be about a third of its full grid to meet J6's five minutes.

**H9 — S's own defects, met on the way.** Each is listed in its note. As uklib's G9 were, they
are refused in the SEC model's `Data` or `proj_len()` where they are states S should never
reach, and S is left as it is (§9 item 7):
- `Data` validates almost nothing in any of the nine, and no model enforces its product's
  bounds on ages and terms.
- Some checks have no caller (`currency()` in FXWholeLife, `tax_rider()` in Annuity,
  `prem_period_type()` in LTC); FXWholeLife's, Endowment's and WholeLife's ledger checks scale
  their tolerance by the sum assured, not the count, and fail at 10⁸ policies, WholeLife's
  only from about 10⁹, where its count checks fail at 10⁸ (*Record — M3*).
- A terminal rate of 1 converts to a monthly 1, so the last 11 rows of every frame to the
  terminal age hold nobody.

Five defects move numbers that S's goldens or twins pin, and are kept in both models and
recorded (§9 item 8): Annuity's life form pays the deferral death benefit on deaths after the
guarantee (¥3.11m on point 4 against ¥3.50m of annuity); LTC's terminating annuity cohort
leaves twice; WholeLife nets a policy loan only from the anniversary after it is drawn;
Endowment's loan is netted off neither maturity nor a staged benefit; and FXWholeLife's APL
strand borrows on past its surrender value.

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
  library's does. A bare product name given to it names a product of jplib. Its docstring,
  shared by the three copies, names the three libraries, changed in all three at once.
  Nothing holds the copies to each other: `4d6ed98` removed the one test that did, and a
  tool the `test` job runs, which CLAUDE.md asks for where copies must stay in step, is the
  owner's to add.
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
  them by node id. uklib's job test held every node id of that step to uklib's guarded
  tests; from M0 it holds those under uklib's tests alone, as jplib's does.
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

0. **S-side items** (§9 item 5), each in a commit of its own, before any SEC model, so that
   every SEC copy inherits them:
   - every jplib S model's caps on a mortality, morbidity or incidence rate put their bound
     second, `min(q, 1.0)`, and so do the other bound-first caps of the same form the notes
     name (Term's renewal decline among them), each change shown by a sweep of every cached
     value on every shipped point, bit for bit; `tests/test_mortality_caps_jp.py`, uklib's
     test on jplib's models;
   - the product modules' CSV-set tests in uslib's subset form, and a test that writes a table
     beside its model writing it into a temporary copy instead (H6);
   - Endowment's option-name keys and `provenance` renamed by design, as uklib's M0 renamed
     WP's `SF_prufund` (H7, §9 item 9);
   - each S model point table's count, `pols_if_init`, 1.0 on every point, read by the
     model's `pols_if_init()` cell, a cell five of the nine gain, bit for bit (§9 item 14).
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

### Record — M0, done 2026-11-30

Built as §3 lists it, items 1 to 6, in thirteen commits: twelve after the plan's draft,
`b263b33` to `12aaea1`, and one after its findings (`5685fe6`), `9cedf6e`. Item 0, the
S-side items, was left for the product analyses, as the brief had it; another agent builds
it in a worktree of its own (decision 4). One agent built items 1 to 6 directly in the
checkout, on `claude/sharp-galileo-4xqc1l`, and injected faults into its own work: 63 in
all, every one now failing the test meant to catch it.

A second agent then reviewed the thirteen commits. It found no defect in the numbers, and
eight findings: five gaps in what the tests hold, two in prose and one in this record. Of
its 28 faults, 10 passed every test: B2, which decision 3 accepts, and nine more. The
orchestrator decided the four items the build had left open (`d64f244`). Five commits more,
`f190889` to `963ffda`, close the findings and carry out decisions 2 and 3, and the nine now
fail, as does W5, which only the uklib test decision 2 narrows had caught (*Review and
rework*).

| Item | Commits |
|---|---|
| 1, tools | `b263b33`, `907eb94`, `9ff683b`, `57d9147` |
| 2, registry | `2f7b4ad` |
| 3, harness | `67b0323`, `5b176b2`, `12aaea1`, `9cedf6e` |
| 4, conventions | `d02f7e1`, `e4031e7` |
| 5, configuration | `3fb1789` |
| 6, CI | `d1cec00` |
| Review and rework | `f190889`, `6d9c4f5`, `9d2d515`, `321f3db`, `963ffda` |

**What exists now.**
- *The tools* (item 1).
  - `tools/sec_libraries.py` maps `_JP_` to jplib, `jp_sec_support` and `jp_registry`
    (`b263b33`). `gen_sec_points.py` and `gen_sec_fingerprint.py` read a `_JP_` name through
    it and change in their prose and the fingerprint tool's help alone. On `Term_JP_SEC`,
    which no spec or registry entry names yet, each exits 2, saying so.
  - `tools/check_sec_harness.py` holds each copy of uslib's harness to uslib's, uklib's and
    jplib's (`907eb94`). `COPIES` gives each copy's library, file and three spellings.
    - With no argument it compares each copy `COPIES` names, and reports each on its own:
      exit 2 if a comparison is refused, else 1 on any finding, else 0. Between `907eb94`
      and `67b0323`, before jplib's copy existed, the check reported it absent and passed;
      since `f190889` a copy missing where `COPIES` puts it is refused, exit 2, the other
      still compared. A copy deleted fails its library's suite at collection, since the
      suite imports it, but a path in `COPIES` gone wrong fails no suite.
    - Given two paths, the second's library is its file name's, `uk_sec_support.py` or
      `jp_sec_support.py`; any other name is refused, exit 2.
    - The other copy's spellings, `uk_registry`, `UKLIB_` and `_uk_sec` in jplib's code, and
      jplib's in uklib's, are findings of their own, inside the product specs and outside
      them (`foreign_spellings`).
    - `DIVERGENCES` keeps `{name: reason}`, for every copy, and takes
      `{name: {library: reason}}` for the copies named alone. An entry naming a library that
      is no copy's is a finding, and since `f190889` so is one naming none, `{name: {}}`.
    - uklib's 89 tests in `test_check_sec_harness_uk.py` pass. One changed at the rework:
      its run on the repository's harnesses names uslib's and uklib's files (`f190889`).
  - `tools/select_libraries.py`: `GATED` gains jplib, and the outputs are built by
    `outputs(selected, present)`, whose examples print every output for a jplib-only change,
    the flag for a change to `tools/`, and the empty selection (`9ff683b`). 13 examples.
  - `lifelib/libraries/jplib/build_sec_cy.py` is uklib's copy byte for byte (`57d9147`). The
    three copies' docstring names the three libraries, gives an example of a bare product
    name per library, and says that nothing holds the copies to each other (`963ffda`,
    decision 3); the three stay byte for byte. `tools/build_sec_cy.py` and
    `tools/bench_sec_cy.py` keep their lookup. Their examples name `uslib/term_life`,
    `term_assurance` shows the bare form, and their text says that from `Term_JP_SEC` on a
    bare `term_life` is refused as ambiguous, naming both libraries, and `whole_life` from
    `WholeLife_JP_SEC` on. uslib's `term_life` and `whole_life` `model-sec.md` pages time
    their models with `tools/bench_sec_cy.py uslib/term_life` and `uslib/whole_life`. On a
    scratch tree laid out as the repository, the bare `term_life` gave uslib's product, and
    with a `Term_JP_SEC` folder added it was refused: "a product with a *_SEC model in 2
    libraries ... name one, as jplib/term_life or uslib/term_life".
- *`jp_registry.py`* (`2f7b4ad`): `meta`, `is_sec`, `_parameter`, `point_keys` and
  `projection`, parsing to uklib's exactly, and uklib's docstring paragraphs on the SEC keys
  and on `point_keys`, read for jplib; the docstring says §6 finds no jplib product that
  needs `closing_pols_if` (`321f3db`). No SEC model is registered.
- *`jp_sec_support.py`* (`67b0323`), generated by script from uklib's `uk_sec_support.py` as
  it stands:
  - uklib's 1,154 lines before the product specs and 2,411 after them kept, of its 5,101,
    and the 1,534 between the markers replaced by 10, the edits below making 3,580;
  - the region replaced by uklib's opening comment read for jplib and
    `SEC_SPECS: dict[str, SecSpec] = {}`;
  - `uk_registry`, `UKLIB_` and `_uk_sec` changed to `jp_registry`, `JPLIB_` and `_jp_sec`;
  - the docstring's opening paragraphs rewritten for jplib, and the prose naming uklib's
    jobs and modules naming jplib's: `cython_jp`, `sec_jp`, `test_cython_toolchain_jp.py`,
    `test_compiled_conventions_jp.py`, and `"term_life"` to `"Term_JP_SEC"` as the shard
    example.

  Nothing in uklib's shared code names uklib in code rather than prose: of jplib's 149
  compared statements, as the check normalizes them, none holds `uk` in any case. The check
  compares jplib's copy with uslib's over 149 statements, with 77 of uslib's and 1 of
  jplib's set aside, and uklib's over 149, with 77 and 76.
- *`test_sec_support_jp.py`* (`67b0323`, `12aaea1`): uklib's harness tests re-pointed from
  `Term_UK_S` to `Term_JP_S`, every expectation of the model re-derived by running it.
  - T1 compares 28,893 values on the anchor; the anchor's frame is 600 months, from 30 to
    the ceiling at 80; an expense of 4,001 a year in place of 4,000 moves `expenses`,
    `net_cf` and `result_cf` alone, `expenses(0)` from 15,333.33 to 15,333.42; the edited
    table is `lapse_table.csv`; the fingerprint months of 600 and 603 rows are
    `(0, 149, 299, 449, 599)` and `(0, 150, 301, 451, 602)`; and the first-year monthly
    lapse rate's two arithmetics, `1 - (1 - 0.09) ** (1 / 12)` and
    `-expm1(log1p(-0.09) / 12)`, are 20 ulps apart.
  - The generated tables read Term_JP_S from a copy whose table carries `pols_if_init`, 1.0
    on every point (Departures). The synthetic table has 20 columns, 9 twins, a derived row
    at month 12 and a future row at 3. `derived_refs` rows read S under `mort_be_factor` and
    `expense_maint`, which Term_JP_S has, where uklib's read `premium_market_ratio`.
  - A new test, `test_the_generator_refuses_an_s_table_without_a_count`, holds the
    generator's refusal of Term_JP_S's table as it ships.
  - Dropped: uklib's test of `_ask_every_life`, which is among uklib's product specs; and
    three spec cases that only an S point in force reaches, which Term_JP_S has none of.
  - `test_require_cython_skips_and_the_cython_job_fails_instead` catches each outcome and
    compares it, where uklib's holds the failure with `pytest.raises` (Faults).
  - 93 tests, against uklib's 96: three cases and one test dropped, one test added.
- *`test_check_sec_harness_jp.py`* (`67b0323`, `5b176b2`, `9cedf6e`, `f190889`): uklib's 88
  tests of the check that read synthetic pairs, in jplib's spellings, and 22 for what the
  third copy adds: the name that gives no library (1), the path and spellings the tool gives
  jplib's own copy (1), uklib's spellings in jplib's code (5), the runs with no argument,
  each copy reported on its own and a missing copy refused (8), the divergence that names
  its copies, a library no copy is, or none (5), and a name held in both spellings (2). 110
  tests in under 1 s. uklib's test that runs the check on the repository's harnesses is not
  carried, per CLAUDE.md; the no-argument runs point the tool's `USLIB` and `COPIES` at
  `tmp_path`.
- *`test_model_conventions_jp.py`* (`d02f7e1`): uklib's generalization, ported by section,
  jplib's text kept where only the wording differed: the `_S` or `_SEC` suffix from
  `is_sec`, the registered parameter, points through `point_keys` and `projection`, the SEC
  runner, page and table beside the model, every CSV read by some model in the directory,
  `CHECK_EXEMPTIONS` empty beside jplib's two `EXTRA_POINT_ASSERTIONS`; and uklib's SEC
  section, its `CLOSING_POLS_IF`, `TWIN_FLOORS` and `TWIN_FRAME_ENDS` naming no model. The
  module ran 216 passed and 9 skipped, and runs 217 passed and 17 skipped: the 8 new skips
  are the SEC section's, on an empty parameter set, and the new pass the test of `is_sec` on
  two entries of its own (`321f3db`).
- *jplib's `conftest.py`* (`3fb1789`): the `cython`, `sec_full` and `docutils` markers, the
  `sec_build` fixture, and uklib's two hooks, reading `JPLIB_*` and scoped to this
  directory; the five functions parse to uklib's with its spellings read as jplib's.
  `test_conftest_jp.py` is uklib's hook tests in jplib's spellings, its last test run under
  uslib's variables and under uklib's: 5 runs in about 3 s.
- *`test_compiled_conventions_jp.py`* (`e4031e7`, `6d9c4f5`, `9d2d515`): uklib's whole, read
  for jplib, inert until M2: 7 passed and 14 skipped. The 7 are the directives, the
  modelx-cython pin, every C4 comparison's `also`, the harness step, `cython_jp`'s two
  tests, and the workflow's jplib wiring (`6d9c4f5`): the `changes` job's `jplib` output,
  each jplib job's condition on it, `cython_jp`'s two systems and its `JPLIB_SEC_FULL` on
  Linux, and the `test` job's ignore of jplib's SEC modules. The 3.11 step's test holds
  every node id of the step under uklib's tests or jplib's, and skips only while the step
  runs no jplib node id either (`9d2d515`).
- *`test_cython_toolchain_jp.py`* (`e4031e7`): compiles Term_JP_S with jplib's
  `build_sec_cy.py`, its caches sized for the longest contract `product-spec.md` admits:
  issue at 20, the 10-year renewable term to the ceiling at 80, or a 歳満了 term to 80, 60
  years, 720 months. `t` 722, the frame, one for `pols_if(t + 1)` and one of headroom; `k`,
  the term index, 8, six terms, one to hold the sixth and one of headroom; `x`, the attained
  age, 82, to 80 where `mort_age_shift` reads the next age; `(x, m)`, `mort_table_mean`'s
  term start age and length, `(82, 62)`, a 歳満了 term being at most 60 years. It holds every
  shipped point inside that contract, every cache of C integers to those sizes, the compile
  lines to `-ffp-contract=off` and `-Werror=incompatible-pointer-types`, the spaces to their
  extension modules, and `result_cf()` to modelx on all nine points, to 1e-12 relative, C4's
  tolerance where it is not exact; with gcc 13.3 the frames agree exactly, as the test's
  docstring says and as the review showed, running it at `rtol=0`.
- *CI* (`d1cec00`): the `changes` job's `jplib` output; the `test` job's third ignore,
  `--ignore-glob='*test_*_jp_sec.py'`; the harness step named and described for both copies,
  its command unchanged; `cython_jp`, `cython_uk`'s copy with the `toolchain` shard alone,
  on Ubuntu and Windows at Python 3.13, under `JPLIB_REQUIRE_CYTHON=1`, `JPLIB_SEC_FULL=1`
  on Linux, `JPLIB_CYTHON_SHARD` from the matrix, gated on `needs.changes.outputs.jplib`;
  and the header. The workflow parses, and uslib's and uklib's job tests pass. Since
  `9d2d515` the 3.11 step's comment says that uklib's test holds its node ids under uklib's
  tests and jplib's those under jplib's, and uklib's test does so (decision 2).

**Departures and precisions.**
- *The count.* `build_sec_table` renames S's count column, `pols_if_init` by default, to
  `policy_count`, and refuses a table without one. All twelve uslib and seven uklib S tables
  carry it; none of jplib's nine does, each counting one policy at the base of its count
  chain: in a `pols_if_init()` cell in Term, IncomeTerm, Medical and Cancer, Cancer's less
  the voided share, and in a Reference or a literal in the other five. So at M0 the
  generator cannot build a jplib SEC table from a jplib S table as it ships. The harness
  tests read Term_JP_S from a copy whose table carries the column, before `note`, its last;
  Term_JP_S reads no such column, so the copy projects as the model ships. Decision 1
  settles it (Carried).
- *A missing copy.* The brief asked that a missing jplib copy before item 3 not fail the
  step, and the build kept that rule after it, reporting a missing copy as absent. The
  review showed it passed a path in `COPIES` gone wrong (finding 1); since `f190889` a
  missing copy is refused.
- *The other copy's spellings* are a finding of the check's own, which neither the brief nor
  J3 asked for: a product spec of one library is written from another's, and inside the
  product specs nothing else compares it.
- *`DIVERGENCES`* takes a per-library form: with one dict for two copies, a divergence one
  copy needs and the other does not would be reported stale in the other.
- *C3, C4 and the release* are marked `cython` only once a model is at stage EC
  (`compiles`), as uklib's M0 had them. With the mark and no model, a toolchain leg under
  `JPLIB_REQUIRE_CYTHON=1` fails three errors (Faults).
- *The 3.11 step's test* holds the step's node ids under jplib's tests to jplib's guarded
  tests and leaves uklib's alone, and fails a pin with no guarded test. Since `9d2d515` it
  holds every node id to uklib's tests or jplib's and skips only while no jplib test reaches
  the guard, none is pinned and the step runs no jplib node id; and uklib's copy holds the
  node ids under uklib's tests alone (decision 2).
- *`test_require_cython_skips_and_the_cython_job_fails_instead`* departs from uklib's: a
  `require_cython` reading another library's variable skipped where the test wanted a
  failure, and the skip, raised through `pytest.raises(pytest.fail.Exception)`, skipped the
  test. It now catches and compares each outcome, and asks that uslib's and uklib's
  variables alone fail nothing of jplib's. uslib's and uklib's tests keep the gap.
- *`test_conftest_jp.py`* runs its last test under each other library's variables, two runs
  where uklib's had one.
- *The toolchain test's spec* sizes four parameter tuples of Term_JP_S, where uklib's sized
  five of Term_UK_S. No Term_JP_S cell defaults an integer, so the harness's
  `pxd_declarations` caveat (uklib's M0, *Carried*) does not arise; the test parses the
  declarations itself all the same. `pols_if_at(t, timing)` and `claims(t, kind=None)` keep
  dict caches, as Term_UK_S's text-returning cells do.
- *Prose beyond the brief*: `gen_sec_points.py`'s and `gen_sec_fingerprint.py`'s docstrings
  and the fingerprint tool's help name jplib's harness and registry, and say "no tag" for
  "neither tag". Neither tool's behaviour changed.
- *A path in a report.* The check names a file outside the repository by its path as the
  platform writes it, and the no-argument tests read the copies that agree from it, so they
  take a backslash before the file's name as well as a slash (`9cedf6e`): CI's `test` job
  runs them on Windows too.
- *Item 0.* The S-side items were left out, as the brief had it. The plan's findings,
  committed since as `5685fe6`, list them: the caps' bound put second, with uklib's caps
  test on jplib's models; the product modules' CSV-set tests in uslib's subset form, and a
  test that writes a table beside its model writing into a temporary copy; and Endowment's
  option-name keys and `provenance` renamed by design. `d64f244` adds S's count as a column
  (decision 1), and another agent builds the five on `m0-item0` (decision 4).
- *uklib's repository test.* uklib's test of the repository's harnesses ran the check with
  no argument, so from `907eb94` on it compared jplib's copy too, a uklib test reading a
  jplib file, against CLAUDE.md; with a missing copy refused, it would fail on a tree
  without jplib's copy. Since `f190889` it names uslib's harness and uklib's copy, the two
  files it read before M0. The review did not name it.
- *Line widths.* Lines the changes took past 92 columns are rewrapped, their words
  unchanged. Two lines of `test_sec_support_jp.py` and the 3.11 step's node ids in the
  workflow are past 92 as uklib's are.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas
3.0.5, numpy 2.5.3, modelx-cython 0.1.0, gcc 13.3, other agents running beside it. Each run
is of the build's last tree, `9cedf6e`, but three begun before it: uklib's and uslib's
modules, the generators' checks and doccheck. None of the three reads the one file `9cedf6e`
changes, jplib's `test_check_sec_harness_jp.py`, and no test reads the plan, which `5685fe6`
changes. The rework's gate, on the final tree, is under *Review and rework*.
- jplib's suite went from 898 passed and 9 skipped in 237 s (the brief's baseline) to 1,110
  passed and 31 skipped in 392 s, peak RSS 1,524 MB.
  - The 212 new passes are the harness tests (93), the check's tests (107), the compiled
    conventions' six, the hook tests (5) and the toolchain compile (1, 51 s). The 22 new
    skips are the 8 SEC conventions and 12 compiled conventions on empty parameter sets, and
    the 3.11 and `sec_jp` job tests, which wait for a jplib SEC module.
  - The slowest: the toolchain compile, 51 s; the harness's regeneration round trip, 31 s;
    the sweep of `LTC_JP_S`, 15 s.
- jplib's new modules, each run alone while the work went on: `test_sec_support_jp.py` 93
  passed in 116 s; `test_check_sec_harness_jp.py` 107 in 0.7 s, on the final tree;
  `test_model_conventions_jp.py` 216 passed and 17 skipped in 87 s;
  `test_compiled_conventions_jp.py` 6 passed and 14 skipped in 0.4 s; `test_conftest_jp.py`
  5 in 3.4 s.
- The toolchain shard, `pytest -m cython lifelib/libraries/jplib/tests` under
  `JPLIB_REQUIRE_CYTHON=1` and `JPLIB_CYTHON_SHARD=toolchain`: 1 passed and 1,140 deselected
  in 47 s, the compile 47 s of it, peak RSS 374 MB.
- uklib's `test_check_sec_harness_uk.py`, `test_compiled_conventions_uk.py`,
  `test_conftest_uk.py` and `test_sec_support_uk.py`, and uslib's
  `test_compiled_conventions.py` and `test_sec_support.py`, in one process under
  `-m "not cython"`: 441 passed and 57 deselected in 330 s, peak RSS 2,724 MB. uklib's 260
  are 89, 71, 4 and 96; uslib's 181, 101 and 80. The 57 are the two compiled-conventions
  modules' compile tests, uklib's 21 and uslib's 36; the other four modules have none.
- The three libraries' suites in one process, as the `test` job runs them, the SEC modules
  ignored, under `-m "not cython"`: 3,825 passed, 74 skipped and 60 deselected in 1,957 s,
  peak RSS 4,059 MB. The 60 are the compile tests, uslib's 37, uklib's 22 and jplib's 1. The
  2 warnings are modelx's, renaming an open `Term_US_S` and an open `VUL_US_S` when uslib's
  round-trip tests read each model again; uslib's tests run before any of uklib's or
  jplib's.
- `check_sec_harness.py`: both copies agree, uklib's over 149 statements with 77 and 76 set
  aside, jplib's over 149 with 77 and 1; exit 0, under Python 3.11 too, which parses every
  changed file. `python -m doctest tools/select_libraries.py`: 13 examples pass.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` exit 0 on all nineteen
  uslib and uklib SEC models, in 373 s in all, each output byte for byte that of a run begun
  before the tools changed.
- `python tools/doccheck.py`: 549 pages, 0 warnings or errors, in 234 s, peak RSS 1,471 MB.
  `gen_scaffolding.py lifelib/libraries/jplib --dry-run`: 0 files.

**Faults.** 63 injected, each into a scratch copy, none committed; every one now fails the
test meant to catch it. Two passed every test there was when first run: `5b176b2` adds the
test that fails the one, and `12aaea1` rewrites the test the other passed.
- *The SEC section, on a stand-in* (20). A scratch copy of jplib held Term_JP_S and a crude
  `Term_JP_SEC` at stage E: Term_JP_S read under the SEC name, reading
  `model_point_table_sec.csv`, the S rows as twins with the in-force columns, with
  `pols_new_biz(t)` and a `BEF_NB` timing added; the registry cut to the two. The module
  passed there, 56 passed and 2 skipped, the SEC section's eight among them. Each fault
  failed the test meant for it, and some failed others too:
  - a frame from `t = 1` (the valuation date test); `pols_if_at(t, "BEF_DECR")` not
    `pols_if(t)` (the count before decrements); `BEF_NB` ignoring new business (new business
    joining before decrements); new business twice, and none (entering once); a future row
    the stand-in projects before issue (nothing before issue); the table without
    `source_mth`, and a `row_kind` of `splice` (the in-force columns);
  - an S cell changed by 1e-6, an S cell deleted, and every row `derived` (T1);
  - an unregistered twin, stage `C`, `idx` at stage E, and `closing_pols_if` (the registry
    entry, and the parameter test for `idx`); Term_JP_S registered with a twin (the suffix);
  - no `run_sec.py` (the files beside the model), an orphan `stray_sec.csv` (every CSV
    read), the read-once set short of `model_point_table_sec.csv`, and a stale
    `CHECK_EXEMPTIONS` entry (the sweep).
- *The check* (15 mutants of `tools/check_sec_harness.py`, run against jplib's tests and
  uklib's). Each fails at least one of jplib's 107. One, a copy's names held as written
  alone and not as uslib spells them, passed all 105 of jplib's tests as they then stood and
  all 89 of uklib's; `5b176b2`'s test fails it. uklib's 89 fail 1 of the 15, jplib's prefix
  read as uklib's, since they hold uklib's behaviour.
- *The rest* (28).
  - The selector's examples (2): `GATED` without jplib, and the flag left `True`; 3 examples
    fail each.
  - The hooks (3): `_ours`' directory filter removed, uklib's C1 (1 test); `REQUIRED` read
    for uklib's variables, C2 (2); the shard read from `UKLIB_CYTHON_SHARD` (2).
  - The workflow (8), each failing its job test: `cython_jp` without `JPLIB_REQUIRE_CYTHON`,
    collecting uklib's tests, without `-m cython`, listing a shard no model makes, not
    passing its shard; the harness step on 3.13 alone; a jplib SEC module in no job; a jplib
    test of a sum's bits outside the 3.11 step, which fails the `sec_jp` test too.
  - The compiled conventions (2): a pin with no guarded test; and C3, C4 and the release
    marked `cython` with no model at EC, three errors in the toolchain shard under
    `JPLIB_REQUIRE_CYTHON=1`, as uklib's M0 found.
  - The build tool (2): a third directive, and a modelx-cython the pin does not name.
  - The harness (5): `require_cython` reading uklib's variable, and uslib's; the generator
    taking a table without a count; T1's frame ending a month early, which
    `test_only_the_s_frame_is_compared` fails; the fingerprint's months off by one. The
    first left the module passing, the test skipping where it should have failed; `12aaea1`
    makes it fail, and the second, first run after `12aaea1`, fails it too.
  - The registry (2): `projection` taking any label, and `meta` handing out the entry.
  - The toolchain test (4), each a compile: a shipped 年満了 point on a 5-year term, outside
    the contract, which the test refuses before compiling; the spec's `("k",)` misspelt
    `("kk",)`, which leaves `term_len` and `term_start_age` at the sample's 7 in place of 8
    (the cache check); a `("kk",)` size beside `("k",)`, which no cell takes (the check that
    each size is taken); and `NO_CONTRACT` set to `-ffp-contract=fast` (the compile lines).

**Review and rework.**
- *The review.* A second agent reviewed the thirteen commits at `9cedf6e` against the plan's
  §0, §2, §3 and §7, the brief, this record and UKLIB-SEC-PLAN.md's U3 to U7 and *Record —
  M0*, injecting 28 faults into a scratch copy.
  - It re-ran the gate but three runs, and re-derived independently the harness copy, the
    statement counts, the toolchain test's cache sizes and the harness tests' expectations.
    Every count and size agreed with this record: no defect in the numbers.
  - Its eight findings: five gaps in what the tests hold, two in prose, and one in this
    record. 18 of its faults were caught, W5 by uklib's test alone, and 10 were not: nine
    under findings 1, 2, 4 and 5, and B2, a jplib-only edit to its build tool, which
    decision 3 accepts.
- *The decisions* (`d64f244`): the count is an S-side item, item 0's (1); uklib's 3.11-step
  test holds uklib's node ids alone (2); the build tool's shared docstring names the three
  libraries, and no tool holds the copies (3); item 0 is another builder's (4).
- *How each finding was closed.*
  - *Finding 1.* The check passed a copy out of its sight: with `COPIES`' jplib or uklib
    path in a wrong directory, every test passed and the check reported the copy absent,
    exit 0 (C1, C1b). `f190889` refuses a missing copy, exit 2, the other still compared,
    and `test_the_check_holds_jplib_s_own_copy_with_its_spellings` holds `COPIES["jplib"]`
    to jplib's own file and spellings, reading no other library's file. With it uklib's
    repository test names its two files (*Departures*).
  - *Finding 2.* Nothing held the workflow's jplib selection or `cython_jp`'s legs (W1, W2,
    W3, W4, W7). `6d9c4f5` adds `test_the_workflow_wires_jplib_s_jobs_to_jplib`, reading the
    workflow alone: the `changes` job's `jplib` output; `cython_jp`'s `needs` and condition,
    and `sec_jp`'s once it exists; `cython_jp`'s systems and its `JPLIB_SEC_FULL`; and the
    `test` job's ignore of `*test_*_jp_sec.py`.
  - *Finding 3.* jplib's 3.11-step test skipped while the step listed a jplib node id (W5),
    caught by uklib's test alone, which decision 2 narrows. `9d2d515` does both: jplib's
    test skips only while the step runs no jplib node id either, and holds every node id to
    uklib's tests or jplib's; uklib's holds those under uklib's tests alone.
  - *Finding 4.* Nothing held `is_sec` (R3). `321f3db` adds
    `test_is_sec_is_the_twin_s_presence`, asking it of an S entry and an SEC entry of its
    own, under `monkeypatch`, beside the suffix test, in `test_model_conventions_jp.py`,
    since `test_sec_support_jp.py` is item 0's builder's to change.
  - *Finding 5.* A `DIVERGENCES` entry naming no library, `{name: {}}`, reached no
    comparison and was never reported (C2). `f190889` makes it a finding, with a case in
    `LIBRARY_DIVERGENCES`.
  - *Finding 6.* Prose outside jplib that M0 made stale. The orchestrator's rule was to
    change it only where M0 made it false, and none of the three sentences named is: each
    still holds of the libraries it names, and none says they are all. uslib's
    `test_the_test_job_holds_sec_support_to_uklib_s_copy` says the step holds
    `sec_support.py` to uklib's copy, which it does; uklib's `conftest.py` says uslib's
    registers the same markers and hooks and the `test` job collects both suites in one run,
    which it does; `uk_sec_support.py` says its name is uklib's own so that the two
    libraries' suites can run in one process, which they can. uslib's `sec_support.py` has
    no such sentence, and no harness docstring changed; the check agrees on both copies all
    the same (the gate below). One uklib docstring M0 did make false, uklib's repository
    test's "on the repository's two files", which the run with no argument made three, is
    changed with its call (`f190889`).
  - *Finding 7.* `jp_registry.py` said §6 names the products that need `closing_pols_if`; §6
    names none. `321f3db` says so.
  - *Finding 8.* This record said the toolchain test's frames agree within 1e-12; they agree
    exactly, and the review ran it at `rtol=0`. Corrected above, and the *Carried* entries
    on the count and the build tools are marked decisions 1 and 3. The rework also corrected
    one sentence the review did not name: four jplib S models count their policy in a
    `pols_if_init()` cell, not all nine (*Departures*, the count).
- *Decision 3* is `963ffda`: the three copies' docstring names the three libraries; its
  usage gives one example per library, each marked with the library whose copy it runs in,
  and says a bare name resolves in the library the copy sits in; and it says nothing holds
  the copies to each other, the owner's to add. The three stay byte for byte.
- *Ten of the review's faults, re-run*, the nine missed but B2, and W5, on a scratch copy of
  the final tree, with the review's own edits and commands, R3's adding the new test, which
  its selection could not name. Each now fails:
  - C1, jplib's path in a wrong directory:
    `test_the_check_holds_jplib_s_own_copy_with_its_spellings`, and the check, exit 2;
  - C1b, uklib's path in a wrong directory: the check, exit 2, refusing uklib's copy.
    uklib's repository test skips, its file absent where the tool looks, and jplib's tests
    read no uklib path, so the step is what fails, as it did at `2ae2f0f`, before M0;
  - C2, `DIVERGENCES = {'sweep': {}}`: the check, exit 1, and 19 of jplib's check tests and
    12 of uklib's, every comparison reporting the entry;
  - W1, W2, W3, W4 and W7: the wiring test;
  - W5, a jplib node id in the 3.11 step: jplib's 3.11-step test, uklib's passing it, as
    decision 2 has it;
  - R3, `is_sec` never true: the `is_sec` test.

  One more of the rework's own: a uslib node id in the step fails jplib's 3.11-step test.
- *The gate on the final tree*, `963ffda`, one heavy run at a time beside item 0's builder:
  - jplib's suite: 1,115 passed and 31 skipped in 391 s, peak RSS 1,599 MB. The five new
    passes are the check's three, the wiring test and the `is_sec` test.
  - uklib's `test_check_sec_harness_uk.py`, `test_compiled_conventions_uk.py`,
    `test_conftest_uk.py` and `test_sec_support_uk.py`, and uslib's
    `test_compiled_conventions.py` and `test_sec_support.py`, in one process under
    `-m "not cython"`: 441 passed and 57 deselected in 333 s, peak RSS 2,721 MB, the counts
    of the build's run.
  - Each library's toolchain test under its `REQUIRE_CYTHON` and the `toolchain` shard,
    compiling with its own copy of the build tool: uklib's 1 passed in 47 s, uslib's in 36
    s, and jplib's, 1 passed and 1,145 deselected, in 50 s.
  - `python tools/check_sec_harness.py`: both copies agree, uklib's over 149 statements with
    77 and 76 set aside, jplib's over 149 with 77 and 1; exit 0 under Python 3.13 and 3.11.
    The selector's doctest: 13 examples pass.
  - Not run: doccheck, since no page changed, the build tool's docstring being on no page;
    and uslib's and uklib's SEC modules and compiled conventions under `-m cython`, which
    reach the build tool's changed text only through `build()`, which the three toolchain
    tests run.

**Carried into M1 and after.**
- *The count: decision 1* (§9 item 14, §3 item 0). The generator cannot build a jplib SEC
  table from a jplib S table as it ships. Each jplib S table gains a `pols_if_init` column,
  1.0 on every point, read by a `pols_if_init()` cell, a cell five of the nine gain, every
  number bit for bit; the three copies of the harness stay as they are. Item 0's builder
  makes it, with the change to `test_sec_support_jp.py` it needs: the counted copy
  (`_counted`) dropped, and the generator's refusal held on a copy without the column. The
  module's docstring and this record's *Departures* entry on the count change with it.
- `sec_jp` comes with M1's first module, and `test_the_sec_jp_job_runs_every_sec_module`
  fails from then until the job lists it.
- *The 3.11 step: decision 2, done.* uklib's
  `test_the_test_job_runs_the_sums_bits_where_sum_adds_left_to_right` holds the node ids
  under uklib's tests alone since `9d2d515`, so a jplib guarded test can join the step; the
  step's name still says uklib's, and its comment says which suite holds which node ids.
- *The three build tools: decision 3.* Nothing holds them to each other: `4d6ed98` removed
  the test that held uklib's copy to uslib's, and a tool the `test` job runs, which
  CLAUDE.md asks for where copies must stay in step, is the owner's to add (J4). Their
  shared docstring names the three libraries since `963ffda`, its usage true in each copy,
  and says nothing holds them. A jplib-only edit to its copy passes every test and check
  (the review's B2), the accepted cost; a change to one copy goes to all three at once.
- uslib's and uklib's `require_cython` tests let a skip escape, as jplib's did, and uklib's
  check tests have no case the dual spelling alone catches; each library's files are left as
  they are.
- jplib's `index.md` does not list `build_sec_cy.py`, which uklib's lists; J8's
  documentation step.
- `CLOSING_POLS_IF`, `TWIN_FLOORS`, `TWIN_FRAME_ENDS`, `EXTRA_POINT_ASSERTIONS` for SEC
  models and `HELD_BEFORE_THE_GUARD` start empty; each product enters its own with its E
  step.
- The toolchain test's sizes rest on the composite contract, issue at 20 to 65, a 10-year
  renewable term, the ceiling at 80; a change to it in §6 or M1 moves them.

### Record — M0 item 0, the S-side items, done 2026-11-30

Built as §3 item 0 lists it, with the count the orchestrator added (§9 item 14), in five
commits on `m0-item0`, in a worktree of its own. They were built on `9cedf6e` and rebased,
cleanly, onto `claude/sharp-galileo-4xqc1l` at `963ffda`, whose six new commits touch no S
model, CSV, product test module or `test_sec_support_jp.py`. Nothing was pushed; the main
checkout and the plan were not edited. One agent built them and injected faults into scratch
copies: 152 in all, 151 failing the test meant to catch them; the one that passes changes no
value.

| Item | Commit (rebased) | Commit (on `9cedf6e`) |
|---|---|---|
| 0a, the caps in the nine models | `a89e7a1` | `f55794d` |
| 0a, `test_mortality_caps_jp.py` | `1ae6e1a` | `69bfff4` |
| 0b, the CSV-set tests and the swap tables | `993bec6` | `e403330` |
| 0c, Endowment's keys | `6173061` | `eb638a7` |
| 0d, the count | `9eef9a8` | `8dec252` |
| Review and rework | `3368385`, `d5319b1`, `3ec9c8d`, `7084032`, on `207d1fc` | — |

`9eef9a8` differs from the rebased `c234e79` in its message alone: the module count it
quotes is the rebased tree's (273 where the base gave 271).

**What exists now.**
- *The caps, bound second* (`a89e7a1`). Twenty sites in the nine S models now write
  `min(x, bound)`, each a cap written bound first with nothing between the capped product
  and the cap to read a NaN first:
  - mortality, which §6 names in every note: `mort_rate` in all nine, Endowment's
    `mort_rate_ph` (the 契約者) and LTC's `mort_rate_care`;
  - the lapse caps the brief names: `lapse_rate` in WholeLife, Endowment, FXWholeLife and
    Annuity; WholeLife's `lapse_spike_rate`;
  - Endowment's `default_rate` and its waived strand's surrender inside
    `pols_wv_at(t, "AFT_DECR")`, `1.0 - min(r, 1.0)`, which §6.4 names beside the lapse
    bound;
  - Term's renewal decline, `min(decline_base jump^beta, decline_max)` (§6.1, the brief);
  - LTC's `care_dem`, `min(carried, pols_if(t))`, which §6.8 names as putting the bound
    first and losing a NaN.

  Every bound was the float 1.0 or a float already (`decline_max`, `pols_if(t)`), so no
  int became a float. Left in S's order, each for its reason:
  - the floors, `max(bound, x)`, as uslib's and uklib's fixes kept theirs;
  - the dynamic-lapse clamps `min(cap, max(1.0, ...))` of WholeLife, Endowment and Annuity,
    FXWholeLife's `min(cap, max(floor, ...))`, and Cancer's sex factor `min(2.0, max(0.0,
    f))`. A NaN in the clamped value is lost at the floor, bound first, whichever order the
    cap takes. A NaN cap, a Reference or a table row in the four multipliers, stays NaN in
    S's order and would be lost with the cap second; FXWholeLife's floor, a Reference too,
    loses a NaN at the cap in S's order, which returns the cap, and would keep it with the
    cap second; Cancer's bounds are literals. No order of the cap keeps every NaN, so S's
    stands, and the SEC models' `Data` refuses the non-finite input (corrected at the
    review, finding 4);
  - IncomeTerm's living-needs payout, `max(0.0, min(ln_cap, gross))`: in S's order the cap,
    bound first, pays `ln_cap` for a NaN gross, and with the cap second the floor would pay
    0, so the NaN is lost either way, at the cap or at the floor (corrected at the review,
    finding 5);
  - Cancer's check residuals `min(0.0, ledger)`, the negative part of a ledger, and the
    mins on integer ages, terms and years;
  - the mins already value first.

  Putting a bound second keeps a NaN in the product and loses one in the bound, where the
  bound is not a literal: Term's decline is then the uncapped decline for a NaN
  `decline_max` (the review's X12: 0.15, where the bound first gave NaN), and LTC's
  dementia ledger the carried count for a NaN `pols_if(t)`, which only inputs the SEC model
  refuses can give (added at the review, finding 3).

  The notes' and pages' formulas (`d = min(d_max, ...)`, `min(1, wv_lapse_mult × w_m)`) are
  mathematics and are unchanged.
- *`test_mortality_caps_jp.py`* (`1ae6e1a`): uklib's test on jplib's models, 48 tests in
  about 4 s. 20 cases, one per changed cap, each reading its model fresh and feeding the
  product a NaN, then 1e6, through a `Projection` Reference (eight cases) or a column of a
  copy of a table written to `tmp_path` and named by the `Data` filename Reference
  (twelve: `mort_adj`, `wv_load`, `lapse_spike`, `apl_default_mult` and `wv_lapse_mult`
  in the model point table, `lapse_rate` in four lapse tables, `mort_rate` in Annuity's
  mortality table). Every read must be the float NaN, then the bound as a float: 1.0, or
  the case's `capped`, Term's `decline_max`, LTC's `pols_if(13)` on point 6, or 0.0 for
  Endowment's waived strand after the whole of it has surrendered. `BACKGROUND` sets
  Term's and IncomeTerm's selective-lapsation loading (1.125 at `t = 0`), Term's renewal
  elasticity (β = 1, the anchor's jump 1.87 at month 119), Endowment's dynamic multiplier
  (cap 0.5 on point 6, the one point with the module on, where it never leaves 1 as
  shipped) and Annuity's (`rate_new` 0.02, a multiplier of 1.2). `PREMISES` holds, on seven
  models, the branch each read takes (Annuity's deferral and payout tables and factors,
  WholeLife's age below ω and month 180 its 払込満了, Term's boundary at 119, Endowment's
  waiver and APL branches) and every unfed factor off 1. `NO_CAP` is empty, and every
  registered S model must have a case.
- *The CSV-set tests* (`993bec6`): Term's, IncomeTerm's, WholeLife's, Endowment's, Medical's
  and Annuity's assert that the S model's CSVs are a subset of those beside it. Term's and
  WholeLife's `mort_table_doubled.csv` and FXWholeLife's `charge_table_doubled.csv` are
  written beside a copy of the product in `tmp_path`, the model read from there, its
  `input_dir()` asserted to be the copy's. No other jplib test writes beside a shipped
  model: Medical's, IncomeTerm's and Annuity's swaps already used copies.
- *Endowment's keys* (`6173061`): `S_0_1` is `staged_0_1`, the staged grid at child
  契約年齢 0–1, and `J` is `single_18`, one payment at anniversary 18, then maturity, in
  `benefit_schedule_table.csv`, `model_point_table.csv`, the S model's docstring,
  `technical-notes.md`, `model.md` and `test_endowment_jp.py`. The provenance reads "staged
  grid at child 契約年齢 0-1 [S10] [S11]; timing [std]" and "degenerate variant - one payment
  then maturity [S10]; timing [std]".
- *The count* (`9eef9a8`): each S model point table carries `pols_if_init`, 1.0 on every
  point, last, and in Term's table before `note`. Each S model reads it as
  `float(model_point()["pols_if_init"])`: Term's, IncomeTerm's and Medical's
  `pols_if_init()`; Cancer's, times `1.0 - void_prob()`; FXWholeLife's new cell, its
  Reference removed and its three uses calling the cell; and the new cells of Endowment,
  WholeLife, LTC and Annuity, read by `pols_if_pay(0)`, `pols_if_pay(0)`, `pols_act(0)`
  and `pols_if(0)`. Each technical note's model point table and each model page's inputs
  table name the column; the symbol tables of the five models whose cell is new list it,
  and their autodoc pages were regenerated. Each product module has
  `test_the_count_in_force_at_issue_is_the_model_point_column`, on a copy counting 2.5 on
  every point: the cell, `pols_if(0)` and `pols_if` at 1, 12 and 120 follow it, and
  Cancer's cut by `void_prob()` with the void adjustment on. `test_sec_support_jp.py`
  generates from Term_JP_S as it ships, through `s_model` as uklib's tests do, and holds
  the generator's refusal on a copy with the column dropped.

**Departures and precisions.**
- *The caps' reach.* The brief named the lapse caps and `lapse_spike_rate` among the caps
  to move. The §6 notes for WholeLife, Endowment, FXWholeLife and Annuity say their lapse
  bounds "keep S's order" in SEC; S's order is now bound second, so an SEC copy keeping it
  keeps that.
- *The caps test's form* departs from uklib's in three ways jplib's inputs need:
  `BACKGROUND` takes a `(Data filename Reference, column)` as well as a Reference
  (Annuity's multiplier is a model point column); a case may name its bound (`capped`),
  since three of the twenty are not capped at 1.0; and a premise may ask for `POSITIVE`
  (Endowment's waived strand before its surrender, LTC's care mortality), where a factor's
  complement is what must differ from 1. The past-the-bound test is
  `test_a_product_past_its_bound_is_capped_at_the_float_bound`.
- *Endowment's waived strand* reads its cap as `1.0 - min(r, 1.0)`, so a bound written as
  the int 1 would give the float 0.0 all the same: that fault is an equivalent mutant, and
  the module docstring says so.
- *Endowment's keys:* `model.md` names the keys too and is renamed with them, though the
  brief's list leaves it out. Prose that calls the composite's grid by [S10]'s name (S型) in
  the technical notes, `model.md`, `product-spec.md` and the docstrings is left, as prose
  that describes the source.
- *The count tests* are new tests the brief did not list. With every shipped point at 1.0,
  no test could see a count written as a literal, which the brief's fault list asks a test
  to catch.
- *Endowment's absent-cells test* no longer lists `pols_if_init` among the cells the model
  must not have.
- *The sweeps* ran on the trees before the rebase; the rebase changed no file they read.
- *Names.* `names_search.py` draws each product's terms from its `sources.md` (each
  non-public block's publisher names with their short forms, quoted titles, the brand in
  its Document line, backticked codes, URL host labels and file stems) and adds the term
  list the product's analysis searched where there is one: 72 to 178 terms a product, 1,105
  in all.

**Measured.** On the shared 4-CPU machine, Python 3.13, modelx 0.33.0, pandas 3.0.5, a
reviewer's gates beside it.
- *The sweeps* (scratch scripts, not committed): one runs each shipped point through every
  zero-parameter `result_*`, `check_*` and other cell and dumps every cached value of every
  cell of every space, by type and `float.hex`; 18 variants put each changed cap past its
  bound. A pytest plugin dumps every model the product modules build as it closes.
  - 0a: 27 runs, 9,259,608 values in 21,792 cell caches and 8,667 returns, none differing,
    no cell new or gone; the modules, 76 models and 4,855,238 values, the same.
    `reach.py` finds every site below its bound and past it in some run: Term's mortality
    past in 780 months, its decline at 13 renewals; IncomeTerm's mortality in 132;
    WholeLife's mortality 120, lapse 1,350, spike 7; Endowment's mortality 144, 契約者 792,
    lapse 108, default 193, waived surrender 2,667; FXWholeLife's mortality 24 as shipped
    (point 7), lapse 74; Medical's, Cancer's and LTC's mortality 96 as shipped (the
    terminal age), LTC's care mortality 1,008, its dementia ledger 113; Annuity's mortality
    2 as shipped, lapse 2,040.
  - 0c: Endowment, the earlier tree's strings renamed, 405,438 values in 2,701 caches and
    1,026 returns, none differing; without the renaming exactly the renamed strings differ
    (the two tables, `model_point` and `schedule_id`); the module, 4 models, 157,704 values.
  - 0d: with the column left out of `model_point_table` and `model_point`, the same 27 runs
    and 9,259,608 values, none differing; new are `pols_if_init`'s 264 caches and returns in
    the five models that gain it. Left in, the column differs in those two cells alone. The
    modules, keyed by model and order, as the new test moved each module fixture's
    teardown: 76 models, 4,855,238 values, none differing; new are the count tests' models.
- *Names:* 0c searched Endowment's four CSVs for 153 terms with `S型`, `J型`, ステップ, ジャンプ
  and `S_0_1`: no name; the one hit is the code `1140` inside the premium 181140. 0d
  searched all 44 CSVs of the nine products: no name; the hits are generic words the
  extraction picked up (`not`, `rates`, 死亡, `nenkin`, `tsumitate` from a URL stem, the CSV
  word being `tsumitatekin`), the IAJ's table (`seimeihyo`) and that `1140`.
- *jplib's suite*: on the final tree before the rebase, 1,167 passed and 31 skipped in 395
  s, peak RSS 1,555 MB (M0's 1,110 and 31, plus the caps module's 48 and the nine count
  tests); on the rebased tree, 1,172 passed and 31 skipped in 370 s, peak RSS 1,633 MB.
- On the rebased tree: `check_sec_harness.py` exit 0, each copy agreeing over 149
  statements (jplib's with 77 and 1 set aside); `doccheck.py` 549 pages, 0 warnings or
  errors, 220 s, peak RSS 1,473 MB; `gen_scaffolding.py lifelib/libraries/jplib --dry-run`
  0 files.

**Faults.** 152, each into a scratch copy, one at a time, by scratch scripts; 151 fail the
test meant to catch them.
- *0a* (110, 109 caught): each changed cap put bound first, removed, bounded by the int 1
  (the 18 at 1.0) and with each factor left outside (41); Annuity's mortality capped in
  deferral only and in payout only; a model registered without a case; a case dropped;
  each of the five backgrounds removed; Endowment's point 6 and WholeLife's point 8 shipped
  without the dynamic module. The one that passes is the int bound in Endowment's waived
  strand, which moves no value. Term's elasticity background passed the first run: no
  premise held it, and the decline at month 119 is now a premise.
- *0b* (18): an S CSV removed from each of the six directories; the exact set put back with
  `model_point_table_sec.csv` beside each model; each swap test reading the shipped model,
  or writing its table beside it. Six controls, the subset form with the SEC table beside
  the model, pass.
- *0c* (4): an old key in one schedule row, in one model point, and either key put back in
  both CSVs.
- *0d* (20): each model's `pols_if_init()` returning a literal (Cancer's `1.0 -
  void_prob()`), each chain's base writing the literal 1.0, the generator taking a table
  without a count, and Term's table shipped without its column.

**Review and rework.**
- *The review.* A second agent reviewed the five commits (`963ffda..9eef9a8`) against the
  brief, the plan's §1 H5–H7, §3 item 0, §9 items 5, 9 and 14 and each §6 note's caps and
  defects, this record and uklib's caps test, with scripts of its own, and injected 26
  faults into scratch copies.
  - Its own sweep, every shipped point and nine binding variants of its own, found no
    difference beyond the renamed strings and the new column. It re-ran the gate, with the
    same counts, and confirmed that the five places where S still counts one policy are
    exactly those.
  - Seven findings: two gaps in what the tests hold (1, 2), four in prose and this record
    (3 to 6) and one in the plan (7, the orchestrator's); and a note on the older copy
    helpers. 14 of its faults were caught and 12 missed, every miss under finding 1 or 2.
- *How each was closed*, in four commits on `207d1fc`, the plan's records, to which the
  worktree was fast-forwarded; M1's files are untouched.
  - *Finding 1* (`3368385`). Each product module's count test read point 1 alone, of a
    copy counting 2.5 everywhere, and only the chain's base and `pols_if`. Each now
    asserts that the shipped column is the float 1.0 on every point, and `pols_if_init()`
    with it, and reads a copy counting 2.0 on point 1 and 0.5 on point 2. On each point,
    every column of `result_cf()` and the count columns of `result_pols()`
    (`_COUNT_COLUMNS`) are exactly the count times the shipped point's, the other columns
    exactly the shipped point's, and every `check_*` holds; FXWholeLife's per-policy
    `av_pp` and `cv_pp` are `result_cf()`'s other columns. Medical and Cancer run again
    with the selective-lapse loading on (λ 0.25), each point loaded by month 120. The
    carried exceptions are named in the tests: Cancer's and LTC's `expenses`,
    `commissions` and `net_cf` at `t = 0` (`_ONCE_A_POINT`, held not to scale), and LTC's
    point 8, the one point with the loading on, not read. Term's and IncomeTerm's say
    their loading stays off, as it reads the count against `sel_lapse_ref = 1.0`.
  - *Finding 2* (`d5319b1`). A Cancer case reads `mort_rate` with `net_of_cancer` on, set
    in the case's new `settings`, and its bound is `1.0 - cancer_death_share`, 0.72: §6.7
    caps first and scales after. `capped` takes a function of the model and the point; a
    premise with no point reads a Reference, and holds the share above 0; the ids name a
    case's settings. 51 tests where there were 48.
  - *Finding 3* (this record, *What exists now*, and the caps test's docstring in
    `d5319b1`): a bound that is not a literal, put second, loses a NaN in the bound, Term's
    `decline_max` and LTC's `pols_if(t)`. The refusal of a non-finite `decline_max` goes to
    M1, the orchestrator's carry.
  - *Finding 4* (`d5319b1`, and this record, corrected above): the clamps keep S's order
    because no order of their cap keeps every NaN: a NaN in the clamped value is lost at
    the floor either way, a NaN cap is kept in S's order alone, and FXWholeLife's NaN floor
    reaches the cap, which returns it (the review's X1). The old text said the cap's order
    showed in no value.
  - *Finding 5* (`d5319b1`, and this record, corrected above): in S's order IncomeTerm's
    living-needs cap pays `ln_cap` for a NaN gross (X9), and the floor would pay 0 with the
    cap second. The sentence was in the caps test's docstring and this record; no S
    model's docstring carries it, so no model file and no autodoc page changed.
  - *Finding 6* (`3ec9c8d`): the nine technical notes' cell tables start the count from
    `pols_if_init()`, in the state tables and in Term's, WholeLife's and FXWholeLife's
    notation tables, Endowment's `pols_if_pay(0)` and Cancer's `pols_healthy(0)` with them;
    the five models whose cell is new list `pols_if_init()` in their state tables. The
    worked traces keep their 1.
  - *Finding 7*, the plan's stale statements of the count (H1, §6.1, §6.2, §6.5 and
    §6.6), was the orchestrator's. They are corrected with this record, and §6's
    introduction now says what item 0 changed in S, the caps and the count.
  - *The note* (`7084032`): Medical's `_sandbox` and IncomeTerm's `model_copy` check that
    the model reads its inputs from `tmp_path`, as the three rewritten swap tests do, and
    close it and fail if not.
- *The faults, re-run* with the review's runner and edits (B1 and B2 the same fault on the
  helpers' new line), each on a scratch copy of the final tree, each failing:
  - A1 and A2: the caps test's
    `test_a_product_past_its_bound_is_capped_at_the_float_bound[Cancer_JP_S-mort_be_factor-net_of_cancer]`;
  - D1, D4, D5, D9, D10, C1, C4 and C6: their module's
    `test_the_count_in_force_at_issue_is_the_model_point_column`;
  - D2 and D3: Cancer's and Medical's
    `test_the_count_scales_with_the_selective_lapse_loading_on`;
  - B1: `test_pitfall_the_ledgers_are_live_though_they_read_zero`, and B2:
    `test_selective_lapsation_is_off_in_the_base_run_and_works_when_switched_on`, each its
    module's first test to take a copy, before any file is written beside the model.

  Item 0's own twenty count faults fail the rewritten tests too.
- *The gate on the final tree*, `7084032`:
  - No sweep: the rework changes no S model and no input file.
  - jplib's suite: 1,177 passed and 31 skipped in 441 s, peak RSS 1,656 MB, at a load of
    1.5 from other agents. The five new are the caps test's three and the two loading
    tests.
  - `doccheck.py`: 549 pages, 0 warnings or errors, 222 s, peak RSS 1,467 MB.
  - `gen_scaffolding.py lifelib/libraries/jplib --dry-run`: 0 files.
    `check_sec_harness.py`: exit 0, each copy agreeing over 149 statements as before.

**Carried into M1 and after.**
- S's count chains start from the column, but five places in S still count one policy
  issued, right at the shipped 1.0 and wrong at another count: Term's and IncomeTerm's
  selective-lapsation loading reads the count against `sel_lapse_ref = 1.0`; LTC's
  `lapse_cum` sums counts as a share of the issued cohort; and LTC's and Cancer's
  acquisition expense and initial commission are charged once, not per policy issued. The
  §6 notes give SEC the count-free forms (`cohort_frac_init`, charges on
  `pols_new_biz(t)`).
- An SEC copy of FXWholeLife reads the count through the cell, the Reference being gone.
- The names rule is held by the commit-time search, not by a test; `names_search.py`
  draws its terms by script and its generic hits are listed above.
- `test_mortality_caps_jp.py` covers S models only (`is_sec`); an SEC model's caps are its
  own module's tests.
- *From the review.* A non-finite `decline_max`, which Term's decline now passes uncapped,
  is refused in M1 (finding 3, the orchestrator's carry). Annuity's payout count still
  reads a NaN payout mortality as certain death after the guarantee, at `pols_if`'s floor
  (the review's X11), which §6.9 gives to Annuity's E step. §6.1 now names the refusal of
  a non-finite `decline_max`.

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
- **Settled by Term's E step** (*Record — M1*, its review and rework), for every later
  product:
  - *A share of the issued cohort* that a per-policy value reads is a chain of its own,
    opened from a per-issued column (`cohort_frac_init`) and holding no count, as Term's
    `cohort_frac(t)` is. It is never a ratio to the count: the ratio moved Term's mortality
    by an ulp in 1,426 of 5,940 months under T4's 2.5× and divides by zero at a count of
    0.
  - *A pool or pipeline of lapses awaiting reinstatement is carried twice,* neither
    dividing: counted as the policies are, which the count reads with no factor and T4
    scales, and per policy issued, which the share reads and T4 leaves alone. A point in
    cover can count 0 and still hold lapses to take back, which a pool written per policy
    in force loses. This list said "per policy in force" from M1 until M15's review found
    IncomeTerm losing them (finding 1), as *Record — M1*'s *Carried* list foresaw.
    IncomeTerm's pipeline takes the form from M15's rework, and Term's pool from a Term step
    after M16 (§7).
  - *A bound written second* that is not a literal is refused when not finite, outside
    every chain cell, as Term's `decline_max` is in `proj_len()`.
  - *SEC refuses a point the contract does not issue.* A menu or a code set is a literal
    set in `Data`. A bound a test variant must move is a lower-case Reference, refused in
    `proj_len()`, which the variant's fixture moves: Term's `term_y_max`.
  - *A value a later cell divides by is refused at 0* by name: Term's premium of the term
    under way.
  - *A check whose residual rounds on the count* takes its tolerance times
    `max(policy_count(), 1)`, uslib's form.
  - *Each E step gives its spec's `c4_also`.* The conventions ask every SEC model for one,
    and hold a module's C4 calls from the step that moves it to EC.
  - *No cell a recursive chain recurses through formats a refusal.* From M1's rework a test
    holds the formatted raises. From M2, uklib's whole test holds the string constants too,
    since the C step makes the timing codes ints.
- **Settled by Term's C step** (*Record — M2*, its review and rework), for every later
  C step. The record's *Carried into later products* list, item by item, binds as well.
  - *Every int Reference is a computation parameter or a bound.* A float set on a compiled
    int Reference is truncated as it is set.
    - A parameter that a non-whole value would change without a word ships as a float. It
      is refused when not whole in both engines, its message printing the float, as
      Term's `reinstate_window`, 3.0, is.
    - Where its loops need an integer they count to it.
    - Where an `int` of a double must stay, the cell and the page note it (*No Python call
      kept*).
    - A bound that only refusals read stays an int, and the page says to set it whole.
  - *A lookup an input keys reads its table, not a cache.* A cache is sized from the
    contract, and an input's key need not lie inside it. A compiled C4 case holds a key
    past the cache, as Term's male premium anchor at (20, 61) does.
  - *mx2cy sizes a cache by its parameter's name,* so a parameter whose range differs takes
    a name of its own: Term's pool lag, `lag`, not the term index's `k`.
  - *Each padded reader is refused at both ends,* a point holding fewer lags than the
    width among them, and every int64 column's `2**53` bound is tested at exactly
    `2**53`.
  - *The C step changes Python 3.11's T1.* A Neumaier loop parts from 3.11's left-to-right
    `sum`. So each C step runs the conventions' and its guarded tests on 3.11. It floors,
    under `if not SUM_COMPENSATES`, each residual that rounds about zero, measured and
    named, and the conventions hold each floor to 3.11.
  - *"A total's order" stays a fault to inject.* A compensated sum's order did not show on
    Term's terms, positive and alike in size, where the loop rounds as `math.fsum` does.
    Cancellation, or terms of widely different sizes, can show it.
  - *Memory, stack and time.*
    - Term's compiled shard peaks at about 4 GB here. A longer frame or a larger grid lowers
      `C4_CHUNK` before nearing a CI runner's 7 GB.
    - Term's chains run on 192 KiB here; the guide on CI's Ubuntu legs is 384 to 576 KiB,
      against the 1 MiB asserted. `STACK_KIB` holds 768 to bracket it. Each C step reads
      the bracket from the `cython_jp` legs once a dispatched run exists.
    - The default module stays within J6's five minutes, measured alone, its representation
      section in seconds, as Term's is.
- **Settled by Medical's E step** (*Record — M9*, its review and rework), for every later
  product, and for those built before it through the steps §7 holds:
  - *Every check is held to fail a residual that is not a number,* as USLIB-SEC-PLAN.md
    §7.1's *Precised at M3* (item 11) asks and uklib's CI module tests: an input that makes
    the residuals NaN refuses every check by name, and each residual replaced by NaN, at the
    first and at the last index of its check's own range, makes its check False. Every
    `max` or `min` a residual takes is written value first, so that a NaN reaches the check.
    Term, IncomeTerm, WholeLife (its roll-forward aside) and Medical were built without the
    tests. Medical's rework adds them, WholeLife's rework and M16 add theirs, and Term's
    come with *Term's pool* (§7).
  - *A ledger that would outrun its cap is refused at its inputs,* by a bound stated on the
    References and the tables alone, as Medical's `adv_freq`, at most 12, and its loading,
    through `Data.inc_rate_max`, are.
  - *A menu a binding variant must leave* is held by References in `proj_len()`, not by a
    literal set in `Data`, each refused by name unless whole, and the variants are read on a
    second model, as Medical's aggregate limit is.
  - *C2 freezes a path only where the shipped References bind it.* The fingerprint projects
    the committed rows at the shipped References, so a `derived_refs` row, which may set
    several References at once, is read at a month where its path binds at them: one row for
    each path a ledger decides.
  - *Each threshold is tested at equality and one float past it* (`math.nextafter`):
    `Data`'s ranges, the caps, flagged or not, and the Reference domains, with infinity
    beside NaN among the default run's cases. Where pandas' default parser cannot read the
    float back, the test takes the first it can, and says so.
  - *Every chassis's frame is bounded by the bound its caches are sized from:* a Reference
    that lengthens cover is refused past it, as Medical's `teiki_expiry_age` is past
    `omega_age_max + 1`.
  - *Rates are read in cover alone,* by the reports and the checks as well as the cells.
  - *The every-state test runs on each set of inputs on which the states differ,* and on no
    set whose states another set repeats.
- **Settled by WholeLife's E step** (*Record — M3*, its review and rework), for every later
  product:
  - *A Reference every point reads is held on every point.* Not finite, it is refused on
    every point, its range on the points that read it as a rate, as WholeLife's `i_loan`
    is; `REFERENCE_READERS` says which points read each.
  - *A balance carried in is held to the test its being in force records,* to a cent,
    naming it: an APL cohort's year-opening balance and advance within the value its last
    test ran on; a draw within the elected share of the value it was drawn against, under
    every cap, the cap it was drawn under being history no Reference gives.
  - *A floor no accepted input reaches* has its inputs bounded where only an input no
    history took would reach it, as WholeLife's basis rates are held to 0 or more, and is
    held by a test that sets the cell it floors so as to reach it, on a model read for the
    test (`sum_assured_at` put to 0).
  - *Each refusal's message is asserted whole,* its values computed from the edited row.
  - *A tolerance scaled by a count is tested where the counts part:* T4 takes a row whose
    payers have left beside the cohorts it carries.
  - *On an annual chassis, the full grid's every-state test restates at months 11, 0 and 1
    of each policy year,* where every rule's outcome changes, not at every month: WholeLife's
    took 2 min 54 s where every month took 30 min.
  - *A module's models are scoped to classes, each fixture releasing its points as it
    closes,* since pytest holds a fixture's value through its teardown: WholeLife's default
    run peaks at 2.77 GiB this way, where it peaked at 5.36 GiB holding every model to the
    module's end.
- **Settled by IncomeTerm's C step** (*Record — M16*, its review and rework), for every later
  C step:
  - *The sample can hide a spec's size.* mx2cy raises a size to the largest argument the
    sample passes, plus one, so where the sample reaches a cache's last index a size one
    too small builds the shipped model, which C4 cannot see. The spec's derivation test
    holds every size, the inner widths among them, and a size fault is injected where the
    sample does not reach.
  - *Each Reference a refusal prints has a refused case written as an int.* The compiled
    model holds it as a C double and prints it as `float()` does, so a refusal printing
    one as set passes every float case.
  - *A domain chosen is said to be chosen.* A Reference refused past USLIB-SEC-PLAN.md
    §7.8's "no real result", as `reinst_int_rate` at or below −1 is, says so in its
    docstring, the page and the record.
  - *C6 is measured with each engine's run starting below a load of 2,* as the tool's own
    line reports; a run that starts above is set aside and run again.
  - *The stack is measured where each head's chain runs deepest,* at the end of cover as
    well as of the frame where a chain changes past cover, each bisected.
- **Decided at the reviews of M10, M4 and Term's pool** (2026-12-01; *Record — M10*, *Record —
  M4* and *Record — Term's pool*, their reworks open at the pause), for those reworks and
  every later step:
  - *A Reference every point reads is held alike on every point.* Where any point refuses a
    value, every point refuses it. A non-finite value no point refuses either changes no
    number on a committed point or fails a check there, and one test over every committed
    point holds it. It is refused instead, by name on every point, wherever a cap, floor or
    switch would read it as another value (an infinity a cap absorbs, NaN read as no cap or
    a switch read as on), wherever it would make a check vacuous (a tolerance at +inf), and
    wherever its refusal could not be formed (a bound's `int()` of an infinity). NaN sent
    through a Reference stays the route of the cap and NaN-input tests, as uslib's cap tests
    send theirs through `mort_ae_factor`. This restates the first item of *Settled by
    WholeLife's E step*, which Term's pool review found read two ways.
  - *The deepest chain lies on the longest frame `proj_len()` admits on each shape,* not on
    the committed points' longest: Medical's on a 定期 point renewing yearly to 119, 312 KiB;
    WholeLife's on a 終身払 row whose earliest cohort lives to the end, 280 KiB. The stack and
    cold-depth tests run it.
  - *A refusal naming its point is held in modelx on an extract whose labels are not
    positions.* The compiled refusal test compares two engines running one source, and the
    committed tables' labels are their positions plus one, so neither sees `idx + 1` for
    `point_id()`. T5's malformed-table fixture is relabelled so, and `Data`'s refusals are
    held by default.
  - *A table `Data` accepts out of order is read out of order by a test* wherever a scan's
    result depends on its rows' order.
  - *A compensated sum's order can show on terms of 0 or more* (1, 2⁻⁵³, 2⁻¹⁰⁶, 2⁻¹⁰⁶). Where
    an accepted input makes a sum's or a total's order show, a test holds one such row
    against S's order; and each compensated sum is held on a row where a plain sum parts,
    asserted sum by sum.
  - *`C4_CHUNK` counts both processes,* the pytest process and its child each holding a chunk
    at once.
  - *A refusal ending in a bound's number is asserted whole,* each bound with a whole-float
    case: a substring passes the float printed as set.
  - *M22's finite-base half is held* by a NaN and an infinite expense inflation in the
    NaN-input test and +inf in the overflow test.
  - *An input that lengthens cover is bounded by a Reference at the E step,* a table's
    terminal age among them, as Medical's E step bounded its table: *Settled by Medical's E
    step*'s "a Reference that lengthens cover" extends to any input that does. WholeLife sets
    `omega_age_max` at its C step, narrowing E's domain (*Record — M4*); FXWholeLife, Cancer,
    LTC and Annuity set theirs at their E steps.
  - *Two columns describing the same lives,* counted and per policy issued, are held to one
    count issued per point: Term's pool, IncomeTerm's pipeline.
  - *A tolerance scaled by a count counts every count its residual's terms carry:* Term's
    four checks scale by `max(policy_count() + pols_lapse_pool(t_entry()), 1)` since its pool
    step, where *Settled by Term's E step* writes `max(policy_count(), 1)`; IncomeTerm's take
    its streams.
  - *The page's block snippet runs over positions at EC,*
    `range(len(model.Data.model_point_table()))`, since `Projection` is keyed by `idx`.
  - *One C6 bench runs at a time on the machine,* across the streams: benches run together
    push each other's engine starts past 2.
- **Decided at the review of M5** (2026-12-06; *Record — M5*), for every later step:
  - *A Reference any point reads, every point or some, is refused by name on every point
    when it is not a finite number,* first in `proj_len()`, in W1's shape; its range stays
    on the points that read it as a rate. This widens the first item of *Decided at the
    reviews of M10, M4 and Term's pool*, so that a setting's answer does not hang on the
    extract: Endowment's bounds, `i_loan_max` and the dynamic surrender's two. WholeLife's
    `i_loan_max`, decided outside W1 at M4, is carried to the Close (M19).
  - *History a point carries is held where today's References would not rebuild it:* each
    carried balance asserted by value, and each history test reading S at References other
    than today's, so that a model rebuilding the history from them fails.
  - *Each floor and cap of a value, written value first, is held by a row sending it a
    NaN* through the cell or Reference that feeds it, on a point whose counts stay finite,
    asking the floor's cell or the claim it feeds. A row whose NaN reaches the claim
    another way holds nothing of the order.
  - *A compensated sum's order is searched for on rows of the test's own making,* not on
    the committed points alone: Endowment's claims total showed it on none of its 24
    points, and on an accepted row with two kinds near 2⁻¹⁰⁶ of the total beside a
    rounding tie (`TINY_ROW`).
  - *The longest frame `proj_len()` admits counts a table carried past its shipped ages*
    where a Reference, not the table, bounds the term: Endowment's 60-year term from issue
    at 6, 840 months on the table carried to 65.
- **Decided at the review of M11** (2026-12-07; *Record — M11*), for every later step:
  - *A state refused past a cap its check holds is refused past half the check's
    tolerance,* the other half bounding the rounding the frame can add to it, so that a
    state the frame accepts closes its check in every month: Cancer's two ledgers, whose
    dilution adds at most 1,308 × 2⁻⁵² of each over the longest frame. The bound is stated
    with the caps it holds for, and the edge cases assert the check over the whole frame.
  - *A bound on a computed value takes each path in its cell's own order,* so that it is
    the largest value the cell can take, float for float, its edge found float by float:
    Cancer's incidence, `(r × sf) / 12`, and its in-situ rate, `(s × (r × sf)) / 12`.
  - *A clamp rewritten to keep a NaN keeps S's operands where the value is a number:*
    Cancer's draws take their room where it is NaN, else S's `min(p, room)`, so that every
    other draw is S's float, a zero's sign among them.
  - *A refusal decided first is held first,* each case setting a later refusal's input at
    fault too: Cancer's seven not-finite refusals, each read with the issue age past its
    bound.
  - *A default run that J6's five minutes would cut by a kind of case stands past it,* the
    cuts that keep every kind taken first: Cancer's committed sweep, its held test over
    every committed point and T2's core at its asserted reach stay in the default run, and
    its record says what each further cut would save.
- **Decided at the review of M6** (2026-12-07; *Record — M6*), for every later step:
  - *A label of a life a cell lacks reads the blank, and the cells a formula reads raise.*
    C5's label check holds each label to its point's column on every point, a raise a
    fault and a blank the label's value (R17, as uslib's M23 precised it, as
    `SPIA_US_SEC`'s `sex(2)`): Endowment's `ph_sex()` reads the blank on the endowment
    cell, where S's raises, and `ph_sex_code()` and `ph_issue_age()` raise S's constant
    message there, compared raise with raise. The rules test's exemption names the raising
    cells.
  - *A sum over a table's rows runs in S's order, the rows', where a step tables them by
    key:* a model sorts rows to place a value, never to sum one, and the out-of-order test
    reads the table against S read the same way, not against the model's own output, on
    terms where the order shows, made by the test where the shipped tables show none:
    Endowment's staged running total and its 学資 EPV. These are the two order rules of
    *Decided at the reviews of M10, M4 and Term's pool*, met where a table becomes an
    array.
  - *A padded array's one reader refuses where S's lookup raised, after the branches the
    lookup came after* (R7): by name in modelx, and compiled by the `IndexError` a negative
    key raises first, which the compiled-only calls list. Endowment's default rate before
    issue returned 0 until the review.
- **Decided at the review of M7** (2026-12-08; *Record — M7*), for every later step:
  - *A Reference that a whole kind of point never reads is refused by name on every point
    when it is not a finite number,* whatever check it would fail where it is read: left
    unrefused, every extract of that kind takes it without a word, the dependence on the
    extract the first item of *Decided at the review of M5* names. A Reference held
    instead, accepted and failing a check on every point it reaches, is one every point
    reads, its answer hanging on the extract only where a frame ends before its first use:
    FXWholeLife's four commission rates, each read by one shape alone, are refused, and its
    three expenses and its inflation held.
  - *Each cell that reads a history column is held by value* (K14; the second item of
    *Decided at the review of M5*): a test asserting one reader leaves another free to
    rebuild the column from today's References. FXWholeLife's yen paid at issue is read by
    the 目標額 and by the dynamic surrender, and its K14 test asserts both.
  - *T6's drift floor is carried to the Close (M19),* for the owner: the shared harness's
    absolute floor of 1e-12 let a drift of 1e-9 pass on a count of 5.79e-4 at M7, which the
    fingerprint caught, and a floor relative to each column's magnitude belongs in uslib's
    harness first, reaching jplib's through `check_sec_harness.py`.
- **Decided at the review of M12** (2026-12-08; *Record — M12*), for every later step:
  - *An int Reference is refused by name in modelx when it is not whole,* printing
    `float()` of it: compiled, a `long long` cuts a fraction as it is set, and the engines
    would part. `UNHELD` holds each cut, and the compiled refusal test holds `UNHELD` to
    exactly the values of an int Reference its cases leave out. Cancer's
    `future_horizon_mth` was the one its modelx read as a fraction, and `Data` now refuses
    it, as `CI_UK_SEC`'s does; Term, IncomeTerm, WholeLife, Endowment and Medical, whose
    horizons modelx reads so too, carry the refusal to the Close (M19), and FXWholeLife to
    its C step (M8).
  - *A label raises on no table `Data` accepts, and returns S's value of its column there*
    (R17; *Decided at the review of M6*). Cancer's `policy_id` raised on ids `Data` took as
    numbers or blanks until the review. It returns `str()` of its column again, as S's
    does; `Data` refuses an id that is not text, since C5's label check cannot hold `str()`
    of a number or a blank; and `spec_sec.py` declares the label `object`, through
    modelx-cython's per-cell `return_type`, since C3 lets a label compile to `str` only
    where its own formula refuses. Endowment's `policy_id` is carried to the Close (M19).
  - *A reader's own refusal is held by asking the reader,* at an index the frame would
    read, and a cell that opens on it, in modelx by default and compiled: a report or
    `proj_len()` asks the frame first, and holds nothing of the reader's own call. Cancer's
    `pols_locked_init` without its `proj_len()` passed the C step's tests.
  - *A C step lands before the owner's dispatched `cython_jp` run where its deepest chain,
    measured here, stays inside 1 MiB at uklib's widest CI factor, 3.2,* 320 KiB or less:
    Cancer's 240 KiB, as Medical's 312 KiB did by decision.
  - *"No number moved" is said of the frames `proj_len()` accepts,* and a step names each
    cell that moved at a setting it refuses, called on its own past the frame's check:
    Cancer's `mort_rate` at a NaN, infinite or −0.5 `mort_age_offset`, and its residual on
    a point holding no locked cohort.
  - *A switch S ships as a bool ships as 0.0 at the C step,* as Term's pool step made
    `mort_age_shift` a float and M12 Cancer's three: compiled, a `bint` reads NaN, 2 and
    0.5 as on, where modelx refuses each by name.
- **Decided at the review of M8** (2026-12-10; *Record — M8*), for every later step:
  - *No array is sized by a key a file gives,* unless `Data` refuses the gaps that would let
    one key stretch it and pads nothing below the first key. A step function's table is
    sized by the last index a frame reads, derived from the References, as `FIA_US_SEC`'s
    `read_last_mth` sizes its scenarios, and a row past it is held nowhere: FXWholeLife's
    path array, sized by the file's last month, raised an unnamed `MemoryError` at a month
    E projects. Its rework holds the paths to a `read_last_mth` of its own, and
    `proj_len()` refuses a frame that would read a move past it, which `FIA_US_SEC` does
    not: a horizon raised with `read_last_mth` left as it is would otherwise read the level
    held there where S reads the path's. Every jplib SEC model's mortality array is padded
    from age 0 to the table's last age, so that `Data.mort_table_array()` asked alone runs
    out of memory on a table moved by `2**40`, which every frame refuses by name first. The
    Close (M19) sizes each from the table's first age or bounds that age by the contract,
    no number moving.
  - *M2's rule on the tables' keys is held key by key* (*Record — M2*, *Carried*): a case
    of each int key at `2**53` among the module's unreadable tables, and each gap found
    from the sorted keys held, as WholeLife's `Data` finds it, never by a range over the
    table's extent, which runs out of memory at a far key in both engines. The Close (M19)
    adds the cases earlier steps lack: WholeLife's mortality age and lapse policy year at
    `2**53`, and its APL cohorts' `s` and Term's lapse pool's `lag`, tested at 1e19 alone.
  - *A compiled loop or reader is held where its edges show,* not only on the committed
    points: a total's compensation at an infinite total, and its last term at an exit in
    the frame's last month; a step function at and past a last step that moves the level.
    FXWholeLife's exits' total passed every test with its finite guard dropped or a month
    short, and `fx_rate` with a read a month short of the path's last.
  - *A page compares its C6 figures with another model's only where both were timed on one
    machine,* in alternating runs: FXWholeLife's page divided its times by WholeLife's from
    another CPU, and on one machine the ratio was 0.89 to 0.98, not 0.76.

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

Each note follows UKLIB-SEC-PLAN.md §6's form: what S does today, what E needs (the opening
state, the rebase of every policy month read as `t`, the inputs' clocks, counts and caps, the
splice months), and what C needs. **S**, **M** and **L** are small, medium and large, as
there. Each was written from an analysis of its S model before any SEC code existed, and ends
with that analysis's measurements; each E step's record says where the build departed from it.

M0 item 0 then changed S, moving no number (*Record — M0 item 0*):
- *The caps.* Where a note gives S's cap as `min(1.0, …)`, S now writes `min(…, 1.0)`, and SEC
  copies it. That covers every mortality, morbidity and incidence cap, the lapse caps,
  WholeLife's spike, Endowment's default and waived surrender, Term's decline and LTC's
  dementia ledger. A NaN in the capped value now stays NaN. A NaN in a bound that is not a
  literal is lost: Term's `decline_max`, which SEC refuses (§6.1). LTC's ledger is bound by
  `pols_if(t)`, which only an input SEC refuses can make NaN.
- *What keeps S's order.* The dynamic-lapse clamps `min(cap, max(floor, …))`, the floors and
  IncomeTerm's living-needs payout. No order of a clamp's cap keeps every NaN: a NaN in the
  value is lost at the floor either way, a NaN cap is kept in S's order alone, and
  FXWholeLife's NaN floor reaches the cap. So SEC refuses the non-finite input (§4).
- *The count issued.* It is the column `pols_if_init`, 1.0 on every point, read by a
  `pols_if_init()` cell in all nine (§9 item 14). FXWholeLife's Reference is gone.

| Model | S clock today | In force in S | E | C | The crux |
|---|---|---|---|---|---|
| Term | policy, from issue | — | M | M | the premium of the term under way as history; the 復活 pool as a companion, on or off |
| IncomeTerm | policy, past expiry by the guarantee | — | M | M | streams in payment: one column to expiry, a companion past it |
| WholeLife | policy | — | L | M | the 自動振替貸付 cohorts, a companion the point sizes; the basis per point |
| Endowment | policy | — | M | M | the waived strand, a second count; the basis per point; the option names |
| FXWholeLife | policy; FX path by policy year | — | L | M | the account value's ratchet; the FX path onto the valuation clock; a chain of five cells a month |
| Medical | policy | — | M | M | the limits used, as history no shipped point binds |
| Cancer | policy | — | M | L | the locked pipeline behind the 24-month repeat; a frame to the terminal age |
| LTC | policy | — | M | M | the annuities in payment by cohort; S's terminating cohort counted twice |
| Annuity | policy, deferral then payout | — | L | M | two phases' opening states; the basis per point |

### 6.1 Term life (定期保険) — `Term_JP_SEC` (E: M, C: M)

*Today:* policy clock, `duration(t) = t // 12`, frame `0 .. proj_len() - 1` from issue: `12 N`,
`N = renew_ceiling - issue_age`, on a 年満了 更新型 point, which renews every `term_y` years to
attained age 80; `12 n` on a 歳満了 one; `12 min(N, n)` under `contract_boundary = current_term`.
All nine points are new business (600, 600, 300, 540, 120, 180, 360, 720 and 180 months). S has
no in-force mechanism: no `duration_inforce`, no `proj_start()`, and no `*_init` column but the
count issued, `pols_if_init`, 1.0 on every point. Instead, a scratch E prototype (S read and
rewritten in memory) restated S's points and four variants at up to 31 months each, every switch
that ships off on. Carrying the four states below, it reproduced S from the restated month on
338 rows to 9.9e-15 (3.1e-12 on `net_cf`). Each state dropped still passes all five of S's
checks. Without the waived share, point 7's premiums run 0.40 to 1.61 % high. Without the pool,
point 8's in-force runs up to 2.9 % low and its premiums 2.2 to 2.8 % low, and every point
publishes an empty pool at `t = 0`. Without the cohort's share, at λ = 0.25, point 1's deaths
run 0.4 to 12.1 % low. And S recomputes the premium of the term under way from today's tables,
which no splice can see (K14).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: the start of month 0, after month `d - 1`'s reinstatements.
- `premium_mth_pp_init`, history (b): the monthly premium of the 保険期間 under way, in whole
  yen. It is fixed at the term's start at the scale then in force (at issue for term 1 and every
  歳満了 point), and rate cards are repriced ([S10] holds one). S recomputes it from today's
  `prem_rate_table.csv`, and every unpublished cell (male 60 and 70, every female cell but 30)
  from today's `mort_table.csv` through `qbar`. It takes DIA's frozen-weight shape: present only
  where the term began before the valuation month. It is blank on new business and in a term's
  first month, whose renewal is the projection's first event at today's scale (uklib's decided
  instant). `premium_mth_pp`, `prem_pp`, `prem_due_pp`, the living-needs payout and
  `check_prem_level_resid` read it to the term's end, and the decline's jump divides by it. Its
  K14 test carries ¥1,900 at `d = 130` against S's ¥1,823. That term's premiums rise 4.22 %, and
  the next elastic decline (β = 1) moves from 0.3236 to 0.3105.
- `wop_waived_frac_init` (a): S's `u(d)`, 0 where the waiver is off. The 180-day test sits in
  the trigger, so there is no deferral pipeline.
- `cohort_frac_init` (a): the issued cohort's share in force, S's `pols_if(d)` on its one policy,
  and 1 on new business. `sel_lapse_factor` reads S's *count* against `sel_lapse_ref = 1.0`,
  which is right only while a point counts one issued policy. SEC reads `cohort_frac_init *
  pols_if(t) / policy_count()`, count-free for T4, and needs another form at a `policy_count` of
  0. `IncomeTerm_JP_S` has the same form.
- **The 復活 pool** (c), the crux. Lapses stay reinstatable for `W = 12 reinstate_window` = 36
  months, and `pols_lapse_pool` and `pols_lapse_expire` look back that far. The companion is
  `lapse_pool_sec.csv`, keyed `(point_id, lag)`, with lags 1 to `min(W, d)` in IUL's ladder
  shape. Each lag holds its vintage's lives still in the window, `L(d - k)(1 - rho_m)^(k - 1)`
  per policy in force, measured at the instant, not at incidence (uklib's M1); vintage `k`
  expires at `t = W - k`. Every point in force carries it, the module on or off: S tracks the
  pool either way, `result_pols()` publishes it, and `check_lapse_pool` closes it. Its length is
  a `Projection` Reference's (36; 60 at a five-year window), which `Data` cannot read, so
  `proj_len()` checks the count and the last lag.
- (d), derivable: the term index, start age and length, future premiums at today's scale, and
  the payment and decline months. The issue premium `comm_init_pp()` reads needs no column,
  being charged on new business alone with no clawback. The suicide and contestability clocks
  and the 復活 arrears are not monetized.

*E — rebase* (R1a), 22 sites:
- *Frame,* through `end_mth()`, S's frame from issue: `proj_len()`, the bounds in `pols_if`,
  `pols_if_at` and `prem_due_pp`, `decline_rate`'s `t >= proj_len() - 1`, and `ln_available`'s
  `t < proj_len() - 12`. Under `current_term` the frame is the term in force at the valuation
  date, `12 min(N, k0 n)`, read from `duration_mth_init()`. S has a twin for it only in the
  first term. A prototype row in force at 130 matched S's ceiling run in every column but the
  last row's decline, which `current_term` does not take, so the generator writes no later-term
  row as a twin.
- *Clock:* `duration(t)`, feeding `policy_year`, `age` and `term_index`; `decline_rate`'s
  `(t + 1) % term_months()`; `prem_due_pp`'s `t % p`, on the issue clock; `comm_new_term`'s
  first month of term `k`; renewal commission's `t >= 12`; acquisition and initial commission
  at `t == 0`; `comm_init_pp()`'s `prem_pp(0)`, which becomes a term-keyed
  `premium_mth_pp_k(1)` as uslib's `_py` cells are; and the inflation exponent.
- *Bases:* `pols_if` at `t == 0`, `wop_waived_frac` at `t <= 0`, and `check_prem_level_resid`'s
  `t <= 0`. The pool's `range(max(0, t - W), t)` and the expiry's `s < 0` reach the companion.
- *Counts:* `check_pols_roll_fwd_resid` reads `pols_if(t + 1)`, which holds month `t + 1`'s new
  business. The prototype's future rows failed until it read `pols_if_at(t + 1, BEF_NB)`. And
  `sel_lapse_factor`'s count.

The seven `range(proj_len())` loops stand. `is_active(t)` guards what S gets wrong before issue.
`lapse_rate` raises at policy year 0, and `mort_rate_at_age` below age 20. `prem_rate_m` reads
term index 0, and `decline_rate` fires at `d = -1`. `term_index`, the premiums, `mort_rate`
and `ln_available` come out wrong. On the ceiling, `prem_rate_m(proj_len())` divides by zero.
S's `pols_if(T)` is the survivors while `pols_if_at(T, ·)` is 0, and S's tests assert both.

*E — inputs, counts and caps.* Only expense inflation moves (D7), from
`(1 + pi)^(policy_year - 1)` to `(1 + pi)^(t // 12)`, and the splice holds it at 0. There is no
discount, interest, FX or index path; `ln_interest_rate` is flat. Mortality (attained age, no
improvement), lapse (policy year) and the premium scale (sex, term start age and length) stay on
the policy clock.

The counts are S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE`, `BEF_DECLINE` and `AFT_DECR`, plus
`BEF_NB`, which takes month `t - 1`'s reinstatements. Acquisition and initial commission go on
`pols_new_biz(t)`. S charges both per policy, so T1 holds at any count. Renewal commission runs
from `duration_mth >= 12`, and `comm_new_term` falls in a renewed term's first month. Nothing is
clawed back.

Mortality is `min(1.0, mort_be_factor × base × sel)`, bound first; SEC writes `min(q, 1.0)`. It
binds on no shipped point: the largest annual `q` is 0.0352, and 0.0467 at λ = 0.25 with the age
shift, so the cap test needs a variant. The decline, `min(decline_max, d0 × jump^β)`, is bound
first too. A NaN jump reads as `decline_max`, and a larger `decline_base` is cut silently (0.6
gives 0.5). SEC puts the value first, as it does in selective lapsation's `max(0.0, 1 -
l/l_ref)`; S has since done so too (M0 item 0). With the bound second a NaN `decline_max` gives
the uncapped decline, so SEC refuses a non-finite one (the review of M0 item 0, finding 3).
Uncapped, and each refused outside [0, 1]: the table lapse rate (past 1, S raises a month later
on that `max`'s complex count), the waiver's incidence and recovery and the reinstatement rate
(complex past 1), and `ln_take_up` (negative death claims). There is no lapse bound to keep.

*Splice months:* 1 (the first vintage), 6 (point 7's half-yearly premium), 11 to 13 (the
anniversary; the annual premium on points 3 and 9), 35 to 37 (the first expiry, a full
companion), 48 (the ultimate lapse), and 119 to 121. That is the first renewal: the decline
reads the column, the price moves at 120, and `comm_new_term` falls. Points 1, 2, 4, 7 and 8
reach it, while point 5 ends at 119 with no decline. Then 239/240, 359/360, 479/480 (point 4's
five-year term), `T - 13` to `T - 11` (the living-needs bar on points 6 and 9) and `T - 1`.
Variants, changing S's columns only: living needs, and the annual and half-yearly modes, on a
年満了 point; the three modules together, on a 歳満了 point too; living needs under
`current_term`; a 20-year term; and the elasticity, selective lapsation, the age shift and
`comm_new_term_rate` switched on.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]`, padded from 0, with a sex code per point.
  `lapse_table` becomes `[policy_year]` with its last year an int cell (S reads
  `tbl.index.max()` per call). `omega_age` is an int per sex. The premium scale is built in
  `Data`: a published flag and value in `[sex, x, m]`, the anchor per sex, and `qbar` for the
  rest. The pool becomes `[idx, lag]`, 36 wide.
- *Decodes:* `sex`; `term_type` and `contract_boundary` to flags; `premium_mode` to
  `prem_mode_months`; the module flags to int64; `policy_term`; and `premium_mth_pp_init` to a
  value and a flag (R8).
- *Codes:* `BEF_NB` 0 to `AFT_DECR` 4; `DEATH` 0, `LIVING_NEEDS` 1, `LAPSE` 2 and `ALL` 3. The
  total is left to right, since at most two kinds are non-zero, and it equals S's `sum` in all
  3,600 months.
- *Sums.* The pool (lags, then vintages, oldest first) and `mort_table_mean` become Neumaier
  loops, held to S by `float.hex`. A plain loop differs in 2,348 of 3,609 pool months and on 11
  of 27 `qbar` keys, and `qbar` feeds a premium rounded by `int(x + 0.5)`. `check_net_cf_resid`
  reads `result_cf()`, a report (R17); written on cells, it is S's bit for bit.
- *Python left in projection cells:* the pandas reads in `mort_rate_at_age`, `lapse_rate`,
  `prem_rate_m`, `policy_fee_m` and `omega_age`; the generators in `claims(t, None)`, `qbar` and
  the pool; and four text accessors. There is no `round`, `math`, keyword call or float
  parameter.
- *Caches,* sized from the contract. `t` takes 12 × (80 − 20) + 120 + 2 = 842, since S's test
  reads `pols_if(n + 1)`. `(t, timing)` and `(t, kind)` take one inner width, 5. `k` takes 7 at
  `term_y >= 10`, the term index 1 to 6, `x` 81, and `(x, m)` 80 × 61, as a term starts at 20
  to 79 and runs 1 to 60 years. (This list gave `k` 8 and `(x, m)` 81 × 61, each one past the
  need, until M2 built them.)
- *Bounds.* S enforces none of the product's (issue age 20 to 65, a 10-year 年満了 term,
  歳満了 expiry at 60, 65, 70 or 80, the ceiling at 80). `proj_len()` refuses each through a
  lower-case Reference, with `2**53` on the int columns. It refuses `sum_assured > ln_cap` up
  front, where S raises only on reaching `ln_amount()`. The bounds stay ints, since only
  refusals read them. The 復活 window, which the pool's loops read, ships as the float 3.0,
  refused when not whole in both engines: compiled as an int, it truncated 2.5 to 2 without
  a word (M2's review, finding 1).
- *Never reached:* `omega_age`. M22's form covers `(1 + pi)^(t // 12)` and `jump^β`.

*S's own defects met:*
- `bool()` reads a blank flag as True (a blank `wop` turns the waiver on: net 38,342 against
  47,255, every check passing), and a blank `q` as certain death.
- No bound is enforced. Issue age 85, or a 歳満了 expiry at the issue age, projects an empty
  frame whose checks pass vacuously; a `term_y` of 0 raises `ZeroDivisionError`; a ceiling of 85
  raises `KeyError`, while 81 projects 612 months.
- The living-needs bar keys on the projection's end: under `current_term` on a 年満了 point it
  bars months 108 to 119 of a contract that renews, where the clause bars only before a
  non-renewable expiry. SEC refuses the combination.
- The payout's six months of premium ignore a renewal inside them, which [S1] charges at the
  renewed rate; no point reaches it.

*Names:* none. A case-insensitive search of every column of the four CSVs covered each
publisher, brand and form or page mark `sources.md` cites, in kana, kanji and Latin.
`provenance` names the IAJ and the LIAJ, public bodies.

*S tests:* `test_inputs_live_beside_the_model` pins the exact CSV set, and
`test_an_input_can_be_swapped_without_touching_formulas` writes `mort_table_doubled.csv` beside
the model (uslib's M1 carried item). Until J5's port, the conventions'
`test_every_csv_beside_the_model_is_actually_read` fails Term_JP_S once SEC CSVs sit beside it,
and an SEC entry fails the `_S`-suffix test and, at EC, the `point_id` test.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13, modelx 0.33.0
and pandas 3.0.5. The load was 0.2 for S's timing and up to 7 later, beside other analyses.

- *S's run.* The read takes 0.27 s, and the nine points through both reports and five checks
  2.96 s: 3,600 rows, every check True. The S module (72 tests) and Term's conventions (50) give
  120 passed and 2 skipped in 53 s.
- *Cold depth,* by modelx's stack trace on a fresh read. S's count chain runs **four cells a
  month**: `pols_if`, then `pols_if_at` at `AFT_DECR`, `BEF_DECLINE` and `BEF_LAPSE`.
  - S's cold `net_cf` runs 2,405 deep on point 1 (600 months), and 2,885 on point 8 (720, the
    longest cover).
  - On point 7 it runs 1,445, and the waiver chain alone 360.
  - Point 8's `pols_lapse_pool(719)` alone runs 2,740, and an ascending `result_cf()` 10.
  - The prototype's `BEF_NB` runs one cell a month. Its cold `net_cf` runs 729 at the longest
    cover issued now, 729 issued at 120 and 728 in force at 1: an overhead of 9, whatever is
    on.
  - Over 1.2 million calls on 60 rows, none was at a negative month or past `proj_len() + 1`.
- *Restatement,* all switches on and inflation at 0: 364 rows of S's nine points and four
  variants. The variants are 101 (年満了, annual, every module), 103 (歳満了, half-yearly, the
  waiver and the pool), 104 (point 4 with every module) and 105 (`current_term` with living
  needs).
  - The 13 twins and 13 future rows, issued at 13, match bit for bit.
  - The 338 rows in force at 1 to 719 match to 9.9e-15 in every report column and state cell,
    and to 3.1e-12 on `net_cf`, over 2.41 million values.
  - The waived share's 1.5e-13 is pandas misreading a 20-digit text, which the harness's
    writer avoids.
  - The premium column is present on 312 rows, and blank on the 26 valued in a renewal month.
- *Each state dropped,* over the remaining frame:

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived share | 7 | 60 / 120 / 240 | premiums +0.40 / +0.80 / +1.61 %; net +2.3 / +3.9 / +7.2 % |
  | pool | 8 | 12 to 600 | premiums −2.2 to −2.8 %; deaths −2.2 to −2.9 %; in force −2.9 % at `t = 36` |
  | pool, module off | 1 | 60 | counts unmoved; pool 100 % off |
  | cohort share (λ = 0.25) | 1 | 12 to 480 | deaths −0.43 to −12.1 %; first month −2.2 to −19 % |

#### Record — M1, done 2026-11-30

Built in three commits on `claude/sharp-galileo-4xqc1l`, as J2 and §7 ask: `Term_JP_S` copied
with only `_name` changed (`fd0bf84`), the enhancement (`19c742b`), and the Phase 1 fingerprint
frozen alone (`b07283d`). One agent built it, injecting 49 faults, all caught. One direction
followed its brief mid-build, from the review of M0 item 0: refuse a non-finite `decline_max`.
A second agent reviewed it, and three commits rework it, on `c763473`, which carries item 0's
rework after the three (*Review and rework*). The rework is not pushed.

| Step | Commits |
|---|---|
| The copy | `fd0bf84` |
| The enhancement | `19c742b` |
| The fingerprint | `b07283d` |
| Review and rework | `e5d044c`, `1ead15a`, `476e953` |

**What exists now.**
- *`Term_JP_SEC` at stage E.*
  - `Projection` keeps all 80 of `Term_JP_S`'s cells: 3 unchanged (`sex`, `horizon_ceiling`,
    `term_start_age`), 37 with a new docstring only, and 40 rewritten. It drops none.
  - It adds 16 cells:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `is_active` and `end_mth`, S's frame from issue, and `pols_new_biz`;
    - the opening state's accessors: `premium_mth_pp_init`, `wop_waived_frac_init`,
      `cohort_frac_init` and `lapse_pool_init(k)`;
    - `premium_held(t)`, where the column's premium is paid, and the term-keyed
      `premium_mth_pp_k(k)` and `prem_rate_m_k(k)`, today's scale for a term, which
      `comm_init_pp()` reads as `premium_mth_pp_k(1)`;
    - `cohort_frac(t)` and `cohort_pool_frac(t)`, the issued cohort's share and its pool,
      a chain of their own (*Departures*).
  - Five lower-case References hold the contract's bounds, which `proj_len()` checks:
    `issue_age_min` 20, `issue_age_max` 65, `term_y_min` and `term_y_max` 10, and
    `renew_ceiling_max` 80 (`e5d044c`). `Data` holds the 歳満了 expiry to the contract's
    menu, 60, 65, 70 or 80, as it holds a code to its set. At `19c742b` the term had a floor
    alone, and the expiry two References, `expiry_age_min` 60 and `expiry_age_max` 80.
  - `Data` keeps S's six cells and adds six: `lapse_pool`, `lapse_pool_count` and
    `lapse_pool_last` for the companion, and `mort_age_first`, `mort_age_last` and
    `lapse_last_year`, which check their tables before a projection cell reads them. It
    reads `model_point_table_sec.csv` and `lapse_pool_sec.csv`, and holds
    `future_horizon_mth`, 120. `model_point_table` checks 14 rules, 13 until the expiry's
    menu (`e5d044c`), and `lapse_pool` six, each naming the points or lines at fault.
- *The opening state* (D6), each column documented in `model-sec.md` with its instant. Each
  is S's state entering month `d`: the start of month 0, after month `d − 1`'s
  reinstatements.
  - `premium_mth_pp_init`, history: the monthly premium of the 保険期間 under way, in whole
    yen above 0 (`e5d044c`; 0 or more at `19c742b`), in DIA's frozen-weight shape. It is present exactly where the term under way began
    before the valuation month, `d > 0` and `d mod 12n ≠ 0`, and blank elsewhere, where
    issue or the month-0 renewal is at today's scale. `premium_mth_pp` reads it to the
    term's end, and through it `prem_pp`, `prem_due_pp`, the living-needs payout, the
    decline's jump and `check_prem_level_resid`.
  - `wop_waived_frac_init`, S's `u(d)`: 0 where the waiver is off, and on a point not yet
    in force.
  - `cohort_frac_init`, S's `pols_if(d)` on its one policy issued: 1 on a point not yet in
    force.
  - `lapse_pool_sec.csv`, keyed `(point_id, lag)`: for each point in force `d` months, lags
    1 to `min(W, d)`, `W` = 36, each `L(d − k)(1 − ρ_m)^(k − 1)` per policy in force,
    measured at the instant. Every point in force carries it, the module on or off.
    `proj_len()` refuses a pool whose count or last lag is not `min(reinstate_window_m(),
    d)`.
- *`model_point_table_sec.csv`*, 18 rows generated from Term's `SecSpec`.
  - S's nine points are twins, every one new business.
  - Eight rows are derived: the anchor cell at 130, a held ¥1,823, and at 120, a renewal at
    the valuation date with the column blank; the waiver point, half-yearly, at 64, a share
    of 0.00426 waived; the reinstatement point at 125, its pool full; point 4 at 485, in its
    five-year final term; point 9 at 170, ten months before its 歳満了 expiry, in the
    living-needs bar; point 5, on `current_term`, at 60; and the anchor in its last covered
    month, 599.
  - One row is future: the waiver point issued at `t = 13`.
  - The pool holds 288 lines, 36 lags on each of the eight derived rows.
  - The names search (*Departures*) finds none in either file.
- *`tests/test_term_life_jp_sec.py`*, 50 tests in the settled forms: T2 on a core of 30
  splices and 7 futures and a full grid of 211 and 25 (`sec_full`), with five variants;
  T3; T4 at 2.5 with every zero-shipped switch on, and a million policies; T5,
  table-driven (56 malformed rows, 17 pool lines, 15 points the contract does not issue, 10
  short pools, 5 living-needs points, 36 module rates, 32 unreadable table lines) with the
  every-state and edges tests; T6; the rules test; the cold-depth bound; K14's history
  tests; the caps and NaN tests; the outside-cover guards; the block, the extract and the
  runner; the committed rows against S; the docstring and RST tests; the core-reach test;
  C4's also; and C2's fingerprint. By default 251 pass and 200 skip; on the full grid
  451 pass. Since the rework, 51 tests: the chain-refusal test added, the core 31 splices,
  T5's malformed rows 63 and its points the contract does not issue 15; 260 pass and 199
  skip by default, and 459 pass on the full grid (*Review and rework*).
- *The rest:*
  - `run_sec.py`, for one point or `--block`, ASCII alone. At E, `--cython` stops with
    `build_sec_cy.py`'s message that the model has no `sample_sec.py`, exit 1.
  - `model-sec.md`, *In-Force Implementation Notes*, with uklib's sections.
  - The registry entry, directly after `Term_JP_S`, stage `"E"`, with its `INPUT_FILES`.
  - The generated pages: `model-sec.md`'s stub and the model's three autodoc pages.
  - jplib's `index.md`: the SEC paragraph after uklib's, Term's row naming `Term_JP_SEC`
    beside S, the time index's SEC sentence, and the files table's rows for
    `model-sec.md`, the SEC inputs, `run_sec.py`, `build_sec_cy.py` (M0's carried item, as
    uklib lists it) and `jp_sec_support.py`.
  - The four conventions entries stay empty, each comment now saying why Term needs none:
    no `EXTRA_POINT_ASSERTIONS` (S has none to carry); not in `CLOSING_POLS_IF` (its
    `pols_if` is BEF_DECR); no `TWIN_FLOORS` (its twins are S's floats in every cell, at
    rtol 0 and atol 0); no `TWIN_FRAME_ENDS` (its frame ends at `end_mth()`, S's).
  - The `sec_jp` job, `sec_uk`'s copy over `[term_life]`: Ubuntu on the full grid with
    docutils, Windows and macOS on the core. M0's job test now holds it to the registry
    instead of skipping, and the wiring test its `needs` and condition.

**Departures and precisions.**
- *The cohort's share is a chain of its own* (§6.1's `cohort_frac_init`). §6.1 has SEC read
  `cohort_frac_init × pols_if(t) / policy_count()`. That ratio, written left to right,
  moves `mort_rate` by an ulp in 1,426 of the committed points' 5,940 months under T4's
  2.5× with its switches on (1,422 written `pols_if(t) / policy_count() ×
  cohort_frac_init`), so that T4 could not hold a per-policy value bit for bit, and it
  divides by zero at a count of 0. The 1,337 this record first gave, and `19c742b`'s
  message still gives, came from an earlier build with the loading alone switched on; it
  is not reproduced (finding 5).
  - `cohort_frac(t)` is S's count recursion on its one policy issued, opened from
    `cohort_frac_init`, its reinstatements out of `cohort_pool_frac(t)`, the pool per policy
    issued.
  - It holds no count: no month differs under the 2.5×, and a point counting 0 loads
    mortality as one counting one. On new business it is S's `pols_if` to the last bit.
  - It costs a second chain, one cell a month, beside the count's.
- *A non-finite `decline_max` is refused* (the coordinator's direction, from the review of
  M0 item 0). Item 0 put S's decline cap bound second, `min(d0 jump^β, decline_max)`, and
  `min(x, nan)` is `x`: at `9eef9a8` a NaN `decline_max` gives `decline_rate(119)` = 0.15,
  uncapped, where `963ffda` gave NaN.
  - SEC keeps the bound second and refuses the bound in `proj_len()`, outside every
    recursive chain. On every 年満了 point, `decline_base` and `decline_max` must be numbers
    from 0 to 1: `not (v >= 0 and v <= 1)` refuses NaN and infinity with the range.
  - T5 accepts 0 and 1 for each, and refuses the float next below 0, the float next above
    1, NaN and infinity.
  - Four faults fail it: `decline_max` dropped from the refusal; the NaN-blind form
    `v < 0 or v > 1`; and a NaN, and an infinite, `decline_max` each let through alone,
    each failing on its own case.
- *C4's also is given at E, and the conventions hold a module's C4 calls from EC.* M0's
  `test_every_c4_comparison_passes_the_model_s_own_also`, copied whole from uklib, where
  every model was at EC when it was written, asked every registered SEC model for an
  `also` and for C4 calls in its module. An E-stage module can have none: a compile test
  there runs in `cython_jp`'s toolchain shard (`cython_shard`) under
  `JPLIB_REQUIRE_CYTHON=1`, and its build fails for want of `sample_sec.py`.
  - Term's spec gives `_term_c4_also` now: the count at every timing and the claims at
    every kind, in every month `t = 0 .. proj_len()`. The full sweep leaves `AFT_DECR`
    unasked in every month, and `BEF_LAPSE` and `BEF_DECLINE` outside cover. Its codes are
    S's strings at E and the int References of the same names at EC (`_code_of`, uklib's).
  - The module's `test_c4_s_also_asks_every_code_in_every_month_and_raises_nothing` holds
    it to the module's own `TIMINGS` and `KINDS`. Three faults fail it or the conventions:
    `AFT_DECR` dropped, the month after the frame dropped, the spec's `also` dropped.
  - The conventions test still asks every SEC model's spec for an `also`, and holds the
    module's calls from the step that moves the model to EC. *The orchestrator decides*
    whether that scope stands, or the E step should ship an unmarked C4 test that skips.
- *The contract's bounds are refused at stage E,* though §6.1 lists them under C, since T5
  asks for them, as uklib's M1 did. The contract's menu is held whole since the rework
  (finding 1, `e5d044c`):
  - the 年満了 term is 10 years, `term_y_min` to `term_y_max`, which the SEC models reading
    T2's 20-year variant raise to 20 (`SPLICE_BOUNDS`). At `19c742b` the term had a floor
    alone, and 15 and 37 projected;
  - the 歳満了 expiry is 60, 65, 70 or 80, held by `Data` as a code is to its set. At
    `19c742b` it was a range of two References, 60 to 80, and 61 and 75 projected;
  - the composite contract stands, so the toolchain test's sizes do (M0's carried item).
- *The living-needs variant under `current_term` is a 歳満了 point* (S point 6). §6.1's
  refusal of living needs on a 年満了 point under `current_term`, whose bar would fall on a
  year the contract renews, leaves no other.
- *The checks' tolerances scale with the count.* The roll-forward, pool and payer checks
  hold `roll_fwd_tol × max(policy_count(), 1)`, and `check_net_cf` `cash_tol × max(·, 1)`:
  their residuals round on that many policies. At a million policies S's tolerances fail
  four checks that close. At one policy or fewer they are S's. `check_prem_level`, per
  policy, keeps S's.
- *T4 holds `net_cf` to its flows' magnitude* (`CANCELLING`). `net_cf` is a difference of
  flows: at point 1, `t = 293`, it is −0.0256, and under the 2.5× it moved 3.47e-12 of
  itself, 2.8e-16 of its largest flow.
- *Outside cover,* every cell S gets wrong before issue or past expiry holds 0, as §6.1
  lists, and so do `result_pols()`'s rate columns, where S's `lapse_rate` raised.
  - `check_net_cf_resid` returns 0 at and past `proj_len()`, where `result_cf()` has no row
    and S raises `KeyError`.
  - `pols_if_at(t, "BEF_NB")` runs to `t = proj_len()`, the survivors whose cover expires,
    as S's `pols_if(T)` does. `BEF_DECR` there is the same survivors, `BEF_NB` plus no new
    business, and the last three timings, `BEF_LAPSE`, `BEF_DECLINE` and `AFT_DECR`, are 0,
    as the model's docstring says (finding 7).
- *No test joins the 3.11 step* (J7). The pool's sums and the claims total are S's own
  `sum` over the same terms, so the twins' bits hold on every Python, and nothing holds a
  hand-compensated total to `sum`. The C step's loops bring the first.
- *J8's convention table.* jplib's `index.md` carries none of its own: it points to uslib's
  shared vocabulary table, whose SEC column covers jplib's models. Its time-index
  paragraph gains uklib's SEC sentence instead, and says `_S` where it said every model.
- *The bare `term_life`.* `tools/build_sec_cy.py` and `tools/bench_sec_cy.py` refuse it now,
  naming `jplib/term_life` and `uslib/term_life`. Nothing in the repository passes it to
  either: their examples, and uslib Term's `model-sec.md` on `bench_sec_cy.py`, name
  `uslib/term_life`. The bare forms left are the library-local `build_sec_cy.py`'s, in its
  usage and uslib Term's `model-sec.md`, which resolve in their own library, and
  USLIB-SEC-PLAN.md's record of a run at its M15, left as recorded.
- *Names.* M0's `names_search.py`, its 72 terms drawn from `term_life/sources.md`
  (publishers, brands, products, document codes, hosts and file stems), finds none in the
  product's six CSVs, the two SEC files among them. A second search of 59 terms written by
  hand, in kana, kanji and Latin, finds none in the two. Both files are ASCII.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13, the load 1 to 2 beside another
agent's work:
- the default module, 251 passed and 200 skipped, takes 3 min 25 s (211 s wall), within
  J6's five minutes, its peak 1.85 to 2.2 GiB over the runs here and the review's (finding
  8);
- the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 451 passed, takes
  6 min 48 s (415 s wall), its peak 2.14 GiB;
- jplib's suite without the SEC modules, 1,208 passed and 19 skipped, takes 6 min 3 s,
  its peak 1.63 GiB, and `doccheck.py`, 553 pages and 0 warnings, 3 min 39 s, its peak
  1.45 GiB, each on the tree `19c742b` commits, which `b07283d` leaves as it is for
  both.

The peaks, near twice uklib Term's 900 MiB, are the session's. Alone, no test passes
0.83 GiB: the every-state test 0.83, T2's core 0.55, T4 0.26. The module-scoped models,
S and SEC as committed and the splice's two, stay open through the run beside each test's
own. `/usr/bin/time` is not on this machine, so each figure is `wait4`'s on the pytest
process.

Every check of the gate is clean on `b07283d`: `gen_sec_points.py --check` and
`gen_sec_fingerprint.py --check` for Term_JP_SEC, the one jplib SEC model;
`check_sec_harness.py`; the scaffolding's dry run, 0 files; the twins against S at rtol 0
and atol 0, no mismatch in 9 points.

Cold, by modelx's stack trace on a fresh read, at the longest cover of each shape, 60 years
from issue at 20, issued now and 120 months on, every module and switch on:
- `net_cf` in the last month runs 9 cells beyond its chain on the 年満了 point and 10 on the
  歳満了 point; the count's `BEF_NB` 6, the cohort's share 6 and the waived share 3;
- all inside Term's 16. `Term_JP_S`'s cold `net_cf` runs 2,885 deep on its 720 months, its
  count four cells a month, as §6.1 measured.

**Faults.** Each fault was injected into a copy of jplib of its own, and each run was held to
the tests meant to catch it. 49 were injected, and all 49 were caught:
- *An opening column ignored* (3): the cohort's share opened at 1, the waived share at 0,
  the count's pool empty. T2 caught each at its first splices.
- *History recomputed from References* (2): the premium of the term under way, and the
  decline's jump divided by today's scale. The K14 premium test caught both.
- *A contractual test on the wrong clock* (7):
  - the payment months, the decline month, renewal commission and new business on `t`
    (T2, T3);
  - inflation on the policy clock, and `current_term`'s frame at the first term (their
    tests);
  - the roll-forward residual reading the count after new business (T3).
- *A bound first* (3): mortality's cap, the decline's cap and the loading's `max`, each
  caught by the NaN test.
- *A refusal removed or misplaced* (12):
  - `decline_max` dropped from `proj_len()`'s refusal; the NaN-blind form; a NaN, and an
    infinite, `decline_max` let through alone (T5's module rates);
  - the issue-age bound, the pool's last lag, a read beyond the mortality table (T5);
  - `Data`'s premium rule, its share rule made NaN-blind, its lag bound and its
    mortality-rate rule (T5's tables);
  - a share of 0, a state S reaches, refused (the every-state test).
- *A chain made two cells a month* (2): the count's and the waived share's, caught by the
  cold-depth test.
- *The count* (4):
  - the cohort's share read as a ratio to the count (T4, an ulp);
  - the checks' tolerances unscaled (a million policies);
  - the survivors dropped at expiry (T2);
  - the initial commission charged on the count at `t = 0`, S's form (its test).
- *The rest* (16):
  - the opening pool's expiry a month off, and the premium scale unrounded (T2);
  - a twin's expense moved (T1, in the conventions);
  - the table's and the pool's values stale (T6);
  - a docstring on the issue clock, and one that does not parse (the docstring tests);
  - `result_pols` without `pols_new_biz` (its test);
  - the runner's block uncompensated, and a currency sign printed (the runner tests);
  - a cell reading a generator column (the extract test);
  - the cohort's pool reading months before the valuation date (the rules test);
  - the lapse rate's outside-cover guard removed (the outside-cover test);
  - C4's also short of `AFT_DECR`, short of the month after the frame, and missing from
    the spec (the also's test and the conventions').

**Carried into the C step and after.**
- *M2, §6.1's C list* as written: arrays, decodes, codes, the Neumaier sums, the caches,
  the Python left in projection cells. Beside it:
  - `cohort_pool_frac`'s sum, the pool's on the share, is a third sum to carry by
    Neumaier loop, held to S by `float.hex` as the count's pool is;
  - with those loops, the first guarded tests join the 3.11 step, by node id (J7);
  - `premium_mth_pp_init` decodes to a value and a flag (R8); `premium_held` stays a
    `bool(...)`;
  - the cohort's chain runs a second chain a month beside the count's, so the C stack at
    the longest cover takes both;
  - the module's C4 tests pass `_term_c4_also`, whose codes become the int References;
    `sample_sec.py`, `spec_sec.py`, the compile tests, the `cython_jp` shard and C6 come
    with them, and `run_sec.py --cython` then runs;
  - `index.md`'s `sample_sec.py`/`spec_sec.py` row; "is to carry" becomes "carries" at the
    close (M19);
  - uklib's `test_no_cell_a_chain_recurses_through_formats_a_refusal` whole, its refusal of
    every string constant in a chain cell included, once the timings and kinds are int
    codes. At E the module holds its other half: a chain cell raises only one exception on
    one string constant and formats no text (finding 3, `1ead15a`).
- *The template, for every later product.*
  - A share of the issued cohort that a per-policy value reads is a chain of its own,
    holding no count, not a ratio to the count: a template rule, the orchestrator decided.
    §6.2's IncomeTerm, whose loading is Term's, and §6.7's and §6.8's notes write the share
    as a ratio, and §6.6's `cohort_frac` is to be said a chain: the plan's, the
    orchestrator's to fix (finding 9). IncomeTerm keeps its pipeline in counts, and a point
    there can count 0 in cover, so its share's opening pipeline needs a column per policy
    issued, or the division comes back.
  - A bound written second is refused when not finite, in `proj_len()`, outside the chain,
    as `decline_max` is.
  - A check whose residual rounds on the count takes its tolerance times the count.
  - Each E step gives its spec's `c4_also`, which the conventions ask of every SEC model.
  - The contract's menu is held whole at E: a term or expiry the contract writes from a set
    is refused outside the set, in `Data` where the set is a column's, in `proj_len()` where
    a Reference bounds it; a variant past it raises the Reference in the test that reads it.
  - A column a later formula divides by is refused at 0 by name, as the premium of the term
    under way is.

**Review and rework.**
- *The review.* A second agent reviewed the three commits of `207d1fc..b07283d` at
  `c763473` against the brief, the plan (§0, §2, §4, §5, §6.1, §7 and M0's records), this
  record and uklib's Term, injecting 36 faults into copies.
  - It re-ran the gate, re-implemented S in plain Python and re-derived every opening
    column and every pool line exactly, compared fourteen restated rows of its own with S
    (196,995 values, the worst 9.9e-14 relative), and every cached value of the twins and
    the committed rows. No number is wrong.
  - Its nine findings: two defects in what the model refuses, one gap in what the tests
    hold, and six in prose, this record and the plan. 33 of its faults were caught, 2
    missed, F07 and F25 under findings 2 and 3, and 1 is equivalent, G23.
- *The decisions* (the orchestrator's, on the builder's four open points):
  - C4's also at E stands, with the conventions holding a module's C4 calls from EC.
  - The cohort's chain stands and becomes a template rule. The plan's §6.2 and §6.6 to
    §6.8 are the orchestrator's to fix (finding 9).
  - The tolerances scaled by `max(policy_count(), 1)` stand.
  - Memory is not a CI finding.
- *How each finding was closed.*
  - *Finding 1* (`e5d044c`). SEC projected points the contract does not write, every
    check true: a 歳満了 expiry of 75 on S point 3 or 61 on point 6, and 年満了 terms of 15
    and 37 years.
    - `Data` refuses a 歳満了 expiry outside {60, 65, 70, 80} by name, as it refuses a
      code outside its set: after the column's finite-number rule, before the issue-age
      rule. `expiry_age_min` and `expiry_age_max` go, since no cache needs them.
    - A `term_y_max` Reference of 10, beside `term_y_min`, is refused in `proj_len()` as
      the other bounds are. The SEC models that read T2's 20-year variant raise it to 20
      (`SPLICE_BOUNDS`): the splice fixture's, and the every-state test's on the splice's
      inputs.
    - T5 gains the expiries 59, 61, 75, 81 and 60.5, and 65 at an issue age of 65 for
      the issue-age rule. It gains the terms of 15 and 37 years, and `term_y_max` lowered
      to 9, as an int and as a float. The four expiry cases on the old References go.
    - `model-sec.md`, the `Data` and `Projection` docstrings and the module's say so.
  - *Finding 2* (`e5d044c`). A premium of the term under way of 0 was read, and the
    decline at the end of that term then raised `ZeroDivisionError`, naming nothing.
    - `Data`'s rule, now 14, asks for a whole number of yen above 0: every premium holds
      the ¥248 policy fee [S2].
    - A T5 case holds it. The rule, the docstrings and `model-sec.md` say "above 0".
  - *Finding 3* (`1ead15a`). uklib's `test_no_cell_a_chain_recurses_through_formats_a_refusal`
    holds the rule now, at the longest cover of each shape issued now, without the half
    that refuses every string constant, since E's timings and kinds are strings.
    - It reads `pols_if_at`, `cohort_frac` and `wop_waived_frac`, the cells held twice or
      more on each chain head's deepest cold path.
    - The model complied already: its formatted refusals sit in `proj_len()` and
      `mort_rate_at_age`, each held once at a chain's foot.
    - The whole test is carried into M2.
  - *Finding 4* (`476e953`). `model-sec.md`'s "Fourteen cells are new" says sixteen.
  - *Finding 5* (`476e953`, and *Departures* above). The ratio form, re-measured on this
    model under T4's 2.5× with its switches on:
    - §6.1's form, written left to right, moves `mort_rate` in 1,426 of the committed
      points' 5,940 months, and 1,422 written in another order; the chain moves none.
      With the loading alone switched on, the left-to-right form moves 1,348.
    - `model-sec.md` and T4's docstring state that form and that figure.
    - The 1,337 in `19c742b`'s message, pushed, stays as it is.
  - *Finding 6* (`476e953`). The core-reach comment named the decline's cap, and
    `IN_FRAME` held no capped decline. The review found no grid row at the cap.
    - The full grid does reach it, on T2's 20-year variant at month 239: 0.15 × 3,685 /
      1,077 = 0.513, which the cap takes to 0.5. Every other decline on the splice's
      points stays below the cap, the largest 0.493 on the same variant at 479 and 0.399 on
      point 1 at 479.
    - J6 asks the core for both sides of every `min` the full grid reaches. So `IN_FRAME`
      holds the decline below its cap and at it, the core gains `("derived", 14, 239)`,
      31 splices in all, and the comment says so.
    - This goes beyond the comment the review asked for: dropping the claim would have left
      unheld a side of a `min` the full grid reaches.
  - *Finding 7* (*Departures* above). At `t = proj_len()`, `BEF_DECR` is the survivors,
    `BEF_NB` plus no new business, and the last three timings are 0.
  - *Finding 8* (*Measured* above). The default peak is given as 1.85 to 2.2 GiB.
  - *Finding 9* is the plan's, the orchestrator's (*Carried*).
- *The rework's faults*, eight, each injected into a copy of jplib of its own and each run
  held to the tests meant to catch it. All eight were caught:
  - *F25, re-injected* (2): a raise of an f-string in `cohort_frac`, and text built into a
    local in `pols_if_at`, each failing the new test.
  - *F07*: the review's narrowing to above 0 is now the model itself. Its inverse, 0
    admitted again, `>= 0`, fails T5's premium of 0.
  - *The expiry's menu* (2): its refusal removed fails T5 at 59, and the menu widened to
    61 and 75 fails it at 61.
  - *The term's bound* (2): refused only past twice the bound, which fails T5 at 15; and
    off by one, which fails it at `term_y_max` lowered to 9.
  - *The core* without `("derived", 14, 239)` fails the core-reach test.
- *The gate on `476e953`*, on the shared 4-CPU Linux machine, Python 3.13:
  - the module by default: 260 passed and 199 skipped in 4 min 1 s (248 s wall), within
    J6's five minutes, peak 1.89 GiB;
  - the full grid with `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 459 passed in 8 min 9 s
    (497 s wall), peak 2.12 GiB;
  - jplib's suite without the SEC modules: 1,213 passed, 19 skipped and 1 deselected in
    7 min 36 s, peak 1.58 GiB, the five more than M1's 1,208 item 0's rework's;
  - `doccheck.py`: 553 pages, 0 warnings, in 4 min 0 s, peak 1.45 GiB;
  - `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for Term_JP_SEC:
    current, and the fingerprint reproduced, no number having moved;
  - `check_sec_harness.py`: exit 0, jplib's copy over 149 statements with 77 and 9 set
    aside;
  - the scaffolding's dry run: 0 files;
  - the names search: not re-run, since no CSV changed (`c763473..476e953`).

#### Record — M2, done 2026-11-30

Built in two commits on `claude/sharp-galileo-4xqc1l`, after the Phase 1 fingerprint, which
M1 froze (`b07283d`), as J2 and §7 ask: the C step (`80ee03f`) and its docs with C6
(`be72ac1`), on `c2cce03`. One agent built it, injecting 23 faults, 22 caught and the one
missed no fault (*Faults*). Both were pushed. A second agent reviewed them, and one commit
reworks them, on `be72ac1` (*Review and rework*), pushed after them.

| Step | Commits |
|---|---|
| The C step | `80ee03f` |
| Its docs, with C6 | `be72ac1` |
| Review and rework | `23e8e46` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*:
`test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a page at stage EC to
`python build_sec_cy.py term_life`, so a C commit without the page would fail it. The
second commit adds C6 and `index.md`'s row. Each commit is green.

**What exists now.**
- *`Term_JP_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 101 cells, keyed by `idx`: stage E's 96, and `point_id`, the decoded
    `sex_code`, `is_nen` and `is_current_term`, and `mort_table_mean_anchor`, the anchor's
    mean mortality, a cell of its own (*Departures*).
  - 94 compile to `bint`, `long long` or `double`. The seven that stay Python are
    `model_point`, the four label accessors, `sex`, `term_type`, `premium_mode` and
    `contract_boundary`, each `str`, and the two reports. The five checks compile, `bint`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `BEF_DECLINE` 3 and `AFT_DECR`
    4; kinds `DEATH` 0, `LIVING_NEEDS` 1 and `LAPSE` 2, and `ALL` 3, the total, which S
    spelt `claims(t)`.
  - The 復活 window, `reinstate_window`, is a float Reference, 3.0, compiled a `double`;
    the contract's five bounds and `Data`'s horizon are ints (*Departures*).
  - `Data` has 43 cells: the seven readers, `input_dir`, `model_point_table`, `lapse_pool`,
    `mort_table`, `lapse_table`, `prem_rate_table` and `prem_anchor_table`, and 36 int64
    or float64 vectors, arrays, extents and counts, which its docstring tables:
    - the mortality table `[sex, age]`, padded with NaN from age 0; the lapse rates by
      policy year, padded at year 0; the pool `[idx, lag]`, padded at lag 0 and past each
      point's last;
    - the premium table's published cells row by row, sex, issue age, term and rate, which
      `prem_rate_m_k` scans, and each sex's anchor, its rate, issue age, term and fee;
    - the premium of the term under way, 0.0 where blank, beside
      `has_premium_mth_pp_init`, 0/1 (R8).
  - A compiled `Projection` ItemSpace is 625,320 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the two reports and the five checks on every committed
    point, then `model_point`, the labels, `point_id`, `omega_age`, and in every month
    and the month after the frame `prem_rate_m(t)` and the count at `AFT_DECR`, and sets a
    recursion limit of 6,000, four times the export's measured 1,484, rounded up;
  - `spec_sec.py`: `t` 842, `(t, timing)` and `(t, kind)` 842 × 5, `k` 7, `lag` 720, `x`
    81 and `(x, m)` 80 × 61, each derived in its comment from `issue_age_min`,
    `term_y_min`, `renew_ceiling_max`, the 歳満了 menu and `future_horizon_mth`, and held
    there by a test;
  - `run_sec.py --cython` and `--build`, its docstring saying the model compiles;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's codes, `Projection[9]`, the departures and the tests brought to stage EC.
- *Tests.* Term's module gains a representation section, 21 tests, before the
  fingerprint, and a compiled section after it, 9 tests marked `cython` and one that
  needs no compiler; with C3, C4 and the release of `test_compiled_conventions_jp.py`, the
  `term_life` shard runs 12.
  - The representation section: the sums' guard and its test; `claims(t, ALL)` against
    its row's kinds on every committed month, and against S's `claims(t)` by `float.hex`
    on the twins; the four sums against S's by `float.hex` on the twins; every decode on
    every value, each fraction above .5; the NaN padding and each array's one reader on an
    extract labelled otherwise; the vectors' dtypes against the docstring's table; every
    parameterless cell a Python number; the `Data` docstring table's shapes and sources
    and the *Codes* table's values against the model; the spec's sizes and the sample's
    limit against their comments; the runner's rebuild; what the vectors cannot hold and
    a code no cell takes; four zero divisors and two overflows, each against S's own
    error. The padding test refuses each padded reader's key at both ends, a point
    holding fewer lags than the pool's width and the anchor's ages either side of a cut
    table among them.
  - The compiled section: C4 on the splice grid in chunks of 20, at the contract's
    extremes, where both caps bind, on float keys and at a premium anchor past the
    contract's caches, (20, 61), each passing `_term_c4_also`; the
    refusals message for message, the compiled-only `IndexError`s and the `idx` edges; the
    deepest cold call of each chain on a 1 MiB thread and on the main thread; a Reference
    set late; the runner compiled, and its refusal of a directory with no build. And,
    with no compiler, the also's codes derived in modelx row by row, which replaces M1's
    also test.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_TERM_CODED`'s claims gain `ALL`, the spec gains
    `twin_arg_map`, `_term_claims_total`, S's `claims(t, None)` to `ALL`, and its comment
    the stage-EC paragraph and the caches;
  - `jp_registry.py`: Term at `EC`, `param` `idx`, its four labels under `"reporting"`;
  - `test_model_conventions_jp.py`: `SUM_COMPENSATES`, and on Python 3.11 alone T1's floor
    of 1e-9 on Term's two residuals that round about zero (*Departures*), its comment
    corrected, and a test that holds the floor to where `sum` adds left to right;
  - `conftest.py`'s and `test_sec_support_jp.py`'s docstrings, stale since M2 and M1;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins Term's three guarded
    tests, 1, 2 and 2;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life]`, and the `test` job's 3.11
    step, renamed for both libraries, runs Term's three guarded tests by node id;
  - jplib's `index.md`: the `sample_sec.py`, `spec_sec.py` row, and "it runs in force, and
    compiles";
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model (`c2cce03`) and this one were swept by C4's
  expectation, the full sweep and the also, on the committed points and on the full
  splice grid, and every value compared bit for bit: 329,564 values on the committed
  points and 4,017,101 on the grid, 4,346,665 in all. All are identical but
  `premium_mth_pp_init()` on the 73 rows whose column is blank, NaN at E and 0.0 here
  beside the flag (R8). The only keys either side lacks are `mort_rate_at_age`'s 1,049
  and `mort_table_mean`'s 250 at the anchor's ages, now read by `mort_table_mean_anchor`.
  The fingerprint is reproduced; T1, T2 and T3 hold as at E. The rework's float window
  moved none either: against `be72ac1`, every one of 4,348,005 values on the same
  points and grid is identical but `reinstate_window_m()`, 36.0 where it was 36, on all
  268 rows.
- *The anchor's mean is a cell of its own,* `mort_table_mean_anchor()`. `Term_JP_S` divides
  by `mort_table_mean` at the premium table's anchor, an input's keys, which the `(x, m)`
  cache, sized from the contract, need not hold: an anchor at issue age 85 would raise
  `IndexError` compiled. So the cell reads the mortality table itself at the anchor's ages,
  each checked against the table's either side by name, and sums them by the same loop.
- *The premium cells are vectors scanned,* not a keyed lookup: `prem_rate_m_k` scans the
  published cells for its sex, start age and term, and otherwise extends from the anchor.
  `prem_cell_count()` reads `prem_anchor_table()`, the premium table's check, first.
- *The sizes depart from §6.1's C list* (finding 8): `k` 7, not 8, and `(x, m)` 80 × 61,
  not 81 × 61. Each of §6.1's was one past the need, the term index running 1 to 6 and a
  term starting at 20 to 79; the built sizes are held to their derivations, and the
  extremes reach each last index.
- *No Python call kept but one.* `premium_mth_pp_k`'s `int` of the rounded premium, S's
  rounding half up to the yen, is an `int` of a double: compiled, `PyLong_FromDouble` and
  back to a C double, exact at every finite value and raising as modelx does at an
  infinity, once a term. The cell's docstring and `model-sec.md`'s *No Python call kept*
  say so, as uslib's UL and VUL record theirs.
- *The pool's parameter is `lag`, not `k`.* mx2cy keys a cache's size by the parameter's
  name, and `k` is the term index, 7; the pool's lag needs 720.
- *The kind cache is widened to the timings' 5.* Caches of one outer size share one inner
  width (UKLIB M8), so the kind 4, inside the cache, is a code `claims` refuses, `invalid
  kind`, in both engines, which the compiled refusal test holds. `(x, m)`'s outer size, 80,
  is no other cache's, so its inner width, 61, is its own.
- *Four sums are Neumaier loops,* `pols_lapse_pool`, `cohort_pool_frac`, `mort_table_mean`
  and `mort_table_mean_anchor`, each S's `sum` written out as it compensates from Python
  3.12. The pool's two add the opening lags plainly and the frame's vintages compensated,
  `held + total`: on a twin `held` is 0.0 and the sum is S's to the bit.
  - On Python 3.11, S's `sum` adds left to right, and T1, which `test_model_conventions_jp.py`
    runs on every Python of the `test` job, parts at atol 0 on two residuals that round
    about zero: `check_lapse_pool_resid` on 2,024 months of the nine twins and
    `check_pols_roll_fwd_resid` on 449 of the reinstatement point's, by at most
    1.11e-16. No other cell moves at 1e-9, a premium's yen among them. So
    `TWIN_FLOORS["Term_JP_SEC"]` floors the two at 1e-9 under `if not SUM_COMPENSATES`,
    as uklib's IP does. At E both models summed with `sum`, so this is the C step's.
  - On 3.11 the twins' claims total parts from S's too, on the reinstatement point, whose
    count reads its pool: the all-total test holds the kinds' count and the total against
    its row's own kinds first, then guards S's bits. Three tests are guarded, and run on
    3.11 by node id: the guard's own, 1 assertion before the guard; the all-total, 2; the
    sums, 2.
- *The claims total is `0.0 + DEATH + LIVING_NEEDS + LAPSE`,* left to right. The lapse kind
  is 0.0 in every month; of the committed points' 5,958 months, 336 pay two kinds and none
  three. `check_net_cf_resid` subtracts the three kinds in S's order, not `ALL`.
- *Zero divisors are checked first,* raising `ZeroDivisionError("float division by
  zero")`, Python's words, which a compiled division by a C double says as "float
  division": `sel_lapse_ref`, the premium before the decline's jump, and the anchor's term
  and its mean. Each is reached by an accepted input: a `sel_lapse_ref` of 0, a premium
  table with no policy fee and a rate of 0, an anchor with `term_y` 0, an anchor's ages at
  rate 0.
- *Two powers take M22's form:* `inflation_factor` and the decline's `jump ** decline_beta`.
- *`Data` refuses an assumption table's key of `2**53` or more* in size, naming the file,
  the column and the lines: `mort_table.csv`'s ages, `lapse_table.csv`'s policy years and
  `prem_rate_table.csv`'s issue ages and terms. At E numpy cast such a key without a word.
  And the gaps a sex's ages leave are named from the keys held, so that an age of 10**15
  names its span in a line instead of building a range of it.
- *`premium_mode()` validates its column,* as S's `prem_mode_months` does and the other
  three labels do, so that it returns text or raises and compiles to `str` (R17).
- *Locals read from a vector are not passed through `int()`.* The first build's C3 found
  `proj_len`'s `held` and `last` and the anchor cell's `x`, `m` and `a` kept as Python
  objects (USLIB §7.3, *For M17 and later*, item 9); read directly they type `long long`.
- *The 復活 window is a float; the bounds are ints* (the rework, finding 1). Every int
  Reference of Term's is a computation parameter or a bound.
  - `reinstate_window` is the one parameter: compiled as an int it truncated 2.5 to 2 and
    projected every point in force two years or less on that window, without a word,
    where modelx refuses it. It ships as 3.0, a C `double`, refused when not whole in
    both engines, the message printing `float(reinstate_window)`: "not 2.5", "not -0.5",
    "not -1.0". The compiled refusal test holds 2.5 and the negative windows.
  - Its months, `reinstate_window_m()`, 36.0, are never converted: the pool's loops count
    their bounds up to the window, the expiring vintage is found by counting to it, and
    `proj_len()` compares the pool's lags with `min(W, d)` as a float, printed `.0f`. So
    no cell keeps the `int` of a double that B4's `12 * int(reinstate_window)` kept, and
    every cell keeps its C types.
  - The bounds, `issue_age_min`, `issue_age_max`, `term_y_min`, `term_y_max`,
    `renew_ceiling_max` and `Data`'s `future_horizon_mth`, stay ints: no formula but a
    refusal reads one, so truncating one changes which points are refused, never a
    number of a point both engines accept. `model-sec.md` says to set them whole. The
    codes and `idx` are not settings.
- *The label tests of `NOT_HELD` drop the moved point's pool rows,* which a relabelled
  point's companion rows otherwise name: Term's pool names every point in force, where
  uklib's pipeline named waiver points alone.
- *The extremes add a shortest last term,* S point 1 issued at 59, its third term 79 to 80,
  which reaches `(x, m)`'s outer edge, 79; and a 60-year reinstatement window, which
  reaches `lag` 719. The test asserts the reach in modelx before the comparison: `k` 6,
  `lag` 719, `x` 80, `(x, m)` 79 and 60.
- *The stack test runs each chain head cold on a row of its own,* the count, `net_cf`, the
  cohort's share and the waived share, each shape issued now and 120 months on, 16 rows.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, the load 1 to 2:
- A build takes 93 s with gcc.
- *C6*, three runs of `python tools/bench_sec_cy.py jplib/term_life` on one build, each
  figure the median of the three, the range beside it; the 1-minute load 0.85 to 1.24 as
  the runs started, nothing else of this agent's running:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,012 | 0.956 ms (0.943–0.979) | 1.56 ms (1.50–1.60) | 92–93 MB |
  | export | 612 | 11.6 ms (11.2–12.0) | 12.7 ms (12.3–12.7) | 92–93 MB |
  | modelx | 126 | 305 ms (292–310) | 301 ms (294–304) | 147–149 MB |

  - On `net_cf` the compiled model runs 12.2 times its export (11.4 to 12.6) and 311 times
    modelx (309 to 324); on `result_cf`, 8.1 (7.9 to 8.2) and 195 (188 to 196). uklib's
    Term ran 12.8 and 4.5 times its export; a point here costs four to five times one of
    uklib Term's on every engine, its frames to 720 months.
  - The compiled peak grows by less than 0.1 MB over 6,012 points; modelx's by 57 MB over
    126. `Data` takes 0.10 to 0.17 s, the frames 0.11 to 0.12 s; every run sums `net_cf`
    to 2,194,547.498 a copy.
  - Runs 2 and 3 warned that the model's `__init__.py` was newer than the build: its
    docstring gained a comma after the build, and nothing else.
- *Stack.* A cold `net_cf`, and the count's own head, at the longest cover of either
  shape, now or 120 months on, every module and switch on, ran on 192 KiB and not on 184;
  the cohort's share on 160 and not 152; the waived share on 144 and not 136. The test's
  bracket: 192 KiB ran and 160 not. Compiled, the call needs a recursion limit of 26; the
  export needs 1,484 on the 歳満了 point and 1,468 on the 年満了 one, and the sample's
  reports 128.
- *Times and peaks*, each figure `wait4`'s on the pytest process:
  - the `term_life` shard, 11 tests, by default 4 min 27 s; under `JPLIB_SEC_FULL=1`
    6 min 20 s, its peak 3.36 GB, the splice grid's C4 145 s of it, the build 93 s in
    each;
  - the `toolchain` shard, 1 test, 52 s by default and on the full grid, its peak 367 MB;
  - the module without the compile tests, by default, 285 passed and 199 skipped, in
    4 min 7 s (247 s; 253 s wall), alone, its peak 2.03 GB: within J6's five minutes,
    where M1's took 3 min 25 s and E's last run 4 min 1 s;
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 484 passed, in
    7 min 47 s, beside the suite, its peak 2.28 GB;
  - jplib's suite without the SEC modules, 1,219 passed and 10 skipped, in 7 min 52 s,
    beside the full grid, its peak 1.65 GB;
  - `doccheck.py`, 553 pages and 0 warnings or errors, in 4 min 10 s, its peak 1.49 GB.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py`'s Term cases pass
  with the floors; the three guarded tests: the guard's passes, the other two skip at the
  guard, naming 3.11.
- The representation tests compare 3,609 months of each pool on the nine twins, 27 keys
  of `qbar` and 9 anchors' means. A plain sum of S's terms parts from S's on 2,348 pool
  months and 11 `qbar` keys, so the bit test can fail.

**Gate.** Every item of the brief's, on `80ee03f` and `be72ac1`:
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=term_life python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 11 passed, and with `JPLIB_SEC_FULL=1`, 11 passed; the
  same with `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for Term_JP_SEC, the one
  jplib SEC model: "the generated files are current", "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and jplib's harnesses agree outside the product specs,
  149 statements compared, 77 and 10 set aside; uklib's too.
- `doccheck.py` 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the
  two pages it regenerated; `md_lint.py` over jplib 0.
- No CSV changed, so no names search was due. The test module writes CSVs only into
  temporary directories, and its new policy ids, `JP-TL-70nn` and `JP-TL-8nnn`, name no
  one.

**Faults.** Each fault was injected into a scratch copy of jplib, its tools and the
workflow, and each run was held to the test meant to catch it. 23 were injected, four of
them on a build of their own; 22 were caught, and the one missed is no fault.
- *A dict cache:* `prem_rate_m(t)` left out of the sample. C3, the typing guard, failed with
  3 faults (`test_every_projection_cell_compiles_to_a_c_type`), on a build.
- *A Python object in a cell's C locals:* `held = int(data.lapse_pool_count()[idx])` in
  `proj_len`. C3, on a build.
- *A Python builtin in a cell:* `round(...)` in `premium_mth_pp_k`. C5's static test
  (`test_no_projection_formula_holds_python_machinery`).
- *An array read unchecked on one side:* `mort_rate_at_age` without its lower bound. The
  padding test, its refusal at age 19 not raised.
- *A decode by rounding:* the issue age rounded in `Data`. The decode test: 30.7 read as 31
  where S reads 30, and 40.6 as 41.
- *A total's order:* `check_net_cf_resid` subtracting `claims(t, ALL)` for the three kinds.
  T1 at atol 0, 55 values apart (`test_model_conventions_jp.py`).
- *A total's compensation dropped:* the pool's vintages summed plainly. The sums test, 2,347
  sums apart.
- *A total's order, not caught:* `mort_table_mean`'s loop run from the last age. Every key's
  bits are S's: a Neumaier sum rounds the exact sum, here on every key, whatever the
  order. No fault, and nothing could see it.
- *A cache one too small:* `lag` 719 in the spec. The spec's derivation test. And, on a
  build, `x` 80 with its derivation left alone: C4 at the contract's extremes, 50
  mismatches, the first `mort_rate_at_age(80)` on the 年満了 point from 20, where modelx
  returned 0.05006 and the compiled model raised `IndexError`.
- *The also dropped from a C4 call:* the caps' comparison without it. The conventions'
  static test (`test_every_c4_comparison_passes_the_model_s_own_also`).
- *A code the also leaves out:* `ALL` dropped from `_TERM_CODED`. The codes test, on every
  row.
- *A refusal's message differing between engines:* the decline's zero divisor unguarded.
  The compiled refusal test: compiled "float division", modelx "float division by zero",
  on a build; modelx alone, which raises Python's words either way, could not see it.
- *The guard inverted,* `SUM_COMPENSATES` negated. The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* and *an assertion moved past the
  guard.* The conventions' 3.11 test, each.
- *Term's shard missing from `cython_jp`.* The conventions' shard test.
- *A vector of another dtype,* the living-needs flags float64. The dtype test.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *The sample's limit off its comment,* 5,000. The sample's test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped,* and *the lapse table's `2**53` bound dropped.* The
  label test and the table test, each at exactly `2**53`.

**Carried into later products.** Every later jplib C step does as Term did, and reads what
Term found that the plan does not say.
- *Do as Term did, product by product* (§6.1's C list, with Term's precisions):
  - `idx` and `point_id()`; every model point attribute a `Data` vector of int64 or
    float64, read by element; a local read from a vector never passed through `int()`;
    each text decoded in `Data`; each column that may be blank a value and a 0/1 flag
    (R8), the accessor reading the flag; codes dense from 0 as int References; a total as
    a code of its own, through `twin_arg_map`; the labels under `"reporting"`, each
    validating its column so that it compiles to `str`.
  - Every `sum` over a generator a Neumaier loop, Term's form, held to S by `float.hex` on
    the twins after what rests on no sum, behind `_hold_the_sums_bits()`; every guarded
    test joins the 3.11 step by node id, and its count is pinned in
    `HELD_BEFORE_THE_GUARD` under the product's folder name.
  - Every divisor an accepted input can bring to 0 checked, raising Python's words; every
    power an accepted input can overflow in M22's form; each reached by a test against S
    in modelx and by a case of the compiled refusal test.
  - Every assumption table's int key bounded below `2**53` at read, each tested at
    `2**53`; a missing key's span named from the keys held, never a range over the
    table's extent.
  - `spec_sec.py`'s sizes derived in its comment from the References, the menus and the
    horizon, and held by a test that reads the References from the model's source; the
    extremes test reaching every cache's last index, its reach asserted in modelx before
    C4 (Term needed a one-year last term and a 60-year window to reach `(x, m)`'s 79 and
    `lag`'s 719).
  - `sample_sec.py` calling every cell no report reaches, its limit four times the
    export's measured need, rounded up to the thousand, the need measured cold at the
    longest cover and the reports' from a script's top level.
  - The compiled refusal test over every refusal list of the module, the compiled-only
    `IndexError` past every cache, a code inside a widened cache that its cell refuses,
    and the `idx` edges; the stack test running each chain head cold on a row of its own,
    both shapes, now and 120 months on.
  - Every `compiled_mismatches` call passing the spec's own also; the shard into
    `cython_jp`; *The compiled model* in uklib's seven subsections; C6 by
    `python tools/bench_sec_cy.py jplib/<product>` three times on one build; the
    scaffolding regenerated, since `Data.rst` and `Projection.rst` change with the cells.
- *Found here, which the plan does not say:*
  - *The C step changes Python 3.11's T1.* At E an SEC model sums with `sum`, as its S
    does, and the two agree on 3.11; the Neumaier loops part from S's left-to-right sums
    there. T1 runs on every Python of the `test` job, so each C step runs
    `test_model_conventions_jp.py` and its guarded tests on 3.11 before it commits, and
    floors each residual that rounds about zero under `if not SUM_COMPENSATES`, measured
    and named, as Term's two are. A bit test of a total whose kinds read a compensated
    sum, as the reinstatement point's claims read its pool, parts there too and takes the
    guard. Every later product whose S sums with `sum`, over a pool, a pipeline or a mean,
    will meet it.
  - *A lookup an input keys reads its table, not a cache, and a case holds it.* A cache is
    sized from the contract; a premium table's anchor, or any key an input supplies, need
    not lie inside it. Term's anchor mean is a cell of its own; every product that extends
    a published scale from an anchor, IncomeTerm's among them, does the same, holds a
    multi-key published table as row vectors scanned, and adds a compiled C4 case whose
    key lies past the contract's cache, as Term's male anchor at (20, 61) does.
  - *mx2cy keys a cache's size by its parameter's name.* Two cells of one parameter name
    share one size, so a parameter whose range differs is renamed: Term's pool lag was `k`,
    the term index's name.
  - *Every int Reference is classified, a computation parameter or a bound.* A float set
    on a compiled int Reference is truncated as it is set. A parameter a non-whole value
    would change without a word takes the float form, refused when not whole in both
    engines, its message printing the float, as Term's `reinstate_window` does; where its
    loops need an integer they count to it, and where an `int` of a double must stay,
    the cell and the page note it (*No Python call kept*). A bound read only by
    refusals stays an int, and the page says to set it whole.
  - *On Term's terms a compensated sum's order did not show.* Its pool's and `qbar`'s terms
    are positive and alike in size, and the Neumaier loop gives `math.fsum`'s correctly
    rounded sum on all of them, 3,582 pool months and 27 `qbar` keys (the review), so the
    reversed `qbar` loop was an equivalent fault there. A sum with cancellation, or terms
    of widely different sizes, need not round correctly, and its order can show: "a
    total's order" stays a fault kind for the products after, each injected where its
    sums can part.
  - *The full grid's compiled shard peaks at 3.4 GB here,* the splice grid's models and a
    chunk's two sweeps; a product with a longer frame or a larger grid lowers `C4_CHUNK`
    rather than nearing a runner's 7 GB.
  - *The stack on CI* (UKLIB K12). Term's chains need 192 KiB here. uklib Term's two to
    four times on CI's Ubuntu legs held while a formatted refusal sat in its waiver
    chain; once it held none, Ubuntu ran it on 384 KiB and not on 256, against 192 to 256
    here (UKLIB §6.1, *Record — the waiver's incidence base*), and uklib's WP took two to
    three times. Term's chain cells format nothing, so the guide is 384 to 576 KiB on
    Ubuntu, inside the 1 MiB asserted with about a factor of 2 to spare. `STACK_KIB` holds
    768 to bracket it. A dispatched CI run is the owner's to make; each C step reads the
    test's bracket from the `cython_jp` legs, Ubuntu and Windows, before it settles its
    chains.
  - *J6.* The default module takes 4 min 7 s here, of the five minutes; the
    representation tests take about 30 s alone, the codes test 9 s. A later product's
    module keeps its representation section in seconds, as Term's is, and measures the
    default run alone, beside nothing heavy.
  - *Each padded reader is refused at both ends* in the modelx padding test, a point
    holding fewer lags than the pool's width among them, as Term's young point holds 20
    of 37, and an input-keyed reader, the anchor's, on either side of the table. The
    compiled refusal test alone saw the width taken for the point's last lag.
  - *Every int64 column's `2**53` bound is tested at exactly `2**53`*, the model point
    table's every int column as well as the assumption tables' keys: Term's ceiling and
    expiry gained theirs in the rework.
  - *A floor taken on one Python is held to it.* A conventions test asserts that
    `TWIN_FLOORS` holds a model's floors exactly where `SUM_COMPENSATES` is false, as
    Term's two residuals are, since T1 passes floors applied everywhere.
- *For M19, the close:* "is to carry" becomes "carries" in `index.md`, and its speed table
  takes Term's row from the C6 above.

**Review and rework.**
- *The review.* A second agent reviewed `c2cce03..be72ac1` against the brief, the plan
  (§0, §4, §5, §6.1 with *Record — M1*'s carried items, §7), uklib's Term at EC and
  USLIB-SEC-PLAN.md D11, injecting 18 faults into copies.
  - It re-ran the gate, compared the E model with this one on every value either caches,
    the committed points and 94 rows of its own off T2's grid, 1,770,523 values, and the
    compiled model with modelx on 70 rows of its own, both caps binding, a 4-year window
    and the extremes among them, 1.56 million values: no number moved, and none parts
    inside the contract. It confirmed C6, J6, the sizes, the 3.11 floors and the stack's
    bracket, its cohort's chain running on 152 KiB where this record has 160.
  - Its eight findings: one defect in what the engines compute, four gaps in what the
    tests hold, three in prose and the plan. 13 of its faults were caught and 5 missed,
    CF3b, M1, M2, M11 and M12, under findings 2 to 5; M16 was caught by the compiled
    refusal test alone.
- *The decisions* (the orchestrator's):
  - adopt the review's float window (its B4), preferring a form with no `int` of it, and
    classify every int Reference, a computation parameter taking the float form and a
    bound staying an int;
  - a compiled case of an input's key past the contract's cache, and the rule carried;
  - the anchor's upper side in the padding and the refusal tests;
  - a conventions assertion of the 3.11 floor's scope;
  - all three template items of finding 5; both stale docstrings;
  - the order item reworded as Term's case; the sizes recorded as a departure from §6.1,
    whose text the orchestrator corrects;
  - the stack's guide corrected to 384 to 576 KiB on Ubuntu, and 768 in `STACK_KIB`.
- *How each finding was closed*, all in `23e8e46`.
  - *Finding 1.* `reinstate_window` is 3.0, a C `double`, refused when not whole in both
    engines, "not 2.5", "not -0.5", "not -1.0" (*Departures*). Its months are compared
    and counted to, never converted: `pols_lapse_pool` and `cohort_pool_frac` count their
    loops' bounds up to the window, `pols_lapse_expire` counts to its vintage, and
    `proj_len()` compares the lags as a float. So no `int` of a double is added, where
    B4's kept one; the one the model keeps, `premium_mth_pp_k`'s rounding, S's own, found
    while looking, gains its *No Python call kept* note in the cell and on the page.
    `TRUNCATED` goes; `SHORT_POOL` gains -0.5, and its -1 reads "-1.0". The bounds stay
    ints, and the Projection docstring's *The contract's bounds*, `model-sec.md`'s *What
    it refuses* and this record say why. No number moved: against `be72ac1`, 4,348,005
    values, all identical but `reinstate_window_m()`'s 36.0 for 36.
  - *Finding 2.* A compile test, the anchor past its caches
    (`test_the_compiled_model_computes_what_modelx_computes_at_an_anchor_past_its_caches`):
    the committed points under a premium table whose male anchor is (20, 61), a term one
    past `(x, m)`'s width, the width read from `spec_sec.py`; point 1's sweep reads the
    anchor first. The carried item asks every product reading an input's key for such a
    case.
  - *Finding 3.* The padding test cuts the table to 31 to 55 and refuses both anchors,
    the female below at 30 and the male above at 56; the compiled refusal test gains the
    male anchor on a table cut at 55.
  - *Finding 4.* `test_term_s_floors_hold_exactly_where_sum_adds_left_to_right`, in
    `test_model_conventions_jp.py`: `Term_JP_SEC` in `TWIN_FLOORS` exactly where
    `SUM_COMPENSATES` is false, with exactly the two floors.
  - *Finding 5.* T5 gains a renewal ceiling and a 歳満了 expiry of exactly `2**53`;
    `test_the_docstring_tables_hold_each_vector_s_shape_and_source_and_each_code` holds
    the `Data` table's Shape and From columns, 18 vectors to their column element by
    element, and the *Codes* table's values; the padding test adds S point 1 restated at
    month 20, 20 lags of a width of 37, its lag 21 refused and its lag 20 read.
  - *Finding 6.* `conftest.py` names Term's shard beside `toolchain`;
    `test_sec_support_jp.py` says its toy entries predate jplib's SEC models.
  - *Findings 7 and 8*, the order item and the sizes (*Carried*, *Departures*).
  - *The stack* (*Carried*); `STACK_KIB` gains 768, which ran.
- *The rework's faults*, nine, each in a copy of its own, each run held to the test meant
  to catch it. All nine were caught:
  - *The review's misses, re-injected* (6): CF3b, the anchor's mean read through the
    cache, by the anchor case on a build, `mort_table_mean(20, 61)` raising `IndexError`
    compiled; M1, the anchor's upper bound dropped, and M16, the pool's lag held to the
    width, each by the padding test; M2, the floors on every Python, by the scope test on
    3.13; M11, `[age, sex]`, and M12, `ALL 4`, by the docstring tables test.
  - *The window's* (3): shipped as an int again, by the compiled refusal test on a build,
    2.5 refused compiled as a pool short of 24; its frame counted a month long, by T1, 450
    places; its refusal printing the Reference as set, by `SHORT_POOL`'s -1.
- *The gate on `23e8e46`*, on the shared 4-CPU Linux machine, Python 3.13.18:
  - the `term_life` shard, 12 passed, by default in 5 min 9 s, peak 4.00 GB (the review's
    3.95), and under `JPLIB_SEC_FULL=1` in 7 min 21 s beside the module's full grid, peak
    3.36 GB; its stack record: 192 KiB to 2,048 ran, 768 among them, and 160 not;
  - the `toolchain` shard, 1 passed, by default and on the full grid, 52 to 55 s, peak
    368 MB;
  - the module without the compile tests, alone, by default: 289 passed and 199 skipped
    in 4 min 6 s (252 s wall), within J6's five minutes, peak 2.31 GB; on the full grid,
    under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 488 passed in 7 min 53 s, peak
    2.05 GB;
  - on Python 3.11: `test_model_conventions_jp.py`'s Term cases, the floors' scope test
    among them, 33 passed and 1 skipped; the three guarded tests, 1 passed and 2 skipped
    naming 3.11;
  - jplib's suite without the SEC modules: 1,220 passed and 10 skipped in 8 min 9 s beside
    the toolchain shard, peak 1.65 GB;
  - `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`: current, and the
    fingerprint reproduced; `check_sec_harness.py`: jplib's copy over 149 statements, 77
    and 10 set aside;
  - `doccheck.py`: 553 pages, 0 warnings, in 4 min 53 s, peak 1.49 GB; the scaffolding's
    dry run: 0 files; `md_lint.py` over jplib: 0;
  - the names search: not run, since no CSV changed (`be72ac1..23e8e46`).

#### Record — Term's pool, done 2026-12-02

Built on `jp-sec/income` after M16, as §7's Term step asks, at stage EC in both engines:
the change (`94372a4`), the fingerprint refrozen alone (`e67d0d6`), the docs with C6
(`64614e9`), and, in a commit of its own as the orchestrator asked, IncomeTerm's page's
block snippet keyed by position with IncomeTerm's test of refusals on an extract
(`f6d4a8f`). The branch was rebased onto `bb8ba48`, Medical's C step, without a conflict,
and the gate ran on the rebased tree. Medical's C review then reached the change and
IncomeTerm's commit: each was remade with its extract test, the fingerprint's commit
replayed between them unchanged, and the gate's parts the tests reach ran again. One agent
built it, injecting 21 faults, all 21 caught, none on a build (*Faults*).
Landed rebased onto `905cfa2`, M4's docs, without a conflict, and pushed as the four
commits below. Its review's eight findings, and IncomeTerm's items with them, were reworked
as decided at the review: paused on 2026-12-01 and resumed at the owner's instruction on
2026-12-02, the rework was built on `51e532a`, after M10 and M4 landed, as the last five
commits below, the last two from a second round the coordinator's check asked for, and
landed as built, by fast-forward, no number moving and nothing refrozen (*The review and
its rework*).

| Step | Commits |
|---|---|
| The pool in counts and per policy issued, the NaN tests and the audit's fixes | `3dfc20f` (built as `94372a4`) |
| The fingerprint, refrozen | `0643e34` (built as `e67d0d6`) |
| IncomeTerm's block snippet, and its refusals held on an extract | `e92c705` (built as `f6d4a8f`) |
| The docs, with C6 | `13f323e` (built as `64614e9`) |
| The review's rework, its findings 2 to 8 | `5af9406` |
| The W1 probe, each every-point Reference held alike | `200ec45` |
| IncomeTerm: one count issued, M22's finite base and the W1 probe | `2a87c4d` |
| Term: M22's finite-base half held, and the page's compiled sentence | `981f9e6` |
| IncomeTerm's page: what the compiled model raises as an int is set | `5e94fe1` |

**What exists now.**
- *The 復活 pool in two columns, neither a ratio to the count* (§4, *Settled by Term's E
  step*). `lapse_pool_sec.csv` holds, for each point in force and each of its last
  `min(W, duration_mth)` lags, `lapse_pool_init`, the lives counted as `policy_count`
  counts the policies, and `lapse_pool_frac_init`, the same lives per policy issued, a
  share of the issued cohort as `cohort_frac_init` is. The generator, `_term_pool` in
  Term's product spec, writes S's `pols_lapse(d − k)(1 − ρ_m)^(k − 1)` as it stands and
  over S's `pols_if_init()`; it wrote the lives over S's count in force, and 0 where S
  counted none.
  - `Data.lapse_pool()` takes seven rules, the fourth column among the required:
    counted lives refused unless a number, zero or more; lives per policy issued refused
    unless a number from 0 to 1, where `cohort_frac_init` is bounded; and since the rework
    an eighth, the two columns one count issued for each point. Two float64 arrays
    `[point, lag]`, `lapse_pool_init()` and `lapse_pool_frac_init()`, padded with NaN at
    lag 0 and past each point's last, beside the count of lags, the last lag and the
    widest. `Data` has 44 cells: 37 vectors, arrays, extents and counts in its docstring's
    table, and the seven readers.
  - `Projection` has 102 cells, `lapse_pool_frac_init(lag)` the new one, an accessor of
    `lapse_pool_init(lag)`'s form: it asks `proj_len()` first, then refuses a lag below 1
    or past the point's last, naming the point and the lag. `pols_lapse_pool` and
    `pols_lapse_expire` read `lapse_pool_init(k)` with no factor, where they multiplied it
    by `pols_if_init()`; `cohort_pool_frac` reads `lapse_pool_frac_init(k)` with no
    factor, where it multiplied `lapse_pool_init(k)` by `cohort_frac_init()`. 95 cells
    compile to `bint`, `long long` or `double`, the new one a C array of 720 doubles by
    `lag`; a compiled `Projection` ItemSpace is 633,960 bytes, 8,640 more, its cache and
    flags.
  - The four count checks scale their tolerances by `max(policy_count() +
    pols_lapse_pool(t_entry()), 1)`, the lives on the books at the first month, the
    policies and the pool's, where they scaled by `max(policy_count(), 1)`: a point
    counting no policy can carry a pool, and its residuals round on the pool's lives.
- *Tests.* The module gains 49 test ids, 497 to 546, and loses none: eight tests, 18 ids,
  one of them compiled, and 31 cases of existing tables, 7 in-force rows, 7 pool rows, 6
  module rates, 5 windows, 5 assumption tables and 1 living-needs point. By default 336
  pass and 200 skip, the compile tests deselected; on the full grid 536 pass; the
  `term_life` shard runs 13.
  - The pool: a reinstatement point counting no policy in force, S's point 8 restated at
    months 1 and 2 on a lapse table whose first year is 1, takes its lapses back and
    continues S in every cell (`_compare`), the cohort's share S's count per policy issued
    in every month; the count checks close on that row with its pool's lives a million
    times, and only the pool's lives in the tolerance close them; C4 compiles the two rows;
    T4 scales the counted column with the count and leaves the other alone, read back as
    the file writes it; the instant test holds both columns against S, the edges test reads
    the per-issued column at 1 and a lag holding no lives in either column, the padding test
    holds both arrays and both readers at both ends, and the compiled refusal test both
    readers at lags 0 and past the last on a point holding the pool, on one holding fewer
    lags and on one holding none, and on a short pool.
  - Term's NaN-residual tests in §4's form: each of the five checks is the bool False with
    its residual's formula replaced by one NaN at the first month of its range, then at the
    last, `proj_len() − 1`, and 0 at every other, on every committed point, where the
    shipped model's is True; and two inputs the frame accepts fail the checks they reach, a
    NaN mortality factor four, a NaN expense inflation the cash flow statement's alone, the
    premium level's True. No residual takes a `max` or `min`; the tolerance's `max` is
    written value first.
  - The audit's tests (*Departures and precisions*): each range, cap and Reference domain
    at its edge and one float past it, with infinity beside NaN; three refusals written as
    ints.
  - From Medical's C review, every refusal naming a point held in modelx on an extract
    whose labels are no row's position plus one, in two parts: the frame's and the
    readers', 291 refusals each naming the row projected, by default, 5 s; `Data`'s, 69
    naming no position plus one, on the full grid, 22 s. Since the rework the first part
    alone, 413 refusals, `Data`'s held to their labels by T5's tables, relabelled.
- *Docs.* `model-sec.md`: the interface's pool table in two columns and why neither
  divides; `Data`'s pool rules; the departures' rows for the pool's cells and the checks'
  tolerance; the compiled section's arrays, accessors, counts (37 vectors, 95 of 102
  cells), the `lag` cache's two cells, the struct's size and the refusals; each domain
  chosen said so; the tests; *Speed* rerun. The scaffolding's `Data.rst` and
  `Projection.rst` gain the new cells. `spec_sec.py`'s comment names both cells of `lag`.
- *IncomeTerm's page* loops over the positions of the rows in its block snippet,
  `range(len(model.Data.model_point_table()))`, where it looped over the `point_id`s,
  from 1, which at EC read each row one off and failed past the last (M10's builder found
  it). Every other code line of the page keys by position, as do Term's page's; Term's
  snippet already looped over positions, and Medical's and WholeLife's pages loop over
  positions since their C steps. The commit also holds IncomeTerm's refusals naming
  a point in modelx on its extract, labels 121 down to 101, in the same two parts: 430
  refusals of the frame and the readers by default, 3 s, and 70 of `Data`'s on the full
  grid, 20 s; since the rework 627 and 70.

**Departures and precisions.**
- *Numbers moved by an ulp, the pool's alone.* Swept before and after, every cell at
  every argument on the committed points and the full splice grid, 4,348,005 values
  compared bit for bit: `lapse_pool_init` in all its 6,343, now the lives counted where it
  held them per policy in force; `pols_lapse_pool` and `cohort_pool_frac` in 719,
  `pols_lapse_expire` in 1,188 and `pols_reinstate` in 152, by up to four ulps, 18 values
  past two, as the review counted, the lives being read with no factor where the generator
  divided them by S's count and the model
  multiplied them by it; the pool's and the roll-forward's residuals, roundings about
  zero; and `result_pols` on 144 rows. No count, cash flow or `result_cf` value moved: the
  reinstatements' ulps are absorbed where they join the count. The new cell's 6,343 values
  are the only keys added.
- *The fingerprint moved, and is refrozen alone* (`e67d0d6`): `result_pols`'s
  `pols_lapse_pool` on two committed rows, by one ulp, point 15's largest value and its
  values at months 0 and 9, point 16's sum and its value at month 14, each a pool with the
  module off. The old block reproduced to 1e-12 too.
- *The per-issued column is bounded at 1 exactly where `cohort_frac_init` is:* `Data`
  refuses it outside 0 to 1, naming the line, the float past 1 and the float below 0 T5
  cases, infinity, text and a blank refused, and 1 read by the edges test.
- *The `lag` cache stays 720, derived from the longest cover at any window,* not from the
  window's months plus one, which M16's carried shape wrote for IncomeTerm, whose window is
  a bound of the contract: Term's `reinstate_window` is a Reference no bound caps, so a
  point's lags are bounded by its months in force, below the 720 months of the longest
  cover. The derivation test holds 720, and since the rework each cell's parameters, read
  from the model's source, by default.
- *The count checks' tolerance counts the pool's lives,* `max(policy_count() +
  pols_lapse_pool(t_entry()), 1)`, where §4's *Settled by Term's E step* writes
  `max(policy_count(), 1)`: a point counting no policy can carry a pool, whose lives return
  into the count, and the residuals round on them; at one life or fewer the tolerance is
  `Term_JP_S`'s. The page's *Departures* holds the row, and §4 notes the rule (*Decided at
  the reviews of M10, M4 and Term's pool*).
- *The compiled float-keys test keeps the pool's lives as their text:* rewritten through
  pandas' default parser, two of the new values came back an ulp away, as T4's did, and
  `Data`'s arrays parted from the committed ones. The shard found it, the default run
  being blind to it; both tests now write the lives back as the committed file writes
  them.
- *Every refusal naming a point is held on an extract* (Medical's C review). The compiled
  refusal tests of both models ran their cases on an extract labelled otherwise than by
  position, but compared the compiled model with modelx alone, both running the same
  source, and the T5 tests read the committed tables, whose labels are their positions
  plus one; so a refusal naming its point by `idx + 1` passed every test of both. Each
  model's cases now also run in modelx, grouped so that cases differing only in their
  References share one model read: each refusal of a call that names the point it
  projects names that row's label, and every refusal naming points names no position plus
  one. `Data`'s, which name the rows at fault from the file's own labels, take four
  fifths of the time and run on the full grid. No refusal of either model named a
  position. The stack and cold-depth tests of Term already run the longest frame
  `proj_len()` admits on each shape: the rows of `_longest_rows()`, each shape from 20 to
  80, issued now and 120 months on, 720 and 840 months, no committed point's.
- *The NaN tests hold at both stages:* all 7 cases pass on a scratch copy of jplib at
  Term's E step (`e5d044c`), its module given the block, as here.
- *The audit, rule by rule.*
  - Settled by Medical's E step:
    - *Every check held to fail a NaN residual:* gap fixed, the NaN tests above.
    - *A ledger that would outrun its cap refused at its inputs:* holds; Term has no
      ledger a cap bounds, its decrements being rates `Data` and `proj_len()` hold to 0 to
      1, and its caps binding on the product, as the caps' test shows.
    - *A menu a binding variant must leave held by References:* holds; the one bound a
      variant moves, `term_y_max`, is a Reference refused in `proj_len()`, and T2's
      20-year variant reads on its own model; no variant leaves the 歳満了 menu.
    - *C2 freezes a path only where the shipped References bind it:* holds; Term's spec
      has no `derived_refs` row.
    - *Each threshold at equality and one float past it, infinity beside NaN:* gaps
      fixed. `Data`'s ranges one float past with `math.nextafter`, the count, the waived
      and cohort's shares, the pool's two columns and the tables' mortality and lapse
      rates, with infinity; at equality, a count and a cohort's share of 0, a waived share
      of 1, the per-issued column at 1, a lag of no lives, and the tables' rates at 0 and 1
      (a new test); each cap at its bound and one float either side (a new test); the
      module rates one float past either end, NaN and infinity, infinity new for the four
      rates; the window at 0, one float below it, and one float past 3 years, its
      wholeness edge, the window having no upper bound, NaN and infinity.
      pandas read every such float back; no case needed the first float it could.
    - *Every frame bounded by the bound its caches are sized from:* holds; the ceiling,
      the term's bounds, the menu and the horizon bound the frame, and the pool's lags the
      months in force.
    - *Rates read in cover alone, by the reports and the checks:* holds; the outside-cover
      test runs the reports and checks, and `result_pols`'s rates are 0 outside cover.
    - *The every-state test on each set of inputs whose states differ:* holds since the
      rework; it asserts which states each set moves, and `_states_apart` compares the
      pool's two columns lag by lag, which at the review it did not.
  - Settled by WholeLife's E step:
    - *A Reference every point reads held on every point:* gap left at the step, and fixed
      by the rework under §4's restated rule (*The review and its rework*, item 1).
    - *A balance carried in held to the test its being in force records:* holds as far as
      Term carries state: the shares and the per-issued pool to 0 to 1, the pool's lags to
      `min(W, d)`, the premium of the term under way to a whole number of yen above 0
      where it is read.
    - *A floor no accepted input reaches:* holds; Term's floors and caps are reached by
      accepted inputs, the loading's at a `sel_lapse_ref` below the share, the tolerance's
      at a count below 1, the caps by the caps' test.
    - *Each refusal's message asserted whole:* held in part: every `_refused` call passes
      the whole message, `invalid timing` being S's whole message, but `_refused` is a
      substring test, so a bound printed as set passed where the message ends in it; since
      the rework `NOT_ISSUED` asserts each message whole, and the W1 tests theirs.
    - *A tolerance scaled by a count tested where the counts part:* gap fixed, the pool
      carried at a count of 0.
    - *The annual chassis's every-state months:* does not apply; Term is monthly.
    - *Models scoped to classes:* gap left, a restructuring the module's peak does not
      need, 2.12 GB by default (*Carried*).
  - Settled by IncomeTerm's C step:
    - *The sample can hide a spec's size:* holds; the derivation test asserts the spec's
      whole dict, the inner widths among them, and catches the `lag` fault at 719, where
      the sample reaches 36, without a build.
    - *Each Reference a refusal prints has a refused int case:* gaps fixed,
      `decline_base` and `decline_max` at the int 2 and `ln_cap` at 29,000,000, in T5
      and in the compiled refusal test; the four module rates, the window and the bounds
      had theirs.
    - *A domain chosen is said to be chosen:* gaps fixed in `proj_len()`'s docstring, the
      cells' and the page: the module rates below 0, the decline's and `ln_take_up`'s
      both ends, a share's range, and the window's whole years, the contract's [S1],
      where 2.5 years of whole months would project.
    - *C6 with each engine's run starting below a load of 2:* holds, rerun so
      (*Measured*).
    - *The stack where each chain runs deepest:* holds; Term's frame ends with its cover,
      so each head's deepest call is at the frame's end, rebisected on this step's build
      (*Measured*): no head moved.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, beside other agents' runs, the 1-minute load 1.5 to 4 through the gate:
- A build takes 82 s with gcc, its peak 650 MB (load 2.3 at its start).
- *C6*, rerun as §4 settles since IncomeTerm's C step: `python tools/bench_sec_cy.py
  jplib/term_life` on one build of this step's model, run until three of its runs had every
  engine's run start at a 1-minute load below 2, as the tool's own line reports it: 1.09 to
  1.71, 1.15 to 1.73 and 1.02 to 1.76. Eight others, whose engines started at 2.06 to 3.31
  beside other agents' builds and benches, were set aside, and a ninth was stopped while
  another agent's bench ran; after it, each run waited for no other bench to be running.
  Each figure the median of the three, the range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,012 | 0.819 ms (0.758–0.831) | 1.42 ms (1.30–1.50) | 97 MB |
  | export | 612 | 11.3 ms (11.0–11.4) | 12.0 ms (11.6–12.6) | 97 MB |
  | modelx | 126 | 274 ms (264–279) | 273 ms (266–284) | 149–150 MB |

  - On `net_cf` the compiled model runs 13.9 times its export (13.2 to 14.8) and 341 times
    modelx (330 to 348); on `result_cf` 8.4 (8.2 to 9.2) and 189 (187 to 210). M2's
    figures before the step were 0.956 and 1.56 ms compiled, 12.2 and 8.1 times its
    export; the step trades a product by the count for an array read in three cells, and
    the difference is no more than the shared machine moves a run.
  - The compiled peak grows by less than 0.1 MB over 6,012 points; modelx's by 52.5 to
    52.7 MB over 126. `Data` takes 0.10 to 0.11 s, the frames 0.07 to 0.09 s; every run
    sums `net_cf` to 2,194,547.498 a copy, as before the step.
  - The tool warned that the model's files were newer than the build: the rebase had
    rewritten them unchanged. The model exported afresh is the build's export, file for
    file.
- *Stack.* Each head cold on a row of its own at the longest cover of each shape, issued
  now and 120 months on, every switch that ships off on, by bisection in steps of 8 KiB on
  this step's build: `net_cf` and the count's head ran on 192 KiB and not on 184, the
  cohort's share on 160 and not 152, the waived share on 144 and not 136, every head in one
  child on 192: M2's figures, which the page keeps. The test's bracket: 192 KiB ran and
  160 not, and the 1 MiB thread and the main thread ran.
- *Times and peaks*, each `wait4`'s peak of the largest process, on the rebased tree, the
  modules on the final one:
  - the module without the compile tests, by default, 336 passed and 200 skipped, in 4 min
    23 s (263 s; 269 s wall, 265 s CPU), its peak 2.16 GB, the load 2.70 at its start and
    3.20 at its end: within J6's five minutes, an upper bound beside other work; before the
    extract test, 335 and 199 in 4 min 24 s at a load of 1.51 to 3.33;
  - on the full grid, `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 536 passed, in 7 min
    54 s (474 s; 474 s CPU), its peak 2.34 GB, the load 2.5 to 3.2;
  - IncomeTerm's module, its extract test added: by default 357 passed and 242 skipped in
    3 min 28 s (208 s), its peak 2.42 GB, and on the full grid 599 passed in 6 min 17 s
    (378 s), its peak 2.35 GB, the load 2.5 to 3.2;
  - the `term_life` shard, 13 tests, by default 5 min 6 s (307 s), its peak 3.36 GB, and
    under `JPLIB_SEC_FULL=1` 6 min 55 s (415 s), its peak 3.59 GB, the load about 3, on
    the tree before the extract tests, which add no compile test;
  - the `toolchain` shard, 1 test, 43 s on either grid, its peak 368 MB;
  - the conventions suites with the harness's and the support's tests, 591 passed and 13
    skipped, in 7 min 27 s, its peak 2.93 GB;
  - `doccheck.py`, 565 pages and 0 warnings or errors, in 4 min 7 s, its peak 1.49 GB.
- *Python 3.11* (a venv here, 3.11.18): Term's three guarded tests, the guard's passing
  and the other two skipping at the guard, naming 3.11.

**Gate.** Every item of the orchestrator's, on the rebased tree, `bb8ba48` and the three
commits before C6's as they stood before Medical's C review reached them; then, on the
final commits, the parts the extract tests reach: both modules by default and on the full
grid, and the conventions' tests that parse the SEC modules:
- the module by default and on the full grid, and both grids of the `term_life` and
  `toolchain` shards under `JPLIB_REQUIRE_CYTHON=1`, as *Measured*, all passing;
- the conventions suites, `test_compiled_conventions_jp.py` and
  `test_model_conventions_jp.py` with `test_sec_support_jp.py` and
  `test_check_sec_harness_jp.py`, and Term's three tests on Python 3.11, as *Measured*;
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC` and `Medical_JP_SEC`: each "the generated files
  are current" and "reproduces its fingerprint";
- `check_sec_harness.py`: jplib's harness agrees with uslib's outside the product specs,
  149 statements compared, 77 and 39 set aside; uklib's too;
- `doccheck.py` 0, and again on the docs' commit with C6, 565 pages, in 3 min 47 s;
  `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the two pages it
  regenerated; `md_lint.py` over jplib 0;
- the names search on `lapse_pool_sec.csv`, the one CSV changed, case-insensitive, for 55
  terms, every publisher, short name, product and document code `term_life/sources.md`
  cites, Japanese and romanized: no hit; `model_point_table_sec.csv`, regenerated
  unchanged, none either;
- the rebase onto `bb8ba48` met no conflict: this step adds nothing to the workflow, the
  registry or the conventions, and its harness lines are Term's product spec's; the
  `cython_jp` matrix stays the base's, `[toolchain, term_life, income_guarantee,
  medical]`. The base has since moved to `905cfa2`, WholeLife's C step, after the gate;
  `git merge-tree` merges the four commits onto it without a conflict, and they were not
  rebased again.

**Faults.** Each fault was injected into a scratch copy of the tree, one at a time, by a
script of the builder's, and each run held to the test meant to catch it; 21 were injected
and 21 caught.
- *The pool written per policy in force again,* the generator dividing by S's count, 0 at
  a count of 0, the CSV regenerated, and the three cells multiplying back by the count and
  by `cohort_frac_init()`: the count-0 test, its row's pool 0 in both columns, and the
  pool-at-0 check test, its pool 0.
- *The cohort's share reading the counted column,* and *the count's pool reading the
  per-issued one:* T4, each.
- *The per-issued bound dropped:* T5's case of the float past 1. *Made strict, 1
  refused:* the edges test.
- *The per-issued reader's check below lag 1 dropped,* and *past the last:* the padding
  test, each.
- *The pool's tolerance back to `max(policy_count(), 1)`:* the pool-at-0 check test.
- *A check's loop a month late,* `check_pols_roll_fwd` from `t = 1`: the NaN test at the
  first month. *A month short,* `check_net_cf` to `proj_len() − 2`: the NaN test at the
  last month.
- *A check written `not any(abs(r) > tol)`,* `check_pols_payer`: the NaN test at either
  end and the NaN mortality factor.
- *`decline_max`'s refusal printing the Reference as set:* T5's int 2. *`ln_cap`'s:* the
  living-needs case written as an int.
- *The mortality cap compared with an offset,* and *the decline's:* the caps' edge test,
  one float past each.
- *The window's rule passing NaN and infinity:* T5's two cases, the pool's message where
  the window's is due.
- *A mortality rate of 1 refused:* the tables' edge test.
- *Term's `point_id()` written as `idx + 1`,* and *the window's refusal naming its point
  by `idx + 1`:* the extract test, its frame's part; T5's window case passes under both,
  the gap it closes. *IncomeTerm's `point_id()` as `idx + 1`:* its extract test.
- *The spec's `lag` one short, 719,* where the sample does not reach, its largest lag 36,
  so that mx2cy would keep 719: the spec's derivation test, without a build. C4 at the
  contract's extremes reads lag 719 under the 60-year window, and would meet it on a
  build; that build was not made.

**Carried into later products.**
- *Models scoped to classes* for Term's module, at M19, if a later gate's peak needs it.
- *One C6 bench at a time across the streams.* Two agents' benches running at once push
  each other's engine starts past 2, and both set their runs aside: eight of this step's
  were. Its last three runs each waited for no other bench to be running, and two of the
  three were accepted; a stream's C6 may do the same by rule.
- *J6's margin on Term's module,* 9 to 29 s by default after the rework, which took 271 to
  291 s on the shared machine: a case later added to its default run takes its time from
  the default core, as the rework's W1 cases ran one value of each Reference by default.

*The review and its rework.* The review, at `13f323e`, found no number wrong: 478,118
values on the committed points and 5,824,826 on the full splice grid, compared with
`905cfa2`'s model bit for bit; the pool's cells alone moved, by rounding, up to 4 ulps (18
values past 2); no count, cohort share, cash flow or `result_cf` value moved; the refreeze is
the tool's own output, byte for byte. The lag cache, the NaN tests at E and EC, the shard,
the full grid, 3.11 and doccheck stand, and C6 matches a bench of its own (0.807 ms). It
found eight findings, none in the numbers, and injected 18 faults: 12 caught by default, 2
only on the full grid or a build (L1, P4), 1 equivalent on the shipped data (P5) and 3 missed
(T1, T2, B1). The owner paused the work before the rework landed anything. Its tree at the
pause, which held findings 2 to 6 done and 1 and 8 in part, stayed uncommitted in the
builder's worktree, off the branch, and at the resume was carried onto `51e532a` without a
conflict; on it Term's module by default had taken 4 min 43 s (286 s of CPU). Each item, as
decided, and how it was answered:

1. *W1* (finding 1; §4's rule), `200ec45`, in the shape Medical (`7fff80e`, `ab458ba`) and
   WholeLife (`dc8c79d`) landed. The probe came first, on `51e532a`'s model (*The probes*,
   below). `proj_len()` refuses, first, on every point, each by name, the float printed, the
   values it found against the rule: the five bounds not finite, `x - x == 0.0`, then not
   whole, before any `int()` in a message; `mort_age_shift` other than 0 or 1; an infinity
   of `mort_be_factor`, `sel_lapse_lambda`, `sel_lapse_ref`, `decline_beta` and
   `comm_new_term_rate`, as "a finite number or NaN", NaN in each staying accepted, the cap
   and NaN-input tests' route; and `roll_fwd_tol`, `cash_tol`, `ln_cap`, `ln_take_up`, the
   waiver's two rates, `reinstate_rate`, `decline_base` and `decline_max` not finite.
   Every check reads `proj_len()` first; `Data` refuses the horizon not finite.
   `NONFINITE_DOMAINS`, 62 values on the extract, each message whole on every point and
   each check refused under a tolerance, runs 20 by default (`NONFINITE_CORE`: each bound
   where the probe found it breaking, the tolerances and the infinity-only five at +inf,
   the flag and the rest at NaN) and every value on the full grid; the horizon's test
   takes the three; the compiled refusal test takes the 42 float values, and `UNHELD` the
   bounds' and the horizon's 18 non-finite values, on which the compiled model raises as
   each is set, `ValueError` at NaN and `OverflowError` at an infinity, and the bounds'
   five non-whole ones, which it truncates. `HELD_NONFINITE`, the 26 values no point
   refuses, is held by `test_a_value_no_point_refuses_fails_a_check_or_changes_no_number`
   over the 18 committed points, check_net_cf False or every check True and both reports
   the shipped model's bit for bit on the points named: the inflation on 15 and 17, the
   commission at 更新 and the decline's elasticity at NaN on the eight with no renewal in
   frame, 3, 5, 6, 9, 14, 15, 16 and 17, the living-needs discount rate on the fifteen
   without living needs; each Reference at NaN by default, both infinities on the full
   grid. No NaN-bound or NaN-input case set a value now refused; `MODULE_RATES`' NaN and
   infinity rows became `NONFINITE_DOMAINS`'.
2. *One count issued* (finding 2), `5af9406`. `Data.lapse_pool()`'s eighth rule, naming the
   lines: on every lag `lapse_pool_init` is `N` times `lapse_pool_frac_init`, `N` the
   point's `policy_count` over its `cohort_frac_init` where that share is above 0, and
   otherwise the ratio at the lag of its largest lives per policy issued, to `1e-12` of the
   larger of the two. `POOL_ISSUED`'s six cases: point 13's per-issued column doubled,
   refused on lines 110 to 145; a lag 3e-12 above refused and 5e-13 above read; a count
   and its lives doubled read; a point counting none read, and a lag of it halved refused.
3. *The tolerances' pool lives* (finding 3), `5af9406`. The pool-at-0 check test's row is
   variant 10's, the waiver and living needs on, its pool a million lives, and each of the
   four residuals the scale serves is asserted past its unscaled tolerance, so that only
   the pool's lives in each tolerance close it: T1 and T2 are caught by default.
4. *`Data`'s labels by default* (finding 4), `5af9406`. T5's malformed-table fixture is
   relabelled off its positions, as `EXTRACT_LABELS` is, its messages relabelled with it;
   the extract test's `Data` part is dropped, its frame's part 413 refusals at the end of
   the rework (293 at `5af9406`, before W1's cases). L1 is caught by default.
5. *`issue_age_max`* (finding 5), `5af9406`. `{"issue_age_max": 64.0}` is in `NOT_ISSUED`,
   and the test asserts each message whole: a substring would pass "64.0" for "64", the
   message ending in the bound (§4). B1 is caught by default.
6. *S's count issued* (finding 6), `5af9406`. Generated from S counting 2.0 policies issued
   on point 8, restated at 125, committed point 13, the counted columns are twice S's at 1
   and the per-issued ones the same. P5 is caught by default.
7. *The tolerance's scale* (finding 7). The line is in *Departures and precisions* above;
   the page's *Departures* has carried the row since the pool step.
8. *The record* (finding 8). Corrected above: the pool's moves up to 4 ulps, 18 values past
   2; the derivation test, which now holds each cell's parameters by default (P4); the
   every-state test, whose `_states_apart` now compares the pool's two columns; the
   window's line, its wholeness edge; C6's export ratio, 13.2 to 14.8. And the tree at the
   pause was kept, as said above.
9. *IncomeTerm*, `2a87c4d`, a commit of its own. Finding 2's rule for its pipeline,
   `Data.reinst_pipeline()`'s ninth, with `PIPELINE_ISSUED`'s five cases, the edges test's
   first-month row and the instant test's written lag keeping the two columns one count
   issued. M22's finite-base half: `NAN_INPUTS` gains a NaN and an infinite expense
   inflation, check_net_cf False and every other check True on the anchor's twin; the
   overflow test takes +inf, the cell and the report E's values, every column S's in
   cover and, past expiry, the expense its guard's 0 where S's, no policy times infinity,
   is NaN; a compiled test holds both inputs cell by cell on the anchor's twin. The W1
   probe and §4's rule in Medical's and WholeLife's shape: `proj_len()` refuses, first, on
   every point, the four age bounds, `annuity_pv_max` and `reinst_window_m` not finite, an
   infinity of `mort_be_factor` or `sel_lapse_lambda`, and the tolerances and the seven
   module References not finite; every check reads `proj_len()` first, the guarantee's
   arithmetic and the class factors' check among them, whose ranges are not the frame's;
   `Data` refuses the horizon not finite. `NONFINITE_DOMAINS` 49 values, 17 by default;
   the compiled refusal test the 34 float ones, `UNHELD` the int References' 18;
   `HELD_NONFINITE` 26 values, unchanged on points 13, 14 and 16, valued at or past
   expiry, for the mortality factor, the loading and the acquisition and maintenance
   expenses, on those and 12 and 19 for the inflation, and on every point for the
   loading's reference, which the loading reads only while it is on. The NaN lag of
   `NAN_INPUTS` and `SHORT_PIPELINE`, and `MODULE_RATES`' NaN rows, became T5 cases.
   `NOT_ISSUED` asserts each message whole, each of the four bounds written as a float.
10. *M22's finite-base half for Term*, `981f9e6`, a second round, the §4 item applying to
    every rework. `NAN_INPUTS` gains an infinite expense inflation beside the NaN one,
    check_net_cf False and every other check True on the anchor's twin, and the overflow
    test takes `INFINITE_BASES`, the inflation at +inf: the cell and the report return,
    S's and SEC's alike, the infinity S's power gives, every column of the report S's to
    T1's 1e-9 over the frame, which is cover. Both run on the full grid, the second values
    of the inflation whose NaN runs by default. And both pages' compiled sentence, which
    read as `IndexError` for an int Reference set to NaN or an infinity, names
    `ValueError` and `OverflowError`, raised as it is set, naming nothing (`981f9e6`,
    `5e94fe1`), Term's keeping the truncation of a bound that is not whole.

Decided without asking: `mort_age_shift` became a float, 0.0, refused unless 0 or 1 in both
engines, as Medical made `los_prob_tol` one; the bounds stay ints, refused in modelx, held
compiled by `UNHELD`; the five whose infinities alone are refused say "a finite number or
NaN"; IncomeTerm's age bounds are refused not finite alone, WholeLife's shape, where Term's
item 1 refuses them not whole too, and its mortality factor and loading at both
infinities, though the probe found only +inf absorbed, as Term's five; and IncomeTerm's
`NOT_ISSUED` asserts whole, §4's rule, with two float cases more. At landing the
coordinator decided the builder's two questions: IncomeTerm's bounds stay refused not
finite alone, §4's rule being about values that are not finite and its page saying to set
each bound as a whole number, as WholeLife's and Medical's do, where Term's refusal of a
bound that is not whole is its own review's item 1; and J6 stands, Term's module taking
271 to 291 s by default on the shared machine, its margin carried (*Carried into later
products*).

*The probes*, each Reference at NaN, +inf and −inf on `51e532a`'s model read for the
setting, every committed point projected, its reports and checks read. "Read": every check
True and every number finite; "fails": some check False; "refused": by name;
"OverflowError": the message's `int()` raising, naming nothing. A number alone counts
points; "points" names them by `point_id`.

Term, 29 References, 87 settings, 18 points, 11 minutes. The 年満了 points are all but 3,
6, 9 and 15, the 歳満了 ones:

| Reference | NaN | +inf | −inf |
|---|---|---|---|
| `issue_age_min` | read, 18 | OverflowError, 18 | read, 18 |
| `issue_age_max` | read, 18 | read, 18 | OverflowError, 18 |
| `term_y_min` | read, 18 | OverflowError, 14 年満了; read, 4 | read, 18 |
| `term_y_max`, `renew_ceiling_max` | read, 18 | read, 18 | OverflowError, 14 年満了; read, 4 |
| `mort_be_factor` | fails, 18 | read, 18 | fails, 18 |
| `mort_age_shift` | read, 18 | read, 18 | read, 18 |
| `sel_lapse_lambda` | fails, 18 | fails, 10; read, 8 | fails, 18 |
| `sel_lapse_ref` | fails, 18 | read, 18 | read, 18 |
| `decline_base`, `decline_max` | refused, 14 年満了; read, 4 | the same | the same |
| `decline_beta` | fails, 10; read, 8 | read, 18 | read, 18 |
| `comm_new_term_rate` | fails, 10; read, 8 | fails, 10; read, 8 | read, 18 |
| the three expenses, `comm_init_rate`, `comm_renewal_rate` | fails, 18 | fails, 18 | fails, 18 |
| `inflation_rate` | fails, 16; read, points 15 and 17 | the same | the same |
| `ln_cap` | read, 18 | read, 18 | refused, points 6, 9 and 15; read, 15 |
| `ln_interest_rate` | fails, points 6, 9 and 15; read, 15 | the same | the same |
| `ln_take_up` | refused, points 6, 9 and 15; read, 15 | the same | the same |
| `wop_inc_rate`, `wop_rec_rate` | refused, points 7, 12 and 18; read, 15 | the same | the same |
| `reinstate_rate` | refused, points 8 and 13; read, 16 | the same | the same |
| `reinstate_window` | refused, 18 | refused, 18 | refused, 18 |
| `roll_fwd_tol`, `cash_tol` | fails, 18 | read, 18 | fails, 18 |
| `Data.future_horizon_mth` | read, 18 | read, 18 | OverflowError, `Data` |

The eight read at `sel_lapse_lambda` +inf and at NaN of `decline_beta` and
`comm_new_term_rate` are the points with no renewal in frame. After the rework each value
against the rule, and both infinities of the five whose infinities a cap or floor absorbed,
is refused by name on all 18; the rest fail a check on every point they reach and change no
number on the points the held test names. In IncomeTerm likewise on all 21, `commute_rate`
and `reinst_int_rate` as before.

IncomeTerm, 28 References, 84 settings, 21 points, 9 minutes:

| Reference | NaN | +inf | −inf |
|---|---|---|---|
| `issue_age_min`, `expiry_age_min` | read, 21 | OverflowError, 21 | read, 21 |
| `issue_age_max`, `expiry_age_max` | read, 21 | read, 21 | OverflowError, 21 |
| `annuity_pv_max` | read, 21 | read, 21 | refused by the cap's words, 21 |
| `mort_be_factor` | fails, 18; read, points 13, 14 and 16 | read, 21 | fails, 18; read, 3 |
| `sel_lapse_lambda` | fails, 18; read, points 13, 14 and 16 | fails, 10; read, 11 | fails, 18; read, 3 |
| `sel_lapse_ref` | read, 21 | read, 21 | read, 21 |
| `expense_acq`, `expense_maint` | fails, 18; read, points 13, 14 and 16 | the same | the same |
| `expense_claim`, `expense_annuity`, `comm_init_rate`, `comm_renewal_rate` | fails, 21 | fails, 21 | fails, 21 |
| `inflation_rate` | fails, 16; read, points 12, 13, 14, 16 and 19 | the same | the same |
| `commute_rate`, `reinst_int_rate` | refused, 21 | refused, 21 | refused, 21 |
| `ln_take_up`, `ln_cap`, `ln_defer_m` | refused, points 5 and 19; read, 19 | the same | the same |
| `wop_inc_rate`, `wop_rec_rate` | refused, points 7, 17 and 21; read, 18 | the same | the same |
| `reinst_rate` | refused, points 8, 15 and 16; read, 18 | the same | the same |
| `reinst_lag_m` | refused, points 8, 15 and 16; fails, 18 | the same | the same |
| `reinst_window_m` | read, 21 | read, 21 | OverflowError, points 8, 15 and 16; read, 18 |
| `roll_fwd_tol`, `cash_tol` | fails, 21 | read, 21 | fails, 21 |
| `Data.future_horizon_mth` | read, 21 | read, 21 | OverflowError, `Data` |

*Measured in the rework*, on the shared 4-CPU machine, the 1-minute load 0.3 to 1.2:
- J6. Term's module without the compile tests, by default, 364 passed and 255 skipped in
  4 min 40 s (279.6 s; 285.7 s wall, 286.3 s CPU), its peak 2.07 GB, at a load of 0.32 to
  1.14, the W1 tests in it and no case moved to the full grid: within five minutes, as the
  pause's 4 min 43 s was; at `5af9406`, 344 and 199 in 263.4 s. IncomeTerm's, by default,
  385 passed and 290 skipped in 3 min 51 s (231.1 s; 237.4 s wall, 238.0 s CPU), its peak
  2.42 GB. After the second round, whose two cases run on the full grid, Term's by default
  364 passed and 257 skipped in 291.2 s (296.8 s wall, 298.1 s CPU) and, run again, 271.2 s
  (276.7 s wall, 278.5 s CPU), its peak 2.13 GB: the shared machine's spread about the first
  round's 279.6 s, no case having joined the default run.
- No timed cell moves, and C6 was not rerun: the reports' cells are unchanged but for
  `proj_len()`, which every report reads first, its value cached for the point, and which
  gains up to 25 comparisons of References, once per point.

*Faults in the rework*, each injected into a scratch copy of the tree, one at a time, and
each run held to the test meant to catch it: 60 injected and 60 caught, 55 by default and 5
on the full grid, none on a build.
- Term, 35. Rule 8 dropped: its three refused cases. The pool dropped from the roll-forward's
  tolerance (T1), and from the cash flow statement's (T2): the pool-at-0 test. A `Data`
  refusal naming positions (L1): six malformed cases. `issue_age_max` printed as set (B1):
  the 64.0 case. The per-issued column not divided by S's count issued (P5): the
  count-issued test. A pool accessor's parameter renamed off its cache (P4): the
  derivation test. The generated pool blind to S's lapses: the every-state test, its pool
  columns no longer apart. Each of the 25 W1 refusals dropped: its case, the five not-whole
  ones on the full grid, their cases being the full grid's. The horizon's: its test.
  `min(1e12, expense_acq)`, reading an accepted NaN as the cap: the held test at NaN. Each
  of the five checks already ranged over `proj_len()`, so one not reading it first is no
  fault here.
- Term, in the second round. The finite-base term dropped from `inflation_factor`: the NaN
  inflation's case of the NaN-input test by default, on the `TypeError`; on the full grid
  it, the infinite inflation's and the overflow test's infinite base.
- IncomeTerm, 24. Rule 9 dropped: its three refused cases. The finite-base term dropped:
  the NaN-input test's two inflation cases and the overflow test's infinite base, each on
  the `TypeError`. `expiry_age_max` printed as set: its float case. Each of the 17 W1
  refusals dropped: its case. The horizon's: its test. The guarantee's arithmetic and the
  class factors' check each not reading `proj_len()` first: `roll_fwd_tol` at +inf's case.
  `min(1e12, expense_acq)`: the held test at NaN.

*Gate of the rework*, on the first round's tree, `2a87c4d`, one heavy run at a time:
- Term's module without the compile tests by default, as *Measured*, and on the full grid,
  `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 619 passed in 8 min 24 s (504.1 s; 511.9 s
  wall), its peak 2.16 GB; IncomeTerm's by default, as *Measured*, and on the full grid 675
  passed in 6 min 58 s (418.2 s; 424.7 s wall), its peak 2.40 GB;
- the `term_life` shard under `JPLIB_REQUIRE_CYTHON=1 JPLIB_SEC_FULL=1`, 13 passed in 6 min
  59 s (418.8 s; 422.2 s wall), its peak 3.37 GB, the compiled refusal test with its
  non-finite cases and `UNHELD` among them; the `income_guarantee` shard, 17 passed, the two
  cases of a base not finite among them, in 6 min 4 s (364.4 s; 370.0 s wall), its peak
  2.37 GB;
- `test_compiled_conventions_jp.py`, its `HELD_BEFORE_THE_GUARD` pins among it, 57 passed
  in 8 min 44 s; `test_model_conventions_jp.py`'s cases of the two models, 64 passed and 2
  skipped;
- on Python 3.11 (3.11.18), each model's three guarded tests: the guard's passing and the
  other two skipping at the guard, naming 3.11;
- `check_sec_harness.py`: jplib's harness agrees with uslib's outside the product specs,
  149 statements compared, 77 and 40 set aside, and uklib's, 77 and 76;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC` and `Medical_JP_SEC`: each "the generated files
  are current" and "reproduces its fingerprint", so no number moved and nothing was
  refrozen;
- `md_lint.py` over jplib 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0
  files; `doccheck.py` 565 pages and 0 warnings or errors, in 3 min 44 s;
- no CSV changed, so no names search was due.

And on `5e94fe1`, after the second round: Term's module by default, as *Measured*, and on
the full grid 621 passed in 8 min 21 s (501.2 s; 507.1 s wall), its peak 2.19 GB;
`gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC` and
`IncomeTerm_JP_SEC`, each current and reproducing its fingerprint; `md_lint.py` over jplib
0; `doccheck.py` 565 pages and 0 warnings or errors.

At landing, `5e94fe1` fast-forwarded onto `claude/sharp-galileo-4xqc1l`:
`check_sec_harness.py`, 149 statements compared, 77 and 40 set aside;
`gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the four jplib SEC
models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0; jplib's
tests collected, 3,938; the reworked tests of both modules by default, the W1 probe's
cases, the held test's, the horizon's, one count issued's, the bounds', the NaN-input,
NaN-residual and overflow tests', the pool at a count of 0, the generator's count issued,
the malformed pool and pipeline and the extract, 179 passed and 107 left to the full grid,
in 99 s; `doccheck.py` 565 pages, 0 warnings or errors, in 225 s; each commit's trailers
present.

### 6.2 Survivor income term (収入保障保険) — `IncomeTerm_JP_SEC` (E: M, C: M)

*Today:* the policy clock, `t = 0` the first policy month, and a frame longer than cover:
`proj_len() = N + G − 1`, `N = 12 × (expiry_age − issue_age)`, `G` the 最低支払保証期間 (24 or 60), the
last `G − 1` rows carrying only the ledger. Frames are 443 (points 1, 2), 263 (3, 5), 383 (4,
9), 419 (6), 143 (7) and 119 (8, `G = N = 60`, where the run-off is half the claims). All nine
points are new business at issue: no duration column, and no `_init` column but the count
issued, `pols_if_init`, 1.0 on every point (the constant 1.0 until M0 item 0). S has no in-force
mechanism, so nothing of S's can be restated. Instead a scratch prototype, S's cells rebased
onto the valuation clock and carrying the state below, restated S's nine points and six variants
at about 40 months each that straddle the events, 652 rows with three future rows a point. It
reproduced S from the restated month in 2.95 million values: every count, premium, expense,
commission and rate bit for bit, the ledger and `net_cf` to 2.0e−13 and 3.7e−13 relative (the
opening sum is ordered differently), every check passing, zeros before issue; at λ = 0.25 the
same. Dropped in turn: without the streams in payment, claims at `t = 0` are 67 to 100 % low;
one column for them is exact to `d = N − G + 1`, then the claims left are up to 47 % low
(anchor) and 94 % (point 8), every check passing; dropping the waived share, the pool and the
cohort share moves premiums up to 0.53 %, the count 0.72 % and deaths 17.7 % (λ = 0.25),
respectively.

*E — the opening state* (D6). S's state cells: `pols_if` (through `pols_if_at`),
`wop_waived_frac`, `annuities_if` and `annuities_cum` read `t − 1`; `pols_reinst` and
`annuities_ended` read earlier months. Each column is the value at the start of month 0,
before any month-0 event:
- `policy_count`, the policies in cover before the month's reinstatements, S's
  `pols_if_at(d − 1, AFT_DECR)`: 0 past expiry, and possibly 0 in cover on a point holding only
  streams, since a policy in claim has left the count.
- **The streams in payment, the crux.** A death in month `m` opens a stream ending at
  `max(N − 1, m + G − 1)`. Every death at `m ≤ N − G` ends at expiry, so one column holds them
  all; each death in the last `G − 1` months of cover ends on its own month past expiry, so from
  `d = N − G + 2` the stock is a vector:
  - `annuities_expiry_init`, the streams of deaths at `0 .. min(d − 1, N − G)`, 0 from `d = N`;
  - a companion `annuities_guar_sec.csv` keyed `(point_id, j)`, `j = 1 .. G − 1`, the streams the
    guarantee carries `j` months past expiry (death month `N − G + j`) still paying at `d`: empty
    until `N − G + 2`, at most `G − 1` rows (23 or 59) at `d = N`, and on point 8's shape
    (`G = N`) from `d = 2`. `annuities_ended(t)` reads row `duration_mth(t) − N`, the column at
    0; a stream keeps its key at every valuation date, where a lag would move with `d`.

  Both are counts of streams, a count strand beside `policy_count` as WOL's paid-up count is
  (§6.4), never a ratio to it (past expiry no policy is left to divide by); T4 scales them, and
  each pays the point's `A` (S has no 減額 or 逓増型). They are history (K14): an election changed
  at the valuation date leaves them, where S, from today's flag, opens no stream at all on a
  commutation point. Streams that ended in `d − 1` are not carried, so `annuities_ended` is 0 at
  `t_entry()` (T2 compares it from row 1). `Data`, deriving `N` and `G`, refuses a `j` not whole
  or outside `1 .. G − 1`, a death not before the valuation date, a stream already ended, the
  column above 0 from expiry on and any stock not yet in force; `proj_len()`, a point owing
  nothing or past expiry with a count in cover.
- `wop_waived_frac_init`, S's `wop_waived_frac(d)`, count-free, 0 at issue.
- `cohort_frac_init`, the issued cohort's share in cover, which selective lapsation's
  `1 − l(t)/l_ref` reads (S as `pols_if(t)`, its point being one policy issued). SEC carries
  it as a chain of its own, Term's `cohort_frac(t)`, opened from the column and holding no
  count (§4, *Settled by Term's E step*), not as the ratio `pols_if(t) × cohort_frac_init /
  policy_count`, which Term measured an ulp off under T4 and which divides by zero at a count
  of 0. The chain's reinstatements read the pipeline below per policy issued, from a column of
  its own, since a point in cover can count 0 and still hold lapses. 1 at issue.
- **The reinstatement pool.** `pols_reinst(t)` reads `pols_lapse(t − 6)`. Companion
  `reinst_pipeline_sec.csv` keyed `(point_id, lag)`, `lag = 1 .. min(reinst_lag_m, d)`: the lapses
  `lag` months before the valuation date, in two columns, counted as the policies are, which
  the count reads, and per policy issued, which the share reads, neither dividing (§4; this
  note had them per policy in force until M15's review, finding 1), returning at
  `t = reinst_lag_m − lag`. A Reference sets its length (Term's pipeline, G3), so `proj_len()`
  checks it. At the valuation instant it is the lapses (nothing decrements them), and
  `reinst_rate` applies when they return, a future event.
- No column: premium and class (on the point), initial commission (no clawback), arrears,
  `pay_count`/`pay_end`, and `annuities_cum`, which restarts at `t_entry()` (T2: increments).

*E — rebase* (R1a), 38 sites in 26 cells: `proj_len()`; `policy_year`, `age` (`t // 12`);
`inflation_factor` (D7); the cover test `t < 0 or t > term_m() − 1` in `mort_rate`,
`lapse_rate`, `pols_if`, `prem_due_pp`; `AFT_DECR`'s `t >= term_m() − 1`; `pols_maturity`'s
`t != term_m() − 1`; `pols_reinst`'s `t < reinst_lag_m`, cover test and look-back; the bases
`t == 0` (`pols_if`), `t <= 0` (`wop_waived_frac`), `t < 0` (`annuities_if`, `annuities_cum`);
`commute_pp`'s `pay_count(t)`, `t` as the claim month; the living-needs bar `t >= term_m() − 12`;
`annuities_ended`'s `t == n`, `t > n`, `t − g` and its sum from issue; `t % p`; acquisition and
initial commission on `t == 0`, renewal on `t >= 12`; `check_pols_roll_fwd`'s `range(term_m())`;
the ledger checks' `t <= n − 1`, `t − g + 1`, `min(t, n − 1)`, `min(t, max(n − 1, s + g − 1))`
and two loops from issue, rebuilt from the opening stock as Term's ledger residual is;
`check_pay_count` and its residual, which pass claim months as `t` (re-keyed by `m`); and the
expiry check's `t < term_m()` and `range(term_m(), proj_len())`. Two ends now: cover
(`duration_mth < N`) and the frame (`< N + G − 1`). Before issue `lapse_rate` raises (year 0)
and `mort_rate_base` raises or reads a younger age, behind the cover test; `commute_pp` and
`ln_benefit_pp` are silently wrong (`pay_count` of a negative month exceeds `N`) and are
guarded, but keep S's values past cover, where S's `claims` evaluates them too, for T1. Chains:
the ledger and the waived share one cell a month, the count three (`pols_if`, `AFT_DECR`,
`BEF_LAPSE`), which D5's form takes to one; backward reads `annuities_ended`'s sum from issue (a
loop in one cell, from `t_entry()` in SEC) and `t − G`, `pols_reinst`'s `t − 6`, the checks'
loops; ahead, only the roll-forward's `t + 1` (R2).

*E — inputs, counts and caps.* Expense inflation, `(1 + π)^(policy_year − 1)` in S, moves onto
`(1 + π)^(t // 12)`, the one valuation-clock input; `commute_rate` (at the claim date only: S
commutes no stream in payment), `reinst_int_rate` and the module rates are flat References.
Lapse by policy year, mortality by age (no improvement), the premium cycle, renewal commission,
the living-needs bar and both ends stay on the policy clock. Counts keep `BEF_DECR`,
`BEF_LAPSE` (death before lapse), `AFT_DECR` and add `BEF_NB`; reinstatements join at
`BEF_DECR` with new business. Acquisition and initial commission are per policy at `t == 0` in
S, so on `pols_new_biz(t)` T1 holds at any count. Mortality is `min(1.0, q)` in S, `min(q, 1.0)`
in SEC; no cap binds on the shipped inputs (largest `q` 0.0256), and at `mort_be_factor = 100`
it binds on point 8 from `t = 0`, every check passing: the cap test sets that Reference. Lapse
has no bound, nor do the waiver's incidence and recovery or the living-needs take-up (`Data` and
`proj_len()` refuse each outside [0, 1]). The living-needs `max(0.0, min(ln_cap, gross))` is
bound first on money (a NaN pays the cap), as is `sel_lapse_factor`'s `max(0.0, …)`.

*Splice months:* 1; 5–7 (point 6's semi-annual premium, point 8's first reinstatement and full
pool); 11–13 (anniversary, renewal commission, point 3's annual premium); 47–49 (the last lapse
row); `N − G` to `N − G + 2` (the last stream to end at expiry, the first past it, the
companion's first row: 396–398 on points 1 and 2, 300–302 on 6, 1–2 on 8); 207–209 (the
living-needs cap stops binding on the anchor's shape); `N − 13` to `N − 11` (the final-year bar,
point 5 at 228); `N − 1` (maturity); `N`, `N + 1` (run-off only, the companion at its widest);
`N + G − 2` (a one-row frame). Variants, each a change of S's columns: living needs on point 1
(the cap binds from `t = 0`); waiver and reinstatement on point 3 (a modal premium waived);
waiver on 6 (`G = 60`); reinstatement on 1; living needs and waiver on 8 (`G = N`); commutation
and living needs on 4 (three kinds non-zero). Switched in both: λ = 0.25; inflation 0 (D7).

*C:*
- Arrays: `mort_table` to `[sex, age]` padded from 0; `lapse_table` by policy year, its last year
  an int cell (S reads `tbl.index.max()` per call); a class factor per code, the normalization
  residual a `Data` scalar (S runs pandas per call); companions `[idx, j]` (60) and `[idx, lag]`.
- Decodes: `sex`, `rate_class`'s four codes, `premium_mode` to `prem_cycle` (S's dict literal),
  the four module flags to int64, `annuity_mth`'s `round(v) % 10000` to a `Data` refusal (R16);
  `sex()`, `rate_class()`, `premium_mode()` stay label accessors.
- Codes: `BEF_NB` 0 to `AFT_DECR` 3; `ANNUITY`, `COMMUTATION`, `LIVING_NEEDS`, `LAPSE`, `ALL`.
  **Three kinds can be non-zero in one month,** so the total is Neumaier's loop: with both
  settlement modules on, S's ledger is rounding noise (`annuities_open` ±3.4e−21 in 366 months)
  beside two lump sums, and SEC's commutation points can carry real streams in payment.
- `annuities_ended(N)`'s generator sums up to 817 claim months: a Neumaier loop from `t_entry()`
  over the opening column, so the compiled float is `sum`'s. `claims`' `kind=None` becomes
  `ALL`; the checks' `all(...)` stay (R17), their ledger residuals compiling as loops, quadratic
  in the frame. No `math`, float parameter or uncached cell; the only keyword calls are pandas'
  (`DataFrame`, `Index`, `read_csv`), no cell so named.
- The zero discount: `annuity_certain_factor` divides by `1 − v`, so a `commute_rate` of 0, or
  one whose monthly `v` rounds to 1 (1e−17), raises on **all nine points**: `claims` evaluates
  `commute_pp(t)` with the module off. SEC returns `n` at `v = 1` (Term's M2 departure), and
  `proj_len()` refuses a rate not finite above −1.
- Caches: `t` to 12 × (90 − 20) + 60 − 1 + 120 + 2 = 1,021; `t × 4` timings, `t × 5` kinds; `m`
  0..898 (`commute_pp` reads `pay_count` at every frame month); `n` 0..840. S raises outside its
  bounds (issue age 20–70, expiry 45–90 above it, `G` in {24, 60}, `A` ≥ ¥50,000 on ¥10,000
  steps) but truncates a non-whole age or `G` (30.7 → 30), accepts `A` = 150,000.4 and omits the
  ¥300,000,000 年金現価 cap; `proj_len()` holds the cache bounds by lower-case References.
- Never reached: all 73 cells are reached, but no cell calls `pols_if_at(t, BEF_DECR)`.

*S's own defects met* (refused in SEC's `Data` or `proj_len()`, not fixed in S):
- `Data` validates nothing. A blank flag reads True (`bool(NaN)`): a blank `commutation` on point
  1 commutes every claim, every check passing. A blank premium is NaN in all 443 rows; a
  negative one projects; a blank mortality rate is certain death through `min(1.0, q)` (point 3:
  `pols_if(1) = 0`, every check passing); a lapse rate of 1.5 makes the counts complex.
- No `Projection` Reference is validated: `reinst_lag_m` of 0 or −3 raises `DeepReferenceError`
  (a cycle through `pols_reinst`, `pols_lapse`, `pols_if`), 7.5 projects on float keys;
  `wop_inc_rate = 1.5` makes premiums complex; `ln_take_up = 1.5` takes point 5's ledger to
  −0.0052, every check passing; `sel_lapse_ref = 0` divides by zero.
- With both settlement modules on, the ledger is noise of either sign, to −3.7e−20, which
  `check_annuity_ledger` passes and the conventions' `annuities_if >= 0.0` would fail.
- The envelope test checks the shipped table only; no test projects a point outside it.

*Names:* the four CSVs, every column, searched case-insensitively (NFKC, casefold) for 81
publishers, brands, hosts, products, riders and document and print codes `sources.md` cites
(S1–S17): no hit. The only proper name is 生保標準生命表2018, the IAJ's table.

*S tests:* `test_the_inputs_live_beside_the_model_and_mark_their_provenance` pins the exact four
CSVs beside the model, so any `*_sec.csv` fails it, as does the conventions'
`test_every_csv_beside_the_model_is_actually_read`. The `_S` suffix and `parameters ==
("point_id",)` (EC is `idx`) fail a registered SEC model; `INPUT_FILES` and
`EXTRA_POINT_ASSERTIONS` are keyed by name, the ledger assertion needing a tolerance for a
both-modules row. `model_copy` and the round trips copy every `*.csv`, harmlessly.

#### Measurements

On the shared 4-CPU machine (load 4 to 8 from other analyses), Python 3.13, modelx 0.33.0,
pandas 3.0.5, every run on a scratch copy of the product; nothing under `lifelib/` was written.
- *S, all nine points:* read 0.38 s; `result_cf`, `result_pols` and the seven checks 5.2 s;
  129,570 cache entries; every check True on every point; 73 of 73 cells reached, `pols_if_at`
  only at `AFT_DECR` and `BEF_LAPSE`.
- *Frames* (`proj_len`, `N`, `G`; claims after expiry): 1: 443, 420, 24, ¥2,645.21 (0.60 %);
  2: 443, 420, 24; 3: 263, 240, 24 (1.37 %); 4: 383, 360, 24 (commutation, no stream); 5: 263,
  240, 24; 6: 419, 360, 60 (4.41 %); 7: 143, 120, 24 (4.22 %); 8: 119, 60, 60 (50.3 %); 9: 383,
  360, 24. Largest `q` 0.0256 (point 8, `t = 59`); largest lapse rate 0.09.
- *Cold depths*, by modelx's stack trace on a model just read. `net_cf(T − 1)`: 452 on point 1
  (443 `annuities_if` + 9), 152 on 7, 128 on 8; at the longest cover (issue 20, expiry 90,
  `G = 60`, `T = 899`) 908, the same with waiver, reinstatement and λ = 0.25 and with living
  needs, and 872 at `G = 24` (`T = 863`). `net_cf(N − 1)`: 1,264 on point 1 (419 `pols_if` +
  838 `pols_if_at` + 7), 184 on 8, **2,524 at the longest cover**, the deepest. Cold
  `pols_if(N − 1)` 1,261 and 2,521; `annuities_if(898)` 905; `wop_waived_frac(898)` 899;
  `annuities_cum(898)` 906. modelx's chain limit is 100,000 and Python's recursion limit
  1,000,000 after the import, so S runs them; compiled, they meet the C stack.
- *Prototype depths* (chains stop at `t_entry()`): the anchor valued at 397, `net_cf(45)` 55
  and its last covered month 73; at 419, 33; at 420, 30; at 441, 9; point 8 at 60, 66; a row
  issued 120 months on, 452.
- *Splice:* 652 rows, 2,948,943 values, 4,302 companion and 658 pool rows (at most 59 and 6 a
  row), 431 s; λ = 0.25 on 120 rows, 421,155 values, ledger 2.7e−13, the rest exact. The
  prototype read its tables with `float_precision="round_trip"`: pandas' default parser misread
  the scratch writer's `%.17g` texts by up to 8.1e−13 relative, which `uk_sec_support`'s writer
  already prevents.
- *Ablations* (per row, frame sums and `t = 0`, points 4 and 15 left out): streams dropped,
  claims −3.0 % (anchor, `d = 7`), −17 % (49), −91 % (398), −96 % (419), −100 % past expiry,
  and on point 8 −19 % at 13 and −69 % at 48; one column, exact to `N − G + 1`, then −0.02 %
  (398), −1.9 % (408), −47 % (419) on the anchor, −55 % on 3, −85 % on 6, −66 % on 7, −94 % on
  8 at their last covered month; waived share at 0, premiums +0.02 % to +0.53 %; no pool,
  count −0.07 % to −0.72 %, premiums −0.25 % to −0.79 %, the first six months' reinstatements
  lost; cohort share at 1, deaths −0.43 % to −17.7 %.
- *Probes:* the defects above, each on a private copy; `commute_rate = 0` raises on all nine
  points. *Names:* 4 files, 81 terms, no hit.

#### Record — M15, done 2026-12-01

Built in three commits, as J2 and §7 ask: `IncomeTerm_JP_S` copied with only `_name` changed
(`a096680`), the enhancement (`82853e8`), and the Phase 1 fingerprint frozen alone (`46fc575`), on
branch `jp-sec/income`, on `claude/sharp-galileo-4xqc1l` at `c2ac08d`, which had not moved
when the gate ran (the rebase was a no-op). Reviewed, and reworked in two commits more, the
rework (`fe26a57`) and the fingerprint refrozen alone (`5675dda`), rebased onto
`claude/sharp-galileo-4xqc1l` at `9eaf182`, after Medical's E step (*Review and rework*).
- One agent built it, after §6.2, §4's *Settled by Term's E step* and *C step*, and every
  *Carried* list (§3, M0 and M0 item 0; §6.1, M1 and M2), injecting 31 faults.
- A second agent reviewed it, injecting 38 faults; it found four things, a defect in the
  numbers among them, which the builder reworked, injecting 13 faults more.
- WholeLife (M3) and Medical (M9) were built beside it; every heavy run here ran alone.

**What exists now.**
- *`IncomeTerm_JP_SEC` at stage E*, on Term's chassis with the streams in payment beside the
  count.
  - `Projection` keeps all 73 of `IncomeTerm_JP_S`'s cells: 4 unchanged (`sex`,
    `commute_disc`, `pols_commute`, `check_class_factor_norm`), 23 with a new docstring
    only, and 46 rewritten. None is dropped.
  - It adds 19: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`, `end_mth`,
    `is_active`, `in_frame` and `pols_new_biz`; `cohort_frac_init`, `cohort_frac` and
    `cohort_reinst_frac`; `reinst_pipeline_init` and `reinst_pipeline_frac_init`;
    `wop_waived_frac_init`; and the streams' five, `annuities_expiry_init`,
    `annuities_guar_first`, `annuities_guar_last`, `annuities_guar_init` and
    `annuities_if_init`.
  - Two clocks: `t` from the valuation date, `duration_mth(t) = duration_mth_init() + t`.
    Two ends: cover, `is_active(t)`, `0 <= duration_mth(t) < N`, and the frame,
    `in_frame(t)`, `0 <= duration_mth(t) < end_mth() = N + G - 1`; `proj_len() = end_mth()
    - duration_mth_init()`.
  - The count is `BEF_NB`, one cell a month, reinstatements joining it there, with
    `pols_new_biz(t)` beside it; `BEF_DECR = BEF_NB + NB` exactly, as the conventions ask.
    The waived share and the ledger are one cell a month, the issued cohort's share a chain
    of its own holding no count (§4).
  - References: five lower-case bounds that only refusals read, `issue_age_min` 20,
    `issue_age_max` 70, `expiry_age_min` 45, `expiry_age_max` 90 (ints) and
    `annuity_pv_max` ¥300,000,000; `reinst_lag_m` and `ln_defer_m` now 6.0, floats.
    `reinst_window_m` 36 stays S's int. `Data` gains the two companions' file names and
    `future_horizon_mth` 120.
  - `Data` keeps S's five cells (one rewritten, four with a new docstring) and adds eight:
    `annuities_guar`, `reinst_pipeline`, `reinst_pipeline_count`, `reinst_pipeline_last`,
    `class_factors`, `mort_age_first`, `mort_age_last` and `lapse_last_year`.
- *The opening state* (D6), each value at the start of month 0, before any month-0 event,
  month-0 reinstatements included. Each is documented in `model-sec.md`.
  - `policy_count`, the policies in cover before month d's reinstatements, S's
    `pols_if_at(d - 1, "AFT_DECR")`: 0 past expiry, and 0 in cover where every policy has
    claimed or lapsed, a point that still holds its streams and, on a reinstatement point,
    the lapses yet to return.
  - `annuities_expiry_init`, the streams of the claims at policy months 0 to
    `min(d - 1, N - G)`, which end at the expiry date: one column, 0 from `d = N` and where
    `G > N`. History (K14).
  - `wop_waived_frac_init`, S's `wop_waived_frac(d)`, count-free, 0 at issue.
  - `cohort_frac_init`, the issued cohort's share in cover, `AFT_DECR(d - 1)` per policy
    issued, 1 at issue.
  - `annuities_guar_sec.csv`, keyed `(point_id, j)`: the streams of the claim at policy
    month `N - G + j` still paying at d, `j` from `max(1, G - N, d - N + 1)` to
    `min(G - 1, d - 1 - N + G)`, each S's `annuities_open(N - G + j)`. A stream keeps its
    key at every valuation date. `annuities_ended(t)` reads row `duration_mth(t) - N`.
  - `reinst_pipeline_sec.csv`, keyed `(point_id, lag)`: the lapses `lag` months before the
    valuation date, lags 1 to `min(reinst_lag_m, d)`, on the reinstatement points alone, in
    two columns: `reinst_pipeline_init`, S's `pols_lapse(d - lag)`, counted as the policies
    are, which `pols_reinst` reads with no factor; and `reinst_pipeline_frac_init`, the
    same over S's policies issued, which `cohort_reinst_frac` reads. Neither divides, so a
    point counting 0 in cover carries both. They return at `t = reinst_lag_m - lag`, at
    the rate then. (As built, it held the lapses per policy in force, finding 1.)
  - The streams and the lapses are a count strand beside `policy_count`, never a ratio to
    it: T4 scales the count, both stream inputs and the counted pipeline by 2.5, the shares
    and the pipeline per policy issued not at all.
- *`model_point_table_sec.csv`*, 21 rows generated from IncomeTerm's `SecSpec`.
  - S's nine points are twins.
  - Eleven rows are derived: the anchor cell at 130 (its streams one column), 398 (the
    companion's first row), 419 (its last covered month, 22 rows), 420 (the expiry date, no
    policy in cover, 23 rows) and 442 (a one-row frame); the reinstatement point, whose
    guarantee is its term, at 7 (a full pipeline, six streams past expiry) and 61 (past
    expiry, 58 rows); the waiver point at 64 (a share waived); point 6 at 302 (the
    five-year guarantee's first stream past expiry); the living-needs point at 228 (the
    bar); the commutation point at 100.
  - One row is future, S point 7 issued at `t = 13`.
  - `annuities_guar_sec.csv` holds 123 rows on eight points, `reinst_pipeline_sec.csv` 12
    on two, the reinstatement point at 7 and past expiry at 61, whose lags hold S's lapses
    though none can return.
  - All three files are ASCII. Each was searched, every cell and header, case-insensitively
    after NFKC, for 132 publishers, brands, product and rider names, hosts, file stems and
    document and print codes that `income_guarantee/sources.md` cites (S1–S17, R1–R11),
    with their Latin words: no hit.
- *`tests/test_income_guarantee_jp_sec.py`*, in the settled forms: T2 on a core of 32 cases
  and a grid of 253 (nine points at the plan's months and their own, seven variants), and
  in T2's form under References and tables of their own, a reinstatement point counting no
  policy in cover (5 rows, two states) and the 復活 points under lags of 3 and 36 (14
  rows); T3 on 8 and 27; T4 at 2.5; T5 (71 malformed rows, 22 malformed stream lines, 22
  malformed pipeline lines, 29 unreadable tables, 12 points the contract does not issue,
  14 short pipelines, 40 module-rate cases, a lag of 1 and one at the window, the horizon,
  past the frame, in cover past expiry, the edges, the every-state test); T6; the rules
  test; the cold-depth bound; the chain-refusal test; K14 for the streams, a stream's key,
  the pipeline, the waived share and the cohort's share; the caps and NaN; the runner; the
  docstrings; C4's also; and the fingerprint. 307 tests pass and 241 skip by default;
  548 pass on the full grid (295, 241 and 536 before the rework).
- *The rest:*
  - `run_sec.py`, for one point or `--block`, ASCII alone; `--cython` stops at stage E
    saying why;
  - `model-sec.md`, uklib's sections;
  - the registry entry, directly after `IncomeTerm_JP_S`, with its `INPUT_FILES`;
  - the generated pages (the product's landing page, the `model-sec.md` stub and three
    autodoc pages); jplib's `index.md` row;
  - the conventions' ledger assertion for the SEC model, `EXTRA_POINT_ASSERTIONS`, and a
    sentence each in the three comments that say why a model needs no entry, Term's lines
    left byte for byte;
  - the `sec_jp` job's module list, `[term_life, income_guarantee]`.

**Departures and precisions.**
- *S's rounding below 0 is refused, and set aside.* With both settlement modules on,
  `IncomeTerm_JP_S` opens `D - (D - LN) - LN` streams a month, 0 but for rounding of either
  sign (±3.4e-21), so its ledger runs on rounding to -3.7e-20, which §6.2 lists among S's
  defects. This model keeps S's formulas, so T2 reproduces the rounding, to 1e-9 relative
  with no floor, but `Data` refuses an opening count of streams below 0, rounding
  included, in the column and in a companion row, as it refuses any count below 0. The
  orchestrator kept the refusal, and the module gains no clamped case: the review restated
  variant 15's 165 months below 0 with every stream count clamped at 0, and every count,
  premium and rate agreed with S to 1e-9, the stream columns, `net_cf` and the claims
  total within 1e-15 times the count on the books (in yen, times the 年金月額).
  - The every-state test sets those states aside and shows one of each refused by name
    (the column by `model_point_table()`, naming the point; a companion row alone by
    `annuities_guar()`, naming the line). They are the only states set aside, every one the
    splice's variant 15's (commutation and living needs on S point 4), each above -1e-18.
    UKLIB's ULB and USLIB's ULSG set aside a state their S reaches in the same form.
  - Variant 15's T2 months were moved to months at which S's rounding leaves every stream
    it restates at 0 or more: 1, 24, 100, 336 to 338, 370 and 382. At λ = 0.25, 165 of its
    382 months restate below 0, 339 to 369 among them, so the final-year bar and the
    expiry date are spliced on variant 10 and S's points but not on variant 15.
  - The conventions' ledger assertion holds `annuities_if` to -1e-15 times the count on the
    books for the same reason, as §6.2 foresaw.
- *The PV cap.* `proj_len()` refuses a point whose 年金現価 at issue, `annuity_mth ×
  a(pay_count(0))` at the commutation basis, passes `annuity_pv_max` (¥300,000,000, [S8]),
  which S omits, compared in a form that cannot overflow (finding 2): below a rate of 0,
  `v^k` built by multiplication and refused in the cap's words once `annuity_mth × v^k`
  passes it, since `a(n) >= v^n` there. A `commute_rate` of -0.5 is refused there, and one
  1e-10 above -1, at which `v ** n` would raise `OverflowError` naming nothing, as S does.
- *The zero discount.* `annuity_certain_factor(n)` is `n` at `v = 1`, Term's M2 departure;
  `proj_len()` refuses a `commute_rate` not finite above -1.
- *The contract's menus refused in `Data`.* `guar_m` in {24, 60}; `annuity_mth` a whole
  number of ¥10,000 steps from ¥50,000; `expiry_age` whole; `premium_monthly` whole yen
  above 0; S truncates a non-whole guarantee and accepts ¥150,000.4.
- *Every int Reference classified.* `reinst_lag_m` and `ln_defer_m` are computation
  parameters: floats, refused when not whole, the loops counting to them (`while t - s <
  reinst_lag_m`). The age bounds, `reinst_window_m` and `future_horizon_mth` are bounds,
  read only by refusals, and stay ints; the page says to set them whole.
- *Parameter names fit their ranges.* `t` is the valuation month; `m` a policy month
  (`pay_count`, `pay_end`, `check_pay_count_resid`, which S keys by `t`); `n` a count of
  instalments; `j` the months past expiry; `lag` the pipeline's.
- *The pipeline in counts, beside a column per policy issued* (finding 1): §6.1's
  *Record — M1*, *Carried*, against §6.2's and §4's text, which wrote it per policy in force
  and which the orchestrator corrects. The form is the one a Term step after M16 takes for
  Term's lapse pool: the lives counted as the policies are, read by the count with no
  factor, and the same per policy issued, read by the cohort's share, `<pool>_init` and
  `<pool>_frac_init` by lag. `Data` holds each as a count, a number, zero or more, the
  per-issued column not bounded at 1, as the orchestrator asked.
- *The pipeline only on reinstatement points*, and `Data` refuses a row on a point without
  the module. Past expiry a reinstatement point holds its lags, S's lapses, though none
  returns: `pols_reinst` is 0 outside cover.
- *The companion's completeness.* `Data` refuses a point that holds a stream row more or
  fewer than its live range, naming the point and its range, so a point read without a
  stream it owes cannot pass.
- *`policy_count` is measured before month d's reinstatements*, which `pols_reinst(t_entry)`
  adds from the pipeline: the plan's "before any month-0 event".
- *The waived share runs on past cover* over the frame, as S's does, so T1 holds there.
- *The checks' tolerances scale by `max(policy_count() + annuities_if_init(), 1)`*, the
  count on the books, policies and streams, which is the scale the ledger, its total and
  the cash flow statement need, their residuals rounding on the streams too, past expiry
  on them alone; the roll-forward's residual holds no stream, and the streams only loosen
  its tolerance, by at most `1 + streams / policies`, as its docstring and `model-sec.md`
  now say (finding 4). The checks' test runs at ten million, as uklib's
  WOL does: at a million the ledger's residual reached 6.6e-11, inside its unscaled 1e-10,
  so an unscaled tolerance would still pass; at ten million it reaches 3.5e-10, the
  roll-forward 1.9e-9, the instalments to date 6.0e-8 and the cash flow 1.2e-4, each past
  its unscaled tolerance.
- *`annuities_ended` is compared from row 1 and `annuities_cum` restarts* at the valuation
  date, against S's `annuities_if` summed from d (§6.2). Streams that ended in month d - 1
  are not carried, so `annuities_ended(t_entry())` is 0 by design.
- *The bounds a NaN can reach are written second:* mortality's `min(q, 1.0)`, S's since M0,
  and `sel_lapse_factor`'s `max(1 - cohort_frac(t) / sel_lapse_ref, 0.0)`, which S writes
  bound first; the NaN test holds both. Living needs' `max(0.0, min(ln_cap, gross))` stays
  S's, bound first on money, a NaN paying the cap, as §6.2 says. `sel_lapse_factor`'s
  early return at λ = 0 is S's, kept for T1. `prem_mode_months` is an if-chain where S's
  is a dict literal (the decode C takes).
- *A ledger that runs to 0 inside the frame compares to a floor.* Under the cap binding
  mid-term every stream has ended by policy month 88, 30 months before the frame ends, and
  from there the ledger's exact value is 0, S's rounding about it, -3.1e-16 streams, which
  this model, its opening sum ordered otherwise, meets to 3.4e-21. The count-0 test holds
  the stream columns and cells made of them, `annuities_if`, `claims`, `claims_annuity`,
  `annuity_expenses` and `net_cf`, to 1e-15 times the count on the books there, in
  streams and in the yen a stream pays (the review's form for a ledger rounding about 0),
  and every other value as T2 does, with no floor; its second state, and every other T2
  row, take no floor.
- *`result_pols`' rates are 0 outside cover*, so that T3 reads no rate before issue; T1
  exempts `result_pols` as a frame (it gains `pols_new_biz`), and the module compares it
  with S column by column.
- *S's defects refused, not fixed* (§6.2): a blank flag, a blank or negative premium, a
  blank mortality rate, a lapse rate past 1, each module Reference outside its domain, a
  `reinst_lag_m` of 0, -3 or 7.5, `sel_lapse_ref` of 0 (when λ is not 0), and the rounding
  below 0 above.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13, modelx 0.33.0, pandas 3.0.5,
times and peaks by `wait4`, the one-minute load beside each.
- *The module by default* at `46fc575`: 295 passed and 241 skipped in 3 min 2.5 s (182.5 s
  wall), peak 2.31 GiB, load 2.6 to 2.9, inside J6's five minutes. At `82853e8`, the
  fingerprint failing on its empty block: 294 passed, 1 failed, in 188.5 s, peak 2.33 GiB,
  load 1.5 to 1.7.
- *The full grid*, `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, at `46fc575`: 536 passed in
  5 min 52 s (351.9 s wall), peak 2.40 GiB, load 2.9 to 1.5.
- *jplib's suite without the SEC modules* (`-m "not cython"`): 1,256 passed and 11 skipped
  in 7 min 16 s (435.8 s wall), peak 1.70 GiB, load 2.4 to 2.2, on `82853e8`'s tree, which
  differs from `46fc575`'s only in the fingerprint block, a file the suite does not
  collect.
- *`doccheck.py`*: 557 pages, 0 warnings, in 3 min 46 s (226.0 s wall), peak 1.44 GiB,
  load 1.4 to 2.5, on the documentation `82853e8` commits, which `46fc575` leaves as it is.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC` and
  `IncomeTerm_JP_SEC`, clean; `check_sec_harness.py`, clean (149 statements compared with
  uslib's, 22 set aside as jplib's own); the scaffolding's dry run, 0 files; the names
  search, 132 terms in the three CSVs, no hit.
- *Cold depths*, at the contract's longest cover (20 to 90 under the five-year guarantee,
  frames 899 and 1,019, the second issued 120 months on), the loading on: `net_cf` at the
  frame's last month 910 deep over a chain of 898, at the last covered month 849 over 839;
  `pols_if_at(BEF_NB)` and `cohort_frac` 844 over 839; `wop_waived_frac` 901 over 898;
  `annuities_if` 907 and `annuities_cum` 908 over 898. The excess is 3 to 12 cells, against
  16 allowed; the same on the point issued later. `IncomeTerm_JP_S`'s cold `net_cf` at the
  last covered month runs 2,524 deep there (§6.2).
- *The rounding below 0*, measured on variant 15: `annuities_open` within ±3.4e-21 in every
  month, the stream count to -3.7e-20 (λ = 0) and -2.2e-20 (λ = 0.25); at λ = 0.25, 165 of
  its 382 restated months hold a stream below 0, at λ = 0, 297.

**Faults.** Each fault was injected into a scratch copy of the tree, one at a time, its file
restored after; each run was held to the tests meant for it. 31 were injected, 30 before
the enhancement was committed and one after the fingerprint: 30 were caught by the test
meant for them, and one, sized inside the tolerance its test documents, by the fingerprint
once frozen.
- *An opening state ignored* (5): the streams ending at expiry (`annuities_if_init` from
  0), T2 at the anchor's month 1; the companion (its streams never ending), T2 at 398; the
  waived share, T2 on the waiver point at 49; the cohort's share (1 at `t_entry()`), T2
  under the loading; the pipeline, T2 on the reinstatement point at 2.
- *The state's form* (2): the pipeline read as returns, the rate applied at the instant,
  the pipeline test at a rate changed to 0.30; the streams read as a ratio to the count,
  T4.
- *A site left on `t`* (4): the commutation value's `pay_count(t)`, T2; renewal commission
  on `t >= 12`, its test; the living-needs bar on `t`, T2; expense inflation from issue,
  the inflation test.
- *A bound first* (1): mortality's `min(1.0, q)`, the NaN test (`mort_rate(0)` 1.0).
- *A refusal removed or misplaced* (6): `proj_len()`'s PV cap, the issue test; `Data`'s
  guarantee menu, the malformed rows; a missing stream row accepted, the malformed streams;
  the shares' rule NaN-blind, the malformed rows; rounding below 0 accepted in the column,
  the every-state test's refusal shown; a cohort's share of 0, a state S reaches, refused,
  the every-state test.
- *A chain made two cells a month* (2): the count through `AFT_DECR`, five cells a month
  (`net_cf(839)` cold 4,203 deep against 839 + 16), and the waived share through
  `pols_payer`, each the cold-depth test.
- *History recomputed* (1): the streams in payment dropped on a commutation point from
  today's flag, the streams' K14 test.
- *A chain cell formatting a refusal* (1), the chain-refusal test.
- *The count* (4): the roll-forward's tolerance unscaled, the ten-million test; a month read
  before the books open (`cohort_frac(t_entry() - 1)`, times 0), the rules test; new
  business entered on `t`, T3; the survivors kept a month past expiry, T2.
- *Regeneration* (5): a committed policy id, a committed stream row and a committed column
  moved by 1e-11, each T6. The same column moved by 1e-13 passed T6, whose float tolerance,
  1e-12 relative or absolute, is the shared harness's for parsers that differ by platform;
  re-injected after `46fc575`, the frozen fingerprint refuses it on point 10, at 1e-12
  relative.

**Carried into the C step and after.**
- *§6.2's C list stands*, and the E step is written for it: each lookup an input keys reads
  its table through `Data` (`mort_table` by `(sex, age)` with its first and last age,
  `lapse_table` with its last year, `class_factors()` a value per code, its normalization
  residual one call), so each becomes an array; `prem_mode_months` is already an if-chain;
  the timings and kinds are four and four codes plus `kind=None`, which C makes `ALL`.
- *`commute_pp`'s power.* `annuity_certain_factor`'s `v ** n` cannot overflow on a point
  `proj_len()` admits, since the cap, compared without it, refuses every rate at which
  `annuity_mth × v^n` passes ¥300,000,000 (finding 2). The C step still guards the power in
  a projection cell in uslib M22's form, Python's own message in both engines, with a case
  of the compiled refusal test (M16).
- *The pipeline's form, for Term's pool.* A Term step after M16 carries Term's 復活 pool the
  same way: the lives counted as the policies are, which the count reads with no factor,
  beside the same per policy issued, which the cohort's share reads, neither dividing, so
  that a point counting 0 in cover keeps its pool.
- *The rounding below 0 must compile to the same bits.* T2 compares variant 15's ledger,
  rounding of either sign, to 1e-9 relative with no floor, which holds only while
  `annuities_open` is S's `pols_death(t) - pols_commute(t) - pols_living_needs(t)` in that
  order and the claims total and `annuities_ended(N)`'s sum are Neumaier loops in S's
  order (§6.2's C list); a reordered or contracted subtraction fails those rows. The
  states set aside stay refused compiled, by the same `Data` rules.
- *The cache bounds* are §6.2's: `t` to 1,021 at the shipped `future_horizon_mth`, the
  frames 899 (issued now at 20 to 90 under the five-year guarantee) and 1,019 (issued 120
  months on); `m` 0 to 898; `n` 0 to 840; the companions 59 wide by `j` and, in two
  columns, `reinst_window_m` by `lag`, since the lag may be any whole number up to the
  window. The bounds a C spec sizes from are ints (set whole); the two computation
  parameters are floats that the loops count to.
- *C2*: the fingerprint `5675dda` refroze, to 1e-12 relative.

**Review and rework.**
- *The review.* A second agent reviewed `c2ac08d..46fc575` against the briefs, the plan
  (§0, §2, §4, §5, §6.2, §7's M15 row and every *Carried* list) and uslib's R1, R1a, R2 and
  D3–D8, injecting 38 faults into copies of jplib.
  - It re-derived the committed inputs from a plain-Python `IncomeTerm_JP_S` by §6.2's
    definitions, bit for bit, and restated 214 rows of its own off the grid, under both
    sets of References, 2.1 million values against S, the worst 2.65e-13 relative: no
    committed number was wrong. It confirmed the cells' counts, the cold depths, the
    inflation clock, the cap and the menus against the sources, the int References'
    classes, the names search (216 terms of its own) and the gate's figures.
  - Its four findings: one defect in the numbers, of a state S reaches and the interface
    accepts; one in what the model refuses; one gap in what the tests hold; one in prose.
    33 of its faults were caught and 5 missed: W7, W13 and W14 under finding 3, and W6 and
    T6a, benign; and C5, an equivalent change, its probe of the roll-forward's scale.
  - Of the builder's points it held the refusal of streams below 0, the int References'
    classes and the checks' scale, and not the overflowing power as carried.
- *The decisions* (the orchestrator's):
  - fix each finding as the review states it, the pipeline in counts after M1's *Carried*
    item, the plan's §4 and §6.2, which wrote it per policy in force, the orchestrator's to
    correct; a T2 row at such a state; the every-state test's cap moved mid-term; the form
    written so that Term's pool can take it after M16;
  - the PV cap compared in a form that cannot overflow, with a T5 case at -1 + 1e-10;
    `commute_pp`'s power carried to M16 in uslib M22's form;
  - the lag restated at 3 and 36 and read at 1 and at the window;
  - the streams below 0 still refused, with no clamped case, the review's experiment
    recorded (*Departures*); W6 and T6a need no change; the shared harness's T6 comment,
    uslib's file held byte for byte, carried by the orchestrator to the close.
- *How each finding was closed*, all in `fe26a57`.
  - *Finding 1.* `reinst_pipeline_sec.csv` holds the lapses counted as the policies are,
    `reinst_pipeline_init`, which `pols_reinst` reads with no factor and T4 scales, beside
    the same per policy issued, `reinst_pipeline_frac_init`, a new cell, which
    `cohort_reinst_frac` reads with no factor and T4 leaves alone; neither divides. The
    generator writes both from S's `pols_lapse` and its `pols_if_init()`; `Data` refuses
    each as a count, the malformed pipeline gaining five cases. T4 and the ten-million test
    scale the counted pipeline with the count. A new test,
    `test_a_reinstatement_point_counting_no_policy_takes_its_lapses_back`, restates S point
    8 under the cap binding at policy month 24 (`mort_be_factor` 40, the loading off,
    inflation 0) at 25, 26 and 29, and with a lapse rate of 1 in policy year 2 under the
    splice's References at 13 and 15: each counts no policy and no share, holds lapses in
    both columns, takes them back, its cohort's share S's count per policy issued in every
    month of cover, and continues S in every cell as T2 compares, the cap's run-off past
    its last stream to the floor of a ledger rounding about 0 (*Departures*). The
    every-state test's cap set is that mid-term cap, its point restated at every month, and
    asserts a state counting 0 at 25 with lapses held. `policy_count`'s docstring, the
    interface table, `model-sec.md` and the module's docstrings no longer say such a point
    holds streams alone. Three of the fingerprint's 3,718 floats moved by an ulp (point
    15's `pols_reinst`, 1.9e-16 relative at most, 6.9e-18 absolute), inside C2's 1e-12; the
    fingerprint is refrozen alone in `5675dda`.
  - *Finding 2.* `proj_len()` builds `v^k` by multiplication below a rate of 0 and refuses
    in the cap's words, "more than" the bound passed, once `annuity_mth × v^k` passes the
    cap; only a `v^n` the cap admits reaches the closed form. `MODULE_RATES` gains -1 +
    1e-10 on the anchor, refused by the cap, and the refusal is asserted by both halves of
    its message. `annuity_certain_factor`'s docstring says the power cannot overflow on an
    admitted point.
  - *Finding 3.* `test_a_reinstatement_point_continues_s_at_another_lag` restates S point 8
    and variants 11 and 13 under lags of 3 and 36, 14 rows, each pipeline `min(lag, d)`
    lines, generated from S at that lag and compared as T2 compares;
    `test_a_lag_at_either_end_of_its_range_is_read` reads a lag of 1, one pipeline line,
    and a lag of 36, the window, on the committed design, every frame read, the checks
    closing on the reinstatement rows and each lapse returning `reinst_rate` of itself at
    `t = lag - k`, as S does.
  - *Finding 4.* `check_pols_roll_fwd`'s docstring says its residual holds no stream and
    the streams are in the scale for the ledger, its total and the cash flow statement;
    `model-sec.md`'s checks row and the ten-million test's docstring say the same.
- *The rework's faults*, 13, each in a scratch copy, one at a time, each run held to the
  tests meant for it. 12 were caught, and one is an equivalent change:
  - *The review's misses, re-injected* (3): W7, the window at `>=`, by the restatement
    under a lag of 36 (36.0 "is past reinst_window_m, 36"); W13, a lag of 1 refused, by
    the lag-of-1 case; W14, the count's loop counting to a literal 6, by the restatement
    under a lag of 3.
  - *The pipeline's form* (6): the count's pipeline read per policy in force again, by the
    count-0 test (no count above 0 at 25); the cohort's likewise, by the count-0 test (the
    share 0 against S's 2.37e-5); the cohort's reinstatements read from the counted
    column, by T4; the generator's pipeline per policy in force again, by T6; `Data`'s rule
    for the column per policy issued dropped, by the malformed pipeline; T4's own scaling
    leaving the counted pipeline alone, by T4.
  - *Old faults on the new form* (2): the pipeline ignored, by T2 on point 8 at 2; the
    pipeline read as returns, by the pipeline test.
  - *The cap* (2): its loop dropped, the closed form alone, by the module-rate case at
    -1 + 1e-10 (`OverflowError` where the cap's words are asserted); its loop stopping a
    power short, passed by every test: an equivalent change, since a `v^(n-1)` the cap
    admits leaves `v^n` within 21.5 times it, finite, and the closed form then refuses by
    the same words.
- *The gate on `5675dda`*, rebased onto `claude/sharp-galileo-4xqc1l` at `9eaf182`,
  Medical's E step landed:
  - the module by default: 307 passed and 241 skipped in 3 min 20 s (199.9 s wall), within
    J6's five minutes, peak 2.27 GiB, load 2.2 to 2.1;
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 548 passed in 6 min
    10 s (369.5 s wall), peak 2.34 GiB, load 2.1 to 2.6;
  - jplib's suite without the SEC modules (`-m "not cython"`), since `jp_sec_support.py`
    changed: 1,292 passed, 12 skipped and 4 deselected in 8 min 36 s (515.5 s wall), peak
    2.16 GiB, load 2.6 to 3.0, Medical's entries among them;
  - `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
    `IncomeTerm_JP_SEC` and `Medical_JP_SEC`: current, each reproducing its fingerprint;
    `check_sec_harness.py`: clean, jplib's copy over 149 statements, 77 and 28 set aside;
  - `doccheck.py`: 561 pages, 0 warnings, in 3 min 58 s (238.1 s wall), peak 1.45 GiB, load
    2.3 to 3.5; before the new cell's autodoc entry, 3, its references unresolved, which
    the entry, amended into `fe26a57`, closes; the scaffolding's dry run: 0 files;
  - the names search over the changed CSV, `reinst_pipeline_sec.csv`, every cell and header,
    NFKC and casefold, 132 terms: no name, and it is ASCII.

  The module, its full grid and the suite ran on the rebased rework before its amend, a
  tree that differs from `5675dda`'s only in that autodoc page, which none of them reads;
  `doccheck.py`, the scaffolding's dry run and the fingerprint's check ran on `5675dda`.
  The branch's head is `5675dda`, on `9eaf182`; the base had not moved again when the gate
  ended.

#### Record — M16, done 2026-12-01

Built in two commits on `jp-sec/income`, after the Phase 1 fingerprint, which M15 refroze
(`5675dda`), as J2 and §7 ask: the C step (`18ccfbd`) and its docs with C6 (`ebb1739`), on
`63203ff`. One agent built it, injecting 28 faults, all 28 caught, the `j` cache by the
spec's derivation test alone (*Faults*). Both landed on `claude/sharp-galileo-4xqc1l`, and a third commit, `c664d71`, on
`70b7665`, reworks them on the review's five findings (*Review and rework*), pushed as it
was. The container restarted during the first gate run; the work
survived uncommitted, was committed on `46b836c` and rebased onto `63203ff`, M9's rework
and record, without a conflict, and the gate ran on the rebased tree.

| Step | Commits |
|---|---|
| The C step | `18ccfbd` |
| Its docs, with C6 | `ebb1739` |
| Review and rework | `c664d71` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as Term's
did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a page at stage
EC to `python build_sec_cy.py income_guarantee`. The second commit adds C6 and `index.md`'s
line, text that no test but `doccheck.py` reads; the gate ran on the second.

**What exists now.**
- *`IncomeTerm_JP_SEC` at stage EC*, compiled under modelx-cython and checked against
  modelx.
  - `Projection` has 95 cells, keyed by `idx`: stage E's 92, and `point_id` and the
    decoded `sex_code` and `rate_class_code`.
  - 89 compile to `bint`, `long long` or `double`. The six that stay Python are
    `model_point`, the three label accessors, `sex`, `rate_class` and `premium_mode`, each
    `str`, and the two reports. The seven checks compile, `bint`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds
    `ANNUITY` 0, `COMMUTATION` 1, `LIVING_NEEDS` 2 and `LAPSE` 3, and `ALL` 4, the total,
    which S spelt `claims(t)`.
  - `reinst_lag_m` and `ln_defer_m` stay the floats M15 made them, compiled `double`; the
    contract's bounds, `reinst_window_m` and `Data`'s horizon stay ints.
  - `Data` has 40 cells: the eight readers and checks, `input_dir`, `model_point_table`,
    `annuities_guar`, `reinst_pipeline`, `mort_table`, `lapse_table`, `rate_class_table`
    and `class_factors`, and 32 others, which its docstring tables: 18 int64 or float64
    vectors by point, the opening state among them; the streams past expiry `[point, j]`,
    padded with NaN at `j` 0 and past each point's last, its width from the file, 60 as
    shipped; the pipeline's two columns `[point, lag]`, padded at lag 0 and past each
    point's last, beside each point's count of lags and its last and the widest; the
    mortality table `[sex, age]`, padded from age 0, with its first and last age; the lapse
    rates by policy year, padded at year 0, with the last year; the class factors by code;
    and the class factors' normalization residual, a float, S's own pandas sum.
  - A compiled `Projection` ItemSpace is 686,464 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the two reports and the seven checks on every committed
    point, then `model_point`, the labels and `point_id`, and in every month of the frame
    and the month after it the count at `AFT_DECR` and the cohort's share in cover,
    `cohort_frac`, through which its reinstatements and the pipeline per policy issued,
    off as shipped with the loading, are typed; its recursion limit 8,000, four times the
    export's measured 1,843, rounded up;
  - `spec_sec.py`: `t` 1,021, `(t, timing)` and `(t, kind)` 1,021 × 5, `m` 899, `n` 841,
    `j` 60 and `lag` 37, each derived in its comment from `issue_age_min`,
    `expiry_age_max`, `reinst_window_m`, the guarantee's menu and `future_horizon_mth`,
    and held there by a test;
  - `run_sec.py`'s docstring saying the model compiles; `--cython` and `--build` were
    there from M15;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's codes, `Projection[9]`, the departures and the tests brought to stage EC.
- *Tests.* The module gains a representation section, 14 tests, 21 cases, before the
  fingerprint, and a compiled section after it, 11 tests marked `cython`, 12 cases, and
  one that needs no compiler; the T5 lists gain their C cases; and, from Medical's review
  (M9), the two NaN-residual tests, 9 cases, among the product's own facts. With C3, C4
  and the release of `test_compiled_conventions_jp.py`, the `income_guarantee` shard runs
  15.
  - The representation section: the sums' guard and its test; `claims(t, ALL)` against
    `_neumaier` of its row's own four kinds on every month of every committed point and of
    the both-modules variant's three rows, none, one, two and three kinds paid each
    counted, and against S's `claims(t)` by `float.hex` on the twins behind the guard; the
    streams ending at expiry against S's sum by `float.hex` on every twin; every decode on
    every value, each fraction of an issue age above .5; the NaN padding and each padded
    array's one reader, at both ends, on an extract labelled otherwise; the vectors' dtypes
    against the docstring's table; the docstring table's shapes and sources and the
    *Codes* table's values; every parameterless cell a Python number; the spec's sizes and
    the sample's limit against their comments; the runner's rebuild; what the vectors
    cannot hold and a code no cell takes; the zero divisor and four overflows, each
    against S's own error.
  - The compiled section: C4 on the splice grid in chunks of 20, at the contract's
    extremes, where the cap binds, on a reinstatement point counting no policy in cover
    under both of its References, where three kinds of claim and the ledger's rounding
    meet, on float keys and on assumption tables past the contract, each passing
    `_income_c4_also`; the refusals message for message, the compiled-only `IndexError`s
    and the `idx` edges; the deepest cold call of each chain head on a 1 MiB thread and on
    the main thread; a Reference set late; the runner compiled, and its refusal of a
    directory with no build. And, with no compiler, the also's codes derived in modelx row
    by row.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_INCOME_CODED`'s claims gain `ALL`, the spec
    gains `twin_arg_map`, `_income_claims_total`, S's `claims(t, None)` to `ALL`, and its
    comment the stage-EC paragraph and the caches;
  - `jp_registry.py`: IncomeTerm at `EC`, `param` `idx`, its three labels under
    `"reporting"`;
  - `test_model_conventions_jp.py`: on Python 3.11 alone T1's floor of 1e-9 on
    IncomeTerm's three residuals that round about zero (*Departures*), its comment, and a
    test that holds the floor to where `sum` adds left to right;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins IncomeTerm's three
    guarded tests, 1, 3 and 2, after Term's;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee]`, and the
    `test` job's 3.11 step runs IncomeTerm's three guarded tests by node id after Term's;
  - `conftest.py`'s docstring: the second product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC` does after it";
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model (`5675dda`) and this one were swept by C4's
  expectation, the full sweep and the also, every code of each cell among them, on the
  committed points and on the full splice grid, and every value compared bit for bit:
  237,203 on the committed points and 3,214,109 on the grid, 3,451,312 in all, every one
  identical. The only keys either side lacks are the three new cells', on each of the 317
  rows. The fingerprint is reproduced; T1, T2 and T3 hold as at E.
- *The NaN-residual tests come from Medical's review* (M9; USLIB-SEC-PLAN.md §7.1, *Precised
  at M3*, item 11), in §4's form since the rework (*Settled by Medical's E step*): each of
  the seven checks returns False where its residual is NaN at the first and at the last
  index of its own range, the residual's formula replaced, on a model read for the test,
  by one NaN at that index and 0 at every other, on every committed point, beside the
  shipped model's True, as `WholeLife_JP_SEC`'s test does; and two inputs the frame
  accepts, a NaN mortality factor and a NaN lag on a point without the module, fail the
  checks whose residuals they reach, and leave the others True. They hold at both stages:
  in the rework's form, all 9 cases pass on a scratch copy of jplib at stage E, the model as
  M15 left it, as here. No residual of IncomeTerm's takes a bound-first `max(0.0, ...)`, so
  none needed rewriting.
- *The 復活 pipeline per policy issued is held from 0 to 1* (the orchestrator's question).
  `Data` holds `cohort_frac_init` at 1, the issued cohort's share, and a month's lapses per
  policy issued are a share of the same cohort, so `reinst_pipeline_frac_init` is refused
  above 1, the float above 1 a T5 case, naming its line, and 1 itself read by the edges
  test.
- *`reinst_int_rate` gains a domain, chosen* (the review's finding 4). Every point reads
  it, whose premiums carry the arrears' growth `(1 + i)^(reinst_lag_m / 24)` with the 復活
  module on or off. `proj_len()` refuses a rate that is not a finite number above −1,
  naming the point, in both engines: an interest rate's own range, as `commute_rate`'s is.
  It is not refused for want of a real result: at −1 the growth is 0.0 in both engines,
  and below −1 it is real at a whole power, a lag of 24 months, and complex in S, NaN
  compiled, only at a fractional one, the shipped 6. So the bound is wider than
  USLIB-SEC-PLAN.md §7.8's rule of refusing only where Python has no real result, and the
  docstrings and the page say so. T5 holds −1, the float below it, −2 written as an int,
  infinity and NaN refused, and −1 + 1e-10 and 1e10 accepted, S's twin equal there.
- *The claims total is a compensated loop,* not left to right: with both settlement modules
  on, three kinds are paid in one month, which Term's never was. Of every month of the
  committed points and the both-modules rows, none, one, two and three kinds are paid,
  each counted; a plain total parts from `sum`'s on some, so the bit test can fail.
- *The streams ending at expiry are a Neumaier loop* in S's order, the frame's claims to
  `N − G`, and the column carried in added after, 0.0 on a twin, so the sum is S's to the
  bit there.
  - On Python 3.11, S's `sum` adds left to right, and T1 parts at atol 0: the streams
    ending at expiry on seven of the nine twins, and with them three residuals that
    rebuild the ledger, the instalments to date and the cash flow statement out of those
    streams, each a rounding about zero, by at most 2.1e-17, 4.4e-16 and 1.2e-13. No
    other cell moves at 1e-9. So `TWIN_FLOORS["IncomeTerm_JP_SEC"]` floors the three at
    1e-9 under `if not SUM_COMPENSATES`, as Term's two are, held by a test. At E both
    models summed with `sum`, so this is the C step's.
  - Three tests are guarded and run on 3.11 by node id: the guard's own, 1 assertion
    before the guard; the all-total, 3; the sums, 2.
- *The rounding below 0 compiles to the same bits.* `annuities_open` keeps S's
  `pols_death(t) − pols_commute(t) − pols_living_needs(t)` in that order, and a compiled
  C4 case on the both-modules variant's rows, whose ledger runs on rounding of either sign,
  as low as −3.4e-21 a month, compares every value at atol 0, its streams opened below 0
  in 144, 99 and 144 months of the three rows.
- *One zero divisor is checked first,* `sel_lapse_ref`, raising Python's words, which a
  compiled division says as "float division"; T5's case at 0 and a case of the compiled
  refusal test. Every other division is by a constant, by `1 − v` where the annuity-certain
  returns `n` at `v = 1`, or, in `Data`, by the mix weights' sum, refused at 0.
- *Four powers take M22's form:* `inflation_factor`, `annuity_certain_factor`, carried from
  M15 (`commute_pp`'s power), `ln_benefit_pp`'s six months' discount and `prem_arrears_pp`.
  The annuity-certain's cannot overflow on a point `proj_len()` admits; each is reached by a
  test against S in modelx and by a case of the compiled refusal test, where C's `pow`
  would carry an infinity on.
- *`Data` refuses an assumption table's key of `2**53` or more* in size, naming the file,
  the column and the lines, and names a span a sex's ages lack from the keys held: an age
  of 10**15 is named in a line. At E numpy cast such a key without a word.
- *The caches.* `j` is 60, `0 … 59`, the longer guarantee's last stream at 59; the plan's
  "59 wide by `j`" counts the streams from 1. `(t, timing)` is widened to the kinds' 5, so
  the timing 4, inside the cache, is a code `pols_if_at` refuses in both engines, which the
  compiled refusal test holds in the first month and in the cache's last, 1,020.
- *The deepest chain is at the end of cover, not of the frame.* A cold `net_cf` runs 910
  cells deep in modelx at the frame's end and 849 at cover's end, but compiled the second
  needs the more stack, 216 to 224 KiB against 160 to 168: past cover only the streams'
  chain runs, whose frames are smaller than the count's. The stack test runs each of the
  seven heads at the end its chain reaches, both frames, 14 rows; K15's factor of 2 is
  met more than four times over, so nothing is blocked by policy year.
- *`model-sec.md`'s *Counts and timings* said the cohort's reinstatements before the
  valuation date were the pipeline times `cohort_frac_init`,* stale since M15's rework,
  which made them the pipeline per policy issued; corrected with the C step's page.
- *The labels test of `NOT_HELD` drops the moved point's stream rows,* as Term's drops its
  pool rows.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, beside other agents' runs, the 1-minute load 2 to 3.5 throughout:
- A build takes 91 s with gcc, its peak 656 MB (load 2.6 at its start).
- *C6*, rerun in the rework (finding 3): `python tools/bench_sec_cy.py
  jplib/income_guarantee` on one build of the reworked model, run until three of its runs
  had every engine's run start at a 1-minute load below 2, as the tool's own line reports
  it: 1.45 to 1.96, 1.45 to 1.94 and 1.48 to 1.83; a fourth, whose engines started at up
  to 2.25, set aside. Each figure the median of the three, the range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,006 | 0.171 ms (0.157–0.181) | 0.735 ms (0.729–0.791) | 88 MB |
  | export | 609 | 2.14 ms (2.13–2.15) | 2.64 ms (2.60–2.72) | 88 MB |
  | modelx | 126 | 70.0 ms (69.7–73.8) | 74.5 ms (73.8–76.2) | 110–111 MB |

  - On `net_cf` the compiled model runs 12.6 times its export (11.8 to 13.5) and 409 times
    modelx (385 to 470); on `result_cf`, whose DataFrame takes three quarters of the
    compiled time, 3.6 (3.3 to 3.7) and 101 (96 to 101). A point costs a fifth to a
    quarter of one of Term's on every engine: the committed frames average 196 months,
    Term's 330, and no month sums a pool.
  - The compiled peak grows by less than 0.1 MB over 6,006 points; modelx's by 22.5 to 23.1
    MB over 126. `Data` takes 0.08 to 0.09 s, the frames 0.08 to 0.10 s; every run sums
    `net_cf` to −1,399,652.223 a copy. Other agents' work shared the machine, so the
    times are upper bounds.
  - M16's first C6, whose runs started below 2 but whose engines' runs started at up to
    2.80, is set aside: 0.229 ms and 0.765 ms compiled, 10.3 and 325 times on `net_cf`.
- *Stack.* Each head cold on a row of its own at the longest cover, issued now and 120
  months on alike, with the selective-lapse loading on, by bisection in steps of 8 KiB:
  `net_cf` at the end of cover ran on 224 KiB and not on 216; the count's head there on 216
  and not 208; `net_cf` at the end of the frame on 168 and not 160; the cohort's share on
  168 and not 160; the waived share on 176 and not 168; the streams in payment and the
  instalments to date on 160 and not 152; every head in one child, `Data` read by the
  first, on 208 and not 200. The test's bracket: 256 KiB ran and 192 not. Compiled, the
  deepest call needs a recursion limit of 25 cold and 2 once `Data` is read; the export
  needs 1,843 at the end of the frame and 1,723 at the end of cover, the sample's reports
  128.
- *Times and peaks*, each `wait4`'s peak of the largest process:
  - the `income_guarantee` shard, 15 tests, by default 3 min 56 s (236 s; 241 s wall),
    its peak 2.32 GB, the build and C3 79 s of it; under `JPLIB_SEC_FULL=1` 5 min 47 s
    (347 s), its peak 2.42 GB, the splice grid's C4 133 s of it, the build and C3 83 s;
  - the `toolchain` shard, 1 test, 43 s by default and 45 s on the full grid, its peak
    368 MB;
  - the module without the compile tests, by default, 351 passed and 241 skipped, in
    3 min 21 s (201 s; 207 s wall), alone, its peak 2.38 GB: within J6's five minutes,
    where M15's last gate took 3 min 20 s over 307 passed;
  - on the full grid, under `JPLIB_SEC_FULL=1`, 592 passed, in 5 min 32 s, its peak
    2.35 GB;
  - jplib's suite without the SEC modules, 1,334 passed and 13 skipped, in 9 min 21 s,
    its peak 2.83 GB;
  - `doccheck.py`, 565 pages and 0 warnings or errors, in 3 min 50 s, its peak 1.50 GB.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py`'s IncomeTerm cases
  and its sums' tests, 58 passed and 2 skipped, with the floors; the three guarded tests:
  the guard's passes, the other two skip at the guard, naming 3.11.

**Gate.** Every item of the brief's, on `ebb1739`, the tree of both commits rebased onto
`63203ff`:
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=income_guarantee python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 15 passed, and with `JPLIB_SEC_FULL=1`, 15 passed; the
  same with `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `Medical_JP_SEC` and `WholeLife_JP_SEC`: each "the generated files
  are current" and "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and jplib's harnesses agree outside the product specs,
  149 statements compared, 77 and 38 set aside; uklib's too.
- `doccheck.py` 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the
  two pages it regenerated; `md_lint.py` over jplib 0.
- The first gate run, before the restart, found `test_the_docstrings_parse_as_rst` failing:
  a reflow had dropped the blank line after the Projection docstring's *Naming* rubric. It
  is restored in the C step's commit, and the docstring tests pass.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories, and its new policy id, `IG-JP-7001`, names no one.

**Faults.** Each fault was injected into a scratch copy of the tree, one at a time, by a
script of the builder's, and each run was held to the test meant to catch it. 28 were
injected, six of them on a build of their own, and 28 were caught, the `j` cache by the
spec's derivation test alone.
- *A dict cache:* `cohort_frac(t)` left out of the sample. C3, the typing guard, 12 faults,
  the share, its reinstatements and the pipeline per policy issued among them, on a build.
- *A Python object in a cell's C locals:* `held = int(data.reinst_pipeline_count()[idx])`
  in `proj_len`. C3, on a build.
- *A refusal's message differing between engines:* the zero divisor unguarded. The compiled
  refusal test: compiled "float division", modelx "float division by zero", on a build;
  modelx alone, which raises Python's words either way, could not see it.
- *A power past the largest float unguarded:* `inflation_factor` without M22's raise. The
  compiled refusal test: compiled `inf`, and a `result_cf` that returns, where modelx
  raises `OverflowError`, on a build.
- *A cache one too small,* `lag` 36 with its derivation left alone: C4 at the contract's
  extremes, 50 mismatches, the first `cohort_frac(0)` on the row restated in its last
  covered month, compiled `IndexError` through the pipeline per policy issued at lag 36, on
  a build; and the spec's derivation test, without one.
- *A cache one too small, caught by the derivation test alone:* `j` 59 with its derivation
  left alone, on a build, where C4 at the extremes passed: mx2cy raises a spec's size to the
  largest argument the sample passes, plus one, and the sample passes `j` 59, committed
  point 16's last stream, so the build is the shipped one. The spec's derivation test fails
  it.
- *A Python builtin in a cell:* `round(...)` in `premium_mth_pp`. C5's static test.
- *An array read unchecked on one side:* `annuities_guar_init` without its lower bound. The
  padding test.
- *A decode by rounding:* the issue age rounded in `Data`. The decode test.
- *A total's compensation dropped:* the claims total added plainly. The all-total test,
  against its row's own kinds, on the both-modules rows, before the guard.
- *A sum's compensation dropped:* the streams ending at expiry summed plainly. The sums
  test, on seven twins.
- *The also dropped from a C4 call:* the float keys' comparison without it. The
  conventions' static test.
- *A code the also leaves out:* `ALL` dropped from `_INCOME_CODED`. The codes test, on
  every row.
- *The guard inverted,* `SUM_COMPENSATES` negated. The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* *an assertion moved past the
  guard* and *a pinned count off by one.* The conventions' 3.11 test, each.
- *IncomeTerm's shard missing from `cython_jp`.* The conventions' shard test.
- *A vector of another dtype,* the living-needs flags float64. The dtype test.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *The sample's limit off its comment,* 7,000. The sample's test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`.
- *A check that passes NaN,* `check_net_cf` written `not abs(r) > tol` (the coordinator's
  fault). The NaN-residual tests: the NaN mortality factor leaves the check True.
- *The pipeline per policy issued unbounded above,* twice: with the bound dropped, the T5
  case of an infinite share fails first; with infinity alone refused, the case of the float
  above 1.
- *`reinst_int_rate`'s domain dropped* to −10. The module-rate test, −1 not refused.
- *A total's order*, the review's, its O1 to O3: `check_net_cf_resid` adding
  `claims(t, ALL)` for the kinds (O3), caught by T1 at atol 0; `claims(t, ALL)`'s loop
  reversed (O1) and `annuities_ended`'s (O2), equivalent on every row reached, 0 of 3,219
  three-kind months and 0 of 13 expiry sums parting, as Term's `qbar` loop was: a
  compensated sum rounds the exact sum there, whatever the order.

**Carried into later products.**
- *The pipeline's compiled form, for Term's pool step.* The pool takes this shape, written
  out here:
  - `Data`: two float64 arrays `[point, lag]`, the lives counted as the policies are and
    the same per policy issued, padded with NaN at lag 0 and past each point's last, from
    one companion with two columns, beside int64 vectors of each point's count of lags and
    its last and an int of the widest; per policy issued refused above 1, as
    `cohort_frac_init` is, counted refused below 0; both read by element.
  - `Projection`: one accessor for each column, parameter `lag`, which asks `proj_len()`
    first, then refuses `lag < 1` or `lag > last` naming the point and the lag; the count
    reads the counted column with no factor, the cohort's share the other, neither
    dividing; the month a lapse lies back is counted to a float lag, `while t - s < L`,
    never `int()` of a double; the spec's `lag` is the window's months plus one, derived in
    its comment.
  - Tests: the T5 cases of each column, the padding test at both ends of both columns, a
    compiled C4 case on a point counting no policy in cover, and both columns in the
    compiled refusal test, at lags 0 and past the last, on a point holding the pipeline
    and on one holding none.
- *The NaN-residual tests* go to Term in its pool step, as the coordinator directs, in §4's
  form: each residual NaN at the first and at the last index of its check's own range, on
  every committed point, the range the test's own, so that a check's loop a month short or
  late fails, which NaN at every index cannot show.
- *Measure the stack at both ends of a chain.* A head whose chain changes past cover can
  need less stack at the frame's end than at cover's; the stack test calls each head where
  its deepest chain runs, and the record bisects each.
- *mx2cy raises a spec's size to the sample's largest argument plus one.* A size below
  what the sample reaches builds the shipped model, so C4 cannot see it; only the spec's
  derivation test does. Here the sample reaches two sizes whole: `j`, through point 16's
  stream 59, and the kinds' width, through `ALL`, 4. A fault of a cache one too small is
  injected where the sample does not reach, as `lag` here, past the committed pipeline's
  six lags.
- *A product with three or more kinds paid in a month* writes its total as a compensated
  loop, as this one does; one with at most two may write it left to right, as Term's does.
- *A domain chosen is said to be chosen.* `reinst_int_rate` is refused at or below −1, an
  interest rate's own range, though at −1 the growth is 0.0 and below it real at a whole
  power: only a fractional power is complex in modelx and NaN compiled. A product that
  narrows a Reference past USLIB-SEC-PLAN.md §7.8's "no real result" says so in the
  docstring, the page and the record, or narrows the refusal to the powers that need it.
- *Each Reference a refusal prints has a refused case written as an int,* which the
  compiled model holds as a C double, printed as `float()` prints it: a refusal that
  printed one as set passes every float case.

**Review and rework.**
- *The review.* A second agent reviewed `63203ff..ebb1739` against the briefs, the plan
  (§0, §2, §4 with both *Settled by Term's* lists and *Settled by Medical's E step*, §5,
  §6.2 with *Record — M15*, §6.1's *Record — M2*), uklib's *Record — M2* and uslib's R4–R17,
  D11–D13 and M22, re-running every number by a script of its own.
  - No number moved: 1,933,064 values of the E and EC models, every cell at every argument
    the committed points reach under eight settings, identical bit for bit, and the
    compiled model modelx's on the same rows. It confirmed the build, the caches, the
    stack bracket, the export's recursion need and the analysis of `j`'s cache.
  - Five findings: none in the numbers; two gaps in what the tests hold, the NaN-residual
    test's form and the References' int-written cases; three in process and prose, C6's
    load, `reinst_int_rate`'s stated reason and the record's fault count. 33 faults, 27
    caught and 6 missed: 3 real, R3, R3b and B5, and 3 equivalent, O1, O2 and F41.
- *The decisions* (the orchestrator's): each finding as its fix, the NaN-residual test in
  §4's form with the first and the last index of `_check_args`' range for every check, as
  `WholeLife_JP_SEC`'s; an int-written refused case for each of the five References;
  C6 rerun with every engine's run starting below load 2, as the tool reports it; the
  `reinst_int_rate` refusal kept as a domain chosen, its reason corrected; the record's
  count and carried item corrected and the review's total's-order faults added.
- *How each finding was closed*, all in `c664d71`, on `70b7665`.
  - *Finding 1.* `test_a_check_fails_a_residual_that_is_not_a_number` takes §4's form
    (`NAN_CHECKS`): for each of the seven checks, the residual's formula is replaced by
    one NaN at the first index of its check's own range and 0 at every other, then by one
    NaN at the last, on every committed point; the residual must be NaN at that index and
    at no other of the range, and the check the bool False, where the shipped one is True.
    The range is the test's own (`_check_args`), so a loop a month short or late fails:
    the four frame checks from `t = 0` to `proj_len() - 1`, what is charged past expiry
    from the expiry date, the guarantee's arithmetic over cover's policy months, the
    normalization at 0. M16's every-argument form is replaced: NaN at every index holds
    nothing that NaN at the first does not, now that both ends are held on every point.
    R3 and R3b re-injected each fail it in the default run, on `check_pay_count`; the new
    form passes at stage E too.
  - *Finding 2.* Five int-written refused cases: `commute_rate` and `reinst_int_rate` at
    −2, `ln_cap` and `ln_defer_m` at −1, and `sel_lapse_ref` at 0, each refused in the
    words `float()` prints, "not −2.0", by T5 in modelx and by the compiled refusal test,
    which takes every refused case of the two lists. B5 re-injected fails T5's
    `reinst_int_rate` case in the default run, and the compiled refusal test on a build.
  - *Finding 3.* C6 rerun on a build of the reworked model, until three runs of the tool
    had every engine's run start below a 1-minute load of 2, 1.45 to 1.96, a fourth set
    aside at 2.25 (*Measured*): compiled 0.171 ms a point on `net_cf` and 0.735 ms on
    `result_cf`, the export 2.14 and 2.64, modelx 70.0 and 74.5; 12.6 and 3.6 times the
    export, 409 and 101 times modelx. `model-sec.md`'s *Speed*, this record and the
    commit carry the new figures and the loads.
  - *Finding 4.* The refusal is kept, and its reason corrected in `proj_len()`'s and
    `prem_arrears_pp`'s docstrings, the T5 comment and docstring, `model-sec.md`'s
    departures and its *A domain the C step chooses*, and this record's *Departures* and
    *Carried*: an interest rate's own range, as `commute_rate`'s, not refused for want of a
    real result.
  - *Finding 5.* *Faults* counts 28 caught, the `j` cache by the derivation test alone, and
    gains the review's O1 to O3; the mx2cy item names the kinds' width beside `j`.
- *The rework's gate*, on `c664d71`, each figure `wait4`'s, other agents' work beside it,
  the 1-minute load 1.1 to 3.7:
  - the module without the compile tests, by default, 356 passed and 241 skipped in
    3 min 16 s (196 s; 203 s wall, 202 s CPU), its peak 2.37 GB, within J6's five
    minutes; on the full grid, 597 passed in 5 min 45 s (345 s; 351 s wall, 346 s CPU),
    its peak 2.35 GB;
  - the `income_guarantee` shard, 15 passed, by default in 4 min 2 s (247 s wall, 249 s
    CPU), its peak 2.30 GB, and on the full grid in 5 min 43 s (348 s wall, 355 s CPU),
    its peak 2.49 GB, the stack's bracket 256 KiB ran and 192 not; the `toolchain` shard,
    1 passed, in 45 s, its peak 368 MB;
  - the conventions suites, `test_compiled_conventions_jp.py` without the compile tests,
    `test_model_conventions_jp.py`, `test_sec_support_jp.py` and
    `test_check_sec_harness_jp.py`, 585 passed and 13 skipped, in 6 min 23 s, its peak
    2.56 GB;
  - Python 3.11.18, the three guarded tests, none changed: the guard's passes, the other
    two skip at the guard, naming 3.11;
  - `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
    `IncomeTerm_JP_SEC`, `Medical_JP_SEC` and `WholeLife_JP_SEC`, current, each
    reproducing its fingerprint; `check_sec_harness.py` clean, 149 statements, 77 and 38
    set aside; `doccheck.py`, 565 pages and 0 warnings or errors, in 3 min 42 s; the
    scaffolding's dry run 0 files; `md_lint.py` over jplib 0;
  - the review's three real misses, re-injected each into a scratch copy, each caught in
    the default run, 355 passed and 1 failed: R3 and R3b by
    `test_a_check_fails_a_residual_that_is_not_a_number[check_pay_count]`, B5 by
    `test_a_module_rate_outside_its_domain_is_refused[reinst_int_rate at -2, written as an
    int]`; B5 too, on a build, by the compiled refusal test.

### 6.3 Whole life (終身保険) — `WholeLife_JP_SEC` (E: L, C: M)

*Today:* the policy clock from issue, `t = 0` the first policy month, frame
`0 .. proj_len() − 1`, `proj_len() = 12 (ω − x) + 1` with ω the table's terminal age (109 M, 113
F). The frame stops in the first month of the terminal year, where `q = 1`, so it ends with no
rows of zeros. `result_val()` sits beside it on the anniversary key `d = 0 .. proj_years()`. All
ten points are new business (949 rows on seven, 817, 589, 349). S has no in-force mechanism (no
`duration_inforce`, `proj_start()` or `*_init`), so E adds running in force from nothing.

In its place, an in-memory prototype (S's formulas, 31 cells replaced, 12 added) restated S's
points and seven variants at 125 in-force months and 6 future ones (576 cohort rows, up to 49 on
one row). Every column of `result_cf()` and `result_pols()` matched S to 4.7e-13 relative
(1.2e-13 shipped), all six checks passing once the decrement-sum check counted the cohorts. Each
state, dropped, shows what it carries. Without the APL cohorts, points 5 and 6 restated from 168
pay death claims 3.0 to 4.7 % low. With the cohorts' balances at 0, the cohorts outlive their
exhaustion and death claims run up to 8.7 % high. Without the 契約者貸付, point 7 restated after its
draw keeps 0.165 of a policy past its loan-excess exit and pays 11.6 times S's death claims.

*E — the opening state* (D6). The 保険料積立金 and 解約返戻金 are **closed forms keyed by the
anniversary**: `prosp_val_pp(d)`, from the age recursions `epv_death(y)` and `annuity_due(y, n)`,
then a deduction and a multiplier. They carry no state. Nor do the 低解約返戻金型 cliff (a step in
`cv_mult_at_m(u)` at `u = 12m`), the premium term (ending at `prem_end()` while cover runs to
ω), or the clawback (an APL cohort keeps `k V` for life). The state is the counts and the loans:
- `policy_count`: the paying cohort entering month 0 (`pols_if_pay(d)`).
- **The APL cohorts**, in a companion `apl_cohort_sec.csv` keyed `(point_id, s)`, `s` the entry
  anniversary (`12 s < d`, `s < prem_end()`). Each row holds `pols_apl_init`, the count entering
  month 0 (`pols_apl_in(d, s)`), and the balance at two instants. `loan_apl_pp_prev_anniv_init`
  is the balance at the anniversary `d0` on or before the valuation date, interest to it
  capitalised, before its advance: `loan_apl_pp(d0, s)`, which S nets the year's benefits off.
  `loan_apl_pp_init` is the balance entering month 0. Live rows reach 13 shipped and 49 on a
  female-15 終身払 variant, with 99 keys at most. **The crux:** S keys each cohort by entry and
  never averages, so the state is a vector whose length the point decides, IP's shape.
- `loan_pp_prev_anniv_init`, `loan_pp_init`: the 契約者貸付 at the same two instants.
- `pua_sum_assured_init`: the 払済保険金額, where conversion precedes the year under way. The whole
  point converts at once, so there is no paid-up count strand (UK WOL's).

On an anniversary valuation the two instants are one: `Data` holds each pair equal, and the
default, premium, APL test and advance, draw, loan-excess test and conversion are month 0's
events. Mid-year a pair differs by the year's draw or advance, and the second instant is history
(K14). The prototype first carried one balance and re-ran the year-opening test at today's
`i_loan`, which S's flat Reference hides. At the 8 % ceiling, 3 of 7,022 passed tests flip
(variant 101 at anniversary 40, margin ¥514.56). A flipped cohort is counted in month 0 and
dropped in month 1 with no exit, failing `check_pols_roll_fwd` (point 6 at 160, under 12 %). So
the searches start at `d0`, or at `d0 + 1` mid-year.

Every balance is history: S compounds it from issue at today's `i_loan`, which two carriers
revise half-yearly on existing loans [S7] [S11], so each balance takes a K14 test at another
rate. The 払済保険金額 is history only through a loan at conversion, which S double-counts (below).
With that refused, `Data` holds it to S's formula to a cent. The count checks start from
`policy_count` plus every cohort, and scale by that count.

*Between anniversaries*, values are linear interpolations of closed forms (`cv_at_m(u)`), and
loans are read at `loan_pp(duration(t))`. So uslib's `anniv_mth(t)` read (R2) has no use: every
read ahead is of a closed form. The far reads of state, `apl_fail_year(s)` and
`loan_fail_year()`, are loops in one cell over the annual loan schedule, reading no count.

*An owner decision the splice cannot see:* the value basis (`i_cv`, `acq_dedn_rate`, `i_std`,
the 2018 table) is fixed at issue by the 算出方法書 but held as model-wide References. That is right
for one vintage; a mixed-vintage block needs it per point.

*E — rebase* (R1a). 36 sites in 25 cells read or test a policy month as `t`. The clock and frame
are `duration`'s `t // 12`, `proj_len()` and three frame guards. The bases are `t == 0`, `t < 0`
and `pols_apl_in`'s entry month `12 s` (three sites). The calendar tests are `t % 12` in
`default_rate`, `premiums` and `dividends`, and `lapse_spike_rate`'s `t != 12m`. Acquisition and
initial commission sit on `t == 0`, per policy issued on `pols_if(0)`, so on `pols_new_biz(t)`
T1 holds at any count. `apl_fail_month(s)` and `loan_fail_month()` return `12 d` or
`proj_len()`, which six cells compare with `t`. `t + 1` is read four times in `claims` and
`lapse_dyn_factor`. `pols_apl_carried` reads `(t − 1) // 12` and `t <= 0`, and
`check_loan_roll_fwd_resid` reads `12 d` twice. `check_decrement_sum_resid` reads `pols_if(0)`;
the roll-forward's `pols_if(t + 1)` needs `pols_new_biz(t + 1)`. `inflation_factor` falls under
D7.

Eight more sites, in eight cells, run the anniversary key back to issue: the bases of `loan_pp`
and `loan_apl_pp`, four searches, `pua_sum_assured`, and `result_val`'s `loan_pp`.
`apl_active()` gates the cohorts on the future default rate, and must count those carried in.
Before issue, `mort_rate_base` raises at age 14 on an issue at 15; `lapse_rate_base` clamps to
year 1; `default_rate` fires; and `claims` and `dividends` read negative anniversaries. With six
cells guarded by `is_active(t)`, the future rows were exactly zero before issue.

*E — inputs, counts and caps.* On the valuation clock (D7): expense inflation, S's `(1 +
i)^(policy_year − 1)`, becomes `(1 + i)^(t // 12)`, 0 in the splice; `i_loan` applies to every
balance from the valuation date; `div_spread`. No path input; all else is on the policy clock.
Counts run in two strands: paying (`pols_if_pay`, then `pols_pay_bef_decr`) and APL
(`pols_apl_in`, then `pols_if_apl`). The timings are `BEF_DECR`, `BEF_LAPSE`, `BEF_SPIKE` and
`AFT_DECR`, and SEC adds `BEF_NB`. The paying strand runs **two cells a month**; reading
`pols_if_pay(t − 1)` first folds it to one, bit for bit. Mortality's cap `min(1.0, q ×
mort_be_factor)` becomes `min(q, 1.0)`. It never binds on the shipped points: it needs a factor
above 1.147 (M) or 1.138 (F), and ω's 1 is a branch. So the cap test uses `mort_adj` 1.2. The
value construction reads the table uncapped. `default_rate` is uncapped: at 1.5 the paying count
goes to −0.498. The lapse bounds keep S's order: `lapse_rate`'s `min(1.0, …)`, which cannot
bind; `lapse_dyn_factor`'s; and `lapse_spike_rate`'s `min(1.0, s)`, which read a blank as
certain surrender until M0 item 0 put the bound second.

*Splice months:* 1, 11–13 (the first anniversary and cohort); 24, 25, 30 (5's `s = 1`
exhausted); 58–60 (9's dividend); 96, 107–109, 115 (4's conversion); 119–121 (9's cliff); 160,
167–169 (6's `s = 1`, 8's dynamic lapse); 178–181 (the cliff); 467–469, 474, 479, 480 (7's
draw); 623–625 (7's loan excess); 300, 600, each last month; future rows at −1, −12, −120. Only
5 and 6 reach the APL, 7 the loan and 4 the conversion. The 終身払 points 3 and 10 reach no cliff.
Variants: 終身払 with the APL (49 cohorts at female 15, against 13 shipped); the APL with a
conversion and with a loan; a female APL point; `mort_adj` 1.2; dynamic lapse with the APL;
mid-year from S at another `i_loan`.

*C:* `mort_table` becomes `[sex, age]` padded 0..114, ω an int `Data` cell per sex (S finds it
with pandas); `lapse_table` becomes `[policy_year]`, its last year an int cell. `sex`,
`dividend_type` and the three bools are decoded, the bools to int64 (S's `bool()` reads a blank
as True). Timings become codes, `BEF_NB` 0 to `AFT_DECR` 4; `claims` totals `DEATH` and `LAPSE`
left to right. **The cohort sums** (`pols_apl_carried`, `pols_apl`, `pols_apl_exit` and three in
`claims`) add up to 13 non-zero terms, 49 on the variants. Left to right they differ from S's
`sum()` in 595 of 1,898 APL months, so each is a compensated sum held to S by `float.hex`.
`apl_entry_years(t)` returns a `range` (R10). The model also has seven generators, an
`apl_advances` `sum(1 for …)`, seven `raise`s and two text returns, but no `round`, `math`,
keyword call or float parameter. `annuity_due(y, n)` and `_std` are banded (`y + n = x + m`, or
`n = 0`), so they are re-keyed to `y` (R15). The EPV recursions climb to ω + 1, 100 levels at
age 15, beneath any chain whose first month first reads a value: a cold `pols_exit_cum` runs its
chain plus 90, or plus 110 at the longest cover. Written as loops in one cell (R2), they keep
that overhead small. Caches at the longest cover (female, 15, 終身払, 1,177 months): `t` to 1,299
(1,177 + 120 + 2), `u` to 1,177, `d` 0..99 and `s` 0..98. Three `[t, s]` cells are 1,299 × 99,
about 1 MB each; two are `[d, s]`. The caches are sized from `omega_age_max`, 113, a
Reference bounding the table's terminal age, which `proj_len()` refuses past (*Record — M4*;
§4). S enforces no spec bound: issue age 15–80 (81 projects), the
term (−5 projects as 終身払), the sum assured's band. `proj_len()` refuses each. `apl_advances` and
`cum_prem_pp` are never reached.

*S's own defects met:*
- **A 契約者貸付 drawn before a 払済保険 conversion is netted twice.** The conversion buys
  `(CV − L) / A`, yet the loan stays and is tested against a value already net of it. Variant 105
  (90 % drawn at anniversary 5, converted at 9) has `loan_pp(9)` 670,503.54 over `cv_pp(9)`
  605,823.13, so its whole paying cohort exits at 108, paid nothing. Refuse the combination.
- **A draw or advance goes un-netted in the year it opens**, because benefits read
  `loan_pp(duration(t))`, the balance before it. Point 7's deaths in policy year 40 pay
  ¥5,000,000, not ¥1,852,239.38: that year's death claims are 63 % high and its surrenders 80 %
  high. SEC keeps this, for T1.
- **A default on the first premium**, at `t = 0`: 1 % of points 5 and 6 exit with nothing, after
  acquisition and commission were charged on them.
- **`Data` validates almost nothing.** Each of these passes every check: a blank `mort_adj`
  (certain death in month 0); a blank `lapse_spike` (certain surrender at 払込満了); a spike of
  −0.5 (in force rises to 1.056); a `mort_adj` of −0.5; a `default_rate` of 1.5. A negative
  `default_rate` reads as off. A blank `pol_loan_util` stops death benefits after the draw, and
  one check catches it.
- An APL point that converts moves every cohort to the paying cohort's sum (variant 104);
  `model.md` names Endowment_JP_S's `surr_charge_at_m(u)`, which this model lacks.

*Names:* a case-insensitive search of the three CSVs for 78 terms finds none. The terms are
every publisher (kana, kanji, Latin), brand, product, document code, host and file name
`sources.md` cites. Provenance cites only `[R12]`, `[REG-R31]`, `[REG-R18]` and `[REG-R21]`.

*S tests:* on a scratch copy, `test_inputs_live_beside_the_model`, which pins the exact CSV set,
fails with the `*_sec.csv` files beside it.
`test_an_input_can_be_swapped_without_touching_formulas` writes into the product folder; it
should use `tmp_path`, as uklib's M5 did. The J5 conventions count a registered sibling's CSVs,
so `INPUT_FILES` must name the companion. jplib retires `loan_bal`, so the columns are
`loan_pp_*`, and S's tests forbid `maturity_*` names.

*Carries:* endowment shares five things: the closed-form values at `u = duration_mth(t) + 1`; an
annual `loan_pp(k)` with the year's advance unnetted; an R1a site at
`apl_advance_pp(12 * (k − 1))`; the two instants with K14 at `i_loan`; and the vintage question.
Its APL pools into that loan, so it needs no companion, and its EPVs take a float rate (R14). FX
whole life is an account-value chassis: one pooled APL cohort and a monthly loan, so columns.
Every jplib S model caps bound first and reads bools with `bool()`.

#### Measurements

- **S run:** read 0.3 s, then 8.2 s cold for the ten points through three reports and six checks
  (`result_cf` takes 1.2 s and 2.0 s on points 5 and 6, 0.1 to 0.4 s on the rest); every check
  passes. On the scratch copy the S module ran 87 tests in 11.0 s, and the WholeLife conventions
  24 tests (1 skipped) in 8.6 s.
- **Cold depths in S** (stack trace, on a model just read):

  | Call | Depth |
  |---|---|
  | `net_cf(948)`, points 1 and 5 | 1,904 (949 `pols_pay_bef_decr` + 948 `pols_if_pay` + 7) |
  | `net_cf(1176)`, F15 終身払 APL, the longest cover | 2,359 |
  | `pols_apl_in(600, 9)`, point 5 | 495 |
  | `pols_apl_in(1100, 60)`, variant 101 | 1,446 (opens the paying chain at 720) |
  | `pols_exit_cum(948)` | 1,038 (949 + 89) |
  | `loan_apl_pp(52, 9)` | 120 |
  | `epv_death(15)` | 100 |

- **Cold depths in the prototype**, one cell a month: `net_cf(T − 1)` 956 (948 + 8) on the
  anchor and 1,183 (1,176 + 7) at the longest cover, each issued now or 120 months on;
  `pols_exit_cum(T − 1)` 1,038 and 1,286.
- **Restatement:** 131 rows, 100 on S's points (6 of them future) and 31 on variants 101–107.
  The worst relative errors are 1.17e-13 shipped (point 10 at 300) and 4.69e-13 overall (106 at
  888). Groups peaked at 195 to 925 MB with rows released after comparing; all rows unreleased
  were killed at 8.6 GB.
- **Dropped states:**

  | Restatement | Death claims | Surrenders | Net cash flow |
  |---|---|---|---|
  | 5, no cohorts, D 168–948 | −3.05 to −3.97 % | −1.63 to −2.76 % | −2.91 to −3.63 % |
  | 6, no cohorts, D 167–181 | −3.81 to −4.68 % | −4.70 to −5.58 % | −4.74 to −5.44 % |
  | balances at 0 | up to +6.18 % (5), +8.65 % (6) | | |
  | 7, loan at 0, D 480 | +1,064 % | | |

  Balances at 0 change nothing at D 13, 25 and 30, nor the loan at 0 at D 468–479.
- **K14:** flips at 8 % on variant 101 at `s = 12, d = 40` (¥514.56) and `s = 44, d = 92`
  (¥528.04), and on 104 at `s = 2, d = 5` (¥351.37).
- **Live cohorts at most:** 13 (point 6) and 10 (point 5); 49, 45, 37 and 12 on the variants.
- **Checks catch:** a blank `sum_assured`, which fails four checks; a blank premium or default
  rate, which gives NaN.

#### Record — M3, done 2026-12-01

Built in three commits on `jp-sec/savings`, as J2 and §7 ask: `WholeLife_JP_S` copied with
only `_name` changed, the enhancement, and the Phase 1 fingerprint frozen alone, made as
`bbad998`, `f588afb` and `088208e` on IncomeTerm_JP_SEC's E step and landed on
`claude/sharp-galileo-4xqc1l` as `2f4802e`, `91e552d` and `46b836c`. One agent built it. A
second agent reviewed it, and one commit reworks it on the review's twenty findings
(*Review and rework*), made on `79a9a39`, Medical_JP_SEC's refrozen fingerprint, and rebased
onto `ebb1739`, IncomeTerm_JP_SEC's C step and its docs, without a conflict. The committed
table, the companion and the fingerprint do not move, so nothing is refrozen. Each commit
was pushed as it was.

| Step | Commits |
|---|---|
| The copy | `2f4802e` |
| The enhancement | `91e552d` |
| The fingerprint | `46b836c` |
| The review's rework | `8f84ff4` |

**What exists now.**
- *`WholeLife_JP_SEC` at stage E.*
  - `Projection` keeps 118 of `WholeLife_JP_S`'s 119 cells: 4 unchanged (`sex`,
    `prem_end`, `prem_net_level_std_pp`, `cv_base_pp`), 51 with a new docstring only, and 63
    rewritten, `pol_val_pp` and `pol_val_base_pp` among them since the rework wrote their
    floors value first. `apl_entry_years`, which returned a `range`, gives way to
    `apl_entry_count`, its length.
  - It adds 21 cells:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `duration_init` (the
      anniversary `d0` on or before the valuation date), `anniv_first` (the first
      anniversary the projection makes: `d0` on an anniversary or for new business, `d0 +
      1` mid-year), `t_entry`, `is_active`, `end_mth` (S's frame from issue) and
      `pols_new_biz`;
    - the basis fixed at issue, read from the point: `i_cv`, `acq_dedn_rate`, `i_std`, each
      a cell in place of S's Reference of its name;
    - the opening state's accessors: `loan_pp_prev_anniv_init`, `loan_pp_init`,
      `pua_sum_assured_init`, `pols_apl_init(s)`, `loan_apl_pp_prev_anniv_init(s)`,
      `loan_apl_pp_init(s)`, with `pua_held()` and `apl_cohorts_held()`;
    - `apl_entry_count(t)`.
  - Lower-case References hold the contract's bounds, which `proj_len()` checks:
    `issue_age_min` 15 and `issue_age_max` 80, ints, bounds; and `i_loan_max` 0.08, the
    年8% the 約款 caps the loans' rate at, on the points with the APL or a loan; `i_loan`
    itself, which every point reads, is refused on every point where it is not a finite
    number. `div_period` is the float 5.0, a computation parameter, refused where it is not
    a whole number above 0. `Data` holds the premium term and the sum assured to the
    contract's menu, as it holds a code to its set, and the two basis rates to 0 or more.
  - `Data` keeps S's four cells, `model_point_table` rewritten with 19 rules, and adds five:
    `apl_cohort` (7 rules), `apl_cohort_count` and `apl_cohort_last` for the companion,
    and `mort_age_first` and `lapse_last_year`, which check their tables before a
    projection cell reads them. It reads `model_point_table_sec.csv` and
    `apl_cohort_sec.csv`, and holds `future_horizon_mth`, 120.
- *The opening state* (D6), each column documented in `model-sec.md` with its instant, S's
  state entering month `d`, before any month-0 event:
  - `policy_count`, S's `pols_if_pay(d)`: the paying cohort alone, the APL cohorts beside
    it in the companion, as uklib's WOL_UK_SEC counts its paid-up policies beside its count.
  - `i_cv`, `acq_dedn_rate` and `i_std`: S's References on every generated row (K17, §9
    item 11). The 2018 mortality table stays the one file both models read.
  - `loan_pp_prev_anniv_init`, S's `loan_pp(d0)`, the balance at the anniversary on or
    before the valuation date, before its draw, which S nets the year's benefits off; and
    `loan_pp_init`, that plus the draw made at `d0` where `d` is mid-year in the draw's
    year. On an anniversary the two are one, and the draw there is month 0's.
  - `pua_sum_assured_init`, S's `pua_sum_assured()`, present exactly where the conversion
    came before the valuation month, `d > 12 (pua_year − 1)`, and blank elsewhere.
  - `apl_cohort_sec.csv`, keyed `(point_id, s)`: on each point in force that can hold a
    cohort (S's `apl_active()`), one row for each entry anniversary `s` from 0 to
    `min(ceil(d / 12), prem_end()) − 1`, an exhausted cohort among them at a count of 0 and
    S's inert balances. `pols_apl_init` is S's `pols_apl_in(d, s)`;
    `loan_apl_pp_prev_anniv_init` S's `loan_apl_pp(d0, s)`; `loan_apl_pp_init` that plus
    the advance S made at `d0` where its test passed, mid-year. `proj_len()` refuses a
    point whose companion holds other than exactly those cohorts.
- *The two strands and the searches.* The paying cohort runs one cell a month from
  `t_entry()`, reading the month before first, where S's runs two. A carried cohort opens at
  `t_entry()` from the companion; one entering in the frame opens at `12 s −
  duration_mth_init()` from the month's defaults. The balances roll forward from `d0`, a
  year's interest on `loan_pp_init` to `anniv_first()` mid-year; the searches for an
  exhaustion and for the loan excess start at `anniv_first()`, so a test already made is
  history, and one at the valuation date is month 0's, at today's References.
- *`model_point_table_sec.csv`*, 23 rows generated from WholeLife's `SecSpec`, and
  *`apl_cohort_sec.csv`*, 31 rows.
  - S's ten points are twins, every one new business.
  - Twelve rows are derived: the anchor cell at 175, five months before 払込満了, and at
    180, the cliff's surge at `t = 0`; the suppressed APL point at 30, three cohorts, the
    third entered at the anniversary opening the year, and at 167, fourteen cohorts, nine
    in force; the ordinary APL point at 168, its first cohort exhausting at `t = 0`; the
    loan point at 474, mid-year in its draw's year, ¥3,147,760.62 carried, and at 624, its
    loan excess at `t = 0`; the conversion point at 108, the conversion at `t = 0`, and at
    115, ¥4,700,513.07 carried; the dividend point at 59, a declaration at `t = 0`; the
    dynamic-surrender point at 178; and the anchor cell in its terminal month, 948.
  - One row is future: the ordinary APL point issued at `t = 13`.
  - The companion holds three cohorts for the APL point at 30 and fourteen each for the two
    at 167 and 168.
  - The names search (*Departures*) finds none in either file.
- *`tests/test_whole_life_jp_sec.py`*, 53 tests and 500 cases in the settled forms: T2 on a
  core of 16 splices and a full grid of 215 (`sec_full`), with six variants of S's points in
  a copy of S's table; T3 on 3 futures of 38; T4 at 2.5 with every module on in the points
  that switch it on, and at ten billion policies, variant 13 at 421 among them; T5,
  table-driven (80 malformed rows, 22 companion lines, 6 points the contract does not
  issue, 6 cohort sets, 14 histories, 35 References at their edges, 22 unreadable table
  lines), with the every-state test; T6; the rules test; the clock; the cold chains and the
  refusal scan; K14's history tests; the caps and NaN tests, the six checks each failing a
  NaN residual at both ends of its range; the death benefits' floors; the clawback; the
  outside-cover guards; the block, the extract and the runner; the docstrings; core reach;
  C4's also; and C2's fingerprint. The tests that read the splice's models are a class,
  `TestTheSplice`, first, and those that read S as shipped another, `TestBesideS`, each
  class's fixture scoped to it.
- *The rest:* the spec in `jp_sec_support.py` between the markers, after Term's: the state
  extractors (`_whole_life_loan_prev`, `_whole_life_loan_init`, `_whole_life_pua`), the
  basis as twin state, the companion's builder (`_whole_life_cohorts`), `c4_also`
  (`_whole_life_c4_also`: the count at five timings and the claims at two kinds in every
  month `t = 0 .. proj_len()`) and the exemptions, `result_pols` and `apl_entry_years`;
  the registry entry after `WholeLife_JP_S`, `MONTHLY | MAN` with the twin and stage "E",
  and its four input files; `run_sec.py`, Term's runner with WholeLife's lines, the opening
  state printed where the point holds it, ASCII alone; `model-sec.md`; the conventions'
  entry carrying S's opening fact on the valuation clock (`EXTRA_POINT_ASSERTIONS`) and a
  sentence each beside Term's and IncomeTerm's under `CLOSING_POLS_IF`, `TWIN_FLOORS` and
  `TWIN_FRAME_ENDS`; the `sec_jp` leg; the scaffolding's five pages; jplib's index row and
  a sentence after Term's in the SEC paragraph.

**Departures and precisions.**
- *A balance is history, and so is a test already made* (§6.3, K14, D6). The balances roll
  forward from `d0`, and the searches start at `anniv_first()`. Variant 11's cohort entered
  at anniversary 2 passes its test at anniversary 3 by ¥714.38 at the shipped 2.75%, where
  the 約款's 8% would fail it by ¥1,360.78. Restated mid-year at 42 from S at 2.75% and run at
  8%, the test at 3 is history: the cohort is carried through months 0 to 5 and leaves at
  its next test, at anniversary 4, `t = 6`, which it fails by ¥18,064.34 (S at 2.75%
  fails it too, by ¥11,781.77); restated on anniversary 3 itself, the test is month 0's
  and the cohort exhausts at `t = 0`. Searched from `d0`, as the prototype did, the
  mid-year cohort is counted at `t = 0` and dropped at `t = 1` with no exit.
- *The mid-year history is held to the contract, not to today's References.* `proj_len()`
  holds a live cohort's balance entering month 0 to the year-opening balance plus the
  premium advanced at `d0` (a column), to a cent; a live cohort's year-opening balance and
  that advance together to the unsuppressed value at `d0 + 1`, to a cent, which the test it
  passed at `d0` would have refused at any rate from 0 to 8%; a cohort entered at `d0` to a
  year-opening balance of 0; a paying cohort in force to a loan within the value at `d0`;
  and a draw made at `d0` to at most the elected share of the value there,
  `pol_loan_util() CV(d0)`, to a cent. The draw's cap, `loan_cap_paidup` or
  `loan_cap_pay`, is a Reference, and the cap the draw was made under is history no
  Reference gives: held to today's cap, a sensitivity of 0 refused the loan point at 474
  (the domain test's accepted case). The rate the balances grew at before is history too,
  so there is no envelope on the interest.
  The orchestrator decided that the draw's envelope stands, and carries the review's lines
  for Endowment and FXWholeLife into §6.4 and §6.5.
- *The 払済保険金額 is held to the value bought, to a cent, in `proj_len()`*, not in
  `Data`: the value is the projection's, `max(0, CV(p − 1)) / A(x + p − 1)` on the point's
  basis. A loan drawn before a conversion, S's double netting, is refused by `Data`.
- *The companion is dense.* A point that holds any cohort holds every one it reached, an
  exhausted cohort at a count of 0 with S's inert balances, so a cohort dropped from an
  extract is refused rather than read as no lives. `apl_active()` counts a carried cohort,
  so a point whose defaults stop at the valuation date still carries its cohorts.
- *`apl_entry_years` becomes `apl_entry_count`.* §6.3's C list has `apl_entry_years(t)`
  return a `range` (R10); here the E step returns its length, an int, so the C step need not
  restructure the cell. The cohort sums iterate `range(apl_entry_count(t))`, and
  `pols_apl` and `pols_apl_exit` start at the float 0.0, so that each returns a float in
  every month, bit for bit S's values.
- *The value recursions are loops in one cell*, `epv_death`, `annuity_due` and their `_std`
  forms, S's products in S's order, bit for bit (§6.3's C list, R2), so that no chain of a
  hundred calls sits under the first value read. `annuity_due` keeps its two parameters;
  its re-keying is the C step's.
- *`pols_exit_cum` counts from `t_entry()`*, and `result_val` reads from `d0`. T2 holds the
  first by its increments, each S's to 1e-9 relative, floored at 1e-12 of S's running total,
  which S's increment subtracts out of, and the second from `d0` on.
- *The checks' tolerances scale with the count on the books*, `max(pols_if(t_entry()), 1)`,
  the paying cohort and every cohort carried. H9 says WholeLife's ledger checks fail at
  10⁸ policies; on the committed points the roll-forward's and the decrement sum's worst
  residuals pass S's tolerances 283 and 4,723 times at 10⁸, but the ledger's reaches 0.195 of
  its tolerance there, 1.3 times it at 10⁹ and 14 times at 10¹⁰. T4 runs at 10¹⁰, where each
  of the three passes its unscaled tolerance on some core point and closes scaled, and on
  the splice's variant 13 at 421, a paying count of 0 beside cohorts, where a tolerance
  scaled by the paying count would refuse what the roll-forward's closes. H9's sentence
  holds of the count checks, and of the ledger only from about 10⁹.
- *The T2 comparison's argument map* (`_splice_map`): S's keys of the anniversary-keyed
  state before `d0` are skipped, a history the row does not carry, and so are the loan
  roll's residual before `anniv_first()`, S's exhaustion keys of a cohort or loan S
  exhausted before `anniv_first()`, and S's advance count of a carried cohort, which the row
  counts from `anniv_first()` (`apl_advances`).
- *Outside cover*, every cell S gets wrong before issue holds 0, `lapse_dyn_factor` 1, the
  rates of `result_pols()` 0; `mort_rate` is guarded with the rest, and renewal commission
  reads the policy year only in cover. An unknown kind of claim raises before the guard, so
  a bad code is refused in every month, which the guard test asks outside cover.
- *The death benefits' floors bind nowhere the model accepts.* At a basis rate of 0 or
  more, which `Data` holds, the value never passes the sum assured, and each balance is
  held within the value: the paying cohort's by the loan-excess test and, carried in, its
  history rule; each APL cohort's by its continuation test and, carried in, the rule that
  its year-opening balance and advance lie within the value its last test was made
  against. So no input reaches them, and a test holds them with the sum assured in force,
  `sum_assured_at`, which only they read, put to 0 on a model read for it. Every floor is
  written with the value first, so that a NaN reaches the checks, where S's bound-first
  floors read it as 0; no number moves. The surrender's floor on an APL cohort binds, the
  settlement's on an exhausting cohort binds and is passed, and the core reaches all three.
- *J6: the default run takes a core of the whole-table tests* (`GRIDS`, uklib IP's form):
  scaling, ten billion policies, C4's also and the outside-cover scan of the committed
  points on `CORE_POINTS`, four committed rows among which every flow and counted cell is
  nonzero; the float keys and the extract on `KEYED_POINTS`, two of them, which read every
  key a table holds; the cold chains on the 終身払 shape issued 120 months on, and the
  refusal scan on 終身払 issued now; the runner on point 14 and on the block of a copy of the
  table holding `CORE_POINTS`; the clawback on one row; the domain test's refusals, its
  accepted cases with the full grid; and the every-state test on the ceiling's inputs, on
  the four points whose state is more than a count, at the edges of each window. T2's core
  is 16 splices and T3's 3 futures, the fewest among which the reach test finds every
  property and branch the full grid reaches. The full grid runs the rest, the committed
  table's block among it, and the every-state test on two sets of inputs at every
  anniversary and the months either side of it, the edges of every window.
- *What the module holds.* The splice's two models are read for `TestTheSplice` and closed
  as it ends, before the committed model is swept; S as shipped is read for `TestBesideS`
  and closed as it ends; each fixture releases its points as it closes its models, so that
  their memory serves the tests after it though the models are frozen out of the collector.
  The splice's S points are swept as the cases first need them, and the committed model's
  points are released once the cold sweep is recorded, each test recomputing the points it
  reads.
- *Names.* M0's names search, 83 terms drawn from `whole_life/sources.md` (publishers,
  brands, products, document codes, hosts and file stems), and 25 more written by hand in
  kana, kanji and Latin, find none in the product's five CSVs, the two SEC files among them.
  Both SEC files are ASCII.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13, each of this stream's heavy
runs alone but beside the other streams' (the 1-minute load 1.9 to 3.0), so each time is an
upper bound; each figure is `wait4`'s on the pytest process, its children's among it, on
`8f84ff4`:
- the default module, 244 passed and 256 skipped, took 4 min 8 s (248.4 s wall, 247.3 s of
  CPU), its peak 2.77 GiB, the load 2.19 at its start and 1.95 at its end: inside the
  orchestrator's 260 s of CPU and 4.5 GiB, where the review measured the built tree at
  5 min 26 s (331 s of CPU) and 5.36 GiB;
- the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 500 passed, took 17 min
  7 s (1,027.2 s wall, 1,020.3 s of CPU), its peak 4.83 GiB, the load 1.96 at its start and
  2.94 at its end; the every-state test took 2 min 54 s of it, where it took 30 min 15 s of
  the built tree's 45 min;
- jplib's suite without the SEC modules, 1,334 passed, 13 skipped and 7 deselected, took
  9 min 16 s (556.2 s wall), its peak 2.76 GiB, the load 2.94 to 3.00; `doccheck.py`, 565
  pages and 0 warnings, 3 min 33 s, its peak 1.46 GiB, the load 2.86 to 2.34.

Each fixture, built alone in a fresh process, adds: the splice's two models, its core
table generated, 1.27 GiB, and its twelve core points swept, 0.20 GiB more; the committed
model swept cold, 1.70 GiB, of which 1.28 GiB come back once its points are released; S,
its seven points swept, 0.64 GiB; and the every-state test's ceiling, 82 states of four
points, 0.27 GiB. The default run holds the splice through `TestTheSplice` alone, the
committed model's cold sweep until it is recorded, and S through `TestBesideS`, so that
none stands beside another; a run logging each test's memory found its peak in
`TestBesideS`, S beside the committed points the tests had recomputed. The built tree held
the committed model swept, S swept and the splice's S with its variants swept through the
whole run, beside the every-state ceiling's 1.22 GiB.

Every check of the gate is clean on `8f84ff4`: `gen_sec_points.py --check` and
`gen_sec_fingerprint.py --check` for Term_JP_SEC, IncomeTerm_JP_SEC, WholeLife_JP_SEC and
Medical_JP_SEC; `check_sec_harness.py`, both pairs agreeing; the scaffolding's dry run, 0
files; and the conventions' twins against S, in the suite. No CSV changed, so no names
search was due.

Cold, by modelx's stack trace on a fresh read, at the longest cover of each premium shape,
1,177 months from issue at 15 to the female terminal age, 終身払 and to 80, issued now and
120 months on, the APL on:
- `net_cf` in the last month and the paying cohort run 9 cells beyond their chain, the count
  before new business 10 and the cumulative exits 12, on either shape; an APL cohort's own
  chain, from its last month in force back to its entry month, 3, over 1,091 months on the
  終身払 shape and 695 on the other;
- all inside the module's 16. `WholeLife_JP_S`'s cold `net_cf` runs 2,359 deep at the
  longest cover, its paying cohort two cells a month.

**Faults.** Each fault was injected into a scratch copy of the repository's tools and jplib,
the worktree never touched, and each run was held to the tests meant to catch it, by a
script of the builder's. 52 were injected, and 51 are caught:
- *An opening column ignored* (4): the draw entering month 0 dropped (T2 at 474, the
  committed rows against S); an APL cohort's count read as 0 (T2 at 167); the 払済保険金額
  recomputed from the formula (the paid-up test); the basis read as S's Reference (the
  basis test).
- *History recomputed from References* (4): the 契約者貸付 recompounded from issue at
  today's rate (the K14 loan test); a test made before the valuation month searched again
  from `d0` (the flip test); an anniversary valuation's events taken as history (T2 at 168,
  the flip test); `apl_active()` blind to the cohorts carried (the cohort test).
- *A contractual test on the wrong clock* (11): the premium, default and dividend months,
  the cliff's surge and a cohort's entry month on `t` (T2, the policy-clock test); the
  surrender value and the dynamic factor read at `t + 1` (T2); the loan's no-excess sentinel
  at `proj_len()` (T2 at 179 and 180); acquisition at `t = 0` on the count in force, S's
  form (T2, the new-business test); inflation on the policy clock (the inflation test);
  `result_val` from issue (*below*).
- *A bound first* (3): mortality's, the lapse rate's and the cliff's caps, each caught by
  the NaN test.
- *A refusal removed, off by one or too strict* (11): the issue-age bound removed and off by
  one (T5's points not issued); the companion's last anniversary unchecked (the cohort-set
  case only it refuses, added while the faults were written, the other cases refused by the
  count alone); the APL advance's history unchecked (T5's histories); the draw held to
  today's cap (the domain test's accepted cap of 0); the loan rate's ceiling off by one
  (its accepted 8%); a read below the mortality table unchecked (its test); `Data`'s
  paid-up rule removed and its mortality-rate rule blind to NaN (T5's tables); the
  companion's anniversary pair unchecked (T5's companion); a state S reaches refused, a
  paying count of 0 (the every-state and edges tests).
- *A chain* (2): the paying cohort two cells a month (the cold-depth test); a refusal
  formatted inside an APL cohort's chain (the refusal scan).
- *The count* (5): a carried cohort dropped (T2, the roll-forward); the roll-forward's
  tolerance unscaled (ten billion policies); the exits counted from month 0 (the rules
  test); maintenance on whole policies (T4's scaling); `result_pols` without the new
  business (its test).
- *Outside cover* (2): the table rate read before issue, and renewal commission's guard
  removed (the outside-cover test).
- *The rest* (10): a docstring on the issue clock and a symbol-map row into a column gap
  (the docstring tests); the block summed plainly and a currency sign printed (the runner
  tests); a cell reading a generator column (the extract test); the table stale by 1e-9 of
  a count, and in a count's last digit (*below*), and the companion stale (T6); C4's also
  short of `AFT_DECR` (its test); the companion's builder dropping the exhausted cohorts
  (T6).

The first run, of 51, caught 49. It missed two, and a third was caught only by T2:
- `result_val` read from issue, its rows before `d0` holding the anniversary's balances.
  T2 compared the rows both frames hold, from `d0`, and so passed it. Its comparison now
  holds `result_val`'s anniversaries to S's from `d0` (`_compare`), and T2 at 115 catches
  it.
- A count of the committed table moved in its last digit, about 1e-16 of itself. T6 holds
  a computed float to 1e-12, by design (§5), and passes it; the same count moved by 1e-9 of
  itself, injected beside it as the 52nd, T6 catches. This one is below the tolerance the
  test states, and is not counted as caught.
- An APL cohort's count read as 0, which T2 at 167 caught, passed the cohort test, since 0
  doubled is 0. That test now holds the count to the companion's, nonzero and in force at
  `t = 0`, and catches it too.
Each change was folded into the enhancement commit, and the three faults run again on the
final tree.

*The rework's faults.* The review's twenty missed faults were injected again, each into a
scratch copy of `8f84ff4`'s tools and jplib, and each run on the default run's tests meant
to catch it, without `JPLIB_SEC_FULL`, stopping at the first failure, beside three on the
rework's own rules: 23 of 23 are caught. Each of five checks passing a NaN (H1 to H5), and
the decrement sum's first month, the value roll's last anniversary, the ledger's last month
and the loan roll's first anniversary skipped (H6, H2b, H7, H8), by the NaN test; both death
floors removed (I1, I2), by the floor test; the deduction rate read as S's (M1), by the
basis test; four refusals printing a wrong total, value or due (F1 to F4), by HISTORY; the
roll-forward scaled by the paying count (K3), by ten billion policies on variant 13; an
unknown kind refused in cover alone (K7), by the guard test; 歳満了 terms of six years and
up (N3), by T5; a formatted refusal in `loan_pp` (J1), by the refusal scan; and a
non-finite `i_loan` accepted without the APL or a loan, a carried cohort held to its value
to three cents, and the basis rates held above −1 as before, by the domain test, HISTORY
and T5.

**Carried into the C step and after.**
- *M4, §6.3's C list* as written: `mort_table` an `[sex, age]` array padded 0 to 114, ω an
  int `Data` cell per sex, read where `omega_age()` reads the table now; `lapse_table` a
  `[policy_year]` array, its last year an int cell (`lapse_last_year` is one already);
  `sex`, `dividend_type` and the three flags decoded, the flags to int64; the timings as
  codes, `BEF_NB` 0 to `AFT_DECR` 4, and the kinds, `claims` totalling `DEATH` and `LAPSE`
  left to right; the cohort sums compensated and held to S by `float.hex` (here S's own
  `sum()`, so no test joins the 3.11 step); `annuity_due` and its `_std` form re-keyed to
  `y` (R15); the caches at the longest cover, `t` to 1,299, `u` to 1,177, `d` 0 to 99 and
  `s` 0 to 98, three `[t, s]` cells and two `[d, s]`.
- *What the E step leaves the C step to type.* `apl_entry_count` is an int; `pols_apl` and
  `pols_apl_exit` return floats in every month; `div_period` is a float; `issue_age_min`,
  `issue_age_max` and `future_horizon_mth` are int bounds; `i_loan_max` a float bound. The
  companion is read by `(point_id, s)` through `data.apl_cohort()`, and its count and last
  anniversary through two `Data` Series, each a lookup the C step makes an array.
  `model_point()` still returns S's Series. The formatted refusals sit in `proj_len()`,
  which every report reads first, and `mort_rate_at_age`, at a chain's foot; the refusal
  scan holds every cell a chain recurses through free of formatted text.
- *C4's also* is given (`_whole_life_c4_also`); C4 passes it from the C step on.
- *The history tests' S runs* (the loan and the APL at 4%, the flip at 8%) build their rows
  in the test from S under a Reference of its own. The C step's compiled comparison under
  References of their own will want them as rows of the spec's `derived_refs`, or the
  committed rows under the References the tests set.
- *For Endowment (M5) and FXWholeLife (M7):* the two instants of every balance and a dense
  cohort companion keyed `(point_id, s)`, exhausted cohorts at 0; the searches from
  `anniv_first()` and an anniversary at the valuation date as month 0's event; a draw held
  to at most the elected share of the value, its cap history; the basis a column per
  point; the value recursions as loops in one cell; a count where S returns a `range`; the
  tolerances scaled by the count on the books, and T4 at a count where each check's
  unscaled tolerance fails, on a row whose payers have left among them; the whole-table
  tests on a core of points (`GRIDS`), and the every-state test by default at the edges of
  each event's window on the points whose state is more than a count, on the full grid at
  every anniversary and the months either side; the splice's tests and S's each in a class
  whose fixture releases its points as it closes; a carried cohort's balance held to the
  value its last test ran on; the basis rates held to 0 or more, so that the death
  benefit's floors bind nowhere the model accepts, held by a test with the sum assured put
  to 0; and every floor and cap written with the value first.
- *For M4, from the review:* the issue-age bounds made whole, as int Reference classes,
  or the page says to set them whole, since `int()` in `proj_len()`'s message misprints a
  fractional one; the `KeyError` a cohort cell raises at an `s` below `anniv_first()` on a
  point that holds no companion row, where S returns 0, which no formula asks (C4);
  `C4_CHUNK` lowered, each chunk released from the start, and the compiled shard's memory
  measured, which on Term took the module's 2.3 GB to 4.0 GB.

**Review and rework.** The review (2026-12-01) ran 61 faults; the default run missed 20,
none of which the full grid could catch, S reaching none of their states. It found twenty
defects and gaps, and no committed number wrong. Each is reworked as its *Fix* says, or as
the orchestrator decided (F1, F3, F16, F18 to F20), in one commit on `jp-sec/savings`
after `79a9a39`, rebased onto `ebb1739`. The committed table, the companion and the
fingerprint do not move.

1. *A non-finite `i_loan` was accepted on every point without the APL or a loan.*
   `proj_len()` refuses a non-finite `i_loan` on every point, by name ("i_loan must be a
   finite number, not nan"); its range, 0 to `i_loan_max`, stays on the points that read
   it as a rate, those with the APL or a loan. T5's References gain NaN, ∞ and −∞ on point
   2's twin, which holds neither module, `REFERENCE_READERS` gains `every`, and the
   docstring and `model-sec.md` say every point reads it. The audit of the other
   References `REFERENCE_READERS` lists found none read on a point without its module: the
   loan caps are read by `pol_loan_draw` alone, after its early return on a point without
   a loan; `lapse_beta` and `lapse_dyn_cap` behind `dyn_lapse()`; `div_period` and
   `div_spread` behind the dividend type; `i_loan_max` by the refusal alone.
2. *An APL cohort carried mid-year was not held to the test its being in force records.*
   The mid-year block refuses a cohort in force whose year-opening balance and the
   advance at `d0` together pass `cv_pp(d0 + 1)` by more than a cent, naming the cohort,
   the balance, the advance, their sum and the value; HISTORY's point 14, cohort 5 written
   two cents past is refused, 0.9 of a cent past accepted. The every-state test holds S's
   states to it.
3. *The death benefits' floors bound on accepted inputs.* The orchestrator chose the
   first fix: `Data` refuses `i_cv` and `i_std` below 0 ("must be a finite number, 0 or
   more"), T5 refusing the float below 0 of each and the edges test accepting 0 for both on
   point 10, where it holds the value within the sum assured at every anniversary. The
   floors' docstrings and `model-sec.md` say they bind nowhere the model accepts, and
   why: at a rate of 0 or more the value never passes the sum assured, and each balance is
   held within the value by the loan-excess and continuation tests and, carried in, by the
   history rules, finding 2's among them. No negative-rate variant. Since no accepted input
   reaches them, a test holds the two floors with `sum_assured_at`, which only the death
   benefits read, put to 0 on a model read for it: the loan row at 474 from its draw's
   next anniversary and the APL row at 167 pay no death benefit in any month of a year
   (I1 and I2 now caught).
4. to 8. *No check was held to fail a NaN residual, nor four at the ends of their ranges.*
   The NaN test is parametrized over the six pairs, each residual replaced by NaN at the
   first and at the last index of its own check's range on point 10's twin, each check
   then False where it is True with its own formula. Every floor a residual reads is
   written value first, `max(x, 0.0)`: `pol_val_pp`, `pol_val_base_pp`,
   `pua_sum_assured`, the five in `claims` and the paid-up due in `proj_len()`; and the
   reserve identity's residual takes its floor and its cap, `min(x, SC)`, value first. No
   number moves.
9. *The deduction rate's column was unheld.* The basis test's second vintage takes 1.2%,
   S's three References set to match, and point 1 beside it keeps 0.9%.
10. *The history refusals were held by their openings.* HISTORY asserts each refusal
    whole, its values computed from the edited row.
11. *The scaling by the count on the books was not told from the paying count.* The
    ten-billion test's core takes variant 13 at 421, built from S and scaled by 10¹⁰: a
    paying count of 0 beside cohorts, both count checks closing, the roll-forward's worst
    residual past a tolerance scaled by the paying count.
12. *An unknown kind outside cover was unheld.* The guard test asks
    `claims(t, "MATURITY")` in every month outside cover, which must raise.
13. *The 歳満了 minimum was unheld.* T5 refuses a 7-year term at 43, to 50, on
    ¥10,000,000.
14. *The refusal scan did not reach `loan_pp`.* It calls `loan_pp` cold at the last
    anniversary of the loan point's twin, and `loan_pp` is in `CHAIN_CELLS`.
15. *Two sides were missing from the core-reach list.* `IN_FRAME` names an APL cohort's
    surrender floored at 0 and an exhaustion's settlement paid; the core reaches both.
16. *J6.* The three cuts the finding measured, and the lazy splice S: T2's core from 31
    cases to 16 and T3's from 7 to 3, the nineteen it listed, the reach test holding;
    the domain test's eleven accepted cases to the full grid; the every-state default
    on the four points whose state is more than a count, S's points 4 to 7, without the
    variants; and the splice's S points swept as the cases first need them, twelve by
    default and never variant 11. The scaling test compares with the committed model
    the module holds, not a copy of its own, and S's fixture sweeps only the seven
    points the committed rows continue. The default run, with the tests this rework
    adds, took 247.3 s of CPU (248.4 s wall), the load 2.19 at its start and 1.95 at
    its end.
17. *Prose.* The flip paragraph (*Departures*), the model's docstring and
    `model-sec.md`'s row for point 14 ("late in its premium term"), and `CHAIN_CELLS`'
    comment are corrected.
18. *Memory.* The four cuts the finding lists: the every-state default's 82 states of four
    points, 0.27 GiB where the ceiling's 285 states of sixteen took 1.22; the splice's S
    swept lazily; the committed model's points released once its cold sweep is
    recorded, 1.28 GiB coming back; and S scoped to `TestBesideS`. With those alone the
    run still peaked at 4.52 GiB, the splice's 1.5 GiB held to the end, so the splice's
    tests are a class too, `TestTheSplice`, as uslib's ULSG module holds them, and its
    models are closed before the cold sweep. A class's fixture releases its points as it
    closes its models: pytest holds a fixture's value while its teardown runs, so a
    model closed and collected there is still reachable, and the freeze then keeps it to
    the module's end, as a first attempt showed at 4.12 GiB. The default run peaks at
    2.77 GiB; the fixtures' sizes are under *Measured*.
19. *Months 11 and 178.* T2's full grid restates every point at §6.3's months 11 and 178
    too, 215 splices in all, each passing on the full grid; the review's own restatement
    at 11 agreed, worst 4.8e-16.
20. *The full grid.* The every-state test's `shipped` set is dropped, its states the
    splice's on S's ten points, as M3's full run asserted, and the two other sets are
    restated at every month with `m % 12` in {11, 0, 1}: 2 min 54 s of the full grid's
    17 min 7 s, where every month of three sets took 30 min 15 s of 45 min.

#### Record — M4, done 2026-12-02

Built in two commits on `jp-sec/savings`, after the Phase 1 fingerprint, which M3 froze
before its C step, as J2 and §6.3 ask: the C step (`ebf846a`) and its docs with C6
(`905cfa2`), on `bb8ba48`, Medical's C step. The branch base moved twice during the work,
to `cbbacbe`, M16's record, without a conflict, and to `bb8ba48`, whose shared lists were
merged as the union in registry order, and the gate ran on the rebased tree. One agent
built it, injecting 32 faults: 31 caught, one of them once its test was fixed, and one
taken for equivalent, which the review showed real (*Faults*). Both commits are on
`origin`, landed as built. The review's rework, resumed after the owner's pause, landed in
`4f6af3b`, `dc8c79d` and `b20f865` on `8bafa9a` (*Review and rework*), with the W1 probe
of §4.

| Step | Commits |
|---|---|
| The C step | `ebf846a` |
| Its docs, with C6 | `905cfa2` |
| The review's rework, findings 1 to 6, and J6 | `4f6af3b` |
| The W1 probe | `dc8c79d` |
| The stack test's memory | `b20f865` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as Term's
and IncomeTerm's did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool`
holds a page at stage EC to `python build_sec_cy.py whole_life`. The second commit adds C6
and `index.md`'s line, text that no test but `doccheck.py` reads.

**What exists now.**
- *`WholeLife_JP_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 142 cells, keyed by `idx`: stage E's 139, and `point_id` and the
    decoded `sex_code` and `is_five_year`.
  - 136 compile to `bint`, `long long` or `double`. The six that stay Python are
    `model_point`, the two label accessors, `sex` and `dividend_type`, each `str`, and the
    three reports. The six checks compile, `bint`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `BEF_SPIKE` 3 and `AFT_DECR`
    4; kinds `DEATH` 0 and `LAPSE` 1, and `ALL` 2, the total, which S spelt `claims(t)`.
  - The contract's bounds are int References, compiled `long long`: `issue_age_min` 15,
    `issue_age_max` 80, the new `omega_age_max` 113, and `Data`'s `future_horizon_mth`
    120. `div_period` stays the float M3 made it, compiled `double`, as do the rates and
    `i_loan_max`.
  - `Data` has 42 cells: the five readers, `input_dir`, `model_point_table`, `apl_cohort`,
    `mort_table` and `lapse_table`, and 37 others, which its docstring tables: 28 int64 or
    float64 vectors by point, the opening state, the 払済保険金額's flag
    `has_pua_sum_assured_init` and each point's count and last entry anniversary of APL
    cohorts among them; the cohorts' three columns `[point, s]`, padded with NaN past each
    point's last, as wide as the most a point holds, `apl_cohort_max`, 14 as shipped; the
    mortality table `[sex, age]`, padded from age 0 and as wide as the larger terminal age
    and one, with its first age and each sex's terminal age; and the lapse rates by policy
    year, padded at year 0, with the last year.
  - A compiled `Projection` ItemSpace is 5,730,912 bytes, 8.3 times IncomeTerm's: the three
    caches of 1,298 months by 99 entry anniversaries hold 3.1 MB of it, and their flags, C
    ints, 1.54 MB.
- *Beside the model:*
  - `sample_sec.py`, which runs the three reports and the six checks on every committed
    point, then `model_point`, the labels and `point_id`, the count at `AFT_DECR` in every
    month of the frame and the month after it, `cum_prem_pp` at every anniversary and
    `apl_advances` at every cohort the frame can hold; its recursion limit 10,000, four
    times the export's measured 2,384, rounded up;
  - `spec_sec.py`: `t` 1,299, `(t, timing)` and `(t, kind)` 1,299 × 5, `(t, s)` 1,298 ×
    99, `u` 1,178, `d` 100, `s` 99, `(d, s)` 99 × 99 and `y` 115, each derived in its
    comment from `issue_age_min`, `omega_age_max` and `future_horizon_mth`, and held there
    by a test;
  - `run_sec.py`'s docstring saying the model compiles; `--cython` and `--build` were there
    from M3;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's codes, `Projection[13]`, the block's example, the departures and the tests
    brought to stage EC; the model's package docstring likewise.
- *Tests.* The module collects 543, 530 without the compile tests, where M3 left 500.
  - A representation section, 14 tests, 19 cases, before the fingerprint: the sums' guard
    and its test; `claims(t, ALL)` against its row's own two kinds, left to right and
    compensated, by `float.hex`, in every month of the frame and the month after, none, one
    and two kinds paid each counted, and against S's `claims(t)` on the twins without the
    APL; the cohorts' three sums and the claims built of them against `_neumaier` of their
    own terms on the committed APL rows, a plain sum shown parting, and against S's `sum`
    on the twins of the two APL points behind the guard; every decode on every value, each
    fraction above .5; the NaN padding and each padded array's one reader, at both ends, on
    an extract labelled otherwise; the vectors' dtypes against the docstring's table; the
    docstring table's shapes and sources and the *Codes* table's values; every
    parameterless cell a Python number; the spec's sizes and the sample's limit against
    their comments; the runner's rebuild; what the vectors cannot hold and a code no cell
    takes; the zero divisor and the overflow, each against S's own error. The all-total and
    the sums take the core by default and the rest with the full grid (`GRIDS`).
  - A compiled section, 12 tests marked `cython`, 13 cases, after the fingerprint: C4 on the
    splice grid in chunks of 8, at the contract's extremes a row at a time, where the cap
    binds, on the history tests' rows under their own References and the committed points
    at 8%, on float keys and on assumption tables past the contract, every comparison of
    more than one row in chunks (`_chunked_mismatches`) and each passing
    `_whole_life_c4_also`; each 2-D cache unpickled through a temporary of its own shape,
    read from the generated C; the checks on two inputs that make a residual NaN; the
    refusals message for message, the compiled-only `IndexError`s and the `idx` edges; each
    chain head cold on a thread of 1 MiB and on the main thread, the bracket from 128 to
    2,048 KiB recorded; a Reference set late; the runner compiled, and its refusal of a
    directory with no build. With C3, C4 and the release of
    `test_compiled_conventions_jp.py`, the `whole_life` shard runs 16.
  - With no compiler: the also's codes, derived in modelx row by row, in the splice's
    class, in place of stage E's also test; each kind of the frame's refusals naming its
    point's label on an extract; each input read out of order. T5 gains the terminal age's
    four cases, an int-written refused case for each Reference a refusal prints, five in
    `REFERENCES` and `i_loan_max`'s, and `NOT_HELD`'s four; the bounds' refusals, the
    issue ages', the terminal age's and the horizon's, are held by their whole message.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_whole_life_twin_args`, S's `claims(t, None)` to
    `ALL` and `annuity_due(y, n)` to `(y,)`, the spec's `twin_arg_map`;
    `_WHOLE_LIFE_CODED`'s claims gain `ALL`; `_whole_life_c4_also` asks `cum_prem_pp` at
    every anniversary and `apl_advances` at every cohort the frame can hold; and the spec's
    comment the stage-EC paragraph and the caches. No shared helper changed;
  - `jp_registry.py`: WholeLife at `EC`, `param` `idx`, its two labels under `"reporting"`;
  - `test_model_conventions_jp.py`: on Python 3.11 alone T1's floor of 1e-9 on WholeLife's
    three residuals that round about zero (*Departures*), its comment, and a test that
    holds the floor to where `sum` adds left to right;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins WholeLife's two guarded
    tests, 1 and 2;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee,
    whole_life, medical]`, and the `test` job's 3.11 step runs WholeLife's two guarded
    tests by node id;
  - `conftest.py`'s docstring: the fourth product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC`, `Medical_JP_SEC` and `WholeLife_JP_SEC` do
    after it";
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model (`70b7665`) and this one were swept by C4's
  expectation, the full sweep and the also, every code of each cell among them, on the
  committed points and on the full splice grid, 292 rows, and every value compared bit
  for bit, on the final tree: 1,157,419 on the committed points and 13,517,760 on the
  grid, 14,675,179 in all. One cell differs, by design: `pua_sum_assured_init()` on the
  276 rows whose column is blank, NaN at E and 0.0 now, beside the new flag
  `has_pua_sum_assured_init`, which `pua_held()` reads (R8), since a compiled double read
  as NaN is no number to branch on; no formula reads the blank's value. The only keys
  either side lacks are the three new cells', on each row. The fingerprint is
  reproduced; T1, T2 and T3 hold as at E.
- *The caches* are the plan's, derived in `spec_sec.py`'s comment from `issue_age_min`,
  `omega_age_max` and `future_horizon_mth` and held by the derivation test, which reads the
  three References from the model's own files and holds every size, the inner widths among
  them: `t` 1,299, `u` 1,178, `d` 100, `s` 99, `y` 115, three `[t, s]` cells and two `[d,
  s]`. The `[t, s]` cells take the outer size 1,298, one month fewer than `t`'s, which is
  as far as the frame's month after reads them: Cython's unpickle code pools its C-array
  temporaries by outer size, so at 1,299 they would share the codes' temporary, gcc
  refusing the build and MSVC only warning, and a test reads the generated C to hold each
  2-D cache to a temporary of its own shape. The sample reaches `y` whole, through the
  female twins, and no other size, so a `y` one too small builds the shipped model, which
  the derivation test alone sees (*Faults*), as M16's `j` did.
- *The cohort sums are compensated* and held to S by `float.hex`: the cohorts carried into
  a month, those exposed to its decrements and those that exhaust at its start, and inside
  `claims` the cohorts' deaths, surrenders and settlements, each a Neumaier loop over S's
  cohorts in S's order. A plain sum parts from S's on the committed APL rows, so the bit
  test can fail. The claims total is `0.0 + DEATH + LAPSE` left to right, `sum`'s float on
  any Python for two terms.
  - On Python 3.11 S's `sum` adds left to right, and T1 parts at atol 0 on the twins of S's
    APL points, 5 and 6: three residuals that rebuild the decrements, the count and the cash
    flow statement out of the cohort sums, each a rounding about zero, by at most 1.1e-16,
    1.1e-16 and 9.1e-13. No other cell moves at 1e-9. So `TWIN_FLOORS["WholeLife_JP_SEC"]`
    floors the three at 1e-9 under `if not SUM_COMPENSATES`, held by a test. At E both
    models summed with `sum`.
  - Where S's own `sum()` is the reference on every Python, the claims total of two kinds,
    no test joins the 3.11 step: the all-total test holds it to S's `claims(t)` by
    `float.hex` behind no guard. Two tests join the step, by node id, pinned in the
    conventions: the guard's own, 1 assertion before the guard, and the cohort sums', 2,
    which holds the sums to `_neumaier` of their own terms before the guard and to S's
    `sum` after it.
- *The issue-age bounds are whole*, int References, compiled `long long`, and so is the new
  `omega_age_max`: the Projection docstring's *The contract's bounds* and the page's *What
  it refuses* say to set each as a whole number, since a float set on one is truncated as
  it is set, compiled, and `proj_len()`'s message prints each as the int the compiled model
  holds. T5's cases at 31.0, 79.0 and 112.0 are refused in both engines with one message,
  held whole: `_refused`'s substring test passed "112.0" where "112" was meant (*Faults*).
- *A terminal age past the contract is refused, so EC refuses mortality tables E
  projected.* Cover runs to the mortality table's terminal age for the point's sex, so the
  table bounds the frame, and the caches are sized from `omega_age_max`, 113, the shipped
  female terminal age. `proj_len()` refuses a point whose sex's terminal age passes it,
  naming the point, the age and the bound, in both engines (`TERMINAL_AGES`). This narrows
  the model's domain at the C step: on a table whose terminal age for a sex passes 113,
  which `Data` reads, the E model projected each point of that sex to it, and EC refuses
  each (the review's point 2, points 4, 18 and 19 on a female table to 115). It is not
  new: Medical's E step bounded its table the same way (`92f79ea`), and here the C step
  narrows the domain to the contract's bound, no cache being able to follow an input table.
  §4 and §6.3 now say so (§4, *Decided at the reviews of M10, M4 and Term's pool*).
- *C4's also asks no cohort the frame cannot hold* (the decided item). A cohort cell asked
  below `anniv_first()` on a point with no companion row reads the companion, which holds
  none, where S returns 0: at E pandas raised `KeyError`, here the reader refuses it by
  name. No formula asks one. Of the two ways offered, the also avoids it and no cell
  changed: `_whole_life_c4_also` asks `apl_advances(s)` only at the entry
  anniversaries some month of the frame sums over, none on a point that can hold no
  cohort, and the codes test holds it to exactly those, each computed in modelx, row by
  row.
- *Memory.* `C4_CHUNK` is 8, and every compiled comparison of more than one row goes
  through `_chunked_mismatches`, which removes and collects each chunk before the next; the
  extremes' rows go a row at a time, each holding a value for every month and each of up
  to 98 cohorts. Before the chunking the default shard peaked at 4,312 MiB, the extremes
  compared whole, its process tree at 4,624 MiB; after it, 2,281 MiB and 2,636 MiB by
  default, 2,291 MiB and 2,658 MiB on the full grid, the largest process the conventions'
  C4 on the committed points. The tree's peak counts the pytest process and its child
  together, as each holds a chunk at once, against the runner's 7 GB.
- *The history tests' S runs stay the tests' own.* The compiled test builds the K14 rows,
  the loan point at 500 and the suppressed APL point at 167 read from S at 4%, and the flip
  rows, variant 11 at 42 and 36, as their tests build them, and compares each set under the
  References its test sets, and the committed points at the 約款's 8%. The committed table
  is unchanged, so the fingerprint is not refrozen.
- *The NaN-residual tests hold at EC.* The modelx tests in §4's form, each check's residual
  NaN at the first and the last index of its own range on every committed point, pass at
  EC as at E. Compiled, the two inputs the model accepts that make a residual NaN, a NaN
  maintenance expense and counts past the largest float, fail `check_net_cf`, the second
  `check_pols_roll_fwd` and `check_decrement_sum` too, each compiled verdict modelx's, C4
  comparing every residual; the other three checks hold per-policy values, which no
  accepted input makes NaN.
- *J6.* The default run, `-m "not cython"`, 273 passed and 257 skipped in 4 min 25 s
  (265.5 s wall, 262.6 s of CPU), the load 2.62 at its start and 2.81 at its end, its peak
  2,821 MiB: within five minutes. M3's own module on the E model, run here the same morning
  at a load of 1.7 to 3.1, took 279 s, where it took 247 s at M3: the shared machine's
  speed moved by a tenth between runs. A first measure at the C step, 325 s, found the
  representation tests releasing the committed model's points, which the fingerprint test
  then recomputed, 25 s of it; they no longer release them, and the all-total and the sums
  take the core by default and the rest with the full grid.
- *Three Python objects in C locals,* which the first build's C3 found: `v = int(...)` in
  `pua_year` and `pol_loan_year`, `int()` of a C integer being a Python int, and
  `loan = a > 0 and b > 0` in `proj_len`, which Cython types as a Python bool. Each element
  is now held as read and converted on return, and the condition is written where it is
  tested.
- *A cohort's accessor at `s = −1` is a compiled-only refusal.* The `s` cache refuses a
  negative index before the formula runs, so compiled it raises `IndexError` where modelx
  refuses the cohort by name; the compiled refusal test holds it among the compiled-only
  calls, and `pols_apl_init`'s docstring says so.
- *The coordinator's lessons from IncomeTerm's and Medical's reviews*, each held where
  WholeLife has the case:
  1. §4's *Settled by IncomeTerm's C step*: the derivation test holds every size and
     width; each Reference a refusal prints has an int-written refused case, `i_loan` at
     −1, `loan_cap_pay` and `loan_cap_paidup` at 2, `div_period` at 0, `div_spread` at 2
     and `i_loan_max` at 0, each refused in the words `float()` prints, and each bound a
     whole-float case, `issue_age_min` 31.0, `issue_age_max` 79.0, `omega_age_max` 112.0
     and the horizon's 12.0 and −1.0; C6 with every engine's run starting below a load of 2;
     the stack bisected for every head. Not applying: `lapse_beta` and `lapse_dyn_cap` are
     refused only where not finite, which no int is; and the C step chooses no domain, the
     E step's being the 約款's loan ceiling, a share's range and a whole number of years,
     each stated with its reason in `proj_len()`'s docstring.
  2. The deepest chain lies on the longest frame `proj_len()` admits, the female point
     issued at 15, 120 months on, which no committed point reaches: the stack test and the
     cold-depth test ran there, on two premium shapes, the cover being the table's and so
     the same on every shape. But the rows this record called 終身払 kept S point 5's
     15-year term, and the deepest chain is a cohort's, the first cohort living to the end
     of a true 終身払 row (the review's finding 1): the rework runs it (*Review and
     rework*, item 1).
  3. The frame's refusals naming their point: a test raises each kind on an extract whose
     labels are neither positions plus one nor in order, and holds each message to the
     row's own label; a refusal printing `idx + 1` fails it, where the compiled refusal
     test, both engines printing the same, passes it (*Faults*).
  4. A scan by row order: `Data` accepts the cohorts, the mortality table and the lapse
     table in any order, and a test reads each reversed, every array the same; the model
     point table's order is the extract test's.
  5. A total in S's order: it applies, where this record first said it did not (the
     review's finding 3). A compensated sum of terms of 0 or more is not free of their
     order: 1, 2⁻⁵³, 2⁻¹⁰⁶ and 2⁻¹⁰⁶ sum to 1 forward and to 1 + 2⁻⁵² in reverse, as
     Python's `sum` gives them, and a companion counting so at s = 1 to 4, which `Data`
     and `proj_len()` accept, shows it in `pols_apl_carried(0)`. The builder's search, on
     every committed APL row, in 20,000 rescalings of the suppressed point's cohorts and in
     260,000 random sets of 3 to 98 terms across up to forty orders of magnitude, found no
     such set: the order shows only on terms about 2⁻⁵³ and 2⁻¹⁰⁶ of each other. The
     reversed loop is a real fault, which the sums test catches on that companion, the
     cell held to `_neumaier` in S's order as Medical's `TOTAL_ORDER` holds its total
     (*Review and rework*, item 3). The claims total's two terms commute.
  6. `C4_CHUNK`: counted against the runner as the process tree's peak (above).
- *The block's example on the page* looped over the `point_id`s, one off at EC, where
  `Projection` takes positions; it loops over the rows now, and the page says why (the
  coordinator's note), every other code line on the page checked. The same snippet
  stands on IncomeTerm's page, found at M10, and on uklib's `income_protection` and
  `whole_of_life` pages, whose `Projection` takes `idx` too.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, beside other agents' runs, the 1-minute load 1.4 to 3.4:
- A build takes 115 s with gcc, its peak 753 MiB (load 1.52 at its start).
- *C6*: `python tools/bench_sec_cy.py jplib/whole_life` on one build of the committed model,
  run until three of its runs had every engine's run start at a 1-minute load below 2, as
  the tool's own line reports it: 1.00 to 1.51, 1.00 to 1.22 and 1.00 to 1.29; two earlier
  runs, whose engines started at up to 3.24 and 2.89 beside other agents' work, set aside.
  Each figure the median of the three, the range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,003 | 1.43 ms (1.43–1.48) | 2.25 ms (2.23–2.26) | 87 MB |
  | export | 621 | 20.2 ms (19.4–20.4) | 19.8 ms (19.5–19.8) | 87 MB |
  | modelx | 138 | 662 ms (657–679) | 696 ms (682–700) | 224–226 MB |

  - On `net_cf` the compiled model runs 13.8 times its export (13.6 to 14.1) and 458 times
    modelx (447 to 476); on `result_cf`, whose DataFrame takes a third of the compiled
    time, 8.8 and 312 (301 to 312). Compiled, a point costs 8.4 times one of IncomeTerm's on
    `net_cf` and 3.1 on `result_cf`: the committed frames average 735 months, IncomeTerm's
    196, and each point's 5.7 MB ItemSpace is allocated, cleared and freed in turn.
  - The compiled peak grows by less than 0.1 MB over 6,003 points; modelx's by 136 to 139
    MB over 138. `Data` takes 0.05 to 0.07 s, the frames 1.6 to 1.9 s compiled, each
    `proj_len()` checking its point's history; every run sums `net_cf` to
    −36,637,709.205 a copy.
- *Stack*, as measured at the rework on a build of `8bafa9a`'s tree with the rework's
  changes (the first measure, on rows called 終身払 that kept a 15-year term, is replaced; the
  review's finding 1). Each head cold on a row of its own, by bisection in steps of 8 KiB:
  on the 終身払 rows and the 歳満了 rows, issued now and 120 months on, `net_cf`, the paying
  cohort, the count before new business and the cumulative exits each on 240 KiB and not on
  232, the cohort whose chain runs longest on 144 on the 終身払 rows, s = 54 from policy
  month 648, and on 160 on the 歳満了 rows, s = 40 from 480, their chains starting late; on
  the row whose first cohort lives to the end, the cohort's head, `pols_apl_in(1295, 0)`,
  1,175 cells, on 280 and not 272, `net_cf` on 272, the count before new business on 264,
  the paying cohort and the exits on 240; every head in one child, `Data` read by the
  first, on 272. The review's figures, each. 1 MiB is 3.66 times the deepest need, K15's
  twice met, so nothing is blocked by policy year; at uklib's CI factors of 1.6 to 3.2 the
  deepest would need 450 to 900 KiB, which a dispatched run is to show (*Carried*).
  Compiled, every deepest call needs a recursion limit of 126; the export needs 2,384 for a
  cold `net_cf` at the end of a frame paying to 80, 2,382 paying for life, and 2,374 for
  the first cohort's head, and the sample's calls, in ascending `t`, 128, which
  `sample_sec.py`'s comment now says, where it called the deepest point 終身払.
- *Times and peaks*, each `wait4`'s peak of the largest process, and the process tree's,
  sampled, in MiB, which this record first printed as GB:
  - the `whole_life` shard, 16 tests, by default 11 min 35 s (695 s), its peak 2,281 MiB,
    its tree's 2,636 MiB, the build and C3 128 s of it; under `JPLIB_SEC_FULL=1` 17 min 40 s
    (1,060 s), its peak 2,291 MiB, its tree's 2,658 MiB, the splice grid's C4 487 s of it;
  - the `toolchain` shard, 1 test, 53 s by default and 47 s on the full grid, its peak
    368 MiB;
  - the module without the compile tests, by default, 273 passed and 257 skipped, in 4 min
    25 s (265.5 s; 262.6 s of CPU), its peak 2,821 MiB, within J6's five minutes;
  - on the full grid, under `JPLIB_SEC_FULL=1`, 530 passed, in 15 min 50 s (950 s), its peak
    4,683 MiB, under 5 GiB;
  - jplib's suite without the SEC modules, 1,346 passed and 13 skipped, in 10 min 54 s
    (654 s), its peak 2,858 MiB;
  - `doccheck.py`, 565 pages and 0 warnings or errors, in 3 min 42 s, its peak 1,502 MiB.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py`'s WholeLife cases
  and its sums' tests, 84 passed and 3 skipped, T1 with the floors; the two guarded tests:
  the guard's passes, and the sums' core case skips at the guard, naming 3.11, its full
  case skipped as everywhere `JPLIB_SEC_FULL` is unset.

**Gate.** Every item of the brief's, on `905cfa2`:
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=whole_life python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 16 passed, and with `JPLIB_SEC_FULL=1`, 16 passed;
  the same with `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC` and `Medical_JP_SEC`: each "the generated files
  are current" and "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and jplib's harnesses agree outside the product specs,
  149 statements compared, 77 and 40 set aside; uklib's too.
- `doccheck.py` 0, on the second commit's tree; `gen_scaffolding.py
  lifelib/libraries/jplib --dry-run` 0 files after the two pages it regenerated;
  `md_lint.py` over jplib 0.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories, under policy ids of the `WL-JP-` form.

**Faults.** Each fault was injected into a scratch copy of the tree, one at a time,
by a script of the builder's, and each run was held to the test meant to catch it. 32 were
injected, six of them on a build of their own; 31 were caught, one at first missed and
caught once its test was fixed, and one is equivalent.
- *A dict cache:* `cum_prem_pp` left out of the sample. C3, the typing guard, on a build.
- *A Python object in a cell's C locals:* `v = int(data.pua_year()[idx])`, as the first
  build had it. C3, on a build.
- *A refusal's message differing between engines:* `pua_sum_assured`'s divisor unguarded.
  The compiled refusal test: compiled "float division", modelx "float division by zero",
  on a build.
- *A power past the largest float unguarded:* `inflation_factor` without M22's raise. The
  compiled refusal test, on a build.
- *A cache one too small the sample does not reach,* `s` 98 with its derivation left alone:
  C4 at the contract's extremes, compiled `IndexError` at the cohort entering at 98, on a
  build; and the derivation test without one.
- *A cache one too small the sample reaches,* `y` 114: the build raises it to 115, mx2cy
  raising a spec's size to the largest argument the sample passes, the female twins' 114,
  and C4 at the extremes passes; the spec's derivation test fails it.
- *A cache one too small, its derivation left alone,* `u` 1,177: the derivation test.
- *A sum's compensation dropped:* `pols_apl_carried` adding its cohorts plainly. The sums
  test, before its guard, on the core's APL row.
- *A total of the wrong kinds:* `claims(t, ALL)` adding `DEATH` twice. The all-total test.
- *A decode by rounding:* `Data`'s issue age rounded. The decode test.
- *An array read unchecked on one side:* `pols_apl_init` without `s < 0`, which numpy reads
  as the last column. The padding test.
- *A vector of another dtype,* `low_cv` as float64. The dtype test.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *The sample's limit off its comment,* 9,000. The sample's test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`.
- *A check that passes NaN,* `check_net_cf` written `not abs(r) > tol`. The NaN-residual
  test, at both ends of its range.
- *The also dropped from a C4 call,* the NaN test's comparison. The conventions' static
  test.
- *A code the also leaves out,* `ALL` dropped from `_WHOLE_LIFE_CODED`, and *a cohort too
  many*, `apl_advances` asked to one past the frame's: the codes test, each.
- *The guard inverted.* The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* and *an assertion moved past the
  guard*: the conventions' 3.11 test, each.
- *WholeLife's shard missing from `cython_jp`.* The conventions' shard test.
- *WholeLife's 3.11 floors taken on every Python.* The floors' scope test.
- *The terminal age's bound dropped.* The terminal-age test.
- *A refusal naming `idx + 1` for `point_id()`,* the issue age's. The label test on the
  extract; the compiled refusal test, both engines printing the same, would pass it.
- *A scan by row order,* the mortality table's first age its first row's. The order test,
  the table reversed.
- *A float Reference printed as set,* `loan_cap_pay`. T5's case written as an int,
  "not 2" where "not 2.0" is meant.
- *A bound printed as set,* `omega_age_max`, and *another*, `issue_age_max`: missed at first
  by the float-written cases, which held the message by substring, "112" being in "112.0";
  each is held whole since (`_refused_exactly`), and both are caught.
- *A sum's order,* `pols_apl_carried` over its cohorts from the last: taken here for
  equivalent, every row reached giving the same sum in either order; the review showed it
  real (F4, its finding 3), which the sums test now catches (lesson 5; *Review and
  rework*, item 3).

**Carried into later products.**
- *A dispatched `cython_jp` run shows the stack's bracket before M12 and M14* (§7,
  *Paused*), as Medical's record carries it. WholeLife's deepest chain, the first APL cohort
  of a 終身払 point living to the month before the terminal one, needs 280 KiB here
  with gcc: 1 MiB is 3.66 times it, K15's twice met, but uklib's CI factors of 1.6
  to 3.2 would take it to 450 to 900 KiB. The stack test names its bracket in its warning on
  each leg, Ubuntu's and Windows', and a dispatched run should show it before Cancer's and
  LTC's C steps settle their chains.
- *`and` and `int()` make Python objects of C locals.* Under `infer_types=True`,
  `loan = a > 0 and b > 0` is a Python bool and `v = int(element)` a Python int; hold an
  element as read and convert on return, and test a condition where it is written. C3's
  check of the C locals finds both, on a build.
- *A 2-D cache whose width differs from the codes' takes an outer size of its own,* here
  1,298 beside `t`'s 1,299, since Cython's unpickle code pools temporaries by outer size;
  the generated-C test holds it on every compiler.
- *A wide 2-D cache makes the ItemSpace large,* 5.7 MB here: chunk every comparison of
  more than one row, the longest rows one at a time, and count the pytest process and its
  child together.
- *A negative key into a cache of its own raises `IndexError` before the formula's
  refusal,* which the compiled refusal test then holds among the compiled-only calls.
- *An also asks a companion's cell only where the frame holds the companion's key,* as
  `apl_advances` here.
- *A frame that runs to a table's terminal age needs that age bounded by a Reference,*
  as Medical's E step bounded its table: `omega_age_max` here, set at the C step, for the
  caches to be sized from the contract, which refuses tables the E model projected. The
  bound belongs at each E step framed to a table's terminal age, as §4 now says.
- *A refusal whose message ends in a bound's number is held by its whole message;* a
  substring test passes the float printed as set.
- *J6 counts the order of the module's tests:* a test that releases a shared model's points
  makes a later test recompute them.

**Review and rework.** The review, at `905cfa2`, re-ran the gate and moved no number:
9,804,117 values of the E and EC models identical under six settings of its own but
`pua_sum_assured_init()`'s blank, which is sound; the compiled model modelx's on four of
them, 102 rows; the splice identity at EC on eleven rows of its own. Of the nine points put
to it: the one cell is sound; the terminal-age refusal belongs, but narrows E's domain at the
C step (above); the caches and gcc's refusal of the cohorts at 1,299 are confirmed, with the
generated-C test; memory has room on a 7 GB runner, both processes counted; the 3.11 floors
stand; `s = −1` is reached by nothing accepted; J6 held with half a minute to spare (268 s).
It found six findings, none in the numbers, and injected 23 faults: 18 caught, 4 missed (F2,
F3, F4, F23) and 1 equivalent (F25). The owner paused the work before the rework landed;
resumed, the rework answers each item as decided, in `4f6af3b` (findings 1 to 6, and
J6), `dc8c79d` (the W1 probe) and `b20f865` (the stack test's memory), on `8bafa9a`,
landed as built, by fast-forward, and no number moved: the fingerprint is reproduced, and
T1, T2, T3 and C4 hold as before.

1. *The stack* (finding 1). `_longest_rows`'s 終身払 pair is 終身払, `prem_term` 0, where it
   kept S point 5's 15-year term, and beside the two shapes stands a fifth row, the 終身払 row
   issued 120 months on changed by `FIRST_COHORT_TO_THE_END`: the ordinary form, its
   `low_cv_rate` 1 as `Data` holds the ordinary form, no acquisition deduction, a premium of
   ¥1,000 and a default rate of 0.5, the review's row but its References. Its first cohort,
   s = 0, entering at issue, lives to the month before the terminal one at the shipped
   `i_loan` and with the clawback on as with the review's `i_loan` 0 and the clawback off,
   the clawback reading the value itself on the ordinary form and the advances staying far
   inside the value, so it runs in the one child the stack test runs, no References set.
   The cold-depth test asserts that row's cohort head, `(0, 120, 1295)`, 1,175 cells, and the
   stack test that the deepest cohort chain it runs is 1,175 and every other head's 1,176.
   `_cohort_head` takes the cohort whose chain runs longest, as it did, trying the cohorts
   longest first, and the docstrings and this record say so, where they said the
   latest-entering one (the review's prose item); it reads one cohort's counts, not 98. The
   chains' text test reads the paying cohort at the cohort's entry month first, as the
   cold-depth test does, so that its cohort head's deepest path is the cohort's own: on a
   true 終身払 row the cohort that lives longest enters at 54, and the paying cohort's chain
   to its entry, 648 months, ran deeper than its own 527. Measured on a build of the
   reworked tree, by bisection: the first cohort's head needs 280 KiB, `net_cf` there 272
   and the count before new business 264, every other head 240 or less, so 1 MiB is 3.66
   times the deepest need and nothing is blocked by policy year (*Measured*); the dispatched
   run before M12 and M14 is carried (*Carried*). The page's *Stack, not recursion limit*
   says so, and `sample_sec.py`'s comment names the deepest `net_cf` in the export, 2,384,
   on the point paying to 80, where it said 終身払, which needs 2,382; its limit stands.
   The cold-depth and text tests run the five rows with the full grid alone (*J6*).
2. *Two sums held on no row* (finding 2). `EXHAUSTING`: point 14's eight cohorts carried with
   a balance, s = 5 to 12, at the review's counts and a year-opening balance of
   ¥1,658,251.63, each exhausting at `t = 1` with a settlement, every check True, read on a
   copy of the companion (`_sums_companions`) by both runs of the sums test. At the review's
   ¥1,658,251.70 the exits part from a plain sum here and the settlements do not, so the
   balance is seven sen lower, where both part and `claims(1, LAPSE)` with the settlements
   (the review's `pols_apl_exit(1)` is reproduced, `0x1.60396ac847fe7p-5` against the plain
   `…fe8p-5`). The plain sum's parting is asserted sum by sum, the claims' three each alone
   added left to right (`CLAIMS_SUMS`); the exits and the settlements part on the companion
   alone. F2 and F3 fail it.
3. *The cohort sums' order* (finding 3). `COHORT_ORDER`: point 15's companion counting 1,
   2⁻⁵³, 2⁻¹⁰⁶ and 2⁻¹⁰⁶ at s = 1 to 4, the rest 0, `pols_apl_carried(0)` held to `_neumaier`
   in S's order, `0x1.0p+0`, the reversed sum asserted apart, `0x1.0000000000001p+0`, as
   Medical's `TOTAL_ORDER` holds its total. F4 fails it. Lesson 5 and the fault are
   corrected above. `HELD_BEFORE_THE_GUARD` pins the sums test's 4 assertions before the
   guard, where it pinned 2.
4. *M22's finite-base half* (finding 4). `NAN_INPUTS` gains a NaN and an infinite expense
   inflation, each failing `check_net_cf` alone on the suppressed APL point at 167, in
   modelx and compiled, C4 comparing every value; and the overflow test +inf
   (`INFINITE_BASES`), S and SEC each returning the infinity, `check_net_cf` False. F23 fails
   the overflow test's +inf case by default.
5. *The terminal-age refusal* (finding 5). Kept; *Departures* says it narrows the domain E
   projected, as Medical's E step bounded its table, and §4 says so.
6. *Prose* (finding 6). The page's *Stack, not recursion limit* and this record's *Measured*
   at the figures above; the flags, C ints, 1.54 MB, on the page and here; both commits
   pushed; the peaks in MiB, `wait4`'s unit, where this record printed GB; lesson 5 as in
   item 3; the stack rows' "終身払" as what they were.
7. *The W1 probe* (§4, *Decided at the reviews of M10, M4 and Term's pool*, item 1). Every
   Reference WholeLife's points read, `Data`'s horizon among them, at NaN, +inf and −inf, on a
   model read for the setting, every committed point projected and its reports and checks
   read (a probe of the builder's, adapted from the Term review's): each point refused,
   raising, failing a check, or every check True with every report the shipped model's, bit
   for bit, or not; 63 settings. Before the rework, the thirteen References every point
   reads, then the eight some points read, on how many of the 23 points; what breaks the
   rule in bold:

   | Reference | NaN | +inf | −inf |
   |---|---|---|---|
   | `issue_age_min` | **bounds nothing, 23** | **`OverflowError` from the message's `int()`, 23** | **bounds nothing, 23** |
   | `issue_age_max` | **bounds nothing, 23** | **bounds nothing, 23** | **`OverflowError` from the message's `int()`, 23** |
   | `omega_age_max` | **bounds nothing, 23** | **bounds nothing, 23** | **`OverflowError` from the message's `int()`, 23** |
   | `i_loan` | refused by name, 23 | refused by name, 23 | refused by name, 23 |
   | `expense_acq` | `check_net_cf` False, 23 | `check_net_cf` False, 23 | `check_net_cf` False, 23 |
   | `expense_maint` | `check_net_cf` False, 23 | `check_net_cf` False, 23 | `check_net_cf` False, 23 |
   | `expense_claim` | `check_net_cf` False, 23 | `check_net_cf` False, 23 | `check_net_cf` False, 23 |
   | `inflation_rate` | `check_net_cf` False, 22; no number changes, 1 (22) | `check_net_cf` False, 22; no number changes, 1 (22) | `check_net_cf` False, 22; no number changes, 1 (22) |
   | `comm_init_rate` | `check_net_cf` False, 23 | `check_net_cf` False, 23 | `check_net_cf` False, 23 |
   | `comm_renewal_rate` | `check_net_cf` False, 17; no number changes, 6 (12, 16, 17, 18, 19, 22) | `check_net_cf` False, 17; no number changes, 6 (12, 16, 17, 18, 19, 22) | `check_net_cf` False, 17; no number changes, 6 (12, 16, 17, 18, 19, 22) |
   | `roll_fwd_tol` | 2 checks False, 23 | **every check True, 23** | 2 checks False, 23 |
   | `val_tol` | 4 checks False, 23 | **every check True, 23** | 4 checks False, 23 |
   | `Data.future_horizon_mth` | **`ValueError` from the message's `int()`, 23** | **`OverflowError` from the message's `int()`, 23** | **`OverflowError` from the message's `int()`, 23** |
   | `i_loan_max` | no number changes, 14; refused by name, 9 | no number changes, 23 | no number changes, 14; refused by name, 9 |
   | `lapse_beta` | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 |
   | `lapse_dyn_cap` | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 |
   | `apl_clawback` | no number changes, 23 | no number changes, 23 | no number changes, 23 |
   | `loan_cap_pay` | no number changes, 20; refused by name, 3 | no number changes, 20; refused by name, 3 | no number changes, 20; refused by name, 3 |
   | `loan_cap_paidup` | no number changes, 20; refused by name, 3 | no number changes, 20; refused by name, 3 | no number changes, 20; refused by name, 3 |
   | `div_spread` | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 |
   | `div_period` | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 | no number changes, 21; refused by name, 2 |

   Against the rule: the three bounds, which only refusals read, bounding nothing at NaN and
   at one infinity and raising `OverflowError` from the message's `int()` at the other; the
   two tolerances at +inf, every check True on every point whatever it compares; and `Data`'s
   horizon, whose refusal could not be formed at any of the three, the message's `int()`
   raising. Every other Reference every point reads was refused by name on every point
   (`i_loan`) or failed `check_net_cf` on each point it reached: the three expenses and the
   initial commission on all 23 committed points, the renewal commission on all but the six
   past their premiums, 12, 16, 17, 18, 19 and 22, and the inflation on all but 22, whose
   frame is one month, before the valuation date's first anniversary; on those points no
   number changes. The References some points read are refused on the points that read them
   and read by no other, but two noted below.

   The model: `proj_len()` refuses, first, on every point, the three bounds and the two
   tolerances not finite, each by name, `if not x - x == 0.0`, the message `point_id …:
   {ref} must be a finite number, not {float(x)}`; the three checks over the anniversaries
   read `proj_len()` first, as the three over the months did through their range, so that no
   check answers under a tolerance the frame refuses; `Data` refuses the horizon not finite.
   After it, each of the eighteen is refused by name on all 23 points (the probe again), and
   no number moves on a point the frame accepts. The tests: `NONFINITE_DOMAINS`, the
   fifteen, each on the extract labelled otherwise than by position, each message whole and
   each check refused under a tolerance, by default one value of each (`NONFINITE_CORE`: the
   bounds at NaN, +inf and −inf, one each, at which each breaks, the tolerances at +inf) and
   every value on the full grid; the horizon's test takes the three; the compiled refusal
   test takes the tolerances' six, by a report and a check over the anniversaries on every
   point, and `UNHELD` the twelve int values, which the compiled model raises on as each is
   set, `ValueError` at NaN and `OverflowError` at an infinity; and
   `test_a_value_no_point_refuses_fails_a_check_or_changes_no_number` holds the eighteen
   values no point refuses, one model read each, `check_net_cf` False on each point or every
   check True and every report the shipped model's, NaN for NaN, on the points named, the
   six References at NaN by default and both infinities on the full grid.

   Noted, outside the rule, which covers the References every point reads: `apl_clawback`,
   a switch the APL points read, takes NaN and either infinity as on, its shipped value, as
   `WholeLife_JP_S` reads it, with no number changing; and `i_loan_max` at +inf, a ceiling,
   bounds nothing on the nine points that read it, no number changing at the shipped rate.
   The coordinator left both as they are, the rule being decided for the References every
   point reads.

*The rework's faults*, each into a scratch copy of the tree, one at a time, by a script of
the builder's, each held to the test named, by default unless stated; 14, every one caught:
- the review's four missed: F2, the settlements' compensation dropped, and F3, the exits',
  each by the sums test on the exhausting companion; F4, `pols_apl_carried` over its
  cohorts from the last, by the sums test's order companion; F23, M22's finite-base test
  dropped, by the overflow test's +inf case, which raises `TypeError` where it returned the
  infinity;
- each new refusal dropped, by its `NONFINITE_CORE` case: `issue_age_min` at NaN,
  `issue_age_max` at +inf, `omega_age_max` at −inf, `roll_fwd_tol` at +inf and `val_tol` at
  +inf; and `Data`'s horizon not finite, by the horizon's test;
- `check_pol_val_roll_fwd` not reading `proj_len()` first, by `val_tol` at +inf's case, the
  check then answering True under a tolerance the frame refuses;
- `min(1e12, expense_acq)`, a cap that reads an accepted NaN as the cap, by the held test at
  NaN: every point in force then passes `check_net_cf`, its numbers the shipped model's, and
  is no point the test names;
- the row whose first cohort lives to the end given the 終身払 rows' premium, ¥39,527, its
  first cohort then exhausting, and `_cohort_head` taking the latest-entering cohort in
  force, each by the cold-depth test with the full grid, which asserts that row's cohort
  head.

*J6.* After the restart the machine runs about a tenth slower than when the C step was
measured, and with the rework's cases the module by default took 301.4 s (302.1 s wall,
300.9 s CPU) at a load of 1.2, past J6's five minutes. So the stack rows go to the compiled
tests, as item 1 has it: the cold-depth test and the chains' text test run
`_longest_rows`'s rows with the full grid alone (`FULL_GRID`), where by default they had run
a row each, 10.1 and 11.7 s, and the compiled stack test runs all five rows in its shard by
default, as before. Nothing else moved: by default the held test asks each of its six
References at NaN, `NONFINITE_CORE` each of the five at one value, and the sums test both
companions. The module by default then: 283 passed and 279 skipped in 4 min 17 s (257.2 s;
257.9 s wall, 259.7 s CPU), its peak 2,841 MiB, the load 0.51 to 1.00, within J6's five
minutes.

*The rework's gate*, on `b20f865`, the final tree, one run at a time on a machine otherwise
idle after a restart, the 1-minute load 0.4 to 1.2; the runs the restart lost made again:
- The module by default, `-m "not cython"`: 283 passed and 279 skipped in 4 min 20 s (259.9
  s; 260.7 s wall, 260.7 s CPU), its peak 2,838 MiB, the load 0.56 to 1.00: within J6's five
  minutes. The reworked tests with the full grid, the cold-depth test's five rows and the
  text test's two among them, 41 passed in 2 min 39 s, on `dc8c79d`'s tree.
- The `whole_life` shard under `JPLIB_REQUIRE_CYTHON=1` and `JPLIB_SEC_FULL=1`: 18 passed,
  `NAN_INPUTS`' two new cases among them, in 17 min 7 s (1,027.4 s; 1,028.1 s wall, 1,051.0
  s CPU), its peak 2,293 MiB, its tree's 2,666 MiB, the C step's; the splice grid's C4
  467 s of it. The stack test's bracket: "ran on a thread of [320, 384, 512, 768, 1024,
  2048] KiB and not of [128, 192, 256] KiB; on the main thread they ran", the 280 KiB need
  between. On `dc8c79d` the same 18 passed, but the stack test's modelx side held its
  twenty-five rows' caches together, each row with up to 98 cohorts, and took the peak to
  3,403 MiB and the tree's to 3,629 MiB, the stack test alone 3,370; `b20f865` releases
  each row once its value is read, and the stack test alone peaks at 754 MiB, the build's.
- `test_compiled_conventions_jp.py` without the compile tests, on `b20f865`: 45 passed
  (53.7 s wall, peak 1,553 MiB), `HELD_BEFORE_THE_GUARD`'s pins among them, WholeLife's sums
  test at 4 beside Medical's all-total at 6. The rest on `dc8c79d`'s tree, which `b20f865`
  changes in the body of one compiled test alone: `test_model_conventions_jp.py`,
  WholeLife's cases and every case no other SEC model parametrizes, 253 passed and 10
  skipped (154.7 s wall, peak 2,925 MiB);
- Python 3.11 (3.11.18, in a venv made afresh after the restart): the two guarded tests, the
  guard's passing and the sums test's core case skipping at the guard, naming 3.11, after
  its four assertions, the companions and the order among them, its full case skipped as
  wherever `JPLIB_SEC_FULL` is unset (13.8 s wall); the conventions' WholeLife and floors'
  cases, 84 passed and 3 skipped.
- `check_sec_harness.py`: jplib's harness agrees with uslib's outside the product specs,
  149 statements compared, 77 and 40 set aside; uklib's too.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC` and `Medical_JP_SEC`: each current, each
  fingerprint reproduced.
- `md_lint.py` over jplib, 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run`, 0
  files; `doccheck.py`, 565 pages and 0 warnings or errors (233.1 s wall, peak 1,512 MiB).
- No CSV changed, so no names search was due.
- At landing, `b20f865` fast-forwarded onto `claude/sharp-galileo-4xqc1l`:
  `check_sec_harness.py`, 149 statements compared, 77 and 40 set aside;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the four jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0; jplib's
  tests collected, 3,775; the reworked tests by default, the bounds' and the tolerances'
  cases, the held test's, the horizon's, the sums test's and the overflow test's, 15
  passed and 23 left to the full grid, in 50 s; `doccheck.py` 565 pages, 0 warnings or
  errors; each commit's trailers present.

### 6.4 Endowment (養老保険, with the 学資保険 cell) — `Endowment_JP_SEC` (E: M, C: M)

*Today:* the policy clock from issue: `duration(t) = t // 12`, frame `0 .. 12n − 1`,
`proj_len() = 12 * policy_term()`. That is 360 months on points 1, 8 and 9, 264 on the 学資
points 2–5, 240 on 6 and 300 on 7. All nine points are new business. S has no in-force
mechanism (no `duration_inforce`, `proj_start()` or `*_init` column) and no count: it
hard-codes `pols_if_pay(0) = 1.0`. On the 学資 cell, a death of the second life, the 契約者,
in the premium term moves a policy from the paying strand `pols_if_pay` to the waived
strand `pols_wv`, or ends it, at `1 − wv_frac`; `pols_if` is the strands' sum. Maturity is
D5's rule: in month `12n − 1` surrender is suppressed, the survivors of both mortality
decrements leave as `pols_maturity` paid S, and `AFT_DECR` is 0, so `pols_if(12n) = 0`.
The value construction (W, Wb, SC, CV, the reserve and the staged grid) is keyed by the
anniversary `k` and read at the elapsed month `u = t + 1`. It is closed-form from issue
and holds no state.

With nothing to restate through, a scratch prototype put a copy of S on the valuation
clock, with the sites below rebased (inflation left on S's clock) and the four columns
below as its bases. It restated S's points 190 times. Every column of the three reports matched S from the
restated month to 1.4e-13 relative, and nine future rows matched exactly. Restarting the
waived strand at 0 puts premiums 0.35–1.10 % high (points 2 and 4) and point 5's
surrenders 0.83 % high. Restarting the loan puts deaths up to 2.0 % high and surrenders
up to 2.7 % (points 8 and 9), and dropping the year's APL advance puts surrenders 1.7 %
high for a month.

*E — the opening state* (D6), each column at month 0's `BEF_NB` instant, the close of
month `d − 1`:
- **The crux: two count strands.** `policy_count` is the paying strand, S's
  `pols_if_pay(d)`, and `pols_wv_init` the waived strand, S's `pols_wv(d)`. They form a
  second count strand, as WOL's paid-up one does (UKLIB §6.4). T4 multiplies both, new
  business enters the paying strand, and a point may be wholly waived
  (`policy_count = 0`). The pair is the second life's whole state: a paying policy has had
  no waiver event, a waived one's premiums are deemed paid to `12m`, and no 契約者 decrement
  runs on the waived strand or from `12m` on. So there is no 契約者-survival column and no
  "premiums waived so far": `prem_cum_pp_m(u)` is a closed form. `Data` refuses
  `pols_wv_init > 0` on the endowment cell, without the waiver, or not in force. The
  checks' tolerances, absolute in S, scale by `policy_count() + pols_wv_init()`.
- **`loan_pp_prev_anniv_init` and `loan_pp_init`** are the balance at two instants, as
  WholeLife's are (*Record — M3*). The first is S's `loan_pp(d // 12)`, the balance at the
  anniversary on or before the valuation date, before its APL advance. The second is that
  plus the advance S made there, `apl_advance_pp(12 (d // 12))`, where `d` is mid-year; S
  nets benefits off `loan_pp(duration(t))` alone, so the advance stays apart until the
  next anniversary. On an anniversary valuation the two are one, the year's interest to it
  history at the rate that ran, and only the advance there is month 0's; at issue both are
  0, the draw being month 0's. Both are history (K14): S rebuilds the loan at today's
  `i_loan`, but the 契約貸付利率 rose from 2.00 % to 2.40 % in 2025 [S9], and at 2.00 %
  point 9's loan is 3.8 % lower at year 10. Only points 8 (the APL) and 9 (the policy
  loan) carry them. M3's review gives them WholeLife's envelope: a draw is held to at most
  the elected share of the value it was drawn against, `pol_loan_util() × CV`, to a cent,
  under every cap, the cap it was drawn under being history; here on the annual
  `loan_pp(k)`, the year's advance held apart, unnetted (*Record — M3*, *Departures*).
  Until the E step this note named `loan_pp_init` and `apl_advance_pp_ytd_init` at
  `K' = (d − 1) // 12`, month 0 capitalising both at today's `i_loan` on an anniversary,
  a year of interest at a rate that never ran (*Record — M5*, *Departures*, item 3).
- **Derivable, no column.**
  - The staged benefits already paid, at `k ≤ d // 12`, and the death benefit's
    `G(duration)`. The schedule is fixed at issue [S7], and S models no 自動すえ置, 復活 or
    減額. A real extract at the three carriers that default to deferral would carry a
    deferred 学資金 balance (product-spec fn 15); SEC says it carries none.
  - The deemed-paid premiums, W, Wb, SC, CV and the reserve.
- **The basis.** `i_cv`, `alpha` and `i_std` are locked at issue but held as model-wide
  References. A block straddling the 2025-01-02 予定利率 revision [S9] needs them per point,
  a decision for jplib's three savings products together. The E step made them a column
  per point, as WholeLife's did (K17; *Record — M5*, *Departures*, item 4).
- No companion and no `_ytd_init`: the chassis's APL cohort triangle (`WholeLife_JP_S`)
  has no counterpart here, S's balance being one a policy.

*E — rebase* (R1a): 34 sites in 21 cells, with no `t − 12` look-back.
- *The clock and strands:* `duration`'s `t // 12` and `proj_len()`; the `t == 0` bases
  and frame tests (four); and `t >= proj_len() − 1` in both `AFT_DECR`s, `pols_maturity`
  and `lapse_rate` (four), which take a policy-clock `maturity_mth()`.
- *Premium months:* `t % 12` and `t >= 12m` in `premiums`, `default_rate` and
  `apl_advance_pp` (six); `mort_rate_ph`'s `t >= 12m`; and `commissions`' three tests.
  `acq_expenses`' `t == 0` moves onto `pols_new_biz(t)`, as initial commission does.
- *The value family:* `u = t + 1` becomes `duration_mth(t) + 1` in `death_ben_pp` (two),
  the `LAPSE` and `PH_DEATH` claims, `dyn_lapse_factor` (two), and the `STAGED` claim's
  `(t + 1) % 12` and `benefit_pct((t + 1) // 12)`.
- *The loan:* the base `k <= 0`, which moves to `anniv_first()`, and
  `apl_advance_pp(12 * (k − 1))`, which passes a policy month as `t`. `default_rate` and
  `apl_advance_pp` gain policy-year halves, `default_rate_py(k)` and `apl_advance_py(k)`,
  which `loan_pp` reads (*Record — M5*).
- *The rest:* `inflation_factor` (D7); the roll-forward residual's `pols_if(t + 1)`, which
  adds `pols_new_biz(t + 1)`; and `result_val`, which starts at `d // 12`.

Before issue, S raises at `lapse_rate`, at the premium-month cells, and at the 学資 cell's
`mort_rate`, `death_ben_pp` and value reads, which read age −1. It is silently wrong at
`mort_rate` and `mort_rate_ph` (age 29), `pol_val_pp(−1)` (−¥142,530 on point 1) and
`surr_charge_at_m` (above αP). Each is guarded by `is_active(t)`.

*E — inputs, counts and caps.*
- *Clocks* (D7): expense inflation moves from `policy_year(t) − 1` to `t // 12`. S has no
  in-force row, so T1 is exact on all nine twins, and the splice holds inflation at 0.
  `i_loan` applies forward; the other inputs stay on the policy clock.
- *Counts:* S's `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` on both strands, and their total
  `pols_if_at`, which nothing reaches. SEC adds `BEF_NB` to both, and `pols_if` stays S's
  total. Acquisition and initial commission are already per policy, so T1 holds at any
  count.
- *Chains:* cold, each strand runs three cells a month, and the waived strand reads the
  paying one at `t − 1`. D5's one-cell form takes both. `loan_pp` runs one cell a year to
  `anniv_first()`, and nothing reads a state far ahead.
- *Caps:* `mort_rate` and `mort_rate_ph` put the bound first, `min(1.0, q × factor)`, and
  become `min(q, 1.0)`. Neither binds as shipped (the largest rate is 0.00598), so the cap
  test takes `mort_adj` 200, which binds from `t = 324` on point 1. The value construction
  reads the table raw, so `Data` holds the table, and `wv_frac`, to [0, 1]. The lapse,
  default, waived-surrender and dynamic-lapse bounds stay in S's order.

*Splice months:*
- *All points:* 1, 11 to 13, 24, 25, 120, and the last two months. The last is a one-row
  frame paying maturity in month 0.
- *学資:* the staged months and the months after them, 35 to 37, 71, 72, 143, 144, 179,
  180, 215, 216, 239 and 240 (point 3 pays at 215 only). Then the refund limb's last
  month, 132 and 133 (193 on point 3); the end of the premium term, 191 to 193 and 203 to
  205; and 220 and 250 for point 5. `PH_DEATH` is point 4's alone.
- *養老:* point 7 at 168, 169 and 179 to 181; points 8 and 9 at 6, 18, 186 and 347 to 349;
  point 6 at 228 and 238. Future rows at −1, −12 and −120.
- *Variants:* a 学資 point with `m = n`, whose 契約者 decrement runs into the maturity month;
  a 学資 point with both loans; point 1 at a premium of ¥120,000 with `dyn_lapse` on,
  which takes the multiplier off 1 (to 1.77); the APL cap binding; a staged payment at
  `k = n`; and a binding cap on each life.

*C:*
- *Arrays:* `mort_table` becomes `[sex, age]`, 2 × 61, with a sex code for each life in
  place of text. `lapse_table` becomes two `[policy_year]` vectors, the last year an int
  cell. The schedule becomes a dense `[schedule, k]` array, as wide as the last anniversary
  a schedule pays at, zero where nothing falls, with G beside it and each schedule's
  anniversaries in the order of its rows, the order S's sums run in; `benefit_schedule()`'s
  dict goes (R10). The C step refuses an anniversary past 22, the latest maturity age the
  contract writes, where this note had `k` 0..60 (*Record — M6*).
- *Decoded:* `cell` (seven `cell() == …` tests), `sex` and `ph_sex`; `schedule_id`,
  refusing an unknown key; the three bools to int64, refusing a blank; and
  `dividend_type`, whose refusal moves into `Data`. The label `ph_sex()` reads the blank on
  the endowment cell, where S's raises, as C5 holds a label (R17); the cells a formula
  reads, `ph_sex_code()` and `ph_issue_age()`, raise S's message there (*Record — M6*).
- *Codes:* the timings are `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2`,
  `AFT_DECR = 3`. The kinds are `DEATH`, `STAGED`, `MATURITY`, `LAPSE` and `PH_DEATH`,
  with a total. Up to four kinds are non-zero together, and a left-to-right total differs
  from S's `sum` in 51 months, so the total is Neumaier's.
- *Float parameters* (R14): `i`, on five value cells, takes two values and becomes a basis
  code. `implied_rate()` bisects on float keys and nothing reaches it, so it becomes an
  `"engine"` cell or is dropped.
- *Generators:* `annuity_due` and `edu_epv` sum with Python's compensated `sum`. A
  left-to-right loop differs in 96 of 232 and 7 of 92 values, so both take Neumaier's
  loop. There is no `round` and no `math`.
- *Caches* come from the 60-year 養老 term [S4]: `t` to 842, `u` to 720, `k` to 60.
- *Bounds:* S raises past the table's age 60, and enforces none of the product's bounds
  but `m ≤ n`. Those are the 養老 ages 6–75 [S15] and terms 10–60 [S4], the 学資 child at
  0–12, and the 契約者 at 18–65 [S5] [S14]. `proj_len()` refuses each one by name.
- *Never reached:* `henreiritsu`, `implied_rate`, `policy_id` and `pols_if_at`.

*S's own defects met:* the bound-first caps read a NaN as certain death. `Data` validates
nothing:
- a blank bool reads as True;
- a typo'd `schedule_id` projects with no staged benefit, every check True, so `net_cf`
  is +¥372,533 instead of −¥523,028;
- a schedule on the endowment cell pays ¥3.8m, which only `check_pol_val_roll_fwd` sees;
- `wv_frac` 1.5, `mort_adj` −1, `apl_default_mult` −1 and `pol_loan_util` 3 each project,
  every check True.

`pols_lapse` omits the waived strand's bound, so at a multiplier of 400 the roll-forward
fails. The loan nets off neither the maturity nor a staged benefit and is never repaid:
point 9 forgives ¥102,134.70 a policy at maturity, 2.0 % of S. An APL advance nets off no
benefit until the next anniversary, and there is no loan roll-forward check.

*Names:* a case-insensitive search of the four CSVs finds no publisher and no document code.
It does find [S10]'s option names, ステップ型 and ジャンプ型, twice:
- as `S型` and `J型` in `benefit_schedule_table.csv`'s `provenance`, lines 2–8;
- as the keys built from them, `S_0_1` and `J`, in that file and in
  `model_point_table.csv`.

Four S tests and `technical-notes.md` name the keys. As with WP's `SF_prufund`, a rename
by design, in a commit of its own, belongs before E.

*S tests:* `test_the_shipped_tables_mark_their_own_provenance` pins the folder's exact CSV
set, and `test_every_csv_beside_the_model_is_actually_read` reads S's References alone.
Both, and the `_S`-suffix, `point_id` and runner tests, need uslib's M0 generalization.
jplib has no SEC section, no `CHECK_EXEMPTIONS` and no `sec_full`.

#### Measurements

2026-11-30, modelx 0.33.0, pandas 3.0.5, Python 3.13, on the shared 4-CPU machine. Scripts
are in `analysis/endowment/`.
- **Sweep:** all nine points through the three reports and the six checks. The read takes
  0.07 s and the sweep 1.76 s, caching 133,397 values, and every check is True.
  `result_val` has the rows `k = 0..n`. On a scratch copy of jplib, `test_endowment_jp.py`
  passes 83 in 8.4 s, and the conventions pass 24, skipping 1, in 7.1 s.
- **Cold `net_cf(proj_len() − 1)`** on a model just read, by modelx's stack trace:

  | Point | Depth |
  |---|---|
  | 1, 8 and 9 | 1,085 (3 × 359 + 8) |
  | 2 to 5 | 798 |
  | 6 | 731 |
  | 7 | 905 |
  | 720 months (`x = 1`, `n = 60`), the longest the table prices, APL on or off | 2,165 |
  | 660 months (`x = 6`, `n = 55`) | 1,985 |

  - `pols_wv(263)` alone runs 795, and `pols_if_pay(263)` 793.
  - `loan_pp(30)` runs 39, and `loan_pp(60)` 69.
  - A cold ascending `result_cf()` runs 15, and all the reports and checks 10.
- **Prototype:** 218 rows, built and compared in 40 to 100 s.
  - Points 2 to 5 were restated at 1, 11–13, 35–37, 60, 71, 72, 132, 133, 143, 144, 179,
    180, 191–193, 203–205, 215, 216, 220, 239, 240, 250, 262 and 263.
  - Points 1, 8 and 9 at 1, 6, 11–13, 18, 24, 25, 120, 186, 347–349, 358 and 359.
  - Point 6 at 1, 12, 13, 120, 228, 238 and 239.
  - Point 7 at 1, 12, 168, 169, 179–181, 298 and 299.
  - Future rows at −1, −12 and −120 on points 1 and 2, −13 on 4, −12 on 8 and −5 on 9.
  - The worst residual is 1.4e-13, on `pols_wv`. pandas' default parser reads
    `0.0006000102860906852` as `0.0006000102860906`.
  - The loan columns splice at both instants, `d // 12` and the close of month −1. One set
    of References cannot tell them apart, so D6 chooses.
- **Lost states,** as totals over the rest of the frame:

  | State dropped | Point | Effect |
  |---|---|---|
  | The waived strand | 2 | premiums +0.354 % at 60, +0.816 % at 120 |
  | | 4 | premiums +0.478 %, +1.104 % |
  | | 5 | premiums +0.279 %, +0.712 %; surrenders +0.83 % at 216, +0.87 % at 250 |
  | The loan | 8 | deaths +0.37 to +0.97 %; surrenders +0.57 to +0.99 % |
  | | 9 | deaths +1.71 to +2.04 %; surrenders +2.08 to +2.66 % |
  | The year's advance | 8 | surrenders +0.035 % at 186, +0.12 % at 6 |

- **Claims:** over 2,676 committed months, one kind is non-zero in 26, two in 2,433, three
  in 213 and four in 4. A left-to-right total differs from S's in 51 months: 49 with three
  kinds and 2 with four.
- **K14:**
  - At 2.00 %, point 9's loan is ¥61,119.01 at year 10, against ¥63,558.58, and
    ¥90,819.64 at maturity, against ¥102,134.70.
  - The waived share is 0.81 % at 120 and 1.87 % at 204 on point 2, and 2.52 % at 204 on
    point 4.
- **Names:** 109 strings, NFKC-folded. The one false hit is `1140`, inside the premium
  181,140.

#### Record — M5, done 2026-12-06

Built in three commits on `jp-sec/savings`, as J2 and §7 ask: `Endowment_JP_S` copied with
only `_name` changed (`75c7515`), the enhancement (`7bad1c8`), and the Phase 1 fingerprint
frozen alone (`0f02ca3`), on `6b30a2a`, the record of Term's pool step. The branch base did
not move during the work: `git rebase claude/sharp-galileo-4xqc1l` before the gate found the
branch up to date, and the gate ran on the tree as first committed (`f964f93` and
`7452aac`). The faults then found two tests short (*Faults*): the enhancement was remade
with both changed, its message's counts with them, and the fingerprint's commit replayed
onto it unchanged; the module's two runs ran again on `0f02ca3`, the rest of the gate
reading nothing the remake changed. One agent built it, with §4's W1 probe in the
enhancement, injecting 96 faults: 94 caught, one more on Python 3.11 alone, and one
equivalent at stage E (*Faults*). The review's rework added two commits on `0f02ca3`,
`35e0d22` and `3ead58e`, the base still `6b30a2a` (*Review and rework*), and moved no
number. The five landed as built, by fast-forward.

| Step | Commits |
|---|---|
| The copy | `75c7515` |
| The enhancement | `7bad1c8` (first `f964f93`) |
| The fingerprint | `0f02ca3` (first `7452aac`) |
| The review's rework, findings 1 to 4 | `35e0d22` |
| Its finding 5, one form for a Reference not finite | `3ead58e` |

**What exists now.**
- *`Endowment_JP_SEC` at stage E.*
  - `Projection` has 124 cells. It keeps all 105 of `Endowment_JP_S`'s: 3 unchanged
    (`proj_years`, `lapse_rate_mth`, `endow_epv`), 55 with a new docstring only, and 47
    rewritten. It adds 19:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `duration_init`
      (the anniversary `d0` on or before the valuation date), `anniv_first` (the first
      anniversary the projection makes: `d0` on an anniversary or for new business, `d0 +
      1` mid-year), `t_entry`, `end_mth` (S's frame from issue, `12 n`), `maturity_mth`
      (`12 n − 1`), `is_active` and `pols_new_biz`;
    - the basis fixed at issue, read from the point: `i_cv`, `alpha`, `i_std`, each a cell
      in place of S's Reference of its name;
    - the opening state's accessors, `pols_wv_init`, `loan_pp_prev_anniv_init` and
      `loan_pp_init`, with `loan_active()`, whether a balance can arise: a 契約者貸付 drawn
      at issue, or the APL elected at a default multiplier above 0;
    - `default_rate_py(k)` and `apl_advance_py(k)`, the anniversary-keyed halves of S's
      `default_rate(t)` and `apl_advance_pp(t)`, which S's `loan_pp` called with a policy
      month passed as `t`; the old cells read them in their month (R1a).
  - Lower-case References hold the contract's bounds, which `proj_len()` checks, ints: on
    the endowment cell `issue_age_min` 6 and `issue_age_max` 75 [S15], `term_y_min` 10 and
    `term_y_max` 60 [S4]; on the education cell `child_age_max` 12, `ph_age_min` 18 and
    `ph_age_max` 65 [S5] [S14]; and `i_loan_max` 0.08, the 年8% the 約款 caps the APL's
    interest at [S1] [S10], on the points that can hold a balance. Each of them, and
    `i_loan`, `dyn_lapse_beta`, `dyn_lapse_cap` and the two tolerances, is refused on every
    point, first, where it is not a finite number (*Review and rework*, item 5).
  - `Data` has 9 cells. It keeps S's five, `model_point_table` rewritten with 17 rules and
    `input_dir` unchanged, and adds four, `mort_age_first`, `mort_age_last`,
    `lapse_last_year` and `schedule_last`, which check their tables before a projection
    cell reads them: the mortality table's ages whole and one row an age for each sex, the
    lapse table's policy years whole and one a year from 1, the schedule's anniversaries
    whole, from 1, once each, and every rate a number from 0 to 1, each fault named by its
    lines. It reads `model_point_table_sec.csv` and holds `future_horizon_mth`, 120.
- *The opening state* (D6), each column documented in `model-sec.md` with its instant: S's
  state entering month `d`, before any month-0 event.
  - `policy_count`, S's `pols_if_pay(d)`: the paying strand alone, the waived strand beside
    it, as uklib's WOL_UK_SEC counts its paid-up policies beside its count; 0 on a point
    wholly waived.
  - `i_cv`, `alpha` and `i_std`: S's References on every generated row (K17, §9 item 11).
  - `pols_wv_init`, S's `pols_wv(d)`: the policies in force whose premiums the 契約者's
    death waived; 0 on the endowment cell, without the waiver and on a point not yet in
    force.
  - `loan_pp_prev_anniv_init`, S's `loan_pp(d0)`, the 契約者貸付 and APL balance at the
    anniversary on or before the valuation date, before its APL advance, which S nets the
    year's benefits off; and `loan_pp_init`, that plus the advance S made at `d0`,
    `apl_advance_pp(12 d0)`, where `d` is mid-year. On an anniversary the two are one, and
    the advance there is month 0's; at issue both are 0, the draw being month 0's.
  - No companion: S's balance is one a policy, with no cohort (§6.4).
- *The strands and the balance.* Each strand runs one cell a month from `t_entry()`,
  reading the month before first, where S's run three. The waived strand opens from
  `pols_wv_init()` and takes the month's waivers from the paying one; new business joins
  the paying strand in its issue month, `pols_new_biz(t)` at `duration_mth(t) = 0`. Both
  strands' timings gain `BEF_NB`, and `pols_if` stays S's `BEF_DECR` total. The balance
  runs one cell a year: before `anniv_first()` it is `loan_pp_prev_anniv_init()`; at
  `anniv_first()`, mid-year, `loan_pp_init()` with a year's interest at today's `i_loan`, on
  an anniversary `loan_pp_init()`, and at issue the draw; after it, S's roll. So the
  advance made before the valuation date is history, and one at the valuation date is
  month 0's, at today's References.
- *Outside cover* every flow and count is 0, and no rate or table is read: `mort_rate`,
  `mort_rate_ph`, `lapse_rate_base`, `lapse_rate`, `default_rate`, `apl_advance_pp`, the
  counts, `premiums`, `claims`, `death_ben_pp`, the expenses and `commissions`;
  `dyn_lapse_factor` is 1. `pols_death`, `pols_ph_decr` and `pols_lapse` took their guards
  when T3 found a rate cell called before issue, though each rate they read is 0 there.
- *The checks.* `check_pols_roll_fwd` and `check_net_cf` scale their tolerances by
  `max(policy_count() + pols_wv_init(), 1)`, both strands carried in, where S's are a
  policy's; the four value checks read `proj_len()` first, so that no check answers under
  a tolerance the frame refuses. `check_pols_roll_fwd_resid` reads `pols_if_at(t + 1,
  "BEF_NB")`, the next month's new business no part of month `t`'s movement.
- *`model_point_table_sec.csv`*, 24 rows generated from Endowment's `SecSpec`:
  - nine twins of S's points, every one new business;
  - fourteen derived rows: the anchor cell mid-year in its eleventh policy year, 125, on
    the anniversary opening it, 120, and in its maturity month, 359, a one-row frame paying
    maturity at `t = 0`; the 学資 anchor the month after its death benefit's refund limb
    ends, 133, 0.007240 waived policies carried, and at 払込満了, 204; the one-payment
    schedule in the month its 学資金 falls, 215; the refused-waiver point mid-year, 100;
    the halved waived-surrender point past 払込満了, 250; the dynamic-surrender point on
    the anniversary opening its last year, 228; the short-pay point on its 払込満了
    anniversary, 180; the APL point mid-year, 186, ¥21,351.33 at anniversary 15 and
    ¥22,438.17 entering month 0, and on its last premium anniversary, 348, the last
    premium's default and advance at `t = 0`; and the loan point in its first policy year,
    6, its issue draw, ¥50,138.88, carried, and mid-year in its eleventh, 126, ¥63,558.58;
  - one future row: the 学資 anchor issued at `t = 13`, more than a year on and off a
    valuation anniversary, so that the months before issue read policy years −1 and 0.
- *The spec* in `jp_sec_support.py`, between the markers: the derived and future months
  above; `state`, `policy_count` S's `pols_if_pay(d)` and `_ENDOWMENT_STATE`, S's
  `pols_wv(d)` and the two balances (`_endowment_loan_prev`, `_endowment_loan_init`);
  `twin_state`, the basis and the state; `exempt`, `result_pols`, whose `pols_new_biz`
  column S lacks; and `c4_also`, `_endowment_c4_also`, asking each count at every timing
  on each strand and in total and the claims at every kind and in total, in every month.
- *`tests/test_endowment_jp_sec.py`*, 55 tests and 541 cases in the settled forms:
  - T2 on a core of 22 splices and a full grid of 215 (`sec_full`), over S's nine points
    and eight variants in a copy of its table: 10, point 2 paying to maturity; 11, point 2
    with both loans; 12 and 17, point 1 at premiums of ¥120,000 and ¥60,000 with dynamic
    surrender, the multiplier off 1 and at its cap; 13, point 8 at a default multiplier of
    100, the APL's cap binding; 14, point 3 on an 18-year term, its payment at `k = n`; 15
    and 16, the insured's mortality at 200 times and the 契約者's at 1,000, each cap
    binding, variant 16 wholly waived from month 109;
  - T3 on a core of 5 futures, 37 in all, the core's (13, 1) issuing variant 13 a month on,
    its default rate 1 at issue, and (17, 1) variant 17, whose dynamic multiplier past cover
    only its guard makes 1;
  - T4: the roll-forward through both strands, `result_pols` against S's, both strands at
    2.5, and the checks closing on ten billion policies, with variant 16 at 109, a point
    wholly waived, among the rows;
  - T5: 83 malformed rows, 33 malformed assumption tables, 14 points the contract does not
    issue, 6 covers against the mortality table, 7 histories, the 4 accepted projected with
    the balance they carry, 6 References off their range (2 by default), 13 References not
    finite at 39 values (13 by default), each refused on every point before any other
    refusal, 18 values no point refuses (6 by default), `i_loan_max` set lower, the edges of
    the interface and every state S reaches;
  - T6; the rules (R1, R1a, R2 and D3 on the splice grid); the cold chains at the longest
    frame `proj_len()` admits on each shape; K14's history tests (the waived strand and the
    balances read and not rebuilt, the balance at another loan rate and default
    multiplier, the basis the point's own, inflation on the valuation clock); the claims'
    total in S's order on a row where the order shows; the caps in both models, and a NaN
    that reaches each cap and each floor of a value at 0; each check failing a residual
    that is not a number; a power past the largest float; the death benefit floored where
    the balance passes the sum assured; the values outside cover; the block; the extract
    without the generator's columns, each refusal naming its point by its label; each input
    read out of order; the runner and its block; the docstrings; the shared tables; core
    reach; C4's also, what it asks recorded on a stand-in of each point; and the
    fingerprint.
  - By default 262 pass and 279 skip; with `JPLIB_SEC_FULL=1` 541 pass.
- *Beside it:* `run_sec.py` (one point, or `--block`; `--cython` stopping with the tool's
  message at stage E), printing ASCII alone; `model-sec.md`, its interface, two clocks,
  points, counts and departures; the registry entry directly after `Endowment_JP_S`,
  `{"twin": "Endowment_JP_S", "stage": "E"}`, and its input files; the conventions' four
  comment sentences (no extra point assertion, `pols_if` at `BEF_DECR`, the twins bit for
  bit on every Python, the frame ending at `end_mth()`); the `sec_jp` job's module list,
  `endowment` in registry order; the scaffolding's pages; and jplib's index row and a
  sentence of its SEC paragraph.

**Departures and precisions.**
1. *References some points read, held alike on every point* (§4, *Decided at the reviews of
   M10, M4 and Term's pool*). The rule reads "a Reference every point reads". Endowment's
   bounds are each read by one cell's points only, the endowment cell's four by 14 points
   and the education cell's three by 10, `i_loan_max` by the 6 that can hold a balance,
   and `dyn_lapse_beta` and `dyn_lapse_cap` by the 2 with the dynamic surrender. Each is
   refused on every point where it is not a finite number, the points that do not read it
   among them, so that a value one point refuses every point refuses. The E step refused
   the clamp's two on their 2 points alone, and WholeLife holds `i_loan_max` on the points
   that read it (*Record — M4*, its table: refused on 9, no number changes on 14). The
   coordinator made the form §4's rule, a Reference any point reads, every point or some,
   and the rework brought the clamp's two to it (*Review and rework*, item 5); WholeLife's
   `i_loan_max` is carried to the Close, M19.
2. *The death benefit's floor binds at an input the model accepts.* M3's *Carried* list
   asks for the basis rates held to 0 or more "so that the death benefit's floors bind
   nowhere the model accepts, held by a test with the sum assured put to 0". Here they do
   bind: S's balance is never repaid and is tested against no value, and at the 約款's 8%
   ceiling, which `proj_len()` accepts, an APL point at a high default rate carries it past
   the sum assured. On variant 13 at 8% the endowment cell's `death_ben_pp(t)` is negative
   in policy months 300 to 359, and on a 55-year term at a multiplier of 100 from 408; at
   the shipped 2.4% none is, the least ¥3,046.67, on that 55-year term. The floor, `max(x,
   0.0)`, then makes the death claim 0. The defect is S's and kept (§6.4). In place of the
   sum-assured-0 test,
   `test_a_death_benefit_is_floored_where_the_balance_passes_the_sum_assured` restates
   variant 13 at 8% (twin, and derived at 299), compares each with S in every cell
   and holds the claim to 0 exactly where the benefit is negative, deaths positive and the
   balance past the sum assured. `model-sec.md` says the floor binds there. The
   coordinator kept the domain and the test, and the floor's order, value first, is held by
   `NAN_CAPS` (*Review and rework*, items 3 and 6).
3. *The balance's two instants* follow M3's *Carried* list ("the two instants of every
   balance") and WholeLife's columns, not §6.4's text. §6.4 names `loan_pp_init` and
   `apl_advance_pp_ytd_init`, S's `loan_pp(K')` and `apl_advance_pp(12 K')`, `K' = (d −
   1) // 12`, with month 0 capitalising both at today's `i_loan` on an anniversary. Here
   `loan_pp_prev_anniv_init` is S's `loan_pp(d // 12)` and `loan_pp_init` adds the year's
   advance: mid-year the pair carries the same two numbers as §6.4's, summed; on an
   anniversary the year's interest to it is history, at the rate it ran at, and only the
   advance there is month 0's, as WholeLife's draw is. An assumption changed at the
   valuation date so reaches back over no month already run (K14). The coordinator kept
   them, and §6.4's text was rewritten to them as this record landed (the review's
   finding 6).
4. *The basis a column per point* (K17), following WholeLife's E step, where §6.4 left it
   "a decision for jplib's three savings products together".
5. *The rules test sets the 契約者 cells on the endowment cell apart.* `ph_sex`,
   `ph_issue_age` and `age_ph` raise `ValueError: the endowment cell has no 契約者 life`
   there, by S's design (`ph_sex`'s docstring): there is no second life, and reading one is
   an error, not a missing value. The full sweep calls every cell, so `_rule_breaches`
   accepts exactly those calls on the endowment cell with exactly that message
   (`NO_SECOND_LIFE`, `NO_SECOND_LIFE_RAISES`). The C step must raise there too.
6. *Three decrement counts guarded outside cover* beyond §6.4's list: `pols_death`,
   `pols_ph_decr` and `pols_lapse`. Their rates are 0 there, so no number moves; T3 holds
   that no rate cell is called before issue, and these called them.
7. *A variant and two core futures beyond §6.4's lists:* variant 17, the dynamic multiplier
   at its cap, where §6.4 names only "off 1"; the core future (13, 1), the APL's default
   rate 1 at issue, which core reach asked for; and (17, 1), which the outside-cover test
   asked for (*Faults*).
8. *`check_surr_charge` holds where `i_std` is `i_cv`*, as every generated row has it; on a
   point whose two rates differ the reserve is not the value and the check fails, as S's
   does under two References apart. Its docstring and `model-sec.md` say so.
9. *S's defects kept* (§6.4), so that the twins and the splice hold without exemptions: the
   balance never repaid, netted off neither the maturity nor a staged benefit, and tested
   against no value (item 2); an APL advance netted off no benefit until the next
   anniversary; no loan roll-forward check; `pols_lapse`'s waived surrender uncapped, so
   that at a multiplier whose rate passes 1 the roll-forward fails, and the strand's own
   bound binds nowhere else; a dynamic cap below 1 read as itself. `Data` refuses what S
   misreads without a word: a blank flag, a schedule the table lacks, a share or a factor
   off its range.
10. *The tolerances scaled by the count.* At 10⁸ and 10¹⁰ policies on the committed points
    the roll-forward's worst residual passes its unscaled tolerance 302 and 36,228 times,
    and the cash flow statement's, which S scales by the sum assured, 7.8 and 1,000 times;
    at the counts the other tests use, one policy or less, the scaled and unscaled
    tolerances are one.
11. *Names.* Before the enhancement's commit, a case-insensitive, NFKC-folded search of the
    product's five CSVs (`benefit_schedule_table.csv`, `lapse_table.csv`,
    `model_point_table.csv`, `model_point_table_sec.csv`, `mort_table.csv`) for 98
    publisher, product and document terms drawn by hand from `sources.md` (the six
    carriers in Japanese, romanised and as domains; the product, option and rider names;
    the document codes and file names) found no hit. At the gate the search took 105, the
    option names §6.4's search found before M0 item 0's rename (ステップ型, ジャンプ型 and the
    key `S_0_1`) added: no hit. The schedules' keys are `staged_0_1` and `single_18`. The
    rework changed no CSV; the order test's `tiny` schedule is made in a copy of the tables
    for the test alone.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas
3.0.5, numpy 2.5.3, beside another stream's work; each time from `wait4` with the peak of
the process, and the 1-minute load at start and end:
- the module by default on `0f02ca3`, 262 passed and 273 skipped, in 96.2 s (96.8 s wall),
  its peak 745 MiB, load 1.91 to 2.47: within J6's five minutes; on `7452aac`, 261 and 274
  in 92.7 s (93.3 s wall), 744 MiB, load 1.37 to 1.87;
- on the full grid, `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, on `0f02ca3`, 535 passed,
  in 271.7 s (272.3 s wall), its peak 925 MiB, load 2.35 to 1.14; on `7452aac` 535 in
  258.9 s (259.7 s wall), 925 MiB, load 1.80 to 2.01;
- jplib's suite without the SEC modules, `-m "not cython"`, 1,382 passed, 14 skipped and
  13 deselected, in 650.6 s (654.1 s wall), its peak 2,820 MiB, load 1.93 to 1.40;
- the conventions' `Endowment_JP_SEC` cases, 32 passed and 1 skipped (no
  notes-orientation companion cells), in 11.2 s; on Python 3.11.18 (a venv) the same, the
  twins agreeing with S bit for bit, at rtol 0 and atol 0, in all 146,804 values S caches
  on its nine points, on both Pythons;
- `doccheck.py`, 569 pages and 0 warnings or errors, in 248.8 s, its peak 1,507 MiB, load
  0.76 to 1.96;
- `gen_sec_fingerprint.py Endowment_JP_SEC`, 5.2 s, its peak 423 MiB.
- *Cold chains,* on a model just read, at the longest frame `proj_len()` admits (*Review and
  rework*, item 4): the 養老 cell's 60-year term from issue at 6, `term_y_max` from
  `issue_age_min`, on the mortality table carried to age 65, 720 months issued now and 840
  issued 120 months on, and the 学資 cell's 264 and 384, by modelx's stack trace. A cold
  `net_cf` in the last month runs 9 cells deeper than one a month back to `t_entry()`, 728
  deep at `t = 839`; `pols_if_at(t, "BEF_NB")` 7; `pols_if_pay` and `pols_wv` 5; and
  `pols_if_pay_at(t, "BEF_NB")` and `pols_wv_at(t, "BEF_NB")` 6. `loan_pp` at the last
  anniversary runs 8 deeper than one a year back to `anniv_first()` on the 養老 cell, 68
  deep at 60, and 9 on the 学資 one, 31 deep at 22; the test allows 12. `Endowment_JP_S`'s
  cold `net_cf` runs 2,165 deep on the 60-year cover and 1,085 on a 30-year point (§6.4).
  On the E step's 660 and 780 months, measured again, every overhead is the same, so the
  "5 or 6", "6 or 7" and 10 this record first gave for `pols_wv`, `pols_wv_at` and
  `loan_pp` are corrected; S's ran 1,985 deep there.

**Gate.** Every item of the brief's, on `7452aac`; and on `0f02ca3`, whose tree differs
from it in `test_endowment_jp_sec.py` alone, which no other item reads, the module by
default and on the full grid, and the two `--check`s for `Endowment_JP_SEC`, again:
- The module by default and on the full grid with docutils required, and jplib's suite
  without the SEC modules, the conventions with `Endowment_JP_SEC` registered among it, as
  *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC` and `Medical_JP_SEC`: each
  "the generated files are current" and "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and uklib's harnesses agree outside the product specs,
  149 statements compared, 77 and 76 set aside; uslib's and jplib's, 149 compared, 77 and
  46 set aside.
- `doccheck.py` 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the
  four pages it wrote and the index it changed; `md_lint.py` over jplib 0.
- The names search, as *Departures*, item 11.

**The W1 probe** (§4, *Decided at the reviews of M10, M4 and Term's pool*, item 1). Every
Reference Endowment's points read, `Data`'s horizon among them, at NaN, +inf and −inf, on a
model read for the setting, every committed point projected and its reports and checks
read (a probe of the builder's, adapted from WholeLife's): each point refused, raising,
failing a check, or every check True with every report the shipped model's, bit for bit, or
not; 60 settings. Before the refusals, on the 24 points; what breaks the rule in bold, as
the coordinator worded it at the review, a Reference any point reads (*Review and rework*,
item 5). The endowment cell's bounds are read by its 14 points (1, 6 to 12, 18 to 23), the
education cell's by its 10 (2 to 5, 13 to 17, 24), and the dynamic surrender's two by its
2 (6, 18); the other points read none of them:

| Reference | NaN | +inf | −inf |
|---|---|---|---|
| `issue_age_min` | **bounds nothing, 14**; no number changes, 10 | **`OverflowError` from the message's `int()`, 14**; no number changes, 10 | **bounds nothing, 14**; no number changes, 10 |
| `issue_age_max` | **bounds nothing, 14**; no number changes, 10 | **bounds nothing, 14**; no number changes, 10 | **`OverflowError` from the message's `int()`, 14**; no number changes, 10 |
| `term_y_min` | **bounds nothing, 14**; no number changes, 10 | **`OverflowError` from the message's `int()`, 14**; no number changes, 10 | **bounds nothing, 14**; no number changes, 10 |
| `term_y_max` | **bounds nothing, 14**; no number changes, 10 | **bounds nothing, 14**; no number changes, 10 | **`OverflowError` from the message's `int()`, 14**; no number changes, 10 |
| `child_age_max` | **bounds nothing, 10**; no number changes, 14 | **bounds nothing, 10**; no number changes, 14 | **`OverflowError` from the message's `int()`, 10**; no number changes, 14 |
| `ph_age_min` | **bounds nothing, 10**; no number changes, 14 | **`OverflowError` from the message's `int()`, 10**; no number changes, 14 | **bounds nothing, 10**; no number changes, 14 |
| `ph_age_max` | **bounds nothing, 10**; no number changes, 14 | **bounds nothing, 10**; no number changes, 14 | **`OverflowError` from the message's `int()`, 10**; no number changes, 14 |
| `i_loan` | refused by name, 24 | refused by name, 24 | refused by name, 24 |
| `i_loan_max` | **refused in words that blame `i_loan`, 6** (8, 9, 20 to 23); no number changes, 18 | **bounds nothing, 6**; no number changes, 18 | **refused in words that blame `i_loan`, 6**; no number changes, 18 |
| `dyn_lapse_beta` | refused by name, 2 (6, 18); **no number changes, 22** | refused by name, 2; **no number changes, 22** | refused by name, 2; **no number changes, 22** |
| `dyn_lapse_cap` | refused by name, 2; **no number changes, 22** | refused by name, 2; **no number changes, 22** | refused by name, 2; **no number changes, 22** |
| `expense_acq` | `check_net_cf` False, 24 | `check_net_cf` False, 24 | `check_net_cf` False, 24 |
| `expense_maint` | `check_net_cf` False, 24 | `check_net_cf` False, 24 | `check_net_cf` False, 24 |
| `expense_claim` | `check_net_cf` False, 24 | `check_net_cf` False, 24 | `check_net_cf` False, 24 |
| `inflation_rate` | `check_net_cf` False, 21; no number changes, 3 (12, 18, 21) | the same | the same |
| `comm_init_rate` | `check_net_cf` False, 24 | `check_net_cf` False, 24 | `check_net_cf` False, 24 |
| `comm_renewal_rate` | `check_net_cf` False, 19; no number changes, 5 (12, 14, 15, 17, 19) | the same | the same |
| `roll_fwd_tol` | `check_pols_roll_fwd` False, 24 | **every check True, 24** | `check_pols_roll_fwd` False, 24 |
| `val_tol` | the five value and cash flow checks False, 24 | **every check True, 24** | the five value and cash flow checks False, 24 |
| `Data.future_horizon_mth` | refused by name as the table is read, 24 | the same | the same |

Against the rule: the seven bounds, which only refusals read, bounding nothing at NaN and
at one infinity and raising `OverflowError` from the message's `int()` at the other, on
their cell's points; `i_loan_max`, read by the domain refusal alone, refusing at NaN and
−inf in words that blame `i_loan` and bounding nothing at +inf; and the two tolerances at
+inf, every check True on every point whatever it compares. Every other Reference every
point reads was refused by name on every point (`i_loan`, the horizon) or failed
`check_net_cf` on each point it reached: the three expenses and the initial commission on
all 24, the renewal commission on all but the five past their premiums (12, 14, 15, 17,
19), and the inflation on all but the three whose frames end within a year (12, 18, 21),
where the factor is 1 at any rate. The dynamic surrender's two were refused on the two
points that read them and accepted on the 22 that read neither, the form the review found
the stream's third (its finding 5).

After, with the rework: `proj_len()` refuses, first, on every point, each of the thirteen
not finite by name, `if not x - x == 0.0`, the message `point_id …: {ref} must be a
finite number, not {float(x)}`: the E step's ten, and `i_loan`, `dyn_lapse_beta` and
`dyn_lapse_cap`, which the rework moved there from after the frame's other refusals and
from the two points that read the clamp (*Review and rework*, item 5); and the four value
checks read `proj_len()` first, as the two over the months do through their range. The
probe again, on `3ead58e`: each of the 39 settings refused by name on all 24 points; every
other row as before, no number moving on a point the frame accepts. The tests:
`NONFINITE_DOMAINS`, the thirteen, each message whole and each check refused under a
tolerance, by default one value of each (`NONFINITE_CORE`: the bound at the value it broke
at, NaN, +inf or −inf in turn, `i_loan`, `i_loan_max` and `dyn_lapse_beta` at +inf,
`dyn_lapse_cap` at NaN and the tolerances at +inf) and every value on the full grid, each
on the extract labelled otherwise than by position, its first point issued at 5, below
`issue_age_min`, so that each Reference's refusal is held before any other; and
`test_a_value_no_point_refuses_fails_a_check_or_changes_no_number`, the six References no
point refuses (`HELD_NONFINITE`), `check_net_cf` False on each point it reaches and every
report the shipped model's elsewhere, NaN by default and both infinities on the full grid.
The horizon's test takes its three values.

**Faults.** Each fault was injected into a scratch copy of the repository's tools and jplib,
the worktree never touched, one at a time, by a script of the builder's, and each run was
held to the default run's tests meant to catch it, without `JPLIB_SEC_FULL`, stopping at the
first failure; on the unchanged copy the module's default run and the conventions'
`Endowment_JP_SEC` cases pass. 96 were injected. On the final tree 94 are caught by the
tests meant to catch them, one more on Python 3.11 alone, which the rework's order test
catches on 3.13 too, and one is equivalent at stage E:
- *An opening column ignored* (7): the waived strand opened at 0, `pols_wv_init` ignored (T2
  at point 2's month 35); the year's APL advance dropped from the balance entering month 0,
  and the year-opening balance read as month 0's (T2 at point 8's month 186); `policy_count`
  ignored, the paying strand opened at 1 (T2 at point 1's month 1); `i_cv`, `alpha` and
  `i_std` each read as S's Reference (the basis test).
- *History recomputed from References* (3): the balance recompounded from issue at today's
  rate (the K14 balance test: ¥63,558.58 at today's 2.40% where the ¥74,217.79 carried, made
  at 4%, is due); an anniversary valuation's month-0 APL advance taken as history (T2 at
  variant 13's month 12); the balance's roll started at `d0`, not `anniv_first()` (T2 at
  186).
- *A contractual test on the wrong clock* (15): the premium, maturity and lapse-table
  months, the staged benefits' and the surrender's elapsed month, renewal commission's
  months and acquisition at `t = 0` on the count in force, S's form, each on `t`, and the
  surrender value read at `t + 1` (T2 at point 1's month 1); the waiver's premium term and
  the death benefit's anniversary on `t` (T2 at point 2's month 35); the APL's default
  months on `t` (T2 at 186); `result_val` from issue (T2 at point 1's month 12); expense
  inflation on the policy clock (the inflation test); the policy clock by recursion (the
  closed-form test); a cell reading two months ahead, and one called at a negative month
  (T3's reach test).
- *A bound first* (7): the insured's and the 契約者's mortality caps, the surrender cap, the
  waived strand's, the default cap, and the dynamic clamp's two floors (the NaN-cap test).
- *A refusal removed, off by one or too strict* (30): each of the ten W1 refusals dropped
  (the not-finite test, its Reference's default case); the issue age's lower bound removed
  (T5's points not issued) and off by one (the edges test, its 養老 issue age of 6 refused);
  the child's age, the 契約者's lower age and the term's lower bound removed (T5's points not
  issued); the insured's cover and the 契約者's premium term past the mortality table unchecked
  (their test, another error where the frame's refusal is due); a cover ended at the
  valuation date accepted (the past-cover test); the issue draw's and the APL advance's
  history unchecked (T5's histories); the loan rate's ceiling refused at the ceiling (the
  floor test, its 8%); `i_loan` held finite only where a balance can arise, and the dynamic
  factor's beta unchecked (the domain test); `Data` accepting a waived count on the
  endowment cell and without the waiver, two balances apart on an anniversary, the waiver on
  the endowment cell, and maturity ages the contract does not write (T5's malformed rows),
  and a horizon not finite (the horizon's test); and `Data` refusing a paying count of 0, a
  state S reaches, and a first-year balance on a point that drew at issue (the edges test,
  the latter the committed point 22 refused as the table is read).
- *A chain* (3): the paying and the waived strands two cells a month (the cold-chain test,
  `net_cf(779)` 1,326 and 1,325 cells deep where 671 are allowed); a refusal formatted
  inside the balance's chain (the refusal scan).
- *The count* (7): the waived strand dropped from `pols_if` (T2 at 35); the roll-forward's
  tolerance unscaled, and scaled by the paying strand alone, and the cash flow statement's
  unscaled by the count (ten billion policies); maintenance on whole policies (T4's
  scaling); `result_pols` without the new business (its test); new business counted at an
  in-force point's entry (T2 at point 1's month 1).
- *Outside cover* (5): the guards of the deaths, the surrenders and the 契約者's decrement
  removed (T3, rates read before issue on point 1 a year on); the claims' guard removed (the
  outside-cover test: `duration` read outside cover on points 16, 20 and 23, and the 学資
  anchor issued 13 months on raising at attained age −1); the dynamic factor's guard removed
  (the outside-cover test, at (17, 1)).
- *The rest* (15): a docstring on the issue clock and a cell the symbol map leaves out (the
  docstring test); a currency sign printed and the block summed plainly (the runner tests);
  a cell reading a generator column (the extract test); the committed table stale by 1e-9 of
  a count (T6); C4's also short of the waived strand's `AFT_DECR` (its test); the death
  benefit's floor removed (the floor test); a check passing NaN (the NaN-residual test); a
  value check not reading `proj_len()` first (the not-finite test, under `roll_fwd_tol`);
  the survival products taken in another order, the claims' total and the annuity's terms
  added left to right (T1, 188, 28 and 155 places); M22's finite-base raise dropped, and the
  claims' total in another order (*below*).
- *The product's own* (4): the waived strand's surrender multiplier ignored (T2 at point 5's
  month 250); the waived share ignored (T2 at point 4's month 132); the 契約者's decrement run
  past 払込満了 (T2 at point 2's month 35); the refund limb read without the balance (T2 at
  variant 11's month 13).

The first run, of 94, caught 89. It missed five:
- *The claims' guard removed* was held to T3 alone, whose core rows read no rate there. The
  outside-cover test, which the script had left out of its run, catches it.
- *The dynamic factor's guard removed* passed the default run and failed the full grid, at
  variants 12 and 17 issued a month on, the multiplier at `t = proj_len()` 1.78 and 3.0
  where 1 is due: on every core row and committed point it is at its floor of 1 there
  anyway. (17, 1) joined the core futures, and the default run catches it.
- *C4's also short of the waived strand's `AFT_DECR`* passed its test, which read the caches
  after running the also, where `pols_if_at` at `AFT_DECR` had asked each strand's. The test
  now derives the codes each cell of a code takes in modelx, the cells read from the space,
  and runs the also on a stand-in of each point (`_Asked`), which records what the also
  itself asks: exactly every code in every month, and the total. It catches it.
- *M22's finite-base raise dropped* is equivalent at stage E: Python's `**` raises
  `OverflowError` itself for a finite base, so the raise, kept for the compiled model, whose
  C power gives an infinity, is unreachable in modelx. The power test's docstring says so;
  from the C step the compiled refusal test holds it, as M4's caught it on a build.
- *The claims' total in another order*, `DEATH` added last, is caught on Python 3.11 by T1,
  5 places on point 4, where `sum` adds left to right, as CI's 3.11 legs run it, and passed
  on 3.13, where `sum` compensates: in each of the 24 committed points' 4,753 months, every
  order of the five kinds sums to the same bits, at most four nonzero together. On the six
  months where four are nonzero, `DEATH` and `PH_DEATH` scaled over a grid of 300 by 300
  magnitudes, 540,000 sums, parted the fault's order from S's in one, `DEATH` about 1e-32
  of the total. The builder found no accepted input reaching it, and the review found one
  (its finding 2): S point 4's twin on a staged schedule paying 4.7e-36 of the sum
  assured, every check True, on which the two orders part in the last bit of `claims(0)`,
  904.3104256291856 in S's and …857 with `DEATH` last. The rework's order test holds that
  row, and catches the fault on 3.13 too (*The rework's faults*; *Carried*).

The two tests' changes were folded into the enhancement commit. The compensation's two
faults, the claims' total and the annuity's terms added left to right, were added after the
first run. All 96 then ran on the final tree, after the baseline: 94 caught, each of the
first run's 89 by the test that caught it then; M22's raise passing, as above, and the
claims' order passing on 3.13 and caught on 3.11 again.

*The rework's faults*, each into a scratch copy of the tree, one at a time, by a script of
the builder's, each run held to the default run's tests meant to catch it, stopping at the
first failure, on `3ead58e`, after a baseline run of the 36 cases they select by default,
all passing; 18, every one caught, one on the full grid alone:
- the review's eight missed, each by default: F1 to F4 and F45, each floor of a value at 0
  put back in S's order, bound first, by its `NAN_CAPS` row, F45 first by `cv_at_m`'s row,
  whose surrender claim it floors, and by its own; F5, the year's APL advance rebuilt from
  today's default rate, by `HISTORY`'s advance 0.9 of a cent past the premium, accepted,
  and by the K14 balance test, ¥51,422.41 where ¥52,535.33 is carried; F6, the draw at
  issue rebuilt as the elected share of today's value, by `HISTORY`'s accepted draws, the
  one below the share among them; F24, `DEATH` added last, by the order test on 3.13;
- the review's two caught on the full grid alone: F11, an issue-age bound compared before
  the W1 refusals, now by default, the not-finite test's point not issued refused first
  (`issue_age_max at infinity`); F12, `issue_age_min`'s W1 refusal narrowed to NaN, still
  on the full grid alone (`issue_age_min at infinity`), its default case being NaN;
- the rework's own, each by default: `dyn_lapse_beta`'s and `dyn_lapse_cap`'s W1 refusals
  dropped, each by its `NONFINITE_CORE` case; the two refused on the dynamic points alone,
  the form before the rework, by `dyn_lapse_beta at infinity`; `dyn_lapse_beta`'s refusal
  after the frame's other refusals, and `i_loan`'s, where it stood, each by its core case,
  the point not issued refused first; `i_loan`'s not-finite refusal dropped, by `i_loan at
  infinity`; `i_loan`'s range held on every point, by `REFERENCES`' float below 0, a point
  that can hold no balance refused; and the paying strand two cells a month, by the
  cold-chain test's 840-month row, `net_cf(839)` 1,446 cells deep where 731 are allowed.

**Carried into the C step and after.**
- *The C step's notes stand* (§6.4, *C*): the tables as arrays, the codes, the decoded
  columns, Neumaier's total for the claims (a left-to-right total parts from S's `sum` in
  51 months of the nine twins, §6.4's count on S's points, and in 26 of the other fifteen
  committed points') and for `annuity_due` and `edu_epv`; `i` a basis code; `implied_rate`,
  `henreiritsu`, `policy_id` and `pols_if_at` never reached.
- *The claims' total's order shows on an accepted input* (the review's finding 2): on the
  order test's row, S point 4's twin in force at 35 on a staged schedule paying 4.7e-36 of
  the sum assured at `k = 3` (`TINY_ROW`, made in the test from a copy of the tables), two
  kinds near 4.7e-30 beside `DEATH` and `LAPSE` in month 0 make S's order and `DEATH` last
  part in the last bit under a compensated sum (*Faults*). On the committed points no order
  shows.
  The C step's Neumaier total is held on this row, which M6 takes as a derived row; on
  Python 3.11 T1 holds the order too.
- *The 契約者 cells raise on the endowment cell* (*Departures*, item 5): the compiled model
  must raise there, by a constant message, or the rules test's exemption must be met
  another way; C4 compares raise with raise.
- *The death benefit's floor binds at the 8% ceiling* (*Departures*, item 2): where it
  binds is held by the floor test's row, which C4 should take as a `derived_refs` row under
  `i_loan` 0.08, or by the test as it stands; its order, value first, by `NAN_CAPS`' death
  claim row, as each of the five floors' by its own (*Review and rework*, item 3). The
  compiled model's floors want their order held as these rows hold it here.
- *The floor test, the history tests' S runs, the balance at another loan rate and default
  multiplier, and the order test* build their rows in the test, from S under References of
  their own or from a copy of the tables; the C step's compiled comparison will want them
  as `derived_refs` rows, as M3's *Carried* list says of WholeLife's.
- *The stack test inherits `_longest_rows`* (the review's finding 4): the 養老 rows run 720
  and 840 months on the mortality table carried to age 65, the longest frame `proj_len()`
  admits, whose term §6.4 sizes the C step's caches from, `t` to 842; their cold depths
  are under *Measured*, `net_cf(839)` 728 deep.
- *The fingerprint* holds the 24 committed points; C2 asks it before anything else changes.
- *C4's also test asks each cell of a code by the names of `TIMINGS` and `KINDS`*, S's
  strings at stage E, and takes as a cell's codes those it does not refuse. At EC a timing
  and a kind share ints, so a count would take `DEATH`'s 0 as `BEF_NB`: the test must ask
  by code, over the caches' inner width, as WholeLife's does.
- *The W1 refusals' messages* print `float(x)`, so a compiled model, raising on each int
  Reference as it is set, needs `UNHELD`'s split as WholeLife's C step made it: the seven
  bounds are ints, and `i_loan`, `i_loan_max`, `dyn_lapse_beta`, `dyn_lapse_cap` and the
  two tolerances floats, which `proj_len()` refuses by name.
- *S's defects* (*Departures*, item 9) wait for the owner's decision on S; a fix moves the
  twins and the splice together.

**Review and rework.** The review, at `0f02ca3`, re-ran the gate and moved no number: the
nine twins against S in every cell S caches, 146,804 values bit for bit; the derived rows'
counts and balances re-derived by hand from the tables, bit for bit but for the ulp of
pandas' default CSV parse; the splice from ten restated months of its own at rtol 0; K14 at
4% by hand; the W1 probe, as *After*; J6, 100.4 s by default and 264.6 s on the full grid.
Of the eight points put to it: Endowment's form for a Reference some points read is sound,
but the model held two forms and the stream three; the floor binds at 8%, S's own death
benefit on variant 13 there ¥−351,996.32 at month 300, so the domain and the test stay;
the two instants are K14's, and §6.4 should be rewritten to them; an accepted row shows the
claims' total's order on 3.13; M22's finite-base half, no companion, the endowment cell's
契約者 cells and cover are confirmed, but the cold-chain test stopped at 780 months where
`proj_len()` admits 840. It found six findings, none in the numbers, and injected 26
faults: 15 caught by default, 2 more on the full grid alone (F11, F12), 8 missed (F1 to F6,
F24, F45) and 1 equivalent (F36). The coordinator decided each, and the rework answers them
in `35e0d22` (findings 1 to 4, tests and prose alone) and `3ead58e` (finding 5, the
model's refusals with their tests and prose), on `0f02ca3`, landed as built with the
first three, by fast-forward. No number moved: the fingerprint is reproduced, and the
twins, T1 and the splice hold as before.

1. *History read and not rebuilt* (finding 1). `HISTORY`'s four accepted cases assert the
   balance the point carries, by value: `loan_pp(d0)` the year-opening column,
   `loan_pp(anniv_first())` the entry column a year on at today's `i_loan`, and the month-0
   death benefit the sum assured less the first. On the draw below the elected share
   (point 22) the balance is ¥25,138.88 through the first year, where the share of today's
   value is ¥50,138.88, and the death benefit ¥4,974,861.12; on the advance of the premium
   (point 20), ¥181,140.01, the balance a year on is ¥207,351.13, where today's default rate
   advances ¥1,086.84. The K14 balance test's APL row is read from S at twice the default
   multiplier as well as at 4% (`HISTORY_MULT`) and projected at the shipped one: the
   advance in the balance, ¥2,173.68, is not today's ¥1,086.84, and the balance a year on
   is ¥52,535.33, where the year's advance made again at today's rate gives ¥51,422.41. F5
   and F6 are caught by default.
2. *The claims' total's order on 3.13* (finding 2).
   `test_the_claims_total_is_s_sum_in_s_order_where_the_order_shows` takes the review's
   row, S point 4's twin in force at 35 on the `tiny` schedule, `staged_0_1` with its
   `k = 3` payment at 4.7387729453712844e-36 of the sum assured (`TINY_SHARE`, `TINY_ROW`),
   made in the test from a copy of the tables: `proj_len()` 229 and every check True; in
   month 0 `STAGED` and `PH_DEATH` each below 1e-29 and `MATURITY` 0, asserted, and a
   compensated sum of the kinds with `DEATH` last parting from one in S's order, asserted;
   `claims(t)` is `sum` over the kinds in S's order, bit for bit, in every month. It passes
   on 3.13 and 3.11 and catches F24 on 3.13. *Faults* and *Carried* are corrected: the
   order shows on an accepted input, and the C step's Neumaier total is held on this row,
   which M6 takes as a derived row.
3. *The floors' order* (finding 3). `NAN_CAPS` sends a NaN to each of the five floors of a
   value at 0, each through the cell that feeds it on a point without the dynamic
   surrender, whose counts stay finite: the death claim's, `max(DB, 0) D`, through the
   balance at an anniversary on S point 1's twin, asking `death_ben_pp(0)` and the claim in
   months 0 and 359, `pols_death(0)` finite; `cv_pp`'s through `pol_val_pp`, asking
   `surr_val_pp(1)` and `cv_pp` at 1 and 29; `cv_at_m`'s through `pol_val_at_m`, asking
   `cv_at_m(1)` and the surrender claim in month 0, `pols_lapse(0)` finite; the surrender
   claim's, `max(CV(u) − L, 0) Sr`, through `cv_at_m`, asking the claim in months 0 and
   358; and the APL's room, `max(CV(k + 1) − L(k), 0)`, through the balance on S point 8's
   twin, where the advance's cap, written premium first, reads a NaN room as no bound, so
   that the advance at anniversary 0 must be the premium times the default rate, where a
   room floored bound first would be 0. The dynamic clamp's row asks the factor and the
   rate alone, where it asked the surrender claim too, which its NaN surrenders made NaN
   whatever the floor. F1 to F4 and F45 are caught; the comment and the docstring say so,
   and *Carried* holds the death floor's order by its row and its binding by the floor
   test's. `model-sec.md`'s table of departures adds `apl_advance_py` to the floors' row.
4. *The longest frame* (finding 4). `LONGEST_TERM` is 60, `term_y_max` from
   `issue_age_min`, on the mortality table carried on (`_extended`), so the 養老 rows run 720
   and 840 months, the longest `proj_len()` admits, the 840-month row by default; the
   comments, the docstrings, the page and *Measured* say so, with the cold depths, which
   M6's stack test inherits (*Carried*).
5. *One form, §4's rule* (finding 5). A Reference any point reads, every point or some, is
   refused by name on every point when it is not a finite number, first in `proj_len()`,
   in W1's shape, `float(x)` in the message: `i_loan`'s refusal moves there from after the
   frame's other refusals, and `dyn_lapse_beta`'s and `dyn_lapse_cap`'s from the two points
   with the dynamic surrender. Unrefused, on the committed points, a cap of NaN or +inf
   changes no number, read as no cap, and a beta not finite or a cap of −inf fails the
   roll-forward and `check_net_cf` on points 6 and 18; where the value passes the premiums
   paid the clamp absorbs an infinite beta at the cap or the floor (a probe of the
   builder's, the two refusals dropped). `i_loan`'s range stays on the points that read it
   as a rate, those that can hold a balance. `NONFINITE_DOMAINS` takes the three, thirteen
   References and 39 cases, 13 by default; `REFERENCES` keeps `i_loan`'s four range cases
   and the clamp's two at 1, 6 cases, 2 by default, every other point projected; the
   not-finite test reads the extract with its first point issued at 5, below
   `issue_age_min`, so that each refusal is held first (F11 now caught by default). The W1
   probe's table and *After*, *Departures*, item 1, and `UNHELD`'s split in *Carried* are
   brought to the rule; the docstring and the page say it. WholeLife's `i_loan_max`,
   decided at M4, is carried to the Close, M19, and WholeLife is untouched.
6. *The builder's three questions.* Endowment's form stands, as item 5; the 8% domain and
   the real-input floor test stay, the floors' order now held by item 3; and WholeLife's
   two instants stand, §6.4's text rewritten to them as this record landed (finding 6), the
   builder leaving the plan untouched.

*The rework's faults* are under *Faults*: 18, every one caught, F12 on the full grid alone.

*J6.* By default the rework adds the order test, five `NAN_CAPS` rows and three
`NONFINITE_CORE` cases, and takes nine refusals from `REFERENCES` to `NONFINITE_DOMAINS`:
262 pass by default, as before, in 100.5 s, and 279 skip.

*The rework's gate*, on `3ead58e`, the final tree, `git rebase claude/sharp-galileo-4xqc1l`
first finding the branch up to date; one run of the builder's at a time, beside another
stream's builder, the 1-minute load 1.4 to 2.3:
- The module by default: 262 passed and 279 skipped in 99.9 s (100.5 s wall), its peak 744
  MiB, the load 1.37 to 2.03: within J6's five minutes. On the full grid,
  `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 541 passed in 256.0 s (256.6 s wall), its
  peak 854 MiB, the load 1.87 to 2.29.
- The conventions' `Endowment_JP_SEC` cases, 32 passed and 1 skipped, on Python 3.13.18
  (12.8 s wall, peak 671 MiB) and on 3.11.18 in the venv (12.6 s wall, 645 MiB). The
  reworked tests by default on 3.11, the order test among them: 37 passed and 32 skipped.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC` and `Medical_JP_SEC`: each
  "the generated files are current" and "reproduces its fingerprint"; nothing refrozen.
- `check_sec_harness.py`: uslib's and uklib's harnesses agree outside the product specs,
  149 statements compared, 77 and 76 set aside; uslib's and jplib's, 149 compared, 77 and
  46 set aside.
- `md_lint.py` over jplib 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0
  files; `doccheck.py`, 569 pages and 0 warnings or errors, in 226.4 s wall, its peak
  1,504 MiB, the load 1.81 to 2.01.
- The W1 probe again, as *After*, in 90.7 s.
- No CSV changed, so no names search was due.
- At landing, `3ead58e` fast-forwarded onto `claude/sharp-galileo-4xqc1l`:
  `check_sec_harness.py`, 149 statements compared, 77 and 46 set aside;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the five jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0; jplib's
  tests collected, 4,516; the module by default, 262 passed and 279 skipped, in 98 s;
  `doccheck.py` 569 pages, 0 warnings or errors, in 233 s; the product's five CSVs searched
  case-insensitively, NFKC-folded, for the six carriers `sources.md` cites and their
  products and options, 47 terms, no hit; each commit's trailers present.

#### Record — M6, done 2026-12-07

Built in two commits on `jp-sec/savings`, after the Phase 1 fingerprint, which M5 froze
before its C step, as J2 and §6.4 ask: the C step (`84e8160`) and its docs with C6
(`e4d6b4e`), on `a56407d`, M11's record. The committed table did not change, so no refreeze
commit came first. The branch base did not move during the work: `git rebase
claude/sharp-galileo-4xqc1l` before the gate found the branch up to date, and the gate ran
on the tree as committed, its tests on the first commit's files before it was made. The
build stopped once, at a restart of the machine, and resumed from the tree as it stood; 47
faults were injected, all caught on the final tree, one only once it was put where its rule
reaches (*Faults*). The review's rework added two commits on `e4d6b4e`, `efdf168` and
`f1c29c5`, the base still `a56407d` (*Review and rework*): the staged schedule's sums now
run in S's order, the order of the table's rows, which E's did not keep either, and the
default rate refuses an anniversary before issue, where E raised. No shipped number moved,
and the fingerprint is reproduced. The four landed as built, by fast-forward.

| Step | Commits |
|---|---|
| The C step | `84e8160` |
| Its docs, with C6 | `e4d6b4e` |
| The review's rework, findings 1 and 2, the model's changes | `efdf168` (first `2d674aa`) |
| Its findings 3 to 6, the page, a test's reason and the workflow's comment | `f1c29c5` (first `ab52f84`) |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
WholeLife's did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a
page at stage EC to `python build_sec_cy.py endowment`. The second commit adds C6 and
`index.md`'s line, text that no test but `doccheck.py` reads.

**What exists now.**
- *`Endowment_JP_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 128 cells, keyed by `idx`: stage E's 124 but `benefit_schedule` and
    `implied_rate`, and `point_id`, the decoded `is_education`, `sex_code`, `ph_sex_code`
    and `schedule_code`, and `basis_rate(b)`, the rate of a basis code.
  - 118 compile to `bint`, `long long` or `double`, the six checks among them. The ten that
    stay Python are `model_point`, the label accessors `policy_id`, `cell`, `sex`,
    `schedule_id` and `dividend_type`, each `str`, `ph_sex`, an object, being NaN on the
    endowment cell, and the three reports.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds `DEATH`
    0, `STAGED` 1, `MATURITY` 2, `LAPSE` 3 and `PH_DEATH` 4, and `ALL` 5, the total, which S
    spelt `claims(t)`; bases `I_CV` 0 and `I_STD` 1, which the five value cells of a rate,
    `endow_epv`, `annuity_due`, `edu_epv`, `prem_net_level_at` and `pol_val_at`, take where
    S's took the rate, reading it through `basis_rate`.
  - The contract's bounds are int References, compiled `long long`: `issue_age_min` 6,
    `issue_age_max` 75, `term_y_min` 10, `term_y_max` 60, `child_age_max` 12, `ph_age_min`
    18 and `ph_age_max` 65, and `Data`'s `future_horizon_mth` 120, as the codes are. Every
    other Reference, the rates, the expenses, `i_loan_max`, the dynamic surrender's two
    parameters and the two tolerances among them, stays a float, compiled `double`.
  - `Data` has 45 cells: the four readers, `input_dir`, the schedule's check
    `schedule_last`, and 39 others, which its docstring tables: 28 int64 or float64 vectors
    by point, the four decodes, the module flags, the count, the duration, the basis fixed
    at issue and the opening state among them; the mortality table `[sex, age]`, padded from
    age 0 and as wide as its last age and one, with its first and last ages; the lapse and
    default rates by policy year, padded at year 0, with the last year; the staged
    schedules' payments and running totals `[schedule, k]`, a row of 0 for none first, as
    wide as the last anniversary a schedule pays at and one, 21 as shipped, with that
    anniversary; and each schedule's anniversaries in the order of its rows,
    `benefit_k_array` `[schedule, j]`, as wide as the schedule naming the most payments, 6
    as shipped, 0 past a schedule's own, with their number, `benefit_count` `[schedule]`
    (*Review and rework*, item 1).
  - A compiled `Projection` ItemSpace is 791,624 bytes: the 42 caches of `t`, values and
    flags, hold 623,080 of it, and the survival cache, 135 by 61, 98,820.
- *Beside the model:*
  - `sample_sec.py`, which runs the three reports and the six checks on every committed
    point, then `model_point`, the labels and `point_id`, each count at every timing and the
    claims at every kind and in total in every month of the frame and the month after it,
    `basis_rate` and `prem_net_level_at` at each basis, and `henreiritsu`, which no cell
    reads; its recursion limit 6,000, four times the export's measured 1,467, rounded up to
    the thousand;
  - `spec_sec.py`: `t` 842, `(t, timing)` and `(t, kind)` 842 × 6, `u` 721, `k` 61, `b` 2,
    `(k, b)` 61 × 2, `(z, b)` 136 × 2, `(sx, z)` 2 × 135 and `(z, k)` 135 × 61, each derived
    in its comment from `issue_age_max`, `term_y_max` and `future_horizon_mth`, and held
    there by a test;
  - `run_sec.py`'s docstring saying the model compiles; `--cython` and `--build` were there
    from M5, whose runner stopped, saying the model had no sample;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's codes, examples, departures and tests brought to stage EC, its block over the
    positions of the table's rows (*Review and rework*, item 3); the model's package
    docstring likewise, its example at `Projection[9]`.
- *Tests.* The module collects 587, 570 without the compile tests, where M5 left 541.
  - A representation section, 13 tests, 19 cases, before the fingerprint: the sums' guard
    and its test; `claims(t, ALL)` against `_neumaier` of its row's own five kinds by
    `float.hex` in every month of the frame and the month after, a plain sum shown parting,
    and against S's `claims(t)` on the twins behind the guard; the annuity-due and the 学資
    EPV against `_neumaier` of their own terms on every value, and against S's `sum` on the
    twins behind the guard; every decode on every value, the schedule's anniversaries in
    the order of its rows among them; `ph_sex` reading the blank where S raises, the 契約者
    cells raising by S's message; the NaN padding and each padded array's one reader, at
    both ends, on an extract, the default rate refusing an anniversary before issue there;
    the vectors' dtypes against the docstring's table; the docstring table's shapes and
    sources and the *Codes* table's values; every parameterless cell a Python number; the
    spec's sizes and the sample's limit against their comments; the runner's rebuild; and a
    label the vectors cannot hold and a code no cell takes, five cases. The all-total and
    the sums take the core by default and the rest with the full grid.
  - A compiled section, 14 tests marked `cython`, 17 cases, after the fingerprint: C4 on the
    splice grid in chunks, at the contract's extremes a row at a time, where each cap and
    the death benefit's floor bind, on the history tests' rows under their own References,
    the schedule read out of order among them, on float keys and on assumption tables past
    the contract, every comparison passing `_endowment_c4_also`; each 2-D cache unpickled
    through a temporary of its own shape, read from the generated C; the checks on four
    inputs that make a residual NaN; a NaN sent through each bound and floor and each
    check's residual, and −0.0 through each floor and +inf through the clamp (`ZERO_CAPS`);
    the refusals message for message, the compiled-only `IndexError`s, `default_rate_py(-1)`
    and `apl_advance_py(-1)` among them, the `idx` edges and the int References set as the
    compiled model cannot hold them (`UNHELD`); each chain head cold on a thread of 1 MiB
    and on the main thread, at the longest cover of each shape; a Reference set late; and
    the runner compiled, and its refusal of a directory with no build. With C3, C4 and the
    release of `test_compiled_conventions_jp.py`, the `endowment` shard runs 20.
  - With no compiler: each floor and the dynamic clamp S's own at −0.0 and +inf, six cases
    (`ZERO_CAPS`, below); the also's codes, asked in modelx over the caches' one inner
    width, 0 to 5, row by row on the committed points and the splice grid, in place of stage
    E's also test (`test_the_c4_comparisons_ask_every_code_on_every_row`); the runner's stop
    outside a library in place of its stop at stage E. The order test holds the claims'
    total on `TINY_ROW` to `_neumaier` in S's order on every Python, and to S's `sum` behind
    the guard. T5 gains an int-written `i_loan`, and `NOT_HELD` its cases; each refusal of
    the frame names its point's label on an extract, `point_id()` read inside the refusal.
    The rework adds the staged schedule read out of order where its order shows,
    `test_a_schedule_read_out_of_order_is_summed_in_s_order`, and read in reverse,
    `test_the_schedule_read_in_reverse_is_s_order`, each against S read the same way, the
    second in place of the out-of-order test's schedule case (*Review and rework*, item 1).
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_endowment_twin_args`, S's `claims(t, None)` to
    `ALL`, `mort_rate_at_age(sx, z)`'s text sex to its row, the five value cells' rate to
    `I_CV` and `endow_epv` and `annuity_due` of `(z, k, i)` to `(z, I_CV)`, the spec's
    `twin_arg_map`; `_ENDOWMENT_CODED`'s claims gain `ALL`, and `_endowment_c4_also` asks it
    as a code, where it called `claims(t)`; the spec's `exempt` gains `benefit_schedule` and
    `implied_rate`, and its comment the stage-EC paragraph and the caches. No shared helper
    changed;
  - `jp_registry.py`: Endowment at `EC`, `param` `idx`, its six labels under `"reporting"`;
  - `test_model_conventions_jp.py`: on Python 3.11 alone T1's floors on Endowment's two
    residuals that round about zero and its value at issue (*Departures*), its comment, and
    a test that holds the floors to where `sum` adds left to right; the twins' comment;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins Endowment's five guarded
    tests, 1, 4, 9, 4 and 2;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee, whole_life,
    endowment, medical]`, and the `test` job's 3.11 step runs Endowment's five guarded tests
    by node id, its comment stating no time (*Review and rework*, item 6);
  - `conftest.py`'s docstring: the fifth product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC` and
    `Endowment_JP_SEC` do after it", its stage-E sentence folded in;
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated, `Data.rst` again for the
    rework's two vectors.

**Departures and precisions.**
- *No number moved.* The E step's model (`a56407d`) and this one were swept by C4's
  expectation, the full sweep and the also, the E model with its own also, each count at its
  four timings and the claims at their five kinds and `claims(t)`, on the committed points
  and on the full splice grid, 293 rows, and every value compared bit for bit and kind for
  kind: 306,906 on the committed points and 3,274,360 on the grid, 3,581,266 in all, each
  raise held to its message, 30,230 raised alike. Set aside: the two dropped cells' 586
  values, and 52,065 at the float rates only `implied_rate`'s bisection asks of the value
  cells, which key a basis code here. Two things differ, by design: `ph_sex()` on the 123
  endowment rows, which raised at E and returns the blank now (below); and 1,643 values
  equal in number and not in kind, the empty sums `sum` gave as the int 0 and the loops give
  as 0.0: `annuity_due` at the age premiums end, 1,265, and the schedule's running total
  before its first payment, 378. The fingerprint is reproduced; T1, T2 and T3 hold as at E.
  The rework moved no number on the shipped tables either: their schedule's rows stand in
  the order of their anniversaries, so a sum in the rows' order is the sum it was, and the
  fingerprint is reproduced again (*Review and rework*).
- *The caches* are §6.4's, derived in `spec_sec.py`'s comment from `issue_age_max`,
  `term_y_max` and `future_horizon_mth` and held by the derivation test, which reads the
  three References from the model's own files and holds every size and inner width. `t` 842
  is the 60-year 養老 cover, 720 months, issued 120 months on, its month after and the
  roll-forward's `t + 1` there; `u` 721 the end of the last month of that cover from issue,
  §6.4's 720 its last index; `k` 61 its maturity anniversary and one, §6.4's 60 likewise;
  `z` 136 the maturity age, 75 + 60, and one, for the assurance and the annuity, and 135 for
  the ages a cover reads. `(t, timing)` and `(t, kind)` share their outer size and so one
  inner width, 6, Cython's unpickle code pooling 2-D temporaries by outer size: the timings
  4 and 5 lie inside the width, refused by the counts as `invalid timing` in both engines.
  The sample's committed points run 30 years at most, so it reaches neither `t`, `u`, `k`
  nor the ages whole: a `k` one too small builds the shipped model and fails C4 at the
  contract's extremes compiled, the derivation test failing it without one (*Faults*). Every
  cell's reach on the extremes' rows is asserted in modelx first, each cache read to its
  last index.
- *The sums are compensated,* each a Neumaier loop over S's terms in S's order, `sum`'s
  float from Python 3.12, and held to S by `float.hex`: the claims' total over its five
  kinds in every month, the annuity-due over the premium term and the 学資 EPV over the
  schedule's payments in the order of its rows. Left to right, the claims' total parts from
  S's `sum` in 77 of the 4,753 months of the committed points' frames (§6.4's 51 on the
  twins and 26 on the others), the annuity-due on 161 of its 435 values, the EPV on 16 of
  its 161, so each bit test can fail. The order shows on `TINY_ROW`, the order test's 学資
  row on a copy of the tables, where a total with `DEATH` last parts from S's order in month
  0: the order test holds `claims(t, ALL)` there to `_neumaier` in S's order on every
  Python, before the guard, and to S's `sum` after it, and the compiled section compares the
  row compiled against modelx.
  - On Python 3.11 S's `sum` adds left to right, and T1 parts at atol 0 on the twins: the
    cash flow statement's residual by at most 2.9e-11 on seven of the nine, the value's
    roll-forward residual by at most 1.46e-9 on all nine, each a rounding about zero, and
    the value at issue, W(0), on the three 養老 twins paying premiums to maturity, S's 0.0
    against SEC's −2⁻³¹, in `pol_val_at`, `pol_val_pp`, `pol_val_pre_pp`, `reserve_pp` and
    `result_val`'s three value columns at `k = 0`. No other cell moves at 1e-9. So
    `TWIN_FLOORS["Endowment_JP_SEC"]` floors the seven cells under `if not SUM_COMPENSATES`:
    the residual and the value at issue at Term's 1e-9, and the roll-forward at 1e-8, since
    it rounds on values of the sum assured's size, ¥5,000,000 on twins 1, 7, 8 and 9, whose
    last bit is 9.3e-10, and parts by 1.46e-9, past 1e-9. A test holds the floors to where
    `sum` adds left to right and to these seven cells. At E both models summed with `sum`,
    and T1 needed no floor.
  - Five tests join the 3.11 step, by node id, pinned in the conventions: the guard's own, 1
    assertion before the guard; the order test, 4; the schedule's order test, 9 (*Review and
    rework*, item 1); the all-total, 4, the kinds counted non-zero together, the total
    against `_neumaier` in every month, a plain sum's parting, and S's `inf` on a count of
    1.7e308 policies; and the sums', 2. On 3.11 the guard's own passes, and each of the
    others skips at the guard, naming 3.11, what precedes the guard held.
- *`benefit_schedule` and `implied_rate` are dropped,* and the spec exempts both. S's
  `benefit_schedule` returns a dict, which no compiled cell returns (R10): `Data` holds
  every schedule as arrays by schedule and anniversary, with its anniversaries in the order
  of its rows, and T1 reaches the schedule through `benefit_pct` and `benefit_pct_cum` at
  every anniversary S reads and through `edu_epv`. `implied_rate` bisects on
  `prem_net_level_at` at float rates, which the value cells no longer take; no cell reads it
  and S's sweep never computes it (§6.4, *C*). `henreiritsu` reads `benefit_pct_cum` at
  `Data.schedule_k_last`, which `Data` forms with S's `sum` over the same payments in S's
  order, the order of the table's rows (below). At the C step's commit `Data` added them in
  the order of their anniversaries, as E's `benefit_schedule` had sorted them, which is S's
  only where the rows stand in that order, as the shipped rows do (*Review and rework*, item
  1).
- *The staged schedule's sums run in S's order, which E's did not* (*Review and rework*,
  item 1). S adds a schedule's payments in the order of its `benefit_schedule()` dict, the
  order the table's rows stand in, which `Data` accepts in any order: `benefit_pct_cum` and
  `henreiritsu` with `sum`, and `edu_epv` with `sum` over the payments after the
  anniversary. E's `benefit_schedule` sorted the rows by anniversary, and the C step's
  commit kept the sort, so both parted from S in the last bit on a table whose rows stand
  otherwise where the order shows: by a compensated sum's rounding on Python 3.13, on terms
  such as 1, 2⁻⁵³ and twice 2⁻¹⁰⁶, and by a plain sum's on 3.11, on the shipped payments.
  `Data` now adds each schedule's payments with `sum` in the rows' order, placing each by
  its anniversary alone, and `edu_epv` writes S's `sum` out over S's terms in S's order,
  `Data`'s `benefit_k_array` read to its count, `benefit_count`. So the C step fixes a
  defect E had, departing from E and not from S. The shipped rows stand in their
  anniversaries' order, so no shipped number moved, and the fingerprint is reproduced.
- *The schedule's anniversaries run from 1 to 22* (*Review and rework*, item 4). `Data`'s
  schedule check refuses an anniversary past 22, the contract's bound, the latest maturity
  age the 学資 cell writes, where E took any from 1 below 2**53, a table S and E project; the
  schedule's arrays are as wide as the last anniversary a schedule pays at, so the bound
  holds them to the contract. This narrows the domain to the contract's bound, §4's way, and
  departs from §6.4's "`k` 0..60", rewritten as this record landed. `Data`'s docstring and
  the page's account of the table checks say so.
- *The 契約者 cells raise on the endowment cell, and the label reads the blank* (*Record —
  M5*'s *Carried*, item 3). `ph_sex_code()` and `ph_issue_age()`, and `age_ph(t)` through
  them, raise one constant message there, `the endowment cell has no 契約者 life`, S's words;
  `Data` holds −1 in both decoded vectors there, a row no table has, which no formula reads;
  and C4 compares raise with raise, the full sweep recording each, on every endowment row.
  `ph_sex()`, a label, returns its column as read, the blank, NaN, where S's raises, since
  C5's label check holds every label to its point's column on every point, a raise being a
  fault and a blank column the label's value: USLIB-SEC-PLAN.md R17, as uslib's M23 precised
  it, as `SPIA_US_SEC`'s `sex(2)` returns the blank on a single-life point (*Review and
  rework*, item 5). For the label this departs from *Record — M5*'s "The C step must raise
  there too" (its *Departures*, item 5); the three cells a formula reads raise, as it asks.
  `ph_sex()` compiles to a Python object, and `NO_SECOND_LIFE`, the rules test's exemption,
  names the three cells that raise. A test holds both, against S's own on its two anchor
  cells.
- *The death benefit's floor and the floors' order hold at EC* (the *Carried* items 4 and
  5). The compiled section takes the floor test's rows, variant 13's twin and its row
  restated at 299, at the 約款's 8%, where the floor binds from month 300, with the committed
  points at 8%, every balance rolling at the ceiling; and the NaN build, a build of its own
  with a feed in each capped or floored cell, sends a NaN through each of `NAN_CAPS`' rows,
  the seven caps, the dynamic clamp and the five floors of a value at 0, the death claim's
  among them, and through each check's residual at both ends of its range, every call NaN or
  what its predicate asks, compiled as in modelx.
- *A clamp rewritten to keep a NaN keeps S's operands where the value is a number* (§4,
  *Decided at the review of M11*, held at EC). M5 wrote the five floors of a value at 0 and
  the dynamic clamp with the value first, `max(x, 0.0)` and `min(max(1 + β max(x, 0), 1),
  cap)`, so that a NaN reaches the checks; that order keeps −0.0 where S's `max(0.0, −0.0)`
  is 0.0, and makes the clamp NaN at a β of 0 and a ratio of +inf, where `1 + 0 × inf` is
  NaN and S's clamp is 1. Each now returns the value where it is NaN, and S's own
  expression, its operands in its order, where it is a number, `x if x != x else max(0.0,
  x)`: the death and surrender claims' floors, `surr_val_pp`, `cv_at_m`, `apl_advance_py`'s
  room and `dyn_lapse_factor`, and the five value checks' floor of the tolerance at 1, S's
  `max(1.0, S)`, whose NaN no row can send alone, a NaN sum assured making every residual
  NaN as well. `proj_len()`'s refusal of an APL advance carried in takes `apl_advance_py`'s
  room in the same form, a bound in its cell's order, and the surrender charge's two int
  floors S's `max(0, m − k)`, which moves nothing. No input the model accepts sends −0.0 or
  +inf there, and the proof above found no value moved, a zero's sign included. `ZERO_CAPS`
  feeds −0.0 to each floor, as −0.0 less 0.0 where it floors a difference, and +inf to the
  clamp at a β of 0, by formula on a model read for it and, compiled, on the NaN build at
  places of their own: each value S's, the feed read back first, so that a feed that lost
  its sign fails the row, compiled as in modelx. With S's clamp a cap of NaN makes the
  factor NaN and one of +inf no cap, so the not-finite core asks `dyn_lapse_cap` at
  infinity, where it asked NaN, which E's clamp read as no cap; `proj_len()` refuses either
  first, as at E. M11's other rules ask nothing new here: no Endowment check holds a cap a
  state is refused past, so half a tolerance bounds nothing; the history's two bounds, the
  契約者貸付 at issue and the APL advance carried in, each read their cell's value in its order
  and allow a cent; the not-finite test already reads its Reference on a point issued at 5,
  below `issue_age_min`, the refusal after it (`NOT_ISSUED_AGE`); and the default run is
  within J6's five minutes.
- *No cell a chain recurses through holds text* (§4, *Settled by Term's E step*). At E the
  chain test held the formatted raises alone, the timings and kinds being strings its chain
  cells compared (*Record — M5*, finding 3). At EC they are ints, so the test takes uklib's
  form whole: a cell held twice or more on a cold call's deepest path holds no string
  constant but its docstring and the one a raise names. The chain cells, `pols_if_pay`,
  `pols_wv` and `loan_pp`, held none, on the 学資 frame by default and the 養老 one with the
  full grid.
- *The rows the E tests build stay the tests' own* (the *Carried* item 5). The compiled test
  builds K14's waived history (the 学資 anchor cell at 133, read at a 契約者 loading of 2), the
  balances' history (the loan point at 126 and the APL point at 186, read at 4% and the APL
  at twice the default multiplier), the floor's rows at 8%, `TINY_ROW` on its copy of the
  tables, the basis test's row, the schedule's order row on its copy (*Review and rework*,
  item 1) and the committed points at 8%, each as its test builds it and under the
  References its test sets, and compares each set compiled against modelx. The committed
  table is unchanged, so the fingerprint is not refrozen.
- *The stack and the cold depth run at the longest frame `proj_len()` admits* (the *Carried*
  item 7, §4). `_longest_rows`, the 養老 cell from 6 for 60 years, issued now and 120 months
  on, paying to maturity and for 15 years, frames of 720 and 840 months, and the 学資 cell
  from 0 to 22, likewise: each chain head bisected cold on a row of its own, and every head
  in one child (*Measured*). The deepest chain is the waived strand's count, alike on each
  養老 row, not the cash flow's; `net_cf(839)` stays 728 cells deep in modelx, which the
  cold-depth test holds.
- *C4's also asks by code, over the caches' one width* (the *Carried* item 8). At EC a
  timing and a kind share ints, so the codes test asks each cell of a code every code from 0
  to 5 in the row's first month on the books, in modelx, row by row on the committed points
  and the splice grid, and takes as the cell's codes those it does not refuse; `CODED` must
  name exactly those, by the model's References, and the also must ask each at every code
  the cell takes in every month of the frame and the month after, and no other, on a
  stand-in that records what it asks.
- *`UNHELD` splits the int References* (the *Carried* item 9). The seven bounds and `Data`'s
  horizon are ints, compiled `long long`: a NaN set on one raises `ValueError` and an
  infinity `OverflowError` as it is set, compiled, where modelx refuses it by name on every
  point, and the compiled refusal test holds each of the 24 settings so. The floats,
  `i_loan`, `i_loan_max`, the dynamic surrender's two and the two tolerances, are refused by
  `proj_len()` by name in both engines, as at E. T5 gains `i_loan` written as an int, 1,
  refused in both in the words `float()` prints, `not 1.0`.
- *`proj_len()` reads the label inside its refusals alone.* E refused every contract bound
  already, the issue age above `issue_age_max` and the term above `term_y_max` on the
  endowment cell and the child's and the 契約者's ages on the 学資 cell, so the C step adds no
  refusal: each now reads `point_id()` inside the refusal, where E held the label in a
  local, and tests the cell by `is_education()`, where E compared its text.
- *`default_rate_py(k)` refuses an anniversary before issue, where E raised* (*Review and
  rework*, item 2; USLIB-SEC-PLAN.md R7). E's lookup of policy year 0 raised `KeyError: 0`,
  S's `.loc` at the same key, after its two branches that return 0 without the APL and from
  払込満了; the C step's commit returned 0.0 there. It now refuses after the same two
  branches, naming the point by its label and the anniversary, `lapse_table.csv has no
  default rate at anniversary -1`, and `apl_advance_py(k)` reads it. No formula asks an
  anniversary before issue. Compiled, the anniversary cache's `IndexError` comes first, so
  the compiled refusal test's `COMPILED_ONLY` and the page's list of the compiled-only
  `IndexError`s hold `default_rate_py(-1)` and `apl_advance_py(-1)`, modelx refusing each
  by name. Every padded array's one reader raises where E raised. E against this model in
  modelx, every cell of one int key the two share, at −12, −1 and past the frame on the
  committed points, raises where E raised and returns E's number where E returned one, but
  for `benefit_pct_cum`'s 118 empty sums, the int 0 then and 0.0 now (above); and the
  readers of two parameters that scan leaves out, `mort_rate_at_age` at the table's edges
  and past, 288 calls, and `edu_epv` at anniversaries from −12 to 2,000, 432, do the same,
  with no exception.
- *Small changes, no number moved by any:* `net_cf` no longer calls `dividend_type()`, a
  label, for its refusal, `Data` holding the column to `none`; `prem_term()` reads its
  vector where it compares and again where it returns, no local holding a Python int, which
  C3 found in the first build; and `claims(t, ALL)`, `annuity_due` and `edu_epv` return 0.0
  for an empty sum, where S's `sum` returned the int 0 (above).
- *No zero divisor, and M22's power.* No divisor an accepted input makes 0, so none raises
  `ZeroDivisionError`, whose compiled message differs: the net level premium divides by the
  annuity-due at issue, at least 1; the surrender charge by the premium term; the discount
  by 1 plus a rate of 0 or more; the dynamic surrender by the premiums paid, checked above
  0; the 返戻率 by the premium times its term. `inflation_factor` keeps M22's form, raising
  Python's own `OverflowError` where its power is infinite from a finite base, which the
  compiled refusal test reaches at 1e20 a year.
- *Memory.* Every compiled comparison of more than one row goes through
  `_chunked_mismatches`, `C4_CHUNK` 20 rows at a time, each chunk removed and collected
  before the next, the grid's S closed first: an Endowment row runs 840 months at most and
  the grid's 360, with no cohorts, so twenty rows hold no more than Term's twenty did. The
  shard's peak is under *Measured*.

**Measured.** At the C step, the rework's runs being under *Review and rework*. On the 4-CPU
Linux machine, alone, Python 3.13.18, gcc 13.3.0, modelx 0.33.0, modelx-cython 0.1.0, Cython
3.3.2, the machine running nothing else, the 1-minute load 0.53 to 1.32 as each run started:
- A build takes 88 to 113 s with gcc, its peak 710 MiB: 113 s for the build of the committed
  model that C6 and the stack ran on, the load 0.56 at its start, and 88 s for one of the
  tree before M11's rules, at 0.84.
- *C6*: `python tools/bench_sec_cy.py jplib/endowment --build` on one build of the committed
  model, run until three of its runs had every engine's run start at a 1-minute load below
  2, as the tool's own line reports it: 1.07 to 1.26, 1.00 to 1.00 and 1.00 to 1.32, so that
  none was set aside. Each figure the median of the three, the range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,000 | 0.340 ms (0.311–0.345) | 0.974 ms (0.931–0.995) | 87 MB |
  | export | 600 | 4.02 ms (3.77–4.77) | 4.60 ms (4.39–4.69) | 87 MB |
  | modelx | 120 | 121 ms (99–125) | 111 ms (110–129) | 109–112 MB |

  - On `net_cf` the compiled model runs 12.1 times its export (11.8 to 13.8) and 363 times
    modelx (292 to 390); on `result_cf`, whose report's columns and DataFrame take two
    thirds of the compiled time, 4.8 (4.4 to 4.9) and 119 (110 to 132). Compiled, a point
    costs 0.24 times one of WholeLife's on `net_cf` and 0.43 on `result_cf`: the committed
    frames average 198 months, WholeLife's 735, with no cohorts, a month costing 1.7 µs
    against WholeLife's 1.9, and each point's 0.79 MB ItemSpace is allocated, cleared and
    freed in turn.
  - The compiled peak grows by less than 0.1 MB over 6,000 points; modelx's by 21 to 25 MB
    over 120. `Data` takes 0.04 to 0.07 s, the frames 0.13 to 0.21 s compiled, each
    `proj_len()` checking its point's history; every run sums `net_cf` to −25,217,845.463 a
    copy. The modelx engine's `net_cf` varied most, 99 to 125 ms, its loop's spread within
    each run 0.7 to 3.9 s.
- *Stack*, on that build, each head cold on a row of its own, by bisection in steps of 8
  KiB: on the four 養老 rows, the cell from 6 for 60 years, issued now and 120 months on,
  paying to maturity and for 15 years, the waived strand's count, `pols_wv` and `pols_wv_at`
  at `BEF_NB` in the last month, on 160 KiB and not on 152; `net_cf` and the count before
  new business on 152; the paying strand on 144; alike on each row, the chains starting at
  `t_entry()` whether the row is issued now or 120 months on. On the four 学資 rows, from 0 to
  22, whose chains run 263 months, each head on 72, and the balance, a cell a year, on 32 or
  less. Every head in one child, `Data` read by the first, on 152. 1 MiB is 6.4 times the
  deepest need, K15's twice met, so nothing is blocked by policy year; at uklib's CI factors
  of 1.6 to 3.2 the deepest would need 256 to 512 KiB, which a dispatched run is to show
  (*Carried*). The export needs a recursion limit of 1,467 for a cold `net_cf` at the end of
  the longest 養老 frame, 555 on the 学資 rows, and the sample's calls, in ascending `t`, 128,
  which `sample_sec.py`'s comment says.
- *Times and peaks*, each `wait4`'s peak of the largest process, and the process tree's,
  sampled, in MiB:
  - the `endowment` shard, 20 tests, by default 6 min 35 s (396 s), its peak 872 MiB, its
    tree's 1,417 MiB; under `JPLIB_SEC_FULL=1` 8 min 44 s (526 s), its peak 880 MiB, its
    tree's 1,536 MiB;
  - the `toolchain` shard, 1 test, 53 s by default and 51 s on the full grid, its peak 368
    MiB;
  - the module without the compile tests, by default, 289 passed and 280 skipped, in 1 min
    55 s (115 s; 114 s of CPU), its peak 805 MiB, within J6's five minutes;
  - on the full grid, under `JPLIB_SEC_FULL=1`, 569 passed, in 4 min 44 s (285 s), its peak
    869 MiB, its tree's 920 MiB;
  - jplib's suite without the SEC modules, 1,424 passed and 15 skipped, in 12 min 56 s (780
    s), its peak 3,439 MiB;
  - `doccheck.py`, 573 pages and 0 warnings or errors, in 4 min 18 s (258 s), its peak 1,533
    MiB, on the second commit's tree, and the same on the first's, in 4 min 55 s.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` whole, 472 passed and 30 skipped in 6 min 3 s (368 s),
  its peak 2,913 MiB, T1 with Endowment's floors among them; the `test` job's 3.11 step as
  the workflow writes it, 9 passed and 19 skipped in 3 min 15 s (206 s), its peak 2,292 MiB,
  Endowment's four tests 8 s of it: the guard's passes, and the order test, the all-total's
  and the sums' core cases skip at the guard, naming 3.11, their full cases skipped as
  everywhere `JPLIB_SEC_FULL` is unset.

**Gate.** Every item of the brief's, on `e4d6b4e` (the rework's, on its trees, under
*Review and rework*):
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=endowment python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 20 passed, and with `JPLIB_SEC_FULL=1`, 20 passed; the
  same with `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `Medical_JP_SEC` and
  `Cancer_JP_SEC`: each current, and its fingerprint reproduced.
- `check_sec_harness.py`: the two harnesses agree outside their product specs, 149
  statements compared, and 77 and 57 set aside as each library's own.
- `doccheck.py` 0, on each commit's tree; `gen_scaffolding.py lifelib/libraries/jplib
  --dry-run` 0 files after the two pages it regenerated; `md_lint.py` over jplib 0.
- The page test, `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, the one
  test that reads `model-sec.md`, run again on `e4d6b4e`: 5 passed; no test reads
  `index.md`.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories, under policy ids of the `EN-JP-` form.

**Faults.** Each fault was injected into a scratch copy of the repository's tools, workflow
and jplib, one at a time, by a script, and each run was held to the test meant to catch it.
47 were injected, eight of them on a build of their own, and all 47 were caught on the final
tree, one only once it was put where its rule reaches: a formatted refusal put first in
`pols_wv_at`, a strand's timing, which no chain recurses through, so that the chain test
rightly passed it, and then in `pols_wv`, the strand, where it fails. The rework's 14 are
under *Review and rework*.
- *A dict cache:* `henreiritsu` left out of the sample. C3, the typing guard, on a build.
- *A Python object in a cell's C locals:* `prem_term` holding its vector's value in a local,
  as the first build had it. C3, on a build.
- *A refusal's message differing between engines:* `Data` accepting a premium term of 0,
  which the surrender charge divides by. The compiled refusal test: compiled "float
  division", modelx "float division by zero", on a build.
- *A power past the largest float unguarded:* `inflation_factor` without M22's raise. The
  compiled refusal test, on a build.
- *A cache one too small the sample does not reach,* `k` 60, its derivation left alone: C4
  at the contract's extremes, compiled `IndexError` at `prem_cum_pp(60)`, on a build; and
  the derivation test without one.
- *An int bound written as a float,* `term_y_max` 60.0: the compiled refusal test's `UNHELD`
  cases, on a build.
- *A cache one too small the sample reaches,* `b` 1, and *one too small, its derivation left
  alone,* `t` 841: the derivation test, each.
- *A Python builtin in a cell:* the claims' total as S's `sum()`. The conventions' static
  test.
- *A sum's compensation dropped:* `annuity_due`, and then `edu_epv`, added plainly. The sums
  test, before its guard.
- *A total's compensation dropped,* the claims' total added plainly; *a total of the wrong
  kinds,* `DEATH` added twice and `STAGED` left out; and *a compensation's error added back
  when it is not finite*: the all-total test, each, the last on its count of 1.7e308
  policies.
- *A total's order:* the claims' total with `DEATH` last. The order test, on `TINY_ROW`.
- *A decode by rounding:* `Data`'s issue age rounded. The decode test.
- *An array read unchecked on one side:* `mort_rate_at_age` without its lower bound. The
  padding test.
- *A vector of another dtype,* `duration_mth` as float64. The dtype test.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *The sample's limit off its comment,* 5,000. The sample's test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`.
- *A check that passes NaN,* `check_net_cf` written `not abs(r) > tol`. The NaN-residual
  test, at both ends of its range.
- *The also dropped from a C4 call,* the NaN test's comparison. The conventions' static
  test.
- *A code the also leaves out,* `ALL` dropped from `_ENDOWMENT_CODED`. The codes test.
- *The guard inverted.* The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* *an assertion moved past the guard*
  and *a pinned count off by one*: the conventions' 3.11 test, each.
- *Endowment's shard missing from `cython_jp`.* The conventions' shard test.
- *Endowment's 3.11 floors taken on every Python.* The floors' scope test.
- *A refusal naming `idx + 1` for `point_id()`,* the issue age's: the label test, on the
  extract.
- *A float Reference printed as set,* `i_loan` in its range's refusal: its case written as
  an int. *A bound printed as set,* `issue_age_max`: its whole-float case.
- *The contract's bound unrefused,* `term_y_max`: the issue test.
- *The 契約者's message naming the point:* the label test of `ph_sex`, raise against raise.
- *The death benefit's floor dropped:* the floor test, at 8%. *A floor reading a NaN as S's
  does,* the death claim's `max(0.0, b)`: the NaN test's row.
- *A floor written value first,* each of the five in turn, and *the dynamic clamp written
  value first*: the zero-sign test's rows, the death claim's floor and the clamp also on the
  NaN build, compiled.
- *The longest rows shortened,* `LONGEST_TERM` 59: the cold-depth test.
- *A cell a chain recurses through formatting its refusal,* `pols_wv`, and *holding text*,
  `pols_if_pay` comparing a label with a string: the chain test, each, the second by the
  half the C step adds.

**Carried into later products.**
- *A dispatched `cython_jp` run shows the stack's bracket before M12 and M14* (§7,
  *Paused*), as M4's record carries it. Endowment's deepest chain, the waived strand's count
  at the end of the 60-year 養老 cover, needs 160 KiB here with gcc, 6.4 times inside 1 MiB;
  uklib's CI factors would take it to 256 to 512 KiB.
- *A label of a life a cell lacks reads the blank, and the cells a formula reads raise.*
  `ph_sex()` returns NaN on the endowment cell, a Python object compiled, since C5's label
  check holds every label to its point's column on every point, a raise a fault and a blank
  the label's value (USLIB-SEC-PLAN.md R17, as uslib's M23 precised it, as `SPIA_US_SEC`'s
  `sex(2)`); `ph_sex_code()` and `ph_issue_age()` raise S's constant message, compared raise
  with raise. A later product with a second life on some cells takes the same split, and its
  rules test's exemption names the raising cells: §4, *Decided at the review of M6*.
- *An empty `sum` is the int 0, a loop's 0.0:* the same number of another kind, which a
  comparison by kind sees and a numeric one does not. The proof by kind counts them apart.
- *A cell that only a bisection asks at float rates goes at the C step* where no cell reads
  it, as `implied_rate` did, its keys set aside in the proof; the value cells it bisects
  take a basis code.
- *The 3.11 floors come with the C step* where E kept S's `sum`: they are measured, not
  assumed, and scale with the values a residual rounds on, the roll-forward here at 1e-8 on
  values of ¥5,000,000 (ten times Term's 1e-9, measured at 1.46e-9). The review found
  exactly the seven floored cells failing at 1e-9 and no other, at margins of 34× on the
  cash flow's residual, 6.9× on the roll-forward's and 2.1× on the value at issue.
- *The `test` job's 3.11 step* runs 29 cases since the rework, 9 passing and 20 skipping. It
  took 206 s here at the C step's gate and 247 s at the review's, 28 cases each, and 212.4
  s at the rework's; jplib's SEC modules take most of it, and it grows with each product,
  so its comment states no time.
- *A sum over a table's rows keeps the rows' order where S's sum does:* a model sorts rows
  to place a value, never to sum one, and a test reads the table out of order against S
  read the same way, not against the model's own output, on terms where the order shows,
  searching for them on rows of its own making where the shipped tables show none. M4's
  miss, a sum's order taken for equivalent, recurred here (*Review and rework*, item 1).
- *A padded array's one reader refuses where S's lookup raised,* by name in modelx, after
  the branches S's lookup came after; compiled, a negative key raises `IndexError` first,
  and the compiled-only calls list it (*Review and rework*, item 2).

**Review and rework.** The review, at `e4d6b4e`, re-ran the gate and moved no number: the
`endowment` shard, 20 passed by default in 419 s and on the full grid in 531 s; the module,
289 passed and 280 skipped by default in 115.6 s and 569 passed on the full grid; the
conventions whole on Python 3.11, 472 passed and 30 skipped; the `test` job's 3.11 step as
the workflow writes it, 9 passed and 19 skipped in 247 s; a build in 113 s; the six SEC
models' points and fingerprints, and the harness. Of the eleven points put to it: the
label's blank on the endowment cell is needed, but for C5's label check and not the runner,
which asks `ph_sex()` on the education cell alone: `ph_sex` made to raise on the endowment
cell fails C5 once for each of the 14 endowment points (FL1); the 3.11 floors are sound,
necessary and narrow, exactly the seven floored cells failing at 1e-9 over 83 cells and
169,848 values; M11's rule holds at EC, each floor and the clamp written value first failing
the zero-sign test, in modelx and compiled, and each floor reading a NaN as S's does the NaN
test; E against EC on rows of its own making agree in 564,969 values, bit for bit, kind and
sign, and 6,000 raises, but for the two classes by design, and compiled against modelx in
568,871 values and 6,023 raises; the basis, the caches, the stack, the chain test and the
shared files are right; the docstring examples are right, and C6, run once, made no finding,
its one ratio outside the page's range a single run's against a median of three. It found
six findings, two in the numbers, each with the test gap that let it through (1 and 2), and
four in process and prose (3 to 6), and injected 23 faults: 22 caught, and FD1, the staged
running total added in the reverse of its anniversaries' order, missed on 3.13 (finding 1).
The findings and the four questions put with the C step were decided as below, and the
rework answers them in `efdf168` (findings 1 and 2, the model's changes with their tests and
prose) and `f1c29c5` (findings 3 to 6), on `e4d6b4e`. No shipped number moved: the
fingerprint is reproduced, and the twins, T1 and the splice hold as before.

1. *The staged sums in S's order* (finding 1). S adds a schedule's payments in the order of
   its `benefit_schedule()` dict, the table's rows'; E sorted them by anniversary, and the
   C step's commit kept the sort (*Departures*). `Data.benefit_pct_cum_array` now adds each
   schedule's payments with `sum` in the rows' order, placing each by its anniversary alone
   and moving none, and `henreiritsu` follows through it. `Data` gains `benefit_k_array`,
   int64 `[schedule, j]`, each schedule's anniversaries in the order of its rows, 0 past
   them, and `benefit_count`, int64 `[schedule]`, their number. `edu_epv`'s loop runs over
   S's terms after `k` in S's order, `benefit_k_array` read to its count, an inner loop over
   the anniversaries finding each, so that it is a loop's int, compiled `long long`, where
   `int()` of the array's element would be a Python object in the C locals.
   - `test_a_schedule_read_out_of_order_is_summed_in_s_order` reads the review's rows,
     `staged_0_1` at anniversaries 3, 12, 15, 6, 18 and 20, paying 1, 2⁻¹⁰⁶, 2⁻⁵³, 2⁻¹⁰⁶, 0
     and 0 in that order: compensated, they sum to 1.0 in S's order and to 1 + 2⁻⁵² in the
     anniversaries' order or their reverse. The review's own placing, 2⁻⁵³ at 6 and 2⁻¹⁰⁶ at
     12 and 15, parts the anniversaries' order alone and would pass FD1, so the terms stand
     as the review's and the places differ. On S point 2's twin at a basis of 0, on a
     mortality table whose M rates are 0 to age 20 and 1 at 21, so that each staged term of
     `edu_epv` is its payment exactly and the maturity benefit's term 0, the point projects
     264 months, every check True; `benefit_pct`, `benefit_pct_cum`, `henreiritsu` and
     `death_ben_pp` are S's by `float.hex` on every Python, the running total parting from
     either other order from anniversary 15 on and the death benefit in a month of that
     year, asserted; `edu_epv` is the sum assured times `_neumaier` of S's terms in S's
     order and the maturity benefit's term, the order showing at anniversaries 0 to 2 on
     both bases, asserted; and behind the guard `edu_epv` is S's own, by `float.hex`.
     `HELD_BEFORE_THE_GUARD` pins its 9 assertions, and the 3.11 step runs it by node id.
   - *The search for `edu_epv`'s order on Python 3.13*, on the shipped tables at S's 1%, on
     S point 2's terms: `sum` in the rows' order never parted from `sum` in the
     anniversaries' order, on none of the 720 row orders of the shipped payments, nor on
     200,000 random schedules, each paying 1 or a fraction at 3 and 0, a power of two from
     2⁻¹¹⁰ to 2⁻⁴⁵ or a fraction of one at the others, in shuffled rows; neither the
     review's terms nor the test's part there. So the test's row is of its own making, as
     M5's review asks where an accepted input shows no order.
   - `test_the_schedule_read_in_reverse_is_s_order` holds the shipped schedule, its rows
     reversed, against S read so, on the twins of S's four 学資 points: S reading the
     anniversaries in the reverse of the shipped order, `benefit_pct`, `benefit_pct_cum`
     and `henreiritsu` S's by `float.hex` on every Python, and `edu_epv` the sum assured
     times `_neumaier` of S's terms in S's order and the maturity benefit's term. It
     replaces the out-of-order test's schedule case, which held the model to its own output
     on the shipped table. On Python 3.11, where `sum` adds left to right, a running total
     of the shipped payments parts from the one in their anniversaries' order in 456 of
     their 720 row orders, and the rows reversed part in `benefit_pct_cum` at anniversaries
     15 to 17 and 20 to 22, so the test catches the sort there.
   - C4 compiles the reordered row among `_histories`, "the schedule's order"; the decode
     test holds `benefit_k_array` to S's dict's keys in their order, to the count; the
     padding test holds its padding, 0 past each schedule's count; the docstring-table test
     its shape.
   - The docstrings of `schedule_last`, `benefit_pct_cum_array`, the two new vectors,
     `benefit_pct_cum`, `henreiritsu`, `edu_epv` and both modules, and the page's table of
     departures, its account of the arrays and the sums, and its list of tests, now say the
     order the sums keep. The shipped rows stand in their anniversaries' order, so no
     shipped number moved: the fingerprint is reproduced, T1 and the splice hold, and the
     decode test holds every schedule's running total to S's on the shipped table.
2. *The default rate before issue* (finding 2). `default_rate_py(k < 0)` refuses where E
   raised, after the branches for the APL off and from 払込満了, as E's lookup came after
   them, naming the point by its label and the anniversary (R7); `apl_advance_py` reads it.
   Compiled, the anniversary cache's `IndexError` comes first, so `COMPILED_ONLY` and the
   page's list hold `default_rate_py(-1)` and `apl_advance_py(-1)`. The padding test, where
   it pinned 0.0, asserts the refusal on the extract's APL point, twin 8's, by its label,
   and 0.0 on its F40 point with the APL off. Every padded array's one reader raises where
   E raised: the review's edge scan of E against this model, and a second of the readers
   of two parameters it leaves out (*Departures*). *Departures* moves it out of *Small
   changes*.
3. *The block over positions* (finding 3). The page's snippet is `points =
   range(len(model.Data.model_point_table()))`, as §4 decided at the reviews of M10, M4 and
   Term's pool, in IncomeTerm's form, saying why: `Projection` takes a point's position
   from 0, and the table's index holds its `point_id` from 1. Every code line of the page
   was run once on the committed model (*The rework's gate*); the old snippet, run beside
   it, projected points 2 to 24 under `Projection[1..23]`, leaving point 1 out, and then
   raised `IndexError` at index 24.
4. *The schedule's anniversaries, 1 to 22* (finding 4). The page's account of `Data`'s
   checks says the anniversaries run from 1 to 22, which compiling narrowed to the
   contract's bound, the latest maturity age it writes, as the schedule's arrays are as
   wide as the last; *Departures* records it, a narrowing to the contract's bound that
   departs from §6.4's "`k` 0..60", rewritten as this record landed.
5. *`ph_sex`'s reason* (finding 5). The blank stands, for C5's label check: R17 as uslib's
   M23 precised it, a raise a fault and a blank allowed, as `SPIA_US_SEC`'s `sex(2)`; the
   runner is not the reason. The test's docstring and the comment on `NO_SECOND_LIFE`, the
   page's table of departures, *Departures* and *Carried* say so, and *Departures* records
   it as a departure from *Record — M5*'s "The C step must raise there too".
6. *The 3.11 step's comment* (finding 6) drops "and take about two minutes" and states no
   time, the step growing with each product: 206 s at the C step's gate and 247 s at the
   review's, and 212.4 s at the rework's (*Carried*).
7. *The four questions put with the C step.* The 3.11 floors stand, the review having found
   exactly those seven cells failing at 1e-9, at margins of 34×, 6.9× and 2.1×, so
   *Carried* drops "the review's to confirm"; the clamp rule at EC stands, and so does
   `dyn_lapse_cap` at +inf in `NONFINITE_CORE`; `ph_sex`'s blank stands, as item 5, §4
   holding the rule for later products, *Decided at the review of M6*; and the 3.11 step's
   comment is item 6.

*The rework's faults.* 14, each injected into a scratch copy of the tree, one at a time,
two on a build of their own, and each run held to the test meant to catch it: every one
caught, R1, the review's FD1, on Python 3.13.
- *R1, FD1, the running total in the reverse of the anniversaries' order*: the out-of-order
  test on 3.13, `benefit_pct_cum(15)` 1 + 2⁻⁵² against S's 1.0. On 3.11 its row's payments
  sum to 1.0 left to right in every order, so the test passes them before its guard and
  skips, and the reverse test passes, the reversed shipped rows standing in FD1's order;
  the decode test catches it there, on the shipped table, as the review found.
- *R2, the running total in the anniversaries' order*, as at E and the C step's commit: the
  out-of-order test on 3.13; on 3.11, where that test skips past the same sums, the reverse
  test, at anniversary 15 on S point 2's twin.
- *R3 and R4, `edu_epv` in the anniversaries' order and in their reverse*: the out-of-order
  test, at anniversary 0, before its guard; R3, the C step's commit's order, on 3.13 and on
  3.11 alike.
- *R5, `Data`'s anniversaries sorted*: the out-of-order test. *R6, a schedule's
  anniversaries in another's row*: the decode test. *R7, a schedule's count one short*: the
  padding test.
- *R8, `edu_epv`'s anniversary held in a local by `int()` of the array*: C3, the typing
  guard, on a build, `edu_epv` keeping Python objects in its C locals.
- *R9, the default rate 0.0 before issue*, as at the C step's commit: the padding test, and
  on a build the compiled refusal test, where modelx answered 0.0 to the compiled-only
  calls, which must refuse.
- *R10, the refusal before the APL's branch*: the padding test, on the point with the APL
  off. *R11, the refusal naming `idx + 1`*: the padding test, on the extract's labels.
- *R12, `benefit_k_array`'s shape in `Data`'s table as `[schedule, k]`*: the docstring-table
  test.
- *R13, the new test's pinned count off by one*, and *R14, its node id dropped from the
  3.11 step*: the conventions' 3.11 test, each.
- Shown, not counted: *the old form*, the out-of-order test's schedule case held against
  the model's own output, with R2's sort, passes on 3.11, where the reverse test catches
  it; and the page's old snippet, under finding 3.

*J6.* By default the rework adds the two schedule tests and takes the out-of-order test's
schedule case: 290 pass by default, the C step's 289 and one, and 280 skip, in 123.4 s at
the gate and 134.1 s on the final tree, within J6's five minutes; 570 on the full grid.

*The rework's gate*, on `ab52f84` on `2d674aa`, the two commits as first made, `git rebase
claude/sharp-galileo-4xqc1l` first finding the branch up to date; each run alone on the
4-CPU machine, the 1-minute load 0.06 to 1.13 as each started. Two changes followed it:
the page's count of `Data`'s vectors, 37 where its docstring tables 39, put into the first
commit, `efdf168`, and the second replayed onto it; and the comment on `NO_SECOND_LIFE`
brought to finding 5, in the second, `f1c29c5`. The module's two runs, the 3.11 step,
`doccheck.py`, `md_lint.py` and the scaffolding ran again on the final tree, the rest of
the gate reading nothing the two changes moved.
- `tools/build_sec_cy.py jplib/endowment --out`: 101.2 s, its peak 716 MiB, its tree's 1,044
  MiB.
- The `endowment` shard, `JPLIB_REQUIRE_CYTHON=1 -m cython`: by default 20 passed in 406.4
  s, its peak 881 MiB, its tree's 1,403 MiB; under `JPLIB_SEC_FULL=1`, in two runs, C4 on
  the splice grid and the rest, 1 passed in 229.2 s and 19 in 402.0 s, their peaks 880 and
  871 MiB. The `toolchain` shard: 1 passed, in 54.2 s by default and 52.8 s on the full
  grid.
- The module, `-m "not cython"`: by default 290 passed and 280 skipped in 123.4 s, its peak
  805 MiB, and on `f1c29c5` in 134.1 s, 804 MiB; on the full grid 570 passed in 299.4 s,
  its peak 826 MiB, its tree's 890 MiB, and on `f1c29c5` in 318.5 s, 828 MiB.
- Python 3.11, the venv: `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` under `-m "not cython"`, 472 passed and 15 skipped in
  358.8 s, its peak 2,743 MiB, T1 with Endowment's floors among them; the `test` job's 3.11
  step as the workflow writes it, 9 passed and 20 skipped in 212.4 s, its peak 2,292 MiB,
  and on `f1c29c5` in 211.6 s: Endowment's guard test passing, its four other guarded tests
  skipping at the guard, naming 3.11, the new one after its 9 assertions, and two full-grid
  cases skipped as everywhere `JPLIB_SEC_FULL` is unset.
- On 3.13, the two conventions modules, 472 passed and 15 skipped in 492.4 s, its peak 2,811
  MiB, and the rest of jplib's suite without the SEC modules, 952 passed in 322.8 s, its
  peak 1,655 MiB: 1,424 passed, as at the C step's gate.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `Medical_JP_SEC` and
  `Cancer_JP_SEC`: each current, and its fingerprint reproduced. `check_sec_harness.py`:
  149 statements compared, 77 and 57 set aside.
- `doccheck.py`, 573 pages and 0 warnings or errors, on each commit's tree: `efdf168` in
  262.5 s and `f1c29c5` in 247.8 s, and on the two as first made in 264.1 s and 240.6 s;
  `md_lint.py` over jplib 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0
  files, `Data.rst` having gained the two vectors. The page test,
  `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, 5 passed on the page as
  committed.
- Every code line of `model-sec.md` run once on the committed model, in a copy of jplib, in
  328.5 s: the runner's four lines, the two builds and the three Python blocks, each
  exiting 0; the block holding points 1 to 24 of 24, 4,753 rows, 360 by 13, `net_cf`
  summing to −25,217,845.463 as C6's runs do, and the compiled block's point 14, its frame
  60 by 13.
- The review's edge scan and the second, as item 2: no raise moved to a number, and no
  number moved but `benefit_pct_cum`'s 118 empty sums, by design.
- No CSV changed, so no names search was due.
- At landing, `f1c29c5` fast-forwarded onto `claude/sharp-galileo-4xqc1l` from `a56407d`:
  `check_sec_harness.py`, 149 statements compared, 77 and 57 set aside;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the six jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0;
  `gen_scaffolding.py --dry-run` 0 files; jplib's tests collected, 5,402; the module by
  default, 290 passed and 280 skipped, in 113.9 s; the `endowment` shard compiled,
  `JPLIB_REQUIRE_CYTHON=1 -m cython`, 20 passed by default in 391.1 s; `doccheck.py` 573
  pages, 0 warnings or errors, in 250 s; no CSV changed, so no names search was due; each
  commit's trailers present.

### 6.5 FX whole life (外貨建終身保険) — `FXWholeLife_JP_SEC` (E: L, C: M)

*Today:* the policy clock from issue, with `proj_len() = 12 (ω − x + 1)` and ω read off the
table: 840, 840, 600, 600, 708, 780, 900 and 408 rows on points 1–8. All are new business at `t
= 0`: `pols_if_init`, a Reference (1.0) until M0 item 0, is the count column, 1.0 on every
point, read by a cell; there is no in-force column, `proj_start` or issue date. Points 3 and 4
leave the dollar ledger at their target months, 52 and 33.

No restatement can run through S. Instead, S's full sweep was cut at 49 (point, month) pairs:
every value read from before month `d` by a cell at `d` or later. Each read is at `t − 1`, except
`premium_jpy0()`'s `fx_rate(0)` and `target_month()`'s rescan from 12. Dropping a column in S at
`d` measures what it carries:
- **the APL loan (point 6):** death claims +10.5% to +10.8%, `net_cf` from `d` −US$2,035 to −3,310;
- **AV0 restarted at AV (point 5):** death claims −0.29% to −4.39%, and the 10- and 20-year
  特別積立金 cut from 67.99 to 1.12 and from 241.54 to 1.57;
- **the yen premium at today's TTM** (SINGLE, path on, `d` = 24): the target moves 71 → 33 (point
  4) and 91 → 74 (point 3).

*E — the opening state* (D6), each column at the start of month 0, before any month-0 event:
- **Two count strands, as WOL's paid-up strand:** `policy_count`, the paying cohort
  (`pols_payer`), and `pols_if_apl_init`, the 自動振替貸付 cohort, both scaled by T4.
  `loan_pp_init` is the cohort's average advance, count-free, so `loan_total` starts at its
  product with the cohort. S lets the loan pass CV (point 6, month 10 on), so `Data` accepts that,
  and refuses a loan below 0 or off `apl_on`. The loan is monthly, against an account value
  whose level at each advance the opening state does not carry, so M3's review would hold
  only what that state shows: an advance within what a value the model can compute allows.
  No bound tied to the surrender value holds of a state S reaches, so M7 holds the advance
  to the premiums due from policy month 2 to `d − 1`, each advanced and compounded monthly
  at `apl_int_rate_max`, plus a cent (*Record — M7*, *Departures*, item 1).
- **`av_pp_init`, AV(d) before the premium (BEF_PREM).** S folds the 特別積立金 into AV(120), the
  end of month 119. Under the owner's D6 decision the 10th and 20th anniversaries at the
  valuation date are month 0's first event, at today's σ. So at `d` = 120 and 240 the column
  holds AV before the top-up, and SEC adds the top-up at `t_entry()`.
- **`av0_pp_init`, the 予定利率 shadow fund.** It is a recursion state, and history too (K14), since
  S rebuilds it from today's charge and COI tables. `Data` holds it to `SP(1 − φ)(1 + i0)^(d/12)`
  on SINGLE.
- **`idb_pp_init`, IDB(d − 1):** the ratchet's maximum before the valuation date's monthly
  recompute (LEVEL, `idb_ratchet`). It binds in no month of any point, nor on point 7 with it on,
  since under a flat `ic ≥ i0` the excess only grows. So its K14 test needs an extract above
  `max(0, AV − AV0)`.
- **`premium_jpy0_init`, the yen paid at issue,** `SP × (e(issue) + s·yen_in)`. It is history, the
  base of the 目標額 and of dynamic surrender (SINGLE), and new business fixes it from the path
  at its issue month (D6). No other FX rate is fixed: no state reads a past LEVEL premium's yen.
- **Kept with S's names:** `credit_rate` (ic in force, flat by S's [std]), `guar_floor` and
  `mva_delta` (Δ since the last 積立利率計算基準日, as at the valuation date). The MVA has no
  per-contract locked rate, since the reconstruction fixes `r0` per shape and puts the whole move
  in Δ. A rate path would add MYGA's `credit_rate_init` and `mva_ref_yield_locked_init`, an input
  no twin could check.
- **Derivable, so no column:** the 解約控除, the MVA period's position, `kl`, φ, the dead zone,
  the commission windows, the top-up dates and the prospective `av0_pro_pp`. "Not converted" is
  implied by being in force, and `proj_len()` refuses by name a row whose yen CV meets the 目標額
  at `t_entry()` past the dead zone: S converted it in month −1. There is no state companion,
  since the APL cohort is one aggregate.

*E — rebase* (R1a): 35 sites in 26 cells, since every schedule of S is written in `t`.
- **The clock:** `policy_year`, `age` and `proj_len()`. `prem_months_eff()` takes 終身払 as
  `proj_len()`, which must become the limit from issue, or point 5 stops paying early.
- **Eleven schedule tests:** `prem_charge_rate` (`t < 24`), `prem_due_pp` and `apl_intercept`
  (`t ≥ n`), `special_reserve_pp` (`t == 120`, `240`), `surr_charge_rate` (`t ≥ 120`,
  `t // 12`), `mva_rem` and `mva_rate` (`t % 180`), `low_cv_rate` (`n − t`) and `target_hit`
  (`t < 12`).
- **Five issue events:** acquisition and both initial commissions on `t == 0`, the trail's
  `t < 84` and the renewal's `12 ≤ t < n`.
- **Six bases at `t ≤ 0`,** and `premium_jpy0`'s `fx_rate(0)`.
- **The target:** `target_month`'s scan from 12, its sentinel `proj_len() + 1`, and the four
  count cells that test it.
- **Two D7 moves:** `fx_rate`'s `policy_year(t)`, and `inflation_factor`, whose text stays while
  its clock moves.

13 frame-end tests hold once `proj_len()` counts months left, and no cell looks back `t − 12`.
**The AV chain runs five cells a month,** `av_pp` → `av_pp_bef_sr` → three `av_pp_at` timings →
`av_pp(t − 1)`, against the counts' one. A cold `net_cf` is 4,202 deep on the anchor and 6,907 at
the longest cover on the prospective basis, so SEC writes AV one cell a month, as
`MYGA_US_SEC.av_pp` does (F7).

R2 admits `cv_pp(t + 1)` and `av_pp(t + 1)`, and must admit `target_month()` by reader and cell:
a loop over per-policy values, with no count, read up to 51 months ahead. `av0_pro_pp(t)` is a
**backward recursion**, 902 deep cold, and becomes one loop from the end of cover, in S's order.
Before issue, `lapse_rate_base` raises (policy year 0), and so does `coi_rate` below age 18.
`prem_due_pp` (239.60 due at duration −5), `surr_charge_rate` (0.077), `low_cv_rate` (0.70),
`mva_rate` and `coi_rate` are silently wrong. Each is guarded by `is_active(t)`.

*E — inputs, counts and caps.*
- **The FX path moves to the valuation clock (D7),** as expense inflation does. S reads
  `fx_path_table.csv` at `policy_year(t)`; SEC reads one path at `t`, from `fx_path_sec.csv` keyed
  `(fx_path_id, month)`, through a reader of its own (D8). It is a step function, its last level
  carried forward, at most 21 rows a copy.
- **Each row's copy:** twins read S's path, year `y` at month `12(y − 1)`, so point 7's twin equals
  S. A row restated at `d` reads a copy re-based by `d` (`-M{d}`), and a future row one re-based by
  `−k` (`-F{k}`). That is FIA's form, kept monthly because a mid-year `d` falls between S's steps.
- **The clocks differ by design:** point 7 restated at 60, 125 and 300 moves Σ`net_cf_jpy` from
  `d` by +2.07%, +0.59% and −5.79%. S's TTM there is 138.00, 129.00 and 120.00 against 159.43, and
  the USD ledger is unmoved. `fx_ttm` stays each point's flat TTM, as MYGA's points name flat
  scenarios; all eight ship ¥159.43. Restated rows splice with inflation at 0.
- **Counts:** `pols_if_at`'s `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` have no caller. SEC adds
  `BEF_NB`, new business entering the paying strand, and `AFT_DECR` becomes
  `pols_if_at(t + 1, BEF_NB)`. Acquisition and initial commission are already `× pols_if(0)`, so
  on `pols_new_biz(t)` T1 holds at any count. The checks scale by the count on the books.
- **Caps:** `mort_rate = min(1.0, q × load)`, bound first, binds on point 7 in 24 months from 876,
  so the cap test uses a shipped point and SEC writes `min(q, 1.0)`. `coi_rate` is uncapped, so
  `Data` holds the table to [0, 1]. `lapse_rate = min(1.0, w × f)` cannot bind (0.28 × 2.5 = 0.70)
  and keeps S's order. The dynamic factor's floor binds once, at `t = 0` on point 4; its cap never.

*Splice months:*
- **LEVEL:** 1; 2, 3, 7, 8 and 10 on point 6 (APL from 3 to 7, loan above CV from 10); 11–13;
  23–25 (φ steps); 119–121 (解約控除 ends; the top-up at 120, live on point 5, is the D6 case);
  203, 204, 216 and 228 (`kl`); 239–241 and 299–301 (払込満了); 657, 740 and 876 (fund exhausted,
  AV past SA, the cap); 828, and each last month.
- **SINGLE:** 1; 11–13 (the target test goes live); 32 and 51 (before the hits); 47–48; 83–85
  (the trail ends); 119–121; 179–181 and 359–361 (resets, point 8); 407.
- **Future rows:** −1, −13 and −120.
- **Variants:** SINGLE with `fx_path`, since no shipped point puts FX in a decision, and the path
  moves the targets 52 → 91 and 33 → 71; the ratchet binding, extract-only; the APL with `low_cv`
  off; `yen_in ≠ yen_out`; a target never reached; the dynamic cap; `rate_period_y` 1; and the
  prospective basis with the ratchet on.

*C:*
- **To arrays:** `mort_table` to `[sex, age]` padded from 0, with its first age and ω per sex,
  the first age at which the rate is 1, int `Data` cells; S masks the table per point.
  `lapse_table` to `[shape, policy_year]`, padded at year 0, its last year an int cell. The
  17 × 2 `charge_table` to per-shape vectors, its `low_cv_%d` (a formatted key) to
  `[shape, years]`, padded at 0. The path to `[path, month]` to `read_last_mth`, 1,489, the
  last month a frame reads, a `Data` Reference derived with `t` as `FIA_US_SEC`'s is, each
  level carried forward to it and a row past it held nowhere; beside it each path's first
  month and its first move past `read_last_mth`, which `proj_len()` refuses a frame to
  read. Each array's one reader refuses where S's lookup raised, after the branches the
  lookup came after (*Record — M8*).
- **Decodes:** `shape` to a row code and the SINGLE flag; `sex` to its row; `idb_basis` to
  the prospective flag; `target_action` to two flags, `none` reading as neither; eight
  flags; and `fx_path_id` to its row of the paths, −1 off the path. `currency` stays a
  label, which `Data` refuses but for USD; each label returns S's value of its column.
- **Codes:** the timings `BEF_NB` 0 to `AFT_DECR` 3, then `BEF_PREM` 4 to `AFT_INT` 8, one family
  (R9), with one inner width for the three 2-D caches. The kinds are `DEATH`, `LAPSE` and `ALL`.
  S's total is `claims(t, "DEATH") + claims(t, "LAPSE")`, two kinds, so left to right gives the
  same bits.
- **Python:** per-`t` pandas in `coi_rate`, `lapse_rate_base`, `fx_rate` and the string-keyed
  `charge_param`; `xs(…, level=)` keyword calls in two cells; generators in the checks alone. There
  is no `round`, no `math` and no float parameter. M22's form takes inflation's power and the
  MVA's `(1 + (Δ + A)/(1 + r0))^(−d·rem)`. M8 kept `charge_param` as an engine cell, its
  cache a dictionary, which no compiled cell calls, and wrote the checks' one `sum()` as a
  Neumaier loop in S's order, `pols_exit_total()`.
- **Caches:** `t` to 1,490, from the contract's issue age 0 on SINGLE to ω 113, + 120 + 2; the
  shipped table, from 18, serves 1,274. So the largest ω is a contract Reference, as WOL's is.
  `(t, timing)` and `(t, kind)` are 1,490 × 9, one inner width. `Data` refuses a
  `future_horizon_mth` that is not whole (§4, *Decided at the review of M12*).
- **Refusals:** `proj_len()` refuses the envelope S ignores: issue age 6–80 LEVEL and 0–90 SINGLE
  (past ω, S projects 0 rows), `prem_months` past cover, and a SINGLE point's `rate_period_y`
  outside the References `rate_period_y_min` to `rate_period_y_max`, 15 years, as M7 does
  (*Record — M7*, *Departures*, item 3). `Data` refuses `ic < i0`.
- **Never reached:** `currency`, `pols_if_at` at `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR`, and
  `av_pp_at` at `BEF_PREM` and `AFT_INT`.
- **Stack:** measured at M8, each head bisected cold at the longest frames `proj_len()`
  admits: at most 280 KiB, the SINGLE shape's benchmark fund, 3.66 times inside the 1 MiB
  the tests assert, so nothing is blocked by policy year, and M8 landed before the owner's
  dispatched run (§4, *Decided at the review of M12*; *Record — M8*, *Measured*).

*S's own defects met:*
- **`currency()` has no caller.** An AUD point projects identically; S's test passes only by
  calling the cell.
- **`Data` validates nothing.** A blank flag reads True (`bool(NaN)`): a blank `low_cv` moves
  Σ`net_cf` from −15,314.73 to −12,378.63, every check passing. A blank `mort_adj` is certain
  death in month 0 (`min(1.0, NaN)`), every check passing. A negative SA projects, a fractional
  `issue_age` truncates, and `single_premium` 0 under `dyn_lapse` raises unnamed. `ic < i0` is
  neither refused nor floored.
- **The ledger checks scale by SA, not by the count.** `check_fx_ledger` fails on point 4 at 10⁸
  policies, and at 10¹⁰ points 1, 3, 4, 6 and 7 fail one to three checks each.
- **The APL cohort keeps borrowing** once its net CV no longer covers the premium, its loan above
  CV from month 10, where the contract would lapse. Both models keep it (T1, T2).
- **Lesser:** Δ and ic stay flat across the resets at 180 and 360. `lapse_dyn_factor` ignores
  `yen_out`, which `target_hit` reads. The SINGLE front-end charge is 4.50% at every age, though
  its provenance cites 2.00% at 80–90.

*Names:* a case-insensitive search of the five CSVs, full-width folded, finds none of the 99
publishers, products, riders, document codes and hosts that `sources.md` cites (a planted control
finds 4).

*S tests:* on a scratch copy, with `model_point_table_sec.csv`, `fx_path_sec.csv` and an
`FXWholeLife_JP_SEC/` copy beside S, the product module's 114 tests pass. In the conventions,
`test_every_csv_beside_the_model_is_actually_read` fails, and the SEC copy, registered, fails the
`_S` suffix test too; J5's port, uncommitted at writing, generalizes both. The product module's
`test_an_input_can_be_swapped_without_touching_formulas` writes into the product folder; it
should write beside a copy in `tmp_path`, as WOL's record carried. `INPUT_FILES` pins S's five,
so SEC needs a set of its own.

#### Measurements

- **The full S run:** 0.27 s to read, 8.0 s for all eight points' 3 reports and 5 checks (339,467
  values cached), every check True. The S module: 114 passed in 45 s.
- **Cold `net_cf(proj_len() − 1)`,** on a model just read:

  | Point | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
  |---|---|---|---|---|---|---|---|---|
  | Depth | 4,202 | 4,202 | 2,742 | 2,837 | 3,542 | 3,902 | 5,395 | 2,044 |

  AV runs five cells a month, and six on point 7, with `av0_pro_pp`. At issue age 18 female over
  1,152 months: 5,762, and 6,907 on the prospective basis.
- **Count chains:** `pols_payer(839)` 843; `pols_if_apl(779)` and `loan_total(779)` 790;
  `av0_pp(707)` 713; `av0_pro_pp(1)` 902, backward; `pols_payer(32)` on point 4, 69, through
  `target_month()`.
- **S's ascending sweep:** 11 levels on points 1, 2 and 5; 12 on 8; 15 on 6; 70 on 3 and 4; 906
  on 7.
- **The APL loan dropped (point 6):**

  | `d` | Death claims | Surrenders | `net_cf` from `d` |
  |---|---|---|---|
  | 24 | +10.78% | −8.02% | −2,035 |
  | 120 | +10.53% | −4.07% | −3,310 |
  | 239 | +1.73% | +0.95% | −899 |

  Folding the cohort into the payers instead moves premiums +1.08% and +1.23%, and `net_cf`
  −2,581 on −25,600 and −3,547 on −52,002.
- **AV0 restarted at AV (point 5):** death claims −0.29%, −1.26%, −1.26% and −4.39% at `d` = 60,
  119, 121 and 239.
- **SINGLE with the path on, in force at 24:** on the valuation clock the targets move 91 → 80
  and 71 → 33. With the yen premium at today's TTM (¥15,050,000 against ¥15,993,000) they move to
  74 and 33, and point 4's `net_cf` from `d` goes from −69,253 to −56,623.
- **Large counts:** every check passes at 10⁶. The worst FX residual is 0.125 at 10⁸ and 32 at
  10¹⁰.
- **The Data battery, 18 malformed points:** 14 project with every check passing, 2 fail a check,
  1 projects 0 rows and 1 raises.

#### Record — M7, done 2026-12-08

Built in three commits on `jp-sec/savings`, as J2 and §7 ask: `FXWholeLife_JP_S` copied
with only `_name` changed (`4d175b4`), the enhancement (`b79eadb`), and the Phase 1
fingerprint frozen alone (`3ca67a7`), on `e08a79b`, the record of Endowment's C step. The
branch base did not move during the work: `git rebase claude/sharp-galileo-4xqc1l` before
the gate found the branch up to date. The enhancement was remade twice, the fingerprint's
commit replayed onto each remake unchanged. The first commits left to the full grid one
kind of case, which the faults had caught there alone (*Faults*, E28): the first remake
runs the domain test's two cases where the clamp's floor and cap meet by default, and drops
two names no test read, its message's counts with them. The gate and the faults' last run
ran on that tree, `ae3307a`, whose default run took 317.7 s beside another stream's work
and 334.0 s alone, past J6's five minutes on a machine then running a fifth to a quarter
slower than earlier in the day. The second remake reads every input out of order at once by
default, in one model, and each alone on the full grid (*Departures*, item 16), the one cut
found that keeps every kind of case. On the build's final tree, `3ca67a7`, which differs
from `ae3307a` in the test module alone, the module ran again by default and on the full
grid, both checks of the committed files ran again, and so did the two faults held to the
test the second remake changed. By default it stood past J6 by about a second alone,
300.8 s. One agent built it, with §4's W1 probe run on the enhancement's model, injecting
161 faults: 156 caught, three equivalent at stage E, one passing T6's shared floor by
design and caught by the fingerprint as the same fault against it, and one no longer
applying (*Faults*). The review's rework added two commits on `3ca67a7`, `efa1019` and
`4233c4a`, the base still `e08a79b` (*Review and rework*): the four commission rates
refused by name when not finite, the APL advance's bound counted from policy month 2, the
tests holding what the review found them missing, and the two cuts that keep every kind of
case. With the cases it added, the default run took 216.9 s below a load of 2, within J6's
five minutes, and about 288 s at the build's speed, the machine then running a quarter
slower (*Measured*). No shipped number moved: the fingerprint is reproduced, unchanged. The
rework injected 15 faults and ran 8 of the build's again, every one caught. The five
commits landed as built, by fast-forward.

| Step | Commits |
|---|---|
| The copy | `4d175b4` |
| The enhancement | `b79eadb` (first `49204b3`, then `aaaa13b`) |
| The fingerprint | `3ca67a7` (first `07d05e6`, then `ae3307a`) |
| The review's rework, findings 7 and 8, the model's changes | `efa1019` |
| Its findings 1 to 6, the tests and J6 | `4233c4a` |

**What exists now.**
- *`FXWholeLife_JP_SEC` at stage E.*
  - `Projection` has 121 cells. It keeps all 108 of `FXWholeLife_JP_S`'s: 7 unchanged
    (`sex`, `sum_assured`, `single_premium`, `yen_in`, `yen_out`, `coi_rate_mth`,
    `guar_floor_mth`), 50 with a new docstring only, and 51 rewritten. It adds 13:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `end_mth` (S's frame from issue, `12 (ω − x + 1)`, to the end of the terminal age),
      `is_active` and `pols_new_biz`;
    - the opening state's six accessors, `pols_if_apl_init`, `loan_pp_init`,
      `av_pp_init`, `av0_pp_init`, `idb_pp_init` and `premium_jpy0_init`, each 0 on a point
      not yet in force, where new business fixes the yen paid at issue from its issue
      month's rate (`premium_jpy0`).
  - Lower-case References hold the contract's bounds, which `proj_len()` checks, ints that
    only a refusal reads: `issue_age_min_level` 6 and `issue_age_max_level` 80 on the LEVEL
    shape, `issue_age_min_single` 0 and `issue_age_max_single` 90 on the SINGLE [S1] [S4];
    `omega_age_max` 113, the female terminal age of the shipped table, the last age the C
    step's arrays will hold (§4, the terminal age set by a Reference at this E step); and
    `rate_period_y_min` and `rate_period_y_max`, 15, the one 積立利率適用期間 whose
    市場価格調整 table is published [S3]. `apl_int_rate_max`, 0.08, is the 年8% the 約款
    caps the APL's interest at, a float. The three References the projection counts months
    with, `target_dead_zone_mths`, `comm_renewal_start` and `comm_trail_years`, are the
    floats 12.0, 12.0 and 7.0 where S's are ints, refused when not whole.
  - `Data` has 9 cells. It keeps S's six, `model_point_table` and `fx_path_table`
    rewritten and `input_dir`, `mort_table`, `lapse_table` and `charge_table` with a new
    docstring only, and adds three, `mort_age_first`, `lapse_last_year` and
    `charge_item_count`, which check their tables before a projection cell reads them: the
    mortality table's ages whole and one row an age for each sex, each with a terminal
    age; the lapse table's policy years whole and one a year from 1 for each shape; each
    charge once for each shape and in its range; each fault named by its lines. It reads
    `model_point_table_sec.csv` and `fx_path_sec.csv`, and holds `future_horizon_mth`,
    120.
- *The opening state* (D6), each column documented in `model-sec.md` with its instant: S's
  state entering month `d`, before any month-0 event.
  - `policy_count`, S's `pols_payer(d)`, the paying strand, and `pols_if_apl_init`, S's
    `pols_if_apl(d)`, the 自動振替貸付 cohort beside it, as uklib's WOL_UK_SEC counts its
    paid-up strand beside its count; both scale under T4. A point wholly on the APL counts
    0 payers.
  - `loan_pp_init`, S's `loan_pp(d)`, the cohort's average advance, count-free, so that
    `loan_total` opens at its product with the cohort.
  - `av_pp_init`, S's `av_pp_bef_sr(d)`: the 積立金 before the month's premium and before
    any 特別積立金 due at the valuation date, which month 0 adds first, at today's σ (the
    owner's D6 decision), on points 13 and 14 at the tenth and twentieth anniversaries.
  - `av0_pp_init`, S's `av0_pp(d)`, the 予定利率 benchmark; `idb_pp_init`, S's `idb_pp(d −
    1)`, the ratchet's running maximum before the valuation date's recompute;
    `premium_jpy0_init`, S's `premium_jpy0()`, the yen paid at issue on a SINGLE point, the
    base of the 目標額 and of the dynamic surrender.
  - `fx_path_id`, the path of `fx_path_sec.csv` a point with `fx_path` reads.
  - `credit_rate`, `guar_floor` and `mva_delta` keep S's names, as at the valuation date.
    No column holds a state the model derives (§6.5), and no companion: S's cohort carries
    its advances as one aggregate.
- *The strands, the advance and the fund.* Each runs one cell a month back to `t_entry()`,
  reading the month before first: the paying strand, which new business joins in its issue
  month, `pols_new_biz(t)` at `duration_mth(t) = 0`; the cohort, which the paying strand's
  non-payers enter each month the APL intercepts; the aggregate advance, `loan_total`,
  each month's premium advanced on the cohort and then its interest, entrants bringing no
  advance; the fund, `av_pp`, S's five cells' floats formed in one, as `MYGA_US_SEC.av_pp`
  forms its account value; its benchmark `av0_pp`; and the ratchet's `idb_pp`. The
  prospective benchmark, `av0_pro_pp`, is one loop from the end of cover in S's order. The
  timings gain `BEF_NB`, `AFT_DECR` is `pols_if_at(t + 1, "BEF_NB")`, and `pols_if` stays
  S's `BEF_DECR` total. The FX path is an input on the valuation clock, `fx_path_sec.csv`
  keyed `(fx_path_id, month)`, S's path at its policy year `y`'s month `12 (y − 1)` and each
  row's copy re-based by `d` (`-M{d}`) or `−k` (`-F{k}`), as `FIA_US_SEC`'s index paths
  are (D7, D8); expense inflation runs on the valuation clock.
- *Outside cover* every flow and count is 0, no rate is read at an age or a policy year the
  policy does not have, the APL intercepts nothing and `lapse_dyn_factor` is 1; before issue
  the fund, its benchmarks, the uplift, the charges and adjustments of the month, the rate
  of exchange and the target are 0 or off. From the end of cover each value holds what S
  holds at `t = proj_len()`, which S's surrender ledger reads.
- *The checks.* `check_pols_roll_fwd`, `check_cv_ledger`, `check_net_cf` and
  `check_fx_ledger` scale their tolerances by `max(policy_count() + pols_if_apl_init(),
  1)`, both strands carried in, where S's are a policy's; the yen ledger's reads the rate
  of the point's first month, `fx_rate(t_entry())`, where S's reads month 0's. The fund's
  check holds a per-policy amount and keeps S's. `check_pols_roll_fwd_resid` reads
  `pols_if_at(t + 1, "BEF_NB")`, the next month's new business no part of month `t`'s
  movement, and the check holds the count left at the frame's end, the exits against the
  count on the books and every month's residual.
- *`model_point_table_sec.csv`*, 28 rows generated from FXWholeLife's `SecSpec`:
  - the 8 twins of S's points, every one new business;
  - 19 derived rows at S months (1, 125), (1, 740), (2, 228), (2, 657), (5, 120), (5,
    240), (6, 5), (6, 10), (6, 241), (7, 125), (7, 300), (7, 876), (3, 24), (3, 51), (4,
    32), (8, 84), (8, 180), (8, 361) and (8, 396): §6.5's splice months a committed row can
    hold, each named in `model-sec.md`, among them the anchor cell where its fund passes
    the sum assured, the 低解約返戻金 point at a ramp step and with its fund exhausted, the
    特別積立金 due at the valuation instant on both anniversaries, the APL point with its
    cohort borrowing past its value (point 16, $2,256.35 a policy against a value of
    $2,093.17) and past 払込満了 (point 17, $173,307.38 against a fund of $131,808.68), the
    path point at 払込満了 and in its terminal age, the targets the month before their hits,
    and the SINGLE point at the trail's end, across its 積立利率計算基準日 and in its last
    year;
  - one future row, S point 7 issued 13 months on, on the path re-based by `−13`.
- *`fx_path_sec.csv`*, 55 lines: S's path on the valuation clock, `strengthening`, 21
  levels, and its copies re-based by `−13` (21), 125 (11), 300 (1) and 876 (1).
- *The spec* in `jp_sec_support.py`, between the markers: the derived and future months
  above; `state`, `policy_count` S's `pols_payer(d)` and `_FX_WHOLE_LIFE_STATE`'s six and
  the path's id; `twin_state`; the paths' builder, `_fx_whole_life_paths`, through
  `shift_months`; and `c4_also`, `_fx_whole_life_c4_also`, asking the count at its four
  timings, the fund at its five and the claims at both kinds and in total, in every month
  (`_FX_WHOLE_LIFE_CODED`).
- *`tests/test_fx_whole_life_jp_sec.py`*, 58 tests and 551 cases in the settled forms:
  - T2 on a core of 11 splices and a full grid of 150, over S's eight points and eight
    variants in a copy of its table: 9 and 10, points 3 and 4 on the FX path, the
    conversion at 91 and the surrender at 71; 11, point 6 without the 低解約返戻金特則, the
    APL intercepting to 払込満了; 12, point 4 paid out at the plain TTM; 13, point 3 at a
    target of 2,000%, never met; 14, point 4 without the target, the dynamic surrender at
    its cap; 15, point 8 at a one-year 積立利率適用期間, no 市場価格調整, admitted by the
    splice's References; 16, point 7 with the ratchet on the prospective uplift;
  - T3 on a core of 3 futures, 34 in all: the converting target issued at the horizon, the
    APL point a month on, and variant 10 a month on, its multiplier at its floor;
  - T4: the roll-forward through both strands and new business, `result_pols` against S's,
    both strands at 2.5, and the checks closing on ten billion policies, and by default on
    four rows more: the APL point at 241 at 10¹⁰ and at 10 at 10¹², their paying counts
    set to 0, wholly on the APL; the point at 10 with one paying policy beside its cohort
    of 10¹²; and the converting target point issued 120 months on (*Departures*, item 8);
  - T5: 93 malformed rows, 46 malformed tables, 11 points the contract does not issue, 8
    covers the tables cannot give, the terminal age at the first of two ages at q = 1, 4
    points the model cannot price, 9 histories, a cover ended at the valuation date, 23
    References at their ranges' edges (15 by default), 21 References not finite at 70
    values (21 by default), each refused on every point before any other refusal, 12
    values no point refuses (4 by default), `apl_int_rate_max` set lower, the horizon, the
    edges of the interface and every state S reaches;
  - T6; the rules (R1, R2 and D3 on the splice grid); the cold chains at the longest frame
    `proj_len()` admits on each shape and the refusal scan, by default on one cold trace a
    head (*Departures*, item 16); K14's history tests (the advance, the fund and its
    benchmark, the uplift and the yen paid at issue read and not rebuilt, the last at both
    its readers, the 目標額 and the dynamic surrender, under References of their own), the
    path and inflation on the valuation clock;
    the caps in both models and a NaN that reaches each cap and floor; each check failing a
    residual that is not a number, a count left NaN at the frame's end among them; a power
    past the largest float; the values outside cover; the block; the extract without the
    generator's columns, each refusal naming its point by its label; the inputs read out of
    order, all at once by default and each alone on the full grid (*Departures*, item 16);
    the cash flow's terms in S's order on a row where their order shows; the runner and its
    block; the docstrings; the shared tables; core reach; C4's also; and the fingerprint,
    the core points' reports read off the committed model's sweep.
  - By default 294 pass and 257 skip; with `JPLIB_SEC_FULL=1` 551 pass.
- *Beside it:* `run_sec.py` (one point, or `--block`; `--cython` stopping with the tool's
  message at stage E), printing ASCII alone; `model-sec.md`, its interface, two clocks,
  points, counts, chains and departures; the registry entry directly after
  `FXWholeLife_JP_S`, `{"twin": "FXWholeLife_JP_S", "stage": "E"}`, and its input files;
  the conventions' four comment sentences (no extra point assertion, `pols_if` at
  `BEF_DECR`, the twins bit for bit under either `sum()`, the frame ending at `end_mth()`),
  so that its 32 cases pass and 1 skips (no notes-orientation companion cells); the
  `sec_jp` job's module list, `fx_whole_life` in registry order; the scaffolding's pages;
  and jplib's index row and a sentence of its SEC paragraph. The compiled conventions take
  nothing at stage E.

**Departures and precisions.**
1. *The APL advance's bound* (§6.5's open question; *Record — M3*, *Departures*; *Review
   and rework*, items 2 and 8). No bound tied to the surrender value holds of a state S
   reaches: S's cohort borrows past its value from policy month 10 on point 6 (point 16
   carries $2,256.35 against a value of $2,093.17), and the value at each past advance is
   not carried. So `proj_len()` holds the advance per policy to the premiums due from
   policy month 2 to `d − 1`, each advanced and compounded monthly at `apl_int_rate_max`,
   plus a cent: the most any month's interception at any rate the 約款 allows can have
   advanced, since entrants bring no advance and dilute the average. No history `Data`
   accepts advances an earlier premium, as `proj_len()`'s docstring derives from S's
   formulas: the fund is 0 at issue, so the surrender value at policy month 0 covers no
   premium, no policy is intercepted then and the cohort is empty at policy month 1, and
   the first premium a cohort can owe is policy month 2's. The bound is computed in
   `loan_total`'s own order, the premium advanced then the month's interest (§4, *Decided
   at the review of M11*, a bound on a computed value in its cell's own order). Point 16's
   bound is $4,611.68, more than twice its advance; point 17's, past 払込満了, $317,515.88
   against $173,307.38, no premium counted past the premium term and the interest
   compounded at the ceiling there too. The history test refuses an advance two cents past
   each bound by the whole message and projects one 0.9 of a cent past, the cohort's
   balance the one its columns carry; every state S reaches is accepted at the 約款's 8%
   ceiling by default and at the shipped 2.75% on the full grid (the every-state test).
   The rate the advance grew at before the valuation date is history, checked only
   against the ceiling.
2. *No state is held to half a check's tolerance* (§4, *Decided at the review of M11*): no
   check reads a bound this model puts on a state. The advance's bound and the SINGLE
   benchmark's, the single premium net of the 契約初期費用 rolled up at the floor, are
   history held to a cent, and a target met at the valuation date is refused outright.
   The one bound on a computed value, the 市場価格調整's base above 0, is taken in
   `mva_rate`'s own order, `1 + (Δ + A) / (1 + r0)`, float for float.
3. *`rate_period_y` is refused in `proj_len()`, by References,* where §6.5's C list has
   `Data` refuse `rate_period_y ≠ 15`: the range is the contract's, as the issue ages are,
   and a Reference bounds it, as Term's template asks of a menu a Reference holds (*Record
   — M1*, *Carried*). `Data` refuses a declared rate below its floor (`ic < i0`), as §6.5
   asks.
4. *Every Reference a point reads refused when not finite, or failing a check* (§4,
   *Decided at the review of M5*, item 1; *Review and rework*, item 7). `proj_len()`
   refuses, first, on every point, each of 21 by name: the 7 bounds also when not whole,
   and the dead zone, the dynamic surrender's three, the APL's three, the tolerance, the
   four commission rates and the two commission windows when not finite, each read with
   the issue age past its bound, so that the refusal is held first (§4, *Decided at the
   review of M11*). Each commission rate is read by one shape alone, the initial and
   renewal rates by the LEVEL shape and the initial and trail rates by the SINGLE, so that
   unrefused a rate not finite is taken without a word on every extract of the other
   shape, the dependence on the extract the item names; the first commits held them, and
   the rework refuses them. The three expenses and the inflation are not refused: each
   fails `check_net_cf` on every point it reaches and moves no number on the rest, as
   Endowment's expenses and commissions do after its rework and Cancer's after its own
   (*Record — M5*, *The W1 probe*; *Record — M11*, *Against Decided at the review of M5*,
   item 1), held by the held test (`HELD_NONFINITE`): each expense reaches every point,
   and the inflation every point whose frame reaches the valuation date's first
   anniversary, all but point 27. `Data.future_horizon_mth` is refused by `Data`.
5. *A NaN kept at each floor in S's operands* (§4, *Decided at the review of M11*):
   `charge_coi`, `av0_pp`, `benefit_pp`, `idb_pp`, `special_reserve_pp`,
   `surr_charge_rate`, `claims` and the dynamic clamp take S's operands in S's order where
   the value is a number, and the value where it is NaN; the caps are S's, bound second
   since M0 item 0. The surrender ledger's rebuild keeps S's `min(loan_pp(t), cv)`: a
   surrender value that is NaN reaches its residual through `cv * pols_lapse(t)` whatever
   the `min` holds, so a guard there moved nothing, and the fault meant for it found so
   (*Faults*, D14).
6. *The chains one cell a month* (F7, D5): S's fund ran five cells a month, through
   `av_pp_bef_sr` and three `av_pp_at` timings; `av_pp` now reads `av_pp(t − 1)` first, as
   `MYGA_US_SEC.av_pp` does, and `av0_pro_pp`, S's backward recursion, is one loop from
   the end of cover in S's order. The uplift's own chain runs only on inputs that charge
   the LEVEL shape no 保障部分: charged, the fund forms each month's uplift through the
   charge's amount at risk before the ratchet reads the month before. The advance recurses
   through its average only where its cohort is in force, so the cold-chain test calls it
   in the terminal age's first month, the cohort's last (*Measured*).
7. *The advance per policy stays S's quotient,* `loan_total / pols_if_apl`, against Term's
   template rule that a share of the issued cohort a per-policy value reads is a chain of
   its own (*Record — M1*, *Carried*): the advance is an average over a cohort that
   entrants dilute each month, not a share, so no count-free chain gives it. The twins
   hold S's floats; T4 at 2.5 moves it by at most 6.3e-15 of itself, which it allows it
   (`QUOTIENTS`), and no other per-policy value moves.
8. *The tolerances scaled by the count on the books* (*Record — M3*, *Carried*; *Review
   and rework*, items 3 and 4). At 10⁸ and 10¹⁰ policies on the committed points the worst
   residual passes its unscaled tolerance: the roll-forward's 17.6 and 1,818 times, the
   yen ledger's 7.8 and 2,007, the cash flow statement's 0.08 and 4.9, the surrender
   ledger's 0.01 and 1.22; scaled, every check holds. And by default on four rows no
   committed point gives, every check closing on each. The APL point at 241 at 10¹⁰ and at
   10 at 10¹², their paying counts set to 0, wholly on the APL, where the count on the
   books is the cohort's alone: the roll-forward's worst residual passes its unscaled
   tolerance 1,967 and 115,633 times, the yen ledger's 0.49 and 63 times, and the cash
   flow statement's residual is 0, with no premium to rebuild. The surrender ledger's is 0
   on both but in the first month at 10, the one month its surrender value, $2,305.02 a
   month on, exceeds the advance, $2,256.35, and there it is one rounding: 1.68 times its
   unscaled tolerance with the committed advance, and from 0.46 to 9.0 times with the
   advance or the fund a last bit or a few off. So the same point with one paying policy
   beside its cohort of 10¹², where a tolerance scaled by the paying count is the unscaled
   one, holds it: the surrender ledger's worst passes it 110 times, in 600 of the 770
   months, unmoved by those changes. And the converting target point issued 120 months on,
   at 10¹⁰: the yen ledger's tolerance is taken at the rate of its first month on the
   books, where a rate of 0 before its issue would leave `roll_fwd_tol` times the count,
   10, which its worst residual, 32 yen, passes.
9. *Order where it shows* (§4, *Decided at the reviews of M10, M4 and Term's pool*, and at
   the reviews of M5 and M6). No cell sums over a table's rows: each table is read by key,
   the paths sorted by month to place a rate, never to sum one, and the out-of-order test
   reads every input reversed. The claims' total is two kinds, one float in either order.
   The model's one `sum()` is S's, over the same terms in the same order. The one total
   whose order shows on an accepted input is the cash flow's, `net_cf`, S's six terms left
   to right: on S point 3's twin at a target of 80% with the dead zone at 0, which meets
   the target in month 1, premiums, claims and the conversion all nonzero, S's order gives
   $6,052.537604119323 and the claims and the conversion swapped …321. The order test
   holds that row against S, bit for bit; on the committed points no order shows.
10. *S's defects kept* (§6.5, *S's own defects met*), so that the twins and the splice hold
    without exemptions: the APL cohort borrowing once its net value no longer covers the
    premium; the declared rate and the rate move flat across each 積立利率計算基準日; the
    dynamic surrender at the TTM less the spread whether or not the 円支払特約 is attached;
    the SINGLE 契約初期費用 4.5% at every age; `currency()` read by no formula. `Data`
    refuses what S misreads without a word: a blank flag, an AUD point, a fractional issue
    age, a blank mortality factor, a declared rate below its floor, a sum assured of 0 or
    less.
11. *The mortality cap binds in both models*: on point 20, the path point at 876, from its
    first month; the cap test uses that committed point, as §6.5 asks.
12. *The 市場価格調整 past the largest float*: at a rate move of −0.5 and a damping of 100
    on the converting target point the power overflows at `t = 1`, and the cell raises
    Python's message in M22's form. On point 3 the checks close at a rate move of −0.5;
    at −0.9 the value reaches 2.2e14 and the yen ledger's residual of 1.0 fails it, at
    −1.0 7.4e20; the frame refuses only a base at or below 0, where the power is complex.
13. *Record — M3*'s *For Endowment (M5) and FXWholeLife (M7)*, item by item:
    - the two instants of every balance and a dense companion: each balance here has one,
      entering month `d` before any month-0 event, since the advance rolls monthly and
      holds no year-opening balance, and the one event a month 0 can bring, the
      特別積立金, is month 0's (D6); no companion, S's cohort carrying one aggregate
      advance;
    - the searches from `anniv_first()` and an anniversary at the valuation date as month
      0's event: no search, every chain running monthly back to `t_entry()`; an
      anniversary at the valuation date is month 0's, the 特別積立金 at 120 and 240 (T2,
      the core's (5, 240), and points 13 and 14), the 積立利率計算基準日 (the core's (8,
      360)) and the 解約控除's end at 120;
    - a draw held to at most the elected share of the value: FXWholeLife has no draw, and
      its advance is held by item 1;
    - the basis a column per point: S's are already, `credit_rate`, `guar_floor`,
      `mva_delta`, `rate_period_y` and `idb_basis`;
    - the value recursions as loops in one cell: `av0_pro_pp` (item 6);
    - a count where S returns a `range`: S returns none;
    - the tolerances scaled by the count on the books, T4 where each unscaled tolerance
      fails, on a row whose payers have left: item 8;
    - the whole-table tests on a core of points: `GRIDS`, `CORE_POINTS` and `KEYED_POINTS`;
    - the every-state test by default at the edges of each event's window on the points
      whose state is more than a count, `STATEFUL_POINTS` (3, 4, 5, 6 and 8), and on the
      full grid at every anniversary and the months either side;
    - the splice's tests and S's each in a class whose fixture releases its points:
      `TestTheSplice` and `TestBesideS`;
    - a carried cohort's balance held to the value its last test ran on: S's cohort
      borrows past its value, so the advance is held to the premiums instead (item 1);
    - the basis rates held to 0 or more, so that the death benefit's floors bind nowhere
      the model accepts: `Data` holds both rates to 0 or more, and the edges test projects
      a basis at 0; but the floors that bind here are the cohort's, its death benefit and
      its surrender value net of its advance, by S's design, at the shipped References: on
      points 15 to 17 the surrender's from policy month 11 and the death benefit's from
      305, to the cohort's end. T2 and the twins hold S's floats there, and the NaN-cap
      test each floor's order (D12, D13). A sum assured of 0 is refused by `Data`, so no
      test puts it there;
    - every floor and cap written with the value first: as M11's rule now reads it (item
      5).
14. *Term's template* (*Record — M1*, *Carried*): a bound written second is refused when
    not finite, the dynamic clamp's floor and cap among the 17; each check whose residual
    rounds on the count takes its tolerance times the count; the spec gives its `c4_also`;
    the contract's menu is held whole, `rate_period_y` by References (item 3); and each
    divisor a column brings is refused at 0 by name, by `Data`: the single premium and the
    yen paid at issue on a SINGLE point, the TTM and the path's rates; the cohort's average
    divides by its count only where the count is above 0. The cohort's share rule is item
    7.
15. *Names.* Before the enhancement's commit, a case-insensitive, NFKC-folded search of the
    product's seven CSVs (`charge_table.csv`, `fx_path_sec.csv`, `fx_path_table.csv`,
    `lapse_table.csv`, `model_point_table.csv`, `model_point_table_sec.csv`,
    `mort_table.csv`) for 110 publisher, product and document terms drawn by hand from
    `sources.md` (the carriers in Japanese, romanised and as domains; the product and
    option names; the document codes and file names) found no hit, and a control list of
    terms the files do hold, folded the same way, found each. The gate searched again on
    `ae3307a`, whose CSVs `3ca67a7` keeps: no hit; the same search with two control terms
    added, an upper-case `STRENGTHENING` and a full-width `ｓ１１`, found each in the files
    that hold them, and nothing else. The paths' keys are `strengthening` and its re-based
    copies, `-M{d}` and `-F{k}`.
16. *Every input read out of order at once by default* (J6; §4, *Decided at the review of
    M11*, the cuts that keep every kind taken first). The out-of-order test read each of
    its six inputs alone by default, the model point table's rows and its columns, the
    mortality ages, the lapse years, the charge items and the path months, each a model
    read and projected on `KEYED_POINTS`: 31.2 s and 31.5 s of the default run on
    `ae3307a`. By default it now reads all six out of order at once, in one model
    (`EVERY_INPUT`), 5.1 s to 5.8 s, every reader still reading its table out of order;
    the full grid reads each alone as well, which names the reader a failure is in. No two
    cases edit the same input, which the module asserts as it loads. The paths left in the
    file's order (I16) fail the merged case (*Faults*). The review's rework took the two
    cuts more that keep every kind (*Review and rework*, item 6). The cold-chain test and
    the refusal scan each read the model eight times and traced the same heads cold; by
    default both now read one cold trace a head, `cold_traces`, a module fixture, on the
    cold-chain test's row, the LEVEL shape paying for 240 months issued 120 months on,
    1,416 months, each test kept whole, the scan's held cells the same six as on the row
    it traced before, the LEVEL shape issued now; on the full grid the cold-chain test
    traces its other frames and the scan the SINGLE shape issued now. And the fingerprint
    reads the core points' reports off `sec_read`'s sweep, which keeps them as it releases
    each point, the other 24 projected as before. Neither changes a statement
    `check_sec_harness.py` compares, `jp_sec_support.py` being unchanged, so neither was
    left out.

**Measured.** On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas
3.0.5, numpy 2.5.3, beside another stream's work; each time from `wait4` with the peak of
the process, by a script of the builder's, and the 1-minute load at start and end. J6 on
the final tree comes first; the rework's other runs are under *Review and rework* (*The
rework's gate*), and the rest is the build's:
- *J6 on the final tree, within it.* The module by default on `4233c4a`, 294 passed and 257
  skipped: in the rework's gate, beside the other stream's `doccheck.py`, 333.5 s (334.5 s
  wall), its peak 1,405 MiB, the load 1.00 to 2.04; then again below a load of 2, as J6
  asks, alone at its start, the load 0.85: 216.9 s (217.5 s wall), 1,405 MiB, another
  stream's script starting 10 s in and running beside it to its end, the load 2.14 there.
  So it runs within J6's five minutes, by 83 s. The machine ran a quarter faster than at
  the build's gate: the 32 of both runs' 40 slowest durations whose tests the rework left
  alone came to 168.8 s on the build's run at 300.8 s (*below*) and 127.0 s on this one,
  0.75 of it, so that at the build's speed the final tree's run would take about 288 s,
  within five minutes still.
  - Where it goes, by pytest's durations, on the run at 216.9 s: the fingerprint test,
    16.2 s, and 3.9 s closing the committed model after it; T4's scaling on the core,
    12.8 s; T2's fixture, 12.2 s; the runner's two interpreters, 11.7 s; ten billion
    policies, its four rows more among them, 8.6 s; T6's generation, 8.1 s; the float keys,
    7.1 s with the keyed reports' fixture; the extract, 6.2 s; the cold chains, the shared
    trace among them, 6.1 s; the committed rows against S, 6.1 s; the edges, 5.9 s; the
    committed model's cold sweep for the closed-form test, 5.7 s; every input read out of
    order, 3.9 s; C4's also, 3.8 s; every state S reaches, 3.6 s; the terminal age, 1.4 s;
    and the refusal scan under 1.4 s, below the 40 slowest.
  - The two cuts (*Departures*, item 16): the cold chains and the refusal scan, 7.5 s and
    8.4 s on the build's run, take 6.1 s and under 1.4 s; the fingerprint test and the
    close after it, 27.7 s and 6.5 s, take 16.2 s and 3.9 s. At the build's speed the pair
    saves at least 6 s, and the fingerprint test about 6 s and the close after it 1.4 s.
- *J6 at the build, standing past it.* The module by default on `3ca67a7`, 291 passed and
  257 skipped, alone: in 300.8 s (301.6 s wall), its peak 1,762 MiB, the load 0.66 to 1.00;
  and in 301.8 s (302.7 s wall), 1,763 MiB, the load 1.03 to 2.05, another process starting
  in its last minute. Beside the other stream's benchmark, on the same files before their
  commit, 305.6 s (306.5 s wall), 1,762 MiB, the load 1.53 to 2.00. On `ae3307a`, 296
  passed and 251 skipped: in the gate, beside the other stream's work, 317.7 s (318.5 s
  wall), 1,762 MiB, the load 1.17 to 2.00; alone, 334.0 s (334.9 s wall), 1,762 MiB, the
  load 0.85 to 1.11. Earlier in the day the same tests had run in 270.8 s on `aaaa13b`'s
  files, the fingerprint test projecting every point before failing on its empty block, and
  in 278.0 s as the faults' baseline, on a scratch copy of `ae3307a`, each beside the other
  stream's work: by the gate the machine ran a fifth to a quarter slower, and at its
  earlier speed `3ca67a7`'s default run would take about 245 to 250 s.
  - Where it goes, by pytest's durations, on the run at 300.8 s: the fingerprint test,
    27.7 s, and 6.5 s closing the committed model after it; T4's scaling on the core,
    16.1 s; T2's fixture, 15.5 s, S read on the variants' table, the core's rows generated
    from it and SEC read; the runner's two interpreters, 15.3 s; T6's generation, 11.4 s;
    the float keys, 10.0 s with the keyed reports' fixture; the extract, 9.2 s; the edges,
    8.7 s; the refusal scan, 8.4 s; the committed rows against S, 8.3 s; the committed
    model's cold sweep for the closed-form test, 8.3 s; the cold chains, 7.5 s; ten billion
    policies, 7.4 s; every input read out of order, 5.0 s; C4's also, 4.8 s; every state S
    reaches, 4.1 s; and the core's 11 splices and 3 futures, 1.8 s to 3.8 s each.
  - Why it stood past J6: the out-of-order merge (*Departures*, item 16) saved about 26 s
    and keeps every kind of case. Every other test ran by default on the least its kind
    allows: `CORE_POINTS`, the four on which every flow and counted cell is nonzero
    somewhere; `KEYED_POINTS`, two; T2's core at the reach its test asserts, S swept a
    point at a time as its cases ask; the cold chains on one frame; the runner on one point
    and the core's block. Each test listed above was its kind's one case in the default
    run, so the build's record held that a further cut moved a kind of case to the full
    grid, and the module stood past J6, by a second, as §4 (*Decided at the review of M11*)
    has it. The review found two cuts more that keep every kind, which the rework took
    (*above*).
- On the full grid, `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: on `3ca67a7`, 548 passed,
  in 1,718.4 s (1,719.2 s wall), its peak 1,975 MiB, the load 0.67 to 1.00; on `ae3307a`,
  547 passed, in 1,662.4 s (1,663.3 s wall), its peak 1,975 MiB, the load 2.00 to 1.02.
- jplib's suite without the SEC modules, `-m "not cython"`, 1,460 passed, 16 skipped and
  16 deselected, in 962.8 s (966.5 s wall), its peak 3,137 MiB, the load 1.02 to 1.00.
- The conventions' `FXWholeLife_JP_SEC` cases, 32 passed and 1 skipped (no
  notes-orientation companion cells), in 53.7 s (64.8 s wall), its peak 2,272 MiB; on
  Python 3.11.18 (a venv) the same, in 45.8 s (56.0 s wall), 2,209 MiB; the twins agreeing
  with S bit for bit, at rtol 0 and atol 0, in all 367,855 values S caches on its eight
  points, on both Pythons.
- `doccheck.py`, 577 pages and 0 warnings or errors, in 282.2 s, its peak 1,540 MiB, the
  load 1.02 to 1.00.
- `gen_sec_points.py --check FXWholeLife_JP_SEC`, 9.9 s, its peak 429 MiB, and
  `gen_sec_fingerprint.py --check FXWholeLife_JP_SEC`, 33.1 s, 1,555 MiB; on `3ca67a7`,
  9.2 s and 31.9 s.
- The faults' last run, on `ae3307a`, 49 min 26 s, and the rework's, its 23 and their
  baseline, 5 min 32 s; the W1 probe, 622.1 s on the enhancement's model and 438.4 s on
  the final tree's (*The W1 probe*).
- *Cold chains,* on a model just read, at the longest frame `proj_len()` admits on each
  shape, by modelx's stack trace: the LEVEL shape from 6, 1,296 months issued now and
  1,416 issued 120 months on, and the SINGLE from 0, 1,368 and 1,488, on the mortality
  table carried down to 0. A cold `net_cf` in the last month runs 11 cells deeper than one
  a month back to `t_entry()` on the LEVEL shape, 1,306 deep, and 8 on the SINGLE, 1,375
  deep; the count before new business 10 and 7; the APL's cohort and its advance 8, the
  advance called in the terminal age's first month, the last its cohort is in force; the
  uplift 7, on the charge table without the LEVEL 保障部分 too; the fund and its benchmark
  6 and 4; the paying strand 5 on both. Each row issued 120 months on runs as deep as the
  one issued now; the test allows 14 (`CHAIN_OVERHEAD`). `FXWholeLife_JP_S`'s cold
  `net_cf` runs 5,762 deep over 1,152 months from issue at 18, and 6,907 on the
  prospective basis (§6.5).
- *The committed points swept cold,* under a recursion limit of 140 (`CALL_DEPTH`), run
  at most 22 cells deep, but for the 予定利率 benchmark's chain on the prospective basis,
  which the 特別積立金 of the tenth anniversary reads first: 128 deep on S point 7's twin
  and on the point issued 13 months on, 123 on the one restated at 125. A backward
  recursion over the frame fails on every core point's, the shortest 568 months, and on
  the 24 committed frames longer than 140 months, the longest 913.

**Gate.** The build's, the rework's being under *Review and rework*. Every item of the
brief's, on `ae3307a`; and on `3ca67a7`, whose tree differs from it in
`test_fx_whole_life_jp_sec.py` alone, which no other item reads, the module by default and
on the full grid, and the two `--check`s for `FXWholeLife_JP_SEC`, again:
- The module by default and on the full grid with docutils required, jplib's suite
  without the SEC modules, and the conventions with `FXWholeLife_JP_SEC` registered among
  them, on Python 3.13 and 3.11, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `FXWholeLife_JP_SEC`,
  `Medical_JP_SEC` and `Cancer_JP_SEC`: each "the generated files are current" and
  "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and uklib's harnesses agree outside the product specs,
  149 statements compared, 77 and 76 set aside; uslib's and jplib's, 149 compared, 77 and
  66 set aside.
- `doccheck.py` 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files;
  `md_lint.py` over jplib 0.
- The names search, as *Departures*, item 15.
- The faults, as *Faults*.
- The worktree clean after every item.

**The W1 probe** (§4, *Decided at the reviews of M10, M4 and Term's pool*, item 1). Each
Reference at NaN, +inf and −inf on a model read for the setting, the 28 committed points
projected and their reports and checks read, on the final tree's model, `efa1019`'s, which
`4233c4a` keeps: the 25 References of `Projection` and `Data`'s horizon, 78 settings, by a
script of the builder's after Cancer's, in 7 min 18 s (438.4 s wall), its peak 289 MiB,
the load 2.06 to 2.07. "Refused by name" is a refusal naming the point by its label first,
then the Reference, its domain, quoted here, and the value, `Data`'s naming the Reference
alone; "fails", projected with some check False, `check_net_cf` and the yen ledger's among
them; "unchanged", every check True and both reports the shipped model's bit for bit. A
number alone counts points. Every Reference gave the same outcome at all three values:

| Reference | NaN | +inf | −inf |
|---|---|---|---|
| `issue_age_min_level`, `issue_age_max_level`, `issue_age_min_single`, `issue_age_max_single`, `omega_age_max`, `rate_period_y_min`, `rate_period_y_max` | refused by name, all 28, "must be a whole number of years" | the same | the same |
| `roll_fwd_tol`, `target_dead_zone_mths`, `dyn_lapse_beta`, `dyn_lapse_floor`, `dyn_lapse_cap`, `apl_nonpay_share`, `apl_int_rate`, `apl_int_rate_max`, `comm_init_rate`, `comm_renewal_rate`, `comm_renewal_start`, `comm_init_single_rate`, `comm_trail_rate`, `comm_trail_years` | refused by name, all 28, "must be a finite number" | the same | the same |
| `expense_acq`, `expense_maint`, `expense_claim` | fail, all 28 | the same | the same |
| `inflation_rate` | fails, 27; unchanged, point 27 | the same | the same |
| `Data.future_horizon_mth` | refused by `Data`, by name, all 28, "must be a finite number of months" | the same | the same |

No value is read silently, and none raises without naming its point or Reference. Of the
26, 21 are refused on every point first, by name (`NONFINITE_DOMAINS`), and the horizon by
`Data`. The three expenses fail on every point, and the inflation on every point but 27,
the SINGLE point at 396, whose 12 months end before the valuation date's first
anniversary, NaN to the power 0 being 1, where it changes no number: `HELD_NONFINITE`,
which the held test holds on every committed point, the probe's table exactly.

The build's probe, on the enhancement's model, which neither remake changed, in 10 min 22 s
(622.1 s wall), its peak 293 MiB, the load 1.41 to 2.02, and the review's gave the same
outcomes but for the four commission rates, which that model held (*Review and rework*,
item 7): each failed on the points of the shape that reads it and changed no number on the
rest. `comm_init_rate` failed on the 18 LEVEL points and `comm_init_single_rate` on the 10
SINGLE (3, 4, 8, 21 to 27); `comm_renewal_rate` on 13 (1, 2, 5, 6, 7, 9, 11, 13 to 16, 18
and 28), the 10 SINGLE and the 5 LEVEL past their premium term (10, 12, 17, 19, 20)
unchanged; and `comm_trail_rate` on 6 (3, 4, 8, 21, 22, 23), the 18 LEVEL and the 4
SINGLE past the trail's seventh year (24 to 27) unchanged.

**Faults.** Each fault was injected into a scratch copy of the repository's workflow,
tools, requirements and jplib, the worktree never touched, one at a time, by a script of
the builder's, and each run was held to the default run's tests meant to catch it, without
`JPLIB_SEC_FULL`, stopping at the first failure; on the unchanged copy the module's default
run, 296 passed and 251 skipped, and the conventions' `FXWholeLife_JP_SEC` cases, 32 passed
and 1 skipped, pass. 161 were written, one for each kind of thing the tests claim to catch,
the kinds §4 and the *Carried* lists name among them. On `ae3307a`, the tree the gate ran
on, 156 are caught by the tests meant to catch them, and the two held to the out-of-order
test again on `3ca67a7`; four pass, three equivalent at stage E and one a count stale by
less than T6's shared floor, which the same fault against the fingerprint catches; and one
no longer applies, the guard it removed having been dropped (*below*):
- *An opening column ignored* (9): the APL cohort and its advance opened at 0 (T2 at point
  6's month 7); the fund, and the fund before the 特別積立金, opened at 0 at the entry, and
  `policy_count` ignored, the paying strand opened at 1 (T2 at point 2's month 657); the
  benchmark opened at the fund, and the yen paid at issue read as 0 (T2 at point 3's month
  1); `fx_path_id` ignored, S's path read on every point (T2 at point 7's month 899); the
  ratchet's maximum opened at 0 (the K14 uplift test: $351.28, today's excess, where the
  $2,000 carried is due).
- *History recomputed from References* (4): the APL advance recompounded from policy month
  1 at today's rate (T2 at point 6's month 7); the benchmark rebuilt from issue on today's
  tables (the K14 fund test); the ratchet's maximum rebuilt from today's excess (the K14
  uplift test, as above); the yen paid at issue rebuilt at today's TTM (the K14 yen test:
  ¥15,993,000 where the ¥17,000,000 carried is due).
- *A contractual test on the wrong clock* (18): the premium term, the 契約初期費用's early
  months, the 解約控除's years, the 低解約返戻金 ramp, the lapse table's policy year and the
  attained age, each on `t`, and acquisition and the LEVEL initial commission at `t = 0` on
  the count in force, S's form (T2 at point 2's month 657); the 特別積立金's anniversaries
  and the commission windows on `t` (T2 at point 5's month 240); the 積立利率計算基準日 on
  `t` (T2 at point 3's month 1); the target's dead zone on `t` (T2 at point 3's month 51);
  the path read on the policy clock (T3, variant 10 issued a month on); the APL's premium
  months on `t` (the edges test, its cohort carried past 払込満了 intercepted again);
  expense inflation on the policy clock (the inflation test); the policy clock by
  recursion (the closed-form test); a cell reading two months ahead, and one called at a
  negative month (T3's reach test).
- *A bound first, or a NaN read as the bound* (14): the mortality and surrender caps bound
  first, the dynamic clamp clamping a NaN, the cost of insurance's cap bound first, and
  the floors of the cost of insurance's amount at risk, the benchmark's, the
  特別積立金's, the uplift's and its ratchet's, the 解約控除's, the SINGLE death benefit's
  and the cohort's death benefit and surrender value net of its advance, each reading a
  NaN as its bound (the NaN-cap test, each by its own row, the benchmark's on a NaN sum
  assured); and a guard on the surrender ledger's rebuild removed (*below*).
- *A refusal removed, off by one, too strict or decided late* (52): each of the 17 W1
  refusals dropped (the not-finite test, its Reference's default case); the LEVEL issue
  age decided before a Reference not finite (the not-finite test, `issue_age_max_level`'s
  case, its point not issued refused first); the LEVEL issue age's lower bound and the
  積立利率適用期間's range dropped (T5's points not issued); the LEVEL issue age's lower
  bound and the SINGLE's upper bound off by one (the edges test, which projects 6 and 90);
  a terminal age past `omega_age_max` or below the issue age, an issue age below the
  mortality table's first age and a premium term past the end of cover accepted (T5's
  covers the tables cannot give); a cover ended at the valuation date accepted (the
  past-cover test); the dead zone's range, the APL's share and the two commission
  windows' fractions unchecked (the domain test), and the dynamic floor refused at its cap
  (the domain test's default case at the cap, 2.5); the APL rate refused at its ceiling
  (the every-state test at the 約款's 8%); the 市場価格調整's base unchecked and a path
  opening after the entry accepted (T5's points the model cannot price); a path opening at
  the entry refused (T2 at point 7's month 899); the APL advance's history unchecked, its
  bound at today's rate, a month short and summed in another order, the SINGLE benchmark's
  history unchecked and a target met at the valuation date accepted (T5's histories);
  `Data` refusing a paying count of 0, a state S reaches (the edges test); `Data`
  accepting a state on a point issued at the valuation date, an APL cohort without the
  APL, an advance over no cohort, a ratchet's maximum without the ratchet, a SINGLE point
  in force without the yen paid at issue and an id naming no path (T5's malformed rows), a
  horizon not finite and business past it (the horizon's test), and a path holding a month
  twice (T5's malformed tables).
- *A chain* (7): the paying strand, the APL cohort, the advance and the ratchet two cells a
  month, and the fund five cells a month, S's form (the cold-chain test, on the LEVEL frame
  issued 120 months on: `net_cf(1415)` 2,598 cells deep on each strand's fault and 6,482 on
  the fund's, `loan_total(1404)` 2,089 and `idb_pp(1415)` 2,591, where one cell a month
  back to 120 is 1,295, the advance's 1,284, and 14 more are allowed); a refusal formatted
  inside the fund's chain and inside the cohort's (the refusal scan).
- *The count and the tolerances* (11): the APL cohort dropped from `pols_if` (T2 at point
  6's month 7); new business counted at an in-force point's entry (T2 at point 2's month
  657); the roll-forward's tolerance unscaled and scaled by the paying strand alone, the
  cash flow statement's, the yen ledger's and the surrender ledger's unscaled by the count,
  and the count on the books without the APL cohort (ten billion policies, on point 15);
  maintenance charged on whole policies (T4's scaling, point 15's expenses); `result_pols`
  without the new business (its test); the count carried in at the entry without the APL
  cohort (the conventions' new-business test: `BEF_DECR` short of `BEF_NB` and the new
  business on point 15).
- *Outside cover* (10): the guards of the deaths, the surrenders, the claims and the
  premium removed, and `result_pols`'s rates asked outside cover (T3 at point 3 issued 120
  months on: rates read before issue, and on the premium's fault the fund's check
  failing); the cost of insurance's guard before issue removed (T3 at point 6 a month on);
  the rate of exchange before issue (T3 at variant 10 a month on); the dynamic factor's and
  the interception's cover guards removed and the 市場価格調整's years remaining read before
  issue (the outside-cover test).
- *The rest* (21): a docstring on the issue clock and a cell the symbol map leaves out (the
  docstring test); a currency sign printed and the block summed plainly (the runner tests);
  a cell reading a generator column and the model point read by position (the extract
  test); the committed paths stale by 1e-9 of a rate and the table by 1e-9 of point 9's
  count, 0.54 (T6); the table stale by 1e-9 of point 10's count, 5.79e-4, against the
  fingerprint (its test) and against T6 (*below*); C4's also short of the count's
  `AFT_DECR` (the module's assertion on the spec's codes, at import) and without the
  claims' total (its test); the cash flow and yen ledger checks passing NaN (the
  NaN-residual test) and the count check's end passing it (the count check's test); the
  paths left in the file's order (the out-of-order test, by default its merged case on
  `3ca67a7`); the net cash flow's terms in another order (the order test); the advance's
  factors and the prospective benchmark's loop in another order (the conventions' twins, in
  2 and 50 places); M22's finite-base raise dropped from the 市場価格調整 and from expense
  inflation (*below*).
- *The product's own* (15): the 特別積立金 due at the valuation instant dropped, and paid
  at ten years only (T2 at point 5's month 240); the APL cohort surrendering at the full
  rate, the interception without the advance outstanding, the entrants advanced their
  premium twice, the advance's interest at the ceiling and the 低解約返戻金 ramp's years
  rounded down (T2 at point 6's month 7); the dynamic surrender at the plain TTM (T2 at
  variant 12's month 31); the target tested on the fund, before the adjustments, and the
  conversion at the month's opening value (T2 at point 3's month 1); the yen paid at issue
  at the plain TTM (T3 at point 3 issued 120 months on); the prospective basis ignored (T2
  at point 7's month 899); the spread taken on a leg that does not convert (T2 at point 8's
  month 360); the yen paid at issue read from the row on new business (the conventions'
  frame test, a twin raising); the uplift computed in the issue month (*below*).

The first run, of the 139 then written (A1 to I14), caught 126. It missed 13:
- *The ratchet's maximum opened at 0* (A5), *a path opening at the entry refused* (E35) and
  *the count carried in at the entry without the APL cohort* (G10) were held to tests that
  cannot see them: no T2 row carries an uplift above today's excess, S's fund rising month
  on month; the edges and every-state tests project no point whose path opens at its
  entry; and no test of the module compares the count at `BEF_NB` in the entry month with
  another. The K14 uplift test, T2 at point 7's month 899 and the conventions'
  new-business test catch them, and the script holds each to it.
- *The APL's premium months on `t`* (C10) passed T2, whose core rows hold no cohort in
  force at 払込満了. The edges test gained a row, a cohort with a $560 advance carried past
  払込満了, where the APL intercepts nothing; it catches it.
- *The benchmark's risk floor reading a NaN as 0* (D6) passed the NaN-cap test, no row of
  which reached that floor with a NaN. A NaN sum assured now does: `av0_pp(1)` 148.86 where
  NaN is due.
- *The surrender ledger's rebuild reading a NaN as the advance* (D14) removed a guard that
  moved nothing: a surrender value that is NaN reaches the residual through `cv *
  pols_lapse(t)`, whatever the `min` holds. The guard was dropped and S's `min` kept
  (*Departures*, item 5), so the fault has nothing to remove on the committed trees.
- *The dynamic floor refused at its cap* (E28) passed the default run, the domain test's
  accepted cases all then on the full grid alone, and failed there. That left one kind of
  case to the full grid, where §4 (*Decided at the review of M11*) has the default run keep
  each kind. The first commits left it so; the remade enhancement runs the two cases where
  the clamp's floor and cap meet by default (`DOMAIN_CORE`), and they catch it.
- *The advance and the ratchet two cells a month* (F4, F5) passed the cold-chain test,
  which called neither where its chain runs: the advance recurses only where its cohort is
  in force, the uplift only on a charge table without the LEVEL 保障部分 (*Departures*,
  item 6). The test now calls `loan_total` in the terminal age's first month and `idb_pp`
  on that table, and catches both.
- *The committed table stale by 1e-9 of a count* (I6) passes T6, and was meant to show
  where it stops: point 10's count, 5.79e-4, moves by 5.8e-13, inside the absolute floor
  of 1e-12 that the shared `check_generated` adds (`_DRIFT_ATOL` in `jp_sec_support.py`).
  The same change on point 9's count, 0.54 (I20), fails T6, and point 10's fails the
  fingerprint (I21, added for the last run), which holds the committed points from here
  (*Carried*).
- *M22's finite-base raise dropped*, from the 市場価格調整 and from expense inflation (I10,
  I11), is equivalent at stage E: Python's `**` raises `OverflowError` itself for a finite
  base, so the raise, kept for the compiled model, whose C power gives an infinity, is
  unreachable in modelx. The power test's docstring says so; from the C step the compiled
  refusal test holds it.
- *The count check's end passing NaN* (I14) passed: no test left a count NaN at the frame's
  end. The count check's own test now does, and catches it.

Twenty-one faults were added after the first run and ran beside its misses, I15 to I20 and
J1 to J15; I21 was added for the last run. Three of the 21 passed:
- *The net cash flow's terms in another order* (I17), the claims and the conversions
  swapped, passed the conventions' twins, on whose points no order shows. The order test
  (*Departures*, item 9) now catches it: `net_cf(0)` $6,052.537604119321 where S's
  …323 is due.
- *The yen paid at issue read from the row on new business* (J12) passed T2 and T3, whose
  rows are in force or issued later, where the fault changes nothing; the points it
  changes, issued at the valuation date, are the twins, and the conventions' frame test
  catches it there, where the script now holds it.
- *The uplift computed in the issue month* (J8) is equivalent at stage E: in the issue month
  the fund and the retrospective benchmark are 0 and the prospective one above 0, so the
  excess is at most 0 and the uplift 0 either way, and the maximum a point not yet in
  force carries in is 0.

Each test's change was folded into the enhancement before its first commit, but E28's,
which the first remake made. All 161 then ran on `ae3307a`, after the baseline: 156
caught, each by the test that caught it before, E28 now by default and I21 for the first
time; I6, I10, I11 and J8 passing, as above; D14 not applied. The second remake changed
the out-of-order test alone (*Departures*, item 16), so on `3ca67a7` the two faults held to
it ran again, after a baseline of that test, its merged case passing and the six skipped
without the full grid: the model point read by position (I15), caught by the extract test
as before, and the paths left in the file's order (I16), caught by the merged case, where
it had been caught by the path months' case.

*The rework's faults* (*Review and rework*) ran by the same script on a scratch copy of the
rework's tree, after a baseline of the tests they are held to, 36 passed and 52 skipped by
default. 23 were injected, every one caught by default, each by the test meant to catch it:
- *The review's seven misses* (7): the bound counting a premium past 払込満了 too (R1) and
  compounded at the shipped rate once past it (R14), by the history test's point-17 cases,
  the advance two cents past the bound projected under R1, and refused under R14 by a
  message whose bound is the shipped rate's; the yen ledger's tolerance at `fx_rate(0)`
  (R2), by the ten-billion test's future SINGLE row, its check failing; the surrender
  ledger's and the yen ledger's tolerances scaled by the paying count alone (R3, R3x), by
  its APL point at 10, the row wholly on the APL failing each first on this machine, and
  the row beside one paying policy failing each too, its surrender ledger's worst residual
  110 times that tolerance and its yen ledger's 63; `omega_age()` read off the last age at
  q = 1 (R10), by the terminal-age test, 110 and 852 months where 109 and 840 are due;
  and the dynamic surrender's base rebuilt at today's TTM on a point in force (R16b), by
  the K14 yen test, 1.19521 where 1.12775 is due.
- *Findings 7 and 8* (5): each commission rate's refusal dropped, by the not-finite test's
  default case for that rate; and the bound counting month 1's premium, by the history
  test, point 16's advance two cents past the bound projected.
- *The J6 cuts* (11): a refusal formatted in `loan_total`, by the refusal scan on the
  shared trace, `loan_total` held 1,281 times on the deepest path; two against the
  fingerprint read off the sweep, the trail commission paid in its 85th month (the
  review's R25), failing on point 8 first, and new business after the valuation date
  counted 1e-6 more, which among the committed points moves the future one alone, point
  28, a core point, failing there; and eight of the build's again, held to the tests the
  cuts changed and caught as before: the four chains two cells a month and the fund five
  (F1 to F5), now on the shared row, `net_cf(1415)` 2,598 cells deep on each strand's
  fault and 6,482 on the fund's, `loan_total(1404)` 2,089 and `idb_pp(1415)` 2,591; the
  refusals formatted inside the fund's chain and the cohort's (F6, F7), by the scan on
  the shared row, `av_pp` held 1,295 times and `pols_if_apl` 1,293; and the table stale
  by 1e-9 of point 10's count, against the fingerprint (I21).

**Carried into the C step and after.**
- *M8, §6.5's C list* as written: `mort_table` an `[sex, age]` array padded from 0, ω an
  int `Data` cell per sex; `lapse_table` `[shape, policy_year]`, its last year an int cell
  (`lapse_last_year` is one already); the charge table per-shape vectors and its
  `low_cv_%d` keys `[shape, years]`; the path `[path, month]`; `shape`, `sex`,
  `idb_basis`, `target_action` and the eight flags decoded, and `fx_path_id` with them;
  the timings as codes, `BEF_NB` 0 to `AFT_DECR` 3 and `BEF_PREM` 4 to `AFT_INT` 8, one
  family, and the kinds `DEATH`, `LAPSE` and a total; the per-`t` pandas reads and the
  `xs` calls gone; the caches to `t` 1,490, from `issue_age_min_single` 0 to
  `omega_age_max` 113, the horizon and 2; never reached, `currency`, `pols_if_at` at
  `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR`, and `av_pp_at` at `BEF_PREM` and `AFT_INT`. M22's
  form is written already at both powers, inflation's and the 市場価格調整's
  (*Departures*, item 12), and `rate_period_y` is refused by References (item 3).
- *What the E step leaves the C step to type.* The seven bounds are ints, and
  `future_horizon_mth` an int bound; `apl_int_rate_max`, the clamp's three, the APL's
  share and rate, the tolerance and the three month-counting References are floats, the
  last three refused when not whole. The W1 refusals' messages print `float(x)`, so a
  compiled model raising on each int Reference as it is set needs `UNHELD`'s split as
  WholeLife's C step made it (*Record — M5*, *Carried*). `model_point()` still returns S's
  Series. The formatted refusals sit in `proj_len()` and `Data`, and the refusal scan
  holds every cell a chain recurses through free of formatted text.
- *C4's also* is given (`_fx_whole_life_c4_also`) and asks each cell of a code by the
  names of `_FX_WHOLE_LIFE_CODED`, S's strings at stage E. At EC the two families share
  ints, so the test must ask by code, over the caches' inner width, as WholeLife's does.
- *The rows the tests build:* the K14 tests' S runs under References of their own (the APL
  at another rate, another charge basis, the ratchet above today's excess, another TTM),
  the order test's row (S point 3's twin at a target of 80% with the dead zone at 0), the
  uplift's cold chain on the charge table without the LEVEL 保障部分, and the domain test's
  edges; and from the rework the K14 yen test's point 23 at another yen paid at issue, the
  ten-billion test's four rows (*Departures*, item 8) and the mortality table with a
  second male age at q = 1. The C step's compiled comparison will want them as
  `derived_refs` rows, as M3's and M5's lists say of theirs; the order test's row holds
  the compiled `net_cf` to S's order.
- *The stack test inherits the cold chains' frames,* the longest `proj_len()` admits: the
  LEVEL shape from 6 to 113, 1,296 months issued now and 1,416 issued 120 months on, and
  the SINGLE from 0, 1,368 and 1,488, on the mortality table carried down to 0; `net_cf`
  1,306 and 1,375 cells deep in modelx (*Measured*), `loan_total` called in the terminal
  age's first month and `idb_pp` on the charge table without the LEVEL 保障部分.
- *The fingerprint* holds the 28 committed points; C2 asks it before anything else
  changes. It also holds a count too small for T6 (*Faults*, I6 and I21). T6's absolute
  floor goes to the Close (M19) for the owner (§4, *Decided at the review of M7*; *Review
  and rework*, item 10).
- *M6's list for later products:* the `cython_jp` stack's bracket, measured on
  FXWholeLife's deepest chain; a label of a life a cell lacks, none, FXWholeLife having one
  life; the empty `sum` and the 3.11 floors: the model's one `sum()`, the roll-forward
  check's, is S's, so its compiled loop and any floor the 3.11 step needs come with the C
  step, measured; a cell only a bisection asks, none; a sum over a table's rows, none
  (*Departures*, item 9); a padded array's one reader refusing where S's lookup raised,
  for the mortality, lapse, charge and path arrays.
- *S's defects* (*Departures*, item 10) wait for the owner's decision on S; a fix moves the
  twins and the splice together.
- *J6 at the C step:* the default run starts it at 216.9 s below a load of 2, about 288
  s at the build's slower speed (*Measured*), so the C step's tests add to a run 12 s to 83
  s short of its five minutes as the machine runs; if they take it past, its record says
  what each further cut would save, as the coordinator decided at this step's review.
- *Settled as this record landed:* three things.
  1. Finding 3 is held otherwise than its fix reads for the surrender ledger (*Review and
     rework*, item 3). On point 16 wholly on the APL at 10¹² that ledger's worst residual
     is one rounding in one month, 1.68 times its unscaled tolerance with the committed
     advance and 0.46 to 9.0 times with a last bit or a few of the advance or the fund
     changed, so that, asserted past the tolerance there, the case would pass or fail with
     the last bit a platform's `pow` returns, on the Windows and macOS runners among them.
     The test asserts it past the tolerance on the same point with one paying policy
     beside the cohort, 110 times in 600 of its 770 months, and asserts the roll-forward's
     and the yen ledger's on the row wholly on the APL, as the fix asks; R3 and R3x fail
     on both rows. The coordinator accepted that row for the fix.
  2. T6's absolute floor (question 3) is carried to the Close (M19) for the owner (§4,
     *Decided at the review of M7*): a floor relative to each column's magnitude belongs
     in uslib's harness first, reaching jplib's through `check_sec_harness.py`. No
     harness changed here.
  3. §6.5's open question, the APL advance's bound, is answered by *Departures*, item 1,
     from policy month 2, as the coordinator accepted it, and §6.5's C list had `Data`
     refuse `rate_period_y ≠ 15` where *Departures*, item 3, refuses it by References in
     `proj_len()` (finding 9): §6.5 says both since this record landed.

**Review and rework.** The review, at `3ca67a7`, re-ran the gate and moved no number:
`check_sec_harness.py`, the committed files' two checks and the module by default, 291
passed and 257 skipped, in 291.9 s alone; the names search; the rules, R1 and R2, by its
own walk of modelx's cache and graph; each opening column re-derived from S's formulas on
17 rows the builder did not commit, 14 restated and three future, every one continuing S at
0 mismatches; the paths' copies; the chains' depths; the targets at `t = 0`; the W1 probe,
setting for setting the builder's table; and the twins, 339,475 values bit for bit. Of the
eleven points put to it, the opening state, the path, the chains, the targets, the order
and `loan_pp` as S's quotient are sound, and the bound, the refusals and the tolerances
sound but for what findings 2 to 4 and 8 say; J6, the four commission rates and T6's
absolute floor came to the coordinator. It found nine findings, none in the numbers, five
gaps in what the tests hold (1 to 5) and four in process and prose (6 to 9), and injected
24 faults: 15 caught, 2 equivalent (its R4 and R12) and 7 missed (its R1, R2, R3, R3x, R10,
R14 and R16b), each a finding. The coordinator decided each, and the rework answers them in
`efa1019` (findings 7 and 8, the model's changes with their tests and prose) and `4233c4a`
(findings 1 to 6, the tests), on `3ca67a7`, the base still `e08a79b`. No shipped number
moved: the committed table is unchanged, and the fingerprint is reproduced.

1. *K14's second reader* (finding 1). The K14 yen test also reads point 23, `(4, 32)`, the
   dynamic surrender on, carrying ¥16,500,000 paid at issue where the committed row
   carries ¥15,993,000, today's rebuild: `lapse_dyn_factor(0)` is 1.1277535320521714, `1
   + β (CV(0) (e(0) − s) / 16,500,000 − 1)` inside the clamp, and `pols_lapse(0)`
   0.008667897377387612, the paying count's survivors of mortality at the rate that
   factor gives, each asserted by value against its formula to 1e-12 relative, and the
   factor more than 0.05 from the committed row's 1.1952062326555888; every check closes.
   R16b fails it. §4 holds the rule for later steps, *Decided at the review of M7*.
2. *The APL bound past 払込満了* (finding 2). Two `HISTORY` cases on point 17 at 241: an
   advance two cents past its bound, $317,515.88, refused by the whole message, and one
   0.9 of a cent past projected, its balance the one carried. R1 and R14 each fail them.
3. *Both strands in each ledger's tolerance* (finding 3). By default the ten-billion test
   takes point 16 wholly on the APL at 10¹² (`MANY_APL`), every check closing, and
   asserts its roll-forward's and its yen ledger's worst residuals past their unscaled
   tolerances, 115,633 and 63 times, as the roll-forward's is on point 17; and the cash
   flow's residual 0 on each row wholly on the APL, which the docstring says has no
   premium to rebuild. Its surrender ledger's is not asserted there. Wholly on the APL
   that residual is 0 in every month the advance is at least the surrender value, on
   point 16 all but its first, and there it is one rounding: 1.68 times its unscaled
   tolerance with the committed advance, $2,256.3463399027237. The review's 6.9 came from
   its copy of the table, which wrote the advance as 2256.346339902724, a last bit off. A
   last bit or a few of the advance or the fund moves it from 0.46 to 9.0 times, under
   the tolerance in 9 of 32 such changes measured, so that asserted it would pass or fail
   with the last bit of a rate a platform's `pow` returns, and the default run runs on
   Windows and macOS. So the test also takes point 16 with one paying policy beside the
   same cohort, where the tolerance scaled by the paying count is the unscaled one: its
   surrender ledger's worst residual passes it 110 times, in 600 of the 770 months, and
   so for each of those changes, and its yen ledger's and roll-forward's pass theirs; each
   asserted. R3 and R3x fail it, on both rows here.
4. *The yen ledger's tolerance at the first month's rate* (finding 4). By default the
   ten-billion test also takes the converting target point issued 120 months on at 10¹⁰,
   S point 3's twin restated: its check closes, and its worst yen residual, 32 yen, is
   past `roll_fwd_tol` times the count, 10, asserted. R2 fails it.
5. *The terminal age as the first age at q = 1* (finding 5).
   `test_the_terminal_age_is_the_first_age_at_which_the_rate_is_1` adds a male row at
   110, q = 1, to the mortality table of both models: S's frame on its point 1 is 840
   months, `omega_age()` 109, and SEC's twin of it projects the same 840 months, every
   check closing, its row restated at 125 715 months, and every female point's terminal
   age stays 113. R10 fails it, 110 and 852.
6. *J6* (finding 6; question 1). Both cuts that keep every kind (§4, *Decided at the review
   of M11*, last item): one cold trace a head on the default row, read by both the
   cold-chain test and the refusal scan, each test kept whole; and the fingerprint reading
   the core points' reports off `sec_read`'s sweep (*Departures*, item 16). Neither changes
   a statement `check_sec_harness.py` compares, so neither was left out. By default the
   pair now takes 6.1 s and under 1.4 s where it took 7.5 s and 8.4 s, and the fingerprint
   test 16.2 s where it took 27.7 s. With the cases findings 1 to 5 and 7 add, the module
   by default ran in 333.5 s beside another stream's `doccheck.py`, and again below a load
   of 2 in 216.9 s, within J6's five minutes; at the build's speed, the machine then
   running a quarter slower, about 288 s (*Measured*). So it no longer stands past J6, and
   no further cut is called for.
7. *The four commission rates* (finding 7; question 2). Each is refused by name on every
   point when it is not finite, first in `proj_len()`, in W1's shape, each read with the
   issue age past its bound: 4 References more in `NONFINITE_DOMAINS` and 12 cases, 4 of
   them by default. The expenses and the inflation stay held (`HELD_NONFINITE`). The
   reason, as decided: the reworks of M5 and M11 held References that every point reads,
   whose answer hangs on the extract only at one edge, a frame that ends before the first
   anniversary; a Reference a whole shape never reads leaves the answer "unchanged" on
   every extract of that shape, the dependence §4's *Decided at the review of M5*, item
   1, names. The W1 probe ran again, all 78 settings: each rate is refused by name on all
   28 points at each value (*The W1 probe*). §4 holds the rule for later steps, *Decided
   at the review of M7*.
8. *The APL bound's first premium* (finding 8). `proj_len()` and `_apl_most` take
   `range(2, d)`, and the message, the docstring, `model-sec.md` and this record say "from
   policy month 2", the two conditions met. `proj_len()`'s docstring derives from S's
   formulas that no input `Data` accepts advances month 1's premium, the fund being 0 at
   issue: the surrender value at policy month 0 is 0 and covers no premium, which `Data`
   holds above 0 on the LEVEL shape, the APL's only one, so `apl_intercept` is False
   there, the cohort is 0 at policy month 1, and the first premium a cohort can owe is
   policy month 2's; on S point 6 the first interception is at policy month 3. The
   every-state test passes at 8% and at the shipped 2.75% on the full grid, and the
   history test's two-sided cases move with the bound. Point 16's bound is $4,611.68, where
   it was $5,204.95, and point 17's $317,515.88, where it was $320,126.01.
9. *§6.5's C list on `rate_period_y`* (finding 9): `proj_len()` refuses the period by
   References, as §6.5 says since this record landed.
10. *The other questions.* T6's absolute floor (question 3) is not M7's: a floor relative
    to each column's magnitude belongs in uslib's harness first, reaching jplib's through
    `check_sec_harness.py`, and it is carried to the Close (M19) for the owner (§4,
    *Decided at the review of M7*); no harness changed. The APL bound (question 4) is
    accepted as §6.5's answer, with item 8, and §6.5's open question closed with it as
    this record landed.

*The rework's faults* are under *Faults*: 23, every one caught by default.

*The rework's gate*, on `4233c4a`, the final tree, after
`git rebase claude/sharp-galileo-4xqc1l` found the branch up to date, one heavy run of the
builder's at a time, beside another stream's work (its benchmark had ended before the first
item; its `doccheck.py` ran beside the module's default run, and its scripts beside later
items):
- The module by default, 294 passed and 257 skipped, in 333.5 s (334.5 s wall), its peak
  1,405 MiB, the load 1.00 to 2.04, beside that `doccheck.py`, and again below a load of 2
  as *Measured*; on the full grid with docutils required, 551 passed, in 1,439.3 s
  (1,440.3 s wall), its peak 1,975 MiB, the load 2.04 to 1.19.
- jplib's suite without the SEC modules, `-m "not cython"`, 1,460 passed, 16 skipped and 16
  deselected, in 1,049.4 s (1,053.4 s wall), its peak 2,927 MiB, the load 1.19 to 1.68.
- The conventions' `FXWholeLife_JP_SEC` cases, 32 passed and 1 skipped, in 53.3 s (71.5 s
  wall), its peak 2,272 MiB; on Python 3.11.18 the same, in 77.6 s (88.9 s wall), 2,209
  MiB; the load 1.92 to 2.06.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `FXWholeLife_JP_SEC`,
  `Medical_JP_SEC` and `Cancer_JP_SEC`: each "the generated files are current" and
  "reproduces its fingerprint", `FXWholeLife_JP_SEC`'s in 9.9 s, its peak 429 MiB, and
  34.0 s, 1,556 MiB. `check_sec_harness.py` as at the build: uslib's and uklib's harnesses,
  149 statements compared, 77 and 76 set aside; uslib's and jplib's, 149 compared, 77 and
  66 set aside.
- `doccheck.py`, 577 pages and 0 warnings or errors, in 389.9 s, its peak 1,538 MiB, the
  load 1.31 to 1.92; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files;
  `md_lint.py` over jplib 0.
- The names search, though no CSV changed, as *Departures*, item 15: no hit, and each
  control term found in the files that hold it, and nothing else.
- The W1 probe, as *The W1 probe*; the faults, as *Faults*.
- The worktree clean after the last item, each commit's two trailers present, nothing
  pushed.
- At landing, `4233c4a` fast-forwarded onto `claude/sharp-galileo-4xqc1l` from `e08a79b`:
  `check_sec_harness.py`, 149 statements compared, 77 and 76 set aside and 77 and 66;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the seven jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0;
  `gen_scaffolding.py --dry-run` 0 files; jplib's tests collected, 5,990; the module by
  default, 294 passed and 257 skipped, in 251.2 s from a load of 1.96, beside the review of
  Cancer's C step; `doccheck.py` 577 pages, 0 warnings or errors, in 255 s; the two new
  CSVs, `fx_path_sec.csv` and `model_point_table_sec.csv`, searched case-insensitively and
  NFKC-folded for every term `fx_whole_life/sources.md` cites, no hit; each commit's
  trailers present.

#### Record — M8, done 2026-12-10

Built in two commits on `jp-sec/savings`, after the Phase 1 fingerprint, which M7 froze
before its C step, as J2 and §6.5 ask: the C step (`ea519f9`) and its docs with C6
(`c68dbb5`), on `5602e5a`, M12's record. The committed table did not change, so no refreeze
commit came first. The branch base did not move during the work: `git rebase
claude/sharp-galileo-4xqc1l` before the gate found the branch up to date, and the gate ran
on the tree as committed, its tests on the first commit's files before it was made. 45
faults were injected, all caught on the C step's final tree, one in a build's generated C
(*Faults*).
The review's rework added two commits on `c68dbb5`, `bed7f7f` and `c747428` (*Review and
rework*): `Data` holds the paths to `read_last_mth`, the last month a frame reads, a row
past it held nowhere, and finds the tables' gaps from the keys they hold, each key bounded
below `2**53` and held there; the tests hold the exits' total at the edges of its loop and
a path whose last step moves its level; and the page drops its comparison with
WholeLife's timings and gives the claims' refusal of a kind as a departure. No shipped
number moved, and the fingerprint is reproduced.

| Step | Commits |
|---|---|
| The C step | `ea519f9` |
| Its docs, with C6 | `c68dbb5` |
| The review's rework, findings 1 and 2, the model's changes, and finding 4's test path | `bed7f7f` |
| Its findings 3, 5 and 6, a test and the prose | `c747428` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
Cancer's and Endowment's did:
`test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a page at stage EC to
`python build_sec_cy.py fx_whole_life`. The second commit adds C6 and `index.md`'s line,
text that no test but `doccheck.py` reads.

**What exists now.**
- *`FXWholeLife_JP_SEC` at stage EC*, compiled under modelx-cython and checked against
  modelx.
  - `Projection` has 130 cells, keyed by `idx`: stage E's 121, none dropped, and nine:
    `point_id`; the decodes `shape_code`, `sex_code` and `fx_path_code`, the row of the
    paths a point names, −1 on a point off the path; the flags `is_single`,
    `is_prospective`, `is_convert` and `is_surrender`; and `pols_exit_total()`, the
    roll-forward check's total of the frame's exits, which S takes with `sum`.
  - 120 compile to `bint`, `long long` or `double`, the five checks among them: 55 without
    a parameter, the 62 cells of `t` alone, and `pols_if_at(t, timing)`,
    `av_pp_at(t, timing)` and `claims(t, kind)` by 1,490 × 9. The ten that stay Python are
    `model_point`, the label accessors `shape`, `sex`, `currency`, `idb_basis` and
    `target_action`, each `str`, under the registry's `"reporting"`, and the three reports;
    and `charge_param(item)`, S's cell of a charge item named by text, which S's tests and
    T1 call and no compiled cell does, each formula reading the item's `Data` vector at the
    shape's row: it compiles with a dictionary for a cache, under `"engine"`.
  - Codes: the count's timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3,
    then the fund's `BEF_PREM` 4, `AFT_PREM` 5, `AFT_CHARGE_MAINT` 6, `AFT_CHARGE` 7 and
    `AFT_INT` 8, one family (R9); the kinds `DEATH` 0 and `LAPSE` 1, in `result_cf()`'s
    order, and `ALL` 2, their total, which S spelt `claims(t)`.
  - The contract's bounds are int References, compiled `long long`:
    `issue_age_min_level` 6, `issue_age_max_level` 80, `issue_age_min_single` 0,
    `issue_age_max_single` 90, `omega_age_max` 113, `rate_period_y_min` and
    `rate_period_y_max` 15, and `Data`'s `future_horizon_mth` 120 and `read_last_mth`
    1,489, the last since the rework, as the codes are. Every other Reference, the rates,
    the clamp's three, the APL's share and rate, the tolerance and the three month counts
    among them, is a float, compiled `double`. The model has no
    switch Reference, each election being a model point column, which `Data` decodes: §4's
    rule of M12's review, a switch S ships as a bool shipping as 0.0, finds none.
  - `Data` has 66 cells, where it had 9: the five readers, `input_dir` and 60 others, which
    its docstring tables: 36 int64 or float64 vectors by point, the decodes, the flags, the
    count, the duration, the opening state and `target_g`, NaN where the file leaves it
    blank, among them; the mortality table `[sex, age]`, padded from age 0 and as wide as
    its last age and one, 114, with its first age, 18, and each sex's terminal age, the
    first age at which its rate is 1, 109 and 113; the lapse table `[shape, policy year]`,
    padded at year 0, with its last year, 21; each of the charge table's thirteen items a
    vector by shape, and its four 低解約返戻金 steps `[shape, years]`, padded at 0, beside the
    count of items its check holds each shape to, 17; and the paths `[path, month]`, each
    level carried forward to `read_last_mth`, 1,489, the last month a frame reads, a row
    past it held nowhere, beside each path's first month and `fx_path_beyond`, the first
    month past 1,489 at which each path's level moves, −1 where none does: since the
    rework, where the C step carried each level to the table's last month, 253.
  - A compiled `Projection` ItemSpace is 1,574,752 bytes: the 65 caches of `t`, values and
    flags, hold 1,573,440 of it, the three of 1,490 by 9 482,760 of those.
- *Beside the model:*
  - `sample_sec.py`, which runs the three reports and the five checks on every committed
    point, then `model_point`, the five labels and `point_id`, and, in every month of the
    frame and the month after it, the count at the three timings and the fund at the two
    that no formula reads, and the engine cell at every item of the charge table; its
    recursion limit 12,000, four times the export's measured 2,774, rounded up to the
    thousand;
  - `spec_sec.py`: `t` 1,490, `(t, timing)` and `(t, kind)` 1,490 × 9, each derived in its
    comment from `issue_age_min_single`, `omega_age_max` and `future_horizon_mth`, and held
    there by a test, and, since the rework, `Data.read_last_mth`, the last `t`, 1,489;
  - `run_sec.py`'s docstring saying the model compiles; `--cython` and `--build` were there
    from M7, whose runner stopped, saying the model had no sample;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's status, *Run it*, codes, departures and tests brought to stage EC; the model's
    package docstring likewise, its example at `Projection[8]`, point 9, the anchor cell in
    force.
- *Tests.* The module collects 597, 583 without the compile tests, where M7 left 551 and the
  C step 585 and 572, the rework adding eleven cases and a compile test (*Review and
  rework*).
  - A representation section, 15 tests, 23 cases, before the fingerprint: the sums' guard
    and its test; `claims(t, ALL)` against its row's own two kinds added, `DEATH` first, by
    `float.hex`, in every month of the frame and the month after on every committed point,
    none, one and two kinds counted non-zero, and against S's `claims(t)` on every twin, on
    every Python; `pols_exit_total()` against `_neumaier` of its point's exits month by
    month on every committed point, a plain sum shown parting, and in S's order on a row
    whose order shows, and, behind the guard, against S's own `sum` on every twin, and,
    since the rework, at the edges of its loop, the largest count and a mortality factor of
    0.9; every decode on every value, each label returning its column; the NaN padding and
    each padded array's reader, each reader asked below its table at a month the frame
    would read, with every cell that opens on it, refusing by name; each path held to the
    last month a frame reads, a row at `2**40` held nowhere, and `fx_rate` against S's step
    function at a last step that moves the level, since the rework; the vectors' dtypes
    against the docstring's table; the docstring table's shapes and sources and the *Codes*
    table's values; every parameterless cell a Python number; the spec's sizes and the
    sample's limit against their comments; the runner's rebuild; a label the vectors cannot
    hold and a code no cell takes, six cases; and the divisor the inputs bring to 0,
    refused in Python's words.
  - A compiled section, 14 tests marked `cython`, 14 cases, after the fingerprint: C4 on
    the splice grid in chunks, at the contract's extremes, the longest covers of both
    shapes issued now and 120 months on, where the cap on mortality binds, on the history
    tests' rows under their own References and tables, on float keys and on assumption
    tables past the contract, the paths to `2**40` among them since the rework, every
    comparison passing `_fx_whole_life_c4_also`; each path read compiled as modelx reads it
    on the reader test's table, since the rework; the order row's `net_cf(0)` held to S's
    order compiled; each 2-D cache unpickled through a temporary of its own shape, read
    from the generated C; the checks on the inputs that make a residual NaN; a NaN sent
    through each cap, floor, clamp and residual, on a build of its own; the refusals
    message for message, the compiled-only `IndexError`s, the `idx` edges and the int
    References set as the compiled model cannot hold them (`UNHELD`); each chain head cold
    on a thread of 1 MiB and on the main thread, at the longest frames of both shapes; a
    Reference set late; and the runner compiled, and its refusal of a directory with no
    build. With C3, C4 and the release of `test_compiled_conventions_jp.py`, the
    `fx_whole_life` shard runs 17, 16 at the C step.
  - With no compiler: the codes the caches take, asked in modelx over the caches' one inner
    width, 0 to 8, row by row on the committed points and the splice grid, and the also's
    own asks recorded on a stand-in of each row, in place of stage E's also test
    (`test_the_c4_comparisons_ask_every_code_on_every_row`); the runner's stop outside a
    library in place of its stop at stage E; and the chain test whole, uklib's form, no
    cell a chain recurses through holding a string constant now the codes are ints, its
    overheads measured again (*Departures*). The horizon test holds a horizon that is not
    whole refused by name, printing `float()` of it, before its sign is read, and, since
    the rework, a test of its own holds `read_last_mth` refused by name on every point
    where it is not finite, not whole or below 0, `UNREADABLE` each table's key at `2**53`
    and an age and a policy year far past the others, and `COVER_PAST` a frame reading a
    path where it moves past `read_last_mth`; the NaN-cap test sends the 解約控除's NaN through
    `Data`'s vector, which the floor reads now, where E sent it through `charge_param`; and
    the ten-billion test's four rows and the horizons are made where the compiled
    comparison and the compiled refusal test read them too.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_fx_whole_life_claims_total`, S's
    `claims(t, None)` to `ALL`, the spec's `twin_arg_map`; `_FX_WHOLE_LIFE_CODED`'s claims
    gain `ALL`, which `_fx_whole_life_c4_also` asks as a code, where at E it asked
    `claims(t)`; the spec's comment the stage-EC paragraph and the caches. No shared helper
    changed;
  - `jp_registry.py`: FXWholeLife at `EC`, `param` `idx`, its five labels under
    `"reporting"`, and `charge_param` under `"engine"`;
  - `test_model_conventions_jp.py`: the twins' comment, FXWholeLife's sum written out;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins FXWholeLife's two
    guarded tests, 1 and 8, 5 at the C step, and its comment says what they hold;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee,
    whole_life, endowment, fx_whole_life, medical, cancer]`, in the registry's order, and
    the `test` job's 3.11 step runs FXWholeLife's two guarded tests by node id;
  - `conftest.py`'s docstring: the seventh product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC`,
    `Endowment_JP_SEC`, `Cancer_JP_SEC` and `FXWholeLife_JP_SEC` do after it", its stage-E
    sentence folded in;
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved on a frame `proj_len()` accepts.* The E step's model (`4233c4a`'s, as
  `5602e5a` holds it) and this one were swept in modelx by C4's expectation, the full sweep
  and the also, E's also asking the count at its four timings, the fund at its five and
  the claims at their two kinds and `claims(t)`: on the committed points; on them at months
  outside the frame and at every charge item; on each Reference of the domain test at the
  edges it accepts, on the twin that reads it; and on the full splice grid, 200 rows,
  under the splice's References. Every value was compared bit for bit and kind for kind, a
  zero's sign included: 1,117,113 on the committed points, 8,764 at the edges, 516,501
  under the References and 9,021,453 on the grid, 10,663,831 in all, none raised in either
  and none apart. Set aside: the nine new cells' values. Settings E read that are refused
  now, by design: a horizon that is not whole (below); and, since the rework, a frame
  reading a path where it moves past `read_last_mth`, which no frame at the shipped
  References does and a longer horizon set without it would, where E read the step
  function's level (*Review and rework*, item 1). The C step missed one more: a path row
  far past every frame, which E projected, raised an unnamed `MemoryError` in both engines,
  40 TiB asked at `2**40`, a number moving from E's value to an error (the review's finding
  1); since the rework the row is held nowhere and the point projects as at E. A table key
  far past the others, inside the bound, raised an unnamed `MemoryError` in both engines,
  and is refused by name since the rework (item 2). The fingerprint is reproduced; T1, T2
  and T3 hold as at E.
  - At the settings `proj_len()` refuses, each cell called on its own past the frame's
    check, every cell of `t` alone and of a code at months 0, 1, 11, 12, 120, 240 and 700,
    every parameterless cell and the engine cell at every item, on the eight twins, two
    points in force and the future point: at the domain test's 83 refused settings, its 13
    edges refused and its 70 not finite or not whole, 538,670 calls, 141,727 raising in
    both, each by E's message, and none moved. On the frame's tests' 34 tables, 25 of which
    `proj_len()` refuses, each case's point called so: 19,482 calls, 4,519 raising in both
    and none moved in value; 425 raise by another message, by design (*What it refuses* on
    the page). Where a cover reads the mortality table below its first age, an issue age of
    5 on the LEVEL shape, a cover below the table's first age and a read below it,
    `coi_rate` and the cells that open on it, 27 to 29 cells in all, the mortality, the
    fund, the claims and the residuals among them, raised S's `KeyError: ('M', 35)` at E
    and raise `ValueError: point_id 7: mort_table.csv has no rate at attained age 35` now;
    and where a path opens after the valuation date or after the point's issue month, or a
    month before it is read, `fx_rate` and the cells that open on it, 3 to 9 cells in all,
    the yen paid at issue, the yen flows and the FX ledger among them, raised S's
    `IndexError: single positional indexer is out-of-bounds` and raise `ValueError:
    point_id 7: fx_path_sec.csv's path has no level at month 0`. No frame `proj_len()`
    accepts reads a cell so.
- *The rows the tests build are compiled under their own References and tables* (M7's
  *Carried*): the K14 tests' S runs, the APL at another rate, another charge basis, the
  ratchet above today's excess and the yen paid at issue at another day's rate; the order
  test's row; the uplift's cold chain on the charge table without the LEVEL 保障部分; the
  domain test's edges; the ten-billion test's four rows; and the mortality table with a
  second male age at q = 1. M7 put them as `derived_refs` rows; each joins C4 as
  WholeLife's and Endowment's history rows do, built as its test builds it and swept
  compiled under the References and on the tables its test sets (`_histories`), since as a
  row of `derived_refs` each would join the committed table, which the fingerprint holds,
  and need a refreeze. The order row holds the compiled `net_cf(0)` to S's order, the
  claims before the conversion, by `float.hex`, where the other order parts in the last
  bit.
- *The caches* are §6.5's, derived in `spec_sec.py`'s comment from `issue_age_min_single`,
  `omega_age_max` and `future_horizon_mth` and held by the derivation test, which reads the
  three References from the model's own files and holds every size and inner width, and,
  since the rework, `Data.read_last_mth`, the last `t`, to it. `t`
  1,490 is the SINGLE shape's cover from issue at 0 to the end of the terminal age, 113,
  1,368 months, issued 120 months on, its month after and the roll-forwards' `t + 1` there.
  `(t, timing)` and `(t, kind)` share their outer size and so one inner width, the timings'
  9, Cython's unpickle code pooling 2-D temporaries by outer size: the kinds 3 to 8 lie
  inside the width, refused by the claims as `invalid kind` in both engines, as the fund's
  timings are in the count and the count's in the fund, as `invalid timing`. The shipped
  mortality table starts at 18, and on it no frame needs `t` past 1,273, so the committed
  points do not reach `t` whole, and a `t` one too small builds the shipped model and
  fails C4 at the contract's extremes compiled, where every cell's reach is asserted in
  modelx first, each cache read to its last index (*Faults*). The sample reaches each inner
  width, so mx2cy would raise one too small to what the sample reaches, and the derivation
  test alone sees it.
- *The exits' total is compensated,* `pols_exit_total()`, a Neumaier loop over the frame's
  months in S's order, `sum`'s float from Python 3.12, held to S's `sum` by `float.hex` on
  every twin behind the guard. Added left to right, it parts from it on 22 of the 28
  committed points. The order shows on a row of its own, the anchor cell's twin with its
  first four months' deaths set to 1, 2⁻⁵³, 2⁻¹⁰⁶ and 2⁻¹⁰⁶ and no other exit, where the
  sum in S's order is 1.0 and in the reverse order 1 + 2⁻⁵², which the exit-total test
  holds on every Python. The check reads it as S's does, and S holds the total in no cell,
  only in the check's verdict. Since the rework the test holds it at the edges of its loop
  too, each set on every committed point: the count at the largest float, where 13 totals
  are inf and the loop without its guard gives NaN on 10, and a mortality factor of 0.9,
  where 23 frames exit in their last month (*Review and rework*, item 3).
- *The claims' total adds its two kinds as S's does,* `claims(t, DEATH) +
  claims(t, LAPSE)`, one addition and no `sum`, S's float on every Python, which the
  all-total test holds by `float.hex` on every committed point in every month and on every
  twin. S's `claims(t)` takes its kind defaulted to `None`, which compiles as a keyword the
  typing guard refuses, so the total is the code `ALL`, and the spec's `twin_arg_map`,
  `_fx_whole_life_claims_total`, maps S's `None` to it for T1.
- *Python 3.11 needs no floor.* On 3.11 S's `sum` adds left to right, and S's total of the
  exits parts from this one in its last bits on all eight twins, by at most 7.8e-16
  policies; but S holds it in no cell, and its check compares it with the count on the
  books at `roll_fwd_tol`, 1e-9, so the verdict is the same bool and T1, which compares
  cells, finds none move: on 3.11 it holds FXWholeLife's twins with no floor (*Measured*).
  Two tests join the 3.11 step by node id, pinned in the conventions: the guard's own, 1
  assertion before the guard, and the exits' total, 8 since the rework and 5 at the C
  step: its committed points against `_neumaier`, a plain sum parting on some, the order
  row's exits, their sums in the two orders and the row's total in S's order, and the
  edges' totals against `_neumaier`, one infinite where the unguarded sum parts and one
  parting from its exits less the frame's last month. On 3.11 the guard's own passes, and
  the exits' total skips at the guard, naming 3.11, its eight held.
- *Each text decoded where a formula reads it.* The shape is the row code `shape_code`,
  LEVEL 0 and SINGLE 1, beside the flag `is_single`; the sex `sex_code`; the uplift's basis
  the flag `is_prospective`; the election on a target hit two flags, `is_convert` and
  `is_surrender`, `none` reading as neither, as S reads it; the path a point names its row
  of the paths, `fx_path_code`, −1 off the path; and each module flag an int. `currency`
  stays a label, which no formula reads, `Data` refusing any but USD since E. Each label
  validates its column as S's does, on a column `Data` holds to its codes, so each returns
  text on every table `Data` accepts, S's value of its column there, and compiles to `str`
  (§4, M12's review); the decode test holds each on every value. `point_id()` is the
  table's index as an int, which `Data` refuses where it is not a whole number below
  `2**53` in size, naming every point at fault, when a refusal first reads it, as the other
  jplib SEC models do from their C steps: E keyed `Projection` by the label itself.
- *The tables read by integers, each reader refusing where S's lookup raised* (M6's
  review). `coi_rate` reads `mort_table_array` at the attained age, after its
  `is_active(t)` branch, and refuses an age below the table's first by name, where S's
  lookup raised `KeyError`; `fx_rate` reads `fx_path_array` at the month held to the last
  the array holds, `read_last_mth` since the rework, after the branches S's lookup came
  after, before entry and off the path, and refuses a month before the path's first by
  name, where S's step function raised `IndexError`, and, asked on its own past 1,489, at a
  month no frame reads, on a path the file moves past it, reads the level held at 1,489
  where S's step function reads the file's later row, `proj_len()` refusing a frame that
  would read such a move;
  `lapse_rate_base` holds the policy year at the table's last, as S holds it, and
  `low_cv_rate` reads its steps in cover alone, at one to four years left, `min(years, 4)`.
  `proj_len()` refuses both points first, so each reader's own refusal is asked of the
  reader, at a month the frame would read, and of each cell that opens on it, in modelx by
  default and compiled (§4, M12's review). Compiled, each array's reader and `net_cf`
  raise `IndexError` outside the `t` cache, at 1,490 and −1, where modelx answers its value
  outside cover, and the three cells of a code at code 9, past the width, where modelx
  refuses it as a timing or kind it does not take: the refusal test's `COMPILED_ONLY` and
  the page list them.
- *The chains run one cell a month and 11 or 8 more* (§4; M10's *Carried*: measure the
  overheads again at the C step). Cold at the longest frame, `net_cf` runs 11 cells beyond
  its chain on the LEVEL shape, 1,306 deep, and 8 on the SINGLE, 1,375 deep, as at M7; on
  the LEVEL shape the count before new business 11 and the APL's cohort and its advance 9,
  each one more than at M7, the uplift 7, the fund and its benchmark 6 and the paying
  strand 5; on the SINGLE the count 7, the paying strand 5 and the fund and its benchmark
  4. Each row issued 120 months on runs as deep as the one issued now. `CHAIN_OVERHEAD`
  bounds them at 14, as at M7.
- *The stack is measured, and nothing is blocked by policy year* (K15; §4, M12's review).
  Each head bisected cold on a row of its own needs at most 280 KiB, the SINGLE shape's
  benchmark fund, `av0_pp` (*Measured*), 3.66 times inside 1 MiB, where K15 asks for twice,
  so no chain is blocked; and needing 320 KiB or less, the step lands before the owner's
  dispatched `cython_jp` run, by §4's rule, as the coordinator ruled at the review. The run
  that would show the bracket on Ubuntu's and Windows' legs is carried (*Carried*).
- *`UNHELD` splits the int References.* The seven bounds, `Data`'s horizon and, since the
  rework, `Data`'s `read_last_mth` are ints, compiled `long long`: a NaN set on one raises
  `ValueError` and an infinity `OverflowError` as it is set, compiled, where modelx refuses
  it by name on every point, and a fraction is truncated toward 0 as it is set, 10.5 to 10,
  12.5 to 12, 1,489.5 to 1,489 and −0.5 to 0, where modelx refuses it as not whole,
  printing `float()` of it. The horizon is refused so since this step, as `Cancer_JP_SEC`'s
  `Data` refuses it since M12's review: at E `Data` checked its finiteness and sign alone,
  read 12.5 as a horizon, refusing the point issued 13 months on and printing `int()` of
  it, 12, and refused −0.5 as below 0, printing 0; `read_last_mth`, new at the rework, is
  refused so from the first. The compiled refusal test holds each of the 38 settings so, 33
  at the C step: 27 not finite, the seven bounds at 10.5, the horizon at 12.5 and −0.5 and
  `read_last_mth` at 1,489.5 and −0.5; and it holds `UNHELD` to exactly the values of an
  int Reference its cases leave out. Each refusal prints a float Reference as `float()`
  prints it and a bound as `int()` does, and T5 holds each with a case written the other
  way.
- *One divisor an accepted input brings to 0, checked first, and M22's power.* The
  dynamic surrender divides the yen value by the yen paid at issue, a single premium times
  the TTM of its issue month, which underflows to 0 at a single premium and a TTM of
  1e-200 each, without a spread, all of which `Data` accepts. So `lapse_dyn_factor` checks
  it first and raises Python's `ZeroDivisionError: float division by zero` in both engines,
  as S raises it, where Cython's division would say `float division`; a test reaches it in
  modelx and the compiled refusal test compiled. Every other division is by a constant; by
  one plus the 市場価格調整's base rate, which `Data` holds above −1; by one plus the
  guaranteed rate's monthly rate; by one less a twelfth of a maintenance rate of at most
  1; by the APL cohort's count, checked above 0 first; or, as a modulus, by the months of
  a 積立利率適用期間, checked above 0 first. Expense inflation and the 市場価格調整 keep M22's
  form, written at E, raising Python's own `OverflowError` where the power is infinite
  from a finite base, which the compiled refusal test reaches.
- *Memory.* Every compiled comparison of more than one row goes through
  `_chunked_mismatches`, `C4_CHUNK` 10 rows at a time, the longest covers two at a time,
  each chunk removed and collected before the next. The shard's peaks are under
  *Measured*.

**Measured.** On the 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, one heavy run at a time,
no other builder running, the 1-minute load 0.46 to 1.17 as each timed run started:
- A build takes about a minute and three quarters with gcc: 101.3 s for the build the
  stack and the compile tests' development ran on, its peak 775 MiB and its tree's 1,112
  MiB, and 103.6 s for C6's, from the first commit's files, 775 and 1,116 MiB.
- *C6*: `python tools/bench_sec_cy.py jplib/fx_whole_life --build` on that build, run until
  three of its runs had every engine's run start at a 1-minute load below 2, as the tool's
  own line reports it: 0.65 to 1.09, 0.85 to 1.08 and 1.00 to 1.05, each run of the tool
  started once the load was below 2 and no other test, docs or bench run was going, in
  8 min 27 s, 8 min 12 s and 8 min 44 s. None was set aside. Each figure the median of the
  three, the range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,020 | 1.09 ms (1.07–1.14) | 1.91 ms (1.88–1.92) | 89–90 MB |
  | export | 616 | 11.2 ms (11.1–11.3) | 12.9 ms (12.9–13.4) | 89–90 MB |
  | modelx | 140 | 405 ms (397–410) | 493 ms (468–517) | 265 MB |

  - On `net_cf` the compiled model runs 10.4 times its export (9.9 to 10.5) and 366 times
    modelx (360 to 380); on `result_cf`, whose report's columns and DataFrame take two
    fifths of the compiled time, 6.9 (6.7 to 7.0) and 258 (249 to 270). The committed
    frames average 537 months, and each point's 1.57 MB ItemSpace is allocated, cleared and
    freed in turn.
  - The compiled peak grows by less than 0.1 MB over 6,020 points; modelx's by 175.6 to
    176.2 MB over 140. `Data` takes 0.03 to 0.05 s, the frames 0.20 to 0.22 s compiled,
    each `proj_len()` checking the References and its point's contract, path and history;
    every run sums `net_cf` to −571,316.296 a copy. The machine reported its CPU as an Intel
    Xeon at 2.30 GHz.
- *Stack*, on a build of the final formulas, each head cold on a row of its own, in a
  child of its own, by bisection in steps of 8 KiB, at the longest frames `proj_len()`
  admits, a female point covered to her terminal age, 113, from 6 on the LEVEL shape,
  paying for life or for 240 months, 1,296 months, and from 0 on the SINGLE, 1,368, issued
  now and 120 months on, on the mortality table carried down to 0, `Data` read at the
  chain's foot: on the SINGLE shape the benchmark fund, `av0_pp`, on 280 KiB and not on
  272; `net_cf`, the paying strand and the count on 256 and not 248; the fund on 240 and
  not 232. On the LEVEL shape `net_cf`, the benchmark and the ratchet's maximum on 272 and
  not 264; the paying strand, the APL's cohort and its advance and the count before new
  business on 248 and not 240; the fund on 224 and not 216. Alike issued now and 120 months
  on. With `Data` read first, each head needs 8 to 16 KiB less, the SINGLE benchmark 264
  to 272; every head in one child, `Data` read by the first, ran on 272 and not 264. 1 MiB
  is 3.66 times the deepest need, K15's twice met, so nothing is blocked by policy year;
  at uklib's CI factors of 1.6 to 3.2 the deepest would need 448 to 896 KiB, which a
  dispatched run is to show (*Carried*). The export needs a recursion limit of 2,774 for a
  cold `net_cf` at the end of the SINGLE shape's longest frame and 2,638 on the LEVEL's,
  and the sample's calls, in ascending `t`, 258, which `sample_sec.py`'s comment says.
- *The chains*, cold at the longest frames, by a script on the cold-depth test's six rows:
  as *Departures* gives them, every head inside `CHAIN_OVERHEAD`'s 14.
- *Times and peaks*, each `wait4`'s peak of the largest process, and the process tree's,
  sampled, in MiB:
  - the `fx_whole_life` shard, 16 tests, two builds among them, the model's and the NaN
    build's: by default 10 min 40 s (640.3 s; 641.6 s wall), its peak 3,136 MiB, its tree's
    3,409 MiB, the load 0.66 at its start, the splice grid's comparison 64.6 s of it; under
    `JPLIB_SEC_FULL=1` 17 min 43 s (1,063.1 s; 1,064.1 s wall), its peak 3,135 MiB, its
    tree's 3,420 MiB, the load 1.17 at its start, the full grid's comparison 436.4 s of it;
  - the `toolchain` shard, 1 test, 37.0 s by default and 36.6 s on the full grid, its peak
    368 MiB;
  - the module without the compile tests, by default, 314 passed and 258 skipped, in 3 min
    51 s (231.0 s; 231.6 s wall), its peak 1,401 MiB, the load 0.53 at its start (*J6*,
    below);
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 572 passed, in 16
    min 51 s (1,010.6 s; 1,011.3 s wall), its peak 1,972 MiB, the load 1.17 at its start,
    the codes test 129.0 s of it. Neither run warns;
  - jplib's suite without the SEC modules, 1,471 passed, 16 skipped and 22 deselected, in
    13 min 48 s (827.7 s; 831.1 s wall), its peak 3,159 MiB, the 22 the compile cases of
    the seven models at stage EC, FXWholeLife's three among them, and the toolchain's;
  - `doccheck.py`, 577 pages and 0 warnings or errors, in 3 min 30 s (209.8 s wall), its
    peak 1,594 MiB, on the first commit's tree, and in 3 min 58 s (237.7 s wall), its peak
    1,604 MiB, the load 0.46 at its start, on the second's.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` whole, 519 passed and 37 skipped in 6 min 52 s
  (413.2 s wall), its peak 3,087 MiB, T1 on FXWholeLife's twins with no floor among them,
  31.5 s on its own; the `test` job's 3.11 step as the workflow writes it, 11 passed and
  25 skipped in 4 min 10 s (262.8 s wall), its peak 2,917 MiB: FXWholeLife's guard test
  passes, and the exits' total skips at the guard, naming 3.11, after its five held, its
  full-grid case skipping without `JPLIB_SEC_FULL`; since the rework, after its eight
  (*The rework's gate*).
- *J6, within it.* The module by default, alone, the load 0.53 at its start: 314 passed
  and 258 skipped in 3 min 51 s (231.0 s; 231.6 s wall), its peak 1,401 MiB, within J6's
  five minutes by 69 s, where M7 left 294 passed in 216.9 s. The C step's tests that run
  by default take 43.6 s of it: the codes test 31.9 s, 27.8 s of call and 4.0 s of
  teardown, on the 28 committed rows and the splice core's 30, in place of E's also test,
  3.8 s at M7; the representation section's 14 tests 11.0 s, the claims' total 4.6 s, the
  parameterless cells 3.1 s and the exits' total 1.6 s the most of them; and the
  runner's stop outside a library 0.7 s. The fingerprint test takes 11.9 s and the close
  after it 4.3 s, where M7's took 16.2 s and 3.9 s.
- *J6, since the rework* (*Review and rework*): the module by default, alone, the load 0.66
  at its start, 325 passed and 258 skipped in 4 min 10 s (250.1 s; 250.7 s wall), its peak
  1,402 MiB, within J6's five minutes by 50 s. The rework's tests take 12.6 s of it, the
  reader test 6.5 s and `COVER_PAST`'s two frames of 900 months 4.9 s, and the exit-total
  test's edges 0.8 s more; the 276 timings both runs share came to 236.3 s against the C
  step's 230.2 s. A run of the first rework commit's tree twenty minutes earlier took
  287.5 s, 12.5 s inside five minutes, the machine slower then: the two models, the C
  step's and the rework's, timed alternately on two of the module's tests, ran alike. No
  cut was due.

**Gate.** Every item of the brief's, on `ea519f9`'s files before it was made and, for the
docs, on `c68dbb5`'s tree:
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=fx_whole_life python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 16 passed, and with `JPLIB_SEC_FULL=1`, 16 passed, the
  stack test's warning naming its bracket each time, 288 KiB and not 256; the same with
  `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*; on Python 3.11, the two conventions modules and the `test`
  job's 3.11 step, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `FXWholeLife_JP_SEC`,
  `Medical_JP_SEC` and `Cancer_JP_SEC`: each current, and its fingerprint reproduced;
  FXWholeLife's in 7.6 s and 22.7 s, their peaks 429 and 1,563 MiB.
- `check_sec_harness.py`: each copy agrees with uslib's outside the product specs, 149
  statements compared, uklib's 76 and jplib's 68 set aside as each library's own, jplib's
  one more than at `5602e5a`, `_fx_whole_life_claims_total`.
- `doccheck.py`, 577 pages and 0 warnings or errors, on each commit's tree;
  `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the two pages it
  regenerated; `md_lint.py` over jplib 0.
- The page test, `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, the one
  test that reads `model-sec.md`, run again on `c68dbb5`'s files: 7 passed, a model each,
  FXWholeLife's among them; no test reads `index.md`.
- `git rebase claude/sharp-galileo-4xqc1l`, before each commit's gate and after the second:
  up to date, the base `5602e5a`.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories.
- The rework's gate, on `c747428`, is under *Review and rework*.

**Faults.** Each fault was injected into a scratch copy of the repository's tools, workflow
and jplib, one at a time, by a script, and each run was held to the test meant to catch it.
45 were injected, seven of them on a build of their own and one in a build's generated C,
and all 45 were caught on the C step's final tree, one as the module was collected, by its
own assertion, and by the test meant to catch it once that assertion was dropped too. The
rework's 23, all caught, are under *Review and rework*.
- *A dict cache:* `check_fx_ledger` left out of the sample, its residual untraced. C3, the
  typing guard, on a build.
- *A Python object in a cell's C locals:* `coi_rate`'s attained age through `int()`. C3,
  on a build.
- *A refusal's message differing between engines:* `lapse_dyn_factor`'s divisor
  unchecked, which only the inputs the sample does not hold bring to 0. The compiled
  refusal test, on a build: compiled `float division`, modelx `float division by zero`.
- *A power past the largest float unguarded:* `mva_rate` without M22's raise. The compiled
  refusal test, on a build: compiled an infinity carried on, modelx `OverflowError`.
- *A cache one too small the sample does not reach,* `t` 1,489, its derivation left alone:
  C4 at the contract's extremes, compiled `IndexError` where modelx reads on, on a build;
  and the derivation test without one.
- *An int bound written as a float,* `omega_age_max` 113.0: the compiled refusal test,
  10.5 held as set, on a build.
- *`UNHELD` short of a value its cases leave out,* the horizon at −0.5: the compiled
  refusal test, which holds `UNHELD` to exactly those values, on a build.
- *A Python builtin in a cell:* the exits' total as S's `sum()`. The conventions' static
  test.
- *A total's compensation dropped,* the exits added plainly, and *a total's order,* the
  exits from the frame's last month: the exit-total test, each, the second on its order
  row.
- *A total of the wrong kinds,* `ALL` as `DEATH` twice: the all-total test.
- *The cash flow's terms in another order,* the conversion before the claims: the order
  test, on its row.
- *A decode by rounding,* the 低解約返戻金's years left rounded to the nearest: T1, the
  twins cell by cell.
- *An array read unchecked on one side,* the lapse table read past its last year: the
  fingerprint test.
- *An array built by row position,* the lapse table's years placed by their rows: the
  out-of-order test, every input read out of order at once, by default.
- *A reader's own refusal dropped,* `coi_rate`'s below the mortality table: the reader
  test, in modelx by default.
- *A reader's check ahead of the branches S's lookup came after,* `fx_rate`'s before its
  entry and its path flag: the future test, a point issued a month on refused at month
  0, before its entry, where its path opens.
- *A vector of another dtype,* `rate_period_y` as float64: the dtype test.
- *A numpy scalar returned,* `point_id()` unconverted: the parameterless test.
- *The sample's limit off its comment,* 11,000: the sample's test.
- *The runner blind to a newer tool:* the rebuild test.
- *`point_id`'s `2**53` bound dropped:* the cannot-hold test, at exactly `2**53`.
- *A check that passes NaN,* `check_net_cf` written `not abs(r) > tol`: the NaN-residual
  test.
- *The also dropped from a C4 call,* the chunked comparison's: the conventions' static
  test.
- *A code the also leaves out,* `ALL` dropped from `_FX_WHOLE_LIFE_CODED`: the module's
  own assertion on the kinds, as it is collected; and, that assertion dropped too, the
  codes test, on every committed row.
- *A code inside a widened cache taken,* `pols_if_at` reading every timing from `AFT_DECR`
  up as `AFT_DECR`: the cannot-hold test, the fund's timing in the count no longer
  refused.
- *A cache one too small the sample reaches,* the timings 8 wide, and *two widths of one
  outer size,* the kinds' cache 3 wide: the derivation test, each.
- *A 2-D cache unpickled through a temporary of another shape:* the generated C's
  `pols_if_at` declared 1,490 by 4, the count's own timings, its unpickling left pooled
  with the 1,490 by 9 caches. The unpickle test's finder, on the edited source of the
  gate's build.
- *The guard inverted.* The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* *an assertion moved past the
  guard* and *a pinned count off by one*: the conventions' 3.11 test, each.
- *FXWholeLife's shard missing from `cython_jp`.* The conventions' shard test.
- *A refusal naming `idx + 1` for `point_id()`,* `apl_int_rate`'s: the label test of the
  frame's refusals, on the extract.
- *A float Reference printed as set,* `apl_int_rate_max`: its case written as an int. *A
  bound printed as set,* `issue_age_max_level`: its whole-float case. Each by its test.
- *The contract's bound unrefused,* a terminal age past `omega_age_max`: the cover test.
- *The longest rows shortened,* the LEVEL shape from 7, and *the chains' bound below the
  measured,* `CHAIN_OVERHEAD` 10: the cold-depth test, each.
- *A cell a chain recurses through formatting its refusal,* `pols_payer`'s month, and
  *holding text*, `pols_payer` comparing a label: the chain test, each.
- *A horizon that is not whole unrefused:* the horizon test. *An int Reference's fraction
  unrefused in modelx,* `omega_age_max`'s: the domain test.
- *A label raising on a table `Data` accepts,* `shape()` taking LEVEL alone: the decode
  test.

**Carried into later products.**
- *A dispatched `cython_jp` run shows the stack's bracket before M14* (§7, *Paused*), as
  M4's, M6's, M10's and M12's records carry it. M8 lands before it, by §4's rule of M12's
  review, as the coordinator ruled at M8's: FXWholeLife's deepest chain, the SINGLE shape's
  benchmark fund at the end of the 114-year cover, needs 272 to 280 KiB here with gcc, 3.66
  times inside 1 MiB and below Medical's 312, and uklib's CI factors of 1.6 to 3.2 would
  take it to 448 to 896 KiB, still inside 1 MiB. The run is the owner's to make.
- *T6's absolute floor* stays carried to the Close (M19) for the owner (§4, *Decided at
  the review of M7*): the fingerprint holds a count too small for T6, and no harness
  changed here.
- *S's defects* (*Record — M7*, *Departures*, item 10) wait for the owner's decision on S;
  a fix moves the twins and the splice together.
- *A horizon that is not whole is refused by name* in FXWholeLife's `Data` from this step,
  printing `float()`, as Cancer's since M12's review. Term, IncomeTerm, WholeLife,
  Endowment and Medical carry the form to the Close (M19), as *Record — M12* says.
- *A sum whose float reaches no cell needs no 3.11 floor.* The roll-forward check's total
  is S's `sum`, which S holds only in the check's verdict, so on 3.11 T1 moves nowhere and
  only the bit test skips. A later product's `sum` that reaches a cell T1 compares, as
  Cancer's residual does, wants its floor measured as Cancer's was.
- *The rows a test builds under References of its own join C4 as history rows,* compared
  compiled under the References and tables their tests set, as WholeLife's and
  Endowment's C steps did, rather than as `derived_refs` rows, which would join the
  committed table and need a refreeze; a later product's E record that names such rows for
  `derived_refs` should say which it wants.
- *J6*: the module's default run stands within five minutes, 250.1 s below a load of 2
  since the rework, 50 s inside it, and 287.5 s on a slower hour (*Measured*). The codes
  test, 31.9 s of it at the C step, is the C step's largest addition; were a later run to
  stand past, it is the cut that keeps every kind, as Cancer's rework ran its also on
  three committed rows by default. Its compile tests run in the shard.
- *A table keyed by a clock a frame reads is held to the last month or age a frame reads*,
  as `FIA_US_SEC` holds its index paths and FXWholeLife its FX paths since the rework,
  `read_last_mth` derived with `t`: a later product's array sized by a key its file gives
  would ask for what the key asks, where a row past every frame is to be held nowhere.
- *The mortality arrays are sized by the file's last age* in all seven jplib SEC models,
  FXWholeLife's among them (*Review and rework*, item 7), for the Close (M19): padded from
  age 0 to the table's last age, the gap refusal bounding the ages between its first and
  its last and not the first, so that a table moved whole by `2**40` is refused by name on
  every frame before the array is built, and `Data.mort_table_array()` asked directly
  raises an unnamed `MemoryError` in each. The coordinator ruled at landing that the Close
  sizes each from the table's first age or bounds that age by the contract, no number
  moving (§4, *Decided at the review of M8*); this step changed none of them.
- *Table keys untested at `2**53`* (item 7), for the Close (M19): WholeLife's mortality age
  and lapse policy year, bounded and untested there, and its APL cohorts' `s` and Term's
  lapse pool's `lag`, tested at 1e19 alone. No other model's key is unbounded or untested,
  and none finds a gap by a range over a table's extent.

**Review and rework.** The review, at `c68dbb5`, re-ran the C step's proof on a comparator
of its own and found no value apart: E against this model on 201 rows of its own making,
none committed, from ten S points on a mortality table carried down to 0, 183 of them
restated in force, eight future rows and seven K14 histories, and on the committed table
under References and tables of its own, every input's rows reversed, paths with irregular
steps to month 5,000 and a lapse table cut to 12 years among them, agree in 16,582,484
values, and the compiled model against modelx in 16,585,715, bit for bit, kind and a zero's
sign, the labels and the engine cell compared apart. It reproduced the two refusals that
moved by design, a path opening late and a mortality table opening above the issue age;
the horizon's refusals and `UNHELD`'s 33 settings; the exits' loop, `sum`'s own line for
line, over 300,000 fuzzed sequences on 3.13, and the 3.11 floor, needing none; the claims'
total; the tables read by integer; the caches; the stack's bracket; and C6, every figure
within what the machine does between runs. It found six findings: one in the numbers (1),
M2's *Carried* rule on the tables' keys unmet, with its test gap (2), two gaps in what the
tests hold (3 and 4) and two in prose (5 and 6); and it injected 35 faults, 30 caught, four
missed (findings 2 to 4) and one with no effect. The coordinator decided each as below, and
ruled on the three points the C step left open: the history rows stay rows of
`_histories`, not of `derived_refs`; M8 lands before the dispatched `cython_jp` run, its
deepest chain needing 280 KiB, inside §4's 320; and that run stays carried. At landing it
ruled on the two points the rework left open: `proj_len()`'s refusal of a frame that reads
a path's move past `read_last_mth` stands (item 1), and the Close takes the mortality
arrays (item 7). The rework answers the findings in `bed7f7f` (findings 1 and 2, the
model's changes with their tests and prose, and finding 4's test path, which shares
finding 1's table) and `c747428` (findings 3, 5 and 6, a test and the prose), on
`c68dbb5`. No shipped number moved: the committed table is unchanged and the fingerprint
reproduced. The four landed as built, by fast-forward, the rework's two re-made with a
signature first, their trees and messages unchanged.

1. *The paths' width* (finding 1). `fx_path_array()` was as wide as the file's last month,
   filled to it by a loop, and `Data` accepts any whole month below `2**53`: a row at
   `2**40`, past every frame, which E projected, asked both engines for 40 TiB and raised
   an unnamed `MemoryError`, a number moving from E's value to an error, which the record's
   "no other setting E read is refused" missed. `Data` now holds each path by month to
   `read_last_mth`, a new int Reference of `Data`'s, 1,489, the last month any frame reads,
   the last element of `t`, `12 * (omega_age_max + 1 - issue_age_min_single) +
   future_horizon_mth + 1`, derived in `spec_sec.py`'s comment beside `t` and held to it by
   the derivation test, as `FIA_US_SEC` holds its index paths to its own `read_last_mth`
   through `scenario_last_mth()`. `fx_path_last()` returns it, refusing by name a value
   that is not finite, not whole or below 0, printing `float()` of it, and
   `model_point_table()` asks it after the horizon, so that every point refuses it first
   (§4, M12's review); a new test refuses each on every point, and `UNHELD` holds the
   compiled cut, 1,489.5 held as 1,489 and −0.5 as 0, 38 settings in all. `fx_path_array()`
   is 1,490 months wide, filled by slices, each level carried to 1,489; a row past it,
   which `fx_path_table()` checks as it checks every other, is held nowhere. `fx_rate`
   reads `min(t, read_last_mth)` as before, so no frame's value moves. A new vector,
   `fx_path_beyond()`, holds each path's first month past 1,489 at which its level moves,
   −1 where none does, and `proj_len()` refuses by name a point whose frame reads that
   move, at or before the month after the frame. No shipped path moves past 1,489 and no
   frame at the shipped References reads past it, so the refusal keeps a smaller
   `read_last_mth`, or a longer horizon set without it, from moving a number; it goes past
   the review's fix, `FIA_US_SEC` holding no such refusal, and the coordinator kept it, a
   frame refused by name where it would read the level held at `read_last_mth` in place of
   S's. The reader test (item 4) gives the path of the point issued 13 months on a
   row at `2**40`, and that point projects every report exactly as on the committed
   paths, as E projected it, in modelx by default and compiled; the long-tables compiled
   test gives each path a row at `2**40`; and `COVER_PAST` refuses a frame that reads a
   move past `read_last_mth`, with the paths held to 227 and with a move at the month after
   a frame of 900, and projects with them held to 228, and to 900 where the path moves
   again at 901, which no frame reads. The docstring table, the page and *Departures* say
   so, and the scaffolding's `Data.rst`, regenerated, lists `fx_path_beyond`.
2. *The tables' keys* (finding 2). `mort_age_first()` and `lapse_last_year()` found each
   gap by a range over the table's extent, `set(range(first, max + 1))`, carried from E, so
   that a key far past the others, inside the bound, raised an unnamed `MemoryError` in
   both engines where the named gap was due. Each now finds its gaps from the keys the
   table holds, in order, as `WholeLife_JP_SEC`'s `Data` does, the lapse table's last span
   named to the table's last year: an age of `2**52` beside the others is refused as "no
   line holds sex M, ages 110 to 4503599627370495", and a policy year of `2**52` as "no
   line holds shape LEVEL, policy years 22 to 4503599627370495; no line holds shape
   SINGLE, policy years 22 to 4503599627370496". `fx_path_table()` refuses a month of
   `2**53` or more by a message of its own, `month must be below 2**53`, where the
   whole-number message took it, and its docstring names the bound. `UNREADABLE` holds the
   mortality age, the policy year and the path month at `2**53`, and an age and a policy
   year at `2**52`, five cases, in modelx by default.
3. *The exits' total at the edges of its loop* (finding 3). The exit-total test held
   `pols_exit_total()` on the committed points alone, where the loop's test of its error's
   finiteness decides no total and no frame's last month holds an exit, so that the
   review's two faults, the guard dropped and the loop a month short, passed the module and
   the conventions. It now holds the total at `EXIT_EDGES` too, each set on every
   committed point: `policy_count` at `sys.float_info.max`, where 13 of the 28 totals
   overflow to inf and the loop without its guard gives NaN on 10; and `mort_adj` at 0.9,
   where the terminal age's rate is below 1 and 23 of the 28 frames exit in their last
   month. Each total must be `_neumaier` of its exits, by `float.hex`; some total at the
   largest count must be inf where the sum without its guard parts from it, NaN; some at
   0.9 must part from its exits less the frame's last month; and, past the guard of the
   sums' bits, on Python 3.12 and later, each must be `sum` of its exits. By default it
   takes the anchor cell's twin, point 1, which meets both edges, its total at 0.9
   0.9999998483773411 and the short loop's 0.9999998158380958, and the full grid the other
   27 points. Its assertions before the guard go from 5 to 8, which
   `HELD_BEFORE_THE_GUARD` pins, and the 3.11 step was run again (*The rework's gate*).
4. *A path whose last step moves* (finding 4). The shipped paths end on two equal levels,
   120 at 228 and at 240, and their copies likewise, so that `fx_rate` read a month short
   of a path's last level passed every test. The reader test,
   `test_each_path_is_held_to_the_last_month_a_frame_reads`, reads the committed table
   beside two copies of S point 7's twin, M35 on the path, its frame 900 months, labelled
   101 and 102, each on a test path of its own: 101 on S's path with its last step moving
   the level, 118 at 240, and 102 on a path of two rows, 150 from month 0 and 117 at
   1,489, `read_last_mth` itself, so that the array's last column holds a level of its
   own. `fx_rate` is held to S's step function, read from the table as S reads it, at the
   month before each last step, at it and past it, at 1,488, 1,489 and 1,490, and at
   `2**40 − 1`; at `2**40` itself, which no frame reads, it reads the level held at 1,489,
   120, where the step function reads the row's, 100. Points 101 and 102 project their
   frames, each check closing. Its compiled twin,
   `test_the_compiled_model_holds_each_path_to_the_last_month_a_frame_reads`, reads the
   same months to 1,489 in a compiled child and sweeps the three points compiled against
   modelx.
5. *C6* (finding 5). The page divided this machine's times by `WholeLife_JP_SEC`'s page's,
   timed on a machine reporting 2.10 GHz where this one reported 2.30, 0.76 on `net_cf`
   and 0.85 on `result_cf`, and made a month cost about what one of WholeLife's does, 2.0
   µs against 1.9; on one machine the review found 0.89 to 0.98 on `net_cf`, a month 1.2 to
   1.3 times WholeLife's. The page and this record drop the ratio and the cost of a month,
   keeping the page's own figures, the CPU it reported, the frames' average length, 537
   months, and a point's ItemSpace, 1.57 MB. `c68dbb5`'s message carries the comparison;
   it is not rewritten, and `c747428`'s says it is withdrawn. C6 was not rerun.
6. *`claims`' docstring* (finding 6). It said that any other kind raises in every month,
   "as in `FXWholeLife_JP_S`, which reads no guard first". S reads `t >= proj_len()` first,
   returning 0.0 there for any kind, and in the frame raises `invalid kind: <kind>`, naming
   it. The refusal in every month, by one constant message, before the guard of cover, is
   `WholeLife_JP_SEC`'s since its C step (M4), and here a departure from S: the docstring
   says so, and so do the page's departures, whose row gives S's two answers, and its list
   of what the model refuses.
7. *The scan*, the coordinator's, reported and changing nothing: the other six jplib SEC
   models searched for three forms, each hit carried to the Close (M19) (*Carried*).
   - *An array sized by a key a file gives, with no gap refusal bounding it.* Every
     model's mortality array, FXWholeLife's among them, is padded from age 0 to the file's
     last age, and the gap refusal bounds the ages between the table's first and its last,
     not the first. A table moved whole by `2**40`, no gap in it, is refused by name on
     every frame before the array is built: by the reader's own `has no rate at attained
     age` in Term, IncomeTerm and Cancer; by the terminal age above `omega_age_max` in
     WholeLife, Medical and FXWholeLife; and by the cover against the table's ages in
     Endowment. Asked directly, `Data.mort_table_array()` raises an unnamed `MemoryError`
     in all seven. No other array is sized by a file's key: each is bounded by a row count
     or by the contract, Endowment's `k` at most 22 and IncomeTerm's `j` below `guar_m`.
   - *A gap found by a range over a table's extent.* None: the six find their gaps from
     the keys held.
   - *A table key unbounded, or untested at `2**53`.* Every key is bounded below `2**53`.
     WholeLife's mortality age and lapse policy year are not tested at `2**53`, and its APL
     cohorts' `s` only at 1e19; Term's lapse pool's `lag` only at 1e19. IncomeTerm,
     Endowment, Medical and Cancer test theirs at `2**53`.

*The rework's faults.* Twenty-three, each injected into a scratch copy of the final tree's
tools, workflow and jplib by a script, one at a time, and each run held to the tests meant
to catch it: all 23 caught, RW22 on a build of the rework's formulas. The review's four
misses:
- *RW1, the three `2**53` bounds dropped at once*: `UNREADABLE`, the age at `2**53` refused
  as two gaps, age 35 and ages 110 to `2**53 − 1`, not by its bound, in 3 s.
- *RW2, the exits' finite guard dropped*: the exit-total test, point 1's total at the
  largest count NaN where the compensated sum is inf, in 10 s.
- *RW3, the exits' loop a month short*: the exit-total test, point 1's total at 0.9
  0.9999998158380958 where it is 0.9999998483773411, in 9 s.
- *RW4, `fx_rate` a month short of the last month held*: the reader test, point 102's
  `fx_rate(1489)` 150 where the step function reads 117, in 11 s.

And one or more for each change:
- *RW5b, the paths held to the file's last month, `c68dbb5`'s width*: the reader test,
  `fx_path_last()` `2**40` where 1,489 is held, in 10 s. *RW5, the array as wide as the
  file's last month, `fx_rate` reading to 1,489*: every frame reading past month 253
  raising `IndexError`, the reader test erroring in its fixture's committed reports, in
  11 s.
- *RW6 and RW7, a gap found by a range over the table's extent*, the mortality table's and
  the lapse table's: `UNREADABLE`'s far key, an unnamed `MemoryError` under a 6 GiB cap
  where the span is named, in 7 s each.
- *RW8, the lapse table's span past a shape's last year dropped*: `UNREADABLE`, the far
  policy year naming one shape's span alone, in 6 s.
- *RW9, the array's slices a month short*: the reader test, point 101's `fx_rate(1489)` NaN,
  in 12 s.
- *RW10, `proj_len()`'s refusal of a move past `read_last_mth` dropped*, *RW11, it a month
  short* and *RW20, it a month too wide*: `COVER_PAST`, the first two not raising at 227
  and at the month after the frame, the third refusing the move at 901, in 11 s, 16 s and
  13 s.
- *RW12, any row past `read_last_mth` taken for a move*, and *RW21, the row at
  `read_last_mth` itself taken for one past it*: `COVER_PAST`, the paths held to 228
  refused, the first for the row at 240 that repeats the level, in 10 s and 9 s.
- *RW13 to RW15, `read_last_mth`'s finiteness, wholeness and sign unchecked*, and *RW16,
  `model_point_table()` not asking it*: the `read_last_mth` test, in 2 s each.
- *RW17, the month's bound folded back into the whole-number message*: `UNREADABLE`, the
  month at `2**53`, in 15 s.
- *RW18, `read_last_mth` off its derivation, 1,488*: the derivation test, in 1 s.
- *RW19, the exits' total's pin left at 5*: the conventions' 3.11 test, the assertions
  before the guard and the pin parting, in 2 s.
- *RW22, `UNHELD` without `read_last_mth`'s cut of 1,489.5*: the compiled refusal test,
  its hold of `UNHELD` to the values its cases leave out finding it, in 59 s.

*J6.* The rework adds twelve cases, eleven of which run without the compiler and by
default: the reader test, the `read_last_mth` test, `UNREADABLE`'s five and `COVER_PAST`'s
four; the twelfth, the reader test's compiled twin, runs in the shard. The exit-total test's
edges run by default on the anchor cell's twin alone, which meets both. By default 325 pass
and 258 skip, in 250.1 s at the gate, within J6's five minutes by 50 s, the rework's tests
12.6 s of it (*Measured*); on the full grid 583 pass, in 1,090.3 s, where the C step's 572
took 1,010.6 s. No cut was due.

*The rework's gate*, on `c747428` on `bed7f7f`, on `c68dbb5`, the two commits as they stand,
`git rebase claude/sharp-galileo-4xqc1l` first and last finding the branch up to date, its
base `5602e5a`; each run alone on the 4-CPU machine, the 1-minute load 0.66 to 1.73 as each
started. The module's two runs ran on the second commit's files but `Data.rst`, which no
test reads: the scaffolding regenerated it during the second run, and it went into the
first commit. Every other run was on the tree as committed.
- The `fx_whole_life` shard, `JPLIB_REQUIRE_CYTHON=1 -m cython`: by default 17 passed in 12
  min 33 s (752.7 s; 754.0 s wall), its peak 3,136 MiB, its tree's 3,419 MiB, the load 1.01
  at its start, the splice grid's comparison 75.3 s of it; under `JPLIB_SEC_FULL=1` 17
  passed in 18 min 16 s (1,096.0 s; 1,096.7 s wall), 3,135 and 3,420 MiB, the load 1.19 at
  its start, the full grid's comparison 438.3 s of it; the stack test's warning naming its
  bracket, 288 KiB and not 256, as at the C step. The reader's compiled twin takes 11.5 s
  by default and 10.7 s on the full grid; the 16 tests both gates share took 740.4 s by
  default against the C step's 639.1 s, C3's build 108.6 s against 97.0 s, and 1,084.0 s
  on the full grid against 1,061.5 s, the machine's speed moving with the hour
  (*Measured*). The `toolchain` shard: 1 passed, in 42.2 s by default and 40.9 s on the
  full grid, its peak 368 MiB.
- The module, `-m "not cython"`: by default 325 passed and 258 skipped in 4 min 10 s (250.1
  s; 250.7 s wall), its peak 1,402 MiB, the load 0.66 at its start; on the full grid, under
  `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 583 passed in 18 min 10 s (1,090.3 s;
  1,091.1 s wall), its peak 1,973 MiB, the load 1.00 at its start, the codes test 140.6 s
  of it. Neither warns. It collects 597, 583 without the compile tests.
- jplib's suite without the SEC modules, `-m "not cython"`, 1,471 passed, 16 skipped and 22
  deselected, as at the C step, in 13 min 37 s (816.8 s; 820.5 s wall), its peak 3,049 MiB;
  the page test, `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, the one
  test that reads `model-sec.md`, among them, and run again on its own: 7 passed, a model
  each.
- Python 3.11, the venv: `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` whole, 519 passed and 37 skipped, as at the C step, in 6
  min 54 s (413.6 s; 414.3 s wall), its peak 3,482 MiB; the `test` job's 3.11 step as the
  workflow writes it, 11 passed and 25 skipped in 4 min 33 s (272.7 s; 287.4 s wall), its
  peak 2,915 MiB: FXWholeLife's guard test passes, and the exits' total skips at the guard,
  naming 3.11, after its eight held, its full-grid case skipping without `JPLIB_SEC_FULL`.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the seven jplib SEC
  models: each current, and its fingerprint reproduced; FXWholeLife's in 10.4 s and 26.1 s,
  their peaks 428 and 1,563 MiB.
- `check_sec_harness.py`: 149 statements compared, uklib's 76 and jplib's 68 set aside, as
  at the C step.
- `doccheck.py`, 577 pages and 0 warnings or errors, in 3 min 54 s (233.6 s wall), its peak
  1,611 MiB; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files, after
  `Data.rst`, which it regenerated, `fx_path_beyond` new; `md_lint.py` over jplib 0.
- The rework's 23 faults, above.
- C6 was not rerun, as the coordinator decided: the rework adds to the projection only
  `proj_len()`'s read of `fx_path_beyond()`, once a point, and its other changes are to
  `Data`'s cells, read once a model, to the tests and to the prose.
- No CSV changed, so no names search was due.
- At landing, `c747428` fast-forwarded onto `claude/sharp-galileo-4xqc1l` from `5602e5a`,
  the rework's two commits re-made with a signature on the same trees and messages, which
  the builder had made as `961b371` and `9d8dc00` without one: `check_sec_harness.py`, 149
  statements compared, 77 and 76 set aside and 77 and 68; `gen_sec_points.py --check` and
  `gen_sec_fingerprint.py --check` for the seven jplib SEC models, each current and
  reproducing its fingerprint; `md_lint.py` over jplib 0; `gen_scaffolding.py --dry-run` 0
  files; jplib's tests collected, 6,084; the module's tests the rework changed or added,
  with the horizon's and the caches' derivation, `-m "not cython"`, 68 passed and 1 skipped
  in 42.1 s; the `fx_whole_life` shard compiled, `JPLIB_REQUIRE_CYTHON=1 -m cython`, 17
  passed by default in 760.7 s from a load of 1.03, the stack test's warning naming 288 KiB
  and not 256; `doccheck.py` 577 pages, 0 warnings or errors, in 267 s; no CSV changed, so
  no names search was due; each commit's trailers present.

### 6.6 Medical insurance (医療保険) — `Medical_JP_SEC` (E: M, C: M)

*Today:* `t` is the policy month from issue, 0-based, and the frame runs `0 .. proj_len() - 1`.
`proj_len()` is `12 × (ω − x + 1)` on the 終身 chassis, ω being the table's terminal age (116
male, 118 female), and `12 × (expiry_age() − x)` on the 定期 flag, whose last ten-year renewal
completes by 80. All nine points are new business, with frames of 468 to 1,164 months.

S has no in-force mechanism. `pols_if_init()` is the count column, 1.0 on every point, every
recursion is based at `t <= 0` or `t == 0`, there is no in-force column, and no formula reads
`issue_date`. The only route is a new point at the attained age on an anniversary. Restated that
way at month 60, point 1's remaining net cash flow per policy is 3,705.19, against S's 56,600.90
from month 60. It pays the ¥57,800 of acquisition expense and initial commission again. Its
lapse curve restarts, so `pols_if` runs 4.7 % low after 12 months and 10.1 % after 60. It loses
every ledger, and the lapse ratio of 0.285, past `w_ref`, which at λ = 0.3 loads S's incidence
but not the restated point's (11,662.57 against −28,573.91, every effect together). Point 7
loses its waived share, 2.6 % at month 60 and 6.9 % at 120. Point 6, restated at age 40, renews
to 80, a frame of 480 months against 420. No ledger binds at the shipped inputs, so a lost
ledger moves no number and T2 cannot see it.

*E — the opening state* (D6). Every column is a scalar, measured at the start of month 0 before
any month-0 event, beside `policy_count` and `duration_mth`:
- **`lapse_cum_init`** and **`cohort_frac_init`**, S's `lapse_cum(d)` and `pols_if(d)`: the
  issued cohort's lapsed share and its share in force. S divides by `pols_if_init()`, which D5
  makes 0 on new business, so the ratio is written count-free, each month adding `cohort_frac ×
  (1 − q) × w` (Term_UK_SEC's form), where `cohort_frac(t)` is a chain of its own opened from
  the column and holding no count, as Term_JP_SEC's is (§4, *Settled by Term's E step*).
  Term_UK_SEC rebuilt the share from its deaths ledger; Medical keeps none, so the share is a
  column. Both feed only the selective-lapse loading.
- **`agg_days_dis_init`** and **`agg_days_acc_init`**: expected days per surviving policy, each
  in `[0, LA]`. S's spell convention [std] resolves a stay in its starting month, so the
  ledgers count every spell begun before month 0 in full, a stay in progress included; an
  extract adds that stay's remaining days. One limb at `LA` is a contract state S's expectation
  never reaches. Both at `LA` is S's last month of cover, since `term_rate(0) = 1` ends it at
  the close of month 0. `Data` accepts it, as S's timing, M9 decided (*Record — M9*,
  *Departures*).
- **`adv_paid_init`** (JPY, `[0, adv_cap]`) and **`lump_count_init`** (`[0, lump_max_count]`),
  each 0 without its rider. Both caps are product-wide References. `adv_paid = adv_cap` stands
  for an exhausted rider, which a cap raised later would reopen; CI's template flags such a
  value.
- **`waived_init`**, in `[0, 1]`. It needs no 特則: the base disability waiver can put a
  policy on waiver, though S gives that waiver no incidence.

No companion or cohort vector is needed. Nothing straddles `t = 0`: unlike IP's cohorts, a stay
in progress is an incurred claim that S pays in its starting month. The 60-day limit acts
inside the stay expectation, and the 180-day rule carries no state in S. All seven columns are
history that S recomputes from today's inputs, each with a K14 test: the incidence and stay
tables, `s_dis`, `share_3dis`, the lapse table, `waiver_inc_mult`, `adv_freq` and `adv_sev`.

Static, with no column: `L1`, `LA`, the riders, the 特則, the floor and the multiples;
`premium`, which on a renewed 定期 point is the current term's (S holds renewals flat [std]);
and `prem_end_month()`, `expiry_age()` and ω, all from the original issue age.

The commission paid at issue needs no column, there being no clawback. No column is annual,
so an anniversary at the valuation date reaches only the clock's reads. A scratch prototype
with these nine columns reproduced S from every restated month. Its 174 rows match to 3e-12,
each difference traced to pandas' default parser on the opening columns: re-read round-trip,
the 78 rows of points 4, 6, 7 and 8 match bit for bit. Its 138 variant rows match bit for bit.

*E — rebase* (R1a): 31 sites in 29 cells.
- **The frame:** `proj_len()`; `pols_if`'s `t < 0 or t >= proj_len()`; the `proj_len() − 1`
  tests in `pols_if_at(t, "AFT_DECR")` and `pols_maturity`; and `prem_end_month()`'s
  `min(m, proj_len())`, which becomes the cover from issue.
- **The clock:** `t // 12` in `age(t)` and `policy_year(t)`.
- **Seven bases:** `t == 0` in `pols_if`, and `t <= 0` in `lapse_cum`, the two `agg_days`
  ledgers, `adv_paid`, `lump_count` and `waived`.
- **The premium end:** `t >= prem_end_month()` in `premiums`, `cv_pp` and `waiver_inc_mth`.
- **Charges:** acquisition and initial commission on `t == 0`; renewal commission on `t >= 12`;
  and inflation's `t // 12`, which stays on `t` (D7).
- **Ranges:** `range(proj_len())` in seven checks and three reports.

No cell looks back past `t − 1`, and five residuals read `t + 1`. Before issue, `lapse_rate`
raises `KeyError` at policy year 0 or below, and so do its readers. At issue age 20,
`mort_rate_at_age` and `inc_band` raise too. Age-banded cells silently read a younger age, and
two residuals are non-zero. Each is guarded by `is_active(t)`, including the reports' rate
columns.

*E — inputs, counts and caps.* Only expense inflation runs on the valuation clock: there is no
interest, FX, index, trend or improvement. Attained age drives mortality, incidence (15 受療率
bands with sex factors, and no select period), the stay band and the waiver incidence; policy
year drives lapse (21 rows). Counts keep S's `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` (mortality,
then lapse, then termination) and add `BEF_NB`. Acquisition and initial commission go on
`pols_new_biz(t)`, and renewal commission on `duration_mth(t) >= 12`.

There is one cap, `min(1.0, mort_be_factor × q)`, written bound first. It binds on every 終身
point in the first month of the terminal age (1.25 × 1.0; month 912 on point 1), and the last
11 rows then hold no policy; SEC writes `min(q, 1.0)`. Three rates are uncapped: lapse,
which `Data` refuses outside [0, 1]; incidence, a frequency, which keeps a ledger within `LA`
only while `i × s ≤ 1` (at most 0.065 a month); and the waiver incidence,
`waiver_inc_mult × q / 12`, at most 1 while the multiplier is at most 12.

Bound first, losing a NaN: the `max(0.0, LA − A)` of `room_*`, `sel_lapse_factor`, and the
`max(0.0, cap − V)` of `adv_pay_pp` and `lump_claims_pp`. The floors' `max(F, ·)` are bound
first too, but they read constants. Value first: `d_pay_dis`, `d_pay_acc`, the top-up,
`lump_claims_pp`'s outer `min`, and `min(g, L1)`.
`Data` or `proj_len()` refuses a blank, text or infinite value in every input these read, and
every share off its domain: `s_dis + s_acc`, `share_3dis`, and the stay probabilities, which
must sum to 1.

*Splice months:* 1; 11 to 13; 34 to 37, where the lapse ratio crosses `w_ref` 0.2 (at 35, 36
or 37 by point, λ on); 59 to 61, lapse year 6; 119 to 121 and 239 to 241, for the 定期 renewals
(not repriced), lapse year 21, and point 4's premium end at 240, where premiums stop, `cv_pp`
starts and the waiver closes; the stay band edges at ages 35 and 65 (180 and 540 on point 9)
and the 受療率 bands every five years; 911 to 913, the cap on point 1; and the last two months,
with 479 for point 6's maturity.

The column variants are `limit_agg` 5 or 30, where the room binds (at 30, point 1's 疾病 limb
from month 189 and its 災害 limb from 436), the waiver on points 4 (65歳払済) and 6 (定期), and
the floor at issue ages 20 to 34. The Reference variants, each a `derived_refs` row, are
`share_3dis = 1` (giving `d_pay = 0`), `adv_cap` 151,000 (binding from about month 200) and
`lump_max_count` 2 (binding from month 182 on point 3). `derived_refs` cannot set `LA`, a
column, yet C2 freezes every ledger's binding path without a harness precision: a
`derived_refs` row may set several References, and is read at a month where its path binds at
the shipped References (§4, *Settled by Medical's E step*; this note said otherwise until M9's
review, finding 4, and *Record — M9* lists the rows). No S input reaches `term_rate = 1`; only
an opening state does.

*C:*
- **Arrays:** mortality as `[sex, age]` over ages 0 to 118, NaN-padded, with ω an int vector
  (S reads `index.max()` on each call); lapse as `[policy_year]`, its last year an int cell;
  S's `inc_rate_base` per `[sex, age]`, built element by element; the stay table as
  `[band, j]`, 4 × 5; and an `[age]` band index for each, replacing
  `max(b for b in idx if b <= a)`.
- **Decodes:** `chassis` to `is_teiki`, `prem_period` to `is_short_pay`, `sex` to a code, and the
  six bool flags to int64. A blank is refused, where S reads it as True. `prem_mode`,
  `policy_id` and `issue_date` stay labels.
- **Codes:** timings `BEF_NB` 0 to `AFT_DECR` 3; kinds `HOSP` 0, `SURGERY` 1, `ADVANCED` 2,
  `LUMP` 3, `LAPSE` 4, and `ALL` 5.
- **Totals:** up to four kinds are non-zero together (1,898 of 7,224 months), and a
  left-to-right total differs from `sum` in 1,744 months, so the total is a Neumaier loop. So
  are the four five-term stay sums, which match left to right on all 28,896 committed values
  but not on the 15–34 band with the floor (10.479999999999999 against 10.48).
- **Tuples:** `los_days` and `los_probs` return tuples, which T1 exempts. There is no `round`,
  no `math` and no float parameter, and the only keyword call is `kind=None`.
- **Caches:** `t` up to 1,188 + 120 + 2 = 1,310 (終身 from 20 to 118, with the ledgers read at
  `proj_len()`); `mort_rate_at_age` up to 120; an inner width of 6.
- **Bounds:** S enforces only `L1 > 0`, its text codes, a 定期 issue age of at most 70, and a
  65歳払済 issue age below 65. It projects an issue age outside 20 to 80 (90, say), `L1`
  outside {60, 120}, `LA` outside {1,000, 1,095}, a daily amount off the menu, and ω from a
  longer table, which outruns the caches. `proj_len()` refuses each through a lower-case
  Reference.
- **Never reached:** `prem_mode`; `d_raw` and `expiry_age` on one point each.

*S's own defects met:* `Data` validates nothing. Each of the following projects with all seven
checks passing: a blank `limit_agg`, which pays no hospital benefit (net 224,582 against
48,982); `LA` 0, which ends the policy in month 0; a blank flag, read as True; a blank
mortality rate, read as certain death; stay probabilities summing to 0.95; `s_dis + s_acc`
off 1; `share_3dis` 1.5; a NaN `sel_lapse_ref` or `lump_max_count`, which turns its feature
off; and issue age 90, `L1` 90 or a negative daily amount. Beyond those, the cap is written
bound first, `term_rate` cannot bind in exact arithmetic, every 終身 frame ends in 11 empty
rows, and nothing checks that a band's probabilities sum to 1.

*Names:* none. A case-insensitive search of every column of the five CSVs (265 lines) found none
of 89 terms: the publishers, brands, products, riders, and document file names and codes that
`sources.md` cites, in Japanese and in Latin script.

*S tests:* `test_inputs_live_beside_the_model` asserts the exact set of five CSVs, so
`model_point_table_sec.csv` fails it; five other jplib modules pin their sets the same way.
`_sandbox` and the round trip copy every CSV, which does no harm. At HEAD, three convention tests
assume S alone: that the model's own `Data` reads every CSV, the `_S` suffix, and `point_id`.
The uncommitted J5 port lifts all three. `INPUT_FILES` needs an SEC entry.

#### Measurements

All on the shared 4-CPU machine.

**The S sweep, as shipped.**
- One read takes 0.29 s.
- All nine points through `result_cf`, `result_pols`, `result_days` and the seven checks take
  8.45 s and cache 478,722 values.
- Frames: 924, 1,068, 744, 864, 948, 480, 564, 468 and 1,164. Each starts at `t = 0`, none
  has a NaN, and all seven checks are True on every point.
- End states: point 1's `agg_days_dis` 541.36, `agg_days_acc` 47.07 and `adv_paid` 4,620 (5.00
  a month); lump counts 24.91 on point 3 and 23.02 on point 7; point 7's waived share 0.945;
  `term_rate` 0 everywhere.

**S's only restatement.** Remaining net cash flow per policy in force, S against restated:

| Point | Month | S | Restated |
|---|---|---|---|
| 1 | 12 | 99,921 | 40,714 |
| 1 | 60 | 56,601 | 3,705 |
| 1 | 120 | −9,611 | −46,224 |
| 7 | 60 | 105,257 | −240,939 |

Restated, `pols_if` after 12 months is 2.15 % low at month 12 and 4.71 % low from month 60;
after 60 months, 4.71 % and 10.09 % low. Point 6 at month 60 gets a frame of 480 months against
S's 420.

**The prototype's splice.** Every report column, 24 state cells and seven residuals:

| Set | Rows | Values | Largest difference |
|---|---|---|---|
| λ 0.3, age offset 0.5, inflation 0 | 174 | 6,425,130 | 3.0e-12 (`net_cf`), all from the parser; 522 s |
| the same, read round-trip (points 4, 6, 7, 8) | 78 | 2,010,560 | 0 |
| `LA` 5 | 20 | 880,718 | 0 |
| `LA` 30 and 60, lump cap 2, `adv_cap` 1,000 | 39 | 1,518,412 | 0 |
| waiver on points 4 and 6 | 40 | 1,208,044 | 0 |
| shipped References, inflation 0 | 39 | 1,729,960 | 0 |

**Binding months.** The lapse ratio crosses 0.2 at month 35, 36 or 37. The mortality cap binds
at `12(ω − x)`: months 912, 1,056, 732, 852, 936, 552, 456 and 1,152 on the eight 終身 points,
and never on point 6.

**Cold depths** (modelx's stack trace, each call on a model just read, `T = proj_len() − 1`):

| Head | Depth |
|---|---|
| `net_cf(T)` | `3T + 7` on the 終身 points (`3T + 6` on the 65歳払済 point 4, `3T + 9` on 定期): 2,776 on point 1; 3,568 at the longest cover (終身, female, from 20, 1,188 months); 2,166 on 定期 from 20 (720 months) |
| `pols_if` | `3T + 4` (`3T + 6` on 定期) |
| the two ledgers | `T + 9` (`T + 11` on 定期) |
| `lapse_cum` | `T + 9` |
| `waived` and `adv_paid` | `T + 2` (`waived` `T + 4` with the waiver) |
| `lump_count` | `T + 2`, or `T + 13` with the rider |
| `check_agg_days_resid` | `T + 11` (`T + 13` on 定期) |

The count is the only chain of more than one cell a month. There is no backward or far-ahead
read. D5's one-cell count should bring SEC near 1,200 levels at the longest cover, inside
IUL's 1,469, which the 1 MiB stack test passed.

**Other probes.**
- Before issue, at policy months −1 and −13 on points 9, 1, 4, 6 and 8: 7 to 17 cells raise,
  and 19 to 27 return non-zero values.
- Claims kinds non-zero per committed month: four in 1,898, three in 4,758, two in 480, none
  in 88.

#### Record — M9, done 2026-12-01

Built in three commits on `jp-sec/third`, as J2 and §7 ask: `Medical_JP_S` copied with only
`_name` changed (`bd28c24`), the enhancement (`92f79ea`), and the Phase 1 fingerprint frozen
alone (`9eaf182`). They were made at `c2ac08d` as `5825655`, `e9907c1` and `0e5aa2d`, and
rebased onto `claude/sharp-galileo-4xqc1l` at `46fc575`, M15's fingerprint. The rebase met
M15's entries in three shared files, the harness's product specs, the four conventions
entries and the `sec_jp` job's modules, and kept both sides, M15's first, in the registry's
product order. One agent built it, injecting 54 faults, all caught (*Faults*). The three
were pushed as they were. A second agent reviewed them, and two commits rework them on
`46b836c`, WholeLife's E step: the rework (`de7814d`) and the fingerprint refrozen alone
(`79a9a39`), after the committed table changed (*Review and rework*), pushed as they
were.

| Step | Commits |
|---|---|
| The copy | `bd28c24` |
| The enhancement | `92f79ea` |
| The fingerprint | `9eaf182` |
| Review and rework | `de7814d`, `79a9a39`, on `46b836c` |

**What exists now.**
- *`Medical_JP_SEC` at stage E.*
  - `Projection` keeps all 100 of `Medical_JP_S`'s cells: 14 unchanged, 31 with a new
    docstring only, and 55 rewritten, three residuals' `max`es among them since the rework
    (34 and 52 at `9eaf182`). It drops none.
  - It adds 17 cells:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `is_active` and `end_mth`, S's frame from issue, and `pols_new_biz`;
    - the opening state's nine accessors, `lapse_cum_init` to `waived_init`;
    - `cohort_frac(t)`, the issued cohort's share in force, a chain of its own, opened from
      its column and holding no count, as §4 settled from Term's E step.
  - Five lower-case int References hold the contract's bounds, read by `proj_len()`'s
    refusals alone: `issue_age_min` 20, `issue_age_max` 80, `omega_age_max` 118, and
    `limit_agg_short` 1000 and `limit_agg_long` 1095, the aggregate limit's menu
    (*Departures*), each of the two refused by name unless it is a whole number of days, 1
    or more, before the menu is compared (`de7814d`). `limb_split_tol`, 1e-12, holds the
    limbs' shares to a sum of 1. The three References the projection computes with,
    `prem_period_end_age`, `teiki_expiry_age` and `teiki_renewal_term`, ship as the floats
    65.0, 80.0 and 10.0, where S's are ints, and `proj_len()` refuses each where it is read
    when it is not a whole number of years (M2's classification); `teiki_expiry_age` above
    `omega_age_max + 1` too, so that no frame on either chassis runs past that age, 1,188
    months from issue at the most (`de7814d`).
  - `proj_len()` refuses `adv_freq` outside 0 to 12 on a 先進医療 point, and a loading under
    which the incidence table's largest rate, loaded at a lapse ratio of 1, a twelfth of it,
    times the larger limb's share passes 1: at the shipped tables `sel_lapse_lambda` above
    24.021160741192464 (`de7814d`).
  - `Data` keeps S's six cells and adds six, `mort_age_first`, `mort_age_last`,
    `lapse_last_year`, `inc_age_first` and `los_age_first`, which check their tables before
    a projection cell reads them, and `inc_rate_max`, the incidence table's largest rate,
    the loading's bound (`de7814d`). It reads `model_point_table_sec.csv`, and holds
    `future_horizon_mth`, 120, and `los_prob_tol`, 1e-12. `model_point_table` checks 13
    rules, each naming the points at fault; the four table checkers name the lines.
- *The opening state* (D6), nine scalar columns, each documented in `model-sec.md`: S's
  state entering month `d`, before any month-`d` event. There is no companion: S resolves a
  hospitalization in full in the month it starts, so no stay straddles the valuation date.
  - `lapse_cum_init`, S's `lapse_cum(d)`, and `cohort_frac_init`, S's `pols_if(d)` on its
    one policy issued: the selective-lapse loading on incidence reads the original cohort's
    lapses, which `lapse_cum(t)` adds on `cohort_frac`, `l(1 − q) w`, as `Term_UK_SEC`
    carries its lapse ratio.
  - `agg_days_dis_init` and `agg_days_acc_init`, the two limbs' 通算 ledgers per surviving
    policy, 0 to the point's `limit_agg`.
  - `adv_paid_init` with `adv_exhausted_init`, and `lump_count_init` with
    `lump_exhausted_init`: each rider's ledger with a flag beside it, `CI_UK_SEC`'s template
    for a value standing for an event (*Departures*).
  - `waived_init`, S's `waived(d)`.
- *`model_point_table_sec.csv`*, 22 rows generated from Medical's `SecSpec` (21 at
  `9eaf182`).
  - S's nine points are twins, every one new business.
  - Seven rows are derived at the shipped References: the anchor cell at 60, its lapsed
    share 0.2852 past `sel_lapse_ref` and its ledgers 3.2596 and 0.2834 days; the 入院一時金
    point at 120, its count 1.3109; the waiver point at 60, 2.6% waived; the 65歳払済 point at
    240, its premium end at `t = 0`; the 定期 point at 479, its last covered month; the point
    issued at 20, at 180, its stay band moving at `t = 0`; and the anchor at 912, its
    mortality cap, 3.85e-8 policies.
  - Five are derived under References of their own (`derived_refs`, `source_refs`), each at
    a month where its path binds at the shipped References, which C2 projects (`de7814d`;
    finding 4): the 入院一時金 point at 590 under `s_dis` 0, `s_acc` 1 and `sel_lapse_lambda` 3,
    its 災害 ledger 1,093.79 days, the room binding in every month in force; the anchor at 133
    under `adv_freq` 12, ¥19,950,000 paid, its 先進医療 room binding in every month in force;
    the 入院一時金 point at 200 under `lump_max_count` 2, its count used up at 189 and flagged;
    the same at 600 under `sel_lapse_lambda` 3, its 疾病 ledger 1,086.66 days, the room
    binding in every month in force; and at 450 under both limbs at 0.5 and
    `sel_lapse_lambda` 20, both ledgers 1,094.89 days and both rooms binding, its count used
    up and flagged. At `9eaf182` rows 18 and 19 were the 65歳払済 point at 60 under
    `share_3dis` 1 and the anchor at 240 under `adv_cap` 151,000, neither binding at the
    shipped References.
  - One row is future: the waiver point issued at `t = 13`.
  - The names search finds none (*Departures*).
- *`tests/test_medical_jp_sec.py`*, 54 tests in the settled forms (50 at `9eaf182`): T2 on a
  core of 23 splices and 5 futures and a full grid of 220 and 25 (`sec_full`), with five
  variants, the aggregate limit at 30 and 5 days among them; T3; the rules test; the clock
  and recursion record; the cold-depth bound and the chain-refusal test, on one set of cold
  calls; T4, the roll-forward, `result_pols` against S's, the count scaled by 2.5 with every
  switch on and a million policies; T5, table-driven (84 malformed rows, 28 points the
  contract does not issue, 5 ledgers at a cap, 98 Reference edges, 41 unreadable table
  lines) with the probability tolerance, the reads below a table, float keys, every state
  and the edges; T6; the two clocks; the committed rows against S; six K14 tests worked by
  hand; inflation, acquisition and renewal commission; the premium end and the 定期 cover; the
  mortality cap and NaN; the outside-cover guards; the block, the extract and the runner;
  the docstring and RST tests; the tables read in place; the core-reach test; C4's also; and
  C2's fingerprint. Since the rework, also the loading's bound one float past its edge, a
  frame on each chassis at the contract's longest cover, and CI_UK_SEC's two NaN-residual
  tests over the seven checks. By default 307 pass and 260 skip, and on the full grid 567
  pass (272 and 274, and 546, at `9eaf182`).
- *The rest:*
  - `run_sec.py`, Term's E runner for one point or `--block`, ASCII alone; for a point in
    force it prints the ledgers it opens with. At E, `--cython` stops with
    `build_sec_cy.py`'s message that the model has no `sample_sec.py`.
  - `model-sec.md`, *In-Force Implementation Notes*, Term's sections.
  - The registry entry, directly after `Medical_JP_S`, stage `"E"`, with its `INPUT_FILES`.
  - The generated pages: `model-sec.md`'s stub, the model's three autodoc pages and the
    product's index.
  - jplib's `index.md`: Medical's row names `Medical_JP_S`, `Medical_JP_SEC`.
  - The four conventions entries stay empty, each comment now saying why Medical needs none:
    no `EXTRA_POINT_ASSERTIONS` (S has none); not in `CLOSING_POLS_IF` (BEF_DECR); no
    `TWIN_FLOORS` (its sums are S's own expressions, so its twins are S's floats in every
    cell on every Python); no `TWIN_FRAME_ENDS` (its frame ends at `end_mth()`).
  - The `sec_jp` job's modules, `[term_life, income_guarantee, medical]`.

**Departures and precisions.**
- *The aggregate limit's menu is held through two References.* The contract writes 1,000 or
  1,095 days. `Data` holds the per-hospitalization limit and the daily amount to their menus
  as it holds a code, but T2 needs the aggregate limit at 30 and 5 days, where the rooms
  bind, so `proj_len()` holds it instead, through `limit_agg_short` and `limit_agg_long`.
  The splice reads its two binding variants on a second SEC model of the same table, with
  the References at 5 and 30 (`BOUND_REFS`). T5 refuses 1,050 and 1,095.5 days, and each
  bound moved past a twin. *Decided:* it stands; each menu Reference not a whole number of
  days, 1 or more, is refused by name before the menu is compared (finding 3).
- *C2 freezes every binding path, at the shipped References.* At them no ledger binds on
  rows 10 to 17, so a ledger lost at the valuation date would move no cash flow there. The
  fingerprint projects the committed rows at the shipped References, so a `derived_refs` row
  freezes a path only where its state binds it there (finding 4). Five rows do, each read at
  a month where its path binds, several References at once where one does not suffice: the
  災害 room (limbs 0 and 1, loading 3), the 先進医療 room (`adv_freq` 12), the count used up and
  flagged (count limit 2), the 疾病 room (loading 3) and both rooms (limbs 0.5, loading 20),
  each binding in every month in force. No harness precision was needed. As built, rows 18
  and 19, read under `share_3dis` 1 and `adv_cap` 151,000, held paths the shipped References
  undo, and the record said the 災害 and both-limb paths could not be frozen; both were wrong.
- *Both ledgers at the limit end cover at the close of month 0.* An expected ledger reaches
  its limit only in a month whose incidence times its limb's share is 1, the most
  `proj_len()` allows, so no S run on the shipped tables reaches S's termination; an opening
  state can. `Data` accepts both ledgers at `limit_agg`, and the model reads it as S's
  timing does: `term_rate(0)` is 1, month 0's premium and surgery are paid and no hospital
  day, and month 0's survivors terminate at its close. On a 特則 point the exempt days are
  still paid. One limb at the limit ends nothing, the other at 0.28 days or one float short
  of it. *Decided:* it stands, as S's timing; `model-sec.md` says that [S9], read strictly,
  would end cover a month earlier, and why the model keeps S's month.
- *The flags beside the riders' ledgers.* Read off its ledger alone, a rider exhausted
  before the valuation date would reopen under a cap or a count limit raised at it, S's room
  `max(0, cap − V)` reading room again. S sets the 先進医療 flag only where a month's frequency
  is 1, `adv_freq` at the 12 `proj_len()` allows, its ledger then reaching the cap exactly;
  its 入院一時金 count reaches its limit exactly, and rows 20 and 22 carry the flag. `proj_len()`
  refuses a ledger past its cap, flagged or not; `Data` holds each flag to 0 or 1, and to 0
  without the rider and on a point not yet in force.
- *A share waived needs no 特則.* `waived_init` is accepted on any point in force: the base
  contract's disability waiver can waive a premium, though S gives it no incidence.
- *The int References, classed* (M2): the three the projection computes with ship as floats
  and are refused when not whole; the five bounds and `future_horizon_mth` stay ints, read
  only by refusals, each refusal printing a bound written as a float as an int. The menu's
  two are refused by name unless whole, 1 or more, before the menu prints them (finding 3);
  `teiki_expiry_age` is held to `omega_age_max + 1`, not the contract's 80, so that it stays
  a parameter the projection computes with, which a sensitivity can move within the
  mortality basis, under the one bound that sizes every frame (finding 2).
- *`los_days(band)` and `los_probs(band)` stay S's at E.* They read the stay table at a band
  an input keys, at every call; R3 adds no per-`t` pandas lookup at E, and these are S's.
  The C step makes them arrays (§6.6's C list).
- *Each `max` S writes bound first is written value first,* in the projection's cells (the
  loading's and each room's) and, since the rework, in the checks' residuals too, so that a
  NaN reaches the check it would fail (finding 5). The two forms agree in value: a cap of
  −0.0, which the domain admits, gives `adv_pay_pp` −0.0 where S gives 0.0. Each `min`'s
  bound that is not a literal is held finite by `proj_len()`: the top-up's cap, `adv_cap`,
  `lump_max_count`, and every input of the rooms. The NaN test sends a NaN to eight bounds.
- *No ledger outruns its cap at an accepted Reference* (finding 1). `adv_freq` is held to 0
  to 12, a month's frequency at most 1; the loading to where the table's largest rate,
  loaded at a lapse ratio of 1, times the larger limb's share is at most 1 a month, which
  the References and the table state alone (`Data.inc_rate_max`), the actual lapse ratio
  below 1 leaving a margin. At 24 a year the anchor's 先進医療 ledger had reached ¥20,100,000,
  and at a loading of 50 row 21's 疾病 ledger 1,097.17 days, each check failing; both are
  refused now, by name.
- *Rates are read in cover alone, by the reports and checks too.* T3's assertion that no
  rate is evaluated before issue found `result_pols()`'s lapse and incidence columns,
  `result_days()`'s days per hospitalization, `check_agg_days_resid` and
  `check_day_limits_resid` evaluating guarded rates before issue, each returning 0, so that
  no number showed it. Each is 0 outside cover now, as Term's `result_pols()` columns are.
- *T4 keeps the shipped caps.* It sets the splice's two switches, the loading and the age
  offset, and no cap: the committed rows read under References of their own hold every room
  binding at the shipped caps, and a cap lowered would refuse their ledgers, as row 21's
  39.70 payments under the splice's count limit of 2, or row 19's ¥19,950,000 under its
  ¥151,000. As built, T4 set a count limit of 40 and the splice's lowered 先進医療 cap. Its
  table holds one row more, the 定期 point in its last month with both ledgers at the limit,
  so that `pols_term` is nonzero on some point; no S run reaches the termination.
- *The K14 loading test compares the loading, not the ledgers.* Under a loading of 0.3, the
  committed anchor cell at 60 is S's from month 60 in its lapsed share, loading, incidence
  and hospital claim, month by month; S's ledgers under the loading ran loaded from month
  35, and the row's were read at the shipped References. T2 compares a row restated under
  the loading in every cell.
- *J6: the default run is thinned beyond T2's core.* Measured whole, it took about ten
  minutes. Now:
  - T2's core is 23 splices and T3's 5, each case the core-reach test needs;
  - the tests that project committed rows one at a time run a core by default and the rest
    on the full grid (`GRIDS`): T4, the million policies, C4's also, four of the committed
    rows read under References of their own, and the runner's points 6 and 17;
  - the Reference edges run each Reference at its range's edge, at NaN and, since the
    rework, at infinity (finding 9), and an accepted edge on each twin, by default, 61 of
    98;
  - the float-key and extract tests project a row of each kind; the every-state test
    restates past policy year 21 at every fifth anniversary (every month on the full grid);
  - the cold-depth and chain-refusal tests share one set of cold calls, one model a row and
    an ItemSpace made afresh for each call;
  - the swept fixtures are frozen out of the collector, uslib's `_freeze` and `_collector`.

  *Decided:* it stands, the default run to stay within five minutes after the review's new
  cases, as it does (*Review and rework*).
- *The symbol map is read on the page.* docutils pads each wide character to two columns
  before it slices a table's row, and the map's first column holds 特則 and 疾病; the docstring
  test pads them too (`_padded`).
- *Names.* A script of the builder's searches `model_point_table_sec.csv`,
  case-insensitively after NFKC, for 182 terms: the publishers, products, hosts, file stems
  and booklet codes `medical/sources.md` cites, and the companies' short names and brands in
  kana, kanji and Latin written by hand. It finds none, and the file is ASCII. The product's
  other five CSVs are unchanged.

**Measured.** At `9eaf182`, before the review, on the shared 4-CPU Linux machine, Python
3.13, beside the other streams' runs; the rework's gate is under *Review and rework*:
- the default module, 272 passed and 274 skipped, takes 4 min 5 s (245 s wall), its peak
  3.47 GiB, the load 2.5 to 2.9 beside another stream's run: within J6's five minutes, so it
  needed no second run. On the enhancement, before the fingerprint, 271 passed, the
  fingerprint failing, in 250 s at the same load. Measured whole before the thinning
  (*Departures*), it took about ten minutes;
- the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 546 passed, takes 12 min
  49 s (769 s wall), its peak 3.79 GiB, the load about 3;
- jplib's suite without the SEC modules and the `cython` tests, 1,292 passed, 12 skipped and
  4 deselected, takes 8 min 55 s, its peak 2.43 GiB, the load about 3, and `doccheck.py`,
  561 pages and 0 warnings, 4 min 1 s, its peak 1.51 GiB;
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` are clean for
  `Term_JP_SEC`, `IncomeTerm_JP_SEC` and `Medical_JP_SEC`; `check_sec_harness.py` finds the
  two harnesses agreeing, 149 statements compared; and `gen_scaffolding.py --dry-run` writes
  0 files. Each of these ran on the rebased tree, `9eaf182`;
- the generator makes the table in 9.1 s, and the fingerprint is frozen in 20 s.

Cold, at the longest cover of each chassis, issued at 20, now and 120 months on, every
rider, 特則 and switch on: a cold `net_cf` runs 12 cells beyond its chain, 1,199 deep at 1,188
months; the count's chain, the cohort's share, the lapsed share and each day ledger 7; the
入院一時金 count 11; the waived share 4; the 先進医療 ledger 3. All are inside Term's 16.
`Medical_JP_S`'s cold `net_cf` runs 3,568 deep there, three cells a month.

The twins equal S's in value in every cell, at rtol 0 and atol 0, each float to the bit:
`prem_end_month` and `expiry_age` return floats where S returns ints (finding 10). Under the
splice's References, the 先進医療 room binds from S month 201 (200 to 202 on the anchor), the
入院一時金 count binds at 182 on point 3 and 125 on point 7, used up the month after, the lapsed
share crosses 0.2 at months 35 to 37 by point, and the mortality cap binds in the first
month of each 終身 point's terminal age, 912 on the anchor.

**Faults.** Each fault was injected into a scratch copy of its own, and each run held to the
test meant to catch it.
- The builder: 54, all caught, each by the test meant for it:
  - the clocks and counts (8): the policy clock without its opening months; `BEF_NB` based
    at `t == 0`, which only T3's rates-before-issue assertion sees; the count's chain
    through `AFT_DECR`, five cells a month, which only the cold-depth test sees;
    `pols_if_init` the count on new business; new business at `t == 0`; the roll-forward
    residual reading `pols_if(t + 1)`, and its tolerance unscaled, both at a million
    policies; the cohort's share as the count over `policy_count()`, which T4 sees in the
    per-policy columns' last bits;
  - the opening state (9): the cohort's share based at 1, the lapsed share at 0 and in S's
    form over the count, each ledger based at 0, the waived share at 0, and each rider's
    flag ignored, each caught by its K14 test or by T2;
  - the contract's events (7): one limb at its limit ending cover, which the edges test now
    asserts it does not; the premium end, the surrender value and the waiver's close at `t`;
    renewal commission from `t = 12`; acquisition on the count at `t = 0`; inflation from
    issue;
  - NaN (5): the mortality cap, the loading's `max`, a room's `max`, the paid days' `min`
    and the reimbursement's `min`, each with its bound swapped;
  - outside cover (3): the lapse table read before issue, a band read before issue, a
    surrender value past cover;
  - the frame's refusals (7): an issue age of 81, the aggregate limit's menu, a point past
    cover, a ledger past its cap, the limbs' sum at ten times the tolerance, the waiver
    multiple at 13, a NaN `adv_cap`;
  - the chain (1): a formatted refusal in a ledger's recursion;
  - `Data` (7): a flag, a state on new business, a rider's ledger without the rider, a limit
    off the menu, the horizon a month late, a stay band off 1 by ten times the tolerance, an
    age repeated, each let through;
  - the generator (2): the waived share read a month early, the 入院一時金 flag never set, each
    caught by T6;
  - the runner (3): a non-ASCII character, the issue age for the attained age, the block's
    yearly count summed;
  - the docstrings (2): the symbol map without `cohort_frac`, and a table row run into a
    column's gap.

**Carried into the C step and after.**
- *M10, §6.6's C list.*
  - The model's data: arrays for the mortality table by sex and age, the lapse table by
    year, the incidence table by band, and the stay table as `[band, j]` for `los_days` and
    `los_probs`, T1 exempting the two; the model point table's columns.
  - Decodes for the chassis, the sex, the premium period and mode, the six flags and the two
    exhausted flags.
  - Codes `BEF_NB` to `AFT_DECR`, and `HOSP` to `LAPSE` with an explicit claims total; a T1
    `arg_map` for S's `claims(t, None)`; `param: "idx"`, with `point_id()` in the refusals.
  - Loops in place of S's `sum()` in `d_raw`, `d_pay_capped`, `d_ben_capped`, `d_ben_raw`
    and the claims total, written as `sum()` adds floats from Python 3.12, so that the twins
    stay S's floats, and the 3.11 floors Term's M2 took where they part.
  - The spec's sizes: `t` to 1,308, the frame of the youngest female 終身 point issued at the
    horizon, and the month after it, which the count's look-ahead reads; every frame on
    either chassis now ends by age `omega_age_max + 1` (finding 2), so no other point needs
    more. The bands and the stays.
  - C4 on the splice's 5- and 30-day bound variants too, with the bound model's int
    References set before the compiled ItemSpace is made, beside the committed rows, which
    C2 holds at the shipped References (the orchestrator's decision on finding 4).
  - *Memory.* The E module peaks at 3.45 GiB by default and 3.79 GiB on the full grid, 1.7
    times Term's, mostly its module-scoped swept models (the splice's S of 14 points to
    1,164 months, and the committed SEC and S). Measure the compiled shard before settling
    `C4_CHUNK`, and release the splice's S points as each case is compared if the shard
    nears 7 GB.
  - `sample_sec.py`, `spec_sec.py`, the compile tests, the `cython_jp` shard and C6.
- *The template, for Cancer (M11) and LTC (M13).*
  - Each ledger a policy carries into the valuation date, per surviving policy, with a flag
    beside each value standing for an event: Cancer's 上皮内 allowance and its 先進医療 ledger,
    LTC's care ledgers. Neither product has day limits.
  - A `derived_refs` row may set several References, and must bind its path at the shipped
    References, where C2 projects the committed rows, for the fingerprint to freeze it: one
    such row for each path a ledger decides.
  - The NaN-residual tests, CI_UK_SEC's two, over every check; every `max` in a residual
    written value first, so that a NaN reaches it.
  - Each threshold tested at equality and one float past it, `math.nextafter`: `Data`'s
    ranges, the riders' caps, flagged or not, the Reference domains, infinity among the
    default run's cases; where pandas' default parser cannot read a float back, the first it
    can, and say so.
  - A frame bounded on every chassis, by the bound the caches are sized from.
  - The every-state test run on each set of inputs on which the states differ (precised at
    M9).
  - A menu a binding variant must leave held by References in `proj_len()`, each refused by
    name unless whole, the variants read on a second model.
  - A computed value S lets leave its range refused in `proj_len()` by a bound stated on the
    References and the tables, as the loading's and the 先進医療 frequency's are.
  - Rates read in cover alone, by the reports and the checks as well as the cells.

**Review and rework.**
- *The review.* A second agent reviewed `46fc575..9eaf182` against the briefs, the plan (§0,
  §2, §4, §5, §6.6, §7's M9 row and every *Carried* list), uklib's CI, IP and Term, and
  uslib's R1, R1a, R2 and D3–D8, injecting 28 faults into copies of jplib.
  - It restated 19 rows of its own at months the builder did not commit, under three sets of
    References, from a plain-Python `Medical_JP_S`: 988,004 values against S, the worst
    7.2e-13 relative. It re-derived every committed row's state bit for bit, the future row
    and a K14 case of its own by hand, and confirmed the cells' counts, the shared files,
    the int References' readers, each `min` and `max`, the names search (139 terms of its
    own) and the gate's figures. No number was wrong.
  - Its eleven findings: three in what the model accepts or how it refuses, six gaps in what
    the tests hold, two in prose. 22 of its faults were caught by the default run, 1 by the
    full grid alone (R28, `adv_cap` at infinity), and 5 by neither: R01b, the 災害 limb
    exhausted 0.01 day short; R04, a day ledger accepted to 1e-6 past its limit; R30, the
    shares accepted to 1e-9 past 1; R09, a ledger past its cap refused only with the flag
    clear; R29, three checks written `not abs(r) > tol`.
  - Of the builder's four points it held the menu by References, S's timing of both limbs
    exhausted and the thinning, and not the C2 point as written.
- *The decisions* (the orchestrator's): fix each finding as the review states it; the menu
  held by two References stands, finding 3 fixing its message; C2's paths by finding 4, with
  M10's C4 still to run the bound variants; both ledgers at the limit ending cover at the
  close of month 0 stands, `model-sec.md` to say that [S9], read strictly, would end cover a
  month earlier; the thinning stands, the default run to stay within five minutes after the
  new cases. For M10: memory, and C4 on the bound variants (*Carried*).
- *How each finding was closed*, all in `de7814d`, the fingerprint refrozen in `79a9a39`.
  - *Finding 1.* `proj_len()` refuses `adv_freq` outside 0 to 12 on a 先進医療 point, as
    `waiver_inc_mult` is refused, so that a month's frequency is at most 1 and the
    reimbursements never pass the room; and a loading under which `Data.inc_rate_max()`, a
    new cell, the table's largest rate as `inc_rate_base` computes it (the 90+ band's male
    0.645 a year), loaded at a lapse ratio of 1, `1 + λ (1 − w_ref)`, a twelfth of it, times
    the larger limb's share passes 1, naming the point, the loading and the peak. The bound
    is stated on the References and the table alone. The largest loading admitted at the
    shipped tables, 24.021160741192464, whose bound is exactly 1, is found by the new test
    one float at a time: accepted on every point, row 21's ledger check closing; the float
    above refused on every point; 50 refused on row 21. The Reference edges hold `adv_freq`
    at 0 and 12 and one float outside each, NaN and infinity. `adv_exhausted_init`'s,
    `term_rate`'s and `agg_days_dis`'s docstrings, the generator's flag, `model-sec.md` and
    the module say where an expected ledger reaches its cap: at a month's rate of 1 alone.
  - *Finding 2.* `proj_len()` refuses a `teiki_expiry_age` above `omega_age_max + 1`, by
    name, before `end_mth()` counts the years, so that no frame on either chassis runs past
    that age: at most 1,188 months from issue at 20, the contract's longest cover, from
    which M10 sizes `t`. `omega_age_max + 1` and not the contract's 80, so that the
    Reference stays a parameter a sensitivity can move within the mortality basis, under the
    one bound that sizes every frame. `NOT_ISSUED` refuses 120 and 10**6; the new frame test
    projects a 定期 point issued at 20, renewing yearly to 119, at 1,188 months, the female 終身
    point's frame. `proj_len()`'s docstring, the Projection docstring's bounds and
    `model-sec.md` make the frame claim on both chassis.
  - *Finding 3.* `limit_agg_short` and `limit_agg_long` are each refused by name unless a
    whole number of days, 1 or more, before the menu is compared: `NOT_ISSUED` refuses NaN,
    infinity, 1,094.5 and 0, each in the menu's own words.
  - *Finding 4.* Rows 18 and 19 are replaced and row 22 added, each binding its path at the
    shipped References in every month in force: the 災害 room (S point 3 at 590 under limbs 0
    and 1 and a loading of 3), the 先進医療 room (the anchor at 133 under `adv_freq` 12,
    ¥19,950,000 paid), and both rooms (S point 3 at 450 under limbs at 0.5 and a loading of
    20, its count used up and flagged), beside rows 20 and 21. A probe of the builder's
    projected each at the shipped References and counted its binding months: 143 of 143 in
    force, 780 of 780, and 283 of 283 for each room, every check true. The spec's comment,
    `model-sec.md`'s table and the record say so; T4 keeps the shipped caps, at which the
    new rows bind and a lowered cap would refuse them. The table changed, so the fingerprint
    is refrozen alone in `79a9a39`: points 1 to 17, 20 and 21 every float as before, points
    18 and 19 changed and point 22 added.
  - *Finding 5.* CI_UK_SEC's two tests over the seven checks: with `share_3dis` NaN, the
    65歳払済 twin's ledger, day-limit and cash-flow residuals are NaN and every check is
    refused by name; with each residual's formula replaced by NaN on a model read for the
    test, every check is False on every committed point. Every `max` of the residuals is
    written value first, `check_day_limits_resid`'s four among them, so that a NaN reaches
    the check.
  - *Finding 6.* The edges test holds one limb at its limit and the other at
    `math.nextafter(LA, 0)`, each way round, on the waiver point at 60 and the point issued
    at 20, at 180: `term_rate` 0, the policies running on, the room a fraction of a picoday,
    every check closing.
  - *Finding 7.* `Data`'s ranges are held one float past each edge: the shares at the float
    above 1 and below 0, the ledgers at the float past the 1,095-day limit and below 0, the
    counts and the multiples at the float below 0, the exhausted flag at the float past 1.
    pandas' default parser reads 1000.0000000000001 as 1,000, so the 1,000-day case is two
    floats past, the first it reads back; each other float reads back exactly. The riders'
    caps are held at the float below the ledger, and at the ledger exactly each point
    projects, its room 0.
  - *Finding 8.* `LEDGER_CAPS` refuses row 20's count of 2, flagged, under a limit one float
    below it.
  - *Finding 9.* Infinity is in `DOMAIN_REFUSED_CORE` beside NaN: the default run's
    Reference edges are 61 of 98, 47 before.
  - *Finding 10.* "In the projection's cells and its checks"; "equal in value in every
    cell", here, in the conventions comment and in `model-sec.md`; a −0.0 cap "equal in
    value", with no refusal.
  - *Finding 11.* The *Carried* list above: each ledger named, and the five items added.
- *The rework's faults*, 20, each in a scratch copy, one at a time, each run held to the
  tests meant for it, on `79a9a39`; all 20 were caught, every one by the default run:
  - *The review's misses, re-injected* (6): R01b, by the edges test's 災害 limb one float
    short; R04, by the 疾病 ledger one float past its limit; R30, by the lapse ratio one float
    past 1; R09, by the flagged count past its cap; R29, by the NaN-residual test on
    `check_pols_roll_fwd`; R28, by `adv_cap` at infinity, now in the default run.
  - *The bounds* (8): `adv_freq` admitted to 24, by its edge; the loading's bound at 2, on
    the smaller limb and at half the lapse ratio, each by the loading test; the 定期 expiry
    admitted to `omega_age_max + 2`, by `NOT_ISSUED`, and held to `omega_age_max`, by the
    frame test; the long limit admitted when not whole, by its infinity case; the short
    limit's refusal dropped, by its NaN case.
  - *The checks and the edges* (3): the day limits' residual written bound first, S's form,
    by the first NaN-residual test; the 先進医療 check written `not abs(r) > tol`, by the
    second; a share accepted a hair below 0, by the lapse ratio one float below 0.
  - *C2's paths* (3): the 災害 limb capped by the 疾病 room, the 先進医療 room ignored, and the 疾病
    room read off the 災害 ledger, each by the refrozen fingerprint, through rows 18, 19 and
    21 and 22.
- *The gate on `79a9a39`*, on `claude/sharp-galileo-4xqc1l` at `46b836c`, the rebase a
  no-op:
  - the module by default: 307 passed and 260 skipped in 4 min 22 s (262.0 s wall), within
    J6's five minutes, peak 3.45 GiB, load 2.6 to 3.2 beside another stream's runs. Before
    the extract's and the committed rows' cores were trimmed, a run took 275.0 s at load 0.7
    to 1.8;
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 567 passed in 14
    min 31 s (870.8 s wall), peak 3.74 GiB, load 3.2 to 3.4;
  - jplib's suite without the SEC modules (`-m "not cython"`), since `jp_sec_support.py` and
    `test_model_conventions_jp.py` changed: 1,328 passed, 13 skipped and 4 deselected in 11
    min 5 s (664.9 s wall), peak 2.93 GiB, load 3.4 to 2.7, WholeLife's entries among them;
  - `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
    `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC` and `Medical_JP_SEC`: current, each reproducing
    its fingerprint; `check_sec_harness.py`: clean, 149 statements compared, 77 and 37 set
    aside;
  - `doccheck.py`: 565 pages, 0 warnings, in 3 min 53 s (233.2 s wall), peak 1.48 GiB, load
    2.7 to 2.4; the scaffolding's dry run: 0 files, after `Data.rst` gained `inc_rate_max`;
  - the names search over the changed CSV, `model_point_table_sec.csv`, every cell and
    header, NFKC and casefold, 182 terms: no name, and it is ASCII.

#### Record — M10, done 2026-12-01

Built in two commits on `jp-sec/third`, after the Phase 1 fingerprint, which M9's rework
refroze (`79a9a39`), as J2 and §7 ask: the C step and its docs with C6, built as `e7c845e`
and `b64ac65` on `70b7665` and landed, rebased onto `cbbacbe` without a conflict, as
`defd664` and `bb8ba48`. Two steps landed on `claude/sharp-galileo-4xqc1l` while it was
built: IncomeTerm's C step (M16, `ebb1739`), to which the branch was brought up before the
shared files were added to, their lists then held as unions in the registry's order; and
WholeLife's rework and M3's record (`8f84ff4`, `70b7665`), touching no file of Medical's or
a shared one. One agent built it, injecting 15 faults, 14 caught and the one missed no fault
on the committed terms (*Faults*). The review (M10's, 36 faults) found ten findings, none in
the numbers; the rework, in seven commits, answers each as the coordinator decided (*Review
and rework*), and injected 35 faults more, every one caught; the third holds an item the
coordinator added from WholeLife's C review, the fourth the W1 probe, which §4 decided at
the reviews of M10, M4 and Term's pool, the sixth keeps J6, and the seventh holds the
coordinator's two changes before landing. Its first two were built on
`bb8ba48` and rebased onto `13f323e`, where WholeLife's C step (M4, `ebf846a`,
`905cfa2`) and Term's pool step (`3dfc20f` to `13f323e`) had landed, with one conflict,
`HELD_BEFORE_THE_GUARD`'s pins in `test_compiled_conventions_jp.py`, where M4 added
WholeLife's line beside Medical's: held as the union, in the registry's order.
The owner's pause stopped the rework before its C6 and the W1 probe, its first three
commits pushed; resumed, it finished both on `1440604`, the plan's commit recording the
pause, in `7fff80e`, `6464ce2`, `972bf52` and `ab458ba`, the machine quiet and no other
builder running. The four landed as built, by fast-forward.

| Step | Commits |
|---|---|
| The C step | `defd664` (built as `e7c845e`) |
| Its docs, with C6 | `bb8ba48` (built as `b64ac65`) |
| The riders' References every point reads, refused not finite (the review's finding 9) | `951f230` (built as `2589617`) |
| The review's rework, its findings 1 to 7 and 10 | `8a5888d` (built as `725c04f`) |
| The inflation power's finite-base half held (the coordinator's item, from WholeLife's C review) | `0abf441` |
| The W1 probe: each Reference every point reads held alike (§4) | `7fff80e` |
| C6 rerun (finding 8) | `6464ce2` |
| J6 kept: a core of the cold rows and of the riders' cases by default | `972bf52` |
| The tolerances' default cases at infinity, and `los_prob_tol` printed as a float (the coordinator's two changes) | `ab458ba` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as Term's
and IncomeTerm's did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool`
holds a page at stage EC to `python build_sec_cy.py medical`. The second adds C6 and
`index.md`'s line, text no test but `doccheck.py` reads.

**What exists now.**
- *`Medical_JP_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 121 cells, keyed by `idx`: stage E's 117, less `los_days` and
    `los_probs`, whose tuples no C type holds, and six new: `point_id`, the decodes
    `sex_code`, `is_teiki` and `is_short_pay`, and the bands' positions `inc_band_index`
    and `los_band_index`.
  - 113 compile to `bint`, `long long` or `double`: 65 cells of `t` alone in C arrays of
    1,310, `pols_if_at` and `claims` in 1,310 × 6, `mort_rate_at_age` in 120, and 45
    without a parameter, the seven checks among them, each a `bint`. The eight that stay
    Python are `model_point`, the three reports and the four label accessors, `chassis`,
    `sex`, `prem_period_type` and `prem_mode`, each `str` and each validating its column.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds `HOSP`
    0, `SURGERY` 1, `ADVANCED` 2, `LUMP` 3 and `LAPSE` 4, and `ALL` 5, the total, which S
    spelt `claims(t)`.
  - The contract's bounds stay ints, compiled `long long`: `issue_age_min`,
    `issue_age_max`, `omega_age_max`, the menu's `limit_agg_short` and `limit_agg_long`, and
    `Data`'s `future_horizon_mth`. The 定期 ages and term and the premium end's age stay the
    floats M9 made them.
  - `Data` has 53 cells: `input_dir`, the five readers, and 47 that its docstring tables:
    28 int64 or float64 vectors by point, the nine columns of opening state among them; the
    mortality table `[sex, age]`, padded from age 0 with NaN, with its first age and each
    sex's terminal age; the lapse rates by policy year, padded at year 0, with the last
    year; the incidence table by band, its edges, its two columns and the sex factors
    `[sex, band]`, with the band count, the first age and the largest rate; and the stay
    table by band in the order the bands first appear, its edges and each band's number of
    stays, the stays' lengths `[band, stay]`, padded with 0, and their probabilities, padded
    with NaN, each row in the file's order, with the band count, the first age and the
    widest band's count.
  - A compiled `Projection` ItemSpace is 1,207,840 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the three reports and the seven checks on every committed
    point, then `model_point`, the four labels and `point_id`, and in every month of the
    frame and the month after it the count at `AFT_DECR` and the bands' edges, `inc_band`
    and `los_band`, which no formula reads since the tables are read by position; its
    recursion limit 10,000, four times the export's measured 2,420, rounded up;
  - `spec_sec.py`: `t` 1,310, `(t, timing)` and `(t, kind)` 1,310 × 6 and `x` 120, each
    derived in its comment from `issue_age_min`, `omega_age_max` and `future_horizon_mth`,
    every frame bounded by age `omega_age_max + 1`, and held there by a test;
  - `run_sec.py`'s docstring saying the model compiles; `--cython` and `--build` were
    there from M9;
  - the model's docstring's *Compiled* paragraph and `Projection[9]`; in `model-sec.md`,
    *The compiled model*, in seven subsections, C6 among them, and the page's codes,
    `Projection[9]`, the block's snippet by position, the departures, the cell count and
    the tests brought to stage EC.
- *Tests.* The module gains a representation section, 14 tests since the rework, 17 cases,
  before the fingerprint, and a compiled section after it, 12 tests marked `cython` and one
  that needs no compiler, C4's also's, moved there from stage E. T5's lists gain, in the
  rework, each Reference a refusal prints written as the compiled model does not hold it,
  at each refusal that prints it, the riders' References every point reads at NaN and
  both infinities on a point without the rider, and the W1 probe's bounds and tolerances
  not finite on every point, beside a test holding each accepted value on every committed
  point (*Review and rework*). With C3, C4 and the release of
  `test_compiled_conventions_jp.py`, the `medical` shard runs 15.
  - The representation section: the sums' guard and its test; `claims(t, ALL)` against
    S's `claims(t)` by `float.hex` in every month of every twin, months where none, two,
    three and four kinds are paid each counted, and against its row's own kinds; the four
    stay sums against S's by `float.hex` in every month of every twin, of the point issued
    at 20 with the five-day floor, whose 15–34 band a plain sum rounds apart, and of three
    twins on a reshaped stay table, its bands of four and six stays and one out of order,
    each band's stay arrays against S's tuples there; the incidence bands read with the
    table's rows descending, against S's (the rework); every decode on every value, each
    fraction of an issue age above .5; the padding and each padded array's one reader,
    below each table, a band narrower than the stay table's width among them; the vectors'
    dtypes against the docstring's table; the table's shapes and sources and the *Codes*
    table's values; every parameterless cell a Python number; the spec's sizes and the
    sample's limit against their comments; the runner's rebuild; what the vectors cannot
    hold and a code no cell takes; the power past the largest float against S's own error.
  - The compiled section: C4 on the splice grid in chunks of 10 and on its bound variants,
    the menu's two References set before any ItemSpace is made; at the contract's
    extremes, each chassis at the longest cover, 1,188 months, now, 120 months on and in
    its last month, so that `t` reaches 1,309 and the attained age 119; where both limbs
    end cover; on float keys; and on assumption tables past the contract, the incidence
    table's rows out of order since the rework, each passing `_medical_c4_also`; the
    refusals message for message, the compiled-only `IndexError`s, the `idx` edges and the
    int References the compiled model cannot hold; the two NaN-residual tests compiled,
    the residual NaN in every month; the deepest cold call of each chain head on a 1 MiB
    thread and on the main thread, on the 終身 point and on the 定期 point renewing every
    year to 119 at the contract's longest cover and on the 定期 point as shipped; a
    Reference set late; the runner compiled, and its refusal of a directory outside a
    library. And, with no compiler, the also's codes derived in modelx row by row.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_MEDICAL_CODED`'s claims gain `ALL`, the spec
    gains `twin_arg_map`, `_medical_claims_total`, S's `claims(t, None)` to `ALL`, and
    exempts `los_days` and `los_probs` beside `result_pols`, and its comment the stage-EC
    paragraph and the caches;
  - `jp_registry.py`: Medical at `EC`, `param` `idx`, its four labels under
    `"reporting"`, and `prem_period_type`'s column under `"reporting_columns"`;
  - `test_model_conventions_jp.py`: on Python 3.11 alone T1's floor of 1e-9 on
    `check_net_cf_resid` (*Departures*), its comment, Medical's twins' comment at EC, and a
    test that holds the floor to where `sum` adds left to right;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins Medical's three
    guarded tests, 1, 6 and 4 since the rework (4 for the all-total test before it), after
    IncomeTerm's;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee, medical]`,
    and the `test` job's 3.11 step runs Medical's three guarded tests by node id after
    IncomeTerm's;
  - `conftest.py`'s docstring: the third product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC` and `Medical_JP_SEC` do after it";
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model (`79a9a39`) and this one were swept by C4's
  expectation, the full sweep and the also, every code of each cell among them, and every
  value compared bit for bit, zeros' signs and NaNs included, and every refusal by its
  error's line: 977,800 values on the 22 committed points; 11,542,024 on the full splice
  grid's 259 rows at the splice's References, 242 projected and the bound variants' 17
  refused alike; and 781,091 on those 17 at the bound References, the other 242 refused
  alike; 13,300,915 in all, every one identical. The only keys either side lacks are the
  cells that came and went: the six new cells on this side, and `los_days` and `los_probs`
  on E's. The fingerprint is reproduced; T1, T2 and T3 hold as at E.
- *`t` is 1,310, as §6.6 says: the frame, the horizon and 2.* The longest frame is the
  contract's longest cover, 1,188 months from `issue_age_min` 20 to `omega_age_max + 1` 119
  (the female 終身 point to her terminal age 118, or a 定期 point renewing every year to 119,
  the furthest `proj_len()` admits), issued `future_horizon_mth` 120 months on: 1,308
  months, `t = 0 … 1,307`. C4's full sweep evaluates every cell of `t` at the month after,
  1,308, where four residuals with no cover guard read the month after that, 1,309: the
  roll-forward's `pols_if_at(1309, BEF_NB)` and the 先進医療, 入院一時金 and waiver ledgers'
  `adv_paid`, `lump_count` and `waived` at 1,309. So the cache runs to 1,309 and holds 1,310,
  `12 × (omega_age_max + 1 − issue_age_min) + future_horizon_mth + 2`, jplib's convention,
  Term's 842 and IncomeTerm's 1,021, which `spec_sec.py`'s comment derives and a test holds;
  the C4 extremes test reaches 1,309 in modelx first, and a cache of 1,309 fails it compiled
  (*Faults*). M9's record's "`t` to 1,308" was short by the residuals' `t + 1` at 1,308: by
  two read as a size, as the plan writes sizes, by one read as its own words, the frame and
  the month after it. No report or check reads past 1,308, so 1,310's last element serves
  C4's sweep alone, as Term's and IncomeTerm's do. `x` is 120, ages to 119, the offset's
  next age in the last year of the longest cover.
- *Every frame is bounded by age `omega_age_max + 1`*: M9's rework (`de7814d`) put the 定期
  expiry under `omega_age_max + 1` in `proj_len()`, beside the terminal age's
  `omega_age_max`, so both chassis share the one bound the spec derives from.
- *The claims total is a compensated loop*, not left to right: as many as four kinds are
  paid in one month. Of the 13,363 months of the committed points' frames and the month
  after each, 255 pay no kind, 481 two, 8,182 three and 4,445 four, none one or five; a plain
  total parts from `sum`'s on some, so the bit test can fail.
- *The four stay sums are Neumaier loops* over a band's stays in the file's order, so
  each is S's `sum` to the bit wherever `sum` compensates. On the committed twins a plain
  sum of the same terms is S's on every month; the point issued at 20 with the five-day
  floor parts on its 15–34 band, which is why the stay test holds it.
  - On Python 3.11, S's `sum` adds left to right, and T1 parts at atol 0 on
    `check_net_cf_resid` alone: the claims total parts from S's in its last bits in 131 to
    285 months of eight of the nine twins (23 to 33% of each frame; none on the 定期
    point), and with it the residual that rebuilds the cash flow statement out of it, a
    rounding about zero, by at most 1.82e-12, 1,425 values. The stay sums part on no twin.
    No other cell moves at 1e-9. So `TWIN_FLOORS["Medical_JP_SEC"]` floors that residual
    at 1e-9 under `if not SUM_COMPENSATES`, as Term's two and IncomeTerm's three are, held
    by a test: the floor clears the largest difference, 1.82e-12, 550 times over, and the
    review found it stands. At E both models summed with `sum`, so this is the C step's.
  - Three tests are guarded and run on 3.11 by node id: the guard's own, 1 assertion
    before the guard; the all-total, 6 since the rework; the stays, 4.
- *The stay table's tuples are gone*, `los_days(band)` and `los_probs(band)`: no C type
  holds a tuple. `Data` holds the table by band and stay, and the spec exempts the two
  from T1, which reaches them through the four sums in every month; the stay test holds
  each band's row to S's tuples on the shipped table and on a reshaped one (UKLIB §6.2,
  *Record — M4*).
- *The bands are found by position.* `inc_band(t)` and `los_band(t)`, the edges, stay
  for T1; `inc_band_index(t)` and `los_band_index(t)`, new, loop over `Data`'s edges for
  the largest at or below the attained age, the rule S's `max(...)` over the table's keys
  applies, and the tables are read at the position. Each refuses an age below its table's
  first band, naming the point, as M9's `inc_band` and `los_band` did; outside cover the
  position is −1 and nothing is read.
- *A Cython inference found by C3*: in a loop, `float(p) * g` with `g` an element of an
  int64 memoryview makes the loop's running total and its compensation Python objects,
  though the cell is typed `double`; `float(p) * float(g)` keeps them C. The stay sums
  take the second form. And `int()` of a C double held in a local compiles as a Python
  object, so `mort_rate_base` counts its lower age up from the attained age, where S
  takes `int(a // 1)`: the same integer at every offset from 0 to 1.
- *The premium mode is not decoded.* The carried list asked for the premium period and
  mode decoded; the period is, `is_short_pay`, but no formula of S's or of this model reads
  the mode (S's `prem_mode` is inert, every point projected monthly), so it stays a label,
  validated as the other three are, which S's is not. A decode no cell reads would be a
  vector C3 cannot see used.
- *C4 on the bound variants* sets the menu's two References, 5 and 30, on the base
  `Projection` in the child before any ItemSpace is made, as decided; the committed rows
  stay at the shipped References, which C2 holds.
- *The int References the compiled model cannot hold as set*: a float on one is
  truncated, 1,094.5 to 1,094, which modelx refuses as not whole; a NaN or an infinity
  raises as it is set. The refusal test holds the three, and the Projection docstring and
  the page say to set each bound whole. Only refusals read a bound, so no number of a
  point both engines accept changes.
- *The representation's decode and stay tests read twins from committed rows* (J6): the
  committed twin of each S point with the same columns changed, which is the row the
  generator makes, a twin opening on its issue values whatever those columns hold, as T6
  holds of every committed twin. Generated, each row cost an S projection, 20 s and 17 s
  of the section's calls and a gigabyte of the module's peak; read so, 2 s and 0.3 s.
- *The NaN-residual tests hold at EC*: an input that makes the residuals NaN refuses every
  check by name, in modelx and compiled. Each residual replaced by NaN makes its check
  False: in modelx at the first and at the last month of the check's range on every
  committed point, §4's form since the rework (finding 6), where the C step's first form
  put NaN in every month; compiled, on a build of its own, in every month, which the
  review let stand.
- *The riders' References every point reads are refused not finite on every point* (the
  rework, finding 9). A point without the 先進医療 rider read `adv_sev`, `adv_topup_rate`,
  `adv_topup_cap` and `adv_cap` in its reimbursement, times a frequency of 0, and in its
  ledger's residual; a point without the 入院一時金 rider `lump_amount` and `lump_max_count`
  in its claim, times a count of 0, and in its count's residual. At NaN or an infinity the
  cash flows of the 2 and the 13 committed points without the rider came out NaN, or their
  ledger's check failed, on points `proj_len()` accepted; S's cells have the same shape.
  `proj_len()` now refuses the six at NaN, +inf and −inf on every point, before the ranges,
  which stay on the points with the rider (§4, *Settled by WholeLife's E step*). At a
  finite value below 0, which the rider's range refuses, a point without the rider still
  reads the cap in its residual: a cap of −1 makes that residual 1 in every month, and the
  ledger's check fails there; the decision kept the ranges on the points with the rider,
  so the record notes it (*Carried*).
- *The bounds, the tolerances and `Data`'s two References are refused not finite on every
  point* (the W1 probe, §4, *Decided at the reviews of M10, M4 and Term's pool*), which S
  reads unchecked: `issue_age_min`, `issue_age_max` and `omega_age_max` first in
  `proj_len()`, then `limb_split_tol`, `roll_fwd_tol` and `cash_tol`, each "must be a
  finite number"; and in `Data`, `future_horizon_mth` and `los_prob_tol`. The expenses,
  the commission rates and the inflation stay accepted, each failing `check_net_cf` or
  changing no number on every committed point, which a test holds.

**Measured.**
On the shared 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0, modelx-cython
0.1.0, beside other agents' runs, the 1-minute load 1.0 to 3.5 throughout; each peak is
`wait4`'s of the largest process, in MiB as `peak.py` reports it:
- A build takes 107 s with gcc (106.6 s wall), its peak 733 MiB, the load 1.79 at its start.
- *C6*, rerun in the rework (finding 8): `python tools/bench_sec_cy.py jplib/medical` on one
  build of `7fff80e`'s model, `--build`, after the pause, the machine quiet and no other
  bench or builder running; three runs, each started at a 1-minute load below 1, every
  engine's run in each starting at 0.41 to 1.11, 0.37 to 1.06 and 0.37 to 1.00, as the
  tool's own line reports it, none set aside. Each figure the median of the three, the
  range beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,006 | 2.97 ms (2.75–3.06) | 3.81 ms (3.52–3.88) | 89 MB |
  | export | 616 | 27.6 ms (25.9–28.4) | 27.3 ms (24.4–29.6) | 89 MB |
  | modelx | 132 | 616 ms (561–637) | 635 ms (587–675) | 173–178 MB |

  - On `net_cf` the compiled model runs 9.3 times its export (9.3 to 9.4) and 207 times
    modelx (204 to 208); on `result_cf`, whose DataFrame takes a fifth of the compiled
    time, 7.0 (6.9 to 7.8) and 167 (164 to 177). A point costs about twice one of Term's
    in modelx and three and a half times compiled, against Term's page after its pool
    (0.819 ms and 274 ms): the committed frames average 606 months, Term's 330,
    IncomeTerm's 196.
  - The compiled peak grows by less than 0.1 MB over 6,006 points; modelx's by 84 to 90 MB
    over 132. `Data` takes 0.05 to 0.10 s, the frames 0.14 to 0.32 s; every run sums
    `net_cf` to 767,756.299 a copy. Each run took 11.6 to 13.3 minutes.
  - The times are a tenth above the C step's on every engine and the ratios the C step's:
    the first run came within 2% of the C step's times and the next two a tenth above
    them, on a machine running nothing else, as the module's tests ran 5 to 10% longer
    after the pause.
  - Set aside: the C step's own runs, whose engines started at 1.18 to 3.16 (2.70 ms and
    3.45 ms compiled, 9.4 and 208 times on `net_cf`); and, before the pause, beside two
    other builders' benches, tests and fault runs, four tries of the rework's whose
    engines started at up to 2.00 to 3.18, and two stopped by hand as other agents' runs
    began beside them.
- *Stack.* Each head cold on a row of its own at the longest cover, with every rider,
  特則 and switch that ships off on, by bisection in steps of 8 KiB, the same issued now and
  120 months on:
  - the female 終身 point from 20, 1,188 and 1,308 months: `net_cf` and the count's head
    ran on 304 KiB and not on 296; the lapse ratio and the 先進医療 ledger on 232 and not
    224; the cohort's share on 224 and not 216; the two day ledgers, the 入院一時金 count
    and the waived share on 216 and not 208;
  - the 定期 point from 20 renewing to 80, 720 and 840 months: `net_cf` and the count on
    200 and not 192; the cohort's share and the lapse ratio on 152 and not 144; the
    ledgers and the waived share on 144 and not 136.
  - the 定期 point from 20 renewing every year to 119 under `teiki_expiry_age` 119.0 and
    `teiki_renewal_term` 1.0, 1,188 and 1,308 months, which the C step's stack test did
    not run (the review's finding 2; measured again in the rework, on a build of its own):
    `net_cf` and the count ran on 312 KiB and not on 304, the deepest chains of all; the
    cohort's share and the lapse ratio on 232 and not 224; the 先進医療 ledger on 224 and
    not 216; the day ledgers, the 入院一時金 count and the waived share on 216 and not 208.
  - The test's bracket, in every shard run, the rework's with the 定期 rows at 119 among
    them: 320 KiB ran and 288 not. 1 MiB is 3.28 times the deepest chain's 312 KiB, K15's
    factor of 2 met locally, so nothing is blocked by policy year (the coordinator's
    decision on the review's judgment); but these are jplib's deepest chains yet, and K12's
    factor of two to three on CI's Ubuntu legs would put them at 620 to 940 KiB against the
    1 MiB asserted (*Carried*).
  - Compiled, the deepest call needs a recursion limit of 25 cold and 22 once `Data` is
    read, on an ItemSpace made afresh; the export needs 2,420, the sample's reports and
    checks 128.
  - In modelx, cold at the longest cover, beyond one cell a month: `net_cf` 12, the
    count's head and the cohort's share 6, the lapse ratio 5, each day ledger 7, the
    入院一時金 count 9, the waived share 4, the 先進医療 ledger 3, on both chassis, now and
    120 months on; at M9 the count's head, the cohort's share and the lapse ratio ran 7 and
    the count 11, before the tables were read through `Data`'s arrays. The test's bound is
    16; the page and the test's comment carry the new figures.
- *Times and peaks:*
  - the `medical` shard, 15 tests, by default 8 min 3 s (483.2 s; 483.9 s wall), its peak
    2,912 MiB, the build and C3 107 s of it, the NaN-residual build 102 s; under
    `JPLIB_SEC_FULL=1` 13 min 37 s (816.8 s; 817.5 s wall), its peak 2,918 MiB, the splice
    grid's C4 356 s of it, in chunks of 10. `C4_CHUNK` stays 10: a chunk's values are held
    twice at once, in the pytest process and in its child, which run together, about
    1.2 GB each for 10 rows of the longest frames (the review measured 1,194 MB and
    1,175 MB, and 2,289 and 2,250 for 20, which saves no time), beside the module's own
    2.9 GB, so 10 keeps the shard clear of a 7 GB runner with both processes counted;
  - the gate's runs, on `b64ac65`: the `medical` shard by default again 8 min 13 s (492.7 s)
    and on the full grid 13 min 38 s (817.9 s), peaks 2,919 and 2,918 MiB; the `toolchain`
    shard, 1 test, 45 s by default and 44 s on the full grid, its peak 368 MiB;
  - the module without the compile tests, by default, 323 passed and 259 skipped, in 4 min
    1 s (241.5 s; 247.1 s wall) at a load of 1.25 to 1.79 before the rebase, and in 4 min 0
    s (240.0 s) at 3.09 to 2.79 in the gate, beside other agents' runs: within J6's five
    minutes, where M9's gate took 4 min 22 s over 307 passed. Its peak 3,480 MiB, M9's
    3.45 GiB. The representation section's 16 cases take about 10 s of calls, its longest
    the stay test, 3 s; before its decode and stay tests read twins from committed rows,
    the module took 4 min 38 s at a load of 2.6, its peak 4,593 MiB;
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 582 passed, in
    12 min 2 s (721.9 s), its peak 3,471 MiB, the load 2.8 to 2.4;
  - jplib's suite without the SEC modules, 1,340 passed, 13 skipped and 10 deselected, in
    10 min 11 s (611.2 s), its peak 2,510 MiB;
  - `doccheck.py`, 565 pages and 0 warnings or errors, in 3 min 49 s, its peak 1,485 MiB.
- *The rework's runs*, on `725c04f` and, rebased, on `8a5888d`: under *Review and
  rework*.
- *Python 3.11* (a venv here, 3.11.18): T1 on Medical's twins with no floor parts on
  `check_net_cf_resid` alone, 1,425 values on eight twins, at most 1.82e-12, the claims
  total in 131 to 285 months of each (*Departures*); `test_model_conventions_jp.py`'s
  Medical cases and the floors' scope tests, 35 passed and 1 skipped, with the floor; the
  three guarded tests: the guard's passes, the other two skip at the guard, naming 3.11
  (36.6 s, 45.6 s wall).

**Gate.**
The C step's: every item of the brief's, on `b64ac65`, the tree of both commits rebased
onto `70b7665` (the rework's, under *Review and rework*):
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=medical python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 15 passed, and with `JPLIB_SEC_FULL=1`, 15 passed; the
  same with `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice. The stack test's warning names
  its bracket, 320 KiB ran and 288 not.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `Medical_JP_SEC` and `WholeLife_JP_SEC`: each "the generated files
  are current" and "reproduces its fingerprint".
- `check_sec_harness.py`: uslib's and jplib's harnesses agree outside the product specs,
  149 statements compared, 77 and 39 set aside; uklib's too, 77 and 76.
- `doccheck.py` 0; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the
  two pages it regenerated; `md_lint.py` over jplib 0.
- Within the suite, `test_compiled_conventions_jp.py` holds the workflow's shard list, the
  3.11 step's node ids and `HELD_BEFORE_THE_GUARD`'s pins, and `test_model_conventions_jp.py`
  T1 and the floors' scope on Python 3.13.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories.

**Faults.**
Each fault was injected into a scratch copy of the tree, jplib, the workflow, `tools/` and the
requirements laid out as the repository holds them, one at a time, by a script of the
builder's, and each run was held to the test meant to catch it. 15 were injected, four of
them on a build of their own and one run twice; 14 were caught, and the one missed is no
fault on these terms.
- *A dict cache:* `inc_band(t)` left out of the sample. C3, the typing guard, 3 faults:
  `inc_band` returns and takes an object and caches its values in a dict, on a build.
- *A Python object in a cell's C locals:* `lo = int(a // 1)` in `mort_rate_base`, S's form.
  C3, "keeps Python objects in its C locals: lo", on a build.
- *A refusal's message differing between engines:* `issue_age_min` printed as set, without
  `int()`. The compiled refusal test, on the case of the bound written as a float:
  compiled "21 to 80", modelx "21.0 to 80", on a build.
- *A cache one too small,* `t` 1,309 with its derivation left alone: the spec's derivation
  test, without a build; and C4 at the contract's extremes, 18 mismatches, the first
  `duration_mth(1309)` on the female 終身 row issued 120 months on, compiled `IndexError`
  where modelx returns 1,189, on a build. The sample reaches `t` 1,164 at most, so mx2cy
  leaves the size as given.
- *A Python builtin in a cell:* the band count as `len(data.inc_age_start())` in
  `inc_band_index`. C5's static test: `len()`, and the array used other than by one
  element.
- *An array read unchecked on one side:* `mort_rate_at_age` without its lower bound. The
  read-below test: the NaN padding read, no refusal.
- *A padding that reads as a value:* the stay probabilities padded with 0. The padding
  test.
- *A decode by rounding:* the issue age rounded in `Data`. The decode test: 30.7 read as
  31 where S reads 30, the frames and premium ends apart with it.
- *A total's compensation dropped:* the claims total added left to right. The all-total
  test, against its row's own kinds, before the guard.
- *A sum's compensation dropped:* `d_raw` added left to right. The stay test, 1,872 sums
  apart, on the reshaped table and on the point with the floor.
- *A total's order, not caught:* the claims total compensated over the kinds in reverse.
  No fault on these terms: compensated, the five kinds sum to the same bits in either order
  in every month of every committed point and twin, as Term's terms did (§4, *Settled by
  Term's C step*: a total's order stays a fault to inject).
- *The also dropped from a C4 call:* the bound variants' comparison without it. The
  conventions' static test.
- *An assertion moved past the guard:* `_hold_the_sums_bits()` moved up in the stay test.
  The conventions' 3.11 test: 1 assertion before the guard where 4 are pinned.
- *A check that passes NaN:* `check_net_cf` written `not abs(r) > tol`. The NaN-residual
  test.
- *Two codes of one value:* `LAPSE` 3. The docstring tables' test, against the *Codes*
  table.

**Carried into later products.**
- *A dispatched `cython_jp` run shows the stack's bracket before M12 and M14.* Medical's
  deepest chain, the 定期 point renewing every year to 119, needs 312 KiB here, jplib's
  deepest yet: 1 MiB is 3.28 times it, K15 met, but K12's two to three times on CI's Ubuntu
  legs would take it to 620 to 940 KiB. Cancer's and LTC's C steps (M12, M14) frame to the
  terminal age on this chassis; the stack test names its bracket in its warning on each
  leg, Ubuntu's and Windows', and a dispatched run should show it before those steps
  settle their chains.
- *A rider's cap read off the rider at a finite value below 0.* The rework refuses the six
  References every point reads at NaN and both infinities on every point; their ranges
  stay on the points with the rider, as decided. A point without the rider still reads
  `adv_cap` and `lump_max_count` in its ledger's residual, so a cap of −1, which the rider's
  range refuses, makes that residual 1 and fails the ledger's check on a point the frame
  accepts. Holding the caps to 0 or more on every point would close it.
- *Bands by position.* A table keyed by a band's lower edge is held by band in `Data`,
  edges and columns as vectors, and read at the band's position, found by a loop over the
  edges; no cell takes a band, so the spec sizes none.
- *A tuple cell S returns is exempt, and its array held to it* on the shipped table and on
  one reshaped, as `los_days` and `los_probs` are here; T1 reaches the array through the
  cells that read it.
- *In a loop, multiply an int64 element as a float,* `float(p) * float(g)`: with the bare
  element in the product Cython infers the loop's running sums Python objects, which C3
  sees; and count an integer up rather than take `int()` of a double held in a local.
- *A label no formula reads is not decoded.* The premium mode stays a label here.
- *Measure the chains' overheads again at the C step.* Reading the tables through `Data`'s
  arrays moved them, 7 to 6 and 5, 11 to 9; the depth test bounds them at 16, so only a
  measurement keeps the page's figures true.
- *A representation test can read twins from committed rows,* the generator's twins with
  the same columns changed, where generating each row would project S: Medical's decode
  and stay tests went from 37 s to 2.3 s that way, and the module's peak with them.
- *IncomeTerm's page* built its block from `model.Projection[p]` over the table's
  `point_id`s, which on a model keyed by `idx` reads the second row first and fails past
  the last; Term's page has the form by position. Carried at the C step for IncomeTerm's
  next step, and done before the rework landed: `e92c705` loops over the positions.

**Review and rework.** The review, in a worktree of its own, re-ran and re-derived every
figure on `bb8ba48`: no number moved, 8,123,396 values of E and EC identical under eight
settings, the compiled model modelx's on seven. It found ten findings, none in the numbers,
and injected 36 faults, 2 of 17 and a batch of 19 missed. The coordinator decided each; the
rework answers each so, in `951f230` (finding 9; built as `2589617`), `8a5888d` (findings
1 to 7 and 10; built as `725c04f`) and `6464ce2` (finding 8), with the
coordinator's two later items in `0abf441` and `7fff80e`, J6 kept in `972bf52` and the
coordinator's two changes before landing in `ab458ba`; no
number moved: the fingerprint, T1, T2, T3 and C4 hold as before.
- *Finding 1, the limbs' refusal printed `limb_split_tol` as set.* It prints
  `{float(limb_split_tol)!r}`, as the compiled model holds it; a domain case of the limbs
  apart under a tolerance written as the int 0 asserts "within 0.0". The old form fails it.
- *Finding 2, the deepest chain was run by no test.* `_longest_rows` gains the 定期 point
  from 20 renewing every year to 119, under `teiki_expiry_age` 119.0 and
  `teiki_renewal_term` 1.0 (`TEIKI_LONGEST`), issued now and 120 months on, 1,188 and
  1,308 months, so the cold-depth test, the chains' text test and the 1 MiB stack test run
  it, the stack test's rows under those References in a child of their own at each size;
  the comments that called the 定期 point renewing to 80 the chassis's longest cover say
  what it is. Measured: 312 KiB, not 304, on `net_cf` and the count; 3.28 times under
  1 MiB. Not blocked by policy year, as decided; the dispatched run is carried.
- *Finding 3, the incidence scan held on no table out of order.* A modelx test reads the
  incidence table with its rows descending, twins read from committed rows, and holds
  `inc_band` and `inc_rate_base` to S's in every month of the anchor cell's frame and of
  the point issued at 20, which reach every band; the compiled tables-past case takes the
  table's rows out of order too. F3, the scan keeping the last edge at or below the age,
  fails the modelx test.
- *Finding 4, eleven printed References without an int-written case, two bounds without a
  whole float.* T5's lists gain, each in the default run and in the compiled refusal test's
  cases: `teiki_expiry_age` at −1, 120 and 44, `teiki_renewal_term` at 0 and 50 and
  `prem_period_end_age` at −1 and 45, written as ints, at each refusal that prints them;
  `issue_age_max` at 79.0 and `limit_agg_long` at 0.0, written as floats, and
  `limit_agg_long` at the int 0; `adv_cap` and `lump_max_count` at the int −1 and as caps
  of 299 and 1 written as ints; `adv_freq` and `waiver_inc_mult` at the int 13; `s_dis` at
  the int 2 and `s_acc` at the int −1; the limbs under a tolerance of the int 0; and the
  loading at 50 written as an int. And `_refused` asserts the error's own line whole: as a
  substring, "20 to 79" passed a message printing "20 to 79.0" (M1a in the rework's
  faults). Each of batch M1's 18 print-as-set faults, injected one at a time, now fails a
  modelx test of the default run.
- *Finding 5, a refusal naming its point by position passed.* The frame's refusal tests in
  modelx, the bounds', the ledger caps', the domains', the riders' References' and the
  loading's, read the committed table labelled `EXTRACT_LABELS`, 122 down to 101, each
  expected message naming the point's label there. F6, the issue-age refusal naming
  `idx + 1`, fails six cases.
- *Finding 6, the NaN-residual tests not §4's form.* The modelx test puts NaN at the first
  and at the last month of each check's range, `_check_args`, on every committed point, as
  IncomeTerm's and WholeLife's do; F1 and F2 fail it on every point but 14. The compiled
  test stays every month, which the page and this record say.
- *Finding 7, the claims total's order.* A case in the all-total test, `TOTAL_ORDER`: under
  `adv_sev` 1e-23, in month 655 of S point 3's twin, where the reversed sum parts by an ulp
  (`0x1.0a70d0c00efccp+0` against `…cdp+0`, as in its months 665 and 674), the total is
  `_neumaier` of the kinds in S's order. F11 fails it. `HELD_BEFORE_THE_GUARD` pins the
  all-total test's 6.
- *Finding 8, C6.* Rerun after the pause, in `6464ce2`, on one build of `7fff80e`'s model,
  the machine quiet: three runs, every engine's run starting at 0.37 to 1.11, none set
  aside (*Measured*). Compiled 2.97 ms a point on `net_cf` and 3.81 ms on `result_cf`, the
  export 27.6 and 27.3, modelx 616 and 635; 9.3 and 7.0 times the export, 207 and 167
  times modelx. `model-sec.md`'s *Speed*, this record and the commit carry the new figures
  and the loads. Before the pause, beside the other builders' work, one bench at a time on
  the machine from the fourth try, six tries were set aside or stopped.
- *Finding 9, the E-step defect.* Fixed in `951f230`: the six References every point reads
  refused at NaN, +inf and −inf on every point (*Departures*); 18 cases on a point without
  the rider (points 6 and 14 for the 先進医療 rider's four, the anchor cell for the
  入院一時金 rider's two), the message asserted whole, in modelx and in the compiled
  refusal test, and the domain test's NaN and infinity of the six refused on every point.
- *The coordinator's later item, from WholeLife's C review: M22's finite-base half.*
  `expense_maint_pp` calls Python's own power only where its own is infinite and the base
  finite. No refusal reads `inflation_rate`, so a NaN or an infinite rate projects in both
  engines, the maintenance expense NaN or infinite from the valuation date's first
  anniversary and the cash flow statement's check False; with the finite-base term,
  `base - base == 0.0`, dropped, the cell raises the float Python's power returns, a
  `TypeError` in both engines, which no test saw, none setting the rate to anything but a
  finite number. `0abf441` adds `NAN_INPUTS`, a NaN and an infinite expense inflation, as
  Term's holds the NaN since its pool step, to the NaN-input tests: in modelx, on the twin
  of S's anchor cell, the cash flow statement's residual NaN in some month and its check
  False, every other check True; compiled, each residual NaN where modelx's is, each check
  modelx's bool, and the expense E's at `t` 11 and 12, ¥250 and then Python's power of the
  base. And `INFINITE_BASES` to the overflow test: from the infinite base the cell and the
  report return E's values, `Medical_JP_S`'s on the twin, the infinity its power gives and
  every column of the report within T1's 1e-9, each infinity and NaN in S's place. The
  page says so. The fault, the term dropped, fails the modelx NaN-input test and the
  overflow test's infinite case in the default run, and the compiled NaN-input test on a
  build of the faulted copy, each on the `TypeError` (compiled, `TypeError: raise:
  exception class must be a subclass of BaseException`, modelx `TypeError: exceptions must
  derive from BaseException`). The model is unchanged.
- *The W1 probe, the coordinator's item from Term's pool review* (§4, *Decided at the
  reviews of M10, M4 and Term's pool*, its first item), in `7fff80e`. Each Reference at NaN,
  +inf and −inf on a model read for the setting, the 22 committed points projected and
  their reports and checks read, on `0abf441`'s model: the 30 References every point reads,
  `Data`'s two among them, and the 7 some points read, 111 settings, by a script of the
  builder's after the TermPool review's. "Pass" means projected with every check True,
  "unchanged" every report the shipped model's too:

  | Reference | NaN | +inf | −inf |
  |---|---|---|---|
  | `issue_age_min` | **all 22 pass, unchanged**: the refusal skipped | `OverflowError: cannot convert float infinity to integer`, the message's `int()`, naming nothing | **all 22 pass**, no bound |
  | `issue_age_max`, `omega_age_max` | **all 22 pass, unchanged** | **all 22 pass**, no bound | the `OverflowError` |
  | `limb_split_tol` | refused, all 22, in the limbs' words, "within nan" | **all 22 pass**: the limbs' sum test vacuous | refused in the limbs' words |
  | `roll_fwd_tol` | fails the six checks under it, all 22 | **all 22 pass**: six checks vacuous | fails the six |
  | `cash_tol` | fails `check_net_cf`, all 22 | **all 22 pass**: `check_net_cf` vacuous | fails it |
  | `Data.future_horizon_mth` | **all 22 pass**, no horizon | **all 22 pass** | the `OverflowError` |
  | `Data.los_prob_tol` | refused, all 22, in the bands' words, "within nan" | **all 22 pass**: no band could fail | refused in the bands' words |
  | the three expenses, `comm_init_rate`, `comm_renewal_rate` | fail `check_net_cf`, all 22 | the same | the same |
  | `inflation_rate` | fails `check_net_cf` on 20; 14 and 16 unchanged, their frames ending before its first step, `nan ** 0` being 1 | the same | the same |
  | `limit_agg_short`, `limit_agg_long` | refused by name, all 22 | the same | the same |
  | `mort_be_factor`, `age_basis_offset`, `s_dis`, `s_acc`, `sel_lapse_lambda`, `sel_lapse_ref`, the surgery frequencies | refused by name, all 22 | the same | the same |
  | the six riders' References every point reads (`951f230`) | refused by name, all 22 | the same | the same |

  Each bold cell is against the rule: a bound read as no bound, a refusal that cannot be
  formed, a tolerance that makes its test vacuous. The References some points read,
  `adv_freq`, `share_3dis`, `waiver_inc_mult`, `cv_mult_short_pay`, `prem_period_end_age`,
  `teiki_expiry_age` and `teiki_renewal_term`, are refused by name at all three on the
  points that read them and change no number on the rest. `7fff80e` refuses by name, on
  every point, the three bounds not finite, first in `proj_len()`, and the three
  tolerances not finite, `limb_split_tol` among them; `Data` refuses `future_horizon_mth`
  and `los_prob_tol` not finite. Probed again, each of those 24 settings is refused on all
  22 points, by name. The expenses, the commission rates and the inflation stay accepted,
  held by `test_a_value_no_point_refuses_fails_a_check_or_changes_no_number` on every
  committed point, `check_net_cf` False or every report the shipped model's, 14 and 16 for
  the inflation alone, one model read per value: each Reference at NaN by default, both
  infinities on the full grid. T5: `NONFINITE_DOMAINS`, the six References of
  `proj_len()` at all three values, refused on every point, each message whole on the
  extract, one value of each by default (`NONFINITE_CORE`), each bound at one of the three
  and, since `ab458ba`, each tolerance at infinity, the value the probe found made its test
  vacuous, where NaN and minus infinity were refused or failed every check already; the
  compiled refusal test takes the tolerances'
  cases and `los_prob_tol`'s (`LOS_PROB_TOLS`), `Data`'s Reference set on `Data` in both
  engines, and `UNHELD` the bounds, which the compiled model raises on as they are set; the
  horizon and the stay-tolerance tests take the values not finite. No number moved. The
  faults, by default: each of the eight refusals dropped fails its T5 case, and a cap
  reading an accepted NaN as a number, `min(1e12, expense_acq)`, fails the held test.
- *J6 kept*, in `972bf52`. After the pause the machine ran about a tenth slower, the same
  tests taking 5 to 10% longer alike, and with the W1 probe's cases the module by default
  took 297.1 s (303.4 s wall). As the coordinator's J6 rule asks of the W1 cases, one case
  of each kind by default and the rest on the full grid: the cold calls make three of
  `_longest_rows()`'s six rows by default, the 終身 point now, the deepest chain 120 months
  on and the 定期 point as shipped now (`COLD_CORE`), all six with `JPLIB_SEC_FULL=1`, and
  the stack test all six still; and the riders' References not finite on a point without
  the rider, one value of each by default (`OFF_THE_RIDER_CORE`). The module by default
  then took 277.6 s (283.7 s wall).
- *Finding 10, the record's prose.* `t` (*Departures*), the stack's 312 KiB and 3.28 times
  (*Measured*), `C4_CHUNK`'s memory, a chunk held twice (*Measured*), the 3.11 floor's
  550 times (*Departures*), and the E-step defect, fixed and not carried.

*The rework's faults*, each into a scratch copy of the tree, one at a time, by a script of
the builder's, each held to the tests named; 35, every one caught:
- the six every-point refusals removed: the 18 cases of the riders' References;
- `limb_split_tol` printed as set: the limbs' int-tolerance case;
- F1 `check_net_cf` a month short and F2 `check_adv_ledger` from month 1: the NaN-residual
  test, on every point whose frame is longer than a month;
- F3 the incidence scan keeping the last edge it meets: the incidence order test;
- F6 the issue-age refusal naming `idx + 1`: six cases of the bounds' test on the extract;
- F11 the claims total in reverse: the all-total test's order case;
- M1a to M1l, the 18 refusals each printing a Reference as set, each caught by one case:
  `issue_age_max`'s whole float (M1a); `limit_agg_long`'s int 0 (M1b); the 定期 expiry's
  and term's and the premium end's ints at each of their seven refusals (M1c1 to M1e2);
  `s_dis`'s, `s_acc`'s, `adv_freq`'s, the caps' and `waiver_inc_mult`'s ints in the domain
  test (M1f, M1g, M1h, M1i1, M1j1, M1k); the caps' ints in the ledger test (M1i2, M1j2);
  and the loading's int 50 (M1l);
- M22, `expense_maint_pp`'s finite-base term dropped: the modelx NaN-input test and the
  overflow test's infinite case, by default, and the compiled NaN-input test on a build of
  the faulted copy;
- W1a to W1h, each of the W1 probe's eight refusals dropped, the three bounds', the three
  tolerances' and `Data`'s two: its T5 case by default, `NONFINITE_DOMAINS`' default case
  of the Reference, the horizon test or the stay tolerance's; on `ab458ba` the two
  tolerances' and the stay tolerance's again, the first two failing on the infinity;
- W1i, the acquisition expense capped bound first, `min(1e12, expense_acq)`, which reads an
  accepted NaN as the cap: the held test's NaN case, by default.

*The rework's gate*, on `8a5888d`, the rework rebased onto `13f323e`, its tree but the
page's *Speed*, one run at a time beside other builders' runs, the 1-minute load 1.1 to 3.1;
each run's figures on `725c04f`, before the rebase, beside it:
- The module by default, `-m "not cython"`: 373 passed and 247 skipped in 4 min 35 s
  (275.3 s; 280.8 s wall, 278.8 s CPU), peak 3,467 MiB, the load 1.88 to 2.72: within J6's
  five minutes. On `725c04f` the same counts in 4 min 29 s (269.2 s; 274.9 s wall, 271.3 s
  CPU), peak 3,471 MiB, the load 2.28 to 3.21. The rework adds 50 cases, among them the
  定期 rows' cold calls, which take the depth tests' fixture from 16 to 28 s.
- Medical's compiled shard under `JPLIB_SEC_FULL=1`: 15 passed in 15 min 25 s (925.4 s;
  926.2 s wall, 923.6 s CPU), peak 2,928 MiB, the load 2.72 to 3.04; the splice grid's C4
  407 s of it, the stack test 31 s with the 定期 rows at 119 in a child of their own, its
  bracket 320 KiB ran and 288 not; the compiled refusal test 57 s, the new cases among
  them. On `725c04f` 14 min 31 s (871.3 s; 871.9 s wall), peak 2,914 MiB, C4 374 s.
- `test_compiled_conventions_jp.py` without the compile tests: 45 passed, the pins
  `HELD_BEFORE_THE_GUARD` holds among them, Medical's all-total at 6 beside M4's
  WholeLife line (40 on `725c04f`, before M4's cases); `test_model_conventions_jp.py`'s
  Medical cases and the floors' tests: 60 passed and 2 skipped (59 and 2 before, M4's
  WholeLife floor test the one more).
- Python 3.11 (3.11.18), the three guarded tests: the guard's passes and the other two skip
  at the guard, naming 3.11, the all-total's six assertions before it held, the order case
  among them; 40.5 s (50.6 s wall), and 39.3 s on `725c04f`.
- `check_sec_harness.py`: 149 statements compared, 77 and 40 set aside (39 before M4),
  uklib's 77 and 76; `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for
  the four jplib SEC models, each current and reproducing its fingerprint; `md_lint.py`
  over jplib 0; `gen_scaffolding.py --dry-run` 0 files; `doccheck.py` 565 pages, 0 warnings or errors, in 229 s, peak 1,506 MiB.
- A build of the rebased model, 111 s (110.3 s CPU), peak 735 MiB; of the reworked model
  before the rebase, 106 and 109 s.
- No CSV changed.
- On `0abf441`, the coordinator's later item: the module by default, 280.8 s wall, peak
  3,469 MiB, and its new tests, the compiled ones among them; at landing,
  `check_sec_harness.py`, the points' and fingerprints' checks for the four models,
  `md_lint.py` over jplib and `doccheck.py`, each clean, the docs 565 pages and 0 warnings or errors.

*The gate on the final tree*, `972bf52`, after the pause, the machine quiet and no other
builder running, one run at a time, the 1-minute load 0.7 to 1.0:
- The module by default, `-m "not cython"`: 374 passed and 283 skipped in 4 min 37 s
  (276.9 s; 282.7 s wall, 282.0 s CPU), peak 3,473 MiB: within J6's five minutes (*J6
  kept*).
- Medical's compiled shard under `JPLIB_SEC_FULL=1`: 15 passed in 15 min 53 s (953.0 s;
  953.8 s wall, 968.9 s CPU), peak 2,955 MiB; the splice grid's C4 401 s of it, the
  compiled refusal test 64 s with the W1 probe's cases, the stack test 32 s, its bracket
  320 KiB ran and 288 not.
- `test_compiled_conventions_jp.py` without the compile tests: 45 passed;
  `test_model_conventions_jp.py`'s Medical cases and the floors' tests: 60 passed and 2
  skipped.
- Python 3.11 (3.11.18), the three guarded tests, since the model they read changed: the
  guard's passes and the other two skip at the guard, naming 3.11, in 48.3 s (63.0 s
  wall).
- `check_sec_harness.py`: 149 statements compared, 77 and 40 set aside, uklib's 77 and 76;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the four jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0;
  `gen_scaffolding.py --dry-run` 0 files; `doccheck.py` 565 pages, 0 warnings or errors, in
  249 s, peak 1,511 MiB.
- A build of `7fff80e`'s model, the one C6 ran on, 116 s (116.0 s CPU), peak 737 MiB.
- No CSV changed, so no names search was due.
- On `ab458ba`, the coordinator's two changes, `NONFINITE_CORE`'s tolerances at infinity
  and `los_prob_tol`'s refusal printing `float(los_prob_tol)`, as every other refusal
  prints its Reference, where a numpy scalar's repr would differ between the engines:
  `NONFINITE_DOMAINS`' default cases and the stay tolerance's test, 7 passed; the
  compiled refusal test on a fresh build, passed in 171 s; `md_lint.py` over jplib 0 and
  `gen_sec_fingerprint.py Medical_JP_SEC --check` reproducing it. Still one case of each
  Reference by default, so J6's count is the gate's.
- At landing, `ab458ba` fast-forwarded onto `claude/sharp-galileo-4xqc1l`:
  `check_sec_harness.py`, 149 statements compared, 77 and 40 set aside;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the four jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0; jplib's
  tests collected, 3,741; the W1 probe's tests by default, the held test, the bounds' and
  the tolerances' domain cases, the stay tolerance's and the horizon's, 14 passed and 24
  left to the full grid, in 37 s; `doccheck.py` 565 pages, 0 warnings or errors, in 257 s;
  each commit's trailers present.

*Carried:* the owner's dispatched run of the Tests workflow, its `cython_jp` shards among
them, gives the stack's bracket on CI for Medical's deepest chain, 312 KiB here, before
M12 and M14 (§7, *Paused*).

### 6.7 Cancer (がん保険) — `Cancer_JP_SEC` (E: M, C: L)

*Today:* the policy clock from issue, `t = 0` the 契約日, `age(t) = x + t // 12`,
`proj_len() = 12 × (omega_age() − issue_age() + 1)`: 504 to 1,164 months on the eight
shipped points (924 on the anchor), 1,188 at the longest cover (female, 20, to 118). All
eight are new business. S has no in-force mechanism: no `duration_inforce`, `proj_start()`,
`_init` column or in-claim status, and `pols_locked(0) = pols_open(0) = 0`, so a diagnosed
policy in force cannot be expressed. The one restatement S admits, a new point at the
attained age, drops the diagnosed lives (0.11 % of point 1 at month 12, 1.70 % at 120,
8.44 % at 300), re-runs the waiting period and the lapse table, and charges the ¥74,000 of
acquisition and initial commission again: per policy in force, claims 6 to 32 % low (the
first year's 36 to 63 %) and `pols_if` 5 to 15 % low after 60 months (*Measurements*).
Past 75 a policy cannot be entered at all.

*E — the opening state* (D6), at the start of month 0 before any month-0 event:
- `pols_healthy_init` and `pols_open_init`, the never-diagnosed share and the diagnosed
  share whose cycle has run out, S's `pols_healthy(d)` and `pols_open(d)` over `pols_if(d)`:
  healthy 1 while `d ≤ W`, open 0 before `d = C + W = 27`. A cycle ending at the valuation
  instant is open, since S's state at `d` already holds `unlock(d)`.
- **The cycle pipeline, the crux.** The diagnosis benefit repeats at most once in 24 months
  from the previous payment trigger, and S writes the delay as a look-back,
  `unlock(t) = trig(t − C) × Π sc(v)` over C months. So the locked cohorts, by months since
  their trigger, are opening state: a companion `locked_pipeline_sec.csv` keyed
  `(point_id, lag)`, lag 1 to C − 1, share `pols_locked_init`, S's `trig(d − lag)` carried
  to `d` over `pols_if(d)`. The cohort at `lag` unlocks at `t = C − lag`: a policy paid
  `lag` months ago can next be paid from month `C − lag`, on a fresh relapse at `r`. The
  vector is the cycle less one, 23 as shipped (`cycle_months` is a column, 24 on all eight),
  sparse until `d = C + W − 1 = 26` (lags 1 to `d − W`), one row on a real policy: Term's
  waiver pipeline (D8, R7). `Data` refuses a lag outside 1 to `min(C − 1, d − W)`, a share
  outside 0 to 1, shares not summing to 1 within 1e-10, a row on a point not yet in force.
  Diagnosed lives are **not** carried by months since diagnosis: `mu_ex = −ln(S5) / 5` is
  flat for life, and a banded hazard "would need cohort tracking by time since diagnosis
  that this three-state model does not carry" (`mu_ex`); added, it would make them IP's
  vector, up to 1,184 cohorts.
- The per-life ledgers, each read only where its population is non-empty:
  `insitu_avail_init` (Z, per never-diagnosed policy), `treat_months_init` (M, 0 to K),
  `adv_paid_init` (V, 0 to `adv_cap`). `insitu_used`, which only `check_insitu_ledger`
  reads, is based at `1 − insitu_avail_init()`, and T2 compares its increments. The E step
  refuses M and V below 0 in `Data`, and past their caps in `proj_len()` by more than half
  what each check allows, a capped 先進医療 ledger drawing on itself (*Record — M11*,
  *Departures*).
- `lapse_cum_init` and `cohort_frac_init`: S's selective-lapse ratio is a share of the
  **issued** cohort (it divides by `pols_if_init()`), which no point in force carries, so it
  is held count-free as Term's: the share in force a chain of its own (`cohort_frac`), opened
  from the column and holding no count, and the lapsed share adding the share's own lapses
  each month, never S's lapses divided by a count (§4, *Settled by Term's E step*).
- `premium_factor_init`, on the 10年更新 定期 flag: the repricing the renewals so far have
  given, the factor before a renewal at the valuation instant (2026-11-23). History (K14):
  S recomputes `(1 + ρ)^(t // 120)` from a flat Reference, so T2 cannot see it missing.

No column for the void adjustment, made at issue and so in an in-force count (`void_prob()`
becomes new business's), nor for acquisition, initial commission (no clawback) or
inflation. With these alone a scratch prototype reproduced S from every restated month.

*E — rebase* (R1a): 23 sites in 21 cells, besides `range(proj_len())` in the seven checks
and two reports: `proj_len()`; `age` and `policy_year` on `t // 12`; `cover`'s
`t >= wait_months()`; the bases at `t <= 0` of `pols_healthy`, `pols_locked`, `pols_open`,
`insitu_avail`, `insitu_used`, `treat_months`, `adv_paid` and `lapse_cum`, and `lapse_cum`'s
divisor `pols_if_init()`; `unlock`'s look-back `t − cycle_months()`, floored at 0, which
reads the companion below `t_entry()`, and `check_cycle_ledger_resid`'s floor
`max(t − C, −1)`, which adds its cohorts; `void_prob()`'s `inc_rate_mth(0)`;
`premium_factor`'s `t // renewal_months`; `t == 0` in `expenses` and `commissions`, and the
renewal commission's `t >= 12`; `pols_if(t + 1)` in `pols_if_at(t, "AFT_DECR")` and
`check_pols_roll_fwd_resid`, which would count next month's new business (onto
`pols_if_at(t + 1, BEF_NB)`); `inflation_factor`'s `t // 12`, kept on `t` (D7). Before
issue `lapse_rate` raises on every point (policy year 0) and `mort_rate_at_age` at issue
age 20 (age 19), with every decrement behind them, and `inc_rate_both` and `premium_factor`
go silently wrong: all are guarded by `is_active(t)`.
Four checks scale their tolerance by S's one issued policy: they read `policy_count()`.

*E — inputs, counts and caps.* Expense inflation moves onto `t`; nothing else is on the
valuation clock (no interest, FX or index path; static incidence, survival and stay tables;
`issue_date` read by no cell; the repricing on the policy clock's renewals). `pols_if` =
healthy + locked + open is the row weight (D5); new business enters healthy, at
`pols_new_biz(t) × (1 − void_prob())`, on an empty book, so `BEF_NB` is exact; S's
`BEF_DECR`, `BEF_LAPSE` (each state on its own basis) and `AFT_DECR` stay. Acquisition
(¥20,000) and initial commission (1.5 × 12P) go on `pols_new_biz(t)`, unscaled by the void
adjustment as in S, so T1 holds with `void_adjust` on; renewal commission from
`duration_mth ≥ 12`. Mortality is `min(q, 1.0)`, the bound second, binding on every point
at the terminal age (1.25 × the sourced 1.0), and SEC keeps it, `net_of_cancer` scaling
after it. Uncapped: the diagnosed rate `1 − (1 − q) e^(−μ/12)` (negative at low q
for S5 > 1); incidence `both × limb × sel`; in-situ; relapse `rel_rate / 12`
(× `treat_prob`); `treat_prob`, an indicator a month; the diagnosed lapse
`w × lapse_canc_factor`. Lapse has no bound, and past 1 goes complex, a `TypeError` in
`sel_lapse_factor`'s `max`. Bound-first clamps lose a NaN: the sex factor's
`min(2.0, max(0.0, f))`, and `max(0.0, ·)` in `sel_lapse_factor` and both ledger draws. SEC
caps no product rate: it refuses what would carry one past 1, by a bound stated on the
References and the tables, and a NaN, blank, text, infinite or out-of-range value wherever a
cap, clamp or closed form reads it. Until the E step this note had S's mortality cap bound
first and SEC cap each product rate `min(x, 1.0)` (*Record — M11*, *Departures*).

*Splice months:* 1 and 2 (in the window; void at issue); 3 and 4 (cover attaches; the first
diagnosed lives and lag); 11 to 13 (age, lapse year, renewal commission, inflation); 26 to
28 (pipeline full, first unlock at C + W); 35 to 37 (at λ = 0.30 the ratio crosses 0.20 at
36, 35 on point 5); 50 to 52 (W + 2C, the first repeat's cohort unlocks); 59 to 61; 119 to
121 (point 3's first renewal under ρ, point 8's 65歳払済); 239 to 241 (ultimate lapse); 274
to 276 and 480 to 482 (point 4's 12-month cap binds, then its draw reaches 0); 539 to 541
(point 5's premium end); the 100+ band, where the sex clamp binds (720 on point 1); the last
month with lives, 12(ω − x), where the mortality cap binds, and the one before; every point
reaches the months not named for one. Past point 4's cap `K − M` is a few ulps of 12, so
the draw and the treatment claim match S only absolutely (within 1.1e-14 months and
2.1e-11 yen), and T2 holds them as residuals there. No shipped point reaches the
advanced-medicine caps (V peaks at ¥299,764 of ¥20,000,000): a splice Reference lowers
them. Variants: a cycle other than 24; `disability` (S takes `none`'s branch); conditioned
repeats on 終身; the stay gradient below 35; a renewal at `d`.

*C:*
- *Arrays:* mortality `[sex, age]` padded from 0, its top age per sex an int `Data` cell
  (S reads `tbl.loc[sex()].index.max()` per call), the fractional read inlined; incidence
  by its bands' positions, five years apart from the first, and the sex limb `[sex, band]`,
  S's `sex_factor` at each band's midpoint, clamped, built in `Data`, then
  × `sel_lapse_factor` in S's order; the stay table by basis and row, in the order of its
  ages, which `hosp_stay_days` scans for the last row at or below the age; lapse
  `[policy_year]`, its last year an int cell; `μ` and `exp(−μ/12)` per sex, in `Data` with
  `math`; the companion `[idx, lag]`, each point's cohorts in the order of their lags, 24
  wide. The sex-factor keys are non-whole by design. M12 placed the bands and the stay rows
  by position, not by age, so that no key a file gives sizes an array (*Record — M12*,
  *Departures*).
- *Decoded:* `sex` to its row; `chassis` to a 定期 flag; `prem_period` to the flag S's
  formulas test, not a premium end age; `waiver_trigger` to a flag (`disability` = `none`
  in S); the three flags to int64, a blank refused. `policy_id` and `prem_mode` stay labels:
  `policy_id` returns `str()` of its column, as S's does, `Data` refusing one that is not
  text, and `prem_mode` validates its column, as S's chassis, sex, period and trigger do
  (*Record — M12*, *Departures*; §4, *Decided at the review of M12*).
- *Codes:* `BEF_NB` 0 to `AFT_DECR` 3; kinds `DIAG` 0 to `LAPSE` 8 and `ALL` 9. Up to eight
  kinds are non-zero in a month (729 committed months), and a left-to-right total differs
  from S's `sum` in 2,631 of 6,744: R12's Neumaier loop, held to S by `float.hex`.
- *Python in projection cells:* `claims`' generator and `kind=None`; `math.log` and
  `math.exp` in `mu_ex` and `mort_rate_canc_mth`; per-`t` pandas in seven readers
  (`hosp_stay_days` filters and sorts per call); float parameters in `mort_rate_at_age(a)`
  and `sex_factor(a)`, which S's tests call (engine cells, inlined); `check_net_cf_resid`
  reading the report `result_cf()` (R17), rewritten on the kinds; six string accessors. No
  `round`, keyword call or uncached cell. Never reached: `pols_if_at`, two labels.
- *Caches and bounds:* `t` 0..1,309 (1,188 + 120 + 2), one inner width of 10; `x` 119 and
  `lag` 25. `proj_len()` refuses what S does not: a fractional issue age (S reads 40.5 as
  40); a cycle not whole or outside 1 to 24 (0 recurses 100,000 deep, 2.5 reads as 2); a
  negative wait or cap; `insitu_pct` outside 0 to 1; 65歳払済 issued at 65 or later, which
  pays no premium. S does refuse an issue age outside 20 to 75. `Data` refuses a
  `future_horizon_mth` that is not whole, which the compiled model would cut as it is set
  (*Record — M12*, *Review and rework*, item 1).
- **The stack.** Every chain is one cell a month, no read passes `t + 1`, and the only
  look-backs are `unlock`'s C months and the cycle check's loop (R2). A cold `net_cf` runs
  1,197 levels at the longest cover. WOL's and WP's count chains at 1,236 months each took
  292 KiB compiled here, about 240 bytes a level (Term's waiver point up to 430), so this
  one was put at about 280 KiB, past the template's 256, and planned blocked by policy year
  in M10's `_py(y)` form. Medical's deepest, 312 KiB, ran unblocked by decision, so M12
  measured first: each head bisected cold needs at most 240 KiB, the 先進医療 ledger at the
  end of the 99-year cover, 4.27 times inside the 1 MiB the tests assert, and nothing is
  blocked. At uklib's CI factors of 1.6 to 3.2 it would need 384 to 768 KiB, so M12 landed
  before the owner's dispatched run, as Medical did (§4, *Decided at the review of M12*;
  *Record — M12*, *Measured*).

*S's own defects met:* `Data` validates nothing. Bound-first caps lose a NaN with every
check passing: a blank mortality rate, or a NaN `mort_be_factor`, is certain death (at a
blank q(50), point 1's `pols_if(121)` is 0); a blank `f_male` turns male incidence off
(Σ `net_cf` ¥467,621 against ¥53,235); a NaN `sel_lapse_ref` drops the loading. A blank flag
reads True: a blank `adv_rider` attaches the rider to point 4, ¥8,651 of claims. Also
silent: a negative mortality rate, S5 > 1, `cancer_death_share` > 1, `rel_rate` > 12,
`treat_prob` > 1, a negative `insitu_share`, premium or wait, `insitu_pct` 2.0. The cap
checks fail on their upper limb only by rounding (8.9e-15 on point 4), the draws being
capped already. A terminal q of 1 converts to a monthly 1, so every life dies at the end
of the terminal age's first month and each frame's last 11 rows hold nobody (913 to 923 on
point 1), against the docs' "the terminal age's own twelve months"; every jplib frame to
`omega_age` shares it.

*Names:* none. All seven CSVs, every column, case-insensitive and NFKC-normalised, for 62
strings: the seven carriers and the distributor in `sources.md`, by legal name, brand and
domain; their products (Believe, Days1, メディコム, 終身ガン治療保険 among them); the file
and print codes. `provenance` names only public bodies and the required attribution.

*S tests:* as committed, `test_model_conventions_jp.py` requires every CSV in
`products/cancer/` to back a filename Reference of S's `Data`
(`test_every_csv_beside_the_model_is_actually_read`), so `model_point_table_sec.csv` and
`locked_pipeline_sec.csv` fail it; and, registered in `MODELS`, `Cancer_JP_SEC` fails the
`_S` suffix test, the `point_id` test at stage C and the read-once test without an
`INPUT_FILES` entry. J5's change, uncommitted in the working tree as this was written,
already reads the siblings' References and the suffix and parameter from the registry; the
companion still needs its `INPUT_FILES` entry. `test_cancer_jp.py` pins no CSV set and reads
only `Cancer_JP_S`; its absence tests (`limit`, `exhaust`, `maturity`, `180`,
`policy_term`) read S alone, but a copy in the SEC module binds the new names.

#### Measurements

On the shared 4-CPU Linux machine, modelx 0.33.0, pandas 3.0.5, Python 3.13, on scratch
copies of `products/cancer/` (nothing under `lifelib/` was written).
- *Sweep.* A model read in 0.38 s ran all eight points through `result_cf()` (17 columns),
  `result_pols()` (16) and the seven checks in 12.95 s, every check True, 32,869 to 75,890
  cache entries a point. Frames, each `t = 0 .. proj_len() − 1`: 924, 1,008, 804, 708,
  1,164, 504, 888 and 744 rows on points 1 to 8.
- *Cold depths*, modelx's stack trace on a model just read: `net_cf(proj_len() − 1)` runs
  `proj_len()` + 9 on the eight points and on two scratch points at the longest cover
  (female, 20, the composite and the no-waiver design): 933 on point 1, 1,197 at 1,188
  months. The deepest chain is `pols_open`, `pols_locked` on the no-waiver points. 26 heads
  called cold alone on points 1 and 10 run 4 to 9 beyond their months; `unlock(T)` runs 17
  fewer, its first read `trig(T − 24)`.
- *The restatement S allows*, point 1 as a new point at its attained age, Σ `net_cf` over
  the remaining frame per policy in force at `d`, in yen:

  | d | diagnosed | S from issue | restated | restated, no outset strain |
  |---|---|---|---|---|
  | 12 | 0.11 % | 106,527 | 37,055 | 111,055 |
  | 27 | 0.29 % | 77,393 | 20,071 | 94,071 |
  | 60 | 0.64 % | 4,094 | −35,347 | 38,653 |
  | 120 | 1.70 % | −141,022 | −127,497 | −53,497 |
  | 240 | 5.35 % | −466,626 | −322,876 | −248,876 |
  | 300 | 8.44 % | −587,280 | −400,217 | −326,217 |

  Remaining claims 6.4 to 31.6 % low, the first year's 35.9 to 63.2 %; premiums 4.5 to
  15.8 % low; `pols_if` 2.2 to 5.9 % low after 12 months and 4.7 to 15.4 % after 60.
- *The prototype.* A scratch copy of S keeps the policy clock, keys `Projection` by
  `(point_id, d)` and bases its eight recursions at `d` on the opening state above, with
  `unlock` and the cycle check reading the pipeline and any read before `d` raising. It was
  spliced against S from issue on 714 rows: ten points (the eight and the two at the
  longest cover) at 33 to 36 months each, under the shipped References and under a set
  with λ = 0.30, ρ = 5 %, `void_adjust`, `net_of_cancer`, the stay gradient, an age offset
  of 0.5, a diagnosed lapse factor of 1.5 and `adv_cap` ¥150,000. Compared in every month
  from `d` to the frame's end: 28 value cells, the nine kinds and the total, `unlock`, and
  the six residuals. Off point 4, every value cell agreed to 1.8e-13 relative under the
  shipped References and 1.6e-12 under the switched set (`net_cf` of point 2 at month 901).
  On point 4 every other cell agreed to 5.6e-14; its draw past the cap, 0 on one side
  where the other holds a few ulps, agreed within 1.1e-14 months and its claim within
  2.1e-11 yen. Residuals agreed within 1.0e-14 absolute, and `insitu_used`, from its `1 − Z`
  base, within 3.3e-11 relative. No read fell before `d`. One process took 1,847 s at a
  peak of 1,025 MiB.
- *Malformed inputs*, 31 cases on one point each. Silent, every check passing: as *S's own
  defects* and *C*'s bounds list. Loud: a blank lapse, survival or incidence rate, or a NaN
  inflation (NaN in the frame, checks failing); text (`ValueError`); a lapse rate of 1.5
  (`TypeError`); a cycle of 0 or −24 (`DeepReferenceError` at 100,000); a negative
  incidence or cap, or a diagnosed lapse factor of 200 (the cap checks fail); and issue age
  76 (refused by name).
- *The claims total* over the 6,744 committed months: non-zero kinds 0 in 112 months, 3 in
  8, 4 in 214, 5 in 3, 6 in 910, 7 in 4,768, 8 in 729; left to right differs from `sum` in
  2,631.
- *Caps reached on the shipped points:* mortality at the terminal age on all eight; the sex
  clamp from the 100+ band on all eight; the treatment cap on point 4 alone (from 275, the
  draw 0 from 481); V at most ¥299,764, M at most 49.96 months elsewhere.
- *Names:* 62 strings, 7 files, 0 hits.

#### Record — M11, done 2026-12-07

Built in three commits on `jp-sec/third`, as J2 and §7 ask: `Cancer_JP_S` copied with only
`_name` changed (`81b1538`), the enhancement (`ceef51d`), and the Phase 1 fingerprint
frozen alone (`a29fcbf`). The branch was fast-forwarded to `claude/sharp-galileo-4xqc1l` at
`6b30a2a`, Term's pool step, before the copy, and the three were built, gated and reviewed
on it, as `166b2fd`, `c6d48b1` and `4626579`. The base moved after the gate, to `39f9dbc`,
M5's E step, whose review decided five items for every later step. As the coordinator
directed, the rework rebased the three onto it, the enhancement's two conflicts,
`tests.yml`'s `sec_jp` list and jplib's `index.md`, each taking the union in registry
order, and added two commits on `a29fcbf`, which answer the review's thirteen findings and
M5's five items (*Review and rework*) and move no number. One agent built it,
`Medical_JP_SEC` its chassis, injecting 86 faults, 84 caught by the default run, one
equivalent and one missed, and the rework 23 more, each caught (*Faults*). The five landed
as built, by fast-forward.

| Step | Commits |
|---|---|
| The copy | `81b1538` (first `166b2fd`) |
| The enhancement | `ceef51d` (first `c6d48b1`) |
| The fingerprint | `a29fcbf` (first `4626579`) |
| The review's rework: the refusals, the draws and what the tests hold | `570498d` |
| Its memory and J6: the module's classes and the default run's cores | `7471cde` |

**What exists now.**
- *`Cancer_JP_SEC` at stage E.*
  - `Projection` keeps all 98 of `Cancer_JP_S`'s cells: 7 unchanged, 29 with a new
    docstring only, and 62 rewritten. It drops none. It adds 27:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `is_active` and `end_mth`, S's frame from issue, and `pols_new_biz`;
    - the opening state's ten accessors, `pols_healthy_init` to `premium_factor_init`, the
      pipeline's `pols_locked_init(lag)` among them;
    - the three states and the month's five transitions as count-free shares,
      `pols_healthy_frac`, `pols_locked_frac`, `pols_open_frac`, `diag_first_frac`,
      `diag_rep_frac`, `trig_frac`, `insitu_ev_frac` and `unlock_frac`, each of S's counts
      now `policy_count()` times its share;
    - `cohort_frac(t)`, the issued cohort's never-diagnosed share in force, a chain of its
      own holding no count (§4, *Settled by Term's E step*);
    - `adv_cap_eff()`, the cap the 先進医療 ledger draws on: the ledger itself once the
      rider is flagged exhausted, `adv_cap` otherwise.
  - Four lower-case int References hold the contract's bounds, read by `proj_len()`'s
    refusals alone: `issue_age_min` 20, `issue_age_max` 75, `omega_age_max` 118, the
    terminal-age bound §4 asks Cancer to set at this step, and `cycle_months_max` 24, the
    pipeline's width. Four References S ships as ints ship as floats, each refused where
    it is read when not whole (M2's classification): `omega_age_male` 116.0,
    `omega_age_female` 118.0, `comm_renewal_start` 12.0 and `renewal_months` 120.0.
  - `proj_len()` refuses, naming the point, in this order: first, on every point, each
    Reference any point reads, every point or some, that is not a finite number, each
    bound of the contract and each terminal age not whole, and each Reference every point
    reads outside its domain, NaN and both infinities among it; a point the contract does
    not issue (an issue age outside 20 to 75, a terminal age of the point's sex past
    `omega_age_max`, past the mortality table's last age for the sex or below the issue
    age, a cycle outside 1 to `cycle_months_max`, a 65歳払済 point issued at 65 or later);
    a point past cover; a pipeline that does not hold exactly the lags the point reads; a
    Reference outside its range on the points that read it; a ledger opened past its cap
    by more than half what its check allows; a diagnosed lapse loading under which a
    month's lapse could pass 1; and a loading under which a month's incidence, or its
    in-situ rate, could, each path bounded in its cell's own order (*Departures*).
  - `Data` keeps S's eight cells and adds thirteen: the pipeline's `locked_pipeline` and
    `locked_pipeline_count`; nine checkers that hold a table before a value of it is read,
    `mort_age_first`, `mort_age_last`, `lapse_last_year`, `inc_band_first`,
    `inc_band_last`, `sex_factor_age_first`, `sex_factor_age_last`, `survival_rates` and
    `hosp_stay_rows`; and the loadings' bounds, `inc_rate_max`, the larger sex limb's
    largest rate, and `lapse_rate_mth_max`. It reads `model_point_table_sec.csv` and,
    through `locked_pipeline_file`, `locked_pipeline_sec.csv`, and holds
    `future_horizon_mth`, 120, and `state_sum_tol`, 1e-10, each refused when not finite.
    `model_point_table` checks 14 rules, each naming the points at fault, and
    `locked_pipeline` 7, naming the lines.
- *The opening state* (D6), nine scalar columns and a companion, each documented in
  `model-sec.md`: S's state entering month `d`, before any month-`d` event.
  - `pols_healthy_init` and `pols_open_init`, the never-diagnosed share and the diagnosed
    share out of its cycle, of the count in force; the locked share is what the pipeline
    holds, and the three sum to 1 within `state_sum_tol`.
  - *The pipeline, the crux* (§6.7): `locked_pipeline_sec.csv`, keyed `(point_id, lag)`,
    `pols_locked_init` for each lag 1 to `min(C − 1, d − W)`, S's `trig(d − lag)` carried
    to `d` on S's own `surv_canc` over S's `pols_if(d)`, 331 rows; the cohort at `lag`
    unlocks at `t = C − lag`.
  - `insitu_avail_init` per never-diagnosed policy; `treat_months_init` and
    `adv_paid_init` per diagnosed policy, with `adv_capped_init` beside the 先進医療
    ledger, `CI_UK_SEC`'s template for a value standing for an event (M9's *Carried*).
  - `lapse_cum_init` and `cohort_frac_init`, shares of the issued cohort, the lapsed share
    adding the cohort's share's own lapses, as `Term_UK_SEC` carries its lapse ratio.
  - `premium_factor_init`, the 定期 repricing the renewals before the valuation instant
    have given, S's `premium_factor(d − 1)`.
- *`model_point_table_sec.csv`*, 25 rows generated from Cancer's `SecSpec`:
  - S's eight points as twins, every one new business;
  - twelve derived at the shipped References: the anchor cell at 12, its pipeline nine
    lags deep; at 27, `C + W`, the pipeline full and its first cohort unlocked at the
    valuation instant; at 51, `W + 2C`, the first repeat's cohort unlocking; the oldest
    point at 2, inside its waiting period; the 定期 point at 120, its first renewal at
    `t = 0`; point 4 at 276, its 12-month treatment cap binding at `t = 0`, and at 481,
    past 100, where the female limb is 0 and its ledger is at the cap; the 65歳払済 points
    at their premium end, at 540 and 120; the no-waiver point at 60, its diagnosed lives
    lapsing and paying; the anchor at 720, the 100+ band, where the sex clamp binds; and at
    912, its mortality cap;
  - one future: the no-waiver point issued at `t = 13`;
  - four derived under References of their own (`derived_refs`, `source_refs`), each at a
    month where its path decides the cash flow, which C2 projects at the shipped
    References (M9's *Carried*): the anchor at 240 under `adv_freq` 12, its 先進医療 room
    binding at `t = 0` and reopening as first diagnoses dilute the ledger; the no-waiver
    point at 660 under the same, nobody newly diagnosed past 100, its room binding in
    every month in force; the same at 700, its ledger at the cap since 661 and flagged;
    and the 定期 point at 245 under `renew_reprice_rate` 0.05, its two renewals' 1.1025
    carried, the third at `t = 115`.
  - The names search finds none (*Gate*).
- *`tests/test_cancer_jp_sec.py`*, 64 tests in the settled forms, 794 cases:
  - T2 on a core of 18 splices and 5 futures and a full grid of 290 and 21 (`sec_full`),
    with three variants of S's points: a 12-month cycle, the disability trigger and
    repeats conditioned on treatment on 終身;
  - T3; the clock and recursion record; the cold-depth bound and the chain-refusal test on
    one set of cold calls; T4: the roll-forward, `result_pols` against S's, the count
    scaled by 2.5 with every switch on, and ten million policies;
  - T5: 77 malformed in-force rows, 16 malformed pipelines, 25 points the contract does not
    issue, 3 pipelines that do not hold their lags, 8 ledgers at or past a cap, 178
    Reference edges, `NONFINITE_DOMAINS`' 42 among them, 12 rider References off the
    rider, 61 unreadable table lines, the loadings one float past their edges, each path
    in its cell's order, and the incidence bound on a female limb that peaks, the reads
    below a table, float keys, the state tolerance, the horizon, every state S reaches, and
    the edges of the interface;
  - T6; the two clocks; the committed rows against S; six K14 tests worked by hand, five of
    them on rows read from S under References of their own (`TestHistory`); the validity
    adjustment, inflation, acquisition and renewal commission, the premium end; the
    claims' total in S's order on a row of the test's own making; the mortality cap and
    nine rows sending a NaN to a bound; the held test over every committed point; the
    outside-cover guards; the block, the extract and the runner; the docstring and RST
    tests; the tables read in place and in any row order; the core-reach test; C4's also;
    and C2's fingerprint.
  - The splice's models, the cold chains' calls, the malformed tables' model and the
    extract's folder are each scoped to the class of tests that reads them, which closes
    them and releases their points as it ends (*Measured*).
  - By default 395 pass and 399 skip; on the full grid 794 pass.
- *The rest:*
  - `run_sec.py`, Medical's runner for one point or `--block`, ASCII alone, keyed by
    `point_id` at E; for a point in force it prints the state it opens with. At E,
    `--cython` stops with `build_sec_cy.py`'s message that the model has no
    `sample_sec.py`.
  - `model-sec.md`, *In-Force Implementation Notes*, Medical's sections.
  - Cancer's `SecSpec` in `jp_sec_support.py`: its nine state extractors, the pipeline's
    builder `_cancer_pipeline`, twelve derived rows, four under References of their own,
    one future, and C4's also, `_cancer_c4_also`, the count at its four timings and the
    claims at their nine kinds in every month.
  - The registry entry, directly after `Cancer_JP_S`, stage `"E"`, with its `INPUT_FILES`.
  - The generated pages: `model-sec.md`'s stub, the model's three autodoc pages and the
    product's index.
  - jplib's `index.md`: Cancer's row names `Cancer_JP_S`, `Cancer_JP_SEC`, and the SEC
    paragraph a sentence.
  - The four conventions entries stay empty, each comment now saying why Cancer needs none:
    no `EXTRA_POINT_ASSERTIONS` (S has none); not in `CLOSING_POLS_IF` (BEF_DECR); no
    `TWIN_FLOORS` (its two sums, the claims' total and the cash flow residual's claims,
    are S's own `sum()` over the same terms, so at the shipped References its twins are
    S's floats in every cell on any Python, to the bit here, *Measured*; under
    `void_adjust` they part by ulps, which T2 holds, *Departures*); no `TWIN_FRAME_ENDS`
    (its frame ends at `end_mth()`).
  - The `sec_jp` job's modules, `[term_life, income_guarantee, whole_life, endowment,
    medical, cancer]`, the union the rebase took.

**Departures and precisions.**
- *No product rate is capped at 1; what would carry one past 1 is refused.* §6.7 says SEC
  caps each product rate `min(x, 1.0)`. It does not: M9's template (*Carried*: "a computed
  value S lets leave its range refused in `proj_len()` by a bound stated on the References
  and the tables") holds each by its inputs, so that no cap absorbs a wrong input without a
  word and the twins stay S's floats. `proj_len()` refuses the incidence loading where
  `Data.inc_rate_max()`, the larger sex limb's largest rate, times `1 + sel_lapse_lambda
  (1 − sel_lapse_ref)`, and then a twelfth, passes 1, and the in-situ path where
  `insitu_share` times that loaded rate, and then a twelfth, does: each path in its cell's
  own order, so that each bound is the largest value its cell can take, float for float.
  It refuses the diagnosed lapse where `lapse_canc_factor` × `Data.lapse_rate_mth_max()`
  passes 1, `rel_rate` outside 0 to 12, `treat_prob` outside 0 to 1 and, on a 先進医療
  point, `adv_freq` outside 0 to 12; `Data` refuses a table rate outside its range, a
  5-year survival ratio above 1 among them, where the excess hazard would be negative.
  Each loading's bound is held at its edge and one float past it, the edge found float by
  float: a largest lapse factor of 127.73969156628034 on the lapse table's
  0.007828420342483211; a `sel_lapse_lambda` of 333.81487231899115; and an `insitu_share`
  of 268.0518978551929, where the anchor twin's in-situ rate is the bound itself, and on a
  sex-factor table whose female limb peaks, where a bound on the male limb would admit a
  rate past 1. The mortality cap keeps S's `min(q, 1.0)`.
- *`unlock(0)` is 0 on a point in force.* S's state entering month `d` holds `unlock(d)`
  already (§6.7: a cycle ending at the valuation instant is open), so month 0's unlock
  would release that cohort twice; it is in `pols_open_init`. T2 compares `unlock` from
  `t = 1` on a row in force (`_unlock_steps`), and `insitu_used` by its increments from
  its `1 − insitu_avail_init()` base (`_insitu_steps`), as §6.7 asks.
- *A ledger past its cap is refused at half its check's tolerance in `proj_len()`, not by
  `Data`.* §6.7 has `Data` holding M to 0..K and V to 0..`adv_cap`. S reaches a ledger a
  few ulps past its cap with its checks passing (the every-state test), and the 先進医療
  cap is a Reference `Data` cannot read. So `Data` refuses a ledger below 0, and
  `proj_len()` one past its cap by more than half what `check_treat_cap` or
  `check_adv_cap` allows in the valuation month, where the draw is 0: `treat_months_init`
  above `treat_cap` by more than `roll_fwd_tol / 2`, and an unflagged `adv_paid_init`
  above `adv_cap` by more than `roll_fwd_tol` × `adv_cap` / 2. A flagged ledger draws on
  itself (`adv_cap_eff()`), so a cap lowered below it leaves the rider closed and its
  check closing, and is not refused. `LEDGER_CAPS` holds each refusal whole one float past
  its edge and each edge accepted, the cap written as an int printed as the compiled model
  will print it.
- *The other half is the rounding's.* A ledger past its cap draws nothing and moves only
  by its dilution, `(M + 0) c / (c + d)`, whose two roundings, the ratio at most 1, carry
  it up by at most 2⁻⁵² of itself a month: over the longest frame, 1,308 months, by at
  most 1,308 × 2⁻⁵² of the ledger, 3.5e-12 months on a 12-month cap and 1.7e-11 on a
  60-month one, under half the shipped tolerance on any `treat_cap` of 172 months or
  less, and 2.9e-13 of the 先進医療 cap, whatever the cap. So a ledger the frame accepts
  closes its check in every month, and `LEDGER_CAPS`' edge cases assert it over the
  whole frame. At the check's whole tolerance, as built, the treatment ledger at the edge,
  point 4 at 481 and K 12, failed `check_treat_cap` from `t = 8`, in 187 of its 227
  months, by up to 1.000124e-10 (*Review and rework*, item 1).
- *The 先進医療 draw at the cap is compared at three ulps of the cap a month.* S's ledger,
  held on counts, steps an ulp below the cap at S months 705, 748 and 782 of point 7
  under `adv_freq` 12 and draws an ulp's room there, 3.7e-9 yen per diagnosed life; this
  model's, held on shares, sits ulps above it, two by month 60 of point 24, and draws
  none. T2 holds `adv_pay` and `check_adv_cap_resid` at three ulps of the cap for each
  month compared (`ADV_AT_THE_CAP`), and the claims and the report it reaches at the
  residuals' floor, 8.4e-13 yen on point 24's count. Point 4's treatment draw past its cap
  is held absolutely, as §6.7 found it (within 1.1e-14 months and 2.1e-11 yen;
  `AT_THE_CAP`).
- *T4 closes the checks on ten million policies.* At a million the largest residual of
  `check_cancer_roll_fwd` and `check_cycle_ledger` on any committed point is 0.582 and
  0.546 of the unscaled tolerance, so a tolerance left unscaled would still pass; at ten
  million they reach 9.31 and 5.24, `check_pols_roll_fwd` 39.9 and `check_net_cf` 102,
  every check True with the scaled tolerances. By default it projects 7 rows, on the full
  grid all 25.
- *Lives at the end of cover under `net_of_cancer`.* S nets the terminal age's capped rate
  of cancer deaths after the cap, so under the splice's `net_of_cancer` the terminal rate
  is 0.72 a year and lives remain at the end of cover, in both models. The outside-cover
  scan leaves the counts at `t = proj_len()` unasked on the splice's future rows, and T3
  compares the last month's survivors with S's. At the shipped References every frame
  ends with nobody.
- *`cancer_death_share` is read only under `net_of_cancer`,* and its range, 0 to 1, is
  refused only there; not a finite number, it is refused first on every point, whatever
  the switch, as each Reference some points read is (*The W1 probe*).
- *A NaN room is the draw.* S draws `min(p, max(0, K − M))`. This model writes the room
  value first, `max(K − M, 0.0)`, and draws the room itself where it is NaN, else S's
  `min(p, room)`, in `paid_months` and `adv_pay`: `min(p, nan)` is `p`, which would pay a
  NaN ledger in full, and the room written first, `min(room, p)`, would part from S in a
  zero's sign at `adv_cap` 0 with `adv_sev` −0.0, both accepted, 12,079 values on the
  twins (the review). So each draw is S's float wherever the room is a number, and a NaN
  ledger draws NaN and fails its check; each is held by a row of `NAN_BOUNDS` setting its
  ledger NaN in month 4.
- *The twins are S's floats at the shipped References.* With `void_adjust` on they part
  from S from month 3 by an ulp in `lapse_cum`, which this model adds on the cohort's
  share where S adds its counts over `pols_if_init()`: at most 1.2e-15 of a cell,
  `net_cf` 4.5e-13 by cancellation (the review), which T2's 1e-9 holds. T1 runs at the
  shipped References, and the conventions' comment says so.
- *One count issued* (§4). The pipeline is one column, a share of the count in force, so
  the rule's pair does not arise. The one pair that describes the same lives twice,
  `pols_healthy_init` of the count in force and `cohort_frac_init` of the count issued,
  gives one count issued between them, which no formula reads; `Data` holds the
  cohort's two shares, lapsed and in force, to a sum of 1 or less.
- *Out-of-order tables* (§4). `Data` checks every table's keys as a set, so it accepts its
  rows in any order, and the model reads each row by its key, the stay band sorted as S
  sorts it: `test_every_table_reads_the_same_in_any_row_order` reads the six tables, the
  model point table and the pipeline reversed, under the stay gradient and a mortality
  offset of 0.5, against the committed order.
- *Labels, not positions* (§4). Every refusal naming a point is held on an extract
  labelled 125 down to 101, T5's malformed-table and pipeline fixtures among them.
- *The default run's cores, for J6.* T2's core is 18 splices and 5 futures (27 splices
  before the last trim), the splice's S points swept as its cases first need them, nine
  of the eleven by default (`_swept`); each test that projects committed rows or Reference
  edges one at a time runs a named core by default and the rest on the full grid: the
  count scaled on six rows and two under References of their own (four before), ten
  million on seven, the committed rows' comparison with S on every row but three of the
  four under References of their own, C4's also on six, the every-state test's capped set
  on S point 7 (`CAPPED_CORE`), the held test on inflation at NaN, the domains' accepted
  cases on one edge of each twin (`DOMAIN_CORE`), `NONFINITE_DOMAINS` one value of each
  Reference (`NONFINITE_CORE`), the rider References off the rider one value each, the
  cold calls on two of the four longest rows (`COLD_CORE`), the runner's `--block` on
  four rows, a twin, a derived row, the future row and a row read under References of its
  own (`BLOCK_CORE`), and the seven checks' NaN residuals on six rows of every kind
  (`NAN_RESID_CORE`). The default run stands past J6 (*Measured*).
- *The 先進医療 References off the rider* (M10's *Carried*). A point without the rider
  still reads `adv_cap` in its ledger's residual, `max(V + f pay − LV, 0)` with `V` and
  `pay` 0, and the frequency, the top-up's rate and its cap in its draws, times 0. So
  `adv_cap` and `adv_topup_cap` are held to finite numbers, 0 or more, and `adv_freq` and
  `adv_topup_rate` to finite numbers, on every point, their ranges on the points with the
  rider: a cap of −1, which would make that residual 1 and fail the check on a point the
  frame accepts, as M10 found on Medical, is refused on every point. `OFF_THE_RIDER` holds
  each not finite on a point without the rider.
- *The tolerances* (§4). Every count a check's residual carries is `policy_count()` times a
  share, the future point's issue among them, so the count checks' `max(policy_count(), 1)`
  counts every count their terms carry; `check_net_cf` scales by the premium too, and the
  two cap checks by their caps, as S's do.
- *Whole messages* (§4). Every refusal is asserted whole, its point's label before it, each
  bound's message with a case of the bound written as a whole float, which prints as the
  compiled model will print it.
- *The deepest chain, on the longest frame* (§4). The cold-depth and chain-refusal tests
  run the two designs, the composite and the no-waiver, issued to a female at 20 with
  both riders and every switch that ships off on, now and 120 months on: 1,188 and 1,308
  months, the longest frames `proj_len()` admits. The 定期 chassis frames as far, its
  repricing a closed form that lengthens no chain. By default two of the four rows
  (`COLD_CORE`), the composite now and the no-waiver design 120 months on.
- *The terminal age* (§4). `omega_age_max`, 118, bounds the two terminal-age References and
  the mortality table's last age for the point's sex, each refused by name above it, so no
  input lengthens cover past age 119.

**The W1 probe** (§4, *Decided at the reviews of M10, M4 and Term's pool*, its first item).
Each Reference at NaN, +inf and −inf on a model read for the setting, the 25 committed
points projected and their reports and checks read, on the final tree's model: the 40
References of `Projection` and `Data`'s two numbers, 126 settings, by a script of the
builder's after Medical's, in 15 min 6 s (905.7 s wall), its peak 259 MiB, where the
build's took 23 min 48 s, projecting each point that did not read one of the seven.
"Refused by name" is a refusal naming the point by its label first, then the Reference,
its domain, quoted here, and the value, `Data`'s naming the Reference alone; "fails",
projected with some check False; "unchanged", every check True and both reports the
shipped model's bit for bit. A number alone counts points; "points" names them by
`point_id`. Every Reference gave the same outcome at all three values:

| Reference | NaN | +inf | −inf |
|---|---|---|---|
| `issue_age_min`, `issue_age_max`, `omega_age_max` | refused by name, all 25, "must be a whole number of years" | the same | the same |
| `cycle_months_max` | refused by name, all 25, "must be a whole number of months" | the same | the same |
| `omega_age_male`, `omega_age_female` | refused by name, all 25, "must be a whole number of years, 0 or more" | the same | the same |
| `mort_be_factor`, `insitu_share`, `hosp_rate`, `surg_per_hosp`, `surg_per_insitu`, `outp_days`, `adv_cap`, `adv_topup_cap`, `sel_lapse_lambda` | refused by name, all 25, "must be a finite number, 0 or more" | the same | the same |
| `mort_age_offset`, `treat_prob`, `sel_lapse_ref` | refused by name, all 25, "must be a number from 0 to 1" | the same | the same |
| `net_of_cancer`, `hosp_age_gradient`, `void_adjust` | refused by name, all 25, "must be True or False, or 0 or 1" | the same | the same |
| `cancer_death_share`, `adv_freq`, `adv_sev`, `adv_topup_rate`, `disch_mult`, `disch_qual_share`, `lapse_canc_factor`, `renew_reprice_rate`, `renewal_months`, `roll_fwd_tol` | refused by name, all 25, "must be a finite number" | the same | the same |
| `rel_rate` | refused by name, all 25, "must be a number from 0 to 12" | the same | the same |
| `expense_acq`, `expense_maint`, `expense_claim_diag`, `expense_claim_hosp`, `comm_init_rate`, `comm_renewal_rate` | fail `check_net_cf`, all 25 | the same | the same |
| `inflation_rate` | fails `check_net_cf`, 24; unchanged, point 20 | the same | the same |
| `comm_renewal_start` | refused by name, all 25, "must be a whole number of months, 0 or more" | the same | the same |
| `Data.future_horizon_mth` | refused by `Data`, by name, all 25, "must be a finite number of months" | the same | the same |
| `Data.state_sum_tol` | refused by `Data`, by name, all 25, "must be a finite number" | the same | the same |

No value is read silently, and none raises without naming its point or Reference. Of the
40, 33 are refused on every point: the four bounds, the two terminal ages, `roll_fwd_tol`
and the seven some points read, not finite (`NONFINITE_DOMAINS`), and the 19 other
References every point reads, each outside its domain (`DOMAINS`, and the rider's four off
the rider `OFF_THE_RIDER`). At the build the seven were refused on the points that read
them and changed no number on the rest: `adv_sev` on the 22 with the 先進医療 rider, the
discharge rider's two on points 8 and 17, `lapse_canc_factor` on the five whose waiver
does not fire on diagnosis, and the 定期 repricing's two on points 3, 13 and 25; and
`cancer_death_share`, read only under `net_of_cancer`, which ships off, on none. Each is
now refused first, its range staying on the points that read it (*Against Decided at the
review of M5*, item 1). The four expenses and the two commission rates fail `check_net_cf`
on every point, and the inflation on every point but 20, whose frame ends before the
valuation date's first anniversary, NaN to the power 0 being 1: `HELD_NONFINITE`, which
the held test holds on every committed point, as at the build. `Data` refuses its two
not finite, by name.

**Measured.**
On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy
2.5.3, beside the other streams' runs; each peak is `wait4`'s of the largest process, in
MiB, by a script of the builder's. The module's runs, the suite, the generator and
`doccheck.py` are the rework's gate, on the final tree, `7471cde`, one at a time; the W1
probe, the cold depths, the twins and the ratios at ten million ran on it after the gate:
- *J6, standing past it.* The module without the compile tests, by default, measured
  alone: 395 passed and 399 skipped, in 7 min 26 s (445.7 s; 458.1 s wall), its peak
  3,881 MiB, the 1-minute load 0.54 to 1.00. At the build, on `4626579`, 393 passed and
  378 skipped in 7 min 46 s (465.5 s; 476.5 s wall), its peak 4,395 MiB; the review
  measured 441.2 s and 4,397 MiB; the rework's first commit, its tests before the
  classes and the cores, 395 passed and 392 skipped in 471.2 s, its peak 4,745 MiB.
  - Where it goes, by pytest's durations: 97.3 s of fixtures, the committed model's
    sweep of its 25 points 39.4 s, the cold chains' calls 18.4 s, the splice's models
    15.0 s, S's sweep of its eight 13.5 s, `TestHistory`'s models 9.8 s; 13.5 s of
    teardowns, 7.6 of them the module's end; and 333.5 s of calls, the largest T2's 18
    splices, 38.6 s with the nine S points they sweep, the 33 Reference edges, 32.7 s, the
    held test, 28.5 s, the count scaled on eight rows, 25.4 s, `TestHistory`'s five,
    17.0 s, the five unreadable tables, 16.2 s, the every-state test, 14.8 s, T3's five
    futures, 14.4 s, the committed rows against S, 14.3 s, and ten million, 11.4 s. The
    review's two cuts took the runner's block from 30.1 s to 8.2 s and the seven NaN
    residuals from 19.6 s to 4.4 s, and the history read by value, `TestHistory` with its
    models, takes 29.2 s.
  - Why it stands past J6: about 185 s of it is what the default run must hold on every
    commit, as decided: the committed sweep, which the fingerprint and most tests read,
    S's sweep, the splice and T2's core at the reach its test asserts, the cold chains,
    the held test over every committed point and the history read by value, each with its
    fixture. The cuts that would keep every kind of case, each moving cases to the full
    grid, save about 70 s and leave about 375 s: the edges to one a Reference, about 15 s;
    the count scaled on one row, about 20 s; the unreadable tables, T3 and the committed
    rows on fewer cases, about 22 s; ten million and the guarded scan on fewer rows, about
    10 s. Each weakens what the default run asserts on every commit. Five minutes would
    take the held test or T2's core with them, or the committed sweep, which most tests
    share: a kind of case dropped. So the module stands past J6, as the coordinator
    decided at the review.
  - *The peak*, by a profile of the builder's, the default run again with each test's
    resident size and peak recorded, 419.3 s: the splice's class peaks at 2,247 MiB and
    closes its models, the committed model's sweep then takes the module to 2,925 MiB, and
    the peak, 3,880 MiB, comes in `TestHistory`, whose S under References of its own and SEC
    rows stand on the committed model and S, which the module holds swept throughout; its
    class closing, the module ends at 3,172 MiB. Before the classes the splice's models
    stood beside the rest to the module's end.
- *The full grid*, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`: 794 passed in 33 min
  0 s (1,980.5 s; 1,993.8 s wall), its peak 3,885 MiB, the load 0.85 to 1.29. At the
  build, 771 passed in 31 min 27 s (1,886.8 s; 1,898.3 s wall), its peak 4,609 MiB. Both
  runs warn 241 times, and the default run once, from the NaN-residual test, each numpy's
  "invalid value encountered in scalar subtract" at a formula's line 14, as at the build.
- jplib's suite without the SEC modules, the conventions with `Cancer_JP_SEC` registered
  among it: 1,418 passed, 15 skipped and 13 deselected, in 12 min 51 s (771.3 s; 774.6 s
  wall), its peak 3,249 MiB, the load 1.00 to 1.03. At the build, on `6b30a2a`, 1,382
  passed and 14 skipped in 744.7 s, its peak 2,926 MiB; the 37 cases more are the
  conventions' for `Endowment_JP_SEC`, which the base registers since, as collected.
- `doccheck.py`, 573 pages and 0 warnings or errors, in 4 min 6 s (245.9 s wall), its
  peak 1,531 MiB; at the build 569 pages in 235.7 s, the four more `Endowment_JP_SEC`'s,
  on the base since.
- The generator makes the table and the pipeline, `--check` at the gate in 14.1 s, its
  peak 580 MiB; the fingerprint, frozen at the build in 34.5 s, its peak 1,715 MiB, is not
  refrozen, and `--check` reproduces it in 34.4 s, its peak 1,706 MiB.
- *Cold depths*, by a script of the builder's on the cold-depth test's four rows, every
  rider and switch on: a cold `net_cf` runs 1,199 deep, 1,187 months of chain and 12
  cells beyond it, on each of the four, now and 120 months on, the composite and the
  no-waiver design alike; the count's head, `pols_if_at` at `BEF_NB`, 10 beyond; the
  locked share and both ledgers 9; the never-diagnosed share, the in-situ allowance and
  its use 7; the open share, the cohort's share and the lapsed share 5. All are inside
  `CHAIN_OVERHEAD`'s 16. `Cancer_JP_S`'s cold `net_cf` runs `proj_len()` + 9 (§6.7), 1,197
  at 1,188 months. Each head recurses through its own chain and those it reads: the
  treatment and 先進医療 ledgers through the locked share, the in-situ use through the
  allowance and the never-diagnosed share, the lapsed share through the cohort's, and
  `net_cf` through the states, the transitions, the ledgers and the claims. The script
  took 39.3 s, its peak 180 MiB, each depth the build's.
- *The twins*, by a script of the builder's: every cell `Cancer_JP_S` caches on its eight
  points after its sweep, inside the frame, `result_pols` and T1's exemptions aside, against
  this model's at the same arguments: 439,672 values, none unequal at rtol 0 and atol 0
  and none apart in its bits or its type, as at the build. 31.8 s, its peak 366 MiB.
- *Ten million*: the residuals' ratios to the unscaled tolerance (*Departures*), on every
  committed point, by a script of the builder's: at a million `check_cancer_roll_fwd` at
  most 0.582 and `check_cycle_ledger` 0.546; at ten million 9.31 and 5.24,
  `check_pols_roll_fwd` 39.9 and `check_net_cf` 102, every check True, each ratio on each
  point the build's. 37.0 s and 34.9 s, its peak 251 MiB.

**Gate.** Every item of the brief's, on the final tree, `7471cde`, the five commits on
`39f9dbc`, which the base still is: `git merge-base --is-ancestor` finds the branch up to
date. One run of the builder's at a time:
- the module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, the conventions with `Cancer_JP_SEC` registered among it, as
  *Measured*, all passing;
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `Medical_JP_SEC` and
  `Cancer_JP_SEC`: each "the generated files are current" and "reproduces its
  fingerprint"; nothing refrozen;
- `check_sec_harness.py`: 149 statements compared, jplib's 77 and 56 set aside and
  uklib's 77 and 76, the six more than the build's 50 `Endowment_JP_SEC`'s, on the base
  since: its own copy sets aside 46 where `6b30a2a`'s set aside 40, and the build's ten
  are the same entries, no line of the base's changed;
- `doccheck.py`, 573 pages, 0 warnings or errors; `gen_scaffolding.py
  lifelib/libraries/jplib --dry-run`, 0 files; `md_lint.py` over jplib, 0 in total;
- no CSV changed, so no names search was due: Cancer's two are the build's blob for blob,
  and the module writes CSVs only into temporary directories.
- At landing, `7471cde` fast-forwarded onto `claude/sharp-galileo-4xqc1l` from `39f9dbc`:
  `check_sec_harness.py`, 149 statements compared, 77 and 56 set aside;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the six jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0;
  `gen_scaffolding.py --dry-run` 0 files; jplib's tests collected, 5,347; the module by
  default, 395 passed and 399 skipped, in 448.8 s (462 s wall); `doccheck.py` 573 pages, 0
  warnings or errors, in 243 s; the two CSVs, new to the branch, searched
  case-insensitively, NFKC-folded, for the eight firms `sources.md` cites, seven carriers
  and a distributor, and their products, documents and hosts, 70 terms, no hit; each
  commit's trailers present.

At the build the same gate passed on `4626579`, the three commits on `6b30a2a`, with the
five SEC models then registered, the harness 149 statements compared, 77 and 50 set aside,
and uklib's 77 and 76; and the names search on the two CSVs, as CLAUDE.md asks,
case-insensitive after NFKC, for 200 terms: every publisher, short name, product, host,
file stem and document code `cancer/sources.md` cites, Japanese and romanized, and the
carriers' and distributors' names written by hand. No hit in `model_point_table_sec.csv`;
in `locked_pipeline_sec.csv` one, "2023", the digits of `3.1772023985184489e-04`, a share,
not a name. Both files are ASCII.

**Faults.**
At the build each fault was injected into a scratch copy of the built tree, jplib, the
workflow, `tools/` and the requirements laid out as the repository holds them, one at a
time, by a script of the builder's, and each run held to the test meant to catch it, on
the default grid: 86
were injected, in 63 min (3,779.1 s wall), its peak 3,331 MiB, and 84 are caught by
default: 82 by the test listed for them; one by the two tests that hold its check on the
future point, where the one listed reads the counts alone; and one as meant, its listed
form moving nothing. One is equivalent, and one was missed, a gap the rework closed. The
two, run again, took 87.8 s in all, its peak 1,802 MiB. The review's faults and the
rework's 23 follow the build's.
- *The clocks and counts* (10): the policy clock without its opening months and
  `pols_if_init` the count on new business, by the two clocks' test; new business at
  `t == 0`, by the acquisition test; `BEF_NB` without the void share, by the validity
  adjustment's; the diagnosed roll-forward's and the cycle ledger's tolerances unscaled,
  each seen only at ten million policies, by T4's ten million; the waiting period and the
  lapse table's policy year on `t`, by the committed rows' comparison; `unlock` not scaled
  by the count, by the scaling test. The roll-forward residual reading `pols_if(t + 1)`
  passed the count's roll-forward test it was listed under, which reads the counts and
  not the check: the two part only in the future point's issue month. It fails the
  conventions' sweep of every check on every point and T4's ten million, each at point
  21's `check_pols_roll_fwd`, so the default run catches it.
- *The opening state* (15): the never-diagnosed share based at 1, the open share at 0;
  the pipeline left out of the locked share, an in-force cohort never unlocking,
  unlocking a month late or carried from month 1, the pipeline read at the cycle's lag;
  the in-situ allowance based at 1; each ledger based at 0, and the 先進医療 flag ignored;
  the lapse ratio based at 0 and the cohort's share at 1; the repricing based at 1 and its
  renewals counted from issue. Each is caught by its K14 test.
- *The contract's events* (6): the premium end at `t`'s age; renewal commission from
  `t = 12`; acquisition on the count at `t = 0`; inflation from issue; the validity
  adjustment on a point in force; the attained age on `t`. Each is caught by its test.
- *S's formulas* (8): repeats conditioned the other way, the female limb the male, and
  diagnosed lives lapsing under the waiver, each caught by T1; the mortality not net of
  cancer deaths, by T2 under the splice's References; the treatment and 先進医療 ledgers
  undiluted, the in-situ use not per never-diagnosed policy, and the cycle ledger's
  residual without the pipeline, by their K14 tests or the committed rows' comparison.
- *NaN* (5): the mortality cap, the loading's `max`, the treatment draw's `min`, the
  reimbursement's `min` and the top-up's `min`, each with its bound first, each caught by
  its row of the NaN test.
- *Outside cover* (4): the lapse table and a band read before issue, and the count after
  decrements past cover, by the guarded scan; the diagnosed survival read outside cover,
  by T3.
- *The frame's refusals* (11): an issue age past `issue_age_max`; a 65歳払済 point issued at
  65; a point past cover; a treatment ledger an ulp past its cap refused, and one past it
  by ten tolerances let through; a flagged 先進医療 ledger held to `adv_cap`; a cycle past
  `cycle_months_max`; the diagnosed lapse loading and the incidence loading past 1 let
  through; a NaN `adv_cap`: each caught by its test. And the pipeline's last lag not
  held, which is equivalent: `Data` holds each lag once and none past its point's last,
  so a point holding as many lags as it reads holds its last, and `proj_len()`'s second
  condition, `top != lags`, decided nothing alone. The rework drops it (*Review and
  rework*, item 4).
- *W1, M22 and labels* (5): `omega_age_max`'s wholeness and `roll_fwd_tol`'s finiteness
  unchecked, each caught by its `NONFINITE_CORE` case; the inflation's NaN read as 0, by
  the held test; the inflation power's finite-base term dropped, by the overflow test's
  infinite base; `Data`'s cohort-sum rule naming its points by position, by the
  malformed-row test on the extract.
- *The chain* (2): a formatted refusal in the treatment ledger's recursion, by the
  chain-refusal test. And the never-diagnosed share reading the count, which as listed,
  the count read after the share's own recursion, is equivalent: the chain below is
  cached by the time the count is asked, so no call runs deeper. Written with the count
  read first, four cells a month, `net_cf` runs 4,759 deep at 1,188 months, and the
  cold-depth test catches it.
- *`Data`* (9): the 先進医療 flag without the rider; a state on new business; the lapse
  ratio and the cohort's share summing past 1; a repricing on the 終身 chassis; a negative
  treatment ledger; the pipeline's state sum at ten tolerances; a lag one past its
  point's; the horizon a month late: each caught by its test. And the open share's rule
  narrowed to `duration_mth` below `cycle_months` alone, missed: T5's case writes the
  share at 12 months, below the cycle too, so no case sat in the three months from `C`
  to `C + W`, where the rule binds alone. The rework's case at `C + W − 1` catches it
  (M01, below).
- *The generator* (4): the never-diagnosed share over the issued cohort; a locked cohort
  carried a month short; the 先進医療 flag never set, each caught by T6. And the repricing
  read at the valuation month, caught by T2 at the 定期 point's first renewal: the
  committed rows cannot show it, the factor the same a month apart at the shipped rate of
  0 and at 245 under 0.05.
- *Rows out of order* (2): the stay band read in the file's order, and the lapse year read
  by position; each caught by the order test.
- *The runner* (3): a character that is not ASCII, the issue age for the attained age, the
  block's yearly count summed. *The docstrings* (2): the symbol map without `t_entry`, and
  a table row run into a column's gap. Each is caught by its test.

*The review's faults*, 28, injected at `4626579`: 23 caught by default, and five missed,
M01, M02, M20, M22 and M23, each answered by the rework (*Review and rework*).

*The rework's faults* (23), each injected into a scratch copy of the final tree in the
same way, by a script of the builder's, in 26 runs, three faults run twice: 9 min 55 s
(594.6 s wall), its peak 2,936 MiB. Every one is caught by default:
- *The review's misses* (5): M01, the open share's rule narrowed to the cycle, by
  `MALFORMED`'s case at `C + W − 1`; M20, the sex clamp bound first, and M22, the
  先進医療 residual's floor bound first, each by its row of `NAN_BOUNDS`; M23, the
  incidence bound on the male limb, by the female-limb test; and M21, the treatment
  residual's floor bound first, which the review's run caught, by the NaN-residual test
  still. M02, `top != lags` dropped, is no fault now, the rework dropping the condition.
- *The ledgers* (2): the treatment and the 先進医療 refusal at the check's whole
  tolerance, each by its `LEDGER_CAPS` case one float past half of it.
- *The incidence bound's order* (3): the in-situ path as `s × (loaded / 12)`, the
  incidence path as `r × (loading / 12)`, and the build's form, `max(s, 1)` times the
  incidence path: each by the loading test's edges.
- *The NaN rooms* (2): the treatment draw's and the reimbursement's room lost where it is
  NaN, each by its row of `NAN_BOUNDS`.
- *The seven* (8): each one's not-finite refusal dropped, and the seven's refusals moved
  after the issue age, each by its `NONFINITE_CORE` case.
- *The claims' order* (3): the kinds reversed, and the diagnosis kind moved last, each
  missed by what holds the committed points, T1, the fingerprint and the committed rows
  against S, all passing, and caught by the order test; and M41, the total as a
  left-to-right loop, caught by T1 and by the order test.

**Against *Decided at the review of M5*** (§4), which landed with the base's move to
`39f9dbc` after this step's gate. None was folded in before the review, each changing the
tree the gate ran on; the rework takes each up, on the rebased tree (*Review and rework*).
1. *A Reference any point reads, refused on every point when not a finite number.* Done.
   At the build 26 of the 40 were, in W1's shape, and seven were not: `adv_sev`, the
   discharge rider's two, `lapse_canc_factor` and the 定期 repricing's two were refused on
   the points that read them, 22, 2, 5 and 3, and changed no number on the rest; and
   `cancer_death_share`, read by every point under `net_of_cancer` and by none with the
   switch off, as it ships, was refused on none. Each now takes its not-finite refusal
   first in `proj_len()`, on every point, `cancer_death_share` whatever the switch, each
   range staying on the points that read it; `NONFINITE_DOMAINS` takes the seven, 21
   cases, 7 by default, each read with the issue age past its bound, so that the refusal
   is held first; and the W1 probe finds each refused by name on all 25 (*The W1
   probe*). The four expenses, the two commission rates and the inflation, which no point
   refuses, fail `check_net_cf` on every point they reach, as Endowment's do after its
   rework, held by the held test (`HELD_NONFINITE`); read as that rework reads the item,
   they stay so.
2. *History held where today's References would not rebuild it.* Done. Five K14 tests,
   `TestHistory`, read their rows from S under References of their own, `HISTORY_REFS`:
   `rel_rate` 0.3, `insitu_share` 0.5, `treat_prob` 0.11, `adv_freq` 12 and the loading
   0.3 from a reference lapse ratio of 0, by the generator, at the anchor at 27 and at
   51 and point 4 at 276; each projects at the shipped References, every check closing,
   and asserts each balance by value where the shipped References give another: the
   never-diagnosed, open and locked shares 0.997024, 0.000121 and 0.002855, where they
   give 0.997110, 0.000120 and 0.002770, and the 23 cohorts unlocking as S's; the
   allowance 0.998482, where they give 0.999640; the treatment ledger 11.945836 months of
   12, its draw at `t = 0` the room, 0.054164, where they give 11.947077; the 先進医療
   ledger ¥6,824,371.07, where they give a few thousand yen; and the lapsed share and the
   cohort's share 0.256706 and 0.734096, where they give 0.256726 and 0.734299. The 定期
   test reads S under `renew_reprice_rate` 0.05, as it did. Each balance written by hand
   stays, the flag among them.
3. *Each floor and cap of a value held by a row sending it a NaN.* Done. `NAN_BOUNDS` holds
   nine: the mortality cap, the loading's `max`, the three draws' `min`s, as at the build;
   the two rooms, each ledger set to NaN in month 4, where the draw must be NaN, which
   S's `min(p, room)` would lose, paying the draw in full, so each draw takes its room
   where it is NaN (*Departures*); the 先進医療 residual's floor, through `adv_freq` NaN
   on S point 1's twin, `check_adv_cap_resid(0)` NaN; and the sex clamp asked at NaN, its
   argument the only route, `Data` refusing a table holding one. The treatment residual's
   floor is held through `treat_prob` NaN by the NaN-residual test, as the review found.
4. *A compensated sum's order searched for on rows of the test's own making.* Done. On the
   committed points a left-to-right total parts from `sum()` in 6,251 months at the
   shipped References (the review), and fails T1; but the compensated sum's own order
   shows on none: the kinds reversed, or any one moved last, sum to the same bits in
   every month of all 25. A row of the test's own making shows it: the anchor cell valued
   at 27, read alone under `ORDER_REFS`, 897 months with every check closing, its
   diagnosis and 上皮内 claims a tie in one binade in month 0 and its treatment and
   outpatient claims each between a quarter and a half of the last bit of the tie's
   error, so that a compensated sum in another order rounds the tie the other way. The
   order test holds `claims(t)` to `sum()` in S's order there, by `float.hex`, in every
   month, and M12's Neumaier total is held on it.
5. *The longest frame counts a table carried past its shipped ages.* Met: `omega_age_max`,
   a Reference, bounds the term at 118, to which the female table ships, so
   `_longest_rows`' female rows issued at 20 run 1,188 and 1,308 months on the shipped
   tables, the longest `proj_len()` admits; and
   `test_no_frame_outruns_the_contract_s_longest_cover` carries the male table from its
   shipped 116 to 118, a male point then running the same 1,188 months.

**Carried into the C step and after.**
- *M12, §6.7's C list,* with what this step settles of it:
  - The arrays, each built from its table sorted by its key: the row-order test reads
    every table, the model point table and the pipeline reversed, so a C step that builds
    an array by row position fails it. The pipeline's companion `[idx, lag]` is
    `cycle_months_max`, 24, wide; `pols_locked_init(lag)` reads no lag outside 1 to
    `min(C − 1, d − W)`, so it reads no padding.
  - The two sums, the claims' total and the cash flow residual's claims, are S's own
    `sum()` at E, so at the shipped References the twins are S's floats on any Python
    (`TWIN_FLOORS`' comment). At C the total is R12's Neumaier loop, `sum()`'s result
    written out, held to S by `float.hex` on the committed points, with the 3.11 floors
    where a plain sum parts, and on the order test's row, where the compensated sum's
    order shows (*Against Decided at the review of M5*, item 4); C4 holds it to this
    model bit for bit.
  - The caches: `t` 0 to 1,309 as §6.7 sizes them, every frame ending by
    `omega_age_max + 1`. §6.7's bounds list is met at E: `proj_len()` refuses a cycle
    outside 1 to `cycle_months_max`, 65歳払済 at 65 or later, and `Data` a fractional issue
    age, cycle or wait, a negative wait or cap, and `insitu_pct` outside 0 to 1.
  - The rest of the list stands as §6.7 writes it: the decodes, the codes and the Python
    in the projection cells, each S's at E.
- *The stack* (M10's *Carried*). Cold at the longest frame a `net_cf` runs 1,199 deep, 12
  beyond its chain, the count's head 10. §6.7 put the compiled chain at about 280 KiB and
  planned the eight chains blocked by policy year in M10's `_py(y)` form; Medical's C
  step ran its deepest, 312 KiB, unblocked under the 1 MiB stack, by the coordinator's
  decision (*Record — M10*), so M12 measures before it blocks. A dispatched `cython_jp`
  run should show the stack test's bracket on Ubuntu's and Windows' legs before M12
  settles its chains, and the chains' overheads be measured again there:
  `CHAIN_OVERHEAD` bounds them at 16.
- *The refusals' messages print `float(x)`,* as the compiled model will hold each float
  Reference. The four int bounds it raises on as each is set not finite, and truncates
  when not whole, so the compiled refusal test splits those values off as `UNHELD`, as
  Term's did (*Record — Term's pool*).
- *T2's tolerances at the caps.* `ADV_AT_THE_CAP` and `AT_THE_CAP` hold the ledgers' draws
  at their caps against S; C4 compares the compiled model with this one bit for bit, so
  neither needs a tolerance there.
- *The ledgers' half tolerance at C.* The compiled refusals are this model's,
  `roll_fwd_tol / 2` and `roll_fwd_tol` × `adv_cap` / 2, and the drift bound holds the
  compiled ledger too, its dilution the same two roundings.
- *S's lives at the end of cover under `net_of_cancer`* (*Departures*). S nets the
  terminal age's capped rate after the cap, so lives remain when cover ends; this model
  copies it, as R1 asks, and the review carries it as S's defect, outside this step.
- *J6* (*Measured*): the default run stands past five minutes, as the coordinator decided
  at the review; a further cut would drop a kind of case.

**Review and rework.** The review, at `4626579`, re-ran the gate's tools and moved no
number: the twins against S in every cell S caches, 460,712 values bit for bit at the
shipped References and under `adv_freq` 12; the pipeline's 331 lines re-derived two ways,
within 6.6e-16; the splice on 35 rows of its own under three sets of References, every
cell S caches at 1e-9 relative, parting only where T2's tolerances at the caps hold; the
K14 flag worked by hand; a left-to-right claims' total failing T1; `ADV_AT_THE_CAP`'s
floor, sound and narrow; the bounds and the ledgers' refusals; and the lives left at the
end of cover under `net_of_cancer`, S's own; J6, 441.2 s by default (452.1 s wall), its
peak 4,397 MiB. It found thirteen findings, two in the numbers, and injected 28 faults: 23
caught by default and five missed, M01, M02, M20, M22 and M23. The coordinator decided
each, and the rework answers them in `570498d` (findings 1 to 8 and 11 to 13, and M5's five
items: the model's refusals and draws, `Data`, what the tests hold and the prose) and
`7471cde` (findings 9 and 10: the module's classes and the default run's cores), on
`a29fcbf`, the three rebased onto `39f9dbc` first. No number moved: the committed table
and pipeline are current, the fingerprint is reproduced, and the twins, T1 and the splice
hold as before.

1. *A ledger the frame accepts closes its check* (finding 1). Each ledger is refused past
   half its check's tolerance, `roll_fwd_tol / 2` and `roll_fwd_tol` × `adv_cap` / 2, the
   other half the dilution's rounding, at most 1,308 × 2⁻⁵² of the ledger over the
   longest frame, which `proj_len()`'s docstring and `model-sec.md` state with the bound
   on `treat_cap`, 172 months (*Departures*). The edge cases assert the check over the
   whole frame. `LEDGER_CAPS`' comment and this record say `t = 8`, where the build said
   month 137: at the whole tolerance the treatment ledger's edge failed from `t = 8`, in
   187 of its 227 months.
2. *The incidence bound, each path in its cell's order* (finding 2). `proj_len()` bounds
   the incidence path as `inc_rate_mth` takes it, `(r × sf) / 12`, and the in-situ path as
   `insitu_rate_mth` does, `(s × (r × sf)) / 12`, each refused in words of its own. The
   build's `r × sf / 12 × max(1, s)` admitted an `insitu_share` of 268.051897855193, where
   point 1's in-situ rate reached 1.0000000000000002; the edge is now 268.0518978551929,
   found float by float, where the anchor twin's in-situ rate is the bound itself, and
   one float above it every point is refused.
3. *The open share's rule between C and C + W* (finding 3). `MALFORMED` writes point 10,
   the anchor at 27, at 26 months, `C + W − 1`, with its open share, refused by name, and
   the interface's edges accept it at 27, `C + W`. M01 is caught.
4. *`top != lags`* (finding 4). Dropped, with `Data.locked_pipeline_last` and its autodoc
   line: `proj_len()` holds the count alone, which `Data`'s rules make whole, each lag
   whole, held once, and inside 1 to the point's `C − 1` and `d − W`, as the two
   docstrings say.
5. *The two floors* (finding 5). `NAN_BOUNDS` sends `adv_freq` NaN to the 先進医療
   residual's floor on S point 1's twin, `check_adv_cap_resid(0)` NaN, where the floor
   bound first gives 0, and asks `sex_factor(math.nan)`, the clamp's one route, `Data`
   refusing a table that holds a NaN. M20 and M22 are caught.
6. *The female limb* (finding 6). A test reads a sex-factor table with `f_male` reversed,
   so that the female limb peaks at the 95-99 band, 2 × 2,275.13 per 100,000, where the
   male limb's largest is 0.0107: `Data.inc_rate_max()` is the female limb's, and S point
   2's twin projects at the in-situ edge, its rate the bound, and is refused one float
   above it. M23 is caught.
7. *The draws' NaN room* (finding 7). `paid_months` and `adv_pay` draw their room where
   it is NaN, else S's `min(p, room)`, the form the review proposed (*Departures*): S's
   float wherever the room is a number, a zero's sign among them. Two rows of
   `NAN_BOUNDS` set each ledger NaN in month 4, and the draw and its claim must be NaN.
8. *The twins* (finding 8). The conventions' comment and this record say "at the shipped
   References", with `void_adjust`'s ulps, at most 1.2e-15 of a cell, which T2's 1e-9
   holds.
9. *Memory* (finding 9). The four are scoped to classes, each releasing its models'
   points as it closes them: `TestTheSplice`, first in the module, its models closed
   before the committed model is swept; `TestTheColdChains`; `TestMalformed`; and
   `TestOnTheExtract`. The committed model and S as shipped, which most tests read, stay
   the module's, each swept once, and no test releases their points, M4's lesson: a test
   that released a shared model would make a later one recompute it. The splice's S points
   are swept as its cases first need them. The default run peaks at 3,881 MiB, where it
   peaked at 4,395 at the build and at 4,745 on the rework's first commit (*Measured*).
10. *J6* (finding 10). The review's two cuts, the runner's `--block` on four rows by
    default and the NaN-residual test on six, each the whole table on the full grid, and
    the lazy splice S; every kind of case kept, the held test and T2's core whole. By
    default 395 pass and 399 skip in 7 min 26 s (445.7 s; 458.1 s wall), past five
    minutes: the module stands past J6, and *Measured* gives why and what a further cut
    would cost.
11. *The docstrings* (finding 11). `paid_months`' and `adv_pay`'s say what item 7's code
    does.
12. *`cancer_death_share`* (finding 12). Refused not finite first, on every point,
    whatever `net_of_cancer`, its range on the points that read it (*Against Decided at
    the review of M5*, item 1).
13. *The claims' total's order* (finding 13). Recorded: a left-to-right loop in place of
    `sum()` parts on every committed point and fails T1, so S's order was held at E on
    the twins, but no committed point shows the compensated sum's own order. Faults
    inside `sum()`, the kinds reversed and the diagnosis kind moved last, pass T1, the
    fingerprint and the committed rows against S, and the order test catches both, and
    M41, on its row (*Against Decided at the review of M5*, item 4). M12's Neumaier total
    is carried, held there.

*The rework's faults* are under *Faults*: 23, in 26 runs, each caught by default. *The
rework's gate* is under *Gate*, its figures under *Measured*, and the W1 probe's table is
the final tree's.

#### Record — M12, done 2026-12-08

Built in two commits on `jp-sec/third`, after the Phase 1 fingerprint, which M11 froze
before its C step, as J2 and §6.7 ask: the C step (`4e55cbe`) and its docs with C6
(`570151b`), on `e08a79b`, M6's record. The committed table did not change, so no refreeze
commit came first. The branch base did not move during the work:
`git rebase claude/sharp-galileo-4xqc1l` before the gate found the branch up to date, and
the gate ran on the tree as committed, its tests on the first commit's files before it was
made. The build stopped eight times and resumed each time from the tree as it stood; 45
faults were injected, all caught on the final tree, one by the build itself, and one in
modelx only once the hold its rule asks for was added (*Faults*). The review's rework added
two commits, `3403cf1` and `7b94ad7`, once the two were rebased onto `bec5535`, M7's record,
as `a50f3ba` and `a3b4365` (*Review and rework*): the horizon refuses a fraction by name,
`Data` refuses a `policy_id` that is not text, the label returning `str()` of it again, and
the tests hold the frame's reader, a row S leaves with no lives and J6's cut. No shipped
number moved, and the fingerprint is reproduced. The four landed as built, by fast-forward.

| Step | Commits |
|---|---|
| The C step | `a50f3ba` (first `4e55cbe`, on `e08a79b`) |
| Its docs, with C6 | `a3b4365` (first `570151b`) |
| The review's rework, findings 1 and 2, the model's changes | `3403cf1` |
| Its findings 3, 4 and 6 to 8, the tests and the prose | `7b94ad7` |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
Endowment's did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a
page at stage EC to `python build_sec_cy.py cancer`. The second commit adds C6 and
`index.md`'s line, text that no test but `doccheck.py` reads.

**What exists now.**
- *`Cancer_JP_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 131 cells, keyed by `idx`: stage E's 125, none dropped, and
    `point_id`, the decoded `sex_code`, `is_teiki`, `is_short_pay` and `is_diag_waiver`,
    and `inc_band_index(t)`, the position of the month's incidence band in `Data`'s
    vectors, −1 outside cover.
  - 120 compile to `bint`, `long long` or `double`, the seven checks among them: 48 without
    a parameter, the 68 cells of `t` alone, `pols_if_at(t, timing)` and `claims(t, kind)` by
    1,310 × 10, `inc_band_at_age(x)` by 119 and `pols_locked_init(lag)` by 25. The nine that
    stay Python are `model_point`, the label accessors `policy_id`, `chassis`, `sex`,
    `prem_period_type`, `prem_mode` and `waiver_trigger`, each `str` but `policy_id`, a
    Python object, which `spec_sec.py` declares since the rework, and the two reports, under
    the registry's `"reporting"`; the two engine cells of a float age, `mort_rate_at_age(a)`
    and `sex_factor(a)`, S's own, which S's tests and T1 call and no compiled cell does,
    compile with a dictionary for a cache, under `"engine"`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds `DIAG`
    0, `INSITU` 1, `HOSP` 2, `SURGERY` 3, `TREAT` 4, `OUTPATIENT` 5, `ADVANCED` 6,
    `DISCHARGE` 7 and `LAPSE` 8, in `result_cf()`'s order, and `ALL` 9, the total, which S
    spelt `claims(t)`.
  - The contract's bounds are int References, compiled `long long`: `issue_age_min` 20,
    `issue_age_max` 75, `omega_age_max` 118 and `cycle_months_max` 24, and `Data`'s
    `future_horizon_mth` 120, as the codes are. The three switches, `net_of_cancer`,
    `hosp_age_gradient` and `void_adjust`, ship as 0.0, compiled `double`, where S ships
    False (*Departures*). Every other Reference, the rates, the shares, the expenses, the
    caps and the tolerance among them, is a float, compiled `double`.
  - `Data` has 62 cells, where it had 21: the eight readers, `input_dir` and the stay
    table's checked rows, `hosp_stay_rows`, and 52 others, which its docstring tables: 31
    int64 or float64 vectors by point, the four decodes, the three flags, the count, the
    duration and the opening state among them; the pipeline `[point, lag]`, each point's
    cohorts in the order of their lags, padded at lag 0 and past each point's count, as
    wide as the most lags a point holds and one, 24 as shipped, beside each point's count;
    the mortality table `[sex, age]`, padded from age 0 and as wide as its last age and
    one, 119, with its first age and each sex's last; the lapse rates by policy year,
    padded at year 0, with the last year and the monthly lapse's largest; the incidence by
    its bands' positions, five years apart, `inc_rate_per_100k` and the sex limb `inc_limb`
    `[sex, band]`, with the first and last bands, the sex factor table's first and last
    ages and the largest incidence; the survival ratio, the excess hazard and the month's
    excess survival by sex, `survival_rates`, `mu_ex` and `excess_surv_mth`, the last two
    formed once per sex with `math`, which no projection cell may call; and the stay table
    by basis and row, `hosp_stay_age_from` and `hosp_stay_mean_days` in the order of their
    ages, as wide as the basis with the most rows, 4, beside each basis's count.
  - A compiled `Projection` ItemSpace is 1,381,232 bytes: the 70 caches of `t`, values and
    flags, hold 1,378,120 of it.
- *Beside the model:*
  - `sample_sec.py`, which runs the two reports and the seven checks on every committed
    point, then `model_point`, the labels, `point_id`, the survival ratio and its hazard,
    and, in every month of the frame and the month after it, the count at the three timings
    no formula reads and `unlock(t)`, and in every month of cover the two engine cells at
    the ages S reads them at; its recursion limit 10,000, four times the export's measured
    2,413, rounded up to the thousand;
  - `spec_sec.py`: `t` 1,310, `(t, timing)` and `(t, kind)` 1,310 × 10, `x` 119 and `lag`
    25, each derived in its comment from `issue_age_min`, `omega_age_max`,
    `cycle_months_max` and `future_horizon_mth`, and held there by a test; and, since the
    rework, `policy_id`'s return type, `object`, the one return type the sample's run does
    not give;
  - `run_sec.py`'s docstring saying the model compiles, and its product line naming the
    disability trigger, which it would have stopped on; `--cython` and `--build` were there
    from M11, whose runner stopped, saying the model had no sample;
  - in `model-sec.md`, *The compiled model*, in seven subsections, C6 among them, and the
    page's codes, examples, departures and tests brought to stage EC, its block over the
    positions of the table's rows; the model's package docstring likewise, its example at
    `Projection[9]`, point 10.
- *Tests.* The module collects 821, 808 without the compile tests, where M11 left 794; 825,
  812 without the compile tests, since the rework, with its two `MALFORMED` cases and two
  tests.
  - A representation section, 12 tests, 15 cases, before the fingerprint: the sums' guard
    and its test; `claims(t, ALL)` against `_neumaier` of its row's own nine kinds by
    `float.hex` in every month of the frame and the month after on every committed point,
    a plain sum shown parting, a kind shown passing the running total, the kinds counted
    non-zero together, S's `inf` on a count of 1.7e308 policies, and against S's
    `claims(t)` on the twins behind the guard; the cash flow's residual against S's report
    summed left to right, on every committed point and, behind the guard, on the twins;
    every decode on every value, each sex's row of the mortality table, the incidence limb,
    the survival ratio, its hazard and the month's excess survival among them; the NaN
    padding and each padded array's reader, the pipeline at every lag from −1 to 25 and the
    stay scan at the basis's first and last rows; the vectors' dtypes against the
    docstring's table; the docstring table's shapes and sources and the *Codes* table's
    values; every parameterless cell a Python number; the spec's sizes and the sample's
    limit against their comments; the runner's rebuild; and a label the vectors cannot hold
    and a code no cell takes, four cases.
  - A compiled section, 13 tests marked `cython`, 13 cases, after the fingerprint: C4 on
    the splice grid in chunks, at the contract's extremes, the longest cover of each design
    issued now and 120 months on, where each ledger binds, on the history tests' rows under
    their own References, on float keys and on assumption tables past the contract, every
    comparison passing `_cancer_c4_also`; each 2-D cache unpickled through a temporary of
    its own shape, read from the generated C; the checks on the inputs that make a residual
    NaN; a NaN sent through each bound, draw and residual, on a build of its own; the
    refusals message for message, the compiled-only `IndexError`s, `check_net_cf_resid(-1)`
    among them, the `idx` edges and the int References set as the compiled model cannot
    hold them (`UNHELD`); each chain head cold on a thread of 1 MiB and on the main thread,
    at the longest cover of each design; a Reference set late; and the runner compiled, and
    its refusal of a directory with no build. With C3, C4 and the release of
    `test_compiled_conventions_jp.py`, the `cancer` shard runs 16.
  - With no compiler: the also's codes, asked in modelx over the caches' one inner width, 0
    to 9, row by row on the committed points and the splice grid, in place of stage E's also
    test (`test_the_c4_comparisons_ask_every_code_on_every_row`), the also itself run on one
    committed row of each kind by default since the rework, `ALSO_CORE`, and on every
    committed row on the full grid; the runner's stop outside a library in place of its stop
    at stage E; and the chain test whole, uklib's form, no cell a chain recurses through
    holding a string constant now the codes are ints. The order test holds the claims' total
    on its row to `_neumaier` in S's order on every Python, before the guard, and to S's
    `sum` behind it, where E held S's `sum` alone. The NaN-residual test finds the cash
    flow's residual NaN where E's refused, on the anchor cell's twin, each check refusing as
    before, and since the rework the residual refused as at E on the anchor cell at 12,
    which holds a locked cohort; and the below-a-table test its refusal of a month before
    the valuation date, naming the point by its label on the extract (*Departures*).
    `_twins` reads the SEC model with an empty pipeline, a twin holding none, and
    `NOT_HELD`'s labels sit on a point holding no pipeline row; the compiled refusals'
    loadings gain each whole number past its edge written as an int.
- *Shared files, added to in place:*
  - `jp_sec_support.py`'s product specs: `_cancer_claims_total`, S's `claims(t, None)` to
    `ALL`, the spec's `twin_arg_map`; `_CANCER_CODED`'s claims gain `ALL`, which
    `_cancer_c4_also` asks as a code; the spec's comment the stage-EC paragraph and the
    caches. No shared helper changed;
  - `jp_registry.py`: Cancer at `EC`, `param` `idx`, its six labels under `"reporting"`,
    `prem_period_type` reading `prem_period` under `"reporting_columns"`, and the two
    engine cells under `"engine"`;
  - `test_model_conventions_jp.py`: on Python 3.11 alone T1's floor on the cash flow's
    residual (*Departures*), its comment, and a test that holds the floor to where `sum`
    adds left to right; the twins' comment;
  - `test_compiled_conventions_jp.py`: `HELD_BEFORE_THE_GUARD` pins Cancer's four guarded
    tests, 1, 8, 4 and 2;
  - the workflow: `cython_jp`'s matrix `[toolchain, term_life, income_guarantee,
    whole_life, endowment, medical, cancer]`, and the `test` job's 3.11 step runs Cancer's
    four guarded tests by node id;
  - `conftest.py`'s docstring: the sixth product's shard;
  - jplib's `index.md`: "as `IncomeTerm_JP_SEC`, `Medical_JP_SEC`, `WholeLife_JP_SEC`,
    `Endowment_JP_SEC` and `Cancer_JP_SEC` do after it", its stage-E clause folded in;
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved on a frame `proj_len()` accepts.* The E step's model (`e08a79b`) and this
  one were swept in modelx by C4's expectation, the full sweep and the also, the E model
  with its own also, each count at its four timings and the claims at their nine kinds and
  `claims(t)`, on the committed points, on the Reference edges the module sets and on the
  full splice grid, 322 rows, and every value compared bit for bit and kind for kind, a
  zero's sign included: 1,313,078 on the committed points, 12,575 on the edges and
  17,692,830 on the grid, 19,018,483 in all, each raise held to its message, 131 raised
  alike. Set aside: the six new cells' values. One thing differs, by design: the cash flow's
  residual at a month before the valuation date on a point then in force, 31 calls on the
  edges, which raised S's `KeyError` at E, its report having no row there, and is refused by
  name now (below). The proof ran on the model before its three switches shipped as 0.0,
  which no formula reads but through a branch and the refusals, which print `float()` of
  each; the model is otherwise the proof's, but for the rework's two refusals, each of a
  table E read: a horizon that is not whole and a `policy_id` that is not text (below). The
  fingerprint is reproduced; T1, T2 and T3 hold as at E. The review's sweep of E against
  this model, on 97 rows of its own making, found the same (*Review and rework*).
  - At settings `proj_len()` refuses, a cell called on its own, past the frame's check,
    gives a number where E raised, as the review found: at a NaN `mort_age_offset` 51 cells,
    in 278 calls, return NaN where E raised `cannot convert float NaN to integer`; at an
    infinite one `mort_rate` returns 1.0 where E raised `OverflowError`; at −0.5, outside
    its domain, `mort_rate` counts the attained age up from `age(t)` inline where E took
    `int()` of the offset age, 0.00095 against E's 0.00092156875 in a month the review
    probed, and 0.7280125 against 0.70532736875 at `t = 900`; and the cash flow's residual,
    on a point holding no locked cohort, returns 0.0 or NaN where E's read of the report
    refused (below). And `mort_rate_at_age`, an engine cell no compiled cell calls, prints
    an int age below the table as `18.0` where E printed `18`, S's callers passing it
    floats. No frame `proj_len()` accepts reads a cell so.
- *A row S leaves with no lives parts from S in one cell, by value* (M11's departure, kept
  at the C step; *Review and rework*, item 4). At the shipped References the terminal age's
  capped rate converts to a monthly 1, §6.7's S defect, so S point 1's never-diagnosed lives
  are 5.27e-9 at month 912 and none from 913 on. A row derived from it there, at 913, 920 or
  922, opens with no policy in force on a never-diagnosed share of 1, as the generator
  writes a state of no lives: every count at every timing is 0, and so is `net_cf`, in every
  month, as S's are, so no money moves. But `insitu_used`, the 上皮内 tier used per
  never-diagnosed policy, grows by `Z iz cover`, about 3.0e-4 a month, where S's stops, S
  dividing no lives by no lives and reading 0, so T2's comparison finds one mismatch a row,
  in E's model as in this one. T2's core reaches the anchor's last months only under
  `SPLICED_REFS`, whose `net_of_cancer` keeps lives to the end of cover, so a test holds the
  row at 922, at the shipped switches and expense inflation 0 in both models, as the splice
  holds it: the counts and `net_cf` 0 in every month, and `_compare` finding `insitu_used`'s
  increment alone, S's 0.0 against the row's, by value. No generator changed.
- *The caches* are §6.7's, derived in `spec_sec.py`'s comment from `issue_age_min`,
  `omega_age_max`, `cycle_months_max` and `future_horizon_mth` and held by the derivation
  test, which reads the four References from the model's own files and holds every size
  and inner width. `t` 1,310 is the 99-year cover of a female point issued at 20, 1,188
  months, issued 120 months on, its month after and the roll-forwards' `t + 1` there; `x`
  119 the attained ages `inc_band_at_age` is read at, to the terminal age; `lag` 25 a
  locked cohort's months since its trigger, to `cycle_months_max`, which `unlock_frac(0)`
  reads. `(t, timing)` and `(t, kind)` share their outer size and so one inner width, the
  kinds' 10, Cython's unpickle code pooling 2-D temporaries by outer size: the timings 4 to
  9 lie inside the width, refused by the count as `invalid timing` in both engines. The
  sample's committed points reach `x` to 118 and `lag` to 24, through `unlock_frac(0)` on
  the points in force with a 24-month cycle, so mx2cy would raise either size to what the
  sample reaches, and only the derivation test sees one too small; they do not reach `t`
  whole, and a `t` one too small builds the shipped model and fails C4 at the contract's
  extremes compiled (*Faults*). Every cell's reach on the extremes' rows is asserted in
  modelx first, each cache read to its last index.
- *The claims' total is compensated,* a Neumaier loop over the nine kinds in S's order,
  `sum`'s float from Python 3.12, and held to S by `float.hex`. Left to right, it parts
  from S's `sum` in 6,251 of the 16,148 months of the committed points' frames and the
  months after them, where up to eight kinds are non-zero together; the order shows on the
  order test's row, the anchor cell valued at 27, where a total in reverse or with `DIAG`
  last parts from S's order in month 0: the order test holds `claims(t, ALL)` there to
  `_neumaier` in S's order on every Python, before the guard, and to S's `sum` after it,
  and the compiled section compares the row compiled against modelx.
- *The cash flow's residual adds its claims left to right,* from 0.0, in the columns'
  order, as S's residual adds its report's row: `sum` compensates Python's floats alone,
  and the row's are numpy's, so S's sum is left to right on every Python. A compiled cell
  reads no report, so the residual reads the cells each column holds, `premiums(t)`, the
  nine `claims(t, k)`, `expenses(t)`, `claim_expenses(t)`, `commissions(t)` and
  `net_cf(t)`, where E read `result_cf()`'s row; a test holds it to S's report summed so,
  by `float.hex`, on every committed point and, behind the guard, on the twins, whose
  `net_cf` takes S's compensated total.
  - Reading no report, the residual reads no `proj_len()`, as Medical's, Endowment's,
    WholeLife's and IncomeTerm's residuals read cells and no `proj_len()`, where Term's
    reads it; the coordinator kept it so at the review. So it refuses what the frame refuses
    only through a cell it reads: `pols_locked_init`, which asks `proj_len()` before its
    read (*Review and rework*, item 3), and which every month's counts reach, through the
    opening locked share, on a point in force holding a locked cohort, 15 of the 25
    committed points, where the residual is refused as E's was. On every other point, a
    twin, a point not yet issued or one in force no longer than its waiting period, it
    refuses nothing the frame refuses: at the settings `proj_len()` refuses that the review
    probed, 37 of its 46, 34 References at NaN and each switch at 2, it returns 0.0, a
    balanced month, or NaN where E's read of the report refused, in 216 calls on the
    review's points 1 and 21, 0.0 in every month probed at a NaN `issue_age_min`,
    `cycle_months_max` or `state_sum_tol`, NaN from month 13 at a NaN `mort_be_factor` and
    in every month at a NaN `treat_prob`; and so on every table `proj_len()` refuses. On the
    review's third point, 10, the anchor cell at 27 holding lags 1 to 23, it was refused as
    at E. `check_net_cf`, asking `proj_len()` for its range first, refuses on every point,
    as before. The NaN-residual test states that scope and asserts both halves: NaN on the
    anchor cell's twin and, since the rework, the refusal on the anchor cell at 12.
  - A month before the valuation date on a point then in force has no row in the report, and
    E raised S's `KeyError` there; the residual now refuses it, naming the point and the
    month, `point_id 10: result_cf has no row at month -1`, as R7 asks, which no formula
    asks (R1). The below-a-table test holds the refusal in modelx by default, on the
    extract, the point named by its label. Compiled, the `t` cache's `IndexError` comes
    first, so the compiled refusal test's `COMPILED_ONLY` and the page's list of the
    compiled-only `IndexError`s hold `check_net_cf_resid(-1)`, modelx refusing it by name on
    a point in force and answering 0.0 on one not yet issued, the month being before issue:
    compiled, it is `IndexError` on any point, and since the rework `COMPILED_ONLY` holds
    the anchor cell's twin, issued at the valuation date, beside its point in force, and the
    page says "on any point".
- *Python 3.11 floors the cash flow's residual.* On 3.11 S's `sum` adds left to right,
  and S's total parts from this one in its last bits in 2,631 of the 6,744 months of the
  eight twins, on every twin; the residual, which rebuilds the statement out of S's total
  there and out of this one here, parts by at most 1.8e-12, a rounding about zero, and
  `net_cf` by at most 8.3e-13 of itself, inside T1's 1e-9 relative; no other cell T1
  compares moves at 1e-9. So `TWIN_FLOORS["Cancer_JP_SEC"]` floors the residual at Term's
  1e-9 under `if not SUM_COMPENSATES`, and a test holds the floor to where `sum` adds left
  to right and to that one cell. At E both models summed with `sum`, and T1 needed no
  floor.
  - Four tests join the 3.11 step, by node id, pinned in the conventions: the guard's own,
    1 assertion before the guard; the order test, 8, its row's frame and checks, the tie
    and the two small kinds, the orders' parting, and the total against `_neumaier` in
    every month, a plain sum parting in some; the all-total, 4, the kinds counted non-zero
    together, the total against `_neumaier` in every month, a plain sum's parting and a
    kind passing the running total, and S's `inf` on a count of 1.7e308 policies; and the
    residual's, 2, against S's report on every committed point. On 3.11 the guard's own
    passes, and each of the others skips at the guard, naming 3.11, what precedes the
    guard held.
- *The switches ship as 0.0,* as Term's pool step made `mort_age_shift` a float, 0.0,
  refused unless 0 or 1 in both engines (*Record — Term's pool*, its rework). S ships
  `net_of_cancer`, `hosp_age_gradient` and `void_adjust` as False, and E kept them. A
  Reference shipped as a bool compiles to `bint`, and a float set on it is truncated to a
  bool as it is set: NaN, 2 and 0.5 would each read as True compiled, where modelx refuses
  each by name on every point. Shipped as 0.0, each compiles to `double`, holds what is set
  on it, and is refused alike in both engines; True and 1 set on it still turn it on. No
  formula reads a switch but through a branch, so no number moved, and the refusals print
  `float()` of each, `not nan`, `not 2.0`, `not 0.5`, in both.
- *The incidence is held by its bands' positions, and the stay table by basis and row,*
  not by age. The bands are keys the table gives, which no rule of the contract bounds, so
  `Data` holds them by position, as many as the table's rows, five years apart from the
  first, which `Data.inc_band_first` checks; `inc_band_index(t)` is S's band,
  `5 × (x // 5)` held to the first and last bands, less the first, over 5, an arithmetic
  position where Medical's *Carried* finds the band by a loop over the edges, since S's
  band is that arithmetic and `Data` refuses bands not five apart. The stay table's rows
  are held by basis in the order of their ages, each basis's count beside them, and
  `hosp_stay_days` scans the basis to its count for the last row at or below the attained
  age, as S sorts and filters it, a scan that keeps the highest age at or below, whatever
  the file's order, which the row-order test holds on the table reversed. A table indexed
  by age would size an array by a key the file gives, and no cell takes a band or a row,
  so the spec sizes none.
- *The pipeline is placed by its rows' order,* each point's cohorts in the order of their
  lags, the k-th at column k, and `proj_len()` holds the point's lags to exactly 1 to its
  count before `pols_locked_init(lag)` reads one, so the column is the lag. The width is
  the most lags a point holds and one, 24 as shipped, `cycle_months_max`: placed by order,
  not by the lag the file names, the array is sized by the file's rows, so that a lag far
  past its point's others, which `proj_len()` refuses, cannot widen it. M11's *Carried*
  put the companion at `cycle_months_max` wide, which the shipped pipeline makes it.
  `Data.locked_pipeline` sorts the file by point and lag, which the row-order test holds
  on the pipeline reversed.
- *Each text decoded where a formula reads it, and no further.* The sex is the row code
  `sex_code`; the chassis, the premium period and the waiver trigger are flags, `is_teiki`,
  `is_short_pay` and `is_diag_waiver`, `disability` reading as `none`, as S reads it; the
  premium period is the flag S's formulas test, not an end age. `policy_id` and the premium
  mode stay labels, which no formula reads (Medical's *Carried*). The premium mode validates
  its column so that it compiles to `str`, as S's chassis, sex, period and trigger do: one
  of S's three, where S's returned it as read. `policy_id` returns `str()` of its column, as
  S's and E's do, and refuses nothing, compiled a Python object, which `spec_sec.py`
  declares; `Data` refuses a `policy_id` that is not text, naming the file, the column and
  every point at fault, a refusal E did not make, since C5's label check holds a label to
  its column as the table holds it, which `str()` of a number or a blank is not (*Review and
  rework*, item 2). The C step's commit had the label itself refuse one, naming neither the
  point nor the file.
- *The tables read inline, the engine cells kept.* `mort_rate` reads the mortality table
  at the attained age and the next, inline, as S's `mort_rate_at_age` interpolates them,
  counting the integral age up from `age(t)` rather than taking `int()` of a double; the
  incidence reads the limb `Data` forms at each band's midpoint, S's `sex_factor` there,
  clamped. S's two cells of a float age stay, as engine cells, which S's tests and T1
  call: compiled, a float parameter takes a dictionary for a cache, and no compiled cell
  calls either.
- *The chains run one cell a month and 12 or 13 more* (§4; M10's *Carried*: measure the
  overheads again at the C step). Cold at the longest frame a `net_cf` runs 12 cells
  beyond its chain on the composite and 13 on the no-waiver design, where M11 measured 12
  on both: its deepest path now ends in the incidence band's new cells, `inc_band_index`
  and `inc_band_at_age`, with `Data`'s last band beneath them, and on the no-waiver design
  it passes through `pols_if`, whose lives all pay, a cell more; the count's head 10.
  `CHAIN_OVERHEAD` bounds them at 16, Term's.
- *The stack is measured, and nothing is blocked by policy year* (§6.7 *C*, M10's and
  M11's *Carried*). §6.7 put the compiled chain at about 280 KiB and planned the chains
  blocked past 256; Medical's C step ran its deepest, 312 KiB, unblocked under the 1 MiB
  stack, by the coordinator's decision, so this step measured before it blocked. Each head
  bisected cold on a row of its own needs at most 240 KiB (*Measured*), 4.3 times inside
  1 MiB, so no chain is blocked; the dispatched `cython_jp` run that would show the
  bracket on Ubuntu's and Windows' legs is carried (*Carried*).
- *`UNHELD` splits the int References.* The four bounds and `Data`'s horizon are ints,
  compiled `long long`: a NaN set on one raises `ValueError` and an infinity `OverflowError`
  as it is set, compiled, where modelx refuses it by name on every point, and a fraction is
  truncated toward 0 as it is set, 20.5 to 20 and −0.5 to 0, where modelx refuses it as not
  whole. The horizon is refused so since the rework, by name, printing `float()` of it, as
  `CI_UK_SEC`'s `Data` refuses it, where modelx had read a fraction as a horizon, refusing
  only the points it then excluded and printing `int()` of it (*Review and rework*, item 1).
  The compiled refusal test holds each of the 21 settings so, 15 not finite, the four
  bounds' fractions and the horizon's two, 12.5 and −0.5, and holds `UNHELD` to exactly the
  values of an int Reference its cases leave out. Each refusal prints a float Reference as
  `float()` prints it and a bound as `int()` does, and T5 holds each with a case written the
  other way.
- *No zero divisor, and M22's power.* No divisor an accepted input makes 0, so none raises
  `ZeroDivisionError`, whose compiled message differs: the ledgers' dilution divides by
  the diagnosed lives entering the month and the in-situ use by the never-diagnosed lives,
  each checked above 0 first; every other projection division is by a constant. Expense
  inflation and the 定期 repricing keep M22's form, raising Python's own `OverflowError`
  where the power is infinite from a finite base, which the compiled refusal test reaches.
- *Memory.* Every compiled comparison of more than one row goes through
  `_chunked_mismatches`, `C4_CHUNK` 10 rows at a time, each chunk removed and collected
  before the next, the grid's S closed first: a Cancer row runs 1,308 months at most, as a
  Medical row does, and caches about as many cells a month. The shard's peaks are under
  *Measured*.

**Measured.** On the 4-CPU Linux machine, Python 3.13.18, gcc 13.3.0, modelx 0.33.0,
modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3 and pandas 3.0.5, one heavy run at a time,
beside the other stream's work and then its review's, the 1-minute load 0.00 to 2.61 as
each timed run started:
- A build takes 132 to 169 s with gcc, its peak 851 MiB: 132.5 s for the build the stack and
  the compile tests' development ran on, the load 0.00 at its start, and 169.4 s for the
  build of the first commit that C6 ran on, at 1.56.
- *C6*: `python tools/bench_sec_cy.py jplib/cancer --build` on that build, run until three
  of its runs had every engine's run start at a 1-minute load below 2, as the tool's own
  line reports it: 0.09 to 1.64, 0.66 to 1.61 and 0.61 to 1.66, each run of the tool started
  once the 1-minute load was below 0.7 and no other test, docs or bench run was going. Ten
  others were set aside: eight run through, an engine's run starting at up to 2.00 to 2.39
  as the other stream's runs, then its review's, went beside them, and two stopped as an
  engine's run started at 2.14 and 2.25. Each figure the median of the three, the range
  beside it:

  | Engine | Points | `net_cf`, a point | `result_cf`, a point | Peak |
  |---|---|---|---|---|
  | compiled | 6,000 | 1.89 ms (1.87–1.93) | 3.20 ms (2.82–3.23) | 90–92 MB |
  | export | 600 | 22.7 ms (22.6–26.0) | 23.4 ms (23.4–25.4) | 90–92 MB |
  | modelx | 125 | 807 ms (762–816) | 896 ms (813–897) | 195 MB |

  - On `net_cf` the compiled model runs 12.1 times its export (11.9 to 13.5) and 424 times
    modelx (403 to 431); on `result_cf`, whose report's columns and DataFrame take two
    fifths of the compiled time, 7.9 (7.3 to 8.3) and 280 (278 to 288). A point costs 0.64
    times one of Medical's compiled on `net_cf` and 1.3 times in modelx: the committed
    frames average 645 months, Medical's 606, a month costing 2.9 µs compiled against
    Medical's 4.9, whose months carry four sums over a band's stays, and 1.25 ms in modelx
    against its 1.02; each point's 1.38 MB ItemSpace is allocated, cleared and freed in
    turn.
  - The compiled peak grows by less than 0.1 MB over 6,000 points; modelx's by 103 to 105 MB
    over 125. `Data` takes 0.04 to 0.15 s, the frames 0.22 to 0.25 s compiled, each
    `proj_len()` checking the References and its point's contract, pipeline and ledgers;
    every run sums `net_cf` to 438,475.287 a copy. The export's `net_cf` varied most, 22.6
    to 26.0 ms.
  - The runs set aside were the faster: the eight run through, from 06:16 to 09:10, put the
    compiled `net_cf` at 1.66 to 1.80 ms and modelx's at 691 to 756 ms, where the three
    counted, from 10:11 to 11:09, put them at 1.87 to 1.93 and 762 to 816. The machine's
    speed moved with the hour by more than the load moved the runs, so a load below 2 at
    each engine's start does not bound a figure from above.
- *Stack*, on the build the compile tests ran on, each head cold on a row of its own, by
  bisection in steps of 8 KiB, at the contract's longest cover, 1,188 months from issue at
  20 to the female terminal age, on the composite and the no-waiver design, issued now and
  120 months on, every rider and switch on, `Data` read at the chain's foot: the 先進医療
  ledger, `adv_paid`, on 240 KiB and not on 232; every other head, `net_cf`, the count at
  `BEF_NB`, the four shares, the lapsed share, the in-situ allowance and its use and the
  treatment ledger, on 232 and not 224; alike on each row. With `Data` read first, `net_cf`
  and the 先進医療 ledger on 232 and not 224, and every other head on 216 and not 208; every
  head in one child, `Data` read by the first, on 232. 1 MiB is 4.3 times the deepest need,
  K15's twice met, so nothing is blocked by policy year; at uklib's CI factors of 1.6 to
  3.2 the deepest would need 384 to 768 KiB, which a dispatched run is to show
  (*Carried*). The export needs a recursion limit of 2,413 for a cold `net_cf` at the end
  of the longest frame, on every longest row, switched on or as shipped, and the sample's
  calls, in ascending `t`, 128, which `sample_sec.py`'s comment says.
- *The chains*, cold at the longest frame, by a script on the cold-depth test's four rows,
  every rider and switch on: `net_cf` runs 12 cells beyond its chain on the composite and
  13 on the no-waiver design; the count's head 10; all inside `CHAIN_OVERHEAD`'s 16.
- *Times and peaks*, each `wait4`'s peak of the largest process, and the process tree's,
  sampled, in MiB:
  - the `cancer` shard, 16 tests, two builds among them, the model's and the NaN build's:
    by default 12 min 25 s (745 s), its peak 2,734 MiB, its tree's 3,055 MiB, the splice
    grid's comparison 219 s of it with the model's build; under `JPLIB_SEC_FULL=1` 21 min
    19 s (1,279 s), its peak 2,735 MiB, its tree's 3,040 MiB, the full grid's comparison
    763 s of it;
  - the `toolchain` shard, 1 test, 45 s by default and 43 s on the full grid, its peak 368
    MiB;
  - the module without the compile tests, by default, 410 passed and 398 skipped, in 6 min
    41 s (400.5 s; 412.4 s wall), its peak 3,946 MiB, the load 1.78 at its start: past
    J6's five minutes, as M11's run stood (*Carried*), the representation section's 12
    tests 6.4 s of it;
  - on the full grid, under `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 808 passed, in 18
    min 27 s (1,107.0 s; 1,118.8 s wall), its peak 3,975 MiB, the load 1.89 at its start,
    where M11's took 33 min 0 s. Neither run warns, where M11's warned 241 times and once,
    numpy's "invalid value encountered in scalar subtract" from the cash flow's residual,
    which reads Python floats now;
  - jplib's suite without the SEC modules, 1,430 passed, 15 skipped and 19 deselected, in
    11 min 42 s (701.6 s; 704.6 s wall), its peak 3,429 MiB, where M11 left 1,418 passed
    and 13 deselected: the conventions' cases for `Cancer_JP_SEC` at stage EC;
  - `doccheck.py`, 573 pages and 0 warnings or errors, in 3 min 56 s (236.4 s wall), its
    peak 1,526 MiB, on the first commit's tree, and in 5 min 14 s (313.5 s wall), its peak
    1,520 MiB, the load 1.07 at its start, on the second's.
- *Python 3.11* (a venv here, 3.11.18): `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` whole, 478 passed and 33 skipped in 6 min 1 s (361.7 s
  wall), its peak 2,946 MiB, T1 with Cancer's floor among them; the `test` job's 3.11 step
  as the workflow writes it, 10 passed and 23 skipped in 5 min 23 s (323.0 s wall), its
  peak 2,920 MiB: Cancer's guard test passes, and the order test, the all-total's and the
  residual's skip at the guard, naming 3.11, each after what precedes it held.
- *J6, since the rework* (*Review and rework*): the module by default, 414 passed and 398
  skipped, in 7 min 53 s (472.6 s; 486.5 s wall), its peak 3,952 MiB, the load 0.93 at its
  start. The 14 tests the C step added that run by default take 17.7 s of it, where they
  took 33.9 s in the review's run: the codes test 9.5 s, 5.3 s of call and 4.2 s of
  teardown, its also run on `ALSO_CORE`'s three committed rows, where it took 26.4 s on
  all 25. The rework's two tests take 18.3 s, the no-lives test 18.1 s of it; a kind of its
  own, it stays by default, as §4's M11 decision asks. What each further cut would save: the
  domain test's reads of the model, one a case, about 19 s of its 43.7 s over 108 cases, as
  the review measured them, which K7's form, a Reference set on a model just read, needs;
  and the unreadable tables, 22.5 s over 61 cases, nothing, each case reading a table of its
  own. With both taken the run would still stand past five minutes. The tests both runs
  share, the codes test and the NaN-residual test aside, took 10% longer than in the
  review's run, 435.1 s against 394.1 s, the machine's speed moving with the hour as C6's
  runs found it.

**Gate.** Every item of the brief's, on `4e55cbe`'s files before it was made and, for the
docs, on `570151b`'s tree:
- `JPLIB_REQUIRE_CYTHON=1 JPLIB_CYTHON_SHARD=cancer python -m pytest -m cython
  lifelib/libraries/jplib/tests -q`: 16 passed, and with `JPLIB_SEC_FULL=1`, 16 passed, the
  stack test's warning naming its bracket, 256 KiB and not 192; the same with
  `JPLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and jplib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Term_JP_SEC`,
  `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`, `Medical_JP_SEC` and
  `Cancer_JP_SEC`: each current, and its fingerprint reproduced; Cancer's in 13.3 s and
  24.8 s, their peaks 580 and 1,732 MiB.
- `check_sec_harness.py`: each copy agrees with uslib's outside the product specs, 149
  statements compared, uklib's 76 and jplib's 58 set aside as each library's own, jplib's
  one more than at M6, `_cancer_claims_total`.
- `doccheck.py`, 573 pages and 0 warnings or errors, on each commit's tree;
  `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files after the two pages it
  regenerated; `md_lint.py` over jplib 0.
- The page test, `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, the one
  test that reads `model-sec.md`, run again on `570151b`: 6 passed, a model each, Cancer's
  among them; no test reads `index.md`.
- `git rebase claude/sharp-galileo-4xqc1l`, before each commit's gate and after the second:
  up to date, the base `e08a79b`.
- No CSV changed, so no names search was due. The module writes CSVs only into temporary
  directories.

**Faults.** Each fault was injected into a scratch copy of the repository's tools, workflow
and jplib, one at a time, by a script, and each run was held to the test meant to catch it.
45 were injected, nine of them on a build of their own and one in a build's generated C,
and all 45 were caught on the final tree: one by the build itself, the sample meeting it,
and one in modelx only once the hold its rule asks for was added, no test without the
compiler having asked the residual there.
- *A dict cache:* `unlock` left out of the sample. C3, the typing guard, on a build.
- *A Python object in a cell's C locals:* `mort_rate`'s terminal age through `int()`, as S's
  `mort_rate_at_age` takes it. C3, on a build: `lo` and `top`.
- *A refusal's message differing between engines:* `mort_be_factor`'s refusal printing the
  Reference as set. The compiled refusal test, its case written as the int −1, compiled
  `not -1.0` and modelx `not -1`, on a build; and the domain test on the extract, the same
  case, without one. The kind as Endowment injected it, a divisor's check dropped, here
  the treatment ledger's dilution's, fails the build instead: the divisor is 0 in some
  month of every committed point, where no life enters the ledger, so mx2cy's run of the
  sample raises `ZeroDivisionError`, and no test runs (*Carried*).
- *A power past the largest float unguarded:* `inflation_factor` without M22's raise. The
  compiled refusal test, on a build: compiled `inf`, modelx `OverflowError`.
- *A cache one too small the sample does not reach,* `t` 1,309, its derivation left alone:
  C4 at the contract's extremes, compiled `IndexError` at `duration_mth(1309)`, where
  modelx returns 1,189, on a build; and the derivation test without one.
- *An int bound written as a float,* `omega_age_max` 118.0: the compiled refusal test's
  `UNHELD` cases, 118.5 held as set, on a build.
- *A switch shipped as False,* `void_adjust`, a `bint` compiled: the compiled refusal test,
  the int 2 read compiled as on, where modelx refuses it, on a build.
- *The residual's refusal before the valuation date dropped:* the compiled refusal test's
  `COMPILED_ONLY`, on a build; and, once added, the below-a-table test in modelx, on the
  extract, where before no test without the compiler asked the residual before the
  valuation date (*Carried*).
- *A 2-D cache unpickled through a temporary of another shape:* the generated C's
  `pols_if_at` declared 1,310 by 4, the timings' width alone, its unpickling left pooled
  with the kinds' 1,310 by 10. The unpickle test, on the edited source.
- *A cache one too small the sample reaches,* `lag` 24; *one too small, its derivation left
  alone,* `x` 118; and *two widths of one outer size,* the timings' cache 4 wide: the
  derivation test, each.
- *A Python builtin in a cell:* the claims' total as S's `sum()`. The conventions' static
  test.
- *A total's compensation dropped,* the claims' total added plainly; *a total of the wrong
  kinds,* `DIAG` added twice and `LAPSE` left out; and *a compensation's error added back
  when it is not finite*: the all-total test, each, the last on its count of 1.7e308
  policies.
- *A total's order:* the claims' total with `DIAG` last. The order test, on its row.
- *The residual's claims compensated,* and *added in another order,* `LAPSE` first: the
  residual test, each.
- *A decode by rounding:* the incidence limb at each band's midpoint rounded. The decode
  test.
- *An array read unchecked on one side:* `pols_locked_init` without its lower bound. The
  padding test.
- *An array built by row position:* the pipeline left unsorted. The row-order test.
- *A vector of another dtype,* `cycle_months` as float64. The dtype test.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *The sample's limit off its comment,* 9,000. The sample's test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`.
- *A check that passes NaN,* `check_net_cf` written `not abs(r) > tol`. The NaN-residual
  test.
- *The also dropped from a C4 call,* the extremes' comparison. The conventions' static test.
- *A code the also leaves out,* `ALL` dropped from `_CANCER_CODED`. The codes test.
- *A code inside a widened cache taken,* `pols_if_at` reading every timing from `AFT_DECR`
  up as `AFT_DECR`: the cannot-hold test, timing 10 no longer refused, and the codes test,
  each.
- *The guard inverted.* The guard's own test.
- *A guarded test's node id dropped from the 3.11 step,* *an assertion moved past the guard*
  and *a pinned count off by one*: the conventions' 3.11 test, each.
- *Cancer's shard missing from `cython_jp`.* The conventions' shard test.
- *Cancer's 3.11 floor taken on every Python.* The floor's scope test.
- *A refusal naming `idx + 1` for `point_id()`,* `mort_be_factor`'s: the domain test, on the
  extract.
- *A float Reference printed as set,* `omega_age_female`: its case written as an int. *A
  bound printed as set,* `issue_age_max`: its whole-float case. The issue test, each.
- *The contract's bound unrefused,* `cycle_months_max`: the issue test.
- *The longest rows shortened,* `YOUNGEST` 21: the cold-depth test.
- *A cell a chain recurses through formatting its refusal,* `pols_healthy_frac`'s month, and
  *holding text*, `pols_healthy_frac` comparing a label with a string: the chain test, each,
  the second by the half the C step adds.

The review injected eight more: seven caught, and F1, `pols_locked_init` without its
`proj_len()`, missed, no test asking the reader itself. The rework's ten, F1 among them,
each caught, are under *Review and rework*.

**Carried into later products.**
- *A dispatched `cython_jp` run shows the stack's bracket before M14* (§7, *Paused*), as
  M10's, M4's and M6's records carry it. M12 lands before it, as Medical did, by the
  coordinator's decision, at the review: Cancer's deepest chain, the 先進医療 ledger at the end
  of the 99-year cover, needs 232 to 240 KiB here with gcc, the review reproducing it on
  four other shapes, 4.3 times inside 1 MiB and below Medical's 312, and uklib's CI factors
  of 1.6 to 3.2 would take it to 384 to 768 KiB, still inside 1 MiB. The run is the owner's
  to make. LTC's C step frames to the terminal age on this chassis too.
- *A horizon that is not whole is refused by name* (*Review and rework*, item 1), printing
  `float()`, as `CI_UK_SEC`'s `Data` refuses it. The five jplib SEC models that landed
  before this step, Term, IncomeTerm, WholeLife, Endowment and Medical, carry the form to
  the Close (M19), and FXWholeLife to its C step (M8). uslib's twelve SEC models and uklib's
  `Term_UK_SEC` and `ULB_UK_SEC` share it, outside this plan.
- *Endowment's label* (*Record — M6*): its `policy_id`, the same cell, refuses a column that
  is not text, naming neither the point nor the file, where S's returns `str()` of it.
  Carried to the Close (M19), where this step's form fits it: the label returning `str()`
  and refusing nothing, `Data` refusing a `policy_id` that is not text, since C5's label
  check cannot hold `str()` of a number or a blank, and the spec declaring the label's
  return type `object`, since C3 lets a label compile to `str` only where it refuses.
- *A reader's refusal is asked of the reader.* F1 passed the C step's tests: the
  pipeline-lags cases asked `result_cf` and `proj_len`, each of which asks `proj_len()`
  itself, so the reader's own call was held by nothing. A later product's padded array's
  reader is asked on its own, at an index the frame would read, and so is a cell that opens
  on it.
- *A switch S ships as a bool ships as 0.0 at the C step,* as Term's pool made
  `mort_age_shift` a float and this step made Cancer's three: a `bint` compiled reads NaN,
  2 and 0.5 as on, where modelx refuses each by name. A fault that ships one as False is
  caught by the compiled refusal test alone, on a build.
- *A fault of the kind "a refusal's message differing between engines" is put where the
  sample does not reach.* Endowment's form of it, a divisor's check dropped, fails the build
  here, the treatment ledger's divisor being 0 in some month of every committed point, so
  that the comparison it is meant to show never runs; a refusal printing a Reference as set
  shows it, or a divisor that only a refused input makes 0.
- *A refusal that a cache's `IndexError` meets first compiled is held in modelx by a test
  that runs by default,* naming the point by its label on the extract. `COMPILED_ONLY`
  asserts modelx's outcome on a build alone, and `check_net_cf_resid(-1)` had no other hold
  until this step's faults found it so.
- *A band whose position is arithmetic is placed by arithmetic.* Medical's *Carried* found a
  band by a loop over its edges; Cancer's bands are five years apart from the first, which
  `Data` checks, and S's band is `5 × (x // 5)`, so the position is that, less the first,
  over 5. A later product takes the form S's lookup takes, and `Data` refuses a table it
  cannot place so.
- *S's lives at the end of cover under `net_of_cancer`* (*Record — M11*, *Departures*): S
  nets the terminal age's capped rate after the cap, so lives remain when cover ends; this
  model copies it, compiled as in modelx, and it stays S's defect, outside this step.
- *J6*: the module's default run stands past five minutes, as the coordinator decided at
  M11's review: 472.6 s at the rework's gate, with C4's also cut to one committed row of
  each kind and the no-lives test, a kind of its own, added; a further cut, the domain
  test's reads of the model, would save about 19 s, which K7's form needs, and the
  unreadable tables have none (*Measured*). Its compile tests run in the shard.

**Review and rework.** The review, at `570151b`, re-ran the gate's checks and moved no
number: `check_sec_harness.py`, 149 statements compared, uslib's 77 and jplib's 58 set
aside; Cancer's points current and its fingerprint reproduced; and the module by default,
410 passed, 398 skipped and 13 deselected in 426.0 s, from a load of 1.98, its peak 3,946
MiB. Of the points put to it: E against this model on 97 rows of its own making, none
committed, 25 of them at the shipped References, swept whole with C4's also and every timing
and kind, agree in 4,240,675 values in modelx and the compiled model against modelx in
4,332,497, bit for bit, kind and a zero's sign, and in 44,242 direct calls besides, but for
three classes by design: the residual's kind, `np.float64` at E and `float` now; the
residual at −1, refused by name in modelx on a point in force where E raised `KeyError`, and
`IndexError` compiled on every point; and `mort_rate_at_age` printing an int age below the
table as `18.0`. The switches at 16 values each on three rows agree in 864 outcomes across
E, modelx and the compiled model; the claims' total is `sum`'s float on 200,000 vectors and
20,736 combinations of specials, its mutants parting but four equivalent ones; the 3.11
floor is necessary and sufficient, the residual parting in 1,944 months by at most 1.82e-12
and no cell but it, `net_cf` and the total moving; the tables placed by position agree with
E on every table past the contract and on a single band; the caches, `UNHELD`'s 19 settings,
`Data`'s 62 cells and the shared files are right; and the stack, bisected on four shapes the
builder's rows leave out, reproduces the bracket, the 先進医療 ledger on 240 KiB and not 232. C6
was not rerun, the machine not being quiet. It found eight findings, two in the numbers (1
and 2), two gaps in what the tests hold (3 and 4) and four in process and prose (5 to 8),
and injected eight faults: seven caught, two of them by a test other than the one aimed at
them, and F1, `pols_locked_init` without its `proj_len()`, missed (finding 3). The
coordinator decided each as below. The branch was first rebased onto `bec5535` (M7,
FXWholeLife's E step, and the plan's record): the C step's commit applied as it was,
`a50f3ba`, and its docs' commit, `a3b4365`, took FXWholeLife's sentence in jplib's
`index.md` beside Cancer's, the union. The rework answers the findings in `3403cf1`
(findings 1 and 2, the model's changes with their tests and prose) and `7b94ad7` (findings
3, 4 and 6 to 8, the tests and the prose), on `a3b4365`. No shipped number moved: the
committed table is unchanged and the fingerprint reproduced.

1. *The horizon's fraction* (finding 1). `Data.model_point_table()` refuses a
   `future_horizon_mth` that is not a whole number of months, by name, printing `float()`,
   after its finiteness and before its sign, as `CI_UK_SEC`'s `Data` does:
   `future_horizon_mth must be a whole number of months, not 12.5`. modelx accepted a
   fraction, where the compiled model, holding the horizon as a `long long`, cuts it as it
   is set, and the refusal a fraction led to printed `int()` of it: `-0 or more` at 0.5, and
   `0 months or more, not 0` at −0.5. The horizon test adds 12.5 and −0.5, each refused by
   name; its horizons are `HORIZONS`, which the compiled refusal cases read too; `UNHELD`
   holds the compiled cut, 12.5 held as 12 and −0.5 as 0, beside the bounds', 21 settings;
   and the compiled refusal test now holds `UNHELD` to exactly the values of an int
   Reference its cases leave out, so that a cut left unlisted fails it (R3), where the
   bounds' list could have lost one without a word. No other product changed (*Carried*).
2. *The label* (finding 2). `policy_id()` returns `str()` of its column again, as S's and
   E's do, `'10001'` for a number and `'nan'` for a blank, and refuses nothing, in both
   engines (§4, *Decided at the review of M6*: a label's raise is a fault). C5's label check
   cannot hold that: `jp_sec_support.label_faults` passes a label only where it returns text
   equal to its column, or NaN where the column is blank, and `str()` of a number or a blank
   is neither. So `Data` refuses a `policy_id` that is not text, naming the file, the column
   and every point at fault, in `prem_mode`'s form, and `MALFORMED` gains a blank id and ids
   that are all numbers, held in modelx by default and compiled. C3 lets a label compile to
   `str` only where its own formula refuses a column that is not text (USLIB-SEC-PLAN.md
   §6.2, precised at M26), and the sample traces `str()` as `str` whatever it reads, so
   `spec_sec.py` declares the label's return type `object`, through modelx-cython's per-cell
   `return_type`, the first such entry in any library's spec; C3 holds it (R6). A new test,
   `test_the_label_is_str_of_its_column_and_refuses_nothing`, reaches the label past
   `Data`'s checks, the table replaced by an input value as C3's own probe replaces it, the
   first point's id the number 10001 and then blank, and holds `'10001'` and `'nan'` (R4).
   *Departures* no longer says S's label returned its column as read: S's returns `str()` of
   it. Endowment's identical cell (M6) is carried to the Close (*Carried*).
3. *The frame's reader* (finding 3). The pipeline-lags test asks, on each case's point,
   `pols_locked_init` at the lag the case is about, one the frame reads, where the array
   holds the next lag's cohort, placed by order, in the first case and its NaN padding in
   the other two, and `net_cf(0)`, beside `result_cf`, each refused with `proj_len()`'s
   message, in modelx by default and compiled through the refusal cases. F1 fails it, in
   both (R1).
4. *A row S leaves with no lives* (finding 4). Recorded and asserted, no generator changed:
   *Departures* records it as M11's, and a test asserts it on S point 1 derived at 922, at
   the shipped switches and expense inflation 0 in both models, as the splice holds it.
5. *The dispatched run* (finding 5). Decided by the coordinator, at the review: M12 lands
   before the dispatched `cython_jp` run, as Medical did. The deepest chain, 240 KiB, which
   the review reproduced on four other shapes, would need 384 to 768 KiB at uklib's CI
   factors of 1.6 to 3.2, still inside 1 MiB. The run stays carried before M14, the owner's
   to make (*Carried*).
6. *The residual's refusals* (finding 6), the review's first option. The residual stays a
   cell of `t` reading cells, as Medical's, Endowment's, WholeLife's and IncomeTerm's do,
   where Term's reads `proj_len()`. *Departures* and the NaN-residual test's docstring state
   its whole scope, which has two halves. On a point holding no locked cohort, as on the
   review's points 1 and 21, it refuses nothing `proj_len()` refuses, returning 0.0 or NaN
   where E's read of the report refused, at every setting the review probed. On a point in
   force holding one, as on its point 10, every month's counts open on `pols_locked_init`,
   whose own `proj_len()` refuses first (item 3), and the residual is refused as at E: at a
   NaN `treat_prob` the residual at month 0 is refused on exactly the 15 of the 25 committed
   points that hold a cohort, and returns on the other ten. `check_net_cf`, reading
   `proj_len()` first, refuses on every point. The test asserts both halves, the refusal on
   the anchor cell at 12 new, so that F1 fails it too (R9), and so does the residual asking
   `proj_len()` first, Term's form (R10).
7. *"No number moved"* (finding 7). *Departures* scopes it to the frames `proj_len()`
   accepts and names what moved at settings it refuses. The page lists
   `check_net_cf_resid(−1)` as compiled-only on any point, modelx refusing it on a point in
   force and answering 0.0 on one not yet issued, and `COMPILED_ONLY` gains the anchor
   cell's twin, issued at the valuation date, beside its point in force.
8. *J6* (finding 8). The codes test runs C4's also itself on one committed row of each kind,
   `ALSO_CORE`, the anchor cell's twin, point 1, the anchor cell restated at 12, point 9,
   and the no-waiver point issued 13 months on, point 21, by default, and on every committed
   row with `JPLIB_SEC_FULL=1`, the stand-in's check still on every row of either run; a
   kind dropped from `ALSO_CORE` fails it (R7, R8). The module stands past five minutes, as
   §4's M11 decision allows (*Measured*).
9. *§4's decisions at M7's review*, read at `bec5535`, hold without a change. Every
   Reference a whole kind of point never reads is refused by name on every point when it is
   not a finite number, `proj_len()` refusing each Reference any point reads, every point or
   some, in M5's form: the four bounds, the two terminal ages, `cancer_death_share` whatever
   the switch, the 先進医療 and 退院一時金 References, `lapse_canc_factor` and the 定期 repricing's two
   among them. The expenses, the two commission rates and the inflation, which every point
   reads, are held, failing `check_net_cf`, as the held-values test asserts on every
   committed point. And each cell that reads a history column is held by value: the opening
   shares by `pols_healthy_frac`, `pols_open_frac`, `pols_locked_frac` and `unlock_frac`,
   and the cycle ledger's check; the in-situ allowance by `insitu_avail` and `insitu_used`;
   the two ledgers by `treat_months`, `adv_paid` and `adv_cap_eff`, and by `proj_len()`'s
   refusals of a ledger past its cap, written so; the flag by `adv_cap_eff`; and the lapsed
   share, the cohort's share and the premium factor by `lapse_cum`, `cohort_frac` and
   `premium_factor`, each asserted by the K14 tests on a row read from S under References of
   its own or on a value written to the table.

*The rework's faults.* Ten, each injected into a scratch copy of the repository's tools,
workflow and jplib by the C step's fault script, one at a time, and each run held to the
tests meant to catch it: all ten caught, R1's second run, R3 and R6 on a build. R1 to R8
ran on the rework's tree before the NaN-residual test gained its point holding a cohort,
which none of their selections runs, and R9 and R10 on the final tree.
- *R1, the review's F1, `pols_locked_init` without its `proj_len()`*: the pipeline-lags
  test, the first case's reader at lag 5 answering where a refusal was meant, in 3 s; and on
  a build the compiled refusal test, modelx answering `pols_locked_init(5)` and `net_cf(0)`
  on the case's point, in 273 s. *R9, the same again*: the NaN-residual test, the residual
  on the anchor cell at 12 answering where the frame refuses, in 2 s.
- *R2, a horizon's fraction accepted in modelx*, `Data`'s whole-number check dropped: the
  horizon test, 12.5 refused as the future point issued past it, not by name, in 3 s.
- *R3, the compiled cut unlisted*, the horizon's two fractions dropped from `UNHELD`: the
  compiled refusal test, its hold of `UNHELD` to the values its cases leave out finding the
  two, in 271 s.
- *R4, the label raising on a numeric id*, as at `570151b`: item 2's new test,
  `test_the_label_is_str_of_its_column_and_refuses_nothing`,
  `ValueError: invalid policy_id`, in 2 s. `MALFORMED`'s two `policy_id` cases pass it,
  `Data` refusing such an id before the label is asked, which is why that test reaches the
  label past `Data`'s checks.
- *R5, `Data`'s `policy_id` refusal dropped*: `MALFORMED`'s blank id, in 4 s.
- *R6, the label's return type left to the sample*, `spec_sec.py`'s entry dropped: C3,
  `test_every_projection_cell_compiles_to_a_c_type`, on a build, `policy_id` returning `str`
  where a reporting cell that refuses nothing returns `object`, in 160 s.
- *R7 and R8, the cut dropping a kind*, `ALSO_CORE` without its future row and with that row
  a second derived one: the codes test, its kinds against the committed table's, in 22 s and
  21 s.
- *R10, the residual asking `proj_len()` first*, Term's form: the NaN-residual test, the
  twin's residual refused where it is NaN, in 2 s.

*J6.* By default the rework runs C4's also itself on `ALSO_CORE`'s three committed rows, not
on all 25, and adds two tests, the label's and the no-lives row's, each a kind of its own:
414 pass by default and 398 skip, in 472.6 s at the gate, past J6's five minutes, as §4's
M11 decision allows, and 812 pass on the full grid, in 1,339.0 s. The codes test takes 9.5
s, where it took 26.4 s in the review's run, and the 14 tests the C step added that run by
default 17.7 s, where they took 33.9 s; the no-lives test takes 18.1 s, the label's 0.2 s,
and the NaN-residual test's new assertion about 3 s. The run is slower than the review's
426.0 s mostly for the machine's sake: the 66 tests both runs share, those two aside, took
435.1 s against 394.1 s, 10% longer, the machine's speed moving with the hour (*Measured*).
What each further cut would save is under *Measured*.

*The rework's gate*, on `7b94ad7` on `3403cf1`, on `a3b4365`, the two commits as they stand,
`git rebase claude/sharp-galileo-4xqc1l` first and last finding the branch up to date, its
base `bec5535`; each run alone on the 4-CPU machine, the 1-minute load 0.24 to 1.09 as each
started. A first start of the shard, on the second commit before the residual's scope was
put into it (item 6), was stopped four minutes in and is not counted.
- The `cancer` shard, `JPLIB_REQUIRE_CYTHON=1 -m cython`: by default 16 passed in 13 min 34
  s (813.9 s; 820.2 s wall), its peak 2,737 MiB, its tree's 3,044 MiB, the load 0.24 at its
  start, the splice grid's comparison 258.0 s of it; under `JPLIB_SEC_FULL=1` 16 passed in
  23 min 29 s (1,409.5 s; 1,416.1 s wall), 2,737 and 3,043 MiB, the full grid's comparison
  824.1 s of it; the stack test's warning naming its bracket, 256 KiB and not 192, as at the
  C step. The `toolchain` shard: 1 passed, in 54.1 s by default and 49.7 s on the full grid,
  its peak 368 MiB.
- The module, `-m "not cython"`: by default 414 passed and 398 skipped in 7 min 53 s (472.6
  s; 486.5 s wall), its peak 3,952 MiB, the load 0.93 at its start; on the full grid, under
  `JPLIB_SEC_FULL=1 JPLIB_REQUIRE_DOCUTILS=1`, 812 passed in 22 min 19 s (1,339.0 s; 1,351.5
  s wall), its peak 3,959 MiB. Neither warns. It collects 825, 812 without the compile
  tests.
- jplib's suite without the SEC modules, `-m "not cython"`, 1,466 passed, 16 skipped and 19
  deselected, in 15 min 13 s (913.3 s; 916.9 s wall), its peak 3,172 MiB, where M7 left
  1,460, 16 and 16: Cancer's C step adds six cases there that run without the compiler, its
  five conventions' cases at stage EC and its floor's scope test, and three compile tests,
  deselected.
- Python 3.11, the venv: `test_model_conventions_jp.py` and
  `test_compiled_conventions_jp.py` whole, 514 passed and 34 skipped in 7 min 51 s (471.0 s;
  480.3 s wall), its peak 2,878 MiB, the two modules collecting 548, Cancer's nine cases at
  stage EC beside the 539 they collect at `bec5535`; the `test` job's 3.11 step as the
  workflow writes it, 10 passed and 23 skipped in 4 min 58 s (297.9 s; 314.2 s wall), its
  peak 2,907 MiB, Cancer's guard test passing and its three others skipping at the guard, as
  at the C step.
- `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the seven jplib SEC
  models, `Term_JP_SEC`, `IncomeTerm_JP_SEC`, `WholeLife_JP_SEC`, `Endowment_JP_SEC`,
  `Medical_JP_SEC`, `Cancer_JP_SEC` and `FXWholeLife_JP_SEC`: each current, and its
  fingerprint reproduced; Cancer's in 17.6 s and 29.1 s, their peaks 580 and 1,732 MiB.
- `check_sec_harness.py`: 149 statements compared, uklib's 76 and jplib's 67 set aside, M7's
  66 and Cancer's `_cancer_claims_total`.
- `doccheck.py`, 577 pages and 0 warnings or errors, in 4 min 25 s (264.7 s wall), its peak
  1,644 MiB; `gen_scaffolding.py lifelib/libraries/jplib --dry-run` 0 files; `md_lint.py`
  over jplib 0. The page test,
  `test_the_runner_and_its_page_build_with_the_library_s_own_tool`, 6 passed, a model each.
- The rework's ten faults, above.
- C6 was not rerun: no change touches the projection's speed, `Data`'s two new checks
  running once a read of the table and the label returning `str()` of its column where it
  returned the column.
- No CSV changed, so no names search was due.
- At landing, `7b94ad7` fast-forwarded onto `claude/sharp-galileo-4xqc1l` from `bec5535`:
  `check_sec_harness.py`, 149 statements compared, 77 and 76 set aside and 77 and 67;
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for the seven jplib SEC
  models, each current and reproducing its fingerprint; `md_lint.py` over jplib 0;
  `gen_scaffolding.py --dry-run` 0 files; jplib's tests collected, 6,030; the module's
  tests the rework changed or added, `MALFORMED`'s among them, `-m "not cython"`, 104
  passed in 54.9 s; the `cancer` shard compiled, `JPLIB_REQUIRE_CYTHON=1 -m cython`, 16
  passed by default in 805.7 s from a load of 1.03, the stack test's warning naming 256 KiB
  and not 192; `doccheck.py` 577 pages, 0 warnings or errors, in 232 s; no CSV changed, so
  no names search was due; each commit's trailers present.

### 6.8 Nursing care (介護保険) — `LTC_JP_SEC` (E: M, C: M)

*Today:* the policy clock, `t = 0` the 契約日, `age(t) = x + t // 12`, frame `0 .. proj_len() − 1`,
`proj_len() = 12 (ω − x + 1)` with ω the table's last age for the sex (116 M, 118 F): 456 months
(point 8, M79) to 948 (point 7, F40). All eight points are new business, and **S has no in-force
mechanism at all**, no duration column, no `proj_start()`, no `_init` column (`model.md` says
so). Nothing can be restated through S, so E carries every state below. A scratch prototype, S's
formulas with the clock rebased and every chain based at `t = 0` on these states, reproduced S
from `d` on in 161 splices on S's 8 points and 3 variants (F40 at ten instalments with every
module on; `annuity_max = 2`; M40): every count, cash flow and rate to 2.6e-13 relative, every
residual to 3.6e-12, inflation at 0 in both. Opened on the count and the clock alone, point 1
at month 240 collects 19.9% too much premium, pays 15.8% too much lump sum and 20.7% too little
annuity (78% too little in its first year); dropping only the cohorts loses 29.0% of its
annuity (52.6% on point 8 at 120).

*E — the opening state* (D6), each a share of `policy_count`, at the start of month 0, before
that month's incidence, deaths, lapses and terminations:
- **`pols_act_init` and `care_w_init`**, the active and waived shares, summing to 1 within 1e-10
  as in IP. Neither comes from the other: rebuilt as `count × (1 − active)` the waived count
  cancels, 2.8e-10 of itself at `d = 1`, near T2's 1e-9.
- **`care_l_init`**, the lump sum paid, which is history: `pols_entry_l` draws from
  `pols_if − care_l`, so a paid life is never paid again (S's unpaid-lump-with-the-first-
  instalment rule is that nesting, with no state).
- **`care_n_init`**, S's annuity ledger, a column of its own since it is not its cohorts' sum
  (defect 1). Carried at the sum, as an extract would hold it, it moves point 1's annuity by at
  most 0.04%: the cohorts pay and terminate, and the ledger enters only the pool
  `pols_if − care_n` of new entrants.
- **`care_dem_init`**, the rider's 認知症 benefit paid; 0 without the rider or at `d ≤ 6`.
- **`lapse_cum_init` and `cohort_frac_init`**, the issued cohort's lapsed ratio and its share in
  force (Term's `cohort_frac`). SEC carries the share as a chain of its own, opened from the
  column and holding no count, and adds the share's own lapses to the ratio each month (§4,
  *Settled by Term's E step*). Not `pols_lapse(t) × cohort_frac_init / policy_count`: Term
  measured that ratio an ulp off under T4, and it divides by zero at a count of 0. Only point 8
  loads (λ 0.3), but every point reads the ratio and a blank makes the incidence `0 × NaN`, so
  both are required.
- **The annuity cohorts, the crux.** S pays `n_N(s) × care_surv(s, t)` on each cohort `s` of the
  last `12 (n_A − 1)` months and terminates the oldest, a vector the point's `n_A` sizes. They go
  in a sparse companion, `ann_cohorts_sec.csv`, in IUL's ladder shape (D8, R7). It is keyed
  `(point_id, z)`, `z` the months since the 介護年金支払基準日 at the valuation instant,
  `1 .. 12 (n_A − 1)`. The value `ann_coh_init` (the notes' `ann_coh`) is S's
  `pols_entry_n(d − z) × care_surv(d − z, d) / pols_if(d)`. `z` fixes the instalments paid,
  `⌊(z − 1)/12⌋ + 1`, the next at `t = 12⌈z/12⌉ − z`, and the last at `t = 12 (n_A − 1) − z`, so
  there is no counter column. Every cohort then survives on one product,
  `care_surv(t_entry(), t)`, since `q_C` goes by attained age and recovery is flat. At most 108
  rows a point at the product's cap of ten, 48 at five; S holds 108 live cohorts from month 108
  until `q_C` reaches 1.

`Data` refuses a `z` not whole or outside `1 .. min(12 (n_A − 1), d − waiting_mths())`, a cohort
on a point not yet in force, a care share at `d ≤ waiting_mths()`, and shares off
`care_n_init ≤ Σ ann_coh_init ≤ care_l_init ≤ care_w_init`. S holds that order in every month but
one (defect 1), the first an equality until the first termination at
`waiting_mths() + 12 (n_A − 1)`. No other history (K14): nothing escalates, is reviewed or
indexed; the premium, amounts, grades and `n_A` are issue columns, and the waiting periods and
renewal follow from `duration_mth`. S rebuilds each column above from issue at today's References,
so each takes a K14 test. The incidence needs no column: the two-term identity at the attained
age, from the logistic and its **analytic** derivative read at that age, with no prevalence
difference, no far read and no look-back across ages.

*E — rebase* (R1a), 20 sites in 19 cells: `proj_len()`'s `12 (ω − x + 1)`; `t // 12` in `age`
and `policy_year`; `t < waiting_mths()` (`inc_rate_mth`) and `t < dementia_wait_mths`
(`dem_inc_rate_mth`); acquisition on `t == 0` (`expenses`), initial commission on `t == 0` and
renewal on `t >= 12` (`commissions`); the six bases at `t <= 0` (`pols_act`, `care_w`, `care_l`,
`care_n`, `care_dem`, `lapse_cum`); `pols_if`'s `t < 0`; the three cohort reads that cross
`t_entry()`, each reading the companion before it (`pols_term`'s `t − 12 (n_A − 1)`,
`ann_count`'s `t − 12j`, `check_ann_ledger_resid`'s `max(0, …)`); and the `t + 1` reads of
`pols_if_at(t, "AFT_DECR")` and `check_pols_roll_fwd_resid`, which read `BEF_NB` at `t + 1`.
The checks' ranges stand, and nothing reads past `t + 1`. Before issue, `lapse_rate` raises
(policy year 0), and `mort_rate_base` raises at issue age 40. Above 40 it reads a younger age
silently, as `prev_*`, `f_age` and `inc_rate` do (point 1's `inc_rate(−1, "care2")` is 1.1e-4).
`inc_rate_mth` and `dem_inc_rate_mth` are right only because a negative month falls inside the
waiting test, and `result_pols` publishes three of these rates on every row: each is guarded by
`is_active(t)`.

*E — inputs, counts and caps.* Only expense inflation goes on the valuation clock, as
`(1 + i)^(t // 12)`, S's own expression, which the splice zeroes. There is no interest, discount,
FX, index or improvement. The policy clock carries mortality and the stationary incidence by
attained age, the 65 gate, lapse by policy year, both waiting periods by policy month, and renewal
from month 12. Counts keep `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` and add `BEF_NB`, exact since
new business enters active on an empty book; `pols_if = pols_act + care_w` is D5's row weight. S
charges `expense_acq` and `comm_init_pp()` flat at `t == 0`, per policy only because its count is
1: both go on `pols_new_biz(t)`.

Caps: `mort_rate`, `min(1.0, 1.25 q)`, binds at the terminal age only, and `mort_rate_care`,
`min(1.0, 2.75 q)`, from M105 and F111; both become `min(q, 1.0)`. The annual entry hazard is
uncapped and reaches 1.19 at the terminal age, but it is read as `i / 12`, so it takes no cap at
1. The monthly entry rate with its loading reaches 0.10 (point 8), and SEC caps it at 1, a
departure that moves no shipped number. Recovery and lapse have no bound in S and go complex past
1; they stay unbounded, with `Data` refusing values outside 0 to 1. `care_dem`'s
`min(pols_if(t), carried)` and the loading's `max(0.0, …)` put the bound first and lose a NaN. The
first never binds on the shipped points, the rider's ledger peaking at 17% of `pols_if`.

*Splice months:* 1; 5 to 7 (the rider's wait); 11 to 13 (age, lapse year, renewal, point 7's
不担保期間, the month-0 cohort's second instalment); 42 to 44 (point 8's lapse ratio passes 0.20
at 43); 59 to 61, 119 to 121, 239 to 241 and 299 to 301 (age 65 on points 1 and 6, then 2, 4 and
7; lapse years 6 and 21; point 7's first termination at 60, five instalments after its
不担保期間); 107 to 109 (the first termination at ten, the window full); the care cap's month and
the one before (539 and 540 on point 1); and the last two months in force, `12 (ω − x) − 1` and
`12 (ω − x)`. Not the month after the care cap first binds, where S's ledgers are `−pols_term`
and `Data` refuses the state. Variants: F40 at ten with every module on; `annuity_max = 2`; the
rider inside the 不担保期間; the state test without the company limb; a 要支援 threshold; and the
rider's `min` binding, on a heavy lapse table. T2 switches recovery, the loading and the rider on
everywhere.

*C:*
- **Tables to arrays.** `mort_table` to `[sex, age]` padded from 0, each sex's last age an int in
  place of `omega_age()`'s generator. `lapse_table` to `[policy_year]` with its last year an int,
  where S reads `max(tbl.index)` per call. The prevalence to a `Data` vector by age, built with
  `math.exp` element by element (R16), and `prev_param(name)` to three scalars. The grade shares
  to per-point vectors, and the companion to `[idx, z]`.
- **Decoding.** The grades to shares, checked `G_W ≤ G_L ≤ G_N` (point 8 has `G_W = G_L`).
  `annuity_test` to a flag and `sex` to a code. `prem_mode` and `prem_period` refused unless
  monthly and whole of life, since S reads neither. The three flags to int64, a blank refused.
- **Codes.** Timings `BEF_NB = 0`, `BEF_DECR = 1`, `BEF_LAPSE = 2`, `AFT_DECR = 3`; kinds `LUMP`,
  `ANNUITY`, `DEMENTIA`, `LAPSE` and a total.
  - S's total is an explicit left-to-right `+` of three kinds, not a `sum` (as in
    `FXWholeLife_JP_S`; the other seven jplib models use `sum`). Three kinds are non-zero
    together in 667 months, all on point 6, and in 140 of them Python's compensated `sum`
    differs from S's, so SEC keeps S's order with no Neumaier loop: R12's three-kind rule
    follows S's form.
  - `grade_share`, `prev_grade`, `inc_rate` and `inc_rate_mth` take a lower-case grade string,
    which R9's codes cannot map by name, and point 8's shared grade defeats a limb code. Either
    grade codes go through T1's `twin_arg_map`, or the projection reads S's per-limb cells and the
    four become `"engine"` cells.
- **Python in projection cells.** Only `omega_age()`'s generator and `prev_rate`'s `math.exp`.
  There is no `sum` or `round`, no comprehension outside `result_*`, no keyword call to a cell,
  no float parameter, and no Series but `model_point()`. Both cohort loops are explicit already.
- **`care_surv(s, t)`.** It is 61% of a sweep's cache, a fan of `12 (n_A − 1) + 1` chains a month.
  R15 re-keys it to `(t, k = t − s)`, `k` 0..108, keeping S's product order bit for bit. That is
  0.93 MB a point, in an outer size of its own, since caches of one outer size share one inner
  width (IP's M8); the timings (4), kinds and grades (5) share another.
- **Caches from the contract and the bounds S does not enforce.** F40 to 118 is 948 months, so
  `t` 0..1,069, ages 0..118, `z` 1..108. `proj_len()` refuses through lower-case References an
  issue age outside 40 to 79 (S raises below 40 in the table and projects above 79) and an
  `annuity_max` outside 2 to 10: at 1 S's ledger goes negative, at 0 or below `pols_term` reads
  ahead, and S's own cap test runs 60.
- **Never reached.** No report or check reaches `inc_rate_w`, `inc_rate_n`, `pols_if_at`,
  `policy_id`, `prem_mode` or `prem_period_type`; `sample_sec.py` must call them.

*S's own defects met:*
1. **The terminating cohort leaves twice.** It is in `pols_death`, and `pols_term` then removes
   its whole start-of-month count. So `care_w`, `care_l` and `pols_if` lose `c × q_C` too many,
   and `care_n` a further `c × rec`. On point 1 that is 2.1e-4 per policy issued, 1.8% of
   terminations, and 4.1% on point 8. `care_n` runs up to 0.67% below its cohorts (4.0% on point
   7, 16% at `n_A = 2`). At `n_A = 1` it is negative in 673 of 685 months, down to −3.0e-4, with
   every check passing. In the month after `q_C` first reaches 1, all three ledgers are
   `−pols_term` (−8.6e-11 on point 7). The twins keep it.
2. **`Data` validates nothing.** A blank flag reads as True, `bool(NaN)`, in all nine jplib
   models. A blank mortality rate is certain death, `min(1.0, NaN)`. An unknown grade raises deep
   in a lookup, and grades out of order project with `check_nesting` false. A `prev_ceil` above 1
   turns the incidence negative.
3. **`prem_mode` is never read,** so a semi-annual point is charged monthly, and
   `prem_period_type()`, the premium period's check, has no caller.
4. **Under the state test the cap counts per entry,** so a life that re-qualifies gets ten more,
   where `product-spec.md` allows ten over the contract; S holds no state for it. And the frame
   ends empty only because the table's last rate is 1.

*Names:* none: 73 terms (the seven carriers and their channels, thirteen product and plan names,
every document code and URL slug `sources.md` cites), searched case-insensitively in all five CSVs.

*S tests:* the conventions' `test_every_csv_beside_the_model_is_actually_read` fails with
`model_point_table_sec.csv` and `ann_cohorts_sec.csv` beside S; registered in `MODELS`, the SEC
model would also fail the `_S` suffix, the `point_id` parameter (`idx` at EC) and `INPUT_FILES`'
exact set. `test_nursing_care_jp.py` pins no CSV set, and `_fresh_copy` carries SEC files along.

#### Measurements
- **The S run.** Frames for points 1 to 8: 684, 768, 564, 864, 648, 684, 948 and 456 months.
  Both reports have `proj_len()` rows, and the four checks hold on every point. The read takes
  0.36 s, and all reports and checks 15.2 s on a model just read, at a load of 1.4 on four shared
  cores. The sweep caches 827,472 entries, 508,464 of them in `care_surv`, `t − s` at most 108.
- **Cold depth.** `net_cf(proj_len() − 1)` cold, on a model just read, by modelx's stack trace:
  693, 777, 573, 873, 657, 693, 956 and 465 levels for points 1 to 8. That is `proj_len() + 9`,
  and `+ 8` on point 7, whose path is `care_w`'s chain with a 48-deep `care_surv` at its foot.
  F40 at ten with every module on runs 957, its other chain heads 850 to 958; the horizon adds
  about 120.
- **Splice.** 161 splices, worst 2.6e-13 (point 6 at 108, a `net_cf` of −1.72), the rest below
  1e-13. Residuals are within 3.6e-12 absolute, with up to 108 cohorts, in 517 s at a load of 6 to
  8. S's ledgers are negative in the month after the care cap first binds on all ten points that
  reach it.
- **States lost**, as totals from `d`, against S:

  | Point and month | Count and clock only | Cohorts dropped | `care_l` 0 | Waiver lost |
  |---|---|---|---|---|
  | 1 at 360 | premiums +73.7%, lump +57.7%, annuity −29.5% | annuity −51.1% | lump +25.9% | premiums +73.7% |
  | 5 at 240 | premiums +49.4%, lump +36.3%, annuity −21.5% | annuity −34.5% | lump +20.8% | premiums +49.4% |
  | 7 at 480 | premiums +15.6%, lump +10.9%, annuity −5.8% | annuity −11.9% | lump +6.8% | premiums +15.6% |
  | 8 at 120 | premiums +69.4%, lump +65.0%, annuity −29.5% | annuity −52.6% | lump +37.7% | premiums +67.4% |

  Losing the rider's paid share on point 6 at 240 adds 3.1% to rider claims; restarting point 8's
  lapse ratio at 60 moves `net_cf` 17%.
- **Rates.** The care cap first binds at `t` = 540, 672, 420, 720, 552, 540, 852 and 312. The
  annual waiver entry rate peaks at 1.19, the monthly at 0.099 to 0.102. Point 8's lapse ratio
  passes 0.20 at `t = 43`.

### 6.9 Individual annuity (個人年金保険) — `Annuity_JP_SEC` (E: L, C: M)

*Today:* the policy clock from issue; `proj_len()` is `12 (n_y + k)` on the 確定年金 and
`12 (ω − x) + 1` on the 保証期間付終身年金, its last row the first month of age ω. All nine
points are new business, frames of 240 to 1,105 months. S has no in-force mechanism (no
`duration_inforce`, `proj_start()` or `_init` column), so the states below were read off its
dependency graph at 81 cut months on the nine points and two variants: every non-static node
a result, residual or check at `t ≥ d` reads before `d`. S is two count chassis joined at
`n = 12 n_y`: Term's decrement chain in deferral, three cells a month (`pols_if`,
`pols_if_at(AFT_DECR)`, `pols_if_at(BEF_LAPSE)`), then a closed form on `pols_if(n) −
pols_commute(n)`, read back from every payout month, times `max(1{guarantee}, lives_if(t)
/ lives_if(n))` on the life form. V and the module balances recurse on the anniversary `s`.

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`) and `duration_mth`:
- `lives_if_init`, the annuitant's survival entering month 0: S's `lives_if(d)` on a
  splice; 1 on a record, or 0 inside a certain period or guarantee whose annuitant died.
  It weights no flow in deferral and only as a ratio in payout.
- `av_pp_prev_anniv_init`, V(s0) at the anniversary on or before the valuation date, before
  its premium (D6's second instant; one instant on an anniversary). V(s0 + 1) on, and every
  `av_at_m` and `cv_at_m` between, follow by S's recursion (q', i_d, DB); `av_pp(s)` keeps
  its key, based at the static `max(duration_mth_init(), 0) // 12`. In payout it holds F
  through the first payout year, read only by `av_at_m`'s interpolation (below).
- On module points, at that anniversary, each present exactly where read: `apl_bal_init`
  (it moves only on anniversaries; `apl_engaged` and the premium stop derive from it and
  V); `loan_pp_init`, on rows valued after the draw at anniversary 20 (valued at it, the
  draw falls in month 0); `div_acc_pp_init`, the declared-rate history (K14).
- `annuity_amount_pp_init`, B struck at n, on rows valued after n (DIA's frozen-weight
  shape); a valuation at n takes the deferral set and strikes B in month 0. F, the factors
  and the commuted value need none: S reads them only at n.
- `surv_to_payout_init`, S's `lives_if(n)`, on life-form rows valued after n inside the
  guarantee, where `max(1, L(t)/L(n))` needs it. After the guarantee the weight is
  `lives_if_init`, so `policy_count` stays S's count and `pols_if` stays `BEF_DECR` on both
  forms (S's payout `AFT_DECR` is `pols_if(t + 1)`): no key like DIA's `survival_pols_if`.
- *K14, the locked basis.* S reads `int_rate_defer`, `int_rate_payout` and `loan_rate` from
  one table "on the current issue cohort", yet i_d moved from 0.60% to 1.00% in 2025 [S8],
  is banded by years to annuitisation [S5], and the loan rate goes by cohort [S11]. At
  1.00%, a 0.60% contract's F and B are 8.5% (anchor) to 13.8% (point 8) high, a 1.20%
  one's 4.6 to 7.6% low; i_p at 0.55% moves B 0.45% (certain) and 1.28% (life); a 2.00%
  loan moves point 8's F 4.0%. Three per-point columns (D6's locked rate), each K14-tested.
- No column for payments to date, which nothing reads (death in a certain period is
  continuation at 100% [std]; commutation is at n only), nor for the attained age: 保険年齢
  steps on the 契約応当日, so `age(t) = x + duration(t)` holds in force and `HOKEN` carries
  over; an extract on 満年齢 converts the issue age only.

*E — rebase* (R1a): about 40 sites in 24 cells.
- The clock and frame: `duration`, `proj_len()` (2). The switch at n tested on `t`:
  `mort_table_name`, `mort_be_factor`, `pols_if_at(AFT_DECR)`, `pols_lapse`, `pols_commute`,
  `expenses`' maintenance level. `pols_if` (7: frame test, base `t == 0`, `t <= n`, its read
  of month n, `n + 12k`, `t − n < 12g`, `lives_if(n)`), `annuity_pp` (3), `pols_death` (2),
  `check_annuity_total_resid` (3), `check_cv_cap_resid` (2), `premiums`' `t % 12`,
  `pols_maturity`'s `proj_len() − 1`, `policy_loans`' `12 × loan_draw_year`, `expenses` and
  `commissions` on `t == 0`, `commissions`' `12 <= t < 12m`, `lives_if`'s base `t <= 0`.
- `t` or `t + 1` as the elapsed month `u`: `claims`' `db_net_at_m(t + 1)` and
  `cv_net_at_m(t + 1)`, `result_pols`' three `*_at_m(t)`, `check_cv_cap_resid`. History
  from issue: `check_fund` over `s` from 0, `check_annuity_total` from n, `lapse_rate_mean`
  over `pols_if(12 y)`. Five anniversary bases move to the static key: `av_pp`, `apl_bal`,
  `div_acc_pp`, `div_credit_pp` (`s <= 0`) and `loan_pp` (the draw).
- R2: every payout month reads the count at n, which becomes the count at
  `max(n, t_entry)`; `claims(t, COMMUTATION)` evaluates `commute_value_pp()` every month,
  so month 0 prices B from F = V(n_y), three cells a year, 110 deep cold, and is read at
  `duration_mth(t) == n` only; `av_at_m(u)` reads V at the anniversary closing the year,
  which R2 admits (V holds no count). `annuity_due_life_factor()` is already one loop.
- Before issue, guarded by `is_active(t)`: `lapse_rate_base` raises (empty `max`);
  `mort_rate_base` raises below 18 and reads a younger age above it; silently, `lives_if`
  is 1.0, `db_at_m`, `cv_at_m`, `db_pp` and `cv_pp` go negative (−¥75,000 at u = −5), the
  surrender charge exceeds a premium, and an APL point's `lapse_rate` is 1.0.

*E — inputs, counts and caps.* Expense inflation alone moves, `(1 + π)^(policy_year − 1)`
to `(1 + π)^(t // 12)` (D7); `rate_new` is one flat rate per point, a path would go on `t`.
No improvement and no calendar year, so mortality, lapse, DB, SC, V and the switch stay on
the policy clock. Counts: S's `BEF_DECR`, `BEF_LAPSE`, `AFT_DECR`, and `BEF_NB`, a closed
form in payout. Acquisition and initial commission go on `pols_new_biz(t)`; S charges both
per policy times `pols_if(0)`, so T1 holds at any count. `mort_rate` is `min(1.0, be × q)`,
bound first, which SEC writes `min(q, 1.0)`; it binds only at ω on the life form's last row
(point 4 at 864, point 9 at 1,104, as 1.10 × 1.0). Uncapped: q' at 100% in V, which
divides by `1 − q'` (q' = 1 at the death table's ω), and the life factor's payout rates.
Lapse bounds keep S's order: `min(1.0, w × M)` cannot bind (≤ 0.12), M has its own
`min`/`max`, and the APL's 1.0 lapses the whole in-force in the anniversary month.

*Splice months:* 1, 11, 12, 13 (first CV at u = 12, second premium, renewal commission,
5% lapse), 24, 36; 119 to 121 (SC exhausted, 3%); 148 to 150 (the crossover at u = 149);
347 to 349 (last premium); 359 to 361 (払込満了: DB stops, 1%); 407 to 409 (lapse 0); 419 to
421 (the switch); 431, 432; 527, 528 (last instalment); 539. Life form: 359 to 361 and
539 to 541 (the guarantee's end), 864 and 1,103, 1,104 (the cap at ω). Modules: 167 to 169
and 179 to 181 (point 3, d = 0); 119 to 121 (point 5, full commutation); 23 to 25 and 95 to
97 (point 7, the APL engaging and failing); 11 to 13, 239 to 241, 252 (point 8, dividend
and draw). Rows after point 7's lapse or point 5's commutation owe nothing and are refused.
Variants: the life form with a loan, APL or dividend; partial commutation (S ships 100%);
g = 5, and a guarantee past ω; a female life form; dynamic lapse at its cap; a loan drawn in
the 据置期間, and one never drawn; a guarantee with its annuitant dead; k = 5 off the rider.

*C:*
- Arrays: `mort_table` to `[table × sex, age]` padded from 0 to 126 (death 18 to 109 or
  113, payout 50 to 122 or 126), one reader testing ω first; `omega_age` to an int
  `[table × sex]`; `lapse_table`'s steps (keys 0, 1, 2, 3, 10, a generator per call) to a
  step-filled `[duration]` vector and two scalars; `commute_factor_table` to `[j]` 1 to 14,
  its last key an int cell (S reads `index.max()` per call); the pricing and expense tables
  to scalars, `loan_draw_year` and `surr_charge_years` ints (S compares floats).
- Decoded: `sex`; `payout_form` to `is_life_form`; the three flags to int64, by value.
  Codes: `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3, then V's `BEF_PREM` 4,
  `AFT_PREM` 5, `AFT_INT` 6 (R9); the table names and the `pricing_basis(item)` and
  `expense_basis(item)` keys to codes or cells. `claims(t, kind=None)` gets an explicit
  total, left to right: at most two kinds are non-zero together in all 12,271 months of 16
  points, and it equals S's `sum` in every one.
- `check_mort_graduation_resid` reaches `math`, `round`, two generators and
  `makeham_coeff`'s tuple: the graduated table is precomputed in `Data` (R16).
  `mort_anchor_ages` returns a list, `sex`, `payout_form` and `mort_table_name` strings,
  `model_point` a Series; `lapse_rate_mean` takes a string with a keyword default. B's
  `float(int(·))` floors only for a gross ≥ 0 (refuse a negative `div_rate`). No float key.
- Caches, from the life form at the death table's first age, 18: `t` 12 × 108 + 1 + 120 +
  2 = 1,419 (1,395 from 20), `s` 0 to 109, `u` 0 to 1,297, `x` 0 to 126. `proj_len()`
  refuses what S leaves open: issue age 20 to 55 (S takes 18, and below it raises a bare
  `KeyError`); `m`, start age, `k`, `g` under the rider (only the unreached `tax_rider()`
  checks them); start age ≥ 50 (the payout table's first age); `d ≥ 0`; `k ≥ 1` (0 divides
  by zero); `g ≤ ω − start`; `commute_rate` and `db_ratio` in [0, 1]; `div_rate ≥ 0`.
- Never reached: `cv_pp_net`, `db_pp_net`, `tax_rider`, and `lapse_rate_mean` (`run.py`
  only); `sample_sec.py` calls each. Depth: S's chain is 3n + 10 or 11; with D5's one-cell
  count, `lives_if` is the deepest, an estimated 1,300 at the longest cover (PA: 1,391).

*S's own defects met:*
- *The life form pays the deferral 死亡給付金 on every death after the guarantee*:
  `claims(DEATH)` is `db_net_at_m(t + 1)`, ρPm in payout, times `pols_death`, which books
  all the guarantee's deaths in month n + 12g − 1. Point 4 pays ¥670,306.58 in month 359
  and ¥3,112,343.56 over its payout, against ¥3,496,190.60 of annuity; point 9 pays
  ¥1,649,842.64. No check fails and no golden pins it. With g = 0 and partial commutation,
  the commuted are paid as deaths (¥495,974.96 at n) and get no lump sum. Fix S first, or
  record the departure in T1.
- `tax_rider()` has no caller: a point claiming the rider with k = 5 projects. `bool()`
  reads a blank `apl_on` or `loan_on` as True (point 1 projects with the APL on, +¥206,829
  against −¥461,523, every check passing), and one text value in a flag column makes the
  column text, where `bool("0")` is True on every point.
- A blank `rate_new` is lost in `max(0.0, ·)`; a blank `div_rate` or `db_ratio` raises
  `int(nan)`, naming nothing; `int()` truncates 30.6 to 30. `commute_rate` 1.5 drives
  `pols_if` to −0.153, every check passing. A guarantee past ω pays 58 of 60 instalments
  while `check_annuity_total`, summing `annuity_pp` beyond the frame, passes.
- `av_at_m` publishes F falling to 0 over the first payout year (¥5,739,691.90 at 421); the
  loan compounds on in payout, capped at F; the bound-first cap and `pols_if`'s and
  `pols_death`'s `max` lose a NaN; `Data`'s docstring starts the death table at 0, not 18.

*Names:* a case-insensitive search of all seven CSVs for every publisher, brand, product,
document code and host `individual_annuity/sources.md` cites (88 terms, each also joined by
`_`, `.`, `-` and run together) found none. Its one match, `seimeihyo` in the `provenance`
of `mort_table.csv` and `mort_anchor_table.csv`, is the IAJ's own table, which is permitted.

*S tests* (as committed at 2f7b4ad; M0's J5 port of the conventions was uncommitted in the
working tree): `test_inputs_live_beside_the_model` pins the exact seven CSVs, so
`model_point_table_sec.csv` fails it; it takes uklib's subset form (§9 item 6). In the
conventions, `test_every_csv_beside_the_model_is_actually_read` admits only the model's own
References (uslib's sibling union), `test_the_name_carries_the_right_grid_suffix` (`_S`) and
`test_projection_is_parameterized_by_point_id` fail for an SEC model in `MODELS`, and
`INPUT_FILES` is exact per model. `variant_model`, the swap test and the round trips copy
`Annuity_JP_S/` and every CSV: harmless. `individual_annuity` is unique across libraries.

#### Measurements

- Frames: 540 (points 1, 2, 7, 8), 300 (3), 865 (4), 240 (5), 420 (6), 1,105 (9); `n` is
  420, 360, 180, 240, 120, 300, 420, 420, 420. Every check is True on every point. Point
  7's in-force is 0 from 97, point 5's from 121.
- A full S run: the read 0.32 s; all nine points through `result_cf`, `result_pols`,
  `lapse_rate_mean` and seven checks 4.32 s, point 9 the slowest at 1.02 s. The S module
  ran 90 tests in 13.7 s; the Annuity conventions 24 passed and 1 skipped in 10.1 s.
- Cold depths, by modelx stack trace on a model just read: `net_cf(proj_len − 1)` 1,271 on
  point 1 and 1,270 on point 9 (840 `pols_if_at`, 421 `pols_if`); 1,630 at n = 540 (F, 20
  to 65, life form); 1,702 at n = 564 (age 18, 1,297 months); 1,990 and 1,991 at n = 660
  (age 20 to 75, life and certain forms). Heads: `lives_if(1104)` 1,113;
  `annuity_amount_pp()` 110; `net_cf(0)` 109 (point 9); `loan_pp(34)` 107 (point 8);
  `apl_bal(29)` 36 (point 7).
- Frontier, 81 cuts on points 1 to 9 and two variants (the life form with a loan, dividend
  and dynamic lapse; g = 5 with 30% commutation): in deferral `pols_if_at(d−1, AFT_DECR)`,
  `lives_if(d−1)`, and `av_pp`, `apl_bal`, `loan_pp` and `div_acc_pp` at `d // 12`; in
  payout `pols_if(n)`, `pols_commute(n)`, B and `commute_value_pp()`, and `lives_if(n)` on
  the life form. `apl_engaged` and `div_credit_pp` never appear.
- K14, moving the shipped pricing References: i_d 0.60% gives F −8.52% (points 1, 9) and
  −13.84% (8); i_d 1.20% gives +4.58% and +7.58%; i_p 0.55% gives B −0.45% (points 1, 8)
  and −1.28% (9); a 2.00% loan rate gives point 8's F +3.99%.

---

## 7. Order and milestones

**The template first.** Term goes through both of its steps before any other product starts
(M1, M2). It has the renewal and the premium of the term under way, the count chain, a
companion of a length a Reference decides (the 復活 pool), the waiver, and five timing codes,
so it puts D8's companion machinery and the K14 tests through jplib's harness before the
larger products need them. What it finds that binds later products goes into its
record, under *Carried into M3 and after*.

**Then three streams,** one product at a time in each, each product E then C (J2):

- **Savings:** WholeLife → Endowment → FXWholeLife (M3–M8). WholeLife is the chassis of the
  other two, with the 自動振替貸付 cohorts as its crux; Endowment adds the waived strand;
  FXWholeLife, the widest, with the FX path and the account value's ratchet, goes last.
- **Third sector:** Medical → Cancer → LTC (M9–M14). Medical is the chassis, history alone;
  Cancer adds the locked pipeline, a companion a Reference sizes; LTC the annuity cohorts, one
  the point sizes.
- **Income:** IncomeTerm → Annuity (M15–M18). IncomeTerm stands on Term's chassis with streams
  in payment; Annuity, the largest at E, goes last. After M16 the stream holds a Term step,
  *Term's pool*: Term's 復活 pool carried in counts and per policy issued, as M15's rework
  carries IncomeTerm's pipeline (§4), at E and at C, with Term's NaN-residual tests (§4,
  *Settled by Medical's E step*).

**Landing** is uklib's (§7 there). A product adds what it needs to the shared files
(`jp_sec_support.py`, `jp_registry.py`, `conftest.py`, the two conventions suites, jplib's
`index.md`, the workflow) where it belongs, and reformats nothing already there. Each step is
built in a worktree of its own, rebased onto the branch as it stands, and its gate run on the
rebased tree before it lands.

| # | Milestone | Content | Gate |
|---|---|---|---|
| M0 | Phase 0 | §3: tools, registry, harness and its check, conventions, configuration, CI; the S-side items | every S model of the three libraries green unchanged; uslib's and uklib's SEC conventions, harness tests and `--check` tools unchanged; doccheck zero; the toolchain shard green here |
| M1 | Term E | §4, §5; `Term_JP_SEC` at stage `"E"`, the pool's companion; the fingerprint frozen after | T1–T6 and the conventions green; jplib's suite; doccheck zero; `gen_sec_points.py --check` |
| M2 | Term C | stage `"EC"`, `sample_sec.py`, `spec_sec.py`, the compile tests, Term's `cython_jp` shard | C1–C5 green here; C6 in `model-sec.md`; `gen_sec_fingerprint.py --check` |
| M3, M4 | WholeLife E, C | as M1, M2; the APL cohorts' companion; the basis per point | as M1, M2 |
| M5, M6 | Endowment E, C | as M1, M2; the waived strand; the basis per point | as M1, M2 |
| M7, M8 | FXWholeLife E, C | as M1, M2; the FX path re-based per row; the account value's chain | as M1, M2 |
| M9, M10 | Medical E, C | as M1, M2; the limits as history, with binding variants | as M1, M2 |
| M11, M12 | Cancer E, C | as M1, M2; the locked pipeline's companion | as M1, M2 |
| M13, M14 | LTC E, C | as M1, M2; the annuity cohorts' companion | as M1, M2 |
| M15, M16 | IncomeTerm E, C | as M1, M2; the streams in payment and their companion | as M1, M2 |
| Term's pool | Term E and C | the 復活 pool in counts and per policy issued, and the NaN-residual tests, after M16 | as M1, M2 |
| M17, M18 | Annuity E, C | as M1, M2; the two phases' opening states; the basis per point | as M1, M2 |
| M19 | Close | jplib's `index.md` speed table, README and MERGE lines; the carried items settled | every gate of §7 on the final tree |

M1 and M2 run alone. M3–M8, M9–M14 and M15–M18 run as the three streams.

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

**Paused, 2026-12-01.** The owner paused the work at a stopping point inside three steps,
the branch then holding every step landed through M10's rework but its C6 (`0abf441`); what
each rework had not committed stayed in its builder's worktree, off the branch. Each was
resumed at the owner's instruction and is done, finished by its builder and checked at
landing: M10, Medical's C step, the same day, its C6 and the W1 probe landed in `7fff80e` to
`ab458ba` (§6.6, *Record — M10*); M4, WholeLife's C step, on 2026-12-02, its review's six
findings and the W1 probe landed in `4f6af3b` to `b20f865` (§6.3, *Record — M4*); and
Term's pool step on 2026-12-02, its review's eight findings, the W1 probe and IncomeTerm's
three items landed in `5af9406` to `5e94fe1` (§6.1, *Record — Term's pool*).

The owner then started M5 and M11, the savings and third-sector streams' next steps, on
2026-12-06. Both are done: M5, Endowment's E step, its review's six findings answered in
`35e0d22` and `3ead58e` and landed with it (§6.4, *Record — M5*); and M11, Cancer's E step,
on 2026-12-07, rebased onto M5, its review's thirteen findings answered in `570498d` and
`7471cde` and landed with it (§6.7, *Record — M11*). M6, Endowment's C step, which the
owner started on 2026-12-07, is done too, its review's six findings answered in `efdf168`
and `f1c29c5` and landed with it (§6.4, *Record — M6*). The owner started M7 and M12 on
2026-12-08. Both are done: M7, FXWholeLife's E step, its review's nine findings answered in
`efa1019` and `4233c4a`, the ninth in §6.5, and landed with it (§6.5, *Record — M7*); and
M12, Cancer's C step, rebased onto M7, its review's eight findings answered in `3403cf1`
and `7b94ad7`, the fifth by the coordinator's decision that it land before the dispatched
run, and landed with it (§6.7, *Record — M12*). The owner started M8, FXWholeLife's C step,
on 2026-12-10; it is done, its review's six findings answered in `bed7f7f` and `c747428`
and landed with it (§6.5, *Record — M8*). Nothing is running. The streams' next steps, M13
and M17, start at the owner's instruction. Before M14, the owner's dispatched run of the
Tests workflow, its `cython_jp` shards among them, would give the stack's bracket on CI:
the deepest chains are Medical's at 312 KiB here, WholeLife's and FXWholeLife's at 280 and
Cancer's at 240, 3.28, 3.66 and 4.27 times under the 1 MiB the tests assert.

---

## 8. Risks

uslib's K1–K9 and uklib's K10–K14 hold here as written: K1 (modelx-cython 0.1.0, pinned), K2
(memory), K3 (knife edges), K7 (tests that need modelx), K8 (packaging), K10 (two harnesses
drift, now three), K11 (cohorts in C), K12 (a chain on the stack), K13 (bound-first caps) and
K14 (history the splice cannot see). What jplib changes or adds:

- **K4 — Future new business.** No product's analysis found it disproportionate (Term at most
  840 rows, IncomeTerm 120 months on an 899-month frame). FXWholeLife's future rows read a
  re-based FX path, as FIA's do. D4's fallback stays available.
- **K5 — Wide interfaces.** FXWholeLife opens on seven columns, Annuity on ten, Cancer on
  eight and a companion; WholeLife's and LTC's companions reach 99 and 108 rows a point. Each
  column is documented in `model-sec.md` with the instant it is measured at.
- **K6 — CI time.** jplib adds 27 `sec_jp` legs and 20 `cython_jp` legs to a matrix of 111
  jobs. The gates here are local (§7); a dispatched run's times are recorded when one is made.
- **K15 — Frames to the terminal age on the stack** (H4). Six products run about 1,200 months
  from issue, 1,310 with the horizon, and their chains, at one cell a month, about as deep.
  uklib blocked WOL's and WP's by policy year at 292 KiB. Each C step measures its cold chain's
  stack on this machine first, and blocks by policy year where the 1 MiB test has less than a
  factor of 2 to spare.
- **K16 — The splice's cost** (H8). Each module's core is cut to meet J6's five minutes and its
  core-reach test holds what the cut keeps.
- **K17 — The basis per point** (H3). A column that S holds as a Reference changes what T1
  compares and what the generator writes; on every twin and derived row it equals S's
  Reference, and a K14 test projects a point whose basis departs from it.
- **K18 — Harness changes reach three copies.** A product that needs the shared harness
  changed, as Medical's variants may (a derived row that sets a model-point column), changes
  uslib's, uklib's and jplib's copies alike, each library's harness tests passing, or lists the
  divergence in `tools/check_sec_harness.py` with its reason.

## 9. Decisions to confirm

Each has a recommendation, and each is taken as recommended (Status). Items 1 to 4 and 6 are
uklib's §9 items 1, 2, 3, 4 and 7 for a third library.

1. **Sequence (J2).** Each product E then C, back to back, after Term's two steps as the
   template, in the three streams of §7. *Recommended.*
2. **The harness (J3).** A copy, `jp_sec_support.py`, held to uslib's by
   `tools/check_sec_harness.py` in CI; jplib's tests read no other library's harness.
   *Recommended.*
3. **Future new business (D4).** On all nine, with a horizon of 120 months. *Recommended.*
4. **The clocks of inputs (D7).** Expense inflation moves to the valuation clock on all nine;
   FXWholeLife's FX path moves from S's policy year to the valuation clock, each restated and
   future row reading its own re-based copy as FIA's do, the twins unchanged; every schedule,
   table and the basis fixed at issue stay on the policy clock. *Recommended.*
5. **S-side items in M0** (H5, H6, H7), each in a commit of its own: the caps bound second,
   bit for bit, with `test_mortality_caps_jp.py`; the product modules' CSV-set tests in subset
   form; Endowment's option names renamed; and, from M0, S's count as a column (item 14).
   The blank flag (H5) is refused in each SEC model's `Data`, S left as it is, as uklib left
   PA's. *Recommended.*
6. **Test depth (J6).** The settled forms from each product's first commit, a core by default
   and the full grid under `JPLIB_SEC_FULL=1`. *Recommended.*
7. **S's other defects** (H9) are refused in the SEC models only, where they are states S
   should never reach, as uklib's G9 were. *Recommended.*
8. **The five defects that move numbers** (H9) are kept in both models, so that T1 and T2 hold
   without exemptions, and each is recorded in its `model-sec.md`'s departures table, as
   uklib's M1 first kept Term's waiver incidence base. Fixing an S model moves its technical
   notes' goldens, and is the owner's decision, made product by product. A combination S gets
   wrong that no twin needs, such as WholeLife's loan drawn before a 払済 conversion, is
   refused in the SEC model. *Recommended.*
9. **Endowment's keys** (H7). In M0, a commit of its own renames the keys `S_0_1` and `J` by
   design and rewrites `provenance` to cite [S10] without the option names, in the CSVs, the
   S model, its technical notes and `test_endowment_jp.py`; the prose that describes the
   source keeps the names. *Recommended*, as uklib renamed WP's key.
10. **History as opening state** (K14, uklib's item 5), wherever a note finds it: Term's premium
    of the term under way, IncomeTerm's and LTC's streams in payment, Medical's and Cancer's
    limits used and benefits paid, Cancer's 定期 premium factor, FXWholeLife's yen premium at
    issue, Annuity's annuity amount. *Recommended.*
11. **The basis fixed at issue is the point's** (H3, K17). WholeLife's, Endowment's and
    Annuity's surrender-value and pricing bases are model-point columns, as D6 makes a locked
    rate, each named for the S Reference or table value it replaces, read by an accessor cell,
    and equal to S's on every generated row. *Recommended.*
12. **A module that ships off keeps its state** (§6.1). Where S tracks and publishes a state
    whatever a switch says, as Term's 復活 pool, the SEC model carries it on every point in
    force, since T2 compares every state S publishes and a Reference can switch the module on
    at the valuation date. *Recommended.*
13. **A stock in payment is a count beside `policy_count`** (§6.2, §6.8), as WOL's paid-up count
    is, not a ratio to it: a point whose policies have all claimed has a `policy_count` of 0
    and streams alone. *Recommended.*
14. **S's count is a model-point column** (M0). The harness builds each SEC table from its S
    table, renaming S's `pols_if_init` column to `policy_count` (D5), and refuses a table
    without one. All nineteen uslib and uklib S tables carry the column; none of jplib's
    nine did, each counting one policy in a cell, a Reference or a literal at the base of
    its count chain. So in M0 item 0 each jplib S table gains the column, 1.0 on every
    point, read by a `pols_if_init()` cell, every number bit for bit; Cancer's cell takes
    the voided share off it as S's does now. The three copies of the harness are left as
    they are, rather than taught to take a table without a count. *Recommended*, at M0.
