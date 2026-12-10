# Pattern Memory

This is the starter memory library for premium UI patterns. Use it to choose a product-specific structure before designing. Add to it over time when real projects reveal better patterns.

## SaaS Landing Page

Best for: B2B tools, developer tools, AI products, productivity software.

Use:

- First viewport with a real product surface, not abstract decoration.
- Clear role-based value: who it is for and what job it improves.
- Product proof near the top: workflow preview, integration logos, metrics, or customer signals.
- Section flow: product surface, use cases, workflow, proof, pricing or conversion.

Avoid:

- Generic "AI-powered platform" copy.
- Same-card feature grids without product specificity.
- Purple/blue gradient hero with no inspectable product.

## Operations Dashboard

Best for: CRM, analytics, logistics, finance, admin, internal tools.

Use:

- Left navigation, compact top filters, dense but calm data surfaces.
- KPI band plus table or board that shows the real workflow.
- Persistent actions for repeated tasks.
- Empty/loading/error states for every major data area.

Avoid:

- Oversized marketing typography inside the tool.
- Decorative cards around every region.
- Low-density layouts that force excessive scrolling.

## Ecommerce

Best for: product catalogs, marketplaces, brand stores.

Use:

- Inspectable product media early.
- Sticky filters or sorting for catalogs.
- Product cards with price, variant, availability, and trust cues.
- Cart or checkout entry always reachable.

Avoid:

- Lifestyle imagery that hides product details.
- Product grids with unstable card heights.
- Weak mobile filtering.

## Portfolio

Best for: designers, studios, developers, photographers, creators.

Use:

- Identity in the first viewport: name, specialty, strongest proof.
- Case-study preview with real work surfaces.
- Editorial rhythm: fewer stronger sections.
- Clear contact path without making the page feel like a sales funnel.

Avoid:

- Generic "creative developer" claims without proof.
- Floating cards for every section.
- Gallery layouts that crop important work.

## Restaurant or Venue

Best for: restaurants, cafes, hotels, events, local places.

Use:

- Real venue/product photography as the primary first-viewport signal.
- Reservation, menu, hours, location, and contact above or near the fold.
- Atmosphere plus practical details.
- Mobile-first action access: call, directions, reserve.

Avoid:

- Dark blurred hero images that hide the place.
- Decorative typography that harms readability.
- Hiding hours/location in the footer only.

## AI Tool

Best for: chat apps, automation tools, agents, copilots.

Use:

- Show the actual task flow: prompt, transformation, output, next action.
- Make trust and control visible: sources, review, permissions, rollback, privacy.
- Explain model behavior through interface affordances, not long copy.
- Include edge states: pending, reviewing, failed, needs approval.

Avoid:

- Magic-wand claims with no control model.
- Chatbox-only layout if the product is more than chat.
- Overusing sparkle language and abstract gradients.

## Mobile App Landing Page

Best for: consumer apps, wellness, travel, finance, education.

Use:

- Device mockups only when they show real screens.
- One clear habit/workflow loop.
- App store actions and social proof near the first screen.
- Mobile-first layout that still feels complete.

Avoid:

- Empty phone frames.
- Feature lists that do not connect to a user moment.
- Cropped screenshots that cannot be inspected.

## Pattern Memory Update Format

When a project teaches a reusable pattern, append:

```text
## Category

Best for:

Use:
- Pattern

Avoid:
- Failure mode

Example trigger:
- User request that should activate this pattern
```

## Documentation / Developer Tool Site

Best for: API docs, SDK docs, developer portals, technical reference.

Use:

- Left sidebar with collapsible sections.
- Persistent search bar (always visible, keyboard shortcut Cmd/Ctrl+K).
- Syntax-highlighted code blocks with copy button.
- Breadcrumb trail at the top.
- Version switcher for API/doc changes over time.

Avoid:

- Marketing hero at the top of docs.
- Missing code copy buttons.
- No keyboard navigation in sidebar.

Example trigger:
- "Document the API" or "Create developer docs"

## Pricing Page

Best for: SaaS conversion pages, subscription services.

Use:

- Toggle for billing period (monthly/annual) with savings highlighted.
- Clear recommended tier with visual highlight.
- Feature comparison table with checkmarks.
- Clear CTA per tier ("Start Free", "Get Started", "Contact Sales").
- FAQ below the comparison table.

Avoid:

- Hiding price until signup.
- Vague feature names ("Advanced features").
- Identical CTAs across all tiers.

Example trigger:
- "Add pricing page" or "Create subscription tier"

## Blog / Editorial

Best for: content-first products, company blog, technical articles.

Use:

- Readable line length (60-75ch).
- Clear author, publication date, and read time.
- Related articles at the bottom.
- Generous vertical rhythm between sections.
- Semantic heading structure (h1-h6).

Avoid:

- Full-bleed text without margin.
- Missing publication date.
- Autoplay media that distracts.

Example trigger:
- "Add blog section" or "Create editorial page"

## Empty States

Best for: Any app with data-dependent views (inbox, dashboard, settings).

Use:

- Explain why the view is empty (e.g., "No projects yet").
- Give one clear action to fix it (e.g., "Create your first project").
- Simple illustration only if it adds meaning.
- Keep copy short and direct.

Avoid:

- Blank white boxes.
- Generic "No data found" with no action.
- Decorative illustrations that confuse the message.

Example trigger:
- "What does the empty state look like?"

## Mixed Typography Headlines

Best for: editorial sections, travel, venues, luxury brands that need designed headings.

Use:

- Ultra-bold uppercase sans-serif on one line (e.g., "YOUR JOURNEY.")
- Italic serif in a DIFFERENT accent color on the next line (e.g., "Curated by AI.")
- The italic line typically uses muted olive, sage, or warm green — NOT gold
- Scale down with clamp() for mobile responsiveness

Rules:

- Never use two italic lines in a row
- The italic line must contrast visually from the primary accent
- Keep line heights tight (1.1-1.2) for the stacked effect

Example:

```html
<h2>
  <span className="font-sans font-black text-xl uppercase">YOUR JOURNEY.</span>
  <span className="font-serif italic text-sage block">Curated by AI.</span>
</h2>
```

Avoid:

- Two lines in the same style
- Both in gold/warm accent (reads as single-accent, less designed)

Example trigger:
- "Section heading needs more editorial depth" or "Bold + italic headline pattern"

## Edge-Bleeding Photography

Best for: timeline sections, itinerary rows, feature highlights.

Use:

- Set overflow: visible on the section container
- Extend the photo 80-120px past the right viewport edge
- Creates depth and implies there is more to discover
- Use with absolute positioning or negative margins

Example:

```css
.edge-bleed {
  overflow: visible;
}
.edge-bleed img {
  width: 120%;
  max-width: 120%;
  margin-left: -20%;
}
```

Rules:

- Mobile: disable bleed, use full-width card instead
- Only one edge-bleed per viewport (too many feels chaotic)
- Works best with vertical layouts

Avoid:

- Bleeding on mobile (causes horizontal scroll)
- Multiple bleeds in the same section

Example trigger:
- "Timeline with photos that extend past content" or "Itinerary with edge photos"

## Glassmorphism

Best for: layered interfaces where real content exists behind transparent surfaces.

Use:

- `backdrop-filter: blur() saturate()` for frosted glass effect
- Semi-transparent `rgba` background (not pure opacity)
- Subtle border: `1px solid rgba(255, 255, 255, 0.1)`
- Soft `box-shadow` for depth

Correct CSS:

```css
.glass {
  background: rgba(255, 255, 255, 0.08);
  backdrop-filter: blur(12px) saturate(180%);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 12px;
}
```

Rules:

- Minimum 4.5:1 contrast between glass content and background behind it
- Maximum 2 glass surfaces visible in one viewport
- Never stack glass on glass — creates visual confusion
- Glass must have real layered content behind it (not flat color)

Avoid:

- Glass on flat backgrounds (no layering benefit)
- Nested glass surfaces
- Over-applying glass — every card should not be glass
- Contrast failures on glass content

Example trigger:
- "Add a glass effect" or "Create frosted glass modal"

## Cinematic Hero (Video + Glass + Layers)

Best for: premium brands, luxury products, cinematic landing pages.

Use:

- Video background with poster fallback and reduced-motion support
- Layer stack: video → gradient → glass overlay → content → navigation
- Large serif typography for headline, sans-serif for body
- Smooth entrance animation per layer with staggered timing

Layer Stack Example:

```html
<section class="hero-cinematic">
  <div class="hero-video">
    <video autoplay muted loop playsinline poster="/poster.webp">...</video>
  </div>
  <div class="hero-gradient"></div>
  <div class="hero-glass-overlay"></div>
  <div class="hero-content">
    <h1>Headline</h1>
    <p>Subhead</p>
  </div>
  <nav class="hero-nav"></nav>
</section>
```

Animation Timing:

- Video: instant autoplay (0s)
- Gradient fade: 0.5s ease-out
- Glass overlay: 0.8s ease-out (300ms delay)
- Content: 1s ease-out (500ms delay)
- Navigation: 1.2s ease-out (700ms delay)

Avoid:

- Autoplaying video with sound
- Jump-cut loops (video should loop seamlessly)
- Glass overlay with flat solid background behind it
- Text contrast failures on bright video frames
- Video without poster fallback
- Ignoring reduced-motion preference

Rules:

- Text over video must pass 4.5:1 contrast on brightest video frame
- Always include static poster image
- Pause video when prefers-reduced-motion is active
- Keep video under 3MB

Example trigger:
- "Create a cinematic hero" or "Add video background with glass overlay"

## How to Choose a Pattern Without Being Told

When the user gives only a product idea, follow this sequence:

1. **Identify the primary user action**: booking, browsing, reading, buying, applying
2. **Identify the emotional register**: trust-building, excitement, calm efficiency, luxury, playfulness, authority
3. **Match to the closest pattern** in this library
4. **Check**: does the pattern feel specific to this product or could it be any product?
5. **Modify** the pattern based on research findings until it feels inevitable for this specific idea

The right pattern should feel like it could only work for this product. If it works equally well for something else — keep researching.

Example:
- Product: Luxury ryokan booking
- Action: Booking + discovery
- Emotional: Luxury, timeless, trust
- Pattern: Venue (editorial photos, reservation actions) + Cinematic Hero
- Specific: Uses Japanese editorial typography, warm cream palette, shows actual ryokan photos (not generic)

The pattern combination feels inevitable for this specific product.
