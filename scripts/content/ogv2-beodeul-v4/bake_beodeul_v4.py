#!/usr/bin/env python3
"""Bake Beodeul City v4 — 6 Special Animated Liquid Autotiles (8f & 12f @ 8fps)
+ 80 Animated & Worldbuilding Structure Kits (Packs B..H: Torches, Gems, Crystals,
Flora, Mechanisms, Portals, elven_journey Sanctuaries & monster_hunter Dark-Fantasy Kits)
into `public/assets/beodeul-city/beodeul-city-chipset.png` and `src/assets/beodeulCityTileset.json`.

- Allocates deterministically inside unclaimed block `[38272 .. 46463]` (8,192 slots = 64 rows),
  keeping `sheet.count = 61,824` (`7728px <= 8192px` WebGL limit) unchanged and shifting ZERO existing `tileGrafts`.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "rtp-attribution"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "ogv2-beodeul-v2"))

import object_gate as OG  # noqa: E402
import rtp_check  # noqa: E402
import autotile_engine as AT  # noqa: E402

T = 16
COLS = 128
BASE = 38272
RESERVED = 6520  # [38272 .. 44791] owned by v4; [44792 .. 46463] owned by v5
END = BASE + RESERVED  # 44792

WAIVER_ID = "owner-ogv2-beodeul-v4-world-2026-11-30"
GATE_NOTE = f"3/4 관문 미통과 — 오너 면제({WAIVER_ID})."

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v4"
LIQ_PIECES_DIR = BUNDLE_DIR / "liquid_pieces"
LIQ_AUTOTILE_DIR = BUNDLE_DIR / "liquid_autotile"
LIQ_ASSEMBLED_DIR = BUNDLE_DIR / "liquid_assembled"
KIT_FRAMES_DIR = BUNDLE_DIR / "kit_frames"
KIT_MANIFEST_PATH = BUNDLE_DIR / "kits_manifest.json"
PINS_PATH = BUNDLE_DIR / "pins.json"

SHEET_PNG = ROOT / "public" / "assets" / "beodeul-city" / "beodeul-city-chipset.png"
TS_JSON = ROOT / "src" / "assets" / "beodeulCityTileset.json"

OPEN_PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID_PASS = {"up": False, "down": False, "left": False, "right": False}

# (slug, autotile_id, tile_group_id, n_frames, fps, connect_outdoor_water, ko_name, desc, extra_tags)
LIQUID_TARGETS: list[tuple[str, str, str, int, int, bool, str, str, list[str]]] = [
    (
        "water-surf-foam",
        "beodeul_water_surf_foam",
        "beodeul:water_surf_foam",
        8,
        8,
        True,
        "버들항 해안 파도 포말 물",
        "하얀 파도머리와 물거품이 8프레임으로 밀려오고 부서지는 해안·북해 파도 수역(4×4 속칸 + 47-블롭 해변 물가).",
        ["water", "파도", "해안파도", "포말", "바닷가", "북해군도", "괴물사냥꾼", "surf", "waves"],
    ),
    (
        "water-mountain-rapid",
        "beodeul_water_mountain_rapid",
        "beodeul:water_mountain_rapid",
        8,
        8,
        True,
        "버들항 계곡 흰 급류 물",
        "산골 바위 사이로 빠른 물살과 흰 포말이 소용돌이치는 8프레임 계곡 급류 수역(4×4 속칸 + 47-블롭 돌 물가).",
        ["water", "급류", "계곡물", "여울", "폭류", "북방고성", "북부고원", "rapid", "torrent"],
    ),
    (
        "water-hot-spring",
        "beodeul_water_hot_spring",
        "beodeul:water_hot_spring",
        12,
        8,
        False,
        "버들항 노천 온천 김 물",
        "따뜻한 우유빛 청록 온천수 위로 하얀 수증기 김이 12프레임으로 피어오르는 노천 온천물(4×4 속칸 + 47-블롭 바위 물가).",
        ["water", "온천", "노천온천", "온천수", "김나는물", "천년여정", "여정휴식", "hotspring", "onsen"],
    ),
    (
        "water-starlight-mana",
        "beodeul_water_starlight_mana",
        "beodeul:water_starlight_mana",
        12,
        8,
        False,
        "버들항 별빛 마력 샘물",
        "깊은 밤하늘빛 수면에 금빛·청록 별빛이 12프레임으로 반짝이는 엘프 성소·영혼성소 마력 샘물(4×4 속칸 + 47-블롭 대리석 물가).",
        ["water", "별빛물", "마력샘", "성소물", "영혼성소", "천년여정", "마법샘", "starlight", "mana_spring"],
    ),
    (
        "liquid-poison-mire",
        "beodeul_liquid_poison_mire",
        "beodeul:liquid_poison_mire",
        8,
        8,
        False,
        "버들항 독성 기포 웅덩이",
        "형광 독기 거품이 부풀어 터지는 하수도·맹독 늪지 액체(8프레임 @ 8fps, 괴물사냥꾼·던전 기믹용).",
        ["water", "독늪", "독물", "맹독", "웅덩이", "하수도", "괴물사냥꾼", "던전액체", "poison", "acid"],
    ),
    (
        "liquid-molten-lava",
        "beodeul_liquid_molten_lava",
        "beodeul:liquid_molten_lava",
        8,
        8,
        False,
        "버들항 용암 균열·불티",
        "검붉은 현무암 딱지 사이로 황금빛 마그마와 불티가 8프레임으로 끓어오르는 야외·화산 용암 지형.",
        ["water", "용암", "마그마", "불바다", "화산", "던전액체", "lava", "magma"],
    ),
]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--reset-pins", action="store_true")
    args = ap.parse_args()

    # 1) Enforce object-gate owner waiver on all liquid PNGs & kit frame PNGs
    for png in sorted(LIQ_PIECES_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v4/liquid_pieces/{png.stem}")
    for png in sorted(LIQ_ASSEMBLED_DIR.glob("*.png")):
        OG.require_pass(str(png), kind="terrain", context="bundle", label=f"beodeul_city/v4/liquid_assembled/{png.stem}")

    kits_manifest = json.loads(KIT_MANIFEST_PATH.read_text(encoding="utf-8"))["kits"]
    for k in kits_manifest:
        kid = k["kit_id"]
        nf = int(k["frames"])
        g_kind = "structure" if (k["width"] >= 3 and k["height"] >= 3) else "other"
        if nf == 1:
            OG.require_pass(str(KIT_FRAMES_DIR / f"{kid}.png"), kind=g_kind, context="bundle", label=f"beodeul_city/v4/kits/{kid}")
        else:
            for f in range(nf):
                OG.require_pass(str(KIT_FRAMES_DIR / f"{kid}-f{f}.png"), kind=g_kind, context="bundle", label=f"beodeul_city/v4/kits/{kid}-f{f}")

    ts = json.loads(TS_JSON.read_text(encoding="utf-8"))
    foreign = [
        n for n in range(BASE, END)
        if ts["tileMeta"][n].get("label")
        and ts["tileMeta"][n].get("label") not in ("", "빈 칸")
        and not str(ts["tileMeta"][n].get("label")).startswith("버들항 v4")
    ]
    if foreign:
        raise RuntimeError(f"Reserved block {BASE}..{END-1} contains foreign tile {foreign[0]}: {ts['tileMeta'][foreign[0]]}")

    if args.reset_pins and PINS_PATH.is_file():
        PINS_PATH.unlink()

    pins: dict[str, int] = json.loads(PINS_PATH.read_text(encoding="utf-8"))["cells"] if PINS_PATH.is_file() else {}
    nxt = max(pins.values(), default=BASE - 1) + 1
    spare_singles: list[int] = []  # row-tail slack slots created when 12f strips wrap to next row!

    writes: dict[int, Image.Image] = {}
    meta_writes: dict[int, tuple[dict, bool, str]] = {}  # tid -> (meta, is_solid, priority)
    anim_strips: list[dict] = []

    def alloc_single(key: str, im: Image.Image, label: str, desc: str, tags: list[str], role: str, solid: bool, prio: str) -> int:
        nonlocal nxt
        if key in pins:
            tid = pins[key]
        elif spare_singles:
            tid = spare_singles.pop(0)
            pins[key] = tid
        else:
            tid = nxt
            pins[key] = tid
            nxt += 1
        if tid >= END:
            raise RuntimeError(f"Exceeded reserved slice {BASE}..{END-1} at {key}")
        writes[tid] = im
        meta_writes[tid] = (
            {
                "label": f"버들항 v4 · {label}",
                "description": f"{desc} ({GATE_NOTE})",
                "role": role,
                "passage": "solid" if solid else "passable",
                "defaultLayer": "upper" if role == "prop" else "lower",
                "tags": ["버들항", *tags],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "fixed" if role == "prop" else "auto",
            },
            solid,
            prio,
        )
        return tid

    def alloc_strip(
        key: str,
        frames_im: list[Image.Image],
        fps: int,
        label: str,
        desc: str,
        tags: list[str],
        role: str,
        solid: bool,
        prio: str,
    ) -> int:
        nonlocal nxt
        nf = len(frames_im)
        base_key = f"{key}:f0"
        if base_key in pins:
            base_tid = pins[base_key]
        else:
            if (nxt % COLS) + nf > COLS:
                row_end = ((nxt // COLS) + 1) * COLS
                for s_tid in range(nxt, row_end):
                    spare_singles.append(s_tid)
                nxt = row_end
            base_tid = nxt
            for f in range(nf):
                pins[f"{key}:f{f}"] = base_tid + f
            nxt += nf
        if base_tid + nf > END:
            raise RuntimeError(f"Exceeded reserved slice {BASE}..{END-1} at {key} (base_tid={base_tid})")
        if (base_tid % COLS) + nf > COLS:
            raise RuntimeError(f"Animation strip crosses row boundary at {base_tid} (nf={nf})")
        for f, im in enumerate(frames_im):
            tid = base_tid + f
            sfx = "" if f == 0 else f" · 장면 {f + 1}"
            writes[tid] = im
            meta_writes[tid] = (
                {
                    "label": f"버들항 v4 · {label}{sfx}",
                    "description": f"{desc} ({GATE_NOTE})",
                    "role": role,
                    "passage": "solid" if solid else "passable",
                    "defaultLayer": "upper" if role == "prop" else "lower",
                    "tags": ["버들항", *tags],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed" if role == "prop" else "auto",
                },
                solid,
                prio,
            )
        anim_strips.append({"baseTile": base_tid, "frames": nf, "fps": fps})
        return base_tid

    # ------------------------------------------------------------------
    # A) 6 Special Animated Liquid Autotiles
    # ------------------------------------------------------------------
    built_autotiles: dict[str, dict] = {}
    built_tile_groups: dict[str, dict] = {}
    connectable_water_members: set[int] = set()

    for slug, aid, tgid, nf, fps, conn_water, ko_name, desc, extra_tags in LIQUID_TARGETS:
        at_dir = LIQ_AUTOTILE_DIR / slug
        bodies_tids: list[int] = []
        for b_idx in range(16):
            f_imgs = [Image.open(at_dir / f"b{b_idx:02d}_f{f}.png").convert("RGBA") for f in range(nf)]
            tid = alloc_strip(
                f"bdv4:liq:{slug}:b{b_idx:02d}",
                f_imgs,
                fps,
                f"{ko_name} 속칸 ({b_idx % 4 + 1},{b_idx // 4 + 1})",
                desc,
                ["오토타일", *extra_tags],
                role="water",
                solid=True,
                prio="lower",
            )
            bodies_tids.append(tid)

        tmap: dict[int, int] = {}
        for m in AT.CANON:
            if m == 255:
                tmap[255] = bodies_tids[0]
                continue
            f_imgs = [Image.open(at_dir / f"m{m:03d}_f{f}.png").convert("RGBA") for f in range(nf)]
            tid = alloc_strip(
                f"bdv4:liq:{slug}:m{m:03d}",
                f_imgs,
                fps,
                f"{ko_name} (모양 {m})",
                desc,
                ["오토타일", *extra_tags],
                role="water",
                solid=True,
                prio="lower",
            )
            tmap[m] = tid

        members = sorted(set(bodies_tids) | set(tmap.values()))
        if conn_water:
            connectable_water_members.update(members)
        built_autotiles[aid] = {
            "id": aid,
            "name": ko_name,
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": list(members),
            "variantMap": {str(m): tmap[AT.canon(m)] for m in range(256)},
            "interiorVariants": [bodies_tids],
            "phaseVariants": {
                "w": 4,
                "h": 4,
                "maps": [{"255": bodies_tids[p]} for p in range(16)],
            },
            "layer": "lower",
            "edgeConnects": True,
            "outsideConnects": True,
        }
        ordered_tg = bodies_tids + [tmap[m] for m in AT.CANON if m != 255]
        built_tile_groups[tgid] = {
            "id": tgid,
            "name": ko_name,
            "description": f"{desc} 대표 몸통 {bodies_tids[0]}. ({GATE_NOTE})",
            "placementRules": f"지나갈 수 없다. 특수 수역·액체 면({nf}프레임 @ {fps}fps). fill_region 으로 채우면 가장자리와 움직임이 자동으로 맞는다.",
            "role": "water",
            "source": "bundled-default",
            "confidence": "high",
            "defaultLayer": "lower",
            "tileIds": ordered_tg,
            "tags": ["버들항", "오토타일", *extra_tags],
        }

    # ------------------------------------------------------------------
    # B) 80 Multi-Frame Animated & Worldbuilding Structure Kits (bd-v4-*)
    # ------------------------------------------------------------------
    built_kits: list[dict] = []
    for k in kits_manifest:
        kid = k["kit_id"]
        w, h = int(k["width"]), int(k["height"])
        nf = int(k["frames"])
        fps = int(k["fps"])
        passable_set = {(p[0], p[1]) for p in k["passable_cells"]}
        star_set = {(p[0], p[1]) for p in k["star_cells"]}
        lower_set = {(p[0], p[1]) for p in k["lower_cells"]}
        entrances = [(p[0], p[1]) for p in k["entrances"]]

        if nf == 1:
            frame_imgs = [Image.open(KIT_FRAMES_DIR / f"{kid}.png").convert("RGBA")]
        else:
            frame_imgs = [Image.open(KIT_FRAMES_DIR / f"{kid}-f{f}.png").convert("RGBA") for f in range(nf)]

        rows_out = []
        blocked_coords: list[str] = []
        for cy in range(h):
            row_lower: list[int] = []
            row_upper: list[int] = []
            for cx in range(w):
                crops = [fim.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T)) for fim in frame_imgs]
                # Skip 100% transparent cells across all frames
                if all(max(px[3] for px in cim.getdata()) == 0 for cim in crops):
                    row_lower.append(-1)
                    row_upper.append(-1)
                    continue

                is_star = (cx, cy) in star_set
                is_passable = is_star or ((cx, cy) in passable_set)
                solid = not is_passable
                prio = "upper" if is_star else "lower"
                if solid:
                    blocked_coords.append(f"({cx},{cy})")

                cell_tags = list(k["tags"])
                # Deduplicate static cells inside multi-frame props!
                first_bytes = crops[0].tobytes()
                if nf == 1 or all(cim.tobytes() == first_bytes for cim in crops[1:]):
                    tid = alloc_single(
                        f"bdv4:kit:{kid}:{cx},{cy}",
                        crops[0],
                        f"{k['short_label']} ({cx+1},{cy+1})",
                        k["description"],
                        cell_tags,
                        role="prop",
                        solid=solid,
                        prio=prio,
                    )
                else:
                    tid = alloc_strip(
                        f"bdv4:kit:{kid}:{cx},{cy}",
                        crops,
                        fps,
                        f"{k['short_label']} ({cx+1},{cy+1})",
                        k["description"],
                        cell_tags,
                        role="prop",
                        solid=solid,
                        prio=prio,
                    )

                if (cx, cy) in lower_set:
                    row_lower.append(tid)
                    row_upper.append(-1)
                else:
                    row_lower.append(-1)
                    row_upper.append(tid)
            rows_out.append({"tiles": row_lower, "upperTiles": row_upper})

        surface = k["surface"]
        if surface == "water":
            p_rule = "물 칸 위에만 놓는다(물 위 전용 기물)."
        elif surface == "shore":
            p_rule = "물가에 걸친다 — 맨 아래 줄에 물 칸과 뭍 칸이 둘 다 있어야 한다."
        elif surface == "wall":
            p_rule = "벽 앞면에 거는 벽걸이 기물이다."
        else:
            p_rule = "지상·바닥 위에 놓는다(stamp_object 또는 에디터 기물 스탬프)."

        blk_txt = f"막힌 칸 {' '.join(blocked_coords)}" if blocked_coords else "전 칸 통행 가능"
        kit_obj: dict = {
            "id": kid,
            "name": k["ko_name"],
            "kind": "section",
            "width": w,
            "height": h,
            "tileSize": 16,
            "learnedFrom": "pack-preset",
            "rows": rows_out,
            "ai": {
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "tags": k["tags"],
                "themes": k["themes"],
                "description": f"{k['description']} — {blk_txt}. {GATE_NOTE}",
                "placementRules": p_rule,
            },
        }
        built_kits.append(kit_obj)

    # Cross-connect surf-foam & mountain-rapid with outdoor water pool!
    existing_at_by_id = {g["id"]: g for g in ts.get("autotileGroups", [])}
    outdoor_water_ids = [
        "beodeul_canal_lake_47",
        "beodeul_lakeshore_grass",
        "beodeul_lakeshore_sand",
        "beodeul_water_clear_brook",
        "beodeul_water_deep_sea",
        "beodeul_water_jade_pond",
        "beodeul_water_marsh_bog",
        "beodeul_water_surf_foam",
        "beodeul_water_mountain_rapid",
    ]
    shared_water_pool: set[int] = set(connectable_water_members)
    for wid in outdoor_water_ids:
        g0 = built_autotiles.get(wid) or existing_at_by_id.get(wid)
        if g0:
            shared_water_pool.update(g0.get("memberTileIds") or [])
    for wid in outdoor_water_ids:
        g0 = built_autotiles.get(wid) or existing_at_by_id.get(wid)
        if g0:
            g0["connectTileIds"] = sorted(set(g0.get("connectTileIds") or []) | shared_water_pool)

    used_span = nxt - BASE
    print(
        f"Allocated {used_span}/{RESERVED} slots ({BASE}..{nxt - 1}, unused spare singles={len(spare_singles)}); "
        f"cell writes={len(writes)}; animStrips={len(anim_strips)}; kits={len(built_kits)}"
    )
    if args.dry:
        return

    sheet_im = Image.open(SHEET_PNG).convert("RGBA")
    blank_tile = Image.new("RGBA", (T, T), (0, 0, 0, 0))
    for tid in range(BASE, END):
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(blank_tile, (rx * T, ry * T))
        ts["passability"][tid] = dict(OPEN_PASS)
        ts["priority"][tid] = "lower"
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = {"label": "빈 칸", "description": "", "role": "empty", "passage": "passable", "defaultLayer": "lower", "tags": []}

    for tid, cim in writes.items():
        rx, ry = tid % COLS, tid // COLS
        sheet_im.paste(cim, (rx * T, ry * T))

    for tid, (mobj, solid, prio) in meta_writes.items():
        ts["passability"][tid] = dict(SOLID_PASS if solid else OPEN_PASS)
        ts["priority"][tid] = prio
        ts["terrain"][tid] = 0
        ts["tileMeta"][tid] = mobj

    kept_strips = [s for s in ts.get("animationStrips", []) if not (BASE <= s["baseTile"] < END)]
    ts["animationStrips"] = kept_strips + anim_strips

    # Merge autotileGroups right after beodeul_water_marsh_bog
    v4_liq_order = [aid for _s, aid, *_ in LIQUID_TARGETS]
    next_ats: list[dict] = []
    inserted = False
    for g in ts.get("autotileGroups", []):
        gid = g["id"]
        if gid in built_autotiles:
            continue
        next_ats.append(g)
        if gid == "beodeul_water_marsh_bog" and not inserted:
            for lid in v4_liq_order:
                next_ats.append(built_autotiles[lid])
            inserted = True
    if not inserted:
        for lid in v4_liq_order:
            next_ats.append(built_autotiles[lid])
    ts["autotileGroups"] = next_ats

    # Merge tileGroups
    v4_tg_order = [tgid for _s, _a, tgid, *_ in LIQUID_TARGETS]
    next_tgs = [g for g in ts.get("tileGroups", []) if g["id"] not in built_tile_groups]
    for tgid in v4_tg_order:
        next_tgs.append(built_tile_groups[tgid])
    ts["tileGroups"] = next_tgs

    # Merge structureKits cleanly (replace all bd-v4-* kits so renamed IDs are purged, append in deterministic order)
    kept_kits = [k for k in ts.get("structureKits", []) if not str(k.get("id", "")).startswith("bd-v4-")]
    ts["structureKits"] = kept_kits + built_kits

    orig_sheet_bytes = SHEET_PNG.read_bytes()
    try:
        sheet_im.save(SHEET_PNG, optimize=True)
        rtp_check.require_credit(SHEET_PNG)
    except Exception:
        SHEET_PNG.write_bytes(orig_sheet_bytes)
        raise

    TS_JSON.write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    PINS_PATH.write_text(
        json.dumps({"version": 1, "base": BASE, "reserved": RESERVED, "cells": dict(sorted(pins.items(), key=lambda kv: kv[1]))}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"BAKED 6 liquids + {len(built_kits)} kits ({BASE}..{nxt - 1}) -> {SHEET_PNG.relative_to(ROOT)} ({GATE_NOTE})")


if __name__ == "__main__":
    main()
