#!/usr/bin/env python3
"""Score VantaForge screenshot-review reports."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


CATEGORY_RULES = {
    "product_signal": {
        "weak-first-viewport-product-signal": 4,
        "low-visual-event-density": 2,
        "broken-image": 2,
        "blank-canvas": 4,
    },
    "typography_hierarchy": {
        "tiny-readable-text": 3,
        "low-text-contrast": 2,
        "text-or-content-clipping": 2,
        "font-load-failure": 3,
    },
    "image_truth": {
        "broken-image": 5,
        "weak-image-alt": 2,
        "weak-first-viewport-product-signal": 2,
        "blank-canvas": 4,
    },
    "cta_clarity": {
        "weak-cta-discoverability": 5,
        "small-touch-target": 2,
        "low-text-contrast": 1,
    },
    "responsive_polish": {
        "horizontal-overflow": 4,
        "text-or-content-clipping": 3,
        "small-touch-target": 2,
        "tiny-readable-text": 1,
        "console-error": 2,
        "network-error": 2,
    },
    "accessibility_basics": {
        "low-text-contrast": 3,
        "weak-image-alt": 2,
        "small-touch-target": 2,
        "tiny-readable-text": 2,
    },
    "visual_event_density": {
        "low-visual-event-density": 5,
        "weak-first-viewport-product-signal": 2,
    },
    "specificity": {
        "weak-first-viewport-product-signal": 3,
        "low-visual-event-density": 3,
        "weak-cta-discoverability": 1,
    },
    "motion_3d_quality": {
        "blank-canvas": 5,
        "weak-first-viewport-product-signal": 1,
        "scroll-stuck-invisible": 4,
    },
}

STATIC_CATEGORY_RULES = {
    "typography-system": {"typography_hierarchy": 3, "premium_feel": 2},
    "ai-genericity": {"specificity": 4, "premium_feel": 2},
    "visual-system": {"specificity": 2, "premium_feel": 2},
    "broken-images": {"image_truth": 4, "product_signal": 2},
    "contrast": {"accessibility_basics": 3, "typography_hierarchy": 2},
    "responsive-layout": {"responsive_polish": 3},
    "text-overflow": {"responsive_polish": 3, "typography_hierarchy": 2},
    "missing-states": {"cta_clarity": 2, "premium_feel": 1},
    "accessibility": {"accessibility_basics": 3},
}

LABELS = {
    "product_signal": "Product Signal",
    "typography_hierarchy": "Typography Hierarchy",
    "image_truth": "Image Truth",
    "cta_clarity": "CTA Clarity",
    "responsive_polish": "Responsive Polish",
    "accessibility_basics": "Accessibility Basics",
    "visual_event_density": "Visual Event Density",
    "specificity": "Specificity",
    "motion_3d_quality": "Motion/3D Quality",
    "premium_feel": "Premium Feel",
}

ISSUE_FIXES = {
    "weak-first-viewport-product-signal": "Add a category-relevant product signal to the first viewport: real product surface, place, workflow, object, or action.",
    "weak-cta-discoverability": "Make one primary CTA visible, readable, and tappable in the first viewport.",
    "horizontal-overflow": "Fix responsive overflow by replacing fixed widths with responsive constraints and checking mobile viewport.",
    "text-or-content-clipping": "Remove clipping/nowrap risks or adjust container sizing so text can wrap cleanly.",
    "small-touch-target": "Increase interactive controls to at least 44px tap height where possible.",
    "tiny-readable-text": "Raise tiny labels/captions or reduce their amount so they remain readable.",
    "low-text-contrast": "Increase foreground/background contrast, especially for body text, nav, labels, and CTAs.",
    "broken-image": "Replace broken images and add self-contained fallback behavior.",
    "weak-image-alt": "Add useful alt text for meaningful images.",
    "low-visual-event-density": "Add more meaningful visual evidence, not decoration: product close-ups, workflow modules, proof, maps, data, media, or section-specific imagery.",
    "blank-canvas": "Ensure canvas/3D content renders, has a loading state, and includes fallback content.",
    "console-error": "Fix runtime console/page errors reported during browser review.",
    "network-error": "Fix failed asset or API requests (HTTP 4xx/5xx) reported during browser review.",
    "font-load-failure": "Verify declared webfonts load cleanly or provide matching local/fallback fonts.",
    "scroll-stuck-invisible": "Ensure scroll-revealed sections do not remain stuck at opacity: 0 when scrolled into view.",
}

WEIGHTS = {
    "product_signal": 1.25,
    "typography_hierarchy": 1.0,
    "image_truth": 1.1,
    "cta_clarity": 1.15,
    "responsive_polish": 1.2,
    "accessibility_basics": 1.0,
    "visual_event_density": 0.9,
    "specificity": 1.15,
    "motion_3d_quality": 0.65,
    "premium_feel": 1.25,
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def issue_type_counts(report: dict[str, Any]) -> Counter[str]:
    counts: Counter[str] = Counter()
    for viewport in report.get("viewports", []):
        inspection = viewport.get("inspection") or {}
        if inspection.get("error"):
            counts["screenshot-review-error"] += 1
        for issue in inspection.get("issues", []):
            issue_type = issue.get("type")
            if issue_type:
                counts[issue_type] += 1
    return counts


def apply_static_audit(scores: dict[str, int], static_report: dict[str, Any] | None) -> None:
    if not static_report:
        return
    for category, count in (static_report.get("by_category") or {}).items():
        for score_key, penalty in STATIC_CATEGORY_RULES.get(category, {}).items():
            scores[score_key] = max(0, scores[score_key] - penalty * int(count))


def sample_issue_locations(report: dict[str, Any], limit: int = 6) -> list[str]:
    locations: list[str] = []
    seen: set[str] = set()
    for viewport in report.get("viewports", []):
        vp_name = viewport.get("name", "unknown")
        for issue in (viewport.get("inspection") or {}).get("issues", []):
            issue_type = issue.get("type", "issue")
            selector = issue.get("selector") or issue.get("text") or ""
            if not selector:
                continue
            detail = ""
            if "contrast" in issue:
                detail = f" (contrast {issue['contrast']})"
            elif "fontSize" in issue:
                detail = f" ({issue['fontSize']}px)"
            elif "height" in issue and "width" in issue:
                detail = f" ({issue['width']}x{issue['height']}px)"
            elif "width" in issue:
                detail = f" (width {issue['width']}px)"
            entry = f"[{vp_name}] {issue_type} on `{selector}`{detail}"
            if entry not in seen:
                seen.add(entry)
                locations.append(entry)
                if len(locations) >= limit:
                    return locations
    return locations


def score_report(report: dict[str, Any], static_report: dict[str, Any] | None = None) -> dict[str, Any]:
    counts = issue_type_counts(report)
    scores = {key: 10 for key in CATEGORY_RULES}

    for score_key, rules in CATEGORY_RULES.items():
        for issue_type, penalty in rules.items():
            scores[score_key] = max(0, scores[score_key] - penalty * counts.get(issue_type, 0))

    if counts.get("screenshot-review-error", 0):
        for key in ("responsive_polish", "premium_feel", "product_signal"):
            scores[key] = max(0, scores.get(key, 10) - 4 * counts["screenshot-review-error"])

    scores["premium_feel"] = round(
        max(
            0,
            min(
                10,
                (
                    scores["product_signal"]
                    + scores["typography_hierarchy"]
                    + scores["image_truth"]
                    + scores["cta_clarity"]
                    + scores["responsive_polish"]
                    + scores["specificity"]
                )
                / 6,
            ),
        )
    )

    apply_static_audit(scores, static_report)

    weighted_total = sum(scores[key] * weight for key, weight in WEIGHTS.items())
    weighted_max = sum(10 * weight for weight in WEIGHTS.values())
    overall = round((weighted_total / weighted_max) * 100)

    blockers = []
    if overall < 75:
        blockers.append("Overall visual score is below 75.")
    for key in ("product_signal", "cta_clarity", "responsive_polish"):
        if scores[key] < 7:
            blockers.append(f"{LABELS[key]} is below 7.")
    for issue_type in ("broken-image", "blank-canvas", "horizontal-overflow"):
        if counts.get(issue_type, 0):
            blockers.append(f"{counts[issue_type]} {issue_type.replace('-', ' ')} issue(s) detected.")

    priority_issues = [issue for issue, _ in counts.most_common(8)]
    recommended_fixes = [ISSUE_FIXES[issue] for issue in priority_issues if issue in ISSUE_FIXES]
    if static_report:
        for category, count in (static_report.get("by_category") or {}).items():
            if category == "ai-genericity" and count:
                recommended_fixes.append("Rewrite generic AI sections into product-specific proof sections.")
            if category == "typography-system" and count:
                recommended_fixes.append("Strengthen typography hierarchy through family, weight, style, case, or scale.")

    locations = sample_issue_locations(report)
    refinement_prompt = build_refinement_prompt(scores, blockers, recommended_fixes, locations)

    return {
        "overall": overall,
        "scores": scores,
        "labels": LABELS,
        "issue_counts": dict(counts),
        "blockers": blockers,
        "recommended_fixes": recommended_fixes[:8],
        "refinement_prompt": refinement_prompt,
    }


def build_refinement_prompt(scores: dict[str, int], blockers: list[str], fixes: list[str], locations: list[str] | None = None) -> str:
    score_lines = "\n".join(f"- {LABELS[key]}: {value}/10" for key, value in scores.items())
    blocker_lines = "\n".join(f"- {item}" for item in blockers) if blockers else "- No hard blockers detected."
    fix_lines = "\n".join(f"- {item}" for item in fixes[:8]) if fixes else "- Perform one visual polish pass against the VantaForge checklist."
    location_block = ""
    if locations:
        location_lines = "\n".join(f"- {item}" for item in locations)
        location_block = f"Observed issue targets:\n{location_lines}\n\n"
    return (
        "Use VantaForge to refine this UI based on the visual score.\n\n"
        "Current scores:\n"
        f"{score_lines}\n\n"
        "Blocking issues:\n"
        f"{blocker_lines}\n\n"
        f"{location_block}"
        "Fix priorities:\n"
        f"{fix_lines}\n\n"
        "Make focused changes only. Preserve the product direction, improve the first viewport product signal, CTA clarity, responsive polish, image truth, typography hierarchy, and accessibility basics. Then rerun screenshot review and visual scoring."
    )


def markdown_report(result: dict[str, Any]) -> str:
    lines = [
        "# VantaForge Visual Score",
        "",
        f"Overall: {result['overall']}/100",
        "",
        "## Scores",
        "",
    ]
    for key, value in result["scores"].items():
        lines.append(f"- {result['labels'][key]}: {value}/10")
    lines.extend(["", "## Blockers", ""])
    if result["blockers"]:
        lines.extend(f"- {item}" for item in result["blockers"])
    else:
        lines.append("- No hard blockers detected.")
    lines.extend(["", "## Recommended Fixes", ""])
    if result["recommended_fixes"]:
        lines.extend(f"- {item}" for item in result["recommended_fixes"])
    else:
        lines.append("- Perform one visual polish pass against the VantaForge checklist.")
    lines.extend(["", "## Refinement Prompt", "", "```text", result["refinement_prompt"], "```", ""])
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Score a VantaForge screenshot-review report.")
    parser.add_argument("--report", required=True, help="Path to screenshot_review.mjs report.json.")
    parser.add_argument("--static-audit", help="Optional ui_static_audit.py --json report.")
    parser.add_argument("--out", help="Optional JSON output path.")
    parser.add_argument("--markdown", help="Optional Markdown output path.")
    parser.add_argument("--fail-under", type=int, help="Exit nonzero if overall score is below this value.")
    args = parser.parse_args()

    report_path = Path(args.report).resolve()
    report = load_json(report_path)
    static_report = load_json(Path(args.static_audit).resolve()) if args.static_audit else None
    result = score_report(report, static_report)

    output = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)

    if args.markdown:
        Path(args.markdown).write_text(markdown_report(result), encoding="utf-8")

    if args.fail_under is not None and result["overall"] < args.fail_under:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
