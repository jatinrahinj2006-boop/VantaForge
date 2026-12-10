# Graph Memory Engine

Use this when building AI-assisted apps that should remember what a user has learned, built, fixed, decided, or repeatedly used across sessions without injecting full conversation history into every prompt.

## Core Idea

Store durable user knowledge as a graph:

- Nodes: concepts learned, bugs fixed, code patterns used, architectural decisions, projects, milestones, preferences, constraints.
- Edges: relationships such as "learned while fixing", "used in project", "bug appeared in project", "decision affects project".

At prompt time, retrieve only relevant graph nodes and inject a compact memory block.

```text
[User memory]
Concepts learned: async/await, event delegation, useEffect cleanup
Bugs encountered: missing dependency array, off-by-one error
Patterns used: debounce wrapper, optimistic UI update
Decisions made: chose PostgreSQL over MongoDB
[/User memory]

Do not re-explain things already in User memory unless the user asks.
```

## Phase 1 Retrieval

Use keyword matching against:

- Current task
- Project name
- Active file names
- Framework/library names
- Recent errors
- User-provided tags

Score nodes higher when:

- Content matches current task keywords.
- Project ID matches the current project.
- Node was updated recently.
- Node has strong edges to matching nodes.
- Node type is high value for the task, such as decisions, bugs, patterns, and project architecture.

## Phase 2 Retrieval

Add embeddings with `pgvector`:

- Embed node content and compact metadata.
- Use cosine similarity for semantic retrieval.
- Combine vector score with graph score.
- Keep keyword matching as a fallback and precision booster.

Suggested hybrid score:

```text
score = semantic_similarity * 0.55
      + keyword_score * 0.25
      + project_match * 0.10
      + recency_score * 0.05
      + edge_score * 0.05
```

## Node Types

Use these initial node types:

- `concept`: user learned or practiced a concept.
- `bug`: user encountered or fixed a bug.
- `pattern`: user used a reusable implementation pattern.
- `decision`: user made a technical or product decision.
- `project`: project, app, repo, or product.
- `milestone`: completed feature, release, migration, or learning step.
- `preference`: recurring user preference or constraint.
- `architecture`: durable system structure, stack choice, or module relationship.

## Edge Relationships

Use these initial relationships:

- `learned_while_fixing`
- `used_in_project`
- `bug_appeared_in_project`
- `decision_for_project`
- `pattern_prevented_bug`
- `milestone_in_project`
- `depends_on`
- `similar_to`
- `supersedes`

## Extraction Contract

After each AI response, run extraction asynchronously. Do not block the main response.

Ask the extractor model to return strict JSON:

```json
{
  "nodes": [
    {
      "type": "concept",
      "content": "useEffect cleanup",
      "metadata": {
        "evidence": "User fixed a stale subscription by returning cleanup from useEffect.",
        "confidence": 0.86,
        "tags": ["react", "hooks"]
      }
    }
  ],
  "edges": [
    {
      "from_content": "useEffect cleanup",
      "to_content": "missing dependency array",
      "relationship": "similar_to",
      "weight": 0.4
    }
  ]
}
```

Extraction rules:

- Store durable knowledge, not every chat detail.
- Prefer concise nodes.
- Avoid sensitive personal data unless explicitly needed and permitted.
- Store uncertainty in metadata instead of inventing facts.
- Merge duplicates by normalized content, type, user ID, and project ID.
- Decay or supersede stale decisions rather than deleting them by default.

## Prompt Injection Rules

Use a compact memory block. Keep it under 300-800 tokens unless the task explicitly needs deeper architecture context.

Group by type:

```text
[User memory]
Projects: VantaForge skill, student habit tracker
Decisions: chose React/Vite starter for MVP; postponed Next.js/shadcn variants
Patterns used: screenshot QA, static UI audit, graph memory retrieval
Bugs encountered: missing PyYAML in local validator
[/User memory]
```

Then add:

```text
Use this memory to personalize help. Do not re-explain remembered concepts unless needed for the current task.
```

## Privacy and Safety

- Give users a way to inspect, edit, export, and delete memory.
- Separate user-level memory from project-level memory.
- Keep raw conversations out of prompts unless explicitly requested.
- Avoid storing secrets, credentials, tokens, private keys, or sensitive personal data.
- Allow per-project memory disablement.

## What Not to Store

Do not store these in memory nodes or edges:

| Category | Examples | Why |
| --- | --- | --- |
| API keys | `sk_live_...`, `AWS_SECRET_KEY=...` | Security risk if leaked |
| Auth tokens | JWT session tokens, `session_id=...`, cookies | Enables account takeover |
| Credentials | Passwords, OAuth secrets, SSH keys | Full account access |
| Email addresses | `user@example.com` | PII / spam target |
| Phone numbers | `+1-555-...` | PII |
| Full names | User real names | PII |
| Addresses | Physical mailing addresses | PII |
| Payment info | Credit card numbers, bank accounts | PCI compliance |
| Health data | Medical conditions, prescriptions | HIPAA / legal liability |
| Internal URLs | `https://internal.corp/...`, staging URLs | Security disclosure |
| Secrets in code | `const API_KEY = "..."` | Accidental exposure |
| Full prompts | System prompts with instructions | Prompt injection risk |
| Chat logs | Raw conversation transcripts | Bloats memory, low value |

If extracted content contains any of these, sanitize before storing:

```python
# Sanitize before storing
import re
SANITIZE_RE = re.compile(r"(sk_live_|AKIA|eyJ[A-Za-z0-9_-]+|[\w.-]+@[\w.-]+\.\w+)")

def sanitize_content(content: str) -> str:
    return SANITIZE_RE.sub("[REDACTED]", content)
```

Do not extract from content that the user explicitly marked as private or confidential.

## Product Fit for VantaForge

For UI generation, memory should capture:

- Preferred stacks and design systems.
- Visual dislikes and palette constraints.
- Repeated project architecture decisions.
- Bugs repeatedly found during frontend work.
- Design patterns the user already understands.
- Completed projects and their structure.

This lets future UI prompts say, for example:

```text
[User memory]
Preferences: avoids generic purple SaaS gradients; likes dense operational dashboards
Patterns used: React/Vite starter, screenshot review, static design audit
Decisions: use project-specific UI over landing-page-first layout
[/User memory]
```
