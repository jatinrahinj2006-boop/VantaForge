# Initial Build Prompt Template (Cinematic Web Example)

Use this optional template when handing a visual direction or reference to a builder model for an initial web build. Adapt the stack below to the project's existing framework and conventions (never override an existing stack unless the user requests a migration).

---

## Tech Stack Declaration

> **IMPORTANT**: Confirm the target stack from the repository or user brief before prompting so the builder does not introduce unwanted dependencies.

Example greenfield cinematic web stack (replace with the project's actual stack when one already exists):

- Framework: [Existing stack, or e.g. React + Vite / Next.js App Router]
- Styling: [Existing styling, or e.g. CSS tokens / Tailwind CSS]
- Animation: [e.g. CSS transitions + Motion / Framer Motion / GSAP]
- Smooth Scroll: [Optional — e.g. native scroll or Lenis if warranted]
- Package Manager: [npm / pnpm / bun]

Stick to the declared stack for the build.

---

## Visual Aesthetic

Describe the overall look and feel:

- Color palette (primary, accent, background tones)
- Typography (headings, body, accent)
- Visual style (dark mode, luxury, minimal, etc.)
- Imagery style (photography, illustrations, 3D)

---

## Reference Image

Attach or describe the visual reference:

> [Paste reference image URL or describe the design]

Key visual elements to capture:
-

---

## Design Challenges (Hard Requirements)

The reference contains these distinct challenges. The build must address all four:

### Challenge 1 — Z-index Layering

- Multiple depth layers in the hero
- Text behind glass or images
- Proper stacking context isolation
- CSS variables for z-index: `--z-background`, `--z-midground`, `--z-content`, `--z-overlay`, `--z-system`

### Challenge 2 — Scroll Stagger

- Multiple items animate on scroll with sequential timing
- Each item must stagger by (index * 100ms)
- Use Framer Motion `staggerChildren` variants
- Test by scrolling — all must NOT appear simultaneously

### Challenge 3 — Parallax Rates

- Multiple layers move at different speeds on scroll
- Background moves slowest, content moves fastest
- Use Framer Motion `useScroll` + `useTransform`
- Test by scrolling — layers must visibly move at different rates

### Challenge 4 — Production Polish

- Responsive on mobile, tablet, and desktop
- Reduced-motion support (prefers-reduced-motion: reduce)
- No layout shifts on load
- All animations have proper timing and easing

---

## Output Requirements

Return:

1. Full project structure (Next.js 14 App Router)
2. All components with Framer Motion variants
3. Tailwind config with custom z-index variables
4. Lenis smooth scroll setup
5. Each challenge explicitly addressed in code

Do not include placeholder content or generic copy.