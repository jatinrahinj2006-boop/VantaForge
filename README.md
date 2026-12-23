<p align="center">
  <img src="assets/logo.svg" alt="VantaForge Logo" width="520" />
</p>

# VantaForge

**Research-led UI/UX design, engineering, and automated visual QA skill for AI coding agents.**

VantaForge turns rough product ideas or existing AI-generated interfaces into intentional, accessible, verified products across web, mobile, and desktop—without forcing a single framework, aesthetic, or boilerplate template.

---

## About

Most AI UI prompts stop at generating pretty first-pass code—and miss broken responsive layouts, invisible scroll-triggered sections, failed webfonts, low contrast, fabricated copy, or generic "AI-slop" templates.

VantaForge fixes that by giving any coding agent a complete design-director workflow plus runnable verification tools:
- **Clarity before code:** Clarifies only consequential unknowns and researches comparable patterns before designing.
- **Stack-respecting:** Works in your existing codebase (React, Next.js, Vue, Svelte, vanilla HTML/CSS, iOS/Android) and extracts its existing **Design DNA** before touching styles.
- **Executable visual QA:** Runs static audits, Playwright multi-viewport screenshots (desktop, tablet, mobile, reduced-motion, scrolled midpoint, CTA hover), runtime console/network/font checks, and closed-loop score deltas (`history.json`).
- **Truthful UI:** Enforces real product evidence, honest demo/sample disclosures, and accessibility basics.

---

## Install Once (User Scope)

Requires **Python 3.10+** (and **Node.js + Playwright** only if you run live browser screenshot reviews).

```bash
git clone https://github.com/jatinrahinj2006-boop/vanta-forge.git
cd vanta-forge
python scripts/install_integrations.py --scope user
```

This installs VantaForge into your home directory so supported agents discover it across all projects:

| Target | User installation path | How to invoke |
| --- | --- | --- |
| OpenCode | `~/.config/opencode/skills/` and `~/.config/opencode/commands/` | Invoke `/vanta-forge <task>` or ask for UI work. |
| VS Code Copilot | `~/.copilot/skills/` | Ask for UI work or type `/` and select VantaForge. |
| Agent Skills-compatible runtimes (Codex, Antigravity, etc.) | `~/.agents/skills/` | Discovery and invocation depend on the runtime. |
| Claude Code | `~/.claude/skills/` and `~/.claude/commands/` | Use the skill or `/vanta-forge`. |

Choose specific agents with `--apps`:

```bash
python scripts/install_integrations.py --scope user --apps opencode,copilot
```

### Project-Scope Install (Including Cursor & Windsurf)

```bash
python scripts/install_integrations.py --scope project --target ../my-app --apps cursor,windsurf
```

Preview any install without writing files using `--dry-run`.

---

## Key Capabilities & Scripts

| Tool | Purpose |
| --- | --- |
| `scripts/extract_design_dna.py <path>` | Extracts existing stack, CSS variables, palette, fonts, radii, and breakpoints before redesigning. |
| `scripts/ui_static_audit.py <path>` | Catches missing image fallbacks, flat typography, missing states, missing `prefers-reduced-motion`, and AI-slop patterns. |
| `scripts/screenshot_review.mjs --url <url>` | Captures desktop/tablet/mobile/reduced-motion/scroll/hover screenshots and flags overflow, contrast, touch targets, broken fonts, console/network errors, and scroll-stuck `opacity: 0` elements. |
| `scripts/visual_score.py` | Scores screenshot + static reports out of 100 and outputs selector-level refinement prompts. |
| `scripts/refine_ui.py --project . --url <url>` | Runs the full audit + screenshot + score loop and tracks pass-to-pass score deltas in `history.json`. |
| `scripts/template_picker.py "<brief>"` | Suggests a workflow mode and adaptable category reference. |
| `scripts/graph_memory_engine.py` | Optional SQLite graph memory for recurring user taste preferences and project decisions. |

---

## Use VantaForge

Most compatible agents auto-select the skill from its description. You can also invoke it explicitly:

> Use the VantaForge skill to redesign this dashboard. Extract its Design DNA first, fix the highest-impact UX and mobile issues, and verify with the audit tools.

---

## Verify This Repository

```bash
python scripts/self_test.py --root .
python scripts/ui_static_audit.py . --exclude projects --exclude demo
```

---

## License

[MIT](LICENSE)
