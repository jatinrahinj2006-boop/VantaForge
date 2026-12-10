#!/usr/bin/env python3
"""Self-test runner for the VantaForge skill package."""

from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


ROOT_FILES = [
    "SKILL.md",
    "agents/openai.yaml",
    "references/premium-ui-checklist.md",
    "references/premium-experience-principles.md",
    "references/research-synthesis.md",
    "references/inspiration-directory.md",
    "references/model-routing.md",
    "references/modes.md",
    "references/pattern-memory.md",
    "references/graph-memory-engine.md",
    "references/project-handoff-engine.md",
    "references/motion-3d-toolkit.md",
    "references/screenshot-critique-rubric.md",
    "references/visual-scoring-rubric.md",
    "references/vague-prompt-rescue.md",
    "references/dynamic-visual-evidence-gates.md",
    "references/creative-asset-handoff-engine.md",
    "assets/handoff-template.md",
    "assets/handoff-config.example.json",
    "assets/motion-spec-template.md",
    "assets/refinement-prompt-template.md",
    "assets/questioning-system.md",
    "assets/visual-contract-template.md",
    "assets/master-prompt-templates/kimi-initial-build.md",
    "assets/master-prompt-templates/claude-refinement.md",
    "assets/templates/registry.json",
    "assets/templates/saas-dashboard/template.md",
    "assets/templates/ecommerce-product/template.md",
    "assets/templates/editorial-venue/template.md",
    "assets/templates/portfolio-case-study/template.md",
    "assets/templates/motion-3d-hero/template.md",
    "scripts/ui_static_audit.py",
    "scripts/screenshot_review.mjs",
    "scripts/install_integrations.py",
    "scripts/graph_memory_engine.py",
    "scripts/graph_memory_schema.sql",
    "scripts/project_handoff.py",
    "scripts/refine_ui.py",
    "scripts/template_picker.py",
    "scripts/visual_score.py",
    "scripts/extract_design_dna.py",
    "scripts/sample_memory.json",
    "scripts/self_test.py",
]

PYTHON_SCRIPTS = [
    "scripts/ui_static_audit.py",
    "scripts/install_integrations.py",
    "scripts/graph_memory_engine.py",
    "scripts/project_handoff.py",
    "scripts/refine_ui.py",
    "scripts/template_picker.py",
    "scripts/visual_score.py",
    "scripts/extract_design_dna.py",
    "scripts/self_test.py",
]

NODE_SCRIPTS = [
    "scripts/screenshot_review.mjs",
]

TEMP_PATTERNS = [
    "__pycache__",
    ".code-review-graph",
    ".self-test-tmp",
    ".tmp-HANDOFF.md",
    ".tmp-handoff.json",
    "HANDOFF.md",
    "handoff.json",
]


@dataclass
class CheckResult:
    name: str
    ok: bool
    details: str
    fixed: bool = False
    duration_ms: float = 0.0


def run(command: list[str], cwd: Path) -> tuple[int, str]:
    try:
        result = subprocess.run(command, cwd=str(cwd), text=True, capture_output=True, timeout=60)
        return result.returncode, (result.stdout + result.stderr).strip()
    except (OSError, subprocess.SubprocessError) as error:
        return 1, str(error)


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def safe_rmtree(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path, ignore_errors=True)


def scratch_dir(root: Path, name: str) -> Path:
    tmp_root = root / ".self-test-tmp"
    tmp_root.mkdir(parents=True, exist_ok=True)
    path = tmp_root / name
    safe_rmtree(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def check_required_files(root: Path, fix: bool) -> CheckResult:
    missing = [item for item in ROOT_FILES if not (root / item).exists()]
    if missing:
        return CheckResult("required files", False, "Missing: " + ", ".join(missing))
    return CheckResult("required files", True, f"{len(ROOT_FILES)} required files present")


def check_frontmatter(root: Path, fix: bool) -> CheckResult:
    skill = root / "SKILL.md"
    text = read_text(skill)
    match = re.match(r"^---\s*\nname:\s*vanta-forge\s*\ndescription:\s*(.+?)\s*\n---", text, re.DOTALL)
    if not match:
        return CheckResult("SKILL.md frontmatter", False, "Missing valid name/description frontmatter")
    description = match.group(1).strip()
    if len(description) < 80:
        return CheckResult("SKILL.md frontmatter", False, "Description is too short to trigger reliably")
    return CheckResult("SKILL.md frontmatter", True, "Frontmatter looks valid")


def check_openai_yaml(root: Path, fix: bool) -> CheckResult:
    path = root / "agents" / "openai.yaml"
    text = read_text(path)
    required = [
        'display_name: "VantaForge"',
        'short_description:',
        'default_prompt: "Use $vanta-forge',
    ]
    missing = [item for item in required if item not in text]
    if missing:
        return CheckResult("agents/openai.yaml", False, "Missing expected metadata: " + ", ".join(missing))
    return CheckResult("agents/openai.yaml", True, "Metadata looks valid")


def check_python_syntax(root: Path, fix: bool) -> CheckResult:
    failures = []
    for rel in PYTHON_SCRIPTS:
        path = root / rel
        try:
            ast.parse(read_text(path), filename=str(path))
        except SyntaxError as error:
            failures.append(f"{rel}: {error}")
    if failures:
        return CheckResult("Python syntax", False, "\n".join(failures))
    return CheckResult("Python syntax", True, f"{len(PYTHON_SCRIPTS)} Python scripts parsed")


def check_node_syntax(root: Path, fix: bool) -> CheckResult:
    failures = []
    for rel in NODE_SCRIPTS:
        path = root / rel
        code, output = run(["node", "--check", str(path)], root)
        if code != 0:
            failures.append(f"{rel}: {output}")
    if failures:
        return CheckResult("Node syntax", False, "\n".join(failures))
    return CheckResult("Node syntax", True, f"{len(NODE_SCRIPTS)} Node scripts checked")


def check_json_files(root: Path, fix: bool) -> CheckResult:
    failures = []
    for rel in ["assets/handoff-config.example.json", "scripts/sample_memory.json", "assets/templates/registry.json"]:
        path = root / rel
        try:
            json.loads(read_text(path))
        except json.JSONDecodeError as error:
            failures.append(f"{rel}: {error}")
    if failures:
        return CheckResult("JSON files", False, "\n".join(failures))
    return CheckResult("JSON files", True, "JSON files parsed")


def check_static_audit(root: Path, fix: bool) -> CheckResult:
    code, output = run([
        sys.executable,
        str(root / "scripts" / "ui_static_audit.py"),
        str(root),
        "--exclude",
        "projects",
        "--exclude",
        "demo",
    ], root)
    if code != 0:
        return CheckResult("static UI audit", False, output)
    return CheckResult("static UI audit", True, "Static audit passed")


def check_graph_memory(root: Path, fix: bool) -> CheckResult:
    tmp = scratch_dir(root, "graph-memory")
    try:
        store = tmp / "memory"
        sample = root / "scripts" / "sample_memory.json"
        engine = root / "scripts" / "graph_memory_engine.py"
        store_code, store_output = run([
            sys.executable,
            str(engine),
            "store",
            "--store",
            str(store),
            "--json-file",
            str(sample),
            "--user-id",
            "self_test_user",
            "--project-id",
            "self_test_project",
        ], root)
        if store_code != 0:
            return CheckResult("graph memory flow", False, store_output)

        retrieve_code, retrieve_output = run([
            sys.executable,
            str(engine),
            "retrieve",
            "--store",
            str(store),
            "--user-id",
            "self_test_user",
            "--project-id",
            "self_test_project",
            "--query",
            "React dependency cleanup dashboard",
        ], root)
        if retrieve_code != 0:
            return CheckResult("graph memory flow", False, retrieve_output)
        if "[User memory]" not in retrieve_output or "useEffect cleanup" not in retrieve_output:
            return CheckResult("graph memory flow", False, "Retrieved memory block did not contain expected content")
        return CheckResult("graph memory flow", True, "Store/retrieve flow passed")
    finally:
        safe_rmtree(tmp)


def check_handoff_generator(root: Path, fix: bool) -> CheckResult:
    tmp = scratch_dir(root, "handoff")
    try:
        out = tmp / "HANDOFF.md"
        json_out = tmp / "handoff.json"
        code, output = run([
            sys.executable,
            str(root / "scripts" / "project_handoff.py"),
            "--project",
            str(root),
            "--config",
            str(root / "assets" / "handoff-config.example.json"),
            "--out",
            str(out),
            "--json-out",
            str(json_out),
            "--mode",
            "agent",
        ], root)
        if code != 0:
            return CheckResult("hand-off generator", False, output)
        if not out.exists() or not json_out.exists():
            return CheckResult("hand-off generator", False, "Expected HANDOFF.md and JSON output were not created")
        text = read_text(out)
        if "## Next AI Instructions" not in text or "## Memory Updates" not in text:
            return CheckResult("hand-off generator", False, "Generated hand-off is missing required sections")
        return CheckResult("hand-off generator", True, "Generated Markdown and JSON hand-off")
    finally:
        safe_rmtree(tmp)


def check_visual_score(root: Path, fix: bool) -> CheckResult:
    tmp = scratch_dir(root, "visual-score")
    try:
        report = tmp / "report.json"
        score_out = tmp / "score.json"
        markdown_out = tmp / "VISUAL_SCORE.md"
        report.write_text(json.dumps({
            "url": "http://localhost:5173",
            "createdAt": "2026-05-30T00:00:00.000Z",
            "viewports": [
                {
                    "name": "desktop",
                    "screenshot": "desktop.png",
                    "inspection": {
                        "interactiveCount": 3,
                        "imageCount": 1,
                        "meaningfulMediaCount": 0,
                        "sectionCount": 5,
                        "issues": [
                            {"type": "weak-first-viewport-product-signal", "text": "No substantial media"},
                            {"type": "weak-cta-discoverability", "text": "No clear primary CTA"},
                            {"type": "low-visual-event-density", "text": "0 media across 5 sections"},
                        ],
                    },
                },
                {
                    "name": "mobile",
                    "screenshot": "mobile.png",
                    "inspection": {
                        "issues": [
                            {"type": "horizontal-overflow", "text": "Hero"},
                            {"type": "small-touch-target", "text": "Nav"},
                        ],
                    },
                },
            ],
        }), encoding="utf-8")
        code, output = run([
            sys.executable,
            str(root / "scripts" / "visual_score.py"),
            "--report",
            str(report),
            "--out",
            str(score_out),
            "--markdown",
            str(markdown_out),
            "--fail-under",
            "100",
        ], root)
        if code == 0:
            return CheckResult("visual score", False, "Expected fail-under 100 to fail for weak sample report")
        if not score_out.exists() or not markdown_out.exists():
            return CheckResult("visual score", False, "Score JSON or Markdown report was not created")
        result = json.loads(read_text(score_out))
        if result.get("overall", 100) >= 100:
            return CheckResult("visual score", False, "Weak sample report received a perfect score")
        if "refinement_prompt" not in result or "VantaForge" not in result["refinement_prompt"]:
            return CheckResult("visual score", False, "Score output did not include a VantaForge refinement prompt")
        if not result.get("blockers"):
            return CheckResult("visual score", False, "Weak sample report did not produce blockers")
        return CheckResult("visual score", True, f"Generated score {result['overall']}/100 with blockers")
    finally:
        safe_rmtree(tmp)


def check_refinement_loop(root: Path, fix: bool) -> CheckResult:
    tmp = scratch_dir(root, "refinement-loop")
    try:
        project = tmp / "project"
        project.mkdir()
        (project / "index.html").write_text(
            """<!doctype html>
<html>
  <head><title>Weak UI</title></head>
  <body>
    <main>
      <h1>Beautifully designed AI-powered platform</h1>
      <button>Go</button>
    </main>
  </body>
</html>
""",
            encoding="utf-8",
        )
        screenshot_report = tmp / "sample-report.json"
        screenshot_report.write_text(json.dumps({
            "url": "http://localhost:5173",
            "createdAt": "2026-05-30T00:00:00.000Z",
            "viewports": [
                {
                    "name": "desktop",
                    "screenshot": "desktop.png",
                    "inspection": {
                        "issues": [
                            {"type": "weak-first-viewport-product-signal", "text": "No substantial media"},
                            {"type": "weak-cta-discoverability", "text": "No clear primary CTA"},
                        ],
                    },
                }
            ],
        }), encoding="utf-8")
        out = tmp / "review"
        code, output = run([
            sys.executable,
            str(root / "scripts" / "refine_ui.py"),
            "--project",
            str(project),
            "--screenshot-report",
            str(screenshot_report),
            "--out",
            str(out),
        ], root)
        if code != 0:
            return CheckResult("refinement loop", False, output)
        expected = [
            out / "static-audit.json",
            out / "screenshot-report.json",
            out / "score.json",
            out / "VISUAL_SCORE.md",
            out / "PREMIUM_UI_FIXES.md",
            out / "refinement-prompt.md",
            out / "summary.json",
        ]
        missing = [str(path) for path in expected if not path.exists()]
        if missing:
            return CheckResult("refinement loop", False, "Missing outputs: " + ", ".join(missing))
        summary = json.loads(read_text(out / "summary.json"))
        if summary.get("overall") is None:
            return CheckResult("refinement loop", False, "Summary did not include visual score")
        prompt = read_text(out / "refinement-prompt.md")
        if "Use VantaForge to refine this UI" not in prompt:
            return CheckResult("refinement loop", False, "Refinement prompt missing expected VantaForge instruction")
        return CheckResult("refinement loop", True, f"Generated refinement report with score {summary['overall']}/100")
    finally:
        safe_rmtree(tmp)


def check_template_picker(root: Path, fix: bool) -> CheckResult:
    cases = [
        ("solo founder crm dashboard with pipeline and revenue metrics", "saas-dashboard"),
        ("premium product page with cart variants and checkout", "ecommerce-product"),
        ("cinematic 3d hero animation with spline", "motion-3d-hero"),
    ]
    failures = []
    for text, expected in cases:
        code, output = run([
            sys.executable,
            str(root / "scripts" / "template_picker.py"),
            text,
            "--json",
        ], root)
        if code != 0:
            failures.append(output)
            continue
        result = json.loads(output)
        if result.get("template_id") != expected:
            failures.append(f"{text!r}: expected {expected}, got {result.get('template_id')}")
    if failures:
        return CheckResult("template picker", False, "\n".join(failures))
    return CheckResult("template picker", True, f"{len(cases)} template routes passed")


def check_installer(root: Path, fix: bool) -> CheckResult:
    tmp = root / ".self-test-tmp" / "installer-test"
    safe_rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        target = tmp / "target"
        target.mkdir()
        source = tmp / "source"
        source.mkdir()
        (source / "SKILL.md").write_text("test skill", encoding="utf-8")
        code, output = run([
            sys.executable,
            str(root / "scripts" / "install_integrations.py"),
            "--target",
            str(target),
            "--apps",
            "cursor,windsurf,claude,opencode,copilot,agents",
            "--source",
            str(source),
        ], root)
        if code != 0:
            return CheckResult("integration installer", False, output)

        expected = [
            target / ".cursor" / "rules" / "vanta-forge.mdc",
            target / ".windsurf" / "skills" / "vanta-forge" / "SKILL.md",
            target / ".claude" / "skills" / "vanta-forge" / "SKILL.md",
            target / ".claude" / "commands" / "vanta-forge.md",
            target / ".opencode" / "skills" / "vanta-forge" / "SKILL.md",
            target / ".opencode" / "commands" / "vanta-forge.md",
            target / ".github" / "skills" / "vanta-forge" / "SKILL.md",
            target / ".agents" / "skills" / "vanta-forge" / "SKILL.md",
        ]
        missing = [str(path) for path in expected if not path.exists()]
        if missing:
            return CheckResult("integration installer", False, "Missing installed files: " + ", ".join(missing))
        blocked = [
            target / ".claude" / "skills" / "vanta-forge" / ".code-review-graph",
            target / ".claude" / "skills" / "vanta-forge" / "demo",
            target / ".claude" / "skills" / "vanta-forge" / "projects",
            target / ".claude" / "skills" / "vanta-forge" / ".github",
            target / ".claude" / "skills" / "vanta-forge" / "package-lock.json",
            target / ".windsurf" / "skills" / "vanta-forge" / ".code-review-graph",
            target / ".windsurf" / "skills" / "vanta-forge" / "demo",
            target / ".windsurf" / "skills" / "vanta-forge" / "projects",
            target / ".windsurf" / "skills" / "vanta-forge" / ".github",
            target / ".windsurf" / "skills" / "vanta-forge" / "package-lock.json",
            target / ".opencode" / "skills" / "vanta-forge" / "projects",
            target / ".github" / "skills" / "vanta-forge" / "projects",
            target / ".agents" / "skills" / "vanta-forge" / "projects",
        ]
        leaked = [str(path) for path in blocked if path.exists()]
        if leaked:
            return CheckResult("integration installer", False, "Installer copied repo-only/generated files: " + ", ".join(leaked))
        return CheckResult("integration installer", True, "Cursor/Windsurf/Claude/OpenCode/Copilot/Agent Skills integrations created")
    finally:
        safe_rmtree(tmp)


def check_user_installer(root: Path, fix: bool) -> CheckResult:
    tmp = root / ".self-test-tmp" / "user-installer-test"
    safe_rmtree(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    try:
        source = tmp / "source"
        source.mkdir()
        (source / "SKILL.md").write_text("test skill", encoding="utf-8")
        home = tmp / "home"
        home.mkdir()
        code, output = run([
            sys.executable,
            str(root / "scripts" / "install_integrations.py"),
            "--scope", "user",
            "--home", str(home),
            "--source", str(source),
        ], root)
        if code != 0:
            return CheckResult("user-scope installer", False, output)
        expected = [
            home / ".config" / "opencode" / "skills" / "vanta-forge" / "SKILL.md",
            home / ".config" / "opencode" / "commands" / "vanta-forge.md",
            home / ".copilot" / "skills" / "vanta-forge" / "SKILL.md",
            home / ".claude" / "skills" / "vanta-forge" / "SKILL.md",
            home / ".claude" / "commands" / "vanta-forge.md",
            home / ".agents" / "skills" / "vanta-forge" / "SKILL.md",
        ]
        missing = [str(path) for path in expected if not path.exists()]
        if missing:
            return CheckResult("user-scope installer", False, "Missing user files: " + ", ".join(missing))
        return CheckResult("user-scope installer", True, "Global OpenCode/Copilot/Claude/Agent Skills installs created")
    finally:
        safe_rmtree(tmp)


def check_temp_files(root: Path, fix: bool) -> CheckResult:
    found: list[Path] = []
    for pattern in TEMP_PATTERNS:
        found.extend(root.rglob(pattern))
    found = [path for path in found if path.exists()]
    # Silently clean up empty .self-test-tmp that previous tests left behind
    tmp_root = root / ".self-test-tmp"
    if tmp_root.exists() and not list(tmp_root.iterdir()):
        safe_rmtree(tmp_root)
        found = [p for p in found if p != tmp_root]
    if found and fix:
        for path in found:
            if path.is_dir():
                safe_rmtree(path)
            else:
                path.unlink()
        return CheckResult("temporary/cache files", True, f"Removed {len(found)} temporary/cache item(s)", fixed=True)
    if found:
        return CheckResult("temporary/cache files", False, "Found: " + ", ".join(str(path.relative_to(root)) for path in found))
    return CheckResult("temporary/cache files", True, "No temporary/cache files found")


def check_references_linked(root: Path, fix: bool) -> CheckResult:
    skill_text = read_text(root / "SKILL.md")
    missing = []
    for rel in [
        "references/premium-ui-checklist.md",
        "references/premium-experience-principles.md",
        "references/research-synthesis.md",
        "references/inspiration-directory.md",
        "references/model-routing.md",
        "references/modes.md",
        "references/pattern-memory.md",
        "references/graph-memory-engine.md",
        "references/project-handoff-engine.md",
        "references/motion-3d-toolkit.md",
        "references/screenshot-critique-rubric.md",
        "references/visual-scoring-rubric.md",
        "references/vague-prompt-rescue.md",
        "references/dynamic-visual-evidence-gates.md",
    ]:
        if rel not in skill_text:
            missing.append(rel)
    if missing:
        return CheckResult("reference links", False, "SKILL.md does not mention: " + ", ".join(missing))
    return CheckResult("reference links", True, "All major references linked from SKILL.md")


def check_css_background_detection(root: Path, fix: bool) -> CheckResult:
    """Verify the audit catches CSS background-image without background-color."""
    tmp = scratch_dir(root, "css-bg-test")
    try:
        test_file = tmp / "test.css"
        test_file.write_text(
            ".good { background-image: url(x.jpg); background-color: #000; }\n"
            ".bad { background-image: url(y.jpg); }\n"
            ".also-good { color: red; }\n",
            encoding="utf-8",
        )
        code, output = run([
            sys.executable,
            str(root / "scripts" / "ui_static_audit.py"),
            str(tmp),
            "--severity",
            "error",
            "--json",
        ], root)
        if code == 0:
            return CheckResult("CSS background fallback detection", False,
                               "Audit did not catch CSS background-image missing fallback")
        import json as _json
        report = _json.loads(output)
        bg_issues = [i for i in report.get("issues", []) if "background-image without background-color" in i["message"]]
        if len(bg_issues) != 1:
            return CheckResult("CSS background fallback detection", False,
                               f"Expected 1 CSS bg fallback issue, got {len(bg_issues)}")
        return CheckResult("CSS background fallback detection", True,
                           f"Audit correctly detects CSS background-image without background-color")
    finally:
        safe_rmtree(tmp)


def check_image_semantics(root: Path, fix: bool) -> CheckResult:
    """Images with good alt text need no inline handler; missing alt is still flagged."""
    tmp = scratch_dir(root, "image-semantics-test")
    try:
        (tmp / "hero.webp").write_bytes(b"test asset")
        page = tmp / "index.html"
        valid_markup = '<img src="hero.webp" alt="Coffee being poured" width="1200" height="800">\n'
        valid_markup += '<img src="hero.webp" alt="" aria-hidden="true">\n'
        page.write_text(valid_markup, encoding="utf-8")
        code, output = run([
            sys.executable,
            str(root / "scripts" / "ui_static_audit.py"),
            str(tmp),
            "--fix",
            "--json",
        ], root)
        if code != 0:
            return CheckResult("image semantics", False, f"Valid image markup failed audit: {output[:400]}")
        if page.read_text(encoding="utf-8") != valid_markup:
            return CheckResult("image semantics", False, "Audit modified valid images or added inline handlers")

        page.write_text('<img src="hero.webp">\n', encoding="utf-8")
        _, output = run([
            sys.executable,
            str(root / "scripts" / "ui_static_audit.py"),
            str(tmp),
            "--json",
        ], root)
        import json as _json
        report = _json.loads(output)
        alt_issues = [
            issue for issue in report.get("issues", [])
            if issue.get("category") == "accessibility" and "Missing alt attribute" in issue.get("message", "")
        ]
        if len(alt_issues) != 1:
            return CheckResult("image semantics", False, f"Expected one missing-alt issue, got {len(alt_issues)}")
        return CheckResult("image semantics", True, "Audit accepts semantic img fallbacks and flags missing alt text")
    finally:
        safe_rmtree(tmp)


def check_design_dna(root: Path, _fix: bool = False) -> CheckResult:
    code, output = run([
        sys.executable,
        str(root / "scripts" / "extract_design_dna.py"),
        str(root / "assets" / "react-vite-starter"),
        "--json",
    ], root)
    if code != 0:
        return CheckResult("design DNA extractor", False, output or "extract_design_dna.py failed")
    try:
        dna = json.loads(output)
        if dna.get("scanned_files", 0) < 1 or "React" not in (dna.get("stack") or []):
            return CheckResult("design DNA extractor", False, f"Unexpected DNA output: {dna}")
        return CheckResult("design DNA extractor", True, f"Extracted {dna['scanned_files']} file(s) and stack {dna['stack']}")
    except json.JSONDecodeError as err:
        return CheckResult("design DNA extractor", False, f"Invalid JSON: {err}")


CHECKS: list[Callable[[Path, bool], CheckResult]] = [
    check_required_files,
    check_frontmatter,
    check_openai_yaml,
    check_references_linked,
    check_json_files,
    check_python_syntax,
    check_node_syntax,
    check_static_audit,
    check_css_background_detection,
    check_image_semantics,
    check_graph_memory,
    check_handoff_generator,
    check_visual_score,
    check_refinement_loop,
    check_template_picker,
    check_design_dna,
    check_installer,
    check_user_installer,
    check_temp_files,
]


def find_skill_root(path: Path) -> Path:
    path = path.resolve()
    if path.is_file():
        path = path.parent
    if (path / "SKILL.md").exists():
        return path
    candidate = path / "vanta-forge"
    if (candidate / "SKILL.md").exists():
        return candidate
    raise SystemExit(f"Could not find vanta-forge skill root from: {path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run VantaForge self-tests.")
    parser.add_argument("--root", default=".", help="Skill root or repository root. Defaults to current directory.")
    parser.add_argument("--fix", action="store_true", help="Safely remove generated cache/temp files.")
    parser.add_argument("--json", action="store_true", help="Print JSON report.")
    parser.add_argument("--check", help="Run only the check whose name contains this substring (case-insensitive).")
    args = parser.parse_args()

    root = find_skill_root(Path(args.root))
    
    checks_to_run = CHECKS
    if args.check:
        checks_to_run = [c for c in CHECKS if args.check.lower() in c.__name__.lower()]
        if not checks_to_run:
            print(f"No check found matching: {args.check}")
            return 1
    
    print(f"Running {len(checks_to_run)} of {len(CHECKS)} checks")
    
    results = []
    for check in checks_to_run:
        import time
        start = time.perf_counter()
        result = check(root, args.fix)
        end = time.perf_counter()
        result.duration_ms = round((end - start) * 1000, 1)
        results.append(result)
    
    ok = all(result.ok for result in results)

    if args.json:
        print(json.dumps({
            "root": str(root),
            "ok": ok,
            "results": [result.__dict__ for result in results],
        }, indent=2))
    else:
        print("VantaForge self-test")
        print(f"Root: {root}")
        print(f"Status: {'PASS' if ok else 'FAIL'}")
        for result in results:
            status = "PASS" if result.ok else "FAIL"
            fixed = " fixed" if result.fixed else ""
            dur = f" ({result.duration_ms}ms)" if result.duration_ms > 0 else ""
            print(f"- {status}{fixed}: {result.name} - {result.details}{dur}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
