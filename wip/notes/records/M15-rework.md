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
  at the review of M15*. M15's commits had landed as cherry-picks, so the worktree, clean,
  was reset to `d3415e7` (`git reset --hard`) rather than fast-forwarded. The tip carries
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
