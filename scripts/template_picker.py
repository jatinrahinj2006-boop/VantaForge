#!/usr/bin/env python3
"""Pick a VantaForge mode and template from a short project description."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


KEYWORDS = {
    "saas-dashboard": ["dashboard", "crm", "analytics", "admin", "internal", "metrics", "pipeline", "table", "operations"],
    "ecommerce-product": ["ecommerce", "product page", "cart", "checkout", "buy", "variant", "store", "shop", "booking"],
    "editorial-venue": ["restaurant", "hotel", "venue", "supper", "club", "bar", "cafe", "event", "luxury", "editorial"],
    "portfolio-case-study": ["portfolio", "case study", "designer", "developer", "studio", "agency", "creator", "work"],
    "motion-3d-hero": ["3d", "spline", "three.js", "motion", "animation", "lottie", "rive", "gsap", "cinematic"],
}

MODE_BY_TEMPLATE = {
    "saas-dashboard": "saas-dashboard",
    "ecommerce-product": "ecommerce",
    "editorial-venue": "cinematic",
    "portfolio-case-study": "portfolio",
    "motion-3d-hero": "motion-3d",
}


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_registry(root: Path) -> dict:
    return json.loads((root / "assets" / "templates" / "registry.json").read_text(encoding="utf-8"))


def pick_template(text: str) -> tuple[str, str, list[str]]:
    lower = text.lower()
    scores: dict[str, int] = {}
    reasons: dict[str, list[str]] = {}
    for template_id, words in KEYWORDS.items():
        hits = [word for word in words if word in lower]
        if hits:
            scores[template_id] = len(hits)
            reasons[template_id] = hits
    if not scores:
        return "react-vite-starter", "premium-build", ["No specific mode keywords matched; use the general starter."]
    best = sorted(scores.items(), key=lambda item: (-item[1], item[0]))[0][0]
    return best, MODE_BY_TEMPLATE[best], reasons[best]


def main() -> int:
    parser = argparse.ArgumentParser(description="Pick a VantaForge template.")
    parser.add_argument("description", nargs="*", help="Project description or prompt text.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON.")
    args = parser.parse_args()

    text = " ".join(args.description).strip()
    if not text:
        parser.error("Provide a project description.")

    root = skill_root()
    registry = load_registry(root)
    template_id, mode, reasons = pick_template(text)
    template = None
    for item in registry.get("templates", []):
        if item["id"] == template_id:
            template = item
            break

    result = {
        "mode": mode,
        "template_id": template_id,
        "template_path": template["path"] if template else "assets/react-vite-starter",
        "reasons": reasons,
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Mode: {result['mode']}")
        print(f"Template: {result['template_id']}")
        print(f"Path: {result['template_path']}")
        print("Reasons: " + ", ".join(result["reasons"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
