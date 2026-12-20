# Branding

All branding comes from one file: `tools/brand.json`. It is read by the Confluence renderer, the static site builder and the GitHub export, so a change there appears everywhere.

| Key | Effect |
|---|---|
| `title` | Name shown in the site header and README |
| `byline`, `tagline` | Shown in the page footer and the site header |
| `disclaimer` | Shown in every page footer. Keep it while the repo is public |
| `accent` | Primary colour of the site header and hero |
| `logo_text` | Initials in the logo mark when no logo file is set |
| `logo_path` | Path to a logo file (PNG or SVG) copied into the site |
| `website` | Link on the title in the site header |

## Using the company brand
This repository ships with neutral branding. The company logo, colours and domain belong to the company, and a public personal repository must not present itself as an official company site. To brand it for internal use:

1. Do it in a **private** repository inside the company organisation.
2. Take the logo and colour values from the company brand guidelines or the brand team, not from scraping the website.
3. Put the logo under `assets/`, then set `logo_path`, `accent`, `website` in `tools/brand.json`.
4. Change `disclaimer` to the wording your communications team approves, or remove it for an official internal handbook.
5. Run `python tools/github_export.py` and `python tools/build_site.py`, commit, push.
