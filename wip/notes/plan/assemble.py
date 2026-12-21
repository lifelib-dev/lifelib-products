"""Assemble KRLIB-SEC-PLAN.md §6's per-product notes from the analyses.

Each note is the analysis up to its "#### For the orchestrator" heading, its references to
the analysis's own recommendations remapped onto its *Decided* list, which goes in before
"#### Measurements".  Prints the notes in §6's order to stdout; a missing analysis prints a
placeholder.
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from decided import DECIDED, REFS  # noqa: E402

ANALYSIS = pathlib.Path(__file__).resolve().parents[1] / "analysis"
ORDER = ["term_life", "whole_life", "ci_insurance", "indemnity_medical", "cancer",
         "long_term_care", "child", "pension_savings", "variable_annuity",
         "immediate_annuity"]


def note(slug):
    path = ANALYSIS / f"{slug}.md"
    if not path.exists() or slug not in DECIDED:
        return f"*({slug}: the analysis is not yet folded in.)*\n"
    text = path.read_text(encoding="utf-8")
    text = text.split("#### For the orchestrator", 1)[0].rstrip() + "\n"
    for old, new in REFS.get(slug, []):
        count = text.count(old)
        if count != 1:
            raise SystemExit(f"{slug}: {old!r} occurs {count} times")
        text = text.replace(old, new)
    head, sep, tail = text.partition("#### Measurements")
    if not sep:
        raise SystemExit(f"{slug}: no Measurements heading")
    return head.rstrip() + "\n\n" + DECIDED[slug].rstrip() + "\n\n" + sep + tail


def main():
    parts = [note(slug) for slug in ORDER]
    sys.stdout.write("\n".join(p.rstrip() + "\n" for p in parts))


if __name__ == "__main__":
    main()
