# Vague Prompt Rescue

Use this when the user gives a short, vague, incomplete, or low-context request such as:

- "make me a website"
- "build a cool landing page"
- "restaurant website"
- "AI app homepage"
- "portfolio site"
- "make it premium"

The goal is to turn a low-context prompt into a usable brief without forcing the user to write a perfect prompt. Examples below are question-writing aids, not mandatory product taxonomies or fixed design recipes.

## Detection

A prompt is vague when it lacks two or more of:

- product category
- audience
- location or market
- desired feeling
- offer or primary action
- reference/vibe
- content requirements
- stack or output format

## Rescue Flow

1. Infer what is safe to infer from the prompt.
2. Ask at most 3 product-specific questions.
3. If the user says "you decide", make confident assumptions.
4. Write an Assumption Contract before research.
5. Use research to confirm or correct assumptions.
6. Carry assumptions into the Visual Contract.

Do not block forever waiting for perfect information. Make assumptions visible, then proceed.

## Assumption Contract

Before research/design, write:

```text
Assumption Contract

Known from prompt:
- Product:
- Audience:
- Desired action:

Unknowns:
- Positioning:
- Emotional tone:
- Reference/vibe:

Questions asked:
1.
2.
3.

If unanswered, I will assume:
- Positioning:
- Tone:
- Audience:
- Visual direction:
- Content model:

Risk of these assumptions:
-
```

## Question Strategy

Ask questions that change design decisions. Avoid generic forms.

For vague restaurant/venue:

- "Is this meant to feel like a special night out, a neighborhood favorite, or a fast casual place?"
- "Should visitors book a table, order online, or just learn the vibe first?"
- "What city/culture/food style should the design visibly belong to?"

For vague SaaS/AI tool:

- "Who is this for: solo creators, teams, developers, students, or executives?"
- "Should it feel trustworthy and operational, or exciting and futuristic?"
- "What does the product actually do in one sentence?"

For vague portfolio:

- "Is this meant to win clients, get a job, or showcase personal work?"
- "Should the work feel experimental, refined, playful, or minimal?"
- "What kind of work should dominate the first screen?"

For vague ecommerce:

- "Is the product premium, practical, playful, or budget-friendly?"
- "What should shoppers decide first: style, price, size, taste, or trust?"
- "What makes this product different from a generic store?"

## Default Assumptions

When the user gives no answer:

- Choose a specific audience, not "everyone."
- Choose one primary action.
- Choose a product-specific visual direction from the user's goals, audience, platform, supplied assets, and available evidence. Category conventions are hypotheses, not rules.
- Use restrained motion.
- Choose imagery, interface, data, illustration, text, or another visual signal according to what best supports this product; do not assume photography is required.
- Avoid generic SaaS gradients, repeated cards, and one-font sameness.

## Output Rule

If the prompt is vague, the assistant must never jump straight into code. It must produce either:

- 2-3 sharp questions, or
- an Assumption Contract if the user already asked it to decide.
