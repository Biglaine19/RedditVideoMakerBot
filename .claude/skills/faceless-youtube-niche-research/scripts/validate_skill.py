#!/usr/bin/env python3
"""Validate the faceless YouTube niche research skill package."""

from __future__ import annotations

import re
import sys
from pathlib import Path


REQUIRED_FILES = (
    "SKILL.md",
    "README.md",
    "LICENSE",
    "agents/openai.yaml",
    "assets/report-template.html",
    "references/policy-gate.md",
    "references/sources-and-evidence.md",
    "references/research-method.md",
    "references/output-schema.md",
    "tests/scenarios.md",
)

REQUIRED_SKILL_TERMS = (
    "Best opportunities",
    "Experimental",
    "Avoid",
    "unknown",
    "estimate",
    "30M+",
    "60 days",
    "90 days",
    "Google Trends",
    "confirmed",
    "strong evidence",
    "likely eligible",
    "not eligible",
    "standalone HTML",
)


def report_errors(messages: list[str]) -> int:
    for message in messages:
        print(f"ERROR: {message}")
    return 1


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    errors: list[str] = []

    for relative in REQUIRED_FILES:
        if not (root / relative).is_file():
            errors.append(f"missing required file: {relative}")

    skill_path = root / "SKILL.md"
    if not skill_path.is_file():
        return report_errors(errors)

    skill = skill_path.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\n(.*?)\n---\n", skill, re.DOTALL)
    if not frontmatter:
        errors.append("SKILL.md has no valid YAML-style frontmatter block")
    else:
        metadata = frontmatter.group(1)
        expected_name = r"^name:\s+faceless-youtube-niche-research\s*$"
        if not re.search(expected_name, metadata, re.MULTILINE):
            errors.append("frontmatter name is missing or does not match the folder")
        description = re.search(r"^description:\s+(.+)$", metadata, re.MULTILINE)
        if not description or len(description.group(1).strip()) < 40:
            errors.append("frontmatter description is missing or too vague")

    openai_yaml_path = root / "agents/openai.yaml"
    if openai_yaml_path.is_file():
        openai_yaml = openai_yaml_path.read_text(encoding="utf-8")
        yaml_shape = (
            r"\Ainterface:\s*\n",
            r'^  display_name: "[^"\n]+"\s*$',
            r'^  short_description: "[^"\n]{25,64}"\s*$',
            r'^  default_prompt: "[^"\n]*\$faceless-youtube-niche-research[^"\n]*"\s*$',
        )
        for pattern in yaml_shape:
            if not re.search(pattern, openai_yaml, re.MULTILINE):
                errors.append(f"agents/openai.yaml fails expected syntax: {pattern}")

    for term in REQUIRED_SKILL_TERMS:
        if term not in skill:
            errors.append(f"SKILL.md is missing invariant term: {term}")

    referenced = set(re.findall(r"\((references/[^)]+\.md)\)", skill))
    reference_dir = root / "references"
    if reference_dir.is_dir():
        expected_refs = {
            str(path.relative_to(root)).replace("\\", "/")
            for path in reference_dir.glob("*.md")
        }
        for relative in sorted(expected_refs - referenced):
            errors.append(f"reference is not routed from SKILL.md: {relative}")

    template_path = root / "assets/report-template.html"
    if template_path.is_file():
        template = template_path.read_text(encoding="utf-8")
        html_checks = (
            "<!doctype html>",
            "<meta name=\"viewport\"",
            "prefers-reduced-motion",
            "@media print",
            "{{REPORT_BODY}}",
            "Method adapted from",
            "https://github.com/notageek88/faceless-youtube-niche-research",
        )
        for item in html_checks:
            if item not in template:
                errors.append(f"HTML template is missing: {item}")

    text_files = [
        path
        for path in root.rglob("*")
        if path.is_file() and path.suffix.lower() in {".md", ".yaml", ".yml"}
    ]
    all_text = "\n".join(path.read_text(encoding="utf-8") for path in text_files)
    for placeholder in ("TODO", "YOUR_SKILL", "REPLACE_ME"):
        if placeholder in all_text:
            errors.append(f"unfinished scaffold placeholder found: {placeholder}")

    if errors:
        return report_errors(errors)

    print(f"OK: {root.name} package structure and research invariants are valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
