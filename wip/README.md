# Work in progress on krlib's SEC models (a snapshot)

This branch is `claude/dreamy-newton-23mpnk` at `2272cd0` plus this `wip/` folder: a
snapshot, taken so that unfinished work survives the loss of the machine it was built on. It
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

| Step | State at the snapshot |
|---|---|
| `M3-wholelife-E` | `WholeLife_KR_SEC`'s E step, three commits rebased onto `2272cd0`; the final gate was being re-run |
| `M17-va-E` | `VA_KR_SEC`'s E step, part-built (a WIP commit) on `78ae18d`; its gate not yet run |
| `M2-term-C` | `Term_KR_SEC`'s C step, about half: the compiled model builds and matches the E model bit for bit; tests, CI wiring and docs to port |
| `M11-cancer-E` | `Cancer_KR_SEC`'s E step, just started: the copy and early edits |

## `notes/`: the coordinator's working notes

The briefs each builder and reviewer followed (`E-BRIEF.md`, `C-BRIEF.md`,
`REVIEW-BRIEF.md`, `M0-BRIEF.md`, `ITEM0-BRIEF.md`, `ANALYSIS-BRIEF.md`), the prompts of
each step (`prompts/`), the analysts' notes on the ten products with their proposed
`SecSpec`s (`analysis/`), the builders' records as written (`records/`), the reviews,
finished and under way (`reviews/`), the scripts that assembled the plan's §6 (`plan/`), and
the helpers (`bin/`: `timed.py`, `names_search.py`, `status.sh`). Paths inside them name the
machine they ran on.
