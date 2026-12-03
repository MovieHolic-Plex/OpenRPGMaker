#!/usr/bin/env python3
"""building-gen combine engine — Archetype x Kit planner, assembler, and verifier.

Reuses the locked palettes, 71+ architectural kit parts, structural gates (A1-A16),
and ramp-preserving cast shadow pipeline from `src/harnesses/building-kit/`.

Core abstractions:
  - Kit:       Locked biome palette + reusable 16px roof/wall/band/opening parts.
  - Archetype: Parameterized structural massing template (1-5 masses, depth-layered).
  - Blueprint: Concrete Archetype x Kit x Opening recipe assembled into 1x PNG + walkGrid.
  - Pack:      oprn-store-pack/1 bundle compiled by `pack.py`.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[3]
KIT_DIR = REPO / "src/harnesses/building-kit"
EXP_DIR = KIT_DIR / "rounds/wall_expansion"

if str(KIT_DIR) not in sys.path:
    sys.path.insert(0, str(KIT_DIR))
if str(EXP_DIR) not in sys.path:
    sys.path.insert(0, str(EXP_DIR))

import assemble  # noqa: E402
import build_64  # noqa: E402
import dot  # noqa: E402

THEMES = ("fantasy-kingdom", "beodeul-noble", "desert-oasis", "northern-snow")

THEME_BACKDROP = {
    "fantasy-kingdom": "grass",
    "beodeul-noble": "grass",
    "desert-oasis": "sand",
    "northern-snow": "snow",
}

# =============================================================================
# MATERIAL KITS (13 thematic material kits spanning all 4 biomes & 8 groups)
# =============================================================================
MATERIAL_KITS: list[dict[str, Any]] = [
    {
        "id": "fk_castle_royal",
        "title": "왕립 성채 석조",
        "theme": "fantasy-kingdom",
        "group": "COLOSSAL",
        "lines": ["B", "A"],
        "roofs_crenel": ["roof.castle.crenel.grand", "roof.castle.crenel"],
        "roofs_hip": ["roof.hip"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.castle.mega_gate", "wall.castle.keep", "wall.castle.arcade", "wall.castle.buttress"],
        "walls_upper": ["wall.castle.keep.upper", "wall.castle.buttress"],
        "walls_tower": ["wall.castle.tower", "wall.castle.buttress"],
        "band": None,
        "gates": [("extra.gate.colossal_3x3", 3, 3), ("extra.gate.cathedral_3x2", 3, 2), None],
        "upper_wins": [None],
        "chimney": False,
    },
    {
        "id": "fk_castle_obsidian",
        "title": "흑요 마왕성",
        "theme": "fantasy-kingdom",
        "group": "COLOSSAL",
        "lines": ["B"],
        "roofs_crenel": ["roof.castle.crenel.dark"],
        "roofs_hip": ["roof.hip"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.castle.obsidian"],
        "walls_upper": ["wall.castle.obsidian.upper"],
        "walls_tower": ["wall.castle.obsidian.upper"],
        "band": None,
        "gates": [("extra.gate.obsidian_3x2", 3, 2), ("extra.gate.colossal_3x3", 3, 3), None],
        "upper_wins": [None],
        "chimney": False,
    },
    {
        "id": "fk_cathedral_gothic",
        "title": "고딕 대성당",
        "theme": "fantasy-kingdom",
        "group": "CATHEDRAL_ARCANE",
        "lines": ["A", "B"],
        "roofs_crenel": ["roof.castle.crenel", "roof.castle.crenel.grand"],
        "roofs_hip": ["roof.hip"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.cathedral.rose", "wall.castle.buttress"],
        "walls_upper": ["wall.cathedral.rose.upper", "wall.castle.keep.upper"],
        "walls_tower": ["wall.cathedral.tower", "wall.castle.tower"],
        "band": None,
        "gates": [("extra.gate.cathedral_3x2", 3, 2), None],
        "upper_wins": [("extra.win.cathedral_rose_3x2", 3, 2), None],
        "chimney": False,
    },
    {
        "id": "fk_arcane_academy",
        "title": "마법 아카데미",
        "theme": "fantasy-kingdom",
        "group": "CATHEDRAL_ARCANE",
        "lines": ["A", "B"],
        "roofs_crenel": ["roof.castle.crenel", "roof.castle.crenel.dark"],
        "roofs_hip": ["roof.hip"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.arcane.rune", "wall.stone"],
        "walls_upper": ["wall.arcane.rune.upper", "wall.castle.keep.upper"],
        "walls_tower": ["wall.arcane.tower"],
        "band": None,
        "gates": [("extra.gate.arcane_3x2", 3, 2), None],
        "upper_wins": [("extra.win.arcane_orrery_3x2", 3, 2), None],
        "chimney": False,
    },
    {
        "id": "fk_brick_town",
        "title": "적벽돌 상가·시계관",
        "theme": "fantasy-kingdom",
        "group": "BRICK_TUDOR",
        "lines": ["A", "B"],
        "roofs_crenel": [],
        "roofs_hip": ["roof.hip"],
        "roof_low": "roof.hip.low",
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.brick.red", "wall.brick.clock", "wall.stone"],
        "walls_upper": ["wall.brick.red.upper", "wall.tudor.dark", "wall.storey"],
        "walls_tower": ["wall.brick.clock", "wall.castle.tower"],
        "band": None,
        "gates": [("extra.gate.guild_arch_2x2", 2, 2), None],
        "upper_wins": [("extra.win.guild_bay_2x2", 2, 2), None],
        "chimney": True,
    },
    {
        "id": "fk_tudor_guild",
        "title": "튜더 반목조·길드관",
        "theme": "fantasy-kingdom",
        "group": "BRICK_TUDOR",
        "lines": ["A", "B"],
        "roofs_crenel": [],
        "roofs_hip": ["roof.hip"],
        "roof_low": "roof.hip.low",
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.timber", "wall.stone", "wall.tudor.dark"],
        "walls_upper": ["wall.tudor.dark", "wall.storey", "wall.timber"],
        "walls_tower": ["wall.castle.tower"],
        "band": None,
        "gates": [("extra.gate.guild_arch_2x2", 2, 2), None],
        "upper_wins": [("extra.win.guild_bay_2x2", 2, 2), None],
        "chimney": True,
    },
    {
        "id": "fk_garrison_fort",
        "title": "수비대 보루·목책 요새",
        "theme": "fantasy-kingdom",
        "group": "GARRISON",
        "lines": ["A", "B"],
        "roofs_crenel": ["roof.castle.crenel", "roof.castle.crenel.grand"],
        "roofs_hip": ["roof.hip"],
        "roof_low": "roof.hip.low",
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.timber.fort", "wall.castle.arcade", "wall.castle.keep"],
        "walls_upper": ["wall.timber.hoard", "wall.castle.keep.upper"],
        "walls_tower": ["wall.castle.tower", "wall.timber.hoard"],
        "band": None,
        "gates": [("extra.gate.guild_arch_2x2", 2, 2), ("extra.gate.colossal_3x3", 3, 3), None],
        "upper_wins": [None],
        "chimney": False,
    },
    {
        "id": "bn_noble_marble",
        "title": "귀족 백대리석 궁정",
        "theme": "beodeul-noble",
        "group": "NOBLE",
        "lines": ["A"],
        "roofs_crenel": [],
        "roofs_hip": ["roof.noble.mansard_iron", "roof.noble.dome_gold", "roof.mansard"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.noble.marble.ground", "wall.noble.rustic"],
        "walls_upper": ["wall.noble.marble"],
        "walls_tower": ["wall.noble.marble"],
        "band": "band.noble.balustrade",
        "gates": [("extra.gate.palace_3x2", 3, 2), None],
        "upper_wins": [("extra.win.palladian_3x2", 3, 2), ("extra.win.noble_double_2x2", 2, 2), None],
        "chimney": True,
    },
    {
        "id": "bn_noble_crimson",
        "title": "귀족 진홍 바로크 저택",
        "theme": "beodeul-noble",
        "group": "NOBLE",
        "lines": ["A"],
        "roofs_crenel": [],
        "roofs_hip": ["roof.noble.mansard_iron", "roof.noble.dome_gold", "roof.mansard"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.noble.crimson.ground", "wall.noble.rustic"],
        "walls_upper": ["wall.noble.crimson"],
        "walls_tower": ["wall.noble.crimson"],
        "band": "band.noble.balustrade",
        "gates": [("extra.gate.palace_crimson_3x2", 3, 2), None],
        "upper_wins": [("extra.win.palladian_crimson_3x2", 3, 2), ("extra.win.noble_double_crimson_2x2", 2, 2), None],
        "chimney": True,
    },
    {
        "id": "bn_noble_ivy",
        "title": "담쟁이 석조 별장",
        "theme": "beodeul-noble",
        "group": "NOBLE",
        "lines": ["A"],
        "roofs_crenel": [],
        "roofs_hip": ["roof.mansard", "roof.noble.mansard_iron"],
        "roof_low": None,
        "roof_spire": "roof.spire",
        "walls_ground": ["wall.ivy", "wall.noble.rustic"],
        "walls_upper": ["wall.storey", "wall.noble.marble"],
        "walls_tower": ["wall.ivy"],
        "band": None,
        "gates": [("extra.gate.palace_3x2", 3, 2), None],
        "upper_wins": [("extra.win.noble_double_2x2", 2, 2), None],
        "chimney": True,
    },
    {
        "id": "bn_ancient_ruin",
        "title": "이끼 낀 고대 유적·신전",
        "theme": "beodeul-noble",
        "group": "RUIN",
        "lines": ["A"],
        "roofs_crenel": ["roof.ruin.crenel_mossy"],
        "roofs_hip": ["roof.ruin.mossy_hip"],
        "roof_low": None,
        "roof_spire": None,
        "walls_ground": ["wall.ruin.mossy", "wall.ruin.pillar"],
        "walls_upper": ["wall.ruin.mossy.upper", "wall.ruin.pillar.upper"],
        "walls_tower": ["wall.ruin.mossy.upper", "wall.ruin.pillar.upper"],
        "band": None,
        "gates": [("extra.gate.ruin_temple_3x2", 3, 2), None],
        "upper_wins": [None],
        "chimney": False,
    },
    {
        "id": "do_desert_oasis",
        "title": "사막 오아시스 카스바·술탄궁",
        "theme": "desert-oasis",
        "group": "DESERT",
        "lines": ["A"],
        "roofs_crenel": ["roof.desert.crenel"],
        "roofs_hip": ["roof.desert.dome"],
        "roof_low": None,
        "roof_spire": None,
        "walls_ground": ["wall.desert.kasbah", "wall.desert.bazaar", "wall.desert.sandstone"],
        "walls_upper": ["wall.desert.kasbah.upper", "wall.desert.sandstone.upper"],
        "walls_tower": ["wall.desert.kasbah.upper", "wall.desert.sandstone.upper"],
        "band": None,
        "gates": [("extra.gate.desert_3x2", 3, 2), None],
        "upper_wins": [("extra.win.desert_mashrabiya_3x2", 3, 2), None],
        "chimney": False,
    },
    {
        "id": "ns_northern_snow",
        "title": "설원 북방 장원·빙설 요새",
        "theme": "northern-snow",
        "group": "SNOW",
        "lines": ["A"],
        "roofs_crenel": ["roof.snow.crenel"],
        "roofs_hip": ["roof.snow.steep_hip"],
        "roof_low": None,
        "roof_spire": None,
        "walls_ground": ["wall.snow.fortress", "wall.snow.timber_hall", "wall.snow.brick"],
        "walls_upper": ["wall.snow.fortress.upper", "wall.snow.timber_hall.upper", "wall.snow.brick.upper"],
        "walls_tower": ["wall.snow.fortress.upper", "wall.snow.brick.upper"],
        "band": None,
        "gates": [("extra.gate.snow_3x2", 3, 2), None],
        "upper_wins": [("extra.win.snow_hearth_3x2", 3, 2), None],
        "chimney": False,
    },
]

MATERIAL_KITS_BY_ID = {k["id"]: k for k in MATERIAL_KITS}


# =============================================================================
# WALL LETTER PATTERN HELPERS
# =============================================================================
def _ground_letters(cols: int, has_door: bool, gate_w: int = 0) -> str:
    """Build valid L ... R ground wall letter row with at most one D centered."""
    if cols <= 2:
        return "L R"
    inner = cols - 2
    if not has_door:
        if inner == 1:
            return "L W R"
        if inner == 2:
            return "L W W R"
        if inner == 3:
            return "L W M W R"
        if inner == 4:
            return "L W M M W R"
        if inner == 5:
            return "L W M W M W R"
        mid = ["W" if i % 2 == 0 else "M" for i in range(inner)]
        return " ".join(["L", *mid, "R"])
    # Door row
    mid = ["M"] * inner
    c = inner // 2
    mid[c] = "D"
    if gate_w <= 1:
        for i in range(inner):
            if i != c and (i == 0 or i == inner - 1 or abs(i - c) >= 2):
                mid[i] = "W"
    elif gate_w == 2:
        # Keep adjacent cell M so 2x2 gate seats cleanly
        for i in range(inner):
            if i not in (c, max(0, c - 1), min(inner - 1, c + 1)):
                mid[i] = "W"
    else:
        # 3-wide gate occupies c-1, c, c+1
        for i in range(inner):
            if abs(i - c) > 1:
                mid[i] = "W"
    return " ".join(["L", *mid, "R"])


def _upper_letters(cols: int, win_w: int = 0, band_blank: bool = False) -> str:
    """Build valid L ... R upper wall row."""
    if cols <= 2:
        return "L R"
    inner = cols - 2
    if band_blank or win_w >= 3:
        mid = ["M"] * inner
        c = inner // 2
        if not band_blank:
            for i in range(inner):
                if abs(i - c) > 1:
                    mid[i] = "W"
        return " ".join(["L", *mid, "R"])
    if win_w == 2:
        mid = ["M"] * inner
        c = inner // 2
        for i in range(inner):
            if i not in (c - 1, c, c + 1):
                mid[i] = "W"
        return " ".join(["L", *mid, "R"])
    if inner == 1:
        return "L W R"
    if inner == 2:
        return "L W W R"
    if inner == 3:
        return "L W M W R"
    if inner == 4:
        return "L W M M W R"
    if inner == 5:
        return "L W M W M W R"
    mid = ["W" if i % 2 == 0 else "M" for i in range(inner)]
    return " ".join(["L", *mid, "R"])


def _roof_height_tiles(roof_id: str) -> int:
    if roof_id == "roof.hip.low":
        return 2
    if roof_id == "roof.spire":
        return 4
    return 3


def _gate_extra(gate: tuple[str, int, int] | None, cols: int, storeys: int, roof_id: str, has_band: bool = False) -> list[dict[str, Any]]:
    if not gate:
        return []
    part, gw, gh = gate
    if cols < gw + 2:
        return []
    if gh == 3 and storeys < 2:
        return []
    rh = _roof_height_tiles(roof_id)
    band_rows = 1 if (has_band and storeys >= 2) else 0
    total_h = rh + storeys * 2 + band_rows
    y = total_h - gh
    # Align gate horizontally over center door column (1 + (cols - 2) // 2)
    door_col = 1 + (cols - 2) // 2
    x = door_col - (gw // 2)
    x = max(1, min(cols - 1 - gw, x))
    return [build_64.wex(part, x, y)]


def _upper_win_extra(win: tuple[str, int, int] | None, cols: int, storeys: int, roof_id: str, has_gate_3x3: bool) -> list[dict[str, Any]]:
    if not win or storeys < 2 or has_gate_3x3:
        return []
    part, ww, wh = win
    if cols < ww + 2:
        return []
    rh = _roof_height_tiles(roof_id)
    x = (cols - ww) // 2
    x = max(1, min(cols - 1 - ww, x))
    return [build_64.wex(part, x, rh)]


# =============================================================================
# ARCHETYPES (9 structural massing archetypes)
# =============================================================================
ARCHETYPES: list[dict[str, Any]] = [
    {
        "id": "compact_hall",
        "title": "소형 단일관",
        "masses": 1,
        "cols_range": "5-6",
        "storeys": 1,
        "summary": "1층 단일 본채 (5~6칸), 소형 민가·상점·오두막·사암 주택.",
    },
    {
        "id": "townhouse_2f",
        "title": "2층 본관",
        "masses": 1,
        "cols_range": "5-7",
        "storeys": 2,
        "summary": "2층 단일 본관 (5~7칸), 대형 개구부(2×2/3×2) + 상층 대형 창.",
    },
    {
        "id": "grand_hall_3f",
        "title": "3층 대저택·길드관",
        "masses": 1,
        "cols_range": "6-8",
        "storeys": 3,
        "summary": "3층 웅장한 단일관 (6~8칸), 대형 정문과 다층 창문 열.",
    },
    {
        "id": "l_wing_left",
        "title": "좌측 돌출 익랑 L형",
        "masses": 2,
        "cols_range": "9-11",
        "storeys": 2,
        "summary": "후방 2층 본채(depth=1) + 좌전방 돌출 익랑(depth=0), 램프 보존 투영 그림자.",
    },
    {
        "id": "l_wing_right",
        "title": "우측 돌출 익랑 L형",
        "masses": 2,
        "cols_range": "9-11",
        "storeys": 2,
        "summary": "후방 2층 본채(depth=1) + 우전방 돌출 익랑(depth=0), 비대칭 대저택·여관.",
    },
    {
        "id": "courtyard_palace",
        "title": "대칭 3동 궁전·관문",
        "masses": 3,
        "cols_range": "13-17",
        "storeys": 2,
        "summary": "좌우 대칭 익랑(depth=1) + 중앙 2층 본관(depth=0) + 3×2/3×3 정문.",
    },
    {
        "id": "side_tower_hall",
        "title": "측면 망루·종탑 복합관",
        "masses": 2,
        "cols_range": "7-11",
        "storeys": 3,
        "summary": "본관(depth=0) + 측면 3층 첨탑/보루탑(depth=1), 대장간·종탑·길드 본부.",
    },
    {
        "id": "twin_tower_sanctum",
        "title": "쌍탑 대성당·아카데미",
        "masses": 3,
        "cols_range": "9-15",
        "storeys": 3,
        "summary": "좌우 3층 대칭 쌍탑(첨탑 또는 흉벽 보루) + 중앙 2층 본당과 대문·상층 대형창.",
    },
    {
        "id": "citadel_wall_5mass",
        "title": "5동 대성벽·요새",
        "masses": 5,
        "cols_range": "17-21",
        "storeys": 3,
        "summary": "외곽 성벽(depth=2) + 3층 쌍보루(depth=1) + 중앙 대성문(depth=0) 5동 복합 요새.",
    },
]

ARCHETYPES_BY_ID = {a["id"]: a for a in ARCHETYPES}


def _choose_roofs(kit: dict[str, Any], allow_crenel: bool = True, allow_hip: bool = True) -> list[str]:
    out: list[str] = []
    if allow_hip:
        out.extend(kit["roofs_hip"])
    if allow_crenel:
        out.extend(kit["roofs_crenel"])
    return out


def _recipe_signature(theme: str, line: str, masses: list[dict[str, Any]]) -> str:
    payload = json.dumps({"theme": theme, "line": line, "masses": masses}, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]


def _build_archetype_masses(
    arch_id: str,
    kit: dict[str, Any],
    roof_main: str,
    roof_wing: str,
    wall_g: str,
    wall_u: str,
    gate: tuple[str, int, int] | None,
    uwin: tuple[str, int, int] | None,
    cols_main: int,
    use_band: bool,
    use_chimney: bool,
) -> list[dict[str, Any]] | None:
    """Construct structurally valid masses for an archetype + kit combination."""
    band_id = kit["band"] if use_band and kit.get("band") else None
    has_band = band_id is not None

    # Validate gate fits cols_main
    eff_gate = gate
    if eff_gate and cols_main < eff_gate[1] + 2:
        eff_gate = None

    if arch_id == "compact_hall":
        roof = kit["roof_low"] or roof_main
        if roof == "roof.hip.low" and cols_main < 5:
            return None
        if roof in kit["roofs_hip"] and cols_main < 5:
            return None
        if eff_gate and eff_gate[2] > 2:
            eff_gate = None
        gw = eff_gate[1] if eff_gate else 0
        extras = _gate_extra(eff_gate, cols_main, 1, roof, False)
        if use_chimney and kit["chimney"] and roof != "roof.hip.low":
            extras.append(build_64.ch(cols_main - 2, 0))
        return [
            build_64.rs("main", cols_main, 0, 0, roof, [(wall_g, _ground_letters(cols_main, True, gw))], extras=extras or None)
        ]

    if arch_id == "townhouse_2f":
        if roof_main in kit["roofs_hip"] and cols_main < 5:
            return None
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        eff_uwin = None if (has_3x3 or has_band) else uwin
        if eff_uwin and cols_main < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        extras = _gate_extra(eff_gate, cols_main, 2, roof_main, has_band) + _upper_win_extra(eff_uwin, cols_main, 2, roof_main, has_3x3)
        if use_chimney and kit["chimney"]:
            extras.append(build_64.ch(cols_main - 2, 0))
        return [
            build_64.rs(
                "main",
                cols_main,
                0,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(cols_main, uw, band_blank=has_3x3)),
                    (wall_g, _ground_letters(cols_main, True, gw)),
                ],
                band=band_id,
                extras=extras or None,
            )
        ]

    if arch_id == "grand_hall_3f":
        if cols_main < 6:
            return None
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        eff_uwin = None if has_band else uwin
        if eff_uwin and cols_main < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        extras = _gate_extra(eff_gate, cols_main, 3, roof_main, has_band) + _upper_win_extra(eff_uwin, cols_main, 3, roof_main, False)
        return [
            build_64.rs(
                "main",
                cols_main,
                0,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(cols_main, uw)),
                    (wall_u, _upper_letters(cols_main, 0, band_blank=has_3x3)),
                    (wall_g, _ground_letters(cols_main, True, gw)),
                ],
                band=band_id,
                extras=extras or None,
            )
        ]

    if arch_id in ("l_wing_left", "l_wing_right"):
        wing_cols = 5
        main_cols = max(5, cols_main)
        if eff_gate and eff_gate[2] > 2:
            eff_gate = None
        if eff_gate and wing_cols < eff_gate[1] + 2:
            eff_gate = None
        gw = eff_gate[1] if eff_gate else 0
        wing_roof = kit["roof_low"] or roof_wing
        wing_storeys = 1
        wing_walls = [(wall_g, _ground_letters(wing_cols, True, gw))]
        wing_extras = _gate_extra(eff_gate, wing_cols, wing_storeys, wing_roof, False)

        eff_uwin = None if has_band else uwin
        if eff_uwin and main_cols < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        main_extras = _upper_win_extra(eff_uwin, main_cols, 2, roof_main, False)
        if use_chimney and kit["chimney"]:
            main_extras.append(build_64.ch(main_cols - 2, 0))
        main_walls = [
            (wall_u, _upper_letters(main_cols, uw)),
            (wall_g, _ground_letters(main_cols, False)),
        ]
        if arch_id == "l_wing_left":
            # Left front wing (x=0..4, depth=0) overlaps rear main (x=3..3+main_cols-1, depth=1)
            return [
                build_64.rs("wing", wing_cols, 0, 0, wing_roof, wing_walls, extras=wing_extras or None),
                build_64.rs("main", main_cols, 3, 1, roof_main, main_walls, band=band_id, extras=main_extras or None),
            ]
        # Right front wing
        wx = main_cols - 2
        return [
            build_64.rs("main", main_cols, 0, 1, roof_main, main_walls, band=band_id, extras=main_extras or None),
            build_64.rs("wing", wing_cols, wx, 0, wing_roof, wing_walls, extras=wing_extras or None),
        ]

    if arch_id == "courtyard_palace":
        wing_cols = 5 if roof_wing in kit["roofs_hip"] else 4
        main_cols = max(5, cols_main)
        overlap = 1
        x_main = wing_cols - overlap
        x_rwing = x_main + main_cols - overlap
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        eff_uwin = None if (has_3x3 or has_band) else uwin
        if eff_uwin and main_cols < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        main_extras = _gate_extra(eff_gate, main_cols, 2, roof_main, has_band) + _upper_win_extra(eff_uwin, main_cols, 2, roof_main, has_3x3)
        return [
            build_64.rs("lwing", wing_cols, 0, 1, roof_wing, [(wall_g, _ground_letters(wing_cols, False))]),
            build_64.rs(
                "main",
                main_cols,
                x_main,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(main_cols, uw, band_blank=has_3x3)),
                    (wall_g, _ground_letters(main_cols, True, gw)),
                ],
                band=band_id,
                extras=main_extras or None,
            ),
            build_64.rs("rwing", wing_cols, x_rwing, 1, roof_wing, [(wall_g, _ground_letters(wing_cols, False))]),
        ]

    if arch_id == "side_tower_hall":
        tower_roof = kit["roof_spire"] or (kit["roofs_crenel"][0] if kit["roofs_crenel"] else None)
        if not tower_roof:
            return None
        tower_cols = 2 if tower_roof == "roof.spire" else 4
        tower_wall = kit["walls_tower"][0]
        main_cols = max(5, cols_main)
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        eff_uwin = None if (has_3x3 or has_band) else uwin
        if eff_uwin and main_cols < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        main_extras = _gate_extra(eff_gate, main_cols, 2, roof_main, has_band) + _upper_win_extra(eff_uwin, main_cols, 2, roof_main, has_3x3)
        tower_walls = [
            (tower_wall, _upper_letters(tower_cols)),
            (tower_wall, _upper_letters(tower_cols)),
            (wall_g, _ground_letters(tower_cols, False)),
        ]
        return [
            build_64.rs(
                "main",
                main_cols,
                0,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(main_cols, uw, band_blank=has_3x3)),
                    (wall_g, _ground_letters(main_cols, True, gw)),
                ],
                band=band_id,
                extras=main_extras or None,
            ),
            build_64.rs("tower", tower_cols, main_cols, 1, tower_roof, tower_walls),
        ]

    if arch_id == "twin_tower_sanctum":
        tower_roof = kit["roof_spire"] or (kit["roofs_crenel"][0] if kit["roofs_crenel"] else None)
        if not tower_roof:
            return None
        tower_cols = 2 if tower_roof == "roof.spire" else 4
        tower_wall = kit["walls_tower"][0]
        main_cols = max(5, cols_main)
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        eff_uwin = None if (has_3x3 or has_band) else uwin
        if eff_uwin and main_cols < eff_uwin[1] + 2:
            eff_uwin = None
        uw = eff_uwin[1] if eff_uwin else 0
        main_extras = _gate_extra(eff_gate, main_cols, 2, roof_main, has_band) + _upper_win_extra(eff_uwin, main_cols, 2, roof_main, has_3x3)
        tw_walls = [
            (tower_wall, _upper_letters(tower_cols)),
            (tower_wall, _upper_letters(tower_cols)),
            (wall_g, _ground_letters(tower_cols, False)),
        ]
        # For 2-col spire towers, depth=0 keeps towers flush with nave; for 4-col crenel towers, depth=1 steps behind gatehouse
        tw_depth = 0 if tower_cols == 2 else 1
        return [
            build_64.rs("ltow", tower_cols, 0, tw_depth, tower_roof, tw_walls),
            build_64.rs(
                "main",
                main_cols,
                tower_cols,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(main_cols, uw, band_blank=has_3x3)),
                    (wall_g, _ground_letters(main_cols, True, gw)),
                ],
                band=band_id,
                extras=main_extras or None,
            ),
            build_64.rs("rtow", tower_cols, tower_cols + main_cols, tw_depth, tower_roof, tw_walls),
        ]

    if arch_id == "citadel_wall_5mass":
        if not kit["roofs_crenel"]:
            return None
        wall_roof = kit["roofs_crenel"][-1]
        tow_roof = kit["roofs_crenel"][0]
        main_cols = 5 if cols_main <= 5 else 7
        gw = eff_gate[1] if eff_gate else 0
        has_3x3 = bool(eff_gate and eff_gate[2] == 3)
        gate_extras = _gate_extra(eff_gate, main_cols, 2, roof_main, False)
        return [
            build_64.rs("lwall", 4, 0, 2, wall_roof, [(wall_u, "L W W R"), (wall_g, "L W W R")]),
            build_64.rs("ltow", 4, 4, 1, tow_roof, [(wall_u, "L W W R"), (wall_u, "L W W R"), (wall_g, "L W W R")]),
            build_64.rs(
                "gate",
                main_cols,
                8,
                0,
                roof_main,
                [
                    (wall_u, _upper_letters(main_cols, 0, band_blank=has_3x3)),
                    (wall_g, _ground_letters(main_cols, True, gw)),
                ],
                extras=gate_extras or None,
            ),
            build_64.rs("rtow", 4, 8 + main_cols, 1, tow_roof, [(wall_u, "L W W R"), (wall_u, "L W W R"), (wall_g, "L W W R")]),
            build_64.rs("rwall", 4, 12 + main_cols, 2, wall_roof, [(wall_u, "L W W R"), (wall_g, "L W W R")]),
        ]

    return None


# =============================================================================
# PART CATALOG INSPECTION
# =============================================================================
def list_parts_catalog(theme_filter: str | None = None, kind_filter: str | None = None) -> list[dict[str, Any]]:
    """Return sorted inventory of all loaded architectural parts across themes."""
    entries: list[dict[str, Any]] = []
    themes = [theme_filter] if theme_filter else list(THEMES)
    for theme in themes:
        parts, pal = build_64.load_parts(theme, "A")
        for pid in sorted(parts):
            prefix = pid.split(".", 1)[0]
            kind = prefix if prefix in ("roof", "wall", "extra", "band", "base", "gable") else "other"
            if kind_filter and kind != kind_filter:
                continue
            im = parts[pid]["img"]
            item = parts[pid]["item"]
            entries.append({
                "theme": theme,
                "id": pid,
                "kind": kind,
                "title": item.get("title", pid),
                "widthPx": im.width,
                "heightPx": im.height,
                "pieces": len(item.get("pieces") or []),
                "paletteColors": len(pal.get("allowed") or []),
            })
    return entries


# =============================================================================
# COMBINATORIAL BLUEPRINT PLANNER (200+ deterministic recipes)
# =============================================================================
def generate_candidate_pool(
    *,
    theme_filter: str | None = None,
    group_filter: str | None = None,
    include_baseline: bool = True,
    mode: str = "mixed",
) -> list[dict[str, Any]]:
    """Enumerate all structurally valid, deduplicated Blueprint candidates."""
    seen_sigs: set[str] = set()
    pool: list[dict[str, Any]] = []

    if include_baseline and mode in ("mixed", "baseline"):
        for sp in build_64.SPECS:
            if theme_filter and sp["theme"] != theme_filter:
                continue
            if group_filter and sp["group"].upper() != group_filter.upper():
                continue
            sig = _recipe_signature(sp["theme"], sp["line"], sp["recipe"]["masses"])
            if sig in seen_sigs:
                continue
            seen_sigs.add(sig)
            bp = dict(sp)
            bp["source"] = "baseline-64"
            bp["archetype"] = "curated"
            bp["kit"] = f"baseline_{sp['group'].lower()}"
            bp["signature"] = sig
            pool.append(bp)

    if mode == "baseline":
        return pool

    gen_idx = 0
    for kit in MATERIAL_KITS:
        if theme_filter and kit["theme"] != theme_filter:
            continue
        if group_filter and kit["group"].upper() != group_filter.upper():
            continue
        roofs_all = _choose_roofs(kit, allow_crenel=True, allow_hip=True)
        if not roofs_all:
            continue
        for arch in ARCHETYPES:
            arch_id = arch["id"]
            # Choose representative columns for each archetype
            col_options = [5, 6] if arch_id == "compact_hall" else ([6, 7] if arch_id == "grand_hall_3f" else [5, 7])
            for line in kit["lines"]:
                for roof_main in roofs_all:
                    roof_wing = kit["roofs_hip"][0] if kit["roofs_hip"] else roof_main
                    for wall_g in kit["walls_ground"]:
                        wall_u = kit["walls_upper"][0]
                        for gate in kit["gates"]:
                            for uwin in kit["upper_wins"][:2]:
                                for cols_main in col_options:
                                    for use_band in ([False, True] if kit.get("band") else [False]):
                                        use_chimney = bool(kit["chimney"] and cols_main >= 6 and uwin is None)
                                        masses = _build_archetype_masses(
                                            arch_id,
                                            kit,
                                            roof_main,
                                            roof_wing,
                                            wall_g,
                                            wall_u,
                                            gate,
                                            uwin,
                                            cols_main,
                                            use_band,
                                            use_chimney,
                                        )
                                        if not masses:
                                            continue
                                        sig = _recipe_signature(kit["theme"], line, masses)
                                        if sig in seen_sigs:
                                            continue
                                        seen_sigs.add(sig)
                                        gen_idx += 1
                                        gate_lbl = gate[0].split(".")[-1] if gate else "std"
                                        bid = f"gen_{kit['group'].lower()[:4]}_{arch_id[:8]}_{sig[:6]}"
                                        title = f"{kit['title']} · {arch['title']} ({cols_main}칸/{gate_lbl})"
                                        tag = f"{kit['id']} × {arch_id} · {roof_main} + {wall_g}"
                                        pool.append({
                                            "num": 0,
                                            "id": bid,
                                            "title": title,
                                            "group": kit["group"],
                                            "tag": tag,
                                            "theme": kit["theme"],
                                            "line": line,
                                            "backdrop": THEME_BACKDROP[kit["theme"]],
                                            "source": "combinator",
                                            "archetype": arch_id,
                                            "kit": kit["id"],
                                            "signature": sig,
                                            "recipe": {
                                                "id": bid,
                                                "title": title,
                                                "use": "home",
                                                "masses": masses,
                                            },
                                        })
    return pool


def plan_blueprints(
    *,
    count: int = 240,
    theme_filter: str | None = None,
    group_filter: str | None = None,
    seed: int = 42,
    mode: str = "mixed",
    verify_structure: bool = True,
) -> dict[str, Any]:
    """Deterministically plan `count` diverse, balanced, validated building blueprints."""
    pool = generate_candidate_pool(
        theme_filter=theme_filter,
        group_filter=group_filter,
        include_baseline=(mode in ("mixed", "baseline")),
        mode=mode,
    )
    rng = random.Random(seed)

    # Keep curated baseline first (in canonical order), then round-robin by (group, archetype, kit) for maximum diversity
    baseline = [b for b in pool if b["source"] == "baseline-64"]
    generated = [b for b in pool if b["source"] != "baseline-64"]

    # Bucket generated candidates by group -> archetype
    by_grp_arch: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for bp in generated:
        by_grp_arch.setdefault(bp["group"], {}).setdefault(bp["archetype"], []).append(bp)
    grp_streams: dict[str, list[dict[str, Any]]] = {}
    for grp in sorted(by_grp_arch):
        arch_map = by_grp_arch[grp]
        arch_keys = sorted(arch_map)
        for ak in arch_keys:
            rng.shuffle(arch_map[ak])
        stream: list[dict[str, Any]] = []
        while True:
            added = False
            for ak in arch_keys:
                if arch_map[ak]:
                    stream.append(arch_map[ak].pop())
                    added = True
            if not added:
                break
        grp_streams[grp] = stream

    selected: list[dict[str, Any]] = []
    skipped = 0

    if verify_structure:
        assemble.cast_shadows = build_64.cast_shadows_clean
        kit_cache: dict[tuple[str, str], tuple[dict[str, Any], dict[str, Any]]] = {}

        def _get_kit(t: str, ln: str):
            key = (t, ln)
            if key not in kit_cache:
                kit_cache[key] = build_64.load_parts(t, ln)
            return kit_cache[key]

        def _try_accept(bp: dict[str, Any]) -> dict[str, Any] | None:
            nonlocal skipped
            parts, pal = _get_kit(bp["theme"], bp["line"])
            res = assemble.assemble(
                bp["recipe"], parts, pal, bp["theme"],
                require_gable_front=False, depth_ground=True,
            )
            fails = [c for c in res["checks"] if not c["ok"] and c["level"] == "FAIL"]
            warns = [c for c in res["checks"] if not c["ok"] and c["level"] == "WARN"]
            if res.get("img") is None or fails or warns:
                skipped += 1
                return None
            item = dict(bp)
            item["num"] = len(selected) + 1
            item["width"] = res["width"]
            item["height"] = res["height"]
            return item

        for bp in baseline:
            if len(selected) >= count:
                break
            acc = _try_accept(bp)
            if acc is not None:
                selected.append(acc)

        # Round-robin across groups, pulling until each group yields 1 validated blueprint per pass
        grp_order = sorted(grp_streams)
        while len(selected) < count:
            progress = False
            for grp in grp_order:
                if len(selected) >= count:
                    break
                stream = grp_streams[grp]
                while stream:
                    cand = stream.pop(0)
                    acc = _try_accept(cand)
                    if acc is not None:
                        selected.append(acc)
                        progress = True
                        break
            if not progress:
                break
    else:
        ordered_gen: list[dict[str, Any]] = []
        grp_order = sorted(grp_streams)
        while True:
            added = False
            for grp in grp_order:
                if grp_streams[grp]:
                    ordered_gen.append(grp_streams[grp].pop(0))
                    added = True
            if not added:
                break
        for bp in (baseline + ordered_gen)[:count]:
            item = dict(bp)
            item["num"] = len(selected) + 1
            selected.append(item)

    by_theme = Counter(b["theme"] for b in selected)
    by_group = Counter(b["group"] for b in selected)
    by_source = Counter(b["source"] for b in selected)

    return {
        "schema": "building-gen-plan/1",
        "seed": seed,
        "mode": mode,
        "requested": count,
        "poolSize": len(pool),
        "skippedInvalid": skipped,
        "planned": len(selected),
        "byTheme": dict(sorted(by_theme.items())),
        "byGroup": dict(sorted(by_group.items())),
        "bySource": dict(sorted(by_source.items())),
        "blueprints": selected,
    }


# =============================================================================
# BLUEPRINT ASSEMBLER & PIXEL GATE VERIFIER
# =============================================================================
def build_blueprints(
    blueprints: list[dict[str, Any]],
    out_dir: Path,
    *,
    write_backdrop: bool = True,
    write_sheets: bool = True,
    quiet: bool = False,
) -> dict[str, Any]:
    """Assemble blueprints into 1x PNGs (+ metadata, 2x previews, contact sheets) and run all gates."""
    out_dir.mkdir(parents=True, exist_ok=True)
    assemble.cast_shadows = build_64.cast_shadows_clean

    kit_cache: dict[tuple[str, str], tuple[dict[str, Any], dict[str, Any]]] = {}

    def get_kit(theme: str, line: str):
        key = (theme, line)
        if key not in kit_cache:
            kit_cache[key] = build_64.load_parts(theme, line)
        return kit_cache[key]

    report: list[dict[str, Any]] = []
    mounted_list: list[tuple[dict[str, Any], Image.Image]] = []
    fail_total = 0
    warn_total = 0
    px_bad_total = 0

    for idx, bp in enumerate(blueprints, start=1):
        num = bp.get("num") or idx
        parts, pal = get_kit(bp["theme"], bp["line"])
        res = assemble.assemble(
            bp["recipe"],
            parts,
            pal,
            bp["theme"],
            require_gable_front=False,
            depth_ground=True,
        )
        fails = [c for c in res["checks"] if not c["ok"] and c["level"] == "FAIL"]
        warns = [c for c in res["checks"] if not c["ok"] and c["level"] == "WARN"]
        fail_total += len(fails)
        warn_total += len(warns)

        if res.get("img") is None:
            px_bad_total += 1
            if not quiet:
                print(f"#{num:03d} {bp['id']:36s} [{bp['group']:16s}] FAILED TO ASSEMBLE")
            report.append({
                "num": num,
                "id": bp["id"],
                "title": bp["title"],
                "group": bp["group"],
                "tag": bp.get("tag", ""),
                "theme": bp["theme"],
                "line": bp["line"],
                "source": bp.get("source", "custom"),
                "archetype": bp.get("archetype", "custom"),
                "kit": bp.get("kit", "custom"),
                "ok": False,
                "fails": fails,
                "warns": warns,
            })
            continue

        raw = build_64.to_pil(res["img"])
        raw = build_64.apply_ramp_shadow(raw, res.get("shadow"), pal)
        semi, blk, off_pal, holes = build_64.check_pixels(raw, pal)
        if semi or blk or off_pal or holes:
            px_bad_total += 1

        p1x = out_dir / f"{bp['id']}_1x.png"
        raw.save(p1x)
        sha256 = hashlib.sha256(p1x.read_bytes()).hexdigest()

        p2x_str = None
        if write_backdrop or write_sheets:
            mounted = build_64.mount_backdrop(raw, kind=bp.get("backdrop", THEME_BACKDROP.get(bp["theme"], "grass")), pad=8)
            if write_backdrop:
                m2 = mounted.resize((mounted.width * 2, mounted.height * 2), Image.NEAREST)
                p2x = out_dir / f"{bp['id']}.png"
                m2.save(p2x)
                p2x_str = p2x.name
            if write_sheets:
                mounted_list.append((dict(bp, num=num), mounted))

        ok = (not fails) and (not warns) and not (semi or blk or off_pal or holes)
        if not quiet:
            st = "OK" if ok else f"FAIL={len(fails)} WARN={len(warns)}"
            print(
                f"#{num:03d} {bp['id']:36s} [{bp['group']:16s}] {res['width']:2d}x{res['height']:2d}t  "
                f"{st:6s}  semi={semi} blk={blk} off={off_pal} h={holes}"
            )

        report.append({
            "num": num,
            "id": bp["id"],
            "title": bp["title"],
            "group": bp["group"],
            "tag": bp.get("tag", ""),
            "theme": bp["theme"],
            "line": bp["line"],
            "backdrop": bp.get("backdrop", THEME_BACKDROP.get(bp["theme"], "grass")),
            "source": bp.get("source", "custom"),
            "archetype": bp.get("archetype", "custom"),
            "kit": bp.get("kit", "custom"),
            "width": res["width"],
            "height": res["height"],
            "door": (res.get("kit") or {}).get("door") or res.get("door"),
            "walkGrid": (res.get("kit") or {}).get("walkGrid"),
            "ok": ok,
            "semi": semi,
            "blk": blk,
            "off_pal": off_pal,
            "holes": holes,
            "sha256": sha256,
            "fails": fails,
            "warns": warns,
            "png": p2x_str,
            "png1x": p1x.name,
        })

    (out_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    sheets: list[str] = []
    if write_sheets and mounted_list:
        batch_size = 16
        for b_idx in range(0, len(mounted_list), batch_size):
            chunk = mounted_list[b_idx : b_idx + batch_size]
            a, b = b_idx + 1, b_idx + len(chunk)
            sp = out_dir / f"sheet_batch{(b_idx // batch_size) + 1}_{a:03d}_{b:03d}.png"
            build_64.save_grid_sheet(chunk, cols=4, out_path=sp, scale=2)
            sheets.append(str(sp))
        if len(mounted_list) <= 128:
            master = out_dir / f"sheet_{len(mounted_list)}_master.png"
            build_64.save_grid_sheet(mounted_list, cols=min(8, max(2, len(mounted_list))), out_path=master, scale=1)
            sheets.append(str(master))

    summary = {
        "total": len(report),
        "passed": sum(1 for r in report if r.get("ok")),
        "failTotal": fail_total,
        "warnTotal": warn_total,
        "pxBadTotal": px_bad_total,
        "outDir": str(out_dir),
        "reportPath": str(out_dir / "report.json"),
        "sheets": sheets,
    }
    if not quiet:
        print(
            f"\nTOTAL: {summary['passed']}/{summary['total']} OK | "
            f"FAIL={fail_total} WARN={warn_total} PX_BAD={px_bad_total}"
        )
    return summary


def _resolve_build_file(build_dir: Path, raw_ref: str | None, fallback_name: str) -> Path:
    if raw_ref:
        p = Path(raw_ref)
        if p.is_absolute() and p.exists():
            return p
        cand = build_dir / p
        if cand.exists():
            return cand
        if p.exists():
            return p
        cand_name = build_dir / p.name
        if cand_name.exists():
            return cand_name
    return build_dir / fallback_name


def verify_build_dir(build_dir: Path) -> dict[str, Any]:
    """Re-verify every assembled 1x PNG in `build_dir` against locked theme palettes and pixel invariants."""
    rep_path = build_dir / "report.json"
    if not rep_path.exists():
        raise FileNotFoundError(f"report.json not found in {build_dir}")
    rows = json.loads(rep_path.read_text(encoding="utf-8"))
    pal_cache: dict[str, dict[str, Any]] = {}
    errors: list[dict[str, Any]] = []
    verified = 0

    for r in rows:
        bid = r["id"]
        theme = r["theme"]
        if theme not in pal_cache:
            pal_cache[theme] = dot.palette(theme)
        pal = pal_cache[theme]
        p1x = _resolve_build_file(build_dir, r.get("png1x"), f"{bid}_1x.png")
        if not p1x.exists():
            errors.append({"id": bid, "error": f"missing 1x png: {p1x}"})
            continue
        im = Image.open(p1x).convert("RGBA")
        errs: list[str] = []
        if im.width % 16 != 0 or im.height % 16 != 0:
            errs.append(f"non-16px multiple {im.width}x{im.height}")
        semi, blk, off_pal, holes = build_64.check_pixels(im, pal)
        if semi:
            errs.append(f"semi-transparent={semi}")
        if blk:
            errs.append(f"pure-black={blk}")
        if off_pal:
            errs.append(f"off-palette={off_pal}")
        if holes:
            errs.append(f"enclosed-holes={holes}")
        if r.get("fails"):
            errs.append(f"gate-fails={len(r['fails'])}")
        if errs:
            errors.append({"id": bid, "errors": errs})
        else:
            verified += 1

    return {
        "buildDir": str(build_dir),
        "total": len(rows),
        "verified": verified,
        "failed": len(errors),
        "ok": len(errors) == 0 and verified == len(rows),
        "errors": errors,
    }
