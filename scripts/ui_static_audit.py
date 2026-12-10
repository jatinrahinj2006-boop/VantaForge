#!/usr/bin/env python3
"""Static audit for common premium UI failure modes.

This catches obvious issues before screenshot review. It does not replace visual QA.
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse


TEXT_EXTENSIONS = {".css", ".scss", ".sass", ".html", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
MARKUP_EXTENSIONS = {".html", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "coverage", ".turbo"}

HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b|rgb[a]?\([^)]+\)|hsl[a]?\([^)]+\)")
VW_FONT_RE = re.compile(r"font-size\s*:\s*[^;]*vw", re.IGNORECASE)
NEGATIVE_TRACKING_RE = re.compile(r"letter-spacing\s*:\s*-\d", re.IGNORECASE)
FIXED_WIDTH_RE = re.compile(r"(?<!max-)(?:width|min-width)\s*:\s*(\d{3,})px", re.IGNORECASE)
FIXED_HEIGHT_RE = re.compile(r"height\s*:\s*(\d{2,})px", re.IGNORECASE)
OVERFLOW_RISK_RE = re.compile(r"[^{}]*{[^{}]*(?:white-space\s*:\s*nowrap)[^{}]*(?:width|min-width|height|overflow\s*:\s*hidden)[^{}]*}", re.IGNORECASE)
IMAGE_SRC_RE = re.compile(r"""(?:src|href)\s*=\s*["']([^"']+\.(?:png|jpe?g|webp|gif|svg|avif))["']""", re.IGNORECASE)
JS_IMAGE_RE = re.compile(r"""["']([^"']+\.(?:png|jpe?g|webp|gif|svg|avif))["']""", re.IGNORECASE)
BUTTON_LIKE_RE = re.compile(r"<button\b|role=[\"']button[\"']|className=[\"'][^\"']*(?:button|btn|cta)[^\"']*[\"']", re.IGNORECASE)
STATE_RE = re.compile(r":hover|:focus|:focus-visible|aria-disabled|disabled|data-state|aria-selected|aria-current", re.IGNORECASE)
CSS_RULE_RE = re.compile(r"([^{}]+){([^{}]+)}", re.MULTILINE)
FOREGROUND_RE = re.compile(r"(?<!-)color\s*:\s*(#[0-9a-fA-F]{3,8})", re.IGNORECASE)
BACKGROUND_RE = re.compile(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3,8})", re.IGNORECASE)
OUTLINE_NONE_RE = re.compile(r"outline\s*:\s*(none|0)\s*;", re.IGNORECASE)
OUTLINE_FOCUS_RE = re.compile(r":focus[^{]*\{[^}]*outline\s*:", re.IGNORECASE)
PX_FONT_SIZE_RE = re.compile(r"font-size\s*:\s*(\d+)px", re.IGNORECASE)
CSS_BG_IMAGE_RE = re.compile(r"background-image\s*:", re.IGNORECASE)
CSS_BG_COLOR_RE = re.compile(r"background(?:-color)?\s*:\s*(?:#[0-9a-fA-F]{3,8}|rgba?\([^)]+\)|transparent|inherit|initial|unset)", re.IGNORECASE)
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;{}]+)", re.IGNORECASE)
FONT_WEIGHT_RE = re.compile(r"font-weight\s*:\s*([^;{}]+)", re.IGNORECASE)
FONT_STYLE_RE = re.compile(r"font-style\s*:\s*(italic|oblique)", re.IGNORECASE)
TEXT_TRANSFORM_RE = re.compile(r"text-transform\s*:\s*(uppercase|lowercase|capitalize)", re.IGNORECASE)
ANIMATION_RE = re.compile(r"@keyframes\b|animation(?:-name)?\s*:", re.IGNORECASE)
REDUCED_MOTION_RE = re.compile(r"prefers-reduced-motion", re.IGNORECASE)
AI_GRADIENT_RE = re.compile(r"(?:from-(?:indigo|purple|violet)-\d+[^\"'>\n]*(?:to-(?:purple|cyan|pink|fuchsia)-\d+))|(?:#6366f1[^;}\n]*#8b5cf6)", re.IGNORECASE)
IMG_NO_ALT_RE = re.compile(r"<img\b(?![^>]*\balt=)", re.IGNORECASE)
CARD_NESTED_RE = re.compile(r"<(div|section|article|main|aside)\b[^>]*\b(class|className)=[\"'][^\"']*(?:card|rounded)[^\"']*[\"'][^>]*>[\s\S]*<\1\b[^>]*\b(class|className)=[\"'][^\"']*(?:card|rounded)[^\"']*[\"']", re.IGNORECASE)
GENERIC_TERMS = [
    "gradient orb",
    r"\borb\b",
    "bokeh",
    "lorem ipsum",
    "ai-powered platform",
    "seamless experience",
    "unlock your potential",
    "revolutionize",
    "supercharge",
    "next-generation",
    "all-in-one platform",
    "beautifully designed",
]
AI_SECTION_HEADINGS = [
    "features",
    "testimonials",
    "pricing",
    "faq",
    "get started",
]


def iter_files(root: Path, exclude_dirs: set[str] | None = None):
    excluded = SKIP_DIRS | (exclude_dirs or set())
    for path in root.rglob("*"):
        if any(part in excluded for part in path.parts):
            continue
        if path.is_file() and path.suffix.lower() in TEXT_EXTENSIONS:
            yield path


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="utf-8", errors="ignore")


def line_number(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def add_issue(issues: list[dict[str, str | int]], root: Path, path: Path, line: int, message: str, category: str, severity: str = "warn"):
    rel = path.relative_to(root)
    issues.append({
        "file": str(rel),
        "line": line,
        "category": category,
        "severity": severity,
        "message": message,
    })


def expand_hex(value: str) -> str | None:
    value = value.strip().lower()
    if not value.startswith("#"):
        return None
    raw = value[1:]
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) not in {6, 8}:
        return None
    return raw[:6]


def parse_rgb(value: str) -> tuple[int, int, int] | None:
    value = value.strip().lower()
    if not value.startswith("rgb(") and not value.startswith("rgba("):
        return None
    inner = value[value.find("(") + 1:value.rfind(")")]
    parts = [p.strip() for p in inner.split(",")]
    if len(parts) < 3:
        return None
    try:
        r = int(parts[0])
        g = int(parts[1])
        b = int(parts[2])
        if 0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255:
            return (r, g, b)
    except ValueError:
        pass
    return None


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{r:02x}{g:02x}{b:02x}"


def rel_luminance(hex_color: str) -> float | None:
    hex_color = hex_color.strip()
    rgb_match = parse_rgb(hex_color)
    if rgb_match:
        hex_color = rgb_to_hex(*rgb_match)
    raw = expand_hex(hex_color)
    if raw is None:
        return None
    channels = [int(raw[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    adjusted = []
    for channel in channels:
        adjusted.append(channel / 12.92 if channel <= 0.03928 else ((channel + 0.055) / 1.055) ** 2.4)
    return 0.2126 * adjusted[0] + 0.7152 * adjusted[1] + 0.0722 * adjusted[2]


def contrast_ratio(a: str, b: str) -> float | None:
    first = rel_luminance(a)
    second = rel_luminance(b)
    if first is None or second is None:
        return None
    lighter = max(first, second)
    darker = min(first, second)
    return (lighter + 0.05) / (darker + 0.05)


def is_remote_or_data(path: str) -> bool:
    parsed = urlparse(path)
    return parsed.scheme in {"http", "https", "data", "blob"}


def local_asset_exists(root: Path, file_path: Path, asset: str) -> bool:
    clean_asset = asset.split("#", 1)[0].split("?", 1)[0]
    if clean_asset.startswith("/"):
        candidates = [root / clean_asset.lstrip("/"), root / "public" / clean_asset.lstrip("/")]
    else:
        candidates = [file_path.parent / clean_asset, root / "public" / clean_asset]
    return any(candidate.exists() for candidate in candidates)


def rgb_to_hue_bucket(hex_color: str) -> int | None:
    raw = expand_hex(hex_color)
    if raw is None:
        try:
            rgb_match = parse_rgb(hex_color)
            if rgb_match:
                r, g, b = rgb_match
            else:
                return None
        except (ValueError, TypeError):
            return None
    else:
        r = int(raw[0:2], 16)
        g = int(raw[2:4], 16)
        b = int(raw[4:6], 16)
    
    r, g, b = r / 255, g / 255, b / 255
    max_c = max(r, g, b)
    min_c = min(r, g, b)
    
    if max_c == min_c:
        return 0
    
    if max_c == r:
        hue = 60 * ((g - b) / (max_c - min_c)) % 360
    elif max_c == g:
        hue = 60 * ((b - r) / (max_c - min_c)) + 120
    else:
        hue = 60 * ((r - g) / (max_c - min_c)) + 240
    
    if hue < 0:
        hue += 360
    
    bucket = int(hue // 30)
    return bucket


def hex_color_to_hue_bucket(hex_color: str) -> int | None:
    hex_color = hex_color.strip().lower()
    rgb_match = parse_rgb(hex_color)
    if rgb_match:
        hex_color = rgb_to_hex(*rgb_match)
    return rgb_to_hue_bucket(hex_color)


def audit(root: Path, severity_filter: str = "all", exclude_dirs: set[str] | None = None) -> tuple[list[dict[str, str | int]], Counter[str], dict[str, int]]:
    issues: list[dict[str, str | int]] = []
    colors: Counter[str] = Counter()
    headings: Counter[str] = Counter()
    font_families: Counter[str] = Counter()
    font_weights: set[str] = set()
    has_font_style_contrast = False
    has_text_transform_contrast = False
    has_animations = False
    has_reduced_motion = False
    button_like_count = 0
    state_count = 0

    for path in iter_files(root, exclude_dirs=exclude_dirs):
        text = read_text(path)

        if ANIMATION_RE.search(text):
            has_animations = True
        if REDUCED_MOTION_RE.search(text):
            has_reduced_motion = True
        for match in AI_GRADIENT_RE.finditer(text):
            add_issue(issues, root, path, line_number(text, match.start()), "Default AI indigo/purple/cyan gradient detected; use a palette derived from the product.", "ai-genericity")

        for match in COLOR_RE.finditer(text):
            colors[match.group(0).lower()] += 1

        for match in FONT_FAMILY_RE.finditer(text):
            family = re.sub(r"\s+", " ", match.group(1).strip().lower())
            font_families[family] += 1

        for match in FONT_WEIGHT_RE.finditer(text):
            font_weights.add(match.group(1).strip().lower())

        if FONT_STYLE_RE.search(text):
            has_font_style_contrast = True

        if TEXT_TRANSFORM_RE.search(text):
            has_text_transform_contrast = True

        state_count += len(STATE_RE.findall(text))

        for match in VW_FONT_RE.finditer(text):
            add_issue(issues, root, path, line_number(text, match.start()), "Avoid viewport-width font sizing; use responsive constraints instead.", "responsive-layout")

        for match in NEGATIVE_TRACKING_RE.finditer(text):
            add_issue(issues, root, path, line_number(text, match.start()), "Avoid negative letter spacing in UI text.", "typography")

        for match in FIXED_WIDTH_RE.finditer(text):
            width = int(match.group(1))
            if width > 430:
                add_issue(issues, root, path, line_number(text, match.start()), f"Large fixed width detected ({width}px); check mobile responsiveness.", "responsive-layout")

        for match in OVERFLOW_RISK_RE.finditer(text):
            add_issue(issues, root, path, line_number(text, match.start()), "Possible text overflow risk: nowrap combined with fixed sizing or hidden overflow in one rule.", "text-overflow")

        has_outline_none = OUTLINE_NONE_RE.search(text)
        if has_outline_none:
            has_focus_override = OUTLINE_FOCUS_RE.search(text)
            if not has_focus_override:
                add_issue(issues, root, path, line_number(text, has_outline_none.start()), "Outline removal without replacement: 'outline: none' found without :focus override. This removes focus indicators for keyboard users.", "accessibility", "error")

        for match in PX_FONT_SIZE_RE.finditer(text):
            add_issue(issues, root, path, line_number(text, match.start()), f"Hardcoded px font size: {match.group(1)}px. Consider using rem units for better accessibility and responsive scaling.", "typography")

        if path.suffix.lower() in MARKUP_EXTENSIONS:
            for img_match in IMG_NO_ALT_RE.finditer(text):
                add_issue(issues, root, path, line_number(text, img_match.start()), "Missing alt attribute on <img> tag. Add alt text for screen reader accessibility.", "accessibility")

            for card_match in CARD_NESTED_RE.finditer(text):
                add_issue(issues, root, path, line_number(text, card_match.start()), "Card nesting detected: card/rounded component nested inside another card/rounded component. Consider flattening the structure.", "component-structure")

        lower_text = text.lower()
        for term in GENERIC_TERMS:
            if term.startswith("\\"):
                if re.search(term, lower_text):
                    add_issue(issues, root, path, line_number(text, re.search(term, lower_text).start()), f"Generic AI/UI phrase or visual trope found: '{term}'.", "ai-genericity")
            else:
                index = lower_text.find(term)
                if index != -1:
                    add_issue(issues, root, path, line_number(text, index), f"Generic AI/UI phrase or visual trope found: '{term}'.", "ai-genericity")

        if path.suffix.lower() in MARKUP_EXTENSIONS:
            button_like_count += len(BUTTON_LIKE_RE.findall(text))

            for asset_match in IMAGE_SRC_RE.finditer(text):
                asset = asset_match.group(1)
                if not is_remote_or_data(asset) and not local_asset_exists(root, path, asset):
                    add_issue(issues, root, path, line_number(text, asset_match.start()), f"Referenced image may be missing: {asset}", "broken-images", "error")

            for asset_match in JS_IMAGE_RE.finditer(text):
                asset = asset_match.group(1)
                if asset.startswith(".") and not local_asset_exists(root, path, asset):
                    add_issue(issues, root, path, line_number(text, asset_match.start()), f"Referenced image may be missing: {asset}", "broken-images", "error")

            for heading in AI_SECTION_HEADINGS:
                if re.search(rf">\s*{re.escape(heading)}\s*<|[\"']{re.escape(heading)}[\"']", lower_text):
                    headings[heading] += 1

        for rule in CSS_RULE_RE.finditer(text):
            body = rule.group(2)
            foreground = FOREGROUND_RE.search(body)
            background = BACKGROUND_RE.search(body)
            if foreground and background:
                first = foreground.group(1)
                second = background.group(1)
                ratio = contrast_ratio(first, second)
                if ratio is not None and ratio < 4.5:
                    add_issue(issues, root, path, line_number(text, rule.start()), f"Low contrast foreground/background pair: {first} on {second} ({ratio:.2f}:1).", "contrast")

    if button_like_count and state_count == 0:
        issues.append({
            "file": ".",
            "line": 1,
            "category": "missing-states",
            "severity": "warn",
            "message": "Interactive controls found but no hover/focus/disabled/selected states were detected.",
        })

    if font_families:
        system_only = all(("system-ui" in family or "sans-serif" in family or "serif" == family or "monospace" in family) for family in font_families)
        has_type_contrast = len(font_families) >= 2 or len(font_weights) >= 4 or has_font_style_contrast or has_text_transform_contrast
        if not has_type_contrast:
            issues.append({
                "file": ".",
                "line": 1,
                "category": "typography-system",
                "severity": "warn",
                "message": "Typography system may be too flat: only one family/style range detected. Use a second face or stronger contrast through weight, style, scale, case, or spacing when the product calls for it.",
            })

    repeated_generic_sections = [name for name, count in headings.items() if count > 1]
    if len(headings) >= 4 or repeated_generic_sections:
        issues.append({
            "file": ".",
            "line": 1,
            "category": "ai-genericity",
            "severity": "warn",
            "message": "Common AI landing-page section pattern detected. Make section structure more specific to the product.",
        })

    unique_colors = set(colors.keys())
    if len(unique_colors) >= 3:
        hue_buckets = Counter()
        for color in unique_colors:
            bucket = hex_color_to_hue_bucket(color)
            if bucket is not None:
                hue_buckets[bucket] += 1
        
        if hue_buckets:
            total_buckets = sum(hue_buckets.values())
            max_bucket_count = max(hue_buckets.values())
            if max_bucket_count >= total_buckets * 0.8:
                issues.append({
                    "file": ".",
                    "line": 1,
                    "category": "visual-system",
                    "severity": "warn",
                    "message": f"Palette may be too monochromatic: {max_bucket_count}/{total_buckets} unique colors fall in a single hue bucket. Consider adding complementary colors.",
                })

    if has_animations and not has_reduced_motion:
        issues.append({
            "file": ".",
            "line": 1,
            "category": "accessibility",
            "severity": "warn",
            "message": "CSS animations/keyframes detected without any prefers-reduced-motion media query.",
        })

    by_category: dict[str, int] = Counter()
    for issue in issues:
        by_category[issue["category"]] += 1

    severity_priority = {"error": 0, "warn": 1}
    if severity_filter != "all":
        filtered_issues = []
        for issue in issues:
            if severity_priority.get(issue["severity"], 1) <= severity_priority.get(severity_filter, 1):
                filtered_issues.append(issue)
        issues = filtered_issues

    return issues, colors, by_category


def _check_css_background_fallbacks(root: Path, issues: list[dict[str, str | int]], fix: bool = False) -> list[dict[str, str | int]]:
    """Check CSS rules for background-image without background-color fallback."""
    for path in iter_files(root):
        if path.suffix.lower() not in TEXT_EXTENSIONS:
            continue
        text = read_text(path)
        changed = False
        rules = list(CSS_RULE_RE.finditer(text))
        for rule in reversed(rules):
            body = rule.group(2)
            if not CSS_BG_IMAGE_RE.search(body):
                continue
            if CSS_BG_COLOR_RE.search(body):
                continue
            rel = path.relative_to(root)
            add_issue(issues, root, path, line_number(text, rule.start()),
                      f"CSS background-image without background-color fallback in: {rel}",
                      "broken-images", "error")
            if fix:
                new_body = body.rstrip() + " background-color: #1a1a1a; "
                text = text[:rule.start()] + rule.group(1) + "{" + new_body + "}" + text[rule.end():]
                changed = True
        if changed:
            path.write_text(text, encoding="utf-8")
    return issues


def main() -> int:
    parser = argparse.ArgumentParser(description="Run a static premium UI audit.")
    parser.add_argument("path", nargs="?", default=".", help="Project or file path to audit.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    parser.add_argument("--severity", choices=["all", "warn", "error"], default="all", help="Filter issues by severity level or above.")
    parser.add_argument("--fix", action="store_true", help="Add fallback background colors to CSS image rules when missing.")
    parser.add_argument("--exclude", action="append", default=[], help="Directory name to exclude from the scan. Can be repeated.")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"Path does not exist: {root}")
        return 2

    scan_root = root if root.is_dir() else root.parent
    issues, colors, by_category = audit(scan_root, severity_filter=args.severity, exclude_dirs=set(args.exclude))

    # CSS image fallbacks can be safely approximated with a color; HTML image behavior
    # is reviewed through alt text, local asset checks, and runtime visual inspection.
    issues = _check_css_background_fallbacks(scan_root, issues, fix=args.fix)

    by_category = Counter()
    for issue in issues:
        by_category[issue["category"]] += 1

    if args.json:
        print(json.dumps({
            "scanned": str(scan_root),
            "issue_count": len(issues),
            "by_category": dict(by_category),
            "issues": issues,
            "colors": colors.most_common(20),
        }, indent=2))
        return 1 if issues else 0

    print("VantaForge static audit")
    print(f"Scanned: {scan_root}")
    print(f"Issues: {len(issues)}")
    for issue in issues:
        print(f"- {issue['file']}:{issue['line']} [{issue['severity']}/{issue['category']}] {issue['message']}")

    if by_category:
        print("\nIssues by category:")
        category_parts = []
        for cat, count in sorted(by_category.items()):
            category_parts.append(f"{cat}: {count}")
        print(", ".join(category_parts))

    if colors:
        print("\nMost repeated colors:")
        for color, count in colors.most_common(12):
            print(f"- {color}: {count}")
    else:
        print("\nNo CSS color literals found.")

    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
