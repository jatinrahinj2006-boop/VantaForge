#!/usr/bin/env python3
"""Extract a compact Design DNA summary (stack, tokens, colors, fonts, breakpoints) from an existing UI project."""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


SKIP_DIRS = {"node_modules", ".git", "dist", "build", ".next", "coverage", ".turbo", ".self-test-tmp", "vantaforge-review", "vantaforge-screenshots"}
STYLE_EXTENSIONS = {".css", ".scss", ".sass", ".html", ".js", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}

CSS_VAR_RE = re.compile(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;{}\n]+)")
HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
FONT_FAMILY_RE = re.compile(r"font-family\s*:\s*([^;{}\n]+)", re.IGNORECASE)
RADIUS_RE = re.compile(r"border-radius\s*:\s*([^;{}\n]+)", re.IGNORECASE)
MEDIA_BP_RE = re.compile(r"@media[^{]*\((?:min|max)-width\s*:\s*([^)]+)\)", re.IGNORECASE)


def detect_stack(root: Path, extensions: Counter[str]) -> list[str]:
    stack: list[str] = []
    pkg_path = root / "package.json"
    if pkg_path.exists():
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
            deps = {**(pkg.get("dependencies") or {}), **(pkg.get("devDependencies") or {})}
            for name, label in [
                ("next", "Next.js"),
                ("react", "React"),
                ("vue", "Vue"),
                ("svelte", "Svelte"),
                ("astro", "Astro"),
                ("tailwindcss", "Tailwind CSS"),
                ("framer-motion", "Framer Motion"),
                ("motion", "Motion"),
                ("gsap", "GSAP"),
                ("three", "Three.js"),
            ]:
                if name in deps:
                    stack.append(label)
        except (OSError, json.JSONDecodeError):
            pass
    if not stack:
        if extensions[".tsx"] or extensions[".jsx"]:
            stack.append("React/JSX")
        elif extensions[".vue"]:
            stack.append("Vue")
        elif extensions[".svelte"]:
            stack.append("Svelte")
        elif extensions[".html"]:
            stack.append("HTML/CSS/JS")
    if (root / "tailwind.config.js").exists() or (root / "tailwind.config.ts").exists() or (root / "tailwind.config.mjs").exists():
        if "Tailwind CSS" not in stack:
            stack.append("Tailwind CSS")
    return stack


def extract_dna(root: Path, exclude_dirs: set[str] | None = None) -> dict[str, Any]:
    excluded = SKIP_DIRS | (exclude_dirs or set())
    extensions: Counter[str] = Counter()
    css_vars: dict[str, str] = {}
    colors: Counter[str] = Counter()
    fonts: Counter[str] = Counter()
    radii: Counter[str] = Counter()
    breakpoints: Counter[str] = Counter()
    scanned_files = 0

    for path in root.rglob("*"):
        if any(part in excluded for part in path.parts):
            continue
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        if suffix not in STYLE_EXTENSIONS:
            continue
        extensions[suffix] += 1
        scanned_files += 1
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue

        if suffix in {".css", ".scss", ".sass", ".html"}:
            for name, val in CSS_VAR_RE.findall(text):
                if len(css_vars) < 40 and name not in css_vars:
                    css_vars[name] = val.strip()
            for font in FONT_FAMILY_RE.findall(text):
                cleaned = " ".join(font.strip().split())
                if cleaned and cleaned not in {"inherit", "initial", "unset"}:
                    fonts[cleaned] += 1
            for radius in RADIUS_RE.findall(text):
                cleaned = radius.strip()
                if cleaned and cleaned not in {"0", "0px", "inherit"}:
                    radii[cleaned] += 1
            for bp in MEDIA_BP_RE.findall(text):
                breakpoints[bp.strip()] += 1

        for color in HEX_RE.findall(text):
            colors[color.lower()] += 1

    return {
        "root": str(root.resolve()),
        "scanned_files": scanned_files,
        "stack": detect_stack(root, extensions),
        "file_types": dict(extensions.most_common(8)),
        "top_colors": [{"value": k, "count": v} for k, v in colors.most_common(10)],
        "fonts": [{"value": k, "count": v} for k, v in fonts.most_common(6)],
        "radii": [{"value": k, "count": v} for k, v in radii.most_common(6)],
        "breakpoints": [{"value": k, "count": v} for k, v in breakpoints.most_common(8)],
        "css_variables": css_vars,
    }


def to_markdown(dna: dict[str, Any]) -> str:
    lines = [
        "# Design DNA Summary",
        "",
        f"- **Root:** `{dna['root']}`",
        f"- **Scanned UI files:** {dna['scanned_files']}",
        f"- **Detected stack:** {', '.join(dna['stack']) if dna['stack'] else 'Unknown'}",
        "",
        "## Palette (Top Hex Colors)",
    ]
    lines.extend(f"- `{item['value']}` ({item['count']}x)" for item in dna["top_colors"]) or lines.append("- None detected")
    lines.extend(["", "## Typography"])
    lines.extend(f"- `{item['value']}` ({item['count']}x)" for item in dna["fonts"]) or lines.append("- None detected")
    lines.extend(["", "## Breakpoints & Radii"])
    if dna["breakpoints"]:
        lines.append("- Breakpoints: " + ", ".join(f"`{b['value']}`" for b in dna["breakpoints"]))
    if dna["radii"]:
        lines.append("- Radii: " + ", ".join(f"`{r['value']}`" for r in dna["radii"]))
    if dna["css_variables"]:
        lines.extend(["", "## Sample CSS Variables"])
        for name, val in list(dna["css_variables"].items())[:15]:
            lines.append(f"- `{name}: {val}`")
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract existing Design DNA tokens from a UI project.")
    parser.add_argument("path", nargs="?", default=".", help="Project directory to scan.")
    parser.add_argument("--exclude", action="append", default=[], help="Directory names to skip.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--out", help="Optional output file path.")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not root.exists():
        raise SystemExit(f"Path does not exist: {root}")

    dna = extract_dna(root, exclude_dirs=set(args.exclude))
    output = json.dumps(dna, indent=2) + "\n" if args.json else to_markdown(dna)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
