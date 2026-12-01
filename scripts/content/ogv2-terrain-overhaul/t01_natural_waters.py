#!/usr/bin/env python3
"""T01 — 7 Natural Waters & Coastal Streams generator (Cycle-1 VQA Redraw).

Key architectural guarantees:
1. `b00` (sampled 1:1 by all `m != 255` shore/channel tiles) contains ZERO static
   pebble/stone/brown/tan blocks, ZERO isolated high-contrast white/mint bars, and
   ZERO boxy `[` / `C` vertical-hook artifacts. Instead, `b00..b15` share a silky,
   low-contrast, strictly horizontal 16x16-periodic laminar water weave (5 airy
   staggered courses across 16px, wrapping seamlessly in both x and y) that glides
   smoothly across every frame (`f0..F-1`).
2. Cushioned specular glints, ocean whitecaps, jade sparkles, bog-gas bubble rings,
   breaking surf foam, rapid whitewater V-wakes, and warm cream mineral bubbles are
   layered strictly inside `b01..b15` (`m == 255` interior sub-cells) within `(2..13, 2..13)`.
3. Six wild natural waters use `synthesize_basin_47(..., style="natural")` scalloped
   3/4 rock/cobble/peat/sandstone/granite/travertine banks with soft natural outer
   lips and deep submerged waterline shadows; `beodeul_water_jade_pond` uses the
   upgraded 6px 2-course staggered mossy dressed-stone `style="ashlar"` sanctuary wall.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
OGV2_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, pixel_sha256, verify_sprite  # noqa: E402
from objectgen_v2.terrain import (  # noqa: E402
    CANON_47,
    BasinRimSpec,
    Color,
    compute_terrain_cells_digest,
    render_dual_context_qa_card,
    synthesize_basin_47,
    verify_shared_seam_64,
)

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
ANCHORS_DIR = REPO_ROOT / "tiledata" / "beodeul-terrain-overhaul" / "anchors"
OUT_ROOT = REPO_ROOT / "tiledata" / "beodeul-terrain-overhaul" / "t01"


def _load_ramps() -> dict[str, list[Color]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        cols: list[Color] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        out[name] = cols
    return out


RAMPS = _load_ramps()


def C(ramp: str, idx: int) -> Color:
    col = RAMPS[ramp][idx]
    if col[:3] == (0, 0, 0):
        raise ValueError(f"Pure black forbidden: {ramp}[{idx}]")
    return col


Grid16 = list[list[Color]]

# 5 airy horizontal ripple courses across y = 0..15 with non-collinear prime-like x offsets:
# leaves calm base-water breathing rows between courses so water looks silky and liquid,
# never like crunchy checkerboard/herringbone blocks, while wrapping cleanly across y=15->0.
COURSE_ROWS: tuple[tuple[int, int], ...] = (
    (1, 0),
    (4, 7),
    (7, 13),
    (10, 4),
    (13, 10),
)


def _put_wrap_h(g: Grid16, x: int, y: int, width: int, col: Color) -> None:
    yy = y % 16
    for dx in range(width):
        g[yy][(x + dx) % 16] = col


def _put_inner(g: Grid16, lx: int, ly: int, col: Color) -> None:
    """Strictly write inside (2..13, 2..13) so the 2px shared-seam border ring is untouched."""
    if 2 <= lx <= 13 and 2 <= ly <= 13:
        g[ly][lx] = col


def _put_inner_h(g: Grid16, lx: int, ly: int, width: int, col: Color) -> None:
    if 2 <= ly <= 13:
        for dx in range(width):
            xx = lx + dx
            if 2 <= xx <= 13:
                g[ly][xx] = col


def _build_laminar_weave_16(
    c_base: Color,
    c_trough: Color,
    c_swell: Color,
    c_under: Color,
    shift_x: int,
    phase: int,
    *,
    diagonal_bias: int = 0,
    brisk: bool = False,
    soft_swell: bool = False,
) -> Grid16:
    """Construct a silky, horizontal-only 16x16-periodic ripple weave (gold_dungeon_water / gold_canal_water).

    Zero vertical `[` hooks, zero single-pixel pepper noise, zero bottom trenches.
    """
    g: Grid16 = [[c_base for _ in range(16)] for _ in range(16)]
    w_trough = 4 if brisk else 3
    w_swell = 4 if brisk else (2 if soft_swell else 3)

    for ci, (ry, x_seed) in enumerate(COURSE_ROWS):
        bx = (x_seed + shift_x + ci * diagonal_bias) % 16
        breathe = (phase + ci) % 4

        # Soft undertone ribbon first (very close to c_base for velvety depth)
        _put_wrap_h(g, bx + 5, (ry - 1) % 16, 4, c_under)
        _put_wrap_h(g, bx + 12, (ry + 1) % 16, 3, c_under)

        # Thin 1px horizontal ripple trough + sleek offset 1px horizontal swell underneath
        _put_wrap_h(g, bx, ry, w_trough, c_trough)
        if not soft_swell or ci % 2 == (phase & 1):
            _put_wrap_h(g, bx + 1, (ry + 1) % 16, w_swell, c_swell)

        # Secondary asymmetric ripple half-tile away (+8 or +9 px) so 16px channels look naturally woven
        bx2 = (bx + (9 if ci % 2 == 0 else 8)) % 16
        _put_wrap_h(g, bx2, ry, w_trough - 1, c_under if soft_swell else c_trough)
        if breathe != 0:
            _put_wrap_h(g, bx2 + 1, (ry + 1) % 16, 2 if soft_swell else 3, c_swell)

    # Gentle wrap bridge on y=0 / y=15 in c_under so y=15->0 has smooth continuity
    _put_wrap_h(g, (3 + shift_x) % 16, 0, 4, c_under)
    _put_wrap_h(g, (11 + shift_x) % 16, 15, 3, c_trough if brisk else c_under)
    return g


def _assemble_master_64(base16: Grid16, subcell_fn: Callable[[Grid16, int], None]) -> Image.Image:
    im = Image.new("RGBA", (64, 64))
    px = im.load()
    assert px is not None
    for ty in range(4):
        for tx in range(4):
            idx = ty * 4 + tx
            cell: Grid16 = [row[:] for row in base16]
            if idx != 0:
                # `b00` (`idx == 0`) stays 100% pure laminar weave so 1-2 tile channels
                # and 1-tile pool borders (`m != 255`) have ZERO repeating landmarks!
                subcell_fn(cell, idx)
            ox, oy = tx * 16, ty * 16
            for ly in range(16):
                row = cell[ly]
                for lx in range(16):
                    px[ox + lx, oy + ly] = row[lx]
    return im


# Scattered asymmetric anchor coordinates inside (3..9, 4..11) for b01..b15 (index 0 unused).
ACCENT_PRIMARY_XY: tuple[tuple[int, int], ...] = (
    (0, 0),
    (4, 5), (8, 8), (5, 10),
    (7, 4), (3, 9), (8, 6), (5, 7),
    (6, 9), (4, 4), (4, 6), (8, 4),
    (7, 10), (3, 6), (5, 8), (8, 7),
)
ACCENT_SECONDARY_XY: tuple[tuple[int, int], ...] = (
    (0, 0),
    (8, 10), (3, 4), (9, 5),
    (4, 10), (8, 5), (4, 11), (8, 10),
    (3, 4), (8, 9), (8, 10), (3, 9),
    (3, 5), (8, 10), (8, 4), (4, 11),
)
PHASE_8: tuple[int, ...] = (0, 2, 5, 0, 3, 6, 1, 4, 2, 7, 2, 5, 0, 4, 6, 3)
PHASE_12: tuple[int, ...] = (0, 4, 8, 1, 5, 9, 2, 7, 5, 10, 4, 9, 1, 6, 11, 6)


# ---------------------------------------------------------------------------
# 1. beodeul_water_clear_brook (frames=8, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_clear_brook_frame(f: int) -> Image.Image:
    c_deep = C("glass", 2)
    c_base = C("glass", 3)
    c_under = C("tile", 3)
    c_mid = C("glass", 4)
    c_crest = C("glass", 5)
    c_lace = C("glass", 6)
    c_glint = C("coolwhite", 4)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_deep, c_mid, c_under, shift_x, f, soft_swell=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        sx, sy = ACCENT_PRIMARY_XY[idx]
        ph = (f + PHASE_8[idx]) % 8
        if ph == 0:
            _put_inner_h(g, sx, sy, 3, c_mid)
        elif ph == 1:
            _put_inner_h(g, sx, sy, 3, c_mid)
            _put_inner(g, sx + 1, sy, c_crest)
            _put_inner_h(g, sx + 1, sy + 1, 2, c_deep)
        elif ph == 2:
            _put_inner_h(g, sx, sy, 4, c_crest)
            _put_inner(g, sx + 1, sy, c_glint)
            _put_inner(g, sx + 2, sy, c_lace)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_deep)
        elif ph == 3:
            _put_inner_h(g, sx + 1, sy, 3, c_crest)
            _put_inner(g, sx + 2, sy, c_lace)
            _put_inner_h(g, sx + 1, sy + 1, 2, c_deep)
        elif ph == 4:
            _put_inner_h(g, sx + 1, sy, 3, c_mid)
            _put_inner(g, sx + 2, sy, c_crest)
        elif ph == 5:
            _put_inner_h(g, sx + 2, sy, 2, c_mid)

        sx2, sy2 = ACCENT_SECONDARY_XY[idx]
        ph2 = (ph + 4) % 8
        if ph2 == 2:
            _put_inner_h(g, sx2, sy2, 3, c_crest)
            _put_inner(g, sx2 + 1, sy2, c_lace)
            _put_inner_h(g, sx2 + 1, sy2 + 1, 2, c_deep)
        elif ph2 in (1, 3):
            _put_inner_h(g, sx2, sy2, 3, c_mid)
            _put_inner(g, sx2 + 1, sy2, c_crest)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 2. beodeul_water_deep_sea (frames=8, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_deep_sea_frame(f: int) -> Image.Image:
    c_abyss = C("navy", 0)
    c_base = C("navy", 1)
    c_cobalt = C("blue", 1)
    c_swell = C("navy", 2)
    c_mid_cob = C("navy", 3)
    c_upper_cob = C("blue", 3)
    c_crest = C("tile", 4)
    c_foam = C("tile", 5)
    c_cap = C("coolwhite", 4)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_abyss, c_swell, c_cobalt, shift_x, f, diagonal_bias=1, brisk=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        sx, sy = ACCENT_PRIMARY_XY[idx]
        ph = (f + PHASE_8[idx]) % 8
        if ph == 0:
            _put_inner_h(g, sx, sy, 4, c_mid_cob)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_abyss)
        elif ph == 1:
            _put_inner_h(g, sx, sy, 4, c_mid_cob)
            _put_inner_h(g, sx + 1, sy, 2, c_upper_cob)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_abyss)
        elif ph == 2:
            _put_inner_h(g, sx, sy, 4, c_upper_cob)
            _put_inner_h(g, sx + 1, sy, 2, c_foam)
            _put_inner(g, sx + 2, sy, c_cap)
            _put_inner_h(g, sx + 1, sy + 1, 4, c_abyss)
        elif ph == 3:
            _put_inner_h(g, sx + 1, sy, 4, c_crest)
            _put_inner(g, sx + 2, sy, c_foam)
            _put_inner(g, sx + 3, sy, c_cap)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_abyss)
        elif ph == 4:
            _put_inner_h(g, sx + 1, sy, 3, c_upper_cob)
            _put_inner(g, sx + 2, sy, c_crest)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_abyss)
        elif ph == 5:
            _put_inner_h(g, sx + 1, sy, 3, c_mid_cob)

        sx2, sy2 = ACCENT_SECONDARY_XY[idx]
        ph2 = (ph + 4) % 8
        if ph2 in (2, 3):
            _put_inner_h(g, sx2, sy2, 3, c_mid_cob)
            _put_inner(g, sx2 + 1, sy2, c_upper_cob)
            _put_inner_h(g, sx2 + 1, sy2 + 1, 2, c_abyss)
        elif ph2 == 1:
            _put_inner_h(g, sx2, sy2, 3, c_mid_cob)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 3. beodeul_water_jade_pond (frames=8, fps=8, style="ashlar")
# ---------------------------------------------------------------------------
def build_jade_pond_frame(f: int) -> Image.Image:
    c_deep = C("green", 0)
    c_base = C("teal", 1)
    c_velvet = C("midori", 2)
    c_mid = C("midori", 3)
    c_shim = C("teal", 3)
    c_crest = C("teal", 4)
    c_glint = C("teal", 5)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_deep, c_mid, c_velvet, shift_x, f, soft_swell=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        sx, sy = ACCENT_PRIMARY_XY[idx]
        ph = (f + PHASE_8[idx]) % 8
        if ph == 1:
            _put_inner_h(g, sx, sy, 3, c_shim)
            _put_inner_h(g, sx + 1, sy + 1, 2, c_deep)
        elif ph == 2:
            _put_inner_h(g, sx, sy, 4, c_shim)
            _put_inner(g, sx + 1, sy, c_crest)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_deep)
        elif ph == 3:
            _put_inner_h(g, sx, sy, 4, c_shim)
            _put_inner_h(g, sx + 1, sy, 2, c_crest)
            _put_inner(g, sx + 2, sy, c_glint)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_deep)
        elif ph == 4:
            _put_inner_h(g, sx + 1, sy, 3, c_shim)
            _put_inner(g, sx + 2, sy, c_crest)
        elif ph == 5:
            _put_inner_h(g, sx + 1, sy, 2, c_mid)

        sx2, sy2 = ACCENT_SECONDARY_XY[idx]
        ph2 = (ph + 4) % 8
        if ph2 in (2, 3):
            _put_inner_h(g, sx2, sy2, 3, c_shim)
            _put_inner(g, sx2 + 1, sy2, c_crest)
        elif ph2 == 4:
            _put_inner_h(g, sx2, sy2, 2, c_mid)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 4. beodeul_water_marsh_bog (frames=8, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_marsh_bog_frame(f: int) -> Image.Image:
    c_peat = C("moss", 0)
    c_murk = C("foliage", 2)
    c_base = C("moss", 1)
    c_mid = C("moss", 2)
    c_weed1 = C("lawn", 1)
    c_weed2 = C("lawn", 2)
    c_bub = C("moss", 3)
    c_pop = C("moss", 4)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_peat, c_mid, c_murk, shift_x, f, soft_swell=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        cx = min(10, max(5, ACCENT_PRIMARY_XY[idx][0] + 1))
        cy = min(10, max(5, ACCENT_PRIMARY_XY[idx][1]))
        ph = (f + PHASE_8[idx]) % 8
        # Bog-gas bubble rising -> crisp hollow horizontal 3/4 ring
        if ph == 0:
            _put_inner_h(g, cx - 1, cy, 2, c_peat)
        elif ph == 1:
            _put_inner_h(g, cx - 1, cy + 1, 3, c_peat)
            _put_inner(g, cx, cy, c_bub)
        elif ph == 2:
            _put_inner(g, cx, cy, c_pop)
            _put_inner(g, cx + 1, cy, c_bub)
            _put_inner_h(g, cx - 1, cy + 1, 3, c_peat)
        elif ph == 3:
            _put_inner(g, cx - 1, cy, c_bub)
            _put_inner(g, cx + 1, cy, c_bub)
            _put_inner_h(g, cx - 1, cy - 1, 3, c_mid)
            _put_inner_h(g, cx - 1, cy + 1, 3, c_mid)
            _put_inner(g, cx, cy, c_peat)
        elif ph == 4:
            _put_inner(g, cx - 2, cy, c_bub)
            _put_inner(g, cx + 2, cy, c_bub)
            _put_inner_h(g, cx - 1, cy - 1, 3, c_mid)
            _put_inner_h(g, cx - 1, cy + 1, 3, c_weed1)
        elif ph == 5:
            _put_inner_h(g, cx - 2, cy, 2, c_mid)
            _put_inner_h(g, cx + 1, cy, 2, c_weed1)

        # Floating duckweed cluster gently bobbing in interior bog water
        wx, wy = ACCENT_SECONDARY_XY[idx]
        wshift = 1 if ((f + idx) % 8) in (2, 3, 4, 5) else 0
        _put_inner_h(g, wx + wshift, wy, 3, c_weed2)
        _put_inner(g, wx + wshift, wy, c_bub)
        _put_inner_h(g, wx + wshift, wy + 1, 2, c_peat)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 5. beodeul_water_surf_foam (frames=8, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_surf_foam_frame(f: int) -> Image.Image:
    c_trough = C("glass", 3)
    c_base = C("glass", 4)
    c_aqua = C("teal", 3)
    c_swell = C("glass", 5)
    c_lace = C("glass", 6)
    c_foam = C("white", 4)
    c_bright = C("white", 5)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_trough, c_swell, c_aqua, shift_x, f, soft_swell=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        sx, sy = ACCENT_PRIMARY_XY[idx]
        sy = max(4, min(11, sy))
        ph = (f + PHASE_8[idx]) % 8
        if ph == 0:
            _put_inner_h(g, sx, sy, 4, c_swell)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_trough)
        elif ph == 1:
            _put_inner_h(g, sx, sy, 5, c_lace)
            _put_inner_h(g, sx + 1, sy, 2, c_foam)
            _put_inner_h(g, sx, sy + 1, 4, c_trough)
        elif ph == 2:
            _put_inner_h(g, sx, sy, 5, c_foam)
            _put_inner_h(g, sx + 1, sy, 2, c_bright)
            _put_inner_h(g, sx + 1, sy - 1, 3, c_lace)
            _put_inner_h(g, sx, sy + 1, 4, c_trough)
        elif ph == 3:
            _put_inner_h(g, sx + 1, sy - 1, 5, c_foam)
            _put_inner(g, sx + 2, sy - 1, c_bright)
            _put_inner_h(g, sx, sy, 4, c_lace)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_trough)
        elif ph == 4:
            _put_inner_h(g, sx + 1, sy - 1, 4, c_lace)
            _put_inner_h(g, sx + 2, sy - 1, 2, c_foam)
            _put_inner_h(g, sx + 2, sy, 3, c_swell)
        elif ph == 5:
            _put_inner_h(g, sx + 1, sy - 1, 3, c_lace)
            _put_inner_h(g, sx + 1, sy, 3, c_swell)

        sx2, sy2 = ACCENT_SECONDARY_XY[idx]
        ph2 = (ph + 4) % 8
        if ph2 in (2, 3):
            _put_inner_h(g, sx2, sy2, 4, c_lace)
            _put_inner_h(g, sx2 + 1, sy2, 2, c_foam)
            _put_inner_h(g, sx2, sy2 + 1, 3, c_trough)
        elif ph2 in (1, 4):
            _put_inner_h(g, sx2, sy2, 3, c_swell)
            _put_inner(g, sx2 + 1, sy2, c_lace)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 6. beodeul_water_mountain_rapid (frames=8, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_mountain_rapid_frame(f: int) -> Image.Image:
    c_chute = C("tile", 2)
    c_base = C("tile", 3)
    c_cyan = C("glass", 3)
    c_fast = C("glass", 4)
    c_spray = C("glass", 5)
    c_foam = C("glass", 6)
    c_white = C("white", 5)

    shift_x = (f * 2) % 16
    base = _build_laminar_weave_16(c_base, c_chute, c_fast, c_cyan, shift_x, f, brisk=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        sx, sy = ACCENT_PRIMARY_XY[idx]
        sy = max(4, min(10, sy))
        ph = (f + PHASE_8[idx]) % 8
        # Parted rushing whitewater V-wake (`<` chevron arms with cold chute water between arms)
        if ph == 0:
            _put_inner_h(g, sx, sy, 4, c_spray)
            _put_inner_h(g, sx + 1, sy + 1, 3, c_chute)
        elif ph == 1:
            _put_inner_h(g, sx, sy, 2, c_white)
            _put_inner_h(g, sx + 2, sy - 1, 3, c_foam)
            _put_inner_h(g, sx + 2, sy + 1, 3, c_spray)
            _put_inner_h(g, sx + 2, sy, 3, c_chute)
        elif ph == 2:
            _put_inner_h(g, sx, sy, 2, c_white)
            _put_inner(g, sx - 1, sy, c_foam)
            _put_inner_h(g, sx + 2, sy - 1, 3, c_foam)
            _put_inner(g, sx + 2, sy - 1, c_white)
            _put_inner_h(g, sx + 2, sy + 1, 3, c_foam)
            _put_inner(g, sx + 2, sy + 1, c_white)
            _put_inner_h(g, sx + 2, sy, 3, c_chute)
        elif ph == 3:
            _put_inner_h(g, sx + 1, sy, 2, c_foam)
            _put_inner(g, sx + 1, sy, c_white)
            _put_inner_h(g, sx + 3, sy - 1, 3, c_foam)
            _put_inner_h(g, sx + 3, sy + 1, 3, c_spray)
            _put_inner_h(g, sx + 3, sy, 3, c_chute)
        elif ph == 4:
            _put_inner_h(g, sx + 2, sy - 1, 3, c_spray)
            _put_inner_h(g, sx + 2, sy + 1, 3, c_spray)
            _put_inner_h(g, sx + 2, sy, 2, c_chute)
        elif ph == 5:
            _put_inner_h(g, sx + 2, sy, 3, c_spray)

        sx2, sy2 = ACCENT_SECONDARY_XY[idx]
        ph2 = (ph + 4) % 8
        if ph2 in (2, 3):
            _put_inner_h(g, sx2, sy2, 4, c_foam)
            _put_inner(g, sx2 + 1, sy2, c_white)
            _put_inner_h(g, sx2 + 1, sy2 + 1, 3, c_chute)
        elif ph2 in (1, 4):
            _put_inner_h(g, sx2, sy2, 3, c_spray)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# 7. beodeul_water_hot_spring (frames=12, fps=8, style="natural")
# ---------------------------------------------------------------------------
def build_hot_spring_frame(f: int) -> Image.Image:
    c_depth = C("glass", 4)
    c_milky = C("tile", 5)
    c_base = C("glass", 5)
    c_veil = C("glass", 6)
    c_warm_sh = C("cream", 3)
    c_warm = C("cream", 4)
    c_warm_hi = C("cream", 5)
    c_bubble = C("white", 5)

    shift_12 = (0, 1, 3, 4, 5, 7, 8, 9, 11, 12, 13, 15)[f % 12]
    # Soft low-contrast milky-aquamarine bath weave so outer ring blends invisibly into center
    base = _build_laminar_weave_16(c_base, c_depth, c_veil, c_milky, shift_12, f, soft_swell=True)

    def paint_interior(g: Grid16, idx: int) -> None:
        for slot_i, (xy_table, p_off) in enumerate(((ACCENT_PRIMARY_XY, 0), (ACCENT_SECONDARY_XY, 6))):
            cx = min(10, max(4, xy_table[idx][0] + (1 if slot_i == 0 else 0)))
            cy = min(10, max(5, xy_table[idx][1]))
            ph = (f + PHASE_12[idx] + p_off) % 12
            if ph == 1:
                _put_inner(g, cx, cy + 1, c_veil)
                _put_inner(g, cx, cy + 2, c_depth)
            elif ph == 2:
                _put_inner(g, cx, cy + 1, c_warm)
                _put_inner(g, cx + 1, cy + 1, c_veil)
                _put_inner(g, cx, cy + 2, c_depth)
            elif ph == 3:
                _put_inner_h(g, cx, cy, 2, c_warm_hi)
                _put_inner(g, cx - 1, cy, c_warm_sh)
                _put_inner_h(g, cx, cy + 1, 2, c_depth)
            elif ph == 4:
                _put_inner(g, cx, cy, c_bubble)
                _put_inner(g, cx + 1, cy, c_warm_hi)
                _put_inner(g, cx - 1, cy, c_warm)
                _put_inner_h(g, cx, cy + 1, 2, c_depth)
            elif ph == 5:
                # Warm mineral bubble surface ring
                _put_inner(g, cx - 1, cy, c_warm_hi)
                _put_inner(g, cx + 1, cy, c_warm_hi)
                _put_inner_h(g, cx - 1, cy - 1, 3, c_warm)
                _put_inner(g, cx, cy - 1, c_bubble)
                _put_inner(g, cx, cy + 1, c_veil)
            elif ph == 6:
                _put_inner(g, cx - 2, cy, c_warm)
                _put_inner(g, cx + 2, cy, c_warm)
                _put_inner_h(g, cx - 1, cy - 1, 3, c_veil)
                _put_inner(g, cx, cy - 2, c_warm_hi)
            elif ph == 7:
                _put_inner_h(g, cx - 2, cy, 2, c_veil)
                _put_inner_h(g, cx + 1, cy, 2, c_warm)
                _put_inner(g, cx + 1, cy - 2, c_bubble)
            elif ph == 8:
                _put_inner_h(g, cx - 1, cy, 3, c_veil)
                _put_inner(g, cx, cy, c_warm)
            elif ph == 9:
                _put_inner_h(g, cx, cy, 2, c_veil)

    return _assemble_master_64(base, paint_interior)


# ---------------------------------------------------------------------------
# Target Registry (7 Natural Waters & Coastal Streams)
# ---------------------------------------------------------------------------
TARGETS: tuple[dict[str, object], ...] = (
    {
        "id": "beodeul_water_clear_brook",
        "title": "Clear Cyan-Teal Brook",
        "frames": 8,
        "fps": 8,
        "seed": 101,
        "style": "natural",
        "builder": build_clear_brook_frame,
        "rim": BasinRimSpec(
            lip_light=C("earth", 3),
            lip_mid=C("earth", 2),
            lip_dark=C("soil", 0),
            face_top=C("earth", 1),
            face_mid=C("soil", 2),
            face_dark=C("soil", 1),
            waterline=C("glass", 1),
            foam=C("glass", 4),
            joint_period=6,
        ),
    },
    {
        "id": "beodeul_water_deep_sea",
        "title": "Deep Sapphire-Navy Ocean",
        "frames": 8,
        "fps": 8,
        "seed": 202,
        "style": "natural",
        "builder": build_deep_sea_frame,
        "rim": BasinRimSpec(
            lip_light=C("tarmac", 4),
            lip_mid=C("asphalt", 3),
            lip_dark=C("kuro", 0),
            face_top=C("asphalt", 2),
            face_mid=C("asphalt", 1),
            face_dark=C("asphalt", 0),
            waterline=C("navy", 0),
            foam=C("navy", 3),
            joint_period=8,
        ),
    },
    {
        "id": "beodeul_water_jade_pond",
        "title": "Tranquil Jade Sanctuary Pond",
        "frames": 8,
        "fps": 8,
        "seed": 303,
        "style": "ashlar",
        "builder": build_jade_pond_frame,
        "rim": BasinRimSpec(
            lip_light=C("flagstone", 4),
            lip_mid=C("flagstone", 3),
            lip_dark=C("concrete", 0),
            face_top=C("flagstone", 2),
            face_mid=C("moss", 1),
            face_dark=C("moss", 0),
            waterline=C("green", 0),
            foam=C("teal", 2),
            joint_period=8,
        ),
    },
    {
        "id": "beodeul_water_marsh_bog",
        "title": "Murky Olive-Peat Marsh Bog",
        "frames": 8,
        "fps": 8,
        "seed": 404,
        "style": "natural",
        "builder": build_marsh_bog_frame,
        "rim": BasinRimSpec(
            lip_light=C("soil", 3),
            lip_mid=C("soil", 2),
            lip_dark=C("darkwood", 1),
            face_top=C("darkwood", 4),
            face_mid=C("darkwood", 3),
            face_dark=C("darkwood", 2),
            waterline=C("moss", 0),
            foam=C("moss", 2),
            joint_period=5,
        ),
    },
    {
        "id": "beodeul_water_surf_foam",
        "title": "Coastal Turquoise Surf & Reef",
        "frames": 8,
        "fps": 8,
        "seed": 505,
        "style": "natural",
        "builder": build_surf_foam_frame,
        "rim": BasinRimSpec(
            lip_light=C("cream", 3),
            lip_mid=C("cream", 2),
            lip_dark=C("soil", 1),
            face_top=C("earth", 4),
            face_mid=C("earth", 2),
            face_dark=C("earth", 0),
            waterline=C("glass", 2),
            foam=C("glass", 6),
            joint_period=7,
        ),
    },
    {
        "id": "beodeul_water_mountain_rapid",
        "title": "Rushing Mountain Granite Rapid",
        "frames": 8,
        "fps": 8,
        "seed": 606,
        "style": "natural",
        "builder": build_mountain_rapid_frame,
        "rim": BasinRimSpec(
            lip_light=C("steel", 4),
            lip_mid=C("steel", 3),
            lip_dark=C("steel", 0),
            face_top=C("kuro", 5),
            face_mid=C("steel", 2),
            face_dark=C("steel", 1),
            waterline=C("tile", 0),
            foam=C("glass", 5),
            joint_period=6,
        ),
    },
    {
        "id": "beodeul_water_hot_spring",
        "title": "Milky Aquamarine Hot Spring",
        "frames": 12,
        "fps": 8,
        "seed": 707,
        "style": "natural",
        "builder": build_hot_spring_frame,
        "rim": BasinRimSpec(
            lip_light=C("flagstone", 4),
            lip_mid=C("flagstone", 3),
            lip_dark=C("flagstone", 0),
            face_top=C("earth", 3),
            face_mid=C("flagstone", 2),
            face_dark=C("flagstone", 1),
            waterline=C("glass", 3),
            foam=C("glass", 6),
            joint_period=8,
        ),
    },
)


def main() -> int:
    masters_dir = OUT_ROOT / "masters"
    cells_root = OUT_ROOT / "cells"
    qa_dir = OUT_ROOT / "qa"
    masters_dir.mkdir(parents=True, exist_ok=True)
    cells_root.mkdir(parents=True, exist_ok=True)
    qa_dir.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)
    grass_16 = Image.open(ANCHORS_DIR / "bg_grass_16.png").convert("RGBA")
    stone_16 = Image.open(ANCHORS_DIR / "bg_stone_16.png").convert("RGBA")

    manifest_entries: list[dict[str, object]] = []
    total_masters = 0
    errors = 0

    for spec in TARGETS:
        tid = str(spec["id"])
        title = str(spec["title"])
        n_frames = int(spec["frames"])  # type: ignore[arg-type]
        fps = int(spec["fps"])  # type: ignore[arg-type]
        seed = int(spec["seed"])  # type: ignore[arg-type]
        style = str(spec["style"])
        builder: Callable[[int], Image.Image] = spec["builder"]  # type: ignore[assignment]
        rim: BasinRimSpec = spec["rim"]  # type: ignore[assignment]

        frames_cells: list[tuple[dict[int, Image.Image], list[Image.Image]]] = []

        for f in range(n_frames):
            master = builder(f)
            master_path = masters_dir / f"{tid}-f{f}.png"
            master.save(master_path, compress_level=1)
            total_masters += 1

            rep = verify_shared_seam_64(master_path, allowed_rgb, is_liquid=True)
            if not rep.ok:
                errors += 1
                print(f"[FAIL] {master_path.name}: {rep.errors}", file=sys.stderr)

            cells, bodies = synthesize_basin_47(
                master,
                rim,
                frame_idx=f,
                seed=seed,
                style=style,
            )
            assert len(cells) == len(CANON_47) == 47
            assert len(bodies) == 16

            f_dir = cells_root / tid / f"f{f}"
            f_dir.mkdir(parents=True, exist_ok=True)
            for m, c_im in cells.items():
                c_path = f_dir / f"m{m:03d}.png"
                c_im.save(c_path, compress_level=1)
                if f == 0 and m in (0, 14, 255):
                    c_rep = verify_sprite(c_path, allowed_rgb, forbid_pure_black=True)
                    if not c_rep.ok:
                        errors += 1
                        print(f"[CELL-FAIL] {tid} m{m:03d}: {c_rep.errors}", file=sys.stderr)
            for bi, b_im in enumerate(bodies):
                b_im.save(f_dir / f"b{bi:02d}.png", compress_level=1)

            frames_cells.append((cells, bodies))

        qa_rel = f"qa/{tid}.png"
        qa_path = OUT_ROOT / qa_rel
        qa_card = render_dual_context_qa_card(tid, title, frames_cells, grass_16, stone_16)
        qa_card.save(qa_path)
        qa_sha = pixel_sha256(qa_path)

        master_rels = [f"masters/{tid}-f{f}.png" for f in range(n_frames)]
        manifest_entries.append(
            {
                "id": tid,
                "frames": n_frames,
                "fps": fps,
                "style": style,
                "qaCard": qa_rel,
                "qaCardSha256": qa_sha,
                "sha256": qa_sha,
                "masters": master_rels,
                "masterSha256s": {rel: pixel_sha256(OUT_ROOT / rel) for rel in master_rels},
                "cellsSha256": compute_terrain_cells_digest(cells_root, tid, n_frames),
            }
        )
        print(f"[OK] {tid} ({n_frames} frames @ {fps}fps, style={style}) -> {qa_rel} sha={qa_sha[:12]}")

    manifest_path = OUT_ROOT / "manifest.json"
    manifest_path.write_text(
        json.dumps({"terrains": manifest_entries}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Generated {total_masters} masters across {len(TARGETS)} liquids (errors={errors}).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
