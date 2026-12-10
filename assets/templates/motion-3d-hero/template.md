# Motion/3D Hero Template Blueprint

Use for: Three.js, React Three Fiber, Spline, Rive, Lottie, GSAP, scroll choreography, animated heroes, video-like concepts.

## First Viewport

- Product-relevant motion or 3D scene.
- Static fallback that still explains the product.
- Clear primary action.
- Reduced-motion behavior.
- Loading and failure states for canvas/embed/video.

## Required Planning

Before implementation, answer:

1. Is this code animation or an external video/asset?
2. What product truth does the motion reveal?
3. What should users see when motion is disabled?
4. What should users see if the asset fails?
5. What performance budget applies on mobile?

## Implementation Options

- CSS for small hover/focus/appear effects.
- Motion for React transitions and scroll reveal.
- Three.js/R3F for code-driven 3D.
- Spline for designer-authored interactive 3D.
- Rive/Lottie for lightweight exported animation.
- GSAP for complex timelines.

## Avoid

- Decorative floating objects unrelated to product.
- Blank canvas on first load.
- Autoplay video with no fallback.
- Scroll effects that break reading.

## VantaForge Checks

- Motion/3D Quality: nonblank, meaningful, fallback-ready.
- Product Signal: motion explains the product.
- Accessibility Basics: reduced-motion works.
- Responsive Polish: mobile performance remains acceptable.
