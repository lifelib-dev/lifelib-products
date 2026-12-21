### Review — M0 item 0, the S-side items

**What was reviewed.** The five commits `f8ec490..5461dde` on `claude/dreamy-newton-23mpnk`:
`847ce9c` (the 28 caps put bound second), `dd7cb6f` (`test_mortality_caps_kr.py`), `b9447b4`
(the CSV-set tests and the swap tables), `8b2e96b` (Medical_KR_S's `policy_id`, the option
names reworded, two notes corrected) and `5461dde` (the count column and the count tests).
The prompt's range `847ce9c..5461dde` leaves out `847ce9c` itself, which is reviewed with the
others. They are the builder's `004b9ed`, `4a94529`, `e2fb6a3`, `fe98ed5` and `c9c35b4` on
`worktree-agent-abfc7dece21e5e1fc` cherry-picked: each pair's patch is the same (`git diff
A^ A` against `git diff B^ B`, `index` lines apart), and `git diff c9c35b4 5461dde` touches
nothing outside `KRLIB-SEC-PLAN.md`. They were read against KRLIB-SEC-PLAN.md §0, §1 (I1,
I5–I7, I9), §2, §3 item 0, §4, §5, §6 (each note's caps, floors, names and M0 items), §7 and
§9 items 5 and 14; the builder's brief (`ITEM0-BRIEF.md`) and record (`records/M0-item0.md`);
JPLIB-SEC-PLAN.md §3 item 0, *Record — M0 item 0* with its *Review and rework*, and §4;
jplib's `test_mortality_caps_jp.py`; and CLAUDE.md's two rules.

Every run was made on exports of the two commits, `git archive f8ec490` (`before`) and `git
archive 5461dde` (`after`), under `/tmp/claude-0/s/320316467262/scratchpad/review/M0-item0/`.
Each fault went into a fresh copy of `after/lifelib/libraries/krlib` of its own
(`work/fault_<id>`), removed after its run (`scripts/rv_fault.py`; the faults in
`scripts/rv_faults.py`; each outcome in `faults/<id>.txt`). The review's scripts are its own,
written without the builder's (`scripts/rv_sweep.py`, `rv_reach.py`, `rv_count.py`,
`rv_where.py`, `rv_ltc_prog.py`, `rv_minmax.py`), their outputs in `out/`. Nothing in the
repository or any worktree was changed but the review's own worktree's fast-forward to
`5461dde`, which the prompt asked for.

**In short.** Every count, size and bit-for-bit claim re-derived below agrees with the
record, but one: the LTC correction's months leave out the maturity rows, where the cap binds
in the rate `result_pols()` publishes, as the record's own count of 46 ages shows (finding
6). Eight findings: four gaps in what the tests hold (1 to 4), one input file breaking
CLAUDE.md's names rule, which the plan's I7 misses (5), one in prose (6), one in the record
(7) and one in the plan, the orchestrator's (8). Of 26 faults, 17 were caught and 9 missed,
every miss under findings 1 to 4; five probes of the recommended fixes show the fixes of
findings 1 and 2 pass on the shipped tree and catch their faults. The gate agrees with the
record in every count; its times and peaks differ only as the shared machine's load does
(*The gate*).

**The findings.**

1. *A gap in what the tests hold: the count tests read points 1 and 2, and six models count
   in cells that are zero on both* (B6, B8, B9, B10, B11).
   - Each module's `test_the_count_in_force_at_issue_is_the_model_point_column` reads a copy
     counting 2.0 on point 1 and 0.5 on point 2 (Immediate's 6 and 9 besides), jplib's
     settled form. The review's probe (`scripts/rv_count.py`, every point of every model at
     2.0) finds report columns that carry the count and are zero on points 1 and 2, so the
     test holds nothing of them: Term's `claims_acc_death` (point 10), `claims_accel` (7, 9),
     `claims_maturity` (6), `pols_decline` (3), `pols_reinstate` (8) and `pols_waived` (3,
     4); WholeLife's `claims_reduction` and `pols_reinstate` (10) and `pols_waived` (7);
     Medical's `pols_suspend` (9); LTC's `claims_dementia` and `pols_dem` (5, 8, the rider's
     points); Pension's `policy_loans` (9) and `pols_maturity` (4, 5, 6); VA's `withdrawals`
     (9). CI, Cancer and Child have none; Immediate's other shapes are read.
   - A count entering squared in one such cell, the shape of Immediate's own defect (§6.10,
     *Decided* 7), invisible at the shipped 1.0, passes every test of its module: B6, LTC's
     `pols_entry_dem` times `pols_if_init()` (107 passed); B8, Term's `pols_decline` (120
     passed); B9, Pension's `policy_loans` (143 passed); B10, VA's withdrawals (114
     passed); B11, Medical's `pols_suspend` (146 passed). This is jplib's item 0 finding 1
     one step on: that test read point 1 alone; these read two points that leave six models'
     features unread. The record's count probe ran every point, but the tests hold two.
   - *Fix:* each module's count test reads, besides points 1 and 2, a point for each such
     column (Term 3, 6, 8, 10 and 7 or 9; WholeLife 7 and 10; Medical 9; LTC 8; Pension 4
     and 9; VA 9), or every point at counts alternating 2.0 and 0.5, and asserts that every
     count column and every `result_cf()` column is nonzero on some point read, so that a
     later change of the points cannot leave one unread silently. Probes P4 and P5: LTC's
     test reading point 8 at 2.0 besides passes on the shipped tree (1 passed, 15 s) and
     fails under B6.

2. *A gap in what the tests hold: the two caps bounded by a Reference are held only at the
   Reference's shipped value* (A1, A2).
   - Term's decline is bounded by `renewal_decline_max` (0.4) and LTC's progression by
     `prog_rate_cap` (1.0). Each case's `capped` reads the Reference at its shipped value,
     no test of either module moves it, and the static test lets a `NAMED_BOUNDS` cell
     whose named bound is gone fall through to the float-literal rule. So A1, the decline
     capped at the literal 0.4, passes the caps module (73 passed) and Term's (120 passed);
     A2, the progression capped at the literal 1.0, passes the caps module and LTC's (107
     passed). Either edit cuts the Reference off its cell with no number moving, and the
     docstring's "a Projection Reference (Term's `renewal_decline_max`, LTC's
     `prog_rate_cap`)" is what neither test holds.
   - *Fix:* the two cases set their Reference off its shipped value in `settings`
     (`renewal_decline_max` 0.35, below the 0.467 decline the background gives at month
     119; `prog_rate_cap` 0.9), and the static test requires each `NAMED_BOUNDS` cell's cap
     to be found by its name. Probes P1 to P3: the cases so set pass on the shipped tree (73
     passed) and fail under A1 and A2.

3. *A gap in what the tests hold: a cap bounded by the int 1 is invisible to the static
   test* (A3).
   - `_is_bound` takes a float literal in (0, 1] alone, so a cap written `min(1, q)`, bound
     first and an int, is no cap to `test_each_cap_s_writes_is_bound_second_and_has_its_case`.
     A3 gives Medical's mortality one (`return min(1, float(...))`): Medical is in `NO_CAP`,
     the static test finds no cap there, Medical's rates never pass 1 in frame, and the
     caps module (73) and Medical's (146) pass. It is the form item 0 removes (a NaN read as
     the bound) and the form the past-the-bound test exists to refuse ("1.0 and not the int
     1"), and §1 I9's complex counts past 1 in Medical make it a plausible later "fix". The
     docstring says a cap "added without one or a cap put back bound first fails here"; A4,
     the same cap with the float 1.0, does fail, the static test.
   - *Fix:* `_is_bound` takes an int or float literal in (0, 1], and the static test fails
     any cap whose bound is an int, wherever it is written.

4. *A gap in what the tests hold: the `policy_id` test reads string constants alone* (D1).
   - `test_the_policy_id_is_a_label_no_formula_reads` holds the column second, in the
     library's form, and no `ast.Constant` "policy_id" in Medical's `Projection` or `Data`.
     D1 adds a cell returning `model_point().policy_id`, an attribute read: 1 passed.
   - *Fix:* hold the behaviour rather than the spelling: Medical read from a copy whose table
     has `policy_id` dropped computes point 1's `result_cf()` and `result_pols()` bit for bit
     (a formula reading the column raises), or add `ast.Attribute` with `attr ==
     "policy_id"` to the syntactic check.

5. *CLAUDE.md's names rule broken in an input file, which the plan's I7 and the record miss.*
   - `child/lapse_table.csv`'s `disclosed` row's `provenance` names [S1]'s plan options:
     "... and 0.5% afterwards on the 미지급형II", and quotes 「1형(표준형) 및 2형(계약전환형)에는
     적용해지율이 적용되지 않습니다」 [S1]. `child/sources.md` [S1] lists the product's "five 형
     (표준형 / 계약전환형 / 해지환급금미지급형 Ⅰ, Ⅱ, Ⅲ)". These are option names in CLAUDE.md's
     sense, the kind item 0 reworded in Term's `prem_rate_table.csv` (`1형(기본형)`,
     `2형(보장추가형)`), and nothing in the step touched them.
   - Evidence: `names_search.py lifelib/libraries/krlib/products/child --extra
     "1형(표준형)" "2형(계약전환형)" "미지급형II" "표준형" "계약전환형"` on the final tree: three
     hits in `lapse_table.csv:3` (and one generic use of 표준형 at line 4, "the synthetic
     표준형", which is a design term, not the product's option). A case-insensitive scan of
     every krlib CSV for option-shaped tokens (`[0-9]형`, `[0-9]종`, Roman numerals, 플랜,
     `plan`) finds these and nothing else that names an option. The names search draws no
     option names from `sources.md` by design, and the build's `--extra` run passed only the
     three products' options the analyses listed. I7 says "Otherwise no input names a
     company or a product", and the record "on the final tree none".
   - *Fix:* reword the cell by design, the source cited by key ("on the third of its
     suppressed forms"; "[S1] states that its standard and conversion forms carry no
     적용해지율"), search Child's CSVs again with its options as `--extra`, and correct I7
     (the orchestrator's). A fault putting a reworded name back passes every test, as the
     builder recorded: the rule is held by the commit-time search alone.

6. *Prose: count statements left at 1, LTC's correction short of its maturity rows, and one
   docstring citation.*
   - Statements of the count issued still read 1 where the cell now reads the column:
     `ci_insurance/technical-notes.md`'s state table, `pols_if_pre(t)` "`= 1` at `t = 0`";
     `child/technical-notes.md`'s in-force recursion, "with `l_P(0) = 1` and `l_W(0) = 0`"
     (Pension's, the same kind, was changed to `pols_if_init`), and its state table,
     "`pols_pay(0) = pols_if_init() = 1`"; `term_life/model.md`'s notation table, "`l(0) =
     1`" (the technical notes' two tables were changed); and the `pols_if` docstrings of
     Child_KR_S and LTC_KR_S, "``pols_if(0) = pols_if_init() = 1``". The record names the
     state and notation tables of Term, WholeLife, Medical and Pension alone, where jplib's
     item 0 review (its finding 6) asked every note's. The worked traces rightly keep 1.
     *Fix:* each reads `pols_if_init()`, with "1.0 on every shipped point" where a value is
     wanted.
   - LTC's corrected sentences, "point 4 ... in every month before its maturity row, and
     point 9 ... from month 492, at 만나이 86" (`technical-notes.md` step 4, `model.md`'s
     standardization table) and the record's "months 0 to 479 ... months 492 to 539, at
     만나이 86 to 89", leave out the maturity rows. The model reads `prog_rate(t)` at every
     row and `result_pols()` publishes it there; the raw rate passes the cap in all 481 rows
     of point 4 (months 0 to 480, 만나이 55 to 95) and in point 9's months 492 to 540 (만나이
     86 to 90), and `prog_rate_at` is called past the cap at 41 ages on point 4 and 5 on
     point 9: the record's own reach count, 46 (`scripts/rv_ltc_prog.py`, `rv_where.py
     ltc`). No count moves at the maturity row, where `pols_entry_care_prog` is 0. *Fix:*
     "in every month of cover, and in the rate published at its maturity row", or the rows
     0 to 480 and 492 to 540; the record's months likewise.
   - `test_mortality_caps_kr.py`'s docstring says "KRLIB-SEC-PLAN.md §6.2 and §6.6 write
     those floors value first in the SEC models". §6.2 does; §6.6 writes LTC's floors in
     `LTC_JP_SEC`'s form, S's operands where each is a number and the NaN where not, which
     keeps a zero's sign that value first would not. *Fix:* "write those floors so that a
     NaN reaches a check".

7. *The record: Medical's corridor clamp is left out of what keeps S's order, and out of the
   decision on caps inside a floor.*
   - `basis_incr_ge` and `basis_incr_np` write `max(-renewal_corridor,
     min(renewal_corridor, med_trend_* * trend_mult()))`: a cap, bound first, with nothing
     between the product and the cap to read a NaN, inside a floor; the shape of
     `loan_draw` and `dem_inc_rate_at`, which item 0 turned. In S's order a NaN
     `trend_mult` reads as the corridor, +25%; turned, the floor would read it as −25%. §6.4
     keeps it in S's order, SEC refusing the input, so leaving it is right by the plan. But
     the record says an AST scan "found the 28 and no other cap of their form" and that
     Medical "write[s] no cap"; its list of what keeps S's order names CI's clamp, whose
     floor is inside, and not this one, whose floor is outside; and its decision for the
     orchestrator ("Two caps inside a floor, turned") names two of the three caps of that
     shape. The review's own scan of every `min` and `max` in the ten models (`rv_minmax.py`)
     finds the 28 changed, CI's clamp, the integer mins, the residuals, the mins written
     value first, and these two; nothing else. `test_each_cap_s_writes_is_bound_second_and_
     has_its_case` cannot see them (Medical is in `NO_CAP`, the bound is no literal and not
     in `NAMED_BOUNDS`), as the record's *Carried* list says of a cap "written otherwise".
   - *Fix:* the record lists the corridor clamp among the sites kept, with §6.4's reason,
     and the orchestrator's decision covers all three caps inside a floor: two turned
     because §6.2's and §6.6's SEC floors carry the NaN to a check, one kept because §6.4's
     SEC refuses its input.

8. *The plan (the orchestrator's): §1's statements of S as it was.* I1 says seven S tables
   carry no count and their `pols_if_init()` returns the literal 1.0, and I5 that 28 caps
   are written bound first; §6's introduction says what item 0 changed for the notes, but
   nothing does for §1, where jplib's item 0 review (its finding 7) corrected H1. And I7's
   "Otherwise no input names a company or a product" is finding 5. *Fix:* a sentence in §1,
   or §6's, saying what M0 item 0 changed in S, as the notes' already does, and I7
   corrected.

**What was re-derived.**
- *The changed code.* Each S model's formulas parsed with docstrings stripped, `before`
  against `after`: the cells that changed are exactly the 27 holding the 28 caps (CI's
  `lapse_rate` holds two) and the seven `pols_if_init` cells; no `_system.json` or Data
  space changed. Every `min` call in the ten models (125 on each tree): 28 changed, each the
  same two arguments swapped, and no other `min` or `max` changed but `loan_draw`'s text.
  Every bound written second is a float (1.0, 0.999999, `renewal_decline_max` 0.4,
  `prog_rate_cap` 1.0, `pols_if(t)`).
- *The model point tables.* After: `pols_if_init` the float64 1.0 on every point of all
  ten, spelled `1.0`; before Term's, Medical's and Cancer's `note`/`label`, last elsewhere;
  CI's, the int 1 before, now 1.0; VA's and Immediate's unchanged. Medical's `policy_id`
  second, `KR-MED-0001` to `KR-MED-0010`.
- *The sweep, shipped points* (`rv_sweep.py`): each tree's ten models, every point through
  every zero-parameter cell of its `Projection` ItemSpace, and CI's `ci_rate`, which no cell
  reads, at every month; then every cache of every space digested by exact type and bytes (a
  float's 8 bytes, a numpy scalar's type and bytes, a frame column by column with its dtype
  and index). 11,113 caches; 8,476,762 values before and 8,476,918 after, the 156 new being
  the column (7 tables and their rows) and `policy_id`. No cache new or gone. With
  `pols_if_init`, `policy_id` and `provenance` left out of every frame and row, 0 caches
  differ. In full, 88 differ, exactly: the 8 changed `model_point_table` caches, their 77
  `model_point` rows, and Term's `prem_rate_table`, CI's `ci_incidence_table` and LTC's
  `incidence_table`. VA and Immediate: none. Immediate's `annuity_factor` raises on the five
  non-life points in both trees, by design.
- *The sweep, variants past each bound* (`rv_reach.py sweep`): 23 variants of the review's
  own (factors ×1,000, Term's elasticity 1, WholeLife's spike 2.0 and loan 2.0 and 0.5,
  CI's eight feeds, LTC's three multiples, its table, a share of −1,000 and the level 50%
  lapse, Pension's table), each tree: 24,937 caches and 23,879,655 values, none differing
  with the three columns left out, and the full differences the same caches as above; the
  same cells raise in both trees where a variant drives a rate past its range (LTC's table
  15, Pension's 24).
- *The reach* (`rv_reach.py reach`, each of the 28 sites rewritten as a counting `min` in a
  copy of the after tree, 29 runs): every site is reached on the shipped points, below its
  bound but WholeLife's `loan_draw`, which sits at it, and every site is past its bound in
  some variant and below it in some run (the loan at 0.5). As shipped, past: CI's
  `mort_rate_ci_base` and `mort_rate_ci` 648 each (5 male points × 108 months from 101, 3
  female × 36 from 107; point 9 only at ω, `rv_where.py ci_mort`), Pension's `mort_rate` 72 (six points × the 12
  months at 120), LTC's `prog_rate_at` 46 (41 ages on point 4, 5 on point 9); at the bound,
  WholeLife's `loan_draw` twice, float against float. No tie anywhere puts an int or a
  numpy scalar against the bound, so the order changes no type. All as the record says.
- *The count* (`rv_count.py`, every point of every model at 2.0, every report column
  classed): seven models linear on every point with every check holding; Cancer's and LTC's
  `expenses`, `commissions` and `net_cf` neither on every point; Immediate's columns exactly
  as `_SQUARED` and `_MIXED` name them by shape, and `check_pols_roll_fwd` failing on the
  five 종신연금형 points alone. Every module's `_COUNT_COLUMNS` is right on every point,
  not only 1 and 2. All as the record says; the columns the tests do not reach are
  finding 1's.
- *The prose corrections.* CI's cohort-loop window (`rv_where.py ci_window`): one unbroken
  run on every point, 67 (point 6) to 271 months (point 5), the anchor's months 78 to 210,
  133: as `resid_db_total_pp`'s docstring and the notes now say. `index.md`'s cohort key
  agrees with `ci_cohort_ids` and the module docstring. LTC's `prog_rate_cap`: finding 6.
- *Names.* `names_search.py` on the ten products of the final tree: no hits, 78, 76, 84,
  53, 74, 60, 85, 94, 54 and 119 terms, as recorded. With the reworded options as `--extra`:
  hits on the base tree in Term's, LTC's and CI's tables (9, 12 and 172 with the review's
  term lists; the record's 18 and 344 used longer ones), none on the final tree; Child's,
  finding 5.
- *CLAUDE.md's second rule.* No new or changed test line reads another library's file;
  the new tests read the library through `kr_registry` and `tmp_path` copies.

**The gate**, on the export of `5461dde`, one heavy run at a time, timed with `timed.py`, a
load of 1 to 1.5 from other agents' runs:

| Run | Result | Record |
|---|---|---|
| krlib's suite, one process | 2,024 passed, 32 skipped in 653 s; peak RSS 7,129 MiB; 15 GB available at its start | 2,024 and 32 in 647 s; 7,181 MiB |
| `test_mortality_caps_kr.py` | 73 passed, 4.9 s, 125 MiB | 73, 4.9 s, 123 MiB |
| Term / WholeLife / CI | 120 (8.2 s, 350 MiB) / 144 (17.5 s, 1,814) / 161 (45.7 s, 3,183) | 120 / 144 / 161; 350, 1,815, 3,184 MiB |
| Medical / Cancer / LTC | 146 (2.0 s, 170) / 246 (48.6 s, 1,983) / 107 (57.9 s, 1,801) | 146 / 246 / 107; 170, 1,983, 1,802 |
| Child / Pension / VA / Immediate | 140 (13.7 s, 966) / 143 (7.4 s, 550) / 114 (8.3 s, 766) / 101 (5.4 s, 445) | 140 / 143 / 114 / 101; 966, 550, 766, 445 |
| `test_sec_support_kr.py` | 94 passed, 74 s, 498 MiB | 94, 84 s, 495 MiB |
| toolchain, harness-check, compiled-conventions and hooks modules | 143 passed, 14 skipped, 39 s | 143 and 14, 44 s |
| `tools/check_sec_harness.py` | exit 0; krlib's copy over 149 statements, 77 and 1 set aside | the same |
| `tools/doccheck.py` | 585 pages, 0 warnings or errors, 192 s, 1,627 MiB | 585, 0, 207 s, 1,762 MiB |
| `gen_scaffolding.py lifelib/libraries/krlib --dry-run` | 0 files | 0 files |
| `names_search.py`, ten products | no hits | no hits |

**The faults.** 26, each in a copy of its own, and five probes of the fixes recommended
(each test module named run whole unless a node id is given; "caught" names the first test
to fail).

| # | Fault | Tests run | Outcome |
|---|---|---|---|
| A1 | Term's decline capped at the literal 0.4, not `renewal_decline_max` | caps; Term | missed (73, 120 passed): finding 2 |
| A2 | LTC's progression capped at the literal 1.0, not `prog_rate_cap` | caps; LTC | missed (73, 107): finding 2 |
| A3 | Medical's mortality given `min(1, q)`, bound first, an int | caps; Medical | missed (73, 146): finding 3 |
| A4 | Medical's mortality given `min(1.0, q)`, bound first | caps | caught: the static test |
| A5 | WholeLife's lapse capped before the bonus spike is added | caps | caught: past the bound, the spike case |
| A6 | LTC's ledger bounded by `pols_act(t)`, not `pols_if(t)` | caps; LTC | caught: the static test |
| A7 | CI's incidence capped cause by cause, the total uncapped | caps | caught: past the bound |
| A8 | Pension's mortality factor outside the cap | caps; Pension | caught: past the bound, and Pension's worked rates |
| A9 | WholeLife's loan floor turned value first, a NaN election kept | caps; WholeLife | caught: the NaN test (`floored`) |
| A10 | Term's mortality capped at 0.999999 | caps | caught: past the bound |
| A11 | Term's accidental share capped by a conditional, `r if r < 1.0 else 1.0` | caps | caught: the static test |
| A12 | CI's tabled lapse cap put back bound first | caps | caught: the static test |
| A13 | LTC's care force capped at 1.0, its log not finite | caps | caught: past the bound (math domain error) |
| B1 | Cancer's count less the void share, not times it | Cancer's count test | caught |
| B2 | Immediate's pricing factor not divided by the count | Immediate | caught: the count test |
| B3 | Child's exit identity against 1.0, not the count | Child | caught: the count test (`check_exit_total`) |
| B4 | WholeLife's acquisition charged once a point | WholeLife | caught: the count test |
| B5 | Term's initial commission charged once a point | Term | caught: the count test |
| B6 | LTC's dementia entries times the count again (points 5, 8) | LTC | missed (107): finding 1 |
| B7 | CI's pre-CI count opening at the literal 1.0 | CI's count test | caught |
| B8 | Term's renewal declines times the count again (point 3) | Term | missed (120): finding 1 |
| B9 | Pension's policy loans times the count again (point 9) | Pension | missed (143): finding 1 |
| B10 | VA's withdrawals times the count again (point 9) | VA | missed (114): finding 1 |
| B11 | Medical's 중지 count times the count again (point 9) | Medical | missed (146): finding 1 |
| C1 | a stray `mort_table_doubled.csv` beside WholeLife_KR_S | WholeLife's CSV test; the conventions' orphan test | caught: the conventions (the CSV test passes, as the subset form intends) |
| D1 | Medical's `policy_id` read by `model_point().policy_id` | the `policy_id` test | missed (1 passed): finding 4 |
| P1 | probe: the two named-bound cases set off their shipped value | caps | passes (73), as a fix must |
| P2 | probe: P1 with A1 | caps | caught |
| P3 | probe: P1 with A2 | caps | caught |
| P4 | probe: LTC's count test reading point 8 at 2.0 besides | LTC's count test | passes, as a fix must |
| P5 | probe: P4 with B6 | LTC's count test | caught |

The builder's 209 faults were not re-run; their classes (each cap turned, removed, int-bound
or with a factor outside; a case dropped; the backgrounds; each CSV removed or the exact set
put back; each copy helper reading or writing beside the shipped model; each count a
literal; each table without its column) are not repeated above, and the review's catches of
A4 to A13, B1 to B5, B7 and C1 agree with them.
