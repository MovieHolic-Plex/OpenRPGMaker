#!/usr/bin/env python3
"""Assemble & gate-check 64 diverse RPG buildings (8 categories x 8, incl. colossal walls & 2x2/3x2/3x3 openings)."""
import argparse
import importlib.util
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[5]
KIT_DIR = REPO / "src/harnesses/building-kit"
EXP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(KIT_DIR))
sys.path.insert(0, str(EXP_DIR))

import assemble
import dot
import patch_castle_walls as p_castle
import patch_true_noble_walls as p_noble
import patch_diverse_walls as p_diverse
import kit_colossal_cathedral as k_colossal
import kit_baroque_ruin as k_baroque
import kit_desert_oasis as k_desert
import kit_northern_snow as k_snow
import kit_grand_openings_fk as k_open_fk
import kit_grand_openings_biomes as k_open_bio


def load_mod(path: Path):
    spec = importlib.util.spec_from_file_location(f"m64_{path.stem}_{abs(hash(str(path)))}", str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def to_pil(cv):
    if isinstance(cv, tuple):
        cv = cv[0]
    if isinstance(cv, Image.Image):
        return cv
    if hasattr(cv, "pil"):
        return cv.pil()
    if callable(getattr(cv, "img", None)):
        return cv.img()
    return cv.img


def pal_rgbs(pal) -> list[tuple[int, int, int]]:
    out = []
    for h in pal["allowed"]:
        h = h.lstrip("#")
        rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
        if rgb != (0, 0, 0):
            out.append(rgb)
    return out


def cast_shadows_clean(a, plans, owner_plan, owner_kind, height):
    """Bay-aligned (w=16px), full-height cast shadow mask (no mid-wall cliff; ramp-preserving shade applied after)."""
    T = dot.T
    H, W = owner_plan.shape
    is_wall = (owner_kind == "wall") | (owner_kind == "band") | (owner_kind == "base")
    out = np.zeros((H, W), bool)
    for F in plans:
        fmask = owner_plan == F["idx"]
        if not fmask.any():
            continue
        f_top, f_bot = F["y0"] * T, F["ground"] * T
        for B in plans:
            if B["depth"] <= F["depth"] or not B.get("storey_rows"):
                continue
            b_wall_top = B["storey_rows"][0][1] * T
            overlap = f_bot - max(f_top, b_wall_top)
            if overlap <= 0:
                continue
            w = T
            sh = np.zeros((H, W), bool)
            sh[assemble.EAVE_DROP:, w:] = fmask[:H - assemble.EAVE_DROP, :W - w]
            bwall = (owner_plan == B["idx"]) & is_wall
            out |= sh & ~fmask & bwall
    # Leave `a` RGB unmodified here so apply_ramp_shadow steps every pixel cleanly within its own palette ramp!
    return out


def _luma(rgb: tuple[int, int, int]) -> float:
    return 0.299 * rgb[0] + 0.587 * rgb[1] + 0.114 * rgb[2]


def build_ramp_shadow_lut(pal) -> dict[tuple[int, int, int], tuple[int, int, int]]:
    """Build a ramp-preserving 1-step shadow LUT from pal['ramps'] (zero cross-ramp hue jumps, zero #000000)."""
    lut: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    ramps = pal.get("ramps", {})
    allowed_set = set(pal_rgbs(pal))
    # Prioritize clean neutral stone/ashlar ramps BEFORE cobble/stucco/plaster/marble so
    # architectural limestone (#c4c6c3) never steps into warm taupe/purple cobble (#928484/#767084)
    # and cool white marble (#f7fdff) never steps into warm peach plaster (#ecd6c6).
    low_priority = {"cobble", "stucco", "plaster", "marble"}
    ordered_ramps = (
        [(k, v) for k, v in ramps.items() if k not in low_priority]
        + [(k, v) for k, v in ramps.items() if k in low_priority]
    )
    parsed_ramps = []
    for rname, cols in ordered_ramps:
        rgbs = []
        for h in cols:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            if rgb != (0, 0, 0):
                rgbs.append(rgb)
        if rgbs:
            rgbs_sorted = sorted(dict.fromkeys(rgbs), key=_luma)
            parsed_ramps.append((rname, rgbs_sorted))

    # First pass: map every color to 1 luminance step darker inside its own ramp (preserving mortar contrast)
    for _rname, seq in parsed_ramps:
        for i, c in enumerate(seq):
            target = seq[max(0, i - 1)]
            # Prefer a ramp where this color has a strictly darker same-ramp neighbor
            if c not in lut or (lut[c] == c and target != c):
                lut[c] = target

    # Pin cool marble / neutral limestone chain when present in palette so white marble shades cool-grey
    # while genuinely warm plaster (#ecd6c6 -> #c8b5a8) remains warm!
    cool_chain = [
        ((0xF7, 0xFD, 0xFF), (0xDE, 0xE0, 0xDD)),  # #f7fdff -> #dee0dd
        ((0xDE, 0xE0, 0xDD), (0xC4, 0xC6, 0xC3)),  # #dee0dd -> #c4c6c3
        ((0xC4, 0xC6, 0xC3), (0x92, 0x94, 0x91)),  # #c4c6c3 -> #929491 (never #928484 taupe!)
    ]
    for src, dst in cool_chain:
        if src in allowed_set and dst in allowed_set:
            lut[src] = dst

    # Ensure every allowed palette color has a valid entry
    for c in allowed_set:
        if c not in lut:
            lut[c] = c
    return lut


def apply_ramp_shadow(img: Image.Image, shadow_mask: np.ndarray, pal) -> Image.Image:
    if shadow_mask is None or not shadow_mask.any():
        return img
    arr = np.array(img.convert("RGBA"), dtype=np.uint8)
    lut = build_ramp_shadow_lut(pal)
    ys, xs = np.nonzero(shadow_mask & (arr[:, :, 3] > 0))
    if len(ys) == 0:
        return img
    for y, x in zip(ys, xs):
        c = (int(arr[y, x, 0]), int(arr[y, x, 1]), int(arr[y, x, 2]))
        sc = lut.get(c, c)
        arr[y, x, 0], arr[y, x, 1], arr[y, x, 2] = sc
    return Image.fromarray(arr, mode="RGBA")


FK_ROUNDS = [
    KIT_DIR / "rounds/fantasy-kingdom/style_r1.py",
    KIT_DIR / "rounds/fantasy-kingdom/style_r4.py",
    KIT_DIR / "rounds/fantasy-kingdom/style_r5.py",
    KIT_DIR / "rounds/fantasy-kingdom/style_r7.py",
    KIT_DIR / "rounds/fantasy-kingdom/style_r8.py",
]
BN_ROUNDS = [
    KIT_DIR / "rounds/beodeul-noble/style_r5.py",
    KIT_DIR / "rounds/beodeul-noble/style_r7.py",
]


def load_parts(theme: str, line: str):
    pal = dot.palette(theme)
    s = dot.seed(theme)
    by_id = {it["id"]: it for it in s["items"]}
    parts = {}

    rounds = FK_ROUNDS if theme == "fantasy-kingdom" else (BN_ROUNDS if theme == "beodeul-noble" else [])
    for rp in rounds:
        if not rp.exists():
            continue
        mod = load_mod(rp)
        for it_id, it in by_id.items():
            fn_name = f"cand_{it_id.replace('.', '_')}_{line}"
            fn = getattr(mod, fn_name, None)
            if fn is None:
                continue
            try:
                parts[it_id] = {"item": it, "img": to_pil(fn())}
            except NotImplementedError:
                pass

    if theme == "fantasy-kingdom":
        for iid, schema in p_castle.CASTLE_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(p_castle.CASTLE_BUILDERS[iid](pal))}
        for iid, schema in k_colossal.COLOSSAL_CATHEDRAL_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(k_colossal.COLOSSAL_CATHEDRAL_BUILDERS[iid](pal))}
        for iid, schema in k_open_fk.GRAND_OPENINGS_FK_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(k_open_fk.GRAND_OPENINGS_FK_BUILDERS[iid](pal))}
        for iid, entry in p_diverse.DIVERSE_ITEMS.items():
            if entry["theme"] == "fantasy-kingdom":
                parts[iid] = {"item": entry["schema"], "img": to_pil(p_diverse.DIVERSE_BUILDERS[iid](pal))}
    elif theme == "beodeul-noble":
        for iid, schema in p_noble.NOBLE_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(p_noble.NOBLE_BUILDERS[iid](pal))}
        for iid, schema in k_baroque.BAROQUE_RUIN_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(k_baroque.BAROQUE_RUIN_BUILDERS[iid](pal))}
        for iid, entry in p_diverse.DIVERSE_ITEMS.items():
            if entry["theme"] == "beodeul-noble":
                parts[iid] = {"item": entry["schema"], "img": to_pil(p_diverse.DIVERSE_BUILDERS[iid](pal))}
    elif theme == "desert-oasis":
        for iid, schema in k_desert.DESERT_OASIS_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(k_desert.DESERT_OASIS_BUILDERS[iid](pal))}
    elif theme == "northern-snow":
        for iid, schema in k_snow.NORTHERN_SNOW_ITEMS.items():
            parts[iid] = {"item": schema, "img": to_pil(k_snow.NORTHERN_SNOW_BUILDERS[iid](pal))}

    # Load biome multi-tile openings matching this theme
    for iid, entry in k_open_bio.GRAND_OPENINGS_BIOME_ITEMS.items():
        if entry["theme"] == theme:
            parts[iid] = {"item": entry["schema"], "img": to_pil(k_open_bio.GRAND_OPENINGS_BIOME_BUILDERS[iid](pal))}

    return parts, pal


def spec(num, hid, title, group, wall_tag, theme, line, masses, backdrop="grass"):
    return {
        "num": num, "id": hid, "title": title, "group": group, "tag": wall_tag,
        "theme": theme, "line": line, "backdrop": backdrop,
        "recipe": {"id": hid, "title": title, "use": "home", "masses": masses},
    }


def rs(mid, cols, x, depth, roof, walls, band=None, extras=None):
    m = {
        "id": mid, "kind": "ridge_side", "cols": cols, "storeys": len(walls),
        "x": x, "depth": depth, "roof": roof,
        "walls": [{"item": it, "letters": lt} for it, lt in walls],
    }
    if band:
        m["band"] = band
    if extras:
        m["extras"] = extras
    return m


def ch(x, y):
    return {"part": "extra.chimney", "at": [x, y], "on": "roof"}


def wex(part, x, y):
    return {"part": part, "at": [x, y], "on": "wall"}


# =============================================================================
# 64 DISTINCT ARCHITECTURAL BUILDINGS (8 GROUPS × 8 BUILDINGS)
# Includes 3x3, 3x2, and 2x2 monumental multi-tile doors & windows!
# =============================================================================
SPECS = [
    # -------------------------------------------------------------------------
    # GROUP 1: COLOSSAL — 초거대 성벽 · 대성문 · 대요새 (#01–#08 · fantasy-kingdom)
    # -------------------------------------------------------------------------
    spec(1, "01_mega_royal_great_wall", "01. 초거대 왕립 대성벽 · 3×3 대성문", "COLOSSAL", "21칸 이중 흉벽 대장벽 + 3×3 초대형 도개교 대성문",
         "fantasy-kingdom", "B", [
             rs("lwall", 4, 0, 2, "roof.castle.crenel", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
             rs("ltow", 4, 4, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
             rs("gate", 5, 8, 0, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.mega_gate", "L M D M R"),
             ], extras=[wex("extra.gate.colossal_3x3", 1, 4)]),
             rs("rtow", 4, 13, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
             rs("rwall", 4, 17, 2, "roof.castle.crenel", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
         ]),

    spec(2, "02_mega_imperial_citadel", "02. 초거대 제국 왕성 · 쌍첨탑", "COLOSSAL", "19칸 군기 대흉벽 + 청석 쌍첨탑 + 3×3 대성문",
         "fantasy-kingdom", "B", [
             rs("lbast", 4, 0, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
             rs("ltow", 2, 4, 0, "roof.spire", [
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
             rs("main", 7, 6, 0, "roof.hip", [
                 ("wall.castle.keep.upper", "L W M M M W R"),
                 ("wall.castle.mega_gate", "L W M D M W R"),
             ], extras=[wex("extra.gate.colossal_3x3", 2, 4)]),
             rs("rtow", 2, 13, 0, "roof.spire", [
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
             rs("rbast", 4, 15, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
         ]),

    spec(3, "03_mega_obsidian_great_wall", "03. 초거대 흑요 마왕성 대성벽", "COLOSSAL", "21칸 암흑 3층 쌍보루 + 3×2 흑요 철격자 대성문",
         "fantasy-kingdom", "B", [
             rs("lwall", 4, 0, 2, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian", "L W W R"),
             ]),
             rs("ltow", 4, 4, 1, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian", "L W W R"),
             ]),
             rs("gate", 5, 8, 0, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W M W R"),
                 ("wall.castle.obsidian", "L M D M R"),
             ], extras=[wex("extra.gate.obsidian_3x2", 1, 5)]),
             rs("rtow", 4, 13, 1, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian", "L W W R"),
             ]),
             rs("rwall", 4, 17, 2, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian", "L W W R"),
             ]),
         ]),

    spec(4, "04_mega_twin_tower_gatehouse", "04. 쌍탑 거석 3×3 성문 요새", "COLOSSAL", "13칸 대칭 3층 흉벽 쌍탑 + 3×3 거석 대성문",
         "fantasy-kingdom", "B", [
             rs("ltow", 4, 0, 1, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.keep", "L M D M R"),
             ], extras=[wex("extra.gate.colossal_3x3", 1, 4)]),
             rs("rtow", 4, 9, 1, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
         ]),

    spec(5, "05_mega_banner_fortress_wall", "05. 초거대 군기 7칸 성곽 관문", "COLOSSAL", "15칸 7칸 대성벽 + 3×3 도개교 대성문 + 군기 쌍망루",
         "fantasy-kingdom", "B", [
             rs("ltow", 4, 0, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("curtain", 7, 4, 0, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W M M M W R"),
                 ("wall.castle.mega_gate", "L W M D M W R"),
             ], extras=[wex("extra.gate.colossal_3x3", 2, 4)]),
             rs("rtow", 4, 11, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
         ]),

    spec(6, "06_mega_royal_citadel_spire", "06. 왕립 첨탑 회랑 성채", "COLOSSAL", "13칸 청석 첨탑 + 문장 회랑 본당 + 3×2 대성당 정문",
         "fantasy-kingdom", "B", [
             rs("tower", 2, 0, 0, "roof.spire", [
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
             rs("main", 7, 2, 0, "roof.hip", [
                 ("wall.castle.arcade", "L W M W M W R"),
                 ("wall.cathedral.rose", "L W M D M W R"),
             ], extras=[wex("extra.gate.cathedral_3x2", 2, 5)]),
             rs("bastion", 4, 9, 1, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
         ]),

    spec(7, "07_mega_obsidian_stronghold", "07. 흑요 암흑 3층 아성", "COLOSSAL", "9칸 암흑 본성 + 3×2 흑요 대성문 + 3층 망루보루",
         "fantasy-kingdom", "B", [
             rs("main", 5, 0, 0, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W M W R"),
                 ("wall.castle.obsidian", "L M D M R"),
             ], extras=[wex("extra.gate.obsidian_3x2", 1, 5)]),
             rs("keep", 4, 5, 1, "roof.castle.crenel.dark", [
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian.upper", "L W W R"),
                 ("wall.castle.obsidian", "L W W R"),
             ]),
         ]),

    spec(8, "08_mega_stepped_keep_citadel", "08. 초거대 3단 계단식 왕궁성", "COLOSSAL", "13칸 3층 중앙 대성채 + 3×3 대성문 + 3×2 장미창",
         "fantasy-kingdom", "B", [
             rs("lwing", 4, 0, 1, "roof.castle.crenel", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
             rs("keep", 5, 4, 0, "roof.castle.crenel.grand", [
                 ("wall.cathedral.rose.upper", "L M M M R"),
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.mega_gate", "L M D M R"),
             ], extras=[
                 wex("extra.win.cathedral_rose_3x2", 1, 3),
                 wex("extra.gate.colossal_3x3", 1, 6),
             ]),
             rs("rwing", 4, 9, 1, "roof.castle.crenel", [
                 ("wall.castle.buttress", "L W W R"),
                 ("wall.castle.mega_gate", "L W W R"),
             ]),
         ]),

    # -------------------------------------------------------------------------
    # GROUP 2: NOBLE — 진짜 귀족 대궁전 · 바로크 · 오페라 (#09–#16 · beodeul-noble)
    # -------------------------------------------------------------------------
    spec(9, "09_noble_versailles_5pavilion", "09. 초거대 베르사유 5동 대궁전", "NOBLE", "19칸 금장 돔 본궁 + 3×2 팔라디안 발코니창 + 3×2 대정문",
         "beodeul-noble", "A", [
             rs("llwing", 5, 0, 2, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L W M M R"),
             ]),
             rs("lwing", 6, 3, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble", "L W M M M R"),
                 ("wall.noble.rustic", "L W M M M R"),
             ]),
             rs("main", 7, 7, 0, "roof.noble.dome_gold", [
                 ("wall.noble.marble", "L W M M M W R"),
                 ("wall.noble.rustic", "L W M D M W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.palladian_3x2", 2, 3),
                 wex("extra.gate.palace_3x2", 2, 6),
             ]),
             rs("rwing", 6, 12, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble", "L M M M W R"),
                 ("wall.noble.rustic", "L M M M W R"),
             ]),
             rs("rrwing", 5, 16, 2, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L M M W R"),
             ]),
         ]),

    spec(10, "10_noble_baroque_crimson_palace", "10. 빈 바로크 적대리석 대궁전", "NOBLE", "15칸 적대리석 3동 대궁전 + 3×2 팔라디안창 + 3×2 대정문",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.crimson.ground", "L W M M M R"),
             ]),
             rs("main", 7, 4, 0, "roof.noble.dome_gold", [
                 ("wall.noble.crimson", "L W M M M W R"),
                 ("wall.noble.crimson.ground", "L W M D M W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.palladian_crimson_3x2", 2, 3),
                 wex("extra.gate.palace_crimson_3x2", 2, 6),
             ]),
             rs("rwing", 6, 9, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.crimson.ground", "L M M M W R"),
             ]),
         ]),

    spec(11, "11_noble_opera_gold_dome", "11. 왕립 금장 돔 오페라 대극장", "NOBLE", "13칸 금장 돔 + 3×2 팔라디안 3연창 + 3×2 베르사유 대정문",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L W M M M R"),
             ]),
             rs("main", 5, 4, 0, "roof.noble.dome_gold", [
                 ("wall.noble.marble", "L M M M R"),
                 ("wall.noble.rustic", "L M D M R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.palladian_3x2", 1, 3),
                 wex("extra.gate.palace_3x2", 1, 6),
             ]),
             rs("rwing", 6, 7, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L M M M W R"),
             ]),
         ]),

    spec(12, "12_noble_all_marble_chateau", "12. 백대리석 3동 왕실 샤토", "NOBLE", "13칸 전면 대리석 + 3×2 대정문 + 3×2 팔라디안 발코니창",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L W M M M R"),
             ]),
             rs("main", 5, 4, 0, "roof.noble.mansard_iron", [
                 ("wall.noble.marble", "L M M M R"),
                 ("wall.noble.marble.ground", "L M D M R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.palladian_3x2", 1, 3),
                 wex("extra.gate.palace_3x2", 1, 6),
             ]),
             rs("rwing", 6, 7, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L M M M W R"),
             ]),
         ]),

    spec(13, "13_noble_medici_grand_villa", "13. 메디치 대리석 르네상스 별궁", "NOBLE", "15칸 금장 돔·철제 망사드 + 3×2 대정문 + 대칭 대리석 윙",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L W M M M R"),
             ]),
             rs("main", 7, 4, 0, "roof.noble.dome_gold", [
                 ("wall.noble.marble", "L W M W M W R"),
                 ("wall.noble.rustic", "L W M D M W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.gate.palace_3x2", 2, 6),
             ]),
             rs("rwing", 6, 9, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L M M M W R"),
             ]),
         ]),

    spec(14, "14_noble_crimson_rustic_manor", "14. 적대리석·석조 귀족 관저", "NOBLE", "9칸 적대리석 2F + 3×2 팔라디안창 + 러스티케이션 1F",
         "beodeul-noble", "A", [
             rs("main", 5, 0, 0, "roof.noble.dome_gold", [
                 ("wall.noble.crimson", "L M M M R"),
                 ("wall.noble.rustic", "L W D W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.palladian_crimson_3x2", 1, 3),
             ]),
             rs("wing", 6, 3, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.crimson.ground", "L M M W W R"),
             ]),
         ]),

    spec(15, "15_noble_urban_palazzo", "15. 귀족 대리석 도심 팔라초", "NOBLE", "7칸 파리지앵 금장 망사드 + 쌍 2×2 살롱창 + 3×2 대정문",
         "beodeul-noble", "A", [
             rs("main", 7, 0, 0, "roof.noble.mansard_iron", [
                 ("wall.noble.marble", "L M M W M M R"),
                 ("wall.noble.rustic", "L W M D M W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.noble_double_2x2", 1, 3),
                 wex("extra.win.noble_double_2x2", 4, 3),
                 wex("extra.gate.palace_3x2", 2, 6),
             ]),
         ]),

    spec(16, "16_noble_crimson_terracotta_villa", "16. 바로크 적대리석 귀족 별장", "NOBLE", "11칸 금장 돔 + 쌍 2×2 적대리석 살롱창 + 대리석 갤러리",
         "beodeul-noble", "A", [
             rs("main", 7, 0, 0, "roof.noble.dome_gold", [
                 ("wall.noble.crimson", "L M M W M M R"),
                 ("wall.noble.crimson.ground", "L W M D M W R"),
             ], band="band.noble.balustrade", extras=[
                 wex("extra.win.noble_double_crimson_2x2", 1, 3),
                 wex("extra.win.noble_double_crimson_2x2", 4, 3),
                 wex("extra.gate.palace_crimson_3x2", 2, 6),
             ]),
             rs("wing", 6, 5, 1, "roof.noble.mansard_iron", [
                 ("wall.noble.marble.ground", "L M M W W R"),
             ]),
         ]),

    # -------------------------------------------------------------------------
    # GROUP 3: CATHEDRAL_ARCANE — 대성당 · 마법 아카데미 · 천문탑 (#17–#24 · FK)
    # -------------------------------------------------------------------------
    spec(17, "17_cathedral_grand_basilica", "17. 초거대 고딕 장미창 대성당", "CATHEDRAL_ARCANE", "21칸 대성당 쌍첨탑 + 3×2 초대형 장미창 + 3×2 대성당 3연 아치문",
         "fantasy-kingdom", "B", [
             rs("lwing", 6, 0, 1, "roof.hip", [
                 ("wall.cathedral.rose", "L W M M M R"),
             ]),
             rs("ltow", 2, 5, 0, "roof.spire", [
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.rose", "L R"),
             ]),
             rs("nave", 7, 7, 0, "roof.hip", [
                 ("wall.cathedral.rose.upper", "L W M M M W R"),
                 ("wall.cathedral.rose", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.cathedral_rose_3x2", 2, 3),
                 wex("extra.gate.cathedral_3x2", 2, 5),
             ]),
             rs("rtow", 2, 14, 0, "roof.spire", [
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.rose", "L R"),
             ]),
             rs("rwing", 6, 15, 1, "roof.hip", [
                 ("wall.cathedral.rose", "L M M M W R"),
             ]),
         ]),

    spec(18, "18_arcane_grand_academy", "18. 초거대 왕립 마법 아카데미", "CATHEDRAL_ARCANE", "21칸 쌍천문탑 + 3×2 천문 성좌창 + 3×2 마도 성소 대포털",
         "fantasy-kingdom", "B", [
             rs("lwing", 6, 0, 1, "roof.hip", [
                 ("wall.arcane.rune", "L W M M M R"),
             ]),
             rs("ltow", 2, 5, 0, "roof.spire", [
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.rune", "L R"),
             ]),
             rs("main", 7, 7, 0, "roof.hip", [
                 ("wall.arcane.rune.upper", "L W M M M W R"),
                 ("wall.arcane.rune", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.arcane_orrery_3x2", 2, 3),
                 wex("extra.gate.arcane_3x2", 2, 5),
             ]),
             rs("rtow", 2, 14, 0, "roof.spire", [
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.rune", "L R"),
             ]),
             rs("rwing", 6, 15, 1, "roof.hip", [
                 ("wall.arcane.rune", "L M M M W R"),
             ]),
         ]),

    spec(19, "19_arcane_observatory_citadel", "19. 대마법사 천문 룬 성채", "CATHEDRAL_ARCANE", "13칸 3층 룬 쌍보루 + 3×2 천문 성좌창 + 3×2 마도 성소 대포털",
         "fantasy-kingdom", "B", [
             rs("ltow", 4, 0, 1, "roof.castle.crenel.dark", [
                 ("wall.arcane.rune.upper", "L W W R"),
                 ("wall.arcane.rune.upper", "L W W R"),
                 ("wall.arcane.rune", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.castle.crenel.dark", [
                 ("wall.arcane.rune.upper", "L M M M R"),
                 ("wall.arcane.rune", "L M D M R"),
             ], extras=[
                 wex("extra.win.arcane_orrery_3x2", 1, 3),
                 wex("extra.gate.arcane_3x2", 1, 5),
             ]),
             rs("rtow", 4, 9, 1, "roof.castle.crenel.dark", [
                 ("wall.arcane.rune.upper", "L W W R"),
                 ("wall.arcane.rune.upper", "L W W R"),
                 ("wall.arcane.rune", "L W W R"),
             ]),
         ]),

    spec(20, "20_cathedral_fortress_abbey", "20. 성채 대성당 · 종탑 요새", "CATHEDRAL_ARCANE", "13칸 3×2 장미창 대성당 + 군기 대흉벽 + 대성당 종탑",
         "fantasy-kingdom", "B", [
             rs("bastion", 4, 0, 1, "roof.castle.crenel.grand", [
                 ("wall.cathedral.rose", "L W W R"),
             ]),
             rs("main", 7, 4, 0, "roof.hip", [
                 ("wall.cathedral.rose.upper", "L W M M M W R"),
                 ("wall.cathedral.rose", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.cathedral_rose_3x2", 2, 3),
                 wex("extra.gate.cathedral_3x2", 2, 5),
             ]),
             rs("tower", 2, 11, 0, "roof.spire", [
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.tower", "L R"),
                 ("wall.cathedral.rose", "L R"),
             ]),
         ]),

    spec(21, "21_arcane_rune_library", "21. 청석 룬 마도 대도서관", "CATHEDRAL_ARCANE", "11칸 3×2 천문 성좌창 + 3×2 마도 포털 + 1층 마도 서고 윙",
         "fantasy-kingdom", "B", [
             rs("main", 7, 0, 0, "roof.hip", [
                 ("wall.arcane.rune.upper", "L W M M M W R"),
                 ("wall.arcane.rune", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.arcane_orrery_3x2", 2, 3),
                 wex("extra.gate.arcane_3x2", 2, 5),
             ]),
             rs("wing", 6, 5, 1, "roof.hip", [
                 ("wall.arcane.rune", "L M M M W R"),
             ]),
         ]),

    spec(22, "22_cathedral_cloister_chapel", "22. 고딕 장미창 수도원 성당", "CATHEDRAL_ARCANE", "11칸 3×2 장미창 + 3×2 성당문 + 회랑 예배당",
         "fantasy-kingdom", "B", [
             rs("main", 7, 0, 0, "roof.hip", [
                 ("wall.cathedral.rose.upper", "L W M M M W R"),
                 ("wall.cathedral.rose", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.cathedral_rose_3x2", 2, 3),
                 wex("extra.gate.cathedral_3x2", 2, 5),
             ]),
             rs("wing", 6, 5, 1, "roof.hip", [
                 ("wall.cathedral.rose", "L M M M W R"),
             ]),
         ]),

    spec(23, "23_arcane_spire_keep", "23. 마법 길드 천문 첨탑관", "CATHEDRAL_ARCANE", "9칸 3×2 천문 성좌창 본관 + 3층 청석 천문 첨탑",
         "fantasy-kingdom", "B", [
             rs("main", 7, 0, 0, "roof.hip", [
                 ("wall.arcane.rune.upper", "L W M M M W R"),
                 ("wall.arcane.rune", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.arcane_orrery_3x2", 2, 3),
                 wex("extra.gate.arcane_3x2", 2, 5),
             ]),
             rs("tower", 2, 7, 0, "roof.spire", [
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.tower", "L R"),
                 ("wall.arcane.rune", "L R"),
             ]),
         ]),

    spec(24, "24_cathedral_cloister_hall", "24. 성채 문장 회랑 대성당", "CATHEDRAL_ARCANE", "13칸 흉벽 서측 보루 + 문장 회랑 본당 + 고딕 첨탑",
         "fantasy-kingdom", "B", [
             rs("bastion", 4, 0, 1, "roof.castle.crenel", [
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("main", 7, 4, 0, "roof.hip", [
                 ("wall.castle.arcade", "L W M W M W R"),
                 ("wall.castle.keep", "L W M D M W R"),
             ]),
             rs("tower", 2, 11, 0, "roof.spire", [
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.tower", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
         ]),

    # -------------------------------------------------------------------------
    # GROUP 4: BRICK_TUDOR — 붉은 벽돌 · 흑목 튜더 상업·길드 대건축 (#25–#32 · FK)
    # -------------------------------------------------------------------------
    spec(25, "25_brick_hanseatic_exchange", "25. 초거대 한자 벽돌 대교역소", "BRICK_TUDOR", "20칸 쌍시계탑 + 2×2 오리엘창 + 2×2 마차 아치문 + 벽돌 3동",
         "fantasy-kingdom", "B", [
             rs("lwing", 6, 0, 1, "roof.hip", [
                 ("wall.brick.red", "L W M M M R"),
             ]),
             rs("ltow", 2, 5, 0, "roof.spire", [
                 ("wall.brick.clock", "L R"),
                 ("wall.brick.red.upper", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
             rs("main", 6, 7, 0, "roof.hip", [
                 ("wall.brick.red.upper", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], band="band.trim", extras=[
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 6),
             ]),
             rs("rtow", 2, 13, 0, "roof.spire", [
                 ("wall.brick.clock", "L R"),
                 ("wall.brick.red.upper", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
             rs("rwing", 6, 14, 1, "roof.hip", [
                 ("wall.brick.red", "L M M M W R"),
             ]),
         ]),

    spec(26, "26_tudor_grand_lord_manor", "26. 대칭 3동 백회 흑목 영주관", "BRICK_TUDOR", "14칸 흑목 튜더 2×2 오리엘창 + 2×2 아치 마차문",
         "fantasy-kingdom", "A", [
             rs("lwing", 6, 0, 1, "roof.hip", [
                 ("wall.castle.keep", "L W M M M R"),
             ]),
             rs("main", 6, 4, 0, "roof.hip", [
                 ("wall.tudor.dark", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 5),
             ]),
             rs("rwing", 6, 8, 1, "roof.hip", [
                 ("wall.castle.keep", "L M M M W R"),
             ]),
         ]),

    spec(27, "27_brick_clocktower_townhall", "27. 벽돌·석조 시계탑 공회당", "BRICK_TUDOR", "8칸 2×2 오리엘창 + 2×2 마차문 + 금장 시계탑",
         "fantasy-kingdom", "B", [
             rs("main", 6, 0, 0, "roof.hip", [
                 ("wall.brick.red.upper", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], band="band.trim", extras=[
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 6),
             ]),
             rs("tower", 2, 6, 0, "roof.spire", [
                 ("wall.brick.clock", "L R"),
                 ("wall.brick.red.upper", "L R"),
                 ("wall.castle.keep", "L R"),
             ]),
         ]),

    spec(28, "28_tudor_brick_coaching_inn", "28. 대칭 3동 튜더·벽돌 대여관", "BRICK_TUDOR", "14칸 흑목 튜더 2×2 오리엘창 + 2×2 여관 마차 대문",
         "fantasy-kingdom", "C", [
             rs("lwing", 6, 0, 1, "roof.hip.low", [
                 ("wall.brick.red", "L W M M M R"),
             ]),
             rs("main", 6, 4, 0, "roof.hip", [
                 ("wall.tudor.dark", "L W M M W R"),
                 ("wall.brick.red", "L W M D W R"),
             ], extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 5),
             ]),
             rs("rwing", 6, 8, 1, "roof.hip.low", [
                 ("wall.brick.red", "L M M M W R"),
             ]),
         ]),

    spec(29, "29_brick_royal_mint_bank", "29. 붉은 벽돌 왕립 은행·조폐국", "BRICK_TUDOR", "10칸 2×2 오리엘창 + 2×2 은행 아치문 + 벽돌 별관",
         "fantasy-kingdom", "B", [
             rs("main", 6, 0, 0, "roof.hip", [
                 ("wall.brick.red.upper", "L W M M W R"),
                 ("wall.brick.red", "L W M D W R"),
             ], band="band.trim", extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 6),
             ]),
             rs("wing", 6, 4, 1, "roof.hip", [
                 ("wall.brick.red", "L M M M W R"),
             ]),
         ]),

    spec(30, "30_brick_guild_exchange", "30. 붉은 벽돌 상인 길드관", "BRICK_TUDOR", "6칸 붉은 벽돌 + 2×2 마차 아치문 + 청석 지붕",
         "fantasy-kingdom", "B", [
             rs("main", 6, 0, 0, "roof.hip", [
                 ("wall.brick.red.upper", "L W M M W R"),
                 ("wall.brick.red", "L W M D W R"),
             ], band="band.trim", extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.gate.guild_arch_2x2", 2, 6),
             ]),
         ]),

    spec(31, "31_tudor_manor_house", "31. 백회 흑목 튜더 장원", "BRICK_TUDOR", "10칸 흑목 튜더 2×2 오리엘창 + 2×2 마차문 + 석조 별채",
         "fantasy-kingdom", "A", [
             rs("main", 6, 0, 0, "roof.hip", [
                 ("wall.tudor.dark", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 5),
             ]),
             rs("wing", 6, 4, 1, "roof.hip", [
                 ("wall.castle.keep", "L M M M W R"),
             ]),
         ]),

    spec(32, "32_tudor_brick_inn", "32. 튜더·벽돌 복합 여관", "BRICK_TUDOR", "10칸 흑목 튜더 2F + 붉은 벽돌 2×2 마차문 + 너와 별채",
         "fantasy-kingdom", "C", [
             rs("main", 6, 0, 0, "roof.hip", [
                 ("wall.tudor.dark", "L W M M W R"),
                 ("wall.brick.red", "L W M D W R"),
             ], extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.gate.guild_arch_2x2", 2, 5),
             ]),
             rs("wing", 6, 4, 1, "roof.hip.low", [
                 ("wall.brick.red", "L M M M W R"),
             ]),
         ]),

    # -------------------------------------------------------------------------
    # GROUP 5: DESERT — 사막 · 오아시스 사암 대성벽 · 술탄 궁전 (#33–#40 · desert-oasis)
    # -------------------------------------------------------------------------
    spec(33, "33_desert_colossal_great_wall", "33. 초거대 사막 사암 대성벽", "DESERT", "21칸 사암 대장벽 + 3층 쌍보루 + 3×2 술탄 모자이크 대성문",
         "desert-oasis", "A", [
             rs("lwall", 4, 0, 2, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah", "L W W R"),
             ]),
             rs("ltow", 4, 4, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone", "L W W R"),
             ]),
             rs("gate", 5, 8, 0, "roof.desert.crenel", [
                 ("wall.desert.sandstone.upper", "L M M M R"),
                 ("wall.desert.sandstone", "L M D M R"),
             ], extras=[
                 wex("extra.win.desert_mashrabiya_3x2", 1, 3),
                 wex("extra.gate.desert_3x2", 1, 5),
             ]),
             rs("rtow", 4, 13, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone", "L W W R"),
             ]),
             rs("rwall", 4, 17, 2, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(34, "34_desert_sultan_grand_palace", "34. 초거대 술탄 터키석 돔 대궁전", "DESERT", "15칸 터키석 주돔 + 평지붕 흉벽 익랑 + 3×2 마슈라비야 · 술탄 대성문",
         "desert-oasis", "A", [
             rs("lwing", 4, 0, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone", "L W W R"),
             ]),
             rs("main", 7, 4, 0, "roof.desert.dome", [
                 ("wall.desert.sandstone.upper", "L W M M M W R"),
                 ("wall.desert.sandstone", "L W M D M W R"),
             ], extras=[
                 wex("extra.win.desert_mashrabiya_3x2", 2, 3),
                 wex("extra.gate.desert_3x2", 2, 5),
             ]),
             rs("rwing", 4, 11, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(35, "35_desert_kasbah_twin_citadel", "35. 사막 카스바 쌍탑 요새", "DESERT", "13칸 3층 흙벽돌 카스바 쌍탑 + 3×2 사암 대성문",
         "desert-oasis", "A", [
             rs("ltow", 4, 0, 1, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W M W R"),
                 ("wall.desert.sandstone", "L M D M R"),
             ], extras=[wex("extra.gate.desert_3x2", 1, 5)]),
             rs("rtow", 4, 9, 1, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah.upper", "L W W R"),
                 ("wall.desert.kasbah", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(36, "36_desert_grand_oasis_bazaar", "36. 오아시스 대바자르 차양 시장", "DESERT", "13칸 백회·붉은 차양 시장 + 3×2 마슈라비야 2F",
         "desert-oasis", "A", [
             rs("lwing", 4, 0, 1, "roof.desert.crenel", [
                 ("wall.desert.bazaar", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.desert.dome", [
                 ("wall.desert.sandstone.upper", "L M M M R"),
                 ("wall.desert.bazaar", "L W D W R"),
             ], extras=[wex("extra.win.desert_mashrabiya_3x2", 1, 3)]),
             rs("rwing", 4, 9, 1, "roof.desert.crenel", [
                 ("wall.desert.bazaar", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(37, "37_desert_caravanserai_fort", "37. 사막 대상단 카라반세라이 요새", "DESERT", "13칸 터키석 돔 중앙관 + 3×2 대상단 대성문 + 카스바 윙",
         "desert-oasis", "A", [
             rs("lwing", 4, 0, 1, "roof.desert.crenel", [
                 ("wall.desert.kasbah", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.desert.dome", [
                 ("wall.desert.kasbah.upper", "L W M W R"),
                 ("wall.desert.sandstone", "L M D M R"),
             ], extras=[wex("extra.gate.desert_3x2", 1, 5)]),
             rs("rwing", 4, 9, 1, "roof.desert.crenel", [
                 ("wall.desert.kasbah", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(38, "38_desert_sandstone_temple", "38. 사암 터키석 돔 대신전", "DESERT", "9칸 터키석 주돔 + 3×2 마슈라비야창 + 3×2 신전 대문 + 테라스 회랑",
         "desert-oasis", "A", [
             rs("main", 5, 0, 0, "roof.desert.dome", [
                 ("wall.desert.sandstone.upper", "L M M M R"),
                 ("wall.desert.sandstone", "L M D M R"),
             ], extras=[
                 wex("extra.win.desert_mashrabiya_3x2", 1, 3),
                 wex("extra.gate.desert_3x2", 1, 5),
             ]),
             rs("wing", 4, 5, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(39, "39_desert_bazaar_merchant_house", "39. 오아시스 백회 차양 상인 저택", "DESERT", "9칸 사암 3×2 마슈라비야창 + 백회 붉은차양 1F + 별관",
         "desert-oasis", "A", [
             rs("main", 5, 0, 0, "roof.desert.dome", [
                 ("wall.desert.sandstone.upper", "L M M M R"),
                 ("wall.desert.bazaar", "L W D W R"),
             ], extras=[wex("extra.win.desert_mashrabiya_3x2", 1, 3)]),
             rs("wing", 4, 5, 1, "roof.desert.crenel", [
                 ("wall.desert.bazaar", "L W W R"),
             ]),
         ], backdrop="sand"),

    spec(40, "40_desert_oasis_watchkeep", "40. 사암 오아시스 3층 감시 성채", "DESERT", "9칸 3층 사암 감시탑 + 3×2 술탄 성문 + 카스바 본성",
         "desert-oasis", "A", [
             rs("main", 5, 0, 0, "roof.desert.crenel", [
                 ("wall.desert.kasbah.upper", "L W M W R"),
                 ("wall.desert.sandstone", "L M D M R"),
             ], extras=[wex("extra.gate.desert_3x2", 1, 5)]),
             rs("keep", 4, 5, 1, "roof.desert.crenel", [
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone.upper", "L W W R"),
                 ("wall.desert.sandstone", "L W W R"),
             ]),
         ], backdrop="sand"),

    # -------------------------------------------------------------------------
    # GROUP 6: SNOW — 북방 설원 대성벽 · 바이킹 목조궁 · 분홍벽돌 (#41–#48 · northern-snow)
    # -------------------------------------------------------------------------
    spec(41, "41_snow_colossal_great_fortress", "41. 초거대 북방 설원 대성벽 요새", "SNOW", "21칸 눈 덮인 화강암 대장벽 + 3×2 파노라마 난로창 · 빙설 대성문",
         "northern-snow", "A", [
             rs("lwall", 4, 0, 2, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
             rs("ltow", 4, 4, 1, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
             rs("gate", 5, 8, 0, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L M M M R"),
                 ("wall.snow.fortress", "L M D M R"),
             ], extras=[
                 wex("extra.win.snow_hearth_3x2", 1, 3),
                 wex("extra.gate.snow_3x2", 1, 5),
             ]),
             rs("rtow", 4, 13, 1, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
             rs("rwall", 4, 17, 2, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
         ], backdrop="snow"),

    spec(42, "42_snow_nordic_grand_mead_hall", "42. 북방 바이킹 3동 대연회 목조궁", "SNOW", "15칸 눈 슬레이트 + 바이킹 송목 2F + 화강암 3×2 북방 대문",
         "northern-snow", "A", [
             rs("lwing", 6, 0, 1, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall", "L W M M M R"),
             ]),
             rs("main", 7, 4, 0, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall.upper", "L W M W M W R"),
                 ("wall.snow.fortress", "L W M D M W R"),
             ], extras=[
                 wex("extra.gate.snow_3x2", 2, 5),
             ]),
             rs("rwing", 6, 9, 1, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall", "L M M M W R"),
             ]),
         ], backdrop="snow"),

    spec(43, "43_snow_frost_twin_gatehouse", "43. 빙설 화강암 쌍탑 대성문", "SNOW", "13칸 눈 얹힌 3층 화강암 쌍탑 + 3×2 고드름 대성문",
         "northern-snow", "A", [
             rs("ltow", 4, 0, 1, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W M W R"),
                 ("wall.snow.fortress", "L M D M R"),
             ], extras=[wex("extra.gate.snow_3x2", 1, 5)]),
             rs("rtow", 4, 9, 1, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
         ], backdrop="snow"),

    spec(44, "44_snow_rose_brick_manor", "44. 설원 분홍벽돌 영주 대저택", "SNOW", "13칸 분홍벽돌 대칭 3동 + 눈 슬레이트 지붕",
         "northern-snow", "A", [
             rs("lwing", 6, 0, 1, "roof.snow.steep_hip", [
                 ("wall.snow.brick", "L W M M M R"),
             ]),
             rs("main", 5, 4, 0, "roof.snow.steep_hip", [
                 ("wall.snow.brick.upper", "L W M W R"),
                 ("wall.snow.brick", "L W D W R"),
             ]),
             rs("rwing", 6, 7, 1, "roof.snow.steep_hip", [
                 ("wall.snow.brick", "L M M M W R"),
             ]),
         ], backdrop="snow"),

    spec(45, "45_snow_alpine_garrison_keep", "45. 설산 화강암 빙설 요새 병영", "SNOW", "9칸 화강암 3×2 파노라마 난로창 + 3×2 빙설 성문 + 눈 흉벽 보루",
         "northern-snow", "A", [
             rs("main", 5, 0, 0, "roof.snow.steep_hip", [
                 ("wall.snow.fortress.upper", "L M M M R"),
                 ("wall.snow.fortress", "L M D M R"),
             ], extras=[
                 wex("extra.win.snow_hearth_3x2", 1, 3),
                 wex("extra.gate.snow_3x2", 1, 5),
             ]),
             rs("bastion", 4, 5, 1, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W W R"),
                 ("wall.snow.fortress", "L W W R"),
             ]),
         ], backdrop="snow"),

    spec(46, "46_snow_brick_fortress_guild", "46. 설원 벽돌·석조 북방 길드관", "SNOW", "9칸 분홍벽돌 2F + 화강암 3×2 빙설 대문 + 눈 덮인 별채",
         "northern-snow", "A", [
             rs("main", 5, 0, 0, "roof.snow.steep_hip", [
                 ("wall.snow.brick.upper", "L W M W R"),
                 ("wall.snow.fortress", "L M D M R"),
             ], extras=[wex("extra.gate.snow_3x2", 1, 5)]),
             rs("wing", 6, 3, 1, "roof.snow.steep_hip", [
                 ("wall.snow.brick", "L M M M W R"),
             ]),
         ], backdrop="snow"),

    spec(47, "47_snow_border_watchtower", "47. 설원 3층 빙설 방어 감시탑", "SNOW", "9칸 3층 화강암 눈 흉벽 감시탑 + 송목 수비대실",
         "northern-snow", "A", [
             rs("tower", 5, 0, 0, "roof.snow.crenel", [
                 ("wall.snow.fortress.upper", "L W M W R"),
                 ("wall.snow.fortress.upper", "L W M W R"),
                 ("wall.snow.fortress", "L W D W R"),
             ]),
             rs("guard", 5, 4, 1, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall", "L M W W R"),
             ]),
         ], backdrop="snow"),

    spec(48, "48_snow_alpine_timber_lodge", "48. 북방 설원 온천 목조 별장", "SNOW", "9칸 바이킹 송목 본관 + 눈 슬레이트 지붕 + 별채",
         "northern-snow", "A", [
             rs("main", 5, 0, 0, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall.upper", "L W M W R"),
                 ("wall.snow.timber_hall", "L W D W R"),
             ]),
             rs("wing", 6, 3, 1, "roof.snow.steep_hip", [
                 ("wall.snow.timber_hall", "L M M M W R"),
             ]),
         ], backdrop="snow"),

    # -------------------------------------------------------------------------
    # GROUP 7: GARRISON — 국경 목석 요새 · 수비대 병영 · 감시탑 (#49–#56 · FK)
    # -------------------------------------------------------------------------
    spec(49, "49_garrison_colossal_border_fort", "49. 초거대 국경 목석 대요새", "GARRISON", "19칸 석조 흉벽 쌍망루 + 3×3 대성문 + 외성 목석 병영",
         "fantasy-kingdom", "C", [
             rs("lwall", 4, 0, 2, "roof.hip.low", [
                 ("wall.timber.fort", "L W M R"),
             ]),
             rs("ltow", 4, 3, 1, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("gate", 5, 7, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.mega_gate", "L M D M R"),
             ], extras=[wex("extra.gate.colossal_3x3", 1, 4)]),
             rs("rtow", 4, 12, 1, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("rwall", 4, 15, 2, "roof.hip.low", [
                 ("wall.timber.fort", "L M W R"),
             ]),
         ]),

    spec(50, "50_garrison_twin_hoard_gate", "50. 목재 호딩 쌍망루 성문", "GARRISON", "17칸 목재 호딩 너와지붕 쌍망루 + 3×3 도개교 대성문",
         "fantasy-kingdom", "C", [
             rs("ltow", 6, 0, 1, "roof.hip", [
                 ("wall.timber.hoard", "L W M M W R"),
                 ("wall.castle.keep", "L W M M W R"),
             ]),
             rs("main", 5, 6, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.keep", "L M D M R"),
             ], extras=[wex("extra.gate.colossal_3x3", 1, 4)]),
             rs("rtow", 6, 11, 1, "roof.hip", [
                 ("wall.timber.hoard", "L W M M W R"),
                 ("wall.castle.keep", "L W M M W R"),
             ]),
         ]),

    spec(51, "51_garrison_grand_barracks", "51. 수비대 대병영 · 무기고 요새", "GARRISON", "15칸 석조 군기 쌍보루 + 3×3 무기고 대성문 + 너와 대병영",
         "fantasy-kingdom", "C", [
             rs("lbast", 4, 0, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
             rs("main", 7, 4, 0, "roof.hip", [
                 ("wall.castle.keep.upper", "L W M M M W R"),
                 ("wall.castle.mega_gate", "L W M D M W R"),
             ], extras=[wex("extra.gate.colossal_3x3", 2, 4)]),
             rs("rbast", 4, 11, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
         ]),

    spec(52, "52_garrison_command_hq", "52. 목석 요새 사령부 본관", "GARRISON", "14칸 너와 본관 + 2×2 오리엘창 + 2×2 마차문 + 수비대 윙",
         "fantasy-kingdom", "C", [
             rs("lwing", 6, 0, 1, "roof.hip.low", [
                 ("wall.timber.fort", "L W M M M R"),
             ]),
             rs("main", 6, 4, 0, "roof.hip", [
                 ("wall.timber.hoard", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], extras=[
                 ch(1, 1),
                 ch(4, 1),
                 wex("extra.win.guild_bay_2x2", 2, 3),
                 wex("extra.gate.guild_arch_2x2", 2, 5),
             ]),
             rs("rwing", 6, 8, 1, "roof.hip.low", [
                 ("wall.timber.fort", "L M M M W R"),
             ]),
         ]),

    spec(53, "53_garrison_barrack_bastion", "53. 국경 목석 요새 병영", "GARRISON", "12칸 석조 흉벽 병영 + 2×2 아치문 + 목재 호딩 너와 본관",
         "fantasy-kingdom", "C", [
             rs("main", 6, 0, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], extras=[wex("extra.gate.guild_arch_2x2", 2, 5)]),
             rs("bastion", 6, 6, 1, "roof.hip", [
                 ("wall.timber.hoard", "L W M M W R"),
                 ("wall.castle.keep", "L W M M W R"),
             ]),
         ]),

    spec(54, "54_garrison_border_watchtower", "54. 국경 3층 방어 감시탑", "GARRISON", "9칸 3층 석조 흉벽 감시탑 + 목석 수비대실",
         "fantasy-kingdom", "C", [
             rs("tower", 5, 0, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W M W R"),
                 ("wall.castle.keep.upper", "L W M W R"),
                 ("wall.castle.keep", "L W D W R"),
             ]),
             rs("guard", 5, 4, 1, "roof.hip.low", [
                 ("wall.timber.fort", "L M W W R"),
             ]),
         ]),

    spec(55, "55_garrison_checkpoint_keep", "55. 국경 관문 군기 검문소", "GARRISON", "9칸 3×3 검문 대성문 + 3층 석조 군기 흉벽 감시탑",
         "fantasy-kingdom", "C", [
             rs("main", 5, 0, 0, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L M M M R"),
                 ("wall.castle.mega_gate", "L M D M R"),
             ], extras=[wex("extra.gate.colossal_3x3", 1, 4)]),
             rs("keep", 4, 5, 1, "roof.castle.crenel.grand", [
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep.upper", "L W W R"),
                 ("wall.castle.keep", "L W W R"),
             ]),
         ]),

    spec(56, "56_garrison_outer_bailey", "56. 성곽 외성 수비 망루", "GARRISON", "12칸 석조 흉벽 외성관 + 2×2 마차문 + 붉은 기와 호딩 본관",
         "fantasy-kingdom", "A", [
             rs("main", 6, 0, 0, "roof.castle.crenel", [
                 ("wall.castle.keep.upper", "L W M M W R"),
                 ("wall.castle.keep", "L W M D W R"),
             ], extras=[wex("extra.gate.guild_arch_2x2", 2, 5)]),
             rs("bastion", 6, 6, 1, "roof.hip", [
                 ("wall.timber.hoard", "L W M M W R"),
                 ("wall.castle.keep", "L W M M W R"),
             ]),
         ]),

    # -------------------------------------------------------------------------
    # GROUP 8: RUIN — 고대 이끼 유적 · 대열주 신전 · 폐허 성채 (#57–#64 · beodeul-noble)
    # -------------------------------------------------------------------------
    spec(57, "57_ruin_colossal_mossy_wall", "57. 초거대 고대 이끼 대성벽 유적", "RUIN", "21칸 이끼 흉벽 대장벽 + 3층 폐허 쌍보루 + 3×2 신전 대성문",
         "beodeul-noble", "A", [
             rs("lwall", 4, 0, 2, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
             rs("ltow", 4, 4, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
             rs("gate", 5, 8, 0, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W M W R"),
                 ("wall.ruin.mossy", "L M D M R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 1, 5)]),
             rs("rtow", 4, 13, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
             rs("rwall", 4, 17, 2, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
         ]),

    spec(58, "58_ruin_forgotten_grand_temple", "58. 잊혀진 대열주 이끼 대신전", "RUIN", "15칸 고대 도리아 대열주 3동 + 3×2 거석 신전 대성소문",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar", "L W M M M R"),
             ]),
             rs("main", 7, 4, 0, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar.upper", "L W M W M W R"),
                 ("wall.ruin.pillar", "L W M D M W R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 2, 5)]),
             rs("rwing", 6, 9, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar", "L M M M W R"),
             ]),
         ]),

    spec(59, "59_ruin_mossy_twin_gate", "59. 이끼 덮인 폐허 쌍탑 성문", "RUIN", "13칸 이끼 흉벽 3층 쌍탑 + 3×2 고대 신전 대성문",
         "beodeul-noble", "A", [
             rs("ltow", 4, 0, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
             rs("main", 5, 4, 0, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W M W R"),
                 ("wall.ruin.mossy", "L M D M R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 1, 5)]),
             rs("rtow", 4, 9, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
         ]),

    spec(60, "60_ruin_overgrown_abbey", "60. 고대 이끼 3동 대수도원", "RUIN", "13칸 좌우 대칭 이끼 수도원 + 3×2 고대 성소 대문",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.mossy", "L W M M M R"),
             ]),
             rs("main", 5, 4, 0, "roof.ruin.mossy_hip", [
                 ("wall.ruin.mossy.upper", "L W M W R"),
                 ("wall.ruin.mossy", "L M D M R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 1, 5)]),
             rs("rwing", 6, 7, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.mossy", "L M M M W R"),
             ]),
         ]),

    spec(61, "61_ruin_pillar_sanctum", "61. 숲의 대열주 고대 성소", "RUIN", "7칸 완전 대칭 도리아 대열주 2층 성소 + 3×2 거석 신전 대문",
         "beodeul-noble", "A", [
             rs("main", 7, 0, 0, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar.upper", "L W M W M W R"),
                 ("wall.ruin.pillar", "L W M D M W R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 2, 5)]),
         ]),

    spec(62, "62_ruin_mossy_sanctum", "62. 고대 이끼 석조 신전", "RUIN", "9칸 이끼 흉벽 본당 + 3층 이끼 석조 종탑",
         "beodeul-noble", "A", [
             rs("main", 5, 0, 0, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W W R"),
                 ("wall.ruin.mossy", "L W D W R"),
             ]),
             rs("tower", 4, 5, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
         ]),

    spec(63, "63_ruin_forest_watchkeep", "63. 숲속 고대 유적 3층 감시탑", "RUIN", "9칸 3×2 폐허 신전문 + 3층 대열주·이끼 감시탑",
         "beodeul-noble", "A", [
             rs("main", 5, 0, 0, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W M W R"),
                 ("wall.ruin.mossy", "L M D M R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 1, 5)]),
             rs("keep", 4, 5, 1, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.pillar.upper", "L W W R"),
                 ("wall.ruin.mossy.upper", "L W W R"),
                 ("wall.ruin.mossy", "L W W R"),
             ]),
         ]),

    spec(64, "64_ruin_sunken_temple_gate", "64. 잊혀진 숲의 신전 관문", "RUIN", "13칸 이끼 흉벽 관문 + 3×2 대성소문 + 좌우 대열주 익랑",
         "beodeul-noble", "A", [
             rs("lwing", 6, 0, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar", "L W M M M R"),
             ]),
             rs("main", 5, 4, 0, "roof.ruin.crenel_mossy", [
                 ("wall.ruin.mossy.upper", "L W M W R"),
                 ("wall.ruin.mossy", "L M D M R"),
             ], extras=[wex("extra.gate.ruin_temple_3x2", 1, 5)]),
             rs("rwing", 6, 7, 1, "roof.ruin.mossy_hip", [
                 ("wall.ruin.pillar", "L M M M W R"),
             ]),
         ]),
]


BACKDROPS = {
    "grass": ((96, 140, 64, 255), (108, 152, 72, 255)),
    "sand": ((196, 160, 104, 255), (210, 174, 118, 255)),
    "snow": ((196, 214, 232, 255), (212, 228, 244, 255)),
}


def mount_backdrop(img: Image.Image, kind="grass", pad=8):
    c0, c1 = BACKDROPS.get(kind, BACKDROPS["grass"])
    w, h = img.size
    bg = Image.new("RGBA", (w + pad * 2, h + pad * 2), c0)
    d = ImageDraw.Draw(bg)
    for y in range(0, bg.height, 8):
        for x in range(0, bg.width, 8):
            if ((x // 8) + (y // 8)) % 2 == 0:
                d.rectangle([x, y, x + 7, y + 7], fill=c1)
    bg.alpha_composite(img, (pad, pad))
    return bg


def check_pixels(img: Image.Image, pal):
    arr = np.array(img.convert("RGBA"))
    a = arr[:, :, 3]
    semi = int(((a > 0) & (a < 255)).sum())
    op = arr[a == 255][:, :3]
    blk = int(((op[:, 0] == 0) & (op[:, 1] == 0) & (op[:, 2] == 0)).sum())
    allowed = set(pal_rgbs(pal))
    off_pal = sum(1 for r, g, b in op if (int(r), int(g), int(b)) not in allowed)
    h, w = a.shape
    trans = a == 0
    vis = np.zeros_like(trans)
    stack = []
    for x in range(w):
        if trans[0, x]: stack.append((0, x))
        if trans[h - 1, x]: stack.append((h - 1, x))
    for y in range(h):
        if trans[y, 0]: stack.append((y, 0))
        if trans[y, w - 1]: stack.append((y, w - 1))
    while stack:
        cy, cx = stack.pop()
        if vis[cy, cx]:
            continue
        vis[cy, cx] = True
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = cy + dy, cx + dx
            if 0 <= ny < h and 0 <= nx < w and trans[ny, nx] and not vis[ny, nx]:
                stack.append((ny, nx))
    holes = int((trans & ~vis).sum())
    return semi, blk, off_pal, holes


def save_grid_sheet(items: list[tuple[dict, Image.Image]], cols: int, out_path: Path, scale: int = 2):
    scaled = [(sp, im.resize((im.width * scale, im.height * scale), Image.NEAREST)) for sp, im in items]
    rows = (len(scaled) + cols - 1) // cols
    cell_w = max(im.width for _, im in scaled) + 20
    cell_h = max(im.height for _, im in scaled) + 38
    sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (22, 25, 32, 255))
    dr = ImageDraw.Draw(sheet)
    for idx, (sp, im) in enumerate(scaled):
        r, c = divmod(idx, cols)
        cx = 8 + c * cell_w
        cy = 8 + r * cell_h
        dr.rectangle([cx + 3, cy + 3, cx + cell_w - 3, cy + cell_h - 3],
                     fill=(32, 36, 46, 255), outline=(64, 72, 90, 255))
        ix = cx + (cell_w - im.width) // 2
        iy = cy + 26 + (cell_h - 34 - im.height)
        sheet.alpha_composite(im, (ix, iy))
        dr.text((cx + 10, cy + 8), f"#{sp['num']:02d} [{sp['group']}] {sp['id']}", fill=(235, 240, 248, 255))
    sheet.save(out_path)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(REPO / "qa-runs/harnesses/building-kit/sixty-four-buildings"))
    args = parser.parse_args()
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    assemble.cast_shadows = cast_shadows_clean

    cache = {}
    def get_kit(theme, line):
        key = (theme, line)
        if key not in cache:
            cache[key] = load_parts(theme, line)
        return cache[key]

    report = []
    mounted_list = []
    fail_total = 0
    warn_total = 0
    px_bad_total = 0

    for sp in SPECS:
        parts, pal = get_kit(sp["theme"], sp["line"])
        res = assemble.assemble(
            sp["recipe"], parts, pal, sp["theme"],
            require_gable_front=False,
            depth_ground=True,
        )
        fails = [c for c in res["checks"] if not c["ok"] and c["level"] == "FAIL"]
        warns = [c for c in res["checks"] if not c["ok"] and c["level"] == "WARN"]
        fail_total += len(fails)
        warn_total += len(warns)

        if res.get("img") is None:
            print(f"#{sp['num']:02d} {sp['id']:34s} [{sp['group']:16s}] FAILED TO ASSEMBLE")
            for c in fails + warns:
                print(f"    [{c['level']}] {c['code']}: {c['msg']}")
            continue

        raw = to_pil(res["img"])
        raw = apply_ramp_shadow(raw, res.get("shadow"), pal)
        semi, blk, off_pal, holes = check_pixels(raw, pal)
        if semi or blk or off_pal or holes:
            px_bad_total += 1

        p1x = out_dir / f"{sp['id']}_1x.png"
        raw.save(p1x)

        mounted = mount_backdrop(raw, kind=sp["backdrop"], pad=8)
        m2 = mounted.resize((mounted.width * 2, mounted.height * 2), Image.NEAREST)
        p2x = out_dir / f"{sp['id']}.png"
        m2.save(p2x)
        mounted_list.append((sp, mounted))

        status = "OK" if (not fails and not warns and not (semi or blk or off_pal or holes)) else f"FAIL={len(fails)} WARN={len(warns)}"
        print(f"#{sp['num']:02d} {sp['id']:34s} [{sp['group']:16s}] {res['width']:2d}x{res['height']:2d}t  {status:6s}  semi={semi} blk={blk} off={off_pal} h={holes}")
        for c in fails + warns:
            print(f"    [{c['level']}] {c['code']}: {c['msg']}")

        report.append({
            "num": sp["num"],
            "id": sp["id"],
            "title": sp["title"],
            "group": sp["group"],
            "tag": sp["tag"],
            "theme": sp["theme"],
            "line": sp["line"],
            "backdrop": sp["backdrop"],
            "width": res["width"],
            "height": res["height"],
            "ok": not fails and not warns and not (semi or blk or off_pal or holes),
            "semi": semi, "blk": blk, "off_pal": off_pal, "holes": holes,
            "fails": fails,
            "warns": warns,
            "png": str(p2x),
            "png1x": str(p1x),
        })

    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    for b_idx in range(4):
        chunk = mounted_list[b_idx * 16:(b_idx + 1) * 16]
        if chunk:
            a, b = b_idx * 16 + 1, min(len(mounted_list), (b_idx + 1) * 16)
            save_grid_sheet(chunk, cols=4, out_path=out_dir / f"sheet_batch{b_idx + 1}_{a:02d}_{b:02d}.png", scale=2)
    save_grid_sheet(mounted_list, cols=8, out_path=out_dir / "sheet_64_master.png", scale=1)

    print(f"\nTOTAL: {len(report)}/64 buildings | FAIL={fail_total} WARN={warn_total} PX_BAD={px_bad_total}")
    return 1 if (fail_total or px_bad_total or len(report) != 64) else 0


if __name__ == "__main__":
    raise SystemExit(main())
