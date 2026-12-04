"""Command-line entrypoint for building-gen (`init-kit | verify | assemble | sheet | pack`)."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .assemble import load_and_assemble_kit
from .bake import bake_seed_to_bundles
from .gates import CANONICAL_TOPOLOGIES, VALID_PART_ROLES
from .pack import build_modular_store_pack
from .sheet import render_qa_sheets


def cmd_init_kit(args: argparse.Namespace) -> int:
    target = Path(args.dir)
    (target / "parts").mkdir(parents=True, exist_ok=True)
    (target / "assembled").mkdir(parents=True, exist_ok=True)
    kit_file = target / "kit.json"
    if not kit_file.exists():
        sample = {
            "kitId": f"{target.name}-bgen",
            "title": f"{target.name} Modular Building Kit",
            "model": "gemini-4-carbon (thought_level: medium)",
            "palette": args.palette,
            "partsDir": "parts",
            "assembledDir": "assembled",
            "parts": [],
            "compounds": [],
        }
        kit_file.write_text(json.dumps(sample, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[building-gen] initialized modular kit scaffold at {target} (kit.json + parts/ + assembled/)")
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    spec, part_images, compounds, errors, warnings = load_and_assemble_kit(
        args.kit,
        palette_override=args.palette,
        write_assembled=False,
    )
    for w in warnings:
        print(f"  [WARN] {w}")
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}", file=sys.stderr)
        print(
            f"[building-gen] FAIL: {len(errors)} gate violation(s) across {len(part_images)} parts / {len(compounds)} compounds",
            file=sys.stderr,
        )
        return 1
    tops = sorted({c.topology for c in compounds})
    print(
        f"[building-gen] PASS: {spec.get('kitId')} — {len(part_images)} modular parts, "
        f"{len(compounds)} L/XL compounds (topologies={tops}, pv=0, av=0, pb=0)"
    )
    return 0


def cmd_assemble(args: argparse.Namespace) -> int:
    spec, part_images, compounds, errors, _warnings = load_and_assemble_kit(
        args.kit,
        palette_override=args.palette,
        write_assembled=True,
    )
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}", file=sys.stderr)
        return 1
    asm_dir = Path(args.kit).resolve().parent / str(spec.get("assembledDir", "assembled"))
    for c in compounds:
        print(
            f"  [ASSEMBLED] {c.id:36s} {c.tier.upper():6s} {c.width:2d}x{c.height:<2d} "
            f"topology={c.topology:20s} open={c.open_cell_ratio*100:4.1f}% sha={c.pixel_sha256[:12]}"
        )
    print(f"[building-gen] wrote {len(compounds)} compound PNGs -> {asm_dir} (from {len(part_images)} shared parts)")
    return 0


def cmd_sheet(args: argparse.Namespace) -> int:
    spec, part_images, compounds, errors, _warnings = load_and_assemble_kit(
        args.kit,
        palette_override=args.palette,
        write_assembled=True,
    )
    if errors:
        for e in errors:
            print(f"  [FAIL] {e}", file=sys.stderr)
        return 1
    out_dir = Path(args.out) if args.out else (Path(args.kit).resolve().parent / "qa")
    p_png, c_png = render_qa_sheets(spec, part_images, compounds, out_dir)
    print(f"[building-gen] wrote QA sheets: {p_png}" + (f" & {c_png}" if c_png else ""))
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    out_dir = Path(args.out) if args.out else (Path(args.kit).resolve().parent / "dist-pack")
    stats = build_modular_store_pack(
        args.kit,
        out_dir,
        tiles_per_row=args.tiles_per_row,
        palette_override=args.palette,
        include_modular_parts=not args.compounds_only,
    )
    print(
        f"[building-gen] packed oprn-store-pack/1 -> {stats['outDir']} "
        f"(kits={stats['structureKits']}, raw_cells={stats['rawCells']} -> unique_tiles={stats['uniqueTiles']}, "
        f"saved {stats['dedupSavingsPct']}% tiles)"
    )
    return 0


def cmd_topologies(_args: argparse.Namespace) -> int:
    print("Canonical L/XL Construction Topologies:", ", ".join(sorted(CANONICAL_TOPOLOGIES)))
    print("Valid Modular Part Roles:", ", ".join(sorted(VALID_PART_ROLES)))
    return 0


def cmd_bake(args: argparse.Namespace) -> int:
    repo_root = Path(args.root).resolve()
    seed_path = Path(args.seed).resolve() if Path(args.seed).is_absolute() else (repo_root / args.seed).resolve()
    report = bake_seed_to_bundles(
        repo_root,
        seed_path,
        retire_legacy=not args.no_retire,
        waiver_id=args.waiver_id,
        only_tileset=args.tileset,
        write_waiver=args.write_waiver,
    )
    print(
        f"[building-gen] baked {report['bakedCompounds']} compounds ({report['bakedParts']} parts across {report['bakedKits']} kits; "
        f"validated {report['totalCompounds']} compounds across {report['totalKits']} seed kits) "
        f"& retired {report['totalRetiredLegacyBuildings']} legacy buildings (signboards={report['signboardsAdded']})"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="building-gen", description="Modular 3/4 Building & Compound Generator")
    sub = ap.add_subparsers(dest="verb", required=True)

    p_init = sub.add_parser("init-kit", help="Scaffold a new modular building kit directory")
    p_init.add_argument("dir")
    p_init.add_argument("--palette", default="palettes/fable-city.json")
    p_init.set_defaults(fn=cmd_init_kit)

    for verb_name, fn in (("verify", cmd_verify), ("assemble", cmd_assemble)):
        pv = sub.add_parser(verb_name)
        pv.add_argument("kit", help="Path to kit.json")
        pv.add_argument("--palette", default=None)
        pv.set_defaults(fn=fn)

    p_sh = sub.add_parser("sheet", help="Render parts + in-world compound QA sheets")
    p_sh.add_argument("kit", help="Path to kit.json")
    p_sh.add_argument("--out", default=None)
    p_sh.add_argument("--palette", default=None)
    p_sh.set_defaults(fn=cmd_sheet)

    p_pk = sub.add_parser("pack", help="Compile deduplicated oprn-store-pack/1 bundle")
    p_pk.add_argument("kit", help="Path to kit.json")
    p_pk.add_argument("--out", default=None)
    p_pk.add_argument("--palette", default=None)
    p_pk.add_argument("--tiles-per-row", type=int, default=16)
    p_pk.add_argument("--compounds-only", action="store_true")
    p_pk.set_defaults(fn=cmd_pack)

    p_top = sub.add_parser("topologies", help="List canonical L/XL topologies and part roles")
    p_top.set_defaults(fn=cmd_topologies)

    p_bk = sub.add_parser("bake", help="Bake all seed.json kits into Track 1 + Track 2 bundled tilesets & retire legacy buildings")
    p_bk.add_argument("--root", default=".")
    p_bk.add_argument("--seed", default="harness-data/building-gen/seed.json")
    p_bk.add_argument("--no-retire", action="store_true", help="Skip retiring unreferenced legacy buildings")
    p_bk.add_argument("--waiver-id", default="owner-building-gen-100-2026-12-02")
    p_bk.add_argument("--tileset", default=None, help="Optionally bake only one target tilesetId (e.g. beodeul_city)")
    p_bk.add_argument("--write-waiver", action="store_true", help="Write/update --waiver-id receipt from seed hashes")
    p_bk.set_defaults(fn=cmd_bake)
    return ap


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return int(args.fn(args))


if __name__ == "__main__":
    sys.exit(main())
