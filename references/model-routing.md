# Model Routing

Use this when the user permits multiple agents, models, or delegated work. The goal is to assign each task to the model or agent most likely to do it well, while keeping the final design coherent.

## Routing Principles

- Keep one lead design director responsible for the final direction.
- Delegate bounded work with clear outputs.
- Do not let multiple agents rewrite the same files at the same time.
- Prefer parallel research and critique; keep final integration local.
- Treat free or smaller models as assistants for extraction, summarization, and alternatives, not as final taste arbiters.

## Role Map

| Role | Best model traits | Output |
| --- | --- | --- |
| Research scout | fast browsing, summarization, source discipline | Comparable products, patterns, risks, links |
| Product strategist | strong reasoning, product sense | Audience, promise, workflow, content hierarchy |
| UX architect | structured thinking, interaction design | Screens, sections, navigation, states |
| Visual critic | strong visual judgment, screenshot understanding | Design flaws and improvement priorities |
| Frontend builder | strong coding, project understanding | Implementation patch |
| QA reviewer | detail-oriented, browser/tool use | Bugs, responsive issues, missing states |
| Accessibility reviewer | detail-oriented, WCAG knowledge | Contrast failures, missing alt text, focus state gaps, semantic HTML issues |

## Tool Access Requirements

Verify tool access before delegating a role:

| Role | Required tools |
| --- | --- |
| Research scout | web search, browsing |
| Frontend builder | filesystem, terminal |
| QA reviewer | browser/Playwright |
| Visual critic | image/screenshot input |
| Accessibility reviewer | static analysis, browser inspection |

## Suggested Task Packets

Research packet:

```text
Find 5-8 current references for this product category. For each, capture first-viewport structure, navigation model, visual language, useful interaction patterns, and what not to copy.
```

UX packet:

```text
Turn this product idea and research synthesis into a screen/section plan with primary workflows, states, and mobile behavior. Do not write code.
```

Visual critique packet:

```text
Review these screenshots against the Premium UI Checklist. Prioritize issues that make the interface generic, unclear, cramped, or unpolished.
```

Frontend packet:

```text
Implement the approved design direction in the existing frontend stack. Own only these files: [list files]. Preserve existing conventions and do not rewrite unrelated code.
```

QA packet:

```text
Run static audit and browser/screenshot checks. Report concrete issues with file paths, viewport, and reproduction details.
```

## Model Selection Heuristics

- Use the strongest reasoning model for final product direction and integration.
- Use fast models for reference collection and first-pass extraction.
- Use visual models for screenshots, layout, overlap, contrast, and visual hierarchy critique.
- Use coding-specialized models for implementation and test fixes.
- Use local/free models only for non-sensitive, low-risk subtasks unless the user accepts quality tradeoffs.

## Final Integration

After delegated work returns:

1. Merge research into one original direction.
2. Choose one visual strategy.
3. Implement or integrate code in one pass.
4. Run the checklist and screenshot review.
5. Make the final refinement yourself or with one focused builder.

## Failure Handling

If a delegated agent returns empty, incoherent, or off-scope output, the lead director should:

1. Retry with a tighter packet (more specific instructions).
2. Absorb the role itself and complete the work directly.
3. Flag the failure in the hand-off with clear details.

Never silently continue with bad delegated output.

## Recommended Capability Assignments

Use this for dual-agent or multi-model workflows (e.g., initial layout generation + animation/system refinement):

| Task Category | Recommended Model Traits | Why |
| --- | --- | --- |
| Vision-to-code, layout, Z-index, spatial hierarchy | Multimodal model with strong spatial/layout fidelity | Accurate structural translation from visual references |
| Animation logic, viewport physics, system-level debugging | High-reasoning coding model | Strong reasoning for physics, timing, and interaction chains |
| Reference research and summarization | Fast browsing-capable model | Speed, source discipline, parallel fetching |
| Visual critique from screenshots | Vision-capable model | Direct image understanding, layout/contrast/overlap detection |

## Silent Bugs

Silent bugs are visually wrong but throw no errors. These require active testing, not just code inspection.

### Categories

1. **Z-index layering** - Rendering incorrectly despite correct CSS values
   - Check visually, not just in code (z-index can be overridden by stacking context)
   - Test: hover/interact and verify expected element is on top

2. **Animations declared but never triggered**
   - Missing scroll listener attachment
   - Wrong trigger element (e.g., wrong parent for `whileInView`)
   - `display:none` or `visibility:hidden` blocking `IntersectionObserver`
   - Test: actually scroll or trigger the event, don't just inspect code

3. **Parallax effects that are static**
   - Scroll handler detached or never attached
   - Event listener on wrong element
   - Test: scroll and observe movement

4. **Stagger animations firing simultaneously**
   - All delays set to 0 or same value
   - Missing stagger configuration
   - Test: sequence timing with actual animation playback

### QA Additions

- Test scroll-triggered animations by actually scrolling
- Verify parallax moves on scroll, not just inspecting the code
- Confirm canvas/WebGL is non-blank after load delay
- Check hover states by hovering, not just inspecting CSS rules
