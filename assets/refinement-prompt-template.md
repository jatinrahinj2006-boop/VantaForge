# Refinement Prompt Template

Use this template when passing a fully built component system to an AI for animation and physics fixes.

---

## Current State Summary

Provide a high-level description of what exists:

- Framework and stack used
- Page sections and components built
- Animation libraries or CSS approaches used
- Current animation state (none, basic, partial, broken)

---

## Visual Reference Description

Describe what the page should look like and feel like:

- Hero section appearance and feel
- Expected motion behaviors
- Interaction patterns
- Transition timings
- Visual style (dark mode, glassmorphism, etc.)

---

## Silent Bugs List

Document each bug with reproduction and expected behavior:

### 1. Z-index Layering Bug
- **Description**: Element renders behind another despite correct z-index value
- **Files affected**: [list files]
- **Expected**: [expected behavior]
- **Actual**: [actual behavior]

### 2. Missing Animation Trigger
- **Description**: Animation declared but never fires
- **Declaration location**: [file:line]
- **Trigger**: [what should trigger it]
- **Actual**: [what happens instead]

### 3. Parallax Not Moving
- **Description**: Parallax container is static on scroll
- **Expected**: [expected movement]
- **Actual**: [actual behavior]

### 4. Stagger Simultaneous Fire
- **Description**: All stagger items animate at once instead of sequentially
- **Expected**: [expected stagger timing]
- **Actual**: [actual behavior]

---

## Fix Instructions

> Treat the animation system as one interconnected system, not individual patches.
> Changes in one area may affect others. Consider timing chains, physics dependencies, and event listener attachment order.

- Verify all event listeners are attached
- Confirm IntersectionObserver targets are visible when observed
- Test parallax by actually scrolling
- Verify stagger delays are non-zero and incremental
- Check z-index creates proper stacking context

---

## Output Format

Return only the changed files with:

- Full file content for each changed file
- Preserve all layout and component structure
- Do not add new features, only fix bugs
- Include comments explaining fix only where non-obvious

---

## Cinematic Layer Debug

Document the full layered system for cinematic hero sections.

### Z-index Layer Map

List each element and its intended layer:

| Element | Intended Layer | CSS Variable | Expected Visual |
| --- | --- | --- | --- |
| Hero video background | Background (0) | --z-background | Behind all content |
| Hero gradient | Background (0) | --z-background | Overlay on video |
| Parallax midground | Midground (10) | --z-midground | Moves with scroll |
| Glass overlay | Overlay (30) | --z-overlay | Frosted on top |
| Hero content | Content (20) | --z-content | Above background |
| Navigation | System (40) | --z-system | Fixed on top |

### Glass Surfaces

List each glass element and what content sits behind it:

- Glass element: [name]
- Background content: [what visual is behind it]
- Contrast check: [pass/fail]
- Issue: [if any]

### Video Asset Status

Track video loading and playback:

- File size: [under 3MB?]
- Formats: [webm + mp4?]
- Poster: [image path]
- Autoplay: [working?]
- Loop: [seamless or jump-cut?]
- Reduced-motion: [pauses?]

### Animation Sequence

Expected timing per layer:

| Layer | Animation | Delay | Duration |
| --- | --- | --- | --- |
| Video | instant | 0s | - |
| Gradient | fade in | 0.5s | 0.3s |
| Glass overlay | fade in + blur | 0.8s | 0.4s |
| Content | slide up | 1s | 0.5s |
| Navigation | fade in | 1.2s | 0.3s |

### Silent Bugs — Layers

Document layer-specific issues:

- **Layer out of order**: [which elements are rendering incorrectly]
- **Missing trigger**: [which animations are not firing]
- **Glass no background**: [which glass has flat/wrong background]
- **Video not playing**: [status and file details]
- **Contrast failure**: [text on video failing contrast]