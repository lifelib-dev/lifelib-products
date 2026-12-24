# Work in progress on krlib's SEC models (a snapshot)

This branch is `claude/dreamy-newton-23mpnk` at `2272cd0` plus this `wip/` folder, refreshed
as the work moves: a snapshot, taken so that unfinished work survives the loss of the machine it was built on. It
is not for merging. The finished, gated work is on `claude/dreamy-newton-23mpnk` itself, and
`KRLIB-SEC-PLAN.md` there is the spec and the record.

## `patches/`: the steps under way

One folder a step, each a `git format-patch` series of the step's commits on the base its
`BASE` file names (a commit of `claude/dreamy-newton-23mpnk`, which has moved on since this
branch began), and `uncommitted.diff`, the step's work not yet committed when the
snapshot was taken (tracked and new files, against the series' last commit). To restore a
step:

```bash
git switch -c <step> $(cat wip/patches/<step>/BASE)
git am wip/patches/<step>/*.patch
git apply --index wip/patches/<step>/uncommitted.diff
```

| Step | Its state |
|---|---|
| `M6-ci-C-rework` | `CI_KR_SEC`'s C-step rework on M6's review: `notes/records/M6-rework.md`, once written; its brief is `notes/prompts/M6-ci-C-rework-msg.md` |
| `M12-cancer-C-rework` | `Cancer_KR_SEC`'s C-step rework on M12's review: `notes/records/M12-rework.md`, once written; its brief is `notes/prompts/M12-cancer-C-rework-msg.md` |
| `M20-pension-C-rework` | `Pension_KR_SEC`'s C-step rework on M20's review: `notes/records/M20-rework.md`, once written; its brief is `notes/prompts/M20-pension-C-rework-msg.md` |

The review under way writes to `notes/reviews/M8.md` (Child's C step). LTC's, CI's,
Cancer's and Pension's C-step reviews are done (`notes/reviews/M14.md`, `notes/reviews/M6.md`,
`notes/reviews/M12.md`, `notes/reviews/M20.md`), and VA's, WholeLife's and LTC's C-step
reworks have landed.

Each record's top says how far the step had gone when the snapshot was last refreshed; the
commit that refreshed it says when.

## `notes/`: the coordinator's working notes

The briefs each builder and reviewer followed (`E-BRIEF.md`, `C-BRIEF.md`,
`REVIEW-BRIEF.md`, `M0-BRIEF.md`, `ITEM0-BRIEF.md`, `ANALYSIS-BRIEF.md`), the prompts of
each step (`prompts/`), the analysts' notes on the ten products with their proposed
`SecSpec`s (`analysis/`), the builders' records as written (`records/`), the reviews,
finished and under way (`reviews/`), the scripts that assembled the plan's §6 (`plan/`), and
the helpers (`bin/`: `timed.py`, `names_search.py`, `status.sh`). Paths inside them name the
machine they ran on.
