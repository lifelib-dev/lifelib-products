#### State at pause (2026-12-22, at the user's request)

*Done.* Three commits on `000584b` (the branch's tip when the rework began), in
`worktree-agent-ade56fffc6e443e7e` (`/home/user/lifelib-products/.claude/worktrees/agent-ade56fffc6e443e7e`),
the worktree clean, nothing pushed:

| Commit | What |
|---|---|
| `6d9eb0c` | findings 1 to 4, the defects, each with the tests that hold its fix: rule 15 refusing `loan_year <= reduce_year + 1`; `check_pol_val_prosp_resid` 0 on every 금리연동형 point, a departure from S's test; `omega_age` the least age of rate 1; `surr_chg_coef` refused unless whole |
| `a8a162a` | findings 5 to 12, the tests, and §4's floors: every residual at a tenth of its check's tolerance (`_check_tolerance`, `_residual_floor`, and a test pinning each), the conventions' `TWIN_FLOORS` at 1e-11 |
| `9d8360c` | `WIP:` findings 13 and 14 on `model-sec.md`; the `sec_kr` job's timing comment, the rest of 14, not yet written |

*Verified, and how.*
- The full grid, `KRLIB_SEC_FULL=1 KRLIB_REQUIRE_DOCUTILS=1`, on the tree of the three
  commits but the floors' comment, which then held a placeholder for the partings it
  measured: 848 passed in 1,977.7 s, CPU 1,516.7 s, peak 4,030 MiB, load 0.79 to 3.39
  (`m3r/full_run2.txt`), with `m3r/partings_plugin.py` over every comparison with S
  (`m3r/partings_full.json`): the count's roll-forward parts by 2.2e-16 of a life, the
  decrement sum by 3.3e-15, the account's roll-forward by 2.0e-11 of the cover (point 9 at
  600), the prospective account by 9.77e-10 of the cover ((4, 239), month-end 1,031) and
  the cash flow statement by 1.2e-10 won, each over a hundred times inside its floor; the
  other four are S's to the bit. T4 (`m3r/t4_partings.py`, 70.0 s, 271 MiB): 6.1e-16, 8.8e-15
  and 1.2e-7 won, at most 4.3e-4 of the floor. A first full run, cut at 97% by the
  container's restart, had failed nothing.
- The twins at rtol 0 and atol 0 (`m3w/t1full.py`): on 3.13, 7,322 partings, every one the
  decrement sum's residual, at most 2.0e-15; on 3.11 none.
- `gen_sec_points.py --check WholeLife_KR_SEC`: current; `gen_sec_fingerprint.py --check`:
  reproduces (no committed number moved); `check_sec_harness.py` exit 0 (krlib's copy 149
  compared, 77 and 47 set aside); `md_lint.py` 0; `gen_scaffolding.py --dry-run` 0 files;
  `names_search.py` 76 terms and with `--extra` 124, no hit; the 124 over the rework's
  added lines, none.
- Faults (`m3r/faults/faults.py`, a copy of the review's runner pointed at
  `m3r/faults/base`, the working tree as the second commit holds it but the floors'
  comment, each fault in a hard-linked copy of its own, each run against the tests the
  rework adds or widens for it, without `-x`; results in `m3r/faults/results.jsonl`): 24
  of the 43 planned run, the light ones under a 1.9 GB cap, every one caught by the test
  meant for it: F04, F09 to F13, F15 to F26, F36 to F39, F19, O02 and O06. F17 and F35
  are adapted to the rework's text (F17 the rule a year short again; F35 the prospective
  residual 0 on every basis).

*Remains*:
1. The module by default on the final tree, with `--durations=60`, in a slot: its time
   against KR6, and the costing of the next cut the record owes (finding 15).
2. The 19 heavy faults, each pytest its own `heavy.sh` call: F01 F02 F03 F05 F06 F07 F08
   F14 F27 F28 F33 F35 F40 O01 O03 O04 O05 O07 O08.
3. Fold `9d8360c` into the docs commit with the `sec_kr` job's comment at the final tree's
   times (`git reset --soft HEAD~1`; edit `.github/workflows/tests.yml`'s WholeLife clause;
   commit with `m3w/rw_commit3.txt`).
4. krlib's whole suite once at the end (`heavy.sh --big`; the rework changes the
   conventions and the workflow), `doccheck.py`, the compiled conventions (`-m "not
   cython"`), and the checks again.
5. This record: the findings' text is drafted in `m3r/findings_text.md`, the corrections
   in `m3r/corrections_text.md`; the faults, the gate and the decisions follow the runs.

*The exact next step to resume.* In the worktree, `git log --oneline -4` shows `9d8360c`
on `000584b` (rebase onto the tip first if it moved), `free -g`, then:
`/tmp/claude-0/s/320316467262/scratchpad/bin/heavy.sh python3 /tmp/claude-0/s/320316467262/scratchpad/bin/timed_cpu.py
python3 -m pytest -q -p no:cacheprovider lifelib/libraries/krlib/tests/test_whole_life_kr_sec.py
-m "not cython" --tb=short --durations=60 > /tmp/claude-0/s/320316467262/scratchpad/m3r/default_run2.txt 2>&1`,
then `cd /tmp/claude-0/s/320316467262/scratchpad/m3r/faults && python3 faults.py run targeted
F01 F02 F03 F05 F06 F07 F08 F14 F27 F28 F33 F35 F40 O01 O03 O04 O05 O07 O08`.

---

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
