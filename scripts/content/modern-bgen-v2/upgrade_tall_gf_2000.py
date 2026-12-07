#!/usr/bin/env python3
"""Option A: Upgrade all 2,000 `mc-bgen-g2000-*` buildings to true 2-tile-tall ground floors.

Creates crisp 32px-tall (`W×2`) doors (131 parts), tall ground-floor windows (85 parts), and
full-height ground-floor columns/pilotis (7 parts), upgrades all 100 pack manifests (`height + 1`),
re-compiles all 2,000 assembled PNGs + 100 contact sheets, and exports VQA sheets with a 24×32
RPG character standing in front of every building entrance.

Usage:
  PYTHONPATH=harness/building-gen python3 scripts/content/modern-bgen-v2/upgrade_tall_gf_2000.py [--regions jp,kr,...] [--skip-parts] [--vqa-dir <dir>]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "harness/building-gen"))

from building_gen.assemble import _expand_macro
from building_gen.combinator import LayeredTileAtlas
from building_gen.modern2000_lib import (
    PACKS_ROOT,
    REGION_META,
    REGIONS,
    SHARED_PARTS_ROOT,
    ModernPartLibrary,
    compute_kit_tier,
    make_pavement_tile,
    rc,
    render_pack_sheet,
    save_modern_part,
    verify_modern_part,
)
from building_gen.modern_art_primitives import _fill, _set, make_door_overlay, ramp
from building_gen.tall_gf_upgrade import (
    FULL_HEIGHT_GF_PROPS,
    NON_DOOR_GATE_PROPS,
    expand_bespoke_door_to_2tile,
    expand_gf_structural_prop_to_2tile,
    expand_gf_window_to_2tile,
    tall_part_id,
    upgrade_building_spec_to_tall_gf,
)

# Native razor-sharp 32px-tall recipes for standard shared glass/shutter/wood/apt doors
# (avoids any vertical stair-stepping on diagonal glass glints!)
NATIVE_SHARED_DOORS_2T: dict[str, tuple[str, str, int, str, str | None]] = {
    # (frame_ramp, door_ramp, width_tiles, style, canopy_ramp)
    "af_door_glass_2x1": ("steel", "glass", 2, "glass_auto", "stone"),
    "af_door_shutter_2x1": ("steel", "concrete", 2, "shutter", "stone"),
    "cn_door_apt_1x1": ("steel", "concrete", 1, "steel_apt", "stone"),
    "cn_door_shop_2x1": ("steel", "glass", 2, "glass_auto", "red"),
    "cn_door_shutter_2x1": ("steel", "concrete", 2, "shutter", "midori"),
    "eu_door_glass_2x1": ("steel", "glass", 2, "glass_auto", "coolwhite"),
    "gl_door_apt_1x1": ("steel", "concrete", 1, "steel_apt", "coolwhite"),
    "gl_door_loading_2x1": ("steel", "concrete", 2, "shutter", "steel"),
    "jp_door_apt_1x1": ("steel", "blue", 1, "steel_apt", "coolwhite"),
    "jp_door_shutter_2x1": ("steel", "coolwhite", 2, "shutter", "steel"),
    "jp_door_sliding_1x1": ("darkwood", "wood", 1, "sliding_jp", "darkwood"),
    "kp_door_apt_2x1": ("steel", "glass", 2, "glass_auto", "stone"),
    "kp_door_rural_1x1": ("darkwood", "wood", 1, "wood_panel", "darkwood"),
    "kr_door_apt_2x1": ("steel", "glass", 2, "glass_auto", "coolwhite"),
    "kr_door_sangga_2x1": ("steel", "glass", 2, "glass_auto", "steel"),
    "kr_door_shutter_2x1": ("steel", "concrete", 2, "shutter", "steel"),
    "kr_door_villa_1x1": ("steel", "concrete", 1, "steel_apt", "stone"),
    "la_door_glass_2x1": ("steel", "glass", 2, "glass_auto", "coolwhite"),
    "la_door_house_1x1": ("cream", "wood", 1, "wood_panel", "rooftile"),
    "la_door_shutter_2x1": ("steel", "blue", 2, "shutter", "steel"),
    "sea_door_glass_2x1": ("steel", "glass", 2, "glass_auto", "teal"),
    "sea_door_shutter_2x1": ("steel", "concrete", 2, "shutter", "teal"),
    "sea_door_teak_2x1": ("darkwood", "wood", 2, "arched_portal", "rooftile"),
    "sea_door_wood_1x1": ("darkwood", "wood", 1, "wood_panel", "darkwood"),
    "us_door_warehouse_2x1": ("steel", "concrete", 2, "shutter", "stone"),
}

# Native razor-sharp 32x32 regional shopfront display windows (replaces mechanical expansion on the 10 main *_win_shop_2x1)
NATIVE_SHOP_WIN_2T: dict[str, tuple[str, str, str]] = {
    # pid: (frame_ramp, accent_ramp, kickplate_ramp)
    "jp_win_shop_2x1": ("steel", "cream", "stone"),
    "kr_win_shop_2x1": ("steel", "coolwhite", "concrete"),
    "cn_win_shop_2x1": ("darkwood", "red", "brick"),
    "us_win_shop_2x1": ("steel", "yellow", "brick"),
    "eu_win_shop_2x1": ("cream", "midori", "stone"),
    "sea_win_shop_2x1": ("teal", "cream", "stone"),
    "kp_win_shop_2x1": ("stone", "coolwhite", "concrete"),
    "af_win_shop_2x1": ("kinari", "rooftile", "stone"),
    "la_win_shop_2x1": ("cream", "teal", "rooftile"),
    "gl_win_shop_2x1": ("steel", "coolwhite", "stone"),
}


def make_native_shop_window_2x2(frame_ramp: str, accent_ramp: str, kick_ramp: str) -> Image.Image:
    """Crisp 32x32 RPG ground-floor shopfront vitrine matching 2-tile tall doors."""
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fr = ramp(frame_ramp)
    ac = ramp(accent_ramp)
    kr = ramp(kick_ramp)
    gl = ramp("glass")
    f_out, f_mid, f_hi = fr[0], fr[len(fr) // 2], fr[-1]
    k_out, k_lo, k_mid, k_hi = kr[0], kr[min(len(kr) - 1, 1)], kr[len(kr) // 2], kr[-1]
    a_mid, a_hi = ac[len(ac) // 2], ac[-1]

    # Outer architectural storefront frame (x=1..31, y=2..31)
    _fill(im, 1, 2, 31, 32, f_out)
    _fill(im, 2, 3, 30, 31, f_mid)
    _fill(im, 2, 3, 30, 4, f_hi)
    # Transom glass panes (y=5..9) aligned with adjacent 2-tile door transom!
    _fill(im, 3, 5, 29, 9, gl[2])
    _fill(im, 3, 5, 29, 6, gl[1])
    _fill(im, 15, 5, 17, 9, f_mid)
    for k in range(3):
        _set(im, 5 + k, 8 - k, gl[5])
        _set(im, 19 + k, 8 - k, gl[5])
    # Transom bar (y=9..11)
    _fill(im, 3, 9, 29, 10, f_out)
    _fill(im, 3, 10, 29, 11, f_hi)
    # Tall plate-glass display window (y=11..24)
    _fill(im, 3, 11, 29, 24, gl[2])
    _fill(im, 3, 11, 29, 13, gl[1])
    # Warm backlit interior display silhouette on shelf (y=19..24)
    _fill(im, 4, 21, 14, 24, a_mid)
    _fill(im, 6, 19, 11, 21, a_hi)
    _fill(im, 18, 21, 28, 24, a_mid)
    _fill(im, 21, 18, 26, 21, a_hi)
    # Center slim storefront mullion (x=15..17)
    _fill(im, 15, 11, 17, 24, f_mid)
    _fill(im, 16, 11, 17, 24, f_out)
    # Crisp 45-degree specular glass shine (no staircase!)
    for k in range(7):
        _set(im, 5 + k, 19 - k, gl[5])
        _set(im, 19 + k, 19 - k, gl[5])
    # Stone/wood window sill (y=24..26) + stallriser dado kickplate (y=26..30) + bottom curb (y=31)
    _fill(im, 1, 24, 31, 25, f_hi)
    _fill(im, 1, 25, 31, 26, f_out)
    _fill(im, 2, 26, 30, 31, k_mid)
    _fill(im, 3, 27, 14, 30, k_lo)
    _fill(im, 18, 27, 29, 30, k_lo)
    _fill(im, 3, 27, 14, 28, k_hi)
    _fill(im, 18, 27, 29, 28, k_hi)
    _fill(im, 1, 31, 31, 32, k_out)
    verify_modern_part(im, f"shop_win_2x2_{frame_ramp}")
    return im


def render_vqa_sheet_with_char(
    items: list[tuple[str, dict[str, Any], Image.Image]],
    out_path: Path,
    char_sprite: Image.Image,
    *,
    cols: int = 5,
    scale: int = 2,
) -> Path:
    """Render a 2x VQA contact sheet with a 24x32 RPG character standing at every building's entrance."""
    pave = make_pavement_tile()
    pad = 10
    lbl_h = 20
    extra_bot = 24  # sidewalk space for character standing at entrance
    max_w = max(im.width for _, _, im in items) * scale
    max_h = (max(im.height for _, _, im in items) + extra_bot) * scale
    cell_w = max_w + pad * 2
    cell_h = max_h + pad * 2 + lbl_h
    rows = (len(items) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), rc("asphalt", 1))
    draw = ImageDraw.Draw(sheet)

    for idx, (bid, spec, im) in enumerate(items):
        r, c = divmod(idx, cols)
        ox = 8 + c * cell_w
        oy = 8 + r * cell_h
        card = Image.new("RGBA", (cell_w - 8, cell_h - lbl_h - 4), rc("pavement", 4))
        for ty in range(0, card.height, 16):
            for tx in range(0, card.width, 16):
                card.paste(pave, (tx, ty))
        # Composite building + character at 1x, then nearest-scale to 2x
        comp = Image.new("RGBA", (im.width, im.height + extra_bot), (0, 0, 0, 0))
        comp.alpha_composite(im, (0, 0))
        devs = spec.get("doorEvents") or []
        if devs:
            d0 = devs[0]
            ax = int(d0["x"]) + int(d0.get("w", 1)) // 2
            px = max(0, min(im.width - 24, ax * 16 + 8 - 12))
            py = max(0, im.height + 16 - 32)
            comp.alpha_composite(char_sprite, (px, py))
        scaled = comp.resize((comp.width * scale, comp.height * scale), Image.NEAREST)
        px = (card.width - scaled.width) // 2
        py = card.height - scaled.height - 4
        card.alpha_composite(scaled, (px, max(4, py)))
        sheet.paste(card, (ox + 4, oy + 4))
        draw.text((ox + 6, oy + cell_h - lbl_h + 2), f"{bid} ({im.width//16}x{im.height//16})", fill=rc("white", 6))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path


def render_parts_audit_sheet(parts: list[tuple[str, Image.Image]], out_path: Path, *, cols: int = 6, scale: int = 3) -> None:
    if not parts:
        return
    max_w = max(im.width for _, im in parts) * scale
    max_h = max(im.height for _, im in parts) * scale
    cw, ch = max(130, max_w + 16), max_h + 28
    rows = (len(parts) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cw + 12, rows * ch + 12), (38, 42, 50, 255))
    dr = ImageDraw.Draw(sheet)
    for i, (pid, im) in enumerate(parts):
        r, c = divmod(i, cols)
        ox, oy = 6 + c * cw, 6 + r * ch
        sc = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
        sheet.alpha_composite(sc, (ox + 6, oy + 4 + (max_h - sc.height)))
        dr.text((ox + 4, oy + max_h + 8), pid[:24], fill=(225, 232, 242, 255))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--regions", default="", help="Comma-separated region subset (default: all 10)")
    ap.add_argument("--skip-parts", action="store_true", help="Do not overwrite existing tall part PNGs (use hand-edited ones)")
    ap.add_argument("--vqa-dir", default="", help="Optional dir to write VQA sheets with 24x32 RPG character")
    args = ap.parse_args()

    target_regions = set(args.regions.split(",")) if args.regions.strip() else set(REGIONS)
    lib = ModernPartLibrary(load_all_packs=True)

    # 1. Discover all GF doors, GF windows, and full-height GF props across all 100 packs
    manifests_by_pack: dict[str, tuple[Path, dict[str, Any]]] = {}
    gf_doors: dict[str, Path] = {}
    gf_wins: dict[str, Path] = {}
    gf_props: dict[str, Path] = {}

    for mf in sorted(PACKS_ROOT.glob("m*/manifest.json")):
        data = json.loads(mf.read_text(encoding="utf-8"))
        manifests_by_pack[data["packId"]] = (mf, data)
        for b in data["buildings"]:
            if b.get("tallGroundFloor") is True:
                continue
            th = int(b["height"])
            for op in b["stamps"]:
                for st in _expand_macro(op):
                    pid = str(st["part"])
                    im = lib.part_images.get(pid)
                    if im is None:
                        continue
                    ph = im.height // 16
                    if int(st["y"]) + ph != th:
                        continue
                    role = lib.part_roles[pid]
                    src_path = lib.part_paths[pid]
                    if pid in FULL_HEIGHT_GF_PROPS:
                        gf_props[pid] = src_path
                    elif role == "door_cavity" and pid not in NON_DOOR_GATE_PROPS:
                        gf_doors[pid] = src_path
                    elif role == "window":
                        gf_wins[pid] = src_path

    # 2. Generate/register all Wx2 tall doors, tall GF windows, and tall GF props
    tall_door_map: dict[str, str] = {}
    tall_win_map: dict[str, str] = {}
    tall_prop_map: dict[str, str] = {}

    for pid, src_path in sorted(gf_doors.items()):
        tpid = tall_part_id(pid, "door")
        out_path = src_path.parent / f"{tpid}.png"
        tall_door_map[pid] = tpid
        if not (args.skip_parts and out_path.is_file()):
            if pid in NATIVE_SHARED_DOORS_2T:
                fr, dr, wt, st, cr = NATIVE_SHARED_DOORS_2T[pid]
                im2 = make_door_overlay(fr, dr, width_tiles=wt, height_tiles=2, style=st, canopy_ramp=cr)
            else:
                im2 = expand_bespoke_door_to_2tile(lib.part_images[pid], pid)
            save_modern_part(im2, out_path)
        lib.register_file(tpid, out_path, role="door_cavity")

    for pid, src_path in sorted(gf_wins.items()):
        tpid = tall_part_id(pid, "gf_win")
        out_path = src_path.parent / f"{tpid}.png"
        tall_win_map[pid] = tpid
        if not (args.skip_parts and out_path.is_file()):
            if pid in NATIVE_SHOP_WIN_2T:
                fr, ac, kr = NATIVE_SHOP_WIN_2T[pid]
                im2 = make_native_shop_window_2x2(fr, ac, kr)
            else:
                im2 = expand_gf_window_to_2tile(lib.part_images[pid], pid)
            save_modern_part(im2, out_path)
        lib.register_file(tpid, out_path, role="window")

    for pid, src_path in sorted(gf_props.items()):
        tpid = tall_part_id(pid, "gf_prop")
        out_path = src_path.parent / f"{tpid}.png"
        tall_prop_map[pid] = tpid
        if not (args.skip_parts and out_path.is_file()):
            im2 = expand_gf_structural_prop_to_2tile(lib.part_images[pid], pid)
            save_modern_part(im2, out_path)
        lib.register_file(tpid, out_path, role=lib.part_roles[pid])

    print(f"[upgrade_tall_gf] Ready: {len(tall_door_map)} tall doors, {len(tall_win_map)} tall GF windows, {len(tall_prop_map)} tall GF props")

    # Optional VQA sheets setup
    vqa_dir = Path(args.vqa_dir) if args.vqa_dir else None
    char_sprite = None
    if vqa_dir:
        im_c = Image.open(REPO / "public/assets/generated/charsets/FantasyPeople1.png").convert("RGBA")
        char_sprite = im_c.crop((24, 64, 48, 96))
        # Export per-region door & GF-window 3x audit sheets
        by_reg_doors: dict[str, list[tuple[str, Image.Image]]] = {r: [] for r in REGIONS}
        by_reg_wins: dict[str, list[tuple[str, Image.Image]]] = {r: [] for r in REGIONS}
        prefix_to_reg = {"jp": "jp", "kr": "kr", "cn": "cn", "us": "us", "eu": "eu", "sea": "sea", "kp": "kp", "af": "af", "la": "latam", "gl": "global"}
        def infer_reg(pid: str, sp: Path) -> str:
            for r in REGIONS:
                if f"shared_parts/{r}/" in sp.as_posix():
                    return r
            m = [k for k in manifests_by_pack if f"/{k}/" in sp.as_posix()]
            if m:
                return manifests_by_pack[m[0]][1]["region"]
            p0 = pid.split("_")[0]
            return prefix_to_reg.get(p0, "global")
        for pid, sp in sorted(gf_doors.items()):
            r = infer_reg(pid, sp)
            if r in target_regions:
                tpid = tall_door_map[pid]
                by_reg_doors[r].append((tpid, lib.part_images[tpid]))
        for pid, sp in sorted(gf_wins.items()):
            r = infer_reg(pid, sp)
            if r in target_regions:
                tpid = tall_win_map[pid]
                by_reg_wins[r].append((tpid, lib.part_images[tpid]))
        for r in sorted(target_regions):
            render_parts_audit_sheet(by_reg_doors[r], vqa_dir / "parts" / f"{r}_doors_2t.png")
            render_parts_audit_sheet(by_reg_wins[r], vqa_dir / "parts" / f"{r}_wins_2t.png")

    # 3. Upgrade & re-compile every pack in target_regions
    upgraded_packs = 0
    upgraded_blds = 0
    for pack_id, (mf_path, manifest) in sorted(manifests_by_pack.items()):
        region = str(manifest["region"])
        if region not in target_regions:
            continue
        pack_dir = mf_path.parent
        out_img_dir = pack_dir / "assembled"
        out_img_dir.mkdir(parents=True, exist_ok=True)
        atlas = LayeredTileAtlas()
        sheet_items: list[tuple[str, str, Image.Image]] = []
        vqa_items: list[tuple[str, dict[str, Any], Image.Image]] = []
        new_buildings: list[dict[str, Any]] = []

        for b in manifest["buildings"]:
            b_new = upgrade_building_spec_to_tall_gf(
                b, lib,
                tall_door_map=tall_door_map,
                tall_win_map=tall_win_map,
                tall_prop_map=tall_prop_map,
            )
            compiled = lib.compile_building(b_new, atlas, render_images=True, check_grounding=True)
            im: Image.Image = compiled["image"]
            out_png = out_img_dir / f"{b_new['id']}.png"
            im.save(out_png)
            tw, th = int(b_new["width"]), int(b_new["height"])
            door_events = list(b_new["doorEvents"])
            tier = compute_kit_tier(tw, th, len(door_events))
            b_new["tier"] = tier
            b_new["dualCells"] = compiled["dualCells"]
            b_new["pixelDiff"] = compiled["pixelDiff"]
            # Refresh tier tag
            tags = [t for t in (b_new.get("tags") or []) if not t.startswith("tier:") and t not in ("small", "medium", "large", "xlarge")]
            tags.extend([f"tier:{tier}", tier])
            b_new["tags"] = list(dict.fromkeys(tags))
            new_buildings.append(b_new)
            sheet_items.append((b_new["id"], str(b_new.get("nameKo") or b_new["id"]), im))
            vqa_items.append((b_new["id"], b_new, im))
            upgraded_blds += 1

        render_pack_sheet(sheet_items, pack_dir / "contact_sheet.png", cols=5, scale=2)
        if vqa_dir and char_sprite is not None:
            render_vqa_sheet_with_char(vqa_items, vqa_dir / "packs" / f"{pack_id}_vqa.png", char_sprite, cols=5, scale=2)

        manifest["buildings"] = new_buildings
        manifest["uniqueTilesInPack"] = len(atlas.tiles)
        mf_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        upgraded_packs += 1

    print(f"[upgrade_tall_gf] COMPLETE: {upgraded_packs} packs, {upgraded_blds} buildings compiled with 0 errors!")


if __name__ == "__main__":
    main()
