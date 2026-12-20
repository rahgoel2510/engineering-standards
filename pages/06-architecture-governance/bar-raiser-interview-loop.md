---
title: Bar Raiser Interview Loop
labels: governance, bar-raiser, hiring, interviews
status: draft
owner: TBD
---

This page describes how an engineering interview loop works when a Bar Raiser takes the final round. It covers the competencies we test, question banks by level, a 1 to 4 scoring rubric with anchors, how notes are written, how the debrief runs, how disagreement is handled, candidate experience, fairness controls and the use of AI tools. It follows the program rules in [Bar Raiser Program Charter](bar-raiser-program-charter.md). Hiring law and HR policy are owned by HR and Legal; items marked TBD need their review before this page is used.

> **Tenet:** Hire on evidence, written down before anyone talks. A good loop is fair to the candidate and honest about the bar.

## In 60 seconds

- **Why it matters:** Unstructured interviews are noisy and let bias in. A weak hire stays for years, and a strong candidate lost to a messy loop is never seen.
- **What you do:**
    1. Give each of the six competencies a named interviewer.
    2. Ask structured questions from the bank for the target level.
    3. Score 1 to 4 and write evidence notes before the debrief.
    4. Let the Bar Raiser (an independent senior engineer) speak last and record a vote with evidence.
    5. Never use an AI tool to score a candidate or decide.
- **Start with:** [Bar Raiser Program Charter](bar-raiser-program-charter.md), for the program rules this loop follows.

## Why this matters

A hire stays for years. A weak hire costs the team in delivery and in morale. A strong candidate rejected by a messy loop is a loss we never see. Unstructured interviews are noisy and let bias in. A structured loop, written evidence and an independent final voice make decisions more consistent and easier to explain.

## The standard

| Level | Statement | Verified by |
|-------|-----------|-------------|
| Must | Every engineering loop assesses the six competencies in this page (technical depth, design, ownership, learning, AI-fluency, collaboration), with each competency owned by a named interviewer. | Loop plan in the hiring system |
| Must | Interviewers use structured questions from the bank for the target level, score with the 1 to 4 rubric and write evidence-based notes (what the candidate said and did), not impressions. | Interview feedback records |
| Must | Each interviewer submits written scores and notes before the debrief and does not see others' scores first. | Hiring system timestamps |
| Must | The Bar Raiser takes the final round and records a vote with evidence. A "no hire" vote holds the decision until it is discussed in the debrief. The exact decision rule is TBD with HR. | Debrief record |
| Should | The debrief follows the template in this page, runs the Bar Raiser last, and records disagreement and how it was resolved. | Debrief record |
| Must | Loops follow fairness and candidate-experience controls: same structure for same-level roles, adjustments on request, timely communication and respectful treatment. Legal and HR review of the loop is TBD. | HR review record (TBD); candidate survey |
| Must | Rules on AI tool use by candidates and by interviewers are published to both sides before the loop. The rules are TBD with HR and Legal. Until then, no AI tool may be used by an interviewer to score a candidate or to make the hire decision. | Candidate pack; interviewer training record |

## How it works

### Competencies

| Competency | What we look for |
|------------|------------------|
| Technical depth | Solid fundamentals, can write and read real code, explains trade-offs, debugs methodically |
| Design | Frames the problem, states assumptions and numbers, chooses and defends a design, names failure modes |
| Ownership | Takes responsibility for outcomes, finishes work, handles operations and incidents, raises problems early |
| Learning | Learns fast, accepts feedback, shows curiosity, updates a view when given evidence |
| AI-fluency | Uses AI tools well and safely: sets context, checks output, knows limits and data rules (see [AI-Assisted Software Development Lifecycle](../07-ai-engineering/ai-sdlc.md)) |
| Collaboration | Communicates clearly, disagrees without heat, helps others, writes clearly |

### Loop shape

| Round | Owner | Focus |
|-------|-------|-------|
| Screen | Recruiter or hiring manager | Role fit and basics |
| Coding / technical depth | Team interviewer | Technical depth, working code |
| Design | Senior interviewer | Design, trade-offs, scale |
| Ownership and collaboration | Manager or peer | Past work, conflict, operations |
| Final round | Bar Raiser | Raise-the-bar view across all six competencies, probing the weakest evidence |

The number and length of rounds is TBD with HR.

The flow below shows the five interview rounds and the written debrief that follows, with the Bar Raiser taking the final round and speaking last.

```flow
title: Interview loop and debrief
caption: Notes and scores are written before anyone talks; the Bar Raiser speaks last. Click a stage for details.
lanes: Interviewers | Bar Raiser | Debrief
stage: Screen
  lane: Interviewers
  icon: inbox
  purpose: Role fit and basics.
  owner: Recruiter or hiring manager
stage: Coding and technical depth
  lane: Interviewers
  icon: code
  purpose: Technical depth and working code.
  owner: Team interviewer
stage: Design
  lane: Interviewers
  icon: design
  purpose: Design, trade-offs and scale.
  owner: Senior interviewer
stage: Ownership and collaboration
  lane: Interviewers
  icon: people
  purpose: Past work, conflict and operations.
  owner: Manager or peer
stage: Final round
  lane: Bar Raiser
  icon: shield
  purpose: A raise-the-bar view across all six competencies, probing the weakest evidence.
  owner: Bar Raiser
  artifact: Written vote with evidence
stage: Written scores and notes
  lane: Debrief
  icon: doc
  purpose: Everyone submits scores (1 to 4) and evidence notes before the debrief, without seeing others' scores first.
  gate: All notes in before the debrief opens
stage: Debrief
  lane: Debrief
  icon: review
  purpose: The facilitator reads scores without names, interviewers speak in round order with evidence, and the Bar Raiser speaks last and gives the vote.
  owner: Facilitator
stage: Decision
  lane: Debrief
  icon: check
  purpose: The group agrees a decision, a level and follow-up, and the hiring manager records it; a no hire vote holds the decision until discussed.
  owner: Hiring manager
  artifact: Debrief record
```

The number and length of rounds is still to be set with HR.

### Question banks by level

These are examples to show the style. The real bank is kept by the program owner (TBD) and refreshed so questions do not leak.

| Level | Technical depth | Design | Ownership | AI-fluency |
|-------|-----------------|--------|-----------|------------|
| Junior (level TBD) | Implement and test a small function; explain the bug in a short snippet | Sketch a simple service with one data store | Describe a task you finished that was harder than expected | How do you check code an assistant gave you? |
| Mid (level TBD) | Review a pull request with a hidden concurrency issue | Design a notification service; state load and failure handling | Describe an incident you helped resolve and what changed after | When would you not use an AI assistant on a task? |
| Senior (level TBD) | Debug a slow query end to end; discuss indexing trade-offs | Design a multi-tenant API with isolation and rollout plan | Tell us about a system you owned through its worst day | How have you changed a team's use of AI tools, and how did you measure the effect? |
| Staff and above (level TBD) | Critique an existing architecture for hidden coupling | Lead a design with an ambiguous goal; define the decision and its reversibility | Describe a decision you reversed and how you found out | How would you set guardrails for agents in a sensitive workflow? |

Follow-up probes the Bar Raiser can use: "What did you personally do?", "What would you do differently?", "What did the data show?", "What was the cost of being wrong?".

### Scoring rubric (1 to 4)

Score each competency separately. Do not average to a decision; the debrief decides.

| Score | Label | Anchor |
|-------|-------|--------|
| 4 | Raises the bar | Clear, repeated evidence beyond the level; would lift the team in this area |
| 3 | Meets the bar | Solid evidence at the level with minor gaps; would perform well |
| 2 | Below the bar | Mixed or thin evidence; gaps that coaching might not close in a reasonable time |
| 1 | Well below | Little or no evidence, or evidence of a concern |

Example anchors for a score of 3 (level TBD):

| Competency | 3 looks like |
|------------|--------------|
| Technical depth | Writes correct code with tests; explains choices and complexity |
| Design | States assumptions and numbers; compares at least two options; names failure modes |
| Ownership | Gives specific examples of owning outcomes and fixing the root cause |
| Learning | Describes a recent skill learned and how; accepts a hint and uses it |
| AI-fluency | Describes a workflow with checks; knows data and security rules |
| Collaboration | Explains clearly; handles a disagreement with respect; credits others |

### Evidence-based notes

Notes record facts: the question, what the candidate said or did, and the competency it informs. They do not record guesses about personality, background or "culture fit".

```text
Interviewer: <name>        Round: <round>        Level: <level>
Competency: <name>
Question asked: <text from bank>
What the candidate said/did (facts, quotes where useful):
  - ...
  - ...
Evidence for the anchors (what supports a 3 or a 4):
  - ...
Gaps or concerns (with evidence):
  - ...
Score (1-4): _        Confidence (low/med/high): _
```

### Debrief process

The debrief runs as the last three stages of the flow above, and this template records it.
Debrief template:

```text
Candidate: <id>        Role / level: <TBD>        Date: <date>
Facilitator: <name>    Bar Raiser: <name>         Hiring manager: <name>

Scores (by competency, no names):
  Technical depth: ...   Design: ...   Ownership: ...
  Learning: ...          AI-fluency: ...   Collaboration: ...

Strongest evidence (facts):
  - ...
Biggest concerns (facts):
  - ...
Open questions and how they were answered:
  - ...

Bar Raiser vote: strong hire / hire / no hire / strong no hire
Reason (evidence): ...
Hiring manager view: ...
Disagreement: none / yes (describe)
Decision: hire / no hire / more evidence needed        Level: <TBD>
Follow-up (feedback to candidate, next step): ...
```

### Handling disagreement

- Name the competency in dispute and the evidence on each side.
- Ask for more evidence: a short extra interview focused on the gap, or a work sample if policy allows.
- If still unresolved, the Bar Raiser and the hiring manager take the case to a more senior engineering leader (TBD) who decides and records the reason.
- The Bar Raiser's dissent stays on the record either way.

### Candidate experience

- Tell the candidate the format, length and what each round tests, in advance.
- Start on time, introduce yourself, give a clear task and room to think.
- Offer reasonable adjustments on request and without question.
- Give timely, respectful communication, and feedback where policy allows (TBD).
- Ask for candidate feedback after the loop and review it quarterly.

### Fairness and bias controls

- Same structured questions and rubric for the same level.
- Scores written before discussion; no anchoring on the first speaker.
- Interviewers trained and calibrated (see the charter).
- Notes limited to evidence; no comments on protected characteristics, accent, appearance or family situation.
- Look at pass rates by stage and source, in aggregate, for patterns (method TBD with HR).
- Bar Raisers come from outside the hiring team; the conflict rule applies.

### Legal and HR review

Questions, rubric, data retention, adjustments, feedback policy and any work-sample rules need review by HR and Legal before this page is used in production. Status: TBD.

### AI tools in interviews

| Who | Rule |
|-----|------|
| Candidates | TBD with HR and Legal. Options to decide: forbidden in all rounds; allowed in a named round with disclosure; allowed everywhere with the tool shown on screen. Whatever is chosen is stated in the candidate pack. |
| Interviewers | May use AI to prepare question variants from the bank and to tidy their own notes after the interview (rule TBD). Must not use AI to score a candidate, to decide, or to put candidate personal data into an unapproved tool. |

The AI-fluency competency can be assessed by discussion of the candidate's past workflow, or by an allowed live exercise once the rule is set.

## Trade-offs and decisions

| Option | Use when | Avoid when | Cost |
|--------|----------|------------|------|
| Bar Raiser as final round | Senior and staff roles | High-volume entry-level hiring | Scheduling time |
| Bar Raiser sampling at junior levels | High volume | Bar drift is suspected | Less coverage |
| Work-sample task | Need evidence of real work | Candidate time is a burden | Fairness and time cost |
| Panel debrief | Calibrating a new team | Delay matters | Slower decisions |

## Anti-patterns

> **Anti-pattern:** Deciding in the hallway. If the decision is made before notes are written, the notes become a justification, not evidence.

- **Culture fit.** Rejecting for "not like us". Score the six competencies only.
- **Trivia questions.** Questions that test memory, not skill.
- **Leaked bank.** The same questions for years.
- **Anchoring.** The loudest early voice sets the outcome.
- **Interviewer AI scoring.** Letting a tool decide on a person.
- **Unexplained no hire.** A vote without written evidence.

## Review questions

- Does each competency have an owner in this loop?
- Were all notes and scores submitted before the debrief?
- Is every score backed by evidence in the notes?
- Did the Bar Raiser speak last and record a vote with a reason?
- Was the candidate told what to expect and given a timely decision?
- Did HR and Legal review the current version (TBD)?

## Related pages

- [Bar Raiser Program Charter](bar-raiser-program-charter.md)
- [Bar Raiser Practice Audits](bar-raiser-practice-audits.md)
- [Bar Raising](bar-raising.md)
- [AI-Assisted Software Development Lifecycle](../07-ai-engineering/ai-sdlc.md)
- [AI Adoption Policy](../07-ai-engineering/ai-adoption-policy.md)
- [Roles and Responsibilities](../00-delivery-workflow/roles-and-responsibilities.md)
