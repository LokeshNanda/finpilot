"""
Rule-based categorization engine.

Loads YAML rules and matches transaction descriptions to categories.
"""

import re
from pathlib import Path
from typing import Any

import yaml

RULES_PATH = Path(__file__).resolve().parent.parent.parent / "rules" / "default_rules.yaml"


def load_rules(path: Path | None = None) -> list[dict[str, Any]]:
    """
    Load categorization rules from YAML file.

    Returns list of rule dicts with pattern, category, subcategory, priority.
    """
    p = path or RULES_PATH
    if not p.exists():
        return []
    with open(p) as f:
        data = yaml.safe_load(f)
    rules = data.get("rules", [])
    return sorted(rules, key=lambda r: r.get("priority", 0), reverse=True)


def categorize(description: str, rules: list[dict[str, Any]] | None = None) -> tuple[str | None, str | None]:
    """
    Match transaction description against rules.

    Returns (category, subcategory) or (None, None) if no match.
    """
    rules = rules or load_rules()
    desc_upper = description.upper()
    for rule in rules:
        pattern = rule.get("pattern", "")
        if not pattern:
            continue
        try:
            if re.search(pattern, desc_upper, re.IGNORECASE):
                return (
                    rule.get("category"),
                    rule.get("subcategory"),
                )
        except re.error:
            if pattern.upper() in desc_upper:
                return (
                    rule.get("category"),
                    rule.get("subcategory"),
                )
    return (None, None)
