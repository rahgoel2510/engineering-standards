# Navigation and journey design for the Cubic engineering standards site

Status: proposal for Rahul Goyal to approve. No page content has been written under this design yet.

## 1. What this document decides

This document decides how a reader moves through the Cubic engineering standards and governance site. It describes the top navigation bar, the left-hand menu, the fixed layout of each page, and the order in which each type of reader should read. Every later page will be written to fit this design, so the design comes first and the content follows.

## 2. Writing rules for every page

These rules come from Rahul Goyal's instructions. Each page must follow all of them, so a new graduate engineer with no knowledge of Cubic can read it.

1. Write in plain language. When the reader is a technical engineer, use the correct technical term, and explain it once in the same sentence or the next one.
2. Expand every acronym the first time it appears on a page, for example "software development life cycle (SDLC)". If an acronym's meaning is not confirmed, the page shows "meaning to be confirmed" and does not guess.
3. Make every sentence understandable on its own, without opening another page.
4. Start each sentence from the idea that the previous sentence ended with, so the reader never loses the thread.
5. Never invent a fact. A fact that nobody at Cubic has supplied (a number, an owner, a deadline, a meeting name, a checkpoint, a rule code) is not written. The page shows a visible marker, "Awaiting input from the owning team", in its place.
6. When a page teaches a reader to use an Amazon Web Services (AWS) feature, it ends that section with the public AWS documentation link, introduced as "To learn more, read the reference at this address". Example references: the AWS article on safe deployments at https://aws.amazon.com/builders-library/automating-safe-hands-off-deployments/ and the AWS Well-Architected guidance on safe deployment strategies at https://docs.aws.amazon.com/wellarchitected/latest/operational-excellence-pillar/ops_mit_deploy_risks_deploy_mgmt_sys.html.
7. Write every practice as a Cubic practice, using "we" and Cubic's own terms. Where a practice is inspired by public material, name only the public source.

## 3. Terms used in this document

| Term | Meaning | Status |
|---|---|---|
| SDLC | Software development life cycle: the stages work passes through from idea to running software | Confirmed |
| AI | Artificial intelligence | Confirmed |
| AWS | Amazon Web Services | Confirmed |
| CY26 Q4 | Calendar year 2026, quarter 4. Cubic names each quarter this way | Confirmed by Rahul |
| EWP | Engineering work plan | Confirmed by Rahul |
| ROM estimate | Rough order of magnitude estimate: an approximate size of the work, given as a range | Standard meaning |
| PI planning | Planning event held once per quarter. Meaning of "PI" | To be confirmed |
| EWR | Work item that the program team sends to engineering. Full words of the acronym | To be confirmed |
| UMB | A capability under which engineering work items are placed. Full words of the acronym | To be confirmed |
| SE | A person who decomposes requirements and also does the product manager and product owner job. Full words of the acronym | To be confirmed |
| SA | Solution architect | Confirmed by Rahul |
| ARC | Architecture Committee | Confirmed by Rahul |

## 4. The idea in one paragraph

Cubic already has a flow of work: planning each quarter, receiving an EWR, producing an EWP, designing and estimating, doing the engineering work, validating in the following quarter, and launching. This site follows that same flow from beginning to end. At every stage the site shows two things side by side: how the stage works today, and how it changes when artificial intelligence takes part. The journey of the whole site is therefore the shift from the current SDLC to an AI-first SDLC, on the flow Cubic already uses. Two other changes run through the same journey: the move from Azure to AWS, and the move toward AWS Kiro as the main AI tool.

## 5. The top navigation bar

The top bar has eight items. Each item answers one question that a reader asks in the order they ask it.

| Order | Label | Question it answers | What is inside |
|---|---|---|---|
| 1 | Start here | What is this site and where do I begin? | Purpose, how to read the site, glossary, and the choice of team or role |
| 2 | The journey | How does work move from idea to production? | Ten stages, in order (section 6) |
| 3 | Teams | What does my team do and what do I get from other teams? | Seven team pages (section 8) |
| 4 | Standards | What are the rules that protect each stage? | Standards grouped by the stage they protect (section 9) |
| 5 | AWS | How do we use and move to AWS? | Migration journey, service mapping, guardrails, learning path (section 10) |
| 6 | AI-first | How does AI change each stage? | AI-first SDLC, Kiro, GitHub Copilot, recipes, data rules (section 10) |
| 7 | Governance | How are big decisions made? | Architecture Committee, design reviews, decision records, exceptions (section 10) |
| 8 | Measures | How do we know it works? | Four levels of measures and who reviews them (section 10) |

## 6. The left menu under "The journey"

The journey menu lists the stages in the order work flows. A reader can therefore follow the menu from top to bottom and see the whole process once.

1. Quarterly planning (PI planning)
2. Receive work: the EWR
3. Plan the work: the EWP
4. Design and estimate: design document and ROM estimate
5. Organise the work: capabilities, work items and tasks
6. Build
7. Validate
8. Launch to production
9. Operate and support
10. Learn and improve

The names of stages 1 to 5, 7 and 8 come from what Rahul described. Stages 6, 9 and 10 are added so the journey covers the whole life of software, and Rahul approves or removes them.

## 7. The fixed layout of every stage page

Every stage page has the same sections in the same order. A reader who has learned one stage page can therefore read all ten.

1. **What this stage is for**: one paragraph in plain language.
2. **Who does the work**: the teams involved, taken from the team pages.
3. **What comes in and what goes out**: the inputs the stage needs and the outputs it produces.
4. **How it works today**: the current steps. The owning team supplies this text. Until then the page shows "Awaiting input from the owning team".
5. **How AI takes part**: the exact step where AI helps, which tool is used (Kiro or GitHub Copilot), and what the AI produces.
6. **Who decides**: the named role that accepts or rejects the AI's output, so accountability stays with a person.
7. **How we measure the stage**: the measures that apply, linked to the Measures section.
8. **Rules that apply**: the standards for this stage, listed in plain sentences.
9. **To learn more**: public references, including AWS documentation links where an AWS feature is taught.

## 8. The seven team pages

Cubic has seven teams: engineering, DevOps, servicing, solution architecture, system engineering, program, and AWS architecture. Each team page answers the same questions in the same order, so each team can see its place in the journey.

1. What the team is responsible for.
2. Which stages of the journey the team works in.
3. What the team receives from other teams, and what it hands to them.
4. How the team works today (supplied by the team).
5. How AI helps the team, stage by stage.
6. The measures the team is reviewed on.

The role of the system engineering team includes the product manager and product owner job, and its page says so in those words. The AWS architecture team is new, so its page begins with "Awaiting input from the AWS architecture team" until the team states its purpose.

## 9. The Standards section

The Standards section is organised by the stage each rule protects, and not by topic folders. A reader who is working on stage 6, Build, therefore finds every Build rule in one place. The topics already written (code review, testing, continuous integration and continuous delivery, security, observability, on-call, system design, scaling and reliability, reference architectures) are placed under the stage where they apply.

## 10. The other four sections

**AWS**
- Why Cubic is moving from Azure to AWS (awaiting input from leadership)
- The migration journey, in phases (the phases are a proposal)
- Azure to AWS service mapping
- AWS foundations: accounts and guardrails
- AWS learning path, by role
- Azure reference: what we are leaving

**AI-first**
- From today's SDLC to the AI-first SDLC, stage by stage
- Kiro: specifications, steering files and hooks (reference: https://kiro.dev/docs/specs/)
- GitHub Copilot: when to use it
- Kiro and GitHub Copilot together
- AI recipes: small tasks a person can try, each with the tool, what to check by hand, and the risk
- Rules for code, secrets and customer data in AI tools
- Adoption roadmap and fluency levels

**Governance**
- How a decision is classified: easy to reverse or hard to reverse
- The Architecture Committee
- Design review and Bar Raisers (an independent reviewer who applies the same standard to every review)
- Architecture decision records
- Exceptions to a standard
- Technology radar
- How a standard is proposed, approved and retired

**Measures**
- The four levels: engineering, delivery, process and people
- Who reviews which measures, and in which meeting (awaiting input from Rahul)
- The measure catalogue, filtered by level, audience and meeting
- DevOps Research and Assessment (DORA) measures, and the SPACE framework (satisfaction, performance, activity, communication and collaboration, efficiency and flow)
- How not to use measures, for example never to rank individual people

## 11. Reading order for each kind of reader

| Reader | Reads in this order |
|---|---|
| Software engineer | Start here, stages 5 to 8, Standards for Build and Validate, AI-first recipes |
| Software architect | Stages 3 to 4, Standards for design, Governance, AWS foundations |
| Principal engineer | Governance, stages 4 and 7, Standards, AI-first rules |
| Reliability and DevOps engineer | Stages 7 to 9, Standards for operations, AWS foundations, Measures |
| Engineering manager | The journey overview, team pages, Measures, AI-first adoption roadmap |
| Program manager | Stages 1 to 3 and 8, team pages, Measures |

## 12. What happens to the pages that already exist

The pages written so far were drafted with AI assistance. They contain rule codes (they had the form STD followed by an area and a number), numbers, thresholds and owners that no Cubic person has approved. Under rule 5 of section 2, each page will be audited once the navigation is approved. Every invented code, number or checkpoint is then either removed or shown as "Proposed, awaiting approval from the owning team". Pages that cannot meet the writing rules are rewritten before they appear in the new menu.

## 13. Questions that Rahul needs to answer

1. What do the letters EWR stand for?
2. What do the letters UMB stand for?
3. What do the letters SE stand for?
4. What do the letters PI stand for in "PI planning"?
5. What does the servicing team do, in one sentence?
6. What does "CSDs" stand for?
7. Decided by Rahul Goyal: the rule codes are removed completely. Standards are referred to by page title and statement.
8. Do you approve stages 6, 9 and 10, which I added to your described flow?
