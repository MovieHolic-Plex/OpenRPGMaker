"""Command-line entry point for object-gen-v2."""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from pathlib import Path

from .craft_sheet import build_house_craft_sheet, build_pokemon_craft_sheet
from .pack import build_store_pack
from .palette import CRAFT_SPINES, URBAN_SCALE_CLASSES, load_palette, verify_sprite
from .sheet import build_contact_sheets, build_gallery_html
from .style_sheet import build_chipset_style_sheet
from .terrain import (
    collect_liquid_sequence_inputs,
    manifest_liquid_map,
    verify_liquid_sequence_64,
    verify_shared_seam_64,
    verify_vqa_receipts,
)
from .terrain_packs import (
    TERRAIN_KIND_BUDGETS,
    TERRAIN_PACK_REGISTRY,
    build_terrain_pack,
    list_terrain_packs,
    render_terrain_qa_sheet,
    verify_terrain_pack_dir,
)


def _pkg_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _resolve_chipset_palette(chipset_id: str) -> Path | None:
    root = _pkg_root()
    repo_root = root.parent.parent
    chipset_dir = root / "chipsets" / chipset_id
    meta_path = chipset_dir / "chipset.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            meta = {}
        declared = meta.get("palette") if isinstance(meta, dict) else None
        if isinstance(declared, str) and declared.strip():
            dp = Path(declared.strip())
            bases = (chipset_dir, root, repo_root, Path.cwd())
            if dp.is_absolute():
                if dp.is_file():
                    return dp
            else:
                for base in bases:
                    cand = (base / dp).resolve()
                    if cand.is_file():
                        return cand
    candidates = (
        chipset_dir / "palette.json",
        root / "palettes" / f"{chipset_id}.json",
        root / "palettes" / f"{chipset_id.replace('_', '-')}.json",
    )
    for c in candidates:
        if c.is_file():
            return c
    return None


def _collect_1x_pngs(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.glob("*.png") if not p.stem.endswith("-x4"))


def cmd_verify(args: argparse.Namespace) -> int:
    if args.free_palette:
        allowed = None
    elif args.palette:
        allowed = load_palette(args.palette)
    elif args.chipset:
        pal_p = _resolve_chipset_palette(args.chipset)
        if pal_p is None:
            print(
                f"Cannot resolve locked palette for chipset {args.chipset!r} "
                "(pass --palette <json> or --free-palette for Phase 0 seeds)",
                file=sys.stderr,
            )
            return 1
        allowed = load_palette(pal_p)
    else:
        allowed = None

    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1

    failed = 0
    rows = []
    max_dl = args.max_oklab_dl if args.max_oklab_dl is not None else (20.0 if args.terrain else None)
    max_adj = args.max_adj_dl if args.max_adj_dl is not None else (3.2 if args.terrain else None)
    forbid_bldg = bool(args.forbid_building_footprint and not args.allow_large_prop and args.craft_spine != "gba-pokemon")
    for p in pngs:
        rep = verify_sprite(
            p,
            allowed,
            forbid_pure_black=args.no_pure_black or args.terrain or args.free_palette or args.check_craft,
            max_oklab_dl=max_dl,
            max_adj_dl=max_adj,
            urban_class=args.urban_class,
            check_craft=args.check_craft,
            forbid_building_footprint=forbid_bldg,
            craft_spine=args.craft_spine,
        )
        rows.append(rep)
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        if args.check_craft and args.craft_spine == "gba-pokemon":
            craft_s = f" dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f} hk={rep.high_key_ratio:.2f} dc={rep.dark_crevice_ratio:.2f}"
        elif args.check_craft:
            craft_s = f" dk={rep.dark_outline_ratio:.2f} fl={rep.flat_rect_ratio:.2f}"
        else:
            craft_s = ""
        print(
            f"[{status}] {p.name:36s} {rep.width:3d}x{rep.height:<3d} "
            f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"pv={rep.palette_violations} av={rep.alpha_violations}{craft_s} "
            f"sha={rep.pixel_sha256[:12]}{err_s}"
        )
    print(f"Summary: {len(rows) - failed}/{len(rows)} PASS")
    return 1 if failed else 0


def cmd_sheet(args: argparse.Namespace) -> int:
    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1
    out = Path(args.out)
    sheets = build_contact_sheets(pngs, out, per_sheet=args.per_sheet, cols=args.cols)
    for s in sheets:
        print(f"Wrote QA sheet: {s}")
    if args.html:
        before_map: dict[str, Path] = {}
        if args.before_dir:
            bdir = Path(args.before_dir)
            for p in pngs:
                cand = bdir / p.name
                if cand.exists():
                    before_map[p.stem] = cand
        html_path = build_gallery_html(pngs, out / "gallery.html", title=args.title, before_map=before_map)
        print(f"Wrote HTML gallery: {html_path}")
    return 0


def cmd_pack(args: argparse.Namespace) -> int:
    out = build_store_pack(
        args.spec,
        args.out,
        tiles_per_row=args.tiles_per_row,
        palette_override=args.palette,
    )
    print(f"Packed oprn-store-pack/1 -> {out}")
    return 0


def cmd_init_batch(args: argparse.Namespace) -> int:
    root = Path(args.dir)
    (root / "pieces").mkdir(parents=True, exist_ok=True)
    spec_path = root / "spec.json"
    if spec_path.exists() and not args.force:
        print(f"Refusing to overwrite existing {spec_path} (pass --force)", file=sys.stderr)
        return 1
    raw_pal = Path(args.palette)
    if raw_pal.is_absolute():
        stored_palette = str(raw_pal)
    else:
        cwd_cand = Path.cwd() / raw_pal
        pkg_cand = Path(__file__).resolve().parents[1] / raw_pal
        pal_abs = cwd_cand.resolve() if cwd_cand.exists() or not pkg_cand.exists() else pkg_cand.resolve()
        stored_palette = os.path.relpath(pal_abs, root.resolve()).replace("\\", "/")
    spec = {
        "packId": root.name,
        "title": args.title or root.name,
        "summary": f"Carbon Medium 1-pass 3/4 objects ({root.name})",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": stored_palette,
        "piecesDir": "pieces",
        "items": [],
    }
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Initialized batch -> {root}")
    return 0


def cmd_verify_terrain(args: argparse.Namespace) -> int:
    for opt_name, opt_val in (
        ("--max-oklab-dl", args.max_oklab_dl),
        ("--max-adj-dl", args.max_adj_dl),
        ("--max-seam-ratio", args.max_seam_ratio),
        ("--min-vqa-score", args.min_vqa_score),
    ):
        if opt_val is not None and not math.isfinite(float(opt_val)):
            print(f"{opt_name} must be finite, got {opt_val!r}", file=sys.stderr)
            return 1

    allowed = load_palette(args.palette) if args.palette else None
    pngs = _collect_1x_pngs(Path(args.path))
    if not pngs:
        print(f"No 1x PNGs found under {args.path}", file=sys.stderr)
        return 1

    liquid_by_master = manifest_liquid_map(args.manifest) if args.manifest else {}

    failed = 0
    for p in pngs:
        is_liq = bool(args.liquid) or liquid_by_master.get(p.resolve(), False)
        rep = verify_shared_seam_64(
            p,
            allowed,
            is_liquid=is_liq,
            max_oklab_dl=args.max_oklab_dl,
            max_adj_dl=args.max_adj_dl,
            max_seam_ratio=args.max_seam_ratio,
        )
        status = "PASS" if rep.ok else "FAIL"
        if not rep.ok:
            failed += 1
        err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
        print(
            f"[{status}] {p.name:40s} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
            f"seam={rep.subcell_seam_ratio:4.2f} b00_dL={rep.b00_body_l_diff:4.2f} "
            f"gradR={rep.b00_body_grad_ratio:4.2f} sub={rep.distinct_subcells:2d}{err_s}"
        )

    target_p = Path(args.path)
    seq_map, seq_input_errs = collect_liquid_sequence_inputs(
        pngs,
        manifest_path=args.manifest,
        force_liquid=bool(args.liquid),
        target_dir=target_p if target_p.is_dir() else None,
    )
    for sid, err_msg in seq_input_errs:
        failed += 1
        print(f"[SEQ-FAIL] {sid:38s} {err_msg}")
    for sid, seq_paths in seq_map.items():
        srep = verify_liquid_sequence_64(seq_paths, series_id=sid)
        s_status = "SEQ-PASS" if srep.ok else "SEQ-FAIL"
        if not srep.ok:
            failed += 1
        s_err = f" | {'; '.join(srep.errors)}" if srep.errors else ""
        print(
            f"[{s_status}] {sid:38s} nf={srep.frames:2d} step={srep.mean_step_dl:4.2f} "
            f"wrapR={srep.loop_wrap_ratio:4.2f} in/bd={srep.inner_border_motion_ratio:4.2f} "
            f"subR={srep.subcell_motion_ratio:4.2f} flowD={srep.max_flow_delta}{s_err}"
        )

    if args.require_vqa:
        if not args.manifest:
            print("--require-vqa requires --manifest <manifest.json>", file=sys.stderr)
            return 1
        vqa_ok, vqa_errs = verify_vqa_receipts(
            args.manifest,
            args.require_vqa,
            min_score=args.min_vqa_score,
            selected_masters=pngs,
            require_master_digests=True,
        )
        if not vqa_ok:
            for e in vqa_errs:
                print(f"[VQA-FAIL] {e}", file=sys.stderr)
            failed += len(vqa_errs)
        else:
            print(f"[VQA-PASS] Verified SHA-bound Carbon 4 Medium adversarial VQA receipts: {args.require_vqa}")

    print(f"Terrain Summary: {len(pngs)} master piece(s), errors={failed}")
    return 1 if failed else 0


def cmd_terrain(args: argparse.Namespace) -> int:
    action = args.terrain_action
    if action == "list":
        packs = list_terrain_packs()
        if args.json:
            print(json.dumps(packs, ensure_ascii=False, indent=2))
            return 0
        for p in packs:
            budget_s = f"std<={p['maxInStd']} grad<={p['maxInGrad']}" if p["maxInStd"] is not None else "structural"
            print(
                f"  {p['packId']:16s} [{p['kind']:5s}/{p['topology']:8s}] "
                f"{p['slugs']:2d} slugs  {budget_s:22s}  -> {p['defaultOut']}  ({p['title']})"
            )
        return 0

    if action == "build":
        targets = sorted(TERRAIN_PACK_REGISTRY) if args.pack == "all" else [args.pack]
        out_root = Path(args.out_root) if args.out_root else None
        vqa_dir = Path(args.vqa_dir) if args.vqa_dir else None
        charset_png = Path(args.charset) if args.charset else None
        for pid in targets:
            res = build_terrain_pack(
                pid,
                out_root=(out_root / pid if out_root and len(targets) > 1 else out_root),
                vqa_dir=(vqa_dir / pid if vqa_dir and len(targets) > 1 else vqa_dir),
                charset_png=charset_png,
                palette_path=args.palette,
            )
            print(f"[terrain build] pack={pid} slugs={len(res)} PASS")
            for slug, info in sorted(res.items()):
                in_m = info.get("in")
                out_m = info.get("out")
                in_s = f"IN(std={in_m[0]:4.1f} rng={in_m[1]:4.1f} grad={in_m[2]:4.1f})" if in_m else ""
                out_s = f"OUT(std={out_m[0]:4.1f} grad={out_m[2]:4.1f})" if out_m else ""
                print(f"  [PASS] {slug:22s} tiles={info['tiles']:2d} {in_s} {out_s}".rstrip())
        return 0

    if action == "verify":
        target = Path(args.path)
        dirs = [target] if any(target.glob("*.png")) else sorted(d for d in target.iterdir() if d.is_dir())
        if not dirs:
            print(f"No terrain tile folders found under {target}", file=sys.stderr)
            return 1
        failed = 0
        for d in dirs:
            ok, metrics, errs = verify_terrain_pack_dir(d, kind=args.kind, palette_path=args.palette)
            status = "PASS" if ok else "FAIL"
            if not ok:
                failed += 1
            in_m = metrics.get("in")
            out_m = metrics.get("out")
            in_s = f"IN(std={in_m[0]:4.1f} grad={in_m[2]:4.1f})" if in_m else ""
            out_s = f"OUT(std={out_m[0]:4.1f} grad={out_m[2]:4.1f})" if out_m else ""
            err_s = f" | {'; '.join(errs[:3])}" if errs else ""
            print(f"[{status}] {d.name:24s} tiles={metrics.get('tiles', 0):2d} {in_s} {out_s}{err_s}".rstrip())
        print(f"Terrain Pack Summary: {len(dirs) - failed}/{len(dirs)} PASS")
        return 1 if failed else 0

    if action == "sheet":
        target = Path(args.path)
        out_p = Path(args.out)
        charset_png = Path(args.charset) if args.charset else None
        if any(target.glob("*.png")):
            written = render_terrain_qa_sheet(target, out_p, topology=args.topology, charset_png=charset_png, scale=args.scale)
            print(f"Wrote terrain QA sheet: {written}")
        else:
            dirs = sorted(d for d in target.iterdir() if d.is_dir())
            for d in dirs:
                written = render_terrain_qa_sheet(d, out_p / f"{d.name}_sheet.png", topology=args.topology, charset_png=charset_png, scale=args.scale)
                print(f"Wrote terrain QA sheet: {written}")
        return 0

    print(f"Unknown terrain action: {action}", file=sys.stderr)
    return 2


def cmd_build_craft_sheet(args: argparse.Namespace) -> int:
    root = _pkg_root()
    refs_dir = Path(args.refs_dir) if args.refs_dir else (root / "references")
    hero = Path(args.hero) if args.hero else (refs_dir / "guides" / "hero-scale-24x32.png")
    if args.craft_spine == "gba-pokemon":
        out_path = Path(args.out) if args.out else (refs_dir / "guides" / "pokemon-craft-sheet.png")
        written = build_pokemon_craft_sheet(refs_dir, out_path, hero_sprite=hero if hero.is_file() else None)
        print(f"Wrote GBA/DS Pokemon Craft Sheet -> {written}")
        return 0
    out_path = Path(args.out) if args.out else (refs_dir / "guides" / "house-craft-sheet.png")
    written = build_house_craft_sheet(refs_dir, out_path, hero_sprite=hero if hero.is_file() else None)
    print(f"Wrote global House Craft Sheet -> {written}")
    return 0


def cmd_chipset_sheet(args: argparse.Namespace) -> int:
    from PIL import Image

    root = _pkg_root()
    sprites: list[Path] = []
    for raw in args.sprites:
        p = Path(raw)
        if p.is_dir():
            sprites.extend(_collect_1x_pngs(p))
        elif p.is_file():
            sprites.append(p)
        else:
            print(f"Anchor path not found: {p}", file=sys.stderr)
            return 1
    if not sprites:
        print("No anchor PNGs provided for chipset-sheet", file=sys.stderr)
        return 1

    if not args.allow_large_prop and getattr(args, "craft_spine", "oprn-beodeul") != "gba-pokemon":
        for sp in sprites:
            with Image.open(sp) as im:
                iw, ih = im.size
            if iw >= 64 and ih >= 80:
                print(
                    f"Refusing building-sized anchor {sp.name} ({iw}x{ih}) in object-gen chipset-sheet "
                    "(buildings/shops/kiosks must use building-gen; pass --allow-large-prop for non-building landmarks)",
                    file=sys.stderr,
                )
                return 1

    out_dir = Path(args.out_dir) if args.out_dir else (root / "chipsets" / args.chipset)
    hero = root / "references" / "guides" / "hero-scale-24x32.png"
    res = build_chipset_style_sheet(
        args.chipset,
        sprites,
        out_dir,
        title=args.title,
        palette_path=args.palette,
        extract_palette=args.extract_palette,
        copy_anchors=not args.no_copy_anchors,
        hero_sprite=hero if hero.is_file() else None,
    )
    print(f"Wrote chipset style-sheet -> {res['sheet']}")
    print(f"Wrote chipset metadata    -> {res['meta']}")
    if "palette" in res:
        print(f"Resolved chipset palette  -> {res['palette']}")
    return 0


def _parse_task_items(raw_items: list[str]) -> list[dict[str, object]]:
    parsed: list[dict[str, object]] = []
    for chunk in raw_items:
        for token in chunk.split(","):
            tok = token.strip()
            if not tok:
                continue
            parts = tok.split(":")
            if len(parts) < 2:
                raise ValueError(f"Item must be 'id:WxH' or 'id:WxH:label', got {tok!r}")
            item_id = parts[0].strip()
            dims = parts[1].strip().lower().split("x")
            if len(dims) != 2:
                raise ValueError(f"Dimensions must be WxH (pixels, multiples of 16), got {parts[1]!r}")
            w, h = int(dims[0]), int(dims[1])
            if w <= 0 or h <= 0 or w % 16 != 0 or h % 16 != 0:
                raise ValueError(f"Item {item_id!r} dimensions {w}x{h} must be positive multiples of 16")
            label = parts[2].strip() if len(parts) >= 3 and parts[2].strip() else item_id
            parsed.append({"id": item_id, "width": w, "height": h, "name": label})
    return parsed


def cmd_init_task(args: argparse.Namespace) -> int:
    root = _pkg_root()
    try:
        items = _parse_task_items(args.items)
    except ValueError as exc:
        print(f"Invalid --items: {exc}", file=sys.stderr)
        return 1
    if not items:
        print("At least one item is required via --items id:WxH[:label]", file=sys.stderr)
        return 1

    craft_spine = getattr(args, "craft_spine", "oprn-beodeul")
    # v5 Non-Building Guard (gba-pokemon spine allows Pokémon town buildings/centers/gyms natively)
    if not args.allow_large_prop and craft_spine != "gba-pokemon":
        for it in items:
            if int(it["width"]) >= 64 and int(it["height"]) >= 80:
                print(
                    f"Refusing building-sized item {it['id']} ({it['width']}x{it['height']}): "
                    "buildings/shops/kiosks must use building-gen (pass --allow-large-prop for non-building landmarks)",
                    file=sys.stderr,
                )
                return 1

    # v5 Context Hard-Cap: max 4 standard items (<=48x48) or max 2 large items (>=64px)
    budget_units = sum(2 if (int(it["width"]) >= 64 or int(it["height"]) >= 64) else 1 for it in items)
    if budget_units > 4:
        print(
            f"v5 context hard-cap exceeded ({budget_units} units > 4): "
            "each 1-shot worker may draw at most 4 standard props (<=48x48) OR 2 large props (>=64px). Split into parallel workers.",
            file=sys.stderr,
        )
        return 1

    task_dir = Path(args.dir)
    pieces_dir = task_dir / "pieces"
    pieces_dir.mkdir(parents=True, exist_ok=True)
    brief_path = task_dir / "brief.json"
    gen_path = task_dir / "gen.py"
    if (brief_path.exists() or gen_path.exists()) and not args.force:
        print(f"Refusing to overwrite existing task files in {task_dir} (pass --force)", file=sys.stderr)
        return 1

    chipset_dir = root / "chipsets" / args.chipset
    style_sheet_p = chipset_dir / "style-sheet.png"
    if args.phase == 1 and not style_sheet_p.is_file():
        print(
            f"Phase 1 requires {style_sheet_p}. Run Phase 0 seed first (--phase 0) or generate it via `chipset-sheet {args.chipset} ...`.",
            file=sys.stderr,
        )
        return 1

    palette_p = Path(args.palette) if args.palette else _resolve_chipset_palette(args.chipset)
    if palette_p is None and craft_spine == "gba-pokemon":
        cand_pkmn = root / "palettes" / "gba-pokemon.json"
        if cand_pkmn.is_file():
            palette_p = cand_pkmn
    if args.phase == 0:
        palette_mode = "palette-guided" if palette_p is not None and palette_p.is_file() else "free-palette"
        palette_ref = str(palette_p) if palette_p is not None and palette_p.is_file() else None
    else:
        if palette_p is None or not palette_p.is_file():
            print(
                f"Phase 1 requires a resolvable locked palette for chipset {args.chipset!r} "
                "(extract one via `chipset-sheet --extract-palette` or pass --palette <json>).",
                file=sys.stderr,
            )
            return 1
        palette_mode = "chipset-locked"
        palette_ref = str(palette_p)

    view34_p = root.parent.parent / "harness-data" / "object-gate" / "view34-pairs.png"
    craft_sheet_name = "pokemon-craft-sheet.png" if craft_spine == "gba-pokemon" else "house-craft-sheet.png"
    house_craft_p = root / "references" / "guides" / craft_sheet_name

    brief = {
        "schema": "oprn-object-gen-v5-task/1",
        "chipset": args.chipset,
        "craftSpine": craft_spine,
        "phase": args.phase,
        "model": "gpt-6.3-astra (reasoningEffort: medium)" if craft_spine == "gba-pokemon" else "gemini-4-carbon (thought_level: medium)",
        "nonBuildingOnly": craft_spine != "gba-pokemon",
        "paletteMode": palette_mode,
        "palette": palette_ref,
        "contextBudgetUnits": budget_units,
        "referencePack": {
            "img1_geometry": str(view34_p),
            "img2_houseCraft": str(house_craft_p),
            "img3_chipsetStyle": str(style_sheet_p) if (args.phase == 1 and style_sheet_p.is_file()) else None,
        },
        "items": items,
    }
    brief_path.write_text(json.dumps(brief, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Scaffold starter gen.py using objectgen_v2.primitives MaterialCanvas ((material, tone) state machine)
    item_stubs = "\n".join(
        f'    # TODO: draw {it["id"]} ({it["width"]}x{it["height"]} — {it["name"]}) using MaterialCanvas (box3, cyl3, blob, outline, foot_shadow)'
        for it in items
    )
    pal_setup = (
        f'RAMPS = PaletteRamps.from_json({str(palette_p)!r})'
        if (args.phase == 1 and palette_p is not None)
        else '# Phase 0 free-color seed: build chipset-native 7-stop ramps with make_ramp("#hex", steps=7)\nRAMPS = {\n    "wood": make_ramp("#a66e46", steps=7),\n    "metal": make_ramp("#728090", steps=7),\n    "accent": make_ramp("#38a89d", steps=7),\n}'
    )
    gen_src = f'''"""OPRN object-gen v5 worker script — chipset={args.chipset}, phase={args.phase}."""
from __future__ import annotations

from pathlib import Path

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, make_ramp, tex_brick, tex_cluster, tex_plank

OUT_DIR = Path(__file__).resolve().parent / "pieces"
{pal_setup}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
{item_stubs}


if __name__ == "__main__":
    main()
'''
    gen_path.write_text(gen_src, encoding="utf-8")
    print(f"Initialized v5 task ({len(items)} item(s), budget={budget_units}/4, phase={args.phase}) -> {task_dir}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="object-gen-v2", description="OPRN v5 Carbon Medium 1-pass 3/4 non-building pixel-art toolkit")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ver = sub.add_parser("verify", help="Verify 1x PNGs against palette, binary alpha & v5 craft rules")
    p_ver.add_argument("path", help="Directory of 1x PNGs or a single PNG file")
    p_ver.add_argument("--palette", help="Locked palette .json or .pal file")
    p_ver.add_argument("--chipset", help="Resolve chipset palette automatically from chipsets/<id>/palette.json or palettes/<id>.json")
    p_ver.add_argument("--free-palette", action="store_true", help="Phase 0 free-color seed mode (skip palette allowlist, enforce av=0 & no #000000)")
    p_ver.add_argument("--no-pure-black", action="store_true", help="Fail if any #000000 pixel is present")
    p_ver.add_argument("--check-craft", action="store_true", help="Enable v5 craft gates (sel-out, anti-fillRect, and craft-spine checks)")
    p_ver.add_argument("--craft-spine", choices=CRAFT_SPINES, default="oprn-beodeul", help="Art craft spine: oprn-beodeul (default) or gba-pokemon (high-key cel)")
    p_ver.add_argument("--forbid-building-footprint", action="store_true", help="Reject >=64x80 building-sized footprints (buildings must use building-gen)")
    p_ver.add_argument("--allow-large-prop", action="store_true", help="Allow >=64x80 non-building landmark props when --forbid-building-footprint is set")
    p_ver.add_argument("--terrain", action="store_true", help="Apply walkable terrain low-contrast defaults (max_oklab_dl=20, max_adj_dl=3.2, no pure black)")
    p_ver.add_argument("--max-oklab-dl", type=float, help="Max allowed OKLab lightness span (0..100); use <=20.0 for terrains/floors")
    p_ver.add_argument("--max-adj-dl", type=float, help="Max allowed mean adjacent-pixel OKLab |dL|; use <=3.2 for terrains/floors")
    p_ver.add_argument(
        "--urban-class",
        choices=sorted(URBAN_SCALE_CLASSES),
        help="Enforce canonical city vehicle/tree tile footprint (e.g. car-side=4x2, car-nose=2x3, truck-side=5x2, tree-boulevard=3x4)",
    )
    p_ver.set_defaults(func=cmd_verify)

    p_vt = sub.add_parser("verify-terrain", help="Verify 64x64 shared-seam terrains/liquids + Carbon 4 Medium adversarial VQA receipts")
    p_vt.add_argument("path", help="Directory of 64x64 master PNGs or a single PNG")
    p_vt.add_argument("--palette", help="Locked palette .json or .pal file")
    p_vt.add_argument("--liquid", action="store_true", help="Treat all targets as animated liquids (allow glowing magma/water specular contrast)")
    p_vt.add_argument("--max-oklab-dl", type=float, default=20.0)
    p_vt.add_argument("--max-adj-dl", type=float, default=3.2)
    p_vt.add_argument("--max-seam-ratio", type=float, default=1.35)
    p_vt.add_argument("--manifest", help="Batch terrain manifest JSON (required with --require-vqa)")
    p_vt.add_argument("--require-vqa", help="Path to SHA-bound Carbon 4 Medium adversarial VQA report JSON")
    p_vt.add_argument("--min-vqa-score", type=float, default=8.0)
    p_vt.set_defaults(func=cmd_verify_terrain)

    p_sh = sub.add_parser("sheet", help="Build 4x QA contact sheet PNGs (+ optional HTML gallery)")
    p_sh.add_argument("path", help="Directory of 1x PNGs")
    p_sh.add_argument("--out", required=True, help="Output directory")
    p_sh.add_argument("--per-sheet", type=int, default=20)
    p_sh.add_argument("--cols", type=int, default=5)
    p_sh.add_argument("--html", action="store_true", help="Also emit gallery.html")
    p_sh.add_argument("--before-dir", help="Optional folder of before 1x PNGs matching filenames")
    p_sh.add_argument("--title", default="object-gen-v2 QA Gallery")
    p_sh.set_defaults(func=cmd_sheet)

    p_pk = sub.add_parser("pack", help="Compile spec.json + verified PNGs into oprn-store-pack/1")
    p_pk.add_argument("spec", help="Path to batch spec.json")
    p_pk.add_argument("--out", required=True, help="Output pack folder")
    p_pk.add_argument("--tiles-per-row", type=int, default=16)
    p_pk.add_argument("--palette", help="Override palette path")
    p_pk.set_defaults(func=cmd_pack)

    p_init = sub.add_parser("init-batch", help="Scaffold a new batch folder with spec.json")
    p_init.add_argument("dir", help="Batch directory to create")
    p_init.add_argument("--palette", default="palettes/fable-city.json")
    p_init.add_argument("--title")
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init_batch)

    p_craft = sub.add_parser("build-craft-sheet", help="Build Craft Spine Sheet PNG (v5 · IMG 2/3)")
    p_craft.add_argument("--craft-spine", choices=CRAFT_SPINES, default="oprn-beodeul", help="Craft spine to build: oprn-beodeul or gba-pokemon")
    p_craft.add_argument("--refs-dir", help="References directory (default: package references/)")
    p_craft.add_argument("--out", help="Output PNG path (default: references/guides/{house,pokemon}-craft-sheet.png)")
    p_craft.add_argument("--hero", help="Optional 24x32 hero sprite PNG for scale anchor")
    p_craft.set_defaults(func=cmd_build_craft_sheet)

    p_cs = sub.add_parser("chipset-sheet", help="Build per-chipset Style Sheet PNG (v5 · IMG 3/3) + optional extracted palette")
    p_cs.add_argument("chipset", help="Chipset id (e.g. modern_city, cyberpunk_city, desert_east, scarloxy_pkmn)")
    p_cs.add_argument("sprites", nargs="+", help="4-6 gold anchor PNGs or directories of anchors")
    p_cs.add_argument("--out-dir", help="Output directory (default: chipsets/<chipset>/)")
    p_cs.add_argument("--palette", help="Existing palette JSON to bind (or merge when --extract-palette is set)")
    p_cs.add_argument("--extract-palette", action="store_true", help="Extract chipsets/<id>/palette.json from these Phase 0 seed anchors")
    p_cs.add_argument("--title", help="Optional sheet header title")
    p_cs.add_argument("--no-copy-anchors", action="store_true", help="Do not copy anchor PNGs into chipsets/<id>/anchors/")
    p_cs.add_argument("--allow-large-prop", action="store_true", help="Allow >=64x80 non-building landmark anchors")
    p_cs.add_argument("--craft-spine", choices=CRAFT_SPINES, default="oprn-beodeul", help="Craft spine: oprn-beodeul or gba-pokemon")
    p_cs.set_defaults(func=cmd_chipset_sheet)

    p_task = sub.add_parser("init-task", help="Scaffold a v5 1-shot worker folder with 3-image Reference Pack & context hard-cap")
    p_task.add_argument("dir", help="Worker task directory to create")
    p_task.add_argument("--chipset", required=True, help="Target chipset id (e.g. cyberpunk_city, desert_east, scarloxy_pkmn)")
    p_task.add_argument("--items", nargs="+", required=True, help="Items as id:WxH[:label] (max 4 standard or 2 large)")
    p_task.add_argument("--phase", type=int, choices=(0, 1), default=1, help="0=seed, 1=chipset style-sheet locked")
    p_task.add_argument("--palette", help="Optional explicit palette JSON override")
    p_task.add_argument("--allow-large-prop", action="store_true", help="Allow >=64x80 non-building landmarks")
    p_task.add_argument("--craft-spine", choices=CRAFT_SPINES, default="oprn-beodeul", help="Craft spine: oprn-beodeul (default) or gba-pokemon (high-key cel)")
    p_task.add_argument("--force", action="store_true")
    p_task.set_defaults(func=cmd_init_task)

    p_ter = sub.add_parser("terrain", help="Manage & verify calm-contrast 47-blob / 16-mask / 3/4 cliff terrain packs")
    ter_sub = p_ter.add_subparsers(dest="terrain_action", required=True)

    p_tl = ter_sub.add_parser("list", help="List registered terrain packs and calmness budgets")
    p_tl.add_argument("--json", action="store_true")
    p_tl.set_defaults(func=cmd_terrain)

    p_tb = ter_sub.add_parser("build", help="Generate & verify a terrain pack (palette lock + figure-ground calmness)")
    p_tb.add_argument("--pack", default="roads", help="Pack id or 'all'")
    p_tb.add_argument("--out-root", help="Override output directory")
    p_tb.add_argument("--vqa-dir", help="Optional output directory for 3x live autotile QA sheets")
    p_tb.add_argument("--charset", help="Optional 24x32 RPG charset PNG to stamp onto QA sheets for figure-ground VQA")
    p_tb.add_argument("--palette", help="Override locked palette path")
    p_tb.set_defaults(func=cmd_terrain)

    p_tv = ter_sub.add_parser("verify", help="Verify terrain tile folder(s) against locked palette & figure-ground calmness")
    p_tv.add_argument("path", help="Single slug folder or parent folder containing slug subfolders")
    p_tv.add_argument("--kind", choices=sorted(TERRAIN_KIND_BUDGETS), default="road")
    p_tv.add_argument("--palette", help="Locked palette .json or .pal file")
    p_tv.set_defaults(func=cmd_terrain)

    p_ts = ter_sub.add_parser("sheet", help="Render 3x live autotile QA sheet(s) (+ optional 24x32 RPG character sprites)")
    p_ts.add_argument("path", help="Single slug folder or parent folder")
    p_ts.add_argument("--out", required=True, help="Output PNG path (single folder) or output directory (parent folder)")
    p_ts.add_argument("--topology", choices=["47-blob", "16-mask", "cliff-34", "prop-kit"], default="47-blob")
    p_ts.add_argument("--charset", help="Optional 24x32 RPG charset PNG for character-on-floor figure-ground check")
    p_ts.add_argument("--scale", type=int, default=3)
    p_ts.set_defaults(func=cmd_terrain)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
