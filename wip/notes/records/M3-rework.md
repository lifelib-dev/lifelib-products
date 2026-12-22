**Review and rework.**
- *The review* (`reviews/M3.md`). A second agent reviewed the four commits as they landed
  on `claude/dreamy-newton-23mpnk`, `ecabaf1` (the copy), `127a8f6` (the E step), `95eb523`
  (the fingerprint) and `0b9194b` (the won residuals' floor at 1e-8 of the cover), and the
  plan's record of them as `3cf1ea3` gives it (§6.2, *Record — M3* with its *Decided*
  list), against the brief, the prompt, the plan (§0, §1, §2, §4 with *Settled by Medical's
  E step* as M9's review sharpened it and *Decided at the review of M15* as refined, §5,
  §6.2 with its note, *Decided* list and *Measurements*, §7, and the three reviews before
  it), the analyst's notes, JPLIB-SEC-PLAN.md §4 whole with §6.3's note and *Record — M3*,
  and CLAUDE.md's two rules, and injected 44 faults into copies of its own.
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
- *How each was closed*, in three commits on `000584b`, the branch's tip. M3's commits had
  landed as cherry-picks (`ecabaf1` to `0b9194b`), so the worktree, clean, was reset to
  `000584b` (`git reset --hard`). The tip carries §4's *Decided at the review of M15* as
  refined (`1124c2a`) and as the review of M9 extended it to every residual a check holds,
  and *Settled by Medical's E step* as M9's review sharpened it (`d9f4c69`); both are met
  below. {C1_SUMMARY}

  | Finding | Commit |
  |---|---|
  | 1 to 4, the defects, each with the tests that hold its fix | `6d9eb0c` |
  | 5 to 12, the tests, and §4's floors | `{C2}` |
  | 13 and 14, prose, and the job's times | `{C3}` |
  | 15, the record | this record, below |
  | 16, the plan's | `000584b`, the orchestrator's |

{FINDINGS}
