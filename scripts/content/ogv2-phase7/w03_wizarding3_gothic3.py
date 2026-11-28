#!/usr/bin/env python3
"""OGv2 Phase 7 Worker P7-03 — Wizarding World Interiors (3) & Gothic Manor Buildings (3).

Pure 1-Pass Carbon Medium pixel-art generator strictly locked to
`harness/object-gen-v2/palettes/fable-city.json` (binary alpha 0/255,
pv=0, av=0, pure_black=0, zero English/Latin letters or Roman numerals):
  1. wz-ogv2-fourposter-magic-bed.png       (32x48,   2x3) — Wizard dormitory four-poster canopy bed & trunk
  2. wz-ogv2-owl-perch-roost.png            (48x48,   3x3) — Timber owlery perch stand with snowy & tawny owls
  3. wz-ogv2-floating-candelabra-hearth.png (48x48,   3x3) — Wizard stone hearth with emerald Floo fire & floating candles
  4. gm-ogv2-bld-mausoleum-crypt.png        (80x96,   5x6) — Gothic ashlar mausoleum crypt (door at dx=2, x=32..47)
  5. gm-ogv2-bld-gargoyle-chapel.png        (112x128, 7x8) — Dark Gothic manor chapel w/ rose window (doors at dx=3, x=48..63)
  6. gm-ogv2-bld-wrought-gatehouse.png      (96x96,   6x6) — Gothic ashlar & wrought-iron gatehouse (walk-through (2,5)..(3,5) alpha=0)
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
OUT_DIR = ROOT / "tiledata" / "fantasy-ogv2-phase7" / "pieces"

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


def _hash2d(x: int, y: int, seed: int = 0) -> int:
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    return (n ^ (n >> 13)) & 0xFFFF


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

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.buf for c in row])
        im.save(path)


# ==============================================================================
# Shared Gothic & Wizarding Masonry / Craft Helpers
# ==============================================================================


def _fill_ashlar_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "ibushi",
    base_idx: int = 3,
    course_h: int = 6,
    block_w: int = 10,
    seed: int = 17,
) -> None:
    """Draw weathered coursed Gothic ashlar masonry with top-left light and mortar joints."""
    for y in range(y0, y1 + 1):
        ry = y - y0
        course = ry // course_h
        in_row = ry % course_h
        stagger = (block_w // 2) if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            rx = x - x0 + stagger
            in_col = rx % block_w
            blk_id = _hash2d(rx // block_w, course, seed)
            if in_row == 0 or in_col == 0:
                # Mortar joint
                c = rc(ramp, max(1, base_idx - 2))
            elif in_row == 1 and in_col > 1:
                # Top bevel highlight of stone block
                c = rc(ramp, min(7, base_idx + 1 + (1 if (blk_id & 3) == 0 else 0)))
            elif in_row == course_h - 1 or in_col == block_w - 1:
                c = rc(ramp, max(1, base_idx - 1))
            else:
                tone = base_idx + ((blk_id % 3) - 1)
                if x > (x0 + x1) // 2 + 12:
                    tone -= 1
                n = _hash2d(x, y, seed + 5)
                if (n & 31) == 0:
                    tone -= 1
                elif (n & 31) == 1:
                    tone += 1
                c = rc(ramp, max(1, min(6, tone)))
            cv.px(x, y, c)
    # Material-native outer framing
    cv.vline(x0, y0, y1, rc(ramp, 0))
    cv.vline(x1, y0, y1, rc(ramp, 0))


def _scatter_moss(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    density: int = 5,
    seed: int = 99,
) -> None:
    """Add creeping cemetery moss & damp lichen clusters near stone bases and ledges."""
    for y in range(y0, y1 + 1):
        weight = 1.0 - max(0.0, (y1 - y) / max(1.0, (y1 - y0 + 1)))
        for x in range(x0, x1 + 1):
            if cv.get(x, y) == TRANSPARENT:
                continue
            h = _hash2d(x, y, seed)
            thresh = int(density + weight * 14)
            if (h % 64) < thresh:
                m_idx = 1 + ((h >> 6) % 4)
                if y == y0 or ((h >> 9) & 3) == 0:
                    m_idx = min(5, m_idx + 1)
                cv.px(x, y, rc("moss", m_idx))


def _draw_stepped_buttress(
    cv: Canvas,
    x0: int,
    x1: int,
    y_top: int,
    y_bot: int,
    weatherings: tuple[int, ...],
    *,
    ramp: str = "ibushi",
) -> None:
    """Draw a 3/4 Gothic stepped stone buttress with bright sloped top weatherings."""
    w = x1 - x0 + 1
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            rel = x - x0
            if rel == 0 or rel == w - 1:
                c = rc(ramp, 0)
            elif rel == 1:
                c = rc(ramp, 5)
            elif rel <= w // 2:
                c = rc(ramp, 4 if (y % 5) != 0 else 2)
            elif rel == w - 2:
                c = rc(ramp, 2)
            else:
                c = rc(ramp, 3 if (y % 5) != 0 else 1)
            cv.px(x, y, c)
    # 3/4 sloped stone cap & intermediate weatherings
    for wy in weatherings:
        cv.hline(x0, x1, wy, rc(ramp, 0))
        cv.hline(x0 + 1, x1 - 1, wy + 1, rc(ramp, 6))
        cv.hline(x0 + 1, x1 - 1, wy + 2, rc(ramp, 5))
        cv.hline(x0, x1, wy + 3, rc(ramp, 1))
    # Top gabled pinnacle cap
    mid = (x0 + x1) // 2
    for dy in range(6):
        half = max(0, (w // 2) - (5 - dy) // 2)
        py = y_top - 5 + dy
        cv.hline(mid - half, mid + half, py, rc(ramp, 0))
        if half >= 1:
            cv.hline(mid - half + 1, mid, py, rc(ramp, 6 if dy < 3 else 5))
            if mid + 1 <= mid + half - 1:
                cv.hline(mid + 1, mid + half - 1, py, rc(ramp, 3))
    cv.px(mid, y_top - 6, rc(ramp, 6))


def _draw_winged_gargoyle(cv: Canvas, cx: int, cy: int, *, side: int) -> None:
    """Sculpted weathered stone gargoyle (side=-1 perched left, side=+1 perched right)."""
    # Stone plinth corbel
    cv.rect(cx - 3, cy + 4, cx + 3, cy + 6, rc("ibushi", 2))
    cv.hline(cx - 3, cx + 3, cy + 4, rc("ibushi", 5))
    cv.frame(cx - 4, cy + 4, cx + 4, cy + 6, rc("ibushi", 0))

    # Outstretched bat-like stone wing jutting outward
    for dx in range(1, 7):
        wx = cx + side * (2 + dx)
        wy_top = cy - 4 - (dx // 2)
        wy_bot = cy + 1 - (dx // 3)
        cv.vline(wx, wy_top, wy_bot, rc("ibushi", 4 if dx < 4 else 3))
        cv.px(wx, wy_top, rc("ibushi", 6 if side < 0 or dx < 3 else 5))
        cv.px(wx, wy_bot + 1, rc("ibushi", 0))
        if dx in (2, 4, 6):
            cv.px(wx, wy_bot + 2, rc("ibushi", 1))
    # Inner secondary wing shoulder
    in_x = cx - side * 3
    cv.vline(in_x, cy - 3, cy + 1, rc("ibushi", 3))
    cv.px(in_x, cy - 4, rc("ibushi", 5))

    # Hunched torso & clawed haunches
    cv.rect(cx - 2, cy - 2, cx + 2, cy + 3, rc("ibushi", 3))
    cv.vline(cx - 2, cy - 2, cy + 2, rc("ibushi", 5))
    cv.vline(cx + 2, cy - 2, cy + 2, rc("ibushi", 2))
    cv.px(cx - 2, cy + 3, rc("ibushi", 5))
    cv.px(cx + 2, cy + 3, rc("ibushi", 4))
    cv.px(cx - 3, cy - 1, rc("ibushi", 0))
    cv.px(cx + 3, cy - 1, rc("ibushi", 0))

    # Horned gargoyle head & snout
    cv.rect(cx - 2, cy - 5, cx + 2, cy - 3, rc("ibushi", 4))
    cv.hline(cx - 1, cx + 1, cy - 5, rc("ibushi", 6))
    # Horns
    cv.px(cx - 2, cy - 6, rc("ibushi", 5))
    cv.px(cx - 3, cy - 7, rc("ibushi", 2))
    cv.px(cx + 2, cy - 6, rc("ibushi", 4))
    cv.px(cx + 3, cy - 7, rc("ibushi", 1))
    # Deep-set eyes & open snarling spout
    cv.px(cx - 1, cy - 4, rc("kuro", 0))
    cv.px(cx + 1, cy - 4, rc("kuro", 0))
    cv.px(cx, cy - 3, rc("ibushi", 5))
    cv.px(cx, cy - 2, rc("kuro", 0))


def _draw_iron_lantern(cv: Canvas, cx: int, cy: int) -> None:
    """Spiked Gothic wrought-iron lantern with warm lit amber-gold flame."""
    # Top spike & cap
    cv.px(cx, cy - 4, rc("kuro", 1))
    cv.hline(cx - 1, cx + 1, cy - 3, rc("kuro", 2))
    cv.hline(cx - 2, cx + 2, cy - 2, rc("kuro", 0))
    # Lantern glass cage
    cv.rect(cx - 2, cy - 1, cx + 2, cy + 2, rc("kuro", 0))
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 2, rc("orange", 4))
    cv.px(cx, cy, rc("yellow", 5))
    cv.px(cx, cy + 1, rc("yellow", 4))
    cv.px(cx - 1, cy - 1, rc("yellow", 5))
    # Bottom spiked finial
    cv.hline(cx - 2, cx + 2, cy + 3, rc("kuro", 1))
    cv.px(cx, cy + 4, rc("kuro", 0))


# ==============================================================================
# 1. wz-ogv2-fourposter-magic-bed.png (32x48, 2x3 tiles)
# ==============================================================================


def make_wz_fourposter_magic_bed() -> Canvas:
    cv = Canvas(32, 48)

    # Grounded shadow under four-poster bed & foot trunk
    cv.rect(3, 43, 29, 46, rc("asphalt", 0))
    cv.rect(5, 46, 27, 47, rc("ink", 0))
    cv.px(3, 46, TRANSPARENT)
    cv.px(29, 46, TRANSPARENT)

    # --- Upper 3/4 Canopy Roof Plane (x=3..28, y=2..13, ~28% height) ---
    cv.rect(3, 2, 28, 13, rc("darkwood", 0))
    # Carved oak canopy frame bevels (top-left lit)
    cv.hline(4, 27, 3, rc("wood", 5))
    cv.hline(4, 27, 4, rc("wood", 3))
    cv.hline(4, 27, 12, rc("wood", 2))
    cv.vline(4, 3, 12, rc("wood", 5))
    cv.vline(5, 4, 11, rc("wood", 3))
    cv.vline(27, 3, 12, rc("darkwood", 2))
    cv.vline(26, 4, 11, rc("wood", 2))

    # Recessed crimson velvet canopy ceiling with woven gold brocade border & star crest
    cv.rect(6, 5, 25, 11, rc("maple", 2))
    for y in range(5, 12):
        for x in range(6, 26):
            if (x + y) % 2 == 0 and x < 18 and y < 10:
                cv.px(x, y, rc("red", 2))
            elif x > 21 or y == 11:
                cv.px(x, y, rc("maple", 1))
    cv.frame(7, 6, 24, 10, rc("yellow", 3))
    cv.px(7, 6, rc("yellow", 5))
    cv.px(24, 6, rc("yellow", 4))
    # Central non-textual golden sunburst diamond motif on canopy top
    cv.hline(14, 17, 8, rc("yellow", 4))
    cv.px(15, 7, rc("yellow", 5))
    cv.px(16, 7, rc("yellow", 4))
    cv.px(15, 9, rc("yellow", 3))
    cv.px(16, 9, rc("yellow", 3))
    cv.px(15, 8, rc("white", 6))

    # Scalloped crimson-and-gold velvet front valance (x=4..27, y=13..16)
    for x in range(4, 28):
        scallop = 1 if ((x - 4) % 4 in (1, 2)) else 0
        cv.px(x, 13, rc("red", 3 if x < 20 else 2))
        cv.px(x, 14, rc("maple", 2))
        if scallop:
            cv.px(x, 15, rc("red", 2))
            cv.px(x, 16, rc("yellow", 4))  # gold tassel tip
        else:
            cv.px(x, 15, rc("yellow", 3))  # gold trim

    # --- Interior Shadow, Carved Headboard & Plump Pillows (y=16..23) ---
    cv.rect(5, 16, 26, 23, rc("darkwood", 0))
    # Rear oak headboard arch visible between curtains
    cv.rect(8, 16, 23, 20, rc("wood", 2))
    cv.hline(9, 22, 16, rc("wood", 4))
    cv.px(15, 17, rc("yellow", 4))
    cv.px(16, 17, rc("red", 3))

    # Two plump cream feather pillows (left x=8..15, right x=16..23, y=18..22)
    for px0, px1 in ((8, 15), (16, 23)):
        cv.rect(px0, 18, px1, 22, rc("cream", 5))
        cv.hline(px0 + 1, px1 - 1, 18, rc("white", 6))
        cv.hline(px0 + 1, px1 - 1, 19, rc("cream", 6))
        cv.hline(px0, px1, 22, rc("cream", 2))
        cv.px(px0, 18, rc("cream", 2))
        cv.px(px1, 18, rc("cream", 2))
        cv.px(px0 + 2, 20, rc("cream", 4))

    # --- 3/4 Mattress & Quilted Crimson-Gold Coverlet (x=6..25, y=22..35) ---
    # Turned-down crisp white sheet cuff with gold trim
    cv.rect(6, 22, 25, 24, rc("white", 5))
    cv.hline(7, 22, 22, rc("white", 6))
    cv.hline(6, 25, 24, rc("yellow", 3))

    # Lush quilted crimson bedspread top surface (y=25..33)
    for y in range(25, 34):
        for x in range(6, 26):
            d = (x + y) % 4
            d2 = (x - y) % 4
            if y in (25, 33) or x in (6, 25):
                c = rc("yellow", 3 if x < 20 and y == 25 else 2)
            elif d == 0 or d2 == 0:
                # Quilted diamond stitching
                c = rc("maple", 2 if x < 19 else 1)
            else:
                c = rc("red", 3 if (x < 17 and y < 31) else 2)
            if d == 2 and d2 == 2 and 8 <= x <= 23 and 26 <= y <= 32:
                c = rc("yellow", 4)  # tiny gold tuft knot
            cv.px(x, y, c)

    # Draped quilt front overhang & carved oak footboard (y=34..38)
    cv.hline(6, 25, 34, rc("maple", 1))
    cv.hline(6, 25, 35, rc("darkwood", 0))
    cv.rect(5, 35, 26, 38, rc("wood", 2))
    cv.hline(6, 25, 35, rc("wood", 4))
    for bx in (8, 13, 18):
        cv.rect(bx, 36, bx + 3, 37, rc("darkwood", 2))
        cv.px(bx, 36, rc("wood", 3))

    # --- Tied-Back Crimson Velvet Curtains & 4 Turned Oak Posts ---
    # Left draped curtain (x=4..8, y=15..32) gathered at y=24..25
    for y in range(15, 33):
        inward = 8 if y < 19 else (7 if y < 23 else (6 if y <= 26 else 7))
        for x in range(5, inward + 1):
            fold = (x + (y // 3)) % 2
            c = rc("red", 3 if fold == 0 else 2) if x < inward else rc("maple", 1)
            cv.px(x, y, c)
    cv.hline(4, 7, 24, rc("yellow", 4))
    cv.px(7, 25, rc("yellow", 5))  # gold tassel

    # Right draped curtain (x=23..27, y=15..32) gathered at y=24..25
    for y in range(15, 33):
        inward = 23 if y < 19 else (24 if y < 23 else (25 if y <= 26 else 24))
        for x in range(inward, 27):
            fold = (x + (y // 3)) % 2
            c = rc("red", 2 if fold == 0 else 1) if x > inward else rc("maple", 1)
            cv.px(x, y, c)
    cv.hline(24, 27, 24, rc("yellow", 3))
    cv.px(24, 25, rc("yellow", 4))

    # Rear finial tips peeking at y=0..2
    for px0 in (3, 26):
        cv.rect(px0, 1, px0 + 2, 2, rc("wood", 3))
        cv.px(px0 + 1, 0, rc("yellow", 4))
        cv.px(px0, 1, rc("darkwood", 0))
        cv.px(px0 + 2, 1, rc("darkwood", 0))

    # Front turned oak pillars (left x=3..5, right x=26..28, y=9..41)
    for px0, is_left in ((3, True), (26, False)):
        # Brass acorn finial at front canopy corner (y=8..11)
        cv.px(px0 + 1, 8, rc("yellow", 5 if is_left else 4))
        cv.hline(px0, px0 + 2, 9, rc("yellow", 4 if is_left else 3))
        cv.hline(px0, px0 + 2, 10, rc("orange", 3))
        for y in range(11, 42):
            ring = y in (13, 20, 34, 39)
            cv.px(px0, y, rc("darkwood", 0 if not is_left else 1))
            cv.px(
                px0 + 1,
                y,
                rc("wood", (5 if ring else 4) if is_left else (4 if ring else 3)),
            )
            cv.px(px0 + 2, y, rc("darkwood", 1 if is_left else 0))
        cv.hline(px0, px0 + 2, 41, rc("yellow", 2))  # brass foot ferrule

    # --- Brass-Bound Dormitory Trunk at Foot of Bed (x=6..25, y=37..45) ---
    cv.rect(6, 37, 25, 45, rc("darkwood", 0))
    # 3/4 Top lid plane (y=38..40)
    cv.rect(7, 38, 24, 40, rc("wood", 4))
    cv.hline(7, 24, 38, rc("wood", 5))
    # Front vertical face (y=41..44)
    cv.rect(7, 41, 24, 44, rc("wood", 2))
    cv.hline(7, 24, 41, rc("darkwood", 1))
    # Brass corner brackets & twin vertical straps
    for sx in (9, 21):
        cv.rect(sx, 38, sx + 1, 40, rc("yellow", 4))
        cv.px(sx, 38, rc("yellow", 5))
        cv.rect(sx, 41, sx + 1, 44, rc("yellow", 3))
    for cx_b in (7, 24):
        cv.px(cx_b, 38, rc("yellow", 4))
        cv.px(cx_b, 40, rc("yellow", 3))
        cv.px(cx_b, 44, rc("yellow", 2))
    # Central brass lockplate & keyhole
    cv.rect(14, 40, 17, 43, rc("yellow", 4))
    cv.hline(14, 17, 40, rc("yellow", 5))
    cv.px(15, 42, rc("darkwood", 0))
    cv.px(16, 42, rc("darkwood", 0))

    return cv


# ==============================================================================
# 2. wz-ogv2-owl-perch-roost.png (48x48, 3x3 tiles)
# ==============================================================================


def make_wz_owl_perch_roost() -> Canvas:
    cv = Canvas(48, 48)

    # Grounded shadow beneath octagonal brass tray base
    cv.ellipse(25.0, 42.5, 16.5, 4.2, rc("asphalt", 0))
    cv.ellipse(24.5, 42.0, 15.0, 3.6, rc("ink", 0))

    # --- 3/4 Brass Seed/Droppings Tray Base (cx=24, cy=40, rx=15, ry=4.5) ---
    cv.ellipse(24.0, 40.5, 15.5, 4.6, rc("yellow", 0))
    cv.ellipse(24.0, 40.0, 14.8, 4.1, rc("yellow", 2))
    cv.ellipse(23.6, 39.6, 14.0, 3.6, rc("yellow", 4))
    # Recessed inner pan filled with straw/sand scatter & fallen white feathers
    cv.ellipse(24.0, 39.8, 12.2, 2.8, rc("straw", 2))
    for y in range(38, 43):
        for x in range(13, 36):
            if ((x - 24.0) / 11.8) ** 2 + ((y - 39.8) / 2.5) ** 2 <= 1.0:
                h = _hash2d(x, y, 31)
                c = rc("straw", 3 if (h & 3) != 0 else 4)
                cv.px(x, y, c)
    # Tiny fallen white owl feathers on tray
    cv.hline(16, 18, 40, rc("white", 6))
    cv.px(19, 39, rc("white", 4))
    cv.hline(29, 30, 41, rc("cream", 5))
    # Top-left rim gleam on brass pan
    for x in range(13, 26):
        ry = int(round(39.6 - 3.6 * math.sqrt(max(0.0, 1.0 - ((x - 23.6) / 14.0) ** 2))))
        cv.px(x, ry, rc("yellow", 5))

    # Small stoneware water dish on right side of tray (x=31..35, y=37..40)
    cv.rect(31, 38, 35, 40, rc("stone", 2))
    cv.hline(31, 35, 37, rc("stone", 5))
    cv.hline(32, 34, 38, rc("glass", 4))
    cv.px(32, 38, rc("glass", 6))

    # Carved oak pedestal collar & diagonal foot struts (y=34..40)
    cv.rect(20, 36, 27, 40, rc("darkwood", 1))
    cv.rect(21, 36, 26, 39, rc("wood", 3))
    cv.hline(21, 26, 36, rc("wood", 5))
    cv.line(18, 39, 21, 34, rc("wood", 3))
    cv.line(18, 40, 21, 35, rc("darkwood", 0))
    cv.line(29, 39, 26, 34, rc("wood", 2))
    cv.line(29, 40, 26, 35, rc("darkwood", 0))

    # --- Central Hewn Timber Post (x=21..26, y=5..36) ---
    for y in range(6, 37):
        cv.px(21, y, rc("darkwood", 0))
        cv.px(22, y, rc("wood", 5 if (y % 6) != 0 else 4))
        cv.px(23, y, rc("wood", 4 if ((y + 2) % 5) != 0 else 3))
        cv.px(24, y, rc("wood", 3))
        cv.px(25, y, rc("wood", 2 if (y % 4) != 0 else 1))
        cv.px(26, y, rc("darkwood", 0))
    # Wrought-iron mast bands
    for by in (11, 22, 33):
        cv.hline(21, 26, by, rc("steel", 1))
        cv.hline(22, 24, by, rc("steel", 4))
        cv.px(22, by, rc("steel", 5))
    # Top 3/4 carved wood cap & gleaming brass finial orb (y=1..6)
    cv.rect(20, 5, 27, 6, rc("darkwood", 0))
    cv.hline(21, 26, 5, rc("wood", 5))
    cv.disc(23.5, 3.0, 2.1, rc("yellow", 3))
    cv.px(23, 2, rc("yellow", 5))
    cv.px(22, 2, rc("white", 6))
    cv.px(23, 1, rc("yellow", 4))

    # --- Upper Left Perch Branch (x=4..21, y=14..18) + Diagonal Brace ---
    cv.line(16, 17, 21, 22, rc("wood", 3))
    cv.line(15, 17, 21, 23, rc("darkwood", 0))
    for x in range(4, 22):
        wy = 14 + (1 if x < 10 else 0)
        cv.px(x, wy - 1, rc("darkwood", 0))
        cv.px(x, wy, rc("wood", 5))
        cv.px(x, wy + 1, rc("wood", 3))
        cv.px(x, wy + 2, rc("darkwood", 1))
    cv.vline(3, 14, 16, rc("darkwood", 0))
    cv.px(4, 15, rc("cedar", 5))  # cut timber end-grain

    # --- Snowy White Owl Perched on Upper Left Branch (x=7..17, y=3..17) ---
    # Tail feathers hanging behind perch (y=15..18)
    cv.rect(10, 15, 14, 18, rc("coolwhite", 3))
    cv.vline(9, 15, 17, rc("coolwhite", 1))
    cv.vline(15, 15, 17, rc("coolwhite", 1))
    cv.hline(10, 14, 18, rc("coolwhite", 0))
    # Plump snowy body & folded wings (x=7..17, y=7..14)
    cv.ellipse(12.0, 10.5, 5.2, 4.2, rc("coolwhite", 0))
    cv.ellipse(12.0, 10.5, 4.3, 3.5, rc("white", 5))
    cv.ellipse(11.3, 10.0, 3.2, 2.8, rc("white", 6))
    # Barred grey-slate wing flecking
    for fx, fy in ((8, 10), (9, 12), (14, 10), (15, 11), (13, 13), (11, 12)):
        cv.px(fx, fy, rc("coolwhite", 2))
    cv.vline(15, 9, 13, rc("coolwhite", 3))
    # Rounded snowy head (x=8..16, y=3..8)
    cv.ellipse(12.0, 5.8, 4.3, 3.0, rc("coolwhite", 0))
    cv.ellipse(12.0, 5.8, 3.4, 2.3, rc("white", 6))
    cv.hline(10, 13, 4, rc("white", 6))
    # Luminous golden-amber owl eyes & hooked beak
    cv.rect(9, 5, 10, 6, rc("yellow", 4))
    cv.px(10, 6, rc("ink", 0))
    cv.px(9, 5, rc("yellow", 5))
    cv.rect(13, 5, 14, 6, rc("yellow", 4))
    cv.px(13, 6, rc("ink", 0))
    cv.px(13, 5, rc("yellow", 5))
    cv.px(11, 7, rc("orange", 2))
    cv.px(12, 7, rc("kuro", 1))
    # Gripping talons on perch
    for tx in (10, 11, 13, 14):
        cv.px(tx, 14, rc("orange", 4))

    # --- Upper Right Perch Branch (x=26..44, y=17..21) + Hanging Brass Bell ---
    cv.line(31, 20, 26, 25, rc("wood", 2))
    cv.line(32, 20, 26, 26, rc("darkwood", 0))
    for x in range(26, 44):
        wy = 17 + (1 if x > 36 else 0)
        cv.px(x, wy - 1, rc("darkwood", 0))
        cv.px(x, wy, rc("wood", 5 if x < 38 else 4))
        cv.px(x, wy + 1, rc("wood", 3))
        cv.px(x, wy + 2, rc("darkwood", 0))
    cv.vline(44, 17, 19, rc("darkwood", 0))
    cv.px(43, 18, rc("cedar", 4))
    # Small brass owlery bell hanging at x=41..43, y=20..24
    cv.px(42, 20, rc("kuro", 2))
    cv.hline(41, 43, 21, rc("yellow", 4))
    cv.hline(41, 43, 22, rc("yellow", 3))
    cv.px(41, 21, rc("yellow", 5))
    cv.px(42, 23, rc("orange", 3))

    # --- Tawny Horned Owl Perched on Upper Right Branch (x=29..39, y=6..20) ---
    # Tail behind branch
    cv.rect(33, 18, 36, 21, rc("cha", 2))
    cv.hline(33, 36, 21, rc("darkwood", 0))
    # Plump russet-tawny body & mottled breast
    cv.ellipse(34.0, 13.5, 5.0, 4.2, rc("darkwood", 0))
    cv.ellipse(34.0, 13.5, 4.1, 3.4, rc("cha", 4))
    # Cream speckled chest bib
    cv.ellipse(33.5, 13.8, 2.5, 2.4, rc("cream", 4))
    for sx, sy in ((32, 13), (34, 14), (33, 15), (35, 13)):
        cv.px(sx, sy, rc("cha", 2))
    # Folded dark-russet wings
    cv.vline(30, 12, 15, rc("cha", 5))
    cv.vline(37, 12, 15, rc("cha", 2))
    # Tawny head with feathered ear tufts (y=6..11)
    cv.ellipse(34.0, 9.0, 4.2, 2.9, rc("darkwood", 0))
    cv.ellipse(34.0, 9.0, 3.3, 2.2, rc("cha", 5))
    # Ear tufts
    cv.px(30, 6, rc("darkwood", 1))
    cv.px(31, 7, rc("cha", 4))
    cv.px(38, 6, rc("darkwood", 0))
    cv.px(37, 7, rc("cha", 3))
    # Facial disc, bright amber eyes & beak
    cv.rect(31, 8, 32, 9, rc("yellow", 5))
    cv.px(32, 9, rc("ink", 0))
    cv.rect(35, 8, 36, 9, rc("yellow", 5))
    cv.px(35, 9, rc("ink", 0))
    cv.px(33, 10, rc("orange", 3))
    cv.px(34, 10, rc("darkwood", 1))
    # Talons gripping right perch
    for tx in (32, 33, 35, 36):
        cv.px(tx, 17, rc("orange", 4))

    # --- Lower Left Scroll-Tube Rack & Tied Parchment Scrolls (x=6..21, y=25..34) ---
    cv.rect(6, 25, 21, 27, rc("darkwood", 0))
    cv.hline(7, 20, 26, rc("wood", 4))
    # 3 hanging/slotted tied parchment scroll rolls with crimson wax seals
    for sx in (8, 12, 16):
        # Leather strap loop
        cv.px(sx + 1, 25, rc("cha", 3))
        # Rolled parchment cylinder with 3/4 top spiral curl
        cv.rect(sx, 27, sx + 2, 33, rc("cream", 5))
        cv.vline(sx, 27, 33, rc("cream", 6))
        cv.vline(sx + 2, 27, 33, rc("cream", 3))
        cv.px(sx + 1, 27, rc("cream", 2))  # hollow top roll center
        cv.hline(sx, sx + 2, 34, rc("cream", 1))
        # Tied crimson ribbon & wax seal
        cv.hline(sx, sx + 2, 30, rc("red", 3))
        cv.px(sx + 1, 31, rc("red", 4))
        cv.px(sx, 31, rc("yellow", 4))

    # --- Lower Right 3/4 Parcel Cubby & Upright Scrolls + Quill (x=26..39, y=26..35) ---
    # Upright rolled scrolls & emerald/white quill sticking out of open top
    for sx, ribbon in ((28, "red"), (31, "green"), (34, "blue")):
        cv.rect(sx, 25, sx + 1, 29, rc("cream", 5))
        cv.px(sx, 25, rc("white", 6))
        cv.hline(sx, sx + 1, 27, rc(ribbon, 3))
    # Feather quill on right of basket
    cv.line(36, 28, 39, 23, rc("white", 6))
    cv.line(37, 28, 39, 24, rc("teal", 4))

    # 3/4 Wicker/cedar cubby box
    cv.rect(26, 28, 39, 35, rc("darkwood", 0))
    # Top 3/4 rim (y=28..30)
    cv.rect(27, 28, 38, 29, rc("cedar", 5))
    cv.hline(28, 37, 29, rc("darkwood", 1))
    # Woven front face (y=30..34)
    for y in range(30, 35):
        for x in range(27, 39):
            weave = (x + y) % 2
            cv.px(x, y, rc("cedar", 4 if weave == 0 else 2))
    cv.rect(31, 31, 34, 33, rc("yellow", 3))  # brass badge (no text)
    cv.px(32, 32, rc("yellow", 5))

    return cv


# ==============================================================================
# 3. wz-ogv2-floating-candelabra-hearth.png (48x48, 3x3 tiles)
# ==============================================================================


def make_wz_floating_candelabra_hearth() -> Canvas:
    cv = Canvas(48, 48)

    # Grounded shadow beneath wide stone hearth apron
    cv.rect(3, 44, 45, 46, rc("asphalt", 0))
    cv.hline(4, 44, 47, rc("ink", 0))

    # --- Upper Carved Stone Chimney Breast & 3/4 Top Ledge (x=11..36, y=2..17) ---
    cv.rect(11, 2, 36, 17, rc("stone", 0))
    # 3/4 Chimney cap top plane (y=2..5)
    cv.rect(12, 3, 35, 5, rc("stone", 5))
    cv.hline(12, 35, 3, rc("stone", 6))
    cv.hline(11, 36, 6, rc("stone", 1))
    # Coursed warm limestone overmantel (y=7..16)
    _fill_ashlar_wall(cv, 12, 7, 35, 16, ramp="stone", base_idx=3, course_h=5, block_w=8, seed=41)

    # Carved Heraldic House Crest Shield (x=19..28, y=7..15 — pure heraldic quarters, ZERO text)
    cv.rect(19, 7, 28, 14, rc("yellow", 3))
    cv.hline(20, 27, 7, rc("yellow", 5))
    cv.hline(20, 27, 15, rc("yellow", 2))
    cv.hline(22, 25, 16, rc("yellow", 3))
    # Four house quarters: crimson, emerald, gold-amber, sapphire
    cv.rect(20, 8, 23, 10, rc("red", 3))
    cv.px(21, 9, rc("yellow", 5))
    cv.rect(24, 8, 27, 10, rc("green", 3))
    cv.px(25, 9, rc("white", 5))
    cv.rect(20, 11, 23, 14, rc("yellow", 4))
    cv.px(21, 12, rc("darkwood", 1))
    cv.rect(24, 11, 27, 14, rc("blue", 3))
    cv.px(25, 12, rc("cream", 5))
    # Central cross divider
    cv.vline(23, 8, 14, rc("yellow", 4))
    cv.hline(20, 27, 10, rc("yellow", 4))

    # --- Wide 3/4 Carved Stone Mantelpiece Shelf (x=5..42, y=17..23) ---
    cv.rect(5, 17, 42, 23, rc("stone", 0))
    # 7px-deep horizontal 3/4 top surface (y=18..21)
    for y in range(18, 22):
        for x in range(6, 42):
            joint = (x % 9) == 0
            if joint:
                c = rc("stone", 3)
            elif y == 18:
                c = rc("stone", 6 if x < 32 else 5)
            else:
                c = rc("stone", 5 if x < 30 else 4)
            cv.px(x, y, c)
    # Moulded front mantel cornice (y=22..23)
    cv.hline(6, 41, 22, rc("stone", 3))
    cv.hline(6, 41, 23, rc("stone", 1))

    # Wizard props resting on 3/4 mantel top plane:
    # Left: stacked spell books (x=8..13, y=16..20)
    cv.rect(8, 18, 13, 20, rc("maple", 2))
    cv.hline(8, 12, 18, rc("red", 3))
    cv.px(13, 19, rc("cream", 5))
    cv.rect(9, 16, 13, 17, rc("navy", 3))
    cv.px(13, 17, rc("cream", 6))
    # Center-left: glowing emerald potion phial (x=15..17, y=15..19)
    cv.rect(15, 17, 17, 19, rc("teal", 4))
    cv.px(15, 17, rc("teal", 5))
    cv.px(16, 16, rc("glass", 5))
    cv.px(16, 15, rc("cedar", 4))  # cork
    # Right: brass hourglass / astrolabe (x=34..38, y=15..20)
    cv.hline(34, 37, 15, rc("yellow", 5))
    cv.hline(34, 37, 20, rc("yellow", 3))
    cv.vline(34, 15, 20, rc("yellow", 4))
    cv.vline(37, 15, 20, rc("yellow", 2))
    cv.px(35, 16, rc("glass", 5))
    cv.px(36, 16, rc("cream", 5))
    cv.px(35, 19, rc("orange", 4))
    cv.px(36, 19, rc("yellow", 4))
    cv.hline(35, 36, 17, rc("yellow", 3))

    # --- Fireplace Stone Jambs & Arched Firebox (x=6..41, y=24..40) ---
    cv.rect(6, 24, 41, 40, rc("stone", 0))
    # Fluted Gothic pilasters left (x=7..12) and right (x=35..40)
    for px0 in (7, 35):
        for y in range(24, 40):
            cv.px(px0, y, rc("stone", 5))
            cv.px(px0 + 1, y, rc("stone", 3))
            cv.px(px0 + 2, y, rc("stone", 4))
            cv.px(px0 + 3, y, rc("stone", 2))
            cv.px(px0 + 4, y, rc("stone", 4))
            cv.px(px0 + 5, y, rc("stone", 1))
        # Carved corbel capitals under mantel
        cv.hline(px0, px0 + 5, 24, rc("stone", 2))
        cv.hline(px0, px0 + 4, 25, rc("stone", 5))

    # Pointed stone arch surround & soot-darkened firebox interior (x=13..34, y=24..40)
    for y in range(24, 41):
        for x in range(13, 35):
            dx = abs(x - 23.5)
            arch_top = 25 + int((dx / 11.0) ** 2 * 4.5)
            if y < arch_top:
                c = rc("stone", 4 if x < 24 else 3)
            elif y == arch_top:
                c = rc("stone", 1)
            else:
                # Sooted brick back wall
                c = rc("ink", 0 if ((x + y) % 3) != 0 else 1)
            cv.px(x, y, c)

    # Charred hearth logs & wrought-iron fire-dogs at base of firebox (y=36..40)
    cv.rect(16, 37, 31, 39, rc("darkwood", 1))
    cv.hline(17, 30, 37, rc("darkwood", 3))
    for gx in (16, 20, 24, 27, 31):
        cv.vline(gx, 35, 40, rc("kuro", 1))
        cv.px(gx, 35, rc("kuro", 4))

    # --- Magical Emerald-Green Floo Flames (x=15..32, y=27..39) ---
    flame_cols = [
        (16, 34), (17, 32), (18, 30), (19, 31), (20, 28), (21, 27),
        (22, 29), (23, 26), (24, 26), (25, 28), (26, 27), (27, 29),
        (28, 31), (29, 30), (30, 32), (31, 34),
    ]
    for fx, top_y in flame_cols:
        for fy in range(top_y, 39):
            depth = (fy - top_y) / max(1.0, (39 - top_y))
            dist_c = abs(fx - 23.5)
            if depth < 0.22:
                c = rc("green", 2 if dist_c > 4 else 3)
            elif depth < 0.50:
                c = rc("green", 4 if dist_c < 5 else 3)
            elif depth < 0.78:
                c = rc("green", 5 if dist_c < 4.5 else 4)
            else:
                c = rc("white", 6) if dist_c < 3.0 else rc("teal", 5)
            cv.px(fx, fy, c)
    # Magical rising Floo sparks
    for sx, sy, sc in ((18, 28, 4), (21, 25, 5), (26, 25, 5), (29, 28, 4), (24, 24, 4)):
        cv.px(sx, sy, rc("green", sc))

    # --- 3/4 Raised Stone Hearth Apron (x=3..44, y=39..45) + Floo Urn & Iron Tools ---
    cv.rect(3, 39, 44, 45, rc("stone", 0))
    # 3/4 Flagstone hearth top surface (y=40..43) with emerald firelight reflection
    for y in range(40, 44):
        for x in range(4, 44):
            dist = abs(x - 23.5)
            if (x % 8) == 0:
                c = rc("stone", 2)
            elif dist < 6 and y <= 41:
                c = rc("teal", 4 if ((x + y) % 2 == 0) else 3)
            elif dist < 10 and y <= 42 and ((x + y) % 2 == 0):
                c = rc("midori", 5)
            else:
                c = rc("stone", 5 if y == 40 and x < 34 else 4)
            cv.px(x, y, c)
    # Hearth front step riser (y=44)
    cv.hline(4, 43, 44, rc("stone", 2))

    # Brass Floo-powder pot on left hearth corner (x=5..10, y=37..43)
    cv.rect(5, 38, 10, 43, rc("darkwood", 0))
    cv.rect(6, 39, 9, 42, rc("yellow", 3))
    cv.vline(6, 39, 42, rc("yellow", 5))
    cv.hline(6, 9, 38, rc("green", 5))  # glowing green Floo powder visible in 3/4 open mouth!
    cv.px(7, 38, rc("white", 6))

    # Wrought-iron fireplace poker & tongs stand on right hearth corner (x=38..43, y=34..43)
    cv.hline(38, 43, 43, rc("kuro", 1))
    cv.vline(40, 34, 43, rc("kuro", 2))
    cv.vline(42, 35, 43, rc("kuro", 1))
    cv.px(40, 33, rc("yellow", 4))
    cv.px(42, 34, rc("yellow", 3))

    # --- Enchanted Floating Lit Brass Candles & Mini-Candelabras (Left & Right Airspace) ---
    # Left floating 3-candle brass candelabra (cx=5, y=4..14)
    cv.hline(2, 8, 10, rc("yellow", 4))
    cv.px(2, 9, rc("yellow", 3))
    cv.px(8, 9, rc("yellow", 3))
    cv.vline(5, 9, 13, rc("yellow", 4))
    cv.hline(4, 6, 13, rc("yellow", 3))
    for cx_c, top_w in ((2, 6), (5, 5), (8, 6)):
        cv.vline(cx_c, top_w, 8, rc("cream", 6))
        cv.px(cx_c, top_w - 1, rc("yellow", 5))
        cv.px(cx_c, top_w - 2, rc("orange", 4))
    # Levitation magic sparkles beneath candelabra
    cv.px(4, 15, rc("teal", 4))
    cv.px(6, 14, rc("yellow", 4))

    # Right floating 3-candle brass candelabra (cx=42, y=3..13)
    cv.hline(39, 45, 9, rc("yellow", 4))
    cv.px(39, 8, rc("yellow", 3))
    cv.px(45, 8, rc("yellow", 3))
    cv.vline(42, 8, 12, rc("yellow", 4))
    cv.hline(41, 43, 12, rc("yellow", 3))
    for cx_c, top_w in ((39, 5), (42, 4), (45, 5)):
        cv.vline(cx_c, top_w, 7, rc("cream", 6))
        cv.px(cx_c, top_w - 1, rc("yellow", 5))
        cv.px(cx_c, top_w - 2, rc("orange", 4))
    cv.px(41, 14, rc("yellow", 4))
    cv.px(43, 13, rc("teal", 4))

    # Individual hovering brass candlesticks mid-air ((9, 13), (38, 13))
    for scx, scy in ((9, 13), (38, 13)):
        cv.hline(scx - 1, scx + 1, scy, rc("yellow", 4))
        cv.px(scx, scy + 1, rc("yellow", 3))
        cv.vline(scx, scy - 3, scy - 1, rc("white", 6))
        cv.px(scx, scy - 4, rc("yellow", 5))
        cv.px(scx, scy - 5, rc("orange", 4))
        cv.px(scx, scy + 3, rc("teal", 4))

    return cv


# ==============================================================================
# 4. gm-ogv2-bld-mausoleum-crypt.png (80x96, 5x6 tiles, door at dx=2 x=32..47)
# ==============================================================================


def make_gm_mausoleum_crypt() -> Canvas:
    cv = Canvas(80, 96)

    # Grounded shadow around mausoleum base & crypt steps
    cv.rect(5, 89, 75, 93, rc("asphalt", 0))
    cv.rect(29, 92, 50, 95, rc("ink", 0))

    # --- 3/4 Pitched Stone-Slab Roof (x=5..74, y=8..40, ~38% height) ---
    # Rear stone ridge cresting & central Gothic fleuron spire (y=1..10)
    cv.rect(10, 9, 69, 11, rc("ibushi", 1))
    cv.hline(11, 68, 9, rc("ibushi", 6))
    for rx in range(13, 68, 6):
        cv.px(rx, 8, rc("ibushi", 5))
        cv.px(rx, 7, rc("ibushi", 2))
    # Central stone finial urn/spire at x=37..42, y=1..9
    cv.vline(39, 1, 8, rc("ibushi", 6))
    cv.vline(40, 1, 8, rc("ibushi", 3))
    cv.hline(38, 41, 3, rc("ibushi", 5))
    cv.rect(37, 6, 42, 8, rc("ibushi", 4))
    cv.hline(37, 42, 6, rc("ibushi", 6))

    # Sloped 3/4 heavy stone roof slabs (trapezoid widening from x=9..70 at y=11 to x=4..75 at y=37)
    for y in range(11, 38):
        t = (y - 11) / 26.0
        lx = int(round(9 - 5 * t))
        rx = int(round(70 + 5 * t))
        course = (y - 11) // 5
        in_c = (y - 11) % 5
        stagger = 6 if (course % 2 == 1) else 0
        cv.px(lx, y, rc("ibushi", 0))
        cv.px(rx, y, rc("ibushi", 0))
        for x in range(lx + 1, rx):
            slab_col = (x + stagger) % 12
            blk = _hash2d((x + stagger) // 12, course, 71)
            if in_c == 0 or slab_col == 0:
                c = rc("ibushi", 1)
            elif in_c == 1:
                c = rc("ibushi", 6 if x < 45 else 5)
            elif in_c == 4:
                c = rc("ibushi", 2)
            else:
                tone = 4 + ((blk % 3) - 1) - (1 if x > 50 else 0)
                c = rc("ibushi", max(2, min(6, tone)))
            cv.px(x, y, c)
    # Damp cemetery moss patches creeping across roof stone joints
    _scatter_moss(cv, 8, 22, 71, 37, density=3, seed=108)

    # Heavy moulded stone eaves cornice (x=4..75, y=38..41)
    cv.rect(4, 38, 75, 41, rc("ibushi", 0))
    cv.hline(5, 74, 38, rc("ibushi", 6))
    cv.hline(5, 74, 39, rc("ibushi", 4))
    cv.hline(5, 74, 40, rc("ibushi", 2))
    for dent in range(7, 73, 4):
        cv.px(dent, 40, rc("ibushi", 5))

    # --- Main Weathered Ashlar Mausoleum Walls (x=8..71, y=42..89) ---
    _fill_ashlar_wall(cv, 8, 42, 71, 89, ramp="ibushi", base_idx=3, course_h=6, block_w=10, seed=55)

    # Central Projecting Gothic Gable Pediment rising through roof (x=23..56, y=15..46)
    for y in range(15, 45):
        half = int((y - 15) * 17 / 29)
        gx0, gx1 = 39 - half, 40 + half
        cv.px(gx0, y, rc("ibushi", 0))
        cv.px(gx1, y, rc("ibushi", 0))
        if half >= 1:
            # 3/4 raking stone coping
            cv.px(gx0 + 1, y, rc("ibushi", 6))
            if half >= 2:
                cv.px(gx0 + 2, y, rc("ibushi", 5))
                cv.px(gx1 - 1, y, rc("ibushi", 3))
            for x in range(gx0 + 3, gx1 - 1):
                cv.px(x, y, rc("ibushi", 4 if ((x + y) % 5) != 0 else 2))
    # Pediment apex spirelet & carved Gothic rosette tympanum (no text!)
    cv.vline(39, 11, 15, rc("ibushi", 6))
    cv.vline(40, 11, 15, rc("ibushi", 2))
    cv.disc(39.5, 33.0, 5.2, rc("ibushi", 1))
    cv.disc(39.5, 33.0, 4.0, rc("kuro", 1))
    cv.disc(39.5, 33.0, 2.2, rc("ibushi", 5))
    for ang in range(0, 360, 60):
        rad = math.radians(ang)
        cv.px(int(round(39.5 + 3.2 * math.cos(rad))), int(round(33.0 + 3.2 * math.sin(rad))), rc("ibushi", 4))

    # --- Flanking Gothic Lancet Niches with Iron Bars (left x=18..24, right x=55..61, y=50..72) ---
    for nx0 in (18, 55):
        nx1 = nx0 + 6
        mid = nx0 + 3
        for y in range(50, 73):
            dx_lim = 3 if y >= 54 else max(0, y - 50)
            for x in range(mid - dx_lim, mid + dx_lim + 1):
                if abs(x - mid) == dx_lim or y == 72:
                    cv.px(x, y, rc("ibushi", 1))
                else:
                    cv.px(x, y, rc("kuro", 0))
        # Iron vertical grille bar & sill
        cv.vline(mid, 52, 71, rc("kuro", 3))
        cv.hline(nx0 + 1, nx1 - 1, 61, rc("kuro", 2))
        cv.hline(nx0 - 1, nx1 + 1, 73, rc("ibushi", 5))
        cv.hline(nx0 - 1, nx1 + 1, 74, rc("ibushi", 1))

    # --- Stepped Corner Buttresses (left x=7..14, right x=65..72, y=42..89) ---
    _draw_stepped_buttress(cv, 7, 14, 43, 89, (56, 73), ramp="ibushi")
    _draw_stepped_buttress(cv, 65, 72, 43, 89, (56, 73), ramp="ibushi")

    # --- Winged Stone Gargoyles Perched on Eaves Shoulders ---
    _draw_winged_gargoyle(cv, 10, 35, side=-1)
    _draw_winged_gargoyle(cv, 69, 35, side=1)

    # --- Pointed Gothic Portal & Iron-Grille Crypt Door at dx=2 (x=32..47, y=48..90) ---
    for y in range(47, 91):
        for x in range(28, 52):
            dx = abs(x - 39.5)
            arch_r = 12.0 if y >= 60 else math.sqrt(max(0.0, 144.0 - (60 - y) ** 2 * 1.15))
            if dx <= arch_r:
                ring = arch_r - dx
                if ring < 1.2:
                    cv.px(x, y, rc("ibushi", 0))
                elif ring < 2.8:
                    cv.px(x, y, rc("ibushi", 5 if x < 40 else 3))
                elif ring < 4.2:
                    cv.px(x, y, rc("ibushi", 1))
                else:
                    # Deep crypt interior behind iron grille
                    cv.px(x, y, rc("ink", 0))

    # Eerie catacomb teal-green glimmer deep inside crypt vault
    cv.disc(39.5, 68.0, 3.2, rc("teal", 1))
    cv.disc(39.5, 68.0, 1.6, rc("teal", 3))
    cv.px(39, 68, rc("teal", 4))

    # Wrought-iron double crypt grille spanning dx=2 (x=32..47, y=54..90)
    for bx in (33, 36, 39, 40, 43, 46):
        top_b = 54 + int(abs(bx - 39.5) * 0.65)
        cv.vline(bx, top_b, 90, rc("kuro", 2 if bx in (39, 40) else 3))
        cv.px(bx, top_b - 1, rc("steel", 4))  # iron spear tip
    for hy in (62, 74, 86):
        cv.hline(33, 46, hy, rc("kuro", 2))
        cv.hline(34, 45, hy - 1, rc("kuro", 4))
    # Brass/iron padlock at center meeting rail
    cv.rect(39, 73, 40, 76, rc("yellow", 3))
    cv.px(39, 73, rc("yellow", 5))

    # Flanking spiked iron lanterns beside crypt arch
    _draw_iron_lantern(cv, 26, 65)
    _draw_iron_lantern(cv, 53, 65)

    # --- Mossy Battered Stone Plinth & Crypt Threshold Steps (dx=2, x=32..47) ---
    cv.rect(6, 85, 73, 91, rc("flagstone", 1))
    cv.hline(7, 72, 85, rc("ibushi", 5))
    for y in range(86, 91):
        for x in range(7, 73):
            cv.px(x, y, rc("flagstone", 3 if ((x + y * 3) % 7) != 0 else 2))
    # Rich damp cemetery moss along plinth & buttress toes
    _scatter_moss(cv, 6, 79, 73, 91, density=12, seed=203)

    # Centered worn stone crypt steps spanning dx=2 (x=32..47, y=89..95)
    for step, (sx0, sx1, sy) in enumerate(((30, 49, 89), (31, 48, 91), (32, 47, 93))):
        cv.rect(sx0, sy, sx1, sy + 1, rc("flagstone", 4 - (step % 2)))
        cv.hline(sx0, sx1, sy, rc("flagstone", 5))
        cv.px(sx0, sy, rc("flagstone", 0))
        cv.px(sx1, sy, rc("flagstone", 0))
    cv.hline(32, 47, 95, rc("flagstone", 0))
    _scatter_moss(cv, 30, 90, 34, 94, density=16, seed=7)
    _scatter_moss(cv, 45, 90, 49, 94, density=16, seed=9)

    return cv


# ==============================================================================
# 5. gm-ogv2-bld-gargoyle-chapel.png (112x128, 7x8 tiles, doors at dx=3 x=48..63)
# ==============================================================================


def make_gm_gargoyle_chapel() -> Canvas:
    cv = Canvas(112, 128)

    # Grounded shadow around chapel footprint & steps
    cv.rect(5, 119, 107, 124, rc("asphalt", 0))
    cv.rect(42, 123, 69, 127, rc("ink", 0))

    # --- 3/4 Dark Gothic Slate Roofs (Main Nave + Lower Side Aisles, ~42% height) ---
    # Lower side-aisle 3/4 slate roofs (left x=5..32, right x=79..106, y=35..58)
    for y in range(35, 59):
        t = (y - 35) / 23.0
        lx = int(round(10 - 5 * t))
        rx = int(round(101 + 5 * t))
        shingle_row = (y - 35) % 4
        cv.px(lx, y, rc("kawara", 0))
        cv.px(rx, y, rc("kawara", 0))
        for x in range(lx + 1, rx):
            if 29 <= x <= 82 and y < 52:
                continue
            stagger = 3 if (((y - 35) // 4) % 2 == 1) else 0
            col = (x + stagger) % 6
            if shingle_row == 0 or col == 0:
                c = rc("kawara", 0)
            elif shingle_row == 1:
                c = rc("kawara", 4 if x < 56 else 3)
            else:
                c = rc("kawara", 2 if x < 56 else 1)
            cv.px(x, y, c)
    cv.hline(5, 106, 58, rc("ibushi", 5))
    cv.hline(5, 106, 59, rc("ibushi", 1))

    # Main high nave 3/4 dark slate roof (x=22..89, y=15..52)
    cv.hline(25, 86, 14, rc("kuro", 0))
    for rx in range(27, 86, 4):
        cv.px(rx, 13, rc("kuro", 3))
        cv.px(rx, 12, rc("steel", 4))  # iron ridge cresting
    for y in range(15, 53):
        t = (y - 15) / 37.0
        lx = int(round(25 - 6 * t))
        rx = int(round(86 + 6 * t))
        s_row = (y - 15) % 4
        stagger = 3 if (((y - 15) // 4) % 2 == 1) else 0
        cv.px(lx, y, rc("kawara", 0))
        cv.px(rx, y, rc("kawara", 0))
        for x in range(lx + 1, rx):
            col = (x + stagger) % 6
            h = _hash2d(x // 6, y // 4, 88)
            if s_row == 0 or col == 0:
                c = rc("kawara", 0)
            elif s_row == 1:
                c = rc("kawara", 5 if x < 56 else 4)
            else:
                tone = (3 if x < 56 else 2) + (1 if (h & 7) == 0 else 0)
                c = rc("kawara", tone)
            cv.px(x, y, c)
    _scatter_moss(cv, 22, 36, 89, 51, density=3, seed=312)

    # Central Octagonal Bell-Turret / Fleche Spirelet (x=50..61, y=1..24)
    for y in range(2, 16):
        half = int((y - 2) * 5 / 13)
        cv.hline(55 - half, 56 + half, y, rc("kawara", 0))
        if half >= 1:
            cv.hline(55 - half + 1, 55, y, rc("kawara", 5))
            if 56 <= 56 + half - 1:
                cv.hline(56, 56 + half - 1, y, rc("kawara", 2))
    cv.px(55, 0, rc("steel", 5))
    cv.hline(54, 57, 1, rc("kuro", 3))
    # Louvered timber/stone belfry stage (y=16..23)
    cv.rect(50, 16, 61, 23, rc("ibushi", 2))
    cv.hline(50, 61, 16, rc("ibushi", 6))
    for lx_b in (52, 55, 58):
        cv.rect(lx_b, 18, lx_b + 1, 22, rc("kuro", 0))
    cv.hline(49, 62, 23, rc("ibushi", 5))

    # --- Main Chapel Ashlar Elevation (x=7..104, y=54..119) ---
    _fill_ashlar_wall(cv, 7, 54, 104, 119, ramp="ibushi", base_idx=3, course_h=6, block_w=10, seed=91)

    # Soaring Central Gothic Nave Gable (x=31..80, y=20..58)
    for y in range(20, 58):
        half = int((y - 20) * 24 / 37)
        gx0, gx1 = 55 - half, 56 + half
        cv.px(gx0, y, rc("ibushi", 0))
        cv.px(gx1, y, rc("ibushi", 0))
        if half >= 1:
            cv.px(gx0 + 1, y, rc("ibushi", 6))
            if half >= 2:
                cv.px(gx0 + 2, y, rc("ibushi", 5))
                cv.px(gx1 - 1, y, rc("ibushi", 3))
            for x in range(gx0 + 3, gx1 - 1):
                cv.px(x, y, rc("ibushi", 3 if ((x + y * 2) % 6) != 0 else 2))
        # Gothic crockets along raking gable edge every 5px
        if (y - 20) % 5 == 0 and half >= 3:
            cv.px(gx0 - 1, y, rc("ibushi", 5))
            cv.px(gx1 + 1, y, rc("ibushi", 3))

    # --- Central Crimson Rose Stained-Glass Window (cx=55.5, cy=56.0, r=13) ---
    cv.disc(55.5, 56.0, 13.8, rc("ibushi", 0))
    cv.disc(55.5, 56.0, 12.8, rc("ibushi", 5))
    cv.disc(55.5, 56.0, 11.4, rc("ibushi", 1))
    cv.disc(55.5, 56.0, 10.4, rc("kuro", 0))
    # Radiant crimson, ruby, magenta & gold stained-glass wheel tracery
    for y in range(45, 68):
        for x in range(44, 68):
            dx = x - 55.5
            dy = y - 56.0
            r = math.hypot(dx, dy)
            if r > 9.8:
                continue
            ang = (math.degrees(math.atan2(dy, dx)) + 360.0) % 360.0
            spoke = min(ang % 45.0, 45.0 - (ang % 45.0))
            if r < 2.1:
                c = rc("yellow", 5 if r < 1.2 else 4)
            elif 2.1 <= r < 2.9 or 6.0 <= r < 6.8 or spoke < (7.5 if r > 5 else 11.0):
                # Dark lead came & stone tracery spokes
                c = rc("kuro", 1 if r > 6 else 0)
            elif r < 6.0:
                petal = int(ang // 45.0) % 2
                c = rc("red", 4 if petal == 0 else 3)
                if dx < 0 and dy < 0:
                    c = rc("red", 5)
            else:
                sector = int(ang // 45.0) % 3
                if sector == 0:
                    c = rc("red", 3)
                elif sector == 1:
                    c = rc("maple", 3)
                else:
                    c = rc("pink", 3)
            cv.px(x, y, c)

    # --- Side-Aisle Pointed Stained-Glass Lancet Windows (left x=17..28, right x=83..94, y=66..102) ---
    for wx0 in (17, 83):
        wx1 = wx0 + 11
        wmid = wx0 + 5.5
        for y in range(66, 103):
            max_dx = 5.5 if y >= 74 else math.sqrt(max(0.0, 30.25 - (74 - y) ** 2 * 0.45))
            for x in range(wx0, wx1 + 1):
                dx = abs(x - wmid)
                if dx <= max_dx:
                    if max_dx - dx < 1.1 or y == 102:
                        cv.px(x, y, rc("ibushi", 1))
                    elif abs(x - wmid) < 0.7 or (y - 66) % 7 == 0:
                        cv.px(x, y, rc("kuro", 0))  # mullion & lead cames
                    else:
                        # Deep ruby & sapphire stained glass diamonds
                        q = ((x + y) // 3) % 3
                        if q == 0:
                            cv.px(x, y, rc("red", 3))
                        elif q == 1:
                            cv.px(x, y, rc("navy", 3))
                        else:
                            cv.px(x, y, rc("pink", 2))
                        if (x + y) % 9 == 0:
                            cv.px(x, y, rc("yellow", 4))
        cv.hline(wx0 - 1, wx1 + 1, 103, rc("ibushi", 6))
        cv.hline(wx0 - 1, wx1 + 1, 104, rc("ibushi", 2))

    # --- Four Stepped Gothic Buttresses Dividing Nave & Side Aisles ---
    _draw_stepped_buttress(cv, 6, 13, 60, 119, (76, 98), ramp="ibushi")
    _draw_stepped_buttress(cv, 31, 38, 48, 119, (66, 92), ramp="ibushi")
    _draw_stepped_buttress(cv, 73, 80, 48, 119, (66, 92), ramp="ibushi")
    _draw_stepped_buttress(cv, 98, 105, 60, 119, (76, 98), ramp="ibushi")

    # --- Four Perched Stone Gargoyles (Nave Shoulders + Outer Aisle Corners) ---
    _draw_winged_gargoyle(cv, 28, 49, side=-1)
    _draw_winged_gargoyle(cv, 83, 49, side=1)
    _draw_winged_gargoyle(cv, 9, 55, side=-1)
    _draw_winged_gargoyle(cv, 102, 55, side=1)

    # --- Arched Gothic Double Doors Centered at dx=3 (x=48..63, y=75..120) ---
    # Gabled stone hood-mould above portal (y=70..78)
    for dy in range(9):
        cv.px(55 - dy * 2, 70 + dy, rc("ibushi", 6))
        cv.px(56 + dy * 2, 70 + dy, rc("ibushi", 4))
    cv.vline(55, 68, 70, rc("ibushi", 6))

    # Receding pointed stone archivolts (x=42..69, y=74..120)
    for y in range(74, 121):
        for x in range(42, 70):
            dx = abs(x - 55.5)
            arch_r = 13.5 if y >= 88 else math.sqrt(max(0.0, 182.25 - (88 - y) ** 2 * 0.9))
            if dx <= arch_r:
                ring = arch_r - dx
                if ring < 1.2:
                    cv.px(x, y, rc("ibushi", 0))
                elif ring < 3.0:
                    cv.px(x, y, rc("ibushi", 6 if x < 56 else 4))
                elif ring < 4.5:
                    cv.px(x, y, rc("ibushi", 2))
                elif ring < 5.8:
                    cv.px(x, y, rc("ibushi", 4 if x < 56 else 2))
                else:
                    # Heavy arched double oak doors at x=48..63
                    if y < 87:
                        # Crimson & gold stained-glass tympanum fanlight
                        cv.px(x, y, rc("yellow", 4) if (x + y) % 4 == 0 else rc("red", 3))
                    else:
                        plank = (x - 48) % 3
                        c = rc("wood", 3 if plank == 0 else 2) if x < 56 else rc("darkwood", 3 if plank == 0 else 2)
                        cv.px(x, y, c)
    # Transom bar & central meeting stile of double doors (x=48..63)
    cv.hline(48, 63, 87, rc("darkwood", 0))
    cv.hline(48, 63, 88, rc("wood", 4))
    cv.vline(55, 87, 120, rc("darkwood", 0))
    cv.vline(56, 87, 120, rc("darkwood", 1))
    # Ornate wrought-iron strap hinges & brass ring knockers
    for hy in (93, 106, 115):
        cv.hline(48, 53, hy, rc("kuro", 1))
        cv.px(53, hy - 1, rc("steel", 3))
        cv.hline(58, 63, hy, rc("kuro", 1))
        cv.px(58, hy - 1, rc("steel", 3))
    for kx in (52, 59):
        cv.rect(kx, 100, kx + 1, 102, rc("yellow", 4))
        cv.px(kx, 100, rc("yellow", 5))

    # Flanking wrought-iron wall lanterns
    _draw_iron_lantern(cv, 40, 92)
    _draw_iron_lantern(cv, 71, 92)

    # --- Mossy Battered Stone Plinth & Chapel Steps at dx=3 (x=48..63) ---
    cv.rect(6, 115, 105, 121, rc("flagstone", 1))
    cv.hline(7, 104, 115, rc("ibushi", 5))
    for y in range(116, 121):
        for x in range(7, 105):
            cv.px(x, y, rc("flagstone", 3 if ((x + y) % 5) != 0 else 2))
    _scatter_moss(cv, 6, 110, 105, 121, density=10, seed=409)

    # Broad 3-tier stone chapel steps centered on dx=3 (x=48..63)
    for step, (sx0, sx1, sy) in enumerate(((44, 67, 120), (46, 65, 122), (47, 64, 124))):
        cv.rect(sx0, sy, sx1, sy + 1, rc("flagstone", 4 - (step % 2)))
        cv.hline(sx0, sx1, sy, rc("flagstone", 5))
        cv.px(sx0, sy, rc("flagstone", 0))
        cv.px(sx1, sy, rc("flagstone", 0))
    cv.hline(47, 64, 126, rc("flagstone", 0))

    return cv


# ==============================================================================
# 6. gm-ogv2-bld-wrought-gatehouse.png (96x96, 6x6 tiles)
#    CRITICAL: walk-through tiles (2,5) and (3,5) (x=32..63, y=80..95) MUST be 100% alpha=0!
# ==============================================================================


def _draw_stone_raven(cv: Canvas, cx: int, cy: int, *, facing: int) -> None:
    """Sculpted dark slate/basalt raven perched atop gatehouse pier (facing=+1 right, -1 left)."""
    # Stone pedestal pad
    cv.hline(cx - 3, cx + 3, cy + 5, rc("ibushi", 5))
    cv.hline(cx - 3, cx + 3, cy + 6, rc("ibushi", 1))
    # Tail feathers angled behind
    for dt in range(1, 5):
        tx = cx - facing * (1 + dt)
        ty = cy + 2 + (dt // 2)
        cv.px(tx, ty, rc("kuro", 1))
        cv.px(tx, ty - 1, rc("kawara", 2))
    # Plump raven body & glossy slate wing
    cv.ellipse(cx, cy + 1.5, 3.2, 2.8, rc("kuro", 0))
    cv.ellipse(cx, cy + 1.5, 2.3, 2.0, rc("kuro", 2))
    cv.px(cx - facing, cy + 1, rc("kawara", 4))
    cv.px(cx, cy + 1, rc("kawara", 3))
    # Head & sharp hooked raven beak
    hx = cx + facing * 2
    cv.rect(hx - 1, cy - 2, hx + 1, cy, rc("kuro", 1))
    cv.px(hx, cy - 2, rc("kawara", 4))
    cv.px(hx + facing, cy - 1, rc("yellow", 4))  # glinting eye
    cv.hline(hx + facing * 2, hx + facing * 3, cy - 1, rc("kuro", 3))
    cv.px(hx + facing * 3, cy, rc("kuro", 0))  # hooked beak tip
    # Talons
    cv.px(cx - 1, cy + 4, rc("kuro", 3))
    cv.px(cx + 1, cy + 4, rc("kuro", 3))


def make_gm_wrought_gatehouse() -> Canvas:
    cv = Canvas(96, 96)

    # Grounded shadows strictly under left wing/pier (x=1..31) and right pier/wing (x=64..94)
    cv.rect(1, 90, 31, 94, rc("asphalt", 0))
    cv.hline(2, 31, 95, rc("ink", 0))
    cv.rect(64, 90, 94, 94, rc("asphalt", 0))
    cv.hline(64, 93, 95, rc("ink", 0))

    # --- Outer Wrought-Iron Manor Fence Wings (left x=1..11, right x=84..94, y=44..92) ---
    for wx0, wx1 in ((1, 11), (84, 94)):
        # Spiked wrought-iron spear railings (y=44..76)
        cv.hline(wx0, wx1, 50, rc("kuro", 1))
        cv.hline(wx0, wx1, 72, rc("kuro", 1))
        for rx in range(wx0 + 1, wx1 + 1, 3):
            cv.vline(rx, 46, 75, rc("kuro", 2))
            cv.px(rx, 45, rc("steel", 4))
            cv.px(rx, 44, rc("yellow", 4))  # gilded spear finial
        # Ashlar dwarf wall & mossy base (y=75..92)
        cv.rect(wx0, 75, wx1, 77, rc("ibushi", 5))
        cv.hline(wx0, wx1, 75, rc("ibushi", 6))
        _fill_ashlar_wall(cv, wx0, 78, wx1, 92, ramp="ibushi", base_idx=3, course_h=5, block_w=7, seed=19)
        _scatter_moss(cv, wx0, 84, wx1, 92, density=12, seed=63)

    # --- Overhead 3/4 Stone Gatehouse Parapet Bridge & Pointed Archway (x=25..70, y=8..58) ---
    # 3/4 Crenellated Stone Parapet Top Walkway (y=11..24, clear horizontal top planes!)
    cv.rect(26, 13, 69, 25, rc("ibushi", 0))
    # Rear merlons & 3/4 walkway deck slab (y=13..20)
    cv.rect(27, 15, 68, 20, rc("flagstone", 4))
    cv.hline(27, 68, 15, rc("ibushi", 6))
    # Front crenellated merlons with 3/4 bright top copings
    for mx in range(27, 66, 8):
        cv.rect(mx, 11, mx + 4, 15, rc("ibushi", 4))
        cv.hline(mx, mx + 4, 11, rc("ibushi", 6))
        cv.frame(mx - 1, 11, mx + 5, 15, rc("ibushi", 0))
    # Central raised Gothic heraldic gablet on bridge parapet (x=41..54, y=6..24, zero text!)
    for y in range(6, 16):
        half = min(6, (y - 6) * 7 // 9)
        cv.hline(47 - half, 48 + half, y, rc("ibushi", 0))
        if half >= 1:
            cv.hline(47 - half + 1, 47, y, rc("ibushi", 6))
            if 48 <= 48 + half - 1:
                cv.hline(48, 48 + half - 1, y, rc("ibushi", 3))
    cv.rect(42, 16, 53, 24, rc("ibushi", 3))
    # Carved crimson/iron Gothic escutcheon shield (pure geometric chevron, zero letters)
    cv.rect(45, 15, 50, 21, rc("kuro", 0))
    cv.rect(46, 16, 49, 20, rc("red", 3))
    cv.px(47, 17, rc("yellow", 4))
    cv.px(48, 17, rc("yellow", 4))
    cv.px(46, 18, rc("yellow", 3))
    cv.px(49, 18, rc("yellow", 3))

    # Moulded Ashlar Arch Bridge Spandrels & Pointed Gothic Archway (x=31..64, y=24..56)
    cv.hline(27, 68, 24, rc("ibushi", 6))
    cv.hline(27, 68, 25, rc("ibushi", 2))
    for y in range(26, 57):
        for x in range(32, 64):
            dx = abs(x - 47.5)
            # Pointed Gothic arch opening: apex at y=37 (dx=0), widening to dx=16 at y=56
            if y < 37:
                open_r = -1.0
            else:
                open_r = ((y - 37) / 19.0) ** 0.72 * 16.2
            if dx > open_r + 3.2:
                # Ashlar bridge spandrel masonry
                c = rc("ibushi", 4 if ((x + y * 2) % 6) != 0 else 2)
                if x > 52:
                    c = rc("ibushi", 3 if ((x + y * 2) % 6) != 0 else 1)
                cv.px(x, y, c)
            elif dx > open_r + 1.0:
                # Stone arch voussoir ring
                cv.px(x, y, rc("ibushi", 6 if x < 48 else 4))
            elif dx > open_r:
                cv.px(x, y, rc("ibushi", 0))
            else:
                # Open archway air — draw raised wrought-iron portcullis teeth near top of arch (y=38..50)
                port_bot = 49 - int((16.0 - dx) * 0.22)
                if y <= port_bot:
                    if int(round(x)) % 4 == 0:
                        cv.px(x, y, rc("kuro", 1 if y < port_bot else 4))
                    elif y in (41, 45):
                        cv.px(x, y, rc("kuro", 2))
                elif y == port_bot + 1 and int(round(x)) % 4 == 0:
                    cv.px(x, y, rc("steel", 4))  # gleaming iron portcullis fang tip

    # Scrolled wrought-iron cresting atop bridge parapet (y=8..11)
    for sx in (34, 38, 57, 61):
        cv.vline(sx, 8, 11, rc("kuro", 1))
        cv.px(sx, 7, rc("steel", 4))

    # --- Twin Massive Gothic Ashlar Gatehouse Piers (Left x=11..31, Right x=64..84, y=15..93) ---
    for px0, px1, is_left in ((11, 31, True), (64, 84, False)):
        pmid = (px0 + px1) // 2
        # 3/4 Pyramidal Dark Slate & Stone Cap Roof (y=15..30)
        for y in range(15, 31):
            half = min(11, 2 + (y - 15) * 9 // 15)
            rx0, rx1 = pmid - half, pmid + half
            cv.px(rx0, y, rc("kawara", 0))
            cv.px(rx1, y, rc("kawara", 0))
            for x in range(rx0 + 1, rx1):
                if (y - 15) % 4 == 0:
                    c = rc("kawara", 1)
                elif x <= pmid:
                    c = rc("kawara", 5 if (y % 2 == 0) else 4)
                else:
                    c = rc("kawara", 3 if (y % 2 == 0) else 2)
                cv.px(x, y, c)
        # Moulded 3/4 stone cornice below pier roof (y=31..34)
        cv.rect(px0 - 1, 31, px1 + 1, 34, rc("ibushi", 0))
        cv.hline(px0, px1, 31, rc("ibushi", 6))
        cv.hline(px0, px1, 32, rc("ibushi", 4))
        cv.hline(px0, px1, 33, rc("ibushi", 2))

        # Coursed Ashlar Pier Shaft (y=35..88) — strictly within x=11..31 and x=64..84!
        _fill_ashlar_wall(cv, px0, 35, px1, 88, ramp="ibushi", base_idx=3, course_h=6, block_w=9, seed=33 if is_left else 77)

        # Moulded stone stringcourses with 3/4 top bevels
        for sy in (46, 72):
            cv.hline(px0, px1, sy, rc("ibushi", 0))
            cv.hline(px0 + 1, px1 - 1, sy + 1, rc("ibushi", 6))
            cv.hline(px0, px1, sy + 2, rc("ibushi", 1))

        # Recessed Gothic iron-barred guard lancet slit (y=51..68)
        for y in range(51, 69):
            half = 3 if y >= 55 else max(0, y - 51)
            for x in range(pmid - half, pmid + half + 1):
                if abs(x - pmid) == half or y == 68:
                    cv.px(x, y, rc("ibushi", 1))
                else:
                    cv.px(x, y, rc("kuro", 0))
        cv.vline(pmid, 53, 67, rc("kuro", 3))
        cv.hline(pmid - 2, pmid + 2, 60, rc("kuro", 2))
        cv.hline(pmid - 4, pmid + 4, 69, rc("ibushi", 5))

        # Battered mossy stone pier plinth (y=85..93, clamped strictly outside x=32..63!)
        bx0 = max(0, px0 - 1) if is_left else px0
        bx1 = px1 if is_left else min(95, px1 + 1)
        cv.rect(bx0, 85, bx1, 93, rc("flagstone", 1))
        cv.hline(bx0 + 1, bx1 - 1, 85, rc("ibushi", 5))
        for y in range(86, 93):
            for x in range(bx0 + 1, bx1):
                cv.px(x, y, rc("flagstone", 3 if ((x + y) % 5) != 0 else 2))
        _scatter_moss(cv, bx0, 80, bx1, 93, density=13, seed=501 if is_left else 509)

    # --- Stone Ravens Perched Atop Left & Right Gatehouse Piers ---
    _draw_stone_raven(cv, 21, 9, facing=1)
    _draw_stone_raven(cv, 74, 9, facing=-1)

    # --- Spiked Wrought-Iron Bracket Lanterns Mounted on Piers (strictly x<=31 and x>=64) ---
    # Inner jamb brackets & lanterns at x=27..31 and x=64..68 (y=55..66, well outside walk-through!)
    cv.hline(28, 31, 56, rc("kuro", 1))
    cv.line(29, 56, 31, 59, rc("kuro", 2))
    _draw_iron_lantern(cv, 28, 60)

    cv.hline(64, 67, 56, rc("kuro", 1))
    cv.line(66, 56, 64, 59, rc("kuro", 2))
    _draw_iron_lantern(cv, 67, 60)

    # Swung-open wrought-iron gate leaves folded back high on upper jambs (y=53..77 ONLY, stopping above y=80!)
    for gx0, gx1 in ((32, 34), (61, 63)):
        cv.frame(gx0, 54, gx1, 77, rc("kuro", 1))
        cv.vline(gx0 + 1, 53, 77, rc("kuro", 3))
        cv.px(gx0 + 1, 52, rc("yellow", 4))

    # Enforce CRITICAL walk-through transparency on tiles (2,5) and (3,5): x=32..63, y=80..95
    cv.clear_rect(32, 80, 63, 95)

    return cv


# ==============================================================================
# Entrypoint & Strict Verification
# ==============================================================================


SPRITES = [
    ("wz-ogv2-fourposter-magic-bed.png", (32, 48), make_wz_fourposter_magic_bed),
    ("wz-ogv2-owl-perch-roost.png", (48, 48), make_wz_owl_perch_roost),
    ("wz-ogv2-floating-candelabra-hearth.png", (48, 48), make_wz_floating_candelabra_hearth),
    ("gm-ogv2-bld-mausoleum-crypt.png", (80, 96), make_gm_mausoleum_crypt),
    ("gm-ogv2-bld-gargoyle-chapel.png", (112, 128), make_gm_gargoyle_chapel),
    ("gm-ogv2-bld-wrought-gatehouse.png", (96, 96), make_gm_wrought_gatehouse),
]


def _verify_gatehouse_walkthrough(path: Path) -> tuple[bool, int]:
    im = Image.open(path).convert("RGBA")
    non_transparent = 0
    for y in range(80, 96):
        for x in range(32, 64):
            if im.getpixel((x, y))[3] != 0:
                non_transparent += 1
    return non_transparent == 0, non_transparent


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
        extra = ""
        sprite_ok = rep.ok
        errs = list(rep.errors)
        if filename == "gm-ogv2-bld-wrought-gatehouse.png":
            wt_ok, wt_bad = _verify_gatehouse_walkthrough(out_path)
            extra = f" | gate_walkthrough_clear={wt_ok} (non_alpha0={wt_bad})"
            if not wt_ok:
                sprite_ok = False
                errs.append(f"gatehouse_walkthrough_non_alpha0={wt_bad}")
                all_ok = False
        status = "PASS" if sprite_ok else f"FAIL({errs})"
        print(
            f"{status} | {filename:38s} | {rep.width:3d}x{rep.height:<3d} | "
            f"opaque={rep.opaque_pixels:5d} | colors={rep.unique_colors:3d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256}{extra}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
