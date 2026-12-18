#!/usr/bin/env python3
"""OGv2 Gold Standard Wave 3 (V04) — Farm-Valley Hero Buildings C.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels (`#000000 = 0`, `pv = 0`, `av = 0`), material-specific
`ramp[0]` soft contours, rich 3/4 roof top planes, warm interior/botanical showcase
windows, centered south entrances, 2-tone ground contact shadows, and strict Mode-1
(`방식 1`) framed fascia signboards featuring pure Pixel-Art Pictogram Emblems
(ZERO text/letters).

Generates 3 Farm-Valley Buildings:
  1. fm-f18-bld-riverside-millhouse.png (7x6 tiles = 112x96px, signSlot: dx=2, dy=3, w=3, h=1)
  2. fm-f18-bld-honey-apiary-shed.png   (5x5 tiles =  80x80px, signSlot: dx=1, dy=2, w=3, h=1)
  3. fm-f18-bld-flower-conservatory.png (6x6 tiles =  96x96px, signSlot: dx=1, dy=3, w=4, h=1)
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

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_PIECES_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "pieces"
DEFAULT_META_PATH = ROOT / "tiledata" / "farm-valley" / "ogv2-f180" / "meta_v04.json"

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
    """Pixel-exact RGBA canvas strictly using palette ramp colors."""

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
    """2-tone opaque contact shadow anchored under plinths, steps, and wheels."""
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x in (x0, x1)) and (y in (y0, y1)):
                continue
            edge_dist = min(x - x0, x1 - x, y1 - y)
            tone = 1 if (y <= y0 + 1 and edge_dist >= 2) else 2
            cv.p_under(x, y, C("pavement", tone))


def draw_mossy_stone_wall(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    moss_bias_x: int = 80,
    seed: int = 31,
) -> None:
    """River-cobble and dressed stone masonry with damp moss tufts."""
    mid_x = (x0 + x1) * 0.5
    course_h = 5
    block_w = 9
    for y in range(y0, y1 + 1):
        cy = (y - y0) // course_h
        ry = (y - y0) % course_h
        stagger = (block_w // 2) if (cy % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.p(x, y, C("stone", 0))
                continue
            bx = (x - x0 + stagger) // block_w
            rx = (x - x0 + stagger) % block_w
            n = _hnoise(bx * 3 + x // 3, cy * 5 + y // 4, seed)
            sun = 1 if (x < mid_x + 4 and y < (y0 + y1) // 2 + 3) else 0
            damp = 1 if (x >= moss_bias_x or y >= y1 - 5) else 0
            if ry == 0 or rx == 0:
                if damp and (n % 3 == 0):
                    cv.p(x, y, C("moss", 1 if ry == 0 else 2))
                else:
                    cv.p(x, y, C("stone", 1 + (1 if x < mid_x else 0)))
            else:
                if (damp and n % 5 == 0) or (n % 17 == 0 and ry >= 3):
                    cv.p(x, y, C("moss", 3 if ry == 1 else 2))
                elif ry == 1 and rx > 1:
                    cv.p(x, y, C("stone", min(6, 4 + sun)))
                else:
                    use_r = "flagstone" if (bx + cy) % 2 == 1 else "stone"
                    base = 3 + sun - (1 if x > x1 - 7 else 0) + (1 if n % 7 == 0 else 0)
                    cv.p(x, y, C(use_r, max(1, min(len(R[use_r]) - 1, base))))


# ==============================================================================
# 1. Riverside Millhouse — `fm-f18-bld-riverside-millhouse.png` (7x6 = 112x96px)
# ==============================================================================
def build_riverside_millhouse() -> Canvas:
    """7x6 tiles (112x96px): Mossy river-stone & half-timber cottage with overhead
    wooden flume, detailed 3/4 wooden paddle waterwheel on the right flank, stacked
    flour sacks + carved millstone on the left, and Mode-1 Waterwheel + Grain-Ear
    Pictogram signboard at `signSlot` (dx=2, dy=3, w=3, h=1 -> x=32..79, y=48..63).
    """
    cv = Canvas(112, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow & Millrace Tailwater Pool (y=85..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 88, 108, 94)
    draw_ground_shadow(cv, 38, 91, 69, 95)

    # Mossy stone millrace trough & turquoise tailwater pool under wheel (x=83..109, y=83..93)
    cv.rect(83, 83, 109, 93, C("stone", 0))
    for y in range(84, 93):
        for x in range(84, 109):
            if y in (84, 92) or x in (84, 108):
                cv.p(x, y, C("moss", 2) if (x + y) % 3 == 0 else C("stone", 2))
            else:
                wave = (x + y * 2) % 6
                if wave == 0:
                    cv.p(x, y, C("white", 6))
                elif wave in (1, 2):
                    cv.p(x, y, C("glass", 5 if y < 89 else 4))
                else:
                    cv.p(x, y, C("teal", 3 if y < 89 else 2))

    # ------------------------------------------------------------------
    # B. Cottage Main Body: Upper Half-Timber & Lower Mossy Stone (x=6..86, y=45..90)
    # ------------------------------------------------------------------
    # Lower mossy river-stone masonry wall (x=6..86, y=65..89)
    draw_mossy_stone_wall(cv, 6, 65, 86, 89, moss_bias_x=72, seed=41)

    # Molded stone water-table ledge at y=64..65
    cv.rect(5, 64, 87, 65, C("stone", 0))
    cv.hline(6, 86, 64, C("stone", 5))
    for mx in (14, 15, 29, 73, 74, 82, 83):
        cv.p(mx, 64, C("moss", 3))

    # Upper cream lime-plaster & oak half-timbered wall (x=6..86, y=45..63)
    cv.rect(6, 45, 86, 63, C("wood", 0))
    for y in range(46, 63):
        for x in range(7, 86):
            n = _hnoise(x, y, 19)
            sun = 1 if (x < 48 and y < 56) else 0
            rname = "cream" if (n % 3 != 0) else "kinari"
            cv.p(x, y, C(rname, min(len(R[rname]) - 1, 4 + sun - (1 if x > 78 else 0))))

    # Heavy oak half-timber framing posts, sill beam, and diagonal braces
    for px0 in (6, 29, 80, 84):
        cv.rect(px0, 45, px0 + 2, 63, C("wood", 1))
        cv.vline(px0 + 1, 46, 62, C("wood", 3 if px0 < 75 else 2))
    # Horizontal timber head-plate & mid-rail
    cv.rect(6, 45, 86, 47, C("wood", 1))
    cv.hline(7, 85, 46, C("wood", 3))
    cv.hline(8, 29, 58, C("wood", 2))
    # Diagonal oak corner brace on left upper bay
    cv.line(9, 47, 15, 57, C("wood", 2))
    cv.line(10, 47, 16, 57, C("wood", 3))
    cv.line(28, 47, 23, 57, C("wood", 2))

    # Left Warm-Lit Cottage Casement Window (x=12..25, y=49..62)
    cv.rect(11, 49, 26, 62, C("wood", 0))
    cv.rect(12, 50, 25, 61, C("wood", 3))
    for wy in range(51, 61):
        for wx in range(13, 25):
            if wx in (18, 19) or wy == 55:
                cv.p(wx, wy, C("wood", 1))
            else:
                d_glow = math.hypot(wx - 18.5, wy - 56.0)
                if d_glow < 2.6:
                    cv.p(wx, wy, C("yellow", 5))
                elif d_glow < 4.5:
                    cv.p(wx, wy, C("orange", 5 if wy < 57 else 4))
                else:
                    cv.p(wx, wy, C("cha", 6 if wx < 18 else 5))
    # Specular glint & mossy window sill with tiny herb pot
    cv.p(14, 52, C("white", 6))
    cv.p(21, 52, C("white", 6))
    cv.rect(10, 61, 27, 63, C("stone", 0))
    cv.hline(11, 26, 62, C("stone", 5))
    cv.rect(15, 59, 18, 61, C("brick", 3))
    cv.hline(15, 18, 58, C("moss", 4))
    cv.p(16, 57, C("yellow", 5))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia Signboard (`signSlot`: x=32..79, y=48..63)
    #    Emblem: Wooden Waterwheel + Golden Grain-Ear (ZERO text/letters!)
    # ------------------------------------------------------------------
    # Iron hanger brackets anchoring signboard to timber frame
    for bx in (35, 76):
        cv.vline(bx, 46, 48, C("steel", 1))
    # Outer dark oak & wrought-iron sign border (exact 48x16px slot: x=32..79, y=48..63)
    cv.rect(32, 48, 79, 63, C("wood", 0))
    cv.rect(33, 49, 78, 62, C("cha", 5))
    cv.hline(33, 78, 49, C("cha", 6))
    cv.hline(33, 78, 62, C("wood", 2))
    # Recessed deep mossy-espresso emblem plate (x=35..76, y=50..61)
    cv.rect(35, 50, 76, 61, C("darkwood", 1))
    for sy in range(51, 61):
        for sx in range(36, 76):
            cv.p(sx, sy, C("moss", 0) if (sx + sy) % 3 == 0 else C("darkwood", 1))
    # Corner brass rivets
    for rx, ry in ((34, 50), (77, 50), (34, 61), (77, 61)):
        cv.p(rx, ry, C("yellow", 5))

    # Pictogram 1 (Left, center 46, 55): Crisp 8-Paddle Waterwheel + Cyan Wave
    w_cx, w_cy = 46.0, 55.0
    for py in range(50, 61):
        for px in range(40, 53):
            d = math.hypot(px - w_cx, py - w_cy)
            if 3.6 <= d <= 4.7:
                cv.p(px, py, C("yellow", 4 if py <= 55 else 3))
            elif d <= 1.4:
                cv.p(px, py, C("yellow", 5))
            elif d < 3.6:
                dx_w, dy_w = px - w_cx, py - w_cy
                if abs(dx_w) < 0.65 or abs(dy_w) < 0.65 or abs(abs(dx_w) - abs(dy_w)) < 0.7:
                    cv.p(px, py, C("cha", 6))
    # 8 outer paddle tips around the wheel icon
    for px, py in ((46, 50), (46, 60), (41, 55), (51, 55), (42, 51), (50, 51), (42, 59), (50, 59)):
        cv.p(px, py, C("yellow", 5 if py <= 55 else 4))
    # Sparkling blue-cyan stream wave beneath wheel icon
    for wx, wy, wc in (
        (39, 59, C("glass", 5)), (40, 60, C("glass", 6)), (41, 60, C("teal", 5)),
        (42, 59, C("glass", 5)), (43, 60, C("glass", 6)), (44, 60, C("teal", 5)),
        (49, 60, C("glass", 6)), (50, 60, C("teal", 5)), (51, 59, C("glass", 5)),
        (52, 60, C("glass", 6)),
    ):
        cv.p(wx, wy, wc)

    # Small golden separator diamond at x=55, y=55
    cv.p(55, 55, C("yellow", 4))
    cv.p(55, 56, C("cha", 5))

    # Pictogram 2 (Right, x=58..73, y=51..60): Plump Golden Grain-Ear / Wheat Stalk
    # Diagonal stem from bottom-left (59, 60) up-right to tip (72, 51)
    cv.line(59, 60, 71, 52, C("cha", 5))
    # Crimson harvest ribbon tie near stem base
    cv.p(60, 59, C("red", 4))
    cv.p(61, 60, C("red", 3))
    cv.p(59, 58, C("red", 4))
    # Paired plump golden wheat kernels stepping up the ear
    kernels = [
        (62, 56, 63, 58),
        (64, 54, 66, 57),
        (66, 53, 68, 56),
        (68, 52, 70, 54),
    ]
    for kx_u, ky_u, kx_l, ky_l in kernels:
        # Upper-left kernel grain
        cv.p(kx_u, ky_u, C("yellow", 5))
        cv.p(kx_u + 1, ky_u, C("yellow", 4))
        # Lower-right kernel grain
        cv.p(kx_l, ky_l, C("yellow", 5))
        cv.p(kx_l + 1, ky_l, C("cha", 6))
    # Golden terminal kernel & delicate awns at tip
    cv.p(71, 52, C("yellow", 5))
    cv.p(72, 51, C("yellow", 5))
    cv.p(73, 51, C("yellow", 4))
    cv.p(71, 51, C("yellow", 4))
    cv.p(72, 53, C("yellow", 4))

    # ------------------------------------------------------------------
    # D. Arched Millhouse Entrance, Brass Lantern, Flour Sacks & Millstone
    # ------------------------------------------------------------------
    # Dressed stone archway & sturdy oak double doors (x=43..67, y=65..89, center 55)
    arch_cx = 55.0
    for y in range(65, 90):
        for x in range(43, 68):
            if y < 71:
                d = math.hypot(x - arch_cx, (y - 71.0) * 1.35)
                if d > 12.2:
                    continue
                if d >= 9.3:
                    cv.p(x, y, C("stone", 0 if d >= 11.2 else (5 if x < arch_cx else 3)))
                    continue
            else:
                if x in (43, 67):
                    cv.p(x, y, C("stone", 0))
                    continue
                if x in (44, 45, 65, 66):
                    cv.p(x, y, C("stone", 5 if x < 50 else 3))
                    continue

            # Oak double millhouse doors (x=46..64, y=68..89)
            if x == 55:
                cv.p(x, y, C("wood", 0))
            elif x in (46, 64) or y == 89:
                cv.p(x, y, C("wood", 1))
            else:
                plank = (x - 46) % 3
                tone = 4 if (x < 55 and plank == 1) else (3 if plank != 0 else 2)
                cv.p(x, y, C("wood", tone))

    # Warm lit small door windows (x=49..52 & x=58..61, y=71..75)
    for wx0 in (49, 58):
        cv.rect(wx0, 71, wx0 + 3, 75, C("wood", 0))
        cv.rect(wx0 + 1, 72, wx0 + 2, 74, C("yellow", 5))
        cv.p(wx0 + 2, 74, C("orange", 4))
    # Wrought-iron strap hinges & brass ring handles
    for hy in (77, 84):
        cv.hline(46, 51, hy, C("steel", 2))
        cv.hline(59, 64, hy, C("steel", 2))
    cv.p(53, 80, C("yellow", 5))
    cv.p(57, 80, C("yellow", 5))

    # Centered stone entrance steps (x=41..69, y=89..94)
    for si, (sx0, sx1, sy) in enumerate([(43, 67, 89), (41, 69, 91), (40, 70, 93)]):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5 - si))
    cv.p(42, 91, C("moss", 3))
    cv.p(68, 91, C("moss", 2))

    # Warm Hanging Mill Lantern beside left doorpost (x=37..41, y=67..74)
    cv.hline(38, 42, 67, C("steel", 1))
    cv.rect(38, 68, 41, 73, C("steel", 0))
    cv.rect(39, 69, 40, 72, C("yellow", 5))
    cv.p(39, 72, C("orange", 4))

    # Foreground Left Props: Wooden Pallet + 2 Plump Flour Sacks + Carved Granite Millstone
    # Wooden pallet (x=7..24, y=89..91)
    cv.rect(7, 89, 24, 91, C("wood", 0))
    cv.hline(8, 23, 90, C("wood", 4))
    # Rear-left tall flour sack (x=9..17, y=76..89) & front-right flour sack (x=15..23, y=80..89)
    for sx0, sy0, sx1, sy1 in ((9, 77, 17, 89), (15, 80, 23, 89)):
        # Tied sack ears at top
        cv.hline(sx0 + 2, sx1 - 2, sy0 - 2, C("cream", 5))
        cv.hline(sx0 + 3, sx1 - 3, sy0 - 1, C("red", 3))
        for y in range(sy0, sy1 + 1):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y in (sy0, sy1):
                    cv.p(x, y, C("cream", 0))
                elif y == (sy0 + sy1) // 2 and sx0 + 2 <= x <= sx1 - 2:
                    cv.p(x, y, C("red", 4 if x < (sx0 + sx1) // 2 else 3))
                else:
                    cv.p(x, y, C("cream", 6 if (x < sx0 + 4 and y < sy1 - 2) else 4))

    # Leaned Carved Granite Millstone (`맷돌`, center 31, 85, r=5.6)
    for y in range(79, 92):
        for x in range(25, 38):
            d = math.hypot(x - 31.0, y - 85.0)
            if d <= 5.8:
                if d >= 4.7:
                    cv.p(x, y, C("stone", 0))
                elif abs(x - 31.0) <= 1.1 and abs(y - 85.0) <= 1.1:
                    # Square iron-rimmed millstone eye
                    cv.p(x, y, C("ink", 1))
                elif int(x + y) % 3 == 0 and d > 1.8:
                    # Carved grinding furrows
                    cv.p(x, y, C("stone", 2))
                else:
                    cv.p(x, y, C("stone", 5 if (x < 31 and y < 86) else 3))

    # ------------------------------------------------------------------
    # E. 3/4 Weathered Cedar-Shake & Mossy Roof + Hoist Dormer + Chimney (y=3..46)
    # ------------------------------------------------------------------
    # Left River-Stone Chimney (x=13..22, y=4..24)
    draw_mossy_stone_wall(cv, 13, 6, 22, 24, moss_bias_x=19, seed=73)
    cv.rect(12, 5, 23, 7, C("stone", 0))
    cv.hline(13, 22, 6, C("stone", 5))
    # Terracotta chimney pot
    cv.rect(15, 3, 20, 5, C("brick", 1))
    cv.rect(16, 3, 19, 4, C("brick", 4))

    # Cast 2px eaves shadow onto top of cottage timber wall
    cv.darken_rect(6, 46, 86, 47, steps=1)

    # Main 3/4 Cottage Split-Shake Roof Plane (y=13..45, x tapers from 12..81 to 3..91)
    for y in range(13, 46):
        t = (y - 13) / 32.0
        rx0 = int(round(12 - t * 9))
        rx1 = int(round(81 + t * 10))
        course = (y - 13) // 4
        ry = (y - 13) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y == 45:
                cv.p(x, y, C("wood", 0))
                continue
            if y == 13:
                cv.p(x, y, C("wood", 0))
                continue
            if y in (14, 15):
                # Heavy pegged cedar ridge cap with mossy flecks
                cv.p(x, y, C("moss", 3) if (x > 66 and x % 5 == 0) else C("cedar", 5 if y == 14 else 3))
                continue
            if y == 44:
                cv.p(x, y, C("cedar", 4 if x < 55 else 3))
                continue
            sx = (x + stagger) % 6
            n = _hnoise(x // 4 + course, course * 3 + ry, 53)
            sun = 1 if (x < 46 and y < 34) else (0 if x < 68 else -1)
            # Damp riverside moss patches along right slope & lower eaves
            is_moss = (
                (x > 68 and n % 4 == 0)
                or (y >= 39 and n % 5 == 0)
                or (x < 22 and y >= 35 and n % 6 == 0)
            )
            if is_moss:
                cv.p(x, y, C("moss", 4 if (ry <= 1 and x < 60) else (3 if ry <= 2 else 2)))
            elif ry == 3 and sx in (1, 2, 3, 4):
                cv.p(x, y, C("wood", max(1, 2 + sun)))
            elif sx == 0:
                cv.p(x, y, C("wood", max(1, 2 + sun)))
            else:
                use_r = "cedar" if (course + (x // 6)) % 2 == 0 else "floorwood"
                tone = max(1, min(5, 3 + sun + (1 if ry == 1 else 0)))
                cv.p(x, y, C(use_r, tone))

    # Central 3/4 Grain-Hoist Gable Dormer (x=43..67, y=15..38, center 55)
    for y in range(15, 39):
        half_w = min(12, 1 + int((y - 15) * 0.72))
        gx0, gx1 = 55 - half_w, 55 + half_w
        for x in range(gx0, gx1 + 1):
            dist_e = half_w - abs(x - 55)
            if dist_e == 0 or y == 38:
                cv.p(x, y, C("wood", 0))
            elif dist_e <= 2 and y < 34:
                # Sloped timber bargeboards
                cv.p(x, y, C("cedar", 5 if x < 55 else 3))
            else:
                cv.p(x, y, C("cream", 5 if x < 55 else 4))
    # Hayloft shutter opening with golden straw visible & projecting hoist beam
    cv.rect(50, 25, 60, 37, C("wood", 0))
    cv.rect(51, 26, 59, 36, C("darkwood", 1))
    # Stacked golden grain straw inside loft
    cv.rect(52, 32, 58, 36, C("straw", 4))
    cv.hline(53, 57, 31, C("yellow", 5))
    cv.hline(51, 59, 36, C("wood", 3))
    # Projecting oak hoist beam & iron pulley hook at dormer apex
    cv.rect(54, 18, 56, 22, C("wood", 1))
    cv.vline(55, 19, 24, C("cha", 6))
    cv.vline(55, 23, 27, C("steel", 3))
    cv.p(56, 27, C("steel", 5))

    # ------------------------------------------------------------------
    # F. Right Flank: Overhead Wooden Flume & 3/4 Paddle Waterwheel (x=83..110, y=31..88)
    # ------------------------------------------------------------------
    # Mossy stone wheel-pit buttress & axle pier against right cottage wall (x=84..91, y=54..87)
    draw_mossy_stone_wall(cv, 84, 56, 90, 86, moss_bias_x=84, seed=91)

    # Overhead Wooden Water Flume / Launder (`물홈통`, x=80..104, y=31..39)
    # Timber support trestle diagonal struts
    cv.line(85, 48, 93, 39, C("wood", 1))
    cv.line(86, 48, 94, 39, C("wood", 3))
    cv.line(98, 44, 98, 39, C("wood", 2))
    # Wooden trough with visible bright turquoise water channel on top (3/4 view!)
    cv.rect(81, 32, 103, 39, C("wood", 0))
    cv.hline(82, 102, 33, C("cedar", 5))
    # Flowing turquoise stream inside open top of 3/4 wooden flume (y=34..35)
    for fx in range(82, 103):
        cv.p(fx, 34, C("white", 6) if fx % 4 == 0 else C("glass", 6))
        cv.p(fx, 35, C("glass", 5 if fx % 3 != 0 else 4))
    # Wooden side plank of flume with mossy damp bottom
    cv.hline(82, 102, 36, C("wood", 4))
    cv.hline(82, 102, 37, C("wood", 3))
    cv.hline(82, 102, 38, C("moss", 2) if True else C("wood", 2))
    for fx in range(83, 102, 3):
        cv.p(fx, 38, C("wood", 2))

    # 3/4 Wooden Paddle Waterwheel (`x=86..108, y=40..86`)
    # Far rim centered at (100.5, 63.5), Near rim centered at (93.5, 64.0), rx=7.5, ry=21.0
    far_cx, far_cy = 100.5, 63.5
    near_cx, near_cy = 93.5, 64.0
    rx_w, ry_w = 7.2, 20.5

    # 1) Far wooden rim & solid shadowed inner wooden drum (zero transparent gaps inside wheel!)
    for y in range(42, 86):
        for x in range(86, 109):
            df = math.hypot((x - far_cx) / rx_w, (y - far_cy) / ry_w)
            dn = math.hypot((x - near_cx) / rx_w, (y - near_cy) / ry_w)
            if dn <= 0.98:
                # Shadowed oak drum backing behind the spokes
                plank_band = (y - 42) % 4
                cv.p(x, y, C("darkwood", 2 if (plank_band in (1, 2) and y < 68) else 1))
            if df <= 1.04 and x >= near_cx - 1:
                if df >= 0.84:
                    cv.p(x, y, C("wood", 0 if df >= 0.96 else 2))
                elif dn > 0.88:
                    cv.p(x, y, C("darkwood", 2))

    # 2) 10 Wide 3/4 Horizontal Wooden Paddles connecting Near Rim -> Far Rim
    for i in range(10):
        ang = (i / 10.0) * math.tau + 0.18
        nx = int(round(near_cx + math.cos(ang) * (rx_w - 0.6)))
        ny = int(round(near_cy + math.sin(ang) * (ry_w - 0.8)))
        fx = int(round(far_cx + math.cos(ang) * (rx_w - 0.6)))
        fy = int(round(far_cy + math.sin(ang) * (ry_w - 0.8)))
        # Draw paddle board plank across 3/4 width
        is_lit = math.sin(ang) < 0.15
        is_wet = math.cos(ang) > 0.15
        cv.line(nx, ny - 1, fx, fy - 1, C("wood", 0))
        cv.line(nx, ny, fx, fy, C("cedar", 5 if is_lit else 3))
        cv.line(nx, ny + 1, fx, fy + 1, C("moss", 3) if (not is_lit and i % 2 == 0) else C("wood", 3 if is_lit else 2))
        if is_wet:
            # Glistening water film & foam on descending outer paddles
            cv.p(fx - 1, fy, C("glass", 6))
            cv.p(fx, fy, C("white", 6))

    # 3) Near 3/4 Elliptical Oak Rim & 8 Radial Spokes + Iron-Bound Hub
    for i in range(8):
        ang = (i / 8.0) * math.tau + 0.35
        sx = int(round(near_cx + math.cos(ang) * (rx_w - 1.2)))
        sy = int(round(near_cy + math.sin(ang) * (ry_w - 1.6)))
        cv.line(int(near_cx), int(near_cy), sx, sy, C("wood", 3 if sy < 64 else 2))

    for y in range(42, 87):
        for x in range(85, 103):
            dn = math.hypot((x - near_cx) / rx_w, (y - near_cy) / ry_w)
            if 0.78 <= dn <= 1.05:
                if dn >= 0.96 or dn <= 0.82:
                    cv.p(x, y, C("wood", 0))
                else:
                    cv.p(x, y, C("cha", 6 if (y < 62 and x < 95) else 4))

    # Heavy Iron & Oak Axle Hub (center 93.5, 64.0)
    cv.rect(87, 62, 95, 66, C("wood", 0))
    cv.rect(88, 63, 94, 65, C("steel", 3))
    cv.rect(92, 62, 95, 66, C("steel", 1))
    cv.rect(93, 63, 94, 65, C("yellow", 4))

    # 4) Cascading Waterfall Arc from Flume Spout over Right Wheel Flank into Pool
    for wy in range(35, 88):
        t_fall = (wy - 35) / 52.0
        wx_c = int(round(101 + math.sin(t_fall * 2.4) * 4.5 + t_fall * 2.5))
        if wy < 44:
            cv.p(wx_c - 1, wy, C("glass", 5))
            cv.p(wx_c, wy, C("white", 6) if wy % 3 != 0 else C("glass", 6))
            cv.p(wx_c + 1, wy, C("teal", 4))
        else:
            if wy % 2 == 0:
                cv.p(wx_c, wy, C("white", 6) if wy % 4 == 0 else C("glass", 6))
            cv.p(wx_c + 1, wy, C("glass", 5 if wy % 3 == 0 else 4))
            if wy >= 78:
                # Frothy whitewater splash droplets at wheel base
                cv.p(wx_c - 2, wy, C("white", 6))
                cv.p(wx_c + 2, wy, C("glass", 6))
    for sx, sy in ((96, 86), (98, 85), (100, 87), (104, 86), (106, 85)):
        cv.p(sx, sy, C("white", 6))

    return cv


# ==============================================================================
# 2. Honey Apiary Shed — `fm-f18-bld-honey-apiary-shed.png` (5x5 = 80x80px)
# ==============================================================================
def build_honey_apiary_shed() -> Canvas:
    """5x5 tiles (80x80px): Warm golden cedar shingle cottage with a honey-jar
    window display shelf & blooming flower boxes, foreground painted beehive,
    and Mode-1 Hexagonal Honeycomb + Honeybee Pictogram signboard at `signSlot`
    (dx=1, dy=2, w=3, h=1 -> x=16..63, y=32..47).
    """
    cv = Canvas(80, 80)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow, Stone Plinth & Porch Stoop (y=69..79)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 73, 76, 78)
    draw_ground_shadow(cv, 28, 75, 51, 79)

    # Warm dressed stone cottage plinth (x=7..72, y=68..73)
    draw_mossy_stone_wall(cv, 7, 68, 72, 73, moss_bias_x=66, seed=17)

    # ------------------------------------------------------------------
    # B. Warm Golden-Cedar & Cream Half-Timber Cottage Wall (x=7..72, y=31..68)
    # ------------------------------------------------------------------
    cv.rect(7, 31, 72, 68, C("wood", 0))
    for y in range(32, 68):
        plank_row = (y - 32) % 3
        for x in range(8, 72):
            sun = 1 if (x < 42 and y < 56) else 0
            if plank_row == 0:
                cv.p(x, y, C("cedar", 3 + sun))
            else:
                rname = "cedar" if ((y // 3 + x // 9) % 2 == 0) else "floorwood"
                cv.p(x, y, C(rname, min(len(R[rname]) - 1, 4 + sun - (1 if x > 62 else 0))))

    # Warm honey-oak corner posts & door framing posts
    for px0 in (7, 30, 48, 70):
        cv.rect(px0, 31, px0 + 2, 68, C("wood", 1))
        cv.vline(px0 + 1, 32, 67, C("cha", 5 if px0 < 50 else 4))

    # ------------------------------------------------------------------
    # C. Mode-1 Pictogram Fascia Signboard (`signSlot`: x=16..63, y=32..47)
    #    Emblem: Golden Hexagonal Honeycomb + Striped Honeybee (ZERO text!)
    # ------------------------------------------------------------------
    # Outer dark oak & golden-brass beveled frame (exact 48x16px slot: x=16..63, y=32..47)
    cv.rect(16, 32, 63, 47, C("wood", 0))
    cv.rect(17, 33, 62, 46, C("cha", 6))
    cv.hline(17, 62, 33, C("yellow", 5))
    cv.hline(17, 62, 46, C("cha", 3))
    # Recessed deep espresso plate (x=19..60, y=34..45)
    cv.rect(19, 34, 60, 45, C("darkwood", 1))
    for sy in range(35, 45):
        for sx in range(20, 60):
            if (sx + sy) % 4 == 0:
                cv.p(sx, sy, C("darkwood", 2))
    # Corner brass studs
    for rx, ry in ((18, 34), (61, 34), (18, 45), (61, 45)):
        cv.p(rx, ry, C("yellow", 5))

    # Helper to draw a crisp 7x6 pixel hexagonal honeycomb cell
    def draw_hex_cell(hcx: int, hcy: int, rim_c: Color, fill_hi: Color, fill_lo: Color) -> None:
        # Rows dy = -3..+2
        spans = [(-3, -1, 1), (-2, -3, 3), (-1, -3, 3), (0, -3, 3), (1, -3, 3), (2, -1, 1)]
        for dy, dx0, dx1 in spans:
            py = hcy + dy
            for dx in range(dx0, dx1 + 1):
                px = hcx + dx
                is_edge = dy in (-3, 2) or dx in (dx0, dx1) or (dy in (-2, 1) and abs(dx) >= 2)
                if is_edge:
                    cv.p(px, py, rim_c)
                else:
                    cv.p(px, py, fill_hi if (dx <= 0 and dy <= 0) else fill_lo)

    # Pictogram 1 (Left, x=22..39, y=34..45): 3 Interlocking Golden Honeycomb Cells + Honey Drip
    draw_hex_cell(27, 38, C("yellow", 5), C("cha", 6), C("orange", 4))
    draw_hex_cell(33, 38, C("yellow", 5), C("yellow", 4), C("cha", 5))
    draw_hex_cell(30, 42, C("yellow", 4), C("cha", 6), C("cha", 5))
    # Glossy white highlight dot & golden dripping honey bead
    cv.p(26, 37, C("white", 6))
    cv.p(32, 37, C("white", 6))
    cv.p(35, 43, C("yellow", 5))
    cv.p(35, 44, C("cha", 6))

    # Pictogram 2 (Right, x=43..57, y=35..44): Plump Striped Honeybee + Sky-White Wings
    # Translucent uplifted pair of wings (y=35..38)
    for wx, wy, wc in (
        (48, 35, C("white", 6)), (49, 35, C("coolwhite", 5)),
        (47, 36, C("white", 6)), (48, 36, C("glass", 6)), (49, 36, C("coolwhite", 4)),
        (48, 37, C("glass", 6)), (49, 37, C("coolwhite", 5)),
        (51, 35, C("white", 6)), (52, 35, C("coolwhite", 5)),
        (51, 36, C("glass", 6)), (52, 36, C("white", 6)), (53, 36, C("coolwhite", 4)),
        (51, 37, C("coolwhite", 5)), (52, 37, C("glass", 6)),
    ):
        cv.p(wx, wy, wc)
    # Plump striped bee body facing left (x=45..55, y=38..43)
    for by in range(38, 44):
        for bx in range(45, 56):
            d_bee = math.hypot((bx - 50.0) / 5.0, (by - 40.5) / 2.8)
            if d_bee <= 1.0:
                if bx <= 46:
                    # Bee head
                    cv.p(bx, by, C("darkwood", 0))
                elif bx in (49, 52, 54):
                    # Espresso stripes
                    cv.p(bx, by, C("darkwood", 0))
                else:
                    # Bright golden fuzz bands
                    cv.p(bx, by, C("yellow", 5 if by <= 40 else 4))
    # Cute antennae, bright eye glint & tiny stinger tip
    cv.p(46, 39, C("white", 6))
    cv.p(44, 38, C("cha", 6))
    cv.p(45, 37, C("cha", 6))
    cv.p(56, 41, C("cha", 5))

    # ------------------------------------------------------------------
    # D. Centered Dutch Split Door, Honey-Jar Shelf Window & Flower Boxes
    # ------------------------------------------------------------------
    # Centered Dutch Split Cottage Door (x=33..46, y=49..72)
    cv.rect(32, 49, 47, 72, C("wood", 0))
    for y in range(50, 72):
        for x in range(33, 47):
            if y == 61:
                # Dutch split-door horizontal ledge
                cv.p(x, y, C("wood", 0))
            elif x in (33, 46) or y in (50, 62):
                cv.p(x, y, C("cha", 5 if y in (50, 62) else 3))
            else:
                cv.p(x, y, C("cha", 4 if (x - 33) % 3 != 0 else 3))
    # Hexagonal glowing amber window inside upper Dutch door leaf (center 39.5, 55.5)
    draw_hex_cell(39, 56, C("wood", 1), C("yellow", 5), C("orange", 5))
    cv.p(38, 55, C("white", 6))
    # Brass door latch & wrought-iron strap hinges
    cv.p(44, 63, C("yellow", 5))
    cv.hline(33, 36, 53, C("steel", 2))
    cv.hline(33, 36, 66, C("steel", 2))

    # Centered stone porch stoop (x=29..50, y=72..77)
    for si, (sx0, sx1, sy) in enumerate([(31, 48, 72), (29, 50, 74), (28, 51, 76)]):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("stone", 5 - si))

    # Left Showcase Window with Honey-Jar Display Shelf (`꿀병 선반`, x=9..28, y=49..64)
    cv.rect(10, 49, 28, 60, C("wood", 0))
    for wy in range(50, 60):
        for wx in range(11, 28):
            if wx == 19:
                cv.p(wx, wy, C("wood", 1))
            else:
                cv.p(wx, wy, C("darkwood", 2) if wy < 54 else C("cha", 2))
    cv.p(13, 51, C("glass", 5))
    cv.p(21, 51, C("glass", 5))

    # Projecting Cedar Honey-Jar Counter Shelf (x=9..29, y=60..63)
    cv.rect(9, 60, 29, 63, C("wood", 0))
    cv.hline(10, 28, 61, C("cedar", 6))
    cv.hline(10, 28, 62, C("cha", 4))
    # 3 Gleaming Golden Honey Jars sitting on the window shelf (x=11..15, 17..21, 23..27)
    jar_caps = [C("pink", 5), C("cream", 6), C("yellow", 5)]
    for j_idx, jx0 in enumerate((11, 17, 23)):
        # Rounded cloth jar lid + dark outline & twine tie
        cv.hline(jx0 + 1, jx0 + 3, 53, C("wood", 0))
        cv.hline(jx0 + 1, jx0 + 3, 54, jar_caps[j_idx])
        cv.hline(jx0, jx0 + 4, 55, C("cha", 4))
        # Glossy golden honey jar body (y=56..60)
        for jy in range(56, 61):
            for jx in range(jx0, jx0 + 5):
                if jx in (jx0, jx0 + 4):
                    cv.p(jx, jy, C("wood", 0))
                elif jx == jx0 + 1 and jy in (56, 57):
                    cv.p(jx, jy, C("white", 6))
                elif jy <= 58:
                    cv.p(jx, jy, C("yellow", 5))
                else:
                    cv.p(jx, jy, C("orange", 5 if jx == jx0 + 1 else 4))

    # Left Under-Shelf Flower Box (x=10..28, y=65..71)
    cv.rect(10, 66, 28, 71, C("wood", 0))
    cv.rect(11, 67, 27, 70, C("cedar", 4))
    for fx in range(10, 29):
        cv.p(fx, 65, C("foliage", 4 if fx % 2 == 0 else 5))
        cv.p(fx, 66, C("foliage", 3 if fx % 3 == 0 else 4))
    for fx, fy, fc in (
        (12, 64, C("pink", 5)), (15, 65, C("yellow", 5)), (18, 64, C("orange", 5)),
        (21, 65, C("pink", 4)), (24, 64, C("yellow", 5)), (26, 65, C("red", 4)),
    ):
        cv.p(fx, fy, fc)

    # Right Sunlit Cottage Window + Overflowing Flower Box (x=51..68, y=49..66)
    cv.rect(52, 49, 67, 60, C("wood", 0))
    for wy in range(50, 60):
        for wx in range(53, 67):
            if wx in (59, 60) or wy == 54:
                cv.p(wx, wy, C("wood", 1))
            else:
                cv.p(wx, wy, C("yellow", 5 if (wx < 60 and wy < 56) else 4))
    cv.p(54, 51, C("white", 6))
    # Right Flower Box (x=51..68, y=61..66)
    cv.rect(51, 61, 68, 66, C("wood", 0))
    cv.rect(52, 62, 67, 65, C("cedar", 4))
    for fx in range(51, 69):
        cv.p(fx, 60, C("foliage", 5 if fx % 2 == 0 else 4))
        cv.p(fx, 61, C("green", 3))
    for fx, fy, fc in (
        (53, 59, C("yellow", 5)), (56, 60, C("pink", 5)), (59, 59, C("blue", 5)),
        (62, 60, C("yellow", 5)), (65, 59, C("pink", 4)), (67, 60, C("orange", 5)),
    ):
        cv.p(fx, fy, fc)

    # Foreground Right: Painted Wooden Langstroth Beehive (`벌통`, x=59..74, y=64..76)
    # Pitched golden-cedar hive roof cap (x=58..74, y=63..66)
    cv.rect(59, 63, 73, 64, C("wood", 0))
    cv.hline(60, 72, 64, C("yellow", 5))
    cv.rect(58, 65, 74, 67, C("wood", 0))
    cv.hline(59, 73, 66, C("cha", 6))
    # Stacked cream & honey-painted hive supers (x=60..72, y=67..75)
    cv.rect(60, 67, 72, 75, C("wood", 0))
    cv.rect(61, 68, 71, 70, C("cream", 6))
    cv.hline(61, 71, 71, C("wood", 1))
    cv.rect(61, 72, 71, 74, C("yellow", 4))
    # Dark bee entrance slot on lower hive box (clean silhouette, zero stray floating pixels)
    cv.hline(64, 68, 74, C("darkwood", 0))
    cv.hline(63, 69, 75, C("cha", 5))

    # ------------------------------------------------------------------
    # E. Warm Golden Cedar Shingle 3/4 Cottage Roof + Beehive Cupola (y=2..31)
    # ------------------------------------------------------------------
    cv.darken_rect(7, 31, 72, 32, steps=1)

    # Main 3/4 Golden Cedar Shingle Roof (y=10..31, x tapers from 13..66 to 3..76)
    for y in range(10, 32):
        t = (y - 10) / 21.0
        rx0 = int(round(13 - t * 10))
        rx1 = int(round(66 + t * 10))
        course = (y - 10) // 4
        ry = (y - 10) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (10, 31):
                cv.p(x, y, C("wood", 0))
                continue
            if y == 11:
                # Golden cedar ridge cresting
                cv.p(x, y, C("yellow", 5 if x % 3 != 0 else 4))
                continue
            if y == 30:
                # Warm amber eaves drip trim
                cv.p(x, y, C("cha", 6 if x < 46 else 5))
                continue
            sx = (x + stagger) % 6
            n = _hnoise(x // 5 + course, course, 67)
            sun = 1 if (x < 40 and y < 23) else (0 if x < 56 else -1)
            if ry == 3 and sx in (1, 2, 3, 4):
                # Scalloped golden shingle lip
                cv.p(x, y, C("cha", max(2, 4 + sun)))
            elif sx == 0:
                cv.p(x, y, C("cha", max(2, 3 + sun)))
            else:
                if sun > 0 and ry == 1 and n % 3 != 0:
                    cv.p(x, y, C("yellow", 5 if n % 2 == 0 else 4))
                else:
                    cv.p(x, y, C("cha", max(3, min(7, 5 + sun + (1 if ry == 1 else 0)))))

        # Warm diagonal hip rafters near left and right slopes
        hip_l = rx0 + 2 + int((21 - (y - 10)) * 0.22)
        hip_r = rx1 - 2 - int((21 - (y - 10)) * 0.22)
        if rx0 < hip_l < rx1 and 11 < y < 30:
            cv.p(hip_l, y, C("yellow", 5))
        if rx0 < hip_r < rx1 and 11 < y < 30:
            cv.p(hip_r, y, C("cha", 4))

    # Charming Hexagonal Beehive-Shaped Roof Cupola / Ridge Vent (x=33..46, y=2..13)
    for cy_i, (cx0, cx1) in enumerate(
        [(39, 40), (37, 42), (35, 44), (34, 45), (33, 46), (33, 46)]
    ):
        yy = 2 + cy_i
        for x in range(cx0, cx1 + 1):
            if x in (cx0, cx1) or cy_i == 0:
                cv.p(x, yy, C("cha", 1 if cy_i > 0 else 5))
            else:
                cv.p(x, yy, C("yellow", 5 if (x < 40 and cy_i % 2 == 1) else 4))
    cv.p(39, 2, C("yellow", 5))
    cv.p(40, 2, C("yellow", 4))
    # Louvered wooden cupola base (x=34..45, y=8..12)
    cv.rect(34, 8, 45, 12, C("wood", 0))
    for ly in range(9, 12):
        cv.hline(35, 44, ly, C("cedar", 5 if ly % 2 == 1 else 3))

    # Sunny wildflower & clover vine tuft tucked on left eaves corner
    for fx, fy, fc in (
        (6, 28, C("foliage", 4)), (7, 29, C("foliage", 5)), (8, 28, C("pink", 5)),
        (9, 29, C("foliage", 4)), (10, 29, C("yellow", 5)),
    ):
        cv.p(fx, fy, fc)

    return cv


# ==============================================================================
# 3. Flower Conservatory — `fm-f18-bld-flower-conservatory.png` (6x6 = 96x96px)
# ==============================================================================
def build_flower_conservatory() -> Canvas:
    """6x6 tiles (96x96px): Ornate Victorian wrought-iron & glass 3/4 barrel-vaulted
    conservatory clearly showing colorful blooming flowerbeds inside both the upper
    glass dome and lower showcase gallery bays, rose-brick knee-wall, and Mode-1
    Pink Tulip + Golden Sun-Drop Pictogram signboard at `signSlot`
    (dx=1, dy=3, w=4, h=1 -> x=16..79, y=48..63).
    """
    cv = Canvas(96, 96)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow, Brick Knee-Wall & Stone Steps (y=81..95)
    # ------------------------------------------------------------------
    draw_ground_shadow(cv, 4, 89, 91, 94)
    draw_ground_shadow(cv, 33, 91, 62, 95)

    # Rose-terracotta brick knee-wall base (x=6..89, y=81..90)
    cv.rect(6, 81, 89, 90, C("brick", 0))
    # Carved pale limestone sill coping along top of brick wall (y=81..82)
    cv.hline(7, 88, 81, C("coolwhite", 5))
    cv.hline(7, 88, 82, C("stone", 4))
    for y in range(83, 90):
        course = (y - 83) // 2
        ry = (y - 83) % 2
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(7, 89):
            if ry == 1 and (x + stagger) % 6 == 0:
                cv.p(x, y, C("brick", 1))
            elif ry == 0 and y > 83:
                cv.p(x, y, C("brick", 2))
            else:
                sun = 1 if x < 48 else 0
                cv.p(x, y, C("brick", min(5, 3 + sun + ((x + course) % 2))))

    # ------------------------------------------------------------------
    # B. Lower Glass Gallery Showcase Bays & Ornate Double Doors (x=6..89, y=64..80)
    # ------------------------------------------------------------------
    # Outer wrought-iron pilasters & frame (x=6..89, y=64..80)
    cv.rect(6, 64, 89, 80, C("steel", 0))

    # Helper for Left (x=9..34) & Right (x=61..86) Glass Gallery Bays with Colorful Flowerbeds
    def draw_glass_flower_bay(bx0: int, bx1: int, side_seed: int) -> None:
        # Deep conservatory interior shadow backdrop
        cv.rect(bx0, 65, bx1, 80, C("glass", 0))
        # Hanging fern & blossom baskets near top of gallery (y=66..69)
        for hx in (bx0 + 4, bx0 + 13, bx0 + 21):
            cv.vline(hx, 65, 67, C("cha", 4))
            cv.hline(hx - 2, hx + 2, 67, C("foliage", 4))
            cv.hline(hx - 1, hx + 1, 68, C("foliage", 5))
            cv.p(hx - 1, 67, C("pink", 5) if (hx + side_seed) % 2 == 0 else C("yellow", 5))
            cv.p(hx + 1, 68, C("red", 4))

        # Tiered interior wooden flowerbed benches & colorful blooms (y=71..80)
        cv.hline(bx0, bx1, 76, C("floorwood", 3))
        cv.hline(bx0, bx1, 77, C("floorwood", 1))
        # Lush emerald foliage bed (y=72..75)
        for fy in range(72, 76):
            for fx in range(bx0, bx1 + 1):
                n = _hnoise(fx, fy, side_seed)
                cv.p(fx, fy, C("foliage", 5 if (fy <= 73 and n % 2 == 0) else (4 if n % 3 != 0 else 3)))
        # Vivid 2x2 blooming conservatory tulips, roses, daffodils & hydrangeas (y=69..74)
        bloom_palette = [
            (C("pink", 5), C("pink", 3)),
            (C("yellow", 5), C("cha", 6)),
            (C("red", 5), C("red", 3)),
            (C("orange", 5), C("orange", 3)),
            (C("pink", 5), C("pink", 4)),
            (C("blue", 5), C("blue", 3)),
        ]
        for b_i, fx in enumerate(range(bx0 + 1, bx1 - 1, 4)):
            b_hi, b_lo = bloom_palette[(b_i + side_seed) % len(bloom_palette)]
            by_top = 70 + ((b_i + side_seed) % 2)
            cv.p(fx, by_top, b_hi)
            cv.p(fx + 1, by_top, b_hi)
            cv.p(fx, by_top + 1, b_hi)
            cv.p(fx + 1, by_top + 1, b_lo)
            cv.p(fx, by_top + 2, C("green", 4))
        # Terracotta pots stored under the bench (y=78..80)
        for px in range(bx0 + 2, bx1 - 2, 6):
            cv.rect(px, 78, px + 2, 80, C("brick", 4))

        # Crisp diagonal sky-glass specular streaks across window panes
        for gx, gy in ((bx0 + 2, 68), (bx0 + 11, 68), (bx0 + 20, 68)):
            cv.line(gx, gy, gx + 3, gy - 3, C("glass", 6))
            cv.p(gx + 2, gy - 2, C("white", 6))

        # Wrought-iron vertical mullions & horizontal transom bar
        cv.hline(bx0, bx1, 71, C("steel", 3))
        for mx in (bx0 + 8, bx0 + 17):
            cv.vline(mx, 65, 80, C("steel", 1))
            cv.vline(mx + 1, 65, 80, C("steel", 5))

    draw_glass_flower_bay(9, 34, 11)
    draw_glass_flower_bay(61, 86, 29)

    # Outer wrought-iron pilasters with highlighted metallic flutes
    for px0 in (6, 35, 59, 87):
        cv.rect(px0, 64, px0 + 2, 80, C("steel", 0))
        cv.vline(px0 + 1, 64, 80, C("steel", 5 if px0 < 60 else 4))

    # Centered Ornate Wrought-Iron & Brass Double Conservatory Doors (x=37..58, y=64..89)
    cv.rect(37, 64, 58, 89, C("steel", 0))
    for y in range(65, 89):
        for x in range(38, 58):
            if x in (47, 48):
                cv.p(x, y, C("steel", 0))
            elif x in (38, 57) or y in (65, 80, 88):
                cv.p(x, y, C("coolwhite", 5 if x < 48 else 4))
            elif 66 <= y <= 79:
                # Upper glazed door windows showing emerald foliage & pink tulip inside
                if (x + y) == 109 or (x + y) == 118:
                    cv.p(x, y, C("glass", 6))
                elif y >= 74:
                    is_flw = (x in (42, 43, 52, 53)) and (y in (74, 75))
                    cv.p(x, y, C("pink", 5) if is_flw else C("foliage", 4 if y == 74 else 3))
                else:
                    cv.p(x, y, C("glass", 2 if y < 70 else 1))
            else:
                # Molded lower conservatory door panels (y=81..87)
                in_box = (x in range(40, 46) or x in range(50, 56)) and (82 <= y <= 86)
                cv.p(x, y, C("coolwhite", 4 if in_box else 5))
    # Brass door handles
    cv.vline(45, 79, 81, C("yellow", 5))
    cv.vline(50, 79, 81, C("yellow", 5))

    # Centered Carved Limestone Entrance Steps (x=34..61, y=89..94)
    for si, (sx0, sx1, sy) in enumerate([(36, 59, 89), (34, 61, 91), (33, 62, 93)]):
        cv.rect(sx0, sy, sx1, sy + 1, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy, C("coolwhite", 5 - si))

    # Foreground Garden Planters & Teal Watering Can at Base (y=83..92)
    # Left 2 terracotta flowerpots (x=10..15 & x=18..23)
    for px0, flw_c in ((10, C("pink", 5)), (18, C("yellow", 5))):
        cv.rect(px0, 88, px0 + 4, 91, C("brick", 0))
        cv.rect(px0 + 1, 88, px0 + 3, 90, C("brick", 4))
        cv.hline(px0, px0 + 4, 87, C("foliage", 4))
        cv.p(px0 + 1, 86, flw_c)
        cv.p(px0 + 3, 86, flw_c)
        cv.p(px0 + 2, 85, C("foliage", 5))
    # Right teal metal watering can (x=71..77, y=86..91) + crimson rose planter (x=80..85)
    cv.rect(72, 87, 76, 91, C("teal", 0))
    cv.rect(73, 88, 75, 90, C("teal", 4))
    cv.p(73, 88, C("teal", 5))
    cv.line(71, 89, 69, 87, C("teal", 4))  # Spout
    cv.p(76, 86, C("teal", 3))              # Handle
    cv.rect(80, 88, 85, 91, C("stone", 0))
    cv.rect(81, 88, 84, 90, C("coolwhite", 5))
    cv.hline(80, 85, 87, C("foliage", 4))
    cv.p(81, 86, C("red", 4))
    cv.p(84, 86, C("pink", 5))

    # ------------------------------------------------------------------
    # C. Cornice Spandrels & Mode-1 Pictogram Signboard (`signSlot`: x=16..79, y=48..63)
    #    Emblem: Pink Tulip Blossom + Golden Sun-Drop (ZERO text/letters!)
    # ------------------------------------------------------------------
    # Flanking wrought-iron & glass cornice spandrels (x=6..15 & x=80..89, y=48..63)
    for sx0, sx1 in ((6, 15), (80, 89)):
        cv.rect(sx0, 48, sx1, 63, C("steel", 0))
        for y in range(49, 63):
            for x in range(sx0 + 1, sx1):
                if y in (49, 62):
                    cv.p(x, y, C("steel", 4))
                elif (x + y) % 7 == 0:
                    cv.p(x, y, C("glass", 6))
                elif y >= 57:
                    cv.p(x, y, C("foliage", 3 if (x + y) % 2 == 0 else 4))
                else:
                    cv.p(x, y, C("glass", 3 if y < 54 else 2))

    # Ornate Wrought-Iron & Brass Fascia Signboard (exact 64x16px slot: x=16..79, y=48..63)
    cv.rect(16, 48, 79, 63, C("steel", 0))
    cv.rect(17, 49, 78, 62, C("cha", 5))
    cv.hline(17, 78, 49, C("yellow", 4))
    cv.hline(17, 78, 62, C("cha", 3))
    # Deep botanical teal-navy enamel recessed plate (x=19..76, y=50..61)
    cv.rect(19, 50, 76, 61, C("teal", 0))
    for sy in range(51, 61):
        for sx in range(20, 76):
            cv.p(sx, sy, C("glass", 0) if (sx + sy) % 3 == 0 else C("teal", 0))

    # Symmetrical brass filigree scroll flourishes at far left (x=21..27) & far right (x=68..74)
    for fx, fy in (
        (21, 55), (22, 54), (23, 54), (24, 55), (23, 56), (22, 57), (24, 57), (25, 56),
        (74, 55), (73, 54), (72, 54), (71, 55), (72, 56), (73, 57), (71, 57), (70, 56),
    ):
        cv.p(fx, fy, C("cha", 6 if fy <= 55 else 5))
    for rx, ry in ((18, 50), (77, 50), (18, 61), (77, 61)):
        cv.p(rx, ry, C("yellow", 5))

    # Pictogram 1 (Left-Center, x=33..45, y=51..61): Blooming Pink Tulip Emblem
    # Emerald stem & symmetrical cradle leaves (y=57..61)
    cv.vline(39, 57, 61, C("green", 4))
    for lx, ly, lc in (
        (35, 58, C("foliage", 5)), (36, 58, C("green", 5)), (36, 59, C("green", 4)),
        (37, 59, C("green", 4)), (37, 60, C("foliage", 4)), (38, 60, C("green", 3)),
        (43, 58, C("foliage", 5)), (42, 58, C("green", 5)), (42, 59, C("green", 4)),
        (41, 59, C("green", 4)), (41, 60, C("foliage", 4)), (40, 60, C("green", 3)),
    ):
        cv.p(lx, ly, lc)
    # Sculpted 3-petal cupped Pink Tulip Blossom (x=35..43, y=51..57)
    tulip_rows = [
        (51, [(36, C("pink", 5)), (39, C("white", 6)), (42, C("pink", 4))]),
        (52, [(35, C("pink", 5)), (36, C("pink", 5)), (38, C("pink", 5)), (39, C("pink", 5)), (40, C("pink", 4)), (42, C("pink", 4)), (43, C("pink", 3))]),
        (53, [(35, C("white", 6))] + [(x, C("pink", 5 if x <= 38 else (4 if x <= 41 else 3))) for x in range(36, 44)]),
        (54, [(x, C("pink", 5 if x <= 38 else 4)) for x in range(35, 44)]),
        (55, [(x, C("pink", 4 if x <= 39 else 3)) for x in range(36, 43)]),
        (56, [(x, C("pink", 3)) for x in range(37, 42)]),
    ]
    for ty, pts in tulip_rows:
        for tx, tc in pts:
            cv.p(tx, ty, tc)

    # Small golden dot divider at center (x=47..48, y=55..56)
    cv.p(47, 55, C("yellow", 4))
    cv.p(48, 56, C("cha", 5))

    # Pictogram 2 (Right-Center, x=51..64, y=50..61): Radiant Golden Sun-Drop Emblem
    # Sculpted golden sun-droplet (pointed apex at y=51, round luminous belly at y=56..59)
    drop_cx = 57.0
    for dy_i, half_w in enumerate([0.4, 1.0, 1.7, 2.5, 3.2, 3.6, 3.6, 3.0, 1.8]):
        py = 51 + dy_i
        for px in range(53, 62):
            dx = px - drop_cx
            if abs(dx) <= half_w:
                if px <= 56 and 54 <= py <= 56 and abs(dx) >= 0.8:
                    cv.p(px, py, C("white", 6))
                elif py <= 55 or px <= 57:
                    cv.p(px, py, C("yellow", 5))
                elif py <= 57:
                    cv.p(px, py, C("yellow", 4))
                else:
                    cv.p(px, py, C("orange", 5 if px <= 57 else 4))
    # Crisp radiating sun-rays surrounding the sun-drop (zero letters!)
    for rx, ry in (
        (57, 49),
        (52, 52), (62, 52),
        (50, 56), (51, 56), (63, 56), (64, 56),
        (52, 60), (62, 60),
    ):
        if 50 <= ry <= 61:
            cv.p(rx, ry, C("yellow", 5 if ry <= 56 else 4))

    # ------------------------------------------------------------------
    # D. Ornate Wrought-Iron & Glass 3/4 Barrel-Vaulted Roof (y=2..47)
    # ------------------------------------------------------------------
    # Main Curved 3/4 Barrel-Vaulted Glass Roof (y=15..47, x curves 15..80 -> 5..90)
    rib_fracs = [0.0, 0.16, 0.33, 0.50, 0.67, 0.84, 1.0]
    for y in range(15, 48):
        t = (y - 15) / 32.0
        # Smooth barrel-vault outward curve (convex arch profile in 3/4 view)
        curve = math.sin(t * (math.pi * 0.5))
        rx0 = int(round(15 - curve * 9))
        rx1 = int(round(80 + curve * 9))
        if y == 47:
            rx0, rx1 = 5, 90

        rib_xs = {int(round(rx0 + f * (rx1 - rx0))) for f in rib_fracs}
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1) or y in (15, 47):
                cv.p(x, y, C("steel", 0))
                continue
            if y == 46:
                # Ornate wrought-iron & pale-silver eaves cornice
                cv.p(x, y, C("ibushi", 6 if x % 3 != 0 else 4))
                continue
            if y in (25, 36):
                # Horizontal wrought-iron purlin bars
                cv.p(x, y, C("steel", 5 if y == 25 else 4))
                continue
            if x in rib_xs or (x - 1) in rib_xs:
                # Curved wrought-iron vault ribs (2px thick: dark contour + bright rib)
                cv.p(x, y, C("steel", 1 if x in rib_xs else 5))
                continue

            # Translucent Glass Vault Panes with Interior Botanical Canopy & Blooms!
            diag = (x + y) % 13
            n = _hnoise(x // 2, y // 2, 83)
            if diag == 0:
                cv.p(x, y, C("white", 6) if y < 30 else C("glass", 6))
            elif diag == 1:
                cv.p(x, y, C("glass", 5))
            elif y >= 31:
                # Lush colorful flowerbeds & botanical palms visible inside lower vault!
                if n % 13 == 0:
                    cv.p(x, y, C("pink", 5))
                elif n % 17 == 0:
                    cv.p(x, y, C("yellow", 5))
                elif n % 23 == 0:
                    cv.p(x, y, C("red", 4))
                elif n % 3 == 0:
                    cv.p(x, y, C("foliage", 4 if x < 50 else 3))
                else:
                    cv.p(x, y, C("teal", 3 if y < 39 else 2))
            elif y >= 22:
                # Mid-vault glass blending sky reflection & treetop greenery
                if n % 19 == 0:
                    cv.p(x, y, C("pink", 4))
                elif n % 4 == 0:
                    cv.p(x, y, C("teal", 4))
                else:
                    cv.p(x, y, C("glass", 4 if x < 52 else 3))
            else:
                # Upper sky-reflecting curved glass crown
                cv.p(x, y, C("glass", 5 if (x < 52 and n % 2 == 0) else 4))

    # Central Ornate Wrought-Iron & Stained-Glass Gable Pediment (x=34..61, y=27..46)
    for y in range(27, 47):
        half_w = min(14, 1 + int((y - 27) * 0.72))
        gx0, gx1 = int(47.5 - half_w), int(48.0 + half_w)
        for x in range(gx0, gx1 + 1):
            dist_e = min(x - gx0, gx1 - x)
            if dist_e == 0:
                cv.p(x, y, C("steel", 0))
            elif dist_e == 1:
                cv.p(x, y, C("ibushi", 6 if x < 48 else 5))
            elif dist_e == 2:
                cv.p(x, y, C("steel", 2))
            else:
                cv.p(x, y, C("glass", 5 if (x + y) % 6 == 0 else (3 if x < 48 else 2)))
    # Botanical Rose-Medallion Window centered in Pediment (center 47.5, 38.5, r=4.3)
    for y in range(34, 44):
        for x in range(43, 53):
            d = math.hypot(x - 47.5, y - 38.5)
            if d <= 4.4:
                if d >= 3.3:
                    cv.p(x, y, C("ibushi", 6 if y < 39 else 4))
                elif d <= 1.3:
                    cv.p(x, y, C("yellow", 5))
                else:
                    cv.p(x, y, C("pink", 5) if (x + y) % 2 == 0 else C("teal", 5))

    # Raised Upper Clerestory Glass Lantern Vault (x=22..73, y=7..15)
    for y in range(7, 16):
        t_u = (y - 7) / 8.0
        ux0 = int(round(26 - t_u * 4))
        ux1 = int(round(69 + t_u * 4))
        for x in range(ux0, ux1 + 1):
            if x in (ux0, ux1) or y == 7:
                cv.p(x, y, C("steel", 0))
            elif y == 8:
                cv.p(x, y, C("ibushi", 6))
            elif y == 15:
                cv.p(x, y, C("cha", 5))
            elif (x - ux0) % 9 == 0:
                cv.p(x, y, C("steel", 4))
            else:
                cv.p(x, y, C("white", 6) if (x + y) % 7 == 0 else C("glass", 5 if x < 50 else 4))

    # Delicate Wrought-Iron Cresting & Central Brass Botanical Finial along Top Ridge (y=2..7)
    for cx in range(27, 69, 4):
        cv.p(cx, 6, C("steel", 3))
        cv.p(cx + 1, 5, C("ibushi", 6))
        cv.p(cx + 2, 6, C("steel", 3))
    # Central Brass Finial Spire (x=47..48, y=2..7) & Pediment Finial (y=23..27)
    cv.vline(47, 3, 7, C("yellow", 5))
    cv.vline(48, 3, 7, C("cha", 5))
    cv.hline(46, 49, 5, C("yellow", 4))
    cv.p(47, 2, C("cha", 4))
    cv.p(48, 2, C("cha", 3))
    cv.vline(47, 24, 27, C("ibushi", 6))
    cv.p(47, 23, C("yellow", 5))

    return cv


METADATA_V04 = [
    {
        "id": "fm-f18-bld-riverside-millhouse",
        "name": "물레방아 제분소",
        "type": "building",
        "w": 7,
        "h": 6,
        "signSlot": {"dx": 2, "dy": 3, "w": 3, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "millhouse",
            "waterwheel",
            "grain",
            "flour",
            "cottage",
        ],
        "description": "이끼 낀 강돌과 목재 골조 벽, 우측 나무 수로에서 물보라가 쏟아지는 3/4 목조 물레방아와 물레방아·밀이삭 픽토그램 간판이 달린 제분소",
    },
    {
        "id": "fm-f18-bld-honey-apiary-shed",
        "name": "양봉 꿀 채밀 오두막",
        "type": "building",
        "w": 5,
        "h": 5,
        "signSlot": {"dx": 1, "dy": 2, "w": 3, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "apiary",
            "honey",
            "bee",
            "honeycomb",
            "cottage",
        ],
        "description": "따뜻한 황금빛 삼나무 싱글 지붕과 꿀병 진열 창문 선반, 꽃상자·벌통, 육각 벌집·꿀벌 픽토그램 현판을 갖춘 양봉 꿀 채밀 오두막",
    },
    {
        "id": "fm-f18-bld-flower-conservatory",
        "name": "유리 화훼 온실원",
        "type": "building",
        "w": 6,
        "h": 6,
        "signSlot": {"dx": 1, "dy": 3, "w": 4, "h": 1},
        "tags": [
            "farm-valley",
            "building",
            "conservatory",
            "greenhouse",
            "flower",
            "tulip",
            "glass",
        ],
        "description": "정교한 연철 리브와 곡면 유리 아치 지붕 너머 다채로운 실내 화단이 비치는 빅토리안 온실원과 분홍 튤립·태양 물방울 픽토그램 현판",
    },
]

BUILDERS = [
    ("fm-f18-bld-riverside-millhouse.png", build_riverside_millhouse, (112, 96)),
    ("fm-f18-bld-honey-apiary-shed.png", build_honey_apiary_shed, (80, 80)),
    ("fm-f18-bld-flower-conservatory.png", build_flower_conservatory, (96, 96)),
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
        help="Destination path for meta_v04.json",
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

    with tempfile.TemporaryDirectory(prefix="ogv2_v04_farm_bld_c_") as tmp_str:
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
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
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
        json.dumps(METADATA_V04, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[META] Wrote {len(METADATA_V04)} entries -> {meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
