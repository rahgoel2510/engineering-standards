# Owner assignment

Every page is `owner: TBD`. A standard nobody owns is a wish. Fill the **Owner** column, then apply it (see the last section). Suggested roles are starting points, not decisions.

| Section | Pages | Suggested owner role | Backup | Owner (name / GitHub team) |
|---|---|---|---|---|
| Home, Engineering Tenets, How to Propose a Change | 3 | Head of Engineering (you) | Architecture Committee chair | |
| 01 Engineering Practices | 10 | Engineering managers' group | Staff engineer, quality | |
| 02 System Design Fundamentals | 8 | Architecture Committee | Principal engineer | |
| 03 Scaling and Reliability | 9 | Platform / SRE lead | Principal engineer | |
| 04 AWS Cloud Enforcement | 10 | Cloud platform lead | Security lead | |
| 05 Reference Architectures | 8 | Architecture Committee | Staff engineers (one per design) | |
| 06 Architecture Governance and Bar Raising | 8 | Architecture Committee chair | Bar Raiser pool lead | |
| 07 AI Engineering | 6 | AI working group lead | Security lead (adoption policy) | |
| 08 Operating Rhythm and Team Metrics | 9 | You (Senior Manager) | TPM | |
| 09 Templates | 8 | Architecture Committee secretary | TPM | |

Also name: **exec sponsor** (approves Must standards and exceptions) and **handbook owner** (merges changes, runs the quarterly review). Both are `TBD` in the home page.

## Rules for owners
- Reviews every pull request touching their section within 5 working days.
- Keeps each Must standard's "Verified by" mechanism real; if it can't be verified, the standard is downgraded or removed.
- Moves a page from `draft` to `approved` only after reading it end to end and (for AWS pages) testing the examples.

## Apply
1. Set `owner: <name or team>` in each page's front matter under `pages/`.
2. Uncomment and edit the matching lines in `.github/CODEOWNERS`.
3. `python tools/publish.py validate`, then `python tools/github_export.py`.
4. Commit `pages/` and `handbook/` together and open a pull request.
