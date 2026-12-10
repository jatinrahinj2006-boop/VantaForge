# Visual Contract

Adapt this contract to the project's platform and scope. Use the full version for substantial new builds and a short version for small changes. Write it before implementation and review it against the result.

Complete the relevant sections before implementation. Ground important decisions in user requirements, project evidence, platform conventions, accessibility, or research; not every detail needs a citation.

---

## Identity

Product name:
One sentence describing the product and its primary user task:
The first impression or feeling to create:
Target platform(s):
Primary success criteria:

---

## Assumption Contract

Use this only when the user prompt was vague or the user said "you decide."

Known from prompt:
Unknowns:
Questions asked:
Assumptions made:
Why these assumptions are reasonable:
What would change if the user corrects them:
Content disclosure plan: [which assumptions stay internal, which appear as labeled sample/demo content, and which use neutral placeholders]
Claims/actions that must not appear operational until verified or connected:

---

## Evidence-Based Design Decisions

### Color Palette
Primary background: [hex]
Chosen because: [specific research finding or user answer]

Primary text: [hex]
Chosen because:

Accent color 1: [hex] — used for: [CTAs / prices / highlights]
Chosen because:

Accent color 2: [hex] — used for: [italic display / secondary]
Chosen because:

What color this site must NEVER use and why:

---

### Typography
Display font: [name] — personality: [one word]
Chosen because: [what reference used it or what feeling it creates]

Body font: [name]
Chosen because:

Heading style: [mixed weight/italic? all caps? serif only?]
Chosen because:

Typography contrast plan:
- Family contrast: [same family / two families / display-only accent]
- Weight contrast: [which weights are used and where]
- Style contrast: [italic / condensed / uppercase / none]
- Scale contrast: [hero / section / card / metadata sizes]
Chosen because:

If using one font family only, explain why that is intentional and how hierarchy will be created without making every section feel the same:

---

### Assets & Imagery
First-viewport visual choice: [photograph / product render / real interface / illustration / 3D scene / intentionally text-led]
Hero asset or surface: [specific subject, description, source, or project screen; name the actual file when known]
Composition and prominence: [where it sits, how much visual space it gets, and how text/action remain readable]
Chosen because: [what it communicates at a glance]
Hero product signal: [what category-relevant evidence proves what this product is]
If no prominent image/media: [why that is the strongest product-fit choice, and what visible element carries equivalent specificity]

Supporting images: [style description]
What images this site must NEVER use: [stock photo clichés to avoid]
Image truth and provenance: [why major imagery belongs to this exact product; identify supplied, generated, licensed, or placeholder assets without implying generated media is real]
Fidelity target for core visual assets: [concept / illustrative / photorealistic / production-accurate / other; what user decision this fidelity must support]
How visual fidelity will be reviewed: [important silhouettes/details/views and who or what can verify them]
Fallback/loading plan: [useful fallback, stable sizing, and load priority for first-viewport vs below-fold media]
Platform asset constraints:
Why this medium is the strongest fit versus the other plausible choices:
If authentic assets are unavailable, what truthful concept visual or placeholder will be used:

---

### Readability
Text scaling/readability requirements:
Contrast and focus requirements:
Dark/light mode requirements:
Primary action and navigation discoverability:

---

### Visual Evidence
What the first screen/viewport visually proves:
What each major screen/section visually proves:
Where the strongest visual event happens:
What would make the page too generic or only atmospheric:

---

### Layout & Spacing
Layout density: [sparse / moderate / dense]
Chosen because: [audience signal from questions]

Spacing approach:
Key layout technique:

---

## Screens, Journeys & Components

Primary journey:
Key screens/views:
Navigation model:
Reusable components and variants:
States to design (loading, empty, error, selected, success, disabled):
Platform behavior (safe areas, keyboard, touch, orientation, responsive breakpoints):
Responsive review widths: [small / intermediate / large, plus widths around actual navigation or layout transitions]

---

### Motion
Motion intensity: [none / subtle / moderate / expressive]
Chosen because:
Focal moment: [the strongest product-specific movement, or why none is appropriate]
Motion hierarchy/choreography: [resting state; what moves first; supporting motion; what stays still]
Interaction feedback: [how taps, focus, navigation, and state changes respond]
Animation format/tool:
Timing/easing: [enough detail to implement the intended pace]
Reduced-motion behavior:
Static/loading fallback: [the complete usable state when animation/media fails or motion is reduced]
Performance and mobile constraints:
3D/interactive visual quality checks (if applicable): [model/asset fidelity, full required rotation/inspection range, pointer/touch/keyboard controls, scroll coexistence, context-loss recovery, and target-device performance]

---

## Review after implementation

Check only what applies to this product and platform:

- Can the intended user complete the primary task?
- Does the initial screen communicate the product and next useful action?
- Are component states, navigation, and recovery paths understandable?
- Is the visual system consistent while remaining specific to the product?
- Does the interface adapt to target screens and input methods?
- Are content, contrast, focus, text scaling, and motion accessible?
- Do key assets and external media load or fail gracefully?
- What is the highest-impact issue still open?
