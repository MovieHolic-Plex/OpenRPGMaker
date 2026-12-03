#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V34) — Occult-Zombie Rooftop Shacks & Shamanic Structures.

Handcrafted 3/4 top-down RPG pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/occult-zombie.json` (`pv=0`, `av=0`, `#000000=0`),
featuring material-specific dark contours (`ramp[0]`), top-left directional lighting,
2-tone opaque ground contact shadows, and pure graphic Mode-1 pictograms (ZERO text/letters).

Generates 4 Occult-Zombie Pieces:
  1. oz-f18-bld-rooftop-survivor-shack.png (6x5 = 96x80px, type: building,  signSlot: dx=1, dy=2, w=4, h=1)
  2. oz-f18-bld-bamboo-hermit-hut.png      (6x6 = 96x96px, type: building,  signSlot: dx=2, dy=3, w=2, h=1)
  3. oz-f18-str-crimson-hongsalmun.png     (5x5 = 80x80px, type: structure, central passage x=24..55, y=36..79 alpha=0)
  4. oz-f18-str-overpass-barricade.png     (6x4 = 96x64px, type: structure)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "occult-zombie" / "ogv2-f180" / "meta_v34.json"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas locked to palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[Color] = []
        for row in self.px:
            flat.extend(row)
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Reusable Detail Primitives
# ---------------------------------------------------------------------------


def draw_sandbag(
    cv: Canvas, cx: int, cy: int, w: int = 11, h: int = 5, seed: int = 1
) -> None:
    """Draw a 3/4 burlap sandbag with top-left sunlit crown, seam tie, and shadow."""
    x0 = cx - w // 2
    x1 = x0 + w - 1
    y0 = cy - h // 2
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        ry = (y - y0) / max(1, h - 1)
        inset = 1 if (y in (y0, y1)) else 0
        for x in range(x0 + inset, x1 - inset + 1):
            is_edge = (
                x == x0 + inset
                or x == x1 - inset
                or y == y0
                or y == y1
            )
            if is_edge:
                cv.p(x, y, C("soil", 0 if (y == y1 or x == x1 - inset) else 1))
            else:
                n = _hnoise(x, y, seed) % 5
                if ry < 0.38:
                    tone = 4 if (x < cx and n != 0) else 3
                    cv.p(x, y, C("yellow", tone))
                elif ry < 0.72:
                    cv.p(x, y, C("yellow", 3 if n > 1 else 2))
                else:
                    cv.p(x, y, C("soil", 2 if x < cx else 1))
    # Center seam stitch / cinched neck detail
    if w >= 9 and h >= 5:
        cv.p(x1 - 2, cy, C("soil", 1))
        cv.p(cx, y0 + 1, C("straw", 4))


def draw_sandbag_stack(
    cv: Canvas, x0: int, y_base: int, cols: int, rows: int, bag_w: int = 10, seed: int = 7
) -> None:
    """Draw a staggered multi-course 3/4 sandbag parapet."""
    # Back/upper courses first, front/lower courses overwrite cleanly (painter's order)
    for r in range(rows - 1, -1, -1):
        cy = y_base - r * 3
        row_cols = cols - (1 if r == rows - 1 and cols >= 3 else 0)
        stagger = (r % 2) * (bag_w // 2)
        for c in range(row_cols):
            cx = x0 + bag_w // 2 + c * (bag_w - 1) + stagger
            draw_sandbag(cv, cx, cy, w=bag_w, h=5, seed=seed + r * 13 + c * 5)


def draw_old_tire_34(cv: Canvas, cx: int, cy: int) -> None:
    """Draw an old black rubber car tire lying flat on a 3/4 roof (`11x8` px)."""
    for dy in range(-3, 5):
        for dx in range(-5, 6):
            # 3/4 foreshortened ellipse
            d = math.hypot(dx / 5.2, (dy - 0.3) / 3.6)
            if d > 1.05:
                continue
            x, y = cx + dx, cy + dy
            hole = math.hypot(dx / 2.2, (dy - 0.1) / 1.4)
            if hole < 0.95:
                # Inner shadow rim inside tire hole
                cv.p(x, y, C("ink", 0) if dy <= 0 else C("blue", 1))
            elif d > 0.84:
                # Outer tire contour + drop shadow on bottom-right
                cv.p(x, y, C("kuro", 0) if (dy >= 2 or dx >= 3) else C("asphalt", 0))
            else:
                # Rubber tread top & sidewall with diagonal tread notches
                tread = (dx + dy) % 2 == 0
                if dy <= -1 and dx <= 1:
                    cv.p(x, y, C("asphalt", 4 if tread else 3))
                elif dy <= 1:
                    cv.p(x, y, C("asphalt", 3 if tread else 2))
                else:
                    cv.p(x, y, C("asphalt", 1 if tread else 0))


def draw_hazard_chevron_strip(
    cv: Canvas, x0: int, x1: int, y0: int, y1: int, period: int = 8
) -> None:
    """Draw pure 45-degree yellow/dark hazard chevron stripes (ZERO text)."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            phase = (x + y) % period
            is_yellow = phase < (period // 2)
            if is_yellow:
                if y == y0:
                    cv.p(x, y, C("cha", 7))
                elif y == y1:
                    cv.p(x, y, C("cha", 5))
                else:
                    cv.p(x, y, C("cha", 6) if phase > 0 else C("yellow", 4))
            else:
                cv.p(x, y, C("kuro", 1 if y == y0 else 0))


def draw_solar_panel_34(
    cv: Canvas, x0: int, y0: int, x1: int, y1: int, cols: int = 3, rows: int = 2
) -> None:
    """Draw a tilted 3/4 photovoltaic solar panel with aluminum frame & cell busbars."""
    # Drop shadow under frame
    cv.rect(x0 + 1, y0 + 2, x1 + 1, y1 + 1, C("kuro", 0))
    # Outer dark steel contour
    cv.rect(x0, y0, x1, y1, C("steel", 0))
    # Brushed aluminum frame bevel (top-left lit)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C("steel", 6))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C("steel", 5))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C("steel", 3))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, C("steel", 2))

    ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    iw = max(1, ix1 - ix0 + 1)
    ih = max(1, iy1 - iy0 + 1)
    for y in range(iy0, iy1 + 1):
        for x in range(ix0, ix1 + 1):
            rx = x - ix0
            ry = y - iy0
            # Silver cell divider grid lines
            is_vgrid = any(
                rx == round(c * iw / cols) for c in range(1, cols)
            )
            is_hgrid = any(
                ry == round(r * ih / rows) for r in range(1, rows)
            )
            if is_vgrid or is_hgrid:
                cv.p(x, y, C("coolwhite", 3))
                continue
            # Diagonal sky reflection sheen across deep navy-cyan silicon cells
            diag = rx + ry * 2
            if diag in (7, 8, 9, 24, 25):
                cv.p(x, y, C("glass", 5))
            elif diag in (6, 10, 23, 26):
                cv.p(x, y, C("glass", 4))
            elif (rx + ry) % 5 == 0:
                cv.p(x, y, C("glass", 2))
            else:
                cv.p(x, y, C("glass", 1 if ry > ih // 2 else 2))


# ---------------------------------------------------------------------------
# 1. oz-f18-bld-rooftop-survivor-shack (6x5 = 96x80, building)
#    signSlot: {"dx": 1, "dy": 2, "w": 4, "h": 1} -> x=16..79, y=32..47
# ---------------------------------------------------------------------------


def build_rooftop_survivor_shack() -> Canvas:
    cv = Canvas(96, 80)

    # 1) 2-Tone Opaque Ground Contact Shadow (`y=71..78`)
    for y in range(71, 79):
        for x in range(4, 94):
            if y >= 76 and (x < 7 or x > 92):
                continue
            cv.p(x, y, C("pavement", 0) if (y >= 77 or x >= 91) else C("asphalt", 0))

    # Concrete rooftop parapet curb / foundation slab (`x=7..88, y=70..75`)
    cv.rect(7, 70, 88, 75, C("concrete", 0))
    cv.hline(8, 87, 71, C("concrete", 4))
    cv.hline(8, 87, 72, C("concrete", 3))
    cv.hline(8, 87, 73, C("concrete", 2))
    cv.hline(8, 87, 74, C("pavement", 1))
    # Weathered green octapbang urethane waterproof floor strip peeking at threshold
    for x in range(10, 86):
        if _hnoise(x, 75, 11) % 3 != 0:
            cv.p(x, 75, C("midori", 2 if x < 55 else 1))

    # 2) Right 3/4 Recessed Side Wall (`x=81..88, y=28..71`) for true 3/4 box volume
    for y in range(28, 72):
        for x in range(81, 89):
            if x == 88 or y == 71:
                cv.p(x, y, C("steel", 0))
            elif (x - 81) % 3 == 0:
                cv.p(x, y, C("steel", 1))
            else:
                cv.p(x, y, C("ibushi", 2 if y < 48 else 1))

    # 3) Main Front Wall (`x=9..81, y=31..71`): Corrugated Metal + Plywood Patchwork
    for y in range(31, 72):
        for x in range(9, 82):
            if x in (9, 81) or y == 71:
                cv.p(x, y, C("steel", 0))
                continue
            # Left bay (`x=10..43`) = nailed plywood over corrugated tin
            if x < 44 and y >= 48:
                plank_row = (y - 48) // 6
                if (y - 48) % 6 == 0:
                    cv.p(x, y, C("wood", 1))
                else:
                    n = _hnoise(x // 3, y, 31 + plank_row) % 4
                    tone = 4 if (x < 28 and n > 0) else (3 if n > 1 else 2)
                    cv.p(x, y, C("cha", tone))
            else:
                # Galvanized corrugated metal wall ribs (vertical 4px pitch)
                rib = (x - 10) % 4
                n = _hnoise(x, y // 4, 41) % 6
                if rib == 0:
                    cv.p(x, y, C("steel", 2))
                elif rib == 1:
                    cv.p(x, y, C("ibushi", 5 if y < 56 else 4))
                elif rib == 2:
                    cv.p(x, y, C("ibushi", 4 if n > 0 else 3))
                else:
                    # Subtle rust patches near rivets/seams
                    if n == 0 and y > 54:
                        cv.p(x, y, C("cha", 3))
                    else:
                        cv.p(x, y, C("steel", 3))

    # Timber corner & center structural studs (`x=10..11`, `x=43..44`, `x=79..80`)
    for sx in (10, 43, 79):
        cv.vline(sx, 32, 70, C("wood", 1))
        cv.vline(sx + 1, 32, 70, C("wood", 3 if sx < 60 else 2))

    # Under-eave cast shadow across top of wall (`y=31..33`)
    cv.hline(9, 88, 31, C("kuro", 0))

    # 4) Mode-1 Rescue Pictogram Banner at exact `signSlot` (`x=16..79, y=32..47`, 64x16)
    # ZERO text ("SOS" forbidden!) — Signal-Flare 8-Point Star + Radio-Wave Rescue Arcs
    cv.rect(16, 32, 79, 47, C("steel", 0))
    # Riveted steel outer fascia frame (`x=17..78, y=33..46`)
    cv.hline(17, 78, 33, C("steel", 5))
    cv.hline(17, 78, 46, C("steel", 2))
    cv.vline(17, 33, 46, C("steel", 4))
    cv.vline(78, 33, 46, C("steel", 2))
    # Corner hazard gussets (pure 2px diagonal corner clips)
    for gx, gy in ((18, 34), (77, 34), (18, 45), (77, 45)):
        cv.p(gx, gy, C("cha", 6))

    # High-contrast dark slate-navy canvas field (`x=18..77, y=34..45`)
    for y in range(34, 46):
        for x in range(18, 78):
            if (x, y) in ((18, 34), (77, 34), (18, 45), (77, 45)):
                continue
            weave = (x + y) % 2
            if y in (34, 45) or x in (18, 77):
                cv.p(x, y, C("ink", 0))
            else:
                cv.p(x, y, C("navy", 1 if (weave == 0 and y < 41) else 0))

    # Left mini radio tower antenna icon (`x=21..25, y=36..44`)
    cv.p(23, 36, C("aka", 7))
    cv.p(23, 37, C("red", 4))
    cv.vline(23, 38, 43, C("coolwhite", 4))
    cv.line(23, 39, 21, 44, C("steel", 5))
    cv.line(23, 39, 25, 44, C("steel", 4))
    cv.hline(22, 24, 42, C("steel", 4))

    # Concentric Radio-Wave Rescue Arcs `(((` on left & `)))` on right around center `(47, 39)`
    cx_star, cy_star = 47, 39
    for y in range(35, 45):
        dy = y - cy_star
        for r_idx, rad in enumerate((9.2, 13.0, 16.8)):
            inside = rad * rad - (dy * 1.45) ** 2
            if inside <= 1.0:
                continue
            dx_arc = int(round(math.sqrt(inside)))
            arc_col = C("glass", 6 if r_idx == 0 else 5) if abs(dy) <= 2 else C("yellow", 4)
            shadow_col = C("blue", 2)
            # Left arc `(`
            lx = cx_star - dx_arc
            if 27 <= lx <= 40:
                cv.p(lx, y, arc_col)
                cv.p(lx + 1, y, shadow_col)
            # Right arc `)`
            rx = cx_star + dx_arc
            if 54 <= rx <= 67:
                cv.p(rx, y, arc_col)
                cv.p(rx - 1, y, shadow_col)

    # Central 8-Point Signal-Flare Star Pictogram (`cx=47, cy=39`)
    # Outer crimson halo glow
    for dy in range(-5, 6):
        for dx in range(-6, 7):
            dist = math.hypot(dx, dy)
            if 2.2 <= dist <= 4.3 and (abs(dx) <= 1 or abs(dy) <= 1 or abs(dx) == abs(dy)):
                cv.p(cx_star + dx, cy_star + dy, C("red", 3))
    # Cardinal long flare rays
    cv.hline(cx_star - 6, cx_star + 6, cy_star, C("aka", 6))
    cv.vline(cx_star, cy_star - 5, cy_star + 5, C("aka", 6))
    cv.p(cx_star - 6, cy_star, C("red", 4))
    cv.p(cx_star + 6, cy_star, C("red", 4))
    cv.p(cx_star, cy_star - 5, C("red", 4))
    cv.p(cx_star, cy_star + 5, C("red", 4))
    # Diagonal 45-degree star rays
    for d in (-3, -2, -1, 1, 2, 3):
        col = C("aka", 7) if abs(d) == 1 else (C("aka", 5) if abs(d) == 2 else C("red", 4))
        cv.p(cx_star + d, cy_star + d, col)
        cv.p(cx_star + d, cy_star - d, col)
    # Incandescent white-hot flare core (`3x3`)
    cv.rect(cx_star - 1, cy_star - 1, cx_star + 1, cy_star + 1, C("aka", 7))
    cv.p(cx_star, cy_star, C("white", 6))

    # Right upward rescue flare chevron arrow (`x=70..75, y=36..43`, pure arrow shape)
    for d in range(3):
        cv.p(72 - d, 36 + d, C("aka", 7 if d == 0 else 6))
        cv.p(72 + d, 36 + d, C("aka", 7 if d == 0 else 5))
        cv.p(72 - d, 40 + d, C("red", 4 if d < 2 else 3))
        cv.p(72 + d, 40 + d, C("red", 4 if d < 2 else 3))
    cv.vline(72, 37, 43, C("aka", 6))

    # 5) Barricaded Shuttered Window (`x=22..40, y=50..63`) with Warm Interior Lantern Glow
    cv.rect(22, 50, 40, 63, C("darkwood", 0))
    cv.rect(23, 51, 39, 62, C("wood", 2))
    # Recessed window glass + warm survivor candle/lantern glow inside
    for y in range(52, 62):
        for x in range(24, 39):
            dist = math.hypot(x - 31, y - 58)
            if dist < 3.0:
                cv.p(x, y, C("aka", 7))
            elif dist < 5.2:
                cv.p(x, y, C("aka", 5))
            elif dist < 7.5:
                cv.p(x, y, C("cha", 3))
            else:
                cv.p(x, y, C("glass", 0))
    # Nailed wooden barricade boards crisscrossing the window
    for x in range(21, 42):
        y_top = 52 + (x - 21) // 6
        cv.p(x, y_top, C("wood", 0))
        cv.p(x, y_top + 1, C("cha", 6))
        cv.p(x, y_top + 2, C("cha", 4))
        cv.p(x, y_top + 3, C("wood", 1))

        y_bot = 60 - (x - 21) // 7
        cv.p(x, y_bot, C("wood", 0))
        cv.p(x, y_bot + 1, C("cedar", 5))
        cv.p(x, y_bot + 2, C("cedar", 3))
    # Silver nail heads
    for nx, ny in ((23, 53), (39, 56), (23, 61), (39, 59)):
        cv.p(nx, ny, C("steel", 6))

    # 6) Reinforced Heavy Iron Door (`x=46..63, y=49..71`)
    cv.rect(46, 49, 63, 71, C("steel", 0))
    cv.rect(47, 50, 62, 70, C("steel", 4))
    cv.rect(48, 51, 61, 70, C("steel", 3))
    # Recessed upper & lower armor panels + X stiffener ribs
    cv.rect(49, 52, 60, 59, C("steel", 2))
    cv.rect(49, 62, 60, 69, C("steel", 2))
    cv.line(49, 62, 60, 69, C("steel", 4))
    cv.line(60, 62, 49, 69, C("steel", 4))
    # Armored peephole visor slit (`x=52..57, y=54..56`) with amber interior glint
    cv.rect(51, 54, 58, 56, C("kuro", 0))
    cv.hline(52, 57, 55, C("aka", 6))
    cv.p(54, 55, C("aka", 7))
    # Welded horizontal steel drop-bar + padlock (`y=60..61`)
    cv.hline(46, 63, 60, C("steel", 5))
    cv.hline(46, 63, 61, C("steel", 1))
    cv.rect(59, 59, 61, 62, C("cha", 6))  # brass padlock
    # Heavy left hinges
    for hy in (53, 65):
        cv.rect(46, hy, 48, hy + 2, C("steel", 1))
        cv.p(47, hy + 1, C("steel", 5))
    # Concrete threshold step (`x=44..65, y=71..74`)
    cv.rect(44, 71, 65, 74, C("concrete", 0))
    cv.hline(45, 64, 72, C("concrete", 5))
    cv.hline(45, 64, 73, C("concrete", 3))

    # 7) 3/4 Roof (`y=2..30`, `29px` = `36.3%~38%` height!):
    # Corrugated Tin + Blue Poly-Tarp + Old Tires + Tilted Solar Panel
    for y in range(3, 31):
        # Slight 3/4 perspective taper toward top ridge
        taper = (30 - y) // 6
        rx0 = 5 + taper
        rx1 = 90 - taper // 2
        for x in range(rx0, rx1 + 1):
            is_border = (
                x == rx0 or x == rx1 or y == 3 or y == 30
            )
            if is_border:
                # Scalloped corrugated front eave lip at y=30
                if y == 30:
                    cv.p(x, y, C("steel", 0 if (x % 4 != 1) else 2))
                else:
                    cv.p(x, y, C("steel", 0))
                continue
            if y == 4:
                # Galvanized roof ridge cap flashing
                cv.p(x, y, C("steel", 6 if x < 55 else 5))
                continue
            if y == 5:
                cv.p(x, y, C("steel", 3))
                continue
            # Corrugated galvanized metal roof sheets (`4px` pitch)
            rib = (x - rx0) % 4
            lap = (y == 17)
            n = _hnoise(x, y, 53) % 7
            if lap:
                cv.p(x, y, C("steel", 1 if rib == 0 else 5))
            elif rib == 0:
                cv.p(x, y, C("rooftile", 1))
            elif rib == 1:
                cv.p(x, y, C("rooftile", 5 if y < 18 else 4))
            elif rib == 2:
                if n == 0:
                    cv.p(x, y, C("cha", 4))  # roof rust patch
                else:
                    cv.p(x, y, C("ibushi", 4 if y < 20 else 3))
            else:
                cv.p(x, y, C("rooftile", 2))

    # Draped Korean Blue Waterproof Poly-Tarp (`x=7..48, y=5..29`)
    for y in range(5, 30):
        tx0 = 7 + (29 - y) // 7
        tx1 = 47 - ((y - 5) % 3 == 0 and y > 22)
        for x in range(tx0, tx1 + 1):
            if x in (tx0, tx1) or y in (5, 29):
                cv.p(x, y, C("blue", 0))
                continue
            # Diagonal tarp fold ridges & sunlit sheen
            fold = (x * 2 + y * 3) % 13
            n = _hnoise(x // 2, y // 2, 67) % 4
            if fold in (0, 1):
                cv.p(x, y, C("blue", 5 if x < 30 else 4))
            elif fold in (6, 7):
                cv.p(x, y, C("blue", 2))
            else:
                cv.p(x, y, C("blue", 4 if (y < 16 and n > 0) else 3))

    # Brass grommet eyelets & yellow nylon tie-down ropes across blue tarp
    for gx in (11, 22, 34, 45):
        cv.p(gx, 28, C("yellow", 5))
        cv.vline(gx, 29, 31, C("yellow", 3))
    cv.line(9, 13, 46, 21, C("yellow", 4))
    cv.line(12, 25, 45, 9, C("yellow", 3))

    # 3 Old Car Tires weighing down the blue tarp (`3/4` elliptical rubber tires)
    draw_old_tire_34(cv, 19, 13)
    draw_old_tire_34(cv, 35, 14)
    draw_old_tire_34(cv, 26, 23)

    # Tilted 3/4 Rooftop Solar Panel Array on Right Roof (`x=51..84, y=6..26`)
    draw_solar_panel_34(cv, 51, 6, 84, 26, cols=3, rows=2)
    # Conduit cable from solar panel to wall banner / interior battery
    cv.line(66, 27, 66, 32, C("kuro", 1))
    cv.p(67, 28, C("red", 3))

    # Rooftop DIY Radio Whip Antenna Mast (`x=84..88, y=0..12`)
    cv.rect(84, 9, 87, 12, C("steel", 1))
    cv.vline(85, 1, 9, C("coolwhite", 4))
    cv.vline(86, 2, 9, C("steel", 2))
    cv.p(85, 0, C("red", 4))
    cv.p(85, 1, C("aka", 6))

    # 8) Exterior Survival Props: Rainwater Gutter + Blue 200L Water Barrel + Sandbags + Jerrycan
    # Galvanized rainwater downspout pipe (`x=11..12, y=31..52`)
    cv.vline(11, 31, 52, C("steel", 5))
    cv.vline(12, 31, 52, C("steel", 2))
    cv.hline(10, 13, 38, C("steel", 1))
    cv.hline(10, 13, 46, C("steel", 1))

    # Blue 200L Plastic Rainwater Barrel (`x=4..17, y=51..73`)
    for y in range(51, 74):
        for x in range(4, 18):
            if y <= 55:
                # 3/4 elliptical barrel top lid (`cx=10.5, cy=53`)
                d = math.hypot((x - 10.5) / 6.8, (y - 53.0) / 2.4)
                if d <= 1.05:
                    if d > 0.82:
                        cv.p(x, y, C("blue", 0))
                    else:
                        cv.p(x, y, C("blue", 5 if x < 11 else 4))
            else:
                # Cylindrical ribbed blue drum body
                if x in (4, 17) or y == 73:
                    cv.p(x, y, C("blue", 0))
                elif y in (60, 66):
                    # Drum rolling hoops
                    cv.p(x, y, C("blue", 5 if x < 11 else 2))
                else:
                    dx = x - 4
                    tone = 5 if dx in (2, 3) else (4 if dx < 7 else (3 if dx < 10 else 1))
                    cv.p(x, y, C("blue", tone))
    # Barrel top bung caps + downspout inlet
    cv.p(8, 53, C("kuro", 0))
    cv.p(13, 53, C("white", 5))

    # Red Steel Fuel Jerrycan + Propane Bottle on right (`x=66..73, y=58..71`)
    cv.rect(66, 59, 73, 71, C("red", 0))
    cv.rect(67, 60, 72, 70, C("red", 3))
    cv.hline(68, 71, 60, C("red", 4))
    cv.line(68, 62, 71, 69, C("red", 4))
    cv.line(71, 62, 68, 69, C("red", 2))
    cv.rect(68, 58, 71, 59, C("steel", 4))  # carry handle

    # Fortified Sandbag Parapets flanking doorway (`x=15..43` & `x=71..91`)
    draw_sandbag_stack(cv, 15, 73, cols=3, rows=2, bag_w=10, seed=17)
    draw_sandbag_stack(cv, 71, 73, cols=2, rows=3, bag_w=10, seed=29)

    return cv


# ---------------------------------------------------------------------------
# 2. oz-f18-bld-bamboo-hermit-hut (6x6 = 96x96, building)
#    signSlot: {"dx": 2, "dy": 3, "w": 2, "h": 1} -> x=32..63, y=48..63
# ---------------------------------------------------------------------------


def draw_talisman_strip(
    cv: Canvas, x0: int, y0: int, w: int = 4, h: int = 9, seed: int = 0
) -> None:
    """Draw a pasted yellow paper talisman with PURE geometric red squiggles (ZERO characters)."""
    # Slight 1px drop shadow on ochre mud wall
    cv.vline(x0 + w, y0 + 1, y0 + h - 1, C("cha", 2))
    cv.hline(x0 + 1, x0 + w, y0 + h, C("cha", 2))
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            paper = C("yellow", 5 if (x == x0 or y < y0 + 3) else 4)
            cv.p(x, y, paper)
    # Pure geometric red squiggle: alternating 1px zigzag + top/bottom dot (never forms letters)
    ry_start = y0 + 1
    ry_end = y0 + h - 2
    for ry in range(ry_start, ry_end + 1):
        step = (ry - ry_start + seed) % 3
        if step == 0:
            sx = x0 + 1
        elif step == 1:
            sx = x0 + min(w - 2, 2)
        else:
            sx = x0 + 1
        cv.p(sx, ry, C("red", 3 if (ry % 2 == 0) else 2))


def draw_dried_gourd(cv: Canvas, cx: int, y_top: int) -> None:
    """Draw a figure-8 dried bottle gourd (`표주박`) hung by straw twine under eaves."""
    cv.vline(cx, y_top, y_top + 2, C("straw", 4))
    # Upper bulb (`3x3`)
    for dy in range(2, 5):
        for dx in (-1, 0, 1):
            cv.p(cx + dx, y_top + dy, C("cha", 7 if dx <= 0 else 5))
    # Cinched waist with red shaman thread
    cv.hline(cx - 1, cx + 1, y_top + 5, C("red", 3))
    # Lower round belly (`5x5`)
    for dy in range(6, 11):
        w = 1 if dy in (6, 10) else 2
        for dx in range(-w, w + 1):
            is_edge = abs(dx) == w or dy == 10
            if is_edge and (dx > 0 or dy == 10):
                cv.p(cx + dx, y_top + dy, C("cha", 2))
            elif dx < 0 and dy < 9:
                cv.p(cx + dx, y_top + dy, C("cha", 7))
            else:
                cv.p(cx + dx, y_top + dy, C("cha", 5))


def draw_herb_bundle(cv: Canvas, cx: int, y_top: int) -> None:
    """Draw an inverted bundle of dried mugwort/herbs hung under the eaves."""
    cv.vline(cx, y_top, y_top + 2, C("straw", 3))
    cv.hline(cx - 1, cx + 1, y_top + 3, C("red", 3))
    for dy in range(4, 10):
        spread = (dy - 3) // 2
        for dx in range(-spread, spread + 1):
            if (dx + dy) % 2 == 0:
                cv.p(cx + dx, y_top + dy, C("moss", 3 if dx <= 0 else 2))
            else:
                cv.p(cx + dx, y_top + dy, C("straw", 3 if dy < 8 else 2))


def build_bamboo_hermit_hut() -> Canvas:
    cv = Canvas(96, 96)

    # 1) 2-Tone Opaque Ground Contact Shadow (`y=85..93`)
    for y in range(85, 94):
        for x in range(8, 93):
            if y >= 92 and (x < 14 or x > 90):
                continue
            cv.p(x, y, C("soil", 0) if (y < 91 and x < 89) else C("pavement", 0))

    # 2) Background Mountain Bamboo Stalks & Leaf Clusters on Left (`x=1..15, y=10..85`)
    for bx, top_y, tone_shift in ((4, 16, 0), (8, 10, 1), (12, 20, 0)):
        for y in range(top_y, 85):
            if (y - top_y) % 9 == 0:
                # Bamboo culm node ring
                cv.p(bx - 1, y, C("midori", 1))
                cv.p(bx, y, C("midori", 6))
                cv.p(bx + 1, y, C("midori", 3))
            else:
                cv.p(bx - 1, y, C("foliage", 0))
                cv.p(bx, y, C("midori", 4 + tone_shift))
                cv.p(bx + 1, y, C("midori", 2 + tone_shift))
    # Layered sharp bamboo leaf clusters (`2~5px` lancet tufts, never circles)
    leaf_centers = [(5, 15), (10, 11), (3, 25), (11, 23), (5, 36), (4, 49), (6, 62)]
    for lx, ly in leaf_centers:
        for angle_dx, angle_dy, length in (
            (-4, 2, 5), (-3, -2, 4), (4, 2, 5), (3, 4, 4), (-2, 4, 4)
        ):
            for s in range(length):
                px = lx + (angle_dx * s) // max(1, length - 1)
                py = ly + (angle_dy * s) // max(1, length - 1)
                col = C("foliage", 5 if s <= 1 else (3 if s < length - 1 else 1))
                cv.p(px, py, col)
                cv.p_under(px, py + 1, C("foliage", 0))

    # 3) Mossy Mountain Stone Foundation Dado (`x=12..85, y=79..88`)
    cv.rect(12, 79, 85, 88, C("stone", 0))
    stone_blocks = [
        (13, 80, 22, 87), (23, 80, 32, 87), (63, 80, 73, 87), (74, 80, 84, 87),
    ]
    for sx0, sy0, sx1, sy1 in stone_blocks:
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (sy0, sy1):
                    cv.p(x, y, C("stone", 1))
                else:
                    n = _hnoise(x, y, 71) % 5
                    if n == 0 and y >= sy1 - 2:
                        cv.p(x, y, C("moss", 3))
                    else:
                        cv.p(x, y, C("stone", 4 if (y <= sy0 + 2 and x < sx1 - 2) else 2))

    # 4) Ochre Earth Mud Walls (`황토 토담`, `x=13..84, y=42..80`) + Charred Timber Posts
    for y in range(42, 81):
        for x in range(13, 85):
            if x in (13, 84):
                cv.p(x, y, C("darkwood", 0))
                continue
            # Right 3/4 recessed side mud wall (`x=79..83`)
            if x >= 79:
                n = _hnoise(x, y, 83) % 4
                cv.p(x, y, C("cha", 2 if n > 0 else 1))
                continue
            n = _hnoise(x // 2, y // 2, 89) % 7
            # Subtle cracked mud texture & warm ochre variation
            if y < 45:
                cv.p(x, y, C("cha", 1))  # deep eave shadow on mud wall
            elif n == 0:
                cv.p(x, y, C("soil", 3))
            elif n in (1, 2):
                cv.p(x, y, C("cha", 5 if x < 52 else 4))
            elif n == 3 and y > 70:
                cv.p(x, y, C("moss", 2))
            else:
                cv.p(x, y, C("cha", 4 if x < 60 else 3))

    # Vertical Darkwood Timber Posts (`기둥`: `x=14..16`, `x=30..31`, `x=64..65`, `x=77..79`)
    for px0, pw in ((14, 3), (30, 2), (64, 2), (77, 3)):
        for y in range(42, 87):
            for dx in range(pw):
                tone = 3 if dx == 0 else (2 if dx == 1 else 1)
                if y < 45:
                    tone = max(0, tone - 1)
                cv.p(px0 + dx, y, C("darkwood", tone))

    # Horizontal timber tie-beam (`인방`) at `y=46..47` and `y=64..65`
    for ty in (46, 64):
        cv.hline(14, 79, ty, C("darkwood", 3))
        cv.hline(14, 79, ty + 1, C("darkwood", 1))

    # 5) Mode-1 Octagonal Bagua-Mirror Pictogram Plaque at `signSlot`
    # Exact slot: `dx=2, dy=3, w=2, h=1` -> `x=32..63, y=48..63` (`32x16`, 100% opaque!)
    cv.rect(32, 48, 63, 63, C("darkwood", 0))
    # Carved aged-wood backing plaque filling full `32x16` slot
    for y in range(49, 63):
        for x in range(33, 63):
            grain = _hnoise(x // 3, y, 97) % 3
            if y == 49 or x == 33:
                cv.p(x, y, C("wood", 4))
            elif y == 62 or x == 62:
                cv.p(x, y, C("darkwood", 1))
            else:
                cv.p(x, y, C("darkwood", 2 + (1 if grain == 0 else 0)))
    # Brass corner studs + crimson silk cord tassels flanking the octagon (`x=35..38` & `x=57..60`)
    for sx, sy in ((34, 50), (61, 50), (34, 61), (61, 61)):
        cv.p(sx, sy, C("cha", 7))
    for tx in (36, 59):
        cv.p(tx, 52, C("cha", 6))
        cv.rect(tx - 1, 53, tx + 1, 55, C("red", 3))
        cv.p(tx, 54, C("red", 4))
        cv.vline(tx - 1, 56, 60, C("red", 2))
        cv.vline(tx + 1, 56, 60, C("red", 3))

    # Centered Crimson & Brass Octagonal Bagua Mirror (`팔괘경`, `x=40..55, y=48..63`, `16x16`)
    ocx, ocy = 47.5, 55.5
    for y in range(48, 64):
        for x in range(40, 56):
            dx = abs(x - ocx)
            dy = abs(y - ocy)
            oct_d = max(dx, dy, (dx + dy) * 0.7071)
            if oct_d > 7.8:
                continue
            if oct_d > 6.7:
                # Outer dark lacquer bezel
                cv.p(x, y, C("maple", 0))
            elif oct_d > 5.5:
                # Crimson-vermilion octagonal lacquer rim
                lit = (x < ocx) or (y < ocy)
                cv.p(x, y, C("maple", 4 if lit else 2))
            elif oct_d > 3.4:
                # Aged brass inner ring with pure geometric radial bar ticks (ZERO characters)
                cv.p(x, y, C("yellow", 3 if (x + y) % 2 == 0 else 2))
            else:
                # Convex silver-cyan spirit-warding mirror core
                refl = (x - 45) + (y - 53)
                if refl in (2, 3):
                    cv.p(x, y, C("white", 6))
                elif refl in (1, 4):
                    cv.p(x, y, C("glass", 6))
                else:
                    cv.p(x, y, C("glass", 4 if y < ocy else 3))

    # Pure geometric 2px radial trigram tick marks on N/S/E/W/diagonals (non-textual bars)
    for tx in (47, 48):
        cv.p(tx, 50, C("yellow", 5))
        cv.p(tx, 61, C("yellow", 5))
    for ty in (55, 56):
        cv.p(42, ty, C("yellow", 5))
        cv.p(53, ty, C("yellow", 5))

    # 6) Traditional Wooden Lattice Door (`창호 격자문`, `x=36..59, y=65..86`)
    cv.rect(36, 65, 59, 86, C("darkwood", 0))
    # Outer door frame
    cv.rect(37, 66, 58, 85, C("wood", 3))
    cv.vline(47, 66, 85, C("darkwood", 0))
    cv.vline(48, 66, 85, C("darkwood", 1))
    # Left leaf (`x=38..46`) & right leaf (`x=49..57`) lattice + hanji paper + eerie candle glow
    for leaf_x0, leaf_x1 in ((38, 46), (49, 57)):
        for y in range(67, 85):
            for x in range(leaf_x0, leaf_x1 + 1):
                # Lower kickboard (`머름`, `y=81..84`)
                if y >= 81:
                    cv.p(x, y, C("wood", 2 if (x - leaf_x0) % 2 == 0 else 3))
                # Wooden lattice muntins
                elif y in (70, 74, 78) or x in (leaf_x0 + 3, leaf_x0 + 6):
                    cv.p(x, y, C("wood", 2))
                else:
                    # Pale hanji paper with eerie crimson-amber ritual candle glow from inside
                    glow_d = math.hypot(x - 47.5, y - 76.0)
                    if glow_d < 4.5:
                        cv.p(x, y, C("aka", 6))
                    elif glow_d < 7.5:
                        cv.p(x, y, C("yellow", 5))
                    else:
                        cv.p(x, y, C("cream", 4))
    # Brass ring pulls (`문고리`) + diagonal yellow sealing talisman across the closed doors!
    cv.p(45, 76, C("cha", 7))
    cv.p(50, 76, C("cha", 7))
    for step in range(8):
        tx = 44 + step
        ty = 69 + step // 2
        cv.p(tx, ty, C("yellow", 5))
        cv.p(tx, ty + 1, C("red", 3 if step % 2 == 0 else 4))

    # Stepped granite threshold stone (`댓돌`, `x=33..62, y=86..91`)
    cv.rect(33, 86, 62, 91, C("stone", 0))
    cv.hline(34, 61, 87, C("stone", 5))
    cv.hline(34, 61, 88, C("stone", 4))
    cv.hline(34, 61, 89, C("stone", 2))
    cv.hline(34, 61, 90, C("flagstone", 1))

    # 7) Plastered Yellow Talisman Strips (`부적`) on Ochre Walls & Posts (ZERO text!)
    draw_talisman_strip(cv, 18, 56, w=4, h=9, seed=0)
    draw_talisman_strip(cv, 24, 59, w=4, h=8, seed=1)
    draw_talisman_strip(cv, 20, 68, w=4, h=9, seed=2)
    draw_talisman_strip(cv, 30, 52, w=3, h=8, seed=0)
    draw_talisman_strip(cv, 64, 52, w=3, h=8, seed=2)
    draw_talisman_strip(cv, 68, 56, w=4, h=9, seed=1)
    draw_talisman_strip(cv, 73, 60, w=4, h=8, seed=0)
    draw_talisman_strip(cv, 69, 68, w=4, h=9, seed=2)

    # 8) Dried Gourds & Herb Bundles hung under Eaves (`y=42..53`)
    draw_dried_gourd(cv, 19, 42)
    draw_herb_bundle(cv, 26, 42)
    draw_herb_bundle(cv, 70, 42)
    draw_dried_gourd(cv, 76, 42)

    # 9) Dark Glazed Onggi Ritual Jar (`옹기 독`, `x=76..89, y=73..89`) with Geumjul Cord
    for y in range(73, 90):
        ry = y - 73
        half_w = (
            4 if ry <= 1 else (5 if ry <= 3 else (6 if ry <= 11 else (5 if ry <= 14 else 4)))
        )
        cx_jar = 82
        for dx in range(-half_w, half_w + 1):
            x = cx_jar + dx
            if abs(dx) == half_w or ry in (0, 16):
                cv.p(x, y, C("darkwood", 0))
            elif ry == 1:
                cv.p(x, y, C("wood", 4 if dx < 0 else 2))
            elif ry in (6, 7):
                # Twisted straw geumjul cord around jar belly
                cv.p(x, y, C("yellow", 4 if (x + y) % 2 == 0 else 3))
            else:
                # Glossy dark brown earthenware highlight on upper-left
                if dx in (-3, -2) and 3 <= ry <= 10:
                    cv.p(x, y, C("brick", 3 if ry <= 5 else 2))
                elif dx < 1:
                    cv.p(x, y, C("brick", 1))
                else:
                    cv.p(x, y, C("darkwood", 2 if dx < 3 else 1))
    # White paper tab tucked into the jar's geumjul rope
    cv.rect(81, 80, 82, 83, C("white", 5))
    cv.rect(85, 80, 86, 82, C("white", 4))

    # 10) Clay & Stone Smoke Chimney (`굴뚝`) at Rear Right (`x=70..83, y=1..22`)
    # Cylindrical ochre-clay & stone flue
    for y in range(5, 22):
        for x in range(72, 82):
            if x in (72, 81):
                cv.p(x, y, C("soil", 0))
            elif y in (9, 14):
                # Giwa/stone binding bands around chimney
                cv.p(x, y, C("rooftile", 4 if x < 77 else 2))
            else:
                dx = x - 72
                cv.p(x, y, C("cha", 5 if dx in (1, 2) else (4 if dx < 6 else 2)))
    # Soot-darkened chimney mouth & curved giwa rain cap (`x=69..84, y=1..6`)
    cv.hline(73, 80, 5, C("kuro", 0))
    for y in range(1, 6):
        spread = 3 + (y - 1) * 2
        cx_ch = 76
        for dx in range(-spread // 2 - 1, spread // 2 + 2):
            x = cx_ch + dx
            if y == 1 or abs(dx) >= spread // 2 + 1:
                cv.p(x, y, C("kawara", 0))
            else:
                cv.p(x, y, C("kawara", 5 if dx < 0 else 3))

    # 11) 3/4 Thatch & Giwa-Eave Roof (`y=4..42`, `39px` = `40.6%` height!)
    # First: Giwa-Eave Under-Course (`기와 처마`, `x=7..88, y=36..42`)
    for y in range(36, 43):
        for x in range(7, 89):
            if x in (7, 88) or y == 42:
                if y == 42:
                    # Scalloped round `수막새` eave end-tiles every 4px
                    cv.p(x, y, C("kawara", 0 if (x % 4 != 2) else 3))
                else:
                    cv.p(x, y, C("kawara", 0))
                continue
            col_mod = (x - 8) % 4
            if y == 41 and col_mod in (1, 2):
                # Circular `수막새` tile boss highlight
                cv.p(x, y, C("kawara", 5 if col_mod == 1 else 4))
            elif col_mod == 0:
                cv.p(x, y, C("kawara", 1))
            elif col_mod == 1:
                cv.p(x, y, C("kawara", 4))
            else:
                cv.p(x, y, C("kawara", 2))

    # Second: Thick Layered Weathered Straw-Thatch Dome/Hip Roof (`x=6..89, y=8..38`)
    for y in range(9, 39):
        # Rounded organic hip-roof silhouette tapering smoothly toward ridge (`y=9`)
        ry = (y - 9) / 29.0
        half_span = int(round(27 + 15.5 * math.sin(ry * math.pi * 0.52)))
        cx_roof = 47
        rx0 = cx_roof - half_span
        rx1 = cx_roof + half_span
        # 5 overlapping thatch bundle courses (`y=14, 20, 26, 32, 37`)
        course_step = y in (15, 21, 27, 33)
        for x in range(rx0, rx1 + 1):
            tuft = _hnoise(x, y // 2, 109) % 4
            # Ragged straw fringe along bottom skirt (`y=37..38`)
            if y == 38 and (x + tuft) % 3 == 0:
                continue
            if x in (rx0, rx1):
                cv.p(x, y, C("soil", 0))
                continue
            if y == 37 or (y == 38):
                cv.p(x, y, C("soil", 1 if (x % 2 == 0) else 2))
                continue
            if course_step and (x + tuft) % 2 == 0:
                # Stepped shadow under each overlapping straw course
                cv.p(x, y, C("soil", 1 if x > cx_roof else 2))
                continue

            # Top-left sunlit weathered straw vs right-side shaded straw
            sun_bias = (x < cx_roof + 6) and (y < 29)
            streak = _hnoise(x, y // 3, 127) % 6
            if streak == 0:
                # Dark damp straw groove
                cv.p(x, y, C("straw", 1 if sun_bias else 0))
            elif streak in (1, 2):
                cv.p(x, y, C("yellow", 4 if (sun_bias and y < 22) else (3 if sun_bias else 2)))
            elif streak == 3:
                cv.p(x, y, C("cha", 5 if sun_bias else 3))
            else:
                cv.p(x, y, C("straw", 4 if (sun_bias and y < 20) else (3 if sun_bias else 2)))

    # Woven Braided Straw Ridge Roll (`용마루`, `x=20..74, y=4..10`)
    for y in range(4, 11):
        inset = 2 if y in (4, 10) else (1 if y in (5, 9) else 0)
        for x in range(20 + inset, 75 - inset):
            if y in (4, 10) or x in (20 + inset, 74 - inset):
                cv.p(x, y, C("soil", 0))
            elif (x - 22) % 8 == 0:
                # Vertical straw rope bindings across ridge roll
                cv.p(x, y, C("cha", 2 if y > 7 else 6))
            elif y <= 6:
                cv.p(x, y, C("yellow", 5 if (x + y) % 2 == 0 else 4))
            elif y <= 8:
                cv.p(x, y, C("cha", 5 if (x + y) % 2 == 0 else 4))
            else:
                cv.p(x, y, C("soil", 2))

    # Mossy Weighting Stones & Lichen Patches resting on Straw-Thatch Roof
    roof_stones = [(25, 19, 4), (39, 25, 5), (57, 18, 4), (66, 28, 5), (30, 31, 4)]
    for scx, scy, sw in roof_stones:
        for dy in range(-2, 3):
            for dx in range(-sw, sw + 1):
                if math.hypot(dx / (sw + 0.3), dy / 2.3) > 1.0:
                    continue
                px, py = scx + dx, scy + dy
                if dy == 2 or dx == sw:
                    cv.p(px, py, C("stone", 0))
                elif dy <= -1 and dx <= 1:
                    cv.p(px, py, C("moss", 4 if (dx + dy) % 2 == 0 else 3))
                elif (dx + dy) % 3 == 0:
                    cv.p(px, py, C("foliage", 3))
                else:
                    cv.p(px, py, C("stone", 4 if dx < 0 else 2))

    return cv


# ---------------------------------------------------------------------------
# 3. oz-f18-str-crimson-hongsalmun (5x5 = 80x80, structure)
#    HARD INVARIANT: central passage `x=24..55, y=36..79` MUST be 100% alpha=0!
# ---------------------------------------------------------------------------


def draw_hongsal_plinth_and_pillar(cv: Canvas, cx: int, is_left: bool) -> None:
    """Draw carved stone plinth (`주춧돌`) + round vermilion pillar strictly outside x=24..55."""
    # Allowed horizontal bounds:
    # Left: cx=13 -> plinth & shadow strictly within x=3..23
    # Right: cx=66 -> plinth & shadow strictly within x=56..77
    sh_x0 = 4 if is_left else 57
    sh_x1 = 23 if is_left else 78
    # 1) 2-Tone Opaque Ground Shadow (`y=72..78`)
    for y in range(72, 79):
        for x in range(sh_x0, sh_x1 + 1):
            if y == 78 and (x == sh_x0 or x == sh_x1):
                continue
            cv.p(x, y, C("pavement", 0) if (y >= 77 or x >= sh_x1 - 1) else C("asphalt", 0))

    # 2) Carved Stepped Granite Plinth (`주춧돌`, `y=63..75`)
    px0 = cx - 8
    px1 = cx + 8
    # Lower square granite pedestal (`y=68..75`)
    for y in range(68, 76):
        for x in range(px0, px1 + 1):
            if x in (px0, px1) or y in (68, 75):
                cv.p(x, y, C("stone", 0))
            elif y == 69:
                cv.p(x, y, C("stone", 5 if x < cx + 2 else 4))
            elif y >= 73 and _hnoise(x, y, 131) % 3 == 0:
                cv.p(x, y, C("moss", 2))
            else:
                cv.p(x, y, C("stone", 4 if x < cx else (3 if x < cx + 4 else 2)))

    # Upper carved lotus/drum torus (`운두`, `y=63..68`)
    for y in range(63, 69):
        rx = 6 if y in (63, 68) else 7
        for dx in range(-rx, rx + 1):
            x = cx + dx
            if abs(dx) == rx or y == 63:
                cv.p(x, y, C("stone", 0))
            elif y == 64:
                cv.p(x, y, C("stone", 6 if dx < 1 else 4))
            else:
                # Carved lotus-petal vertical flutes
                flute = (dx + 7) % 3 == 0
                cv.p(x, y, C("stone", 2 if flute else (5 if dx < 0 else 3)))

    # 3) Tall Round Vermilion Wooden Pillar (`원기둥`, `x=cx-5..cx+5, y=6..64`)
    for y in range(6, 65):
        for dx in range(-5, 6):
            x = cx + dx
            if abs(dx) == 5:
                cv.p(x, y, C("maple", 0))
            elif dx in (-4, -3):
                cv.p(x, y, C("aka", 5) if dx == -3 else C("maple", 4))
            elif dx in (-2, -1, 0):
                cv.p(x, y, C("maple", 4 if dx < 0 else 3))
            elif dx in (1, 2):
                cv.p(x, y, C("red", 2))
            else:
                cv.p(x, y, C("maple", 1))

    # Pillar Crown Cap (`기둥 머리`, `y=4..7`)
    for y in range(4, 8):
        w = 5 if y == 4 else 6
        for dx in range(-w, w + 1):
            x = cx + dx
            if abs(dx) == w or y in (4, 7):
                cv.p(x, y, C("maple", 0))
            elif y == 5:
                cv.p(x, y, C("aka", 6 if dx <= 0 else 4))
            else:
                cv.p(x, y, C("maple", 4 if dx <= 0 else 2))

    # Coiled Straw Geumjul Binding + Pasted Talisman on Pillar (`y=38..47`, safely inside pillar!)
    for y in range(38, 42):
        for dx in range(-5, 6):
            x = cx + dx
            if abs(dx) == 5:
                cv.p(x, y, C("soil", 0))
            else:
                twist = (dx + y) % 2 == 0
                cv.p(x, y, C("yellow", 4 if (twist and dx < 2) else 3))
    # Small yellow talisman strip pasted below rope (`y=43..50`) — geometric dots only
    tx0 = cx - 2
    for ty in range(43, 51):
        for tx in range(tx0, tx0 + 4):
            cv.p(tx, ty, C("yellow", 5 if tx == tx0 else 4))
        if ty in (44, 46, 48):
            cv.p(tx0 + 1 + (ty % 2), ty, C("red", 3))


def build_crimson_hongsalmun() -> Canvas:
    cv = Canvas(80, 80)

    # 1) Twin Round Vermilion Pillars (`cx=13` in dx=0..1 edge, `cx=66` in dx=3..4 edge)
    # Keeping 100% of pillar, plinth, and shadow outside `x=24..55`!
    draw_hongsal_plinth_and_pillar(cv, 13, is_left=True)
    draw_hongsal_plinth_and_pillar(cv, 66, is_left=False)

    # 2) Vertical Red Arrow-Spears (`홍살`, `y=2..25`) across `x=20..59` + outer wings
    spear_xs = [6, 20, 24, 28, 32, 47, 51, 55, 59, 73]
    for sx in spear_xs:
        # Sharp diamond spearhead above upper crossbeam (`y=2..9`)
        cv.p(sx, 2, C("aka", 6))
        cv.hline(sx - 1, sx + 1, 3, C("maple", 4))
        cv.p(sx, 3, C("aka", 6))
        for sy in range(4, 8):
            w = 2 if sy in (5, 6) else 1
            for dx in range(-w, w + 1):
                if abs(dx) == w:
                    cv.p(sx + dx, sy, C("maple", 0))
                else:
                    cv.p(sx + dx, sy, C("aka", 5 if dx <= 0 else 4))
        # Spear shaft between upper & lower crossbeams (`y=8..25`)
        for sy in range(8, 25):
            cv.p(sx - 1, sy, C("maple", 0))
            cv.p(sx, sy, C("maple", 4))
            cv.p(sx + 1, sy, C("maple", 1))

    # 3) 3/4 Upper & Lower Crimson Crossbeams (`상·하 인방`)
    # Upper Crossbeam (`x=2..77, y=9..13`) + Lower Crossbeam (`x=4..75, y=23..27`)
    for bx0, bx1, by0 in ((2, 77, 9), (4, 75, 23)):
        for y in range(by0, by0 + 5):
            # Traditional upturned end-cut taper
            inset = 1 if y >= by0 + 3 else 0
            for x in range(bx0 + inset, bx1 - inset + 1):
                if y in (by0, by0 + 4) or x in (bx0 + inset, bx1 - inset):
                    cv.p(x, y, C("maple", 0))
                elif y == by0 + 1:
                    # 3/4 sunlit vermilion top plane
                    cv.p(x, y, C("aka", 5 if x < 55 else 4))
                elif y == by0 + 2:
                    cv.p(x, y, C("maple", 4))
                else:
                    cv.p(x, y, C("maple", 2))

    # Decorative Dancheong end-bosses on crossbeam pillar intersections (`x=13` & `x=66`)
    for cx in (13, 66):
        for by in (11, 25):
            cv.rect(cx - 2, by - 1, cx + 2, by + 1, C("maple", 0))
            cv.rect(cx - 1, by - 1, cx + 1, by + 1, C("yellow", 4))
            cv.p(cx, by, C("midori", 4))

    # 4) Central Trisula Trident (`삼지창`, `y=0..9`) & Swirling Taegeuk Emblem (`태극 문양`, `y=11..23`)
    mcx, mcy = 39.5, 17.0
    # 3-pronged crimson & brass trisula rising above center (`x=34..45, y=0..9`)
    cv.vline(39, 0, 9, C("maple", 4))
    cv.vline(40, 0, 9, C("aka", 5))
    cv.p(39, 0, C("yellow", 5))
    cv.p(40, 0, C("yellow", 5))
    # Curved outer prongs (`x=34..36` & `x=43..45`)
    for side, px in ((-1, 35), (1, 44)):
        cv.p(px, 2, C("yellow", 5))
        cv.vline(px, 3, 7, C("maple", 4 if side < 0 else 3))
        cv.vline(px - side, 4, 8, C("aka", 5 if side < 0 else 4))
        cv.hline(min(px, 39), max(px, 40), 8, C("maple", 3))

    # Carved Taegeuk Disc (`cx=39.5, cy=17.0`, radius `6.3px`, `x=33..46, y=11..23`)
    for y in range(11, 24):
        for x in range(33, 47):
            dx = x - mcx
            dy = y - mcy
            r = math.hypot(dx, dy)
            if r > 6.5:
                continue
            if r > 5.4:
                cv.p(x, y, C("maple", 0))
            elif r > 4.5:
                cv.p(x, y, C("yellow", 4 if (dx + dy) < 0 else 3))
            else:
                # Classic swirling Yin-Yang / Taegeuk S-curve
                left_lobe = math.hypot(dx + 2.1, dy)
                right_lobe = math.hypot(dx - 2.1, dy)
                if left_lobe <= 2.2:
                    is_red = True
                elif right_lobe <= 2.2:
                    is_red = False
                else:
                    is_red = dy < 0
                if is_red:
                    cv.p(x, y, C("red", 4 if dy < -1 else 3))
                else:
                    cv.p(x, y, C("blue", 4 if dx < 0 else 3))

    # 5) Twisted Straw Geumjul Rope (`금줄`) & White Paper Strips (`한지 코사리`)
    # Strictly confined to `y <= 35` across `x=24..55` so `y=36..79` stays 100% alpha=0!
    for x in range(16, 64):
        t = (x - 39.5) / 23.5
        sag = int(round(3.0 * (1.0 - t * t)))  # y=28 at pillars, dipping to y=31 at center
        ry = 28 + sag
        twist = (x % 3)
        cv.p(x, ry - 1, C("soil", 1))
        cv.p(x, ry, C("yellow", 5 if twist == 0 else (4 if twist == 1 else 3)))
        cv.p(x, ry + 1, C("cha", 4 if twist != 2 else 2))

    # Hanging folded white hanji paper strips (`코사리`), pine sprigs, and charcoal along geumjul
    # Every single strip ends at `y <= 35`!
    paper_xs = [21, 27, 34, 45, 52, 58]
    for idx, px in enumerate(paper_xs):
        t = (px - 39.5) / 23.5
        ry = 29 + int(round(3.0 * (1.0 - t * t)))
        # Folded zig-zag white hanji strip stopping strictly at y=35
        for py in range(ry + 1, 36):
            shift = ((py - ry) % 2) * (1 if idx % 2 == 0 else -1)
            cv.p(px + shift, py, C("white", 6 if py <= ry + 2 else 5))
            cv.p(px + shift + 1, py, C("coolwhite", 3))

    # Center sacred charcoal & pine needle sprig tucked at `(39..40, 31..35)` (`y <= 35`!)
    cv.rect(39, 32, 40, 34, C("kuro", 1))
    cv.p(38, 33, C("foliage", 4))
    cv.p(37, 34, C("foliage", 3))
    cv.p(41, 33, C("red", 4))  # dried red chili pepper (`고추`)
    cv.p(42, 34, C("red", 3))
    cv.p(40, 35, C("kuro", 0))

    # Final hard safety sweep guaranteeing `x=24..55, y=36..79` is 100% transparent (`alpha=0`)
    for y in range(36, 80):
        for x in range(24, 56):
            cv.p(x, y, TRANSPARENT)

    return cv


# ---------------------------------------------------------------------------
# 4. oz-f18-str-overpass-barricade (6x4 = 96x64, structure)
# ---------------------------------------------------------------------------


def draw_rusted_hbeam(cv: Canvas, cx: int, y_top: int, y_bot: int, tilt: int = 0) -> None:
    """Draw a heavy structural steel H-beam upright with 3/4 flanges, web, & rust."""
    for y in range(y_top, y_bot + 1):
        shift = ((y - y_top) * tilt) // max(1, y_bot - y_top)
        bx = cx + shift
        if y == y_top:
            # 3/4 H-section top cut cap (`7x3`)
            cv.hline(bx - 3, bx + 3, y, C("steel", 0))
            cv.hline(bx - 2, bx + 2, y + 1, C("steel", 5))
            cv.p(bx, y + 1, C("cha", 4))
            continue
        for dx in range(-3, 4):
            x = bx + dx
            n = _hnoise(x, y, 151) % 6
            if abs(dx) == 3:
                cv.p(x, y, C("steel", 0))
            elif dx == -2:
                # Sunlit left flange edge with rust mottling
                cv.p(x, y, C("cha", 5) if n == 0 else C("steel", 5))
            elif dx == 2:
                # Shaded right flange edge
                cv.p(x, y, C("maple", 2) if n == 0 else C("steel", 2))
            else:
                # Recessed inner H-beam web with corroded rust patches
                if n in (0, 1):
                    cv.p(x, y, C("cha", 3 if dx <= 0 else 2))
                elif n == 2:
                    cv.p(x, y, C("brick", 2))
                else:
                    cv.p(x, y, C("steel", 2 if dx <= 0 else 1))


def draw_jersey_barrier_segment(cv: Canvas, x0: int, x1: int, seed: int = 0) -> None:
    """Draw one precast 3/4 concrete Jersey barrier segment (`y=21..52`)."""
    for y in range(21, 53):
        # Jersey cross-section flare: narrow 3/4 top crest (`y=21..25`), sloped face (`y=26..42`),
        # wide flared lower toe skirt (`y=43..52`).
        inset = 1 if y <= 24 else 0
        for x in range(x0 + inset, x1 - inset + 1):
            is_left = x == x0 + inset
            is_right = x == x1 - inset
            if y in (21, 52) or is_left or is_right:
                # Forklift drainage slots at bottom center (`y=50..52`)
                if y >= 50 and (x0 + 6 <= x <= x0 + 10 or x1 - 10 <= x <= x1 - 6):
                    cv.p(x, y, C("asphalt", 0))
                else:
                    cv.p(x, y, C("concrete", 0))
                continue

            # Forklift scupper cutouts (`y=50..51`)
            if y >= 50 and (x0 + 6 <= x <= x0 + 10 or x1 - 10 <= x <= x1 - 6):
                cv.p(x, y, C("asphalt", 0))
                continue

            n = _hnoise(x, y, 163 + seed) % 9
            if y <= 25:
                # Bright sunlit 3/4 flat top crest (`21..25`)
                cv.p(x, y, C("concrete", 6 if (y <= 23 and n > 1) else 5))
            elif y == 26:
                # Crisp top-front bevel edge highlight
                cv.p(x, y, C("concrete", 6))
            elif 36 <= y <= 41:
                # Handled right after by hazard chevron stripe pass
                cv.p(x, y, C("concrete", 3))
            elif y == 42:
                # Jersey lower toe flare bevel highlight!
                cv.p(x, y, C("concrete", 5 if x < (x0 + x1) // 2 + 4 else 4))
            elif y < 36:
                # Upper battered concrete face with hairline cracks & grime
                if n == 0 and y > 29:
                    cv.p(x, y, C("concrete", 2))
                else:
                    cv.p(x, y, C("concrete", 4 if x < x1 - 5 else 3))
            else:
                # Lower flared toe skirt (`y=43..51`)
                if n == 0:
                    cv.p(x, y, C("pavement", 1))
                else:
                    cv.p(x, y, C("concrete", 3 if y < 48 else 2))

    # Pure diagonal yellow/black hazard chevron band (`y=36..41`, ZERO text!)
    draw_hazard_chevron_strip(cv, x0 + 1, x1 - 1, 36, 41, period=8)

    # Spalled concrete chip + exposed rusted rebar detail on barrier face
    sp_x = (x0 + x1) // 2 - 3 + (seed % 5)
    cv.rect(sp_x, 29, sp_x + 3, 32, C("concrete", 1))
    cv.hline(sp_x + 1, sp_x + 2, 30, C("cha", 3))
    cv.p(sp_x, 28, C("concrete", 5))
    # Lifting pin sockets on top plane
    cv.p(x0 + 6, 23, C("concrete", 1))
    cv.p(x1 - 6, 23, C("concrete", 1))


def draw_concertina_wire(cv: Canvas, x0: int, x1: int, y_base: int) -> None:
    """Draw interlocking 3D helical coils of galvanized razor-wire atop barriers."""
    # Rusted angle-iron V-pickets supporting the coils
    for px in range(x0 + 6, x1 - 4, 18):
        cv.line(px, y_base, px - 3, y_base - 11, C("cha", 2))
        cv.line(px, y_base, px + 3, y_base - 11, C("steel", 2))

    # Interlocking back & front helical loops (`radius ~ 6px`)
    for cx in range(x0 + 5, x1 - 3, 7):
        for deg in range(0, 360, 18):
            rad = math.radians(deg)
            lx = int(round(cx + 4.6 * math.cos(rad)))
            ly = int(round((y_base - 6) + 5.2 * math.sin(rad)))
            if math.sin(rad) < 0:
                # Upper/sunlit razor loop
                cv.p(lx, ly, C("steel", 5 if math.cos(rad) < 0.3 else 4))
            else:
                # Lower/shaded back loop
                cv.p(lx, ly, C("steel", 1 if deg % 36 == 0 else 2))
        # Crisp glinting razor-barb clusters along coil crests
        cv.p(cx - 1, y_base - 11, C("white", 6))
        cv.p(cx + 2, y_base - 9, C("coolwhite", 4))
        cv.p(cx, y_base - 4, C("steel", 5))


def build_overpass_barricade() -> Canvas:
    cv = Canvas(96, 64)

    # 1) 2-Tone Opaque Ground Contact Shadow (`y=50..60`)
    for y in range(50, 61):
        for x in range(3, 94):
            if y >= 59 and (x < 9 or x > 91):
                continue
            cv.p(x, y, C("pavement", 0) if (y >= 58 or x >= 91) else C("asphalt", 0))

    # 2) Rear Rusted Steel H-Beam Hedgehog Uprights & Diagonal Braces (`y=5..25`)
    for bx, top_y, tilt in ((16, 7, -2), (38, 5, 1), (63, 6, -1), (82, 8, 2)):
        # Diagonal rear steel brace strut
        cv.line(bx, top_y + 4, bx + 6, 24, C("steel", 1))
        cv.line(bx + 1, top_y + 4, bx + 7, 24, C("cha", 2))
        draw_rusted_hbeam(cv, bx, top_y, 25, tilt=tilt)

    # 3) 3 Interlocking Precast Concrete Jersey Barrier Segments (`x=4..90, y=21..52`)
    draw_jersey_barrier_segment(cv, 4, 32, seed=1)
    draw_jersey_barrier_segment(cv, 33, 61, seed=2)
    draw_jersey_barrier_segment(cv, 62, 90, seed=3)

    # Dark bio-quarantine grime/rust streaks dripping down barrier joint seams
    for jx in (32, 33, 61, 62):
        cv.vline(jx, 22, 51, C("kuro", 0))
    for sx, sy0, sy1 in ((22, 27, 35), (48, 27, 35), (75, 27, 34)):
        cv.vline(sx, sy0, sy1, C("soil", 1))
        cv.p(sx + 1, sy0 + 2, C("red", 1))

    # 4) Concertina Razor-Wire Coils running across the Barrier Crest (`x=6..89, y=9..22`)
    draw_concertina_wire(cv, 6, 89, y_base=22)

    # 5) Front Steel H-Beam Anti-Vehicle Anchor Stubs bolted at barrier joints (`x=31..35` & `x=59..64`)
    for fbx in (32, 61):
        draw_rusted_hbeam(cv, fbx, 33, 54, tilt=0)
        # Heavy steel baseplate + anchor bolts on asphalt (`y=53..55`)
        cv.rect(fbx - 4, 53, fbx + 4, 55, C("steel", 0))
        cv.hline(fbx - 3, fbx + 3, 54, C("steel", 3))
        cv.p(fbx - 2, 54, C("steel", 5))
        cv.p(fbx + 2, 54, C("steel", 5))

    # 6) Solar Flashing Quarantine Warning Beacon (`x=45..58, y=1..23`)
    # Galvanized pole mast rising from central barrier crest
    cv.vline(51, 9, 23, C("steel", 5))
    cv.vline(52, 9, 23, C("steel", 1))
    # Tilted 3/4 mini solar panel (`x=45..57, y=11..18`)
    draw_solar_panel_34(cv, 45, 11, 57, 18, cols=2, rows=1)
    # Glowing amber-crimson flashing strobe dome (`x=48..55, y=2..9`)
    # Subtle outer light corona on wire cage (`alpha=255` palette colors only)
    cv.rect(48, 7, 55, 9, C("steel", 1))
    cv.hline(49, 54, 8, C("steel", 4))
    for y in range(2, 8):
        inset = 1 if y in (2, 3) else 0
        for x in range(49 + inset, 55 - inset):
            if x in (49 + inset, 54 - inset) or y == 2:
                cv.p(x, y, C("red", 1))
            elif (x in (50, 51)) and (y in (4, 5)):
                cv.p(x, y, C("white", 6))
            elif y <= 5:
                cv.p(x, y, C("aka", 7 if x <= 52 else 6))
            else:
                cv.p(x, y, C("red", 4))
    # Radiant strobe rays (`1px` crisp glint ticks)
    cv.p(47, 4, C("aka", 6))
    cv.p(56, 4, C("aka", 6))
    cv.p(51, 1, C("aka", 7))

    # 7) Fortified Sandbag Emplacements in front of Jersey Barriers (`y=46..58`)
    draw_sandbag_stack(cv, 10, 55, cols=3, rows=2, bag_w=10, seed=43)
    draw_sandbag_stack(cv, 65, 55, cols=3, rows=2, bag_w=10, seed=59)

    return cv


# ---------------------------------------------------------------------------
# Metadata & Atomic Verification Runner
# ---------------------------------------------------------------------------


METADATA_V34 = [
    {
        "id": "oz-f18-bld-rooftop-survivor-shack",
        "name": "옥상 생존자 판자 농성캠프",
        "type": "building",
        "w": 6,
        "h": 5,
        "signSlot": {"dx": 1, "dy": 2, "w": 4, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "rooftop",
            "survivor",
            "shack",
            "shelter",
            "camp",
        ],
        "description": "폐타이어로 누른 파란 방수포·함석 지붕(높이 38%)과 태양광 패널, 무문자 방식 1 신호탄 별·전파 구조 픽토그램 배너(dx=1..4, dy=2), 빗물통·모래주머니·보강 철문을 갖춘 옥상 생존자 판자 농성캠프.",
    },
    {
        "id": "oz-f18-bld-bamboo-hermit-hut",
        "name": "깊은 산 부적 도사 초막",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 2, "h": 1},
        "tags": [
            "occult-zombie",
            "building",
            "hermit",
            "shaman",
            "hut",
            "talisman",
            "mountain",
        ],
        "description": "이끼 낀 돌과 토기 굴뚝이 얹힌 두툼한 볏짚 초가·기와 처마 지붕(높이 40%), 무문자 기하 붉은 주사선 부적이 도배된 황토벽, 방식 1 팔괘경 픽토그램 현판(dx=2..3, dy=3), 창호 격자문과 처마 밑 표주박·약초 다발을 갖춘 깊은 산 부적 도사 초막.",
    },
    {
        "id": "oz-f18-str-crimson-hongsalmun",
        "name": "금줄 처진 붉은 홍살문",
        "type": "structure",
        "w": 5,
        "h": 5,
        "tags": [
            "occult-zombie",
            "structure",
            "gate",
            "hongsalmun",
            "shrine",
            "geumjul",
            "sacred",
        ],
        "description": "조각 주춧돌 위에 세운 좌우 주칠 원기둥(dx=0, dx=4)과 홍살·태극 삼지창 상부 인방, 한지 코사리·솔가지·숯을 꿴  새끼 금줄을 두르고 중앙 통로(x=24..55, y=36..79)를 100% 투명하게 비운 붉은 홍살문.",
    },
    {
        "id": "oz-f18-str-overpass-barricade",
        "name": "고가도로 콘크리트 봉쇄 바리케이드",
        "type": "structure",
        "w": 6,
        "h": 4,
        "tags": [
            "occult-zombie",
            "structure",
            "barricade",
            "quarantine",
            "concrete",
            "overpass",
            "roadblock",
        ],
        "description": "3/4 저지 콘크리트 방호벽과 상단 윤형 철조망, 녹슨 H빔 철골 말뚝, 모래주머니 진지, 무문자 황흑 사선 경고 띠, 태양광 점멸 경광등을 결합한 고가도로 콘크리트 봉쇄 바리케이드.",
    },
]

BUILDERS = [
    ("oz-f18-bld-rooftop-survivor-shack.png", build_rooftop_survivor_shack, (96, 80)),
    ("oz-f18-bld-bamboo-hermit-hut.png", build_bamboo_hermit_hut, (96, 96)),
    ("oz-f18-str-crimson-hongsalmun.png", build_crimson_hongsalmun, (80, 80)),
    ("oz-f18-str-overpass-barricade.png", build_overpass_barricade, (96, 64)),
]


def _assert_structural_invariants(filename: str, cv: Canvas) -> None:
    if filename == "oz-f18-bld-rooftop-survivor-shack.png":
        # signSlot: dx=1..4, dy=2 -> x=16..79, y=32..47 (64x16 = 1024 px)
        opaque = sum(
            1
            for y in range(32, 48)
            for x in range(16, 80)
            if cv.get(x, y)[3] == 255
        )
        assert opaque == 64 * 16, f"{filename}: signSlot incomplete ({opaque}/1024)"

    elif filename == "oz-f18-bld-bamboo-hermit-hut.png":
        # signSlot: dx=2..3, dy=3 -> x=32..63, y=48..63 (32x16 = 512 px)
        opaque = sum(
            1
            for y in range(48, 64)
            for x in range(32, 64)
            if cv.get(x, y)[3] == 255
        )
        assert opaque == 32 * 16, f"{filename}: signSlot incomplete ({opaque}/512)"

    elif filename == "oz-f18-str-crimson-hongsalmun.png":
        # Central passage (x=24..55, y=36..79) MUST be 100% transparent (alpha=0)
        blocked = sum(
            1
            for y in range(36, 80)
            for x in range(24, 56)
            if cv.get(x, y)[3] != 0
        )
        assert blocked == 0, (
            f"{filename}: central passage x=24..55,y=36..79 has {blocked} non-transparent px"
        )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_PIECES_DIR,
        help="Destination directory for verified 1x PNG pieces",
    )
    ap.add_argument(
        "--meta-out",
        type=Path,
        default=DEFAULT_META_PATH,
        help="Destination path for meta_v34.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    meta_out: Path = args.meta_out.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    meta_out.parent.mkdir(parents=True, exist_ok=True)

    # Stage inside out_dir.parent so os.replace is guaranteed same-filesystem atomic
    with tempfile.TemporaryDirectory(
        prefix=".tmp_ogv2_v34_", dir=str(out_dir.parent)
    ) as tmp_str:
        stage_dir = Path(tmp_str)
        staged_pngs: list[tuple[Path, Path]] = []

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            _assert_structural_invariants(filename, cv)
            stage_path = stage_dir / filename
            cv.save(stage_path)

            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:40s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"pb={rep.pure_black_pixels}"
            )
            if not rep.ok:
                return 1
            staged_pngs.append((stage_path, out_dir / filename))

        stage_meta = stage_dir / meta_out.name
        stage_meta.write_text(
            json.dumps(METADATA_V34, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

        # Atomic os.replace into final destinations
        for src, dst in staged_pngs:
            os.replace(src, dst)
            if args.preview_4x_dir is not None:
                pdir = args.preview_4x_dir.resolve()
                pdir.mkdir(parents=True, exist_ok=True)
                with Image.open(dst) as im:
                    im4 = im.resize(
                        (im.width * 4, im.height * 4), Image.Resampling.NEAREST
                    )
                    im4.save(pdir / dst.name)

        os.replace(stage_meta, meta_out)
        print(f"[META] Atomically wrote {len(METADATA_V34)} entries -> {meta_out}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
