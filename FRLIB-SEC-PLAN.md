# Plan — `*_FR_SEC`: frlib models that run in force, then compile

**Status:** Accepted, 2026-12-01, with §9's thirteen decisions confirmed as recommended;
drafted the same day. Phase 0 (M0) is done, 2026-12-15, its gate met by the Tests workflow's
run 72 (§3, *Record — M0*); so is M1, TD in force, 2026-12-21, by run 76 (§6.1, *Record —
M1*); so are M2, TD compiled, and M11, Euro in force, 2026-12-29, both by run 88 (§6.1,
*Record — M2*; §6.5, *Record — M11*); and so are M3, ADE in force, and M12, Euro compiled,
2026-12-30, both by run 91 (§6.2, *Record — M3*; §6.5, *Record — M12*). Like
USLIB-SEC-PLAN.md and UKLIB-SEC-PLAN.md, this document is both the specification and the
record: each milestone records what it actually did, including where the implementation
departed from the plan.

Every number in it was measured in this repository, under modelx 0.33.0 and pandas 3.0.0 on
the local Windows machine, or is quoted from USLIB-SEC-PLAN.md or UKLIB-SEC-PLAN.md, and
each is given with the experiment that produced it.

**Goal.** For each of the nine frlib products, add a model `<Name>_FR_SEC`, derived from
its `<Name>_FR_S`, with the two enhancements USLIB-SEC-PLAN.md made to uslib's twelve and
UKLIB-SEC-PLAN.md to uklib's seven, done in sequence:

1. **E — in force at time 0.** Besides new-business model points, the model projects model
   points already in force at the valuation date `t = 0`, as lifelib's
   `basiclife/BasicTerm_SE` extends `basiclife/BasicTerm_S`.
2. **C — compilable.** The model's exported pure-Python form compiles under modelx-cython
   into C-typed code, as `basiclife/BasicTerm_SC` is derived from `basiclife/BasicTerm_S`:
   `Projection` indexed by `idx`, inputs as numpy vectors read by element, and projection
   logic in C scalars and C arrays.

The `_S` models are not touched, but for the S-side fixes §9 asks about. They remain the
reference: their worked-example goldens pin the SEC models through the twin identity (T1).

---

## 0. How this plan relates to USLIB-SEC-PLAN.md and UKLIB-SEC-PLAN.md

uslib finished the two steps on 2026-11-15 (USLIB-SEC-PLAN.md §6.4, Tests run 33), and
uklib on 2026-11-25 (UKLIB-SEC-PLAN.md §7, *Record — M15*, Tests run 61). The two plans are
the precedent, and this one **adopts both by reference** rather than restating them.
Everything they settled binds here, in its final form, unless this plan says otherwise:

- uslib's findings F1–F8, decisions D1–D13 and the rules R1–R17 of D11; its recipes (§5.1
  and §6.1), Term's two templates (§7.1, *Record — M1* and *Record — M14*), the list its M14
  carried into Phase 1, and the tests T1–T6 and C1–C6 with every precision its records
  made, those of its M13 and M26 among them;
- uklib's decisions U1–U8, as §2 below carries them to a third library; its recipe (§4)
  and tests (§5); and what each of its records carried into the products after it, above
  all Term's *Carried into M3 and after* (history as opening state, each column with a K14
  test; a pipeline or cohort companion measured at the valuation instant; a computed value
  S lets leave its range refused in its cell, naming the References; the cold-depth test
  run at every chain's own longest cover), Term's compile template (*Record — M2*,
  *Carried into M3 and after*), the month-0 rule of 2026-11-23 (an anniversary or a review
  falling at the valuation date is the projection's first event, made at today's
  References, each opening column holding the state before it), and M15's close (the test
  job's step that runs the tests of a sum's bits on Python 3.11).

Where either plan names an artefact of its library, read frlib's counterpart:

| uklib | frlib |
|---|---|
| `<Name>_UK_S`, `<Name>_UK_SEC` | `<Name>_FR_S`, `<Name>_FR_SEC` |
| `tests/uk_registry.py` | `tests/fr_registry.py` |
| `tests/uk_sec_support.py` | `tests/fr_sec_support.py` (V3) |
| `tests/test_sec_support_uk.py` | `tests/test_sec_support_fr.py` |
| `tests/test_model_conventions_uk.py` | `tests/test_model_conventions_fr.py` |
| `tests/test_compiled_conventions_uk.py` | `tests/test_compiled_conventions_fr.py` |
| `tests/test_cython_toolchain_uk.py` | `tests/test_cython_toolchain_fr.py` |
| `tests/test_conftest_uk.py` | `tests/test_conftest_fr.py` |
| `tests/test_mortality_caps_uk.py` | `tests/test_mortality_caps_fr.py` |
| `tests/test_<product>_uk_sec.py` | `tests/test_<product>_fr_sec.py` |
| `UKLIB_SEC_FULL`, `UKLIB_REQUIRE_CYTHON`, `UKLIB_CYTHON_SHARD`, `UKLIB_REQUIRE_DOCUTILS` | `FRLIB_SEC_FULL`, `FRLIB_REQUIRE_CYTHON`, `FRLIB_CYTHON_SHARD`, `FRLIB_REQUIRE_DOCUTILS` |
| the `sec_uk` and `cython_uk` jobs | the `sec_fr` and `cython_fr` jobs (V7) |
| uklib's `build_sec_cy.py`, `index.md`, the README's uklib lines | frlib's |

The tools stay one set for the three libraries (V4): `tools/gen_sec_points.py`,
`gen_sec_fingerprint.py`, `build_sec_cy.py` and `bench_sec_cy.py` learn frlib from the
model's country tag, `_FR_`, as they learnt uklib from `_UK_`.

A milestone this plan names bare, M0 to M19, is frlib's (§7). One of uslib's or uklib's is
always named with its library, as in "uklib's M2".

**What this plan adds** is what the two before it could not know: the shared files a third
library needs (§3), nine per-product notes (§6), the order (§7), and what is new in frlib's
products (§1): the calendar as a contractual clock, a vector of PPB vintages whose length a
statute fixes, two products whose healthy policies S cannot hold in force, discretionary
revalorisation as history in three products, pricing inside the projection on a clock of
its own, and three chains long enough to be blocked by policy year when they compile.

**Why adopt the final form from the start.** uklib's reason holds unchanged: uslib found
its rules while it built its products and took each later precision back into the products
already landed, and uklib built each product to the settled form once. frlib does the same,
so it needs no retrofit milestone.

---

## 1. Findings that shape this plan

Each product note in §6 comes from a survey of its S model, notes and tests: a run of every
shipped point with every check, the caches harvested; cold depths from modelx's stack
trace; and S points restated in force at chosen months and compared with S from there,
through S's own in-force mechanism where it has one and through a scratch prototype
carrying §6's opening state otherwise. The nine surveys ran on 2026-12-01; their scripts
and prototypes were not kept, and their measurements are quoted where they are used.

**H1 — Four time axes: uslib's three, and the calendar.**
- Four products project new business only, on the policy clock from issue: `TD_FR_S`,
  `Obseques_FR_S`, `UC_FR_S` and `Rente_FR_S`.
- Two represent in force only as in claim, and restart every clock at the valuation date
  on such a row, as `IP_UK_S` does: `ADE_FR_S`, on a row in ITT or IPT, and `Dep_FR_S`, on
  a row in partial or total dependence or reduced. Neither can hold a healthy policy months
  after issue.
- `EC_FR_S` opens an in-force frame late, on an anniversary only, `proj_start() = 12 ×
  duration_inforce()`, as `WholeLife_US_S`, `FIA_US_S`, `Term_UK_S` and `WP_UK_S` do.
- `Euro_FR_S` and `PER_FR_S` already put `t = 0` at the valuation date, the policy clock
  an offset in whole years (`duration(t) = duration_init() + t // 12`), the shape of
  uslib's UL family (F1).
- And the calendar, which neither earlier library met as a contractual clock. `Euro_FR_S`
  declares its *taux servi* for the financial year and credits it at 31 December, and
  counts the PPB's eight years in financial years; S makes the valuation date, the
  31 December and every policy anniversary one instant. `Rente_FR_S` credits its
  revalorisation at each 31 December, which it dates per point from `effective_year` and
  `effective_month`. `PER_FR_S` reads [S3]'s 31 December rebalancing as the plan
  anniversary's month. V10 settles how each keeps its calendar.

So E re-clocks one product, adds running in force to four, adds a healthy policy in force
to two that cannot express one, and for the two on the valuation clock adds a valuation off
the anniversary and future new business.

**H2 — Where S has in-force rows, they are incomplete.** Each was reopened through S's own
mechanism and compared with S from issue:
- `EC_FR_S`, 107 rows at anniversaries: S to 2.4e-13 but for two states. `pcdd` restarts
  at 0, so a lost *apport* leaves `pgt` up to 971.10 high, and `premium_regular_years`
  counts from the frame's start, paying up to five versements more. It cannot open
  mid-year at all; without the year's performance to date, the next anniversary's levy is
  up to 91.8 % short.
- `Euro_FR_S`, 110 rows at whole years 1 to 30: it loses the guarantee floor, reseeded at
  the account; the levy and PB ledgers, restarted at 0; and the PPB's vintage profile,
  re-split equally, which moves the forced releases. On 36 rows the cash flows part,
  `ts_net` by up to 28.5 % and `net_cf` by 17 %.
- `ADE_FR_S`, a healthy row, one row per live ITT cohort and an IPT row, 38 rows from
  `d = 36`: month 0 is exact, but the lapse year restarts, so `net_cf`'s value at 2.5 % is
  8.2 to 13.8 % off from `d` = 12 to 120; mid-year the age step, the cover end and the CRD
  premium also fall late, 14 to 35 % off.
- `Dep_FR_S`, 2,974 rows: month 0's counts to 2.1e-13, but the refund base, the lapse
  select period, the years of premiums paid (no reduction for eight years), the revision
  schedule and the instalment phase restart: `pols_if` 6 to 23 % low 60 months on, and
  `net_cf` 8 to 59 % off.
- `PER_FR_S`, 150 rows at every anniversary: complete, to 1.4e-15.

With the states §6 lists carried in, every prototype reproduced S from the restated month:
Euro on 110 rows to 1.0e-13; EC on 1,394 rows opened in any month to 7.1e-13; PER on 1,944
rows at every month to 1.8e-15; Obsèques on 666 rows to 3.6e-13; UC on 217 rows to
1.7e-11, the social levy's gain, a difference of near-equal amounts, and 3.4e-13 elsewhere;
and Dep in 304 splices to 7.7e-13.

**H3 — History the contract has already given, in eight of nine** (K14). Each is a fact of
the contract that S rebuilds from today's References, or restarts at 0:
- TD: the tariff drift already given, the cotisation of the year under way and of the year
  before, the cotisations a waiting-period refund returns, and the selective-lapse ratios.
- Obsèques: the capital revalorised so far, the premium uprated with it, the premiums paid,
  and the paid-up strand.
- Rente: the revalorisation index credited so far, and the payments to date.
- Dep: the guaranteed rente and the premium reached, each claim cohort's rente in payment,
  the reduced lives' frozen rente, and the premiums paid inside a carence.
- Euro: the guarantee floor, the levy and PB ledgers, and the PPB's vintages.
- UC: the unit count, the floor's base and its indexed or ratcheted level, the social
  levy's cost basis, and the fund's returns before the valuation date.
- EC: S's four opening balances, the year's investment income to date, and the *apports*.
- PER: S's three balances, the death floor's among them.

ADE alone carries none: its loan and both premium bases rebuild from data fixed at issue,
the scale of the premium charged on the balance among it, which a contract of that kind
guarantees for its whole term (§6.2, *Record — M3*). Three products consume a discretionary
revalorisation out of the participation, which S re-derives from one flat rate: Obsèques'
capital, Rente's annuity, and Dep's rente and premium. T2 cannot see a missing history
column, since S and the splice recompute it alike, so each column gets a K14 test, as
uklib's did.

**H4 — Opening states of shapes neither library met.**
- A vector whose length a statute fixes: `Euro_FR_S`'s PPB, eight financial-year vintages
  (art. A. 132-16). S's `ppb_vintages_init` is a generator of equal vintages, not a state:
  S accepts 9 or 12, and then fails its own `check_ppb_clock`.
- Vectors whose length the point decides: `ADE_FR_S`'s ITT cohorts, at most 36 at
  1,095 days, and `Dep_FR_S`'s claim cohorts, up to 839 under the product's bounds, with its
  franchise a pipeline inside them, measured at the valuation instant as uklib Term's
  waiver pipeline is.
- A second count strand: Obsèques' paid-up policies, WOL's shape, and Dep's reduced
  policies (*mise en réduction*).
- A market's history before the valuation date: `UC_FR_S`'s trailing twelve-month return
  reads twelve unit prices back.
- Columns present on one basis alone: UC's indexed floor and its ratchet, each on its own
  floor basis, DIA's shape.

**H5 — Long chains, and three past the stack's margin.** S's cold depth in the last month
at the product's longest cover, with the deepest chain's cells a month:

| Model | Cold depth | Cover | Cells a month |
|---|---|---|---|
| TD | 2,058 | 684 months | 3, the count |
| ADE | 1,684 | 420 months | 4, IPT's count |
| Obsèques | 1,147 | 1,140 months | 1 |
| Dep | 2,524 | 840 months | 3, the count |
| Euro | 1,930 | 480 months | 4, the account |
| UC | 6,127 | 1,224 months | 5, the euro leg |
| EC | 3,855 | 480 months | 8, the assets |
| PER | 3,852 | 744 months | 5, the euro support |
| Rente | 850 | 840 months | 1 |

D5's one-cell form takes each chain to its cover from issue plus an overhead: Euro's
prototype runs 490 where S runs 1,930. Three covers stay long enough to pass the 256 KiB at
which uklib blocked a compiled chain by policy year (its M6 and M10): Obsèques' 1,140
months, UC's 1,224, and, by an estimate not yet measured, Rente's 852 cells. Each C step
measures first, on CI's Ubuntu leg as well as here (K12, K18).

**H6 — Every frlib S model caps with the bound first,** `min(1.0, q)`, which reads a NaN
as certain death, the form uslib's §8.2 item 4 and uklib's M0 moved their S models off:
TD's mortality and lapse, ADE's IPT mortality, the mortality of Obsèques, Euro, UC, EC and
PER, EC's lapse and partial surrender, and Dep's lapse; Dep's two incidence rates floor
`max(0.0, i)` bound first. Some rates of a mortality or morbidity kind are not capped at
all: TD's PTIA rate and its decrement `q_d + q_p`, ADE's PTIA and ITT inception, PER's flat
mortality rate, and Rente's rates, its `mix` weight θ unchecked. In each, a blank or
out-of-range input projects certain death or complex counts while every check passes:
`ptia_ratio = 200` makes TD's counts complex in 168 months, and θ = −2 takes Rente's
survival above 1 at 278 time points.

**H7 — Totals of three kinds or more.** S's `claims(t, kind=None)` sums three or more
non-zero kinds in a month in ADE (four kinds in 2,169 of 2,748 committed months), Obsèques
(three in 743) and PER (three in 1,933 of 1,944, four in the other 11), where a total
written left to right misses S's compensated `sum` in 601, 159 and 363 months. ADE's seven
cohort sums miss in 1,478, and Euro's average balance of the year (twelve movements), its
PPB ledger (eight) and its FIFO draw (four), and TD's two tariff sums and closure residual,
are `sum`s of floats too. Each takes R12's Neumaier loop, held to S by `float.hex`, and
each guarded test joins the 3.11 step (uklib's M15). TD's, EC's, UC's, Rente's and Dep's
claims totals meet at most two non-zero kinds in a month (TD: two in 1,692 of 2,904, never
three) and are written left to right.

**H8 — The tools, harness and conventions know two SEC libraries, and frlib's suites
assume S alone** (G6's form):
- `tools/sec_libraries.py` knows `_US_` and `_UK_`; `check_sec_harness.py` compares two
  files; `select_libraries.py`'s `GATED` holds two.
- `test_model_conventions_fr.py` is the form uklib's had before its M0: the `_S` suffix,
  the `point_id` parameter, every CSV beside a model read by that model, and frlib's own
  first-row test, `pols_if(t_first) == pols_if_init()`, which an SEC point issued at
  `t = 0` fails, its count entering through `pols_new_biz(0)`.
- All nine product modules pin the exact set of CSVs beside the model, so an SEC table
  beside it fails each.
- All nine write a CSV into the product folder while they run, the race uklib's product
  steps moved beside a copy (its WOL, IP, PA and WP steps).
- frlib has no caps test and no `CHECK_EXEMPTIONS`.

**H9 — Input files and docstrings.** No input file names a company or product: every CSV
beside the nine models was searched, case-insensitively, for every publisher, distributor,
product and document code its `sources.md` cites, and none holds one. Three S models'
docstrings do name carriers, outside CLAUDE.md's rule, which covers input files, but
against the rule jplib's and krlib's `sources.md` state, that a docstring cites a carrier
by its tag alone: `Euro_FR_S`'s `Projection` (three carriers), `UC_FR_S`'s `Data` and
`Projection` (four) and `Dep_FR_S`'s (two). Euro's test module asserts one of its phrases.
A copy under V1 inherits them all (§9 item 12).

**H10 — S's own defects, met on the way.** Each is refused in the SEC model's `Data` or
`proj_len()`, and S is left as it is, unless §9 asks otherwise:
- `Data` validates almost nothing in any of the nine: a blank, negative or out-of-range
  rate, an unknown text code or a negative balance projects, mostly with every check
  passing.
- No model enforces its product's bounds on ages, terms and options (§6 lists each).
- Four refusals have no caller: EC's of the *rente viagère* option, which frlib's
  `index.md` and EC's `model.md` say S makes; Euro's of an *avance*; TD's `benefit_shape`,
  whose docstring says a decreasing shape fails; and Obsèques' `cell()` and
  `issue_month()`.
- A blank flag reads as True through `bool(nan)` in Obsèques, UC, EC and Dep: UC's point 7,
  which declined the floor, pays 3,010.60 of charges for it.
- Product defects: ADE's zero-rate loan divides 0 by 0; Dep charges acquisition again on
  its in-claim rows at the valuation date; UC keeps a contract in force with its account
  emptied, its floor all at risk and uncharged; Rente projects a palier with a réversion
  or with *annuités garanties*, against its notes' pitfall 14; and PER's transfer
  indemnity runs 48 months where L. 224-6 [R3] sets five years from the first versement
  (§9 item 8).

**H11 — Pricing inside the projection keeps its own clock.** Two S models price at issue
inside `Projection`, and each reads a policy month passed as `t` (R1a) where no twin can
see it: TD's level-premium equivalence reads `mort_rate_base(12 × (y − 1))` and
`prem_tariff_pp(12 × y)`, and Rente's `tariff_lives` passes a pricing month counted from
conversion to the policy-clock `age(t − 1, 1)`. Read 60 months on, Rente's point 4's
starting income moves 1.7 %. Each becomes a cell on its own clock (§6.1, §6.9).

**H12 — One model calls `math`.** `Dep_FR_S` calls `math.log` and `math.exp` in six
projection cells, which R16 forbids outside `"python_calls"`, and keeps three
float-parameter calibration cells that S's tests call and no report reaches.

---

## 2. Decisions

Each departs from, or adds to, UKLIB-SEC-PLAN.md's decision of the same subject (U1–U8),
and through it USLIB-SEC-PLAN.md's. V10 is new.

### V1 — Name, place, derivation (U1, unchanged)

`<Name>_FR_SEC` lives in `products/<product>/` beside `<Name>_FR_S`. Its first commit is
the S folder copied without `__pycache__`, with `_name` changed and nothing else. It reads
the S model's assumption CSVs in place, and its own `model_point_table_sec.csv` and any
`*_sec.csv` companion, every row generated (D8). `tools/gen_scaffolding.py` already pairs
`<Name>_S` with `<Name>_SEC` in any library and refuses an SEC folder without its
`model-sec.md`, so the doc pages need no tool change.

### V2 — Sequence: E then C, product by product (U2, unchanged)

Each product runs its own two steps back to back, as uklib's did: the S copy and the
enhancement at `stage: "E"`; the Phase 1 fingerprint frozen alone; then the representation
change at `stage: "EC"`. The template goes first, through both steps (§7). A step lands as
uklib's did: rebased onto the branch as it stands, with frlib's full suite, doccheck,
`gen_sec_points.py --check` and `gen_sec_fingerprint.py --check` for every registered frlib
SEC model run on the rebased tree before it is pushed.

### V3 — The harness is a third copy, and the check holds each copy to uslib's

frlib needs the harness inside its own `tests/`, for U3's reasons: lifelib copies one
library at a time, and two modules of one name collide in `sys.modules` when the suites
share a process. It gets `fr_sec_support.py`:

- uslib's harness, as it stands at the commit M0 copies, without uslib's product specs
  (between the markers `# >>> product specs` and `# <<< product specs`), with U3's three
  substitutions spelt for frlib, `us_registry` → `fr_registry`, `USLIB_` → `FRLIB_` and
  `_us_sec` → `_fr_sec`, its module docstring's opening paragraph rewritten, and an empty
  `SEC_SPECS` between the markers.
- `test_sec_support_fr.py`: uklib's harness tests, re-pointed at `TD_FR_S` where they read
  a real model, every expectation re-derived by running it.
- `tools/check_sec_harness.py` holds each copy to uslib's file. It compares a pair today,
  uklib's spellings read back as uslib's; it learns frlib's three spellings, and with no
  argument checks both copies, reporting each copy's findings under its name. A pair given
  on the command line keeps its meaning, uklib's, so that uklib's 89 tests of the check
  pass unchanged; an frlib pair is named by an option. `DIVERGENCES` is kept per copy. The
  tool's tests stay in uklib's `test_check_sec_harness_uk.py`, which writes synthetic
  pairs and reads no library's harness, and frlib gains `test_check_sec_harness_fr.py`
  for its spellings (CLAUDE.md: a library's tests read no other library's files).

*Why a copy, again:* the name must be the library's own (U3).

*Rejected:* a registry-agnostic core imported by three libraries: it would ship in all
three, which is three copies again.

### V4 — One set of tools for the three libraries (U4)

- `tools/sec_libraries.py`'s `TAGS` gains `"_FR_": ("frlib", "fr_sec_support",
  "fr_registry")`, the line its docstring says a library that gains SEC models gains.
- `gen_sec_points.py`, `gen_sec_fingerprint.py` and `bench_sec_cy.py` read it; their
  docstrings and help name frlib beside uslib and uklib. Their uslib and uklib behaviour is
  unchanged: both `--check` tools exit 0 on all nineteen uslib and uklib models, with the
  same output byte for byte.
- frlib's root gets `build_sec_cy.py`, the third copy of the one file uslib and uklib each
  hold (USLIB-SEC-PLAN.md D12, *Moved into the libraries*). Its docstring names frlib, a
  change made to the three copies alike. frlib's suite holds its copy's `MODELX_CYTHON` to
  `requirements-cython.txt`, as uslib's and uklib's suites hold theirs.
- Since lifelib-dev/lifelib-products PR 54, no test holds the copies to each other, and
  under CLAUDE.md none may. A step of the `test` job does instead: a check under `tools/`
  that the three copies are one file, byte for byte (§9 item 9).
- `tools/build_sec_cy.py`'s lookup takes `frlib/<product>`. frlib's product folder names
  are its own, so a bare frlib name is unambiguous.
- `tools/select_libraries.py`'s `GATED` gains `frlib`, and the `changes` job an `frlib`
  output, which gates frlib's two jobs (V7).

### V5 — Registry and conventions (U5)

`fr_registry.py` gains uslib's `meta`, `is_sec`, `point_keys` and `projection` and the SEC
keys `twin`, `stage`, `param`, `reporting`, `reporting_columns`, `python_calls` and
`engine`. Of the count-semantics keys, `closing_pols_if` marks `Rente_FR_SEC`, whose
`pols_if` is the notes' `IF(t)`, the probability that a payment obligation remains, as
`PA_UK_S`'s and `SPIA_US_S`'s are (§6.9); the registry test confines it there. Dep's C step
uses `"python_calls"` for its `math` and `"engine"` for its calibration cells (H12).

`test_model_conventions_fr.py` takes uklib's generalization and SEC section, with
`CHECK_EXEMPTIONS` and `EXTRA_POINT_ASSERTIONS` keyed by model name and empty until a
product needs one. frlib's convention suite has one test uklib's lacks,
`test_pols_if_is_the_start_of_period_count`, which asserts row 0's `pols_if` is
`pols_if_init()`. On an SEC model a point issued at `t = 0` enters through
`pols_new_biz(0)`, so for an SEC model the test asserts D5's count before decrements on
the first row of the frame, `pols_if_init() + pols_new_biz(0)`, and it keeps skipping the
obligation-probability `pols_if` by docstring, as it does `Rente_FR_S`'s.
`test_compiled_conventions_fr.py` takes uklib's compiled conventions, the four of uslib's
M26 included, its job tests reading `cython_fr`, `sec_fr` and the two checks' steps.

### V6 — Tests: the settled forms, a core by default (U6, unchanged)

Every product module holds T1–T6 and, at its C step, C1–C6 with the release, stack, refusal
and Reference tests, in the forms the two plans' records settled. Each module runs a
**core** of its splice grid by default and the rest under `sec_full`, which skips unless
`FRLIB_SEC_FULL=1`, from its first commit; a test asserts the core reaches every branch,
opening-state column, kind of valuation month and side of every `min` and `max` the full
grid reaches. The default run of a module is budgeted at five minutes, its compiled tests
apart and on the fast cores of the machine, where a processor has two kinds (M12); a module
past it records why, and what a cut would cost.

### V7 — CI: two more jobs for frlib (U7)

- `test`: every library in one process, as upstream runs it, now leaving out
  `test_*_fr_sec.py` beside the uslib and uklib modules. frlib's SEC conventions, registry
  and harness tests stay in it; the harness check's step covers frlib's copy; and the
  build tool's check (V4) is a step of it. Where an frlib module holds a total to `sum`'s
  last bit (H7), its guarded tests join the step that runs them on Python 3.11.
- `sec_fr`: a copy of `sec_uk` over frlib's SEC modules, one to a leg, the core on Windows
  and macOS and the full grid on Linux, Python 3.13, the full-grid legs installing docutils
  and setting `FRLIB_REQUIRE_DOCUTILS=1`. It comes with M1's first module.
- `cython_fr`: a copy of `cython_uk` over frlib's shards, `toolchain` and one per frlib
  model at stage `"EC"`, each leg setting `FRLIB_REQUIRE_CYTHON=1`, `FRLIB_CYTHON_SHARD`
  and, on Linux, `FRLIB_SEC_FULL=1`, and collecting `lifelib/libraries/frlib/tests` alone.
- Both run where the `changes` job selects frlib, and on every push to `main` and manual
  run.

*Why two jobs:* U7's reasons: each library's shard test reads its own job, and a leg takes
one library's variables.

### V8 — Documentation (U8)

Each product gets `model-sec.md` (D9), with the H1 *In-Force Implementation Notes* and
uklib Term's sections, and at its C step *The compiled model*. frlib's `index.md` gains the
SEC paragraph, a second model in each row of its models tables, a sentence in its
time-index convention for the SEC family (the valuation clock, D3), and at the close a
compiled speed table in uslib's form. `README.md`'s status and organization lines and
`MERGE.md`'s model-page note name frlib's SEC models beside uslib's and uklib's.

### V9 — How each step is built

As uklib's (its §7): one agent builds a step; a second reviews it against this plan, the two
before it and the tests, and injects faults to check that the tests catch them; the builder
reworks; the reviewer verifies the rework. Each step's record is appended to its product's
note. Agents work in worktrees of their own, each brief checking its base first (uklib's
M0, *Departures*), and every heavy run on this machine is one of at most two at once (§8,
K19).

### V10 — The calendar: each product keeps S's reading of it

H1's calendar is three readings, one per product, and each SEC model keeps its S model's,
enforcing that reading's limits rather than generalizing it:

- **Euro's valuation date is a 31 December close.** `t = 0` opens a financial year on
  every point: the crediting layer, the PPB's eight years, the rate path and expense
  inflation stay on `y = t // 12`, and only `duration(t)` moves to the policy clock,
  `duration_mth(t) // 12`. A point may be valued in any month of its policy year, the
  anniversary being its own; a future point is issued on a 1 January alone, `Data`
  refusing a negative `duration_mth` that is not a multiple of 12, since S has no partial
  first financial year (§6.5).
- **Rente's calendar is the point's own,** from `effective_year` and `effective_month`; the
  valuation month follows from them and `duration_mth`, and expense inflation counts the
  31 Decembers since the valuation month (§6.9).
- **PER rebalances at the plan year's start,** its reading of [S3]'s 31 December (§6.8).

No model takes a block valuation date as a Reference. The committed tables are test
points: Rente's twins imply five valuation months, from their effective dates, and no
`Data` rule ties them to one.

*Rejected:* for Euro, crediting at each contract's anniversary, which would reproduce S at
any month with MYGA's `_prev_anniv_init` but makes every `12 × y` read an R1a site, credits
a block in twelve months and counts the PPB in policy years: the wrong product. And a
valuation-month Reference with year-to-date state, which needs a partial-year form of the
crediting rule, the 4.5 % limb and the withdrawal cap that neither S nor its notes give;
it is the fallback if one is specified (K15).

---

## 3. Phase 0 — shared infrastructure (M0)

One milestone, before any model, in commits each reviewable on its own:

0. **S-side items**, if §9 items 7, 8 and 12 are confirmed, each in a commit of its own and
   first, so that every SEC copy inherits them: the caps and the uncapped rates;
   `test_mortality_caps_fr.py`; the product modules' CSV-set tests in uslib's subset form,
   and each test that writes a CSV into a product folder writing it beside a copy; EC's
   and Euro's unwired refusals; PER's indemnity window, with its notes, tests and goldens;
   and the docstrings' carriers.
1. **Tools** (V4): `_FR_` in `tools/sec_libraries.py`; the gen, bench and build tools'
   lookup and text; `tools/check_sec_harness.py` over both copies (V3); frlib's
   `build_sec_cy.py` and the check that the three copies are one file; `GATED` in
   `tools/select_libraries.py`.
2. **Registry** (V5): `fr_registry.py`'s helpers and SEC keys, no SEC model registered.
3. **Harness** (V3): `fr_sec_support.py`, with an empty `SEC_SPECS`, and
   `test_sec_support_fr.py`.
4. **Conventions** (V5): `test_model_conventions_fr.py` generalized, every S model passing
   unchanged and the SEC section inert until M1; `test_compiled_conventions_fr.py`, inert
   until M2; `test_cython_toolchain_fr.py`, which compiles `TD_FR_S` and holds it to
   modelx, so that `cython_fr`'s `toolchain` shard has a test from the start.
5. **Configuration**: frlib's `conftest.py` registers `cython`, `sec_full` and `docutils`,
   its `sec_build` fixture, and uklib's two hooks, scoped to frlib's directory and reading
   `FRLIB_*`; `test_conftest_fr.py` runs them on probes. `.gitignore` already covers every
   library's build output.
6. **CI** (V7): `test`'s third ignore and the two checks' steps; `cython_fr` with its
   `toolchain` shard; the `changes` job's `frlib` output; `sec_fr` comes with M1.

*Exit:* every S model of every library passes, unchanged but for item 0; uslib's and
uklib's suites, their SEC modules, and `gen_sec_points.py --check` and
`gen_sec_fingerprint.py --check` on all nineteen of their SEC models, are unchanged; the
harness check passes on both copies, and the build tool's check on three; doccheck reports
zero; a dispatched run of the workflow is green, `cython_fr`'s `toolchain` legs on Linux
and Windows among it.

### Record — M0, done 2026-12-15

Built as specified, in 23 commits after the plan's own, `d38f039` to `45313c5`, each one
item of the list above or part of one, and ten more after the review, to `0b5f47f`. Three
were written directly before the builders started: the registry (`d38f039`), the harness
(`4aaafee`) and the build tool's copy (`7d2f61a`). Four components were built by agents at
once, each in a worktree and on a branch of its own: the S-side items, the tools, the
harness's tests, and the conventions with the configuration and CI. Their branches touched
disjoint files and were merged by cherry-pick in this list's order. The builders injected
faults into their own work, 223 in all. The owner asked to stop part-way, on 2026-12-01, and
to finish on 2026-12-02; each builder resumed where its report stopped, and thirteen rulings
settled what they had asked.

A fifth agent then reviewed all 23 commits against this plan, UKLIB-SEC-PLAN.md and the
rulings. It reran the builders' checks, swept the nine S models itself, apart from builder
a's tools, and injected 16 faults of its own. It found no wrong number. Its sweep, every
value the cells cache and every return of every `result_*` and `check_*`, by type and
bits, moved only PER's window, TD's added column and the two refusals' 22 new values. Each
of PER's 592 moved values and 16 moved returns is exactly 1 % of BASE's transfer claims in
the newly charged months, and the worked example goes from 4,211.07 to 4,208.48 by hand.
- Three of its nine defects were checks a later step could pass unseen:
  - the product specs' rules took no notice of a builtin: a region defining `all()` passed
    the check and frlib's suite while every check calling `all` changed;
  - the hook test never made a test skip at setup, the very case the report hook exists
    for, so a hook cut to the call phase passed it;
  - the job tests held neither `cython_fr`'s Windows leg nor `FRLIB_SEC_FULL`, nor kept a
    `-k` out of its pytest, nor read the test job's frlib ignore, which, widened, leaves
    frlib's whole suite out of that job.
- Two were majors: the two repository tests of the harness check read uslib's harness,
  against CLAUDE.md and V3; and the caps guard counted a case that reads nothing.
- Four were minor: PER's notes on the window's last month and the grids' transfer figure;
  TD's documents on the PTIA ratio where the new cap binds; `_wrapped`'s docstring; and
  nothing held TD's `pols_if_init()` to its new column.

Ten commits more, `781e5b6` to `0b5f47f`, fix all nine and a 93-character line. Each fix is
shown by the fault it now catches.

**What exists now.**
- *The S-side items* (item 0), seven commits, `b0a2346` to `760ef26`:
  - The nine product modules' CSV-set tests ask for a subset of the CSVs beside the model,
    as uslib's and uklib's do, and every test that writes a CSV writes it beside a copy of
    the model, never into the product folder (`b0a2346`).
  - TD's count (`2c5d6a8`): `TD_FR_S`'s `model_point_table.csv` gains `pols_if_init`, 1.0
    on all twelve points, its last column, 19 of 19, as seven of the other eight hold
    theirs (Euro's is sixth of 20), and `pols_if_init()` reads it as they read theirs. It
    moves no number, and lets the generator read TD as it ships, which renames the column
    `policy_count` and refuses a table without (D5). The table holds none of the 44 names
    TD's `sources.md` cites, searched ignoring case and accents. §9 item 7 did not list it;
    it was added at the resume, when the harness's tests found the table without it.
  - The caps (`6c922e3`), §9 item 7. Every cap on a mortality or morbidity rate puts its
    bound second, `min(q, 1.0)`: TD's `mort_rate`, ADE's `mort_rate_ipt`, and `mort_rate`
    in Obsèques, Euro, UC, EC and PER's table basis. Newly capped: TD's and ADE's
    `ptia_rate`, PER's flat basis, and ADE's `itt_inception_rate`,
    `min(max(r, 0.0) * franchise_factor() * (1.0 + selection_load), 1.0)`, which keeps a
    blank rate NaN. TD's decrement is capped, `decr_rate = min(q_d + q_p, 1.0)`, and its
    monthly death and PTIA rates split it by the uncapped `q_d : q_p`, so that the two
    flows still add up to the total where the cap binds and are the same floats wherever
    it does not. `ptia_rate_base` stays uncapped, its docstring saying why: it feeds the
    pricing survivorship alone. Left as S has them: every lapse, surrender, withdrawal and
    exit bound, Dep's incidence floors, and Rente's rates. No shipped number moves: a sweep
    of every shipped point of the nine models through every `result_*` and `check_*`
    found each of the 2,241,330 values the cells cache, and each of the 935 returns, the
    same in type and bits.
  - `test_mortality_caps_fr.py` (`8000071`) is uklib's test on frlib's models: 17 cases on
    seven models, each feeding a NaN and then a value past 1, a test of TD's capped
    decrement and one of ADE's floor, and uklib's guard, which requires every registered S
    model to have a case or a reason in `NO_CAP` (Dep, §6.4; Rente, §6.9). 42 tests in
    about 5 s. Of 67 faults on the caps it fails 65; the two it passes move no value, as
    uklib's four did. It fails each of 8 faults on the guard and its premises.
  - The two unwired refusals (`e4ad358`), §9 item 12. EC's `proj_len()` calls
    `annuity_option_flag()`, which every report and check reads before projecting. Euro has
    no cell every report reaches first, so `avance_on()` is the first statement of each of
    its 11 `result_*` and `check_*` cells. Each has a test: a table electing the option, and
    every report refusing it by name while the other points project.
  - PER's transfer indemnity (`7061b36`), §9 item 8: 1 % of the acquired rights while
    `plan_year(t) <= 5`, five years from the first versement, as L. 224-6 gives it, where S
    charged four. The worked example's transfer claims go from 4,211.07 to 4,208.48; eight
    points' `claims_transfer` fall by 1.66 to 3.19, and the four plans five years old or
    more do not move. In the sweep, 592 values move, all in the newly charged months, and
    16 returns of `result_cf` and `result_cf_annual`; no check moves. The notes' two
    passages comparing the annual grid with the monthly one keep 4,211.07, both grids
    having run on four years, and say what the fifth takes off it.
  - Euro's, UC's and Dep's docstrings cite carriers by their `[S#]` tags (`760ef26`).
- *`fr_registry.py`* (`d38f039`): uklib's SEC keys' account and its helpers `meta`,
  `is_sec`, `point_keys` and `projection`. No SEC model is registered.
- *`fr_sec_support.py`* (`4aaafee`), generated by script from uklib's copy: uslib's harness
  outside its product specs, uklib's three spellings read as frlib's (`fr_registry`,
  `FRLIB_`, `_fr_sec`), the opening paragraphs rewritten, and an empty `SEC_SPECS` between
  the markers. `31fbda5` makes `sweep`'s docstring name frlib's conventions module.
- *`test_sec_support_fr.py`* (`897ab8f`, `de1bb31`, `7801b1d`, `45313c5`): uklib's harness
  tests, ported to `TD_FR_S`, 96 tests.
  - Every expectation of a model was re-derived by running it, such as the 9,997 values T1
    compares on point 1.
  - TD's twelve points are new business, so what only an S row in force reaches is read
    from `EC_FR_S`'s point 7, in force at four years, whose frame opens at month 48.
    `PER_FR_S`'s points in force would not do: S opens them at `t = 0`.
  - Dropped, its product spec being uklib's: the test of `_ask_every_life`.
  - The `require_cython` test asserts the failure, where uklib's let a skip escape
    `pytest.raises` (`7801b1d`).
  - The generator's tests read TD as it ships, once the count column was in (`45313c5`).
  - 96 tests in about 54 s alone, and 272 with uslib's and uklib's in one process, in
    either order.
- *The tools* (`babde9c`, `1f32858`, `ad1dec0`, `2ce32aa`):
  - `tools/sec_libraries.py` maps `_FR_` to frlib; the gen, bench and build tools' text
    and help name it. An frlib model name is refused today with a message, exit 2, since
    none is registered; a bare product name stays refused where it is ambiguous.
  - `tools/check_sec_harness.py` holds both copies (V3). With no argument, CI's form, it
    checks each copy against uslib's file under a heading of its own. A pair on the
    command line is uklib's unless `--copy frlib` names it; `--copy <lib>` alone checks
    that library's copy alone. Divergences are per copy, `DIVERGENCES` uklib's and
    `FR_DIVERGENCES` frlib's, and neither reaches the other copy. A copy's code holds no
    spelling of another library's, which now also keeps frlib's out of uklib's copy. On the
    tree: uklib's copy 149 statements compared, 77 and 76 set aside; frlib's 149, 77 and 1.
    Its tests, `test_check_sec_harness_fr.py`, 110 of them, fail each of 19 mutants.
  - `tools/check_build_sec_cy.py` (V4, §9 item 9) holds the three copies of
    `build_sec_cy.py` to one file, byte for byte, forgiving nothing; it shows a short diff
    against the version most copies share. Its 20 tests, on synthetic trees, fail each of
    14 mutants. The three copies' docstrings name frlib's.
  - `tools/select_libraries.py` gates frlib, and gives the `changes` job an `frlib`
    output.
- *`test_model_conventions_fr.py`* (`373b883`): uklib's generalization and its SEC section,
  inert until M1. The section was exercised on a scratch stand-in, `TD_FR_S` copied as a
  crude `TD_FR_SEC` at stage E: 263 passed, and each of 25 faults failed the test meant to
  catch it. `CLOSING_POLS_IF` is `{"Rente_FR_SEC"}`.
- *frlib's `conftest.py`* (`fccbb0b`): the `cython`, `sec_full` and `docutils` markers, the
  `sec_build` fixture, and uslib's two hooks, scoped to frlib's directory and reading
  `FRLIB_*`. `test_conftest_fr.py` runs them on probes, four runs, the fourth under
  uslib's and uklib's variables; each of 8 faults fails it.
- *CI* (`5864044`): the `test` job's third ignore, `*test_*_fr_sec.py`, and a step running
  `tools/check_build_sec_cy.py` beside the harness check's; the `changes` job's `frlib`
  output; and `cython_fr`, its `toolchain` shard on Ubuntu and Windows, Python 3.13, under
  `FRLIB_REQUIRE_CYTHON=1`, with `FRLIB_SEC_FULL=1` on Linux, where `changes` selects frlib.
- *The compiled conventions* (`ea5413b`). `test_compiled_conventions_fr.py` is inert until
  M2, C3, C4 and the release marked `cython` from the first model at stage EC, and its job
  tests read the workflow: `cython_fr`'s shards, its command and variables, the two jobs'
  `changes` gate, the `test` job's two checks, `sec_fr`'s list from M1, and the 3.11 step's
  frlib node ids. `test_cython_toolchain_fr.py` compiles `TD_FR_S` with frlib's
  `build_sec_cy.py`, its caches sized from `product-spec.md` and S's frame, `t` 686 and `y`
  58, and holds `result_cf()` to modelx on all twelve points at `rtol` 1e-12; here the two
  are equal bit for bit.

- *The review's fixes*, `781e5b6` to `0b5f47f`:
  - *The product specs' rules* (`23a00b6`). `check_sec_harness.py`'s `PRESET` names what a
    module holds before its first statement runs, the builtins, `__builtins__`, `__file__`
    and `__cached__`, and a region may bind none of them nor declare one `global`.
    `fr_sec_support` finds the build tool by its `__file__`. No region binds one today.
    Five cases more in each library's tests of the check, each in both files: against the
    check as it was, all 20 fail.
  - *The repository tests* (`84d9f1b`). Ruling 6 had narrowed uklib's
    `test_the_repository_s_two_harnesses_agree_and_keep_to_the_rules` to `--copy uklib`
    and given frlib's module a mirror, `--copy frlib`; both read uslib's file. Both are
    removed: the test job's step holds the copies on every pull request, and each
    library's compiled conventions hold the job to that step. `--copy <lib>` without a
    file stays, for work on one copy.
  - *The hook test* (`ff79aba`): two probes that skip at setup, a compile probe
    parametrized over no model and a docstring probe marked skip, errors under frlib's
    variables and skips under the other libraries'. The hook cut to the call phase fails
    it.
  - *The job tests* (`76f24f0`). The `cython_fr` test holds `os` to Linux and Windows,
    `FRLIB_SEC_FULL` to `'1'` on Linux alone as the step sees it, pytest to no option
    beyond `-q`, `-v`, `-r`, `--durations` and `-m`, and no `PYTEST_ADDOPTS` or
    `PYTEST_PLUGINS`. A new test reads the test job's `--ignore-glob` and `--ignore` as
    pytest does and holds them to frlib's `test_<product>_fr_sec.py` modules, present or
    to come, and nothing else of frlib's. Each of ten workflow faults fails the test meant
    for it, the review's three among them.
  - *The caps guard* (`12d735f`): a case counts only if it reads a rate, and each case
    test asserts it read one.
  - *Prose* (`23d888c`, `7dfb316`, `21be5cb`): PER's indemnity applies while the month of
    exit opens inside the plan's first five years, and model.md qualifies the grids'
    0.35 % as the notes do; TD's PTIA ratio is exact wherever `ptia_ratio × q_d ≤ 1`, the
    notes' `ptia_rate`, gate and step 7 taking the cap; `_wrapped`'s docstring says what
    `textwrap` breaks on Python 3.13.
  - *TD's count* (`0b5f47f`): a copy whose point 2 holds 2.0 doubles that point's counts,
    exactly, and its cash flows. The literal `return 1.0` fails it.
  - `781e5b6` wraps the one added line over 92 characters.

**Departures and precisions.**
- Two changes to uklib's `test_check_sec_harness_uk.py`, which §3 did not list: the five
  builtin cases, and its repository test removed, so that it reads no library's harness, as
  V3 says it does and CLAUDE.md requires. It holds 98 tests of the check, from 89. Ruling 6
  of the resume, the session's own, is withdrawn with it (above).
- uklib's copy of the harness may no longer hold frlib's spellings, as frlib's may not hold
  uslib's or uklib's.
- `select_libraries.py`'s outputs moved into a function, so that a doctest shows the
  `frlib` output; the build tool's first docstring line names no library.
- The CI commit came before the compiled conventions, as in uklib's M0, so that each
  commit's suite passes.
- `test_conftest_fr.py`'s fourth run sets uslib's and uklib's variables, shards among them:
  with three libraries there are two neighbours to read wrongly. The compiled conventions
  add a job test uklib's lacks, the `changes` gate of `cython_fr` and `sec_fr`.
- The 3.11 step's job test holds frlib's node ids alone and skips, saying so, while the step
  names none; uklib's still holds the step whole (ruling 10).
- `EXTRA_POINT_ASSERTIONS` keeps frlib's two S entries (ruling 9).
- ADE's inception floors and then caps, both bounds second (ruling 1), where IP's floors
  with `max(0.0, r)`.

**Measured for K6.**
- frlib's suite went from 812 passed and 5 skipped in 106 s at BASE to 1,094 passed, 27
  skipped and 1 deselected in 196 s, `-m "not cython"`, on this machine with other runs
  beside it.
  - The 282 new passes: the caps' 42 and the refusals' 2; the harness check's 110 and the
    build check's 20; the harness tests' 96; the conftest's 4 and the compiled conventions'
    8.
  - The 22 new skips are on empty parameter sets: 8 SEC conventions and 14 compiled
    conventions.
  - The deselected test is the toolchain compile: 1 passed, 1,121 deselected, in 23 s,
    as the `cython_fr` `toolchain` leg runs it (`FRLIB_REQUIRE_CYTHON=1`).
- At `0b5f47f`, after the review's fixes: 1,105 passed, 27 skipped and 1 deselected in
  190 s, `-m "not cython"` under `FRLIB_REQUIRE_DOCUTILS=1`; the compile leg 1 passed,
  1,132 deselected, in 21 s; doccheck 549 pages, no warning. The 11 new passes are the
  check's 10 builtin cases, the test job's ignores and TD's count, less the repository
  test.
- uslib and uklib: their 38 `--check` runs give BASE's output, byte for byte, in b's run
  and the review's; their tests that read a changed shared file pass, 441 in the review's
  run; their `toolchain` legs pass here, in 20 s and 21 s; and uklib's tests of the check
  pass, 98 after the fixes.
- In CI, Tests run 72 on `92f6968`, dispatched 2026-12-15, the gate's dispatched run: all
  114 jobs passed, 1 h 34 min from dispatch to the last.
  - `cython_fr`'s `toolchain` legs: 1 passed, 1,132 deselected, in 20.9 s on Ubuntu with
    gcc and 38.1 s on Windows with MSVC, each leg a minute and a half or less.
  - The `test` job's Ubuntu leg on Python 3.14 went from 7,258 passed and 129 skipped in
    45 min 41 s, in run 70 on `4de4d35`, `main` before this plan, to 7,560 passed and 152
    skipped in 41 min 13 s: frlib's 293 new passes and uklib's 9, and frlib's 22 new skips
    and its toolchain compile, which that job, installing no compiler, skips.
  - The harness check's step takes under a second.

**Carried into M1 and after.**
- `sec_fr` comes with M1's first module, `TD_FR_SEC`'s.
- `TD_FR_SEC` refuses `q_d + q_p > 1` (§6.1); S's split of the monthly rates uses the
  uncapped sum.
- `TD_FR_SEC` keeps months before issue off its tables: on the stand-in they reached
  policy year 0 in `lapse_table` and `benefit_schedule`, and S's acquisition and count
  checks need D5's forms.
- PER's goldens moved at `7061b36`; `PER_FR_SEC`'s twins and fingerprint come after it.
- Euro's refusal: `Euro_FR_SEC` may refuse an advance in `Data` or `proj_len()`, one place,
  compile-neutral, leaving S its per-report calls.
- At M2, `_compile_test` goes, and the conftest's parenthetical with it, as uklib's did at
  its M2.
- uklib's job test of the 3.11 step narrows to uklib's node ids when the first frlib
  module joins the step (ruling 10).
- The review's blind spots in uslib's and uklib's own tests, left as uklib's M0 left
  uslib's (U7): uklib's hook test makes no test skip at setup, and uslib's hooks have
  none; their job tests hold neither the compile job's Windows leg, nor its `SEC_FULL`
  variable, nor keep a `-k` out of it, nor read the test job's ignores; their
  `test_require_cython_skips_and_the_cython_job_fails_instead` lets a skip pass, which
  frlib's catches; their harnesses' `_wrapped` docstring says `textwrap` would break
  `1.99e-05`; and neither has a job test of its compile job's `changes` gate.
- pandas 3.1.1 reads `HARD_FLOATS` exactly, so the floats test's control half is inert on
  this machine.

### Record — `main` merged, with jplib's SEC models, 2026-12-21

While M1 was built, `main` gained jplib's nine SEC models (`85a929a`, JPLIB-SEC-PLAN.md),
whose M0 had taught the shared tools a third library as this plan's M0 taught them frlib.
The owner had `main` merged before M1's CI run, so that one run serves both. Eleven files
conflicted, most of them in lists and prose, which now name four libraries. What was more:
- `tools/check_sec_harness.py` keeps jplib's form, on which jplib's tests rest. A copy is
  known by its file's name (`COPIES`), so `--copy` is gone. `DIVERGENCES` is one dict, whose
  entry holds for every copy or, as `{library: reason}`, for those it names, so
  `FR_DIVERGENCES` is gone. Each copy is reported on its own, and one missing where the tool
  looks for it is refused. Into it go frlib's copy and the rule of `23a00b6`, that a product
  spec rebinds nothing the module holds before its code runs (`PRESET`), which jplib's specs
  keep as they stand. `test_check_sec_harness_fr.py` is rewritten to it, 123 tests, its runs
  with no argument over the three copies. So *The tools* and *The review's fixes*, above,
  describe the check as it was.
- uklib's test of the check on the repository's own harnesses, which `main` still had, stays
  removed (`84d9f1b`, CLAUDE.md).
- `build_sec_cy.py` is one file in four libraries. `tools/check_build_sec_cy.py` holds them,
  the tool jplib's J4 had left to be added.
- The workflow holds jplib's jobs as `main` has them and frlib's as M1 left them. The `test`
  job leaves out both libraries' SEC modules, and `changes` gates all four libraries: 164
  jobs. K6's 158 at this plan's close become 206, with jplib's 48.
- A bare `term_life` or `whole_life` now names an SEC model in two libraries, and the build
  and benchmark tools refuse it; their examples name the library (JPLIB-SEC-PLAN.md J4).

Checked on this machine, on the merged tree: the tests of all four libraries that read the
workflow, a shared tool or a harness, 992 passed and 9 skipped; frlib's suite but M1's
module, whose files the merge does not touch, 1,148 passed and 14 skipped; the 8,434 tests
CI's `test` job collects, in one process; `doccheck.py`, 589 pages and no warning; frlib's
and jplib's toolchain compiles; and both `--check` tools on one model of each library. In
CI, run 76 on the merge passed all 164 jobs (§6.1, *Record — M1*).

### Record — `main` merged, with krlib's and delib's SEC models, 2026-12-28

Since the merge above, `main` has gained krlib's ten SEC models (`caf9b28`,
KRLIB-SEC-PLAN.md) and delib's ten (`d79ea34`, DELIB-SEC-PLAN.md), whose M0s taught the
shared tools their libraries. The owner had `main` merged into this branch once its pull
request was open, since GitHub runs no tests on one that conflicts. Thirteen files
conflicted, in lists and prose, which now name six libraries: `main`'s entries stand as they
were and frlib's are added. What was more:
- `tools/check_sec_harness.py` holds five copies. krlib's and delib's product specs keep the
  rule of `PRESET` as they stand. `test_check_sec_harness_fr.py` runs over the five, 133
  tests, on none of the repository's divergences, which are krlib's and delib's.
- krlib's suite, which holds every node id of the step on Python 3.11 to a library whose
  suite holds it, takes frlib's; jplib's suite leaves that to krlib's, as on `main`.
- uklib's test of the check on the repository's own harnesses, which `main` had kept and
  changed, stays removed (`84d9f1b`, CLAUDE.md).
- `build_sec_cy.py` is one file in six libraries, `main`'s code under a docstring that names
  the six, and `tools/check_build_sec_cy.py` holds them.
- The workflow holds `main`'s jobs, with its 120 minutes for the `test` job (180 since,
  below), and frlib's as M11 left them: 273 jobs. K6's 206 at this plan's close become 310,
  with krlib's 52 and delib's 52.
- `README.md` and `MERGE.md` said that frlib has no SEC model and that nothing holds the
  build tool's copies to each other. They now say what is so; the lines V8 asks for wait on
  M19 for the other seven models.

Checked on this machine, on the merged tree: the conventions of all six libraries, 3,718
passed and 95 skipped; the tests of their conftests, harnesses and shared checks, 1,194
passed; frlib's whole suite, its share of those included and both SEC modules at their
default grids, 2,419 passed; its 16 compile tests, and the toolchain compile of each of the
other five libraries, whose build tool's text had changed; `doccheck.py`, 673 pages and no
warning; and both `--check` tools on one model of each library and on both of frlib's. CI's
`test` job collects 10,144 tests: all of `main`'s but uklib's removed one and ten that frlib
had replaced before the merge, and 442 more, uklib's ten and frlib's 432.

With both libraries in, the `test` job's legs took between 73 and 109 of its 120 minutes, in
runs 84 and 85, on one tree. Python 3.11 on Linux, the slowest, took 109 in one and 77 in
the other; three of the 24, all on macOS, were never given a runner. frlib's SEC tests add
two minutes to a leg on this machine, about three there, and run 88, the first with both of
its SEC models in, took between 82 and 104 on the ten legs that had a runner. delib's ten
models had added about 18 to a leg, so frlib's seven to come may add 12 more, which takes
the slowest leg to about 124 before the half hour it can differ by. The owner settled it on
2026-12-29: the limit is 180 minutes, after 150 for run 88.

---

## 4. Per product: the recipe

Each product follows the recipes as the two plans' records settled them: Phase 1 by
USLIB-SEC-PLAN.md §5.1, uslib Term's template and *Precised at M3*, and the *Carried into
Phase 1* list of uslib's M14; Phase 2 by its §6.1 and Term's Phase 2 template; and both as
UKLIB-SEC-PLAN.md §4 and uklib's records carried them. The items that most often cost a
product a fix stage are uklib's §4 list, unchanged: the clocks; no policy month as `t`
(R1a); one cell a month for every chain; caps and refusals; the valuation-clock inputs
(D7); and compile-neutral writing. frlib's products add:

- **Annual terms on a monthly grid.** frlib's S models key the contract year by
  `duration(t) = t // 12` and test its events by `t % 12`, `(t + 1) % step` and
  `12 × duration(t)`. Every such test becomes a test of `duration_mth(t)` or
  `policy_year(t)` (R1a), and no `%` reaches a month before issue, where Python's `%` makes
  policy month −12 an anniversary: re-clocked alone, PER took a versement at `t = 3` on a
  row issued at `t = 15`.
- **Pricing on its own clock** (H11). A policy-year equivalence or a conversion's tariff
  read inside `Projection` becomes a `_py(y)` cell or a cell on the pricing clock, never a
  policy month passed as `t`.
- **frlib's inflation by policy year** moves onto `t` (D7), `(1 + i)^(t // 12)`, as uklib
  Term's did; Rente's counts the 31 Decembers since the valuation month (V10); Euro's and
  PER's already run on `t`.
- **Revalorisation as history** (H3). A discretionary rate is a flat Reference from the
  valuation date, the steps already credited an opening column with a K14 test.
- **In-claim rows** (ADE, Dep). The twins take the generator's clock, `duration_mth = 12n`,
  `n` the least whole year holding the claim, IP's form (UKLIB-SEC-PLAN.md §9 item 11); a
  twin's loan or guarantee is restated to match.
- **Totals and sums** (H7). Neumaier's loop wherever three kinds or more can be non-zero,
  held to S by `float.hex`, the guarded tests joining the 3.11 step.
- **What TD's C step settled** (M2). An array of ages starts at its table's first age, not
  at 0 as §6's *C* lists have it: a key in a file sizes no array. From its C step on,
  `net_cf` refuses a flow that is not a finite number, naming the point, the month and the
  flows. And `Data` asks for no column that a label alone reads: the label raises when it is
  asked.
- **What Euro's E step settled** (M11). A check's tolerance is a share of the largest amount
  it has added up, S's own the least, and an infinite one passes nothing. An account that a
  capped withdrawal empties is credited nothing at or below `depletion_threshold`, half a
  cent; on a row in force T2 ends at the close that empties it, and the product written out
  in the module holds the months after. Where a total stands beside its parts, the
  projection opens on the parts and the total is their control. And a test types no computed
  number of a committed table: pandas before 3.1 misreads the last digit of a quarter to a
  third of them.
- **What ADE's E step settled** (M3). An assumption never scales what an opening state holds
  as a fact: `claim_admission` stays at 1.00 on an extract, and what is to come has a
  Reference of its own. Every state S reaches is accepted as an extract writes it, amounts
  to the cent and shares to six decimals, and the projection opens on it as it stands. A
  check S states from issue keeps its range, the months before the valuation date among
  them. And the variants part every parameter the shipped points let coincide: terms,
  covers, caps and bases.
- **What Euro's C step settled** (M12). A finite bound is met by `float()` of the Reference,
  `float(x) <= 1.7976931348623157e308`, and a rate is raised to a power as `1.0 + float(x)`:
  beside a numpy single the bound is cast to an infinity, and Python's own power takes no
  single. Caches of one outer size and as many dimensions take one inner width, for gcc. A
  test asks the spec's `twin_arg_map` for every key S can hold, since the comparison skips
  what it answers `None` for. And a decode is tried on files out of sorted order, S's
  readers sorting theirs.

---

## 5. Tests

Each product's `tests/test_<product>_fr_sec.py` holds what UKLIB-SEC-PLAN.md §5 lists, in
the settled forms, with `FRLIB_SEC_FULL=1` for uklib's variable: T1 in the conventions
suite; T2 on the splice grid, a core by default; T3; T4 at 2.5 with every zero-shipped
assumption on; T5, its every-state test at the windows' edges by default and every month
on the full grid; T6; the product's own facts, the rules test, the cold depth bound at each
chain's longest cover, the caps and NaN tests, the runner's block and the committed derived
and future rows compared with S frame by frame; C2, the fingerprint frozen at V2's step;
and at the C step C1, C3–C5 through the compiled conventions, C4 on the splice grid in
chunks and at the contract's extremes, the compiled refusals, the 1 MiB stack and the main
thread at the longest cover, a Reference set late, the compiled runner and its refusal
leg, and C6 by `bench_sec_cy.py`, recorded in `model-sec.md`.

Two of frlib's own forms bind every module that meets them: each history column of H3 has a
K14 test whose column departs from what the References give; and where an economic path
ships flat in time, as three of EC's five do, T2 runs on copies on which every field steps,
since a clock error is invisible on a flat path (uslib's RILA).

---

## 6. Per-product notes

Each note follows USLIB-SEC-PLAN.md §7's form, as uklib's did: what S does today, what E
needs (the opening state, the rebase of every policy month read as `t`, the inputs' clocks,
counts and caps, the splice months), and what C needs. **S**, **M** and **L** are small,
medium and large; "never reached" lists cells no report or check evaluates, which
`sample_sec.py` must call. Every figure was measured by the product's survey (§1).

| Model | S clock today | In force in S | E | C | The crux |
|---|---|---|---|---|---|
| TD | policy | — | M | S | the revisable cotisation's history; a three-cell count chain; `q_d + q_p` refused past 1 |
| ADE | policy; in-claim rows restart it | in claim only | M | M | a healthy policy in force; 36 ITT cohorts as companion, `[t, 37]` at C; a Neumaier total |
| Obsèques | policy | — | M | M | the paid-up strand; the revalorised capital's history; chains blocked by year at C |
| Dep | policy; in-claim rows restart it | in claim or reduced only | L | L | five ledgers; cohorts pooled past the franchise; `math` |
| Euro | valuation, whole years | at a 31 December close; four states lost | M | M | the calendar; eight PPB vintages; three Neumaier sums |
| UC | policy | — | M | M | two coupled legs; the path re-based per row; nine chains blocked by year |
| EC | policy, late frame | anniversaries; two states lost | M | M | opening in any month; two economic paths as monthly companions; an eight-cell chain |
| PER | valuation, whole years | complete at anniversaries | S | M | the off-anniversary clock; the indemnity window; a Neumaier total |
| Rente | policy | — | M | M | SPIA's chassis; the revalorisation's history; the tariff's clock; the stack at age 50 |

### 6.1 Temporaire décès — `TD_FR_SEC` (E: M, C: S)

*Today:* the policy clock from issue, `duration_mth(t) = t`, frame `0 .. proj_len() − 1`,
`proj_len() = 12 × (cover_end_age − issue_age)`. No in-force column: all twelve points are
new business, frames of 120 to 420 months; the sweep caches 142,007 values and all 48
checks hold. `pols_if(proj_len())` is the expiring cohort, 0.27886852 on point 1, read by
the closure check alone. S recomputes everything but the count from static data on the
policy clock, so at the shipped References the count alone would reopen it, inflation
aside (D7). An in-force point's history is no assumption, though (K14): five of the seven
columns below matter only with a module on that ships off.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`. S could rebuild each
from issue at unchanged References; none survives those References moving at the valuation
date, and the three lapse columns are the block's experience, which S can only replace with
its expected path. Every state is a scalar; no companion.
- `lapse_cum_init`: the cumulative lapse ratio entering month 0, a ratio to the issued
  cohort, count-free.
- `lapse_cum_prev_anniv_init`: the ratio at the anniversary that opened the year under way,
  which that year's selective-lapse loading reads (S's `lapse_cum(12 × duration(t))`):
  point 1 at λ = 0.25 valued at 54 reads 0.312452 there, 0.332823 at the instant. Equal to
  `lapse_cum_init` on an anniversary, which `Data` checks; 0 in policy year 1.
- `cohort_frac_init`: the issued cohort's share in force entering month 0 (0.647387
  there), turning later lapses into shares of the issued cohort, as `Term_UK_SEC`'s
  `cohort_frac` does. A β of 1.5 set at the valuation date moves S's `lapse_cum(60)` 6.60 %
  at λ = 0.25.
- The *cotisation révisable par âge*, struck at each anniversary on the card in force:
  - `tariff_factor_init`: the card's drift already given, for the year under way, later
    anniversaries stepping at today's `tariff_drift` from month 0, as `Term_UK_SEC`'s
    `idx_factor_init`. S compounds `(1 + d)^duration(t)` from issue: 2 % set at month 66
    lifts point 1's cotisation of the year under way from 2,955.00 to 3,262.56.
  - `prem_pp_init`: that year's annual cotisation, fee included, read for its remaining
    instalments and by the shock at the next renewal; on an anniversary, the closing
    year's, the anniversary at `t = 0` repricing at today's card and References (the
    month-0 rule).
  - `prem_pp_prev_init`: the year before's, read only by `shock_lapse_factor` mid-year
    from policy year 2, blank elsewhere. At β = 1.5 a 2 % drift moves point 1's year-3
    factor from 1.420796 to 1.462212.
- `prem_refund_pp_init`: the cotisations collected before month 0, read while
  `duration_mth(t) < 12 × waiting_period_y()`; a two-year window on a monthly payer
  refunds 672.48 at month 23, 679.05 under a 2 % drift.
- `level_premium`, S's column, required above 0 on a `constante` point in force: S
  re-strikes it, and point 2's 3,914.39 moves −1.00 % at a `tech_rate` of 1 %.
- None for PTIA, the suicide void or the waiting period's edge, read off `duration_mth`
  and the age.

*E — rebase* (R1a), sixteen sites:
- the frame, base and expiry tests: `pols_if`'s `t < 0 or t > proj_len()` and `t == 0`,
  `pols_if_at`'s `AFT_DECR`, the bases of `lapse_cum` and `prem_refund_pp`, and
  acquisition on `t == 0`;
- policy months passed as `t`: `lapse_cum(12 × duration(t))`, and the level-premium
  equivalence's `mort_rate_base(12 × (y − 1))`, `ptia_rate_base(12 × (y − 1))` and
  `prem_tariff_pp(12 × y)`, to `_py(y)` cells (H11);
- the one look-back across `t`, `shock_lapse_factor`'s `prem_pp(t − 12)`, to a
  policy-year cotisation `prem_pp_py(y)` that reads the two history columns before month 0;
- the drift's and inflation's exponents from issue; the checks' roll-forward and closure;
  and `result_cf_annual()`, whose first row on an in-force point is a partial year.

Before issue S raises in 9 cells and is silently wrong in the rest: at `t = −1` on point 1,
`prem_rate` and `mort_rate_base` read age 57 and `in_waiting` is true. At `t = proj_len()`
20 cells raise, age 75 being in neither table. Each rate and flow goes behind
`is_active(t)`, the count alone running on to the expiring cohort.

*E — inputs, counts and caps.* No economic path; `tech_rate` is flat. Expense inflation
steps by policy year from issue, frlib's house form; D7 puts it on `t`,
`(1 + i)^(t // 12)`: point 1 restated at 60 pays 2.30 of maintenance a month in S against
2.08, so T2 sets it to 0. Counts: S names `BEF_DECR`, `BEF_LAPSE` and `AFT_DECR`; SEC adds
`BEF_NB` and keeps S's expiring cohort. Acquisition on `pols_new_biz(t)`; the 40 % initial
commission is a year-1 rate on instalments collected. Caps (H6): `mort_rate = min(1.0,
base × sel)`; `ptia_rate = ptia_ratio × mort_rate` and `decr_rate = q_d + q_p` uncapped,
though the notes require `q_d + q_p < 1`. A blank table rate at age 60 reads as certain
death, `decr_rate(24)` 1.2 and `pols_if(25)` complex, all four checks holding. SEC caps
`min(q, 1.0)`; `decr_rate` refuses `q_d + q_p > 1`, naming the point, the month and
`ptia_ratio`; `proj_len()` a negative or non-finite `ptia_ratio`; `Data` a blank, text,
negative, infinite or above-1 rate. No cap binds as shipped (largest rate 0.0159).
`lapse_rate`'s `min(1.0, ·)` keeps S's order.

*Splice months:* 1, 3, 6 (on and between instalments); 11, 12, 13 (the first renewal; the
suicide year, the 40 % commission and point 9's waiting period); the renewal at age 60,
where the card steps 38 % and at β = 1.5 the shock bites (24, 96, 180, 240 and 360 on the
points that reach it), and 30 mid-year, reading two cotisations already struck; the young
card's steps (point 7's 12 to 60, point 10's 60 to 168); 36 (ultimate lapse); 47, 48, 49
and 54, since at λ = 0.25 the lapse ratio passes 0.30 at the fourth anniversary on every
point; the PTIA gate, 83 to 85; the final year's zero lapse; each last month. Each with
λ 0.25, β 1.5, drift 2 % and `acc_share` 0.1, inflation 0, mid-year and on an anniversary.
Variants: a two-year window on a monthly payer; `constante` fractionated; the caps binding,
on a scaled table and at a large β.

*C:*
- To arrays: `premium_rate_table` to `[card, age]` and `mort_table` to `[age]`, both padded
  from age 0; `lapse_table` to `[policy_year]` and `benefit_schedule` to `[schedule,
  policy_year]`, each last year an int cell; `freq_loading_table` per point to
  `prem_cycle`, `prem_instalments`, `prem_freq_load` and `prem_freq_fee`.
- Decoded: `premium_form`; the three keys; `level_premium`'s 0 to a value and a flag (R8);
  `sex`, `smoker`, `policy_id`, `issue_date` and the keys' labels as `"reporting"`;
  `benefit_shape` refused unless `constant` (H10).
- Codes: `BEF_NB` 0 to `AFT_DECR` 3; `DEATH`, `PTIA`, `LAPSE` and `ALL`, written left to
  right (H7). `tariff_annuity`, `tariff_prem_pv` and `check_decrement_closure_resid` are
  Neumaier loops, the last from `t_entry()`.
- Per-`t` pandas in `prem_rate`, `mort_rate_base`, `lapse_rate_base` and
  `benefit_factor`; 17 `model_point()` accessors.
- Caches: `t` to 12 × 57 + 120 + 2 = 806, issue at 18 and cover to 75; the policy-year
  cells to 57; `pols_if_at` and `claims` `[806][4]`. No `life`, no `k`.
- Bounds S does not enforce: entry 18 to 65 (issue age 70 projects 60 rows), cover to 75,
  and a frame of a month or more (cover to 75 issued at 75 projects nothing, every check
  holding). `proj_len()` refuses each through `issue_age_min` 18, `issue_age_max` 65 and
  `cover_end_age_max` 75, and a cover ended by the valuation date.
- Never reached by a report: `benefit_shape`, `issue_date`, `lapse_cum` (read only under
  λ ≠ 0), `policy_id`, `sex`, `smoker`; by one point alone, `prem_refund_pp` and the
  level-premium cells. `sample_sec.py` calls each, with λ on.
- Cold depth: S's count runs three cells a month (`pols_if(t)` →
  `pols_if_at(t − 1, "AFT_DECR")` → `pols_if_at(t − 1, "BEF_LAPSE")` → `pols_if(t − 1)`):
  cold `net_cf(419)` on point 10 runs 1,266 deep, 3 × 419 + 9, and at the longest cover,
  684 months, 2,058. D5's form makes it one cell a month, and `cohort_frac` and `lapse_cum`
  read no count, so the compiled cold call runs at most 684 months of chain and its
  overhead, under the 932 levels `Term_US_SEC` ran in 232 to 236 KiB (F7).

TD settles for ADE and Obsèques, which take its decrement, exclusion and expense cells: the
revisable cotisation as a policy-year path, its last two years history and an anniversary
at `t = 0` repriced at today's card; PTIA with no state and `q_d + q_p` refused past 1; the
suicide void and the waiting period on the policy clock, guarded before issue; the refund
history; and the selective lapse count-free from its year-opening ratio, the shock's
`t − 12` gone.

#### Record — M1, done 2026-12-21

Built in two commits, as V1 and §7 ask: `TD_FR_S` copied with only `_name` changed
(`4dfba24`), and the enhancement (`12228aa`), the review's rework folded into it; the Phase
1 fingerprint frozen alone (`e1295e6`). One agent built it, injecting 68 faults, all caught.
A second reviewed it: it reran the builder's checks, wrote the product out again from
`technical-notes.md`, which 1,320 random points under two regimes of References and tables
agree with to 5e-12, swept the twins by value, type and bits, and injected 37 faults of its
own, of which eighteen survived. It found no wrong number, and four defects of substance:
- *A true extract refused.* `Data` held the total collected to the point's own cotisations
  within two cents, the rounding of three columns, so an extract whose instalments were
  billed to the cent failed it: S's point 4, paid monthly, at months 7 to 23, and the whole
  table with it. The rule now allows half a cent more for each instalment counted, and a
  test holds every state S reaches as an administration system holds it, its shares to six
  decimals, its amounts to the cent and its instalments billed to it (K5).
- *A re-rating documented twice.* The pages called `premium_rate_table.csv` the card of the
  valuation date and `tariff_factor_init` the drift since issue, and the model multiplies
  the two: a reader who loaded the card in force and recorded the drift would re-rate each
  policy twice, 10.41 % more premium over the frame of the anchor cell at 66. The factor is
  now the re-ratings the file does not hold, `1.02^5` beside the card of issue and 1 beside
  the card in force, and a test holds the two as one projection. No formula moved.
- *A CI job whose test passed it broken.* `sec_fr`'s test passed with no leg on the full
  grid, on Linux alone, with a `-k`, and under `continue-on-error` or `PYTEST_ADDOPTS`. It
  now holds each module's three legs, an `exclude:` of one module's among what it reads,
  and whatever could leave a test out or hide a failure. M0's test of `cython_fr` had left
  an `exclude:` and `continue-on-error` open, and is held alike. uslib's and uklib's tests
  of their own jobs still ask no more than this one did; the jobs are right as committed.
- *A splice that could lose what it is there for.* The test of the core's reach asked only
  for a policy year past 30 and for the second card's name, so it passed with the stepping
  benefit schedule or the second card's rates gone; without the schedule, one read a year
  late passed the full grid. Each of the splice's two tables, four References and four
  variants now has a branch that is lost with it.

Its minors were gaps of the same kind: no test that a check can fail, none of a cotisation
the point does not carry or of a level on the `revisable` form, none of a table's lines out
of order or of three and six instalments a year, none that an exemption is needed or that
the splice compares with no floor; a missing warning, that an extract written after its
anniversary's renewal renews twice; and two columns said to be measured at the valuation
instant that look back from it. Each is closed. T1 now fails an exemption no twin needs,
for every product to come.

The rework was shown by 55 faults, each caught: the 17 survivors it set out to catch, and
38 more of their kinds, among them each ingredient of the splice, dropped in turn. The
eighteenth survivor, a runner that no longer collects what it releases, waits for M2's
compiled release test.

**What exists now.**
- *`TD_FR_SEC` at stage `"E"`.* `Projection` holds 106 cells, `TD_FR_S`'s 85 and 21 new: 32
  of S's unchanged, 15 with a new docstring only, 38 rewritten.
  - The clocks and the count: `policy_count`, `duration_mth_init`, `expiry_mth`, `t_entry`,
    `is_active`, `duration_init` and `pols_new_biz`; the count is one cell a month, its
    base at `t_entry()`, running on to the expiring cohort.
  - The opening state's seven accessors, `lapse_cum_prev_anniv` and `cohort_frac`, so that
    the selective-lapse loading needs no count.
  - The policy-year cells, `prem_rate_py`, `prem_tariff_pp_py`, `prem_pp_py`,
    `mort_rate_base_py` and `ptia_rate_base_py`, which replace every policy month S passes
    as `t`, the `prem_pp(t − 12)` look-back among them.
  - Three References hold the contract's bounds, `issue_age_min` 18, `issue_age_max` 65 and
    `cover_end_age_max` 75.

  `Data` holds 14 cells, seven of them the tables' extents, and `future_horizon_mth` 120.
- *The opening state* (D6), as the list above has it: seven columns, each documented in
  `model-sec.md` with the instant it is measured at, and `level_premium` above 0 on a
  `constante` point in force. No companion. An anniversary at the valuation date is month
  0's own step, at today's card and References.
- *The refusals.* `Data` checks the model point table by sixteen rules and the five
  assumption tables, naming every point or line at fault; `proj_len()` the contract's
  bounds, a cover ended by the valuation date and the domain of each of the 19 numeric
  References; `decr_rate` an insured decrement past 1, or NaN, naming the point, the month,
  both rates and `ptia_ratio`; `shock_lapse_factor` a multiplier that is not finite; and the
  two age-table readers an age beyond their table.
- *`model_point_table_sec.csv`*, 21 rows generated from TD's `SecSpec`: S's twelve points as
  twins; point 1 in force at 54 and 203 months, points 2, 4, 9 and 8 at 60, 30, 6 and 90;
  two more read from S under a 2 % drift, point 1 at 66 and point 10 at 72, so that a
  committed row carries a factor other than 1; and point 9 issued at `t = 13`. Searched,
  ignoring case, accents and punctuation, for the 59 names `sources.md` cites: none.
- *`tests/test_temporaire_deces_fr_sec.py`*, in uklib's settled forms: T2 on 37 of 330
  splice cases by default and T3 on 8 of 31; T4 to T6; the rules test; the cold-depth bound;
  caps and NaN; the runner; a K14 test for each history column; a restatement a month on;
  and `_written_out`, the product written out month by month from the notes, which the model
  agrees with to 1e-9 as each of the 15 assumption References and five tables changes at
  the valuation date. Every model it reads is released as it is closed.
- *The rest*: `run_sec.py`, `model-sec.md`, the registry entry, the generated pages, frlib's
  `index.md`, and the `sec_fr` job over `[temporaire_deces]`. The conventions ask `c4_also`
  of stage `"EC"` models alone.

**Departures and precisions.**
- The contract's bounds and the `benefit_shape` refusal (H10) are at E, where this note had
  them at C, since T5 asks for them.
- `decr_rate` refuses where `TD_FR_S` caps, as this note has it; S has capped since M0. A
  sum of exactly 1 is accepted, and claims every policy.
- `tariff_factor_init` is the card's drift this note names, less what the file already
  holds: all of it as shipped, the file being the card of issue.
- `acc_share` is 0.12 in the splice: 0.1 is the shipped `shock_lapse_g0`, so a formula that
  took the one for the other would pass. The splice's benefit schedule steps yearly, the
  shipped one being flat, which hides a clock error.
- 24 of S's monthly cells raise at `proj_len()`, where this note says 20.
- From uklib Term's form: a refusal is looked for on the error's own line, modelx's error
  text holding the formula's source; the domain cases share one model.

**Measured for K6 and K2.** On this machine, with another run beside it: the module's core
271 s (495 passed), its full-grid cases 328 s (318 passed), against V6's five minutes by
default. Its core peaks at 2,433 MiB. At the review it took 3,109 MiB, some 830 of them the
rows of the test of the interface's edges, each now released once read. Three models held
for the whole module, the committed one, S and the splice's S, each swept, are about 2 GiB
of what is left, and a larger product should not hold its own whole. frlib's suite: 1,639
passed, 332 skipped and 1 deselected, in two parts of 271 s and 200 s. Cold, at the longest
covers, 684 and 804 months, `net_cf` runs 10 to 13 cells beyond one a month and every other
chain 6 to 10.

**The gate,** at `e1295e6`, this branch before `main` was merged: T1 to T6 and the
conventions, with the full grid; frlib's suite and the toolchain's compile test;
`doccheck.py`, 553 pages and no warning; and both `--check` tools, all green on this
machine.

In CI, Tests run 76 on `9672cef`, this branch with `main` merged, dispatched 2026-12-21: all
164 jobs passed at the first attempt, 1 h 59 min from dispatch to the last. The jobs' own
time sums to 33 h, and the longest wait for a runner was 1 h 36 min (K6).
- `sec_fr`'s three legs, on the module's 813 tests: the full grid on Ubuntu, all passed in
  8 min 8 s; the core on Windows, 494 passed and 319 skipped in 6 min 44 s; and the core on
  macOS, the same in 4 min 21 s. The core skips one more test there than here, the docstring
  parse test, which needs docutils, installed on the full-grid leg alone. The Windows runner
  takes half as long again as this machine, where the core keeps within V6's five minutes.
- `cython_fr`'s `toolchain` legs: 1 passed, 1,975 deselected, in 15.3 s on Ubuntu and 45.0 s
  on Windows.
- The `test` job's Ubuntu leg on Python 3.14 went from 7,913 passed and 166 skipped in
  58 min 22 s, in run 75 on `85a929a`, the `main` that was merged, to 8,258 passed and 176
  skipped in 57 min 5 s. Its twelve legs took 44 to 66 min, of the 90 the job allows.
- The `test` job's two checks agree: uslib's harness and its three copies, and the four
  copies of the build tool.

**Carried into M2 and after.**
- *M2, this note's C list:* the arrays, decodes, codes, loops and keys; `param: "idx"`; the
  compile and its spec; amounts past the largest float, refused then as uklib Term did; and
  the runner's release of what it collects, held by the compiled release test.
- *Every product:* one refusal of `Data` fails every T2 case at once, which costs diagnosis
  and no coverage; the splice's tables, References and variants each need a branch that is
  lost with them; and a rule on an amount allows for the rounding of every amount summed
  into it, not of the columns alone.

#### Record — M2, built 2026-12-23, done 2026-12-29

Built in two commits, as uklib's M2 was: the C step (`0ad52ed`) and its docs with C6
(`a04ce5d`), the review's rework folded into both. One agent built it, injecting 56 faults,
all caught but one, a cell left out of the sample, which only a build showed. A second
reviewed it, with a comparator of its own and 78 faults more. No number had moved: of
8,802,826 values on nine cases, 772 rows, none parted from M1's model by type or bits, nor
of 8,020,462 between modelx and the compiled model. What it found:
- *A table refused that `TD_FR_S` takes.* `Data` asked for `policy_id` and `issue_date`,
  which their labels alone read. JPLIB-SEC-PLAN.md §4 leaves such a column as S has it, so
  the table projects without it and the label alone raises.
- *Decodes held in sorted order alone.* The tests' second card and second schedule stood
  after the shipped one, in the file and in the alphabet, so a decode that sorted its keys
  passed, and would give a policy another card's rates.
- *The tables' last accepted values,* tried by nothing: a rate of 1 or a factor of 0 could
  be refused, or five instalments a year let through, which bills 120 % of the cotisation.
- *The runner's two refusals,* of a failed build and of a package that is not compiled: with
  either gone it prints an older model's numbers, or modelx's, and says nothing.
- *What the compiled model refuses.* The page said all that modelx refuses. A fraction is
  cut to a whole number as it is passed, and a Reference takes its C type (below).

Its minors were eight: a computed cell free to build a text; one return type a cell, held
for the cells without a parameter alone; the cell missing from the sample; four vectors
reading the payment modes ahead of their check; a stack measured more finely than Windows
can; the page's table of sizes; two stale comments; and 17 s of the costliest test spent
reading a pandas Series.

Twenty of its 78 faults had passed the default set. The rework's tests catch them there, and
39 of 40 new ones, the other on the full grid. The reviewer verified it: 8,573,121 values
unmoved, and 42 faults more, of which fourteen passed. The refusals of a table were tried
far from their edge, a rate at 1.56 and not at the next float past 1; a vector could read a
key column ahead of its table's check; and a failed build was tried with the exit code 1
alone. Its patch, folded in, closes all three.

**What exists now.**
- *`TD_FR_SEC` at stage `"EC"`,* compiled under modelx-cython and checked against modelx.
  - `Projection` holds 111 cells, keyed by `idx`: stage E's 106 and `point_id`,
    `is_constante`, `has_level_premium`, `premium_rate_code` and `benefit_schedule_code`. 98
    compile to a `bint`, a `long long` or a `double`, and 13 only report.
  - The timings are `BEF_NB` 0 to `AFT_DECR` 3; the kinds `DEATH` 0, `PTIA` 1 and `LAPSE` 2,
    and the total `ALL` 3, added left to right, the lapse kind being 0.0 in every month.
  - `Data` holds 46: the seven readers, and 39 int64 or float64 vectors, arrays, extents and
    counts. A compiled `Projection` ItemSpace is 556,752 bytes.
- *Beside the model:* `sample_sec.py`, whose second instance traces the switches that ship
  off; `spec_sec.py`, `t` 805, the 2-D caches 805 × 4 and `y` 57, each held to its
  derivation from the contract; `run_sec.py --cython` and `--build`; and *The compiled
  model* in `model-sec.md`.
- *Tests.* The module's 107 functions run 608 cases by default and 932 on the full grid, and
  12 compiled, with which the conventions' three make the `temporaire_deces` shard's 15.
- *Three tests join the conventions,* over every model at stage `"EC"` and without a
  compiler: each computed cell returns one Python type over C4's sweep of the committed
  points; none builds a text but to raise; and the sample, run on the export, gives every
  cell a value.
- *Shared files:* the registry and the spec; `cython_fr`'s shard; the 3.11 step, with the
  module's three tests of a sum's bits and the test of their guard; and `_compile_test`,
  gone.

**Departures and precisions.**
- *An array of ages starts at the table's first age, a card's own,* not at 0 as the C list
  above has it: a file's key sizes no array (JPLIB-SEC-PLAN.md §4). NaN still pads a shorter
  card or schedule and year 0. Later products' lists that pad ages from 0 are read so.
- *The sizes are 805, 57 and `[805][4]`,* not 806, 58 and `[806][4]`: the last month's
  residuals read month 804, and no cell asks for policy year 57.
- *`prem_pp_prev_init` keeps its NaN,* with no flag: `Data` holds it present exactly where a
  formula reads it.
- *`net_cf` refuses a flow that is not a finite number,* naming the point, the month and the
  flows, where S reports an infinity and no check reads it. Every later product does the
  same from its C step on (§4).
- *Zero divisors and powers.* The year before's cotisation and the tariff's annuity can each
  be 0 on inputs `Data` accepts, and raise Python's words in both engines. Three powers past
  the largest float, the drift, the discount and the inflation, take uslib's M22 form.
- *Where the engines part,* on the page and held by a compiled test: an argument outside a
  cache raises compiled alone; a fraction is cut to a whole number, `net_cf(1.5)` to
  `net_cf(1)` and `Projection[1.5]` to the second point; and a Reference takes its C type,
  an int bound of 57.5 becoming 57, a `float32` rate read in double, a claim up to 6 parts
  in 10,000 apart, and a `pathlib.Path` refused. No finished library's page says the second.
- *Five labels are declared `object`,* since a key column of numbers would raise compiled.
- *Python 3.11.* Three of the module's tests hold a sum's bits, or what is made of one, and
  skip them there. Two are M1's, found by running the whole module under a left-folded
  `sum`. jplib's test of the shared step now admits frlib's node ids, as uklib's came to
  admit jplib's (ruling 10): the one change to another library's files.
- *Two of M1's tests gave way,* one to the conventions' own check of what a computed cell
  may build, the other to its form without the total's exception.

**Speed and stack** (C6; `model-sec.md` has the runs). Compiled, 0.220 ms a point on
`net_cf` and 0.543 on `result_cf`, 11.6 and 5.5 times the export and 295 and 125 times
modelx, on this machine's Core i7-12700KF. The deepest cold call, 697 cells at 684 months,
runs on 256 KiB of stack under MSVC and not on 192, Windows reserving by 64.

**Measured for K6 and K2.** On this machine, with another run beside it: the module's core
282 s (608 passed), against V6's five minutes, peaking at 2,444 MiB; its full grid 495 s and
2,514 MiB; and the shard 216 s at the core's size. The three tests in the conventions add 12
s for TD. Tried on the other libraries' 28 finished models, the test of types takes 15 s a
model and 38 s at most and the sample's 4 s and 8 s, so nine products at stage `"EC"` would
add about three minutes to every leg of the `test` job.

**The gate,** at `a04ce5d`, on this machine: T1 to T6 with the full grid; the conventions
and the harness's tests, 383 passed; TD's shard, C1 to C5, 15 passed; the rest of frlib's
suite with the toolchain's compile, 776; the other libraries' compiled conventions, which
read the workflow, 262; the fingerprint reproduced, unedited; and `doccheck.py`, 589 pages
and no warning; all green.

In CI, Tests run 88 on `542b9aa`, this branch with `main` merged again (§3), 2026-12-29: 252
of its 273 jobs passed and none failed. The other 21, all on macOS, were cancelled after 5.4
to 6 hours in the queue, no runner ever given them. TD's core is one of the 21, and this
gate does not ask for it: C1 to C5 are green on Linux, under gcc, and on Windows.
- `cython_fr`'s TD legs: 15 passed, in 5 min 46 s on Ubuntu and 4 min 38 s on Windows. The
  deepest cold call runs on 512 KiB of stack under gcc and not on 384, twice this machine's,
  and on the Windows runner on 384 and not on 256; the test allows it 1 MiB.
- `cython_fr`'s `toolchain` legs: 1 passed, 2,974 deselected, in 16.4 s on Ubuntu and 37.7 s
  on Windows.
- `sec_fr`'s TD legs, on the module's 944 tests: the full grid on Ubuntu, 932 passed and 12
  skipped in 8 min 0 s; the core on Windows, 607 passed and 337 skipped in 4 min 15 s.
- The ten legs of the `test` job that ran each had 9,896 passed and 248 skipped, in 82 to
  104 min.

**Carried into the later products.**
- *The sample calls every cell,* `Data`'s readers among them, or the sample's test names it.
- *A cell no monthly cell asks for* has no value in C4's sweep, which then compares nothing
  of it, and the test of types fails: the spec's `c4_also` calls it. Six of the eight later
  products hold such cells in S: ADE, Obsèques, Dep, Euro, UC and PER.
- *The forms of the tests:* the second key first in every table a test extends; each rule
  tried at the last value it accepts and at the next one past it; the runner's refusals,
  with the exit codes 1, 2 and −9; a `Data` cell asked first on a table with a text in every
  column of numbers, its keys among them; and the whole module run once under a left-folded
  `sum`.
- *The proof that nothing moved,* two trees compared by type and bits over the committed
  points and the splice grid, would serve every C step as a tool under `tools/`.

### 6.2 Assurance emprunteur — `ADE_FR_SEC` (E: M, C: M)

*Today:* the policy clock, `duration(t) = t // 12`, `proj_len() = loan_term_months()`:
every shipped frame is `0 .. T − 1`, 84 to 300 months, and all twelve points pass all five
checks. Three more clocks keep an index of their own: the loan's time point `k`
(`crd(k)`), the claim duration `z` (1 to `itt_max_months()`, 36 at 1,095 days), and the
attained age that ends each guarantee. In force means in claim: `status = itt` seeds
`pols_if_init()` in cohort `claim_duration_months + 1`, `status = ipt` in IPT, and on such
a row every clock restarts at `t = 0`: the loan at `capital_initial`, the age, the lapse
year, inflation. Points 9 (ITT, cohort 19) and 10 (IPT) are such rows; the other ten are
new business.

Restated through those rows (a healthy row on the loan as at month `d`, one `itt` row per
live cohort and one `ipt` row: 38 rows from `d = 36`), month 0 is exact, but the lapse year
restarts: `net_cf`'s value at 2.5 % is 8.2, 9.7 and 13.8 % off from `d` = 12, 60 and 120 on
point 1. Under a flat lapse table and inflation at 0 the same rows reproduce S at every
anniversary tried to 1.2e-12: an anniversary loses the lapse year alone. Mid-year the age
step, the cover end and the CRD premium's anniversaries also fall late, 14.1 to 34.5 % off.
S's one-row form, the whole count healthy, drops the claims in payment: from `d = 60`, at
inflation 0, it values point 1's `net_cf` at 432.42 against −683.35.

*E — the opening state* (D6), beyond `policy_count` and `duration_mth`, which replace
`pols_if_init`, `status` and `claim_duration_months`:
- `pols_healthy_init`, the healthy share, S's `pols_healthy_close(d − 1)` over
  `pols_if(d)`, count-free, as IP's `pols_active_init`.
- **The ITT cohorts**, S's `itt_cohorts_raw(d)`, element `z − 1` over `pols_if(d)`,
  measured at the valuation instant. The point decides the length, at most
  `itt_max_months()` and at most `duration_mth`; every point but the IPT row reaches 36
  live cohorts. A sparse companion, `inforce_cohorts_sec.csv`, keyed `(point_id, z)`,
  share `pols_itt_dur_init`, IP's shape (D8, R7). *Rejected:* 36 columns, which would
  write the cap into the table's schema. `Data` refuses a `z` below 1 or past
  `min(itt_max_months(), duration_mth)`, a share outside 0 to 1, a cohort on a point not
  yet in force, and shares that with the healthy and IPT shares miss 1 by more than a
  stated tolerance.
- `pols_ipt_init`, S's `pols_ipt_raw(d)` over `pols_if(d)`: one share, since IPT has no
  recovery and its mortality reads the attained age. `Data` refuses a share on the `crd`
  IPT basis, where IPT is no state, and below `duration_mth` 2, the first S reaches.
- No other history (H3): both premium bases rebuild from static data fixed at issue, and
  the loan is the closed form `crd(duration_mth(t) + 1)`. A substitute contract adhering
  mid-loan (*loi Lemoine*) is new business on the loan as at adhesion. A partial
  prepayment would need the balance and a rebased premium; S holds the schedule fixed, and
  so does SEC.
- A point valued on its ITT or IPT cover-end anniversary holds the claims before the
  transfer, month 0's first event, which `pols_healthy`'s base at `t_entry()` adds where
  S's base drops it (H10). `pols_exit_cum` restarts at `t_entry()`, IP's form.

*E — rebase* (R1a), about 28 sites in 24 cells: frame and expiry tests on `proj_len()` in
eleven cells, to `is_active(t)` or `duration_mth(t)` against `loan_term_months() − 1`; four
bases at `t == 0`, seeded from `status`, and `t <= 0` in `pols_exit_cum`; the loan's time
point passed as `t` (`crd(t + 1)` in `benefit_deces_pp`, `result_cf`'s `crd` column and
`check_crd_resid`); `pols_if(t + 1)` in `AFT_DECR` and the roll-forward, which would count
next month's new business, to `BEF_NB` at `t + 1`; inflation's policy year; and
`pols_if_init()` as `check_states_resid`'s base count and three checks' tolerance scale. No
acquisition or commission; nothing looks back across `t`. Before issue S raises in
`lapse_rate_base` and is silently wrong elsewhere (`crd` the capital, `prem_pp` 140 at
`t = −1`): `is_active(t)` guards each. Three chains run more than one cell a month, and each
becomes one (D5), its month formed inline from its own value at `t − 1`: IPT's four,
`pols_ipt_raw → pols_ipt_close → pols_ipt_stay → pols_ipt`; the healthy count's three; and
the cohort list's two, merged into `itt_cohorts_raw`.

*E — inputs, counts and caps.* Expense inflation, `1.018^(y − 1)` on the policy year, moves
onto `t // 12`, which S's in-claim rows already equal; derived rows splice at 0. `disc_rate`
discounts on `t` already. `market_prem_ratio`, `selection_load` and `claim_admission` are
flat References. On the policy clock: the lapse table by policy year; mortality, PTIA,
inception, the CRD tariff and the three cover ends by attained age; the ITT exits on `z`.
Counts: S's `BEF_DECR` and `AFT_DECR` gain `BEF_NB`; `pols_if`, healthy plus ITT plus IPT,
is the row weight (D5, no exception), and premiums fall on the healthy count alone. Caps
(H6): IPT mortality is capped bound first, so a NaN `ipt_mort_factor` reads as certain
death; PTIA (`ptia_ratio ×`) and inception (`× franchise_factor × (1 + selection_load)`) are
uncapped, and `ptia_ratio` 300 makes point 1's counts complex from month 1, all five checks
passing. SEC caps the three `min(q, 1.0)`; healthy mortality and the three ITT exits carry
no factor, and `Data` refuses a table rate outside 0 to 1. No cap binds as shipped: the
largest annual rates are mortality 0.0414, PTIA 0.00414, inception 0.0425 and IPT mortality
0.124. The lapse bound, `min(lapse_rate_max, ·)`, keeps S's order; `prem_gap`'s
`max(0.0, ·)` reads a NaN `market_prem_ratio` as no gap, so `proj_len()` refuses it off its
domain, above 0.

*Splice months:* 1 and 2 (the first cohort; IPT first reachable); 11 to 13 (lapse 4 % to
12 %, the age step, the CRD premium re-read, claim year 2); 24, 25; 35 to 37 (the vector
fills); 59 to 61; 66 (mid-year); 215 to 217 (PTIA and ITT/IPT end at 70, the transfer month
0's event at 216), 83 to 85 on point 8; the last two months; point 9 at 5 to 7 and 16 to
18. The in-claim twins: S points 9 and 10 have no policy clock and a loan that starts with
the claim, so each takes the generator's clock, `duration_mth = 12n`, `n` the least whole
year holding the claim (2 for cohort 19), issue age `52 − n`, and the loan restated so that
its balance at `12n` is S's capital with 240 months left (§4). Point 9's recovered lives
lapse at the twin's policy year, not S's restarted one, so it is compared under a flat
lapse table. Variants: the substitution uplift on and bound; `selection_load` and
`claim_admission` off neutral; the CRD basis valued mid-year; the `crd` IPT basis with
cohorts in force; each cap binding, on a factor.

*C:*
- To arrays: `mort_table` and `itt_inception_table`, by sex at pivot ages, interpolated
  linearly and held flat outside, become `[sex, age]` built in `Data` element by element
  as S interpolates, ages 0 to 98; `crd_rate_table` `[age]` likewise;
  `itt_termination_table`'s three rates by claim year and `lapse_table` by policy year,
  each clamped at its last row by an int cell.
- Decoded: `sex`; `premium_basis` and `ipt_benefit_basis` to flags; `indemnity_basis` with
  `income_loss_ratio` to `indemnity_ratio`; `itt_max_days` to `itt_max_months`, S's
  `round` moved to `Data` (R16); `status` a label.
- Codes: timings `BEF_NB` 0, `BEF_DECR` 1, `AFT_DECR` 2; kinds `DEATH` 0, `PTIA` 1, `ITT` 2,
  `IPT` 3, `LAPSE` 4, `MATURITY` 5 and `ALL` 6, S's `claims(t)`, a Neumaier loop (H7).
- **The cohort restructure, C's crux.** `itt_cohorts(t)` and `itt_cohorts_raw(t)` return
  lists, `itt_rate_vectors()` a tuple of four. They become `pols_itt_dur_raw(t, z)`, at
  `z = 1` from `pols_itt_inception(t − 1)`, else `pols_itt_dur(t − 1, z − 1)` times
  `itt_surv_step(z − 1)`, based at `t_entry()` on the companion's `[idx, z]` array, and
  `pols_itt_dur(t, z)`, gated by `cover_itt(t)`. The seven cohort sums become Neumaier
  loops in `z` order. Prototyped: bit for bit with S on all 12 points, 193,452 cached
  values and 99,360 cohort elements; in modelx 19.8 s against S's 4.2 s, with 389,880
  cache entries against 199,020. So it belongs to C, as IP's did; compiled, its cache is 37
  wide where IP's was 626.
- Caches: `t` to 12 × 35 + 120 + 2 = 542; `k` to 422; `z` 0..36; policy years 35, ages 99,
  seven kinds, three timings.
- Bounds S does not enforce, refused by `proj_len()` through lower-case References:
  `issue_age_min` 18 and `issue_age_max` 64 ("before the 65th birthday"), `loan_term_min` 12
  and `loan_term_max` 420, `itt_max_days_max` 1,095, which sizes `z`; and a loan outliving
  its death cover, which S projects with no cover at all (issued at 64 over 420 months, 168
  months from age 85 carry EUR 957.20 of expected premium per policy and no claim, every
  check passing). In `Data`: a capital above 0, `income_loss_ratio` 0 to 1, a finite loan
  rate of 0 or more.
- Never reached by a report: `disc_factor`, `duration_mth`, `itt_annuity_months`,
  `itt_benefit_per_inception`, `itt_surv`, `loan_interest_total`, `policy_id`,
  `pols_if_at` and the four `pv_*`.
- Cold depth: S's cold `net_cf(T − 1)` runs the IPT chain, four cells a month: 942 on
  points 1, 9 and 10, 1,204 on point 6 (300 months), and 1,684 at the contract's longest,
  420 months. D5's one cell a month bounds it by the cover from issue plus an overhead.

#### Record — M3, built 2026-12-29, done 2026-12-30

Built in four commits, as V1 and §7 ask: `ADE_FR_S` copied with only `_name` changed
(`1c24047`); the enhancement (`1e57a1a`), the review's rework folded into it; a source read
again (`ba850f8`, below); and the Phase 1 fingerprint, frozen alone (`c4618da`). One agent
built it, injecting 113 faults, all caught. A second reviewed it: 672 splices of its own on
96 random contracts agree with `ADE_FR_S` within 1.2e-12, a model it wrote from the notes
agrees on 399 contracts, and so do 32 contracts issued later and two claims followed by
hand. It found no wrong number. Of its 52 faults four passed every test, and of 465 changes
of one node in the new formulas, one. Five findings were of substance, none of which
changed a formula:
- *An assumption in the opening state.* `claim_admission` scales what each claim held is
  paid, those in payment at the valuation date among them, whose admission is a fact there:
  at 0.90, point 14's lose EUR 94.31. The page told an extract to divide its shares by the
  ratio, which writes today's assumption into the state (D6, K14) and which a contract
  wholly in claim cannot do. The ratio now stays at 1.00 on an extract, and the refusals to
  come are a `selection_load` of the ratio less 1, so that a life refused stays in health
  and pays.
- *A guarantee cited to the wrong contracts.* On the CRD basis the premium of the year
  under way is struck again on the scale the model reads. The page called that scale a term
  of the contract by [S1] and [S11], which both charge a level premium, and the research
  recorded no guarantee for a contract that charges on the balance. So the rework called it
  an assumption alone. Its sources were then read again, and one of those contracts does
  guarantee its premium, net of tax, for the whole term, in [S1]'s own words ([S2 §11.2]):
  the scale is a term of that contract, and S's assumption that no premium is revised
  **[std]** for the others. The page says so, the product's notes and the research cite it,
  and H3 stands. The page says too what another scale costs, read in place of the
  contract's: a tenth dearer, EUR 61.38 over point 15's six months to its anniversary.
- *A rate in per cent.* The page had 0.84 for 0.84 % refused. A rate is held to 1 at most,
  so it passes, as S passes it, and bills a hundredfold. The page says so.
- *What an extract holds* and the page did not place: a claim paid to its cap that awaits
  its assessment, one refused, a relapse, and two claims at one duration.
- *Parameters that coincide.* Every point had a loan of whole years, a cap of 12 or 36
  months, its PTIA cover ending last where the two part, and a *quotité* and an indemnity
  of 1 where the IPT pays the capital; and no market premium was above the contract's. So
  the PTIA gate read off the wrong cover, the loan's end found by whole years and the
  premium gap without its floor each passed the full grid. A fifth variant parts them all,
  and the floor has a test.

Its minors: the runner printed eight points before it met a claims file it refused; and the
page's numbers were held by nothing, two of which could be mistyped. Each is closed.

The rework was shown by 51 faults more, all caught, and the reviewer verified it: every
finding settled, 0 of 598,733 values moved, and the default core meeting all 262 branches
and sides the full grid does. Of 35 new faults 13 were caught, and 22 passed: fifteen in
the page's words and numbers, five in the runner's guard, the fifth variant set back to the
point it varies, and the gap's floor lost on new business alone. Its second patch is folded
in and catches fifteen of them. Left to a reader's eye are two rows of the page's table
beside the wrong change and four of its numbers, and one fault of the runner's shows only
once the model is compiled.

**What exists now.**
- *`ADE_FR_SEC` at stage `"E"`.* `Projection` holds 130 cells, S's 121 less `status` and
  `claim_duration_months` and eleven new: 81 are S's text and 38 rewritten.
  - The clocks and the count: `policy_count`, `duration_mth_init`, `t_entry`, `is_active`
    and `pols_new_biz`; `duration_mth` and `duration` move to the policy clock, and with
    them the policy year and the ages. The loan is read at the instalments paid since
    adhesion.
  - The opening state's accessors, `pols_healthy_init`, `pols_itt_dur_init(z)`,
    `pols_ipt_init` and `pols_states_init`; `loan_annuity`; and `result_pols`.
  - The healthy count, the claims and the IPT population run one cell a month each. The ten
    contracts issued at the valuation date are S's bit for bit.
  - The References `issue_age_min` 18, `issue_age_max` 64, `loan_term_min` 12,
    `loan_term_max` 420 and `itt_max_days_max` 1,095.

  `Data` holds 11 cells for S's 8.
- *The opening state* (D6), as the list above has it: three shares of the count, in health,
  in IPT and in ITT by claim duration, measured before month 0's own events, so that on the
  anniversary the ITT/IPT cover ends the claims are still held, and move first (H10).
- *The refusals.* `Data` checks the model point table by twelve rules, the claims by eight
  and the six assumption tables, naming every point or line at fault; `proj_len()` the age,
  the loan's term, the cap, a loan that outlives its death cover, a point past its loan,
  and the domain of thirteen References.
- *Inputs,* generated from ADE's `SecSpec`: `model_point_table_sec.csv`, 22 rows, S's
  twelve as twins, nine in force (point 1 at months 18 and 60; 2 at 30; 5 at 42; 9 at 16;
  10 at 12; 8 at 84 and 90; 12 at 45) and point 12 issued at 13 months; and
  `inforce_cohorts_sec.csv`, 209 claim durations of eight points. Searched, ignoring case,
  accents and punctuation, for the names `sources.md` cites: none.
- *`tests/test_assurance_emprunteur_fr_sec.py`,* in TD's and Euro's forms: T2 on 36 of 300
  splice cases by default and T3 on 6 of 28; T4 to T6; the rules, depth, cap, NaN and
  runner tests; a K14 test for the state; every state S reaches accepted as an extract
  carries it, each share to six decimals; the product written out month by month, which the
  model agrees with as each assumption, and all of them, changes at the valuation date; the
  loan against exact arithmetic; and the numbers of the page's two tables, with five
  amounts beside them. 79 functions, 1,018 cases, 717 by default.
- *The rest*: `run_sec.py`, `model-sec.md`, the registry entry, the generated pages,
  frlib's `index.md`, and `assurance_emprunteur` in the `sec_fr` job.

**Departures and precisions.**
- *A loan near a rate of 0 is summed* below 0.0001 a month, instalment by instalment, where
  §9 item 11 had a limit at `1 + i == 1`: the closed form loses its digits well above that,
  and S's instalment at 1.4e-15 a year is 47 % too low, which its own `check_crd` reports.
  On both sides of the threshold the error is 1.2e-12 at most, and every shipped loan is
  S's bit for bit. `ADE_FR_S` is left as it is (§9 item 7).
- *The shares may miss 1* by half a millionth for each the point can hold, 19 millionths at
  most, so that an extract at six decimals is read. The projection opens on them as they
  stand, and `check_states` holds the population to them. One contract in 52,632 can so be
  left out unseen, and the page says it.
- *`check_crd` runs over the whole loan,* the instalments before the valuation date too:
  over the frame alone a point in force never holds its balances to the capital.
- *The lapse bound and the premium gap's floor are written value first,* where the list
  above keeps S's order, so that a NaN stays one. S has capped its three rates value first
  since M0.
- *The reader of the claims returns a sparse series,* sized by nothing in the file: a dense
  frame, asked by one absurd `itt_max_days`, wanted 2.10 PiB.
- *Point 9 is held to S under a flat lapse table,* as the list has it, and so is 10, whose
  lives lapse only once its cover has ended.
- *Three figures above.* 432.42 and −683.35 are at inflation 0: as shipped, 416.27 and
  −703.22. And the premium past the death cover on the anchor cell's terms, 420 months from
  64, is EUR 957.20 and not 2,279.06.
- *`check_benefit_split`'s tolerance* is met by a bare bound still, which an infinity in
  single precision passes, at some 1e36 policies: M4 closes it.

**Measured for K6 and K2.** On this machine's fast cores, with other runs beside it: the
module's core 252 s and 1,522 MiB, against V6's five minutes; its full grid 681 s and 1,743
MiB, or 382 s in three parts. Cold, on the 240 months of point 1, `net_cf(239)` runs 251
cells deep where S runs 942; at 420 months no chain passes 433, S's 1,684.

**The gate,** at `edd8b39`, M3, M12 (§6.5) and the two corrections of `TD_FR_SEC` that M12
asked for joined on one tree, on this machine: this module's full grid, 1,018 passed, and
717 by default; Euro's, 843 and 631; TD's, 952 and 628; the conventions and the harness's
tests, 468; the rest of frlib's suite, 810; Euro's shard, C1 to C5, 19, TD's, 15, both at
the core's size and at the full grid's, and the toolchain's compile, 1; the other libraries'
compiled conventions, which read the workflow, 480; the three models' tables and
fingerprints, and the generated pages, reproduced; the checks of the copies the libraries
share; and `doccheck.py`, 677 pages and no warning; all green, in 33 minutes, most parts
side by side. Under pandas 3.0.0 the three modules pass by default.

In CI, run 91 (§6.5, *Record — M12*) passed `sec_fr`'s three ADE legs, on the module's 1,018
tests: the full grid on Ubuntu, all passed in 12 min 19 s; and the core on Windows and on
macOS, 716 passed and 302 skipped on each, in 5 min 21 s and 4 min 25 s. The macOS leg was
one of the 33 never given a runner, and passed when it was run again alone. The fingerprint,
frozen on this machine, is reproduced on all three.

**Carried into M4 and after.**
- *M4:* the codes and the cohort restructure of the list above; the seven sums over claims
  written out; the claims as an array by point and `z`, sized by `itt_max_days_max`; the
  rounding of `itt_max_months` in `Data`; `check_crd`'s loop over the instalments before
  the valuation date, `proj_len()` asked first; the powers past the largest float; the
  page's list of rewritten cells, which lets go of a cell once it is on it, `claims` among
  them; the 36 refusals in single precision, compared message for message; and `float()`
  round `check_benefit_split`'s tolerance.
- *Obsèques, Rente and Dep:* a check that reads anything before the frame asks `proj_len()`
  first, and each refused point is tried in every report and every check; shares held to
  six decimals, and the population to the shares as they stand; a check S states from issue
  is not cut to the frame; and variants whose terms, covers, caps and bases do not
  coincide.
- *Dep:* what an opening claim is, said on the page case by case (inside its franchise,
  awaiting a decision, refused, a relapse, two at one duration); a companion whose reader
  sizes nothing by a column of the file, its cohorts running to 839.

#### Record — M4, built 2026-12-31

Built in two commits, as M2 and M12 were: the C step (`ce92ad6`) and its docs with C6
(`2103077`), the review's rework folded into both. A third (`12261dd`) meets the bounds of
`TD_FR_SEC` and `Euro_FR_SEC` in double, below. One agent built it, injecting 141 faults:
137 were caught, and of the other four none changes what a test should see but a chain of
two cells a month, which fits the 1 MiB stack and which the depth test in modelx catches. A
second reviewed it, with a comparator and contracts of its own. No number had moved: on 840
contracts, 11.4 million values and 7.2 million elements of the claims' lists were M3's by
their bits, and of 15.2 million the compiled model parted from modelx in none, nor of 1.4
million under gcc on Linux. Of its 67 faults one changed nothing, and seventeen no test of
behaviour caught, eight of them seen by the marks the page's rows carry of their formulas
and nine by nothing. What it found:
- *The claims' cache, a month short.* The caches by month hold 0 to 541, and the claims'
  held 0 to 540, all a projection reads. So at month 541, inside its own cache, a cell that
  stands on the claims assessed raised `IndexError` compiled where modelx answers 0,
  `net_cf` among the eleven on an IPT paid as a capital. No report asks for that month. The
  claims' outer size is 543 now, a month more than the others', 1.8 KB a point, and a
  compile test asks every monthly cell at its cache's last month, which C4's sweep, a month
  past each point's frame, never does.
- *Refusals nothing tried.* The mortality rate alone was asked past the arrays' last age,
  and not the inception rate or the CRD premium's scale; the opening share was never asked
  of a frame that is refused; and a claim past the claims' array, dropped by one condition,
  would without it have raised for every point of the table. Each has a test.
- *Words in a rate no formula reads,* which `ADE_FR_S` accepts and the vectors read as NaN,
  were tried as a blank alone.
- *The page.* The calls on which it says the engines part, and the numbers beside them, were
  held by nothing: `crd(420)` passed for `crd(421)`.

Its minors: two single changes at the valuation date that the full grid had lost, put back;
a sum tried on a NaN and on terms of both signs; the oldest claim a month can hold, whose
loss costs time and no number; and three sentences. It then verified the rework: every
finding settled, and six small things more, folded in too, of which two were in the finished
models, the tolerance of two of `TD_FR_SEC`'s checks and a sentence of Euro's page.

**A bound in single precision.** M3 met `proj_len()`'s finite bounds by `float()` of the
Reference: beside a number in numpy's single precision a comparison casts the largest double
to an infinity, which an infinite number is not past. M4 found the same in every bound
written so, not of References alone. `TD_FR_SEC` let an infinite premium-shock multiplier
through where the same in double is refused; its three compensated sums and Euro's three
could add a NaN to an infinite total; and four of Euro's five scaled checks called right a
contract whose fund, account, PPB or credited PB had passed 3.4e38. Each is met by `float()`
now, in a commit of its own. No value of any committed point moved, by type and bits.

**The check of the C under gcc, itself.** The script that compiles an export's C in this
PC's Ubuntu passed gcc `-w`, which silences the error it is there to find, incompatible
pointers from one temporary read at two widths: it cleared a spec that gcc refuses. M4's
builder saw it. Without the option it takes the three models under Python 3.10 and 3.11 with
no error and no warning, and refuses that spec. CI's gcc had compiled TD's and Euro's all
along.

**What exists now.**
- *`ADE_FR_SEC` at stage `"EC"`,* compiled under modelx-cython and checked against modelx.
  - `Projection` holds 135 cells, keyed by `idx`: stage E's 130 less the three that return
    lists, and eight more, `point_id`, `sex_code`, `is_prem_on_crd`, `is_ipt_capital`,
    `itt_dur_init_max`, `itt_dur_live(t)`, `pols_itt_dur_raw(t, z)` and `pols_itt_raw(t)`.
    126 compile to a `bint`, a `long long` or a `double`, and 9 only report.
  - The timings are `BEF_NB` 0, `BEF_DECR` 1 and `AFT_DECR` 2; the kinds `DEATH` 0, `PTIA`
    1, `ITT` 2, `IPT` 3, `LAPSE` 4 and `MATURITY` 5, and their total `ALL` 6.
  - `Data` holds nine readers and 37 vectors, arrays, extents and counts, mortality,
    inception and the CRD premium's scale among them by whole age from 18 to 98, and the
    claims a contract brings by position and duration. A compiled `Projection` ItemSpace is
    1,022,640 bytes, 482,184 of them the two caches of the claims.
- *Beside the model:* `sample_sec.py`; `spec_sec.py`, `t` 542, the caches by timing and by
  kind `[542][7]`, the claims `[543][37]`, `k` and `n` 421 and `z` 37, each held to its
  derivation from the contract; `run_sec.py --cython` and `--build`; and *The compiled
  model* in `model-sec.md`.
- *Tests.* The module's 128 functions run 776 cases by default and 1,082 on the full grid,
  and 16 compiled, with which the conventions' three make the `assurance_emprunteur` shard's
  19. C4 runs on the splice grid, on the longest loans at the oldest ages, on either side of
  the rate below which a loan is summed, where each bound decides, past the largest float
  and on keys written as floats.
- *Shared files:* the registry and the spec; `cython_fr`'s shard; the 3.11 step, with four
  of the module's tests.

**Departures and precisions.**
- *`k` is sized 421,* where the list above has 422: `crd(duration_mth(t) + 1)` is read on
  the books alone.
- *One sum for three.* The claims in payment, those the cover's end moves and those the last
  month closes on are the same terms in one order, `pols_itt_raw(t)`; so the seven sums are
  five loops.
- *An exit stops at the oldest claim its month can hold,* `itt_dur_live(t)`, and reads its
  rates once a claim year. Neither changes a bit, and the module's default run needs both.
- *An exit over no claim is 0.0,* where it was the int 0.
- *A claim is 0.0 a month past its cover's end beside a count that is not a number,* where
  M3's list held NaN. Only an uplift past the largest float, on a lapse rate of 0, makes
  such a count, `net_cf` refuses every month on the books that has one, and no check changes
  its verdict.
- *An age or an ITT cap past `Data`'s arrays is refused by name,* the point's own. The
  arrays are sized by three References of `Data`, which a test holds to the contract's
  bounds.
- *Where the engines part:* `check_pols_roll_fwd_resid(541)`, read past a cache from an
  argument inside it; an argument outside a cache; and what TD's page says.
- *Python 3.11.* Three tests hold the bits of a sum, or of what is made of one, and skip
  them there, after holding the rest; and T1's three residuals that round about zero take a
  floor there, 1e-11, 1e-11 and 1e-9.

**Measured for K6, K2 and C6.** On the fast cores of this machine: the module's default run
263 s and 2,572 MiB, against V6's five minutes, its full grid 336 s in four parts, and the
shard at the full grid's size 397 s. What gave the time back, from 331 s as first
restructured, in modelx, where a claim a cell costs more than an element of a list: the
collector run seldom, `ADE_FR_S`'s points swept once and kept, one model for every cold
call, and two single changes at the valuation date asked further into the contract, their
first months left to the full grid. A cold `net_cf(419)` runs on 192 KiB of stack and not on
128, and needs a recursion limit of 881.

C6 on the fast cores of an i7-12700KF, medians of three runs, in milliseconds a point:

| | compiled | export | modelx |
|---|---|---|---|
| `net_cf`, every month | 0.573 | 14.2 | 220 |
| `result_cf` | 0.999 | 14.5 | 221 |

Every engine sums `net_cf` over the block to one figure.

**The gate,** at `0cfc5a4`, M4 and M13 (§6.8) joined on one tree with `main` merged, on this
machine: this module's full grid, 1,082 passed, and 776 by default; Euro's, 845 and 633;
TD's, 956 and 632; PER's, 1,013 and 582; the conventions and the harness's tests, 514; the
rest of frlib's suite, 826; ADE's shard, C1 to C5, 19, Euro's, 19, TD's, 15, and the
toolchain's compile, 1; the other libraries' compiled conventions, which read the workflow,
480; the four models' tables and fingerprints, and the generated pages, reproduced; the
checks of the copies the libraries share; and `doccheck.py`, 681 pages and no warning; all
green, in 27 minutes, most parts side by side. Under pandas 3.0.0 the four modules pass by
default. gcc took the three compiled models under Python 3.10 and 3.11, with no error and no
warning. CI has still to run C1 to C5 on Linux and on Windows.

**Carried into Obsèques, Rente and Dep.**
- Meet every bound written as the largest double with `float()`, from the start: of a sum's
  error, a tolerance and a multiplier, not of References alone. Give each float Reference in
  single precision in turn, a `RuntimeWarning` an error: that finds the bare ones on
  ordinary points. To see a sum's guard there, put the overflow on its last term.
- Where a check's residual holds one amount with both signs, no contract shows its
  tolerance's bound: write the amounts by hand.
- A 2-D cache that needs an outer size of its own takes a month more, not a month less, and
  every monthly cell is asked at its cache's last month.
- One cached cell by month and duration, the sums reading it behind the gate. Dep's 839
  durations cost 8 to 10 MB a cache: past the *franchise* its ledgers pool, its opening
  claims stay sparse, and C4 asks a choice of durations, not each.
- Age arrays sized by References of `Data`, never by a table, and held to the contract by a
  test.
- A runner's state line stays inside the caches for a contract not yet issued.
- Every number and every call the page names is held by a test, from the model's side.

### 6.3 Contrat obsèques — `Obseques_FR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, new business only: `duration_mth(t) = t`,
`duration(t) = t // 12`, and `proj_len() = 12 × (omega_age − entry_age + 1)`, a limiting
age of 112 at which `mort_rate` is forced to 1, so every frame ends in 11 rows of zeros (756
months at entry 50, 516 at 70). Twelve points on the three premium forms (`single`,
`temporary`, `lifetime`). No formula reads an in-force column, so everything an in-force
point needs is new. Every point's `result_cf`, `result_pols` and five checks pass.

*E — the opening state* (D6), each column the state before month 0's events. Four cells
read month `t − 1` and base at `t == 0` (`pols_if`, `pols_paid_up`, `capital_paid_up`,
`cum_prem_pp`); two closed forms count anniversaries from issue at the point's one flat
`reval_rate` (`capital_pp`, and `prem_ann` on a `reval_prem_linked` point).
- `pols_paid_up_init` and `capital_paid_up_pp_init`: the *réduit* strand in WOL's shape,
  the count beside `policy_count` and the aggregate capital per paid-up policy, so that T4
  scales both counts. History: each conversion fixed `V(m) / u(x(m))` in its month. 0 on a
  *prime unique* and at `duration_mth` 0; a point may be all paid-up.
- `cum_prem_pp_init`: the premiums collected to the end of month −1, the carence's refund
  base in the first twelve months, and after them the left side of the overrun stress and
  of the crossover. Exactly the schedule on a level point, between that and the latest
  premium on a linked one; `Data` holds both, to a cent.
- `capital_pp_init`: the revalorisations already credited out of the participation,
  discretionary at five of the seven insurers surveyed, which S rebuilds from issue at
  today's flat rate and the splice cannot see (K14). An anniversary at the valuation date
  is month 0's, at `reval_rate`. `capital_0` while `duration_mth ≤ 12`, at least
  `capital_0` after.
- `prem_ann_init`: on a linked point the annual premium, uprated "*d'un taux équivalent*"
  [S9], so `Data` holds it to `annual_premium × capital_pp_init / capital_0`, to a cent;
  `annual_premium` elsewhere.
- `crossover_mth_init` for each basis, `ISSUE` and `CURRENT`: the policy month before the
  valuation date in which the premiums collected first passed the capital, at issue or in
  force, else −1, WOL's template.
- No companion and no vector state. `surr_value_pp` reads `capital_0`, the scale and the
  penalty, all static, and by S's design never `capital_pp`.

A prototype in scratch, with the closed-form clock, bases at `t_entry()`, these columns and
the rewrites below, restated each of S's twelve points at up to 51 policy months, with
twins and future rows at −1, −12, −13 and −120: on 666 rows every column of both reports
matched S from the restated month to 3.6e-13, exactly 0 where S is 0; with the overrun dial
at 0.5, 312 rows to 4.5e-13. The twins match S bit for bit but point 11, whose simple
uprating the prototype re-associated (1.6e-16): T1 needs S's form there.

*E — rebase* (R1a), about twenty sites: the clock and `proj_len()`; five event tests on `t`
(`is_premium_mth`'s `t % step`, `in_paying_period`'s `t == 0` and `t < 12 ×
prem_term_y()`, `in_carence` and `surr_penalty`); the four bases at `t == 0`; the exponent
`policy_year(t) − 1` from issue in `capital_pp` and `prem_ann`; acquisition at `t == 0`,
per policy, so that `pols_new_biz(t)` keeps T1; `crossover_mth`, which loops frame months
as policy months and becomes, as WOL's did, one loop over the contractual schedule from the
opening columns; and four checks. `check_surv_annual_resid` reads `pols_if(t + 12)`, past
R2's `t + 1`, and is read back, R2's M12 form. `check_lapse_gate_resid` passes policy
months as `t` to `prem_due_pp`; rebased to the frame, it cannot see a premium paid before
the valuation date and fails on 306 of the 666 rows, exactly the mid-year rows of
annual-premium points still paying; restated on the schedule by policy month, it holds on
all. The three count checks scale by `policy_count() + pols_paid_up_init()`. Before issue S
raises (`select_uplift` and `lapse_rate_base` at policy year 0, `surr_scale_pp` dividing by
zero) or is silently wrong: `is_active(t)` guards each.

*E — inputs, counts and caps.* Expense inflation, `(1 + i)^(policy_year(t) − 1)`, ships at
1.8 % and moves onto `t // 12`; the splice runs it at 0. Mortality improvement,
`(1 − r)^(policy_year(t) − 1)` from issue, ships at 0 and moves onto `t // 12`, as WOL's
did. At 0.8 % it splits the policy years of every point valued off an anniversary, and S's
survivorship identity then fails on 96 of 132 rows, so the identity compounds each run of a
split year at its own rates, the form point 12's year needs under the overrun dial too
(§9 item 4). `reval_rate` and `carence_refund_rate` stay per-point columns on the policy
clock: the declared rate from the valuation date (S consumes a declared rate and reads
nothing of `Euro_FR_S`), and the refund's interest. Counts keep S's `BEF_DECR`,
`BEF_LAPSE` and `AFT_DECR` and add `BEF_NB`, maintenance weighted by `pols_all`.
`mort_rate`'s `min(1.0, q)` is bound first (H6); it binds on no shipped point below the
limiting age (at most 0.9594, point 1 at 111), and a load of 1.31 caps point 1's twelve
months at 111. `lapse_rate`'s `min(1.0, w)` keeps S's order; the accidental cap,
`min(k × C, 20000)`, is bound second, binding at a `capital_0` of 10,000. No rate of a
mortality kind is uncapped.

*Splice months:* 1, 5, 6; 11 to 13 (the carence's end, the first anniversary's steps); 23,
24, 35, 36 (select); 59 to 61 (ultimate lapse, the scale's first anchor); the crossovers,
83 to 85, 95, 96, 155, 156, 167 to 169, 173 to 175, 191, 192 and 203 to 206; 119 to 121
and 299 to 301 (the terms, the 25-year scale's peak); 359 to 361 (cessation at 80); 539 to
541 (the scale's last anchor); 600; 503, 504, 743 and 744 (age 112). Future rows at −1,
−12, −13 and −120. Variants: the overrun dial on, a refund rate above 0, the accidental cap
binding, a linked point with simple uprating, `prem_freq` 2 and 4, a temporary point paying
monthly, `reduction_share` 1, a 24-month carence, and entry at 18 and 84.

*C:*
- Arrays: `mort_table` to `[sex, age]` padded from 0; `select_table` and `lapse_table` to
  `[policy_year]` with last-year int cells; `single_prem_table` to `[age]` with S's clamp;
  `surr_scale_table` to `[scale, k]` months and values, six scales of ten anchors, refusing
  a scale without a month-0 anchor (S divides by zero), a repeat or a blank.
- Decoded: `sex`; `premium_form` to a paying period's end on the policy clock and a
  premium-stop flag (R6); `carence_refund_basis`; `surr_scale`; the two flags to int64,
  refusing a blank (H10); `cell` and `issue_month` as labels.
- Codes: timings `BEF_NB` 0 to `AFT_DECR` 3; `benefit_pp`'s `ILL`, `ACC`, `DEATH` and
  `PAID_UP` and `claims`' `DEATH`, `DEATH_PAID_UP` and `LAPSE`, one `DEATH` in both; the
  crossover's `ISSUE` and `CURRENT`. The claims total is a Neumaier loop (H7).
- Loops: `surr_scale_anchors`' list of tuples, iterated by `surr_scale_pp`, becomes a loop
  over the scale's anchors.
- Caches: `t` to 1,262, `12 × (112 − 18 + 1) + 120 + 2`, entry at 18 the spec's youngest
  (1,274 at an `omega_age_max` of 113); `[t][4]` for `benefit_pp`, `claims` and
  `pols_if_at`; ages to 113. `proj_len()` refuses through lower-case References what S does
  not: an entry age outside 18 to 84, `omega_age` past `omega_age_max`, a point at or past
  the limit, a lifetime cessation age at or below the entry age, a temporary term below a
  year, a single premium in instalments, and a carence outside 0 to 24 months.
- Never reached by a report: `crossover_mth`, the claims total, `AFT_DECR`, `cell`,
  `issue_month`, and `lapse_rate_base` on a *prime unique*.
- Depth: every S chain is one cell a month. On point 1 a cold `net_cf(755)` runs 763 deep;
  at the longest cover, entry 18 and 1,140 months, 1,147. SEC keeps four chains back to
  `t_entry()`: the count's `BEF_NB`, the paid-up count and capital, and the premiums
  collected. Scaled from WOL's 292 KiB for 1,236 months (UKLIB-SEC-PLAN.md, *Record —
  M6*), about 270 KiB, past the 256 KiB a C step allows: all four block by policy year in
  uklib M10's `_py(y)` form, `y` to 95 (H5, K18).

### 6.4 Dépendance — `Dep_FR_SEC` (E: L, C: L)

*Today:* the policy clock from issue, `duration_mth(t) = t`,
`proj_len() = 12 × (terminal_age − age_at_entry())`, a [std] terminal age of 110 (cover is
*viagère*): frames of 360 to 660 months from `t = 0`, both reports and all five checks
passing on all 11 points. Five ledgers: `pols_auto`; the paid-up `pols_red` and its value
`red_rente_value`; and `dep_cohorts(t)`, a tuple of four lists by claim duration `z`
(*partielle*, *totale*, *totale* on a reduced rente, and that ledger's value). In force is
one state a row, the clock restarting at the valuation date [std]: `status` partial or
total seeds cohort `claim_duration_months + 1` at `rente_total_mth`, reduced seeds
`pols_red` at `rente_total_mth × c(years_paid)` (points 9–11), and autonomous is always at
issue. A policy autonomous months after issue cannot be represented.

Restated the only way S allows (an autonomous row at the attained age with the premium,
rente and capital reached and the carence left, a reduced row, and a row per live cohort:
2,974 rows for points 1, 2 and 4 at `d` = 6, 30, 60, 120 and 200), the block reproduces
month 0's counts to 2.1e-13, but the refund base restarts (`refunds_carence` −86 % at
`d = 6`), as do the lapse select period, the years of premiums paid (no reduction for eight
years: `pols_red` −100 % 36 months after `d = 60`), the revision schedule and the
instalment phase; a reduced-rente claim has no status. Point 1's `pols_if` is 6.1 % low 60
months after `d = 30` and 23 % after `d = 120`; `net_cf` 8 to 59 % off.

*E — the opening state* (D6), at the start of month 0, before any month-0 event; an
anniversary at the valuation date is month 0's own event, so each amount is month −1's:
- `pols_auto_init` and `pols_red_init`: shares of `policy_count`, summing to 1 with the
  cohort shares (IP's form: `pols_if` is all five ledgers, D5 with no exception);
- `red_rente_pp_init`, the paid-up lives' mean frozen rente: each reduction froze
  `G(y) × c(n)` at its own date (WOL's `pu_benefit_pp_init`);
- **the claim cohorts**, S's `dep_cohorts(d)`, and each vintage's full rente in payment, S's
  `rente_pay_pp(d − 1, z − 1)`: history, the guarantee at recognition and every
  revalorisation in service since, which S rebuilds from flat rates. A companion,
  `inforce_cohorts_sec.csv`, keyed `(point_id, z)`, IP's shape: `pols_part_dur_init`,
  `pols_tot_dur_init`, `pols_totr_dur_init`, `rente_dur_init` and `totr_value_dur_init`,
  up to 839 rows under the product's bounds;
- **the franchise is a pipeline inside it**: rows `z ≤ franchise_months` are recognised,
  exonerated and unpaid, measured at the valuation instant as uklib Term's waiver pipeline
  is, three rows or none as shipped;
- `rente_total_pp_init` and `premium_mth_pp_init`: the guaranteed rente and the monthly
  premium of month −1 (K14: the revalorisations declared, the tariff revisions made), from
  which `rente_total_pp`, `capital_pp` and `premium_mth_pp` step at each anniversary at
  today's References, `premium_factor(y)` based at the valuation's year;
- `cum_prem_pp_init`, the premiums paid per policy to month −1, the refund base, read only
  while a carence runs (`duration_mth` below the longest, 36 as shipped), and present
  exactly there.

The carence factor, the lapse year, the reduction's qualification and barème, and the
instalment phase follow from `duration_mth`. A prototype, S with 23 formulas replaced in
memory, is S bit for bit at `d = 0`, and from these columns reproduces S from `d` on in 152
splices of points 1–8, every `result_cf` and `result_states` cell, to 6.6e-13, inflation at
0; with recovery at 5 %, in 152 more, to 7.7e-13.

*E — rebase* (R1a), about thirty sites: the clock and frame (`duration`, `duration_mth`,
`proj_len`, `max_dur`, `cohort_len`, `seed_dur`); eight bases at `t == 0` or `t <= 0`, and
`premium_factor`'s at `y <= 1`; events tested against `t` (`premium_due`'s
`t % premium_months()`, `carence_factor`, `years_premiums_paid`'s `(t + 1) // 12`,
`dep_cohorts`' `t % 12 == 0`); policy months passed as `t` (`premium_factor` reads
`revision_rate(12 × (y − 1))`, and `rente_pay_pp` `policy_year(t − z)`, down to −19 on
point 9); the issue bases of `rente_total_pp`, `capital_pp` and `premium_mth_pp`;
acquisition at `t == 0`; `pols_if_at`'s `AFT_DECR` and the roll-forward's `pols_if(t + 1)`;
and the checks' `pols_if_init()` scale. No `t − 12`. Before issue S raises (`mort_rate`
below age 40, `lapse_rate_base` and `revision_rate` at policy year 0) or is silently wrong:
each is guarded by `is_active(t)`.

*E — inputs, counts and caps.* No economic path. Expense inflation, `(1 + i)^duration(t)`
from issue, moves onto `t // 12`, as S's in-force rows have it. The two revalorisations and
the revision schedule stay a flat Reference each and a policy-year table, the history in
the columns above, as PA's RPI did. Mortality and prevalence by attained age, lapse by
policy year. `pols_if`, the five ledgers, is the row weight; new business enters
autonomous; premium on `pols_prem`, acquisition on `pols_new_biz`. Caps: S caps no rate of
a mortality or morbidity kind and needs none on valid inputs (each monthly rate is
`1 − (1 − q)^(k/12)` or `1 − exp(−i/12)`, and the additive exit from autonomy is at most
0.107), but nothing checks those domains, and S's bound-first `max(0.0, i)` on both
incidence rates and `min(1.0, w)` on lapse read a NaN as no incidence and as certain lapse:
a blank `prev_ceil` projects no claim at all, and a blank lapse rate lapses every policy in
month 0, each passing every check. SEC keeps S's forms and order, none binding on accepted
inputs; `Data` refuses blank, text, infinite and out-of-range table values and shares
summing past 1, and `proj_len()` the multiples, `aggravation_rate`, `recovery_rate` and the
two revalorisations off their domains.

*Splice months:* 1 and 3 to 5 (month 0's recognitions first paid at 4); 11 to 13 (the
rente, capital and premium step, the rentes in payment revalue, the age step, the illness
carence ends, lapse year 2); 35 to 37 (the neurological carence ends); 59 to 61 (the
revision starts); 94 to 97 (the first reduction at 95, point 4's at 59); 120; 194
(`pols_red`'s peak); mid-year months on points 4 and 8 (the instalment phase); the last
month. Points 9 and 10 are in-claim twins on the generator's clock (§4), and point 11 a
paid-up twin at 144. The month-0 rule makes the anniversary at their valuation date month
0's event, where S's clock has none, so each twin's amount is S's over `1 + reval_rente`;
with acquisition at 0 the prototype's twins match S to 4.3e-16, point 11's bit for bit, in
every column but the `lapse_rate` and `carence_factor` S reads off its restarted clock.
Variants: recovery on; the premium-shock lapse (a revision above 2 %); a franchise past
three months; a `total_only` point with cohorts in its pipeline; point 10's twin, where the
floor binds.

*C:*
- Arrays: `mort_table` to `[sex, age]` padded from 0; `prevalence_table` to three per-sex
  vectors; `severity_share_table` to two shares per point; `lapse_table` and
  `revision_table` to `[policy_year]` with an int last year; `reduction_table` to
  `[years_paid]`; `cause_mix_table` to the carence's three steps.
- Decoded: `sex`, `cover_type`, `trigger_grid` and `premium_mode`; `status` a label; the two
  flags to int64 (H10). Codes: timings `BEF_NB`, `BEF_DECR` and `AFT_DECR`; kinds `RENTE`,
  `CAPITAL`, `LAPSE` and `ALL`, the total left to right, `LAPSE` being 0.0.
- Sums and objects: generators in `carence_factor` and `claims(t, None)`; a `sum` of a list
  in `pols_part`, `pols_tot`, `pols_totr` and `totr_rente_value`; a comprehension in
  `dep_cohorts` and a dict in each `claims(t, "RENTE")`. Per-`t` pandas in `mort_rate`,
  `lapse_rate_base`, `revision_rate` and `carence_factor`.
- `math` in six projection cells (H12): `log` in `mort_force`, `exp` in `prev_rate`, the
  two monthly incidence rates, `aggravation_rate_mth` and `recovery_rate_mth`, admitted by
  cell through `"python_calls"`, RILA's precedent (§9 item 11). The float-parameter
  calibration cells `mort_force_at(x)`, `sojourn_total(x0)` and `sojourn_partial(x0)`,
  which S's tests call and no report reaches, are `"engine"` cells.
- **The restructure.** Kept by `z`, `dep_cohorts`' four lists become four `(t, z)` caches
  of `[962][842]`, about 26 MB a compiled ItemSpace against IP's 5.6 MB, and at the longest
  cover a triangle of about 1.4 million modelx cache entries a point. No transition reads
  `z`: mortality is by attained age, aggravation and recovery are flat, and `z` decides only
  whether a cohort is past its franchise and its rente's vintage, which a value ledger
  carries, as S's reduced-rente ledger does. Re-run so on S's flows (a pipeline of
  `franchise_months` cohorts, then one population and one value a ledger, revalued at each
  anniversary), every point's ledger totals, `claims(t, "RENTE")` and the instalments match
  S in every month to 5.3e-15, 4.5e-15 with recovery on. So the ledgers are pooled past the
  franchise at E (§9 item 11), the companion keeping IP's shape, a claims extract's form,
  folded at `t_entry()`; C has no wide cache; T1 exempts `dep_cohorts`, as IP's tuples.
  Pooling at C instead would change numbers in the step that changes none (D2).
- Caches: `t` 962 (12 × (110 − 40) + 120 + 2); policy and premium years 71; ages 111.
  `proj_len()` refuses, through lower-case References, issue ages outside 40 to 75, a
  `terminal_age` past the table, a franchise past the pipeline, a cover past 840 months and
  a frame past 960.
- Never reached by a report: `duration_mth`, `policy_id`, `pols_if_at`, the three duration
  accessors, `premium_pp`, `rente_partial_pp`, `rente_pay_partial_pp`, `totr_rente_value`
  (under recovery only), and the calibration cells.
- Cold depth: the count chain runs three cells a month, `pols_auto` → `pols_base` →
  `pols_surv`: a cold `net_cf` at the last month runs 1,984 on point 5 (3 × 659 + 7) and
  2,524 at the longest cover (entry at 40). One a month: `dep_cohorts` 847, `cum_prem_pp`
  843, and `pols_red` and `red_rente_value` 1,037. An ascending sweep runs 103, the first
  reduction opening `red_rente_value` cold (R2's conditional first reader). D5's one cell a
  month takes the deepest to about 850, some 215 KiB at Term's 255 bytes a level.

*Least certain*, in order: the pooling, without which C carries four 842-wide caches (K17);
the amount on an aggregated point (one `rente_dur_init` a `z`, shared by *partielle* and
*totale*, exact while a point's policies share one guarantee history); the in-claim twins'
amounts, exact but not bit for bit; and the premium history's bound, one contract's 10 % a
year beyond the revalorisation [S7 §4.4], to which `proj_len()` would hold
`premium_mth_pp_init`.

### 6.5 Assurance vie — fonds en euros — `Euro_FR_SEC` (E: M, C: M)

*Today:* S already opens every frame at the valuation date. `t` counts months from it, the
frame is `0 .. 479` on every point (`proj_len() = 12 × proj_years`), and the policy clock
is whole years, `duration(t) = duration_init() + t // 12`. The annual layer is keyed by
`y = proj_year(t) = t // 12` and lands at `is_anniv(t)`, `t % 12 == 11`, which S calls the
31 December and, "on this model's convention", the policy anniversary: the valuation date,
the financial year's opening and every anniversary are one instant. Its formulas read four
in-force columns, `duration_init`, `av_pp_init`, `ppb_pp_init` and `ppb_vintages_init`.
Points 1–8 and 11 are in force at year 5, point 10 at year 12, and point 9 is new business;
all eleven pass every report and all eight checks, in 6.4 s.

Restated in force through S's own mechanism at ten years from 1 to 30 (110 rows, inflation
at 0), S loses four states at month 0: the guarantee floor, which S reseeds at the account
(point 1 at year 5: 124,357.08, where S's own run has 108,674.44); the levy and PB ledgers,
restarted at 0; and the PPB's vintage profile, re-split equally, which moves the forced
releases. On 36 rows the cash flows part (`ts_net` by up to 28.5 %, `int_credited` 29 %,
`claims_lapse` 23 %, `net_cf` 17 %). With the four carried in, by five formula changes on a
scratch copy, all 110 reproduce S to 1.0e-13, the PPB cells after exhaustion to 2.2e-11
absolute; the twins in that form reproduce S bit for bit, 0 of 120,681 values.

*The crux: three dates S makes one* (H1, V10). The *taux servi* is declared for the
financial year and credited at 31 December, a calendar date every point shares, and the
PPB's eight years are the insurer's financial years; the anniversary is each contract's
own. In S only `age(t)`, for mortality, and `policy_year(t)`, for the lapse table's tax
step, are policy-clock facts; the crediting layer, the scenario path and expense inflation
already run on `y` from the valuation date, D7's clock. So `t = 0` is a 31 December close
on every point, and only `duration(t)` moves, to `duration_mth(t) // 12`. On a scratch
copy, rows valued 1, 6 and 11 months into a policy year (points 1, 7, 9 and 10) keep S's
per-policy path bit for bit, and their monthly rates, age and policy year equal, bit for
bit in all 480 months, those of S's rows valued at `d` before the anniversary and `d + 1`
after it. The close cannot issue off 1 January: `pm_avg_pp(y)` takes the year's opening
balance before issue, so the initial account would earn nothing in its first year, and
neither the 4.5 % limb nor the withdrawal cap has a partial-year form in S or its notes.

*E — the opening state* (D6), at month 0's `BEF_NB` instant, after the 31 December
crediting and levy that closed year −1:
- `av_pp_init` and `ppb_pp_init`, S's columns; on new business, the issue account and the
  PPB attributed at issue (point 9: 5,000 and 200), which `Data`'s no-opening-state check
  exempts. An account in force is above 0: S projects −1,000 with every check true. A PPB
  within a cent below 0 is accepted, since S's aggregate closes on −4.5e-13 after
  exhaustion (point 1, from year 11), though no vintage falls below 0.
- **The vintage ledger**, the state's crux: the open vintages by age, 1 to 8 years after
  their dotation's financial year, the age-8 one due in year 0. Eight is
  art. A. 132-16's, not the point's (H4). S's `ppb_vintages_init` generates equal vintages,
  and the generator expands it on the twins. A companion, `ppb_vintages_sec.csv`, keyed
  `(point_id, age)`, IUL's ladder shape (§9 item 11), the vintages' sum held to
  `ppb_pp_init` to a cent.
- `guar_floor_pp_init`: the versements net of entry charges, less the rachats and the frais
  de gestion to date, history S seeds at the account [std]. Of either sign: point 10's gross
  floor falls 6,000 a year and turns negative inside the frame of its rows restated at year
  5 or later.
- `soc_levy_cum_pp_init` and `pb_cum_pp_init`, the ledgers S restarts at 0 (2,566.93 and
  18,249.57 on point 1 at year 5); the levy ledger meets the floor in `check_guar_floor`.
  The PB ledger, read only as a year's difference, is carried as WP's cumulants were,
  rather than exempted from T2.
- `wd_start_year` is on the financial-year clock: the generator re-bases it per row, the
  98 sentinel past every frame. Derived and future rows take re-based paths in
  `fin_rate_table_sec.csv` (D8), ids from S's id and the offset.
- No `_prev_anniv_init`, `_ytd_init` or declared-rate column: year 0 opens at the valuation
  date, and no cell reads the rate last declared.

*E — rebase* (R1a), eleven sites: `duration_mth(t)` becomes the clock and `duration(t)`
`duration_mth(t) // 12`, taking `age` and `policy_year` with it; the five monthly bases at
`t == 0` (`av_pp`, `pols_if`, `guar_floor_pp`, `soc_levy_cum_pp`, `pb_cum_pp`) and the two
annual at `y == 0` (`ppb_pp`, `ppb_vintage_pp`) move to `t_entry()` and its year;
`ppb_vintage_first()` gives way to the vector; and `check_decrements_compound`, which
samples financial years where the rates now also step at the anniversary. The eight
`12 × y` reads in `pm_avg_pp`, `withdrawals_pp`, `check_cliquet_resid` and `result_pb` are
valuation months under V10, and stay. Before issue S is silently wrong (the year's base,
the fixed EUR 24 expense, the PPB running from month 0): `is_active(t)` guards each monthly
flow, and its year being on the books each annual statement.

*E — inputs, counts and caps.* `fin_rate_table` is an annual path keyed by `y` from the
valuation date, read at `min(y, 39)`: the twins are exact, and derived and future rows need
re-based paths. Expense inflation, `(1 + i)^y`, is on `y` too, but the maintenance expense
enters the *compte technique*, so a derived row parts from S in every column (point 9 at
year 5 by 7.2e-02 in `net_cf`); the splice and T3 run at inflation 0. Mortality by age and
the lapse table by policy year move to the policy clock. S's `BEF_DECR`, `BEF_LAPSE` and
`AFT_DECR` and the account's `BEF_PREM`, `AFT_PREM`, `AFT_WD` and `AFT_INT` stay, and
`BEF_NB` is added. No maturity: the frame is a truncation. `lapse_dyn_add(t)` reads
`ts_net(proj_year(t))`, the rate the year's 31 December will declare, up to 11 months
ahead: R2's anniversary read, admitted by reader and cell. Caps, both bound first (H6):
`mort_rate`, which never binds as shipped and reads a NaN factor as certain death, and
`lapse_rate`, `min(lapse_cap, base + dyn)`, which keeps S's order. No rate of a mortality
kind is uncapped. The crediting rule's `max(0.0, ·)` and `min` lose a NaN: a blank
`ts_target` projects with every check true, so `Data` refuses it.

*Splice months.* Rows open at a 31 December close, so derived rows are restated at whole
years and every crediting, levy and floor step falls in month 11 of a year: years 1 to 3
(the tax step at year 2; the dotations of years 0 to 2); 4 (point 6's first forced
release); 5 and 6 (the withdrawals start; point 3's PPB runs out); 7 to 9 (exhaustion on
point 7, then 1, 2, 10 and 11, then 4 and 6; point 1's dynamic lapse at 8); 8, 9 and 16 on
point 8, whose dotations fall due every year; 35, 36 and 39 on point 10; and 20 and 30 (the
PPB's dust). Mid-year rows at months 1, 6 and 11 of a policy year against S's rows at `d`
and `d + 1`; future rows at 12 and 24 months (T3). T2 takes an absolute floor on the PPB
cells, for dust of 2.2e-11. Variants: a TMG of 2 %; a withdrawal of 1e6 (the cap binds); a
`lapse_dyn_a` of 60; `mort_be_factor` above 1 on point 10.

*C:*
- Arrays: `mort_table` to `[sex, age]` from its first age (§4), read at `min(age,
  omega_age)`; `lapse_table` to `[policy_year]`, its last key an int cell; `fin_rate_table`
  and its companion to `[scenario, y]`, a scenario index per point; the vintages to `[idx,
  age]`.
- Decoded: `sex`, `guarantee_form`, `scenario_id` and `avance_on`, refused unless 0 (H10).
  Codes: the count's `BEF_NB` 0 to `AFT_DECR` 3 and the account's `BEF_PREM` 4 to `AFT_INT`
  7, one family as UL's; kinds `DEATH` and `LAPSE`.
- Sums (H7): `pm_avg_pp`'s twelve movements, `ppb_ledger_pp`'s eight and the FIFO draw's
  four in `ppb_vintage_release_pp` take Neumaier's loop; `ppb_forced_pp` and
  `check_ppb_clock_resid` a plain loop.
- The ledger: S caches `ppb_vintage_pp(y, v)` at `y` 0..39 and `v` −8..38, negative keys
  (R1); it and the release re-key by age, `(y, y − v)`, R15's band, ages 1 to 9, the
  spec's `twin_arg_map` carrying S's keys.
- Caches: `t` 0..480, so 482 on the frame `12 × proj_years` from the valuation date, the
  horizon adding nothing; `y` 0..40; `k` 0..11. `proj_len()` refuses an issue age below 18
  through `issue_age_min` (S raises the table's `KeyError` at 10), a frame past the caches,
  and a future issue off 1 January or past the horizon.
- Never reached by a report: `av_at`, `avance_on`, `check_ppb_roll_fwd_resid`, `policy_id`,
  and the keys `claims(t, None)`, `av_pp_at(t, "BEF_PREM")` and
  `pols_if_at(t, "BEF_DECR")`.
- Depth: S's cold `net_cf(479)` runs 1,930 cells on every point, the account's four a month,
  and its cold `pols_if(480)` 1,457, three a month. With the account and the count each one
  cell a month, bit for bit S's on all eleven points, a cold `net_cf(479)` runs 490 and
  `pols_if(480)` 491 (497 as built), about 122 KiB at 255 bytes a level.

#### Record — M11, built 2026-12-23, done 2026-12-29

Built in two commits, as V1 and §7 ask: `Euro_FR_S` copied with only `_name` changed
(`7a7afad`), and the enhancement (`449ac5f`), the review's rework folded into it; the Phase
1 fingerprint frozen alone (`a48707b`). One agent built it, injecting 102 faults, all
caught. A second reviewed it: some 8.4 million values of the twins, of contracts restated in
force, inside a policy year and issued later, and of random contracts agree with
`Euro_FR_S`'s within rounding, and of 35 faults of its own eight survived. It found four
defects of substance:
- *An emptied contract that goes on.* Capped withdrawals leave the year's base a rounding
  about zero, some 1e-15 either side, and S asks only whether it is above 0. Above it, a
  later release of the PPB is divided by it and refills the account; below, the release is
  credited to nobody and its check fails. On point 13 drawing 20,000 a year, one cent on the
  opening account moved the total withdrawn by 3,102 euros. A base of half a cent or less is
  now empty, `depletion_threshold`, `ULB_UK_SEC`'s device and value (UKLIB-SEC-PLAN.md §9
  item 10), and what it cannot be credited is set aside by name, `pb_unalloc_pp(y)`. No
  committed row reaches it. `Euro_FR_S` keeps its rule (§9 item 7), which a threshold of 0
  gives and the splice runs.
- *Contracts that exist, refused.* A rule of the builder's held past participation on the
  *garantie nette* to the account less the floor. A floor built as the published tables
  build it, a partial withdrawal, a contract changed from *brute* to *nette* or transferred
  in each breaks it, and nothing rests on it: the ledger is read by one report. It is gone.
- *Checks that failed by rounding.* S's tolerances are fixed, in euros or in the account a
  point opens with, and a contract that reaches some 1e8 euros fails them, one opening on
  5,000 among them. They are relative now, S's values the least allowed, and an infinite one
  passes nothing: as first proposed, an account that overflowed in the frame's last month
  passed all eight checks.
- *The checks' own code,* held by nothing: the ratchet's asked from the second year, the
  account's from the second month, the floor's each December alone, or three of their terms
  gone, passed the default run. Each check is now held to the tolerance it states, a
  thousandth inside it and a thousandth past, on contracts of a cent and of a thousand
  billion euros.

Its minors: docstrings that had the account fall by the charge in a nil year on the
*garantie nette*, where the rate is floored at the TMG and the insurer pays the charge; and
a floor's check that stopped a month before the last close. Each is closed.

The rework found one thing more. What S makes of an emptied account follows the last digit
of the balances it opens with. pandas before 3.1 misreads that digit in about a third of
computed numbers, 16 of the 63 in Euro's tables, and for 6 to 9 % of them the harness's
writer, which looks for a text that reads back, finds none. So the full grid passed under
one pandas and failed under another. A row in force is now held to S up to the close that
finds its account empty, and the residuals to 1e-9 a policy; a contract issued later opens
on amounts typed into the table, and is held to S past that close too. A test moves every
computed opening amount one float each way, and pins what is left out. The same reader
failed one test of TD's, which typed a number of the committed table instead of reading it:
mended in a commit of its own (`4758188`). The rework was shown by 312 faults in all, each
caught, all but two of them by the default run.

The reviewer verified it. Of 748,251 values on the 21 points only the PPB's residual at the
last close had moved, on purpose, by 7.3e-12 at most; and 138 contracts of its own agree
with S, at a threshold of 0, over 3,569,922 values. Of 1,167 faults more, 51 changed nothing
that shows, or a refusal's wording alone, and nineteen passed the default run:
- Ten act on a contract whose account is gone, whose later months the shortened splice no
  longer held. Six at once, in its expenses, deaths, floor and inflation, the insurer's
  technical share and the PPB's return, passed together, and the last passed the full grid.
  The product written out in the module now also runs four terms that empty the account, and
  fails on each.
- Six are one side of a comparison in the PPB's check and five small changes to `Data`'s
  readers, each now tried.
- Three are the runner's, on a build it cannot have before M12.

It also found the account's check still failing by rounding where a levy of 100 % takes
interest far above the fund: its tolerance now counts the month's interest. Both its patches
are folded in, and the sixteen, put back one at a time, were each caught.

**What exists now.**
- *`Euro_FR_SEC` at stage `"E"`.* `Projection` holds 123 cells, `Euro_FR_S`'s 110 and 13
  new: 62 of S's text, 48 rewritten.
  - The clocks and the count: `policy_count`, `duration_mth_init`, `t_entry`, `y_entry`,
    `is_active`, `is_active_year` and `pols_new_biz`; only `duration(t)` moves to the policy
    clock, and with it the age and the policy year. The account and the count are one cell a
    month each.
  - The opening state's accessors, `guar_floor_pp_init`, `soc_levy_cum_pp_init`,
    `pb_cum_pp_init` and `ppb_vintage_pp_init`; `pb_unalloc_pp`; and `result_pols`.
  - The References `issue_age_min` 18, `proj_years_max` 40 and `depletion_threshold` 0.005.

  `Data` holds 13 cells, and `future_horizon_mth` 120.
- *The opening state* (D6), as the list above has it, measured at a 31 December close, after
  its crediting and levy: five columns beside the count and the duration, and the vintages
  by age, 1 to 8, in a companion. The projection opens the PPB on its vintages, and
  `ppb_pp_init` is their control total.
- *The refusals.* `Data` checks the model point table by fourteen rules, the vintages by
  seven, their sum held to `ppb_pp_init` to half a cent an amount and half a cent more, and
  the three assumption tables, naming every point or line at fault, in the same words
  whichever of its cells is asked first; `proj_len()` the issue age, the frame, the attained
  age and the domain of every Reference. A blank `ts_target`, an account at or below 0, an
  issue off a 1 January and an *avance* are among what `Data` refuses, the last in this one
  place. Each rule is tried at the next value past what it accepts.
- *Inputs,* generated from Euro's `SecSpec`: `model_point_table_sec.csv`, 21 rows, S's
  eleven as twins, eight in force (point 1 at months 36, 60 and 96; 6 at 48; 7 at 72; 8 at
  108; 9 at 12; 10 at 84) and point 9 issued at 12 and 24 months; `ppb_vintages_sec.csv`,
  105 rows by point and age; and `fin_rate_table_sec.csv`, 474 rows, S's paths re-based to
  each row. Searched, ignoring case, accents and punctuation, for the names `sources.md`
  cites: none.
- *`tests/test_assurance_vie_euro_fr_sec.py`,* in TD's forms: T2 on 22 of 214 splice cases
  by default and T3 on 6 of 9, at a threshold of 0; S's eleven points held to their twins
  bit for bit; contracts valued 1, 6 and 11 months into a policy year; T4 to T6; the rules
  test; the cold-depth bound; a K14 test for each history column and for the vintages; the
  product written out month by month, which the model agrees with as each Reference, table
  and term changes at the valuation date, and as four change that empty the account; the
  checks themselves; an emptied account; caps and NaN; and the runner. 72 functions, 777
  cases, 574 by default.
- *The rest*: `run_sec.py`, `model-sec.md`, with sections on the vintages, on the financial
  year beside the policy year and on an emptied contract; the registry entry; the generated
  pages; frlib's `index.md`; and `assurance_vie_euro` in the `sec_fr` job.

**Departures and precisions.**
- *Every twin is held to S in the module.* T1 compares new business, one point here, the
  other ten twins being in force in S too.
- *The PPB opens on its vintages,* and `check_guar_floor_resid` sets aside the opening
  shortfall `Data` accepts, two cents: a row accepted must not fail a check for a rounding
  `Data` allowed.
- *The vintages' sum* is allowed five cents on eight vintages, not K16's one: each amount
  and the balance may come rounded to the cent.
- *The floor is bounded by the account before levies,* the sources stating the published
  tables before levies and not saying on which base the levy falls.
- *S's `(y, v)` vintage keys stay at E;* only the companion and its accessor go by age.
- *`is_active` guards the cells that read a table, a base, a fixed amount or a balance;* the
  rest are 0 by arithmetic, which a scan of every cell holds.
- *The splice's levies and participation* of 2,566.93 and 18,249.57 (above) are at inflation
  0; at the shipped inflation they are 2,566.47 and 18,246.92.
- *A cold `pols_if(480)`* runs 496 cells, not 491.
- *No committed row opens on a negative floor:* point 19's turns negative in month 417, and
  the splice opens on one from a longer run of S.
- *No committed row is valued inside a policy year,* the generator reading S at whole years.
  The module's rows at months 1, 6 and 11, built by hand, are held to S's bit for bit in
  every cell, so the fingerprint freezes the committed rows alone.
- *An extract taken before the 31 December crediting* passes every rule. The page warns of
  it; no check can see it.
- *A year without participation on the garantie nette.* S's pages say that the account falls
  by the charge in it, as the contracts allow (product-spec.md, technical-notes.md's pitfall
  10); its formula floors the net rate at the TMG, so at a TMG of 0 the account stands still
  and the insurer pays. The SEC model keeps the formula, as its twins must, and its pages
  say what it computes. No shipped point has such a year. S's pages are left as they were
  (§9 item 7), and which of the two is meant is the owner's to say.

  *Settled by the owner, 2026-12-23:* the pages are right, and the formula changed in both
  models. The minimum surrender values the notices print decide it: those of the *garantie
  nette* fall by the charge ([S1] to [S4]), those of the *garantie brute* stand still ([S4],
  [S9]). A new cell, `ts_guar(y)`, is the least rate the contract allows: the TMG on the
  *brute*, the TMG less the charge on the *nette*, and never so low that the charge takes
  more than the account holds [std], or a contract drawn out in such a year would close
  below 0. Every shipped number of both models is what it was, bit for bit, the fingerprint
  among them. `Projection` holds 124 cells, S's 111 and 13 new: 63 of S's text, 48
  rewritten. T2 has a fifth variant, a small account on the *nette* that bears its charge
  until its withdrawals leave less than that, and runs 23 of 223 cases by default. The
  module holds 73 functions, 789 cases, 578 by default, and its full grid passes.

  *An exit during the year bears its charge too, by the owner's ruling of the same day.* S
  paid it the whole balance, so that it left with the year's charge to date unpaid, where
  [S1], [S3] and [S4] take that *pro rata temporis* as the contract closes and [S2] deducts
  it in the surrender value. Two new cells, in both models: `pm_ytd_pp(t)`, the year's base
  as it stands at the end of month `t`, a twelfth of each month's average balance, and
  `fee_exit_pp(t)`, the charge on it, nil at 31 December and on the *brute*, and no more
  than the account holds [std]. `db_pp` and `cv_pp` are net of it, and the fund's
  roll-forward counts it. Unlike the first ruling this moves shipped numbers, on every
  point of the *nette*, nine of S's eleven and 18 of the 21 rows: the claims by −0.27 %,
  −0.36 % on the four small ones, and `liability_cf` and `net_cf` with them, by −0.25 % to
  −1.19 % over the frame. No account, rate, PPB or count moves, nor any point of the
  *brute*. S's worked example, its pages and its tests are restated, and the fingerprint is
  refrozen, alone, for four columns of those 18 rows. No state is added: the valuation date
  is a 31 December close, with the year's charge taken. `Projection` holds 126 cells, S's
  113 and 13 new: 64 of S's text, 49 rewritten. The module holds 75 functions, 792 cases,
  581 by default, and its full grid passes. M12 caches both cells by month; neither adds up
  a list.
- *A cent can still move an emptied contract* by more than cents, at this threshold as at
  any: the one that takes the base over it in a year in which a vintage falls due. The page
  says so.

**Measured for K6 and K2.** On this machine: the module's core 260 s alone, 312 s with
another run beside it and 351 s with three, against V6's five minutes, peaking at 3,290 MiB,
some 850 more than TD's; its full grid 1,181 s and 3,467 MiB, or, in four parts that need
nothing of one another, 473 s for the longest. All but the 351 s and the 473 s were taken
before the review's last two patches, which add no time to speak of. Cold, on the 480
months, `net_cf(479)` runs 490 cells deep, `pols_if(480)` 496 and the floor, the levies and
the participation 482 to 485, where `Euro_FR_S` runs 1,930 and 1,457.

**The gate,** at `a48707b`, M11 rebased on M2, on this machine: T1 to T6 with the full grid,
777 passed; TD's module, the conventions and the harness's tests, 1,029; TD's shard, 15, and
the toolchain's compile, 1; the rest of frlib's suite, 776; the other libraries' compiled
conventions, which read the workflow, 262; both models' tables and fingerprints reproduced;
the checks of the copies the libraries share; and `doccheck.py`, 593 pages and no warning;
all green. Under pandas 3.0.0 both modules pass by default, 574 and 620, TD's compiled tests
among them.

**The gate again,** 2026-12-28, at `06ed295`, with the owner's two rulings in, on this
machine: the full grid, 792 passed, and 581 by default; TD's module, the conventions and the
harness's tests, 1,029; TD's shard, 15, and the toolchain's compile, 1; the rest of frlib's
suite, 800; the other libraries' compiled conventions, 262; both models' tables and
fingerprints, and the generated pages, reproduced; the checks of the copies the libraries
share; and `doccheck.py`, 593 pages and no warning; all green. Under pandas 3.0.0 both
modules pass by default, 581 and 620. The rulings were also tried apart from the work that
made them. Written out anew, the exit's charge by the day, they agree with both models to
2e-15 of the account on random contracts, 4,793 years of the first and 57,600 months of the
second, on every branch. On every shipped point the exits' charge is the whole of what
moved. And of 75 faults put in one at a time, 36 in the first rule and 39 in the second,
each is caught: four of the first passed until the second's commits tried `check_cliquet` on
contracts that break it.

In CI, Tests run 88 on `542b9aa` (§6.1, *Record — M2*) passed `sec_fr`'s three Euro legs, on
the module's 792 tests: the full grid on Ubuntu, all passed in 22 min 44 s; and the core on
Windows and on macOS, 580 passed and 212 skipped on each, in 6 min 36 s on each. The
fingerprint, frozen on this machine, is reproduced on all three, two of which the model had
not run on before.

**Carried into M12 and after.**
- *M12:* the mid-year rows through the compiled package (`compiled_case`), since C4 runs
  committed rows alone; the `(y, v)` keys by age; the `sum`s written out, T1's residuals
  then taking uklib's floor on Python 3.11; the powers past the largest float,
  `OverflowError` in `inflation_factor` today; the tolerances' form, which an infinity must
  fail compiled too; a second key written first in every table the tests extend; TD's tests
  of a stale build and of the block's release; and the runner where the library's root holds
  no build tool, which neither module here tries.
- *PER, UC and EC:* one reader to an input file, so that a refusal names its lines; where a
  total stands beside its parts, the projection opens on the parts, and a tolerance `Data`
  allows is known to the check it feeds; the emptied account, wherever a withdrawal is
  capped and the PPB released (PER, EC), its later months held to the product written out;
  and check tolerances relative to the contract from the first, on every amount the check
  adds up.
- *Every product:* a test types no computed number of a committed table, and reads it from
  the table; and it compares a rewritten copy with a copy rewritten the same way, not with
  the committed file, so that a reader's last digit parts neither.

#### Record — M12, built 2026-12-29, done 2026-12-30

Built in two commits, as M2 was: the C step (`7aa80cb`) and its docs with C6 (`edd8b39`),
the review's rework folded into both. One agent built it, injecting 71 faults, all caught
once one had shown a gap: S's reader sorts its scenario paths, so the file generated from
it is sorted too, and paths numbered in sorted order passed. A second reviewed it, with a
comparator of its own and some 300 faults more. No number had moved: of some 38 million
values, on the committed points, on contracts of its own, spliced, inside a policy year,
about the threshold, on altered tables and up to the largest float, the model parted from
M11's in a sum of no vintages, the int 0 there and 0.0 here, and in cash flows past the
largest float, refused now; and of 37.5 million the compiled model parted from modelx in
none. Of the faults 29 changed nothing that matters, and eleven passed every test, the full
grid and the compiled ones among them. What it found:
- *A rate in single precision.* `inflation_factor` raises Python's own power where its is
  past the largest float, and that takes no numpy single: an expense inflation above some
  870 % a year, so set, raised a `TypeError` that names nothing, where the compiled model
  computes. The Reference is read through `float()` now, as in `TD_FR_SEC`'s three powers,
  which had the same defect, mended in a commit of its own (`ef108ae`).
- *The frame's ages.* A table that starts at 60 projects a contract issued at 55 and now
  60, as it does in S. Nothing held the model to that: asked for the issue age, the frame
  refused such a table and every test passed.
- *A column of whole numbers.* pandas reads whole euros as int64. The vectors are held to
  float64, which nothing tried: without it such a table raises, and once compiled alone.
- *The map from S's keys.* The comparison skips, without a word, a key the spec's
  `twin_arg_map` answers `None` for. A map that dropped S's late vintages compared them
  nowhere and passed. A test now asks it for every key S can hold.
- *Edges nothing tried:* the last age and the last year of a path a table may hold, 2**53 −
  1; a sex rated at one age alone; an age 0 given twice; and `mort_age_cap()`, asked on a
  frame `proj_len()` refuses.

Its minors were the page's: one of the four calls that read past a cache from an argument
inside it; "bit for bit" said of the zeros that changed their type too; and a size of the
compiled ItemSpace that no test held. Its patch closes the nine. Tried again apart from the
review, nine of the errors it names passed the default run together, 624 tests, and each
alone fails it now.

**What exists now.**
- *`Euro_FR_SEC` at stage `"EC"`,* compiled under modelx-cython and checked against modelx.
  - `Projection` holds 131 cells, keyed by `idx`: stage E's 126 and `point_id`, `is_gross`,
    `sex_code`, `scenario_code` and `mort_age_cap`. 122 compile to a `bint`, a `long long`
    or a `double`, and 9 only report.
  - The timings are one family, the count's `BEF_NB` 0 to `AFT_DECR` 3 and the account's
    `BEF_PREM` 4 to `AFT_INT` 7; the kinds `DEATH` 0 and `LAPSE` 1, and their total `ALL`
    2.
  - The PPB's ledger is keyed by a vintage's age, `ppb_vintage_pp(y, a)`, 1 to 9, the
    spec's `twin_arg_map` carrying S's `(y, v)`.
  - `Data` holds 43: nine readers, 22 vectors by point, the vintages by point and age,
    eight arrays and extents of the tables, and three checked counts. A compiled
    `Projection` ItemSpace is 498,680 bytes.
- *Beside the model:* `sample_sec.py`; `spec_sec.py`, `t` 482, the caches by timing and by
  kind `[482][8]`, `y` 41, the ledger `[41][10]` and `k` 12, each held to its derivation
  from the contract; `run_sec.py --cython` and `--build`; and *The compiled model* in
  `model-sec.md`.
- *Tests.* The module's 119 functions run 631 cases by default and 843 on the full grid,
  and 16 compiled, with which the conventions' three make the `assurance_vie_euro` shard's
  19. C4 runs on the splice grid, inside a policy year, at the longest frame and the
  oldest ages, where each bound decides, on either side of the threshold, past the largest
  float and on keys written as floats.
- *Shared files:* the registry and the spec; `cython_fr`'s shard; the 3.11 step, with four
  of the module's tests and that of their guard; and in the conventions two floors for
  Python 3.11, with a test of their scope.

**Departures and precisions.**
- *The arrays start at a table's first key,* the paths' years as the ages (§4, M2), where
  the C list above pads them from 0.
- *The kinds, three, are held eight wide,* as the timings are. Cython takes two arrays of
  one outer size for one type whatever their inner sizes, and gcc refuses the code it then
  writes, which MSVC accepts. So caches of one outer size and as many dimensions take one
  inner width.
- *The PPB's clock* reads the ninth age alone, where S sums every vintage past its
  deadline: nothing older can hold anything. What S's sum would find, a leftover in each of
  several vintages and each within the tolerance, fails the PPB's roll-forward here.
- *`proj_years` and `omega_age` ship as floats,* since a formula reads them, and
  `mort_age_cap()` makes an index of the second.
- *Every finite bound is met by `float()` of the Reference.* At stage E `mort_be_factor` at
  an infinity in single precision ended every contract in its first month, and every check
  passed. `TD_FR_SEC` took such an infinity on 13 of its 16 float References: mended in a
  commit of its own (`174ec5b`), with the 14 cases that failed before.
- *Where the engines part,* beside what TD's page says: `check_cliquet_resid(40)`, and at
  month 481 the residuals of the account and of the count and `fee_exit_pp`, read past a
  cache from an argument inside it and raise compiled alone. No report and no check asks
  them there.
- *A cold `pols_if(480)`* runs 497 cells, not 491.
- *Python 3.11.* Four tests hold the bits of a sum, or of what is made of one, and skip
  them there, after holding the rest to 1e-9; and T1's two residuals that round about zero,
  the ratchet's and the allocation's, take a floor of 1e-9 there.
- *One test gave way* to the conventions' own check of what a computed cell may build, and
  one moved to the full grid: it moves a row's opening state a unit, 13.5 s that try the
  comparison and not the model.

**Speed and stack** (C6; `model-sec.md` has the runs). Compiled, 0.416 ms a point on
`net_cf` and 0.870 on `result_cf`, 15 and 8 times the export and 369 and 189 times modelx,
on the fast cores of this machine's Core i7-12700KF. The deepest cold calls run on 192 KiB
of stack under MSVC and not on 128, and on 112 to 128 under gcc, in the reviewer's own
build on Linux.

**Measured for K6 and K2.** Where the time is taken decides it: the module's core took 275
s alone on this machine's eight fast cores and 552 s where Windows placed it, its four slow
ones running a Python loop 1.8 times slower. Local times are the fast cores' from here on
(V6). With the review's tests in and one moved (above), it takes 253 s there and 3,231 MiB.
Its full grid 926 s and 3,477 MiB; the shard 345 s at the full grid's size; and the
conventions 29 s for Euro, 15 of them the three tests stage `"EC"` adds.

**The gate** is M3's (§6.2, *Record — M3*), taken on the tree that joins the two. gcc had by
then compiled the model in the reviewer's hands alone, on Linux, for Python 3.10 and 3.11,
where it answered 4.2 million calls as modelx does.

In CI, Tests run 91 on `94c349c`, 2026-12-30: 245 of its 278 jobs passed and none failed.
The other 33, all on macOS, were never given a runner (§8, K6). ADE's core was one of them,
run again since (§6.2), and this gate does not ask for it: C1 to C5 are green on Linux,
under gcc, and on Windows.
- `cython_fr`'s Euro legs: 19 passed, in 6 min 31 s on Ubuntu and 4 min 17 s on Windows. The
  deepest cold call runs on 384 KiB of stack under gcc and not on 256, twice this machine's,
  and on the Windows runner on 256 and not on 192; the test allows it 1 MiB.
- `sec_fr`'s Euro legs, on the module's 859 tests: the full grid on Ubuntu, 843 passed and
  16 skipped in 18 min 30 s; the core on Windows and on macOS, 630 passed and 229 skipped on
  each, in 6 min 23 s and 5 min 58 s.
- The 3.11 step, 23 passed and 48 skipped: Euro's tests of a sum's bits skip them there, in
  seven cases, after holding the rest.
- TD with the two corrections M12 asked for: 15 passed compiled, in 6 min 58 s on Ubuntu and
  4 min 44 s on Windows, its deepest cold call on the stack run 88 gave it; the full grid,
  952 passed and 12 skipped; and the core on Windows and on macOS, 627 passed on each.
- The nine legs of the `test` job that ran each had 9,943 passed and 251 skipped, in 83 to
  99 min.

**Carried into PER, UC and EC.**
- *The state:* a PPB's vintages named by age from the E step on.
- *The tests:* a generated file put out of sorted order where a decode is tried, and seen
  to be; the map from S's keys asked for each key S can hold; a table whose every amount is
  a whole number; a table that starts at the attained age; and a fault in a cache's size
  aimed at the test of C types or of the spec's sizes, since the builder widens a cache the
  sample overruns and says nothing.
- *Their time:* S's values from one sweep, and one modelx model for every refusal, from the
  start; and the module run early under a left-folded `sum`, which parts any test that
  holds S's bits, not the sums' alone.
- *The close (M19):* the other libraries' finished models raise 74 powers from the bare
  Reference, uklib 31, krlib 25, jplib 17 and uslib 1, and some meet a finite bound so,
  uklib's most of them. Only a numpy single far outside a product shows either.

### 6.6 Assurance vie — unités de compte — `UC_FR_SEC` (E: M, C: M)

*Today:* the policy clock from issue, `duration_mth(t) = t`, new business only. The frame
is a per-point horizon column: `proj_len()` is 12, 360, 12, 12, 12, 12, 360, 12, 120, 240
and 360 on points 1–11, and all six checks hold on all. No formula reads an in-force
column. The state is a fund of two legs coupled within each month, units at an exogenous
price and a euro balance, joined by the arbitrage capped at the euro balance, the pro-rata
split of a withdrawal and the euro-first levy of the floor's charge; beside it, the floor
by basis and the social levy's cost basis.

*E — the opening state* (D6), each column S's state entering policy month `d`, and each a
history S's issue rules cannot rebuild once the contract has had an event (K14):
- `units_init`, S's `units_open(d)`. S's cell computes the issue purchase; it becomes the
  in-force accessor, the purchase moving into the issue month (MYGA's `av_pp_init`), T1
  exempting it. Arbitrages buy at past prices and withdrawals split on past values, so the
  count is market-dependent after any event.
- `unit_price_init`, S's issue column; on a point in force, the value entering month 0.
- `av_euro_pp_init`, S's `av_euro_open_pp(d)`: all the euro leg carries, since S credits a
  flat net `euro_credit_rate` per point, with no PB, PPB, cliquet or anniversary state.
  0 or more within a cent (VA's rule; H10).
- `cum_prem_net_init`, the floor base, any finite value (point 2's falls to −26,443.33),
  and beside it `wd_cum_pp_init`, the withdrawals since issue, read only by
  `check_floor_base`, which reads the issue base by a cell of its own; `Data` ties the two
  columns to a cent through it.
- `plancher_amount_init` on the `indexee` basis (the floor indexed since issue, each
  withdrawal from its own date) and `plancher_ratchet_init` on `cliquet` (the level locked
  at past ratchet dates, reduced pro rata), each blank on the other bases and checked
  present where read (DIA's shape).
- `uc_cost_basis_init`, the prélèvements sociaux base: the net premium allocated to units
  and each arbitrage in, less each withdrawal's pro-rata cost.
- The trailing return's history. `return_12m(t)` is
  `unit_price_open(t) / unit_price_open(t − 12) − 1` from policy month 12, so a point in
  force reads prices before the valuation date in its first twelve months. They are held in
  the valuation-clock path, its twelve months before `t = 0`, shared by every point on it
  and read as R1 admits ULSG's improvement (§9 item 4); a per-point vector keyed by lag
  reproduces S equally (2.7e-14 on 161 dynamic rows each way). Set to the reference
  instead, the lapse rates move up to 25 % and the counts 4.6 %.

A prototype that rewrote S's clock, nine bases, the issue flows, three event tests and
`return_12m`, and read these columns, reproduced S from the restated month on 217 rows (the
11 points and six variants on a 600-month path alternating +1.2 % and −1.05 % a month),
over 4,794,384 values, to 1.7e-11 relative, every check true. Rebuilt from the issue
columns instead, each column moves S: the cost basis is 69,011.25 against S's 22,397.44 on
point 2 at month 359, and a floor base without the 5,000 withdrawal puts 4,511.66 at risk on
the anchor at month 6, where S has none.

*E — rebase* (R1a), 21 sites in 17 cells: nine recursion bases at `t <= 0`; three event
tests of `t` (`arb_sched_pp`'s `t == arb_month`, `wd_sched_pp`'s `t == wd_month`, and
`plancher_ratchet`'s date `(t + 1) % n == 0`); `return_12m`'s gate and look-back, the one
read across `t`; the issue flows on `t == 0`, the 1 % premium charge and the 400 of
acquisition, onto `pols_new_biz(t)`; and the clock and the horizon from issue. Left on `t`,
the anchor restated at month 1 takes S's withdrawal a month late, and a 12-month `cliquet`
ratchets at the wrong month-ends, its level 10.7 % under S's. Before issue every base
returns the issue values, `lapse_rate_base` raises at policy year 0, and `mort_rate` and
`plancher_rate` raise below age 12 and silently read a younger age above it: each is
guarded by `is_active(t)`.

*E — inputs, counts and caps.* `uc_scenario_table`'s segments are S's policy months; on the
valuation clock (D7) a restated or future row reads its own copy moved by its
`duration_mth`, as VA's scenarios do, in a companion `uc_scenario_table_sec.csv` with ids
`<id>-M<d>` and `<id>-F<k>`, generated from S's table and shared by rows moved alike (67
copies for the prototype's 217 rows). `euro_credit_rate` and `uc_return_ref` are flat;
expenses are level, with no inflation; the lapse table, mortality, the tariff, the
cessation age and the event months stay on the policy clock. S's start-of-month `pols_if`
is D5's `BEF_DECR`, beside `BEF_LAPSE` and `AFT_DECR`; SEC adds `BEF_NB`; there is no
maturity, the frame stopping at the horizon with survivors. `check_pols_roll_fwd`'s
absolute 1e-12 scales with `policy_count`, as ULB's does. Mortality is capped bound first
(H6) and never binds (largest 0.2042); no rate of a mortality kind is uncapped.
`lapse_rate_cap` and `perf_factor_cap` keep S's order and cannot bind as shipped; `nar`'s
`min(plancher_cap, max(0, F − AV))` binds on point 10 for 89 months.

*Splice months:* 1, 2, 3, 5, 6, 7, 8 and 11 on the 12-month points (the arbitrage at 2, the
withdrawal at 5, the floor biting from 7, from 5 on `indexee`, the first 12-month ratchet at
the end of 11); 11, 12 and 13, where the trailing return starts reading history; 47, 48,
83, 84, 95 and 96, the lapse steps; 23 and 24 on point 9, the cessation at 75; 30 and 31 on
point 10, where the cap binds, and 119 and 120, its cessation; 55 and 56 on point 2, where
the arbitrage empties the euro leg; each frame's last month. Variants: the dynamics on a
varying path (the shipped dynamic points run on constant paths); `indexee` and `cliquet`
over a long frame with withdrawals; `euro_first` with the euro leg emptied, so that the
levy falls on units; `uc_units` with events after year 1; a floor cap binding below
300,000; the lapse cap bound by a raised `perf_factor_cap`; the mortality cap bound at ages
107 and over.

*C:*
- To arrays: `mort_table` to `[sex, age]` padded from 0; `lapse_table` to `[policy_year]`,
  its last year an int cell; the tariff to `[age]`, both extents int cells; the path to
  `[scenario, t]` step-filled, its twelve months before `t = 0` included, a scenario index
  per point.
- Decoded to int codes: `sex`, `plancher_basis`, `plancher_levy_source`, `wd_pattern`,
  `arb_pattern`, `lapse_dynamic` and `uc_return_scenario`, which S compares as text per
  `t`; the flags `plancher_flag` and `plancher_gross_basis` to int64, a blank refused
  (H10).
- Codes: the count's `BEF_NB` 0 to `AFT_DECR` 3; the account value's `OPENING`, `BEF_FEE`,
  `BEF_WD` and `BEF_LEVY` as 4 to 7, its end-of-month instant, which S also spells
  `BEF_DECR`, sharing code 1 (R10's ULSG precedent): an inner width of 8. `claims`' `DEATH`
  and `LAPSE` with an explicit total, left to right, S's `sum` bit for bit in all 1,512
  months.
- Per-`t` pandas in `uc_return_mth`, `mort_rate`, `lapse_rate_base` and `plancher_rate`,
  and `model_point()` reads in `arb_sched_pp` and `wd_sched_pp`, which become accessors.
- Caches: every cell takes `t` alone, to 1,346: whole of life from issue at 18 to ω 120,
  1,224 months, plus 120 plus 2. `proj_len()` refuses an issue age outside 18 to 85; a
  horizon past ω, where S clamps the age and runs on at q = 0.8 (issued at 100 for 360
  months, it reaches age 129); a horizon past the path; and a cover ended by the valuation
  date.
- Never reached by a report: `av_at`, `av_uc_at`, `av_euro_at`, `policy_id`, and the keys
  `BEF_FEE` of `av_pp_at` and `BEF_DECR` of `pols_if_at`.
- The chains. S's euro leg runs five cells a month, its units four, the price and the cost
  basis two, and the count, floor base, withdrawals, indexed floor and ratchet one each.
  At the longest cover, issue at 18 and 1,224 months under point 2's events, `av_euro_pp`
  runs 6,127 deep cold, `units` 4,902, `uc_cost_basis` 2,457, `net_cf` 2,167 and `pols_if`
  1,241. No cell may return the two legs together (R10), so each closing cell reads its own
  previous month first, D5's form. Then uklib's M10 binds: ULB's one cell a month at 1,224
  months needed 288 KiB compiled, over 256, and was blocked by policy year. Here nine
  coupled chains need it, one year's walk touching each every month (H5, K18).

### 6.7 Eurocroissance — `EC_FR_SEC` (E: M, C: M)

*Today:* the policy clock, `duration_mth(t) = t`, opened late on an anniversary only:
`proj_start() = 12 × duration_inforce()`, `proj_len() = 12 × policy_term()`. Ten of the
eleven shipped points are new business; point 7 is in force at policy year 4, frame
48..119. All 1,476 rows run and all nine checks hold on every point. The opening reads
`duration_ifo`, `own_assets_ifo`, `parts_ifo`, `mg_ifo`, `cum_prem_net_ifo` and
`pols_if_init`, and re-strikes both provisions from them,
`pm_at(t, "BOM") = mg_init() × disc_factor(t)` and
`prov_div_at(t, "BOM") = max(A − pm, N × u_min)`; the part value, the L. 134-3
contribution and the PGT follow. `pm_ifo` is read by `check_pm_restruck` alone.

The opening is almost complete. Each new-business point restated through S's own columns at
every anniversary, 107 rows, reproduces S from issue to 2.4e-13 in every `result_cf()`
column and 22 other cells, with two exceptions (H2): `pcdd` restarts at 0, so point 4
reopened in years 6 to 9 loses the 989.92 *apport* of month 71 and its `pgt` comes out up
to 971.10 high; and S counts `premium_regular_years` from the frame's start, as its
`model.md` says, so point 9 reopened at an anniversary pays up to five more versements of
1,200.00.

Mid-year, S cannot open at all. A scratch copy whose `proj_start` reads a month, whose
`invest_income_ytd` and `pcdd` base on two new columns and whose schedule counts from issue
reopened every new-business point at every month, 1,394 rows, and reproduced S from issue
to 7.1e-13 over 5,599,026 values, every check holding. With both columns at 0, as S's
opening has them, the next anniversary's levy falls short by up to 91.8 % (point 1 valued in
month 11 levies 3.32 instead of 39.14), and the assets and the maturity value then run up to
0.52 % off, on every mid-year row of a year with positive performance.

*E — the opening state* (D6), at month 0's `BEF_NB` instant, S's `"BOM"`:
- S's four, renamed from `_ifo` to its accessors' names: `own_assets_init` (excluding any
  outstanding contribution), `parts_init`, `mg_init` and `cum_prem_net_init`, each S's value
  at `d − 1`. Each is history no static column rebuilds (net versements, partial
  surrenders, levies, returns), so each takes a K14 test. `mg(t) = guarantee_rate() ×
  cum_prem_net(t)` holds exactly in all 1,476 shipped months, so `Data` ties the two to a
  cent.
- The two S lacks: `invest_income_ytd_init`, the policy year's performance through
  `d − 1`, which the anniversary's base levy reads, read only where `d` is mid-year and
  required 0 where `d` opens a policy year; and `pcdd_init`, the *apports* made, 0 or more,
  read by `pcdd` and through it by `pgt` alone.
- Re-struck, not carried: the PM, the provision de diversification, the part value, the
  contribution and the PGT, at the valuation date's curve, as S does (R. 134-2). `pm_init`
  stays a check column for `check_pm_restruck` at `t_entry()`.
- Issue values keep their meaning (MYGA's `tax_basis_initial`, WP's `unit_price_init`):
  `part_value_init`, the inception denomination, and `premium_gross`, 0 on S's in-force
  row. `Data` refuses by point, in force, a blank or non-finite column, assets below 0,
  parts or guarantee at or below 0, and a PCDD below 0; not in force, any opening column but
  these two.

*E — rebase* (R1a), about 60 sites, none reading further back than one month:
`proj_start()` is read 49 times (25 `t < proj_start()` guards; seven opening bases; five
`t == proj_start()` tests, among them the initial versement and the acquisition commission,
which go onto `pols_new_biz(t)`; eleven ranges in the checks and reports), and
`duration_inforce()` at nine sites; `rem_term(m) = (proj_len() − m) / 12` stays the
policy-clock maturity, `(12n − duration_mth_init() − m) / 12`. No `t − 12`. Before issue,
behind guards, `wd_rate_base`, `lapse_rate_base` and `asset_return` raise; unguarded cells
are silently wrong (`premium_gross_pp(−12)` is 1,200.00 on point 9, `is_anniv(−1)` true):
each takes `is_active(t)`.

*E — inputs, counts and caps.* S reads both economic paths on the policy clock: the return
at row `duration(t) + 1`, the TEC curve at row `m // 12`. Both move to `t` (D7). A mid-year
splice on a stepped path, or a future row issued 13 months on, shifts a path by part of a
year, which annual rows cannot hold, so both become monthly companions, step-filled as
FIA's `rate_scenario_sec.csv` is (D8): `scenario_table_sec.csv` keyed `(scenario, t)` and
`tec_curve_sec.csv` keyed `(scenario, t, maturity)`, S's paths under their own ids for the
twins and `-M{d}` and `-F{k}` copies for derived and future rows. The remaining maturity
stays on the policy clock, so "the rate effect lands whole on the anniversary" becomes
"where the curve steps", mid-year on a point valued mid-year, a departure by design. Three
of the five paths, `base`, `sloped` and `zero_rate`, are flat in time, so T2 runs on copies
on which every field steps (§5). No expense inflation. Counts keep `BEF_DECR`, `BEF_LAPSE`
and `AFT_DECR` and add `BEF_NB`; maturity takes `BEF_LAPSE`. Caps: three bound first,
`mort_rate`'s becoming `min(q, 1.0)` (H6) and `lapse_rate`'s and `wd_rate`'s keeping S's
order; none binds as shipped. A bound first reads a NaN as 1: a blank `wd_factor` on
point 5 withdraws the whole provision in month 0, leaving assets of −22.32.

*Splice months:* 1, 5 and 11, mid-year, the last where the carried performance is most of
the levy; 12 and 13; 35 and 36, the free versement; 47 to 49, point 9's last versement and
the lock-up's end; 65 to 72 (point 1's floor and contribution at 66, the PGT on points 2 and
4 at 68, point 3's floor at 70, the losing anniversary and point 4's *apport* at 71, the
PCDD carried at 72); 87 and 88, point 4's PGT ending; 75 and 83, point 6's PGT and losing
year; 84 and 95, the duration-8 spike; 108, point 6's guarantee-imminent suppression; the
échéance year's first month and the one before; the échéance month, a one-row frame, with
point 6, the only Chassis B whose maturity guarantee bites, at 142 and 143; point 10's
maturity crossing its 10- and 5-year nodes; and S's in-force row at 48. Variants:
decrements with the free versement and the *apport*; a partial surrender under the exit
charge; an indemnity past year 10; versements, a lock-up and partial surrenders on Chassis
B; the death floor off and the sloped curve on Chassis A; a 40-year term; the caps.

*C:*
- Arrays: `mort_table` to `[sex, age]` padded from 0; `lapse_table` to two `[policy_year]`
  vectors with an int last year; returns to `[scenario, t]`; the curve to `[scenario, t,
  node]`, its maturities an int vector, `tec_rate`'s comprehension and `zip` one loop.
- Decoded: `engagement_modality`, `sex`, `decrement_basis` and `scenario`, which four cells
  return as strings today; the two flags to int64, since S's `bool()` reads a blank as True
  (H10).
- Codes: the count's four timings, then the provisions' eight (`BOM`, `AFT_LEVY`,
  `AFT_EXIT`, `AFT_PREM`, `AFT_RETURN`, `AFT_PERF`, `AFT_STRIKE` and `AFT_TOP_UP`) over
  nine `*_at` cells; kinds `DEATH`, `LAPSE` and `MATURITY` and an explicit total, left to
  right (H7).
- Five per-`t` pandas readers; six `**` of doubles (`cpow=True`); 32 `model_point()`
  subscripts.
- Caches: `t` and the boundary `m` to 12 × 40 + 120 + 2 = 602, from [S7]'s 40-year term;
  policy years 41, ages 121, six nodes. `proj_len()` refuses a term above
  `policy_term_max`, 40; an issue below `issue_age_min`, 17, the table's first age less
  one, since mortality is read at `x + 1`; maturity past `omega_age`; a point at or past its
  échéance, where S projects no rows and every check is vacuously true; a lock-up above
  `min(n, lock_up_cap)`; a free versement, *apport* or schedule past the term; and the
  *rente viagère* option, whose refusal S never calls (H10).
- Never reached by a report: `annuity_option_flag`, `anniv_mth`, `age`, `gate_revalue_ok`
  and `conversion_headroom`; five in-force accessors are reached on point 7 alone.
- Cold depth: S's cold last-month `net_cf` runs 8 cells a month plus 11 on Chassis B and 15
  on Chassis A: 1,931 on point 10's 240 months, and 3,855 at a 40-year term. The chains:
  `own_assets` and its seven timings, 8 a month; `parts`, 6; `mg`, 5; `pols_if_at`, 3, or
  7.3 on Chassis B, whose last two years' lapse reads the parts, part value and guarantee;
  `cum_prem_net`, 2. D5's form and MYGA's inline month take all to one a month, so the
  chain runs the cover from `t_entry()`, 480 months at most, 600 issued 120 months on;
  Term's 932 levels ran in 232 to 236 KiB (F7), and WP's blocking by year is in reserve.

### 6.8 PER assurantiel — `PER_FR_SEC` (E: S, C: M)

*Today:* the valuation clock, with the policy clock an offset in whole years. `t = 0` is
the valuation date on every point: `duration_mth(t) = t`, `duration(t) = duration_ifo +
t // 12`, `age(t) = age + t // 12` (`age` at the valuation date), `years_to_horizon(t) =
max(0, proj_years() − t // 12)`, and the frame `0 .. proj_len() − 1` with `proj_len() =
12 × (retirement_age − age)`: 48 to 384 months, every report and all seven checks passing.
In force is S's own mechanism, as UL's and VA's are in uslib (F1): `duration_ifo`
(completed years since the first versement) and `av_euro_init`, `av_uc_init`,
`death_floor_init` and `pols_if_init`, on which the balances and the count base at
`t <= 0`. Nine points are in force at 1 to 12 years; points 3, 11 and 12 open at duration 0
already holding 5,000, 30,000 and 2,000. Each point reopened through those columns at every
anniversary (150 rows, 1,057,593 values) reproduces S, inflation at 0, to 1.4e-15 relative,
and `switch_pp`, a difference of two balances, to 1.8e-13. So S loses nothing at its
frame's start. It cannot value off the plan anniversary, `duration_ifo` being an int, nor
issue a point after `t = 0`.

*E — the opening state* (D6) is S's own, renamed, and nothing more:
- `duration_mth`, months since the first versement, for `duration_ifo`: the plan year, its
  two event months, the exit table, the indemnity and the age read it, so it counts from
  the first versement, L. 224-6's origin.
- `age_at_entry`, S's `age − duration_ifo`, so that `age(t) = age_at_entry + duration(t)`
  is S's `age + t // 12` on every twin.
- `av_euro_pp_init` and `av_uc_pp_init`: S's `av_*_init`, the `BEF_REBAL` balances, before
  month 0's rebalancing and versement. That is D6's instant, and on an anniversary it makes
  the rebalancing month 0's first event at today's References: the month-0 rule is already
  S's convention.
- `death_floor_pp_init`, S's `death_floor_init`: the garantie plancher's base entering
  month 0, every versement net of loading less every arbitrage and management charge since
  the first, history S cannot rebuild (point 10's 19,000 against 16,600 is its K14 shape).
- A point not yet in force keeps S's meaning of the three balances, its money at adhesion
  (points 3, 11 and 12's twins), as MYGA's `tax_basis_initial` keeps its issue meaning,
  and `Data`'s no-opening-state check exempts them (§9 item 11).

S with its clock alone changed (`duration_mth(t) = duration_mth_init() + t`, `proj_len()`
from the valuation date), fed these columns at every month of every point (1,944 rows,
13,491,966 values, inflation at 0), reproduces S from the restated month: flows to 9.8e-16,
balances to 1.8e-15, `switch_pp` to 1.8e-13 and residuals to 3.6e-12 absolute. That residue
is the table's text round trip: pandas' default parser reads 213 to 337 of the 1,944 values
of each opening column off the float written. Nothing else is history: no declared rate,
PPB, revalorisation, index or vintage, and no companion.

*The three compartments:* one per point, a static text column that selects the exit
table's row and forces c3's annuity; the balances are per support, not per compartment. A
plan holding two is two rows sharing `duration_mth`, the horizon and the profile, exact but
for `max(A, g)` and the arbitrage's `|m|`, which do not add across rows. S has no other
form, and SEC adds none.

*E — rebase* (R1a), about 20 sites, all small: the clock, the three cells adding
`duration_ifo` or the valuation age to `t // 12`, and `proj_len()`; the four bases at
`t <= 0`, to `t_entry()`; `premium_pp`'s frame test, to `is_active(t)`;
`result_cf_annual`, grouped by the completed plan year, which keys on the projection year
`t // 12` instead (S's labels on every twin, summable across a block), and
`result_state_annual`, which reads `12y` and `12y + 11` as `t`, right on every twin and
wrong off the anniversary, one row per plan year starting on the frame instead (§9 item
11); the five checks' ranges; and `check_pols_roll_fwd`'s tolerance on `pols_if_init()`,
0 on new business. No `t − 12`, and nothing on `t == 0`: no acquisition or commission.
Before issue S's formulas, re-clocked, are silently wrong or raise: a row issued at
`t = 15` takes a versement at `t = 3` (§4). Each is guarded by `is_active(t)`.

*E — inputs, counts and caps.* Both returns are flat annual References credited
geometrically each month: economic inputs on `t` (D7), so neither T2 nor T3 re-bases
anything. The euro credit is the asset return, with no PPB **[std]**, so the euro support's
one state is its balance. Inflation is `(1 + i)^(t / 12)` on `t` already. Schedules are on
the policy clock: the exit table and the indemnity at the plan year, mortality and the
floor's cessation at `age`, the annuity factor at `retirement_age`. The glide path is on the
policy clock too: `years_to_horizon(t)` is constant through a plan year and read only at
its start. The rebalancing stays annual at the plan year's start **[std]** (V10). Nothing
runs past the horizon: `annuity_factor()` is read once, and the annuity is handed to
`Rente_FR_S` or commuted. Counts keep S's `BEF_DECR` (S's `pols_if`), `BEF_RELEASE`,
`BEF_TRANSFER` and `AFT_DECR`, and add `BEF_NB`. The two exits are decrements, not lapses.
Caps (H6): table mortality is `min(1.0, q × mort_be_factor)`, bound first, binding from a
factor of 37.7, and a NaN factor reads as certain death with six of seven checks passing.
The flat rate and both exit rates are uncapped: a flat rate of 1.5 makes the counts
complex, six checks passing. SEC caps `min(q, 1.0)`, and `Data` refuses rates outside
[0, 1]. The floor's cap is bound second and never binds.

*The transfer indemnity's window* (H10, §9 item 8). L. 224-6 [R3] makes the 1 % nil
"à l'issue d'une période de cinq ans à compter du premier versement".
`transfer_indemnity_rate` charges while `plan_year(t) < 5`, policy months 0 to 47, which
`test_a_new_plan_carries_the_indemnity_for_four_projected_years` pins; the notes say both
"under five years old" and "under four completed years". Charging plan year 5 too lowers
eight points' `claims_transfer` by 1.66 to 3.19, the worked example's from 4,211.07 to
4,208.48. The splice months follow the window chosen, 47 and 48 or 59 and 60.

*Splice months:* each plan year valued in its anniversary month (the charge is month 0's),
at its start (the versement and the rebalancing are month 0's first event), the month after
and mid-year; either side of the glide path's steps; either side of the indemnity's end;
point 10 at 25 and 26, the floor's last bite, and point 9 at 35 and 36, the cover ceasing at
70; the last versement, and the last two months, a one-row frame settling at `t = 0`. The
prototype splice ran every month of every point in 523 s, so the full grid can be every
month, the core the months above. No Reference ships at zero. Variants: a fall in units
(`return_uc` −30 %: reverse switches at seven plan-year starts, the floor biting 143 of 144
months); the floor's cap binding; mortality's cap; the grid's and the exit table's clamps
(issue at 18, horizon 80); retirement at the annuity table's ends, 55 and 80. T5 pins the
commutation test from both sides.

*C:*
- To arrays: the grid `[profile, k]`, `k` 1 to 45 padded at 0, the clamp an int cell;
  mortality `[sex, age]` padded from 0 to 120; the exit table `[compartment, duration]`,
  two arrays, its last duration an int cell; the annuity factors `[sex, age]` padded from
  0, ages 55 to 80, the extents int cells by sex.
- Decoded (R6): `sex`, `compartment`, `allocation_profile`, `exit_form` (four) and
  `mort_basis`; `death_floor_flag` and `deduction_elected` to int64; `policy_id` a label.
  S checks texts and rules lazily, 11 raises in 8 cells, and `Data` nothing: an opening
  balance of −100 projects with every check passing.
- Codes, one inner width of 9: `BEF_NB` 0, `BEF_DECR` 1, `BEF_RELEASE` 2, `BEF_TRANSFER` 3,
  `AFT_DECR` 4, then the balances' `BEF_REBAL` 5, `BOM` 6, `BEF_CHARGE` 7 and `EOM` 8; kinds
  `DEATH`, `EARLY_RELEASE`, `TRANSFER` and `MATURITY` and `ALL`, a Neumaier loop (H7).
- Per-`t` pandas in five cells, nine `.loc` and four `.index.max()` a call; six powers,
  each base's domain refused, since C's `pow` gives NaN where Python gives a complex
  number, inflation with uslib M22's guard.
- Caches: `t` to 866, 744 months from issue at 18 [R4 L. 224-28] to a horizon of 80 [S1],
  `annuity_factor.csv`'s last age, plus 120 and 2. `proj_len()` refuses an issue below
  `issue_age_min` 18; a horizon above `retirement_age_max` 80 or off the annuity table by
  sex, where S raises `KeyError` at the horizon month; a cover ended by the valuation date;
  and each Reference off its domain.
- Never reached by a report: `av_at`, `deduction_elected`, `policy_id`, and the keys
  `pols_if_at(t, BEF_DECR)` and `av_pp_at(t, BEF_CHARGE)`.
- Depth: S's cold `net_cf(L − 1)` runs the euro support's chain, five cells a month and two
  more at each plan-year start: 1,992 deep on point 12's 384 months and 3,852 at the
  744-month cover; the count runs four a month, the floor three. E writes each support
  inline, one cell a month as `MYGA_US_SEC`'s `av_pp` does, the two meeting only at the
  switch: about 760 cells at 744 months, about 190 KiB at Term's 255 bytes a level, under
  256 KiB; C measures it on CI's Ubuntu leg first (K12). Cold reports read the horizon
  month first (`result_settlement()` 1,987 deep), so the runner and the sample sweep
  ascending first.

#### Record — M13, built 2026-12-31

Built in six commits: three rulings of the owner on `PER_FR_S`, each in a commit of its own
(`e20f25a`, `9195471`, `1be95bc`, below); the model copied with only `_name` changed
(`223465c`); the enhancement (`92f01d0`), the review's rework folded into it; and the Phase
1 fingerprint, frozen alone (`f7b7aaa`). One agent built it, injecting 190 faults. A second
reviewed it, with a simulation it wrote from the notes alone: 750 random plans, inflation
on, in force at any month or issued later, agree with both models to 5e-14, and the states
`PER_FR_S` reaches on 363 rows of its choosing restart `PER_FR_SEC` bit for bit. It found no
number that parts from the notes, and two rules of the published model that no contract it
cites has, which the second and the third ruling correct. Of its 56 faults 38 were caught;
of 1,505 changes of one node in the formulas the default run's rows see 1,413, and of the
other 92 it read each. Four findings more were of substance:
- *The opening base left out the benefits already paid.* A plan that had paid EUR 20,000 in,
  net, and 8,000 since out in an early release would have opened on a guarantee of 20,000.
  The page, and the docstrings, now take every benefit paid off it and put every transfer
  received in.
- *A plan that exists was refused:* one not yet in force with a base above its money, which
  a transfer received at a charge brings. The rule was the builder's own, and it went.
- *Two checks caught less than S's.* `check_pols_roll_fwd` no longer held the month's
  closing count, which `result_state` publishes, and nothing asked that a plan open with
  anybody, as S's `check_horizon` does by wanting a survivor. The first holds both now.
- *Four wrong models passed the full grid,* because two parameters coincide on every row:
  the euro money of a plan opened later lost, its base read as its money, and compartments 1
  and 2 on one transfer rate and one release rate. A variant and an exit table by
  compartment part them.

Two of its findings waited for the owner, and are the second and third ruling. It then
verified the rework, on the rebuilt history: every finding settled, no number wrong and no
formula to change. Of 23 faults more seven passed, a NaN lost at the new floor under a
support, a converted capital handed over by a thousandth, and sentences of the page held by
nothing, and each has a test now. Of 513 changes of one node in the nine cells the last two
rulings touch the default run's rows see 482, and the other 31 change nothing but one, which
S's own test holds. Four sentences the rework had written were not so, on where the floor
bites, what a monthly levy would show, the euro fund's own guarantee and the claims of an
overdrawn support; each was corrected in the commit it belongs to.

**Three rulings on `PER_FR_S`, by the owner, 2026-12-31.** Each corrects both models, and
the notes, the specification and the tests with them; §9 item 7 names them. The figures of
the three were checked against a third calculation, in plain Python and with nothing of
either model's code: the twelve points at four returns on units, three grids that empty a
support, and the 24 rows of the in-force table opened by the valuation date agree to
rounding.
- *A plan that closes during its plan year bears that year's management charge to date,* as
  the euro fund's contracts do since M11: one twelfth for each month begun since the
  anniversary, on the balances the plan closes on. Deaths, early releases and transfers fall
  by 0.32 %, on the worked example from EUR 13,087.42 to 13,045.36. No balance, premium,
  expense or settlement moves.
- *No charge comes off what the death guarantee guarantees.* The base was struck net of
  every management and switching charge, which none of the four covers read takes off:
  [S1]'s annex, which the model follows, guarantees the *versements* net of the charge on
  them, less the benefits paid, and names its management charges in its euro fund's
  guarantee, another clause. So the closing plan's charge comes off the account and not off
  what is guaranteed. As shipped one point's death claims move, point 10's, from 2,112.95 to
  2,115.02, its floor biting 30 months for 26, and the base's own column on every point.
  Where the units lose 5 % a year the claims of the twelve rise by 3.28 %, and point 12's by
  7.50 %.
- *A switch's charge takes no support below 0.* It falls on the support the switch leaves;
  where the glide path asks for none of that support, the switch had emptied it first, EUR
  −24 on a switch of 8,000, with every check true. The source now bears what it can and the
  support arrived at the rest, as [S1] invests the amount switched net of its charge. No
  shipped number moves. On [S1]'s own prudent ladder, which ends wholly in the euro support,
  every plan had met it in its last year.

**What exists now.**
- *`PER_FR_SEC` at stage `"E"`.* `Projection` holds 105 cells for S's 99: 57 have S's
  formula, 37 one of their own, `duration_ifo`, `age_init` and S's three opening amounts are
  gone, and eleven are new, `policy_count`, `age_at_entry`, `duration_mth_init`, `t_entry`,
  `is_active`, `pols_new_biz`, `result_pols`, `rounding_pp` and the three amounts under
  their own names. Each support, the base and the count run one cell a month.
- *The opening state* (D6), as the list above has it, and two rules for an extract. A
  balance is written with what has been charged since the last anniversary added back and
  what has run up before it taken off, so that the model charges each month once whatever
  calendar the contract charges on. The base is the *versements* net of loading and the
  transfers received, less the benefits paid, with no charge in it. The reviewer ran the
  four contracts' own calendars against the first, twelve opening months by seventy-one
  valuation months: 0.168 % of the balance apart at most, for 0.782 % as the records stand.
- *The refusals.* `Data` checks the model point table by fourteen rules and each assumption
  table by five, naming every point or line at fault; `proj_len()` the ages, a frame past
  744 months, a month the mortality table does not rate, a blank base under a guarantee in
  force, and the domain of its 21 References.
- *Inputs,* generated from PER's `SecSpec`: `model_point_table_sec.csv`, 25 rows, S's twelve
  as twins, twelve in force and one issued at 15 months. Searched, ignoring case, accents
  and punctuation, for the names `sources.md` cites: none.
- *`tests/test_per_assurance_fr_sec.py`,* in TD's, Euro's and ADE's forms: 86 functions, 582
  cases by default and 1,013 on the full grid. All twelve twins are held to S bit for bit,
  those in force too; the full grid splices every month of every point; every state S
  reaches is accepted as an extract carries it; the product is written out month by month,
  with 17 References and 4 tables changed in turn; and each of 14 reads of a clock, moved to
  the other one in the model's own formula, parts from S off the anniversary, where the
  twins cannot see it.
- *The rest*: `run_sec.py`, `model-sec.md`, the registry entry, the generated pages, frlib's
  `index.md`, and `per_assurance` in the `sec_fr` job.

**Departures and precisions.**
- *An exit bears the year's charge to date, and the base no charge,* by the rulings: the
  list above has neither.
- *The indemnity's window and the caps* were settled in M0: five plan years, and the bound
  second. The list above describes S before it.
- *A negative balance is refused.* No state S reaches has one any longer.
- *18 and 80 bind only plans opened from the valuation date on.* A plan in force is refused
  for no age it was opened at. The page names each plan that exists and is refused, and what
  lifts it.
- *A plan paid wholly in capital needs no annuity factor,* where S raises `KeyError`.
- *`check_pols_roll_fwd` holds the closing count and the count carried,* and
  `check_commutation_identity` the capital handed over too: S's passes a capital paid twice,
  commuted and converted, and is left as it is.
- *Each tolerance that scales is met in double,* as M4's third commit has it: in single
  precision a converted capital past 3.4e38 passed every check.
- *Residual floors are struck month by month:* a single one a point came within a factor of
  three of rounding on the 744-month variant.
- *Two rows for two compartments* also do not add on the EUR 110 test and the EUR 30 a year,
  beside the two amounts the list above names, and a block counts such a plan twice.
- *An instalment beside an annuity,* which [S2] offers, is refused as S refuses it: the
  extract writes 1, and no cash flow moves.

**Measured for K6 and K2.** On the fast cores of this machine the module's default run takes
250 s and 971 MiB, against V6's five minutes, and its full grid 706 s in four parts. A cold
`net_cf(143)` of point 1 runs 158 cells deep for S's 752, and at 744 months 758.

**The gate** is M4's (§6.2, *Record — M4*), taken on the tree that joins the two,
`PER_FR_S`'s own tests among the rest of frlib's suite. CI has still to run the three legs
of `sec_fr`.

**Carried into M14 and after.**
- *M14:* `t` to 865, 744 months, 120 and 1; the years to the horizon and the plan year both
  clamped at 45. The first and last age the mortality table rates by sex as two integers of
  `Data`, which `proj_len()` reads through pandas now. A blank base arrives as NaN and is
  still refused under a guarantee in force; a factor the table does not have is 0.0. `(1 +
  inflation_rate) ** (t / 12)` overflows inside its domain. Six of the seven checks and the
  total over the kinds are generators. The deepest cold call is `net_cf` at 744 months, 758
  cells.
- *UC and EC:* move each read of a clock in the model's own formula in turn, since no twin
  sees it; search the signs S's states take before writing a refusal; an identity that
  differences the opening state out cannot validate it; residual floors by month where an
  account grows; and read each contract's clause before a rule is cited to it, the
  guarantee's most of all.
- *EC:* `EC_FR_S` levies its yearly charges at the anniversary too, and an exit during the
  year bears none. Whether the first ruling reaches it is the owner's to say before that
  model is copied.
- *M19:* no check of ADE or Euro, S or SEC, sees a policy opened with nobody.

### 6.9 Rente viagère immédiate — `Rente_FR_SEC` (E: M, C: M)

*Today:* the policy clock from the effective date, the first civil month of service,
`duration_mth(t) = t`, new business only: `pols_if_init` is a constant weight, 1.0 on all
eleven points. `proj_len() = max(12 × (120 − youngest entry age), guarantee_mths())`, 600 to
708 months. Every point opens at `t_first = 0`, and all nine checks hold on all eleven.
Income is `A(t) = A0 R(t) Π(t)`, `A0 = C ρ κ` derived, κ from the [S6] table or the tariff
table. 40 of the 82 `Projection` cells share a name with both `PA_UK_SEC` and
`SPIA_US_SEC`: SPIA's chassis, with no value protection, ratchet, overlap gate, far read or
improvement factor. Restated at months 9 and 26 on eight points, exactly three chains cross
the month, `lives_if` on the table basis, `revalo_factor` with `cal_year_index(t − 1)`, and
`cum_annuity_pp`, and one check's sum.

*E — the opening state* (D6), at the start of month 0, before any month-0 event:
- `lives_if_init_1` and `lives_if_init_2`, SPIA's: 1 or 0 on a record, so that a réversion
  in payment is (0, 1) and a predeceased reversionary (1, 0); on a splice, S's
  `lives_if(d, i)`.
- `revalo_factor_init`, the index the month before the valuation date carried: the uplifts
  credited at past 31 Decembers, each a discretionary declared rate. History, which S
  rebuilds from today's flat `revalo_rate` and its pro rata (K14). `Data` holds it to
  exactly 1 before the first 31 December, and to 1 or more after, the zero floor.
- `cum_annuity_all_init`, S's `cum_annuity_pp(d − 1, "ALL")`, the payments to date that
  `result_pols()` publishes.
- `cum_annuity_pp_init`, S's `cum_annuity_pp(d − 1, "ANNUITANT")`: the as-if-alive
  instalments to date, which followed the revalorisation actually credited, so that no loop
  on today's rate re-derives them, PA's RPI-linked case.
- The scenario death months stay policy months, each life's status checked against them.

The rest follows from `duration_mth` and static data: the guarantee left, the palier step,
the months since a payment, the 31 Decembers to come and the first one's pro rata, the ages,
and `A0`. S's `annual_income_init()`, A0, becomes `annual_income_first()`, as PA's and
SPIA's did. No companion, no vector state.

*E — rebase* (R1a), about 30 sites in 24 cells: tests of `t` against the contract in
`duration_mth`, `cal_year_index`, `calendar_year`, `civil_month`, `palier_factor`,
`is_payment_mth`, `mths_since_payment`, `certain_floor`, the scenario step and the frame;
bases at `t == 0` in `lives_if`, `cum_annuity_pp` and `revalo_factor`, which move to
`t_entry()` on the opening state, `revalo_factor` re-keyed by the 31-December count,
SPIA's `annual_income(y)` form (R2). A policy month passed as `t` (H11):
`tariff_lives(t, table_sex)` reads `age(t − 1, 1)` with a pricing month counted from
conversion. Silent on twins; read 60 months on, point 4's κ moves from 0.982002 to
0.965016 and A0 from 6,481.21 to 6,369.11, and on a future row it raises `KeyError` below
50. The tariff keeps its own clock, `age_at_entry(1) + (t − 1) // 12`. The checks each
become a rebuild from `t_entry()` over the opening state, and `pols_if_init()`, weighting
`annuity_payments`, `claims` and `pols_if`, becomes `pols_if_at(t, BEF_DECR)`. No premium,
acquisition, commission or `t − 12`. Before issue S is silently wrong (`certain_floor` 1,
`lives_if` 1), and only `mort_rate_at_age` raises, below 50: `is_active(t)` guards each.

*E — inputs, counts and caps.* `revalo_rate` is a flat Reference, the rate declared from
the valuation date on. Expense inflation, `(1 + π)^k(t)` with `k` the 31 Decembers since the
effective date, moves onto `t` as `(1 + π)^(calendar_year(t) − calendar_year(0))`, the 31
Decembers since each point's valuation month (V10), S's `k(t)` on new business. The
paliers, the guarantee, the payment months, the revalorisation's calendar and pro rata, and
the ages stay on the policy clock. The generational table, keyed by sex, *millésime* and
attained age, is dated by the calendar through the birth year, so it stays on the policy
clock, as SPIA's improvement did (D7); the splice neutralizes inflation alone. The count is
SPIA's, as `PA_UK_SEC` took it: `stop_mth()`, `t_entry()`, `is_active(t)` on every cell,
`BEF_NB` a closed form, the count never decremented. `pols_if` is the closing obligation
measure, 0.99961 at `t = 0` on points 2, 7 and 11, so the registry marks the model
`closing_pols_if` (V5). No mortality rate is capped, and the `mix` blend
`θ q_M + (1 − θ) q_F` leaves θ unchecked (H6): at θ = −2, point 9's survival exceeds 1 at
278 time points, every check passing, and a table rate above 1 makes survival complex. SEC
refuses θ and table rates outside [0, 1] rather than cap a pure lookup. `revalo_rate` and π
are both 1.5 %, so a formula reading one for the other passes every shipped point: a core
row parts them, as uklib's PA template asks.

*Splice months:* 1, 2, 3 (quarterly arrears) and 0, 1 (in advance); the first January step,
at months 8 to 10, 2 to 4, 5 to 7 and 11 to 13 on points whose effective months differ, and
the second, 20 and 21, each also under a revalorisation of −2 % and with a K14 index; 25, 26
and 27 around the scenario death; the paliers, 59 to 61 and 119 to 121; 179 and 180, the
guarantee's end; 659 to 661, where point 2's annuitant reaches ω and the réversion opens;
527 and 528, point 9's older reversionary at ω; each frame's last. States owing nothing are
refused, as SPIA's are. Variants: semi-annual and annual, in arrears and in advance;
quarterly in advance; a réversion paid quarterly; the reversionary dying first; a `mix`
reversionary; a réversion in payment and a guarantee with the annuitant dead, as records; a
guarantee at a non-zero rate; `effective_month` 12; three-level schemes.

*C:*
- Tables: `mort_table`, keyed by sex, birth year 1940–1980 and age 50–120, becomes
  `[schedule, age]`, a schedule per sex and *millésime*, 82 × 121, padded from age 0, read
  through one age reader per life. The birth year must not be a cache key:
  `mort_rate_at_age(table_sex, gen, x)` would size a C cache about 2,000 wide by
  *millésime* for 1,080 keys used. The reversion table's per-point pandas band filter
  becomes a `Data` vector, refused by point where an elected réversion matches no single
  row.
- Decoded: the two sexes (M, F, mix) to schedules and a mix flag; `palier_scheme` to its
  step factors, ending `palier_factor`'s tuple and `len`; `payment_timing` to `is_arrears`;
  `mort_basis` to `is_scenario`; the blank réversion columns and death months to a value, a
  flag and a −1 sentinel (R8). The four label accessors stay reporting cells, `sex(life)`
  through `"reporting_columns"`.
- Codes: `BEF_NB` 0 and `BEF_DECR` 1; one kind family, `PRORATA`, `ANNUITANT` and `ALL`, for
  `claims` and `cum_annuity_pp` (`0.0 + claims(t, PRORATA)` equals S's one-kind `sum` bit
  for bit in all 7,200 committed months); the table sex, `M`, `F` and `MIX` (R9).
- Loops: the generators of `annuity_factor` (up to 840 terms), `certain_excess_years` (up
  to 300), `claims(t, None)` and `check_cum_annuity_roll_fwd_resid`.
- Caches, under the product's entry ages of 50 to 85: `t` 962 (12 × 70 + 120 + 2);
  `(t, life)` 962 × 3; `tariff_lives` 841 × 3, on the conversion clock with no horizon; the
  age readers 120 × 3; the 31-December count 71.
- Bounds S does not enforce: age 10 projects 1,320 months on the scenario basis, every check
  passing but one; a 50-year guarantee projects; a palier with either option projects, every
  check passing, and with a réversion its step reaches the réversion stream (δ × A0 × R ×
  2.0 at month 81, against the notes' pitfall 14); an `omega_age` of 120.0 raises a
  `TypeError` in `result_cf`. `proj_len()` refuses, through lower-case References,
  `issue_age_min` 50 and `issue_age_max` 85 on both lives; a guarantee above 25 years or off
  the 5-year grid; both option pairs; `omega_age` whole and within the table; θ in [0, 1];
  and SPIA's two, past the stop and owing nothing. `Data` refuses S's truncations: an age of
  65.7 read as 65, 15.9 guarantee years as 15, a death month of 25.5 as 25, and −5 as a life
  that never dies.
- Never reached by a report: `civil_month`, `policy_year`, `taux_rente_own_table`,
  `unisex_gap`, and `annuity_factor` and `tariff_lives` at `M` and `mix`.
- Depth: every chain is one cell a month. A cold `net_cf` in the last month runs 718 on
  point 2 (708 `lives_if` plus 10), and at the product's longest cover, age 50, 850. In SEC
  the year-keyed revalorisation leaves `lives_if` and `cum_annuity_pp` as the frame-long
  chains back to `t_entry()`: about 852 cells, issued now or 120 months on. On compiled
  Term's and PA's bytes a level that is about 150 to 220 KiB, under the 256 KiB rule with
  little margin: the C step measures it first, and blocks both by policy year if over, as
  it must from age 0 (about 1,452 cells).

---

## 7. Order and milestones

**The template first.** TD goes through both of its steps before any other product starts
(M1, M2). It has BasicTerm_SE's frame, one cohort, one count, and the frlib monthly-grid
idioms every model must rebase: annual terms read by `duration`, a `12 × duration(t)` read,
a `t − 12` look-back, a policy-year equivalence, and a cohort past the frame. Its C is
small. It has no account value, ledger, vector state, economic path or companion, so the
épargne stream takes a template of its own, Euro, first in its stream.

**Then two streams,** one product at a time in each, each product E then C (V2):

- **Prévoyance and payout:** ADE → Obsèques → Rente → Dep (M3–M10). ADE is on TD's chassis
  and brings the cohort companion at a width of 36 before Dep needs one; Obsèques brings the
  second count strand and the first chain blocked by year; Rente stands on SPIA's chassis,
  as PA did; Dep, the largest and least certain (K17), goes last.
- **Épargne and retraite:** Euro → PER → UC → EC (M11–M18). Euro is the participating
  chassis and settles the calendar and the vintage companion; PER, already on the valuation
  clock, is the smallest E; UC brings the re-based path and nine coupled chains; EC, the
  largest S model, with two economic companions, goes last.

**Landing** is uklib's (§7 there). A product adds what it needs to the shared files
(`fr_sec_support.py`, `fr_registry.py`, `conftest.py`, the two conventions suites, frlib's
`index.md`, the workflow) where it belongs, and reformats nothing already there. Each step
is rebased onto the branch as it stands, and the gate is run on the rebased tree before the
step is pushed.

**How each step is built** is V9's: a builder and a reviewer, the rework and its
verification. Each step's record is appended to its product's note: what exists now, the
departures and precisions, what was measured (K6) and the faults injected.

| # | Milestone | Content | Gate |
|---|---|---|---|
| M0 | Phase 0 | §3: tools, registry, harness and its check, conventions, configuration, CI; the S-side items of §9 items 7, 8 and 12 | every S model of every library green, unchanged but for item 0; uslib's and uklib's SEC modules and `--check` tools unchanged; the two checks; doccheck zero; a dispatched run green, `cython_fr`'s `toolchain` legs among it |
| M1 | TD E | §4, §5; `TD_FR_SEC` at stage `"E"`; the fingerprint frozen after | T1–T6 and the conventions green; frlib's suite; doccheck zero; `gen_sec_points.py --check`; `sec_fr`'s TD legs green |
| M2 | TD C | stage `"EC"`, `sample_sec.py`, `spec_sec.py`, the compile tests, TD's `cython_fr` shard | C1–C5 green on Windows and Linux; C6 in `model-sec.md`; `gen_sec_fingerprint.py --check` |
| M3, M4 | ADE E, C | as M1, M2; the cohort companion, and at C the `[t, 37]` cohorts | as M1, M2 |
| M5, M6 | Obsèques E, C | as M1, M2; at C the chains blocked by policy year | as M1, M2 |
| M7, M8 | Rente E, C | as M1, M2; the stack measured first at C | as M1, M2 |
| M9, M10 | Dep E, C | as M1, M2; the pooled ledgers and the cohort companion; `math` admitted at C | as M1, M2 |
| M11, M12 | Euro E, C | as M1, M2; the vintage companion and the re-based path | as M1, M2 |
| M13, M14 | PER E, C | as M1, M2 | as M1, M2 |
| M15, M16 | UC E, C | as M1, M2; the path companion; at C the chains blocked by policy year | as M1, M2 |
| M17, M18 | EC E, C | as M1, M2; the two step-filled companions | as M1, M2 |
| M19 | Close | frlib's `index.md` speed table, the README and MERGE lines; the matrix measured (K6); the carried items settled | a dispatched run green over every job |

M1 and M2 run alone. M3–M10 and M11–M18 run as the two streams, each step one of at most two
heavy runs on the machine at once (K19). This machine compiles with MSVC, so a C step's gate
met here is met on Windows, and the milestone stays open until `cython_fr` has run its
tests on Linux, under gcc, whose stack has run two to four times this machine's (uklib's
K12).

---

## 8. Risks

uslib's K1–K9 and uklib's K10–K14 hold as written. K1 (modelx-cython 0.1.0, pinned), K2
(memory), K3 (knife edges), K7 (tests that need modelx) and K8 (packaging) need nothing new.
The tests that need modelx are many here too: every frlib S module reassigns References
after a call, swaps `Data`'s file References and expects `FormulaError`. They stay in C1,
and every SEC test sets its References on a model just read (K7). What frlib changes or
adds:

- **K4 — Future new business.** Euro's is issued on a 1 January alone (V10). EC's and UC's
  paths need re-based copies for future rows, which their companions carry, and Euro's
  annual path its own. Rente's future rows are annuities commencing later. D4's fallback, a
  horizon of 0 with its own message, stands for any product where future new business
  proves disproportionate.
- **K5 — Wide interfaces.** TD opens on seven columns, Obsèques on seven, Dep on seven and
  a cohort companion, Euro on six and a vintage companion, UC on eight and a path
  companion. Each is documented in `model-sec.md` with the instant it is measured at, and
  an extract carrying every amount to the cent is read (D6).
- **K6 — CI time and concurrency.** uklib's close was 111 jobs. V7 adds 27 legs to `sec_fr`
  (nine modules on three systems) and 20 to `cython_fr` (ten shards on two): 158 jobs at the
  close, against a concurrency limit that queues the rest. Each step records its module's
  default and full-grid times against V6's five minutes, and its legs' times in CI. What
  queues longest is macOS. A full run asks it for about 640 machine-minutes, four `test`
  legs of 83 and 51 core legs of about 6, and runs 88 to 91 had 0.8 to 1.7 machines at once
  on average, which GitHub puts down to its own capacity. It gives a job up after some four
  to six hours, so each run completed since 2026-12-25 has lost 5 to 33 of its 42 to 55
  macOS jobs, where none was lost through 2026-12-20. Such a run ends red with no test
  failed, so what a gate asks for is read job by job.
- **K10 — Three harnesses drift.** V3's check holds both copies to uslib's. What it cannot
  stop is a fix one library needs and the others do not; such a divergence is listed in
  the tool, per copy, with its reason, and reviewed like code.
- **K12 — The stack on CI's Ubuntu runner.** Term_UK_SEC's cold call needed two to four
  times this machine's stack there. frlib's long chains (H5) are measured on CI's Ubuntu
  leg as well as here before each is settled.
- **K14 — History the splice cannot see** (H3). Each history column gets a K14 test.
- **K15 — The calendar** (V10). `Euro_FR_SEC` projects a block valued at a 31 December
  close and nothing else, so an extract valued at 30 June cannot be projected. The fallback
  is a valuation-month Reference with year-to-date state, which waits on the notes
  specifying the partial year first.
- **K16 — The PPB's eight years.** The vintage companion is held to `ppb_pp_init` to a
  cent, each vintage 0 or more within a cent, S's own `check_ppb_clock` its guard; T2 takes
  an absolute floor on the PPB cells for S's dust of 2.2e-11.
- **K17 — Dep's cohorts.** Pooled at E (§9 item 11). If pooling meets a case S's
  representation reaches and the pooled one cannot, C carries four `[962][842]` caches,
  about 26 MB a compiled point against IP's 5.6 MB.
- **K18 — Chains past the stack's margin** (H5). Obsèques', UC's and possibly Rente's
  compiled chains are blocked by policy year at C, in uklib M10's form, measured first.
- **K19 — The machine.** This plan runs on the owner's Windows PC: MSVC 14.37 and the 1 MiB
  main-thread stack here, gcc only in CI. Three heavy pytest runs at once made Windows fail
  to start child processes (0xC0000142), so at most two run at once, which bounds the two
  streams; long paths are off, so scratch paths stay short; and the Tests workflow runs
  only when the owner dispatches it, each time.
  M11's gate ran four at once, two that start builds and many processes and two of one
  process each, and none failed so: over an hour of runs in 18 minutes.
- **K20 — Cost.** The nine surveys took 4.9M subagent tokens, 0.52 to 0.61M each. uslib's
  single-reviewer compile steps cost 3.2 to 3.4M each, and a large one 4 to 5M; at that
  rate the eighteen product steps, M0 and the close come to roughly 50 to 70M.
- **K21 — S changes move goldens.** An S-side fix the owner confirms (§9 item 8) moves
  S's worked example in its own commit, before the SEC model's fingerprint is frozen, as
  uklib's waiver fix was made before Term's refreeze.

---

## 9. Decisions to confirm

Each has a recommendation. The two earlier plans settled most of these questions for their
libraries, and where an item adopts their answer it says so.

1. **Sequence (V2).** Each product E then C, back to back; TD first through both steps as
   the template; then two streams, Euro first in the épargne stream as its template (§7).
   *Recommended.*
2. **The harness (V3).** A third copy, `fr_sec_support.py`, held to uslib's by
   `tools/check_sec_harness.py`, which checks both copies. *Recommended*, as uklib's U3.
3. **Future new business (D4).** On all nine, with a horizon of 120 months and D4's
   per-product fallback; Euro's issued on a 1 January alone (V10). *Recommended.*
4. **The clocks of inputs (D7).**
   - Expense inflation moves to the valuation clock on the five products that inflate from
     issue: TD, ADE, Obsèques and Dep by `t // 12`, and Rente by the 31 Decembers since
     the valuation month. Euro's and PER's already run on it.
   - EC's return path and TEC curve, and UC's unit-price path, move to `t` as monthly
     step-filled companions re-based per row, FIA's and VA's form, UC's twelve months
     before `t = 0` held in the path.
   - Obsèques' mortality improvement moves to `t // 12`, as WOL's did, and its
     survivorship check compounds each split year at its own rates.
   - TD's tariff drift and the three revalorisations stay flat References, stepped at the
     policy anniversaries or 31 Decembers from the valuation date, the steps already given
     carried as opening state (item 6).
   - Rente's generational table, dated by the calendar through the birth year, stays on
     the policy clock, as SPIA's improvement did.

   *Recommended.*
5. **The calendar (V10).** Euro keeps S's 31 December close as its valuation date and
   refuses future issue off 1 January; Rente keeps its per-point calendar; PER its
   rebalancing at the plan year's start; and no model takes a block valuation date as a
   Reference. *Recommended.*
6. **History as opening state** (H3, K14). Every column §6 lists, each with a K14 test, so
   that a real extract's amounts in force are projected, rather than recomputed from issue
   at today's References as S does. *Recommended*, as uklib's §9 item 5.
7. **S-side fixes, in M0, in commits of their own** (H6, H8, H10):
   - every frlib S model's caps on mortality and morbidity put their bound second,
     `min(q, 1.0)`;
   - S's uncapped rates of those kinds (TD's PTIA and `q_d + q_p`, ADE's PTIA and
     inception, PER's flat rate) are capped wherever that changes no shipped number, each
     change shown by a test of every cached value, bit for bit;
   - `tests/test_mortality_caps_fr.py`, uklib's test, on frlib's models;
   - lapse, surrender and exit bounds keep S's order;
   - each product module's CSV-set test takes uslib's subset form, and each test that
     writes a CSV into a product folder writes it beside a copy instead;
   - EC's *rente viagère* refusal and Euro's *avance* refusal are wired where S's own
     pages say they are made, which moves no shipped number.

   The other S defects (H10) are fixed in the SEC models only. *Recommended*, as uklib's
   §9 item 6. Five more were fixed in S as well, by the owner's rulings. Of 2026-12-23, the
   floor under `Euro_FR_S`'s *taux servi* on the *garantie nette*, and the year's charge on
   a contract that closes during it (§6.5's record); and of 2026-12-31, on `PER_FR_S`, that
   charge on a plan that closes during its plan year, no charge off the amount the *garantie
   plancher* guarantees, and no support taken below 0 by a switch's charge (§6.8's record).
8. **PER's transfer indemnity window** (H10, §6.8). Fix `PER_FR_S` to charge the 1 %
   through five years from the first versement, as L. 224-6 sets, in a commit of its own
   in M0, with its notes and tests: eight points' transfer claims fall by 1.66 to 3.19, the
   worked example's from 4,211.07 to 4,208.48. Or leave S's 48 months, which
   `PER_FR_SEC` inherits and its `model-sec.md` records. *Recommended: the fix*, as the
   owner had `Term_UK_S`'s waiver base fixed.
9. **The build tool's copies** (V4). A step of the `test` job holds the three libraries'
   `build_sec_cy.py` to one file, byte for byte, under CLAUDE.md's rule for libraries that
   must stay in step. *Recommended.*
10. **Test depth and CI** (V6, V7). The settled forms from each product's first commit, a
    core by default and the full grid under `FRLIB_SEC_FULL=1`; two new jobs, `sec_fr` and
    `cython_fr`. *Recommended*, as uklib's §9 items 7 and 8.
11. **The products' own representations**, each its note's recommendation (§6):
    - *TD:* the drift steps at policy anniversaries from month 0, carried by
      `tariff_factor_init`; a card changed at the valuation date applies from the next
      renewal, through `prem_pp_init`; S's expiring cohort at `pols_if(proj_len())` stays;
      `level_premium` is required on a `constante` point in force.
    - *ADE:* the cohorts restructured at C as `[t, 37]`, E merging S's two-cell list chain;
      the in-claim twins on the generator's clock with the loan restated; a loan near a rate
      of 0 summed instalment by instalment below 0.0001 a month (as built; the limit at `1 +
      i == 1` first proposed here leaves the closed form 47 % out just above it); a loan
      past 420 months, and one outliving its death cover, refused.
    - *Obsèques:* S's surrender value on the capital at issue and its per-point
      revalorisation rate kept; `omega_age_max` 113.
    - *Dep:* the dependent ledgers pooled past the franchise at E, the companion keeping
      IP's claims-extract shape and folded at `t_entry()`, T1 exempting S's cohort tuples;
      `math.exp` and `math.log` admitted by cell through `"python_calls"`, the calibration
      cells through `"engine"`.
    - *Euro:* the PPB vintages as a companion keyed `(point_id, age)`, IUL's ladder shape,
      rather than eight columns; the frame `12 × proj_years` from the valuation date, its
      `t` cache 482; the PB ledger carried, as WP's cumulants were; T2's absolute floor on
      the PPB cells.
    - *UC:* S's horizon column kept, refused past ω and past the path; one code, 1, for
      `BEF_DECR` in both timing families; a point in force with its account at or below a
      cent refused, since the contract ends the floor at total surrender.
    - *EC:* `premium_regular_years` counted from issue, a recorded departure no twin
      exercises.
    - *PER:* a point not yet in force keeps S's opening balances as its money at
      adhesion, exempt from `Data`'s no-opening-state check; `result_cf_annual` keyed by
      projection year, and `result_state_annual` by the plan years starting on the frame.
    - *Rente:* issue ages refused below the product's 50, so that `t` is 962; a
      31 December uplift falling at month 0 is the projection's first event, at today's
      rate; a palier with a réversion or with *annuités garanties* refused; θ and table
      rates refused outside [0, 1] rather than capped; `cum_annuity_pp_init` carried.

    *Recommended*, each.
12. **The docstrings' carriers** (H9). In M0, a commit of its own rewrites the three S
    models' docstrings to cite each carrier by its `[S#]` tag, as jplib's and krlib's
    `sources.md` say a docstring does, and Euro's test of one phrase with them, so that the
    SEC copies inherit tagged citations. It moves no number. *Recommended*, as uklib's M0
    renamed WP's chassis key; or the SEC copies alone are rewritten, S left as it is.
13. **Process (V9).** One builder and one reviewer a step, with the rework and its
    verification, as uklib's; K20's cost. *Recommended*; a lighter review on the products
    after each stream's first is the alternative, at the owner's choice.
