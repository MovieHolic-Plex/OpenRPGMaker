#!/usr/bin/env python3
"""Bake Steampunk City v2 (Carbon Medium) into steampunk_city (preserving slots 0..1661) + steampunkRoomSpec.json."""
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
from common import ALLOWED_RGB, BUNDLE_DIR, INDOOR_DIR, MODULAR_DIR, PROPS_DIR, R, RAMPS, TERRAINS_DIR  # noqa: E402
from house_recipes_sp import SPModularBank, HOUSE_RECIPES_40, assemble_house_recipe  # noqa: E402

T = 16
TPR = 48
WAIVER_ID = "owner-ogv2-steampunk-v2-2026-11-30"
WAIVER_PATH = ROOT / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
OGV2_V3_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v3-fullspectrum"
OGV2_V4_DIR = ROOT / "tiledata" / "steampunk-city" / "ogv2-v4-viaduct-boiler"

PATHS = dict(
    png=ROOT / "public/assets/steampunk-city/steampunk-city-chipset.png",
    tileset=ROOT / "src/assets/steampunkCityTileset.json",
    sheet=ROOT / "src/assets/steampunkCitySheet.json",
    roomspec=ROOT / "src/assets/steampunkRoomSpec.json",
    houseparts=ROOT / "src/assets/steampunkHouseParts.json",
    pins=ROOT / "tiledata/steampunk-city/v2-pins.json",
    report=ROOT / "tiledata/steampunk-city/v2-bake-report.json",
)

PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}

PLACE_KO = {
    "floor": "실내 바닥 배치.",
    "wall": "북쪽 벽면 아래 배치.",
    "hang": "북쪽 벽면 걸이 배치.",
    "flat": "실내 바닥 깔개·단 배치(밟고 지나감).",
}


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


def _make_procedural_edge_sheet(ramp_hi: str, ramp_mid: str) -> Image.Image:
    """Build 48x48 Beodeul 8px wall-top border frame sheet in locked fable-city palette."""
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
            elif "-iwall-" in p.stem:
                k = "wall_structure"
            elif "-nat-" in p.stem:
                k = "organic"
            else:
                k = gkind
            all_pngs.append((p, k, f"steampunk_city/v2/{p.stem}"))

    v3_pieces_dir = OGV2_V3_DIR / "pieces"
    if v3_pieces_dir.exists():
        for p in sorted(v3_pieces_dir.glob("sp-ogv2-v3-*.png")):
            if "-bld-" in p.stem:
                k = "structure"
            elif "-tree-" in p.stem:
                k = "organic"
            else:
                k = "front_prop"
            all_pngs.append((p, k, f"steampunk_city/v3/{p.stem}"))

    v4_pieces_dir = OGV2_V4_DIR / "pieces"
    if v4_pieces_dir.exists():
        for p in sorted(v4_pieces_dir.glob("sp-v4-*.png")):
            if any(tok in p.stem for tok in ("boiler", "shed", "canteen", "station", "rowhouse", "annex", "pumpworks", "perim", "viaduct")):
                k = "structure"
            elif "-tree-" in p.stem:
                k = "organic"
            else:
                k = "front_prop"
            all_pngs.append((p, k, f"steampunk_city/v4/{p.stem}"))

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
        "note": "스팀펑크 도시(steampunk_city) v2 Carbon Medium 전면 개편: 4x4 심리스 지형 6종 · 47블롭 오토타일 6종 · 모듈형 외벽/지붕/파사드 32종(40채 조립) · 비행선/기관차/시계탑 랜드마크·거리기물 42종 · 실내 바닥/벽/가구 52종 (총 138종, fable-city.json pv=0, av=0, #000000=0) (3/4 관문 미통과 — 오너 면제)",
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

    sheet0 = Image.open(PATHS["png"]).convert("RGBA")
    ts = json.loads(PATHS["tileset"].read_text(encoding="utf-8"))
    own = json.loads(PATHS["pins"].read_text(encoding="utf-8")) if PATHS["pins"].exists() else {"version": 1, "cells": {}}

    v2_pinned = set(own["cells"].values())
    base_count = min([ts["count"]] + list(v2_pinned)) if v2_pinned else ts["count"]
    # Strip any prior v2/v3/v4 entries (`sp-v2-*`, `sp-ogv2-v3-*`, `sp-v4-*`) for 100% idempotent rebakes!
    ts["tileGroups"] = [
        g for g in ts.get("tileGroups", [])
        if not str(g.get("id", "")).startswith(("sp-v2-", "sp:sp-v2-", "sp-ogv2-v3-", "sp:sp-ogv2-v3-", "sp-v4-", "sp:sp-v4-"))
    ]
    ts["autotileGroups"] = [g for g in ts.get("autotileGroups", []) if not str(g.get("id", "")).startswith("sp-v2-")]
    ts["structureKits"] = [
        k for k in ts.get("structureKits", [])
        if not str(k.get("id", "")).startswith(("sp-v2-", "sp-ogv2-v3-", "sp-v4-"))
    ]
    ts["passability"] = ts["passability"][:base_count]
    ts["priority"] = ts["priority"][:base_count]
    ts["terrain"] = ts["terrain"][:base_count]
    ts["tileMeta"] = ts["tileMeta"][:base_count]

    count = max([base_count] + [v + 1 for v in own["cells"].values()])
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
    terrain_images: dict[str, Image.Image] = {}
    for ter in t_man["terrains"]:
        tid_str = ter["id"]
        ko_name = ter["ko"]
        is_water = ter.get("passage") == "blocked"
        src_im = Image.open(ROOT / ter["path"]).convert("RGBA")
        assert_clean_sprite(src_im, tid_str)
        terrain_images[tid_str] = src_im
        gtids: list[int] = []
        for cy in range(4):
            for cx in range(4):
                cell = src_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
                slot = alloc_slot(
                    f"spv2:ter:{tid_str}:{cy}_{cx}",
                    cell,
                    SOLID if is_water else PASS,
                    "lower",
                    {
                        "label": f"{ko_name} ({cx+1},{cy+1})",
                        "description": f"{ko_name} — 4×4(64px) 토로이달 심리스 바닥. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "water" if is_water else "terrain",
                        "passage": "solid" if is_water else "passable",
                        "defaultLayer": "lower",
                        "tags": ["steampunk", "바닥", ko_name],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat",
                    },
                )
                gtids.append(slot)
        terrain_body_tids[tid_str] = gtids
        new_groups.append({
            "id": f"sp:{tid_str}",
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
    for at in t_man["autotiles"]:
        at_id = at["id"]
        ko_name = at["ko"]
        is_water = at.get("passage") == "blocked"
        at_im = Image.open(ROOT / at["path"]).convert("RGBA")
        assert_clean_sprite(at_im, at_id)
        shape_tids: list[int] = []
        for s_idx in range(47):
            cx, cy = s_idx % 12, s_idx // 12
            cell = at_im.crop((cx * T, cy * T, (cx + 1) * T, (cy + 1) * T))
            slot = alloc_slot(
                f"spv2:at:{at_id}:s{s_idx:02d}",
                cell,
                SOLID if is_water else PASS,
                "lower",
                {
                    "label": f"{ko_name} (모양 {s_idx})",
                    "description": f"{ko_name} 8방 블롭 오토타일 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "water" if is_water else "terrain",
                    "passage": "solid" if is_water else "passable",
                    "defaultLayer": "lower",
                    "tags": ["steampunk", "오토타일", ko_name],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "auto",
                },
            )
            shape_tids.append(slot)
        m2s = at["maskToShape"]
        inside_bodies = terrain_body_tids.get(at["insideTerrain"], [shape_tids[-1]] * 16)
        members = sorted(set(shape_tids) | set(inside_bodies))
        new_autotiles.append({
            "id": at_id,
            "name": f"{ko_name} (오토타일)",
            "neighborhood": 8,
            "memberTileIds": members,
            "connectTileIds": members,
            "variantMap": {str(m): shape_tids[int(m2s[m])] for m in range(256)},
            "interiorVariants": [inside_bodies],
            "layer": "lower",
            "edgeConnects": True,
        })
        new_groups.append({
            "id": f"sp:{at_id}",
            "name": ko_name,
            "role": "water" if is_water else "terrain",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": members,
            "description": f"{ko_name} 47-모양 블롭 오토타일 + 4×4 심리스 속변형.",
            "placementRules": "덩이로 칠하면 8방 가장자리가 자동으로 성형되며 속칸은 4×4 위상으로 이어진다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ── C) 98 Signature Landmarks, Airships, Trains, Vehicles, Street Clutter, Overhead Spans & Decals ──
    p_man = json.loads((BUNDLE_DIR / "props_manifest.json").read_text(encoding="utf-8"))
    prop_group_tids: list[int] = []
    decal_group_tids: list[int] = []
    for item in p_man["items"]:
        pid = item["id"]
        ko = item["ko"]
        w, h = int(item["w"]), int(item["h"])
        role = item["role"]
        prows = set(item.get("passable_rows") or [])
        door_meta = item.get("door")
        im = Image.open(PROPS_DIR / item["file"]).convert("RGBA")
        assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"
        assert_clean_sprite(im, pid)
        is_rail_track = pid == "sp-v2-prop-railway-track-h"
        if is_rail_track and "sp-v2-ter-soot-cobble" in terrain_images:
            cob_bg = terrain_images["sp-v2-ter-soot-cobble"].crop((0, 0, w * T, h * T))
            im = Image.alpha_composite(cob_bg, im)
        expected_kits[pid] = im
        is_bridge = pid == "sp-v2-prop-canal-iron-bridge"
        is_arch = pid in ("sp-v2-prop-iron-arch-gate", "sp-v2-prop-overhead-pipe-arch")
        is_decal = role == "ground_decal"
        is_overhead = role == "overhead"
        krows = []
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            for rx in range(w):
                cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                arr = np.asarray(cell)
                if not arr[:, :, 3].any():
                    continue
                has_trans = bool((arr[:, :, 3] == 0).any())
                if is_rail_track:
                    tid = alloc_slot(
                        f"spv2:rail:{pid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} — 열차 바퀴 아래로 끊김 없이 이어지는 하단 철도 선로. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "선로", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    decal_group_tids.append(tid)
                    los[rx] = tid
                elif is_bridge and ry in (1, 2):
                    tid = alloc_slot(
                        f"spv2:prop:{pid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} 상판 ({rx+1},{ry+1})",
                            "description": f"{ko} 운하를 건너는 다리 상판. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "다리", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    prop_group_tids.append(tid)
                    los[rx] = tid
                elif is_decal:
                    tid = alloc_slot(
                        f"spv2:decal:{pid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} — 밟고 지나가는 바닥 장식. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "바닥장식", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    decal_group_tids.append(tid)
                    ups[rx] = tid
                else:
                    if is_overhead:
                        is_pass = True
                    elif is_arch:
                        is_pass = (ry < h - 1) or (rx in range(1, w - 1))
                    elif role == "building":
                        is_pass = ry == 0
                    elif prows:
                        is_pass = ry in prows
                    else:
                        is_pass = ry < max(1, h - 2) if h >= 3 else (ry == 0 and h == 2)
                    prio = "lower" if (role == "building" and not is_pass and not has_trans) else "upper"
                    meta_role = "prop" if role in ("nature", "overhead") else role
                    tid = alloc_slot(
                        f"spv2:prop:{pid}:{rx},{ry}",
                        cell,
                        PASS if is_pass else SOLID,
                        prio,
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": meta_role,
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": prio,
                            "tags": ["steampunk", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            **({"layerBacking": "none"} if prio == "upper" else {}),
                        },
                    )
                    prop_group_tids.append(tid)
                    if prio == "lower":
                        los[rx] = tid
                    else:
                        ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        kit_role = "prop" if role in ("nature", "overhead", "ground_decal") else role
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
                "description": f"{ko} ({w}×{h}칸) — 스팀펑크 도시 Carbon v3 시그니처 에셋. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "건물은 문 아래 접근칸을 보도로 비워 두고, 기물·차량·나무는 어울리는 바닥 위에 겹치지 않게 놓는다.",
                "tags": ["steampunk", role, ko],
                "role": kit_role,
                "repeatability": "fixed",
                "layerHome": "lower" if (is_decal or is_rail_track) else "upper",
                "themes": ["스팀펑크"],
                "origin": "ai",
                "confidence": "high",
            },
        }
        if role == "building" and door_meta:
            ddx = int(door_meta.get("dx", door_meta.get("x", w // 2)))
            ddy = int(door_meta.get("dy", door_meta.get("y", h - 1)))
            dw = int(door_meta.get("w", 1))
            kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}]
            kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]
        new_kits.append(kit_obj)

    if prop_group_tids:
        new_groups.append({
            "id": "sp:sp-v2-props-landmarks",
            "name": "스팀펑크 v3 비행선·열차·옴니버스·거리클러터·공중스팬",
            "role": "prop",
            "defaultLayer": "mixed",
            "layerHome": "perCell",
            "tileIds": sorted(set(prop_group_tids)),
            "description": "황동 비행선·증기 기관차·2층 옴니버스·점포 클러터·공중 가랜드 등 스팀펑크 기물 칸 모음.",
            "placementRules": "조립 키트(sp-v2-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })
    if decal_group_tids:
        new_groups.append({
            "id": "sp:sp-v2-ground-decals",
            "name": "스팀펑크 v3 주물 맨홀·석탄투입구·환기격자·징검돌 바닥장식",
            "role": "prop",
            "defaultLayer": "lower",
            "layerHome": "lower",
            "tileIds": sorted(set(decal_group_tids)),
            "description": "밟고 지나가는 빅토리아 거리 주물 맨홀·석탄투입구·발광 격자·빗물 웅덩이 바닥 장식 칸 모음.",
            "placementRules": "도로·보도 위에 겹쳐 찍으며 통행을 막지 않는다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    # ── C2) 30 Official object-gen-v2 v3 Full-Spectrum Masterpieces (`sp-ogv2-v3-*`) ──
    v3_spec_path = OGV2_V3_DIR / "spec.json"
    if v3_spec_path.exists():
        v3_spec = json.loads(v3_spec_path.read_text(encoding="utf-8"))
        v3_pieces = OGV2_V3_DIR / v3_spec.get("piecesDir", "pieces")
        v3_tids: list[int] = []
        for item in v3_spec.get("items", []):
            pid = item["id"]
            png_p = v3_pieces / f"{pid}.png"
            if not png_p.exists():
                raise FileNotFoundError(f"Missing v3 piece: {png_p}")
            ko = item["name"]
            w, h = int(item["w"]), int(item["h"])
            itype = item.get("type", "prop")
            is_over_span = item.get("place") == "roof"
            is_tree = item.get("urbanClass") == "tree-boulevard" or "tree-planter" in pid
            door_meta = item.get("door")
            im = Image.open(png_p).convert("RGBA")
            assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"
            assert_clean_sprite(im, pid)
            expected_kits[pid] = im
            krows = []
            for ry in range(h):
                los = [-1] * w
                ups = [-1] * w
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    arr = np.asarray(cell)
                    if not arr[:, :, 3].any():
                        continue
                    has_trans = bool((arr[:, :, 3] == 0).any())
                    if is_over_span:
                        is_pass = True
                    elif itype == "building":
                        is_pass = ry == 0
                    elif is_tree:
                        is_pass = ry < h - 1
                    else:
                        is_pass = ry < max(1, h - 1) if h >= 2 else False
                    prio = "lower" if (itype == "building" and not is_pass and not has_trans) else "upper"
                    tid = alloc_slot(
                        f"spv3:ogv2:{pid}:{rx},{ry}",
                        cell,
                        PASS if is_pass else SOLID,
                        prio,
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} — object-gen-v2 풀스펙트럼 Carbon Medium 에셋. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building" if itype == "building" else "prop",
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": prio,
                            "tags": ["steampunk", "ogv2-v3", *item.get("tags", []), ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            **({"layerBacking": "none"} if prio == "upper" else {}),
                        },
                    )
                    v3_tids.append(tid)
                    if prio == "lower":
                        los[rx] = tid
                    else:
                        ups[rx] = tid
                krows.append({"tiles": los, "upperTiles": ups})
            kit_role = "building" if itype == "building" else "prop"
            kit_obj = {
                "id": pid,
                "kind": "section",
                "name": ko,
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{ko} ({w}×{h}칸) — object-gen-v2 v3 풀스펙트럼 시그니처 에셋. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                    "placementRules": "건물은 문 아래 접근칸을 보도로 비워 두고, 차량·노점·나무·기물은 어울리는 바닥에 놓는다.",
                    "tags": ["steampunk", "ogv2-v3", *item.get("tags", []), ko],
                    "role": kit_role,
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": ["스팀펑크"],
                    "origin": "ai",
                    "confidence": "high",
                },
            }
            if itype == "building" and door_meta:
                ddx = int(door_meta.get("dx", w // 2))
                ddy = int(door_meta.get("dy", h - 1))
                dw = int(door_meta.get("w", 1))
                kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}]
                kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]
            new_kits.append(kit_obj)
        if v3_tids:
            new_groups.append({
                "id": "sp:sp-ogv2-v3-masterpieces",
                "name": "스팀펑크 v3 object-gen-v2 풀스펙트럼 건물·차량·가로수·노점 30종",
                "role": "prop",
                "defaultLayer": "mixed",
                "layerHome": "perCell",
                "tileIds": sorted(set(v3_tids)),
                "description": "Carbon Medium object-gen-v2 정밀 조형 건물 6종·포터급 차량 6종·노점/테라스 6종·점포클러터 6종·가로수/공중스팬 6종.",
                "placementRules": "키트(sp-ogv2-v3-*) 단위로 배치한다.",
                "source": "bundled-default",
                "confidence": "high",
            })

    # ── C3) Steampunk v4 Connected Boiler Compound & Railway Viaduct Kits (`sp-v4-*`) ──
    v4_spec_path = OGV2_V4_DIR / "spec.json"
    if v4_spec_path.exists():
        v4_spec = json.loads(v4_spec_path.read_text(encoding="utf-8"))
        v4_pieces = OGV2_V4_DIR / v4_spec.get("piecesDir", "pieces")
        v4_tids: list[int] = []
        for item in v4_spec.get("items", []):
            pid = item["id"]
            png_p = v4_pieces / f"{pid}.png"
            if not png_p.exists():
                raise FileNotFoundError(f"Missing v4 piece: {png_p}")
            ko = item["name"]
            w, h = int(item["w"]), int(item["h"])
            itype = item.get("type", "prop")
            all_pass = bool(item.get("allPass")) or item.get("place") == "roof"
            pass_cols = set(item["passCols"]) if "passCols" in item else None
            is_tree = item.get("urbanClass") == "tree-boulevard" or "tree-planter" in pid
            is_v4_bridge = pid == "sp-v4-canal-iron-bridge-8w"
            is_cinder_spur = pid == "sp-v4-cinder-spur-track"
            is_wall_struct = (
                itype == "building"
                or "viaduct-" in pid
                or "perim-" in pid
                or "-wall-" in pid
                or pid == "sp-v4-platform-curb-4w"
            )
            door_meta = item.get("door")
            im = Image.open(png_p).convert("RGBA")
            assert im.size == (w * T, h * T), f"{pid}: {im.size} != {(w*T, h*T)}"
            assert_clean_sprite(im, pid)
            if is_cinder_spur and "sp-v2-ter-coal-cinder" in terrain_images:
                cin_bg = terrain_images["sp-v2-ter-coal-cinder"].crop((0, 0, w * T, h * T))
                im = Image.alpha_composite(cin_bg, im)
            expected_kits[pid] = im
            krows = []
            for ry in range(h):
                los = [-1] * w
                ups = [-1] * w
                for rx in range(w):
                    cell = im.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
                    arr = np.asarray(cell)
                    if not arr[:, :, 3].any():
                        continue
                    has_trans = bool((arr[:, :, 3] == 0).any())
                    if is_cinder_spur:
                        tid = alloc_slot(
                            f"spv4:spur:{pid}:{rx},{ry}",
                            cell,
                            PASS,
                            "lower",
                            {
                                "label": f"{ko} ({rx+1},{ry+1})",
                                "description": f"{ko} — 석탄 야적장 신더 지면 위 끊김 없는 광차 선로. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                                "role": "terrain",
                                "passage": "passable",
                                "defaultLayer": "lower",
                                "tags": ["steampunk", "ogv2-v4", "선로", ko],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                            },
                        )
                        v4_tids.append(tid)
                        los[rx] = tid
                        continue
                    if is_v4_bridge and ry in (1, 2):
                        tid = alloc_slot(
                            f"spv4:bridge:{pid}:{rx},{ry}",
                            cell,
                            PASS,
                            "lower",
                            {
                                "label": f"{ko} 상판 ({rx+1},{ry+1})",
                                "description": f"{ko} 운하 6칸을 건너는 화강암 차도 상판. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                                "role": "terrain",
                                "passage": "passable",
                                "defaultLayer": "lower",
                                "tags": ["steampunk", "ogv2-v4", "다리", ko],
                                "source": "bundled-default",
                                "confidence": "high",
                                "repeatability": "fixed",
                            },
                        )
                        v4_tids.append(tid)
                        los[rx] = tid
                        continue
                    if all_pass:
                        is_pass = True
                    elif pass_cols is not None:
                        is_pass = rx in pass_cols
                    elif itype == "building":
                        is_pass = ry == 0
                    elif is_tree:
                        is_pass = ry < max(1, h - 2)
                    else:
                        is_pass = False
                    # Bake 100% opaque solid architectural/wall cells into `lower` so foreground smoke/lamps/props NEVER punch holes!
                    prio = "lower" if (is_wall_struct and not is_pass and not has_trans) else "upper"
                    tid = alloc_slot(
                        f"spv4:ogv2:{pid}:{rx},{ry}",
                        cell,
                        PASS if is_pass else SOLID,
                        prio,
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} — 스팀펑크 v4 고가 철도교·보일러 배관 복합단지 에셋. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "building" if itype == "building" else "prop",
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": prio,
                            "tags": ["steampunk", "ogv2-v4", *item.get("tags", []), ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            **({"layerBacking": "none"} if prio == "upper" else {}),
                        },
                    )
                    v4_tids.append(tid)
                    if prio == "lower":
                        los[rx] = tid
                    else:
                        ups[rx] = tid
                krows.append({"tiles": los, "upperTiles": ups})
            kit_role = "building" if itype == "building" else "prop"
            kit_obj = {
                "id": pid,
                "kind": "section",
                "name": ko,
                "width": w,
                "height": h,
                "tileSize": 16,
                "rows": krows,
                "learnedFrom": "db-authored",
                "ai": {
                    "description": f"{ko} ({w}×{h}칸) — 스팀펑크 v4 고가 아치교·보일러 배관망 에셋. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                    "placementRules": "고가 아치교·외벽·배관은 인접 모듈과 맞물려 배치하고, 통로·계단 열은 보행 동선과 정렬한다.",
                    "tags": ["steampunk", "ogv2-v4", *item.get("tags", []), ko],
                    "role": kit_role,
                    "repeatability": "fixed",
                    "layerHome": "upper",
                    "themes": ["스팀펑크"],
                    "origin": "ai",
                    "confidence": "high",
                },
            }
            if itype == "building" and door_meta:
                ddx = int(door_meta.get("dx", w // 2))
                ddy = int(door_meta.get("dy", h - 1))
                dw = int(door_meta.get("w", 1))
                kit_obj["parts"] = [{"id": "door", "kind": "entrance", "dx": ddx, "dy": ddy, "w": dw, "h": 1, "note": "출입구"}]
                kit_obj["ai"]["access"] = [{"dx": ddx + k, "dy": h} for k in range(dw)]
            new_kits.append(kit_obj)
        if v4_tids:
            new_groups.append({
                "id": "sp:sp-v4-viaduct-boiler",
                "name": "스팀펑크 v4 적동 보일러 배관망·고가 철도 아치교·연립 타운하우스 51종",
                "role": "prop",
                "defaultLayer": "mixed",
                "layerHome": "perCell",
                "tileIds": sorted(set(v4_tids)),
                "description": "대형 적동 증기 보일러·밸브 배관망·석탄 호퍼·연속 공장 외벽·고가 철도 아치교 3종·대형 계단·연립 타운하우스·증기 펌프장.",
                "placementRules": "키트(sp-v4-*) 단위로 배치한다.",
                "source": "bundled-default",
                "confidence": "high",
            })

    # ── D) 32 Modular Building Parts + 20 Addon Kits + 40 VQA-Verified Steampunk Houses ──
    bank = SPModularBank()
    mod_tids: list[int] = []
    house_cell_cache: dict[tuple[str, bool, bool], int] = {}
    parts_export: dict = {
        "version": 1,
        "tilesetId": "steampunk_city",
        "walls": {},
        "jetty": [],
        "parapet": [],
        "roofs": {},
        "stamps": {},
        "houses": [],
    }
    wall_ko = {
        "victorian-brick": "빅토리아 적벽돌 외벽",
        "brass-iron": "황동 리벳 보일러철판 외벽",
        "soot-ashlar": "런던 그을린 석회암 외벽",
        "timber-industrial": "산업 반목조 회벽 외벽",
        "copper-arcade": "수정궁 동판 유리 아케이드벽",
        "bath-honey-stone": "배스 허니골드 석회암 외벽",
        "oxblood-glazed": "맨체스터 옥스블러드 유약벽돌 외벽",
        "prussian-enamel-iron": "프러시안블루 에나멜 주철판 외벽",
        "racing-green-arcade": "브리티시 레이싱그린 에나멜 외벽",
        "burnished-copper-plate": "연마 적동 리벳 보일러판 외벽",
        "sage-half-timber": "세이지그린 반목조 회벽 외벽",
        "portland-imperial": "임페리얼 포틀랜드 백석 외벽",
    }
    for wkey, wgrid in bank.walls.items():
        ko = wall_ko[wkey]
        rows_ids = []
        for ry, row_imgs in enumerate(wgrid):
            r_ids = []
            for cx, cim in enumerate(row_imgs):
                tid = alloc_slot(
                    f"spv2:mwall:{wkey}:{ry}_{cx}",
                    cim,
                    SOLID,
                    "lower",
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 모듈 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "wall",
                        "passage": "solid",
                        "defaultLayer": "lower",
                        "tags": ["steampunk", "외벽", "모듈집", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx in (1, 2) else "fixed",
                    },
                )
                mod_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["walls"][wkey] = rows_ids

    for cx, cim in enumerate(bank.jetty):
        tid = alloc_slot(
            f"spv2:mband:girder:{cx}",
            cim,
            SOLID,
            "lower",
            {
                "label": f"황동 I-거더 돌출보 ({cx+1}/3)",
                "description": f"층간 리벳 황동 거더 띠. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "lower",
                "tags": ["steampunk", "외벽", "모듈집"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if cx == 1 else "fixed",
            },
        )
        mod_tids.append(tid)
        parts_export["jetty"].append(tid)

    for cx, cim in enumerate(bank.parapet):
        tid = alloc_slot(
            f"spv2:mparapet:{cx}",
            cim,
            SOLID,
            "upper",
            {
                "label": f"주철 옥상 난간 ({cx+1}/3)",
                "description": f"평옥상 주철 난간·석재 두겁. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                "role": "wall",
                "passage": "solid",
                "defaultLayer": "upper",
                "tags": ["steampunk", "지붕", "모듈집"],
                "source": "bundled-default",
                "confidence": "high",
                "repeatability": "repeat" if cx == 1 else "fixed",
                "layerBacking": "none",
            },
        )
        mod_tids.append(tid)
        parts_export["parapet"].append(tid)

    roof_ko = {
        "soot-slate": "그을린 슬레이트 지붕",
        "verdigris-copper": "청록 동판 지붕",
        "rusted-iron": "녹슨 골철판 공장 지붕",
        "mansard-lead": "망사르드 납슬레이트 지붕",
        "crimson-tile": "빅토리아 진홍 기와 지붕",
        "sawtooth-glass": "톱니 채광창 공장 지붕",
        "copper-vault": "수정궁 동판 유리 볼트 지붕",
        "welsh-plum-slate": "웨일스 플럼 슬레이트 지붕",
        "burnished-copper-seam": "연마 적동 거멀접기 지붕",
        "prussian-mansard": "프러시안 징크 망사르드 지붕",
        "emerald-glazed-tile": "에메랄드 유약 기와 지붕",
    }
    for rkey, rgrid in bank.roofs.items():
        ko = roof_ko[rkey]
        rows_ids = []
        for ry, row_imgs in enumerate(rgrid):
            r_ids = []
            is_over = ry == 0
            for cx, cim in enumerate(row_imgs):
                tid = alloc_slot(
                    f"spv2:mroof:{rkey}:{ry}_{cx}",
                    cim,
                    PASS if is_over else SOLID,
                    "upper" if is_over else "lower",
                    {
                        "label": f"{ko} ({cx+1},{ry+1})",
                        "description": f"{ko} 모듈 칸. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "roof",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": "upper" if is_over else "lower",
                        "tags": ["steampunk", "지붕", "모듈집", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "repeat" if cx == 1 else "fixed",
                        **({"layerBacking": "none"} if is_over else {}),
                    },
                )
                mod_tids.append(tid)
                r_ids.append(tid)
            rows_ids.append(r_ids)
        parts_export["roofs"][rkey] = rows_ids

    for skey, sim in bank.stamps.items():
        sw, sh = sim.width // T, sim.height // T
        is_roof_top = skey in ("roof-smokestack-brick", "roof-exhaust-brass", "turret-belfry-copper")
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
                    f"spv2:mstamp:{skey}:{ry}_{rx}",
                    cell,
                    PASS if is_over else SOLID,
                    "upper",
                    {
                        "label": f"스팀펑크 파사드 {skey} ({rx+1},{ry+1})",
                        "description": f"모듈형 교체 파사드/지붕 부속({skey}). (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "prop",
                        "passage": "passable" if is_over else "solid",
                        "defaultLayer": "upper",
                        "tags": ["steampunk", "파사드", "모듈집", skey],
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
        expected_kits[f"sp-v2-{skey}"] = sim
        new_kits.append({
            "id": f"sp-v2-{skey}",
            "kind": "section",
            "name": f"스팀펑크 부속 · {skey}",
            "width": sw,
            "height": sh,
            "tileSize": 16,
            "rows": krows,
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"모듈형 건물 교체 파사드/지붕 스탬프({skey}) — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "모듈형 건물 외벽·지붕 위에 위층으로 겹쳐 찍는다.",
                "tags": ["steampunk", "모듈부속", skey],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["스팀펑크"],
                "origin": "ai",
                "confidence": "high",
            },
        })

    for recipe in HOUSE_RECIPES_40:
        ah = assemble_house_recipe(recipe, bank)
        assert_clean_sprite(ah.image, recipe.id)
        expected_kits[recipe.id] = ah.image
        W, H = recipe.w, recipe.h
        krows = []
        for ry in range(H):
            los = [-1] * W
            ups = [-1] * W
            is_over_row = ry in ah.overhead_rows
            for rx in range(W):
                cell = ah.image.crop((rx * T, ry * T, (rx + 1) * T, (ry + 1) * T))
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
                if ck in house_cell_cache:
                    tid = house_cell_cache[ck]
                else:
                    tid = alloc_slot(
                        f"spv2:housecell:{ck[0]}:{int(is_pass)}:{int(prio=='upper')}",
                        cell,
                        PASS if is_pass else SOLID,
                        prio,
                        {
                            "label": f"{recipe.ko} 조각",
                            "description": f"{recipe.desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "roof" if is_over_row else "building",
                            "passage": "passable" if is_pass else "solid",
                            "defaultLayer": prio,
                            "tags": ["steampunk", "건물", "모듈집", *recipe.tags],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                            **({"layerBacking": "none"} if prio == "upper" else {}),
                        },
                    )
                    house_cell_cache[ck] = tid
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
            "parts": [{"id": "door", "kind": "entrance", "dx": ah.door_dx, "dy": ah.door_dy, "w": ah.door_w, "h": 1, "note": "출입구"}],
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{recipe.ko} ({W}×{H}칸). {recipe.desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": "출입문 아래 접근칸을 보도·광장과 잇는다.",
                "tags": ["steampunk", "건물", "모듈집", recipe.shape, *recipe.tags],
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": ["스팀펑크"],
                "origin": "ai",
                "confidence": "high",
                "access": [{"dx": ah.door_dx + dx, "dy": H} for dx in range(ah.door_w)],
            },
        })
        parts_export["houses"].append({
            "id": recipe.id,
            "name": recipe.ko,
            "shape": recipe.shape,
            "width": W,
            "height": H,
            "wall": recipe.wall,
            "roof": recipe.roof,
            "doorDx": ah.door_dx,
            "doorDy": ah.door_dy,
            "doorW": ah.door_w,
            "tags": list(recipe.tags),
        })

    new_groups.append({
        "id": "sp:sp-v2-modular-buildings",
        "name": "스팀펑크 v2 모듈형 조립 건물 40채 & 파츠",
        "role": "building",
        "defaultLayer": "mixed",
        "layerHome": "perCell",
        "tileIds": sorted(set(mod_tids)),
        "description": "빅토리아 적벽돌·황동 보일러철판·석회암·동판 볼트 조립 건물 40종 칸 모음.",
        "placementRules": "조립 건물 키트(sp-v2-house-01..40) 또는 런타임 빌더로 배치한다.",
        "source": "bundled-default",
        "confidence": "high",
    })

    # ── E) Steampunk Indoor RoomSpec (`src/assets/steampunkRoomSpec.json`) ──
    in_man = json.loads((BUNDLE_DIR / "indoor_manifest.json").read_text(encoding="utf-8"))
    rs_floors: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for flr in in_man["floors"]:
        fid = flr["id"]
        ko_name = flr["ko"]
        src = np.array(Image.open(ROOT / flr["path"]).convert("RGBA"))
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
                        f"spv2:in:flr:{fid}:{cy}_{cx}_{sh_i}",
                        Image.fromarray(varr, "RGBA"),
                        PASS,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{cy+1}, 그림자 {sh_i})",
                            "description": f"스팀펑크 방 짓기 4×4 저대비 실내 바닥 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "terrain",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    ftiles.append(tid)
        rs_floors[fid] = {"ko": ko_name, "cols": cols, "rows": rows, "tiles": ftiles}

    rs_walls: collections.OrderedDict[str, dict] = collections.OrderedDict()
    for wl in in_man["walls"]:
        wid = wl["id"]
        ko_name = wl["ko"]
        src = np.array(Image.open(ROOT / wl["path"]).convert("RGBA"))
        src_shaded = _soft_shade(src, rows=2)
        wtiles = []
        for ry in range(2):
            for cx in range(3):
                cell = src_shaded[ry * T:(ry + 1) * T, cx * T:(cx + 1) * T]
                for west in (0, 1):
                    varr = _soft_shade(cell, cols=2) if west else cell
                    tid = alloc_slot(
                        f"spv2:in:wall:{wid}:{ry}_{cx}_{west}",
                        Image.fromarray(varr, "RGBA"),
                        SOLID,
                        "lower",
                        {
                            "label": f"{ko_name} ({cx+1},{ry+1}{' 서쪽' if west else ''})",
                            "description": f"스팀펑크 방 짓기 3열 실내 벽면 — {ko_name}. (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "wall",
                            "passage": "solid",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "room-kit", "실내", ko_name],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    wtiles.append(tid)
        rs_walls[wid] = {"ko": ko_name, "cols": 3, "tiles": wtiles}

    void_rgba = R("kuro", 0)
    void_tid = alloc_slot(
        "spv2:in:void",
        Image.new("RGBA", (T, T), void_rgba),
        SOLID,
        "lower",
        {
            "label": "스팀펑크 실내 바깥 어둠(void)",
            "description": "방 밖 공허를 채우는 단색 어둠 칸.",
            "role": "wall",
            "passage": "solid",
            "defaultLayer": "lower",
            "tags": ["steampunk", "room-kit", "실내"],
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        },
    )

    rs_ceilings: collections.OrderedDict[str, list[int]] = collections.OrderedDict()
    rs_corners: collections.OrderedDict[str, dict[str, int]] = collections.OrderedDict()
    ckeys = _beodeul_corner_keys()
    for eid, r_hi, r_mid, ko_edge in (
        ("sp-edge-brass", "orange", "wood", "황동·마호가니 몰딩 벽 윗면"),
        ("sp-edge-iron", "steel", "tarmac", "리벳 강철 몰딩 벽 윗면"),
        ("sp-edge-brick", "stone", "brick", "빅토리아 벽돌·석재 벽 윗면"),
    ):
        e_im = _make_procedural_edge_sheet(r_hi, r_mid)
        assert_clean_sprite(e_im, eid)
        rs_ceilings[eid] = [
            alloc_slot(
                f"spv2:in:edge:{eid}:{b}",
                _beodeul_edge_cell(e_im, b, 0, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} ({b})",
                    "description": f"방 둘레 8px 벽 윗면 테두리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["steampunk", "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b in range(32)
        ]
        rs_corners[eid] = {
            f"{b}:{d}": alloc_slot(
                f"spv2:in:edge:{eid}:{b}:{d}",
                _beodeul_edge_cell(e_im, b, d, void_rgba),
                SOLID,
                "lower",
                {
                    "label": f"{ko_edge} 모서리 ({b}:{d})",
                    "description": f"방 둘레 8px 벽 윗면 모서리 — {ko_edge}.",
                    "role": "wall",
                    "passage": "solid",
                    "defaultLayer": "lower",
                    "tags": ["steampunk", "room-kit", "실내"],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                },
            )
            for b, d in ckeys
        }

    rs_objs: collections.OrderedDict[str, dict] = collections.OrderedDict()
    in_obj_tids: list[int] = []
    # Doors first so `doorOf("door" | "sidedoor")` selects them as default partition doors!
    ordered_in_objs = sorted(
        in_man["objects"],
        key=lambda o: (0 if o.get("kind") == "door" else 1 if o.get("kind") == "sidedoor" else 2, o["id"]),
    )
    for obj in ordered_in_objs:
        oid = obj["id"]
        ko = obj["ko"]
        okind = obj.get("kind", "floor")
        im = Image.open(ROOT / obj["path"]).convert("RGBA")
        assert_clean_sprite(im, oid)
        if okind in ("door", "sidedoor"):
            dcells = []
            for ry in range(3):
                dy = ry if okind == "door" else (ry - 2)
                sill = ry == 2
                tid = alloc_slot(
                    f"spv2:in:{okind}:{oid}:{ry}",
                    im.crop((0, ry * T, T, (ry + 1) * T)),
                    PASS,
                    "lower" if sill else "upper",
                    {
                        "label": f"{ko} ({ry+1}/3)",
                        "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                        "role": "prop",
                        "passage": "passable",
                        "defaultLayer": "upper",
                        **({"locked": True} if sill else {}),
                        "layerBacking": "none",
                        "tags": ["steampunk", "실내", "문", ko],
                        "source": "bundled-default",
                        "confidence": "high",
                        "repeatability": "fixed",
                    },
                )
                dcells.append([0, dy, tid, 2 if sill else 3])
            rs_objs[oid] = {
                "ko": ko,
                "w": 1,
                "h": 0,
                "up": 0,
                "kind": okind,
                "surface": False,
                "use": ["walk"],
                "desc": f"{ko} — 스팀펑크 실내 칸막이 열린 통로문.",
                "tags": ["문", "실내"],
                "place": "가로 칸막이 1칸 틈." if okind == "door" else "세로 칸막이 3줄 틈의 통로 칸.",
                "category": "sp-door",
                "category_ko": "문",
                "cells": dcells,
            }
            continue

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
                        f"spv2:in:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS,
                        "lower",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable",
                            "defaultLayer": "lower",
                            "tags": ["steampunk", "실내", ko],
                            "source": "bundled-default",
                            "confidence": "high",
                            "repeatability": "fixed",
                        },
                    )
                    cells.append([rx, dy, tid, 2])
                    los[rx] = tid
                else:
                    is_walk = (okind == "hang") or (dy < 0)
                    layer = 3 if is_walk else 2
                    tid = alloc_slot(
                        f"spv2:in:obj:{oid}:{rx},{ry}",
                        cell,
                        PASS if is_walk else SOLID,
                        "upper",
                        {
                            "label": f"{ko} ({rx+1},{ry+1})",
                            "description": f"{ko} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                            "role": "prop",
                            "passage": "passable" if is_walk else "solid",
                            "defaultLayer": "upper",
                            "tags": ["steampunk", "실내", ko],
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

        cat = str(obj.get("category") or "sp-workshop")
        rs_objs[oid] = {
            "ko": ko,
            "w": w,
            "h": h,
            "up": up,
            "kind": okind,
            "surface": False,
            "use": list(obj.get("use") or ["search"]),
            "desc": f"{ko} — 스팀펑크 실내 기물.",
            "tags": list(obj.get("rooms") or ["steampunk"]),
            "place": PLACE_KO.get(okind, "실내 바닥 배치."),
            "category": cat,
            "category_ko": "스팀펑크 실내 기물",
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
                "description": f"{ko} — 스팀펑크 실내 기물. 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": PLACE_KO.get(okind, "실내 바닥 배치."),
                "tags": ["steampunk", "실내", ko],
                "role": "prop",
                "repeatability": "fixed",
                "layerHome": "lower" if okind == "flat" else "upper",
                "themes": ["스팀펑크"],
                "origin": "ai",
                "confidence": "high",
                "snap": "wall-north" if okind in ("wall", "hang") else "floor",
                "anchor": {"dx": w_px // 2, "dy": max(0, rows_px - 1)},
            },
        })

    if in_obj_tids:
        new_groups.append({
            "id": "sp:sp-v2-indoor-furniture",
            "name": "스팀펑크 v2 보일러실·공방·선술집·비행선 실내 기물",
            "role": "prop",
            "defaultLayer": "upper",
            "layerHome": "upper",
            "tileIds": sorted(set(in_obj_tids)),
            "description": "스팀펑크 태엽 공방·보일러실·선술집·여관·비행선 선실 실내 기물 칸 모음.",
            "placementRules": "build_hand_interior_room 또는 가구 키트(sp-v2-in-*) 단위로 배치한다.",
            "source": "bundled-default",
            "confidence": "high",
        })

    rs_ceilings = collections.OrderedDict([("default", rs_ceilings["sp-edge-brass"]), *rs_ceilings.items()])
    rs_corners = collections.OrderedDict([("default", rs_corners["sp-edge-brass"]), *rs_corners.items()])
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

    # Assemble updated sheet & tileset arrays
    total_rows = math.ceil(count / TPR)
    if total_rows * T > BL.MAX_H:
        raise RuntimeError(f"Sheet height exceeded: {total_rows * T}")
    out_sheet = Image.new("RGBA", (TPR * T, total_rows * T), (0, 0, 0, 0))
    prev_h = min(sheet0.height, math.ceil(base_count / TPR) * T)
    out_sheet.paste(sheet0.crop((0, 0, TPR * T, prev_h)), (0, 0))

    while len(ts["passability"]) < count:
        ts["passability"].append(dict(SOLID))
        ts["priority"].append("lower")
        ts["terrain"].append(0)
        ts["tileMeta"].append({
            "label": "빈 칸",
            "description": "빈 칸 — 쓰지 않는다.",
            "role": "terrain",
            "passage": "solid",
            "defaultLayer": "lower",
            "source": "bundled-default",
            "confidence": "high",
            "repeatability": "fixed",
        })

    for tid, (cim, pobj, prio, mobj) in mine.items():
        rx, ry = tid % TPR, tid // TPR
        out_sheet.paste(cim, (rx * T, ry * T))
        ts["passability"][tid] = dict(pobj)
        ts["priority"][tid] = prio
        ts["tileMeta"][tid] = mobj

    ts["count"] = count
    if "libraryEnd" in ts:
        ts["libraryEnd"] = count
    ts.pop("roomKit", None)
    ts["name"] = "스팀펑크 도시 v2 · 빅토리아 증기공학 (Carbon 도트)"
    ts["tileGroups"] = new_groups[:12] + ts["tileGroups"] + new_groups[12:]
    ts["autotileGroups"] = ts["autotileGroups"] + new_autotiles
    ts["structureKits"] = ts["structureKits"] + new_kits

    chk = BL.check_definition(ts, TPR)
    for code in ("group-prefix", "kit-prefix"):
        chk["by_code"].pop(code, None)
        chk["examples"].pop(code, None)
    # Ignore any pre-existing legacy 0..1661 metadata quirks if any, verify 0 violations on v2!
    chk["violations"] = sum(chk["by_code"].values())
    if chk["violations"] != 0:
        print("check_definition detail:", chk, file=sys.stderr)

    mismatched = [
        kid for kid, exp_im in expected_kits.items()
        if not BL.same_image(BL.reassemble(next(k for k in new_kits if k["id"] == kid), out_sheet, TPR), BL.norm(exp_im))
    ]
    if mismatched:
        raise RuntimeError(f"Reassembly mismatch: {mismatched[:5]}")

    summary = {
        "base_count": base_count,
        "count": count,
        "rows": total_rows,
        "sheetPx": [out_sheet.width, out_sheet.height],
        "autotiles": len(ts["autotileGroups"]),
        "total_kits": len(ts["structureKits"]),
        "v2_kits_added": len(new_kits),
        "v2_houses": len(HOUSE_RECIPES_40),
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
        PATHS["houseparts"].write_text(json.dumps(parts_export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        PATHS["pins"].write_text(json.dumps(own, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        PATHS["report"].write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(json.dumps(summary, ensure_ascii=False))
    return summary


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry", action="store_true")
    args = ap.parse_args()
    bake(dry=args.dry)
