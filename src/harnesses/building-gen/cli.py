#!/usr/bin/env python3
"""building-gen unified CLI.

Canonical entrypoint:
  npm run harness -- building-gen <status|parts|combine|vqa|pack> [options]

Legacy compatibility alias (`building-kit`):
  npm run harness -- building-kit <palette|validate|list|draw|dry|gate|assemble|
                                   finish|review|sheet|pick|reject|objgate|village|
                                   projection|status> [options]
All legacy subcommands also work directly under `building-gen <legacy-verb>`.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
KIT_DIR = REPO / "src/harnesses/building-kit"
RUNS_DEFAULT = REPO / "qa-runs/harnesses/building-gen"

if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))

import combine  # noqa: E402
import harness as legacy_harness  # noqa: E402
import pack as pack_mod  # noqa: E402
import vqa as vqa_mod  # noqa: E402

LEGACY_PASSTHROUGH = {
    "palette",
    "validate",
    "list",
    "draw",
    "dry",
    "gate",
    "assemble",
    "finish",
    "review",
    "sheet",
    "pick",
    "reject",
    "objgate",
    "village",
    "projection",
}

PARTS_DELEGATED = {"palette", "validate", "draw", "dry", "gate", "projection"}
VQA_DELEGATED = {"review", "finish", "pick", "reject", "village", "objgate"}


def cmd_status(theme: str | None) -> int:
    entries = combine.list_parts_catalog(theme_filter=theme)
    by_theme = Counter(e["theme"] for e in entries)
    by_kind = Counter(e["kind"] for e in entries)
    pool = combine.generate_candidate_pool(theme_filter=theme, include_baseline=True, mode="mixed")
    curated = sum(1 for b in pool if b["source"] == "baseline-64")
    print("=== building-gen (legacy alias: building-kit) ===")
    print(f"Loaded architectural parts : {len(entries)}  (by kind: {dict(sorted(by_kind.items()))})")
    print(f"Biomes                     : {dict(sorted(by_theme.items()))}")
    print(f"Material kits / Archetypes : {len(combine.MATERIAL_KITS)} kits × {len(combine.ARCHETYPES)} archetypes")
    print(f"Blueprint capacity         : {curated} curated baseline + {len(pool) - curated} combinatorial = {len(pool)} total candidates")
    print("\n--- Legacy building-kit round/pick status ---")
    rc = 0
    for t in ([theme] if theme else list(combine.THEMES)):
        rc |= int(legacy_harness.cmd_status(t) or 0)
    return rc


def cmd_parts(rest: list[str]) -> int:
    if not rest or rest[0] in ("-h", "--help"):
        print("usage: building-gen parts <list|palette|validate|draw|dry|gate|projection> [args...]")
        return 0
    sub = rest[0]
    if sub == "list":
        ap = argparse.ArgumentParser(prog="building-gen parts list")
        ap.add_argument("--theme", choices=combine.THEMES)
        ap.add_argument("--kind", choices=("roof", "wall", "extra", "band", "base", "gable", "other"))
        ap.add_argument("--json", action="store_true")
        a = ap.parse_args(rest[1:])
        entries = combine.list_parts_catalog(theme_filter=a.theme, kind_filter=a.kind)
        if a.json:
            print(json.dumps(entries, ensure_ascii=False, indent=2))
            return 0
        for e in entries:
            print(
                f"  {e['theme']:16s} {e['kind']:6s} {e['id']:34s} "
                f"{e['widthPx']:3d}x{e['heightPx']:2d}px ({e['pieces']:2d} pcs)  {e['title']}"
            )
        print(f"\nTotal: {len(entries)} parts")
        return 0
    if sub in PARTS_DELEGATED:
        return int(legacy_harness.main([sub, *rest[1:]]) or 0)
    print(f"Unknown parts subcommand: {sub}. Expected: list, {', '.join(sorted(PARTS_DELEGATED))}", file=sys.stderr)
    return 2


def cmd_combine(rest: list[str]) -> int:
    if not rest or rest[0] in ("-h", "--help"):
        print("usage: building-gen combine <catalog|plan|build|verify> [args...]")
        return 0
    sub = rest[0]

    if sub == "catalog":
        ap = argparse.ArgumentParser(prog="building-gen combine catalog")
        ap.add_argument("--theme", choices=combine.THEMES)
        ap.add_argument("--group")
        ap.add_argument("--json", action="store_true")
        a = ap.parse_args(rest[1:])
        kits = [
            k for k in combine.MATERIAL_KITS
            if (not a.theme or k["theme"] == a.theme)
            and (not a.group or k["group"].upper() == a.group.upper())
        ]
        pool = combine.generate_candidate_pool(theme_filter=a.theme, group_filter=a.group, include_baseline=True)
        payload = {
            "kits": kits,
            "archetypes": combine.ARCHETYPES,
            "baselineCount": sum(1 for b in pool if b["source"] == "baseline-64"),
            "candidatePoolSize": len(pool),
        }
        if a.json:
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            return 0
        print(f"=== Material Kits ({len(kits)}) ===")
        for k in kits:
            print(f"  {k['id']:22s} [{k['group']:16s}] {k['theme']:16s}  {k['title']}")
        print(f"\n=== Archetypes ({len(combine.ARCHETYPES)}) ===")
        for ar in combine.ARCHETYPES:
            print(f"  {ar['id']:20s} masses={ar['masses']} cols={ar['cols_range']:5s}  {ar['title']} — {ar['summary']}")
        print(f"\nCandidate pool: {payload['candidatePoolSize']} ({payload['baselineCount']} baseline-64 + {payload['candidatePoolSize'] - payload['baselineCount']} combinatorial)")
        return 0

    if sub == "plan":
        ap = argparse.ArgumentParser(prog="building-gen combine plan")
        ap.add_argument("--count", type=int, default=240)
        ap.add_argument("--theme", choices=combine.THEMES)
        ap.add_argument("--group")
        ap.add_argument("--seed", type=int, default=42)
        ap.add_argument("--mode", choices=("mixed", "generated", "baseline"), default="mixed")
        ap.add_argument("--no-verify", action="store_true", help="Skip assemble.py structural check during planning")
        ap.add_argument("--out", default=str(RUNS_DEFAULT / "plan.json"))
        a = ap.parse_args(rest[1:])
        plan = combine.plan_blueprints(
            count=a.count,
            theme_filter=a.theme,
            group_filter=a.group,
            seed=a.seed,
            mode=a.mode,
            verify_structure=not a.no_verify,
        )
        out_path = Path(a.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(
            f"Planned {plan['planned']}/{plan['requested']} blueprints "
            f"(pool={plan['poolSize']}, skippedInvalid={plan['skippedInvalid']})"
        )
        print(f"  byTheme : {plan['byTheme']}")
        print(f"  byGroup : {plan['byGroup']}")
        print(f"  bySource: {plan['bySource']}")
        print(f"  wrote   : {out_path}")
        return 0 if plan["planned"] > 0 else 1

    if sub == "build":
        ap = argparse.ArgumentParser(prog="building-gen combine build")
        ap.add_argument("--blueprints", help="Path to plan.json generated by `combine plan`")
        ap.add_argument("--preset", choices=("64",), help="Build curated 64-building baseline preset")
        ap.add_argument("--plan", type=int, help="Plan and immediately build N blueprints")
        ap.add_argument("--ids", help="Comma-separated blueprint IDs to filter")
        ap.add_argument("--theme", choices=combine.THEMES)
        ap.add_argument("--group")
        ap.add_argument("--mode", choices=("mixed", "generated", "baseline"), default="mixed")
        ap.add_argument("--seed", type=int, default=42)
        ap.add_argument("--limit", type=int)
        ap.add_argument("--out", default=str(RUNS_DEFAULT / "build"))
        ap.add_argument("--no-backdrop", action="store_true")
        ap.add_argument("--no-sheet", action="store_true")
        a = ap.parse_args(rest[1:])

        if a.blueprints:
            data = json.loads(Path(a.blueprints).read_text(encoding="utf-8"))
            bps = data["blueprints"] if isinstance(data, dict) and "blueprints" in data else data
        elif a.plan:
            plan = combine.plan_blueprints(
                count=a.plan,
                theme_filter=a.theme,
                group_filter=a.group,
                seed=a.seed,
                mode=a.mode,
                verify_structure=True,
            )
            bps = plan["blueprints"]
        else:
            # Default or --preset 64
            bps = combine.generate_candidate_pool(
                theme_filter=a.theme,
                group_filter=a.group,
                include_baseline=True,
                mode="baseline",
            )

        if a.ids:
            want = {x.strip() for x in a.ids.split(",") if x.strip()}
            bps = [b for b in bps if b["id"] in want]
        if a.theme:
            bps = [b for b in bps if b["theme"] == a.theme]
        if a.group:
            bps = [b for b in bps if b["group"].upper() == a.group.upper()]
        if a.limit is not None:
            bps = bps[: max(1, a.limit)]

        if not bps:
            print("No blueprints matched build filters.", file=sys.stderr)
            return 1

        summary = combine.build_blueprints(
            bps,
            Path(a.out),
            write_backdrop=not a.no_backdrop,
            write_sheets=not a.no_sheet,
        )
        return 0 if (summary["failTotal"] == 0 and summary["pxBadTotal"] == 0 and summary["passed"] == summary["total"]) else 1

    if sub == "verify":
        ap = argparse.ArgumentParser(prog="building-gen combine verify")
        ap.add_argument("dir", help="Build directory containing report.json and *_1x.png")
        ap.add_argument("--json", action="store_true")
        a = ap.parse_args(rest[1:])
        res = combine.verify_build_dir(Path(a.dir))
        if a.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Verify {res['buildDir']}: {res['verified']}/{res['total']} PASS (failed={res['failed']})")
            for err in res["errors"][:10]:
                print(f"  FAIL {err}")
        return 0 if res["ok"] else 1

    print(f"Unknown combine subcommand: {sub}. Expected: catalog, plan, build, verify", file=sys.stderr)
    return 2


def cmd_vqa(rest: list[str]) -> int:
    if not rest or rest[0] in ("-h", "--help"):
        print("usage: building-gen vqa <sheet|review|finish|pick|reject|village|objgate> [args...]")
        return 0
    sub = rest[0]
    if sub == "sheet":
        # If first positional arg is an existing build directory, render combine VQA HTML sheet;
        # otherwise fall back to legacy building-kit `sheet <theme> <round>`.
        if len(rest) >= 2 and Path(rest[1]).is_dir() and (Path(rest[1]) / "report.json").exists():
            ap = argparse.ArgumentParser(prog="building-gen vqa sheet")
            ap.add_argument("dir")
            ap.add_argument("--out")
            ap.add_argument("--max-cards", type=int, default=240)
            a = ap.parse_args(rest[1:])
            out_path = vqa_mod.render_vqa_html(a.dir, a.out, max_cards=a.max_cards)
            print(f"Wrote VQA HTML sheet: {out_path}")
            return 0
        return int(legacy_harness.main(["sheet", *rest[1:]]) or 0)
    if sub in VQA_DELEGATED:
        return int(legacy_harness.main([sub, *rest[1:]]) or 0)
    print(f"Unknown vqa subcommand: {sub}. Expected: sheet, {', '.join(sorted(VQA_DELEGATED))}", file=sys.stderr)
    return 2


def cmd_pack(rest: list[str]) -> int:
    ap = argparse.ArgumentParser(prog="building-gen pack")
    ap.add_argument("dir", help="Verified build directory containing report.json and *_1x.png")
    ap.add_argument("--out", required=True, help="Output oprn-store-pack/1 folder")
    ap.add_argument("--id", dest="pack_id", help="Pack ID (default: output folder name)")
    ap.add_argument("--title", help="Pack display title")
    ap.add_argument("--theme", choices=combine.THEMES)
    ap.add_argument("--group")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--tiles-per-row", type=int, default=16)
    a = ap.parse_args(rest)
    res = pack_mod.compile_store_pack(
        a.dir,
        a.out,
        pack_id=a.pack_id,
        title=a.title,
        theme_filter=a.theme,
        group_filter=a.group,
        limit=a.limit,
        tiles_per_row=a.tiles_per_row,
    )
    print(
        f"Packed {res['buildings']} buildings ({res['tiles']} tiles, sheet {res['sheetSize'][0]}x{res['sheetSize'][1]}) "
        f"-> {res['manifestPath']}"
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if not args or args[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0
    verb, rest = args[0], args[1:]
    if verb == "status":
        ap = argparse.ArgumentParser(prog="building-gen status")
        ap.add_argument("theme", nargs="?")
        a = ap.parse_args(rest)
        return cmd_status(a.theme)
    if verb == "parts":
        return cmd_parts(rest)
    if verb == "combine":
        return cmd_combine(rest)
    if verb == "vqa":
        return cmd_vqa(rest)
    if verb == "pack":
        return cmd_pack(rest)
    if verb in LEGACY_PASSTHROUGH:
        return int(legacy_harness.main([verb, *rest]) or 0)
    print(
        f"Unknown building-gen verb: {verb}. "
        f"Expected: status, parts, combine, vqa, pack (or legacy building-kit stages).",
        file=sys.stderr,
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
