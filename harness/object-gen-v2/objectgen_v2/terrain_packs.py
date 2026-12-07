"""object-gen-v2 Terrain Pack Engine — 47-Blob Roads/Waters/Biomes, 16-Mask Fences/Tracks & 3/4 Cliffs.

Self-contained inside `harness/object-gen-v2/objectgen_v2/` (zero dependency on `building-gen`).
Enforces:
  - Locked `fable-city.json` palette (`pv=0, av=0, #000000=0px`, binary alpha 0|255)
  - Figure-ground calmness budget (`luma_std <= 12.5, mean_grad <= 10.5` for walkable interiors;
    `luma_std <= 9.5, mean_grad <= 8.5` for outer ground) so 24x32 RPG characters pop cleanly
  - Ground-tinted ambient occlusion edges (no pitch-black cartoon outlines around flat paths)
  - 3x live autotile QA sheets with optional 24x32 RPG character sprites stamped directly on top
"""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image

from .palette import TILE_SIZE, load_palette, verify_sprite
from .terrain import CANON_47, canon_mask

SUBREPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PALETTE_PATH = SUBREPO_ROOT / "palettes" / "fable-city.json"
T = TILE_SIZE
CANON_MASKS: tuple[int, ...] = CANON_47
MASKS_16: tuple[int, ...] = tuple(range(16))

_RAMP_CACHE: dict[str, list[tuple[int, int, int, int]]] | None = None


def _hex_rgba(hx: str) -> tuple[int, int, int, int]:
    s = hx.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    global _RAMP_CACHE
    if _RAMP_CACHE is None:
        raw = json.loads(DEFAULT_PALETTE_PATH.read_text(encoding="utf-8"))
        _RAMP_CACHE = {
            name: [_hex_rgba(c) for c in cols]
            for name, cols in raw.get("ramps", {}).items()
        }
    return _RAMP_CACHE


def ramp(name: str) -> list[tuple[int, int, int, int]]:
    return _load_ramps()[name]


def rc(name: str, idx: int) -> tuple[int, int, int, int]:
    r = ramp(name)
    return r[max(0, min(len(r) - 1, idx))]


def _h2(x: int, y: int, seed: int = 0) -> int:
    """Non-periodic 2D hash returning 0..255."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFF


def _set(arr: np.ndarray, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < T and 0 <= y < T:
        arr[y, x] = col


def _fill(arr: np.ndarray, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    arr[max(0, y0):min(T, y1), max(0, x0):min(T, x1)] = col


# Public aliases for pack builder submodules
h2 = _h2
set_px = _set
fill_px = _fill


# ---------------------------------------------------------------------------
# Figure-Ground Calmness & Palette Verification Gate
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TerrainKindBudget:
    max_in_std: float | None
    max_in_grad: float | None
    max_out_std: float | None
    max_out_grad: float | None
    topology: str  # "47-blob" | "16-mask" | "cliff-34" | "prop-kit"


TERRAIN_KIND_BUDGETS: dict[str, TerrainKindBudget] = {
    "road":  TerrainKindBudget(12.5, 10.5, 9.5, 8.5, "47-blob"),
    "biome": TerrainKindBudget(12.5, 10.5, 9.5, 8.5, "47-blob"),
    "water": TerrainKindBudget(20.0, 14.0, 9.5, 8.5, "47-blob"),
    "fence": TerrainKindBudget(None, None, None, None, "16-mask"),
    "track": TerrainKindBudget(None, None, None, None, "16-mask"),
    "cliff": TerrainKindBudget(None, None, None, None, "cliff-34"),
    "prop":  TerrainKindBudget(None, None, None, None, "prop-kit"),
}


def tile_contrast_metrics(img_path: Path) -> tuple[float, float, float]:
    """Return (luma_std, luma_range, mean_neighbor_grad) over opaque pixels."""
    rgba = np.asarray(Image.open(img_path).convert("RGBA"), dtype=np.float32)
    luma = 0.299 * rgba[:, :, 0] + 0.587 * rgba[:, :, 1] + 0.114 * rgba[:, :, 2]
    opaque = rgba[:, :, 3] >= 128
    if not np.any(opaque):
        return 0.0, 0.0, 0.0
    vals = luma[opaque]
    std = float(np.std(vals))
    rng = float(np.max(vals) - np.min(vals))
    gx_mask = opaque[:, 1:] & opaque[:, :-1]
    gy_mask = opaque[1:, :] & opaque[:-1, :]
    gx = np.abs(luma[:, 1:] - luma[:, :-1])[gx_mask]
    gy = np.abs(luma[1:, :] - luma[:-1, :])[gy_mask]
    denom = gx.size + gy.size
    grad = float((gx.sum() + gy.sum()) / denom) if denom > 0 else 0.0
    return std, rng, grad


def verify_terrain_pack_dir(
    folder: Path,
    *,
    kind: str = "road",
    palette_path: Path | str | None = None,
) -> tuple[bool, dict[str, Any], list[str]]:
    """Verify all 16px PNG tiles in `folder` for locked palette, binary alpha, no #000000 & figure-ground calmness."""
    if kind not in TERRAIN_KIND_BUDGETS:
        return False, {}, [f"unknown terrain kind {kind!r} (expected {sorted(TERRAIN_KIND_BUDGETS)})"]
    budget = TERRAIN_KIND_BUDGETS[kind]
    allowed = load_palette(palette_path or DEFAULT_PALETTE_PATH)
    pngs = sorted(p for p in folder.glob("*.png") if not p.stem.endswith("-x4"))
    if not pngs:
        return False, {"tiles": 0}, [f"no PNGs found in {folder}"]

    errors: list[str] = []
    for p in pngs:
        rep = verify_sprite(p, allowed, forbid_pure_black=True)
        if not rep.ok:
            errors.append(f"{p.name}: {'; '.join(rep.errors)}")

    metrics: dict[str, Any] = {"tiles": len(pngs), "kind": kind}
    m255 = folder / "m_255.png"
    if m255.is_file():
        in_std, in_rng, in_grad = tile_contrast_metrics(m255)
        metrics["in"] = (round(in_std, 1), round(in_rng, 1), round(in_grad, 1))
        if budget.max_in_std is not None and in_std > budget.max_in_std:
            errors.append(f"m_255.png luma_std={in_std:.1f} > {budget.max_in_std} (too high-contrast for {kind} floor)")
        if budget.max_in_grad is not None and in_grad > budget.max_in_grad:
            errors.append(f"m_255.png mean_grad={in_grad:.1f} > {budget.max_in_grad} (too noisy for {kind} floor)")

    outer_p = folder / "outer.png"
    if outer_p.is_file():
        out_std, out_rng, out_grad = tile_contrast_metrics(outer_p)
        metrics["out"] = (round(out_std, 1), round(out_rng, 1), round(out_grad, 1))
        if budget.max_out_std is not None and out_std > budget.max_out_std:
            errors.append(f"outer.png luma_std={out_std:.1f} > {budget.max_out_std} (noisy outer ground)")
        if budget.max_out_grad is not None and out_grad > budget.max_out_grad:
            errors.append(f"outer.png mean_grad={out_grad:.1f} > {budget.max_out_grad} (noisy outer ground)")

    return len(errors) == 0, metrics, errors


ROAD_AUTOTILE_SPECS: list[dict[str, Any]] = [
    {
        "slug": "urban-asphalt",
        "id": "mc-at-road-urban-asphalt",
        "groupId": "mc:at-road-urban-asphalt",
        "name": "현대 아스팔트 자유도로 (8방 오토타일)",
        "en": "Urban Asphalt Road",
        "edgeStyle": "curb34",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "아스팔트", "현대도로", "자유도로", "asphalt", "urban"],
        "keywords": ["아스팔트", "현대도로", "자유도로", "포장도로", "asphalt", "urban", "modern-road", "freeform"],
    },
    {
        "slug": "damaged",
        "id": "mc-at-road-damaged",
        "groupId": "mc:at-road-damaged",
        "name": "파손된 아스팔트 도로 (노면파손·포트홀 8방 오토타일)",
        "en": "Damaged Cracked Road",
        "edgeStyle": "curb34_chipped",
        "outerKind": "weathered_earth",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "노면파손", "파손도로", "포트홀", "균열", "damaged", "cracked", "pothole"],
        "keywords": ["노면파손", "파손", "파손도로", "금간도로", "포트홀", "노후도로", "균열", "damaged", "cracked", "pothole", "broken-road"],
    },
    {
        "slug": "apocalypse",
        "id": "mc-at-road-apocalypse",
        "groupId": "mc:at-road-apocalypse",
        "name": "아포칼립스 폐허 도로 (균열·잡초 8방 오토타일)",
        "en": "Apocalypse Ruined Road",
        "edgeStyle": "ruined_curb",
        "outerKind": "overgrown_earth",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "아포칼립스", "폐허", "종말", "붕괴", "apocalypse", "post-apocalyptic", "ruin"],
        "keywords": ["아포칼립스", "폐허", "종말", "멸망", "붕괴도로", "apocalypse", "post-apocalyptic", "fallout", "overgrown-road"],
    },
    {
        "slug": "zombieland",
        "id": "mc-at-road-zombieland",
        "groupId": "mc:at-road-zombieland",
        "name": "좀비랜드 방치·감염 도로 (8방 오토타일)",
        "en": "Zombieland Outbreak Road",
        "edgeStyle": "ruined_curb_stained",
        "outerKind": "dark_overgrown",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "좀비랜드", "좀비", "감염지대", "방치도로", "zombieland", "zombie", "outbreak"],
        "keywords": ["좀비랜드", "좀비", "감염", "감염지대", "방치도로", "zombieland", "zombie", "outbreak", "infected"],
    },
    {
        "slug": "badlands",
        "id": "mc-at-road-badlands",
        "groupId": "mc:at-road-badlands",
        "name": "배드랜드 황무지 도로 (적토·바퀴자국 8방 오토타일)",
        "en": "Badlands Wasteland Road",
        "edgeStyle": "organic_verge",
        "outerKind": "badlands_dust",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "배드랜드", "황무지", "황야", "매드맥스", "badlands", "wasteland", "madmax"],
        "keywords": ["배드랜드", "황무지", "황야", "매드맥스", "사막폐허", "badlands", "wasteland", "madmax", "outback"],
    },
    {
        "slug": "snow",
        "id": "mc-at-road-snow",
        "groupId": "mc:at-road-snow",
        "name": "눈길·빙판 겨울 도로 (8방 오토타일)",
        "en": "Snowy Winter Road",
        "edgeStyle": "curb34_snow",
        "outerKind": "snow_ground",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "눈길", "겨울", "빙판", "설원", "snow", "winter", "icy"],
        "keywords": ["눈길", "겨울", "빙판", "설원", "눈쌓인도로", "snow", "winter", "icy", "frost"],
    },
    {
        "slug": "wet-neon",
        "id": "mc-at-road-wet-neon",
        "groupId": "mc:at-road-wet-neon",
        "name": "비 젖은 네온 야간 도로 (8방 오토타일)",
        "en": "Rain-Slicked Neon Road",
        "edgeStyle": "curb34_neon",
        "outerKind": "wet_concrete",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "비오는날", "젖은도로", "네온", "야간", "rain", "wet", "neon"],
        "keywords": ["비", "비오는날", "젖은도로", "네온", "야간도로", "rain", "wet", "neon", "noir"],
    },
    {
        "slug": "medieval-cobble",
        "id": "mc-at-road-medieval-cobble",
        "groupId": "mc:at-road-medieval-cobble",
        "name": "중세 자갈길·코블스톤 (8방 오토타일)",
        "en": "Medieval Cobblestone Road",
        "edgeStyle": "cobble_edge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "중세", "자갈길", "코블스톤", "판타지", "성채길", "medieval", "cobble", "fantasy"],
        "keywords": ["중세", "중세시대", "중세길", "자갈길", "코블스톤", "판타지", "성채길", "medieval", "cobble", "cobblestone", "fantasy"],
    },
    {
        "slug": "medieval-dirt",
        "id": "mc-at-road-medieval-dirt",
        "groupId": "mc:at-road-medieval-dirt",
        "name": "중세 마차 흙길 (비포장 8방 오토타일)",
        "en": "Medieval Wagon Dirt Road",
        "edgeStyle": "organic_verge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "마차길", "중세흙길", "흙길", "비포장", "wagon", "dirt-road", "medieval-dirt"],
        "keywords": ["마차길", "중세흙길", "비포장길", "시골흙길", "wagon", "medieval-dirt", "country-dirt"],
    },
    {
        "slug": "ancient-ruin",
        "id": "mc-at-road-ancient-ruin",
        "groupId": "mc:at-road-ancient-ruin",
        "name": "고대 유적 이끼 석판길 (8방 오토타일)",
        "en": "Ancient Ruin Flagstone Path",
        "edgeStyle": "cobble_edge_moss",
        "outerKind": "forest_moss",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "고대유적", "유적", "이끼돌길", "신전길", "석판길", "ruins", "ancient", "temple"],
        "keywords": ["고대유적", "유적", "유적지", "이끼돌길", "신전길", "석판길", "던전길", "ruins", "ancient", "temple", "dungeon-road"],
    },
    {
        "slug": "east-asian",
        "id": "mc-at-road-east-asian",
        "groupId": "mc:at-road-east-asian",
        "name": "동양·조선·무림 박석길 (8방 오토타일)",
        "en": "East Asian Stone Palace Road",
        "edgeStyle": "cobble_edge",
        "outerKind": "jade_turf",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "조선", "무림", "사극", "박석길", "한옥길", "동양", "joseon", "murim", "oriental"],
        "keywords": ["조선", "무림", "사극", "박석길", "한옥길", "동양길", "황토박석", "joseon", "murim", "oriental", "hanok"],
    },
    {
        "slug": "desert-sand",
        "id": "mc-at-road-desert-sand",
        "groupId": "mc:at-road-desert-sand",
        "name": "사막·오아시스 사암길 (8방 오토타일)",
        "en": "Desert Sandstone Trail",
        "edgeStyle": "organic_verge",
        "outerKind": "desert_sand",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "사막길", "모래길", "오아시스", "사암길", "desert", "oasis", "dune"],
        "keywords": ["사막", "사막길", "모래길", "오아시스", "사암길", "desert", "oasis", "dune", "sand-road"],
    },
    {
        "slug": "cyber-metal",
        "id": "mc-at-road-cyber-metal",
        "groupId": "mc:at-road-cyber-metal",
        "name": "SF·사이버펑크 금속 도로 (8방 오토타일)",
        "en": "Sci-Fi Cyber Metal Deck Road",
        "edgeStyle": "deck_metal",
        "outerKind": "tech_deck",
        "tags": ["modern-city", "road", "path", "길", "도로", "오토타일", "사이버펑크", "SF", "미래도시", "금속도로", "cyberpunk", "scifi", "futuristic"],
        "keywords": ["사이버펑크", "SF", "미래도시", "금속도로", "우주정거장", "cyberpunk", "scifi", "cyber", "futuristic", "metal-road"],
    },
    {
        "slug": "boardwalk",
        "id": "mc-at-road-boardwalk",
        "groupId": "mc:at-road-boardwalk",
        "name": "목재 판자길·부두 보드워크 (8방 오토타일)",
        "en": "Timber Plank Boardwalk",
        "edgeStyle": "deck_wood",
        "outerKind": "marsh_grass",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "판자길", "나무길", "부두", "보드워크", "습지", "boardwalk", "plank", "pier", "swamp"],
        "keywords": ["판자길", "나무길", "부두", "보드워크", "습지", "늪지", "boardwalk", "plank", "pier", "swamp", "dock"],
    },
    {
        "slug": "gravel",
        "id": "mc-at-road-gravel",
        "groupId": "mc:at-road-gravel",
        "name": "시골 자갈길·농로 (8방 오토타일)",
        "en": "Country Gravel Lane",
        "edgeStyle": "organic_verge",
        "outerKind": "grass_lawn",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "자갈길", "농로", "시골길", "오솔길", "gravel", "rural", "country", "trail"],
        "keywords": ["농로", "시골길", "자갈오솔길", "등산로", "산책로", "gravel", "rural", "country", "trail"],
    },
    {
        "slug": "lava-ash",
        "id": "mc-at-road-lava-ash",
        "groupId": "mc:at-road-lava-ash",
        "name": "화산·마왕성 흑요석 길 (8방 오토타일)",
        "en": "Volcanic Obsidian Road",
        "edgeStyle": "cobble_edge_lava",
        "outerKind": "volcanic_ash",
        "tags": ["modern-city", "path", "길", "도로", "오토타일", "화산", "용암길", "마왕성", "흑요석", "지옥", "volcano", "lava", "obsidian", "demon"],
        "keywords": ["화산", "용암", "용암길", "마왕성", "흑요석", "지옥", "volcano", "lava", "obsidian", "demon", "hell"],
    },
]


# ---------------------------------------------------------------------------
# Calm Low-Contrast Outer Ground Textures (all strictly fable-city.json locked)
# Figure-ground rule: outer ground stays calm (88-92% solid base, <=1 palette step
# organic micro-clusters, zero noisy salt-and-pepper waffle static).
# ---------------------------------------------------------------------------

def _outer_shadow_color(kind: str) -> tuple[int, int, int, int]:
    """Soft 1-step ground-tinted ambient occlusion shadow used around road perimeters."""
    return {
        "grass_lawn": rc("lawn", 2),
        "weathered_earth": rc("lawn", 1),
        "overgrown_earth": rc("foliage", 1),
        "dark_overgrown": rc("foliage", 0),
        "badlands_dust": rc("earth", 2),
        "snow_ground": rc("coolwhite", 3),
        "wet_concrete": rc("tarmac", 0),
        "forest_moss": rc("foliage", 1),
        "jade_turf": rc("midori", 2),
        "desert_sand": rc("straw", 3),
        "tech_deck": rc("tarmac", 0),
        "marsh_grass": rc("midori", 1),
        "volcanic_ash": rc("kuro", 0),
    }.get(kind, rc("lawn", 2))


def _make_outer_tex(kind: str) -> np.ndarray:
    """Build a calm, low-frequency 16x16 outer ground tile (luma std <= 8, grad <= 7)."""
    arr = np.zeros((T, T, 4), dtype=np.uint8)

    if kind == "desert_sand":
        # Gentle sun-warmed desert sand with whisper-soft dune ripples (1-step delta)
        arr[:, :] = rc("straw", 4)
        for y in range(T):
            for x in range(T):
                wave = int(round(1.0 * math.sin(2.0 * math.pi * x / 16.0)))
                band = (y + wave) % 8
                h = _h2(x, y, 31)
                if band == 0 and h < 110:
                    arr[y, x] = rc("cream", 3)
                elif band == 4 and h < 70:
                    arr[y, x] = rc("earth", 5)
        return arr

    if kind == "tech_deck":
        # Matte dark-slate utility deck with quiet 1-step hairline seams
        arr[:, :] = rc("tarmac", 1)
        for y in range(T):
            for x in range(T):
                if (x == 0 or y == 0) and (x + y) % 2 == 0:
                    arr[y, x] = rc("tarmac", 0)
                elif _h2(x, y, 37) > 238:
                    arr[y, x] = rc("tarmac", 2)
        return arr

    # Calm base + sparse 2px horizontal organic micro-tufts (only +/-1 adjacent step!)
    pal_map: dict[str, tuple[tuple[int, int, int, int], tuple[int, int, int, int], tuple[int, int, int, int]]] = {
        "grass_lawn":      (rc("lawn", 3),      rc("lawn", 2),      rc("lawn", 4)),
        "weathered_earth": (rc("moss", 2),      rc("lawn", 1),      rc("earth", 1)),
        "overgrown_earth": (rc("foliage", 2),   rc("foliage", 1),   rc("moss", 1)),
        "dark_overgrown":  (rc("foliage", 1),   rc("foliage", 0),   rc("midori", 1)),
        "badlands_dust":   (rc("earth", 3),     rc("earth", 2),     rc("earth", 4)),
        "snow_ground":     (rc("coolwhite", 4), rc("coolwhite", 3), rc("coolwhite", 5)),
        "wet_concrete":    (rc("tarmac", 1),    rc("tarmac", 0),    rc("tarmac", 2)),
        "forest_moss":     (rc("foliage", 2),   rc("foliage", 1),   rc("midori", 2)),
        "jade_turf":       (rc("midori", 3),    rc("midori", 2),    rc("lawn", 2)),
        "marsh_grass":     (rc("midori", 2),    rc("midori", 1),    rc("foliage", 2)),
        "volcanic_ash":    (rc("kuro", 1),      rc("kuro", 0),      rc("tarmac", 0)),
    }
    base, dark1, light1 = pal_map.get(kind, (rc("lawn", 3), rc("lawn", 2), rc("lawn", 4)))
    arr[:, :] = base

    # Hand-placed sparse organic 2px micro-tufts (~8% coverage total) so tiling never waffles!
    tufts_dark = ((2, 3), (11, 6), (5, 12), (13, 14))
    tufts_light = ((7, 2), (14, 9), (3, 14))
    for tx, ty in tufts_dark:
        _set(arr, tx, ty, dark1)
        _set(arr, (tx + 1) % T, ty, dark1)
    for tx, ty in tufts_light:
        _set(arr, tx, ty, light1)
    return arr


# ---------------------------------------------------------------------------
# Interior Surface Base + 4 Rich Detail Variants per Road Slug
# ---------------------------------------------------------------------------

def _draw_crack_polyline(
    arr: np.ndarray,
    pts: list[tuple[int, int]],
    c_dark: tuple[int, int, int, int],
    c_hi: tuple[int, int, int, int],
    *,
    moss: tuple[int, int, int, int] | None = None,
) -> None:
    for i in range(len(pts) - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = int(round(x0 + (x1 - x0) * (s / steps)))
            y = int(round(y0 + (y1 - y0) * (s / steps)))
            _set(arr, x, y, c_dark)
            if y + 1 < T and arr[y + 1, x, 3] == 255:
                _set(arr, x, y + 1, c_hi)
            if moss and (x + y) % 3 == 0:
                _set(arr, x + 1, y, moss)


def _make_interior_variants(slug: str) -> list[np.ndarray]:
    """Return 5 unique 16x16 interior tiles: [v0_base, v1_detailA, v2_detailB, v3_detailC, v4_subtle]."""
    v0 = np.zeros((T, T, 4), dtype=np.uint8)

    if slug in ("urban-asphalt", "damaged", "apocalypse", "zombieland"):
        r = ramp("tarmac" if slug == "urban-asphalt" else "asphalt")
        tm = ramp("tarmac")
        # Calm matte asphalt base: tarmac[1..3] (58..76) or asphalt[1..3] (42..76), <=1 step grain
        base_c = r[2]
        dark_c = r[1]
        lite_c = tm[3] if slug != "urban-asphalt" else r[3]
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 7 + len(slug))
                v0[y, x] = dark_c if h < 18 else (lite_c if h > 238 else base_c)
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 91)
                if h < 14:
                    v4[y, x] = dark_c
                elif h > 242:
                    v4[y, x] = lite_c

        if slug == "urban-asphalt":
            v1 = v0.copy()
            # Subtle low-contrast manhole cover on v1
            _fill(v1, 5, 5, 11, 11, tm[1])
            _fill(v1, 6, 6, 10, 10, tm[2])
            _set(v1, 7, 7, tm[3])
            _set(v1, 9, 8, tm[0])
            v2 = v0.copy()
            # Subtle tar-patch seam
            _fill(v2, 3, 7, 13, 8, tm[1])
            _fill(v2, 3, 8, 13, 9, tm[3])
            v3 = v4.copy()
            return [v0, v1, v2, v3, v4]

        if slug == "damaged":
            # v1: Soft-rimmed branching crack (1-step edge highlight, not loud glare)
            v1 = v0.copy()
            _draw_crack_polyline(v1, [(2, 3), (6, 6), (9, 10), (13, 13)], r[1], tm[3])
            _draw_crack_polyline(v1, [(6, 6), (11, 4)], r[1], tm[3])
            # v2: Sunken pothole with muted gravel bed
            v2 = v0.copy()
            for y in range(4, 12):
                for x in range(3, 13):
                    d = ((x - 7.5) / 4.0) ** 2 + ((y - 7.5) / 3.0) ** 2
                    if d <= 0.52:
                        v2[y, x] = rc("soil", 2) if (x + y) % 3 else tm[4]
                    elif d <= 0.86:
                        v2[y, x] = r[1]
                    elif d <= 1.12 and y >= 8:
                        v2[y, x] = tm[3]
            # v3: Muted tar patch + hairline fissure
            v3 = v0.copy()
            _fill(v3, 3, 4, 12, 11, r[1])
            _draw_crack_polyline(v3, [(3, 4), (12, 4), (12, 11)], r[0], tm[3])
            _set(v3, 6, 12, tm[4])
            _set(v3, 10, 2, tm[4])
            return [v0, v1, v2, v3, v4]

        if slug == "apocalypse":
            # Weathered asphalt + muted creeping moss/weeds + low-contrast rubble
            v1 = v0.copy()
            _draw_crack_polyline(v1, [(1, 4), (6, 7), (10, 12), (14, 13)], r[1], tm[3], moss=rc("foliage", 2))
            _draw_crack_polyline(v1, [(6, 7), (12, 3)], r[1], tm[3], moss=rc("moss", 2))
            # v2: Cracked slab with muted weed tuft
            v2 = v0.copy()
            _draw_crack_polyline(v2, [(3, 2), (7, 8), (5, 14)], r[1], tm[3])
            for wx, wy, col in (
                (6, 8, rc("foliage", 1)), (7, 7, rc("foliage", 2)), (8, 7, rc("foliage", 3)),
                (7, 6, rc("moss", 2)), (9, 8, rc("foliage", 2)), (8, 9, rc("moss", 1)),
                (5, 9, rc("moss", 1)), (6, 10, rc("foliage", 1)),
            ):
                _set(v2, wx, wy, col)
            # v3: Muted weathered rubble & faded dust-yellow stripe fragment
            v3 = v0.copy()
            _fill(v3, 2, 7, 7, 9, rc("straw", 1))
            _fill(v3, 2, 7, 5, 8, rc("straw", 2))
            _fill(v3, 9, 4, 12, 7, tm[4])
            _set(v3, 9, 4, tm[5])
            _set(v3, 11, 6, tm[1])
            _fill(v3, 11, 11, 14, 13, tm[4])
            _set(v3, 13, 12, tm[1])
            # v4: Subtle weathered crack + moss specks
            _draw_crack_polyline(v4, [(10, 2), (13, 6)], r[1], tm[3], moss=rc("moss", 1))
            return [v0, v1, v2, v3, v4]

        # zombieland: Fractured dark tarmac + muted moss + dark-rust hazard stains
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (7, 7), (12, 13)], r[1], tm[3], moss=rc("moss", 1))
        for sx, sy, col in (
            (9, 4, rc("maple", 1)), (10, 4, rc("maple", 2)), (10, 5, rc("maple", 1)),
            (11, 5, rc("red", 1)), (9, 5, rc("maple", 0)), (12, 3, rc("maple", 1)),
        ):
            _set(v1, sx, sy, col)
        v2 = v0.copy()
        for y in range(5, 11):
            for x in range(4, 11):
                if ((x - 7) ** 2 + (y - 8) ** 2) <= 9:
                    v2[y, x] = r[1]
        for wx, wy, col in (
            (5, 7, rc("foliage", 1)), (6, 6, rc("foliage", 2)), (7, 6, rc("moss", 2)),
            (8, 8, rc("foliage", 1)), (9, 7, rc("moss", 1)),
        ):
            _set(v2, wx, wy, col)
        v3 = v0.copy()
        _fill(v3, 2, 10, 9, 12, rc("maple", 1))
        _fill(v3, 4, 11, 8, 12, rc("maple", 2))
        _fill(v3, 10, 3, 13, 6, rc("soil", 2))
        _set(v3, 10, 3, rc("earth", 1))
        _draw_crack_polyline(v4, [(3, 12), (8, 9)], r[1], tm[3])
        return [v0, v1, v2, v3, v4]

    if slug == "badlands":
        # Sun-bleached cracked badlands road dusted with warm ochre dust (calm 1-step variance)
        tm = ramp("tarmac")
        ar = ramp("asphalt")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 41)
                if h < 20:
                    v0[y, x] = tm[3]
                elif h > 236:
                    v0[y, x] = rc("earth", 1)
                elif h > 205:
                    v0[y, x] = tm[5]
                else:
                    v0[y, x] = tm[4]
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 109) > 224:
                    v4[y, x] = rc("earth", 1)
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(1, 4), (7, 7), (14, 5)], tm[2], rc("earth", 2))
        _draw_crack_polyline(v1, [(7, 7), (10, 14)], tm[2], tm[5])
        v2 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                if ((x - 8.0) ** 2 / 22 + (y - 8.5) ** 2 / 11) <= 1.0:
                    v2[y, x] = rc("earth", 2) if (x + y) % 3 else rc("earth", 1)
        v3 = v0.copy()
        _fill(v3, 2, 7, 9, 9, rc("straw", 1))
        _fill(v3, 3, 7, 8, 8, rc("straw", 2))
        for px_i, py_i in ((11, 4), (5, 12)):
            _fill(v3, px_i, py_i, px_i + 2, py_i + 2, rc("earth", 2))
            _set(v3, px_i + 1, py_i + 1, ar[2])
        return [v0, v1, v2, v3, v4]

    if slug == "snow":
        # Calm packed winter snow road (soft coolwhite[3..4] base, gentle slush/drift details)
        cr = ramp("coolwhite")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 53)
                v0[y, x] = cr[2] if h < 18 else (cr[4] if h > 232 else cr[3])
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 127) > 232:
                    v4[y, x] = cr[4]
        v1 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                d = ((x - 7.5) ** 2 / 24 + (y - 8.0) ** 2 / 9)
                if d <= 0.72:
                    v1[y, x] = cr[1] if (x + y) % 3 else cr[2]
                elif d <= 1.0:
                    v1[y, x] = cr[2]
        v2 = v0.copy()
        for i in range(8):
            _set(v2, 3 + i, 5 + i // 2, cr[4])
            _set(v2, 4 + i, 5 + i // 2, cr[5])
            _set(v2, 3 + i, 6 + i // 2, cr[3])
        v3 = v0.copy()
        for y in range(4, 11):
            for x in range(2, 14):
                d = ((x - 8.0) ** 2 / 24 + (y - 7.5) ** 2 / 8)
                if d <= 0.65:
                    v3[y, x] = cr[5]
                elif d <= 1.0:
                    v3[y, x] = cr[4] if y < 8 else cr[2]
        return [v0, v1, v2, v3, v4]

    if slug == "wet-neon":
        # Glossy dark rain-slicked tarmac with muted organic neon puddle reflections
        kr = ramp("kuro")
        tm = ramp("tarmac")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 61)
                v0[y, x] = kr[1] if h < 20 else (tm[1] if h > 232 else kr[2])
        v4 = v0.copy()
        for y in range(T):
            for x in range(T):
                if _h2(x, y, 149) > 238:
                    v4[y, x] = rc("glass", 2)
        v1 = v0.copy()
        for y in range(4, 13):
            for x in range(2, 14):
                d = ((x - 7.5) ** 2 / 28 + (y - 8.0) ** 2 / 12)
                if d <= 1.0:
                    v1[y, x] = rc("glass", 1)
                    if y in (6, 9) and 4 <= x <= 11:
                        v1[y, x] = rc("teal", 2) if x % 2 == 0 else rc("glass", 3)
                    elif y == 7 and 5 <= x <= 10:
                        v1[y, x] = rc("teal", 3)
        v2 = v0.copy()
        for y in range(4, 12):
            for x in range(3, 13):
                d = ((x - 8.0) ** 2 / 20 + (y - 8.0) ** 2 / 11)
                if d <= 1.0:
                    v2[y, x] = rc("navy", 1)
                    if y in (6, 8) and 5 <= x <= 10:
                        v2[y, x] = rc("pink", 2) if x % 2 else rc("pink", 1)
                    elif y == 7 and 6 <= x <= 9:
                        v2[y, x] = rc("pink", 3)
        v3 = v0.copy()
        for y in range(5, 12):
            for x in range(3, 14):
                d = ((x - 8.5) ** 2 / 24 + (y - 8.0) ** 2 / 9)
                if d <= 1.0:
                    v3[y, x] = kr[2]
                    if y == 7 and 5 <= x <= 11:
                        v3[y, x] = rc("orange", 2)
                    elif y == 8 and 6 <= x <= 10:
                        v3[y, x] = rc("yellow", 2)
        return [v0, v1, v2, v3, v4]

    if slug == "medieval-cobble":
        # Calm worn river-stone cobblestones (soft 1-step mortar, NO harsh dark grid!)
        # Luma window: flagstone[3](122) seam · stone[3](136)/concrete[3](141) body · flagstone[4](152) soft glint
        fr = ramp("flagstone")
        sr = ramp("stone")
        co = ramp("concrete")
        for y in range(T):
            band = y // 4
            off = 3 if band % 2 else 0
            for x in range(T):
                lx = (x + off) % 5
                ly = y % 4
                stone_id = _h2((x + off) // 5, band, 73)
                if (ly == 0 and lx != 2) or (lx == 0 and ly != 2):
                    # Broken whisper-soft mortar joints (never solid dark wireframes)
                    v0[y, x] = fr[3]
                elif ly == 1 and lx == 2 and stone_id > 145:
                    v0[y, x] = fr[4]
                elif stone_id < 80:
                    v0[y, x] = sr[3]
                else:
                    v0[y, x] = co[3]
        v4 = v0.copy()
        v1 = v0.copy()
        for mx, my in ((4, 4), (5, 4), (10, 8), (11, 8)):
            _set(v1, mx, my, rc("moss", 2))
        v2 = v0.copy()
        _fill(v2, 6, 5, 10, 8, sr[4])
        _fill(v2, 6, 7, 10, 8, sr[3])
        v3 = v0.copy()
        for ex, ey in ((3, 8), (4, 8), (8, 12), (9, 12)):
            _set(v3, ex, ey, rc("earth", 2))
        return [v0, v1, v2, v3, v4]

    if slug == "medieval-dirt":
        # Calm warm packed dirt road (earth[2](114) base · earth[1](99) · earth[3](129))
        er = ramp("earth")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 83)
                v0[y, x] = er[1] if h < 20 else (er[3] if h > 224 else er[2])
        v4 = v0.copy()
        v1 = v0.copy()
        for px_i, py_i in ((4, 5), (11, 4), (7, 11)):
            _fill(v1, px_i, py_i, px_i + 2, py_i + 2, rc("stone", 3))
            _set(v1, px_i + 1, py_i + 1, er[1])
        v2 = v0.copy()
        _fill(v2, 2, 5, 14, 7, er[1])
        _fill(v2, 2, 10, 14, 12, er[1])
        _fill(v2, 2, 7, 14, 8, er[3])
        v3 = v0.copy()
        _set(v3, 6, 8, rc("moss", 2))
        _set(v3, 7, 7, rc("lawn", 2))
        _set(v3, 8, 8, rc("moss", 2))
        return [v0, v1, v2, v3, v4]

    if slug == "ancient-ruin":
        # Calm weathered ancient temple flagstones (flagstone[2](94) soft seam · flagstone[3](122) body · stone[3](136) worn top)
        sr = ramp("stone")
        fr = ramp("flagstone")
        for y in range(T):
            off = 8 if y >= 8 else 0
            for x in range(T):
                lx = (x + off) % 16
                ly = y % 8
                h = _h2(x, y, 97)
                if ly == 0 or lx == 0:
                    v0[y, x] = fr[2] if (x + y) % 5 != 0 else fr[3]
                elif ly == 1 and h > 110:
                    v0[y, x] = sr[3]
                elif h < 18:
                    v0[y, x] = fr[2]
                else:
                    v0[y, x] = fr[3]
        v4 = v0.copy()
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (7, 5), (11, 7)], fr[2], sr[3], moss=rc("moss", 2))
        v2 = v0.copy()
        for mx, my, col in (
            (1, 8, rc("moss", 1)), (2, 8, rc("moss", 2)), (3, 8, rc("moss", 2)),
            (2, 9, rc("moss", 2)), (3, 9, rc("moss", 3)), (4, 9, rc("moss", 2)),
            (1, 10, rc("moss", 1)), (2, 10, rc("moss", 2)),
        ):
            _set(v2, mx, my, col)
        v3 = v0.copy()
        for rx, ry in ((5, 3), (6, 3), (7, 3), (7, 4), (7, 5), (6, 5), (5, 5), (5, 4)):
            _set(v3, rx, ry, fr[2])
        _set(v3, 6, 4, rc("midori", 3))
        return [v0, v1, v2, v3, v4]

    if slug == "east-asian":
        # Calm Korean/East Asian granite palace flagstones (박석길)
        # Luma window: concrete[3](141) soft seam · stone[4](158) body · kinari[2](169)/concrete[4](171) gentle shift
        kr = ramp("kinari")
        sr = ramp("stone")
        co = ramp("concrete")
        for y in range(T):
            off = 8 if y >= 8 else 0
            for x in range(T):
                lx = (x + off) % 8
                ly = y % 8
                h = _h2(x, y, 107)
                slab_id = _h2((x + off) // 8, y // 8, 109)
                if (ly == 0 and lx != 4) or (lx == 0 and ly != 4):
                    v0[y, x] = co[3]
                elif ly == 1 and lx in (2, 3, 5) and h > 120:
                    v0[y, x] = co[4]
                elif slab_id > 130:
                    v0[y, x] = kr[2]
                else:
                    v0[y, x] = sr[4]
        v4 = v0.copy()
        v1 = v0.copy()
        _draw_crack_polyline(v1, [(2, 2), (6, 6)], sr[3], co[4])
        v2 = v0.copy()
        for mx, my in ((0, 4), (1, 4), (8, 8), (8, 9)):
            _set(v2, mx, my, rc("midori", 3))
        v3 = v0.copy()
        _fill(v3, 1, 7, 7, 8, rc("earth", 4))
        return [v0, v1, v2, v3, v4]

    if slug == "desert-sand":
        # Calm sun-warmed sandstone path (earth[4](142) · straw[3](153) · earth[5](159) — ultra-gentle!)
        er = ramp("earth")
        sw = ramp("straw")
        for y in range(T):
            off = 4 if (y // 4) % 2 else 0
            for x in range(T):
                lx = (x + off) % 8
                ly = y % 4
                h = _h2(x, y, 113)
                if (ly == 0 and lx != 4) or (lx == 0 and ly != 2):
                    v0[y, x] = er[3]
                elif ly == 1 and h > 135:
                    v0[y, x] = er[5]
                elif h < 24:
                    v0[y, x] = er[4]
                else:
                    v0[y, x] = sw[3]
        v4 = v0.copy()
        v1 = v0.copy()
        for y in range(9, 15):
            for x in range(2, 13):
                if ((x - 7.0) ** 2 / 24.0 + (y - 12.0) ** 2 / 7.0) <= 1.0:
                    v1[y, x] = sw[4] if y < 12 else er[5]
        v2 = v0.copy()
        _draw_crack_polyline(v2, [(3, 5), (8, 7), (12, 10)], er[2], er[5])
        v3 = v0.copy()
        _fill(v3, 6, 6, 8, 8, er[5])
        _set(v3, 7, 7, er[3])
        return [v0, v1, v2, v3, v4]

    if slug == "cyber-metal":
        # Calm brushed gunmetal deck (tarmac[1](58) subtle seam · tarmac[2](67)/steel[2](75) panel · tarmac[3](76) sheen)
        tm = ramp("tarmac")
        st = ramp("steel")
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 131)
                if x == 0 or y == 0:
                    v0[y, x] = tm[1]
                elif (x == 1 or y == 1) and (x + y) % 2 == 0:
                    v0[y, x] = tm[3]
                elif h < 20:
                    v0[y, x] = tm[2]
                else:
                    v0[y, x] = st[2]
        v4 = v0.copy()
        v1 = v0.copy()
        _fill(v1, 4, 7, 12, 9, rc("teal", 2))
        _fill(v1, 5, 7, 11, 8, rc("teal", 3))
        v2 = v0.copy()
        for gy in range(4, 12, 2):
            _fill(v2, 4, gy, 12, gy + 1, tm[1])
            _fill(v2, 4, gy + 1, 12, gy + 2, tm[3])
        v3 = v0.copy()
        _fill(v3, 2, 12, 6, 14, rc("straw", 2))
        _fill(v3, 7, 12, 11, 14, tm[0])
        return [v0, v1, v2, v3, v4]

    if slug == "boardwalk":
        # Calm weathered cedar timber planks (JRPG figure-ground friendly!)
        # Luma window: earth[1](99) soft plank groove · earth[2](114)/cedar[3](120) warm wood body · earth[3](129) gentle grain
        # ZERO near-black ink lines inside the floor so 24x32 characters & props pop effortlessly!
        er = ramp("earth")
        cd = ramp("cedar")
        for y in range(T):
            band = y // 4
            joint_x = (band * 7 + 5) % 16
            plank_tone = cd[3] if band % 2 == 0 else er[2]
            for x in range(T):
                ly = y % 4
                h = _h2(x, y, 137)
                if ly == 0 or x == joint_x:
                    # Soft 1-step seam (luma 99 vs 114-120 — gentle timber groove, NOT black zebra stripes!)
                    v0[y, x] = er[1]
                elif ly == 1 and h > 110:
                    v0[y, x] = er[3]
                elif ly == 3 and h < 65:
                    v0[y, x] = er[2]
                else:
                    v0[y, x] = plank_tone
        v4 = v0.copy()
        # v1: Subtle iron nail pins at plank ends (muted wood[3], not black ink dots)
        v1 = v0.copy()
        for nx, ny in ((2, 2), (13, 2), (2, 10), (13, 10)):
            _set(v1, nx, ny, rc("wood", 3))
        # v2: Slightly weathered cedar plank (1 step warmer/darker)
        v2 = v0.copy()
        _fill(v2, 0, 5, 16, 8, er[2])
        _fill(v2, 0, 5, 16, 6, er[3])
        # v3: Tiny soft moss sprig poking between boards
        v3 = v0.copy()
        _set(v3, 7, 8, rc("moss", 2))
        _set(v3, 8, 8, rc("moss", 3))
        return [v0, v1, v2, v3, v4]

    if slug == "gravel":
        # Calm packed country gravel lane (smooth stone[4](158) base 85% + gentle 1-step pebbles, ZERO TV static!)
        st = ramp("stone")
        co = ramp("concrete")
        v0[:, :] = st[4]
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 151)
                if h < 18:
                    v0[y, x] = st[3]
                elif h > 232:
                    v0[y, x] = co[4]
        # Subtle clustered 2px smooth pebbles so it reads as fine gravel without per-pixel static
        for px_i, py_i in ((3, 3), (11, 5), (6, 10), (13, 13)):
            _set(v0, px_i, py_i, co[4])
            _set(v0, (px_i + 1) % T, py_i, st[3])
        v4 = v0.copy()
        v1 = v0.copy()
        for px_i, py_i in ((3, 5), (10, 4), (6, 11)):
            _fill(v1, px_i, py_i, px_i + 2, py_i + 2, co[4])
            _set(v1, px_i + 1, py_i + 1, st[3])
        v2 = v0.copy()
        _fill(v2, 4, 6, 11, 10, rc("earth", 4))
        for x in range(5, 10, 2):
            _set(v2, x, 8, st[4])
        v3 = v0.copy()
        _set(v3, 5, 7, rc("moss", 2))
        _set(v3, 6, 6, rc("lawn", 2))
        _set(v3, 7, 7, rc("moss", 2))
        return [v0, v1, v2, v3, v4]

    # lava-ash: Calm matte volcanic basalt slabs (tarmac[0](42) seam · tarmac[1](58)/kuro[2](49) slab · tarmac[2](67) subtle edge)
    kr = ramp("kuro")
    tm = ramp("tarmac")
    for y in range(T):
        off = 4 if (y // 8) % 2 else 0
        for x in range(T):
            lx = (x + off) % 8
            ly = y % 8
            h = _h2(x, y, 163)
            if ly == 0 or lx == 0:
                v0[y, x] = tm[0]
            elif ly == 1 and h > 130:
                v0[y, x] = tm[2]
            elif h < 28:
                v0[y, x] = kr[2]
            else:
                v0[y, x] = tm[1]
    v4 = v0.copy()
    v1 = v0.copy()
    _draw_crack_polyline(v1, [(2, 7), (7, 8), (13, 7)], rc("red", 2), rc("red", 1))
    _set(v1, 7, 8, rc("orange", 2))
    v2 = v0.copy()
    _draw_crack_polyline(v2, [(4, 2), (6, 8), (5, 14)], rc("red", 1), rc("maple", 1))
    _set(v2, 6, 8, rc("orange", 2))
    v3 = v0.copy()
    _fill(v3, 5, 3, 11, 7, tm[2])
    _set(v3, 7, 5, tm[3])
    return [v0, v1, v2, v3, v4]


# ---------------------------------------------------------------------------
# 5 Specialized 47-Blob Edge Sculptors (strictly locked palette!)
# ---------------------------------------------------------------------------

ORGANIC_PROF = {
    "N": [2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 1, 2, 2, 3, 2],
    "S": [2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 3, 2, 2, 2, 2],
    "W": [2, 2, 2, 3, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2],
    "E": [2, 3, 2, 2, 2, 1, 2, 2, 3, 3, 2, 2, 2, 3, 2, 2],
}


def _inside_slab_mask(m: int, *, pad_n: int = 2, pad_s: int = 4, pad_w: int = 2, pad_e: int = 2) -> np.ndarray:
    n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
    ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
    mask = np.zeros((T, T), dtype=bool)
    max_y = T - 1 - pad_s
    max_x = T - 1 - pad_e
    for y in range(T):
        for x in range(T):
            ok = True
            if not n and y < pad_n:
                ok = False
            if not w and x < pad_w:
                ok = False
            if not e and x > max_x:
                ok = False
            if not s and y > max_y:
                ok = False
            # Rounded outer corners
            if not n and not w and (x + y < pad_w + pad_n + 1):
                ok = False
            if not n and not e and ((15 - x) + y < pad_e + pad_n + 1):
                ok = False
            if not s and not w and (x + (max_y - y) < pad_w + 1):
                ok = False
            if not s and not e and ((15 - x) + (max_y - y) < pad_e + 1):
                ok = False
            # Inner concave corners
            if n and w and not nw and x < pad_w and y < pad_n:
                ok = False
            if n and e and not ne and x > max_x and y < pad_n:
                ok = False
            if s and w and not sw and x < pad_w and y > max_y:
                ok = False
            if s and e and not se and x > max_x and y > max_y:
                ok = False
            mask[y, x] = ok
    return mask


def _build_curb34_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    mode: str,
    out_shadow: tuple[int, int, int, int],
) -> dict[int, np.ndarray]:
    if mode == "curb34_snow":
        c_hi, c_mid, c_sh, c_line, c_shad = rc("coolwhite", 5), rc("coolwhite", 4), rc("coolwhite", 3), rc("coolwhite", 2), out_shadow
    elif mode == "curb34_neon":
        c_hi, c_mid, c_sh, c_line, c_shad = rc("steel", 3), rc("steel", 2), rc("tarmac", 1), rc("tarmac", 0), out_shadow
    else:
        c_hi, c_mid, c_sh, c_line, c_shad = rc("concrete", 4), rc("concrete", 3), rc("concrete", 2), rc("stone", 2), out_shadow

    chipped = mode == "curb34_chipped"
    tiles: dict[int, np.ndarray] = {}

    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=4, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    chip_hit = chipped and (_h2(x, y, m + 17) < 35)
                    if chip_hit and (up_out or dn_out or lt_out or rt_out):
                        cell[y, x] = c_sh
                    elif up_out or lt_out:
                        cell[y, x] = c_hi if (x + y) % 8 != 0 else c_mid
                    elif dn_out:
                        cell[y, x] = c_hi if x % 8 != 0 else c_mid
                    elif rt_out:
                        cell[y, x] = c_mid
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    above3 = y >= 3 and mask_in[y - 3, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_line if x % 8 == 0 else c_mid
                    elif above2:
                        cell[y, x] = c_line if x % 8 == 0 else c_sh
                    elif above3:
                        cell[y, x] = c_shad
                    elif adj:
                        cell[y, x] = out_shadow
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_ruined_curb_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    out_shadow: tuple[int, int, int, int],
    *,
    stained: bool = False,
) -> dict[int, np.ndarray]:
    """Broken, jagged crumbled asphalt edges with muted moss & weeds spilling over fractured curbs."""
    c_hi, c_mid, c_sh = rc("tarmac", 4), rc("tarmac", 3), rc("tarmac", 1)
    moss_cols = (rc("foliage", 2), rc("moss", 2), rc("foliage", 1), rc("moss", 1))
    tiles: dict[int, np.ndarray] = {}

    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        jagged = mask_in.copy()
        for y in range(T):
            for x in range(T):
                if not mask_in[y, x]:
                    continue
                near_edge = (
                    (y > 0 and not mask_in[y - 1, x])
                    or (y + 1 < T and not mask_in[y + 1, x])
                    or (x > 0 and not mask_in[y, x - 1])
                    or (x + 1 < T and not mask_in[y, x + 1])
                )
                if near_edge and _h2(x, y, 211) < 62:
                    jagged[y, x] = False

        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 227)
                if jagged[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not jagged[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not jagged[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not jagged[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not jagged[y, x + 1])
                    if up_out or dn_out or lt_out or rt_out:
                        if h < 85:
                            cell[y, x] = moss_cols[h % len(moss_cols)]
                        elif stained and h < 105:
                            cell[y, x] = rc("maple", 1)
                        elif up_out or lt_out:
                            cell[y, x] = c_hi
                        else:
                            cell[y, x] = c_mid
                else:
                    above1 = y >= 1 and jagged[y - 1, x]
                    above2 = y >= 2 and jagged[y - 2, x]
                    adj = (
                        (y + 1 < T and jagged[y + 1, x])
                        or (x > 0 and jagged[y, x - 1])
                        or (x + 1 < T and jagged[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = moss_cols[h % 2] if h < 70 else c_sh
                    elif above2:
                        cell[y, x] = out_shadow if h < 140 else out_tex[y, x]
                    elif adj:
                        cell[y, x] = moss_cols[h % len(moss_cols)] if h < 85 else out_shadow
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_organic_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    slug: str,
    out_shadow: tuple[int, int, int, int],
) -> dict[int, np.ndarray]:
    if slug == "badlands":
        rim_dark, rim_soft, out_sh = rc("tarmac", 3), rc("earth", 2), out_shadow
    elif slug == "desert-sand":
        rim_dark, rim_soft, out_sh = rc("earth", 3), rc("earth", 4), out_shadow
    elif slug == "gravel":
        rim_dark, rim_soft, out_sh = rc("stone", 3), rc("stone", 4), out_shadow
    else:  # medieval-dirt
        rim_dark, rim_soft, out_sh = rc("earth", 1), rc("earth", 2), out_shadow

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        ne, se, sw, nw = bool(m & 16), bool(m & 32), bool(m & 64), bool(m & 128)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                checks = []
                if not n:
                    checks.append(("N", y - ORGANIC_PROF["N"][x]))
                if not s:
                    checks.append(("S", (15 - y) - ORGANIC_PROF["S"][x]))
                if not w:
                    checks.append(("W", x - ORGANIC_PROF["W"][y]))
                if not e:
                    checks.append(("E", (15 - x) - ORGANIC_PROF["E"][y]))
                if not n and not w:
                    checks.append(("NW_OUT", round(3.0 - math.hypot(max(0.0, 5.5 - x), max(0.0, 5.5 - y)))))
                if not n and not e:
                    checks.append(("NE_OUT", round(3.0 - math.hypot(max(0.0, x - 9.5), max(0.0, 5.5 - y)))))
                if not s and not w:
                    checks.append(("SW_OUT", round(3.0 - math.hypot(max(0.0, 5.5 - x), max(0.0, y - 9.5)))))
                if not s and not e:
                    checks.append(("SE_OUT", round(3.0 - math.hypot(max(0.0, x - 9.5), max(0.0, y - 9.5)))))
                if n and w and not nw:
                    checks.append(("NW_IN", int(math.floor(math.hypot(x + 0.5, y + 0.5) - 3.6))))
                if n and e and not ne:
                    checks.append(("NE_IN", int(math.floor(math.hypot(15.5 - x, y + 0.5) - 3.6))))
                if s and w and not sw:
                    checks.append(("SW_IN", int(math.floor(math.hypot(x + 0.5, 15.5 - y) - 3.6))))
                if s and e and not se:
                    checks.append(("SE_IN", int(math.floor(math.hypot(15.5 - x, 15.5 - y) - 3.6))))

                best = 99
                rkind = None
                for side, mg in checks:
                    if mg < best:
                        best = mg
                        rkind = side
                h = _h2(x, y, 59)
                if best < 0:
                    cell[y, x] = out_tex[y, x]
                    if best == -1 and rkind in ("N", "W", "NW_OUT", "NW_IN") and h < 120:
                        cell[y, x] = out_sh
                elif best == 0:
                    if rkind in ("N", "W", "NW_OUT", "NW_IN"):
                        cell[y, x] = rim_dark if h < 130 else rim_soft
                    else:
                        cell[y, x] = rim_soft if h < 140 else in_tex[y, x]
                elif best == 1 and h < 45:
                    cell[y, x] = rim_soft
        tiles[m] = cell
    return tiles


def _build_cobble_edge_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    mode: str,
    slug: str,
    out_shadow: tuple[int, int, int, int],
) -> dict[int, np.ndarray]:
    if mode == "cobble_edge_lava":
        c_hi, c_mid, c_line, accent = rc("tarmac", 2), rc("tarmac", 1), rc("tarmac", 0), rc("red", 2)
    elif mode == "cobble_edge_moss":
        c_hi, c_mid, c_line, accent = rc("stone", 3), rc("flagstone", 3), rc("flagstone", 2), rc("moss", 2)
    elif slug == "east-asian":
        c_hi, c_mid, c_line, accent = rc("concrete", 4), rc("stone", 4), rc("stone", 3), None
    else:  # medieval-cobble
        c_hi, c_mid, c_line, accent = rc("flagstone", 4), rc("stone", 3), rc("flagstone", 3), None

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                h = _h2(x, y, 173)
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = c_line if (x + y) % 5 == 0 else c_hi
                    elif dn_out or rt_out:
                        cell[y, x] = accent if (accent and h < 45) else (c_line if (x + y) % 5 == 0 else c_mid)
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_line if x % 5 != 0 else out_shadow
                    elif above2:
                        cell[y, x] = accent if (accent and h < 35) else out_shadow
                    elif adj:
                        cell[y, x] = accent if (accent and h < 45) else out_shadow
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def _build_deck_frame_blobs(
    in_tex: np.ndarray,
    out_tex: np.ndarray,
    mode: str,
    out_shadow: tuple[int, int, int, int],
) -> dict[int, np.ndarray]:
    if mode == "deck_metal":
        c_hi, c_mid, c_sh, c_line, c_strip = rc("tarmac", 3), rc("steel", 2), rc("tarmac", 1), rc("tarmac", 0), rc("teal", 2)
    else:  # deck_wood boardwalk — gentle 1-step wood bevel & soft marsh shadow (ZERO dark ink box!)
        c_hi, c_mid, c_sh, c_line, c_strip = rc("earth", 3), rc("cedar", 3), rc("earth", 1), rc("wood", 3), rc("earth", 3)

    tiles: dict[int, np.ndarray] = {}
    for m in CANON_MASKS:
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        mask_in = _inside_slab_mask(m, pad_n=2, pad_s=3, pad_w=2, pad_e=2)
        cell = in_tex.copy()
        for y in range(T):
            for x in range(T):
                if mask_in[y, x]:
                    up_out = (y == 0 and not n) or (y > 0 and not mask_in[y - 1, x])
                    dn_out = (y == 15 and not s) or (y < 15 and not mask_in[y + 1, x])
                    lt_out = (x == 0 and not w) or (x > 0 and not mask_in[y, x - 1])
                    rt_out = (x == 15 and not e) or (x < 15 and not mask_in[y, x + 1])
                    if up_out or lt_out:
                        cell[y, x] = c_strip if (mode == "deck_metal" and (x + y) % 6 < 2) else c_hi
                    elif dn_out or rt_out:
                        cell[y, x] = c_strip if (mode == "deck_metal" and (x + y) % 6 < 2) else c_mid
                else:
                    above1 = y >= 1 and mask_in[y - 1, x]
                    above2 = y >= 2 and mask_in[y - 2, x]
                    adj = (
                        (y + 1 < T and mask_in[y + 1, x])
                        or (x > 0 and mask_in[y, x - 1])
                        or (x + 1 < T and mask_in[y, x + 1])
                    )
                    if above1:
                        cell[y, x] = c_sh if x % 8 != 0 else c_line
                    elif above2:
                        cell[y, x] = out_shadow
                    elif adj:
                        cell[y, x] = out_shadow
                    else:
                        cell[y, x] = out_tex[y, x]
        tiles[m] = cell
    return tiles


def build_road_autotile_tiles(spec: dict[str, Any]) -> tuple[dict[int, np.ndarray], list[np.ndarray], np.ndarray]:
    """Return (canon_47_map, interior_5_variants, outer_tex) for one road autotile spec."""
    slug = spec["slug"]
    variants = _make_interior_variants(slug)
    in_base = variants[0]
    out_tex = _make_outer_tex(spec["outerKind"])
    out_shadow = _outer_shadow_color(spec["outerKind"])
    estyle = spec["edgeStyle"]

    if estyle.startswith("curb34"):
        blobs = _build_curb34_blobs(in_base, out_tex, estyle, out_shadow)
    elif estyle.startswith("ruined_curb"):
        blobs = _build_ruined_curb_blobs(in_base, out_tex, out_shadow, stained=("stained" in estyle))
    elif estyle == "organic_verge":
        blobs = _build_organic_blobs(in_base, out_tex, slug, out_shadow)
    elif estyle.startswith("cobble_edge"):
        blobs = _build_cobble_edge_blobs(in_base, out_tex, estyle, slug, out_shadow)
    elif estyle.startswith("deck_"):
        blobs = _build_deck_frame_blobs(in_base, out_tex, estyle, out_shadow)
    else:
        raise ValueError(f"Unknown edgeStyle: {estyle}")

    # Stamp subtle organic wear ONLY on non-repeating corner/endpoint/T-junction masks so straight
    # runs (m=5, 10) and straight outer borders never exhibit 16px repeating "zipper" cracks!
    wear_masks = {1, 2, 3, 4, 6, 8, 9, 12, 15, 47, 79, 143, 191, 223, 239, 247}
    if slug in ("damaged", "apocalypse", "zombieland", "badlands", "lava-ash"):
        for m, cell in blobs.items():
            if m not in wear_masks:
                continue
            roll = _h2(m, len(slug), 313)
            if roll > 180:
                continue
            if slug == "damaged":
                _draw_crack_polyline(cell, [(4 + (m % 3), 5), (8, 7 + (m % 2)), (11, 10)], rc("asphalt", 1), rc("tarmac", 3))
            elif slug == "apocalypse":
                _draw_crack_polyline(cell, [(4, 5 + (m % 2)), (8, 8), (11, 6 + (m % 3))], rc("asphalt", 1), rc("tarmac", 3), moss=rc("foliage", 2))
            elif slug == "zombieland":
                _draw_crack_polyline(cell, [(4, 6), (8, 8), (11, 10)], rc("asphalt", 1), rc("tarmac", 3), moss=rc("moss", 1))
                if roll < 95:
                    _set(cell, 9, 6, rc("maple", 1))
                    _set(cell, 10, 6, rc("maple", 2))
                    _set(cell, 9, 7, rc("maple", 1))
            elif slug == "badlands":
                _draw_crack_polyline(cell, [(4, 6 + (m % 2)), (8, 8), (11, 7)], rc("tarmac", 2), rc("earth", 2))
            elif slug == "lava-ash":
                if roll < 130:
                    _draw_crack_polyline(cell, [(5, 7), (8, 8), (10, 7)], rc("red", 2), rc("red", 1))

    return blobs, variants, out_tex


# Non-repeating 4x4 interior variant index map (values 0..4)
INTERIOR_4X4_PATTERN: tuple[int, ...] = (
    0, 1, 0, 4,
    2, 0, 3, 0,
    0, 4, 0, 1,
    3, 0, 2, 0,
)



# Public aliases for shared primitives
draw_crack_polyline = _draw_crack_polyline
inside_slab_mask = _inside_slab_mask
make_outer_tex = _make_outer_tex
outer_shadow_color = _outer_shadow_color

# Non-repeating 4x4 interior variant index map (values 0..4)
INTERIOR_4X4_PATTERN: tuple[int, ...] = (
    0, 1, 0, 4,
    2, 0, 3, 0,
    0, 4, 0, 1,
    3, 0, 2, 0,
)


def write_road_autotile_folder(spec: dict[str, Any], out_root: Path) -> Path:
    rdir = out_root / spec["slug"]
    rdir.mkdir(parents=True, exist_ok=True)
    blobs, variants, out_tex = build_road_autotile_tiles(spec)
    for m, arr in blobs.items():
        Image.fromarray(arr, "RGBA").save(rdir / f"m_{m:03d}.png")
    for idx, arr in enumerate(variants):
        Image.fromarray(arr, "RGBA").save(rdir / f"v_{idx}.png")
    Image.fromarray(out_tex, "RGBA").save(rdir / "outer.png")
    return rdir


def _load_preview_chars(charset_png: Path | None) -> list[Image.Image]:
    if not charset_png or not charset_png.is_file():
        return []
    sheet = Image.open(charset_png).convert("RGBA")
    if sheet.width < 288 or sheet.height < 256:
        return []
    return [
        sheet.crop(((i % 4) * 72 + 24, (i // 4) * 128 + 64, (i % 4) * 72 + 48, (i // 4) * 128 + 96))
        for i in range(4)
    ]


def render_terrain_qa_sheet(
    folder: Path,
    out_png: Path,
    *,
    topology: str = "47-blob",
    charset_png: Path | None = None,
    scale: int = 3,
) -> Path:
    """Render a zoomed live autotile/elevation test map (+ optional 24x32 RPG character sprites on top)."""
    chars = _load_preview_chars(charset_png)

    if topology == "47-blob":
        blobs = {m: Image.open(folder / f"m_{m:03d}.png").convert("RGBA") for m in CANON_MASKS}
        variants = [
            Image.open(folder / f"v_{i}.png").convert("RGBA")
            if (folder / f"v_{i}.png").is_file()
            else blobs[255]
            for i in range(5)
        ]
        outer = Image.open(folder / "outer.png").convert("RGBA") if (folder / "outer.png").is_file() else Image.new("RGBA", (T, T), rc("lawn", 3))
        layout = [
            "....................",
            "..#...###.....####..",
            "......#.#....#####..",
            ".######.#....#####..",
            ".#......#....#####..",
            ".#.######....##.##..",
            ".#.##........##.....",
            ".#.####..######.....",
            "......#..#....#.....",
            "..#####..######.###.",
            "..#####.........#...",
            "..#####..########...",
            "..#####.............",
            "....................",
        ]
        H, W = len(layout), len(layout[0])
        canvas = Image.new("RGBA", (W * T, H * T))

        def is_on(x: int, y: int) -> bool:
            return 0 <= x < W and 0 <= y < H and layout[y][x] == "#"

        for y in range(H):
            for x in range(W):
                if not is_on(x, y):
                    canvas.paste(outer, (x * T, y * T))
                    continue
                m = 0
                if is_on(x, y - 1): m |= 1
                if is_on(x + 1, y): m |= 2
                if is_on(x, y + 1): m |= 4
                if is_on(x - 1, y): m |= 8
                if is_on(x + 1, y - 1): m |= 16
                if is_on(x + 1, y + 1): m |= 32
                if is_on(x - 1, y + 1): m |= 64
                if is_on(x - 1, y - 1): m |= 128
                cm = canon_mask(m)
                if cm == 255:
                    vidx = INTERIOR_4X4_PATTERN[(y % 4) * 4 + (x % 4)]
                    canvas.paste(variants[vidx], (x * T, y * T))
                else:
                    canvas.paste(blobs[cm], (x * T, y * T))

        if chars:
            for ci, (gx, gy) in enumerate(((4, 11), (14, 4), (9, 12))):
                sp = chars[ci % len(chars)]
                canvas.alpha_composite(sp, (gx * T + 8 - 12, (gy + 1) * T - 32))

    elif topology == "16-mask":
        tiles16 = {m: Image.open(folder / f"m_{m:02d}.png").convert("RGBA") for m in MASKS_16}
        bg_tile = Image.open(folder / "outer.png").convert("RGBA") if (folder / "outer.png").is_file() else Image.fromarray(_make_outer_tex("grass_lawn"), "RGBA")
        layout = [
            "................",
            "..#####..#####..",
            "..#...#..#...#..",
            "..#.#.#..#####..",
            "..#...#....#....",
            "..#####..#####..",
            "................",
            "..##.########...",
            ".....#..#...#...",
            "..####..#####...",
            "................",
        ]
        H, W = len(layout), len(layout[0])
        canvas = Image.new("RGBA", (W * T, H * T))

        def is_on(x: int, y: int) -> bool:
            return 0 <= x < W and 0 <= y < H and layout[y][x] == "#"

        for y in range(H):
            for x in range(W):
                canvas.paste(bg_tile, (x * T, y * T))
                if not is_on(x, y):
                    continue
                m = 0
                if is_on(x, y - 1): m |= 1
                if is_on(x + 1, y): m |= 2
                if is_on(x, y + 1): m |= 4
                if is_on(x - 1, y): m |= 8
                canvas.alpha_composite(tiles16[m], (x * T, y * T))
        if chars:
            for ci, (gx, gy) in enumerate(((4, 3), (11, 2), (7, 6))):
                sp = chars[ci % len(chars)]
                canvas.alpha_composite(sp, (gx * T + 8 - 12, (gy + 1) * T - 32))

    else:
        # Generic grid sheet for cliff-34 / prop-kit
        pngs = sorted(p for p in folder.glob("*.png") if not p.stem.endswith("-x4"))
        cols = min(8, max(1, len(pngs)))
        rows = math.ceil(len(pngs) / cols)
        max_w = max((Image.open(p).width for p in pngs), default=T)
        max_h = max((Image.open(p).height for p in pngs), default=T)
        pad = 4
        canvas = Image.new("RGBA", (cols * (max_w + pad) + pad, rows * (max_h + pad) + pad), rc("lawn", 3))
        for i, p in enumerate(pngs):
            im = Image.open(p).convert("RGBA")
            gx, gy = i % cols, i // cols
            canvas.alpha_composite(im, (pad + gx * (max_w + pad), pad + gy * (max_h + pad)))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    canvas.resize((canvas.width * scale, canvas.height * scale), Image.NEAREST).save(out_png)
    return out_png


def render_autotile_vqa_sheet(slug: str, out_png: Path, src_root: Path) -> Path:
    return render_terrain_qa_sheet(src_root / slug, out_png, topology="47-blob")


# ---------------------------------------------------------------------------
# Terrain Pack Registry (extensible across roads + Packs A..F)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class TerrainPackDef:
    pack_id: str
    title: str
    kind: str  # key in TERRAIN_KIND_BUDGETS
    default_out_rel: str
    specs: Callable[[], list[dict[str, Any]]]
    builder: Callable[[dict[str, Any], Path], Path]


def _roads_specs() -> list[dict[str, Any]]:
    return ROAD_AUTOTILE_SPECS


TERRAIN_PACK_REGISTRY: dict[str, TerrainPackDef] = {
    "roads": TerrainPackDef(
        pack_id="roads",
        title="16 Keyword 8-Way 47-Blob Road & Path Autotiles",
        kind="road",
        default_out_rel="tiledata/modern-city/global2000/road_autotiles",
        specs=_roads_specs,
        builder=write_road_autotile_folder,
    ),
}


def register_terrain_pack(pack: TerrainPackDef) -> None:
    TERRAIN_PACK_REGISTRY[pack.pack_id] = pack


_BUILTIN_PACKS_REGISTERED = False


def _ensure_builtin_packs_registered() -> None:
    global _BUILTIN_PACKS_REGISTERED
    if _BUILTIN_PACKS_REGISTERED:
        return
    _BUILTIN_PACKS_REGISTERED = True
    from .terrain_pack_biomes import PACK_E_BIOMES
    from .terrain_pack_cliffs import PACK_C_CLIFFS
    from .terrain_pack_fences import PACK_B_FENCES
    from .terrain_pack_props import PACK_F_PROPS
    from .terrain_pack_tracks import PACK_D_TRACKS
    from .terrain_pack_water import PACK_A_WATER

    for pack in (PACK_A_WATER, PACK_B_FENCES, PACK_C_CLIFFS, PACK_D_TRACKS, PACK_E_BIOMES, PACK_F_PROPS):
        register_terrain_pack(pack)


def list_terrain_packs() -> list[dict[str, Any]]:
    _ensure_builtin_packs_registered()
    out = []
    for pid, pdef in TERRAIN_PACK_REGISTRY.items():
        budget = TERRAIN_KIND_BUDGETS[pdef.kind]
        specs = pdef.specs()
        out.append({
            "packId": pid,
            "title": pdef.title,
            "kind": pdef.kind,
            "topology": budget.topology,
            "slugs": len(specs),
            "defaultOut": pdef.default_out_rel,
            "maxInStd": budget.max_in_std,
            "maxInGrad": budget.max_in_grad,
        })
    return out


def build_terrain_pack(
    pack_id: str,
    *,
    out_root: Path | None = None,
    vqa_dir: Path | None = None,
    charset_png: Path | None = None,
    palette_path: Path | None = None,
) -> dict[str, Any]:
    _ensure_builtin_packs_registered()
    if pack_id not in TERRAIN_PACK_REGISTRY:
        raise ValueError(f"Unknown terrain pack {pack_id!r} (available: {sorted(TERRAIN_PACK_REGISTRY)})")
    pdef = TERRAIN_PACK_REGISTRY[pack_id]
    budget = TERRAIN_KIND_BUDGETS[pdef.kind]
    target_root = out_root if out_root is not None else Path(pdef.default_out_rel)
    summary: dict[str, Any] = {}
    all_errors: list[str] = []

    for spec in pdef.specs():
        slug = spec["slug"]
        rdir = pdef.builder(spec, target_root)
        ok, metrics, errs = verify_terrain_pack_dir(rdir, kind=pdef.kind, palette_path=palette_path)
        if not ok:
            all_errors.extend(f"{slug}/{e}" for e in errs)
        if vqa_dir is not None:
            render_terrain_qa_sheet(
                rdir,
                vqa_dir / f"{slug}_sheet.png",
                topology=budget.topology,
                charset_png=charset_png,
            )
        summary[slug] = {**metrics, "ok": ok}

    if all_errors:
        raise RuntimeError(f"Terrain pack {pack_id!r} verification failed:\n" + "\n".join(all_errors[:25]))
    return summary
