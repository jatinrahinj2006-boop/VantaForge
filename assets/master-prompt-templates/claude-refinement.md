# Animation & Polish Refinement Prompt

Use this optional template for a focused animation, layering, or polish refinement pass with a coding/reasoning agent.

---

## Rules (Read First)

1. **One prompt. All problems.** Do not split into multiple prompts.
2. **Fix in priority order** — each fix affects the others.
3. **Output changed files only.** Do not regenerate unchanged code.
4. **Preserve all layout and component structure.** Do not refactor for style.

---

## Codebase Context

Provide the current file structure and framework:

- Framework:
- Animation library:
- Styling:
- Smooth scroll:
- Key components:
- Current issues visible:

---

## Problems (Ranked by Priority)

### Priority 1 — Broken Foundation

This must be fixed first. If the foundation is broken, nothing else matters.

**Symptoms**:
- [Describe what's wrong with the base layer]

**Files affected**:
- [List files]

**Required fix**:
- [What must be done]

---

### Priority 2 — Parallax Not Moving

If parallax layers don't move on scroll, the cinematic effect fails.

**Symptoms**:
- [Which elements should move but don't]

**Files affected**:
- [List files]

**Required fix**:
- [Connect to scroll, verify Lenis initialized]

---

### Priority 3 — Stagger Timing

Items animate simultaneously instead of sequentially.

**Symptoms**:
- [Which items appear at once]

**Required fix**:
- [Add staggerChildren delay, verify index mapping]

---

### Priority 4 — Polish

Fine-tune for production quality.

**Symptoms**:
- [Minor timing, easing, or mobile issues]

**Required fix**:
- [Adjust timings, add reduced-motion, fix mobile]

---

## Output Format

Return only the changed files:

1. `[changed file 1]` — Full content
2. `[changed file 2]` — Full content
3. ...

Include comments ONLY where the fix is non-obvious.

---

## Verification Steps

After fixing:

1. Scroll the page — parallax must move at different rates
2. Refresh and scroll — stagger must fire sequentially
3. Check layers — z-index must render correctly
4. Mobile — no overflow, readable text
5. Reduced-motion — animations simplify or disable