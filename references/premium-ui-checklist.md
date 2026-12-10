# Premium UI Checklist

Use this before delivering frontend work.

## Specificity Gate

Answer these five questions before delivering any UI. All five must pass. If any fail, do not deliver:

- **Could this color palette belong to a completely different product type?** 
  If yes: research more and redesign with product-specific colors.

- **Could this typography choice work for a competitor in a different industry?**
  If yes: make it more specific to this product's emotional register.

- **Does the first viewport communicate what this product is quickly?**
  Use the headline together with a concrete product signal. For categories where imagery materially improves recognition or trust, that signal should be a prominent subject-specific image, render, or scene—not only a logo or decoration.

- **Is there any element that looks like it came from a template?**
  If yes: replace it with something specific to this product.

- **Are important choices grounded in user needs, project evidence, platform guidance, accessibility, or relevant research?**
  If no: identify what evidence is missing. Browse when that evidence would materially change the design; do not force research for a narrow, well-understood fix.

## First Impression

- The first viewport/screen makes the product, content, or next task understandable in a way that fits this experience.
- The interface avoids generic styling and structure that do not fit its users or domain.
- Primary actions are discoverable when the experience has an action; passive or exploratory experiences may have a different entry point.
- The initial screen gives a useful sense of what follows when the information architecture calls for it.

## Product Fit

- The layout and density fit the actual domain, user, task, and platform; do not assume a site's category determines one visual treatment.
- The page prioritizes user decisions and workflows over decorative sections.
- Labels, content, and sample data are specific to the user's idea.

## Visual System

- Typography has clear hierarchy and no viewport-width font scaling.
- Typography has a deliberate system. Use one family only when it fits the product, then create contrast through weight, scale, case, spacing, or style. Use two families or a display accent when the product needs a richer editorial, luxury, venue, portfolio, or cultural tone.
- Major page regions should not all sound the same typographically. Hero, section headings, cards, metadata, and CTAs need distinct roles.
- Spacing is consistent and purposeful.
- Palette has contrast, depth, and restraint; it is not one hue repeated everywhere.
- Images or media show the actual subject matter when users need to inspect it.
- The first-screen choice—media-led, text-led, data-led, workflow-led, or otherwise—fits the product and is verified at target screen sizes.
- Cards are not nested inside cards.
- Decoration does not substitute for useful product evidence or make the primary task harder to understand.
- Spacing, density, and section rhythm fit the content and usage context.
- Mixed typography is optional, not mandatory. Use bold/italic/display contrast only when it supports the idea.
- Two accent colors are optional. Use them only when they create useful hierarchy or cultural/product specificity.
- Let imagery bleed beyond its container only when that composition improves the visual story; do not force this as a universal style rule.

## Components

- Buttons, tabs, filters, controls, inputs, cards, and navigation have expected states.
- Icons are used for compact tool actions when available.
- Repeated items share stable dimensions.
- Dense data surfaces support scanning, comparison, and repeated use.

## Responsiveness

- Text does not overlap, clip, or overflow on mobile or desktop.
- Grids, boards, media, counters, and toolbars keep stable dimensions.
- Navigation and primary actions remain reachable on mobile.
- Inspect at least one intermediate/tablet width and at widths immediately around observed layout breakpoints; standard desktop and phone presets alone can miss wrapping and cramped controls.
- If the viewport cannot be resized or inspected, mark intermediate-width behavior unverified instead of claiming responsive coverage.
- Hero-scale type is reserved for true hero contexts, not compact panels.

## Content Truth and Prototype Honesty

- Separate user-provided/verified facts from assumptions in planning notes.
- Do not invent specific addresses, phone numbers, people, business histories, operating hours, prices, certifications, testimonials, service guarantees, or partner relationships to make a prototype feel complete.
- If illustrative content is needed, mark it visibly as sample/demo content or use neutral placeholders; a disclosure hidden only in a planning document is insufficient.
- Simulated actions (orders, reservations, payments, messages, uploads, saved data) are disclosed beside the action and in the resulting confirmation. Do not promise follow-up or fulfillment that the prototype cannot provide.
- A footer-only demo disclaimer does not contextualize realistic prices, countdowns, scarcity, availability, specifications, guarantees, queue positions, or other claims shown earlier. Avoid invented urgency and randomized social proof.
- Check that links, maps, phone actions, and other contact affordances do not lead users to fabricated or unrelated real-world destinations.

## First-Viewport Media Decision

- Explicitly decide whether the first viewport benefits most from photography, product imagery/render, a real interface/workflow, illustration, 3D, or a text-led composition.
- Judge the choice by category fit, user understanding/trust, available authentic assets, crop/composition, performance, licensing, and mobile behavior.
- Do not force photography when original illustration or a text-led composition is more truthful and effective. Do not substitute decorative art for product evidence when users need to inspect the actual offer or interface.
- If authentic assets are unavailable, use a clearly identified concept visual/sample asset or an original illustration; never imply generated or stock content depicts a real business, person, place, or product.

## Core Asset Fidelity

- When a particular object, product, person, place, or interface is central to the request, the asset is recognizable and sufficiently faithful for its intended use; visual presence alone is not enough.
- For an interactive model, inspect its important views, silhouette, proportions, material response, detail, controls, and the range of inspection promised to the user.
- Distinguish a production-accurate asset from a procedural/generated concept approximation. Disclose limitations when fidelity affects the user's decision.
- A successful canvas render, screenshot capture, or interaction check verifies technical behavior only; it does not by itself verify visual quality or subject fidelity.

## Accessibility Basics

- Color contrast is sufficient for primary text and controls.
- Focus states are visible.
- Interactive elements have usable target sizes.
- Semantic HTML is used where practical.

## Motion Quality

- Motion has a clear role in comprehension, hierarchy, identity, or feedback.
- Any focal animation feels product-specific; repeated generic reveals do not substitute for a considered motion idea.
- The focal element and primary action appear promptly, and motion never blocks reading or task completion.
- Reduced-motion mode preserves the complete content and a composed layout.
- Triggers, sequence, mobile/touch behavior, and external-media fallback have been observed in a running preview when available.

## Dark Mode (Optional)

- Text contrast remains readable on dark backgrounds (do not use #000000 on #ffffff-style dark backgrounds).
- Images and icons are not washed out; use PNGs with transparency, SVGs, or dark-mode-specific assets.
- Accent colors do not glow or halo against dark backgrounds; add subtle borders or shadows instead.
- Disabled or inactive states remain visible; avoid relying solely on opacity reduction.
- System preference is respected via `prefers-color-scheme: dark` or equivalent toggle functionality.

## Silent Bugs

These are visually wrong but throw no errors. Test actively, not just by inspecting code.

- Z-index hierarchy verified visually, not just in code
- All declared animations have confirmed triggers
- Scroll-based effects tested by actually scrolling, not just inspecting
- Stagger timing verified to be sequential not simultaneous
- Parallax verified to move on scroll
- Canvas/WebGL confirmed non-blank after load delay
- Hover states verified by hovering, not just CSS inspection
- IntersectionObserver targets confirmed visible and in DOM

## Cinematic and Layered UI

Test video, glass, and layered UI actively.

- AI video is muted, autoplays, loops cleanly with no jump cut
- Video has a static poster image fallback
- Video pauses when prefers-reduced-motion is active
- Glass surfaces have real content layered behind them
- Text over video passes 4.5:1 contrast on the brightest frame
- Z-index values use CSS variables, not arbitrary numbers
- isolation: isolate applied to major stacking sections
- No more than 2 glass surfaces visible in one viewport
- Layered typography tested on mobile (stacking context differs)
- Canvas or 3D embed is non-blank after 2s load delay

## Final Review Questions

- What would a user immediately understand this product does?
- What makes this design specific to this idea?
- Which element feels most generic, and can it be replaced with something truer?
- Does every section have the same typographic voice? If yes, introduce justified type contrast or simplify the layout.
- Does the mobile version still feel intentionally designed?
- Would a designer be able to tell which references inspired this without seeing a copy?

## Screenshot Review

For running apps, capture and inspect at least:

- Desktop: 1440 x 1000
- Tablet: 900 x 1100
- Mobile: 390 x 844

Also inspect any width near a layout transition (for example, just above and below a navigation or grid breakpoint). The listed sizes are a baseline, not a substitute for breakpoint checks.

Check:

- first viewport clarity
- horizontal overflow
- text clipping
- broken images
- tap target size
- section rhythm
- card nesting
- repeated generic layouts
- visual hierarchy at mobile width
