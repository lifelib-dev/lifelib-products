### Record — M0 item 0, the S-side items, done 2026-12-20

Built as §3 item 0 lists it, with the count (§9 item 14), in five commits on
`worktree-agent-abfc7dece21e5e1fc`, on `d9dbec8`, the tip of M0's items 1 to 6 as they
landed (the hashes `09beb37` to `d9dbec8`). The worktree's branch started at `85a929a`,
before the plan, and was fast-forwarded to `d9dbec8` (*Departures*). Nothing was pushed;
the main checkout and the plan were not edited. One agent built the five commits and
injected faults into scratch copies: 209 in all, each failing the test meant to catch
it, two of them (an int bound that gives the float all the same) by the static caps test
alone, beside six controls that pass and three names put back that the names search, not a
test, holds (*Faults*). The gate is the final tree's, `c9c35b4` (*Measured*).

| Item | Commit |
|---|---|
| 0a, the caps in six models | `004b9ed` |
| 0a, `test_mortality_caps_kr.py` | `4a94529` |
| 0b, the CSV-set tests and the swap tables | `e2fb6a3` |
| 0c, Medical's `policy_id`, the option names, two notes corrected | `fe98ed5` |
| 0d, the count | `c9c35b4` |

**What exists now.**
- *The caps, bound second* (`004b9ed`). The 28 caps the analyses list, and no other, now
  write `min(x, bound)`: each a `min` with nothing between the capped product and the cap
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

  Medical_KR_S, VA_KR_S, Immediate_KR_S and Child_KR_S write no cap (§1 I5). Every bound
  was the float 1.0, 0.999999 or a float already, so no int became a float. Left in S's
  order, each for its reason, as jplib's item 0 left them:
  - the floors `max(0.0, x)` and `max(bound, x)`, in every model;
  - CI's waiting-period clamp `min(1.0, max(0.0, ...))`, whose NaN is lost at the floor,
    bound first, whichever order the cap takes, and whose bounds are literals;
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
- *`test_mortality_caps_kr.py`* (`4a94529`): jplib's test on krlib's models, 73 tests in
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
- *The CSV-set tests* (`e2fb6a3`). WholeLife's, CI's, Pension's, VA's, Cancer's and Child's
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
- *Ids, names and prose* (`fe98ed5`).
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
  - LTC_KR_S: `prog_rate_cap` binds on two shipped points, 4 (`g5`) in every month before
    its maturity row, months 0 to 479, and 9 (`g4`) in months 492 to 539, at 만나이 86 to
    89; the technical notes (step 4), `model.md`'s standardization table and the S test's
    comment said none.
  - CI_KR_S: krlib's `index.md` carried the post-CI cohort by the policy year it
    accelerated in, now by the month-end its acceleration was paid at, as S keys it and
    its module docstring says; `resid_db_total_pp`'s docstring and the technical notes
    (twice) put the cohort loop's window at a year or two, where it is one unbroken window
    of 67 to 271 months on every shipped point, 133 on the anchor (months 78 to 210).
- *The count* (`c9c35b4`).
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
  models found the 28 and no other cap of their form; no cap is written another way
  (`clip`, `np.minimum`, a conditional).
- *Two caps inside a floor, turned* (decision for the orchestrator). WholeLife's
  `loan_draw` and LTC's `dem_inc_rate_at` lose a NaN in either order, at the cap bound
  first, at the floor bound second, the shape of jplib's IncomeTerm living-needs payout,
  which jplib's item 0 left in S's order (its finding 5). Built as the plan and the brief
  list them, bound second: §6.2 and §6.6 write those floors so that a NaN reaches a check
  in SEC, which a cap left bound first would defeat. Their cases hold the floor's 0.0 to its
  sign, and the int bound at `loan_draw` gives the float `room` all the same.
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
  of a commit: `d9dbec8` (base), `004b9ed` (0a), `fe98ed5` (0c), `c9c35b4` (0d, final).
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
tree, `c9c35b4`, with the same result (`final_0a.txt` to `final_0d.txt`).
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
