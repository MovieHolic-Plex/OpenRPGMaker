#!/usr/bin/env python3
"""OGv2 Gold Standard F180 (F02) — Sky-Island Hero Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/sky-island.json`
with zero pure-black pixels (`#000000 = 0`), material-specific `ramp[0]` soft contours,
rich 3/4 roof top planes (40-44% of building height), lit interior showcase windows,
centered south entrances, 2-tone ground contact shadows, and strict Mode-1 (`방식 1`)
framed fascia signboards featuring pure Pixel-Art Pictogram Emblems (ZERO text/letters).

Generates 4 Hero Buildings:
  1. si-f18-bld-aether-sanctum.png     (8x8 tiles = 128x128px, signSlot: dx=2, dy=4, w=4, h=1)
  2. si-f18-bld-airship-guild-hall.png (8x7 tiles = 128x112px, signSlot: dx=2, dy=4, w=4, h=1)
  3. si-f18-bld-cloud-inn-tavern.png   (7x6 tiles = 112x96px,  signSlot: dx=2, dy=3, w=3, h=1)
  4. si-f18-bld-wind-smithy-forge.png  (6x6 tiles =  96x96px,  signSlot: dx=1, dy=3, w=4, h=1)
"""
from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "sky-island" / "ogv2-f180" / "meta_f02.json"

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
    """Pixel-exact RGBA canvas with material-ramp shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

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

    def darken_at(self, x: int, y: int, steps: int = 1) -> None:
        c = self.get(x, y)
        if c[3] == 0:
            return
        info = self._color_to_ramp.get(c)
        if info is not None:
            rname, idx = info
            self.p(x, y, C(rname, max(0, idx - steps)))

    def darken_rect(self, x0: int, y0: int, x1: int, y1: int, steps: int = 1) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.darken_at(x, y, steps)

    def save(self, path: Path) -> None:
        img = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        img.putdata(flat)
        img.save(path, format="PNG")


def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int) -> None:
    """2-tone opaque contact shadow anchored under the plinth/stairs."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            edge_dist = min(x - x0, x1 - x, y1 - y)
            if (x in (x0, x1) and y in (y0, y1)):
                continue
            tone = 1 if (y <= y0 + 1 and edge_dist >= 2) else 2
            cv.p_under(x, y, C("pavement", tone))


def draw_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "white",
    alt_ramp: str = "coolwhite",
    course_h: int = 6,
    block_w: int = 12,
    seed: int = 11,
) -> None:
    """Carved celeste stone / marble ashlar wall with top-left daylight gradient."""
    mid_x = (x0 + x1) * 0.5
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (block_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C(ramp, 0))
                continue
            bx = (x - x0 + stagger) // block_w
            rx = (x - x0 + stagger) % block_w
            n = _hnoise(bx + x // 5, cy, seed)
            sun = 1 if (x < mid_x + 8 and y < (y0 + y1) // 2 + 6) else 0
            shade = -1 if x > x1 - 10 else 0
            if ry == 0:
                cv.p(x, y, C(ramp, max(1, 2 + sun + shade)))
            elif rx == 0:
                cv.p(x, y, C(ramp, max(1, 3 + shade)))
            elif ry == 1 and rx > 1:
                cv.p(x, y, C(ramp, min(6, 5 + sun + shade)))
            else:
                base = 4 + sun + shade + (1 if (n % 5 == 0) else (-1 if n % 11 == 0 else 0))
                use_r = alt_ramp if (n % 3 == 0) else ramp
                cv.p(x, y, C(use_r, max(2, min(len(R[use_r]) - 1, base))))


# ==============================================================================
# 1. Grand Celeste Aether Sanctum — `si-f18-bld-aether-sanctum.png` (128x128px)
# ==============================================================================
def build_aether_sanctum() -> Canvas:
    """8x8 tiles (128x128px): Fluted white marble columns, 2-tier azure-slate roof
    (43.8% height y=2..57) + glowing cyan crystal finial, stained-glass lancets,
    and Sunburst & Winged Crystal Pictogram fascia (`signSlot`: dx=2, dy=4, w=4, h=1).
    """
    cv = Canvas(128, 128)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & 3-Step White Marble Stylobate (y=117..126)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 120, 124, 127)
    draw_ground_shadow(cv, 41, 123, 87, 127)

    # Main marble podium plinth across facade width (x=6..121, y=116..123)
    for step_i, (sx0, sx1, sy0, sy1) in enumerate(
        [(8, 119, 115, 118), (6, 121, 118, 121), (5, 122, 121, 124)]
    ):
        cv.rect(sx0, sy0, sx1, sy1, C("white", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("white", 6 - step_i))
        if sy1 - sy0 >= 2:
            cv.hline(sx0 + 1, sx1 - 1, sy0 + 2, C("coolwhite", 4 - min(2, step_i)))
        for jx in range(sx0 + 12, sx1 - 6, 14):
            cv.p(jx, sy0 + 1, C("coolwhite", 2))

    # ------------------------------------------------------------------
    # B. Main Sanctum Marble Body & 6 Fluted Marble Columns (y=57..116)
    # ------------------------------------------------------------------
    draw_ashlar_wall(cv, 9, 57, 118, 116, ramp="white", alt_ramp="coolwhite", course_h=6, block_w=12, seed=21)

    # Classical marble entablature & gilded triglyph frieze under main eaves (y=57..63)
    cv.rect(8, 57, 119, 63, C("white", 0))
    cv.hline(9, 118, 58, C("white", 2))
    cv.hline(9, 118, 59, C("coolwhite", 4))
    cv.hline(9, 118, 60, C("white", 6))
    cv.hline(9, 118, 61, C("coolwhite", 3))
    cv.hline(9, 118, 62, C("white", 5))
    for tx in range(12, 116, 8):
        cv.rect(tx, 59, tx + 2, 61, C("yellow", 4))
        cv.p(tx + 1, 60, C("yellow", 5))
        cv.p(tx + 2, 61, C("cha", 3))

    # Tall Stained-Glass Lancet Windows in Outer Bays (x=17..25 & x=102..110, y=67..109)
    # and Lower Nave Stained-Glass Lancets Flanking Portal (x=34..42 & x=85..93, y=82..109)
    def draw_stained_lancet(lx0: int, ly0: int, lx1: int, ly1: int, seed_w: int) -> None:
        mid = (lx0 + lx1) * 0.5
        arch_h = 6
        # Molded marble architrave surround
        for y in range(ly0 - 1, ly1 + 2):
            for x in range(lx0 - 1, lx1 + 2):
                dy_top = y - ly0
                if dy_top < arch_h:
                    half_w = (lx1 - lx0) * 0.5 + 1.2 - (arch_h - dy_top) * 0.55
                    if abs(x - mid) > half_w + 1.0:
                        continue
                cv.p(x, y, C("coolwhite", 1 if x > mid else 3))

        # Lancet opening & glowing stained glass
        for y in range(ly0, ly1 + 1):
            dy_top = y - ly0
            for x in range(lx0, lx1 + 1):
                if dy_top < arch_h:
                    half_w = (lx1 - lx0) * 0.5 - (arch_h - dy_top) * 0.58
                    if abs(x - mid) > half_w + 0.35:
                        continue
                    if abs(x - mid) > half_w - 0.65:
                        cv.p(x, y, C("steel", 0))
                        continue
                if x in (lx0, lx1) or y == ly1:
                    cv.p(x, y, C("steel", 0))
                    continue
                # Leaded Gothic muntins (horizontal transoms + central mullion, zero X slashes)
                if int(abs(x - mid)) == 0 and dy_top > 5:
                    cv.p(x, y, C("steel", 1))
                elif (y - ly0) in (9, 18, 27, 35) and y < ly1 - 2:
                    cv.p(x, y, C("steel", 1))
                else:
                    # Luminous sapphire, cyan-aether, gold & rose stained-glass medallions
                    band = ((y - ly0) // 9 + seed_w) % 4
                    dist_c = abs(x - mid)
                    if dy_top <= 6:
                        # Radiant golden star rose at lancet apex
                        cv.p(x, y, C("yellow", 5 if dist_c < 1.5 else 4))
                    elif band == 0:
                        cv.p(x, y, C("glass", 6 if dist_c < 1.6 else (5 if x < mid else 3)))
                    elif band == 1:
                        cv.p(x, y, C("blue", 5 if dist_c < 1.6 else (4 if x < mid else 2)))
                    elif band == 2:
                        cv.p(x, y, C("teal", 5 if dist_c < 1.6 else 4) if (y % 3 != 0) else C("yellow", 5))
                    else:
                        cv.p(x, y, C("pink", 4 if dist_c < 1.8 else 3) if (y % 4 < 2) else C("orange", 5))

        # Projecting carved marble sill
        cv.rect(lx0 - 2, ly1 + 1, lx1 + 2, ly1 + 3, C("white", 0))
        cv.hline(lx0 - 1, lx1 + 1, ly1 + 2, C("white", 6))

    draw_stained_lancet(17, 67, 25, 108, 0)
    draw_stained_lancet(102, 67, 110, 108, 1)
    draw_stained_lancet(34, 83, 42, 108, 2)
    draw_stained_lancet(85, 83, 93, 108, 3)

    # 6 Fluted White Marble Columns with Gilded Ionic Scrolls & Attic Bases
    def draw_fluted_column(cx0: int, cy0: int, cy1: int) -> None:
        cw = 7  # cx0 .. cx0+6
        cx1 = cx0 + cw - 1
        # Gilded Ionic scroll capital (cy0 .. cy0+5)
        cv.rect(cx0 - 1, cy0, cx1 + 1, cy0 + 4, C("cha", 1))
        cv.hline(cx0, cx1, cy0 + 1, C("yellow", 5))
        cv.hline(cx0 - 1, cx1 + 1, cy0 + 2, C("yellow", 4))
        cv.p(cx0 - 1, cy0 + 3, C("yellow", 5))
        cv.p(cx1 + 1, cy0 + 3, C("cha", 5))
        cv.hline(cx0, cx1, cy0 + 3, C("cha", 6))
        cv.hline(cx0, cx1, cy0 + 4, C("white", 3))
        # Fluted marble shaft (cy0+5 .. cy1-4)
        flute_tones = [0, 5, 6, 3, 6, 4, 0]
        for y in range(cy0 + 5, cy1 - 3):
            for dx, t in enumerate(flute_tones):
                if t == 0:
                    cv.p(cx0 + dx, y, C("white", 0))
                else:
                    adj = -1 if (y < cy0 + 8) else (1 if (dx in (1, 2) and y % 7 == 0) else 0)
                    use_r = "coolwhite" if dx in (3, 5) else "white"
                    cv.p(cx0 + dx, y, C(use_r, max(2, min(len(R[use_r]) - 1, t + adj))))
        # Molded marble attic base (cy1-3 .. cy1)
        cv.rect(cx0 - 1, cy1 - 3, cx1 + 1, cy1, C("white", 0))
        cv.hline(cx0, cx1, cy1 - 2, C("white", 6))
        cv.hline(cx0 - 1, cx1 + 1, cy1 - 1, C("coolwhite", 4))
        cv.p(cx0 - 1, cy1 - 1, C("white", 0))
        cv.p(cx1 + 1, cy1 - 1, C("white", 0))

    # Outer 4 columns run full facade height (y=64..115); inner 2 columns frame portal below fascia (y=80..115)
    for col_x in (9, 26, 95, 112):
        draw_fluted_column(col_x, 64, 115)
    for col_x in (44, 77):
        draw_fluted_column(col_x, 80, 115)

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Sunburst & Winged Cyan Crystal Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    # Outer gilded bronze & marble fascia frame (x=33..94, y=64..79)
    cv.rect(33, 64, 94, 79, C("cha", 0))
    cv.rect(34, 65, 93, 78, C("yellow", 4))
    cv.hline(34, 93, 65, C("yellow", 5))
    cv.hline(34, 93, 78, C("cha", 4))
    cv.vline(93, 65, 78, C("cha", 5))
    # Inner recessed celestial lapis-navy plate (x=36..91, y=66..77)
    cv.rect(36, 66, 91, 77, C("navy", 0))
    for y in range(67, 77):
        for x in range(37, 91):
            d_mid = abs(x - 63.5)
            tone = 2 if d_mid < 14 else (1 if (x + y) % 3 != 0 else 0)
            cv.p(x, y, C("navy", tone))
    # Corner brass studs
    for sx, sy in ((37, 67), (90, 67), (37, 76), (90, 76)):
        cv.p(sx, sy, C("yellow", 5))

    # Golden Radiant Sunburst Rays behind the Winged Crystal
    sun_rays = [
        (63, 66, 64, 66),
        (58, 67, 59, 68), (68, 67, 69, 68),
        (55, 71, 57, 72), (70, 71, 72, 72),
        (58, 75, 59, 76), (68, 75, 69, 76),
    ]
    for rx0, ry0, rx1, ry1 in sun_rays:
        cv.rect(rx0, ry0, rx1, ry1, C("yellow", 4))
    # Golden halo ring around crystal center (63.5, 71.5)
    for y in range(67, 77):
        for x in range(57, 71):
            d = math.hypot(x - 63.5, y - 71.5)
            if 4.3 <= d <= 5.5:
                cv.p(x, y, C("yellow", 5 if y < 72 else 3))

    # Symmetrical 3-Tier Alabaster & Gold Feathered Wings (Left x=40..58, Right x=69..87)
    wing_rows = [
        (68, 41, 56, 6, 5),  # Upper swept primary feather
        (69, 40, 58, 6, 6),
        (70, 42, 58, 5, 4),
        (71, 43, 57, 6, 5),  # Middle feather tier
        (72, 45, 57, 4, 3),
        (73, 46, 56, 5, 4),  # Lower secondary feather tier
        (74, 49, 56, 4, 3),
        (75, 52, 55, 3, 2),
    ]
    for wy, lx_tip, lx_root, w_hi, w_lo in wing_rows:
        # Left wing
        for x in range(lx_tip, lx_root + 1):
            is_tip = x <= lx_tip + 1
            cv.p(x, wy, C("yellow", 5) if is_tip else C("white", w_hi if (wy % 2 == 1) else w_lo))
        # Mirrored right wing
        rx_root = 127 - lx_root
        rx_tip = 127 - lx_tip
        for x in range(rx_root, rx_tip + 1):
            is_tip = x >= rx_tip - 1
            cv.p(x, wy, C("yellow", 5) if is_tip else C("white", max(3, w_hi - 1) if (wy % 2 == 1) else w_lo))

    # Central Faceted Cyan-White Aether Diamond Crystal (x=60..67, y=66..77)
    for y in range(66, 78):
        half = 3 - abs(y - 71.5) * 0.55
        for x in range(59, 69):
            dx = abs(x - 63.5)
            if dx <= half + 0.55:
                if dx > half - 0.35:
                    cv.p(x, y, C("glass", 1))
                elif x <= 63 and y <= 71:
                    cv.p(x, y, C("white", 6) if (dx < 1.2 and y >= 69) else C("glass", 6))
                elif x <= 63:
                    cv.p(x, y, C("teal", 5))
                else:
                    cv.p(x, y, C("glass", 5 if y <= 71 else 3))

    # ------------------------------------------------------------------
    # D. Centered South Sanctuary Portal, Stairs & Aether Braziers (x=48..79, y=80..126)
    # ------------------------------------------------------------------
    # Grand Romanesque-Celeste Archway (x=51..76, y=81..115)
    arch_cx, arch_cy = 63.5, 91.0
    for y in range(80, 116):
        for x in range(51, 77):
            if y < 91:
                d = math.hypot(x - arch_cx, (y - arch_cy) * 1.05)
                if d > 13.0:
                    continue
                if d >= 10.2:
                    # Carved marble arch voussoirs & gilded keystone
                    if abs(x - arch_cx) <= 1.8 and y <= 82:
                        cv.p(x, y, C("yellow", 5 if y == 80 else 4))
                    else:
                        cv.p(x, y, C("white", 0 if d >= 12.1 else (6 if x < arch_cx else 4)))
                    continue
            else:
                if x in (51, 76):
                    cv.p(x, y, C("white", 0))
                    continue
                if x in (52, 75):
                    cv.p(x, y, C("coolwhite", 5 if x == 52 else 3))
                    continue

            # Inner sanctuary transom & double bronze-ivory doors (x=53..74, y=83..115)
            if y < 92:
                # Radiant cyan-gold stained fanlight above sanctuary doors
                d_in = math.hypot(x - arch_cx, y - 91.0)
                if int(d_in) == 5 or abs(x - arch_cx) < 0.6:
                    cv.p(x, y, C("yellow", 4))
                else:
                    cv.p(x, y, C("glass", 6 if d_in < 4.5 else 4))
            elif y == 92:
                cv.p(x, y, C("cha", 5))
            else:
                # Carved sanctuary double doors (x=53..63 and x=64..74)
                if x in (63, 64):
                    cv.p(x, y, C("wood", 0))
                elif x in (53, 74) or y == 115:
                    cv.p(x, y, C("wood", 1))
                else:
                    leaf_mid = 58 if x < 63 else 69
                    in_panel = (abs(x - leaf_mid) <= 3) and (95 <= y <= 103 or 106 <= y <= 113)
                    if in_panel:
                        if abs(x - leaf_mid) == 3 or y in (95, 103, 106, 113):
                            cv.p(x, y, C("cha", 5 if y in (95, 106) else 3))
                        else:
                            cv.p(x, y, C("cedar", 4 if x < leaf_mid else 3))
                    else:
                        cv.p(x, y, C("wood", 3 if x < 64 else 2))

    # Glowing cyan crystal sanctuary door handles
    cv.rect(61, 104, 62, 106, C("glass", 6))
    cv.rect(65, 104, 66, 106, C("glass", 5))

    # Broad Sanctuary Entrance Stairs at Center South (dx=3..4, x=44..83, y=116..126)
    for s_idx, (sx0, sx1, sy) in enumerate(
        [(47, 80, 116), (46, 81, 118), (45, 82, 120), (44, 83, 122), (43, 84, 124)]
    ):
        cv.rect(sx0, sy, sx1, sy + 2, C("white", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("white", 6))
        cv.hline(sx0 + 1, sx1 - 1, sy + 1, C("coolwhite", 4 - (s_idx % 2)))
    # Stepped marble cheek-walls flanking the stairs
    for side_x0 in (43, 81):
        cv.rect(side_x0, 113, side_x0 + 3, 125, C("white", 0))
        cv.rect(side_x0 + 1, 114, side_x0 + 2, 124, C("white", 5 if side_x0 == 43 else 4))

    # Twin Sacred Cyan Aether-Flame Braziers on Pedestals (x=37..43 and x=84..90, y=104..122)
    for bx in (39, 86):
        # Marble pedestal
        cv.rect(bx - 2, 113, bx + 2, 121, C("white", 0))
        cv.rect(bx - 1, 114, bx + 1, 120, C("white", 5))
        # Gilded bronze fire bowl
        cv.rect(bx - 3, 110, bx + 3, 113, C("cha", 1))
        cv.hline(bx - 2, bx + 2, 111, C("yellow", 5))
        cv.hline(bx - 2, bx + 2, 112, C("cha", 5))
        # Dancing cyan-white sacred aether flame
        cv.hline(bx - 2, bx + 2, 109, C("glass", 5))
        cv.hline(bx - 1, bx + 1, 108, C("teal", 5))
        cv.hline(bx - 1, bx + 1, 107, C("white", 6))
        cv.p(bx, 106, C("glass", 6))
        cv.p(bx + (1 if bx < 64 else -1), 105, C("glass", 4))

    # ------------------------------------------------------------------
    # E. Grand 2-Tier 3/4 Azure-Slate Roof + Glowing Cyan Finial (y=2..57)
    # ------------------------------------------------------------------
    # Cast 2px overhanging eaves shadow onto top of marble entablature
    cv.darken_rect(8, 57, 119, 58, steps=2)

    # Lower Main 3/4 Azure-Slate Roof Plane (y=34..56, x tapers from 12..115 to 4..123)
    for y in range(34, 57):
        t = (y - 34) / 22.0
        rx0 = int(round(12 - t * 8))
        rx1 = int(round(115 + t * 8))
        course = (y - 34) // 4
        ry = (y - 34) % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (34, 56):
                cv.p(x, y, C("blue", 0))
                continue
            if y == 55:
                # Gilded eaves trim & azure drip edge
                cv.p(x, y, C("yellow", 4 if (x % 4 != 0) else 2))
                continue
            sx = (x + stagger) % 8
            n = _hnoise(x // 8 + course, course, 77)
            sun = 1 if (x < 62 and y < 48) else (0 if x < 92 else -1)
            if ry == 3 and sx in (2, 3, 4, 5):
                # Scalloped fishscale slate bottom lip
                cv.p(x, y, C("blue", max(1, 2 + sun)))
            elif sx == 0 and ry < 3:
                cv.p(x, y, C("kawara", max(1, 2 + sun)))
            else:
                tone = max(1, min(5, 3 + sun + (1 if ry == 1 else 0) + (1 if n % 7 == 0 else 0)))
                use_r = "blue" if (n % 4 != 0) else "tile"
                cv.p(x, y, C(use_r, tone))

        # Gilded diagonal hip ribs near left and right slopes
        hip_l = rx0 + 2 + int((22 - (y - 34)) * 0.25)
        hip_r = rx1 - 2 - int((22 - (y - 34)) * 0.25)
        if rx0 < hip_l < rx1:
            cv.p(hip_l, y, C("yellow", 4))
            cv.p(hip_l + 1, y, C("cha", 4))
        if rx0 < hip_r < rx1:
            cv.p(hip_r, y, C("cha", 5))
            cv.p(hip_r - 1, y, C("yellow", 3))

    # Marble Clerestory Drum Between Roof Tiers (x=24..103, y=29..35)
    cv.rect(24, 29, 103, 35, C("white", 0))
    for x in range(25, 103):
        cv.p(x, 30, C("coolwhite", 3))
        cv.p(x, 31, C("white", 6 if x < 68 else 4))
        cv.p(x, 32, C("glass", 5) if (x % 8 in (3, 4, 5)) else C("coolwhite", 4))
        cv.p(x, 33, C("glass", 3) if (x % 8 in (3, 4, 5)) else C("white", 5))
        cv.p(x, 34, C("yellow", 4 if x % 2 == 0 else 3))

    # Upper Sanctum Azure-Slate Roof Tier (y=14..29, x tapers from 33..94 to 21..106)
    for y in range(14, 30):
        t = (y - 14) / 15.0
        ux0 = int(round(33 - t * 12))
        ux1 = int(round(94 + t * 12))
        course = (y - 14) // 3
        ry = (y - 14) % 3
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(ux0, ux1 + 1):
            if x in (ux0, ux1) or y == 29:
                cv.p(x, y, C("blue", 0))
            elif y == 14:
                cv.p(x, y, C("cha", 1))
            elif y == 15:
                # Ornate gilded ridge cresting
                cv.p(x, y, C("yellow", 5 if x % 3 != 0 else 3))
            elif y == 28:
                cv.p(x, y, C("yellow", 4))
            else:
                sx = (x + stagger) % 6
                sun = 1 if x < 64 else (0 if x < 82 else -1)
                if sx == 0:
                    cv.p(x, y, C("blue", max(1, 2 + sun)))
                else:
                    cv.p(x, y, C("blue", max(2, min(5, 4 + sun - (1 if ry == 2 else 0)))))

    # Central Marble Rose-Oculus Pediment Dormer with 3/4 Slate Roof Cap (x=48..79, y=18..38)
    for y in range(18, 39):
        half_w = min(15, 2 + int((y - 18) * 0.95))
        gx0, gx1 = int(63.5 - half_w), int(63.5 + half_w)
        for x in range(gx0, gx1 + 1):
            dist_e = half_w - abs(x - 63.5)
            if dist_e <= 0.8 or y == 38:
                cv.p(x, y, C("blue", 0) if dist_e <= 0.8 and y < 34 else C("white", 0))
            elif dist_e <= 2.3 and y < 34:
                # 3/4 sloped azure-slate dormer roof verge
                cv.p(x, y, C("blue", 4 if x < 64 else 2))
            elif dist_e <= 3.4 and y < 35:
                # Gilded raking cornice
                cv.p(x, y, C("yellow", 5 if x < 64 else 4))
            else:
                # Carved marble ashlar courses inside pediment
                is_joint = ((y % 4) == 0)
                cv.p(x, y, C("coolwhite", 4 if is_joint else 5) if x >= 64 else C("white", 5 if is_joint else 6))
    # Glowing Cyan Rose-Oculus Window Inside Pediment (center 63.5, 30.5, r=5.2)
    for y in range(25, 37):
        for x in range(58, 70):
            d = math.hypot(x - 63.5, y - 30.5)
            if d <= 5.3:
                if d >= 4.2:
                    cv.p(x, y, C("cha", 4 if y < 31 else 2))
                elif d <= 1.6:
                    cv.p(x, y, C("white", 6))
                elif abs(x - 63.5) < 0.7 or abs(y - 30.5) < 0.7:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("glass", 6 if y < 31 else 4))

    # Twin Gilded Acroterion Pinnacles on Upper Ridge Ends (x=33 & x=94, y=9..15)
    # and Eaves Winged Finials (x=6 & x=121, y=49..55)
    for px in (33, 94):
        cv.vline(px, 9, 14, C("yellow", 5))
        cv.hline(px - 1, px + 1, 12, C("yellow", 4))
        cv.p(px, 8, C("glass", 6))
    for px in (6, 121):
        cv.rect(px - 1, 50, px + 1, 54, C("white", 0))
        cv.vline(px, 50, 53, C("white", 6))
        cv.p(px, 49, C("yellow", 5))

    # Central Glowing Cyan Aether Crystal Spire Finial (x=58..69, y=2..17)
    # Gilded lotus crown base (y=13..17)
    cv.rect(58, 14, 69, 16, C("cha", 1))
    cv.hline(59, 68, 15, C("yellow", 5))
    cv.hline(60, 67, 13, C("yellow", 4))
    # Faceted tall cyan crystal spire (y=2..13)
    for y in range(2, 14):
        half = max(0.5, 3.6 - abs(y - 8.5) * 0.48)
        for x in range(59, 69):
            dx = abs(x - 63.5)
            if dx <= half + 0.45:
                if dx > half - 0.35 and y > 3:
                    cv.p(x, y, C("glass", 2))
                elif x <= 63:
                    cv.p(x, y, C("white", 6) if (dx < 1.2 and 5 <= y <= 10) else C("glass", 6))
                else:
                    cv.p(x, y, C("teal", 5 if y <= 8 else 4))
    # Floating starlight motes beside crystal tip
    for mx, my in ((57, 6), (70, 5), (56, 10), (71, 9)):
        cv.p(mx, my, C("glass", 6))

    return cv


# ==============================================================================
# 2. Skyfarer Airship Guild Hall — `si-f18-bld-airship-guild-hall.png` (128x112px)
# ==============================================================================
def build_airship_guild_hall() -> Canvas:
    """8x7 tiles (128x112px): Ribbed oxidized verdigris-bronze dome + celeste stone
    stepped gables (roof 42.9% height y=2..49), 2F brass astrolabe balcony, and
    Brass Propeller & Winged Anchor Pictogram fascia (`signSlot`: dx=2, dy=4, w=4, h=1).
    """
    cv = Canvas(128, 112)

    # ------------------------------------------------------------------
    # A. Contact Shadow & Rusticated Celeste Stone Plinth (y=103..111)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 105, 124, 111)
    draw_ground_shadow(cv, 43, 107, 85, 111)

    cv.rect(6, 102, 121, 107, C("stone", 0))
    cv.hline(7, 120, 103, C("stone", 6))
    cv.hline(7, 120, 104, C("stone", 4))
    cv.hline(7, 120, 105, C("pavement", 4))
    cv.hline(7, 120, 106, C("stone", 2))

    # ------------------------------------------------------------------
    # B. 1F & 2F Celeste Stone Guild Facade (y=46..102)
    # ------------------------------------------------------------------
    draw_ashlar_wall(cv, 7, 46, 120, 102, ramp="stone", alt_ramp="coolwhite", course_h=6, block_w=11, seed=42)

    # Rusticated corner quoins on outer walls (x=7..12 and x=115..120)
    for qy in range(48, 101, 6):
        w_q = 6 if ((qy // 6) % 2 == 0) else 4
        cv.rect(7, qy, 7 + w_q, qy + 4, C("stone", 0))
        cv.rect(8, qy + 1, 6 + w_q, qy + 3, C("coolwhite", 5))
        cv.rect(120 - w_q, qy, 120, qy + 4, C("stone", 0))
        cv.rect(121 - w_q, qy + 1, 119, qy + 3, C("stone", 4))

    # Molded belt course between 2F and 1F around fascia (y=63..65 & y=78..80)
    cv.rect(6, 62, 121, 65, C("stone", 0))
    cv.hline(7, 120, 63, C("coolwhite", 5))
    cv.hline(7, 120, 64, C("stone", 3))

    # Left & Right 2F Arched Navigator Chart Windows (x=15..32 and x=95..112, y=48..61)
    def draw_guild_2f_window(wx0: int, wx1: int) -> None:
        mid = (wx0 + wx1) * 0.5
        for y in range(47, 62):
            for x in range(wx0 - 1, wx1 + 2):
                if y < 52 and abs(x - mid) > (wx1 - wx0) * 0.5 + 1.2 - (52 - y) * 0.65:
                    continue
                if x in (wx0 - 1, wx1 + 1) or y in (47, 61):
                    cv.p(x, y, C("stone", 0))
                elif x in (wx0, wx1) or y == 48:
                    cv.p(x, y, C("cha", 4))
                else:
                    # Warm lit chart-room interior + hanging brass globe silhouette
                    if int(abs(x - mid)) == 0 or y == 54:
                        cv.p(x, y, C("wood", 1))
                    elif math.hypot(x - (mid - 3), y - 57) <= 2.3:
                        cv.p(x, y, C("teal", 4))
                    elif y <= 52:
                        cv.p(x, y, C("yellow", 5 if abs(x - mid) < 4 else 4))
                    else:
                        cv.p(x, y, C("orange", 5 if x < mid else 4))

    draw_guild_2f_window(15, 32)
    draw_guild_2f_window(95, 112)

    # Central 2F Navigator's Balcony + Brass Astrolabe Sphere (x=42..85, y=45..63)
    # Arched French doors behind balcony (x=46..81, y=46..61)
    cv.rect(46, 46, 81, 61, C("wood", 0))
    for fx0, fx1 in ((48, 57), (70, 79)):
        cv.rect(fx0, 48, fx1, 60, C("glass", 2))
        for fy in range(49, 60):
            for fx in range(fx0 + 1, fx1):
                if fy <= 51:
                    cv.p(fx, fy, C("yellow", 5))
                elif fy <= 56:
                    cv.p(fx, fy, C("orange", 5 if fx < (fx0 + fx1) // 2 else 4))
                else:
                    cv.p(fx, fy, C("wood", 3))
        cv.p(fx0 + 1, 49, C("white", 6))
        cv.vline((fx0 + fx1) // 2, 48, 60, C("wood", 1))
        cv.hline(fx0, fx1, 54, C("wood", 1))

    # Spinning Brass Astrolabe & Armillary Sphere Mounted at Balcony Center (cx=63.5, cy=52.5, r=6.5)
    acx, acy = 63.5, 52.5
    for y in range(45, 60):
        for x in range(56, 72):
            d = math.hypot(x - acx, y - acy)
            if 5.2 <= d <= 6.5:
                # Outer brass meridian ring
                cv.p(x, y, C("yellow", 5 if (x < acx and y < acy) else 4))
            elif abs((x - acx) * 0.55 + (y - acy)) <= 0.9 and d < 5.5:
                # Tilted ecliptic brass band
                cv.p(x, y, C("cha", 6))
            elif abs((x - acx) * -0.55 + (y - acy)) <= 0.9 and d < 5.5:
                cv.p(x, y, C("yellow", 4))
            elif d <= 2.2:
                # Glowing cyan aether-lodestone core
                cv.p(x, y, C("white", 6 if d < 1.1 else 5) if y <= 52 else C("glass", 6))
    # Pedestal & Wrought-Brass Balcony Balustrade (x=42..85, y=57..63)
    cv.rect(62, 58, 65, 61, C("cha", 4))
    cv.rect(42, 57, 85, 58, C("cha", 1))
    cv.hline(43, 84, 57, C("yellow", 5))
    for bx in range(44, 84, 3):
        cv.vline(bx, 58, 61, C("cha", 5 if bx % 2 == 0 else 4))
    cv.rect(41, 61, 86, 63, C("stone", 0))
    cv.hline(42, 85, 62, C("coolwhite", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=4, w=4, h=1 -> x=32..95, y=64..79)
    #    Brass 3-Blade Propeller & Winged Sky-Anchor Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    cv.rect(32, 64, 95, 79, C("cha", 0))
    cv.rect(33, 65, 94, 78, C("cha", 5))
    cv.hline(33, 94, 65, C("yellow", 5))
    cv.hline(33, 94, 78, C("cha", 2))
    # Dark riveted naval-slate signboard plate (x=35..92, y=66..77)
    cv.rect(35, 66, 92, 77, C("kuro", 1))
    for y in range(67, 77):
        for x in range(36, 92):
            cv.p(x, y, C("navy", 1 if (x + y) % 3 == 0 else 0))
    for rx, ry in ((36, 67), (91, 67), (36, 76), (91, 76), (60, 67), (60, 76)):
        cv.p(rx, ry, C("yellow", 5))

    # Left Emblem (x=39..56, y=66..77): Crisp 3-Blade Brass Airship Propeller + Motion Arcs
    pcx, pcy = 47.5, 71.5
    # Subtle cyan slipstream ring
    for y in range(66, 78):
        for x in range(40, 56):
            d = math.hypot(x - pcx, y - pcy)
            if 5.2 <= d <= 5.9 and ((x + y) % 2 == 0):
                cv.p(x, y, C("glass", 5))
    # 3 Swept Brass Blades at -90 deg, +30 deg, +150 deg
    for deg in (-90, 30, 150):
        rad = math.radians(deg)
        for step in range(2, 7):
            bx = int(round(pcx + math.cos(rad) * step))
            by = int(round(pcy + math.sin(rad) * step * 0.92))
            px_perp = int(round(-math.sin(rad)))
            py_perp = int(round(math.cos(rad)))
            cv.p(bx, by, C("yellow", 5))
            if 2 <= step <= 5:
                cv.p(bx + px_perp, by + py_perp, C("cha", 6))
    # Silver-brass propeller spinner hub
    cv.rect(46, 70, 49, 73, C("cha", 4))
    cv.rect(47, 71, 48, 72, C("white", 6))

    # Center compass diamond divider (x=59..61, y=70..73)
    cv.p(60, 70, C("glass", 6))
    cv.hline(59, 61, 71, C("white", 6))
    cv.hline(59, 61, 72, C("glass", 5))
    cv.p(60, 73, C("glass", 4))

    # Right Emblem (x=64..89, y=66..77): Winged Celestial Sky-Anchor
    ax = 76
    # Swept golden-alabaster wings flanking the anchor shank (x=64..74 and x=78..88)
    for wy, span, col_r, col_i in (
        (68, 11, "white", 6),
        (69, 12, "white", 5),
        (70, 10, "yellow", 5),
        (71, 8, "white", 5),
        (72, 6, "yellow", 4),
    ):
        for dx in range(3, span + 1):
            cv.p(ax - dx, wy, C("yellow", 5) if dx >= span - 1 else C(col_r, col_i))
            cv.p(ax + dx, wy, C("yellow", 5) if dx >= span - 1 else C(col_r, max(3, col_i - 1)))
    # Anchor ring, cross-stock, vertical shank & curved flukes
    cv.hline(ax - 1, ax + 1, 66, C("yellow", 5))
    cv.p(ax - 1, 67, C("yellow", 5))
    cv.p(ax + 1, 67, C("cha", 6))
    cv.hline(ax - 4, ax + 4, 69, C("steel", 6))
    cv.vline(ax, 68, 76, C("white", 6))
    cv.vline(ax + 1, 68, 76, C("steel", 5))
    # Curved anchor flukes at bottom (y=74..77)
    for dx, fy in ((-5, 73), (-4, 74), (-3, 75), (-2, 76), (-1, 76), (2, 76), (3, 76), (4, 75), (5, 74), (6, 73)):
        cv.p(ax + dx, fy, C("white", 6) if dx < 0 else C("steel", 6))
    cv.p(ax - 5, 72, C("yellow", 5))
    cv.p(ax + 6, 72, C("yellow", 5))

    # ------------------------------------------------------------------
    # D. 1F Showcase Windows & Centered Guild Double Doors (y=80..109)
    # ------------------------------------------------------------------
    # Left 1F Airship Dispatch & Hull-Model Showcase Window (x=12..39, y=81..99)
    cv.rect(12, 81, 39, 99, C("wood", 0))
    cv.rect(13, 82, 38, 98, C("cha", 4))
    cv.rect(14, 83, 37, 97, C("wood", 2))
    # Warm interior parchment flight-route board (x=16..25, y=85..92)
    cv.rect(16, 85, 25, 92, C("cream", 5))
    cv.hline(17, 24, 87, C("blue", 3))
    cv.hline(17, 22, 89, C("red", 3))
    cv.p(18, 86, C("red", 4))
    cv.p(23, 90, C("teal", 4))
    # Miniature wooden airship model displayed on right half of window (x=27..35, y=86..95)
    cv.rect(28, 86, 34, 89, C("cream", 6))
    cv.hline(29, 33, 87, C("blue", 4))
    cv.rect(29, 91, 33, 93, C("cha", 6))
    cv.vline(31, 93, 96, C("yellow", 4))
    # Diagonal glass reflection glint & stone sill
    cv.line(15, 85, 19, 89, C("glass", 6))
    cv.rect(11, 99, 40, 101, C("stone", 0))
    cv.hline(12, 39, 100, C("coolwhite", 5))

    # Right 1F Barometer, Brass Gauges & Mooring Gear Showcase Window (x=88..115, y=81..99)
    cv.rect(88, 81, 115, 99, C("wood", 0))
    cv.rect(89, 82, 114, 98, C("cha", 4))
    cv.rect(90, 83, 113, 97, C("wood", 2))
    # Circular brass barometer dials (x=93..98 & x=101..106, y=85..90)
    for gx in (94, 102):
        cv.rect(gx, 85, gx + 4, 89, C("yellow", 5))
        cv.rect(gx + 1, 86, gx + 3, 88, C("cream", 6))
        cv.p(gx + 2, 87, C("red", 3))
    # Glowing cyan aether lantern & coiled rope on display shelf
    cv.rect(108, 86, 111, 92, C("glass", 6))
    cv.hline(91, 112, 93, C("cedar", 4))
    cv.rect(93, 94, 99, 96, C("straw", 4))
    cv.line(91, 85, 95, 89, C("glass", 6))
    cv.rect(87, 99, 116, 101, C("stone", 0))
    cv.hline(88, 115, 100, C("coolwhite", 5))

    # Centered South Entrance (`dx=3..4`, x=48..79, y=80..108)
    cv.rect(48, 80, 79, 105, C("stone", 0))
    cv.rect(49, 81, 78, 104, C("coolwhite", 5))
    cv.rect(51, 82, 76, 104, C("wood", 0))
    # Brass-mullioned fanlight transom (y=83..87)
    for y in range(83, 88):
        for x in range(52, 76):
            if x in (58, 63, 64, 69) or y == 87:
                cv.p(x, y, C("cha", 5))
            else:
                cv.p(x, y, C("yellow", 5 if y <= 85 else 4))
    # Heavy mahogany & riveted brass guild double doors (x=52..75, y=88..104)
    for y in range(88, 105):
        for x in range(52, 76):
            if x in (63, 64):
                cv.p(x, y, C("wood", 0))
            elif y in (90, 97, 103):
                cv.p(x, y, C("cha", 5 if (x % 3 != 0) else 6))
            elif x in (54, 61, 66, 73):
                cv.p(x, y, C("wood", 4))
            else:
                cv.p(x, y, C("wood", 3 if x < 64 else 2))
    # Brass ring handles
    cv.rect(60, 95, 61, 96, C("yellow", 5))
    cv.rect(66, 95, 67, 96, C("yellow", 5))

    # Guild Stone Steps & Flanking Brass Airship Mooring Bollards (y=103..109)
    for sy, sx0, sx1, st in ((104, 47, 80, 6), (106, 45, 82, 5), (108, 44, 83, 4)):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", st))
    for bol_x in (43, 84):
        cv.rect(bol_x - 1, 99, bol_x + 1, 106, C("cha", 1))
        cv.vline(bol_x, 100, 105, C("cha", 6))
        cv.hline(bol_x - 2, bol_x + 2, 100, C("yellow", 5))

    # ------------------------------------------------------------------
    # E. Oxidized Verdigris-Bronze Dome + Stepped Celeste Gables (y=2..48)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 46, 120, 47, steps=2)

    # Left & Right 3/4 Slate Wing Roofs (y=22..46, x=4..123)
    for y in range(22, 47):
        t = (y - 22) / 24.0
        wx0 = int(round(10 - t * 6))
        wx1 = int(round(117 + t * 6))
        course = (y - 22) // 4
        ry = (y - 22) % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(wx0, wx1 + 1):
            if x in (wx0, wx1) or y in (22, 46):
                cv.p(x, y, C("rooftile", 0))
            elif y == 45:
                cv.p(x, y, C("cha", 5 if x % 3 != 0 else 3))
            else:
                sx = (x + stagger) % 8
                sun = 1 if x < 60 else (0 if x < 92 else -1)
                if sx == 0 or ry == 3:
                    cv.p(x, y, C("rooftile", max(1, 2 + sun)))
                else:
                    cv.p(x, y, C("rooftile", max(2, min(6, 4 + sun + (1 if ry == 1 else 0)))))

    # Twin Stepped Celeste Stone Dutch Gables on Left (x=13..35) & Right (x=92..114), y=18..46
    def draw_stepped_gable(gx0: int, gx1: int) -> None:
        mid = (gx0 + gx1) // 2
        steps = [(42, 11), (37, 9), (32, 7), (27, 5), (22, 3), (18, 1)]
        for y in range(18, 47):
            half = 11
            for sy_top, shalf in steps:
                if y <= sy_top:
                    half = shalf
            lx, rx = mid - half, mid + half
            ry_g = (y - 18) % 5
            stagger_g = 4 if (((y - 18) // 5) % 2 == 1) else 0
            for x in range(lx, rx + 1):
                if x in (lx, rx) or y == 18:
                    cv.p(x, y, C("stone", 0))
                elif x in (lx + 1, rx - 1):
                    cv.p(x, y, C("coolwhite", 5 if x < mid else 3))
                elif ry_g == 0 or ((x + stagger_g) % 8 == 0):
                    cv.p(x, y, C("stone", 3))
                else:
                    cv.p(x, y, C("coolwhite", 4) if (x < mid and ry_g == 1) else C("stone", 5 if x < mid else 4))
        # Brass ball finial + circular bullseye attic vent in each gable
        cv.rect(mid - 1, 15, mid + 1, 17, C("yellow", 5))
        for y in range(29, 38):
            for x in range(mid - 4, mid + 5):
                d = math.hypot(x - mid, y - 33)
                if d <= 4.1:
                    cv.p(x, y, C("cha", 4) if d >= 3.0 else C("glass", 5 if y < 33 else 3))

    draw_stepped_gable(13, 35)
    draw_stepped_gable(92, 114)

    # Grand Ribbed Oxidized Verdigris-Bronze Central Dome (cx=63.5, x=36..91, y=14..44)
    dcx, dcy = 63.5, 42.0
    rx_dome, ry_dome = 27.5, 28.0
    for y in range(14, 43):
        for x in range(35, 93):
            nx = (x - dcx) / rx_dome
            ny = (y - dcy) / ry_dome
            r2 = nx * nx + ny * ny
            if r2 > 1.0:
                continue
            r_norm = math.sqrt(r2)
            if r_norm >= 0.94:
                cv.p(x, y, C("teal", 0))
                continue
            # Meridian angle for bronze structural ribs
            nz = math.sqrt(max(0.01, 1.0 - r2))
            lon = math.atan2(nx, nz)  # -pi/2 .. +pi/2
            rib_pos = (lon / (math.pi * 0.5)) * 3.0
            on_rib = abs(rib_pos - round(rib_pos)) < 0.11
            on_lat = y in (22, 31, 39)
            if on_rib or on_lat:
                cv.p(x, y, C("yellow", 4) if (nx < -0.05 and y < 32) else C("cha", 5 if nx < 0.25 else 3))
            else:
                # Sunlit top-left verdigris copper vs shaded right oxidized patina
                light = (-nx * 0.62 - ny * 0.55 + nz * 0.45)
                n = _hnoise(x // 2, y // 2, 91)
                if light > 0.68:
                    cv.p(x, y, C("teal", 5))
                elif light > 0.42:
                    cv.p(x, y, C("teal", 4) if n % 3 != 0 else C("moss", 5))
                elif light > 0.16:
                    cv.p(x, y, C("teal", 3) if n % 4 != 0 else C("midori", 4))
                elif light > -0.08:
                    cv.p(x, y, C("teal", 2))
                else:
                    cv.p(x, y, C("teal", 1))

    # Riveted Brass Dome Drum Ring (x=35..92, y=41..45)
    cv.rect(35, 41, 92, 45, C("cha", 1))
    cv.hline(36, 91, 42, C("yellow", 5))
    cv.hline(36, 91, 43, C("cha", 5))
    for rx in range(38, 90, 4):
        cv.p(rx, 43, C("yellow", 5))
    cv.hline(36, 91, 44, C("cha", 3))

    # Cupola Lantern & Brass Airship Weathervane atop Dome (x=57..70, y=2..15)
    cv.rect(57, 10, 70, 15, C("cha", 1))
    cv.hline(58, 69, 10, C("yellow", 5))
    for lx in range(59, 69):
        cv.vline(lx, 11, 14, C("cha", 5) if lx in (59, 63, 64, 68) else C("glass", 6 if lx < 64 else 4))
    # Mini dome cap & directional brass airship weathervane (y=2..9)
    cv.hline(59, 68, 9, C("teal", 4))
    cv.hline(61, 66, 8, C("teal", 5))
    cv.vline(63, 2, 8, C("cha", 5))
    cv.vline(64, 3, 8, C("yellow", 5))
    # Tiny golden airship silhouette weathervane at y=4..6 (x=59..69)
    cv.hline(59, 68, 5, C("yellow", 5))
    cv.hline(60, 66, 4, C("yellow", 5))
    cv.p(68, 4, C("cha", 6))
    cv.p(68, 6, C("cha", 6))

    return cv


# ==============================================================================
# 3. Floating Cloud-Harbor Inn — `si-f18-bld-cloud-inn-tavern.png` (112x96px)
# ==============================================================================
def build_cloud_inn_tavern() -> Canvas:
    """7x6 tiles (112x96px): Sky-cedar half-timbered 2-story gable roof (42.7% height
    y=2..42), warm lantern windows, and Cloud-Pillow & Foaming Mug Pictogram fascia
    (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Contact Shadow & Flagstone Foundation Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 5, 90, 108, 95)
    draw_ground_shadow(cv, 38, 91, 74, 95)

    cv.rect(7, 87, 104, 91, C("flagstone", 0))
    for x in range(8, 104):
        cv.p(x, 88, C("flagstone", 5 if (x % 7 != 0) else 2))
        cv.p(x, 89, C("flagstone", 4 if ((x + 3) % 7 != 0) else 2))
        cv.p(x, 90, C("flagstone", 2))

    # ------------------------------------------------------------------
    # B. 1F Stone-and-Timber Tavern Wall & Jettying 2F Half-Timbering (y=41..87)
    # ------------------------------------------------------------------
    # 1F Warm plaster & timber base wall (x=8..103, y=63..87)
    cv.rect(8, 63, 103, 87, C("wood", 0))
    for y in range(64, 87):
        for x in range(9, 103):
            n = _hnoise(x // 3, y // 3, 55)
            cv.p(x, y, C("cream", 5 if x < 60 else 4) if n % 4 != 0 else C("kinari", 4))
    # Vertical cedar posts on 1F
    for px in (8, 37, 74, 101):
        cv.rect(px, 63, px + 2, 87, C("wood", 1))
        cv.vline(px + 1, 64, 86, C("cedar", 3))

    # 2F Jettying Half-Timbered Story (x=6..105, y=41..63)
    cv.rect(6, 41, 105, 63, C("wood", 0))
    for y in range(42, 62):
        for x in range(7, 105):
            n = _hnoise(x // 2, y // 2, 63)
            cv.p(x, y, C("cream", 6 if (x < 64 and y < 54) else 5) if n % 5 != 0 else C("kinari", 5))
    # Horizontal & vertical sky-cedar beams + diagonal braces
    cv.rect(6, 41, 105, 43, C("wood", 1))
    cv.hline(7, 104, 42, C("cedar", 3))
    cv.rect(6, 61, 105, 63, C("wood", 0))
    cv.hline(7, 104, 62, C("cedar", 4))
    for bx in (6, 31, 79, 103):
        cv.rect(bx, 42, bx + 2, 62, C("wood", 1))
        cv.vline(bx + 1, 43, 61, C("cedar", 3))
    # Diagonal half-timber braces at outer corners
    cv.line(8, 52, 13, 61, C("wood", 2))
    cv.line(9, 52, 14, 61, C("cedar", 3))
    cv.line(103, 52, 98, 61, C("wood", 2))
    cv.line(102, 52, 97, 61, C("cedar", 2))

    # 2F Cozy Guestroom Casement Windows + Flowerboxes (Left x=12..28, Right x=83..99, y=45..59)
    def draw_inn_2f_window(wx0: int, wx1: int) -> None:
        mid = (wx0 + wx1) // 2
        cv.rect(wx0, 45, wx1, 56, C("wood", 0))
        cv.rect(wx0 + 1, 46, wx1 - 1, 55, C("cedar", 3))
        for px0, px1 in ((wx0 + 2, mid - 1), (mid + 1, wx1 - 2)):
            for y in range(47, 55):
                for x in range(px0, px1 + 1):
                    # Warm golden curtains & bedside lantern glow
                    is_drape = (x == px0 or x == px1) and y < 52
                    cv.p(x, y, C("red", 4) if is_drape else C("yellow", 5 if y < 51 else 4))
            cv.hline(px0, px1, 50, C("wood", 1))
        # Sky-cedar flowerbox brimming with emerald leaves & pink/gold sky-blossoms (y=56..60)
        cv.rect(wx0 - 1, 56, wx1 + 1, 60, C("wood", 0))
        cv.rect(wx0, 57, wx1, 59, C("cedar", 4))
        for fx in range(wx0, wx1 + 1):
            cv.p(fx, 55, C("foliage", 5 if fx % 2 == 0 else 3))
            cv.p(fx, 56, C("foliage", 4 if fx % 3 != 0 else 2))
            if fx % 4 == 1:
                cv.p(fx, 55, C("pink", 5))
            elif fx % 4 == 3:
                cv.p(fx, 55, C("yellow", 5))

    draw_inn_2f_window(12, 28)
    draw_inn_2f_window(83, 99)

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63)
    #    Cloud-Pillow & Foaming Ale Mug Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    # Wrought-iron mounting brackets at sides
    cv.hline(31, 33, 50, C("steel", 1))
    cv.hline(31, 33, 59, C("steel", 1))
    cv.hline(78, 80, 50, C("steel", 1))
    cv.hline(78, 80, 59, C("steel", 1))

    # Carved cedar & brass fascia frame (x=33..78, y=48..62)
    cv.rect(33, 48, 78, 62, C("wood", 0))
    cv.rect(34, 49, 77, 61, C("cha", 5))
    cv.hline(34, 77, 49, C("yellow", 5))
    cv.hline(34, 77, 61, C("cha", 3))
    # Deep twilight-navy painted signboard interior (x=35..76, y=50..60)
    cv.rect(35, 50, 76, 60, C("navy", 0))
    for y in range(50, 61):
        for x in range(36, 76):
            cv.p(x, y, C("navy", 1 if (x + y) % 3 == 0 else 0))

    # Left Pictogram (x=37..55, y=50..59): Pinched-Corner Quilted Pillow Resting on Fluffy Cloud
    # Tiny golden crescent moon at upper-left (x=38..40, y=50..52)
    cv.p(39, 50, C("yellow", 5))
    cv.p(38, 51, C("yellow", 5))
    cv.p(39, 52, C("yellow", 4))
    # Rectangular pinched-ear pillow with 4 corner ears & quilted center button (x=41..53, y=51..57)
    for py in range(52, 57):
        for px in range(42, 53):
            cv.p(px, py, C("white", 6 if (py <= 54 and px <= 50) else 5))
    # 4 pinched pillow corner ears sticking out diagonally + golden corner tassels
    for ex, ey in ((41, 51), (53, 51), (41, 57), (53, 57)):
        cv.p(ex, ey, C("yellow", 5))
    for ex, ey in ((42, 51), (52, 51), (42, 57), (52, 57)):
        cv.p(ex, ey, C("white", 6 if ey == 51 else 4))
    # Quilted diamond stitch dimple in pillow center
    cv.p(47, 54, C("coolwhite", 2))
    cv.p(46, 54, C("coolwhite", 4))
    cv.p(48, 54, C("coolwhite", 4))
    # Billowing azure-white cloud puff cradling the bottom of the pillow (x=38..55, y=57..59)
    for cx_b, r_b in ((41.5, 2.1), (45.5, 2.5), (49.5, 2.5), (53.0, 2.0)):
        for py in range(56, 60):
            for px in range(38, 56):
                if math.hypot(px - cx_b, py - 58.0) <= r_b:
                    cv.p(px, py, C("glass", 6) if py <= 57 else C("blue", 5))

    # Divider golden dot
    cv.p(57, 55, C("yellow", 4))

    # Right Pictogram (x=60..74, y=50..59): Foaming Golden Ale Tavern Mug
    # Mug handle on right (x=71..74, y=53..58)
    cv.hline(71, 73, 53, C("yellow", 5))
    cv.vline(73, 54, 57, C("yellow", 4))
    cv.hline(71, 73, 58, C("cha", 5))
    # Amber oak-and-brass mug body (x=61..70, y=53..59)
    for y in range(53, 60):
        for x in range(61, 71):
            if y == 59:
                cv.p(x, y, C("cha", 4))
            elif x in (61, 70):
                cv.p(x, y, C("cha", 5 if x == 61 else 3))
            elif y == 56:
                cv.p(x, y, C("yellow", 4))
            elif x in (63, 64):
                cv.p(x, y, C("yellow", 5))
            else:
                cv.p(x, y, C("orange", 4 if x < 68 else 3))
    # Overflowing frothy white cloud-foam head (x=60..71, y=50..53)
    for fx, fy, ft in (
        (63, 50, 6), (64, 50, 6), (66, 50, 6), (67, 50, 5),
        (61, 51, 6), (62, 51, 6), (63, 51, 6), (64, 51, 6), (65, 51, 6), (66, 51, 6), (67, 51, 5), (68, 51, 5), (69, 51, 5),
        (60, 52, 6), (61, 52, 6), (62, 52, 5), (63, 52, 6), (64, 52, 6), (65, 52, 5), (66, 52, 6), (67, 52, 5), (68, 52, 5), (69, 52, 4), (70, 52, 5),
        (62, 53, 6), (68, 53, 6), (68, 54, 5),
    ):
        cv.p(fx, fy, C("white", ft))

    # ------------------------------------------------------------------
    # D. 1F Porch Awning, Warm Lanterns, Tavern Windows & South Entrance (y=63..94)
    # ------------------------------------------------------------------
    # Scalloped crimson-and-cream porch awning across center & bays (x=7..104, y=63..68)
    for y in range(63, 69):
        for x in range(7, 105):
            if x in (7, 104) or y == 63:
                cv.p(x, y, C("red", 0))
            else:
                stripe = ((x - 8) // 4) % 2
                if y == 68:
                    if (x % 4) in (1, 2):
                        cv.p(x, y, C("red", 3) if stripe == 0 else C("cream", 5))
                else:
                    tone = 4 if y <= 65 else 3
                    cv.p(x, y, C("red", tone) if stripe == 0 else C("cream", 6 if y <= 65 else 5))

    # Left & Right 1F Warm Lit Tavern Bay Windows (x=11..35 and x=76..100, y=70..84)
    def draw_tavern_1f_window(wx0: int, wx1: int, is_left: bool) -> None:
        cv.rect(wx0, 70, wx1, 84, C("wood", 0))
        cv.rect(wx0 + 1, 71, wx1 - 1, 83, C("cedar", 3))
        for y in range(72, 83):
            for x in range(wx0 + 2, wx1 - 1):
                if x in (wx0 + 9, wx0 + 16) or y == 77:
                    cv.p(x, y, C("wood", 1))
                elif y <= 74:
                    # Warm chandelier glow along top of tavern ceiling
                    cv.p(x, y, C("yellow", 5 if abs(x - (wx0 + 12)) <= 4 else 4))
                elif y >= 80:
                    # Cozy wooden dining table & amber ale mug silhouettes
                    cv.p(x, y, C("wood", 2) if y >= 81 else C("orange", 4 if (x % 4 != 0) else 5))
                else:
                    cv.p(x, y, C("orange", 5 if y <= 76 else 4))
        cv.p(wx0 + 3, 73, C("white", 6))
        if is_left:
            # Cozy oak ale barrel outside left window (x=10..19, y=81..91)
            cv.rect(10, 81, 19, 91, C("wood", 0))
            for by in range(82, 91):
                for bx in range(11, 19):
                    if by in (83, 88):
                        cv.p(bx, by, C("steel", 4 if bx < 15 else 2))
                    else:
                        cv.p(bx, by, C("cedar", 4 if bx < 15 else 2))
            cv.hline(11, 18, 81, C("cedar", 5))
        else:
            # Potted sky-herb planter outside right window (x=91..101, y=82..91)
            cv.rect(92, 85, 100, 91, C("brick", 0))
            cv.rect(93, 86, 99, 90, C("brick", 4))
            for fx in range(91, 102):
                for fy in range(81, 86):
                    if math.hypot(fx - 96.0, fy - 83.5) <= 4.5:
                        cv.p(fx, fy, C("foliage", 5 if fy <= 83 else 3))
            cv.p(94, 82, C("yellow", 5))
            cv.p(98, 83, C("pink", 5))

    draw_tavern_1f_window(11, 35, True)
    draw_tavern_1f_window(76, 100, False)

    # Warm Hanging Brass Tavern Lanterns Flanking the Entrance (x=39 & x=72, y=69..76)
    for lx in (39, 72):
        cv.vline(lx, 69, 70, C("steel", 1))
        cv.rect(lx - 2, 71, lx + 2, 75, C("cha", 1))
        cv.hline(lx - 1, lx + 1, 71, C("cha", 5))
        cv.rect(lx - 1, 72, lx + 1, 74, C("yellow", 5))
        cv.p(lx, 73, C("white", 6))

    # Centered South Tavern Entrance (`x=43..68`, y=69..94)
    cv.rect(43, 69, 68, 89, C("wood", 0))
    cv.rect(44, 70, 67, 88, C("cedar", 4))
    cv.rect(46, 71, 65, 88, C("wood", 1))
    # Double arched oak tavern doors with glowing diamond window panes
    for y in range(72, 89):
        for x in range(47, 65):
            if x in (55, 56):
                cv.p(x, y, C("wood", 0))
            else:
                lmid = 51 if x < 55 else 60
                if abs(x - lmid) + abs(y - 76) <= 2:
                    cv.p(x, y, C("yellow", 5) if abs(x - lmid) + abs(y - 76) <= 1 else C("orange", 4))
                elif y in (81, 86):
                    cv.p(x, y, C("steel", 3))
                else:
                    cv.p(x, y, C("wood", 3 if (x % 2 == 0) else 2))
    cv.p(53, 82, C("yellow", 5))
    cv.p(58, 82, C("yellow", 5))

    # Welcoming 2-Step Flagstone Porch Threshold (x=40..71, y=89..94)
    cv.rect(41, 89, 70, 91, C("flagstone", 0))
    cv.hline(42, 69, 90, C("flagstone", 5))
    cv.rect(39, 91, 72, 93, C("flagstone", 0))
    cv.hline(40, 71, 92, C("flagstone", 4))

    # ------------------------------------------------------------------
    # E. Sky-Cedar & Azure-Slate 3/4 Gable Roof + Chimney + Dormer (y=2..41)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 41, 105, 42, steps=2)

    # Cozy Brick-and-Stone Hearth Chimney on Left Roof Slope (x=16..27, y=3..22)
    cv.rect(16, 5, 27, 22, C("brick", 0))
    for y in range(6, 22):
        for x in range(17, 27):
            if y in (6, 7):
                cv.p(x, y, C("stone", 5 if x < 23 else 3))
            elif (y % 3) == 0:
                cv.p(x, y, C("stone", 3))
            else:
                cv.p(x, y, C("brick", 5 if x < 22 else 3))
    cv.rect(18, 3, 21, 5, C("brick", 3))
    cv.rect(22, 3, 25, 5, C("brick", 2))
    # Gentle white cloud-hearth puff rising at y=1..3
    for cx_p, cy_p, ct in ((20, 2, 5), (21, 1, 6), (22, 2, 6), (24, 1, 5), (25, 2, 4)):
        cv.p(cx_p, cy_p, C("white", ct))

    # Main 3/4 Cedar-Trimmed Slate Gable Roof Plane (y=9..41, x tapers 11..100 to 3..108)
    for y in range(9, 42):
        t = (y - 9) / 32.0
        rx0 = int(round(11 - t * 8))
        rx1 = int(round(100 + t * 8))
        course = (y - 9) // 4
        ry = (y - 9) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 41:
                cv.p(x, y, C("wood", 0))
            elif x in (rx0 + 1, rx1 - 1) or y == 40:
                # Warm sky-cedar bargeboard & eaves fascia
                cv.p(x, y, C("cedar", 4 if x < 64 else 3))
            elif y in (9, 10):
                # Cedar & brass ridge beam
                cv.p(x, y, C("cedar", 5 if y == 9 else 3))
            else:
                sx = (x + stagger) % 7
                n = _hnoise(x // 7 + course, course, 33)
                sun = 1 if (x < 56 and y < 29) else (0 if x < 84 else -1)
                if ry == 3 or sx == 0:
                    cv.p(x, y, C("kawara", max(1, 2 + sun)))
                else:
                    tone = max(2, min(6, 4 + sun + (1 if ry == 1 else 0) + (1 if n % 6 == 0 else 0)))
                    cv.p(x, y, C("kawara" if n % 3 != 0 else "rooftile", tone))

    # Front-Projecting Half-Timbered Attic Dormer Gable on Right-Center (x=60..92, y=13..39)
    d_mid = 76
    for y in range(13, 40):
        half = min(15, 2 + int((y - 13) * 0.85))
        gx0, gx1 = d_mid - half, d_mid + half
        for x in range(gx0, gx1 + 1):
            dist_edge = half - abs(x - d_mid)
            if dist_edge == 0 or y == 39:
                cv.p(x, y, C("wood", 0))
            elif dist_edge <= 2 and y < 34:
                cv.p(x, y, C("cedar", 5 if x < d_mid else 3))
            elif y == 22 or (y > 22 and x in (65, 87)):
                # Half-timber collar tie & vertical studs on dormer face
                cv.p(x, y, C("cedar", 3))
            else:
                cv.p(x, y, C("cream", 6 if x < d_mid else 5))
    # Warm arched attic dormer window (x=71..81, y=24..36)
    for y in range(24, 37):
        for x in range(71, 82):
            if y < 27 and abs(x - d_mid) > 5 - (27 - y):
                continue
            if x in (71, 81) or y in (24, 36):
                cv.p(x, y, C("wood", 1))
            elif x == d_mid or y == 30:
                cv.p(x, y, C("wood", 2))
            else:
                cv.p(x, y, C("yellow", 5 if y < 30 else 4))
    # Golden crescent-moon weathervane on dormer peak (x=76, y=5..13)
    cv.vline(d_mid, 6, 13, C("cha", 5))
    for mx, my in ((75, 5), (76, 4), (77, 4), (78, 5), (78, 6), (77, 7), (76, 7)):
        cv.p(mx, my, C("yellow", 5))

    return cv


# ==============================================================================
# 4. Wind-Turbine Sky-Forge — `si-f18-bld-wind-smithy-forge.png` (96x96px)
# ==============================================================================
def build_wind_smithy_forge() -> Canvas:
    """6x6 tiles (96x96px): Heavy stone chimney + bronze wind-vane turbine wheel on
    3/4 iron-slate roof (43.8% height y=2..43), glowing cyan aether-furnace bay, and
    Anvil & Winged Hammer Pictogram fascia (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63).
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Contact Shadow & Heavy Basalt-Stone Forge Plinth (y=88..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 90, 92, 95)
    draw_ground_shadow(cv, 30, 91, 66, 95)

    cv.rect(6, 87, 89, 91, C("pavement", 0))
    for x in range(7, 89):
        cv.p(x, 88, C("stone", 5 if x % 8 != 0 else 2))
        cv.p(x, 89, C("pavement", 4 if (x + 4) % 8 != 0 else 2))
        cv.p(x, 90, C("pavement", 2))

    # ------------------------------------------------------------------
    # B. Heavy Stone & Riveted Steel Forge Facade (y=42..87)
    # ------------------------------------------------------------------
    draw_ashlar_wall(cv, 6, 42, 89, 87, ramp="stone", alt_ramp="pavement", course_h=6, block_w=10, seed=88)

    # Riveted steel girder cornice under roof eaves (y=43..47)
    cv.rect(6, 43, 89, 47, C("steel", 0))
    cv.hline(7, 88, 44, C("steel", 5))
    cv.hline(7, 88, 45, C("steel", 3))
    for rx in range(9, 88, 5):
        cv.p(rx, 45, C("steel", 6))
    cv.hline(7, 88, 46, C("steel", 2))

    # Vertical bronze kinetic drive-shaft pipe descending on right wall from turbine (x=81..85, y=43..86)
    cv.rect(81, 43, 85, 86, C("cha", 1))
    cv.vline(82, 44, 85, C("yellow", 5))
    cv.vline(83, 44, 85, C("cha", 6))
    cv.vline(84, 44, 85, C("cha", 4))
    for cy_collar in (50, 62, 74, 83):
        cv.rect(80, cy_collar, 86, cy_collar + 2, C("steel", 2))
        cv.hline(80, 86, cy_collar + 1, C("steel", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Framed Fascia Signboard (`signSlot`: dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63)
    #    Horned Steel Anvil & Winged Forge Hammer Pictogram — ZERO TEXT!
    # ------------------------------------------------------------------
    cv.rect(17, 48, 78, 62, C("steel", 0))
    cv.rect(18, 49, 77, 61, C("cha", 5))
    cv.hline(18, 77, 49, C("yellow", 5))
    cv.hline(18, 77, 61, C("cha", 3))
    # Dark forged-iron plate (x=20..75, y=50..60)
    cv.rect(20, 50, 75, 60, C("kuro", 0))
    for y in range(50, 61):
        for x in range(21, 75):
            cv.p(x, y, C("kuro", 1 if (x + y) % 3 != 0 else 2))
    for rx, ry in ((21, 51), (74, 51), (21, 59), (74, 59)):
        cv.p(rx, ry, C("yellow", 5))

    # Swept Alabaster-Gold Wings Flanking the Forge Hammer & Anvil (Left x=24..38, Right x=57..71)
    for wy, lx0, lx1, wt in (
        (51, 24, 37, 6),
        (52, 25, 38, 5),
        (53, 27, 38, 6),
        (54, 29, 37, 4),
        (55, 32, 37, 5),
    ):
        for x in range(lx0, lx1 + 1):
            cv.p(x, wy, C("yellow", 5) if x <= lx0 + 1 else C("white", wt))
        rx0, rx1 = 95 - lx1, 95 - lx0
        for x in range(rx0, rx1 + 1):
            cv.p(x, wy, C("yellow", 5) if x >= rx1 - 1 else C("white", max(4, wt - 1)))

    # Poised Brass-and-Steel Forge Hammer Above Anvil (x=42..54, y=50..55)
    cv.vline(47, 50, 55, C("cedar", 5))
    cv.vline(48, 50, 55, C("cha", 5))
    cv.rect(43, 51, 52, 53, C("steel", 6))
    cv.hline(43, 52, 51, C("white", 6))
    cv.vline(43, 51, 53, C("yellow", 5))
    cv.vline(52, 51, 53, C("yellow", 4))

    # Cyan Aether Sparks Flying off Anvil Face
    for sx, sy in ((39, 54), (41, 56), (54, 56), (56, 54)):
        cv.p(sx, sy, C("glass", 6))

    # Classic Horned Steel Blacksmith Anvil Centered Below (x=37..57, y=56..60)
    # Horn (x=37..41) + flat face (x=42..56)
    cv.hline(39, 56, 56, C("white", 6))
    cv.hline(37, 55, 57, C("steel", 5))
    # Narrow anvil waist (x=44..52, y=58..59) & wide base foot (x=41..55, y=60)
    cv.hline(44, 52, 58, C("steel", 4))
    cv.hline(43, 53, 59, C("steel", 5))
    cv.hline(41, 55, 60, C("steel", 6))

    # ------------------------------------------------------------------
    # D. 1F Glowing Cyan Aether-Furnace Bay, Centered Forge Entrance & Rack (y=63..94)
    # ------------------------------------------------------------------
    # Left 1F Arched Cyan Aether-Furnace Mouth (x=9..30, y=64..86)
    f_mid = 19.5
    for y in range(64, 87):
        for x in range(9, 31):
            if y < 71 and math.hypot(x - f_mid, y - 71.0) > 10.8:
                continue
            if y < 71 and math.hypot(x - f_mid, y - 71.0) >= 8.2:
                cv.p(x, y, C("stone", 0) if math.hypot(x - f_mid, y - 71.0) >= 9.7 else C("brick", 4))
            elif x in (9, 30):
                cv.p(x, y, C("stone", 0))
            elif x in (10, 29):
                cv.p(x, y, C("brick", 3))
            else:
                # Roaring white-hot & cyan-teal aether forge fire inside hearth!
                d_fire = math.hypot(x - f_mid, (y - 80.0) * 0.85)
                if y >= 83 and (x % 3 == 0):
                    # Iron fire-grate bars across furnace mouth
                    cv.p(x, y, C("steel", 1))
                elif d_fire <= 3.8:
                    cv.p(x, y, C("white", 6))
                elif d_fire <= 6.2:
                    cv.p(x, y, C("glass", 6) if (x + y) % 2 == 0 else C("teal", 5))
                elif d_fire <= 8.6:
                    cv.p(x, y, C("glass", 5 if y > 75 else 4))
                else:
                    cv.p(x, y, C("glass", 2))

    # Exterior Anvil on Oak Stump & Water Quench Tub in Front of Furnace (x=9..28, y=82..93)
    # Oak stump + iron exterior anvil (x=10..19, y=83..92)
    cv.rect(12, 87, 17, 92, C("wood", 0))
    cv.rect(13, 88, 16, 91, C("cedar", 4))
    cv.hline(9, 19, 85, C("steel", 6))
    cv.hline(10, 18, 86, C("steel", 4))
    cv.rect(12, 86, 16, 87, C("steel", 2))
    # Quench barrel filled with cyan-tinted cooling water (x=21..28, y=85..92)
    cv.rect(21, 85, 28, 92, C("wood", 0))
    cv.hline(22, 27, 86, C("glass", 6))
    for by in range(87, 92):
        cv.hline(22, 27, by, C("steel", 3) if by == 89 else C("wood", 3))

    # Right 1F Smithy Display Window & Forged Sky-Blade Weapon Rack (x=65..79, y=65..92)
    cv.rect(65, 65, 79, 81, C("steel", 0))
    cv.rect(66, 66, 78, 80, C("cha", 4))
    for y in range(67, 80):
        for x in range(67, 78):
            if x == 72 or y == 73:
                cv.p(x, y, C("steel", 1))
            elif y <= 69:
                cv.p(x, y, C("yellow", 5))
            elif y >= 77:
                # Workbench & hanging tongs silhouette inside window
                cv.p(x, y, C("wood", 2))
            elif x in (69, 75) and 70 <= y <= 76:
                cv.p(x, y, C("steel", 4))
            else:
                cv.p(x, y, C("orange", 5 if y <= 72 else 4))
    cv.p(68, 68, C("white", 6))
    # Timber weapon rack holding gleaming steel sky-spears/blades (x=66..85, y=82..92)
    cv.rect(66, 85, 85, 92, C("wood", 0))
    cv.hline(67, 84, 86, C("cedar", 4))
    cv.hline(67, 84, 90, C("cedar", 3))
    for bx in (69, 73, 77, 81):
        cv.vline(bx, 80, 90, C("steel", 6))
        cv.p(bx, 79, C("white", 6))
        cv.hline(bx - 1, bx + 1, 84, C("yellow", 5))

    # Centered South Forge Entrance (`dx=2..3`, x=32..63, y=64..93)
    cv.rect(33, 64, 62, 89, C("steel", 0))
    cv.rect(34, 65, 61, 88, C("stone", 5))
    cv.rect(36, 66, 59, 88, C("wood", 0))
    # Glowing cyan-aether workshop transom window above heavy iron-strapped double doors (y=67..71)
    for y in range(67, 72):
        for x in range(37, 59):
            if x in (42, 47, 48, 53) or y == 71:
                cv.p(x, y, C("steel", 2))
            else:
                cv.p(x, y, C("glass", 6 if y <= 69 else 5))
    # Heavy iron-strapped oak double workshop doors (y=72..88)
    for y in range(72, 89):
        for x in range(37, 59):
            if x in (47, 48):
                cv.p(x, y, C("wood", 0))
            elif y in (74, 81, 87):
                cv.p(x, y, C("steel", 5 if (x % 3 == 0) else 3))
            else:
                cv.p(x, y, C("wood", 3 if (x < 47 and x % 2 == 0) else (2 if x < 47 else (3 if x % 2 == 1 else 2))))
    cv.rect(44, 79, 45, 80, C("yellow", 5))
    cv.rect(50, 79, 51, 80, C("yellow", 5))
    # Stone threshold steps at center south (x=31..64, y=89..93)
    cv.rect(32, 89, 63, 91, C("stone", 0))
    cv.hline(33, 62, 90, C("stone", 5))
    cv.rect(30, 91, 65, 93, C("stone", 0))
    cv.hline(31, 64, 92, C("stone", 4))

    # ------------------------------------------------------------------
    # E. 3/4 Standing-Seam Iron-Slate Roof + Stone Chimney + Bronze Wind-Wheel (y=2..43)
    # ------------------------------------------------------------------
    cv.darken_rect(6, 43, 89, 44, steps=2)

    # Main 3/4 Iron-Slate Roof Plane (y=15..42, x tapers from 10..85 to 4..91)
    for y in range(15, 43):
        t = (y - 15) / 27.0
        rx0 = int(round(10 - t * 6))
        rx1 = int(round(85 + t * 6))
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (15, 42):
                cv.p(x, y, C("steel", 0))
            elif y == 16:
                cv.p(x, y, C("cha", 5 if x % 3 != 0 else 3))
            elif y == 41:
                cv.p(x, y, C("steel", 5 if x % 4 != 0 else 2))
            else:
                seam = (x - rx0) % 7
                sun = 1 if (x < 48 and y < 31) else (0 if x < 72 else -1)
                if seam == 0:
                    cv.p(x, y, C("steel", max(1, 2 + sun)))
                elif seam == 1:
                    cv.p(x, y, C("steel", min(6, 5 + sun)))
                else:
                    course_line = 1 if ((y - 15) % 6 == 0) else 0
                    cv.p(x, y, C("rooftile", max(1, min(5, 3 + sun - course_line))))

    # Cyan-Lit Forge Clerestory Louver Vent on Center Roof (x=31..53, y=23..33)
    cv.rect(31, 23, 53, 33, C("steel", 0))
    cv.hline(32, 52, 24, C("steel", 5))
    cv.hline(32, 52, 25, C("steel", 4))
    for ly in (27, 29, 31):
        cv.hline(33, 51, ly, C("glass", 5 if ly == 29 else 4))
        cv.hline(33, 51, ly + 1, C("steel", 2))

    # Massive Tapered Stone & Iron-Banded Forge Chimney on Left Roof (x=9..26, y=3..35)
    for y in range(4, 36):
        inset = 1 if y < 14 else 0
        cx0, cx1 = 9 + inset, 26 - inset
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1) or y in (4, 35):
                cv.p(x, y, C("stone", 0))
            elif y in (5, 6):
                # Crown cornice
                cv.p(x, y, C("stone", 6 if x < 18 else 4))
            elif y in (13, 14, 24, 25):
                # Riveted iron reinforcing bands
                cv.p(x, y, C("steel", 5 if (x % 3 == 1 and y in (13, 24)) else 3))
            elif (y % 4) == 0 or ((x + (y // 4) * 3) % 6 == 0):
                cv.p(x, y, C("stone", 2))
            else:
                cv.p(x, y, C("stone", 5 if x < 18 else 3))
    # Glowing cyan aether flue mouth & clean rising steam/spark motes (y=1..4)
    cv.hline(12, 23, 4, C("glass", 5))
    cv.hline(14, 21, 3, C("teal", 5))
    for mx, my, mc in ((16, 2, ("white", 6)), (18, 1, ("glass", 6)), (20, 2, ("coolwhite", 5)), (22, 1, ("glass", 5))):
        cv.p(mx, my, C(mc[0], mc[1]))

    # Bronze Wind-Vane Turbine Wheel on Steel Roof Pylon on Right (center 71.5, 17.5, r=13.5)
    # Riveted steel A-frame support tower & bevel-gear housing connecting to right wall pipe
    cv.line(63, 38, 70, 19, C("steel", 1))
    cv.line(64, 38, 71, 19, C("steel", 4))
    cv.line(80, 38, 73, 19, C("steel", 1))
    cv.line(79, 38, 72, 19, C("steel", 3))
    cv.hline(65, 78, 32, C("steel", 4))
    # Horizontal brass transmission shaft to x=83 pipe
    cv.rect(72, 36, 84, 39, C("cha", 1))
    cv.hline(73, 83, 37, C("yellow", 5))
    cv.hline(73, 83, 38, C("cha", 5))

    # 8-Blade Burnished Bronze Wind-Turbine Rotor Wheel (cx=71.5, cy=17.5, r=13.5)
    wcx, wcy = 71.5, 17.5
    # Outer & inner bronze structural rims
    for y in range(3, 33):
        for x in range(57, 87):
            d = math.hypot(x - wcx, y - wcy)
            if 12.2 <= d <= 13.6:
                cv.p(x, y, C("cha", 1) if d >= 13.0 else C("yellow", 5 if (x < wcx and y < wcy) else 4))
            elif 6.2 <= d <= 7.0:
                cv.p(x, y, C("cha", 5))
    # 8 Angled Bronze Wind Sails/Blades
    for b_idx in range(8):
        ang = math.radians(b_idx * 45 + 15)
        ca, sa = math.cos(ang), math.sin(ang)
        px_n, py_n = -sa, ca
        for r_step in range(3, 13):
            bx = wcx + ca * r_step
            by = wcy + sa * r_step
            cv.p(int(round(bx)), int(round(by)), C("yellow", 5 if b_idx in (4, 5, 6) else 4))
            if 5 <= r_step <= 11:
                # Wide pitched bronze vane paddle
                cv.p(int(round(bx + px_n * 1.1)), int(round(by + py_n * 1.1)), C("cha", 6 if by < wcy else 5))
                cv.p(int(round(bx + px_n * 2.0)), int(round(by + py_n * 2.0)), C("cha", 4 if by < wcy else 3))
    # Glowing Cyan Kinetic-Aether Rotor Hub at Center (r <= 3.0)
    for y in range(14, 22):
        for x in range(68, 76):
            d = math.hypot(x - wcx, y - wcy)
            if d <= 3.1:
                if d >= 2.2:
                    cv.p(x, y, C("cha", 2))
                elif d <= 1.1:
                    cv.p(x, y, C("white", 6))
                else:
                    cv.p(x, y, C("glass", 6))

    return cv


# ==============================================================================
# Metadata & Strict Verification Pipeline
# ==============================================================================
METADATA_F02 = [
    {
        "id": "si-f18-bld-aether-sanctum",
        "name": "셀레스트 에테르 성소",
        "type": "building",
        "w": 8,
        "h": 8,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "sky-island",
            "building",
            "sanctum",
            "temple",
            "aether",
            "marble",
            "crystal",
        ],
        "description": "세로 홈이 파인 순백 대리석 열주와 2단 청금 슬레이트 지붕·시안 에테르 수정 첨탑, 스테인드글라스 창과 태양광 날개 수정 픽토그램 현판이 있는 천공 대성소",
    },
    {
        "id": "si-f18-bld-airship-guild-hall",
        "name": "천공 비공정 길드 회관",
        "type": "building",
        "w": 8,
        "h": 7,
        "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
        "tags": [
            "sky-island",
            "building",
            "guild",
            "airship",
            "dome",
            "astrolabe",
            "navigation",
        ],
        "description": "청록 파티나 청동 돔과 계단식 천공석 박공 지붕, 2층 황동 아스트롤라베 발코니와 프로펠러·날개 닻 픽토그램 간판이 달린 비공정 길드 회관",
    },
    {
        "id": "si-f18-bld-cloud-inn-tavern",
        "name": "구름항구 여관 주점",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "sky-island",
            "building",
            "inn",
            "tavern",
            "half-timber",
            "cloud",
            "lantern",
        ],
        "description": "하늘삼나무 하프팀버 2층 박공 지붕과 따뜻한 등불 창문, 구름 베개·거품 맥주잔 픽토그램 현판을 갖춘 아늑한 부유섬 여관 겸 주점",
    },
    {
        "id": "si-f18-bld-wind-smithy-forge",
        "name": "풍차 하늘 대장간",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "sky-island",
            "building",
            "smithy",
            "forge",
            "wind-turbine",
            "anvil",
            "aether",
        ],
        "description": "돌 굴뚝과 지붕 위 황동 풍력 터빈 바퀴, 타오르는 시안 에테르 화덕과 모루·날개 망치 픽토그램 간판이 있는 천공 대장간",
    },
]

BUILDERS = [
    ("si-f18-bld-aether-sanctum.png", build_aether_sanctum, (128, 128)),
    ("si-f18-bld-airship-guild-hall.png", build_airship_guild_hall, (128, 112)),
    ("si-f18-bld-cloud-inn-tavern.png", build_cloud_inn_tavern, (112, 96)),
    ("si-f18-bld-wind-smithy-forge.png", build_wind_smithy_forge, (96, 96)),
]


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
        help="Destination path for meta_f02.json",
    )
    ap.add_argument(
        "--preview-4x-dir",
        type=Path,
        default=None,
        help="Optional directory to write 4x NEAREST preview PNGs for visual inspection",
    )
    args = ap.parse_args()

    allowed = load_palette(PALETTE_PATH)
    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ogv2_f02_sky_bld_a_") as tmp_str:
        stage_dir = Path(tmp_str)
        staged_files: list[Path] = []
        all_ok = True

        for filename, builder, expected_size in BUILDERS:
            cv = builder()
            assert (cv.w, cv.h) == expected_size, (
                f"{filename}: got {(cv.w, cv.h)}, expected {expected_size}"
            )
            stage_path = stage_dir / filename
            cv.save(stage_path)
            rep = verify_sprite(stage_path, allowed, forbid_pure_black=True)
            status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
            print(
                f"[{status}] {filename:34s} {rep.width:3d}x{rep.height:<3d} "
                f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"black={rep.pure_black_pixels}"
            )
            if not rep.ok:
                all_ok = False
            else:
                staged_files.append(stage_path)

        if not all_ok:
            return 1

        for stage_path in staged_files:
            dest = out_dir / stage_path.name
            shutil.copy2(stage_path, dest)
            if args.preview_4x_dir is not None:
                args.preview_4x_dir.mkdir(parents=True, exist_ok=True)
                with Image.open(dest) as im:
                    im4 = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
                    im4.save(args.preview_4x_dir / stage_path.name)

    meta_out: Path = args.meta_out.resolve()
    meta_out.parent.mkdir(parents=True, exist_ok=True)
    meta_out.write_text(
        json.dumps(METADATA_F02, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_F02)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
