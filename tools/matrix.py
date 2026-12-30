"""Load, validate and render Forest's cause and effect matrix.

Usage:
    python tools/matrix.py validate [path]
    python tools/matrix.py render [path]     # markdown C&E table on stdout
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

DEFAULT_PATH = Path(__file__).resolve().parent.parent / "matrix" / "cause-and-effect.yaml"
VOTING = re.compile(r"^(\d+)oo(\d+)$")


def load(path: Path = DEFAULT_PATH) -> dict:
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def validate(m: dict) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Errors fail the build; warnings need a justification."""
    errors: list[str] = []
    warnings: list[str] = []
    causes, effects, levels = m["causes"], m["final_elements"], m["integrity_levels"]
    used_causes: set[str] = set()

    for fid, f in m["functions"].items():
        where = f"{fid} ({f['name']})"

        for c in f["causes"]:
            if c not in causes:
                errors.append(f"{where}: unknown cause {c}")
        for e in f["effects"]:
            if e not in effects:
                errors.append(f"{where}: unknown final element {e}")
        used_causes.update(f["causes"])

        if f["integrity_level"] not in levels:
            errors.append(f"{where}: unknown integrity level {f['integrity_level']}")

        vote = VOTING.match(f["voting"])
        if not vote:
            errors.append(f"{where}: voting '{f['voting']}' is not MooN")
        else:
            k, n = int(vote[1]), int(vote[2])
            if n != len(f["causes"]):
                errors.append(f"{where}: voting {f['voting']} but {len(f['causes'])} causes")
            if not 1 <= k <= n:
                errors.append(f"{where}: voting {f['voting']} is not achievable")
            if n > 1:
                sources = [causes[c]["source"] for c in f["causes"] if c in causes]
                if len(set(sources)) < len(sources) and not f.get("common_source_accepted"):
                    warnings.append(
                        f"{where}: {f['voting']} vote shares a telemetry source "
                        f"({', '.join(sorted(sources))}); the channels are not independent"
                    )

        ast, rt = f["attack_safety_time_s"], f["required_response_s"]
        if rt > ast / 2:
            errors.append(f"{where}: response {rt}s exceeds half the attack safety time ({ast}s)")

        if not any(effects[e].get("safety_related", True) for e in f["effects"] if e in effects):
            errors.append(f"{where}: no safety-related final element")

        if f["bypass_permitted"] and not f.get("bypass_conditions"):
            errors.append(f"{where}: bypass permitted without conditions")

    for c in causes:
        if c not in used_causes:
            warnings.append(f"{c}: cause is not used by any function")

    return errors, warnings


def render(m: dict) -> str:
    """Render the C&E matrix as a markdown table: causes down, final elements across."""
    fe_ids = list(m["final_elements"])
    head = "| Function | Cause | Vote | " + " | ".join(fe_ids) + " |"
    rule = "| --- | --- | --- | " + " | ".join(":-:" for _ in fe_ids) + " |"
    rows = [head, rule]
    for fid, f in m["functions"].items():
        for i, c in enumerate(f["causes"]):
            cells = ["X" if e in f["effects"] else "" for e in fe_ids]
            fn = fid if i == 0 else ""
            vote = f["voting"] if i == 0 else ""
            rows.append(f"| {fn} | {c} | {vote} | " + " | ".join(cells) + " |")
    return "\n".join(rows)


def main(argv: list[str]) -> int:
    cmd = argv[1] if len(argv) > 1 else "validate"
    path = Path(argv[2]) if len(argv) > 2 else DEFAULT_PATH
    m = load(path)
    if cmd == "render":
        print(render(m))
        return 0
    errors, warnings = validate(m)
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"{len(m['functions'])} functions, {len(m['causes'])} causes, "
          f"{len(m['final_elements'])} final elements: "
          f"{len(errors)} errors, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
