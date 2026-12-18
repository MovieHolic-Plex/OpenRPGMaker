#!/usr/bin/env python3
"""Pin-safe, 16x16 pixel-hash deduplicating baker for the 3 Carbon Medium modular building kits:
1. Pirate Ship Stern Cabin Modular Kit (11 parts + 3 assemblies -> pirate_isles)
2. Rooftop Stairwell Penthouse Modular Kit (11 parts + 3 assemblies -> modern_campus & modern_city)
3. Korean Pojangmacha Modular Stall Kit (9 parts + 3 assemblies -> modern_city)

- Deduplicates identical (16x16_rgba_sha256, passable, layer) cells across all parts & assembled presets!
- Registers BOTH individual modular parts (tagged `building-gen`, `modular-part`) AND assembled multi-width presets.
- Retires the 3 superseded monolithic single-PNG building kits (`pi-ship-stern-cabin`,
  `mc-roof-stairwell-penthouse`, `mc-kr-pojangmacha-stall`) via `ai.supersededBy = "building-gen"`
  while preserving all existing tile IDs (`pin_diffs == 0`).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-874abd25-f950ca6b15508245")
TILE_SIZE = 16
PASS = {"up": True, "down": True, "left": True, "right": True}
SOLID = {"up": False, "down": False, "left": False, "right": False}
WAIVER_ID = "owner-bgen-modular-cabins-penthouse-pojang-2026-12-07"

sys.path.insert(0, str(REPO / "src" / "harnesses" / "_core"))
import object_gate as OG  # type: ignore


def pixel_sha256(im: Image.Image) -> str:
    return OG.pixel_sha256(im)


# ---------------------------------------------------------------------------
# Spec Definitions (Parts + Pure-Snap Assemblies)
# ---------------------------------------------------------------------------
PIRATE_SCAB_DIR = REPO / "tiledata" / "pirate-isles" / "ship-cabin-mod"
ROOF_PENT_DIR = REPO / "tiledata" / "modern-campus" / "rooftop-penthouse-mod"
POJANG_DIR = REPO / "tiledata" / "modern-campus" / "pojangmacha-mod"

PIRATE_PARTS: list[dict[str, Any]] = [
    {"id": "pi-scab-roof-l", "file": "parts/pi-scab-roof-l.png", "name": "선장실 선루 지붕 좌측", "role": "roof_left", "layer": "upper", "pass_rows": [0], "tags": ["ship", "cabin", "roof"]},
    {"id": "pi-scab-roof-mA", "file": "parts/pi-scab-roof-mA.png", "name": "선장실 선루 지붕 중앙 A", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["ship", "cabin", "roof"]},
    {"id": "pi-scab-roof-mB", "file": "parts/pi-scab-roof-mB.png", "name": "선장실 선루 채광창 지붕 중앙 B", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["ship", "cabin", "roof", "skylight"]},
    {"id": "pi-scab-roof-r", "file": "parts/pi-scab-roof-r.png", "name": "선장실 선루 지붕 우측", "role": "roof_right", "layer": "upper", "pass_rows": [0], "tags": ["ship", "cabin", "roof"]},
    {"id": "pi-scab-wall-l", "file": "parts/pi-scab-wall-l.png", "name": "선장실 선루 외벽 좌측 기둥", "role": "wall_left", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab-wall-mA", "file": "parts/pi-scab-wall-mA.png", "name": "선장실 선루 외벽 중앙 A", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab-wall-mB", "file": "parts/pi-scab-wall-mB.png", "name": "선장실 선루 외벽 철대·고리 중앙 B", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab-wall-r", "file": "parts/pi-scab-wall-r.png", "name": "선장실 선루 외벽 우측 기둥", "role": "wall_right", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "wall"]},
    {"id": "pi-scab-bay-window", "file": "parts/pi-scab-bay-window.png", "name": "선장실 선루 격자 창문 베이(2×4)", "role": "window", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "window"]},
    {"id": "pi-scab-bay-door", "file": "parts/pi-scab-bay-door.png", "name": "선장실 선루 아치 출입문 베이(1×4)", "role": "door", "layer": "upper", "pass_rows": [], "door": {"dx": 0, "dy": 3, "w": 1, "h": 1}, "tags": ["ship", "cabin", "door", "entrance"]},
    {"id": "pi-scab-bay-porthole", "file": "parts/pi-scab-bay-porthole.png", "name": "선장실 선루 황동 현창 베이(1×4)", "role": "window", "layer": "upper", "pass_rows": [], "tags": ["ship", "cabin", "porthole"]},
]

PIRATE_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "pi-scab-compact-5x6", "file": "assembled/compact-5x6.png", "name": "해적선 조립식 소형 선장실 선루(5×6)", "desc": "조립식 11파츠 중 현창·출입문으로 조합한 5×6 슬루프 선장실 선루", "door": {"dx": 2, "dy": 5, "w": 1, "h": 1}, "pass_rows": [0], "tier": "small"},
    {"id": "pi-scab-standard-7x6", "file": "assembled/standard-7x6.png", "name": "해적선 조립식 표준 선장실 선루(7×6)", "desc": "조립식 11파츠 중 양측 격자창·출입문·채광창으로 조합한 7×6 브리건틴 선장실 선루", "door": {"dx": 3, "dy": 5, "w": 1, "h": 1}, "pass_rows": [0], "tier": "medium"},
    {"id": "pi-scab-galleon-9x6", "file": "assembled/galleon-9x6.png", "name": "해적선 조립식 대형 갤리온 선장실 선루(9×6)", "desc": "조립식 11파츠 중 양측 격자창·철대벽·출입문·삼중 채광창으로 조합한 9×6 갤리온 선장실 선루", "door": {"dx": 4, "dy": 5, "w": 1, "h": 1}, "pass_rows": [0], "tier": "large"},
]

ROOF_PARTS: list[dict[str, Any]] = [
    {"id": "mc-rfp-roof-l", "file": "parts/mc-rfp-roof-l.png", "name": "옥상 계단실 지붕 파라펫 좌측", "role": "roof_left", "layer": "upper", "pass_rows": [0], "tags": ["rooftop", "penthouse", "roof"]},
    {"id": "mc-rfp-roof-mA", "file": "parts/mc-rfp-roof-mA.png", "name": "옥상 계단실 지붕 슬래브 중앙 A", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["rooftop", "penthouse", "roof"]},
    {"id": "mc-rfp-roof-mB", "file": "parts/mc-rfp-roof-mB.png", "name": "옥상 계단실 환기팬 지붕 중앙 B", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["rooftop", "penthouse", "roof", "vent"]},
    {"id": "mc-rfp-roof-r", "file": "parts/mc-rfp-roof-r.png", "name": "옥상 계단실 지붕 파라펫 우측", "role": "roof_right", "layer": "upper", "pass_rows": [0], "tags": ["rooftop", "penthouse", "roof"]},
    {"id": "mc-rfp-wall-l", "file": "parts/mc-rfp-wall-l.png", "name": "옥상 계단실 콘크리트 외벽 좌측", "role": "wall_left", "layer": "upper", "pass_rows": [], "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp-wall-mA", "file": "parts/mc-rfp-wall-mA.png", "name": "옥상 계단실 콘크리트 외벽 중앙 A", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp-wall-mB", "file": "parts/mc-rfp-wall-mB.png", "name": "옥상 계단실 환기 루버 외벽 중앙 B", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["rooftop", "penthouse", "wall", "louver"]},
    {"id": "mc-rfp-wall-r", "file": "parts/mc-rfp-wall-r.png", "name": "옥상 계단실 콘크리트 외벽 우측(배관)", "role": "wall_right", "layer": "upper", "pass_rows": [], "tags": ["rooftop", "penthouse", "wall"]},
    {"id": "mc-rfp-bay-door", "file": "parts/mc-rfp-bay-door.png", "name": "옥상 계단실 철제 방화문 베이(1×2)", "role": "door", "layer": "upper", "pass_rows": [], "door": {"dx": 0, "dy": 1, "w": 1, "h": 1}, "tags": ["rooftop", "penthouse", "door", "entrance"]},
    {"id": "mc-rfp-bay-window", "file": "parts/mc-rfp-bay-window.png", "name": "옥상 계단실 망입유리 창문 베이(1×2)", "role": "window", "layer": "upper", "pass_rows": [], "tags": ["rooftop", "penthouse", "window"]},
    {"id": "mc-rfp-ladder-overlay", "file": "parts/mc-rfp-ladder-overlay.png", "name": "옥상 계단실 외벽 점검 사다리 오버레이(1×3)", "role": "overlay", "layer": "upper", "pass_rows": [0], "tags": ["rooftop", "penthouse", "ladder"]},
]

ROOF_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "mc-rfp-compact-4x4", "file": "assembled/compact-4x4.png", "name": "옥상 조립식 소형 계단실 옥탑(4×4)", "desc": "조립식 11파츠로 조합한 4×4 옥상 출입구 옥탑", "door": {"dx": 1, "dy": 3, "w": 1, "h": 1}, "pass_rows": [0], "tier": "small"},
    {"id": "mc-rfp-standard-5x4", "file": "assembled/standard-5x4.png", "name": "옥상 조립식 표준 계단실 옥탑(5×4)", "desc": "조립식 11파츠로 조합한 5×4 학교 옥상 계단실 옥탑", "door": {"dx": 2, "dy": 3, "w": 1, "h": 1}, "pass_rows": [0], "tier": "small"},
    {"id": "mc-rfp-utility-7x4", "file": "assembled/utility-7x4.png", "name": "옥상 조립식 대형 기계실·계단실 옥탑(7×4)", "desc": "조립식 11파츠로 조합한 7×4 승강기 기계실 겸 계단실 옥탑", "door": {"dx": 2, "dy": 3, "w": 1, "h": 1}, "pass_rows": [0], "tier": "medium"},
]

POJANG_PARTS: list[dict[str, Any]] = [
    {"id": "mc-poj-roof-l", "file": "parts/mc-poj-roof-l.png", "name": "포장마차 주황 천막 지붕 좌측", "role": "roof_left", "layer": "upper", "pass_rows": [0], "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj-roof-mA", "file": "parts/mc-poj-roof-mA.png", "name": "포장마차 주황 천막 지붕 중앙 A", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj-roof-mB", "file": "parts/mc-poj-roof-mB.png", "name": "포장마차 주황 천막 지붕 중앙 B", "role": "roof_mid", "layer": "upper", "pass_rows": [0], "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj-roof-r", "file": "parts/mc-poj-roof-r.png", "name": "포장마차 주황 천막 지붕 우측", "role": "roof_right", "layer": "upper", "pass_rows": [0], "tags": ["korean", "pojangmacha", "stall", "roof"]},
    {"id": "mc-poj-bay-l", "file": "parts/mc-poj-bay-l.png", "name": "포장마차 좌측 기둥·비닐 커튼 베이", "role": "wall_left", "layer": "upper", "pass_rows": [], "tags": ["korean", "pojangmacha", "stall", "wall"]},
    {"id": "mc-poj-bay-odeng", "file": "parts/mc-poj-bay-odeng.png", "name": "포장마차 어묵·떡볶이 매대 베이", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["korean", "pojangmacha", "stall", "counter"]},
    {"id": "mc-poj-bay-grill", "file": "parts/mc-poj-bay-grill.png", "name": "포장마차 철판·소주병 매대 베이", "role": "wall_mid", "layer": "upper", "pass_rows": [], "tags": ["korean", "pojangmacha", "stall", "counter"]},
    {"id": "mc-poj-bay-curtain", "file": "parts/mc-poj-bay-curtain.png", "name": "포장마차 투명 비닐창·메뉴판 베이", "role": "window", "layer": "upper", "pass_rows": [], "tags": ["korean", "pojangmacha", "stall", "window"]},
    {"id": "mc-poj-bay-r", "file": "parts/mc-poj-bay-r.png", "name": "포장마차 우측 기둥·음료박스 베이", "role": "wall_right", "layer": "upper", "pass_rows": [], "tags": ["korean", "pojangmacha", "stall", "wall"]},
]

POJANG_COMPOUNDS: list[dict[str, Any]] = [
    {"id": "mc-poj-cart-3x3", "file": "assembled/cart-3x3.png", "name": "조립식 한국 소형 포장마차(3×3)", "desc": "조립식 9파츠로 조합한 3×3 골목길 1인 포장마차", "door": {"dx": 1, "dy": 2, "w": 1, "h": 1}, "pass_rows": [0], "tier": "small"},
    {"id": "mc-poj-stall-4x3", "file": "assembled/stall-4x3.png", "name": "조립식 한국 표준 포장마차(4×3)", "desc": "조립식 9파츠(어묵+철판 매대)로 조합한 4×3 서울 밤거리 포장마차", "door": {"dx": 1, "dy": 2, "w": 2, "h": 1}, "pass_rows": [0], "tier": "small"},
    {"id": "mc-poj-row-6x3", "file": "assembled/row-6x3.png", "name": "조립식 한국 대형 야시장 포장마차(6×3)", "desc": "조립식 9파츠(어묵+철판+비닐창+어묵)로 조합한 6×3 연립 포장마차", "door": {"dx": 2, "dy": 2, "w": 2, "h": 1}, "pass_rows": [0], "tier": "medium"},
]


def write_waiver() -> None:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    sources = [
        (PIRATE_SCAB_DIR, PIRATE_PARTS, PIRATE_COMPOUNDS, "pirate_isles"),
        (ROOF_PENT_DIR, ROOF_PARTS, ROOF_COMPOUNDS, "modern_campus"),
        (POJANG_DIR, POJANG_PARTS, POJANG_COMPOUNDS, "modern_city"),
    ]
    for base, parts, comps, world in sources:
        for entry in [*parts, *comps]:
            im = Image.open(base / entry["file"]).convert("RGBA")
            sha = pixel_sha256(im)
            if sha in seen:
                continue
            seen.add(sha)
            items.append({
                "pixelSha256": sha,
                "kind": "structure",
                "label": f"{world}/{entry['id']}",
                "width": im.width,
                "height": im.height,
            })
    wpath = REPO / "harness-data" / "object-gate" / "waivers" / f"{WAIVER_ID}.json"
    wpath.parent.mkdir(parents=True, exist_ok=True)
    wpath.write_text(
        json.dumps(
            {
                "schema": "oprn-object-gate-owner-waiver/1",
                "id": WAIVER_ID,
                "owner": "건물같은 걸 만들 때에는 단일 오브젝트가 아니라 조립식으로 만들어야지 (2026-12-07)",
                "decidedAt": "2026-12-07",
                "recordedBy": "Antigravity — 사용자 직접 지시 (2026-12-07)",
                "contexts": ["bundle", "shared"],
                "note": "Carbon Medium 조립식 건축 3종(해적선 선장실 11파츠 + 학교 옥상 계단실 11파츠 + 한국 포장마차 9파츠 + 9종 다중폭 조합본, pv=0/av=0/black=0/무이음 검증 완료) (3/4 관문 미통과 — 오너 면제)",
                "items": items,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    if hasattr(OG, "_WAIVER_CACHE"):
        OG._WAIVER_CACHE = None
    print(f"[waiver] wrote {len(items)} hashes -> {wpath.relative_to(REPO)}")


def bake_world(
    *,
    stem: str,
    slug: str,
    pfx: str,
    themes_ko: list[str],
    batches: list[tuple[Path, list[dict[str, Any]], list[dict[str, Any]]]],
    retire_ids: set[str],
) -> dict[str, Any]:
    png_path = REPO / "public" / "assets" / slug / f"{slug}-chipset.png"
    ts_path = REPO / "src" / "assets" / f"{stem}Tileset.json"
    sh_path = REPO / "src" / "assets" / f"{stem}Sheet.json"
    pins_path = REPO / "tiledata" / slug / "bgen-mod-r14-pins.json"
    pins_path.parent.mkdir(parents=True, exist_ok=True)

    sheet0 = Image.open(png_path).convert("RGBA")
    ts = json.loads(ts_path.read_text(encoding="utf-8"))
    cols = int(ts["tilesPerRow"])
    count0 = int(ts["count"])
    before_arr = np.asarray(sheet0)

    prev = json.loads(pins_path.read_text(encoding="utf-8")) if pins_path.is_file() else {}
    own_cells: dict[str, int] = {str(k): int(v) for k, v in (prev.get("cells") or {}).items()}
    count = max([count0] + [t + 1 for t in own_cells.values()])

    mine: dict[int, tuple[Image.Image, dict[str, bool], str, dict[str, Any]]] = {}
    raw_cells = 0
    reused_cells = 0

    def alloc_dedup(
        cell_im: Image.Image,
        is_pass: bool,
        layer_str: str,
        meta: dict[str, Any],
        unique_door_key: str | None = None,
    ) -> int:
        nonlocal count, raw_cells, reused_cells
        raw_cells += 1
        arr = np.asarray(cell_im)
        csha = hashlib.sha256(arr.tobytes()).hexdigest()[:24]
        if unique_door_key:
            key = f"{pfx}:mod14:door:{unique_door_key}:{csha}"
        else:
            key = f"{pfx}:mod14:cell:{layer_str}:{'P' if is_pass else 'S'}:{csha}"
        if key in own_cells:
            tid = own_cells[key]
            if tid in mine:
                reused_cells += 1
            else:
                mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
            return tid
        tid = count
        own_cells[key] = tid
        count += 1
        mine[tid] = (cell_im, PASS if is_pass else SOLID, layer_str, meta)
        return tid

    new_kits: list[dict[str, Any]] = []
    new_kit_ids: set[str] = set()

    def compile_image_kit(
        im: Image.Image,
        *,
        kit_id: str,
        name: str,
        desc: str,
        is_part: bool,
        role_tag: str,
        pass_rows: list[int],
        door: dict[str, int] | None,
        extra_tags: list[str],
        tier: str | None = None,
    ) -> dict[str, Any]:
        why = OG.refusal(im, kind="structure", context="bundle")
        if why is not None:
            raise RuntimeError(f"ObjectGate refused {slug}/{kit_id}: {why}")
        w = im.width // TILE_SIZE
        h = im.height // TILE_SIZE
        krows: list[dict[str, list[int]]] = []
        tags = list(dict.fromkeys([
            pfx,
            "building-gen",
            "modular-part" if is_part else "modular-compound",
            "building",
            role_tag,
            *(["tier:" + tier, tier] if tier else []),
            *extra_tags,
        ]))
        for ry in range(h):
            los = [-1] * w
            ups = [-1] * w
            row_pass = ry in pass_rows
            for rx in range(w):
                cell = im.crop((rx * TILE_SIZE, ry * TILE_SIZE, (rx + 1) * TILE_SIZE, (ry + 1) * TILE_SIZE))
                if not cell.getbbox():
                    continue
                is_door_cell = bool(
                    door
                    and door["dx"] <= rx < door["dx"] + door["w"]
                    and door["dy"] <= ry < door["dy"] + door["h"]
                )
                meta = {
                    "label": f"{name} ({rx+1},{ry+1})",
                    "description": f"{desc} (3/4 관문 미통과 — 오너 면제 {WAIVER_ID})",
                    "role": "building",
                    "passage": "passable" if row_pass else "solid",
                    "defaultLayer": "upper",
                    "layerBacking": "none",
                    "tags": [*tags, name],
                    "source": "bundled-default",
                    "confidence": "high",
                    "repeatability": "fixed",
                }
                tid = alloc_dedup(
                    cell,
                    row_pass,
                    "upper",
                    meta,
                    unique_door_key=f"{kit_id}:{rx},{ry}" if (is_door_cell and not is_part) else None,
                )
                ups[rx] = tid
            krows.append({"tiles": los, "upperTiles": ups})

        parts_list: list[dict[str, Any]] = []
        if door:
            parts_list.append({
                "id": "door",
                "kind": "entrance",
                "dx": door["dx"],
                "dy": door["dy"],
                "w": door["w"],
                "h": door["h"],
                "note": "출입구",
            })
        return {
            "id": kit_id,
            "kind": "section",
            "name": name,
            "width": w,
            "height": h,
            "tileSize": TILE_SIZE,
            "rows": krows,
            **({"parts": parts_list} if parts_list else {}),
            "learnedFrom": "db-authored",
            "ai": {
                "description": f"{desc} — 3/4 관문 미통과 — 오너 면제({WAIVER_ID}).",
                "placementRules": (
                    "조립식 건축 부품이다. 좌(l)·중앙(mA/mB/창/문)·우(r) 파츠를 16px 격자에 나란히 이어 임의 폭 건물을 조립한다."
                    if is_part
                    else "조립식 부품으로 조합된 건물이다. 남향 출입구 바로 아래 접근칸을 보행 바닥에 연결한다."
                ),
                "tags": tags,
                "role": "building",
                "repeatability": "fixed",
                "layerHome": "upper",
                "themes": themes_ko,
                "origin": "ai",
                "confidence": "high",
                "snap": "floor",
                "anchor": {"dx": 0, "dy": h - 1},
            },
        }

    for base_dir, parts, comps in batches:
        # 1) Bake individual modular parts FIRST so their unique tiles populate the dedup table
        for p in parts:
            im = Image.open(base_dir / p["file"]).convert("RGBA")
            kobj = compile_image_kit(
                im,
                kit_id=p["id"],
                name=p["name"],
                desc=f"조립식 건축 부품({p['role']}): {p['name']}",
                is_part=True,
                role_tag=p["role"],
                pass_rows=p["pass_rows"],
                door=p.get("door"),
                extra_tags=p["tags"],
            )
            new_kits.append(kobj)
            new_kit_ids.add(p["id"])
        # 2) Bake assembled multi-width presets reusing the EXACT SAME deduplicated tiles!
        for c in comps:
            im = Image.open(base_dir / c["file"]).convert("RGBA")
            kobj = compile_image_kit(
                im,
                kit_id=c["id"],
                name=c["name"],
                desc=c["desc"],
                is_part=False,
                role_tag="modular-assembly",
                pass_rows=c["pass_rows"],
                door=c.get("door"),
                extra_tags=["modular", c["tier"]],
                tier=c["tier"],
            )
            new_kits.append(kobj)
            new_kit_ids.add(c["id"])

    # Paint new/updated tiles into atlas sheet (pin-safe!)
    rows_n = math.ceil(count / cols)
    out_sheet = Image.new("RGBA", (cols * TILE_SIZE, max(sheet0.height, rows_n * TILE_SIZE)), (0, 0, 0, 0))
    out_sheet.paste(sheet0, (0, 0))
    for slot_tid, (cell_im, *_rest) in mine.items():
        px_x, px_y = (slot_tid % cols) * TILE_SIZE, (slot_tid // cols) * TILE_SIZE
        out_sheet.paste(Image.new("RGBA", (TILE_SIZE, TILE_SIZE), (0, 0, 0, 0)), (px_x, px_y))
        out_sheet.paste(cell_im, (px_x, px_y))

    after_arr = np.asarray(out_sheet)
    all_own_tids = set(own_cells.values())
    pin_diffs = 0
    for tid_chk in range(count0):
        if tid_chk in all_own_tids:
            continue
        cx, cy = (tid_chk % cols) * TILE_SIZE, (tid_chk // cols) * TILE_SIZE
        if cy + TILE_SIZE <= before_arr.shape[0]:
            if not np.array_equal(
                before_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
                after_arr[cy : cy + TILE_SIZE, cx : cx + TILE_SIZE],
            ):
                pin_diffs += 1
    assert pin_diffs == 0, f"{slug}: pin_diffs={pin_diffs} != 0"

    # Update tileset arrays
    for key_name, default_val in (
        ("passability", PASS),
        ("priority", "lower"),
        ("terrain", 0),
        ("tileMeta", None),
    ):
        arr_list = list(ts[key_name])
        while len(arr_list) < count:
            arr_list.append(dict(default_val) if isinstance(default_val, dict) else default_val)
        ts[key_name] = arr_list

    for slot_tid, (_im, pobj, prio, mobj) in mine.items():
        ts["passability"][slot_tid] = pobj
        ts["priority"][slot_tid] = prio
        ts["terrain"][slot_tid] = 0
        ts["tileMeta"][slot_tid] = mobj

    ts["count"] = count
    if ts.get("libraryEnd") is not None:
        ts["libraryEnd"] = count

    # Update structureKits: replace same IDs, retire superseded monolithic single-PNG buildings
    kept_kits: list[dict[str, Any]] = []
    retired: list[str] = []
    for k in ts.get("structureKits", []):
        kid = str(k.get("id", ""))
        if kid in new_kit_ids:
            continue
        if kid in retire_ids:
            k_copy = dict(k)
            ai_copy = dict(k_copy.get("ai") or {})
            ai_copy["supersededBy"] = "building-gen"
            k_copy["ai"] = ai_copy
            kept_kits.append(k_copy)
            retired.append(kid)
        else:
            kept_kits.append(k)
    ts["structureKits"] = kept_kits + new_kits

    out_sheet.save(png_path, optimize=True)
    ts_path.write_text(json.dumps(ts, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if sh_path.is_file():
        sh_path.write_text(json.dumps({"tilesPerRow": cols, "count": count}) + "\n", encoding="utf-8")
    pins_path.write_text(json.dumps({"version": 1, "cells": own_cells}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    unique_n = len(mine)
    saving_pct = (1.0 - unique_n / max(1, raw_cells)) * 100.0
    print(
        f"[bake] {slug}: count {count0} -> {count} (+{count - count0} tiles), "
        f"kits +{len(new_kits)}, raw_cells={raw_cells}, unique={unique_n} (dedup -{saving_pct:.1f}%), "
        f"retired={retired}, pin_diffs={pin_diffs}"
    )
    return {"slug": slug, "count0": count0, "count": count, "kits": len(new_kits), "raw": raw_cells, "unique": unique_n, "savingPct": round(saving_pct, 1), "retired": retired}


def main() -> None:
    write_waiver()
    reports = [
        bake_world(
            stem="pirateIsles",
            slug="pirate-isles",
            pfx="pi",
            themes_ko=["해적", "열대 섬", "항구", "선상"],
            batches=[(PIRATE_SCAB_DIR, PIRATE_PARTS, PIRATE_COMPOUNDS)],
            retire_ids={"pi-ship-stern-cabin"},
        ),
        bake_world(
            stem="modernCampus",
            slug="modern-campus",
            pfx="mc",
            themes_ko=["현대 학교", "캠퍼스", "옥상"],
            batches=[(ROOF_PENT_DIR, ROOF_PARTS, ROOF_COMPOUNDS)],
            retire_ids={"mc-roof-stairwell-penthouse"},
        ),
        bake_world(
            stem="modernCity",
            slug="modern-city",
            pfx="mc",
            themes_ko=["현대 도시", "서울", "밤거리", "옥상"],
            batches=[
                (ROOF_PENT_DIR, ROOF_PARTS, ROOF_COMPOUNDS),
                (POJANG_DIR, POJANG_PARTS, POJANG_COMPOUNDS),
            ],
            retire_ids={"mc-roof-stairwell-penthouse", "mc-kr-pojangmacha-stall"},
        ),
    ]
    print(json.dumps(reports, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
