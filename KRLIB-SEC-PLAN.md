# Plan — `*_KR_SEC`: krlib models that run in force, then compile

**Status:** Accepted 2026-12-20, written under the owner's instruction to develop krlib's
`_SEC` models by the uslib, uklib and jplib precedent; §9's decisions are taken as
recommended, each one the decision JPLIB-SEC-PLAN.md §9 confirmed for jplib where the two
libraries share it, and each §6 note's *Decided* list as its analysis recommended. §1's
findings and §6's per-product notes come from ten analyses of the S models, made before any
SEC code. Like the three plans before it, this document is both the specification and the
record: each milestone records what it actually did, including where the implementation
departed from the plan.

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

Each product note in §6 comes from a read of its S model, notes and tests; a run of every
shipped point with every check; cold depths by modelx's stack trace on a model just read; and
a scratch prototype of the E model, S read and rewritten in memory on the valuation clock,
whose restated rows were compared with S from the restated month. Ten analysts ran beside
each other on the shared 4-CPU machine, at loads of 5 to 9. The prototypes were not kept;
the measurements are quoted where they are used, and each note ends with its own. Each note
closes on the decisions its analysis asked for, taken as recommended (*Decided*).

**I1 — No krlib S model runs in force.** All ten project new business from issue on the
policy clock: no `duration_inforce`, no `proj_start()`, and no `*_init` column but the count
issued, which three tables carry (`CI_KR_S`, `Immediate_KR_S`, `VA_KR_S`) and seven do not,
their `pols_if_init()` returning the literal 1.0, `Cancer_KR_S`'s `1.0 − void_prob()` (since
M0 item 0 every table carries the column, 1.0 on every point, which the cell reads: *Record —
M0 item 0*). So E adds running in force to every product, every S point's twin is new business at `t = 0`, and
T2's restated rows are the only check of an opening state, as in jplib (H1).

**I2 — Every product carries state or history that S recomputes from issue.** Each prototype
reproduced S from the restated month once it carried the columns its note lists, and each
state dropped still passed every S check but one (Pension's survival inside the guarantee):

| Product | Opening state beyond `policy_count` and `duration_mth` | Companion | Prototype |
|---|---|---|---|
| Term | the premium of the term under way (K14), the waived share | the 부활 pool by vintage, ≤ 36 lags | 143 rows a pass, three passes, to 4.3e-16 |
| WholeLife | the waived strand, the loan, the account, the basis (예정이율, 최저보증이율, 가산금리) | the 부활 pipeline, ≤ 12 lags | 322 rows, bit for bit |
| CI | the pre-CI count, the waived share, the loan; the 예정이율 | post-CI cohorts by claim month, ≤ 1,032 | 580 rows to 1.6e-13, but three rows of S's cohort defect |
| Medical | the two premium bases, the band mix, the 무사고 share, the prior claim, the year's premium, all K14 | — | 878 rows, bit for bit read round-trip |
| Cancer | the healthy share, two ultimates, the 유사암 availability, the account, the premium factor | diagnosed cohorts by lag, ≤ 60 | 138 rows to 4.9e-13 |
| LTC | the healthy, light, care and dementia shares; the basis (예정이율, 해약공제) | annuity cohorts by months in care, ≤ 119, three columns | 533 rows to 1.3e-12 |
| Child | the payer's waived strand, a second count; four once-only benefit ledgers (K14); the surrender-charge cap fixed at issue | — | 794 rows, bit for bit |
| Pension | the fund, premiums paid, the loan, dividends, survival; in payout the amount, the 평가액, the survival at the switch, the struck table; the ladder and the vintage | the 공시이율 paths, re-based per row | 331 rows to 9.1e-13 |
| VA | the fund value per fund, the strike, the withdrawals to date; in payout the annuity and the annuitised count | — | 285 rows, bit for bit |
| Immediate | the survival, the persistency, the fund, the life strike (K14) | — | 462 rows, bit for bit |

The shapes jplib met recur: a vector whose length a Reference decides (Term's pool), one whose
length the point decides (CI's cohorts, LTC's annuities), one whose length S's own formulas fix
(Cancer's 60 lags), a second count strand (WholeLife's waived policies), a stock beside the
count (VA's annuitised count); and so does history a splice cannot see (Term's premium of the
term under way, Medical's premium path, the struck annuities of Pension, VA and Immediate).
Two are new. Medical, the repository's only indemnity contract, keeps **all of its memory in
the premium**: every limit resets at the anniversary and is applied to the year's
expectation, so there is no benefit ledger to carry, the inverse of jplib's Medical. And
Term's history reaches a `Projection` Reference: the 적용이율 that prices the shortened-pay
premium reprices the term under way, which jplib's Term had no case of.

**I3 — A basis fixed at issue is held model-wide** in four products: WholeLife's 예정이율,
최저보증이율 and 가산금리; CI's 예정이율 and loan rate; LTC's 예정이율 and 해약공제 basis;
Pension's 최저보증이율 ladder and annuitant-table vintage. A real block holds contracts of
several vintages, and one projected on the shipped basis is off by up to 75.6 % in its account
(WholeLife at 5.0 % against 2.50 %) or 38 % in its annuity (Pension on another ladder). Each
becomes the point's (§9 item 11). VA's fee stack and ladder stay model-wide by decision: no
cash flow reads its ladder past the first year.

**I4 — Chains several cells a month, on frames to the terminal age.** S's count chains run
two to five cells a month (Term four, Medical five, WholeLife, Cancer and LTC two) and VA's
fund seven. Frames run to 1,452 months (Pension from issue age 0), 1,212 (WholeLife from 15), 1,201
(Child, from the 계약일 in utero), 1,152 (CI) and 1,141 (Cancer with the horizon). Cold `net_cf` depths in S reach 5,473 (VA),
3,412 (Term) and 3,000 (Pension). One cell a month brings each prototype to its frame plus
about 8 to 12, an estimated 190 to 342 KiB of C stack at the precedent's 240 bytes a level:
inside jplib's 320 KiB landing rule but for Pension's survival chain and Child's frame, which
sit at it, and
CI's three pricing recursions, which S runs backward from the frame's end and which need 554
KB cold unless blocked by policy year, as uklib's WOL and WP were (K15).

**I5 — Caps bound first and flags read with `bool()`,** as jplib's H5 found. Twenty-eight
caps are written bound first: ten in CI, nine in LTC, four in WholeLife, three in Term, one
each in Cancer and Pension; Medical, VA, Immediate and Child write none. M0 item 0 puts every
one bound second, bit for bit. A NaN mortality factor
then reads as certain death with every check passing. `bool()` reads a blank flag as True in
Term (four flags), LTC (two) and Pension (three), and one text value in a flag column makes
`bool("0")` True on every point; Medical's and Child's `bool(int(...))` raise on a blank
instead, and read 0.5 as off.

**I6 — The tests assume S alone, and five of krlib's slugs are another library's.** The
conventions assert the `_S` suffix and the `point_id` parameter, that every CSV beside a model
is read by it, and krlib's two provenance rulings on every CSV but `model_point_table.csv`,
which every generated table and companion breaks (KR5). Eight of the ten product modules, all
but LTC's and Immediate's, pin the exact CSV set beside their model or write a table beside
the shipped model. `Medical_KR_S`'s table has no `policy_id`,
which the harness's generator requires. `term_life`, `whole_life`, `cancer`,
`immediate_annuity` and `variable_annuity` are uslib's or jplib's slugs too (KR4).

**I7 — Four products' inputs name a source's options.** `Term_KR_S`'s `prem_rate_table.csv`
names [S6]'s plan options `1형(기본형)`, `2형(보장추가형)` and `online 갱신형_기본형` in five
`provenance` cells; `LTC_KR_S`'s `incidence_table.csv` names [S1]'s `1jong (ilban-gaip)` in
six; `CI_KR_S`'s `ci_incidence_table.csv` shortens [S4]'s menu to "3대-to-17대" in 172; and
`Child_KR_S`'s `lapse_table.csv` names [S1]'s plan options, 미지급형II and 1형(표준형) and
2형(계약전환형), which the analyses' searches missed and M0 item 0's review found. M0 rewords
each by design (§9 item 5), as jplib's M0 renamed Endowment's keys. Otherwise no
input names a company or a product: the analysts searched every column of every CSV for 60
to 200 terms a product, and a script that draws a product's terms from its `sources.md` finds
none in any of the ten.

**I8 — The suites.** krlib's S suite ran 1,701 passed and 10 skipped in 436 s here
(2026-12-20), at a peak of 7.75 GiB, against jplib's 1.5 GiB. The conventions module alone
peaks at 6.78 GiB (290 passed, 10 skipped, in 349 s), every product module at 2.3 GiB or
below (CI's at 3.2 GiB from M0's count test), so
the suite's peak is the conventions' sweep of every model, which each SEC model's twin
widens (K21).

**I9 — S's own defects, met on the way.** Each is listed in its note. As jplib's H9 were,
they are refused in the SEC model's `Data` or `proj_len()` where they are states S should
never reach, and S is left as it is (§9 item 7):
- `Data` validates almost nothing in any of the ten, and no model enforces its product's
  bounds on ages, terms and menus.
- Rates past 1 give complex counts with every check passing (Term, Medical, WholeLife,
  Pension, VA, Immediate), and blank bounds read as no bound (Medical's limits, CI's floor).
- Checks that cannot fail on what they claim (Term's waiver reset and decline timing, four of
  Pension's, two of LTC's, two of Child's, Immediate's surrender value), and tolerances not
  scaled by the count, which fail from 10⁶ to 10⁸ policies.
- `Immediate_KR_S` opens both its survival and its persistency at the count, so the count
  enters squared where they meet; no golden moves, every point counting 1.

Defects that move numbers S's goldens or twins pin are kept in both models and recorded (§9
item 8): Term's acceleration deducting twelve months of premium near 납입완료, WholeLife's draw
month un-netted, LTC's rider ledger on the dementia mortality alone, Child's void refund of
the undiscounted premium, Pension's dividends compounding past the switch (blank on payout
rows), and Medical's limit factors rounding to 1 − 2⁻⁵³.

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

### Record — M0, items 1 to 6, done 2026-12-20

Built as §3 lists them, items 1 to 6, in fifteen commits, `09beb37` to `d9dbec8`: built
on the plan's commit `1ea747b` in a worktree of their own, and landed on
`claude/dreamy-newton-23mpnk` after `c62f280`, the plan's findings, unchanged but for
their hashes, which this record gives as landed. Item 0, the
S-side items, was left for its own builder, as the brief has it. One agent built the six in
a worktree of its own and injected faults into scratch copies of its own work: 95 in all,
of which 94 fail the test meant to catch them, and one, a krlib-only edit to krlib's copy of
the build tool, passes every test, as KR4 accepts. So no fault called for a new test;
`8175e1e` adds one the port showed missing, before the faults were run (*Departures*).

| Item | Commits |
|---|---|
| 1, tools | `8797bea`, `c3102e3`, `6ad42de`, `73e0ae8` (with item 3), `c475bfb` |
| 2, registry | `09beb37` |
| 3, harness | `afa32f6`, `73e0ae8`, `20ab3ec`, `8175e1e` |
| 4, conventions | `407afcc`, `aed7dc7`, `d9dbec8` |
| 5, configuration | `a5b5eaa` |
| 6, CI | `ad82ffb`, `ad07164` |

In order: `09beb37` the registry; `8797bea` the build tool at krlib's root; `c3102e3` the
folder names krlib shares; `6ad42de` the selector; `afa32f6` the harness copy; `73e0ae8`
the check and its krlib tests; `c475bfb` the tag and the generators' prose; `20ab3ec` the
harness tests; `a5b5eaa` the configuration; `407afcc` the conventions; `aed7dc7` the
toolchain test; `8175e1e` the tag's test; `ad82ffb` the workflow; `ad07164` jplib's 3.11
test narrowed; `d9dbec8` the compiled conventions. 25 files, 11,259 lines added and 313
removed.

**What exists now.**
- *The tools* (item 1).
  - `tools/sec_libraries.py` maps `_KR_` to krlib, `kr_sec_support` and `kr_registry`
    (`c475bfb`). `gen_sec_points.py` and `gen_sec_fingerprint.py` read a `_KR_` name through
    it and change in their prose and the fingerprint tool's help alone. On `Term_KR_SEC`,
    which no spec or registry entry names yet, each exits 2, saying so: the points tool "no
    SecSpec is registered ... (registered: none yet)", the fingerprint tool "'Term_KR_SEC'
    is not a model kr_registry.MODELS registers"; a name with no tag, `Term_XX_SEC`, exits 2
    naming the four tags.
  - `tools/check_sec_harness.py` holds krlib's copy, the fourth file and the third copy
    (`73e0ae8`): `KRLIB`, and a `COPIES` entry with krlib's three spellings, `kr_registry`,
    `KRLIB_` and `_kr_sec`. With no argument it compares the three copies and reports each
    on its own; its first line, prose and usage name three copies, and its description
    KR3. krlib's copy agrees with uslib's over 149 statements, with 77 and 1 set aside.
  - `build_sec_cy.py` at krlib's root is jplib's byte for byte (`8797bea`). The docstring
    the four copies share names four libraries, gives krlib's usage line
    (`python build_sec_cy.py term_life  # krlib's Term_KR_SEC, from M2`), says `term_life`
    names krlib's product in krlib's copy, and cites KR4; the argparse description cites
    KR2. The four stay byte for byte (`cmp`), changed in all four at once; nothing holds
    them to each other (KR4).
  - `tools/build_sec_cy.py` and `tools/bench_sec_cy.py` keep their lookup and change in
    text alone (`c3102e3`): the five slugs krlib shares, and from which krlib SEC model's E
    step each bare name is refused. On a scratch tree with stand-in `_system.json` folders,
    the lookup refused `term_life` and `whole_life`, naming jplib and uslib, and found
    `cancer` in jplib and `immediate_annuity` and `variable_annuity` in uslib; with five
    krlib SEC folders added, it refused all five, naming each library. uslib's SPIA and VA
    pages time `uslib/immediate_annuity` and `uslib/variable_annuity`.
  - `tools/select_libraries.py` gates krlib (`6ad42de`): `GATED` gains it, so `outputs()`
    writes a `krlib` flag; its examples gain a krlib-only selection, krlib's flag on a
    jplib-only selection and on a shared file's, and on an empty one: 16 examples, from 13.
    Run on `1ea747b..HEAD` it writes `krlib=true`.
- *The registry* (item 2, `09beb37`). `kr_registry.py` gains jplib's `meta`, `is_sec`,
  `_parameter`, `point_keys` and `projection`, each the same as `jp_registry`'s by `ast`,
  docstrings included, with `import operator`; the docstring paragraphs on the SEC keys and
  on why `point_keys` exists, `closing_pols_if` left to §6 to find; and the `MODELS`
  comment's example entry, `Term_KR_SEC` at stage E. No SEC model is registered.
- *The harness* (item 3).
  - `kr_sec_support.py` (`afa32f6`) is generated from `jp_sec_support.py` by a script kept
    in the scratchpad, `m0/gen_kr_sec_support.py`, whose `--check` says the committed file
    is its output. Of jplib's 5,381 lines it keeps the 1,157 before the product specs (1,158
    in krlib's, whose docstring is a line longer) and the 2,411 after; the 1,811 between
    become 10, an opening comment and `SEC_SPECS: dict[str, SecSpec] = {}`. It spells
    `kr_registry`, `KRLIB_` and `_kr_sec`, and its prose names krlib's modules, jobs and
    model: ``cython_kr`` five times, `test_cython_toolchain_kr.py`,
    `test_compiled_conventions_kr.py` three times, ``sec_kr``, `"Term_KR_SEC"` and
    `test_model_conventions_kr.test_every_model_point_projects`. 3,581 lines, none past 92
    columns.
  - `test_sec_support_kr.py` (`20ab3ec`, `8175e1e`): jplib's 93 harness tests on Term_KR_S,
    every expectation derived again (*Departures*), with the generator run on a counted copy
    of Term_KR_S's table; and one more, `test_the_sec_tools_read_a_kr_name_as_krlib_s`: 94.
  - `test_check_sec_harness_kr.py` (`73e0ae8`): 129 tests, jplib's 88 shared cases in
    krlib's spellings and 41 of the fourth file: a name that gives no library; krlib's own
    copy held to its file and spellings, reading no other library's; another copy's
    spelling in a copy's code, five placements for each of four pairs, krlib's in uklib's
    and jplib's and theirs in krlib's (20); the two spelt names; with no argument, each of
    three synthetic copies compared, a finding in one hiding none in another, a refused copy
    hiding nothing, a missing copy refused (12); and five `DIVERGENCES` cases.
- *The conventions* (item 4).
  - `test_model_conventions_kr.py` (`407afcc`) is generalized by section, krlib's rulings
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
  - `test_compiled_conventions_kr.py` (`d9dbec8`) is jplib's whole, read for krlib and
    inert until M2: 21 tests, 7 passing (the build tool's directives and pin, C4's `also`
    comparison, the cython job's shards and its skip and collection, the harness step, and
    the wiring of krlib's jobs) and 14 skipping, 12 on empty parameter sets and the 3.11 and
    `sec_kr` job tests, which wait for a krlib SEC module. `HELD_BEFORE_THE_GUARD` is empty.
    Its 3.11 test holds the step's krlib node ids to krlib's guarded tests and every node id
    to uklib's, jplib's or krlib's tests.
  - `test_cython_toolchain_kr.py` (`aed7dc7`) compiles Term_KR_S with krlib's build tool
    and holds every frame of every point to modelx's, within `rtol=1e-12`, as jplib's does.
    Its spec's sizes come from product-spec.md's contract: issue at 19 to 65 in 보험나이; a
    년만기 term of 10, 20 or 30 years or a 세만기 term to 60, 65, 70, 80 or 90; 갱신형
    10-year cycles to the ceiling at 80; a 납입기간 of the whole term, 10 or 20 years. So the
    longest frame is 71 years, the oldest age 94 and the most cycles 7, and the sizes are
    `("t",)` 854, `("k",)` 9, `("x",)` 96 and `("x", "m")` (96, 73). A shipped point
    outside the contract is refused before anything compiles, saying how.
- *The configuration* (item 5, `a5b5eaa`). krlib's `conftest.py` registers the `cython`,
  `sec_full` and `docutils` markers, and gains jplib's `sec_build` fixture and two hooks
  read for krlib: the shard (`KRLIB_CYTHON_SHARD`, a usage error for no shard and, under
  `KRLIB_REQUIRE_CYTHON=1`, for one that keeps no compile test of krlib's, counted by
  directory) and the skips `KRLIB_REQUIRE_CYTHON` and `KRLIB_REQUIRE_DOCUTILS` fail. Its
  five functions, `REQUIRED` and `HERE` are jplib's by `ast` with the spellings read as
  jplib's; every krlib fixture is kept. `test_conftest_kr.py` runs the hooks on probes in
  six runs, the last under uslib's, uklib's and jplib's variables in turn.
- *CI* (item 6).
  - The workflow (`ad82ffb`): the `changes` job outputs `krlib`; the `test` job leaves out
    `*test_*_kr_sec.py`, a fourth ignore; the harness step is named for three copies and
    its comment says it reads four files; the 3.11 step's comment says krlib's suite holds
    krlib's node ids and every node id to one of three suites; and `cython_kr`, jplib's job
    read for krlib: its shard `toolchain` alone, on ubuntu and windows, Python 3.13,
    `KRLIB_REQUIRE_CYTHON: '1'`, `KRLIB_SEC_FULL` on Linux, `KRLIB_CYTHON_SHARD` from the
    matrix, `needs: changes`, on krlib's flag, running `pytest -q -m cython --durations=10
    lifelib/libraries/krlib/tests`. The header paragraph says `sec_kr` comes with M1.
  - jplib's 3.11-step test holds the node ids under jplib's tests alone (`ad07164`), as the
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
- *A test jplib has not* (`8175e1e`). No test of any library read
  `tools/sec_libraries.py`, so a tag mapped to another library's harness or registry passed
  every test, and nothing ran the generators on a krlib name.
  `test_the_sec_tools_read_a_kr_name_as_krlib_s` loads the tool by its path and holds `_KR_`
  and `library("Term_KR_SEC")` to krlib's name, tests folder, harness and registry. It
  reads `tools/`, which CLAUDE.md lets a library's tests read. uslib's, uklib's and jplib's
  tags have no such test; their files are left as they are.
- *jplib's check test* (`73e0ae8`). `test_a_copy_whose_name_gives_no_library_is_refused`
  took `kr_sec_support.py` for a name that gives no library, which M0 makes false: with it
  the test failed, 1 of uklib's and jplib's 199 check tests. It now takes
  `xx_sec_support.py`, and its expected message lists krlib's copy; its docstring says why.
- *jplib's 3.11-step test* (`ad07164`), narrowed as the brief asks: `UK_TESTS` and the
  check that every node id lies under uklib's or jplib's tests are gone, and the docstring's
  last sentences say so, rewrapped, their words otherwise unchanged. krlib's copy holds
  every node id to the three libraries' suites, so a uslib or frlib node id in the step
  fails krlib's test alone, and a krlib one fails krlib's and passes jplib's and uklib's.
  Before `ad07164`, a krlib node id in the step failed jplib's test, which held every node
  id to uklib's or jplib's tests (run on a scratch copy with `1ea747b`'s module).
- *uslib's pages* (`c3102e3`): two lines, one each, as KR4 has it, each within 92 columns.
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
beside it. Each gate run is of the final tree, `d9dbec8`, one at a time.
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
  in 143 s, peak 508 MiB, before `8175e1e`, whose test and its neighbours then passed;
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

**Review and rework.**
- *The review.* A second agent reviewed the fifteen commits as they landed, `09beb37` to
  `d9dbec8` on `c62f280`, against the plan's §0, §2 (KR3, KR4, KR5, KR7), §3 items 1 to 6
  and the exit, §6 where it names M0's files, §7 and §9, the builder's brief and record,
  JPLIB-SEC-PLAN.md's *Record — M0* with its *Review and rework* and §4, and CLAUDE.md's
  two rules, injecting 34 faults into a copy of `d9dbec8`.
  - It re-derived, each by a route of its own, the harness copy and its statement counts,
    the toolchain test's sizes from every contract product-spec.md admits, the harness
    tests' expectations on Term_KR_S, the tools' lookups and the selector's examples, and
    audited every file the new modules open. Every count, size and expectation agreed with
    the record: no defect in the numbers.
  - Its eight findings: five gaps in what the tests hold, two in prose and one in the
    record. 22 of its faults were caught and 12 not: ten under findings 1 to 5 (H2, H4,
    B1, B3, TC1, TC2, TC3, W2, W9, V3); B2, a krlib-only edit to its build tool's
    docstring, which KR4 accepts, as the record's B4; and C1, a fault in the one test that
    holds what it would hide, which no test can hold, not a finding.
- *The base.* The rework's worktree could not fast-forward to `33c78f0`, the branch's tip:
  the landed commits are the build's cherry-picked, so the build's own are not among its
  ancestors. Its branch was reset to `33c78f0`, whose `d9dbec8` differs from the build's
  `b50fb4d` in KRLIB-SEC-PLAN.md alone, as the review found; nothing of the build's was
  lost. The rework is six commits on `33c78f0`, after item 0's.
- *How each finding was closed.*
  - *Finding 1.* The report hook fails a skip whatever skipped it, but every probe skipped
    in its body, so the hook narrowed to the call phase passed every test (H2); and no run
    set the shard without `KRLIB_REQUIRE_CYTHON`, so a shard keeping no compile test
    refused whatever the variable says passed too (H4). `4682bbd`: `PROBE_KR` gains two
    compile probes that skip before their bodies, one over an empty parameter set, as a
    test over the SEC models at stage `"EC"` is while the registry holds none, and one
    whose fixture skips; under krlib's variables each is an error, as pytest reports a
    failed setup, saying why it skipped, and under uslib's, uklib's and jplib's each is
    skipped. A seventh run,
    `test_a_shard_that_keeps_none_is_refused_under_the_variable_alone`, the `toolchain`
    shard without the variable and `-k` deselecting krlib's probes, exits 0. `_outcomes`
    reads a parametrized probe's case by its name.
  - *Finding 2.* The toolchain test held each compile line to the tool's own
    `NO_INCOMPATIBLE_POINTERS`, whatever its value, so a warning in its place compiled
    green, in krlib's copy (B1) and in all four (B3). `d3ac64e` asks for
    `-Werror=incompatible-pointer-types` as written, as the test asks for
    `-ffp-contract=off`.
  - *Finding 3.* Nothing held the contract's constants, or the sizes `cache_sizes()`
    computes from them, to the derivation: a 90세만기 dropped, `t`'s look-ahead dropped and
    a 40-year term admitted each compiled green (TC1, TC2, TC3). `d3ac64e` adds
    `test_the_spec_s_sizes_are_the_contract_s`: the constants equal `CONTRACT`,
    product-spec.md's menu written out (가입나이 19 to 65, 년만기 10, 20 or 30 years, 세만기 to
    60, 65, 70, 80 or 90, 갱신형 10-year cycles to 80, 납입기간 the whole term, 10 or 20);
    the longest frame, oldest age and most cycles equal `DERIVED`, 71, 94 and 7; and
    `cache_sizes()` equals `SIZES`, the docstring's 854, 9, 96 and (96, 73). It needs no
    compiler, so the `cython` mark moves from the module to the compile test, and it runs
    in the `test` job too; the module docstring says so.
  - *Finding 4.* The wiring test held `cython_kr`'s matrix of systems, not that a leg runs
    on its own (W2), nor its Python (W9). `97c110b`: each of krlib's two jobs, `cython_kr`
    and from M1 `sec_kr`, must run on `runs-on: ${{ matrix.os }}` and Python 3.13, read
    from its `actions/setup-python` step, through the matrix where the step reads it there
    (`_pythons`, which reads `cython_jp`'s, `sec_jp`'s and `cython_us`'s the same way).
  - *Finding 5.* Each exempt file of `GENERATED` carried no provenance column, which the tag
    test skips whatever the exemption says, so a tag test leaving out the two tables by name
    alone passed every test (V3). `68af25f`: `GENERATED` gains
    `premium_schedule_sec.csv`, a companion keyed by `point_id` that carries a provenance
    column, as uslib's does, its cell beginning with no tag, which both tests must pass.
  - *Finding 6.* `kr_registry.py` said which krlib product needs `closing_pols_if` was for
    §6 to find; §6 has found that none does. `8beefcc` says so: §6 finds `Immediate_KR_S`'s
    `pols_if` the obligation open at the start of the month, which a key of krlib's own,
    `obligation_pols_if`, marks from M15 (§6.10, *Decided* 1; §9 item 15). The
    conventions' `CLOSING_POLS_IF` comment says the same.
  - *Finding 7.* Four paragraphs kept a short line inside them. `e60abcf` rewraps each from
    its short line on, its words unchanged: `check_sec_harness.py`'s on what is compared and
    on its exit codes, the workflow header's on what a pull request runs, and
    `test_compiled_conventions_kr.py`'s comment on the `compiles` mark. `8beefcc` and
    `68af25f` rewrap their own paragraphs the same way, from the changed sentence on.
  - *Finding 8.* The record is corrected where the review names it. Its *Carried* entry
    leaving `closing_pols_if` to §6 is settled: §6.10 finds no krlib product needs it, and
    gives Immediate's opening count a key of its own (finding 6). Its *Carried* list lacked
    krlib's `index.md`, whose *Library contents* table lists no `build_sec_cy.py`; it is
    carried below, to KR8's documentation step, as jplib's M0 carried its own. And the
    suite's peak, 6,353 MiB in the build's run, was 7,582 MiB in the review's and 7,181 in
    item 0's, the collector's timing moving it: *Measured* and *Memory* read 6.4 to 7.6 GiB,
    the advice of 9 GB free standing. The record as it landed (`f8ec490`) cites the landed
    commits already.
- *The review's faults, re-run*: the ten it missed under findings 1 to 5, on a scratch copy
  of the rework's final tree, `68af25f`, each with the review's own edit and commands
  (`review/M0/scripts/run_fault.py`). Each now fails:
  - W2, `cython_kr` on `runs-on: ubuntu-latest`, and W9, on Python 3.11: the wiring test,
    "the cython_kr job's legs run on 'ubuntu-latest', not on the system each is named for"
    and "run on Python ['3.11'], not ['3.13']", the other 18 job tests of the four
    libraries passing;
  - B1, krlib's `NO_INCOMPATIBLE_POINTERS` a warning: the toolchain shard under
    `KRLIB_REQUIRE_CYTHON=1`, its compile line without the flag; the compiled conventions
    pass, reading no flag;
  - B3, the same in all four copies: krlib's toolchain shard fails; uslib's, uklib's and
    jplib's pass, their toolchain tests holding the constant still (*Carried*);
  - H2, the report hook narrowed to the call phase:
    `test_krlib_s_variables_fail_a_skip_of_krlib_s_tests_alone`, the two probes that skip
    before their bodies skipped; the toolchain shard and the compiled conventions pass;
  - H4, the shard refused whatever the variable says:
    `test_a_shard_that_keeps_none_is_refused_under_the_variable_alone`, a usage error; the
    toolchain shard passes;
  - V3, the tag test leaving out the two names alone: the exemption test,
    "premium_schedule_sec.csv line 2: provenance "the twin's premium at issue" names no
    authority", under the review's selection and under `-k provenance`;
  - TC1, TC2 and TC3: `test_the_spec_s_sizes_are_the_contract_s`, the constants or the
    sizes apart from the contract's (TC2's `t` 853), the compile test passing beside it.
- *The gate on the final tree*, `68af25f`, one heavy run at a time beside two other agents'
  runs:
  - krlib's suite module by module, each module alone, since `free -g` showed 8 available
    as it began (9,122 MB): 2,026 passed and 32 skipped, item 0's 2,024 and 32 with the two
    tests the rework adds, the seventh hook run and the sizes test. The changed modules
    among them: `test_conftest_kr.py` 7 passed in 4.1 s; `test_cython_toolchain_kr.py` 2
    passed in 40 s, nearly all of it the compile, peak RSS 381 MiB;
    `test_compiled_conventions_kr.py` 7 passed and 14 skipped in 0.4 s;
    `test_model_conventions_kr.py` 292 passed and 18 skipped in 247 s, peak RSS 6,759 MiB.
    The rest pass in the counts item 0 measured, within its times: the largest, CI's 161 in
    45 s, peak 3,185 MiB.
  - The toolchain shard, `pytest -m cython lifelib/libraries/krlib/tests` under
    `KRLIB_REQUIRE_CYTHON=1` and `KRLIB_CYTHON_SHARD=toolchain`: 1 passed and 2,057
    deselected in 37 s, peak RSS 373 MiB; the sizes test, carrying no mark, runs in the
    `test` job instead.
  - The four libraries' workflow tests, `-m "not cython" -k "job or workflow or
    harness_check"`: 19 passed and 2 skipped, the two krlib's 3.11 and `sec_kr` tests.
  - `python tools/check_sec_harness.py`: the three copies agree, uklib's over 149
    statements with 77 and 76 set aside, jplib's with 77 and 91, krlib's with 77 and 1;
    exit 0 under Python 3.13 and 3.11, which parses each of the six changed `.py` files.
    The workflow parses as YAML. The selector's doctest: 16 examples pass, under both.
    `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files.
  - Not run: doccheck, since no page changed, the files the rework changes being on none;
    and the other libraries' suites, whose files the rework does not change, but the
    workflow's header comment and `check_sec_harness.py`'s docstring, which their workflow
    tests and the check read as above.
- *Carried*, besides the record's own *Carried*:
  - the same gaps in the other libraries, whose files the rework leaves alone, for their
    owners: uslib's, uklib's and jplib's hook tests, whose probes all skip in their bodies
    and set no shard without the variable (finding 1); their toolchain tests, each holding
    its compile lines to its tool's `NO_INCOMPATIBLE_POINTERS` (finding 2, B3 above);
    jplib's toolchain test, whose constants and sizes nothing holds to its derivation
    (finding 3); and `cython_us`'s, `cython_uk`'s and `cython_jp`'s legs, held by no test to
    their systems or Python (finding 4);
  - krlib's `index.md`, whose *Library contents* table lists no `build_sec_cy.py`, for
    KR8's documentation step (finding 8);
  - *Memory*: krlib's suite peaks at 6.4 to 7.6 GiB in one process, and
    `test_model_conventions_kr.py` at 6.8 GiB alone; a whole-suite run wants 9 GB free;
  - not a finding: the build's stray `/nonexistent/x`, 21 MB, outside the repository, is
    still there, for the owner to delete.

### Record — M0 item 0, the S-side items, done 2026-12-20

Built as §3 item 0 lists it, with the count (§9 item 14), in five commits, `847ce9c` to
`5461dde`: built in a worktree of their own on `d9dbec8`, the tip of M0's items 1 to 6 as
they landed, and landed after `f8ec490`, this plan's record of those items, unchanged but
for their hashes, which this record gives as landed. The worktree's branch started at `85a929a`,
before the plan, and was fast-forwarded to `d9dbec8` (*Departures*). Nothing was pushed;
the main checkout and the plan were not edited. One agent built the five commits and
injected faults into scratch copies: 209 in all, each failing the test meant to catch
it, two of them (an int bound that gives the float all the same) by the static caps test
alone, beside six controls that pass and three names put back that the names search, not a
test, holds (*Faults*). The gate is the final tree's, `5461dde` (*Measured*).

| Item | Commit |
|---|---|
| 0a, the caps in six models | `847ce9c` |
| 0a, `test_mortality_caps_kr.py` | `dd7cb6f` |
| 0b, the CSV-set tests and the swap tables | `b9447b4` |
| 0c, Medical's `policy_id`, the option names, two notes corrected | `8b2e96b` |
| 0d, the count | `5461dde` |

**What exists now.**
- *The caps, bound second* (`847ce9c`). The 28 caps the analyses list now write
  `min(x, bound)`: each a `min` with nothing between the capped product and the cap
  to read a NaN first, found by an AST scan of every `min` and `max` in the ten models.
  - Term_KR_S (3): `mort_rate`; `acc_mort_share`; `renewal_decline_rate`, bound
    `renewal_decline_max`.
  - WholeLife_KR_S (4): `mort_rate`, `lapse_rate`, `lapse_rate_mth`, and `loan_draw`'s
    elected fraction of the limit, `max(0.0, min(loan_util(), 1.0) * room)`.
  - CI_KR_S (10): `mort_rate`, `mort_rate_ci_base`, `mort_rate_ci`, `ci_rate_base`,
    `ci_rate`, `ci_rate_mth`, `ci_reduced_share`, `lapse_rate` on the table and on the
    log-linear basis, `lapse_rate_ci`.
  - Cancer_KR_S (1) and Pension_KR_S (1): `mort_rate`.
  - LTC_KR_S (9): `mort_rate_light`, `mort_rate_care`, `mort_rate_dem_mth`; the forces
    `mort_force_at`, `mort_force_light_at`, `mort_force_care_at` and `dem_inc_rate_at`'s
    capped rate, each at 0.999999 so that `-ln(1 - q)` stays finite; `prog_rate_at`, bound
    `prog_rate_cap`; and the dementia ledger `pols_dem`, bound `pols_if(t)`.

  Medical_KR_S, VA_KR_S, Immediate_KR_S and Child_KR_S write none of the 28's form (§1 I5). Every bound
  was the float 1.0, 0.999999 or a float already, so no int became a float. Left in S's
  order, each for its reason, as jplib's item 0 left them:
  - the floors `max(0.0, x)` and `max(bound, x)`, in every model;
  - CI's waiting-period clamp `min(1.0, max(0.0, ...))`, whose NaN is lost at the floor,
    bound first, whichever order the cap takes, and whose bounds are literals;
  - Medical's renewal corridor `max(-renewal_corridor, min(renewal_corridor, med_trend_* *
    trend_mult()))` in `basis_incr_ge` and `basis_incr_np`, a cap bound first inside a floor
    whose bounds are a Reference: a NaN `trend_mult` reads as the corridor, +25 %, in S's
    order, and would read as −25 % turned; §6.4 keeps it, `Medical_KR_SEC` refusing the
    input;
  - the mins on integer ages, terms, years and months (`proj_years`, `term_len`,
    `cum_prem_pp`, `surr_chg_period`, the age clamps of the table reads, Cancer's
    `treat_avail`, ...), which no NaN reaches;
  - the residuals' `min(0.0, ...)` (CI's `check_resid_floor_resid` and
    `check_cv_carve_out_resid`, Cancer's `check_tier_shares_resid` and
    `check_cv_floor_resid`, VA's `check_bond_floor_resid`), which the SEC models write value
    first (JPLIB-SEC-PLAN.md §4, *Settled by Medical's E step*);
  - the mins written value first already: Term's `accel_amount`, Cancer's `claims` stay cap
    and `surr_chg_cap_pp`, Child's `cv_grade_ratio`, `surr_chg_cap_pp`, `surr_chg_period`
    and `av_pp`, CI's `resid_nom_*` and `claims`' floors, Medical's limits, Pension's
    `surr_chg_*`, `loan_pp` and `tax_credit_pp`, VA's deductions and caps, Immediate's maxes.

  Putting a bound second keeps a NaN in the product and loses one in a bound that is not a
  literal: Term's decline is then the uncapped decline for a NaN `renewal_decline_max`,
  LTC's progression the uncapped rate for a NaN `prog_rate_cap`, and LTC's ledger the
  carried count for a NaN `pols_if(t)`, which only inputs the SEC model refuses can give.
  The SEC models refuse a non-finite `renewal_decline_max` and `prog_rate_cap` (§6.1, §6.6).
  Two caps lose a NaN all the same, to a floor after them in the same cell: `loan_draw` and
  `dem_inc_rate_at`. Bound first, the cap read a NaN as the bound (the whole room drawn; the
  incidence of a dementia state that dies at once); bound second, the NaN reaches the
  floor, which reads it as 0.0 (nothing drawn; no incidence). §6.2 and §6.6 write those
  floors so that the NaN survives in the SEC models (*Departures*).

  The notes' and pages' formulas (`q_C = min(1, 3 q(x))`, `d = min(d_max, ...)`) are
  mathematics and are unchanged.
- *`test_mortality_caps_kr.py`* (`dd7cb6f`): jplib's test on krlib's models, 73 tests in
  about 6 s.
  - 28 cases, one a cap, each reading its model fresh and feeding the product a NaN, then a
    value past its bound, through a `Projection` Reference (15: `mort_be_factor` of Term
    and Cancer, `renewal_decline_base`, `lapse_bonus_spike`, `breast_share_m`,
    `lapse_ll_first`, `lapse_ci_factor`, LTC's `light_mort_mult` and `care_mort_mult` (two
    cases each), `dem_mort_mult` (three) and `direct_entry_share`) or a column of a copy of
    a table written to `tmp_path` and named by the `Data` filename Reference (13: Term's
    `acc_mort_rate`,
    WholeLife's `mort_be_factor`, `first_year_rate` and `loan_util`, CI's `mort_adj`,
    `mort_ci_factor` (two), `ci_adj` (two), `ci_rate` and `lapse_rate`, LTC's and
    Pension's `mort_rate`). Every read must be the float NaN, then the bound as a float:
    1.0, or the case's `capped` (`renewal_decline_max`; `prog_rate_cap`; LTC's
    `pols_if(300)` on point 8; the force at 0.999999, `-ln(1 - 0.999999)`, on the three
    forces; WholeLife's loan room on point 6 at month 108; LTC's dementia incidence at its
    bound, `dem_inc_rate_at`'s formula on S's own cells with the capped rate replaced).
  - `loan_draw` and `dem_inc_rate_at` name `floored`, 0.0: each read of a NaN must be the
    float 0.0, to its sign, where the bound first gave the bound.
  - Reads of mortality are taken at `t = 11` on WholeLife, CI and Pension, whose capped
    annual rate of 1 converts on the terminal-year spread to `1 / (12 - t mod 12)`, 1.0 at
    month 11. WholeLife's first-year lapse is read annual alone: the monthly rate of a
    rate past 1 is complex; the spike case reads both.
  - `BACKGROUND` sets Term's renewal elasticity to 1, so that the premium's jump
    (`prem_pp` 108,000 to 252,000 a year at month 119 on point 3) reaches the decline,
    0.467 against the 0.4 bound, where at the shipped 0 it is 0.2. LTC's ledger case sets a
    level 50% lapse in its `settings` (its lapse table's four parameters), which drains
    the in-force and not the ledger (§6.6, S's fourth defect), and feeds the dementia
    mortality, NaN, then 1.0.
  - `PREMISES` holds, on six models, the branch each read takes (Term's 갱신형 point 3 and
    its decline at 119; WholeLife's age below ω, its log-linear basis, point 8's 납입완료
    at 84 and point 6's draw at 108 on a positive value; CI's ages, cover, scope, its
    waiting factor 1 at month 3, the two lapse bases and policy year 2; LTC's light state
    at 70 and point 8's rider; Pension's issue vintage, its age below 120 and
    `mort_be_factor()` 1.15) and every unfed factor off 1.
  - `NO_CAP` names Medical, VA, Immediate and Child, and every registered S model has a case
    or a place there.
  - Beyond jplib's: `test_each_cap_s_writes_is_bound_second_and_has_its_case` reads each S
    model's formulas and finds every `min` of a value and a float literal in (0, 1], not a
    clamp, and every `min` `NAMED_BOUNDS` names: each must write its bound second, and the
    cases' first reads must be the caps' cells, one case to a cap.
- *The CSV-set tests* (`b9447b4`). WholeLife's, CI's, Pension's, VA's, Cancer's and Child's
  assert that the S model's CSVs are a subset of those beside it, each other assertion of
  theirs standing; their docstrings say that every CSV there being read by some model is
  the conventions suite's check (M0's port). Term's truncation and swap tables,
  CI's and Cancer's doubled incidence tables, Medical's five `_swapped` tests' tables and
  Pension's `alt_model_points` (four tests) and lifted declared-rate table are written
  beside a copy of the product in `tmp_path`, the model read from there and held to read
  its own inputs, closed if it does not (Term's and Pension's `_product_copy`). The helpers
  that copied already, WholeLife's `product_copy`, Child's `edited_model` and swap, and
  LTC's `variant_model` and `variant_table` (`_read_copy`), hold the copy's `input_dir()`
  too, as jplib's review settled. Medical's and Pension's `_reread`, read by nothing now,
  are gone.
- *Ids, names and prose* (`8b2e96b`).
  - Medical_KR_S's table gains `policy_id`, its second column, `KR-MED-0001` to
    `KR-MED-0010`; the technical notes' model point table and `model.md`'s inputs table
    name it, and `test_the_policy_id_is_a_label_no_formula_reads` holds it second, in that
    form, and read by no formula.
  - Reworded by design, the source cited by key: `term_life/prem_rate_table.csv`, line 8,
    "its 갱신형 plan option without the 재해사망 benefit, sold online", and lines 12 to 15,
    "the carrier does not sell its first plan option to women ... on [S6]'s second plan
    option, which carries a 재해사망보험금 the male rows' first option does not";
    `long_term_care/incidence_table.csv`, six cells, "of the fully underwritten form";
    `ci_insurance/ci_incidence_table.csv`, 172 cells, "[S4]'s published office premium
    step of 5.30% from its three-disease to its widest cover menu". No test reads the
    strings.
  - LTC_KR_S: `prog_rate_cap` binds on two shipped points, 4 (`g5`) at every row from month
    0 to its maturity row, 480, at 만나이 55 to 95, and 9 (`g4`) from month 492 to its
    maturity row, 540, at 만나이 86 to 90, the maturity rows in the rate `result_pols()`
    publishes, where no count moves; the technical notes (step 4), `model.md`'s standardization table and the S test's
    comment said none.
  - CI_KR_S: krlib's `index.md` carried the post-CI cohort by the policy year it
    accelerated in, now by the month-end its acceleration was paid at, as S keys it and
    its module docstring says; `resid_db_total_pp`'s docstring and the technical notes
    (twice) put the cohort loop's window at a year or two, where it is one unbroken window
    of 67 to 271 months on every shipped point, 133 on the anchor (months 78 to 210).
- *The count* (`5461dde`).
  - Each S model point table carries `pols_if_init`, the float 1.0 on every point: Term's,
    Medical's and Cancer's before their trailing `note` or `label`, WholeLife's, LTC's,
    Pension's and Child's last; CI's held the int 1 and holds 1.0. Each S model's
    `pols_if_init()` reads `float(model_point()["pols_if_init"])`, Cancer's times
    `1 - void_prob()`; CI, Immediate and VA read it already.
  - The technical notes' model point tables name the column (CI's value now 1.0), and
    Term's, WholeLife's, Medical's and Pension's state or notation tables and Pension's
    in-force recursion start the count from `pols_if_init()`; Term's `Projection` symbol
    table gains `l(0)`; the worked traces keep their 1. Nine `model.md` inputs tables name
    it (VA's page has none), and WholeLife's page and test docstring and Pension's page
    count the tables' columns again. No autodoc page changed (the scaffolding writes 0
    files).
  - Each product module has `test_the_count_in_force_at_issue_is_the_model_point_column`
    in the form jplib's review settled (its finding 1): the shipped column is the float 1.0
    on every point and `pols_if_init()` with it; on a copy counting 2.0 on point 1 and 0.5
    on point 2, every column of `result_cf()` and the count columns of `result_pols()`
    (`_COUNT_COLUMNS`) are exactly the count times the shipped point's, the other columns
    exactly the shipped point's, and every `check_*` holds. Cancer's and LTC's name
    `_ONCE_A_POINT`, the acquisition expense and initial commission at `t = 0` and so
    `net_cf` there, held not to scale; Cancer's also runs with the void adjustment on.
    Immediate's runs points 6 (상속연금형) and 9 (확정기간연금형) besides, and holds by name,
    shape by shape, the cells at the count squared (`_SQUARED`), the cells adding a part at
    each (`_MIXED`, neither), and the 종신연금형's `check_pols_roll_fwd`, failing at a count
    but 1 (`_FAILS_AT_A_COUNT`).
  - `test_sec_support_kr.py` generates from Term_KR_S as it ships, through `s_model` and
    reads of the shipped model as jplib's do; `_with_count`, `_counted_inputs`,
    `counted_dir`, `counted` and the docstring's paragraph are gone, and
    `test_the_generator_refuses_an_s_table_without_a_count` holds the refusal on a copy with
    the column dropped, jplib's form.

**Departures and precisions.**
- *The base.* The worktree's branch started at `85a929a`, before the plan; `d9dbec8`, the
  plan and M0's items 1 to 6 as they landed on the main checkout's branch (the "new
  hashes"), descends from it, and the branch was fast-forwarded to it.
- *The caps the brief lists, verified.* An AST scan of every `min` and `max` of the ten
  models found the 28, and Medical's corridor, kept (above); the rest are CI's clamp, the
  floors, the integer mins, the residuals and the mins written value first; no cap is
  written another way
  (`clip`, `np.minimum`, a conditional).
- *Three caps inside a floor, two turned* (decision for the orchestrator). WholeLife's
  `loan_draw` and LTC's `dem_inc_rate_at` lose a NaN in either order, at the cap bound
  first, at the floor bound second, the shape of jplib's IncomeTerm living-needs payout,
  which jplib's item 0 left in S's order (its finding 5). Built as the plan and the brief
  list them, bound second: §6.2 and §6.6 write those floors so that a NaN reaches a check
  in SEC, which a cap left bound first would defeat. Their cases hold the floor's 0.0 to its
  sign, and the int bound at `loan_draw` gives the float `room` all the same. Medical's
  corridor, the third, is kept in S's order: §6.4's SEC refuses its input, and there turning
  the cap would trade the +25 % a NaN reads for −25 %, not for a NaN.
- *LTC's caps at 0.999999.* Four of LTC's bounds are 0.999999, not 1.0; their reads are
  forces, so the case's `capped` is the force at the bound, and an int-bound fault does
  not apply. `prog_rate_at`'s product is `(1 - direct_entry_share)` times the inflow, so its
  case feeds the share −1e6 to pass the bound. The ledger's case passes its bound under a
  level 50% lapse at the dementia multiple 1.0 rather than at 1e6, which would empty the
  ledger.
- *The static test* is new against jplib's. jplib's coverage test sees a model without a
  case; with ten cases on CI and nine on LTC, a case dropped from a model that keeps others
  passed it, which the fault list asks a test to catch.
- *`floored` compared to its sign*: a fault writing the expected value as -0.0 passed the
  first run (`0.0 == -0.0`); the comparison now holds `math.copysign` too.
- *0b's writers.* WholeLife's two writers, which the work list counts, wrote into
  `product_copy` already; the copy now holds its `input_dir()`. VA's test, which asserted
  that every CSV beside the model is one `Data` names, now asserts the converse subset,
  the orphan check being the conventions'.
- *0c, the CI prose.* The brief has `index.md`, the S module docstring and
  `resid_db_total_pp`'s docstring keying the cohort by policy year. Read against the code:
  `index.md` alone did; the module docstring keys it by month and by the month-end `t + 1`;
  `resid_db_total_pp`'s docstring and the technical notes were stale on the loop's window
  instead (the analysis's finding), and are corrected, measured on every shipped point.
- *0c, prose left.* CI_KR_S's `Data` docstring and `model.md` call [S4]'s step
  "3대-to-17대", and Term_KR_S's `acc_death` docstring names a carrier and its 기본형: prose
  that describes the source, outside CLAUDE.md's input-file rule, left as jplib left its
  S型 in prose.
- *0c, a test added.* `policy_id` dropped, moved or renumbered passed every test of S's;
  `test_the_policy_id_is_a_label_no_formula_reads` holds it.
- *0d, CI's column.* It held the int 1, read as `int64`; the settled count test asks the
  float 1.0, so CI's CSV spells it `1.0`. `pols_if_init()` returned `float(1)` before and
  after; the sweep sees the column's type in `model_point_table` and `model_point` alone.
- *0d, the count tests' checks* leave out the zero-parameter `*_resid` cells (Child's
  `check_exit_total_resid` and others), which return floats.
- *0d, Immediate's points.* The settled form reads points 1 and 2, both 종신연금형; the
  squared count reaches other cells on the other two shapes, so the test reads one point
  of each besides, and holds the in-force of the 상속연금형 opening at the count squared.
- *0d, names in the count.* The places S is not linear in the count were found by running
  every point of every model at 2.0, not points 1 and 2 alone: Cancer's and LTC's charges
  at `t = 0` and Immediate's squared count, on every point; the seven other models are
  linear on all their points, every check holding.
- *Names.* `names_search.py` finds no hit on any of the ten products (53 to 119 terms a
  product, 777 in all). The option names are not drawn from `sources.md`, so 0c's were
  passed with `--extra`: on the base tree 18 hits in Term's five cells, 12 in LTC's six and
  344 in CI's 172; on the final tree none.

**Measured.** On the shared 4-CPU machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5,
numpy 2.5.3, another agent's runs beside it (loads of 2 to 4).
- *The sweeps* (scratch scripts in `/tmp/claude-0/s/320316467262/scratchpad/item0/`:
  `sweep.py`, `variants.py`, `sites.py`, `reach.py`, `compare_all.py`, `ci_rate_bits.py`;
  not committed). `sweep.py` reads a model from a tree, runs each shipped point through
  every zero-parameter cell of `Projection` (the `result_*`, the `check_*` and every other),
  and dumps every cached value of every cell of every space, by type and `float.hex`, a
  DataFrame or Series column by column with its dtype and index. Each tree is an export
  of a commit: `d9dbec8` (base), `847ce9c` (0a), `8b2e96b` (0c), `5461dde` (0d, final).
  - 0a: 30 runs, the ten models shipped and 20 variants taking each cap past its bound,
    one below it (`variants.py`), 24,483,177 values in 32,793 caches: none differing, no
    cache new or gone. CI's `ci_rate`, read by no cell and so cached by no run, called at
    every month of every point, shipped and with `ci_adj` 1,000: 7,728 values a run, none
    differing.
  - `reach.py` rewrites each site `reach_probe(...)` in a copy and counts it below, at
    and past its bound over the same runs: every site below its bound and past it in some
    run. As shipped, CI's `mort_rate_ci_base` and `mort_rate_ci` pass their bound 648
    times each (post-CI mortality from 101 and 107), Pension's `mort_rate` 72 times (the
    terminal year), LTC's `prog_rate_at` 46 (points 4 and 9), and WholeLife's `loan_draw` sits at
    its bound twice (the elected 1.0 on points 3 and 6). Past it in the variants: Term's
    mortality 72, accidental share 84, decline 3 (the elasticity at 1); WholeLife's
    mortality 1,176, lapse 12 and monthly lapse 1 (the spike at 1.5), the loan 2 (2.0),
    and below it 2 (0.5); CI's mortality 3,324, incidence base 4,812, `ci_rate` 6,324 (by
    the direct calls), `ci_rate_mth` 4,572, the 감액 share 80, tabled lapse 108,
    log-linear lapse 156, post-CI lapse 7,728; Cancer's mortality 78; LTC's light and care
    mortality 4,956 each, dementia mortality 1,428, the three forces 69, 407 and 407, the
    dementia incidence 128 and the ledger 1,147 (the level 50% lapse).
  - 0c, on 0a's dumps and 0c's, Term, CI, LTC and Medical shipped: 4 runs, 2,588,833
    values; differing exactly in Term's `prem_rate_table`, CI's `ci_incidence_table` and
    LTC's `incidence_table`, the reworded cells, and in Medical's `model_point_table` and
    its ten `model_point` rows, the new `policy_id`; with `provenance` and `policy_id`
    dropped, none.
  - 0d, on 0c's dumps and 0d's, the ten shipped: differing exactly in each changed
    table's `model_point_table` and `model_point` rows, the new column (CI's the int 1
    become 1.0); Immediate's and VA's, nothing; with `pols_if_init` dropped, none.
  - Item 0 whole, base against the final tree: the 30 runs, 24,483,177 values in 32,793
    caches, no cache new or gone; the caches differing are exactly each changed table's
    `model_point_table` and `model_point` rows and the three reworded tables, and with
    `pols_if_init`, `provenance` and `policy_id` dropped none differs.
- *The count's reach* (`count_probe.py`): every point of every model at a count of 2.0,
  each report column classed as scaled, the same, squared or neither. Seven models are
  linear on every point, every check holding; Cancer's and LTC's `expenses`,
  `commissions` and `net_cf` at `t = 0` are neither, on every point; Immediate's cells are
  as `_SQUARED` and `_MIXED` name them, by shape, and the 종신연금형's
  `check_pols_roll_fwd` fails.
- *krlib's suite* on the final tree: 2,024 passed and 32 skipped in 647 s, peak RSS 7,181
  MiB, one process, 13 GB available at its start and another agent's cross-library run
  beside it. M0 left 1,940 and 32; the 84 new are the caps module's 73, the ten count tests
  and the `policy_id` test. The slowest: the conventions' sweep of CI_KR_S, 52 s; the
  toolchain compile, 40 s.
- *Each module alone*, the final tree: the caps module 73 passed in 4.9 s, peak 123 MiB;
  Term 120 in 8.7 s, 350 MiB; WholeLife 144 in 25.7 s, 1,815 MiB; CI 161 in 48.1 s, 3,184
  MiB; Medical 146 in 2.5 s, 170 MiB; Cancer 246 in 50.1 s, 1,983 MiB; LTC 107 in 73.1 s,
  1,802 MiB; Child 140 in 15.8 s, 966 MiB; Pension 143 in 9.5 s, 550 MiB; VA 114 in 9.4
  s, 766 MiB; Immediate 101 in 5.1 s, 445 MiB. Against the coordinator's baseline, CI's
  peak rose from 2,291 MiB, WholeLife's from 1,060 and Child's from 663, the count tests'
  copies projecting two points beside the fixture's: inside J6's 4.5 GiB.
  `test_sec_support_kr.py` 94 passed in 84 s, 495 MiB; `test_cython_toolchain_kr.py`'s
  compile of Term_KR_S, reading its column, holds to modelx (38.6 s), with the check's,
  compiled conventions' and hooks' modules, 143 passed and 14 skipped in 44 s.
- `check_sec_harness.py`: exit 0, krlib's copy agreeing with uslib's over 149 statements,
  77 and 1 set aside. `doccheck.py`: 585 pages, 0 warnings or errors, 207 s, peak RSS
  1,762 MiB. `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files.
- *Names*: no hit on any of the ten (terms 78 Term, 76 WholeLife, 84 CI, 53 Medical, 74
  Cancer, 60 LTC, 85 Child, 94 Pension, 54 VA, 119 Immediate); with the option names as
  `--extra`, 18, 12 and 344 hits on the base tree, none on the final.

**Faults.** 209, each into a scratch copy of the krlib tree, one at a time, by a runner
kept in the scratchpad (`item0/faults/run_faults.py`, its specs `faults_0a.py` to
`faults_0d.py` and its logs beside it), never committed; all 209 fail the test meant to
catch them, and the six controls pass. Every fault was run again on a copy of the final
tree, `5461dde`, with the same result (`final_0a.txt` to `final_0d.txt`).
- *0a* (138): each changed cap put bound first (28, each failing its case's NaN test and
  the static test), removed (28, the past-the-bound test), bounded by the int 1 where the
  bound is 1.0 (21: 19 the past-the-bound test, and `loan_draw` and `mort_rate_dem_mth`,
  where `1 * room` and `1.0 - (1.0 - 1)` give the float all the same, the static test
  alone), and with each factor left outside the cap (47, the past-the-bound test); a
  model registered without a case (the coverage and static tests); a case dropped, seven
  (Term's and WholeLife's loan, Cancer's and Pension's only cases, two of CI's, one of
  LTC's: the coverage test where the model has no case left, the static test alone
  otherwise); the background removed (Term's premise); LTC's level-lapse setting removed
  (the ledger's past-the-bound case); `NO_CAP` naming a capped model and missing an
  uncapped one; a `floored` value of -0.0; and a cap added to Child, which writes none,
  without a case (the static test). Two faults needed a second run: the -0.0 passed the
  first, `0.0 == -0.0`, and the floored reads were then held to their sign; and the
  Child fault's text was mine to correct.
- *0b* (29, and 6 controls): an S CSV removed from each of the six directories whose test
  pins the set; the exact set put back with a `model_point_table_sec.csv` beside the
  model, in each; each copy helper or swap test reading the shipped model (Term's,
  WholeLife's, Pension's `_product_copy`/`product_copy`, CI's and Cancer's swaps,
  Medical's `_swapped`, Child's `edited_model` and swap, LTC's `_read_copy`) or writing
  its table beside the shipped product (Term's two, WholeLife's, CI's, Cancer's,
  Pension's two, Medical's). The six controls, the subset form with an SEC table beside
  the model, pass. The runner removed each table a faulted test left in the scratch
  products.
- *0c* (4): Medical's `policy_id` dropped, moved last, renumbered on point 1, and read by
  a formula: `test_the_policy_id_is_a_label_no_formula_reads`. Besides, a source's option
  name put back in one cell of each of the three reworded tables passes every test, no
  test reading those strings, and the names search finds each (2 hits each), as jplib's
  record has the rule held by the commit-time search.
- *0d* (38): each model's `pols_if_init()` returning a literal (Cancer's `1.0 -
  void_prob()`), 10; each chain's base writing the literal 1.0 (`pols_if`, `pols_if_pay`,
  `pols_if_pre`, `pols_healthy`, `pols_pay`, and Immediate's `lives_if` and `surr_if`),
  11; each table shipped without its column, 10; CI's column written as the int 1;
  Cancer's acquisition and LTC's acquisition and initial commission charged per policy,
  and Immediate's deaths made linear in the count, each of which the count test holds S
  against as it is: each failing its module's count test. And Term's table without its
  column under the harness tests (the fixture's sweep errors) and the refusal test reading
  the shipped table: `test_sec_support_kr.py`.

**Carried into M1 and after.**
- S's count chains start from the column, but three places in S still do not scale with
  it, right at the shipped 1.0: Cancer's and LTC's acquisition expense and initial
  commission, charged once a point at `t = 0`; and Immediate's survival and persistency,
  both opened at the count, so that the count enters squared where they meet (§6.10,
  *Decided* 7). §6.5, §6.6 and §6.10 give SEC the count-free forms (charges on
  `pols_new_biz(t)`, SEC linear); the count tests hold S as it is, by name.
- A NaN in a bound that is not a literal is lost bound second: SEC refuses a non-finite
  `renewal_decline_max` (§6.1) and `prog_rate_cap` (§6.6); LTC's ledger's `pols_if(t)` is
  NaN only on inputs SEC refuses.
- WholeLife's `loan_draw` and LTC's `dem_inc_rate_at` read a NaN as 0.0 at the floor after
  their cap; SEC writes the floors so that it reaches a check (§6.2, §6.6), the decision
  above standing.
- `test_mortality_caps_kr.py` covers S models only (`is_sec`); an SEC model's caps are its
  own module's tests. Its static test finds a cap by a float literal in (0, 1] or by
  `NAMED_BOUNDS`; a cap written otherwise would escape it, and none is.
- The names rule is held by the commit-time search, not by a test; `names_search.py`
  draws no option names from `sources.md`, so an option name needs `--extra`.
- Prose naming a source's option or a carrier remains in two docstrings and one page
  (*Departures*), the owner's call under CLAUDE.md, which rules input files alone.

**Review and rework.**
- *The review* (`reviews/M0-item0.md`). A second agent reviewed the five commits as they
  landed, `847ce9c` (the 28 caps), `dd7cb6f` (`test_mortality_caps_kr.py`), `b9447b4` (the
  CSV-set tests and the swap tables), `8b2e96b` (Medical's `policy_id`, the option names,
  two notes) and `5461dde` (the count), the builder's `004b9ed` to `c9c35b4` cherry-picked,
  against the brief, §1 I1, I5–I7 and I9, §3 item 0, §6's caps, floors, names and M0 items,
  §9 items 5 and 14, this record, jplib's item 0 with its rework, and CLAUDE.md's two rules,
  with scripts of its own, and injected 26 faults into scratch copies, with five probes of
  the fixes it recommended.
  - Its own sweep, every shipped point of the ten models and 23 variants of its own past
    the bounds, found no difference beyond the new column, Medical's `policy_id` and the
    reworded `provenance` strings; its reach and count probes agree with this record's
    (28 sites, each reached; LTC's `prog_rate_at` past the cap at 46 ages); it re-ran the
    gate, with the same counts.
  - One number misstated: LTC's corrected sentences, in the notes and in this record, left
    out the maturity rows, where the cap binds in the rate `result_pols()` publishes
    (finding 6). Eight findings: four gaps in what the tests hold (1 to 4), one input file
    naming a cited product's options (5), one in prose (6), one in this record (7) and one
    in the plan (8, the orchestrator's). 17 of its faults were caught and 9 missed, every
    miss under findings 1 to 4; its probes P1 to P5 showed the fixes of findings 1 and 2
    passing on the shipped tree and catching their faults.
- *How each was closed*, in five commits on `e040224`, the branch's tip after M1's Term E
  step. The item's commits had landed as cherry-picks, so the worktree, clean, was reset to
  `e040224` (`git reset --hard`) rather than fast-forwarded. M1's files (`Term_KR_SEC`,
  `test_term_life_kr_sec.py`) are untouched.

  | Finding | Commit |
  |---|---|
  | 1, the count tests' points | `2385958` |
  | 2 and 3, the caps test's named and int bounds; 6's and 7's docstring | `26ed8cc` |
  | 4, Medical's `policy_id` | `1d8ff89` |
  | 5, Child's lapse table | `d7f72b0` |
  | 6, the notes and two `pols_if` docstrings | `646f4ca` |

  - *Finding 1* (`2385958`). Each product module's count test read points 1 and 2
    (Immediate's 6 and 9 besides), and six models count in columns zero on both. Each now
    reads, at 2.0 and 0.5 by turns, the points of a `_COUNTED` map: points 1 and 2 and a
    point for each such column, Term's 3 (`pols_decline`, `pols_waived`), 6
    (`claims_maturity`), 7 (`claims_accel`), 8 (`pols_reinstate`) and 10
    (`claims_acc_death`); WholeLife's 7 (`pols_waived`) and 10 (`claims_reduction`,
    `pols_reinstate`); Medical's 9 (`pols_suspend`); LTC's 8 (`claims_dementia`,
    `pols_dem`); Pension's 4 (`pols_maturity`) and 9 (`policy_loans`); VA's 9
    (`withdrawals`); Immediate's 6 and 9 as before; CI's, Cancer's and Child's 1 and 2
    alone, which leave none unread. A new `_assert_every_count_column_read` holds that every
    column of `result_cf()` and every count column of `result_pols()` is nonzero on a point
    read, but those `_ZERO_ON_EVERY_POINT` names, zero on every shipped point (Term's
    `claims_lapse`, Pension's `commissions`, VA's `claims_maturity` and `fund_expenses`, and
    the maturity claims of Cancer, LTC and Child), so that a point dropped from the map, or
    a shipped point changed, fails rather than leaving a column unread. The points were
    chosen by a probe of every point of every model (`rework/nonzero_map.py`), which agrees
    with the review's list. The ten tests run in 100 s together (CI's and Cancer's 18 s
    each, the slowest), peak 1,755 MiB.
  - *Finding 2* (`26ed8cc`). Term's decline case sets `renewal_decline_max` to 0.35 (below
    the 0.467 the background's elasticity gives at month 119, off the shipped 0.4) and
    LTC's progression case `prog_rate_cap` to 0.9 (off the shipped 1.0), in their
    `settings`, so a literal written for either Reference fails its case; and the static
    test requires each cap `NAMED_BOUNDS` names to read its Reference, so the same edit
    fails there too. The review's P1 to P3, built; the ids name the settings, and the
    module still holds 73 tests.
  - *Finding 3* (`26ed8cc`). `_is_bound` takes the int 1 as well as a float literal in
    (0, 1], and the static test fails any cap whose bound is an int, first or second, in a
    model with cases or in one of `NO_CAP`: `min(1, q)` added to Medical now fails as a cap
    without a case, bound first and an int, and `min(q, 1)` in LTC's dementia mortality,
    which the `1 - (1 - q) ** (1/12)` around it turns to the float, fails by its int alone.
  - *Finding 4* (`1d8ff89`). Medical's `policy_id` test reads a copy of the product whose
    table drops the column (written by `csv`, every other byte as shipped): every point's
    `result_cf()`, `result_pols()` and `result_prem()` bit for bit as the model ships, each
    float's 64 bits compared, and every zero-parameter check holding, in 1.9 s; and its
    syntactic check refuses an attribute read, `.policy_id`, beside the string constant.
    The behaviour holds a read in any spelling a result reaches; the syntax holds one in a
    cell no result reaches, which is the review's D1.
  - *Finding 5* (`d7f72b0`). Child's `lapse_table.csv`, the `disclosed` row's `provenance`:
    "0.5% afterwards on the 미지급형II" now reads "on the second of its three suppressed
    forms", and the quoted 「1형(표준형) 및 2형(계약전환형)에는 적용해지율이 적용되지
    않습니다」 [S1] reads "[S1] states that its standard and conversion forms carry no
    적용해지율"; every other byte of the file is as it was. The review suggested "the third
    of its suppressed forms": [S1]'s 적용해지율 table (`_research/child.md`, *The pricing
    lapse assumption is disclosed*) gives 0.5% after payment to its 4형, 미지급형Ⅱ, the
    second of its three suppressed forms (3형 to 5형), and 0.65% to the third, 5형. The
    search, *The gate*.
  - *Finding 6* (`646f4ca`; the caps test's docstring in `26ed8cc`). The count issued
    reads `pols_if_init()` in CI's state table (`l0(0) = pols_if_init()`, where it read
    "`= 1` at `t = 0`"), Child's state table and in-force recursion, Term's `model.md`
    notation table, Term's processing order (`l(0) = pols_if_init()`, 1.0 on every shipped
    point), and the `pols_if` docstrings of Child_KR_S and LTC_KR_S (the same, and Child's
    probabilities "per policy issued"). Every note's state and notation tables were read
    again: Cancer's, LTC's, Medical's, Pension's and WholeLife's state tables and Term's two
    tables in its technical notes already read the cell, and Immediate's and VA's state no
    opening value; Pension's `lives_if(0) = 1` is a probability, its cell opening at 1.0
    whatever the count, as are the ledgers' `similar_avail(0)`, `Z(0)`, `frac_open(0)`,
    `φ_j(0)` and `ci_surv(0)`, per policy; the worked traces keep their 1; and statements of
    the anchor point's or the shipped basis's value, `pols_if_init() = 1.0`, stay. LTC's step 4 and `model.md`'s
    standardization table give the cap's rows, re-derived: point 4 at every row from month
    0 to its maturity row, 480 (만나이 55 to 95, 41 ages), and point 9 from month 492 to its
    maturity row, 540 (만나이 86 to 90, 5 ages), where `result_pols()` publishes the capped
    rate and no count moves (`pols_entry_care_prog` is 0 there). The caps test's docstring
    now says §6.2 and §6.6 write those floors so that a NaN reaches a check, §6.2 value
    first and §6.6 in `LTC_JP_SEC`'s form, and its floored cases compare to the sign.
  - *Finding 7* (this record, corrected below; the caps test's docstring in `26ed8cc`).
    Medical's renewal corridor, `max(-renewal_corridor, min(renewal_corridor, med_trend_* *
    trend_mult()))` in `basis_incr_ge` and `basis_incr_np`, is a cap bound first inside a
    floor, the shape of `loan_draw` and `dem_inc_rate_at`. In S's order a NaN `trend_mult`
    reads as the corridor, +25%; turned, the floor would read it as −25%. §6.4 keeps it in
    S's order, `Medical_KR_SEC` refusing the input, so it stays, and the caps test's
    docstring lists it among the clamps kept. The static test cannot see it, as Medical is
    in `NO_CAP` and its bound is a Reference no `NAMED_BOUNDS` entry names: a cap written
    otherwise than the 28's form, as *Carried* says.
  - *Finding 8*, the plan's §1 (I1's seven tables without a count and their literal 1.0,
    I5's 28 caps bound first, I7's "Otherwise no input names a company or a product"), is
    the orchestrator's: S as it was before item 0, and I7 missing Child's cell, which
    `d7f72b0` rewords.
- *Corrections to this record*, for its copy in KRLIB-SEC-PLAN.md (*Record — M0 item 0*),
  which this rework does not edit:
  - *What exists now*, 0a: "The 28 caps the analyses list, and no other, now write
    `min(x, bound)`" reads "The 28 caps the analyses list now write `min(x, bound)`"; and
    "Medical_KR_S, VA_KR_S, Immediate_KR_S and Child_KR_S write no cap (§1 I5)" reads
    "Medical_KR_S, VA_KR_S, Immediate_KR_S and Child_KR_S write none of the 28's form (§1
    I5)". The list of what keeps S's order gains, after CI's clamp: "Medical's renewal
    corridor `max(-renewal_corridor, min(renewal_corridor, med_trend_* * trend_mult()))` in
    `basis_incr_ge` and `basis_incr_np`, a cap bound first inside a floor whose bounds are
    a Reference: a NaN `trend_mult` reads as the corridor, +25%, in S's order, and would
    read as −25% turned; §6.4 keeps it, `Medical_KR_SEC` refusing the input;".
  - *What exists now*, 0c, LTC: "4 (`g5`) in every month before its maturity row, months 0
    to 479, and 9 (`g4`) in months 492 to 539, at 만나이 86 to 89" reads "4 (`g5`) at every
    row from month 0 to its maturity row, 480, at 만나이 55 to 95, and 9 (`g4`) from month
    492 to its maturity row, 540, at 만나이 86 to 90, the maturity rows in the rate
    `result_pols()` publishes, where no count moves".
  - *Departures*, the caps verified: "found the 28 and no other cap of their form" reads
    "found the 28, and Medical's corridor, kept (above); the rest are CI's clamp, the
    floors, the integer mins, the residuals and the mins written value first".
  - *Departures*, the decision: "*Two caps inside a floor, turned*" reads "*Three caps
    inside a floor, two turned*", and the entry ends: "Medical's corridor, the third, is
    kept in S's order: §6.4's SEC refuses its input, and there turning the cap would
    trade the +25% a NaN reads for −25%, not for a NaN." *Decided* 1 would read the same:
    two turned because §6.2's and §6.6's SEC floors carry the NaN to a check, one kept
    because §6.4's SEC refuses its input. And *Decided* 4's "the input files, which are
    clean" was wrong for Child's cell until `d7f72b0`.
  - §6.6's *S's own defects met* 1 says the cap binds "on point 4 in every month of
    cover and on point 9 from month 492"; with the maturity rows, every row of point 4's
    frame, 0 to 480, and point 9's 492 to 540 (the orchestrator's).
- *The three S models being copied.* No file of `WholeLife_KR_S`, `Medical_KR_S` or
  `Immediate_KR_S`, nor any other file of their three product directories, changed: their
  test modules alone, `test_whole_life_kr.py` and `test_immediate_annuity_kr.py` (finding
  1) and `test_indemnity_medical_kr.py` (findings 1 and 4). The S model files changed are
  `Child_KR_S/Projection/__init__.py` and `LTC_KR_S/Projection/__init__.py`, the
  `pols_if` docstring of each.
- *The faults, re-run* with the review's edits (`review/M0-item0/scripts/rv_faults.py`),
  each on a scratch copy of the final tree, `646f4ca`, by this record's runner
  (`item0/faults/run_faults.py`, the specification `faults_rework.py`, the outcomes in
  `final_rework.txt`), with the tests the review ran; each fails:
  - B6, B8, B9, B10 and B11: their module's
    `test_the_count_in_force_at_issue_is_the_model_point_column`, in `_assert_scaled`, on
    the column the review names: LTC's `claims_dementia` on point 8 from month 15, Term's
    `pols_decline` on point 3 at months 119, 239 and 359, Pension's `policy_loans` on point
    9 at month 180, VA's `withdrawals` on point 9 from month 132, and Medical's
    `pols_suspend` on point 9 from month 0;
  - A1 and A2: the caps test's
    `test_each_cap_s_writes_is_bound_second_and_has_its_case[Term_KR_S]` and `[LTC_KR_S]`,
    the named bound cut off, and the cases
    `test_a_product_past_its_bound_is_capped_at_the_float_bound[Term_KR_S-renewal_decline_rate-renewal_decline_base-renewal_decline_max]`
    and `[LTC_KR_S-prog_rate_at-direct_entry_share-prog_rate_cap]`, the literal against the
    bound set; Term's and LTC's own modules still pass them, as the caps are the caps
    test's to hold;
  - A3: `test_each_cap_s_writes_is_bound_second_and_has_its_case[Medical_KR_S]`, a cap
    bound first and an int, in a model of `NO_CAP`;
  - D1: `test_the_policy_id_is_a_label_no_formula_reads`, its syntactic check (the
    attribute).

  Five faults of the rework's own fail too: D2, Medical's `pols_if_init` reading
  `model_point()["policy_" + "id"]`, a spelling neither syntactic check names, fails the
  `policy_id` test by the copy's `KeyError`; E1 and E2, LTC's map without point 8 and
  Term's without point 10, fail their count tests in `_assert_every_count_column_read`
  (`claims_dementia` and `pols_dem`, and `claims_acc_death`, unread); E3, Term's
  mortality bounded by the int 1, second, fails the static test and its case (the int, not
  the float); and E4, LTC's dementia mortality so bounded, where the float 1.0 shows all the
  same, fails the static test alone. 14 faults, 14 caught.
- *The gate on the final tree*, `646f4ca`, one heavy run at a time on the shared machine:
  - *The sweep* (`item0/sweep.py`, `run_rw_sweep.sh`): Child_KR_S and LTC_KR_S, the two S
    models whose files changed, every shipped point through every zero-parameter cell, on
    `e040224` and on the final tree, LTC with its five variants past a bound besides. Child:
    1,065,604 values in 1,307 caches each, one cache differing, `Data.lapse_table()`, and
    none with `provenance` left out. LTC: 671,882 values in 1,070 caches each run, none
    differing in full. No number moved. Term's and CI's changed files are pages, which no
    model reads, and no file of the other six products changed but their test modules.
  - krlib's suite, one process: 2,488 passed and 343 skipped in 825 s, peak RSS 7,512 MiB,
    at a load of 1.4 to 3.0 from other agents; 2,831 collected, as on `e040224`, the
    rework adding no test (M1's Term_KR_SEC module brings the skips).
  - Each module changed, alone, at a load of 2.8 to 4.1: the caps test 73 passed (5.5 s,
    125 MiB); Term 120 (11.8 s, 422 MiB); WholeLife 144 (33.5 s, 2,454 MiB); CI 161 (56.8
    s, 3,183 MiB); Medical 146 (4.9 s, 231 MiB); Cancer 246 (58.9 s, 1,983 MiB); LTC 107
    (68.3 s, 2,006 MiB); Child 140 (17.5 s, 966 MiB); Pension 143 (12.1 s, 648 MiB); VA 114
    (10.9 s, 852 MiB); Immediate 101 (5.8 s, 445 MiB). The counts are item 0's; the peaks
    of the modules whose count test reads more points rise with them (WholeLife's from
    1,815 MiB).
  - *Names.* `names_search.py` on the ten products: no hits (terms 78 Term, 76 WholeLife,
    84 CI, 53 Medical, 74 Cancer, 60 LTC, 85 Child, 94 Pension, 54 VA, 119 Immediate, Term's
    now over M1's two `_sec` tables besides). With `--extra` the option-shaped names each
    product's `sources.md` cites (a number before 종 or 형, a word in 형 with or without a
    Roman numeral, a word with a Roman numeral, 플랜 and Plan words: 26, 29, 15, 10, 14, 9,
    18, 16, 16 and 21 terms, `rework/option_terms.py`): 97 hits, Term 57, Child 14, Cancer
    10, CI 7, Pension 6, WholeLife 3, the others none, every one a design word the
    regulation or the whole market uses (표준형 19, 순수보장형 19, 갱신형 18, 미지급형 13,
    만기환급형 9, 원칙모형 8 and 로그-선형 모형's 선형 and 모형, 종신연금형, 확정기간연금형,
    연금형, 금리연동형), none a carrier's labelled or numbered option; Child's three hits of
    the review's search are gone, its 표준형 left in the generic uses the review read so (the
    synthetic 표준형, and `av_table.csv`'s 11 rows of [S2]'s standard-form grid). A scan of
    every krlib CSV for option-shaped tokens (`[0-9]형`, `[0-9]종`, Roman numerals, 플랜,
    plan; `rework/option_scan.py`) finds the section numbers of Immediate's citations
    (`[S1 IV-2]`) and Term's "plan option" descriptions alone; on Child's old cell it finds
    the three.
  - `tools/doccheck.py`: 589 pages, 0 warnings or errors, 199 s, peak RSS 1,703 MiB.
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files.
    `check_sec_harness.py`: exit 0, krlib's copy agreeing over 149 statements, 77 and 8
    set aside, as on `e040224`.

*Decided,* on the builder's four questions, each as it recommended:
1. Three caps sit inside a floor, each losing a NaN in either order, as jplib's IncomeTerm
   payout was found to (its item 0's finding 5). WholeLife's `loan_draw` and LTC's
   `dem_inc_rate_at` are turned: their SEC models write the floor so that a NaN reaches a
   check (§6.2, §6.6), which needs the cap bound second already, and their cases hold the
   floor's 0.0. Medical's renewal corridor is kept in S's order: `Medical_KR_SEC` refuses its
   input (§6.4) (M0 item 0's review, finding 7).
2. CI's count column is spelt `1.0`, as every table's is: the settled count test asks for
   the float column, and no number moves.
3. CI's prose is corrected where it was stale: `index.md`'s cohort key, and the loop's
   window in `resid_db_total_pp`'s docstring and twice in the technical notes; the module
   docstring was right. §1 I8's figure for the product modules is corrected for CI's
   module, which the count test takes to 3.2 GiB.
4. Names in S's prose stay as they are: CLAUDE.md's rule covers the input files, which are
   clean since `d7f72b0` reworded Child's lapse table (M0 item 0's review, finding 5). krlib's S documents name carriers in places (Term's and WholeLife's model
   docstrings among them, and several product specifications and notes), against the
   library's own `sources.md`, which says they do not; that is the owner's to settle. The
   SEC models' docstrings and pages, which this plan's builders author, cite a carrier by
   its source tag where they keep S's text (§4's rule, from M1).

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

- **Settled by Term's E step** (2026-12-20; *Record — M1*), for every later step:
  - *Every module Reference that is not a finite number is refused on every point,* whatever
    kind of point reads it, first in `proj_len()` (JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M7*, taken whole): Term's `renewal_decline_beta` and `comm_new_term_rate`,
    which jplib's Term held infinite-only.
  - *A check that S writes so that it passes a NaN is rewritten value first,* as
    `check_decline_timing` and `check_waiver_reset` are, and an event S reads at a policy
    month is read in cover alone, where S's form fires before issue.
  - *Each reader of a history column is held by a K14 test,* the acceleration's deduction of
    the premium carried among them: a fault reading today's premium there passed every
    other test of Term's module.
- **Decided at the review of M1** (2026-12-20; §6.1, *Review and rework*), for every later
  step:
  - *A column S reads with `int()` is refused unless a whole number,* by name, before the
    `2**53` bound, in `duration_mth`'s form (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M17*): Term's issue age, term, payment period, ceiling and 세만기 expiry, which `int()`
    cut from 40.5 to 40 with every check True. A blank, a text or an infinity is refused
    there too, as not whole.
- **Settled by Immediate's E step** (2026-12-20; *Record — M15*), for every later step:
  - *A money residual a closed form rebuilds from the opening state is held to a floor scaled
    to the point's money,* where S rebuilds it from inception: the two round apart by up to
    2.24e-5 won on a ₩1.5bn point, 1.5e-14 of its premium. Pension's and VA's residuals take
    a floor by the same rule, as the review of M15 and WholeLife's E step settled it (below).
- **Decided at the review of M15** (2026-12-21; §6.10, *Review and rework*), for every later
  step:
  - *A money residual's floor sits ten times inside the checks' own tolerance, and at least
    ten times above the largest parting the full grid measures.* Immediate's was 1e-9 of the
    premium, where its checks hold the residuals to `val_tol × P`, 1e-12, and the splice
    compares the checks' bools too, so two residuals within that could never part by
    1e-9 × P: the floor compared nothing. On 626 rows of the review's own the two models'
    residuals part by at most 1.5e-14 of the premium, so its floor is 1e-13. WholeLife's
    (§6.2, *Record — M3*, *Decided* 7), S's own recursions run on from the carried account
    and checked at `val_tol`, 1e-7 of the cover, part by up to 9.77e-10 of the cover where
    the account's terminal year divides by `1 − q` near 0 and magnifies the default
    parser's ulp in the opening account: its floor is 1e-8 of the cover. The models read
    their inputs with the default parser, as every SEC model of the family does; a product
    states its floor, its checks' tolerance and its largest parting in its module.
  - *The rule takes every residual a check holds,* the count's, the shares' and the
    inputs' with the money's (§6.4, *Review and rework*, *Decided*): a floor at or above a
    check's tolerance compares nothing the check's bool does not, as a residual moved 5e-11
    inside a 1e-10 check showed, passing Medical's whole default run until its floors fell
    to a tenth. The products already landed take it at their next step.
  - *Where the two conditions part,* a tenth of the check's tolerance lying less than ten
    times above the largest parting the full grid measures, the floor is ten times that
    parting, which must still lie below the check's tolerance: Immediate's fund residual,
    parting by 5.38e-14 of the premium against a tenth of 1e-12, takes 6e-13 (M16's
    report).
  - *A check whose tolerance scales with a month's own amounts* (VA's, 1e-8 of the month's
    flows, account or death benefit) is floored month by month at a tenth of that month's
    tolerance, not at one figure for the frame: a floor of 1e-13 of the 보험료총액 lay
    above VA's checks' own tolerance in 71 to 84% of its months, comparing nothing there
    (M17's review, finding 5).
- **Settled by Medical's E step** (2026-12-20; *Record — M9*, *Decided* 4 and 5), for every
  later step:
  - *A state kept as a year-keyed ledger is compared with S from the year in force,* its
    earlier years skipped, and the rules test holds that no year-keyed cell is read past the
    frame's last year, nor before `entry_year()`, the first year the frame prices, but the
    ledger's own cells, which read the year just ended where a point is valued on an
    anniversary (M9's review, finding 2: Medical's band mix and bases and its rated claim);
    a test asserts the report's first year and that no check is cached before it. A ledger
    kept by the month is held the same way by its month-keyed cells (WholeLife's E step).
  - *A `Data` Reference that a sum is held to is refused unless finite,* as jplib's
    `los_prob_tol`: Medical's `band_share_tol` and `sev_prob_tol`.
- **Decided at M2** (2026-12-21; §6.1, *Record — M2*, *Decided* 1 and 2), for every later C
  step:
  - *Each table is held from its first age* (JPLIB-SEC-PLAN.md §4, *Decided at the review of
    M8*), where §6's C lists say "padded from 0": the rule overrides the notes' wording.
  - *Every `**` of the model is read against the frame's domains,* and takes M22's form
    where an input the frame accepts overflows it; a note's list of powers is a floor:
    Term's missed `pay_factor`'s and `accel_payout_pp`'s.
- **Decided at M0** (2026-12-20; *Record — M0 item 0*, *Decided* 4), for every step:
  - *The files a step authors name no company or product.* CLAUDE.md bars the names from
    every input file, generated ones included. krlib's S documents name carriers in places,
    which is left to the owner; an SEC docstring, page or runner that keeps or adapts such
    text cites the carrier by its source tag (`one carrier [S6]`), as jplib's do, and the
    step's record says which it reworded.
  - *A worktree is brought to the branch first.* The tool that makes a builder's or a
    reviewer's worktree starts it at `main`, before the plan; each fast-forwards it to the
    commit its prompt names before reading anything, and a record cites the hashes as they
    landed.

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

Each note follows JPLIB-SEC-PLAN.md §6's form: what S does today, what E needs (the opening
state, the rebase of every policy month read as `t`, the inputs' clocks, counts and caps, the
splice months), and what C needs. **S**, **M** and **L** are small, medium and large, as
there. Each was written from an analysis of its S model before any SEC code existed, and ends
with that analysis's measurements; each E step's record says where the build departed from it.
Each closes on the decisions its analysis asked for, taken as recommended (*Decided*); a
note's "decision N" is its *Decided* N.

M0 item 0 then changes S, moving no number (§3 item 0; its record says what it changed). Where
a note gives S's cap as `min(1.0, …)`, S writes `min(…, 1.0)` from M0, and SEC copies it; and
S's count issued is the column `pols_if_init`, 1.0 on every point, in all ten.

| Model | S clock today | In force in S | E | C | The crux |
|---|---|---|---|---|---|
| Term | policy, from issue; 갱신형 cycles to 80 | — | M | M | the premium of the term under way as history, a Reference among its inputs; the 부활 pool |
| WholeLife | policy | — | M | M | the 부활 pipeline; the loan and the 금리연동형 account as history; the basis per point; the EPV recursions made loops |
| CI | policy, accelerated cohorts by claim month | — | L | M | the post-CI cohorts, a companion the point sizes; the pre-CI count; pricing recursions blocked by year |
| Medical | policy, annual renewal | — | M | M | the premium path as history, no benefit ledger; the medical trend onto the valuation clock |
| Cancer | policy | — | M | M | the diagnosed cohorts behind six select buckets, 60 lags fixed by S's formulas |
| LTC | policy | — | M | M | the annuities by months in care, two counts and a frozen amount each; the basis per point |
| Child | policy, in utero first | — | M | M | the payer's waived strand as a second count; the once-only ledgers as history; a 1,201-month frame |
| Pension | policy, deferral then payout | — | L | M | two phases' opening states; the 공시이율 path onto the valuation clock; the ladder and vintage per point |
| VA | policy, two accounts | — | M | M | the fund value per fund; the struck annuity and the annuitised count in payout |
| Immediate | policy, payout from inception | — | M | M | an opening obligation `pols_if` on SPIA's count; the life strike as history |

### 6.1 Term life (정기보험) — `Term_KR_SEC` (E: M, C: M)

*Today:* policy clock, `age(t) = x + t // 12`, frame `0 .. proj_len() − 1` from issue: `12 N_y`,
`N_y = horizon_ceiling()`, which is `renew_ceiling − issue_age` on a 갱신형 (*gaengsinhyeong*,
renewable) point, renewing every `term_y` = 10 years at attained 보험나이 (insurance age) to the
ceiling of 80, and the term itself on a 비갱신형 (non-renewable) one (`term_y` on a 년만기 point,
`expiry_age − issue_age` on a 세만기, to-age, one); `min(N_y, n)` under `contract_boundary =
current_term`. All ten points are new business (240, 240, 480, 120, 240, 240, 180, 360, 420 and
240 months). S has no in-force mechanism: no duration column, no `proj_start()`, and
`pols_if_init()` returns the literal 1.0, read from no column (jplib's M0 item 0 put a
`pols_if_init` column on every S table; krlib has none yet). A scratch E prototype (S's source
rewritten, 14 cells added and 32 of its 87 replaced) restated S's ten points and six variants at
123 months in all, as shipped and then with every switch that ships at 0 or off on. Carrying the
three states below, and the premiums paid to date as a column that proved derivable, it
reproduced S from the restated month on 143 rows a pass, three passes: the 16 twins and 4 future
rows bit for bit, and the 123 derived rows bit for bit on 84 and to 4.3e-16 on the rest, the
pool's three cells alone, over 1,413,381 values a pass. Each state dropped still passes all
seven of S's checks. Without the waived share, premiums run up to 0.33% high in a month; without
the pool, the reinstatement point's in-force runs up to 1.58% low and its premiums up to 1.51%
low, and every point publishes an empty pool at `t = 0`. S recomputes the premium of the term
under way from today's inputs, which no splice can see (K14): the premium table, the class
table, the mortality table through `qbar` and a `Projection` Reference, `prem_int_rate`, each
reprice it. Term_KR_S has no selective lapsation, so no share of the issued cohort is read and
none is carried.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: the start of month 0, after month `d − 1`'s reinstatements.
- `premium_mth_pp_init`, history (b): the monthly premium of the 보험기간 (policy term) under way —
  one cycle on a 갱신형 point, the whole term on a 비갱신형 one — in whole won. It is fixed at the
  term's start, at issue for the first cycle and for every 비갱신형 point, on the scale then in
  force, and S recomputes it from today's `prem_rate_table.csv`, `rate_class_table.csv`, the
  shortened-pay factor at today's `prem_int_rate`, and, for every unpublished cell (points 7 to
  10), today's `mort_table.csv` through `qbar`. It takes DIA's frozen-weight shape: present
  exactly where the term under way began before the valuation month, `d > 0` and `d mod 12n ≠ 0`
  (every `d` in the term on a 비갱신형 point), blank on new business and in a cycle's first month,
  whose 갱신 is the projection's first event at today's scale (uklib's decided instant).
  `premium_mth_pp`, `prem_pp`, `premiums`, the renewal commission, the acceleration's premium
  deduction and `check_prem_level_resid` read it to the term's end; the decline's jump divides
  by it, so a premium of 0 is refused. Its K14 tests, each worked on the prototype
  (*Measurements*): point 3 at `d = 130` carries ₩21,000 where S, under a cycle-2 cell repriced
  to ₩23,000, gives ₩23,000, that term's 110 months of premiums 7.28% higher in S and the next
  elastic decline (β = 0.5) 0.3121 in S against 0.3266; point 5 at `d = 12` carries ₩6,620 where
  S at a 적용이율 (pricing interest rate) of 3.5% gives ₩6,350 (−4.08%), a Reference repricing
  history, which jplib's Term has no case of.
- `wop_waived_frac_init` (a): S's `u(d)`; 0 where the waiver is off, on new business, in a 갱신형
  cycle's first month (S resets it there [S6]) and from 납입완료 (the end of premium payment) on.
  The 장해 (disability) test sits in the trigger, so there is no deferral pipeline.
- **The 부활 (reinstatement) pool** (c). Lapses stay reinstatable for `W = reinstate_window` = 36
  months [S2 제28조], and `pols_lapse_pool` and `pols_lapse_expire` look back that far. The
  companion is `lapse_pool_sec.csv`, keyed `(point_id, lag)`, lags 1 to `min(W, d)` in IUL's
  ladder shape, each `L(d − k)(1 − ρ_m)^(k − 1)`, the lives counted as `policy_count` counts the
  policies, measured at the instant; vintage `k` expires at `t = W − k`. Every point in force
  carries it, the module on or off: S tracks the pool either way, `result_pols()` publishes it
  and `check_lapse_pool` closes it. Its length is a `Projection` Reference's (36), which `Data`
  cannot read, so `proj_len()` checks each point's count of lags and its last. **One column, not
  jplib's two:** no cohort share reads the pool here, so the per-policy-issued column of §4
  *Settled by Term's E step* has no reader. The lives are not taken per policy in force: S
  reaches a point in cover that counts no policy and holds a pool (a lapse table whose
  first-year rate is 1: point 8's `pols_if(1)` is 0.0 and its pool 0.99999), and the prototype
  restated it at 1, counting 0, and reproduced S exactly.
- (d), derivable: the cycle index, start age and length; later cycles' premiums at today's
  scale; the payment months (월납 alone), `prem_payable` on the policy clock, the decline and
  waiver-reset months; the issue premium `comm_init_pp()` reads, charged on new business alone
  with no clawback. **The premiums paid to date**, which the 만기환급형 (return-of-premium) form's
  maturity benefit returns, are derivable on a 비갱신형 point as `premium_mth_pp_init × min(d, 12
  n_p)`, equal to S's `cum_prem_pp(d − 1)` bit for bit in all 240 months of point 6 and of its
  variant with every module on; on a 갱신형 point they span cycles priced at scales no column
  holds. The contract writes the 만기환급형 on the 비갱신형 20-year form alone [S12]; S projects a 갱신형
  만기환급형 from an extended 10-year cell, a ₩71.8m maturity on point 3, every check True. Refused,
  no column is needed (*Decided* 2). The suicide and contestability clocks and the 부활 arrears are not
  monetized.

*E — rebase* (R1a), 31 sites in 24 cells:
- *Frame,* through `end_mth()`, S's frame from issue: `proj_len()` and `proj_years()`, the
  bounds in `pols_if` and `pols_if_at`, `pols_maturity`'s `t != proj_len() − 1`,
  `renewal_decline_rate`'s `t >= proj_len() − 1`, `accel_available`'s `t < proj_len()` and
  `check_decline_timing`'s. Under `current_term` the frame is the cycle in force at the
  valuation date, `12 min(N_y, k0 n)`. S has a twin for it only in the first cycle, and S's 전기납
  (whole-term pay) resolves `pay_term()` to `proj_years()`, so the lapse curve's 납입기간 follows
  the frame: a row in force in cycle 2 (125, 130, 239) reproduced S's point 3 with its ceiling
  lowered to 60, a ceiling run ending with cycle 2, to 1.7e-16, and its first lapse rate is
  0.61%, where point 3 at the ceiling reads 1.72% (*Decided* 1).
- *Clock:* `age`, `policy_year` and `term_index` (`t // 12`); the decline's and its check's `(t
  + 1) % 12n`; `prem_payable`'s and `wop_waived_frac`'s `12 n_p`; `comm_new_term`'s first month
  of cycle `k`; renewal commission's `t >= 12`; acquisition, initial commission and its count
  `pols_if_at(0, …)` at `t == 0`; `comm_init_pp()`'s `prem_pp(0)`, which becomes a cycle-keyed
  `premium_mth_pp_k(1)`; and the inflation exponent, whose text stays.
- *Bases:* `pols_if` at `t == 0`, `wop_waived_frac` at `t <= 0`, `check_prem_level_resid`'s `t
  <= 0` and `check_waiver_reset`'s `t == 0`; `cum_prem_pp`'s `range(int(t) + 1)` from issue; the
  pool's `range(max(0, t − W), t)` and the expiry's `t − W < 0` reach the companion.
- *Counts:* `check_pols_roll_fwd_resid` reads `pols_if(t + 1)`, which holds month `t + 1`'s new
  business, and so reads `pols_if_at(t + 1, BEF_NB)`.

The nine `range(proj_len())` loops stand. `is_active(t)` guards what S gets wrong before issue:
`mort_rate_at_age` raises `KeyError` below age 19, `lapse_rate` at policy year 0 or less
extrapolates the log-linear curve above 4.6% without a word, `term_index` reads term 0 and
`renewal_decline_rate` fires at `duration_mth = −1`, where `(t + 1) % 12n` is 0. Unlike jplib's
Term, S's `pols_if(T)` is 0.0, every survivor having left through `pols_maturity` at the end of
the last month, and E's `BEF_NB` at `proj_len()` is 0.0 too, the same floats subtracted. Over
308,632 cached calls on nine rows, the longest covers among them, no cell of `t` was called at a
negative month or past `proj_len() + 1`.

*E — inputs, counts and caps.* Only expense inflation moves (D7), `(1 + π)^(t // 12)`, which
keeps its text and steps on the valuation date's anniversaries; the splice holds it at 0 (left
on, a row restated at 1 parts from S at months 12, 24, …). There is no discount, interest, FX or
index path; `prem_int_rate` and `accel_disc_rate` are flat References. Mortality (attained 보험나이,
no improvement), lapse (policy year, stretched over the 납입기간, the premium-paying period), the
premium scale (form, sex, cycle start age and length, class, shortened-pay factor), the waiver
and the decline stay on the policy clock.

The counts are S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE`, `BEF_DECLINE` and `AFT_DECR`, plus
`BEF_NB`, which takes month `t − 1`'s reinstatements and, after the last month, its maturities.
Acquisition and initial commission go on `pols_new_biz(t)`. S charges both on the count at `t =
0`, so T1 holds at any count once M0's count column exists. Renewal commission runs from
`duration_mth >= 12`, and `comm_new_term` falls in a renewed cycle's first month. Nothing is
clawed back. T4 at 2.5× moved none of 362,184 per-policy values on the prototype's 143 rows, and
every counted value scaled to 3.2e-13.

Three caps are bound first, and SEC writes each bound second (M0 item 0): mortality, `min(1.0,
mort_be_factor × base)`; the accidental share, `min(1.0, acc / q)`; and the decline,
`min(renewal_decline_max, d0 × jump^β)`. None binds as shipped. The largest annual `q` on any
point read is 0.0220 (point 3 at 79), and the table's at the contract's oldest attained age, 94,
is 0.1334, so the mortality cap test needs a factor of 7.5 or a variant table; the largest
accidental share read is 0.169, and the table's below 95 is 0.351 (male 19), so that cap test
needs a variant table too; the decline's binds at β = 1 (0.2 × 21,000/9,000 = 0.467 on point 3
at 119) and not at 0.5 (0.379 at most, point 3's third renewal). Bound first, a NaN reads as the
bound with every check passing: a NaN `mort_be_factor`, or a NaN table rate, reads as certain
death (the anchor's net −₩100,515,496.00, against +₩108,809.94); a NaN accidental rate makes
every death accidental; a NaN `renewal_decline_base` reads as 0.4, and 0.6 is cut to it
silently. A NaN `renewal_decline_max` gives a NaN decline and fails five checks today; bound
second it gives the uncapped decline, so SEC refuses a non-finite one, as jplib's does.
Uncapped, and each refused outside [0, 1]: the lapse rate, `lapse_be_factor` times the table (at
30 the first year's 1.38 gives complex counts, every check True, `check_net_cf_resid`'s
`float()` discarding the imaginary part with a `ComplexWarning`); the waiver's incidence and
recovery and the reinstatement rate (complex past 1, every check True); `accel_take_up` (past 1
negative death claims, −₩6,093.82 at `t = 0` on point 7; below 0 death claims above the sum
assured); and `renewal_decline_base` and `_max`. There is no lapse bound to keep.

The four module flags are read with `bool()`: a blank reads as on, every check True (on the
anchor, net ₩86,902.62 with a blank `waiver`, ₩214,668.75 with `accel`, −₩168,197.63 with
`acc_death`, ₩104,402.08 with `reinstatement`), and one text value makes the column text, in
which `bool("0")` is True on every point.

*Splice months:* 1 (the first vintage), 11 to 13 (the anniversary; renewal commission from 12),
35 to 37 (the first expiry, a full companion), 48, 64 (a share waived on points 3 and 4), 118 to
121 (point 3's first 갱신: the decline at 119 reading the column over today's next price, today's
scale, the waiver's reset and `comm_new_term` at 120; point 5's 납입완료 at 120, its premium
stopping and its lapse stepping to 0.8%), 125 (point 8's pool reinstating), 130 (the column
carried into cycle 2), 238 to 241 (point 9's 납입완료; the anchor's last month, a maturity at `t =
0`; point 3's second 갱신), 300, 359 to 361, 400, `T − 1` on every point. Variants, changing S's
columns only: point 3 with every module (three claim kinds a month); point 6, the 만기환급형, with
every module (four at maturity); point 3 issued at 45, its final cycle five years; point 5 with
the waiver and the pool (the share zero from 납입완료); point 4 with every module; point 9 with the
waiver, the pool and the 재해사망 (accidental death) uplift. Reference passes: β 0.5 and 1.0, below
and at the decline cap; `comm_new_term_rate` 0.6; `wop_rec_rate` 0.1. Still to add: each cap
binding (mortality, the accidental share), the acceleration's full-payment branch
(`accel_full_limit` raised past a sum assured), a 세만기 90 point and a 30년만기 one from 65 (the
oldest attained age), and a point counting 0 in cover with a pool.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]` for both columns, padded from 0, with a sex code
  per point and its last age an int cell. `rate_class_table` becomes each point's two ratios in
  `Data`, and `lapse_table` three float cells (S reads three `.loc` per call). The premium
  scale's published cells are row vectors scanned, as Term_JP_SEC's are, each `(form, sex)`'s
  anchor its rate, issue age and term, and the anchor's mean a cell of its own reading the
  table, its key being an input's. The pool becomes `[idx, lag]`.
- *Decodes:* `sex`; `renewal_type`, `maturity_form` and `contract_boundary` to flags;
  `rate_class` to its ratios; `premium_mode` refused unless `monthly`; `term_y` and `expiry_age`
  to `policy_term`; `pay_term_y`, `renew_ceiling` and `issue_age` to ints (S truncates 40.7 to
  40: refused); the four module flags to int64; and `premium_mth_pp_init` to a value and a flag
  (R8).
- *Codes:* `BEF_NB` 0 to `AFT_DECR` 4; `DEATH` 0, `ACC_DEATH` 1, `ACCEL` 2, `MATURITY` 3,
  `LAPSE` 4 and `ALL` 5, so one inner width, 6, the timing 5 a code `pols_if_at` refuses.
- *Sums.* Up to four kinds are non-zero in a month (death, the accidental second sum assured,
  the acceleration and, at maturity, the 만기환급형's return). A left-to-right total parts from S's
  `sum` in 329 of 4,680 months on the shipped points and the six variants, and in 410 of 1,584
  at the longest covers with every module on; on the shipped points alone at most two are
  non-zero and it parts in none of 2,760. So `ALL` is a Neumaier loop held to S by `float.hex`,
  and so are the pool (a plain loop parts in 2,908 of 4,696 months) and `qbar` with the anchor's
  mean (1,314 and 1,604 of each sex's 3,896 keys, `x` 19 to 79 by `m` 1 to 71); Neumaier's
  equals `sum` on all of them. `cum_prem_pp` sums whole won, which a plain loop adds exactly,
  equal to `sum` in all 1,332 months read. `check_net_cf_resid` reads `result_cf()` (R17);
  written on cells, it is S's.
- *Python left in projection cells:* the pandas reads in `mort_rate_at_age`,
  `acc_mort_rate_at_age`, `class_mort_ratio`, `class_prem_ratio`, `lapse_rate` and
  `prem_rate_mth`; the generators in `claims(t, None)`, `mort_table_mean`, `cum_prem_pp` and the
  pool; six text accessors, nine cells comparing them and five keying a table by them; four
  `bool()` flags; seven constant `ValueError` messages, `pols_if_at`'s on the count's chain; and
  the premium's `int(raw / 10 + 0.5)`, an `int` of a double that stays (*No Python call kept*).
  There is no `round`, `math`, keyword call or float parameter. `pols_lapse_pool(0)` returns the
  int 0 (`sum` of nothing) on every point.
- *Caches,* from the contract. `t` takes 12 × (90 − 19) + 120 + 2 = 974: the 세만기 90 from 19, 852
  months, issued 120 months on, its month after and the roll-forward's `t + 1` there. `(t,
  timing)` and `(t, kind)` take 974 × 6. `k` takes 8, seven cycles from 19 to 80, the last of
  one year; `lag` 852, fewer than the months in force, `reinstate_window` having no contractual
  bound; `x` 95, the 30년만기 from 65 reaching 94; and `(x, m)` 80 × 72, as a term starts at 19 to
  79 and runs 1 to 71 years.
- *Bounds.* S enforces none of the product's: issue age 19 to 65; 년만기 10, 20 or 30 years; 세만기
  60, 65, 70, 80 or 90, above the issue age; the 갱신형's 10-year cycle and ceiling of 80; 전기납,
  10년납 or 20년납, shorter than the term, and 전기납 on a 갱신형; ₩30m to ₩500m of cover in ₩10m units;
  월납. `proj_len()` refuses each through a lower-case Reference, `Data` the menus as code sets,
  with `2**53` on the int columns. Two int References are computation parameters:
  `reinstate_window`, 36, which S needs whole (`range` of 30.0 raises `TypeError`) and which
  ships as 36.0, refused unless a whole number of months; and `accel_prognosis_months`, 12,
  which S takes at 6.5 without a word (point 7's net ₩1,072,099.19), refused unless whole.
- *Never reached:* `accel_cap_binds()` and `premium_mode()`, which no formula reads;
  `accel_amount`'s full payment below ₩10m, under the contract's ₩30m floor; `pay_factor`'s
  `m_p <= 0`; and the table's terminal rate of 1 (male 113, female 112), past every frame.
  (`lapse_rate`'s `n_p <= 1` is reached, by a one-year 세만기 term the contract accepts,
  expiry 60 from issue age 59: M1's review, finding 12.) M22's form covers
  `(1 + π)^(t // 12)` and `jump^β`.
- *The stack.* The prototype's count runs one cell a month, and so does the waived share, beside
  it and not inside it. Cold `net_cf` runs 860 deep at the longest cover issued now or 120
  months on, 852 months on the books, and 859 in force at 1; the count's `BEF_NB` 857 and the
  waived share 854. At about 240 bytes a level that is about 200 KiB compiled: a margin of about
  5 under the 1 MiB asserted here, and of 1.6 at uklib's widest CI factor, 3.2. No blocking by
  year is needed.

*S's own defects met:*
- The caps bound first and the `bool()` flags, above, each with every check passing.
- No bound is enforced. Issue age 85 on a 20-year point projects to 104, and 101 to 120, every
  check True; 18 raises `KeyError`. A 세만기 expiry at or below the issue age projects an empty
  frame (`proj_len()` −60) whose checks pass vacuously, and `term_y` 0 with no expiry −480 or,
  on a 갱신형, a frame of 480 months netting −₩13.5m. A ceiling of 85 projects 540 months, and 125
  raises `KeyError` at 121. Off-menu terms (37 years, 15-year cycles, a 75 expiry), a 30년납 on a
  20-year term, a 20년납 on a 갱신형 (cover free from month 240: net −₩6.86m), a sum assured of 0,
  and a 갱신형 만기환급형 all project, every check True; a blank sum assured raises `ValueError`.
- A premium mode other than `monthly` is read by no formula: `annual` projects as 월납.
- Zero divisors reached by inputs S accepts: `pay_factor` at a `prem_int_rate` of 0 or −1 on a
  shortened-pay point; `accel_payout_pp` at an `accel_disc_rate` of −1; `lapse_rate`'s `end /
  start` at a first-year rate of 0; `acc_mort_share` at a table rate of 0; and the decline's
  jump at a premium of 0, a sum assured of ₩1,000, whatever β. Each raises `ZeroDivisionError`.
- Checks that cannot fail: `check_waiver_reset` with the waiver off and `check_decline_timing`
  on a 비갱신형 point, each on eight of the ten points; and every check at an infinite tolerance.
- The acceleration deducts twelve months of premium wherever the month is payable, in the last
  eleven months before 납입완료 or expiry too, where fewer fall due: claims_accel on point 7 ₩169.06
  and on point 9 ₩21.05 lower than with the months due. A renewal inside the prognosis is
  ignored; no point reaches it. These move numbers S's goldens pin, and are kept in both models
  and recorded; every other defect above is a state S should never reach, refused in SEC alone.

*Names:* the four `provenance` cells of `prem_rate_table.csv`'s female 갱신형 rows (lines 12 to 15)
name [S6]'s two plan options, `1형(기본형)` and `2형(보장추가형)`, and line 8 names the male cell `online
갱신형_기본형`, the product's channel and option. They are option names in CLAUDE.md's sense, as
jplib's Endowment's `S型` and `J型` were, and M0 rewords them by design. A case-insensitive,
NFKC-normalised search of every column of the five CSVs (1,438 cells) for 144 terms — every
publisher, brand, product, plan option, document code, URL host label and file stem `sources.md`
cites, in Hangul and Latin — finds nothing else; the `model_point_table.csv` `note` column names
none. `provenance` names the supervisor's 계리가정 가이드라인, the 경험생명표 and the 완전생명표, public bodies'
tables.

*S tests:* the module pins no CSV set, but two of its tests write beside the shipped model,
`model_point_table_trunc.csv` (`test_pitfall_truncation_shortens_the_cycle_not_the_horizon`) and
`mort_table_doubled.csv` (`test_an_input_can_be_swapped_without_touching_formulas`). The
conventions' `test_every_csv_beside_the_model_is_actually_read` fails Term_KR_S once SEC CSVs
sit beside it, and so do krlib's two provenance tests, which every CSV but
`model_point_table.csv` must pass: neither `model_point_table_sec.csv` nor `lapse_pool_sec.csv`
has a `provenance` column. A generated file would need either an exemption beside
`model_point_table.csv`'s, as model points and their state, or a `provenance` column whose every
cell begins with `[std]`, `[unverified]`, `[S#]`, `[R#]` or `[REG-R#]`, none of which says
"restated from S" (*Decided* 3). An SEC entry fails the `_S`-suffix test,
`test_pols_if_is_the_start_of_period_count` (SEC's `pols_if_init()` is 0 on new business) and,
at EC, the `point_id` test.

*Decided,* each as the analysis recommended (§9's form; the numbers are the ones this note
cites):
1. `current_term` in a later cycle: the frame is `12 min(N_y, k0 n)`, and 전기납 resolves to
   it, S's own formula. It equals S with the ceiling lowered, and no S row is its twin, so it
   has a test of its own.
2. The 갱신형 만기환급형, which the contract does not write, is refused in `Data`; the
   premiums paid to date are derived from the premium column on a 비갱신형 point, and no
   column carries them.
3. The generated inputs take KR5's exemption from krlib's two provenance tests by their key,
   `point_id`: `model_point_table_sec.csv` and `lapse_pool_sec.csv`.
4. The premium column holds a whole number of won above 0, as jplib's does.
5. `reinstate_window` ships as 36.0 and `accel_prognosis_months` as 12.0, each refused unless
   whole, by §4's *Settled by Term's C step* rule, taken at E.
6. The acceleration's twelve months of premium deducted past 납입완료 and near expiry is kept
   in both models and recorded (§9 item 8).
7. The oldest attained age is the composite's: a 30년만기 from 65 reaches 94, so `x` is 95.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13.18, modelx
0.33.0, pandas 3.0.5, numpy 2.5.3 and modelx-cython 0.1.0 with gcc 13.3. The 1-minute load was
0.4 for S's timing and 2 to 9.5 later, beside other analyses; each figure is from
`scratchpad/bin/timed.py`, elapsed and the children's peak RSS.

- *S's run.* The read takes 0.20 s, and the ten points through both reports and seven checks
  1.93 s: 2,760 rows, every check True, 136,427 cache entries (5,931 on point 4 to 23,613 on
  point 3, about 49 a month), peak 277 MiB. The S module (119 tests) and Term's conventions (29
  and 1 skipped) give 148 passed and 1 skipped in 9.7 s, peak 328 MiB.
- *Cold depth,* by modelx's stack trace on a fresh read. S's count chain runs **four cells a
  month**: `pols_if`, then `pols_if_at` at `AFT_DECR`, `BEF_DECLINE` and `BEF_LAPSE`.
  - S's cold `net_cf` runs `4N + 4` or `4N + 5`: 965 on the 240-month points, 1,925 on point 3,
    and 3,412 at the longest cover the contract admits (세만기 90 from 19, 852 months), 2,932 on
    the 갱신형 from 19 (732); `pols_if(N)` the same or one more; the pool's at `N` 141 less.
  - S's waived share alone runs one a month back to its cycle's start: 121 on point 3, 852 on a
    세만기 90 point with the waiver on. An ascending `result_cf()` runs 10 and every check 11.
  - The prototype's cold `net_cf` runs 860 at the longest cover issued now and 120 months on,
    859 in force at 1, 740 on the 갱신형 from 19: months on the books plus 8, whatever is on. The
    count's `BEF_NB` runs plus 5, the waived share plus 2. 308,632 cached calls on the nine rows
    were all at `t` from 0 to `proj_len() + 1`. 67.7 s, peak 837 MiB.
- *Restatement,* inflation at 0 in both: 143 rows a pass (16 twins, 123 derived, 4 future),
  1,413,381 values, every report column, every count timing, every claim kind and the total, the
  state cells and the five residuals; 3,500 pool lines. The variants are 101 (point 3, every
  module), 102 (point 6, every module), 103 (point 3 at 45), 104 (point 5, the waiver and the
  pool), 105 (point 4, every module) and 106 (point 9, the waiver, the pool and the 재해사망
  uplift); the futures (3, 13), (8, 13), (101, 120) and (102, 7).
  - As shipped: 104 rows bit for bit; worst 3.6e-16 (`pols_reinstate`), residuals within
    2.8e-17; every check True on every row. 64.9 s, peak 463 MiB.
  - β 0.5, `comm_new_term_rate` 0.6, `wop_rec_rate` 0.1: 104 bit for bit, worst 4.3e-16
    (`pols_lapse_expire`). 80.6 s, 465 MiB. β 1.0, the decline at its cap: worst 3.7e-16. 91.5
    s, 465 MiB.
  - The non-zero differences are the pool's three cells only, `(1 − ρ)^(k−1)` carried and then
    `(1 − ρ)^t` applied where S raises once.
  - `current_term` in force in cycle 2, at 125, 130 and 239, against S's point 3 with its
    ceiling at 60: 1.7e-16, every check True.
  - A point counting no policy in cover with a pool, S's point 8 under a first-year lapse rate
    of 1, restated at 1 (count 0, pool 0.999989) and 2: exact and 1.5e-14.
- *Each state dropped,* over the remaining frame, the switches on, every check still True (18.8
  s, 270 MiB):

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived share | 3, 4, 104, 106 | 64, 130, 400; 64; 37; 37 | premiums +0.006 to +0.261% over the frame, +0.33% in a month; net +₩433 to +₩18,214 |
  | pool | 8 | 12 / 37 / 125 / 300 | premiums −1.05 / −1.51 / −0.54 / −0.07%; deaths −1.08 / −1.54 / −0.56 / −0.07%; in force −1.11 / −1.58 / −0.57 / −0.08% at worst |
  | pool, module off | 1, 3 | 120, 130 | counts unmoved; the pool 100% low at `t = 0`, 33.0 and 22.6% low summed |
  | premiums paid, derived | 6 | 12 / 120 / 238 | maturity −5.0 / −50.0 / −99.2%; net +₩0.40m / +₩4.01m / +₩7.95m |
  | premium of the term under way | 3, 5, 7, 9, 102 | 130, 130, 60, 400, 120 | nothing, at today's References (K14) |

- *K14,* an input moved at the valuation date, S read under it and E opened from S as it ran
  (8.0 s, 150 MiB):

  | Input moved | Point at `d` | Column | S | That term's premiums in S |
  |---|---|---|---|---|
  | cycle-2 cell (M, 50, 10), ₩21,000 to ₩23,000 | 3 at 130 | ₩21,000 | ₩23,000 | +7.28%; next decline (β 0.5) 0.3121, not 0.3266 |
  | `prem_int_rate`, 2.5% to 3.5% | 5 at 12 | ₩6,620 | ₩6,350 | −4.08% |
  | mortality ×1.2 from age 65 (an extended cell) | 7 at 60 | ₩40,040 | ₩48,050 | +19.27% |
  | (만기환급형, F, 50, 20), ₩147,500 to ₩160,000 | 6 at 120 | ₩44,250 | ₩48,000 | +8.48%; maturity ₩8,695,372.15, not ₩8,016,046.20 |
  | 건강체 male premium ratio, 0.7626 to 0.80 | 10 at 120 | ₩49,480 | ₩51,910 | +4.91% |

  A uniform ×1.1 on the mortality table moves no extended premium (40,040 both): the extension
  is a ratio of two means.
- *T4,* on the prototype's 143 rows, the switches on: at 2.5× no per-policy value moved
  (362,184), and counted values scaled to 3.2e-13; at 10⁶ policies S's absolute tolerances fail
  `check_pols_roll_fwd` on 134 rows, `check_lapse_pool` on 112, `check_pols_payer` on 70 and
  `check_net_cf` on 38. 197.9 s, peak 195 MiB.
- *Sums* (13.8 s, 283 MiB), *defects* (28.9 s, 164 MiB) and *names* as given above.
- *S compiled* for M0's toolchain test, on a scratch copy with jplib's `build_sec_cy.py`: the
  spec `t` 854, `k` 9, `x` 96 and `(x, m)` 96 × 73, a sample of `result_cf()` on all ten points.
  Built in 82 s; 41 `Projection` cells of C ints alone return C scalars, every one at its spec
  size and each size taken; compiled `result_cf()` equals modelx's on all ten points bit for
  bit. 88.4 s, peak 372 MiB, load 8.5.

#### Record — M1, done 2026-12-20

Built in three commits, as KR2 and §7 ask, in a worktree of their own rebased onto `f90b4c5`
(M0's review rework and the plan's records) before the gate, and landed after `0eb6365`:
`Term_KR_S` copied with only `_name` changed (`5d8dfca`), the enhancement (`2826da5`), and
the Phase 1 fingerprint frozen alone (`d3e1451`); the hashes are as landed. One agent
built it on its brief, the prompt and the coordinator's three directions (fast-forward to
`5461dde` first; no company or product name in any file it authors, a carrier cited by its
source tag; rebase onto `f90b4c5` before the gate), and injected 75 faults into scratch
copies of its work: 74 fail the test meant to catch them, and one, a fault of the
new-business count, passes the count's own test and fails the splice, which the module run
whole holds it to. One fault, the acceleration deducting today's premium where the point
carries another, passed every test of the module, and
`test_the_acceleration_deducts_the_premium_carried` was added for it (*Faults*). The rebase
met one conflict, in `test_model_conventions_kr.py`'s `CLOSING_POLS_IF` comment, resolved
keeping both sides. Nothing is pushed.

| Step | Commits |
|---|---|
| The copy | `5d8dfca` |
| The enhancement | `2826da5` |
| The fingerprint | `d3e1451` |

`2826da5` changes 19 files, 9,425 lines added and 1,343 removed; `d3e1451` adds the
fingerprint's 1,772 lines to `test_term_life_kr_sec.py` alone.

**What exists now.**
- *`Term_KR_SEC` at stage E.*
  - `Projection` keeps all 87 of `Term_KR_S`'s cells: 2 unchanged (`sex`,
    `horizon_ceiling`), 37 with a new docstring only, and 48 rewritten. It drops none.
  - It adds 13 cells:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `is_active`, `end_mth`, S's frame from issue, and `pols_new_biz`;
    - the opening state's accessors: `premium_mth_pp_init`, `wop_waived_frac_init` and
      `lapse_pool_init(lag)`;
    - `premium_held(t)`, where the column's premium is paid, and the cycle-keyed
      `premium_mth_pp_k(k)` and `prem_rate_mth_k(k)`, today's scale for a cycle, which
      `comm_init_pp()` reads as `premium_mth_pp_k(1)`.
  - Five lower-case References hold the contract's bounds, which `proj_len()` checks:
    `issue_age_min` 19, `issue_age_max` 65, `renew_ceiling_max` 80, ints, and
    `sum_assured_min` 30,000,000.0 and `sum_assured_max` 500,000,000.0. Two int References
    ship as floats, `reinstate_window` 36.0 and `accel_prognosis_months` 12.0, each refused
    unless whole (§6.1, *Decided* 5). `Data` holds the menus as code sets: a 년만기 term
    of 10, 20 or 30, a 세만기 expiry of 60, 65, 70, 80 or 90, the 갱신형's 10-year cycle,
    전기납 or 10년납 or 20년납, 전기납 on a 갱신형 point, ₩10,000,000 units, 월납, and no
    갱신형 만기환급형 (*Decided* 2).
  - `Data` keeps S's seven cells, two rewritten (`model_point_table`, reading
    `model_point_table_sec.csv` and checking it by 18 rules in turn; `prem_anchor_table`,
    checking the premium table by 5), and adds ten: `lapse_pool` (6 rules),
    `lapse_pool_count` and `lapse_pool_last`; `mort_age_first` (5 rules) and
    `mort_age_last`; `rate_class_ratios` (3 rules); `lapse_rate_start` (3 rules),
    `lapse_rate_end`, `lapse_rate_post` and `lapse_rate_max`. And two References,
    `lapse_pool_file` and `future_horizon_mth`, 120.
  - The count: `pols_if_at(t, "BEF_NB")` forms month `t − 1`'s `BEF_DECR` count and takes
    it through the three decrements in one product, in S's order, plus the reinstatements,
    less the maturities, one cell a month back to `t_entry()`; 0.0 into `proj_len()`, as
    S's `pols_if(proj_len())` is. The waived share is a chain of its own, one cell a month,
    based at `t_entry()` and at each renewed cycle's first month. The pool's opening
    vintages are a plain loop counted to the float window, then S's `sum` over the frame's.
  - The checks' tolerances scale by `max(policy_count() + pols_lapse_pool(t_entry()),
    1)`; `check_decline_timing` and `check_waiver_reset` fail a NaN, and the decline's
    boundary is read in cover alone.
  - Docstrings: the model's, both Spaces' and every cell's on the valuation clock, the
    symbol map naming the 13 new cells. Where S's docstrings name carriers, the SEC ones
    cite by tag or describe generically: the Projection docstring's lapse rubric ("the [S1]
    carrier's published 해약환급금 예시", S: 한화생명's) and 갱신 rubric ("A premium waiver
    already running does not survive the renewal [S6]", S: 흥국생명, verbatim); the Data
    docstring's premium-table rubric ("That carrier does not sell its first plan option to
    women, so its four female rows are on its second option", S: 흥국생명 and its option
    names, 1형(기본형) and 2형(보장추가형); its paragraph on the two carriers' levels, which
    named 흥국생명's 비갱신형 premium, left out); and the cells whose S docstrings
    name 흥국생명, 한화생명, 푸본현대생명 or 삼성생명 (`renew_ceiling`, `acc_death`,
    `prem_rate_mth`, `pols_decline`, `wop_waived_frac`, `claims` and `comm_new_term`),
    rewritten shorter and naming no one: where they cite, by tag ([S1], [S2], [S6], [S10],
    [S12]); `prem_rate_mth`, `pols_decline` and `comm_new_term` keep no citation of the
    passages that named the carriers. `Term_KR_S` is left as it is.
- *The generated inputs*, by `python tools/gen_sec_points.py Term_KR_SEC`:
  `model_point_table_sec.csv`, 23 rows (the ten twins; twelve derived rows, (1, 130),
  (1, 239), (3, 119), (3, 120), (3, 130), (4, 64), (5, 130), (6, 120), (7, 170), (8, 125),
  (9, 235) and (10, 120); and (3, 13) issued 13 months on), and `lapse_pool_sec.csv`, 432
  rows, 36 lags for each of the twelve in force. `--check`: "the generated files are
  current".
- *The SecSpec* in `kr_sec_support.py`'s product specs: `_term_premium_held`,
  `_TERM_STATE`, `_TERM_POOL`, `_term_pool`, `_code_of`, `_TERM_CODED`, `_term_c4_also` and
  the `"Term_KR_SEC"` entry, `exempt={"result_pols"}`, with the long comment in the
  precedent's form. `check_sec_harness.py`: krlib's copy agrees with uslib's over 149
  statements, 77 and 8 set aside.
- *`test_term_life_kr_sec.py`*, 5,586 lines before the fingerprint, 743 tests: T2 on a core
  of 26 splices and 6 futures, a full grid of 257 splices and 33 futures, with
  `SPLICED_REFS` (inflation 0, `renewal_decline_beta` 1.0, `comm_new_term_rate` 0.6,
  `wop_rec_rate` 0.1, `accel_full_limit` 30,000,000) and nine variants; T3; the rules
  test; the closed-form clock; the cold-depth bound; the chain-refusal test (at E its
  formatted-raise half, as jplib's M1 rework held it); T4's roll-forward, `result_pols`
  against S, 2.5 times the count, a million policies, and a pool carried at a count of 0
  (at 1e8 lives); T5: 115 malformed rows, 16 of them holding the rules' order, 23 malformed
  pools, 3 of them the order, the horizon, a point past cover, 15 points the contract does
  not issue, 16 short pools and windows, a lag the pool lacks, 59 module and domain
  References, 71 References not finite (24 by default), 19 held values not finite (7 by
  default), the interface's edges, 57 unreadable tables and 6 tables at their edges, a read
  past the mortality table, keys written as floats, and every state S reaches on the
  shipped, the spliced and the capped inputs; T6 and the generator's count; the two
  clocks; the committed rows against S; K14's history: the premium carried, a repriced
  scale, a changed 적용이율, the acceleration's deduction, a 갱신 at the valuation date,
  the pool at the valuation instant, the waived share, and the premiums paid derived;
  `current_term` in a later cycle; inflation, acquisition and commissions on their clocks;
  the premium's end at 납입완료; the caps on mortality, the accidental share and the
  decline in both models, each at its bound and one float either side, and a NaN at each
  bound; each check failing a residual or a state that is not a number; the guards outside
  cover; the block; an extract; the page's unread columns; the runner, a runner outside a
  library and at stage E, and the block's sum; the docstrings and their RST; the shared
  tables; the core's reach; and C2. Its models are scoped to classes: `TestTheSplice`
  holds the splice's two, `TestBesideS` S as shipped, each closed as its class ends; the
  committed model is the module's.
- *The rest:*
  - `run_sec.py`, jplib Term's runner, one point or `--block`, ASCII alone, KRW and
    romanized Korean, a header line first; at E `--cython` stops with `build_sec_cy.py`'s
    message that the model has no `sample_sec.py`, exit 1.
  - `model-sec.md`, *In-Force Implementation Notes*, in jplib's sections (no compiled
    section at E), every column with the instant it is measured at, the departures table
    and the tests.
  - The registry entry, directly after `Term_KR_S`, stage `"E"`, with its `INPUT_FILES`.
  - The conventions' five entries stay empty, each comment saying why Term needs none:
    no `EXTRA_POINT_ASSERTIONS` (S has none to carry; the module holds the count and the
    pool); no `CHECK_EXEMPTIONS` (every check holds on every point); not in
    `CLOSING_POLS_IF` (its `pols_if` is BEF_DECR); no `TWIN_FLOORS` (its twins are S's
    floats in every cell on any Python, its sums S's own `sum`); no `TWIN_FRAME_ENDS` (its
    frame ends at `end_mth()`, S's).
  - The `sec_kr` job, `sec_jp`'s copy over `[term_life]`, `runs-on: ${{ matrix.os }}` and
    Python 3.13; the workflow's header says it came with Term_KR_SEC at M1. M0's job test
    now holds it to the registry instead of skipping, and the wiring test its `needs`, its
    condition, its systems and its Python.
  - krlib's `index.md`: the SEC paragraph, Term's row naming `Term_KR_SEC`, the time
    index's SEC sentence, and the files table's rows for `model-sec.md`, the SEC inputs,
    `run_sec.py`, `build_sec_cy.py` and `kr_sec_support.py`.
  - The generated pages: `model-sec.md`'s stub, the product index's toctree and the
    model's three autodoc pages; `gen_citation_links.py` wrote the page's `[std]` link.
  - `test_sec_support_kr.py`: the toy registry's two comments now say `Term_KR_SEC`,
    registered at stage E, leaves the toy entries as they are.

**Departures and precisions.**
- *Each module Reference not finite is refused on every point* (`renewal_decline_beta`,
  `comm_new_term_rate` and the acceleration's, the waiver's and reinstatement's), where
  jplib's Term held `decline_beta` and `comm_new_term_rate` infinite-only, NaN accepted:
  JPLIB-SEC-PLAN.md §4, *Decided at the review of M7*, refuses a Reference a whole kind of
  point never reads, and the 비갱신형 points never read the elasticity or the commission at
  갱신. Held, NaN or an infinity failing a check where it reaches: the inflation, the three
  expenses and the initial and renewal commission rates, which every point reads; and NaN
  of `mort_be_factor`, the cap and NaN tests' route.
- *The decline and waiver checks* are rewritten value first, `not d == d` and `not abs(u)
  <= tol`, where S's comparisons passed a NaN (§4, *Settled by Medical's E step*), and the
  decline's boundary reads `is_active(t)`: S's form, `(d + 1) % 12n == 0`, fires at policy
  month −1 on a point issued later, which the committed future row met.
- *`Data`'s rules beyond jplib's*, each a state S projects without a word: the menus as
  code sets, the 갱신형 만기환급형, `premium_mode` other than monthly, a table mortality rate
  of 0 and a first-year lapse rate of 0 (each a divisor), a premium table's term of 0, and
  the rate-class table's eight pairs one row each.
- *Two self-guarding cells are left out of T3's "no rate before issue"*:
  `renewal_decline_rate`, which `check_decline_timing` reads in every month of the frame,
  and `acc_mort_share`, which the accidental claims read before the deaths they multiply,
  in S's order; each answers 0 outside cover before any table is read, which the guard test
  holds. Guarding `claims(t, "ACC_DEATH")` by `is_active(t)` would keep them in, a change
  of S's formula that moves no value (decision 4).
- *The waived share's chain is based at each 갱신형 cycle's first month too,* S's reset, so
  the cold-depth test bases it there (`_chain_base`): 11 months deep on the 갱신형 point's
  one-year final cycle, the frame's length on the 세만기 point.
- *The splice runs one Reference pass,* the elasticity at 1, where §6.1's prototype ran
  three (as shipped, β 0.5, β 1.0). β 1 caps every male 갱신 (0.467 at 119 on the 갱신형
  anchor), so a ninth variant, the anchor female, reads [S7]'s female ladder, whose first
  jump stays below the cap (0.333); β 0.5 is held by the K14 test (0.3121 against 0.3266).
  `accel_full_limit` at 30,000,000 joins the switches so that the full payment, under the
  contract's floor at the shipped 10,000,000, is reached (§6.1, *Never reached*).
- *The variants* are §6.1's six (11 to 16, 14 with the acceleration too, at half the
  cover) and its "still to add": a 세만기 term to 90 (17), a 30-year term from 65 to
  attained age 94 (18), the full-payment acceleration (through `SPLICED_REFS`), each cap
  binding (in the caps test, the mortality and accidental share's on one point), and a
  point counting 0 in cover with a pool (the counting-none tests); and the female ladder
  (19). T2's end months are `T − 12`, the acceleration's last year, and `T − 1`.
- *The pool-at-0 test takes 1e8 lives,* where jplib's takes 1e6: krlib's `cash_tol`, 1e-6,
  is a hundred times jplib's, and at a million lives the cash flow residual, 6e-8 at most,
  stays below it.
- *`current_term` in a later cycle* is tested on rows generated from S's 갱신형 anchor with
  its ceiling lowered to 60, then given back the ceiling of 80 under `current_term`: the
  row must carry the state of the run whose 전기납 period is the frame's 20 years, not the
  shipped run's 40 (§6.1, *Decided* 1).
- *What does not apply:* the cohort's share and the pool's second column (no selective
  lapsation), the half-yearly and annual payment modes (월납 alone), and the living-needs
  bar (no bar near expiry); jplib's tests of each are left out, the module docstring says
  why.
- *At stage E* `claims(t, kind=None)` keeps S's default and its `sum` over five kinds, and
  the pool and `qbar` S's `sum`; the C step makes `ALL` a code and the sums Neumaier loops
  (§6.1, *C*). A zero divisor an input brings, a `prem_int_rate` of 0 on a shortened-pay
  point or a premium rounding to 0 at a 갱신, raises S's own `ZeroDivisionError`.
- *The runner* prints a header line first, the product romanized as `run.py` prints it,
  then jplib's lines; the extract and runner tests read from the second.
- *`premium_mth_pp_init` reads NaN where blank* at stage E; the C step's value-and-flag
  form (§6.1, *C*) will read 0.0 there, as jplib's does.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed.py` (elapsed, the children's peak RSS, the 1-minute load at start
and end).
- The module by default, `-m "not cython"`, on `d3e1451`: 420 passed and 323 skipped in
  144.2 s, peak 909 MiB, load 1.46 to 1.97. Within KR6's five minutes and 4.5 GiB.
- The module on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 743 passed in
  329.4 s, peak 1,067 MiB, load 1.97 to 2.37; 219 warnings, numpy's "invalid value in
  scalar subtract", `inf − inf` in the cash flow residual under the held infinite
  expenses, which the held test asks for on the full grid. An earlier full run, with the
  module edited under it, failed the ten tests that replace a formula, whose source
  `inspect` read from the edited file; rerun on the committed tree, all pass.
- krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), the
  conventions holding Term_KR_SEC, run whole with 12 GB available: 2,068 passed and 20
  skipped in 660.0 s, peak 7,755 MiB, load 1.60 to 1.89. The conventions' Term cases alone
  (`-k Term_KR`): 66 passed and 2 skipped in 20.2 s, peak 714 MiB.
- Twins against S at rtol 0 and atol 0: 0 mismatches on all ten; every check True on all
  23 committed points; each derived row and the future row S's frame from its month (13.5
  s, 694 MiB).
- Cold depth on a model just read, every module and switch on: `net_cf` 740 deep on the
  갱신형 point from 19 (732 months) and 860 on the 세만기 point to 90 (852), its chain plus
  9; the count's head its chain plus 6; the waived share plus 3, and on the 갱신형 point 15
  deep, back to its one-year final cycle (4.3 s).
- Generated inputs: `gen_sec_points.py Term_KR_SEC` 2.7 s, 239 MiB; `--check` 2.1 s.
  Fingerprint: frozen in 5.6 s, 448 MiB; `--check` "reproduces its fingerprint", 5.5 s.
- Names search: 78 terms from `sources.md`, the seven CSVs, the two generated ones among
  them: no hits. With `--extra` and §6.1 *Names*' options and brands (41 more: 1형, 2형,
  기본형, 보장추가형, 갱신형_기본형, online, 온라인 and the nine carriers' names and
  romanizations), 119 terms: one hit, `online` in `prem_rate_table.csv` line 8's
  `provenance`, "sold online", M0's rewording of the option name into a description of its
  channel (decision 1); nothing in either generated file.
- The rest of the gate, on `d3e1451`: `gen_sec_points.py --check Term_KR_SEC` "the
  generated files are current"; `gen_sec_fingerprint.py --check Term_KR_SEC` "reproduces
  its fingerprint"; `check_sec_harness.py` exit 0, uslib's against each of the three
  copies, krlib's with 149 compared and 77 and 8 set aside; `doccheck.py` 589 pages, 0
  warnings or errors (201.6 s, 1,763 MiB); `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run` 0 files; `md_lint.py lifelib/libraries/krlib` 0; the wiring and job tests of
  `test_compiled_conventions_kr.py` pass with the `sec_kr` job (in the suite above).

**Faults.** 75, each injected into a scratch copy of the tree, one at a time, never
committed, by `scratchpad/m1/faults.py`, each run against the test meant to catch it:
- *An opening column ignored or recomputed:* the premium column ignored, the premium
  recomputed from today's scale (K14 test); the waived share's opening ignored (the splice,
  the waived-share test); the opening pool ignored, carried a month too far, its vintage
  expiring a month late, its window counted a lag long (the splice, the pool test).
- *A contractual test on the wrong clock:* the attained age, the policy year, the renewal
  index, the decline's boundary, the premium's end, the commission at 갱신, renewal
  commission and the waiver's reset on the valuation clock; inflation on the policy clock;
  the premiums paid counted a month short (the splice, the clocks, the commissions', the
  premium's end and the inflation tests).
- *New business and the count:* acquisition and the initial commission on the count at
  `t == 0`, the initial commission off month 0's premium (the acquisition test); new
  business counted at the first month on the books (missed by the roll-forward test, which
  it was aimed at, and caught by the splice); the count opening on new business too
  (`result_pols` against S); the count's chain two cells a month (cold depth); the count
  based at `t == 0` (T3); the maturity a month late (the roll-forward); `current_term`'s
  frame from the first cycle and 전기납 resolved to the horizon (the `current_term` test);
  the pool read per policy in force (T4).
- *Tolerances:* the roll-forward's and the cash flow's unscaled (a million policies); the
  pool's scaled by the count alone (the pool at a count of 0).
- *Checks and NaN:* the decline check firing before issue (T3); the decline and waiver
  checks passing a NaN; the roll-forward check passing a NaN; the premium-level check
  skipping the last month (the NaN tests); each cap's bound first (the NaN bound test), and
  the mortality cap compared with an offset (the cap-edge test).
- *A refusal removed or misplaced:* the issue age bound removed and off by one, the sum
  assured bound removed (the contract's points); past cover (its test); the pool's lags
  unchecked and the window checked after them (the short pools); the prognosis not held
  whole, the lapse factor's product unchecked, the decline cap's range unchecked, the
  lapse table's largest rate read as the post-완납 rate (the domains); an infinite
  mortality factor and a NaN commission at 갱신 accepted (not finite on every point).
- *`Data`:* a premium on new business, a premium not whole, the term's menu, a 갱신형
  만기환급형, rules 6 and 7 swapped, the waiver's reset, a repeated `point_id`, a flag read
  with `bool`, a waived share on new business (the malformed rows); a mortality rate and a
  first-year lapse rate of 0 (the unreadable tables); a pool lag before issue (the pools);
  the horizon unchecked (its test).
- *Reports, generator, runner and docs:* `result_pols` without the new business; the pool
  generated a `ρ` too far and the waived share a month early (T6); the block projected
  before every frame is asked (past cover), summed plainly (the block's sum), the age
  printed on the valuation clock (the runner); a stale clock phrase and a cell missing from
  the symbol map (the docstrings); the premium carried in the first cycle alone (K14).
- *A test missing, added:* the acceleration deducting today's premium where the point
  carries another passed all 418 other tests of the default run, the splice comparing with
  S, whose premium is today's; `test_the_acceleration_deducts_the_premium_carried` writes
  the column off today's scale on the 세만기 20년납 payer and holds the payout to it, and
  fails the fault (JPLIB-SEC-PLAN.md §4, *Decided at the review of M7*, its second item).

**Carried into the C step and after.**
- §6.1 *C* as the note has it: the arrays, decodes, codes (one inner width, 6), the
  Neumaier sums held to S by `float.hex` (`ALL`, the pool, `qbar` and the anchor's mean)
  with their 3.11 guards joining the `test` job's 3.11 step, the caches (`t` 974, `k` 8,
  `lag` 852, `x` 95, `(x, m)` 80 × 72), the bounds and the stack.
- The chain-refusal test's string-constant half, once the timings and kinds are codes.
- The zero divisors at E raise S's `ZeroDivisionError`: the C step's explicit refusals or
  a test holding Python's error, as jplib's `ZERO_DIVISORS`.
- `premium_mth_pp_init`'s blank to a value and a flag (R8); `pols_lapse_pool(t_entry())`
  already a float on every point.
- T3's two self-guarding cells (decision 4), and the K14 test of each reader of the
  premium column, the acceleration's among them, for the products after Term.
- The `online` hit in `prem_rate_table.csv` (decision 1).

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *The word `online` in `prem_rate_table.csv` line 8's `provenance`,* "its 갱신형 plan
   option without the 재해사망 benefit, sold online", M0's rewording of §6.1 *Names*' option
   name `online 갱신형_기본형`: the `--extra` search finds the token. Recommend leaving it,
   a channel described, not a product named; or, for a search with no hit, "sold through
   the direct channel", an S input's change for M0's owner, not this step's.
2. *Module References refused not finite on every point,* `renewal_decline_beta` and
   `comm_new_term_rate` among them, where jplib's Term held them infinite-only: recommend
   keeping it, by M7's rule, and carrying it to every krlib product.
3. *One splice pass at the elasticity of 1, with a female 갱신형 variant for the decline
   below its cap,* where §6.1's prototype ran three passes: recommend keeping it; the core's
   reach test holds both sides of the cap, and the K14 test β 0.5.
4. *T3's two self-guarding cells,* `renewal_decline_rate` and `acc_mort_share`, left out of
   its "no rate before issue": recommend keeping the module as it is, S's formulas whole,
   each cell held to 0 outside cover by the guard test; the alternative guards
   `claims(t, "ACC_DEATH")` by `is_active(t)`, a departure from S's formula that moves no
   value, and keeps `acc_mort_share` in the list.
5. *The zero divisors an input brings at E* (`prem_int_rate` 0 on a shortened payer, a
   premium rounding to 0 at a 갱신) raise S's `ZeroDivisionError`: recommend carrying them to
   the C step, as jplib's did, which holds them by a test of Python's error or refuses them.

*Decided,* on the builder's five questions, each as it recommended:
1. `online` in `prem_rate_table.csv` line 8 stays: M0's rewording describes a channel, "sold
   online", not a product.
2. Every module Reference not finite is refused on every point, whatever kind of point reads
   it (JPLIB-SEC-PLAN.md §4, *Decided at the review of M7*), and the rule binds every later
   krlib product (§4, *Settled by Term's E step*).
3. The splice runs one Reference pass, the elasticity at 1, with the female anchor as a ninth
   variant for the side below the cap; the K14 test holds β 0.5.
4. T3 leaves `renewal_decline_rate` and `acc_mort_share` out of "no rate before issue": each
   answers 0 outside cover before any table is read, which the guard test holds, and
   guarding the accidental claims instead would change S's formula.
5. The zero divisors an input brings raise S's `ZeroDivisionError` at E; the C step refuses
   them or holds Python's error, as jplib's `ZERO_DIVISORS` did.

**Review and rework.**
- *The review* (`reviews/M1.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk`, `5d8dfca` (the copy), `2826da5` (the E step) and
  `d3e1451` (the fingerprint), and this record as `e040224` gives it, against the brief, the
  prompt, the plan (§0, §2, §4, §5, §6.1 with its note and *Measurements*, §7), the
  analyst's notes, JPLIB-SEC-PLAN.md §4 whole with its *Record — M1* and *Record — Term's
  pool* reviews, and CLAUDE.md's two rules, and injected 33 faults into copies of its own.
  - It re-ran the gate, with this record's counts; re-implemented S in plain Python and
    held it to modelx's S on the ten points (19,350 values, all equal); re-derived every
    column of the 23 committed rows and every one of the 432 pool lines exactly; restated
    68 rows of its own at months and on six variants the grid lacks, under two passes of
    References of its own (623,115 cell values a pass, the worst 6.8e-16 relative); and
    compared the twins with S at rtol 0 and atol 0 at T1's arguments, 0 apart. No number is
    wrong.
  - Its twelve findings: one defect in what the model refuses (1), six gaps in what the
    tests hold (2 to 7), four in prose (8 to 11) and one in the plan (12, the
    orchestrator's). 26 of its faults were caught; C1 only on the full grid; and six, A1b,
    G1, M1, C5, M2 and C4, passed the default run, the conventions' Term_KR_SEC cases and
    the full grid alike, under findings 2 and 4 to 7.
- *How each was closed*, in three commits built on `425f835`, the branch's tip after M0 item
  0's review rework (M1's commits had landed as cherry-picks, so the worktree, clean, was
  reset to `425f835` rather than fast-forwarded), and landed after `b503fa8` by cherry-pick;
  the hashes are as landed. Two files had moved under them, with Immediate's E step: the
  `sec_kr` job's comment and krlib's `index.md` paragraph on the SEC models, each resolved
  by keeping both sides (Term's time and qualification beside Immediate's sentences).

  | Finding | Commit |
  |---|---|
  | 1, an issue age, a term or a ceiling not whole | `eb76fae` |
  | 2 to 7, the tests | `2f8eb98` |
  | 8 to 11, prose | `f48380b` |

  - *Finding 1* (`eb76fae`). `Term_KR_S` reads `issue_age`, `term_y`, `pay_term_y` and
    `renew_ceiling`, and `expiry_age` on a 세만기 point, with `int()`, which cut 40.5 to 40
    and a ceiling of 79.5 to 79 with every check True. `Data`'s rule 8 now refuses each
    that is not a whole number, by name, before the `2**53` bound, in rule 4's form
    (`v % 1 == 0`), as `duration_mth` is refused (JPLIB-SEC-PLAN.md §4, *Decided at the
    review of M17*). A blank, a text or an infinity is refused there too, as not whole,
    where the finite-number message stood; the seven cases that held that message (a blank,
    an infinite and a text issue age, a blank term, payment period, ceiling and expiry, and
    the order row of rules 8 and 9) hold the new one. T5 gains an issue age of 40.5 on the
    갱신형 anchor in force at 130, a ceiling of 79.5 on its twin and a payment period of 10.5
    on the shortened payer; the term of 20.5 years and the expiry of 80.5, which rule 9's
    menus had refused, are rule 8's now; and a row holding the new refusal before rule 9,
    an issue age of 40.5 with a term of 15 years. `Data`'s module docstring and rule 8, and
    `model-sec.md`'s rules, say so. So §6.1 *C*'s decode of the three columns to ints meets
    no fraction.
  - *Finding 2* (`2f8eb98`). The K14 premium test, the column written 23,000 won off
    today's 21,000, asserts `commissions(t)` at `0.03 x 23,000 x pols_payer(t)` at `t = 0,
    50, 109`, and at `0.03 x 56,000 x pols_payer(t)` at `t = 110` and `229`, the next
    cycle at today's scale, to 1e-15 relative; the shipped `comm_renewal_rate`, 0.03, is
    asserted, and the docstring gives the 8.7% today's scale would pay short. §4's *Settled
    by Term's E step*, each reader of a history column held by a K14 test, is then true of
    the renewal commission.
  - *Finding 3* (`2f8eb98`). `CORE_FUTURES` gains `(15, 1)`, `current_term` with every
    module issued a month on, where `end_mth()`'s clamp of the duration at 0 decides the
    frame; the core-reach test's futures ask for each contract boundary, as its splices do.
    The core holds 27 splices and 7 futures.
  - *Finding 4* (`2f8eb98`). T5 gains the shortened payer restated at exactly
    `12 pay_term_y`, 120, with the waiver on and a share of 0.001, refused by rule 17; the
    edges test reads it at 119 with the same share, payable at `t = 0` and not at `t = 1`,
    the share 0.001 and then 0, its checks True.
  - *Finding 5* (`2f8eb98`). Variant 20, S point 6 issued at 45 on a 30-year term paid over
    20: an unpublished 만기환급형 cell, priced off the form's anchor row, and its premiums
    paid capped at 240 months of the 360. It runs on the full grid at 1, 12, 239, 240, 241,
    348 and 359 and issued a month on, and in the core at 239, its last paying month. A
    T2 row carries its premium in the column, so the cell is met where a point in force
    still reads today's scale, `prem_rate_mth` and `comm_init_pp`, and the cap from
    `t = 1` to the maturity at `t = 120`. The core-reach test asks, of the table, "a
    만기환급형 cell off the published grid", the published keys read from
    `prem_rate_table.csv`, and, in the model's values (`IN_FRAME`), the premiums paid below
    their cap and capped at 납입완료.
  - *Finding 6* (`2f8eb98`). `test_a_premium_at_a_half_of_10_won_is_rounded_up`: twin 2,
    S point 2, at 50,000,000 won, `8,010 x 0.5 = 4,005.0`, `raw / 10 = 400.5` exactly; the
    premium is 4,010 won in every month and in `premium_mth_pp_k(1)`, the commission at
    issue `0.6 x 12 x 4,010`, and `Term_KR_S` on the same point gives 4,010; that half to
    even gives 4,000 there is asserted too, so that the input stays at a half (JPLIB-SEC-
    PLAN.md §4, *Decided at the review of M18*). A test of its own rather than a variant:
    a variant's restated rows carry the premium in the column and would meet the rounding
    only through `comm_init_pp`, at an S sweep's cost, where this names the figure.
  - *Finding 7* (`2f8eb98`). The `current_term` test's rows are `CURRENT_TERM_ROWS` now,
    and gain the 갱신형 anchor issued at 45 (variant 13's columns), run by S to its ceiling
    of 80 and restated at 361, in its five-year final cycle: `end_mth()` 420,
    `proj_len()` 59, `proj_years()` and `pay_term()` 35, attained age 79 in the last month,
    which declines no one and matures; it continues S's ceiling run in every cell but
    `contract_boundary` and the splice's exemptions. The core-reach test asks the rows for
    each side of the frame's `min`, `k0 n` short of the ceiling and capped at it, which no
    T2 or T3 case can hold: no S row is in force under `current_term` past its first cycle.
  - *Finding 8* (`f48380b`). The `Projection` docstring's *Counts* rubric and `is_active`'s
    say that from `t = proj_len()` every flow but the pool's expiries, and every count but
    the pool, is zero: the pool still holds the lapses inside the 부활 window, and
    `pols_lapse_expire` lets them go then and after, as S's do.
  - *Finding 9* (`f48380b`). `model-sec.md`'s *Two clocks* and krlib's `index.md` say the
    twins agree at every argument `Term_KR_S` evaluates, as the `Projection` docstring did,
    and the page names `cum_prem_pp` on a 갱신형 point, from the first 갱신, as the cell
    that departs beyond them, where no formula reads it; the cell's docstring says so, and
    its first line defines it on a 만기환급형 point.
  - *Finding 10* (`f48380b`). The `sec_kr` job's comment: "about two and a half minutes"
    over the core.
  - *Finding 11* (`f48380b`). *Departures*: the two defects kept are the acceleration's,
    its twelve months deducted near 납입완료 or expiry and the 갱신 it ignores inside the
    prognosis; the 부활 arrears and the suicide and contestability clocks are a scope S
    states, in a sentence of their own (§6.1, *E — the opening state*).
  - *Finding 12*, the plan's, was closed by the orchestrator in `5613b1f`: §6.1's *Never
    reached* no longer names `lapse_rate`'s `n_p <= 1`, and says which accepted point
    reaches it. The branch is held by no case yet; the C step carries it (below).
  - `model-sec.md`'s *Tests* and the module's docstring name the new cases
    (`2f8eb98`), and the module's case count reads about 300: 264 splices and 34 futures,
    120 malformed rows, 17 of them the rules' order.
- *The rework's faults*, 13, each injected into a copy of its own of the final tree
  (`m1/rework/faults.py`, hard links but for the file it edits, which is written afresh),
  never into the worktree, and run against the tests meant to catch it. All 13 were
  caught:
  - *The review's seven, re-run as it wrote them*:
    - A1b, the renewal commission from today's scale in S's operand order: the K14 premium
      test at `t = 0`, 359.87 won against 394.15;
    - G1, rule 17's 납입완료 at `>`: T5's share at exactly `12 pay_term_y`, not raised;
    - M1, the 만기환급형's extension off the pure anchor: T2 `point20-d239`, first at
      `prem_rate_mth(0)`, 24,236 won against S's 264,266 per 100,000,000;
    - C5, the premiums paid without their cap: T2 `point20-d239`, `claims_maturity` at
      `t = 120` 25,914,948 won against S's 17,276,632, 360 months returned for 240;
    - M2, `round(raw / 10)`: the half's test, 4,000 against 4,010;
    - C4, the `current_term` frame without `min`: the `current_term` test's row at 361,
      `(480, 119, 40, 40)` against `(420, 59, 35, 35)`;
    - C1, `end_mth()`'s `k0` without the clamp, on the default run: T3 `point15-k1`, the
      frame one month of zeros, 30 passed and 258 skipped before it under `-x`.
  - *The rework's own six*:
    - rule 8's whole check written as the old finite one: T5's issue age of 40.5, not
      raised; the expiry's alike: T5's expiry of 80.5, refused by the menu, rule 9, not by
      rule 8;
    - rule 17's 납입완료 a month early, `12 pay_term_y - 1`: the edges test, refused at 119;
    - the core without `("derived", 20, 239)`: the core-reach test, "a 만기환급형 cell off the
      published grid"; without `(15, 1)`: "the current_term boundary" among the futures;
      `CURRENT_TERM_ROWS` without the row at 361: "a current_term frame capped at the
      ceiling".
- *The gate on `f48380b`*, on the shared 4-CPU Linux machine, Python 3.13, each run alone
  of this agent's, other agents' processes beside them (`scratchpad/bin/timed.py`):
  - the module by default, `-m "not cython"`: 428 passed and 329 skipped in 138.3 s, peak
    911 MiB, load 2.32 to 3.87 (M1's 420 and 323; the eight more are T5's five, T2's
    `point20-d239`, T3's `point15-k1` and the half's test);
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 757 passed, 219 warnings,
    in 305.1 s, peak 1,121 MiB, load 3.80 to 4.07 (M1's 743; variant 20's seven rows and
    its future, T5's five and the half's test);
  - krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), 13 GB
    available at the start: 2,068 passed and 20 skipped in 725.7 s, peak 7,111 MiB, load
    2.84 to 4.61, M1's counts, the conventions' Term_KR_SEC cases and the `sec_kr` job's
    wiring test among them;
  - `gen_sec_points.py --check Term_KR_SEC`: "the generated files are current", 2.2 s;
    `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint", 4.6 s; no
    number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 8 set
    aside;
  - `doccheck.py`: 589 pages, 0 warnings or errors, in 217.1 s, peak 1,765 MiB;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files; `md_lint.py
    lifelib/libraries/krlib`: 0;
  - the names search: no CSV changed (`425f835..f48380b`), so CLAUDE.md's search was not
    re-run; the 78 terms of `sources.md` searched in every line the three commits add:
    none.
- *Landed* (`eb76fae`, `2f8eb98`, `f48380b`), the coordinator's checks on the branch's tip:
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`, current and reproduced
  for `Term_KR_SEC` and `Immediate_KR_SEC`; `check_sec_harness.py`, exit 0; the module by
  default, 428 passed and 329 skipped in 152.6 s, peak 910 MiB, load 3.47 at the start.
- *The record's figures, as the rework moved them:* 120 malformed rows, 17 of them the
  rules' order (115 and 16); the default run 428 passed and 329 skipped (420 and 323), the
  full grid 757 (743); the core 27 splices and 7 futures (26 and 6); ten variants (nine).
  Rule 8's refusal is "must be a whole number", so §6.1 *C*'s decode meets no fraction.
- *Carried to the C step*, with the record's list: a case that reaches `lapse_rate`'s
  `n_p <= 1` (finding 12), a one-year 세만기 term (expiry 60 from issue age 59, 전기납) as a
  T2 variant or in C4, so that the branch is held in both models.

#### Record — M2, the C step done 2026-12-21, its C6 to come

To be built in two commits in a worktree of its own, after the Phase 1 fingerprint, which
M1 froze (`d3e1451`), as KR2 and §7 ask: the C step, `df94277`, on `86ca469`, the branch's
tip, landed by fast-forward, the hash as built; and its docs with C6, not yet made, since the machine's
1-minute load stayed above 2 from 18:20 to 21:00 but for one dip, in which a run started at
1.83 and climbed to 3.70 (*Measured*, *Remains*). The work was rebased onto `2272cd0` when
it resumed, both sides of `kr_registry.py`'s comment kept. Its C step, made there as
`acc92d8`, was rebased onto `d3415e7` (`689e124`), the plan's §4 alone, which no test reads;
onto `e65d9fc` (`25f6932`), Immediate's review rework, without a conflict; onto `0418ed4`
(`3e9c2df`), WholeLife's E step and T1's release of each S twin, keeping both sides of
`kr_registry.py`'s comment (the SEC models in order) and of `test_model_conventions_kr.py`'s
floors (WholeLife's floor where `sum()` compensates, with its `SUM_COMPENSATES`, which
Term's floors now share, and Term's where it adds left to right), the workflow,
`kr_sec_support.py` and `index.md` merging alone; and onto `86ca469` (`9332720`), VA's E
step, keeping both sides of `kr_registry.py`'s comment, the rest merging alone. `df94277` is
`9332720` with the page's paragraph on the sample corrected (the count at `AFT_DECR`, which
the maturity reads, and `accel_cap_binds()`, which no formula reads). After each rebase the
checks the incoming change could reach were run again (*Gate*). One agent built it, paused
at the user's request and resumed, injecting 29 faults, all caught (*Faults*).

| Step | Commits |
|---|---|
| The C step | `df94277` |
| Its docs, with C6 | not yet made (*Remains*) |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
jplib's did: `test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a page
at stage EC to `python build_sec_cy.py term_life`, so a C commit without the page fails it
(the first run of the conventions here, before the page was written, failed there and
nowhere else). The second commit is to add C6 and `index.md`'s compiled-speed paragraph and
row (*Remains*). The C step's commit is green.

**What exists now.**
- *`Term_KR_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 107 cells, keyed by `idx`: stage E's 100, and `point_id`, the decoded
    `sex_code`, `is_gaengsin`, `form_code`, `is_rop` and `is_current_term`, and
    `mort_table_mean_anchor`, the anchor's mean mortality, a cell of its own
    (*Departures*). Its References: `idx` where `point_id` was, and the eleven codes.
  - 98 compile to C: 18 `bint`, 20 `long long`, 60 `double`. The nine that stay Python
    are `model_point` and the two reports, `object`, and the six label accessors, `sex`,
    `renewal_type`, `rate_class`, `maturity_form`, `premium_mode` and
    `contract_boundary`, each `str`. The seven checks compile, `bint`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `BEF_DECLINE` 3 and `AFT_DECR`
    4; kinds `DEATH` 0, `ACC_DEATH` 1, `ACCEL` 2, `MATURITY` 3, `LAPSE` 4 and `ALL` 5, the
    total, which S spelt `claims(t)`. One inner width, 6, for both 2-D caches of `t`.
  - `reinstate_window` and `accel_prognosis_months` are float References since E, 36.0
    and 12.0, `double` compiled; the three age bounds and `Data`'s horizon are ints, the
    two sums assured floats.
  - `Data` has 51 cells: nine that stay Python, `input_dir`, the six readers
    (`model_point_table`, `lapse_pool`, `mort_table`, `rate_class_table`,
    `prem_rate_table`, `lapse_table`) and the two checks a reader's array is built from
    (`rate_class_ratios`, `prem_anchor_table`); and 42 int64 or float64 vectors, arrays,
    extents and counts, which its docstring tables:
    - each model point attribute a projection cell reads, 21 vectors by point: the sex,
      form, renewal structure and contract boundary decoded (`sex_code`, `form_code`,
      `is_gaengsin`, `is_current_term`), the class with the sex into its two relativities,
      the 세만기 expiry into `policy_term`, the four module flags, and the premium of the
      term under way, 0.0 where blank, beside `has_premium_mth_pp_init`, 0/1 (R8);
    - the mortality table's two arrays `[sex, age]`, 2 × 102, held from the table's first
      age, 19, with its first and last ages; the pool `[idx, lag]`, 23 × 37 as committed,
      padded with NaN at lag 0 and past each point's last, beside each point's count of
      lags and its last and the pool's widest; the lapse curve's four floats as at E;
    - the premium table's 20 published cells row by row, form, sex, issue age, term and
      rate, with their count, which `prem_rate_mth_k` scans, and each form's and sex's
      anchor `[form, sex]`, its rate, issue age and term.
  - A compiled `Projection` ItemSpace is 737,872 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the two reports and the seven checks on every committed
    point, then `model_point`, the six labels, `point_id`, `accel_cap_binds`, and in
    every month and the month after the frame `prem_rate_mth(t)` and the count at
    `AFT_DECR`, and sets a recursion limit of 7,000, four times the export's measured
    1,747, rounded up to the thousand;
  - `spec_sec.py`: `t` 974, `(t, timing)` and `(t, kind)` 974 × 6, `k` 8, `lag` 852, `x`
    95 and `(x, m)` 80 × 72, §6.1's sizes each, derived in its comment from
    `issue_age_min`, `issue_age_max`, `renew_ceiling_max`, the 세만기 and 년만기 menus, the
    10-year cycle and `future_horizon_mth`, every cell of each parameter named, and held
    there by a test;
  - `run_sec.py`'s docstring saying the model compiles from its C step;
  - in `model-sec.md`, *The compiled model*, in six subsections, *Speed* to come, and
    the page's status, *Run it* (`--cython`, `Projection[14]`), the block's example by
    position, the departures' count and the tests brought to stage EC.
- *Tests.* Term's module gains a representation section, 15 tests and 23 cases, before the
  fingerprint, and a compiled section after it, 10 tests marked `cython` and one that
  needs none, the label test on an extract; and in `TestTheSplice` C4 on the splice grid,
  marked `cython`, and the also's codes test, which needs no compiler. With C3, C4 and the
  release of `test_compiled_conventions_kr.py`, the `term_life` shard runs 14. The module
  collects 797.
  - The representation section: the sums' guard and its test; `claims(t, ALL)` against
    its row's kinds by `float.hex` in every month and the month after of every committed
    point and every twin, the lapse kind 0.0 throughout and three and four kinds paid
    together asserted, then against S's `claims(t)` on the twins; the pool, `qbar` (2 ×
    3,896 keys) and the anchor's mean against S's by `float.hex`, after 1e-12; every
    decode on every value; the NaN padding and each reader at both ends on an extract
    labelled otherwise, a young pool of 20 lags (lag 21 inside the width) and the anchor's
    ages either side of a cut table among them; the mortality arrays from the table's
    first age on a table moved by `2**40`; the vectors' dtypes; the docstring tables'
    shapes, sources and the *Codes* table's values; every parameterless cell a Python
    number; the spec's sizes and the cells each sizes, and the sample's limit, against
    their comments; the runner's rebuild; what the vectors cannot hold and a code no cell
    takes; two zero divisors and four overflows against S's own error, and an infinite
    base, on the full grid.
  - The compiled section: C4 at the contract's extremes, the reach asserted in modelx
    first (`t` 973, `k` 7, `lag` 851 at a window of 852, `x` 94, `(x, m)` 79 and 71),
    where the three caps bind, counting no policy, on float keys and at a premium anchor
    past the contract's caches, (19, 72), each passing `_term_c4_also`; the compiled
    mortality array; the refusals message for message (every in-force refusal, the
    compiled-only `IndexError`s, the codes inside the caches, the `idx` edges, the
    unheld int References), the label of every refusal naming a point on an extract; the
    deepest cold call of each chain head on a 1 MiB thread and on the main thread; a
    Reference set late; the runner compiled, and its refusal of a directory with no
    build. And C4 on the splice grid in chunks of 20, the full grid's 323 rows under
    `KRLIB_SEC_FULL=1`.
  - The module's other changes: the NaN premium's two assertions read 0.0 beside the flag;
    the premiums-paid test reads `claims(t, MATURITY)`; the chain-refusal test refuses
    every other string constant, the half M1 carried (uklib's form whole); the docstrings
    at stage EC; and the one-year 세만기 variant (*Departures*).
- *Shared files, added to in place:*
  - `kr_sec_support.py`'s product specs: `_TERM_CODED`'s claims gain `ALL`, the spec gains
    `twin_arg_map`, `_term_claims_total`, S's `claims(t, None)` to `ALL`, and its comment
    the stage-EC paragraph;
  - `kr_registry.py`: Term at `EC`, `param` `idx`, its six labels under `"reporting"`; the
    comment's history kept from both sides at the rebase;
  - `test_model_conventions_kr.py`: on Python 3.11 alone T1's floor of 1e-9 on Term's two
    residuals that round about zero (*Departures*), under `SUM_COMPENSATES`, Term's own
    until the rebase onto `0418ed4` and WholeLife's E step's since, one definition for
    both; the comment corrected; and a test that holds Term's floors to where `sum` adds
    left to right;
  - `test_compiled_conventions_kr.py`: `HELD_BEFORE_THE_GUARD` pins Term's three guarded
    tests, 1, 3 and 3;
  - `test_sec_support_kr.py`'s docstring, stale since this step;
  - the workflow: `cython_kr`'s matrix `[toolchain, term_life]`, and the `test` job's 3.11
    step, renamed for the three libraries, runs Term's three guarded tests by node id;
  - krlib's `index.md`: the `sample_sec.py`, `spec_sec.py` row, and "as history, and it
    compiles"; and, in the second commit, *Compiled speed*, to come;
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model as M1's review left it (`dbe4a99`'s, copied before
  any change) and this one were swept by C4's expectation, the full sweep and the also, on
  the committed points and on the full splice grid, 323 rows with the one-year variant, and
  every value compared bit for bit (`scratchpad/m2/sweep.py`, `compare.py`): 299,128 values
  on the committed points and 3,695,767 on the grid, 3,994,895 in all. All are identical but
  `premium_mth_pp_init()` on the 78 rows whose column is blank, 12 and 66, NaN at E and 0.0
  here beside the flag (R8). The only keys either side lacks are E's `mort_rate_at_age` at
  ages 40 to 59 (102 and 1,691) and `mort_table_mean(40, 20)` (8 and 144), the anchor's, now
  read by `mort_table_mean_anchor`, which equals E's `mort_table_mean(40, 20)` bit for bit
  on each of those points; and the seven new cells. `Data`'s pool count and last are E's
  Series by label and vectors by position here, equal point by point. The fingerprint is
  reproduced; T1, T2 and T3 hold as at E.
- *The mortality arrays are held from the table's first age,* 19, not padded from age 0
  as §6.1's C list says: JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*, which §4
  here carries, and which jplib's Close settled after §6.1 was written. A table moved
  whole to far ages is no wider; the test moves it by `2**40`.
- *The anchor's mean is a cell of its own,* `mort_table_mean_anchor()`, as jplib's: the
  premium table's anchor, an input, need not lie inside the `(x, m)` cache; the compiled
  test holds an anchor of 72 years from 19, one past its width.
- *The premium cells are vectors scanned,* `prem_rate_mth_k` matching form, sex, start
  age and term, and otherwise extending from the form's and sex's anchor.
- *Two more powers take M22's form* than §6.1's C list names (`inflation_factor` and the
  decline's `jump ** beta`): `pay_factor`'s `v ** m` and `v ** m_p`, which a
  `prem_int_rate` just above −1 overflows on the shortened 세만기 payer (−0.999999999,
  `1e9` to the 35th), and `accel_payout_pp`'s `v ** yrs` and `v ** (yrs / 2)`, which an
  `accel_disc_rate` of −0.5 overflows over a prognosis of 12,288 months (2 to the
  1,024th). The frame accepts both, a rate above −1 and a whole prognosis; four
  `OVERFLOWS` cases hold all four cells against S's `OverflowError`.
- *Zero divisors are checked first,* raising `ZeroDivisionError("float division by
  zero")`, Python's words, where a compiled division by a C double says "float
  division": the decline's premium of the cycle under way (a premium table's rate of 0),
  `pay_factor`'s `1 − v^m_p` (a `prem_int_rate` of 0 on a shortened payer), and
  `mort_table_mean` at a term of no years, which no projection reaches and the compiled
  refusal test holds inside the cache, `(30, 0)`. `Data` refuses a table rate of 0 and a
  first-year lapse rate of 0, and the frame a `prem_int_rate` or an `accel_disc_rate` at
  −1, the other divisors §6.1 lists (M1's *Decided* 5).
- *`premium_mode()` validates its column,* `monthly` or a refusal, so that it returns text
  or raises and compiles to `str` (R17), where at E it returned the column as read.
- *`check_net_cf_resid` is written on cells,* subtracting the five kinds in S's order,
  not `ALL`, as §6.1 says (R17).
- *The claims total is a Neumaier loop over the five kinds,* as §6.1 decided, where
  jplib's three-kind total was left to right; the lapse kind is 0.0 in every month. Of the
  committed points' and the twins' months, the representation test counts three kinds
  paid together in some and four in others.
- *Four sums are Neumaier loops,* `claims(t, ALL)`, `pols_lapse_pool`'s frame vintages,
  `mort_table_mean` and `mort_table_mean_anchor`. The pool adds the opening lags plainly
  and the frame's vintages compensated, `held + total`; on a twin `held` is 0.0.
  `cum_prem_pp`, which §6.1's *Python left* lists with a generator, has been a product
  since the E step (§6.1, *Decided* 2), and sums nothing.
  - On Python 3.11, S's `sum` adds left to right, and T1 parts at atol 0 on two residuals
    that round about zero: `check_lapse_pool_resid` in 1,476 months of all ten twins, by
    at most 5.51e-17, and `check_pols_roll_fwd_resid` in 211 of twin 8's, the 부활 point,
    by at most 4.34e-19. Nothing else parts at 1e-9, a premium's whole won among them; at
    rtol 0, the pool itself (1,741 values, at most 4.16e-17), the reinstatements on twin 8
    (211), `mort_table_mean` (3) and `prem_rate_mth` (780 on twins 7, 8 and 10, at most
    2.91e-11 won) part in their last bits too, each within T1's 1e-9 relative. So
    `TWIN_FLOORS["Term_KR_SEC"]` floors the two at 1e-9 under `if not SUM_COMPENSATES`,
    as jplib's Term does, and `test_term_s_floors_hold_exactly_where_sum_adds_left_to_right`
    holds the scope. At E both models summed with `sum`, so this is the C step's.
  - Three tests are guarded, and run on 3.11 by node id: the guard's own, 1 assertion
    before the guard; the all-total, 3; the sums, 3.
- *The one-year 세만기 term,* the case M1's review added (finding 12), is a T2 variant,
  21: S point 7 issued at 59 to the expiry of 60, 전기납, spliced at months 1, 6 and 11,
  month 6 in the core. Its payment period of one year takes `lapse_rate`'s `n_p <= 1`
  branch, the rate at 납입완료, in both models, and the splice compares them there; C4
  compares the compiled model on its rows of the grid, core and full.
- *The extremes take three rows and a window:* S point 7 from 19 to 90, `t` to 973; S
  point 3 from 19, renewing to 80, `k` 7 and `(x, m)` (79, 1); S point 8 from 65, `x` 94;
  and `reinstate_window` at 852.0, S's at 852, `lag` 851. The test asserts the reach in
  modelx before the comparison, every last index of every cache.
- *The sizes are §6.1's,* each the derivation's: unlike jplib's, whose §6.1 sizes were one
  past the need, krlib's note derived them from the same References.
- *Locals read from a vector are not passed through `int()`,* and no tuple is unpacked:
  the first build's C3 found `pay_term`'s `v` kept as a Python object, and C5
  `pay_factor`'s `m, m_p = ...`; both read and assigned singly.
- *`Data` decodes the form into `form_code`,* pure 0 and rop 1, the premium scale's row,
  and `is_rop()` reads it as a flag.
- *The sample's limit is 7,000,* four times the export's 1,747, the roll-forward residual
  called cold in the last month of the 세만기 point from 19 to 90; `net_cf` needs 1,740 and
  the 갱신형 point's 1,508 and 1,500.

**Measured.** On the shared 4-CPU Linux machine (Intel Xeon, 2.10 GHz), Python 3.13.18,
gcc 13.3.0, modelx 0.33.0, modelx-cython 0.1.0, the 1-minute load 4 to 6.5 throughout,
other agents' builds and suites beside it; each figure `scratchpad/bin/timed.py`'s:
- A build takes 80 s (before the pause, its load not recorded) and 147 s at a load of 4 to
  5.5, its peak 718 MiB.
- *Stack.* A cold `net_cf`, and the count's own head, in the last month of the 세만기 point
  from 19 to 90, now or 120 months on, every module and switch on, ran on 240 KiB and not
  on 232; on the 갱신형 point from 19, on 208 and not 200; the waived share on the 세만기
  point on 168 and not 160, and on the 갱신형 point on 64, where it resets each cycle
  (`scratchpad/m2/stack_bracket.py`, 8 KiB steps). The test's bracket: 256 KiB ran and
  192 not. Compiled, the call needs a recursion limit of 26; the export needs 1,740 on the
  세만기 point and 1,500 on the 갱신형 one, the roll-forward residual 1,747 and 1,508, and
  the sample's reports 128.
- *No number moved*: each sweep 12 to 16 s on the committed points and 132 to 138 s on the
  grid, its peak 163 MiB.
- *Times and peaks*:
  - the `term_life` shard, 14 tests, by default 7 min 14 s (434.7 s), its peak 1,192 MiB,
    at a load of 4.5 to 5.7: C3's call, the build inside it, 138.6 s, the refusals 96.0 s,
    the extremes 50.2 s, the splice grid's C4 33.8 s; under `KRLIB_SEC_FULL=1` 7 min 53 s
    (473.1 s), its peak 1,209 MiB, C3's call 148.3 s and the splice grid's C4 131.7 s;
  - the `toolchain` shard, 1 test, 75.4 s by default and 72.5 s on the full grid, its
    peak 382 and 372 MiB;
  - the module without the compile tests, by default, 453 passed and 333 skipped, in
    3 min 34 s (214.9 s), its peak 1,173 MiB, beside other agents' suites at a load of 4
    to 4.7 and nothing of this agent's: within KR6's five minutes, the representation
    tests about 40 s of it (the all-total 15.0 s, the sums 12.3 s, the decodes 10.5 s);
  - on the full grid, under `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, 786 passed, in
    8 min 57 s (538.5 s), its peak 1,151 MiB;
  - krlib's suite without the SEC modules, under `-m "not cython"` as the `test` job runs
    it without modelx-cython, in two runs, since the machine had 10 GB free and other
    agents' suites beside it: the 16 other modules, 1,752 passed and 4 deselected, in
    8 min 3 s (483.0 s), its peak 3,578 MiB; `test_model_conventions_kr.py`, 403 passed and
    14 skipped, in 9 min 1 s (540.8 s), its peak 6,784 MiB;
  - `doccheck.py`, 597 pages and 0 warnings or errors, in 7 min 56 s (476.2 s), its peak
    1,777 MiB, at a load of 5.4 to 7.1.
- *Memory beside other agents.* At 16:39 the kernel killed at least one process while a run
  of this step's, the conventions' Term cases selected too widely, compiled the model beside
  other agents' suites; which process it was is not known here. The suite's conventions
  module, run at 17:37 with 10 GB free but before the orchestrator's rule to wait for no
  other agent's conventions run, peaked at 6.8 GB while the machine's free memory fell to
  3.7 GB. The rule was kept from its message on; the one run started under it, at 19:35, was
  itself the process the kernel killed (*Gate*).
- *Python 3.11* (`scratchpad/m2/venv311`, 3.11.18, modelx 0.33.0, pandas 3.1.2, numpy
  2.4.6): on 3.13 the twins are S's at rtol 0 and atol 0 in every cell compared
  (`scratchpad/m2/t311/t1_bits.py`, 16.9 s); on 3.11 `test_model_conventions_kr.py`'s Term
  cases, 38 passed and 1 skipped (the
  notes-orientation companion, as on 3.13), in 22.1 s, T1 with the floors; before them, T1
  failed on the two residuals above (`scratchpad/m2/t311/t1_parts.py` lists every value
  that parts at atol 0). The three guarded tests: the guard's passes, the other two skip at
  the guard naming 3.11, in 48.6 s.
- *C6*, not yet measured: `scratchpad/m2/bench_driver.sh` waits for a 1-minute load below
  2 with no other bench running, then runs `python tools/bench_sec_cy.py krlib/term_life
  --build scratchpad/m2/bench_build --json ...` until three runs have every engine's run
  start below 2. From 18:20 to the hand-back the load stayed at 3 to 6.5, six other agents'
  suites running, but for one dip near 19:15. Set aside: a run on `25f6932`'s build
  started at 1.83 and climbed to 3.70 as its engines' runs started (compiled 0.458 ms a
  point on `net_cf`, the export 5.58, modelx 122; 12.2 and 267 times; the ItemSpace's
  struct 737,872 bytes; `net_cf` 4,275,938.131 a copy on every engine, loop and run); a
  second, started at 1.97, was stopped for the rebase onto `0418ed4`.

**Gate.** Every item of the brief's, on the C step's tree before its last three rebases
(`689e124`'s, on `d3415e7`). After the rebase onto `e65d9fc`, again: the two `--check`s, the
harness check, `md_lint.py`, the scaffolding's dry run, both conventions modules under `-m
"not cython"`, 429 passed and 14 skipped in 6 min 19 s (379.1 s), their peak 6,590 MiB, and
Term's conventions on Python 3.11, 38 passed and 1 skipped. After the rebase onto `0418ed4`,
again: the two `--check`s, the harness check (krlib's copy, 149 compared, 77 and 30 set
aside), `md_lint.py`, the scaffolding's dry run; Term's conventions on 3.11, 38 passed and 1
skipped; the module by default, 453 passed and 333 skipped in 4 min 0 s (240.4 s), its peak
1,173 MiB; and the two conventions modules' Term cases and every case tied to no model, 87
passed and 2 skipped in 29 s, its peak 588 MiB. Their every case, started at 9 GB free and
no other agent's conventions run, as the orchestrator asked, was killed by the kernel after
83 s at a peak of 4.5 GB, the machine's free memory falling to 1.6 GB beside four other
agents' suites; the other models' cases are theirs, and this step changes nothing they read
but `TWIN_FLOORS`' Term entry and the comments. After the rebase onto `86ca469`, again: the
two `--check`s, the harness check (149 compared, 77 and 38 set aside), `md_lint.py`, the
scaffolding's dry run; Term's and the model-free conventions cases, 87 passed and 2 skipped
in 55 s, 599 MiB; Term's conventions on 3.11, 38 passed and 1 skipped; the module by
default, 453 passed and 333 skipped in 6 min 46 s (406.3 s) at a load of 5.3 to 6.1, its
peak 1,172 MiB; and, on `df94277`, the page tests, 4 passed and 1 skipped, and
`doccheck.py`, 605 pages and 0 warnings or errors, in 5 min 17 s (317.2 s), its peak 1,762
MiB:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=term_life python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 14 passed, and with `KRLIB_SEC_FULL=1`, 14 passed; the
  same with `KRLIB_CYTHON_SHARD=toolchain`: 1 passed, twice.
- The module by default and on the full grid, `-m "not cython"`, and krlib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check Term_KR_SEC`: "the generated files are current" (5.1 s);
  `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint" (14.4 s).
- `check_sec_harness.py`: exit 0; krlib's copy agrees with uslib's outside the product
  specs, 149 statements compared, 77 and 23 set aside; uklib's and jplib's too.
- `doccheck.py` 0, 597 pages; `gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0 files
  after the two pages it regenerated; `md_lint.py` over krlib 0.
- No CSV changed, so no names search on the inputs was due. The terms the names search
  draws from term life's `sources.md`, 78, searched case-insensitively and NFKC-normalised
  in every line this step adds, find none. The test module writes CSVs only into
  temporary directories, and its new policy id, `KR-TL-9021`, names no one.

**Faults.** Each fault was injected into a scratch copy of krlib, its tools and the
workflow (`scratchpad/m2/faults.py`), one at a time, never into the worktree, and each run
was held to the test meant to catch it. 29 were injected, four of them on a build of their
own; all 29 were caught.
- *A total's compensation dropped,* each of the four Neumaier loops added plainly: the
  pool's frame vintages (the sums test, 3,805 sums apart), `qbar`'s rates (2,918 apart),
  the anchor's mean (14 apart, every anchor read), and the claims' total (the all-total
  test, against its row's own kinds, on variant 11's months).
- *A total's order:* `check_net_cf_resid` subtracting `claims(t, ALL)` for the five kinds.
  T1 at atol 0, 150 values apart, the first `check_net_cf_resid(2)` on twin 7, the
  acceleration's point (`test_model_conventions_kr.py`).
- *A reader unchecked on one side:* `mort_rate_at_age` without its lower bound, which
  numpy reads at index −1, the table's last age. The padding test, its refusal at age 18
  not raised. *A reader one past its end:* `lapse_pool_init` admitting the point's last
  lag plus one. The padding test, an `IndexError` at the full width where its refusal was
  due.
- *A cache one too small:* `lag` 851 in the spec. The spec's derivation test. And, on a
  build, `x` 94 with its derivation left alone: C4 at the contract's extremes, 50
  mismatches, the first `mort_rate_at_age(94)` on the 30-year point from 65, where modelx
  returned 0.13343244 and the compiled model raised `IndexError`.
- *The sample's limit off its comment,* 6,000. The sample's test.
- *A vector of another dtype,* the waiver's flags float64, and *a dtype misstated in
  `Data`'s docstring,* `lapse_pool_max` an int64. The dtype test, each; the second was
  first run against the docstring-table test, which leaves the dtype column to the dtype
  test, and passed there.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test.
- *A code the also leaves out:* `ALL` dropped from `_TERM_CODED`. The codes test, on every
  row (79).
- *A timing no cell takes, accepted,* `pols_if_at` returning 0.0 for it. The refusal test
  of what the C step cannot take.
- *The guard inverted,* `SUM_COMPENSATES` negated. The guard's own test. *The 3.11 floors
  where `sum` compensates,* their condition inverted. The floors' scope test.
- *A guarded test's node id dropped from the 3.11 step,* and *an assertion moved past the
  guard.* The conventions' 3.11 test, each.
- *Term's shard missing from `cython_kr`.* The conventions' shard test.
- *The also dropped from a C4 call,* the caps' comparison. The conventions' static test.
- *The runner blind to a newer tool.* The rebuild test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`.
- *The one-year payment branch dropped* from `lapse_rate`. T2's core, on variant 21 at
  month 6: `ZeroDivisionError` in SEC where S takes the rate at 납입완료.
- *An int bound set to a fraction,* `issue_age_min` 19.5. The spec's derivation test.
- *A Python builtin in a cell,* `round` in `premium_mth_pp_k`. C5's static test.
- *A Python object in a cell's C locals,* `pay_term`'s `v = int(...)`. C3, on a build:
  "keeps Python objects in its C locals: v".
- *A zero divisor unchecked,* the decline's. The compiled refusal test, on a build:
  compiled "float division", modelx "float division by zero"; modelx alone, which raises
  Python's words either way, could not see it.
- *A power without M22's form,* `pay_factor`'s `v ** m`. The compiled refusal test, on a
  build: compiled `pay_factor(1)` returned `inf` where modelx raised `OverflowError`; the
  modelx overflow test, Python's power raising either way, could not see it.

**Carried into later products.** Every later krlib C step does as Term did, and reads what
Term found that the plan does not say.
- *Do as Term did, product by product* (each §6 note's C list, with Term's precisions, and
  jplib's *Record — M2* and its *Carried* list, which §4 here carries):
  - `idx` and `point_id()`; every model point attribute a `Data` vector of int64 or
    float64, read by element; a local read from a vector never passed through `int()`, and
    no tuple unpacked in a cell (C3 and C5 each found one on Term's first build); each
    text decoded in `Data`; each column that may be blank a value and a 0/1 flag (R8); codes
    dense from 0 as int References, one inner width for the 2-D caches of one outer size;
    a total as a code of its own, through `twin_arg_map`; the labels under
    `"reporting"`, each validating its column so that it compiles to `str`.
  - Every `sum` over a generator a Neumaier loop, Term's form, held to S by `float.hex` on
    the twins and the variants after what rests on no sum, behind
    `_hold_the_sums_bits()`; every guarded test joins the 3.11 step by node id, its count
    pinned in `HELD_BEFORE_THE_GUARD` under the product's folder name.
  - Every divisor an accepted input can bring to 0 checked, raising Python's words; every
    power an accepted input can overflow in M22's form; each reached by a test against S
    in modelx and by a case of the compiled refusal test.
  - `spec_sec.py`'s sizes derived in its comment from the References, the menus and the
    horizon, every cell of each parameter named, and held by a test that reads the
    References from the model's source; the extremes test reaching every cache's last
    index, its reach asserted in modelx before C4.
  - `sample_sec.py` calling every cell no report reaches, its limit four times the
    export's measured need, rounded up to the thousand, the need measured cold at the
    longest cover.
  - The compiled refusal test over every refusal list of the module, the compiled-only
    `IndexError` past every cache, a code inside a widened cache that its cell refuses,
    the `idx` edges and the int References set unheld; the stack test running each chain
    head cold on a row of its own, each structure at its longest cover, now and 120
    months on.
  - Every `compiled_mismatches` call passing the spec's own also; the shard into
    `cython_kr`; *The compiled model* in jplib's seven subsections; C6 by `python
    tools/bench_sec_cy.py krlib/<product>` three times on one build; the scaffolding
    regenerated, since `Data.rst` and `Projection.rst` change with the cells; and, from
    the second product on, its row in `index.md`'s *Compiled speed*.
- *Found here, which the plan does not say:*
  - *§6's C lists still say "padded from 0" for a mortality table* (§6.1 and the notes
    after it). JPLIB-SEC-PLAN.md §4's *Decided at the review of M8*, which §4 here
    carries, holds each table from its own first age; Term did so, and each later krlib
    C step reads its note's "padded from 0" as that rule.
  - *§6's lists of M22 powers are not complete.* Term's named two; reading every `**` of
    the model against the domains the frame accepts found two cells more, `pay_factor`
    and `accel_payout_pp`. Each C step reads every power, not only its list.
  - *Python 3.11's T1 changes at the C step,* as jplib found: each C step runs
    `test_model_conventions_kr.py` and its guarded tests in a 3.11 venv before it commits
    (`/usr/bin/python3.11` and the requirements), lists every value that parts at atol 0,
    and floors each residual that rounds about zero under `if not SUM_COMPENSATES`, with
    its scope test, as Term's two are.
  - *A branch no shipped point reaches is a T2 variant* when the review asks for it, and
    C4 then compares the compiled model on it with the rest of the grid: Term's one-year
    세만기 term holds `lapse_rate`'s `n_p <= 1` in both models.
  - *The stack:* Term's chains need 232 to 240 KiB here, deeper than jplib Term's 192,
    852 months of a count chain; the test's bracket 256 ran and 192 not. `STACK_KIB`
    holds 768 to bracket CI's Ubuntu, where uklib found two to four times the need; the
    `cython_kr` legs' bracket is the owner's to read on the first dispatched run.
  - *The shard's peak here is 1.2 GB,* default and full, with `C4_CHUNK` 20, the build's
    718 MiB inside it; the module's default run 3 min 34 s at a load of 4 to 5.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *§6's C lists say "padded from 0" for the mortality tables* (§6.1 and the later notes),
   where JPLIB-SEC-PLAN.md §4's *Decided at the review of M8*, which §4 here carries, holds
   each table from its first age, as Term now does. Recommend recording in §4 that the
   rule overrides the notes' wording, so that each later C step does not have to find it.
2. *§6's lists of M22 powers are incomplete for Term* (two cells more, both reached by
   inputs the frame accepts). Recommend that each later C step's brief say to read every
   `**` of its model against the frame's domains, the note's list a floor.
3. *krlib's `index.md` gains a compiled-speed paragraph and table,* jplib's form, with
   Term's row, in the second commit. Recommend each later C step add its row, and the
   paragraph's dates and machine words be widened as rows arrive, as jplib's were.
4. *The C brief says Python 3.11 is not installed here; it is,* `/usr/bin/python3.11`
   (3.11.18), and this step used it through a venv with the requirements, as the prompt
   asked. Recommend the C brief for later steps say so, with the venv's recipe
   (`python3.11 -m venv` and `pip install -r requirements.txt`).

**Remains: the docs commit, with C6.** Nothing in the C step waits on it.
1. When the machine's 1-minute load can stay below 2, rebuild the bench's build from the
   tip's model, from `lifelib/libraries/krlib`: `python build_sec_cy.py term_life --out
   /tmp/claude-0/s/320316467262/scratchpad/m2/bench_build` (a rebase rewrites the model's
   files, and the tool warns of a build older than them), and run
   `/tmp/claude-0/s/320316467262/scratchpad/m2/bench_driver.sh`, alone, until it reports
   three valid runs in `scratchpad/m2/bench/`.
2. Fill `scratchpad/m2/speed_template.md`: its *Speed* subsection goes in `model-sec.md`
   after *What it refuses*, before *Tests*, and its *Compiled speed* paragraph and table in
   krlib's `index.md` after the SEC paragraph, before *보장성 — protection*.
3. Check `doccheck.py`, `md_lint.py`, the scaffolding's dry run and the page tests
   (`-k "page or runner_and_its_page or docstrings"` over the module and the compiled
   conventions), and commit as `Term_KR_SEC docs: the compiled model's speed (C6), and
   index.md's line`.

*Decided,* on the builder's four questions, each as it recommended, and on the C6 it
leaves:
1. JPLIB-SEC-PLAN.md §4's *Decided at the review of M8*, each table held from its first
   age, overrides §6's "padded from 0" for the mortality tables in every note; §4 says so
   (*Decided at M2*).
2. Each later C step reads every `**` of its model against the frame's domains, the note's
   list of M22 powers a floor and not the whole (§4, *Decided at M2*; the C brief).
3. krlib's `index.md` takes jplib's compiled-speed paragraph and table, and each later C
   step adds its row, the paragraph's dates and machine words widened as rows arrive.
4. The C brief gives Python 3.11's venv recipe (`/usr/bin/python3.11 -m venv` and the
   requirements) where it said 3.11 is not installed.
5. C6 waits for a quiet machine: while six agents share it the load stays above the bench's
   2, so each C step lands without its docs commit, and the benches run together, one at a
   time, when the machine is otherwise idle, at the latest at the Close (§7). Term's is
   first, from `scratchpad/m2/`'s driver and template.

**Review and rework.**
- *The review* (`reviews/M2.md`). A second agent reviewed the C step's commit as it landed,
  `df94277`, and the record as `c3ebc9a` gives it, against the plan (§0, §2, §4, §5, §6.1
  with its *C:* list, *Record — M1* and its review, §7), the brief, the prompt,
  JPLIB-SEC-PLAN.md §4 whole with its *Record — M2*, USLIB-SEC-PLAN.md D11, and CLAUDE.md's
  two rules, and injected 33 faults into copies of its own.
  - It re-derived *no number moved* on 794 rows, 9,412,586 values, the committed points,
    the full splice grid twice, 86 rows of its own, the extremes, the capped rows, the rows
    counting no policy and the anchor past the caches: all identical but the blank
    premium's 198 rows (R8); the twins on two Pythons; every size of `spec_sec.py`; every
    `**` against the frame's domains; the stack; and the declarations. No number the model
    projects is wrong; one in the record is (finding 2).
  - Its ten findings: one defect in what the engines compute (1), five gaps in what the
    tests hold (3 to 7), three in the record and prose (2, 8 and 9) and one for the plan
    (10, the orchestrator's, decided: the floors at a tenth of the checks' tolerance). 27
    of its faults were caught, three of them by the compiled refusal test alone; six, U1,
    U2, D3, D4, M1 and M2, passed the default module, the conventions' Term cases, the full
    grid and the compiled shard alike, under findings 3 to 6.
- *How each was closed*, in three commits on `d1ee7aa`, the branch's tip, in the M1
  rework's form: the model and the sample, the tests, the prose. The C step having landed
  by fast-forward, the worktree was brought to `f7938af` (`git merge --ff-only`), and the
  rework, made there, rebased onto `000584b` and then `d1ee7aa`, each a change to the plan
  alone (§6.2's M3 finding; §4's floor rule where its two conditions part, which Term's
  floors meet: a tenth of 1e-12 lies 1,800 times above the larger parting). The heavy gate
  runs were cut off twice, by the container's restart and by the user's pause, and each was
  run again.

  | Finding | Commit |
  |---|---|
  | 1, the waiver's monthly rates off a waiver point, and 2, the sample's limit | `706a680` |
  | 1's cases, 3 to 7, the tests, and 10, the 3.11 floors | `9ab66ef` |
  | 8, prose, and the page for 1, 2, 7 and 10 | `22c4368` |
  | 9, the record | this record |

  - *Finding 1* (`706a680`, `9ab66ef`, `22c4368`). `wop_inc_rate_mth()` and
    `wop_rec_rate_mth()` answer 0.0 off a waiver point before their rates are read, as
    `reinstate_rate_eff()` does off a reinstatement point: `proj_len()` holds the two rates
    to 0 to 1 on a waiver point alone, no formula reads either cell off one, and C4's full
    sweep evaluates every parameterless cell on every point, where at 1.5 each was a
    complex number in modelx and NaN compiled. `Term_KR_S` computes them on waiver points
    alone, so T1, the splice and the fingerprint moved nothing; on the committed points the
    incidence rate moved from 6.669e-5 to 0.0 on exactly the 16 points without the waiver,
    and the recovery rate, 0.0 at the shipped rate of 0, stayed 0.0. Two cases hold it:
    `test_a_waiver_rate_past_1_moves_no_point_without_the_waiver`, on the committed points
    at both rates 1.5, the two cells the float 0.0, every check True and both reports the
    shipped model's on each point without the waiver, and each waiver point refused by
    `proj_len()` naming the rate; and the compiled C4 case at those rates on the points
    without the waiver. The page's departures gain the two cells.
  - *Finding 2* (`706a680`, `22c4368`). The export's need, every cell the last month reads
    that opens the count's chain bisected called cold (`m2/rework/recursion/need_bisect.py`,
    the review's script on this tree's export), is the review's to the cell: `pols_maturity`
    1,754 on the 세만기 point from 19 to 90, now and 120 months on, the count at `AFT_DECR`
    and the decline 1,752, the total and the roll-forward residual at `proj_len()` 1,750,
    the residual in the last month 1,747, the waived count and the expenses 1,746, the count
    carried into the month after 1,744, the count's head and the cash residual 1,742,
    `net_cf` and the commissions 1,740, the waived share 1,717 and the pool 1,682; on the
    갱신형 point `pols_maturity` 1,514 and `net_cf` 1,500. The guard of finding 1 moved
    none. The sample's comment names them and its limit is 8,000, four times 1,754, 7,016,
    rounded up to the thousand; the page's *What a compiled run needs* says so, the cold
    `pols_maturity` beside `net_cf` on the stack (240 KiB ran, 232 not, as `net_cf`), and
    the waived share on the 갱신형 point at about 64 to 72 KiB, where this record had 64 and
    the review's bracket 72 and not 64.
  - *Finding 3* (`9ab66ef`). `test_the_all_total_is_s_total_at_an_infinite_total`: on S
    point 1's twin at a count of 1e305, which `Data` accepts, the death claim is infinite in
    all 240 months and `claims(t, ALL)` is `Term_KR_S`'s `claims(t)`, the infinity, by
    `float.hex` and `repr` in each, on any Python (it passes on 3.11 too: S's `sum` gives
    the infinity either way); and C4 on the row, compiled.
  - *Finding 4* (`9ab66ef`). The all-total test reads the review's row, `ORDER_ROW`:
    variant 12 restated at 239 by the generator under `SPLICED_REFS`, on a mortality table
    whose accidental rate is its rate, read under `SPLICED_REFS` and `ORDER_REFS`
    (`mort_be_factor` 1.4760408385737431, `accel_take_up` 9.833586427267934e-30). Its four
    kinds paid are asserted non-zero, every check True, the total S's order written out,
    8,614,438.72515917, and the reverse asserted to part from it, 8,614,438.725159168;
    all before the guard, so `HELD_BEFORE_THE_GUARD` pins the test's four assertions. And
    C4 on the row, compiled.
  - *Finding 5* (`9ab66ef`). `test_each_premium_anchor_is_its_own_form_s_and_sex_s`, on a
    premium table whose four anchors are published cells differing in issue age and term
    form by form and sex by sex (`MOVED_ANCHORS`: the male 순수보장형 at (50, 20), the female
    at (60, 10), the male 만기환급형 at (30, 20), the female at (50, 20)): every element of
    `Data`'s three anchor arrays is its own form's and sex's anchor, read from the table as
    written, none of the issue age's or the term's arrays equal to its forms swapped, its
    sexes swapped or its transposition; every twin of S's points and the variants is priced
    as S prices it, `prem_rate_mth` to 1e-12 in every month (on Python 3.11, where S's mean
    adds left to right, the two part in their last bits, which the sums test holds); the
    extension prices twins off the 순수보장형 anchors of both sexes and the female
    만기환급형's, asserted; and some twin's premium moved from the committed twin's. No twin
    reads the male 만기환급형 anchor, which the arrays' elements hold.
  - *Finding 6* (`9ab66ef`). `MODULE_RATES` refuses `accel_prognosis_months` and
    `lapse_be_factor` at the int -1, each message whole, "not -1.0", which the compiled
    refusal test compares; its comment says each Reference has a case written as an int.
  - *Finding 7* (`9ab66ef`, `22c4368`). `COMPILED_ONLY` names
    `check_pols_roll_fwd_resid(973)` and `check_lapse_pool_resid(973)`, inside the `t`
    cache, which read 974, past it, modelx's 0.0 beside each; the refusal test's docstring
    and the page's *What it refuses* name them.
  - *Finding 8* (`22c4368`). `premium_mth_pp_k`'s docstring gives the kept `int` of a
    double its paragraph: the one call into Python a projection cell makes outside its
    refusals, exact at every finite value, raising as modelx raises at an infinity, once a
    cycle, the cell being cached by `k`.
  - *Finding 9* (this record). The default module's runs, each with its load, are below
    (*Measured*): it stands at KR6's edge, past five minutes in two of its three runs here,
    at loads of 2.4 to 3.2, beside other agents' heavy runs and none of this agent's.
  - *Finding 10*, decided by the orchestrator (§4, *Decided at the review of M15*, extended
    at the review of M9: the rule takes every residual a check holds), closed in
    `9ab66ef`: on Python 3.11 Term's two residuals are floored at 1e-13, a tenth of their
    checks' 1e-12 (`roll_fwd_tol` times one life on a twin), against the 5.51e-17 and
    4.34e-19 measured; `TERM_FLOORS_3_11` follows; and the floors' scope test holds each
    floor to a tenth of `roll_fwd_tol`, read from the model's source, on every Python, as
    well as to where `sum()` adds left to right. On 3.11 T1 passes with them (Term's
    conventions, 38 passed and 1 skipped). The page's two sentences say so.
  - *No number moved.* `gen_sec_points.py --check Term_KR_SEC`: "the generated files are
    current"; `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint".
    The E-to-C sweep on the committed points (`m2/sweep.py`, `m2/compare.py`, the E model
    as M1's review left it against this one): 299,128 values compared, all identical but
    the blank premium's 12 (R8) and `wop_inc_rate_mth()` on the 16 points without the
    waiver, 6.669112361223917e-05 at E and 0.0 here (finding 1); the keys either side lacks
    as the C step's record has them. Nothing else moved.
- *The rework's faults*, 9, each injected into a copy of the final tree (`m2/fault/tree`,
  refreshed from the worktree), never into the worktree, and run against the tests meant to
  catch it. All 9 were caught:
  - *The review's six, re-run as it wrote them* (`m2/rework/review_faults.py`, its fault
    list read from `review/M2/faults/faults.py`):
    - U1, the total's finite guard dropped: the infinite-total test, `nan` where S's
      `claims(t)` is `inf` in all 240 months;
    - U2, the total summed from `LAPSE` down: the all-total test, the order's row at
      8,614,438.725159168 where S's order gives 8,614,438.72515917;
    - D3, `prem_anchor_term_y` filled with the forms swapped: the anchors test,
      `term_y[pure, F]` 20 where the anchor's is 10, and twin 20's rate 346,931.32 where S's
      is 193,407.19;
    - D4, `prem_anchor_issue_age` transposed: the anchors test, `issue_age[pure, F]` 30
      where the anchor's is 60, and the twins' rates apart;
    - M1, the prognosis's refusal printing it as set: the module-rate test, "not -1" where
      the message is "not -1.0";
    - M2, the lapse factor's "0 or more" refusal printing it as set: the same, "not -1".
  - *The rework's own* (`m2/rework/own_faults.py`):
    - R1 and R2, each monthly waiver rate unguarded: the waiver test, the rate
      `(0.0882874246099088-0.244292648305074j)` on every point without the waiver;
    - R3, the 3.11 floors at the checks' own 1e-12: the floors' scope test, on Python 3.13.

**Measured.** On the shared 4-CPU machine (2.10 GHz), Python 3.13.18, gcc 13.3.0, modelx
0.33.0, modelx-cython 0.1.0, other agents' heavy runs beside every run; each figure
`scratchpad/bin/timed.py`'s:
- *The default module* (finding 9), `-m "not cython"`, 458 passed, 333 skipped and 14
  deselected, run alone of this agent's runs:

  | Run | Time | Peak | Load, start to end |
  |---|---|---|---|
  | 1 | 301.8 s | 1,173 MiB | 2.67 to 3.02 |
  | 2 | 321.2 s | 1,152 MiB | 2.75 to 3.22 |
  | 3 | 287.2 s | 1,152 MiB | 2.37 to 3.15 |

  With the C step's own runs, 214.9 s at 4 to 4.7, 240.4 s at 4.7 to 4.4 and 406.3 s at 5.3
  to 6.1, and the review's 339.6 s at 3.2 to 5.3 and nine of its fault runs at 228.1 to
  299.4 s, the module stands at KR6's edge: past five minutes under load, and inside the
  hour's spread of it at a quiet one. The rework added about 23 s: the anchors test 11.8 s,
  the order's row in the all-total test about 5 s, the waiver test 4.8 s, the infinite total
  0.6 s and the module rates' two int cases 0.8 s. The next cut would move to the full grid
  the module-rate cases but each Reference's refused float and its int case (49.3 s now,
  about 35 s saved), dropping from the default run each range's accepted edges and its
  second refused value; or the all-total and sums tests' comparisons on the variants' twins
  (21.0 and 18.0 s now, about 20 s saved), dropping by default the bits on the eleven
  variants while keeping them on S's points and the order's row. Neither is made here: that
  is the orchestrator's call under KR6 and §4's rule for a module at J6's edge.
- *The export's recursion need*, bisected on this tree's export: 667.4 s, peak 101 MiB, at a
  load of 1.5 to 9.0; every figure the review's (finding 2).
- *The review's six faults*: 248.5 s in all, the module-rate runs 64 s and 75 s, the
  others 4 to 40 s.

**Gate**, on the rework's tree, each heavy command in its own `heavy.sh` call: the module on
the full grid and the `toolchain` shard on `22c4368`'s, the rest before the last rebase on
`4884925`'s, which differs from it in the plan alone, no test reading the plan; after that
rebase the two `--check`s and `md_lint.py` again:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=term_life python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 17 passed, the C step's 14 and the rework's three
  compiled cases, in 8 min 52 s (532.2 s), its peak 1,188 MiB, at a load of 2.1 to 3.9; the
  stack test's chains ran on 256 KiB to 2,048 and not on 64 to 192, and on the main
  thread. With `KRLIB_SEC_FULL=1`: 17 passed, in 7 min 50 s (470.1 s), its peak
  1,223 MiB, at a load of 4.8 to 1.4, the splice grid's C4 131.6 s; the same stack
  bracket.
- The `toolchain` shard, by default and with `KRLIB_SEC_FULL=1`: 1 passed, each, in 56.4 s
  and 65.5 s, its peak 382 MiB.
- The module by default, `-m "not cython"`: 458 passed, 333 skipped and 14 deselected, in
  three runs (*Measured*). On the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`:
  791 passed and 14 deselected, in 6 min 56 s (416.4 s), its peak 1,140 MiB, at a load of
  4.1 to 4.4.
- krlib's whole suite without the SEC modules, `-m "not cython"`, one `--big` run, since the
  rework changes two shared files, the conventions and the compiled conventions: 2,278
  passed, 17 skipped and 4 deselected, in 24 min 51 s (1,491.0 s), its peak 6,999 MiB, at a
  load of 4.3 to 2.0.
- `test_compiled_conventions_kr.py` without a compiler: 38 passed, 3 deselected, 11.5 s.
- `gen_sec_points.py --check Term_KR_SEC`: "the generated files are current" (6.3 s);
  `gen_sec_fingerprint.py --check Term_KR_SEC`: "reproduces its fingerprint" (11.4 s).
- `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 47 set
  aside.
- `doccheck.py`: 609 pages and 0 warnings or errors, in 5 min 39 s (338.9 s), its peak
  1,803 MiB; `md_lint.py` over krlib 0; `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run` 0 files.
- Python 3.11 (`m2/venv311`): Term's conventions cases and the floors' scope test, 38 passed
  and 1 skipped (the notes-orientation companion), T1 holding the 1e-13 floors; the three
  guarded tests by node id, 1 passed and 2 skipped at the guard naming 3.11, in 80.8 s,
  the all-total test's four assertions, the order's row among them, held before it; and
  the rework's three unguarded tests, the infinite total, the anchors and the waiver, pass
  there too.
- No CSV changed, so no names search on the inputs was due; the 78 terms of term life's
  `sources.md`, NFKC-normalised and case-insensitive, in the 532 lines the rework adds, find
  none.

**Carried.** Nothing new for later products beyond the findings, which the plan's §4 rules
already state: a cell a frame's refusal guards on one kind of point answers before its
input is read on every other (finding 1's form); the recursion need bisected on every cell
the last month reads that opens a chain; a total held at infinity and on a row where its
order shows; an input-keyed array held on a table whose keys differ by every index; every
Reference a refusal prints with a refused case written as an int; and every cell inside its
cache that reads past another's in the compiled-only list.
- *Landed* by fast-forward on `d1ee7aa` (`706a680`, `9ab66ef`, `22c4368`), the coordinator's
  checks on the branch's tip: `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`
  for `Term_KR_SEC`, current and reproduced; `check_sec_harness.py`, exit 0.
- *Decided*, on the rework's question: the default module stays at KR6's edge, about five
  minutes, neither cut taken; if a CI leg grows past it, the module-rate cases move to the
  full grid first (about 35 s).

### 6.2 Whole life (종신보험) — `WholeLife_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, monthly: `t = 0` is the first policy month, the frame
`0 .. proj_len() − 1`, `proj_len() = 12 (ω − x + 1)` with ω = 115, the shipped table's
terminal age for both sexes. The terminal year is a projected year: `mort_rate_mth(t)` spreads
its certain death as `1 / (12 − t mod 12)`, so `pols_if(T) = 0` and a frame ends with no rows
of zeros (but under a `mort_be_factor` above 1.1145, *S's own defects*). The values sit on a
second index, the month-end `d = 0 … proj_len()`: `pol_val_pp(d)`, `surr_chg_pp(d)`,
`cv_std_pp(d)`, `cv_pp(d)`, `cum_prem_pp(d)`, `loan_pp(d)` and their companions; the flows of
month `t` read `d = t`, the loan every benefit is net of, and `d = t + 1`, the value a
surrender or a 감액 is paid. All ten points are new business, projected from issue: 912 months
on five (points 1, 2, 3, 6 and 8), 852 on two (7, 9), 1,032 (4), 792 (10) and 612 (5). S has
no in-force mechanism: no `duration_inforce`, no `proj_start()`, and `pols_if_init()` returns
the literal 1.0 (line 671). So E adds running in force from nothing.

In its place, a scratch E prototype (S read and rewritten in memory: 42 of S's 117 cells
re-set, two of them to S's own text, and 13 added) restated S's ten points, six variants and
nine copies of S's points with every module on, at 272 in-force months, beside 25 twins and 25
future rows. Carrying the five states below, it reproduced S **bit for bit**: all 12,220,161
values compared (every `result_cf()` and `result_pols()` column, every value cell at the
month-end, the loan and the draw, the count at every timing, the three kinds of claim and
their total) equal to S's, every residual within 3.2e-15 of S's, and all nine checks True on
all 322 rows. T1 in full, every key S caches after its sweep, found no difference on four
twins, point 1 in both forms (283,187 keys). Each state dropped still passes every check S
has, but where noted:
- without the waived strand, point 7 restated at 240 runs 7.70 % low in force, death claims
  and surrenders, in every month, and variant 101 at 600 runs 16.0 % low;
- without the 보험계약대출, point 6 restated a month after its draw pays deaths 9.0 % or more
  high and surrenders 32 % or more high, and from 871, where the loan has passed the sum
  assured, pays every claim S pays nothing;
- without the account, surrenders are paid nothing but point 8's bonus; S's prospective check
  catches it on a 금리확정형 point and, defined as 0 on a 금리연동형 one, passes it there;
- without the 부활 pipeline, point 10 restated at 180 runs 0.07 % to 0.84 % low in force and in
  claims.

And S compounds the loan, and on a 금리연동형 point the account, from issue at today's
References, which no splice can see (K14): a loan carried from a 2.5 % 가산금리 is 16.5 % above
the balance today's 1.5 % rebuilds, and an account carried from a declared 3.5 % 8.5 % above
the one today's 2.75 % rebuilds. And S holds the 예정이율, which fixes every value, as one
Reference for the whole block (H3): a contract issued at 5.0 % projected at the shipped 2.50 %
carries its 계약자적립액 at 납입완료 75.6 % high and pays 42.9 % more in surrenders.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`, at the start of month 0, before any month-0 event, the 부활 at the start of
month `d` among them, as IncomeTerm's pipeline settled it (JPLIB-SEC-PLAN.md §6.2,
*Record — M15*: "`policy_count` is measured before month d's reinstatements").
- `policy_count` (a): the **paying** cohort entering month `d` before its 부활, S's
  `pols_pay_exp(d − 1) (1 − q^m(d − 1)) (1 − w^m(d − 1))`, the first term of S's
  `pols_if_pay(d)` before it adds `pols_reinstate(d)`, so that `pols_if_pay(t_entry())` adds
  month 0's 부활 to it bit for bit. 1 on a twin, its `pols_if_init()`.
- `pols_waived_init` (a): S's `pols_waived(d)`, the 보험료 납입면제 strand, a second count
  beside `policy_count`, as Endowment_JP_SEC's waived strand is. It pays no premium, is paid
  every benefit and carries the paying strand's decrements. 0 where `waiver_rate` is 0. S
  reads no share of the issued cohort anywhere (no selective lapse, no ratio to
  `pols_if_init()`), so no `cohort_frac_init` is needed.
- `loan_pp_init` (a), history (b): S's `loan_pp(d)`, the 보험계약대출 balance at the
  month-end opening month `d`, before month `d`'s draw: the balance every benefit of month 0
  is net of. One instant suffices. S nets each month's benefits off that month's opening
  balance, so there is no year-opening balance and no `_prev_anniv_init`, unlike jplib's
  WholeLife (§6.3). The draw at `12 (loan_year − 1)` is history once past. At `d =
  12 (loan_year − 1)` it is month 0's event, made at today's limit off today's `cv_pp(d)`, and
  before it the column is 0. S compounds the balance from the draw at today's
  `loan_int_rate()`, `acc_int_rate() + loan_spread`. That is a vintage rate. One carrier's
  가산금리 runs +1.50 % (2026), +1.90 % (2020–2024), +2.00 % (2018–2020), +2.50 % (2013–2018),
  and fixed 8.50 % and 10.00 % in the 2000s [S12]. On a 금리연동형 contract the base is each
  month's declared 공시이율. Its K14 test: S point 6 restated at 300 from S at a 2.5 %
  가산금리 carries ₩18,042,135.71 where today's 1.5 % rebuilds ₩15,480,771.09; from it the
  loan passes the sum assured at `d = 824`, not 871, and the frame's death claims run 11.4 %
  and its surrenders 10.4 % below what the rebuilt balance gives.
- `pol_val_init` (a), history (b) on 금리연동형: S's `pol_val_base_pp(d)`, the 계약자적립액 at
  month-end `d` on the issue 보험가입금액, before any 감액, which `sa_factor(d)` applies in both
  models. An extract holding the reduced account divides by `1 − reduce_frac` after the 감액
  anniversary. On a 금리확정형 point the account is a recursion on the basis fixed at issue,
  and derivable (d) once that basis is the point's own (below): rebuilt from issue at S's
  References on points 1 and 10 it is S's to the bit. On a 금리연동형 point it accrues at each
  month's declared 공시이율 floored at the 최저보증이율 [S5], a path S flattens into one column,
  and the account carried is its history: rebuilt from issue it is S's only because S's rate
  is flat. Its K14 test: S point 9 restated at 240 from S at a declared 3.5 % carries
  ₩58,700,991.17 where today's 2.75 % rebuilds ₩54,077,741.85, and the frame's surrenders run
  19.8 % above what the rebuilt account gives. The plan carries it on every point in force
  (*Decided* 1). S's own prospective identity then holds a
  금리확정형 point's column to its basis at the valuation date, to `check_pol_val_prosp`'s
  tolerance, and refuses an account of another table edition rather than projecting it.
- **The basis fixed at issue** (H3), per point, as jplib's WholeLife holds `i_cv`,
  `acq_dedn_rate` and `i_std`:
  - `prem_int_rate`, the 예정이율. It fixes `P`, `P^m` and `P₂₀`, so the 표준해약공제액, the
    surrender charge and the account, and it is the loan rate's base on 금리확정형;
  - `min_guar_rate`, the 최저보증이율 of a 금리연동형 contract;
  - `loan_spread`, the 가산금리.

  S holds all three as References. The 예정이율 this product's sources disclose runs from 2.25 %
  to 2.75 % over 2021–2025 [S1] [S2] [S7] [S8], and one carrier's live loan rates run
  연 3.5 % to 10.5 % across its in-force book [S11], so contracts of 예정이율 5 % and more are
  in force. Point 1 issued at 3.5 % has `P^m` 26.5 % and the account at 납입완료 21.0 % below
  the shipped basis's, and at 5.0 % 51.8 % and 43.0 % below. So, projected at the shipped
  2.50 %, a 5.0 % contract carries its account at 납입완료 75.6 % high and pays 42.9 % more
  in surrenders over its frame (a 3.5 % one, 26.6 % and 16.5 %). On point 9 at a declared
  0.5 %, a 최저보증이율 of 1.5 % in place of 0.75 % raises the account at 240 by 8.2 % and the
  frame's surrenders by 20.2 %. The 별표 14 parameters (`surr_chg_*`) are the regulation in
  force at issue and stay References unless the owner decides otherwise. The mortality table
  stays the one file both models read, as jplib's does.
- **The 부활 pipeline** (c), the crux of the count. `pols_reinstate(t)` returns
  `reinstate_rate()` of month `t − 12`'s lapses to the paying cohort, so a point in force holds
  up to twelve months of lapses still to come back.
  - The companion is `reinstate_pipeline_sec.csv`, keyed `(point_id, lag)`, `lag = 1 ..
    min(12, d)`. Its column `pols_lapse_init` is S's `pols_lapse(d − lag)`: both strands'
    lapses, all of which return to the paying strand.
  - It is counted as the policies are, read by the count with no factor and scaled by T4.
    Each lag returns at `t = 12 − lag`, at the point's `reinstate_rate`, lag 12 being month
    0's 부활.
  - It is carried on reinstatement points alone. No share reads it, so it is carried once, in
    counts, never per policy in force: a point can count 0 in cover and still hold lapses to
    take back (§4, *Settled by Term's E step*).
  - Its width is S's literal 12-month lag, which S writes in three places (`pols_reinstate`'s
    `t < 12` and `t − 12`, `pols_surr`'s `t + 12`), not a Reference. So C sizes it 12.
- (d), derivable:
  - the attained age, the policy year and the premium months;
  - `sa_factor(d)`, from `reduce_year` and `reduce_frac`, a 감액 made before `d` among them;
  - `cum_prem_pp(d)` and `bonus_pp(d)`, from the premium column and the 감액, waived months
    counting as paid (S's deemed-paid rule). They are a deterministic schedule from issue, R2's
    loop at any key, since `bonus_pp` reads `cum_prem_pp(12m)` from a point valued after the
    bonus date;
  - `surr_chg_pp(d)` and `cv_mult(d)`, closed forms of `d`;
  - `P`, `P^m` and `P₂₀`, from the per-point basis and the table;
  - acquisition and the initial commission, charged at issue with no clawback;
  - the 14-day 납입최고, the suicide and contestability clocks and the 부활 arrears, which S
    does not monetize.

*E — rebase* (R1a): 56 sites in 36 cells read a policy month as `t`, or S's frame from issue
as `proj_len()`:
- *Clock and frame* (5 sites in 5 cells):
  - `policy_year`'s and `age`'s `t // 12`;
  - `proj_len()`, S's frame from issue, which becomes `end_mth()`, SEC's `proj_len()` being
    `end_mth() − duration_mth_init()`;
  - `mort_rate_mth`'s terminal-year `t % 12`, the UDD spread on the policy month;
  - `inflation_factor`'s `t // 12`, whose text stays and whose clock moves (D7).
- *S's frame read as `proj_len()` where it means the end of cover from issue* (5 in 5): the
  bounds of `epv_death_mth`, `annuity_due_mth`, `epv_death_acc_mth`, `annuity_due_acc_mth` and
  `pol_val_base_pp`. The count cells' `t >= proj_len()` keep their text: on the valuation clock
  it is the end of the frame.
- *Bases* (10 in 8):
  - `pols_if_pay`'s `t < 0` and `t == 0`, `pols_waived`'s `t < 1`, and `pols_if`'s and
    `waiver_rate`'s `t < 0`;
  - `premiums`' `t < 0` and `t >= prem_period_mths()`;
  - `pol_val_base_pp`'s and `loan_pp`'s `d <= 0`, which become a base at `d_base() =
    max(duration_mth_init(), 0)` reading the column;
  - `pols_if_init()`'s literal.
- *Contractual months on `t`* (5 in 5):
  - the bonus spike's `t == prem_period_mths() − 1` in `lapse_rate_mth`;
  - the 감액's `t != 12 reduce_year() − 1` in `claims`;
  - acquisition's and the initial commission's `t == 0` in `expenses` and `commissions`,
    which go on `pols_new_biz(t)`. S charges both per policy issued, so T1 holds at any count;
  - `check_acq_cost_cap_resid`'s `t != 0`.

  `loan_draw(t)` keeps its key, which S already uses as a policy month (`loan_pp` calls it at
  `d − 1`), renamed `u`.
- *Month-ends read off `t`* (9 in 5):
  - `sa_factor(t + 1)` in `sum_assured_at`, `premium_at_pp` and `premium_mth_at_pp`;
  - `loan_pp(t)` and `cv_pp(t + 1)` in the three kinds of `claims`, five reads;
  - `cum_prem_pp(d)`'s `premium_mth_at_pp(d − 1)`, a policy month passed to a cell of `t`,
    which reads `premium_mth_pp() sa_factor(d)` instead, the same float.
- *Look-backs and look-aheads* (7 in 4):
  - `pols_reinstate`'s `t < 12` and `t − 12`, which reads the pipeline before `t_entry()`;
  - `pols_surr`'s `pols_reinstate(t + 12)`, a count twelve months ahead (R2). It is rewritten
    as what it reads, `pols_lapse(t) − reinstate_rate() pols_lapse(t)` where
    `duration_mth(t) + 12 < end_mth()`, S's float;
  - the roll-forward's `pols_if(t + 1)`, which holds month `t + 1`'s new business;
  - `check_decrement_sum_resid`'s `range(t + 1)`, `range(1, t + 2)` and `pols_if(0)`, from
    `t_entry()`.
- *The month-end checks' ranges* (7 in 5): `check_pol_val_roll_fwd`, `check_pol_val_prosp`,
  `check_surr_chg_cap`, `check_cv_cliff` and `check_loan_roll_fwd` run over `d` from
  `d_base()` to `end_mth()`. `check_cv_cliff` holds two ranges and reads `cv_pp(12m)`, which
  on a point valued after 납입완료 lies before the base.
- *The report* (8 in 1): `result_val()` reads seven values at `t + 1` and the loan at `t`.

The prototype guards with `is_active(t)` what S gets wrong before issue on a future row:
`mort_rate` (an attained age below 15 raises `KeyError`), `lapse_rate_base` (policy year 0
clamps to year 1's 10 %), `waiver_rate` (its `t < 0` no longer guards), `claims` (the loan and
the value read at a negative month-end) and renewal commission. Its future rows were then
exactly zero before issue, and S's frame shifted after it.

*E — inputs, counts and caps.* On the valuation clock (D7):
- expense inflation, S's `(1 + π)^(t // 12)`, 0 in the splice;
- on a 금리연동형 point, the declared rate, a column read as the rate in force at the
  valuation date and held flat after it, as S holds it from issue, and through it the loan
  rate.

There is no other path. On the policy clock: mortality by attained 보험나이; the lapse curve
by policy year, converging at 납입완료; the waiver to 납입완료; and every contractual date
(`12m`, `12 n_sc`, the bonus month, the draw, the 감액, the 12-month 부활 lag).

Counts run in two strands, paying (`pols_if_pay`) and waived (`pols_waived`), the pipeline
feeding the first. S's timings are `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR` (S's "`l(t+1)`
before any 부활"). SEC adds `BEF_NB`, the count carried from `t − 1` before month `t`'s new
business and 부활, which at `t_entry()` on a point in force is `policy_count +
pols_waived_init`. `pols_if(t) = pols_if_at(t, BEF_DECR)` keeps S's definition. S's chains
run **two cells a month** each (`pols_if_pay → pols_pay_exp`, `pols_waived →
pols_waived_exp`). The prototype reads `pols_waived(t − 1)` first in both, so the waived chain
alone descends and each paying month is formed on its way up: one cell a month, bit for bit.

Caps written bound first, which M0 puts bound second in S:
- `mort_rate`'s `min(1.0, q × mort_be_factor)` (line 769);
- `lapse_rate`'s and `lapse_rate_mth`'s `min(1.0, w)` (lines 1339, 1361);
- `loan_draw`'s `min(1.0, loan_util())` (line 1406).

Floors written bound first keep S's order in S. SEC writes each value first wherever a NaN
must reach a check (§4, *Settled by Medical's E step*):
- `surr_chg_pp`'s `max(0.0, 1 − d / n_sc)` (line 1035) and `cv_std_pp`'s (1198);
- `loan_draw`'s (1406), the three in `claims` (1607, 1609, 1613) and `expenses`' acquisition
  (1655);
- the residual floors in `check_surr_chg_cap_resid` (1815) and `check_acq_cost_cap_resid`
  (1903, 1904).

Already value first: `acc_int_rate`'s `max(decl_rate, min_guar_rate)`, `surr_chg_period`'s
`min(m, 7)`, `comm_init_pp`'s `min` and the tolerances' `max(sum_assured(), 1.0)`.

What the caps lose, each with every check True:
- a blank `mort_be_factor` reads as certain death in the first policy year;
- a blank `first_year_rate` reads as certain lapse in month 0;
- a blank `loan_util` draws the contractual maximum, and 2.0 is cut to 1.

Uncapped, each past 1:
- `waiver_rate` makes every count complex, every check True;
- `reinstate_rate` reinstates more than lapsed and pays negative surrenders, every check True;
- a lapse parameter raises an unnamed `TypeError`;
- a negative `mort_be_factor`, below its range rather than past it, grows the in force, every
  check True.

So SEC refuses each rate outside 0 to 1, and a mortality factor below 0. The figures are
under *S's own defects*.

No flag is read with `bool(...)`. Every module switch is a number compared with 0
(`loan_util() <= 0.0`, `bonus_rate() > 0.0`, `reinstate_rate() <= 0.0`, `reduce_year() <= 0`,
`prem_term() == 0`). A blank reads NaN, which compares False both ways, so it turns a module
on in one cell and off in the next: a blank `bonus_rate` credits a NaN bonus without its spike
(*S's own defects*). `Data` refuses a blank, text or infinite value in every switch and rate
column, as a flag is refused in jplib.

*Splice months:* 1, the first month in force. 11–13, the first anniversary: point 10's first
부활 at 12, its pipeline full from 12. 15, where the anchor's value first becomes payable.
83–85: the 해약공제기간 ends at 84 for `m ≥ 7`, and point 8's spike falls at 83 and its cliff
and bonus at 84. 107–110: the draw at 108 on points 3 and 6. 118–121: point 10's cliff at 120.
178–181 and 191–192: point 10's 감액 paid at 179, the reduced contract from 180, and the
reduction month's lapses returning at 191. 238–241: every 20년납 point's cliff and the
waiver's end on point 7. 359–361: point 4's cliff. 300, 500, 600 and 700, mid-frame. 870–872:
point 6's loan passes the sum assured at 871. `T − 13` to `T − 11`: from `T − 12` a lapse is
paid whole, no 부활 of it falling inside the frame. `T − 1`, the last month, the UDD spread's
rate of 1. Future rows at 1, 12, 13 and 120 months on. The prototype ran 98 shipped splices at
these months, all bit for bit.

Variants, changing S's columns only:
- 101, male 15 전기납 with the waiver, a loan at year 10 and 부활: the longest cover, 1,212
  months;
- 102, female 15 30년납 with every module, its 감액 during 납입기간;
- 103, 무해지 with the waiver, 부활, a 감액 during 납입기간 paying nothing and a loan after the
  cliff;
- 104, 금리연동형 with a loan drawn in the suppressed period, and the waiver;
- 105, 7년납 with the bonus, the waiver, 부활, a loan after the bonus date and the `flat` basis;
- 106, the anchor at `mort_be_factor` 1.2, where the cap binds at 114;
- 201–210, each S point with every zero-shipped module on: waiver 0.004, 부활 0.2, a loan at
  year 10, a bonus of 0.138 on a term-pay point and a 감액 of 0.3 at year 15, where S's point
  has none.

S ships no Reference at 0 or off: its six modules are model point columns, so the second pass
is these copies. 201 to 210 draw their loan before their 감액, the combination SEC refuses
(*S's own defects*), so the plan's copies take the 감액 before the loan.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]`, padded to 115 from age 0, or from the table's
  first age, 15, under the Close's rule (JPLIB-SEC-PLAN.md §4, *Decided at the review of M8*).
  ω is an int `Data` vector per sex, which S finds per call with pandas. `lapse_table` becomes
  `[basis, parameter]`, 2 × 3, with each point's basis code. The pipeline becomes `[idx,
  lag]`, 12 wide, padded with NaN, with one reader checked at both ends.
- *Decodes:* `sex` to a code; `int_basis` to a 0/1 linked flag; `lapse_basis` to the row of
  the lapse table (S's check against the table's index); `prem_term`, `loan_year` and
  `reduce_year` to int64, `prem_term` 0 meaning 전기납; every rate, amount and basis column to
  float64.
- *Codes:* timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2 and `AFT_DECR` 3; kinds `DEATH` 0,
  `LAPSE` 1, `REDUCTION` 2 and `ALL` 3, the total S spells `claims(t)`, its `kind` defaulting
  to `None` (R12).
- *Sums.*
  - **Three kinds can be non-zero in one month**, the 감액 month on a point outside 무해지's
    납입기간: 10 of the 22,380 months of the shipped points and variants (point 10, 102, and
    eight of the nine copies with every module on). A left-to-right total equals S's `sum` in
    all 10, and in every other month. R12 still asks a compensated total where three can be
    non-zero, held to S by `float.hex` on a row of the test's own making (§4, *Decided at the
    review of M5*).
  - `check_decrement_sum_resid`'s two prefix sums, the exits and the 부활 from issue, part from
    S's `sum` left to right in 19,788 and 11,510 of those months. A Neumaier loop in S's order
    equals it in every one. So the residual's sums are compensated loops held to S by
    `float.hex`, unless the residual is rewritten on cumulative chains (decision 6).
  - On Python 3.11 S's `sum` adds left to right, and T1 floors what parts.
- *Banded cells* (R15):
  - `annuity_due(y, n)` holds two bands, `n = m` from `P` (reached only through
    `prem_gross_calc_pp`) and `n = 20` from `P₂₀`. They coincide only at `m = 20`, so they
    become two cells of the age, not one;
  - `annuity_due_mth(u, n)`, asked at `(0, 12m)`, and `annuity_due_acc_mth(u, n)`, asked by
    `prosp_val_pp(d)` along `u + n = 12m`, are re-keyed to `u`.
- *Python left in projection cells:*
  - pandas reads per call: `model_point()` in 18 accessors; `mort_rate_at_age`'s `.loc`;
    `omega_age`'s `.loc`, boolean mask and `.index[...][0]`; `lapse_rate_base`'s `.loc` of the
    basis; and `lapse_basis`'s `tuple(data.lapse_table().index)`;
  - generators: `claims(t, None)`'s `sum` and `check_decrement_sum_resid`'s two. The nine
    checks' `all(...)` are reporting cells (R17);
  - text: `sex()`, `int_basis()`, `lapse_basis()`, `acc_int_rate`'s `int_basis() ==
    "linked"`, and the string keys of `pols_if_at` and `claims`;
  - the `**` of a fractional exponent in nine cells (`waiver_rate_mth`, `mort_rate_mth`,
    `mort_rate_mth_at`, `acc_int_rate_mth`, `prem_int_rate_mth`, `lapse_rate_base`,
    `lapse_rate_mth`, `loan_int_rate_mth`, `inflation_factor`). Under `cpow=True` a negative
    base gives C's NaN where Python gives a complex, so rates above 1, which make the base
    negative, are refused in `Data` (*E — inputs, counts and caps*). M22's form covers
    `(1 + π)^(t // 12)`;
  - nine `raise`s with constant messages, none formatted.

  There is no `round`, `math`, keyword call or float parameter.
- *Recursions:* the six EPV recursions, `epv_death`, `annuity_due` and the four monthly ones,
  become loops in one cell (R2), S's products in S's order. The prototype's loops are S's bit
  for bit on 13 rows (617,580 values) and in T1 on two twins. `cum_prem_pp` becomes a loop
  too.
- *Caches,* sized from the contract: issue age from `issue_age_min` 15, ω at most
  `omega_age_max` 115, and `future_horizon_mth` 120.
  - `t`: 0..1,333, the frame of a 1,212-month cover issued 120 months on, 1,332 months, its
    month after, and the roll-forward's `t + 1` there;
  - `(t, timing)` and `(t, kind)`: 1,334 × 4, one inner width;
  - `d`, the month-end, and `u`, the policy month: 0..1,212 each;
  - `y`, the attained age: 0..116, `epv_death(ω + 1)`;
  - `lag`: 0..12.

  By the cells' keys, an estimate: about 90,000 values a point, near 1 MB with their flags,
  against jplib WholeLife's 5.7 MB, which held cohort caches. `loan_draw`,
  `check_pol_val_roll_fwd_resid` and `check_loan_roll_fwd_resid` take a policy month-end under
  the name `t` in S. Since mx2cy sizes a cache by its parameter's name, they take `u` and `d`
  in SEC.
- *Bounds S does not enforce* (`product-spec.md`): issue age 15 to 65; the payment-term menu
  (5, 7, 10, 15, 20, 30년납, 60, 65 and 70세납, 전기납); a 보험가입금액 from ₩10,000,000 to
  ₩1,000,000,000 in ₩1,000,000 units. `proj_len()` refuses each through a lower-case Reference
  or `Data` through the menu. `omega_age_max` bounds the table's terminal age at E
  (JPLIB-SEC-PLAN.md §4, *Decided at the reviews of M10, M4 and Term's pool*), and every int
  column has a `2**53` bound.
- *Never reached by a sweep*, so the sample calls them: `disc_factor()`, which no cell reads;
  `prem_gross_calc_pp()`, and through it `prem_net_level_pp()`, `annuity_due`'s `m` band and
  `prem_susp_ratio()`; `premium_at_pp(t)`; `pols_if_at(t, AFT_DECR)` on a point without a 감액;
  and SEC's `pols_if_at(t, BEF_NB)`.
- *The stack.* S's cold `net_cf` runs `2T + 7`: 1,831 on the anchor and 2,429 to 2,431 at the
  longest cover, 1,212 months from issue at 15. With S's EPV recursions kept, the prototype's
  runs 2,325 there. The loan chain reaches the draw, whose value reads the account's chain,
  whose first month reads `epv_death_mth(0)` cold, 1,213 deep. With them as loops it runs
  1,220 to 1,221, `T + 8` or 9, issued now or 120 months on, and no head runs deeper. At about 240
  bytes a level that is about 290 KiB, inside 1 MiB by 3.5 times and under jplib's 320 KiB line
  for landing before a dispatched run, so nothing is blocked by policy year. With the
  recursions kept it would be about 550 KiB, 1.85 times, under the 2× below which a chain is
  blocked by policy year. The loops are what keeps it inside.

*S's own defects met:*
- **Bound-first caps lose a NaN, with every check passing.**
  - A blank `mort_be_factor` reads as certain death: `mort_rate(0)` is 1, the whole point dies
    in its first policy year, and `Σ net_cf` is −₩97.33m against −₩30.06m.
  - A blank `first_year_rate` in `lapse_table.csv` reads as certain lapse in month 0.
  - A blank `loan_util` on a loan point draws the contractual maximum, ₩8,265,310.25, where 0.5
    draws ₩4,132,655.13; 2.0 is cut to 1.
- **Bound-first floors lose a NaN, and only two checks see it.** A blank `decl_rate` on the
  금리연동형 point makes the account and the loan NaN, and `max(0.0, NaN)` pays every death
  after month 0 and every surrender nothing: `Σ net_cf` is +₩33.65m against −₩29.31m. The
  account's and the loan's roll-forwards fail. The prospective check, defined as 0 on
  금리연동형, passes.
- **A blank module column turns its module on and off at once.**
  - A blank `bonus_rate` credits a NaN bonus (`bonus_rate() <= 0` is False) without its spike
    (`bonus_rate() > 0` is False): `lapse_rate_mth(83)` stays 0.0000834. That is the
    separation S says cannot happen by accident. Surrenders after 납입완료 pay 0 through the
    floor, and `check_cv_cliff` alone catches it.
  - A blank `reinstate_rate` or `waiver_rate` makes the counts NaN, which three checks catch.
- **Rates past 1 are uncapped.**
  - A `waiver_rate` of 1.5 makes the counts complex: `Σ net_cf` is −₩66.89m + ₩0.93m j, with
    every check True.
  - A `reinstate_rate` of 1.5 reinstates more than lapsed: `pols_surr` reaches −0.0022 and a
    month's surrenders −₩1.17m, with every check True.
  - A `first_year_rate` of 1.5 raises an unnamed `TypeError`, a complex compared with a float.
  - A `mort_be_factor` of −0.5 grows the in force to 24.46 policies, with every check True.
- **`Data` validates almost nothing, and no bound is enforced.**
  - Issue ages 66, 80 and 96 project, with every check True. 14 raises an unnamed `KeyError` at
    the table's first age, and so do 97 and 115, `P₂₀`'s annuity reading twenty ages past
    issue and so past ω from 97 on. 116 projects an empty frame, two of its checks raising
    `KeyError` and the rest passing vacuously.
  - A premium term past cover, 60 at 65, charges premiums for life and never reaches its
    cliff. A negative term reads as 전기납, premiums in all 912 months.
  - A negative `loan_year` reads as no loan, and a `reduce_year` past cover never reduces.
  - A blank `issue_age` or `loan_year` raises `int(NaN)`'s unnamed `ValueError`, and a text
    `cv_floor_ratio` raises `float()`'s.
  - A sum assured of 0 projects premiums against no benefit, with every check True.
- **The draw month is un-netted.** Each month's benefits are net of `loan_pp(t)`, the balance
  before that month's draw. So point 6 in month 108 pays each death ₩100,000,000, not
  ₩91,734,689.75, and each surrender ₩10,436,725.18, where net of the ₩8,265,310.25 draw it
  would pay ₩2,171,414.93. It is one month, which S's goldens and T1 pin: kept in both models
  and recorded.
- **A 감액 with a loan outstanding nets the loan twice.** The reduction pays `f (CV − L)`,
  netting `f L`, ₩3,127,238.51 on copy 201 at 179. The balance stays whole, ₩10,458,254.25 at
  180, and every later benefit is net of all of it. No shipped point reaches it, so SEC
  refuses the combination, as jplib's refused a loan drawn before a 払済保険 conversion
  (decision 3).
- **A 금리연동형 account at the floor goes negative.** Point 9 at a declared 0 % (floored at
  0.75 %) holds `V < 0` from `d = 583`, attained age 93, reaching −₩1.58e14 by `d = 851`,
  with every check True. That is S's state by design, so SEC's `Data` accepts an account of
  either sign on a 금리연동형 point, as uslib's IUL accepts its overdrawn account (D6), and
  the every-state test meets it.
- **A `mort_be_factor` above 1.1145** (male; 1.1211 female) caps the rate at age 114. Every
  life dies in that year, and the frame ends in 12 empty rows (copy 106 at 1.2). It is kept,
  since cover is the table's.
- **Reinstated waived lapses return to the paying strand** and pay premiums again, since
  `pols_reinstate` feeds `pols_if_pay` alone. It is kept and recorded.
- **Checks that cannot fail.** `check_pol_val_prosp` is defined as 0 on every 금리연동형
  point, so a zeroed account, a blank declared rate and a negative account all pass it there.
  `check_loan_roll_fwd` holds 0 = 0 on a point without a loan. (M3's review, finding 2: S's
  test is 0 only where the declared rate, or its floor, differs from the 예정이율; at the
  예정이율 a 금리연동형 point in force fails it by ₩1.45m against a tolerance of ₩120, and SEC
  holds it 0 on that basis.)
- **A loan drawn at the 감액's anniversary is lent against the unreduced value** (M3's review,
  finding 1): `loan_year = reduce_year + 1` takes the loan before the reduced value is read,
  1.60 times the remaining value at a 감액 of half on S point 10, every surrender then paying
  0 with every check True. SEC refuses it with the double netting (*Decided* 3).
- **The count checks' tolerance is absolute**, `roll_fwd_tol` 1e-10. Both fail at 10⁸
  policies, their residuals 4.2e-9 to 2.3e-8. `check_net_cf`'s `val_tol × SA` passes at 10¹⁰
  on every row tried, but at 0.64 of its tolerance on point 10's future row. So each scales by
  the count on the books: policies, the waived strand and the pipeline (§4).
- **Memory.** `check_decrement_sum_resid(t)` sums from issue at every `t`, `O(T²)`: 3.7 s and
  +318 MiB on point 1 alone. S's ten points swept in one process peak at 3.66 GiB.

S's goldens pin point 6's draw and its loan's path (`POINT_6_LOAN_DRAW`, the crossing at 871),
and T1 holds SEC to the month-108 claims they imply: the un-netted month is kept in both models
and recorded. The double netting, the negative account, the 12 empty rows and the waived
strand's return are reached only off the shipped points. SEC refuses the double netting alone
and accepts the other three, which S reaches by design. Every input defect above is refused in
SEC's `Data` or `proj_len()` alone, S left as it is.

*Names:* none. A case-insensitive, NFKC-normalised search of every cell of the three CSVs,
1,047 cells, used 105 terms: every carrier `sources.md` cites by legal name, short name, brand
and abbreviation, in Hangul and Latin; every product and option name; every document and filing
code and file stem; and every URL host label. It finds no name. The only matches are 88 of
`abl` inside the word "table" in `mort_table.csv`'s provenance, which a word-boundary match
excludes. `provenance` cites `[S1]`, `[S2]`, `[S8]`, `[R3]`, `[REG-R27]`, `[REG-R33]`,
`[REG-R34]` and `[REG-R38]`, and names only public bodies (the FSS, 국가데이터처). A generated
table copies S's text columns (`policy_id`, `sex`, `int_basis`, `lapse_basis`), which hold no
name, and the prototype's 120-row table searched clean.

*S tests:* on a scratch copy of krlib with a `model_point_table_sec.csv` and a companion
beside the model, 3 of the 173 tests (the S module's 143 and WholeLife's 30 conventions) fail:
- `test_inputs_live_beside_the_model`, which pins the exact CSV set;
- the conventions' `test_every_csv_beside_the_model_is_actually_read[WholeLife_KR_S]`;
- `test_every_assumption_csv_carries_provenance[WholeLife_KR_S]`.

`test_provenance_cells_carry_a_citation_tag` skips a file without the column. A generated
`*_sec.csv` passes both provenance tests only with a `provenance` column populated on every
row, each cell beginning with a tag such as `[std]`. The model point table carries none
(`PROVENANCE_EXEMPT`), so the generator's files should be exempted by name, as configuration
of points rather than assumptions.

Unlike jplib's, `test_an_input_can_be_swapped_without_touching_formulas` already writes into a
`tmp_path` copy, as does the `flat`-basis test through `product_copy`, which copies the SEC
model and files too, harmlessly. `test_round_trip_reproduces_the_goldens` copies every CSV
beside the model.

For the SEC model itself, the conventions need D10's port: the `_S` suffix, the `point_id`
parameter at EC, `run.py`, `model.md`, `INPUT_FILES`, "every CSV is read", and
`test_pols_if_is_the_start_of_period_count`. That test opens `result_cf()` at
`pols_if_init()`, which SEC makes 0 on new business, and in force without the waived strand
and month 0's 부활. `whole_life` is uslib's and jplib's slug too, so the repository tools'
bare names go ambiguous (J4).

*Decided,* each as the analysis recommended:
1. `pol_val_init` is carried on every point in force; on a 금리확정형 point `proj_len()`
   holds it to the prospective form on the point's basis, at S's tolerance.
2. The basis fixed at issue is the point's (§9 item 11): `prem_int_rate`, `min_guar_rate`
   and `loan_spread` are columns. The 별표 14 parameters stay References, and the mortality
   table one file.
3. A 감액 with a loan outstanding, where S nets the loan twice, is refused, and so is a loan
   drawn at the 감액's anniversary, which S lends against the unreduced value: `Data`
   refuses `loan_year <= reduce_year + 1` (M3's review, finding 1).
4. The draw month's benefits un-netted of the draw are kept in both models (§9 item 8).
5. The 부활 pipeline takes IncomeTerm's form: measured before month `d`'s 부활, in counts,
   S's literal 12 its width.
6. `check_decrement_sum_resid` keeps S's sums, rebased, compensated at C and bit for bit from
   Python 3.12.
7. The EPV recursions become loops in one cell: required, for one cell a month.
8. The domain: a negative 금리연동형 account, which S reaches by design, is accepted; rates
   outside 0 to 1 and a mortality factor below 0 are refused; the issue age is bounded by
   `issue_age_min` 15 and `issue_age_max` 65; the term is the menu's, a 세납 form as `m` with
   `x + m` in {60, 65, 70}; `omega_age_max` is 115; the declared rate keeps S's column name,
   `decl_rate`.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13.18, modelx
0.33.0 and pandas 3.0.5. The load was 1.2 to 1.7 for S's run and 4 to 9 later, beside other
analyses, so each time is an upper bound.

- *S's run.* The read takes 0.22 s. The ten points through three reports and nine checks take
  36.9 s, 2.1 to 5.9 s a point: 8,700 rows, every check True, each point new business from
  issue.
  - Cache entries: 54,512 on the anchor, 37,511 to 61,852 a point.
  - The process peaks at 3.66 GiB holding all ten. Alone, point 1's `check_decrement_sum`
    takes 3.7 s and 318 MiB of it.
  - The S module (143 tests) and WholeLife's conventions (30) give 172 passed and 1 skipped in
    79.7 s, peak 3.65 GiB.
- *Cold depths in S* (stack trace, on a model just read):

  | Call | Depth |
  |---|---|
  | `net_cf(T − 1)`, points 1, 2, 3, 6, 8 (912 months) | 1,831 (`2T + 7`) |
  | `net_cf(T − 1)`, points 4, 5, 7, 9, 10 | 2,071, 1,229, 1,711, 1,711, 1,591 |
  | `net_cf(1211)`, 101 and 102, the longest cover | 2,429 and 2,431 |
  | `pols_if_pay`, `pols_waived`, `pols_if` (101, `T − 1`) | 2,428, 2,428, 2,429: two cells a month |
  | `pols_reinstate(T − 1)`, `pols_surr(T − 13)` (101) | 2,408 each |
  | `loan_pp(T)` (101) | 2,323: the loan's chain, then the account's and `epv_death_mth`'s at the draw |
  | `pol_val_base_pp(T − 1)`, `cum_prem_pp(T)` | 1,215, 1,214: one cell a month |
  | `epv_death_mth(0)`, `annuity_due_mth(0, 12m)`, `epv_death_acc_mth(1)` | 1,213, 1,213, 1,212 |
  | `epv_death(15)`, `annuity_due(15, m)` | 102 each |
  | `check_decrement_sum_resid(T − 1)` | 9, ascending |

- *Cold depths in the prototype*, one cell a month:

  | Call | Depth |
  |---|---|
  | `net_cf(T − 1)`, EPVs as loops, 101 and 102 issued now or 120 months on | 1,220, 1,221 |
  | `net_cf(T − 1)`, EPVs as loops, the anchor; point 1 at 240; point 10 at 12 | 922 (`T + 10`), 682, 789 |
  | heads at the longest cover: `pols_if_pay`, `pols_waived`, `pols_if`, `pols_reinstate` | 1,218, 1,217, 1,219, 1,210 |
  | `pol_val_base_pp`, `loan_pp`, `claims(T − 1, LAPSE)`, the roll-forward residual | 1,214, 1,218, 1,221, 1,220 |
  | `cum_prem_pp`, `prem_net_level_mth_pp`, `prosp_val_pp`, `check_decrement_sum_resid` | 4, 4, 5, 10 |
  | `net_cf(T − 1)` with S's recursions kept, 101; the anchor with its loan (point 6) | 2,325; 1,725 |

- *Restatement*, inflation 0 in both models, the proto table read by pandas'
  `float_precision="round_trip"`. pandas' default parser read 2 of its floats one or two ulps
  off, moving a value by 3.7e-14, which the harness's writer avoids. Each row compared 56
  cells (49 values, 7 residuals) in every month of its frame, S's at `t + d` or at the same
  month-end, and the decrement sum's residual at its first two and last two months alone,
  S's being `O(T²)` in memory.

  | Set | Rows (twins, in force, future) | Values | Worst relative | Worst residual | Time, peak |
  |---|---|---|---|---|---|
  | S's ten points | 120 (10, 98, 12) | 4,116,193 | 0 | 1.3e-15 | 856 s, 663 MiB |
  | variants 101–106 | 79 (6, 69, 4) | 3,141,407 | 0 | 3.2e-15 | 784 s, 860 MiB |
  | every module on, 201–210 | 123 (9, 105, 9) | 4,962,561 | 0 | 2.1e-15 | 1,005 s, 670 MiB |
  | EPVs and `cum_prem_pp` as loops | 13 (7, 5, 1) | 617,580 | 0 | 1.2e-15 | 191 s, 1,460 MiB |

  T1 in full, every key S caches after its sweep, held points 1, 6 and 10 equal at 54,506,
  54,507 and 47,168 keys of 102 to 103 cells (55.8 s, 871 MiB). With the loops it held points
  1 and 102 at 54,506 and 72,500 keys (78.2 s, 1,947 MiB). The loops cost modelx memory: a
  sweep of the prototype adds 512 MiB to a 912-month point and 881 MiB to a 1,212-month one,
  against 394 and 673 MiB with S's recursions.
- *Each state dropped*, against S from the month (171.6 s, 561 MiB):

  | State dropped | Row | Effect over the frame | Checks |
  |---|---|---|---|
  | waived strand | 7 at 60 / 120 / 240 / 500 | in force, deaths, surrenders −1.98 / −3.93 / −7.70 / −7.70 %; net +0.35 % to +7.70 % | pass |
  | waived strand | 101 at 600; 207 at 180 | in force −15.95 % to −15.98 %, premiums −0.003 % to −0.94 %, net +16 % to +50 %; in force −5.67 % | pass |
  | loan | 6 at 109 / 300 / 600 | deaths +9.0 % / +18.3 % / +70.3 % and up, surrenders +32 % / +37 % / +95 % and up | pass |
  | loan | 6 at 871; 104 (금리연동형) at 300 | every claim paid where S pays 0; deaths +19.4 % and up | pass |
  | account to 0 | 1 at 240; 10 at 180; 8 at 300 | surrenders −100 %; −100 %; −89.8 % to −93.9 % | `check_pol_val_prosp` fails |
  | account to 0 | 9 (금리연동형) at 240 | surrenders −100 %, net +5.3 % to +99.7 % | pass |
  | account rebuilt from issue | 1 at 240, 9 at 240, 10 at 180, 104 at 300 | nothing moves | pass |
  | pipeline | 10 at 12 / 24 / 180 / 300 | in force and claims −0.07 % to −0.85 %; at 12, the 감액 proceeds −0.84 % | pass |
  | pipeline | 105 at 300; 101 at 600 | in force −0.07 % to −0.85 %; −0.02 % to −0.21 % | pass |

- *K14 and H3* (15.4 s, 245 MiB): as in the note. Point 6 at 300: ₩18,042,135.71 carried
  against ₩15,480,771.09 rebuilt, +16.5 %; deaths −3.0 % to −100 % a month, −11.4 % in all.
  Point 9 at 240: ₩58,700,991.17 against ₩54,077,741.85, +8.55 %; `cv_pp(241)` +8.55 %;
  surrenders +8.6 % to +102 % a month, +19.8 % in all.

  The basis on point 1, against the shipped 2.5 %:

  | 예정이율 | `P^m` | `P₂₀` | cap | `V(240)` | `CV(120)` | `CV(480)` | loan rate | Σ surrenders | Σ net |
  |---|---|---|---|---|---|---|---|---|---|
  | 3.5 % | −26.5 % | −27.2 % | −18.4 % | −21.0 % | −24.4 % | −10.3 % | 5.0 % | −14.2 % | −6.5 % |
  | 5.0 % | −51.8 % | −52.9 % | −35.9 % | −43.0 % | −48.8 % | −23.1 % | 6.5 % | −30.0 % | −13.5 % |

- *T4* (83.9 s, 571 MiB): every count column × 2.5 scales every flow to 6.1e-15 and moves no
  per-policy value, on eight rows (in force, twins, a future row), every check True. × 10⁸
  fails both count checks on all eight; × 10¹⁰ leaves `check_net_cf` passing, worst at 0.64
  of its tolerance.
- *Sums* (17.3 s): as under *C*, over 22,380 months of 25 points.
- *Defects* (129.5 s, 567 MiB): as listed, each on a scratch table, S's formulas untouched.

#### Record — M3, done 2026-12-21

Built in three commits, as KR2 and §7 ask, in a worktree of its own,
fast-forwarded to `e040224` first and rebased as the
branch moved: onto `78ae18d` (M0 item 0's rework, M15's Immediate E step and the plan's
records) during the build, onto `b503fa8` (the plan's §7 note that E steps may run ahead),
onto `fad3460` (Term's review rework and §4's *Decided at the review of M1*), and, after the
coordinator's pause at the final gate and the machine's restart, onto `2272cd0` (M9,
Medical's E step, and §4's *Settled by Medical's E step*), where the final gate ran on
`237b69c`; then, as the coordinator asked, onto `e65d9fc` (§4's *Decided at the review of
M15*, `d3415e7`, Immediate's review rework and its record): `WholeLife_KR_S` copied with
only `_name` changed (`ecabaf1`), the enhancement (`127a8f6`), and the Phase 1 fingerprint
frozen alone (`95eb523`); landed by cherry-pick after `d9f4c69` (the plan's §4 floor
rule refined and its ledger rule sharpened, plan-only), the hashes as landed. The last two
rebases were clean, the second keeping both sides of `test_model_conventions_kr.py`,
Immediate's skip message and this step's comments in hunks apart; between `237b69c` and
`95eb523` the tree differs by `e65d9fc`'s own changes alone, this step's files byte for byte
the same, and the conventions module was run again on `95eb523`. Each earlier conflict was
resolved keeping both sides, the earlier step's entries first: onto `78ae18d`, in
`kr_registry.py`'s comment, `kr_sec_support.py`'s helpers and product specs and
`test_model_conventions_kr.py`'s four comments; onto `fad3460`, in the `sec_kr` job's
comment and krlib `index.md`'s SEC paragraph; onto `2272cd0`, in all of those and the job's
matrix, Medical's entries before this step's, `index.md` now naming `WholeLife_KR_SEC` the
fourth in-force model and the registry's comment entering it at M3 after Medical at M9. The
rebase onto `b503fa8` was clean, and `gen_scaffolding.py --dry-run` writes nothing after
each. After `fad3460` and after `2272cd0` the new §4 rules were applied to the enhancement,
amended, and the fingerprint refrozen alone by the tool, identical to the one before it each
time (*Departures*, 15 and 16). §4's *Decided at the review of M15* was tried at its 1e-13
and failed ten cases; the orchestrator refined the rule, and a fourth commit on `95eb523`,
`0b9194b`, tests and comments only, sets the won residuals' floor at 1e-8 of the cover
(*Departures*, 17; *Decisions*, 7). One agent built it on its brief, the prompt and the
coordinator's directions (fast-forward to `e040224`; one heavy process at a time; rebase
onto the tip before the gate, keeping both sides in each shared file; apply each new §4 rule
where it touches the model), and injected 52 faults into scratch copies of its work: 51
failed the test meant to catch them on their first run; one, the waived strand left out of
the lives on the books, passed every test of the module, and
`test_the_count_checks_close_on_a_waived_strand_carried_at_a_count_of_0` was added for it.
On the final tree all 52 fail (*Faults*).

| Step | Commits |
|---|---|
| The copy | `ecabaf1` |
| The enhancement | `127a8f6` |
| The fingerprint | `95eb523` |
| The won residuals' floor | `0b9194b` |

`ecabaf1` adds the copy's four files, 2,370 lines; `127a8f6` changes 18 files, 9,177 lines
added and 1,349 removed; `95eb523` adds the fingerprint's 1,943 lines to
`test_whole_life_kr_sec.py` alone; `0b9194b` changes that module's floor, 14 lines added
and 7 removed. On `2272cd0` the first three were `68a2e67`, `d29125a` and `237b69c`, the
hashes the gate below cites.

**What exists now.**
- *`WholeLife_KR_SEC` at stage E.*
  - `Projection` keeps all 117 of `WholeLife_KR_S`'s cells: 1 unchanged
    (`surr_chg_period_mths`), 53 with a new docstring only, and 63 rewritten. It drops none.
  - It adds 18 cells:
    - the clocks: `policy_count`, `duration_mth_init`, `duration_mth`, `t_entry`,
      `is_active`, `end_mth`, S's frame from issue, `d_base`, the month-end the values open
      at, and `pols_new_biz`;
    - the opening state's accessors: `pols_waived_init`, `loan_pp_init`, `pol_val_init` and
      `pols_lapse_init(lag)`, and `pols_on_books`, the lives the count checks scale by;
    - the basis fixed at issue, cells of the names of the three References they replace:
      `prem_int_rate`, `min_guar_rate` and `loan_spread` (§6.2, *Decided* 2);
    - the decrement sum's running totals, `pols_exit_cum` and `pols_reinstate_cum`.
  - Five lower-case References hold the contract's bounds, which `proj_len()` checks:
    `issue_age_min` 15, `issue_age_max` 65 and `omega_age_max` 115, ints, and
    `sum_assured_min` 10,000,000.0 and `sum_assured_max` 1,000,000,000.0. S's
    `prem_int_rate`, `min_guar_rate` and `loan_spread` References are gone, made the cells
    above; every other Reference of S's is kept.
  - `Data` keeps S's four cells, `model_point_table` rewritten (19 rules in turn, reading
    `model_point_table_sec.csv`), `mort_table` and `lapse_table` with new docstrings, and
    adds six: `reinstate_pipeline` (7 rules), `reinstate_pipeline_count` and
    `reinstate_pipeline_last`; `mort_age_first` (5 rules) and `mort_age_last`; and
    `lapse_bases` (2 rules). And two References, `reinstate_pipeline_file` and
    `future_horizon_mth`, 120.
  - The count runs in S's two strands, each one cell a month from `t_entry()`:
    `pols_if_pay(t)` reads the month before first and forms S's exposure of it in S's
    operations, plus the month's 부활 and new business; `pols_waived(t)` likewise from
    `pols_waived_init()`. `pols_if_at(t, "BEF_NB")` is the two strands, `pols_if_init()` at
    `t_entry()`: the paying count, month 0's 부활 and the waived strand. The 부활 of month
    `t` reads the pipeline, lag `12 − t`, while that month is before `t_entry()`, and the
    frame's lapses after; `pols_surr(t)` writes S's twelve-month look-ahead as what it
    reads, `reinstate_rate() pols_lapse(t)`, the same float.
  - The account and the loan are one cell a month from `d_base()`, opening on the columns
    and raising before it; the six EPV recursions are loops in one cell, the monthly ones
    reading the table's annual rate once a policy year; `cum_prem_pp` is a loop from issue
    over the two amounts before and after the 감액, the second read only where a premium
    falls after it, so that no month-end past the frame's last is read.
  - The checks' tolerances scale by `max(pols_on_books(), 1)` (the count's, the decrement
    sum's and the cash flow statement's); the value checks run over the month-ends from
    `d_base()`; every cap keeps its bound second, every floor its value first.
  - Docstrings: the model's, both Spaces' and every cell's on the valuation clock, the
    symbol map naming the 18 new cells, in display columns. Where S's docstrings name
    carriers, the SEC ones cite by tag: `prem_susp_ratio` ("the 89.9% one carrier
    publishes at that suppression factor [S1]", S: 처브라이프's; "a second carrier's
    observation [S4]", S: DB생명's 1종), and `Data`'s mortality rubric ("the sample
    적용위험률 grids one carrier [S2] and a second [S8] print", S: 하나생명 and KDB생명).
    `WholeLife_KR_S` is left as it is.
- *The generated inputs*, by `python tools/gen_sec_points.py WholeLife_KR_SEC`:
  `model_point_table_sec.csv`, 32 rows (the ten twins; twenty-one derived rows, (1, 15),
  (1, 84), (1, 239), (1, 240), (1, 911), (3, 108), (4, 360), (5, 300), (6, 108), (6, 300),
  (6, 871), (7, 120), (7, 240), (8, 83), (8, 85), (9, 240), (10, 12), (10, 30), (10, 179),
  (10, 180) and (10, 191); and (10, 13) issued 13 months on), and
  `reinstate_pipeline_sec.csv`, 60 rows, 12 lags for each of the five rows in force of
  point 10, the 부활's (and the 감액's).
  `--check`: "the generated files are current".
- *The SecSpec* in `kr_sec_support.py`'s product specs: `_whole_life_paying`,
  `_WHOLE_LIFE_STATE`, `_WHOLE_LIFE_BASIS`, `_WHOLE_LIFE_PIPELINE`, `_whole_life_pipeline`,
  `_WHOLE_LIFE_CODED`, `_whole_life_c4_also` and the `"WholeLife_KR_SEC"` entry,
  `state` with `policy_count` from the paying strand, `twin_state` the basis and the state,
  `exempt={"result_pols"}`, the pipeline as its companion, with the long comment in the
  precedent's form.
- *`test_whole_life_kr_sec.py`*, 5,455 lines before the fingerprint, 804 tests, 355 by
  default and 449 more on the full grid: T2 on a core of 21 splices of 385 and T3 on 5
  futures of 31, with `SPLICED_REFS` (inflation 0 alone: every module is a column) and
  eight variants; the rules test, every check of each row asked whole and the month-ends
  each row reads held to its ledgers (`LEDGERS`, *Departures*, 16); the closed-form
  clock; the cold-depth bound over seven chain heads at the longest cover, 1,212 months
  from issue age 15, issued now and 120 months on; the chain-refusal test; T4's
  roll-forward, `result_pols` against S, 2.5 times the count, the strand and the pipeline,
  a trillion policies, and a pipeline and a waived strand at a paying count of 0; T5: 117
  malformed rows, 15 of them the rules' order and 4 a column S reads with `int()` at a
  half, 26 malformed pipelines, 4 of them the order and 1 a lag at a half, the horizon, a
  point past cover, 17 points the contract does not issue, an account off its basis, 4
  short pipelines, a lag the pipeline lacks, 45 Reference domains (44 by default), 60
  References not finite (20 by default), 15 held values not finite (4 by default), the
  interface's edges, 27 unreadable tables and 5 tables at their edges, a read below the
  mortality table, keys written as floats, and every state S reaches on the splice's
  inputs; T6 and the generator's count; the two clocks; acquisition and commissions, the
  premium's end and the cliff on their clocks; the committed rows against S; K14's history:
  the loan balance and a 가산금리 revised, the 금리연동형 account and a declared rate revised,
  the waived strand and an incidence raised, the pipeline and a 부활 rate changed, and the
  basis per point; an event in the valuation month; the schedules fixed at issue; the
  decrement sum's left-to-right totals by `float.hex`; inflation on the valuation clock;
  the mortality and lapse caps binding in both models, each at its bound and one float
  either side, and a NaN at each cap and floor; each check failing a NaN residual at either
  end of its range; the counting-none rows; the guards outside cover; the block; an extract;
  the page's unread columns; the runner, a runner outside a library and at stage E, and the
  block's sum; the docstrings and their RST; the shared tables; the core's reach; and C2.
  Its models are scoped to classes: `TestTheSplice` holds the splice's two, `TestBesideS`
  S as shipped, each closed as its class ends; the committed model is the module's.
- *The rest:*
  - `run_sec.py`, jplib Term's runner, one point or `--block`, ASCII alone, KRW and
    romanized Korean ("jongsin boheom", the surrender forms, the interest bases, "boheom
    nai"), a header line first; for a point in force a line with the account, the loan and
    the strand carried in; at E `--cython` stops with `build_sec_cy.py`'s message that the
    model has no `sample_sec.py`.
  - `model-sec.md`, *In-Force Implementation Notes*, in jplib's sections (no compiled
    section at E), every column with the instant it is measured at, the departures table
    and the tests; `gen_citation_links.py` wrote nothing new on it.
  - The registry entry, directly after `WholeLife_KR_S`, stage `"E"`, with its
    `INPUT_FILES`.
  - The conventions' entries, each comment saying why: no `EXTRA_POINT_ASSERTIONS` (S has
    none; the module holds the strands, the pipeline, the account and the loan); no
    `CHECK_EXEMPTIONS`; not in `CLOSING_POLS_IF` (its `pols_if` is BEF_DECR); no
    `TWIN_FRAME_ENDS` (its frame ends at `end_mth()`, S's); and one `TWIN_FLOORS` entry,
    `check_decrement_sum_resid` at 1e-12, set only where `sum()` compensates, from
    Python 3.12 (*Departures*, 1).
  - The `sec_kr` job's matrix reads `[term_life, immediate_annuity, indemnity_medical,
    whole_life]`, its timing comment naming the module; the job test holds it.
  - krlib's `index.md`: the SEC paragraph's fourth model, and the whole life row naming
    `WholeLife_KR_SEC`.
  - The generated pages: `model-sec.md`'s stub, the product index's toctree and the
    model's three autodoc pages.

**Departures and precisions.**
1. *The decrement sum runs on running totals, not on S's sums* (§6.2's alternative to
   *Decided* 6). S's `check_decrement_sum_resid` re-adds every exit and every 부활 from
   issue at every month with `sum()`, which modelx holds in memory as the square of the
   frame: 318 MiB of S's anchor point's 386, and the default run could not hold the
   splice's points within 4.5 GiB. `pols_exit_cum` and `pols_reinstate_cum` carry the two
   totals from `t_entry()`, one cell a month, added left to right: `sum()`'s bits on
   Python 3.11, where T1 holds the twins to the bit at atol 0; from 3.12, where `sum()`
   compensates, the residual parts from S's by 2.0e-15 at most over the 8,700 months of
   the ten twins, and `TWIN_FLOORS` floors it at 1e-12 there alone. The module holds the
   totals to their left-to-right sums by `float.hex` on every committed point, on any
   Python, without reading the conventions' `SUM_COMPENSATES` (which would make it a
   guarded module of the 3.11 step's).
2. *`pols_if_init()` and `BEF_NB` hold month 0's 부활*: `policy_count` is measured before
   it (*Decided* 5, IncomeTerm's form), and the conventions ask `BEF_DECR == BEF_NB +
   pols_new_biz` and `pols_if(0) == pols_if_init()` on a point in force, so the count
   opening month 0 is the paying count, the 부활 then and the waived strand.
3. *The monthly EPV loops read the annual rate once a policy year* (within *Decided* 7):
   modelx records one dependency a year, not one a month, which over every month-end
   `prosp_val_pp` asks held the square of the frame (129 MiB on the anchor), and the loop
   calls one cell a year, `check_pol_val_prosp` 0.79 s to 0.10 s on the anchor; the floats
   are S's, the twins exact at atol 0.
4. *`cum_prem_pp` is a loop from issue over two amounts*, the premium before the 감액 and
   after it, S's floats in S's order, where S recursed back to issue (57 MiB to 9 on the
   anchor's `result_val`).
5. *`CALL_DEPTH` is 140*, where Term's is 40: on the two loan twins the draw at policy
   month 108 reads the account there before any column has, a forward chain back to issue,
   116 to 119 deep, one cell a month (as jplib's FX whole life, 140).
6. *Guards the rules test and T3 asked for*: `sum_assured_at`, `premium_at_pp` and
   `premium_mth_at_pp` read `sa_factor` at a negative month-end on a future row;
   `lapse_rate` read the policy year outside cover on a bonus point; `result_pols`'s rate
   columns read the rates before issue; and `pols_exit_cum` read `pols_exit_cum(−1)`. Each
   is 0 outside cover now, or based at `t_entry()`; no number moved.
7. *`proj_len()` refuses on every point* the 별표 14 years unless whole and 1 or more, and
   the loading, the 표준해약공제액's rates, the acquisition cost's ratio and tolerance and the
   commission's cap below 0, or its share of the acquisition cost outside 0 to 1, each a
   domain chosen; on their readers `loan_limit` and `lapse_bonus_spike` outside 0 to 1; a
   premium term, a loan or a 감액 past cover; and a 금리확정형 account off its basis
   (*Decided* 1). Held, NaN or an infinity failing a check where it reaches: the expense
   inflation, the three expenses and the renewal commission rate.
8. *`Data`'s rules 15 and 18*: rule 15 is *Decided* 3, refusing `loan_year ≤
   reduce_year` where both modules are on, a loan outstanding at the 감액, which
   `WholeLife_KR_S` nets twice; rule 18 holds the balance to 0 without the loan, at or
   before its draw month, and on a 무해지 point whose draw fell inside its 납입기간 or on
   전기납.
9. *T2's residual floors*: the counts' at 1e-9; those in won at 1e-8 of the cover since
   `0b9194b`, 1e-9 before it, §4's money-residual floor as the orchestrator refined it (17;
   the opening account comes back from the CSV an ulp off); T2 and T3 compare `result_val`
   too, and every value at a month-end from the row's `d_base()`, the month-ends before it
   skipped by the arg map.
10. *S is swept light in the module*: its `check_decrement_sum`, O(T²), is left to the
    conventions' sweep, its residual evaluated at five months; the rules test asks every SEC
    check of each row whole instead.
11. *The trillion test takes 1e12 policies*, where Term's takes 1e6: the cash flow
    statement's tolerance is per policy in won on the cover, 10 won on the anchor, which its
    residual passes from about 1e11 lives; the pipeline-at-0 and strand-at-0 tests take
    1e12 lives for the same reason.
12. *The mortality cap's edge is held at 0.8 × 1.25*: the factor is a column, which pandas'
    default parser reads, and it reads the float below 2.0 as 2.0. The lapse cap's edge on
    the flat basis at 0.25 with the spike a Reference.
13. *The NaN tests replace a formula*: no accepted input makes a cap's or a floor's input
    NaN, `Data` refusing a NaN column or rate.
14. *What does not apply*: the paid-up and extended-term options and the automatic premium
    loan, which the Korean contract writes nowhere; the half-yearly and annual modes; and
    the compiled tests, which come with the C step. The module docstring says why.
15. *The rules settled at `fad3460`*, §4's *Decided at the review of M1* and Term's review
    lessons. `Data` already refused `issue_age`, `prem_term`, `loan_year` and
    `reduce_year` unless whole, by name, before the `2**53` bound, a blank, a text and an
    infinity among them (rule 7), and the pipeline's lag likewise; T5 now holds each at a
    half, `loan_year` 9.5 and `reduce_year` 14.5 beside the issue age's 40.5 and the premium
    term's 20.5, and a lag of 2.5. Each reader of a history column is held by K14: the loan
    test asks the death and the surrender (`LAPSE`) claims net of the loan and
    `result_val`'s loan column; the account test the payable value, the 표준형's past its
    surrender charge, the `LAPSE` claim and `result_val`'s account. The core's reach asks
    the futures for both sexes, both interest bases, 전기납 and a premium term, and the
    mortality table below its first anchor, 20 (variant 17, issued at 15). The model rounds
    nothing, so no rounding at a half applies; it reads no premium table, so no published
    grid's off-grid cell, the mortality table's extrapolated ages aside, which the variant
    reaches.
16. *The rules settled at `2272cd0`*, §4's *Settled by Medical's E step*, in a model that
    keeps its ledgers by the month. The model's state is kept by the policy month-end, not
    the policy year: the account and the loan, `pol_val_base_pp(d)` and `loan_pp(d)`, opened
    at `d_base()` from the columns and raising before it. T2 and T3 compare every month-end
    value from the row's `d_base()`, the month-ends before it skipped by the arg map (9),
    and the rules test now holds the month-ends each row reads (`LEDGERS`): no call of
    either ledger before `d_base()`, and no call of any cell keyed by the policy month, `d`
    or `u`, past the frame's last month-end, `end_mth()`. The probe that preceded it found
    one such read: `cum_prem_pp` read the 감액's factor at `12 reduce_year() + 1`, or on a
    point without a 감액 at `prem_period_mths() + 1`, which is `end_mth() + 1` on 전기납, where
    nothing used the value; it reads the second amount only where a premium falls after the
    감액 now, the same floats, and the fingerprint did not move. The schedules fixed at issue,
    `sa_factor` and `cum_prem_pp`, and the pricing at issue, `epv_death_mth` and
    `annuity_due_mth` at `u = 0`, are read before `d_base()` by design, closed forms of the
    contract's terms and not a ledger. F51 and F52 are the two breaches, each caught by the
    new assertion alone. The rule's second half does not reach the model: its `Data` holds
    no Reference a sum is held to, and the Projection's tolerances, `roll_fwd_tol`,
    `val_tol` and `acq_cost_tolerance`, are refused unless finite on every point already (7,
    §4's *Settled by Term's E step*).

17. *The rule decided at `d3415e7`*, §4's *Decided at the review of M15*, tried at its 1e-13
    of the point's money, and refined by the orchestrator: a money residual's floor sits ten
    times inside the checks' own tolerance and at least ten times above the largest parting
    from S's measured on the full grid. This model's checks hold its won residuals at
    `val_tol`, 1e-7 of the cover, and they part from S's by at most 9.77e-10 of it, so
    `0b9194b` sets their floor at 1e-8 of the cover (`WON_FLOOR`), where it was 1e-9; the
    counts keep the harness's 1e-9. At 1e-13, on the full grid's five tests that read the
    floor (421 cases), 10 failed: nine splices, (1, 84), (2, 84), (3, 84), (4, 192),
    (4, 239), (5, 359), (6, 84), (9, 600) and (9, 840), and the committed rows through row
    12, (1, 84), in 1,227.2 s. On those nine the residuals part from S's by up to 9.77e-10
    of the cover at rtol 0 (`scratchpad/m3w/floor_probe.py`): `check_pol_val_prosp_resid` at
    the terminal month-end, 1,031 on (4, 239), S -0.774 won and SEC -0.725 on a
    50,000,000-won cover, and 5.1e-10 on the 84-month rows. The cause is pandas' default
    parser, the reader of every SEC model, which reads some opening accounts an ulp off
    where the harness's writer has no text it reads exactly, and the account's recursion in
    the terminal year, which divides by 1 - q near 0 and so amplifies that ulp in each
    residual it closes (S's own residual there is 0.72 won). With
    `float_precision="round_trip"` in `Data`'s two readers the same nine rows part by
    nothing; the orchestrator kept the family's reader. A looser floor cannot fail a case
    that passed at a tighter, so the full grid, run at 1e-9, was not run again; the module
    by default and the fingerprint's check were, on `0b9194b`.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed.py` or the same with the children's CPU time beside it (elapsed, CPU,
the children's peak RSS, the 1-minute load at start and end). Other agents' modules ran
throughout, three at a time for most of the gate.
- The module by default, `-m "not cython"`, on `237b69c`: 355 passed and 449 skipped in
  372.4 s, peak 3,567 MiB, load 3.87 to 3.96; on `8e8e9df`, before the last rebase and the
  month-end check, the same tests less it in 239.0 s, peak 3,572 MiB, load 2.6 to 3.5.
  Within 4.5 GiB; the five minutes held at the lighter load and not at the heavier
  (*Carried*).
- The module on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on `237b69c`:
  804 passed in 2,024.6 s (33 min 45 s), CPU 1,562.6 s, peak 4,021 MiB, load 3.75 to 5.12;
  on `9dc148f`, 801 in 1,064.8 s at a lighter load. The rules test on the core alone: 54.8
  s, 1,093 MiB.
- The won floor at 1e-13, §4's *Decided at the review of M15*, tried on `c49ffdf` (the
  three commits on `d3415e7`) over the full grid's five tests that read it: 10 failed and
  411 passed in 1,227.2 s, CPU 944.3 s, peak 3,427 MiB (*Departures*, 17). The nine failing
  splices probed at rtol 0: the largest parting 9.77e-10 of the cover (33.2 s, 1,027 MiB);
  with `float_precision="round_trip"` in `Data`'s two readers, none (33.0 s).
- krlib's suite without the SEC modules, in two runs for memory: without the conventions
  module (`--ignore-glob='*test_*_kr_sec.py'`), 1,751 passed and 9 skipped in 519.1 s, CPU
  476.4 s, peak 3,790 MiB; the conventions module alone, 439 passed and 15 skipped in 634.8
  s, CPU 556.1 s, peak 7,094 MiB, each with 9 GB or more free first. The conventions'
  `WholeLife_KR` cases alone: 66 passed and 2 skipped in 218.2 s, peak 6,967 MiB; on
  `2272cd0`, `WholeLife_KR_S`'s alone, 29 passed and 1 skipped in 59.5 s, peak 3,649 MiB.
  So the twins' comparison, T1, adds about 3.3 GB to the conventions' peak: it sweeps S's
  ten twins whole, S's decrement sum holding the square of each frame, and keeps them all
  (*Decisions*, 6).
- On `0b9194b`, the won floor at 1e-8: the module by default, 355 passed and 449 skipped in
  304.0 s, CPU 303.0 s, peak 3,567 MiB, load 3.00 to 3.50; `gen_sec_fingerprint.py --check
  WholeLife_KR_SEC` "reproduces its fingerprint", 22.3 s. The full grid was not run again:
  it passed every case at 1e-9 (*Departures*, 17).
- On `95eb523`, the tree rebased onto `e65d9fc`: the conventions module, 439 passed and 15
  skipped in 494.6 s, CPU 440.5 s, peak 6,722 MiB, with 10 GB free first;
  `gen_sec_fingerprint.py --check WholeLife_KR_SEC` "reproduces its fingerprint", 21.8 s;
  `check_sec_harness.py` exit 0; `md_lint.py` 0; `gen_scaffolding.py --dry-run` 0 files.
- Twins against S at rtol 0 and atol 0, S swept whole (`scratchpad/m3w/t1full.py`): on
  Python 3.11, 0 mismatches on all ten (121.9 s, 701 MiB); on 3.13, 0 outside
  `check_decrement_sum_resid`, which parts at 7,322 of the 8,700 months by 2e-15 at most,
  under `TWIN_FLOORS`' 1e-12 (102.9 s, 700 MiB).
- Cold depth on a model just read, at the longest cover, 1,212 months from issue age 15,
  every module on: `net_cf` 1,220 deep issued now and 120 months on, its chain 1,211 plus
  9; the count's head plus 6, the waived strand's and the decrement sum's plus 5, the
  account's plus 3, the loan's plus 6 and the exits' total plus 9, each within one cell a
  month plus `CHAIN_OVERHEAD`, 16.
- Generated inputs: `gen_sec_points.py --check WholeLife_KR_SEC` "the generated files are
  current", 10.2 s, 526 MiB. Fingerprint: frozen in 24.7 s, 1,486 MiB, identical to the
  one before the rebase; `--check` "reproduces its fingerprint", 29.5 s, 1,479 MiB.
- Names search: 76 terms from `sources.md` over the five CSVs, the two generated ones among
  them: no hits. With `--extra` (carriers' short names and romanizations, the cited
  products' brand words and option names: 124 terms): no hits. The authored files, model,
  page, runner, tests and the spec's part of the harness, searched for the same 124: none
  but 보험계약대출 and 계약대출이율, the policy loan and its rate, generic words, and FSC,
  the regulator.
- The rest of the gate, on `237b69c`: `check_sec_harness.py` exit 0, uslib's against each
  of the three copies, krlib's with 149 compared and 77 and 29 set aside; `doccheck.py`
  601 pages, 0 warnings or errors; `md_lint.py lifelib/libraries/krlib` 0;
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0 files; `gen_citation_links.py`
  writes nothing new.

**Faults.** 52, each injected into a scratch copy of krlib under the scratch directory, one
at a time, never into the worktree, by `scratchpad/m3w/faults.py`, the module's tests named
for each run there (`-x`, `-m "not cython"`, `-k` the test meant for it), each copy deleted
after. F01 to F50 were first run on the enhancement as it stood before the last two
rebases: 49 failed the test meant for them; F48 passed every test of the module, and the
strand-at-0 test was added, which fails on it. F51 and F52 came with the month-end check.
All 52 were run again on the final tree, `237b69c`, whose files of this step `95eb523` holds
byte for byte, in 1,977 s: each fails, and each the same test as on its first run, F48 the
added one (`faults_final.jsonl`). The test that
failed, by kind:
- *An opening column ignored or misread:* the count opening without month 0's 부활, the
  waived strand's opening, the loan carried, the account recomputed prospectively, the
  pipeline read a month too long (the splice); the pipeline read per paying policy (the
  counting-none rows).
- *The basis per point:* the 예정이율 read as one value for the block (the basis per point);
  the loan's rate without its 가산금리 (K14's loan); the 최저보증이율's floor dropped (the
  splice).
- *A contractual test on the wrong clock:* the 감액, the loan's draw, the 부활's first
  year, the waiver's end, the terminal year's spread and the bonus spike on the valuation
  clock (the splice); renewal commission and the premium's end on it, expense inflation on
  the policy clock, and acquisition on the count at `t = 0`, as S charges it (each clock's
  own test).
- *The clock and the chains:* the policy clock a recursion (the closed-form clock); the
  account's chain two cells a month (cold depth); a refusal formatted in the loan's chain
  cell (the chain-refusal test).
- *Reads the rules forbid:* the surrenders reading the 부활 twelve months ahead, as S
  does; the exits' total based a month before `t_entry()`; the cover in force read at a
  month-end outside cover; the premiums paid reading the 감액's factor past the frame
  (F51) and the account's recursion opened at issue, below the month-end carried (F52),
  each by the month-end check alone (the rules test); the exits' total without the lapses
  (the rules test's checks).
- *The count's checks and their scale:* the cash flow statement's tolerance unscaled (a
  trillion policies); the lives on the books without the pipeline (the pipeline at 0) and
  without the waived strand (F48: no test, the core's trillion test taking a strand a few
  percent of its lives; the strand-at-0 test added); `result_pols` without the new business
  (the roll-forward).
- *Caps, floors and NaN:* the mortality and lapse caps' bounds first and the 표준형 value's
  floor first (the NaN reaching a bound or a floor); the roll-forward check passing a NaN
  and the prospective check starting a month late (each check failing a NaN residual).
- *A refusal removed or misplaced:* the issue age's lower bound off by one (the contract's
  points); a point at the end of cover (past cover); the pipeline's lags unchecked (the
  pipelines the frame does not read whole); the account's basis unchecked (its test); the
  horizon, `Data`'s rule 15, a waived strand without the waiver and a loan carried into its
  draw month (the malformed rows); a pipeline lag past 12 (the malformed pipelines).
- *The guards:* the mortality rate unguarded outside cover and the lapse rate reading the
  policy year there (the guards).
- *The generator:* the paying strand with month `d`'s 부활 in it and the pipeline a lag
  too far (T6).
- *The runner and the docstrings:* the block summed plainly (the block's sum); a cell
  missing from the symbol map (the docstrings).

**Carried into the C step and after.**
- §6.2 *C* as the note has it, and from this step: the ledgers' caches run from `d_base()`
  to `end_mth()`, the rules test holding every call inside; `sa_factor`, `cum_prem_pp`,
  `epv_death_mth` and `annuity_due_mth` are read before `d_base()`, at 1, past the 감액, at
  납입완료 and at 0, so their compiled forms stay closed forms or take a cache from 0.
- The loops in one cell, the six EPV loops and `cum_prem_pp`'s, call cells inside a loop
  (`mort_rate_at_age`, `sa_factor`, `premium_mth_pp`), and the decrement sum's running
  totals add left to right: the compiled forms keep both orders, and `TWIN_FLOORS`' 1e-12
  stays the modelx twins' where `sum()` compensates.
- `CALL_DEPTH` 140 is the modelx sweep's, the account's chain back to issue at the loan's
  draw; the compiled model reads arrays and is not bound by it.
- The chain-refusal test's string-constant half, once the timings and kinds are codes; the
  NaN tests and the counting-none rows replace formulas or tables, which a compiled model
  cannot: the C step keeps them on modelx and holds its compiled refusals and forms
  beside them.
- `run_sec.py --cython` waits for the C step's `sample_sec.py`.
- The default run's time: 239 s at a load of 2.6 to 3.5 and 372 s at 3.9, with three other
  agents' modules running (*Measured*), against KR6's five minutes. The C step's C1 to C6
  and compiled tests add to it. What a cut would cost, read against the machine's hour: the
  cheapest is the domains' default share, 44 of 45 Reference domains and 20 of 60
  References not finite, which the full grid holds whole; then the core splices past 21,
  each a branch the core's reach asks for, which the reach test would refuse to lose.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *The decrement sum on running totals* (§6.2's alternative to *Decided* 6), with
   `TWIN_FLOORS`' 1e-12 on its residual where `sum()` compensates: recommend accepting it.
   S's sums hold the square of the frame in memory, 318 MiB a point, and the module could
   not hold the splice within 4.5 GiB; on 3.11 the twins are exact.
2. *`CALL_DEPTH` 140* (*Departures*, 5): recommend accepting it, as jplib's FX whole life's.
3. *The References' domains refused on every point* (*Departures*, 7), each domain chosen by
   this step where S states none: recommend accepting them, §4's *Settled by Term's E step*
   taken to the domains.
4. *`Data`'s rule 15 as `loan_year <= reduce_year`* where both modules are on (*Decided* 3,
   *Departures*, 8): recommend confirming the reading, the loan drawn strictly after the
   감액, which `WholeLife_KR_S` would net twice otherwise.
5. *The month-keyed form of Medical's ledger rule* (*Departures*, 16): recommend it as the
   form for every later krlib product that keeps a ledger by the month-end, an account or a
   loan; CI's post-CI cohort, Pension's and VA's accounts among them.
6. *The conventions' memory with WholeLife's twins*: the conventions module peaks at 7,094
   MiB, its `WholeLife_KR` cases alone at 6,967 MiB, where `WholeLife_KR_S`'s alone took
   3,649 MiB on `2272cd0` (*Measured*). T1 sweeps S's ten twins whole, S's decrement sum
   holding the square of each frame, 318 MiB a point, and the module-scoped `twin_model`
   keeps every point until the module moves on. Recommend that T1 release each S point
   once its pair is compared, in `test_model_conventions_kr.py`, a shared file beyond this
   step, which would take about 3 GB off the peak for every product after it; until then
   the conventions want 9 GB free, as the gate gave them.
7. *The money-residual floor for this model*, §4's *Decided at the review of M15*
   (*Departures*, 17): 1e-13 of the cover failed ten rows. Recommended: read the opening
   columns exactly, `float_precision="round_trip"` in `Data`'s two readers, which leaves no
   parting on those rows; failing that, keep 1e-9 or raise it to 1e-8 for margin. Decided:
   the family's reader stays, the default parser, as every SEC model's, and §4's rule is
   refined, a money residual's floor ten times inside the checks' own tolerance and at least
   ten times above the largest parting measured on the full grid: Immediate's 1e-13 of the
   premium beside checks at 1e-12, and this model's 1e-8 of the cover beside `val_tol` at
   1e-7 and the 9.77e-10 measured on (4, 239), set in `0b9194b`.

*Decided,* on the builder's seven questions:
1. The decrement sum runs on running totals, with `TWIN_FLOORS`' 1e-12 on its residual where
   `sum()` compensates: S's sums hold the square of the frame, 318 MiB a point.
2. `CALL_DEPTH` is 140, the loan twins' draw reading the account cold, as jplib's FX whole
   life's.
3. The References' domains are refused on every point, §4's *Settled by Term's E step*
   taken to the domains this step chose where S states none.
4. `Data`'s rule 15 refuses `loan_year <= reduce_year`, the loan drawn strictly after the
   감액, which `WholeLife_KR_S` would net twice otherwise.
5. Medical's ledger rule in its month-keyed form binds every later krlib product that keeps
   a ledger by the month-end (§4, *Settled by Medical's E step*, as M9's review sharpened it).
6. T1 releases each S point once its pair is compared, in `test_model_conventions_kr.py`,
   the coordinator's change in a commit of its own after this step.
7. The family's reader stays, and the won residuals' floor is 1e-8 of the cover, ten times
   inside `val_tol` and ten times above the 9.77e-10 measured on (4, 239) (§4, *Decided at
   the review of M15*, as refined; `0b9194b`).

**Review and rework.**
- *The review* (`reviews/M3.md`). A second agent reviewed the four commits as they landed on
  `claude/dreamy-newton-23mpnk`, `ecabaf1` (the copy), `127a8f6` (the E step), `95eb523`
  (the fingerprint) and `0b9194b` (the won residuals' floor at 1e-8 of the cover), and the
  plan's record of them as `3cf1ea3` gives it (§6.2, *Record — M3* with its *Decided* list),
  against the brief, the prompt, the plan (§0, §1, §2, §4 with *Settled by Medical's E step*
  as M9's review sharpened it and *Decided at the review of M15* as refined, §5, §6.2 with
  its note, *Decided* list and *Measurements*, §7, and the three reviews before it), the
  analyst's notes, JPLIB-SEC-PLAN.md §4 whole with §6.3's note and *Record — M3*, and
  CLAUDE.md's two rules, and injected 44 faults into copies of its own.
  - It re-derived every committed column and every pipeline line bit for bit from a
    plain-Python `WholeLife_KR_S` of its own, held the twins to S at rtol 0 and atol 0 in
    all 547,121 values of a sweep wider than T1's (on Python 3.11 none apart; on 3.13 the
    decrement sum's residual alone, by 2.0e-15 at most), restated 137 rows of its own at
    months, on variants and under References the grid does not hold, 7,675,629 values, every
    check True, the worst 5.75e-10 relative, and re-ran the gate, with the record's counts
    and peaks. No number is wrong.
  - Its sixteen findings: four defects in what the model computes or refuses (1 to 4), eight
    gaps in what the tests hold (5 to 12), two in prose (13, 14), one in the record (15) and
    one in the plan (16). Of its 44 faults the ten controls were caught, each by a test
    meant for it; of the 34 aimed at what the reading found unheld, 33 passed every test,
    and the full grid alone caught F19. Of the builder's seven decisions six stood; the
    fourth, rule 15 as `loan_year <= reduce_year`, was wrong by a year (finding 1), and the
    fifth's form, the month-keyed ledger rule, wanted §4's sharper half (finding 10).
- *How each was closed*, in three commits, built on `000584b` and rebased after the pause
  onto `d1ee7aa` (§4's floor rule refined, plan-only), without a conflict, and landed by
  cherry-pick after `062abb1` (Term's C-step rework, Immediate's C step, LTC's E step), the
  `sec_kr` job's timing comment merged keeping both sides, the hashes as landed.
  M3's commits had landed as cherry-picks (`ecabaf1` to `0b9194b`), so the worktree, clean,
  was reset to `000584b` (`git reset --hard`). The rework meets the tip's §4: *Decided at
  the review of M15* as refined and as the review of M9 extended it to every residual a
  check holds, and as `d1ee7aa` refines it (below); and *Settled by Medical's E step* as
  M9's review sharpened it (`d9f4c69`; finding 10). Two formulas move,
  `check_pol_val_prosp_resid` and `omega_age`, and `Data`'s rule 15 and `proj_len()`'s
  domains refuse more; no committed number moves: `gen_sec_points.py --check` and
  `gen_sec_fingerprint.py --check` are clean on the final tree.

  | Finding | Commit |
  |---|---|
  | 1 to 4, the defects, each with the tests that hold its fix | `1890efe` |
  | 5 to 12, the tests, and §4's floors | `41df9db` |
  | 13 and 14, prose, and the job's times | `9b3a280` |
  | 15, the record | this record, below |
  | 16, the plan's | `000584b`, the orchestrator's |

  - *Finding 1* (`1890efe`). The 감액 of policy year `ry` is paid on the unreduced value at
    month-end `12 ry`, and a loan of year `ry + 1` is drawn at the start of policy month
    `12 ry`, off that same value, so `WholeLife_KR_S` lends against the value the reduction
    has just been paid from: 1.60 times what is left at a 감액 of half. `Data`'s rule 15 now
    refuses `loan_year <= reduce_year + 1` where both modules are on, "a point may not draw
    its loan at or before its 감액's anniversary, loan_year at most reduce_year + 1, which
    WholeLife_KR_S nets twice before it and lends against the unreduced value at it", the
    double netting and the over-lend in one rule (§6.2's *Decided* 3 as `000584b` restates
    it). `MALFORMED` gains S point 10 with its loan at year 16, refused; the edges test
    reads its loan at year 17, the first year `Data` accepts after its 감액 at 15: 792 months,
    every check True, `sa_factor(192)` 0.5 and the draw at 192 0.8 of `cv_pp(192)`, the
    reduced value, its balance carried after. `Data`'s and `Projection`'s docstrings, the
    module's and `model-sec.md`'s rules and its paragraph on S's defects say so. No
    committed row or variant holds a loan within a year of its 감액 (the variants' fall 4, 5
    and 12 years after): no number moves.
  - *Finding 2* (`1890efe`). `check_pol_val_prosp_resid` is 0 on every 금리연동형 point,
    `int_basis() == "linked"`, as its docstring said, where S tests the rate,
    `acc_int_rate() != prem_int_rate`, and on a point declared, or floored, at its 예정이율
    computes an identity that holds in S, accruing from issue at that one rate, and not on
    an account carried as history. The departure from S's test is in the cell's docstring
    and `model-sec.md`'s departures table. A new test,
    `test_a_linked_account_declared_at_its_valuation_rate_closes_its_checks`, reads row 26
    (S point 9 at 240) declared at 2.5%, its 예정이율, and declared at 2.0% under a 최저보증이율 of
    2.5%: on each the account accrues at the 예정이율, its retrospective and prospective values
    at 240 stand apart by more than the tolerance, the residual is 0 at every month-end, and
    every check is True; and on the 금리확정형 row 12 the residual is the identity's at every
    month-end of its range, not 0 everywhere, so that a vacuous check fails (F35 below). No
    twin or splice row is 금리연동형 at its 예정이율: no number moves.
  - *Finding 3* (`1890efe`). `omega_age()` takes the least age of rate 1,
    `int(tbl.index[tbl["mort_rate"] >= 1.0].min())`, S's age on any table listed by age.
    `TABLE_EDGES` gains the male rows written in reverse with a rate of 1 at 114: frame 900,
    every number finite and every check True, where S's form reads 115 and its account
    divides by `1 − q` at 0. The departures table names `omega_age`.
  - *Finding 4* (`1890efe`). `proj_len()` refuses `surr_chg_coef`, the int 해약공제계수, unless a
    whole number, 0 or more, "surr_chg_coef must be a whole number, 0 or more, not 20.5", in
    the domains' stretch; `REFERENCE_DOMAINS` accepts 0 and the int 20 and refuses 20.5, the
    float below 0 and the int −1.
  - *Finding 5* (`41df9db`). The edges test reads the menu members no committed point holds,
    a 15-year term (point 4, 1,032 months) and 세납 terms to 60 and to 70 off the year menu
    (point 3 issued at 38 on 22 years, 936 months; point 7 at 45 on 25, 852), each with
    every check True; `MALFORMED` refuses a term of −5 at 65, which `to_age` without its
    `term > 0` would take for 60.
  - *Finding 6* (`41df9db`). `MALFORMED` gains the first float past each edge the review
    found held far off, each read back exactly by pandas' default parser through the
    harness's writer (−5e-324, 5e-324 and the edges below each round-trip): a 감액 below 0, a
    mortality factor below 0, each of the 예정이율, the 최저보증이율, the 가산금리 and the declared rate
    below 0, the waived strand below 0 and above 0 without the waiver, the balance below 0
    and above 0 without the module; and the 전기납 point made 무해지 with a loan at year 10 and a
    balance, refused, S holding it 0 for life. The edges test reads a 감액 of the float below
    1 (row 30, 612 months), a mortality factor of 0 (row 14, 672) and the basis and the
    declared rate at 0 (twin 9, 852), every check True; `NOT_ISSUED` moves `sum_assured_min`
    one float above point 5's cover and `sum_assured_max` one float below point 10's, each
    refused, the twin projecting at the shipped bound; the account test reads the largest
    account within `12 val_tol max(SA, 1)` of the prospective value on row 12, projecting,
    and refuses the float above it, each as the file gives it back. A new test,
    `test_a_no_surrender_value_loan_drawn_at_its_cliff_carries_its_balance`, moves S point
    3's loan, 무해지 on a 20년납, to year 21, its draw at 240, 납입완료, and restates it by the
    generator at 250: `Data` reads its balance, S having lent 0.8 of the full value at 240,
    every check is True and the row continues S from 250 in every cell, as T2 compares a
    row.
  - *Finding 7* (`41df9db`). `REFUSAL_ORDER`, nine rows, and
    `test_the_frame_refuses_in_its_order` hold `proj_len()`'s refusals in their order, each
    row breaking the two stretches either side of a boundary and named by the earlier: the
    References not finite and the contract's bounds (an issue age of 66 under
    `issue_age_max` at −∞); the bounds and the terminal age (66 under `omega_age_max` 114);
    the terminal age and past cover (row 15 at 912 under 114); past cover and the domains
    (row 15 at 912 under `surr_chg_max_years` 0, F18); the domains and a term past cover
    (issued at 90 on 30 years under a loading of −1); a loan past cover and the loan's limit
    (point 6 issued at 107 under a `loan_limit` of 1.5); past cover and the loan's limit
    (the loan point's row 21 at 912 under 1.5, the review's row); the loan's limit and the
    pipeline (row 29 with a loan at year 20 and a lag dropped, under 1.5); and the pipeline
    and the account's basis (row 29's account 1% high and a lag dropped, F20).
    `MALFORMED_PIPE` gains a lag of 13 on point 11, which takes no 부활, named by rule 5
    (F36).
  - *Finding 8* (`41df9db`). `NAN_BOUNDS` holds 14 rows, each now replacing one cell or
    more: the 감액 claim's floor (`cv_pp` NaN, `claims(179, "REDUCTION")` on twin 10), the
    surrender charge cap's residual floor (`surr_chg_pp` NaN), each of the acquisition
    check's two floors alone (`acq_cost_pp` NaN with `comm_init_pp` held at 0, and
    `comm_init_pp` NaN), the surrender charge's run-off (`surr_chg_period_mths` NaN on
    `surr_chg_pp(1)` and `cv_std_pp(1)`), the loan's elected share (`loan_util` NaN on the
    draw at 108 and the balance at 109), the first-year commission's cap (`acq_cost_pp` NaN
    on `comm_init_pp`) and the 금리연동형 rate's floor (`decl_rate` NaN on `acc_int_rate` and
    `acc_int_rate_mth`, twin 9). A new test,
    `test_a_floor_no_accepted_input_reaches_holds_where_it_is_reached`, replaces the loan's
    formula by a balance of ₩1e15: the 감액's claim at 179 on twin 10 and the draw at 108 on
    twin 6, each off a value below it, are 0.0.
  - *Finding 9* (`41df9db`). `_sweep_s` evaluates `prem_gross_calc_pp()` and
    `premium_at_pp(t)` over the frame, so that T2, T3, the committed rows and the
    counting-none rows compare them with S.
  - *Finding 10* (`41df9db`). The rules test holds every cell keyed by the policy month, `d`
    or `u`, the ledgers, the values and the checks' residuals among them, to the month-ends
    from `d_base()` to `end_mth()` (`_month_ends_outside`), but the closed forms of the
    contract's terms read before the books by design, named with the one argument each may
    take there (`BEFORE_THE_BOOKS`: `sa_factor` and `cum_prem_pp` at any month-end,
    `epv_death_mth` and `annuity_due_mth` at `u = 0`), §4's ledger rule as `d9f4c69`
    sharpens it. A new test, `test_the_values_open_at_the_month_end_each_point_carries`, on
    a model read for it, the core's points by default and every committed point on the full
    grid, runs each point's reports and checks: on a point in force `result_val`'s first row
    is month-end `d_base() + 1`'s values and the balance carried, the account and the loan
    hold the columns at `d_base()`, and no month-keyed cell holds a key outside. Decision
    5's form becomes this sharper one.
  - *Finding 11* (`41df9db`). The guard test asks `claims(t, "MATURITY")` and
    `pols_if_at(t, "BEF_NOTHING")` in every month outside cover, each refused, "invalid
    kind" and "invalid timing", before its guard.
  - *Finding 12* (`41df9db`). `MALFORMED` holds the premium term and the loan year at
    `2**53`, each refused by its bound.
  - *§4's floors* (`41df9db`, *Decided at the review of M15* as the review of M9 extended
    it). The splice compared the two count residuals at the harness's 1e-9, above the 1e-10
    to which their checks hold them, `roll_fwd_tol` a life on the books, and the seven in
    won at 1e-8 of the cover. Each residual is now compared with S, and in T4, at a tenth of
    its own check's tolerance on the row (`_check_tolerance`, `_residual_floor`): the
    counts' at 1e-11 a life, the values' at 1e-8 of the cover, as M3's *Decided* 7 had it,
    the prospective account's at 1.2e-7, a tenth of its twelvefold tolerance, and the cash
    flow statement's at 1e-8 of the cover a life. On the full grid, by a plugin over every
    comparison with S (`m3r/partings_plugin.py`), the residuals part from S's by at most
    2.2e-16 of a life in the count's roll-forward and 3.3e-15 in the decrement sum, 2.0e-11
    of the cover in the account's roll-forward (point 9 at 600) and 9.77e-10 in the
    prospective account's ((4, 239), month-end 1,031), and 1.2e-10 won in the cash flow
    statement's, each over a hundred times inside its floor, the other four S's to the bit;
    and in T4 (`m3r/t4_partings.py`) each counted residual parts from 2.5 times its own by
    at most 4.3e-4 of its floor. The comment above `RESIDUALS` states the floors, the
    checks' tolerances and the partings. A new test,
    `test_each_residual_floor_is_a_tenth_of_its_checks_tolerance`, replaces each residual by
    a Reference it sets, on twin 1 counting 1,000 policies, twin 10 at the largest cover and
    the core's points: each check is True at the tolerance `_check_tolerance` gives and
    False one float above it, and each floor is a tenth of it. The conventions'
    `TWIN_FLOORS` takes the twins' decrement sum at 1e-11 where `sum()` compensates, a tenth
    of its check's tolerance on a twin, the parting, 2.0e-15, 5,000 times below it.
  - *Finding 13* (`9b3a280`). `model-sec.md`'s *Two clocks*: "every cell the two models
    share agrees at every argument `WholeLife_KR_S` evaluates in projecting them", as the
    `Projection` docstring and Term's and Medical's pages read.
  - *Finding 14* (`9b3a280`). The page's *Tests* claims what the tests now hold, the ranges
    one float past their edges and every int column's `2**53` bound among them, and names
    the rework's holds; its departures table names the surrender charge's run-off,
    `max(0.0, 1 − d / n_sc)` in S, among the floors written value first; the prospective
    residual's docstring went with finding 2; and the `sec_kr` job's comment gives the final
    tree's times.
  - *Finding 15*, this record, corrected below.
  - *Finding 16*, the plan's, closed by the orchestrator in `000584b`.
- *§4 as `d1ee7aa` refines it.* Both refinements leave the floors as they stand. A tenth of
  each check's tolerance lies at least 123 times above the largest parting the full grid
  measures for its residual, the prospective account's the nearest, and `TWIN_FLOORS`' 1e-11
  5,000 times above the twins' decrement sum, so none takes ten times its parting. And no
  check's tolerance scales with a month's own amounts: each is one figure for the row,
  `roll_fwd_tol` or `val_tol` times the lives on the books at the valuation instant
  (`pols_on_books()`), the cover, or both, so a tenth of it is a tenth of each month's.
- *Corrections to the record* (`records/M3.md`, the plan's *Record — M3*), which this rework
  does not edit:
  - *What exists now*, the test module: "5,448 lines before the fingerprint, 804 tests, 355
    by default and 449 more on the full grid" reads 7,935 lines, 5,990 of them outside the
    fingerprint's generated block, 848 tests, 397 by default and 451 more on the full grid;
    "117 malformed rows, 15 of them the rules' order" reads 132, 17 of them the rules'
    order, one for each pair of rules 2 to 19, as the review counted the 117's; "26
    malformed pipelines, 4 of them the order and 1 a lag at a half" reads 27, 5 of them the
    order; "17 points the contract does not issue" reads 19; "45 Reference domains (44 by
    default)" reads 47 (45); "5 tables at their edges" reads 6; "a NaN at each cap and
    floor" reads "a NaN at each cap and floor written value first, 14 rows, each term of a
    sum alone, and the two floors no accepted input reaches held where a test reaches them";
    and it gains the refusals' order, the floors' test, the values' first month-end, the
    금리연동형 point at its 예정이율 and the 무해지 loan at 납입완료.
  - *Departures and precisions*: 8 reads "rule 15 is *Decided* 3, refusing
    `loan_year ≤ reduce_year + 1` where both modules are on, a loan outstanding at the 감액 or
    drawn at its anniversary, which `WholeLife_KR_S` nets twice before it and lends against
    the unreduced value at it" (finding 1); 9 reads "the residuals each at a tenth of its
    check's tolerance, the counts' 1e-11 a life, the values' 1e-8 of the cover, the
    prospective account's 1.2e-7 and the cash flow statement's 1e-8 a life" (§4's floors);
    16 reads "no cell keyed by the policy month is read before `d_base()`, the checks'
    residuals and the values among them, but the closed forms of the contract's terms named
    in `BEFORE_THE_BOOKS`" (finding 10); and two more: "18. *`check_pol_val_prosp_resid` is
    0 on every 금리연동형 point*, where S's rate test computes it on a point declared at its 예정이율
    (finding 2)"; "19. *`omega_age` is the least age of rate 1*, whatever the order of the
    table's rows (finding 3)".
  - *Measured* and *Carried*: "the five minutes held at the lighter load and not at the
    heavier" and "239 s at a load of 2.6 to 3.5" read: the 239.0 s were `8e8e9df`'s, before
    the last rebase and the month-end check; on the landed tree the default run took 303.0 s
    of CPU (304.0 s wall, `0b9194b`) and 310.1 s in the review, past KR6's five minutes at
    any load. On the final tree it takes 337.0 s of CPU (345.4 s wall, 397 passed and 451
    skipped), 37 s past KR6's five minutes, 0.094 of the machine's hour; the full grid
    1,516.7 s of CPU (1,977.7 s wall), 0.42 of it. The next cut, costed from this run's
    `--durations=60` and from O03's selection below, the domains' test alone: the domains'
    default share, 45 of its 47 cases, takes 57.9 s, its 15 accepted edges about 31 s of it
    at 2 s each, each reading both models and comparing the twin with S under the edge, and
    its 30 refusals the rest at about 0.9 s; past the shared fixtures' setup (39.8 s, the
    first test to read them), the dearest call is the runner's block, 23.5 s. The accepted
    edges moved to the full grid, which asks every value, bring the run to about 306 s; with
    the runner's block, to about 282 s, within the five minutes; the domains' whole share
    instead, to about 279 s, the default run then refusing no Reference outside its domain
    (*Decisions*, 2).
  - *What exists now*, the splice grid, says where it departs from §6.2's *Splice months*:
    §6.2 names variants 101 to 106 and copies 201 to 210, each S point with every
    zero-shipped module on; the module holds eight variants, 11 to 18, which put several
    modules together on four of S's points (3, 4, 5 and 8: variants 13, 12, 11 and 15) and
    on none of the other six, and none is §6.2's 102, a female issued at 15 (no projection
    of the module reads the female table below 30); §6.2's mid-frame months 300, 500 and 700
    and point 6's 870 to 872 are not in `SPLICE_MTHS` (600 is, and (6, 871) is a committed
    row, compared on the full grid alone); and its future rows at 13 and 120 months on are
    two of the 31 futures, not each point's. The cut stands on the core's reach test,
    `test_the_core_grid_reaches_every_branch`, which holds that the core reaches every
    branch, opening-state column, kind of valuation month and side of every `min` and `max`
    the full grid reaches, and not what the full grid leaves out; the review's 137 rows of
    its own, at the months and on the variants the grid lacks, continue S in every value.
  - *Decisions asked of the orchestrator*, 4: decided as `000584b` restates §6.2's *Decided*
    3 (finding 1); 5: its form takes §4's sharper half, every month-keyed cell held from
    `d_base()` (finding 10).
- *The rework's faults*, 43, each injected into a copy of its own (`m3r/faults/faults.py`, a
  copy of the review's runner, `scratchpad/review/M3/faults.py`, pointed at
  `m3r/faults/base`; hard links but for the file it edits, which is unlinked and written
  afresh), never into the worktree, and run against the tests the rework adds or widens to
  hold it by `-k` on the default selection, without `-x`, so that every such test failing is
  listed: the review's thirty-three missed and F19, which its full grid alone caught, as it
  wrote them but F17, whose rule the rework takes; F35, a control of the review's on the
  cell finding 2 moves, adapted; and eight of the rework's own. All 43 were caught, each by
  a test meant for it; the times are pytest's, without the wait for a slot:
  - *Adapted.* F17 wrote the review's fix, rule 15 a year wider, which is the rework's rule;
    its fault is the rule the review found, a year short again. F35 read S's rate test with
    the cell uncalled, which made the residual 0 on every point; the rework's test is the
    basis, so its fault is that residual, 0 on every basis, the check vacuous.
  - *The light ones*, each under a memory cap of 1.9 GB (`capped.py`, no slot), on
    `m3r/faults/base` as it stood before the pause, the tree of `41df9db` but the floors'
    comment, the module and the model as the final tree holds them:
    - F04, `to_age`'s `term > 0` dropped: `MALFORMED`'s premium term of −5 at 65, 4 s;
    - F09, the waived strand accepted 1e-12 below 0: its float below 0, 3 s;
    - F10, the balance accepted 1e-9 below 0: its float below 0, 4 s;
    - F11, a strand up to 1e-9 accepted without the waiver: its float above 0, 3 s;
    - F12, a balance up to a millionth of a won accepted without the module: its float above
      0, 3 s;
    - F13, the cover's bounds given half a won: `NOT_ISSUED`'s two floats, one below the
      minimum raised past point 5's cover and one above the maximum lowered past point 10's,
      8 s;
    - F15, rule 18 reading a 무해지 draw at 납입완료 as inside the 납입기간: the cliff test, the loan
      at year 21 refused, 10 s;
    - F16, rule 18 without the 전기납 point (`term == 0` dropped): `MALFORMED`'s 무해지 전기납 loan,
      4 s;
    - F17, rule 15 a year short, the review's rule: `MALFORMED`'s loan at the 감액's
      anniversary, 3 s;
    - F18, the past-cover refusal after the domains: the order row of the two, named by the
      domain's, 2 s;
    - F19, the issue age refused before the References not finite: the order row of the two,
      2 s, on the default selection, where the review's full grid alone caught it;
    - F20, the account's basis refused before the pipeline: the order row of the two, 2 s;
    - F21 to F24, F37 to F39, each floor or cap written bound first: `NAN_BOUNDS`' row for
      it, F23 its two, "loses a NaN", 3 to 4 s each;
    - F25 and F26, the 감액 claim's floor and the draw's removed: the floor test, the claim or
      the draw negative off a value below the balance, 1 s each;
    - F36, the pipeline's rules 5 and 6 swapped: `MALFORMED_PIPE`'s lag of 13 on point 11,
      named by rule 6, not 5, 5 s;
    - O02, `omega_age` the first rate of 1 in the file's order, as S reads it:
      `TABLE_EDGES`' male rows out of order, 115 read, 9 s;
    - O06, the loan roll-forward's check at twice `val_tol`: the floors' test, the check
      True one float past its tolerance and the floor a twentieth, 1 s.
  - *The heavy ones*, each pytest in its own `heavy.sh` call, on `m3r/faults/base` rebuilt
    from `7b712d9`, the final tree but the job's comment:
    - F01, the 15-year 납입기간 dropped from the menu: the edges test, point 4 on a 15-year term
      refused, 51 s;
    - F02 and F03, the 세납 terms to 60 and to 70 dropped: the edges test, point 3 issued at
      38 on 22 years or point 7 at 45 on 25 refused, 57 s and 37 s;
    - F05, the 감액 accepted 1e-12 below 0: `MALFORMED`'s float below 0, 54 s;
    - F06, the 감액 refused from 1 − 1e-9: the edges test, row 30 at the float below 1
      refused, 45 s;
    - F07, the mortality factor accepted 1e-12 below 0: its float below 0, 65 s;
    - F08, the basis rates and the declared rate accepted 1e-12 below 0: the four floats
      below 0, the 예정이율, the 최저보증이율, the 가산금리 and the declared rate, 57 s;
    - F14, the 금리확정형 account held with 1,000 won of slack: the account test, the float above
      its tolerance accepted, 55 s;
    - F27, `premium_at_pp` read at the month-end opening the month: five core splices and
      two futures, (10, 12) first, which now compare the cell with S's (finding 9), 80 s;
    - F28, `prem_gross_calc_pp` on the 20-year net premium: twelve core splices and futures,
      (8, 83) first, the same, 67 s;
    - F33, `check_surr_chg_cap` over the month-ends from issue: the rules test, the residual
      read before `d_base()` (finding 10), and the month-end test, 49 s;
    - F35, as adapted: the linked test, row 12's residual 0 where the identity is not, 43 s;
    - F40, claims' unknown kind refused in cover alone: the guard test,
      `claims(t, "MATURITY")` outside cover returning its guard's 0 (finding 11), 30 s.
  - *The rework's own eight*, each at a change of the rework or a hold it adds:
    - O01, the prospective check back to S's rate test, on the 금리연동형 account: the linked
      test, row 26 declared at its 예정이율, its account carried as history measured against the
      prospective value and the check False (finding 2), 48 s;
    - O02 and O06, above;
    - O03, `surr_chg_coef`'s wholeness dropped: the domains' 20.5, accepted (finding 4),
      58 s;
    - O04, the count's residual 5e-11 off, inside its check's 1e-10: every core splice and
      future, 26, at the floor of 1e-11 (§4's floors), 70 s;
    - O05, the surrender charge cap's residual 5e-8 of the cover off, inside `val_tol`: the
      same 26 at 1e-8 of the cover, 72 s;
    - O07, `check_cv_cliff` over the month-ends from issue, before `d_base()`: the rules
      test and the month-end test, the residual read before the books (finding 10), 42 s;
    - O08, `premium_at_pp` unscaled by the 감액, the issue premium: eight core splices and two
      futures, (10, 12) first, the cell now compared with S's (finding 9), 74 s.
- *The gate on `9b3a280`*, on the shared 4-CPU Linux machine, Python 3.13.18, each run alone
  of this agent's heavy runs, five other agents' beside them, loads 0.8 to 4.4, `free -g`
  checked first, the heavy runs each in its own `heavy.sh` call
  (`scratchpad/bin/timed_cpu.py`, elapsed, CPU, the children's peak RSS and the load at
  start and end):
  - the module by default, `-m "not cython"`, on `7b712d9`, the final tree but the job's
    comment: 397 passed and 451 skipped (M3's 355 and 449; the 42 more are `MALFORMED`'s 15,
    `NOT_ISSUED`'s 2, `REFUSAL_ORDER`'s 9, `NAN_BOUNDS`' 8, `MALFORMED_PIPE`'s 1,
    `TABLE_EDGES`' 1, the domains' 1 and the five new tests' core cases) in 345.4 s wall and
    337.0 s CPU, peak 3,576 MiB, load 3.24 to 4.18: within 4.5 GiB, and 37 s of CPU past
    KR6's five minutes (*Corrections*, *Measured*; *Decisions*, 2);
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on the same tree but the
    floors' comment, which then held a placeholder for the partings this run measured: 848
    passed (M3's 804) in 1,977.7 s wall and 1,516.7 s CPU, peak 4,030 MiB, load 0.79 to
    3.39; a first run, cut at 97% by the container's restart, had failed nothing;
  - krlib's whole suite, once, the rework changing the conventions and the workflow
    (`heavy.sh --big`): krlib's tests without the SEC modules
    (`--ignore-glob='*test_*_kr_sec.py'`, `-m "not cython"`), in one process holding both of
    `heavy.sh`'s big slots, 11 GB available at its start: 2,278 passed, 17 skipped and 4
    deselected as compiled, in 1,671.6 s wall and 1,665.2 s CPU, peak 7,149 MiB, load 2.02
    to 2.13, the conventions' cases of every registered model, `WholeLife_KR_SEC`'s twins at
    the new `TWIN_FLOORS` among them, and the `sec_kr` job's wiring test;
  - the compiled conventions, `-m "not cython"`: 38 passed, the three compiled tests
    deselected, in 11.7 s, peak 474 MiB;
  - `gen_sec_points.py --check WholeLife_KR_SEC`: "the generated files are current", 8.3 s,
    527 MiB; `gen_sec_fingerprint.py --check WholeLife_KR_SEC`: "reproduces its
    fingerprint", 29.9 s, 1,479 MiB; no committed number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 47 set
    aside, uklib's 149, 77 and 76, and jplib's 149, 77 and 91;
  - `doccheck.py`: 609 pages, 0 warnings or errors, in 275.5 s, CPU 273.1 s, peak 1,784 MiB;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files, the rework adding no
    cell; `md_lint.py lifelib/libraries/krlib`: 0;
  - the twins against S at rtol 0 and atol 0, S swept whole (`m3w/t1full.py`): on 3.13,
    7,322 partings, every one the decrement sum's residual, at most 2.0e-15, under
    `TWIN_FLOORS`' 1e-11; on 3.11, none;
  - the names search: no CSV changed (`d1ee7aa..9b3a280`); `names_search.py` over the
    product's five CSVs, 76 terms of `sources.md` and 124 with `--extra`, no hit; the 124,
    NFKC-normalised and casefolded, in the 787 lines the three commits add: none.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *The prospective account's floor at a tenth of its twelvefold tolerance,* 1.2e-7 of the
     cover, where M3's *Decided* 7 had it at 1e-8 with the other values: §4's rule as
     extended takes each residual's own check, and the parting, 9.77e-10, is 123 times
     inside it. A floor that high cannot see a prospective residual zeroed where S's rounds
     below it, so the linked test holds the 금리확정형 residual to the identity on row 12 (F35 as
     adapted). Recommend keeping it.
  2. *The default run's time,* 337.0 s of CPU, 37 s past KR6's five minutes, the rework's 42
     new cases among it. Recommend the cut costed under *Corrections*: the domains' 15
     accepted edges and the runner's block moved to the full grid, which holds both whole,
     about 55 s, the run then about 282 s; the domains' refusals, 0.9 s each, stay in the
     default run, which should refuse each Reference outside its domain (T5).
  3. *The rework's faults run against the tests that hold each* (`REWORK_K`), not the
     review's whole selection beside them (`REVIEW_K` keeps it): each is caught by a test
     meant for it, which is what the review's form asks. Recommend accepting it.
- *Landed* (`1890efe`, `41df9db`, `9b3a280`), the coordinator's checks on the branch's tip:
  `gen_sec_points.py --check` current; `gen_sec_fingerprint.py --check`, "WholeLife_KR_SEC
  reproduces its fingerprint"; `check_sec_harness.py`, exit 0; the conventions' cases of the
  three models whose floors the merge met, `WholeLife_KR_SEC`, `Term_KR_SEC` and
  `Immediate_KR_SEC`, 110 passed and 4 skipped in 372 s, peak 2,989 MiB.
- *The builder's gate on the landed tree.* After the landing the builder rebased its three
  commits onto `062abb1` itself (`b61147c`, `e39c7b7`, `ffcaa53`), a tree that differs from
  the landed one by the `sec_kr` comment's line breaks alone, and ran its final gate there:
  the module by default, 397 passed and 451 skipped in 460.7 s of CPU at a load of 6 to 7;
  the full grid, 848 passed, every residual's parting from S's the same to the bit;
  krlib's whole suite once with `--big`, 2,325 passed, 18 skipped and 7 deselected, peak
  6,976 MiB (a first attempt killed by the kernel beside another agent's runaway); the
  compiled conventions 47; both `--check`s clean; `check_sec_harness.py` exit 0;
  `doccheck.py` 613 pages, 0 warnings.
- *Decided*, on the rework's three questions: the prospective account's floor stays at a
  tenth of its own check's tolerance, 1.2e-7 of the cover, the linked test holding the
  금리확정형 residual to the identity; the default run keeps its 337 s, 37 past KR6, a recorded
  departure like Cancer's, CI's and LTC's, the costed cut (the domains' accepted edges and
  the runner's block to the full grid, about 55 s) the first taken if a CI leg grows; and
  the rework's faults stand against the tests that hold each (`REWORK_K`).

### 6.3 Critical illness (CI보험) — `CI_KR_SEC` (E: L, C: M)

*Today:* the policy clock from issue, monthly: `t = 0` is the first policy month, the frame
`0 .. proj_len() − 1`, `proj_len() = 12 (ω − x + 1)` with ω = 110, the shipped table's first
age at which `q = 1`, for both sexes. The terminal year is projected: `mort_rate_mth(t)` spreads
its certain death as `1 / (12 − t mod 12)`, so `pols_if(T) = 0`. A second index, the month-end
`0 .. proj_len()`, carries the contract's values (`pol_val_pp`, `cum_prem_pp`,
`base_benefit_pp`, `surr_chg_pp`, `cv_std_pp`, `cv_pp`, `cv_pp_ci`, the loan room and draw) and
the post-CI cohort label `s`, the month-end at which an acceleration was paid (`t + 1` for a
claim in month `t`), negative (`−(t + 1)`) for a first-year 감액 claim. All nine points are new
business, projected from issue: 852 months on three (1, 2, 3), 912 (4), 1,152 (5, issue age 15,
the longest cover the contract admits), 612 (6), 792 (7), 732 (8) and 972 (9). Every point opens
at `t = 0` with `pols_if(0) = pols_if_init() = 1.0`, read from the table's `pols_if_init` column
(line 401), so M0's count item is already met. S has no in-force mechanism: no
`duration_inforce`, no `proj_start()`, no `*_init` column but the count.

In its place, a scratch E prototype (a copy of S with 47 cells added on the valuation clock,
every chain re-based at `t_entry()`, S's closed forms read at the policy month
`duration_mth(t)` and the month-end `duration_mth(t) + 1`) restated S's nine points at 272
in-force months and four future ones beside the nine twins, and 17 variant points at 274
in-force months, four future ones and 17 twins. Carrying the pre-CI count, the waived share, the
loan and the cohort companion below, it reproduced S from the restated month on every count,
cash flow, value and residual: the twins and future rows bit for bit, the in-force rows to
1.6e-13 relative (9.8e-15 but on `net_cf`), the residual cells within 1.6e-10 absolute. Two
cells part from S by design (*the bounds*, below), and one variant meets an S defect (*S's own
defects*). Each state dropped still closes every check S has, restated in the prototype.
Without the post-CI cohorts, the anchor restated at 240 opens with 15.8 % fewer policies in
force and pays 21.4 % less in post-CI death claims over its frame. Without the
waived share, point 9 at 239 collects 1.00 % more premium. Without the loan, point 7 restated
after its draw pays its deaths 27 % to 87 % high over the frame. And S recomputes from today's
References two things the contract fixed in the past, the nominal residual each cohort was
paid at its claim and the loan's accrual (K14), and holds the 예정이율 that fixes the account
as one Reference for the block (K17).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: at the month-end `d`, before month `d`'s events.
- `policy_count` (a): the **pre-CI** count, S's `pols_if_pre(d)`, not the total. The harness's
  default, `s_proj.pols_if(d)`, is pre-CI plus post-CI here, so the spec's `state` sets it. A
  post-CI policy is a stock of its own beside it (KRLIB §9 item 13): an extract groups
  policies by state, and a point of claimants alone has a pre-CI count of 0 and cohorts that
  hold lives.
- `waived_frac_init` (a): the 장해 50%+ waived share of the pre-CI count, S's
  `pols_waived(d) / pols_if_pre(d)`, 0 at `d = 0` and where the count is 0. Only
  `pols_if_pay(t)` reads the waived count, and only while `duration_mth(t) < 12m`; S rolls it
  on past 납입완료, and E carries it there too so that its cell stays S's. A share, so T4 leaves
  it alone.
- `loan_pp_init` (a), history at `i_loan` (b): the 보험계약대출 balance per policy at the
  valuation instant, interest accrued to it, before any draw there: S's `loan_pp(d − 1)`, 0 for
  `d <= 1`. S writes `L(t) = (L(t − 1) + Δ(t))(1 + j_L)`, the balance a month's benefits are
  netted by, so `L(d − 1)` is the balance at the month-end `d`. A draw falling at the
  valuation date (`d = 12 × pol_loan_year`) is month 0's event, at today's room and rate, as
  jplib's anniversary rule has it; a draw before it is in the column. One balance per policy,
  pre-CI and post-CI alike: S draws `pol_loan_util × loan_avail_pp(12y)`, the **pre-CI**
  (suppressed) room, on every policy then in force and nets it off both strands' benefits.
  S compounds it from the draw at today's `i_loan` (예정이율 + 1.5 %), which a 금리연동형 loan
  or a revised rate would not have: carried at a 6 % history, point 7's balance entering
  month 240 is 1.165 times S's at 4 %, and 1.562 times entering 425 (*K14*, below).
- **The post-CI cohorts** (c), the crux: a companion `ci_cohort_sec.csv`, keyed
  `(point_id, s)`, `s` S's label, the month-end of the claim's payment, one row per cohort
  holding lives at the instant, in S's order (the reduced labels, then the full ones). Each
  row holds `pols_if_ci_init`, S's `pols_if_ci_at(d, s)`, a count (a stock beside
  `policy_count`, which T4 scales), and `resid_nominal_pp_init`, S's `resid_nominal_pp(s)`:
  `r B(s)`, or `(1 − a f) B(|s|)` on a reduced label, 「지급사유 발생 당시의 기본보험금」 fixed
  at the claim, history S recomputes from today's References (b). The residual death benefit
  `max(r B(s), c V(k + 1))` reads its limbs on two clocks: the nominal at the claim's
  month-end `s`, carried, and the floor at the death's month-end, a closed form. **S keys a
  cohort by the month-end of its payment, not by a policy year** (the docstring's "indexed by the month it
  accelerated in"; krlib's `index.md` and the S module's docstring still say policy year, from
  the annual-step model): twelve cohorts of a year carry twelve nominals wherever `B` is the
  premiums paid or `c V`, as on variant 104, so a policy-year key would merge different
  amounts. The point's duration decides the length: labels `1 .. min(d, n_CI)` and
  `−1 .. −min(d, 12)` with lives, at most `12 (100 − x) + 12` = 1,032 rows at issue age 15
  (CI cover ends at the 100세 계약해당일, so no label past `n_CI` holds lives). The shipped
  rows reach 730 on the anchor at 720 and 1,030 on point 5 at 1,020; the generator writes no
  row for a cohort S holds at 0, so a row restated after the post-CI cohort has died out
  (month 744 on the anchor, below) has none. Every shipped cohort's nominal is `r SA` or
  `(1 − a f) SA` (two distinct values a row) but point 9's, whose labels 806 to 840 carry
  `r × 1.10 V(s)`, 37 distinct at 840; variant 104 (premiums paid binding `B` from month-end 61)
  carries a nominal per label from 61 to 120, its 납입완료.
- **Not state, and why** (d). The account is S's one closed form, `V(k) = A0(k) − P^m ä(k)` on
  the pricing basis, read at the month-end by both strands (`κ W` pre-CI, the full `W`, the
  105 % floor `c V` and `B` post-CI): **no account per strand**, and no column — the prototype
  carried none and matched. The 저해지 suppression's two exits need none either: 납입완료 is
  `κ(k)`'s step at `12m`, and a CI claim moves the policy to the strand paid the full `W`.
  Nor are `cum_prem_pp` (`G^m min(k, 12m)`, waived premiums counted
  as paid), `B`, `SC`, `W`, `CV`, `CV'`, `κ`, `P^m` (solved at issue from the basis), the
  first-year reduced share, the 90-day wait, a draw after the valuation date, or `ci_surv`,
  which E bases at `t_entry()`: S's survival from issue is a normalisation that the closed
  form `entrants × ci_surv(t) / ci_surv(|s|)` divides out, and T2 compares the ratio
  (9.8e-15). No share of the issued cohort is read (no selective lapse), so no
  `cohort_frac_init`; no premium history (the premium is level and a column).
- **The bounds** `resid_nom_min_pp` and `resid_nom_max_pp` are not state. They choose among
  three exact forms of the payable post-CI residual (the nominal total, the floor times the
  count, the cohort loop) and of `"DEATH_CI"` under a loan, so they move no number past
  rounding. S takes them over every label formed (a full label with no entrants included, a
  reduced label only where its share is above 0); E over the cohorts the companion carries and
  those formed since, by S's rule. They part on 39 of the 272 shipped rows and 25 of the 274
  variant rows, and on no other cell: every row restated in the terminal year, its companion
  empty (S's bounds `r SA` and `(1 − a f) SA` against E's 0), and point 4's first year under
  `first_year_scope = all` (labels 1 to 12 hold no lives; E's least nominal 30,000,000 against
  S's 9,999,999.999999998).
- **K14 and K17.** Under S's References the companion's nominal equals `resid_nominal_pp(s)` to
  the bit, and the loan's history equals S's, so T2 cannot see either column: each takes a test
  with a column that departs. Carried at 90 % (as a 중도인출 before the claim would leave it, an
  argument of the 기본보험금 S holds at 0 [S1 별표1 주7]), the anchor at 13 pays 10.0 % less in
  post-CI death claims in month 0, falling as today's cohorts join and the floor takes over;
  point 4 at 98, 2.2 %. Carried from a 6 % loan history, point 7 at 240 pays 4.8 % less on its
  deaths over the frame, 32.5 % less in a month, and at 425 21.7 % less. And the basis (K17):
  `prem_int_rate`, 2.50 %, fixes `P^m` and so `V`, `B`, both floors, every surrender value and
  the floor's crossing, and is a model-wide Reference. [S3]'s 2011 vintage is at 4.0 % and the
  2021–2025 documents span 2.25–2.75 % (`disc_factor()`'s docstring): at 2.25 % the anchor's
  `V(240)` is 3.86 % higher and the crossing moves from month-end 79 to 75, at 4.0 % `V(240)`
  is 19.3 % lower, the crossing at 101 and `net_cf` 8.25 % less negative. `i_loan` is the
  예정이율 plus 1.5 % and moves with it. `mort_ci_factor` is both the pricing basis of `A1` and
  the projection's post-CI lever, so a best-estimate change to post-CI mortality moves the
  contractual account.

*E — rebase* (R1a): 107 sites in 50 cells read a policy month, or a month-end from issue, as
`t`, and three of the cells recurse backward to the frame's end.
- *Frame* (9 sites): `proj_len()`'s `12 proj_years()`; `t >= proj_len()` in `epv_resid`,
  `epv_ben`, `pols_if_pre`, `pols_waived`, `pols_ci_in` and `pols_if`; `t > proj_len()` in
  `pols_if_ci_at` and `pols_if_ci`. E's frame is S's from issue less `duration_mth_init()`.
- *Clock* (23): `policy_year`'s and `age`'s `t // 12`; the terminal-year `t % 12` in
  `mort_rate_base_mth`, `mort_rate_mth`, `mort_rate_ci_base_mth` and `mort_rate_ci_mth` (the
  last two also where a capped post-CI rate of 1 binds, below); `ci_wait_factor_mth`'s
  `(t + 1) × 365/12`; `ci_reduced_share`'s `t >= 12`; the premium term in `waiver_rate`,
  `pols_if_pay`, `cv_mult`, `annuity_due` and `check_pol_val_roll_fwd_resid`;
  `cum_prem_pp`'s `min(t, 12m)`; `surr_chg_pp`'s `t >= n` and `n − t`; the CI cover's end in
  `ci_wait_share`, `ci_rate_base` and `ci_rate_mth_base`; `pol_loan_draw`'s `12 pol_loan_year`;
  `commissions`' `12 <= t < 12m`; `check_resid_floor_resid`'s anniversary `t % 12 == 0`; and
  `lapse_rate_ult`'s `lapse_rate_base(prem_period_mths())`, a schedule read at a policy month
  passed as `t`.
- *Bases* (30): `t < 0` in 14 cells, `t <= 0` in eight (`pol_val_pp`, `loan_pp`, `ci_surv`,
  `pols_if_ci_at`, `pols_if_ci` and the three nominal running cells), `t == 0` in
  `pols_if_pre` and `pols_waived`, and `t == 1`, `t > 1` and `t <= 12` in `resid_nom_min_pp`
  and `resid_nom_max_pp`.
- *Labels* (16): `ci_cohort_ids`' two ranges from issue; `pols_ci_in`'s `s == t + 1` and
  `s != −(t + 1)`; `ci_cohort_entrants`' `|s| − 1`; `pols_if_ci_at`'s `|s| > t` and
  `ci_surv(|s|)`; the nominal bounds' `resid_nominal_pp(t)`, `(−t)` and `ci_reduced_share(t −
  1)`; `resid_nom_total_pp`'s `(t, −t)`; `claims("CI")`'s and `check_accel_complement_resid`'s
  `(t + 1, −(t + 1))`.
- *Month-end reads* (18): `claims`' `B(t + 1)`, `V(t + 1)`, `resid_db_pp(t + 1, s)`,
  `CV(t + 1)` and `CV'(t + 1)`; `resid_db_total_pp`'s two; `check_resid_floor_resid`'s two;
  `check_loan_roll_fwd_resid`'s `Δ(t + 1)`; and `result_val()`'s eight.
- *Issue* (8): `prem_net_level_mth_pp()`'s `epv_ben(0)` and `annuity_due(0)`; acquisition and
  the initial commission at `t == 0` on `pols_if(0)` (four); `check_decrement_sum_resid`'s
  `pols_if(0)` and `range(t + 1)`.
- *Counts* (3): `pols_if_at(t, "AFT_DECR")`'s `pols_if(t + 1)`, and the two roll-forwards'
  `pols_if(t + 1)` and `pols_if_pre(t + 1)`, which would hold month `t + 1`'s new business.
- *Backward recursions*: `epv_resid`, `epv_ben` and `annuity_due` read `t + 1` to the frame's
  end (R2).

34 of the sites, in 23 cells, sit in functions of the policy month alone: `policy_year`,
`age`, the monthly rates and their pricing bases, the wait, the reduced share, the waiver,
`lapse_rate_ult`, the three pricing recursions and `P^m`, `pol_val_pp`, `cum_prem_pp`,
`surr_chg_pp`, `cv_mult`, the draw and the pricing check. `P^m` is solved at issue, policy month
0, which an in-force point reaches only before `t_entry()`, so those cells keep S's key, the
policy month or month-end, as jplib's WholeLife keeps `prosp_val_pp(d)` and `cv_at_m(u)`, and
their callers read `duration_mth(t)` and `duration_mth(t) + 1`. The prototype did exactly
that, and rewrote the other 73 sites, in 27 cells, on `t`. Before issue a future row reads
nothing: every E chain is 0 before `t_entry()`, and S's own `t < 0` guards are met only at
negative policy months, which no E cell passes. The label cells take negative arguments (R1);
E keys a cohort by its positive month-end and a reduced flag, and T1 maps S's `−u` to
`(u, reduced)` (*C*). `check_decrement_sum_resid`'s cumulative restarts at `t_entry()`, IP's
form, the identity restated on the count on the books.

*E — inputs, counts and caps.* On the valuation clock (D7): expense inflation, S's
`(1 + π)^(t // 12)` from issue, becomes `(1 + π)^(t // 12)` on `t`, 0 in the splice; `i_loan`,
from the valuation date. No discount, rate, FX or index path. On the policy clock: mortality and
the five-cause incidence by attained 보험나이, the lapse table by policy year, the log-linear
원칙모형 by policy year against `prem_end()`, the waiver, the 90-day wait and the first-year
감액 by policy month, the surrender charge, the step at 납입완료, the CI cover's end, the draw's
anniversary, and the whole pricing basis from issue.

The counts are S's `BEF_DECR` (`pols_if`, pre plus post), `BEF_LAPSE` and `AFT_DECR`, plus
`BEF_NB`; the pre-CI chain is one cell a month, the post-CI aggregate another. New business
enters pre-CI. Acquisition (`expense_acq × pols_if(0)`) and the initial commission
(`comm_init_rate × G × pols_if(0)`) go on `pols_new_biz(t)`, so T1 holds at any count; renewal
commission runs from `duration_mth >= 12` to `12m`, on premiums collected. Nothing is clawed
back. The cohort sums (the nominal total, the payable total, the count) carry every cohort's
count, so a tolerance scaled by the count counts `policy_count` and the companion's counts.

Caps bound first, `min(1.0, x)`, ten: `mort_rate` (824), `mort_rate_ci_base` (856),
`mort_rate_ci` (880), `ci_rate_base` (1005), `ci_rate` (1044), `ci_rate_mth` (1055),
`ci_reduced_share` (1094), `lapse_rate` twice (1152 table, 1160 log-linear) and `lapse_rate_ci`
(1189). **Two bind on shipped points**: the post-CI mortality `3 q`, pricing (856) and
projection (880), reaches 1 at attained 101 on the male points (108 months each, from month 732
on the anchor) and at 107 on the female ones (36 months), point 9 (factor 2.0) only at ω. A
capped rate of 1 takes the UDD branch, `1 / (12 − t mod 12)`, so the post-CI cohort dies out
across that policy year: none is in force on the anchor from month 744, while pre-CI lives run
to ω. `ci_rate` (1044) is read by no cell: the projection applies `ci_be_factor` to the
**monthly** base (`ci_rate_mth`), so on point 9 (0.75) the twelve months compound to an annual
rate up to 0.60 % off the published `ci_rate`, where mortality's factors apply to the annual
rate (years 4 to 60). Kept in S's order (M0 item 0): the clamp
`min(1.0, max(0.0, …))` in `ci_wait_factor_mth` (961), the lapse table's key clamp (1114), the
floors `max(0.0, …)` in `cv_std_pp` (1488) and `claims` (2063, 2076, 2079, 2081), and the
residuals' `min(0.0, …)` in `check_resid_floor_resid` (2307–2313) and
`check_cv_carve_out_resid` (2337), which SEC writes value first (jplib §4: *Settled by
Medical's E step* for a residual's `min`, *Decided at the review of M5* for a floor).
Uncapped: `waiver_rate` (past 1 its monthly rate is complex, and point 1 at 1.5 projects a
complex `net_cf` with every check passing), `lapse_post_paidup` and
`lapse_ll_target` (past 1, a complex lapse raises an unnamed `TypeError` at a comparison), and
negative factors (`mort_adj` −0.5 pays −10.2m of deaths and −29.6bn of post-CI deaths, every
check passing). No flag is read with `bool()`: `sex`, `first_year_scope` and `lapse_basis` are
validated by membership and raise by name on a blank; `accel_rate` and `cv_floor_ratio` by
range. The numeric levers are not validated (*S's own defects*).

*Splice months:* 1, 2, 3, 4 (the 90-day 보장개시일: no 중대한 암 or 장기요양 cover in months 0
and 1, 0.0411 of month 2, and the first reduced cohort, −3); 6; 11, 12, 13 (the first
anniversary: the last reduced cohort, renewal commission from 12, lapse year 2); 83, 84, 85 (the
해약공제 run-off ends at `12 min(m, 7)`); the cohort loop's first and last months and the month
on each side (the full cohorts' floor crossing, 77/78 on the anchor, the reduced ones', 210/211);
`12m − 1 .. 12m + 1` (납입완료: premium, waiver and suppression end, the lapse ultimate);
`n_CI − 1 .. n_CI + 1` (CI cover ends); the first month-end at which `c V > SA` and the month
before (730 on the anchor); the post-CI cap's first month and its neighbours (732 on the
anchor); `T − 13 .. T − 11` (the terminal year); `T − 1`; and on point 7 the draw (143, 144,
145) and the loan window's ends (425, 683), where `"DEATH_CI"` loops cohort by cohort under the
loan. 27 to 35 months a point, 272 rows. No Reference of `CI_KR_S` ships at 0; the one module
that ships off is the loan (`pol_loan_util` 0 on eight points). Variants, changing S's columns
only: a loan on every shipped point (0.5 at year 5, nine rows); a loan at year 3 on the
anchor; `first_year_scope = all` on a female point with a loan after 납입완료 (full room);
전기납 (`prem_term = 0`) at issue age 15, so the suppression's only exit is a CI claim and
premiums and the waiver run for life; a point whose premiums paid exceed the sum assured from
month-end 61, so every label carries its own nominal, with a loan at year 2; the 110 % floor
and a 1 % waiver on a 50 % point; `mort_ci_factor` 5.0 with `all` on point 9; and `mort_adj`
and `ci_adj` 3.0 (the caps' far branches, and S's cohort defect). Inflation is 0 in both
models.

*C:*
- *Arrays.* `mort_table` becomes `[sex, age]` over 15 to 110, `omega_age` an int per sex (S
  finds it with pandas per call). The incidence becomes `[sex, age, cause]` over 15 to 99,
  causes coded 0 to 4 in S's summing order; the age-100 rows are never read (the largest age
  any sweep reads is 99, since cover ends at the 100세 계약해당일). `Data` may form the
  five-cause total and the waiting share element by element, left to right as S's loops do.
  `lapse_table` becomes `[policy_year]`, its last year an int cell (S reads
  `int(tbl.index.max())` per call). The companion becomes `[idx, j]` arrays (label, reduced
  flag, count, nominal) as wide as the most rows a point holds, 1,032 under the contract's
  bounds, with a row count per point.
- *Decodes:* `sex` (also read as `sex() == "F"` by `breast_share`), `first_year_scope` and
  `lapse_basis` to codes; `prem_term` 0 to 전기납; the label's sign to the reduced flag.
- *Codes:* `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3; `CI` 0, `DEATH` 1, `DEATH_CI`
  2, `LAPSE` 3, `LAPSE_CI` 4 and `ALL` 5, for S's `claims(t, kind=None)` total; the causes;
  full and reduced cohorts.
- *Sums.* All five kinds are non-zero together in most months (706 of the anchor's 852), but
  S's total is written left to right, `claims(t, "CI") + claims(t, "DEATH") + …`, so a
  left-to-right total is S's bit for bit, with no compensation. `claims(t, "CI")`'s `sum()` of
  two labels equals the left-to-right pair in every month on 13 points. Three of S's sums are
  long and compensated (3.12+): the payable residual in the cohort loop
  (`resid_db_total_pp`), where a left-to-right sum differs from S's in 48 to 278 of each
  point's loop months (109 of 133 on the anchor); `"DEATH_CI"`'s loop under a loan (215 of 259
  on point 7, 394 of 457 on variant 102); and `check_decrement_sum_resid`'s cumulative (526 to
  1,031 of the months). Each becomes a Neumaier loop held to S by `float.hex`.
- *Python left in projection cells:* the pandas reads in `omega_age`, `mort_rate_at_age`,
  `ci_rate_at_age` and `lapse_rate_base`; `math.log` and `math.exp` in the log-linear
  `lapse_rate` (a formula of its key on References `Data` cannot read: kept and admitted by
  `"python_calls"`, jplib M14's form); four generators in three cells (`claims`' two,
  `resid_db_total_pp`'s, `check_decrement_sum_resid`'s), a list built and returned by
  `ci_cohort_ids` (R10), and the nine checks' `all(...)` (reporting, R17); the keyword default
  `claims(t, kind=None)`; three accessors returning text that formulas read (`sex` in
  `breast_share`, `first_year_scope` in `ci_reduced_share`, `lapse_basis` in `lapse_rate` and
  `lapse_rate_ult`); and text keys in `pols_if_at`, `claims` and `ci_rate_at_age`. No `round`
  and no float parameter.
- *Caches,* from the contract's bounds (issue age 15 to 60, ω 110, CI cover to 100): `t`
  0..1,273 (1,152 + 120 + 2); the policy month and month-end 0..1,152; labels 1..1,020 and the
  reduced 1..12; policy years 1..96; ages 15..110. S's `(t, s)` cells
  (`pols_if_ci_at`, `resid_db_pp`, `pols_ci_in`) would make one inner width of 1,033 for every
  two-key cache, about 10.5 MB a cell a point: E keeps no `(t, s)` cell, computing a cohort's
  count and payable residual inside the loops, and `pols_ci_in` becomes `(t, reduced)`.
- *Bounds* S does not enforce: issue age 15 to 60 (S projects 111 as an empty frame whose checks
  pass, and raises unnamed `KeyError`s at 10 and at 100); the sum assured's ₩10m to ₩200m; the
  납입기간 menu (5 to 30년납 in fives, 55 to 80세납; 5 and 10 on the 기본환급형 only); a
  negative `prem_term`, read as 전기납; the floor multiple (1.05 or 1.10); `pol_loan_util` in
  0 to 1; `ci_cover_end_age` past the incidence table (105 raises `KeyError ('M', 101,
  'cancer')`); `omega_age` past a bound the caches rest on (`omega_age_max`, 110).
- *The stack.* S's three pricing recursions run backward from the frame's end, a month a cell:
  a cold chain head whose first month reads a value runs its chain and `T` more beneath it,
  2,308 levels at issue age 15 in S and in the prototype (`resid_nom_total_pp`), about 554 KB at
  240 bytes a level, under 2× inside 1 MiB and past it at uklib's CI factor 3.2. Blocked by
  policy year (each cell loops to the next anniversary and recurses there), the three
  reproduce S's at every key 0..T by `float.hex` on points 1, 5 and 9, a cold `pol_val_pp(1)`
  runs 100 deep at `T` = 1,152, and the prototype's deepest cold head falls to 1,253, about
  294 KB, inside jplib's 320 KiB. `net_cf` runs 1,162 at the longest cover either way.
- *Never reached:* `ci_rate`, `ci_wait_factor`, `disc_factor`, `prem_net_level_pp`,
  `loan_avail_ci_pp` and every timing of `pols_if_at` are read by no cell (reports and checks
  on points 1, 4, 5 and 7); `ci_rate_mth_base`'s `q >= 1` branch, `lapse_rate`'s `m <= 1`,
  every cap but the post-CI mortality's, and the 전기납 branch of `prem_period()`.

*S's own defects met:*
- **A blank or NaN in five inputs is lost, every check passing.** `resid_floor_mult` blank: `max()`
  keeps `r SA` and `SA` over NaN, so the 105 % floor vanishes and the anchor's post-CI death
  claims fall from 36.09m to 8.09m (`net_cf` −23.6m against −51.6m). `mort_adj` blank: the
  bound-first cap reads certain death (95.2m of death claims). `ci_adj` blank: every life
  accelerates in month 0 (exactly 80m). `ci_wait_days` NaN: the clamp reads 0, so no 중대한 암
  or 장기요양 cover ever (claims_ci 20.2m against 34.2m). `breast_share_f` NaN: every female
  first-year claim reduced. `mort_ci_factor` blank (certain post-CI death) and `lapse_ci_factor`
  NaN (certain post-CI surrender, 29.3m against 1.7m) fail `check_resid_floor` alone; a blank
  `pol_loan_util` or a NaN `i_loan` zeroes every loan-netted benefit after the draw
  (`max(0.0, B − NaN)`), point 7's deaths 1.55m or 0.01m against 17.58m, and fails
  `check_loan_roll_fwd` alone; a NaN `prem_int_rate` drops every surrender value to 0 and the
  floor, `check_pol_val_roll_fwd` alone failing.
- **`annuity_due` reads past the frame** where the premium term outlasts it: its guard is
  `t >= prem_period_mths()`, not the frame, so issue age 100 on 20년납 reads attained age 111
  and raises an unnamed `KeyError ('M', 111)`. The menu keeps it from every point S ships.
- **Rates past their range project with every check passing**: `waiver_rate` 1.5 (complex);
  `mort_adj` and `ci_adj` −0.5 (negative claims); `first_year_factor` 2.0 (a reduced claim
  pays 160 % of `B` and leaves a nominal of −60 %, `check_accel_complement` tautological);
  `pol_loan_util` 3.0 (a draw of 240 % of the room, benefits floored at 0).
- **S's cohort closed form loses lives** where CI cover outlasts a capped post-CI year. A capped
  rate of 1 ends its year on a monthly rate of exactly 1, so `ci_surv` reaches 0 and every
  cohort formed after it reads `entrants × ci_surv(t) / ci_surv(|s|)` as 0 (`base <= 0`),
  while `pols_if_ci`'s recursion carries those entrants. Variant 108 (`mort_adj` 3.0) caps
  from age 92 (month 624), `ci_surv` is 0 from month 636, and in 96 months from there the
  cohorts sum below the aggregate, by up to 1.2e-6 policies per policy issued, all in the floor
  branch,
  so no cash flow of S's moves; the generator, built on S's closed form, writes no cohort
  there, and E's count part from S's at 720, 729 and 730. No shipped point reaches it (the cap
  first binds at 101, after cover ends at 100). SEC refuses the inputs that reach it (below).
- `Data` validates nothing; no check scales by the count: at 1e5 policies
  `check_decrement_sum` fails, from 1e6 the three count checks, at 1e10 `check_net_cf`.
- Docstrings: `resid_db_total_pp` says the cohort loop covers "a window of a year or two" on
  every shipped point, where it runs 67 to 271 months (133 on the anchor), the reduced cohorts'
  60 % nominal crossing eleven years after the full ones' 20 %; `index.md` and the S module's
  docstring key the post-CI cohort by policy year and put the two payments a policy year
  apart, where the model keys it by month-end and lags a month.
- `check_cv_carve_out`, `check_accel_complement` and `check_loan_roll_fwd` hold by
  construction on every accepted input (`κ <= 1`, `r = 1 − a`, the same formula), so they catch
  a formula edit and no input.

Kept in both models, since changing them moves numbers S's goldens and twins pin (§9 item 8):
the draw off the pre-CI room, applied to post-CI policies too (`loan_avail_ci_pp`, the doubled
room, is published and never drawn on: point 7's draw); and `ci_be_factor` on the monthly rate
(point 9). Recorded, moving nothing: the age-100 incidence rows are never read. Refused in SEC
alone (§9 item 7): every blank, text or infinite lever, by name; `waiver_rate` outside
`[0, 1)`; `mort_adj` and `ci_adj` below 0; `resid_floor_mult` not finite or below 0;
`pol_loan_util` outside `[0, 1]`; `first_year_factor` with `a f > 1`; `ci_wait_days`,
`lapse_*`, `breast_share_*`, `i_loan` and `prem_int_rate` not finite or out of range; a premium
term ending past ω; and a point whose post-CI annual mortality, `mort_adj × mort_ci_factor × q`,
reaches 1 at an attained age inside CI cover.

*Names:* one borderline hit. A case-insensitive, NFKC-normalised search of all 5,260 cells and
the headers of the four CSVs for 126 terms (every carrier and publisher [S1] to [S8] and [R1] to
[R16] name in Hangul and Latin, their brands and abbreviations, the twelve product and
product-line names, the option and menu names, form marks 1904 and 1705, file and document
codes, and every URL host label), whole-word for Latin terms, finds only the 172 `other` rows of
`ci_incidence_table.csv`, whose `provenance` reads "[S4]'s published 3대-to-17대 office premium
step": `3대보장형` and `17대보장형` are [S4]'s cover menus (sources.md), here shortened to their
disease counts. `provenance` otherwise cites [S3], [S4], [R1], [REG-R27], [REG-R33],
[REG-R34], [REG-R38], [REG-R42] and [REG-R55], public bodies or keys.

*S tests:* `test_inputs_live_beside_the_model` pins the exact CSV set and fails once
`model_point_table_sec.csv` and `ci_cohort_sec.csv` sit beside the model.
`test_an_input_can_be_swapped_without_touching_formulas` writes `ci_incidence_doubled.csv` into
`model.Data.input_dir()`, the shipped product folder, though it takes `tmp_path`. The
conventions' `test_every_csv_beside_the_model_is_actually_read` fails `CI_KR_S` with the SEC
CSVs beside it, and both provenance tests fail the two SEC files unless KR5's exemption covers
them: the companion's first column is `point_id`. An SEC entry fails the `_S` suffix test and,
at EC, the `point_id` test, until KR5's port. The round-trip tests copy every CSV, SEC files
included, and pass.

*Decided,* each as the analysis recommended:
1. The companion is keyed by S's claim month-end with a reduced flag, populated cohorts
   alone.
2. The two bound cells are E's over the cohorts carried and formed since, a recorded
   departure in two cells T2 skips where the label sets differ.
3. The pricing recursions are blocked by policy year at E, so that the depth test bounds the
   E model as it will compile.
4. `prem_int_rate` is the point's (§9 item 11), and `i_loan` with it; the 표준해약공제액's
   parameters and `ci_cover_end_age` stay model-wide, named.
5. `mort_ci_factor` stays the one column S has, pricing basis and lever both, named.
6. S's cohort defect is refused in SEC by a bound on the References and the tables,
   `mort_adj × mort_ci_factor × q(a) < 1` at every attained age inside CI cover, and S is
   left as it is.
7. The labels are positive from the E step, with a flag (R1), mapped for T1 by
   `twin_arg_map`.

M0 item 0 rewords the `other` rows' "3대-to-17대" by design, as [S4]'s published step from
its three-disease to its widest menu, and corrects the stale cohort key in krlib's
`index.md`, the S module's docstring and `resid_db_total_pp`'s.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13, modelx 0.33.0,
pandas 3.0.5, at a load of 2 to 9 beside other analyses.

- *S's run.* The read takes 0.25 s; the nine points through `result_cf`, `result_pols`,
  `result_val` and the nine checks 65.2 s: 7,728 rows, all 81 checks True. A point takes 2.1 s
  (point 6) to 15.0 s (point 5) and holds 72,890 (6) to 404,691 (7) cache entries, most of them
  the cohort cells `resid_db_pp` (49,692 on point 1, 178,438 on point 7) and `pols_if_ci_at`
  (20,748 and 165,346): the anniversary sweep of `check_resid_floor` and, on point 7, the loan
  loop. Holding all nine peaks at 6,198 MiB. The S module ran 160 passed in 73.6 s (2,265
  MiB), and the conventions on `CI_KR_S` 29 passed and 1 skipped (`net_cf_is_income_positive`,
  no `liability_cf`) in 112.7 s, peaking at 6,304 MiB, its one sweep holding every point.
- *Cold depth,* by modelx's stack trace on a model just read. Every S chain is **one cell a
  month**: `pols_if_pre`, `pols_waived`, `pols_if_ci`, `ci_surv`, `loan_pp` and the three
  nominal running cells each recurse on `t − 1` alone.

  | Call, cold | S | E prototype | E, pricing blocked by year |
  |---|---|---|---|
  | `net_cf(T − 1)`, the nine points | `T` + 10 (622 to 1,162) | | |
  | `net_cf(T − 1)`, issue age 15, at 0 / issued 120 on / in force at 360 | 1,162 | 1,162 / 1,162 / 1,162 | 1,162 / 1,162 / 802 |
  | `resid_nom_total_pp`, `resid_nom_min_pp`, last month, the same three | 2,308 | 2,308 / 2,308 / 1,588 | 1,253 / 1,253 / 863 |
  | `pols_if_pre` / `pols_if_ci` / `loan_pp`, last month, at 0 | 1,157 / 1,158 / 1,153 | 1,157 / 1,158 / 1,153 | — / 1,158 / — |
  | `epv_ben(0)`, `epv_resid(0)`, `pol_val_pp(1)` | 1,155 | | `pol_val_pp(1)` 100 |
  | `annuity_due(0)`, 30년납 / 전기납 | 363 / 1,155 | | |

  S's cold `net_cf` stays at `T` + 10 because its first value read, `pol_val_pp(T)`, asks
  `P^m` first and so runs the pricing recursion from the top; a head whose first month reads a
  value asks it at the chain's bottom. In the prototype a cold `net_cf` on a row in force at
  360 still runs 1,162, the recursion from issue that `P^m` needs.
- *Restatement,* inflation at 0. Shipped: 285 rows, 3,916,728 values: the nine twins and the
  four future rows (points 1 and 4 at 13, 5 at 120, 7 at 1) bit for bit; the 272 in-force rows
  to 9.8e-15 on every count, value and cash flow but `net_cf` (1.55e-13), the residuals within
  1.6e-10 absolute; 1,025 s, peak 582 MiB. Variants: 295 rows, the 17 twins and the four
  future rows (103 at 13, 104 at 120, 201 at 1, 207 at 13) bit for bit, and 271 of the 274
  in-force rows to 9.8e-15 on every count, value and cash flow (7.3e-15 on `net_cf`), 4,333,122
  values over 292 rows, the residuals within 1.2e-10; 1,145 s, peak 983 MiB. The other three
  are variant 108's at 720, 729 and 730, S's cohort defect: S's count 2.5e-11 against the
  companion's 0 at 720. The bound cells part on 39 and 25 rows (*the bounds*).
- *Each state dropped,* over the remaining frame (totals; the largest month in brackets):

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived share | 1 | 13 / 85 / 239 | premiums +0.033 / +0.21 / +0.60 %; `net_cf` up to +0.08 / +0.53 / +1.49 % a month |
  | waived share | 9 | 239 | premiums +1.00 % |
  | post-CI cohorts | 1 | 13 / 78 / 240 / 720 | in force down by up to 0.39 / 2.7 / 15.8 / 15.0 %; post-CI deaths −0.52 / −3.7 / −21.4 / −100 %; `net_cf` +0.42 / +2.4 / +10.3 / +14.9 % |
  | post-CI cohorts | 9 | 806 / 840 | in force −54 / −57 %; `net_cf` +50 / +56 % |
  | cohorts collapsed to one at the mean nominal | 4 | 98 | post-CI deaths −10.0 % in month 16 |
  | cohorts collapsed | 1 | 13 / 78 | post-CI deaths −0.038 % in a month |
  | loan | 7 | 145 / 240 / 425 / 659 | deaths +27 / +29 / +39 / +87 %; `net_cf` −24 / −21 / −31 / −84 % |
  | loan | 7 | 144 | none: the draw is month 0's |
  | nominals at 90 % (K14) | 1 / 4 | 13 / 98 | post-CI deaths −10.0 / −2.2 % in month 0 |
  | loan from a 6 % history (K14) | 7 | 240 / 425 | deaths −4.8 / −21.7 %; `net_cf` +3.4 / +17.5 % |

  Collapsing moves nothing where every cohort's nominal is on one side of the floor: point 9's
  37 nominals at 806 and 840 sit below it.
- *Basis* (K17), S rerun at the 예정이율: 2.25 % / 2.75 % / 4.0 % against 2.50 % move `P^m` by
  +5.30 / −4.94 / −25.1 %, `V(240)` by +3.86 / −3.65 / −19.3 %, post-CI deaths by +1.52 / −1.48 /
  −8.27 % and `net_cf` by −1.55 / +1.50 / +8.25 %; the floor's crossing to 75 / 82 / 101.
- *The pricing blocked by policy year,* in a copy of S: `epv_resid`, `epv_ben`, `annuity_due`
  and `pol_val_pp` equal S's by `float.hex` at every key `0 .. T` on points 1, 5 and 9
  (4 × 1,153 keys on point 5).
- *Branches,* S on the shipped points: the nominal branch for 36 to 188 months, the cohort loop
  for 67 to 271, the floor for 389 to 645; the loan loop on point 7 for 259 (425 to 683). The
  post-CI cap from month 732 (male) or 804 (female, point 2).

#### Record — M5, done 2026-12-22

Built in three commits, as KR2 and §7 ask, in a worktree of its own, landed by fast-forward
on `ef26631`, the hashes as built; fast-forwarded to `3cf1ea3` first and to `0418ed4`
(T1's release of each S twin, and K21) before anything was edited, as the coordinator asked,
then rebased seven times as the branch moved: onto `86ca469` (M17, VA's E step), onto
`c3ebc9a` (M2, Term's C step, and §4's *Decided at M2*), onto `000584b` (M11, Cancer's E
step, M9's review rework, §4's floor rule extended to every residual, and M3's review),
after a pause the user asked for onto `f5804ac` (§4's floor rule refined, `d1ee7aa`, and
Term's C-step rework), onto `062abb1` (M16, Immediate's C step, and M13, LTC's E step), onto
`380ee1e` (M3's review rework) and onto `ef26631` (M19, Pension's E step), keeping both
sides: in `kr_registry.py`'s comment and `index.md`'s SEC paragraph, VA's, Cancer's, LTC's
and Pension's entries and then this one, the ninth, entered at M5; in `kr_sec_support.py`'s
product specs, Cancer's, LTC's and Pension's and then CI's, VA's entry's closing
parenthesis, which the first conflict's boundary had taken, restored; in the conventions
module's comments, Cancer's, LTC's and Pension's sentences and then CI's, and `TWIN_FLOORS`
with WholeLife's floor at its rework's 1e-11 beside CI's; and in the `sec_kr` job, the
matrix with every module and Cancer's timeout of 150 minutes, which holds CI's full grid
too, and its timing comment with each product's figures. After the third rebase the step was
checked against M3's review, as the coordinator asked (*Departures*, 18 to 22). `CI_KR_S`
copied with only `_name` changed (`875b83c`), the enhancement (`f53c0e5`), and the Phase 1
fingerprint frozen alone (`eba8019`); the hashes are as they stand on `ef26631`. One agent
built it on its brief, the prompt and the coordinator's directions (fast-forward to
`0418ed4`; rebase onto each new tip before the gate, keeping both sides; every heavy run
through `heavy.sh`'s slots, one command a call; M3's review's findings read for this step; a
pause, and the three decisions at the resumption), and injected 74 faults into scratch
copies of krlib (*Faults*).

| Step | Commits |
|---|---|
| The copy | `875b83c` |
| The enhancement | `f53c0e5` |
| The fingerprint | `eba8019` |

`875b83c` adds the copy's four files, 2,883 lines; `f53c0e5` changes 18 files, 13,472 lines
added and 1,661 removed; `eba8019` adds the fingerprint's 1,403 lines to
`test_ci_insurance_kr_sec.py` alone.

**What exists now.**
- *`CI_KR_SEC` at stage E.*
  - `Projection` keeps 126 of `CI_KR_S`'s 130 cells: 1 unchanged, 40 with a new docstring
    only, and 85 rewritten. It drops four, `ci_cohort_ids`, `pols_if_ci_at`,
    `ci_cohort_entrants` and `resid_db_pp`, S's caches keyed by a month and a signed label,
    the square of the frame, whose counts and payable residuals it forms inside the loops
    that read them, in S's order (§6.3, *C*).
  - It adds 18 cells: the clocks, `policy_count`, `duration_mth_init`, `duration_mth`,
    `t_entry`, `is_active`, `end_mth`, S's frame from issue, `d_base`, the month-end the
    values open at, and `pols_new_biz`; the opening state's accessors, `waived_frac_init`
    and `loan_pp_init`; the basis's, `prem_int_rate` and `i_loan`, which replace two of S's
    References; the companion's, `ci_cohorts_held`, `ci_cohorts_reduced_held`,
    `pols_if_ci_init(j)` and `resid_nominal_pp_init(j)`; the lives on the books,
    `pols_on_books`; and the exits' running total, `pols_exit_cum`.
  - Five new References, the contract's bounds: `issue_age_min` 15, `issue_age_max` 60,
    `omega_age_max` 110, `sum_assured_min` 10,000,000 and `sum_assured_max` 200,000,000
    (product-spec.md). `proj_len()` refuses, in turn: every Reference not finite on every
    point, the age bounds and the terminal age not whole; a point outside the bounds;
    past cover; the 해약공제's caps not whole or below 0, its rates and the net premium
    ratio below 0; `ci_cover_end_age` not a whole age from 0 to the incidence table's last
    age plus one; `ci_wait_days` not whole or below 0; `lapse_ci_factor` below 0; a
    premium term or a loan past cover; on a loan point the loan's cap outside 0 to 1; where
    the first policy year is at or after the valuation date the first-year factor and the
    breast share of the point's sex outside 0 to 1; on the log-linear points the curve's
    two rates outside (0, 1] and the paid-up rate outside 0 to 1; the post-CI surrender at
    1; the post-CI mortality at 1 at an age inside CI cover (*Decided* 6); and a cohort
    paid past CI cover.
  - `Data` reads `model_point_table_sec.csv` by 17 rules and `ci_cohort_sec.csv` by 8, in
    turn, each naming every point or line at fault, and checks each of S's three tables,
    read in place, in the cell a projection asks first.
- *The SecSpec* in `kr_sec_support.py`'s product specs: 9 derived rows, 1 future, the K14
  row under a loan rate of 6% (`derived_refs`), the state (`policy_count` the pre-CI count,
  the waived share, the loan), the basis on the twins, five cells exempt from T1 (S's
  `result_pols` and its four cells keyed by a signed label), the companion's builder,
  `twin_arg_map` for the labels (*Decided* 7) and C4's also.
- *Generated inputs*: `model_point_table_sec.csv`, 20 rows, and `ci_cohort_sec.csv`, 3,372
  cohorts on 9 points, the longest 1,030.
- *`test_ci_insurance_kr_sec.py`*, 930 tests collected: T2 and T3 on a core of 14 splices
  and 4 futures of 411 and 37, the rest of the module's grids beside them (*Measured*).
- *`run_sec.py`*, Term's runner read for CI, ASCII; *`model-sec.md`*; the conventions'
  entries; the `sec_kr` job's matrix; krlib's `index.md`; the doc pages from
  `gen_scaffolding.py`.

**Departures and precisions.**
1. *The bound cells run over the cohorts carried and formed since* (*Decided* 2), where S
   runs them over every label formed, a full label with no entrants included. T2 compares
   them on a row only where the companion carries every label S formed by the row's month
   (`_same_labels`): elsewhere, the terminal-year rows whose post-CI lives have all left
   and the rows of a point whose first-year claims are all 감액, they choose among the
   same exact forms of the payable residual and move no number.
2. *`ci_surv` is based at `t_entry()`*, 1 there, where S's is 1 at issue: every count it
   scales is a ratio of two survivals, the same. T2 compares it as S's ratio to its value
   at the row's month (`_survival_faults`), to 1e-9 relative, skipped once S's is 0.
3. *The companion is read into S's order*: `Data.ci_cohorts()` sorts each point's cohorts
   into `CI_KR_S`'s `ci_cohort_ids` order, the 감액 ones first, then the full, each by its
   label, and numbers them from 1, whatever order the file holds them in, so that the
   loops add in S's order (*Decided* 1). A test reads the committed companion with its
   lines shuffled.
4. *The post-CI surrender refused at 1 beside the cohort defect* (*Decided* 6 taken to the
   surrender): `lapse_ci_factor` times the ultimate rate (the lapse table's level tail,
   2.8%, on the table's points, and `lapse_post_paidup`, 0.8%, on the log-linear ones)
   reaching 1 would read every cohort formed after it as empty in S's closed form, as the
   mortality does; `proj_len()` refuses it, and the cohort defect, on every point, each
   written `not x < 1.0`, which a NaN fails.
5. *The pricing recursions by policy year* (*Decided* 3): cold, `annuity_due(0)`,
   `epv_ben(0)` and `epv_resid(0)` run 100 deep on the longest cover, 96 years, a cell a
   year and 4 more; the depth test holds them to one cell a year plus `CHAIN_OVERHEAD`.
6. *An early loan draw stands the pricing on the loan's chain*: the draw at
   `12 pol_loan_year` reads the value there, cold the net premium's pricing from issue,
   at the loan chain's level at the draw: drawn at year 1 the loan runs 93 cells beyond
   its chain (1,244 deep at the longest cover), at year 5 43, at year 8 7, and 2 at year
   30. The depth test holds the loan at year 30 to its chain plus 16, and on a row drawing
   at year 1 to its chain, the pricing's years and 16 (`EARLY_DRAW`).
7. *The survival, both nominal bounds and the nominal total are read every month the
   post-CI count is above 0*, before `resid_db_total_pp` and `claims(t, "DEATH_CI")` choose
   their case: read only in the case that needs them, each was first asked at a late
   month, a forward chain back to `t_entry()` run cold inside the sweep, 190 deep for the
   survival, 189 for the largest nominal and 869 for the nominal total on point 9; read
   every month, the committed points' sweep passes under a recursion limit of 110, and
   `CALL_DEPTH` stays 140, the pricing's 100 the deepest. No number moves.
8. *`comm_renewal_rate` is refused unless finite on every point*, where WholeLife held its
   own (a value no point refuses): the points past their premium term never read it, so a
   NaN would fail a check on the paying points and pass on the others; refused on every
   point instead, as §4's rule for a value some point would read as another. The held
   values here are the inflation, the three expenses and `comm_init_rate`, which every
   point reads (`HELD_NONFINITE`; point 18's one-month frame raises the inflation to the
   power 0).
9. *The References' domains, refused on the points that read them*: the 해약공제's caps
   whole and 0 or more; its rates, the net premium ratio and `lapse_ci_factor` 0 or more;
   `ci_cover_end_age` whole, from 0 to the incidence table's last age plus one, 101;
   `ci_wait_days` whole and 0 or more; the loan's cap from 0 to 1 on a loan point; the
   first-year factor and each sex's breast share from 0 to 1 where the first policy year
   is at or after the valuation date, on the breast points of that sex; the log-linear
   curve's rates above 0 and at most 1, and its paid-up rate from 0 to 1, on its points.
   Each domain chosen by this step where S states none.
10. *`Data`'s menus*: `prem_term` 0 (전기납), 15, 20, 25 or 30, 5 or 10 on the 기본환급형
    alone, or a 세납 term to 55, 60, 65, 70, 75 or 80; `accel_rate` 0.5 or 0.8 and
    `resid_floor_mult` 1.05 or 1.1, the values the sources write [S1] [S3]; and the
    opening state: a waived share from 0 to 1, 0 without the waiver; a loan balance 0 or
    more, 0 without the loan, at or before the draw's month-end, and on a 무해지 point
    whose draw fell inside its premium term.
11. *The tolerances scaled by the lives on the books*, `max(pols_on_books(), 1)`, the
    pre-CI count and the cohorts': the count's, the two states' and the decrement sum's
    checks at `roll_fwd_tol`, and the cash flows' and the post-CI floor's at `val_tol
    max(SA, 1)`, residuals that are amounts on that many lives. The post-CI floor's
    residual takes each limb's shortfall against an amount it is built from and is 0 in
    every month of every committed point at a trillion policies; its scale is held for
    form, and the trillion test asks the other four to pass their unscaled tolerances.
12. *The decrement sum on a running total*, `pols_exit_cum`, as WholeLife's: S's residual
    re-adds the history at every month with `sum()`, the square of the frame in memory. On
    Python 3.11 the twins' residuals are S's to the bit, 7,728 months; on 3.13 they part
    in 5,825 by at most 1.44e-15, under `TWIN_FLOORS`' 1e-11 where `sum()` compensates, a
    tenth of its check's tolerance on a twin (the step first held it to 1e-12, as
    WholeLife's, and took the tenth when Term's rework, `9ab66ef`, set its own so).
13. *Each residual's floor a tenth of its check's tolerance*, §4's *Decided at the review
    of M15* as extended at the review of M9 to every residual a check holds: the three
    counts' at 1e-11 of the lives on the books, a tenth of `roll_fwd_tol` times them; the
    four per policy in won at 1e-9 of the cover, a tenth of `val_tol` times it; and the
    post-CI floor's and the cash flows', whose checks scale by the lives too, at 1e-9 of the
    cover times them (`RESIDUAL_SCALES`, `_residual_floor`), where the step had first held
    those two at 1e-9 of the cover alone, the same on every row of one life or fewer. Each
    row the splice compares now records each residual's largest parting from S beside its
    check's tolerance (`_partings`), and `test_each_residual_floor_is_inside_its_check_and_
    above_its_partings` holds every floor at a tenth of its tolerance and at least ten times
    above the largest parting the run's rows measure. §4's refinement (`d1ee7aa`) changes
    none: no residual's tenth lies within ten times its largest parting, and no check's
    tolerance scales with a month's own amounts, each a constant of the row, the lives on
    the books and the cover. Over the full grid's 448 rows the
    largest are 2.67e-15 of the lives (`check_decrement_sum_resid`, variant 20 at 300) and
    1.18e-18 of the cover (`check_net_cf_resid`, variant 13 at 120); the account's, the
    acceleration's, the carve-out's, the loan's and the post-CI floor's do not part at
    all.
14. *The splice holds one S point at a time, and T2 and T3 are one test*: `CI_KR_S` holds
    each cohort's count at every month-end, a swept point 200 to 700 MiB, so the splice
    builds each point's S and SEC models when a case first asks (`_Splice`), releasing the
    point before, and its cases, T2's and T3's, run as one parametrized test ordered by S
    point, so that each point is swept once. The test asserts T3's zeros before issue and
    its rates' guards on the future rows as WholeLife's T3 does. `s_model`, likewise, sweeps
    one S point at a time (`_s_swept`), and `TestBesideS` runs before the module-level
    tests, so that T6's projection of all nine S points, 2.2 GB, comes before the committed
    model's sweep, 3.1 GB, is held.
15. *The every-state test restates S's anchor, the 무해지 point and the loan point by
    default*, and with the full grid every S point and variant at every month of its first
    three years and every anniversary with the months either side: every month of S's
    frames would make about nine million cohort rows.
16. *A point of claimants alone* (§9 item 13): the cohorts are a stock beside the pre-CI
    count, so a point with `policy_count` 0 and cohorts holding lives is a point; restated
    from S under a lapse table whose first year is 1, it continues S in every cell, and
    its count checks close at a trillion cohort lives.
17. *The domain tests compare the twin with S on the full grid*, and by default assert its
    checks close: each comparison projects S's point, its cohorts' square of the frame.
18. *The terminal age is the least age at which the rate is 1* (M3's review, finding 3):
    `CI_KR_S`'s `omega_age()` takes the first row at q = 1 in the file's order, and `Data`
    checks each sex's ages as a set, so it accepts the rows in any order; read reversed,
    the male table with its rate written 1 at 109 gave a terminal age of 110 and a frame a
    year longer. `omega_age()` now takes the least such age, S's value on every table in
    order, and a case of `TABLE_EDGES` reads that table with the male rows reversed (frame
    840). No other read depends on a table's order: `Data`'s checks read sorted sets,
    maxima and minima, the lapse table is read by its key, and the companion is put in
    S's order already (3).
19. *The waiting period's clamp is written value first*, `min(max(x, 0.0), 1.0)`, where
    `CI_KR_S` writes `min(1.0, max(0.0, x))`, so that a NaN stays NaN and is not read as no
    wait (JPLIB-SEC-PLAN.md §4, every floor and cap written value first); the two agree at
    every value but NaN, which `proj_len()` refuses in `ci_wait_days`. The step had first
    kept S's order, its argument a closed form of the References.
20. *Every cell keyed by the policy clock but the pricing's is read from `d_base()` on*:
    the rules test, which held the loan alone before the month-end the row carries, now
    flags every cell keyed by a policy month or month-end, or by a cohort's label, read
    before it, but the pricing basis's closed forms (`READ_BEFORE_BASE`: the EPVs, the
    annuity, the pricing decrements and the waiting period's share, which the net premium
    fixed at issue reads from month 0), so that no check's residual is cached before the
    first period the frame prices, and holds `result_val`'s first row at `d_base() + 1`
    (§4, *Settled by Medical's E step* as M9's review sharpened it; M3's review, finding
    10). And the lapse table at 납입완료's month, `12 m`, on its points valued after it
    (`READ_AT_PREMIUM_END`): the ultimate rate the post-CI surrender reads, a fixed month
    of the contract's. Each splice row is now scanned before the comparison with S asks it
    for anything (`_scan`), since the comparison evaluates the row at every label S
    formed, those before the valuation date among them, which the model never reads; the
    first default run, scanning after it, flagged the anchor at 2 so. Scanned so, all 448
    rows of the full grid read nothing else before `d_base()`, nor do the committed rows.
21. *M3's review's findings, read for this model* (the coordinator's list, after the last
    rebase):
    - *A loan drawn at an anniversary where a value changes.* `CI_KR_S` has no 감액 of the
      sum assured: its 감액 is the first year's reduced acceleration, which moves no value
      lent against. The anniversary at which the value a draw reads changes is 납입완료 on
      the 저해지 and 무해지 forms, `cv_mult`'s step at month-end `12 m`, and S's draw at
      `12 pol_loan_year` reads the value the contract pays there, the full one at `12 m`.
      `Data` accepts a balance from a 무해지 draw at `12 m` and refuses one from a draw
      before it: now held on both sides (the 무해지 point drawing at 납입완료 with its
      balance, projecting, and a balance from a draw a year before, and on a 무해지 전기납
      point, refused). The post-CI lives borrow against the pre-CI value, S's one balance
      per policy, which their own value, the full account, passes: under-lent, never
      over-lent, so no rule.
    - *A check S defines as 0 on one basis.* None: `CI_KR_S`'s checks skip only a cohort
      with no entrants, a month outside cover, and read the cohorts one by one at the
      anniversaries; none tests a basis. Each menu member and range edge now projects
      with every check True (`MENU_AND_EDGES`).
    - *A value read in a table's file order*: the terminal age (18).
    - *Every int Reference refused unless whole*: so already, the seven of `Projection`
      and `Data.future_horizon_mth`, each asked at a value not whole and accepted at an int.
    - *Menu members no test accepted*: 15 and 25 years, 5 years on the 기본환급형, and a
      세납 term to 55, 60, 65, 70 and 80 off the year menu, each now read and projecting
      (`MENU_AND_EDGES`), the 15 and the 25 years each from an issue age the 세납 rule does
      not admit, after a fault showed the first cases did not hold the year menu (F56);
      a negative term to age 55 is refused.
    - *Thresholds one float past*: each of `Data`'s ranges now refused one float past its
      edge (the floor ratio on both sides, the loan share and the waiver rate below 0, the
      five factors and rates below 0, the waived share on both sides, the least waived
      share without the waiver, the balance below 0, the least balance where S holds none,
      a premium of 0, the companion's nominal below 0) and read at it (a loan share of 1,
      the waiver rate two floats below 1, the first float below reading back as 1.0 under
      pandas' default parser, each factor and rate at 0, the least premium, a waiver rate
      of 0, the least cohort count and nominal, the least cover read by `Data` and refused
      by `proj_len()`); each cover bound moved one float past a twin's cover; and the
      frame's two post-CI bounds refusing exactly 1 and accepting the float below.
    - *The order of refusals*: `proj_len()`'s, nine rows each breaking two in turn
      (`REFUSAL_ORDER`), and `Data`'s rules, one row for each two in turn, the table's
      seventeen and the companion's eight.
    - *Value-first caps and floors sent a NaN*: `NAN_BOUNDS` from four rows to fourteen,
      every cap and floor of the model written value first and every residual's.
    - *Cells T1's sweep leaves uncached*: seven of `CI_KR_S`'s on every S point, the
      incidence before its factor, the waiting period's share, `disc_factor`, the post-CI
      loan room, the count at the timings no report reads, the annual net premium and the
      decrement sum's residual, which T1 asks through its check; `_sweep_s` evaluates each,
      so that the splice compares them, after which no S cell but S's own decrement sum
      holds no key on every S point.
    - *No check cached before the first period the frame prices*: (20).
    - *`2**53` for every int column*: the premium term, the loan year and the companion's
      flag added, beside the duration, the issue age, the companion's label and point and
      the tables' ages and years.
    - *An unknown kind refused outside cover*: the guard test asks an unknown kind of claim
      and timing of the count in every month outside cover, each refused as inside.
22. *The splice grid against §6.3's* Splice months. S's nine points at the note's months,
    the anchor's crossings (77 to 79, 209 to 212, 729 to 733) asked of every point, each
    point's 납입완료 and CI cover's end with the months either side, its terminal year and
    last month, and the loan point's draw and window: 298 rows, 28 to 42 a point, where the
    note counts 272. The note's eight variants are all here but one, each at the months
    its change acts rather than at every splice month: 113 rows, 4 to 14 a variant, where
    the note counts 274, the full grid already 76 minutes of S's square of the frame. The
    one changed is the note's 108, `mort_adj` and `ci_adj` 3.0, S's cohort defect, which
    `proj_len()` now refuses (*Decided* 6): variant 16 is the anchor at `mort_adj` 1.2, the
    mortality cap binding at 109, a year before the terminal age, with the cohort bound at
    0.9954 at 99, inside it. Future rows: each S point issued 1 and 12 months on, each
    variant 1, and the loan point and two variants 13 and 120: 37, where the note names
    four. The default run's core: 14 splices and 4 futures, each named for what it reaches,
    and the reach test asserts every branch of the model those 18 rows reach.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed_cpu.py` (elapsed, the children's CPU, their peak RSS, the 1-minute
load at start and end), every heavy run through `heavy.sh`'s slots, five other agents'
runs beside it throughout; a container restart killed one full grid and one queued run.
- The module by default, `-m "not cython"`: 421 passed and 509 skipped in 930.5 s, 924.7 s
  of CPU, peak 4,522 MiB, load 2.05 to 3.94, in both slots, on the tree rebased onto
  `380ee1e`, whose module, model and inputs the last rebase left byte for byte as they
  were. On the tree before its last fix (`run9`): 417 passed, 509 skipped and 4 failed in
  883.9 s, 883.0 s of CPU, peak 4,524 MiB, load 3.24 to 2.59, the four the core's future
  rows, whose check of the rates before issue read the scan's full sweep, which `_scan`
  now follows (*Departures*, 20). The time goes to S and the committed model: T6's
  `result_pols` fixture, 55 s; the generator's committed inputs and its counts, 48 and
  38 s; the every-state test, 36 s; T4 by default, 35 s; the basis test, 31 s; the
  splice's 18 rows and its 9 groups, about 190 s; the domain cases, about 120 s.
- The module on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 930 passed in
  4,038.1 s (67 minutes), 3,999.9 s of CPU, peak 5,623 MiB, load 2.12 to 2.08, the
  every-state test the longest, 527 s, and the splice's 448 rows about 1,900 s, on the tree
  rebased onto `f5804ac`, whose module, model and inputs differ from the final tree's in
  one comment alone, the partings' table above `RESIDUAL_SCALES`, written from this run.
  The largest partings over its 448 rows, as the floors test prints them: the decrement
  sum's 2.67e-15 of the lives (variant 20 at 300), the count's 2.2e-16 (S point 6 at 2),
  the two states' 1.1e-16 (S point 3 at 12), the cash flows' 1.18e-11 won on a tolerance
  of 0.1, 1.18e-18 of the cover (variant 13 at 120), and the other five 0. On the
  enhancement before M3's review, in a scratch copy whose `_compare` logged the partings:
  867 passed in 4,574.8 s, peak 5,627 MiB.
- krlib's conventions, `-k CI_KR` (T1 on the nine twins, the conventions' every rule), in
  one slot as first asked: killed by the memory cgroup at 105 s, 6,062 MiB, past a slot's
  4.5 GB, its first 27 cases passed; its cases are krlib's suite's, run whole in both
  slots. krlib's suite without the SEC modules, once at the end, `heavy.sh --big`, the
  conventions module whole among it: 2,407 passed, 20 skipped and 7 deselected in
  2,279.1 s, 2,057.8 s of CPU, peak 7,140 MiB, load 3.98 to 5.16, on the final tree; T1 on
  CI's nine twins 127 s, its frames' test 56 s, `CI_KR_S`'s every point 75 s.
- On the final tree, after the last rebase: `check_sec_harness.py` exit 0, krlib's 149
  statements compared and 77 set aside as its own; `doccheck.py` 621 pages, 0 warnings or
  errors, 327.3 s, 284.6 s of CPU, 1,797 MiB; `md_lint.py lifelib/libraries/krlib` 0;
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0 files;
  `gen_sec_points.py CI_KR_SEC --check` current, 47.3 s, 46.7 s of CPU, 2,210 MiB;
  `gen_sec_fingerprint.py CI_KR_SEC --check` reproduces, 58.0 s, 53.8 s of CPU, 2,522 MiB.
- Twins against S at rtol 0 and atol 0 (scratch): 0 mismatches on all nine outside
  `check_decrement_sum_resid` (167 s, 1,497 MiB); that residual on 3.11 S's to the bit in
  all 7,728 months, on 3.13 parting in 5,825 by at most 1.44e-15 (96.2 s, 830 MiB).
- Before any comparison, a scan of every row of the full grid (`scratchpad/m5/probe/`,
  `scan_rows.py`, `scan_rest.py`): 448 rows, 2,591 s wall in two parts, peak 1,886 MiB,
  no breach of the rules test's.
- Cold depth on a model just read, at the longest cover, 1,152 months from issue age 15,
  every module on, issued now and 120 months on: `net_cf` 8 beyond its chain, the count's
  head 6, the waived count 4, the post-CI count 6 and its survival 4, the nominal total 7,
  its bounds 4, the payable total 7, the decrement sum's residual 7 and its total 6, the
  loan 2 (drawn at year 30), the pricing 100 for 96 years; the loan drawn at year 1, 93
  beyond, at 5, 43, at 8, 7 (*Departures*, 6). The committed sweep passes under a
  recursion limit of 110.
- Names: `names_search.py` on the product directory, 84 terms from `sources.md` over the
  six CSVs, the two generated ones among them: no hits; with `--extra`, the carriers'
  short names and romanizations and the cited products' brand and option words, 126
  terms: no hits. The authored files, the model, the page, the runner, the module and the
  spec's part of the harness, searched for the same 84: `CI보험` alone, the product class
  `CI_KR_S`'s docstring opens with, generic, and in the first build `universal`, S's
  docstring of `resid_floor_mult` kept, a design's generic name.

**Faults.** 74, each injected into a scratch copy of krlib under the scratch directory, one
at a time, never into the worktree, by `scratchpad/m5/faults.py`, the module's tests named
for each run there (`-x`, `-m "not cython"`, `-k` the test meant for it), the injected file
restored before each from a snapshot of the final tree. F1 to F50 were written with the
step: 36 ran on the enhancement before M3's review and again on the tree as it then stood
(`faults_final`), with the same outcome, and the other 14, whose tests read the committed
model swept, 3.1 GB, or the splice, each through a slot of its own, two on that tree (F2,
F3, caught) and twelve on the final tree (`faults_sec2`, `faults_sec3`, `faults_sec4`), all
caught. Two of those twelve first passed as written, each a fault that changed nothing: F17,
inflation from issue, matched the module docstring's text of the factor rather than its
formula, and F29, the exits' total compensated, summed two terms with `math.fsum`, which
rounds two terms as `+` does; rewritten to change the formula and to compensate over the
whole history, each is caught (F17 by the inflation's test; F29 by the decrement sum's
left-to-right test, its history-wide sum holding the square of each frame, 8.5 GB, in a run
made before the coordinator's cap on such runs). F51 to F74 were written for what M3's
review found unheld in WholeLife's step, each run on the final tree (`faults_new`,
`faults_sec2`, `faults_sec4`). Two runs ended in a memory event another agent's process
caused (F74's first and F17's second, killed without a summary) and were run again. Of the
74, 72 failed the test meant for them.

Three tests were found missing, each added and then failed by its fault: the companion
sorted with its full cohorts first (F10), which the order test, then comparing two models
sorted alike, could not see, now asserting the 감액 cohorts first and each kind by its
label; the carve-out's check read from issue rather than from `d_base()` (F26), which the
NaN-residual test, putting its NaN inside each end of a range, could not see, now joined by
`test_a_check_reads_no_residual_outside_its_range`; and 15 years dropped from the premium
term's menu (F56), which the menu test first held on a point issued at 40, whose 15 years
run to 55 and are admitted by the 세납 rule too: each year term is now asked from an age it
takes to no 세납 age, and F56 and F71, 25 years dropped, fail it. Two passed every test of
the module, each a change no state the contract reaches can show:
- F30, a formed cohort's nominal read at the label before its own in the post-CI deaths
  under the loan: the nominal, `r B(s)`, varies from label to label only where the
  benefit is the premiums paid or the account, and there the floor at the death,
  `c V(d + 1)`, exceeds it, so `max(nominal, floor)` is the floor whichever label is read;
  on S's points and the variants the 18 core rows and the full grid's pass with it.
- F32, the 감액's entrants guarded at `duration_mth > 12` rather than `>= 12`: at duration
  12 `ci_reduced_share` is 0 by its own guard, so the entrants are 0 either way.
No test was added for either. The test that failed, by kind:
- *An opening column ignored or misread:* the carried cohorts left out of the least nominal
  (F11), the count based at `t == 0` (F1), the incidence and the 감액's first year on the
  valuation clock (F33, F34), the waiver's end on it (F35), the post-CI surrender reading
  the table on the log-linear points (F42), `BEF_LAPSE` without the post-CI count (F43), a
  formed cohort's count not divided by its survival at its claim (F31), and the pricing
  blocked a year off (F12) (the splice); the generator's loan one month on (F38, the event
  at the valuation date); its waived count for the share (F39, the generator's counts); the
  count's opening without the cohorts (F3, the count's roll-forward); the waived share
  dropped (F4, the waived share's test); the carried loan ignored and not accrued in month 0
  (F5, F6, the loan balance's); a carried cohort's nominal recomputed at its label (F9, the
  cohorts' nominals); and new business counted twice at entry (F49, the count's
  roll-forward).
- *The basis per point:* the 예정이율 and the loan rate read as one value for the block (F8,
  F7: the basis per point, K14's loan).
- *The clock and the chains:* the policy clock a recursion (F2, the clock's closed form);
  the annuity recursing a month at a time (F13, cold depth); the loan's refusal formatted
  (F27, the chain-refusal test); the renewal commission on the valuation clock, the
  acquisition on the count at `t = 0` and the suppression lifted a month late (F15, F16,
  F36, the clocks' tests); inflation from issue (F17, the inflation's test); and the exits'
  total compensated over the history (F29, the decrement sum's left-to-right test).
- *Reads the rules forbid:* the premiums reading two months ahead (F28, the rules test); the
  account's roll-forward checked from issue (F74, the rules test's month-ends, the account
  read before `d_base()`, ahead of the range test).
- *The count's checks and their scale:* the count check's tolerance unscaled (F24, a
  trillion policies); the lives on the books without the cohorts (F25, cohorts at 0).
- *The residuals' floors:* the count's roll-forward residual moved by 5e-11, inside its
  check's 1e-10, and the cash flows' by half their check's tolerance (F72, F73, the anchor's
  row at 240 in the splice, each part from S past its floor of a tenth while its check's
  bool holds).
- *Caps, floors and NaN:* the mortality cap's bound first and the value's floor first
  (F22, F23), the waiting period's clamp, the post-CI lapse's cap, the 감액 share's cap and
  the causes' total's cap written bound first and the benefit's floors with the cover
  second (F52, F63, F64, F65, F62) (the NaN reaching a bound or a floor); the cohort bound
  written `x >= 1` (F20, the NaN reaching the frame's bound); the carve-out checked from
  issue (F26).
- *A refusal removed, misplaced or moved:* `ci_cover_end_age`'s bound one short (F21) and
  the loan cap's domain unchecked (F46) (the domains); the read below the mortality table
  (F44); a cohort past CI cover (F45); the cohort defect (F50); `Data`'s rule 16, the
  companion's rule 6, the acceleration menu and the horizon (F18, F19, F47, F48, the
  malformed tables and the horizon); a Reference's domain refused before the past-cover
  refusal and the post-CI mortality before the surrender (F53, F70, the refusals' order);
  `Data`'s rule 16 before rule 15 (F54), a negative term admitted to the 세납 menu (F55), a
  share one float above 1 accepted (F58) and a 무해지 전기납 balance accepted (F61) (the
  malformed tables); the cover bounds compared with a slack (F67, the contract's bounds);
  the post-CI mortality bound with an offset and the surrender bound written `x > 1.0`
  (F68, F69, the frame's post-CI bounds at their edge).
- *An input the contract writes refused:* 15 and 25 years and a 세납 term to 80 dropped
  from the menu, the waiver rate refused two floats below 1, and a 무해지 draw at 납입완료
  held suppressed (F56, F71, F57, F59, F60, the menu and the ranges' edges).
- *A table read in its file's order:* the terminal age the first row at q = 1 (F51, the
  tables' edges).
- *The guards:* the mortality rate unguarded outside cover (F14); an unknown kind of claim
  answered 0.0 outside cover (F66, the outside-cover values).
- *The companion's order:* full cohorts first (F10).
- *The runner and the page:* the runner's twin origin mislabelled (F40, the runner's test);
  `result_pols`' new business moved (F37, T6's report); the page's list without
  `source_refs` (F41).

**Carried into the C step and after.**
- §6.3's *C* as the note has it, and from this step: the loops over the cohorts carried and
  formed since are the payable residual's three cases, the post-CI deaths' under the loan
  and the floor check's at anniversaries, each read every month the post-CI count is above
  0 for its survival, bounds and total (*Departures*, 7); `pols_if_ci_init(j)` and
  `resid_nominal_pp_init(j)` refuse a `j` outside the point's cohorts by an f-string, held
  once at a chain's foot, as `proj_len()`.
- The loan's early draw stands the pricing's chain on the loan's (*Departures*, 6): the
  compiled stack bound is the loan's chain plus the pricing's years, not 16.
- The `"universal"` in `resid_floor_mult`'s docstring is S's text, kept, a design's
  generic name.

- krlib's conventions on CI's twins pass 6 GB, `CI_KR_S`'s cohorts the square of each
  frame: a run of their cases alone (`-k CI_KR`) takes both slots, as the suite does.

**Decided** by the orchestrator at the resumption, each as the builder recommended:
1. *The default run's time a recorded departure from KR6*, as Cancer's twenty minutes are:
   15.5 minutes (930.5 s, 924.7 s of CPU) against five, within 4.5 GiB at 4,522 MiB. Every
   comparison with S projects S's point, whose post-CI cohorts hold the square of its frame
   (S's `resid_db_total_pp` and `check_resid_floor_resid` re-read every cohort at every
   month), T6 projects all nine at once, and the committed model's sweep holds its loops'
   dependencies, 3.1 GB. What a cut would save, and the kind of case it would drop: T6 and
   the generator's count test to the full grid, about 140 s, regeneration then unasserted by
   default; the every-state test to the full grid, 36 s, S's states then read in force on
   the full grid alone; the splice's core from 9 groups to fewer, 15 to 40 s a group, a
   branch of the reach test's lost with each; the domain cases' accepted edges to the full
   grid, about 120 s, each Reference's inside then asked by default at no value.
2. *CI's full grid inside the `sec_kr` job's 150 minutes*, Cancer's, which this step keeps
   (its own 120 dropped in the rebase onto `000584b`): 67 minutes here.
3. *The month-keyed form of §4's ledger rule, each row scanned before its comparison with
   S*, the form for the products after (*Departures*, 20): every cell keyed by the policy
   clock or a cohort's label read from `d_base()` on but the pricing basis's closed forms,
   named, and a table read at a fixed month of the contract's; the rules test reading what
   the model computes, where WholeLife's and this module's first form read the row after
   the comparison had asked it at S's arguments, and a future row's reports taken before
   the scan's full sweep asks every month.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *T2 and T3 as one test* (*Departures*, 14): recommend accepting it for any product whose
   S model holds the square of its frame.
2. *`comm_renewal_rate` refused unless finite on every point* (*Departures*, 8), where
   WholeLife held its own: recommend it, §4's rule for a value some points never read.
3. *The post-CI surrender refused at 1 beside the cohort defect* (*Departures*, 4):
   recommend it, *Decided* 6's reason taken to the other decrement of the closed form.
4. *The loan's early draw bounded by its chain and the pricing's* (*Departures*, 6):
   recommend carrying it to the C step, which compiles the pricing first.

*Decided,* on the builder's four open questions, each as it recommended:
1. T2 and T3 run as one test where the S model holds the square of its frame, so that each
   S point is swept once.
2. `comm_renewal_rate` is refused unless finite on every point, whatever kind of point reads
   it (§4, *Settled by Term's E step*).
3. The post-CI surrender rate at 1 is refused beside S's cohort defect.
4. The loan's early draw, bounded by its own chain and the pricing's, is carried to the C
   step's stack.

*Landed* (`875b83c`, `f53c0e5`, `eba8019`) by fast-forward; the coordinator's checks on the
tip: `gen_sec_points.py --check` current, `check_sec_harness.py` exit 0. The conventions' CI
cases peak at 6,062 MiB alone, so they take both of heavy.sh's slots (K21).

### 6.4 Indemnity medical (실손의료보험) — `Medical_KR_SEC` (E: M, C: M)

*Today:* `t` is the policy month from issue, 0-based; `policy_year(t) = t // 12 + 1` and
`age(t) = x + t // 12` on 만나이; the frame runs `0 .. proj_len() − 1`, `proj_len() = 12 ×
min(reentry_cycles × reentry_period, max_cover_age − x)`: two five-year 재가입 cycles, 120 months,
on every shipped point (the age ceiling of 100 binds only from issue age 91). All ten points
are new business, projected from issue (first row `t = 0`, 120 rows each). S has no in-force
mechanism: no duration column, no `proj_start()`, `pols_if_init()` returns the literal 1.0
(line 632), and the table has neither a `pols_if_init` nor a `policy_id` column: it has
`label`. The contract is annual, and S computes every benefit and premium quantity once per
policy year `y` and spreads it evenly over the year's twelve months. Every limit resets at the
계약해당일 and is applied to the year's expected claim, so S carries **no benefit ledger**: all
of its memory is in the premium (technical notes, *State variables*) — the inverse of jplib's
Medical, whose 通算 ledgers carry benefit use across life under a level premium.

The only restatement S offers is a new point at the attained age on an anniversary, the
premium of the year as `P₀`. Restated at month 60, the anchor's remaining net cash flow per
policy in force is 289,714 against S's 104,187 from month 60. Its frame restarts at 120 months
where S has 60 left; its lapse table restarts at year 1, so the count 12 months on is 7.6% low;
the experience rating restarts, two years with no 무사고 share and the relativity deferred to
year 4 again; and the cost trend restarts at 1. At months 24 and 96 the same restatement gives
233,709 against 131,599 and 230,361 against 83,705.

A scratch E prototype (S read from a copy and rewritten in memory: 17 cells added, 27 of S's
120 rewritten) restated S's ten points at 28 months each, eleven column variants at eleven
months, and S's points under four sets of References at up to twelve months. Carrying the nine
columns below, it reproduced S from the restated month on 821 derived rows and 57 twins,
3,644,958 values, to 2.0e-13, every difference pandas' default parser on the opening columns:
read round-trip, all 878 rows match bit for bit. The 80 future rows match bit for bit, with
zeros before issue. Each column dropped still passes all ten of
S's checks. Dropped to its new-business value, the premium bases put the year under way's
premiums 8.7 to 57% low; the band mix takes the next year's 무사고 share from 0.5315 to 0;
the 무사고 share puts the year's premium 5.6% high; the prior claim, read on an anniversary
alone, moves the renewed premium 2.2 to 13.9%. And S rebuilds every one of the nine from the
issue premium and today's tables and References, so no splice can see any of them (K14).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`: the start of month 0, after month `d − 1`'s renewal decline, so the year in
force entering month `d` is `policy_year(d − 1)`. Two cases follow from uklib's decided instant.
In case M, `d mod 12 ≠ 0`, the year under way began before the valuation month and the columns
hold it. In case A, `d mod 12 = 0` with `d > 0`, the renewal into `y₀ = d/12 + 1` is the
projection's first event, made at today's References, and the columns hold the year just ended.
- `prem_ge_base_init` and `prem_np_base_init`, a state S carries (a) and history (b): S's
  `prem_ge_base(y)` and `prem_np_base(y)` at `y = policy_year(d − 1)`, the two priced units'
  기준보험료 a month, KRW, 0 for the rider without it. The premium is a recursion in `y`,
  `base(y) = base(y − 1)(1 + a)(1 + b(y))`, the corridor applying to the age-adjusted prior
  premium, based at issue on `premium × (1 − np_share)` and `premium × np_share`. S rebuilds
  it from the issue premium at today's `age_load`, `med_trend_*`, `trend_mult` and
  `renewal_corridor`. Read on every in-force row: in case M as the year under way's bases and
  the next renewal's prior premium, in case A as the prior premium the renewal at `t = 0`
  re-rates, and by `check_renewal_corridor_resid` there.
- `band_share_1_init` to `band_share_5_init`, history (b): S's `band_share(y, b)` at the same
  `y`, the 요율 상대도 band mix in force, summing to 1. S derives it from the prior year's rated
  claim against today's `claim_shape_table.csv`, thresholds and `reld_exempt_share`. Case M
  reads all five, for the year under way's relativity, `result_prem()` and that year's
  checks; both cases read band 1, through the next 무사고 share,
  `noclaim_share(y) = band_share(y − 1, 1) × band_share(y, 1)`. The mix is 0/1/0/0/0 in the
  first policy year, where S has no prior year.
- `noclaim_share_init`, history (b): S's `noclaim_share(y)`, the share on the 10% 무사고
  discount, read in case M by `result_prem`'s row of the year under way, the year's office
  premium being `prem_gross_mth_init` (*Decided* 2), and in case A by nothing, carried as part
  of the mix; 0 before year 3 and without `noclaim_on` (M9's review, finding 8).
- `claims_np_rated_init`, history (b): S's `claims_np_rated_pp(y)`, the rated 비급여 claim per
  policy of the year in force entering month 0. Case A reads it, and case A alone: it is the
  year just ended, and the band mix of the renewal at `t = 0` is drawn from it, where S reads
  `claims_np_rated_pp(y₀ − 1)`, a year closed before the valuation date. In case M the year
  under way's claim is S's expectation from the tables (d).
- Not in the prototype, and recommended: `prem_gross_mth_init`, the office premium a month of
  the year under way, read in case M for its months. The prototype recomputes it from the
  carried bases, mix and 무사고 share at today's References, which reproduces S at S's
  References but reprices a year already fixed at its renewal when one moves at the valuation
  date: `noclaim_disc` 0.05 puts it 2.8% high on three rows; `reld_disc_cap` 0.10 or `reld_r5`
  3.0, 0.17% low on the anchor at 66 and 0.75% on point 10 at 66; a threshold, 0.
- No companion (c). The five bands are the contract's, so the mix is five columns. There is no
  cohort vector and no ledger. The brief's expected "limits used within the current year" are
  not S's state: S spreads each year's limited claim evenly, so a mid-year row where the limits
  bind reproduces S without them. The heavy variant 103, restated at 6, 47, 61 and 100, binds
  the top-up, the visit count, both act counters, the 10-act gate and the three sub-limits, and
  matches S bit for bit. An extract's year-to-date usage could enter only through a formula S
  lacks: on S's own states, `min(remaining expectation, L − used)` with `used` the months gone
  times the limited annual claim over 12 gives S's claim exactly.
- No share of the issued cohort: S has no selective lapse. The band and 무사고 shares are per
  policy in force, and T4 leaves them alone.
- Derivable (d): the policy year, the attained age and its utilisation band; the cost trend on
  S's clock (but see D7 below); `reld_active(y)`; the claim of the year under way; every limit;
  the 재가입, a no-op at 60 that only fixes the horizon from issue; `premium` and `np_share`,
  which S reads in year 1 alone; and commission, a level rate on every premium, with no
  acquisition charge at `t = 0` and nothing to claw back.

Over 2,499 states S reaches (the ten points and the eleven variants, every month 1 to 119), the
band shares sum to exactly 1.0, the 무사고 share never exceeds band 1, it is 0 before year 3,
the year-1 mix is 0/1/0/0/0, the rider's base is 0 exactly without the rider, and band 1 is
0.729012 from year 2 on every point with the rider (0.0 in year 1).

The K14 test reads the columns from S run at a 15% 비급여 trend, a 3% 급여 trend and a 6% age
loading, and projects them at the shipped References, where a model rebuilding them would give
S. On the anchor at 66 the bases are 21.3% and 49.9% above, bands 4 and 5 hold 0.008 and 0.010
against 0.015 and 0.003, and the year's premium is 25,537.61 against 18,059.36. The remaining
premiums are 41.8% higher, and the remaining net cash flow 362,871 against 74,541. At 30 the
year's premium is 14.1% high, and on the anniversary at 48 the premium renewed at `t = 0`
22.96% high (20,198.41 against 16,426.46). Every check passes on each.

*E — rebase* (R1a): 25 sites in 20 cells.
- *The clock:* `t // 12` in `policy_year(t)` and `age(t)`; and `renewal_decline(t)`'s
  `(t + 1) % 12`, which in S fires at `t = −1` (0.01 on point 1).
- *The frame:* `proj_len()`, `12 × int(years)` from issue, which becomes `end_mth() −
  duration_mth_init()`; `pols_if`'s `t < 0 or t >= proj_len()`; `pols_if_at(t, "AFT_DECR")`'s
  `t >= proj_len() − 1`; and `pols_maturity`'s `t != proj_len() − 1`.
- *The count's base:* `pols_if`'s `t == 0`, and its chain through `AFT_DECR`, `BEF_RENEWAL`,
  `BEF_SUSPEND` and `BEF_LAPSE`, five cells a month, which becomes `BEF_NB`, one cell a month.
- *The counts:* `check_pols_roll_fwd_resid` reads `pols_if(t + 1)`, which would hold month
  `t + 1`'s new business; it reads `pols_if_at(t + 1, BEF_NB)` instead.
- *The year-keyed bases and look-backs* (8 sites in 5 cells): `y <= 1` in `prem_ge_base` and
  `prem_np_base`, based at the year on the books from the column instead, and re-rated there in
  case A. In `band_share`, `y <= 1` and `claims_np_rated_pp(y − 1)`; `noclaim_share`'s
  `band_share(y − 1, 1)`; and in `check_renewal_corridor_resid`, `y <= 1` and its two
  `prem_*_base(y − 1)`, which in case M is a renewal made before the books, residual 0.
- *The ranges from policy year 1* (7 cells): the six per-year checks and `result_prem()`, from
  `policy_year(t_entry())`.
- If D7 moves the cost trend (below): `y − 1` in `trend_ge` and `trend_np`, 2 more.

The four `range(proj_len())` loops stand, and so do `util_band(y)`'s `x + y − 1`,
`reld_active(y)`'s `y >= reld_start_year` and `noclaim_share`'s `y < 3`, all contractual, on
the policy clock. There is no acquisition charge, no initial commission and no expense
inflation, so nothing is charged on `t == 0`.

Before issue, `is_active(t)` guards four cells: `mort_rate`, `lapse_rate`, `premiums` and
`claims`. At policy months −1 and −13, six of S's cells raise on point 1 (`lapse_rate`'s
`KeyError` at policy year 0 and its readers), and four return non-zero at −1 (`age`,
`mort_rate` at 39, `mort_rate_mth`, `renewal_decline`), five at −13 (`policy_year` too). On
point 3, issued at age 0, fourteen raise, among them `mort_rate` at age −1. `premiums(t)` and
`claims(t)` read the year-0 premium and utilisation band, silently at issue age 40 and by
`KeyError` at 0.

*E — inputs, counts and caps.*
- *D7.* There is no expense inflation (expenses and commission are rates on premium, claim
  handling a rate on claims) and no interest, FX or index path. The one economic input is the
  medical cost trend, `trend_ge(y) = (1 + med_trend_ge × trend_mult)^(y − 1)` and `trend_np(y)`.
  S reads it on the policy clock from each contract's first year, its tables being "the anchor
  cell's first-year level", so a block of mixed vintages sits at different cost levels on one
  date. On the valuation clock, with the step kept at the policy anniversary and the exponent
  counting anniversaries from the valuation date, `y − policy_year(t_entry())`, a restated row
  departs from S by design. The anchor's remaining claims fall 4.7% at `d = 13` and 21.4% at
  66; point 8's 5.0 to 34.8%; and point 10's (trend × 4.5) 20.4 to 82.9%. Premiums move by
  0.02 to 5.5% through the band migration alone, and every check passes. With both trends at 0
  in both models, the valuation clock reproduces S on 120 rows, 522,726 values, to 4.4e-14.
  Future rows match S at the shipped trend on either clock (80 rows, bit for bit), each one's
  first year being at the tables' level. The trend also sets each renewal's re-rate,
  `b = clip(g k, ±corridor)`: a rate, on the policy clock, that neutralising `g` in T2 sets to 0
  (*Decided* 1).
- `reld_start_year`, 4, is a calendar date that S writes as a policy year: the relativity
  commenced 2024-07-01, year 4 of a 2021 issue. It stays a Reference on the policy clock, and
  the page says to set it to 1 for a valuation after 2024-07-01 (year 1's mix is all 2단계, so
  1 and 2 agree).
- The 본인부담상한제 table is the 2026 scale, held flat in every year, on either clock.
- On the policy clock: mortality (attained 만나이, flat from 110), lapse (policy year, flat from
  10), utilisation (sex, five-year band, flat from 85), severity and the claim shape (static,
  the shape rescaled each year), the corridor and age loading (at each renewal), the horizon
  from issue, and the 무사고 two-year lookback.
- *Counts.* S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE`, `BEF_SUSPEND`, `BEF_RENEWAL` and
  `AFT_DECR` (mortality, lapse, 중지, then the renewal decline at the end of the twelfth month),
  plus `BEF_NB`. Nothing but the count reads `pols_new_biz`. At 10⁶ policies the roll-forward
  residual reaches 1.49e-10 against `roll_fwd_tol` 1e-10, failing on all 15 rows tried (1.6e-8
  at 10⁸, 2.6e-6 at 10¹⁰), so SEC scales it by `max(policy_count(), 1)`. `check_net_cf`'s
  residual is exactly 0 at every count, since it recomputes `net_cf`'s own expression.
- *Caps.* S writes no `min(1.0, q)` anywhere, and mortality, lapse and 중지 are uncapped: `q` =
  1.2 at M 41, a lapse rate of 1.2 in year 2, or `suspend_rate` 1.5 make the counts complex,
  with all ten checks True. `renewal_decline_rate` 1.5 takes the count below 0, and −0.5 above
  1, with every check True. SEC refuses each rate outside [0, 1]. The terminal `q` of 1 (age
  110) lies past `max_cover_age`.
- *Bound first in projection cells,* floors and clamps that keep S's order (§4's M0 note), SEC
  refusing their non-finite inputs:
  - `claims_ge_in_pp`'s `max(0.0, retained − cap_inpatient_retain)` (line 1066); NaN loses the
    top-up, 9.4% on the heavy variant;
  - `paid_out_per_visit`'s `max(floor, retain × cost)` and `max(0.0, cost − ded)` (1084–1085);
    a NaN `ded_clinic` pays nothing at the clinic tier, net 18.5% better, and `ded_np_out`,
    16.7%;
  - `paid_per_act`'s two (1223), and `acts_physio_eff`'s `max(0.0, a − physio_gate_acts)` (1245);
  - the corridor clamp `max(−c, min(c, g k))` in `basis_incr_ge` and `basis_incr_np`
    (1607–1608, 1620–1621): a blank `trend_mult` reads as `b = 0.25` while the claims go NaN.
- *Value first already,* a NaN bound read as no bound, with every check passing:
  - the per-visit cap (1085): a blank `visit_cap`, net 74.3% worse;
  - the two aggregates' split (1119–1120, 1196–1197): a blank `annual_limit`, no limit;
  - the room cap (1144): a blank `los_days`, no cap;
  - the visit count (1155), the act counters (1180, 1243, 1257) and the gate's `min` (1244);
  - the three sub-limits (1275, 1287, 1299): NaN, net 6.9 to 18.7% worse on the heavy
    variant;
  - `reld_one`'s floor (1543): a NaN `reld_disc_cap` loses the cap.
- *Residuals:* 18 `max(0.0, …)` terms in 7 residual cells, bound first (1838, 1855, 1879, 1903,
  1907, 1932–1947, 1969, 1989). A NaN term reads 0, and four checks compare `resid <= tol` with
  no `abs`. SEC writes them value first.
- *Flags.* Five `bool(int(model_point()[…]))` (`np_rider`, `three_np`, `nhi_covered`, `reld_on`,
  `noclaim_on`). A blank raises an unnamed `ValueError`, not jplib's True, and text "0" reads
  False. But 0.5 reads False (`reld_on` 0.5 moves net 3.9%), 2 and −1 read True, and "yes"
  raises. `three_np` and `reld_on` already require the rider. `int()` truncates an issue age of
  40.9 to 40, and an `oop_decile` of 0 or 11 raises an unnamed `KeyError`.

*Splice months:*
- 1 and 6, year 1: the mix all 2단계, the bases the issue split.
- 11 to 13, the first renewal: the decline at `t = 0`, the renewal at `t = 0` (case A, the
  prior claim read), and the mix as a column.
- 23 to 25: the renewal into year 3, the first 무사고 year, read at 24 from band 1 of year 2.
- 35 to 37: the relativity's commencement in year 4, live at `t = 0` at 36.
- 47 to 49: the discount cap first binds on the anchor in year 5 (`reld_one` 0.95 against
  0.9465).
- 59 to 61: the first 재가입, a no-op, and the utilisation band's step at age +5 on every
  shipped point.
- 66 and 71/72: mid-year and the year-7 renewal, bands 4 and 5 occupied.
- 84, 95/96, 107/108, 113 and 118.
- 119: a frame of one month, maturity at `t = 0`.

Measured on all ten points: 280 rows, bit for bit read round-trip.

Variants, changing S's columns only: 101 `annual_limit` 30,000 (both aggregates); 102
`visit_cap` 20,000; 103 point 10 at `util_mult` 1,000 (outside NHI: the top-up, the 100-visit
cap, both 50-act counters, the gate, the three sub-limits, `reld_solved` below 0); 104 the same
at 2,000 with a ₩10,000,000 limit; 105 `trend_mult` −4 (the corridor's lower clip); 106 the
anchor with `suspend_rate` 0.03 (중지 with the loop on); 107 and 108 the relativity without the
무사고 discount and the reverse; 109 and 110 the truncation deep (point 8 at 40, point 3 at
300); 111 a female issued at 65 with the rider. 121 rows, to 4.0e-14, and bit for bit read
round-trip.

Reference variants, in both models: `reld_start_year` 2, a decline of 0.05 and an age loading
of 0.10; the discount cap at 0, the corridor at 0.05 and the 비급여 trend at 0.15 (the clip from
year 2 on every point); `max_cover_age` 45 (the frame ending at the age ceiling, the six points
under 45); and the 급여 trend at 0.30 and the 비급여 at −0.30, both clips, with
`reld_exempt_share` 0.5. 420 rows, to 2.0e-13, and bit for bit read round-trip. The shipped points alone reach neither the
aggregates, the top-up, the counters, the gate nor the sub-limits, nor the corridor's lower or
급여 clip, nor the age ceiling. On the shipped tables nothing reaches `shape_rel`'s `m <= 0` (it
needs a claim-shape table of zero amounts) or `reld_solved`'s `w1 <= 0` (bucket 0's amount is
0, so band 1 is never empty), and no cell calls `band_relativity(1)`, whose raise stands
unreached. `oop_trunc`'s `c <= 0` needs `util_mult` 0.

*C:*
- *Arrays.*
  - The mortality table as `[sex, age]`, padded from age 0, its terminal age per sex an int
    vector (S reads `index.max()` on every call).
  - The lapse rates as `[policy_year]`, padded at 0, the last year an int cell.
  - The seven utilisation columns as `[sex, band]` with `band = age_start / 5` (18 bands), the
    top band an int cell.
  - Severity as `[stream, point]` costs and probabilities, eight streams of three to five points,
    NaN-padded, with a point count per stream.
  - The claim shape as `[bucket]`, ten amounts and shares; the 본인부담상한액 as `[decile]`,
    padded at 0.
  - The model point columns as vectors by `idx`, the nine (or ten) opening columns among them.
- *Decodes:* `sex` to a code; the five flags to int64 0/1, a blank or another value refused
  where S raises or reads it otherwise; `issue_age` and `oop_decile` to int64, refused when not
  whole. `label` stays a label that no formula reads.
- *Codes:* timings `BEF_NB` 0 to `AFT_DECR` 5; kinds `GE_IN` 0, `GE_OUT` 1, `NP_IN` 2, `NP_OUT` 3,
  `NP_THREE` 4 and `ALL` 5, the total; bands 1 to 5. One inner width, 6, serves `(t, timing)`,
  `(t, kind)`, `(y, kind)` and `(y, b)`. The severity streams take codes 0 to 7 inside `Data`'s
  arrays.
- *Sums.*
  - The claims total: five kinds non-zero in 960 of the 1,200 committed months (four in 120,
    on point 6; two in 120, on point 5). A left-to-right total differs from S's `sum` in 329,
    and 674 of 2,520 with the variants, so it is a Neumaier loop, which matches `sum` in every
    month. `claims_ann_pp(y)`'s total differs left to right in 29 of 100 point-years.
  - `reld_surcharge(y)`: up to four non-zero terms (four in 13 point-years, three in 46);
    left to right differs in 10.
  - `sev_mean`: three to five terms, equal left to right on all eight shipped streams, but S's
    `sum` compensates.
  - The band shares, equal left to right on all 310 point-years.
  - `shape_mean()` is pandas' `(share × amount).sum()`, numpy's pairwise order over ten terms.
    It equals left to right on the shipped table, and differs on 658 of 2,000 random ten-term
    tables, so it is computed in `Data` in pandas' order and held by `float.hex` where the
    orders part.
  - On Python 3.11, S's `sum` adds left to right: the 329 months are where its twins part.
  - `ge_limit_factor` and `np_limit_factor` divide `min(s × raw, L) + min((1 − s) × raw, L)` by
    `raw`, and round to 1 − 2⁻⁵³ (or 2⁻⁵²) in 24 of the 100 shipped point-years where nothing
    binds (14 on the 급여 factor, 10 on the 비급여). That is S's arithmetic, which C keeps in
    order.
- *Python left in projection cells:*
  - pandas on every call: `model_point()` and its 16 accessors, `mort_rate` (two reads),
    `lapse_rate` (two), `util_band`, `util_value`, `sev_points`, `oop_ceiling`, `shape_buckets`,
    `shape_share`, `shape_rel` and `shape_mean`;
  - generators in `sev_mean`, `claims_ann_pp(y, None)`, `claims(t, None)` and `reld_surcharge`,
    and in two compiled residuals, `check_claim_shape_resid` (three sums) and
    `check_band_shares_resid` (two);
  - lists returned by `sev_points` and `shape_buckets`, and the text returned by `sex()`;
  - text parameters: `util_value(y, column)`, `sev_points`, `sev_mean`, `paid_out_per_visit` and
    `paid_per_act` (the stream), `claims` and `claims_ann_pp` (the kind, its `kind=None`
    default a keyword), and `pols_if_at` (the timing);
  - float parameters (R14): `paid_out_per_visit(stream, floor, retain, trend)`,
    `paid_per_act(stream, trend)` and `band_of(amount)`. They become y-keyed cells (the clinic,
    hospital and 비급여 per-visit payments and the three per-act payments, which
    `check_annual_limits_resid` reads at the same arguments) and a loop inside `band_share`;
    `util_value` is inlined into its seven readers;
  - `float("inf")` in `oop_ceiling()`, text in a formula: the branch moves into `oop_trunc` on
    `nhi_covered()`.

  There is no `math` and no `round`. `proj_len()` takes `int()` of the horizon in years,
  which truncates 2.5 cycles to 144 months. Four int References are classed by M2's rule:
  `reentry_cycles`, `reentry_period` and `max_cover_age` set the frame, and `reld_start_year`
  is compared with `y`; each is refused unless whole. Powers: `**(1/12)` three times, and the
  trend's integer exponent, which M22's form guards.
- *Caches and bounds.*
  - The contract issues at 0 to 65 (`product-spec.md` [std] (3)) and covers to 보험나이 100.
    S's stated horizon is two cycles from issue.
  - At that horizon, `t` is 120 + 120 + 2 = 242 (the roll-forward's `t + 1` at C4's month
    after), `y` 1 to 10 (size 11), and every 2-D cache 6 wide.
  - If `reentry_cycles` and `reentry_period` stay parameters bounded only by the cover,
    `max_cover_age` held to the contract's 100: 1,200 months from issue at 0, `t` 1,322, `y`
    101. S lengthens the frame without a word (`reentry_cycles` 20: 720 months on the anchor,
    every check True) and truncates 2.5 cycles to 144 months, so SEC refuses either Reference
    unless whole and at least 1, and the product past the bound.
  - S enforces nothing:
    - issue age (95 projects 60 months; 100 and 101 an empty frame with every check True);
    - the menu ceilings, `annual_limit` and `visit_cap` (0 or −1 accepted: net 795% better at
      −1);
    - `oop_decile` 1 to 10, `np_share` (1.5 accepted, +325%; 0 with the rider, the rider's
      premium 0, −217%; 0.6 without it, 60% of the premium vanishing, −154%);
    - `premium` at or below 0, `clinic_share` outside [0, 1], `max_cover_age` below an issue
      age (empty frames), and the thresholds' order.
  - `proj_len()` refuses each through lower-case References (`issue_age_min` 0,
    `issue_age_max` 65, `max_cover_age_max` 100), and `Data` holds the menu ceilings and the
    shares to their domains.
- *The stack.*
  - S's count runs five cells a month: cold `net_cf(119)` runs 600 deep on every point, and
    6,000 at a 1,200-month cover.
  - The prototype runs one cell a month: 126 at the stated horizon, now or 120 months on, and
    1,206 at 1,200 months, `T − t_entry + 7`. At about 240 bytes a level that is 30 KiB, or
    283 KiB, under 1 MiB by 3.6×, so nothing is blocked by policy year.
  - The premium chain runs one cell a year, ten deep.
- *Never reached* on the shipped points: the branches the variants above add. `max_cover_age`
  binds only on the variant.

*S's own defects met:* each on S alone, on point 1 or on the heavy variant (point 10 at
`util_mult` 1,000), against its shipped net cash flow.
- `Data` validates nothing, and no bound of the product is enforced (*Caches and bounds*).
- A blank or NaN bound reads as no bound, every check passing:
  - `visit_cap` (−74.3%), `annual_limit`, `room_cap_day`, `los_days`, the three sub-limits,
    `act_limit_three`, `visit_limit_np`, `physio_gate_acts` and `max_cover_age`;
  - a NaN `cap_inpatient_retain` drops the top-up, and a NaN deductible pays nothing
    (`ded_clinic` −18.5%, `ded_np_out` −16.7%);
  - a NaN `band_thr_3` puts every claimant in band 5 (+147.9%), and a NaN `reld_start_year`
    keeps the relativity off.
- Rates past 1 give complex counts (`q`, lapse, 중지) or negative ones (the renewal decline),
  with every check True.
- Severity probabilities summing to 0.95 (+16.3%), a negative severity cost (+32.6%) and a
  negative 본인부담상한액 (−33.7% on point 8) pass every check. A lapse table with a gap, or a
  decile off the table, raises an unnamed `KeyError`.
- Four checks cannot see a NaN residual (bound-first `max(0.0, …)` and `<= tol` with no `abs`).
  Several of `check_annual_limits_resid`'s terms compare a `min` with its own bound and cannot
  fail on finite inputs; nor can `check_net_cf`, which recomputes `net_cf`'s expression. Each
  "proves wiring", as its docstring says.
- `check_pols_roll_fwd`'s absolute 1e-10 fails at 10⁶ policies, a count S never sets.
- `reld_solved` falls below 0 on heavy users (−0.045 on variant 103), the pool exceeding 1; the
  5% cap absorbs it.
- The limit factors round 1 − 2⁻⁵³ where nothing binds.

Two are S's arithmetic on inputs it accepts, kept in both models and recorded: the limit
factors' rounding, which T1 holds to S's bits on the twins, and `reld_solved` below 0, which
the cap absorbs. `check_net_cf` and the wiring terms stay as S writes them, and SEC scales
the roll-forward's tolerance. Every other is a state S should never reach, refused in SEC alone.

*Names:* none. Seven CSVs, 1,740 cells and headers, NFKC-normalised and casefolded, against 60
terms. These are the carriers, brands, products, document codes, file stems and URL host labels
`sources.md` cites, in Hangul and Latin: 삼성화재(해상보험주식회사) and Samsung Fire & Marine,
다이렉트 and 애니카/anycar, DB손해보험(주식회사) and 동부, 메리츠화재, 프로미라이프, the product
titles 실손의료비보험(2605.1), (1307.1) and 2101, `realloss`, `samsungfire`, `anycardirect`,
`idbins` and `bizxpress`, and romanisations. A probe file with ＳＡＭＳＵＮＧ in full-width and
`realloss_sum` was caught. The `provenance` cells cite [R#], [S#], [REG-R#] and [std] alone,
and name no company or product.

*S tests:* the module pins no CSV set, and its 144 tests pass with `model_point_table_sec.csv`
beside the model. But its `_swapped` helper writes six temporary CSVs beside the shipped model
in five tests (lines 1261, 1269, 1379, 1577, 1993, 2097), which a concurrent or interrupted run
leaves for the conventions to find: they move to a temporary copy. Two of krlib's conventions
fail once the SEC table is there, and a third concerns it:
- `test_every_csv_beside_the_model_is_actually_read`;
- `test_every_assumption_csv_carries_provenance`, which exempts `model_point_table.csv` alone.
  The SEC table has no `provenance` column, since the S table has none for the generator to
  extend;
- `test_provenance_cells_carry_a_citation_tag`, which would apply to any `provenance` column
  given to it.

Two failed measured, the third skips a file without the column. A generated `*_sec.csv` needs
either the exemption by name (the SEC table is a model point table, configuration) or a
`provenance` column whose every cell begins with a tag, such as `[std]`. At registration, the
`_S`-suffix test and, at EC, the `point_id`-parameter test assume S alone, as jplib's did before
J5's port, and `INPUT_FILES` needs an SEC entry.

*Decided,* each as the analysis recommended:
1. The medical cost trend moves to the valuation clock (D7, §9 item 4): its step stays at
   the policy anniversary and counts anniversaries from the valuation date, the tables read
   as the valuation date's cost level. T2 sets both trends to 0 in both models, as the
   precedent sets inflation, and a two-clocks test holds the clock at the shipped trend.
2. `prem_gross_mth_init`, the year under way's office premium, is a column (K14).
3. No year-to-date limit column: S has no such state.
4. The frame takes jplib's form: `reentry_cycles` and `reentry_period` stay parameters,
   refused unless whole and at least 1, every frame ending by `max_cover_age`, held to 100.
5. `reld_start_year` stays on the policy clock, the page saying to set it to 1 for a
   valuation after 2024-07-01.
6. The SEC table takes KR5's exemption by its key, `point_id`.
7. The band mix is five share columns, with the 무사고 share and the prior claim beside them.

M0 item 0 gives the S table a `policy_id` column, which the harness's generator requires.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx 0.33.0,
pandas 3.0.5, numpy 2.5.3, beside other analysts' runs: the 1-minute load was 1.0 to 1.2 for
S's timing and 3 to 9.3 later.

- *S's run.*
  - The read takes 0.236 s.
  - The ten points through `result_cf`, `result_pols`, `result_prem` and the ten checks take
    0.789 s: 1,200 rows, no NaN, every check True. Each point has 120 rows from `t = 0`, ten
    `result_prem()` rows and 4,388 to 4,589 cache entries (45,620 in all). Script 1.6 s wall,
    peak 147 MiB.
  - The S module: 144 passed in 2.26 s (peak 164 MiB). krlib's conventions for Medical: 29
    passed and 1 skipped in 1.39 s.
- *Cold depths,* by modelx's stack trace, each call on a model just read.
  - S's cold `net_cf(119)` runs 600 deep on all ten points, `5T + 5`: the count's chain runs
    five cells a month (`pols_if`, then `pols_if_at` at `AFT_DECR`, `BEF_RENEWAL`,
    `BEF_SUSPEND` and `BEF_LAPSE`).
  - S's other heads: `pols_if(119)` 598; `check_pols_roll_fwd_resid(119)` 599; `prem_ge_base(10)`
    and `prem_np_base(10)` 11, one cell a year; `prem_gross_mth(10)` 12; `noclaim_share(10)` 9;
    `claims_ann_pp(10)` 7; an ascending `result_cf()` 12; `check_renewal_corridor()` 5.
  - At a 1,200-month cover (`reentry_cycles` 20, issue age 0), S's cold `net_cf` runs 6,000.
  - The prototype's `BEF_NB` forms the count from its own value a month back plus that month's
    new business: one cell a month. A cold `net_cf(T)` runs `T − t_entry + 7`: 126 on the twins
    and on future rows issued 1 or 120 months on, 125 in force at 1, 67 at 59, and 1,206 at the
    1,200-month cover issued now or 120 months on. The roll-forward residual runs one more, and
    `pols_if` one less. As first written, with `BEF_NB` reading `BEF_DECR`, it ran two cells a
    month, 244.
- *Restatement,* read with pandas' default parser, as `Data` reads; the bit-for-bit figures
  read the opening columns round-trip:

  | Set | Rows | Values | Largest relative difference | Time, peak |
  |---|---|---|---|---|
  | shipped, 28 months each | 280 + 10 twins | 1,111,520 | 6.5e-14 (`net_cf` near 0, parser); 0 read round-trip | 29 s, 1.29 GiB |
  | column variants 101 to 111, 11 months each | 121 + 11 | 591,311 | 4.0e-14; 0 read round-trip | 22 s, 0.76 GiB |
  | `reld_start_year` 2, decline 0.05, age load 0.10 | 120 + 10 | 572,457 | 1.9e-14; 0 | 18 s |
  | discount cap 0, corridor 0.05, 비급여 trend 0.15 | 120 + 10 | 572,457 | 2.0e-13; 0 | 28 s |
  | `max_cover_age` 45, six points | 60 + 6 | 224,798 | 4.0e-14; 0 | 11 s |
  | 급여 trend 0.30, 비급여 −0.30, exempt share 0.5 | 120 + 10 | 572,415 | 2.1e-14; 0 | 21 s |
  | future rows, `k` in 1, 11, 12, 13, 24, 60, 119, 120 | 80 | 557,424 | 0 | 34 s, 0.83 GiB |
  | trends 0, valuation clock | 110 + 10 | 522,726 | 4.4e-14 | 38 s |

  Every check is True on every row. With `max_cover_age` 45, S gives points 4, 7, 8 and 9
  frames of −240, −60, 0 and −120 months, empty, every check True; the prototype refuses
  them.
- *Each column dropped,* to its new-business value. Remaining frame against the full state,
  and the year under way's premium:

  | Dropped | Rows | Effect |
  |---|---|---|
  | premium bases, to the issue split | 12 | the year's premium 8.7% (anchor at 13) to 53.0% (at 100) low, 57.2% on point 10 at 60; net 96 to 801% lower; point 8's loss 2.8 to 4.1% larger |
  | band mix, to all 2단계 | 12 | case M: next year's 무사고 share 0.5315 → 0, premiums +0.41 to +3.2%; at 66 and 100 the year's premium 0.17 and 0.68% low; case A: the year's premium +5.6% |
  | 무사고 share, to 0 | 12 | case M from year 3: the year's premium +5.6%; case A: not read |
  | prior claim, to 0 | 12 | case A: the renewed premium 2.2 to 13.9% low (point 8 at 48), next year's 무사고 share 0.5315 → 0.729; case M: not read |

  Every check passes on every row, as it does with the K14 history above and the D7 clock.
- *K14:* as in the opening state. The history was read from S at a 15% 비급여 trend, a 3% 급여
  trend and a 6% age loading, on seven rows (the anchor at 30, 48, 66 and 100; points 8, 10 and
  2 at 66, 66 and 61). The bases ran 8.0 to 91.1% above, and the year's premium 14.1 to 77.0%.
- *D7:* the shipped trend on the valuation clock (exponent `y − policy_year(t_entry())`),
  against S, on the remaining frame:
  - the anchor's claims −4.66% (`d` 13), −17.51% (48), −21.44% (66) and −31.89% (100), its
    premiums −0.02 to −0.43%;
  - point 8's claims −5.02 to −34.80%, its premiums −0.70 to −5.48%;
  - point 10's claims −20.43 to −82.88%.
- *T4:* `policy_count` times 2.5 changes no check. At 10⁶, 10⁸ and 10¹⁰ the roll-forward
  residual reaches 1.49e-10, 1.64e-8 and 2.61e-6 against 1e-10, failing on all 15 rows; the
  net residual stays 0.
- *Sums,* as under *C*.
- *S's defects:* 86 faulted runs (blank and out-of-range cells, NaN References, faulted
  tables), on point 1 and on variant 103, about two minutes in all.
- *Names:* 0 hits; the probe's three hits found.
- *Conventions with the SEC table beside the model:* the S module 144 passed; the conventions
  two failed, 27 passed and 1 skipped.

#### Record — M9, done 2026-12-20

Built in three commits in a worktree of their own, as KR2 and §7 ask, and landed by
fast-forward after `fad3460`, the hashes as built: `Medical_KR_S` copied with only `_name` changed (`4a1f0cf`), the enhancement (`37b0049`),
and the Phase 1 fingerprint frozen alone (`a69674f`). The worktree was fast-forwarded from
`main` to `e040224` first; the three commits, built there as `937a0e8`, `6d41ca3` and
`1cb8a50`, were rebased onto the branch's tip `b503fa8` (M0 item 0's rework, Immediate's E
step and the plan's records, none of which changes a file of `Medical_KR_S` or of its product
directory), and then onto `fad3460` (Term's review rework and §4's *Decided at the review of
M1*). The first rebase met conflicts in four shared files, each resolved keeping both sides:
the `sec_kr` matrix, now `[term_life, immediate_annuity, indemnity_medical]`; krlib's
`index.md`, Immediate's sentence and Medical's side by side; `kr_sec_support.py`'s product
specs, Immediate's helpers and entry, then Medical's; and four comments of
`test_model_conventions_kr.py`, each naming both models; the registry's header comment was
then given Medical's place beside Term's and Immediate's in the enhancement. The second met
two, the `sec_kr` job's timing comment and `index.md`'s SEC paragraph, each merged with Term's
reworked text. The review's lessons were then taken into the enhancement (*Departures*), and
the fingerprint frozen again on it, the same block byte for byte; the final gate ran on
`a69674f`. One agent built it, injecting 77 faults into scratch copies: 75 were caught by
the tests; two passed every test but the fingerprint's, which fails until the freeze, and
the tests they named were added and catch them (*Faults*).

| Step | Commits |
|---|---|
| The copy | `4a1f0cf` |
| The enhancement | `37b0049` |
| The fingerprint | `a69674f` |

`37b0049` changes 17 files, 8,935 lines added and 1,235 removed; `a69674f` adds the
fingerprint's 1,771 lines to `test_indemnity_medical_kr_sec.py` alone.

**What exists now.**
- *`Medical_KR_SEC` at stage E.*
  - `Projection` keeps all 120 of `Medical_KR_S`'s cells: 3 unchanged, 66 with a new
    docstring only, and 51 rewritten. It drops none.
  - It adds 20 cells:
    - the clocks and the count: `policy_count`, `duration_mth_init`, `duration_mth`,
      `t_entry`, `is_active`, `end_mth`, S's frame from issue, `pols_new_biz`,
      `entry_year`, the policy year of the first month on the books, and
      `policy_year_init`, the year in force entering the valuation month, whose ledger the
      opening state holds;
    - the opening state's ten accessors: `prem_ge_base_init`, `prem_np_base_init`,
      `band_share_1_init` to `band_share_5_init`, `noclaim_share_init`,
      `claims_np_rated_init` and `prem_gross_mth_init`;
    - `prem_gross_held(y)`, where the year under way's office premium is the column's.
  - Three lower-case References hold the contract's bounds, which `proj_len()` checks:
    `issue_age_min` 0, `issue_age_max` 65 and `max_cover_age_max` 100, ints. Four
    References ship as floats, `reentry_cycles` 2.0, `reentry_period` 5.0, `max_cover_age`
    100.0 and `reld_start_year` 4.0, each refused unless whole and, but the cover age, 1
    or more (§6.4, *Decided* 4 and 5).
  - `Data` keeps S's eight cells, one rewritten (`model_point_table`, reading
    `model_point_table_sec.csv` and checking it by 20 rules in turn), six with a new
    docstring, and adds seven, the cell a projection asks before it reads each of S's six
    tables, which checks it: `mort_age_first` (4 rules) and `mort_age_last`,
    `lapse_last_year` (3), `util_band_last` (4), `sev_table` (5), `shape_table` (3) and
    `oop_ceilings` (3). And three References: `future_horizon_mth`, 120, and the two
    tolerances its sums are held to, `band_share_tol` and `sev_prob_tol`, 1e-12, each
    refused unless finite.
  - The count: `pols_if_at(t, "BEF_NB")` forms month `t − 1`'s `BEF_DECR` count and takes
    it through S's four decrements in one product, in S's order, less the maturities, one
    cell a month back to `t_entry()`; 0.0 into `proj_len()`. The base premiums are one
    cell a year back to the year in force, from the columns.
  - The cost trend on the valuation clock, `(1 + g k)^(y − entry_year())` (§6.4,
    *Decided* 1); every other contractual quantity on the policy clock.
  - The checks: the six year-checks from `entry_year()`, each check reading `proj_len()`
    first; the residuals' 18 `max` terms written value first; the roll-forward's
    tolerance times `max(policy_count(), 1)`, `check_net_cf`'s unscaled, its residual
    exactly 0 at every count.
  - Docstrings: the model's, both Spaces' and every cell's on the valuation clock, the
    symbol map naming the 20 new cells, and its three slash-joined rows written one cell a
    row. No docstring of `Medical_KR_S`'s names a carrier, so none was reworded for a name.
- *The generated inputs*, by `python tools/gen_sec_points.py Medical_KR_SEC`:
  `model_point_table_sec.csv`, 30 rows: the ten twins; sixteen derived rows, (1, 6),
  (1, 12), (1, 30), (1, 36), (1, 47), (1, 60), (1, 65), (1, 119), (8, 30), (10, 61),
  (9, 13), (5, 24), (6, 48), (7, 72), (3, 60) and (4, 100); (1, 13) and (10, 120) issued
  13 and 120 months on; and the two K14 rows, (1, 66) and (1, 48), read from S under a 15%
  비급여 trend, a 3% 급여 trend and a 6% age loading. No companion. `--check`: "the
  generated files are current".
- *The SecSpec* in `kr_sec_support.py`'s product specs: `_medical_year_held`,
  `_medical_ledger`, `_medical_rated_claim`, `_medical_gross_held`, `_MEDICAL_STATE`,
  `_MEDICAL_CODED`, `_medical_c4_also` and the `"Medical_KR_SEC"` entry,
  `exempt={"result_pols"}`, `derived_refs` the two K14 rows, with the long comment in the
  precedent's form. `check_sec_harness.py`: krlib's copy agrees with uslib's over 149
  statements, 77 and 22 set aside.
- *`test_indemnity_medical_kr_sec.py`*, 5,378 lines before the fingerprint, 957 tests: T2
  on a core of 23 splices and 6 futures, a full grid of 329 splices and 33 futures, with
  `SPLICED_REFS` (both cost trends 0, `max_cover_age` 72) and nine variants; T3; the rules
  test, the years a row reads among them; the closed-form clock; the cold-depth bound, the
  count's chain and the two base premiums' at the 1,200-month cover from age 0, issued now
  and 120 months on; the chain-refusal test (its formatted-raise half); T4's roll-forward,
  `result_pols` against S, 2.5 times the count and a million policies; T5: 133 malformed
  rows, 18 of them holding the rules' order, the horizon, a point past cover, 18 points the
  contract or the frame's References do not issue, 142 domain cases (30 of the 63 accepted
  on the full grid alone), 132 References not finite (44 by default), 12 held values not
  finite (4 by default), the interface's edges, the two `Data` tolerances, 67 unreadable
  tables and 11 tables at their edges, a read below and past the mortality table, and keys
  written as floats; a frame past the lapse and utilisation tables' last rows; every state
  S reaches on the shipped, the spliced and the moved inputs; T6 and the generator's count; the two clocks; the renewal and its ledger on the
  policy clock; the committed rows against S; K14's history: the renewal ledger of the K14
  rows, five References moved at the valuation date, a renewal at it, the rated claim of
  the year closed and the 무사고 share of the year under way; the cost trend's clock against
  S re-based; the floors and the clamp kept in S's order, their inputs refused; 17
  value-first `max` terms each holding a NaN; each check failing a residual that is not a
  number, at either end of its range; the guards outside cover; the block; an extract; the
  page's unread columns; the runner, a runner outside a library and at stage E, and the
  block's sum; the docstrings and their RST; the shared tables; the core's reach; and C2.
  Its models are scoped to classes: `TestTheSplice` holds the splice's two, `TestBesideS`
  S as shipped, each closed as its class ends; the committed model is the module's.
- *The rest:*
  - `run_sec.py`, Term's runner, one point or `--block`, ASCII alone, KRW and romanized
    Korean ("silson uiryo boheom", "geubyeo", "bigeubyeo", "man nai"), with the renewal
    ledger after a point's counts; at E `--cython` stops with `build_sec_cy.py`'s message
    that the model has no `sample_sec.py`, exit 1.
  - `model-sec.md`, *In-Force Implementation Notes*, in Term's sections, every column with
    the instant it is measured at and the two cases, the departures table and the tests.
  - The registry entry, directly after `Medical_KR_S`, stage `"E"`, with its
    `INPUT_FILES`, and the header comment naming it the third SEC model registered.
  - The conventions' five entries stay empty, each comment saying why Medical needs none:
    no `EXTRA_POINT_ASSERTIONS` (S has none; the module holds the count and the ledger); no
    `CHECK_EXEMPTIONS`; not in `CLOSING_POLS_IF` (its `pols_if` is BEF_DECR); no
    `TWIN_FLOORS` (its twins are S's floats in every cell, measured at rtol 0 and atol 0);
    no `TWIN_FRAME_ENDS` (its frame ends at `end_mth()`, S's).
  - `indemnity_medical` in the `sec_kr` job's matrix, and its timing in the job's
    comment; the job test holds it.
  - krlib's `index.md`: the SEC paragraph (the valuation-clock input named for term life
    and indemnity medical, and Medical's sentence beside Term's and Immediate's) and
    Medical's row naming `Medical_KR_SEC`.
  - The generated pages: `model-sec.md`'s stub, the product index's toctree and the model's
    three autodoc pages; `gen_citation_links.py` wrote the page's `[R1]` and `[std]` links.

**Departures and precisions.**
- *The SecSpec's mid-year-6 row is (1, 65), not the analysis's (1, 66):* (1, 66) is a K14
  row, and `SecSpec` refuses a row both plain and under References of its own.
- *T2's months add 30,* mid-year 3, the first 무사고 year under way, to §6.4's *Splice
  months*, and each point's `T − 12` and `T − 1`, which differ from 108 and 119 on the
  oldest point alone. *The variants are nine:* §6.4's 101 to 104 and 106 to 110; 105,
  `trend_mult` −4, is the two-clocks test's, the splice running both trends at 0, where no
  re-rate clips; and 111, a female issued at 65 with the rider, is S point 4 itself.
- *The splice sets `max_cover_age` 72,* where §6.4's Reference variant took 45: 72 ends the
  oldest point's frame at the age ceiling, 84 months from 65, and leaves the others' at the
  re-entry horizon.
- *The comparison with S skips every year-keyed key before the year in force*
  (`_ledger_map`), and the rules test holds that no year-keyed cell is read before
  `max(1, policy_year_init())` or after the frame's last year: those years are history the
  row has no state for, and a comparison that evaluated them would leave years in the
  row's caches that the model never computes.
- *T2 cannot see a ledger column dropped,* the splice rebuilding the bases, the mix and the
  rated claim from issue in both models at the same References; the rules test (a year
  read before the ledger) and the K14 tests do, as §6.4 says no splice can.
- *`result_pols` reads the rates in cover alone,* `mort_rate(t) if is_active(t) else 0.0`,
  as Term's does, so that T3's "no rate evaluated before issue" holds; the rates guard
  themselves too.
- *`Data`'s two tolerances are refused unless finite,* beyond the plan, as jplib's
  `los_prob_tol` is: at infinity no sum could fail its rule, at NaN every sum would.
- *On an anniversary the year just ended's five shares and its 무사고 share are carried,*
  though the renewal at `t = 0` reads band 1 alone: the mix is one state, held to S's rules
  in both cases.
- *The K14 test's moved References* are `noclaim_disc` 0.05 (2.81% on the year under way,
  where S's form reprices it), `reld_disc_cap` 0.01, `reld_r2` 1.5, `age_load` 0.10 and
  `med_trend_np` 0.15: §6.4's `reld_disc_cap` 0.10 and `reld_r5` 3.0 reach no renewal
  after the valuation date, its mix drawn at the valuation date's cost level, where the cap
  is slack and band 5 empty.
- *The two-clocks test reads S re-based,* its trend formulas replaced by
  `(1 + g k)^(y − trend_year0)`, a Reference set to the row's `entry_year()`, the rows
  generated from that S: each continues it in every cell, the corridor's two clips among
  them (25% on the cell outside 국민건강보험, −25% on the anchor at `trend_mult` −4). The
  anchor at 65 claims 21.4% less over its remaining frame than S at the shipped trend, and
  collects 0.35% less in premium.
- *The every-state test's third set* is the K14 References with a renewal decline of 5% and
  the relativity from year 2: the count and every priced state move between the sets, the
  무사고 share in none, band 1 being the no-claim mass at any level.
- *Each residual `max` term is held to a NaN of its own* (17 cases, the annual limits'
  eleven terms each isolated by zeroing what else reads its input), where Term held each
  cap's: a bound-first term passed every other test (*Faults*).
- *The floors and the clamp kept in S's order* (the top-up, a visit's two, an act's two,
  the physiotherapy gate and the corridor's clamp) are held to S's code word for word and
  every input they read refused not finite, a test of its own.
- *Discount-cap prose corrected:* at the valuation date's cost level the cap does not bind
  in the year after the row at 47, so the SecSpec comment and the page say the renewal into
  year 5 at `t = 1`, where the analysis said the cap binding.
- *`Settled by Immediate's E step`'s money floor has no reader here:* no residual is rebuilt
  by a closed form from the opening state, and the splice holds every residual at 1e-9.
- *At stage E* `claims(t, kind=None)` and `claims_ann_pp(y, kind=None)` keep S's default and
  its `sum`; `shape_mean()` keeps S's pandas sum; the blank columns read NaN where unread.
- *Term's review, taken here* (§6.1, *Review and rework*; §4, *Decided at the review of
  M1*): every column `Medical_KR_S` reads with `int()`, `issue_age` and `oop_decile`, is
  refused unless whole, by name, before its `2**53` bound, a blank, a text and an infinity
  as not whole, and held by a T5 row at a half (40.5 and 6.5), as `duration_mth` is (6.5);
  the flags, read with `bool(int())`, by the rule of 0 or 1, 0.5 among its rows; and the
  frame's References at a half (2.5 cycles, a period of 0.5, a cover age of 71.5, a
  deferral of 4.5). The K14 ledger test holds every reader of the year under way's premium
  column, the commission, the maintenance expense and the ledger's report with the
  premiums. The core-reach test asks the futures for each end of the frame, the re-entry
  horizon and the age ceiling, as the splices. A frame past the tables' last rows, the
  lapse table's tenth year and the utilisation table's band from 85, which no T2 or T3 row
  reaches, the frames there ending after ten years, is held by a test of its own on S's
  oldest point run to 99 (`test_a_frame_past_the_tables_last_rows_continues_s`). No
  rounding is in the model, so none is held at a half.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed.py` (elapsed, the children's peak RSS, the 1-minute load at start
and end).
- The module by default, `-m "not cython"`, on `a69674f`: 491 passed and 466 skipped in
  109.7 s, peak 458 MiB, load 3.68 to 3.15. Within KR6's five minutes and 4.5 GiB.
- The module on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 957 passed in
  193.6 s, peak 469 MiB, load 3.06 to 2.50; on `63929d3`, before the review's lessons,
  956 in 231.6 s.
- krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), the
  conventions holding Medical_KR_SEC beside Term's and Immediate's and the job test its
  module, run whole with 10 GB available: 2,149 passed and 23 skipped in 678.8 s, peak
  7,760 MiB, load 2.50 to 4.43. The conventions' Medical cases alone (`-k Medical_KR`,
  before the rebases): 66 passed and 2 skipped in 9.3 s, peak 347 MiB.
- Twins against S at rtol 0 and atol 0: 0 mismatches on all ten, frames ending together
  (4.9 s, 224 MiB); every check True on all 30 committed points; each derived row S's frame
  from its month in every cell the trend does not reach, each future row in every cell.
- Cold depth on a model just read, at the 1,200-month cover from issue age 0: `net_cf`
  1,208 deep issued now and 120 months on, its chain plus 9; the count's head plus 5; each
  base premium 101 deep at policy year 100, its chain plus 2.
- Generated inputs: `gen_sec_points.py Medical_KR_SEC` 1.3 s, 128 MiB; `--check` 1.3 s.
  Fingerprint: frozen in 3.2 s, 244 MiB; `--check` "reproduces its fingerprint", 4.2 s.
- Names search: 53 terms from `sources.md`, the eight CSVs, the generated one among them:
  no hits. With `--extra` and §6.4 *Names*' brands, products and stems (26 more:
  삼성화재해상보험주식회사, 삼성화재, Samsung Fire & Marine, Samsung, 다이렉트, 애니카,
  anycar, DB손해보험주식회사, DB손해보험, 동부, 메리츠화재, 메리츠, 프로미라이프,
  실손의료비보험(2605.1), (1307.1) and 2101, 2605.1, 1307.1, realloss, samsungfire,
  anycardirect, idbins, bizxpress, promy, meritz, dongbu), 79 terms: no hits. The authored
  files, model, page, runner, tests and harness, searched for the same: none.
- The rest of the gate, on `a69674f`: `gen_sec_points.py --check Medical_KR_SEC` "the
  generated files are current"; `gen_sec_fingerprint.py --check Medical_KR_SEC`
  "reproduces its fingerprint"; `check_sec_harness.py` exit 0, uslib's against each of the
  three copies, krlib's with 149 compared and 77 and 22 set aside; `doccheck.py` 597 pages,
  0 warnings or errors (229.1 s, 1,764 MiB); `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run` 0 files; the job test of `test_compiled_conventions_kr.py` passes with the
  `sec_kr` matrix holding `indemnity_medical` (in the suite above).

**Faults.** 77, each injected into a scratch copy of the tree, one at a time, never
committed, by `scratchpad/m9/faults/drive.py`, each run against the module by default with
`-x` and, where it passed, the conventions' Medical cases; the first failing test is the one
recorded:
- *An opening column ignored or misread:* the ge and np bases, the 무사고 share and its
  year in force rebuilt (the rules test, a year read before the ledger); the band mix
  ignored and band 4 read as band 5 (the splice); the rated claim ignored and read a year
  short (the K14 ledger test); the office premium ignored (the core's reach, and the moved
  References' test), held on an anniversary too and in every year (the splice).
- *A contractual test on the wrong clock:* the year in force off by one, the policy month
  read as `t`, the attained age, the policy year, the renewal decline, the relativity's
  deferral off by one and the utilisation band on the valuation year (the splice); the
  entry year read at `t = 0` (T3); each trend on the policy clock (the two clocks; the rated
  claim's test) and the 비급여 trend from the year in force (the two clocks).
- *The count:* its chain two cells a month (cold depth); based at `t == 0` (T3); counting
  new business in force too (the block); new business a month late or dropped from
  BEF_DECR (T3); the roll-forward reading the next month's new business (T3), its
  tolerance unscaled (a million policies); `AFT_DECR` not zero in the last month (the
  splice).
- *The guards:* mortality unguarded (the guards outside cover); premiums unguarded and
  `result_pols`' rates unguarded (T3); claims unguarded (the rules test).
- *The checks:* a year-check from policy year 1 and the corridor's residual reading a
  renewal before the books (the rules test); a year-check a year short (the NaN residual
  test); a check reading no `proj_len()` first (not finite on every point); the indemnity's,
  the physiotherapy term's, the relativity shortfall's, the cap floor's, the rider
  per-visit term's and the corridor's rider term's `max` bound first (the NaN `max` test).
- *S's order:* the top-up's floor written value first and the corridor's clamp reordered
  (the floors test).
- *A refusal removed or misplaced:* a deductible and a tolerance not finite let through, the
  non-finite refusal after the issue age (not finite on every point); the issue age bound
  off by one (the splice), printed as set, the cycles not held whole, the cover age past its
  bound (the contract's points); past cover by a month (its test); the decline's domain, the
  retention read on the wrong scheme, the deferral not held whole and the trend's domain
  removed (the domains).
- *`Data`:* a state on new business, the year-1 mix, the rules out of order, an office
  premium blank mid-year, a 무사고 share past band 1, the ceilings and the deciles (the
  malformed rows); a lapse gap, a severity sum, a mortality rate past 1 (the unreadable
  tables); each tolerance not finite (its test); the horizon not whole (its test).
- *The generator:* the year after read, and the office premium written on anniversaries
  (the splice; T6 too).
- *The tables' last rows:* the lapse rate read past its table's last year unheld, and the
  utilisation band past its last band (the cold-depth test, its 1,200-month frame reading
  both; the frame past the tables' last rows with it).
- *Tests missing, added:* the 급여 aggregate's term of `check_annual_limits_resid` written
  bound first passed every test but the unfrozen fingerprint's: the NaN `max` test held
  only the physiotherapy term. It now holds every term of every residual a NaN can reach
  alone, 17 cases, and fails the fault, and the rider's per-visit and corridor terms, added
  as faults, with it. And the trend's domain let through at exactly 0, `1 + g k >= 0`,
  passed every test: the domains now hold `med_trend_ge` and `med_trend_np` at −1 / 4.5,
  where the stressed cell's factor is exactly 0, refused, and the float above it, read.
  A K14 test of the 무사고 share of the year under way was added by the settled rule, each
  reader of a history column held by one, the committed column being the share S gives.

**Carried into the C step and after.**
- §6.4 *C* as the note has it: the arrays, decodes, codes (one inner width, 6), the
  Neumaier sums held to S by `float.hex` (the claims' total and `claims_ann_pp`'s,
  `reld_surcharge` and `sev_mean`), `shape_mean()` in pandas' order, the float-parameter
  cells made y-keyed cells (`paid_out_per_visit`, `paid_per_act`) or a loop (`band_of`),
  `util_value` inlined, the lists `sev_points` and `shape_buckets`, `float("inf")` in
  `oop_ceiling` moved into `oop_trunc`, and the caches (`t` 1,322, `y` 101).
- The two blank columns, `claims_np_rated_init` and `prem_gross_mth_init`, to a value and a
  flag (R8), as the C step's form reads 0.0 where blank.
- The chain-refusal test's string-constant half, once the timings and kinds are codes.
- The two-clocks test replaces S's trend formulas, which a compiled model cannot; the C
  step keeps it on modelx's S and compares the compiled rows with it.
- The NaN `max` and residual tests replace formulas too, as Term's do: the C step's
  compiled refusals and its form hold them there.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *The mid-year-6 row as (1, 65),* the K14 row holding (1, 66): recommend keeping it, both
   mid-year 6 and the row the page's examples use.
2. *Nine variants,* 105 moved to the two-clocks test and 111 dropped as S point 4 itself:
   recommend keeping it; the core's reach and the two-clocks test hold both clips.
3. *`max_cover_age` 72 in the splice,* one age-ceiling frame where §6.4's 45 gave six:
   recommend keeping it, the core reaching both ends of the frame.
4. *Every year before the year in force skipped in comparisons with S,* and held unread by
   the rules test: recommend it as the form for every krlib product whose state is a
   year-keyed ledger.
5. *`Data`'s tolerances refused unless finite:* recommend carrying the rule to every krlib
   `Data` Reference a sum is held to.

*Decided,* on the builder's five questions, each as it recommended:
1. The mid-year-6 row is (1, 65), and (1, 66) stays the K14 row: SecSpec refuses a row that
   is both plain and under References of its own.
2. Nine variants: 105, `trend_mult` −4, is the two-clocks test's, the splice running both
   trends at 0; 111 was S point 4 itself.
3. `max_cover_age` 72 in the splice, one frame at the age ceiling and the rest at the
   re-entry horizon, the core reaching both ends.
4. A year-keyed ledger's years before the year in force are skipped in the comparisons with
   S, and the rules test holds that no year-keyed cell is read before
   `max(1, policy_year_init())` or past the frame's last year; the form binds every later
   krlib product whose state is a year-keyed ledger (§4, *Settled by Medical's E step*).
5. A `Data` Reference that a sum is held to, a tolerance (`band_share_tol`,
   `sev_prob_tol`), is refused unless finite, as jplib's `los_prob_tol`, in every later
   krlib product (§4, *Settled by Medical's E step*).

**Review and rework.**
- *The review* (`reviews/M9.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk`, `4a1f0cf` (the copy), `37b0049` (the E step) and
  `a69674f` (the fingerprint), and the plan's record of them as `2272cd0` gives it (§6.4,
  *Record — M9* with its *Decided* list, and §4's *Settled by Medical's E step*), against
  the brief, the prompt, the plan (§0, §1, §2, §4, §5, §6.4 with its note, *Decided* list
  and *Measurements*, §6.1's *Review and rework*), the analyst's notes, JPLIB-SEC-PLAN.md
  §4 whole with its §6.6 and *Record — M9*'s *Review and rework*, and CLAUDE.md's two
  rules, and injected 28 faults into copies of its own.
  - It re-derived every committed column from S's reports bit for bit, restated 60 rows
    of its own at months, on variants and under References the grid does not hold (a
    144-month frame and the shipped trends on a re-based S among them), 215,814 values,
    the worst 1.5e-14 relative, held the ten twins to S at rtol 0 and atol 0 in all 46,810
    values S caches, and re-ran the gate, with the record's counts. No number is wrong.
  - Its eight findings: one defect in what the model refuses (1), four gaps in what the
    tests hold (2 to 5), two in prose (6, 7) and one in the plan (8). Of its 28 faults, 16
    were caught, every one by the default run and a test meant for it, and 12, R01 to R03,
    R05, R16, R17 to R22 and R29, passed the default run, the full grid and the
    conventions' Medical cases alike, under findings 2 to 5. The builder's five decisions
    stand; decision 4, as §4 states it, takes finding 2's sharper bound.
- *How each was closed*, in three commits on `c3ebc9a`, the branch's tip, landed by
  fast-forward, the hashes as rebased and landed. M9's commits had landed by fast-forward, so the worktree, clean at `a69674f`,
  was fast-forwarded to `d9f4c69` (the plan's records, Immediate's review rework, §4's
  *Decided at the review of M15*, and the plan's finding 8 closed with §4's ledger rule
  restated), and, the rework then uncommitted in its working tree, to `0418ed4`
  (WholeLife's E step, `ecabaf1` to `3cf1ea3`, T1's release, `4f224e9`, and K21's note).
  The commits were built there, `70dd6dd`, `5ed5608` and `4d22ed3`, and rebased as the
  coordinator asked, onto `86ca469` (VA's E step, `2400e09` to `c74f671`, and its record),
  as `b9fba72`, `b7a5639` and `0db5dfe`, and onto `c3ebc9a` (Term's C step, `df94277`, and
  its record), each without a conflict: no tip touches a file the rework touches, so every
  shared file keeps both sides as the tip has them, and the rework's files are byte for
  byte as built. The tip's §4 rules met: *Decided at the review of M1* (no column of
  Medical's read with `int()` is accepted unless whole, rules 4 and 8, unchanged);
  *Settled by Medical's E step* as `d9f4c69` restates it (finding 2 below); and *Decided
  at the review of M15* (the floors below). No formula of `Projection` moves, and no
  committed number: `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` are
  clean on the final tree.

  | Finding | Commit |
  |---|---|
  | 1, a band mix or a 무사고 share a point without the rider cannot hold | `9a12722` |
  | 2 to 5, the tests, and §4's floor | `63614b3` |
  | 6 and 7, prose | `09acb0b` |
  | 8, the plan's | `d9f4c69`, the orchestrator's |

  - *Finding 1* (`9a12722`). Without the rider a point's rated 비급여 claim is 0 in every
    year, so from the second policy year `Medical_KR_S` holds every contract in 1단계,
    bands 2 to 5 at exactly 0 and band 1 at the claim-shape shares' sum, 1 on the shipped
    table, and, with the 무사고 할인, the 무사고 share from the third year at band 1's
    square. `Data` held the rider's base and the rated claim at 0 there (rules 16 and 19)
    but not the mix: row 22 with the discount and a year-2 mix of 0.5, 0.5, 0, 0, 0 was
    read, and its renewal at `t = 0` priced year 3 at ₩5,023.89 against S's ₩4,759.48,
    every check True. Rule 17 now refuses, on a point in force without the rider past its
    first policy year, a share of bands 2 to 5 other than 0 ("band_share_2_init to
    band_share_5_init must be 0 on a point without the rider past its first policy year,
    whose rated claim is 0, every contract at 1단계"), the sum then holding band 1 to 1
    within `band_share_tol`; and rule 18, on such a point holding the discount from the
    third year, a 무사고 share off band 1's square by more than `band_share_tol`. Each is
    the last refusal of its rule. The review offered the other way too, `noclaim_on` 1
    refused without the rider; the rules were taken instead, since S reaches that
    combination and `Data` holds what S holds in every state it reaches (JPLIB-SEC-PLAN.md
    §4, *Decided at the review of M13*), where refusing it would decide a term of the
    contract nothing in the analysis decides. The square is held within the tolerance, not
    exactly: each band-1 share comes back from the CSV within an ulp, and a band 1 off 1 by
    half the tolerance has a square, 0.9999999999989999, that no text pandas' default
    parser reads back exactly. `MALFORMED` gains the review's mix, a 5단계 share one float
    above 0, a 무사고 share of 0.5 off the square and one off it by twice the tolerance
    (row 22 moved to 36, its third year's anniversary, with the discount), and five rows
    holding the two refusals in their order: after the sum and the first-year mix in rule
    17, before rule 18's first, after rule 18's 0 without the discount (two rows, the two
    unable to meet on one), and before rule 19. The edges test reads row 22 at 36 with the
    discount and a 무사고 share off the square by half the tolerance, every check True, its
    renewal at `t = 0` pricing year 4's at 1.0, band 1's square. The every-state test
    reads a fourth set of inputs, S as shipped with point 5, its one point without the
    rider, holding the discount, restated at its own months: no state refused, bands 2 to
    5 exactly 0 and band 1 exactly 1 from month 13, the 무사고 share 1 from month 25, and
    the 무사고 share and the year under way's office premium the only states apart from the
    shipped set's. `Data`'s docstring and `model-sec.md`'s interface table and rules say so.
  - *Finding 2* (`63614b3`). On a point valued on an anniversary, `policy_year_init()` is
    the year just ended and `entry_year()` the year renewing at `t = 0`; the rules test
    bounded every year-keyed cell at `max(1, policy_year_init())`, so the year just ended
    was open to all of them. Now (`LEDGER`, `_first_years`) the ledger's own cells, the two
    bases, the band mix and the rated claim, are bounded there, and every other year-keyed
    cell at `entry_year()`, as §4 restates the rule in `d9f4c69`; the comparisons with S
    skip what the rules forbid (`_ledger_map`), so that no comparison leaves the year just
    ended in a row's caches. On the committed rows a fresh model reads before
    `entry_year()` the ledger's cells alone, at the year just ended of the eight valued on
    an anniversary (`m9r/years_read.py`): both bases and the rated claim on each, and the
    band mix on the six whose renewal at `t = 0` prices a 무사고 share from band 1 (not row
    12, renewing into year 2, nor row 22, without the discount). A new test,
    `test_a_point_valued_on_an_anniversary_prices_from_the_year_it_renews`, reads those
    eight afresh: `result_prem()` opens at `entry_year()`, every check True, and no cell
    outside `LEDGER`, no check's residual among them, holds an earlier year, while both
    bases hold the year just ended. The NaN-residual test gives each check over policy
    years a residual NaN in the year before its range alone (`NAN_OUTSIDE`,
    `_nan_before_the_first_year`), and each is True on all 30 committed points, the eight
    anniversaries holding the NaN in the year just ended: the docstring's sentence now
    names what it holds.
  - *Finding 3* (`63614b3`). `NAN_MAXES` gains the corridor's two terms on the anchor
    valued at 60, row 16: each unit's base NaN in year 6, `entry_year()`, and the point's
    own re-rated inside the corridor in every other year, `check_renewal_corridor_resid(6)`
    NaN and the check False. The anniversary test asks besides that the corridor's
    residual at `entry_year()` read `prem_ge_base` and `prem_np_base` at the year just
    ended, as modelx's dependency graph records it. `NAN_MAXES` holds 19 cases: 16 of the
    residuals' 18 `max` terms on the anchor's twin, the band shares' and the claim shape's
    reached through their sums, `reld_one`'s floor, and the corridor's two again at the
    renewal at `t = 0`.
  - *Finding 4* (`63614b3`). Each of `Data`'s ranges the review found held far off is
    refused one float past its edge, every value read back exactly by pandas' default
    parser (`math.nextafter`): in `MALFORMED` the annual limit past ₩50,000,000 and the
    per-visit cap past ₩200,000, the clinic share and the utilisation multiplier below 0,
    the suspension rate past 1 and below 0, each of the five band shares below 0 and past
    1, the 무사고 share past band 1's (0.7290120000000001) and below 0, and the rated claim
    below 0; in `UNREADABLE` the admission rate, a claim amount and a shape share below 0,
    a severity probability and a shape share past 1, and a severity cost and a severity
    probability below 0. Each value held far off became the float past, but the severity
    cost of −1, kept for its comment (§6.4: +32.6% on point 1) beside the new case; the
    suspension rate below 0, the four band shares but band 3 below 0 and but band 1 past
    1, and the probability below 0 are cases new. Each edge stays read: the shipped
    ceilings, the edges test's mixes, shares and rates, and `TABLE_EDGES`.
  - *Finding 5* (`63614b3`). `NOT_ISSUED` gains four rows, each breaking two of
    `proj_len()`'s stretches either side of a boundary and named by the first: an issue
    age of 66 under a renewal decline not a number (the References not finite, then the
    issue age); an issue age of 66 under two and a half cycles (the issue age, then the
    frame's References); two and a half cycles on point 26 under `max_cover_age` 72, past
    its cover too (the frame's, then past cover); and point 26 past its cover under a
    renewal decline of 1.5 (past cover, then the domains).
  - *§4's money-residual floor* (*Decided at the review of M15*). The splice compared all
    ten residuals at the harness's 1e-9, above the 1e-10 to which `check_annual_limits`,
    `check_indemnity` and `check_oop_ceiling`, three of the four in money, hold theirs: the
    floor compared nothing their bools do not. Each residual is now compared, with S and in
    T4, at one tenth of its check's tolerance (`RESIDUAL_FLOORS`, `_residual_floor`):
    1e-11 for the seven checks at `roll_fwd_tol`, the roll-forward's times
    `max(policy_count(), 1)` as its check scales, 1e-7 for `check_net_cf` at `cash_tol`,
    and 1e-10 for `check_claim_shape` at `shape_tol`. §4 binds the money residuals; the
    module takes the rule for all ten, since every check holds its residual to a tolerance
    the old floor sat above or at, and the measured partings allow it. The largest parting
    the full grid measures (`m9r/partings_plugin.py` over every comparison with S under
    `KRLIB_SEC_FULL=1`, 957 tests, and `m9r/t4_partings.py` over T4's count against 2.5
    times it on every committed point) is the roll-forward's, 3.5e-18 against S (point 4
    restated at 1) and 6.2e-16 in T4 (point 9), each over a thousand times inside its
    floor; the other nine, the four in money among them, are S's to the bit wherever
    compared. The comment above `RESIDUALS` states the floors, the checks' tolerances and
    the partings, and `test_each_residual_floor_sits_inside_its_checks_tolerance` pins the
    floors to the shipped tolerances. A residual 5e-11 off inside its check's tolerance
    (O10 below) passes the pre-rework module's default run whole, 491 passed and 466
    skipped, and fails every core splice at the new floor.
  - *Finding 6* (`09acb0b`). `model-sec.md`'s *Two clocks*: "every cell the two models
    share agrees at every argument `Medical_KR_S` evaluates in projecting them, but ...",
    as Term's page and the `Projection` docstring read.
  - *Finding 7* (`09acb0b`). `premium_mth_pp`'s docstring: on a point in force the
    recursion runs from the bases of the year in force, and a year under way pays the
    office premium the point carries, "so this column, and `np_share`, are read by a point
    not yet in force alone".
  - *Finding 8*, the plan's, was closed by the orchestrator in `d9f4c69`, with §4's ledger
    rule restated as finding 2's fix gives it, which `63614b3` implements.
  - The module's docstring and `model-sec.md`'s *Tests* name the new holds.
- *Corrections to the record* (`records/M9.md`, the plan's *Record — M9*), which this
  rework does not edit:
  - *What exists now*, the test module: "5,378 lines before the fingerprint, 957 tests"
    reads 5,720 lines before the fingerprint and 7,490 with it, 985 tests; "133
    malformed rows, 18 of them holding the rules' order" reads 151 and 23; "18 points the
    contract or the frame's References do not issue" reads 22, four holding `proj_len()`'s
    order; "67 unreadable tables" reads 69; "17 value-first `max` terms each holding a NaN"
    reads 19 cases, 16 of the residuals' 18 `max` terms, `reld_one`'s floor and the
    corridor's two again at the renewal at `t = 0` (the review's count of the 17); "every
    state S reaches on the shipped, the spliced and the moved inputs" gains "and with the
    무사고 할인 on the point without the rider"; and the anniversary test and the floors'
    test are among them.
  - `Data`'s rules 17 and 18 gain the parts above (finding 1); the rule count stays 20.
  - *The rest*: "the rules test holds that no year-keyed cell is read before `max(1,
    policy_year_init())`" reads "before `entry_year()`, but the ledger's own cells, the
    bases, the band mix and the rated claim, before `max(1, policy_year_init())`, the year
    just ended on an anniversary" (finding 2; §4 as `d9f4c69` restates it).
  - *The rest*: "*Settled by Immediate's E step*'s money floor has no reader here ... the
    splice holds every residual at 1e-9" reads "each residual is compared at one tenth of
    its check's tolerance, §4's *Decided at the review of M15* taken for all ten, the
    largest parting 3.5e-18 (the roll-forward's), the four money residuals S's to the bit".
  - *Decisions asked of the orchestrator*, 4: decided as §4 restates it in `d9f4c69`.
- *The rework's faults*, 23, each injected into a copy of its own of the final tree, `git
  archive 09acb0b` (`m9r/faults/drive.py`, hard links but for the file it edits, which is
  unlinked and written afresh, the copy restored after each), never into the worktree,
  and run against the tests meant to catch it by `-k` on the default selection, without
  `-x`, so that every such test failing is listed. All 23 were caught by those tests, the
  same tests failing as on the trees before each rebase, `0db5dfe` and `4d22ed3`, and on
  `0ec6e8f`, the tests before their prose was tidied; the times are the final tree's, at
  loads of 5 to 6:
  - *The review's twelve, re-run as it wrote them*:
    - R01, the corridor's renewal at `t = 0` on an anniversary unmeasured (`y <=
      entry_year()`): `NAN_MAXES`' two corridor cases at year 6 ("loses a NaN:
      check_renewal_corridor_resid(6,) = 0.0") and the anniversary test, 8 s;
    - R02, `check_annual_limits` from `max(1, policy_year_init())`: the rules test (core:
      "years read before the first the row reads", `point1-d12` first), the NaN-residual
      test's year before the range, and the anniversary test, 22 s;
    - R03, the same for `check_band_shares`: the same three, 20 s;
    - R05, `result_prem` from `max(1, policy_year_init())`: the rules test and the
      anniversary test, row 12's report opening at year 1, the year just ended, 9 s;
    - R16, the issue age refused after the frame's References: `NOT_ISSUED`'s issue age of
      66 under two and a half cycles, named by the cycles, 12 s;
    - R17, the band shares accepted 1e-12 past 0 and 1: `MALFORMED`'s ten one-float band
      cases, 11 s;
    - R18, the 무사고 share accepted 1e-9 past band 1's: its float past band 1's, 11 s;
    - R19, the ceilings accepted half a won past: the annual limit's and the per-visit
      cap's floats past, 13 s;
    - R20, a rated claim accepted 1e-9 below 0: its float below 0, 13 s;
    - R21, a utilisation multiplier accepted 1e-12 below 0: its float below 0, 11 s;
    - R22, a claim-shape amount accepted 1e-9 below 0: `UNREADABLE`'s float below 0,
      23 s;
    - R29, the past-cover refusal after the domains: `NOT_ISSUED`'s point 26 past its
      cover under a decline of 1.5, named by the decline, 16 s.
  - *The rework's own eleven*:
    - O01, rule 17's rider check on band 2 alone: `MALFORMED`'s 5단계 share one float
      above 0, 17 s;
    - O02, rule 17's rider check from the third year: the review's mix at 24 and two of
      the order rows, 13 s;
    - O03, rule 18's square held exactly: the edges test, row 22 refused, 11 s;
    - O04, rule 18's square held to 1e-9: the share off it by twice the tolerance, 12 s;
    - O05, rule 18's square from the first year, the discount elected: the every-state
      test, S point 5's year-2 states refused, 26 s;
    - O06, rule 17's rider check made before its first-year check: the order row of the
      two, named by the rider's, 13 s;
    - O07, `check_relativity_neutral` from `max(1, policy_year_init())`: the rules test,
      the NaN-residual test and the anniversary test, 24 s;
    - O08, `check_oop_ceiling` from policy year 1: the same three, 25 s;
    - O09, the corridor measuring the year in force against the year before it, which
      moves no number: the rules test, `prem_ge_base` read a year before the ledger on
      the mid-year rows, 13 s;
    - O10, the band shares' residual 5e-11 off, inside its check's 1e-10: every core
      splice, 23, at the floor of 1e-11, 15 s; on the pre-rework tree, `0418ed4`, the
      module's default run passes it whole;
    - O11, the issue age refused before the References not finite: `NOT_ISSUED`'s issue
      age of 66 under a renewal decline not a number, 15 s.
- *The gate on `09acb0b`*, the rebased final tree, on the shared 4-CPU Linux machine,
  Python 3.13, each run alone of this agent's, other agents' runs beside them, loads 3 to
  8, `free -g` checked first, the full grid and the suite through the slots of
  `scratchpad/bin/heavy.sh` (`scratchpad/bin/timed.py`, and `timed_cpu.py`, which adds the
  run's CPU time; logs in `m9r/gate3/`, and the same runs on `0db5dfe` and `4d22ed3`,
  before the rebases, in `m9r/gate2/` and `m9r/gate/`, with the same counts):
  - the module by default, `-m "not cython"`: 519 passed and 466 skipped (M9's 491 and
    466; the 28 more are `MALFORMED`'s 18, `NOT_ISSUED`'s 4, `UNREADABLE`'s 2,
    `NAN_MAXES`' 2, the anniversary test and the floors' test) in 238.8 s wall and 166.0 s
    CPU, peak 457 MiB, load 4.71 to 5.57, within KR6's five minutes and 4.5 GiB (on
    `0db5dfe` 215.3 s and 178.4 s CPU, on `4d22ed3` 205.2 s and 156.0 s); the pre-rework
    module, `0418ed4`'s with O10 injected, a constant added to one residual, took 187.2 s
    at load 4.4 to 5.3;
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 985 passed (M9's 957, the
    same 28 more) in 359.4 s wall and 287.8 s CPU, peak 467 MiB, load 6.59 to 5.98 (on
    `0db5dfe` 325.7 s, on `4d22ed3` 414.2 s);
  - krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), in one
    process holding both of `heavy.sh`'s slots, 14 GB available at its start: 2,237 passed
    and 16 skipped, 4 deselected as compiled, in 1,195.8 s wall and 1,145.2 s CPU, peak
    7,160 MiB, load 2.66 to 3.20, the conventions' cases of every registered model,
    `Medical_KR_SEC`'s among them, and the `sec_kr` job's wiring test. On `4d22ed3`,
    before the slots, the suite in one process, started with 12 GB available, was killed
    by the kernel at 451.8 s (peak 4,769 MiB) as other agents' runs grew beside it, and
    the parts then run passed (every module but the conventions, 1,750 passed and 9 skipped
    in 577.1 s, peak 3,358 MiB; the conventions' cases of six models, each alone, before
    the rebase stopped them);
  - `gen_sec_points.py --check Medical_KR_SEC`: "the generated files are current", 4.3 s,
    128 MiB; `gen_sec_fingerprint.py --check Medical_KR_SEC`: "reproduces its
    fingerprint", 11.0 s, 238 MiB; no number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 38 set
    aside (22 at M9; WholeLife's, VA's and Term's C step's specs since), uklib's and
    jplib's as before;
  - `doccheck.py`: 605 pages, 0 warnings or errors, in 556.0 s, peak 1,762 MiB, load 7.70
    to 8.28 (601 on `4d22ed3`, 391.9 s);
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files, the rework adding no
    cell; `md_lint.py lifelib/libraries/krlib`: 0;
  - the twins against S at rtol 0 and atol 0 (`m9/exact.py`): none apart on all ten, the
    frames ending together, 10.0 s, 224 MiB;
  - the names search: no CSV changed (`c3ebc9a..09acb0b`); `names_search.py` over the
    product's eight CSVs, the generated one among them: 53 terms of `sources.md`, and 104
    with §6.4 *Names*' 26 by `--extra`, no hit; the 104, NFKC-normalised and casefolded, in
    the 490 lines the three commits add: one, 본인부담상한제, the public out-of-pocket
    ceiling scheme, in the floors' comment, as the review found it in the E step's files;
    no company or product.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *The floors taken for every residual.* §4's *Decided at the review of M15* binds the
     money residuals; this module compares all ten at a tenth of their checks'
     tolerances, the count's, the shares' and the inputs' among them, where Immediate's
     and WholeLife's modules keep their counts' at the harness's 1e-9, above
     `roll_fwd_tol`'s 1e-10. Recommend §4 extend the rule to every residual a check holds
     below 1e-9, as a floor at or above the tolerance compares nothing the check's bool
     does not (O10), as VA's E step holds its count's at 1e-11 (§6.9, *Record — M17*,
     *Departures and precisions*, 13). Taking the rule whole raises `check_net_cf`'s
     floor from 1e-9 to 1e-7, a tenth of `cash_tol`, on a residual that is an identity on
     the same values and parts by nothing.
  2. *Finding 1 by `Data`'s rules,* not by refusing `noclaim_on` 1 without the rider:
     recommend keeping it; should the product's analysis decide that the 무사고 할인 is
     the rider's alone, the refusal can follow in `Data` alone, no committed point holding
     the combination.
- *Landed* (`9a12722`, `63614b3`, `09acb0b`), the coordinator's checks on the branch's tip:
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Medical_KR_SEC`,
  current and reproduced; `check_sec_harness.py`, exit 0.
- *Decided*, on the rework's two questions, each as it recommended: §4's floor rule takes
  every residual a check holds, the count's and the shares' with the money's, each floored
  at a tenth of its check's tolerance (§4, *Decided at the review of M15*, as extended
  here); the products already landed take it at their next step (WholeLife's review
  rework, Immediate's and VA's C steps). And finding 1 stays closed by `Data`'s rules.

#### Record — M10, the C step done 2026-12-22, its C6 to come

To be built in two commits in a worktree of its own, after the Phase 1 fingerprint, which M9
froze, as KR2 and §7 ask: the C step, `a3fd5ab`, on `aa14748`, the branch's tip, landed by
fast-forward, the hash as built; and its docs with C6, not made, since the machine's 1-minute load stayed
above 2 throughout, six agents' suites, builds and fault runs sharing it (§7; §6.1's
*Record — M2*, *Decided* 5; *Remains*).

The work began on `380ee1e` (the worktree fast-forwarded to it) and was rebased three times:
- as a `WIP` commit onto `ef26631`, WholeLife's rework gate note and Pension's E step,
  keeping both sides of `kr_registry.py`'s comment (the SEC models in order, Medical's move
  to "EC" beside Pension's entry), `kr_sec_support.py`, the workflow (Pension's `sec_kr`
  leg beside Medical's `cython_kr` shard and 3.11 node ids), the conventions and
  `index.md` merging alone; the C step's commit was made there, `ea2fdfe`;
- onto `ad568a6`, CI's E step, keeping both sides of `kr_registry.py`'s comment again
  (CI_KR_SEC the ninth), `kr_sec_support.py`, `test_model_conventions_kr.py` (CI's
  `TWIN_FLOORS` entry beside Medical's comment), the workflow and `index.md` merging
  alone, as `fa257df`;
- onto `aa14748`, VA's review rework, without a conflict: VA's files, a comment in
  `test_model_conventions_kr.py` and one on the `sec_kr` job.
The gate ran on the rebased commits, the checks a shared file's change could reach again
after each rebase (*Gate*).

Term's C-step review (`reviews/M2.md`) was read before the build, and each gap it found in
Term's was checked here before the gate (*Term's review, read against this step*). One
agent built it, its context compacted once midway, injecting 22 faults, all caught
(*Faults*).

| Step | Commits |
|---|---|
| The C step | `a3fd5ab` |
| Its docs, with C6 | not yet made (*Remains*) |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
Term's and Immediate's did. The C step's commit is green (*Gate*).

**What exists now.**
- *`Medical_KR_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 140 cells, keyed by `idx`: stage E's 140 less the eight that read a
    text, a float or a list (`util_value`, `sev_points`, `paid_out_per_visit`,
    `paid_per_act`, `shape_buckets`, `shape_share`, `shape_rel`, `band_of`), each written
    out where it is read, and `point_id`, the decoded `sex_code` and the six payments of a
    policy year, `paid_clinic_visit(y)`, `paid_hospital_visit(y)`, `paid_np_visit(y)`,
    `paid_physio_act(y)`, `paid_inject_act(y)` and `paid_mri_act(y)` (*Departures*). Its
    References: `idx` where `point_id` was, and the twenty codes.
  - 135 compile to C: 18 `bint`, 14 `long long`, 103 `double`, each caching in a C scalar
    or a C array. The five that stay Python are `model_point` and the three reports,
    `object`, and the label `sex`, `str`. The ten checks compile, `bint`.
  - Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `BEF_SUSPEND` 3,
    `BEF_RENEWAL` 4 and `AFT_DECR` 5; kinds `GE_IN` 0, `GE_OUT` 1, `NP_IN` 2, `NP_OUT` 3,
    `NP_THREE` 4 and `ALL` 5, the totals S spelt `claims(t)` and `claims_ann_pp(y)`;
    streams `SEV_GE_IN` 0 to `SEV_MRI` 7, a stream's name in capitals after `SEV_`, since
    the kinds share two of its names. One inner width, 6, for the four 2-D caches, `(t,
    timing)`, `(t, kind)`, `(y, kind)` and `(y, b)`; every timing and kind inside it is a
    code its cell takes, `band_share` answers 0.0 at band 0, as `Medical_KR_S`'s does, and
    `band_relativity` refuses the bands 0 and 1 inside its cache of 6, `Medical_KR_S`'s
    `band 1 is solved, not tabulated`.
  - The three age bounds and `Data`'s horizon are ints; the frame's References, the
    deductibles, caps, limits, rates and tolerances floats.
  - `Data` has 63 cells: eleven that stay Python, `input_dir`, the seven readers
    (`model_point_table`, `mort_table`, `lapse_table`, `utilisation_table`,
    `severity_table`, `claim_shape_table`, `oop_ceiling_table`) and the three checks a
    reader's array is built from (`sev_table`, `shape_table`, `oop_ceilings`); and 52 int64
    or float64 vectors, arrays, extents and counts and the shape table's mean, which its
    docstring tables:
    - each model point attribute a projection cell reads, 31 vectors by point: the label,
      the sex decoded (`sex_code`), the five flags, the numbers, and the ten opening-state
      columns, 0.0 where blank, two beside a flag, `has_claims_np_rated_init` and
      `has_prem_gross_mth_init` (R8);
    - the mortality table `[sex, age]`, 2 × 111, held from the table's first age, 0, with
      its first and last ages; the lapse table `[policy year]`, 10, with its last year;
      seven utilisation arrays `[sex, band]`, 2 × 18, one a column, with the last band; the
      severity table's `sev_cost` and `sev_prob` `[stream, point]`, 8 × 5 as shipped,
      padded with NaN past each stream's count, beside `sev_count`; the claim-shape
      table's `shape_share` and `shape_amount` by position, 10, beside `shape_count` and
      `shape_mean`, pandas' sum; and the 본인부담상한제 `[decile]`, 10.
  - A compiled `Projection` ItemSpace is 646,816 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the three reports and the ten checks on every committed
    point, then `model_point`, `sex`, `point_id` and, in every month and the month after
    the frame, the count at `AFT_DECR`, and sets a recursion limit of 10,000, four times
    the export's measured 2,445, rounded up to the thousand;
  - `spec_sec.py`: `t` 1,322, `(t, timing)` and `(t, kind)` 1,322 × 6, `y` 101, `(y,
    kind)` and `(y, b)` 101 × 6, `b` 6 and `stream` 8, §6.4's `t` and `y` and the codes'
    widths, derived in its comment from `issue_age_min`, `max_cover_age_max` and
    `future_horizon_mth`, every cell of each parameter named, and held there by a test;
  - `run_sec.py`'s docstring at stage EC (`--cython` builds and runs from this step);
  - in `model-sec.md`, *The compiled model*, in six subsections, *Speed* to come, and the
    page's status, *Run it* (`--cython`, `Projection[16]`), the departures' count and the
    tests brought to stage EC.
- *Tests.* Medical's module gains a representation section, 18 tests and 26 cases, before
  the fingerprint, and a compiled section after it, 14 tests and 19 cases marked `cython`
  and one that needs none, the label test on an extract; and in `TestTheSplice` C4 on the
  splice grid, marked `cython`, and the also's codes test, which needs no compiler. With
  C3, C4 and the release of `test_compiled_conventions_kr.py`, the `indemnity_medical`
  shard runs 23. The module collects 1,033.
  - The representation section: the sums' guard and its test; `claims(t, ALL)` and
    `claims_ann_pp(y, ALL)` against their rows' own kinds by `float.hex` in every month,
    the month after and every policy year of every committed point, twin and variant, none,
    two, four and five kinds paid together counted, then against S's totals on the twins;
    S's order written out on two rows of the test's own where the reverse parts, a month's
    and a year's; S's infinity where the 3대비급여 passes the largest float and where a
    severity mean does from finite terms; each stream's mean, the pool and the two
    residuals' sums against S's by `float.hex`, after 1e-12 (a residual at its floor), on a
    claim-shape table whose sums show their compensation, severity streams whose order
    and compensation show, and relativities whose pool's order shows; the claim-shape
    mean in pandas' order on a table where a left-to-right sum parts; every decode on every
    value; every array on tables that move it; the padding and each reader at its edges on
    an extract labelled otherwise; the mortality array from the table's first age on a
    table moved by `2**40`; the vectors' dtypes; the docstring tables' shapes, sources and
    the *Codes* table's values; every parameterless cell a Python number; the spec's sizes
    and the cells each sizes, and the sample's limit, against their comments; the runner's
    rebuild; what the vectors cannot hold and a code no cell takes, the first past each;
    the two overflows against S's `OverflowError`, and two bases not finite.
  - The compiled section: C4 at the contract's extremes, the reach asserted in modelx
    first (`t` 1,321, `y` 100, `b` 5, `stream` 7), where the caps bind (S's points and the
    nine variants as twins), at the interface's edges (a point counting no policy among
    them), on the two clocks' rows, at the two infinite rows, on the five rows where an
    order or a compensation shows, on tables that move every array and on keys written as
    floats, each passing `_medical_c4_also`; the compiled mortality array; a residual NaN
    from each accepted NaN input reaching its check; the refusals message for message
    (every in-force refusal, the compiled-only `IndexError`s, the bands inside the caches,
    the `idx` edges, the unheld int References), the label of every refusal naming a
    point on an extract; the deepest cold call of each chain head on a 1 MiB thread and on
    the main thread; a Reference set late; the runner compiled, and its refusal of a
    directory with no build. And C4 on the splice grid in chunks of 20, the full grid's
    381 rows under `KRLIB_SEC_FULL=1`.
  - The module's other changes: the two K14 tests' NaN assertions read 0.0 beside the
    flag; the outside-cover scan asks `claims(t, ALL)`; the chain-refusal test refuses
    every other string constant, the half M9 carried (uklib's form whole); the runner's
    stage-E test half dropped; the interface edges' edit a function the compiled test
    shares (`_interface_edges`); the floors test reads the six payment cells; the
    docstrings at stage EC.
- *Shared files, added to in place:*
  - `kr_sec_support.py`'s product specs: `_MEDICAL_CODED`'s claims gain `ALL`, the spec
    gains `twin_arg_map`, `_medical_args`, S's `claims(t, None)` and `claims_ann_pp(y,
    None)` to `ALL` and a stream's text to its code's name, and `exempt` the eight cells
    written out; its comment the stage-EC paragraph;
  - `kr_registry.py`: Medical at `EC`, `param` `idx`, `sex` under `"reporting"`; the
    comment's history kept from both sides at the rebase;
  - `test_model_conventions_kr.py`: the comment on Medical's sums, which take no floor on
    either Python;
  - `test_compiled_conventions_kr.py`: `HELD_BEFORE_THE_GUARD` pins Medical's three
    guarded tests, 1, 4 and 6;
  - the workflow: `cython_kr`'s matrix gains `indemnity_medical`, and the `test` job's
    3.11 step runs Medical's three guarded tests by node id; the comments name M10;
  - krlib's `index.md`: "as history, and it compiles";
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model at `380ee1e` (copied before any change,
  `scratchpad/m10/e_tree`) and this one were swept by C4's expectation, the full sweep and
  the also, on the committed points and on the full splice grid, 381 rows under the
  splice's References, and every value compared bit for bit (`scratchpad/m10/nomove/`,
  `sweep.py`, `compare.py`): 118,631 values on the committed points and 1,180,514 on the
  grid, 1,299,145 in all. All are identical but 987 (138 and 849), the ten opening-state
  columns on the rows where they are blank, NaN at E and 0.0 here, two beside their flags
  (R8). The keys only E has are the eight cells written out, 39,919 values on the two
  sweeps (`util_value` 17,791, `band_of` 7,069, `shape_share` and `shape_rel` 4,110 each,
  `sev_points` 3,016, `paid_out_per_visit` 1,873, `paid_per_act` 1,539 and `shape_buckets`
  411); each but `band_of`'s, 32,850 values, equals bit for bit what this model reads in
  its place at the same arguments (`engine_check.py`: the payment cells of the year whose
  floor, retention and trend they were called at, the array element at the point's sex
  and band times its multiplier, a stream's costs and probabilities to its count, a
  bucket's share and amount over the mean by position), and `band_of` is written out in
  `band_share`, which the sweeps compare. The keys only this model has are its eight new
  cells. Every `Data` cell of E's is the same, the 52 vectors added. The fingerprint is
  reproduced; T1, T2 and T3 hold as at E.
- *The mortality array is held from the table's first age,* 0 as shipped, not "padded
  from 0" as §6.4's C list says (§4, *Decided at M2*): a table moved whole to far ages is
  no wider; the test moves it by `2**40`. The lapse table is held from its first year, 1,
  and the utilisation table from its first band, 0, which `Data` requires of each.
- *`oop_ceiling()` keeps `Medical_KR_S`'s infinity outside 국민건강보험,* the literal
  `1e999`, where §6.4's C list moves `float("inf")` into `oop_trunc`: `1e999` is the same
  float, compiled `Py_HUGE_VAL`, so `oop_ceiling()` stays S's value, which T1 compares,
  and `oop_trunc` reads it as before; moved, the cell would part from S's on every point
  outside the scheme and need an exemption (Decision 2).
- *The payments are cells of the policy year,* six of them, where §6.4's C list says
  "y-keyed cells" for `paid_out_per_visit` and `paid_per_act`: each S call site's
  arguments are fixed by its tier or stream, so each becomes one cell keyed by the year,
  the floor, retention and trend read inside; the per-visit cap's residual in the annual
  limits' check reads them too. `band_of` is the loop in `band_share`, S's order kept.
- *The severity table's arrays hold each stream's points in the file's order,* the order
  `Medical_KR_S` reads `loc[stream]` in and sums its mean in, not the points' numbers; the
  moved-table test reverses the file, and a fault holding the points' order is caught.
- *The claim-shape table is held by position,* its bucket ids keys no array is sized by,
  and its mean computed in `Data` with S's own pandas expression, `Projection.shape_mean`
  reading it; the test holds it on a table whose left-to-right sum parts from pandas' on
  ten buckets with ids out of order.
- *Six sums are Neumaier loops*: `claims(t, ALL)`, `claims_ann_pp(y, ALL)`, `sev_mean`,
  `reld_surcharge` and the two residuals' sums, `check_claim_shape_resid`'s three and
  `check_band_shares_resid`'s two; `band_share`'s own loop, `tot += share`, stays S's plain
  loop. On Python 3.11 none parts from S's at T1's 1e-9, a residual among them on the
  shipped tables, so `TWIN_FLOORS` takes no Medical entry; the three guarded tests run on
  3.11 by node id: the guard's, 1 assertion before the guard; the totals', 4; the sums',
  6.
  - *An infinite total.* A count cannot take the claims past the largest float with each
    kind finite, a kind being the count times the annual claim, divided by 12 after the
    product, so the month's total meets an infinite kind (the 3대비급여 at costs of 1e308
    on a point at 1,000 times the utilisation, its sub-limits 1e308, the injection stream
    left, whose carve-out would make the 비급여 outpatient kind NaN); the severity mean meets
    an infinite total from finite terms (ge_in at the largest float, its first probability
    5e-13 up). The pool and the residuals' sums cannot reach an infinity on an accepted
    input: the shares are 1 at most, the relativities finite.
  - *The order rows* are the test's own, since none of the committed points, twins and
    variants shows an order (`scratchpad/m10/order/`): the clinic tier's deductible a few
    ulps below 250,000 and the physiotherapy sub-limit near 2^-106 of the total, for a
    month's total and a year's; the relativities `1.0, 2.0000001…, 3.0000004…, 5.2e-31`
    for the pool in policy year 4; the mri stream `4, 2^-51, 2^-104, 2^-104` at 0.25 each
    for a mean; and for the residuals' compensation a claim-shape table whose shares each
    move by 50 ulps or fewer.
- *`util_band(y)` refuses an attained age below 0 by name,* where E's read raised pandas'
  `KeyError` at band −5; compiled, the arrays would be read at a negative band. No point
  the contract issues reaches it; an `issue_age_min` of −1 does, which a test holds in both
  engines.
- *`check_renewal_corridor_resid` sums its two units' terms in two locals,* `ge` and
  `rider`, and returns `0.0 + ge + rider`, the same number: the first build's C3 found
  its accumulator `resid += max(...)` inside an `if`, read after it, inferred a Python
  object. No other cell kept one.
- *The two cost trends take M22's form*, as §6.4 says; the monthly conversions' bases, `1 −
  q`, `1 − w` and `1 − s`, are 0 to 1 by `Data` and the frame, and reach no overflow. No
  zero divisor is left: every division is by a constant or behind a test of its divisor.
- *`end_mth()` keeps its `int` of a double,* the frame from issue in years, inline, as its
  docstring notes: the one Python call a projection cell makes outside its refusals.
- *The codes no cell takes are the first past each range* in `NOT_HELD` (6, 6, 6, 8),
  where they were 9: a fault moving `sev_mean`'s bound one past passed the test at 9 and
  is caught at 8.
- *The two-clocks test's compiled form* is C4 on its six rows, built from S re-based to
  each row's year as the modelx test builds them; *the NaN tests'*, the four NaN inputs the
  frame accepts run compiled, each residual NaN where modelx's is and each check modelx's
  bool. The NaN tests that replace a residual's or a `max`'s formula stay on modelx, as
  Term's do: a compiled model cannot take a formula, and jplib's Medical's second build
  for them was not made (Decision 3).
- *The extremes take one point and a Reference:* S point 3, issued at 0, with the 중지 at
  3%, under `reentry_cycles` 20, its twin, its row issued 120 months on and its row in
  force in its last month, 1,199, opened with S's state there, S's frame run to 100 years
  too: `t` 1,321, `y` 100. Its frame passes the lapse table's last year and the
  utilisation table's last band, which the readers hold at their last, in both engines.
- *The sizes are §6.4's,* each the derivation's: `t` 1,322 and `y` 101.
- *The stack lies at jplib's 320 KiB landing rule* (Decision 1; *Measured*).
- *The sample's limit is 10,000,* four times the export's 2,445, the maturity's and the
  renewal decline's, cold in the last month of the 1,200-month cover, issued now or 120
  months on, with the 중지 or without, inside 국민건강보험 or outside it.
- *The first recursion bisection ran unbounded* (2026-12-22, about 18:03 to 18:09). The
  script, `scratchpad/m10/reclimit/bisect.py`, meant to run two children at a time, became
  a fork bomb: each child, started in that directory, had the directory first on
  `sys.path`, and the standard library's `bisect`, which pandas and `random` import,
  resolved to the script itself, so every child ran the whole bisection again. Over 1,000
  Python processes ran at once, the load rose to 430 to 470 and free memory fell to 1 GB,
  and the kernel killed other agents' runs, a `doccheck.py` and a timing run among them
  (the coordinator's report). The processes were stopped and killed within about five
  minutes, the parent first. From then on every bisection child ran `python -I` with its
  working directory `/`, one or two at a time, never a pool sized by the cases, under a
  script named `need_bisect_script.py`, as the coordinator asked.

**Term's review, read against this step** (`reviews/M2.md`; each gap it found in Term's
C step checked here before the gate):
1. *A cell reached under a module and swept on every point* (finding 1): every `**` was
   read against the domains `Data` and the frame accept: the three monthly conversions'
   bases are 0 to 1, and the two trends' bases above 0 by the frame's refusal of a trend
   at −1 / `trend_mult` or below, in M22's form; no cell off a module reads a power of the
   module's. The full sweep on every committed point and every splice row raises nowhere
   (the rules test asks `full_sweep` and the also on each row), and the ceiling outside
   the scheme, the one value a module gates, is S's infinity.
2. *The recursion need measured on the deepest cold cell* (finding 2): every cell the last
   month and the month after read, cold on a fresh ItemSpace of the export, its depth
   measured by a profile hook (`scratchpad/m10/reclimit/depth_all.py`, 1,224 calls on six
   rows), and the 56 calls within 40 of the deepest bisected in children one or two at a
   time (`need_bisect_script.py`; *Departures*, the first bisection): the maturity and the
   renewal decline 2,445, the count at `BEF_RENEWAL`, the cash flow residual, the claim
   expenses and the suspensions 2,443, `net_cf`, the expenses and the commissions 2,442,
   the claims' total and the roll-forward's residual at `proj_len()` 2,441, and the count
   carried in 2,433; the deepest again on the rows with the 중지 and outside the scheme,
   2,445 each. The sample's reports need 52. The comment names them, and the stack test
   calls the four chain heads cold.
3. *A total at an infinite total* (finding 3): each of the two claims totals and the
   severity mean is held to S's infinity by `float.hex` and `repr` (*Departures*), each
   with a compiled C4 case; faults adding back the month's error where it is not finite
   are caught. The pool and the residuals' sums cannot reach one.
4. *A total's order where it shows* (finding 4): no shipped or generated row shows one,
   so each loop whose order can show is held on a row of the test's own where the reverse
   parts from S's order, with a compiled C4 case each, and each loop's compensation on a
   row where a plain sum parts; faults summing the year's total and the pool in reverse,
   and four loops plainly, are caught.
5. *Every array on inputs that move it* (finding 5): the mortality, lapse, utilisation
   and 본인부담상한제 tables reversed, the severity table reversed with a stream six points
   wide, and the claim-shape ids moved off their positions and reversed, each array held
   to S's reading and every twin S's on them, and a compiled C4 case; faults filling the
   admission array by row and a stream's costs in the points' order are caught. Every
   decode on every value, the sex's rows of the arrays at every age and band.
6. *A refusal of a Reference written as an int* (finding 6): each Reference a refusal
   prints has a refused case written as an int (`DOMAINS`, `NOT_ISSUED`, since M9).
7. *The compiled-only list* (finding 7): every cache at either end, and every cell asked
   at the last index of each cache on the longest row (every `t`-cell at 1,320 and 1,321,
   every cell of a year at 100, every code and stream): only the roll-forward's residual
   at 1,321 reads past a cache, and it is listed (`scratchpad/m10/conly/probe.py`).
8. *A kept `int` of a double noted in its cell* (finding 8): `end_mth()` notes it.
9. *The default module's time* (finding 9): *Measured* gives every run with its load.
10. *The floors on Python 3.11* (finding 10): the conventions' Medical cases pass on 3.11
   with no floor; the module's own comparisons floor every residual at a tenth of its
   check's tolerance, the sums test's residuals among them.

**Measured.** On the shared 4-CPU Linux machine (Intel Xeon, 2.10 GHz), Python 3.13.18,
gcc 13.3.0, modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3, pandas 3.0.5,
the 1-minute load 2.3 to 5.4 throughout, but for the incident, other agents' suites, fault
runs and builds beside it; each figure `scratchpad/bin/timed.py`'s:
- A build takes 128.8 s and 127.9 s at a load of 4, and 120.3 s for the faulted build,
  its peak 921 MiB.
- *Stack.* A cold `net_cf`, the claims' total and the maturity in the last month of the
  longest cover, issued at 0 and covered to 100 under 20 cycles, every module on, ran on
  322 KiB and not on 320 (`scratchpad/m10/stack/heads.py`, 2 KiB steps); the count's own
  head, `pols_if` and `premiums` on 320 and not 318; each base premium, a year a cell,
  on 134 and not 128; issued 120 months on the same, in 6 KiB steps
  (`scratchpad/m10/stack/measure.py`). The test's bracket: 384 KiB to 2,048 ran, 64 to
  256 not, and the main thread ran. Compiled, the call needs a recursion limit
  of 29; the export needs 2,445, and the sample's reports 52.
- *No number moved*: each sweep 3.5 to 4.3 s on the committed points and 30.2 to 41.5 s
  on the grid, its peak 107 MiB.
- *Times and peaks*:
  - the `indemnity_medical` shard, 23 tests, by default 4 min 7 s (246.8 s) and 5 min 14
    s (314.4 s), its peak 921 MiB, at a load of 4.1 to 5.2: C3's call, the build inside
    it, 122 to 145 s, the refusals 53 to 72 s, the splice grid's C4 12 s, the extremes
    8.5 to 10.4 s; under `KRLIB_SEC_FULL=1` 4 min 55 s (294.6 s), its peak 921 MiB, the
    splice grid's C4 on 381 rows 54.3 s;
  - the `toolchain` shard, 1 test, 49.1 s by default and 56.1 s on the full grid, its
    peak 382 MiB;
  - the module without the compile tests, by default, 547 passed and 466 skipped, in
    3 min 4 s (184.3 s) at a load of 4.1 to 4.9 on `fa257df`, 3 min 29 s (208.6 s) at 3.0
    to 4.0 on `a3fd5ab`, and, before the rebases, 3 min 15 s (195.2 s) at 3.1 to 4.1, its
    peak 462 to 465 MiB, beside other agents' suites: within KR6's five minutes, the C
    step's tests in it about 35 s (the label test on an extract 10.4 s, the moved tables 5.7 s, the claims
    totals 4.4 s, the decodes 3.8 s, the sums 3.1 s);
  - on the full grid, under `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, 1,013 passed, in
    6 min 10 s (370.4 s), its peak 485 MiB;
  - krlib's suite without the SEC modules, under `-m "not cython"` as the `test` job runs
    it, through `heavy.sh --big`: 2,412 passed, 20 skipped and 10 deselected, in 31 min 33 s
    (1,893.2 s), its peak 7,279 MiB, at a load of 4.6 to 3.0;
  - `doccheck.py`, 617 pages and 0 warnings or errors, in 5 min 9 s (309.0 s), its peak
    1,783 MiB, at a load of 3.6 to 4.5, on `ea2fdfe`'s tree, and on the final tree
    621 pages and 0, in 5 min 14 s (313.9 s), its peak 1,801 MiB.
- *Python 3.11* (`scratchpad/m2/venv311`, 3.11.18, modelx 0.33.0, pandas 3.1.2, numpy
  2.4.6): `test_model_conventions_kr.py`'s Medical cases, 37 passed and 1 skipped (the
  notes-orientation companion), in 6.9 s, its peak 277 MiB, with no floor; the three
  guarded tests: the guard's passes, the other two skip at the guard naming 3.11; the
  infinite totals' two and the shape mean pass. The first 3.11 run failed two tests that
  held, before the guard or with none, what rests on `sum`'s last bit: the sums test's
  residuals, roundings about 0, compared at 1e-12 relative, and the infinite test's
  finite months compared by `float.hex`. Each now holds those at 1e-12, a residual at its
  floor, a tenth of its check's tolerance, the bits after the guard or where the total is
  not finite.
- *C6*, not yet measured: `scratchpad/m10/bench_driver.sh` (*Remains*).

**Gate**, on the C step's tree, `a3fd5ab`'s, but the shards, which ran on `fa257df`'s, the
same commit on `ad568a6`: the rebase onto `aa14748` brought VA's files and two comments,
one in `test_model_conventions_kr.py` and one on the `sec_kr` job, none of which the
shards read; krlib's suite started on `fa257df`'s tree and ran across that rebase.
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=indemnity_medical python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 23 passed, on `ea2fdfe` and on `fa257df`, and with
  `KRLIB_SEC_FULL=1`, 23 passed; the same with `KRLIB_CYTHON_SHARD=toolchain`: 1 passed,
  twice.
- The module by default and on the full grid, `-m "not cython"`, and krlib's suite without
  the SEC modules, as *Measured*.
- `gen_sec_points.py --check Medical_KR_SEC`: "the generated files are current";
  `gen_sec_fingerprint.py --check Medical_KR_SEC`: "reproduces its fingerprint"; each on
  every tree the step was rebased to.
- `check_sec_harness.py`: exit 0; krlib's copy agrees with uslib's outside the product
  specs, 149 statements compared, 77 and 78 set aside; uklib's and jplib's too.
- `doccheck.py` 0, 621 pages; `gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0
  files after the two pages it regenerated; `md_lint.py` over krlib 0.
- `test_compiled_conventions_kr.py -m "not cython"`, its static checks, the workflow's
  shards and 3.11 node ids and the guarded tests' pins: 60 passed, on the final tree.
- Python 3.11: the conventions' Medical cases, 37 passed and 1 skipped; the three guarded
  tests, 1 passed and 2 skipped at the guard; on the final tree.
- No CSV changed, so no names search on the inputs was due. The terms the names search
  draws from indemnity medical's `sources.md`, 53, searched case-insensitively and
  NFKC-normalised in every line this step adds, find only `본인부담상한제`, the public
  scheme's name, which the rule leaves free. The test module writes CSVs only into
  temporary directories.

**Faults.** Each fault was injected into a scratch copy of krlib (`scratchpad/m10/fault/`,
`faults.py`), one at a time, never into the worktree, and each run was held to the test
meant to catch it; three on a build of their own (`krlib_c`, `build_c`). 22 were
injected; all were caught.
- *A total's compensation or order:* the month's claims total added left to right (F1) and
  the year's in the reverse order (F2), by the totals' test; the month's total adding
  back an error that is not finite (F3), by the infinite test; a severity mean added left
  to right (F4), the pool in the reverse order (F5) and the claim shape's share sum left
  to right (F6), by the sums test.
- *A representation:* the claim shape's mean left to right, not pandas' order (F7), by
  the shape-mean test; the mortality array padded from age 0 (F8), by the moved-mortality
  test; the admission array filled by row (F9) and a stream's costs in the points' order
  (F10), by the moved-tables test; the sex decoded the other way round (F11) and the
  3대비급여 flag read from the rider's column (F12), by the decode test; a presence flag
  held as bools (F17), by the dtype test; the *Codes* table's `SEV_MRI` one off (F16), by
  the docstring-table test.
- *A bound or a refusal:* the utilisation band read below 0 (F14), by the readers' test; a
  stream one past the codes read as a row (F15), by `NOT_HELD`, after its codes were moved
  to the first past each range (it passed at 9); the label read as the position plus one
  (F19), by the label test on an extract.
- *A size or a limit:* the sample's limit not four times the need (F13), by the sample's
  test; the `y` cache one short (F18), by the spec's test.
- *Compiled, on a build of its own:* the `t` caches one short (C1), by the spec's test and
  the extremes' C4 (`IndexError` at 1,321); `trend_ge`'s M22 guard dropped (C2), by the
  compiled refusal test (an infinity where modelx raises `OverflowError`); and
  `issue_age_min` shipped as a float (C3), by the compiled refusal test's unheld
  References: NaN, the infinities and 0.5 held as set, where `UNHELD` says each raises or
  is cut to 0 (the test's last assertion, which C2's failure, earlier in the same test,
  stopped short of, held on its own against the build, `unheld_check.py`). On that build
  the spec's test failed on the sizes, the extremes' C4 on `duration_mth(1321)`,
  `pols_if_at(1321, BEF_NB)` and `check_pols_roll_fwd_resid(1320)` raising `IndexError`
  compiled, and the refusal test on `trend_ge(10)`, compiled `inf` where modelx raises
  `OverflowError`.

**Carried into later products.**
- Every later krlib C step reads its frame's deepest cold cell by a profile hook and
  bisects in children run `python -I`, from `/`, one or two at a time: a child started in
  a directory holding a script named as a standard module runs the script.
- The stack: Medical's deepest chain lies at the 320 KiB landing rule; a product whose
  frame runs 1,200 months or more measures at C first, in 2 KiB steps.
- A cell of a float or a text S calls with arguments its call sites fix becomes one cell
  per call site, keyed by the cache's parameter, as the six payments here.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *The stack at the 320 KiB landing rule.* The deepest cold calls, `net_cf`, the claims'
   total and the maturity in the last month of the 1,200-month cover, ran on 322 KiB and
   not on 320; the count's own head on 320 and not 318. §6.4 estimated 283 KiB; K22 says
   a C step that measures over the rule blocks by policy year. 1 MiB is 3.18 times the
   deepest, against uklib's widest CI factor, 3.2. Recommend landing after the owner's
   dispatched `cython_kr` run on the `indemnity_medical` shard passes its 1 MiB legs on
   Ubuntu and Windows, as jplib's Medical's 312 KiB landed by decision, and blocking the
   count by policy year only if a leg fails: the excess is 2 KiB, under 1%, and blocking
   the count's chain is a change to its recursion (one cell a year to the year's start,
   then a month a cell), which every chain test and the stack test would follow. The
   alternative is to block now, in a rework.
2. *`oop_ceiling()`'s infinity kept in the cell* as `1e999` rather than moved into
   `oop_trunc` (*Departures*): recommend keeping it; the value is S's, the twin identity
   holds without an exemption, and no number moved.
3. *The NaN tests' compiled form* as Term's, the accepted NaN inputs run compiled, and no
   second build with the residuals' formulas replaced, as jplib's Medical made: recommend
   keeping it; the compiled model runs the value-first source C4 holds.

**Remains.**
- *C6, the docs commit* (§7: the bench waits for a quiet machine). When the 1-minute
  load can stay below 2: `bash /tmp/claude-0/s/320316467262/scratchpad/m10/bench_driver.sh`
  (`W` the tree to time, by default this worktree; it builds the model once into
  `scratchpad/m10/bench_build` through `heavy.sh`, then waits for a load below 2 and no
  other bench, and runs `python tools/bench_sec_cy.py krlib/indemnity_medical --build ...
  --json ...` until three runs have every engine's run start below 2, writing
  `scratchpad/m10/bench/run_N.{json,md,err}` and `valid_N`). Then fill
  `/tmp/claude-0/s/320316467262/scratchpad/m10/speed_template.md` from the three valid
  runs, medians and ranges, into `model-sec.md` as *The compiled model*'s *Speed*, after
  *What it refuses*, and its row into krlib's `index.md` *Compiled speed* table, which
  Term's C6 brings; and commit as `Medical_KR_SEC docs: C6, the compiled speed` with the
  attribution lines.
- Decision 1, if the orchestrator asks for the count blocked by policy year.

*Decided,* on the builder's three questions, each as it recommended:
1. The step lands with its stack at 320 to 322 KiB, just over §8's K22 rule of 320, as
   jplib's Medical landed at 312 KiB by decision: the dispatched `cython_kr` run must pass
   the `indemnity_medical` shard's 1 MiB legs before the branch merges (the Close), and if
   a leg fails the count is blocked by policy year in a rework.
2. `oop_ceiling()` keeps S's infinity, written `1e999`, so that T1 needs no exemption.
3. The NaN tests' compiled form is Term's: the four NaN inputs the frame accepts run
   compiled, and the tests that replace a formula stay on modelx.

### 6.5 Cancer (암보험) — `Cancer_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, `t = 0` the 보험계약일 (*boheom gyeyagil*, contract
date), `age(t) = x + t // 12` on 만나이 (*man nai*, age last birthday), and
`proj_len() = 12 × (expiry_age − x) + 1`, whose last row, `t = proj_len() − 1`, is the 100세
계약해당일 (the contract anniversary at 100): cover has ended, `pols_maturity` takes the lives
left and no cash flow moves. Frames run 421 to 1,021 rows on the ten shipped points (721 on the
anchor), and point 5, issued at 15, already has the longest cover the contract admits, 1,021
rows. All ten are new business, projected from issue. S has no in-force mechanism: no duration
column, no `proj_start()`, `pols_if_init()` returns `1.0 − void_prob()` from no column, every
recursion is based at `t <= 0`, and the two diagnosed states' select-duration buckets graduate
by look-backs that read the diagnosis history up to 61 months before the month asked. The one
restatement S admits, a new point at the attained age with the payment term remaining, drops
the diagnosed lives (0.10 % of point 1 at month 12, 0.67 % at 60, 1.68 % at 120, 4.93 % at 228),
re-runs the 면책기간 (*myeonchaekgigan*, the 90-day waiting period), the 감액기간
(*gamaekgigan*, reduced-benefit period) and the lapse curve from its first year, and charges the
₩624,000 of acquisition and initial commission again: per policy in force, claims over the
remaining frame run 5.2 to 18.2 % low, premiums 2.7 to 7.4 % low to month 120, and `pols_if`
0.9 to 4.3 % low twelve months on (*Measurements*). A paid-up policy cannot be written at all
(`pay_term_y = 0` is 전기납, payment for the whole term), nor anyone past 65.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state
entering month `d`, before any month-`d` event. `W` below is `tier_wait_months("general")`, 3 on
nine points and 0 on the 갱신형 point 3.
- `pols_healthy_init` (a): the share of the count in force never diagnosed with an invasive
  cancer, S's `pols_healthy(d) / pols_if(d)`; 1 on new business and while `d ≤ W`.
- **The diagnosed cohorts, the crux** (c). Each diagnosed state — 특정소액암 (*teukjeong
  soaegam*, the minor-site tier, still paying and able to lapse) and 일반암 / 고액암 (*ilbanam*
  / *gohaegam*, the general and high-cost tiers, premium waived) — is six select-duration
  buckets, and S moves lives between them by a **delay keyed to the diagnosis month**:
  `waived_grad(t, 1)` carries the entrants of month `t − 13` forward on bucket 1's survival, and
  `waived_grad(t, k) = waived_grad(t − 12, k − 1) × Π s_w(u, k)` hands each later bucket the
  previous one's graduates twelve months on (`minor_grad` likewise, on `surv_minor`). A cohort
  diagnosed in month `s` is exposed to bucket 1 in its entry month, sits in bucket `k`'s stock
  from `s + 12(k − 1) + 1` to `s + 12k`, and graduates at `s + 12k + 1`, the ultimate taking it
  at `s + 61`. So at the valuation instant each of buckets 1 to 5 holds twelve vintages that
  leave on twelve different months, which no bucket total can say. The companion is
  `diag_cohorts_sec.csv`, keyed `(point_id, lag)`, lag 1 to 60 the months since a cohort's
  diagnosis, two columns, `pols_waived_init` and `pols_minor_init`: each the cohort carried to
  the instant on its own buckets' survival (S's `diag_*(d − lag)` or `*_grad(e, k − 1)`, times
  `Π s(u, k)` from the month `e` it entered its bucket), over S's `pols_if(d)`. The cohort at
  lag `ℓ` is in bucket `k = ⌈ℓ / 12⌉` and graduates at `t = 12k + 1 − ℓ`. Its length, 60, is
  five select years of twelve months, and S's formulas decide it (`range(1, 7)`, `k <= 5`,
  `t − 13`, `t − 12`, and the survival and care tables' `dur_year` 1 to 6, the sixth the
  ultimate); no Reference or column moves it. A point holds lags 1 to `min(60, d − W)`, since
  nothing is diagnosed inside the 면책기간: the vector fills over the first `W + 60` months, 63
  as shipped, 60 on point 3. A graduation at the valuation instant is in the opening state (S's
  `pols_*_dur(d, ·)` already holds `*_grad(d, ·)`), so SEC's graduation flows are 0 at `t = 0`
  on a point in force and T2 compares them from `t = 1`, as jplib's `unlock` (§6.7, *Record —
  M11*).
- `pols_waived_ult_init`, `pols_minor_ult_init` (a): each state's ultimate bucket, lags 61 and
  beyond together, S's `pols_*_dur(d, 6) / pols_if(d)`; 0 before `d = W + 61`. The healthy
  share, both companion columns and both ultimates sum to 1 (`Data` holds them to a
  `state_sum_tol`, as jplib's three shares).
- `similar_avail_init` (a): Z, the per-policy probability that the once-only 유사암 (*yusaam*,
  the "cancer-like" reduced tier: thyroid, other skin, colorectal intramucosal, in situ and
  borderline) benefit is unused, S's `similar_avail(d)`. `similar_used`, which only
  `check_similar_ledger` reads, is based at `1 − similar_avail_init()` and T2 compares its
  increments (S's own two part by 5.3e-16 at month 240 of point 1).
- `av_pp_init` (a): the 계약자적립액 (*gyeyakja jeongnipaek*, the policyholder's account) per
  policy in force, S's `av_pp(d)`: paid on death, and less the 해약공제액 (surrender charge) the
  base of the surrender value; floored at 0, which binds on the anchor from month 447.
- `premium_factor_init` (b): on the 10년 갱신형 (*gaengsinhyeong*, ten-year renewable) flag, the
  repricing the renewals before the valuation instant have given, S's `premium_factor(d − 1)`;
  a renewal at `d` is month 0's event at the valuation date's `renew_reprice_rate`. S
  recomputes `(1 + ρ)^(t // 120)` from a flat Reference, and returns 1 whenever ρ is 0, so a
  cell that copies S's short-circuit drops the history at today's shipped ρ of 0: the K14 test
  reads S at ρ 0.05 and projects at 0 (*Measurements*: premiums 9.3 % low without the column).

Every column is history S recomputes from today's tables and References — the incidence grid,
the tier shares, the survival, care and lapse tables, `prem_int_rate`, ρ — so each takes a K14
test reading S under References of its own and asserting the column by value: at month 240 of
point 1, S under an incidence loading of 1.3 gives a healthy share of 0.929465 where today's
gives 0.945379, Z 0.971242 against 0.977805 and an account of ₩7,067,199 against ₩8,157,074;
under `prem_int_rate` 0.04 an account of ₩9,774,690. Projected at today's References from the
history, `net_cf` over the frame moves 3.9 % and 4.8 % (*Measurements*).

(d), derivable, no column: `similar_used`; `treat_cum_pp(t)` and `treat_avail(k)`, pure
functions of the months since a diagnosis; the void adjustment, made at issue and so in an
in-force count (`void_prob()` becomes new business's, read at the issue age); acquisition
(₩300,000) and the initial commission (0.6 × 12P), with no clawback; the 면책기간, the
감액기간, the 납입기간 (payment period) end, the 해약공제기간 (surrender-charge period, 84 months)
and the 미지급형 (*mijigeuphyeong*, no surrender value while paying) cliff, all on the policy
clock; inflation on the valuation clock. S has no selective lapse, so nothing reads a share of
the issued cohort: no `lapse_cum`, no `cohort_frac`. With these columns alone a scratch
prototype reproduced S from every restated month, and each state dropped still passes all ten
of S's checks (*Measurements*).

*E — rebase* (R1a): 44 sites in 36 cells, besides `range(proj_len())` in nine checks,
`range(proj_len() − 1)` in `check_cancer_roll_fwd` and the two reports, which stand:
- *Frame* (11), S's frame from issue: `proj_len()`; `pay_months()`'s `proj_len() − 1` on
  전기납, which must become the cover from issue, `end_mth() − 1`, or an in-force 전기납 point
  stops paying early, and `surr_chg_months()` and `lapse_rate`'s `n` read it too; the
  `proj_len() − 1` tests in `in_force`, `cover`, `cover_similar`, `pols_death`, `pols_lapse`
  and `pols_maturity`; the `t >= proj_len()` bounds in `pols_healthy`, `pols_waived_dur` and
  `pols_minor_dur`.
- *Clock* (12): `age` and `policy_year` on `t // 12`; `cover`'s and `cover_similar`'s
  `W_j <= t`; `reduction_factor`'s `t < reduction_months()`; `premium_factor`'s
  `t // renewal_months`; `prem_payable`'s and `cv_pp`'s `t < pay_months()`;
  `surr_chg_pp`'s `1 − t / n`; the renewal commission's `t >= comm_renewal_start`;
  `check_waiting_period_resid`'s `t >= W` and `check_cv_floor_resid`'s `t < pay_months()`.
- *Bases* (6) at `t <= 0`: `pols_healthy`, `pols_waived_dur`, `pols_minor_dur`,
  `similar_avail`, `similar_used`, `av_pp`.
- *Look-backs floored at issue* (5): `waived_grad`'s and `minor_grad`'s `s < 0`, at `t − 13`
  for bucket 1 and `t − 12` after it, and `check_canc_dur_ledger_resid`'s
  `range(t − 1, max(t − 13, −1), −1)`; each reads the companion below `t_entry()`.
- *Issue-month reads* (4): `void_prob()`'s `inc_rate(0)`; `pols_if_init()`; acquisition at
  `t == 0` in `expenses` and the initial commission in `commissions`, onto `pols_new_biz(t)`.
- *Next month's new business* (2): `pols_if_at(t, "AFT_DECR")` and
  `check_pols_roll_fwd_resid` read `pols_if(t + 1)`, onto `pols_if_at(t + 1, BEF_NB)`.
- *Tolerances scaled by S's one issued policy* (3): `check_pols_roll_fwd`,
  `check_cancer_roll_fwd` and `check_canc_dur_ledger` read `pols_if_init()`, onto
  `policy_count()`.
- *Valuation clock* (1): `inflation_factor`'s `t // 12`, kept on `t` (D7).

`treat_cum_pp(t)` is no site: its `t` is the months since a diagnosis at month 0, a function of
the care table alone, which `check_treat_ledger` reads over `range(proj_len())`; the rules test
admits it by name. Before issue `mort_rate` raises (`KeyError` below the table's age 15, on a
point issued at 15), while `lapse_rate` extrapolates without a word (policy year 0 gives 5.63 %
on the anchor's curve) and `inc_rate` and `tier_share` clamp: all are guarded by
`is_active(t)`.

*E — inputs, counts and caps.* Expense inflation moves onto `t`; nothing else is on the
valuation clock. There is no interest, FX or index path (`prem_int_rate` is a flat Reference),
mortality and incidence read the attained age with no improvement or trend, the survival and
care tables the months since diagnosis, lapse the policy year and the payment term, and the
waiting, reduction, payment, surrender-charge and renewal events the policy clock. `pols_if` =
healthy + both diagnosed states is the row weight (D5); new business enters healthy at
`pols_new_biz(t) × (1 − void_prob())` on an empty book, so `BEF_NB` is exact; S's `BEF_DECR`,
`BEF_LAPSE` (each state and bucket on its own basis) and `AFT_DECR` stay. Acquisition and the
initial commission go on `pols_new_biz(t)`, unscaled by the void adjustment as in S, so T1
holds with `void_adjust` on; renewal commission from `duration_mth ≥ 12`.

Caps and floors written bound first: one cap, `mort_rate`'s `min(1.0, mort_be_factor × q)`
(line 657), which binds on no shipped point (the largest annual rate read in cover is 0.305,
male at 99; 0.332 at 100 is read by the report alone) and binds from `mort_be_factor` 3.28 on
male points at 99; M0 puts it bound second. The floors, which M0 leaves in S's order by
precedent: `av_pp`'s `max(0.0, ·)` (1718), binding on the anchor from 447 and losing a NaN
account; `surr_chg_pp`'s `max(0.0, 1 − t / n)` (1783), binding from month 84; and the residual
floors of `check_treat_ledger_resid` (1925), `check_tier_shares_resid` (1946, 1947),
`check_cv_floor_resid` (1987, two) and `check_hosp_cap_resid` (2034), each of which loses a NaN
and which SEC writes value first. Each of the nine, flipped, is S bit for bit on every shipped
point (*Measurements*). Three mins put a Reference second and so lose a NaN bound:
`surr_chg_months()`'s `min(·, surr_chg_period_y)`, `surr_chg_cap_pp()`'s
`min(formula, surr_chg_cap_months × P)` and `claims(t, "HOSP")`'s `min(days, hosp_day_cap())`;
SEC refuses each bound when not finite. Uncapped, and past their range without a word: the
incidence, `inc / 12` split as `inc × (1 − m) / 12` and its three siblings (an incidence loading
of 500 takes the monthly invasive rate past 1 from age 76 and the healthy count below 0 a month
later, every check True); the 유사암 ledger's draw, which takes Z below 0 once `inc × z > 12`;
the diagnosed lapse `w × lapse_canc_factor` on the no-waiver design, past 1 once the factor
passes 255.3 (300 takes `pols_waived` to −3.8e-5, every check True); a negative mortality or
loading. An excess hazard below 0 grows the diagnosed lives (−0.5 in bucket 1 gives a survival
of 1.042 a month), and only rounding fails `check_canc_dur_ledger`, from month 483 of point 1.
The lapse table past 1 goes complex (`TypeError` in `risk_prem_pp`'s comparison). SEC caps
none of them: it refuses what would carry one past its range, by a bound stated on the
References and the tables in each cell's own order (§4, *Decided at the review of M11*). One
flag is read truthily: `void_adjust` (`if not void_adjust`), which reads NaN and the text
`"False"` as on.
The model point's four module flags are read with `int()`: a blank raises an unnamed
`ValueError`, 0.5 reads 0, and 2 or −1 are taken as they are (`diag_module` 2 doubles every
diagnosis claim). No share of the issued cohort is read anywhere.

*Splice months:* 1 to 4 (inside the 면책기간; cover attaches at 3; the first stock at 4); 11
to 13 (the 감액기간's end, the anniversary, renewal commission); 15 to 17 (the thirteen-month
delay: the first graduation, of the month-3 cohort, at 16); 23 to 25 (the 24-month 감액기간 of
points 4 and 10); 27 to 29 and 52 (buckets 3 and 5 first entered); 62 to 65 (the companion
full at `W + 60` = 63, the ultimate opened at 64; 60 to 62 on point 3); 83 to 85 (the
surrender charge run off); 119 to 121 (point 6's 10년납 end; point 3's first renewal); 239 to
241 (the 20년납 end: premiums stop, lapse steps from 0.1 % to 0.8 %, the 미지급형 value jumps
from nil to half the 표준형); 359 to 361 (point 10's 30년납 end); 446 to 448 (the anchor's
account exhausted at 447); and the last two rows of each frame, the expiry row among them. Every
point reaches the months not named for one. Variants: the mortality cap, which no shipped
input reaches, under `mort_be_factor` 3.5 on male points (707 to 709 on point 1: the cap binds
at 708, every life dies, and later rows hold nobody, which S's checks accept); the 갱신형
repricing at ρ 0.05 on point 3 (119 to 121, 239 to 241, 245); the diagnosed lapse loading on
point 9; and `void_adjust` and the incidence loading on the twins. No column variant is needed:
the shipped points reach every branch the menu admits but `lapse_rate`'s `max(·, 2)`, which only
a one-year payment term, off the menu, reaches.

*C:*
- *Arrays:* mortality `[sex, age]` over the contract's ages, 15 to 100, a table lacking one
  refused (S reads `tbl.loc[sex()].index.max()` per call and clamps the age at it without a
  word); the incidence grid by its rows' positions, ten years apart from 0, and its log-linear
  interpolation formed in `Data` per `[sex, age]` with `math`, S's `exp(...)` before
  `inc_be_factor`, which `Projection` then multiplies in S's order; the three tier shares per
  `[sex, age]`, linear between the anchors 20, 40, 60 and 80 and clamped outside them, in
  `Data`; `exp(−μ / 12)` per `[sex, tier, k]` and `treat_avail(k)` per `k`, each with `math`
  in `Data`; the care table's five columns and the survival table by `k`, 1 to 6, padded at 0;
  the tier table by a tier code; the lapse table's three segments as scalars; the companion
  `[idx, lag]`, 61 wide, a column a state.
- *Decodes:* `sex` to its row; `chassis`, `waiver_trigger` and `cv_form` to flags; the four
  module flags to int64, refusing a blank or a value but 0 and 1; `pay_term_y` to the payment
  months on the cover from issue. `policy_id` stays a label.
- *Codes:* timings `BEF_NB` 0 to `AFT_DECR` 3; kinds `DIAG_GEN` 0 to `MATURITY` 9, and `ALL`
  10 for S's `claims(t)`; and two families S spells in lower case, the tier of
  `excess_hazard(tier, k)`, `benefit_ratio(tier)` and `tier_wait_months(tier)` and the column
  of `tier_share(col, t)`. `codes` maps only all-capital names, so the spec's `twin_arg_map`
  maps `"general"` to `GENERAL` and `"minor_share"` to `MINOR_SHARE`, as it maps `None` to
  `ALL`.
- *Sums:* four totals S forms with Python's `sum`, each a compensated loop at C, held to S by
  `float.hex`: the claims' ten kinds, up to nine non-zero in a month (2,988 of the 7,030
  committed months), where a left-to-right total parts from S's in 2,506; `risk_prem_pp`'s seven
  kinds, in 2,442; `pols_waived`'s six buckets, more than two non-zero in 6,753, in 1,249; and
  `pols_minor`'s, in 1,195. A Neumaier loop matches S's `sum` in every month of all four.
  `check_net_cf_resid` adds the report's numpy row, left to right on every Python (no month
  parts), and is rewritten on the cells.
- *Python in projection cells:* per-call pandas reads in `mort_rate`, `excess_hazard`,
  `lapse_rate`, `inc_rate`, `tier_share`, `tier_wait_months`, `treat_avail`, `treat_cum_pp`,
  `benefit_ratio`, `claims`, `claim_expenses` and `check_hosp_cap_resid`; `math.exp` and
  `math.log` in `inc_rate`, `mort_rate_waived_mth`, `mort_rate_minor_mth` and `treat_avail`;
  generators in `claims(t, None)`, `pols_waived`, `pols_minor`, `risk_prem_pp`, `inc_rate`,
  `tier_share` and `check_hosp_cap_resid`; `claims(t, kind=None)`; text parameters in `claims`,
  `pols_if_at`, `tier_share`, `excess_hazard`, `tier_wait_months` and `benefit_ratio`;
  `check_net_cf_resid` reading the report `result_cf()` (R17); five string accessors. No
  `round`, float parameter or uncached cell. Never reached by S's sweep: `pols_if_at`,
  `policy_id` and `prem_int_rate_used`.
- *Caches and bounds:* `t` 0..1,142 (1,021 + 120 + 2); the `(t, k)`, `(t, timing)` and
  `(t, kind)` caches one inner width, the kinds' 11, `k` running 1 to 6; `tier_share`'s
  `(col, t)` 3 × 1,143; `k` 7, `lag` 61, the tier 4. S enforces the issue age, 15 to 65, and its
  four text codes, and nothing else: SEC refuses an issue age that is not whole (S reads 40.5 as
  40), an `expiry_age` other than 100 (S projects 110 on tables clamped at 100, an expiry at the
  issue age as a one-row frame charging the ₩624,000 of outset strain, and one before it as an
  empty frame, each with its checks True), a payment term off the menu (0, 10, 20, 30; S takes
  −5, 1 and 90), a 면책기간 off {0, 3}, a 감액기간 off {0, 12, 24}, a `similar_ratio` outside 0
  to 1, a module flag but 0 or 1, and a sum assured or premium of 0 or less. `renewal_months`,
  `comm_renewal_start`, `surr_chg_period_y` and `hosp_day_cap_days`, ints in S, ship as floats
  refused when not whole (S takes 60.5 and 12.5); `void_adjust` ships as 0.0; `Data` refuses a
  `future_horizon_mth` that is not whole.
- *The stack.* S's diagnosed chains run **two cells a month** (`pols_*_dur(t, k)` →
  `pols_*_exp(t − 1, k)` → `pols_*_dur(t − 1, k)`), so its cold `net_cf` runs `2T + 10`, 2,050
  at the longest cover; the prototype written one cell a month runs `T + 10`, and `T + 12` on
  the no-waiver design, so the longest frame SEC admits, 1,141 months (issued at 15, 120 months
  on), should run about 1,152 levels. At the precedent's 240 bytes a level that is about 270
  KiB, 3.8 times inside the 1 MiB asserted, and inside the 320 KiB at which jplib let a C step
  land before a dispatched run: nothing is blocked by policy year. The graduations' look-back
  runs five cells deep (`*_grad(t, 5)` to `*_grad(t − 48, 1)`), each with a loop of 12 or 13
  months, and adds no depth by month.

*S's own defects met:* `Data` validates nothing. Of 78 malformed or off-menu inputs on one
point each, 41 projected with all ten checks True (27 moving the point's numbers, 14 moving
none: a NaN lost, or a cell no formula reads), 26 failed a check, and 11 raised, two of them by
S's own name (the issue age and the chassis). Bound-first caps and floors lose a NaN without a
word: a NaN or infinite `mort_be_factor`, or a blank mortality rate, is certain death (Σ
`net_cf` −₩581,687 against −₩7,466,785; a blank q(50) −₩499,819); a NaN `prem_int_rate` floors
the account at 0 throughout (−₩5,992,611), as does an allocation loading past 1; a NaN
`hosp_day_cap_days`, `surr_chg_period_y` or `surr_chg_cap_months` is lost and moves nothing. A
blank or text `void_adjust` reads as on. Silent too: an incidence loading of 500 and a
diagnosed lapse factor of 300 (counts below 0), a negative mortality factor or rate, a negative
premium or 유사암 ratio, `diag_module` 2 (−₩14,525,515), a mortality table cut at 90 (ages 91
to 100 read q(90)), and every out-of-menu term the bounds list names. Loud but unnamed: a lapse
rate past 1 or a `prem_int_rate` below −1 (complex, `TypeError`), a zero or negative incidence
grid rate (`math domain error`), a first-year lapse rate of 0, `renewal_months` 0 on a repriced
갱신형 point and `sa_ref` 0 (`ZeroDivisionError`), and a blank module flag (`cannot convert
float NaN to integer`). The checks hold S's wiring, not its inputs: the partition limb of
`check_tier_shares` is an identity of S's own formulas (`i_g + i_m ≡ inc / 12` for any `m`),
`check_pols_roll_fwd`, `check_cancer_roll_fwd` and `check_similar_ledger` close by construction
for any rate, and every opening state dropped passes all ten. `check_net_cf` scales its
tolerance by the sum assured, not the count: its residual over its tolerance is 0.0076 at a
million policies, 0.098 at ten million, 0.98 at 1.3 × 10⁸, and 1.56 at 2 × 10⁸, where it fails
on point 6. Parts of `tier_table.csv` are read by no cell: the `waives_premium` column (the
waiver is wired to 일반암 and 고액암 through `pols_payer`), the high and minor rows'
`wait_months` and the similar row's `benefit_ratio` (the model point's `similar_ratio` is read
instead). No defect moves a number S's goldens pin: each is a state S should never reach,
refused in SEC alone (§9 item 7).

*Names:* none. Every column of the eight CSVs, case-insensitive after NFKC, for 116 strings:
the seven carriers [S1]–[S11] cite and the other firms the citations name (three news outlets,
a portal, three mirrors and an insurer of the cross-product register), by legal name,
brand, English name and short form; their products and options (태평삼대, e암보험, e시그니처암보험,
e암치료비보험, 첫날부터라이나암보험, 퍼펙트케어암보험, 소문난NEW암보험, the robot-surgery brand and three drug
brands the docstrings name); file codes, editions and URL host labels. `provenance` names only
public bodies.

*S tests:* `test_inputs_live_beside_the_model_and_carry_their_provenance` (line 2388) pins the
exact set of eight CSVs and fails once the SEC table and the companion sit beside the model;
its loop over every CSV of the folder also asks each to be UTF-8 without a BOM, which the
generator's files must be. `test_an_input_can_be_swapped_without_touching_formulas` (2420)
writes `incidence_table_doubled.csv` beside the shipped model. In the conventions,
`test_every_csv_beside_the_model_is_actually_read` and
`test_every_assumption_csv_carries_provenance` fail `Cancer_KR_S` with the two SEC files beside
it (KR5's port and exemption, the companion's first column `point_id`), and, registered,
`Cancer_KR_SEC` fails the `_S` suffix test, the `point_id` parameter test at EC and the
read-once test without an `INPUT_FILES` entry. `test_round_trip_is_stable` copies every CSV of
the folder, which does no harm.

*Decided,* each as the analysis recommended:
1. One companion, two share columns, 60 lags, sparse to `min(60, d − W)`; the ultimates are
   two scalar columns.
2. A graduation at the valuation instant is in the opening state: SEC's graduation flows
   read 0 at `t = 0` on a point in force, and T2 compares them from `t = 1`, as jplib's
   `unlock`.
3. `treat_cum_pp` stays as S has it, keyed by months since a diagnosis, admitted by name in
   the rules test.
4. What S's own checks reject is refused by name in SEC: `hosp_day_cap_days` below the care
   table's longest stay, a non-zero `cv_floor_ratio`, a `cv_post_pay_ratio` past 1, a
   non-zero ultimate treatment hazard, tier shares breaking the subset or additive rule.
5. The account's floor is written value first in SEC, bit for bit, and a non-finite
   `prem_int_rate` or an allocation loading past 1 is refused.
6. `check_net_cf`'s tolerance scales by `max(policy_count(), 1)` as well.
7. The menus are literal sets in `Data`, and the ages lower-case References
   (`issue_age_min` 15, `issue_age_max` 65, `expiry_age_max` 100).
8. The mortality table is held to the contract's ages, 15 to 100 for each sex.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3,
on scratch copies of `products/cancer/` (nothing under `lifelib/` was written), one heavy
process at a time. Other analyses ran beside these: the 1-minute load was 1.0 for S's sweep
and 4.5 to 9.3 for everything after it, so times are long; each peak is `wait4`'s.
- *S's run.* A read takes 0.22 s. The ten points through `result_cf()` (19 columns),
  `result_pols()` (19) and the ten checks take 31.38 s (42.8 s wall, peak 1,793 MiB, the ten
  points' caches held together): 7,030 rows, every check True, 998,606 cache entries, 59,817
  to 145,017 a point. Frames 721, 721, 721, 841, 1,021, 421, 541, 661, 601 and 781 rows on
  points 1 to 10, each from `t = 0`, `pols_if_init()` 1.0: all new business. The S module, run
  on a scratch copy of krlib, 245 passed in 58.0 s (69.4 s wall, peak 1,815 MiB, load 6); the
  conventions for `Cancer_KR_S`, 29 passed and 1 skipped in 56.2 s.
- *Cold depths*, modelx's stack trace on a model just read, `T = proj_len() − 1`:

  | Call | Depth |
  |---|---|
  | `net_cf(T)`, composite designs | `2T + 10`: 1,450 on points 1 to 3, 2,050 at the longest cover (points 5, 101, 102: 1,021 months) |
  | `net_cf(T)`, no-waiver design | `2T + 11`: 1,211 on point 9, 2,051 at the longest cover (scratch 103, 104) |
  | `pols_healthy(T)` | `T + 6` |
  | `pols_*_dur(T, k)`, `pols_waived`, `pols_minor` | `2T + 4` to `2T + 7` |
  | `pols_if(T)`, `similar_used(T)`, `claims(T)`, the residuals | `2T + 4` to `2T + 9` |
  | `av_pp(T)`, `cv_pp(T)`, `claims(T, "DEATH")` | `T + 8` to `T + 10` |
  | `similar_avail(T)`, `treat_cum_pp(T)` | `T + 5`, `T + 1` |
  | `waived_grad(T, 5)`, `minor_grad(T, 5)` | 1,329 and 671 at `T` 720 (the healthy and diagnosed chains read at `T − 61`) |
  | prototype one cell a month, `net_cf(T)` | `T + 10` (composite), `T + 12` (no-waiver); the buckets `T + 5`, `T + 6`; `pols_if` and `similar_used` `T + 9`; `av_pp` and the cohort ledger's residual `T + 8` |

  The heads ran on points 1 and 103, the prototype on points 3, 5, 101 and 103. 78 s for the
  fourteen `net_cf` calls and 246 s for the 50 heads, peak 335 MiB; the prototype's 28 calls
  123 s, peak 317 MiB.
- *The prototype.* A scratch copy of S keeps the policy clock, keys `Projection` by
  `(point_id, d)` and bases its four recursions (the healthy count, Z, its use and the account)
  and twelve bucket chains at `d` on the opening state above, the shares times `pols_if(d)`,
  the repricing on its history, its graduation flows and the cohort ledger's residual reading
  the companion for cohorts diagnosed before `d`, and any read of a month before `d` raising
  or found by a scan of every cache. Every value every cell cached, at every key,
  was compared with S at the same key, and both reports row by row, from `d` to the frame's
  end; residuals absolutely, `similar_used` by its increments, everything else relatively with
  no floor:

  | References | Rows (twins) | Values | Largest difference | Time, peak |
  |---|---|---|---|---|
  | shipped | 92 (11) | 8,863,789 | 4.9e-13 (`net_cf`, point 7 at 64); residuals 5.8e-11 won | 788.6 s, 605 MiB |
  | void adjustment, ρ 0.05, diagnosed lapse 1.5, incidence 1.2, mortality 1.25 | 33 (8) | 3,146,811 | 2.4e-14 (`claims`, point 2 at 64); residuals 4.4e-11 won | 324.2 s, 605 MiB |
  | mortality 3.5 and the void adjustment (the cap binding at 99) | 13 (3) | 541,439 | 2.0e-15 | 90.8 s, 605 MiB |

  The rows: point 1 at 0 to 4, 11 to 13, 15 to 17, 27 to 29, 52, 62 to 65, 83 to 85, 239 to
  241, 446 to 448, 719 and 720; points 2 to 10 and scratch 103 at 3 to 12 months each, among
  the splice months above; under the second set point 3 at 0, 1, 119 to 121, 239 to 241, 245
  and 719, and points 1, 2, 5, 6, 9, 10 and 103 at 2 to 7 months each; under the third points
  1, 5 and 103 to their last row.
  Every twin matched bit for bit, every row closed all ten checks, no read fell before `d`, and
  each opening bucket, the companion's lags summed, matched S's `pols_*_dur(d, k)` to 3.6e-15.
  Sent through a CSV read back by pandas' default parser, five rows matched to 2.2e-12 (`av_pp`
  of point 9 at 240), the parser's, which the harness's writer avoids.
- *Each state dropped*, every check still True:

  | State dropped | Point, month | Effect over the remaining frame |
  |---|---|---|
  | the companion, its lives in the ultimate buckets | 1 at 64 | care claims to −84, −89 and −100 % a month; the account paid on death to +297 %; `net_cf` +0.02 %, to 6.8 % a month |
  | the companion, its lives as just diagnosed | 1 at 64 | care claims to +155, +207 and +266 % a month; `net_cf` −0.19 %, to 18 % a month |
  | the companion a month late (lag ℓ read as ℓ + 1) | 1 at 16; 1 at 64 | care claims to 4.5 to 7.0 % a month; `net_cf` to 0.28 % and 0.48 % a month |
  | the companion a month early | 1 at 16; 1 at 64 | `pols_minor` to 8.7 % and 2.5 % a month; care to 4.0 % |
  | the diagnosed lives (healthy share 1) | 1 at 64; 1 at 240 | premiums +0.59 % (at 64); 특정소액암 diagnoses +0.73 % and +5.8 %; `net_cf` to 8.0 % and 24 % a month |
  | the minor state folded into the waived | 1 at 64; 1 at 240; 9 at 64 | premiums −0.15 % (point 1 at 64); `pols_waived` +1.4 %, +11.6 % and +11.9 % |
  | Z (opened at 1) | 1 at 64; 1 at 240 | 유사암 claims +0.44 % and +2.27 % |
  | the account (opened at 0) | 1 at 64; 1 at 240; 9 at 64 | the account paid on death −63 %, −100 % and −69 %; `net_cf` +10.3 %, +9.7 % and +53.6 % |
  | the repricing (ρ 0.05, opened at 1) | 3 at 245 | premiums −9.30 %; `net_cf` +1.9 % |

  A companion a month late is refused by `Data`'s lag rule only while the vector fills (`d <
  W + 60`): at 16 it would hold lag 14 past `d − W` = 13. 26 rows, the undropped baseline
  among them, 196 s, peak 487 MiB.
- *History* (K14), the prototype at today's References opened from S read at its own:

  | S read under | Point, month | The column, from the history / from today's References | Σ `net_cf`, from the history / from today's, in won |
  |---|---|---|---|
  | incidence loading 1.3 | 1 at 64 | healthy 0.990558 / 0.992730; waived lags 0.007297 / 0.005617; Z 0.994371 / 0.995667; account ₩2,143,207 / ₩2,252,731 | −8,849,173 / −8,908,813 |
  | incidence loading 1.3 | 1 at 240 | healthy 0.929465 / 0.945379; waived ultimate 0.025578 / 0.019659; Z 0.971242 / 0.977805; account ₩7,067,199 / ₩8,157,074 | −11,427,786 / −11,869,802 |
  | `prem_int_rate` 0.04 | 1 at 240; 9 at 240 | account ₩9,774,690 / ₩8,157,074; ₩35,874,699 / ₩30,190,955 | −12,465,532 / −11,869,802; −34,460,523 / −28,805,545 |
  | ρ 0.05, the factor alone | 3 at 245 | 1.1025 / 1 | −11,323,518 / −11,127,793, today's premiums 9.297 % lower |
  | diagnosed lapse 3 | 9 at 120 | healthy 0.958571 / 0.956053; waived lags 0.012903 / 0.013472 | −21,109,485 / −21,112,756 |

  A prototype `premium_factor` copying S's `ρ == 0` short-circuit ignored the column: its first
  run of the ρ case gave premiums +0.000 %. 95 s, peak 397 MiB.
- *The restatement S admits*, point 1 as a new point at its attained age with the payment
  term remaining, per policy in force at `d`, in won:

  | d | diagnosed | S from issue | restated | restated, no outset strain | `pols_if` +12 | claims | premiums |
  |---|---|---|---|---|---|---|---|
  | 12 | 0.10 % | −7,683,086 | −7,684,406 | −7,060,406 | −0.86 % | −5.23 % | −2.68 % |
  | 60 | 0.67 % | −10,436,181 | −8,819,625 | −8,195,625 | −2.93 % | −15.56 % | −7.42 % |
  | 120 | 1.68 % | −13,080,867 | −10,653,096 | −10,029,096 | −3.93 % | −18.17 % | −6.66 % |
  | 228 | 4.93 % | −16,238,003 | −14,392,586 | −13,768,586 | −4.31 % | −13.22 % | +1.46 % |

  At 300 (age 65) the policy is paid up, which no S point can write. 36 s, peak 824 MiB.
- *Malformed inputs*, a model read for each case, one point each: 83 cases, three shipped
  baselines, two legitimate settings (the cap binding, the void adjustment on) and 78
  malformed or off-menu, of which 41 projected with every check True, 26 with some check
  failing and 11 raised (*S's own defects met*), 550.7 s, peak 317 MiB; and on their own, the
  eleven raises again for their messages, the incidence loading of 500 read month by month and
  the diagnosed lapse factor of 300.
- *The totals* over the 7,030 committed months: non-zero claim kinds 0 in 11 months, 1 in 11,
  2 in 16, 4 in 237, 5 in 964, 7 in 656, 8 in 2,147, 9 in 2,988. Left to right, the claims'
  total parts from S's `sum` in 2,506 months, `risk_prem_pp`'s in 2,442, `pols_waived` in 1,249
  and `pols_minor` in 1,195; a Neumaier loop in none. 49.5 s, peak 356 MiB.
- *The count scaled*, S's `pols_if_init()` patched to c × (1 − `void_prob()`), every point,
  each check's largest residual over its tolerance: at 2.5, 10⁶, 10⁷, 10⁸, 1.3 × 10⁸ and
  2 × 10⁸ the three count checks stay below 3.6e-6 and `check_similar_ledger` at 5.3e-5, while
  `check_net_cf` reaches 2.3e-8, 0.0076, 0.098, 0.78, 0.98 and 1.56, False at the last (point
  6, month 12). 244.8 s and 74.8 s, peak 364 MiB.
- *M0's items, bit for bit:* every value either model caches on every shipped point, by
  `float.hex` (a zero's sign among them), 998,576 values a sweep (998,432 under the cap's
  set), 0 differing in each case: the count as a column read times `1 − void_prob()`, at the
  shipped References and with the void adjustment on (280.5 s); the mortality cap bound second,
  shipped and with the cap binding (249.0 s); the account floor value first, the same two sets
  (314.0 s); the five residual floors of the treatment, tier and surrender-value checks value
  first, shipped (120.4 s); the surrender charge's floor and the stay check's value first,
  shipped (96.6 s); peaks 894 to 1,200 MiB.
- *Names:* 116 strings, 8 files, 1,258 cells, 0 hits.

#### Record — M11, done 2026-12-21

Built in three commits in a worktree of its own, as KR2 and §7 ask, and landed by
cherry-pick after `26b00a5` (Medical's review rework, which touches none of Cancer's files),
the hashes as landed:
`Cancer_KR_S` copied with only `_name` changed (`5e96823`), the enhancement (`b52d5ee`), and
the Phase 1 fingerprint frozen alone (`2122dfa`), on the branch's tip `c3ebc9a`. The worktree
was fast-forwarded from `main` (`85a929a`) to `2272cd0` first, and the copy committed there
as `547e668`. As the tip moved, the commits were rebased onto it five times: onto `e65d9fc`
(§4's *Decided at the review of M15*; clean), `d9f4c69` (plan only; clean), `0418ed4`
(WholeLife's E step and T1's release), `86ca469` (VA's E step) and `c3ebc9a` (Term's C step).
The last three met conflicts in the shared files, each resolved keeping both sides: the
`sec_kr` matrix, now `[term_life, immediate_annuity, indemnity_medical, whole_life,
variable_annuity, cancer]`; krlib's `index.md`, WholeLife's and VA's sentences and then
Cancer's, "the sixth"; the registry's header comment, Term at "EC" beside it;
`kr_sec_support.py`'s helpers and product specs, rebuilt from the two sides' inserts at the
same two places, the merged file equal to the tip's with Cancer's blocks removed; and four
comments of `test_model_conventions_kr.py`, each naming every model. The fingerprint was
frozen on the enhancement as it stood at `c78a5b1` and carried through the rebases by
`git am`, unchanged; the enhancement's last amendment, on `c3ebc9a`, touched comments, the
default run's not-finite cases and the `sec_kr` job's comment and timeout, no number. One
agent built it, injecting 60 faults into a scratch copy (*Faults*).

| Step | Commits |
|---|---|
| The copy | `5e96823` |
| The enhancement | `b52d5ee` |
| The fingerprint | `2122dfa` |

`5e96823` adds the model's 4 files, 2,606 lines; `b52d5ee` changes 18 files, 9,853 lines
added and 1,278 removed; `2122dfa` adds the fingerprint's 3,173 lines to
`test_cancer_kr_sec.py` alone.

**What exists now.**

- *The model*, `products/cancer/Cancer_KR_SEC/`, at stage `"E"`: `Projection` parameterized
  by `point_id`; S's string timings and kinds; pandas lookups through `Data` cells that check
  each table first. 31 cells new (the two clocks and the count, `policy_count`,
  `duration_mth_init`, a closed-form `duration_mth`, `t_entry`, `end_mth`, `is_active`,
  `pols_new_biz`; the eight accessors of the opening state; the sixteen `*_frac` shares), 71
  of S's rewritten and 54 kept, `model-sec.md`'s *Departures* table giving each rewritten
  group and why; `Data` 15 cells new and `model_point_table` rewritten.
  - *Counts*: every count `policy_count()` times a share per policy counted, jplib's
    `Cancer_JP_SEC` form, so that no value per policy moves with the count; `pols_if` the
    `BEF_DECR` count; `BEF_NB` the count less the month's new business as it enters, the
    validity adjustment's voids left out where `void_adjust` is on; nothing counted or read
    before `t_entry()`; the maturity at the 100세 계약해당일 taking the lives left, the count
    carried into `t = proj_len()` 0.0.
  - *The opening state*: six columns (`pols_healthy_init`, `pols_waived_ult_init`,
    `pols_minor_ult_init`, `similar_avail_init`, `av_pp_init`, `premium_factor_init`) and
    the companion `diag_cohorts_sec.csv`, two share columns of 60 lags, sparse to
    `min(60, d − W)` (§6.5, *Decided* 1). Each bucket is one cell a month based at
    `t_entry()`, opened at the instant as its twelve lags summed in lag order, the sixth as
    the ultimate; the cohort at lag `l` graduates at `t = 12 ceil(l / 12) + 1 − l`, read from
    the companion at its own month; a graduation at the valuation instant is in the opening
    state, the graduation flows 0 at `t = 0` on a point in force (*Decided* 2).
  - *The clocks*: every contractual test on the policy clock (면책기간, 감액기간, the lapse
    curve, the 납입기간 and the 미지급형 cliff, the 해약공제액's run-off, the 갱신 repricing,
    renewal commission from policy month 12, the 100세 계약해당일); expense inflation on the
    valuation clock (D7); acquisition and the initial commission on `pols_new_biz(t)`
    alone; `treat_cum_pp` on its cohort's own clock, as S has it, admitted by name
    (*Decided* 3).
  - *Floors and checks*: the account's floor and the surrender value's written value first,
    and every check's own; the checks' tolerances scaled by `max(policy_count(), 1)`,
    `check_net_cf`'s by the sum assured too (*Decided* 6); each check reads `proj_len()`
    first.
  - *Refusals*: `Data.model_point_table`, fourteen rules in order, the menus literal sets
    (`expiry_age` 100, `pay_term_y` 0/10/20/30, `wait_months` 0/3, `reduction_months`
    0/12/24), the issue values on a point not yet in force, a factor on a 비갱신형 point, the
    유사암 tier used without the diagnosis module, an ultimate before `W + 61`;
    `Data.diag_cohorts`, seven rules, the states summing to 1 within `state_sum_tol`, 1e-10,
    refused unless finite; each assumption table checked before a value of it is read
    (`mort_age_first`, `incidence_grid`, `tier_share_grid`, `incidence_by_age`,
    `tier_ladder`, `excess_hazards`, `care_rows`, `lapse_rate_first`); `proj_len()`
    refusing, by name and in a stated order, every Reference not finite or outside its
    domain (a non-finite `prem_int_rate` and loadings past 1 among them, *Decided* 4 and 5),
    what S's own checks reject (the stay cap below the longest stay, a 미지급형 value during
    the 납입기간, a post-payment ratio outside 0 to 1), the contract's bounds through
    lower-case References (`issue_age_min` 15, `issue_age_max` 65, `expiry_age_max` 100) and
    the mortality table held to them (*Decided* 8), a point past its frame, cohorts short of
    their lags, a 갱신형 point repriced before its first 갱신, and each loading past its
    bound: the incidence loading's on its invasive and its 유사암 paths and the diagnosed
    lapse loading's.
- *The inputs*: `model_point_table_sec.csv`, 30 rows, and `diag_cohorts_sec.csv`, 943 rows,
  written by `python tools/gen_sec_points.py Cancer_KR_SEC` from the `SecSpec` in
  `kr_sec_support.py`, the analyst's proposal (eighteen derived rows, one future, one
  `derived_refs` row at (3, 245) under a 5% repricing), never typed; `--check` clean.
- *Around it*: the registry entry after its twin at stage `"E"`, with `INPUT_FILES`; the
  conventions' five comments naming the model and why it has no entry; the `sec_kr` job's
  `cancer` leg, which `test_compiled_conventions_kr.py`'s job test holds, the job's comment
  and its timeout, 150 minutes (*Decisions*, 3); `run_sec.py` (ASCII, KRW, romanized;
  `--cython` stops with `build_sec_cy.py`'s message at stage `"E"`); `model-sec.md`;
  krlib's `index.md`, its row and the SEC paragraph; the doc pages from
  `gen_scaffolding.py`.
- *The tests*, `tests/test_cancer_kr_sec.py`, 913 cases, 380 by default: T2 and T3 on a core
  of 15 rows by default and the full grid's 449 under `sec_full`; the rules test (R1, R2,
  no read past `t + 1`, `OWN_CLOCK` admitted by name); the every-state test; the guards
  outside cover; the block; the core's reach; each residual's floor against its check and
  its partings; the cold chains one cell a month at the 1,021-month cover and 120 months
  on, and no chain cell formatting text; T5 (malformed rows and cohorts, the horizon and the
  tolerance, past the frame, the contract's bounds, the mortality table cut short, cohorts
  short, a 갱신형 point repriced early, every Reference's domain with each loading's edge
  found float by float, `proj_len()`'s order of refusals, not finite on every point, held
  values, the interface's edges, unreadable tables and their edges, float keys); the floors'
  NaN, each replacement the cell's own formula but NaN at one month; the checks' NaN in
  each check's own range; the committed pass (D3's closed form, R2 under `CALL_DEPTH` 60,
  the roll-forward, every check, `result_pols` beside S's, the committed rows against S);
  T4's scaling and ten million; the two clocks, inflation, new business, the policy clock's
  events, the validity adjustment, the mortality cap binding in both models; K14's history
  rows, each reader of each column; every menu member; the extract; the page's unread
  columns; the runner; the docstrings; the shared tables; T6; C2.

**Departures and precisions.**

1. *No fixture holds the committed model swept.* Swept whole it holds 5.2 GiB (2,892,629
   cached values over 16,598 rows, 151.4 s), past KR6's 4.5. One module fixture,
   `committed`, sweeps each committed point once, cold, under `CALL_DEPTH`, grouped by S
   point, records its checks, its two reports, its roll-forward and, on the rows it
   compares, its comparison with S, and releases it; the tests over the committed points
   assert on the record. C2 reads the record's frames through a stand-in for the model
   (`_Recorded`, `kr_registry.point_keys` and `projection` patched for the one test), so
   that no point is projected twice; `gen_sec_fingerprint.py --check` compares the model
   itself.
2. *The default run is past KR6's five minutes* (*Measured*), within its 4.5 GiB. Its costs
   are the committed pass, the runner's block, T6's regeneration, the history rows, the
   splice's S points, the guards and the cold chains, each over frames of 301 to 1,141
   months, six to eight times another product's (*Decisions*, 1).
3. *`mort_be_factor` NaN is held*, the cap's and the NaN tests' route, as Term_KR_SEC's,
   where infinity and below 0 are refused on every point.
4. *The issue values on new business are required* (Data rule 12), jplib's form, not blanks.
5. *The four expenses, the two commission rates and the inflation are held*, not refused:
   each value not finite fails `check_net_cf` on every committed point it reaches, and the
   inflation leaves the one-row frames as they are (`HELD_NONFINITE`).
6. *`check_net_cf_resid` is 0 outside the frame*, from `t = proj_len()`, where S's
   `result_cf().loc[t]` raised `KeyError`, which `full_sweep` and a compiled array meet.
7. *No rate is read before issue* (R1): the diagnosis shares, `check_cancer_roll_fwd_resid`
   and `check_tier_shares_resid` answer 0 before `t_entry()` without reading one, and
   `result_pols`' rate columns read the rates from `t_entry()`, 0.0 before; on a twin each
   is S's.
8. *`void_prob` is 0 on a point in force*, the validity adjustment made on new business
   alone: T2 exempts it, T3 compares it, the validity test holds it in force.
9. *The graduations are compared from `t = 1`* on a row in force, `similar_used` by its
   increments and its level with `similar_avail`, `treat_cum_pp` and its check at their own
   months.
10. *The splice months gain 599 to 601*, the fifth 갱신, where the core's 갱신 rows are; the
    core dropped (2, 700) and (4, 839), whose S points it would sweep for one row each, and
    reaches every branch without them.
11. *Each residual's floor is a tenth of its check's tolerance* (§4, *Decided at the review
    of M15*, refined), in the splice's `_compare` and T4's scaling, where the harness's
    1e-9 sat outside the count checks' 1e-10; the module states the three figures, and
    `test_each_residual_floor_is_inside_its_check_and_above_its_partings` holds them on
    the grid it runs. On the full grid's 449 rows: the statement's, tolerance 5.0e-3 won,
    floor 5.0e-4, largest parting 5.8e-11 (point 6 at 1); the surrender value's, 3.0e-3,
    3.0e-4 and 0; the 면책기간 claims', 1e-10, 1e-11 and 0; the counts' roll-forwards,
    1e-10, 1e-11 and 3.4e-16 (point 10 at 13), 6.9e-17 and 3.1e-17; the 유사암 ledger's,
    1e-10, 1e-11 and 6.0e-15 (point 5 at 1,019); the rest 0.
12. *The held-values test's full grid* takes the core's points and the one-row frames, each
    value of each Reference; every committed point would cost the full grid an hour.
13. *The Reference domains' comparisons with S* run by default on one accepted case per
    kind of reader (`DOMAINS_COMPARED`), every accepted case on the full grid.
14. *The not-finite test asks each Reference at NaN and at infinity by default*, the
    tolerance at both, where the first build asked one value: two faults passed the default
    run that way (*Faults*).
15. *The K14 rows* are generated by the history fixture from S under their References
    ((1, 64) and (1, 240) under a 30% incidence loading, the latter with a 4% crediting
    rate; (9, 240) at 4% with the diagnosed lapse tripled), but the committed (3, 245); each
    reader of each column is held at the months it reads it, the repricing in every month.
16. *The chain-refusal test counts every cell a stack of the cold call holds twice*, not
    the deepest path's alone, so that the 유사암 ledger's chain is held.
17. *The NaN-residual test reads each check's own range*, `check_cancer_roll_fwd`'s every
    month but the last and `check_similar_ledger`'s the months a policy is in force, as S's.
18. *Two states S never brings a point to are refused* (§6.4's review, the band mix): the
    유사암 tier used on a point without the diagnosis module (Data, rule 13), and a 갱신형
    point repriced before its first 갱신 (`proj_len()`, which holds `renewal_months`).
19. *No year-keyed ledger*: Cancer keeps its state by the valuation month; the rules test
    holds that no cell is read before `t_entry()`, but `OWN_CLOCK`'s, nor past `t + 1`, the
    month-keyed form of §4's *Settled by Medical's E step* (WholeLife's *Decided* 5).
20. *`STATEMENT_CELLS`*: S's sweep caches every S cell but `policy_id` and
    `prem_int_rate_used`; `_sweep_s` evaluates the latter, so T2 and T3 compare it.
21. *Names*: S's docstrings carry none; the files authored here carry none, and no docstring
    was reworded for one. The `sec_kr` job's timeout moved from 60 to 150 minutes, for
    Cancer's full leg (*Decisions*, 3).

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed.py` (elapsed, the children's peak RSS, the 1-minute load at start and
end).
- The module by default, `-m "not cython"`: on `2122dfa` it was still queued for a
  `heavy.sh` slot, behind the other agents' slot runs, when this record was written;
  `scratchpad/m11/final_default.txt` takes its result when it runs. On `0db5f57`, 371
  passed, 507 skipped and the unfrozen fingerprint failed, in 983.6 s, peak 2,206 MiB,
  load 4.26 to 1.87, and on its first build in 1,524 s at load 5.2 to 6.3. Every test
  of the final module passed on the full grid below, which holds the default run's
  cases; the final tree differs from `da9d77c` by the rebase onto `c3ebc9a`, which
  touches no file of the product's, and by comments, the `sec_kr` job's timeout and
  the default run's not-finite cases at infinity and the tolerance at NaN, which the
  full grid ran.
- The full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts on `da9d77c`,
  the same tests as the final tree's but the default run's not-finite cases at infinity:
  `-k TestTheSplice`, 449 passed in 3,903.5 s, peak 4,779 MiB, load 4.62 to 5.06, the fault
  driver running beside it; and `-k "not TestTheSplice"`, 464 passed in 2,964.0 s, peak
  1,582 MiB, load 4.27 to 4.21, with 28 `RuntimeWarning`s of a subtraction of infinities in
  the held values' cases. An hour and fifty-five minutes in all.
- The conventions' Cancer cases (`-k Cancer_KR`), on `c78a5b1`'s model before T1's release:
  T1 alone 230.6 s, peak 7,001 MiB; the other 65 passed and 2 skipped in 279.6 s, peak
  5,418 MiB. The module's Cancer cases run whole were killed by the kernel twice beside
  other agents' runs, at 6.3 and 7.8 GiB. With T1's release (`4f224e9`), the whole suite below holds the module's Cancer cases: `test_every_sec_frame_starts_at_the_valuation_date[Cancer_KR_SEC]` 126.9 s, `test_pols_if_is_the_start_of_period_count[Cancer_KR_SEC]` 113.0 s and T1 78.5 s its slowest three.
- krlib's suite without the SEC modules: on `2122dfa`, through `heavy.sh --big`, 2,278 passed, 17 skipped and 4 deselected in 1,564.1 s, peak 7,255 MiB, load 3.20 to 2.47, the conventions holding Cancer_KR_SEC beside the five other SEC models and the job test its module.
- Twins against S at rtol 0 and atol 0, before the tests: 0 mismatches on all ten (182.8 s,
  4,042 MiB); the 18 committed derived rows S's from their month in every cell, inflation
  0 in both (225.1 s, 4,538 MiB).
- The committed model swept whole: 16,598 rows, 2,892,629 values, 151.4 s, peak 5,229 MiB;
  S's ten points 7,030 rows, 998,606 values, 58.6 s, peak 1,793 MiB.
- Generated inputs: `gen_sec_points.py Cancer_KR_SEC` 70.9 s, 1,533 MiB; `--check` "the
  generated files are current", 58.2 s, 1,533 MiB, on `2122dfa`. Fingerprint: frozen in
  111.9 s, peak 4,469 MiB; `--check` on `2122dfa` printed "Cancer_KR_SEC reproduces its fingerprint", 177.1 s, peak 4,449 MiB, and was then killed by the kernel as it exited, beside two other agents' slot runs (exit -9 after its verdict).
- Names search: 74 terms from `sources.md`, the ten CSVs, the two generated among them: no
  hits; with `--extra` and §6.5 *Names*' carriers, products, the robot-surgery brand, file
  codes and host labels (53 more), 127 terms: no hits. The authored files, the model, the
  page, the runner and the module, searched for the same: none but "straight".
- The rest of the gate, on `2122dfa`: `check_sec_harness.py` exit 0, krlib's copy with 149
  compared and 77 and 47 set aside; `gen_scaffolding.py lifelib/libraries/krlib
  --dry-run` 0 files; `doccheck.py` 609 pages, 0 warnings or errors (346.7 s, 1,794 MiB).

**Faults.** 60, each injected into a scratch copy of krlib, one at a time, never committed,
by `scratchpad/m11/faults/drive.py`, each run first against the tests named for it with
`-x`, then, where those passed, against the module by default; the first failing test is
the one recorded. 57 were caught by the default run; one is an equivalent mutant; two passed
the default run and are now caught by it.
- *An opening column ignored or misread*: the healthy share, a cohort read a lag off, the
  waived ultimate, the 유사암 tier, the account, the repricing, the renewals counted from
  issue, a graduation at the wrong lag and one at the instant not held in the opening state
  (the splice); the 유사암 use opening at 0 (K14's history test).
- *A contractual test on the wrong clock*: the policy month as `t`, the attained age, the
  policy year, the 감액기간, the premium's end and renewal commission on the valuation clock
  (the splice); expense inflation on the policy clock (the held values' inflation case).
- *The count*: new business counted in force (the block); the count in force dropped (the
  roll-forward); the validity adjustment in force, acquisition and the initial commission on
  the count in force (the splice); the roll-forward's tolerance unscaled (ten million); the
  healthy chain based at `t == 0` and a diagnosis share unguarded before issue (T3).
- *The guards*: mortality and a graduation unguarded outside the frame (the guards test).
- *The floors and the checks*: the account's floor, the mortality cap and the tier shares'
  floor bound first (the floors' NaN test); a check written to pass NaN and one a month
  short (the NaN-residual test); a check without its leading `proj_len()`, an equivalent
  mutant, its `range(proj_len())` reading the frame first; and a check reading a residual
  before `proj_len()`, which passed the default run, where the tolerance was asked at
  infinity alone: the full grid's `roll_fwd_tol at NaN` failed it, and the default run now
  asks it.
- *A refusal removed or misplaced*: the issue age bound off by one and the expiry bound
  removed (the contract's points); the mortality table's range (its test); the cohorts'
  count, and that count moved after the no-waiver block (its test); past the frame (its
  test); the invasive and the diagnosed lapse loadings' bounds removed (the loadings'
  edges, found by the module run); the incidence bound refusing at its edge (the same); the
  loadings' sum let past 1 and refusing at 1, and the stay cap let below the longest stay
  (the domains); a 갱신형 point repriced early (its test); `sa_ref` refused after the bases
  (the order of refusals); and the incidence loading's finiteness dropped, its NaN still
  refused by its bound, which passed the default run, where the loading was asked at NaN
  alone: the full grid's infinity failed it, and the default run now asks it.
- *`Data`*: a payment term off the menu, an issue value on new business, an early ultimate,
  the 유사암 tier used without the module (the malformed rows); the states' sum held
  loosely and a lag past `d − W` (the malformed cohorts); a mortality rate past 1 and a
  first-year lapse rate of 0 (the unreadable tables); the horizon not held whole and the
  state tolerance not held finite (their tests).
- *The generator*: a cohort carried a month short (the splice).

**Carried into the C step and after.**
- §6.5 *C* as the note has it: the arrays, the codes, the companion's two columns as arrays
  of 60 lags a point, the twelve buckets' caches (`t` 1,141 at the longest cover and the
  horizon), the residuals' loops and `treat_cum_pp`'s own clock.
- The committed pass's form, and C2's stand-in, for the compiled model's tests.
- `CALL_DEPTH` 60 and the chain overhead 16 at the 1,021-month cover.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *The default run past KR6's five minutes*: sixteen minutes on `0db5f57` (983.6 s at
   load 4.3 to 1.9), 25 at load 5 to 6, peak 2,206 MiB, within 4.5 GiB. The
   cuts available: the runner's block and T6 to the full grid (about four minutes), the
   committed pass's S comparisons to the full grid (two), the guards and the cold chains'
   second design (three). Recommend accepting it, each a test the plan asks for by
   default, the frames six to eight times another product's.
2. *K21, the conventions with Cancer_KR_SEC*: its T1 peaked at 7.0 GiB before `4f224e9`'s
   release, and the rest of its cases at 5.4 GiB; with T1's release the whole krlib suite, the conventions among it, peaks at 7,255 MiB with Cancer registered, the conventions' Cancer cases its three slowest. Recommend
   reading CI's `test` job's peak on the first run; if it nears the runner's memory,
   release each point in `test_every_model_point_projects` as T1 now releases its twins.
3. *The `sec_kr` job's timeout*: Cancer's full grid took an hour and fifty-five minutes
   here under load, past the job's hour, so the timeout is 150 minutes. Recommend keeping
   it, or splitting Cancer's full leg by `-k TestTheSplice` if a leg's time matters more.
4. *`mort_be_factor` NaN held* as the cap's route, as Term_KR_SEC's: recommend keeping it.
5. *The two states S never brings a point to*, refused beyond §6.5's *Decided* list
   (*Departures*, 18): recommend keeping both.
6. *Every residual's floor a tenth of its check's tolerance*, the counts' and shares' too,
   beyond the money residuals the decision names (*Departures*, 11): recommend it for every
   later step.

*Decided,* on the builder's six questions, each as it recommended:
1. The default run keeps its sixteen to twenty-one minutes (428 passed and 485 skipped in
   1,252 s on the final tree, peak 2,213 MiB, waiting first for a memory slot), a recorded
   departure from KR6's five, the frames six to eight times another product's; if a CI leg
   grows, the runner's block and T6, then the committed pass's S comparisons, move to the
   full grid first.
2. K21: CI's `test` job's peak is read on its first run with Cancer registered; if it nears
   the runner's memory, `test_every_model_point_projects` releases each point as T1 does.
3. The `sec_kr` job's timeout is 150 minutes, Cancer's full grid having taken an hour and
   fifty-five minutes here under load.
4. `mort_be_factor` at NaN is held as the cap's route, as Term_KR_SEC's.
5. The two states S never brings a point to are refused beyond §6.5's *Decided* list.
6. Every residual's floor is a tenth of its check's tolerance, the counts' and shares' too,
   as §4 now holds (*Decided at the review of M15*, extended at the review of M9).
7. (The coordinator's.) A model whose committed points, swept whole, hold more than the
   module's memory sweeps each point once in a committed pass, records what its tests need
   and releases it, C2 comparing through a stand-in, as this module does at 5.2 GiB: the
   form for later long-frame products.

**Review and rework.**
- *The review* (`reviews/M11.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk` as cherry-picks, `5e96823` (the copy), `b52d5ee` (the E
  step) and `2122dfa` (the fingerprint), and the plan's *Record — M11*, against the brief,
  the plan, the analyst's notes, JPLIB-SEC-PLAN.md §4 and §6.7 with jplib's two Cancer
  records, and CLAUDE.md's two rules; it re-derived every committed column and all 943 lines
  of the cohorts, restated rows of its own in four sets (the last, d, under the mortality
  cap), and injected 35 faults into copies of its own (`review/M11/faults/`). No committed
  number is wrong, and the builder's seven decisions stand. Its twelve findings: one defect
  in what the model computes (1), eight gaps in what the tests hold (2 to 9), one in prose
  (10), one in the record (11) and one in the plan (12). Of its 35 faults the controls were
  caught; 23 passed every test meant for them (F08, F12 to F30, F33 to F35). Decision 1
  wanted the two kind-keeping cuts of the default run first, which the coordinator gave this
  rework.
- *How each was closed*, in three commits on `c638b1b` (Medical's C step's record), landed by
  fast-forward, the hashes as built. The
  worktree, clean, was reset to `ce387d1` (`git reset --hard`), the build's commits having
  landed as cherry-picks (`5e96823`, `b52d5ee`, `2122dfa`). The tip moved four times as the
  rework ran, each landing touching no file of Cancer's but the shared ones, in places of
  its own, and each move taken keeping both sides: to `ef26631` (Pension's E step), onto
  which the rework's first edits, not yet committed, were carried as a patch
  (`git apply --3way`); to `ad568a6` (CI's E step), onto which its first two commits, made
  on `ef26631` as `599c9ba` and `f10f963`, were rebased, and its prose carried as a patch,
  then committed as `7a9ec51`; to `aa14748` (VA's rework), onto which the three were
  rebased, the `sec_kr` job's comment meeting VA's new times on the line it shares with
  Cancer's, resolved by keeping VA's figures and Cancer's; and to `c638b1b` (Medical's C
  step), onto which they were rebased without a conflict, the job's comment then given the
  full grid's time. The hashes below are the final ones; the Cancer files of every tree
  the gate ran on are byte for byte the final tree's (*The gate*).

  | Finding | Commit |
  |---|---|
  | 1, the defect, with the tests that hold its fix, 12's cap variant among them | `3428e1d` |
  | 2 to 9, the tests, and decision 1's two cuts | `f2df0c5` |
  | 10, prose, and the job's times | `7c1ba6c` |
  | 11, the record | this record, below |
  | 12, the plan's | the cap variant in the module (`3428e1d`); §6.5's record of it and finding 1's decision, and *Departures* 12, the orchestrator's |

  - *Finding 1* (`3428e1d`), fix (a), the review's recommendation. `Data`'s rule 7 holds a
    point's healthy share, its lags' two shares and the two ultimates to sum to 1 within
    `state_sum_tol`, "or to 0 on a point counting 0", every share 0 then, and its message
    says so; the generator writes 0 where `Cancer_KR_S`'s count is 0
    (`_cancer_healthy_share`, the cohorts and the ultimates 0 there already), so that such a
    row's `pols_if_frac` is 0 and `risk_prem_pp`, `similar_used` and the account are S's: no
    위험보험료 charged and no 유사암 use booked on no life. The harness's docstring says jplib's
    Cancer harness keeps the split as at issue, `s.pols_healthy(d) / n if n > 0.0 else
    1.0`, outside this step: jplib's Cancer rows counting 0 open a hypothetical policy at
    issue. A new class, `TestTheCappedSplice`, holds T2 under the cap (§6.5's *Splice
    months*, finding 12): S and SEC under `SPLICED_REFS` and `CAPPED_REFS`, the anchor
    restated at 707 and 708, holding lives, and at 709, holding none, and the 30년납 point
    at 769, holding none (`CAPPED_GRID`; the anchor's 708 and 709 by default, all four on
    the full grid), each compared in every cell as T2 compares a row, the row counting 0
    asserted to carry every share 0 and the row holding lives a count and a healthy share
    above 0. The every-state test's capped set asserts that every row of S's under the cap
    counting 0 carries a healthy share and ultimates of 0. `model-sec.md`'s opening-state
    paragraph says what such a row holds. No committed row counts 0: `gen_sec_points.py
    --check Cancer_KR_SEC` is clean ("the generated files are current") and no committed
    number moves.
  - *Finding 2* (`f2df0c5`). `LATER_ORDER`, nine rows, and
    `test_proj_len_refuses_in_the_order_it_states_past_the_domains` hold `proj_len()`'s
    stretches past the References' domains in their order, each row breaking two
    neighbours and named by the earlier, the message whole: the expiry above a bound of 99
    before a mortality table cut at 90; that table before row 18, the anchor at its 100세
    계약해당일, moved to 721 past its frame; the frame's end before that row's lag 1
    dropped; the cohorts short on row 27, the no-waiver point at 240, before
    `lapse_canc_factor` −1; on row 20, the 갱신형 point at 120, made no-waiver, the loading
    −1 before `renew_reprice_rate` −1; the rate −1 before `inc_be_factor` 400, past its edge
    of 374.11; the renewal period 0 before a factor of 1.05 before the first 갱신; that
    factor before the loading past its edge; and the cohorts short, row 12 without its lag
    1, before the loading past its edge. The test's name holds the review's `-k`,
    `refuses_in_the_order`.
  - *Finding 3* (`f2df0c5`). `MALFORMED` gains four order rows, one in each stretch the review
    found unheld, and one for rules 1 and 2: no `premium` column beside a repeated
    `point_id` 16 (rule 1); the repeated 16 beside a negative count on 17 (rule 2); a
    duration of 240.5 beside a point issued 121 months on (rule 4); and that point beside a
    flag of 2 (rule 5): 14 order rows, one for each pair of rules 1 to 14 and rule 13's two
    alone. `COHORTS_MALFORMED` gains five: no `lag` column beside a blank `point_id` (rule
    1); a fractional lag beside a point the table lacks (rule 2); that point beside a lag
    twice (rule 3); a lag twice beside a lag of 0 (rule 4); and a share past 1 beside point
    13's states off 1 by twice the tolerance (rule 6): 7 order rows, one for each pair of
    rules 1 to 7 and the build's (2, 4).
  - *Finding 4* (`f2df0c5`). The states' sum is held at its edge and one float past it, each
    as the default parser reads back the writer's text (`_states_edge`, `_read_back`): on
    the anchor at 2, which holds no cohort and no ultimate, so that the states' sum is its
    healthy share alone and `1 − h` exact, the edge is 0.9999999999000002 (1 − h =
    9.99998e-11), which the edges test reads, the point projecting with every check True,
    and the first float past it that a table holds as itself is 0.9999999999 (1 − h =
    1.0000001e-10), which `COHORTS_MALFORMED` refuses on a table of its own
    (`COHORTS_TABLES`), naming the point. The mortality test cuts the table at 99 and from
    16 too, each refused on points 1, 6 and 16 by the whole message, and point 5, issued at
    15, by `mort_rate`'s own refusal on the table from 16.
  - *Finding 5* (`f2df0c5`). The loadings' edge test finds the diagnosed lapse loading's edge,
    float by float, on three lapse tables (`LAPSE_TABLES`): the shipped one, its first
    year's rate the largest; one whose post-payment rate, 0.3, is; and one whose rate at
    납입완료, 0.3, is, the curve rising to it. The largest rate is read from the file by the
    test (`_largest_lapse`, each branch formed as `lapse_rate` forms it), no longer from
    `Data.lapse_rate_max`, which a dropped branch would have moved with the test. The
    유사암 path is held, beside the share of 2.0 at 80, on an incidence table cut at 80 and
    a share table running to 100, the male ratio rising to 3.0 there (`_past_the_grid`):
    the rows `Data.incidence_by_age` gives hold every age 0 to 100 for each sex, and the
    edge is found at male 100, past the grid. A new test,
    `test_hosp_day_cap_days_below_a_later_year_s_stay_is_outside_its_domain`, reads a care
    table whose longest stay, 30 days, is in the fourth select year: a cap of 30 accepted,
    the anchor projecting with `check_hosp_cap` True, and 29 refused, whole. Its name holds
    the review's `-k`, `outside_its_domain and hosp_day_cap`.
  - *Finding 6* (`f2df0c5`). `FLOORS`, ten rows, each naming its point, sends each bound its
    NaN alone (`test_a_nan_that_reaches_a_bound_written_value_first_stays_nan`): the cash
    value's `max(CV − CV_std, 0.0)` by a NaN `cv_std_pp` on row 20, the 갱신형 point at 120,
    전기납 미지급형, whose `cv_pp` is 0 and reads no `cv_std_pp`; the surrender charge's
    run-off by `surr_chg_months` NaN, its formula replaced, on row 26, the no-waiver
    표준형 point at 84, `surr_chg_pp`, `cv_std_pp` and `cv_pp` then NaN and
    `check_cv_floor` False; and the stay cap's residual by `hosp_day_cap` NaN, its formula
    replaced, `check_hosp_cap_resid` NaN and `check_hosp_cap` False (§4, *Settled by
    WholeLife's E step*: a floor no accepted input reaches is held by setting the cell that
    feeds it). The cash value's `min(CV, 0.0)` takes a NaN only beside the `max`, `CV −
    CV_std` NaN whatever its other operand, so its order is unobservable while the `max` is
    written value first: the review's F08 is an equivalent mutant, as the comment above
    `FLOORS` says, and the row sending CV its NaN holds the pair.
  - *Finding 7* (`f2df0c5`). `_sweep_s` evaluates `pols_if_at(t, "BEF_LAPSE")` over the frame
    beside `"BEF_DECR"` and `"AFT_DECR"`, so that T2, T3, the capped splice and the
    committed rows compare it with S; its docstring, the comment above `STATEMENT_CELLS`, the
    splice test's docstring and the committed pass's say so.
  - *Finding 8* (`f2df0c5`). The cohorts test asks `pols_minor_init(1)` beside
    `pols_waived_init(1)` on each short point, for the frame's whole message.
  - *Finding 9* (`f2df0c5`). The every-state test gains a set of inputs, S and this model on
    a tier table whose general wait is 0 (`NO_WAIT`: the anchor by default, every point on
    the full grid), the rows generated from S there, each point's lags `min(60, d)`,
    asserted, and each accepted by `Data` and `proj_len()`. A new light test,
    `test_cohorts_that_fill_a_wait_the_tier_table_shortens_are_read`, holds it under the
    review's `-k` (`cohorts_that`): on that tier table the anchor at 12, its own wait 3
    months, holds lags 1 to 12, its lags 10 to 12 of shares 0 added, which `Data` reads and
    the frame accepts, every check True; and with lag 12 dropped the frame refuses the
    eleven, `W = 0`, whole.
  - *Finding 10* (`7c1ba6c`, the test module's in `f2df0c5`).
    - `model-sec.md`'s *Two clocks* and the package docstring: "every cell the two models
      share agrees at every argument `Cancer_KR_S` evaluates inside its frame", the page
      giving S's `mort_rate(-1)`, 0.00102747 on the anchor's twin, against this model's 0.0.
    - `result_pols`: "the rates are read in the frame alone, at its last row, the 100세
      계약해당일, too, outside cover as `Cancer_KR_S`'s report reads them there".
    - The splice test's docstring and the comment above `RESIDUALS`: each residual held to
      its floor, a tenth of its check's tolerance; the counts at `"BEF_DECR"`,
      `"BEF_LAPSE"` and `"AFT_DECR"` (finding 7).
    - The comment above `FLOORS`: `Cancer_KR_S` writes the account's floor, the run-off's
      and the stay cap's residual bound first; its 표준형 value it writes value first.
    - `model-sec.md`'s *Departures*: `av_pp` and `surr_chg_pp` (the floor value first, the
      run-off on the policy clock), `cv_pp` (the 미지급형 cliff on the policy clock) and
      `risk_prem_pp` (the shares, 0 where no policy is) each on a row of its own; and the
      checks' row: the count's three checks' tolerances scaled by `policy_count()`, where S
      read `pols_if_init()`, and `check_net_cf`'s by it too, beside the sum assured.
    - `proj_len()`'s docstring and the loadings' test: a month's incidence past 1 is
      refused, past which the lives would go below 0 by the month's own exit; at the edge
      they can round below 0 by hundreds of orders of magnitude, −3.7e-270 on the anchor,
      which no check reads the sign of. The page's sentence already said "past 1".
    - The `sec_kr` job's comment gives the final tree's times: about seventeen minutes over
      its core and an hour and forty-five over its full grid.
  - *Decision 1's two cuts* (`f2df0c5`). The runner's test runs, by default, the anchor cell
    and the anchor at 240, and the block on four rows of the committed table, a copy of the
    runner beside them, a row of each kind (`BLOCK_CORE`: twin 6, the anchor's one-row frame
    at 720, the no-waiver point issued 13 months on, and the K14 row at (3, 245)); the full
    grid the point issued 13 months on and the block on all 30. The NaN-residual test runs,
    by default, on six committed rows, a row of each kind (`NAN_ROWS`: the core's four, the
    anchor's one-row frame and twin 6), the full grid on the other 24. In the default run
    the runner's test took 17.1 s (129.5 s in the review), the NaN-residual test's
    `check_similar_ledger` case 11.1 s (178.8 s).
  - *The committed pass's fixture docstring* (`f2df0c5`, decision 7's form): the pass reads
    `sec_model` at the shipped References, which no test sets, so that every test moving a
    Reference reads a model of its own; a `grep` finds no assignment to it.
- *§4 as `ce387d1` refines it.* The floors stand. Each is a tenth of its check's
  tolerance, and none of Cancer's checks scales with a month's own amounts: each tolerance is
  one figure for the row, `roll_fwd_tol` times `max(policy_count(), 1)`, `max(sum_assured(),
  1)`, both, or neither, so a tenth of it is a tenth of each month's. A tenth of each lies at
  least ten times above the largest parting the full grid measures for its residual (the
  build's *Departures* 11: the statement's 5.8e-11 won against ₩5.0e-4, the count's 3.4e-16
  and the 유사암 ledger's 6.0e-15 against 1e-11), so none takes ten times its parting. No
  formula of the model moved in the rework, so the partings stand as the build measured
  them, and the review's 112 rows of its own part by at most 5.3e-15 (the 유사암 ledger);
  the capped splice's rows pass the comparison at the same floors.
- *Corrections to the record* (`records/M11.md`, the plan's *Record — M11*), which this
  rework does not edit:
  - *What exists now*, the model: "31 cells new, 71 of S's rewritten and 54 kept" reads 31
    new, 72 rewritten and 52 kept, 4 identical and 48 with a new docstring alone, of S's
    124 (`m11r/celldiff.py`, the review's `derive/celldiff.py` on this tree: unchanged by
    the rework, whose `Projection` edits are docstrings). `Data.diag_cohorts`' rule 7
    admits shares of 0 on a point counting 0 (finding 1).
  - *What exists now*, the tests: "913 cases, 380 by default" reads 913 cases, 428 passed
    and 485 skipped by default on the build's final tree (the plan's *Decided* 1); on the
    rework's, 951 cases, 453 passed and 498 skipped by default (*The gate*).
  - *Departures and precisions*: 12 stands as the builder wrote it, the held-values test's
    full grid on the core's points and the one-row frames, a departure from §4's "one test
    over every committed point holds it", the orchestrator's to decide (finding 12;
    recommended: accept, the seven Reference values each failing `check_net_cf` on every
    point arithmetically, a NaN times a count of 0 included); 20 reads "S's sweep caches
    every S cell but `policy_id`, `prem_int_rate_used` and `pols_if_at` at every timing, no S
    formula reading the count by a timing; `_sweep_s` evaluates the count at `"BEF_DECR"`,
    `"BEF_LAPSE"` and `"AFT_DECR"` over the frame and `prem_int_rate_used`, so that T2, T3
    and the committed rows compare them" (finding 7); and two more: "22. *A row counting 0
    carries every share 0*, the generator's where S holds no life, which `Data`'s rule 7
    admits (finding 1)"; "23. *The runner's block and the NaN-residual test run on four and
    six rows by default*, every committed row on the full grid (decision 1)".
  - *Measured*: the build's final tree was not measured by default ("still queued"); the
    plan's *Decided* 1 gives 1,252 s, the review 1,526.9 s wall and 1,087.6 s of CPU, 428
    passed and 485 skipped, peak 2,214 MiB, load 0.97 to 5.17. The rework's, every run
    alone with its CPU, below.
- *The rework's faults*, the review's 23 missed, each injected into a copy of its own
  (`m11r/faults/faults.py`, a copy of the review's runner pointed at `m11r/faults/base`,
  the rework's tree before its commits, `git archive ef26631` with the six changed files
  over it; hard links but for the file a fault edits, unlinked and written afresh), never
  into the worktree, each run by the review's `-k` on the default selection with `-x`, so
  that the first failing test is named, under a memory cap of 1.9 GB (`capped.py`, no
  slot); F27 adapted to rule 7's new line, the tolerance's factor 1.5 the same. 22 are
  caught, F08 is equivalent:
  - F12 to F15, `proj_len()`'s stretches moved: the order rows of finding 2, "the mortality
    table before a frame ended", "a frame ended before the cohorts' count", "the repricing
    rate before the incidence loading" and "the diagnosed lapse loading before the
    repricing rate", 25 s, 21 s, 97 s and 67 s;
  - F16 to F19, `Data`'s rules moved: the order rows of finding 3, (2, 3), (4, 5) of
    `MALFORMED` and (3, 4), (4, 5) of `COHORTS_MALFORMED`, 6 s each;
  - F20 and F21, the run-off's and the stay cap's floors bound first: `FLOORS`' "the
    run-off" and "the stay cap", 9 s each;
  - F24, `pols_minor_init` without its `proj_len()`: the cohorts test, 148 s;
  - F25 and F26, the mortality table a year short at either end: the mortality test, 10 s
    and 12 s;
  - F27, the states held to 1.5 times `state_sum_tol`: `COHORTS_MALFORMED`'s first float
    past, 6 s;
  - F28 and F29, `lapse_rate_max` without a branch: the loadings' test, on the table whose
    rate at 납입완료, or whose post-payment rate, is the largest, 75 s and 76 s;
  - F30, the lag range on the point's own wait: the wait test of finding 9, 8 s;
  - F33, the care table's first year's stay alone: the stay cap test, 10 s;
  - F34, `incidence_by_age` over the incidence table's ages: the loadings' test, the rows
    short of age 100 on the grid cut at 80, 70 s;
  - F35, the cash value's `max` bound first: `FLOORS`' "the 표준형 bound alone", 24 s;
  - F22 and F23, the count at `BEF_LAPSE` without the month's diagnoses or without the
    progression of the 특정소액암 lives: the review's `-k` for them, narrowed to the committed
    pass's tests once its first, with the splice beside them, passed the cap, names the
    committed rows' test `continues_their_s`, where it is
    `test_the_committed_rows_continue_their_s_points`, so that it selects the count's two
    tests over the pass alone, which F22 passes (2 passed, 164 s, as in the review); with
    the name as it stands, `-k continue_their_s`, each is caught there, the count at
    `BEF_LAPSE` on row 17, the anchor at 447, parting from S's first, by 6.9e-4 under F22,
    183 s and 211 s, peak 646 MiB (`m11r/faults/run_k.py`);
  - F08, the cash value's `min` bound first: passes, 10 passed, 28 s, equivalent (finding
    6).
- *The gate*, on the shared 4-CPU Linux machine, Python 3.13 with modelx, five other agents
  beside it, `free -g` checked first, each heavy run in its own `heavy.sh` call and alone of
  this agent's heavy runs (`scratchpad/bin/timed_cpu.py`: elapsed, CPU, the children's peak
  RSS and the load at start and end):
  - the module by default, `-m "not cython"`, on `f10f963` with the prose later committed
    as `7a9ec51` (`7c1ba6c` rebased) but the job's comment, before the rebases onto
    `ad568a6`, `aa14748` and `c638b1b`, its Cancer files byte for byte the final tree's (the
    rebases moved other products' files and their entries in the shared files): 453 passed
    and 498 skipped (the build's 428 and 485: the 25 more by default are `LATER_ORDER`'s 9,
    `MALFORMED`'s 4, `COHORTS_MALFORMED`'s 6, `FLOORS`' 2, the wait test, the stay cap test
    and the capped splice's 2; the 13 more skipped the capped splice's other 2, the
    NaN-residual test's 10 full-grid cases and the runner's), in 1,002.1 s wall and 925.8 s
    of CPU, peak 3,268 MiB, load 6.19 at start and 3.70 at end: within KR6's 4.5 GiB, and
    past its five minutes by 626 s of CPU, 0.257 of the machine's hour (the review's run of
    the build's tree, 1,087.6 s of CPU, 0.302). The dearest left: the committed pass,
    140.1 s, which the rule keeps; the guard test, 91.4 s; the every-state test, 57.2 s with
    its new set; T6, 51.5 s; the cold chains, 47.8 s; the history's fixture, 43.4 s; the
    capped splice's fixture, 38.7 s; the edges test, 34.6 s. Every kind of case stands in
    the default run; a further cut would move one to the full grid;
  - the full grid in two parts, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: the splice
    class, `-k TestTheSplice`, on `7a9ec51`, before the rebases onto `aa14748` and
    `c638b1b`: 449 passed (the build's 449) in 3,229.9 s wall and 3,094.7 s of CPU, peak
    4,840 MiB (the build's 4,779), load 4.29 to 4.15, the every-state test 487.0 s with its
    five sets, the guard test 193.8 s; the rest, `-k "not TestTheSplice"`, on `ec094e6`,
    before the rebase onto `c638b1b`: 502 passed (the build's 464; the 38 more are the
    cases the rework adds) in 3,010.2 s wall and 2,552.8 s of CPU, peak 1,761 MiB, load
    4.42 to 3.36, with numpy's 28 `RuntimeWarning`s, infinity less infinity, all from the
    held-values test's infinity cases (14 cases, run alone: the same 28), as the build's and
    the review's runs show; the
    full grid's two parts 6,240.1 s wall, an hour and forty-four minutes, and 5,647.5 s of
    CPU, 1.57 of the machine's hour (the build's 6,867 s wall);
  - `gen_sec_points.py Cancer_KR_SEC --check`: "the generated files are current", on
    `ef26631`, on `ad568a6` and on the final tree (72.3 s, 66.3 s of CPU, peak 1,532 MiB):
    finding 1's generator moves no committed file;
  - `gen_sec_fingerprint.py Cancer_KR_SEC --check`, in a slot, on the final tree:
    "Cancer_KR_SEC reproduces its fingerprint", 130.9 s, 129.8 s of CPU, peak 4,457 MiB: no
    committed number moved;
  - krlib's whole suite, once, the rework changing a shared file, `kr_sec_support.py`
    (`heavy.sh --big`, both big slots, 10 GB available at its start and no conventions run
    beside it): krlib's tests without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`,
    `-m "not cython"`), in one process, on the final tree: 2,412 passed, 20 skipped and 10
    deselected as compiled, in 2,291.4 s wall and 2,163.5 s of CPU, peak 7,038 MiB, load
    2.72 to 3.62; the conventions' `Cancer_KR` cases among them, 66 passed and 2 skipped
    (`test_net_cf_is_income_positive` on both models, as in the review), and the `sec_kr`
    job's wiring test;
  - the compiled conventions, `-m "not cython"`, on the final tree: 60 passed, the nine
    compiled tests deselected, in 27.7 s, peak 483 MiB;
  - `check_sec_harness.py`, on the final tree: exit 0, krlib's copy 149 statements
    compared, 77 and 78 set aside, uklib's 149, 77 and 76, jplib's 149, 77 and 91;
  - `doccheck.py`, on the final tree: 621 pages, 0 warnings or errors, in 281.8 s, 239.2 s
    of CPU, peak 1,802 MiB;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files; `md_lint.py
    lifelib/libraries/krlib`: 0;
  - the names search: no CSV changed; `names_search.py` over the product's ten CSVs, 74
    terms of `sources.md`, no hit; the 74, NFKC-normalised and casefolded, in the lines the
    three commits add: none.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *Finding 1's fix*, (a), taken: a row counting 0 carries every share 0, `Data`'s rule 7
     admitting it. Recommend recording it in §6.5 beside jplib's "as at issue" rule, which
     jplib's harness keeps, and saying in §5's T2 that a row S holds no life at continues S
     too.
  2. *Departures 12*, the held-values test's full grid on the core's points and the
     one-row frames: recommend accepting it in §4's form, as the review does, the seven
     Reference values each failing `check_net_cf` on every point arithmetically.
  3. *The default run* at 925.8 s of CPU after the two kind-keeping cuts: recommend letting
     it stand past KR6's five minutes, every kind of case kept; the next cut would move a
     kind (the guard test's 91.4 s, or the every-state test's sets) to the full grid.
- *Landed* (`3428e1d`, `f2df0c5`, `7c1ba6c`) by fast-forward; the coordinator's checks on the
  tip: `gen_sec_points.py --check` current, `check_sec_harness.py` exit 0 (the generator's
  `_cancer_healthy_share` among the product specs).
- *Decided*, on the rework's three questions, each as it recommended: finding 1's fix is
  recorded in §6.5 beside jplib's "as at issue" rule, which jplib's own Cancer keeps;
  *Departures* 12 stands, as the review recommended; and the default run stands past KR6's
  five minutes, 925.8 s of CPU, every kind of case kept, a recorded departure.

### 6.6 Long-term care (간병보험) — `LTC_KR_SEC` (E: M, C: M)

*Today:* the policy clock, `t = 0` the 계약일, `age(t) = x + t // 12` on 만나이,
`proj_len() = 12 (term_age − issue_age) + 1`, a row count whose last row,
`t = proj_len() − 1`, is the 만기 instant itself: it holds the surviving count, which
`pols_maturity` takes off, and no cash flow (every flow guards on `t >= proj_len() − 1`, every
count on `t >= proj_len()`). Frames run from 241 rows (point 7, M70 to 90) to 841 (point 5,
M30 to 100세만기, the longest cover the product admits: issue age 30 to 70, 90 / 95 / 100세만기
shipped). All nine points are new business, and **S has no in-force mechanism**: no duration
column, no `_init` column, and `pols_if_init()` returns the literal `1.0` (§9 item 14 makes
it a column). The model is three states — healthy, in care, dead — carried as three
compartments, `pols_healthy`, `pols_light` (certified below `benefit_grade`, still paying
and lapsing) and `pols_care` (absorbing: no lapse, no premium, care mortality), with the
rider's first-event counter `pols_dem` nested inside them. The 간병연금 is **not** a ledger on
`pols_care`: `ann_count(t)` and `ann_pay(t)` sum the cohorts certified in month `t` and the
`n_A − 1` months before it, each weighted 1 inside the guarantee and, after it, by its care-state
survival **to the anniversary of its 진단확정일 on or before `t`** (the annual test: a block
of twelve monthly instalments is released to the lives that passed it, alive or not since),
each valued at its own amount `ann_amount_at(s)`, the grade blend at the entry age times the
감액 factor at `s`, both frozen at certification. So a policy in force carries, beside its
compartments, two counts and an amount per cohort in payment, which S rebuilds from issue at
today's References. A scratch E prototype (S's formulas on the valuation clock, one cell a
month, every chain based at `t_entry()` on the state below) reproduced S from the restated
month on 212 rows of S's nine points to 2.3e-14 relative (8.1e-15 of each column's largest),
on 133 more with every module that ships off switched on to 1.3e-12, and on 188 of ten
variants to 6.4e-13 but one row at the rider's bound (below), every check True on every row,
the twins and the rows issued 13 months on bit for bit (*Measurements*). Opened on the count
and the clock alone, point 1 at month 120 pays 81.2% too little lump sum and 98.1% too
little annuity in its first year, and 1.9% and 5.1% too little over its frame from there;
without its cohorts alone it loses 88.7% of the first year's annuity, and without its light
share alone 81.2% of the first year's lump sum, the progression being the main route in.

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`) and `duration_mth`.
Each is S's state entering month `d`, at the start of month 0, before that month's
certifications, deaths, lapses, voids and maturity, and each is a share of `policy_count`:

- (a) **`pols_healthy_init`, `pols_light_init` and `pols_care_init`**, S's three
  compartments over `pols_if(d)`, summing to 1 within `state_sum_tol` (S's own three sum to
  1 within 2.2e-16 at every `d` measured). Each is a column: the care share rebuilt as
  `1 − healthy − light` cancels, 8.1e-10 of itself on point 2 at `d = 4` (care 1.19e-7),
  at T2's 1e-9. `pols_light_init` is 0 on a `g6` point, where S's light prevalence, its
  slope and so its entry rate are exactly 0.0; `pols_care_init` is 0 at `d ≤ W`
  (`wait_mths`), no certification paying before the 보장개시일.
- (a) **`pols_dem_init`**, the rider's ledger `pols_dem(d)` over `pols_if(d)`: 0 without the
  rider and at `d ≤ dementia_wait_mths` (15: the first diagnoses are month 15's, in the
  ledger from 16). §9 item 12 has nothing to keep with the rider off: S tracks no ledger
  then (`pols_dem` returns 0 before its recursion), and the rider is a column, a contract
  term no Reference turns on at the valuation date.
- (c) **The annuity cohorts in payment, the crux**: a sparse companion,
  `ann_cohorts_sec.csv`, keyed `(point_id, z)`, `z` the months since the cohort's
  진단확정일 at the valuation instant, one row for each `z` from 1 to
  `min(n_A − 1, d − W)`, 0 or not: a cohort certified before the 보장개시일 is a void, and
  one past `n_A − 1` took its last instalment before month 0. Its length is the point's
  (`annuity_max_mths` and `wait_mths`): 119 rows at the shipped 120-month cap, 59 on point
  7's 60, from `d = W + n_A − 1` (122 as shipped). Three columns, each of the cohort
  certified in month `s = d − z`, over `pols_if(d)` as this note first had them; M13 holds
  them as counts beside `policy_count`, as §9 item 13 asks, each column below times
  `pols_if(d)` (§6.6, *Record — M13*, *Decided*):
  - `ann_live_init`, S's `pols_entry_care(s) × care_surv(s, d)`: the cohort alive in care at
    the valuation instant. Every test from month 0 on is made on it, at today's care
    mortality: the instalments of the block opening at the cohort's anniversary `a`
    (`a ≥ z`, a multiple of 12 at or past the guarantee) are `ann_live_init(z) ×
    care_surv(0, a − z)`, and `ann_tests(t)` reads it at each anniversary the same way.
  - `ann_paid_init`, S's `pols_entry_care(s) × weight(z)`: the count the block under way is
    paid on, the entrants inside the guarantee (`weight = 1`) and, after it, those who
    passed the last test, `care_surv(s, s + 12 ⌊z / 12⌋)`. It is read from month 0 to the
    next anniversary (or the guarantee's end) and is history no splice of the live count
    can give: deaths since the last test do not stop the block. Blank where it is read
    nowhere, at `z` a multiple of 12 at or past the guarantee, whose test is month 0's event
    made at today's References (uklib's instant rule; DIA's frozen-weight shape). S's value
    there equals `ann_live_init` bit for bit (4,614 of 4,614 cases measured).
  - `ann_amount_init`, history (b), K14: the cohort's monthly amount, `ann_amount_at(s)`, the
    grade blend of `annuity_high` and `annuity_low` at `max(age(s), 65)` times
    `red_factor(s)`, both frozen at certification [S1]. S recomputes it from today's
    `grade_share_table.csv`, `red_fraction` and `disease_share`, and `age(s)` and
    `red_factor(s)` sit on the policy clock, so a model could rebuild it silently: its K14
    test carries the amounts of S read under `disease_share` 0.5, or of the shipped grade
    table where today's has the 1등급 shares 25% higher, and the month-0 annuity departs
    from S's rebuild by +1.33% on point 1 at 60 and +5.45% on point 3 at 30, or by −5.50%
    and −5.35%. One column holds both freezes, the product S's `ann_pay` reads, since no
    formula reads the blend or the 감액 factor alone (decision 9).

  Live ≤ paid in every cohort S reaches; the live shares sum to `pols_care_init` within
  9.4e-16 of it while every cohort since cover attached is in the window, and below it by
  0.18% to 35% after (care is absorbing and the window is not). `Data` holds `z` whole and
  exactly the window, each share from 0 to 1, paid at least live, the blank where the rule
  puts it, the amount finite from 0 to `max(annuity_high, annuity_low)`, no cohort on a point
  without the annuity or not yet in force, and the live sum at most `pols_care_init` within
  `state_sum_tol`, equal to it where `d − W ≤ n_A − 1`.
  Two columns suffice only where **the guarantee is a whole number of years**: at
  `annuity_guar_mths = 18` (variant point 19) a cohort 13 to 17 months past its
  진단확정일 is paid from month 18 on its survival to month 12, which neither column holds,
  and the prototype's annuity parts from S by up to 1.0e-3 relative from `d = 16` on. The
  product's guarantee is 12 [S1] and the market's other is 36 [S5], so SEC refuses one that
  is not a multiple of 12 (or past `n_A`) rather than carry a third column; at 0 it is S's 12
  bit for bit (variant point 16, matched to 7.8e-15).
- (b) **The basis fixed at issue** (K17, §9 item 11), which S holds model-wide:
  `prem_int_rate`, the 예정이율 at which the 계약자적립액 accumulates (a 2023-vintage 2.0%
  [S1] that "moves with the market"), and through it `net_prem_ratio()`; and `surr_chg_ratio`
  and `surr_chg_years`, the 표준형's 해약공제액. The 계약자적립액 is paid on every
  non-covered death, ₩326,784 of point 1's undiscounted outgo against ₩973,533 of premium,
  and is the 해약환급금's base. Point 1 accumulating at 2.5% (3.5%) where the Reference says
  2.0% holds a 계약자적립액 3.9% (11.5%) lower at month 60 and 2.7% (8.0%) lower at 120,
  the same at 납입완료 (the run-off's anchor), and pays 0.10% (0.29%) less on non-covered
  death over its frame. Each becomes a column equal to S's Reference on every generated row,
  with a K14 test projecting a point whose basis departs. `av_table.csv`, the run-off
  progression, stays the one file both models read, as WholeLife's mortality table did.
- (d) **Derivable**: the waiting and void window, the void's refund (`cum_prem_pp` from the
  level premium and the duration), the 감액 window for certifications from month 0 on, the
  계약자적립액 and 해약환급금 (the policy clock and the basis), the lapse year, the attained
  age and the 65 gate, each cohort's anniversaries and the guarantee's end (from `z`). The
  incidence needs no column: S's prevalence-to-incidence identity at the attained age, from
  the logistic's analytic slope and the piecewise-linear share's exact one, with no
  look-back. No share of the **issued** cohort is read (no selective lapse), so no
  `cohort_frac_init`; acquisition and the initial commission are charged on
  `pols_new_biz(t)`, with no clawback.

S rebuilds every column above from issue at today's References, so each takes a K14 test
(§4, *Decided at the review of M5*), the amount above all.

*E — rebase* (R1a): 52 sites in 37 cells, besides `range(proj_len())` in the six checks and
two reports:
- *Frame* (2 sites): `proj_len()`'s `12 (term_age − issue_age) + 1` becomes `end_mth() −
  duration_mth_init()`, S's frame from issue less the months behind; `av_pp`'s run-off
  denominator `proj_len() − 1 − n` reads `end_mth()`. The guards on `t >= proj_len() − 1`
  (flows) and `t >= proj_len()` (counts), and `pols_maturity`'s `t == proj_len() − 1`, stand
  on the rebased frame.
- *Clock* (17 sites): `t // 12` in `age` and `policy_year`; `dem_inc_rate_mth`'s
  `t < dementia_wait_mths`; `pols_entry_care`'s `t < wait_mths()` and `pols_void`'s
  `t >= wait_mths()`; `red_factor`'s `t >= red_mths()`; `cum_prem_pp`'s `min(t, n_P)`;
  `prem_accum_factor(t)`, which `av_pp` calls with the policy month and which becomes keyed
  by it; `av_pp`'s `t <= n`; `surr_chg_pp`'s `t >= n_chg` and `t / n_chg`; `cv_pp`'s two
  `t < n`; `premiums`' `t >= prem_period_mths()`; renewal commission's `t >= 12`;
  `check_av_continuity_resid`'s `t != n`; `check_cv_form_resid`'s `t < prem_period_mths()`.
- *Bases* (4): `pols_healthy` (`t <= 0`, `pols_if_init()`), `pols_light`, `pols_care` and
  `pols_dem` (`t <= 0`), each to `t_entry()` on the opening state.
- *Before issue* (18 sites): the `t < 0` half of the guards in `pols_if`, the three entry
  cells, `pols_entry_care`, `pols_void`, `pols_death_act`, `pols_death_care`,
  `pols_lapse`, `pols_entry_dem`, `premiums`, `expenses`, `claim_expenses`, `commissions`,
  `ann_count`, `ann_pay` and `check_ann_ledger_resid`, and `ann_tests`' `t <= 0`: each
  becomes `t < t_entry()` (`is_active`).
- *Look-backs across `t_entry()`* (6): `ann_count`'s and `ann_pay`'s `min(t, n_A − 1)` and
  their cohort `s = t − u`, `ann_tests`' `s < 0: continue` and `check_ann_ledger_resid`'s
  `max(0, t − n_A + 1)`, each reading the companion below `t_entry()`.
- *Counts* (2): `pols_if_at(t, "AFT_DECR")` and `check_pols_roll_fwd_resid` read `pols_if(t + 1)`,
  which would hold month `t + 1`'s new business: both read `BEF_NB` there.
- *Issue charges* (2): acquisition (`expenses`) and the initial commission (`commissions`) at
  `t == 0`, on `pols_new_biz(t)`.
- *Inflation* (1): `(1 + i)^(t // 12)`, S's expression, now on the valuation clock (D7).

Besides these, `result_pols` publishes five rates and two per-policy values on every row
(`mort_rate`, `lapse_rate`, `inc_rate_direct`, `inc_rate_light`, `prog_rate`, `av_pp`,
`cv_pp`), and `surr_chg_pp` extrapolates its run-off before issue (₩84,066.67 a month on
point 1 issued 13 months on, in the prototype's first cut): each is guarded by
`in_frame(t)` on a future row. Before issue `mort_rate_at_age` raises below age 30 (the
table's first), and above it every rate reads a younger age silently.

*E — inputs, counts and caps.* Only expense inflation moves to the valuation clock, as
`(1 + i)^(t // 12)`, which the splice zeroes. There is no interest, discount, FX, index or
improvement path: the 예정이율 is a basis fixed at issue (above). The policy clock carries
mortality, the three morbidity bases and the 65 gate by attained age, lapse by policy year
and paying period, the two waiting windows and the 감액 window by policy month, the account's
accumulation and run-off, the surrender charge's run-off and the cliff at 납입완료.

Counts keep S's `BEF_DECR` (`= pols_if`), `BEF_LAPSE` (after certification and mortality)
and `AFT_DECR`, and add `BEF_NB`, exact since new business enters `pols_healthy` on an
empty book; `pols_if = healthy + light + care` is D5's row weight. The prototype carries
each compartment as a count-free share (`pols_<x>_frac`, the count `policy_count()` times
it), as `LTC_JP_SEC` does, one cell a month, `pols_<x>_mid` inline; at a count of 1 these
are S's floats to the bit (every twin compared exactly). S charges `expense_acq_mths × P`
and `comm_init_pp()` once a point at `t == 0`, per policy only because its count is 1: both
go on `pols_new_biz(t)`, not inflated.

Caps written bound first in S, each binding on no shipped point at the shipped References
but where noted:
- `mort_rate_light` (line 502), `mort_rate_care` (528) and `mort_rate_dem_mth` (543),
  `min(1.0, m q)`: the care cap binds in frame only at `care_mort_mult ≥ 5.85` (M99), the
  notes' range being 1 to 4;
- the four force caps `min(0.999999, …)` in `mort_force_at` (728), `mort_force_light_at`
  (733), `mort_force_care_at` (739) and `dem_inc_rate_at` (998);
- `prog_rate_at`'s `min(prog_rate_cap, raw)` (789), whose bound is a Reference. **It binds
  on two shipped points**, where `technical-notes.md`, `model.md`'s standardization table
  and a comment of the S test module say it binds on none: point 4 (F55, `g5`) in all 480
  months of cover, its raw rate peaking at 6.30 a year, and point 9 (M45, `g4`) from month
  492 to 539, at 1.32. On those gates the light prevalence below the threshold is small and
  the identity's progression outruns it;
- `pols_dem`'s `min(pols_if(t), carried)` (1293), the rider's ledger. It binds on no
  shipped point (the ledger peaks at 0.557 of `pols_if` on point 5, at its maturity row, and
  0.261 on point 8), and on a heavy lapse table (a level 50%, the rider on): point 1 from
  month 157 to 600, point 5 from 607 to 840, point 8 from 150 to 480 (S's fourth defect,
  below).

M0 puts all nine bound second, `min(q, 1.0)`, every cached value of the nine points bit for
bit (*Measurements*). A NaN in the capped value then stays NaN; a NaN `prog_rate_cap` is
then lost (with the bound first it fails three checks), so SEC refuses a non-finite one, as
Term's `decline_max`; the ledger's bound `pols_if(t)` is NaN only on inputs SEC refuses.
Three floors keep S's order, `max(0.0, …)` in `inflow_care_at` (767), `inc_rate_light_at`
(821) and `dem_inc_rate_at` (1002), which bind on no age 65 to 100 of either sex and any
gate (the smallest pre-floor values 7.1e-5, 3.8e-4 and 3.4e-3 a year; on `g6` the light
inflow is exactly 0.0 either side of the floor); SEC keeps S's operands where each is a
number and the NaN where not (`LTC_JP_SEC`'s form). Uncapped, and refused outside
0 to 1 in `Data`: the mortality table's `q` and the lapse rates (past 1 the monthly rate is
complex and S raises a `TypeError` comparing it), and the monthly entry rates, `i_D / 12`,
`i_L / 12` and the dementia rate, which peak at 0.033 together (M `g6` at 100) and 0.195 a
year; the progression is capped. The value-first age clamps (`min(x, 120)`,
`max(float(x), float(sub65_age))`) and `cv_pp`'s `max(a − chg, 0.0)` stand. The table's
terminal rate of 1, at 120, lies past every frame (the 만기 is at most 100), so no frame
ends on it, unlike `LTC_JP_S`'s.

Flags: `annuity_on` and `dementia_rider` are read with `bool(...)`. A blank turns either on,
every check passing: a blank `annuity_on` on point 4 takes its total `net_cf` from −394,220
to −3,984,272, a blank `dementia_rider` on point 1 from −448,855 to −1,813,556. One `0` in
the rider's column makes the column text, and `bool("False")` turns the rider on for every
point. `Data` refuses both (§9 item 5).

*Splice months:* 1; `W − 1` to `W + 1` (the 보장개시일, the first void and the first paying
certification: 2 to 4, and 5 to 7 on point 9); 11 to 13 (the first anniversary: age, lapse
year, renewal commission; the 감액 ends at 12); `W + 11` to `W + 13` (14 to 16: the first
cohort's first test, the guarantee ending); 14 to 17 on the rider's points (its wait ends at
15, the ledger first non-zero at 16); 23 to 25 on point 9 (its two-year 감액); `W + n_A − 2`
to `W + n_A` (121 to 123: the first cohort's last instalment, the window full; 61 to 63 on
point 7, 124 to 126 on point 9); `n_P − 1` to `n_P + 1` (the premium's end, the account's
branch, the cliff, the ultimate lapse); 83 to 85 on point 7 (its 해약공제 run off); the month
of age 65 and either side (the sub-65 carry-down ends); 130 (mid-year, every residue of `z`
in payment); `T − 13` and `T − 12` (the last anniversary); `T − 2` (the last month of
cover); and `T − 1`, the 만기 instant, a frame of one row whose count matures (a decision,
below). No Reference of S's ships at 0 or off: the modules that ship off are columns, the
rider on seven points and the annuity on point 4, so T2's second pass is a change of S's
table. Variants, each a change of S's columns or a table: every module on (the rider on all
nine points, the annuity on point 4); guarantees of 0, 24 and 36 months; no waiting and no
감액; a 24-month cap (the window full at 26); F30 to 100 with a light state and every
module; 85세만기 15년납; the rider's point on the level lapse vector; a heavy level lapse of
50% with the rider on (its `min` binding, which no derived row can set); `care_mort_mult` 6
on point 5 (the care cap binding at M99, a Reference). A row restated where the rider's
`min` binds at the valuation date opens with S's ledger share at exactly 1.0 and the three
compartments' shares summing to an ulp either side of it, so its month-0 diagnoses are an
ulp of the count off S's 0: on the heavy variant, point 1 at 599, −3.8e-18 of a dementia
claim, 1.25e-8 of that month's claims total of 3.1e-10, the one value of the splice past
T2's 1e-9, and point 8 at 150 and 300, entries of −5.2e-24 and +1.1e-23 (both signs occur).
That is `LTC_JP_SEC`'s `AT_THE_BOUND`, which T2 holds at a few ulps of the count there and C4
bit for bit (decision 5). Two points SEC refuses, a guarantee of 18 months and a cap of 30,
go to T5 (above).

*C:*
- *Arrays.* `mort_table` to `[sex, age]` padded from 0 to 120, the table's last age, to
  which `min(x, 120)` clamps an older one. `prevalence_table` to `[sex, 3]` (ceiling, slope, midpoint),
  `dementia_table` to five scalars, `lapse_table` to four, `incidence_table` to a `[sex]`
  gradient and the three anchors per sex. `grade_share_table` to `[grade, 6]` over the six
  band ages (60, 67, 72, 77, 82, 88.5), the interpolation done at the age a cell reads, as S
  does. `av_table` to the four anchors. The companion to `[idx, z]`, `z` 1 to 119, three
  arrays, padded at 0 and past each point's count. The model point table to vectors.
- *Decodes.* `sex` (M 0, F 1), `benefit_grade` (`g1`..`g6` to 1..6, `g1` being the
  annuity blend's literal), `cv_form` (three codes), `lapse_form` (two), the two flags to
  int64 with a blank or text refused, `prem_mode` refused unless monthly (S never reads it),
  `policy_id` a label (`object`).
- *Codes.* Timings `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3. Kinds `LUMP` 0,
  `ANNUITY` 1, `DEMENTIA` 2, `DEATH` 3, `LAPSE` 4, `VOID` 5, `MATURITY` 6, in `result_cf`'s
  order, and `ALL` 7, S's `claims(t)` with `kind=None` (a keyword default), through T1's
  `twin_arg_map`.
- *Sums.* S's total is an explicit left-to-right `+` of seven kinds, not a `sum`. Up to five
  are non-zero together, three or more in 4,175 of the nine frames' 4,449 months, and
  Python's compensated `sum` and `math.fsum` part from S's total in 1,128 of them. SEC keeps
  S's order with no Neumaier loop, as `LTC_JP_SEC` kept its three (R12 follows S's form). The four
  cohort loops (`ann_count`, `ann_pay`, `ann_tests`, `check_ann_ledger_resid`) are explicit
  accumulations in S's order, the companion's cohorts last (the oldest, as S's `u` runs).
  `net_cf` is explicit. S calls no `sum()`.
- *Python in projection cells.* pandas per call in nine cells (`mort_rate_at_age`,
  `lapse_param`, `prev_param`, `dem_param`, `share_ge_at`, `share_slope_at`, `sub65_gradient`,
  `disclosed_inc_at`, `av_ratio_at`); `sorted`/`zip`/`next` generators in five, and a nested
  `def` in `disclosed_inc_at`; `math.exp` in `prev_rate_at`, `dem_prev_at`, `sub65_factor_at`
  and `disclosed_inc_at`, `math.log` in the three `mort_force_*_at`, `dem_inc_rate_at`,
  `sub65_gradient` and `disclosed_inc_at`; a keyword default (`claims`); six text
  accessors and two `bool`s; nine `raise ValueError`s with fixed messages. No `round`, no
  `sum`. **24 cells take a float parameter** (R14): the 23 cells of the age-keyed basis,
  `mort_rate_at_age` and the 22 `_at(x)` cells, `share_ge_at(grade, x)` and
  `sub65_factor_at` among them, and `av_ratio_at(fraction)`. Every age they read is whole
  (`age(t)`, or `xe = max(float(x), float(sub65_age))`), so each re-keys to an int age bit
  for bit (an int's float is exact), its cache 0 to 100; `av_ratio_at`'s argument is a true fraction
  and re-keys to the policy month, `av_ratio_m(m)`, with `net_prem_ratio` and
  `check_av_continuity_resid` reading the first anchor from `Data`. The prevalence and
  dementia logistics stay formulas of the age in their cells, `math.exp` admitted there by
  `"python_calls"` (*Decided at the review of M14*), as do the forces' `math.log`.
  `share_ge_at(grade, x)`, `share_slope_at(grade, x)`, `prev_param(name)`,
  `lapse_param(name)` and `dem_param(name)` take a text parameter and stay S's as `"engine"`
  cells, the projection reading per-grade int-keyed cells (`share_ge_g1(x)`,
  `share_ge_gb(x)`, `share_slope_gb(x)`) and `Data`'s scalars.
- *`care_surv(s, t)`*, 59% of a sweep's cache (58,908 of point 1's 99,516 entries), re-keys
  to `(t, k = t − s)`, `k` 0 to 108 (R15, as `LTC_JP_SEC`'s): every read is at
  `12 ⌊u/12⌋ ≤ 108` months past entry, and the companion's cohorts read
  `care_surv(t_entry(), t_entry() + a − z)` at `a − z ≤ 107`. S's product order kept.
- *Caches from the contract.* `t` 0 to 962: the longest frame from issue, 841 rows (issue
  age 30 to 100세만기), issued `future_horizon_mth` (120) on, 961 rows, the roll-forward's
  and the void refund's `t + 1`, and S's `pols_if(n + 1)`: 841 + 120 + 2. `(t, timing)` and
  `(t, kind)` one inner width, 8; `(t, k)` 109 in an outer size of its own; `z` 1 to 119;
  ages 0 to 120 for the table, 0 to 100 for the re-keyed basis; `s` of `ann_amount_at(s)`
  on `t`'s size.
- *Bounds S does not enforce,* refused in `proj_len()` through lower-case References: an
  issue age outside 30 to 70 (`issue_age_min`, `issue_age_max`; S raises a bare `KeyError`
  below 30, projects above 70, and at `issue_age = term_age` projects one row whose checks
  pass vacuously); a `term_age` above 100 (`term_age_max`; S projects 110 silently) or not
  above the issue age; a paying period of 0 (S divides by zero in `net_prem_ratio`) or past
  the cover (S charges premium to the 만기 and its continuity check never fires); an
  `annuity_max_mths` not a multiple of 12 or outside 12 to 120 (`instalments_max`; at 0 S's
  loop is empty, a second switch beside `annuity_on`, and at 30 `ann_tests` charges no test
  for the instalments past 24); an `annuity_guar_mths` not a multiple of 12 or past `n_A`
  (above); `wait_mths` and `red_mths` below 0 (S accepts −3 silently); `uw_loading` below 1
  (a negative one fails `check_cv_form`); `sub65_age` not whole (S's `KeyError` at
  `('M', 65.5)`); `dementia_wait_mths` not whole or below 0; `prem_int_rate` 0 or below (S
  divides by `j`); and every Reference not finite (the bound-first caps above; a `roll_fwd_tol`
  of +inf passes every check).
- *Never reached* by a report or check: `pols_if_at` (every timing), `disclosed_inc_at`,
  `disclosed_inc_ratio_at`, `policy_id` and `prem_mode`; `sample_sec.py` calls them.
- *The stack.* The prototype's chains run one cell a month: a cold `net_cf` in the last
  month of cover runs 854 deep at the longest cover (F30 to 100세만기, every module on), 839
  months of chain and 15 beyond, each compartment's share 849 or 850, `ann_pay` 852, and the
  same issued 120 months on, each chain stopping at `t_entry()`; S's runs 1,692 there, two
  cells a month. At the precedent's 240 bytes or so a level that would be about 200 KiB
  compiled, as `LTC_JP_SEC`'s 957 levels needed 200 to 208 KiB (*Record — M14*): five times
  inside 1 MiB and inside the 320 KiB of jplib's rule (*Decided at the review of M12*), so
  no chain need be blocked by policy year and the C step may land before a dispatched
  `cython_kr` run, once it has measured its own.

*S's own defects met:*
1. **A cap the documents say never binds binds on two shipped points.** `prog_rate_cap` = 1.0
   is "a guard rather than an assumption ... it does not bind on any shipped model point"
   (`technical-notes.md`, step 4 of the conversion; `model.md`'s table; the S test's
   comment "a guard that binds on no shipped point"). It binds at every row of point 4's
   frame, 0 to 480, and at point 9's from 492 to 540, the maturity rows among them: there the model's progression is the cap, not the
   identity's, and care entry falls short of the stationary inflow the conversion derives.
   No number moves between S and SEC; the documents are wrong, and T2 meets both sides of
   the cap on shipped points.
2. **Bound-first caps lose a NaN with every check passing.** A NaN `care_mort_mult` reads as
   certain death in care (the force capped at 0.999999): point 1's total `net_cf` −6,011,308
   against −448,855, every check True; a NaN `light_mort_mult` −43,474; a NaN
   `dem_mort_mult` on point 5 −159,639,173 against −3,275,271. A `prog_rate_cap` of +inf
   removes the cap silently (point 4: −2,029,386 against −394,220); a NaN one fails three
   checks in S and, after M0, would pass. `roll_fwd_tol` at +inf makes every check vacuous.
3. **`Data` validates nothing,** and blank flags read True (above). `prem_mode` is read by no
   formula, so its own refusal never runs: a quarterly point projects as monthly, every
   number unchanged. An issue age below the table raises a bare `KeyError`; a zero paying
   period, a zero first-year lapse rate, a zero disclosed incidence rate (in
   `sub65_gradient`), a zero share at the gate (in `ann_amount_at`'s blend, through
   `ann_pay(0)`) and a 예정이율 of 0 (in `prem_accum_factor`'s `/ j`) each raise a bare
   `ZeroDivisionError`; a lapse or mortality rate past 1 a `TypeError` on a complex
   count; `benefit_grade` `g7` a `ValueError` naming no point; a prevalence ceiling of 1.2 or
   a dementia ceiling of 1.1 project with every check True.
4. **The rider's ledger is carried on the dementia mortality alone.** `pols_dem` takes no
   lapse and no care mortality off the paid lives, only `dem_mort_mult × q`, and is held at
   or below `pols_if` by its `min`. At the shipped lapse rates the `min` never binds; on a
   level 50% lapse it binds from month 157 on point 1, after which the ledger says every
   policy in force has been paid and no further diagnosis is paid. Kept in both models
   (§9 item 8), recorded in `model-sec.md`; the twins and the heavy variant hold it.
5. **Two checks cannot fail on a state.** `check_av_continuity` compares `net_prem_ratio() ×
   P × F(n)` with `av_ratio_at(0) × P × n`, an identity for any input, since
   `net_prem_ratio()` is that quotient (it guards the derivation, as its docstring says), and
   it fires only at `t = n_P`, never where the paying period runs past the 만기 (point 7 at
   30년납: every check True).
   `check_ann_ledger`'s "independent rebuild" reads the same `pols_entry_care` and
   `care_surv` with the same weights, summed in the other order: it catches an edit to
   `ann_count`'s loop, not a wrong cohort or survival.
6. **`annuity_max_mths` and `annuity_guar_mths` are open.** A cap that is not whole years
   pays its last part-year on a test `ann_tests` never counts: at 30 months (variant point
   20) the test at 24 releases instalments in 576 cohort-months whose 0.0174 expected tests
   `ann_tests` leaves out of its 0.0217, and the claim expense with them. A cap of 0 or below
   empties the loops, a second switch beside `annuity_on`. A guarantee of 0 is S's 12 bit
   for bit, and one of 18 pays months 18 to 23 on the test at 12 inside the guarantee. SEC
   refuses all but whole years within the cap (above).
7. **`BEF_LAPSE` on the 만기 row** applies a month's mortality that `pols_death` (0 there)
   does not take: on point 1, 0.20829 against `pols_if(600)` 0.21016. Nothing reads it.

Defect 4 moves numbers the twins pin and is kept in both models; defects 1 and 5 move
none; the rest are states S should never reach, refused in SEC alone (§9 items 7 and 8).

*Names:* one. A case-insensitive search of every column of the eight CSVs, NFKC-folded,
whole-word for Latin terms, for 97 terms (the five carriers [S1]–[S5] in Korean,
English and romanized, their sales channels and the bank mirror, every product and plan
name, document and product code and URL host label `sources.md` cites, and the media
publishers of [R15]–[R18]) finds twelve hits in one place: `incidence_table.csv`'s six
`provenance` cells read "[S1] yejeong-wiheomnyul of the **1jong (ilban-gaip)** form", which
names [S1]'s main-contract option, 주계약 1종(일반가입). M0 rewords it by design ("of the
fully underwritten form"), no number moving. (Two false hits fell to the whole-word rule:
`ABL` inside "table" in 182 rows of `mort_table.csv`, and `2309` inside a rate.)

*S tests:* `test_long_term_care_kr.py` pins no CSV set and writes nothing beside the model;
`variant_model` and `variant_table` copy the folder and every CSV (SEC's would travel,
unread) into `tmp_path`. The conventions break once SEC files sit beside S:
`test_every_csv_beside_the_model_is_actually_read` (`model_point_table_sec.csv` and
`ann_cohorts_sec.csv` are no S Reference), and the two provenance tests, whose exemption is
`model_point_table.csv` alone; under KR5 the SEC table and the companion, whose first
column is `point_id`, are exempt, and the companion needs nothing else. Registered, the SEC
model would also fail the `_S`-suffix test, the `point_id` parameter at EC, and
krlib's own `test_pols_if_is_the_start_of_period_count`, which holds `result_cf()`'s first
`pols_if` to `pols_if_init()`, 0 on an SEC point issued at `t = 0` (D5): KR5's port reads
`BEF_DECR` there.

*Decided,* each as the analysis recommended:
1. A point valued at `d = end_mth − 1` is a one-row frame, its survivors maturing with no
   flow; `d ≥ end_mth` is refused.
2. `annuity_guar_mths` not a multiple of 12 or past `n_A`, and `annuity_max_mths` not a
   multiple of 12 or outside 12 to 120, are refused, rather than a third companion column.
3. `ann_paid_init` is blank at a test month, `Data` holding it present exactly where it is
   read.
4. The basis fixed at issue is the point's (§9 item 11): `prem_int_rate`, `surr_chg_ratio`
   and `surr_chg_years` are columns, each with a K14 test; `av_table.csv` stays one file.
5. The rider's bound at the valuation date takes jplib's `AT_THE_BOUND`.
6. S's rider ledger on the dementia mortality alone is kept in both models and recorded (§9
   item 8).
7. The bounds are ranges, not menus.
8. (The sizes, E: M and C: M, and a default core cut to J6's five minutes.)
9. The frozen amount and the frozen 감액 are one column, `ann_amount_init`.

M0 item 0 rewords `incidence_table.csv`'s "1jong (ilban-gaip)" by design, and corrects the
technical notes', `model.md`'s and the S test's statement that `prog_rate_cap` binds on no
shipped point: it binds on points 4 and 9.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx
0.33.0, pandas 3.0.5, numpy 2.5.3; each run alone of this analysis's processes, beside up
to five other analyses (the 1-minute load given with each). Peaks are `getrusage`'s of the
child, by the scratchpad's `timed.py`.

- *S's run.* The read takes 0.234 s; the nine points through both reports and all six checks
  16.0 s at a load of 1.3 to 2.0 (the whole script 26.4 s, its peak 1,603 MiB): 4,449 rows,
  every check True, 671,849 cache entries (99,516; 99,516; 57,176; 32,014; 142,579; 46,565;
  26,633; 78,919; 88,931). `care_surv` holds 58,908 of point 1's (59%). Frames 601, 601, 361,
  481, 841, 301, 241, 481 and 541 rows; every point new business (`pols_if(0) =
  pols_if_init() = pols_healthy(0) = 1`, the other states 0). `test_long_term_care_kr.py`:
  106 passed in 57.9 s, peak 1,696 MiB, load 4.4, run with no bytecode or pytest cache
  written.
- *Cold depths of S*, `net_cf` and each chain head on a model just read, by modelx's stack
  trace. The last row is the 만기 instant, whose flows return before any chain: `net_cf(T − 1)`
  is 6 deep on every point. The last month of cover, `net_cf(T − 2)`, runs `2T + 10`: 1,212
  (points 1, 2), 732 (3), 972 (4, 8), 612 (6), 492 (7), 1,092 (9), and 1,692 on F30 to
  100세만기 with every module on (variant 14); one less, 1,691, on point 5, whose `g6` gate
  has no light state. `pols_if(T − 1)` runs `2T + 9` and, on the annuity points,
  `ann_pay(T − 2)` `2T + 8` (`ann_tests(T − 2)` 1,186 and `check_ann_ledger_resid(T − 2)` 972
  on point 1), each one less on point 5, and `pols_dem(T − 1)` `T + 11` on the rider's
  points (852, 492), its own chain one cell a month.
  Each compartment's chain is two cells a month, `pols_<x>(t)` through `pols_<x>_mid(t − 1)`.
  The script took 3.8 s on point 1 and 19.9 s on the other eight, its peak 155 MiB.
- *Cold depths of the prototype*, the same way: 854 for `net_cf(839)` at the longest cover,
  F30 to 100세만기 with every module on, and 854 issued 120 months on (961 rows); `pols_if`
  851, the four shares 849 to 850, `ann_pay` 852, `ann_tests` 840, `check_ann_ledger_resid`
  733; 853 on M30 `g6`. 42.0 s, peak 157 MiB, load 5.4 to 6.1.
- *The prototype's cost*, both reports and six checks on a model just read: point 1's twin
  5.31 s against S's 3.55 s, 108,537 cache entries against 99,516; point 5's 9.52 s against
  7.47 s, 155,200 against 142,579. 34.5 s, peak 795 MiB, load 5.4 to 5.8.
- *T1 at the shipped References* (inflation 2% in both): every cell S caches on its nine
  points after its sweep, against the prototype's twin at the same arguments, 671,822 values:
  all equal in their bits but `model_point()`'s nine Series, which gain the SEC columns
  (`pols_if_init` and the reports set aside). 44.7 s, peak 809 MiB.
- *The splice* (inflation 0 in both; 52 cells a month compared: `result_cf`'s 17 columns,
  `result_pols`' 13 others, 16 state cells, 6 residuals; relative difference over entries
  above 1e-12 of the column's largest, and the difference over that largest):

  | Pass | Rows (derived) | Derived row-months | Worst relative | Of column max | Residuals (abs) | Time, peak, load |
  |---|---|---|---|---|---|---|
  | S's nine points, the months above | 230 (212) | 73,483 | 2.3e-14 | 8.1e-15 | 2.2e-11 | 1,257 s, 2,316 MiB, 7 to 9 |
  | every module that ships off on | 151 (133) | 49,887 | 1.3e-12 | 9.0e-15 | 2.2e-11 | 691 s |
  | variants 11 to 18 | 143 (127) | 58,810 | 7.8e-15 | 7.8e-15 | 1.5e-11 | 854 s |
  | heavy lapse, the rider's `min` | 44 (40) | 15,861 | 6.4e-13, but 1.25e-8 on the row at the bound | ulps where S is 0 | 1.8e-12 | 213 s |
  | `care_mort_mult` 6, point 5 | 23 (21) | 9,801 | 5.9e-14 | 6.9e-15 | 7.3e-12 | 159 s |
  | a 30-month cap (point 20) | 16 (15) | — | 7.7e-15 | — | — | with the next |
  | a guarantee of 18 (point 19) | 28 (27) | — | 1.0e-3 from `d = 16` | 1.3e-4 | 1.8e-12 | 246 s, 2,322 MiB |

  Every check True on every row; every twin and every row issued 13 months on bit for bit.
  The second pass's three runs together 1,068 s, peak 2,333 MiB, load 5.3 to 6.0. The first
  cut of the prototype read its SEC table with pandas' default parser, which reads the
  shortest `repr` `0.00011213249168269822` as `0.0001121324916826`, 8.8e-13 off, so the
  prototype read `float_precision="round_trip"`; the harness's writer avoids it by writing
  the 17-digit text pandas reads exactly (jplib's `_float_texts`, *Record — M13*).
- *Each state dropped*, totals from `d` against S (first year in brackets):

  | Dropped | Point 1 at 120 | Point 3 at 60 | Point 9 at 300 | Point 8 at 120 (rider) |
  |---|---|---|---|---|
  | all, count and clock only | lump −1.9% (−81.2%), annuity −5.1% (−98.1%), net −4.0% | lump −3.9% (−63.9%), annuity −9.0% (−94.4%) | annuity −8.8% (−95.9%), death +3.1% | annuity −2.9% (−97.4%), dementia +0.7% |
  | the light share, to healthy | lump −1.9% (−81.2%), annuity −3.9% (−9.5%) | annuity −6.9% | lump −1.2% (−51.7%) | annuity −1.6% |
  | the care share, to healthy | every flow +0.03%, premiums +0.03% | +0.05% | lump +2.7% | premiums +0.24% |
  | the cohorts | annuity −1.1% (−88.7%) | −2.1% (−83.6%) | −9.1% (−90.1%) | −1.6% (−89.6%) |
  | the paid share read as live | annuity (−0.08%) | (−0.30%) | (−0.52%) | (−0.14%) |
  | the rider's ledger | — | — | — | dementia +0.6% |

  Point 1 at 240 and 360: count and clock only, annuity −12.8% and −24.3%, cohorts −4.8%
  and −8.6%; point 5 at 420, the rider's ledger dropped, dementia +1.7%; point 8 at 240,
  +3.4%. 137.3 s and 140.6 s, peaks 1,357 and 1,201 MiB.
- *K14*, the history columns carried from S under References of their own and projected
  under today's, against S rebuilding them:

  | Carried | Row | Month 0 annuity | First year |
  |---|---|---|---|
  | amounts, `disease_share` 0.5 | point 1 at 60 | +1.33% | +1.12% |
  | amounts, `disease_share` 0.5 | point 3 at 30 | +5.45% | +4.04% |
  | amounts, `red_fraction` 0.3 | point 3 at 30 | −4.60% | −3.41% |
  | amounts, the grade table before its 1등급 shares rose 25% | point 1 at 60 | −5.50% | −4.63% |
  | the same | point 6 at 50 (`g1`, the amount always `annuity_high`) | 0 | 0 |
  | paid shares, S at `care_mort_mult` 2.0 (its entries and survival both) | point 1 at 130 | −1.92% | −0.89% |
  | the same | point 7 at 50 | −8.53% | −3.78% |

  Every check True on each. 42.6 s, peak 567 MiB.
- *The opening shares*, at every month to 40 and every seventh after on eight points (point 4
  has no annuity): the three compartment shares sum to 1 within 2.2e-16; the care share
  rebuilt as `1 − healthy − light` is off by up to 8.1e-10 of itself (point 2 at 4); the
  cohorts' live shares sum to the care share within 9.4e-16 while every cohort is in the
  window, and fall 0.18% to 35% below it after; live ≤ paid in every cohort; paid equals live
  in all 4,614 cohorts at a test month. 14.3 s, peak 230 MiB.
- *The rates over the ages a frame reads*, 30 to 100, each sex and gate: the raw progression
  passes `prog_rate_cap` on `g4` and `g5` (2.05 and 17.9 a year, M at 100; 1.26 and 8.81, F),
  binding on shipped points 4 (every month) and 9 (492 to 539); the pre-floor inflows stay
  above 7.1e-5 (care), 3.8e-4 (light, off `g6`) and 3.4e-3 (dementia) a year; the monthly
  entry rates sum to at most 0.033. The rider's carried ledger peaks at 0.557 of `pols_if`
  (point 5) and 0.261 (point 8), binding nowhere, and on a level 50% lapse from month 157,
  607 and 150 on points 1, 5 and 8.
- *M0's caps*, the nine written bound second in a copy of S: every cached value of the nine
  points after both reports, the six checks and every timing, 685,268, equal by
  `float.hex`. Each sweep 29.7 s and 27.0 s, peak 1,831 MiB, load 5.3 to 5.8. The same sweep
  counted the claim kinds non-zero a month (0: 9 months, the 만기 rows; 1: 9; 2: 256; 3:
  1,101; 4: 2,354; 5: 720) and 1,128 months where `sum` and `math.fsum` part from S's total.
- *T4*, the count scaled by 2.5 on point 8 at 130 and on point 5's twin, every module on:
  every count and flow scales by 2.5 within 2.0e-15, every check True.
- *S's defects*, each on a scratch copy of the model or its tables, the total `net_cf` of the
  point against the shipped (−448,855 on point 1, −394,220 on 4, −3,275,271 on 5): the NaN
  References and the open columns as listed above (98.5 s, 119.2 s and 68.5 s, peaks 895,
  1,003 and 1,045 MiB).
- *Names*: 97 terms over the eight CSVs, 12 hits, all one phrase in `incidence_table.csv`
  (above). Under a second of CPU. The terms: 우정사업본부, 우체국, 우체국보험, 체신관서,
  Korea Post, epost, epostlife, ucheguk, uchegug, woochegook, uchekuk, ujeong, ujeongsaeop,
  우체국간병비보험, 간병비보험, ganbyeongbi, P400059, P400060, yoyak_P4000; ABL, ABL생명,
  ABL생명보험, 에이비엘, abllife, 우리가족, THE케어, 케어간병보험, 우리가족THE케어간병보험,
  urigajok, uri gajok, the care, thecare, 2025-PA276, PA276, 준법감시인; 삼성, 삼성화재,
  삼성화재해상보험, samsung, samseong, samsungfire, 새시대, 간병파트너, 새시대 간병파트너,
  saesidae, ganbyeong partner, partner, ZPB214010, 1808.2, 장기상품개발; 한화, 한화손해보험,
  한화손보, hanwha, hanhwa, 골드클래스, gold class, goldclass, 골드 클래스, N02C14145,
  kebhana, 하나은행, hana bank, hanabank; 교보, 교보생명, kyobo, gyobo, 교보더안심, 더안심,
  안심치매, deoansim, the ansim, news.kyobo; 헤럴드경제, herald, 보험신보, 생생비즈,
  헬스코리아뉴스, healthkorea, 백세시대, 메디칼월드뉴스, medical world; 2309, 2504; 1종,
  2종, 일반가입, 간편가입, 1jong, 2jong, ilban-gaip, ganpyeon-gaip, 주계약 1종, jugyeyak,
  재가급여종신지원특약, 종신지원특약.

#### Record — M13, done 2026-12-22

Built in three commits in a worktree of its own, as KR2 and §7 ask, on `d1ee7aa`, and
landed by cherry-pick after `f095430` (Term's C-step rework and Immediate's C step), the
registry's header comment merged keeping both sides, the hashes as landed: `LTC_KR_S` copied with only `_name` changed (`7e38582`),
the enhancement (`69f730d`), and the Phase 1 fingerprint frozen alone (`7b20435`). The
worktree was fast-forwarded from `main` (`85a929a`) to `f7938af` first, the copy committed
there as `3f6a3b7` and the enhancement as `27b83d9`; paused at the user's request, the
enhancement's subject was marked `WIP:` (`0057ac4`) and restored on resuming, and the two
commits were rebased onto `d1ee7aa` (`000584b` and `d1ee7aa`, plan only since `f7938af`;
clean), where the fingerprint was frozen. One agent built it, injecting 48 faults into
scratch copies of krlib (*Faults*).

| Step | Commits |
|---|---|
| The copy | `7e38582` |
| The enhancement | `69f730d` |
| The fingerprint | `7b20435` |

`7e38582` adds the model's 4 files, 2,371 lines; `69f730d` changes 18 files, 10,311 lines
added and 1,118 removed; `7b20435` adds the fingerprint's 2,703 lines to
`test_long_term_care_kr_sec.py` alone.

**What exists now.**

- *The model*, `products/long_term_care/LTC_KR_SEC/`, at stage `"E"`: `Projection`
  parameterized by `point_id`; S's string timings and kinds; pandas lookups through `Data`
  cells that check each table first. 31 cells new (the two clocks, the frame and the count,
  `policy_count`, `duration_mth_init`, a closed-form `duration_mth`, `t_entry`, `end_mth`,
  `is_active`, `in_cover`, `pols_new_biz`; the four opening shares; the basis, `prem_int_rate`,
  `surr_chg_ratio`, `surr_chg_years`; the cohorts' three accessors, `ann_window`,
  `ann_carried` and `ann_held_init`; the ten `*_frac` shares), 65 of S's 126 rewritten and 61
  kept, `model-sec.md`'s *Departures* table giving each rewritten group and why; `Data` 10
  cells new (`ann_cohorts`, `ann_cohorts_count` and a checker for each of the seven
  assumption tables, the mortality table's two ends among them) and `model_point_table`
  rewritten.
  - *Counts*: every count `policy_count()` times a share per policy counted, jplib's
    `LTC_JP_SEC` form, so that no value per policy moves with the count; `pols_if` the three
    compartments, `BEF_DECR`, `(h + l) + c` in S's association; `BEF_NB` the count less the
    month's new business; nothing counted or read before `t_entry()`; the void leaving the
    count inside the 보장개시일; the 만기 row, `duration_mth = end_mth() − 1`, its count
    maturing with no flow, the count carried into `t = proj_len()` 0.0; `in_cover(t)` every
    row but it, `is_active(t)` every row.
  - *The opening state*: four share columns (`pols_healthy_init`, `pols_light_init`,
    `pols_care_init`, `pols_dem_init`), the basis's three columns, and the companion
    `ann_cohorts_sec.csv`, `(point_id, z)`, `z` 1 to `min(n_A − 1, d − W)`, its live and paid
    lives **counts beside `policy_count`** and its amount frozen at certification
    (*Departures*, 1). A cohort certified before `t_entry()` is carried by `ann_carried(t,
    z)`: its paid lives to its next test, then its live lives times the care-state survival
    from the valuation instant, to its last instalment; `ann_count`, `ann_pay` and
    `ann_tests` add the companion's cohorts where S's loops reach a month before
    `t_entry()`, in S's order.
  - *The clocks*: every contractual test on the policy clock (the 보장개시일 and its void,
    the 감액기간, the lapse curve, the 납입기간 and the 미지급형 cliff, the account and the
    해약공제's run-off, `prem_accum_factor` keyed by the policy month, the rider's wait,
    renewal commission from policy month 12, the 만기); expense inflation on the valuation
    clock (D7); acquisition and the initial commission on `pols_new_biz(t)` alone; each
    cohort's instalments on its own clock from its certification.
  - *Floors and checks*: the three morbidity floors and the rider's `min` keeping a NaN, the
    caps bound second as S has them since M0, the 표준형's floor value first; the nesting's
    slacks keeping a NaN, the surrender form's `min`s S's own, NaN-first; the tolerances
    scaled, the count's and the nesting's by `max(policy_count(), 1)`, the ledger's and the
    statement's by `max(policy_count() + ann_held_init(), 1)`; each check reads `proj_len()`
    first.
  - *Refusals*: `Data.model_point_table`, fifteen rules in order (the flags True or False,
    the codes, the whole numbers, the ranges, `prem_int_rate` held where the account's
    monthly rate, in its own arithmetic, is above 0, the issue values, the compartments'
    sum, care inside the 보장개시일, light on a g6 point, the rider's ledger without the
    rider); `Data.ann_cohorts`, eight rules (the amount within `2**-51` of the larger
    annuity, the rounding of S's grade blend; the paid lives blank exactly at a test month,
    *Decided* 3; the live lives' sum to the care lives within `state_sum_tol` times
    `max(policy_count, 1)`, equal where the window holds every cohort since cover
    attached); each assumption table checked before a value of it is read
    (`mort_age_first` and `mort_age_last`, `prevalence_params`, `grade_shares`,
    `incidence_rates`, `dementia_params`, `lapse_params`, `av_anchors`); `proj_len()`
    refusing, by name and in a stated order, the contract's bounds (`issue_age_min` 30,
    `issue_age_max` 70, `term_age_max` 100, `instalments_max` 120 through lower-case
    References), every Reference not finite or outside its domain, a cap or a guarantee off
    whole years or outside the contract's (*Decided* 2), the mortality table held to the
    contract's ages, a point past its frame with the 만기 instant a one-row frame (*Decided*
    1), cohorts that do not hold their window, and the rider's ledger before its first
    diagnosis or above the compartments by more than half `roll_fwd_tol`.
- *The inputs*: `model_point_table_sec.csv`, 28 rows, and `ann_cohorts_sec.csv`, 1,233 rows,
  written by `python tools/gen_sec_points.py LTC_KR_SEC` from the `SecSpec` in
  `kr_sec_support.py` (seventeen derived rows, two future, no `derived_refs` row), never
  typed; `--check` clean.
- *Around it*: the registry entry after its twin at stage `"E"`, with `INPUT_FILES`; the
  conventions' five comments naming the model and why it has no entry; the `sec_kr` job's
  `long_term_care` leg, which `test_compiled_conventions_kr.py`'s job test holds, and the
  job's comment; `run_sec.py` (ASCII, KRW, romanized; `--cython` stops with
  `build_sec_cy.py`'s message at stage `"E"`); `model-sec.md`; krlib's `index.md`, its row
  and the SEC paragraph, "the seventh"; the doc pages from `gen_scaffolding.py`.
- *The tests*, `tests/test_long_term_care_kr_sec.py`, 727 cases, 379 by default:
  T2 and T3 on a core of 18 rows and 4 futures by default and the full grid's under
  `sec_full`, on three pairs of models (the shipped points with every module switched on and
  eight variants; the heavy lapse table, the rider's `min` binding; `care_mort_mult` 6, the
  care-state cap binding); the rules test (R1, R2, no read past `t + 1`, `OWN_CLOCK`'s
  `prem_accum_factor` admitted by name); the every-state test; the guards outside cover;
  the block; the core's reach; each residual's floor against its check and its partings;
  the cold chains one cell a month at the 841-month cover and 120 months on, each from the
  month its deepest chain starts, and no chain cell formatting text; T5 (malformed rows and
  cohorts in two classes sharing one model each, the horizon and the tolerances, past the
  frame, the contract's bounds, the mortality table cut short, cohorts that miss their
  window, the rider's ledger past its bounds with its edge found float by float, every
  Reference's domain, `proj_len()`'s order of refusals, not finite on every point, held
  values, the interface's edges, the smallest 예정이율, unreadable tables and their edges,
  float keys and reversed tables); the floors' NaN, each replacement the cell's own formula
  but NaN at one month or age; the checks' NaN; the committed pass (D3's closed form, R2
  under `CALL_DEPTH` 60, the roll-forward with its voids and maturity, every check,
  `result_pols` beside S's, the committed rows against S); T4's scaling with the cohorts'
  counts, ten million, and the tolerances scaling with the lives carried in; the two
  clocks, inflation, new business, the policy clock's events, the claims' total in S's
  order; K14's history rows, each reader of each column and cohort, and the basis fixed at
  issue continuing its S point under its own References; every code's members; the
  extract; the page's unread columns; the runner and its block; the docstrings; the shared
  tables; T6; C2.

**Departures and precisions.**

1. *The cohorts' lives are counts beside `policy_count`, not shares over `pols_if(d)`*.
   §6.6 (c) writes the three columns "over `pols_if(d)`"; §9 item 13, taken as
   recommended, makes "LTC's annuity cohorts" a count beside the count, and this model
   follows §9: inside the guarantee a cohort's paid lives are every life certified, the
   dead among them, so a point whose count has run to 0 can still owe instalments, which no
   share of it can say, and on inputs `Data` accepts (a lapse rate of 1, a wait of 0) a
   paid share would pass 1. The two checks the cohorts enter scale their tolerances with
   `ann_held_init()`, the lives they hold at the instant, and
   `test_the_annuity_checks_scale_with_the_lives_carried_in`, added for it, holds it
   (*Faults*). T4 multiplies the cohorts' counts with `policy_count`.
2. *The frozen amount is held within `2**-51` of the larger annuity*, not at it: S's blend
   on a g1 point, `(s × high + (s − s) × low) / s`, rounds one ulp above `annuity_high` at
   65, 77 and 85 on the shipped tables, which the every-state test met as a refusal of a
   state S reaches. The bound is the blend's worst rounding; its edge is
   `AMOUNT_EDGE`, accepted in the edges test and refused one float past it.
3. *`prem_int_rate` is held where the account's monthly rate is above 0*, in
   `prem_accum_factor`'s own arithmetic, `(1 + i)^(1/12) − 1 > 0`, at most 1: below
   `13 × 2**-53` the rate rounds to 0 and S divides by zero. pandas' default parser reads the
   text of the float just below that edge as the edge itself, so the test refuses the
   largest float below it a table holds (`_held_below`), the house writer's text read back
   (`_read_back`).
4. *`lapse_year1` is held where `lapse_completion / lapse_year1` is finite*, beside above
   0: at the smallest float the log-linear curve's ratio passes the largest one.
5. *`check_cv_form_resid` keeps S's two `min`s*, which keep a NaN as they stand, the
   NaN-able slack first; the first build added a guard no NaN could make decisive, and its
   NaN test is now one a reordered `min` fails: a NaN account on the 미지급형 in its
   납입기간, the value 0.
6. *`result_pols`' rate and value columns read inside the frame alone*, 0.0 outside it, so
   that no rate is read before issue (R1); on a twin each is S's.
7. *The basis columns are read from S as it runs on every generated row* (`state` and
   `twin_state` both name `_LTC_BASIS`), so that a row read under References of its own
   carries the basis it was priced on; at the shipped References every row carries S's
   2.0%, 13 and seven years, as before. The first build named the basis in `twin_state`
   alone, and the K14 basis row carried the twin's.
8. *The K14 rows are generated by the history fixture*, not committed: (1, 16) under a
   care-state mortality of 2 and a 감액 of 0.3 on half the certifications, (1, 130) under the
   mortality alone, (8, 181) under a dementia mortality of 1.5, and (7, 63) under a 예정이율
   of 3%, a ratio of 10 and nine years; the last continues S under its own References in
   every cell but the inflation.
9. *The chain heads' depths are measured from the month each chain starts*: the ledger
   check's rebuild reads its oldest cohort in payment first, `annuity_max_mths − 1` months
   back, and the survival tests a year back; held one cell a month back to `t_entry()` from
   there.
10. *The core gains (10, 16)*, the guarantee of 0, which the core's reach test found no core
    case reaching.
11. *The default run's cuts*, each keeping every kind (*Measured*, *Decisions*): the
    runner's block on a copy holding the core's points, the full block with the full grid;
    the extract, the reversed tables and the float keys compared with the committed pass's
    frames rather than a second projection; the table cases on one model each; the table
    edges projected on a twin by default, a row in force with the full grid; the core's
    rider row the loaded rider's point at 181, 300 rows, for the g6 rider's at 16, 825; the
    NaN cases on shorter frames; the claims' total on the rider's loaded twin by default.
12. *Each residual's floor is a tenth of its check's tolerance* (§4, *Decided at the review
    of M15*, refined), the count's and nesting's at `roll_fwd_tol` times the count, the
    ledger's at it times the count and the cohorts, the statement's at `val_tol` times them,
    and the account's and the surrender form's at `val_tol`. On the core's rows: the
    count's roll-forward, tolerance 1e-12, floor 1e-13, largest parting 5.6e-16 (the
    no-wait variant at 1); the nesting's, the same, 1.6e-16 (the same row); the ledger's,
    the same, 1.2e-17 (point 3 at 60); the statement's, 1e-6, 1e-7, 3.6e-12 (point 7 at
    16); the account's continuity and the surrender form's, 1e-6, 1e-7, 0. The full grid
    held every floor at least ten times above its partings too. Neither of `d1ee7aa`'s
    refinements moves a floor: the two conditions do not part here, and no check's
    tolerance scales with a month's own amounts, each a count's or a constant.
13. *`AT_THE_BOUND`* (*Decided* 5): on the heavy variant the rider's room at the valuation
    instant is the shares' sum less the ledger, a few ulps of either sign, where S's is 0;
    the comparison holds the rider's first diagnoses at four ulps of the count, and the
    claims, the claim expense and the net cash flow at four ulps of their flows, in month 0
    alone.
14. *Expenses, commissions and inflation not finite are held*, not refused: each fails
    `check_net_cf` on every committed point it reaches, and the one-row frame is unchanged.
15. *Names*: S's model docstring names the carrier of the 180-day waiting period and its
    `prem_accum_factor` the issuer of the 2.0% rate; neither name is kept: the SEC
    docstrings cite "one carrier [S1]". The files authored here carry no name.

**Measured.** On the shared 4-CPU machine, Python 3.13 with modelx, each figure from
`scratchpad/bin/timed.py` (elapsed, the children's peak RSS, the 1-minute load at start and
end).
- The module by default, `-m "not cython"`, each in a `heavy.sh` slot: on the first build,
  5 failed (the core's reach of a guarantee of 0, a state S reaches refused by the amount's
  bound, the two cold-chain tests' ledger head, the unfrozen fingerprint), 366 passed and
  349 skipped in 724.4 s, peak 2,862 MiB, load 6.76 to 3.64; after the cuts (*Departures*,
  11), 2 failed (the core's reach of the 1등급 point's half while paying, the unfrozen
  fingerprint), 376 passed and 349 skipped in 551.1 s, peak 2,884 MiB, load 3.27 to 4.02.
  Its costs: the committed pass 105.7 s, the splice's three pairs 48.5 s, T4's core 32.1 s,
  the history rows 22.5 s and 13.3 s, T6 18.3 s, the runner's points 16.4 s, ten million
  14.0 s, the extract 12.3 s, the reversed tables 11.5 s, every state 10.7 s, the edges
  10.6 s. On the final tree, `7b20435`, 379 passed and 348 skipped in 419.5 s, peak
  2,880 MiB, load 2.96 to 2.17, every test but the full grid's passing, the fingerprint
  among them: the committed pass 87.3 s, the splice's three pairs 37.5 s, T4's core 26.6 s,
  the history rows 15.9 s and 9.5 s, T6 11.9 s, the edges 11.2 s, the runner's points
  10.3 s, ten million 9.7 s, the rest under 9 s each.
- The full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, in two parts on the tree of
  `27b83d9`, whose files are `69f730d`'s: `-k TestTheSplice` in a slot, 328 passed in
  1,628.9 s, peak 5,566 MiB, load 0.79 to 4.25; and `-k "not TestTheSplice"`, under 2 GB and so without one, 398 passed and the
  unfrozen fingerprint failed, in 1,370.6 s, peak 1,178 MiB, load 5.33 to 5.53. Fifty
  minutes in all; the core's reach held the full grid's (`beyond <= reached`), every
  residual's floor ten times above the full grid's partings.
- Before the tests, a smoke over the committed table: the nine twins against S at rtol 0
  and atol 0, 0 mismatches; every derived and future row S's from its month in every cell
  but the inflated two; 159.3 s, peak 6,283 MiB, the whole table held swept.
- A point holds about 190 cached values a month (183.6, 196.5 and 189.3 on points 1, 13 and
  18), `care_surv` half of them; the committed table's frames run 11,930 rows.
- Generated inputs: `gen_sec_points.py LTC_KR_SEC` 17.3 s; `--check` "the generated files
  are current", 19.9 s, 1,115 MiB.
- Names search: 60 terms from `sources.md` over the ten CSVs, the two generated among them:
  no hits; with `--extra` and §6.6 *Names*' 97 terms, 157 in all: no hits. The authored
  files, the model, the page, the runner, the module and the lines added to the shared
  files, searched for the same 152: hits only on the ordinary phrases "the care" and
  "today".
- The rest of the gate: `check_sec_harness.py` exit 0, krlib's copy with 149 compared and
  77 and 54 set aside; `doccheck.py` 613 pages, 0 warnings or errors;
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0 files, after it wrote the five
  pages; on `7b20435` again, `gen_sec_points.py --check` current (21.7 s, 1,114 MiB), the
  harness check exit 0, `doccheck.py` 613 pages, 0 warnings (287.9 s, 1,797 MiB), the
  scaffolding's dry run 0 files.
- The conventions' LTC cases (`-k LTC_KR`, one slot), on `69f730d`: 66 passed and 2
  skipped in 207.4 s, peak 5,148 MiB, load 3.31 to 4.22, T1 on `LTC_KR_SEC`'s nine twins
  at rtol 0 and atol 0 in 54.0 s, its slowest.
- The fingerprint: frozen in 66.9 s, peak 4,080 MiB, on `69f730d`; `--check` on `7b20435`,
  "LTC_KR_SEC reproduces its fingerprint", 62.9 s, peak 4,070 MiB, load 1.98 to 2.66.
- krlib's suite without the SEC modules, on `7b20435`, through `heavy.sh --big`: 2,319
  passed, 18 skipped and 4 deselected in 1,705.9 s, peak 7,254 MiB, load 2.05 to 2.00, the
  conventions holding `LTC_KR_SEC` beside the six other SEC models (its frame's start 60.8
  s, its `pols_if` 61.1 s and T1 56.0 s among the ten slowest) and the job test its
  module.

**Faults.** 48, each injected into a scratch copy of krlib, one at a time, never committed,
by `scratchpad/m13/scripts/faults.py`, each run against the tests named for it with `-x`;
the test that failed is recorded. All 48 are caught. Three passed their tests at first: two
showed a test missing, now added, and the third was an equivalent mutant as first written;
a fourth, the ledger's tolerance, was seen to want a test before it ran, and the test was
added first.
- *An opening column ignored or misread*: the light share read as 0 (K14's history test,
  each column differing from the committed row's); a companion cohort's paid lives read
  as its live ones inside the guarantee, its test month a month late, its survival a month
  long, its instalments left out of the count paid on, and its survival test a month long
  (the history test, each reader at its months).
- *History recomputed from References*: a companion cohort's frozen amount rebuilt at the
  valuation date (the history test, the cohorts certified inside the 감액기간); the
  해약공제's years read as the shipped Reference's (the basis test, which continues S under
  the row's own References).
- *A contractual test on the wrong clock*: the void, the 감액 and the renewal commission on
  the valuation clock, and the 감액 ending a month late (the policy clock's events and the
  new business test); the account accumulated by the valuation month (the basis test);
  expense inflation on the policy clock (its test).
- *The count*: acquisition at `t == 0`, S's form (the new business test); `BEF_NB` with the
  month's new business in it, and no maturity at the 만기 (the roll-forward over the
  committed pass); the roll-forward's tolerance unscaled (ten million); the ledger's
  tolerance without the cohorts' lives, which no test held, the cohorts' lives being small
  beside the count on every committed point and at ten million: caught by
  `test_the_annuity_checks_scale_with_the_lives_carried_in`, added for it before the fault
  ran.
- *A chain made two cells a month*: the healthy share read through its count (the cold
  chains).
- *A bound first*: the rider's `min` reading a NaN bound as none, the nesting's slacks
  dropping a NaN, a morbidity floor, the light inflow's, the rider's inflow's, the
  표준형's floor, the light mortality's cap and the progression's cap (the floors' NaN
  test).
- *A refusal removed, misplaced or off by one*: a point at `end_mth` accepted (past the
  frame); the window ignoring the 보장개시일 (the cohorts' count); the term bound refusing
  the 100세만기 itself, the issue age bound refusing 30, a guarantee off whole years accepted
  (the contract's points); the horizon admitting a month more (its test); an age below the
  mortality table read as 0 (its test); `check_net_cf` answering before `proj_len()` (the
  not-finite tolerance); `val_tol` refused before `roll_fwd_tol` (the order of refusals);
  the rider's ledger above the compartments accepted (its test); a light state on a g6
  point (the malformed rows).
- *`Data`*: paid lives accepted at a test month and the live lives' sum held only from
  above (the malformed cohorts); the grade shares' order unchecked (the unreadable tables);
  a flag read from a column of 1 and 0, which passed: every malformed flag case put one
  value in a column of `True` and `False`, which pandas reads as text, so the int branch
  was never reached; now caught by the case "a flag column of 1 and 0", added; and the
  cohorts' sum held within an unscaled tolerance, which passed ten million, its care lives
  too few to show 1e-10: now caught by
  `test_the_cohorts_sum_is_held_within_a_tolerance_scaled_by_the_count`, added.
- *The claims' total in another order*: first written as `ANNUITY + LUMP`, a swap of the
  first two terms, which IEEE addition does not see, an equivalent mutant; rewritten as
  `LUMP + (ANNUITY + DEMENTIA)`, caught by the total's test on the rider's loaded twin.
- *The guards*: the mortality rate read outside the frame and an instalment's amount read
  outside cover (the guards test, each in a slot of its own, 77.3 s and 79.1 s).
- *The generator*: a cohort's live lives carried a month short (T6).

**Carried into the C step and after.**
- §6.6 *C* as the note has it: the arrays, the decodes and the codes (the timings, the seven
  kinds and the total, `claims(t, None)`, a code of its own); `care_surv(s, t)` re-keyed
  `(t, t − s)`; the companion as arrays `[idx, z]`, `z` 1 to `instalments_max − 1`, its paid
  column's blanks read nowhere; the caches from the contract, `t` 0 to 962, `k` 0 to 108,
  ages 30 to 100 and the table to 120.
- `Data`'s two bounds on computed values, taken in the cells' own float64 arithmetic: the
  예정이율's monthly rate above 0, its edge `13 × 2**-53`, and the frozen amount within
  `2**-51` of the larger annuity; a compiled reader computes them alike.
- pandas' default parser produces no double for some texts (the float just below the
  예정이율's edge reads as the edge): the C step's readers read the doubles pandas reads,
  or a committed value moves by an ulp.
- `AT_THE_BOUND`'s month-0 floors on the heavy variant for C4's comparison with S, the
  rider's room being the opening shares' rounding there.
- The committed pass's form, C2's stand-in, `CALL_DEPTH` 60 and the chain overhead 16 at
  the 841-month cover and 120 months on, each chain measured from where its head reads it
  first.
- The cohorts as counts, and `ann_held_init()` in the ledger's and the statement's
  tolerances, for any later product carrying a stock in payment (§9 item 13).

**Decisions asked of the orchestrator,** at the pause, each with the builder's
recommendation, and *decided* on resuming, each as it recommended:
1. *The annuity cohorts' lives are counts beside `policy_count`* (§9 item 13), where §6.6
   (c) wrote shares over `pols_if(d)`: kept as counts; §6.6 (c) amended at landing.
2. *The default run past §6.6 *Decided* 8's five minutes*: nine minutes under load (551.1 s
   at load 3.3 to 4.0, 419.5 s at load 3.0 to 2.2 on the final tree), every kind of case kept, a
   recorded departure; the further cut, the history rows, T6 and the runner's points to the
   full grid, about 75 s, not taken.
3. *The frozen amount held within `2**-51` of the larger annuity*, S's grade blend rounding
   one ulp above it on g1 points: kept.
4. *The domains chosen beyond §6.6's list* (the 예정이율's monthly rate above 0 and at most
   1, the lapse curve's ratio finite, `term_age_max` at most 120, `sub65_age` at most
   `term_age_max`, the flags True or False alone): kept.

*Landed* (`7e38582`, `69f730d`, `7b20435`), the coordinator's checks on the branch's tip:
`gen_sec_points.py --check` current; `gen_sec_fingerprint.py --check`, "LTC_KR_SEC
reproduces its fingerprint"; `check_sec_harness.py`, exit 0; and the conventions' cases of
the three models the merge met, `LTC_KR_SEC`, `Term_KR_SEC` and `Immediate_KR_SEC`, 110
passed and 4 skipped in 306 s, peak 5,145 MiB.

*Decided,* on the builder's four questions, each as it recommended:
1. The annuity cohorts are held as counts beside `policy_count`, as §9 item 13 asks; §6.6
   (c) is amended to say so.
2. The default run's seven to nine minutes are a recorded departure from §6.6 *Decided* 8,
   the 75 s cut not taken.
3. `Data` holds the frozen annuity amount within 2**-51 relative of the larger annuity, the
   ulp by which S's own grade blend exceeds it on g1 points.
4. The bounds beyond §6.6's list stand: the 예정이율 and lapse inputs, `term_age_max`,
   `sub65_age`, and flags taking only True or False.

### 6.7 Children's insurance (어린이보험) — `Child_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue: `t = 0` is the 계약일, the frame is `t = 0 …
proj_len() − 1` and `proj_len() = 12 × (term_age − issue_age) + 1`, its last row the terminal
계약해당일, on which the survivors mature at nil. Two ages run on that clock: `age(t) = issue_age
+ t // 12`, 보험나이 (insurance age, the registered basis), and `age_man(t)`, the insured's
만나이 (age last birthday) counted from `birth_month()`, −1 before birth. The ten shipped points
run 1,201 months (points 1, 4, 5 and 10), 1,141 (2 and 3), 1,321 (6, 110세만기 from 태아, the
longest cover the contract admits), 1,021 (7), 841 (8) and 361 (9). All ten are new business.
S has no in-force mechanism: no duration column, no `proj_start()`, its count
`pols_if_init()` the literal 1.0 rather than a column, and every recursion based at `t <= 0`.

What S carries from month to month is two count compartments and four ledgers:
- `pols_pay`, the paying policies, and `pols_waived`, the policies whose premium a waiver has
  stopped; `pols_if` is their sum. The waiver fires on the child's trigger (the 7대질병, 50%
  이상 후유장해, 중대한특정상해수술) or on the **계약자's** (policyholder's) death or 50% 장해,
  the second life read from the same mortality table at `payer_age + t // 12`, 33 at issue on
  the anchor. The 계약자's limb runs from the 계약일, before the insured exists.
- The four 최초 1회한 (once-only) diagnosis ledgers, `frac_open(t, cause)`, per policy and
  independent of the exits.

Everything else is a closed form of the policy month: the void before birth, both premium
streams, the 태아 module's two terms, the 계약자적립액 (`av_pp`, the account), both surrender
values and the surrender charge. The 표준해약공제액 (statutory surrender-charge cap) is fixed by a
loop over policy months 0 to 11.

A scratch E prototype restated S's ten points and eight variants 722 times, at months
straddling the product's events, beside 18 twins and 54 future rows. It is S's `Projection`
rewritten on the valuation clock: 42 cells replaced and 10 added. Opened with the six columns
below beside `policy_count`, it reproduced S **bit for bit** on all 794 rows, in 54,538,720
values: every report column, 46 state cells and the ten per-month residuals, at the shipped
References with inflation at 0. It did so again on 299 rows (26,558,250 values) with the
표준해약공제액's formula limb binding. Each state dropped still passes every S check:
- folding the waived strand into the paying one puts point 1's remaining premiums and lapses
  0.02 % high valued in utero (`d = 3`), 1.47 % at 120 and 4.52 % at 239;
- restarting the waived strand at 0 puts its deaths and diagnoses 6.3 to 6.8 % low from 239;
- restarting the ledgers at 1 puts point 1's diagnosis claims 0.10 % high at 120, 3.23 % at
  600 and 28.8 % at 900.

S recomputes the ledgers, the waived strand and the cap from today's tables, which no splice
can see (K14).

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each column is S's
state entering month `d`, at the start of month `d` and before any month-`d` event:
- **The crux: the waived strand, a second count, the 계약자 as a second life.**
  `policy_count` is the paying strand, S's `pols_pay(d)`, and `pols_waived_init` the waived
  strand, S's `pols_waived(d)`: Endowment_JP_SEC's pair (JPLIB-SEC-PLAN.md §6.4), class (a).
  - The pair is the second life's whole state. A policy still paying has a 계약자 alive and
    under 50% 장해, or the module off. A waived one's premiums are deemed paid. No 계약자
    decrement runs on the waived strand or past `prem_end()`. So there is no 계약자-survival
    column. Nor does the strand record which life triggered it: S applies the same mortality,
    the same ledgers and no lapse to both.
  - The strand is live in utero: 0.000210 at point 1's month 3, all from the 계약자's limb. It
    is 4.36 % of the block at 납입완료 (paid-up completion) and 7.98 % on the terminal row.
  - New business enters the paying strand, and T4 scales both. A wholly waived point
    (`policy_count` 0) is a state SEC accepts, as Endowment's does. `Data` refuses
    `pols_waived_init > 0` where both waivers are off or the point is not in force.
  - It is history too (b): S rebuilds the strand from today's 계약자 mortality ×
    (1 + `payer_disab_ratio`) and the child's incidences. Read from S at a
    `payer_disab_ratio` of 1.0, point 1's strand at 200 is 0.03690 against today's 0.02415,
    and its remaining premiums run 1.625 % below S on today's tables.
- **Four once-only ledgers**, `frac_open_cancer_init`, `frac_open_minor_cancer_init`,
  `frac_open_cerebral_init` and `frac_open_cardiac_init`, S's `frac_open(d, cause)`: per
  policy in force, in [0, 1], non-increasing, and 1 on new business and before birth.
  - They are a state S carries (a), each one cell a month, and history (b), as Medical_JP_SEC's
    ledgers are (JPLIB §6.6). S rebuilds them from today's `incidence_table.csv` and
    `broad_def_factor`, where an extract carries which lines have paid.
  - Point 1's cancer ledger runs from 0.99875 at 120 to 0.96076 at 600 and 0.40233 at the
    terminal row.
  - K14: carried from S with cancer incidence doubled before month 360, 0.98788 against
    today's 0.99392, the prototype's remaining diagnosis claims run 0.457 % below S on
    today's tables.
  - Four columns rather than a companion: the set of causes is the model's, not the point's.
- **The 표준해약공제액 fixed at issue**, `surr_chg_cap_pp_init`, history (b), D6's "a quantity
  fixed at issue".
  - S's `surr_chg_cap_pp()` is `min(formula, 13 × premium_mth)`. The formula's second term is
    the notional 보험가입금액 of [별표 15] 제9호, the first policy year's risk premium over q(40,
    M). That premium is `risk_prem_ann_pp()`, a loop over policy months 0–11 that reads the
    ledgers, the incidences and the 태아 module.
  - At the shipped References the 13-month limb binds on all ten points. But `min` evaluates
    both, so a point in force at `d >= 1` would read its first year back before `t_entry()`
    (R1) and rebuild it from today's tables (K14).
  - The cap reaches the account while `cv_std + X < max(cv_std, 0.75 × cum_prem)`. At the
    shipped cap that is months 16–83 on every shipped point. At `surr_chg_cap_months` 100,
    where the formula limb binds, it is 74–83 on point 1 and 22–83 on point 8. It is read by
    `surr_chg_pp`, `acq_cost_pp` and the two cap checks.
  - K14: carried from S at `hosp_cap_factor` 0.5 under the formula limb, ₩1,033,953.93
    against today's ₩1,156,135.75, point 8's death claim in force at 24 runs ₩57.54 against
    ₩61.86 in its first month (−7.0 %).
  - New business keeps S's rule, which reads ahead over its own first year in one cell (R2's
    far read).
- **The pre-birth phase is the clock's.** A point valued in utero, `0 < d < birth_month`,
  needs nothing beyond the two counts and its static `birth_month`:
  - `born`, `age_man`, the void, both premium streams, `foetal_cover_end = b + 12` and the
    P코드 (perinatal) window are `duration_mth(t)` against `b`;
  - the void's refund, `cum_prem_pp + prem_foetal_paid_pp`, is a closed form;
  - the ledgers are 1;
  - the 태아 module's birth limb is month `b − d`'s event.

  The prototype reproduced point 1 at 1 to 4, variant 101 (`b = 6`) at 4 to 7 and every
  foetal point at `b − 2` to `b + 1` bit for bit.
- **Derivable (d), no column.**
  - The account and every value: `cum_prem_pp`, `refund_ratio`, `cv_std_pp`, `cv_pp`,
    `surr_chg_pp` and `av_pp`. These are closed forms of the policy month on today's
    `av_table.csv`, and S has no account recursion to restate through. The 공시이율
    (declared crediting rate) References `decl_rate`, `min_guar_rate` and `avg_decl_rate` are
    read by no cell. So a real 계약자적립액, credited at past 공시이율, has nowhere to go in
    S's mechanics; that is a decision, below.
  - Also derivable: `prem_foetal_paid_pp`; the 태아 module's costs; the 누수 (leak) gate,
    `u % 36`; the waiting and reduction windows from the 계약일; the 2026 discount window
    (S's, from issue; a decision, below); and acquisition and initial commission, charged at
    issue alone with no clawback.
- **No companion, no cohort share.** There is no pool, pipeline or cohort: lapse is
  absorbing, as `lapse_rate`'s docstring has it, with no 부활 (reinstatement). No selective
  lapse reads a share of the issued cohort, so there is no `cohort_frac_init`.

*E — rebase* (R1a): 55 sites in 44 cells, six of them, in six cells, the four `t < 0` guards
and the two pricing diagnostics; no `t − 12` look-back.
- *Frame* (2): `proj_len()` becomes `end_mth() − duration_mth_init()`, where `end_mth()` is S's
  frame from issue; and `runoff`'s divisor `proj_len() − 1` becomes `end_mth() − 1`.
- *Clock* (8): `age`, `age_man` (two), `born`, `policy_year`, `duration_years`, `runoff`,
  and `mort_rate_payer`'s `t // 12`.
- *Contract months* (23):
  - `lapse_rate`'s four (`t >= m`, `t < 120`, `t < 180`, `t / m`) and `void_rate_mth`'s
    `t >= b`;
  - `waiver_rate_child`'s two (`t > m − 1`, the P코드 window `t < b + 12`) and
    `waiver_rate_payer`'s `t > m − 1`;
  - `cover_open`'s `t < W` and `reduction_factor`'s `t < G`;
  - `benefit_pp`'s three (`t == b`, `b < t < b + 12`, `t % 36 < 3`);
  - `cum_prem_pp`'s `min(t, m)`, `cv_grade_ratio`'s two, `cv_pp`'s `t < m` and
    `surr_chg_pp`'s `t / n`;
  - `premium_mth_pp`'s two, `prem_discount_factor`'s `t < D` and `prem_foetal_paid_pp`'s
    `min(t, b + 12)`;
  - renewal commission's `12 <= t <= m − 1`.
- *Issue charges* (2): acquisition and initial commission at `t == 0` go on
  `pols_new_biz(t)`.
- *Bases* (3): `pols_pay`, `pols_waived` and `frac_open` at `t <= 0` move to `t_entry()`,
  read from the opening state.
- *Guards* (4): `t < 0` in `pols_waiver_entry`, `pols_void`, `pols_death` and `pols_lapse`
  becomes `t < t_entry()`.
- *Look-backs and ranges* (7):
  - `risk_prem_ann_pp`'s `range(0, min(12, n))`, history in force;
  - `check_once_only_resid`'s `t > 0`, whose `t − 1` read becomes `t > t_entry()`;
  - `check_cover_at_birth`'s `range(0, b + 1)`;
  - `check_neonatal_term_resid`'s `b <= t < b + 12`, `check_cv_floor_resid`'s `t < m` and
    `check_refund_grid_resid`'s nodes `t in (12, …, 720)`;
  - `epv_prem_unit_pp`'s `range(0, m)`.
- *Counts* (3):
  - `pols_if_at(t, "AFT_DECR")` and `check_pols_roll_fwd_resid` read `pols_if(t + 1)`, which
    holds month `t + 1`'s new business; each becomes `BEF_NB` at `t + 1`. The prototype's T3
    rows were built with it.
  - `check_exit_total_resid`'s base `pols_if_init()` becomes both strands' opening counts
    plus the new business.
- *D7* (1): `inflation_factor`'s `(1 + i)^(t/12)` stays on `t`.
- *Diagnostics* (2): `pv_factor`'s `t` from the 계약일, and `epv_outgo_pp`'s range from 0.

The thirteen other `range(0, proj_len())` loops stand, ten in the checks and three in the
reports. Before issue S raises nowhere: the lapse table is not keyed by policy year, and both
age reads clamp. Every read is silently wrong:
- `lapse_rate` is extrapolated (0.0618 at −13);
- `surr_chg_pp` stands above its cap (₩420,333 at −13 against ₩364,000);
- `reduction_factor` is 0.5 (`t < 0`);
- the void and the 계약자's waiver run;
- `cum_prem_pp` and `prem_foetal_paid_pp` go negative.

On a prototype row issued 13 months on, the reports and checks read 50 cells before issue, 51
on the graded point. `check_surr_chg_cap` failed on all 67 future rows of the two passes, and
on nothing else. `is_active(t)` guards each. On a row in force at 120, no cell was asked a
month before 0 or past `proj_len()`.

*E — inputs, counts and caps.*
- *Clocks* (D7). Only expense inflation moves, keeping its continuous exponent `t/12`, and the
  splice holds it at 0. There is no rate, FX or index path. `prem_int_rate` discounts only the
  pricing diagnostics.
  - On the policy clock: both lives' mortality (the insured's 만나이 from birth, the 계약자's
    `payer_age + u // 12`); incidence (14 만나이 pivots); lapse (the policy month against the
    premium term); the void (pre-birth months); the waivers; the module; the liability's
    36-month renewal cycle; the waiting and reduction windows; the surrender charge (84 months
    from issue); the values (duration in years, the fraction of the term run off); the premium
    schedules; renewal commission.
  - And the 2026 저출산 discount, whose S window is the first `prem_discount_mths` policy
    months. [R6] admits pre-existing contracts from a qualifying event, so a contract that
    qualifies after issue has a window starting then, which S cannot express (a decision,
    below).
- *Counts.*
  - S's `pols_if_at` has `BEF_DECR` (= `pols_if`), `BEF_LAPSE` (`(l − v)(1 − q_m)`, both
    strands after the void, the waiver and mortality) and `AFT_DECR`, all on the total. SEC
    adds `BEF_NB` and gives each strand its timings, as Endowment_JP_SEC's `pols_if_pay_at`
    and `pols_wv_at` do.
  - S charges acquisition (`acq_cost_pp − comm_init_pp`) and initial commission on
    `pols_if(0)`, the count issued, so with both on `pols_new_biz(t)` T1 holds at any count.
    Renewal commission runs from `duration_mth >= 12` to `m − 1`, with no clawback.
  - T4 measured on the prototype: both strands × 2.5 multiply every `result_cf` column to
    4.4e-15, and leave `result_val` unchanged bit for bit.
  - The roll-forward's absolute 1e-10 and the exit total's 1e-10 × `proj_len()` fail from
    1e8 policies (2.5e-8 and 2.1e-7), so SEC scales both by
    `max(policy_count() + pols_waived_init(), 1)`. `check_net_cf`, scaled by the sum assured,
    passes at 1e10 (0.5 against 10); it takes the count too.
- *Chains.* S's are already one cell a month: cold `pols_pay` and `pols_waived` run `T + 8`,
  `frac_open` `T + 5` and `net_cf` `T + 7` to `T + 10`. The prototype keeps that from
  `t_entry()`.
- *Caps.* S caps no rate: there is no `min(…, 1.0)` anywhere. Uncapped are the insured's
  `q × mort_be_factor`, the 계약자's `q × (1 + payer_disab_ratio)` (and `mort_be_factor` is
  not applied to the 계약자), each incidence (× `broad_def_factor` on two), the child's
  waiver sum, the void and lapse.
  - Past 1, `1 − (1 − r)^(1/12)` is complex, and S raises an unnamed `TypeError` at the next
    comparison. Measured: `mort_be_factor` 40, `payer_age` 110, a fracture incidence of 1.5,
    an ultimate lapse of 1.5, a void rate of 1.5, and a premium term of 120 years, whose
    계약자 reaches the clamped terminal q of 1.
  - `math.log` of a zero or negative rate raises an unnamed `ValueError`: a zero incidence
    pivot, a zero loglinear first-year lapse, negative hospital days.
  - The hospital causes are days, not probabilities: 2.40 a year at 만나이 0, and 20 (male)
    at the top pivot.
  - So M0 has no rate cap to put bound second on this model. SEC refuses what would carry a
    rate past 1, by bounds on the References and tables over the ages a frame reads: the
    insured reaches 만나이 109 at most, where male q is 0.519, and the 계약자
    `payer_age + 29`.
  - Bound first, and losing a NaN, are the floors `max(0.0, ·)`: `cv_pp` (three),
    `surr_chg_pp` and `expenses`' acquisition. A NaN `cv_floor_ratio` on the suppressed form
    pays nothing after 납입완료, every check True (measured, below). So are the residual floors
    of `check_cv_floor`, `check_av_bounds` (three), `check_surr_chg_cap`,
    `check_acq_cost_cap` and `check_once_only`'s outer `max(worst, …)`.
  - Already value first, but losing a NaN bound: `cv_grade_ratio`'s `min(…,
    cv_floor_ratio())`, and `surr_chg_cap_pp`'s `min(formula, surr_chg_cap_months ×
    premium)`. A NaN `surr_chg_cap_months` reads as no cap, and the formula limb (₩1,575,064)
    binds with every check True. SEC refuses both non-finite (*Settled by Term's E step*).
  - Flags are `bool(int(…))`: a blank raises an unnamed `ValueError`, and a fraction
    truncates. `foetal` 0.5 projects point 1 as an ordinary contract, every check True.

*Splice months* (S's months; `b` the birth month, `f = b + 12`, `m` the premium term, `n` the
terminal row):
- 1, 2, 11–13;
- 35–39: the 누수 gate on at 36–38 and off at 39;
- 83–85: the surrender charge ends at 84;
- 119–121 and 179–181: the `disclosed` lapse steps;
- `m − 1` to `m + 1`: premiums, both waivers and renewal commission end; lapse moves to its
  ultimate rate; the 무해지 (suppressed) cliff;
- `m + 23` to `m + 25` and `m + 216`: the graded ladder's first and last steps;
- 360 and 600;
- 0.85 `n`, 0.9 `n` and 0.95 `n`, each with the month after: the taper's nodes;
- `n − 1` and `n`: the terminal row, a one-row frame maturing at nil;
- on the 태아 points `b − 2` to `b + 1` (in utero, the birth), `f − 2` to `f + 1` (the
  block's last month, the module premium ending at `f − 1`, the P코드 carve-out lifting at
  `f`) and `b + 59`, `b + 60` (만나이 5, an incidence pivot);
- on points 7 and 8, 2–4, 11 and 12 (the 면책 and 감액 windows).

The prototype ran all of them on every point, 722 rows.

*Variants*, each a change of S's columns:
- 101: 110세만기, 30년납, `b = 6`, the longest cover;
- 102: the same issued at 0, not in utero;
- 103: issued at 15 with 면책 3 and 감액 12, the 계약자 waiver on;
- 104: issued at 5, 미지급형 (suppressed), the 2026 discount and the 계약자 waiver;
- 105: 태아, 미지급형Ⅲ (graded), 10년납;
- 106: a 30세만기 태아 point with both waivers;
- 107: broad definitions, the `disclosed` basis, a female 계약자 aged 40;
- 108: birth at month 1, the `flat` basis.

One Reference variant, `surr_chg_cap_months` 100, makes the formula limb bind and the cap
history. It ran on 13 points at 21 months from 1 to 240, with every module above on.

*C:*
- *Arrays:*
  - `mort_table` becomes `[sex, age]`, 2 × 121, with a sex code for each life; S clamps the
    age to 0..120.
  - The incidence becomes `[cause, sex, age]`, 11 × 2 × 101. `Data` precomputes it at every
    integer 만나이 0 to 100, with S's own expression in `math`, so that it stays bit-identical.
    This replaces `inc_pivots`' list of tuples and the per-call scan in `inc_rate_at`.
  - The 태아 module's nine limbs become arrays in file order. S's loop is already left to
    right.
  - Each `av_table` curve becomes key and value vectors in sorted order, scanned as S scans.
  - Each lapse basis becomes a row of three. The loglinear curve becomes a per-point
    `[idx, u]` vector for `u < m` (at most 360 wide), built in `Data` with S's `math`
    expression, since `prem_period_years` is a column `Data` can read.
  - Each `basis_table` parameter becomes a scalar.
- *Decodes:*
  - `sex` and `payer_sex` to codes; `cv_form` to a code family (`STD`, `SUSP`, `GRADED`);
    `lapse_basis` to a code family;
  - `foetal`, `waiver_child`, `waiver_payer` and `broad_def` to int64 0/1, refusing a blank
    or a value off {0, 1};
  - the eleven `sa_*` columns, which `sum_assured(cover)` reads by string concatenation, to
    a `[idx, cover]` array.
  - `policy_id` stays a label.
- *Codes:*
  - timings `BEF_NB` 0 to `AFT_DECR` 3, with the strands' own;
  - kinds `DISABILITY` 0 to `VOID` 10 and `ALL` 11;
  - the eleven incidence causes, the four diagnosis covers and the two module timings.
- *Sums:*
  - Up to nine of the eleven claim kinds are non-zero in a month. Over the 10,630 committed
    months there are 9 in 48 months, 8 in 9,714 and 7 in 840.
  - A left-to-right total parts from S's `sum` in 3,797 months: 21 with nine kinds, 3,538
    with eight, 238 with seven. So `claims`' total is R12's Neumaier loop, held to S by
    `float.hex`.
  - So is `benefit_cost_pp`, whose seven kinds part in 3,969 months.
  - So are the scalar sums: `risk_prem_ann_pp` parts on 5 of 10 points, `epv_outgo_pp` on 9,
    `epv_prem_unit_pp` on 8, and the exit total's sum on 8. `check_cover_at_birth_resid`'s
    sum is identically 0.
  - `benefit_pp`'s DIAGNOSIS and SURGERY loops and `claim_count_pp` are S's own
    left-to-right accumulations, kept as written.
- *Python left in projection cells:* 33 cells outside the reports and checks.
  - Per-call pandas in `model_point`, `mort_series` (a Series), `mort_rate_at_age`,
    `basis_param`, `lapse_param`, `lapse_basis` (a `set` of the index), `inc_pivots` (a list
    comprehension), `neonatal_cost_pp` (row iteration with `str()`), `refund_build` and
    `refund_taper`.
  - `import math` inside `lapse_rate` and `inc_rate_at`.
  - Generators and `sum` in `benefit_cost_pp`, `claims(t, kind=None)`, `risk_prem_ann_pp`,
    `epv_outgo_pp`, `epv_prem_unit_pp`, `check_exit_total_resid` and
    `check_cover_at_birth_resid`.
  - Float parameters: `refund_build(d)` in years and `refund_taper(r)` as a fraction. They
    are re-keyed by the policy month, their expressions kept (R14).
  - Fifteen cells take a text parameter, `cause`, `cover`, `kind`, `timing`, `name` or `s`,
    which become codes. `basis_param` and `lapse_param` become engine cells or scalars.
  - String concatenation in `sum_assured` and `benefit_pp` (`"surgery_rate_" + cause`), and
    tuple literals in twelve cells, three of them the text accessors' validation.
  - Text returns from `sex`, `cv_form`, `payer_sex` and `lapse_basis`.
  - There is no `round` and no keyword call.
- *Caches,* sized from the contract:
  - `t` takes 1,321 + 120 + 2 = 1,443: 태아 or 0 to 110세 is 1,321 months, a row issued 120
    months on, and the roll-forward's `t + 1`.
  - `(t, ·)` takes one inner width of 12, the kinds and their total.
  - The policy month `u` takes 0..1,320; the mortality age 0..120; the incidence age 0..100;
    the lapse vector 360.
- *Bounds S does not enforce*, each measured to project:
  - an issue age of 31, past both envelopes (태아~15, and the pre-2023 0~30), every check
    True;
  - a birth month of 7 (past [S8 제61조]'s six), −3, or 2,000 (never born), every check True;
  - a 면책기간 on a point issued below 보험나이 15, every check True;
  - a 면책기간 of 60 on a 태아 point, every check True. S disapplies `reduction_mths` on a
    foetal point but reads `waiting_mths` raw.
  - A premium term of 0 projects with only `check_equiv_premium` False. A term equal to the
    issue age raises `ZeroDivisionError` unnamed (`runoff` divides by 0), and a premium term
    past the cover a `TypeError`.

  `proj_len()` refuses each through a lower-case Reference: issue age 0–15 (30 for the
  historic generation), `term_age` within the 만기 ladder to 110, `prem_period_years` in {10,
  15, 20, 25, 30} and no longer than the term, `b` in 1–6 on a 태아 point and 0 otherwise,
  면책 only at 보험나이 15 or more and never on a 태아 point, `payer_age` in the band the
  contract states, and `2**53` on the int columns.
- *Never reached* by any formula: `policy_year`, `pols_if_at`, `policy_id`,
  `acq_cost_months` (run.py alone), and the References `decl_rate`, `min_guar_rate` and
  `avg_decl_rate`.
- *The stack.*
  - Every chain is one cell a month back to `t_entry()`, with no read past `t + 1`. The only
    look-back is the ledger check's `t − 1`, and the one far read is new business's first
    year in `risk_prem_ann_pp`.
  - The prototype's cold `net_cf` runs 1,330 levels at the longest cover, 1,321 months
    issued now or 120 months on: months on the books + 10. `pols_pay` and `pols_waived` run
    + 8, `frac_open` + 4, and `check_pols_roll_fwd_resid` + 10.
  - At jplib's 205 to 240 bytes a level that is 266 to 312 KiB compiled, 3.3 to 3.9 times
    inside the 1 MiB the tests assert: no policy-year blocking by the 2× rule.
  - At uklib's widest CI factor, 3.2, it is 850 to 998 KiB. So *Decided at the review of M12*
    applies: the C step measures first, and lands before the owner's dispatched `cython_kr`
    run only at 320 KiB or less, as Medical's 312 KiB did.

*S's own defects met:*
- `Data` validates nothing.
  - Silent, with every check True: a NaN `cv_floor_ratio` on the suppressed form. Point 4's
    surrender value after 납입완료 becomes nil, its lapse claims ₩2,504.95 (the 미경과보험료,
    unearned premium, alone), and Σ `net_cf` −10,614,648.21 against −11,586,834.04.
  - Also silent: a negative sum assured; a discount rate of 1.5 (negative premiums); a NaN
    `surr_chg_cap_months`; `foetal` 0.5; and the out-of-bounds points above.
  - Unnamed raises: a blank flag, text in a flag, `invalid sex` and `invalid cv_form` (no
    point named), every rate past 1, `math` domain errors, and `liability_cycle_mths` 0.
- Checks that cannot fail on finite inputs:
  - `check_waiver_split`: `pols_if` is the sum it checks, and the residual is exactly 0 at
    every count to 1e10.
  - `check_refund_grid` compares `refund_ratio` with the same interpolation, not with the
    published figures. The 10-year node moved from 0.737 to 0.9 projects
    `refund_ratio(120) = 0.9` with every check True; the S tests hold the published values.
  - `check_equiv_premium` is an identity of its own division, failing only where no premium
    unit remains.
  - Five checks' residual floors lose a NaN (above).
  - The roll-forward and exit-total tolerances are absolute and fail from 1e8 policies.
- Two of S's choices move numbers. Both follow from the void refunding the *scheduled*
  premium.
  - On point 10, under the 5 % discount, ₩267.28 is refunded against ₩253.91 collected
    (+5.26 %).
  - On every 태아 point with the 계약자 waiver, the waived strand's voids are refunded
    premiums never paid (point 1's strand is 0.00035 at birth).
  - Both are kept in both models and recorded (§9 item 8): point 10's `claims_void` is an
    S output a T1 twin pins.
- Also kept, as [std] choices, not defects: `mort_be_factor` is not applied to the 계약자;
  the 계약자 ages at the child's anniversaries; and the ledgers ignore that a child waived
  for cancer has paid its cancer line.

*Names:* none.
- The search covered every column of the seven CSVs, case-insensitively and NFKC-folded, for
  163 terms:
  - 94 drawn by hand from `sources.md`: the twelve carriers in Hangul and Latin, with brands,
    abbreviations and URL host labels (`hanalife`, `metlife`, `samsungfire`, `nhlife`,
    `kebhana`, `casenote`); the product names and form codes (내Mom같은, 굿앤굿, 금쪽같은,
    let:play, 도담도담, 아이맘헤아림, 하나1Q, 드림, 우리아이지킴이, `Hi2607`, `Hi2204`,
    `2404.17`, `mykids_zero`);
  - 85 drawn by `names_search.py`'s rule;
  - 11 document numbers.
- The only hits are 28 of `국민`, a former bank brand, inside 국민건강보험, a public body:
  false hits.
- `provenance` cites sources by key and says "one carrier" where it needs to.

*S tests:* with a `model_point_table_sec.csv` beside the model, on a scratch copy, three tests
fail:
- `test_child_kr.py::test_inputs_live_beside_the_model`, which pins the exact set of seven
  CSVs (line 2173);
- the conventions' `test_every_csv_beside_the_model_is_actually_read[Child_KR_S]`, which
  reads S's References alone;
- `test_every_assumption_csv_carries_provenance[Child_KR_S]`, which exempts
  `model_point_table.csv` alone.

The citation-tag test skips a file without the column. `edited_model` and
`test_round_trip_is_stable` copy every `*.csv` into `tmp_path`, which does no harm, and
`test_an_input_can_be_swapped_without_touching_a_formula` writes its `half_incidence.csv`
there, not beside the shipped model. With no companion, the SEC table is the only generated
file. Its first column is `point_id`, so KR5's exemption covers it. An SEC registry entry
fails the `_S`-suffix test and, at EC, the `point_id` test until KR5's port.

*Decided,* each as the analysis recommended:
1. The pricing diagnostics (`pv_factor`, the two EPVs, `equiv_premium_mth_pp`,
   `check_equiv_premium`), an at-issue calculation no projection cell reads, are dropped at E
   with T1's exemption, as `ULSG_US_SEC` dropped its funding-premium solve; S's tests keep
   their goldens.
2. `surr_chg_cap_pp_init`, the cap fixed at issue, is required on every row in force.
3. The 2026 discount window stays S's, the first `prem_discount_mths` policy months, and
   `model-sec.md` says that a contract qualifying after issue needs a start month S does not
   have.
4. The account takes no column: it is S's closed form on today's published grid, and
   `model-sec.md` says an extract's 계약자적립액 is not read.
5. The once-only ledgers are four columns, not a `(point_id, cause)` companion.
6. A wholly waived point, `policy_count` 0, is accepted, as Endowment's is.
7. The void refund's overstatement under the discount and on the waived strand is kept in
   both models and recorded (§9 item 8).
8. SEC refuses points the contract does not issue: a 면책기간 below 보험나이 15 or on a 태아
   point, a birth month outside 1 to 6 on a 태아 point, and the issue-age, term and
   payment-term menus (§9 item 7).
9. The stack is measured at C before anything else, and blocked by policy year only past 320
   KiB.
10. The default core holds about 60 to 80 rows the core-reach test chooses; the full grid's
    722 rows take about an hour here.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3,
on scratch copies of `products/child/` under `proto/child/`. Nothing under the repository was
written. The load ran from 0.7 at S's sweep to 9 beside other analyses. Each figure is from
`timed.py` (elapsed and peak RSS) or `time.perf_counter`. The scripts are in `proto/child/`:
`s_run.py`, `make_var.py` (the variants), `depth.py`, `build_proto.py` with `sec_cells.py`
(the prototype), `splice.py`, `drop.py`, `k14.py`, `counts.py`, `sums.py`, `before_issue.py`,
`rules_probe.py`, `proto_depth.py`, `xmatters.py`, `defects.py` and `names.py`.
- **S's run.** A read takes 0.26 s. The ten points through the three reports and the 13
  checks take 19.8 s: 10,630 rows, every check True, no NaN, every frame starting at `t = 0`.
  - The sweep caches 1,065,535 values, 36,174 (point 9) to 132,275 (point 6) a point; its
    peak is 1,593 MiB, load 0.7.
  - Frames: 1,201, 1,141, 1,141, 1,201, 1,201, 1,321, 1,021, 841, 361 and 1,201 rows on
    points 1 to 10.
  - On the scratch copy `test_child_kr.py` passes 139 in 8.0 s (11.6 s wall, 665 MiB). The
    conventions' `Child_KR_S` cases pass 29 and skip 1 in 20.0 s (24.5 s wall, 1,703 MiB).
- **Cold depths,** by modelx's stack trace, each on a model just read, `T = proj_len() − 1`:

  | Head | S | The prototype |
  |---|---|---|
  | `net_cf(T)`, shipped points | `T + 7` (points 8, 10) to `T + 10`: 1,210 on point 1, 1,330 on point 6 | — |
  | `net_cf(T)`, longest cover (101, 1,321 months) | 1,330 | 1,330 issued now or 120 months on; 727 in force at 600 |
  | `pols_pay(T)`, `pols_waived(T)` | `T + 8` | `+ 8` (`+ 7` in force at 600) |
  | `pols_if(T)` | `T + 9` | — |
  | `frac_open(T, cancer)` | `T + 5` | `+ 4` at `T − 1` |
  | `check_pols_roll_fwd_resid(T)` | `T + 10` | `+ 10` |
  | `premiums(m − 1)` | `m + 8` | — |
  | `surr_chg_cap_pp()` | 10 to 13 | — |
  | `result_cf()`, every check, `epv_outgo_pp()`, cold and ascending | 11, 13 to 16, 13 to 18 | — |

- **Restatement.** Both passes at inflation 0, the opening columns read with
  `float_precision='round_trip'`.
  - *Shipped References:* S's ten points and variants 101–108, 794 rows (18 twins, 722
    derived, 54 future rows issued 1, 13 and 120 months on), 54,538,720 values: every
    `result_cf`, `result_pols` and `result_val` column, 46 state cells (both strands, the
    waiver entry, `BEF_LAPSE`, `AFT_DECR`, the rates, the four ledgers, the four covers, the
    seven benefits, the eleven claim kinds and their total) and the ten per-`t` residuals.
    Every one is bit for bit. The 12 scalar checks are True on every in-force row and twin;
    on every future row `check_surr_chg_cap` alone fails, before issue. 3,249 s, peak 491 MiB,
    load 7.6 to 5.8.
  - *The cap's formula limb binding* (`surr_chg_cap_months` 100): 13 points (1–10, 101, 104,
    105) at 21 months from 1 to 240, 299 rows and 26,558,250 values, bit for bit, the same
    check failing on the 13 future rows alone. 1,324 s, 489 MiB.
  - *pandas' default parser* in place of round-trip, points 1, 4, 6 and 10 at ten months: 48
    rows, worst 7.0e-13 on `pols_waived` (point 6 at 5, `t = 0`) and 1.6e-15 elsewhere.
    148 s.
- **Each state dropped,** over the rest of the frame, against the full row (which is S):

  | Dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | waived strand folded into the paying one | 1 | 3 / 60 / 120 / 239 | premiums and lapses +0.021 / +0.609 / +1.468 / +4.522 %; deaths −0.021 / −0.423 / −0.873 / −2.477 %; `pols_if` up to 0.03 / 0.61 / 1.30 / 3.75 % off |
  | | 5 / 6 / 3 / 10 | 239 / 120 / 120 / 300 | premiums +5.444 / +0.660 / +0.182 / +0.668 % |
  | waived strand restarted at 0 | 1 | 60 / 239 / 600 | diagnoses −0.96 / −6.28 / −6.48 %; deaths −1.03 / −6.70 / −6.82 %; `net_cf` +1.03 / +5.42 / +5.99 % |
  | ledgers restarted at 1 | 1 | 120 / 360 / 600 / 900 | diagnoses +0.096 / +0.484 / +3.229 / +28.843 %; surgery +0.105 / +0.514 / +3.438 / +31.600 %; counts unmoved |
  | | 8 / 9 | 300 / 240 | diagnoses +4.422 / +0.276 % |
  | cap re-derived at 13 months' premium, the formula limb binding | 1 / 4 / 9 | 12–83 / 36 / 36 | deaths −0.002 % at most / −0.002 % / −0.459 %; nothing at 200 |

  Drop and K14 together took 106 s and 24 s, peak 360 and 537 MiB.
- **K14,** each column read from S on a scratch table of another vintage and projected on
  today's:
  - cancer ledger, incidence doubled, point 1 at 360: 0.98788 against 0.99392; remaining
    diagnoses −0.457 %, first month ₩418.36 against ₩420.18;
  - waived strand, `payer_disab_ratio` 1.0, point 1 at 200: 0.73532 / 0.03690 against
    0.74747 / 0.02415; premiums −1.625 %;
  - the cap, `hosp_cap_factor` 0.5 under the formula limb: point 8 at 24, ₩1,033,953.93
    against ₩1,156,135.75, its first month's death claim −7.0 %; point 1 at 36, ₩1,352,336.81
    against ₩1,575,064.09, its deaths ₩1.51 lower over the frame (the cap reaches point 1's
    account only in months 74–83); point 9 at 36, deaths −0.025 %.
- **T4,** on the prototype at shipped inflation, points 1 (at 0, 3 and 120), 6 (300) and 10
  (5):
  - × 2.5: every `result_cf` column within 4.4e-15 of 2.5 times, and `result_val` bit for bit.
  - × 1e8: `check_pols_roll_fwd` False on all five (2.5e-8), and `check_exit_total` False on
    three (2.1e-7).
  - × 1e10: both False on all five; `check_net_cf` True (0.5 against its 10); the split's
    residual exactly 0.
  - 113 s.
- **Claims:** over the 10,630 committed months, non-zero kinds number 0 in 10, 1 in 4, 2 in
  14, 7 in 840, 8 in 9,714 and 9 in 48. 37 s on Python 3.13.18.
- **Before issue,** S at `t = −1` and `−13` on points 1 and 2: no raise; 25 cells return a
  value that is not 0 on point 1. On a prototype row issued 13 months on, 50 cells hold keys
  before `t_entry()`, 51 on the graded point.
- **S's defects,** 49 malformed inputs and settings on one point each, beside the three
  shipped points as a baseline (`defects.py`), as *S's own defects met*.
- **Names:** 163 terms, 7 files, 28 false hits on `국민`.

### 6.8 Pension savings (연금저축보험) — `Pension_KR_SEC` (E: L, C: M)

*Today:* the policy clock from issue. `proj_len()` is `12 proj_years()`: `n + 12k` on the
확정기간연금형 and `12 (ω − x + 1)` on the 종신연금형 (ω = 120), its last row the last month of
age ω. All nine points are new business, projected from issue: frames of 972 months (points
1, 2, 7, 8, 9), 912 (3), 660 (4), 480 (5) and 240 (6), 7,152 rows, with the 연금개시일 `n` at
300, 300, 240, 420, 360, 60, 300, 300 and 324. S has no in-force mechanism: no
`duration_inforce`, no `proj_start()`, no `*_init` column, and `pols_if_init()` returns the
literal 1.0. S is two chassis joined at `n`. The deferral runs monthly: the count three cells
a month (`pols_if`, `pols_if_at(AFT_DECR)`, `pols_if_at(BEF_LAPSE)`), the 계약자적립액 three
(`av_pp`, `av_pp_at(AFT_INT)`, `av_pp_at(AFT_PREM)`), and `lives_if`, `cum_prem_pp`,
`loan_pp` and `div_acc_pp` one each. The payout is a closed form on `pols_if(n)`, read back
from every payout month, times `max(1{guarantee}, lives_if(t) / lives_if(n))` on the life
form. The fund is an account with no survivorship release, credited at `max(공시이율,
최저보증이율)`; the 공시이율 is a step function of policy year read by the point's
`rate_scenario`. A scratch E prototype (a copy of the model folder, rewritten on the valuation
clock) restated S 287 times: 103 on the shipped points, 113 with every module on and 71 on 11
variants. Carrying the states below, it reproduced S from each restated month in every
report column and state cell to 9.1e-13, over 18.96 million values. Each state dropped
passes every S check but one, and those that reach the 연금연액 move it by 0.23 to 84 %.

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`) and `duration_mth`.
Each is S's state entering month `d`, before any month-`d` event. A switch, a 납입완료, a
draw or the 계약체결비용's end falling at the valuation date is month 0's first event.
- **On a point in the deferral** (`d ≤ n`):
  - `av_pp_init` (a): S's `av_pp(d)`, the fund at `BEF_PREM`; 0 at issue, as S's `AV(0)`.
    It is blank past the switch, where S's fund is 0 and nothing reads it. The fund rolls
    monthly, so no `_prev_anniv_init` instant is needed. Dropped on point 1 at 60, 240 or
    299, F and B fall 25.06 % and deaths and surrenders 35 to 100 %, every check True.
  - `cum_prem_pp_init` (a, with a K14 edge): S's `cum_prem_pp(d)`, basic and additional
    premiums paid. It is the base of the 100.1 % floor at `n`, and `result_pols` publishes it
    in both phases, so it is required on every point in force. It is derivable on S's points
    (level premiums), but a holiday's months come from the model-wide `holiday_start_year`:
    moved from 8 to 10, S rebuilds point 9's `cum_prem_pp(110)` ₩7,000,000 higher and its
    `av_pp(110)` 13.87 % higher. Dropped on point 6, whose floor binds, F and B fall 1.52 %.
  - `loan_pp_init` (a): S's `loan_pp(d)`, on a loan point valued after the draw
    (`12 loan_draw_year < d ≤ n`). A valuation in the draw month draws in month 0. Dropped on
    point 9 at 200 or 323, B rises 72.64 %, every check True.
  - `div_acc_pp_init` (a): S's `div_acc_pp(d)`, on a 배당 point valued at `1 ≤ d ≤ n`. It is
    the declared-dividend history added to the fund as an 증액연금 at `n`. Dropped, B falls
    2.31 % (point 9 at 200) to 5.54 % (at 323).
- **On every point in force:** `lives_if_init` (a), S's `lives_if(d)`, 1 at issue. In the
  deferral only the published column reads it. In the payout it opens the survival chain
  whose ratio runs the life form off.
- **On a point in payout** (`d > n`), each history (b, K14) in DIA's frozen-weight shape. A
  valuation at `n` strikes them in month 0 from the deferral state.
  - `annuity_amount_pp_init`, B. It was struck from F, the 공시이율 at `n`, the vintage's
    table and θ, and S rebuilds it from today's References. At a declared rate 1 % higher,
    S's B is 35.30 % (point 1), 40.66 % (4) and 43.39 % (9) higher. At 0.5 % lower it is
    14.41, 15.79 and 17.02 % lower. θ at 0.6 % takes 0.10 % off it, and the issue table
    × 0.9 takes 1.95 % (1) and 2.07 % (9).
  - `annuity_fund_net_pp_init`, the 평가액 F + dividends − loan at `n`. Unlike jplib's
    Annuity, a formula reads the fund in payout: `annuity_limit_pp(t)` reads it every payout
    month, for `result_tax` and `check_annuity_limit`.
  - `surv_to_payout_init` (a): S's `lives_if(n)`, on a life-form point valued inside the
    guarantee (`n < d < n + 12g`), where `max(1, L(t) / L(n))` reads it after the guarantee.
    Past the guarantee the ratio reads `lives_if_init`, `policy_count` being the survivors,
    so `pols_if` stays `BEF_DECR` (jplib's Annuity form). Replaced by `L(d)`, the count after
    the guarantee is 0.024 % high (point 1 at 301) and 4.38 % high (at 419).
  - `mort_table_struck`: the table B was struck on, which also runs the payout decrement, on
    a `ratchet` point valued after `n`. S re-runs the ratchet from today's tables and the
    공시이율 at `n`, which on the valuation clock lies before `t = 0`. With a revised vintage
    heavier than the issue one, S strikes `annuitant_revised` on point 9: B 2.91 % higher, and
    the in-force 4.46 % lower at 600 and 21.85 % lower at 800.
- **The basis fixed at issue** (H3, K17), as model-point columns equal to S's on every
  generated row:
  - `mort_table_issue`, the 연금사망률 filed at 가입. A point struck on the other vintage
    pays 2.97 % less (S's points 1 and 7).
  - `guar_ladder`, the 최저보증이율 ladder. It goes by 판매개시일, with two ladders side by
    side on one shelf [S13] and seven observed. On the floor scenario, [S9]'s 2.0 / 1.5 %
    ladder moves point 1's F 16.31 % and B 38.01 %. On point 6, whose 100.1 % floor binds on
    the shipped ladder, it moves F 0.37 % and B 7.73 %.
  - The charges (1.5 % for 7 years, 3 % / 0.67 %, 2 % on the 추가납입, θ 0.5 %, the 100.1 %
    ratio) are one product's published schedule. They are left model-wide (*Decided* 2).
- **The declared-rate path** (D7), (c) a companion: `decl_path_id` names the row's path in
  `decl_rate_table_sec.csv`, keyed `(decl_path_id, from_mth)`. It holds S's three scenarios
  on the valuation clock (`from_mth = 12 from_year`) and each restated or future row's copy,
  re-based by `shift_months` (`base-M125`, `hybrid-F13`), as FXWholeLife's
  `fx_path_sec.csv`. A copy holds S's rows from `d` on (one or two here), so S's file
  decides its length; the array is sized to a `read_last_mth` the References decide (M8).
  The hybrid's 3.5 % 확정이율 for five contract years [S11] travels inside the copy.
- **No column**, (d) derivable or never read:
  - the payments to date: death in the guarantee is continuation at 100 % [std];
  - the attained age: 보험나이 steps on the 계약해당일, so `age(t) = x + duration(t)`;
  - the factors and F: read only at `n`;
  - the 연금수령연차 and the tax credit: by age and by year;
  - a cohort share: nothing reads a count ratio.

*E — rebase* (R1a): 70 sites in 48 cells, by a scan of every formula against the hand list.
The 13 `range(proj_len())` loops stand.
- *Frame:* `proj_len()`, now S's frame from issue less `duration_mth_init()`, and
  `pols_if`'s `t < 0 or t >= proj_len()`.
- *Clock* (`duration_mth(t)`, `duration(t)`):
  - `policy_year`, `age` and `min_guar_rate`'s `t // 12`;
  - `lapse_rate` (3) and `mort_rate_mth`'s `t % 12`, the terminal year's
    `1 / (12 − t mod 12)`;
  - `acq_charge_rate` (`t < 84`), `maint_charge_rate`, `on_holiday` (both bounds) and
    `prem_paying`;
  - `charge_from_av_pp` (2), `surr_chg_pp`'s `t / 12.0`, `cv_pp` and `db_pp`;
  - `loan_pp` (`t > n`, `t < 180`, `t == 180`), `div_credit_pp`, `annuity_pp` (2) and
    `pols_death` (2);
  - `pols_lapse`, `pols_maturity`, `claim_expenses` and the maintenance level in
    `expenses`;
  - `commissions`' `12 <= t < prem_end`, `policy_loans`' `t != 180`, `pension_tax_rate` and
    `annuity_limit_pp`;
  - the residuals' phase tests: `av_roll_fwd`, `cv_floor`, `min_fund`, `annuity_total` (2)
    and `annuity_limit`'s `t % 12 != n % 12`.
- *Bases:* `av_pp`, `cum_prem_pp`, `div_acc_pp` and `lives_if` at `t <= 0`, and `pols_if` at
  `t == 0`, move to `t_entry()` and the opening state. Acquisition and the initial commission
  at `t == 0` move to `pols_new_biz(t)`.
- *The switch read as `t`* (R1a with R2): `min_fund_pp`'s `cum_prem_pp(n)`,
  `annuity_fund_pp`'s `av_pp(n)`, `annuity_fund_net_pp`'s `div_acc_pp(n)` and `loan_pp(n)`,
  both factors' `credit_rate(n)`, `pols_if`'s `pols_if(n)` and `lives_if(n)`,
  `check_min_fund`'s `cum_prem_pp(n)` and `check_annuity_total`'s `range(n, n + 12y)`. Each
  becomes valuation month `n − d0` on a point valued at or before the switch and a history
  column past it. The payout count is read at `max(n, t_entry)` (R2).
- *A loop over policy months:* `surr_chg_cap_pp`'s `range(12m)` reads `acq_charge_rate(s)`
  and `maint_charge_rate(s)` with `s` passed as `t`. It becomes `_pm(s)` cells, or a value
  `Data` builds.
- *Counts:* the roll-forward's `pols_if(t + 1)` holds next month's new business. Undone in
  the prototype, a row issued 13 months on fails with a residual of −1.0 at `t = 12`. It
  reads `pols_if_at(t + 1, BEF_NB)`, as do `pols_if_at(AFT_DECR)` and `pols_death` in
  payout.
- *Clock moves* (D7): `decl_rate`'s `t // 12` becomes the row's path at `t`.
  `inflation_factor`'s `(1 + π)^(t // 12)` keeps S's text and now reads the valuation clock.
- *A cycle the prototype met:* under `ratchet` the life form's frame reads the annuity
  factors (`proj_years → omega_age(mort_table_name()) → annuity_due_factor_on →
  credit_rate(n)`). A rate cell guarded by `is_active(t)` therefore recursed through
  `proj_len()` (`RecursionError`). A cell the frame reads takes the issue guard,
  `duration_mth(t) < 0`, or `end_mth()` reads ω without the ratchet (both vintages' ω is
  120).
- *Before issue,* where `is_active(t)` guards. At `t = −5`, S's `prem_paying` is True, so
  `tax_credit_pp` is ₩82,500 and `prem_to_av_pp` ₩477,500. Point 8's `surr_chg_pp` is
  ₩520,200, `annuity_year_no` is 1 and `lives_if` 1.0, and `mort_rate` reads age 39.
  `lapse_rate`, `decl_rate` and `min_guar_rate` raise an empty `max()`.

*E — inputs, counts and caps.*
- *Clocks* (D7):
  - On the valuation clock: expense inflation and the 공시이율 path (above). At the shipped
    2 %, S's expense at month 300 is 1.6406 times the row's month 0, 1.02^25, so the splice
    holds π at 0. `div_int_rate` is flat. There is no FX, index or improvement path.
  - On the policy clock: the ladder, the charges, the lapse vector by segment and year,
    mortality by 보험나이, the 해지공제액's run-off, the holiday and the loan's draw, the tax
    bands and the 연금수령연차.
- *Counts:* S's `BEF_DECR` (= `pols_if`), `BEF_LAPSE` and `AFT_DECR`, plus `BEF_NB`. That is
  one cell a month in the deferral and a closed form in payout. Acquisition (₩200,000) and
  the initial commission are charged on `pols_new_biz(t)`. S charges both per policy on
  `pols_if(0)`, so T1 holds at any count. No closing `pols_if`.
- *Caps:* one cap is written bound first: `mort_rate` (Projection line 885),
  `min(1.0, mort_be_factor() * mort_rate_base(t))`.
  - It binds in 72 months, the terminal year of the six life points.
  - M0 writes it `min(…, 1.0)`, bit for bit on 214,560 report values.
  - A blank `mort_be_factor` reads as certain death in S and stays NaN in M0's order.
- *Value first already:* `surr_chg_pp`'s `min(raw, cap)`, `loan_pp`'s `min(loan (1 + i),
  cv)`, `tax_credit_pp`'s `min` and `credit_rate`'s `max(decl, guar)`. The last loses a NaN
  guarantee: on the floor point with the first band blank, the credited rate is 0.0, every
  check True.
- *Floors bound first,* kept in S's order and tested for NaN first in SEC: `cv_pp` (1150),
  `cv_pp_net` (1160), `db_pp_net` (1180), `annuity_fund_net_pp` (1274), `surr_chg_pp`'s
  run-off (1131), `surr_chg_cap_pp` (1113), `pols_death` (1473), `pols_if`'s
  `max(guaranteed, ratio)` (1417), the life factor's `max(1{j < g}, surv)` (1325) and
  `mort_rate_law`'s age (839).
- *Uncapped:*
  - a lapse rate of 1.5 gives complex counts and a `TypeError` naming nothing; at 1.0 the
    point empties in its first year, every check True;
  - a negative table rate is caught by `check_mort_law`;
  - `loan_draw_frac` 1.5 draws ₩153.2m against a 해약환급금 of ₩102.1m in the draw month,
    which is uncapped, every check True;
  - a negative `div_rate` or `surr_chg_rate` passes (the latter puts the 해약환급금
    ₩2,250,000 above the fund at 24);
  - a credited rate below −1 goes complex.
- *Flags:* `min_fund_on`, `loan_on` and `par` are read with `bool()`.
  - A blank `loan_on` on point 1 draws ₩51.1m at 180, and the net_cf total is −₩32.94m
    against −₩66.45m, every check True. One text value in the column makes `"0"` read True,
    with the same effect.
  - A blank `par` moves the 별표 14 coefficient from 3 to 4 % (cap ₩2,091,228.72 against
    ₩1,421,988.72).
  - `div_rate()`'s `if v and not par()` reads a blank as a declared dividend, and raises "a
    dividend declared on a 무배당 contract".
- *Shares of the issued cohort:* none, so no `cohort_frac_init`.

*Splice months:*
- Point 1: 1, 11 to 13 (first anniversary), 59 to 61 (ladder 1.25 → 1.00), 83 to 85 (the
  계약체결비용 ends), 119 to 121 (ladder to 0.50, lapse 1.5 %), 239 to 241 (납입완료), 299 to
  301 (the switch), 419 to 421 (the guarantee's end), 959, 960, 965 and 971 (the terminal
  year's spread).
- Point 2 (female): 100, 300, 301, 420, 500.
- Point 3 (no gap, g = 20): 1, 239 to 241, 479 to 481, 911.
- Point 4: 239 to 241, 419 to 421, 600, 659 (its last instalment).
- Point 5: 119 to 121, 359 to 361, 479.
- Point 6 (the floor binds): 1, 12, 59 to 61, 120, 239.
- Point 7: 150, 299 to 301, 500, 971.
- Point 8 (hybrid, additional premium, front-end charge): 6, 11 to 13, 30, 48, 59 to 61 (the
  3.5 % and the charge end), 84, 239, 240, 299 to 301.
- Point 9: 95 to 97 and 119 to 121 (the holiday), 179 to 181 (the draw), 200, 263 to 265,
  323 to 325, 443 to 445 and 971.
- With every module on, also 179 to 181 (the draw) on points 1 and 3, and 180 and 181 on 4
  and 5.
- Future rows 1, 7, 13 and 25 months on.

*Variants*, each a change of S's columns or tables:
- every module on every point: loan, 배당 at 0.2 %, a 해지공제액 of 8.67 %, additional premium
  and commissions of 5 % / 2 %;
- the ratchet in the money (the revised vintage at κ 1.15);
- the loan at its cap (drawn whole at year 21; S's cap binds on no shipped or modules-on
  point);
- the 해지공제액 at its 별표 14 cap (`surr_chg_rate` 0.5);
- the certain form with a holiday;
- no guarantee;
- the floor scenario on the life form;
- the female ratchet with the floor on;
- `commencement` with g = 20;
- issue age 0 (the longest life cover), and 0 to 80 with a three-year holiday (the longest
  deferral);
- the hybrid path on the certain form.

*C:*
- *Arrays:*
  - `mort_table` becomes `[table × sex, age − first]`, ages 0 to 119, with ω an int per row
    from the anchor table, tested first, as S's reader is.
  - The law's five parameters per `(table, sex)`.
  - The lapse steps (keys 0, 1, 2, 3, 5, 10) become rows read by a loop, plus the paid-up
    and in-payment rates.
  - The paths become `[path, month]`, step-filled to a `read_last_mth` the References
    decide (M8's rule).
  - The ladder becomes `[ladder, year]` steps.
  - The pricing, expense and tax items become scalars, with `acq_charge_years`,
    `surr_chg_years`, `loan_draw_year`, `holiday_start_year` and the 연금수령 limbs as ints
    (S compares floats and calls `int()` per call).
- *Decodes:* `sex`, `payout_form` (to `is_life_form`), `mort_vintage`, `lapse_basis`, the
  path and the table keys become codes. The three flags become int64 by value.
- *Codes:*
  - Timings: `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3, then the fund's
    `BEF_PREM` 4, `AFT_PREM` 5, `AFT_INT` 6.
  - Kinds: `ANNUITY` 0, `DEATH` 1, `LAPSE` 2, `ALL` 3.
  - `mort_table_name()` returns a table code (R10, a T1 exemption).
- *Sums:*
  - `claims(t, None)`: at most two kinds are non-zero in each of 7,152 months, with every
    module off and with every module on. Left to right equals `sum` in every month, so the
    total is written left to right.
  - `check_annuity_limit_resid`'s 12 instalments, a per-`t` residual that compiles: left to
    right parts from `sum` at 249 of 379 payout anniversaries, and a Neumaier loop at none.
  - `surr_chg_cap_pp`'s 별표 14 주6 deduction: left to right parts on points 3 and 6, and
    Neumaier on none. Its loading sum parts nowhere. Both are compensated and held by
    `float.hex`.
  - On Python 3.11, whose `sum` is plain, the compensated loops part from S's `sum`
    instead (the floors under `if not SUM_COMPENSATES`).
- *Python in projection cells:*
  - pandas reads per call in `model_point`, `pricing_basis`, `expense_basis`, `tax_basis`,
    `decl_rate`, `min_guar_rate`, `lapse_rate`, `omega_age`, `mort_anchor` and
    `mort_rate_at_age`;
  - generators: three `max(k for k …)`, `surr_chg_cap_pp`'s two sums, `claims`' total and
    the limit's 12 instalments;
  - `math.exp` and two `round(·, 8)` in `mort_rate_law`, read by `check_mort_law_resid`.
    `Data` can read every one of its parameters; jplib's Annuity kept its graduated rate in
    the cell under `"python_calls"`;
  - text accessors, and cells of a text parameter (`item`, `table`);
  - no float parameter, and no keyword call outside the readers and reports.
- *Caches,* from product-spec (issue age 0 to Y − m, Y 55 to 80, `h` ≤ 3, ω 120):
  - `t`: 12 × 121 + 120 + 2 = 1,574, at issue age 0 on the life form.
  - `(t, timing)` and `(t, kind)`: one inner width, 7.
  - `(table, x)`: 2 × 121.
  - A policy month `s` to 1,452, where `_pm(s)` cells replace the loop.
- *Bounds S leaves open:*
  - issue age −1 raises `KeyError` on the table key, and 0 projects 1,452 rows;
  - `defer_gap_y` −5 annuitises at 180 while premiums run to 240 (₩352,543.80 at `n + 12`),
    every check True;
  - `k` 0 divides by zero, naming nothing;
  - `g` past ω fails the roll-forward;
  - the composite menus (k 10 / 15 / 20, g 10 / 20) are not enforced;
  - nor is a premium above 0, a non-negative `surr_chg_rate` or `div_rate`, frequencies of 12,
    `surr_chg_years ≥ 2` (1 divides by zero) or `loan_draw_frac ≤ 1`;
  - `int()` truncates.
- *Never reached* by the reports and checks: `policy_year`, `prem_freq`, `prem_int_rate`.
- *The stack:*
  - E's deepest cold chain is the survival at issue age 0: `lives_if(1451)` runs 1,457 deep
    and `net_cf` 1,460 (1,452 + 8), issued now or 120 months on.
  - At 240 bytes a level that is 342 KiB, and at Annuity's measured 220 to 226 bytes 314 to
    322 KiB: under 1 MiB by 3.0 to 3.3×, but at M12's 320 KiB landing bound. So measure at C
    first, and block the survival chain by policy year if it lies over.

*S's own defects met:*
- *Blank and text flags:* `bool()` reads a blank flag as True. A blank `loan_on` draws a
  loan, every check passing, and text in a flag column makes `"0"` True. `div_rate()` reads a
  blank as a dividend. `int(nan)` raises naming nothing.
- *Uncapped inputs and unenforced bounds:* `loan_draw_frac` above 1, a negative `div_rate` or
  `surr_chg_rate`, a negative gap, `k` 0 and `surr_chg_years` 1 all pass S's checks or raise
  without a name. `Data` validates nothing.
- *Four tautological checks:* `check_cv_floor`, `check_surr_chg_cap`, `check_min_fund` and
  `check_annuity_total`'s residual restate their own cells, so they fail only on a NaN.
  `check_annuity_total` sums `annuity_pp` past the frame.
- *Check tolerances not scaled by the count:* `check_pols_roll_fwd` fails from 10⁶ policies
  (1.12e-10 against 1e-10). `check_net_cf`, scaled by the premium, fails at 10⁶ on point 9
  (0.0039 against 6.0e-4) and 10⁸ on point 1.
- *Dividends compounding past the switch:* `div_acc_pp` compounds on after `n`, read by
  nothing: ₩5,428,967.54 at 324 on point 9 becomes ₩17,093,044.10 at 971. S's
  `annuity_freq` prices the factor while `annuity_pp` always pays B / 12, and `prem_freq` is
  read by nothing.
- *Kept, refused or recorded:*
  - No golden pins a defect, so none moves a number S's goldens fix.
  - `div_acc_pp` past `n` is kept, recorded, and compared by T2 to the switch.
  - The rest are refused in SEC alone (§9 item 7).

*Names:* none. The search covered 125 terms, 214 spellings, every cell of the nine CSVs
(3,074 cells): NFKC-folded, case-insensitive, short tokens as whole words. The terms were the
publishers, brands and products of S1 to S20 (ABL, 한화, 삼성, NH농협, 우체국, 현대해상,
교보, AIA, KDB, DB, 하나, 교보라이프플래닛), their document codes (PA474, 1772-029,
08L03014230, L42014209M, P210061, CM106N, Form 107) and the news and database hosts. The
scenario key `hybrid` describes the design and echoes [S11]'s product name.

*S tests:* with a `model_point_table_sec.csv` and a `decl_rate_table_sec.csv` beside the
model, measured on a scratch copy, three fail:
- `test_inputs_live_beside_the_model`, the exact nine CSVs;
- the conventions' `test_every_csv_beside_the_model_is_actually_read[Pension_KR_S]`;
- `test_every_assumption_csv_carries_provenance[Pension_KR_S]`: the SEC table has no
  `provenance`, as S's has none, so `PROVENANCE_EXEMPT` must name it.

A companion copying S's `provenance` passes both provenance tests: every copied cell begins
with S's tag, and the generator must prefix nothing. The `_S` suffix, `point_id`
(`idx` at EC) and the exact `INPUT_FILES` fail for an SEC entry. `alt_model_points` (four
tests) and the swap test write CSVs beside the shipped model and remove them in `finally`.
`pension_savings` is unique across libraries.

*Decided,* each as the analysis recommended:
1. The 공시이율 path moves to the valuation clock, re-based per row in
   `decl_rate_table_sec.csv`, as FXWholeLife's FX path is (D7, §9 item 4); its rows copy S's
   `provenance` (KR5).
2. The guarantee ladder and the issue vintage are the point's (§9 item 11); the charges, θ,
   the 100.1 % ratio and the loan rate stay model-wide.
3. The payout history is four columns: B, the 평가액, L(n) and the struck table.
4. `div_acc_pp` past the switch is blank on payout rows, T2 comparing it to the switch, and
   S's compounding past it is recorded (jplib's D8 form).
5. `issue_age_min` is 0, the composite's `0 ~ (Y − m)`.
6. The survival chain's compiled stack is measured at C before landing, and blocked by policy
   year if it lies over jplib's 320 KiB rule.
7. The holiday's start and the loan's draw year stay model-wide.
8. Premium and annuity frequencies other than 12 are refused.
9. The scenario key `hybrid` stays: it describes the design.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, Python 3.13.18, modelx
0.33.0, pandas 3.0.5. The load was 1.2 for S's timing, and 5 to 9 later beside other
analyses.

- *S's run:*
  - The read takes 0.23 s. The nine points through three reports and nine checks take
    6.38 s (peak 589 MiB): 7,152 rows, every check True.
  - Cache entries per point: 52,334 on the 972-month points (52,681 on point 9) and 12,852
    on point 6.
  - `test_pension_savings_kr.py`: 142 passed in 16.05 s. Pension's conventions: 29 passed
    and 1 skipped in 13.63 s.
- *S's cold depths:*
  - `net_cf(T − 1)`: 976 on points 1, 2, 7 and 8 (the survival, 972 + 4); 916 (3); 1,272
    (4: the fund, 3 × 420 + 12); 1,092 (5); 192 (6); 984 (9).
  - At issue age 0: 2,352 to 65, 2,892 to 80, and 3,000 to 80 with the holiday, on both
    forms.
  - Heads on point 1: `lives_if(971)` 978, `pols_if(300)` 906, `av_pp(300)` 905,
    `annuity_amount_pp()` 908, `div_acc_pp(300)` 308, `cum_prem_pp(300)` 302, `net_cf(0)`
    11, and point 9's `loan_pp(324)` 691.
- *E's cold depths,* one cell a month:
  - `net_cf(T − 1)`: 980 on the anchor twin; 1,460 at issue age 0, now and issued 120 on;
    1,011 at the longest deferral; 682 in force at 300 or 301.
  - `lives_if` 1,457. Beyond its chain, the count runs 6, the fund 4 and B 7; no head runs
    more than 11.
  - The ascending sweep needs `n − t_entry + 10` (310 to 1,006): `result_cf`'s annuity
    column reads the fund cold at the switch, as in S.
- *Restatement,* π at 0 in both models (largest relative difference in any report column
  or state cell):

  | Pass | Rows (twins, derived, future) | Values | Largest | Time, peak |
  |---|---|---|---|---|
  | shipped | 118 (9, 103, 6) | 6,585,131 | 9.12e-13 | 270 s, 2,176 MiB |
  | every module on | 128 (9, 113, 6) | 7,167,581 | 9.12e-13 | 327 s, 741 MiB |
  | 11 variants | 85 (11, 71, 3) | 5,210,570 | 7.65e-13 | 305 s + 23 s, 747 MiB |

  - Twins and futures match bit for bit, with zeros before issue. The largest difference is
    point 9's last row, `policy_count × L(t) / L(d)` against `pols_if(n) × L(t) / L(n)`.
  - `div_acc_pp` past the switch is set aside (relative difference 1).
  - With every module on, 44 rows are bit for bit, over 66,886 derived months.
  - An unchunked first attempt peaked at 7,457 MiB.
- *Each state dropped:*

  | State dropped | Point, d | Effect | Checks |
  |---|---|---|---|
  | `av_pp_init` | 1 at 60 / 240 / 299 | F, B −25.06 %; deaths −35 % / −100 % | all True |
  | `cum_prem_pp_init` | 6 at 12, 59; 1 at 120 | F, B −1.52 %; column only | all True |
  | `lives_if_init` | 1 at 120 / 301 / 500 | column +0.92 %; count +3.57 %; column +14.99 % | at 301 the roll-forward |
  | `surv_to_payout_init` | 1 at 301 / 419 | count after the guarantee +0.024 % / +4.38 % | all True |
  | `loan_pp_init` | 9 at 200, 323; 1 at 240 (on) | B +72.64 %, +84.26 % | all True |
  | `div_acc_pp_init` | 9 at 200 / 323; 1 at 240 (on) | B −2.31 %, −5.54 %, −3.81 % | all True |
- *K14 and H3* (above): S rebuilds B by up to 43.39 % at a declared rate 1 % higher. Under a
  heavier revised vintage, S re-strikes the table, moving the in-force 21.85 % at 800. A
  holiday or draw dated by today's pricing table moves `cum_prem_pp` by ₩7,000,000, and moves
  `loan_pp(200)` from ₩47,225,183 to 0 (B −6.47 %).
- *Faults undone in the prototype,* each passing S's checks:
  - `t % 12` in the terminal year, valued at 965: the count 31 % high at month 3;
  - the hybrid path read as from issue, valued at 30: the fund at the switch 1.22 % high;
  - the roll-forward's `pols_if(t + 1)`: −1.0 on a future row.

#### Record — M19, done 2026-12-22

Built in three commits in a worktree of its own, as KR2 and §7 ask, from 2026-12-21 to
2026-12-22, and landed by cherry-pick after `ce387d1` (plan only since its base `380ee1e`),
the hashes as landed. Started from `86ca469` (M17 landed);
rebased onto `c3ebc9a` (Term's C step, M2), where the one conflict was `kr_registry.py`'s
comment on the SEC entries; after a container restart onto `000584b` (Cancer's E step, M11,
and M3's review), keeping both sides in every shared file: the `sec_kr` job's matrix
(`cancer, pension_savings`) and its comment (Cancer's 150-minute timeout kept, Pension's
times added), krlib's `index.md` (Cancer the sixth, Pension the seventh; the expense
inflation of term life, cancer and pension savings and the 공시이율 on the valuation clock),
`kr_registry.py`'s comment, `kr_sec_support.py` (Cancer's helpers and spec, then Pension's)
and five comments of `test_model_conventions_kr.py`; and, before the final gate, onto the
tip `062abb1` (Term's C-step rework, Immediate's C step and LTC's E step, M13), keeping both
sides again in the same files: the `sec_kr` matrix (`long_term_care, pension_savings`) and
its comment (LTC's nine and fifty minutes, then Pension's), `index.md` (LTC the seventh,
Pension now the eighth), `kr_registry.py`'s comment (Immediate moved to "EC" at M16, LTC the
seventh, Pension the eighth), `kr_sec_support.py` (LTC's helpers and spec, then Pension's)
and five comments of `test_model_conventions_kr.py` (LTC's sentence, then Pension's); and
last onto `380ee1e` (WholeLife's review rework, M3), which rebased clean, the `sec_kr`
comment's WholeLife times merged beside Pension's. The work paused at the user's request
with the three commits in place and nothing uncommitted (no `WIP:` commit was needed), and
resumed on the coordinator's word, the orchestrator deciding the four questions as
recommended (*Departures* 2, 3, 4 and 6). It was rebased onto the plan-only tip `d1ee7aa`
(§4's floor rule refined), and, before the final gate, the step was checked against the six
findings of VA's E-step review (M17's review) and changed where they held: five states
`Pension_KR_S` never reaches refused by name, S's statement cells swept, the thresholds and
menu terms held at their edges, `proj_len()`'s order held by rows breaking two stretches,
the runner's carried lines held by default, and the floors checked against the refined rule
(*Departures* 18 to 23); the default run's time is read against KR6 (*Departures* 24). §4's
*Decided at M2* (each table held from its first age; every `**` read against the frame's
domains, in M22's form) binds C steps; the powers an accepted input can overflow are
carried below.

| Commit | What |
|---|---|
| `d240517` | `Pension_KR_SEC: Pension_KR_S copied, its _name changed and nothing else` |
| `93c5c85` | `Pension_KR_SEC: the E step, running in force from a valuation date` |
| `596c3c4` | `Pension_KR_SEC: the Phase 1 fingerprint, frozen at the end of the E step` |

**What exists now.**

**The model** (`products/pension_savings/Pension_KR_SEC/`), at stage `"E"`.

*Two clocks.* `t` counts months from the valuation date, and `duration_mth(t) =
duration_mth_init() + t` is the policy clock. Every contractual quantity reads it: the
attained 보험나이 and the policy year; the lapse curve's segments; the 최저보증이율 ladder;
the 계약체결비용's seven years and the 계약관리비용, paid-up from 납입완료, keyed by the policy
month (`acq_charge_rate_pm`, `maint_charge_rate_pm`, which `surr_chg_cap_pp` sums over the
premium term from issue whatever the valuation date); the premium to 납입완료 outside the
납입유예; the 해약공제액's run-off; the loan's draw; the 연금개시일, `switch_mth()` on the
valuation clock; the instalments, the 보증지급기간, the certain period's end and the frame's
end; the 연금수령한도's year and the withholding's age bands. The 공시이율 path and expense
inflation read the valuation clock (§6.8, *Decided* 1): each point reads its own path,
`decl_path_id`, in `decl_rate_table_sec.csv`.

*The count.* Through the deferral, Term's chassis: `BEF_NB` takes month `t − 1`'s
`BEF_DECR` count through its deaths and then its surrenders, `(l − l q^m)(1 − w^m)`, S's
product in its order, one cell a month back to `t_entry()`. From the 연금개시일, S's closed
form on the count at `max(switch_mth(), t_entry())`: flat to the last certain instalment,
and `max(1{guarantee}, L(t) / L_base)` times it on the 종신연금형, `L_base` from
`lives_if_base()`: the survival to the switch on a point valued at or before it, the column
`surv_to_payout_init` inside the guarantee, and `lives_if_init` past it (Annuity_JP_SEC's
form). The acquisition expense and the initial commission fall on `pols_new_biz` alone.

*The opening state*, per contract: on every row in force the survival `lives_if_init` and
the premiums paid `cum_prem_pp_init`; in the deferral the fund `av_pp_init`, the loan
`loan_pp_init` after its draw and the dividends `div_acc_pp_init` on a 배당 point; in
payment the 연금연액 `annuity_amount_pp_init`, its 평가액 `annuity_fund_net_pp_init`, the
survival to the switch inside the guarantee and the vintage the ratchet struck,
`mort_table_struck` (*Decided* 3). The basis fixed at issue is two columns, the issue
vintage `mort_table_issue` and the ladder `guar_ladder` (*Decided* 2). On a row valued after
its 연금개시일 the quantities struck there (the fund at its floor, the floor, both factors)
and the dividends are NaN (*Decided* 4).

*Floors, caps and checks.* Each floor and cap S writes bound first, and the credited
rate's `max`, which loses a NaN floor, keeps a NaN of either operand. Every check reads
`proj_len()` first; the count's and the ledger's tolerances scale by
`max(policy_count(), 1)`; the 100.1% floor's and the guaranteed instalments' checks read
from the later of the 연금개시일 and the valuation date.

*`proj_len()`* refuses, in this order: each of the five References not finite, on every
point (the four contract bounds and `roll_fwd_tol`); the four bounds not whole; an issue age
below `issue_age_min`, 0 (*Decided* 5); a 연금개시나이 outside `annuity_start_age_min` to
`annuity_start_age_max`, 55 to 80; a table the point reads (the issue table, the revised one
on a commencement or ratchet point, the struck one) whose terminal age is above
`omega_age_max`, 120, refused by `omega_age()` as it reads it; a 보증지급기간 past the
terminal age; a point past its frame; and a loan above its cap, the 해약환급금, by more than a
cent. 23 new cells, five new References (`issue_age_min`, `annuity_start_age_min`,
`annuity_start_age_max`, `omega_age_max`, and `Data`'s `future_horizon_mth`), and
`rate_scenario` renamed `decl_path_id`.

*`Data`* holds `model_point_table_sec.csv` to 22 rules (its docstring): the 33 columns a
formula reads; `point_id` once; the count; `duration_mth` whole and the horizon; the three
flags 0 or 1, so a blank or a text flag is refused (S reads it with `bool()`); the four codes;
the seven int columns whole, 0 or more, below `2**53` (§4, *Decided at the review of M1*);
the 연금개시나이 the sum of its parts; the three menus as codes; the premiums, the 추가납입's
200% cap and the contribution ceiling; the charge and the dividend rate, 0 or more, and no
dividend on a 무배당 point; the 납입유예 at most three years and inside the premium term; and
each opening-state column on the rows that hold it, blank on every other, the states S
brings no point to refused by name (the premiums paid outside the months a 납입유예 cannot
have suspended and every month since issue, to 1e-12; dividends where none is declared or a
month after issue; an annuity struck from a nil 평가액; a vintage struck other than the issue
table or `annuitant_revised`); then the joins to the lapse bases, the paths, the ladders and
the annuitant tables, the anchors among them.
Each of S's six tables and the two companions is checked before a value of it is read:
every table but the expense table as the model point table is read, the expense table at the
first expense; frequencies other than 12 refused (*Decided* 8); the mortality table's gap
named by its first missing age.

**The spec, the tables and the rest:**
- the spec in `kr_sec_support.py`'s product specs: 28 derived rows and 2 future,
  `_PENSION_STATE` (nine columns), `_PENSION_BASIS` (two), `decl_path_id` re-based per row,
  the two companions `_pension_paths` and `_pension_ladders` (each row keeping S's
  `provenance`, KR5), `exempt` (`result_pols`, `rate_scenario`) and `c4_also`;
- `model_point_table_sec.csv` (39 rows), `decl_rate_table_sec.csv` (32 rows, S's three
  scenarios and 26 re-based copies) and `guar_rate_table_sec.csv` (S's ladder under `modal`);
- `run_sec.py`, Term's runner, ASCII alone;
- `model-sec.md`, the model docstring in VA's SEC form;
- the registry entry, stage `"E"`, directly after the twin, with `INPUT_FILES`;
- the conventions' comments (`EXTRA_POINT_ASSERTIONS`, `CHECK_EXEMPTIONS`, `CLOSING_POLS_IF`,
  `OBLIGATION_POLS_IF`, `TWIN_FLOORS`, `TWIN_FRAME_ENDS`), each saying why Pension needs no
  entry;
- `pension_savings` in the `sec_kr` matrix, with its time in the job's comment;
- krlib's `index.md` (Pension "the eighth", after LTC, its row naming `Pension_KR_SEC`, the files
  table's sentence on companions that carry `provenance`) and the generated doc pages.

**The tests.** `tests/test_pension_savings_kr_sec.py`, 564 cases:
- T2: 179 splices over S's nine points and twelve variants, 30 in the core; T3: 33
  futures, 5 in the core.
- The rules (no negative argument, no read before `t_entry()`, none beyond `t + 1` but the
  연금수령한도's year), every state S reaches accepted in force, the guards outside cover,
  the block, and the core's reach.
- The clock as a closed form; the chains, cold, one cell a month at the longest deferral
  and cover; no chain cell formatting a refusal.
- T4: the roll-forward and the count entering once, the payout's closed form, scaling by
  2.5, a million contracts.
- T5: 139 malformed tables (the rules in order, each threshold one float past its edge,
  the five states S never reaches), joins, the horizon, past the frame, thirteen points
  the contract does not issue (four of them each breaking two of `proj_len()`'s stretches,
  named by the first), the References not finite or not whole, the interface's and the
  contract's edges (every menu term projected, the 15년납 among them), 84 unreadable
  tables, thirteen table edges, reads beyond a table, float keys.
- The statement cells: S's `policy_year`, `prem_freq` and `prem_int_rate`, which no report
  or check reads, and its count at `BEF_DECR` and fund at `BEF_PREM`, which no formula asks,
  swept with each S point (`STATEMENT_CELLS`), so that T2 and T3 compare them.
- NaN: twelve floors and caps; each check failing a NaN residual at either end.
- The product's facts: the two clocks; what a point in payment cannot strike again is NaN;
  inflation and the 공시이율 on the valuation clock; the premiums, the acquisition expense
  and the commissions; the contract's events on the policy clock.
- The extract, the page's unread columns, the runner (point and block, outside a library,
  the block's sum), the docstrings as RST and on the valuation clock, C4's also.
- Beside S: T6, the generator's counts, `result_pols`, the committed rows against S (at an
  inflation of 0 in both), two ladders in one block, the issue vintage, the loan at its cap,
  K14's history (what was struck read and not recomputed, each opening column by value), the
  tables read in place.
- C2's empty block.

**Departures and precisions.**

Each place the build left §6.8's note, or settled what it left open:

1. *The futures.* The note's T3 months are 1, 7, 13 and 25. The grid takes 1 and 12 on
   each of S's nine points (12 puts the anniversaries back on the valuation years, 7 adds
   nothing 1 does not), 1 on each variant, and 13 on the hybrid point, 25 on the
   every-module point and 120, the horizon, on the longest cover. The committed futures are
   the note's two, (8, 13) and (9, 25).
2. *Every module on.* The note's variant is "every module on every point"; the grid puts
   them on four points, S's 1, 3, 4 and 5 (variants 10, 19, 20, 21): the anchor, the point
   with no gap, whose 연금개시일 is 납입완료, and the two certain forms, at the draw and at
      each switch, where the loan and the dividends are netted, the note's months 179 to 181
   on 1 and 3 and 180 and 181 on 4 and 5. S's points 2 and 6 to 8 add no branch the four
   do not reach; point 9 has every module already. Decided by the orchestrator as
   recommended.
3. *No "no guarantee" variant.* `Data` holds the 보증지급기간 to the composite's menu, 10 or
   20 years, as a code to its set (product-spec), so a guarantee of 0 is a point the
      contract does not issue and is refused (MALFORMED's "a 0-year guarantee"). Decided by
   the orchestrator as recommended.
4. *The loan at its cap* is a pair of rows of its own test, not a variant of the splice: its
   cause is the model-wide pricing (*Decided* 7), the whole 해약환급금 drawn at year 21,
   which a variant cannot change for one point. Restated at 255, below its cap, and at 290,
      at it, each continues S in every cell, on the splice's tables. Decided by the
   orchestrator as recommended.
5. *The ratchet in the money* is the female ratchet variant (14) on the splice's revised
   female vintage made heavier than the issue one, κ 1.15, both its rates and its law, so
   that `check_mort_law` holds; no shipped point reads that vintage, so no shipped number
   moves but by the commissions the splice switches on.
6. *A survival of 0 at the 연금개시일.* A mortality rate of 1 below the 연금개시나이, which
   the tables admit, makes S's `lives_if(t) / lives_if(n)` divide by zero. Here the ratio is
   0, as every `L(t)` from the switch is (a NaN kept), and TABLE_EDGES holds the point
      projecting. A departure from S's arithmetic on an input S cannot run; decided by the
   orchestrator as recommended, and recorded among S's defects.
7. *The payout's ratio is evaluated with its base first,* `lives_if_base()` then
   `lives_if(t)`, so a cold `net_cf` in the frame's last month runs 1,008 deep at the
   longest cover, not the note's 1,460: the survival to the switch is cached before the
   survival's chain past it runs. The cold-depth test bounds each head by the chain it runs,
   the deferral's for the count and the flows in payment, the frame's for the survival.
8. *What is struck at the switch is NaN on a payout row,* the fund at its floor, the floor,
   both factors, and the dividends (*Decided* 4); a test holds the five NaN on every
   committed payout row and numbers on every other.
9. *`result_pols` reads the rates in cover alone*, Term's form: S's report evaluates
   `mort_rate_mth`, `lapse_rate_mth` and `credit_rate` before issue, which T3 refuses.
10. *The contract's bounds:* no `issue_age_max` (the 연금개시나이's 80 and the menus bound
    it); the 납입유예 inside the premium term (the model-wide start year 8 at most the
    납입기간), and the 계약체결비용 and the 계약관리비용 together at most 1, each a `Data`
    rule S does not have; `av_pp_init` any finite number, a 납입유예's charges running the
    fund below 0; the loan held to its cap and a cent in `proj_len()`, the cap a projected
    value `Data` cannot read.
11. *`omega_age()` refuses a terminal age above `omega_age_max` as it reads each table* the
    point reads, the struck one on a ratchet payout row among them, and `proj_len()` reads
    each first; a 보증지급기간 past the terminal age is `annuity_age_eff() + g > ω + 1`.
12. *The charge schedules* are `_pm(m)` cells, the note's first option, which the
    표준해약공제액 sums over the premium term from issue.
13. *The anchors are joined in the model point table,* as its docstring says, so a fault in
    the anchor table is refused as the table is read, not first at the frame's terminal
    age; the mortality table's gap is named by its first missing age.
14. *The splice's tables:* the commissions on and expense inflation at 0 in both models
    (the note's), and the female revised vintage heavier (5 above), on every row.
15. *The committed rows against S* are compared at an inflation of 0 in both models, S's
    expense inflation on the policy clock and this model's on the valuation clock; at the
    shipped 2% only the expenses and the flows they enter part.
16. *Names.* S's docstrings name a carrier in five places this step adapted: `surr_chg_rate`
    and `surr_chg_pp` now cite "one carrier [S7]"; the Projection and model docstrings were
    rewritten without the sentences that named it, and `check_surr_chg_cap`'s docstring
    shortened past it. The runner and the page name none.
17. *The spec's comment sizes the C step's caches* from the contract as measured: `t`
    0..1,573 (the note's count of 1,574), and the charge months 0..995, the longest premium
    term, the whole deferral from 0 to 80 with a three-year 납입유예, where the note gave
    the frame's 1,452 as an upper bound.

18. *States `Pension_KR_S` never reaches are refused by name* (M17's review, finding 1, read
    for this step). `Data` holds the premiums paid, on a row in force, between those of the
    months a 납입유예 cannot have suspended, `(P + Pa) / 12 × max(0, min(d, 12 (m + h)) − 12
    h)`, and those of every month since issue within the premium term, `(P + Pa) / 12 ×
    min(d, 12 m)`, to 1e-12 of itself: no year of the model-wide `holiday_start_year` takes
        S outside, so the premiums paid stay history inside it (the note's K14 edge); without a
    납입유예 the two meet, the schedule's own sum. It holds the dividends at 0 on a 배당
    point whose `div_rate` is 0 and on one in force one month, whose month-0 dividend S
    declares on a fund that opens at nil (`AV(0) = 0`); the annuity at 0 where its 평가액 is
    0, S's `B = F_net / adue × (1 − c)`; and the vintage struck to the issue table or
    `annuitant_revised`, the two the ratchet strikes between. Each was accepted before,
    projected with every check True but the annuity on a nil 평가액, which
    `check_annuity_limit` fails wherever an anniversary of the switch falls in the frame.
    The converse, an annuity of 0 on a 평가액 above 0, is history S reaches, under an
    annuity charge of 1 or a credited rate at the switch near −1 whose factor overflows to
    infinity, and is accepted. The edges test and the by-value test move their
    probes to states S can reach: the premiums paid at the least a 납입유예 can leave (₩38m
    on the every-module point at 100) and at the most (₩90m at 180), and the by-value
    premiums paid on the every-module point at 200, its 100.1% floor switched on, ₩95m,
    inside its range. The fund, the loan and the dividends are left to their sign and
    finiteness: a 납입유예's charges can take the fund, and with it a dividend's credit,
    below 0, and the loan is held to its cap by `proj_len()`.
19. *The statement cells are swept* (finding 2): S's `policy_year`, `prem_freq` and
    `prem_int_rate`, which no report or check reads, and `pols_if_at` at `BEF_DECR` and
    `av_pp_at` at `BEF_PREM`, which no formula of S asks, measured as the only cells and
    codes S's sweep leaves uncached on its nine points; `_sweep_s` evaluates them over each
    S point's frame, so T2 and T3 compare them.
20. *Thresholds and menu terms* (finding 3): the loan, the annuity, its 평가액 and the
    dividend rate each gain their one float below 0; the new bounds their one float past;
    the pricing table's three other rates (`prem_int_rate`, `loan_rate`, `div_int_rate`)
    refused at −1; `TABLE_EDGES` reads the ladder's floor and a loan rate one float above
    −1, a count of years at 0 and an annuity charge of 1; and the edges test projects the
    15년납, the one premium term of the menu no committed point holds, and an 8-year 전기납
    with a one-year 납입유예 from year 8, the latest start the rule admits.
21. *`proj_len()`'s order* (finding 4): four `NOT_ISSUED` rows each break two stretches
    either side of a boundary (the issue age and the 연금개시나이; the 연금개시나이 and a
    terminal age; a terminal age and the guarantee; the guarantee and the frame), each named
    by the first. The References' place is held by default too: two of `NONFINITE_CORE`'s
    cases set a bound at a value at which it refuses every point.
22. *The runner's carried lines* (finding 5): the extract's run of `run_sec.py` on the anchor
    in force 84 months, in the default run, now asserts its frame line and the state it
    carries, the survival, the premiums paid and the fund, each line whole.
23. *The floors* (finding 6 and §4 at `d1ee7aa`): the money residual's floor moves from
    1e-13 to 1e-11 of the annual premium, a tenth of `check_net_cf`'s 1e-10, beside a
    largest parting of 1.7e-17; the count's stays at 1e-11, a tenth of 1e-10, beside
    1.1e-19. The two conditions do not part, and neither check's tolerance scales with a
    month's own amounts (the premium and the count are the point's over its frame), so
    each floor is one figure for the frame.
24. *The default run stands at KR6's edge, past it at a loaded hour* (*Measured*;
    JPLIB-SEC-PLAN.md §4, *Decided at the review of the Close's second part*). On the final
    tree it took 344.9 s of CPU, 532.0 s wall, at load 6.3 to 6.6, past the five minutes;
    on the tree before the last two rules, four malformed cases fewer, 299.8 s of CPU at load
    2.9 to 3.1, within them; on `d1ee7aa` before the review's fixes, 320.4 s of CPU at load
    3.5 to 3.0; on `c3ebc9a`, 314 s wall at load 2.6 to 3.7. No run was alone: six agents
    shared the machine throughout. The hour's factor, read off a fixed workload timed
    beside the runs, the fingerprint's check, the same work each time: 42.0 and 43.0 s of
    CPU at loads 3.6 to 7.3 before the last run, 47.6 s beside it, a factor of about 1.1,
    and the default runs' 299.8 and 344.9 s differ by 1.15, inside the spread jplib measured,
    0.87 to 1.25. So the module stands at the edge: within at a quiet hour, past at a loaded
    one. Its costs are fixed ones first: the committed model's cold sweep under the
    recursion limit, 48 to 76 s, which every test on the committed model reads after; the
    splice's two models, 15 to 29 s; T6's regeneration, 10 to 21 s; the fingerprint's 39
    points, 9 to 17 s; each over frames to 1,452 months, the longest in krlib. The next cut:
    the scaling test's core (16 to 22 s) from the five core rows to the every-module point
    at 200 alone, about 12 to 17 s, dropping by default T4's scaling of the anchor in its
    deferral, a 종신연금형 row in payment inside its guarantee, a 확정기간연금형 row in
    payment and a future row, which the full grid keeps; then the every-state test's
    default months (13 to 22 s) without the deferral's anniversaries, about 6 to 10 s,
    dropping by default the states at the turns of the policy year, the ladder and the
    lapse bands. Together about a tenth of the run: the edge, not a cure. Neither is made
    at E; the C step, whose compiled tests add to the run, measures its cut with them in.

**Measured.**

On the shared 4-CPU machine (six agents beside it at the end), Python 3.13, modelx 0.33.0,
pandas 3.0.5, each heavy run its own `heavy.sh` call; wall times under the load given, CPU
times (user and system, `timed_cpu.py`), which load does not inflate, peaks the process
tree's RSS. The final tree is `380ee1e` with the three commits.

- *The conventions' Pension cases* (`test_model_conventions_kr.py -k Pension_KR`, one slot,
  on `d1ee7aa`): 66 passed, 2 skipped; 87.8 s, CPU 87.6 s, peak 1,946 MiB. On the final tree
  they run in krlib's suite below.
- *The module by default* (`-m "not cython"`), on the final tree: 298 passed, 266 skipped,
  the fingerprint test among the passed; 532.0 s wall, CPU 344.9 s, peak 3,248 MiB, load 6.3
  to 6.6, past KR6's five minutes at that hour (*Departures* 24), within its 4.5 GiB.
  On the tree before the last two rules (*Departures* 18's dividends a month on and annuity
  on a nil 평가액, four malformed cases), 294 passed, 266 skipped, 300.6 s wall, CPU 299.8
  s, peak 3,246 MiB, load 2.9 to 3.1. The slowest: the committed model's cold sweep under
  the recursion limit, about 48 s (every test on the committed model reads it after), the
  splice's two models about 15 s, the scaling test about 16 s, every state about 13 s. On
  `d1ee7aa` before the review's fixes, 281 passed, 320.4 s of CPU at load 3.5 to 3.0; on
  `c3ebc9a`, 314 s wall at load 2.6 to 3.7 (*Departures* 24).
- *The full grid* (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`), on the final tree: 564
  passed in 1,223 s wall, CPU 1,169 s, peak 3,998 MiB, load 3.1 at the end (175.8 at its
  start, the tail of the machine's 18:03 to 18:09 runaway, which the kernel ended by killing
  processes: this run's first attempt, at 38%, and the suite's first, at its start, among
  them, each re-run in its own `heavy.sh` call). On the tree before the last two rules,
  560 passed in 1,037 s, CPU 1,035 s, peak 4,000 MiB, load 3.0 to 4.2; on `c3ebc9a`, 540
  passed in 1,522 s under load to 8.1.
- *krlib's whole suite* without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`,
  `heavy.sh --big`, the final gate), on the final tree: 2,366 passed, 19 skipped, 7
  deselected (`-m "not cython"`), the conventions' Pension cases and the twins at rtol 0
  among them; 1,708 s wall, CPU 1,691 s, peak 6,976 MiB, load 3.0. Its first run, at 18:04,
  was killed by the kernel 39.5 s in, before any test ran (CPU 3.3 s), in the machine's
  runaway; this is its one full run. On `c3ebc9a`, 2,278 passed, 17 skipped, 1,574 s, peak
  7,291 MiB.
- `gen_sec_points.py --check Pension_KR_SEC` on the final tree: current.
  `gen_sec_fingerprint.py Pension_KR_SEC` froze 39 points (72.5 s, 1,497 MiB, on `c3ebc9a`);
  `--check` on the final tree: reproduced (73.6 s wall at load 6.3, CPU 47.6 s, 1,488 MiB;
  on `062abb1`, CPU 42.0 s). Neither the rebases nor the review's fixes moved a number.
- `check_sec_harness.py` on the final tree: exit 0, uslib's harness against uklib's, jplib's
  and krlib's, 149 statements compared each (77 and 69 set aside as uslib's and krlib's
  own). `test_compiled_conventions_kr.py -k job`: 6 passed, the `sec_kr` matrix listing
  `pension_savings` after `long_term_care`.
- `doccheck.py` on the final tree: 617 pages, 0 warnings or errors.
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run` and
  `gen_citation_links.py --dry-run` on the final tree: 0 files.
- *The twins against S at rtol 0 and atol 0* (`m19/twins0.py`), every cell S caches after its
  sweep and `result_cf` and `result_tax` as frames: 0 mismatches over 389,489 values on the
  nine twins (on `000584b`; the Projection space has not changed since, and the
  conventions' twin test at rtol 0 runs in the suite on the final tree).
- *The residuals' partings* (`m19/partings.py`, the full grid's 212 rows, 179 splices and 33
  futures, against their S points on the splice's tables): `check_pols_roll_fwd_resid` at
  most 1.08e-19 (point 16 restated at 659, `t = 0`), `check_net_cf_resid` at most 1.70e-17
  of the annual premium (variant 10 at 181, `t = 2`); 222 s, 965 MiB.
- *The cold depths* at the longest deferral and cover (issue age 0, 연금개시나이 80 after a
  three-year 납입유예, 1,452 months, switch at 996), issued now and 120 months on alike:
  `net_cf` 1,007 at the switch and 1,008 in the last month; the count's `BEF_NB` 1,000 at the
  switch and 1,003 in the last month; `lives_if` 1,455 in the last month (its chain 1,452);
  `av_pp` 1,000, `cum_prem_pp` 998, `loan_pp` 1,002, `div_acc_pp` 1,001 at the switch.
- *The largest month evaluated*, a sweep and C4's also on the longest point issued 120
  months on (`proj_len()` 1,572): `t = 1,573` (the death and surrender benefits of the month
  after the frame); the charge schedules to policy month 275 on that point, and to 995 on
  the longest premium term the menus admit.
- *S's statement cells*: on S's nine points swept, every cell is cached but `policy_year`,
  `prem_freq` and `prem_int_rate`, and the coded cells reach every code but `pols_if_at`'s
  `BEF_DECR` and `av_pp_at`'s `BEF_PREM` (`m19/unreached.py`).
- *Names*, on every CSV of the product (12 files, generated ones included):
  `names_search.py` with the 94 terms it draws from `sources.md`: no hits. With `--extra` and
  §6.8's 22 (ABL, 한화, 삼성, NH농협, 농협, 우체국, 현대해상, 교보, AIA, KDB, DB, 하나,
  교보라이프플래닛, 라이프플래닛, PA474, 1772-029, 08L03014230, L42014209M, P210061, CM106N,
  Form 107, hybrid), 116 terms: 18 hits, every one `hybrid`, the scenario key *Decided* 9
  keeps, in `decl_rate_table.csv`'s scenario and provenance, the SEC path ids `hybrid`,
  `hybrid-M30`, `hybrid-M61` and `hybrid-F13` and the provenance S's rows carry into them
  (KR5), and the two model point tables' scenario columns. Both runs repeated on the
  final tree's CSVs, which the review's fixes and the rebases left unchanged: the same.

**Faults.**

Each fault was injected into a fresh copy of krlib (`faults/fault.py`: the library, `tools/`
and the workflow copied to the scratch directory, one string replaced, the named tests run
there, the copy deleted), one at a time, never committed, each heavy run its own
`heavy.sh` call. 77 faults (S9 beside them is a check, not a fault): every one but S5, an
equivalent mutant, is caught by the tests named, after the four tests below were added or
sharpened, two after a miss (N4b, H15) and two as their faults were designed (D7, H22).

*Data* (light, each test on its own copy):
- D1 the survival to the switch below the survival accepted: MALFORMED "one float below the
  survival". D2 a survival below 1 on new business: MALFORMED. D3 any premium term of 5 or
  more: MALFORMED "a 7-year premium term". D4 a quarterly premium: UNREADABLE. D5 a lapse
  rate past 1: UNREADABLE "one float past 1". D6 a 공시이율 of −1: UNREADABLE. D7 the
  anchors not joined in the model point table: UNREADABLE "an item twice" (the assertion that
  the model point table refuses every table but the expense table was added as this fault
  was designed; without it the anchor's faults were refused only at the frame). D8
  `duration_mth` not whole: MALFORMED. D9 an int column's `2**53` bound: MALFORMED "a
  holiday at 2**53". D10 the horizon off by one: the horizon test.
*The frame's refusals:*
- P1 a point past its frame: the past-frame test. P2 `issue_age_min` a year late: NOT_ISSUED.
  P3 a 연금개시나이 of 80 refused: the interface's edges (core). P4 a guarantee a year past
  ω: NOT_ISSUED. P5 `omega_age_max` a year late: NOT_ISSUED. P6 the loan's cap two cents
  loose: NOT_ISSUED "a loan a float past its cap". P7 `roll_fwd_tol` at infinity unchecked:
  NONFINITE.
*Reads beyond a table:* R1 below the mortality table's first age, R2 before a path's first
  month: each the read-beyond test.
*NaN:* N1 the credited rate's floor, N2 the surrender value's floor, N3 the payout count's
  ratio, N5 the factor's guarantee: each its NAN_BOUNDS case. N4 (`min(cap, grown)`) keeps a
  NaN, so is no fault. N4b, the loan cap's NaN check removed with `min(grown, cap)` kept,
  **passed every test**: its case sent the NaN to the draw as well as to the cap, so the cap's
  own branch was never the one keeping it. The case now draws on a number and sends the NaN
  to the cap alone (`_nan_after_the_draw`); N4c, the same fault, fails it.
*The opening state and the history (K14):*
- M2 the survival reopened from the column's root, M3 the premiums paid recomputed from the
  schedule, M4 the fund opened at 0, M5 the loan rebuilt from the 해약환급금, M6 the dividends
  opened at 0, M9 the survival to the switch replaced by the survival, M10 the struck vintage
  replaced by the issue table, M30 the past-guarantee base read as 1: each the opening-state
  test. M7 the annuity restruck, M8 the 평가액 restruck: the struck-at-the-switch test. M12 the
  ladder read as `modal`: the two-ladder test. H6 the issue vintage a literal: the issue
  vintage test. H19 the generator's survival to the switch at `d`: T6.
*Clocks and events:*
- H1 the policy clock off by one: the two clocks. H2 the path read on the policy clock, H3
  inflation on the policy clock: the valuation-clock test. H7 the ladder, H9 the 납입유예, H10
  the loan's draw on the valuation clock: the events test. H4 the acquisition expense, H5 the
  initial commission on row 0's count: the acquisition test. H14 `result_pols` reading
  rates before issue: T3 (core).
*Chains, counts and checks:*
- M22 the fund two cells a month: the cold-depth test. M29 the loan uncapped: the loan-at-cap
  test. M31 a zero survival at the switch divided by: TABLE_EDGES "a mortality rate of 1
  before the switch". H13 the guaranteed instalments' check read from the switch before
  `t_entry()`: the rules test (core). H16 the count's tolerance unscaled, H17 the ledger's:
  the million test. H18 a check written `not abs(r) > tol`: the NaN-residual test.
- H15 new business on a point in force at `t = 0` **passed the roll-forward test** it was run
  against: the roll-forward holds of the count doubled. The two clocks, the acquisition test
  and T2 would each fail it, but the test of the count's algebra did not hold that the count
  enters once; it now asserts new business at `t_entry()` on a point not yet in force and
  none on one in force, and `pols_if_init()` the count in force; H15b, the same fault run
  again, fails it.
*What a payout row cannot strike again:* H22 the floor 0 rather than NaN on a payout row: the
  NaN-contract test, added as the fault was designed (before it, nothing read the floor
  there, so nothing failed).
*The runner:* H21 a word of the standing line: the extract's runner lines.
*The splice (T2, core):* S1 the lapse curve's segment read on the valuation clock, S2 the
  표준해약공제액's loading summed from `t_entry()` rather than from issue, S3 the payout's
  count read at `switch_mth()` before `t_entry()`, S4 the terminal year's spread on the
  valuation clock, S6 the dividends compounded before the month's credit, S7 the attained
  age on the valuation clock: each T2's core. S5, the certain form's last instalment tested
  on the valuation clock, passed T2 and is an equivalent mutant: a certain form's frame ends
  at its last instalment, so no month in cover reaches the branch, in S as here. S8, the
  deferral's decrements taken lapse first, `(c − c w)(1 − q)`, the same product in another
  order, passes T2's 1e-9 and fails the conventions' twins at rtol 0. S9 is a check, not a
  fault: the core's reach with the (6, 12) splice the reach test asked for, passing.
*The review's checks* (M17's review read for this step): V1 the premiums paid held to their
  most at 1e-6, V2 held to 0 alone, V3 dividends where none is declared held to a won, V4 the
  struck vintage any table: each `MALFORMED`. V5 the frame refused before the guarantee, V6
  the 연금개시나이 before the issue age: each its `NOT_ISSUED` row breaking two stretches. V7
  the policy year a year late, V8 the fund at `BEF_PREM` moved by 1e-7, V9 `prem_int_rate`
    moved by 1e-6, cells no report or check reads: each T2's core, on S's point 1 restated
  at month 1, through the statement sweep. V10 the dividends' month-one
  rule dropped, V11 the annuity on a nil 평가액 held to a won: each `MALFORMED`, by its
  one-float or month-one case.

**Carried into the C step and after.**

- *The powers an accepted input can overflow* (§4, *Decided at M2*), each a Python
  `OverflowError` at E, to take M22's form at C: `inflation_factor`'s `(1 + π)^(t // 12)`
  (π above −1, unbounded above); the 확정기간연금형 factor's `(1 + i)^(−k)` with a credited
  rate just above −1; the 종신연금형 factor's `(1 + i)^j` over the table with a large one;
  and `surr_chg_cap_pp`'s `(1 + i)^s` on `avg_decl_rate`. The law's `c^y` is held in
  `Data` (`mort_anchors`' rule 6, every age a projection reads). The monthly rates'
  `(1 + r)^(1/12)` cannot overflow.
- *The claims' total.* S's `claims(t, None)` is what `net_cf` caches; Term's C step made it
  the code `ALL`, mapped by a `twin_arg_map` (`_term_claims_total`), and added `ALL` to C4's
  kinds. Pension's spec has no `twin_arg_map` at E and `_PENSION_CODED`'s claims list the
  three kinds; the C step adds both, as Term's did.
- *The stack.* E's deepest cold chain is the survival, `lives_if(1451)` 1,455 deep at the
  longest cover; `net_cf` runs 1,007 at the switch and 1,008 in the last month (Departure
  7). *Decided* 6: measure the compiled survival chain first, and block it by policy year
  if it lies over the 320 KiB rule.
- *Caches* (the spec's comment): `t` 0..1,573, `(t, timing)` and `(t, kind)` one inner
  width of 7, the charge months 0..995, `(table, x)` 2 by 121.
- *Sums* (§6.8, *C*): `claims(t, None)` left to right; `check_annuity_limit_resid`'s twelve
  instalments and `surr_chg_cap_pp`'s 주6 deduction compensated and held by `float.hex`;
  the twins today are S's floats to the bit (389,489 cached values at rtol 0 and atol 0).
- *Text in projection cells:* the accessors of `sex`, `payout_form`, `mort_vintage`,
  `lapse_basis`, the path, the ladder and the two tables, and `mort_table_name()`, which
  returns a table (a T1 exemption at C, R10); `omega_age(table)`, `mort_anchor(table,
  item)`, `mort_rate_law(table, x)` and `mort_rate_at_age(table, x)` take a text parameter.
- *Unreachable S raises kept:* `sex()`, `payout_form()`, `mort_vintage()`,
  `lapse_basis()` and `premium_term_y()` keep S's inline raises, which `Data` makes
  unreachable; the C step may drop them with the decodes.
- *The default run's time*, at KR6's edge (*Departures* 24): the C step's compiled tests
  add to it, so the C step makes the cut *Departures* 24 names, or another its record
  measures, before it adds them.

*Landed* (`d240517`, `93c5c85`, `596c3c4`), the coordinator's checks on the branch's tip:
`gen_sec_points.py --check` current; `gen_sec_fingerprint.py --check`, "Pension_KR_SEC
reproduces its fingerprint"; `check_sec_harness.py`, exit 0; the cherry-pick met no file
the plan-only commit since its base touched.

*Decided,* on the builder's five questions, each as it recommended:
1. No "no guarantee" variant: a guarantee of 0 is off the contract's menu, and `Data`
   refuses it.
2. Every module on S's points 1, 3, 4 and 5, which reach every branch points 2, 6, 7 and 8
   would.
3. The loan at its cap a pair test of its own, the pricing that makes it bind being
   model-wide.
4. The count's ratio 0 where S's survival to the start of the annuity is 0, where S divides
   by zero, recorded among S's defects.
5. The default run stays at KR6's edge (*Departures* 24), not cut at E; the C step makes the
   cut that record names, or one it measures, before it adds its compiled tests.

### 6.9 Variable annuity (변액연금보험) — `VA_KR_SEC` (E: M, C: M)

*Today:* the policy clock from issue: `t = 0` the 계약일 and the first 기본보험료,
`age(t) = x + t // 12` on 보험나이, `proj_len() = 12 (omega_age − x)` to the table's terminal
age: 960 months on points 1 to 5, 780 (6), 864 (7), 1,020 (8), 900 (9) and 600 (10), and
1,260 at the youngest 보험나이 the contract admits, 15. The frame is two contracts joined at
`T = t_ann() = 12 (annuity_age − x)`: 240 on points 1 to 5, 120 (6, 10), 144 (7), 300 (8)
and 204 (9). Before `T` a fund per 특별계정 subaccount (two as shipped, 채권형 and 주식형)
takes the 특별계정 투입보험료 at the fixed allocation, gives up the 월공제액 and any 중도인출
pro rata on its `BEF_DEDUCT` weight, is topped up to an 80% 채권형 share by the de-risking at
`T − 36`, `T − 24` and `T − 12`, and grows at its own gross return less its own 운용보수
(0.40% / 0.60%). At `T` the account moves to the 일반계정 and buys a level annuity at the
공시이율 then, a 10-year 보증기간 owed to every contract that annuitised. All ten points are
new business: `pols_if(0) = pols_if_init()`, a column, 1.0 on every point; the funds open at
nil (`fund_pp_at(0, j, "BEF_PREM") = 0`); the premium falls at `t = 0`. S has no in-force
mechanism: no duration column, no opening fund, no annuity struck before the frame.

A scratch E prototype (S's folder copied, 56 of its `Projection` cells rewritten onto
`duration_mth(t)`, 16 new) reproduced S **bit for bit** from every restated month: 285 rows
(20 twins, 254 derived, 11 future) over S's ten points and six variants, the second pass
with every line that ships at 0 switched on and both modules on, 16.2 million cell values and
8.3 million report values, every one equal to S's by `==` and every check True. Each state
dropped still passes all eight of S's checks. Without the per-fund split, the account on a
path whose funds earn 3% and 7% runs 1.19% off within the deferral and the annuity with it;
without the strike, point 9's GMAB moves from nil to ₩9.71m per annuitant; without the
withdrawals to date a binding ten-year cap is lost and the account moves 22.7%; without the
annuitised count the guaranteed instalments fall 0.6% (point 1) to 5.2% (point 10). And S
recomputes the 연금 연액 from today's crediting table and 연금사망률, which no splice can see
(K14).

What the index leads one to expect does not arise in two places. **No return path:**
`return_scenario.csv` holds one constant annual gross return per `(scenario_id, fund_id)`,
read by `gross_return(j)` with no month, so a re-based copy per row is S's table itself; no
companion is needed, every row keeps S's `scenario_id`, and KR5's clause on a companion
copying an assumption path has nothing to apply to. **No inflation:** S's two unit
expenses are "held level with no inflation [std]", so D7 moves nothing (§9 item 4 is vacuous
here).

*E — the opening state* (D6), beyond `policy_count` (S's `pols_if(d)`, the count at the start
of month `d`) and `duration_mth`. Each is what S carries into month `d`: the close of month
`d − 1`, before any month-`d` event.
- `fund_pp_init_<j>` (a), the crux: S's `fund_pp(d − 1, j)`, the fund's value entering month
  `d` (`BEF_PREM`), a column for every fund id S's fund table holds, through
  `SecSpec.model_state` as `VA_US_SEC`'s `sa_pp_init_<i>`; blank on a fund outside the
  point's set and on new business, S's 0.0 on a row valued after `T`. The funds' sum is the
  opening account, but the split is state: the two funds pay different fees and, where the
  paths differ, earn different returns, and the de-risking leaves an 80/20 mix where the
  allocation is 50/50. Split by the allocation, as a single-account column would be, the
  account moves up to 0.0036% (point 1 at 120) and the month's 운용보수 13.7% (at 239) on S's
  shipped paths, which earn the same gross return in both funds; on a path whose bond fund
  earns 3% and equity fund 7% the account moves up to 1.19% over the deferral from 120 and
  0.91% in ten months from 230, the fees 14.2%, the annuity with the account. A
  de-risking in month 0 (216 = `T − 24`) resets the mix and hides the drop (1e-14).
- `prem_paid_pp_init` (a): the 이미 납입한 보험료 entering month `d`, S's
  `prem_paid_pp(d − 1)`, the strike of both guarantees. It equals the gross premiums paid, bit
  for bit, until a 중도인출; each withdrawal scales it by `(AV − W) / AV`, a path-dependent
  factor. Read as the gross premiums on point 9 at 133, death claims rise 3.83% and the GMAB
  base 11.1%; at 180, the GMAB claim goes from nil to ₩9,714,078.29 per annuitant, the
  annuity 33.3%, `net_cf` −24.9%. On a point that never withdraws it is derivable, and
  dropping it moves nothing.
- `wd_cum_pp_init` (a): 중도인출 to date, S's `wd_cum_pp(d − 1)`, read by the ten-year
  cumulative cap `prem_paid_gross_pp(t) − wd_cum_pp(t − 1)` while the policy month is below
  `12 × wd_cum_cap_years`. No shipped point reads it, nor `prem_paid_gross_pp`: point 9's
  first withdrawal falls at 132, after the window closes at 120. On variant V102 (a 15%
  path, 80% withdrawn a year from the first anniversary), where the cap binds at 84,
  dropping it moves the account up to 22.7% (`net_cf` +2.05% from 84); on V101, where the
  cap is read but the 10% ratio binds, nothing moves.
- The gross premiums paid to date, S's `prem_paid_gross_pp(d − 1)`, (d): S's running sum
  of a deterministic schedule (기본보험료 to `min(pay_months, T)`, 추가납입 at its ratio
  under the 200% cap). Rebuilt from the schedule it moves nothing on point 1 at 120, point
  8 at 200 or V102 at 84, so it takes SPIA's `cum_annuity_pp(k)` form, one loop keyed by
  policy month summing in S's order, rather than a column (*Decided* 3).
- The payout pair, on every row valued after `T`, blank before:
  - `annuity_ann_pp_init` (b, K14): the gross 연금 연액 struck at `T` from the account and
    the GMAB top-up at the 공시이율, 최저보증이율 and 연금사망률 then. S recomputes it from
    today's `crediting_table.csv` and `mort_table.csv`. Struck at 3.00% where the table now
    says 2.50%, it is 6.43% higher on point 1, 7.05% on point 2 and 5.65% on point 6; at
    2.00%, 5.55% to 6.88% lower; on an annuitant table 10% lighter, 2.04% to 3.59% lower;
    point 10, on the `min_guar` basis, moves only with mortality. Its K14 test carries an
    amount struck at 3.00% and asserts the instalments pay it.
  - `pols_annuitised_init` (a): S's `pols_if(T)`, the count owed each instalment inside the
    보증기간 whether the annuitant lives or not — a count beside `policy_count`, not a ratio
    to it (§9 item 13), scaled by T4 with it and at least it. A guarantee whose annuitant has
    died is `policy_count` 0 with this count 1, a state S never reaches and `Data` must
    accept. Read as `policy_count`, the annuity claims fall 0.013% from 241, 0.604% from
    300, 0.316% from 348 (point 1) and 5.21% from 200 (point 10, annuitised at 80).
  `guar_period_years` is a `Projection` Reference, so `Data` cannot tell which payout rows
  read the count: it is required on every row valued after `T` (*Decided at the review of
  M17*).
- A row valued at `T` takes the deferral set, and 연금개시 is month 0's first event at
  today's References (uklib's instant): the transfer, the GMAB top-up and the annuity are
  struck in month 0 from the opening funds and strike. Rows at `T` on all ten points'
  shapes matched bit for bit.
- (d), derivable: the 보험료총액 base and the 추가납입's room (closed forms in the policy
  month), the surrender charge (completed years), every charge window, the de-risking and
  withdrawal anniversaries, the annuity anniversaries and the 보증기간; the de-risking's
  past moves live in the fund values. No share of the issued cohort is read: lapse is
  static by policy year, with no selective or dynamic form.
- No (c): no companion. The funds are a vector the fund table sizes, but a row's width is
  its set's few funds, so they are columns (`model_state`), not a keyed file; the return
  table has no month to re-base.
- Struck at `T` and read by no cell after it: `av_ann_pp()`, `gmab_base_pp()`,
  `gmab_claim_pp()` and `annuity_fund_pp()`. On a row valued after `T` they are NaN, as
  `Annuity_JP_SEC`'s `annuity_fund_pp()` is, and T2 skips them there by name. S's
  bound-first `max(0.0, K − AV)` would turn a NaN account into a GMAB of 0.0, so SEC writes
  it value first.

*E — rebase* (R1a): 65 sites in 52 cells, besides `range(0, proj_len())` in the four reports
and eight checks, which stand.
- *Frame:* `proj_len()` (from issue) and `pols_maturity`'s `t == proj_len() − 1`.
- *Clock:* `age`, `policy_year` and `yrs_completed` on `t // 12` and `(t + 1) // 12`,
  feeding both mortality bases, the risk premium, lapse, commission and the surrender
  charge.
- *The deferral's end tested on `t`* (25 sites): `t >= t_ann()` in `prem_to_av_pp`,
  `risk_prem_pp`, `gmdb_charge_pp`, `gmab_charge_asset_pp`, `mth_deduct_pp`, `wd_pp`,
  `fund_pp_at`, `derisk_amount_pp`, `fund_pp`, `av_pp`, `bond_weight`, `inv_income_pp`,
  `mgmt_fee_pp`, `fund_expense_pp`, `db_pp`, `gmdb_claim_pp`, `surr_chg_pp`, `cv_pp`,
  `lapse_rate`, `is_annuity_month` and the four deferral residuals; `t < t_ann()` in
  `mort_rate`. And `t_ann()` read as a month of the frame: `av_ann_pp()`'s
  `av_pp(t_ann() − 1)`, `gmab_base_pp()`'s `prem_paid_pp(t_ann() − 1)`,
  `pols_annuitised()`'s `pols_if(t_ann())`, `t != t_ann()` in `av_transfer` and
  `gmab_claims`, `t == t_ann()` in `check_av_roll_fwd_resid`, `(t − t_ann()) % 12` and
  `pols_annuity_oblig`'s `t − t_ann() < 12 × guar_period_years`.
- *Premium windows:* `premium_mth_pp`, `addl_prem_pp` (the window and `paid = r P t`),
  `acq_charge_pp`, `maint_charge_in_pp`, `other_charge_pp`, `maint_charge_after_pp`,
  `gmab_prem_base_pp`'s `min(t, …)`, `gmab_charge_prem_pp` and `check_prem_alloc_resid`'s
  `t >= 12 × acq_charge_years`.
- *Anniversaries:* `wd_pp`'s `t % 12`, `t == 0`, `t < 12 × wd_start_year()` and
  `t < 12 × wd_cum_cap_years`; `derisk_amount_pp`'s `t % 12`, `t == 0` and
  `0 < t_ann() − t <= 36`.
- *Bases:* `pols_if`'s `t == 0`; `fund_pp_at`'s `BEF_PREM` at `t == 0`; `t > 0` in
  `prem_paid_pp`, `prem_paid_gross_pp`, `wd_cum_pp` and `check_av_roll_fwd_resid`'s
  opening; `wd_pp`'s `wd_cum_pp(t − 1)` and `av_transfer`'s `av_pp(t − 1)`, which reach the
  opening state on a row valued at the window's start or at `T`.
- *Counts and acquisition:* `check_pols_roll_fwd_resid`'s `pols_if(t + 1)`, which would
  count the next month's new business (onto `pols_if_at(t + 1, BEF_NB)`); `expenses`' ₩300,000
  at `t == 0`, onto `pols_new_biz(t)`.

Before issue, guarded by `is_active(t)`: S's `premium_mth_pp(−5)` charges ₩300,000,
`addl_prem_pp` another ₩300,000, `acq_charge_pp` ₩15,510 and `prem_to_av_pp` ₩573,990 (point
V101); the GMAB premium base reads ₩34.5m and its charge ₩8,625; the surrender charge 8/7 of
its level (₩948,571); `age` a year young; `lapse_rate` raises (policy year 0, an empty band)
and, at issue age 15, `mort_rate_at_age(14)` raises a `KeyError` and `risk_prem_rate(14)` an
`IndexError`; `pols_if` and `fund_pp` recurse without a base (`t == 0` only), which S itself
meets as a `RecursionError` at `annuity_age = x`. `commissions` reads `comm_rate` at a policy
year of 0 or below, which returns 0 but breaks R1; it takes the guard too.

*E — inputs, counts and caps.* Nothing moves to the valuation clock (above). The policy clock
keeps both mortality bases by attained 보험나이 (the 보험사망률 before `T`, the 연금사망률 from
it), lapse by policy year, the risk-premium scale by attained age, the surrender charge by
completed years, commission by policy year, and every charge, premium, de-risking, withdrawal
and annuity window. `crediting_table.csv`'s `dur_from` counts completed years since 연금개시
and only its `k = 0` row is read: the annuity is struck once and held level.

The counts are S's `BEF_DECR` (`pols_if`), `BEF_LAPSE` and `AFT_DECR`, plus `BEF_NB`; S's
chain is already one cell a month, `pols_if(t − 1)` first. `pols_annuity_oblig` is
`pols_annuitised()` inside the 보증기간 and `pols_if(t)` after. Acquisition (₩300,000) goes on
`pols_new_biz(t)`, maintenance on `pols_if(t)`: S's `(3,000 + 300,000) × pols_if(0)` equals
`3,000 × pols_if + 300,000 × pols_new_biz` bit for bit at counts of 1 and 2.5. Commission is
1.34% to 0.11% of the 보험료총액 a twelfth a month by policy year, with no lump at issue and
no clawback, so nothing else moves onto `pols_new_biz`.

No rate is capped: mortality and lapse are read from their tables uncapped, and the
mortality table's `q(120) = 1` lies past every frame (the last row is age 119, the annuity
factor reads to 118). Past 1 the counts go complex without a word: a lapse rate of 1.5 makes
`lapse_rate_mth(0)` `0.0883 − 0.2443j`, `pols_if(12)` `−0.499 + 1.4e-16j`, `result_cf()`
`complex128` throughout, and all eight checks True. So M0 has no `min(1.0, q)` to turn. The
caps S writes are value first already: `mth_deduct_pp`'s `min(raw, max(0.0, AV))`,
`addl_prem_pp`'s `min(r P, room)`, `surr_chg_pp`'s `min(level, cap)`, `surr_charges`'
`min(C, max(0.0, AV))`. Bound first, and so losing a NaN, are the floors, which keep S's order
under jplib M0's rule: `max(0.0, …)` outside `addl_prem_pp`, four times in `wd_pp` (the
surrender value, the residual, the cumulative room, the result), in `cv_pp`, `gmdb_claim_pp`,
`gmab_claim_pp`, `derisk_amount_pp` and inside the two caps above; `db_pp`'s
`max(AV, K)` loses a NaN strike and `credit_rate`'s `max(decl, floor)` a NaN floor. Two
residuals clamp bound first, `check_bond_floor_resid`'s `min(0.0, w − b)` and
`check_surr_chg_cap_resid`'s `max(0.0, C − Cmax)`, so neither check can fail on a NaN; SEC
writes both value first (§4, *Settled by Medical's E step*). No flag is read with `bool()`:
`gmab` is read by `int()`, so a blank raises an unnamed `ValueError`, 0.5 reads as 미보증형
and 2 as 보증형, every check passing.

*Splice months:* every event of S's points. Points 1 to 5: 1, 11 to 13 (the first
anniversary: lapse and commission years, the surrender charge's first step, taken at 11), 59
and 60 (commission ends), 83 to 85 (the GMAB premium charge stops at 84, the surrender charge
has run off at 83), 119 to 121 (납입완료: the deduction steps up, the acquisition charge and
the withdrawal window end), 203 to 205 (`T − 36`, the only de-risking that moves money on
the 50/50 sets; at `T − 24` and `T − 12` the floor `max(0.0, …)` binds), 216, 228, 239 to 241
(연금개시), 252, 348 (the last guaranteed instalment), 359 to 361 (the 보증기간 ends), 600 and
959. Point 6: 11, 12, 59 to 61 (5년납, the surrender charge at its cap over `n = 5`), 83 to 85,
96 and 108 (the window's anniversaries, `T − 36` to `T − 12`, no money moving on an 80/20
set), 119 to 121, 239 to 241, 779. Point 7: 59 to 61, 83, 84, 107 to 109 (its one
de-risking at 108), 120, 132, 143 to 145, 263 to 265, 863. Point 8: 11, 12, 84, 119 to 121,
264 (de-risking), 276, 288, 299 to 301, 419 to 421, 1,019. Point 9: 119 to 121, 131 to 133
(the first 중도인출), 143 to 145, 156, 168 (de-risking), 180, 192, 203 to 205, 323 to 325, 899.
Point 10: 59 to 61, 84, 96, 108, 119 to 121, 239 to 241, 599. Future rows issued 1, 13 and 120
months on.

Variants, each a change of S's columns or tables (the second pass): the two lines that ship
at 0, `other_charge` at 1% and `fund_expense` at 0.3%, on every variant row; V101, the anchor
with both modules on, withdrawals from the third anniversary (the ten-year cap read); V102, a
15% path, ₩1m 5년납, 80% withdrawn from the first anniversary, binding the 50% cap from 12,
the cumulative cap at 84 and the ₩5m residual from 120; V103, a −60% path on a 5년납
contract, the account exhausted at 114 and the 월공제액 capped at it for 306 months, the
withdrawal's `base <= 0` branch; V104, 추가납입 at 3.0, the 200% cap reached at 80; V105, a set
of three funds, two of them 채권형, on the `low` path; V108, the longest cover, 보험나이 15
to 80, 20년납, both modules. Two branches no accepted state reaches: `derisk`'s `risky <= 0`
with money to move, and `prem_paid_pp`'s `av_bef <= 0` under a withdrawal. Two need inputs
SEC refuses: a 채권형 fund at nil (`bond > 0`'s other side; on a 0/100 set S's own
`check_bond_floor` fails from month 0) and a partial 추가납입 month (a ratio above 2 that the
months' payments do not divide, 2.7 say, which decision 6 refuses).

*C:*
- *Arrays.* `mort_table` to `mort_rate[sex, age − 15]` and `ann_mort_rate[sex, age − 15]`,
  ages 15 to 120, sized from the table's first age (the Close's form), S raising below it;
  `lapse_table`, a band on `dur_from` 1 to 8 searched per call, to a step vector by policy
  year with its last row held; `risk_prem_table`, a band on `age_from` 15 to 70, step-filled
  over attained ages 15 to 79; `fund_table` to `alloc[set, id]`, `mgmt_fee[set, id]` and
  `is_bond[set, id]` with each set's ids and count and a per-point set number;
  `return_scenario` to `gross_return[scenario, id]`, with no month (`VA_US_SEC`'s is
  `[scenario, id, month]`); `crediting_table` to `[basis, k]` step-filled; `charge_table`'s
  eighteen lines to scalars, and `comm_rate(y)`'s `"comm_yr%d" % y` to a vector, years 1 to
  5.
- *Decodes:* `sex` to its row; `fund_set`, `scenario_id` and `crediting_basis` to numbers;
  `asset_class == "bond"` to a flag (a `"Bond"` leaves the set with no 채권형 fund: see the
  defects); `gmab` to an int flag refused unless 0 or 1.
- *Codes:* the count's `BEF_NB` 0, `BEF_DECR` 1, `BEF_LAPSE` 2, `AFT_DECR` 3 and the
  account's `BEF_PREM` 4, `BEF_DEDUCT` 5, `AFT_DEDUCT` 6, `AFT_DERISK` 7, one numbering and
  one inner width of 8, `VA_US_SEC`'s form; `DEATH` 0, `LAPSE` 1, `ANNUITY` 2, `MATURITY` 3
  and `ALL` 4 for S's `None`. At most two kinds are non-zero in any month (deaths and lapses
  before `T`, the annuity after; `MATURITY` pays 0 by construction), and S writes the total
  as a chain of `+`, so a left-to-right total is S's.
- *Sums.* S's fund aggregations are Python `sum` over generators, compensated since 3.12:
  `av_pp_at`, `av_pp`, `inv_income_pp`, `mgmt_fee_pp` and the bond totals in `fund_pp_at`,
  `derisk_amount_pp` and `bond_weight`. On two funds a sum is the plain total: none of 8,784
  differs on points 1, 9, V101, V102 and V103. On V105's three funds 219 of 1,224 differ from
  a left-to-right total (`av_pp_at` 104, `inv_income_pp` 40, `mgmt_fee_pp` 38, `av_pp` 37).
  The shipped sets hold two, but the fund table admits more, so each is a Neumaier loop held
  to S by `float.hex` on V105. `annuity_factor()` is an explicit loop already.
- *Python left in projection cells:* pandas reads per call in `fund_ids`, `fund_alloc`,
  `fund_mgmt_fee`, `fund_is_bond`, `gross_return`, `charge_rate`, `risk_prem_rate`,
  `decl_rate`, `min_guar_rate`, `mort_rate_at_age`, `ann_mort_rate_at_age` and
  `lapse_rate`; generator expressions in seven cells and a list comprehension in
  `fund_pp_at`; a list `caps` with `append` and `min(caps)` in `wd_pp`; `fund_ids()` a tuple;
  string parameters (`charge_rate(line)`, the timings and kinds); `claims(t, kind=None)`, a
  keyword default; formatted raises in `fund_pp_at` and `pols_if_at`, both on chains, and in
  `claim_pp` and `pols_decr`; `int()` in five accessors. No `math`, `round` or float
  parameter.
- *Caches,* sized from the contract: `t` 12 × (120 − 15) + 120 + 2 = 1,382; timings 8;
  kinds 5; fund ids to a `Projection` bound, `fund_id_max` (VA_US: `subaccount_id_max` 9; the
  research found menus of 5 to 51 funds), for `fund_pp(t, j)` and the 3-D
  `fund_pp_at(t, j, timing)`; attained ages 15 to 120; payout years `k` 0 to 74 (연금개시
  at 45); policy years 1 to 105; sets, scenarios and bases by count.
- *Bounds S does not enforce* (each refused in `proj_len()` through a lower-case Reference,
  or in `Data`): 가입나이 만15–70 (S raises an unnamed `IndexError` at 14 and projects an
  empty frame, every check vacuously True, at 120); 연금개시나이 45–80 (at `x` S raises a
  `RecursionError`); 납입기간 5, 7, 10, 12, 15 or 20 (at 0 S charges nothing and pays nothing,
  `net_cf` −₩598,836.73 of expenses, every check True; at 25 on a 20-year deferral it levies
  the GMAB charge and commission on ₩90m of 보험료총액 when ₩72m is paid, `net_cf`
  −₩5.29m against −₩3.15m, every check True); the minimum 거치기간, seven years, five on
  5년납; 기본보험료 above 0 and at most ₩1,000,000 per 구좌; `addl_prem_ratio` at most
  `addl_prem_cap_ratio` (*Decided* 6); `wd_ratio` in [0, 1]; a fund set holding a 채권형
  fund and meeting the ladder at issue, its allocations summing to 1.
- *Never reached* by the reports and checks on any shipped point: `charge_income`,
  `prem_charges`, `annuity_charges`, `gmdb_charges`, `gmab_charges`, `gmab_claims`,
  `prem_alloc_ratio`, `policy_id`, `prem_paid_gross_pp`, `wd_cum_pp`; `pols_if_at` at
  `BEF_DECR` and `BEF_LAPSE`, `av_pp_at` at `BEF_PREM`, `claims_from_av` but at `DEATH`; and
  `credit_rate(k)` past `k = 0`, which S's tests alone call: the spec's `c4_also`.
- *The stack.* S's fund chain runs **seven cells a month** (`fund_pp`, `fund_pp_at` at
  `AFT_DERISK`, `av_pp_at` at `AFT_DEDUCT`, `fund_pp_at` at `AFT_DEDUCT`, `av_pp_at` at
  `BEF_DEDUCT`, `fund_pp_at` at `BEF_DEDUCT` and `BEF_PREM`): a cold `net_cf(T)` runs
  `7T + 13` deep, 5,473 at the longest deferral. Read previous month first, the prototype's
  is one cell a month, 791 there, and the count, 1,267 at the longest frame, is the deepest
  chain. At about 240 bytes a level that is about 297 KiB: inside 1 MiB by 3.4×, so no
  blocking by policy year, and inside jplib's 320 KiB landing bound by 7%, close enough that
  the C step measures it before relying on it.

*S's own defects met:*
- *Unvalidated `Data`, and NaNs lost without a word* (each probe one edited cell, point 1
  but where named): a blank 표준해약공제액 rate leaves the surrender charge uncapped, point 6's
  ₩1,383,333 against ₩1,369,950, `check_surr_chg_cap` True through its bound-first residual,
  every check True; a blank `min_guar_rate` on point 10's `min_guar` basis strikes the
  annuity at 0% for 1.00% (`credit_rate`'s `max(0.0, NaN)`), Σ`net_cf` +₩176,431 against
  −₩940,986, every check True; a blank `wd_ratio` on point 9 takes no withdrawal
  (`max(0.0, min(caps))`), ₩4.02m of withdrawals gone, every check True; a blank surrender
  charge pays every surrender nil, `check_net_cf` alone failing. Blank mortality, lapse,
  risk-premium, fund-fee, return, allocation, acquisition or annuity-charge cells make NaNs
  one to four checks catch.
- *Bounds and types* (above): a blank `gmab` raises an unnamed `ValueError`; `int()`
  truncates `gmab` 0.5 to 미보증형 and an issue age of 40.6 to 40; `pols_if_init` −1 flips
  every sign with every check True; at 1e8 contracts `check_pols_roll_fwd` fails, its
  tolerance 1e-10 absolute on the count (SEC scales it by `max(policy_count(), 1)`, the
  annuitised count among the terms).
- *The fund table.* A set with no fund whose `asset_class` is exactly `"bond"` (a `"Bond"`,
  or an all-equity set) has the de-risking cancel 80% of the account three times into
  nothing: `check_av_roll_fwd` fails, the anchor's account at `T` ₩285,694 where the same
  set with a 채권형 fund at 0% keeps ₩42.85m. Allocations summing to 1.2 invest 120% of the
  premium, `check_av_roll_fwd` failing.
- *`check_bond_floor` fails on ordinary paths.* With no rebalancing a set sitting on its
  floor drifts below it whenever equity out-earns bonds by more than the 0.20% fee gap: the
  anchor's equity fund at 3.21% against 3.00% fails it (at 3.50%, from month 0), every other
  check True. S's three return paths give both funds one rate, which is why it holds as
  shipped.
- *The 추가납입 base past the cap* (S documents it): `gmab_prem_base_pp` adds `r P min(t, …)`
  uncapped, so above a ratio of 2 it outruns the premiums paid (V104: ₩110.7m at 83 against
  ₩108m paid), and the premium charge is overstated in months 80 to 83. No shipped point
  reaches it.
- *A residual that cannot fail:* the two bound-first residual clamps (above).

None of these moves a number S's goldens pin: every shipped point reads its inputs as written
and none reaches the 추가납입 cap. So none is kept in both models: each input is refused in SEC
alone (§9 item 7), but the paths that fail `check_bond_floor`, which SEC keeps as S's
(decision 8).

*Names:* none. Every cell of the eight CSVs, 1,504 cells, NFKC-normalised and case-folded, was
searched for 200 strings: the six carriers [S1]–[S11] cite and the twelve other insurers the
research note names, by legal name, brand, abbreviation (word-bounded where short: `kb`,
`kdb`, `aia`, `abl`, `dgb`, `db`, `ing`, `nh`, `ibk`) and romanization (`kyobo`, `gyobo`,
`mirae`, `hanwha`, `samsung`, …), the two banks hosting [S7] and [S8], [R10]'s news
publisher, the two legal mirrors, URL host labels (`kblife`, `kdblife`, `nkumho`, `abllife`, `kebhana`, `shinhan`,
`miraeassetlife`, `insjournal`); the eleven products, their riders, funds and options
(`VIP`, `행복드림`, `여유+`, `투자에강한`, `하모니`, `First`, `미리 보는 내 연금`, `투자의 힘`,
`미래를 보는`, `변액펀드MAP`, `가치주식형`, `글로벌MVP30`, `EMP`, the four 특약s) and every
document code (`SM-2212005-1`, `2022-05589`, `2025-06233`, `2025-06232`, `1-2312-10`,
`I40666`, `L05184361`, `Form107`, `2404`, `202004`, …), each also with its spaces,
underscores, dots and hyphens dropped. The 15 hits are none of them: `abl` inside "table"
and "variable" (7), `first` as the English "first-year" (7, word-bounded), `2312` inside a
mortality rate (1). `provenance` describes the sources as "the anchor carrier" and by key.

*S tests:* `test_the_inputs_live_beside_the_model_and_are_all_referenced` pins the exact CSV
set; no test writes a table beside the model. With a generated `model_point_table_sec.csv`
beside `VA_KR_S`, three tests fail: that one, and the conventions'
`test_every_csv_beside_the_model_is_actually_read[VA_KR_S]` and
`test_every_assumption_csv_carries_provenance[VA_KR_S]` (the citation-tag test passes,
skipping a file without the column). KR5's exemption covers the SEC table; VA has no
companion to exempt. `INPUT_FILES` for `VA_KR_SEC` is S's eight with the SEC table for
`model_point_table.csv`. `variable_annuity` is uslib's slug too (KR4).

*Decided,* each as the analysis recommended:
1. No return companion: the return table has no month, and a re-based copy would be S's own.
   KR5's clause for an assumption companion has nothing to hold here.
2. D7 moves nothing on VA: there is no inflation and no path (§9 item 4).
3. The gross premiums paid are SPIA's loop in S's order, held bit for bit to S's running sum,
   and not a column.
4. A payout row carries `annuity_ann_pp_init` and `pols_annuitised_init`, both required on
   every row valued after `T`; the four scalars struck at `T` are NaN there and T2 skips them
   by name.
5. The money residuals take a floor scaled to the balance for the default parser's ulp on an
   opening float, rather than a round-trip reader in SEC's `Data`.
6. An `addl_prem_ratio` above `addl_prem_cap_ratio` is refused in `proj_len()`.
7. The fee stack, risk-premium scale, fund fees and the 최저보증이율 ladder stay model-wide
   (K17); the struck annuity is a column.
8. `check_bond_floor` stays as S has it, its limitation recorded.
9. No depletion threshold; `Data` holds each fund value to 0 or more within a cent.
10. The count chain's stack is measured at C before relying on the estimate.

#### Measurements

On the shared 4-CPU machine, on copies in the scratch directory, with Python 3.13, modelx
0.33.0 and pandas 3.0.5, beside other analyses: the load was 1.1 for S's run and 5 to 9
after.

- *S's run.* The read takes 0.22 s, and the ten points through the four reports and eight
  checks 8.02 s: 8,964 `result_cf` rows, all 80 checks True, 46,967 (point 10) to 81,116
  (point 8) cache entries a point, 705,225 in all; 15.3 s and 992 MiB for the process. The S
  module ran 113 passed in 6.73 s (602 MiB), VA's conventions 29 passed and 1 skipped in
  11.4 s.
- *Cold depths,* by modelx's stack trace, each head on a model just read:

  | Point (`N`, `T`) | `net_cf(N−1)` | `net_cf(T)` | `av_pp(T−1)` | `pols_if(N−1)` | `prem_paid_pp(T−1)` |
  |---|---|---|---|---|---|
  | 1 to 5 (960, 240) | 966 | 1,693 | 1,685 | 964 | 247 |
  | 6 (780, 120) | 786 | 853 | 845 | 784 | 127 |
  | 7 (864, 144) | 870 | 1,021 | 1,013 | 868 | 151 |
  | 8 (1,020, 300) | 1,026 | 2,113 | 2,105 | 1,024 | 307 |
  | 9 (900, 204) | 906 | 1,441 | 1,433 | 904 | 1,004 |
  | 10 (600, 120) | 606 | 853 | 845 | 604 | 127 |
  | 보험나이 15 to 80, 20년납 (1,260, 780) | 1,266 | 5,473 | 5,465 | 1,264 | 787; 1,580 with both modules |
  | 보험나이 15 to 45 (1,260, 360) | 1,266 | 2,533 | 2,525 | 1,264 | 367 |

  `net_cf(N − 1)` is the count alone (no last month is an annuity month), `N + 6`; `net_cf(T)`
  reads the account through the annuity, `7T + 13`. `ann_surv(k)`, one cell a year, runs 43
  to 78; a cold `result_cf()`, ascending, 17. The prototype, the fund chain read previous
  month first and the count `BEF_NB`: at the longest cover `net_cf(N − 1)` 1,267,
  `pols_if(N − 1)` 1,265, `net_cf(T)` 799, `av_pp(T − 1)` 791, `prem_paid_pp(T − 1)` 794,
  `wd_cum_pp(T − 1)` 794 (1,562 through a helper cell that made it two a month, now inlined),
  the gross premiums 784; issued 120 months on, the same; the twins `N + 7` and `T + 11`;
  ascending sweeps 17, 36 where the withdrawal window is first read.
- *Restatement.* Pass 1, S's ten points as shipped: 166 rows (10 twins, 149 derived, 7
  future), 8,956,012 cell values and 4,657,640 report values, in 438.7 s at 343 MiB. Pass 2,
  S points 1, 8, 9 and 10 and V101 to V105 and V108 with the two zero lines on: 119 rows
  (10 twins, 105 derived, 4 future), 7,237,838 and 3,679,680 values, in 409.0 s at 419 MiB.
  The prototype read its table with `float_precision="round_trip"`; every value equalled
  S's and every check was True on every row. The withdrawal rows were run again, 37 rows,
  after the helper was inlined: identical. Holding every swept row to the end instead took
  pass 1 to 8.2 GB in 259 s, when the kernel killed it; S's ten points swept hold about
  80 MB each (992 MiB in all).
- *pandas' default parser,* pass 1's table read as the SEC model would read it: 53 of the 999
  opening floats come back an ulp off however the harness's writer chooses the text
  (`policy_count` 32 of 166, the funds 10 of 298, the annuity 3 of 44, the annuitised count
  8 of 44). Then 79,484 values are not S's, the worst 1.7e-13 relative (`gmdb_claim_pp`,
  `K − AV`), and the residual cells part by up to 2.99e-8 KRW (`check_charge_split_resid` on
  point 8 at 120, an account of ₩100m): 422 residual values past T2's absolute floor of
  1e-9.
- *Each state dropped,* over the rest of the frame, every check still True:

  | State dropped | Row | Effect |
  |---|---|---|
  | fund split, by the allocation | point 1 at 120 / 239 | account −0.0036% / −0.005%; 운용보수 +0.079% / +13.7% |
  | the same, bond 3% equity 7% | point 1 at 120 / 230 | account up to −1.19% / +0.91%; annuity −1.19% / +0.91% |
  | the same | V105 at 133 | account −0.011%; GMAB claim +0.040% |
  | strike, as the gross premiums | point 9 at 133 / 180 | death claims +3.83% / +35.9%; GMAB claim 0 → ₩9.71m; annuity +33.3% |
  | the same | V101 at 100; V105 at 150 | GMAB claim 0 → ₩1.91m; +111% |
  | withdrawals to date, 0 | V102 at 60 / 84 | account up to 22.7%; `net_cf` +0.74% / +2.05% |
  | the same | V101 at 48 | nothing (the ratio binds) |
  | gross premiums, from the schedule | points 1 at 120, 8 at 200, V102 at 84 | nothing |
  | gross premiums, 0 | V102 at 84 | account up to 55.8% |
  | annuitised count, as `policy_count` | point 1 at 241 / 300 / 348; point 10 at 200 | annuity −0.013% / −0.604% / −0.316%; −5.21% |

- *K14,* S re-read at other References: the 공시이율 at 3.00% (2.00%) gives the anchor's
  annuity +6.43% (−6.29%), point 2 +7.05% (−6.88%), point 6 +5.65% (−5.55%), point 10 0
  (its basis declares nil); the 연금사망률 × 0.90 gives −2.28%, −2.04%, −2.58% and −3.59%.
- *Sums:* 8,784 two-fund sums equal to a left-to-right total; V105, 219 of 1,224 not.
- *S's defects:* 32 probes, one edited cell each, 59.8 s in all; three depletion paths of 21
  (7 crash rates on three fund sets) closed on a positive residue (2.7e-14 to 2.0e-13) for
  one month, none below 0.

#### Record — M17, done 2026-12-21

Built in three commits, as KR2 and §7 ask, in a worktree of its own, from 2026-12-20 to
2026-12-21. The work paused at the user's request after a WIP commit and resumed on the
coordinator's word; the WIP was squashed into the step's second commit, the residual floors
were set by §4's refined rule (*Decided at the review of M15*), and the three commits were
rebased onto the branch's tip `0418ed4`, keeping both sides in every shared file, and landed
by fast-forward, the hashes as built.

| Commit | What |
|---|---|
| `2400e09` | `VA_KR_SEC: VA_KR_S copied, its _name changed and nothing else` |
| `3465fb3` | `VA_KR_SEC: the E step, running in force from a valuation date` |
| `c74f671` | `VA_KR_SEC: the Phase 1 fingerprint, frozen at the end of the E step` |

**What exists now.**

**The model** (`products/variable_annuity/VA_KR_SEC/`), at stage `"E"`.

*Two clocks.* `t` counts months from the valuation date, and `duration_mth(t) =
duration_mth_init() + t` is the policy clock. Every contractual quantity reads the policy
clock:
- the attained 보험나이, the policy year and `yrs_completed`;
- the premium and the 추가납입's room, keyed by the policy month (`premium_mth_pp_pm`,
  `addl_prem_pp_pm`, `prem_pp_pm`);
- the charge windows and the surrender charge's run-off;
- the de-risking, the 중도인출's anniversaries and its ten-year cumulative limit;
- the 연금개시, the instalments, the 보증기간 and the frame's end.

`in_deferral(t)` is the 연금개시 전 보험기간 on the policy clock. No input moves with the
calendar (§6.9, *Decided* 1 and 2).

*The count* is Term's chassis. `BEF_NB` takes month `t − 1`'s `BEF_DECR` count through its
deaths, its lapses and, in the frame's last month, its maturity, one cell a month back to
`t_entry()`. The acquisition expense falls on `pols_new_biz` alone.

*The opening state*, per contract:
- `fund_pp_init_<j>`, a column for each fund the fund table holds (the spec's
  `model_state`, *Decided* 9);
- `prem_paid_pp_init`, the strike;
- `wd_cum_pp_init`, the withdrawals to date;
- after the 연금개시, `annuity_ann_pp_init` and `pols_annuitised_init`, required on every
  row valued after `T`.

The gross premiums paid have no column: they are the schedule summed from issue in S's order
at `t_entry()` (*Decided* 3). The four quantities struck at the 연금개시 are NaN on a row
valued after it (*Decided* 4). Each fund reads its own previous month first, so each fund's
chain runs one cell a month.

*Floors, caps and checks.* Each of the 14 floors and caps that S writes with the bound
first keeps a NaN of either operand. Every check reads `proj_len()` first. The count's
roll-forward tolerance scales by `max(policy_count(), 1)`.

*`proj_len()`* refuses, in this order:
1. each of the 23 References when it is not finite, on every point;
2. the whole numbers and the counts of years when not whole or below 0, and the shares
   outside 0 to 1;
3. the contract's bounds, through six new lower-case References: `issue_age_min/max` (15
   and 70), `annuity_age_min/max` (45 and 80), `omega_age_max` (120) and
   `basic_prem_pp_max` (1,000,000);
4. a 연금개시 at or past `omega_age`;
5. a 추가납입 above its cap (*Decided* 6);
6. a fund set below the 채권형 ladder;
7. a point past its frame;
8. on a point that withdraws, the 중도인출's two limits outside their domains.

There are 17 new cells.

*`Data`* holds `model_point_table_sec.csv` to 20 rules:
- `point_id` and `policy_id` are required;
- each column S reads with `int()` is refused unless whole, before its `2**53` bound (§4,
  *Decided at the review of M1*): `duration_mth`, `gmab` (0 or 1), `age_at_entry`,
  `annuity_age`, `pay_term` and `wd_start_year`;
- the 납입기간's menu, and the deferral's minimum;
- the state, checked by state;
- the table's joins to the fund, return and crediting tables;
- the fund columns, checked by the funds each set holds.

`Data` checks each of S's seven tables, which it reads in place.

**The spec, the table and the rest:**
- the spec in `kr_sec_support.py`'s product specs: 15 derived rows and 2 future, `_VA_STATE`,
  `model_state=_va_funds` and `c4_also=_va_c4_also`;
- `model_point_table_sec.csv`, 27 rows;
- `run_sec.py`, Term's runner;
- `model-sec.md`;
- the registry entry, at stage `"E"`;
- the conventions' comments;
- `variable_annuity` in the `sec_kr` matrix, with its time in the job's comment;
- krlib's `index.md`, where VA is "the fifth";
- the doc pages;
- `VA_KR_SEC/__init__.py`'s model docstring, in Immediate's SEC form.

**The tests.** `tests/test_variable_annuity_kr_sec.py` has 724 cases.
- T2: 304 splices, 24 of them in the core, over S's ten points and eight variants (V101 to
  V105, V108, "split" and "equity_up"), the two charge lines S ships at 0 switched on.
- T3: 32 futures, 5 of them in the core.
- The rules, every state, the guards, the block, and the core's reach. The core's reach
  asks the futures for the contract's boundaries too.
- The clock, the cold depths and the text faults.
- T4: the count's roll-forward, the annuitised count, scaling by 2.5, and a million
  contracts.
- T5:
  - 134 malformed rows, 19 of them on the rules' order;
  - the horizon and the frame;
  - 23 points the contract does not issue;
  - 88 References not finite or out of domain;
  - the edges;
  - 61 unreadable tables and 7 table edges;
  - reads beyond the tables, and float keys.
- 10 floors and caps that keep a NaN, and the 8 checks failing on a NaN residual.
- The product's facts, the extract, the page, the runner, the docstrings and C4's also.
- `TestBesideS`:
  - T6;
  - the generator's counts;
  - `result_pols`;
  - the committed rows against S;
  - the gross premiums bit for bit;
  - K14: the annuity and the annuitised count read at revised tables, each fund read under a
    revised path, and every opening state read by value by each cell that reads it.
- C2: the fingerprint, frozen alone in `c74f671`.

**Departures and precisions.**

1. **A new cell, `in_deferral(t)`.** Each deferral-only cell reads it in place of S's
   `t >= t_ann()`.
2. **Six new References** for the contract's bounds (above).
3. **`policy_id` is required by `Data`.** S's `policy_id` cell reads it, so the page names
   three unread columns, the generator's, not Immediate's four.
4. **The fund columns.** A fund column is exactly 0 after `T`, and at least −0.01 in force.
5. **(1,959) is a committed row.** It is the frame's last month, a one-row frame.
6. **`derived_refs` are not used.** S's two zero lines are table lines, switched on through
   `SPLICE_EDITS`.
7. **V104 sets the 추가납입 at the cap, 2.0.** A ratio above the cap is refused (*Decided*
   6).
8. **`wd_cum_pp_init` is 0 where the 중도인출 is off** (rule 15).
9. **`prem_paid_pp_init` is required on every row in force.** `gmab_base_pp` reads it at
   `T`.
10. **`fund_id_max` is left to the C step.**
11. **The default run, to keep within KR6's five minutes.**
    - T2's core has 24 splices and T3's 5 futures.
    - These go on `GRIDS`: T4's two tests, the NaN-residual test (the coordinator's
      decision), the committed rows against S, the guards, the extract and the float keys.
    - These run on the full grid alone: the contract's edges projected whole, the runner's
      in-force points and its block, the cold depths on the row issued 120 months on, and
      the table cases beyond one of each kind of fault.
    - The every-state test's default months take only the deferral's anniversaries.
12. **`_verdict_before`.** The full grid found S's `check_bond_floor()` False on variant 18
    restated at 239 and 240, after the last de-risking, from months before `d`. `_compare`
    now leaves out `check_bond_floor` where S's is False and its residual passes in every
    month from `d` on. That residual is still compared month by month.
13. **The residual floors, by §4's refined rule** (*Decided at the review of M15*).
    - The money residuals (`check_net_cf_resid`, `check_av_roll_fwd_resid`,
      `check_charge_split_resid`, `check_gmdb_floor_resid`) are compared at
      `MONEY_FLOOR = 1e-13` of the 보험료총액, `prem_total_pp()`. Their checks hold them to
      `val_tol`, 1e-8 of the month's flows, the account or the death benefit. The full
      grid's largest parting is 4.2e-16 of the 보험료총액, at `check_charge_split_resid`,
      1.5e-8 won.
    - The absolute residuals (`check_pols_roll_fwd_resid` and `check_bond_floor_resid`, held
      by their checks to `roll_fwd_tol`, 1e-10; `check_surr_chg_cap_resid` and
      `check_prem_alloc_resid`, held to `val_tol`, 1e-8 won) are compared at
      `ABSOLUTE_FLOOR = 1e-11`. Their largest parting is 2.8e-17; the last three part by
      none.
    - The surrender cap's and the premium split's residuals moved from the money group to
      the absolute one, because their checks are absolute.
    - Each floor is held in one named constant.
14. **§4's ledger rules bind nothing here.** VA keeps no ledger by the year or the month. Its
    policy-month cells `prem_pp_pm(m)` are a schedule, which `prem_paid_gross_pp` sums from
    issue at `t_entry()` by design (*Decided* 3), not state. Its `Data` has no tolerance
    Reference: the allocations' sum is held to a literal 1e-9.
15. **Names.** No authored file names a company or a product. The searches found only the
    word "first" and `db_pp`.

**Measured.**

On the shared 4-CPU machine, Python 3.13, each run alone of this agent's, other agents
beside it. `scratchpad/bin/timed_cpu.py` reports wall time, the children's CPU time and the
peak resident memory.

- **The module by default** (`-m "not cython"`), on the final tree: 310 passed and 414
  skipped in 294.6 s wall, 240.8 s CPU, peak 3.9 GiB, load 4.5 to 5.0. On `a2e7773`, the
  same files before the last rebase: 248.6 s wall, 247.0 s CPU, load 2.0 to 3.1.
- **The full grid** (`KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`), on `a2e7773`: 724 passed
  in 1,229 s wall, 1,144 s CPU, peak 4.25 GiB, load 2.6 to 4.1. `a2e7773`'s VA files are
  byte for byte the final tree's, and so are the harness's shared functions; the rebase
  since added only WholeLife's spec and registry entries. An earlier full grid, at the 1e-9
  money floor, took 1,774 s and passed 724.
- **krlib's suite without the SEC modules**, run module by module (the whole suite was
  killed by the kernel beside other agents' runs, at a peak of 7.1 GiB):
  - every module passed on `6c3948a`, 2,189 passed and 24 skipped in all;
  - the conventions module: 439 passed and 15 skipped in 409.8 s, peak 6.8 GiB;
  - on the final tree: the conventions module 476 passed and 16 skipped in 719.7 s, 537.3 s CPU, peak 6.7 GiB, run with no other agent's conventions run active and 11 GB available at the start, and the compiled conventions, the
    harness, the support and conftest modules 258 passed and 9 skipped in 144.5 s.
- **The checks**, on the final tree:
  - `gen_sec_points.py --check VA_KR_SEC`: current;
  - `gen_sec_fingerprint.py --check VA_KR_SEC`: reproduces;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 37 set
    aside;
  - `gen_scaffolding.py --dry-run`: 0 files;
  - `gen_citation_links.py`: no change;
  - `doccheck.py`: 605 pages, 0 warnings or errors, in 390.1 s, peak 1.75 GiB.
- **The twins against S at rtol 0 and atol 0** (`m17/t1.py`): the ten twins at 0 mismatches, and 12 of the 17 committed rows in force or issued later bit for bit; the other five (restated at 120, 300, 133, 144 and 200) depart by an ulp, up to 2.8e-17 on a count and 7.45e-9 won on an account of 4.4e7, where the default parser reads an opening float an ulp off (§6.9, *Decided* 5), which T2's 1e-9 relative and the floors absorb.
- **The residual partings** over the full splice grid, 336 rows (`m17/gaps.py`, 784 s):
  - money, relative to the 보험료총액:
    - `check_charge_split_resid` 4.16e-16 (1.50e-8 won, `point5-d84`, `t = 111`);
    - `check_av_roll_fwd_resid` 4.14e-16 (1.49e-8 won, `point3-d121`);
    - `check_net_cf_resid` 3.1e-17;
    - `check_gmdb_floor_resid` 0;
  - absolute:
    - `check_pols_roll_fwd_resid` 2.8e-17;
    - `check_bond_floor_resid`, `check_surr_chg_cap_resid` and `check_prem_alloc_resid` 0.
- **The cold depths**, at the longest cover:
  - `net_cf` at the 연금개시: 15 beyond its chain, 795 deep at a chain of 780;
  - in the frame's last month: 9 beyond;
  - each chain head: 5 to 11 beyond;
  - all within 16.
- **The names search**, over the product's CSVs with `sources.md`'s terms and §6.9's extras:
  seven hits, all "first-year" in S's own tables; none in the generated CSV. The authored
  `.py` and `.md` files were searched by the same terms, with "first" and `db` the only
  hits.

**Faults.**

39 faults, each injected into a copy of its own of the final tree
(`m17/faults/faults.py`: the tree is hard-linked but for the file the fault edits, which is
written afresh), never into the worktree. Each was run against the tests meant to catch it,
and against the whole default run where those passed. All 39 were caught:

- *The opening state, read and not rebuilt*: each caught by T2 at the row named.
  - S1, the funds rebuilt by the allocation: `point1-d205`.
  - S2, the strike opened at nil: `point1-d84`.
  - S3, the withdrawals to date opened at nil: `point11-d37`.
  - S4, the cumulative room from nil withdrawn: the by-value test, 2,429,582 won against
    the room of 500,000.
  - S5, the gross premiums without the month's own: `point11-d37`.
  - S6, the annuity re-struck after the 연금개시: `point1-d252`.
  - S7, the annuitised count as the count in force: `point1-d252`.
  - S8, the account struck from the frame and not the funds carried: `point1-d240`.
- *A policy month passed as `t`*: each caught by T2.
  - C1, the deferral: `point1-d84`.
  - C2, the GMAB premium charge's window: `point1-d12`.
  - C3, the de-risking's anniversary: `point1-d1`.
  - C4, the withdrawal's anniversary: `point11-d37`.
  - C5, the attained age: `point1-d84`.
  - C6, the policy year: `point1-d84`.
- *The count*:
  - N1, new business at `t == 0`: T3 `point1-k1`.
  - N2, the acquisition expense on the count at `t == 0`: T2 `point1-d1`.
  - N3, the count chain based at `t == 0`: T3 `point1-k1`.
  - N4, the count's tolerance unscaled: the million test, `check_pols_roll_fwd` False on
    point 12.
- *How the model computes*:
  - H1, a fund chain of two cells a month: the cold-depth test.
  - H2, a refusal formatted in the fund chain: the text-fault test.
- *NaN*:
  - F1, the surrender value's floor bound first: the NaN test, "the account's floors and
    caps".
  - F2, the crediting rate's floor bound first: the NaN test, "the crediting rate's".
  - F3, a check written to pass a NaN: the NaN-residual test, `check_surr_chg_cap`.
- *The bounds*:
  - B1, the issue age's lower bound off by one: `NOT_ISSUED`, "an issue age of 14".
  - B2, the ladder's floor unread: `NOT_ISSUED`, "a fund set below the ladder's floor".
- *`Data`*: each caught by the malformed-row test or the unreadable-table test, at the case
  named.
  - D1, an int column accepted at a half: "an issue age at a half".
  - D2, a fund left in payment accepted: "a fund left in payment".
  - D3, an annuitised count below the count accepted: its own case.
  - D4, the deferral's minimum at five years throughout: "a deferral of 6 years on a
    10년납".
  - D5, a set without a bond fund accepted: the unreadable table's case.
  - D6, allocations held loosely to 1: "allocations short of 1".
- *The generator*: G1, a fund read at the close of month `d`, caught by T6.
- *The core*: each removal caught by the core-reach test.
  - R1, without V102 at 12, the 중도인출's three caps.
  - R2, without the issue envelope's future, the futures' boundaries.
  - R3, without V108, the floor breached.
- *The residual floors*: each a residual moved past its floor but inside its check's own
  tolerance, which the checks pass. Each caught by T2's residual pass at `point1-d1`.
  - L1, `check_av_roll_fwd_resid` 1e-4 won off in the deferral.
  - L2, `check_pols_roll_fwd_resid` 5e-11 off.
- *The runner and the page*:
  - U1, the runner printing the issue age for the attained age: it passed the runner test,
    whose default case prints the twin alone, and was caught by the default run's extract
    test, "boheom nai 40" against 47.
  - P1, the page without `source_mth`: the page test.

The targeted runs took 1.4 s to 63 s each; U1's default run took 292 s.

**Carried into the C step and after.**

- `fund_id_max`.
- The codes: the count's four timings, the four instants, the four kinds and `claims(t)`'s
  total. `_va_c4_also` already asks each of them.
- `credit_rate(k)` beyond `k = 0`, which only C4's also reaches.
- `check_bond_floor` stays S's (*Decided* 8). C4 should take `_verdict_before`'s exemption
  as the splice does.
- The full grid, at about 20 minutes locally, is the heaviest `sec_kr` leg. If a CI leg nears
  the hour, the variants' long frames are where to thin.

**Decisions asked of the orchestrator,** each with the builder's recommendation.
1. *§4's ledger rules* (*Settled by Medical's E step*, as sharpened in `d9f4c69`): recommend
   holding that they do not bind VA, which keeps no ledger by year or month: `prem_pp_pm(m)`
   is the premium schedule summed from issue by design (§6.9, *Decided* 3), and `Data` holds
   no tolerance Reference, the allocations' sum held to a fixed 1e-9.
2. *The full grid's length*, about 20 minutes here, the heaviest `sec_kr` leg: recommend
   keeping it, inside the job's hour, the variants' long frames the place to thin if a CI
   leg nears it.
3. *The departures listed above*: the `in_deferral` cell, six new bound References, the fund
   columns exactly 0 after the 연금개시, (1, 959) among the committed rows, V104 at the cap's
   2.0 rather than 3.0, and `fund_id_max` left to the C step: recommend accepting them.

*Decided,* on the builder's three questions, each as it recommended:
1. §4's ledger rules do not bind VA, which keeps no ledger by year or month; a product that
   does is held by them.
2. The full grid keeps its length; if a CI leg nears the job's hour, the variants' long
   frames are thinned first.
3. The departures stand as the record lists them.

**Review and rework.**

Built 2026-12-22, on the review `reviews/M17.md` and the coordinator's word: close findings
1 to 4, 6 and 7 in rework commits, in the *Review and rework* form of §6.1, §6.10 and §6.4,
and finding 5 as §4 decides it in `d1ee7aa`; built in a worktree of its own and landed by
fast-forward on `ad568a6`, the hashes as built. Paths below are under
`/tmp/claude-0/s/320316467262/scratchpad/` but the repository's.

M17's commits had landed by fast-forward, so the worktree, clean at `c74f671`, was brought to
`f5804ac` by `git merge --ff-only`; the tip carries §4's *A check whose tolerance scales
with a month's own amounts* (`d1ee7aa`). The commits were built there (`c322dc5`,
`99df387`, `b591d71`) and rebased as the coordinator asked, each time without a conflict,
keeping both sides in every shared file: onto `062abb1` (Immediate's C step and LTC's E
step, touching the registry, the harness, both conventions modules, the workflow and
`index.md`), as `8e600c3`, `fd5b958` and `9745d61`; onto `380ee1e` (WholeLife's review
rework: its files, the conventions' `TWIN_FLOORS` and the `sec_kr` job's comment), as
`bb4b03a`, `aa27e6d` and `a341390`, the last amended with the job's time as `5d30f75`; onto
`ef26631` (Pension's E step: its entries in the registry, the harness, the conventions'
comments, the `sec_kr` matrix and `index.md`), as `3052538`, `b45d0bf` and `4a4906e`; and
onto `ad568a6` (CI's E step: the same files, and the conventions' `TWIN_FLOORS`), as
below. In the conventions module and the workflow, the files both sides touch, the
rework's VA comments and the tip's LTC, Pension and CI ones beside them all stand. VA's
files, the test module, conftest and `tools/` are byte for byte the same on `9745d61`,
`5d30f75`, `4a4906e` and the final tree, and the harness and the registry differ between
them by the other products' entries alone, added and nothing of VA's or of the shared
functions changed (`git diff`: insertions among the products' helpers and in `SEC_SPECS`,
and one comment line each time), none of which VA's module reads (it reads `SEC_SPECS["VA_KR_SEC"]` and the
registry's paths and keys); so each VA run on those trees holds of the final tree, and the
checks, the doccheck and the suite's parts that ran were made again on it (*The gate*).

| Finding | Commit |
|---|---|
| 1, a strike and withdrawals to date `VA_KR_S` never reaches, refused by `proj_len()` | `072fa0c` |
| 2 to 6, the tests: 5 as `d1ee7aa` decides it; of 4, the two rows through the opening state came with `072fa0c` | `6ee8788` |
| 7, the conventions' comment, and the `sec_kr` job's comment on the module's time | `b032e65` |
| 7, the record | below |

No formula of `VA_KR_SEC` moves but `proj_len()`'s, which gains its last stretch, and no
committed number moves: `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check`
are clean on the final tree (*The gate*).

*How each was closed.*

- *Finding 1* (`072fa0c`). `VA_KR_S`'s strike, `prem_paid_pp(t)`, is its gross premiums
  paid, the same additions in the same order, until a 중도인출, and each withdrawal scales
  it by `(AV − W) / AV`, a factor of 1 or less (a quotient of floats `x / y` with `x ≤ y`
  rounds to 1 or less, and so does its product with the strike); its withdrawals to date
  are 0 until a 계약해당일 bears one. `proj_len()` now refuses, last, after the
  중도인출's limits, on a point in force (`duration_mth` above 0, every row `Data` asks the
  two columns of), by name:
  - a strike above the premiums paid before the valuation month: the schedule
    `prem_pp_pm(m)` summed from issue over `m < duration_mth`, as `prem_paid_gross_pp`
    sums it at `t_entry()`, the same additions in the same order;
  - a strike below them where nothing has been withdrawn, `wd_cum_pp_init` 0;
  - each by more than `1e-12` of them, relative, a literal in the formula, as `Data`'s
    allocations' sum is held to a literal `1e-9` (§6.9, *Record — M17*, departure 14):
    it admits the ulps by which pandas' default parser may read a 17-digit text back, the
    writer's "within two ulps", 4.4e-16 relative, and is no Reference an extract would
    tune;
  - withdrawals to date above 0 where none can have fallen: the first can fall at
    `12 max(wd_start_year, 1)` on the policy clock, and none from the 연금개시, so the
    point is refused unless that month is before both its valuation month and its
    연금개시.

  The order inside the stretch is the review's: the strike above, the strike below (which
  needs no withdrawal, so that it and the last never meet on one row), the withdrawals.
  Each message prints the values as the compiled model will hold them. The new lines hold
  no tuple, text or call C5 refuses at the C step (`kr_sec_support.static_faults` on the
  model: none in them). Every committed row in force passes, its margins exact: the strike
  equals the premiums on every row that never withdrew (11 to 22 and 25) and is 0.9 of
  them, 43,200,000 against 48,000,000, on rows 23 and 24 (`m17r/probe_state.py`). The
  every-state test passes on both grids (its default set and every month of every
  deferral), and now asks that some state restated there carry withdrawals at the month
  after its first 중도인출, `12 max(wd_start_year, 1) + 1`.
  - `NOT_ISSUED` gains, each refusal one float or one month past its edge: the anchor
    paid up at 120, 36,000,000 paid, with a strike one float above 36000000.000035994,
    the highest admitted, and one float below 35999999.999964006, the lowest
    (`_strike_edges`, each read back exactly by the default parser, which on the anchor
    at 84 it does not do); S point 9 at 144, withdrawing, with a strike a won above its
    48,000,000; S point 9's row at 133 moved to 132, its first 중도인출's own month; and
    S point 10 in payment at 200, the 중도인출 switched on from its tenth year, the
    120th month, its 연금개시. And two rows holding the order: the 중도인출's limits
    before the state (S point 9 at 144 under a 50% cap of 1.5, its strike above), and the
    strike before the withdrawals (S point 9 at 132, its strike above).
  - The edges test reads both strike edges, the highest on the anchor paid up and the
    lowest on it at 205, nothing withdrawn; the withdrawals' last edge, S point 10 in
    payment with its first 중도인출 at 108, the last 계약해당일 before its 연금개시; and
    the first is the committed row 23, a month after it, which every test projects. Its
    strike of 0, `Data`'s range edge, moves from the anchor at 84, which never withdrew,
    to S point 9 at 144, whose withdrawals scale it.
  - The by-value test moves its probes to states S can reach: the strike, 46,000,000,
    on S point 9 at 133, below its premiums and above its account, the death benefit's
    floor reading it; the anchor at its 연금개시 with its 중도인출 switched on and
    5,000,000 withdrawn, its strike 30,000,000 struck by the GMAB at 27,000,000; and the
    anchor at 84 withdrawing from its sixth anniversary, 25,000,000 to date, inside the
    ten-year limit of the 25,200,000 paid, the room of 500,000 the month's withdrawal.
  - The `Projection` docstring, `proj_len()`'s, `prem_paid_pp_init`'s and
    `wd_cum_pp_init`'s, and `model-sec.md`'s interface table and refusal list say so; the
    page's list, which put the 중도인출's limits before the frame, now has the code's order,
    the frame first.
- *Finding 2* (`6ee8788`). `_sweep_s`, the module's one sweep of S's points, evaluates
  `STATEMENT_CELLS` at every month of the frame in cover, `charge_income`, `prem_charges`,
  `annuity_charges`, `gmdb_charges`, `gmab_charges`, `gmab_claims`, `prem_alloc_ratio`,
  `prem_paid_gross_pp` and `wd_cum_pp`, and `STATEMENT_ARGS` there, `pols_if_at` at each
  of `VA_KR_S`'s three timings, `av_pp_at` at each instant and `claims_from_av` at each
  kind, through `_code`; so T2, T3 and the committed rows against S compare them (§6.9,
  *C*, *Never reached*, but `policy_id`, which the derived rows rename by design, and
  `credit_rate(k)` past `k = 0`, C4's also). Its docstring says so, as Immediate's does.
- *Finding 3* (`6ee8788`). Each threshold one float past, or the first float past it the
  default parser reads back:
  - `MALFORMED`, converting the far-off values: a fund one float below −0.01; the strike,
    the withdrawals to date, the annuity, the 추가납입 ratio and the 중도인출 ratio one
    float below 0 (−5e-324); an annuitised count one float below row 17's count; and
    withdrawals of one float, 5e-324, where the 중도인출 is off. 134 cases still.
  - `NOT_ISSUED`: the 기본보험료 at 1000000.0000000002, the first above 1,000,000 the
    parser reads back (1000000.0000000001 reads as 1,000,000); the 추가납입 at
    2.0000000000000004; twin 6's set, at the 80/20 rung, below a short rung raised one
    float; and the anchor under a long rung of 1, refused by the ladder, not the domain.
  - `UNREADABLE`, converting: a mortality, a lapse and a commission rate, an allocation and
    the surrender charge one float below 0; an annuity mortality rate, a lapse rate, an
    allocation, the acquisition charge and a risk rate one float past 1. New: an
    allocation one float below 0, allocations one float past their sum's tolerance
    (0.500000001 beside 0.5), and a floor of −1. 64 cases, 39 in the core.
  - `TABLE_EDGES`, new: a return, a declared rate and a floor one float above −1, each read
    and projected (the high path's 주식형 on point 5, the floor-only basis's declared rate
    on point 10, the representative basis's floor on the anchor); the allocations at their
    sum's tolerance, 0.5000000009999999 beside 0.5; the premium's three charges one float
    below 1, the acquisition charge at 0.9649999999999999. 12 cases, 6 in the core.
  - `NONFINITE_DOMAINS`: each share one float past 0 or 1. A new test,
    `test_a_reference_at_the_edge_of_its_domain_is_read` (`REFERENCE_EDGES`, 2 cases in
    the default run), reads every count of years at 0 and the target and the rungs at 0
    on the anchor and S point 9, and the target at 1 on the anchor, every check True, the
    target at 1 moving the whole account at `T − 36`.
  - The edges test projects a 7, a 12 and a 15년납 contract, on twins 5, 7 and 6.
- *Finding 4* (`6ee8788`, and the two rows of `072fa0c`). `NOT_ISSUED` gains the bounds
  before the frame (S point 10 in payment moved to 600, its frame's end, at a premium of
  1,000,001, named by the premium) and the frame before the 중도인출's limits (S point 9
  at 144 moved to 900, in payment, under a 50% cap of 1.5, named by the frame); the
  default run asks `issue_age_max` at minus infinity, at which the issue age refuses every
  point, so that the References' place before the bounds is held by default.
- *Finding 5* (`6ee8788`), as §4 decides in `d1ee7aa`. `_compare` compares the money
  residuals month by month (`_money_mismatches`), each at a tenth of its check's tolerance
  in that month of S's point, `0.1 val_tol max(1, scale)`, the scale S's own
  (`MONEY_SCALES`: `check_net_cf`'s two ledgers, `check_av_roll_fwd`'s and
  `check_charge_split`'s account, `check_gmdb_floor`'s death benefit; `_money_floor`); T4
  takes the same at the scaled count's scale. `MONEY_FLOOR` is gone; the comment above
  `RESIDUALS` states the rule and the partings. Over the full grid's 336 rows, 256,369
  months a residual (`m17r/gaps2.py`, 576 s):
  - `check_net_cf_resid`: at most 1.3e-6 of its month's floor, 1.46e-11 won against
    1.14e-5 (variant 16 at 120, S month 225); the most in won, 1.86e-9, is 8.1e-8 of its
    floor (S point 10 at 120, its 연금개시);
  - `check_av_roll_fwd_resid` and `check_charge_split_resid`: at most 3.9e-7 of theirs,
    1.49e-8 won (S point 5 at 84, months 125 and 126), the most in won 1.50e-8;
  - `check_gmdb_floor_resid`: none;
  - the absolute residuals, unchanged: `check_pols_roll_fwd_resid` 2.8e-17 against
    `ABSOLUTE_FLOOR`, the other three none.
  Each floor is over 700,000 times the largest parting, and a tenth of its check's
  tolerance, as §4 asks.
- *Finding 6* (`6ee8788`). The runner test's full grid prints point 24, S point 9 at 144,
  in place of point 12: its funds, account, strike 43,200,000 against the 48,000,000 paid,
  and withdrawals to date 4,869,839.49, each line asserted whole, and the test asserts the
  strike below the premiums and the withdrawals above 0 first.
- *Finding 7* (`b032e65`, and below). The conventions' comment over
  `EXTRA_POINT_ASSERTIONS` reads that the module holds the count and the account against
  the roll-forwards on every point, the annuitised count by its own test, and the strike
  and the funds against `VA_KR_S`, the strike within the premiums paid besides. And the
  default run's time is re-measured, per KR6 (*The gate*): the `sec_kr` job's comment
  gives the module as about seven minutes over its core and twenty-nine over its full
  grid, where it gave four and a half and twenty.
- The module's docstring and `model-sec.md`'s *Tests* name the new holds.

*Corrections to the record.*

`records/M17.md` and the plan's *Record — M17*, which this rework does not edit:
- *`proj_len()` refuses, in this order*: item 1, "each of the 23 References", reads 22 (the
  model holds 22 numeric References besides `point_id`, every one refused when not
  finite). Items 3 to 6 read: the issue age outside `issue_age_min` to `issue_age_max`; the
  연금개시나이 outside `annuity_age_min` to `annuity_age_max`; a 연금개시 at or past
  `omega_age`; the 기본보험료 above `basic_prem_pp_max`; the 추가납입 above its cap; a fund
  set below the ladder; the six new References as before. And a ninth item follows the
  eighth: on a point in force, a strike above the premiums paid, or below them with
  nothing withdrawn, and withdrawals to date where none can have fallen (finding 1).
- *The tests*: 724 cases read 745: 23 points the contract does not issue read 34, four of
  them holding `proj_len()`'s order past the References; 61 unreadable tables read 64,
  and 7 table edges 12; and two Reference edges besides. The malformed rows and the
  Reference cases stand at 134 and 88, their far-off values now one float past; the
  default run asks 28 Reference cases, 39 unreadable tables and 6 table edges, where it
  asked 27, 38 and 3.
- *Departures and precisions*, 13: the money residuals are floored month by month at a
  tenth of their check's tolerance in the month (finding 5, §4's `d1ee7aa`), not at
  `MONEY_FLOOR`, 1e-13 of the 보험료총액, whose partings measured against the 보험료총액
  stand as measured; and 11's default run is past KR6's five minutes (*The gate*).
- *Measured*, the module by default: see *The gate*; the module's default run passes five
  minutes after the rework, as the review found it at five before.
- The conventions' comment (above).
- *Carried into the C step*: `proj_len()`'s two loops over (value, name) pairs, the counts
  of years' and the shares' domains, are what C5 refuses in it, tuples holding text outside
  a refusal (`static_faults`); they are written out one Reference at a time at the C step.
  The opening state's refusals added here pass C5 as written.

*The faults.*

Each in a copy of its own of `git archive 5d30f75`, whose VA files are the final tree's, by
the review's runner with its own edits (`review/M17/faults/faults.py`, imported by
`m17r/faults/rework.py`, which sets only the base tree and the tests), hard links but for
the file the fault edits, unlinked and written afresh, never in the worktree. Each was run
against the tests meant to catch it, `-x`, by default but where named; the runs that read
the committed model swept (above 2 GB) took a slot of `heavy.sh`'s each, the rest stopped at
their first failure under 2 GB. Results in `m17r/faults/results.json`; the light runs were
made on the snapshots before each rebase too, `b591d71`'s and `9745d61`'s, alike.

- *The review's 31 missed, and O1*, which only its full grid caught, re-run as it wrote
  them: every one caught, all by the default run's tests but U2 and U3, whose runner case
  prints the 중도인출 point on the full grid (finding 6, as the review asked):
  - M1 (`annuity_charges` on the count in force), M3 (`charge_income` without the
    surrender charges), M4 (the count before lapses taken after them), M5 (the account
    released on a lapse as the surrender value) and M6 (the GMDB charges on the count at
    the month's end): T2 `point1-d1`, 21 to 27 s; M2 (`prem_alloc_ratio` over the whole
    premium): T2 `point11-d37`, the 추가납입's point, 75 s (finding 2);
  - F1, F5 to F9 and F16: `MALFORMED`'s case one float past each, a fund below a cent
    below 0, a strike, an annuitised count below the count, an annuity, a 추가납입 and a
    중도인출 below 0, and withdrawals of one float where the 중도인출 is off, 3 s each;
  - F2, F3 and F4: `NOT_ISSUED`'s 기본보험료 two floats above 1,000,000, 추가납입 one float
    above the cap and set one float below a raised rung, 4 to 7 s; F10 and F13:
    `UNREADABLE`'s allocations one float past their sum's tolerance and mortality rate one
    float below 0, 5 and 2 s; F11 and F12: `TABLE_EDGES`' return and floor one float above
    −1, 15 and 18 s; F14 and F15: the edges test's 7 and 12년납 twins, 46 and 60 s; F17:
    `NOT_ISSUED`'s rung raised to 1, refused by its domain under the fault, 6 s; F18: the
    Reference edges' counts of years at 0, 17 s (finding 3);
  - O1: the default run's `issue_age_max` at minus infinity, 2 s; O2 and O3: `NOT_ISSUED`'s
    bounds-then-frame and frame-then-limits rows, 9 s each (finding 4);
  - L2: T2 `point13-d114`, the account exhausted, 67 s; L4 and L5: T2 `point1-d1`, 22 s each
    (finding 5);
  - U2 and U3: the runner's full case, point 24's strike and withdrawals, 48 and 46 s
    (finding 6).
- *The rework's own nine*:
  - R1, the strike above the premiums refused only where nothing is withdrawn:
    `NOT_ISSUED`'s strike a won above on the 중도인출 point, 9 s;
  - R2 and R3, the strike above and below the premiums each given 1e-12 of slack: the
    strike one float above and one float below, 9 and 10 s;
  - R4, the withdrawals held to the valuation month alone, not the 연금개시: S point 10's
    first withdrawal at its 연금개시, 12 s;
  - R5, the withdrawals accepted in the first withdrawal's own month: S point 9 at 132,
    12 s;
  - R6, the premiums summed through the valuation month: the edges test, the anchor at 84
    refused, 25,500,000 counted against its strike of 25,200,000, 45 s;
  - R7, `gmab_charges` on the count at the month's end, and R9, `prem_charges` the same:
    T2 `point1-d1`, 21 s each (finding 2);
  - R8, `gmab_claims` on the count in force: an equivalent mutant, set aside. The cell is
    0 but in the 연금개시's month, where the count in force is the count annuitised, by
    `pols_annuitised()`'s definition, on every point valued at or before it; on one valued
    after it, 0 in every month. It ran the selection whole, outside a slot, to 3.9 GB for
    three minutes.

*The gate.*

On `5d30f75` and `4a4906e`, whose VA files are the final tree's, the module once more on the
latter, and on the final tree, `b032e65`, the checks, the doccheck and the suite's parts, on
the shared 4-CPU machine, Python 3.13, each run alone of this agent's but where said, other
agents' runs beside it, `free -g` and the conventions rule checked first, the heavy runs in
`heavy.sh`'s slots (`scratchpad/bin/timed_cpu.py`: elapsed, the children's CPU time, peak
resident memory, the 1-minute load at start and end; logs in `m17r/gate/`). At 18:03 another
agent's process spawned over a thousand subprocesses and the kernel killed processes for
memory, a doccheck and a timing run of this rework's among them; the coordinator stopped it,
and both were run again.

- *The module by default*, `-m "not cython"`, on `4a4906e`: 328 passed and 417
  skipped (M17's 310 and 414; the 18 more are `NOT_ISSUED`'s 11, the Reference edges' 2,
  `TABLE_EDGES`' 3 more in the core, `UNREADABLE`'s and `NONFINITE_DOMAINS`' one more
  each) in 345.4 s wall, 317.1 s CPU, peak 4,201 MiB, load 4.3 to 4.0. On `5d30f75`, paired
  with M17's module as landed, `062abb1`'s, run just before it the same way: 322.4 s wall,
  322.1 s CPU, 4,211 MiB, load 3.2 to 3.0, against 337.2 s wall (the runaway's tail at its
  start, load 162 to 5), 288.7 s CPU and 3,895 MiB; the rework adds about 30 s of CPU, a
  tenth, and 316 MiB. Two earlier runs of the same tests took 399.9 s wall and CPU at load
  1.9 to 2.0 on `b591d71`, before the rebases, and 612.6 s wall and 375.4 s CPU at load
  2.9 to 6.4 on `9745d61`, this rework's light faults beside it: the machine's CPU time
  moves by a fifth from run to run, so the tenth is read on the pair alone.
- *The full grid*, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on `5d30f75`: 745 passed (724 and the same
  21 more) in 1,726.4 s wall, 1,538.0 s CPU, peak 4,416 MiB, load 6.1 to 3.9, against the
  review's 1,535 s wall and 1,526 s CPU: the full grid's CPU moves by 1%, the 336 splices
  comparing the statement cells and the money floors month by month at that cost.
- *The conventions' `VA_KR` cases*, both models, one slot, on `5d30f75`: 66 passed and 2
  skipped (`test_net_cf_is_income_positive` on each, no notes-orientation companion cells,
  as at M17), 127.0 s, 114.4 s CPU, 2,413 MiB.
- *The compiled conventions*, `test_compiled_conventions_kr.py`, on `5d30f75`: 47 passed
  and 6 deselected as compiled (the tip's Immediate C step adds its cases), 15.8 s, 473
  MiB; and on the final tree within the suite's first part (below).
- *The checks*, on the final tree: `gen_sec_points.py --check VA_KR_SEC`, "the generated
  files are current", 10.0 s, 535 MiB; `gen_sec_fingerprint.py --check VA_KR_SEC`,
  "reproduces its fingerprint", 23.8 s, 1,406 MiB; `check_sec_harness.py`, exit 0, krlib's
  copy 149 statements compared, 77 and 77 set aside (the tip's LTC, Immediate, Pension and
  CI specs since M17's 37), uklib's and jplib's as before; `gen_scaffolding.py
  lifelib/libraries/krlib --dry-run`, 0 files, the rework adding no cell;
  `gen_citation_links.py lifelib/libraries/krlib --dry-run`, no change, and the worktree
  clean after. The same on `4a4906e` and `5d30f75`, their harnesses' 69 and 54 set aside.
- *`doccheck.py`*: on the final tree 621 pages, 0 warnings or errors, 296.6 s, 1,797 MiB,
  load 5.1 to 5.4 (617 on `4a4906e`, 311.4 s; 613 on `5d30f75`, 297.7 s).
- *krlib's suite without the SEC modules* (`--ignore-glob='*test_*_kr_sec.py'`), the rework
  changing two shared files, each in a comment alone (the conventions module's sentence on
  what VA's module holds, and VA's time in the `sec_kr` job's comment): the machine's memory
  too short for it whole, another agent's module holding 5.5 GB, it ran in parts through
  `heavy.sh`'s slots on the final tree. Every module but the conventions, the compiled
  conventions among them: 1,781 passed and 7 deselected as compiled, 414.4 s, 414.5 s CPU,
  3,397 MiB. The conventions' `Term_KR` and `WholeLife_KR` cases: 132 passed and 4 skipped,
  243.5 s, 203.4 s CPU, 3,805 MiB. The conventions' cases of the other products were not
  re-run: the rework changes only comments in the shared files, which no test of another
  product reads, and the coordinator had the parts still queued behind the other agents'
  runs withdrawn from `heavy.sh`'s line. The conventions' `VA_KR` cases passed on
  `5d30f75`, whose VA files are the final tree's (above).
- *The partings* at the money floors, the full grid's 336 rows (`m17r/gaps2.py`, on a copy
  of the working tree before `99df387` was committed, its tests the final ones but for the
  comment its numbers then went into, 598.8 s, 2,314 MiB): as under finding 5.
- *Names*: no CSV changes (`git diff --stat ad568a6..b032e65 -- '*.csv'`: none), so no
  input file is in CLAUDE.md's search; the 54 terms `names_search.py --terms-only` draws
  from `sources.md`, with §6.9 *Names*' 22 publishers, brands and document codes, searched
  NFKC-folded and case-insensitive, short Latin tokens as whole words, in the 633 lines the
  three commits add: no hit.

*KR6.* The module's default run, 322 to 345 s on the final tree's files, passes the five
minutes by 22 to 45 s, as the review found it at the five minutes before the rework. Where
the time goes, from the pair's `--durations=0` (`m17r/durations.py`): the every-state test
+5.8 s, each restated row summing its premiums from issue in `proj_len()`; the Reference
edges, new, 4.5 s; the table edges +4.1 s, three more in the core; the edges test +2.9 s,
its 7, 12 and 15년납 twins and the opening state's edges; `NOT_ISSUED` +2.7 s, eleven more;
the million test +2.3 s; S's sweep beside S, the statement cells in it, +1.7 s; and the
splice's comparisons of the statement cells and of the money residuals month by month, which
the pair cannot part from the noise of the earlier run's first minutes, slowed by the
runaway's tail, and which the full grid's CPU, 1% above the review's over its 336 splices,
bounds. What a cut would cost, read against the machine's hour: moving the Reference edges
and the three new core table edges to the full grid saves about 10 s and leaves F11, F12 and
F18 to the full grid alone, the default run passing them as it did; moving the every-state
test's default set there saves 18 s and leaves the opening state's refusals held by default
on the committed rows and `NOT_ISSUED` alone, not on any state S reaches besides; and
dropping the statement cells from the splice reopens finding 2. None is taken: the full
grid, at 29 minutes, is inside the machine's hour and the `sec_kr` job's 150 minutes, whose
comment now gives the module as about seven minutes over its core and twenty-nine over its
full grid.

*Landed* (`072fa0c`, `6ee8788`, `b032e65`) by fast-forward; the coordinator's checks on the
tip: `gen_sec_points.py --check` current, `gen_sec_fingerprint.py --check` reproduced,
`check_sec_harness.py` exit 0. *Decided:* the default run's 22 to 45 s past KR6's five
minutes stand as a recorded departure, none of the costed cuts taken; and the conventions'
cases of the other products were not re-run, the rework changing only comments in the
shared files, at the coordinator's word.

### 6.10 Immediate annuity (즉시연금) — `Immediate_KR_SEC` (E: M, C: M)

*Today:* the policy clock from inception, `t = 0` the first policy month, `age(t) = x + t // 12`
(보험나이 steps on the 계약해당일). `proj_len() = 12 × proj_years()`: `12 max(g, ω − x + 1)` on
the 종신연금형 (life shape), `12 n` on the 상속연금형 만기형 (inheritance) and the 확정기간연금형
(certain), ω the `Projection` Reference `omega_age`, 110. Frames of 612, 612, 612, 792, 372, 120,
120, 240, 120 and 360 months; 792 at the longest cover the contract issues (life, issue age 45).
All ten points are new business: no `duration_inforce`, no `proj_start()`, and no `*_init` column
but the count, `pols_if_init`, 1.0 on every point and read by a `pols_if_init()` cell. The payout
starts at inception, so there is no deferral and no premium term: the premium, the commission and
the acquisition expense fall at `t == 0` and nothing else is a premium event. S's chains already
run one cell a month (`lives_if`, `surr_if`, `av_pp`, `disc_factor`). Its count is not
decremented: every flow is the count times probabilities, `lives_if` and `surr_if` each opening at
`pols_if_init()`, so the count enters squared wherever the two meet (*S's own defects*). `pols_if`
is the notes' `IF(t)`, the obligation open at the **start** of month `t`:
`max(l(t), 1{t < 12g})` on the life shape, `σ(t)` on the certain shape, `l(t) σ(t)` on the
inheritance shape. It equals `pols_if_init()` at `t = 0` on every point: it is an opening measure,
not `SPIA_US_S`'s or `PA_UK_S`'s closing `max(C, l(t + 1))`. A scratch E prototype (S's folder
copied, `Projection` rewritten on the valuation clock) carrying the four states below reproduced S
bit for bit from every restated month: 462 rows (twins, restated and future) of S's ten points and
ten variants, 101,470 rows of output and 3.72 million values, 0 apart (*Measurements*). Each state
dropped still passes all eleven of S's checks.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. Each is S's state at the
start of month `d`, before the month's crediting, annuity and decrements. `policy_count` is S's
`pols_if_init`, the contracts the point stands for, as `SPIA_US_SEC`'s is, never decremented; the
two probabilities are per contract.
- `lives_if_init` (a): the annuitant's survival, S's `lives_if(d)` on its one policy; 1 at issue;
  on a record 1, or 0 inside the 보증지급기간 (guarantee period) on the life shape and at any time on
  the certain shape, where the instalments outlive the annuitant. Dropped (read as 1), the life
  anchor's Σ `net_cf` over the remaining frame moves +1.56 % valued at 60 and +65.0 % at 330, every
  flow after the guarantee by `1/l(d) − 1`; the inheritance shape's flows +0.35 % at 12 and +1.99 %
  at 60; the certain shape's death claims alone, by the same factors.
- `surr_if_init` (a): the persistency, S's `surr_if(d)`; 1 at issue and on every record (a
  surrendered contract has left the books), below 1 only on a splice; 1.0 on the life shape, where
  S never decrements it. Dropped, every inheritance and certain flow moves by `1/σ(d) − 1`: +2.04 %
  at 12, +10.63 % at 60, +22.59 % at 121 at the shipped 2 %.
- `av_pp_init` (a, with a K14 test): the 계약자적립액 (account value), S's `av_pp(d)`. On the
  inheritance and certain shapes the annuity is re-struck every month from it, so it is the whole
  of the history those shapes carry. Replaced by the issue value V(0), the certain point's annuity
  moves +9.80 % valued at 12 and +88.4 % at 60, the inheritance anchor's −2.88 % and −25.98 %, and
  point 8's −52.2 % at 121. On the life shape it moves no cash flow (the fund has no contractual
  role there), only the published `av_pp` (+15.6 % at 60) and `check_av_roll_fwd`; it is negative
  in force by design from about month 330 (`V(330) = −₩44,645.38` on the anchor), so `Data` takes
  any finite value there and holds it to 0 or more, within a cent, on the other two shapes. S
  rebuilds it from inception at today's crediting basis, so a model rebuilding it so passes T2: its
  K14 test reads S under another declared rate (*K14* below).
- `annuity_pp_init` (b, K14), the life shape alone: the 연금월액 (monthly annuity) struck at
  commencement, `V(0) / ä(x, g, j(0))`, on the mortality table and the declared rate then in force
  (「연금개시시의 계약자적립액」; in-force contracts keep it through a table revision, [R14]). S
  recomputes it from today's `mort_table.csv` and `crediting_table.csv`, so dropping the column
  moves nothing T2 sees. Read from S run under a 3.00 % declared rate, the anchor's is ₩429,607.73
  against today's ₩403,369.60, +6.505 % on every remaining instalment; struck on a table 15 %
  lighter, −2.694 % (point 5, female 80: +3.466 % and −3.536 %). DIA's frozen-weight shape: present
  exactly where the point is in force on the life shape; blank on new business, whose strike is the
  issue month's event at today's References, and on the other two shapes.
- (c) none: no pipeline, cohort or ladder.
- (d) derivable: the guarantee's months left, `12g − duration_mth(t)`, and the remaining term,
  `12n − duration_mth(t)` (SPIA's certain months, no column); the 만기보험금 (maturity benefit),
  the gross premium, from `prem_pp`; the retention `R(t) = (M − V(t)) / s(12n − t, j(t))` and the
  inheritance and certain annuities, re-struck monthly from `V(t)`; the floor band and the attained
  age from the policy clock; the issue value V(0) = `P(1 − c − b)` and the pricing survival from
  issue, which on a point in force only the inception identities read (*Splice months*, the
  inception checks). No column for the payments to date (nothing reads them) or the 선지급
  (commutation), which S records and does not exercise.

S's `av_pp_init()` is the issue value V(0), which D6's name now means the fund at the valuation
date. As `PA_UK_SEC` renamed S's `annual_income_init` to `annual_income_first`, SEC gives the issue
rule a name of its own (`av_pp_issue()`, say) and makes `av_pp_init()` the accessor, which on new
business returns the issue value: T1 compares the two on every twin. `pols_if_init()` takes D5's
meaning (T1's default exemption).

*E — rebase* (R1a): 43 sites in 30 cells.
- *The clock and the frame:* `age`'s and `policy_year`'s `t // 12`; `min_guar_rate`'s band test
  on `t // 12`; `mort_rate_mth`'s spread `1 / (12 − t % 12)` at q = 1; `lapse_rate`'s final policy
  year `t >= proj_len() − 12`; `proj_len()`, `12 × proj_years()` from inception, which becomes
  `end_mth() − duration_mth_init()`; `claims(MATURITY)`'s `t == proj_len() − 1`.
- *The guarantee and the term* on the policy month: `pols_if`'s `t < 12g`, `payment_factor`'s,
  `pricing_factor`'s and `check_payment_factor_resid`'s `t + 1 <= 12g`, `pols_exit`'s
  `t < g − 1`, `t == g − 1` and its read `lives_if(g)` (the cohort that died inside the guarantee
  exits at `12g − 1`), `check_guarantee_certain`'s `range(0, 12g)`, the remaining months
  `12n − t` in `retention_pp` and the certain `annuity_pp`, and `12n − (t − 1)` twice in
  `check_av_roll_fwd_resid`.
- *Bases at `t == 0`:* `lives_if`, `surr_if`, `av_pp`, `disc_factor` (`t <= 0`), and
  `check_lives_roll_fwd_resid`'s product from 0 (base and range), rebuilt from the opening state as
  SPIA's is; `check_av_roll_fwd_resid`'s base and its life branch, `V(0)(1 + j0)^t − A s(t, j0)`
  with `j0 = crediting_rate_mth(0)`, rebuilt from `t_entry` on the opening fund;
  `check_av_terminal`'s as-ordered target `av_pp_init()`, the opening fund in force.
- *Inception:* the life strike `av_pp_init() / annuity_factor()` in `annuity_pp`, which becomes
  the column in force; `annuity_factor`'s `crediting_rate_mth(0)` and its sum over the frame from
  issue through `pricing_factor(t)`, whose `lives_if(t + 1) / pols_if_init()` is survival from
  issue per contract issued; `retention_shortfall_pp`'s `disc_factor(12n)`;
  `check_annuity_basis_resid`'s sum from issue, its `disc_factor(12n)` and V(0);
  `check_rate_level`'s `crediting_rate(0)`. These are statements about the contract at
  inception: they keep the policy clock, keyed by policy month `k` (`pricing_factor(k)`, a pricing
  survival `lives_if_pm(k)`, `disc_factor(k)`, `crediting_rate_mth` at `k = 0`), DIA's pricing at
  issue, and the projection's `lives_if` no longer serves them.
- *The count at `t == 0`:* `premiums`, `commissions` and `expenses`' acquisition move onto
  `pols_new_biz(t)` (S charges all three on `pols_if_init()`, the count issued, so T1 holds at any
  count). `check_pols_roll_fwd_resid` and `claims(MATURITY)` read `pols_if(t + 1)`, which on the
  valuation clock must be the month's count times the closing probability: the count on the books
  is 0 at `t = proj_len()`, and a future row's `pols_if(t_entry)` holds its new business.

The ten frame loops of seven checks and the two reports, `range(proj_len())` and
`range(proj_len() + 1)`, stand.
`is_active(t)` guards what S gets wrong before issue, measured on future rows at `t = 0`:
`min_guar_rate` raises (no band for policy year −1 or −2), and with it `crediting_rate`, `_mth`,
the certain and inheritance `annuity_pp` and `retention_pp`; `mort_rate` reads a younger age
silently (0.00326 at 58 for 0.00353 at 60) and raises below the table's 40; `lapse_rate` returns the
column, 0.02, before issue; `policy_year` is −1.

*E — inputs, counts and caps.* No input moves onto the valuation clock (D7). S has no expense
inflation (its one recurring expense is 0.80 % of the 연금연액, carried at the payment's weight), no
mortality improvement and no market path. The 공시이율 (declared rate) is one level scalar per
crediting basis, the same on either clock; were it a path, as its monthly reset is in fact, it
would go on `t`, its history before the valuation date already in `av_pp_init` and the life strike.
The 최저보증이율 (floor) schedule is contractual, by completed policy year, and stays on the policy
clock, as do the mortality (attained age), the lapse rate's final-year suppression and the
guarantee. So T2 neutralises nothing, and no Reference ships at 0 or off: S's `Projection` holds
`omega_age` and the two tolerances alone, and its switches are model point columns, which the
splice's variants switch on.

The count is `SPIA_US_SEC`'s chassis: `pols_if_at(t, BEF_NB)` a closed form, `pols_if_init()` at
`t_entry` and `policy_count` after it, `BEF_DECR` adding `pols_new_biz`; S has no `pols_if_at`, so
these are the only timings. Mortality decrements `lives_if` and surrender `surr_if`, per contract,
and each flow is the count times S's probabilities in S's order, bit for bit at a count of 1.
`pols_if` stays S's opening obligation measure on that count, so it is not `BEF_DECR`: on the
twins they part in 2,876 of 3,960 months (all but point 10, w = 0, and the guarantee months). The
SEC conventions' `pols_if == BEF_DECR` test needs a registry key for it. `closing_pols_if` does
not fit (krlib's measure opens the month); a key of krlib's own is decided
(*Decided* 1). No share of the issued cohort is read but `pricing_factor`'s ratio to the count,
which the count-free pricing survival replaces. T4 at 2.5 on the prototype scales every counted
value by 2.5 to 3.6e-16 and moves no per-contract value, every check True.

Caps: none. S writes no `min` at all, and no rate is scaled by a factor that a cap would bound. Its
`max`es put the value first: `cv_pp`'s floor at 0, the guarantee's `max(l, 1{…})` in `pols_if`,
`payment_factor`, `pricing_factor` and `check_payment_factor_resid`, and `crediting_rate`'s
`max(decl_rate(), min_guar_rate(t))`, which keeps a NaN declared rate and loses a NaN floor; no
order keeps both, so SEC refuses a non-finite rate in `Data`. Uncapped: mortality (q ≥ 1 is read as
certain death spread over the year, 1.2 included; q < 0 grows survival); the lapse rate (1.0
surrenders every contract in month 0; past 1, `(1 − w)^(1/12)` is complex; below 0 it reads as 0);
the crediting rate (below −100 %, `(1 + i)^(1/12)` is complex); the charges. No flag is read with
`bool(...)`: the switches are text, `shape`, `sex` and `retention_basis` validated against literal
sets where read, `crediting_basis` a key whose absence raises in `decl_rate`.

*Splice months*, as the prototype ran them (*Measurements*); on every shape 1 and the first
anniversary, 11 to 13, and the frame's last month, `N − 1`, a one-row frame.
- Life: `12g − 1`, `12g`, `12g + 1` (119 to 121, 239 to 241 on point 3): the cohort that died
  inside the guarantee exits at `12g − 1`, and the payment weight turns to `l(t + 1)` at `12g`;
  324 and 330, the anchor's fund crossing 0 (a negative fund in force); the q = 1 year, `12(ω − x)`
  and five months into it (600, 605; 360 and 365 on point 5; 780 on point 4); 60 (the floor's
  first step, inert on `decl_2017`).
- Inheritance: 59 to 61 and 119 to 121 (point 8's floor steps, the retention re-struck from
  month 0); `N − 13` to `N − 11` (the surrender suppressed from the final policy year,
  `N − 12`); `N − 1`, the 만기보험금 paid in month 0 at `IF(N)`.
- Certain: 59 to 61 (variant 11's floor step re-striking the annuity), `N − 12` and `N − 1` (the
  last instalment in month 0).
- Future rows 1, 12, 13 and 120 months on, the last the longest cover issued at the horizon.

Variants, changing S's columns only (S's table plus ten rows): 11, certain 30 years on `min_guar`
with surrender; 12, as ordered on `min_guar`; 13, female life with a 20-year guarantee; 14, female
life at 45 (the longest female cover); 15, inheritance 30 years at 45; 16, certain 5 years (the
shortest menu term, suppression from 48); 17, life at 75 with `g = ω − x + 1 = 36`, the guarantee
ending in the frame's last month; 18, life with the 100세 option at 60, `g = 41`; 19, inheritance
30 years at female 80, as ordered, ₩1.5bn, to age 109; 20, certain 30 years at 80, no surrender.
Two branches no row reaches: `annuity_factor_certain`'s and `accum_factor`'s `i == 0.0`, which needs
a 0 % floor under a 0 % declared rate, a crediting table of the variant's own; and the overflow of
`(1 + i)^m` (M22). T2 and T3 compare with no absolute floor but on the residuals: survival falls to
2.8e-8 on the anchor's last row, where a 1e-9 floor would hide any error.

*C:*
- *Arrays:* `mort_table` to `[sex, age]` padded from 0, its last age per sex an int `Data` cell,
  q = 1 at 110 kept as S's spread; the charge table to one vector per rate by a shape code
  (`charge_basis()` returns a Series); the crediting table to `decl_rate` per basis (S's uniformity
  check, `set(round(float(v), 12) …)`, moves into `Data`) and the floor as `[basis, policy year]`,
  sized by the last policy year a frame reads, 66, not by the file's `dur_to` sentinel 999 (jplib's
  rule of the review of M8); S scans every row with `iterrows()` for each `t`.
- *Decodes:* `shape`, read in 22 cells, to flags or a code; `sex` to the mortality row;
  `retention_basis` (4 cells) to a flag; `crediting_basis` (2) to a basis number; the blank
  `annuity_pp_init` to a value and a flag (R8). S's four text accessors stay labels for T1 and the
  reports: `shape`, `sex` and `retention_basis` validate their text, `crediting_basis` is a raw key.
- *Codes:* `BEF_NB` 0, `BEF_DECR` 1; kinds `DEATH` 0, `LAPSE` 1, `MATURITY` 2; one inner width, 3.
  S has no `kind=None` total: `net_cf` calls the three kinds and subtracts left to right, and at
  most two kinds are non-zero in any month (8,148 months of the twenty points: none in 5,448, one in
  822, two in 1,878). SEC keeps S's expression: Python's `sum` of the same seven terms parts from it
  in 782 of those months.
- *Sums:* `annuity_factor`'s `sum(...)`, which strikes every life annuity, is compensated from
  Python 3.12; a plain loop parts from it on all nine life points (the anchor's annuity then parts
  from S's in its last bit), and a Neumaier loop equals it on all nine. So C writes it as R12's
  Neumaier loop, held to S by `float.hex`, as `check_annuity_basis_resid`'s sum (a plain loop
  parts on 15 of 20 points); T1 on 3.11, where `sum` is plain, takes the guards §0 names.
- *Python in projection cells:* the pandas reads in `model_point`, `charge_basis`, `decl_rate`,
  `min_guar_rate` (`iterrows`) and `mort_rate`; the generators in `annuity_factor` and
  `check_annuity_basis_resid`; `round`, `set` and `len` in `decl_rate`; four text accessors; string
  kinds in `claims`; `%`-formatted raises in `shape`, `sex`, `retention_basis`, `decl_rate`,
  `claims` and `min_guar_rate`, the last on the fund's chain, so its refusal moves to a cell of its
  own; and two float-parameter cells, `annuity_factor_certain(m, i)` and `accum_factor(m, i)`, which
  S's tests call with floats (`accum_factor(120, j)`, `annuity_factor_certain(10, 0.025)`), so they
  stay as `"engine"` cells (R14) and are inlined into `annuity_pp`, `retention_pp` and
  `check_av_roll_fwd_resid`. `check_net_cf_resid` reads the report `result_cf()` (R17) and is
  rewritten on cells. Powers M22's form must guard where an accepted input overflows:
  `(1 + i)^m` in `accum_factor`, `(1 + j0)^t` in the residual. No `math`, no keyword call to a cell,
  no uncached cell. Never reached by a report or check: `annuity_pp_annual`, `claims_death`,
  `claims_lapse`, `claims_maturity`, `policy_year` (S's tests call each).
- *Caches,* sized from the contract: `t` 914, 792 months at issue age 45 plus 120 plus 2 (the
  states are read at `t = proj_len()`, 912); policy months `k` 793 (`pricing_factor(k)` 0..791,
  the pricing survival and the discount path 0..792); policy years `y` 1..66; ages `x` 0..110;
  inner width 3.
- *Bounds S does not enforce* (measured under *S's own defects*): the issue age, 45 to 80 by
  `product-spec.md` (S projects 40 to 44 and 81 to 110, and raises a bare `KeyError` below 40); a
  guarantee or term reaching past the table's last age (S raises `KeyError ('M', 111)`); the
  premium, ₩10,000,000 to ₩5,000,000,000; the lapse rate in [0, 1), and 0 on the life shape; q in
  [0, 1]; finite crediting rates, bands without gap or overlap; `omega_age` the table's last age;
  whole ages and terms (S's `int()` truncates). Each is a lower-case Reference refused in
  `proj_len()` or a `Data` rule, naming the point.
- *The stack.* The prototype's deepest chain is the life shape's `lives_if`, a cold `net_cf` at the
  last month running the months on the books plus 8: 800 at the longest cover, issued now or 120
  months on, 799 in force at 1. S's cold `net_cf` on the life shape runs 9, because `annuity_factor`
  builds the survival chain ascending; the prototype separates the pricing survival from the
  projection's, so the chain is the frame. Estimated, not compiled: at the precedent's 240 bytes a
  level, about 190 KiB, 5.4 times inside 1 MiB; at SPIA's 440 to 540 bytes under gcc in CI, 344 to
  422 KiB, 2.4 times. Below jplib's 320 KiB rule, so nothing need be blocked by policy year; the C
  step measures it first.

*S's own defects met* (each on one point, a scratch copy):
- *The count enters twice.* `lives_if` and `surr_if` each open at `pols_if_init()`, and
  `pols_death`, the inheritance shape's `pols_if`, `pols_lapse` and `payment_factor`, and the
  maturity weight multiply them. At a count of 2.5 the inheritance shape's annuity, claims and
  `pols_if` scale by 6.25 against the premium's 2.5, the certain shape's death claims by 6.25, the
  life shape's `pols_death` by 6.25, and `check_pols_roll_fwd` fails on all five life points. A
  count of 0 raises `ZeroDivisionError` in `pricing_factor`, naming nothing. The docstring promises
  a point "standing for a cohort can be scaled without touching a formula". No golden moves (every
  point counts 1); SEC is linear by design.
- *A check that cannot fail on what it claims.* `check_surr_value` says a life point carrying a
  surrender rate "is where it fails"; `lapse_rate` returns 0.0 on that shape before reading the
  column, so a life point with 0.02, or text, projects unchanged with every check True.
- *A rate past its range, every check True:* a lapse rate of 1.5 makes the frame complex (Σ
  `net_cf` 1,212,927.70 − 725,192.26j on point 6); −0.05 reads as 0 (−₩22,711,356 against
  −₩20,456,393); q of 1.2 at 100 reads as 1, q of −0.01 at 70 grows survival.
- *A NaN floor is lost:* a blank first-band floor on `min_guar` credits 0 % for five years on
  point 8 (Σ `net_cf` −₩9,556,565 against −₩15,207,634), every check True. A NaN declared rate
  raises "declared rate is not uniform within a basis".
- *Contract bounds:* issue age 85 projects 312 rows and 40 projects 852, every check True; 39
  raises `KeyError ('M', 39)`; a blank age raises `int()`'s `ValueError`; ages and terms truncate
  (60.7 runs as 60, a 10.5-year guarantee as 10). A 52-year guarantee at 60, or a 52-year certain
  term, raises `KeyError ('M', 111)`: `proj_years`' docstring says a guarantee past the limiting
  age sets the horizon, and none can project. `omega_age` 109 ends the anchor's frame with 3.4e-7
  of a life in force, every check True; 111 raises `KeyError`, 110.0 a `TypeError` in `range`.
- *The crediting table:* a gap in a basis's bands raises only at the month reached ("no
  최저보증이율 band for basis min_guar at t = 60"), naming no point; overlapping bands take the
  first row silently. `retention_basis` is validated only where read: garbage on a life point
  projects.
- Loud, and kept: a blank or zero premium fails six checks (each tolerance is `val_tol × prem_pp`);
  a blank lapse rate on the inheritance shape three; a NaN q six; a load the charge table splits
  wrongly `check_premium_split`.

None moves a number S's goldens pin. The count is fixed in SEC by design; every other state is one
S should never reach, refused in SEC's `Data` or `proj_len()` alone (jplib §9 item 7's form).

*Names:* none. Every column of the four CSVs, case-insensitively and NFKC-normalised, for 159
strings: the ten providers, the three banks that distribute or publish their documents, and the
news, content and bank sites `sources.md` cites, by Korean and Latin name, brand and URL host;
their products (행복knowhow, 바로받는 연금보험, Angel, 에이스, 알리안츠프리미어, e연금, MAX 연금보험
하이파이브, 우체국연금보험, The하나, IBK e-연금보험, 넘버원); the six carriers' option names
(집중보장형, 브릿지연금형 …); and every file, print and compliance code. Short Latin tokens were
matched as words: "NH", "SC" and "ABL" occur only inside ordinary words ("inheritance",
"table"). A bare "max" finds 3 `crediting_table.csv` cells, each the 약관's operator
`Max[gongsi iyul, choejeo bojeung iyul]`, not [S8]'s product.
`provenance` cites by key and says "the anchor carrier"; it names KIDI, a public body.

*S tests:* `test_immediate_annuity_kr.py` pins no CSV set and writes nothing beside the model (it
reads `mort_table.csv` and `crediting_table.csv` by name and asserts that `lapse_table.csv` is
absent): its 100 pass with an SEC table beside the model. In `test_model_conventions_kr.py`, with
`model_point_table_sec.csv` beside S, two fail: `test_every_csv_beside_the_model_is_actually_read`
(S's `Data` references four files) and `test_every_assumption_csv_carries_provenance` (the SEC
table has no `provenance` column, and `PROVENANCE_EXEMPT` names `model_point_table.csv` alone);
`test_provenance_cells_carry_a_citation_tag` skips a file without the column. Registered in
`MODELS`, `Immediate_KR_SEC` would fail the `_S` suffix test, at EC the `point_id` test and the
tests that index `Projection` by label, and the read-once test without an `INPUT_FILES` entry.
`test_round_trip_is_stable` copies every CSV, harmlessly;
`test_pols_if_is_the_start_of_period_count` skips this model by its docstring's "payment
obligation remains". `immediate_annuity` is uslib's
slug too.

*Decided,* each as the analysis recommended:
1. `pols_if` is S's opening obligation measure on SPIA's count, and a registry key of
   krlib's own, `obligation_pols_if`, says so, confined to `Immediate_KR_SEC` by the
   registry test, as `closing_pols_if` is confined to `SPIA_US_SEC` in uslib.
2. The inception identities stay statements about inception, on the policy clock at today's
   References, `check_annuity_basis_resid` 0.0 on a point in force, as `DIA_US_SEC`'s
   commutation residual is after its exchange.
3. S's issue value is renamed `av_pp_issue()` in SEC, D6's `av_pp_init()` the accessor that
   returns it on new business, so that T1 compares it with S's.
4. The persistency is a column, SPIA's form.
5. The issue ages are 45 to 80, lower-case References refused in `proj_len()`.
6. The terms read after issue by shape are recorded, not columns.
7. S's squared count is left in S and recorded; SEC is linear (§9 item 7). M0 item 0's count
   test holds the cells it squares by name.
8. `Data` refuses a lapse rate on a life point.

#### Measurements

On the shared 4-CPU Linux machine, Python 3.13.18, modelx 0.33.0, pandas 3.0.5, numpy 2.5.3, on
copies under the scratch directory (nothing under the repository was written). Loads were 0.4 for
S's timing and 5 to 9 later, beside other analyses.

- *S's run.* The read takes 0.043 s; the ten points through `result_cf()`, `result_pols()` and the
  eleven checks 4.53 s, 3,960 rows, every check True, peak 527 MiB. Cache entries a point after
  that sweep: 22,076 (points 1 to 3), 28,556 (4), 13,436 (5), 4,489 (6), 4,369 (7), 8,929 (8),
  4,488 (9), 13,368 (10). S's `check_lives_roll_fwd` is quadratic in calls but caches nothing new
  per call: 1.16 s on point 4, +794 entries. The S module ran 100 passed in 3.0 s (277 MiB); the
  Immediate conventions 29 passed and 1 skipped in 4.9 s (543 MiB).
- *Cold depths,* modelx's stack trace, a model just read for each call. S's `net_cf(N − 1)`: 9 on
  the five life points; `N + 8` on the others (128 on points 6, 7, 9; 248 on 8; 368 on 10). Heads
  called cold alone on the anchor: `lives_if(612)` 615, `surr_if` 614, `av_pp` 619, `disc_factor`
  616, `pols_if`, `payment_factor`, `pols_exit` and `check_pols_roll_fwd_resid` 616,
  `annuity_factor()` 6; on point 4 (792 months) `lives_if` 795 and `av_pp` 799; at issue age 40,
  outside the contract, 852 months, 855 and 859. Each chain is one cell a month. The prototype's
  cold `net_cf(N − 1)` runs the months on the books plus 8 or 9 on every shape: 800 at 792 months
  issued now and 120 months on, 799 in force at 1, 606 and 320 on the anchor in force at 14 and
  300, 129 on point 6 issued now or 13 months on.
- *Restatement.* S as shipped, on S's ten points and the ten variants; the prototype read its
  table with `float_precision="round_trip"` (with the default parser, some `%.17g` texts of the
  opening state come back an ulp off, and for some floats no 17-digit text reads back exactly:
  T2's relative tolerance covers the ulp, as M15's review found):
  - core: 166 rows (20 twins, 140 restated, 6 future), 38,337 rows, 1,384,453 values compared
    (every `result_cf` and `result_pols` column, 11 more cells by month, the five states at
    `t = 0 .. proj_len()`, five residuals): largest relative difference 0, no value non-zero where S
    is 0; the residuals within 4.0e-14 of the premium (the life fund's closed form, rebuilt from the
    opening state against S's from inception, both rounding about 0); every check True; 228 s at a
    load of 8, peak 1,150 MiB (150 s at 5.5 to 6.8 on the first run);
  - wide: 296 more restated rows spread over every frame (2, 7, then every thirteenth of the
    frame, `N − 2` and `N − 1`, less the core's months), 63,133 rows, 2,337,401 values, 0 apart;
    299 s at a load of 8, peak 1,358 MiB.
- *Each state dropped,* Σ over the remaining frame against S:

  | State dropped | Point | Valued at | Effect |
  |---|---|---|---|
  | `lives_if_init` (1) | 1, life | 60 / 119 / 200 / 330 | Σ `net_cf` +1.56 / +4.80 / +12.36 / +65.0 % |
  | | 5, life F 80 | 120 | +36.6 % |
  | | 6, inheritance | 12 / 60 | every flow +0.354 / +1.987 % |
  | | 9, certain | 12 / 60 | death claims +0.354 / +1.987 %; Σ `net_cf` +0.001 / +0.009 % |
  | `surr_if_init` (1) | 6 / 9 | 12 / 60 | every flow +2.04 / +10.63 % |
  | | 8 | 61 / 121 | +10.82 / +22.59 % |
  | `av_pp_init` (V(0)) | 6 | 12 / 60 | annuity −2.88 / −25.98 %; Σ `net_cf` −0.43 / −2.28 % |
  | | 8 | 61 / 121 | annuity −11.5 to −17.2 / −52.2 %; Σ `net_cf` −1.13 / −2.32 % |
  | | 9 | 12 / 60 | annuity +9.80 / +88.4 %; Σ `net_cf` +9.76 / +88.0 % |
  | | 10 | 120 | Σ `net_cf` +33.7 % |
  | | life | any | no flow; the published fund (+15.6 % at 60) |
  | `annuity_pp_init` (struck at today's References) | 1, 3, 5 | 60 to 330 | nothing (K14) |

  Every row with a state dropped passed all eleven checks.
- *K14,* S read under another basis, a row restated from it, the prototype run at today's
  References against S at today's: a 3.00 % declared rate gives the anchor's annuity +6.505 % (at
  60 and 200), point 5's +3.466 %, the certain fund and annuity at 60 +1.141 %, the inheritance
  fund −0.031 % and annuity −0.335 %, point 8 (`min_guar`) 0 as a control; a table 15 % lighter
  gives −2.694 % (anchor) and −3.536 % (point 5). Every check True. Held instead to the inception
  identity at today's References, the 3.00 % row's `check_annuity_basis` residual would be
  +₩6,277,071 (+6.50 % of V(0)), the lighter table's −₩2,599,695, by the identity's own
  arithmetic (`A ä − V(0)`, ä = 239.234685591176).
- *Counts.* S at `pols_if_init` 2.5: the factors above; the prototype at `policy_count` × 2.5 on 11
  rows: counted values ×2.5 to 3.6e-16, per-contract values unmoved, every check True.
- *Defects:* 37 malformed cases on one point each and a baseline, each on a fresh scratch copy
  (the first 34 in 38.5 s).

#### Record — M15, done 2026-12-20

Built in three commits, as KR2 and §7 ask, in a worktree of their own on `e040224`, rebased
onto `425f835` (M0 item 0's rework, which changes no file of `Immediate_KR_S` or of its
product directory) before the gate, and landed after `5613b1f`: `Immediate_KR_S` copied
with only `_name` changed (`4d21866`), the enhancement (`12917f4`), and the Phase 1
fingerprint frozen alone (`5dba886`); the hashes are as landed. After the rebase the
scaffolding's dry run found `Data`'s autodoc page without `mort_lines`, added after the
pages were written, so the page was regenerated into the enhancement and the fingerprint's
commit replayed on it unchanged; the final gate ran on that tree. One agent built it, injecting 32
faults: 31 were caught by the test meant for them; one passed every test, and the test it
named was added and catches it (*Faults*). Nothing is pushed.

| Step | Commits |
|---|---|
| The copy | `4d21866` |
| The enhancement | `12917f4` |
| The fingerprint | `5dba886` |

**What exists now.**
- *`Immediate_KR_SEC` at stage E.*
  - `Projection` keeps all 82 of `Immediate_KR_S`'s cells: 3 unchanged (`sex`,
    `claims_death`, `claims_maturity`), 28 with a new docstring only, and 51 rewritten. It
    drops none.
  - It adds 19 cells:
    - the clocks and the count: `policy_count`, `duration_mth_init`, `duration_mth`,
      `t_entry`, `is_active`, `end_mth`, S's frame from inception, `pols_new_biz` and
      `pols_if_at(t, timing)`, `BEF_NB` a closed form and `BEF_DECR` beside it;
    - the opening state's accessors: `lives_if_init`, `surr_if_init`, `annuity_pp_init`,
      and `av_pp_issue`, S's issue value renamed (Decided 3), `av_pp_init` now the fund at
      the valuation date;
    - `obligation_if(t)`, the obligation per contract, which `pols_if` weights by the
      count;
    - the pricing at inception, keyed by the policy month or year from inception:
      `lives_if_pm(k)`, `mort_rate_mth_pm(k)`, `mort_rate_at_age(x)`, `min_guar_rate_py(y)`,
      `crediting_rate_py(y)` and `crediting_rate_mth_py(y)`; S's `pricing_factor(t)` and
      `disc_factor(t)` take `k`.
  - Five References are new, the contract's bounds: `issue_age_min` 45, `issue_age_max` 80,
    `omega_age_max` 110, `prem_pp_min` 10,000,000.0 and `prem_pp_max` 5,000,000,000.0;
    S's `omega_age`, `roll_fwd_tol` and `val_tol` are kept.
  - `Data` keeps S's five cells, `model_point_table` and `mort_table` rewritten, and adds
    five: `mort_lines`, the mortality file read once and unsorted, which `mort_table` now
    builds from, `mort_age_first` and `mort_age_last`, `charge_rates` and
    `crediting_rates`, each table checked before a value of it is read; `model_point_table`
    holds 19 rules in turn; `future_horizon_mth` 120.
- *The inputs.* `model_point_table_sec.csv`, 29 rows, generated by
  `tools/gen_sec_points.py Immediate_KR_SEC`: the ten twins, sixteen derived rows and three
  future ones. No companion.
- *The tests.* `kr_sec_support.py`'s product specs gain Immediate's SecSpec, with its four
  state extractors and C4's also. `test_immediate_annuity_kr_sec.py`, 465 tests, 261 by
  default and 204 more on the full grid: T2 on a core of 27 cases of 180 and T3 on 6 of 34;
  the rules, the pricing's own clock, the cold-depth bound and the chain-refusal test; T4's
  roll-forward, its 2.5 and its million, and the count S squares; T5's 108 malformed rows,
  36 unreadable tables, 17 bounds, 28 Reference values, the edges and every state S
  reaches; T6; the history read by value; the contract's events and the inception
  identities; NaN and the maxes; the guards, the block, the extract, the page's unread
  columns and the runner; the docstrings; and the fingerprint, 29 points.
- *Around it.* `kr_registry.py` enters the model after its twin at stage "E" with
  `"obligation_pols_if": True` and its INPUT_FILES; `test_model_conventions_kr.py` adds
  `OBLIGATION_POLS_IF` and confines the key to `Immediate_KR_SEC`, skips its `pols_if`
  convention, and its five entries' comments say why Immediate needs none; the `sec_kr`
  job's matrix reads `[term_life, immediate_annuity]`; krlib's `index.md` names the model;
  `run_sec.py` and `model-sec.md` beside it; the doc pages by `gen_scaffolding.py` and the
  citation links by `gen_citation_links.py`.

**Departures and precisions.**
1. *The term menus are held in `Data`* (rule 9), as a code is to its set: 5, 10, 15, 20 or 30
   years on the certain shape, 10, 15, 20 or 30 on the inheritance shape, and a guarantee of
   5 years or more on the life shape. The last rests on `product-spec.md`'s minimum, which
   it marks [unverified]; S projects a guarantee of 0.
2. *The surrender rate is held to [0, 1], closed at 1*, where the analyst proposed [0, 1):
   at 1 the monthly rate is 1.0, real, and the model projects; rule 11 holds it to 0 on the
   life shape (Decided 8).
3. *`omega_age_max`, 110, is a fifth bound Reference*, beside the issue ages' two (Decided
   5) and the single premium's two, `prem_pp_min` and `prem_pp_max`: it sizes
   the C step's caches, and `proj_len()` refuses `omega_age` above it, not finite or not
   whole, and a guarantee or a term past the limiting age, `annuity_term > omega_age -
   age_at_entry + 1`, where S raised `KeyError`.
4. *A contract in payment owing nothing* is `Data`'s rule 15, since it reads columns alone:
   on the life shape a dead annuitant past the guarantee; on the inheritance shape a dead or
   surrendered contract; on the certain shape a surrendered one.
5. *`annuity_factor()` keeps S's raise off the life shape.* No formula reads it there; the
   full sweep asks it, and the rules test admits exactly that call and message
   (`ADMITTED_RAISES`).
6. *T2's residuals keep floors of their own.* The counts' and the probabilities' residuals at
   the harness's 1e-9; the money residuals, `check_net_cf_resid`,
   `check_av_roll_fwd_resid` and `check_annuity_basis_resid`, at 1e-9 of the single premium:
   the life fund's closed form is rebuilt from the opening fund here and from inception in
   S, and the two round apart by about 1e-6 won on a ₩100m point and 1.3e-5 on S point 5's
   ₩1.5bn. `av_pp_init` is exempt from the splice (Decided 3; `av_pp(0)` is compared
   instead) and so is `check_annuity_basis_resid` (Decided 2), which has a test of its own.
7. *`check_payment_factor_resid` stays counted*, its tolerance scaled by the count, beside the
   obligations' and the cash flow statement's; the checks of a per-contract probability or
   amount keep S's tolerances.
8. *The pricing survival is a one-cell-a-month recursion from inception*, `lives_if_pm(k)`,
   rather than DIA's loop, read in ascending policy months by the factor; a test walks
   modelx's dependency graph from every pricing cell and finds no read of a cell of `t`.
9. *`check_surr_value` reads from `t_entry()`*, where S's read from 0: on a point bought later
   it read the guarded rate before inception, which T3's rule refuses.
10. *`Data.mort_lines()`* reads the mortality file once, unsorted, so that the table's check
    names the file's own lines; S's sorted `mort_table` is built from it. Reading the file in
    both cells failed the read-once convention.
11. *The certain shape's splice months add the floor's second step*, 119 to 121, beside
    §6.10's 59 to 61 and `N - 12`: on the 30-year certain points the step re-strikes the
    annuity. The core adds point 10 at 120, as the SecSpec does.
12. *No Reference is set for the splice* (no `SPLICED_REFS`): nothing ships at 0 or off, and
    no input runs on the valuation clock.
13. *Term's tests the product has no matter for are not ported*: the caps (S writes no `min`),
    the expense inflation's clock, the held Reference values (every `Projection` Reference is
    refused on every point when not finite) and the NaN inputs (no accepted input reaches a
    residual): the checks are held against NaN by replaced formulas, each residual at both
    ends of its range and each state a residual-free check reads.
14. *The million test's count is 1e6*, as Term's: at it every residual the scale serves
    passes its unscaled tolerance on the core, the cash flow statement's on points 9 and 29.
15. *The scaling test evaluates every counted cell of `t` over the frame*: `result_cf` reads
    the claims through `claims(t, kind)`, so `claims_death` and its kin hold no key after
    the sweep.

**Measured.** On the shared 4-CPU Linux machine, 15 GB, Python 3.13.18, modelx 0.33.0, pandas
3.0.5 and numpy 2.5.3, beside two other stream builders and two reviewers, the load 2 to 4
throughout; each figure is the scratchpad's `timed.py`, `wait4`'s peak RSS on the process,
and every run below is on the final commit `5dba886`, one heavy process at a time, `free -g`
checked first:
- the default module, `-m "not cython"`, 261 passed and 204 skipped: 89.2 s, peak 1,648 MiB,
  load 2.7 to 3.1, within KR6's five minutes and 4.5 GiB (88 to 95 s and 1.65 GiB over the
  four default runs of the build);
- the full grid, under `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, 465 passed, the RST test
  among them: 214.8 s, peak 1,652 MiB, load 3.0;
- krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), 2,108 passed
  and 22 skipped: 695.5 s, peak 6,914 MiB, load 3.9 to 2.9, run with 11 GB available;
- `doccheck.py`, 593 pages, 0 warnings or errors: 207.5 s, peak 1,767 MiB;
- `gen_sec_points.py --check Immediate_KR_SEC`, current: 2.4 s, 193 MiB;
  `gen_sec_fingerprint.py --check Immediate_KR_SEC`, reproduced: 5.7 s, 449 MiB;
  `check_sec_harness.py`, exit 0; `gen_scaffolding.py lifelib/libraries/krlib --dry-run`,
  0 files;
- the twins against S at rtol 0 and atol 0, every cell T1 compares on the ten twins, the
  spec's exempt aside: 0 mismatches, 16.6 s, 1,052 MiB;
- the names search over the product's five CSVs, `model_point_table_sec.csv` among them:
  119 terms drawn from `sources.md`, no hit; and with `--extra` the plan's §6.10 names
  (행복knowhow, 바로받는 연금보험, 바로받는, Angel, 에이스, 알리안츠프리미어, 알리안츠,
  e연금, MAX 연금보험 하이파이브, 하이파이브, 우체국연금보험, 우체국, The하나, IBK
  e-연금보험, IBK, 넘버원, 집중보장형, 브릿지연금형), 137 terms, no hit. The same terms
  over the authored Python and Markdown, the model, the runner, the page and the tests, find
  one generic word, 공시기준이율 (the regulation's 공시기준이율, in `decl_rate`'s docstring),
  and no name.

Cold, by modelx's stack trace on a model just read, at the longest frame of each shape, bought
now and 120 months on: `net_cf` in the last month runs 7 cells beyond its chain on the life
shape, 798 deep, and 11 on the inheritance and certain shapes at 30 years, 370 deep; the
survival's head alone 5, the persistency's 4 and the fund's 8. `CHAIN_OVERHEAD` stays
Term's 16. The deepest path of each cold call holds only its own chain cell more than once:
`lives_if`, `surr_if` or `av_pp`.

The count residuals at a million contracts, against the unscaled tolerances: the
obligations' roll-forward passes `roll_fwd_tol` on 24 of the 29 points, the payment weight's
on 9, and the cash flow statement's passes `val_tol` times the premium on 5 (points 1, 3, 5,
9 and 29), each closing under its scaled tolerance; at 1e8 the last passes on 2 only, which
is why the test keeps Term's million. T2 before its floors were split: on the derived rows
the money residuals of the two models round apart by about 1e-6 won on a ₩100m point and
1.3e-5 on point 17, ₩1.5bn, and `check_annuity_basis_resid` is 0.0 against S's 1e-7 to
5.7e-6; every other cell agrees at 1e-9 with no absolute floor.

**Faults.** Each fault was injected into a copy of krlib of its own under the scratch
directory, one at a time, never into the worktree, and the module's tests named for it run
there (the conventions' for F30); each copy was deleted after. 32 faults; 31 failed the test
meant for them on the first run; F32 passed every test of the module and of the conventions
(only the then-empty fingerprint failed), so the test it named was missing, and a case was
added to `test_each_opening_state_is_read_by_value`, which now fails on it at
`check_av_terminal()`.

| Fault | Injected | Caught by |
|---|---|---|
| F01 | the policy clock a recursion, as `BasicTerm_SE`'s | the closed-form clock test |
| F02 | the survival opened at the count, S's squared count | T4 at 2.5; the count S squares |
| F03 | the life strike recomputed from today's tables on a point in payment | the life strike's K14 test; the state read by value |
| F04 | the fund carried ignored, `av_pp_init` the issue value | T2, point 6 at 13 |
| F05 | the final year's surrender suppressed on the valuation clock | T2, point 6 at 13 |
| F06 | the floor read at a policy year on the valuation clock | T2, point 8 at 60 |
| F07 | new business in month 0, not the month of sale | T3, point 6 at 13 |
| F08 | the commission on the count at `t = 0`, as S charges it | the premium, commission and acquisition test |
| F09 | `Data`'s rule 15, a contract owing nothing, dropped | T5's owing-nothing rows |
| F10 | a guarantee past the limiting age not refused | the bounds test, its three limiting-age cases |
| F11 | `omega_age` not held whole | the Reference test, `omega_age` at 109.5 |
| F12 | the cash flow statement's tolerance unscaled | the million test |
| F13 | the guarantee's dead exiting on `l(t)`, not `l(t + 1)` | the count and obligations' roll-forward |
| F14 | the fund's chain two cells a month, through the annuity | the cold-depth bound |
| F15 | a refusal formatted in the survival's chain cell | the chain-refusal test |
| F16 | the inception identity restated on a contract in payment | the inception identities test |
| F17 | `prem_pp_min` at NaN not refused | the Reference test |
| F18 | the mortality rate unguarded before inception | the guards outside cover |
| F19 | the pricing read off the projection's survival | the pricing's own clock |
| F20 | the guarantee's obligation tested on `t` | T2 on the anchor at 1, 12, 119, ... |
| F21 | the generator's survival not divided by S's count | the generator-counts test |
| F22 | `Data`'s rule 11, a surrender rate on the life shape, dropped | T5's three life-surrender rows |
| F23 | the retention unguarded outside the frame | the guards outside cover |
| F24 | the survival's recursion based at `t = 0` | T3, point 6 at 13; the rules test |
| F25 | the payment weight's `max` written bound first | the NaN test of the guarantee's max |
| F26 | the issue age's lower bound off by one | the bounds test, an issue age of 44 |
| F27 | the obligations' roll-forward tolerance unscaled | the million test |
| F28 | the crediting rate's `max` written floor first | the NaN test of the crediting rate's max |
| F29 | the horizon not held to a whole number of months | the horizon test |
| F30 | the rate-level check read from `t = 0`, before inception | the conventions' point sweep |
| F31 | the generator's fund a month late | T6; T2, point 9 at 60 |
| F32 | the as-ordered terminal check held to the issue value, as S's | none, at first; then the state read by value, the case added |

**Carried into the C step and after.**
- The caches, as the SecSpec's comment sizes them from the contract: `t` 0 to 913, the life
  shape from 45 to 110 bought 120 months on and the month after the frame; `k` 0 to 792, the
  pricing's policy months; `y` 1 to 66; attained ages 0 to 110, the table padded from 0.
- The timings and kinds are strings at stage E; the C step makes them int codes, and the
  chain-refusal test's second half, which refuses every other string constant, comes with
  it. S's formatted raises are kept, none in a chain cell: `shape`, `sex`, `retention_basis`
  and `claims` (`"unknown claim kind: %s" % kind`).
- The pricing's recursions, `lives_if_pm(k)` and `disc_factor(k)`, run one cell a month from
  inception and are read in ascending policy months; but `retention_shortfall_pp()`, which
  the full sweep asks before the identity's loop, reads `disc_factor(12n)` cold on the
  inheritance shape as ordered, up to 360 deep. The C step's depth test should take it.
- `obligation_pols_if` goes into the stage "EC" entry with the model, and the compiled
  conventions read it as the E conventions do.
- Two branches no committed or splice row reaches, as §6.10 records: `annuity_factor_certain`'s
  and `accum_factor`'s `i == 0.0`, and the overflow of `(1 + i)^m` (M22).
- The life guarantee's minimum of 5 years rests on `product-spec.md`'s [unverified] note; the
  menu is `Data`'s, so a source that writes shorter changes one rule and one row of
  `MALFORMED`.
- The T2 floor of 1e-9 of the single premium on the money residuals is the test's, not the
  model's; the C step's C4 compares the compiled model with this one cell by cell, where
  the two compute the same closed forms in the same order.

**Decisions for the orchestrator.**
1. The life guarantee's minimum, 5 years, held by `Data` from an [unverified] note
   (*Departures* 1). Recommendation: keep it, and say so in §6.10's *Decided*.
2. `omega_age_max` as a fifth bound Reference (*Departures* 3). Recommendation: keep it; it is
   what sizes the C step's attained-age cache.
3. T2's floor of 1e-9 of the single premium on the money residuals (*Departures* 6).
   Recommendation: accept it as a precision of T2 for products whose money residual is a
   closed form rebuilt from the opening state, and carry it to Pension and VA in the stream.
4. `check_surr_value` from `t_entry()` and `Data.mort_lines()` (*Departures* 9 and 10).
   Recommendation: accept both; neither moves a number of a twin.

*Decided,* on the builder's four questions, each as it recommended:
1. The life shape's guarantee is at least five years, refused shorter in `Data`, on
   `product-spec.md`'s note, which is [unverified]; the page says so.
2. `omega_age_max`, 110, is a fifth bound Reference beside the issue ages and the premium,
   and `proj_len()` refuses a term or guarantee that runs past it; it sizes the C step's
   attained-age cache.
3. T2 compares the money residuals (the net cash flow's, the fund's and inception's) to
   1e-9 of the single premium: the life fund's closed form is rebuilt from the opening fund
   here and from inception in S, and the two round apart by up to 1.3e-5 won on the ₩1.5bn
   point. This binds Pension's and VA's E steps, whose funds roll the same way (§4, *Settled
   by Immediate's E step*).
4. `check_surr_value` reads from `t_entry()`, and `Data.mort_lines()` reads the mortality
   file once, so that a fault is named by the file's own lines; neither moves a twin's
   number.

**Review and rework.**
- *The review* (`reviews/M15.md`). A second agent reviewed the three commits as they landed
  on `claude/dreamy-newton-23mpnk`, `4d21866` (the copy), `12917f4` (the E step) and
  `5dba886` (the fingerprint), and the plan's record of them as `78ae18d` gives it, against
  the brief, the prompt, the plan (§0, §2, §4, §5, §6.10 with its note, *Decided* and
  *Measurements*, §7), the analyst's notes, USLIB-SEC-PLAN.md §7.9 with its *Record — M11*,
  UKLIB-SEC-PLAN.md §6.7 with its *Record — M11*, JPLIB-SEC-PLAN.md §4 whole, krlib's
  template `Term_KR_SEC` with its review, and CLAUDE.md's two rules, and injected 44 faults
  into copies of its own.
  - It re-derived the committed table exactly from a plain-Python S of its own, held the
    twins to S at rtol 0 and atol 0 at every argument T1 compares and at every month of
    their frames, restated 626 rows of its own at months, on variants and under tables
    the grid lacks, each continuing S bit for bit wherever pandas reads the opening state
    back exactly, and re-ran the gate, with this record's counts. No number is wrong.
  - Its ten findings: five gaps in what the tests hold (1 to 5, the fourth with prose),
    four in prose or the record (6, 7, 9, 10) and one in the plan (8). Of its 42 faults
    (2 more were equivalent mutants of its own writing), 31 were caught and 11, H1, H2, H3,
    E2, F1 to F5, M1 and M2, passed the default run, the conventions' `Immediate_KR_SEC`
    cases and the full grid alike, under findings 1, 2, 3 and 5.
- *How each was closed*, in two commits on `d3415e7`, the branch's tip after §4's *Decided
  at the review of M15*, landed by fast-forward, the hashes as built. M15's commits had
  landed as cherry-picks, so the worktree, clean, was reset to `d3415e7` (`git reset
  --hard`) rather than fast-forwarded. The tip carries
  §4's *Decided at the review of M1* and *Settled by Medical's E step*; the model already
  met both: `Data` refuses `age_at_entry`, `annuity_term` and `duration_mth` unless whole,
  by name, before the `2**53` bound, a blank, a text or an infinity among the not whole
  (rules 4 and 7), and the assumption tables' keys the same; and the model keeps no
  year-keyed ledger and no `Data` Reference a sum is held to, `future_horizon_mth` refused
  unless finite and whole. No formula moves, and no committed number:
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` are clean on the final
  tree.

  | Finding | Commit |
  |---|---|
  | 1 to 5, 8 and 9, the tests | `2554a7f` |
  | 6, 7 and 9, prose | `e1ae3ec` |
  | 10, this record | below |

  - *Finding 1* (`2554a7f`). The life strike's K14 test, on the revised tables, where
    today's tables strike the anchor 3.835% higher than the ₩403,369.60 it carries (the
    test pins the gap to 5e-6), now reads the anchor in payment at 14 and at 330, past its
    guarantee, and holds in every month of each frame, exactly: `annuity_pp(t)` the strike
    carried; `annuity_payments(t)` the count on the books times the strike times
    `payment_factor(t)`; and `expenses(t)`, which on a point in payment is the
    annuity-period charge alone, `annuity_charge_rate()`, 0.008, of that payment. §4's
    *Settled by Term's E step*, each reader of a history column held by a K14 test, is then
    true of both cells that pay the strike.
  - *Finding 2* (`2554a7f`). Each replaced formula of
    `test_a_check_with_no_residual_over_months_fails_a_state_that_is_not_a_number` is now the
    cell's own formula but NaN at one month, the first or the frame's closing time: the
    fund, the crediting rate, the payment weight and the surrender value, which on the
    certain shape is the fund, not 0. The test holds every other month of the cell, `t = 0`
    to `proj_len()`, to the shipped value, bit for bit and in type, so that the check's
    False is the NaN's alone.
  - *Finding 3* (`2554a7f`). Each threshold is held one float past its edge, where it was
    held further out: in `MALFORMED`, the surrender rate and the survival one float below
    0, the persistency one float past 1 and the fund `nextafter(-0.01, -1.0)` on the
    certain shape, beside the cent read in the edges test; in `NOT_ISSUED`, the premium one
    float below ₩10,000,000 and past ₩5,000,000,000, the refusal printing 9999999.999999998
    and 5000000000.000001 whole; in `UNREADABLE`, the mortality rate, the commission and the
    death benefit one float below 0 and the risk premium and the annuity charge one float
    past 1. The edges test reads rule 15's edge, the anchor dead in its guarantee's last
    month, 119, which still owes that month's instalment and lets the cohort exit at
    `t = 0`, every check True, beside `MALFORMED`'s month 120 refused; and three rows
    appended to the table (`MENU_ROWS`), the certain shape for 15 and for 20 years and the
    inheritance shape for 15, the menu members no committed point and no variant held, each
    projecting its 180, 240 or 180 months with every check True. `TABLE_EDGES` gains the
    death benefit at 0 and the crediting table's rates one float above −1, the floor-only
    basis's declared rate (point 8, whose floor the `max` credits) and the representative
    basis's floor (the anchor). A new test holds the charge table's sum at its edge: the
    administration charge stepped down a float at a time to the first that leaves a fund at
    inception above 0, read by `Data.charge_rates()`, beside "charges leaving no fund",
    refused; no point projects on it, the premium's split then failing its check, as it
    should.
  - *Finding 4* (`2554a7f`). The every-state test reads a second set, the two inputs the
    module accepts on which S reaches contracts owing nothing: S point 9 at a surrender
    rate of 1 and the mortality table with the male rate at 100 at 1 (`OWING_EDITS`). On it
    `Data` refuses, by rule 15's whole message, exactly the rows owing nothing
    (`_owes_nothing`: on the life shape the annuitant dead past the guarantee, on the
    certain shape surrendered), and their S points are exactly `OWING_NOTHING`'s, named
    with why: the anchor and the 20-year guarantee dead from month 492, the life shape from
    45 dead from month 672, and point 9 surrendered from month 1. Without them the table
    reads, and no row's `proj_len()` refuses it. The test's docstring, the module's and the
    page say so.
  - *Finding 5* (`2554a7f`). `_sweep_s`, the module's one sweep, evaluates
    `STATEMENT_CELLS`, `annuity_pp_annual`, `claims_death`, `claims_lapse`,
    `claims_maturity` and `policy_year`, over the frame in cover on S's points and on the
    committed rows (from `t_entry()` there), so T2 and T3, which compare the cells S's sweep
    caches, compare them; its docstring says so, as `SPIA_US_SEC`'s and `Term_KR_SEC`'s
    sweeps do.
  - *Finding 6* (`e1ae3ec`). §6.10's *Decided* 6 carried out: `db_rate`'s and
    `annuity_charge_rate`'s docstrings and the page's *The in-force interface* say that the
    death benefit's share and the annuity-period charge, terms of the contract, are read
    after inception from the charge table as the valuation date has it, recorded rather
    than carried as columns, so that a block holding contracts issued on other terms needs
    them per point.
  - *Finding 7* (`e1ae3ec`). The `Projection` docstring and the page name `pols_if` at
    `t = proj_len()` among what a twin does not share: S's is the obligation it closes its
    frame on, which its maturity and roll-forward read (0.79495 on points 6 and 7, 0.47292
    on 8, 0.83375 on 9, 1.0 on 10), and this model's is 0.0, the contracts off the books
    from the frame's end, which reads that obligation in the last month as
    `pols_if_at(t, BEF_DECR) × obligation_if(t + 1)`; the docstring says the conventions
    assert the rest over S's frame.
  - *Finding 8* (`2554a7f`), decided by the orchestrator as the review recommends (§4,
    *Decided at the review of M15*, `d3415e7`): the money residuals' floor is 1e-13 of the
    single premium, the point's money, in the splice's `_compare` and in T4's scaling of
    the count, where it was 1e-9. The full grid passes at it.
  - *Finding 9* (`2554a7f`, `e1ae3ec`). `test_pols_if_is_the_start_of_period_count`'s skip,
    by `pols_if`'s docstring, now says on an SEC model what its `pols_if` is, "the
    contracts on the books times the probability that a payment obligation remains, not the
    count that opens the period", and its docstring says why such a model is exempt; the
    page names both skips, the count before decrements by `obligation_pols_if` and the
    count that opens the period by the docstring, and that the module holds the opening
    obligation. This record names both below.
  - *Finding 10*, this record, corrected below.
  - The module's docstring and the page's *Tests* name the new holds.
- *Corrections to the record* (`records/M15.md`, the plan's *Record — M15*), which this
  rework does not edit:
  - *What exists now*, *Around it*: "skips its `pols_if` convention" reads "skips two of its
    conventions for the model, each saying why: `test_pols_if_is_the_count_before_decrements`
    by the registry's `obligation_pols_if`, and `test_pols_if_is_the_start_of_period_count`
    by `pols_if`'s docstring, its 'payment obligation remains'".
  - *Departures and precisions* gains: "16. *Two terms of the contract are read after
    inception from today's charge table*, recorded rather than columns (§6.10, *Decided*
    6): the death benefit's share, `db_rate`, and the annuity-period charge,
    `annuity_charge_rate`; a block holding contracts issued on other terms needs them per
    point." And item 6's floor reads 1e-13 of the single premium (finding 8); its gap, "up
    to 1.3e-5 won on S point 5's ₩1.5bn", reads "up to 1.3e-5 won on the module's grid and
    2.24e-5 under the review's tables, on the same point, 1.5e-14 of its premium".
  - *Measured*: the persistency's head runs its chain plus 4 with `proj_len()` asked
    first, as the test asks it, and plus 6 on a model asked nothing, the review's protocol,
    which gives the same 5, 8, 7 and 11 for the others; the test's comment says both. The
    default parser reads point 19's `lives_if_init`, 0.9597988408934407, an ulp off, as
    ...408, no 17-digit text reading back exactly existing; T2's 1e-9 relative covers it,
    as M1's review recorded of Term's pool.
  - *Decisions for the orchestrator*, 3: decided as §4's *Decided at the review of M15*
    (1e-13).
- *The rework's faults*, 20, each injected into a copy of its own of the final tree,
  `git archive e1ae3ec`, by the review's own runner pointed at it
  (`m15/rework/faults.py`, hard links but for the file it edits, written afresh), never
  into the worktree, and run against the tests the review named. All 20 were caught by
  those tests:
  - *The review's eleven, re-run as it wrote them*:
    - H1, `annuity_payments` re-striking from today's tables: the life strike's K14 test,
      3.2 s;
    - H2, the 0.80% charge on the re-struck annuity: the same, 4.2 s;
    - H3, the strike read only inside the guarantee: the same, at 330, 3.8 s;
    - E2, `check_surr_value`'s non-life branch NaN-blind: the NaN state test, certain
      point 9, 37.1 s;
    - F1, rule 15's life threshold a month early: the edges test, its row at 119, 28.4 s;
    - F2, rule 17 at −0.015: `MALFORMED`'s fund one float below a cent below 0, 7.6 s;
    - F3, the premium's ceiling half a won out: `NOT_ISSUED`'s premium one float past
      ₩5,000,000,000, 3.4 s;
    - F4 and F5, 15 years dropped from the certain and the inheritance menus: the edges
      test's menu rows, 29.4 and 31.5 s;
    - M1, `claims_maturity` reading the surrender kind: T2 `point6-d13`, 41.2 s, the
      default module stopping at it;
    - M2, `annuity_pp_annual` weighted by the payment: T2 `point1-d1`, 15.7 s.
  - *The rework's own nine*:
    - O1, `annuity_payments` re-struck past the guarantee alone: the K14 test at 330,
      3.4 s;
    - O2, rule 17's cent given 1e-7 of slack: the fund one float below a cent, 7.8 s;
    - O3, the premium's floor given a micro-won: the premium one float below
      ₩10,000,000, 4.3 s;
    - O4, 20 years dropped from the certain menu: the edges test, 28.6 s;
    - O5, `claims_lapse` reading the death kind: T2 `point6-d13`, 33.3 s;
    - O6, the charge sum held above 1e-12: the sum's edge test, 3.3 s;
    - O7, the crediting rates held above −1 + 1e-9: `TABLE_EDGES`' declared rate one
      float above −1, 10.7 s;
    - O8, `check_av_terminal`'s certain branch NaN-blind: the NaN state test, the fund at
      the close on point 9, 32.7 s;
    - O9, the 연금연액 a month late: T2 `point1-d1`, 13.9 s.
- *The gate on `e1ae3ec`*, on the shared 4-CPU Linux machine, Python 3.13.18, each run
  alone of this agent's, five other agents' processes beside them, loads 4 to 7, `free -g`
  checked first (`scratchpad/bin/timed.py`, and `m15/rework/cputime.py`, which adds the
  run's CPU time, user and system, so that a run on the loaded machine reads against an
  unloaded one):
  - the module by default, `-m "not cython"`: 265 passed and 204 skipped (M15's 261 and
    204; the four more are the charge sum's edge test and `TABLE_EDGES`' three), peak
    1,763 MiB in each of four runs: 122.7 s wall and 121.6 s CPU (user 119.0, system 2.6),
    load 4.96 to 3.91, within KR6's five minutes and 4.5 GiB; the same tree took 253.4 s at
    load 6.9, 298.6 s at load 4.8 and 237.6 s at load 4.3 with the machine's memory short,
    the last's system time 28.5 s, the machine's, not the module's. The landed module,
    `d3415e7`'s,
    run beside it the same way: 129.0 s wall, 117.7 s CPU, peak 1,651 MiB, so the rework
    adds about 4 s of CPU and 112 MiB: the every-state test's second set, 5 s, the
    statement cells in the sweeps and the edges test's rows;
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`: 469 passed in 516.4 s,
    peak 1,765 MiB, load 6.35 to 6.02 (M15's 465);
  - krlib's suite without the SEC modules (`--ignore-glob='*test_*_kr_sec.py'`), 11 GB
    available at its start: 2,149 passed and 23 skipped in 1,190.4 s, peak 7,759 MiB, load
    5.27 to 4.73 (the branch's tip adds Medical's and Term's rework's cases to the
    conventions since M15's 2,108 and 22); the conventions' `Immediate_KR_SEC` cases, 36
    passed and the two skips, each now saying what the model's `pols_if` is;
  - `gen_sec_points.py --check Immediate_KR_SEC`: "the generated files are current", 5.9
    s, 193 MiB; `gen_sec_fingerprint.py --check Immediate_KR_SEC`: "reproduces its
    fingerprint", 11.9 s, 449 MiB; no number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared, 77 and 22 set
    aside;
  - `doccheck.py`: 597 pages, 0 warnings or errors, in 303.4 s, peak 1,777 MiB, load 3.66
    to 4.88;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files, the rework adding no
    cell;
  - the names search: no CSV changed (`d3415e7..e1ae3ec`); `names_search.py` over the
    product's five CSVs, 119 terms and with §6.10's names 137, no hit; and the 133 terms
    searched in the 408 lines the two commits add: none.
- *Landed* (`2554a7f`, `e1ae3ec`), the coordinator's checks on the branch's tip:
  `gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for `Immediate_KR_SEC`,
  current and reproduced; `check_sec_harness.py`, exit 0. Finding 10's sentence of the
  plan, §6.10 *Measurements*' "which the harness's writer handles", is corrected with this
  record: no 17-digit text reads back exactly for some opening floats, and T2's relative
  tolerance covers the ulp.

#### Record — M16, the C step done 2026-12-21, its C6 to come

To be built in two commits in a worktree of its own, after the Phase 1 fingerprint, which
M15 froze, as KR2 and §7 ask: the C step, `9966162`, on `f5804ac`, the branch's tip, landed
by fast-forward, the hash as built; and its docs with C6, not made, since the machine's 1-minute
load stayed above 2 throughout, six other agents' suites running (§7; §6.1's *Record —
M2*, *Decided* 5; *Remains*).

The work began on `26b00a5` and was rebased three times:
- onto `f7938af`, Cancer's E step, keeping both sides of `kr_registry.py`'s comment (the
  SEC models in order), the workflow, `kr_sec_support.py`, `test_model_conventions_kr.py`
  and `index.md` merging alone;
- its commit, made there as `b0d659d`, onto `d1ee7aa`, the plan alone (§6.2's M3 review
  and §4's floor rule where its two conditions part), which no test reads; paused there at
  the user's request as `3af9738`, `WIP:`, and resumed after the container's second
  restart, the fund residual's floor set by the rule as `d1ee7aa` refines it
  (*Departures*);
- onto `f5804ac`, Term's C-step rework, keeping both sides of
  `test_compiled_conventions_kr.py`'s pins (Term's all-total test 4, Immediate's two) and
  their comment, `test_model_conventions_kr.py`'s 3.11 floors (Term's at 1e-13,
  Immediate's by the twin's premium) and the workflow's 3.11 node ids merging alone. After
  it the checks the incoming change could reach ran again, and krlib's suite as the final
  gate (*Gate*).

Term's C-step review reached this step before its gate; each gap it found in Term's was
checked here and closed where it applied (*Term's review, read against this step*). One
agent built it, its context compacted once midway and its container restarted twice near
the end, every killed run re-run, injecting 34 faults, all caught (*Faults*).

| Step | Commits |
|---|---|
| The C step | `9966162` |
| Its docs, with C6 | not yet made (*Remains*) |

The C step's commit carries `model-sec.md`'s *The compiled model* but its *Speed*, as
Term's did (`test_the_runner_and_its_page_build_with_the_library_s_own_tool` holds a page
at stage EC to `python build_sec_cy.py immediate_annuity`). The C step's commit is green.

**What exists now.**
- *`Immediate_KR_SEC` at stage EC*, compiled under modelx-cython and checked against modelx.
  - `Projection` has 108 cells, keyed by `idx`: stage E's 101 less `charge_basis`, and
    `point_id` and the decoded `shape_code`, `is_life`, `is_inheritance`, `is_certain`,
    `sex_code`, `is_as_ordered` and `basis_code` (*Departures*). Its References: `idx`
    where `point_id` was, and the five codes.
  - 101 compile typed: 16 `bint`, 15 `long long`, 70 `double`; 99 of them cache in a C
    scalar or array, and the other two are the engine cells, `annuity_factor_certain(m,
    i)` and `accum_factor(m, i)`, each `double`, keyed by a float and so cached in a
    dictionary, called by no compiled formula (R14), under the registry's `"engine"`. The
    seven that stay Python are `model_point` and the two reports, `object`, the three
    validating labels, `shape`, `sex` and `retention_basis`, each `str`, and
    `crediting_basis`, a raw key, `object` by the spec (`_mx_classes.pxd`). The eleven
    checks compile, `bint`.
  - Codes: timings `BEF_NB` 0 and `BEF_DECR` 1; kinds `DEATH` 0, `LAPSE` 1 and `MATURITY`
    2. One inner width, 3, for both 2-D caches of `t`; `pols_if_at` refuses the timing 2
    inside it, `invalid timing`, and `claims` the kind 3, past it, S's `unknown claim kind:
    3`. `net_cf` keeps S's expression, its three kinds subtracted left to right.
  - `omega_age` is a float Reference since this step, 110.0, `double` compiled; the three
    age bounds and `Data`'s horizon are ints, the premium bounds and the tolerances floats.
  - `Data` has 40 cells: eight that stay Python, `input_dir` and the seven readers and
    checks of E (`model_point_table`, `mort_lines`, `mort_table`, `charge_table`,
    `charge_rates`, `crediting_table`, `crediting_rates`); and 32 int64 or float64
    vectors, arrays, extents and counts, which its docstring tables:
    - each model point attribute a projection cell reads, 16 vectors by point: the label,
      the shape, the sex, the retention basis and the crediting basis decoded
      (`point_id`, `shape_code`, `sex_code`, `is_as_ordered`, `basis_code`, −1 where the
      crediting table lacks the basis), the issue age, the premium, the term, the
      surrender rate, the count, the duration, and the four columns of opening state, the
      fund carried and the strike 0.0 where blank, the strike beside
      `has_annuity_pp_init`, 0/1 (R8);
    - the mortality table `[sex, age]`, 2 × 71, held from the table's first age, 40, with
      its first and last ages, two ints;
    - the charge table's seven rates, each a vector of 3 by the shape's row;
    - the crediting table's declared rate by basis, `decl_rate`, 2 as shipped, the bases
      numbered in the sorted order of their `basis_id`; and its 최저보증이율 bands line by
      line, `band_basis`, `band_from`, `band_to` and `band_floor`, 6 as shipped, beside
      their count, `band_count`, an int, which `min_guar_rate_py(y)` scans.
  - A compiled `Projection` ItemSpace is 543,736 bytes.
- *Beside the model:*
  - `sample_sec.py`, which runs the two reports and the eleven checks on every committed
    point, then `model_point`, the four labels, `point_id`, the two engine cells at 120
    months and 0.2% a month, and in every month and the month after the frame `age`,
    `mort_rate`, `min_guar_rate`, `annuity_pp_annual` and the three statement claims, and
    sets a recursion limit of 7,000, four times the export's measured 1,620, the deepest
    cold call, `check_av_terminal()`, rounded up to the thousand;
  - `spec_sec.py`: `t` 914, `(t, timing)` and `(t, kind)` 914 × 3, `k` 793, `y` 67 and
    `x` 111, §6.10's sizes each, derived in its comment from `issue_age_min`,
    `omega_age_max` and `future_horizon_mth`, every cell of each parameter named, and held
    there by a test; and `crediting_basis` declared `object`;
  - `run_sec.py`'s docstring saying the model compiles from its C step (M16);
  - in `model-sec.md`, *The compiled model*, in six subsections, *Speed* to come, and the
    page's status, *Run it* (`--cython`, `Projection[10]`), the block's example by
    position, `pols_if`'s definition with an unquoted code, the departures' count (the C
    step's `charge_basis`) and the tests brought to stage EC.
- *Tests.* Immediate's module gains a representation section, 16 tests and 25 cases,
  before the fingerprint; a compiled section after it, 11 tests marked `cython` and one
  that needs none, the label test on an extract; in `TestTheSplice`, C4 on the splice
  grid, marked `cython`, and the also's codes test, which needs no compiler; and beside the
  counted test, the residual floors' test. With C3, C4 and the release of
  `test_compiled_conventions_kr.py`, the `immediate_annuity` shard runs 15. The module
  collects 509, 12 of them marked `cython`.
  - The representation section: the sums' guard and its test; the life annuity's factor
    and the inception identity's present value against S's by `float.hex` on every twin,
    after what rests on no sum, each written out over the SEC twin's own terms, and each
    shown to part from S's plain loop on some point; every decode on every value; each
    reader at both ends on an extract labelled otherwise, the mortality table cut either
    side, a basis the crediting table lacks and a policy year past a basis's bands, the
    other points still projecting; the mortality array from the table's first age on a
    table moved by `2**40`; the vectors' dtypes; the docstring tables' shapes, sources and
    the *Codes* table's values; every parameterless cell a Python number; the spec's sizes
    and the cells each sizes, and the sample's limit, against their comments; the runner's
    rebuild; what the vectors cannot hold and a code no cell takes (`NOT_HELD`, 4 cases);
    four overflows against S's own `OverflowError` (`OVERFLOWS`), and four powers from a
    base that is not finite, an infinity and NaN (`INFINITE_BASES`); the life factor summed
    to an infinity at a declared rate of −0.9999785, S's infinity by `repr`, the terms
    with the carried error put back giving NaN; and each charge, rate and band vector on a
    charge table whose shapes differ in every rate and a crediting table whose bases differ
    in every band, held to the files and a twin of each shape on each basis to S's.
  - The compiled section: C4 at the contract's extremes, the reach asserted in modelx
    first (`t` 913, `k` 792, `y` 66, `x` 110), on a crediting basis of 0% (every row's
    rate 0 in every month asserted in modelx first), counting no contract, and on float
    keys (`Data`'s every array of the same dtype and values first, in modelx), at the
    infinite life factor and on the tables that move every vector, each passing
    `_immediate_c4_also`; the compiled mortality array; the refusals message for
    message (every in-force refusal, the compiled-only `IndexError`s, the code inside the
    caches, the `idx` edges, the unheld int References), the label of every refusal naming
    a point on an extract; the deepest cold call of each chain head on a 1 MiB thread and
    on the main thread, the fund at the frame's closing time, `check_av_terminal()` and
    the dispute's shortfall among them; a Reference set late; the
    runner compiled, and its refusal of a directory with no build. And C4 on the splice
    grid in chunks of 20, the full grid's 234 rows under `KRLIB_SEC_FULL=1`.
  - The residual floors (§4, *Decided at the review of M15*, as extended at the review of
    M9): every residual compared with S, and in T4, at a tenth of its check's tolerance
    (`RESIDUAL_FLOORS`, `_residual_floor`), the count's three at 1e-11, the first and the
    payment weight's times `max(policy_count(), 1)`, where they were at the harness's
    1e-9; and a test holding the floors to the shipped tolerances, each check read at the
    edge of its own by a replaced residual at 9.9 and 10.1 times its floor, on 2.5
    contracts.
  - The module's other changes: `pols_if_at(0, "BEF_NOTHING")` reads the code 2, past
    the two timings; the chain-refusal test refuses every other string constant (uklib's form
    whole); the read-beyond test's new messages, the other points still projecting; the
    NaN tests' replaced formulas read the flags; the runner-build test's stage-E block
    dropped; the docstrings at stage EC.
- *Shared files, added to in place:*
  - `kr_sec_support.py`'s product specs: Immediate's `exempt` gains `charge_basis`, and
    its comment the stage-EC paragraph;
  - `kr_registry.py`: Immediate at `EC`, `param` `idx`, its four labels under
    `"reporting"` and its two engine cells under `"engine"`;
  - `test_model_conventions_kr.py`: on Python 3.11 alone, T1's floors on Immediate's two
    money residuals, each a function of the twin, 1e-13 of its premium (*Departures*), T1
    taking a floor that is a function of the SEC twin beside a number; the comment
    corrected; and a test that holds the floors to where `sum` adds left to right;
  - `test_compiled_conventions_kr.py`: `HELD_BEFORE_THE_GUARD` pins Immediate's two guarded
    tests, 1 and 3;
  - the workflow: `cython_kr`'s matrix gains `immediate_annuity`, and the `test` job's 3.11
    step runs Immediate's two guarded tests by node id;
  - krlib's `index.md`: "as history, and it compiles"; and, in the second commit,
    *Compiled speed*'s row, to come;
  - the scaffolding's `Data.rst` and `Projection.rst`, regenerated.

**Departures and precisions.**
- *No number moved.* The E step's model as M15's review left it (`26b00a5`'s, copied before
  any change) and this one were swept by C4's expectation, the full sweep and the also, on
  the committed points and on the full splice grid, 234 rows, and every value compared bit
  for bit (`scratchpad/m16/nomove/sweep.py`, `compare.py`): 405,040 values on the committed
  points and 3,123,724 on the grid, 3,528,764 in all. All are identical but
  `annuity_pp_init()` on the 174 rows whose column is blank, 22 and 152, NaN at E and 0.0
  here beside the flag (R8). The only keys either side lacks are E's engine cells,
  `accum_factor` (6,941 and 49,476) and `annuity_factor_certain` (907 and 9,704), which
  E's `retention_pp`, `annuity_pp` and fund residual called and this model's write out,
  and which this model's engine cells give at each of E's arguments bit for bit (67,028,
  `engine_check.py`); E's `charge_basis` (29 and 234), dropped; and the eight new cells.
  `Data`'s ten cells of E are E's (`input_dir` apart, each copy its own folder). The
  fingerprint is reproduced; T1, T2 and T3 hold as at E.
- *The mortality array is held from the table's first age,* 40, not padded from 0 as
  §6.10's C list says: §4's *Decided at M2*. A table moved whole to far ages is no wider;
  the test moves it by `2**40`.
- *The floors are bands scanned,* not `[basis, policy year]` as the C list says: each band's
  basis, first and last policy years and floor a vector, which `min_guar_rate_py(y)` scans
  as S's `iterrows` does, cached by the year. An array by year would be sized by the frame's
  longest year, 66, which the contract's References give and `Data` does not read, or by
  the file's sentinel 999, which §4 refuses (JPLIB-SEC-PLAN.md §4, *Decided at the review of
  M8*); Term's premium cells are held the same way.
- *The crediting refusals name the point and not the basis.* A compiled cell holds no
  text, so `decl_rate()` says "crediting_table.csv has no basis_id for its
  crediting_basis" and `min_guar_rate_py(y)` "has no choejeo bojeung iyul band for its
  crediting_basis in policy year y", each after `point_id N:`, where E printed the basis;
  the point's row names it. Each stays the point's refusal, the other points projecting,
  and not a `Data` rule.
- *Two more powers take M22's form* than §6.10's C list names (the accumulation and the
  fund's closed form): `annuity_factor`'s `v ** (k + 1)`, which a declared rate and floor
  just above −1 overflow over a life frame (−0.9999999 a year, `v` 3.83, past the largest
  float at its 529th power), and `annuity_pp`'s certain discount `(1 + j) ** (−m)`, which
  −0.99999999999 overflows over the 360 months of a 30-year term (8.25 at its 337th); and
  the certain and inheritance branches of the fund's residual, which no accepted input
  reaches first, the chain's own power raising before them. The accumulation overflows at
  1e31 a year over a 10-year term (383 at its 120th) and the fund's closed form at 1e7 a
  year (3.83 at its 529th, month 611 of the anchor's frame). Four
  `OVERFLOWS` cases hold the reachable four against S's `OverflowError`; four
  `INFINITE_BASES` cases hold the finite-base half on an infinite rate and on NaN.
- *`omega_age` ships as a float,* 110.0, as jplib's Term made its window and prognosis
  floats (JPLIB-SEC-PLAN.md §4, *Settled by Term's C step*): the life frame computes with
  it; `int(omega_age)` in `proj_years()` and `proj_len()`'s term check is the one kept
  Python call, of a double, once a point. The bounds, read by refusals alone, stay ints,
  and the compiled model truncates or refuses their unheld values as each is set
  (`UNHELD`, 14 cases).
- *`charge_basis()` is gone,* the shape's row being the code itself, and the spec exempts
  it by name in T1 (`kr_sec_support.py`); the seven charges read `data.<rate>()[shape_code()]`.
- *The strike's flag is what the life annuity reads,* `has_annuity_pp_init`, where E read
  `duration_mth_init() > 0`; `Data`'s rule 19 makes the two the same on every accepted
  table. The fund carried is 0.0 where blank, read only in payment.
- *`check_net_cf_resid` is written on cells,* S's `net_cf` expression rebuilt from the
  same cells, where E read `result_cf()` (R17).
- *Two sums are Neumaier loops,* `annuity_factor`'s and `check_annuity_basis_resid`'s,
  each held to S by `float.hex` on every twin, the representation test showing S's plain
  loop part on some point of each.
  - On Python 3.11, S's `sum` adds left to right, and T1 parts at atol 0 on the five life
    twins: the factor (5 values, at most 7.4e-16 relative), the strike, the payments, the
    fund, the expenses, the liability and `net_cf` (2,990 to 3,000 values each, at most
    1.2e-12 relative, the fund near 0), each within T1's 1e-9; and two residuals that
    round about zero, `check_av_roll_fwd_resid` (2,745 values, at most 7.2e-7 won, 3.0e-15
    of the twin's premium) and `check_annuity_basis_resid` (7 values on twins 1 to 5, 9
    and 10, at most 3.8e-6 won, 2.8e-15 of the premium), which T1's 1e-9 relative cannot
    hold. A floor in won the same on every twin cannot sit inside each twin's check,
    `val_tol` times its premium, 1e-5 won on twin 4, and above both partings, so T1 takes
    a floor that is a function of the SEC twin, `immediate_money_floor`, 1e-13 of its
    premium, a tenth of its checks' tolerance, under `if not SUM_COMPENSATES`, and
    `test_immediate_s_floors_hold_exactly_where_sum_adds_left_to_right` holds the scope. At
    E both models summed with `sum`, so this is the C step's.
  - Two tests are guarded, and run on 3.11 by node id: the guard's own, 1 assertion before
    the guard; the sums, 3.
- *The residuals' floors are a tenth of their checks' tolerances* (§4, *Decided at the
  review of M15*, as extended at the review of M9, which binds this step): the count's
  three, at the harness's 1e-9 at E, are 1e-11, the count's roll-forward and the payment
  weight's times `max(policy_count(), 1)`; the money's three stay 1e-13 of the premium,
  `check_net_cf_resid`'s times `max(policy_count(), 1)` (the same on every committed point,
  each counting 1); and the fund's is 6e-13 of the premium (below). The largest partings
  the full grid measures, every comparison with
  S the module makes under `KRLIB_SEC_FULL=1` (`scratchpad/m16/partings/partings_plugin.py`
  over 495 tests, the twins', the spliced rows' and the future rows' residuals at rtol and
  atol 0): the fund's, 5.38e-14 of the premium, S's own rounding of 5.4e-6 won at month 791
  of variant 14, the female life from 45, against this model's 0.0 at its opening (1.34e-5
  won the largest in won, 8.9e-15 of S point 5's ₩1.5bn at 360); the count's and the
  payment weight's 1.11e-16, ninety thousand times inside their floors;
  and the survival's, the cash flow statement's and the identity's S's to the bit wherever
  compared. So the fund's two conditions part: a tenth of its check's tolerance, 1e-13 of
  the premium, lies 1.86 times above its largest parting, under the rule's ten, and §4, as
  refined at `d1ee7aa` on this step's report, floors it at ten times the parting, 6e-13
  of the premium, below the check's 1e-12 (`PARTED_FLOORS`); the floors' test holds the
  figure above a tenth of the tolerance and below the tolerance, and reads each check at
  0.99 and 1.01 of its own tolerance. E's residuals are this model's bit for bit (*No
  number moved*), so the margin was the E step's.

**Faults.** Each fault was injected into a scratch copy of krlib, its tools and the
workflow (`scratchpad/m16/fault/faults.py`), one at a time, never into the worktree, and
each run was held to the test meant to catch it; the 31 that need no build were run
again, all on a copy of the final tree (`faults_modelx.py`, `results_modelx.json`), and
the two on a build of their own each in one `heavy.sh` call of its own; the floors'
three again after the fund's floor was set. 34 were injected; all 34 were caught.
- *A sum's compensation dropped,* each of the two Neumaier loops added plainly: the life
  annuity's factor and the inception identity's present value. The sums test, each before
  its guard ("a sum here is not its terms added as sum() adds them from 3.12"), so that
  Python 3.11 catches it too.
- *A reader unchecked on one side:* `mort_rate_at_age` without its lower bound, which
  numpy reads at a negative index, the table's other end. The readers' test, its refusal
  below the cut table not raised. *A reader one past its end:* `min_guar_rate_py`
  admitting the policy year after a band's last. The readers' test, the refusal at year
  21 of the ended basis not raised.
- *A cache one too small:* `t` 913, and `k` 792, in the spec. The spec's derivation test,
  each. And, on a build, `x` 110 with its derivation left alone: C3, "Projection.
  mort_rate_at_age: a cache of (111,), where spec_sec.py gives (110,)". The sample reaches
  every cache's last index on the committed points, the anchor from 45 to the limiting
  age and its copy bought 120 months on among them, so mx2cy enlarges a cache one short
  to the sample's reach, and C4 at the extremes passes it; C3 reports the cache that is
  not the spec's (`spec_faults`). There is no size the sample does not reach, so the
  brief's "a size one short where the sample does not reach it" has no instance here.
- *The sample's limit off its comment,* 6,000. The sample's test.
- *A vector of another dtype,* `sex_code` float64, and *a dtype misstated in `Data`'s
  docstring,* `band_count` an int64. The dtype test, each.
- *A numpy scalar returned,* `point_id()` unconverted. The parameterless test, on all 29
  points.
- *A decode off S's reading,* the certain and inheritance shapes' codes swapped. The
  decodes test: point 9's `shape_code()` 1 where S's text gives 2, and the inheritance
  point's 만기보험금 0.0 where S's is ₩100,000,000.
- *The mortality array padded from age 0.* The array test, on the table moved by `2**40`:
  `MemoryError`, 16.0 TiB.
- *A code the also leaves out:* `MATURITY` dropped from `_IMMEDIATE_CODED`. The codes
  test, on every row (82).
- *A timing no cell takes, accepted,* `pols_if_at` returning 0.0 for it. The refusal test
  of what the C step cannot take.
- *The guard inverted,* `SUM_COMPENSATES` negated. The guard's own test. *The 3.11 floors
  where `sum` compensates,* their condition inverted. The floors' scope test.
- *A guarded test's node id dropped from the 3.11 step,* *an assertion moved past the
  guard* and *the pin of the guarded tests off by one.* The conventions' 3.11 test, each.
- *Immediate's shard missing from `cython_kr`.* The conventions' shard test.
- *The also dropped from a C4 call,* the extremes' comparison. The conventions' static
  test.
- *`point_id`'s `2**53` bound dropped.* The label test, at exactly `2**53`: the frame's
  refusal named the label where `Data`'s was due.
- *An int bound set to a fraction,* `issue_age_min` 45.5. The spec's derivation test.
- *A residual's floor at its check's tolerance,* `roll_fwd_tol`'s 1e-10, *the fund's floor
  at its check's tolerance,* `PARTED_FLOORS`' 1e-12, and *a check's tolerance unscaled by
  the count,* `check_pols_roll_fwd`'s. The floors' test, each, the last at 0.99 of its
  tolerance on 2.5 contracts.
- *The finite-base half dropped* from `retention_pp`'s power. The infinite-base test:
  `TypeError: exceptions must derive from BaseException` where S returns NaN.
- *A basis refusal naming the position,* `idx + 1`. The label test on an extract.
- *The factor's finite guard dropped,* the carried error added back whatever it is. The
  infinite-factor test: `'nan'` where S's factor is `'inf'`.
- *A charge vector filled in another shape's order,* `risk_prem_rate`'s inheritance and
  certain rows swapped, and *the bands' bases numbered in reverse.* The moved tables'
  test, each: the inheritance shape's rate 0.0152 where the file's is 0.0147, and the
  band vectors naming the bases the other way round; on the shipped tables both pass.
- *The crediting rate's `max` reading the floor first.* The read-beyond test: on a point
  whose basis the table lacks, `result_cf()` refused with the floor's message where the
  declared rate's is due.
- *A power without M22's form,* `annuity_factor`'s `v ** (k + 1)`. The compiled refusal
  test, on a build: compiled, `annuity_factor()` on the anchor at a declared rate of
  −0.9999999 returned `nan`, its infinite terms added, where modelx raised
  `OverflowError`; the modelx overflow test, Python's power raising either way, could not
  see it.

**Carried into later products.** Every later krlib C step does as Term and Immediate did,
and reads what Immediate found that the plan does not say.
- *Found here, which the plan does not say:*
  - *A residual in money takes a floor that scales with the point's money wherever it is
    compared,* in the module and, on Python 3.11, in T1: a number the same on every twin
    cannot sit inside every twin's check and above every parting when the twins' premiums
    span 500 times, ₩10,000,000 to ₩5,000,000,000. T1 now takes a floor that is a function
    of the SEC twin beside a number; Pension's and VA's C steps, whose residuals are in
    money, read Immediate's `immediate_money_floor` as the form.
  - *§6's lists of M22 powers are not complete,* as Term found: Immediate's named two;
    reading every `**` against the domains the crediting table accepts found two more, the
    life factor's discount and the certain annuity's, each reached by a rate just above −1.
  - *A refusal that printed text names the point instead,* the point's row naming the
    text, where a compiled cell holds none (the crediting basis's two refusals).
  - *Cython's `max` of two C numbers evaluates its last argument first,* where Python's
    evaluates its first: where both arguments are cells that can refuse, each is read
    into a local first, in S's order, and the compiled refusal test sees it otherwise (a
    `max` whose second argument is a local or a constant needs nothing). A local that
    holds `int()` of a double is a Python object compiled, which C3 refuses: such an
    `int` stays inline.
  - *An engine cell is written out where it is read* in its own order of operations, and
    kept for S's tests and T1; the sweep that shows no number moved then compares its
    values at E's arguments separately, since no compiled formula caches them.
  - *The stack:* Immediate's deepest compiled chain, the fund's at the life shape's
    longest frame, needs 144 to 152 KiB here, under Term's 232 to 240: its frame from
    inception is 792 months to Term's 852, and its cells smaller. The export's need is the
    deepest cold call of every cell the last month and the closing time read, not the
    chain heads named first: here `check_av_terminal()`, four frames past the fund's
    chain.

**Decisions for the orchestrator.** None open. The two this step reported were decided
when it resumed: the fund residual's floor follows §4's rule as refined at `d1ee7aa`, 6e-13
of the premium against the 5.38e-14 measured, set so with its three figures in the
module's comment; and Python 3.11's T1 floors may be a function of the twin.

**Term's review, read against this step** (`reviews/M2.md`, sent to this step at 00:56;
each gap it found in Term's C step checked here before the gate):
1. *A cell reached under a module and swept on every point* (Term's finding 1): this model
   has no module. Every `**` was read against the domains `Data` and the frame accept:
   the three monthly conversions' bases, `1 − w`, `1 − q` and `1 + i`, are 0 or more
   (`Data` holding the surrender rate and the mortality rate to 0 to 1 and the crediting
   rates above −1); the life factor's `v ** (k + 1)`, the certain annuity's `(1 + j) **
   (−m)`, the retention's `(1 + j) ** m` and the fund residual's four are in M22's form;
   the two engine cells are called by no compiled formula. None goes complex at an
   accepted input, and no cell off a shape reads a power of another shape's.
2. *The recursion need measured on the deepest cold cell* (finding 2): at first the
   sample's comment named the fund's chain at 1,616. Every cell the last month or the
   frame's closing time reads was then called cold on a fresh ItemSpace of the export and
   its depth measured by a profile hook (`scratchpad/m16/scripts/depth_all.py`, 1,106
   calls over seven rows), and each of the 93 calls of a depth of 1,570 or more, the
   deepest's 1,602, bisected in a child of its own (`reclimit_wide.py`): `check_av_terminal()`, which reads the fund
   at the frame's end, needs 1,620, the fund there 1,618, the fund in the last month and
   the discount at the frame's end from inception 1,616, the count's roll-forward residual
   1,614, the obligation and the payment weight 1,610. Four times 1,620 rounds up to
   7,000, the limit already set; the comment names the deepest, and the stack test calls
   `check_av_terminal()` and the fund at the closing time cold too.
3. *A total at an infinite total* (finding 3): no test reached either Neumaier loop at an
   infinity. At a declared rate and floor of −0.9999785, which the crediting table
   accepts, S's life factor on S point 4 with a 66-year guarantee sums to an infinity, no
   power passing the largest float; the new test holds this model's factor to S's
   infinity by `repr`, the strike's 0.0 and `result_cf()` to S's, and shows the terms
   with the carried error added back give NaN; a compiled C4 case holds the row. The
   fault dropping the guard is caught (*Faults*). The identity's sum, the annuity's
   present value, is finite on every accepted row: its terms are at most the premium's
   order where the factor is finite, and 0 where it is infinite.
4. *A total's order where it shows* (finding 4): neither sum's order shows on any row
   found. Summed compensated in S's order, in reverse and sorted, the two sums agree bit
   for bit on the 20 twins and variants (`order_check.py`), on 1,440 random accepted rows
   at six declared rates from −2% to 8% (360 life factors and 1,080 identities,
   `order_search.py`) and on 900 inheritance and certain rows at declared rates and floors
   near 0 of either sign (`order_search2.py`), whose worst condition number, the sum of
   the terms' magnitudes over the sum's, was 10.2. The factor's terms are positive at
   every accepted input, and the identity's are the annuity's present values, of one sign
   unless the inheritance shape's interest changes sign with the rate, and then far from
   cancelling; a compensated sum of a condition number near 1 is the exact sum correctly
   rounded on all but a vanishing share of rows. So the order is no fault a test here can see, and the bits test
   holds the compensation itself, a plain loop parting on some twin of each.
5. *Every array on inputs that move it* (finding 5): the shipped charge table gives five
   of its seven rates to every shape and the other two to the inheritance and certain
   shapes alike, and the crediting table gives both bases the same bands and floors, so a
   vector filled in another shape's or basis's order passed every test. A new test reads a
   charge table whose shapes differ in every rate and a crediting table whose bases differ
   in every band, holds each vector to the files and a twin of each shape on each basis
   to S's in every cell, and a compiled C4 case holds the twins on those tables; faults
   filling `risk_prem_rate` in another shape's order and numbering the bands' bases in
   reverse are caught. The mortality array was held on a table moved by `2**40` and by
   sex at every age already.
6. *A refusal of a Reference written as an int* (finding 6): each Reference a refusal
   prints has a refused case written as an int (`NOT_ISSUED`): the age bounds at 46 and
   79, the premium bounds at 20,000,000 and 4,000,000,000, `omega_age` at 88 and
   `omega_age_max` at 109, each beside the float; the tolerances' refusals are of values
   not finite, which no int is.
7. *The compiled-only list* (finding 7): every cell inside its cache that reads past
   another's was listed but the pricing's survival at the `k` cache's last month, which
   on the anchor reads the mortality table past the `x` cache through the monthly rate;
   `lives_if_pm(792)` joins `pricing_factor(792)`, `mort_rate_mth_pm(792)` and the count's
   roll-forward residual at 913 (every cell reading `t + 1` asked at 913 on four rows:
   only that residual reads past the cache, the others answering 0 first).
8. *A kept `int` of a double noted in its cell* (finding 8): `proj_years()` noted it;
   `proj_len()`'s term check now does too.
9. *The default module's time* (finding 9): *Measured* gives every run with its load.
10. *The floors on Python 3.11* (finding 10): no count residual parts there, and the two
   money residuals that do are floored at a tenth of their checks' tolerance on each twin,
   1e-13 of its premium; the module's own comparisons floor every residual at a tenth of
   its check's tolerance (*Departures*).
And two defects the review's checks led to, found in this step's first compiled run,
before its gate: C3 found `annuity_term()`'s local `v`, an element passed through `int()`,
kept as a Python object (Term's own first build found the same), now read as the element
and converted at the return; and the compiled refusal test found the crediting rate's
`max(decl_rate(), min_guar_rate_py(y))` raising the floor's refusal compiled where modelx
raises the declared rate's, on a point whose basis the table lacks: Cython's `max` of two
C numbers evaluates its last argument first. Each argument is now read into a local
first, in S's order, and `proj_years()`'s `max` the same; a fault reading the floor
first is caught by the modelx refusal test too.

**Measured.** On the shared 4-CPU Linux machine (Intel Xeon, 2.10 GHz), Python 3.13.18,
gcc 13.3.0, modelx 0.33.0, modelx-cython 0.1.0, Cython 3.3.2, numpy 2.5.3, pandas 3.0.5,
the 1-minute load 2 to 7.7 throughout, other agents' suites, fault runs and builds beside
every run; each figure `scratchpad/bin/timed.py`'s (elapsed, the children's peak RSS, the
load at start and end):
- *A build* takes 122 s to 183 s, each the call of C3's test that makes it, its checks
  seconds of it: 183.4 s (load 4 to 7.7), 122.2 s (3 to 6), 147.7 s (4.2 to 8.1) and 161.8
  s (8.0 to 4.7), the last two the gate's shards.
- *Stack* (`scratchpad/m16/scripts/stack_bracket.py`, 8 KiB steps, each head cold on a
  row of its own, the shard's build): the fund's chain, in the last month and at the
  frame's closing time, and `check_av_terminal()`, ran on 152 KiB and not on 144, on the
  life shape from 45 to 110, now and 120 months on; `net_cf`, the survival and the
  persistency on 144 and not on 136; the pricing's survival and discount on 136 and not on
  128; the 30-year inheritance and certain shapes' heads on 112, the bracket's floor. The
  test's own bracket: 160 KiB to 2,048 ran, 64 to 128 not, and the main thread ran. The
  export's needs, *Term's review* 2 above; the sample's reports 128.
- *No number moved*: each sweep 16 to 19 s on the committed points and 121 to 128 s on
  the grid, its peak 260 MiB.
- *Python 3.11* (`scratchpad/m2/venv311`, 3.11.18, modelx 0.33.0, pandas 3.1.2, numpy
  2.4.6): on 3.11 `test_model_conventions_kr.py`'s Immediate cases and the floors' scope
  tests, 67 passed and 3 skipped (the three `pols_if` conventions the registry's
  `obligation_pols_if` and `pols_if`'s docstring set aside, as on 3.13), in 40 to 50 s;
  before the floors, T1 failed on the two money residuals above, 252 values apart at T1's
  tolerance (`scratchpad/m16/scripts/t1_parts.py` and `t1_resid311.py` list every value
  apart at atol 0 and each residual's largest per twin). The two guarded tests: the
  guard's passes, the sums skip at the guard naming 3.11, in 11 to 14 s.
- *The default module's time*, every run beside other agents' work (J6, KR6; the review
  of the Close's second part): 160.1 s at a load of 3.5 to 4.0 (288 passed, before the
  floors' test); 221.5 s at 3.6 to 5.2, under the partings plugin, which compares every
  residual again; 176.8 s at 3.5 to 3.7 on the rebased tree (291 passed); 236.6 s at 7.3
  to 5.1 after the review's tests (293 passed, 204 skipped, 12 deselected); and on the
  final tree 200.6 s at 5.4 to 5.2 (the same counts). Each peaked at 1,774 to 1,776 MiB.
  The slowest, at a load near 7, is 1.27 times inside five minutes, just outside the
  hour's 1.25 (J6, the review of the Close's second part), and the module stands near
  J6's edge: the next cut would take the every-state test's 13.7 s or the moved tables'
  11.1 s (the representation section's sixteen tests, 25 cases, take 49 to 55 s alone at
  a load of 5 to 6, the moved tables' and the sums' the largest of them), each a case of
  the full grid's kind, its rows moved to `sec_full`.

**Gate**, on the C step's tree (`9966162`'s, and before the last rebase its predecessors'), the
runs after the last change to a file each reads; each `scratchpad/bin/timed.py`'s, other
agents' runs beside every one:
- `KRLIB_REQUIRE_CYTHON=1 KRLIB_CYTHON_SHARD=immediate_annuity python -m pytest -m cython
  lifelib/libraries/krlib/tests -q`: 15 passed, 657.2 s, peak 1,756 MiB, load 4.2 to 8.1
  (C3's call with the build 147.7 s, the refusals 85.7 s, the extremes 75.8 s, the splice
  grid's C4 70.4 s, the moved tables' 47.7 s; the stack's warning: ran on 160 KiB to
  2,048, not on 64 to 128, and on the main thread); with `KRLIB_SEC_FULL=1`, 15 passed,
  542.0 s, peak 1,829 MiB, load 8.0 to 4.7 (the splice grid's C4, 234 rows, 169.7 s; C3's
  call 161.8 s). The same with `KRLIB_CYTHON_SHARD=toolchain`: 1 passed, 66.2 s, 382 MiB,
  and with `KRLIB_SEC_FULL=1` 1 passed, 51.1 s, 373 MiB, each at a load of 4.3, on
  `d1ee7aa`'s tree.
- The module by default, `-m "not cython"`: 293 passed, 204 skipped, 12 deselected, 200.6
  s, 1,774 MiB (*Measured*), and again with the fund's floor set, 153.5 s at a load of 4.0,
  1,775 MiB; on the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`:
  497 passed, 12 deselected, 513.5 s, peak 1,777 MiB, load 2.8 to 3.5, under 2 GB and so
  run without a slot, as the coordinator's rule has it.
- krlib's suite without the SEC modules, `-m "not cython"`, `--ignore-glob='*test_*_kr_sec.py'`,
  in one `heavy.sh --big` call, as the final gate, on `f5804ac`'s tree, the commit
  `9966162`: 2,284 passed, 17 skipped, 7 deselected, 1,331.1 s, peak 6,585 MiB, load 2.6
  to 2.1. (An earlier run, on `f7938af`'s tree before the review's last changes, gave the
  same counts in 1,735.8 s.) Between them the conventions' Immediate cases ran in one
  slot: 76 passed and 3 skipped (49.5 s, 1,274 MiB) on `d1ee7aa`'s tree, and after the
  rebase onto `f5804ac`, with every case of both conventions modules tied to no model, 86
  passed and 3 skipped (46.4 s, 1,218 MiB).
- Python 3.11 (`scratchpad/m2/venv311`): Immediate's conventions cases and the floors'
  scope tests, 67 passed and 3 skipped (32.8 s on `d1ee7aa`'s tree, 27.8 s on
  `f5804ac`'s, 1,169 MiB), the three skips the `pols_if` conventions the registry's
  `obligation_pols_if` and `pols_if`'s docstring set aside; on `f5804ac`'s, krlib's five
  node ids of the 3.11 step, Term's three and Immediate's two, 2 passed and 3 skipped
  naming 3.11 (39.9 s, 992 MiB); the two guarded tests by node id, 1 passed and 1 skipped naming
  3.11, 18.1 s, 347 MiB.
- `gen_sec_points.py --check Immediate_KR_SEC`: "the generated files are current" (5.1
  s); `gen_sec_fingerprint.py --check Immediate_KR_SEC`: "reproduces its fingerprint"
  (7.6 s).
- `check_sec_harness.py`: exit 0; krlib's copy agrees with uslib's outside the product
  specs, 149 statements compared, 77 and 47 set aside; uklib's and jplib's too.
- `doccheck.py`: 609 pages, 0 warnings or errors, 322.2 s, peak 1,772 MiB;
  `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files after the two pages it
  regenerated; `md_lint.py lifelib/libraries/krlib`: 0.
- No CSV changed, so no names search on the inputs was due. The 48 terms drawn from
  immediate annuity's `sources.md`, its fourteen carriers and banks, their products and
  the press it cites, in Korean and romanized (`scratchpad/m16/names_terms.txt`), searched
  case-insensitively and NFKC-normalised in the 4,676 lines the commit adds: none. The
  test module writes CSVs only into temporary directories, and its policy ids name no
  one.

**Remains.**
- *C6, the docs commit* (§7: the bench waits for a quiet machine). When the 1-minute
  load can stay below 2: `bash /tmp/claude-0/s/320316467262/scratchpad/m16/bench_driver.sh`
  (`W` the tree to time, by default this worktree; it builds the model once into
  `scratchpad/m16/bench_build` through `heavy.sh`, then waits for a load below 2 and no
  other bench, and runs `python tools/bench_sec_cy.py krlib/immediate_annuity --build
  ... --json ...` until three runs have every engine's run start below 2, writing
  `scratchpad/m16/bench/run_N.{json,md,err}` and `valid_N`). Then fill
  `/tmp/claude-0/s/320316467262/scratchpad/m16/speed_template.md` from the three valid
  runs, medians and ranges, into `model-sec.md` as *The compiled model*'s *Speed*, after
  *What it refuses*, and its row into krlib's `index.md` *Compiled speed* table, which
  Term's C6 brings; and commit as `Immediate_KR_SEC docs: C6, the compiled speed` with the
  attribution lines.
- Nothing else: every gate item above passed on the C step's tree.

---

## 7. Order and milestones

**The template first.** Term goes through both of its steps before any other product starts
(M1, M2), as jplib's did. It has the renewal and the premium of the term under way, history a
Reference reprices, the count chain, a companion of a length a Reference decides (the 부활
pool), the waiver, and five timing codes, so it puts D8's companion machinery and the K14
tests through krlib's harness before the larger products need them. What it finds that binds
later products goes into its record, under *Carried into M3 and after*.

**Then three streams,** one product at a time in each, each product E then C (KR2):

- **Savings and protection:** WholeLife → CI → Child (M3–M8). WholeLife is the account
  chassis, with the 부활 pipeline, the loan and the basis per point; CI adds the post-CI
  cohorts and the blocked pricing recursions to an account of the same kind; Child, the
  payer's waiver and the in-utero months on a 1,201-month frame, goes last.
- **Third sector:** Medical → Cancer → LTC (M9–M14). Medical is the chassis with history
  alone, its premium path; Cancer adds the diagnosed cohorts, a companion S's formulas size;
  LTC the annuity cohorts, one the point sizes.
- **Annuity:** Immediate → VA → Pension (M15–M20). Immediate is the payout chassis, SPIA's
  count with an opening `pols_if`; VA adds the funds per fund and a payout phase; Pension,
  the largest at E, with two phases and a re-based declared-rate path, goes last.

**Landing** is jplib's (§7 there). A product adds what it needs to the shared files
(`kr_sec_support.py`, `kr_registry.py`, `conftest.py`, the two conventions suites, krlib's
`index.md`, the workflow) where it belongs, and reformats nothing already there. Each step is
built in a worktree of its own, rebased onto the branch as it stands, and its gate run on the
rebased tree before it lands.

| # | Milestone | Content | Gate |
|---|---|---|---|
| M0 | Phase 0 | §3: tools, registry, harness and its check, conventions, configuration, CI; the S-side items | every S model of the six libraries green unchanged; uslib's, uklib's and jplib's SEC conventions, harness tests and `--check` tools unchanged; doccheck zero; the toolchain shard green here |
| M1 | Term E | §4, §5; `Term_KR_SEC` at stage `"E"`, the pool's companion; the fingerprint frozen after | T1–T6 and the conventions green; krlib's suite; doccheck zero; `gen_sec_points.py --check` |
| M2 | Term C | stage `"EC"`, `sample_sec.py`, `spec_sec.py`, the compile tests, Term's `cython_kr` shard | C1–C5 green here; C6 in `model-sec.md`; `gen_sec_fingerprint.py --check` |
| M3, M4 | WholeLife E, C | as M1, M2; the 부활 pipeline; the basis per point; the EPV loops | as M1, M2 |
| M5, M6 | CI E, C | as M1, M2; the post-CI cohorts' companion; the pricing blocked by year | as M1, M2 |
| M7, M8 | Child E, C | as M1, M2; its note's states | as M1, M2 |
| M9, M10 | Medical E, C | as M1, M2; the premium path as history; the trend's clock | as M1, M2 |
| M11, M12 | Cancer E, C | as M1, M2; the diagnosed cohorts' companion | as M1, M2 |
| M13, M14 | LTC E, C | as M1, M2; the annuity cohorts' companion; the basis per point | as M1, M2 |
| M15, M16 | Immediate E, C | as M1, M2; the opening `pols_if` and its registry key | as M1, M2 |
| M17, M18 | VA E, C | as M1, M2; the funds per fund; the payout pair | as M1, M2 |
| M19, M20 | Pension E, C | as M1, M2; the two phases; the declared-rate paths re-based | as M1, M2 |
| M21 | Close | krlib's `index.md` speed table, README and MERGE lines; the carried items settled | every gate of §7 on the final tree |

M1 runs alone. The streams' first E steps, M3, M9 and M15, start once M1 has landed,
beside M2, since an E step needs the E template alone; each stream's first C step, M4,
M10 and M16, waits for M2, whose C template it follows. M3–M8, M9–M14 and M15–M20 run as
the three streams. (jplib ran M1 and M2 alone; this departs from it to keep three streams
busy while the C template is built, and holds every C step to it all the same.) While a
stream's C step waits for M2, the stream's next product's E step may start, so that E steps
run ahead of C steps: VA's, M17, started once Immediate's E step had landed. Each product's
C step still follows its own E step and M2. A C step lands without its C6, the bench needing a
load below 2 that six agents sharing the machine do not leave; the benches run together, one
at a time, when the machine is otherwise idle, at the latest at the Close, each product's
*Speed* and `index.md` row committed then (§6.1, *Record — M2*, *Decided* 5).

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
- **K21 — The conventions' memory** (I8). krlib's conventions module peaks at 6.78 GiB before
  any SEC model, against every product module's 2.3 GiB or less, and each SEC model's twin
  adds an S model and an SEC model to its sweep. Each step measures the module's peak with
  its model registered; where a run here would crowd the machine, the suite is run module by
  module and the record says so. CI's `test` job runs every library in one process and has
  passed with it; a peak that grows past a runner's memory is the first thing to read there.
  With `WholeLife_KR_SEC` registered the module rose to 7.09 GiB, its `WholeLife_KR` cases
  alone to 6.66 GiB, the S twins' sweeps held all ten; T1 now releases each S twin once its
  pair is compared (`4f224e9`), and those cases peak at 4.36 GiB and the module at 6.71 GiB,
  the S models' own sweeps, held across the module, setting it. On this shared machine a
  reviewer's suite was killed by the kernel three times beside other agents' runs, so each
  agent now starts the suite or the conventions only with 9 GB free and no other agent's
  conventions run active.
- **K22 — Stacks at the landing rule** (I4). Pension's survival chain is estimated at 314 to
  342 KiB compiled, Child's at 266 to 312 and VA's count at 297, against jplib's 320 KiB rule
  for landing before a
  dispatched run (*Decided at the review of M12*); CI's pricing recursions need blocking by
  policy year to come under it. Each C step measures before it lands, and blocks by policy
  year where the measure lies over.

## 9. Decisions to confirm

Each has a recommendation, and each is taken as recommended (Status). Items 1 to 8 are
jplib's §9 items of the same number for a fourth library.

1. **Sequence (KR2).** Each product E then C, back to back, after Term's two steps as the
   template, in the three streams of §7. *Recommended.*
2. **The harness (KR3).** A fourth copy, `kr_sec_support.py`, held to uslib's by
   `tools/check_sec_harness.py` in CI; krlib's tests read no other library's harness.
   *Recommended.*
3. **Future new business (D4).** On all ten, with a horizon of 120 months. *Recommended.*
4. **The clocks of inputs (D7).** Expense inflation moves to the valuation clock wherever S
   inflates an expense; any rate, return or scenario path moves from S's policy clock to the
   valuation clock, each restated and future row reading its own re-based copy as FIA's do,
   the twins unchanged: Pension's 공시이율 paths (§6.8). Medical's medical cost trend moves too,
   its step kept at the policy anniversary and counted from the valuation date (§6.4). Every
   schedule, table and basis fixed at issue stays on the policy clock, and VA and Immediate,
   with neither inflation nor a path, move nothing (§6.9, §6.10). *Recommended.*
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
10. **History as opening state** (K14), wherever a note finds it: Term's premium of the term
    under way, which a `Projection` Reference reprices too; WholeLife's loan and 금리연동형
    account; CI's loan and cohort nominals; Medical's premium path; Cancer's shares and premium
    factor; LTC's frozen annuity amounts; Pension's payout amount, 평가액 and struck table;
    VA's and Immediate's struck annuities. *Recommended.*
11. **The basis fixed at issue is the point's** (K17, I3): WholeLife's 예정이율,
    최저보증이율 and 가산금리; CI's 예정이율 and loan rate; LTC's 예정이율 and 해약공제 basis;
    Pension's 최저보증이율 ladder and annuitant-table vintage. Each is a model-point column,
    named for the S Reference or table value it replaces, equal to S's on every generated
    row, with a K14 test that projects a point whose basis departs from it. VA's fee stack and
    ladder stay model-wide (§6.9). *Recommended.*
12. **A module that ships off keeps its state**, where S tracks and publishes it whatever a
    switch says: Term's 부활 pool, on every point in force. *Recommended.*
13. **A stock in payment is a count beside `policy_count`**, not a ratio to it: CI's
    post-CI cohorts, VA's annuitised count, LTC's annuity cohorts, WholeLife's waived strand.
    *Recommended.*
14. **S's count is a model-point column** (M0). Seven krlib S tables gain `pols_if_init`, 1.0
    on every point, read by the `pols_if_init()` cell each already has, every number bit for
    bit; `Cancer_KR_S`'s cell takes the voided share off it as it does now. The four copies
    of the harness stay as they are. *Recommended.*
15. **An opening `pols_if` has a registry key of its own** (§6.10). `Immediate_KR_S`'s
    `pols_if` is the obligation open at the start of the month, on SPIA's count, neither
    `BEF_DECR` nor uslib's closing measure. `kr_registry.py` gains `obligation_pols_if`,
    which the conventions confine to `Immediate_KR_SEC`, as uslib's confine `closing_pols_if`
    to `SPIA_US_SEC`. *Recommended.*
