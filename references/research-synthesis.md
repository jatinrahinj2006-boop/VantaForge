# Research Synthesis

Research should improve product fit and design judgment, not delay execution or produce a collage of copied references. Follow the adaptive workflow in `SKILL.md` and use `references/inspiration-directory.md` as a curated launchpad when it fits the task.

## When to research

Research is useful for new product concepts, unfamiliar categories, user-requested references, current design/system guidance, and high-impact product decisions. It is usually unnecessary for a narrow local fix when the existing interface and requirements provide enough evidence.

Before browsing, state internally (or briefly in the working notes):

- What decision needs evidence?
- Which platform, user, and workflow matter?
- What kinds of sources can answer that question?

## Select sources, don't tour the directory

1. Start with the relevant entries in `references/inspiration-directory.md`. Use the official platform/design-system source when platform behavior, components, accessibility, or implementation rules are in question.
2. Choose a small, relevant set: normally 2-5 sources across primary documentation and real product examples. Skip irrelevant entries. For a focused task, one or two sources may be enough.
3. Search the live web for recent examples or sources missing from the directory. The directory is a starting point, not a closed universe or a claim that its links are still current.
4. Inspect the actual source page or documentation, not only search snippets. Record the page title, URL, access date when useful, and the specific observation it supports.
5. Prefer primary sources for platform rules, components, fonts, licenses, and accessibility. Treat galleries and award lists as discovery tools, not authoritative implementation guidance.

Do not search a fixed number of times. Stop when the key decisions have enough evidence, new searches repeat known patterns, or the user/task does not justify more research. Never claim to have inspected a source that was not opened or otherwise available.

## What to extract

Capture only observations that may change a decision:

- User task, content hierarchy, and navigation model.
- Information density, spacing, responsive/adaptive behavior, and visual hierarchy.
- Component behavior and state handling, not just appearance.
- Typography roles, readable scale, and language/script support.
- Asset approach, product proof, trust signals, and meaningful motion.
- Platform conventions, accessibility requirements, technical constraints, and license/usage terms when using an asset or package.
- A pattern to avoid, and why it is a poor fit for this product.

Distinguish observed fact from interpretation. A screenshot can suggest visual hierarchy; it cannot prove the underlying behavior, accessibility, or performance.

## Synthesize into an original direction

For substantial builds, make a short research note:

```text
Decision being informed:
Sources inspected:
- [title](URL) — observed detail — why it matters here
Shared useful principles:
Product-specific opportunity:
What we will deliberately not reproduce:
Open uncertainty:
```

Translate source observations into principles tied to this product. Combine ideas from multiple relevant references with user requirements and project context. Do not assume the most common category pattern is the right answer, and do not reproduce a single reference's distinctive composition, copy, illustrations, imagery, logo, brand system, or exact component styling. A source's visual appearance does not grant permission to reuse its assets or code.

Good synthesis:

- "Keep the current task and its output visible together so people can compare revisions without losing context."
- "Use a compact filter rail for repeated desktop analysis, then move filters into a labeled sheet on small screens."
- "Place reservation details beside authentic venue imagery, with opening times and location easy to find on mobile."

Weak synthesis:

- "Make it look like [brand]."
- "Copy this exact page and change the colors."
- "Use a trendy palette because all the search results use it."

## Apply the evidence proportionately

Use a full note and an adapted Visual Contract for major new work. For audits, targeted fixes, and fast prototypes, keep findings short and only research unresolved issues. Major choices should be explainable by user needs, project evidence, platform guidance, accessibility, or research; minor choices do not need a citation trail.

Do not force category averages onto the design. Common patterns are hypotheses to test against the actual product, not defaults. Prefer a specific product truth over a fashionable convention.

## When browsing is unavailable

Use the repository, supplied materials, established platform conventions, and the user's requirements. Mark important assumptions and distinguish them from verified facts. Do not invent citations or imply current research was performed.

For substantial work, record a short fallback note:

```text
Research unavailable:
Evidence used instead: supplied brief / existing project / official local docs / established platform convention
Decisions that are inference rather than observed research:
What should be revisited when browsing is available:
```

Do not describe category conventions or memory as research findings. Keep the result useful: research unavailability is a limitation to disclose, not a reason to stop when the brief and local evidence are sufficient.
