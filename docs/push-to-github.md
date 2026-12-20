# Push the handbook to GitHub

Do these in order. Nothing here is automated; each step is yours to run.

## 1. Create the repository (GitHub website)
1. GitHub, New repository.
2. Owner: your personal account or the Cubic org. Name: `engineering-standards` (or your choice).
3. Visibility: **Private**.
4. Leave "Add a README", ".gitignore" and "license" **unticked** (the repo already has them).

## 2. Push (PowerShell, from `handbook-as-code`)
```powershell
git remote add origin https://github.com/<owner>/<repo>.git
git push -u origin main
```
Sign in when Git asks (browser or token). Never paste the token into chat or a file.

## 3. Turn on the guardrails (GitHub, Settings)
- Branches, add a rule for `main`: require a pull request, require the `validate` check, require Code Owners review (after step 4 below).
- Actions: confirm the `validate` workflow ran green on the first push. If `github_export.py --check` fails, run `python tools/github_export.py`, commit `handbook/`, push.

## 4. Check the diagrams
Open `handbook/01-engineering-practices/README.md` and two other pages with diagrams (for example `handbook/05-reference-architectures/notification-system.md`). If a Mermaid block shows an error instead of a picture, note the page and fix its `diagram` block in `pages/`.

## 5. Name the owners
Fill `docs/owner-assignment.md`, then set `owner:` in each page's front matter, uncomment the matching lines in `.github/CODEOWNERS`, run `python tools/github_export.py`, commit and push.

## 6. Enable GitHub Pages on the private repo (Enterprise Cloud)
The `pages` workflow (`.github/workflows/pages.yml`) builds the handbook as a static site and deploys it on every push to `main`.

1. Repo, Settings, Pages, **Build and deployment, Source: GitHub Actions**.
2. If the Pages option is missing or greyed out: an organization owner must allow it (Organization, Settings, Pages, allow publishing from private repositories) and your plan must be Enterprise Cloud.
3. Still on the Pages settings, set **Visibility: Private** (access control), so only people with read access to the repo can open the site. Leave it Public only if you want anyone with the link to read it.
4. Push to `main` (or Actions, `pages`, Run workflow). The site URL appears in the workflow summary and under Settings, Pages.
5. Open the site and check a diagram page, for example Engineering Practices, and the search box.

Notes
- The site is built from `pages/` by `tools/build_site.py`; diagrams are drawn as coloured tiles, so Mermaid is not needed for the site (only for browsing `handbook/` in the repo).
- If you later add a custom domain, put it under Settings, Pages after step 4.
