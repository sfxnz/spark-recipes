#!/usr/bin/env python3
"""Render or verify spark-recipes README.md from catalog.json."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_PATH = ROOT / "catalog.json"
README_PATH = ROOT / "README.md"
EM_DASH = "\u2014"

REQUIRED_RECIPE_FIELDS = (
    "tier",
    "model",
    "repo",
    "hardware",
    "engine",
    "quant",
    "c1_decode",
    "prefill",
    "startup",
    "weights_url",
    "weights_label",
    "license_summary",
    "protocol_note",
)
VALID_TIERS = {"recommended", "active", "archive"}


def format_weights(label: str, url: str) -> str:
    if url:
        return f"[{label}]({url})"
    return label


def validate_decode_protocol(entry: dict, idx: int) -> list[str]:
    """Enforce positive Non-Greedy Prose (T=0.7-1.0, thinking=true, domain=prose) metadata when present."""
    errs: list[str] = []
    proto = entry.get("decode_protocol")
    if proto is None:
        return errs
    if not isinstance(proto, dict):
        return [f"all_recipes[{idx}].decode_protocol must be an object"]
    temp = proto.get("temperature")
    if isinstance(temp, bool) or not isinstance(temp, (int, float)) or not (0.7 <= float(temp) <= 1.0):
        errs.append(
            f"all_recipes[{idx}].decode_protocol.temperature={temp!r} violates public decode rule (require 0.7 <= T <= 1.0)"
        )
    if proto.get("thinking") is not True:
        errs.append(
            f"all_recipes[{idx}].decode_protocol.thinking={proto.get('thinking')!r} violates public decode rule (require true)"
        )
    if proto.get("domain") != "prose":
        errs.append(
            f"all_recipes[{idx}].decode_protocol.domain={proto.get('domain')!r} violates public decode rule (require 'prose')"
        )
    return errs


def validate_catalog(data: dict) -> list[str]:
    errors: list[str] = []
    for key in ("hero", "tagline", "summary", "quick_start", "recommended", "latest_breakthrough", "all_recipes"):
        if key not in data:
            errors.append(f"catalog.json missing required top-level key: {key}")

    recipes = data.get("all_recipes", [])
    if not isinstance(recipes, list) or not recipes:
        errors.append("catalog.json all_recipes must be a non-empty list")
        return errors

    for idx, entry in enumerate(recipes):
        for field in REQUIRED_RECIPE_FIELDS:
            if field not in entry:
                errors.append(f"all_recipes[{idx}] missing field: {field}")
        tier = entry.get("tier")
        if tier not in VALID_TIERS:
            errors.append(f"all_recipes[{idx}] invalid tier {tier!r}; expected one of {sorted(VALID_TIERS)}")
        errors.extend(validate_decode_protocol(entry, idx))

    return errors


def render_readme(data: dict) -> str:
    hero = data["hero"]
    qs = data["quick_start"]
    lb = data["latest_breakthrough"]
    recommended = data["recommended"]
    all_recipes = data["all_recipes"]

    active_recipes = [r for r in all_recipes if r["tier"] in ("recommended", "active")]
    archive_recipes = [r for r in all_recipes if r["tier"] == "archive"]
    total_count = len(all_recipes)

    lines: list[str] = [
        '<p align="center">',
        f'  <img src="{hero["image"]}" alt="{hero["alt"]}" width="100%">',
        "</p>",
        "",
        '<p align="center">',
        '  <img src="https://img.shields.io/badge/Hardware-1x_%26_2x_DGX_Spark_GB10-1C1917?style=flat-square" alt="Hardware: 1x and 2x DGX Spark GB10">',
        '  <a href="https://github.com/sfxnz/sparkline"><img src="https://img.shields.io/badge/Benchmarks-Sparkline-EA580C?style=flat-square" alt="Benchmarks: Sparkline"></a>',
        '  <img src="https://img.shields.io/badge/License-Pinned_%26_Audited-57534E?style=flat-square" alt="License: Pinned and Audited">',
        f'  <img src="https://img.shields.io/badge/Catalog-{total_count}_Verified_Recipes-1C1917?style=flat-square" alt="Catalog: {total_count} Verified Recipes">',
        "</p>",
        "",
        f'# {data["title"]}',
        "",
        f'**{data["tagline"]}**',
        "",
        data["summary"],
        "",
        "## Pick Your Stack",
        "",
        "| Stack | Recipe | Engine & Quant | Verified Numbers | Weights |",
        "|---|---|---|---|---|",
    ]

    for item in recommended:
        weights = format_weights(item["weights_label"], item["weights_url"])
        lines.append(
            f'| **{item["stack"]}** | [{item["model"]}]({item["repo"]}) | {item["engine_quant"]} | {item["highlights"]} | {weights} |'
        )

    lines.extend(
        [
            "",
            "## Quick Start",
            "",
            "```bash",
            f'git clone {qs["repo_url"]}',
            f'cd {qs["repo_dir"]}',
            f'./run.sh   # {qs["run_comment"]}',
            "```",
            "",
            "Stop and drain cleanly with `./stop.sh`.",
            "",
            f'## Latest Breakthrough: {lb["title"]}',
            "",
            lb["intro"],
            "",
            f'| Metric | {lb["baseline_col"]} | {lb["current_col"]} | Delta |',
            "|---|---:|---:|---:|",
        ]
    )

    for row in lb["rows"]:
        lines.append(f'| {row["metric"]} | {row["baseline"]} | {row["current"]} | {row["delta"]} |')

    lines.extend(
        [
            "",
            lb["summary"],
            "",
            lb["quality_gates"],
            "",
            "## All Active Recipes",
            "",
            "| Model | Hardware | Engine | Quant | C1 Decode | Prefill | Weights |",
            "|---|---|---|---|---:|---:|---|",
        ]
    )

    for r in active_recipes:
        weights = format_weights(r["weights_label"], r["weights_url"])
        lines.append(
            f'| [{r["model"]}]({r["repo"]}) | {r["hardware"]} | {r["engine"]} | {r["quant"]} | {r["c1_decode"]} | {r["prefill"]} | {weights} |'
        )

    lines.extend(
        [
            "",
            "C1 decode is the single-stream prose figure published in each recipe README. Harnesses differ across older drops; check each repo before comparing rows directly.",
            "",
            "<details>",
            f"<summary>Older checkpoints and archived drops ({len(archive_recipes)} recipes)</summary>",
            "",
            "| Model | Hardware | Engine | Quant | C1 Decode | Notes | Weights |",
            "|---|---|---|---|---:|---|---|",
        ]
    )

    for r in archive_recipes:
        weights = format_weights(r["weights_label"], r["weights_url"])
        lines.append(
            f'| [{r["model"]}]({r["repo"]}) | {r["hardware"]} | {r["engine"]} | {r["quant"]} | {r["c1_decode"]} | {r["protocol_note"]} | {weights} |'
        )

    lines.extend(
        [
            "",
            "</details>",
            "",
            "## How Numbers Are Measured",
            "",
            "- Primary benchmarking and cluster verification use [Sparkline](https://github.com/sfxnz/sparkline) (decode concurrency sweeps, salted cold prefill context ladders, TTFT, unified memory headroom, and GPU clock/swap telemetry).",
            "- Every recipe pins its container image digest and weight revision; raw receipts live in each repo's `evidence/` or `results/` folder.",
            "- Knobs change one at a time against a frozen baseline and revert when they do not clear noise.",
            "- `run.sh` rejects settings measured to fail on GB10 unified memory instead of burying warnings in footnotes.",
            "- Read unified memory headroom with `free -h`, not `nvidia-smi`.",
            "",
            "## Hardware",
            "",
            "Two NVIDIA DGX Spark (GB10) nodes over the QSFP RoCE link (`10.100.8.1` / `10.100.8.2`), tensor-parallel 2, head `spark1`, worker `spark2`. Pin `NCCL_IB_HCA` because GB10 exposes four HCAs and two are DOWN.",
            "",
            "## Related",
            "",
            "- [Sparkline](https://github.com/sfxnz/sparkline): primary benchmark suite, capacity planner, and self-hosted telemetry console for DGX Spark clusters.",
            "- [spark-recipe-template](https://github.com/sfxnz/spark-recipe-template): starter skeleton for new DGX Spark recipes.",
            "- [X @sfxnz](https://x.com/sfxnz) | [Hugging Face](https://huggingface.co/sfxnz)",
            "",
        ]
    )

    return "\n".join(lines)


def check_no_em_dash(paths: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in paths:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        if EM_DASH in text:
            errors.append(f"Em dash (U+2014) found in {path.relative_to(ROOT)}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Render or verify spark-recipes README.md from catalog.json.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--write", action="store_true", help="Render catalog.json into README.md")
    group.add_argument("--check", action="store_true", help="Verify catalog.json, README.md sync, and hygiene")
    args = parser.parse_args()

    try:
        raw_catalog = CATALOG_PATH.read_text(encoding="utf-8")
        data = json.loads(raw_catalog)
    except Exception as exc:
        print(f"ERROR: failed to parse {CATALOG_PATH.name}: {exc}", file=sys.stderr)
        return 1

    errors = validate_catalog(data)
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    rendered = render_readme(data)

    if args.write:
        if EM_DASH in rendered or EM_DASH in raw_catalog:
            print("ERROR: em dash (U+2014) detected in catalog.json or rendered output", file=sys.stderr)
            return 1
        README_PATH.write_text(rendered, encoding="utf-8")
        print(f"Wrote {README_PATH.relative_to(ROOT)} from {CATALOG_PATH.relative_to(ROOT)}")
        return 0

    check_files = [
        CATALOG_PATH,
        README_PATH,
        ROOT / "scripts" / "render.py",
        ROOT / "assets" / "social-preview.svg",
        ROOT / ".github" / "workflows" / "check.yml",
    ]
    hygiene_errors = check_no_em_dash(check_files)
    if hygiene_errors:
        for err in hygiene_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    if not README_PATH.exists():
        print("ERROR: README.md is missing; run `python3 scripts/render.py --write`", file=sys.stderr)
        return 1

    actual = README_PATH.read_text(encoding="utf-8")
    if actual != rendered:
        print("ERROR: README.md is out of sync with catalog.json; run `python3 scripts/render.py --write`", file=sys.stderr)
        return 1

    print(f"OK: catalog.json valid ({len(data['all_recipes'])} recipes), README.md in sync, 0 em dashes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
