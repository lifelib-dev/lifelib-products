# Brief: build krlib's M0 item 0, the S-side items

You build item 0 of `KRLIB-SEC-PLAN.md` §3 for `/home/user/lifelib-products`: the changes to
krlib's ten **S models** that must land before any SEC model is copied from them, so that
every SEC copy inherits them. **Every number stays bit for bit**, which you prove by sweeps.
You work in a **git worktree of your own**; commit there, never push.

## Read

1. `CLAUDE.md`; `KRLIB-SEC-PLAN.md` §0, §2, §3 (item 0), §9 (items 5 and 14), and the ten
   per-product analyses in `/tmp/claude-0/s/320316467262/scratchpad/analysis/<slug>.md`
   (each ends with *For the orchestrator*, whose **M0 item-0 list** is your work list for
   that product; verify each against the code yourself — the analyst may have missed a site).
2. The precedent, which you follow closely: `JPLIB-SEC-PLAN.md` §3 item 0 (lines 343–355),
   *Record — M0 item 0* (lines 818–1110: what was built, the departures, the sweeps, the
   152 faults and the review's seven findings and rework — **build to the reworked state**),
   and §6's introduction on what item 0 changed (1616–1628). jplib's test
   `lifelib/libraries/jplib/tests/test_mortality_caps_jp.py` is the template of yours.

## What to build, each in a commit of its own

- **0a, the caps, bound second.** Every cap in the ten S models written bound first with
  nothing between the capped product and the cap to read a NaN first — `min(1.0, q)`,
  `min(1.0, a * b)` — becomes `min(q, 1.0)`: mortality, morbidity, incidence and lapse caps,
  and the other bound-first caps of the same form the analyses name. Keep S's order, as
  jplib's item 0 did and its record explains, for floors (`max(bound, x)`), clamps
  `min(cap, max(floor, ...))`, mins on integer ages, terms and years, and mins already
  value-first; record each site left and why. A bound that is not a literal and goes
  second loses a NaN in the bound: say so for each (the SEC model refuses it). Show every
  change is bit for bit by a **sweep**: a scratch script (keep it in the scratchpad) that
  runs every shipped point through every zero-parameter `result_*`, `check_*` and other
  cell and dumps every cached value of every cell of every space by type and `float.hex`,
  run before and after, and compared; and variants that take each changed cap past its
  bound and below it (`reach`), so each site is shown to be reached.
  Then `tests/test_mortality_caps_kr.py`: jplib's test on krlib's models — one case per
  changed cap, each read fresh, fed a NaN then 1e6 through a Reference or a column of a copy
  of a table in `tmp_path` named by the `Data` filename Reference; every read the float NaN,
  then the bound; `BACKGROUND`/`PREMISES` as needed; every registered S model must have a
  case (`is_sec` excludes SEC models).
- **0b, the CSV-set tests and the swap tables.** Each product module's test that pins the
  exact set of CSVs beside the model (`test_inputs_live_beside_the_model…`) asserts the
  subset form instead: the S model's CSVs are a subset of those beside it, so that SEC files
  can sit there. A test that writes a table beside the **shipped** model (a `*_doubled.csv`,
  a rewritten `model_point_table.csv`, …) writes it beside a copy of the product in
  `tmp_path` instead, the model read from there, its `input_dir()` asserted to be the
  copy's. Keep every assertion's strength otherwise.
- **0c, ids and names.** `Medical_KR_S`'s model point table has no `policy_id` column, which
  the harness's generator requires (`build_sec_table` refuses a table without one): add
  `policy_id` as the second column, ids in the library's form (`KR-MED-0001` …), a label no
  formula reads, the technical notes' and `model.md`'s model point tables naming it; and any
  company or product name an analysis or your own search finds in an input file, renamed by
  design (CLAUDE.md). Run `python /tmp/claude-0/s/320316467262/scratchpad/bin/names_search.py
  lifelib/libraries/krlib/products/<slug>` on each product (it draws the terms from
  `sources.md` and reports each hit; "no hits" on all ten at the base) and record the counts.
- **0d, the count.** Each S model point table carries `pols_if_init`, 1.0 on every point:
  the seven tables without it gain the column (last, or before a trailing `note`/`label`
  column as jplib's Term did), and each S model's `pols_if_init()` reads
  `float(model_point()["pols_if_init"])` — `Cancer_KR_S`'s times `(1.0 - void_prob())` as it
  does now; `CI_KR_S`, `Immediate_KR_S` and `VA_KR_S` read it already. Each technical
  note's model point table and each `model.md` inputs table names the column; regenerate the
  autodoc pages if a docstring changes (`python tools/gen_scaffolding.py
  lifelib/libraries/krlib`). Each product module gains
  `test_the_count_in_force_at_issue_is_the_model_point_column` in the form jplib's review
  settled (finding 1 of *Record — M0 item 0*): the shipped column is the float 1.0 on every
  point and `pols_if_init()` with it; a copy counting 2.0 on point 1 and 0.5 on point 2, on
  which every column of `result_cf()` and the count columns of the count report are exactly
  the count times the shipped point's, the other columns exactly the shipped point's, and
  every `check_*` holds; a place S still counts one policy issued (a selective-lapse ratio
  read against a reference count of 1, an acquisition charged once) is named in the test,
  held not to scale, and recorded under *Carried*.
  `tests/test_sec_support_kr.py` (M0's harness tests) then generates from `Term_KR_S` as it
  ships, through its `s_model` fixture as jplib's do, its counted copy (`_counted`, if M0
  needed one) dropped, and holds the generator's refusal on a copy with the column dropped.

## Gate, on your final tree (one heavy run at a time, timed with
`python /tmp/claude-0/s/320316467262/scratchpad/bin/timed.py <command>`)

- the sweeps: 0 values differing on every shipped point, but the renamed strings and the
  new column, each named;
- krlib's suite (`python -m pytest lifelib/libraries/krlib/tests -q`; it peaked at 7.75 GiB
  before M0, so check `free -g` for ≥ 9 GB available, or run it module by module), all
  passing; `test_mortality_caps_kr.py` alone; each product module alone;
- `python tools/check_sec_harness.py` exit 0; `python tools/doccheck.py` zero;
  `python tools/gen_scaffolding.py lifelib/libraries/krlib --dry-run` 0 files;
- the names search on all ten products.

## Faults, commits, record

Inject faults into scratch copies, one at a time, never committed, as jplib's item 0 did
(152): each changed cap put bound first, removed, bounded by the int 1, a factor left
outside; a model registered without a case; a case dropped; each background removed; an S
CSV removed from each directory with the exact set put back; each swap test reading the
shipped model or writing beside it; each `pols_if_init()` returning a literal; each chain's
base writing the literal 1.0; a table shipped without its column. A fault that passes every
test means a test is missing: add it and record it.

Commit messages in the repository's style (`krlib S models: …`, `test_mortality_caps_kr: …`,
`Medical_KR_S: …`), each ending with exactly:

```
Co-Authored-By: <the attribution line the session gives>
Claude-Session: https://claude.ai/code/session_01Namo1LmmTirkzZd7v1WDgp
```

Do **not** edit `KRLIB-SEC-PLAN.md`. Write your record to
`/tmp/claude-0/s/320316467262/scratchpad/records/M0-item0.md` in the form of jplib's
*Record — M0 item 0* (commits table, *What exists now*, *Departures and precisions*,
*Measured*, *Faults*, *Carried into M1 and after*). Reply with your worktree path and branch,
the commits, the gate, the fault tally and any decision you need, with your recommendation.
Use they/them for any person you refer to. The machine has 4 CPUs and 15 GB shared with other
agents: one heavy process at a time.

## The work list the analyses give (verify each site yourself; line numbers are of the base)

KRLIB-SEC-PLAN.md now holds the ten notes (§6), each ending with *Decided*; the analyses'
own files hold an "M0 item 0" list in their orchestrator sections. Consolidated:

- **0a, caps bound first** (28 sites): `Term_KR_S` 3 — `mort_rate` (Projection l. 843),
  `acc_mort_share` (875), `renewal_decline_rate` (978–979, bound `renewal_decline_max`, a
  Reference: a NaN in it is lost bound second, which the SEC model refuses);
  `WholeLife_KR_S` 4 — lines 769, 1339, 1361, 1406; `CI_KR_S` 10 — lines 824, 856, 880,
  1005, 1044, 1055, 1094, 1152, 1160, 1189 (856 and 880 bind on eight shipped points from
  age 101/107, so the sweep shows them binding unchanged); `Cancer_KR_S` 1 — line 657;
  `LTC_KR_S` 9 — lines 502, 528, 543, 728, 733, 739, 789 (bound `prog_rate_cap`, a
  Reference), 998, 1293 (bound `pols_if(t)`); `Pension_KR_S` 1 — line 885. `Medical_KR_S`,
  `VA_KR_S`, `Immediate_KR_S` and `Child_KR_S` write none. Floors and clamps keep S's order.
- **0b, tests**: the exact CSV-set test to the subset form in `test_whole_life_kr.py`,
  `test_ci_insurance_kr.py`, `test_pension_savings_kr.py`, `test_variable_annuity_kr.py`,
  `test_cancer_kr.py` (`test_inputs_live_beside_the_model_and_carry_their_provenance`) and
  `test_child_kr.py`; writers beside the shipped model moved to a temporary copy in
  `test_term_life_kr.py` (2: `model_point_table_trunc.csv`, `mort_table_doubled.csv`),
  `test_whole_life_kr.py` (2), `test_ci_insurance_kr.py` (the swap), `test_cancer_kr.py`
  (the swap), `test_indemnity_medical_kr.py` (`_swapped`, five tests) and
  `test_pension_savings_kr.py` (`alt_model_points`, four tests, and the swap).
  `test_long_term_care_kr.py` and `test_immediate_annuity_kr.py` need nothing.
- **0c, ids, names and prose**: `Medical_KR_S`'s `policy_id` column; reworded by design,
  the source cited by key ("one carrier's plan options", "[S6]'s second plan option" …):
  `term_life/prem_rate_table.csv` `provenance` lines 8 and 12–15 (`1형(기본형)`,
  `2형(보장추가형)`, `online 갱신형_기본형`), `long_term_care/incidence_table.csv`'s six
  `provenance` cells ("1jong (ilban-gaip)" → e.g. "the fully underwritten form"), and
  `ci_insurance/ci_incidence_table.csv`'s 172 `other` rows ("3대-to-17대" → e.g. "[S4]'s
  published step from its three-disease to its widest menu") — S's tests assert only the
  `[std]` prefix there; then prose S's own documents got wrong, no number moving:
  `LTC_KR_S`'s technical notes (step 4), `model.md`'s standardization table and the S test's
  comment say `prog_rate_cap` binds on no shipped point, but it binds on points 4 (every
  month) and 9 (from month 492); and `CI_KR_S`'s post-CI cohort key, which krlib's
  `index.md`, the S module's docstring and `resid_db_total_pp`'s docstring call the policy
  year it accelerated in, where S keys it by the claim month-end. Note that the names
  script finds none of the option names above (they are options, not titles): pass them
  with `--extra` and record both runs.
- **0d, the count**: the column on `Term_KR_S`, `WholeLife_KR_S`, `Medical_KR_S`,
  `Cancer_KR_S` (× `(1.0 - void_prob())`), `LTC_KR_S`, `Pension_KR_S` and `Child_KR_S`;
  `CI_KR_S`, `Immediate_KR_S` and `VA_KR_S` read it already. In the count tests, name each
  place S is not linear in the count, held as it is: `Immediate_KR_S` opens both its
  survival and its persistency at the count, so the count enters squared where they meet
  (§6.10, *Decided* 7 — S is left as it is; hold those cells at the count squared, by
  name); any acquisition or loading still charged once.
