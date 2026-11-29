#!/usr/bin/env python3
"""Shared Beodeul-standard pixel-art toolkit locked strictly to fable-city.json."""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/wizarding-ogv2-v4/buildings_and_props"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int]] = []
        for hx in hex_list:
            hx_clean = hx.lstrip("#")
            rgb = (int(hx_clean[0:2], 16), int(hx_clean[2:4], 16), int(hx_clean[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in ramp {name}"
            cols.append(rgb)
            allowed.add(rgb)
        ramps[name] = cols
    return ramps, allowed


RAMPS, ALLOWED_RGB = load_palette()


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    arr = RAMPS[ramp]
    idx_clamped = max(0, min(len(arr) - 1, idx))
    r, g, b = arr[idx_clamped]
    return (r, g, b, 255)


def h2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer hash in 0..255 without random state."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFF)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if col is None:
            return
        if 0 <= x < self.w and 0 <= y < self.h:
            if col[3] == 0:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                rgb = (col[0], col[1], col[2])
                assert rgb in ALLOWED_RGB, f"Off-palette RGB {rgb}"
                self.px[x, y] = (col[0], col[1], col[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        """Inclusive rectangle [x0..x1, y0..y1]."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out_path = OUT_DIR / filename
        self.im.save(out_path)
        return out_path


# ---------------------------------------------------------------------------
# Architectural Material Helpers (Beodeul 3/4 Standard)
# ---------------------------------------------------------------------------

def draw_slate_roof(
    cv: Canvas,
    x_top_l: int,
    x_top_r: int,
    y_top: int,
    x_bot_l: int,
    x_bot_r: int,
    y_bot: int,
    ramp: str = "kawara",
    accent_ramp: str | None = None,
    seed: int = 1,
    course_h: int = 4,
    tile_w: int = 4,
) -> None:
    """
    Draw a deep 3/4 pitched slate/shingle roof top plane with staggered courses,
    subtle top-to-bottom lighting gradient, ridge cap, and crisp dark eaves.
    """
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span_y
        xl = round(x_top_l + (x_bot_l - x_top_l) * t)
        xr = round(x_top_r + (x_bot_r - x_top_r) * t)
        course = (y - y_top) // course_h
        ry = (y - y_top) % course_h
        stagger = (course % 2) * (tile_w // 2)

        for x in range(xl, xr + 1):
            # Edge border
            if x == xl or x == xr:
                cv.set(x, y, c("ink", 1))
                continue
            if y == y_top:
                cv.set(x, y, c("ink", 1))
                continue
            if y == y_top + 1:
                # Ridge cap highlight
                cv.set(x, y, c(ramp, 5 if (x + course) % 4 != 0 else 3))
                continue
            if y == y_bot:
                cv.set(x, y, c("ink", 0))
                continue
            if y == y_bot - 1:
                cv.set(x, y, c(ramp, 1))
                continue

            tx = (x + stagger) % tile_w
            hv = h2d(x // tile_w + course * 7, course, seed)
            use_ramp = accent_ramp if (accent_ramp and hv < 52) else ramp

            # Light slightly brighter toward upper-left of roof plane
            light_bias = 1 if (t < 0.42 and x < (xl + xr) // 2 + 8) else 0
            if tx == 0:
                idx = 1  # vertical joint between slates
            elif ry == course_h - 1:
                idx = 1 if (x + course) % 3 != 0 else 2  # bottom overlap shadow of course
            elif ry == 0:
                idx = 4 + light_bias if hv > 90 else 3 + light_bias
            else:
                idx = 3 + light_bias if hv > 110 else 2 + light_bias
            cv.set(x, y, c(use_ramp, idx))


def draw_snow_drift_patch(
    cv: Canvas,
    cx: int,
    y_base: int,
    half_w: int,
    thickness: int = 3,
    seed: int = 10,
) -> None:
    """Grounded, cohesive snow drift resting on roof courses or eaves (zero stray pixels)."""
    for dx in range(-half_w, half_w + 1):
        x = cx + dx
        frac = 1.0 - (abs(dx) / max(1, half_w + 1)) ** 1.7
        h_here = max(1, round(thickness * frac + (0.4 if h2d(x, y_base, seed) > 150 else 0.0)))
        for dy in range(h_here):
            y = y_base - dy
            if dy == 0:
                # Underside cool shadow resting on slate
                cv.set(x, y, c("coolwhite", 2))
            elif dy == h_here - 1:
                # Sunlit snow crest
                cv.set(x, y, c("white", 6 if dx <= 2 else 5))
            else:
                cv.set(x, y, c("coolwhite", 4 if dx > 3 else 5))


def draw_eaves_snow_garland(
    cv: Canvas,
    x0: int,
    x1: int,
    y_eaves: int,
    seed: int = 20,
    top_outline: bool = False,
) -> None:
    """Continuous, natural snowbank along roof eaves or ridge with optional crisp silhouette rim."""
    for x in range(x0, x1 + 1):
        wave = (h2d(x // 3, y_eaves, seed) % 3)  # 0..2
        h_snow = 2 + (1 if wave == 2 else 0)
        for dy in range(h_snow):
            y = y_eaves - dy
            if dy == 0:
                cv.set(x, y, c("coolwhite", 2))
            elif dy == h_snow - 1:
                cv.set(x, y, c("white", 6 if x % 5 != 0 else 5))
            else:
                cv.set(x, y, c("coolwhite", 5))
        if top_outline:
            cv.set(x, y_eaves - h_snow, c("kawara", 2))
        # Subtle icicle tooth at eaves every ~7-9px (attached directly to eaves, never floating!)
        if not top_outline and h2d(x, y_eaves + 1, seed + 3) > 228 and x0 + 3 < x < x1 - 3:
            cv.set(x, y_eaves + 1, c("coolwhite", 4))
            if h2d(x, y_eaves + 2, seed + 5) > 160:
                cv.set(x, y_eaves + 2, c("glass", 5))


def draw_projecting_gable_34(
    cv: Canvas,
    cx: int,
    y_ridge_join: int,
    y_peak: int,
    y_eaves: int,
    half_w: int,
    roof_ramp: str = "kawara",
    wall_ramp: str = "cream",
    trim_ramp: str = "darkwood",
    snow: bool = True,
    seed: int = 33,
) -> None:
    """
    True Beodeul 3/4 projecting front gable (`requireGableFront`):
    - Vertical ridge spine from `y_ridge_join` down to `y_peak` (`x = cx`), showing the 3/4 roof top!
    - West-facing roof cheek (`x < cx`) lit, East-facing roof cheek (`x > cx`) in shadow,
      bounded by diagonal roof valleys meeting the main roof!
    - Sloped bargeboards from `(cx, y_peak)` to `(cx - half_w, y_eaves)` and `(cx + half_w, y_eaves)`
      enclosing the recessed gable wall tympanum.
    """
    # 1) 3/4 Gable Roof Cheeks (between y_ridge_join and y_eaves, outside the front triangle)
    total_drop = max(1, y_eaves - y_peak)
    ridge_len = max(2, y_peak - y_ridge_join)

    for y in range(y_ridge_join, y_eaves + 1):
        # Outer valley width expands from 1px at y_ridge_join to half_w + 2 at y_eaves
        t_full = (y - y_ridge_join) / max(1, y_eaves - y_ridge_join)
        outer_hw = max(1, round(1 + (half_w + 1) * t_full))

        if y < y_peak:
            # Above front peak: both cheeks meet at vertical ridge spine x = cx!
            for dx in range(-outer_hw, outer_hw + 1):
                x = cx + dx
                if abs(dx) == outer_hw:
                    cv.set(x, y, c("ink", 1))  # valley seam
                elif dx == 0:
                    # Vertical ridge spine receding northward!
                    cv.set(x, y, c(roof_ramp, 6 if not snow else 7))
                    if snow:
                        cv.set(x, y, c("white", 6))
                elif dx < 0:
                    # Lit west roof slope of gable
                    idx = 4 if (y % 3 != 0) else 3
                    if snow and abs(dx) <= 2:
                        cv.set(x, y, c("coolwhite", 5))
                    else:
                        cv.set(x, y, c(roof_ramp, idx))
                else:
                    # Shaded east roof slope of gable
                    idx = 2 if (y % 3 != 0) else 1
                    if snow and abs(dx) <= 1:
                        cv.set(x, y, c("coolwhite", 3))
                    else:
                        cv.set(x, y, c(roof_ramp, idx))
        else:
            # Below y_peak: front triangle opens up; roof cheeks flank the bargeboards!
            t_tri = (y - y_peak) / total_drop
            tri_hw = round(half_w * t_tri)
            # Left cheek + bargeboard
            for dx in range(-outer_hw, -tri_hw + 1):
                x = cx + dx
                if dx == -outer_hw:
                    cv.set(x, y, c("ink", 1))
                elif dx >= -tri_hw - 1:
                    cv.set(x, y, c("white", 6) if snow else c(trim_ramp, 4))
                else:
                    cv.set(x, y, c(roof_ramp, 4 if y % 3 else 3))
            # Right cheek + bargeboard
            for dx in range(tri_hw, outer_hw + 1):
                x = cx + dx
                if dx == outer_hw:
                    cv.set(x, y, c("ink", 1))
                elif dx <= tri_hw + 1:
                    cv.set(x, y, c("coolwhite", 4) if snow else c(trim_ramp, 2))
                else:
                    cv.set(x, y, c(roof_ramp, 2 if y % 3 else 1))

            # Fill gable tympanum wall inside (-tri_hw + 1 .. tri_hw - 1)
            for dx in range(-tri_hw + 1, tri_hw):
                x = cx + dx
                if y == y_peak + 1 or abs(dx) == tri_hw - 1:
                    # Under-bargeboard dark trim shadow
                    cv.set(x, y, c(trim_ramp, 1))
                else:
                    hv = h2d(x, y, seed)
                    shade = 4 if dx <= 0 else 3
                    if hv < 45:
                        shade -= 1
                    cv.set(x, y, c(wall_ramp, max(1, shade)))


def draw_stone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "stone",
    mortar_idx: int = 1,
    course_h: int = 4,
    block_w: int = 7,
    seed: int = 50,
) -> None:
    """Weathered Scottish dressed/rubble stone masonry matching Beodeul church & cottage walls."""
    for y in range(y0, y1 + 1):
        ry = (y - y0) % course_h
        course = (y - y0) // course_h
        stagger = (course % 2) * (block_w // 2 + 1)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, c("ink", 0))
                continue
            bx = (x - x0 + stagger) // block_w
            rx = (x - x0 + stagger) % block_w
            hv = h2d(bx, course, seed)
            # Mortar lines
            if ry == course_h - 1 or rx == 0:
                cv.set(x, y, c(ramp, mortar_idx))
            else:
                base = 3 + (hv % 3)  # 3, 4, 5
                # Subtle top highlight on stone block, darker right/bottom
                if ry == 0 and rx < block_w - 1:
                    idx = min(len(RAMPS[ramp]) - 1, base + 1)
                elif rx == block_w - 1 or ry == course_h - 2:
                    idx = max(1, base - 1)
                else:
                    idx = base
                # Slight darkening right under eaves (top 2px of wall)
                if y <= y0 + 1:
                    idx = max(1, idx - 2)
                cv.set(x, y, c(ramp, idx))


def draw_plaster_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "cream",
    seed: int = 77,
) -> None:
    """Warm weathered lime-plaster facade with subtle age mottling and eaves shadow."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, c("ink", 0))
                continue
            hv = h2d(x // 2, y // 2, seed)
            idx = 4 if hv > 85 else 3
            if hv > 215:
                idx = 5
            if y <= y0 + 1:
                idx = max(1, idx - 2)
            elif x > (x0 + x1) // 2 + 10:
                idx = max(2, idx - 1)
            cv.set(x, y, c(ramp, idx))


def draw_chimney(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    ramp: str = "brick",
    snow_cap: bool = True,
) -> None:
    """
    3/4 Beodeul-style brick/stone chimney rising out of the pitched roof slope
    (call AFTER draw_slate_roof so its base sits in the roof slates with lead flashing & shadow!).
    """
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == y0:
                cv.set(x, y, c("ink", 1))
            elif y == y1:
                # Lead flashing & shadow where chimney meets roof slates
                cv.set(x, y, c("ink", 0))
            elif y == y1 - 1:
                cv.set(x, y, c("steel", 2 if x < x1 - 2 else 1))
            else:
                # 3/4 side shading: right 2px darker east cheek
                is_right = x >= x1 - 2
                ry = (y - y0) % 3
                if ry == 0:
                    idx = 1 if is_right else 2
                else:
                    idx = 2 if is_right else (4 if (x + y) % 3 else 5)
                cv.set(x, y, c(ramp, idx))
    # Subtle east drop-shadow cast onto roof tiles beside chimney
    for sy in range(max(y0 + 5, y1 - 6), y1 + 1):
        cv.set(x1 + 1, sy, c("ink", 1))
    # Chimney corbel cap + crisp rim + clay pot (zero floating smoke!)
    cv.hline(x0 - 1, x1 + 1, y0 + 2, c("stone", 2))
    if snow_cap:
        cv.hline(x0 - 1, x1 + 1, y0 + 1, c("white", 6))
        cv.hline(x0 - 1, x1 + 1, y0, c("kawara", 2))
    else:
        cv.hline(x0 - 1, x1 + 1, y0 + 1, c("stone", 5))
        cv.hline(x0 - 1, x1 + 1, y0, c("ink", 1))
    pot_x = x0 + w // 2 - 1
    if y0 - 2 >= 1:
        cv.rect(pot_x, y0 - 2, pot_x + 2, y0, c("brick", 3))
        cv.set(pot_x, y0 - 1, c("brick", 5))
        cv.hline(pot_x, pot_x + 2, y0 - 2, c("ink", 1))


def draw_mullioned_window(
    cv: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    frame_ramp: str = "darkwood",
    warm: bool = True,
    sill_snow: bool = False,
) -> None:
    """Warm amber-lit mullioned shop/cottage window with sill and lintel."""
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    # Lintel & projecting sill
    cv.hline(x0 - 1, x1 + 1, y0 - 1, c(frame_ramp, 2))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, c("stone", 4))
    cv.hline(x0 - 1, x1 + 1, y1 + 2, c("ink", 1))
    if sill_snow:
        cv.hline(x0, x1, y1 + 1, c("white", 5))

    # Outer frame
    cv.rect(x0, y0, x1, y1, c("ink", 0))
    for y in range(y0 + 1, y1):
        for x in range(x0 + 1, x1):
            if warm:
                # Warm cozy interior glow gradient
                dist = abs(x - (x0 + x1) / 2) + abs(y - (y0 + y1) / 2)
                if dist < 2.2:
                    col = c("yellow", 5)
                elif y < (y0 + y1) // 2:
                    col = c("yellow", 4)
                else:
                    col = c("orange", 4)
            else:
                col = c("glass", 3 if y > (y0 + y1) // 2 else 4)
            cv.set(x, y, col)

    # Mullions
    mx = (x0 + x1) // 2
    my = (y0 + y1) // 2
    if w >= 7:
        cv.vline(mx, y0 + 1, y1 - 1, c(frame_ramp, 1))
    if h >= 7:
        cv.hline(x0 + 1, x1 - 1, my, c(frame_ramp, 1))
    # Tiny specular glint in top-left pane
    cv.set(x0 + 1, y0 + 1, c("cream", 6) if warm else c("coolwhite", 5))


def draw_lantern(cv: Canvas, x: int, y: int) -> None:
    """Tiny iron wall lantern with warm amber pane."""
    cv.set(x, y - 1, c("ink", 0))
    cv.set(x, y, c("ink", 1))
    cv.set(x, y + 1, c("yellow", 5))
    cv.set(x, y + 2, c("orange", 4))
    cv.set(x, y + 3, c("ink", 0))
