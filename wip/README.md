# Work in progress on krlib's SEC models (a snapshot)

This branch is `claude/dreamy-newton-23mpnk` at `2272cd0` plus this `wip/` folder, refreshed
as the work moves: a snapshot, taken so that unfinished work survives the loss of the machine it was built on. It
is not for merging. The finished, gated work is on `claude/dreamy-newton-23mpnk` itself, and
`KRLIB-SEC-PLAN.md` there is the spec and the record.

## `patches/`: the steps under way

One folder a step, each a `git format-patch` series of the step's commits on the base its
`BASE` file names, and `uncommitted.diff`, the step's work not yet committed when the
snapshot was taken (tracked and new files, against the series' last commit). To restore a
step:

```bash
git switch -c <step> $(cat wip/patches/<step>/BASE)
git am wip/patches/<step>/*.patch
git apply --index wip/patches/<step>/uncommitted.diff
```

| Step | Its state |
|---|---|
| `M7-child-E` | `Child_KR_SEC`'s E step: `notes/records/M7.md`, once written |
| `M10-medical-C` | `Medical_KR_SEC`'s C step: `notes/records/M10.md`, once written |
| `M4-wholelife-C` | `WholeLife_KR_SEC`'s C step: `notes/records/M4.md`, once written |
| `M18-va-C` | `VA_KR_SEC`'s C step: `notes/records/M18.md`, once written |
| `M11-cancer-rework` | `Cancer_KR_SEC`'s E step's review rework: `notes/reviews/M11.md` |

The review under way writes to `notes/reviews/M13.md`.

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
