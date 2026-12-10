# Project Hand-off Engine

Use this when a project needs to move from one AI session, model, editor, human teammate, or future self to another without losing context.

## Goal

Create a concise but complete hand-off packet that explains:

- what the project is
- what changed
- why decisions were made
- what still needs work
- how to run and verify the project
- what the next AI or human should do first
- what context should not be lost

The hand-off should replace raw conversation history. It should preserve meaning, not transcript noise.

## Hand-off Types

Use one of these modes:

- `session`: end-of-session summary for the next AI session.
- `agent`: task packet for another agent/model.
- `human`: readable status update for a teammate or user.
- `release`: delivery note with verification and known risks.
- `debug`: focused packet for a bug investigation.

## Required Sections

Every hand-off should include:

```text
# Project Hand-off

## Snapshot
Project, date, current goal, current status, owner, target receiver.

## Product Context
What this is, who it is for, core workflow, important constraints.

## Current State
What exists now, what changed recently, important files.

## Decisions
Key decisions and reasoning. Include rejected options when useful.

## Verification
Commands run, results, screenshots/reports, unverified areas.

## Open Work
Next tasks in priority order.

## Risks
Known issues, fragile assumptions, missing dependencies, blocked work.

## Next AI Instructions
Concrete instructions for the next assistant. Include what not to redo.

## Memory Updates
Durable facts that should be stored in Graph Memory Engine.
```

## Context Policy

Include:

- architecture and design decisions
- changed files and important untouched files
- commands run and their results
- user preferences and constraints
- active bugs and known risks
- links to screenshots, reports, or generated artifacts
- next-step instructions

Exclude:

- secrets, tokens, credentials, private keys
- raw chat logs unless explicitly requested
- irrelevant shell output
- stale plans that no longer reflect the project

## AI-to-AI Hand-off Style

Write directly to the next assistant:

```text
You are inheriting this project. Do not restart discovery from scratch. Read the changed files first, preserve existing user edits, run the listed verification commands, then continue with the open work in priority order.
```

This is stronger than a generic summary because it tells the next agent how to behave.

## Graph Memory Integration

After creating a hand-off, extract durable memory nodes:

- project milestones
- decisions
- bugs encountered
- patterns used
- preferences discovered
- architecture facts

Example memory block:

```json
{
  "nodes": [
    {
      "type": "milestone",
      "content": "Added Project Hand-off Engine to VantaForge",
      "metadata": {
        "tags": ["handoff", "ai-workflow"],
        "confidence": 0.9
      }
    }
  ],
  "edges": []
}
```

## Quality Bar

A good hand-off lets another capable assistant continue within 5 minutes.

Before finalizing, ask:

- Could the next assistant understand the goal?
- Could they run the project?
- Could they avoid repeating completed work?
- Could they see what remains risky?
- Could durable memory be extracted from this hand-off?
