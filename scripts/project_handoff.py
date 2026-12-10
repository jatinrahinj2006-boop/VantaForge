#!/usr/bin/env python3
"""Generate a portable project hand-off packet."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SKIP_DIRS = {
    ".git",
    "node_modules",
    ".next",
    "dist",
    "build",
    "coverage",
    ".turbo",
    "__pycache__",
}
IMPORTANT_NAMES = {
    "package.json",
    "README.md",
    "SKILL.md",
    "pyproject.toml",
    "requirements.txt",
    "vite.config.js",
    "vite.config.ts",
    "next.config.js",
    "next.config.ts",
    "tailwind.config.js",
    "tailwind.config.ts",
    "tsconfig.json",
}


def run(command: list[str], cwd: Path) -> tuple[int, str]:
    try:
        result = subprocess.run(command, cwd=str(cwd), text=True, capture_output=True, timeout=15)
        output = (result.stdout + result.stderr).strip()
        return result.returncode, output
    except (OSError, subprocess.SubprocessError) as error:
        return 1, str(error)


def read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def iter_project_files(root: Path, limit: int, max_depth: int = 8) -> list[Path]:
    files: list[Path] = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        rel_parts = path.relative_to(root).parts
        if len(rel_parts) > max_depth:
            continue
        if path.is_file():
            files.append(path)
        if len(files) >= limit:
            break
    return files


def important_files(root: Path, limit: int) -> list[str]:
    files = []
    code_extensions = {".jsx", ".tsx", ".py", ".ts", ".js", ".vue", ".svelte"}
    for path in iter_project_files(root, limit * 8):
        rel = path.relative_to(root)
        if path.name in IMPORTANT_NAMES or path.suffix.lower() in {".md", ".mdc", ".sql"} or path.suffix.lower() in code_extensions:
            files.append(str(rel))
        if len(files) >= limit:
            break
    return files


def file_tree(root: Path, limit: int) -> list[str]:
    lines = []
    for path in iter_project_files(root, limit):
        lines.append(str(path.relative_to(root)))
    return lines


def package_scripts(root: Path) -> dict[str, str]:
    package = read_json(root / "package.json")
    scripts = package.get("scripts")
    return scripts if isinstance(scripts, dict) else {}


def git_info(root: Path) -> dict[str, Any]:
    is_repo_code, _ = run(["git", "rev-parse", "--is-inside-work-tree"], root)
    if is_repo_code != 0:
        return {"is_repo": False}

    _, branch = run(["git", "branch", "--show-current"], root)
    _, status = run(["git", "status", "--short"], root)
    _, changed = run(["git", "diff", "--name-only"], root)
    _, staged = run(["git", "diff", "--cached", "--name-only"], root)
    _, recent = run(["git", "log", "--oneline", "-5"], root)
    _, remote_url = run(["git", "remote", "get-url", "origin"], root)
    return {
        "is_repo": True,
        "branch": branch,
        "status": status.splitlines() if status else [],
        "changed_files": changed.splitlines() if changed else [],
        "staged_files": staged.splitlines() if staged else [],
        "recent_commits": recent.splitlines() if recent else [],
        "remote_url": remote_url.strip() if remote_url else "",
    }


def load_config(path: str | None) -> dict[str, Any]:
    if not path:
        return {}
    return read_json(Path(path))


def list_section(items: list[str], empty: str = "None captured.") -> str:
    if not items:
        return f"- {empty}"
    return "\n".join(f"- {item}" for item in items)


def numbered_section(items: list[str], empty: str = "Define the next task.") -> str:
    if not items:
        return f"1. {empty}"
    return "\n".join(f"{index + 1}. {item}" for index, item in enumerate(items))


def markdown_handoff(data: dict[str, Any]) -> str:
    git = data["git"]
    package = data["package_scripts"]
    config = data["config"]
    verification = config.get("verification", [])
    open_work = config.get("open_work", [])
    decisions = config.get("decisions", [])
    risks = config.get("risks", [])
    memory_updates = config.get("memory_updates", [])

    git_status = git.get("status", []) if git.get("is_repo") else ["Not a git repository or git unavailable."]
    changed_files = git.get("changed_files", []) + git.get("staged_files", []) if git.get("is_repo") else []

    package_lines = [f"`npm run {name}`: {command}" for name, command in package.items()]

    decisions_text = "None captured."
    if decisions:
        decisions_text = "\n".join(f"- {item}" for item in decisions)

    return f"""# Project Hand-off

## Snapshot

- Project: {data["project_name"]}
- Generated: {data["generated_at"]}
- Mode: {data["mode"]}
- Current goal: {data["goal"]}
- Current status: {data["status"]}
- Target receiver: {data["receiver"]}
- Project path: `{data["project_path"]}`

## Product Context

{config.get("product_context", "No product context provided. Add a short product brief before handing this to another agent.")}

## Architecture

{config.get("architecture", "No architecture notes provided.")}

## Current State

Important files:

{list_section(data["important_files"])}

Recent or changed files:

{list_section(changed_files, "No changed files detected.")}

Project file sample:

{list_section(data["file_tree"])}

Git status:

{list_section(git_status)}

Recent commits:

{list_section(git.get("recent_commits", []), "No recent commits captured.")}

Package scripts:

{list_section(package_lines, "No package scripts found.")}

## Decisions

{decisions_text}

## Verification

Commands/results captured by user or agent:

{list_section(verification, "No verification commands recorded.")}

Suggested next verification:

{list_section(data["suggested_verification"])}

## Open Work

{numbered_section(open_work)}

## Risks

{list_section(risks, "No risks recorded.")}

## Next AI Instructions

You are inheriting this project. Do not restart from scratch. First read this hand-off, then inspect the important files above. Preserve existing user edits. Continue the open work in priority order. Do not redo completed decisions unless new evidence requires it.

{config.get("next_ai_instructions", "")}

## Memory Updates

Store these durable facts in Graph Memory Engine if persistent memory is enabled:

{list_section(memory_updates, "No memory updates provided.")}
"""


def suggested_verification(root: Path, scripts: dict[str, str]) -> list[str]:
    suggestions = []
    if "test" in scripts:
        suggestions.append("npm run test")
    if "build" in scripts:
        suggestions.append("npm run build")
    if "lint" in scripts:
        suggestions.append("npm run lint")
    if (root / "pyproject.toml").exists():
        suggestions.append("pytest")
    if (root / "Makefile").exists():
        suggestions.append("make")
    if (root / "vanta-forge" / "scripts" / "ui_static_audit.py").exists():
        suggestions.append("python vanta-forge/scripts/ui_static_audit.py .")
    if not suggestions:
        suggestions.append("Run the project-specific build/test command after identifying the stack.")
    return suggestions


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate HANDOFF.md and optional JSON for a project.")
    parser.add_argument("--project", default=".", help="Project directory to summarize.")
    parser.add_argument("--out", default="HANDOFF.md", help="Markdown output path.")
    parser.add_argument("--json-out", help="Optional JSON output path.")
    parser.add_argument("--config", help="Optional JSON config with product_context, decisions, open_work, risks, verification, memory_updates.")
    parser.add_argument("--architecture", type=str, help="Architecture notes (shorthand, sets config['architecture'] if no --config file provided).")
    parser.add_argument("--mode", default="session", choices=["session", "agent", "human", "release", "debug"])
    parser.add_argument("--goal", default="Continue the project from the current state.")
    parser.add_argument("--status", default="In progress")
    parser.add_argument("--receiver", default="Next AI assistant or human collaborator")
    parser.add_argument("--file-limit", type=int, default=80)
    parser.add_argument("--important-limit", type=int, default=30)
    args = parser.parse_args()

    project = Path(args.project).resolve()
    if not project.exists():
        print(f"Project path does not exist: {project}")
        return 2

    config = load_config(args.config)
    if not config and args.architecture:
        config["architecture"] = args.architecture
    scripts = package_scripts(project)
    data = {
        "project_name": config.get("project_name", project.name),
        "project_path": str(project),
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "goal": args.goal,
        "status": args.status,
        "receiver": args.receiver,
        "config": config,
        "git": git_info(project),
        "package_scripts": scripts,
        "important_files": important_files(project, args.important_limit),
        "file_tree": file_tree(project, args.file_limit),
        "suggested_verification": suggested_verification(project, scripts),
    }

    output = Path(args.out).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(markdown_handoff(data), encoding="utf-8", newline="\n")

    if args.json_out:
        json_output = Path(args.json_out).resolve()
        json_output.parent.mkdir(parents=True, exist_ok=True)
        json_output.write_text(json.dumps(data, indent=2), encoding="utf-8", newline="\n")

    print(f"Generated hand-off: {output}")
    if args.json_out:
        print(f"Generated JSON: {Path(args.json_out).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
