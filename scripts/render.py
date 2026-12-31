#!/usr/bin/env python3
"""Render or verify spark-recipes README.md from catalog.json."""

from __future__ import annotations

import argparse
import html
import struct
import xml.etree.ElementTree as ET
import json
import re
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


PENDING_DECODE_VALUES = {
    "Pending (T=0.7-1.0, Thinking On)",
    "N/A",
}

DECODE_CLAIM_KEYWORD_RE = re.compile(
    r"\b(?:greedy|decode|prose(?:_long)?|code|struct\w*|c1|c4)\b",
    re.IGNORECASE,
)
TOK_S_RE = re.compile(r"tok/s", re.IGNORECASE)
PREFILL_RE = re.compile(r"\bprefill\b", re.IGNORECASE)


def _validate_protocol_object(proto: object, label: str) -> list[str]:
    """Verify positive Non-Greedy Prose (0.7 <= T <= 1.0, thinking=true, domain='prose') metadata."""
    if proto is None:
        return [
            f"{label} contains a decode speed claim without required decode_protocol "
            "(require 0.7 <= temperature <= 1.0, thinking=true, domain='prose')"
        ]
    if not isinstance(proto, dict):
        return [f"{label}.decode_protocol must be an object"]
    errs: list[str] = []
    temp = proto.get("temperature")
    if isinstance(temp, bool) or not isinstance(temp, (int, float)) or not (0.7 <= float(temp) <= 1.0):
        errs.append(
            f"{label}.decode_protocol.temperature={temp!r} violates public decode rule (require 0.7 <= T <= 1.0)"
        )
    if proto.get("thinking") is not True:
        errs.append(
            f"{label}.decode_protocol.thinking={proto.get('thinking')!r} violates public decode rule (require true)"
        )
    if proto.get("domain") != "prose":
        errs.append(
            f"{label}.decode_protocol.domain={proto.get('domain')!r} violates public decode rule (require 'prose')"
        )
    return errs


def _has_numeric_c1_decode_claim(value: object) -> bool:
    if not isinstance(value, str):
        return True
    stripped = value.strip()
    if stripped in PENDING_DECODE_VALUES:
        return False
    if stripped.startswith("N/A") and not TOK_S_RE.search(stripped) and not re.search(r"\d", stripped):
        return False
    return bool(re.search(r"\d", stripped) or TOK_S_RE.search(stripped))


def _has_decode_speed_claim(text: object) -> bool:
    """Return True if text contains a decode tok/s claim (or any non-prefill tok/s claim)."""
    if not isinstance(text, str) or not TOK_S_RE.search(text):
        return False
    if DECODE_CLAIM_KEYWORD_RE.search(text):
        return True
    for match in TOK_S_RE.finditer(text):
        window_start = max(0, match.start() - 48)
        window_end = min(len(text), match.end() + 48)
        if not PREFILL_RE.search(text[window_start:window_end]):
            return True
    return False


def validate_decode_protocol(entry: dict, idx: int) -> list[str]:
    """Fail-closed enforcement of Non-Greedy Prose (T=0.7-1.0, thinking=true, domain=prose) metadata."""
    label = f"all_recipes[{idx}]"
    proto = entry.get("decode_protocol")
    has_claim = _has_numeric_c1_decode_claim(entry.get("c1_decode"))
    if has_claim:
        return _validate_protocol_object(proto, label)
    if proto is not None:
        return _validate_protocol_object(proto, label)
    return []


def validate_catalog(data: dict) -> list[str]:
    errors: list[str] = []
    for key in ("hero", "tagline", "summary", "quick_start", "recommended", "latest_breakthrough", "all_recipes"):
        if key not in data:
            errors.append(f"catalog.json missing required top-level key: {key}")

    hero = data.get("hero")
    if isinstance(hero, dict) and _has_decode_speed_claim(hero.get("alt")):
        errors.extend(_validate_protocol_object(hero.get("decode_protocol"), "hero.alt"))

    recommended = data.get("recommended", [])
    if isinstance(recommended, list):
        for idx, item in enumerate(recommended):
            if isinstance(item, dict) and _has_decode_speed_claim(item.get("highlights")):
                errors.extend(
                    _validate_protocol_object(item.get("decode_protocol"), f"recommended[{idx}].highlights")
                )

    lb = data.get("latest_breakthrough")
    if isinstance(lb, dict):
        if _has_decode_speed_claim(lb.get("intro")):
            errors.extend(_validate_protocol_object(lb.get("decode_protocol"), "latest_breakthrough.intro"))
        if _has_decode_speed_claim(lb.get("summary")):
            errors.extend(_validate_protocol_object(lb.get("decode_protocol"), "latest_breakthrough.summary"))
        rows = lb.get("rows", [])
        if isinstance(rows, list):
            for idx, row in enumerate(rows):
                if not isinstance(row, dict):
                    continue
                metric = str(row.get("metric", ""))
                current = str(row.get("current", ""))
                baseline = str(row.get("baseline", ""))
                has_tok_s = bool(TOK_S_RE.search(current) or TOK_S_RE.search(baseline))
                if has_tok_s and DECODE_CLAIM_KEYWORD_RE.search(metric):
                    errors.extend(
                        _validate_protocol_object(
                            row.get("decode_protocol"), f"latest_breakthrough.rows[{idx}] ({metric})"
                        )
                    )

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
        f'<img src="{hero["image"]}" alt="{html.escape(hero["alt"], quote=True)}" width="100%">',
        "",
        f'**{data["tagline"]}**',
        "",
        data["summary"],
        "",
        f'**[Check memory fit](https://huggingface.co/spaces/sfxnz/dgx-spark-fit-explorer)** · '
        f'[{total_count} recipes](#recipe-catalog) · '
        '[Weights](https://huggingface.co/sfxnz) · [Sparkline](https://github.com/sfxnz/sparkline)',
        "",
        "## Pick your stack",
        "",
        "| Stack | Recipe | Engine & Quant | Verified Numbers | Weights |",
        "|---|---|---|---|---|",
    ]

    for item in recommended:
        weights = format_weights("Weights", item["weights_url"])
        lines.append(
            f'| **{item["stack"]}** | [{item["model"]}]({item["repo"]}) | {item["engine_quant"]} | {item["highlights"]} | {weights} |'
        )

    lines.extend(
        [
            "",
            "## Quick start",
            "",
            *([qs["setup_note"], ""] if qs.get("setup_note") else []),
            "```bash",
            f'git clone {qs["repo_url"]}',
            f'cd {qs["repo_dir"]}',
            *([f'export WORKER_HOST="{qs["worker_host"]}"'] if qs.get("worker_host") else []),
            f'./run.sh   # {qs["run_comment"]}',
            "```",
            "",
            f'## {lb["title"]}',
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
            "<details>",
            "<summary>Kernel changes and quality checks</summary>",
            "",
            lb["summary"],
            "",
            lb["quality_gates"],
            "",
            "</details>",
            "",
            "## Recipe catalog",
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
            "C1 decode requires verified non-greedy prose (T=0.7-1.0, thinking on). Pending entries need a matching measurement.",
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
            "## How we measure performance",
            "",
            "- Primary benchmarking and cluster verification use [Sparkline](https://github.com/sfxnz/sparkline) (decode concurrency sweeps, salted cold prefill context ladders, TTFT, unified memory headroom, and GPU clock/swap telemetry).",
            "- Every recipe pins its container image digest and weight revision. Raw receipts live in each repo's `evidence/` or `results/` folder.",
            "- Knobs change one at a time against a frozen baseline and revert when they do not clear noise.",
            "- `run.sh` rejects settings measured to fail on GB10 unified memory instead of burying warnings in footnotes.",
            "- Read unified memory headroom with `free -h`, not `nvidia-smi`.",
            "",
            "## Hardware",
            "",
            "Two-node recipes use NVIDIA DGX Spark (GB10) over a direct QSFP RoCE link. Set `NCCL_IB_HCA` to the active interfaces on your pair.",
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


# Palette for the Local AI identity. Intermediate values mix the two inks.
PALETTE = ('#14100d', '#1f1a16', '#2e2822', '#484037', '#837766', '#b0a18b', '#cfbda4', '#edd9bc')


def check_artwork(data: dict) -> list[str]:
    errors = []
    folder = ROOT / "assets"
    if data["hero"]["image"] != "assets/hero.svg":
        errors.append("Point the catalog at assets/hero.svg")
    for name in ("hero.svg", "social-preview.svg", "social-preview.png"):
        if not (folder / name).is_file():
            errors.append(f"Missing assets/{name}")
    for path in folder.glob("*.svg"):
        src = path.read_text(encoding="utf-8")
        try:
            svg = ET.fromstring(src)
        except ET.ParseError as exc:
            errors.append(f"{path.name} is not valid SVG ({exc})")
            continue
        if not svg.get("viewBox") or not svg.get("aria-label"):
            errors.append(f"{path.name} needs a viewBox and accessible name")
        if not svg.findall(".//{*}path") or not svg.findall(".//{*}g[@aria-label]"):
            errors.append(f"Missing pixel lettering in {path.name}")
        for el in svg.iter():
            if el.tag.split("}")[-1] in {"script", "style", "image", "linearGradient", "radialGradient"}:
                errors.append(f"Use only flat, self-contained art in {path.name}")
            for key, value in el.items():
                if key in ("fill", "stroke") and value.lower() not in (*PALETTE, "none"):
                    errors.append(f"Unexpected {key} in {path.name}")
                if key == "style" or key.endswith("href"):
                    errors.append(f"Use inline presentation attributes in {path.name}")
    preview = folder / "social-preview.png"
    if preview.exists():
        png = preview.read_bytes()
        if (not png.startswith(b"\x89PNG\r\n\x1a\n") or len(png) >= 1_000_000
                or png[16:24] != struct.pack(">II", 1280, 640)):
            errors.append("Social preview must be a 1280 x 640 PNG under 1 MB")
    if "shields.io/" in render_readme(data):
        errors.append("Use text links in place of coloured badges")
    return errors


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
    if not errors:
        errors.extend(check_artwork(data))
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
        *sorted((ROOT / "assets").glob("*.svg")),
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

    print(f"OK: catalog.json valid ({len(data['all_recipes'])} recipes), README.md in sync, artwork checked, 0 em dashes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
