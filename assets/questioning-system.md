# Pre-Build Questioning System

## Core Rule

Never read these questions verbatim.
Never ask the same questions for every product.
Never ask more than 3 questions.
Never use design jargon.

Before asking anything, think about the specific product the user described. Generate questions that are specific to that product and would visibly change the design.

If the prompt is very short or vague, read `references/vague-prompt-rescue.md` and create an Assumption Contract. Do not punish the user for not knowing design details.

## How to Generate the Right Questions

Step 1 - Identify what you already know:

- Product category: whisky bar, ryokan, fitness app, portfolio, AI tool, etc.
- Emotional signals: luxury, fun, professional, intimate, playful, serious.
- Audience signals: students, executives, tourists, designers, families.
- Reference signals: like Apple, like a spa, like a cinema poster.
- Primary action if stated: book, buy, subscribe, request invite, view work.

If fewer than two of these are known, the prompt is vague. Ask 2-3 rescue questions or make visible assumptions if the user says to decide.

Step 2 - Identify what you do not know that matters:

Ask: what single piece of information would most change the visual direction for this exact product?

Examples:

- Whisky bar: casual/accessible or exclusive/members-only?
- Fitness app: serious athletic performance or casual wellness?
- Ryokan: traditional/authentic or modern/design-forward?
- Portfolio: bold/experimental or clean/professional?

Step 3 - Generate 2-3 questions specific to this product.

Questions must:

- be answerable by someone with zero design knowledge
- visibly change at least one major design decision
- feel natural, not like a form
- reference the actual product, not generic "your site"

## Question Templates by Decision

Use these as starting points. Rewrite them for the specific product every time.

### Exclusivity vs Accessibility

Use when price/audience positioning is unclear:

"Is [product] meant to feel exclusive and members-only, or welcoming and accessible to anyone?"

Exclusive means dark luxury palette, extreme whitespace, photography-first, price shown late.
Accessible means warmer palette, clear pricing upfront, friendly photography, clear CTAs.

### Experience vs Transaction

Use when emotional register is unclear:

"Do you want visitors to feel something and be drawn in, or quickly understand what it is and take action?"

Feel means cinematic hero, editorial pacing, slow reveals.
Act means clear value prop above the fold, prominent CTA, fast-loading, information-dense.

### Traditional vs Contemporary

Use when aesthetic direction is unclear:

"Should [product] feel rooted in tradition and heritage, or modern and forward-looking?"

Traditional means serif typography, warm palette, historical imagery, slower motion.
Contemporary means sans-serif, cool or neutral palette, clean geometry, sharp motion.

### Personal vs Institutional

Use when brand scale is unclear:

"Is this a personal passion project or an established professional operation?"

Personal means founder story prominent, handcrafted feel, personal photography, informal tone.
Institutional means credentials and proof prominent, structured layout, formal typography.

### Animation Format Clarification

Use when the user mentions animation, video, motion, 3D, or any visual effect:

"Do you want the animation built with code (CSS/JavaScript) on the page, or an actual video/animation file that plays?"

- Code animation: Created in code, lightweight, interactive, no external file needed
- Video/animation file: AI-generated video, hand-off to After Effects/Blender/Spline, embedded like a video player

This is critical because it changes the entire implementation approach. Code animations are instant, self-contained, and editable. Video files require hosting, may autoplay issues, and need actual media files.

If the user says "I want something like [video reference]" or describes a realistic video-like effect, this usually means they want an actual video/animation file, not code animation.

### Reference Question

Ask this as the final question unless the user already gave a reference:

"Is there any website, brand, place, or even a feeling that you want this to remind people of? It can be completely unrelated to [product category]."

Examples:

- "Like a Rolls Royce showroom: quiet confidence"
- "Like a boutique record shop: passionate and curated"
- "Like The Economist: authoritative and dense"
- "Like a Japanese teahouse: calm and intentional"

## Strict Rules

1. Always address the product by name or type. Never say "your site" generically.
2. If the user's initial prompt already answers a question, skip it and ask fewer questions.
3. After getting answers, never ask more questions. Proceed to research.
4. Write the answers into the Visual Contract with explicit "because the user said X" notes.
5. If the user says "you decide" or "I don't know", make a confident specific choice and explain it.
6. If the prompt is vague and the user does not answer, write an Assumption Contract and continue. Never design from hidden assumptions.

## Example - Whisky Edinburgh

User says: "Build a website for a high-end whisky tasting experience in Edinburgh, Scotland."

Known: high-end is a luxury signal; Edinburgh implies heritage and Scottish context.

Unknown:

- Exclusive private club or accessible to tourists?
- Heritage-focused or modern whisky culture?

Ask:

"Before I start, two quick questions about the whisky tasting experience:

1. Is this more of an exclusive private experience, like a members club or appointment-only tasting, or welcoming to any whisky lover visiting Edinburgh?
2. Should it feel rooted in Scottish whisky heritage, like aged oak and candlelight, or more like a modern premium brand, like Aesop or Ace Hotel?"

## Example - Vague Restaurant

User says: "Make me a restaurant website."

Known: restaurant.

Unknown:

- cuisine/location
- audience/price level
- primary action
- emotional tone

Ask:

"Quickly shaping the restaurant direction:

1. Is this restaurant meant to feel like a special night out, a neighborhood favorite, or a fast casual place?
2. What food style or city should the design visibly belong to?
3. Should visitors mainly book a table, order online, or just understand the vibe first?"

If the user says "you decide", write an Assumption Contract and continue.
