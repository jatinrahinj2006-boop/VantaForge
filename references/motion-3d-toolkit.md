# Motion and 3D Toolkit

Use this guide when animation, transitions, scroll effects, interactive visuals, 3D, or motion-asset hand-off is relevant. The aim is a deliberate experience, not a high animation count.

## Design the motion before choosing the library

Start with the user's task and the visual direction. Write a short motion plan for meaningful new work:

```text
Purpose: what motion communicates or makes feel tangible
Focal moment: the one most noticeable motion, if the product benefits from one
Sequence: what enters/moves first, what follows, and what remains still
Trigger: load, scroll, hover/focus, tap, gesture, or state change
Interaction feedback: what confirms the user's action
Intensity: quiet, expressive, or cinematic, and why it fits
Reduced motion: what changes when motion is reduced
Fallback/performance: usable static state and mobile/loading behavior
Tool: simplest fitting option and why
```

Let the user decide the intended feel only when that preference would materially change the direction. Infer implementation format from the request and available tools. Ask whether code, a delivered video, or an external authored asset is wanted only when the choice changes scope, needs user-provided material, or requires a tool the agent cannot use.

## Build a hierarchy, not a pile of effects

- Give the eye a clear resting state, then use motion to guide it toward the subject and primary action.
- For expressive sites, consider a signature hero or product moment that connects to the actual subject: reveal a real image, move through a designed composition, show a product in use, or animate a meaningful object. Use one strong idea, not simultaneous movement everywhere.
- Use small transitions to support that moment: clear state feedback, a restrained nav/menu transition, or a section transition that helps pacing. Do not add the same fade-up to every heading and card by default.
- Keep headlines, body copy, navigation, and primary actions readable and available immediately. Never make the user's first useful action wait for a long intro.
- Use motion to explain relationships, changes, progress, or feedback. Avoid perpetual loops, cursor parallax, marquee, overshoot, and scroll hijacking unless each has a clear product reason.
- Keep motion subordinate to reading and task completion in forms, dashboards, checkout, and dense data views.
- Make animation work with touch, keyboard focus, and reduced-motion settings; do not rely on hover alone.

## Choose an implementation

| Need | Good fit |
| --- | --- |
| Small hover, focus, pressed, loading, or CSS illustration motion | CSS transitions/keyframes or platform-native animation |
| React interface transitions and gestures | The motion library already used by the project; otherwise a light dependency only when it earns its cost |
| Complex coordinated timeline or scroll choreography | GSAP or the project's established equivalent |
| Interactive vector character or state-driven illustration | Rive |
| Exported, mostly self-contained illustration/explainer | Lottie, when it stays legible and lightweight |
| Designer-authored 3D hero or object | Spline, with a static fallback |
| Custom, state-connected 3D scene | Three.js / React Three Fiber when the project can support the bundle and rendering cost |
| Photorealistic or authored cinematic footage | Video, only when the source asset, rights, loading, and fallback are handled |

Prefer the project's existing stack. Do not add a library, smooth-scroll package, 3D canvas, or external embed for a simple effect. Use CSS/native transitions for simple feedback. Do not use GIF for page animation when video or vector alternatives are practical.

## Implementation quality

- Prefer `transform` and `opacity` for frequent animation; avoid repeatedly animating layout, large blurs, or expensive filters.
- Use intentional timing and easing. Keep control feedback quick; reserve longer timing for a focal reveal. Stagger only related items, in a sequence a person can perceive.
- Avoid hiding meaningful content in an initial state that can remain hidden if JavaScript, an observer, or a third-party script fails. Progressive enhancement should leave a complete static page.
- Use `prefers-reduced-motion` (and native platform accessibility settings) to remove parallax, large travel, looping, and scroll-linked effects; reveal the same information immediately with a calm transition or no transition.
- For video/3D/canvas, reserve dimensions to prevent layout shift, choose loading behavior appropriate to the first viewport, and provide a useful poster or static representation. Pause/deactivate nonessential motion when off-screen or when reduced motion is enabled.
- Keep every asset's provenance and usage rights clear. A tool hand-off must state what asset is needed, the intended composition, export format, fallback, and integration point.

## Review the motion in context

Verify on a running app or inspectable preview when available. Do not infer success from source code alone.

- Watch the first load: the subject and primary action should appear quickly, the sequence should feel intentional, and no content should flash invisible or arrive as an undifferentiated pile.
- Trigger every interaction and scroll effect. Confirm the actual visual result, timing, interruption, and end state.
- Check a narrow/touch viewport: motion must not crop its subject, block controls, cause overflow, or consume too much of the user's time.
- Check reduced motion: information and controls remain visible and the composition remains complete.
- Check loading/failure behavior for video, images, embeds, and canvases. Essential content must survive a failed external asset.
- Remove motion that does not improve comprehension, identity, hierarchy, feedback, or perceived responsiveness.

## External tool hand-off

If the editor cannot create the needed media, provide a concrete brief instead of pretending the asset exists:

```text
Tool: [Spline / Rive / Blender / video editor]
Purpose and focal subject:
Composition and visual style:
Camera/layers/materials (if relevant):
Motion sequence and interaction:
Duration and loop behavior:
Export format and target size:
Fallback asset/state:
Where and how the app will use it:
Accessibility, loading, and performance constraints:
```
