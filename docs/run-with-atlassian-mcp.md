# Publishing through the Atlassian MCP (optional)

The primary path is the script (`tools/publish.py`), which needs no AI tool: see the README. This page is the alternative for people who prefer to publish through an MCP client that has the Atlassian connector (Jira and Confluence), for example Claude Code or Claude Desktop.

## Prerequisites
1. A Confluence space you can write to (for example key `ENGHB`). Spaces are created in the Confluence UI: Spaces, Create space. The MCP connector cannot create spaces.
2. The Atlassian connector authorized in your MCP client (OAuth in your browser; you never paste a password or token into chat).
3. This repository checked out where the MCP client can read files.

## Rules the client must follow
- Publish parents before children. The order is the tree order: folder `_index.md` first, then its children.
- The root `pages/_index.md` becomes the space home page (update the existing home page, do not create a duplicate).
- Titles must match the `title` front matter exactly (they are the idempotency key).
- Convert relative `.md` links to Confluence page links by title after the target pages exist.
- Never delete pages. Update a page only if its title already exists in the space.
- Run `python tools/publish.py validate` first; do not publish if it reports errors.

## A prompt you can paste
```text
Read handbook-as-code/docs/run-with-atlassian-mcp.md and docs/authoring-guide.md.
Run `python tools/publish.py validate`. If it passes, publish the pages in handbook-as-code/pages
to the Confluence space with key <SPACE_KEY> on <your-site>.atlassian.net using the Atlassian
connector: parents before children, root _index.md as the space home page, markdown body
format, labels from the front matter plus "handbook". Show me the tree and wait for my
confirmation before creating anything. Do not delete or overwrite pages that are not part of
this handbook. After publishing, list the created page URLs.
```

## Jira
Generate the review backlog and import it into a Jira project:

```text
python tools/gen_jira_backlog.py > jira/backlog.csv
```

Create the Jira project first (for example key `ENGHB`), then use Jira Settings, System, External System Import, CSV. With the connector you can instead ask the client to create the epics and tasks from `jira/backlog.csv` one by one.

## Known limits of the MCP path
- Page bodies are sent in markdown or Confluence HTML, so a few macros the script adds (status lozenge, table of contents, child-page list) may be simpler or absent. The script path gives the most faithful result.
- There is one create call per page (about 80), so expect it to take several minutes.
- The Atlassian connector can report a deprecated endpoint. If it does, remove and re-add the official connector from the connector directory.
