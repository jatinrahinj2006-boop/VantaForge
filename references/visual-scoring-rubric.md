# Visual Scoring Rubric

Use this after screenshot review. The score is not a replacement for taste; it is a triage layer that makes UI quality visible and repeatable.

## Score Categories

Each category is scored from 0-10.

| Category | What It Measures |
| --- | --- |
| Product Signal | First viewport visually proves what the product/site is |
| Typography Hierarchy | Text roles are readable and differentiated |
| Image Truth | Images/media load, belong to the section, and have fallbacks/alt text |
| CTA Clarity | Primary action is findable, tappable, and semantically clear |
| Responsive Polish | No overflow, clipping, tiny targets, or broken mobile layout |
| Accessibility Basics | Contrast, alt text, focus/touch basics, readable sizing |
| Visual Event Density | Page has enough meaningful visual proof, not only text blocks |
| Specificity | Design choices could not be reused unchanged for another product |
| Motion/3D Quality | Motion/canvas/embed is meaningful, nonblank, and has fallbacks |
| Premium Feel | Overall polish proxy based on clarity, specificity, and issue severity |

## Blocking Thresholds

Treat these as blockers before delivery:

- Overall score below 75
- Product Signal below 7
- CTA Clarity below 7
- Responsive Polish below 7
- Any broken image, blank canvas, or severe overflow

## Scoring Philosophy

Prefer useful criticism over false precision.

A score should answer:

1. What is blocking delivery?
2. What should the AI fix next?
3. Is the UI improving across iterations?

## Command

```bash
python vanta-forge/scripts/visual_score.py --report vantaforge-screenshots/report.json --out vantaforge-screenshots/score.json --markdown vantaforge-screenshots/VISUAL_SCORE.md
```

