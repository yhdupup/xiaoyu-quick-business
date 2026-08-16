#!/usr/bin/env python3
"""Validate coverage and attribution in a business research evidence pack."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


MINIMUMS = {
    "quick": {"leaders": 2, "sources": 3, "scenarios": 3},
    "standard": {"leaders": 3, "sources": 5, "scenarios": 4},
    "deep": {"leaders": 4, "sources": 8, "scenarios": 5},
}

CLAIM_TYPES = {"fact", "company_claim", "inference", "unknown"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Check a xiaoyu-quick-business JSON evidence pack."
    )
    parser.add_argument("pack", type=Path, help="Path to the evidence-pack JSON file")
    parser.add_argument(
        "--mode", choices=MINIMUMS, default="standard", help="Coverage mode"
    )
    return parser.parse_args()


def load_pack(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ValueError(f"file not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"invalid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("top-level JSON value must be an object")
    return data


def validate(data: dict, mode: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    minimum = MINIMUMS[mode]

    topic = data.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        errors.append("missing non-empty topic")

    leaders = data.get("leaders", [])
    if not isinstance(leaders, list):
        errors.append("leaders must be a list")
        leaders = []
    if len(leaders) < minimum["leaders"]:
        errors.append(
            f"leader coverage is {len(leaders)}; {mode} mode requires "
            f"at least {minimum['leaders']}"
        )

    users = data.get("users", [])
    if not isinstance(users, list) or not users:
        errors.append("users must be a non-empty list")

    scenarios = data.get("scenarios", [])
    if not isinstance(scenarios, list):
        errors.append("scenarios must be a list")
        scenarios = []
    if len(scenarios) < minimum["scenarios"]:
        errors.append(
            f"scenario coverage is {len(scenarios)}; {mode} mode requires "
            f"at least {minimum['scenarios']}"
        )

    needs = data.get("needs", [])
    if not isinstance(needs, list) or not needs:
        errors.append("needs must be a non-empty list")

    sources = data.get("sources", [])
    if not isinstance(sources, list):
        errors.append("sources must be a list")
        sources = []
    if len(sources) < minimum["sources"]:
        errors.append(
            f"source coverage is {len(sources)}; {mode} mode requires "
            f"at least {minimum['sources']}"
        )

    source_ids: set[str] = set()
    official_count = 0
    independent_count = 0
    for index, source in enumerate(sources, start=1):
        if not isinstance(source, dict):
            errors.append(f"source {index} must be an object")
            continue
        source_id = source.get("id")
        if not isinstance(source_id, str) or not source_id.strip():
            errors.append(f"source {index} is missing id")
        elif source_id in source_ids:
            errors.append(f"duplicate source id: {source_id}")
        else:
            source_ids.add(source_id)
        for field in ("title", "url", "source_type", "date"):
            if not source.get(field):
                warnings.append(f"source {source_id or index} is missing {field}")
        source_type = source.get("source_type")
        if source_type in {"official", "regulator", "financial_filing"}:
            official_count += 1
        if source_type in {
            "customer",
            "procurement",
            "research",
            "media",
            "review",
        }:
            independent_count += 1

    if sources and official_count == 0:
        warnings.append("no official, regulatory, or financial-filing source")
    if sources and independent_count == 0:
        warnings.append("no independent customer, research, media, or review source")

    claims = data.get("claims", [])
    if not isinstance(claims, list) or not claims:
        errors.append("claims must be a non-empty list")
        claims = []
    for index, claim in enumerate(claims, start=1):
        if not isinstance(claim, dict):
            errors.append(f"claim {index} must be an object")
            continue
        if not claim.get("text"):
            errors.append(f"claim {index} is missing text")
        claim_type = claim.get("type")
        if claim_type not in CLAIM_TYPES:
            errors.append(
                f"claim {index} has invalid type {claim_type!r}; "
                f"expected one of {sorted(CLAIM_TYPES)}"
            )
        cited = claim.get("source_ids", [])
        if not isinstance(cited, list):
            errors.append(f"claim {index} source_ids must be a list")
            cited = []
        missing = [item for item in cited if item not in source_ids]
        if missing:
            errors.append(f"claim {index} cites unknown sources: {missing}")
        if claim_type in {"fact", "company_claim"} and not cited:
            errors.append(f"claim {index} of type {claim_type} has no source")
        if claim_type == "inference" and not claim.get("reasoning"):
            warnings.append(f"inference claim {index} is missing reasoning")

    dimensions = data.get("dimensions", {})
    required_dimensions = {
        "category",
        "buyer",
        "users",
        "scenarios",
        "needs",
        "alternatives",
        "success_metrics",
        "products",
        "recent_actions",
        "transaction_value",
        "retention_value",
        "economics",
        "process",
        "decisions",
        "exceptions",
        "customer_logic",
        "industry_rules",
        "risks",
        "example",
    }
    if not isinstance(dimensions, dict):
        errors.append("dimensions must be an object")
    else:
        missing_dimensions = sorted(required_dimensions - dimensions.keys())
        if missing_dimensions:
            warnings.append(f"missing dimensions: {', '.join(missing_dimensions)}")

    return errors, warnings


def main() -> int:
    args = parse_args()
    try:
        data = load_pack(args.pack)
    except ValueError as exc:
        print(f"ERROR {exc}")
        return 2

    errors, warnings = validate(data, args.mode)
    for warning in warnings:
        print(f"WARNING {warning}")
    for error in errors:
        print(f"ERROR {error}")

    if errors:
        print(f"FAIL {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASS 0 errors, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
