#!/usr/bin/env python3
"""Install VantaForge skills and lightweight adapters into supported agent projects."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path


SUPPORTED_APPS = {"cursor", "windsurf", "claude", "opencode", "copilot", "agents"}
DEFAULT_APPS = "cursor,windsurf,claude,opencode,copilot,agents"
COPY_IGNORE = shutil.ignore_patterns(
    "__pycache__",
    "*.pyc",
    "node_modules",
    ".code-review-graph",
    ".self-test-tmp",
    ".github",
    "demo",
    "projects",
    ".tmp-HANDOFF.md",
    ".tmp-handoff.json",
    "HANDOFF.md",
    "handoff.json",
    "package-lock.json",
    ".DS_Store",
    "*.egg-info",
    ".env",
    ".env.*",
)


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def install_cursor(target: Path, source: Path, dry_run: bool = False) -> list[Path]:
    skill_dest = install_skill_directory(target, source, ".cursor/skills", "Cursor", dry_run)
    rule_path = target / ".cursor" / "rules" / "vanta-forge.mdc"
    text = """---
description: Research-led UI/UX design and implementation for websites, web apps, mobile apps, dashboards, and interactive digital products.
globs:
alwaysApply: false
---

# VantaForge

Use this rule when the user asks to create, audit, or improve a web or mobile product interface that should feel useful and intentionally designed.

Read and follow the workflow in:
- .cursor/skills/vanta-forge/SKILL.md
- .cursor/skills/vanta-forge/references/premium-ui-checklist.md
- .cursor/skills/vanta-forge/references/research-synthesis.md

When invoked:
1. Inspect the project, identify platform and user goals, and clarify only consequential unknowns.
2. Map core user journeys, screens, states, and component needs.
3. Research relevant product patterns for new or unfamiliar work when web access is available.
4. Translate evidence into an original visual direction; do not copy references.
5. Implement using the existing platform and project conventions.
6. Review usability, responsive/adaptive behavior, accessibility basics, and visual quality.
7. Use web-specific audits only for web projects; report what was actually verified.
"""
    if not dry_run:
        write_text(rule_path, text)
    return [skill_dest, rule_path]


def install_windsurf(target: Path, source: Path, dry_run: bool = False) -> Path:
    skill_dest = target / ".windsurf" / "skills" / "vanta-forge"
    if source == skill_dest or source in skill_dest.parents:
        raise SystemExit("Refusing to install Windsurf skill inside the source skill directory.")
    if skill_dest.exists():
        print(f"Replacing existing installation at {skill_dest}")
        if not dry_run:
            shutil.rmtree(skill_dest)
    if not dry_run:
        shutil.copytree(source, skill_dest, ignore=COPY_IGNORE)
    return skill_dest


def install_claude(target: Path, source: Path, dry_run: bool = False) -> list[Path]:
    skill_dest = target / ".claude" / "skills" / "vanta-forge"
    if source == skill_dest or source in skill_dest.parents:
        raise SystemExit("Refusing to install Claude skill inside the source skill directory.")
    if skill_dest.exists():
        print(f"Replacing existing installation at {skill_dest}")
        if not dry_run:
            shutil.rmtree(skill_dest)
    if not dry_run:
        shutil.copytree(source, skill_dest, ignore=COPY_IGNORE)

    command_path = target / ".claude" / "commands" / "vanta-forge.md"
    command_text = """---
description: Use VantaForge to design, build, audit, or improve a web or mobile product UI.
argument-hint: [product idea, platform, or UI task]
---

Use the VantaForge skill for this task:

$ARGUMENTS

Follow the skill workflow: analyze the product idea, research comparable references when available, define a design direction, implement the frontend, audit desktop/mobile quality, and iterate until the result feels specific and premium.
"""
    if not dry_run:
        write_text(command_path, command_text)
    return [skill_dest, command_path]


def install_skill_directory(target: Path, source: Path, relative: str, label: str, dry_run: bool = False) -> Path:
    """Copy the complete skill directory to an agent's native skill location."""
    skill_dest = target / relative / "vanta-forge"
    if source == skill_dest or source in skill_dest.parents:
        raise SystemExit(f"Refusing to install {label} skill inside the source skill directory.")
    if skill_dest.exists():
        print(f"Replacing existing {label} installation at {skill_dest}")
        if not dry_run:
            shutil.rmtree(skill_dest)
    if not dry_run:
        shutil.copytree(source, skill_dest, ignore=COPY_IGNORE)
    return skill_dest


def install_opencode(target: Path, source: Path, dry_run: bool = False) -> list[Path]:
    skill_dest = install_skill_directory(target, source, ".opencode/skills", "OpenCode", dry_run)
    command_path = target / ".opencode" / "commands" / "vanta-forge.md"
    command_text = """---
description: Design, build, audit, or improve a web or mobile product UI with VantaForge
---
Load and follow the vanta-forge skill for this task. Treat the following as the user's product request:

$ARGUMENTS
"""
    if not dry_run:
        write_text(command_path, command_text)
    return [skill_dest, command_path]


def install_copilot(target: Path, source: Path, dry_run: bool = False) -> Path:
    return install_skill_directory(target, source, ".github/skills", "VS Code Copilot", dry_run)


def install_agents_standard(target: Path, source: Path, dry_run: bool = False) -> Path:
    return install_skill_directory(target, source, ".agents/skills", "Agent Skills-compatible", dry_run)


def install_user(target: Path, source: Path, apps: list[str], dry_run: bool = False) -> list[Path]:
    """Install once in a user's home directories for reuse across projects."""
    unsupported = sorted(set(apps) & {"cursor", "windsurf"})
    if unsupported:
        names = ", ".join(unsupported)
        raise SystemExit(
            f"User-scope installation is not configured for {names}. "
            "Use --scope project for these adapters, or install --apps agents for runtimes that discover ~/.agents/skills."
        )

    installed: list[Path] = []
    if "opencode" in apps:
        skills = install_skill_directory(target, source, ".config/opencode/skills", "OpenCode user", dry_run)
        command = target / ".config" / "opencode" / "commands" / "vanta-forge.md"
        if not dry_run:
            write_text(command, """---
description: Design, build, audit, or improve a web or mobile product UI with VantaForge
---
Load and follow the vanta-forge skill for this task. Treat the following as the user's product request:

$ARGUMENTS
""")
        installed.extend([skills, command])
    if "claude" in apps:
        skills = install_skill_directory(target, source, ".claude/skills", "Claude Code user", dry_run)
        command = target / ".claude" / "commands" / "vanta-forge.md"
        if not dry_run:
            write_text(command, """---
description: Design, build, audit, or improve a web or mobile product UI with VantaForge.
argument-hint: [product idea, platform, or UI task]
---
Use the VantaForge skill for this task:

$ARGUMENTS
""")
        installed.extend([skills, command])
    if "copilot" in apps:
        installed.append(install_skill_directory(target, source, ".copilot/skills", "VS Code Copilot user", dry_run))
    if "agents" in apps:
        installed.append(install_skill_directory(target, source, ".agents/skills", "Agent Skills user", dry_run))
    return installed


def parse_apps(value: str) -> list[str]:
    apps = [item.strip().lower() for item in value.split(",") if item.strip()]
    unknown = [app for app in apps if app not in SUPPORTED_APPS]
    if unknown:
        raise argparse.ArgumentTypeError(f"Unsupported app(s): {', '.join(unknown)}")
    return apps


def main() -> int:
    parser = argparse.ArgumentParser(description="Install VantaForge app integrations.")
    parser.add_argument("--target", help="Target project directory (required with --scope project).")
    parser.add_argument("--scope", choices=("project", "user"), default="project", help="Install into one project or your personal agent directories for reuse across projects.")
    parser.add_argument("--home", help="Override home directory for --scope user (useful for managed setups and tests).")
    parser.add_argument("--source", help="Source skill directory (defaults to this package; useful for testing).")
    parser.add_argument("--apps", type=parse_apps, help="Comma-separated targets: cursor,windsurf,claude,opencode,copilot,agents")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be created/replaced but make no filesystem changes.")
    args = parser.parse_args()

    if args.apps is None:
        args.apps = parse_apps("claude,opencode,copilot,agents" if args.scope == "user" else DEFAULT_APPS)

    if args.scope == "project" and not args.target:
        parser.error("--target is required with --scope project")
    if args.scope == "user" and args.target:
        parser.error("--target cannot be combined with --scope user; use --home to override the home directory")
    target = Path(args.target).resolve() if args.target else (Path(args.home).expanduser().resolve() if args.home else Path.home())
    source = Path(args.source).resolve() if args.source else skill_root()
    if args.scope == "project" and not target.exists():
        raise SystemExit(f"Target does not exist: {target}")

    if args.dry_run:
        print("[DRY RUN] Would install the following:")

    installed: list[Path] = []
    if args.scope == "user":
        installed.extend(install_user(target, source, args.apps, dry_run=args.dry_run))
    else:
        if "cursor" in args.apps:
            installed.extend(install_cursor(target, source, dry_run=args.dry_run))
        if "windsurf" in args.apps:
            installed.append(install_windsurf(target, source, dry_run=args.dry_run))
        if "claude" in args.apps:
            installed.extend(install_claude(target, source, dry_run=args.dry_run))
        if "opencode" in args.apps:
            installed.extend(install_opencode(target, source, dry_run=args.dry_run))
        if "copilot" in args.apps:
            installed.append(install_copilot(target, source, dry_run=args.dry_run))
        if "agents" in args.apps:
            installed.append(install_agents_standard(target, source, dry_run=args.dry_run))

    if args.dry_run:
        for path in installed:
            print(f"- {path}")
    else:
        print("Installed VantaForge integrations:")
        for path in installed:
            print(f"- {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
