# delib SEC models — the plan, and its record

**Status:** closed 2026-12-27. All ten models run in force and compile, each with its
tests, its page and its runner. Each was reviewed by a reader who had not built it (§6), and
what the reviews found is mended or on the page. The close is done (§7, *Record — M21*).
Every gate below is one Linux machine's. GitHub's are on pull request 58, where the Tests
workflow first ran on this work.

**Goal.** Beside each of delib's ten `<Name>_DE_S` models, a `<Name>_DE_SEC` that adds two
things and changes nothing else:

1. **E** — it projects from a **valuation date**, and takes policies already in force there,
   policies issued at it and policies to be written after it, as `basiclife/BasicTerm_SE`
   extends `basiclife/BasicTerm_S`;
2. **C** — it **compiles** under modelx-cython, as `basiclife/BasicTerm_SC` does, and
   computes compiled what modelx computes.

On a point issued at the valuation date, an SEC model computes what its S model computes,
cell by cell. The S models stay as they are.

---

## 0. How this plan relates to the three before it

uslib, uklib and jplib each took this road, and their plans record what every step found:
USLIB-SEC-PLAN.md, UKLIB-SEC-PLAN.md and JPLIB-SEC-PLAN.md. This plan adopts them by
reference. What they settled binds here in its final form, jplib's where the three differ,
unless this plan says otherwise:

- USLIB-SEC-PLAN.md's decisions D1–D13, with the compile rules R1–R17 of D11, and its tests
  T1–T6 and C1–C6;
- UKLIB-SEC-PLAN.md's U1–U8;
- JPLIB-SEC-PLAN.md's J1–J8, and the recipe its records built up (its §4 and §5).

Where they name an artefact of their own library, read delib's:

| uslib | uklib | jplib | delib |
|---|---|---|---|
| `<Name>_US_SEC` | `<Name>_UK_SEC` | `<Name>_JP_SEC` | `<Name>_DE_SEC` |
| `tests/us_registry.py` | `tests/uk_registry.py` | `tests/jp_registry.py` | `tests/de_registry.py` |
| `tests/sec_support.py` | `tests/uk_sec_support.py` | `tests/jp_sec_support.py` | `tests/de_sec_support.py` |
| `tests/test_model_conventions.py` | `…_uk.py` | `…_jp.py` | `tests/test_model_conventions_de.py` |
| `tests/test_compiled_conventions.py` | `…_uk.py` | `…_jp.py` | `tests/test_compiled_conventions_de.py` |
| `tests/test_<product>_us_sec.py` | `…_uk_sec.py` | `…_jp_sec.py` | `tests/test_<product>_de_sec.py`, over `tests/de_sec_cases.py` (§5) |
| `USLIB_SEC_FULL`, `…_REQUIRE_CYTHON`, `…_CYTHON_SHARD`, `…_REQUIRE_DOCUTILS` | `UKLIB_…` | `JPLIB_…` | `DELIB_…` |
| the jobs `cython_us`, `sec_us` | `cython_uk`, `sec_uk` | `cython_jp`, `sec_jp` | `cython_de`, `sec_de` |

A milestone named bare, M0 to M21, is delib's (§7).

**krlib's plan** was carried out beside this one and landed on main first, on 2026-12-26.
What its first run on GitHub and its close settled for every later step (KRLIB-SEC-PLAN.md
§4) is taken here too: no test rests on how pandas' parser rounds a number it reads; C2
compares at 1e-10 (G3); a child process's output is read in an encoding both ends share,
which here is ASCII alone; a witness that rests on the platform's last bits is not asked of
another platform; an index that restates its pages' speeds is held to them, by a test; and
the gate that builds the docs reads the build with `tools/check_anchors.py`.

**What is leaner here.** The three earlier plans built each product's tests, records and
reviews from scratch, and each product paid for the ones before it. Three things are written
once in delib instead: the tests every SEC model takes (`de_sec_cases.py`, §5), the recipe
in its final form (§4), and each model, whose formulas are written compilable from their
first line rather than rewritten at the C step (§4).

---

## 1. Findings that shape this plan

**F1. The S models keep three clocks.** Six count `t` from issue, and open the frame of a
point already in force late, at the policy month it has reached: KLV (point 10 at month
168), RV (6 at 240, 14 at 96), FRV (6 at 96), Index (8 at 96, 13 at 48), Sofort (10 at 156),
RLV (8 at 144) and Pflege (11 at 240, 12 at 336). Three count `t` from a valuation date
already: BU (points 6 and 7, 180 and 200 months in force), Basis (6, 7 and 8, by
`duration_init` in years) and Riester (`duration_init` on most points). No S model takes a
policy part-way through a policy year where its chassis is annual, and none takes one to be
written later.

**F2. Five chassis are annual.** KLV, RV, Index, Basis and Riester credit, charge and
declare once a policy year, in cells of a year `k`, and pay and decrement by month. A
valuation date mid-year falls inside a cell. It is the crux of those five (§4, *Mid-year*).

**F3. Declared paths are keyed four ways**: by policy year (KLV's *Überschusssätze*, FRV's
fund scenarios, Index's caps), by projection year (Basis's and Riester's declarations), by
calendar year (RV's declared rate, off the contract's `issue_year`) and by entry cohort
(Sofort's surplus scale). Which of them move with the valuation date is D7's question,
settled for delib in §4, *The valuation clock*.

**F4. Sums.** The S models add with `sum()`, which from Python 3.12 carries the rounding of
each addition to the next. A compiled cell adds in a loop. uslib, uklib and jplib wrote the
compensation out in their loops and held it to the bit; delib does not (§4, *Sums*).

**F5. Two S defects stood in the way of any SEC model** and were fixed at M0 (§3): caps
written bound first, which read a NaN as certain death, and counts that did not scale with
the policy count. Defects met since are recorded in the product's note, and the S model is
changed only where a fix moves no shipped number.

---

## 2. Decisions

Each is JPLIB-SEC-PLAN.md's of the same number, J1–J8, taken to delib.

### G1 — Name, place, derivation

`<Name>_DE_SEC` lives in `products/<product>/` beside `<Name>_DE_S`, and reads the S model's
assumption CSVs in place. Its own inputs are `model_point_table_sec.csv` and any companion
named `*_sec.csv`, every row generated by `tools/gen_sec_points.py` from the S model and its
table, none typed. Beside them stand `model-sec.md`, `run_sec.py`, `sample_sec.py` and
`spec_sec.py`.

### G2 — Sequence: a product at a time, E and then C

The model is written in its compiled form at once. The E step's tests, T1–T6, are run and
settled first; then the fingerprint is frozen with `tools/gen_sec_fingerprint.py`; then the
C step's, C1–C6, are run, and `tools/bench_sec_cy.py` times the three engines. The registry
entry goes straight to stage `"EC"`.

### G3 — The harness is a copy, held by a tool

`de_sec_support.py` is uslib's `sec_support.py` under a name of delib's own, with delib's
product specs between two marker lines. `tools/check_sec_harness.py`, a step of CI's `test`
job, holds each library's copy to uslib's outside those lines. No test of delib reads
another library's file (CLAUDE.md).

Three names differ, and `DIVERGENCES` in the tool says why. A fingerprint freezes the cash
flows and the counts behind them, `result_cf` and `result_pols`, which every SEC model of
the other libraries has by month. delib's S models name their second report after what it
holds, and half set it out by policy year: `FINGERPRINT_REPORTS` names delib's, and
`_point_frames` takes of them those a model has by month. And `FINGERPRINT_RTOL` is 1e-10
and not 1e-12, as in krlib, where the owner decided it on the first run on macOS: a monthly
decrement subtracts a power from 1, which magnifies the last bit the platform's `pow`
returns. `RLV_DE_SEC`'s first month of deaths parts by 4e-12 on a libm that rounds otherwise
(§7).

### G4 — One set of tools

`tools/sec_libraries.py` knows the tag `_DE_`, so `gen_sec_points.py`,
`gen_sec_fingerprint.py`, `build_sec_cy.py` and `bench_sec_cy.py` serve delib as they serve
the others. `build_sec_cy.py` ships at delib's root, byte for byte the other libraries' own.

### G5 — Registry and conventions

`de_registry.py` carries the SEC keys, `twin`, `stage`, `param`, `reporting`,
`reporting_columns`, `python_calls`, `engine` and `closing_pols_if`.
`test_model_conventions_de.py` and `test_compiled_conventions_de.py` ask of every registered
SEC model what an SEC model must do.

### G6 — Tests: a core by default

A product's module runs a core of its splice grid by default, in five minutes or less, and
the rest under the `sec_full` marker, which skips unless `DELIB_SEC_FULL=1`. CI's `sec_de`
job sets it on Linux.

### G7 — CI: two jobs of delib's own

`cython_de` runs the compile tests, a shard to a product, and `sec_de` the product modules,
a module to a leg. The `test` job leaves out every `test_*_de_sec.py`, and its Python 3.11
step stays shared: delib gives it no node id, since delib holds no sum to `sum()`'s own
bits.

### G8 — Documentation

Each product's `model-sec.md` says what running in force changes and how the model compiles,
in `RLV_DE_SEC`'s sections. delib's `index.md` and `README.md` name the SEC models at the
close, and `tools/gen_scaffolding.py` writes their pages. `MERGE.md` covers uslib, uklib and
jplib, and `README.md` says that it has not been revised for delib, but for §4, where it
names both of a product's models, as it does krlib's.

---

## 3. Phase 0 — the shared files (M0)

**Item 0, the S side** (`cd03ff7`). Every cap of an S model has its bound second,
`min(q, 1.0)`, so that a NaN reaches the cash flows (`test_mortality_caps_de.py`).
`pols_if_init` is read from the model point table in all ten models and scales every flow
(`test_policy_count_de.py`), and the acquisition charge falls on the policies issued. BU's
and Riester's tables gain a `policy_id`. The product tests hold their own model's inputs
without refusing a second model's beside them, and write to `tmp_path`. No value of any cell
moved on any shipped point.

**Item 1, the tools** (`9fd81bf`): the tag, the checker's fourth copy, `build_sec_cy.py` in
the library, `select_libraries.py`'s gate.

**Item 2, the harness** and **item 3, its tests** (`de_sec_support.py`,
`test_sec_support_de.py`, `test_check_sec_harness_de.py`).

**Item 4, the toolchain test** (`test_cython_toolchain_de.py`), which compiles a stand-in
model.

**Item 5, the hooks** in `conftest.py`: the markers `sec_full`, `cython` and `docutils`, the
compile shards, and a skip that fails where a job says the tool must be there
(`test_conftest_de.py`).

**Item 6, the workflow**: `cython_de`, and with M1 `sec_de`.

**The conventions** (`6dcca2b`): the generic suite serves both families, and gains the SEC
section.

**Record — M0.** With no SEC model registered, delib's conventions: 289 passed, 11 skipped;
the rest of its suite: 1,106 passed, 14 skipped; the harness check: three copies agree with
uslib's; each sister library's suites that read a changed file passed; the docs build's
baseline is 585 pages without a warning.

---

## 4. Per product: the recipe

`RLV_DE_SEC` is the template. Copy its shape, its docstrings' sections, its page's sections
and its files, and change what the product changes. The rules below are the earlier plans',
in the form delib uses.

### Names and clocks

- `t` counts months from the valuation date and `duration_mth(t) = duration_mth_init() + t`
  months from issue, in closed form. `duration_mth_init()` is the `duration_mth` column: the
  policy months **begun before the valuation date**, not those completed. It is 120 for a
  policy whose tenth anniversary is the valuation date, whose premium is month 0's; 121 for
  one whose tenth anniversary was two weeks before it, and is paid; 1 for one issued two
  weeks before it.
- `t_entry() = max(0, -duration_mth_init())`. `is_active(t)` is `t >= t_entry() and
  duration_mth(t) < end_mth()`: a month before the valuation date is no part of the
  projection, and nothing is counted there on a policy in force either. `proj_len()` is
  `end_mth() - duration_mth_init()`.
- `policy_count()` is the column. `pols_if_init()` is it on a point in force and 0.0 on any
  other; `pols_new_biz(t)` is it where `is_active(t)` and `duration_mth(t) == 0`.
  `pols_if_at` takes `BEF_NB` beside S's timings, and `pols_if(t)` is `pols_if_at(t,
  BEF_DECR)`.
- Acquisition cost and initial commission fall on `pols_new_biz(t)`, never on `t == 0`.
- An event of the contract, a paying term, a guarantee window, a premium cycle, a *Storno*
  year, reads the policy clock.
- **No policy month is passed as `t`.** Where S reads a monthly cell at the policy month
  `12 y`, or a schedule at a month of its own, SEC has a cell of a policy year,
  `<cell>_y(y)`, `y` 0-based, or of a policy month, whose parameter is not named `t`. A cell
  of S's that takes a year keeps S's letter where the year keeps S's meaning; where S's year
  counts from the valuation date, as Basis's and Riester's `k` do, SEC's is the policy year
  `y`.
- Before issue and past the frame every count, and so every flow, is an exact 0.0, and no
  table is read.

### The opening state

- **History is a column** (K14): what the contract has already given, fixed or counted, and
  today's basis cannot give back. A premium, a tariff factor or an annuity struck at issue,
  an account, a locked-in guarantee, what lapses have taken. Its name is that of the cell it
  opens with `_init`; S's own column is used where S has one.
- **Every column is measured at one instant**: the start of month 0, before any event of
  that month. An anniversary, a premium or a declaration that falls on the valuation date is
  the projection's first event, made at today's References. A credit S makes at the end of a
  policy year belongs to that year's last month, so a policy valued on its anniversary opens
  after it, as S's own in-force points do.
- **Per policy, or a share.** A column of an amount is per policy in force. A column of a
  state the policies in force are divided between is a share of them, 0 to 1, named
  `pols_<state>_init`. A share of the *issued* cohort that a per-policy value reads is a
  chain of its own with a column of its own, never a ratio to the count. Only `policy_count`
  scales the flows; where a count can outlive the lives, as annuities running on in their
  guarantee period do, it is a count of its own, `Cases.count_columns` names it, and it
  scales too.
- **A premium or an annuity a tariff derives at issue is given in force**, in S's own column
  where S has one that says so. `Data` refuses a policy in force without it: solved again on
  today's basis it would reprice the book.
- **So is each factor of it that a tariff table holds.** The *Ratenzahlungszuschlag*, read
  from a table by the payment mode alone, is today's tariff, and a policy in force keeps the
  one it was written with. A row the contract picks by an id of its own (`cost_id`,
  `charge_id`, `tariff_id`) is the contract's, and needs no column.
- **Cohorts** a scalar cannot hold, claims by duration, are a companion file `*_sec.csv`
  keyed by `point_id` and the cohort's age, generated by the spec's `companions`. Its reader
  refuses a point the table lacks, a repeated key and an entry on a policy not in force.
- Every other row holds 0 in every opening column, which `Data` checks.

### Mid-year, on an annual chassis

A policy year's own events stand at its two ends. What S does at the start of policy year
`y` (the premium, its charges, a *Zulage*, the index election) is done, for the year under
way, by the valuation date, unless the date is the anniversary itself; what S does at its
end (interest, bonus, the index credit) is still to come. So for a policy opened mid-year at
`y0 = duration_mth_init() // 12`:

- the opening column of an account holds the balance **after** the year's opening events,
  S's `…_at(y0, AFT_PREM)` or its like, and the SEC cell returns the column at that instant;
- a year-end credit reads it as S reads its own, for the whole year;
- what the year fixed when it opened (a cap, a budget, an election, a declared rate already
  granted) is a column where the projection still reads it;
- the balance before the year's opening events is history: no formula reads it, and the
  splice leaves it at `y0` (`Cases.year_exempt`).

On an anniversary the column holds the balance before the year's events, which are then
month 0's.

An **aggregate** S carries across a year (a fund of paid-up policies) is restated on the
policies in force at the later of the anniversary and the valuation date, and decremented
over the months left.

### The valuation clock

Expense inflation, and any declared or market path, is dated by the valuation date (D7): two
policies in force side by side are credited one declaration. So:

- expense inflation reads `t`;
- a rate credited at the end of policy year `y` is read at the valuation year of the month
  it is credited in, `(12 * (y + 1) - 1 - duration_mth_init()) // 12`, 0-based; for a policy
  whose year is under way that is year 0, today's declaration;
- a monthly path is read at `t // 12`, or at `t`;
- a declaration that sets what a policy year is billed or paid, a *Beitragsverrechnung* or a
  surplus annuity, reaches a policy at its next anniversary. The year under way, the months
  with `12 * duration(t) < duration_mth_init()` on a policy in force, keeps what it opened
  on, a column;
- a path dated by the contract's own calendar, RV's `issue_year + k`, a mortality trend from
  a birth or a conclusion year, an entry cohort's scale, stays on the policy clock: those
  dates are the policy's.

S reads some of these paths by policy year, so on a restated row the two clocks part. The
splice compares them through `Cases.sec_inputs`, which gives each row a scenario of its own
shifted by its source month, or on level paths (`Cases.edits`), with a test of the shift
beside it.

### Compiled form

- **Inputs are vectors.** `Data`'s readers check whole files and return pandas tables;
  `Projection` reads int64 and float64 arrays one element at a time, `data.x()[idx]`. No
  cell of `Data` or `Projection` takes `len()` of an array, slices it, loops over it or
  passes it to numpy, but the reader-side cells that build one. A table keyed by more than a
  number becomes an array indexed by integers, padded with NaN, and the one cell that reads
  it refuses an index outside the file at both ends, naming the point.
- **Text is decoded in `Data`**, in the vector it selects; a text that selects nothing is
  refused there, naming every point. Labels stay as `Projection`'s reporting cells, which
  return the table's text whatever it is.
- **Timings, kinds and states are int References** in capitals, named as S's strings, with
  `ALL` for S's `kind=None`. Every other Reference is lower case. A parameter is a float,
  even one S wrote as an int; an int Reference is a bound, or a count that sizes a loop.
- **Every cell returns one type** on every branch: a Python int, float or bool, held by
  `int()`, `float()` or `bool()` where it is read from a vector. No cell returns a tuple, a
  list, a text, a Series or `None` but the reporting cells. A tuple or a list of S's becomes
  a cell for each element, or a loop.
- **Calls are positional**, no cell takes a float parameter or a default, and no cell holds
  a lambda, a closure or a generator expression. The builtins `Projection` may use are
  `int`, `float`, `bool`, `abs`, `min`, `max` and `range`; `math`'s functions through a
  module Reference.
- **A value from a vector used in a subscript is held as read**, in a local without `int()`,
  and a row index is computed in a local before the subscript.
- **`min(value, 1.0)`, `max(value, 0.0)`**: the value first, so that a NaN is not a bound.
- **No Python exception C would not raise.** A power that can overflow, a division by zero
  and a root of a negative are refused by name, or their inputs bounded so that they cannot
  occur.
- **One cell a month** on every chain that recurses through `t - 1`, and **no far read**: no
  cell reads beyond `t + 1`. The base of a chain is `t_entry()`.
- **The deepest chain needs 320 KiB of C stack or less**, measured here, as
  JPLIB-SEC-PLAN.md §4 has it: a Windows build has needed up to 3.2 times what gcc's does,
  and has 1 MiB. The ten need 116 to 316, at 130 to 226 bytes a month:

  | Index | RLV | KLV | BU | FRV | Pflege | Basis | Riester | RV | Sofort |
  |---|---|---|---|---|---|---|---|---|---|
  | 116 | 124 | 132 | 148 | 200 | 248 | 272 | 292 | 300 | 316 |

  `Sofort_DE_SEC`'s frame is the longest, 1,452 months on the books. A cell more on a chain
  of a hundred years has to be measured again before it lands.
- **No cell on a recursive chain formats text**: `raise ValueError("invalid timing")` alone.
- **Caches are sized** by parameter name in `spec_sec.py`, from the contract's bounds, which
  are References `proj_len()` refuses a point past. Two-dimensional caches of one outer size
  share one inner size. A parameter whose range differs takes a name of its own.

### Refusals

- `basis_ok()` refuses every float Reference that is not a finite number inside its domain,
  by name, in the words `"<name> must be a number from <a> to <b>, not <value>"` or
  `"… a number, <a> or more, not …"`; `proj_len()` reads it first, and every report and
  check reads `proj_len()` first. Where a model's basis lies in tables, their readers do the
  same.
- `Data.model_point_table()` checks its columns by one table of rules, then the rules
  between columns, whole table at once, naming every point at fault (RLV's form, word for
  word).
- Each assumption reader refuses a missing column, a value that is no number or outside its
  range, a repeated key and a gap in a run of ages or years, naming the lines or the key.
- `proj_len()` refuses a point the contract does not issue, against References that also
  size the caches, and a point at or past the end of its cover.
- What S raises without a name, a `KeyError` on a table, a division by zero in a tariff, is
  refused by name where the point's columns or the tables decide it.
- **What contradicts is refused, and what nothing reads is not.** Opening columns that
  cannot hold together are refused by name: a rate in per cent, a bill above the premium it
  is part of, a zero where a policy in that state has an amount. A column no cash flow of
  the point reads is not asked for: a premium once the paying term is over, a second life on
  a single one, whose columns may be blank, and whose blank does not fail another point's
  reader. `Cases.unread` lists these.

### Sums

A sum is a loop, left to right, with no compensation. So SEC parts from S in the last bits
of an amount built on a sum, about 1e-13 relative, and the comparison's 1e-9 absorbs it, but
in a cell that is itself a rounding about zero, an identity's residual or a reserve the
equivalence makes zero. Those cells, and no others, are entered in `TWIN_FLOORS` with a
floor of 1e-9 or what the amounts need. The compiled model is held to modelx's numbers bit
for bit, since both run the same loop.

### Files of a product

`<Name>_DE_SEC/{__init__.py,_system.json,Data/__init__.py,Projection/__init__.py}`;
`model_point_table_sec.csv` and companions, generated; `run_sec.py`, `sample_sec.py`,
`spec_sec.py`, `model-sec.md`; the `SecSpec` in `de_sec_support.py`; the registry entry and
its `INPUT_FILES`; `tests/test_<product>_de_sec.py`; `TWIN_FLOORS`; the shard and the module
in the workflow. No input file names a company or a product (CLAUDE.md): the generator
composes its texts from S's keys.

---

## 5. The tests

`tests/de_sec_cases.py` holds the tests every SEC model takes, once. A product's module
describes its product in a `Cases`, takes the set by subclassing `SecTests`, and adds what
only that product needs. The conventions modules hold what they ask of every registered
model.

| | What it holds | Where |
|---|---|---|
| T1 | each new-business twin equals S in every cell the two share, at every argument S's reports evaluate, to 1e-9 relative and no floor but `TWIN_FLOORS`' | the conventions |
| T2 | an S point restated in force at month `d` continues S's projection, every cell S has, to the end; and at every eleventh month, or every one on the full grid, opens on S's month. It cannot say the opening state is complete, since S's past ran on today's basis: `Cases.held` looks for what today's basis still moves | `SecTests` |
| T3 | a policy issued `k` months on is S's projection `k` months on, behind exact zeros | `SecTests` |
| T4 | 2.5 times the count is 2.5 times every flow and moves nothing per policy; nothing is counted before the valuation date; every check closes on no policy and on a million, and fails a residual that is NaN | `SecTests` |
| T5 | each refusal, by its whole message, and what is not asked for | `SecTests`, from the module's `CASES` |
| T6 | the committed inputs are what S generates; the fingerprint is reproduced | `SecTests` |
| C3, C5 | every cell is typed, no Python object in a formula, no pandas in `Projection` | the compiled conventions |
| C4 | compiled equals modelx, bit for bit on x86-64: on the committed points (conventions), and on the splice grid, at the contract's extremes and where the caps bind (the module) | |
| C6 | the speed of the three engines, `tools/bench_sec_cy.py`, one bench at a time at a load below 2 | recorded on the page; the compiled conventions hold the index's table to the pages |

`Cases` documents each field. Beyond RLV's, a product may name: `policy_years`, the letter
of S's year cells, whose history the splice then leaves; `year_exempt`; `count_columns`;
`moves` and `checked`, for a column or a check that needs a point of its own; `past`;
`full_stride`; `frame_atol`.

**What a product's own module must add** is what its note's *Crux* names: a test whose
opening column departs from what today's References would give, for each kind of history;
the valuation clock's shift; each cap and floor at equality and past it; what the S model
did that SEC refuses.

**Residuals** are compared at an absolute floor of 1e-9 in the splice: a residual is the
rounding of a sum about zero, and rounds anew on a restated row.

---

## 6. Per-product notes

| § | Model | S's clock | In force in S | Chassis | E | C | Crux |
|---|---|---|---|---|---|---|---|
| 6.1 | RLV | from issue | point 8 | monthly, level premium | M1 | M2 | the guaranteed premium against today's declaration |
| 6.2 | KLV | from issue | 10 | annual reserve, monthly flows | M3 | M4 | surplus history; the declaration on the valuation clock |
| 6.3 | RV | from issue | 6, 14 | annual account, monthly payout | M5 | M6 | mid-year account; annuities in payment and in guarantee |
| 6.4 | FRV | from issue | 6 | monthly account | M7 | M8 | units and charges; the fund path; a deep monthly chain |
| 6.5 | Index | from issue | 8, 13 | annual account, monthly index | M9 | M10 | the index year under way |
| 6.6 | Basis | from the valuation date | 6, 7, 8 | annual | M11 | M12 | policy years from issue; the paid-up fund; survivor annuities |
| 6.7 | Riester | from the valuation date | most | annual | M13 | M14 | the *Zulage* in flight; conversion; calendar years |
| 6.8 | Sofort | from issue | 10 | monthly, two lives | M15 | M16 | a count that closes; lives and guarantee; the tariff's solver |
| 6.9 | BU | from the valuation date | 6, 7 | multi-state, by claim duration | M17 | M18 | claim cohorts; the first-order chain at issue |
| 6.10 | Pflege | from issue | 11, 12 | multi-state, by *Pflegegrad* | M19 | M20 | grades, *Karenz* and the escalated annuity; the tariff's chain |

Each note gives what S carries across a valuation date and where the product's work lies;
each record, what was built and what it measured.

### 6.1 RLV_DE_SEC — Risikolebensversicherung (M1, M2)

**Opening state.** `prem_gross_level_pp_init`, the guaranteed *Bruttobeitrag*;
`prem_freq_load_init`, its *Ratenzahlungszuschlag*; `risk_margin_rate_init`, the mortality
margin in it, which the declaration returns a part of; `prem_paid_pp_init`, the
*Zahlbeitrag* of the policy year under way, which holds to its end and which the shock lapse
compares the next with; `lapse_cum_init`, the share of the issued cohort lapses have taken.

**Clocks.** Everything is the contract's but expense inflation. Today's declaration reaches
a policy in force at its next anniversary; today's tariff does not.

**Record — M1 and M2.** `3fce85e`. Twenty-three points: fourteen twins, seven restated in
force, two issued later. Bit for bit with modelx compiled, on the committed points, the
splice grid, the contract's longest frames and where the caps bind. The compiled model ran
11 times as fast as its export and 386 times as fast as modelx, on the machine of that day;
the page has the close's figures. The module: 132 tests in its default run and 8 compile
tests, and 22 more on the full grid.

**Review.** The template was then reviewed by a reader who had not built it, before a
product copied it. Every number it had been tested for held: sixty random points issued at
the valuation date and 153 restated or issued later are S's, a projection written from the
notes alone reproduces 64 policies in force to 1e-15, and compiled equals modelx on
twenty-four invented tables. What the tests could not see was wrong, because S's past is
today's basis:

- the *Ratenzahlungszuschlag* of a policy in force was read from today's table, so a new
  surcharge repriced a guaranteed premium: now `prem_freq_load_init`;
- today's declaration reached the bill at month 0 rather than at the next anniversary, and
  the shock lapse compared months twelve apart, so that it fell on part of a policy year;
- `duration_mth` was described as months completed, while month 0 was billed as the next to
  begin;
- impossible opening states ran, a margin in per cent or a premium per instalment among
  them, and legitimate ones were refused: a premium of 0 after the paying term, a blank
  second life;
- `pols_if(-1)` ran a policy in force back to its issue;
- and four statements of the page were not exact.

Each is mended in the model, held by a test, and a rule of §4. The module now runs 142 tests
by default, 8 compile tests, and 22 more on the full grid. Of the twenty-three faults put
into the model one at a time, twelve before the review and eleven after it, twenty-two fail
a test. The other changes no number: without its test for `is_opening_year(t)`,
`shock_lapse_factor` compares the bill under way with itself, and is 1.0 all the same.

What the reviews of the other products found was looked for here as well. A
`rating_factor`, a *Rechnungszins* and three multiples given in per cent passed, and are
refused; and the page now says how a contract changed since its issue is entered, what
widening the contract's bounds takes, and what the bill is of a policy whose anniversary is
less than a month ahead.

### 6.2 KLV_DE_SEC — Kapitallebensversicherung (M3, M4)

**Chassis.** `k` is the policy year from issue. The first-order reserve and the present
values are closed loops by policy year; the surplus account, the bonus sum and the terminal
bonus roll by policy year; premiums, claims and the count run by month.

**Opening state.** Three values fixed at issue: `prem_gross_pp_init`, the guaranteed
*Bruttobeitrag*; `prem_freq_load_init`, the surcharge on it; and `unisex_share_1st_init`,
the male weight of the first-order rates the tariff was struck on. Four the declarations
have made since: S's `av_sur_pp_init` and `bonus_si_init`; `term_bonus_pp_init`, the
terminal bonus accrued; and `surplus_credit_pp_init`, the credit of the last anniversary,
which *Beitragsverrechnung* takes off the bills of the year under way. And `bfz_si_pp_init`,
the *beitragsfreie* sum of a policy already paid up, whose minimum test was decided at the
conversion. S opens the last three at 0 on its in-force point, and so does that point's
twin.

**Clocks.** `surplus_rate_table` is keyed by scenario and policy year: on the valuation
clock, at the credit's month. `deckrv_table`'s ceilings are the issue year's, and so is the
floor under the surrender value: § 169 Abs. 3 VVG's from 2008 on, and half the net reserve
before, which the library's reference R36 asks for and S, whose oldest contract is of 2012,
does not do. `inflation_factor(k)` is S's by policy year and SEC's on `t`.

**Crux.** The reserves of a policy in force are struck on the basis of its own premium. The
point carries that basis, its `rechnungszins`, `rating_factor`, `zillmer_on` and, through
`cost_id`, its *Zillmersatz*; but the blend of the sexes is a Reference in S, today's
tariff, and a contract written before 21 December 2012 has none. So it is a column, as in
`Endowment_JP_SEC`. The net premium needs none: it follows from the basis. The surplus
accounts are constant within a year, so mid-year needs no column beyond those. S pays no
renewal commission in the first projected year of a point it opens in force, since its test
is on `k_start()`: SEC pays it, and the twin leaves `commissions` and the cash flows of that
month to a test that states the difference (`Cases.twin_departs`).

**S's own, for the owner to decide.** First, a surrender under the *Bonussystem* forfeits
the *Bonussumme*: § 169 Abs. 7 VVG owes the surplus already allotted beside the
*Rückkaufswert*, and `surr_value_pp` pays nothing for it. S's point 8 is surrendered for
37,870.06 € at the end of its twentieth year, and 6,860.32 € are lost beside them; of all
its surrenders, weighted by their rates, the model pays 7,967.46 € and loses 1,046.39 €. No
*Rückkaufswert* is held to the death benefit, as Abs. 2 has it: point 14 is surrendered for
20,279.67 € when a death pays 18,000 €. Under *Beitragsverrechnung* a credit that finds no
bill is paid nowhere, the excess over a premium, all of them after the last one, and the
last policy year's: 850.00 € of point 9. `beta_shock`, `lapse_gap_a` and `ref_rate` are
declared and described, and no cell of S reads them, so neither lapse loading moves
anything. A `bfz_year` equal to `policy_term` whose election fails counts the cohort out
twice in the last month, as a surrender and at the *Ablauf*. SEC computes the same in all
five, and says so on its page. A `bfz_year` past `policy_term` divides by zero in S, and is
refused in SEC.

**Precedents.** `Endowment_JP_SEC`, `WholeLife_US_SEC`, `WP_UK_SEC`.

**Record — M3 and M4.** Twenty-seven points: fourteen twins, eleven restated in force, two
issued later. Bit for bit with modelx compiled, on the committed points, the splice grid,
the contract's longest frames and where the caps bind. The module: 196 tests in its default
run and 8 compile tests, and 35 more on the full grid. Seventy-two faults were put into the
model one at a time. Sixty-nine failed a test. The other three were the last credit asked
for on anniversaries alone, a text refused where nothing reads it, and a tolerance of the
cash flow that does not grow with the count. Each now fails one added for it.

Beyond the tests, thirty random S points in 203 rows, issued at the valuation date, restated
in force and issued later, are S's cell by cell and compile bit for bit. And a second
projection, written from the notes and the page and not from the model, gives the cash flows
of 270 random points to 2e-15 of the sum insured. 190 of them are in force, on premiums,
surcharges, blends and balances that are not today's, which S cannot open on, and 150 of any
year of conclusion from 1995 on.

**The nine kinds.** The reviews of FRV, Sofort and RV found errors of nine kinds that a
builder's own tests do not see, and this model was held against each. Five were here:

- § 169's floor was given to a contract of any year, as S gives it. It goes by `issue_year`
  now;
- an opening value no flow reads was replaced by 0 where it was out of range, so that a
  check which reads it passed. It is handed on as given, and a premium below 0 is refused,
  since the reserves read it when no bill does;
- a guarantee of 0.25, a declared rate of 0.9 or a `rating_factor` of 150, each in per cent,
  was projected. The bounds are now 0.1, 0.2 and 10;
- the page left out of what reaches a policy in force that its reserves read
  `mort_table.csv` and the `alpha_rate` of its row. It lists every Reference and every
  column now, and a test holds the list to be whole;
- the page had the balances be the last anniversary's. A policy whose next anniversary is
  less than a month ahead has begun a multiple of 12 months, and no month makes that
  anniversary's credit, so they are those of anniversary `duration_mth // 12`. The page also
  says what an extract gives that has them before the close, and how a contract is given
  whose *Ablauf* is less than a month ahead.

The page also says how to state a contract whose sum, premium or terms have changed since
issue, as its parts, since the *Beitragssumme* and the net premium are formed from the
point's present ones. No share here counts an exit twice. No column holds a premium paid, so
a payer by instalment is asked for the whole of the last credit, whatever its bills have
used of it, and for nothing else of its own. And the tolerances were right: a test now fails
each check on a fault of a euro on a contract, at one contract, a million and a thousand
million.

**Review.** The model was also reviewed by a reader who had not built it, as it stood before
that check. The projection held: twenty-five random policies reopened at 114 later months on
their own state, and sixty random rows projected apart from the model, agree to 1e-15;
compiled equals modelx bit for bit on fifty invented points; and every number on the page is
the model's. Beside the floor and the ranges above, it found:

- the *Bonussumme* a surrender forfeits, which SEC repeats and the page had among the lesser
  of S's habits. It comes first there now, and above;
- half a year's premium taken for a year's, and the whole term's too. `Data` asked no more
  than that the premiums pay for the smaller of the guaranteed sums, discounted. Now
  `proj_len()` holds a premium that runs to the net premium of the contract's own basis,
  which a right one is 6 to 29 % above, and to twice it, in modelx and compiled;
- a contract with ten increases of 5 %, which one row values at 33,314.89 € for 27,568.63 €.
  The page says how each change of a contract is entered, an increase as a contract of its
  own, and what its parts do to the expenses of a policy;
- an `issue_age_min` of 25, the youngest age the product is issued at, which refused
  contracts any older book holds. It ships at 18, and the page names the three bounds and
  says what widening each takes;
- a page that let any column no flow reads hold what it may, while a paid-up sum is refused
  on a contract still paying. It names the exceptions;
- and five checks that could have been void unseen, since the twins compare one residual of
  0 with another. Each is False on a faulted model, for one contract and for a million.

The module now runs 201 tests by default, 8 compile tests, and 35 more on the full grid.
Twenty-two more faults were put in, sixteen of them in what is refused and five a check made
void. One was not seen, a premium compared with its surcharge on it; it now fails a case
added for it, and each of the others a test. And the second projection, on 224 more random
points, of lives from 18 on, tells the seventeen premiums that are out of range from the
others as the model does, and agrees with it on the rest.

### 6.3 RV_DE_SEC — Klassische Rentenversicherung (M5, M6)

**Chassis.** The account, its surplus account and the § 169 spread roll by policy year `k`;
after the *Aufschubzeit* the annuity is paid by month, and in the *Rentengarantiezeit* on
the count annuitized.

**Opening state.** S's `av_pp_init`, `av_sur_pp_init`, `prem_cum_pp_init` and
`alpha_amort_pp_init`. New: `spread_diff_pp_init`, the § 169 account less the
*Deckungskapital*, which S opens at 0; `alpha_total_pp_init`, the acquisition charge struck
at issue, which a premium changed since does not give; `freq_load_init`, the
*Ratenzahlungszuschlag* agreed; `annuity_guar_mth_pp_init`, the annuity struck at the
*Rentenbeginn*; `annuity_sur_level_mth_pp_init` and `annuity_sur_dyn_mth_pp_init`, the level
and the growing part of the *Überschussrente* as last paid; and `pols_annuity_init`, the
annuities a running *Rentengarantiezeit* pays, a count of its own. A *Beitragsfreistellung*
in the past needs none: the account was reset then, and the policy was not cashed out.

**Clocks.** `decl_rate` is keyed by calendar year, `issue_year + k`, and mortality improves
by it: the contract's own calendar, which stays. Expenses inflate on `t`. Today's surplus
scale reaches an annuity in payment at its next anniversary.

**Crux.** Where `duration_mth` is no multiple of 12 the account holds the year's premium,
`AFT_PREM`; at a multiple, which the last weeks of a policy year are too, it holds what the
next year opens on. A *Überschussrente* in payment is the policy's for what has been granted
and today's for what is declared next: the level part is declared anew each year and can
fall, the growing part is never taken back, and the *teildynamische Rente* has one of each,
which one column could not tell apart. All parameters lie in `param_table.csv` and
`charge_table.csv`, so there is no float Reference: the readers refuse what `basis_ok()`
would. A paid-up conversion and a *Rentenbeginn* behind the valuation date are history, and
`pup_ahead()` and `in_payment()` keep the projection from forming them again.
`annuity_due_factor()` reads mortality by policy year. S's `check_decrement_closure` sums
every exit so far in every month, nine tenths of the memory of a sweep of these frames: here
a running sum, and the splice takes the pair out of its copy of S.

**S's own.** The *Deckungskapital* has no floor of 0, nor has a death benefit that is the
account, and a shipped cell meets it. The charges take more than the first premium of point
12, the *Dynamik* cell: its account is −3.98 € at the end of the first year, the interest
surplus on it −0.06 € and its death benefit −4.05 €, so the death claims of the first twelve
months are negative, by 0.004 € in all. The rest moves no shipped number. The surrender
value has no floor of 0 either, and is −9.69 € in the first year on 40 ‰ and forty premiums
that rise by 5 %. On an *Aufschubzeit* under five years the § 169 charge runs on past the
*Rentenbeginn*, where no surrender reads it. After a *Beitragsfreistellung* inside those
years it runs on too, on two accounts that are one by then, and takes the floor below the
*Deckungskapital*: point 7's contract at 30,000 € a year, paid up from its third year and on
the `low` declaration, is worth 51,524.49 € at the end of that year, on a *Deckungskapital*
of 52,046.26 €. And `guar_capital_pp` is not reduced by a *Beitragsfreistellung*: with
60,000 € guaranteed, point 17 converts that sum from accounts of 43,761.39 €. SEC computes
the same in all five. A `pup_year` of 1 reads the policy year before issue, and one of
`aufschub_y + 1` breaks `check_av_roll_fwd()`: SEC refuses both. `check_decrement_closure()`
passes a projection that ends with annuitants alive, on an `omega_age` below the death
table's last or a `mort_be_factor` below 1: SEC's fails it. The § 169 floor is given to
every contract, point 6 of 2005 among them, though it is the rule of those concluded from
2008 on; there it moves nothing, and an older contract states its own minimum in
`spread_diff_pp_init`.

**Precedents.** `Annuity_JP_SEC`, `DIA_US_SEC`, `MYGA_US_SEC`.

**Record — M5 and M6.** `59efa62`. Twenty-five points: fourteen twins, nine restated in
force, two issued later. Eleven of the twelve new-business twins are S's to the last bit in
every cell but the checks' residuals; the twelfth, the *Dynamik* cell, is within 1e-13,
because S sums its unequal premiums compensated. Bit for bit with modelx compiled, on the
committed points, the splice grid, the contract's longest frames and where the caps bind.
The module: 197 tests in its default run and 33 more on the full grid, and 8 compile tests,
one of which has nothing to compare, because no Reference moves a projection.

A projection written from the notes alone, on nine sets of invented tables, reproduces 408
random points, two thirds of them in force, to 7e-12. Of fifty-three faults put into the
model and its reader one at a time, fifty-two failed a test: ten opening columns ignored,
five clocks, the year's charges taken again mid-year, the surplus rule in payment and its
readers among them. The other asked a policy inside its last paying year for a premium no
cash flow reads; a case was added, and it now fails one too.

**Review.** The model was then reviewed by a reader who had not built it. The arithmetic in
force held: a second projection written from the notes agrees with it on points 15 to 25 and
on thirty-eight random points to 1e-11, and compiled equals modelx on seventy-eight. What
the tests could not see was wrong, or was not said:

- the acquisition charge of a policy in force was struck again on the premium it pays today,
  so a contract changed since was charged the § 169 spread of another: now
  `alpha_total_pp_init`;
- the page went by the date where the model goes by `duration_mth`. The two part in the last
  weeks of a policy year, and an extract made then lost that year's interest and surplus
  credit;
- nothing said that the accounts of a payer by instalments hold the year's premium whole;
- impossible opening states ran: a guaranteed *Rentenfaktor* of 0, a § 169 difference of 0
  while the charge is spread, a rate for the part of the charge met, one instalment for the
  premiums paid;
- and two things S does were not listed, the last two of *S's own* that SEC repeats.

Each is mended in the model or on its page, and held by a test. So are three points from the
review of `KLV_DE_SEC` that hold here too. A contract changed since its issue is one row, as
it now stands, and an increase on terms of its own a second one: a table on the page. The
three bounds say what widening each takes. And a year's premium is held to the charge struck
at issue, the one number of the contract it can be compared with: it is refused where the
charge is less than a tenth of the one it would be written with, or more than ten times it,
so a monthly instalment and the premiums of a whole term are. Half a year's premium passes,
because it looks like a premium halved since.

The module now runs 218 tests by default, 8 compile tests, and 33 more on the full grid.
Forty-six more faults were put in, one at a time, and forty-two failed a test at once. Three
let the tolerance of a check grow with the policies. The test had put the fault that check
is for into every policy year, those among them whose flows are 0 and whose tolerance is at
its least; it now puts it into one year alone, and the three fail too. The last counted the
years of a paying term written past the *Rentenbeginn* in the charge a premium is held to; a
case was added, and it fails too.

### 6.4 FRV_DE_SEC — Fondsgebundene Rentenversicherung (M7, M8)

**Chassis.** Monthly throughout: units at a price, premiums less the *Abschlusskosten*
spread over sixty months, fund charges, the risk charge on the sum at risk, a minimum death
benefit.

**Opening state.** S's own three: `unit_price_init`, `units_init` and `cum_prem_init`. And
two terms the contract was concluded on: `charge_acq_pp_init`, the instalment of the
acquisition charge struck at issue, and `lapse_tax_age_init`, the age the tax step waits
for, 62, 60 or 0 by the year the contract dates from. The acquisition charge already taken,
which this note first asked for and S opens at 0, needs no column: the instalments still due
follow from the policy month, and no cash flow reads the past ones. `cum_charge_acq_pp`
counts from the valuation date, as S's does on its own point in force.

**Clocks.** `fund_scenario_table` is keyed by policy year and is a market path: `t // 12 +
1`. The glide path runs by the cover left; the premium cycle, the paid-up month, the top-up,
the withdrawal and the sixty months of the acquisition charge by policy month. S's
`expense_maint_pp` inflates by `(1 + i) ** (t / 12)`: on `t`.

**Crux.** The account's chain runs five cells a month in S. Here `units_pp(t)` takes the
month before's charges off itself, in S's order and to its last bit, and `av_pp_at` reads
the month's balances from the units that open it, so the chain is one cell a month. The
dynamic lapse ships off and is on in the splice. `gross_return_ref`, `irr_ann` and
`reduction_in_yield` are S's report diagnostics, built from lists there and loops here: over
the whole contract on a policy issued at the valuation date or later, and over the months
left on one in force, whose fund enters as an inflow, as S has it on point 6.

**The splice on a path that moves.** A path read on the valuation clock gives a restated row
other years than S's. Rather than level the paths, `Cases.sec_inputs` gives each such row a
path of its own, S's begun at the policy year the row opens in. It is S's to the month where
the row opens on an anniversary, or the path is level from there on, and the splice restates
rows on moving paths nowhere else. So the splice holds the market's clock too, and a test of
its own shows it on the shipped paths.

**Precedents.** `VUL_US_SEC`, `VA_US_SEC`, `ULB_UK_SEC`.

**Record — M7 and M8.** `92ed327`. Twenty-four points: thirteen twins, nine restated in
force, two issued later. Bit for bit with modelx compiled, on the committed points, the
splice grid, the contract's longest frames and where the caps bind. On the twelve
new-business twins every cell is S's to the last bit but `irr_ann` and `reduction_in_yield`,
which agree to 1e-14. What the nine open with is also, to 1e-14, what an account of each
contract kept outside both models comes to (§8, *A shared oracle*). The module: 143 tests in
its default run and 8 compile tests, and 37 more on the full grid. Of the thirty-seven
faults put into the model one at a time, thirty-six fail a test. The other changes no
number: it strikes the acquisition commission on the count in force, and in the issue month,
the only one that has the commission, that count is the policies issued.

**Review.** The model was then reviewed by a reader who had not built it. Every number it
had been tested for held: a second projection, written from the notes, agrees with it on the
24 points and on 54 invented contracts, and the instalments owed are right on 1,544
contracts, in every mode of payment. What the tests could not see was wrong, because S's
past is today's basis, because S computes where a contract cannot be, or because a test
could not fail:

- the acquisition instalment was struck on today's premium, so a contract whose premium was
  cut, or whose *Dynamik* was declined, could not be stated: now `charge_acq_pp_init`;
- the tax step waited for 62 on every contract, where one of 2005 to 2011 has 60 and an
  older one no age: now `lapse_tax_age_init`;
- an instalment larger than its premium ran, and so did one of 0 on a tariff that takes the
  charge, a death benefit of nothing and a return given in per cent: each is refused by
  name;
- the page gave point 15 a wrong reduction in yield and half the reason for it, left
  `comm_renew_rate`, `glide_months` and `mmkt_return_ann` out of what of today reaches a
  policy in force, and did not say which instant the units are of, that a path must last as
  long as the frame, or what `reduction_in_yield` and the dynamic lapse are (below);
- and three assertions held nothing: one set a cell against its own formula, one compared
  zeros, and one met its refusal only after a point that should have been refused before it;
  nor would any test have seen a tolerance on one contract's residual that grew with the
  block.

Each is mended, and what is the model's is held by a test. The module now runs 162 tests by
default, 8 compile tests, and 37 more on the full grid. Of the seventy-four faults put into
the model one at a time, thirty-seven before the review and thirty-seven after it,
seventy-three fail a test. The other is the one above.

**What S does where no shipped point goes.** Opened in force, S takes an *Einmalbeitrag* a
second time, and starts the premium cycle again at the valuation date: point 5 opened at
month 40 is billed there and at month 52, where its bills fall at 48 and 60. It divides by
zero on an acquisition charge spread over less than one payment period, and past a monthly
death rate of 1 its count goes below none. An acquisition instalment larger than its
premium runs: with a spread of twelve months point 5 gives up 3,150 € and 300 € of
*beitragsbezogene* charge out of 3,000 €, buys a negative number of units, and has the
shortfall back through the *Stückkosten*, which are capped at the fund, with every check
holding. SEC bills on the policy's calendar, refuses the spread and the instalment by name,
and caps the rate.

Three things it repeats, because S defines them so:

- `acq_instalments` counts whole periods, and an instalment falls due in every billing month
  of the window, so a spread that is no multiple of the period takes more than the charge,
  on point 5 with one of thirty months 4,725 € for 3,150 €, and `check_acq_charge`, which
  counts the same way, passes;
- `reduction_in_yield` is a time-weighted return less a money-weighted yield, so it is the
  cost of the charges on a level path alone: with every charge, the TER and the death rates
  at 0 it is −1.67 per cent a year on point 12, whose path moves, and +0.29 on point 8,
  which glides; and without a fund it is an end of the bracket the yield is sought in;
- `lapse_dyn_add` sets the fund before the month's money against premiums that include it,
  so with the dynamic lapse on, every new policy opens at the base rate plus the whole
  `lapse_dyn_beta`.

### 6.5 Index_DE_SEC — Indexpolice (M9, M10)

**Chassis.** An annual account whose surplus buys an index participation: at each
anniversary the policyholder elects *Index* or *sichere Verzinsung*, the declared surplus is
the option budget, the cap or quote fixes the pay-off, twelve monthly index returns decide
the credit, and the credit is locked in.

**Opening state.** S's `av_pp_init`, `guar_locked_init` and `prem_paid_init`. New:
`av_min_pp_init`, the account on the minimum basis, which S opens at the account;
`freq_load_init`, the *Ratenzahlungszuschlag* of the premium; and `acq_charge_pp_init`, the
acquisition charge struck at issue. For an *Indexjahr* under way: `index_base_pp_init`, the
base the pay-off is written on; `elect_index_init`, the share of the surplus elected to the
index; `surplus_rate_init`, the declared surplus; `index_cap_init` and `index_quote_init`;
and what the months behind month 0 have given, one under way on the valuation date among
them, `index_sum_init`, the capped sum, and `index_return_year_init`, the compounded growth.

**Clocks.** The index's monthly returns run on `t`, one path for every policy. The cap,
quote and surplus an *Indexjahr* starts on are read at the valuation year it starts in, and
the election at its policy year, the path being the policyholder's own; all four of the year
under way are the policy's own columns, as each was fixed before the year began. The lapse
table stays on the policy clock. Expense inflation runs on `t`.

**Crux.** The year under way. Its credit is formed from the months behind the valuation
date, in the columns, and those ahead, on the path. The month-by-month path of a restated
row shifts exactly, so the splice shifts it. The declared surplus has no scenario key, so
the splice leaves it level, and a test of its own moves one that is not, a row at a time.

**Precedents.** `FIA_US_SEC`, `IUL_US_SEC`, `RILA_US_SEC`.

**Record — M9 and M10.** `cfd6936`. Twenty-five points: thirteen twins, ten restated in
force, two issued later. Bit for bit with modelx compiled, on the committed points, the
splice grid, the contract's longest frames and where the caps bind.

Checked besides, outside the suite: forty random contracts, restated in force in 119 rows
and issued later in 14, continue S; a month loop written from the contract, with no cell of
either model, gives the cash flows of 400 random points to 1e-12, every path, declaration,
election and rate changing by year; and compiled equals modelx on twelve invented sets of
tables.

What the build settled:

- a contract is given as it stands: its acquisition charge is the one struck at issue, and
  its *Beitragssumme* what it has paid and what is still to fall due, so that one whose
  premium was cut, raised or waived, topped up or made paid-up can be stated;
- the bounds of what is issued, a *Rentenbeginn* from 62 on among them, are new business's
  alone; the forty years of *Aufschub* are asked of every point, as the caches are sized
  from them, and the page says what a longer contract takes: the Reference, a row of two
  tables for each policy year past the fortieth, and a rebuild to compile;
- no net premium is there to hold an amount to, as the premium is given. So the account is
  held to what was paid and credited, the premium to come to those paid, and the acquisition
  charge to that premium, each with room for what a contract may have been through. The
  account is held to no least amount: a contract cut early may have almost none. What a true
  contract might hold passes, right or wrong, and the page names it;
- the balances are those month 0 opens on, and `duration_mth` decides which: a policy less
  than a month before an anniversary is given after the close of its year, at a multiple of
  12 months, or before it, at one month fewer, and the model closes the year; one less than
  a month before its *Rentenbeginn* at its last month alone. At a multiple of 12 a base is
  refused: beside the balances from before the close it is that of a year no month would
  close. The columns hold a year's premium whole, the instalments still to be paid with it;
- the election for a year is made before it begins (`product-spec.md`), so that of the year
  under way is a column, as its Cap is, and *election_table.csv* reaches a policy in force
  at its next anniversary;
- `acq_charge_pp_init` is borne in equal parts by the premiums that bear it, the first five
  or all of a shorter term, so a paying term cut to fewer than five years gives the
  instalment still charged times their number;
- the charges on the premium and the account, `zill_years`, the *Stornoabzug* and the
  *Rentenfaktor* stay References, one tariff for every point, as in S, so a book written on
  two tariffs runs as two;
- `index_budget_ratio()` covers the policy years left, the one under way whole;
- `check_index_credit_resid(k)` bounds the year under way by what its months behind have
  given and a Cap for each month ahead: twelve Caps would fail an extract's rounding;
- the shipped paths and declarations hold forty years from the valuation date, so a policy
  issued years after it with a long *Aufschubdauer* is refused by name.

**Review.** The model was then reviewed by a reader who had not built it. Its arithmetic
held: a second projection agrees with it on the 25 points, on 480 invented contracts and on
27 extremes to 1e-11. What was wrong lay in what a policy in force is given:

- the balances from before an anniversary, given at a multiple of 12 months with the columns
  of the *Indexjahr* that closes there, ran, and no month made that year's interest and
  credits: such a base is refused;
- today's election moved the *Indexjahr* under way, which was elected before it began: now
  `elect_index_init`;
- a policy made paid-up, on a tariff that takes its acquisition charge at once, was refused:
  no premium bears that charge any more, so its shadow account was held to a charge of 0;
- the page did not say that a month under way on the valuation date is one of those behind,
  nor what a paying term cut to fewer than five years gives for its charge;
- the runner printed an average for the premium, and where it had changed, nobody's;
- and compiled, a policy past the end of two tables was refused for the other of them, as a
  compiled `min` evaluates its second argument first, and each write into a DataFrame
  printed a warning.

Each is mended in the model or on the page, and held by a test. The module now runs 215
tests by default and 10 compile tests, and 26 more on the full grid. Of the 142 faults put
into the model one at a time, 64 before the review, 55 on what the reviews of its siblings
changed and 23 after its own, 140 failed a test. The other two, `Data`'s leeway for a
rounded balance or premium and an acquisition charge asked for on a tariff that has none,
had none, and each has one now.

**S bills a single premium again.** Its `prem_base_pp`, `prem_charge_acq_pp` and
`prem_charge_acq_min_pp` take an *Einmalbeitrag* in the year `k_start()`, which on a point
in force is a second time: point 7 at its second anniversary pays its 50,000 € again in
month 24, is charged 1,250 € on it, and is guaranteed 90,000 € for one premium of 50,000 €.
No shipped point is one. SEC bills it in the first policy year alone.

### 6.6 Basis_DE_SEC — Basisrente (M11, M12)

**Chassis.** Annual, in S on the projection year `k`, from a month 0 that must be a policy
anniversary; SEC runs on the policy year `y`, `k` past `duration_init`. A paying account and
a block of paid-up policies; conversion at `ret_age`; the annuity with its
*Rentengarantiezeit*; a survivor's annuity, bought at a death before *Rentenbeginn* with the
reserve it releases; no surrender value and no lapse, only *Beitragsfreistellung*.

**Opening state.** `duration_mth` replaces `duration_init`. A share `pols_paidup_init`
replaces `paidup_at_init`: S's `av_pp_init` is the account of a policy that pays,
`av_pu_pp_init` that of a paid-up one. S's `ann_pp_init`, the annuity in payment, and
`pols_gtd_init`, the annuities running on in the *Rentengarantiezeit*, the one count beside
the lives. `beitragssumme_pp_init`, the sum the *Zillmerung* was struck on, which the
contributions still to come do not give where an increase was declined. And
`prem_freq_load_init` and `rf_option_factor_init`, what *option_table.csv* priced the policy
at when it was written: its surcharge, and what its options leave of its *Rentenfaktor*.

**Clocks.** `surplus_table` is keyed by projection year: the declaration, on the valuation
clock, at the valuation year a policy year ends in. The mortality trend runs from
`conclusion_year`: the policy's. Unit costs inflate by projection year: on the valuation
clock. The behaviour table is by policy year. Today's *aktueller Rentenfaktor* reaches every
conversion ahead.

**Crux.** Mid-year on two accounts, one of them an aggregate in S (§4). `option_table`'s
keys are formatted numbers, decoded in `Data`. And what S leaves out of a point it opens in
force: the renewal commission of its month 0, and the part of a *Rentengarantiezeit* an
annuity in payment has behind it.

**Precedents.** `Annuity_JP_SEC`, `DIA_US_SEC`.

**Record — M11 and M12.** `30495a3`. Twenty-four points: thirteen twins, three of them in
force, nine restated in force, two issued later. Bit for bit with modelx compiled, on the
committed points, the splice grid, the contract's longest frames and where the caps bind,
and, before the changes below, on twenty-one invented tables of ten contracts each, under
other References and other input tables. The module: 187 tests in its default run and 8
compile tests, and 43 more on the full grid.

S's past is today's basis, so the splice cannot see a past rebuilt from today's tables. A
projection written from the notes alone, with an account for every cohort that stopped
paying, gave 348 random contracts a past of their own: other declarations, charges, deaths,
*Beitragsfreistellungen*, surcharges and option prices, and to a hundred of them another
*Beitragssumme*. The model's cash flows from the valuation date are that projection's, to
4e-15 of each column's largest. A short form of it is a test of the module.

The frames run to 1,104 months, and a run that kept every point it projected took 5.5 GB.
The module releases the splice's rows after each test, and compares them compiled a dozen at
a time.

Forty-four faults were put into the model one at a time. One passed at first, the instalment
of a *Zillmerung* struck again in the year under way, which no account took; it has a test
now. All fail a test, the fingerprint left out.

**Held against its siblings' reviews.** The reviews of Sofort, FRV, RV and KLV found twelve
kinds of error that a builder's own tests do not see. Nine were here:

- the *Zillmerung* of a policy in force was struck on a sum rebuilt from the contributions
  still to come, so that no table could state a policy that had declined an increase: now
  `beitragssumme_pp_init`;
- a number given where no cash flow reads it came back as 0. It is handed on as given, and a
  share given past *Rentenbeginn*, where a report reads it, must be a share;
- the rates a year could be anything up to 1, so that 0.25 for 0.25 % passed, and so did a
  guaranteed *Rentenfaktor* of 0;
- the page's list of what of today reaches a policy in force left inputs out. It names every
  column of the tables and every Reference now, and a test changes each alone;
- the page decided by the date what an account holds, where `duration_mth` does: a policy
  whose anniversary or *Rentenbeginn* is less than a month ahead brings the year before it
  closed, or gives one month fewer and the model closes it;
- the page did not say what a monthly payer brings inside a policy year: the year's
  *Beitrag* whole;
- the page said how a declined increase is stated, and not a *Beitrag* cut, an increase on
  terms of its own or an option changed. It has all four now, and a test holds that the
  points of one contract pay together what it pays;
- the bounds taken from new business stood on the page as sizes of the compiled model alone.
  It names the five and what widening each takes, and a test widens three;
- a guaranteed *Rentenfaktor* on 1,000 € passed, and so did a year's *Beitrag* for the
  *Beitragssumme*. Both are refused, by today's *Rentenfaktor* and the contributions to
  come.

The tolerances of the checks were right as built, and a test now holds each check False on
faults of its own, on a million policies.

**Review.** The model was then reviewed by a reader who had not built it. Its numbers held:
a second projection, written from the notes, agrees with it to 1e-12 on 1,120 random
contracts in force, each with a past on another basis, and on 400 issued later, and nothing
agreed at issue moves with new business's inputs. What was wrong lay in what the model took
and refused, and in what the page left unsaid:

- an `ann_freq` other than 12 multiplied every annuity, as in S, for an instalment falls due
  every month whatever the year's annuity is divided by: at 1, on factors for a year, point
  14 drew 7,707.97 € a month for 642.33 €. The docstring had `check_conversion` catch it,
  which has the same Reference on both sides. Any other than 12 is refused;
- a monthly instalment passed for the year's *Beitrag*, `beitragssumme_pp_init` being
  bounded from below alone: point 16 with 250 € for 3,000 € bore 787.54 € of *Zillmerung*
  out of 270.38 €. The sum is held to between a tenth of the contributions to come and ten
  times them, and the page says how a contract outside that is given, whose *Beitrag* was
  cut by more than nine tenths;
- a *Rentengarantiezeit* of ten years given in months passed in force, and point 18 paid its
  survivors 97,498.57 € for 804.88 €. One that outruns the mortality table is refused;
- a policy that had stopped in its first year was refused, and its table with it. § 165 VVG
  lets it stop at the end of a *Versicherungsperiode*, a month where the *Beitrag* is
  calculated by the month. It is taken, and held to a calculation by hand;
- a paid *Einmalbeitrag* given as *beitragsfrei* was never charged what was left of its
  *Zillmerung*. A share on one is refused before *Rentenbeginn*;
- and the page did not say how an immediate annuity in payment is given, that the rows of a
  table share one valuation date, that the acquisition cost is not inflated, from what a
  policy year `y` counts, or what the compiled model makes of an int Reference given a
  fraction.

The record above was written before the module had run whole on its last change, and five
splice cases failed then, two of them in the default run. Where every policy of a point is
*beitragsfrei*, `av_pp()` opened at 0, and S rolls on the account no policy has: a report
parted from S's, and no cash flow. It opens on what its column holds.

Each is mended in the model or on the page, and what the model does is held by a test. The
module now runs 192 tests by default, 9 compile tests, and 43 more on the full grid. The
projection written from the notes gave a hundred more contracts policies that stop at the
end of any month, fifteen of them in their first year, and the model agrees with it to
1e-14. Forty-four more faults were put in, thirty of them in what the siblings' reviews had
changed and fourteen in what has changed since. Two passed at first, an account read of a
point that has no such policy and the BUZ's share of a *Beitrag* nobody pays, which show in
no cash flow. Each has a case now, and every one of the faults fails a test.

**What SEC repeats from S.** SEC computes what S computes (§8), two odd results among it:

- an account below 0 at *Rentenbeginn* is struck as an annuity below 0, with every check
  True: point 10 on a *Beitrag* of 30 € a year draws −4.95 € a month;
- the survivor's annuity takes 7 % off the *Rentenfaktor*, and nothing is paid for it on a
  death after *Rentenbeginn*.

### 6.7 Riester_DE_SEC — Riester-Rente (M13, M14)

**Chassis.** Annual, in S on the projection year `k`. The *Mindesteigenbeitrag* follows last
year's income; the *Zulage* of a contribution year is credited a year later; the account and
the *Beitragsgarantie* roll; at *Rentenbeginn* a *Teilkapital* is paid, a *Kleinbetrag* is
commuted, the rest converts at the better of two factors, and the annuity is paid, by month,
through the *Rentengarantiezeit*.

**Opening state.** S's `dk_pp_init`, `surplus_pp_init`, `guar_pp_init`, `zulage_init_pp` and
`income_init`, the two accounts with their sign. The *Zulage* in flight is one column for
every date: the one the last contribution year has earned, credited at the first policy
anniversary at or after the valuation date. New: `prem_freq_load_init`; the *Zulagen*
credited to date and the two tax pools, which S opens at 0 and no cash flow reads; in
payout, `annuity_month_pp_init`, the annuity struck at conversion, and `pols_conv_init`, the
policies a running guarantee pays, a count of its own.

**Clocks.** `income_schedule`, `zulage_schedule` and `surplus_scenario` are keyed by
projection year: on the valuation clock, the first two at the year a contribution year
begins in, the third at the year of the credit. The annuitants' mortality improves from
`valuation_year`: today's, on `t // 12`. Expenses inflate by S's `duration(t)`: on `t`.
`bfs_year` counts S's projection years, a date of the policy: restated on the policy clock.

**Crux.** The *Zulage* lag across a mid-year date, and conversion on today's basis for a
point still saving against history for one in payout.

**Precedents.** `Annuity_JP_SEC`, `MYGA_US_SEC`.

**Record — M13 and M14.** `61b340d`, and `f91def7` after the reviews of three others.
Twenty-five points: thirteen twins, ten restated in force, two issued later. S opens twelve
of its thirteen points in force, each on an anniversary, and their twins are S's in every
cell but the maintenance expense, which S inflates from issue. Bit for bit with modelx
compiled, on the committed points, the splice grid, the contract's longest frames and where
the caps bind. A projection written from the technical notes alone reproduces 454 random
contracts, 387 of them in force, to 1e-14 of each column's largest flow. The module: 194
tests in its default run and 8 compile tests, and 56 more on the full grid.

Ninety-one faults were put into the model one at a time, and each fails a test. Three did
not at first, and each had its test then: a guarantee whose count was asked for a year too
short a time, so that a blank would have paid nobody; the 1 % two rounded counts may lie
apart, taken away; and a *Grundzulage* drawn whatever the schedule says, because no shipped
path ends it or grants the bonus.

Held against the errors the reviews of Sofort and FRV found, the model had four of them, and
has a test for each. A contribution ratio of 100 was taken, with a hundred times the
contributions, and so were a contribution of 0 and a *Beitragssumme* of 0 while either is
read. An annuity below 0 on a policy still saving passed, because the rule read the 0 that
had replaced it. What the checks allow grew with the count on residuals of one policy, and
was measured on a guarantee an annuity in payment is not asked for. And the page left out
part of what today's basis moves: a test moves every number of it, one at a time.

The review of RV added two, and the page and `Data` had both. They told a policy by the date
what its accounts hold. Two weeks before an anniversary that meant the balances before the
year's interest, beside a `duration_mth` on which no month credits it. They go by
`duration_mth` now, and a test holds the policy given at the anniversary and the one given a
month fewer to one contract. And neither said that a monthly payer's account holds the year
whole, the instalments still due among it. The formulas were right in both.

The product is closed to new business from the valuation date on. Points 2, 24 and 25, which
stand for what is written then, show the mechanics.

**Review.** The model was then reviewed by a reader who had not built it. The arithmetic
held: a second projection written from the notes agrees with it on the 25 points and on 77
invented contracts to 4e-15, and compiled equals modelx on 41. One number is wrong, and is
S's. The rest lay in what the tests did not ask, a 0 or a number in another unit that runs,
and in what the page did not say:

- a rider lowers the guarantee by its whole premium, in S and here. AltZertG takes the
  carve-out off all contributions, the rider's premium among them; the model takes it off
  the others. Point 9 is guaranteed 13,095.00 € at its *Rentenbeginn*, where the statute
  gives 19,895.00 €, and on the `low` path that binds. SEC keeps S's number (§8, §10). The
  page has the figures, and what a real block gives instead: a rider of a fifth of all
  contributions or less as 0, which leaves the statute's guarantee, and for a larger one the
  difference in `guar_pp_init`;
- a *Deckungskapital* of 0 passed once contributions were over: point 20 would draw 77.87 €
  a month for 94.07 €. It is refused on every policy in force up to its *Rentenbeginn*. An
  account can be 0 in truth, withdrawn whole or used up by its charges, and is then given as
  0.01;
- three numbers passed in another unit: a `bfs_year` of 2023, which read as never; a
  *Rentenfaktor* on 1,000 €, which gave way to today's, or of a year, which struck twelve
  times the annuity; and *Bewertungsreserven* of 1 for 1 %, which nearly doubled the
  capital. A `bfs_year` is now the *Rentenbeginn*'s at the latest, a guaranteed
  *Rentenfaktor* from a third of today's to three times it, or 1 for none, and
  `bewres_rate` 0.2 at most;
- a contract that bears no acquisition charge was refused in its first five years, and the
  page's own recipe gave it the 0 that was. It is given 0.01;
- the page called the paths the calendar's. They go by years from the valuation date, and so
  are the calendar's on a 1 January alone. It says that now, what a 1 July would mistake,
  and that a policy due after the turn of the year is given paths that begin with the later
  one;
- and it left out that an *Eigenheimbetrag* or a *Versorgungsausgleich* lowers the
  guarantee, how an annuity that began inside a policy year counts its months, three
  refusals, what a compiled int Reference does with a fraction, and what widening each of
  the three bounds takes.

Each is mended in the model or said on the page, and what is the model's is held by a test.
That a rider's premium counts toward the *Mindesteigenbeitrag* (§ 82 Abs. 3 EStG) is not in
the product's sources; the page says only that the model leaves it out of that test. The
module now runs 209 tests by default and 8 compile tests, and 56 more on the full grid.
Twelve more faults were put into the model one at a time, and each fails a test.

**What S does that SEC repeats.** A rider lowers the guarantee by its whole premium, and
with it the final bonus, as above: 261.90 € on point 9 for 397.90 €. The carve-out goes on
after a *Beitragsfreistellung*. An account below 0 is credited and paid like any other, and
a rate declared below the *Rechnungszins* takes back surplus already credited. The last
three touch no shipped point. A *Kleinbetragsrente* is commuted up to 1 % of the
*Bezugsgröße*, where the statute has 1.5 %, and tested after the *Teilkapital*. That test
commutes too many contracts; S's docstring and notes say too few.

### 6.8 Sofort_DE_SEC — Sofortrente (M15, M16)

**Chassis.** Monthly. A single premium buys an annuity on one or two lives, deferred or not,
with a guarantee period or a refund of the unpaid capital; surplus as a level, rising or
combined annuity.

**Opening state.** `annuity_pp_init`, S's own column: the guaranteed annuity, above 0 in
force. `annuity_surp_pp_init`, the surplus annuity as it stands in the last policy month
begun before the valuation date; it is granted at *Rentenbeginn*, so a contract that waits
in arrears for its first instalment has one. Both are the annuitant's in full, whoever is
alive. `lives_if_init_1` and `lives_if_init_2`, each life's survival, since a contract in
its guarantee period pays with neither alive.

**Clocks.** Everything is the contract's but expense inflation: the *Aufschubzeit*, the
payment months, the guarantee, the ages, and the years cohort mortality is read in. The
surplus scale is keyed by its form alone, so it is today's: its growth reaches an annuity in
payment at the next anniversary, and its opening share only a contract whose *Rentenbezug*
has not begun.

**Crux.** S's flows are contracts sold times probabilities, and its `pols_if` counts those
with an obligation left. So death is in the lives, the count that weights a row is never
decremented, and `pols_if` keeps S's meaning under the registry's `closing_pols_if`, as in
`SPIA_US_SEC` and `PA_UK_SEC`. The tariff solves its annuity by bisection over a list: a
loop, at issue alone. The guarantee, a survivor's share and the instalments the refund is
net of follow from the policy clock in closed form, and need no column.

**Precedents.** `SPIA_US_SEC`, `PA_UK_SEC`, `DIA_US_SEC`.

**Record — M15 and M16.** `3a27a3f`. Twenty-five points: fourteen twins, nine restated in
force, two issued later. The thirteen twins not in force equal S to the last bit, the
tariff's bisection included. Bit for bit with modelx compiled, on the committed points, the
splice grid, the contract's longest frames and where the caps bind. A projection written
from the technical notes alone reproduces 358 random contracts on random tables, 222 of them
in force, to 5e-14 of the contract's largest flow. The module: 148 tests in its default run
and 9 compile tests, and 31 more on the full grid. Thirty-eight faults were put into the
model one at a time, and each fails a test.

**Review.** The model was then reviewed by a reader who had not built it. Its cash flows
held on one row for each contract: a second projection written from the notes agrees with it
on 8,532 invented contracts to 3e-14. What was wrong lay where the tests did not look, in
what a count and a share say together, in the tolerance of a check, and in rows that
contradict themselves:

- `policy_count` was called the contracts on the books while a life's survival could be a
  share, which counts the deaths twice: 1 or 0 now goes with the contracts that still owe
  something and a share with the contracts concluded, and a group on two lives is a row for
  each state of them;
- the checks scaled their tolerance by the *Einmalbeitrag* times the count, as S's do: with
  the premium left blank, correct flows of a million contracts failed, and with it given, a
  surplus that never steps passed from a thousand contracts on. A flow is now held to the
  flows of its month, and what is per contract to one contract's;
- `check_refund_run_off` failed a contract whose refund outlasts its frame;
- a tariff whose loadings and refund leave nothing struck an annuity of 0, now refused;
- a year of birth that contradicts the year and the age at entry ran, on another
  generation's mortality;
- a `tariff_int_rate` of 1.75 in force was made 0, and passed the cap; and an `entry_year`
  that is no year was made a blank, which has none;
- and five statements were not exact: whose instalment the two annuity columns hold, what
  expense inflation reaches, whom a guarantee behind an *Aufschubzeit* pays, when `pols_if`
  takes a guarantee up, and what a compiled int Reference does with a fraction.

Each is mended in the model or on the page, and held by a test. Three things the reviews of
the sister models found are said here too: which policy month `annuity_surp_pp_init` is of
where an anniversary is less than a month ahead, which of today's inputs reach a contract in
force, all of them, and how one is entered whose annuity § 163 VVG changed. The module now
runs 165 tests by default and 10 compile tests, and 31 more on the full grid. Of the
sixty-nine faults put into the model one at a time, thirty-eight before the review and
thirty-one after it, every one fails a test.

**What SEC repeats from S.** SEC computes what S computes (§8), four odd results among it:

- the `volldynamisch` scale opens at 0, and S raises that 0 by 2 % a year. So
  `annuity_surp_pp` is 0 in every month of points 6 and 12, where the scale's own text has
  the *Überschussrente* rising with each declaration;
- a guarantee behind an *Aufschubzeit* is paid for annuitants who died before
  *Rentenbeginn*, though `Data` refuses a contract in force whose last life is dead there.
  No shipped point has both. Point 6 with ten years of guarantee in place of its refund pays
  6,184 € of guarantee claims, 2,513 € of them for annuitants dead by *Rentenbeginn*;
- a survivor's payment run costs `surv_pct` of `expense_pay_pp`, not the whole of it;
- and an annuity paid yearly in arrears has `pols_if` 0 between *Rentenbeginn* and its first
  instalment where the annuitant is dead, though its guarantee is owed.

### 6.9 BU_DE_SEC — Berufsunfähigkeit (M17, M18)

**Chassis.** Monthly, multi-state: active, disabled by claim duration, and three run-off
months after a recovery; each cohort's annuity rises on its own anniversary. S rolls the
cohorts as two lists a month, one of lives and one of lives times their annuity. A
first-order chain of the same form prices the contract at issue.

**Opening state.** The guaranteed premium, S's own `gross_prem_ann`, above 0 in force, and
`freq_load_init`, its *Ratenzahlungszuschlag*, both while an instalment is still to come;
and `beitragsverrechnung_init`, the share of it the policy year under way is billed, while
an instalment of that year is. Shares of the policies in force: active, `pols_actv_init`; in
claim at each claim duration, `inforce_claims_sec.csv`; and in each run-off month,
`inforce_runoff_sec.csv`, the two with the annuity each cohort is on. They sum to 1, and
replace `status` and `claim_duration_init`, which could say one state of one policy.

**Clocks.** All the contract's: S has no expense inflation and no path, and its month 0 is
the valuation date already. Today's *Beitragsverrechnung* reaches a policy in force at its
next anniversary.

**Crux.** The cohort lists. As cells of `(t, z)` they would grow with the square of the
term, on both bases. A claim is held instead by two numbers that do not change from month to
month, its onset and its claim year. The rates are select on the claim year, so the twelve
onsets in one claim year share each month's survival, and a month's claims are eleven sums
of twelve. From the eleventh claim year, the ultimate, on, two claims twelve months apart
differ in nothing, so they are counted together: exactly, not nearly. That fixes the claim
years at the table's eleven, and a *Karenzzeit* at 120 months at most. No cell of the
first-order chain is read in force.

**Precedents.** `IP_UK_SEC`, whose companion holds claim cohorts; `LTC_JP_SEC`.

**Record — M17 and M18.** `8d9bc36`. Twenty-four points: thirteen twins, two of them in
force; nine restated in force; two issued later. Bit for bit with modelx compiled, on the
committed points, the splice grid, the contract's longest frames and where the caps bind. A
simulation by month and claim duration, written from `technical-notes.md` alone, gives the
cash flows of sixty-four random contracts to 4e-13, forty-eight of them in force with up to
forty claims, each on an amount of its own. The module: 196 tests in its default run and 9
compile tests, and 31 more on the full grid. Of 110 faults put into the model one at a time,
it sees 106. The other four move no number and no verdict: claims past the ultimate year
counted at another month of it, which all have the same rates; two checks' tolerances that
do not grow with the count, whose rounding stays below them even on a million contracts; and
`is_opening_year(t)` without its `is_active(t)`, for `policy_year(t)` is 1 before issue.
Forty-three of the 110 lie in the lines the review changed. Two of those passed at first,
the uplift of a clause not elected read as the file has it, and a claim's raise a month
early in the band it is held to, and each has a case now.

**Review.** The model was then reviewed by a reader who had not built it. A simulation of
the reader's own agrees with it on 42 random contracts in force to 5e-15, and no test was
found that could not fail. What was wrong lay again where S has nothing to compare with, in
what a policy in force brings along:

- a *Beitragsverrechnung* declared since the last anniversary was billed from month 0, and
  not from the next one: now `beitragsverrechnung_init`;
- the page gave a claim inside its *Karenzzeit* by what it would first be paid, an increase
  too much where an anniversary of the onset is still ahead: it is given by what it is on;
- the claims' relation still refused true claims, one whose increases count from the first
  payment, as S's specification has them, and those of a row that stands for contracts of
  several sizes: now one band, from a sixth of to six times what the row's terms give;
- the page did not say what the opening claims leave out, that neither model has cover that
  ends before the benefits do, nor which of S's conventions on the *Karenzzeit* are kept;
- and `Data` wrote columns into the frame it returns, which pandas takes for a chained
  assignment in compiled code: the numbers were right, and four warnings came with them.

Each is mended, and each that moves a number or a refusal is held by a test.

What the building showed:

- *A point is large in modelx.* The anchor is 80,000 values and 570,000 reads of one by
  another, and takes 1.7 s where S's two lists take 0.3. Half of that was Python's cyclic
  collector, passing over objects that were all still in use. `run_sec.py` and the tests now
  make fewer passes, and the module takes half the time.
- *A companion must survive a copy.* The models' reader misreads some decimals of sixteen
  digits or more by a bit, and the tests' writer cannot always undo it, so an extract cut
  from the committed files did not hold what they do. The companions are written to thirteen
  digits, which every parser reads alike.
- *S pays the run-off of claims it never paid.* A claim that ends inside the *Karenzzeit*
  enters the three months of § 174 VVG as one in payment does: 1.8 % of the *BU-Renten* of
  point 13, whose *Karenzzeit* is twelve months. And one still inside it is billed, where
  the conditions waive its premium from the month after the onset: 0.9 % of the
  *Zahlbeitrag* there. SEC keeps S's numbers, and the page gives them.
- *A contract's past is not what its columns would make of it.* The claims' relation, meant
  to catch an amount per year, also refused a claim that surplus had raised, one struck
  under larger increases than those to come, and those the review found. It is there for a
  factor of twelve, and asks for no more than it takes to see one. The page says how to give
  a contract that was concluded before 2008, or has changed since issue: by its amounts of
  month 0, which is the next anniversary's month where that is less than a month ahead, so
  that today's would lose an increase. Multiples and the *Rechnungszins* are bounded against
  figures in per cent. A premium nothing asks for is handed on as it is given, where an
  impossible one had become 0. And the page's list of what of today reaches a policy in
  force, which had left out four inputs, is held by a test that moves each Reference and
  each table column alone.

### 6.10 Pflege_DE_SEC — Pflegerentenversicherung (M19, M20)

**Chassis.** Monthly, multi-state: active, *Karenz* by grade and month, five *Pflegegrade*,
with death, deterioration and recovery as competing forces; the annuity by grade from a
scale, escalated in payment; the premium waived in a paying grade. Its first-order chain
prices the contract at issue.

**Opening state.** The guaranteed premium, S's own `premium_mth`, above 0 in force while an
instalment is still to fall due. The premiums paid, `cum_prem_max_pp_init`, on which the
surrender value and the refund are struck: S takes every instalment since issue at today's
premium, and so can state no contract whose premium has changed. Shares of the policies in
force: active, `pols_act_init`; past the *Karenzzeit* at each grade, `pols_pg1_init` to
`pols_pg5_init`; and inside it by grade and month, `inforce_karenz_sec.csv`. They sum to 1
and replace `status`, which could say one state of a whole point. And `esc_pg1_init` to
`esc_pg5_init`, the escalated annuity units of each grade, which S carries as a ledger of
its own.

**Clocks.** Expenses inflate by `(1 + i) ** (t / 12)`, on `t`, and in the tariff's chain by
the policy month. All else is the contract's.

**Crux.** Every parameter lies in a table, so the readers refuse what `basis_ok()`
would. The tariff's chain takes the policy month `s` and its rates the policy year `y`,
for no rate moves inside one; S's tuple cells, `tar_p_act` and `tar_p_pg`, become a cell
a number; and no policy in force reads any of it. The premium payers are summed: S
subtracts the waived from the in-term policies, and on a group in care that difference
is the rounding of two counts, which does not scale with them. The dead and lapsed since
the valuation date, which `check_states` closes on, open at 0 there. The last age's
forces: `mort_rate` 1 is a force capped at `1 - 1e-12`, which a tenth of the lives
outlive each month. A group opened in that year can end with a tenth of itself, so the
exits make up its count only with those who reach the terminal age, `pols_maturity`.

**Precedents.** `LTC_JP_SEC`, `CI_UK_SEC`, and `BU_DE_SEC` for the shares. The companion
holds one count a month and no amount, for a life in the *Karenzzeit* draws nothing yet.

**Record — M19 and M20.** `55a2733`. Twenty-five points: fourteen twins, nine restated in
force, two issued later. Bit for bit with modelx compiled, on the committed points, the
splice grid, the contract's longest frames, one of them a cover from birth, where the caps
bind, and 48 invented points on invented tables. A projection written from the notes alone
reproduces the eleven committed points in force and 24 invented groups, in states and on
premiums S cannot open on, to 5e-15 of a column's largest value. The module: 188 tests in
its default run and 8 compile tests, and 36 more on the full grid. The default run is past
G6's five minutes, as its docstring says. Fifty-six faults were put into the model and its
reader one at a time, and each fails a test; for one, units a tenth above what the
*Leistungsdynamik* can have made of them, the test was added.

The reviews of its siblings then changed this model too. The premiums paid have a column; a
life that an older tariff took before 18 or past 75 is accepted in force; rates and
multiples have bounds; and a number no cash flow reads is handed on, not set to 0.

**S's own.** S takes every instalment since issue at today's *Beitrag*, so on a contract
whose *Beitrag* has changed its *Rückkaufswert* and its refund are wrong. Where the loadings
and the refund take the whole premium it strikes one below 0, and `check_prem_equiv` can
pass. With a *Beitragsrückgewähr* an ordinary contract gets there on the shipped
assumptions: point 9's, paid for twenty years, costs 622.92 € a month from an entry age of
45, 2,682.29 € from 55, and −2,947.73 € from 60. On a first-order recovery rate of 1 it
stops with the logarithm's own error. And a group opened in its last month leaves a tenth of
itself past the frame, counted by nothing, while every check passes. SEC has a column for
the first, refuses the second and third by name, and counts the last. No shipped number of
S's is wrong.

**Review.** The model was then reviewed by a reader who had not built it, and the reader
found no wrong number in the projection: one of the reader's own agrees with modelx on 93
points to 1e-9, and with the compiled model on 660 random policies in force to 1e-14. What
was wrong lay on the page, in the input checks and in the runner:

- the page did not say what `prem_end_age` does to an *Einmalbeitrag*: it ends the lapses.
  Point 19 at 61 pays 17,093.21 € of annuities and no surrender, and at its own 110,
  14,041.57 € and 1,542.41 €. It says so now, and a test holds the four sums;
- `run_sec.py --block` added the head counts of twelve months: year 1 showed `pols_act`
  212.12, `pols_care` 14.39 and `pols_prem` 201.95, for 16.81, 1.27 and 15.95. Every
  `pols_` column is now read at the year's first month. No other runner had the fault, and
  the shared tests now read the yearly table every runner prints;
- a `rating_factor` below 1 was taken, so a *Zuschlag* of 50 % given as 0.5 passed: point 13
  then drew 11,742.95 € of premiums for 35,228.84 €. It is refused, and so it is now in
  `RLV_DE_SEC` and `KLV_DE_SEC`, which took it too, as `BU_DE_SEC` had it from the start;
- the units of a grade that pays nothing escalate too, as S's notes have it and its product
  spec does not, and the page said that an annuity rises from its own beginning. It now says
  what both models do, and what to enter where the contract does otherwise;
- blanks the page allowed were refused. A blank `prem_mode` is taken on a contract paid up,
  where no cash flow reads it; and the page asks for `wartezeit_months` on every point, for
  nothing else says whether the *Wartezeit* is over;
- a contract made *beitragsfrei* in its first policy year could not be given, for its
  attained age is its entry age. It can;
- the page's 140 MB a point was too low: point 25 holds 274 MB once its cash flows are read,
  and 311 MB with every report and check. The page says 320;
- the page and two docstrings had the tariff's costs in the euros of the issue month. They
  are the table's, whatever the issue month: point 1 issued 120 months on costs 2.32 € to
  administer in its first month, and its tariff has 2.00 €;
- and the docstring of `cum_prem_max_pp_init` counted policy months begun, where the column
  holds the instalments fallen due.

Each is mended in the model, in the runner or on the page, and what the model does is held
by a test. The module now runs 194 tests by default, 8 compile tests, and 36 more on the
full grid.

The reader's two suspicions: a *Leistungsdynamik* limited to its first ten years, as the
retrieved tariff has it, needs a row of its own once it has ended, and the page now says so;
and the tenth of the active lives that outlives the last month draws nothing, which the page
said already. What the reader had not reached, S against SEC on invented new business, was
done since: on 45 of 46 invented contracts every cell the two share agrees to 1e-9, and the
last, a refund on a woman of 70, is one S prices below 0 and SEC refuses by name.

---

## 7. Order, gates and the close

| Milestone | What |
|---|---|
| M0 | the shared files (§3) |
| M1, M2 | RLV, E and C: the template, and `de_sec_cases.py` |
| M3–M20 | the other nine, two milestones each, in the order of §6 |
| M21 | the close |

RLV goes first, as each library's term model did. The nine others share no formula, so they
are built side by side, each on the branch as RLV left it, and land one at a time; the order
of §6 is the order they are numbered in, not a dependency.

**A product's gate**, on the branch it lands on:

1. its module, default and full grid, and its compile tests;
2. the conventions over its two models, the registry tests and the compiled conventions;
3. `tools/gen_sec_points.py <Name>_DE_SEC --check` and `tools/check_sec_harness.py`;
4. the search of its new CSVs for every publisher and product its `sources.md` cites
   (CLAUDE.md);
5. C6, on a quiet machine, into the page.

**The close (M21):** delib's `index.md` names the SEC models beside the S models and carries
the speed table; `README.md` names them beside the other libraries';
`tools/gen_scaffolding.py` writes the pages and the docs build runs without a warning; every
suite of delib's, the harness check and the sister libraries' suites that read a changed
file pass on the final tree.

**What landed.** Each product was built on a branch of its own and merged once its builder's
checks and the coordinator's were green; what its review found came after, as commits of its
own.

| Milestones | What | Landed | After its review |
|---|---|---|---|
| M0 | the shared files | `cd03ff7`, `9fd81bf`, `6dcca2b` | `b94e334`, `c837d2f`, `25d1e06`, `e790612`, `6ee273f`, `3768383`, `f88854d` |
| M1, M2 | `RLV_DE_SEC` | `3fce85e` | `0301595`, `17c5d78`, `65e07e5`, `4dd9170` |
| M3, M4 | `KLV_DE_SEC` | `2c3bfbf` | the same merge; `e4ed8f1`, `4dd9170` |
| M5, M6 | `RV_DE_SEC` | `f5af938` | the same merge |
| M7, M8 | `FRV_DE_SEC` | `32e3a52` | `69c5ce6`, `6c7e679` |
| M9, M10 | `Index_DE_SEC` | `c72e154` | `c4b8c94`, `7f4471b` |
| M11, M12 | `Basis_DE_SEC` | `3e0d870` | `c8503f4`, `43d3fc4`, `8c01e0e` |
| M13, M14 | `Riester_DE_SEC` | `d0fad27` | `ff80585` |
| M15, M16 | `Sofort_DE_SEC` | `753dc89` to `a581e7e` | `4379b55` |
| M17, M18 | `BU_DE_SEC` | `a1accad` | `4d7d2d6`, `46d8a1c`, `f3c021d`, `9029583` |
| M19, M20 | `Pflege_DE_SEC` | `89a7111` | `4dd9170` |
| M21 | main, with krlib's SEC models; the close | `7f9c2cc`; the commit of this record | |

### Record — M21, done 2026-12-27

**The merge with main** (`7f9c2cc`). krlib's SEC models had landed there with their own
lines in the four tools' tables, the build tool, the workflow, `README.md` and two of
jplib's test files, where delib's stood on this branch. Both are kept, and the build tool is
one file in five libraries. krlib's suite goes on holding every node id of the Python 3.11
step to a library's tests, so delib's gave that check up.

**The platform's last bits.** delib's tests have run on Linux alone. krlib's first run on
GitHub had failed on macOS where a number is the rounding of a power, so the ten modules
were run here on a stand-in for another platform's libm: a library loaded before the
system's which, where the true value of a power, an exponential or a logarithm lies a
quarter of an ulp or more from the nearer of the two doubles around it, returns one of the
two by a hash of the arguments. It asks more than a platform does: krlib's
`Immediate_KR_SEC` fails on it the test that failed on macOS, and one that passed there, and
three of jplib's Term tests fail on it that pass on macOS. In delib three tests failed: the
fingerprints of `RLV_DE_SEC` and `RV_DE_SEC`, by 4e-12 and 3e-12, for which C2 compares at
1e-10 now (G3), and one that held `KLV_DE_SEC`'s paid-up sum to the committed one to the
last bit. The three pass on it since.

**The stack** was measured for the ten: 116 to 316 KiB, inside the 320 of §4.

**Speed.** C6 was taken for all ten one after another on this machine, with nothing else
running, and each page has its table; the index restates them, and a test holds the one to
the other. On `net_cf` the compiled models run 9.4 to 24.7 times their exports and 261 to
472 times modelx.

**The `test` job.** It runs every library's conventions in one process, so delib's ten
models lengthen it. Their cases took 915 s here, all of it processor time, at a peak of
4.2 GB. krlib's took 1,507 s so, and added about 25 minutes to a leg on GitHub; delib's
should add about 15. With krlib's in, main's legs have taken 63 to 92 minutes (run
51884587613), so the slowest would come to about 107 of the job's 120. Whether to raise the
limit again is the owner's to settle, as it was at 85 of 90 (`0f504ce`).

A conventions fixture releases a model's points before it closes the model, and collects
(`e790612`): modelx's cyclic references keep a closed model until Python's collector makes a
full pass, and `Pflege_DE_SEC`'s would have stood beside the next model's, 6.2 GB together,
where macOS's runners have 7.

**Gates.** The ten models and the shared files were final at `3768383`. What came after are
tests, pages and this plan, and each run below is of that commit or a later one, but for the
sister libraries', whose row says when.

| What | Result |
|---|---|
| the ten modules on their full grids, docutils required, as `sec_de` runs them on Linux | 2,243 passed; four and a half to twenty-one minutes a module, four at once |
| the ten modules by default, in an environment made as CI makes its own | 1,883 passed; a minute and a half to fourteen, peak 4.3 GB, inside the 4.5 GiB jplib set for macOS's runners |
| the same on the stand-in libm | 1,880 passed, and the three above, once mended |
| the compile tests, a shard at a time, no skip allowed, as `cython_de` runs them | 117 passed on the full grid, as on Linux, two of them once mended, below; 116 on the core, as on Windows, the `toolchain` shard having one form |
| delib's part of the `test` job, on Python 3.11, 3.13 and 3.14 | 1,852 passed on each |
| the tests of uslib, uklib, jplib and krlib that read a merged file | 94, 203, 266 and 782 passed at `7f9c2cc`, and not run again when `3768383` changed one: see *The first run on GitHub* |
| `tools/gen_sec_points.py --check` for the ten, `tools/check_sec_harness.py`, `tools/select_libraries.py`'s examples | current; agree; pass |
| `tools/doccheck.py`, `tools/check_anchors.py` | 665 pages without a warning; 114,315 internal links, none broken, and no citation of delib's left as text |

The compile tests had run until then without the setting under which a skip fails. Two
skipped, on the models whose assumptions all lie in tables, and would have failed in
`cython_de`: the test now holds that they have no Reference to set (`f88854d`). And
`check_anchors.py` found the `[std]` of all ten pages left as text, where doccheck had
passed them: `tools/gen_citation_links.py` has written their definitions (`fcdcc75`). It
names one page more, uklib's `income_protection/model-sec.md`, which is uklib's to mend.

**The first run on GitHub** (52120312714, of `7203493`) failed on one test in its first
`test` leg, where 9,467 others passed: krlib's
`test_krlib_s_one_divergence_is_its_fingerprint_tolerance`. It held that the tool's table of
divergences enters `FINGERPRINT_RTOL` for krlib alone, and `3768383` had entered delib there
beside it (G3). The sister libraries' tests had been run before that commit and not after
it, so the gates above missed it. krlib's test now holds krlib's own entry whatever other
library has one, and delib's suite holds delib's three.

Its first delib module on Windows, `RLV_DE_SEC`'s, failed on two tests that every module
takes. They gave the model its table by a path relative to the library, and none leads there
from another drive: GitHub's Windows runners keep the checkout on D: and the temporary
folder on C:. A test of `RV_DE_SEC`'s own did the same. The three give the whole path now.
With `os.path.relpath` made to refuse as Windows' does, the ten modules failed 21 times on
this machine before the change and pass since.

**What is open.** What else GitHub finds is on pull request 58. One other branch,
`claude/frlib-sec-models-3b4948`, adds its library to the same shared files, and will meet
this one there as this one met krlib's. Pull request 59 changes the build tool and the
harness of the four libraries on main. Whichever of the two lands second gives delib's
copies the same change, which `tools/check_sec_harness.py` asks for.

---

## 8. Risks

- **A shared oracle.** T2 opens on what S computes, so an opening column misnamed the same
  way in the extractor and in the model would agree. Each product's module therefore tests
  at least one opening column against a number formed outside S, or a column that departs
  from S's.
- **Neutralized clocks.** The splice levels the paths whose clocks part. A product whose
  path is levelled tests the shift on its own.
- **Time.** BU's and Pflege's states, and the longest frames of RV, Basis, Riester and
  Sofort, run long in modelx. The default budget is five minutes a module (G6); past it the
  module says why.
- **S defects.** A defect that moves a shipped number is not fixed here: SEC reproduces S,
  the note records it, and the owner decides. §10 lists them all.

---

## 9. Taken without asking

The request was one line, so these were decided here, and are the owner's to reopen:

- the sums are plain loops, and agree with S to 1e-9 rather than to the last bit (§4,
  *Sums*);
- the tests are shared across products, where each earlier library wrote each product's own
  (§5);
- the models are written compilable from the start, with no commit at stage `"E"` (G2);
- a declared or market path keyed by policy year in S is read on the valuation clock in SEC
  (§4, *The valuation clock*);
- three of S's model point tables gained a column at M0: BU's `policy_id` and
  `pols_if_init`, Riester's `policy_id` and RLV's `pols_if_init`, each at the value the
  model already assumed.

---

## 10. What was found in the S models

Building and reviewing the SEC models took each `_DE_S` model where no shipped point goes,
and read each against its own notes. What that found is listed here once, for the owner to
decide: no `_DE_S` formula was changed for it (§8). Under *SEC*, **same** is that the SEC
model computes what S computes, and its page says so; **refused** is that it names the point
and stops; **mended** is that it computes the other number, and its page says where the two
part. Every figure is the S model's own, and §6 has the detail.

**On points the library ships:**

| Model | What S does | Where it shows | SEC |
|---|---|---|---|
| `KLV_DE_S` | A surrender under the *Bonussystem* forfeits the *Bonussumme*, which § 169 Abs. 7 VVG owes beside the *Rückkaufswert* | point 8 at the end of its year 20: 6,860.32 € lost beside 37,870.06 € | same |
| `KLV_DE_S` | A *Rückkaufswert* is not held to the death benefit, as § 169 Abs. 2 VVG has it | point 14 in month 107: 20,279.67 €, where a death pays 18,000 € | same |
| `KLV_DE_S` | Under *Beitragsverrechnung* a credit that finds no bill is paid nowhere | point 9: 850.00 € of 10,323.16 € | same |
| `KLV_DE_S`, `Basis_DE_S` | A point in force pays no renewal commission in its first projected policy year, on Basis in its month 0 | KLV point 10: 22.97 €; Basis point 6: 79 € | mended |
| `BU_DE_S` | A claim that ends inside its *Karenzzeit*, never paid, is paid the three months' run-off and the *Wiedereingliederungshilfe* all the same | point 13: 236.99 € of run-off in 12,959.18 € of *BU-Renten* | same |
| `BU_DE_S` | A claim inside its *Karenzzeit* is billed its premium, from which `technical-notes.md` frees it in one place and not in another | point 13: 157.96 € of the 17,651.42 € billed | same |
| `Sofort_DE_S` | The *volldynamisch* scale opens at 0 and grows from that 0, so the form never has an *Überschussrente* | points 6 and 12 | same |
| `Basis_DE_S` | The survivor's option takes 7 % off the *Rentenfaktor* and pays nothing on a death after *Rentenbeginn* | points 3 and 12 | same |
| `Riester_DE_S` | A rider lowers the *Beitragsgarantie* by its whole premium: AltZertG takes the carve-out off all contributions, the rider's premium among them, and S off the others. The *Schlussüberschuss* is struck on it. `technical-notes.md` pitfall 8 has the same reading | point 9 at its *Rentenbeginn*: 13,095.00 € guaranteed for 19,895.00 €, and 261.90 € for 397.90 € | same |
| `Riester_DE_S` | A *Kleinbetragsrente* is commuted up to 1 % of the *Bezugsgröße*, where the statute has 1.5 %, and tested after the *Teilkapital* | the points that commute | same |
| `Riester_DE_S` | The renewal commission leaves out the extra contribution, as its notes have it | point 8: 31.50 € a year, where 1.5 % of all it pays is 45.00 € | same |
| `RV_DE_S` | An account the first charges take below 0 has no floor, nor has the death benefit that is the account | point 12, months 0 to 11: −0.004 € of death claims | same |
| `FRV_DE_S` | `reduction_in_yield` is a time-weighted return less a money-weighted yield, so off a level path it is not the cost of the charges | point 12 with every charge at 0: −1.67 % a year | same |

**Where no shipped point goes:**

| Model | What S does | Example | SEC |
|---|---|---|---|
| `Index_DE_S`, `FRV_DE_S` | A point in force pays its single premium again, with the acquisition charge; on FRV the billing starts again at the valuation date too | Index point 7 at its second anniversary: 50,000 € and 1,250 € again. FRV point 5 opened at month 40: billed at 40 and 52, not at 48 and 60 | mended |
| `FRV_DE_S` | A spread of the acquisition charge that is no multiple of the payment period takes more than the charge, and `check_acq_charge` passes | point 5 spread over 30 months: 4,725 € for 3,150 € | same |
| `FRV_DE_S` | An instalment of that charge may exceed its premium: units are bought below 0, and the *Stückkosten* give the shortfall back | point 5 spread over 12 months: −4.5 units in month 0 | refused |
| `FRV_DE_S` | A spread shorter than one payment period divides by zero; a monthly death rate above 1 takes the count below 0 | | refused; capped |
| `FRV_DE_S` | `lapse_dyn_add` sets the fund before the month's money against premiums that include it | with the dynamic lapse on, every new policy opens at the base rate plus all of `lapse_dyn_beta` | same |
| `RV_DE_S` | After a *Beitragsfreistellung* inside the first five years the § 169 charge runs on, and the floor falls below the *Deckungskapital* | point 7 at 30,000 € a year, paid up from its third year, on `low`: 51,524.49 € on 52,046.26 € | same |
| `RV_DE_S` | `guar_capital_pp` is not reduced by a *Beitragsfreistellung* | point 7 with 60,000 € guaranteed: converted from 43,761.39 € | same |
| `RV_DE_S` | A surrender value may be below 0; the § 169 charge runs past a *Rentenbeginn* inside five years, where nothing reads it | 40 ‰ and forty premiums rising by 5 %: −9.69 € in the first year | same |
| `RV_DE_S` | A `pup_year` of 1 reads the year before issue, and one of `aufschub_y + 1` breaks `check_av_roll_fwd()` | | refused |
| `RV_DE_S` | `check_decrement_closure()` passes a projection that ends with annuitants alive | an `omega_age` below the death table's last | fails it |
| `KLV_DE_S`, `RV_DE_S` | A contract concluded before 2008 is given the surrender floor of § 169 VVG, which is not its own | | KLV mended; RV a column |
| `KLV_DE_S` | A `bfz_year` equal to `policy_term` whose election fails takes the cohort out twice; one past it divides by zero | | same; refused |
| `KLV_DE_S` | `beta_shock`, `lapse_gap_a` and `ref_rate` are described, and read by no cell | | same |
| `Basis_DE_S` | An account below 0 at *Rentenbeginn* becomes an annuity below 0, and every check passes | point 10 with a *Beitrag* of 30 €: −4.95 € a month | same |
| `Basis_DE_S` | A *Rentengarantiezeit* under way starts again at the valuation date | point 8 with ten years: to month 119, not 83 | mended |
| `Basis_DE_S` | An `ann_freq` other than 12 changes what an annuity in payment is divided by, and not how often it is paid | point 8 at 1: 7,200 € every month for 600 € | refused |
| `Riester_DE_S` | The rider's carve-out goes on after a *Beitragsfreistellung*; an account below 0 is credited and paid; a rate declared below the *Rechnungszins* takes back surplus already credited | | same |
| `Sofort_DE_S` | A guarantee behind an *Aufschubzeit* is paid for annuitants who died before *Rentenbeginn* | point 6 with ten years of guarantee for its refund: 2,513 € of 6,184 € | same |
| `Sofort_DE_S` | A tariff whose loadings and refund leave nothing strikes an annuity of about 0; one with no instalment ever due divides by zero | | refused |
| `Sofort_DE_S` | A survivor's payment run costs `surv_pct` of `expense_pay_pp`; `pols_if` is 0 before the first instalment of a yearly annuity in arrears whose annuitant is dead, though its guarantee is owed | | same |
| `BU_DE_S` | A `benefit_end_age` past `cover_end_age` is cut to it silently; `runoff_months` 0 raises an `IndexError`; loadings that take the whole premium strike one below 0 | | refused |
| `Pflege_DE_S` | Where the refund of a *Beitragsrückgewähr* and the loadings take the whole premium, it strikes one below 0, and `check_prem_equiv` can pass | point 9's contract, paid for twenty years, from an entry age of 60: −2,947.73 € a month, where it is 622.92 € from 45 and 2,682.29 € from 55 | refused |
| `Pflege_DE_S` | A first-order recovery rate of 1 stops with the logarithm's own error | | refused |
| `Pflege_DE_S` | A contract whose *Beitrag* has changed has its *Rückkaufswert* and refund struck on every instalment at today's | | a column |
| `Pflege_DE_S` | A group opened in the last month of its cover leaves a tenth of itself past the frame, and `check_pols_roll_fwd` passes | point 13 opened at month 539 for 1,000 policies: 99.87 | counted |

**In the documents of the S models**, each of which SEC reads as the cells do:

| Model | What is written | What the cells do |
|---|---|---|
| `BU_DE_S` | `product-spec.md` raises a *BU-Rente* on each anniversary of the start of benefit, and `technical-notes.md` runs the *Leistungsdynamik* on the months since the onset | the notes' |
| `Basis_DE_S` | `model.md` and the docstring of `check_conversion_resid` say that the check catches an `ann_freq` of 1 and an `rf_unit` of 1,000 | both are on either side of the identity, and it catches neither |
| `Pflege_DE_S` | `product-spec.md` runs the *Leistungsdynamik* from the first month the annuity is payable; `technical-notes.md` counts the months at a *Pflegegrad* that pays nothing too | the notes' |
| `Pflege_DE_S` | `premium_pp`'s docstring has a quarterly contract pay three times a year | it pays four |
