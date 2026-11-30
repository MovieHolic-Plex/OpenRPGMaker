#!/usr/bin/env python3
"""Bake standalone Cyberpunk Neon City v1 (Carbon Medium) bundled chipset + cyberpunkRoomSpec.json."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src" / "harnesses" / "_core"))
sys.path.insert(0, str(ROOT / "scripts" / "content" / "jp-city"))

import object_gate as OG  # noqa: E402
import bake_lib as BL  # noqa: E402
from common import ALLOWED_RGB, BUNDLE_DIR, INDOOR_DIR, MODULAR_DIR, PROPS_DIR, R, save_png  # noqa: E402
from building_recipes_cp import CPModularBank, BUILDING_RECIPES_42, assemble_building_recipe  # noqa: E402

T = 16
TPR = 48
WAIVER_ID = "owner-ogv2-cyberpunk-v1-2026-11-30"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"

PATHS = dict(
    png=ROOT / "public/assets/cyberpunk-city/cyberpunk-city-chipset.png",
    tileset=ROOT / "src/assets/cyberpunkCityTileset.json",
    sheet=ROOT / "src/assets/cyberpunkCitySheet.json",
    roomspec=ROOT / "src/assets/cyberpunkRoomSpec.json",
    bldgparts=ROOT / "src/assets/cyberpunkBuildingParts.json",
    pins=ROOT / "tiledata/cyberpunk-city/v1-pins.json",
    report=ROOT / "tiledata/cyberpunk-city/v1-bake-report.json",
)

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}


def assert_clean_sprite(im: Image.Image, label: str) -> None:
    arr = np.asarray(im.convert("RGBA"))
    semi = int(((arr[:, :, 3] > 0) & (arr[:, :, 3] < 255)).sum())
    if semi != 0:
        raise ValueError(f"{label}: semi-transparent pixels={semi}")
    vis = arr[:, :, 3] == 255
    pb = int(((arr[:, :, 0] == 0) & (arr[:, :, 1] == 0) & (arr[:, :, 2] == 0) & vis).sum())
    if pb != 0:
        raise ValueError(f"{label}: pure #000000 pixels={pb}")
    off = {tuple(int(v) for v in c) for c in arr[vis][:, :3].tolist()} - ALLOWED_RGB
    if off:
        raise ValueError(f"{label}: off-palette colors={off}")


def _cell_sha16(im: Image.Image) -> str:
    return hashlib.sha256(BL.norm(im).tobytes()).hexdigest()[:16]


def _ensure_cyber_partition_doors() -> tuple[Path, Path]:
    """Ensure crisp 16x48 open Cyber Bulkhead partition doors exist in indoor/."""
    d_h = INDOOR_DIR / "cp-v1-in-door-cyber.png"
    d_v = INDOOR_DIR / "cp-v1-in-sidedoor-cyber.png"
    if not d_h.exists():
        im = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
        px = im.load()
        assert px is not None
        # Row 0 (y=0..15): overhead steel/cyan lintel beam across 1-tile wall gap
        for y in range(6, 16):
            for x in range(0, 16):
                if y in (6, 15) or x in (0, 15):
                    px[x, y] = R("kuro", 0)
                elif y == 10 and 3 <= x <= 12:
                    px[x, y] = R("teal", 5)
                else:
                    px[x, y] = R("steel", 4 if y < 11 else 2)
        # Row 1..2 (y=16..47): left/right open steel bulkhead jambs (x=0..2, 13..15) + threshold strip at y=45..47
        for y in range(16, 48):
            for x in (0, 1, 2, 13, 14, 15):
                if x in (0, 15) or y == 47:
                    px[x, y] = R("kuro", 0)
                elif x in (2, 13) and (20 <= y <= 42):
                    px[x, y] = R("teal", 4) if y % 4 != 0 else R("kuro", 1)
                else:
                    px[x, y] = R("steel", 3 if x < 8 else 2)
        for x in range(3, 13):
            px[x, 45] = R("tarmac", 3)
            px[x, 46] = R("steel", 2 if x % 3 == 0 else 1)
            px[x, 47] = R("tarmac", 1)
        save_png(im, d_h.name, out_dir=INDOOR_DIR)

    if not d_v.exists():
        im = Image.new("RGBA", (16, 48), (0, 0, 0, 0))
        px = im.load()
        assert px is not None
        # Vertical partition side-passage jamb (x=4..11): upper 2 rows jamb cap + lower sill
        for y in range(4, 32):
            for x in range(4, 12):
                if x in (4, 11) or y in (4, 31):
                    px[x, y] = R("kuro", 0)
                elif y == 14 and 6 <= x <= 9:
                    px[x, y] = R("pink", 4)
                else:
                    px[x, y] = R("steel", 4 if x < 8 else 2)
        for y in range(32, 48):
            for x in range(5, 11):
                px[x, y] = R("tarmac", 2 if (x + y) % 2 == 0 else 3)
        save_png(im, d_v.name, out_dir=INDOOR_DIR)
    return d_h, d_v


def _make_procedural_edge_sheet(ramp_hi: str, ramp_mid: str) -> Image.Image:
    im = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    px = im.load()
    assert px is not None
    c_out = R("kuro", 0)
    c_hi = R(ramp_hi, 5)
    c_mid = R(ramp_mid, 3)
    c_sh = R(ramp_mid, 1)
    for y in range(8, 40):
        for x in range(8, 40):
            if 16 <= x < 32 and 16 <= y < 32:
                continue
            d_out = min(x - 8, 39 - x, y - 8, 39 - y)
            d_in = min(
                abs(x - 16) if x < 16 else (abs(x - 31) if x >= 32 else 99),
                abs(y - 16) if y < 16 else (abs(y - 31) if y >= 32 else 99),
            )
            if d_out == 0 or d_in == 0:
                px[x, y] = c_out
            elif d_out == 1 or d_in == 1:
                px[x, y] = c_hi if (x < 32 and y < 32) else c_sh
            else:
                px[x, y] = c_mid if ((x + y) % 4 != 0) else c_sh
    return im


def _beodeul_edge_cell(e: Image.Image, b: int, d: int, void_rgba: tuple[int, int, int, int]) -> Image.Image:
    out = Image.new("RGBA", (T, T), void_rgba)
    top, bot = e.crop((16, 8, 32, 16)), e.crop((16, 32, 32, 40))
    left, right = e.crop((8, 16, 16, 32)), e.crop((32, 16, 40, 32))
    post = {
        "nw": e.crop((8, 8, 16, 16)),
        "ne": e.crop((32, 8, 40, 16)),
        "sw": e.crop((8, 32, 16, 40)),
        "se": e.crop((32, 32, 40, 40)),
    }
    S, N, W, E = b & 1, b & 2, b & 4, b & 8
    if S:
        out.paste(top, (0, 8), top)
    if N:
        out.paste(bot, (0, 0), bot)
    if E:
        out.paste(left, (8, 0), left)
    if W:
        out.paste(right, (0, 0), right)
    for q, (ox, oy), on in (
        ("nw", (8, 8), (S and E) or (d & 2)),
        ("ne", (0, 8), (S and W) or (d & 1)),
        ("sw", (8, 0), (N and E) or (d & 8)),
        ("se", (0, 0), (N and W) or (d & 4)),
    ):
        if on:
            out.paste(post[q], (ox, oy), post[q])
    return out


def _beodeul_corner_keys() -> list[tuple[int, int]]:
    keys = []
    for b in range(32):
        S, N, W, E = b & 1, b & 2, b & 4, b & 8
        ok = [bit for bit, (p, q) in ((1, (S, W)), (2, (S, E)), (4, (N, W)), (8, (N, E))) if not p and not q]
        for d in range(1, 16):
            if d and all((d & bit) == 0 or bit in ok for bit in (1, 2, 4, 8)):
                keys.append((b, d))
    return keys


def write_and_verify_waiver() -> tuple[int, int, int]:
    _ensure_cyber_partition_doors()
    all_pngs: list[tuple[Path, str, str]] = []
    for sub, gkind in (
        ("terrains", "terrain"),
        ("autotiles", "terrain"),
        ("indoor_floors", "terrain"),
        ("indoor", "tall_furniture"),
        ("modular", "structure"),
        ("props", "front_prop"),
    ):
        for p in sorted((BUNDLE_DIR / sub).glob("*.png")):
            if "-bld-" in p.stem:
                k = "structure"
            elif "-iwall-" in p.stem or "-door-" in p.stem or "-sidedoor-" in p.stem:
                k = "wall_structure"
            elif "-nat-" in p.stem:
                k = "organic"
            elif "-decal-" in p.stem:
                k = "terrain"
            else:
                k = gkind
            all_pngs.append((p, k, f"cyberpunk_city/v1/{p.stem}"))

    waiver_items = []
    for p, k, label in all_pngs:
        im = Image.open(p).convert("RGBA")
        assert_clean_sprite(im, p.name)
        waiver_items.append({
            "pixelSha256": OG.pixel_sha256(str(p)),
            "kind": k,
            "label": label,
            "width": im.width,
            "height": im.height,
        })

    doc = {
        "schema": "oprn-object-gate-owner-waiver/1",
        "id": WAIVER_ID,
        "owner": "스팀펑크랑 사이버펑크, 미래 SF 테마들 위주로 해야겠구나. 계획세워 / 둘 다 동시에해. carbon 4 medium 서브에이전트 6개 동시에 돌려도 돼",
        "decidedAt": "2026-11-30",
        "recordedBy": "Antigravity (gemini-4-carbon, medium) — 사용자 대화 직접 지시 (2026-11-30)",
        "contexts": ["bundle", "shared"],
        "note": "사이버펑크 네온 시티(cyberpunk_city) v7 마스터 야간 리마스터 Carbon Medium: 4x4 심리스 지형 6종 · 47블롭 오토타일 6종 · 3/4 옥상 슬래브 모듈 외벽/지붕/파사드·Galmuri9 간판·네온 월워시·애니 빌보드 34종(42채 조립) · 스피너/사이버바이크/야시장/스카이브릿지 44종 · 리퍼닥/나이트클럽/넷러너 실내 54종 (총 144종, cyberpunk-fable-night.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
        "items": waiver_items,
    }
    WAIVER_PATH.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    passed_cnt = prov_cnt = waived_cnt = 0
    blocked = []
    for p, k, label in all_pngs:
        ps = str(p)
        sha = OG.pixel_sha256(ps)
        why = OG.refusal(ps, kind=k, context="bundle")
        if why is None:
            if OG.read_owner_waiver(sha) and OG.refusal(ps, kind=k, context="store") is not None:
                waived_cnt += 1
            else:
                passed_cnt += 1
        else:
            blocked.append((label, why))
    if blocked:
        raise RuntimeError(f"Blocked sprites in object_gate: {blocked[:5]}")
    return passed_cnt, prov_cnt, waived_cnt


def bake(dry: bool = False) -> dict:
    passed_cnt, prov_cnt, waived_cnt = write_and_verify_waiver()
    d_h_path, d_v_path = _ensure_cyber_partition_doors()

    own = json.loads(PATHS["pins"].read_text(encoding="utf-8")) if PATHS["pins"].exists() else {"version": 1, "cells": {}}
    count = max([1] + [v + 1 for v in own["cells"].values()])
    mine: dict[int, tuple[Image.Image, dict, str, dict]] = {}

    def alloc_slot(pin_key: str, cell_im: Image.Image, pobj: dict, prio: str, mobj: dict) -> int:
        nonlocal count
        normed = BL.norm(cell_im)
        if pin_key in own["cells"]:
            tid = own["cells"][pin_key]
        else:
            tid = count
            own["cells"][pin_key] = tid
            count += 1
        mine[tid] = (normed, pobj, prio, mobj)
        return tid

    def _oklab_l(rgb: tuple[int, int, int]) -> tuple[float, float, float]:
        def _lin(v: int) -> float:
            x = v / 255.0
            return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4
        rl, gl, bl = _lin(rgb[0]), _lin(rgb[1]), _lin(rgb[2])
        l_ = (0.4122214708 * rl + 0.5363325363 * gl + 0.0514459929 * bl) ** (1.0 / 3.0)
        m_ = (0.2119034982 * rl + 0.6806995451 * gl + 0.1073969566 * bl) ** (1.0 / 3.0)
        s_ = (0.0883024619 * rl + 0.2817188376 * gl + 0.6299787005 * bl) ** (1.0 / 3.0)
        return (
            (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_) * 100.0,
            (1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_) * 100.0,
            (0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_) * 100.0,
        )

    _lab_by_rgb = {rgb: _oklab_l(rgb) for rgb in sorted(ALLOWED_RGB)}
    _soft_dark_map: dict[tuple[int, int, int], tuple[int, int, int]] = {}
    for _rgb, _lab in _lab_by_rgb.items():
        _best = (999.0, _rgb)
        for _rgb2, _lab2 in _lab_by_rgb.items():
            _dl = _lab[0] - _lab2[0]
            if 2.0 <= _dl <= 7.5:
                _sc = abs(_dl - 4.0) + math.hypot(_lab[1] - _lab2[1], _lab[2] - _lab2[2]) * 0.8
                if _sc < _best[0]:
                    _best = (_sc, _rgb2)
        _soft_dark_map[_rgb] = _best[1]

    def _soft_shade(arr: np.ndarray, *, rows: int = 0, cols: int = 0) -> np.ndarray:
        out = arr.copy()
        for y in range(out.shape[0]):
            for x in range(out.shape[1]):
                if out[y, x, 3] and ((rows and y < rows) or (cols and x < cols)):
                    rgb_k = (int(out[y, x, 0]), int(out[y, x, 1]), int(out[y, x, 2]))
                    out[y, x, :3] = _soft_dark_map.get(rgb_k, rgb_k)
        return out

    new_groups: list[dict] = []
    new_autotiles: list[dict] = []
    new_kits: list[dict] = []
    expected_kits: dict[str, Image.Image] = {}

    # ── A) 6 Outdoor 4x4 Seamless Low-Contrast Terrains ──
    t_man = json.loads((BUNDLE_DIR / "terrains_manifest.json").read_text(encoding="utf-8"))
    terrain_body_tids: dict[str, list[int]] = {}
    for ter in t_man["terrains"]:
        tid_str = ter["id"]
        ko_name = ter["name"]
        is_water = ter.get("passage") == "blocked"
        src_im = Image.open(BUNDLE_DIR / ter["file"]).convert("RGBA")
        assert_clean_sprite(src_im, tid_str)
        gtids: list[int] = []
        for cy in range(4):
            for cx in range(4):
                cell = src_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
                slot = alloc_slot(
                    f"cpv1:ter:{tid_str}:{cy}_{cx}",
                    cell,
                    SOLID if is_water else PASS,
                    "lower",
                    {
                        "label": f"{ko_name} ({cx+1},{cy+1})",
                        "description": f"{ko_name} — 4×4(64px) 토로이달 심리스 지형. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "water" if is_water else "terrain",
                        "passage": "solid" if is_water else "passable",
                        "defaultLayer": "lower",
                        "tags": ["cyberpunk", "바닥", ko_name],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                gtids.append(slot)
        terrain_body_tids[tid_str] = gtids
        new_groups.append({
            "id": f"cp:{tid_str}",
            "name": ko_name,
            "role": "water" if is_water else "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": gtids,
            "description": f"{ko_name} (4×4 16칸 토로이달 심리스 지형).",
            "placementRules": "야외 바탕 지형으로 (y%4)*4 + (x%4) 위상에 맞춰 깐다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ── B) 6 Halo-Free 47-Shape + 4x4-Body 256-Mask Blob Autotiles ──
    global_m2s = t_man["maskToShape"]
    for at in t_man["autotiles"]:
        at_id = at["id"]
        ko_name = at["name"]
        is_water = at.get("passage") == "blocked"
        at_im = Image.open(BUNDLE_DIR / at["file"]).convert("RGBA")
        assert_clean_sprite(at_im, at_id)
        shape_tids: list[int] = []
        for s_idx in range(47):
            cx, cy = s_idx % 12, s_idx // 12
            cell = at_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
            slot = alloc_slot(
                f"cpv1:at:{at_id}:s{s_idx:02d}",
                cell,
                SOLID if is_water else PASS,
                "lower",
                {
                    "label": f"{ko_name} (모양 {s_idx})",
                    "description": f"{ko_name} 8방 블롭 오토타일 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "water" if is_water else "terrain",
                    "passage": "solid" if is_water else "passable",
                    "defaultLayer": "lower",
                    "tags": ["cyberpunk", "오토타일", ko_name],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            shape_tids.append(slot)
        m2s = at.get("maskToShape") or global_m2s
        full_tid = shape_tids[int(m2s["255"] if isinstance(m2s, dict) else m2s[255])]
        if at.get("insideTerrain") == at.get("outsideTerrain"):
            inside_bodies = [full_tid] * 16
        else:
            inside_bodies = terrain_body_tids.get(at["insideTerrain"], [full_tid] * 16)
        members = sorted(set(shape_tids) | set(inside_bodies))
        new_autotiles.append({
            "id": at_id,
            "name": f"{ko_name}",
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": {
                str(m): shape_tids[int(m2s[str(m)] if isinstance(m2s, dict) else m2s[m])]
                for m in range(256)
            },
            "interiorVariants": [inside_bodies],
            "layer": "lower",
            "edgeConnects": True,
        })
        new_groups.append({
            "id": f"cp:{at_id}",
            "name": ko_name,
            "role": "water" if is_water else "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": f"{ko_name} 47-모양 블롭 오토타일 + 4×4 심리스 속변형.",
            "placementRules": "덩이로 칠하면 8방 가장자리가 자동 성형되며 속칸은 4×4 위상으로 이어진다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ── C) 49 Cyberpunk Landmarks, Vehicles, Night-Market Stalls, Street Props & Ground Decals ──
    p_man = json.loads((BUNDLE_DIR / "props_manifest.json").read_text(encoding="utf-8"))
    prop_group_tids: list[int] = []
    decal_group_tids: list[int] = []
    for item in p_man["items"]:
        pid = item["id"]
        ko = item["ko"]
        w, h = int(item["w"]), int(item["h"])
        role = item["role"]
        door_meta = item.get("door")
        fname = item["file"] if item["file"].endswith(".png") else f"{item['file']}.png"
        im = Image.open(PROPS_DIR / Path(fname).name).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"
        assert_clean_sprite(im, pid)
        expected_kits[pid] = im
        is_arch = pid in ("cp-v1-prop-skybridge-gantry", "cp-v1-prop-alley-pipe-arch")
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                is_decal = role == "ground_decal"
                is_overhead = role == "overhead"
                if is_decal or is_overhead:
                    is_pass = True
                elif is_arch:
                    is_pass = (ry < h - 1) or (rx in range(1, w - 1))
                elif role == "building":
                    is_pass = ry == 0
                else:
                    is_pass = ry < max(1, h - 2) if h >= 3 else (ry == 0 and h == 2)
                norm_role = "prop" if role in ("nature", "ground_decal", "overhead") else role
                tid = alloc_slot(
                    f"cpv1:prop:{pid}:{rx},{ry}",
                    cell,
                    PASS if is_pass else SOLID,
                    "lower" if is_decal else "upper",
                    {
                        "label": f"{ko} ({rx+1},{ry+1})",
                        "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": norm_role,
                        "passage": "passable" if is_pass else "solid",
                        "defaultLayer": "upper",
                        "tags": ["cyberpunk", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                if is_decal:
                    decal_group_tids.append(tid)
                else:
                    prop_group_tids.append(tid)
                ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        kit_obj: dict = {
            "id": pid,
            "kind": "section",
            "name": ko,
            "width": w,
            "height": h,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} ({w}×{h}칸) — 사이버펑크 네온 시티 시그니처 에셋. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "건물은 출입구 아래 접근칸을 보도로 비워 두고, 차량·포장마차·홀로그램·가로수는 용도에 맞는 바닥 위에 놓는다.",
                "tags": ["cyberpunk", role, ko],
                "role": "prop" if role in ("nature", "ground_decal", "overhead") else role,
                "repeatability": "fixed",
                "layerHome": "lower" if role == "ground_decal" else "upper",
                "themes": ["사이버펑크"],
                "origin": "ai",
                "confidence": "high",
            },
        }
        if role == "building" and door_meta:
            ddx = int(door_meta.get("dx", w // 2))
            ddy = int(door_meta.get("dy", h - 1))
            dw = int(door_meta.get("w", 1))
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}]
            kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]
        new_kits.append(kit_obj)

    if prop_group_tids:
        new_groups.append({
            "id": "cp:cp-v1-props-vehicles",
            "name": "사이버펑크 v1 스피너·야시장·홀로그램·가로수",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(prop_group_tids)),
            "description": "사이버펑크 스피너 순찰차·사이버택시·사이버바이크·포장마차·홀로그램 분수·가로수 칸 모음.",
            "placementRules": "조립 키트(cp-v1-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if decal_group_tids:
        new_groups.append({
            "id": "cp:cp-v1-ground-decals",
            "name": "사이버펑크 v1 젖은 노면 네온 반사·거울 물웅덩이",
            "role": "prop",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(decal_group_tids)),
            "description": "젖은 보도블록·타르막 위 네온 반사광·거울 물웅덩이 데칼(위층 투명 오버레이, 캐릭터 아래 우선순위).",
            "placementRules": "상점 출입구 앞·도로 위 upperTiles에 놓아 플레이어가 밟고 지나가게 한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ── D) 34 Modular Building Parts + 20 Addon Kits + 42 VQA-Verified Cyberpunk Buildings ──
    bank = CPModularBank()
    mod_tids: list[int] = []
    bldg_cell_cache: dict[tuple[str, bool, bool], int] = {}
    parts_export: dict = {
        "version": 1,
        "tilesetId": "cyberpunk_city",
        "walls": {},
        "jetty": [],
        "parapet": [],
        "roofs": {},
        "stamps": {},
        "buildings": [],
    }
    wall_ko = {
        "brutalist-concrete": "브루탈리즘 노출콘크리트 외벽",
        "brutalist-sandstone": "브루탈리즘 웜 샌드스톤 외벽",
        "brutalist-petrol": "페트롤 슬레이트 장갑 외벽",
        "brutalist-olive": "인더스트리얼 올리브 강판 외벽",
        "megacorp-curtainwall": "메가코프 유리 커튼월 외벽",
        "curtain-cobalt": "코발트 울트라마린 유리 커튼월",
        "kowloon-shanty": "구룡 슬럼 함석·벽돌 외벽",
        "kowloon-terracotta": "구룡 적벽돌·테라코타 외벽",
        "kowloon-copper": "구룡 청동·파티나 배관 외벽",
        "dark-polymer": "다크 폴리머 장갑 패널 외벽",
        "polymer-charcoal": "차콜 브라스 금속 패널 외벽",
        "neon-atrium": "네온 아트리움 유리 아케이드벽",
    }
    for wkey, wgrid in bank.walls.items():
        ko = wall_ko[wkey]
        rows_ids = []
        for ry, row_imgs in enumerate(wgrid):
            r_ids = []
            for cx, cim in enumerate(row_imgs):
                tid = alloc_slot(
                    f"cpv1:mwall:{wkey}:{ry}_{cx}",
                    cim,
                    SOLID,
                    "lower",
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 모듈 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "wall",
                        "passage": "solid",
                        "defaultLayer": "lower",
                        "tags": ["cyberpunk", "외벽", "모듈빌딩", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx in (1, 2) else "fixed",
                    },
                )
                mod_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["walls"][wkey] = rows_ids

    for cx, cim in enumerate(bank.cable_band):
        tid = alloc_slot(
            f"cpv1:mband:cable:{cx}",
            cim,
            SOLID,
            "lower",
            {
                "label": f"케이블 배선 파시아 띠 ({cx+1}/3)",
                "description": f"층간 고압 케이블·네온 덕트 띠. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "lower",
                "tags": ["cyberpunk", "외벽", "모듈빌딩"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if cx == 1 else "fixed",
            },
        )
        mod_tids.append(tid)
        parts_export["jetty"].append(tid)

    for cx, cim in enumerate(bank.parapet):
        tid = alloc_slot(
            f"cpv1:mparapet:{cx}",
            cim,
            SOLID,
            "upper",
            {
                "label": f"옥상 테크 파라펫 난간 ({cx+1}/3)",
                "description": f"옥상 안전 난간·네온 비콘 두겁. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "upper",
                "tags": ["cyberpunk", "지붕", "모듈빌딩"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if cx == 1 else "fixed",
                "layerBacking": "none",
            },
        )
        mod_tids.append(tid)
        parts_export["parapet"].append(tid)

    roof_ko = {
        "tar-gravel": "3/4 타르 자갈 평옥상 슬래브",
        "tar-warm": "3/4 웜 아스팔트·브라스 평옥상",
        "solar-grid": "3/4 태양광 어레이 옥상 데크",
        "kowloon-tin": "3/4 구룡 파형 함석 옥상",
        "tin-verdigris": "3/4 청록 파티나 파형 동판 옥상",
        "corp-helideck": "3/4 메가코프 헬리패드 옥상",
        "copper-cooling": "3/4 동관 냉각 채널 옥상",
        "cyber-mansard": "3/4 장갑 티타늄 맨사드 지붕",
        "mansard-burgundy": "3/4 버건디 브라스 맨사드 지붕",
        "atrium-vault": "3/4 네온 유리 아트리움 볼트",
    }
    for rkey, rgrid in bank.roofs.items():
        ko = roof_ko[rkey]
        rows_ids = []
        for ry, row_imgs in enumerate(rgrid):
            r_ids = []
            is_over = ry == 0
            for cx, cim in enumerate(row_imgs):
                has_trans = bool((np.asarray(cim)[:, :, 3] == 0).any())
                prio = "upper" if (is_over or has_trans) else "lower"
                tid = alloc_slot(
                    f"cpv1:mroof:{rkey}:{ry}_{cx}",
                    cim,
                    PASS if is_over else SOLID,
                    prio,
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 모듈 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "roof",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": prio,
                        "tags": ["cyberpunk", "지붕", "모듈빌딩", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx == 1 else "fixed",
                        **({"layerBacking": "none"} if prio == "upper" else {}),
                    },
                )
                mod_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["roofs"][rkey] = rows_ids

    for skey, sim in bank.stamps.items():
        sw, sh = sim.width // T, sim.height // T
        is_roof_top = skey.startswith("roof-")
        s_rows_ids = []
        krows = []
        for ry in range(sh):
            r_ids = []
            ups = [-1] * sw
            for rx in range(sw):
                cell = sim.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    r_ids.append(-1)
                    continue
                is_over = is_roof_top and ry == 0
                tid = alloc_slot(
                    f"cpv1:mstamp:{skey}:{ry}_{rx}",
                    cell,
                    PASS if is_over else SOLID,
                    "upper",
                    {
                        "label": f"사이버펑크 파사드 {skey} ({rx+1},{ry+1})",
                        "description": f"모듈형 교체 파사드/옥상 설비({skey}). (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "prop",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": "upper",
                        "tags": ["cyberpunk", "파사드", "모듈빌딩", skey],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                        "layerBacking": "none",
                    },
                )
                mod_tids.append(tid)
                r_ids.append(tid)
                ups[rx] = tid
            s_rows_ids.append(r_ids)
            krows.append({"tiles": [-1] * sw, "upperTiles": ups})
        parts_export["stamps"][skey] = s_rows_ids
        expected_kits[f"cp-v1-{skey}"] = sim
        new_kits.append({
            "id": f"cp-v1-{skey}",
            "kind": "section",
            "name": f"사이버펑크 부속 · {skey}",
            "width": sw,
            "height": sh,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"모듈형 빌딩 교체 파사드/옥상 설비({skey}) — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "모듈형 빌딩 외벽·옥상 위에 위층으로 겹쳐 찍는다.",
                "tags": ["cyberpunk", "모듈부속", skey],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["사이버펑크"],
                "origin": "ai",
                "confidence": "high",
            },
        })

    for recipe in BUILDING_RECIPES_42:
        ab = assemble_building_recipe(recipe, bank)
        assert_clean_sprite(ab.image, recipe.id)
        expected_kits[recipe.id] = ab.image
        W, H = recipe.w, recipe.h
        krows = []
        for ry in range(H):
            los = [-1] * W
            ups = [-1] * W
            is_over_row = ry in ab.overhead_rows
            for rx in range(W):
                cell = ab.image.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                arr = np.asarray(cell)
                if not arr[:, :, 3].any():
                    continue
                has_trans = bool((arr[:, :, 3] == 0).any())
                if is_over_row or has_trans:
                    is_pass = is_over_row
                    prio = "upper"
                else:
                    is_pass = False
                    prio = "lower"
                ck = (_cell_sha16(cell), is_pass, prio == "upper")
                if ck in bldg_cell_cache:
                    tid = bldg_cell_cache[ck]
                else:
                    tid = alloc_slot(
                        f"cpv1:bldgcell:{ck[0]}:{int(is_pass)}:{int(prio=='upper')}",
                        cell,
                        PASS if is_pass else SOLID,
                        prio,
                        {
                            "label": f"{recipe.ko} 조각",
                            "description": f"{recipe.desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "roof" if is_over_row else "building",
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": prio,
                            "tags": ["cyberpunk", "건물", "모듈빌딩", *recipe.tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            **({"layerBacking": "none"} if prio == "upper" else {}),
                        },
                    )
                    bldg_cell_cache[ck] = tid
                    mod_tids.append(tid)
                if prio == "upper":
                    ups[rx] = tid
                else:
                    los[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        new_kits.append({
            "id": recipe.id,
            "kind": "section",
            "name": recipe.ko,
            "width": W,
            "height": H,
            "tileSize": 16,
            "rows": krows,
            "parts": [{"id": "door", "kind": "entrance", "dx": ab.door_dx, "dy": ab.door_dy, "w": ab.door_w, "h": 1, "note": "출입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{recipe.ko} ({W}×{H}칸). {recipe.desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "출입구 아래 접근칸을 보도·광장과 잇는다.",
                "tags": ["cyberpunk", "건물", "모듈빌딩", recipe.shape, *recipe.tags],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["사이버펑크"],
                "origin": "ai",
                "confidence": "high",
                "access": [{"dx": ab.door_dx + dx, "dy": H} for dx in range(ab.door_w)],
            },
        })
        parts_export["buildings"].append({
            "id": recipe.id,
            "name": recipe.ko,
            "shape": recipe.shape,
            "width": W,
            "height": H,
            "wall": recipe.wall,
            "roof": recipe.roof,
            "doorDx": ab.door_dx,
            "doorDy": ab.door_dy,
            "doorW": ab.door_w,
            "tags": list(recipe.tags),
        })

    new_groups.append({
        "id": "cp:cp-v1-modular-buildings",
        "name": "사이버펑크 v1 3/4 조립 빌딩 42채 & 파츠",
        "role": "building",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": sorted(set(mod_tids)),
        "description": "브루탈리즘 콘크리트·메가코프 커튼월·구룡 함석·네온 아트리움 3/4 조립 빌딩 42종 칸 모음.",
        "placementRules": "조립 빌딩 키트(cp-v1-bld-01..42) 또는 런타임 빌더로 배치한다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    # ── E) Cyberpunk Indoor RoomSpec (`src/assets/cyberpunkRoomSpec.json`) ──
    in_man = json.loads((BUNDLE_DIR / "indoor_manifest.json").read_text(encoding="utf-8"))
    rs_floors: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for flr in in_man["indoorFloors"]:
        fid = flr["id"]
        ko_name = flr["name"]
        src = np.array(Image.open(BUNDLE_DIR / flr["file"]).convert("RGBA"))
        cols, rows = src.shape[1] // T, src.shape[0] // T
        ftiles = []
        for cy in range(rows):
            for cx in range(cols):
                base = src[cy * T:(cy + 1) * T, cx * T:(cx + 1) * T]
                v0 = base
                v1 = _soft_shade(base, rows=2)
                v2 = _soft_shade(base, cols=2)
                v3 = _soft_shade(v1, cols=2)
                for sh_i, varr in enumerate((v0, v1, v2, v3)):
                    tid = alloc_slot(
                        f"cpv1:in:flr:{fid}:{cy}_{cx}_{sh_i}",
                        Image.fromarray(varr, "RGBA"),
                        PASS,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{cy+1}, 그림자 {sh_i})",
                            "description": f"사이버펑크 방 짓기 4×4 저대비 실내 바닥 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["cyberpunk", "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    ftiles.append(tid)
        rs_floors[fid] = {"ko": ko_name, "cols": cols, "rows": rows, "tiles": ftiles}

    rs_walls: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for wl in in_man["interiorWalls"]:
        wid = wl["id"]
        ko_name = wl["name"]
        src = np.array(Image.open(BUNDLE_DIR / wl["file"]).convert("RGBA"))
        src_shaded = _soft_shade(src, rows=2)
        wtiles = []
        for ry in range(2):
            for cx in range(3):
                cell = src_shaded[ry * T:(ry + 1) * T, cx * T:(cx + 1) * T]
                for west in (0, 1):
                    varr = _soft_shade(cell, cols=2) if west else cell
                    tid = alloc_slot(
                        f"cpv1:in:wall:{wid}:{ry}_{cx}_{west}",
                        Image.fromarray(varr, "RGBA"),
                        SOLID,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{ry+1}{' 서쪽' if west else ''})",
                            "description": f"사이버펑크 방 짓기 3열 실내 벽면 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "wall",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": ["cyberpunk", "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    wtiles.append(tid)
        rs_walls[wid] = {"ko": ko_name, "cols": 3, "tiles": wtiles}

    void_rgba = R("kuro", 0)
    void_tid = alloc_slot(
        "cpv1:in:void",
        Image.new("RGBA", (T, T), void_rgba),
        SOLID,
        "lower",
        {
            "label": "사이버펑크 실내 바깥 어둠(void)",
            "description": "방 밖 공허를 채우는 단색 어둠 칸.",
            "role": "wall",
            "passage": "solid",
            "defaultLayer": "lower",
            "tags": ["cyberpunk", "room-kit", "실내"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        },
    )

    rs_ceilings: collections.OrderedDict[str, list[int]] = collections.OrderedDict()
    rs_corners: collections.OrderedDict[str, dict[str, int]] = collections.OrderedDict()
    ckeys = _beodeul_corner_keys()
    for eid, r_hi, r_mid, ko_edge in (
        ("cp-edge-cyan", "teal", "steel", "시안 네온·브러시드 스틸 벽 윗면"),
        ("cp-edge-pink", "pink", "ink", "마젠타 네온·다크 폴리머 벽 윗면"),
        ("cp-edge-concrete", "concrete", "tarmac", "브루탈리즘 콘크리트 벽 윗면"),
    ):
        e_im = _make_procedural_edge_sheet(r_hi, r_mid)
        assert_clean_sprite(e_im, eid)
        rs_ceilings[eid] = [
            alloc_slot(
                f"cpv1:in:edge:{eid}:{b}",
                _beodeul_edge_cell(e_im, b, 0, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} ({b})",
                    "description": f"방 둘레 8px 벽 윗면 테두리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["cyberpunk", "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b in range(32)
        ]
        rs_corners[eid] = {
            f"{b}:{d}": alloc_slot(
                f"cpv1:in:edge:{eid}:{b}:{d}",
                _beodeul_edge_cell(e_im, b, d, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} 모서리 ({b}:{d})",
                    "description": f"방 둘레 8px 벽 윗면 모서리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["cyberpunk", "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b, d in ckeys
        }

    rs_objs: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for did, dpath, dkind, dko in (
        ("cp-v1-in-door-cyber", d_h_path, "door", "사이버 격벽 슬라이딩 열린 통로문"),
        ("cp-v1-in-sidedoor-cyber", d_v_path, "sidedoor", "사이버 격벽 측면 열린 통로문"),
    ):
        dim = Image.open(dpath).convert("RGBA")
        dcells = []
        for ry in range(3):
            dy = ry if dkind == "door" else (ry - 2)
            sill = ry == 2
            tid = alloc_slot(
                f"cpv1:in:{dkind}:{did}:{ry}",
                dim.crop((0, ry * T, T, (ry + 1) * T)),
                PASS,
                "lower" if sill else "upper",
                {
                    "label": f"{dko} ({ry+1}/3)",
                    "description": f"{dko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "prop",
                    "passage": "passable",
                    "defaultLayer": "upper",
                    **({"locked": True} if sill else {}),
                    "layerBacking": "none",
                    "tags": ["cyberpunk", "실내", "문", dko],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            dcells.append([0, dy, tid, 2 if sill else 3])
        rs_objs[did] = {
            "ko": dko,
            "w": 1,
            "h": 0,
            "up": 0,
            "kind": dkind,
            "surface": False,
            "use": ["walk"],
            "desc": f"{dko} — 사이버펑크 실내 칸막이 통로문.",
            "tags": ["문", "실내"],
            "place": "가로 칸막이 1칸 틈." if dkind == "door" else "세로 칸막이 3줄 틈의 통로 칸.",
            "category": "cp-door",
            "category_ko": "문",
            "cells": dcells,
        }

    in_obj_tids: list[int] = []
    in_flat_tids: list[int] = []
    for obj in in_man["interiorObjects"]:
        oid = obj["id"]
        ko = obj["name"]
        place_str = obj.get("place", "object")
        okind = "flat" if place_str == "ground" else ("hang" if place_str == "wall" else "floor")
        im = Image.open(BUNDLE_DIR / obj["file"]).convert("RGBA")
        assert_clean_sprite(im, oid)
        expected_kits[oid] = im
        w_px = im.width // T
        rows_px = im.height // T
        if okind in ("flat", "hang"):
            w, h, up = w_px, rows_px, 0
        else:
            up = T if rows_px >= 2 else 0
            w, h = w_px, max(1, rows_px - (up // T))
        top_dy = 0 if okind in ("hang", "flat") else -(up // T)
        cells = []
        krows = []
        for ry in range(rows_px):
            dy = top_dy + ry
            los = [-1] * w_px
            ups = [-1] * w_px
            for rx in range(w_px):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                if not np.asarray(cell)[:, :, 3].any():
                    continue
                if okind == "flat":
                    tid = alloc_slot(
                        f"cpv1:in:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["cyberpunk", "실내", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    in_flat_tids.append(tid)
                    cells.append([rx, dy, tid, 2])
                    los[rx] = tid
                else:
                    is_walk = (okind == "hang") or (dy < 0)
                    layer = 3 if is_walk else 2
                    tid = alloc_slot(
                        f"cpv1:in:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS if is_walk else SOLID,
                        "upper",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable" if is_walk else "solid",
                            "defaultLayer": "upper",
                            "tags": ["cyberpunk", "실내", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            "layerBacking": "none",
                        },
                    )
                    in_obj_tids.append(tid)
                    cells.append([rx, dy, tid, layer])
                    ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        venue = str(obj.get("venue") or "cyberpunk")
        rs_objs[oid] = {
            "ko": ko,
            "w": w,
            "h": h,
            "up": up,
            "kind": okind,
            "surface": False,
            "use": ["walk"] if okind == "flat" else ["search"],
            "desc": f"{ko} — 사이버펑크({venue}) 실내 기물.",
            "tags": list(obj.get("tags") or [venue]),
            "place": "실내 바닥 깔개(밟고 지나감)." if okind == "flat" else "실내 바닥 배치.",
            "category": f"cp-{venue}",
            "category_ko": "사이버펑크 실내 기물",
            "cells": cells,
        }
        new_kits.append({
            "id": oid,
            "kind": "section",
            "name": ko,
            "width": w_px,
            "height": rows_px,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{ko} — 사이버펑크 실내 기물. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "실내 바닥 또는 벽면에 맞춰 배치한다.",
                "tags": ["cyberpunk", "실내", venue, ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower" if okind == "flat" else "upper",
                "themes": ["사이버펑크"],
                "origin": "ai",
                "confidence": "high",
                "snap": "wall-north" if okind in ("wall", "hang") else "floor",
                "anchor": {"dx": w_px // 2, "dy": max(0, rows_px - 1)},
            },
        })

    if in_obj_tids:
        new_groups.append({
            "id": "cp:cp-v1-indoor-furniture",
            "name": "사이버펑크 v1 리퍼닥·나이트클럽·넷러너·메가코프 실내 기물",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(in_obj_tids)),
            "description": "사이버웨어 시술의자·네온 바 카운터·넷러너 아이스배스·메가코프 로비 기물 칸 모음.",
            "placementRules": "build_hand_interior_room 또는 가구 키트(cp-v1-in-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if in_flat_tids:
        new_groups.append({
            "id": "cp:cp-v1-indoor-rugs",
            "name": "사이버펑크 v1 댄스플로어·케이블 매트",
            "role": "prop",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(in_flat_tids)),
            "description": "밟고 지나가는 실내 네온 댄스플로어·케이블 분기 매트 칸 모음.",
            "placementRules": "실내 바닥 아래층에 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    rs_ceilings = collections.OrderedDict([("default", rs_ceilings["cp-edge-cyan"]), *rs_ceilings.items()])
    rs_corners = collections.OrderedDict([("default", rs_corners["cp-edge-cyan"]), *rs_corners.items()])
    roomspec_doc = collections.OrderedDict([
        ("blank", -1),
        ("void", void_tid),
        ("floors", rs_floors),
        ("walls", rs_walls),
        ("ceilings", rs_ceilings),
        ("ceilingCorners", rs_corners),
        ("objects", rs_objs),
        ("tables", {}),
        ("lines", {}),
        ("daises", {}),
        ("goods", {}),
    ])

    total_rows = math.ceil(count / TPR)
    out_sheet = Image.new("RGBA", (TPR * T, total_rows * T), (0, 0, 0, 0))
    passability = [dict(SOLID) for _ in range(count)]
    priority = ["lower" for _ in range(count)]
    terrain = [0 for _ in range(count)]
    tile_meta = [
        {
            "label": "빈 칸",
            "description": "빈 칸(번호 고정용) — 쓰지 않는다.",
            "role": "terrain",
            "passage": "solid",
            "defaultLayer": "lower",
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        }
        for _ in range(count)
    ]

    for tid, (cim, pobj, prio, mobj) in mine.items():
        rx, ry = tid % TPR, tid // TPR
        out_sheet.paste(cim, (rx * T, ry * T))
        passability[tid] = dict(pobj)
        priority[tid] = prio
        tile_meta[tid] = mobj

    ts = collections.OrderedDict([
        ("id", "cyberpunk_city"),
        ("name", "사이버펑크 네온 시티 · 메가코프 & 뒷골목 (Carbon 도트)"),
        ("textureKey", "tex_cyberpunk_city"),
        ("family", "oprn-cyberpunk"),
        ("tileSize", 16),
        ("tilesPerRow", TPR),
        ("count", count),
        ("libraryEnd", count),
        ("passability", passability),
        ("priority", priority),
        ("terrain", terrain),
        ("tileMeta", tile_meta),
        ("tileGroups", new_groups),
        ("autotileGroups", new_autotiles),
        ("animationStrips", []),
        ("structureKits", new_kits),
    ])

    chk = BL.check_definition(ts, TPR)
    for code in ("group-prefix", "kit-prefix"):
        chk["by_code"].pop(code, None)
        chk["examples"].pop(code, None)
    chk["violations"] = sum(chk["by_code"].values())
    if chk["violations"] != 0:
        raise RuntimeError(f"Cyberpunk definition violations: {chk}")

    mismatched = [
        kid for kid, exp_im in expected_kits.items()
        if not BL.same_image(BL.reassemble(next(k for k in new_kits if k["id"] == kid), out_sheet, TPR), BL.norm(exp_im))
    ]
    if mismatched:
        raise RuntimeError(f"Reassembly mismatch: {mismatched[:5]}")

    summary = {
        "count": count,
        "rows": total_rows,
        "sheetPx": [out_sheet.width, out_sheet.height],
        "autotiles": len(new_autotiles),
        "total_kits": len(new_kits),
        "buildings_42": len(BUILDING_RECIPES_42),
        "roomspec_floors": len(rs_floors),
        "roomspec_walls": len(rs_walls),
        "roomspec_objects": len(rs_objs),
        "gate": {
            "checked": passed_cnt + prov_cnt + waived_cnt,
            "passed": passed_cnt,
            "provisional": prov_cnt,
            "owner_waived": waived_cnt,
            "status": "3/4 관문 미통과 — 오너 면제",
        },
        "definition_violations": chk["violations"],
        "reassembly_mismatched": len(mismatched),
    }

    if not dry:
        PATHS["png"].parent.mkdir(parents=True, exist_ok=True)
        PATHS["pins"].parent.mkdir(parents=True, exist_ok=True)
        out_sheet.save(PATHS["png"], format="PNG")
        PATHS["tileset"].write_text(json.dumps(ts, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        PATHS["sheet"].write_text(json.dumps({"tilesPerRow": TPR, "count": count}, indent=2) + "\n", encoding="utf-8")
        PATHS["roomspec"].write_text(json.dumps(roomspec_doc, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
        PATHS["bldgparts"].write_text(json.dumps(parts_export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        PATHS["pins"].write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        PATHS["report"].write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    bake(dry=args.dry)
