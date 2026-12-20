# Cubic design system for the portal

Observed on https://www.cubic.com/transportation. These are the colour and type tokens the portal uses
when built with `--theme cubic`. They are measurements of a public page, not an official brand guide.
Confirm them against the company brand guidelines before publishing anywhere official.

## Colour

| Role | Value | Used for |
|---|---|---|
| Navy (primary) | `#132B5A` | Top bar, hero, headings |
| Lime (highlight) | `#AADC24` | Primary button, hero emphasis, top-bar rule |
| Blue (secondary) | `#2C6DD8` | Links, secondary buttons, tabs, progress |
| Off-white | `#F7F8F9` | Page and panel backgrounds |

## Type and shape

- Headings: Red Hat Display. Body: Red Hat Text. Both fall back to system fonts if not installed.
- Primary button: lime fill, navy text, fully rounded (32px). Secondary: white, blue outline, 6px radius.
- Base spacing unit 4px. Cards use 6 to 12px radius.

## Logo

The logo file is deliberately not in this repository. It is a trademarked asset.

1. Get the approved file from the company brand guidelines.
2. Save it as `tools/themes/assets/logo.png` (or `.svg`).
3. Set `"logo_path": "tools/themes/assets/logo.png"` in `tools/themes/cubic.json`.
4. Build: `python tools/build_site.py --theme cubic`.

## Which theme where

| Where | Theme |
|---|---|
| Local review | `--theme cubic` |
| Public personal repo and its GitHub Pages | `neutral` (default) |
| Private company repo | `cubic`, with the official logo |

The Pages workflow runs the default build, so it stays neutral until the workflow is changed on purpose.
