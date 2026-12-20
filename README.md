# Engineering Handbook as Code

The Cubic engineering handbook (practices, system design, scaling, AWS enforcement, governance, AI engineering, metrics) kept as Markdown in this repository and published to a Confluence space by a script. You can recreate the whole space in any new space you have write access to, with no AI tool involved.

```
pages/            the handbook: one .md file = one Confluence page (folders = page hierarchy)
tools/publish.py  validate, plan, render and apply (the publisher)
tools/gen_jira_backlog.py  generates a Jira import CSV (epics per section, a review task per page)
tests/            unit tests for the publisher (no network needed)
docs/             authoring guide and the optional Atlassian MCP route
```

## Read it on GitHub

The handbook is browsable without Confluence: start at [handbook/README.md](handbook/README.md). `pages/` is the source; `handbook/` is generated from it by `python tools/github_export.py` (front matter becomes a status line, diagrams become Mermaid). CI fails a pull request if `handbook/` is out of date, so edit `pages/`, run the export, and commit both. Confluence publishing (`tools/publish.py apply`) is optional.

## Quick start

Requirements: Python 3.10 or newer and a Confluence Cloud space you can edit.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

1. **Create the space.** In Confluence: Spaces, Create space, name it for example "Engineering Handbook", note its key (for example `ENGHB`).
2. **Create an API token** at https://id.atlassian.com/manage-profile/security/api-tokens (the account must have permission to add pages in the space).
3. **Configure.** Copy `.env.example` to `.env` and fill in the four values. `.env` is git-ignored; never commit or paste the token anywhere else.
4. **Check the content** (offline):

```powershell
.\.venv\Scripts\python.exe tools\publish.py validate
```

5. **Preview** what will happen (reads the space, writes nothing):

```powershell
.\.venv\Scripts\python.exe tools\publish.py plan
```

6. **Publish** (asks you to type `yes`):

```powershell
.\.venv\Scripts\python.exe tools\publish.py apply
```

Re-running `apply` is safe: unchanged pages are skipped (a content hash is stored in each page's version message) and changed pages get a new version. Nothing is ever deleted.

## Everyday use

| Task | Command |
|---|---|
| Edit a page | Change the `.md` file, then `validate`, then `apply` |
| Publish just one section | `apply --only 03-scaling-and-reliability` (its ancestors must already exist) |
| Get HTML for manual paste | `render` writes `build/**/*.storage.html` |
| Run the tests | `python -m unittest discover -s tests` |
| Create the Jira review backlog | `python tools/gen_jira_backlog.py > jira/backlog.csv`, then import the CSV |
| Publish without the footer | add `--no-banner` |

## How it maps to Confluence

- The root `pages/_index.md` updates the space home page. Each folder's `_index.md` is that section's parent page and gets an automatic "In this section" list. Other `.md` files are child pages.
- Front matter sets the title, labels (`handbook` is always added), and a DRAFT or APPROVED status lozenge. Pages get an automatic table of contents.
- Relative `.md` links become native Confluence page links. Fenced code blocks become code macros. Blockquotes starting `**Tenet:**` or `**Note:**` become info panels; `**Warning:**` or `**Anti-pattern:**` become warning panels.
- Page titles are the identity. Renaming a title creates a new page; the old page is left alone.

## Safety

- The script only creates pages and updates pages whose titles match files in this repo. It never deletes or archives anything.
- It asks for confirmation before writing (`--yes` skips it, for CI).
- Credentials live in environment variables or `.env` only. Use a dedicated token and revoke it when done.
- Edits made directly in Confluence to managed pages are overwritten by the next `apply`. Treat the repo as the source of truth.

## Authoring

Read `docs/authoring-guide.md`: file format, the content bar, the standard page shape, and the fixed page tree. To add a page, create the file with front matter and run `validate`.

## Optional: publish through an AI/MCP client

See `docs/run-with-atlassian-mcp.md`.

## Troubleshooting

| Symptom | Likely cause and fix |
|---|---|
| `space 'KEY' not found` | Wrong key, or the account cannot see the space. Check the key in the space URL. |
| HTTP 401 | Wrong email or token, or token revoked. Create a new token. |
| HTTP 403 | The account lacks "Add pages" permission in the space. |
| HTTP 400 on a page | Run `validate`; if it passes, `render` that page and inspect the HTML. |
| Duplicate title error | Titles must be unique across the whole handbook (a Confluence space rule). |
