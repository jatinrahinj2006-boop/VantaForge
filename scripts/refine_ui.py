#!/usr/bin/env python3
"""Run the VantaForge refinement loop for a UI project."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def run(command: list[str], cwd: Path, allow_failure: bool = False) -> dict[str, Any]:
    try:
        result = subprocess.run(command, cwd=str(cwd), text=True, capture_output=True, timeout=180)
        ok = result.returncode == 0 or allow_failure
        return {
            "ok": ok,
            "returncode": result.returncode,
            "command": command,
            "stdout": result.stdout.strip(),
            "stderr": result.stderr.strip(),
        }
    except (OSError, subprocess.SubprocessError) as error:
        return {
            "ok": False,
            "returncode": 1,
            "command": command,
            "stdout": "",
            "stderr": str(error),
        }


def read_json(path: Path) -> dict[str, Any] | None:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def script_dir() -> Path:
    return Path(__file__).resolve().parent


def skill_root() -> Path:
    return script_dir().parent


def relative_or_absolute(path: Path, base: Path) -> str:
    try:
        return str(path.resolve().relative_to(base.resolve()))
    except ValueError:
        return str(path.resolve())


def summarize_static(static_report: dict[str, Any] | None) -> list[str]:
    if not static_report:
        return ["Static audit did not run or did not produce JSON."]
    if static_report.get("issue_count", 0) == 0:
        return ["Static audit found 0 issues."]
    lines = [f"Static audit found {static_report.get('issue_count')} issue(s)."]
    by_category = static_report.get("by_category") or {}
    if by_category:
        lines.append("By category: " + ", ".join(f"{key}: {value}" for key, value in sorted(by_category.items())))
    for issue in (static_report.get("issues") or [])[:8]:
        lines.append(f"{issue.get('file')}:{issue.get('line')} [{issue.get('category')}] {issue.get('message')}")
    return lines


def summarize_screenshot(screenshot_report: dict[str, Any] | None) -> list[str]:
    if not screenshot_report:
        return ["Screenshot review did not run."]
    lines = []
    for viewport in screenshot_report.get("viewports", []):
        inspection = viewport.get("inspection") or {}
        issue_count = len(inspection.get("issues") or [])
        if inspection.get("error"):
            lines.append(f"{viewport.get('name')}: review error - {inspection.get('error')}")
        else:
            lines.append(f"{viewport.get('name')}: {issue_count} issue(s)")
    return lines or ["Screenshot review produced no viewport entries."]


def compute_delta(previous: dict[str, Any] | None, current_overall: int | None, current_scores: dict[str, int] | None, current_static_count: int | None) -> dict[str, Any] | None:
    if not previous:
        return None
    prev_overall = previous.get("overall")
    overall_delta = (current_overall - prev_overall) if (current_overall is not None and prev_overall is not None) else None
    prev_scores = previous.get("scores") or {}
    regressions: list[str] = []
    improvements: list[str] = []
    for key, val in (current_scores or {}).items():
        if key in prev_scores:
            diff = val - prev_scores[key]
            if diff < 0:
                regressions.append(f"{key}: {prev_scores[key]} -> {val} ({diff})")
            elif diff > 0:
                improvements.append(f"{key}: {prev_scores[key]} -> {val} (+{diff})")
    prev_static = previous.get("static_issue_count")
    static_delta = (current_static_count - prev_static) if (current_static_count is not None and prev_static is not None) else None
    return {
        "previous_overall": prev_overall,
        "current_overall": current_overall,
        "overall_delta": overall_delta,
        "static_delta": static_delta,
        "improvements": improvements,
        "regressions": regressions,
    }


def markdown_report(
    project: Path,
    url: str | None,
    out_dir: Path,
    static_report: dict[str, Any] | None,
    screenshot_report: dict[str, Any] | None,
    score_report: dict[str, Any] | None,
    commands: list[dict[str, Any]],
    delta: dict[str, Any] | None = None,
) -> str:
    lines = [
        "# VantaForge UI Refinement Report",
        "",
        f"Created: {datetime.now(timezone.utc).isoformat()}",
        f"Project: {project.resolve()}",
    ]
    if url:
        lines.append(f"URL: {url}")
    lines.extend(["", "## Outputs", ""])
    for filename in ["static-audit.json", "screenshot-report.json", "score.json", "VISUAL_SCORE.md", "refinement-prompt.md", "summary.json"]:
        path = out_dir / filename
        if path.exists():
            lines.append(f"- {filename}")

    lines.extend(["", "## Static Audit", ""])
    lines.extend(f"- {line}" for line in summarize_static(static_report))

    lines.extend(["", "## Screenshot Review", ""])
    lines.extend(f"- {line}" for line in summarize_screenshot(screenshot_report))

    lines.extend(["", "## Visual Score", ""])
    if score_report:
        lines.append(f"- Overall: {score_report.get('overall')}/100")
        for key, value in (score_report.get("scores") or {}).items():
            label = (score_report.get("labels") or {}).get(key, key)
            lines.append(f"- {label}: {value}/10")
    else:
        lines.append("- Visual score did not run because no screenshot report was available.")

    if delta:
        lines.extend(["", "## Score Delta", ""])
        if delta.get("overall_delta") is not None:
            sign = "+" if delta["overall_delta"] > 0 else ""
            lines.append(f"- Overall: {delta['previous_overall']} -> {delta['current_overall']} ({sign}{delta['overall_delta']})")
        if delta.get("static_delta") is not None:
            sign = "+" if delta["static_delta"] > 0 else ""
            lines.append(f"- Static issues delta: {sign}{delta['static_delta']}")
        for item in delta.get("improvements") or []:
            lines.append(f"- Improved: {item}")
        for item in delta.get("regressions") or []:
            lines.append(f"- Regression: {item}")

    lines.extend(["", "## Blockers", ""])
    blockers = (score_report or {}).get("blockers") or []
    if blockers:
        lines.extend(f"- {item}" for item in blockers)
    else:
        lines.append("- No hard visual-score blockers detected.")

    lines.extend(["", "## Recommended Fixes", ""])
    fixes = (score_report or {}).get("recommended_fixes") or []
    if fixes:
        lines.extend(f"- {item}" for item in fixes)
    else:
        lines.append("- Perform one focused polish pass against the VantaForge checklist.")

    lines.extend(["", "## Commands", ""])
    for item in commands:
        status = "ok" if item["ok"] else f"failed ({item['returncode']})"
        lines.append(f"- {status}: {' '.join(item['command'])}")
    lines.append("")
    return "\n".join(lines)


def fallback_refinement_prompt(static_report: dict[str, Any] | None) -> str:
    static_lines = "\n".join(f"- {line}" for line in summarize_static(static_report))
    return (
        "Use VantaForge to refine this UI from the static audit results.\n\n"
        "Static audit summary:\n"
        f"{static_lines}\n\n"
        "No screenshot score was available, so first verify the UI visually in desktop and mobile. "
        "Then fix the highest-impact issues around first-viewport product signal, CTA clarity, image truth, typography hierarchy, responsive polish, and accessibility basics."
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the VantaForge UI refinement loop.")
    parser.add_argument("--project", default=".", help="Project directory to audit. Defaults to current directory.")
    parser.add_argument("--url", help="Running app URL for screenshot review.")
    parser.add_argument("--out", default="vantaforge-review", help="Output directory for reports.")
    parser.add_argument("--screenshot-report", help="Use an existing screenshot_review.mjs report.json instead of running Playwright.")
    parser.add_argument("--skip-screenshots", action="store_true", help="Skip screenshot review even if no URL is provided.")
    parser.add_argument("--static-fix", action="store_true", help="Allow static audit to auto-fix image fallback issues.")
    parser.add_argument("--wait", default="1000", help="Milliseconds to wait after page load during screenshot review.")
    parser.add_argument("--fail-under", type=int, help="Exit nonzero if visual score is below this value.")
    args = parser.parse_args()

    project = Path(args.project).resolve()
    if not project.exists():
        print(f"Project does not exist: {project}", file=sys.stderr)
        return 2

    out_dir = Path(args.out).resolve()
    history_path = out_dir / "history.json"
    history: list[dict[str, Any]] = []
    if history_path.exists():
        try:
            loaded_history = json.loads(history_path.read_text(encoding="utf-8"))
            if isinstance(loaded_history, list):
                history = loaded_history
        except (OSError, json.JSONDecodeError):
            history = []
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    commands: list[dict[str, Any]] = []
    scripts = script_dir()

    static_path = out_dir / "static-audit.json"
    static_command = [
        sys.executable,
        str(scripts / "ui_static_audit.py"),
        str(project),
        "--json",
    ]
    if args.static_fix:
        static_command.append("--fix")
    static_result = run(static_command, project, allow_failure=True)
    commands.append(static_result)
    if static_result["stdout"]:
        static_path.write_text(static_result["stdout"] + "\n", encoding="utf-8")

    screenshot_report_path: Path | None = None
    if args.screenshot_report:
        screenshot_report_path = Path(args.screenshot_report).resolve()
        if not screenshot_report_path.exists():
            print(f"Screenshot report does not exist: {screenshot_report_path}", file=sys.stderr)
            return 2
        copied = out_dir / "screenshot-report.json"
        copied.write_text(screenshot_report_path.read_text(encoding="utf-8"), encoding="utf-8")
        screenshot_report_path = copied
    elif args.url and not args.skip_screenshots:
        screenshot_dir = out_dir / "screenshots"
        screenshot_command = [
            "node",
            str(scripts / "screenshot_review.mjs"),
            "--url",
            args.url,
            "--out",
            str(screenshot_dir),
            "--wait",
            args.wait,
        ]
        screenshot_result = run(screenshot_command, project, allow_failure=True)
        commands.append(screenshot_result)
        generated_report = screenshot_dir / "report.json"
        if generated_report.exists():
            screenshot_report_path = out_dir / "screenshot-report.json"
            screenshot_report_path.write_text(generated_report.read_text(encoding="utf-8"), encoding="utf-8")

    score_path = out_dir / "score.json"
    visual_markdown_path = out_dir / "VISUAL_SCORE.md"
    if screenshot_report_path and screenshot_report_path.exists():
        score_command = [
            sys.executable,
            str(scripts / "visual_score.py"),
            "--report",
            str(screenshot_report_path),
            "--static-audit",
            str(static_path),
            "--out",
            str(score_path),
            "--markdown",
            str(visual_markdown_path),
        ]
        if args.fail_under is not None:
            score_command.extend(["--fail-under", str(args.fail_under)])
        score_result = run(score_command, project, allow_failure=args.fail_under is None)
        commands.append(score_result)

    static_report = read_json(static_path)
    screenshot_report = read_json(screenshot_report_path) if screenshot_report_path else None
    score_report = read_json(score_path)

    if score_report:
        refinement_prompt = score_report.get("refinement_prompt", "")
    else:
        refinement_prompt = fallback_refinement_prompt(static_report)

    static_count = (static_report or {}).get("issue_count")
    current_overall = (score_report or {}).get("overall")
    current_scores = (score_report or {}).get("scores")
    previous_run = history[-1] if history else None
    delta = compute_delta(previous_run, current_overall, current_scores, static_count)
    history.append({
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "overall": current_overall,
        "scores": current_scores,
        "static_issue_count": static_count,
    })
    history_path.write_text(json.dumps(history[-10:], indent=2) + "\n", encoding="utf-8")

    (out_dir / "refinement-prompt.md").write_text(refinement_prompt + "\n", encoding="utf-8")
    (out_dir / "PREMIUM_UI_FIXES.md").write_text(
        markdown_report(project, args.url, out_dir, static_report, screenshot_report, score_report, commands, delta),
        encoding="utf-8",
    )

    summary = {
        "project": str(project),
        "url": args.url,
        "out_dir": str(out_dir),
        "static_issue_count": static_count,
        "overall": current_overall,
        "delta": delta,
        "blockers": (score_report or {}).get("blockers", []),
        "recommended_fixes": (score_report or {}).get("recommended_fixes", []),
        "commands": [
            {
                "command": item["command"],
                "returncode": item["returncode"],
                "ok": item["ok"],
            }
            for item in commands
        ],
        "outputs": {
            "static_audit": relative_or_absolute(static_path, Path.cwd()) if static_path.exists() else None,
            "screenshot_report": relative_or_absolute(screenshot_report_path, Path.cwd()) if screenshot_report_path else None,
            "score": relative_or_absolute(score_path, Path.cwd()) if score_path.exists() else None,
            "fixes": relative_or_absolute(out_dir / "PREMIUM_UI_FIXES.md", Path.cwd()),
            "refinement_prompt": relative_or_absolute(out_dir / "refinement-prompt.md", Path.cwd()),
        },
    }
    write_json(out_dir / "summary.json", summary)

    print("VantaForge refinement loop complete")
    print(f"Output: {out_dir}")
    if score_report:
        print(f"Overall score: {score_report.get('overall')}/100")
        for blocker in score_report.get("blockers", []):
            print(f"- blocker: {blocker}")
    else:
        print("Overall score: unavailable")
    print(f"Fix report: {out_dir / 'PREMIUM_UI_FIXES.md'}")
    print(f"Refinement prompt: {out_dir / 'refinement-prompt.md'}")

    if args.fail_under is not None and score_report and score_report.get("overall", 0) < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
