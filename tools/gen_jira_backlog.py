#!/usr/bin/env python3
"""Generate a Jira CSV import file from the page tree: one Epic per section, one Task per page.

Usage:  python tools/gen_jira_backlog.py > jira/backlog.csv
Import: Jira > Settings > System > External System Import > CSV. Map Issue ID -> Issue id,
        Parent -> Parent, and the rest by column name. Create the project first (e.g. key ENGHB).
"""
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish as p  # noqa: E402


def main():
    root = p.build_tree()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(["Issue ID", "Parent", "Issue Type", "Summary", "Description", "Labels"])
    next_id = 1
    for section in root.children:
        if not section.is_index:
            continue
        epic_id = next_id
        next_id += 1
        writer.writerow([epic_id, "", "Epic", f"Handbook: {section.title}",
                         f"Review, approve and adopt the pages in section '{section.title}' "
                         f"(source: pages/{section.rel}).", "handbook"])
        for node in [section] + p.flatten(section)[1:]:
            task_id = next_id
            next_id += 1
            writer.writerow([task_id, epic_id, "Task", f"Review and approve: {node.title}",
                             f"Source file: pages/{node.rel}. Owner review, Bar Raiser review where "
                             "required, then set status to approved in the front matter.", "handbook-review"])
    standards_epic = next_id
    next_id += 1
    writer.writerow([standards_epic, "", "Epic", "Handbook: Enforcement mechanisms",
                     "Build the automation that verifies each Must standard (pipeline gates, SCPs, "
                     "Config rules, dashboards).", "handbook"])
    for title in ("Pipeline gates for CI/CD Must standards", "AWS SCP and Config rule baseline",
                  "Standards adoption dashboard", "Team scorecard data pipeline (DORA and SLO metrics)",
                  "Bar Raiser rotation, training and calendar", "Architecture Committee intake and ADR repo"):
        writer.writerow([next_id, standards_epic, "Task", title, "", "handbook-enforcement"])
        next_id += 1


if __name__ == "__main__":
    main()
