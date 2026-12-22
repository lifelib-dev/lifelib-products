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
- *How each was closed*, in three commits, built on `000584b`, rebased after the pause onto
  `d1ee7aa` (§4's floor rule refined, plan-only) without a conflict, and before the final
  gate onto `062abb1`, the branch's tip (Term's C-step rework, Immediate's C step and LTC's
  E step, which touch the registry, the harness, both conventions modules, the workflow and
  `index.md`), with one conflict, in the `sec_kr` job's comment on the modules' times,
  resolved keeping both sides: the tip's clause for `LTC_KR_SEC` and the rework's for
  `WholeLife_KR_SEC`. M3's commits had landed as cherry-picks (`ecabaf1` to `0b9194b`), so
  the worktree, clean, was reset to `000584b` (`git reset --hard`). The rework meets the
  tip's §4: *Decided at the review of M15* as refined and as the review of M9 extended it to
  every residual a check holds, and as `d1ee7aa` refines it (below); and *Settled by
  Medical's E step* as M9's review sharpened it (`d9f4c69`; finding 10). Two formulas move,
  `check_pol_val_prosp_resid` and `omega_age`, and `Data`'s rule 15 and `proj_len()`'s
  domains refuse more; no committed number moves: `gen_sec_points.py --check` and
  `gen_sec_fingerprint.py --check` are clean on the final tree.

  | Finding | Commit |
  |---|---|
  | 1 to 4, the defects, each with the tests that hold its fix | `b61147c` |
  | 5 to 12, the tests, and §4's floors | `e39c7b7` |
  | 13 and 14, prose, and the job's times | `ffcaa53` |
  | 15, the record | this record, below |
  | 16, the plan's | `000584b`, the orchestrator's |

  - *Finding 1* (`b61147c`). The 감액 of policy year `ry` is paid on the unreduced value at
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
  - *Finding 2* (`b61147c`). `check_pol_val_prosp_resid` is 0 on every 금리연동형 point,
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
  - *Finding 3* (`b61147c`). `omega_age()` takes the least age of rate 1,
    `int(tbl.index[tbl["mort_rate"] >= 1.0].min())`, S's age on any table listed by age.
    `TABLE_EDGES` gains the male rows written in reverse with a rate of 1 at 114: frame 900,
    every number finite and every check True, where S's form reads 115 and its account
    divides by `1 − q` at 0. The departures table names `omega_age`.
  - *Finding 4* (`b61147c`). `proj_len()` refuses `surr_chg_coef`, the int 해약공제계수, unless a
    whole number, 0 or more, "surr_chg_coef must be a whole number, 0 or more, not 20.5", in
    the domains' stretch; `REFERENCE_DOMAINS` accepts 0 and the int 20 and refuses 20.5, the
    float below 0 and the int −1.
  - *Finding 5* (`e39c7b7`). The edges test reads the menu members no committed point holds,
    a 15-year term (point 4, 1,032 months) and 세납 terms to 60 and to 70 off the year menu
    (point 3 issued at 38 on 22 years, 936 months; point 7 at 45 on 25, 852), each with
    every check True; `MALFORMED` refuses a term of −5 at 65, which `to_age` without its
    `term > 0` would take for 60.
  - *Finding 6* (`e39c7b7`). `MALFORMED` gains the first float past each edge the review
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
  - *Finding 7* (`e39c7b7`). `REFUSAL_ORDER`, nine rows, and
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
  - *Finding 8* (`e39c7b7`). `NAN_BOUNDS` holds 14 rows, each now replacing one cell or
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
  - *Finding 9* (`e39c7b7`). `_sweep_s` evaluates `prem_gross_calc_pp()` and
    `premium_at_pp(t)` over the frame, so that T2, T3, the committed rows and the
    counting-none rows compare them with S.
  - *Finding 10* (`e39c7b7`). The rules test holds every cell keyed by the policy month, `d`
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
  - *Finding 11* (`e39c7b7`). The guard test asks `claims(t, "MATURITY")` and
    `pols_if_at(t, "BEF_NOTHING")` in every month outside cover, each refused, "invalid
    kind" and "invalid timing", before its guard.
  - *Finding 12* (`e39c7b7`). `MALFORMED` holds the premium term and the loan year at
    `2**53`, each refused by its bound.
  - *§4's floors* (`e39c7b7`, *Decided at the review of M15* as the review of M9 extended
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
  - *Finding 13* (`ffcaa53`). `model-sec.md`'s *Two clocks*: "every cell the two models
    share agrees at every argument `WholeLife_KR_S` evaluates in projecting them", as the
    `Projection` docstring and Term's and Medical's pages read.
  - *Finding 14* (`ffcaa53`). The page's *Tests* claims what the tests now hold, the ranges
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
    any load. On the final tree's model and module it takes 337.0 s of CPU at a load of 3.2
    to 4.2 (345.4 s wall, 397 passed and 451 skipped, `7b712d9`) and 460.7 s at 6.1 to 7.3
    (729.8 s wall, `ffcaa53`, the rebase onto `062abb1` moving neither), 37 s past KR6's
    five minutes at the lighter load, 0.094 of the machine's hour; the full grid 1,516.7 s
    of CPU at 0.8 to 3.4 (1,977.7 s wall), 0.42 of it, and 1,636.5 s at 4.3 to 6.8
    (1,723.0 s wall, `ffcaa53`). The next cut, costed from the lighter run's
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
- *The rework's faults*, 43, each injected into a copy of its own of a tree before the
  rebase onto `062abb1` (`m3r/faults/faults.py`, a copy of the review's runner,
  `scratchpad/review/M3/faults.py`, pointed at `m3r/faults/base`; hard links but for the
  file it edits, which is unlinked and written afresh), never into the worktree, and run
  against the tests the rework adds or widens to hold it by `-k` on the default selection,
  without `-x`, so that every such test failing is listed: the review's thirty-three missed
  and F19, which its full grid alone caught, as it wrote them but F17, whose rule the rework
  takes; F35, a control of the review's on the cell finding 2 moves, adapted; and eight of
  the rework's own. All 43 were caught, each by a test meant for it; the times are pytest's,
  without the wait for a slot:
  - *Adapted.* F17 wrote the review's fix, rule 15 a year wider, which is the rework's rule;
    its fault is the rule the review found, a year short again. F35 read S's rate test with
    the cell uncalled, which made the residual 0 on every point; the rework's test is the
    basis, so its fault is that residual, 0 on every basis, the check vacuous.
  - *The light ones*, each under a memory cap of 1.9 GB (`capped.py`, no slot), on
    `m3r/faults/base` as it stood before the pause, the second commit's tree on `000584b`,
    `a8a162a`, but the floors' comment, the model and the module as the final tree holds
    them:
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
    from `7b712d9`, the three commits on `d1ee7aa` before the job's comment, the model and
    the module as the final tree holds them (the rebase onto `062abb1` moves neither):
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
- *The gate on `ffcaa53`*, the three commits on `062abb1`, on the shared 4-CPU Linux
  machine, Python 3.13.18, each run alone of this agent's heavy runs, five other agents'
  beside them, loads 0.8 to 7.3, `free -g` checked first, the heavy runs each in its own
  `heavy.sh` call (`scratchpad/bin/timed_cpu.py`, elapsed, CPU, the children's peak RSS and
  the load at start and end):
  - the module by default, `-m "not cython"`: 397 passed and 451 skipped (M3's 355 and 449;
    the 42 more are `MALFORMED`'s 15, `NOT_ISSUED`'s 2, `REFUSAL_ORDER`'s 9, `NAN_BOUNDS`'
    8, `MALFORMED_PIPE`'s 1, `TABLE_EDGES`' 1, the domains' 1 and the five new tests' core
    cases) in 729.8 s wall and 460.7 s CPU, peak 3,577 MiB, load 7.26 to 6.13; on `7b712d9`,
    the same model and module on `d1ee7aa`, in 345.4 s wall and 337.0 s CPU, peak 3,576 MiB,
    load 3.24 to 4.18: within 4.5 GiB, and past KR6's five minutes at either load
    (*Corrections*, *Measured*; *Decisions*, 2);
  - the full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, with the partings plugin:
    848 passed (M3's 804) in 1,723.0 s wall and 1,636.5 s CPU, peak 4,031 MiB, load 6.77 to
    4.33, and the plugin's partings, over every comparison with S, the same to the bit as on
    the tree at the pause (`m3r/partings_full3.json`, `m3r/partings_full.json`; *§4's
    floors*). There, the floors' comment a placeholder for those partings and the page
    before its last edits, 848 passed in 1,977.7 s wall and 1,516.7 s CPU, peak 4,030 MiB,
    load 0.79 to 3.39; a first run, cut at 97% by the container's restart, had failed
    nothing;
  - krlib's whole suite, once, the rework changing the conventions and the workflow
    (`heavy.sh --big`): krlib's tests without the SEC modules
    (`--ignore-glob='*test_*_kr_sec.py'`, `-m "not cython"`), in one process holding both of
    `heavy.sh`'s big slots, 11 GB available at its start: 2,325 passed, 18 skipped and 7
    deselected as compiled, in 1,730.6 s wall and 1,721.0 s CPU, peak 6,976 MiB, load 3.08
    to 3.00, the conventions' cases of every registered model, `LTC_KR_SEC`'s among them and
    `WholeLife_KR_SEC`'s twins at the new `TWIN_FLOORS`, and the `sec_kr` job's wiring test.
    A first attempt was killed 22.5 s in, at 23 MiB, while the memory cgroup's OOM killer
    was killing processes under another agent's swarm of short ones, the load near 500
    (`m3r/suite2.txt`); and on `4ec4a58`, before the rebase onto `062abb1`, the suite
    passed, 2,278 passed, 17 skipped and 4 deselected, in 1,671.6 s wall and 1,665.2 s CPU,
    peak 7,149 MiB;
  - the compiled conventions, `-m "not cython"`: 47 passed and 6 deselected, the compiled
    tests, in 33.8 s, peak 473 MiB;
  - `gen_sec_points.py --check WholeLife_KR_SEC`: "the generated files are current", 7.8 s,
    527 MiB; `gen_sec_fingerprint.py --check WholeLife_KR_SEC`: "reproduces its
    fingerprint", 38.9 s, 1,479 MiB; no committed number moved;
  - `check_sec_harness.py`: exit 0, krlib's copy 149 statements compared and 77 and 54 set
    aside (47 before LTC's spec), uklib's 149, 77 and 76, and jplib's 149, 77 and 91;
  - `doccheck.py`: 613 pages, 0 warnings or errors, in 461.8 s, CPU 325.2 s, peak 1,797 MiB;
  - `gen_scaffolding.py lifelib/libraries/krlib --dry-run`: 0 files, the rework adding no
    cell; `md_lint.py lifelib/libraries/krlib`: 0;
  - the twins against S at rtol 0 and atol 0, S swept whole (`m3w/t1full.py`), on the model
    as the final tree holds it: on 3.13, 7,322 partings, every one the decrement sum's
    residual, at most 2.0e-15, under `TWIN_FLOORS`' 1e-11; on 3.11, none;
  - the names search: no CSV changed (`062abb1..ffcaa53`); `names_search.py` over the
    product's five CSVs, 76 terms of `sources.md` and 124 with `--extra`, no hit; the 124,
    NFKC-normalised and casefolded, in the 792 lines the three commits add: none.
- *Decisions for the orchestrator*, each with the builder's recommendation:
  1. *The prospective account's floor at a tenth of its twelvefold tolerance,* 1.2e-7 of the
     cover, where M3's *Decided* 7 had it at 1e-8 with the other values: §4's rule as
     extended takes each residual's own check, and the parting, 9.77e-10, is 123 times
     inside it. A floor that high cannot see a prospective residual zeroed where S's rounds
     below it, so the linked test holds the 금리확정형 residual to the identity on row 12 (F35 as
     adapted). Recommend keeping it.
  2. *The default run's time,* 337.0 s of CPU at a load of 3.2 to 4.2, 37 s past KR6's five
     minutes, and 460.7 s at 6.1 to 7.3, the rework's 42 new cases among it. Recommend the
     cut costed under *Corrections*: the domains' 15 accepted edges and the runner's block
     moved to the full grid, which holds both whole, about 55 s, the run then about 282 s;
     the domains' refusals, 0.9 s each, stay in the default run, which should refuse each
     Reference outside its domain (T5).
  3. *The rework's faults run against the tests that hold each* (`REWORK_K`), not the
     review's whole selection beside them (`REVIEW_K` keeps it): each is caught by a test
     meant for it, which is what the review's form asks. Recommend accepting it.
