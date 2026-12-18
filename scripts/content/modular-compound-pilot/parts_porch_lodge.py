#!/usr/bin/env python3
"""
Cedar-Shingle & Hand-Hewn Log Porch Lodge Modular Kit (`parts_porch_lodge.py`)
==============================================================================
Hand-sculpted Reference-1 / Beodeul `thouse.png`-grade 16px-grid pixel architecture
parts locked 100% to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`).

Exposes `generate_lodge_parts(parts_dir: Path) -> list[dict]` generating 21 parts:
  - Main Burgundy-Cedar Shingle Roof: `l_roof_l` (2x3t), `l_roof_m_a` (1x3t),
    `l_roof_m_b` (1x3t), `l_roof_r` (2x3t)
  - 4-Tile `╱ ╲` Diagonal-Course Cross-Gable: `l_gable_valley` (4x2t),
    `l_gable_slope` (4x1t), `l_gable_truss` (4x2t)
  - Saddle-Notched Cylindrical Log Walls & Double X-Door Portal: `l_wall_l` (1x2t),
    `l_wall_log_m` (1x2t), `l_wall_win_m` (1x2t), `l_wall_lantern_m` (1x2t),
    `l_wall_r` (1x2t), `l_door_portal` (4x2t)
  - Warm Woodgrain Walkable Porch Deck & Stairs: `l_porch_l` (1x2t), `l_porch_m_a` (1x2t),
    `l_porch_m_b` (1x2t), `l_porch_post` (1x2t), `l_porch_r` (1x2t), `l_porch_stair` (4x1t)
  - River-Cobble Chimney & 3/4 Dormer: `addon_chimney_stone` (1x2t), `addon_dormer_34` (2x2t)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness/building-gen/palettes/fable-city.json"

RGBA = tuple[int, int, int, int]


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PAL_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def _hhash(x: int, y: int, seed: int = 17) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class _Canvas:
    def __init__(self, tw: int, th: int, ramps: dict[str, list[RGBA]], out_dir: Path):
        self.tw = tw
        self.th = th
        self.w = tw * 16
        self.h = th * 16
        self.ramps = ramps
        self.out_dir = out_dir
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        r = self.ramps[ramp]
        return r[max(0, min(len(r) - 1, idx))]

    def set(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def save(self, pid: str) -> None:
        self.img.save(self.out_dir / f"{pid}.png", format="PNG")


# ==============================================================================
# 1. SCULPTED BURGUNDY-CEDAR SHINGLE ROOF HELPERS
# ==============================================================================
def _front_shingle_px(cv: _Canvas, x: int, y: int, variant_b: bool = False) -> RGBA:
    """5px-tall staggered burgundy-mahogany cedar shake courses + ridge cap + rafter eave."""
    # y=0..3: 3D cylindrical cedar ridge-cap shingle roll
    if y == 0:
        return cv.c("cha", 1) if (x % 4 == 0) else cv.c("brick", 0)
    if y == 1:
        if x % 4 == 0:
            return cv.c("brick", 3)
        if x % 4 == 1:
            return cv.c("aka", 6)
        return cv.c("aka", 5) if x % 4 == 2 else cv.c("brick", 5)
    if y == 2:
        return cv.c("brick", 2) if (x % 4 == 0) else (cv.c("aka", 4) if x % 2 == 1 else cv.c("brick", 4))
    if y == 3:
        return cv.c("brick", 0) if (x % 4 in (1, 2)) else cv.c("brick", 1)

    # y=44..47: Cedar fascia drip-edge & overhanging carved timber rafter tails
    if y == 44:
        return cv.c("cedar", 5 if (x % 4 in (1, 2)) else 4)
    if y >= 45:
        rx = x % 4
        if rx == 1:
            return cv.c("cedar", 5) if y == 45 else (cv.c("cedar", 4) if y == 46 else cv.c("wood", 3))
        if rx == 2:
            return cv.c("wood", 5) if y == 45 else (cv.c("wood", 4) if y == 46 else cv.c("darkwood", 2))
        if rx == 3:
            return cv.c("darkwood", 1) if y < 47 else cv.c("wood", 1)
        return cv.c("darkwood", 2) if y == 45 else cv.c("darkwood", 1)

    # y=4..43: 8 courses of 5px-tall staggered split-cedar shakes (4px wide, wraps mod 16)
    c_idx = (y - 4) // 5  # 0..7
    sy = (y - 4) % 5      # 0..4
    stag = (c_idx % 2) * 2
    sx_tot = (x + stag) % 16
    s_id = sx_tot // 4    # 0..3 within 16px period
    sx = sx_tot % 4       # 0..3 inside 4px shake
    tone = (c_idx * 3 + s_id * 5) % 4

    # Optional weathered russet-cedar / mossy shake accents strictly inside x=2..13 on variant_b
    weathered = False
    mossy = False
    if variant_b and 2 <= x <= 13:
        if (c_idx == 1 and 4 <= x <= 7) or (c_idx == 4 and 6 <= x <= 9) or (c_idx == 6 and 4 <= x <= 7):
            weathered = True
        elif (c_idx == 2 and 8 <= x <= 11) or (c_idx == 5 and 8 <= x <= 11):
            mossy = True

    if sx == 0:
        # Vertical inter-shake kerf
        if sy in (0, 3, 4):
            return cv.c("brick", 0)
        return cv.c("moss", 1) if mossy else cv.c("brick", 1)

    if sy == 0:
        # Soft overlap shadow under upper shake butt
        if mossy and sx == 2:
            return cv.c("moss", 2)
        return cv.c("brick", 1 if sx == 3 else 2)

    if weathered:
        # Warm sun-seasoned russet-cedar shake (subtle, never chalky white!)
        if sy == 1:
            return cv.c("cha", 5) if sx == 1 else (cv.c("cha", 4) if sx == 2 else cv.c("cha", 3))
        if sy == 2:
            return cv.c("cha", 4) if sx == 1 else (cv.c("cha", 3) if sx == 2 else cv.c("brick", 2))
        if sy == 3:
            return cv.c("aka", 5) if sx == 1 else (cv.c("cha", 5) if sx == 2 else cv.c("cha", 4))
        return cv.c("brick", 0 if sx in (1, 2) else 1)

    if mossy and sy in (3, 4):
        if sy == 3:
            return cv.c("moss", 3 if sx == 1 else 2) if sx in (1, 2) else cv.c("brick", 3)
        return cv.c("moss", 1) if sx == 2 else cv.c("brick", 0)

    # Rich burgundy-mahogany split-cedar shake body + sunlit lower butt bevel
    if sy == 1:
        if sx == 1:
            return cv.c("aka", 5 if tone == 1 else 4) if tone != 2 else cv.c("brick", 4)
        if sx == 2:
            return cv.c("aka", 3) if tone in (0, 1) else cv.c("brick", 3)
        return cv.c("brick", 2 if tone == 2 else 3)

    if sy == 2:
        if sx == 1:
            return cv.c("brick", 5) if tone == 0 else cv.c("aka", 4 if tone != 2 else 3)
        if sx == 2:
            # Fine vertical split-wood grain streak
            return cv.c("brick", 2) if tone == 3 else cv.c("brick", 4 if tone == 1 else 3)
        return cv.c("cha", 2) if tone == 2 else cv.c("brick", 2)

    if sy == 3:
        # Signature Reference-1 thick sunlit shake butt lip
        if tone == 2 and sx == 3:
            return cv.c("brick", 1)  # slight hand-split notch
        if sx == 1:
            return cv.c("aka", 5) if tone != 2 else cv.c("brick", 5)
        if sx == 2:
            return cv.c("brick", 5 if tone == 1 else 4)
        return cv.c("brick", 3)

    # sy == 4: Crisp staggered shake butt drop-shadow
    if tone == 1 and sx == 3:
        return cv.c("brick", 1)
    return cv.c("brick", 0) if sx in (1, 2) else cv.c("cha", 1)


def _west_hip_px(cv: _Canvas, x: int, y: int, xl: int) -> RGBA:
    """Sunlit West 3/4 hip facet with staggered foreshortened cedar courses."""
    if x == xl:
        return cv.c("brick", 1) if y < 44 else cv.c("darkwood", 2)
    if y >= 44:
        if y == 44:
            return cv.c("cedar", 6 if x <= xl + 2 else 5)
        return cv.c("cedar", 4) if (x % 3 == 1 and y < 47) else cv.c("darkwood", 2 if y == 45 else 1)
    if x == xl + 1:
        return cv.c("aka", 5 if (y - 4) % 5 != 4 else 3)

    c_idx = max(0, (y - 4) // 5)
    sy = (y - 4) % 5 if y >= 4 else y
    fx = (x + c_idx * 2) % 3  # 3px foreshortened shakes
    if sy == 4:
        return cv.c("brick", 2 if fx != 0 else 1)
    if fx == 0:
        return cv.c("brick", 3 if sy in (1, 2) else 2)
    if sy == 3:
        return cv.c("aka", 6 if fx == 1 else 5)
    if sy == 0:
        return cv.c("aka", 3)
    return cv.c("aka", 5 if fx == 1 else 4)


def _east_hip_px(cv: _Canvas, x: int, y: int, xr: int) -> RGBA:
    """Cool-shaded East 3/4 hip facet with staggered foreshortened cedar courses."""
    if x == xr:
        return cv.c("cha", 0) if y < 44 else cv.c("darkwood", 1)
    if y >= 44:
        if y == 44:
            return cv.c("wood", 3)
        return cv.c("wood", 2) if (x % 3 == 1 and y == 45) else cv.c("darkwood", 1)

    c_idx = max(0, (y - 4) // 5)
    sy = (y - 4) % 5 if y >= 4 else y
    fx = (x + c_idx * 2) % 3
    if sy == 4 or fx == 0:
        return cv.c("brick", 0) if sy == 4 else cv.c("cha", 1)
    if sy == 3:
        return cv.c("brick", 3 if fx == 1 else 2)
    if sy == 0:
        return cv.c("brick", 1)
    return cv.c("brick", 2 if fx == 1 else 1) if (c_idx % 2 == 0) else cv.c("cha", 2 if fx == 1 else 1)


# ==============================================================================
# 2. 4-TILE `╱ ╲` DIAGONAL-COURSE CROSS-GABLE HELPERS (`64px` wide, mod-8 Y period)
# ==============================================================================
def _gable_diag_shingle_px(cv: _Canvas, x: int, y: int) -> RGBA:
    """Seamless 8px-vertical-period (2 staggered 4px courses) `╱ ╲` cedar shakes."""
    # Outer gable side trim & sel-out (material-colored, zero #14121f wireframe)
    if x == 0:
        return cv.c("brick", 1)
    if x == 1:
        return cv.c("aka", 5 if (y % 4 != 0) else 3)
    if x == 62:
        return cv.c("brick", 2 if (y % 4 != 0) else 1)
    if x == 63:
        return cv.c("cha", 0)

    # Central 3px 3D cedar ridge cap roll (x=30..32) + crisp East ridge shadow (x=33)
    r_joint = (y % 4) == 0
    if x == 30:
        return cv.c("aka", 4 if r_joint else 6)
    if x == 31:
        return cv.c("brick", 3 if r_joint else 5) if r_joint else cv.c("aka", 5)
    if x == 32:
        return cv.c("brick", 1 if r_joint else 3)
    if x == 33:
        return cv.c("brick", 0 if (y % 4 in (0, 3)) else 1)

    dx = int(round(abs(x - 31.5)))
    shift = int(round(dx * 0.72))
    d = y - shift
    course = (d // 4) % 2   # repeats every 8px in y -> divides 16px and 32px!
    c_mod = d % 4           # 0..3
    sx = (x + course * 2) % 4

    if x < 30:
        # Sunlit West `╱` slope: crisp continuous diagonal course shadows & sunlit butt lips!
        if c_mod == 0:
            return cv.c("brick", 1 if sx == 0 else 2)
        if c_mod == 3:
            # Continuous `╱` sunlit shake butt bevel (subtle glint on sx==1)
            return cv.c("aka", 6 if sx == 1 else 5) if sx in (1, 2) else cv.c("brick", 5)
        if sx == 0:
            return cv.c("brick", 2 if c_mod == 1 else 3)
        if c_mod == 1:
            return cv.c("aka", 4 if sx == 1 else 3)
        # c_mod == 2
        return cv.c("aka", 5) if sx == 1 else cv.c("brick", 4)
    else:
        # Shaded East `╲` slope: crisp continuous diagonal course shadows & shaded bevels!
        if c_mod == 0:
            return cv.c("cha", 0) if sx == 0 else cv.c("brick", 0)
        if c_mod == 3:
            return cv.c("brick", 3 if sx in (1, 2) else 2)
        if sx == 0:
            return cv.c("brick", 1)
        if c_mod == 1:
            return cv.c("cha", 2 if sx == 3 else 1) if course == 1 else cv.c("brick", 1)
        # c_mod == 2
        return cv.c("brick", 2) if sx in (1, 2) else cv.c("cha", 2)


# ==============================================================================
# 3. CYLINDRICAL SADDLE-NOTCHED LOG CABIN WALL HELPERS (`32px` tall)
# ==============================================================================
def _paint_base_log_wall(cv: _Canvas, mode: str = "mid", seed_var: int = 0) -> None:
    """
    Paints 6 cylindrical hand-hewn horizontal logs + recessed chinking mortar +
    3px deep under-eave shadow (`y=0..2`) + saddle-notched `◎` butt-ends on corners.
    """
    w = cv.w
    for y in range(32):
        # Determine log course & row within 5px course
        if y <= 3:
            # Course 0 tucked deep under overhanging roof rafters
            c_idx = 0
            ry = y
        elif y <= 28:
            c_idx = 1 + (y - 4) // 5  # 1..5
            ry = (y - 4) % 5          # 0..4 (ry==4 is mortar chinking)
        else:
            # Base sill timber course (y=29..31)
            c_idx = 6
            ry = y - 29               # 0..2

        for x in range(w):
            gx = x % 16
            grain = _hhash(gx, y, 31 + seed_var) % 7
            # Horizontal seamlessness: force standard grain at x=0 and x=w-1 on mid walls
            if mode == "mid" and (x == 0 or x == w - 1):
                grain = 2

            if y == 0:
                col = cv.c("darkwood", 1)
            elif y == 1:
                col = cv.c("darkwood", 2)
            elif y == 2:
                col = cv.c("wood", 2 if grain != 0 else 3)
            elif y == 3:
                # Chinking line under top eave log
                col = cv.c("stone", 2 if (gx + c_idx) % 4 == 0 else 3)
            elif c_idx <= 5:
                if ry == 0:
                    # Sunlit upper cylindrical curve of round log
                    col = cv.c("cedar", 5 if grain in (1, 2, 3) else 4)
                elif ry == 1:
                    # Warm mid-upper woodgrain belly
                    col = cv.c("cedar", 4) if grain in (1, 4) else cv.c("wood", 5 if grain != 0 else 4)
                elif ry == 2:
                    # Lower cylindrical curve
                    col = cv.c("wood", 4 if grain in (2, 5) else 3)
                elif ry == 3:
                    # Shaded log underside above mortar
                    col = cv.c("darkwood", 2) if grain != 6 else cv.c("wood", 2)
                else:
                    # ry == 4: Recessed lime-and-stone chinking mortar band
                    col = cv.c("cream", 3) if grain in (1, 3) else (cv.c("stone", 4) if grain != 0 else cv.c("stone", 3))
            else:
                # Base sill timber (y=29..31)
                if ry == 0:
                    col = cv.c("cedar", 4 if grain != 0 else 3)
                elif ry == 1:
                    col = cv.c("wood", 3)
                else:
                    col = cv.c("darkwood", 2)

            cv.set(x, y, col)

    # Subtle hand-adzed bark knot on plain log wall (`seed_var > 0`)
    if seed_var == 1 and w == 16:
        # Knot 1 on course 2 (x=5..7, y=10..11), Knot 2 on course 4 (x=10..12, y=20..21)
        for kx, ky in ((5, 10), (10, 20)):
            cv.set(kx, ky, cv.c("wood", 3))
            cv.set(kx + 1, ky, cv.c("wood", 2))
            cv.set(kx + 2, ky, cv.c("cedar", 4))
            cv.set(kx, ky + 1, cv.c("wood", 2))
            cv.set(kx + 1, ky + 1, cv.c("cedar", 5))
            cv.set(kx + 2, ky + 1, cv.c("wood", 3))

    # Sculpt protruding round saddle-notched log butt-ends (`◎` concentric end-grain rings)
    if mode in ("left", "right"):
        is_left = mode == "left"
        # Courses 1..5 at y_starts = 4, 9, 14, 19, 24 (each 4px log body + 1px notch)
        for idx, y0 in enumerate((4, 9, 14, 19, 24)):
            alt = (idx % 2 == 0)  # Alternate forward-cut heartwood `◎` vs cross-notched timber!
            cx = 2.0 if is_left else (w - 3.0)
            cy = y0 + 1.5
            x_range = range(0, 6) if is_left else range(w - 6, w)
            for yy in range(y0, y0 + 5):
                for xx in x_range:
                    # Saddle-notch shadow pocket around the circular log end
                    if yy == y0 + 4:
                        if (is_left and xx <= 4) or (not is_left and xx >= w - 5):
                            cv.set(xx, yy, cv.c("darkwood", 1 if xx in (0, w - 1) else 2))
                        continue
                    dist = math.hypot(xx - cx, (yy - cy) * 1.12)
                    if dist <= 1.05:
                        # Concentric heartwood pith + bright sapwood ring `◎`
                        cv.set(xx, yy, cv.c("wood", 4 if alt else 3) if dist < 0.45 else cv.c("cream", 5 if alt else 3))
                    elif dist <= 2.15:
                        # Outer sapwood ring / chamfered cut rim
                        rim_lit = (yy <= cy) and ((xx <= cx) if is_left else (xx <= cx + 0.5))
                        if alt:
                            cv.set(xx, yy, cv.c("cream", 4) if rim_lit else cv.c("cedar", 4))
                        else:
                            cv.set(xx, yy, cv.c("cedar", 5) if rim_lit else cv.c("wood", 3))
                    elif dist <= 2.95:
                        # Bark collar & saddle-notch groove separating butt-end from horizontal log
                        cv.set(xx, yy, cv.c("darkwood", 2 if yy < y0 + 3 else 1))
        # Outer sel-out corner polish at y=0..3 and y=29..31
        edge_x = 0 if is_left else (w - 1)
        for yy in (0, 1, 2, 3, 29, 30, 31):
            cv.set(edge_x, yy, cv.c("darkwood", 1 if yy in (0, 31) else 2))


# ==============================================================================
# 4. WARM WOODGRAIN PORCH DECK & FULL-HEIGHT TIMBER COLUMN HELPERS
# ==============================================================================
def _paint_porch_deck_base(cv: _Canvas, mode: str = "mid", variant: int = 0, roof_shadow: bool = False) -> None:
    """
    Sculpts 5px/5px/6px weathered cedar/oak floorboards (`x=0, 5, 10` low-contrast 1-step grooves),
    4px back wall-to-deck AO (`y=0..3`) or Reference-1 overhead portico/veranda roof shadow (`y=0..9`),
    staggered butt-joints with pegs, moulded bullnose fascia (`y=23..26`), and river-stone piers (`y=27..31`).
    """
    for y in range(32):
        for x in range(16):
            # Left/right porch deck border trim
            if mode == "left" and x <= 1 and y <= 26:
                if x == 0:
                    cv.set(x, y, cv.c("darkwood", 2 if y < 24 else 1))
                else:
                    sh_top = 9 if roof_shadow else 2
                    cv.set(x, y, cv.c("wood", 3) if y <= sh_top else cv.c("cedar", 6 if y == 23 else 5))
                continue
            if mode == "right" and x >= 14 and y <= 26:
                if x == 15:
                    cv.set(x, y, cv.c("darkwood", 2 if y < 24 else 1))
                else:
                    sh_top = 9 if roof_shadow else 2
                    cv.set(x, y, cv.c("wood", 2 if y <= 2 else 3) if y <= sh_top else cv.c("wood", 5 if y == 23 else 4))
                continue

            # Walkable cedar/oak deck planks (y=0..22)
            if y <= 22:
                # 3 planks per 16px: groove at x=0, 5, 10 -> plank 0 (1..4), plank 1 (6..9), plank 2 (11..15)
                is_groove = x in (0, 5, 10)
                plank_id = 0 if x < 5 else (1 if x < 10 else 2)
                px_in = x - (0 if plank_id == 0 else (5 if plank_id == 1 else 10))

                # Cohesive warm honey-cedar floorboards across all 3 planks (zero 16px banding!)
                g_hash = _hhash(x, y // 4, 53 + variant * 19) % 7
                if is_groove:
                    # 1-step warm cedar/oak groove (NEVER black or harsh dark brown!)
                    base_ramp, base_idx = ("cedar", 3) if y % 4 != 0 else ("wood", 5)
                elif plank_id == 0:
                    base_ramp = "cedar"
                    base_idx = 5 if (px_in == 1 or g_hash in (1, 2)) else (6 if (px_in == 2 and g_hash == 0) else 4)
                elif plank_id == 1:
                    base_ramp = "cedar"
                    base_idx = 5 if (px_in == 1 and g_hash != 3) else (3 if (px_in == 3 and g_hash == 4) else 4)
                else:
                    base_ramp = "cedar"
                    base_idx = 5 if (px_in in (1, 2) and g_hash in (0, 2, 5)) else (3 if (px_in == 4 and g_hash == 1) else 4)

                # Staggered horizontal plank butt-joints + tiny oak peg dots
                joint_y = -99
                if variant == 0:
                    joint_y = 9 if plank_id == 0 else (16 if plank_id == 2 else -99)
                else:
                    joint_y = 7 if plank_id == 1 else (15 if plank_id == 0 else (19 if plank_id == 2 else -99))

                if not is_groove and y == joint_y:
                    base_ramp, base_idx = "wood", 3
                elif not is_groove and y == joint_y + 1:
                    base_ramp, base_idx = "cedar", (5 if px_in not in (1, 3) else 4)
                elif not is_groove and y == joint_y - 1 and px_in in (1, 3):
                    base_ramp, base_idx = "wood", 4  # tiny countersunk peg

                # Coherent overhead portico/veranda roof shadow (`y=0..9` like Ref 1) vs open wall AO (`y=0..3`)
                if roof_shadow and y <= 9:
                    if y == 0:
                        col = cv.c("darkwood", 1 if is_groove else 2)
                    elif y in (1, 2):
                        col = cv.c("darkwood", 2) if is_groove else cv.c("wood", 2 if y == 1 else 3)
                    elif y <= 8:
                        if is_groove:
                            col = cv.c("wood", 2)
                        else:
                            col = cv.c("cedar", 2) if (px_in == 1 and g_hash in (0, 2, 5)) else cv.c("wood", 3 if plank_id != 1 else 4)
                    else:  # y == 9: soft sun-shadow penumbra transition
                        col = cv.c("wood", 3) if is_groove else cv.c("cedar", 3 if base_idx >= 5 else 2)
                elif y == 0:
                    col = cv.c("darkwood", 2) if is_groove else cv.c("wood", 2)
                elif y == 1:
                    col = cv.c("wood", 2 if is_groove else 3)
                elif y == 2:
                    col = cv.c("wood", 3) if is_groove else cv.c("cedar", 2 if plank_id == 1 else 3)
                elif y == 3:
                    col = cv.c("wood", 4) if is_groove else cv.c("cedar", 3 if base_idx <= 4 else 4)
                else:
                    col = cv.c(base_ramp, base_idx)
                cv.set(x, y, col)

            # Moulded front deck bullnose lip & fascia board (y=23..26)
            elif y == 23:
                # Sunlit rounded bullnose nosing with subtle plank-end ticks
                cv.set(x, y, cv.c("cedar", 4 if x in (0, 5, 10) else (6 if x % 2 == 1 else 5)))
            elif y == 24:
                cv.set(x, y, cv.c("cedar", 4 if x % 4 != 0 else 3))
            elif y == 25:
                cv.set(x, y, cv.c("wood", 3 if x % 3 != 0 else 4))
            elif y == 26:
                cv.set(x, y, cv.c("darkwood", 2))

            # Grounded foundation: river-stone corner piers & deep recessed under-deck shadow (y=27..31, botLum <= 55!)
            else:
                in_left_pier = (mode == "left" and 1 <= x <= 10)
                in_right_pier = (mode == "right" and 5 <= x <= 14)
                if in_left_pier or in_right_pier:
                    px0 = 1 if in_left_pier else 5
                    lx = x - px0  # 0..9 across 10px stone pier
                    if lx in (0, 9) or y == 31:
                        cv.set(x, y, cv.c("pavement", 0) if y < 31 else cv.c("kuro", 1))
                    elif y == 27:
                        # Mortar shadow directly under wood fascia
                        cv.set(x, y, cv.c("steel", 1 if lx in (4, 5) else 2))
                    elif y == 28:
                        # Upper rounded river cobbles (2 stones: lx=1..4 and lx=5..8)
                        if lx == 5:
                            cv.set(x, y, cv.c("steel", 1))
                        else:
                            cv.set(x, y, cv.c("steel", 4 if lx in (1, 2, 6) else 3))
                    elif y == 29:
                        # Mortar joint + lower cobble tops
                        if lx in (3, 7):
                            cv.set(x, y, cv.c("pavement", 1))
                        else:
                            cv.set(x, y, cv.c("pavement", 3 if lx in (1, 4, 5) else 2))
                    else:  # y == 30 (grounded lower cobbles, dark enough for botLum <= 55!)
                        cv.set(x, y, cv.c("steel", 1) if lx in (3, 7) else cv.c("pavement", 1 if lx >= 5 else 2))
                else:
                    # Deep recessed under-porch cavity shadow with faint joist hint (botLum ~ 26 <= 55!)
                    if y == 27:
                        cv.set(x, y, cv.c("darkwood", 1))
                    elif y in (28, 29):
                        cv.set(x, y, cv.c("darkwood", 2) if (x in (7, 8) and y == 28) else cv.c("kuro", 1))
                    elif y == 30:
                        cv.set(x, y, cv.c("darkwood", 1) if x % 2 == 0 else cv.c("kuro", 1))
                    else:
                        cv.set(x, y, cv.c("kuro", 1))


# ==============================================================================
# MAIN GENERATOR ENTRYPOINT
# ==============================================================================
def generate_lodge_parts(parts_dir: Path) -> list[dict[str, Any]]:
    parts_dir = Path(parts_dir)
    parts_dir.mkdir(parents=True, exist_ok=True)
    ramps = _load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, role: str, tw: int, th: int, **extra: Any) -> _Canvas:
        defs.append({"id": pid, "file": f"{pid}.png", "role": role, "w": tw, "h": th, **extra})
        return _Canvas(tw, th, ramps, parts_dir)

    # --------------------------------------------------------------------------
    # 1. l_roof_l (`2x3t` = 32x48px, hip_34, minSideEavePx=26 -> 35px side eave!)
    # --------------------------------------------------------------------------
    cv = reg("l_roof_l", "roof_left", 2, 3, projection="hip_34", minSideEavePx=26)
    for y in range(48):
        xl = max(0, 13 - y)  # y=0..13 flares 13->0; y=13..47 stays at x=0 (35px side eave!)
        hx = max(1, int(round(13 - max(0, y - 1) * (12.0 / 42.0))))
        for x in range(xl, 32):
            if y >= 44:
                cv.set(x, y, _west_hip_px(cv, x, y, xl) if x <= hx else _front_shingle_px(cv, x, y, False))
            elif y == 0:
                cv.set(x, y, _front_shingle_px(cv, x, y, False))
            elif x < hx:
                cv.set(x, y, _west_hip_px(cv, x, y, xl))
            elif x == hx:
                # Sunlit 3D cedar hip-ridge roll outer bevel
                cv.set(x, y, cv.c("cedar", 5) if (y - 1) % 5 == 0 else cv.c("aka", 6 if (y % 5 in (2, 3)) else 5))
            elif x == hx + 1:
                # Hip-ridge roll crown
                cv.set(x, y, cv.c("brick", 3) if (y - 1) % 5 == 4 else cv.c("aka", 4))
            elif x == hx + 2 and y >= 3:
                # Subtle tuck shadow along right side of hip roll
                cv.set(x, y, cv.c("brick", 1 if (y - 4) % 5 == 4 else 2))
            else:
                cv.set(x, y, _front_shingle_px(cv, x, y, False))
    cv.save("l_roof_l")

    # --------------------------------------------------------------------------
    # 2 & 3. l_roof_m_a & l_roof_m_b (`1x3t` = 16x48px, distinct roof_mid variants)
    # --------------------------------------------------------------------------
    for pid, is_b in (("l_roof_m_a", False), ("l_roof_m_b", True)):
        cv = reg(pid, "roof_mid", 1, 3)
        for y in range(48):
            for x in range(16):
                cv.set(x, y, _front_shingle_px(cv, x, y, variant_b=is_b))
        cv.save(pid)

    # --------------------------------------------------------------------------
    # 4. l_roof_r (`2x3t` = 32x48px, hip_34, minSideEavePx=26 -> 35px side eave!)
    # --------------------------------------------------------------------------
    cv = reg("l_roof_r", "roof_right", 2, 3, projection="hip_34", minSideEavePx=26)
    for y in range(48):
        xr = min(31, 18 + y)  # y=0..13 flares 18->31; y=13..47 stays at x=31 (35px side eave!)
        hx = min(30, int(round(18 + max(0, y - 1) * (12.0 / 42.0))))
        for x in range(0, xr + 1):
            if y >= 44:
                cv.set(x, y, _east_hip_px(cv, x, y, xr) if x >= hx else _front_shingle_px(cv, x, y, False))
            elif y == 0:
                cv.set(x, y, _front_shingle_px(cv, x, y, False))
            elif x > hx:
                cv.set(x, y, _east_hip_px(cv, x, y, xr))
            elif x == hx:
                # Shaded side of 3D cedar hip-ridge roll (NO black #14121f line!)
                cv.set(x, y, cv.c("brick", 1) if (y - 1) % 5 == 4 else cv.c("brick", 2))
            elif x == hx - 1:
                # Sunlit top-left edge of East hip-ridge roll
                cv.set(x, y, cv.c("aka", 4) if (y - 1) % 5 != 4 else cv.c("brick", 3))
            else:
                cv.set(x, y, _front_shingle_px(cv, x, y, False))
    cv.save("l_roof_r")

    # --------------------------------------------------------------------------
    # 5. l_gable_valley (`4x2t` = 64x32px, gable_valley — ^ valley shadow + ╱╲ shakes)
    # --------------------------------------------------------------------------
    cv = reg("l_gable_valley", "gable_valley", 4, 2)
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yt = 1 + int(round(dx * 0.72))  # Apex at y=1, outer corners at y=24 (top 6x6 corners 100% transparent!)
        for y in range(yt, 32):
            if y == yt:
                # Soft dark-burgundy valley tuck seam (melts into main cedar roof!)
                cv.set(x, y, cv.c("brick", 0) if x < 32 else cv.c("cha", 0))
            elif y == yt + 1 and x not in (30, 31, 32):
                cv.set(x, y, cv.c("brick", 1) if x < 30 else cv.c("brick", 0))
            else:
                cv.set(x, y, _gable_diag_shingle_px(cv, x, y))
    cv.save("l_gable_valley")

    # --------------------------------------------------------------------------
    # 6. l_gable_slope (`4x1t` = 64x16px, gable_slope — 0px vertical stacking seam!)
    # --------------------------------------------------------------------------
    cv = reg("l_gable_slope", "gable_slope", 4, 1)
    for y in range(16):
        for x in range(64):
            cv.set(x, y, _gable_diag_shingle_px(cv, x, y))
    cv.save("l_gable_slope")

    # --------------------------------------------------------------------------
    # 7. l_gable_truss (`4x2t` = 64x32px, gable_front — Ref-1 heavy cedar truss!)
    # --------------------------------------------------------------------------
    cv = reg("l_gable_truss", "gable_front", 4, 2)
    # Step A: Paint recessed dark cabin logs inside the pediment triangle + ╱╲ shingles & bargeboards
    for x in range(64):
        dx = int(round(abs(x - 31.5)))
        yb = 2 + int(round(dx * 0.68))  # Apex y=2, outer eaves y=23
        for y in range(26):
            if y < yb:
                cv.set(x, y, _gable_diag_shingle_px(cv, x, y))
            elif y == yb:
                # Roof-to-bargeboard drip crease
                cv.set(x, y, cv.c("brick", 0) if x < 32 else cv.c("cha", 0))
            elif y == yb + 1:
                # Sunlit top bevel of heavy cedar bargeboard
                cv.set(x, y, cv.c("cedar", 6 if x < 32 else 4))
            elif y == yb + 2:
                # Warm hewn cedar bargeboard face
                cv.set(x, y, cv.c("cedar", 5) if x < 32 else cv.c("wood", 5))
            elif y == yb + 3:
                # Shaded underside of bargeboard
                cv.set(x, y, cv.c("wood", 3) if x < 32 else cv.c("darkwood", 2))
            elif y < 22:
                # Deep recessed cabin log pediment behind open truss
                if y == yb + 4:
                    cv.set(x, y, cv.c("darkwood", 1))  # crisp bargeboard soffit cast shadow
                else:
                    ry_ped = (y - 6) % 4
                    if ry_ped == 3:
                        cv.set(x, y, cv.c("darkwood", 1))
                    elif ry_ped == 0:
                        cv.set(x, y, cv.c("wood", 3 if (x + y) % 5 != 0 else 2))
                    else:
                        cv.set(x, y, cv.c("darkwood", 2) if ry_ped == 2 else cv.c("wood", 2))

    # Overhanging outer bargeboard eave tips at x=0..3 and x=60..63 (y=22..26)
    for x in list(range(0, 4)) + list(range(60, 64)):
        dx = int(round(abs(x - 31.5)))
        yb = 2 + int(round(dx * 0.68))
        for y in range(max(22, yb), min(27, yb + 4)):
            dy_b = y - yb
            if dy_b == 0:
                cv.set(x, y, cv.c("brick", 0) if x < 32 else cv.c("cha", 0))
            elif dy_b == 1:
                cv.set(x, y, cv.c("cedar", 6 if x < 32 else 4))
            elif dy_b == 2:
                cv.set(x, y, cv.c("cedar", 5) if x < 32 else cv.c("wood", 4))
            else:
                cv.set(x, y, cv.c("darkwood", 2))

    # Step B: Diagonal `╲` and `╱` mortised cylindrical cedar struts + cast shadows
    for y in range(11, 22):
        for x in range(12, 52):
            dx_check = int(round(abs(x - 31.5)))
            yb_check = 2 + int(round(dx_check * 0.68))
            if y <= yb_check + 3:
                continue  # stay cleanly inside bargeboard
            # Left `╲` strut centerline: from (30.0, 21.0) to (16.0, 12.5)
            t_l = (21.0 - y) / 8.5
            cx_l = 30.0 - t_l * 14.0
            d_l = x - cx_l
            if -1.6 <= d_l <= 2.4:
                if d_l > 1.5:
                    cv.set(x, y, cv.c("darkwood", 1))  # drop shadow onto recessed logs
                elif d_l < -0.6:
                    cv.set(x, y, cv.c("cedar", 6))     # sunlit top-left bevel
                elif d_l <= 0.5:
                    cv.set(x, y, cv.c("cedar", 5))     # warm cedar cylinder
                else:
                    cv.set(x, y, cv.c("wood", 3))      # shaded underside
            # Right `╱` strut centerline: from (33.0, 21.0) to (47.0, 12.5)
            cx_r = 33.0 + t_l * 14.0
            d_r = x - cx_r
            if -1.6 <= d_r <= 2.4:
                if d_r > 1.5:
                    cv.set(x, y, cv.c("darkwood", 1))
                elif d_r < -0.6:
                    cv.set(x, y, cv.c("cedar", 5))
                elif d_r <= 0.5:
                    cv.set(x, y, cv.c("cedar", 4))
                else:
                    cv.set(x, y, cv.c("wood", 2))

    # Step C: Central cylindrical hand-hewn King-Post (x=29..34, y=6..21) + cast shadow (x=35)
    for y in range(6, 22):
        cv.set(29, y, cv.c("wood", 3))
        cv.set(30, y, cv.c("cedar", 6 if y > 7 else 5))
        cv.set(31, y, cv.c("cedar", 5))
        cv.set(32, y, cv.c("cedar", 4))
        cv.set(33, y, cv.c("wood", 3))
        cv.set(34, y, cv.c("darkwood", 2))
        if y >= 8:
            cv.set(35, y, cv.c("darkwood", 1))

    # Step D: Heavy horizontal cylindrical cedar tie-beam (y=22..25, x=2..61) + knee-corbels
    for x in range(2, 62):
        if x in (2, 61):
            # Notched round tie-beam ends
            cv.set(x, 22, cv.c("wood", 3))
            cv.set(x, 23, cv.c("cream", 4 if x == 2 else 3))
            cv.set(x, 24, cv.c("cedar", 4 if x == 2 else 3))
            cv.set(x, 25, cv.c("darkwood", 2))
        else:
            grain_tb = _hhash(x, 23, 91) % 6
            cv.set(x, 22, cv.c("cedar", 6 if (x < 34 and grain_tb != 0) else 5))
            cv.set(x, 23, cv.c("cedar", 5 if grain_tb in (1, 2) else 4))
            cv.set(x, 24, cv.c("wood", 4 if grain_tb != 3 else 3))
            cv.set(x, 25, cv.c("darkwood", 2))
    # Crisp 1px soffit shadow right below tie-beam (NO dangling amputated post stumps —
    # full-height `l_portico_col_l` / `l_portico_col_r` butt directly into `y=25`!)
    cv.hline(3, 60, 26, cv.c("darkwood", 1))

    # Wooden mortise pegs on king-post, struts, and tie-beam
    for px_peg, py_peg in ((31, 8), (31, 20), (18, 14), (45, 14), (7, 23), (31, 23), (56, 23)):
        cv.set(px_peg, py_peg, cv.c("cream", 5))
        cv.set(px_peg + 1, py_peg, cv.c("wood", 2))
    cv.save("l_gable_truss")

    # --------------------------------------------------------------------------
    # 8 & 12. l_wall_l & l_wall_r (`1x2t` = 16x32px — saddle-notched `◎` log corners!)
    # --------------------------------------------------------------------------
    cv = reg("l_wall_l", "wall_left", 1, 2)
    _paint_base_log_wall(cv, mode="left", seed_var=0)
    cv.save("l_wall_l")

    cv = reg("l_wall_r", "wall_right", 1, 2)
    _paint_base_log_wall(cv, mode="right", seed_var=0)
    cv.save("l_wall_r")

    # --------------------------------------------------------------------------
    # 9. l_wall_log_m (`1x2t` = 16x32px, wall_mid — seamless hewn logs + wood knots)
    # --------------------------------------------------------------------------
    cv = reg("l_wall_log_m", "wall_mid", 1, 2)
    _paint_base_log_wall(cv, mode="mid", seed_var=1)
    cv.save("l_wall_log_m")

    # --------------------------------------------------------------------------
    # 10. l_wall_win_m (`1x2t` = 16x32px, wall_mid — chamfered 6-pane cabin window!)
    # --------------------------------------------------------------------------
    cv = reg("l_wall_win_m", "wall_mid", 1, 2)
    _paint_base_log_wall(cv, mode="mid", seed_var=0)
    # Cast shadow around right & under projecting window sill
    cv.vline(14, 6, 26, cv.c("darkwood", 2))
    cv.hline(1, 14, 27, cv.c("darkwood", 1))
    # Heavy chamfered cedar window frame (x=2..13, y=5..24) + projecting sill (x=1..14, y=25..26)
    cv.hline(2, 13, 5, cv.c("cedar", 6))
    cv.vline(2, 5, 24, cv.c("cedar", 5))
    cv.vline(12, 6, 24, cv.c("cedar", 4))
    cv.vline(13, 5, 24, cv.c("wood", 3))
    cv.hline(1, 14, 25, cv.c("cedar", 6))
    cv.hline(1, 14, 26, cv.c("wood", 4))
    cv.set(1, 26, cv.c("wood", 3))
    cv.set(14, 25, cv.c("cedar", 4))
    cv.set(14, 26, cv.c("darkwood", 2))
    # Recessed dark sash pocket (x=3..11, y=6..24)
    cv.hline(3, 11, 6, cv.c("darkwood", 1))
    cv.vline(3, 6, 24, cv.c("darkwood", 2))
    cv.vline(11, 6, 24, cv.c("darkwood", 1))
    cv.hline(3, 11, 24, cv.c("wood", 3))
    # 6 glass panes (cols x=4..6 & x=8..10; rows y=7..11, y=13..17, y=19..23) + thin 1px mullions!
    for y in range(7, 24):
        for x in range(4, 11):
            if x == 7:
                # Thin 1px vertical cedar mullion
                cv.set(x, y, cv.c("cedar", 5 if y in (12, 18) else 4))
            elif y in (12, 18):
                # Thin 1px horizontal cedar muntins
                cv.set(x, y, cv.c("cedar", 5 if x < 7 else 4))
            else:
                # Reflective glass + subtle warm interior cabin hearth glow at bottom
                diag = (x - 4) + (y - 7)
                if diag in (1, 2) and y <= 11:
                    col = cv.c("glass", 5 if diag == 1 else 4)  # crisp sky glint
                elif diag in (6, 7) and 13 <= y <= 17:
                    col = cv.c("glass", 3)
                elif y >= 21 and x in (5, 6, 8, 9):
                    # Subtle warm interior hearth reflection on lower panes
                    col = cv.c("cha", 3) if y == 23 else cv.c("glass", 2)
                else:
                    col = cv.c("glass", 2 if x < 7 else 1)
                cv.set(x, y, col)
    cv.save("l_wall_win_m")

    # --------------------------------------------------------------------------
    # 11. l_wall_lantern_m (`1x2t` = 16x32px, wall_mid — wrought-iron lantern + bounce glow!)
    # --------------------------------------------------------------------------
    cv = reg("l_wall_lantern_m", "wall_mid", 1, 2)
    _paint_base_log_wall(cv, mode="mid", seed_var=0)
    # Warm golden bounce-light tinting the surrounding cylindrical logs (r <= 7.2px, keep x=0,15 seamless!)
    for y in range(6, 26):
        for x in range(1, 15):
            d_glow = math.hypot(x - 8.0, (y - 16.0) * 0.92)
            if d_glow <= 7.0:
                cur = cv.get(x, y)
                lum_cur = 0.2126 * cur[0] + 0.7152 * cur[1] + 0.0722 * cur[2]
                if d_glow <= 4.3:
                    if lum_cur > 110:
                        cv.set(x, y, cv.c("orange", 5))
                    elif lum_cur > 75:
                        cv.set(x, y, cv.c("floorwood", 5))
                    elif lum_cur > 45:
                        cv.set(x, y, cv.c("floorwood", 3))
                    else:
                        cv.set(x, y, cv.c("wood", 3))
                else:
                    if lum_cur > 110:
                        cv.set(x, y, cv.c("cedar", 6))
                    elif lum_cur > 75:
                        cv.set(x, y, cv.c("cedar", 5))
                    elif lum_cur > 48:
                        cv.set(x, y, cv.c("floorwood", 4))

    # Sculpted wrought-iron wall mount & gooseneck bracket (y=8..10)
    cv.vline(8, 8, 10, cv.c("steel", 2))
    cv.set(7, 8, cv.c("steel", 3))
    cv.set(9, 9, cv.c("darkwood", 1))  # bracket shadow
    cv.set(8, 9, cv.c("steel", 4))     # top iron glint
    # Stepped hexagonal wrought-iron hood cap (y=11..12)
    cv.hline(7, 9, 11, cv.c("steel", 3))
    cv.set(7, 11, cv.c("steel", 4))
    cv.hline(5, 11, 12, cv.c("steel", 2))
    cv.set(5, 12, cv.c("steel", 4))
    cv.set(6, 12, cv.c("steel", 3))
    cv.set(11, 12, cv.c("steel", 1))
    # Hexagonal glass cage + incandescing flame core (y=13..18, x=6..10)
    for y in range(13, 19):
        # Outer iron cage struts
        cv.set(6, y, cv.c("steel", 2 if y < 16 else 1))
        cv.set(10, y, cv.c("steel", 1))
        cv.set(11, y, cv.c("wood", 2))  # subtle right cage shadow on log
        for x in range(7, 10):
            if y == 13:
                cv.set(x, y, cv.c("orange", 4 if x == 8 else 3))
            elif y in (15, 16) and x == 8:
                cv.set(x, y, cv.c("cream", 6) if y == 15 else cv.c("yellow", 5))  # white-hot wick!
            elif x == 8 and y in (14, 17):
                cv.set(x, y, cv.c("yellow", 5 if y == 14 else 4))
            else:
                cv.set(x, y, cv.c("yellow", 4) if y in (15, 16) else cv.c("orange", 4 if y < 18 else 3))
    # Tapered iron base pan & finial drop (y=19..21)
    cv.hline(6, 10, 19, cv.c("steel", 2))
    cv.set(6, 19, cv.c("steel", 3))
    cv.hline(7, 9, 20, cv.c("steel", 1))
    cv.set(8, 21, cv.c("steel", 2))
    cv.set(9, 21, cv.c("darkwood", 2))
    cv.save("l_wall_lantern_m")

    # --------------------------------------------------------------------------
    # 13. l_door_portal (`4x2t` = 64x32px, portal — double X-braced cedar lodge doors!)
    # --------------------------------------------------------------------------
    cv = reg("l_door_portal", "portal", 4, 2)
    _paint_base_log_wall(cv, mode="mid", seed_var=0)

    # Heavy chamfered cedar door surround & lintel (x=13..50, y=9..31; leaves log header at y=4..8!)
    # Cast shadow to right of right jamb (x=51, y=10..31)
    cv.vline(51, 10, 31, cv.c("darkwood", 1))
    # Top lintel beam (x=12..51, y=9..11)
    cv.hline(12, 51, 9, cv.c("cedar", 6))
    cv.hline(12, 51, 10, cv.c("cedar", 5))
    cv.hline(13, 50, 11, cv.c("wood", 3))
    # Left & right vertical timber jamb posts (x=13..15 and x=48..50, y=11..31)
    for y in range(11, 32):
        cv.set(13, y, cv.c("wood", 3))
        cv.set(14, y, cv.c("cedar", 5))
        cv.set(15, y, cv.c("cedar", 4))
        cv.set(48, y, cv.c("cedar", 4))
        cv.set(49, y, cv.c("wood", 4))
        cv.set(50, y, cv.c("wood", 2))

    # Recessed door pocket shadow at top (y=12) and center astragal seam (x=31..32) + stone/oak threshold (y=31)
    cv.hline(16, 47, 12, cv.c("darkwood", 1))
    cv.hline(16, 47, 31, cv.c("darkwood", 1))

    # Sculpt left leaf (x=16..31) & right leaf (x=32..47), y=13..30 (16px wide x 18px tall per leaf!)
    for leaf_idx, lx0 in enumerate((16, 32)):
        lx1 = lx0 + 15
        for y in range(13, 31):
            for x in range(lx0, lx1 + 1):
                rx = x - lx0  # 0..15 within leaf
                # Center meeting seam & outer leaf stiles
                if leaf_idx == 0 and x == 31:
                    cv.set(x, y, cv.c("darkwood", 1))
                    continue
                if leaf_idx == 1 and x == 32:
                    cv.set(x, y, cv.c("cedar", 5 if y not in (19, 20) else 6))
                    continue
                if rx in (0, 1):
                    cv.set(x, y, cv.c("cedar", 5 if rx == 0 else 4))
                    continue
                if rx in (14, 15):
                    cv.set(x, y, cv.c("cedar", 4) if rx == 14 else cv.c("wood", 3))
                    continue
                # Top rail (y=13), middle lock-rail (y=19..20), bottom rail (y=30)
                if y == 13:
                    cv.set(x, y, cv.c("cedar", 5))
                    continue
                if y == 19:
                    cv.set(x, y, cv.c("cedar", 6 if rx < 10 else 5))
                    continue
                if y == 20:
                    cv.set(x, y, cv.c("cedar", 4))
                    continue
                if y == 30:
                    cv.set(x, y, cv.c("wood", 3))
                    continue

                # Upper recessed vertical tongue-and-groove plank panel (y=14..18, rx=2..13)
                if 14 <= y <= 18:
                    if y == 14 or rx == 2:
                        cv.set(x, y, cv.c("wood", 2))  # panel recess shadow
                    elif rx % 3 == 1:
                        cv.set(x, y, cv.c("wood", 3))  # vertical tongue-and-groove line
                    else:
                        cv.set(x, y, cv.c("cedar", 3 if y == 15 else 4))
                    continue

                # Lower recessed X-crossbuck braced panel (y=21..29, rx=2..13 -> 12px wide x 9px tall!)
                u_x = (rx - 2.0) / 11.0  # 0..1
                u_y = (y - 21.0) / 8.0   # 0..1
                d_diag1 = abs(u_x - u_y) * 9.5       # `\` brace
                d_diag2 = abs((1.0 - u_x) - u_y) * 9.5  # `/` brace
                d_min = min(d_diag1, d_diag2)
                if d_min <= 1.15:
                    # Bevelled cedar X-crossbuck rail
                    lit = (u_x + u_y < 1.05) or d_min < 0.45
                    cv.set(x, y, cv.c("cedar", 6 if lit else 5))
                elif d_min <= 1.85 and (u_y > u_x or u_y > (1.0 - u_x)):
                    # Crisp 1px drop-shadow cast by X-brace onto vertical planks!
                    cv.set(x, y, cv.c("wood", 2))
                elif y == 21 or rx == 2:
                    cv.set(x, y, cv.c("wood", 2))
                elif rx % 3 == 1:
                    cv.set(x, y, cv.c("wood", 3))
                else:
                    cv.set(x, y, cv.c("cedar", 4 if rx % 3 == 2 else 3))

        # Forged wrought-iron strap hinges on outer edges & warm brass ring handles near center
        if leaf_idx == 0:
            for hy in (15, 27):
                cv.hline(16, 20, hy, cv.c("steel", 2))
                cv.set(16, hy, cv.c("steel", 3))
                cv.set(20, hy, cv.c("steel", 4))
            # Brass ring handle at x=28..29, y=19..21
            cv.set(29, 19, cv.c("yellow", 5))
            cv.set(29, 20, cv.c("orange", 4))
            cv.set(28, 20, cv.c("wood", 2))
        else:
            for hy in (15, 27):
                cv.hline(43, 47, hy, cv.c("steel", 2))
                cv.set(43, hy, cv.c("steel", 4))
                cv.set(47, hy, cv.c("steel", 1))
            # Brass ring handle at x=34..35, y=19..21
            cv.set(34, 19, cv.c("yellow", 5))
            cv.set(34, 20, cv.c("orange", 4))
            cv.set(35, 20, cv.c("wood", 2))
    cv.save("l_door_portal")

    # --------------------------------------------------------------------------
    # 14..18. Walkable Porch Deck Span (`l_porch_l`, `l_porch_m_a`, `l_porch_m_b`,
    #         `l_porch_post`, `l_porch_r` — `1x2t`, ALL `grounded=True`)
    # --------------------------------------------------------------------------
    cv = reg("l_porch_l", "porch_left", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="left", variant=0, roof_shadow=False)
    cv.save("l_porch_l")

    cv = reg("l_porch_m_a", "porch_mid", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="mid", variant=0, roof_shadow=False)
    cv.save("l_porch_m_a")

    cv = reg("l_porch_m_b", "porch_mid", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="mid", variant=1, roof_shadow=False)
    cv.save("l_porch_m_b")

    cv = reg("l_porch_r", "porch_right", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="right", variant=1, roof_shadow=False)
    cv.save("l_porch_r")

    # Roof-shaded porch deck modules (`y=0..9` overhead portico/veranda shadow like Reference 1!)
    cv = reg("l_porch_shaded_l", "porch_left", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="left", variant=0, roof_shadow=True)
    cv.save("l_porch_shaded_l")

    cv = reg("l_porch_shaded_a", "porch_mid", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="mid", variant=0, roof_shadow=True)
    cv.save("l_porch_shaded_a")

    cv = reg("l_porch_shaded_b", "porch_mid", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="mid", variant=1, roof_shadow=True)
    cv.save("l_porch_shaded_b")

    cv = reg("l_porch_shaded_r", "porch_right", 1, 2, grounded=True)
    _paint_porch_deck_base(cv, mode="right", variant=1, roof_shadow=True)
    cv.save("l_porch_shaded_r")

    def _paint_round_timber_shaft(
        cv_col: _Canvas,
        x0: int,
        y_top: int,
        y_bot: int,
        *,
        seed: int = 37,
        cast_shadow_px: int = 2,
    ) -> None:
        """
        Sculpts a continuous `6px`-wide peeled-bark / roasted-cedar round timber column (`x0..x0+5`)
        from `y_top` (directly beneath overhead beam) unbroken down to `y_bot` (`y=54`, 1px above
        porch bullnose lip), with rich value separation from the lighter honey-cedar floorboards
        and a compact wrought-iron / end-grain base collar (NO wide stone T-pedestal!).
        """
        for y in range(y_top, y_bot + 1):
            dy_top = y - y_top
            dy_bot = y_bot - y
            g = _hhash(x0, y // 3, seed) % 7
            knot = (y - y_top) in (13, 29)

            if dy_top == 0:
                for rx in range(6):
                    cv_col.set(x0 + rx, y, cv_col.c("darkwood", 1))
            elif dy_top == 1:
                cols = [
                    cv_col.c("darkwood", 2),
                    cv_col.c("steel", 3),
                    cv_col.c("steel", 2),
                    cv_col.c("pavement", 1),
                    cv_col.c("darkwood", 2),
                    cv_col.c("darkwood", 1),
                ]
                for rx, c_px in enumerate(cols):
                    cv_col.set(x0 + rx, y, c_px)
            elif dy_top == 2:
                cols = [
                    cv_col.c("darkwood", 2),
                    cv_col.c("wood", 5),
                    cv_col.c("wood", 4),
                    cv_col.c("wood", 3),
                    cv_col.c("darkwood", 2),
                    cv_col.c("darkwood", 1),
                ]
                for rx, c_px in enumerate(cols):
                    cv_col.set(x0 + rx, y, c_px)
            elif dy_bot == 2:
                cols = [
                    cv_col.c("darkwood", 2),
                    cv_col.c("steel", 3),
                    cv_col.c("steel", 2),
                    cv_col.c("steel", 2),
                    cv_col.c("pavement", 1),
                    cv_col.c("darkwood", 1),
                ]
                for rx, c_px in enumerate(cols):
                    cv_col.set(x0 + rx, y, c_px)
            elif dy_bot == 1:
                cols = [
                    cv_col.c("darkwood", 2),
                    cv_col.c("wood", 5),
                    cv_col.c("wood", 4),
                    cv_col.c("wood", 3),
                    cv_col.c("darkwood", 2),
                    cv_col.c("darkwood", 1),
                ]
                for rx, c_px in enumerate(cols):
                    cv_col.set(x0 + rx, y, c_px)
            elif dy_bot == 0:
                cv_col.set(x0 + 0, y, cv_col.c("wood", 2))
                for rx in (1, 2, 3, 4):
                    cv_col.set(x0 + rx, y, cv_col.c("darkwood", 1))
                cv_col.set(x0 + 5, y, cv_col.c("darkwood", 1))
            else:
                cv_col.set(x0 + 0, y, cv_col.c("darkwood", 2) if g != 0 else cv_col.c("wood", 2))
                cv_col.set(x0 + 1, y, cv_col.c("wood", 6) if (knot or g == 4) else cv_col.c("cedar", 5))
                cv_col.set(x0 + 2, y, cv_col.c("wood", 4) if knot else (cv_col.c("cedar", 4) if g in (1, 5) else cv_col.c("wood", 5)))
                cv_col.set(x0 + 3, y, cv_col.c("wood", 3) if (knot or g == 2) else cv_col.c("wood", 4))
                cv_col.set(x0 + 4, y, cv_col.c("darkwood", 3) if g in (0, 3) else cv_col.c("wood", 3))
                cv_col.set(x0 + 5, y, cv_col.c("darkwood", 1))

            if cast_shadow_px >= 1 and x0 + 6 < 16:
                if y < 32:
                    is_mortar = (y >= 4 and (y - 4) % 5 == 4)
                    cv_col.set(x0 + 6, y, cv_col.c("stone", 2) if is_mortar else cv_col.c("darkwood", 1 if y % 5 == 2 else 2))
                else:
                    in_roof_sh = y <= 41
                    cv_col.set(x0 + 6, y, cv_col.c("darkwood", 2) if in_roof_sh else cv_col.c("wood", 2))
                    if cast_shadow_px >= 2 and x0 + 7 < 16 and dy_bot >= 1:
                        cv_col.set(x0 + 7, y, cv_col.c("wood", 2 if in_roof_sh else 3))

    def _paint_veranda_eave_beam(cv_b: _Canvas, x0: int, x1: int, notch_left: bool = False, notch_right: bool = False) -> None:
        """Horizontal hewn-cedar veranda bressummer beam (`y=0..4`) directly under main roof eave."""
        for x in range(x0, x1 + 1):
            if (notch_left and x == x0) or (notch_right and x == x1):
                cv_b.set(x, 0, cv_b.c("darkwood", 1))
                cv_b.set(x, 1, cv_b.c("wood", 3))
                cv_b.set(x, 2, cv_b.c("cream", 4 if x == x0 else 3))
                cv_b.set(x, 3, cv_b.c("darkwood", 2))
            else:
                gb = _hhash(x, 2, 113) % 6
                cv_b.set(x, 0, cv_b.c("darkwood", 1))
                cv_b.set(x, 1, cv_b.c("cedar", 6 if gb in (1, 3) else 5))
                cv_b.set(x, 2, cv_b.c("cedar", 4) if gb in (0, 4) else cv_b.c("wood", 5))
                cv_b.set(x, 3, cv_b.c("wood", 3))
                cv_b.set(x, 4, cv_b.c("darkwood", 1))
        for px_p in (3, 11):
            if x0 + 1 <= px_p <= x1 - 2:
                cv_b.set(px_p, 2, cv_b.c("cream", 5))

    cv = reg("l_portico_col_l", "porch_column", 1, 4, minShaftPx=44)
    # Paint overhead portico roof shadow ONLY on inner/East side (`x=10..15, y=32..41`) so West of left post stays sunlit!
    for sy_sh in range(32, 42):
        dy_d = sy_sh - 32
        for sx_sh in range(10, 16):
            is_gr = sx_sh in (10, 15)
            if dy_d == 0:
                cv.set(sx_sh, sy_sh, cv.c("darkwood", 1 if is_gr else 2))
            elif dy_d in (1, 2):
                cv.set(sx_sh, sy_sh, cv.c("darkwood", 2) if is_gr else cv.c("wood", 2 if dy_d == 1 else 3))
            elif dy_d <= 8:
                cv.set(sx_sh, sy_sh, cv.c("wood", 2) if is_gr else cv.c("wood", 3))
            else:
                cv.set(sx_sh, sy_sh, cv.c("wood", 3) if is_gr else cv.c("cedar", 3))
    _paint_round_timber_shaft(cv, x0=4, y_top=10, y_bot=54, seed=41, cast_shadow_px=2)
    cv.set(10, 10, cv.c("darkwood", 1)); cv.set(11, 10, cv.c("darkwood", 1)); cv.set(12, 10, cv.c("darkwood", 1))
    cv.set(10, 11, cv.c("cedar", 5));    cv.set(11, 11, cv.c("wood", 4));     cv.set(12, 11, cv.c("darkwood", 2))
    cv.set(10, 12, cv.c("wood", 4));     cv.set(11, 12, cv.c("darkwood", 2))
    cv.set(10, 13, cv.c("darkwood", 2))
    cv.save("l_portico_col_l")

    cv = reg("l_portico_col_r", "porch_column", 1, 4, minShaftPx=44)
    _paint_round_timber_shaft(cv, x0=6, y_top=10, y_bot=54, seed=59, cast_shadow_px=2)
    cv.set(3, 10, cv.c("darkwood", 1)); cv.set(4, 10, cv.c("darkwood", 1)); cv.set(5, 10, cv.c("darkwood", 1))
    cv.set(3, 11, cv.c("cedar", 5));    cv.set(4, 11, cv.c("cedar", 4));    cv.set(5, 11, cv.c("wood", 3))
    cv.set(4, 12, cv.c("cedar", 4));    cv.set(5, 12, cv.c("wood", 3))
    cv.set(5, 13, cv.c("wood", 3))
    cv.save("l_portico_col_r")

    cv = reg("l_veranda_col_l", "porch_column", 1, 4, minShaftPx=50)
    _paint_veranda_eave_beam(cv, 1, 15, notch_left=True, notch_right=False)
    # Paint veranda roof shadow on inner/East side (`x=8..15, y=32..41`)
    for sy_sh in range(32, 42):
        dy_d = sy_sh - 32
        for sx_sh in range(8, 16):
            is_gr = sx_sh in (10, 15)
            if dy_d == 0:
                cv.set(sx_sh, sy_sh, cv.c("darkwood", 1 if is_gr else 2))
            elif dy_d in (1, 2):
                cv.set(sx_sh, sy_sh, cv.c("darkwood", 2) if is_gr else cv.c("wood", 2 if dy_d == 1 else 3))
            elif dy_d <= 8:
                cv.set(sx_sh, sy_sh, cv.c("wood", 2) if is_gr else cv.c("wood", 3))
            else:
                cv.set(sx_sh, sy_sh, cv.c("wood", 3) if is_gr else cv.c("cedar", 3))
    _paint_round_timber_shaft(cv, x0=2, y_top=4, y_bot=54, seed=73, cast_shadow_px=2)
    # Compact 5px diagonal knee-brace `╱` (`y=4..8`, stays cleanly above door lintel at y=9!)
    for step_b in range(5):
        bx = 8 + step_b
        by = 8 - step_b
        cv.set(bx, max(4, by - 1), cv.c("cedar", 5))
        cv.set(bx, by, cv.c("wood", 4))
        cv.set(bx, by + 1, cv.c("darkwood", 2 if step_b < 3 else 1))
    cv.save("l_veranda_col_l")

    cv = reg("l_veranda_beam_m", "prop_addon", 1, 1)
    _paint_veranda_eave_beam(cv, 0, 15, notch_left=False, notch_right=False)
    cv.save("l_veranda_beam_m")

    cv = reg("l_veranda_col_r", "porch_column", 1, 4, minShaftPx=50)
    _paint_veranda_eave_beam(cv, 0, 14, notch_left=False, notch_right=True)
    _paint_round_timber_shaft(cv, x0=8, y_top=4, y_bot=54, seed=89, cast_shadow_px=1)
    # Compact 5px diagonal knee-brace `╲` (`y=4..8`, zero collision with door lintel!)
    for step_b in range(5):
        bx = 3 + step_b
        by = 4 + step_b
        cv.set(bx, max(4, by - 1), cv.c("cedar", 5))
        cv.set(bx, by, cv.c("wood", 4))
        cv.set(bx, by + 1, cv.c("darkwood", 2 if step_b > 1 else 1))
    cv.save("l_veranda_col_r")

    # --------------------------------------------------------------------------
    # 19. l_porch_stair (`4x2t` = 64x32px, terrace_stair, grounded=True — Overbite 4-step cedar stair!)
    #     Stamped at `stairDy=1` (`y=7..8`) so `y=9..31` tucks directly beneath the sunlit porch
    #     bullnose (`deck y=23..24` -> `y=7..8`), bridging 100% OVER the dark under-porch cavity!
    # --------------------------------------------------------------------------
    cv = reg("l_porch_stair", "terrace_stair", 4, 2, grounded=True)
    # y=0..8 stays transparent so porch floorboards (`y=0..6`) and sunlit bullnose nosing (`y=7..8`) show cleanly!
    # y=9..31 (`23px` unbroken cedar stair run): 1px soft tuck crease (`y=9`) + 4 warm 5.5px cedar steps (`y=10..31`)
    for y in range(9, 32):
        for x in range(64):
            # Flanking heavy notched cedar stringer cheeks (`x=0..3` left, `x=60..63` right) attached directly to porch fascia!
            if x <= 3:
                if x == 0 or y == 31:
                    cv.set(x, y, cv.c("darkwood", 1 if y >= 30 else 2))
                elif y == 30:
                    cv.set(x, y, cv.c("wood", 2))
                elif y in (9, 10, 15, 21, 26):
                    cv.set(x, y, cv.c("cedar", 6 if x == 1 else 5))
                else:
                    cv.set(x, y, cv.c("cedar", 5 if x == 1 else 4) if y < 28 else cv.c("wood", 3))
                continue
            if x >= 60:
                if x == 63 or y == 31:
                    cv.set(x, y, cv.c("darkwood", 1 if y >= 30 else 2))
                elif y == 30:
                    cv.set(x, y, cv.c("darkwood", 2))
                elif y in (9, 10, 15, 21, 26):
                    cv.set(x, y, cv.c("cedar", 5 if x == 60 else 4))
                else:
                    cv.set(x, y, cv.c("wood", 4 if x == 60 else 3) if y < 28 else cv.c("wood", 2))
                continue

            # y=9: Warm wooden riser tuck right under the porch bullnose lip (NEVER black!)
            if y == 9:
                cv.set(x, y, cv.c("wood", 3 if x % 5 != 0 else 2))
                continue

            # 4 continuous overhanging honey-cedar steps:
            # Step 0: y=10..14 (5px), Step 1: y=15..20 (6px), Step 2: y=21..25 (5px), Step 3: y=26..31 (6px grounded)
            if y < 15:
                step_idx, sy, sh_len = 0, y - 10, 5
            elif y < 21:
                step_idx, sy, sh_len = 1, y - 15, 6
            elif y < 26:
                step_idx, sy, sh_len = 2, y - 21, 5
            else:
                step_idx, sy, sh_len = 3, y - 26, 6

            g_st = _hhash(x, step_idx, 77) % 7
            in_cheek_sh = x in (4, 5)

            if step_idx < 3:
                if sy == 0:
                    # Sunlit rounded bullnose tread nosing
                    cv.set(x, y, cv.c("cedar", 4 if in_cheek_sh else (6 if g_st != 0 else 5)))
                elif sy <= sh_len - 3:
                    # Flat honey-cedar tread board with subtle woodgrain & end pegs
                    if x in (7, 56) and sy == 1:
                        cv.set(x, y, cv.c("wood", 4))
                    elif in_cheek_sh:
                        cv.set(x, y, cv.c("cedar", 3 if sy == 1 else 4))
                    else:
                        cv.set(x, y, cv.c("cedar", 5 if (sy == 1 and g_st in (1, 3)) else 4))
                elif sy == sh_len - 2:
                    # Soft warm 1-step wood nosing shadow (NO black slot between steps!)
                    cv.set(x, y, cv.c("wood", 3))
                else:
                    # Warm recessed cedar/oak riser board connecting directly to next tread
                    cv.set(x, y, cv.c("wood", 4 if g_st in (1, 4) else 3))
            else:
                # Bottom grounded step (`y=26..31`, dark ground contact ONLY at `y=30..31` -> botLum <= 55!)
                if sy == 0:
                    cv.set(x, y, cv.c("cedar", 4 if in_cheek_sh else (6 if g_st != 0 else 5)))
                elif sy in (1, 2):
                    cv.set(x, y, cv.c("wood", 4) if in_cheek_sh else cv.c("cedar", 5 if (sy == 1 and g_st == 2) else 4))
                elif sy == 3:
                    cv.set(x, y, cv.c("wood", 3))
                elif sy == 4:
                    cv.set(x, y, cv.c("pavement", 1) if x % 8 in (2, 3, 4) else cv.c("darkwood", 2))
                else:
                    cv.set(x, y, cv.c("kuro", 1) if x % 4 != 0 else cv.c("darkwood", 1))
    cv.save("l_porch_stair")

    # --------------------------------------------------------------------------
    # 20. addon_chimney_stone (`1x2t` = 16x32px, chimney_topdown — P9 □ cap + ■ flue + cobbles!)
    # --------------------------------------------------------------------------
    cv = reg("addon_chimney_stone", "chimney_topdown", 1, 2)
    # 7px-deep bevelled 3/4 granite top cap `□` (x=1..14, y=1..7) enclosing soot flue `■` (x=5..10, y=3..5)
    for y in range(1, 8):
        for x in range(1, 15):
            if (x in (1, 14) and y in (1, 7)):
                continue  # slightly chamfered outer granite corners!
            if x == 1 or y == 1:
                cv.set(x, y, cv.c("steel", 2))  # top/left sel-out contour
            elif x == 14 or y == 7:
                cv.set(x, y, cv.c("pavement", 0))  # right/bottom sel-out contour
            elif 5 <= x <= 10 and 3 <= y <= 5:
                # Deep soot-blackened rectangular flue well `■` (minL <= 50!)
                if y == 3 or x == 5:
                    cv.set(x, y, cv.c("kuro", 0))  # inner rim overhang shadow (L=19.0)
                else:
                    cv.set(x, y, cv.c("kuro", 1 if (x == 10 and y == 5) else 0))
            elif y == 2 and x < 13:
                cv.set(x, y, cv.c("coolwhite", 5 if x <= 9 else 4))  # bright sunlit granite rim (maxL > 220 >= 95!)
            elif x == 2 and y < 6:
                cv.set(x, y, cv.c("coolwhite", 4))
            elif y == 6:
                cv.set(x, y, cv.c("steel", 4 if x < 8 else 3))  # front bevel of granite slab
            else:
                # Granite slab joints at diagonals
                if (x == 4 and y == 2) or (x == 11 and y == 6):
                    cv.set(x, y, cv.c("steel", 3))
                else:
                    cv.set(x, y, cv.c("steel", 5 if x < 8 else 4))

    # Overhanging neck shadow collar (y=8, x=2..13)
    cv.hline(2, 13, 8, cv.c("pavement", 0))
    cv.set(3, 8, cv.c("steel", 1))
    cv.set(4, 8, cv.c("steel", 1))

    # Hand-laid rounded staggered river cobblestones (x=2..13, y=9..29) + mossy crevices!
    # Define explicit hand-sculpted rounded cobblestone courses so it looks 100% Reference-1!
    cobble_rows = [
        # (y_top, y_bot, [(x0, x1, ramp, hi_idx, mid_idx), ...])
        (9,  11, [(3, 6, "steel", 5, 4), (7, 10, "pavement", 4, 3), (11, 12, "steel", 3, 2)]),
        (12, 14, [(3, 4, "pavement", 4, 3), (5, 9, "steel", 5, 4), (10, 12, "pavement", 3, 2)]),
        (15, 17, [(3, 7, "steel", 5, 4), (8, 10, "moss", 3, 2), (11, 12, "steel", 3, 2)]),
        (18, 20, [(3, 5, "pavement", 4, 3), (6, 9, "steel", 4, 3), (10, 12, "steel", 3, 2)]),
        (21, 23, [(3, 6, "steel", 5, 4), (7, 10, "pavement", 3, 2), (11, 12, "pavement", 2, 1)]),
        (24, 26, [(3, 5, "moss", 3, 2), (6, 9, "steel", 4, 3), (10, 12, "steel", 3, 2)]),
        (27, 29, [(3, 7, "pavement", 4, 3), (8, 12, "steel", 3, 2)]),
    ]
    # Fill dark mortar matrix first
    for y in range(9, 30):
        for x in range(2, 14):
            if x == 2:
                cv.set(x, y, cv.c("steel", 1))
            elif x == 13 or y == 29:
                cv.set(x, y, cv.c("pavement", 0))
            else:
                cv.set(x, y, cv.c("steel", 1) if (x + y) % 3 != 0 else cv.c("pavement", 1))

    # Sculpt each rounded river cobble with top-left highlight & bottom-right shadow
    for yt_c, yb_c, stones in cobble_rows:
        for sx0, sx1, sramp, shi, smid in stones:
            for yy in range(yt_c, yb_c + 1):
                for xx in range(sx0, sx1 + 1):
                    # Round corners of wide cobbles
                    if (sx1 - sx0 >= 3) and yy == yb_c and xx == sx1:
                        cv.set(xx, yy, cv.c("steel", 1))
                    elif yy == yt_c and xx < sx1:
                        cv.set(xx, yy, cv.c(sramp, shi))
                    elif yy == yb_c:
                        cv.set(xx, yy, cv.c(sramp, max(1, smid - 1)))
                    else:
                        cv.set(xx, yy, cv.c(sramp, shi if xx == sx0 else smid))
    # Stepped lead roof-flashing skirt at base (y=30, x=2..13)
    cv.hline(2, 13, 30, cv.c("brick", 0))
    cv.hline(3, 12, 29, cv.c("pavement", 0))
    cv.save("addon_chimney_stone")

    # --------------------------------------------------------------------------
    # 21. addon_dormer_34 (`2x2t` = 32x32px, dormer_34 — ︿ valley + ╱╲ shakes + log cheek + 4-pane win)
    #     Positioned at y=0..25 so a full shingle course + roof eave fascia run cleanly beneath it!
    # --------------------------------------------------------------------------
    cv = reg("addon_dormer_34", "dormer_34", 2, 2)
    dcx = 15.5
    for x in range(2, 30):
        dx = int(round(abs(x - dcx)))
        yt = 0 + int(round(dx * 0.80))   # ︿ valley: apex y=0, eaves y=10
        yb = 10 + int(round(dx * 0.78))  # front rake: apex y=10, eaves y=20
        for y in range(yt, 25):
            if y == yt:
                # Soft burgundy valley tuck shadow into main cedar roof
                cv.set(x, y, cv.c("brick", 0) if x < dcx else cv.c("cha", 0))
            elif y < yb:
                # Dormer `╱ ╲` diagonal burgundy-cedar shakes + 2px ridge cap (x=15..16)
                if x == 2:
                    cv.set(x, y, cv.c("brick", 1))
                elif x == 29:
                    cv.set(x, y, cv.c("cha", 0))
                elif x == 15:
                    cv.set(x, y, cv.c("aka", 5 if y % 3 != 0 else 4))
                elif x == 16:
                    cv.set(x, y, cv.c("brick", 3 if y % 3 != 0 else 1))
                else:
                    d_sh = (y - int(round(dx * 0.78))) % 3
                    if x < 15:
                        cv.set(x, y, cv.c("brick", 2) if d_sh == 0 else cv.c("aka", 5 if d_sh == 2 else 4))
                    else:
                        cv.set(x, y, cv.c("brick", 0) if d_sh == 0 else cv.c("brick", 2 if d_sh == 2 else 1))
            elif y == yb:
                cv.set(x, y, cv.c("brick", 0) if x < dcx else cv.c("cha", 0))
            elif y == yb + 1:
                cv.set(x, y, cv.c("cedar", 6 if x < dcx else 4))
            elif y == yb + 2:
                cv.set(x, y, cv.c("cedar", 5) if x < dcx else cv.c("wood", 4))
            elif y <= 23:
                # Mini horizontal cabin-log pediment & cheeks inside dormer
                if x in (2, 3):
                    cv.set(x, y, cv.c("darkwood", 2) if x == 2 else cv.c("cedar", 4))
                elif x in (28, 29):
                    cv.set(x, y, cv.c("wood", 3) if x == 28 else cv.c("darkwood", 1))
                elif y == yb + 3:
                    cv.set(x, y, cv.c("darkwood", 1))
                else:
                    ry_dm = (y - 14) % 3
                    if ry_dm == 2:
                        cv.set(x, y, cv.c("darkwood", 2))
                    elif ry_dm == 0:
                        cv.set(x, y, cv.c("cedar", 4 if x < dcx else 3))
                    else:
                        cv.set(x, y, cv.c("wood", 4 if x < dcx else 3))
            else:
                # y == 24: Continuous cedar dormer base sill
                cv.set(x, y, cv.c("cedar", 5 if x < dcx else 4) if x not in (2, 29) else cv.c("darkwood", 2))

    # Symmetric 4-pane wooden cabin dormer window (x=10..20, y=15..23; x=15 splits 3px | 1px | 3px)
    cv.hline(9, 22, 23, cv.c("cedar", 6))
    cv.hline(9, 22, 24, cv.c("wood", 4))
    for y in range(15, 23):
        for x in range(10, 22):
            if y == 15:
                cv.set(x, y, cv.c("cedar", 6 if x <= 16 else 5) if 10 <= x <= 20 else cv.c("darkwood", 2))
            elif x == 10:
                cv.set(x, y, cv.c("cedar", 5))
            elif x == 20:
                cv.set(x, y, cv.c("wood", 4))
            elif x == 21:
                cv.set(x, y, cv.c("darkwood", 2))
            elif x in (11, 19):
                cv.set(x, y, cv.c("darkwood", 2 if x == 11 else 1))
            elif x == 15 or y == 19:
                cv.set(x, y, cv.c("cedar", 5 if (x == 15 and y == 19) else 4))
            else:
                glint = (x - 12 + y - 16) == 1 and y < 19
                warm = (y == 22 and x in (13, 17))
                cv.set(x, y, cv.c("glass", 5) if glint else (cv.c("cha", 3) if warm else cv.c("glass", 2 if x < 15 else 1)))
    # Soft burgundy roof drop-shadow directly beneath dormer sill at y=25 (x=3..28)
    cv.hline(3, 28, 25, cv.c("brick", 0))
    cv.save("addon_dormer_34")

    return defs


if __name__ == "__main__":
    import tempfile
    import sys

    sys.path.insert(0, str(ROOT / "harness/building-gen"))
    from building_gen.gates import verify_parts_collection
    from building_gen.palette import load_palette

    with tempfile.TemporaryDirectory() as td:
        out = Path(td)
        generated = generate_lodge_parts(out)
        pal = load_palette(PAL_PATH)
        errs, warns = verify_parts_collection(generated, out, pal)
        print(f"Generated {len(generated)} parts | errors={len(errs)} | warnings={len(warns)}")
        for e in errs:
            print("  ERROR:", e)
        sys.exit(1 if errs else 0)
