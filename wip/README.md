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
| (none) | every step of §7 has landed and the plan is closed: the Close (M21) as `7a5ea50` to `73426b4`, its review's rework as `e2ac425` to `db5e26d`, and its record, review and rework in `65902f3` and `a427739` (`notes/reviews/M21.md`, `notes/records/M21-rework.md`). Nothing is in progress: this branch holds no work that is not on `claude/dreamy-newton-23mpnk` |

Every C step's review is done (`notes/reviews/M2.md` to `notes/reviews/M20.md`, the even
numbers), and every C-step rework has landed. The ten C6 benches' runs are in no note: they
were read into each `model-sec.md`'s *Speed* and krlib's `index.md` at the Close.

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
