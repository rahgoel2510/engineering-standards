# Animated blocks: syntax for authors

Four fenced blocks turn a page's text into an animated infographic on the site. The page keeps plain text in git. On GitHub (the `handbook/` export) the block shows as readable lines, because every field is a `key: value` line. On the site, with scripts off or in print, the same data shows as a static, readable diagram.

Write one block per diagram. Put a one-sentence lead-in before it and one sentence after it, so a reader who skips the diagram still follows the page.

## Rules that apply to every block

1. A line is `key: value`. Blank lines are ignored. Lines that start with `#` are comments.
2. Lists inside one value are separated by a pipe: `a | b | c`.
3. A repeated key (`stage:`, `quarter:`, `gate:`, `item:`, `option:`) starts a new entry. Lines indented by two spaces under it add fields to that entry.
4. Use plain words. Expand acronyms on first use in the lead-in sentence, not inside the block.
5. `link:` is a page path under `pages/`, for example `00-delivery-workflow/ewr-intake-and-triage.md`. A path that does not exist is dropped without an error.
6. `title:` is required. `caption:` is one sentence that says what the reader should notice.

## 1. `flow`: an end-to-end process with swimlanes

```flow
title: One EWR, start to finish
caption: Follow the work from the request to a running service. Click a stage for details.
lanes: Program team | Systems engineers and solution architects | Engineering | DevOps
stage: Receive the request
  lane: Program team
  icon: inbox
  purpose: The program team sends the EWR to engineering.
  owner: Program team
  artifact: The EWR
  gate: Engineering accepts it for planning
  link: 00-delivery-workflow/ewr-intake-and-triage.md
  detail: Optional longer text, shown when the stage is opened.
stage: Plan the work
  lane: Systems engineers and solution architects
  icon: plan
  purpose: Break the EWR into an engineering work plan.
  owner: Systems engineering team
  artifact: The EWP
  gate: Requirements are decomposed
  link: 00-delivery-workflow/ewp-engineering-work-plan.md
```

Fields on `stage:` (the text after `stage:` is the stage name):

| Field | Required | Meaning |
|---|---|---|
| `lane` | no | Must match one name in `lanes:`. Without lanes, all stages sit in one row. |
| `icon` | no | One of: inbox, plan, design, estimate, tasks, build, test, launch, run, learn, review, people, cloud, ai, shield, chart, doc, check, flag, code. |
| `purpose` | yes | One sentence. |
| `owner` | no | The team that does the stage. |
| `artifact` | no | What the stage produces. |
| `gate` | no | The check that must pass before the next stage. |
| `link` | no | Page path for "Read more". |
| `detail` | no | Extra sentences shown in the opened panel. |

Behaviour: the path draws in as the reader scrolls to it; a marker walks the stages; Play and Pause control the walk; clicking or pressing Enter on a stage opens its details; the Left and Right arrow keys move between stages. With "reduce motion" set, nothing moves by itself.

## 2. `timeline`: the quarter view

```timeline
title: The quarters overlap
caption: In CY26 Q4, engineering validates CY26 Q3 and works on CY27 Q1.
now: CY26 Q4
quarter: CY26 Q3 | Validate | Engineering makes this quarter's work ready for launch.
quarter: CY26 Q4 | Now | Engineering validates CY26 Q3 and works on CY27 Q1.
quarter: CY27 Q1 | Prepare | The scope is worked on now so teams are ready when it starts.
marker: CY26 Q4 | PI planning | One planning event per quarter.
```

`quarter:` is `label | short role | description`, in time order. `now:` must equal one quarter label. `marker:` is `quarter label | name | description` and shows as a flag at the start of that quarter. Add only markers you can state as fact.

## 3. `gates`: a pipeline of quality gates

```gates
title: A change on its way to production
caption: Each gate must pass before the change moves on. A failure stops it.
gate: Review | pass | At least one reviewer who is not the author approves.
gate: Tests | pass | Unit and integration tests pass.
gate: Security scan | fail | A secret was found, so the change stops here.
gate: Release | pending | The change goes out in small steps.
```

`gate:` is `name | state | description`. State is `pass`, `fail`, `pending` or `skip`. The marker walks the gates: it turns each `pass` green, stops at the first `fail` (red, with later gates dimmed), and leaves `pending` grey. A Replay button runs it again. An optional `outcome:` line is shown at the end, for example `outcome: Stopped. Fix the finding and run the pipeline again.`

## 4. `compare`: before and after, or option cards

Numbers (animated bars and counters):

```compare
title: Review time
caption: Smaller changes are reviewed sooner.
left: Before
right: After
item: Time to first review | 72 | 4 | hours
item: Changes waiting | 18 | 5 | changes
```

`item:` is `label | before number | after number | unit`. Bar widths are scaled within each item. Use only numbers you can source, and mark invented illustrations as examples in the caption.

Options (cards, no numbers):

```compare
title: Choose the AI tool
caption: Each tool fits a different kind of work.
option: Kiro | Works from a written specification. | Keeps requirements, design and tasks together | Needs a specification first
option: GitHub Copilot | Suggests code while you type. | Fast for small edits | No written specification by default
```

`option:` is `name | summary | strengths | limits`. Strengths and limits can each hold several points separated by semicolons.

## Animated navigation (no authoring needed)

- A progress rail on the right edge of every journey page shows the ten steps and fills as the reader scrolls.
- A mini-map of the ten steps sits at the top of every page that belongs to a step, with the current step pulsing.
- A "You are here" chip appears on every content page.
- Next and Previous step links fade between pages.

All motion stops when the reader's device asks for reduced motion, and all of it is hidden or flattened in print.
