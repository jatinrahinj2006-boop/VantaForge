# VantaForge Modes

Modes choose the workflow emphasis. They are optional lenses, not product categories the skill must force onto a project. If the user names a mode, follow it where relevant; otherwise infer a useful workflow emphasis or use the default adaptive workflow. State the choice briefly only when it helps the user.

## Mode Selection

Choose a mode to focus the workflow; it does not replace requirements discovery or platform adaptation. Modes can be combined when useful.

| Mode | Use When | Primary Output |
| --- | --- | --- |
| fast | User wants quick direction or first pass | Short questions, compact visual contract, focused build |
| audit-only | User has an existing UI, screenshot, or project | Issues, score, fix plan, refinement prompt |
| premium-build | Default for new polished interfaces on any platform | Requirements, proportionate research, visual direction, build, QA |
| cinematic | Brand/venue/launch page needs editorial motion, drama, or immersive visuals | Direction, motion spec, asset plan, visual QA |
| saas-dashboard | Operational SaaS, internal tools, analytics, CRM, admin | Dense product surface, states, navigation, data hierarchy |
| ecommerce | Product page, storefront, marketplace, booking commerce | Product inspection, variants, trust, cart/booking flow |
| portfolio | Designer, developer, studio, creator, agency | Work-first presentation, case studies, contact path |
| motion-3d | User asks for 3D, animation, scroll choreography, video, Spline, Rive, Lottie, GSAP | Motion/3D spec plus implementation or external-tool brief |
| handoff | User wants to continue elsewhere or pass context to another AI/human | `HANDOFF.md` or hand-off packet |
| memory | User wants persistent preference/project memory | Retrieve/store graph memory nodes and prompt block |

## Mode Rules

- Do not let a mode override the product idea. The mode changes process, not the brand, interaction model, or output structure.
- Do not force a named mode or starter template when the request does not fit; combine, adapt, or skip them.
- For vague prompts, run the questioning system before selecting a narrow template.
- For audit-only mode, do not rebuild first. Inspect, score, and propose targeted fixes.
- For cinematic and motion-3d modes, require reduced-motion and fallback behavior.
- Mode-specific first-screen priorities are heuristics. Apply them only when they serve the brief and intended users.
- For native mobile, adapt navigation, controls, safe areas, and validation to the target platform; web templates are references only.

## Template Mapping

When starting from scratch and a React/Vite starter is acceptable, use:

- `assets/templates/saas-dashboard/` for `saas-dashboard`
- `assets/templates/ecommerce-product/` for `ecommerce`
- `assets/templates/editorial-venue/` for `cinematic` or venue/editorial projects
- `assets/templates/portfolio-case-study/` for `portfolio`
- `assets/templates/motion-3d-hero/` for `motion-3d`

If no specific template fits, use `assets/react-vite-starter/` and adapt from the Visual Contract.
