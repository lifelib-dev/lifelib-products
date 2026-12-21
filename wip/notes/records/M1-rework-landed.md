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
  default, 428 passed and 329 skipped in 152.6 s, peak 910 MiB, load
  3.47 at the start.
- *The record's figures, as the rework moved them:* 120 malformed rows, 17 of them the
  rules' order (115 and 16); the default run 428 passed and 329 skipped (420 and 323), the
  full grid 757 (743); the core 27 splices and 7 futures (26 and 6); ten variants (nine).
  Rule 8's refusal is "must be a whole number", so §6.1 *C*'s decode meets no fraction.
- *Carried to the C step*, with the record's list: a case that reaches `lapse_rate`'s
  `n_p <= 1` (finding 12), a one-year 세만기 term (expiry 60 from issue age 59, 전기납) as a
  T2 variant or in C4, so that the branch is held in both models.
