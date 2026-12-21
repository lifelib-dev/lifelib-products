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
  | 1, the count tests' points | `0f5be54` |
  | 2 and 3, the caps test's named and int bounds; 6's and 7's docstring | `cdf167a` |
  | 4, Medical's `policy_id` | `d59e8f2` |
  | 5, Child's lapse table | `8bc05a1` |
  | 6, the notes and two `pols_if` docstrings | `a59e740` |

  - *Finding 1* (`0f5be54`). Each product module's count test read points 1 and 2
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
  - *Finding 2* (`cdf167a`). Term's decline case sets `renewal_decline_max` to 0.35 (below
    the 0.467 the background's elasticity gives at month 119, off the shipped 0.4) and
    LTC's progression case `prog_rate_cap` to 0.9 (off the shipped 1.0), in their
    `settings`, so a literal written for either Reference fails its case; and the static
    test requires each cap `NAMED_BOUNDS` names to read its Reference, so the same edit
    fails there too. The review's P1 to P3, built; the ids name the settings, and the
    module still holds 73 tests.
  - *Finding 3* (`cdf167a`). `_is_bound` takes the int 1 as well as a float literal in
    (0, 1], and the static test fails any cap whose bound is an int, first or second, in a
    model with cases or in one of `NO_CAP`: `min(1, q)` added to Medical now fails as a cap
    without a case, bound first and an int, and `min(q, 1)` in LTC's dementia mortality,
    which the `1 - (1 - q) ** (1/12)` around it turns to the float, fails by its int alone.
  - *Finding 4* (`d59e8f2`). Medical's `policy_id` test reads a copy of the product whose
    table drops the column (written by `csv`, every other byte as shipped): every point's
    `result_cf()`, `result_pols()` and `result_prem()` bit for bit as the model ships, each
    float's 64 bits compared, and every zero-parameter check holding, in 1.9 s; and its
    syntactic check refuses an attribute read, `.policy_id`, beside the string constant.
    The behaviour holds a read in any spelling a result reaches; the syntax holds one in a
    cell no result reaches, which is the review's D1.
  - *Finding 5* (`8bc05a1`). Child's `lapse_table.csv`, the `disclosed` row's `provenance`:
    "0.5% afterwards on the 미지급형II" now reads "on the second of its three suppressed
    forms", and the quoted 「1형(표준형) 및 2형(계약전환형)에는 적용해지율이 적용되지
    않습니다」 [S1] reads "[S1] states that its standard and conversion forms carry no
    적용해지율"; every other byte of the file is as it was. The review suggested "the third
    of its suppressed forms": [S1]'s 적용해지율 table (`_research/child.md`, *The pricing
    lapse assumption is disclosed*) gives 0.5% after payment to its 4형, 미지급형Ⅱ, the
    second of its three suppressed forms (3형 to 5형), and 0.65% to the third, 5형. The
    search, *The gate*.
  - *Finding 6* (`a59e740`; the caps test's docstring in `cdf167a`). The count issued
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
  - *Finding 7* (this record, corrected below; the caps test's docstring in `cdf167a`).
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
    `8bc05a1` rewords.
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
    clean" was wrong for Child's cell until `8bc05a1`.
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
  each on a scratch copy of the final tree, `a59e740`, by this record's runner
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
- *The gate on the final tree*, `a59e740`, one heavy run at a time on the shared machine:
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
