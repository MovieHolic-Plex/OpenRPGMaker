#!/usr/bin/env python3
"""T03: 11 Meadows, Wildflowers & Living Biome Turfs generator (Cycle-1 VQA Redraw).

Produces 64x64 shared-seam turf masters, 47 canonical blob cells + 16 body sub-cells,
dual-context (grass + stone) QA cards, and batch manifest under:
  tiledata/beodeul-terrain-overhaul/t03/

Cycle-1 Adversarial VQA Architecture:
  - ZERO focal landmarks in `b00` (`sub_idx == 0`): no blossoms, buds, cyan/purple slashes,
    crimson pods, dark 2x2 blocks, or horizontal ladder bars in `b00`, eliminating 16px
    grid stamping along 2-wide corridors and 5x4 patch perimeters.
  - Moat-free, density-matched stratified 4x4 weave: `b00` wraps uniformly across all
    16x16 torus coordinates (`16 / 256` zone density), while `b01..b15` preserve the
    outer `0..1, 14..15` seam weave intact and re-weave `(2..13, 2..13)` at the exact
    same `9 / 144` zone density (`FRAME_SEAM == 0`, `border_mismatch == 0`).
  - Biome bases harmonize with `bg_grass_16.png` (`#4b8c3c` / `#768644`) so upgraded
    `synthesize_turf_47` feathers `[L: grass]` organically over 4-7px with zero box outline.
  - Strict low-contrast walkable caps: `oklab_dl_span <= 19.5` (`<= 18.0` for
    `beodeul_ter_abyss_flower_carpet`), `adj_oklab_dl <= 3.2`, `pv == 0`, `av == 0`.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import _parse_hex, load_palette, pixel_sha256, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    Color,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_turf_47,
    verify_shared_seam_64,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
ANCHOR_DIR = REPO_ROOT / "tiledata" / "beodeul-terrain-overhaul" / "anchors"
OUT_ROOT = REPO_ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t03"

Grid = list[list[Color]]
Shape = tuple[tuple[int, int], ...]


def _h32(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 2246822519 + 0x9E3779B9) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for hx in hexes:
            rgb = _parse_hex(hx)
            if rgb is None:
                raise ValueError(f"Invalid hex {hx!r} in ramp {name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


# Compact 2-3px organic leaf/blade micro-shapes (no 3x1 horizontal ladder bars, no 2x2 blocks)
LEAF_MICRO_SHAPES: tuple[Shape, ...] = (
    ((0, 0), (1, 0), (0, 1)),
    ((0, 0), (1, 1), (0, 1)),
    ((1, 0), (0, 1), (1, 1)),
    ((0, 0), (1, 0), (1, 1)),
    ((0, 1), (1, 0)),
    ((0, 0), (1, 1)),
    ((0, 0), (1, 0)),
    ((0, 0), (0, 1)),
)

# Directional upward/NE wind-combed blade shapes (for tall & dry grass)
BLADE_MICRO_SHAPES: tuple[Shape, ...] = (
    ((0, 2), (0, 1), (1, 0)),
    ((0, 2), (1, 1), (1, 0)),
    ((0, 1), (1, 0), (1, -1)),
    ((0, 1), (0, 0), (1, 0)),
    ((0, 1), (1, 0)),
    ((0, 0), (0, 1)),
)

# Soft 3-5px rounded bryophyte cushion shapes (for moss & moorland)
MOUND_MICRO_SHAPES: tuple[Shape, ...] = (
    ((0, 0), (1, 0), (0, 1), (1, 1), (2, 1)),
    ((1, 0), (2, 0), (0, 1), (1, 1), (2, 1)),
    ((0, 0), (1, 0), (2, 0), (1, 1)),
    ((0, 0), (1, 0), (1, 1), (2, 1)),
)


def _scrub_bars_and_blocks_16(tile16: Grid, base_col: Color, mid_col: Color, *, allow_mounds: bool = False) -> None:
    """Break any accidental >=4px straight horizontal/vertical bar or harsh 2x2 dark block in b00."""
    for y in range(16):
        for x in range(16):
            c = tile16[y][x]
            if c == base_col:
                continue
            # Break >=4px horizontal bars on the 16x16 torus
            if all(tile16[y][(x + d) % 16] == c for d in range(4)):
                tile16[y][(x + 2) % 16] = mid_col
            # Break >=4px vertical bars on the 16x16 torus
            if all(tile16[(y + d) % 16][x] == c for d in range(4)):
                tile16[(y + 2) % 16][x] = mid_col
            if not allow_mounds:
                if (
                    tile16[y][(x + 1) % 16] == c
                    and tile16[(y + 1) % 16][x] == c
                    and tile16[(y + 1) % 16][(x + 1) % 16] == c
                ):
                    tile16[(y + 1) % 16][(x + 1) % 16] = mid_col


def _make_moat_free_weave_64(
    base_col: Color,
    pass_a_tones: tuple[Color, ...],
    pass_b_tones: tuple[Color, ...],
    *,
    shapes: tuple[Shape, ...] = LEAF_MICRO_SHAPES,
    seed: int,
    allow_mounds: bool = False,
) -> Grid:
    """Build a moat-free, landmark-free `b00` torus weave + 15 density-matched `b01..b15` variants."""
    tile16: Grid = [[base_col for _ in range(16)] for _ in range(16)]

    # 16 stratified 4x4 torus zones on b00 -> uniform coverage across center AND edges (zero moats)
    for pass_idx, tones in enumerate((pass_a_tones, pass_b_tones)):
        for gy in range(4):
            for gx in range(4):
                h = _h32(gx * 7 + pass_idx * 31, gy * 13 + pass_idx * 19, seed)
                jx = h % 4
                jy = (h >> 3) % 4
                shape = shapes[(h >> 6) % len(shapes)]
                col = tones[(h >> 11) % len(tones)]
                cx = gx * 4 + jx
                cy = gy * 4 + jy
                for dx, dy in shape:
                    tile16[(cy + dy) % 16][(cx + dx) % 16] = col

    _scrub_bars_and_blocks_16(tile16, base_col, pass_a_tones[0], allow_mounds=allow_mounds)

    # Tile b00 across 64x64 first
    grid: Grid = [[tile16[y % 16][x % 16] for x in range(64)] for y in range(64)]

    # Re-weave ONLY interior (2..13, 2..13) of b01..b15 at identical 9/144 == 16/256 zone density!
    # b00 (sub_idx == 0) stays 100% pure landmark-free torus weave; seam ring 0..1, 14..15 stays intact!
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for ly in range(2, 14):
            for lx in range(2, 14):
                grid[oy + ly][ox + lx] = base_col

        for pass_idx, tones in enumerate((pass_a_tones, pass_b_tones)):
            for zy, base_ly in enumerate((2, 6, 10)):
                for zx, base_lx in enumerate((2, 6, 10)):
                    h = _h32(sub_idx * 41 + zx * 7 + pass_idx * 29, zy * 17 + pass_idx * 23, seed + 777)
                    lx = base_lx + (h % 3)
                    ly = base_ly + ((h >> 3) % 3)
                    shape = shapes[(h >> 6) % len(shapes)]
                    col = tones[(h >> 11) % len(tones)]
                    for dx, dy in shape:
                        px, py = lx + dx, ly + dy
                        if 2 <= px <= 13 and 2 <= py <= 13:
                            grid[oy + py][ox + px] = col

    return grid


def _put(grid: Grid, ox: int, oy: int, lx: int, ly: int, col: Color, *, margin: int = 2) -> None:
    if margin <= lx <= 15 - margin and margin <= ly <= 15 - margin:
        grid[oy + ly][ox + lx] = col


def _interior_anchors(sub_idx: int, max_count: int, seed: int) -> list[tuple[int, int]]:
    """Pick 1..max_count asymmetric, well-separated positions in (3..12, 3..12) for sub_idx >= 1."""
    if sub_idx <= 0:
        return []
    # Vary count naturally across b01..b15 so blooms never form a 1-per-tile grid
    h0 = _h32(sub_idx * 19, seed + 5, seed)
    if max_count <= 1:
        target = 0 if (sub_idx in (3, 7, 13)) else 1
    else:
        r = h0 % 5
        target = 1 if r in (0, 1, 2) else (2 if r == 3 else 0)
        # Ensure the 6 center QA sub-cells {8,10,11,12,14,15} show rich asymmetric variety
        if sub_idx in (10, 14):
            target = 2
        elif sub_idx in (8, 11, 15):
            target = 1
        elif sub_idx == 12 and max_count >= 2:
            target = 1

    pts: list[tuple[int, int]] = []
    for attempt in range(40):
        if len(pts) >= target:
            break
        h = _h32(sub_idx * 97 + sub_idx * sub_idx * 13 + attempt * 7, seed + sub_idx * 29 + attempt * 13, seed ^ 0x3C91)
        lx = 3 + ((h + sub_idx * 3) % 9)          # 3..11 decorrelated across neighbor cells
        ly = 3 + (((h >> 5) + sub_idx * 5) % 9)   # 3..11 decorrelated across neighbor cells
        if all((lx - ax) ** 2 + (ly - ay) ** 2 >= 22 for ax, ay in pts):
            pts.append((lx, ly))
    return pts


def _grid_to_image(grid: Grid) -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    im.putdata([grid[y][x] for y in range(64) for x in range(64)])
    return im


# ---------------------------------------------------------------------------
# 11 Biome Turf Generators (Cycle-1 VQA Compliant)
# ---------------------------------------------------------------------------


def gen_grass_clover(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """1. Seamless 3-leaf clover micro-weave across b00..b15; sparse white clover blooms ONLY in b01..b15."""
    c_base = R["lawn"][3]     # #4b8c3c L=57.8 (exact bg_grass_16 primary!)
    c_sage = R["midori"][4]   # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_leaf = R["lawn"][4]     # #5c9c3d L=62.8
    c_calyx = R["midori"][5]  # #7ea67e L=68.5
    c_iv0 = R["pavement"][5]  # #b2aca8 L=74.8
    c_iv1 = R["white"][2]     # #b4b0be L=76.5  (max dL = 76.5 - 57.8 = 18.7 <= 19.5)

    # Trefoil shamrock leaf micro-shapes woven across b00 AND b01..b15
    trefoil_shapes: tuple[Shape, ...] = (
        ((0, 1), (1, 0), (2, 1)),      # 3-leaf shamrock crown
        ((0, 0), (2, 0), (1, 1)),      # inverted 3-leaf trefoil
        ((0, 0), (1, 0), (0, 1)),      # compact clover leaf trio
        ((1, 0), (0, 1), (1, 1)),      # compact clover leaf trio
    )
    grid = _make_moat_free_weave_64(
        c_base,
        pass_a_tones=(c_moss, c_sage, c_em, c_base),
        pass_b_tones=(c_leaf, c_leaf, c_em, c_moss),
        shapes=trefoil_shapes,
        seed=1301,
    )

    # Sparse white clover flowerheads ONLY in b01..b15 (zero blooms in b00!)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1301)):
            _put(grid, ox, oy, cx, cy, c_iv1)
            _put(grid, ox, oy, cx + (1 if i == 0 else -1), cy, c_iv0)
            _put(grid, ox, oy, cx, cy + 1, c_calyx)
            _put(grid, ox, oy, cx - 1, cy + 1, c_leaf)

    return _grid_to_image(grid), c_base, "Lush Clover Turf"


def gen_grass_tall(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """2. Crisp 2-4px wind-brushed upward/diagonal grass blade clusters; zero central olive blob in b00."""
    c_root = R["lawn"][1]     # #2f6a36 L=47.1
    c_dark = R["lawn"][2]     # #3d7b39 L=52.5
    c_base = R["lawn"][3]     # #4b8c3c L=57.8
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_tip = R["lawn"][4]      # #5c9c3d L=62.8  (max dL = 62.8 - 47.1 = 15.7 <= 19.5)

    grid = _make_moat_free_weave_64(
        c_base,
        pass_a_tones=(c_dark, c_dark, c_em, c_moss),
        pass_b_tones=(c_tip, c_tip, c_dark, c_em),
        shapes=BLADE_MICRO_SHAPES,
        seed=1302,
    )

    # Add slender 3-4px wind-combed blade sheaves in b01..b15 (varying interior positions, zero blobs)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1302)):
            _put(grid, ox, oy, cx, cy + 1, c_root if i == 0 else c_dark)
            _put(grid, ox, oy, cx, cy, c_dark)
            _put(grid, ox, oy, cx + 1, cy - 1, c_tip)
            _put(grid, ox, oy, cx + 1, cy, c_em if (sub_idx + i) % 2 == 0 else c_moss)

    return _grid_to_image(grid), c_base, "Wind-Brushed Tall Grass"


def gen_grass_moss(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """3. Soft rounded 3-5px cushion-moss mounds; zero dark slash or yellow dot in b00, zero 1px confetti."""
    c_crev = R["lawn"][2]     # #3d7b39 L=52.5
    c_cool = R["lawn"][3]     # #4b8c3c L=57.8
    c_warm = R["moss"][3]     # #768644 L=59.2
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_velv = R["moss"][4]     # #98a85e L=70.2  (max dL = 70.2 - 52.5 = 17.7 <= 19.5)

    grid = _make_moat_free_weave_64(
        c_cool,
        pass_a_tones=(c_warm, c_warm, c_crev, c_cool),
        pass_b_tones=(c_warm, c_lush, c_warm, c_cool),
        shapes=MOUND_MICRO_SHAPES,
        seed=1303,
        allow_mounds=True,
    )

    # Plump velvety cushion-moss domes in b01..b15 ONLY (grouped 2-3px crowns, never 1px dots)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1303)):
            crown = c_velv if i == 0 else c_lush
            _put(grid, ox, oy, cx, cy - 1, crown)
            _put(grid, ox, oy, cx + 1, cy - 1, crown)
            _put(grid, ox, oy, cx - 1, cy, c_warm)
            _put(grid, ox, oy, cx, cy, c_warm)
            _put(grid, ox, oy, cx + 1, cy, c_lush)
            _put(grid, ox, oy, cx, cy + 1, c_crev)
            _put(grid, ox, oy, cx + 1, cy + 1, c_crev)

    return _grid_to_image(grid), c_warm, "Velvety Cushion-Moss Carpet"


def gen_grass_dry(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """4. Directional 2-4px golden-ochre dry straw tufts blending with olive-sage meadow (zero pink/grey dirt)."""
    c_root = R["lawn"][2]     # #3d7b39 L=52.5
    c_straw = R["straw"][2]   # #857644 L=56.8
    c_lawn = R["lawn"][3]     # #4b8c3c L=57.8 (olive-meadow harmony!)
    c_ochre = R["cedar"][3]   # #9a7048 L=57.9
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_wheat = R["cedar"][4]   # #b88e5c L=67.5
    c_gold = R["straw"][3]    # #aa9c5c L=69.0
    c_pale = R["moss"][4]     # #98a85e L=70.2  (max dL = 70.2 - 52.5 = 17.7 <= 19.5)

    # b00 + base weave: directional dry olive-straw blades with zero pink/grey confetti & zero brown moats
    grid = _make_moat_free_weave_64(
        c_moss,
        pass_a_tones=(c_straw, c_straw, c_lawn, c_root),
        pass_b_tones=(c_straw, c_moss, c_ochre, c_lawn),
        shapes=BLADE_MICRO_SHAPES,
        seed=1304,
    )

    # Golden-ochre sunlit straw sheaves in b01..b15 (directional 3-4px blades, never single-pixel dots)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1304)):
            tip = c_gold if i == 0 else c_wheat
            _put(grid, ox, oy, cx, cy + 1, c_ochre)
            _put(grid, ox, oy, cx, cy, c_straw)
            _put(grid, ox, oy, cx + 1, cy, tip)
            _put(grid, ox, oy, cx + 1, cy - 1, tip)
            _put(grid, ox, oy, cx + 2, cy - 1, c_pale if i == 0 else c_gold)

    return _grid_to_image(grid), c_moss, "Dry Steppe Grass"


def gen_grass_heath(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """5. Landmark-free olive-sage heather foliage weave in b00; varied pink heather sprigs ONLY in b01..b15."""
    c_calyx = R["pink"][2]    # #984c6a L=51.9
    c_root = R["lawn"][2]     # #3d7b39 L=52.5
    c_peat = R["straw"][2]    # #857644 L=56.8
    c_lawn = R["lawn"][3]     # #4b8c3c L=57.8 (harmonizes with bg_grass_16!)
    c_sage = R["midori"][4]   # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_mauve = R["kinari"][1]  # #94808a L=62.1
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_bud = R["pink"][3]      # #c47088 L=64.5
    c_lt = R["midori"][5]     # #7ea67e L=68.5  (max dL = 68.5 - 51.9 = 16.6 <= 19.5)

    grid = _make_moat_free_weave_64(
        c_lawn,
        pass_a_tones=(c_sage, c_moss, c_peat, c_root),
        pass_b_tones=(c_sage, c_lush, c_root, c_moss),
        shapes=LEAF_MICRO_SHAPES,
        seed=1305,
    )

    # Pink/mauve highland heather sprigs ONLY in b01..b15 (zero pink dots in b00!)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1305)):
            _put(grid, ox, oy, cx, cy, c_bud)
            _put(grid, ox, oy, cx + 1, cy - 1, c_mauve if i == 0 else c_bud)
            _put(grid, ox, oy, cx, cy + 1, c_calyx)
            _put(grid, ox, oy, cx - 1, cy, c_lt if i == 0 else c_sage)

    return _grid_to_image(grid), c_moss, "Highland Heath Turf"


def gen_grass_blue_moonflower(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """6. Pure emerald-meadow leaf weave in b00; asymmetric sky-blue moonflowers ONLY in b01..b15."""
    c_dark = R["lawn"][3]     # #4b8c3c L=57.8 (matches bg_grass_16!)
    c_sage = R["midori"][4]   # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_cup = R["glass"][4]     # #5490a8 L=62.2
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_az0 = R["blue"][4]      # #6c98cc L=66.9
    c_az1 = R["tile"][5]      # #92a8b8 L=72.0
    c_az2 = R["glass"][5]     # #86b8c8 L=75.3  (max dL = 75.3 - 57.8 = 17.5 <= 19.5)

    # Rich green leaf contrast (57.8 <-> 62.8) with zero pale speckles in b00
    grid = _make_moat_free_weave_64(
        c_dark,
        pass_a_tones=(c_lush, c_em, c_moss, c_lush),
        pass_b_tones=(c_lush, c_lush, c_em, c_sage),
        shapes=LEAF_MICRO_SHAPES,
        seed=1306,
    )

    # Sky-azure moonflowers ONLY in b01..b15 (zero blue flowers or olive L-blocks in b00!)
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1306)):
            if i == 0 and sub_idx % 3 != 0:
                # 4-petal chalice moonflower
                _put(grid, ox, oy, cx, cy - 1, c_az2)
                _put(grid, ox, oy, cx - 1, cy, c_az2)
                _put(grid, ox, oy, cx + 1, cy, c_az1)
                _put(grid, ox, oy, cx, cy, c_az0)
                _put(grid, ox, oy, cx, cy + 1, c_cup)
            else:
                # 3px crescent moonflower bud
                _put(grid, ox, oy, cx, cy, c_az2)
                _put(grid, ox, oy, cx + 1, cy, c_az1)
                _put(grid, ox, oy, cx, cy + 1, c_az0)

    return _grid_to_image(grid), c_dark, "Blue Moonflower Meadow"


def gen_grass_white_flower(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """7. Clean wildflower-meadow leaf weave in b00 (zero ladder rungs!); white/yellow blooms ONLY in b01..b15."""
    c_dark = R["lawn"][3]     # #4b8c3c L=57.8
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_calyx = R["midori"][5]  # #7ea67e L=68.5
    c_iv0 = R["pavement"][5]  # #b2aca8 L=74.8
    c_pol = R["yellow"][3]    # #d4ac38 L=76.1
    c_iv1 = R["white"][2]     # #b4b0be L=76.5  (max dL = 76.5 - 57.8 = 18.7 <= 19.5)

    # Pure green leaf weave (57.8 <-> 62.8) in b00: zero pale speckles, zero ladder bars, zero blooms!
    grid = _make_moat_free_weave_64(
        c_dark,
        pass_a_tones=(c_lush, c_moss, c_lush, c_em),
        pass_b_tones=(c_lush, c_lush, c_moss, c_lush),
        shapes=BLADE_MICRO_SHAPES,
        seed=1327,
    )

    # Crisp white & golden-heart wildflowers ONLY in b01..b15
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1307)):
            if i == 0:
                _put(grid, ox, oy, cx, cy - 1, c_iv1)
                _put(grid, ox, oy, cx - 1, cy, c_iv1)
                _put(grid, ox, oy, cx + 1, cy, c_iv0)
                _put(grid, ox, oy, cx, cy, c_pol)
                _put(grid, ox, oy, cx, cy + 1, c_calyx)
            else:
                _put(grid, ox, oy, cx, cy, c_iv1)
                _put(grid, ox, oy, cx + 1, cy, c_iv0)
                _put(grid, ox, oy, cx, cy + 1, c_pol)

    return _grid_to_image(grid), c_dark, "White Wildflower Meadow"


def gen_misty_moor_heather(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """8. Moat-free muted sage-olive moor foliage weave in b00; mauve heather sprigs ONLY in b01..b15."""
    c_deep = R["moss"][2]     # #566432 L=47.9
    c_bog = R["midori"][3]    # #3d6a5a L=48.7
    c_plum0 = R["kinari"][0]  # #6e5a6a L=49.3
    c_plum1 = R["pink"][2]    # #984c6a L=51.9
    c_root = R["lawn"][2]     # #3d7b39 L=52.5
    c_mist = R["pavement"][3]  # #767084 L=55.8 (interior heather calyx only — zero purple in b00!)
    c_peat = R["straw"][2]    # #857644 L=56.8
    c_lawn = R["lawn"][3]     # #4b8c3c L=57.8 (moor-grass base for seamless [L: grass] tufts!)
    c_sage = R["midori"][4]   # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_plum2 = R["kinari"][1]  # #94808a L=62.1
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_plum3 = R["pink"][3]    # #c47088 L=64.5  (max dL = 64.5 - 47.9 = 16.6 <= 19.5)

    # Pure muted sage-olive-moor foliage stipple across b00..b15 (zero mauve/purple in b00, zero flat arches!)
    grid = _make_moat_free_weave_64(
        c_lawn,
        pass_a_tones=(c_sage, c_moss, c_peat, c_root),
        pass_b_tones=(c_moss, c_lush, c_root, c_sage),
        shapes=LEAF_MICRO_SHAPES,
        seed=3308,
        allow_mounds=False,
    )

    # Muted dusty-mauve/lavender heather sprigs strictly inside b01..b15
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 2308)):
            _put(grid, ox, oy, cx, cy - 1, c_plum3, margin=3)
            _put(grid, ox, oy, cx + 1, cy - 1, c_plum2, margin=3)
            _put(grid, ox, oy, cx, cy, c_plum1 if i == 0 else c_plum2, margin=3)
            _put(grid, ox, oy, cx - 1, cy, c_mist, margin=3)
            _put(grid, ox, oy, cx, cy + 1, c_plum0 if i == 0 else c_deep, margin=3)

    return _grid_to_image(grid), c_moss, "Misty Moor Heather"


def gen_glowing_mycelium(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """9. Low-contrast damp forest-moss bed in b00; glowing cyan/mint caps & arcs ONLY in b01..b15."""
    c_peat = R["straw"][2]    # #857644 L=56.8 (damp olive-brown humus!)
    c_base = R["lawn"][3]     # #4b8c3c L=57.8 (forest-moss harmony with bg_grass_16!)
    c_sage = R["midori"][4]   # #588868 L=58.3 (muted dark-teal moss!)
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_hyp0 = R["teal"][3]     # #3c9888 L=62.0
    c_hyp1 = R["glass"][4]    # #5490a8 L=62.2
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_node = R["midori"][5]   # #7ea67e L=68.5
    c_jade = R["green"][4]    # #68bc74 L=72.4
    c_sea = R["teal"][4]      # #6cbca0 L=73.6
    c_cyan = R["glass"][5]    # #86b8c8 L=75.3  (max dL = 75.3 - 56.8 = 18.5 <= 19.5)

    # Strictly damp forest-green, meadow-green, olive-brown & muted dark-teal moss in b00 (zero cyan '/' streaks!)
    grid = _make_moat_free_weave_64(
        c_base,
        pass_a_tones=(c_sage, c_moss, c_peat, c_em),
        pass_b_tones=(c_lush, c_sage, c_em, c_moss),
        shapes=LEAF_MICRO_SHAPES,
        seed=2309,
    )

    # Luminous cyan/mint mushroom caps & soft bioluminescent spore arcs strictly inside b01..b15 (4px inset)
    arc_offsets: tuple[tuple[tuple[int, int], ...], ...] = (
        ((-1, 1), (0, 1)),
        ((1, 1), (0, 1)),
        ((-1, 2), (0, 1)),
        ((1, 2), (0, 1)),
    )
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 2309)):
            mx = max(4, min(10, cx))
            my = max(4, min(10, cy))
            arc = arc_offsets[(sub_idx + i) % len(arc_offsets)]
            for k, (dx, dy) in enumerate(arc):
                _put(grid, ox, oy, mx + dx, my + dy, c_node if k == 1 else c_hyp0, margin=3)
            if i == 0:
                _put(grid, ox, oy, mx, my - 1, c_cyan, margin=3)
                _put(grid, ox, oy, mx + 1, my - 1, c_sea, margin=3)
                _put(grid, ox, oy, mx - 1, my, c_sea, margin=3)
                _put(grid, ox, oy, mx, my, c_jade, margin=3)
                _put(grid, ox, oy, mx + 1, my, c_hyp1, margin=3)
            else:
                _put(grid, ox, oy, mx, my, c_cyan, margin=3)
                _put(grid, ox, oy, mx + 1, my, c_jade, margin=3)

    return _grid_to_image(grid), c_base, "Glowing Mycelium Turf"


def gen_carnivore_vine_turf(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """10. Omnidirectional jungle-moss/creeper leaf bed in b00; coiled shoots & crimson buds ONLY in b01..b15."""
    c_deep = R["lawn"][1]     # #2f6a36 L=47.1
    c_mdeep = R["moss"][2]    # #566432 L=47.9
    c_pod0 = R["pink"][2]     # #984c6a L=51.9
    c_dark = R["lawn"][2]     # #3d7b39 L=52.5
    c_pod1 = R["maple"][4]    # #b44c3c L=54.9
    c_stem0 = R["straw"][2]   # #857644 L=56.8
    c_base = R["lawn"][3]     # #4b8c3c L=57.8 (eliminates dark boxy cutoff on bg_grass_16!)
    c_sage = R["midori"][4]   # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_stem1 = R["lawn"][4]    # #5c9c3d L=62.8
    c_pod2 = R["pink"][3]     # #c47088 L=64.5
    c_pod3 = R["aka"][5]      # #c87850 L=65.1  (max dL = 65.1 - 47.1 = 18.0 <= 19.5)

    # Omnidirectional creeping-leaf groundcover in b00..b15 (zero diagonal '/' trellis or red buds in b00!)
    grid = _make_moat_free_weave_64(
        c_base,
        pass_a_tones=(c_dark, c_moss, c_sage, c_mdeep),
        pass_b_tones=(c_stem1, c_dark, c_moss, c_base),
        shapes=LEAF_MICRO_SHAPES,
        seed=1310,
    )

    # Compact C-coiled creeper tendrils & closed crimson carnivore buds ONLY in b01..b15 (never diagonal slashes!)
    coil_templates: tuple[tuple[tuple[tuple[int, int], ...], tuple[int, int]], ...] = (
        (((-1, 1), (-2, 0), (-1, -1), (0, -1)), (1, 0)),
        (((1, 1), (2, 0), (1, -1), (0, -1)), (-1, 0)),
        (((-1, -1), (0, -2), (1, -1), (1, 0)), (0, 1)),
        (((1, -1), (0, 1), (-1, 1), (-1, 0)), (0, -1)),
    )
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 1310)):
            coil, (bx, by) = coil_templates[(sub_idx + i * 3) % len(coil_templates)]
            for k, (dx, dy) in enumerate(coil):
                _put(grid, ox, oy, cx + dx, cy + dy, c_stem1 if k % 2 == 0 else c_stem0)
                _put(grid, ox, oy, cx + dx, cy + dy + 1, c_deep if k == 0 else c_mdeep)
            if i == 0:
                is_crim = sub_idx % 2 == 0
                _put(grid, ox, oy, cx + bx, cy + by, c_pod2 if is_crim else c_pod3)
                _put(grid, ox, oy, cx + bx + 1, cy + by, c_pod1 if is_crim else c_pod0)
                _put(grid, ox, oy, cx + bx, cy + by + 1, c_pod0)

    return _grid_to_image(grid), c_base, "Carnivore Vine Turf"


def gen_abyss_flower_carpet(R: dict[str, list[Color]]) -> tuple[Image.Image, Color, str]:
    """11. Deep-teal, sage-green & meadow-emerald foliage weave in b00; cream & cyan blooms ONLY in b01..b15."""
    c_dark = R["lawn"][3]     # #4b8c3c L=57.8 (seamless meadow-edge harmony!)
    c_sage0 = R["midori"][4]  # #588868 L=58.3
    c_moss = R["moss"][3]     # #768644 L=59.2
    c_em = R["green"][3]      # #3c9858 L=60.8
    c_teal = R["teal"][3]     # #3c9888 L=62.0
    c_lush = R["lawn"][4]     # #5c9c3d L=62.8
    c_az = R["blue"][4]       # #6c98cc L=66.9 (interior sky-blue cup only!)
    c_sage = R["midori"][5]   # #7ea67e L=68.5
    c_sea = R["teal"][4]      # #6cbca0 L=73.6
    c_crm = R["concrete"][4]  # #b0aaa6 L=74.2
    c_iv0 = R["pavement"][5]  # #b2aca8 L=74.8
    c_gold = R["rooftile"][5]  # #e0a04c L=75.2
    c_cyan = R["glass"][5]    # #86b8c8 L=75.3  (max dL = 75.3 - 57.8 = 17.5 <= 18.0!)

    # Pure deep-teal, sage-green & meadow-emerald foliage weave in b00..b15 (zero sky-blue/periwinkle in b00!)
    grid = _make_moat_free_weave_64(
        c_dark,
        pass_a_tones=(c_lush, c_em, c_moss, c_sage0),
        pass_b_tones=(c_lush, c_em, c_sage0, c_lush),
        shapes=LEAF_MICRO_SHAPES,
        seed=3311,
    )

    # Cream-gold & sky-blue/cyan abyssal blooms strictly inside b01..b15
    for sub_idx in range(1, 16):
        ox, oy = (sub_idx % 4) * 16, (sub_idx // 4) * 16
        for i, (cx, cy) in enumerate(_interior_anchors(sub_idx, 2, 2311)):
            if i == 0:
                # 4-petal cream-gold or sky-blue/cyan eternal sanctuary lily
                is_cyan = sub_idx % 2 == 1
                p_main = c_cyan if is_cyan else c_iv0
                p_side = c_sea if is_cyan else c_crm
                _put(grid, ox, oy, cx, cy - 1, p_main, margin=3)
                _put(grid, ox, oy, cx - 1, cy, p_main, margin=3)
                _put(grid, ox, oy, cx + 1, cy, p_side, margin=3)
                _put(grid, ox, oy, cx, cy, c_az if is_cyan else c_gold, margin=3)
                _put(grid, ox, oy, cx, cy + 1, c_sea if is_cyan else c_sage, margin=3)
            else:
                # Twin luminous sanctuary floret
                is_cyan2 = sub_idx % 2 == 0
                _put(grid, ox, oy, cx, cy, c_cyan if is_cyan2 else c_iv0, margin=3)
                _put(grid, ox, oy, cx + 1, cy, c_sea if is_cyan2 else c_crm, margin=3)
                _put(grid, ox, oy, cx, cy + 1, c_az if is_cyan2 else c_gold, margin=3)

    return _grid_to_image(grid), c_dark, "Abyss Eternal Flower Carpet"


def main() -> int:
    ramps = _load_ramps()
    allowed_rgb = load_palette(PALETTE_PATH)
    bg_grass_16 = Image.open(ANCHOR_DIR / "bg_grass_16.png").convert("RGBA")
    bg_stone_16 = Image.open(ANCHOR_DIR / "bg_stone_16.png").convert("RGBA")

    specs = [
        ("beodeul_grass_clover", 19.5, 401, gen_grass_clover),
        ("beodeul_grass_tall", 19.5, 402, gen_grass_tall),
        ("beodeul_grass_moss", 19.5, 403, gen_grass_moss),
        ("beodeul_grass_dry", 19.5, 404, gen_grass_dry),
        ("beodeul_grass_heath", 19.5, 405, gen_grass_heath),
        ("beodeul_grass_blue_moonflower", 19.5, 406, gen_grass_blue_moonflower),
        ("beodeul_grass_white_flower", 19.5, 407, gen_grass_white_flower),
        ("beodeul_ter_misty_moor_heather", 19.5, 408, gen_misty_moor_heather),
        ("beodeul_ter_glowing_mycelium", 19.5, 409, gen_glowing_mycelium),
        ("beodeul_ter_carnivore_vine_turf", 19.5, 410, gen_carnivore_vine_turf),
        ("beodeul_ter_abyss_flower_carpet", 18.0, 411, gen_abyss_flower_carpet),
    ]

    masters_dir = OUT_ROOT / "masters"
    cells_root = OUT_ROOT / "cells"
    qa_dir = OUT_ROOT / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    manifest_entries = []
    errors_total = 0

    for autotile_id, dl_cap, turf_seed, fn in specs:
        master_64, tuft_shade, title = fn(ramps)
        master_path = masters_dir / f"{autotile_id}.png"
        master_64.save(master_path)

        rep = verify_shared_seam_64(
            master_path,
            allowed_rgb,
            is_liquid=False,
            max_oklab_dl=dl_cap,
            max_adj_dl=3.2,
            max_seam_ratio=1.35,
        )
        if not rep.ok:
            errors_total += 1
            print(f"[FAIL] {autotile_id}: {rep.errors}", file=sys.stderr)

        cells, bodies = synthesize_turf_47(
            master_64,
            grass_16=bg_grass_16,
            tuft_shade=tuft_shade,
            seed=turf_seed,
        )
        cdir = cells_root / autotile_id
        cdir.mkdir(parents=True, exist_ok=True)
        for m in CANON_47:
            c_path = cdir / f"m{m:03d}.png"
            cells[m].save(c_path)
            crep = verify_sprite(c_path, allowed_rgb, forbid_pure_black=True)
            if not crep.ok:
                errors_total += 1
                print(f"[CELL-FAIL] {autotile_id}/m{m:03d}.png: {crep.errors}", file=sys.stderr)
        for bi, b_im in enumerate(bodies):
            b_path = cdir / f"b{bi:02d}.png"
            b_im.save(b_path)

        qa_card = render_dual_context_qa_card(
            autotile_id,
            title,
            [(cells, bodies)],
            bg_grass_16,
            bg_stone_16,
        )
        qa_rel = f"qa/{autotile_id}.png"
        qa_path = OUT_ROOT / qa_rel
        qa_card.save(qa_path)

        m_rel = f"masters/{autotile_id}.png"
        manifest_entries.append(
            {
                "id": autotile_id,
                "frames": 1,
                "fps": 0,
                "qaCard": qa_rel,
                "masterSha256": rep.pixel_sha256,
                "qaCardSha256": pixel_sha256(qa_path),
                "masters": [m_rel],
                "masterSha256s": {m_rel: rep.pixel_sha256},
                "cellsSha256": compute_terrain_cells_digest(OUT_ROOT / "cells", autotile_id, 1),
            }
        )
        print(
            f"[OK] {autotile_id:36s} dL={rep.oklab_dl_span:4.1f}/{dl_cap:4.1f} "
            f"adj={rep.adj_oklab_dl:4.2f} seam={rep.subcell_seam_ratio:4.2f} "
            f"b00_dL={rep.b00_body_l_diff:4.2f} gradR={rep.b00_body_grad_ratio:4.2f} "
            f"sub={rep.distinct_subcells}"
        )

    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(manifest_entries)} terrains -> {manifest_path} (errors={errors_total})")
    return 1 if errors_total else 0


if __name__ == "__main__":
    raise SystemExit(main())
