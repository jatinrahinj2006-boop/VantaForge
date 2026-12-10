# Dynamic Visual Evidence Gates

Use these gates where relevant for generated UI. Adapt them to the platform, product, and task; they prevent beautiful but unclear interfaces.

## Core Rule

Mood is not enough. A premium UI must provide visual evidence of what the product is, who it is for, and what the user can do.

These gates are dynamic. Do not hard-code one category's solution into another category.

## Product Signal Gate

The first viewport/screen should make the product, content, or primary task understandable through the most appropriate evidence for this specific experience. Depending on context, that evidence may be readable content, a working interface, data, a process, an image, an illustration, a physical object, or another useful signal. Choose based on user needs, task, platform, available assets, and trust requirements. Do not require imagery, a marketing hero, or a particular layout across all categories. Decorative branding alone is insufficient when the user needs concrete product or task evidence.

The signal can take forms such as:

- Restaurant/venue: dish, table, room, host, reservation moment, exterior, local atmosphere.
- SaaS/tool: actual product surface, workflow, dashboard, editor, output, integration.
- Portfolio: actual work, case study surface, medium/process, creator identity.
- Ecommerce: product close-up, variants, use context, inspection surface.
- Event/community: people, venue, activity, schedule, proof of gathering.
- Travel/place: location, room, view, map/detail, itinerary moment.
- Education: lesson surface, progress, instructor, student outcome.
- Mobile app: a recognizable task, useful content, or meaningful onboarding step rather than a decorative splash screen.

If the product category is different, define the signal before designing. A text-led first viewport is valid when it is the clearest product-fit choice, but its composition must still make the offer specific and tangible; record why no prominent media improves the experience.

Fail if the first viewport has no intentional, relevant signal or if a chosen signal is absent, misleading, or unusable. Verify the rendered first screen, not just the design notes.

## Asset Truth Gate

Every major image, video, 3D scene, illustration, or canvas must pass:

- It loads successfully.
- It is visible in the intended viewport.
- It belongs to the exact product/category/section.
- It is not generic filler when the section needs proof.
- Its source and status are honest: supplied, generated concept, licensed, or placeholder; do not imply generated/stock imagery depicts the real business, people, or product.
- Specific factual claims in surrounding copy (address, people, prices, hours, service promises, testimonials, credentials) are verified or visibly presented as sample/demo content. A private design note does not qualify as disclosure.
- It has a useful fallback when external or generated media fails; essential text and actions remain available.
- Key assets have appropriate loading and failure behavior for their platform and role.
- CSS background images have a background color or equivalent fallback.

Broken images, inappropriate visible error placeholders, empty canvases, unrelated stock imagery, and unexplained placeholder media block delivery. Useful alternative text for meaningful images is required and should remain available to assistive technology.

## Readability Gate

Atmosphere must not defeat usability.

Check:

- Body text can be read without zooming.
- Captions, nav, labels, and metadata are small only when they remain legible.
- Contrast is adequate for the amount of reading.
- Dark/cinematic pages still make CTAs discoverable.
- The page can be scanned in 5 seconds.

If the concept is intentionally quiet, keep the mood but increase text size, contrast, CTA clarity, or content density.

## CTA Discoverability Gate

Every page needs one primary user action unless the user explicitly asks for a passive art/portfolio page.

The primary CTA must be:

- visible in the first viewport or clearly reachable
- large enough to tap/click
- semantically clear
- visually distinct from metadata links

If the action is intentionally exclusive or subtle, it still must be findable.

## Visual Event Density Gate

A considered experience needs meaningful content and visual hierarchy, not arbitrary decoration. Introduce visual variation only when it helps comprehension, task completion, trust, or identity; some products are best served by dense information or a quiet text-led surface.

Across the page, include category-relevant variation such as:

- evidence that helps users understand the offer or task, in the form best suited to the product
- hierarchy and grouping suited to the content's importance and frequency
- relevant trust, status, feedback, or interaction cues when the task needs them
- no filler section added just to satisfy a visual formula

Do not solve this by adding decoration. Solve it by showing more truthful product evidence.

## Section Relevance Gate

For each major section, ask:

- What does this section prove?
- What visual evidence supports it?
- Could this section be removed without changing the story?
- Is the image/media specific to this section?

If a section is only mood text, replace or strengthen it.

## Prototype Truth Gate

For prototypes and static demos, inspect every action that appears to contact a business, place an order, pay, book, send a message, save information, or guarantee fulfillment.

- Confirm the action is connected to a real service before presenting it as operational.
- If it is simulated, disclose this next to the control and in its success state; do not promise a real reply, booking, order, payment, or stored record.
- Keep fabricated names, locations, contact details, biographies, testimonials, and operating facts visibly marked as sample content or replace them with neutral placeholders.
- Check that map, phone, email, and external links do not send users toward invented real-world details.

## Core Visual Fidelity Gate

Use this when a specific visual asset or rendered object is central to the requested experience or to a user's decision.

- Judge whether its silhouette, proportions, construction, materials, details, lighting, and recognizable identity fit the requested subject and quality bar.
- Inspect it at the size and angles users need; a technically nonblank canvas or successful load does not prove that the visual is convincing or useful.
- For interactive 3D, verify the promised range of motion and controls with pointer/touch and keyboard as appropriate. Check that movement exposes the views users expect, without blocking page scrolling or essential tasks.
- Prefer supplied or properly licensed production assets when faithful product inspection matters. A procedural or generated approximation is acceptable for a concept only when its limits are clear and it is not presented as an accurate production model.
- Verify performance, loading, reduced-motion behavior, non-3D fallback, and renderer/context recovery on target devices.
