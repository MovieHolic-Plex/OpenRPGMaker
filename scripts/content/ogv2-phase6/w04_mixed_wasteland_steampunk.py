#!/usr/bin/env python3
"""OGv2 Phase 6 Worker P6-04 — Mixed Wasteland Props & Victorian-Steampunk Buildings (Pure 1-Pass).

Generates 2 `wasteland_ruins` outdoor props + 4 `steampunk_city` 3/4 architectural buildings
strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255,
pv=0, av=0, pure_black=0, zero English letters / zero Roman numerals):
  1. wl-ogv2-radio-beacon-mast.png    (48x64,  3x4) — Wasteland emergency radio mast & transceiver box
  2. wl-ogv2-caravan-water-trough.png (48x32,  3x2) — Wasteland galvanized water trough & supply crates
  3. sp-ogv2-bld-clockwork-tower.png  (64x128, 4x8) — Grand Steampunk Brass Clockwork Tower (dx=1..2)
  4. sp-ogv2-bld-airship-mooring.png  (96x112, 6x7) — Steampunk Airship Mooring Station (dx=2..3)
  5. sp-ogv2-bld-locomotive-depot.png (112x96, 7x6) — Victorian Brick Steam Engine Roundhouse (dx=3)
  6. sp-ogv2-bld-automaton-shop.png   (80x96,  5x6) — Steampunk Chronometer & Automaton Guild Shop (dx=2)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "scifi-ogv2-phase6" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


def rc(name: str, idx: int) -> Color:
    ramp = R[name]
    return ramp[max(0, min(len(ramp) - 1, idx))]


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and locked palette."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        if y < 0 or y >= self.h:
            return
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        row = self.buf[y]
        for x in range(xa, xb + 1):
            row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        if x < 0 or x >= self.w:
            return
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            self.buf[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: float, cy: float, r: float, c: Color) -> None:
        r2 = r * r
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.buf for px in row])
        im.save(path, "PNG")


# ---------------------------------------------------------------------------
# Shared Craft & Material Helpers
# ---------------------------------------------------------------------------


def _hash2(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


def draw_contact_shadow(
    cv: Canvas,
    x0: int,
    y_base: int,
    x1: int,
    right_ext: int = 2,
    y_top_right: int | None = None,
    warm: bool = False,
) -> None:
    c_deep = rc("ink", 0) if not warm else rc("soil", 0)
    c_edge = rc("kuro", 1) if not warm else rc("soil", 1)
    cv.hline(x0 + 1, x1 + right_ext - 1, y_base, c_deep)
    if y_base + 1 < cv.h:
        cv.hline(x0 + 2, x1 + right_ext, y_base + 1, c_edge)
    if y_top_right is not None:
        for y in range(y_top_right, y_base + 1):
            span = 1 if y < y_top_right + 8 else right_ext
            for dx in range(1, span + 1):
                cv.px(x1 + dx, y, c_deep if dx == 1 else c_edge)


def draw_brick_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    course_h: int = 4,
    soot: bool = False,
    seed: int = 17,
) -> None:
    """Victorian red-brick wall with top-left light, mortar lines, and optional soot warmth."""
    w = max(1, x1 - x0)
    h_tot = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        ry = y - y0
        row_i = ry // course_h
        in_r = ry % course_h
        stagger = (row_i % 2) * 3
        for x in range(x0, x1 + 1):
            rx = x - x0
            col_i = (rx + stagger) // 6
            in_c = (rx + stagger) % 6
            hv = _hash2(col_i, row_i, seed)
            grad = (rx * 100) // w
            if x == x0 or y == y0:
                c = rc("brick", 0)
            elif x == x1:
                c = rc("kuro", 1) if soot else rc("brick", 0)
            elif in_r == course_h - 1:
                # Mortar / shadow joint
                c = rc("stone", 2) if grad < 55 and not soot else rc("brick", 1)
            elif in_c == 0:
                c = rc("brick", 1) if grad > 45 else rc("brick", 2)
            else:
                base = 4 if grad < 32 else (3 if grad < 72 else 2)
                if hv > 200:
                    base = min(5, base + 1)
                elif hv < 45:
                    base = max(1, base - 1)
                if in_r == 0 and grad < 65:
                    base = min(5, base + 1)
                c = rc("brick", base)
                if soot and (ry > h_tot - 7 or ry < 4) and ((x + y) % 2 == 0 or hv < 90):
                    c = rc("cha", max(1, base - 1)) if hv % 2 == 0 else rc("ibushi", 1)
            cv.px(x, y, c)


def draw_riveted_iron_band(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, vertical: bool = False, brass_rivets: bool = False
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if vertical:
                if x == x0 or x == x1 or y == y0 or y == y1:
                    c = rc("kuro", 0)
                elif x == x0 + 1:
                    c = rc("kuro", 4)
                elif x == x1 - 1:
                    c = rc("kuro", 1)
                else:
                    c = rc("kuro", 2 if (y // 6) % 2 == 0 else 3)
            else:
                if y == y0 or y == y1 or x == x0 or x == x1:
                    c = rc("kuro", 0)
                elif y == y0 + 1:
                    c = rc("kuro", 4)
                elif y == y1 - 1:
                    c = rc("kuro", 1)
                else:
                    c = rc("kuro", 2)
            cv.px(x, y, c)
    riv_c = rc("yellow", 3) if brass_rivets else rc("steel", 4)
    if vertical and x1 - x0 >= 3:
        mid_x = (x0 + x1) // 2
        for ry in range(y0 + 2, y1 - 1, 5):
            cv.px(mid_x, ry, riv_c)
    elif not vertical and y1 - y0 >= 2:
        mid_y = (y0 + y1) // 2
        for rx in range(x0 + 2, x1 - 1, 5):
            cv.px(rx, mid_y, riv_c)


def draw_slate_roof_34(
    cv: Canvas,
    x_top_l: int,
    x_top_r: int,
    x_bot_l: int,
    x_bot_r: int,
    y0: int,
    y1: int,
    fishscale: bool = False,
    seed: int = 31,
) -> None:
    """3/4 pitched Victorian blue-grey slate roof with staggered shingles & top-left sun."""
    h = max(1, y1 - y0)
    for y in range(y0, y1 + 1):
        t = (y - y0) / h
        xl = int(round(x_top_l + (x_bot_l - x_top_l) * t))
        xr = int(round(x_top_r + (x_bot_r - x_top_r) * t))
        row_i = (y - y0) // 3
        in_r = (y - y0) % 3
        stagger = (row_i % 2) * 3
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            rx = x - xl
            grad = (rx * 100) // span
            col_i = (rx + stagger) // 5
            in_c = (rx + stagger) % 5
            hv = _hash2(col_i, row_i, seed)
            if x == xl or x == xr or y == y0 or y == y1:
                c = rc("kawara", 0)
            elif x == xl + 1:
                c = rc("kawara", 5)
            elif x == xr - 1:
                c = rc("kawara", 1)
            elif in_r == 2:
                if fishscale and in_c in (0, 4):
                    c = rc("kawara", 2 if grad < 60 else 1)
                else:
                    c = rc("kawara", 1 if grad > 55 else 2)
            elif in_c == 0:
                c = rc("kawara", 2 if grad < 50 else 1)
            else:
                idx = 4 if grad < 30 else (3 if grad < 70 else 2)
                if in_r == 0 and grad < 55:
                    idx += 1
                if hv > 215:
                    idx = min(6, idx + 1)
                elif hv < 35:
                    idx = max(1, idx - 1)
                c = rc("kawara", idx)
            cv.px(x, y, c)


def draw_pipe_v(cv: Canvas, x: int, y0: int, y1: int, w: int = 3, scheme: str = "brass") -> None:
    ramp = "yellow" if scheme == "brass" else ("orange" if scheme == "copper" else "steel")
    for y in range(y0, y1 + 1):
        flange = (y - y0) % 9 == 0 and y0 + 1 < y < y1 - 1
        xa = x - (1 if flange else 0)
        xb = x + w - 1 + (1 if flange else 0)
        for px_x in range(xa, xb + 1):
            rel = px_x - xa
            tot = max(1, xb - xa)
            if rel == 0 or rel == tot:
                c = rc(ramp, 0)
            elif rel == 1:
                c = rc(ramp, 4 if not flange else 5)
            else:
                c = rc(ramp, 2 if rel == tot - 1 else 3)
            cv.px(px_x, y, c)


def draw_pipe_h(cv: Canvas, x0: int, x1: int, y: int, h: int = 3, scheme: str = "brass") -> None:
    ramp = "yellow" if scheme == "brass" else ("orange" if scheme == "copper" else "steel")
    for x in range(x0, x1 + 1):
        flange = (x - x0) % 10 == 0 and x0 + 1 < x < x1 - 1
        ya = y - (1 if flange else 0)
        yb = y + h - 1 + (1 if flange else 0)
        for py in range(ya, yb + 1):
            rel = py - ya
            tot = max(1, yb - ya)
            if rel == 0 or rel == tot:
                c = rc(ramp, 0)
            elif rel == 1:
                c = rc(ramp, 4 if not flange else 5)
            else:
                c = rc(ramp, 2)
            cv.px(x, py, c)


def draw_brass_gear(
    cv: Canvas,
    cx: float,
    cy: float,
    r_out: float,
    r_rim: float,
    teeth: int = 8,
    phase: float = 0.0,
    scheme: str = "brass",
) -> None:
    ramp = "yellow" if scheme == "brass" else "orange"
    r_hole = max(1.8, r_rim * 0.48)
    for y in range(int(cy - r_out - 1), int(cy + r_out + 2)):
        for x in range(int(cx - r_out - 1), int(cx + r_out + 2)):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d > r_out + 0.35:
                continue
            ang = math.atan2(dy, dx) + phase
            tooth_wave = math.cos(ang * teeth)
            in_tooth = d <= r_rim or (d <= r_out and tooth_wave > 0.2)
            if not in_tooth:
                continue
            on_spoke = abs(math.sin(ang * 2.0)) < 0.28 or d <= 2.1
            if r_hole < d < r_rim - 1.4 and not on_spoke:
                continue
            light = (-dx - dy) / max(1.0, r_out * 1.4)
            if d >= r_out - 0.85 or (d >= r_rim - 0.6 and tooth_wave <= 0.2):
                c = rc(ramp, 1 if light < 0 else 2)
            elif d <= 1.3:
                c = rc(ramp, 5)
            else:
                idx = 4 if light > 0.25 else (3 if light > -0.25 else 2)
                if light > 0.55:
                    idx = 5
                c = rc(ramp, idx)
            cv.px(x, y, c)


def draw_steam_plume(cv: Canvas, blobs: list[tuple[int, int, int]]) -> None:
    """Crisp pixel-art billowing white/pewter steam puff with top-left light and non-black contour."""
    pts: set[tuple[int, int]] = set()
    for bx, by, br in blobs:
        for y in range(by - br - 1, by + br + 2):
            for x in range(bx - br - 1, bx + br + 2):
                if (x - bx) ** 2 + (y - by) ** 2 <= br * br + 1:
                    pts.add((x, y))
    if not pts:
        return
    min_x = min(p[0] for p in pts)
    min_y = min(p[1] for p in pts)
    max_x = max(p[0] for p in pts)
    max_y = max(p[1] for p in pts)
    span = max(1, (max_x - min_x) + (max_y - min_y))
    for x, y in pts:
        edge = any((x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        shade = ((x - min_x) + (y - min_y)) / span
        if edge:
            c = rc("coolwhite", 3) if shade < 0.35 else rc("ibushi", 3 if shade < 0.7 else 2)
        else:
            if shade < 0.28:
                c = rc("white", 6)
            elif shade < 0.52:
                c = rc("white", 5)
            elif shade < 0.76:
                c = rc("coolwhite", 4)
            else:
                c = rc("coolwhite", 2)
        cv.px(x, y, c)


def draw_sphere_tank(cv: Canvas, cx: int, cy: int, r: int, scheme: str = "copper") -> None:
    ramp = "orange" if scheme == "copper" else ("teal" if scheme == "verdigris" else "steel")
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            dx = x - cx
            dy = y - cy
            d2 = dx * dx + dy * dy
            if d2 > r * r + 1:
                continue
            d = math.sqrt(d2)
            if d >= r - 0.75:
                c = rc(ramp, 0)
            elif abs(dy) <= 1:
                # Equatorial riveted seam band
                c = rc("yellow", 3 if (x - cx) % 3 == 0 else 1) if scheme != "steel" else rc("steel", 2)
            else:
                lx = (dx + r * 0.38) / r
                ly = (dy + r * 0.38) / r
                ld = math.hypot(lx, ly)
                if ld < 0.32:
                    c = rc("rooftile", 6) if scheme == "copper" else rc(ramp, 5)
                elif ld < 0.68:
                    c = rc(ramp, 4)
                elif ld < 1.05:
                    c = rc(ramp, 3)
                elif ld < 1.38:
                    c = rc(ramp, 2)
                else:
                    c = rc(ramp, 1)
            cv.px(x, y, c)


# ---------------------------------------------------------------------------
# 1. wl-ogv2-radio-beacon-mast.png (48x64, 3x4 tiles)
# ---------------------------------------------------------------------------


def make_wl_radio_beacon_mast() -> Canvas:
    cv = Canvas(48, 64)

    # Grounded concrete/scrap foundation pad (3/4 top y=47..54, front curb y=55..59)
    draw_contact_shadow(cv, 5, 60, 42, right_ext=2, y_top_right=55, warm=True)
    for y in range(47, 55):
        indent = (54 - y) // 2
        xl, xr = 5 + indent, 42 - indent
        for x in range(xl, xr + 1):
            hv = _hash2(x, y, 5)
            if x == xl or y == 47:
                c = rc("concrete", 1)
            elif x == xr:
                c = rc("concrete", 0)
            else:
                idx = 4 if x < 24 else 3
                if hv > 210:
                    idx = 5
                elif hv < 40:
                    c = rc("soil", 3)
                    cv.px(x, y, c)
                    continue
                c = rc("concrete", idx)
            cv.px(x, y, c)
    # Front concrete slab face
    for y in range(55, 60):
        for x in range(5, 43):
            if x in (5, 42) or y == 59:
                c = rc("concrete", 0)
            elif y == 55:
                c = rc("concrete", 4 if x < 26 else 3)
            else:
                hv = _hash2(x, y, 9)
                c = rc("soil", 2) if hv < 55 else rc("concrete", 2 if x < 28 else 1)
            cv.px(x, y, c)
    # Cracks & rust bolts on pad
    cv.line(15, 50, 18, 53, rc("concrete", 1))
    cv.px(19, 56, rc("concrete", 0))
    cv.px(20, 57, rc("concrete", 0))

    # Back guy-wire anchors (back-left & back-right)
    cv.rect(8, 44, 10, 48, rc("steel", 1))
    cv.px(9, 44, rc("orange", 2))
    cv.rect(36, 44, 38, 48, rc("steel", 1))
    cv.px(37, 44, rc("orange", 2))

    # Back guy-wires (drawn behind mast & boxes)
    cv.line(20, 16, 9, 45, rc("steel", 2))
    cv.line(23, 16, 37, 45, rc("steel", 2))

    # Left battery crate & rusted fuel drum (x=7..19, y=42..56)
    # Rusted olive fuel/generator canister (x=7..13, y=43..55)
    for y in range(44, 56):
        for x in range(7, 14):
            if x in (7, 13) or y == 55:
                c = rc("moss", 0)
            elif y in (44, 49):
                c = rc("moss", 3 if x < 11 else 2)
            elif (x + y) % 5 == 0:
                c = rc("orange", 2)
            else:
                c = rc("moss", 2 if x < 10 else 1)
            cv.px(x, y, c)
    cv.hline(8, 12, 43, rc("moss", 4))
    cv.px(10, 42, rc("red", 3))  # cap

    # Salvaged battery box (x=12..19, y=46..56)
    cv.rect(12, 46, 19, 48, rc("cedar", 3))
    cv.frame(12, 46, 19, 56, rc("wood", 0))
    cv.rect(13, 49, 18, 55, rc("wood", 2))
    cv.hline(13, 18, 51, rc("steel", 2))
    cv.px(14, 46, rc("red", 4))     # + terminal
    cv.px(17, 46, rc("blue", 4))    # - terminal

    # Center-left Red/White/Rust Lattice Radio Mast (cx=21..22, y=8..53)
    # Base steel collar plate
    cv.rect(17, 50, 26, 53, rc("steel", 1))
    cv.hline(18, 25, 50, rc("steel", 4))
    cv.px(18, 52, rc("orange", 2))
    cv.px(25, 52, rc("orange", 2))

    # Lattice mast: alternating aviation red/rust & chipped cream bands every 7px
    for y in range(9, 51):
        taper = 0 if y >= 34 else (1 if y >= 18 else 2)
        xl = 18 + (taper // 2)
        xr = 25 - ((taper + 1) // 2)
        band_red = ((50 - y) // 7) % 2 == 0
        chord_l = rc("red", 3) if band_red else rc("cream", 5)
        chord_r = rc("brick", 2) if band_red else rc("cream", 2)
        chord_edge = rc("red", 0) if band_red else rc("stone", 0)
        if (y * 7) % 11 == 0:
            # Weathered rust patch
            chord_l = rc("orange", 3)
            chord_r = rc("brick", 3)
        # Back shadow strut in middle-right
        mid_b = (xl + xr) // 2 + 1
        if mid_b < xr:
            cv.px(mid_b, y, rc("kuro", 1))
        # Horizontal ring struts every 6px
        if (y - 9) % 6 == 0:
            cv.hline(xl, xr, y, chord_r)
            cv.px(xl + 1, y, chord_l)
        else:
            # X-diagonal cross bracing inside open lattice
            rel_y = (y - 9) % 6
            span_in = max(1, xr - xl - 2)
            dx_diag = int(round((rel_y / 5.0) * span_in))
            cv.px(xl + 1 + dx_diag, y, rc("brick", 3) if band_red else rc("cream", 3))
            cv.px(xr - 1 - dx_diag, y, rc("kuro", 2))
        # Main vertical corner chords
        cv.px(xl, y, chord_edge)
        if xl + 1 < xr:
            cv.px(xl + 1, y, chord_l)
        cv.px(xr, y, chord_edge)
        if xr - 1 > xl + 1:
            cv.px(xr - 1, y, chord_r)

    # Upper Yagi/dipole cross-arm (y=16..20, x=10..33)
    cv.hline(10, 33, 18, rc("steel", 2))
    cv.hline(11, 28, 17, rc("steel", 4))
    for rx in (11, 14, 17, 26, 29, 32):
        cv.vline(rx, 15, 21, rc("steel", 4 if rx < 22 else 2))
        cv.px(rx, 15, rc("orange", 4 if rx in (11, 32) else 3))

    # Side 3/4 Dish Receiver on left of mast (cx=14, cy=28, r=4)
    for dy in range(-4, 5):
        for dx in range(-4, 3):
            if dx * dx + dy * dy <= 17:
                c = rc("steel", 0) if dx == -4 or abs(dy) == 4 else (
                    rc("steel", 5) if dx + dy < -1 else rc("steel", 3 if dx < 0 else 2)
                )
                cv.px(15 + dx, 28 + dy, c)
    cv.line(15, 28, 11, 27, rc("orange", 3))
    cv.px(11, 27, rc("yellow", 4))

    # Emergency Transceiver Cabinet at right-front base (x=24..40, y=37..56)
    # 3/4 Sloped steel/olive top hood (y=37..42)
    for y in range(37, 43):
        xl = 25 if y == 37 else 24
        for x in range(xl, 41):
            if x in (xl, 40) or y == 37:
                c = rc("steel", 0)
            elif y == 38:
                c = rc("steel", 4 if x < 34 else 3)
            elif y == 42:
                c = rc("steel", 1)
            else:
                c = rc("moss", 3 if x < 33 else 2)
            cv.px(x, y, c)
    # Front transceiver instrument face (y=43..56, x=24..40)
    cv.rect(24, 43, 40, 56, rc("steel", 1))
    cv.frame(24, 43, 40, 56, rc("kuro", 0))
    cv.vline(25, 44, 55, rc("steel", 3))
    # Rust patches on cabinet corner
    cv.px(39, 44, rc("orange", 2))
    cv.px(38, 54, rc("brick", 3))
    cv.px(39, 54, rc("orange", 2))
    # Glowing green oscilloscope / frequency window (x=26..32, y=45..49) — zero letters!
    cv.rect(26, 45, 32, 49, rc("green", 0))
    cv.px(27, 47, rc("green", 4))
    cv.px(28, 46, rc("green", 5))
    cv.px(29, 48, rc("green", 5))
    cv.px(30, 46, rc("green", 4))
    cv.px(31, 47, rc("green", 5))
    # Analog meter & rotary tuning dial (x=34..38, y=45..49)
    cv.rect(34, 45, 38, 48, rc("cream", 5))
    cv.px(36, 47, rc("red", 3))
    cv.px(37, 46, rc("red", 4))
    # Indicator lamps & switches + lower louver vents
    cv.px(27, 51, rc("yellow", 5))
    cv.px(29, 51, rc("red", 4))
    cv.px(31, 51, rc("green", 4))
    cv.rect(34, 50, 37, 52, rc("yellow", 3))  # rotary brass knob
    cv.px(35, 50, rc("yellow", 5))
    for vy in (53, 55):
        cv.hline(26, 37, vy, rc("kuro", 0))

    # Coax power cables connecting battery -> mast -> transceiver
    cv.line(18, 48, 21, 49, rc("kuro", 0))
    cv.line(23, 45, 25, 41, rc("orange", 3))

    # Front guy-wires & turnbuckle anchors (front-left x=3..6, front-right x=41..44)
    cv.line(20, 18, 4, 53, rc("steel", 3))
    cv.line(20, 29, 5, 54, rc("steel", 2))
    cv.line(23, 18, 43, 53, rc("steel", 3))
    cv.line(23, 29, 42, 54, rc("steel", 2))
    # Turnbuckle sleeves in orange/brass
    cv.line(6, 49, 4, 53, rc("orange", 3))
    cv.line(41, 49, 43, 53, rc("orange", 3))
    cv.rect(3, 52, 6, 56, rc("steel", 1))
    cv.px(4, 52, rc("steel", 4))
    cv.rect(41, 52, 44, 56, rc("steel", 1))
    cv.px(42, 52, rc("steel", 4))

    # Blinking Amber Beacon at Mast Peak (cx=21..22, y=2..9)
    # Brass collar base
    cv.rect(19, 8, 24, 9, rc("yellow", 2))
    cv.hline(20, 23, 8, rc("yellow", 4))
    # Glowing Fresnel amber dome (x=19..24, y=4..7)
    cv.rect(20, 4, 23, 7, rc("orange", 4))
    cv.vline(19, 5, 7, rc("orange", 2))
    cv.vline(24, 5, 7, rc("orange", 2))
    cv.rect(20, 5, 22, 6, rc("yellow", 4))
    cv.px(21, 5, rc("yellow", 5))
    cv.px(21, 4, rc("yellow", 5))
    # Crisp pixel beacon flash rays (strictly opaque 255)
    cv.px(21, 2, rc("yellow", 5))
    cv.px(22, 2, rc("yellow", 4))
    cv.px(17, 5, rc("yellow", 5))
    cv.px(16, 5, rc("orange", 4))
    cv.px(26, 5, rc("yellow", 5))
    cv.px(27, 5, rc("orange", 4))
    cv.px(18, 3, rc("yellow", 4))
    cv.px(25, 3, rc("yellow", 4))

    return cv


# ---------------------------------------------------------------------------
# 2. wl-ogv2-caravan-water-trough.png (48x32, 3x2 tiles)
# ---------------------------------------------------------------------------


def make_wl_caravan_water_trough() -> Canvas:
    cv = Canvas(48, 32)

    # Contact shadows under trough & stacked supply crates
    draw_contact_shadow(cv, 3, 28, 45, right_ext=2, y_top_right=18, warm=True)

    # --- Right Side: Strapped Caravan Supply Crates (x=28..45, y=5..28) ---
    # Bottom heavy timber crate (x=29..45, y=13..27)
    # 3/4 plank top (y=13..17)
    for y in range(13, 18):
        for x in range(29, 46):
            if x in (29, 45) or y in (13, 17):
                c = rc("wood", 0)
            elif y == 15:
                c = rc("wood", 2)
            else:
                c = rc("cedar", 4 if x < 38 else 3)
            cv.px(x, y, c)
    # Front plank face (y=18..27)
    for y in range(18, 28):
        for x in range(29, 46):
            if x in (29, 45) or y == 27:
                c = rc("wood", 0)
            elif x in (30, 44) or y == 18:
                c = rc("wood", 4 if x < 39 else 2)
            elif abs((x - 30) - (y - 18) * 1.4) < 1.1:
                # Diagonal timber brace
                c = rc("cedar", 3)
            elif y in (21, 24):
                c = rc("wood", 1)
            else:
                c = rc("wood", 3 if x < 38 else 2)
            cv.px(x, y, c)
    # Iron corner plates on crate
    for cx_p, cy_p in ((29, 18), (44, 18), (29, 26), (44, 26)):
        cv.rect(cx_p, cy_p, cx_p + 1, cy_p + 1, rc("kuro", 2))

    # Upper olive-tarp ration bundle (x=31..43, y=5..14)
    for y in range(5, 15):
        indent = 2 if y == 5 else (1 if y == 6 else 0)
        xl, xr = 31 + indent, 43 - indent
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (5, 14):
                c = rc("moss", 0)
            elif y <= 8:
                c = rc("moss", 4 if x < 38 else 3)
            else:
                c = rc("moss", 2 if x < 38 else 1)
            cv.px(x, y, c)
    # Cinched orange/leather cargo strap + brass buckle across both crates (x=35..36 & 40..41)
    for sx in (34, 40):
        cv.vline(sx, 5, 27, rc("orange", 3))
        cv.vline(sx + 1, 5, 27, rc("orange", 2))
        cv.px(sx, 7, rc("orange", 4))
        cv.rect(sx, 19, sx + 1, 20, rc("yellow", 4))  # brass buckle

    # --- Left/Center: Galvanized Corrugated Water Trough (x=2..30, y=10..27) ---
    # Timber skid sleepers under trough
    cv.rect(6, 26, 9, 28, rc("wood", 1))
    cv.px(7, 26, rc("wood", 3))
    cv.rect(22, 26, 25, 28, rc("wood", 1))
    cv.px(23, 26, rc("wood", 3))

    # Front corrugated galvanized steel body (x=3..29, y=18..26)
    for y in range(18, 27):
        inset = 1 if y == 26 else 0
        xl, xr = 3 + inset, 29 - inset
        rib = (y - 18) % 3
        for x in range(xl, xr + 1):
            hv = _hash2(x, y, 41)
            if x in (xl, xr) or y == 26:
                c = rc("steel", 0)
            elif x == xl + 1:
                c = rc("steel", 4)
            elif x == xr - 1:
                c = rc("steel", 1)
            else:
                if hv < 32 and y >= 21:
                    # Wasteland rust streak
                    c = rc("orange", 2) if rib == 0 else rc("brick", 3)
                else:
                    base = 4 if rib == 0 else (3 if rib == 1 else 2)
                    if x > 20:
                        base = max(1, base - 1)
                    c = rc("steel", base)
            cv.px(x, y, c)
    # Vertical riveted seam & brass drain spigot on front
    cv.vline(16, 19, 25, rc("steel", 1))
    cv.px(17, 20, rc("steel", 5))
    cv.px(17, 23, rc("steel", 5))
    cv.rect(7, 23, 9, 24, rc("yellow", 3))
    cv.px(8, 22, rc("yellow", 5))
    cv.px(8, 25, rc("teal", 4))  # tiny water drip

    # 3/4 Top Rolled Steel Rim & Clear Shimmering Water Surface (x=2..30, y=11..18)
    for y in range(11, 19):
        dy_c = y - 14.5
        inset = 2 if y in (11, 18) else (1 if y in (12, 17) else 0)
        xl, xr = 2 + inset, 30 - inset
        for x in range(xl, xr + 1):
            on_outer = x in (xl, xr) or y in (11, 18)
            on_rim = x in (xl + 1, xr - 1) or y in (12, 17)
            if on_outer:
                c = rc("steel", 0 if y >= 15 or x == xr else 1)
            elif on_rim:
                c = rc("steel", 5 if (y == 12 and x < 22) or x == xl + 1 else 3)
            else:
                # 3/4 Water interior (y=13..16, x=4..28)
                if y == 13:
                    # Inner back trough shadow + mineral line
                    c = rc("teal", 1) if x % 5 != 0 else rc("orange", 2)
                else:
                    c = rc("glass", 3 if x < 18 else 2)
                    if (y == 14 and x in (8, 9, 10, 19, 20)) or (y == 15 and x in (13, 14, 15, 23, 24)):
                        c = rc("glass", 5)
                    if y == 14 and x == 9:
                        c = rc("glass", 6)
            cv.px(x, y, c)

    # Rusted Cast-Iron Hand Pump & Spout at Back-Left (x=5..11, y=2..13)
    cv.vline(6, 4, 11, rc("brick", 1))
    cv.vline(7, 4, 11, rc("brick", 3))
    cv.vline(8, 5, 11, rc("steel", 1))
    cv.rect(5, 4, 8, 5, rc("brick", 4))
    cv.px(6, 3, rc("brick", 2))
    # Gooseneck spout curving right into water + water splash
    cv.hline(8, 10, 7, rc("steel", 3))
    cv.px(10, 8, rc("steel", 2))
    cv.px(10, 10, rc("glass", 6))  # falling water drop
    cv.px(10, 12, rc("glass", 5))
    cv.px(9, 14, rc("glass", 6))   # ripple ring
    cv.px(11, 14, rc("glass", 6))
    # Red pump lever handle curving left-up
    cv.line(5, 5, 2, 8, rc("red", 3))
    cv.px(2, 9, rc("red", 1))

    # Front-right Blue/Steel Water Jerrycan leaning in front of crate (x=25..31, y=19..28)
    for y in range(20, 29):
        for x in range(25, 32):
            if x in (25, 31) or y in (20, 28):
                c = rc("blue", 0)
            elif x == 26 or y == 21:
                c = rc("blue", 4)
            elif x in (27, 29) and 22 <= y <= 26 and (x + y) % 2 == 0:
                # Stamped X-rib on jerrycan
                c = rc("blue", 3)
            else:
                c = rc("blue", 2 if x < 29 else 1)
            cv.px(x, y, c)
    cv.rect(26, 19, 28, 20, rc("steel", 4))
    cv.px(29, 19, rc("yellow", 4))  # brass cap

    return cv


# ---------------------------------------------------------------------------
# 3. sp-ogv2-bld-clockwork-tower.png (64x128, 4x8 tiles, dx=1..2)
# ---------------------------------------------------------------------------


def make_sp_clockwork_tower() -> Canvas:
    cv = Canvas(64, 128)

    # Contact shadow along stone base (dx=1..2 is x=16..47)
    draw_contact_shadow(cv, 6, 125, 57, right_ext=3, y_top_right=85)

    # Puffing steam from whistle finial (top-right y=1..10, x=34..49)
    draw_steam_plume(cv, [(36, 7, 2), (40, 5, 3), (45, 4, 2)])

    # --- 1) Steam Whistle Finial & Lantern Cupola (y=2..15, cx=31..32) ---
    cv.vline(31, 2, 13, rc("yellow", 4))
    cv.vline(32, 2, 13, rc("orange", 3))
    cv.px(31, 2, rc("yellow", 5))
    # Brass whistle cylinder & twin pressure bulbs
    cv.rect(29, 5, 34, 8, rc("yellow", 3))
    cv.frame(29, 5, 34, 8, rc("orange", 1))
    cv.px(30, 6, rc("yellow", 5))
    cv.rect(28, 11, 35, 14, rc("orange", 3))
    cv.hline(29, 34, 11, rc("yellow", 4))
    cv.hline(27, 36, 14, rc("teal", 1))

    # --- 2) 3/4 Verdigris-Copper Ribbed Dome & Gallery Roof (y=14..46) ---
    # 3/4 Verdigris dome (y=14..37, x=10..53)
    for y in range(14, 38):
        t = (y - 14) / 23.0
        half_w = int(round(5 + 16.5 * math.sin(t * math.pi * 0.52)))
        xl, xr = 31 - half_w, 32 + half_w
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            rx = x - xl
            u = (rx / span) * 2.0 - 1.0  # -1..+1
            if x in (xl, xr) or y == 14:
                c = rc("teal", 0)
            else:
                # Curved brass meridian ribs at u ~ -0.55, 0.0, +0.55
                is_rib = abs(u) < 0.06 or abs(abs(u) - 0.56) < 0.065
                if is_rib:
                    c = rc("yellow", 4 if u < 0.1 else 2) if y % 3 != 0 else rc("orange", 3)
                else:
                    light = -u * 0.65 + (0.35 - t * 0.5)
                    if light > 0.45:
                        c = rc("teal", 5) if (x + y) % 3 != 0 else rc("midori", 6)
                    elif light > 0.12:
                        c = rc("teal", 4)
                    elif light > -0.22:
                        c = rc("teal", 3) if (x + y) % 4 != 0 else rc("midori", 4)
                    else:
                        c = rc("teal", 2 if u < 0.72 else 1)
            cv.px(x, y, c)

    # Small brass dormer oculi on left & right of dome (y=25..31)
    for ox in (17, 46):
        cv.disc(ox, 28, 3.2, rc("yellow", 1))
        cv.disc(ox, 28, 2.2, rc("yellow", 4))
        cv.disc(ox, 28, 1.3, rc("glass", 5 if ox < 31 else 3))

    # 3/4 Projected Slate & Brass Balustrade Roof Deck (x=5..58, y=36..46)
    draw_slate_roof_34(cv, 9, 54, 5, 58, 36, 42, seed=51)
    # Wrought-iron & brass gallery railing along front of deck (y=39..43)
    cv.hline(6, 57, 39, rc("yellow", 4))
    cv.hline(6, 57, 40, rc("orange", 2))
    for bx in range(7, 57, 4):
        cv.vline(bx, 40, 42, rc("kuro", 1))
        cv.px(bx + 1, 39, rc("yellow", 5))
    # Riveted cast-iron cornice & corbels (y=43..46)
    draw_riveted_iron_band(cv, 5, 43, 58, 46, vertical=False, brass_rivets=True)

    # --- 3) Exposed Clockwork Chamber & Glowing Roman-Free Dial (y=47..82) ---
    # Flanking copper steam pipes on exterior edges
    draw_pipe_v(cv, 5, 47, 121, w=3, scheme="copper")
    draw_pipe_v(cv, 56, 47, 121, w=3, scheme="copper")
    # Heavy riveted iron corner piers
    draw_riveted_iron_band(cv, 8, 47, 12, 82, vertical=True, brass_rivets=True)
    draw_riveted_iron_band(cv, 51, 47, 55, 82, vertical=True, brass_rivets=True)

    # Deep recessed clockwork housing (x=13..50, y=47..81)
    for y in range(47, 82):
        for x in range(13, 51):
            c = rc("ink", 0) if (x + y) % 5 != 0 else rc("kuro", 1)
            cv.px(x, y, c)
    # Diagonal iron cross-girders inside chamber
    cv.line(13, 47, 50, 81, rc("kuro", 2))
    cv.line(50, 47, 13, 81, rc("kuro", 2))

    # Giant Interlocking Golden-Brass Gears visible behind & around the dial!
    draw_brass_gear(cv, 19.5, 55.5, r_out=8.5, r_rim=6.5, teeth=8, phase=0.2, scheme="copper")
    draw_brass_gear(cv, 44.0, 54.5, r_out=7.5, r_rim=5.8, teeth=8, phase=0.5, scheme="brass")
    draw_brass_gear(cv, 19.0, 73.0, r_out=7.5, r_rim=5.8, teeth=8, phase=0.4, scheme="brass")
    draw_brass_gear(cv, 43.5, 72.5, r_out=9.0, r_rim=7.0, teeth=10, phase=0.1, scheme="copper")
    # Central master gear wheel halo just wider than clock bezel
    draw_brass_gear(cv, 31.5, 64.0, r_out=15.2, r_rim=13.2, teeth=12, phase=0.26, scheme="brass")

    # Glowing Roman-Free Dial Clock Face (cx=31.5, cy=64.0, r=12)
    cx_d, cy_d = 31.5, 64.0
    for y in range(51, 78):
        for x in range(18, 46):
            dx = x - cx_d
            dy = y - cy_d
            d = math.hypot(dx, dy)
            if d > 12.6:
                continue
            if d >= 10.6:
                # Ornate riveted brass bezel
                light = (-dx - dy) / 16.0
                c = rc("orange", 1) if d >= 11.9 else rc("yellow", 5 if light > 0.35 else (4 if light > -0.15 else 2))
            elif d >= 9.6:
                c = rc("orange", 2)
            else:
                # Warm illuminated opal/amber glass face (Roman-free!)
                if 4.2 <= d <= 5.1:
                    # Delicate inner filigree brass ring
                    c = rc("yellow", 3 if (x + y) % 2 == 0 else 4)
                elif d < 4.2:
                    # Semi-translucent glowing center showing warm amber core
                    c = rc("yellow", 4 if (x + y) % 2 == 0 else 5)
                else:
                    c = rc("cream", 6 if d < 8.2 else 5)
            cv.px(x, y, c)

    # 12 Roman-Free Circular Dot/Stud Hour Markers (strictly single-pixel studs, ZERO numerals!)
    for hr in range(12):
        ang = hr * (math.pi / 6.0)
        mx = int(round(cx_d + 8.0 * math.sin(ang)))
        my = int(round(cy_d - 8.0 * math.cos(ang)))
        cv.px(mx, my, rc("kuro", 0) if hr % 3 == 0 else rc("orange", 2))
    # Crisp Dark-Iron Clock Hands (~10:10 angle) + Golden Center Pin
    cv.line(31, 64, 26, 60, rc("kuro", 0))
    cv.line(32, 64, 27, 60, rc("kuro", 1))
    cv.line(32, 64, 38, 58, rc("kuro", 0))
    cv.rect(31, 63, 32, 64, rc("yellow", 5))

    # Molded iron & brass cornice separating clock chamber from red-brick shaft (y=82..85)
    draw_riveted_iron_band(cv, 6, 82, 57, 85, vertical=False, brass_rivets=True)
    cv.hline(7, 56, 82, rc("yellow", 4))

    # --- 4) Red-Brick & Riveted Iron Shaft + Arched Brass Entrance (y=86..125) ---
    draw_brick_wall(cv, 11, 86, 52, 123, course_h=4, soot=True, seed=73)
    draw_riveted_iron_band(cv, 7, 86, 11, 123, vertical=True, brass_rivets=False)
    draw_riveted_iron_band(cv, 52, 86, 56, 123, vertical=True, brass_rivets=False)
    # Horizontal iron tie-band at y=100..101
    draw_riveted_iron_band(cv, 7, 100, 56, 101, vertical=False, brass_rivets=True)

    # Flanking narrow arched stained-amber windows (left x=13..18, right x=45..50, y=88..98)
    for wx0 in (13, 45):
        for y in range(88, 99):
            arch_in = 1 if y == 88 else 0
            for x in range(wx0 + arch_in, wx0 + 6 - arch_in):
                if x in (wx0 + arch_in, wx0 + 5 - arch_in) or y in (88, 98):
                    c = rc("kuro", 0)
                elif y == 93 or x == wx0 + 2:
                    c = rc("kuro", 2)
                else:
                    c = rc("yellow", 5 if y < 93 else 4) if (x + y) % 3 != 0 else rc("orange", 4)
                cv.px(x, y, c)
        cv.hline(wx0 - 1, wx0 + 6, 99, rc("stone", 4))

    # Flanking round brass steam pressure gauges at y=106..111
    for gx in (15, 48):
        cv.disc(gx, 108, 2.6, rc("yellow", 2))
        cv.disc(gx, 108, 1.6, rc("cream", 5))
        cv.px(gx, 108, rc("red", 3))
        cv.vline(gx, 111, 121, rc("yellow", 3))

    # Grand Arched Brass & Oak Entrance centered on dx=1..2 (x=16..47, portal x=19..44, y=97..124)
    for y in range(97, 124):
        for x in range(19, 45):
            dx = x - 31.5
            if y < 109:
                dy = y - 109
                d = math.hypot(dx, dy)
                if d > 13.0:
                    continue
                if d >= 11.4:
                    c = rc("orange", 0 if dx > 3 else 1)
                elif d >= 9.0:
                    c = rc("yellow", 5 if dx < -2 and dy < -4 else (4 if dx < 4 else 2))
                    if int(d) == 10 and (x + y) % 3 == 0:
                        c = rc("orange", 3)
                elif d >= 7.8:
                    c = rc("kuro", 0)
                else:
                    # Leaded brass fanlight with warm interior glow
                    spoke = abs(dx) < 0.8 or abs(abs(dx) - abs(dy)) < 1.0
                    c = rc("yellow", 2) if spoke else rc("yellow", 5 if d < 4.5 else 4)
                cv.px(x, y, c)
            else:
                # Brass portal jambs & double paneled oak doors (y=109..123)
                if x in (19, 44):
                    c = rc("orange", 1)
                elif x in (20, 21):
                    c = rc("yellow", 4 if x == 20 else 3)
                elif x in (42, 43):
                    c = rc("yellow", 2 if x == 42 else 1)
                elif x in (22, 41) or y == 109:
                    c = rc("wood", 0)
                elif x in (31, 32):
                    # Center door seam + brass handles
                    c = rc("yellow", 5) if y in (116, 117) else rc("wood", 0)
                else:
                    # Recessed oak door panels + upper brass grille window
                    in_panel = x in (25, 26, 27, 28, 35, 36, 37, 38)
                    if in_panel and 111 <= y <= 114:
                        c = rc("yellow", 4 if (x + y) % 2 == 0 else 2)
                    elif in_panel and 117 <= y <= 121:
                        c = rc("wood", 2 if x > 32 else 3)
                    else:
                        c = rc("cedar", 3 if x < 31 else 2)
                cv.px(x, y, c)

    # Brass keystone gear crest at top of portal arch (cx=31.5, cy=97)
    cv.rect(30, 95, 33, 98, rc("yellow", 4))
    cv.frame(30, 95, 33, 98, rc("orange", 1))
    cv.px(31, 96, rc("yellow", 5))

    # Stone plinth & entrance threshold steps spanning dx=1..2 (x=16..47)
    for x in range(6, 58):
        cv.px(x, 123, rc("stone", 4 if x < 36 else 3))
        cv.px(x, 124, rc("stone", 2 if x < 36 else 1))
    cv.rect(17, 123, 46, 125, rc("stone", 3))
    cv.hline(18, 45, 123, rc("stone", 5))
    cv.hline(17, 46, 125, rc("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# 4. sp-ogv2-bld-airship-mooring.png (96x112, 6x7 tiles, dx=2..3)
# ---------------------------------------------------------------------------


def make_sp_airship_mooring() -> Canvas:
    cv = Canvas(96, 112)

    # Contact shadow along base
    draw_contact_shadow(cv, 6, 108, 88, right_ext=3, y_top_right=66)

    # --- 1) 3/4 Riveted Iron & Conservatory Glass Roof (y=29..64, x=6..88) ---
    # 36px-tall clear 3/4 mansard/hipped station roof
    draw_slate_roof_34(cv, 14, 80, 6, 88, 29, 61, seed=89)
    # Raised riveted dark-iron roof ribs
    for rx_top, rx_bot in ((14, 6), (28, 23), (47, 47), (66, 71), (80, 88)):
        cv.line(rx_top, 29, rx_bot, 61, rc("kuro", 1))
        cv.line(rx_top + 1, 29, rx_bot + 1, 61, rc("kuro", 4))

    # Twin 3/4 vaulted conservatory glass skylights on roof (left & right of mast turret)
    for sk_l, sk_r in ((15, 36), (58, 79)):
        for y in range(34, 57):
            t = (y - 34) / 22.0
            xl = int(round(sk_l + (1 - t) * 2))
            xr = int(round(sk_r - (1 - t) * 2))
            for x in range(xl, xr + 1):
                if x in (xl, xr) or y in (34, 56):
                    c = rc("kuro", 0)
                elif (x - xl) % 5 == 0 or (y - 34) % 6 == 0:
                    c = rc("kuro", 2)
                else:
                    # Sky reflection diagonal gleam
                    diag = (x + y) % 11
                    if diag in (0, 1):
                        c = rc("glass", 6)
                    elif diag in (2, 3):
                        c = rc("glass", 5)
                    else:
                        c = rc("glass", 4 if y < 46 else 3)
                cv.px(x, y, c)
        # Brass skylight ridge cap
        cv.hline(sk_l + 2, sk_r - 2, 33, rc("yellow", 4))

    # Heavy riveted iron roof cornice & copper gutter (y=61..64)
    draw_riveted_iron_band(cv, 5, 61, 89, 64, vertical=False, brass_rivets=True)
    cv.hline(6, 88, 61, rc("orange", 3))

    # --- 2) Rooftop Turret, Tall Brass Mooring Mast & Copper Gangway (y=2..43) ---
    # Reinforced octagonal/square iron & brass rooftop mooring platform (x=38..57, y=28..44)
    cv.rect(38, 30, 57, 36, rc("steel", 3))
    cv.frame(38, 30, 57, 36, rc("kuro", 0))
    cv.hline(39, 56, 31, rc("steel", 5))
    draw_riveted_iron_band(cv, 37, 36, 58, 43, vertical=False, brass_rivets=True)

    # Diagonal steel mast guy-struts to roof
    cv.line(43, 18, 34, 38, rc("steel", 2))
    cv.line(52, 18, 61, 38, rc("steel", 2))

    # Tall Golden-Brass & Steel Lattice Mooring Mast (cx=47..48, y=3..35)
    for y in range(6, 35):
        w_half = 4 if y >= 22 else (3 if y >= 12 else 2)
        xl, xr = 47 - w_half, 48 + w_half
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                c = rc("orange", 1)
            elif x == xl + 1:
                c = rc("yellow", 4)
            elif x == xr - 1:
                c = rc("orange", 2)
            elif (y - 6) % 4 == 0:
                c = rc("yellow", 3)
            elif (x + y) % 3 == 0:
                c = rc("yellow", 2)
            else:
                c = rc("kuro", 1)
            cv.px(x, y, c)

    # Mooring Docking Nose-Cup & Beacon Ring at Mast Peak (y=2..9, x=41..54)
    cv.rect(41, 6, 54, 9, rc("yellow", 3))
    cv.frame(41, 6, 54, 9, rc("orange", 1))
    cv.hline(42, 53, 7, rc("yellow", 5))
    # Docking cone receiver + glowing sky-cyan/gold beacon
    cv.rect(45, 3, 50, 6, rc("orange", 3))
    cv.rect(46, 2, 49, 4, rc("glass", 5))
    cv.px(47, 2, rc("glass", 6))
    cv.px(48, 3, rc("yellow", 5))
    # Left brass anemometer / wind-vane arm (x=32..43, y=13..18)
    cv.hline(33, 44, 15, rc("yellow", 3))
    cv.disc(33, 15, 1.6, rc("orange", 4))
    cv.px(33, 14, rc("yellow", 5))
    cv.vline(37, 12, 16, rc("yellow", 4))
    cv.rect(38, 12, 41, 13, rc("red", 4))  # wind pennant

    # Cantilevered 3/4 Copper Boarding Gangway extending right (x=51..81, y=13..28)
    # Diagonal iron support truss underneath gangway
    cv.line(52, 27, 74, 21, rc("kuro", 1))
    cv.line(53, 28, 66, 21, rc("steel", 2))
    # 3/4 Copper deck planks (y=17..21, x=51..80)
    for y in range(17, 22):
        for x in range(51, 81):
            if y in (17, 21) or x == 80:
                c = rc("orange", 0)
            elif (x - 51) % 3 == 0:
                c = rc("orange", 2)
            else:
                c = rc("orange", 4 if y <= 18 else 3)
            cv.px(x, y, c)
    # Brass safety handrails & boarding portal tip
    cv.hline(52, 80, 13, rc("yellow", 5))
    cv.hline(52, 80, 14, rc("orange", 2))
    for gx in range(53, 81, 4):
        cv.vline(gx, 14, 17, rc("yellow", 3))
    cv.rect(79, 13, 81, 21, rc("yellow", 4))
    cv.px(80, 12, rc("glass", 6))  # docking lamp

    # --- 3) Station Hall Facade (y=65..107, x=22..88) ---
    draw_brick_wall(cv, 23, 65, 87, 96, course_h=4, soot=False, seed=61)
    # Dressed limestone quoins on right edge & lower ashlar plinth
    for y in range(65, 97):
        w_q = 5 if ((y - 65) // 4) % 2 == 0 else 3
        cv.rect(88 - w_q, y, 87, y, rc("stone", 3 if y % 4 != 3 else 1))
        cv.rect(23, y, 22 + w_q, y, rc("stone", 5 if y % 4 != 3 else 2))
    for y in range(96, 108):
        for x in range(23, 88):
            if y in (96, 107) or x in (23, 87):
                c = rc("stone", 1)
            elif y == 97:
                c = rc("stone", 5 if x < 60 else 4)
            elif (x + (y // 4) * 4) % 8 == 0 or y == 102:
                c = rc("stone", 2)
            else:
                c = rc("stone", 4 if x < 58 else 3)
            cv.px(x, y, c)

    # Right Wing Arched Ticket/Dispatch Bay Window & Compass Indicator (x=68..83, y=70..94)
    for y in range(70, 94):
        dx_w = 2 if y == 70 else (1 if y == 71 else 0)
        for x in range(68 + dx_w, 84 - dx_w):
            if x in (68 + dx_w, 83 - dx_w) or y in (70, 93):
                c = rc("kuro", 0)
            elif x in (69 + dx_w, 82 - dx_w) or y == 71:
                c = rc("yellow", 3)
            elif x == 75 or y in (78, 86):
                c = rc("kuro", 2)
            else:
                c = rc("yellow", 5 if y < 82 else 4) if (x + y) % 4 != 0 else rc("orange", 4)
            cv.px(x, y, c)
    cv.hline(67, 84, 94, rc("stone", 5))
    cv.hline(67, 84, 95, rc("stone", 2))

    # --- 4) Spherical Gas-Pressure Tanks on Left Wing (x=4..27, y=64..107) ---
    # Vertical copper feed pipe from tanks up to roof mooring mast
    draw_pipe_v(cv, 20, 44, 78, w=3, scheme="brass")
    draw_pipe_h(cv, 21, 42, 44, h=3, scheme="brass")
    # Steel girder cradle legs under tanks
    for lx in (6, 13, 20, 26):
        cv.vline(lx, 84, 107, rc("steel", 1))
        cv.vline(lx + 1, 84, 107, rc("steel", 3))
    cv.hline(5, 27, 98, rc("steel", 2))
    cv.rect(4, 105, 28, 107, rc("concrete", 2))
    cv.hline(5, 27, 105, rc("concrete", 4))

    # Upper large burnished-copper gas sphere (cx=14, cy=77, r=9)
    draw_sphere_tank(cv, 14, 77, 9, scheme="copper")
    # Lower front verdigris/brass auxiliary tank (cx=22, cy=92, r=7)
    draw_sphere_tank(cv, 22, 92, 7, scheme="verdigris")
    # Pressure dial gauge on front tank
    cv.disc(12, 93, 2.5, rc("yellow", 3))
    cv.disc(12, 93, 1.5, rc("cream", 6))
    cv.px(12, 93, rc("red", 3))

    # --- 5) Wrought-Iron & Glass Entrance Canopy + Doors on dx=2..3 (x=32..63) ---
    # 3/4 Sloped glass & wrought-iron marquee roof (x=29..66, y=71..84)
    for y in range(71, 83):
        t = (y - 71) / 11.0
        xl = int(round(31 - t * 2))
        xr = int(round(64 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (71, 82):
                c = rc("kuro", 0)
            elif (x - xl) % 6 == 0:
                c = rc("kuro", 2)
            else:
                c = rc("glass", 6 if (x + y) % 7 in (0, 1) else (5 if y < 77 else 4))
            cv.px(x, y, c)
    # Ornate wrought-iron & brass marquee valence (y=83..85)
    cv.rect(29, 83, 66, 85, rc("kuro", 1))
    for vx in range(30, 66, 3):
        cv.px(vx, 84, rc("yellow", 4))
        cv.px(vx + 1, 85, rc("kuro", 0))
    # Central brass airship-wheel medallion on canopy front (zero letters!)
    cv.disc(47.5, 81.5, 3.2, rc("yellow", 2))
    cv.disc(47.5, 81.5, 2.0, rc("yellow", 5))
    cv.px(47, 81, rc("orange", 3))

    # Wrought-iron canopy columns & warm brass lanterns flanking dx=2..3
    for cx_col in (31, 64):
        cv.vline(cx_col, 85, 106, rc("kuro", 1))
        cv.vline(cx_col + (1 if cx_col < 48 else -1), 85, 106, rc("kuro", 3))
    for lx_lamp in (34, 61):
        cv.rect(lx_lamp - 1, 88, lx_lamp + 1, 91, rc("yellow", 5))
        cv.hline(lx_lamp - 1, lx_lamp + 1, 87, rc("kuro", 1))

    # Double Arched Brass & Mahogany Station Doors (x=36..59, y=86..106)
    cv.rect(36, 86, 59, 106, rc("darkwood", 1))
    cv.frame(36, 86, 59, 106, rc("yellow", 3))
    # Transom glass fanlight strip (y=87..90)
    cv.rect(38, 87, 57, 90, rc("yellow", 4))
    for mx in range(41, 56, 4):
        cv.vline(mx, 87, 90, rc("yellow", 2))
    cv.hline(37, 58, 91, rc("yellow", 4))
    # Twin double-leaf doors (left pair 38..47, right pair 48..57)
    cv.vline(47, 92, 106, rc("darkwood", 0))
    cv.vline(48, 92, 106, rc("darkwood", 0))
    for dx0 in (39, 50):
        cv.rect(dx0, 93, dx0 + 6, 98, rc("glass", 4))
        cv.rect(dx0 + 1, 94, dx0 + 5, 97, rc("yellow", 5))
        cv.rect(dx0, 100, dx0 + 6, 104, rc("wood", 3))
        cv.hline(dx0, dx0 + 6, 105, rc("yellow", 3))  # brass kickplate
    cv.px(46, 99, rc("yellow", 5))
    cv.px(49, 99, rc("yellow", 5))

    # Stone station steps cleanly spanning dx=2..3 (x=32..63)
    cv.rect(32, 106, 63, 109, rc("stone", 3))
    cv.hline(33, 62, 106, rc("stone", 5))
    cv.hline(32, 63, 108, rc("stone", 2))
    cv.hline(32, 63, 109, rc("stone", 0))

    return cv


# ---------------------------------------------------------------------------
# 5. sp-ogv2-bld-locomotive-depot.png (112x96, 7x6 tiles, dx=3)
# ---------------------------------------------------------------------------


def make_sp_locomotive_depot() -> Canvas:
    cv = Canvas(112, 96)

    # Contact shadows flanking central rail track bed (dx=3 = x=48..63)
    draw_contact_shadow(cv, 6, 92, 46, right_ext=1, warm=False)
    draw_contact_shadow(cv, 65, 92, 105, right_ext=3, y_top_right=51, warm=False)

    # --- 1) Twin Puffing Brass Chimneys & Steam Plumes (y=1..28) ---
    draw_steam_plume(cv, [(31, 8, 2), (35, 5, 3), (41, 4, 3), (46, 3, 2)])
    draw_steam_plume(cv, [(84, 8, 2), (88, 5, 3), (94, 4, 3), (99, 3, 2)])

    for ch_x in (24, 77):
        # Fluted brass & soot-iron smokestack (width 9px, y=7..27)
        for y in range(9, 28):
            for x in range(ch_x, ch_x + 9):
                rel = x - ch_x
                if rel in (0, 8):
                    c = rc("kuro", 0)
                elif y in (13, 20):
                    c = rc("yellow", 4 if rel < 4 else 2)
                elif y < 12:
                    c = rc("kuro", 2 if rel < 4 else 1)  # soot rim
                else:
                    c = rc("orange", 4 if rel in (1, 2) else (3 if rel < 6 else 1))
                cv.px(x, y, c)
        # Flared brass crown lip at y=7..9
        cv.rect(ch_x - 1, 7, ch_x + 9, 9, rc("yellow", 3))
        cv.hline(ch_x, ch_x + 8, 7, rc("yellow", 5))
        cv.hline(ch_x - 1, ch_x + 9, 9, rc("orange", 1))

    # --- 2) 3/4 Slate Clerestory Monitor & Main Roundhouse Roof (y=15..51) ---
    # Upper 3/4 clerestory slate roof (x=18..93, y=15..25)
    draw_slate_roof_34(cv, 22, 89, 17, 94, 15, 25, seed=103)
    cv.hline(22, 89, 15, rc("teal", 3))  # verdigris copper ridge flashing
    cv.hline(22, 89, 16, rc("teal", 4))

    # Glowing Clerestory Lantern Window Strip (x=19..92, y=26..32)
    cv.rect(19, 26, 92, 32, rc("kuro", 1))
    for wx in range(21, 90, 5):
        cv.rect(wx, 27, wx + 2, 31, rc("yellow", 4))
        cv.px(wx, 27, rc("yellow", 5))
        cv.px(wx + 2, 31, rc("orange", 3))
    cv.hline(18, 93, 32, rc("kuro", 0))

    # Wide Lower 3/4 Slate Roof (x=4..107, y=33..48)
    draw_slate_roof_34(cv, 14, 97, 4, 107, 33, 48, seed=109)
    # Iron snow-guard rail & riveted roof ribs
    cv.hline(7, 104, 45, rc("kuro", 2))
    for rx_t, rx_b in ((28, 22), (45, 42), (66, 69), (83, 89)):
        cv.line(rx_t, 33, rx_b, 48, rc("kuro", 1))
    # Heavy cast-iron cornice & copper steam header pipe (y=48..51)
    draw_riveted_iron_band(cv, 4, 48, 107, 51, vertical=False, brass_rivets=True)
    draw_pipe_h(cv, 10, 101, 49, h=2, scheme="copper")

    # --- 3) Soot-Warmed Victorian Brick Facade & Buttress Piers (y=52..91) ---
    draw_brick_wall(cv, 6, 52, 105, 91, course_h=4, soot=True, seed=127)

    # Four bold projecting soot-brick piers with stone caps
    for px0 in (6, 32, 73, 99):
        draw_brick_wall(cv, px0, 52, px0 + 6, 91, course_h=4, soot=True, seed=px0 + 3)
        cv.vline(px0, 52, 91, rc("brick", 0))
        cv.vline(px0 + 1, 52, 91, rc("brick", 5))
        cv.vline(px0 + 6, 52, 91, rc("kuro", 1))
        # Dressed limestone pier cap & mid-band
        cv.rect(px0, 52, px0 + 6, 54, rc("stone", 4))
        cv.hline(px0, px0 + 6, 54, rc("stone", 1))
        cv.rect(px0, 71, px0 + 6, 72, rc("stone", 3))
        # Stone plinth foot
        cv.rect(px0, 88, px0 + 6, 91, rc("stone", 2))

    # Left & Right Cast-Iron Arched Workshop Windows (x=15..29 and x=82..96, y=57..82)
    for wx0 in (15, 82):
        w_cx = wx0 + 7.0
        for y in range(57, 83):
            for x in range(wx0, wx0 + 15):
                if y < 64:
                    if math.hypot(x - w_cx, y - 64) > 7.4:
                        continue
                on_border = x in (wx0, wx0 + 14) or y == 82 or (y < 64 and math.hypot(x - w_cx, y - 64) >= 6.1)
                on_mullion = x in (wx0 + 4, wx0 + 10) or y in (64, 70, 76)
                if on_border:
                    c = rc("kuro", 0)
                elif on_mullion:
                    c = rc("kuro", 2)
                else:
                    # Warm amber locomotive-forge glow inside
                    c = rc("yellow", 5 if y < 69 else 4) if (x + y) % 4 != 0 else rc("orange", 4)
                cv.px(x, y, c)
        cv.rect(wx0 - 1, 83, wx0 + 15, 84, rc("stone", 4))
        # Exterior brass/copper manifold pipe under side window
        draw_pipe_h(cv, wx0 + 1, wx0 + 13, 87, h=3, scheme="brass")

    # Central Brass Gear Medallion above Rail Arch (cx=55.5, cy=57.0) — zero text!
    draw_brass_gear(cv, 55.5, 57.0, r_out=5.2, r_rim=3.8, teeth=8, phase=0.2, scheme="brass")
    # Winged brass piston bars flanking gear medallion
    cv.hline(45, 50, 56, rc("yellow", 4))
    cv.hline(47, 50, 58, rc("orange", 3))
    cv.hline(61, 66, 56, rc("yellow", 4))
    cv.hline(61, 64, 58, rc("orange", 3))

    # --- 4) Wide Arched Cast-Iron Rail Bay & Steam Locomotive Front (dx=3, cx=55.5) ---
    # Bay spans x=39..72, y=62..92; dx=3 is x=48..63 right down the center!
    for y in range(62, 93):
        for x in range(39, 73):
            dx = x - 55.5
            if y < 74:
                dy = y - 74
                d = math.hypot(dx, dy * 1.35)
                if d > 17.2:
                    continue
                if d >= 14.0:
                    # Riveted cast-iron arch ring with soot crown
                    if d >= 16.0:
                        c = rc("kuro", 0)
                    elif int(d) == 15 and (x + y) % 3 == 0:
                        c = rc("yellow", 3)  # brass rivets
                    else:
                        c = rc("kuro", 4 if dx < -2 else 2)
                    cv.px(x, y, c)
                    continue
            else:
                if x in (39, 72):
                    cv.px(x, y, rc("kuro", 0))
                    continue
                if x in (40, 41):
                    cv.px(x, y, rc("kuro", 4 if x == 40 else 2))
                    continue
                if x in (70, 71):
                    cv.px(x, y, rc("kuro", 2 if x == 70 else 1))
                    continue
            # Deep roundhouse interior (x=42..69)
            cv.px(x, y, rc("ink", 0) if y < 86 else rc("pavement", 0))

    # Brass keystone at arch crown (x=54..57, y=61..64)
    cv.rect(54, 61, 57, 64, rc("yellow", 4))
    cv.frame(54, 61, 57, 64, rc("orange", 1))

    # Folded iron bi-fold bay doors inside jambs (x=42..45 and x=66..69, y=69..91)
    for fx0 in (42, 66):
        cv.rect(fx0, 70, fx0 + 3, 91, rc("steel", 1))
        cv.vline(fx0 + 1, 70, 91, rc("steel", 3))
        for hy in (74, 81, 88):
            cv.hline(fx0, fx0 + 3, hy, rc("yellow", 3))

    # Overhead brass gantry crane beam inside bay (y=68..69, x=45..66)
    cv.hline(45, 66, 68, rc("yellow", 3))
    cv.hline(45, 66, 69, rc("orange", 1))

    # Silhouette of parked Steam Locomotive Smokebox & Headlamp inside roundhouse (cx=55.5, cy=78)
    cv.disc(55.5, 78.5, 6.2, rc("kuro", 2))
    cv.disc(55.5, 78.5, 5.0, rc("kuro", 3))
    # Brass smokebox ring & central glowing amber headlamp
    for ang_i in range(12):
        a = ang_i * (math.pi / 6.0)
        cv.px(int(round(55.5 + 4.8 * math.cos(a))), int(round(78.5 + 4.8 * math.sin(a))), rc("yellow", 3))
    cv.disc(55.5, 76.0, 1.8, rc("yellow", 5))
    cv.px(55, 76, rc("white", 6))
    # Cowcatcher / red buffer beam at y=83..85
    cv.rect(49, 83, 62, 85, rc("red", 2))
    cv.hline(50, 61, 83, rc("red", 4))
    cv.px(50, 84, rc("steel", 5))
    cv.px(61, 84, rc("steel", 5))

    # Gravel Ballast, Timber Sleepers & Gleaming Steel Rails through dx=3 (x=48..63, y=86..95)
    for y in range(86, 96):
        for x in range(46, 66):
            hv = _hash2(x, y, 149)
            c = rc("pavement", 2 if hv > 140 else 1) if 47 <= x <= 64 else rc("pavement", 0)
            cv.px(x, y, c)
    # Horizontal timber rail ties
    for ty in (87, 90, 93):
        cv.hline(47, 64, ty, rc("wood", 2))
        cv.hline(48, 63, ty + 1, rc("wood", 0))
    # Twin steel rails at x=50..51 and x=60..61
    for rx_rail in (50, 60):
        cv.vline(rx_rail, 86, 95, rc("steel", 5))
        cv.vline(rx_rail + 1, 86, 95, rc("steel", 2))

    return cv


# ---------------------------------------------------------------------------
# 6. sp-ogv2-bld-automaton-shop.png (80x96, 5x6 tiles, dx=2)
# ---------------------------------------------------------------------------


def make_sp_automaton_shop() -> Canvas:
    cv = Canvas(80, 96)

    # Contact shadow along base (dx=2 = x=32..47)
    draw_contact_shadow(cv, 6, 92, 73, right_ext=3, y_top_right=41, warm=False)

    # Steam puff rising from right brass roof exhaust pipe (y=1..7, x=64..76)
    draw_steam_plume(cv, [(67, 6, 2), (71, 4, 3), (75, 3, 2)])

    # --- 1) 3/4 Mansard Slate-and-Copper Roof with Brass Steam Pipes (y=8..41) ---
    # Upper 3/4 oxidized verdigris-copper & slate flat deck (x=13..66, y=10..19)
    for y in range(10, 20):
        t = (y - 10) / 9.0
        xl = int(round(15 - t * 2))
        xr = int(round(64 + t * 2))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (10, 19):
                c = rc("teal", 0)
            elif x <= xl + 2 or x >= xr - 2 or y in (11, 18):
                c = rc("teal", 4 if x < 45 and y < 16 else 2)
            else:
                c = rc("kawara", 3 if (x + y) % 3 != 0 else 4)
            cv.px(x, y, c)
    # Ornate wrought-iron & brass roof cresting along top ridge (y=7..10, x=15..64)
    cv.hline(15, 64, 9, rc("kuro", 1))
    for cx_f in range(16, 65, 4):
        cv.vline(cx_f, 7, 9, rc("kuro", 2))
        cv.px(cx_f, 7, rc("yellow", 4))

    # Steep 3/4 Mansard Fish-Scale Slate Slope (x=5..74, y=20..39)
    draw_slate_roof_34(cv, 13, 66, 5, 74, 20, 39, fishscale=True, seed=163)
    # Verdigris-copper mansard corner hip-ribs & molded copper eaves
    cv.line(13, 20, 5, 39, rc("teal", 2))
    cv.line(14, 20, 6, 39, rc("teal", 4))
    cv.line(66, 20, 74, 39, rc("teal", 1))
    cv.line(65, 20, 73, 39, rc("teal", 3))
    cv.hline(5, 74, 39, rc("orange", 3))
    cv.hline(5, 74, 40, rc("orange", 1))

    # Twin Copper-Hooded Mansard Dormer Windows (left x=17..26, right x=53..62, y=23..36)
    for dx0 in (17, 53):
        # Arched verdigris copper hood
        cv.hline(dx0 + 2, dx0 + 7, 23, rc("teal", 4))
        cv.hline(dx0 + 1, dx0 + 8, 24, rc("teal", 3))
        cv.rect(dx0, 25, dx0 + 9, 36, rc("wood", 1))
        cv.frame(dx0 + 1, 26, dx0 + 8, 35, rc("yellow", 3))
        cv.rect(dx0 + 2, 27, dx0 + 7, 34, rc("yellow", 4))
        cv.vline(dx0 + 4, 27, 34, rc("wood", 1))
        cv.hline(dx0 + 2, dx0 + 7, 30, rc("wood", 1))
        cv.px(dx0 + 2, 27, rc("yellow", 5))
        cv.hline(dx0, dx0 + 9, 36, rc("stone", 4))

    # Central Rooftop Brass Astrolabe-Chronometer Guild Crest (cx=39.5, cy=29, zero letters!)
    cv.rect(35, 22, 44, 36, rc("darkwood", 1))
    cv.frame(35, 22, 44, 36, rc("yellow", 3))
    draw_brass_gear(cv, 39.5, 29.0, r_out=4.5, r_rim=3.3, teeth=8, phase=0.3, scheme="brass")
    cv.px(39, 29, rc("glass", 6))

    # Articulated Golden-Brass & Copper Steam Pipes along right roof & facade
    draw_pipe_v(cv, 65, 6, 21, w=3, scheme="brass")
    draw_pipe_h(cv, 62, 71, 18, h=2, scheme="copper")
    draw_pipe_v(cv, 70, 41, 89, w=3, scheme="brass")

    # --- 2) Upper Guild Workshop Story (y=41..63, x=7..72) ---
    # Cream plaster & carved dark-walnut timber framing
    for y in range(41, 64):
        for x in range(7, 72):
            if x in (7, 71) or y in (41, 63):
                c = rc("darkwood", 0)
            elif x in (8, 9, 32, 47, 69, 70) or y in (42, 62):
                c = rc("wood", 3 if x < 45 else 2)
            else:
                c = rc("cream", 4 if x < 42 else 3)
            cv.px(x, y, c)
    # Horizontal brass steam conduit pipe along belt course (y=61..63)
    draw_pipe_h(cv, 7, 71, 61, h=3, scheme="brass")

    # Upper Mullioned Brass-Casement Workshop Windows (left x=12..29, right x=50..66, y=45..58)
    for wx0, wx1 in ((12, 29), (50, 66)):
        cv.rect(wx0, 45, wx1, 58, rc("darkwood", 1))
        cv.frame(wx0 + 1, 46, wx1 - 1, 57, rc("yellow", 3))
        for x in range(wx0 + 2, wx1 - 1):
            for y in range(47, 57):
                if (x - wx0) % 5 == 0 or y == 52:
                    c = rc("darkwood", 2)
                else:
                    c = rc("glass", 4 if y < 52 else 3) if y < 53 else rc("yellow", 4 if (x + y) % 3 != 0 else 5)
                cv.px(x, y, c)
        cv.hline(wx0 - 1, wx1 + 1, 58, rc("wood", 4))

    # Central Hanging Pocket-Chronometer Trade Emblem on Wrought-Iron Bracket (cx=39.5, y=44..58, zero letters!)
    cv.hline(34, 45, 45, rc("kuro", 1))
    cv.px(36, 46, rc("yellow", 3))
    cv.px(43, 46, rc("yellow", 3))
    cv.disc(39.5, 52.0, 4.8, rc("orange", 2))
    cv.disc(39.5, 52.0, 3.8, rc("yellow", 4))
    cv.disc(39.5, 52.0, 2.5, rc("cream", 6))
    cv.line(39, 52, 39, 50, rc("kuro", 0))
    cv.line(39, 52, 41, 52, rc("kuro", 0))
    cv.rect(39, 46, 40, 47, rc("yellow", 5))  # pocket watch crown ring

    # --- 3) Carved Walnut & Brass Bay Windows + Central Oak Door (y=64..92, dx=2 = x=32..47) ---
    # Storefront walnut body (x=6..72, y=64..91)
    for y in range(64, 92):
        for x in range(6, 72):
            if x in (6, 71) or y == 91:
                c = rc("darkwood", 0)
            else:
                c = rc("darkwood", 3 if x < 42 else 2)
            cv.px(x, y, c)
    # Polished brass storefront frieze molding (y=64..66)
    cv.hline(7, 70, 64, rc("yellow", 4))
    cv.hline(7, 70, 65, rc("orange", 2))

    # Twin Projecting 3/4 Walnut & Brass Bay Windows (left x=8..30, right x=49..70, y=66..91)
    for side_i, (bx0, bx1) in enumerate(((8, 30), (49, 70))):
        # 3/4 Sloped verdigris-copper & brass bay canopy (y=66..70)
        for y in range(66, 71):
            in_x = 70 - y
            for x in range(bx0 + in_x, bx1 - in_x + 1):
                if y == 70:
                    c = rc("yellow", 4)
                elif x in (bx0 + in_x, bx1 - in_x):
                    c = rc("teal", 1)
                else:
                    c = rc("teal", 4 if x < (bx0 + bx1) // 2 else 3)
                cv.px(x, y, c)

        # Beveled 3-panel brass & walnut display window (y=71..84)
        cv.rect(bx0, 71, bx1, 84, rc("darkwood", 0))
        cv.frame(bx0 + 1, 71, bx1 - 1, 84, rc("yellow", 3))
        # Warm lit interior showcase backdrop
        cv.rect(bx0 + 2, 72, bx1 - 2, 83, rc("wood", 1))
        cv.hline(bx0 + 2, bx1 - 2, 82, rc("cedar", 4))  # velvet/oak display shelf

        if side_i == 0:
            # Left Bay Display: Golden Interlocking Gearwork & Brass Pendulum Chronometer
            draw_brass_gear(cv, bx0 + 7.5, 77.5, r_out=4.2, r_rim=3.0, teeth=7, phase=0.1, scheme="brass")
            draw_brass_gear(cv, bx0 + 14.5, 79.0, r_out=3.2, r_rim=2.2, teeth=6, phase=0.4, scheme="copper")
            # Glass bell-jar chronometer on right of left bay
            cv.rect(bx0 + 17, 74, bx0 + 19, 81, rc("glass", 4))
            cv.vline(bx0 + 18, 75, 79, rc("yellow", 5))
            cv.px(bx0 + 17, 74, rc("glass", 6))
        else:
            # Right Bay Display: Clockwork Brass Automaton Bust & Coiled Copper Mainspring
            # Automaton shoulders & head (bx0+6..bx0+12, y=73..81)
            cv.rect(bx0 + 6, 78, bx0 + 12, 81, rc("orange", 3))
            cv.hline(bx0 + 7, bx0 + 11, 78, rc("yellow", 4))
            cv.rect(bx0 + 7, 73, bx0 + 11, 77, rc("yellow", 4))
            cv.px(bx0 + 8, 75, rc("glass", 6))   # glowing cyan-glass automaton eye
            cv.px(bx0 + 10, 75, rc("yellow", 5))  # glowing amber eye
            cv.px(bx0 + 9, 73, rc("yellow", 5))
            # Golden gear & copper coil beside automaton
            draw_brass_gear(cv, bx0 + 16.0, 77.5, r_out=3.6, r_rim=2.5, teeth=6, phase=0.2, scheme="brass")

        # Vertical brass bay mullions (3-facet 3/4 bay illusion) + glass glint
        cv.vline(bx0 + 4, 71, 84, rc("yellow", 2))
        cv.vline(bx1 - 4, 71, 84, rc("yellow", 2))
        cv.line(bx0 + 2, 75, bx0 + 5, 72, rc("glass", 6))

        # Carved walnut wainscoting & brass vent grille below bay (y=85..91)
        cv.rect(bx0, 85, bx1, 91, rc("wood", 2))
        cv.frame(bx0, 85, bx1, 91, rc("darkwood", 0))
        cv.rect(bx0 + 3, 87, bx1 - 3, 89, rc("yellow", 2))
        for gx in range(bx0 + 4, bx1 - 3, 2):
            cv.px(gx, 88, rc("kuro", 0))

    # Central Carved Oak & Brass Guild Door on dx=2 (x=32..47, y=67..92)
    cv.rect(32, 67, 47, 91, rc("darkwood", 1))
    cv.frame(32, 67, 47, 91, rc("yellow", 3))
    # Arched leaded-glass transom above door (y=68..72)
    cv.rect(34, 68, 45, 72, rc("yellow", 4))
    cv.px(35, 69, rc("yellow", 5))
    cv.vline(39, 68, 72, rc("darkwood", 1))
    cv.vline(40, 68, 72, rc("darkwood", 1))
    cv.hline(33, 46, 73, rc("yellow", 4))

    # Warm honey-oak door leaf (x=34..45, y=74..90) with circular brass gear window
    for y in range(74, 91):
        for x in range(34, 46):
            if x in (34, 45) or y == 90:
                c = rc("wood", 1)
            elif y >= 89:
                c = rc("yellow", 3)  # brass kickplate
            else:
                c = rc("floorwood", 4 if x < 40 else 3)
            cv.px(x, y, c)
    # Circular brass porthole window on oak door
    cv.disc(39.5, 79.0, 3.0, rc("yellow", 3))
    cv.disc(39.5, 79.0, 1.8, rc("yellow", 5))
    cv.px(39, 79, rc("orange", 3))
    # Recessed lower oak panel + brass lever handle
    cv.frame(36, 84, 43, 87, rc("floorwood", 1))
    cv.rect(43, 82, 44, 83, rc("yellow", 5))

    # Twin warm brass wall-lanterns flanking door jambs
    for lx in (31, 48):
        cv.rect(lx, 73, lx, 76, rc("yellow", 5))
        cv.px(lx, 72, rc("kuro", 1))
        cv.px(lx, 77, rc("orange", 3))

    # Flagstone plinth & centered stone doorstep spanning dx=2 (x=32..47)
    cv.hline(6, 71, 91, rc("stone", 2))
    cv.rect(32, 91, 47, 93, rc("stone", 4))
    cv.hline(33, 46, 91, rc("stone", 5))
    cv.hline(32, 47, 93, rc("stone", 1))

    return cv


# ---------------------------------------------------------------------------
# Entrypoint & Strict Verification
# ---------------------------------------------------------------------------


SPRITES = [
    ("wl-ogv2-radio-beacon-mast.png", (48, 64), make_wl_radio_beacon_mast),
    ("wl-ogv2-caravan-water-trough.png", (48, 32), make_wl_caravan_water_trough),
    ("sp-ogv2-bld-clockwork-tower.png", (64, 128), make_sp_clockwork_tower),
    ("sp-ogv2-bld-airship-mooring.png", (96, 112), make_sp_airship_mooring),
    ("sp-ogv2-bld-locomotive-depot.png", (112, 96), make_sp_locomotive_depot),
    ("sp-ogv2-bld-automaton-shop.png", (80, 96), make_sp_automaton_shop),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    for filename, expected_size, builder in SPRITES:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: size {(cv.w, cv.h)} != {expected_size}"
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {filename:34s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
