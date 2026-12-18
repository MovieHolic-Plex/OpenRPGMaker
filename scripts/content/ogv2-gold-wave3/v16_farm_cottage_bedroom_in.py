#!/usr/bin/env python3
"""
Worker V16 — farm-valley 3/4 Cottage Bedroom, Study, Kitchen & Parlor Furniture (11 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-quilt-bed.png (turned posts, ruffled pillows, geometric patchwork quilt)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-braided-hearth-rug.png (oval braided yarn bands, end tassels, flat walkable profile)

Sprites authored (16px grid, ZERO text/letters):
  1. fm-f18-in-canopy-patchwork-bed (3x3 = 48x48 px, tall_furniture) — 패치워크 캐노피 시골 침대
  2. fm-f18-in-pine-wardrobe        (2x3 = 32x48 px, tall_furniture) — 소나무 조각 농가 옷장
  3. fm-f18-in-almanac-bookshelf    (3x3 = 48x48 px, tall_furniture) — 농사력·원예 서재 책장
  4. fm-f18-in-washstand-pitcher    (2x2 = 32x32 px, low_furniture)  — 도자기 물주전자 세면대
  5. fm-f18-in-grandfather-clock    (1x3 = 16x48 px, tall_furniture) — 농가 추시계 괘종시계
  6. fm-f18-in-sunflower-window     (2x2 = 32x32 px, wall_mounted)   — 해바라기 화분 격자 창문 (hang=True)
  7. fm-f18-in-cast-iron-cookstove  (3x2 = 48x32 px, low_furniture)  — 무쇠 장작 조리 스토브
  8. fm-f18-in-farmhouse-sink-pump  (3x2 = 48x32 px, low_furniture)  — 도자기 에이프런 싱크대·펌프
  9. fm-f18-in-pie-pantry-hutch     (2x3 = 32x48 px, tall_furniture) — 잼·파이 식료품 찬장
 10. fm-f18-in-floral-settee-sofa   (3x2 = 48x32 px, low_furniture)  — 꽃무늬 시골 거실 소파
 11. fm-f18-in-sunburst-oval-rug    (3x2 = 48x32 px, low_furniture)  — 해바라기 타원 직조 깔개 (place="ground")
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v16.json"


# =============================================================================
# Locked Palette Loader & Crisp 1x Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255 for wood grain, fabric weave & ceramic glints."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        lo_x, hi_x = (x0, x1) if x0 <= x1 else (x1, x0)
        lo_y, hi_y = (y0, y1) if y0 <= y1 else (y1, y0)
        for y in range(max(0, lo_y), min(self.h, hi_y + 1)):
            for x in range(max(0, lo_x), min(self.w, hi_x + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.put(x, y, col)


def draw_ground_shadow(c: PixelCanvas, x0: int, x1: int, y_base: int, pal: Palette) -> None:
    """Crisp opaque 2-tone grounding floor shadow matching fm-in-quilt-bed."""
    pav = pal["pavement"]
    c.hline(x0 + 1, x1 - 1, y_base, pav[0])
    c.hline(x0, x1, y_base + 1, pav[1])
    c.put(x0, y_base, pav[1])
    c.put(x1, y_base, pav[1])


def draw_turned_pine_post(
    c: PixelCanvas, x0: int, y0: int, y1: int, pal: Palette, with_finial: bool = True
) -> None:
    """4px-wide turned honey-pine spindle post with top acorn finial & ring beads."""
    cha = pal["cha"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    yel = pal["yellow"]

    if with_finial:
        # Turned round acorn finial (4x4 at y0..y0+3)
        c.hline(x0 + 1, x0 + 2, y0, dwood[0])
        c.put(x0, y0 + 1, dwood[0])
        c.put(x0 + 1, y0 + 1, yel[5])
        c.put(x0 + 2, y0 + 1, cha[6])
        c.put(x0 + 3, y0 + 1, dwood[0])
        c.put(x0, y0 + 2, dwood[0])
        c.put(x0 + 1, y0 + 2, cha[6])
        c.put(x0 + 2, y0 + 2, cha[4])
        c.put(x0 + 3, y0 + 2, dwood[0])
        c.hline(x0 + 1, x0 + 2, y0 + 3, dwood[1])
        start_y = y0 + 4
    else:
        start_y = y0

    for y in range(start_y, y1 + 1):
        ry = (y - start_y) % 5
        if ry == 0:
            # Turned collar ring notch
            c.put(x0, y, dwood[0])
            c.put(x0 + 1, y, cha[5])
            c.put(x0 + 2, y, wood[2])
            c.put(x0 + 3, y, dwood[0])
        elif ry == 1:
            # Bright sunlit upper bead
            c.put(x0, y, dwood[1])
            c.put(x0 + 1, y, cha[7])
            c.put(x0 + 2, y, cha[5])
            c.put(x0 + 3, y, dwood[0])
        else:
            c.put(x0, y, dwood[1])
            c.put(x0 + 1, y, cha[6])
            c.put(x0 + 2, y, cha[4])
            c.put(x0 + 3, y, dwood[0])


# =============================================================================
# 1. fm-f18-in-canopy-patchwork-bed (48x48, tall_furniture)
# =============================================================================


def build_canopy_patchwork_bed(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    cha = pal["cha"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    fwood = pal["floorwood"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    red = pal["red"]
    pink = pal["pink"]
    yel = pal["yellow"]
    org = pal["orange"]
    blue = pal["blue"]
    fol = pal["foliage"]
    moss = pal["moss"]

    # Ground shadow beneath bed base & four posts (y=45..46)
    draw_ground_shadow(c, 2, 45, 45, pal)

    # --- Back Canopy Posts (slightly inset x=6..8 & x=39..41 for 3/4 depth) ---
    for px in (6, 39):
        c.hline(px + 1, px + 2, 0, dwood[0])
        c.put(px, 1, dwood[0])
        c.put(px + 1, 1, cha[7])
        c.put(px + 2, 1, cha[5])
        c.put(px + 3, 1, dwood[0])
        for y in range(2, 20):
            c.put(px, y, dwood[0])
            c.put(px + 1, y, cha[5])
            c.put(px + 2, y, cha[3])
            c.put(px + 3, y, dwood[0])

    # --- 3/4 Canopy Tester Frame & Gathered Fabric Roof (y=1..10) ---
    # Rear upper rail (x=8..39, y=1..2)
    c.hline(8, 39, 1, dwood[0])
    c.hline(8, 39, 2, cha[6])
    # Sloped side canopy rails connecting rear posts (6,2)/(41,2) to front posts (4,6)/(43,6)
    c.line(6, 2, 4, 6, dwood[0])
    c.line(7, 2, 5, 6, cha[6])
    c.line(41, 2, 43, 6, dwood[0])
    c.line(40, 2, 42, 6, cha[5])

    # Taut pleated cream & rose-piped canopy roof top plane (y=3..6)
    for y in range(3, 7):
        inset = 7 - (y - 2)
        for x in range(inset, 48 - inset):
            pleat = (x - inset) % 4
            if y == 3:
                col = cream[4] if pleat == 0 else cream[5]
            elif pleat == 0:
                col = pink[4] if y == 5 else cream[4]
            elif pleat == 2:
                col = white[6]
            else:
                col = cream[6]
            c.put(x, y, col)

    # Front canopy honey-pine cornice rail (x=6..41, y=6..7)
    c.hline(6, 41, 6, dwood[1])
    c.hline(6, 41, 7, cha[6])
    c.hline(7, 40, 6, cha[7])

    # --- Carved Honey-Pine Arched Headboard (x=9..38, y=10..18) ---
    for y in range(10, 19):
        for x in range(9, 39):
            arch_h = 10 + max(0, (abs(x - 23) - 6) // 4)
            if y < arch_h:
                continue
            if y == arch_h:
                c.put(x, y, dwood[0])
            elif y == arch_h + 1:
                c.put(x, y, cha[6])
            else:
                # Vertical tongue-and-groove pine slats
                slat = (x - 9) % 4
                c.put(x, y, wood[2] if slat == 0 else (cha[5] if slat == 1 else cha[4]))
    # Carved rose-heart medallion in center of headboard (x=22..25, y=12..14)
    c.put(22, 12, red[3])
    c.put(25, 12, red[3])
    c.hline(22, 25, 13, red[4])
    c.hline(23, 24, 14, red[2])

    # --- Scalloped Cream Lace Valance Hanging from Front Canopy Rail (x=7..40, y=8..12) ---
    for x in range(7, 41):
        phase = (x - 7) % 4
        c.put(x, 8, cream[5] if phase != 0 else cwhite[3])
        c.put(x, 9, white[6] if phase in (1, 2) else cream[4])
        # Delicate openwork eyelet dot at y=9..10
        if phase in (1, 2):
            c.put(x, 10, cwhite[3] if phase == 1 else white[6])
            c.put(x, 11, white[6])
            c.put(x, 12, cwhite[2])
        elif phase == 3:
            c.put(x, 10, white[6])
            c.put(x, 11, cwhite[3])
        else:
            c.put(x, 10, cwhite[2])

    # Tied-back lace side drapes behind front posts (x=7..10 & x=37..40, y=11..21)
    for side_x0, side_x1, tie_x in ((7, 10, 8), (37, 40, 39)):
        for y in range(11, 22):
            w0 = side_x0
            w1 = side_x1 - (1 if y >= 15 else 0)
            for x in range(w0, w1 + 1):
                col = white[6] if (x + y) % 2 == 0 else cwhite[4]
                if x == w1 and side_x0 == 7:
                    col = cwhite[2]
                elif x == w0 and side_x0 == 37:
                    col = cwhite[2]
                c.put(x, y, col)
        # Rose ribbon tieback bow at y=16..17
        c.hline(side_x0, side_x1 - 1, 16, red[3])
        c.put(tie_x, 16, pink[4])
        c.put(tie_x, 17, red[2])

    # --- Two Plump Ruffled Feather Pillows (y=15..21) ---
    for px0, px1, emb_dir in ((10, 22, 1), (25, 37, -1)):
        c.fill_rect(px0 + 1, 16, px1 - 1, 20, white[6])
        c.hline(px0 + 1, px1 - 1, 15, cwhite[3])
        c.hline(px0 + 1, px1 - 1, 21, cwhite[2])
        c.vline(px0, 16, 20, cwhite[3])
        c.vline(px1, 16, 20, cwhite[2])
        # Ruffled lace edge scallops
        for x in range(px0 + 1, px1):
            if (x - px0) % 2 == 0:
                c.put(x, 15, white[6])
                c.put(x, 20, cwhite[4])
            else:
                c.put(x, 20, cwhite[3])
        # Soft pillow plump shading + tiny embroidered rosebud & leaf sprig
        c.hline(px0 + 2, px1 - 2, 19, cwhite[5])
        ex = (px0 + px1) // 2 - emb_dir
        c.put(ex, 17, red[3])
        c.put(ex + emb_dir, 17, fol[4])
        c.put(ex, 18, pink[4])

    # --- Folded Crisp Linen Top Sheet Turn-back (x=7..40, y=22..23) ---
    c.hline(7, 40, 22, white[6])
    c.hline(7, 40, 23, cream[5])
    for x in range(8, 40, 2):
        c.put(x, 22, red[3] if (x // 2) % 2 == 0 else fol[4])
    c.hline(7, 40, 24, red[3])  # Crimson quilt binding trim

    # --- Star-Pattern Patchwork Quilt Top Plane & Side Drop (x=6..41, y=25..36) ---
    # Base quilted ivory mat
    for y in range(25, 37):
        for x in range(7, 41):
            stitch = (x + y) % 2 == 0
            c.put(x, y, white[6] if stitch else cream[5])

    # Central 8-Point Harvest Star Medallion centered at (23.5, 30.5)
    cx_q, cy_q = 23.5, 30.5
    for y in range(25, 37):
        for x in range(15, 33):
            dx = abs(x - cx_q)
            dy = abs(y - cy_q)
            md = dx + dy
            mx = max(dx, dy)
            if mx <= 1.6:
                # Golden-white star heart
                c.put(x, y, yel[5] if md <= 1.2 else cha[6])
            elif md <= 4.2:
                # Inner 4 diamond points (rose & harvest gold alternating)
                if dx > dy:
                    c.put(x, y, red[4] if x < cx_q else red[3])
                else:
                    c.put(x, y, yel[5] if y < cy_q else org[4])
            elif mx <= 4.6 and abs(dx - dy) <= 1.6:
                # Diagonal 4 corner star points (country blue & sage green)
                if (x < cx_q) == (y < cy_q):
                    c.put(x, y, blue[4] if y < cy_q else blue[3])
                else:
                    c.put(x, y, fol[5] if y < cy_q else fol[4])
            elif md <= 6.2 and (dx <= 1.6 or dy <= 1.6):
                # Cardinal star tips extending outward
                c.put(x, y, cha[7] if (dx <= 0.6 or dy <= 0.6) else org[4])

    # Flanking Nine-Patch / Flying-Geese Country Blocks on Left (x=8..14) & Right (x=33..39)
    patch_cols = [red[3], fol[4], yel[4], blue[3], org[4], pink[3]]
    for bx0 in (8, 33):
        for gy in range(3):
            for gx in range(3):
                if (gx + gy) % 2 == 0:
                    pcol = patch_cols[(gx + gy * 2 + (0 if bx0 == 8 else 1)) % len(patch_cols)]
                    py0 = 26 + gy * 3
                    px0 = bx0 + gx * 2
                    c.fill_rect(px0, py0, px0 + 1, py0 + 2, pcol)
                    c.put(px0, py0, yel[5] if pcol == org[4] else (pink[4] if pcol == red[3] else pcol))

    # Quilt side overhang border visible beside mattress (x=6 & x=41, y=24..36)
    for y in range(24, 37):
        stripe = ((y - 24) // 3) % 3
        lcol = red[3] if stripe == 0 else (fol[4] if stripe == 1 else blue[3])
        rcol = red[2] if stripe == 0 else (fol[3] if stripe == 1 else blue[2])
        c.put(6, y, lcol)
        c.put(41, y, rcol)

    # --- Honey-Pine 3-Panel Footboard (x=7..40, y=36..44) ---
    c.hline(7, 40, 36, dwood[0])
    c.hline(7, 40, 37, cha[7])  # Sunlit rounded footboard cap rail
    c.hline(7, 40, 38, cha[5])
    c.fill_rect(7, 39, 40, 43, wood[2])
    c.hline(7, 40, 44, dwood[0])
    # Three warm recessed honey-pine panels
    for px0, px1 in ((9, 17), (19, 28), (30, 38)):
        c.fill_rect(px0, 40, px1, 42, cha[5])
        c.hline(px0, px1, 40, cha[6])
        c.vline(px0, 40, 42, cha[6])
        c.hline(px0, px1, 43, wood[1])
        c.vline(px1, 40, 42, wood[3])

    # --- Tall Turned Front Canopy Posts Supporting Front Tester Corners (x=3..6 & x=41..44, y=4..45) ---
    draw_turned_pine_post(c, 3, 4, 45, pal, with_finial=True)
    draw_turned_pine_post(c, 41, 4, 45, pal, with_finial=True)

    return c


# =============================================================================
# 2. fm-f18-in-pine-wardrobe (32x48, tall_furniture)
# =============================================================================


def build_pine_wardrobe(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    cha = pal["cha"]
    dwood = pal["darkwood"]
    wood = pal["wood"]
    cedar = pal["cedar"]
    yel = pal["yellow"]
    org = pal["orange"]
    cream = pal["cream"]
    fol = pal["foliage"]

    # Ground shadow (y=45..46)
    draw_ground_shadow(c, 2, 29, 45, pal)

    # --- 3/4 Top Roof Board & Carved Wheat Pediment Crown (y=1..10) ---
    # Flat 3/4 top surface receding behind cornice (x=3..28, y=4..8)
    for y in range(4, 9):
        inset = 8 - y  # 4 -> 0
        x0 = 2 + max(1, inset // 2)
        x1 = 29 - max(1, inset // 2)
        c.hline(x0, x1, y, cha[5] if y % 2 == 0 else cedar[5])
        c.put(x0, y, dwood[0])
        c.put(x1, y, dwood[0])
    c.hline(4, 27, 4, dwood[0])

    # Arched Country Crown Crest Rising at Center-Front of Cornice (x=8..23, y=1..8)
    for y in range(1, 9):
        span = 4 + (y - 1)
        x0, x1 = max(7, 15 - span), min(24, 16 + span)
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0 or x == x1:
                c.put(x, y, dwood[0])
            elif y == 2:
                c.put(x, y, cha[7])
            else:
                c.put(x, y, cha[5])

    # Carved Golden Wheat-Sheaf Relief Inside Pediment (x=11..20, y=3..7)
    # Central wheat stalks + fanned golden ears
    c.vline(15, 3, 7, yel[5])
    c.vline(16, 3, 7, cha[7])
    c.line(15, 6, 12, 4, yel[5])
    c.line(16, 6, 19, 4, yel[4])
    c.line(15, 7, 11, 6, cha[7])
    c.line(16, 7, 20, 6, org[4])
    c.hline(14, 17, 6, org[4])  # Tied sheaf ribbon knot

    # Projecting Cornice Molding Lip (x=2..29, y=8..10)
    c.stroke_rect(2, 8, 29, 10, dwood[0])
    c.hline(3, 28, 8, cha[7])
    c.hline(3, 28, 9, cha[5])
    c.hline(3, 28, 10, wood[1])

    # --- Main Honey-Pine 2-Door Armoire Body (x=3..28, y=11..34) ---
    c.fill_rect(3, 11, 28, 34, cha[5])
    c.vline(3, 11, 34, dwood[0])
    c.vline(28, 11, 34, dwood[0])
    # Outer vertical stiles with warm sunlit left bevel
    c.vline(4, 11, 34, cha[6])
    c.vline(27, 11, 34, cha[4])
    # Center door seam (x=15..16)
    c.vline(15, 11, 34, wood[2])
    c.vline(16, 11, 34, dwood[1])

    # Twin Arched Raised Panels on Left Door (x=5..14) & Right Door (x=17..26)
    for dx0, dx1 in ((5, 14), (17, 26)):
        # Subtle vertical honey-pine grain
        for y in range(12, 34):
            for x in range(dx0, dx1 + 1):
                g = hnoise(x, y // 3, 17)
                c.put(x, y, cha[6] if g > 180 else (cha[5] if g > 65 else cedar[4]))

        # Arched panel recess frame (y=13..32)
        px0, px1 = dx0 + 1, dx1 - 1
        for y in range(13, 33):
            arch_cut = 1 if (y == 13 and (x_edge := True)) else 0
            lx = px0 + (1 if y == 13 else 0)
            rx = px1 - (1 if y == 13 else 0)
            if y == 13:
                c.hline(lx, rx, y, wood[2])
            elif y == 14:
                c.hline(px0, px1, y, cha[7])
                c.put(px0, y, wood[2])
                c.put(px1, y, wood[2])
            elif y == 32:
                c.hline(px0, px1, y, wood[2])
            else:
                c.put(px0, y, wood[2])
                c.put(px0 + 1, y, cha[7])  # Raised bevel left highlight
                c.put(px1 - 1, y, cha[4])  # Raised bevel right shade
                c.put(px1, y, dwood[2])
                # Carved folk wheat-diamond rosette near upper panel center (y=17..20)
                mid_x = (px0 + px1) // 2
                if y == 17:
                    c.hline(mid_x, mid_x + 1, y, yel[5])
                elif y in (18, 19):
                    c.hline(mid_x - 1, mid_x + 2, y, cha[7] if y == 18 else org[4])
                    c.put(mid_x, y, yel[5])
                elif y == 20:
                    c.hline(mid_x, mid_x + 1, y, cha[4])

    # Wrought-Iron / Antique Brass Hinges & Center Escutcheon Knobs
    for hy in (15, 30):
        c.hline(3, 5, hy, dwood[0])
        c.put(4, hy, cha[6])
        c.hline(26, 28, hy, dwood[0])
        c.put(27, hy, cha[5])
    # Brass keyhole plates & knobs at y=22..24
    c.vline(13, 22, 24, dwood[1])
    c.put(13, 22, yel[5])
    c.put(13, 23, cha[6])
    c.vline(18, 22, 24, dwood[1])
    c.put(18, 22, yel[5])
    c.put(18, 23, cha[6])

    # --- Projecting Waist Molding & Deep Bottom Linen Drawer (x=2..29, y=35..42) ---
    c.hline(2, 29, 35, dwood[0])
    c.hline(3, 28, 35, cha[7])
    c.fill_rect(3, 36, 28, 42, cha[5])
    c.vline(2, 35, 42, dwood[0])
    c.vline(29, 35, 42, dwood[0])
    # Drawer recessed front (x=5..26, y=37..41)
    c.stroke_rect(4, 36, 27, 41, wood[2])
    c.hline(5, 26, 37, cha[7])
    c.fill_rect(5, 38, 26, 40, cha[5])
    # Tiny peek of folded cream & lavender-sprigged linen tucked at right corner of drawer lip
    c.hline(21, 25, 36, cream[6])
    c.put(23, 36, fol[4])
    # Twin antique brass cup pulls (x=9..11 & x=20..22, y=38..39)
    for kx in (9, 20):
        c.hline(kx, kx + 2, 38, yel[5])
        c.hline(kx, kx + 2, 39, dwood[1])
        c.put(kx + 1, 39, cha[6])

    # --- Scalloped Country Skirt & Bracket Feet (y=42..45) ---
    c.hline(2, 29, 42, dwood[0])
    # Left foot (x=3..7) & right foot (x=24..28)
    for fx0, fx1 in ((3, 7), (24, 28)):
        c.fill_rect(fx0, 43, fx1, 45, cha[4])
        c.vline(fx0, 43, 45, dwood[0])
        c.vline(fx1, 43, 45, dwood[0])
        c.put(fx0 + 1, 43, cha[6])
        c.put(fx0 + 1, 44, cha[6])
        c.hline(fx0, fx1, 45, dwood[0])
    # Scalloped apron shadow in center (x=8..23, y=43..44)
    c.hline(8, 23, 43, wood[2])
    c.hline(10, 21, 44, dwood[0])

    return c


# =============================================================================
# 3. fm-f18-in-almanac-bookshelf (48x48, tall_furniture)
# =============================================================================


def _draw_herb_jar(
    c: PixelCanvas, x0: int, y_bot: int, herb_cols: Sequence[RGBA], pal: Palette
) -> None:
    """5x6 cork-stoppered clear glass apothecary herb jar."""
    glass = pal["glass"]
    white = pal["white"]
    cha = pal["cha"]
    dwood = pal["darkwood"]
    # Cork stopper (width 3)
    c.hline(x0 + 1, x0 + 3, y_bot - 5, cha[6])
    c.hline(x0 + 1, x0 + 3, y_bot - 4, glass[5])  # glass neck rim
    # Glass body (5px wide, y_bot-3 .. y_bot)
    for y in range(y_bot - 3, y_bot + 1):
        c.put(x0, y, glass[2])
        c.put(x0 + 4, y, dwood[1])
        for x in range(x0 + 1, x0 + 4):
            if y == y_bot - 3:
                c.put(x, y, glass[5])
            else:
                c.put(x, y, herb_cols[(x + y) % len(herb_cols)])
    # Specular vertical glass reflection on left
    c.put(x0 + 1, y_bot - 3, white[6])
    c.put(x0 + 1, y_bot - 2, white[6])
    c.hline(x0 + 1, x0 + 3, y_bot, glass[2])


def build_almanac_bookshelf(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    wood = pal["wood"]
    fwood = pal["floorwood"]
    dwood = pal["darkwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    org = pal["orange"]
    red = pal["red"]
    green = pal["green"]
    fol = pal["foliage"]
    moss = pal["moss"]
    blue = pal["blue"]
    navy = pal["navy"]
    teal = pal["teal"]
    pink = pal["pink"]
    aka = pal["aka"]
    cream = pal["cream"]
    white = pal["white"]
    glass = pal["glass"]

    # Ground shadow (y=45..46)
    draw_ground_shadow(c, 2, 45, 45, pal)

    # --- 3/4 Oak Top Surface & Stepped Cornice (x=2..45, y=6..11) ---
    for y in range(6, 10):
        inset = 9 - y
        x0 = 3 + inset // 2
        x1 = 44 - inset // 2
        c.hline(x0, x1, y, fwood[4] if y == 6 else (fwood[5] if y == 7 else fwood[3]))
        c.put(x0, y, dwood[0])
        c.put(x1, y, dwood[0])
    c.hline(4, 43, 6, dwood[0])
    # Cornice front molding (y=9..11)
    c.stroke_rect(2, 9, 45, 11, dwood[0])
    c.hline(3, 44, 9, fwood[5])
    c.hline(3, 44, 10, wood[4])
    c.hline(3, 44, 11, dwood[1])

    # --- Top-of-Bookcase Curios: Brass Barometer, Dried Herb Jars & Trailing Ivy (y=1..8) ---
    # 1) Round Brass & Walnut Dial Barometer on Stand (x=6..14, y=1..8)
    c.hline(7, 13, 8, dwood[0])  # wooden base foot
    c.fill_ellipse(10.0, 4.5, 4.2, 3.8, dwood[0])
    c.fill_ellipse(10.0, 4.5, 3.4, 3.0, cha[6])
    c.put(8, 2, yel[5])
    c.put(9, 2, yel[5])
    c.fill_ellipse(10.0, 4.5, 2.3, 2.0, cream[6])
    c.put(10, 4, dwood[0])  # Barometer needle hub
    c.put(11, 3, red[3])    # Fair-weather pointer tip
    c.put(9, 5, blue[3])    # Storm side dot

    # 2) Pair of Corked Dried Herb Jars on Center Top (x=18..22 & x=24..28, y=2..8)
    _draw_herb_jar(c, 18, 8, [navy[3], pink[3], navy[4]], pal)   # Dried lavender buds
    _draw_herb_jar(c, 24, 8, [fol[3], fol[5], yel[4]], pal)     # Chamomile & sage

    # 3) Terracotta Pot with Trailing Green Ivy Vine on Right Top (x=34..42, y=1..14)
    c.hline(35, 40, 3, aka[6])
    c.fill_rect(36, 4, 39, 7, aka[4])
    c.vline(36, 4, 7, aka[6])
    c.vline(39, 4, 7, aka[2])
    c.hline(36, 39, 8, dwood[0])
    # Lush mounded ivy crown + trailing vine over right cornice
    ivy_pts = [
        (35, 2, fol[5]), (36, 1, fol[6]), (37, 1, fol[5]), (38, 2, fol[4]),
        (39, 1, fol[5]), (40, 2, fol[6]), (41, 3, fol[4]), (34, 3, fol[4]),
        (41, 4, fol[5]), (42, 5, fol[6]), (42, 6, fol[4]), (43, 7, fol[5]),
        (43, 8, fol[3]), (42, 9, fol[5]), (43, 10, fol[6]), (42, 11, fol[4]),
        (43, 12, fol[5]), (42, 13, fol[3]),
    ]
    for ix, iy, icol in ivy_pts:
        c.put(ix, iy, icol)

    # --- Main Oak Bookcase Frame & 3 Recessed Shelves (x=3..44, y=12..44) ---
    c.fill_rect(3, 12, 44, 44, dwood[1])  # Deep shadowed interior backing
    # Outer oak stiles (x=3..5 and x=42..44)
    for sx0, sx1 in ((3, 5), (42, 44)):
        c.fill_rect(sx0, 12, sx1, 44, wood[4])
        c.vline(sx0, 12, 44, dwood[0] if sx0 == 3 else wood[3])
        c.vline(sx1, 12, 44, wood[3] if sx0 == 3 else dwood[0])
        c.vline(sx0 + 1, 12, 44, fwood[4])
    # Re-apply trailing ivy tips over upper-right stile
    for ix, iy, icol in ivy_pts[-5:]:
        c.put(ix, iy, icol)

    # Horizontal oak shelf planks at y=21..22 and y=32..33 + bottom plinth y=42..44
    for sy in (21, 32):
        c.hline(5, 42, sy, fwood[4])
        c.hline(5, 42, sy + 1, wood[2])
    # Center vertical divider post on middle & bottom shelves for authentic study joinery
    c.vline(27, 23, 31, wood[3])
    c.vline(28, 23, 31, dwood[0])

    # Helper to draw upright bound volumes (ZERO text — horizontal spine bands only)
    def draw_book_row(
        books: Sequence[Tuple[int, int, int, List[RGBA], RGBA]], y_shelf_top: int
    ) -> None:
        for bx, bw, bh, ramp, band_col in books:
            y0 = y_shelf_top - bh + 1
            # Top page block edge (1px cream/white for 3/4 depth!)
            c.hline(bx, bx + bw - 1, y0, cream[5])
            for y in range(y0 + 1, y_shelf_top + 1):
                for dx in range(bw):
                    col = ramp[4] if dx == 0 else (ramp[2] if dx == bw - 1 else ramp[3])
                    c.put(bx + dx, y, col)
            # Decorative horizontal spine ribs
            if bh >= 6:
                c.hline(bx, bx + bw - 1, y0 + 2, band_col)
                c.hline(bx, bx + bw - 1, y_shelf_top - 1, band_col)

    # --- Shelf 1 (y=12..20): Colorful Farmer's Almanacs & Dried Herb Jars ---
    shelf1_books = [
        (6, 3, 8, red, yel[5]),
        (9, 2, 7, green, cream[5]),
        (11, 3, 8, blue, yel[4]),
        (14, 3, 8, cha, yel[5]),
        (17, 2, 7, teal, cream[6]),
        (19, 3, 8, aka, yel[5]),
        (22, 3, 7, navy, cha[7]),
    ]
    draw_book_row(shelf1_books, 20)
    # Leaning botanical volume (x=25..29, y=14..20)
    c.line(26, 14, 29, 20, fol[4])
    c.line(25, 14, 28, 20, fol[5])
    c.put(25, 13, cream[6])
    # Two glowing apothecary herb jars on Shelf 1 right (x=31..35 & x=36..40)
    _draw_herb_jar(c, 31, 20, [green[3], fol[5], moss[4]], pal)
    _draw_herb_jar(c, 36, 20, [red[3], org[4], yel[5]], pal)

    # --- Shelf 2 (y=23..31): Bound Horticulture Volumes + Mounted Brass Barometer Plaque ---
    shelf2_books = [
        (6, 3, 8, fol, yel[5]),
        (9, 3, 7, cha, cream[5]),
        (12, 2, 8, red, yel[4]),
        (14, 3, 8, blue, cream[6]),
        (17, 3, 7, wood, cha[7]),
        (20, 2, 8, pink, cream[5]),
        (22, 3, 8, teal, yel[5]),
    ]
    draw_book_row(shelf2_books, 31)
    # Right compartment (x=29..41, y=23..31): Mounted Round Brass Aneroid Barometer + Stacked Field Notebooks
    c.fill_ellipse(33.0, 27.0, 3.3, 3.3, cha[6])
    c.put(32, 24, yel[5])
    c.put(31, 25, yel[5])
    c.fill_ellipse(33.0, 27.0, 2.1, 2.1, cream[6])
    c.put(33, 27, dwood[0])
    c.put(34, 26, red[3])
    # Horizontal stacked field notebooks at x=37..41, y=27..31
    c.fill_rect(37, 29, 41, 31, blue[3])
    c.hline(37, 41, 29, cream[6])
    c.fill_rect(37, 27, 40, 28, red[3])
    c.hline(37, 40, 27, yel[5])

    # --- Shelf 3 (y=34..41): Heavy Seed Atlases, Herb Jars & Twin Brass-Pull Base Plinth ---
    shelf3_books = [
        (6, 4, 8, aka, yel[5]),
        (10, 3, 8, navy, cha[7]),
        (13, 4, 8, fol, yel[5]),
        (17, 3, 7, cha, cream[6]),
        (20, 4, 8, red, yel[5]),
        (24, 3, 8, teal, cha[7]),
    ]
    draw_book_row(shelf3_books, 41)
    # Trio of dried herb & seed specimen jars on lower-right (x=29..41, y=35..41)
    _draw_herb_jar(c, 29, 41, [yel[3], yel[5], org[4]], pal)
    _draw_herb_jar(c, 35, 41, [moss[3], fol[4], green[4]], pal)

    # Molded Oak Base Plinth & Bracket Feet (x=2..45, y=42..45)
    c.stroke_rect(2, 42, 45, 44, dwood[0])
    c.hline(3, 44, 42, fwood[4])
    c.hline(3, 44, 43, wood[3])
    # Bracket feet at corners & center
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.hline(fx0, fx1, 45, dwood[0])
        c.hline(fx0 + 1, fx1 - 1, 44, fwood[3])

    return c


# =============================================================================
# 4. fm-f18-in-washstand-pitcher (32x32, low_furniture)
# =============================================================================


def build_washstand_pitcher(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    cha = pal["cha"]
    fwood = pal["floorwood"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    blue = pal["blue"]
    pink = pal["pink"]
    yel = pal["yellow"]

    # Ground shadow (y=29..30)
    draw_ground_shadow(c, 3, 28, 29, pal)

    # --- Shaped Honey-Wood Splashback Gallery Rail (x=5..25, y=4..8) ---
    for y in range(4, 9):
        x0 = 6 if y == 4 else 5
        x1 = 24 if y == 4 else 25
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0 or x == x1:
                c.put(x, y, dwood[0])
            elif y == 5:
                c.put(x, y, cha[7])
            else:
                c.put(x, y, cha[5])

    # --- 3/4 Washstand Tabletop (x=3..26, y=8..14 — clear 7px top plane!) ---
    for y in range(8, 15):
        c.hline(4, 25, y, cha[6] if y < 11 else cha[5])
        c.put(3, y, dwood[0])
        c.put(26, y, dwood[0])
    c.hline(4, 25, 8, dwood[1])
    c.hline(4, 25, 13, cha[7])  # Front bullnose highlight
    c.hline(3, 26, 14, dwood[0])

    # --- Side Brass Towel Rail & Draped Striped Linen Towel on Right (x=26..30, y=11..23) ---
    c.hline(26, 29, 11, yel[5])
    c.put(30, 11, dwood[1])
    # Draped white & cobalt-blue bordered linen hand towel hanging from side rail
    for y in range(12, 23):
        c.put(27, y, cwhite[3])
        c.put(28, y, white[6])
        c.put(29, y, cwhite[4])
        c.put(30, y, cwhite[1])
    # Cobalt blue woven stripes & bottom fringe tassels
    c.hline(27, 29, 19, blue[4])
    c.hline(27, 29, 21, blue[3])
    for tx in (27, 29):
        c.put(tx, 23, cream[5])

    # --- Washstand Apron Drawer, Turned Legs & Lower Towel Shelf (y=15..29) ---
    # Turned legs at x=4..5 and x=24..25
    for lx in (4, 24):
        for y in range(15, 29):
            c.put(lx, y, dwood[0] if lx == 4 else cha[5])
            c.put(lx + 1, y, cha[6] if lx == 4 else dwood[0])
        c.hline(lx, lx + 1, 29, dwood[0])

    # Single front drawer (x=6..23, y=15..19)
    c.fill_rect(6, 15, 23, 18, cha[5])
    c.hline(6, 23, 15, cha[6])
    c.hline(6, 23, 19, dwood[0])
    c.stroke_rect(7, 16, 22, 18, wood[2])
    # Twin blue-and-white porcelain drawer knobs
    c.put(10, 17, white[6])
    c.put(11, 17, blue[3])
    c.put(18, 17, white[6])
    c.put(19, 17, blue[3])

    # Open slatted lower shelf (x=6..23, y=25..26)
    c.hline(6, 23, 25, cha[6])
    c.hline(6, 23, 26, dwood[1])

    # Plump Folded Stack of Fresh Linen Towels on Lower Shelf (x=7..16, y=21..24)
    c.fill_rect(7, 21, 16, 24, white[6])
    c.hline(7, 16, 20, cwhite[2])
    c.vline(7, 21, 24, cwhite[3])
    c.vline(16, 21, 24, cwhite[2])
    c.hline(8, 15, 22, blue[4])  # folded towel stripe 1
    c.hline(8, 15, 23, cwhite[4])
    c.hline(8, 15, 24, blue[3])  # folded towel stripe 2
    # Small pink rosewater bottle beside folded towels (x=18..21, y=21..24)
    c.hline(19, 20, 21, yel[5])
    c.fill_rect(18, 22, 21, 24, pink[4])
    c.put(18, 22, white[6])

    # --- Blue-and-White Porcelain Washbasin & Ewer Pitcher on Tabletop (x=5..20, y=1..13) ---
    # Wide elliptical porcelain basin (x=5..19, y=8..13)
    c.fill_ellipse(12.0, 10.5, 7.2, 2.8, cwhite[1])
    c.fill_ellipse(12.0, 10.3, 6.4, 2.2, white[6])
    c.fill_ellipse(12.0, 10.0, 5.2, 1.4, cwhite[4])
    # Cobalt-blue floral willow pattern around front curve of basin (y=11..12)
    for bx in (7, 9, 12, 15, 17):
        c.put(bx, 11, blue[3] if bx in (9, 15) else blue[4])
    c.hline(9, 15, 12, blue[2])

    # Standing Blue-and-White Porcelain Pitcher Inside Basin (x=8..17, y=1..10)
    # Pouring spout lip (left, x=8..14, y=1..3)
    c.hline(9, 13, 1, cwhite[2])
    c.put(8, 2, cwhite[2])
    c.hline(9, 13, 2, white[6])
    c.put(14, 2, cwhite[2])
    c.hline(10, 13, 3, cwhite[4])
    c.put(9, 3, blue[4])
    # Narrow neck (x=10..13, y=4)
    c.put(10, 4, cwhite[3])
    c.put(11, 4, white[6])
    c.put(12, 4, cwhite[5])
    c.put(13, 4, cwhite[2])
    # Graceful C-scroll porcelain handle on right (x=14..16, y=3..8)
    c.put(14, 3, white[6])
    c.put(15, 3, cwhite[3])
    c.vline(16, 4, 7, white[6])
    c.vline(17, 4, 7, cwhite[1])
    c.put(15, 8, cwhite[3])
    # Bulbous porcelain belly (x=9..15, y=5..10)
    for y in range(5, 11):
        lx = 9 if 6 <= y <= 9 else 10
        rx = 15 if 6 <= y <= 9 else 14
        for x in range(lx, rx + 1):
            if x == lx:
                c.put(x, y, cwhite[3])
            elif x == rx:
                c.put(x, y, cwhite[2])
            elif x == lx + 1:
                c.put(x, y, white[6])
            else:
                c.put(x, y, cwhite[5])
    # Cobalt blue blossom motif painted on pitcher belly (y=6..8)
    c.put(12, 6, blue[4])
    c.put(11, 7, blue[4])
    c.put(12, 7, blue[2])
    c.put(13, 7, blue[3])
    c.put(12, 8, blue[4])

    # Soap dish + pink rose soap + folded washcloth on right tabletop (x=20..25, y=9..12)
    c.fill_rect(20, 10, 24, 12, white[6])
    c.hline(20, 24, 12, blue[4])
    c.hline(21, 23, 9, pink[4])  # Pink rose soap bar
    c.put(21, 9, pink[5])

    return c


# =============================================================================
# 5. fm-f18-in-grandfather-clock (16x48, tall_furniture)
# =============================================================================


def build_grandfather_clock(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(16, 48)
    wood = pal["wood"]
    fwood = pal["floorwood"]
    dwood = pal["darkwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    org = pal["orange"]
    navy = pal["navy"]
    blue = pal["blue"]
    white = pal["white"]
    cream = pal["cream"]
    glass = pal["glass"]
    ink = pal["ink"]

    # Ground shadow (y=45..46)
    draw_ground_shadow(c, 1, 14, 45, pal)

    # --- Swan-Neck Pediment Hood & Brass Spire Finial (x=1..14, y=1..17) ---
    # Center brass spire finial (x=7..8, y=1..4)
    c.hline(7, 8, 1, yel[5])
    c.put(7, 2, yel[5])
    c.put(8, 2, cha[6])
    c.hline(7, 8, 3, cha[5])

    # Twin carved dark walnut swan-neck scroll arches (x=2..6 & x=9..13, y=2..5)
    c.hline(3, 5, 2, dwood[0])
    c.hline(10, 12, 2, dwood[0])
    c.put(2, 3, dwood[0])
    c.hline(3, 6, 3, fwood[4])  # 3/4 sunlit top edge of scroll
    c.hline(9, 12, 3, fwood[3])
    c.put(13, 3, dwood[0])
    c.fill_rect(2, 4, 13, 5, wood[2])
    c.put(6, 4, yel[4])  # scroll rosette left
    c.put(9, 4, yel[4])  # scroll rosette right
    c.vline(1, 4, 16, dwood[0])
    c.vline(14, 4, 16, dwood[0])

    # Hood columns on left (x=2) & right (x=13)
    for y in range(6, 16):
        c.put(2, y, fwood[4] if y % 3 != 0 else cha[6])
        c.put(13, y, wood[2] if y % 3 != 0 else cha[5])

    # --- Moon-Phase Lunette & Brass/Enamel Dial (x=3..12, y=5..15) ---
    c.fill_rect(3, 5, 12, 15, cha[5])  # Brass dial backplate
    # Upper arched moon-phase hemisphere (x=4..11, y=5..8)
    for y in range(5, 9):
        lx = 5 if y == 5 else 4
        rx = 10 if y == 5 else 11
        for x in range(lx, rx + 1):
            c.put(x, y, navy[1] if y < 7 else blue[1])
    # Golden glowing waxing moon + silver star dots
    c.put(7, 6, yel[5])
    c.put(8, 6, yel[5])
    c.put(7, 7, yel[5])
    c.put(8, 7, org[4])
    c.put(5, 7, white[6])
    c.put(10, 6, white[6])

    # Main circular ivory clock dial (x=3..12, y=9..15)
    c.put(3, 9, yel[5])   # Brass corner spandrel TL
    c.put(12, 9, cha[6])  # Brass corner spandrel TR
    c.put(3, 15, cha[6])  # Brass corner spandrel BL
    c.put(12, 15, cha[4]) # Brass corner spandrel BR
    c.fill_rect(4, 9, 11, 15, cream[6])
    c.fill_rect(5, 10, 10, 14, white[6])
    # Minute/hour markers at 12, 3, 6, 9 o'clock
    c.hline(7, 8, 9, wood[2])
    c.hline(7, 8, 15, wood[2])
    c.put(4, 12, wood[2])
    c.put(11, 12, wood[2])
    # Clock hands set to ~10:10 + brass hub
    c.put(6, 11, ink[0])
    c.put(9, 11, ink[0])
    c.put(10, 10, ink[1])
    c.put(7, 12, yel[5])
    c.put(8, 12, ink[0])

    # --- Molded Hood Waist Collar (x=1..14, y=16..18) ---
    c.hline(1, 14, 16, fwood[4])
    c.put(1, 16, dwood[0])
    c.put(14, 16, dwood[0])
    c.hline(2, 13, 17, wood[2])
    c.hline(2, 13, 18, dwood[1])

    # --- Tall Walnut Glazed Pendulum Trunk (x=2..13, y=19..36) ---
    c.fill_rect(2, 19, 13, 36, wood[3])
    c.vline(2, 19, 36, dwood[0])
    c.vline(3, 19, 36, fwood[4])  # Left walnut stile highlight
    c.vline(12, 19, 36, wood[2])
    c.vline(13, 19, 36, dwood[0])

    # Recessed dark glass pendulum window (x=4..11, y=20..35)
    c.fill_rect(4, 20, 11, 35, dwood[0])
    c.fill_rect(5, 20, 10, 34, glass[0])
    # Hanging twin brass weights (x=5, y=21..25 & x=10, y=22..26)
    for wy in range(21, 26):
        c.put(5, wy, yel[4] if wy == 21 else cha[6])
    for wy in range(22, 27):
        c.put(10, wy, yel[4] if wy == 22 else cha[5])

    # Swinging Brass Pendulum Rod & Gleaming Round Bob (tilted right for live motion!)
    c.line(7, 20, 8, 28, cha[6])
    # Polished 4x4 brass pendulum bob at (7..10, 28..31)
    c.fill_rect(7, 28, 10, 31, cha[6])
    c.put(7, 28, glass[0])
    c.put(10, 28, glass[0])
    c.put(7, 31, glass[0])
    c.put(10, 31, glass[0])
    c.fill_rect(7, 29, 10, 30, yel[4])
    c.hline(8, 9, 28, yel[5])
    c.put(8, 29, white[6])  # Crisp specular glint on brass bob!
    c.put(9, 29, yel[5])

    # Crisp diagonal glass pane reflection streaks
    c.put(5, 28, glass[5])
    c.put(6, 27, glass[6])
    c.put(5, 33, glass[4])
    c.put(6, 32, glass[5])
    # Tiny brass door keyhole latch on right frame
    c.put(12, 27, yel[5])

    # --- Molded Walnut Base Plinth & Bracket Feet (x=1..14, y=37..45) ---
    c.hline(1, 14, 37, dwood[0])
    c.hline(2, 13, 37, fwood[4])
    c.fill_rect(1, 38, 14, 43, wood[3])
    c.vline(1, 38, 45, dwood[0])
    c.vline(14, 38, 45, dwood[0])
    # Raised burl-walnut square panel (x=3..12, y=39..42)
    c.stroke_rect(3, 39, 12, 42, dwood[1])
    c.fill_rect(4, 40, 11, 41, fwood[3])
    c.hline(4, 11, 39, fwood[4])
    c.hline(2, 13, 43, dwood[0])
    # Bracket feet at left (x=1..4) & right (x=11..14), y=44..45
    c.fill_rect(2, 44, 4, 45, wood[2])
    c.put(2, 44, fwood[4])
    c.fill_rect(11, 44, 13, 45, wood[2])
    c.hline(1, 4, 45, dwood[0])
    c.hline(11, 14, 45, dwood[0])

    return c


# =============================================================================
# 6. fm-f18-in-sunflower-window (32x32, wall_mounted, hang=True)
# =============================================================================


def _draw_sunflower_bloom(c: PixelCanvas, cx: int, cy: int, radius: int, pal: Palette) -> None:
    """Crisp blooming yellow sunflower with dark seed disk & golden ray petals."""
    yel = pal["yellow"]
    org = pal["orange"]
    cha = pal["cha"]
    dwood = pal["darkwood"]

    if radius >= 3:
        # Outer 8-way golden petals
        petal_offsets = [
            (0, -3, yel[5]), (-2, -2, yel[5]), (2, -2, yel[4]),
            (-3, 0, yel[5]), (3, 0, org[4]),
            (-2, 2, yel[4]), (2, 2, org[4]), (0, 3, org[4]),
            (-1, -3, yel[5]), (1, -3, yel[4]), (-3, -1, yel[5]), (3, 1, org[4]),
            (-1, 3, yel[4]), (1, 3, org[3]),
        ]
        for dx, dy, col in petal_offsets:
            c.put(cx + dx, cy + dy, col)
        # Inner bright golden petal ring
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    c.put(cx + dx, cy + dy, yel[5] if (dx + dy) <= 0 else org[4])
        # Roasted dark brown seed center (3x3 rounded)
        c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, dwood[1])
        c.put(cx - 1, cy - 1, cha[4])
        c.put(cx, cy, dwood[0])
    else:
        # Compact 5x5 sunflower bloom
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) == 2 and abs(dy) == 2:
                    continue
                c.put(cx + dx, cy + dy, yel[5] if (dx + dy) <= 0 else org[4])
        c.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, dwood[1])
        c.put(cx - 1, cy - 1, cha[4])
        c.put(cx + 1, cy + 1, yel[4])


def build_sunflower_window(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    cha = pal["cha"]
    cedar = pal["cedar"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    glass = pal["glass"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    red = pal["red"]
    pink = pal["pink"]
    aka = pal["aka"]
    fol = pal["foliage"]
    green = pal["green"]
    yel = pal["yellow"]

    # --- Top Molded Cottage Window Cornice & Brass Curtain Rod (x=1..30, y=1..5) ---
    c.hline(2, 29, 1, dwood[0])
    c.hline(1, 30, 2, dwood[0])
    c.hline(2, 29, 2, cha[7])  # 3/4 sunlit cornice top edge
    c.hline(2, 29, 3, cha[5])
    c.put(1, 3, dwood[0])
    c.put(30, 3, dwood[0])
    c.hline(2, 29, 4, wood[2])

    # Outer honey-pine window casing jambs (x=2..4 & x=27..29, y=4..22)
    c.fill_rect(2, 4, 4, 22, cha[5])
    c.vline(2, 4, 22, dwood[0])
    c.vline(3, 4, 22, cha[6])
    c.fill_rect(27, 4, 29, 22, cha[4])
    c.vline(28, 4, 22, cha[5])
    c.vline(29, 4, 22, dwood[0])

    # --- Sunlit Mullioned Sky & Spring Meadow Glass Panes (x=5..26, y=5..21) ---
    for y in range(5, 22):
        for x in range(5, 27):
            if y >= 18:
                # Soft distant sunlit meadow horizon visible through lower panes
                col = fol[6] if y == 18 else fol[5]
            elif y >= 14:
                col = glass[6]
            elif y >= 9:
                col = glass[5]
            else:
                col = glass[4]
            # Diagonal warm morning sunbeams streaming from top-left
            beam = x - y
            if beam in (2, 3, 9, 10):
                col = white[6] if y < 14 else glass[6]
            c.put(x, y, col)

    # Crisp cream-painted wooden muntin lattice crossbars (x=15..16, y=11, y=16)
    c.vline(15, 5, 21, cream[6])
    c.vline(16, 5, 21, cedar[4])
    c.hline(5, 26, 11, cream[6])
    c.hline(5, 26, 16, cream[6])

    # --- Brass Rod & Scalloped Cream Lace Curtains (y=5..21) ---
    c.hline(4, 27, 5, yel[5])
    c.put(4, 5, yel[4])
    c.put(27, 5, yel[4])

    # Upper scalloped lace valance (x=5..26, y=6..8)
    for x in range(5, 27):
        ph = (x - 5) % 4
        c.put(x, 6, white[6] if ph != 0 else cwhite[4])
        c.put(x, 7, cwhite[3] if ph == 2 else white[6])
        if ph in (1, 2):
            c.put(x, 8, white[6])

    # Swept side lace curtains tied back with rose ribbons (x=5..10 & x=21..26, y=8..21)
    for is_left in (True, False):
        for y in range(8, 22):
            # Taper inward at tieback waist y=15, flare slightly below
            width = 5 if y < 11 else (4 if y < 14 else (3 if y <= 16 else 4))
            if is_left:
                xs = range(5, 5 + width)
            else:
                xs = range(27 - width, 27)
            for x in xs:
                is_edge = (x == 5 + width - 1) if is_left else (x == 27 - width)
                if is_edge:
                    c.put(x, y, cwhite[3])
                else:
                    lace = (x + y) % 2 == 0
                    c.put(x, y, white[6] if lace else cream[5])
        # Rose ribbon tieback at y=15
        if is_left:
            c.hline(5, 7, 15, red[3])
            c.put(6, 15, pink[4])
        else:
            c.hline(24, 26, 15, red[3])
            c.put(25, 15, pink[4])

    # --- Projecting 3/4 Wooden Windowsill & Corbel Brackets (x=1..30, y=22..29) ---
    c.stroke_rect(1, 22, 30, 25, dwood[0])
    c.hline(2, 29, 22, cha[7])  # Bright sunlit sill top plane
    c.hline(2, 29, 23, cha[6])
    c.hline(2, 29, 24, cha[4])  # Sill front nose
    # Wooden corbel brackets under sill (x=4..6 & x=25..27, y=26..29)
    for bx0 in (4, 25):
        c.fill_rect(bx0, 26, bx0 + 2, 28, cha[4])
        c.vline(bx0, 26, 28, dwood[0])
        c.vline(bx0 + 2, 26, 28, dwood[0])
        c.put(bx0 + 1, 26, cha[6])
        c.put(bx0 + 1, 29, dwood[0])

    # --- Terracotta Flowerbox & 3 Blooming Yellow Sunflowers on Sill (x=8..23, y=11..27) ---
    # Terracotta planter box resting on 3/4 sill (x=9..22, y=20..23)
    c.stroke_rect(8, 19, 23, 23, dwood[0])
    c.hline(9, 22, 19, aka[6])  # Terracotta lip highlight
    c.fill_rect(9, 20, 22, 22, aka[4])
    c.hline(9, 22, 22, aka[3])

    # Lush green sunflower foliage & stems rising above pot + trailing leaves over sill
    leaf_pixels = [
        (8, 17, fol[4]), (9, 18, fol[5]), (12, 18, green[4]), (13, 17, fol[5]),
        (15, 17, green[3]), (16, 18, fol[4]), (18, 17, fol[5]), (19, 18, green[4]),
        (22, 18, fol[4]), (23, 17, fol[3]),
        # Trailing heart-leaves spilling over front terracotta rim & sill
        (10, 23, fol[5]), (11, 24, fol[4]), (10, 25, fol[3]),
        (15, 23, green[4]), (16, 24, fol[5]), (16, 25, fol[3]),
        (20, 23, fol[4]), (21, 24, fol[5]), (22, 25, fol[3]),
    ]
    for lx, ly, lcol in leaf_pixels:
        c.put(lx, ly, lcol)

    # Three radiant golden sunflowers: left (10, 15), tall hero center (16, 13), right (21, 15)
    _draw_sunflower_bloom(c, 10, 15, 2, pal)
    _draw_sunflower_bloom(c, 21, 15, 2, pal)
    _draw_sunflower_bloom(c, 16, 13, 3, pal)

    return c


# =============================================================================
# 7. fm-f18-in-cast-iron-cookstove (48x32, low_furniture)
# =============================================================================


def build_cast_iron_cookstove(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    kuro = pal["kuro"]
    steel = pal["steel"]
    ink = pal["ink"]
    cha = pal["cha"]
    aka = pal["aka"]
    org = pal["orange"]
    yel = pal["yellow"]
    red = pal["red"]
    white = pal["white"]
    cwhite = pal["coolwhite"]

    # Ground shadow (y=30..31)
    draw_ground_shadow(c, 3, 44, 30, pal)

    # --- Cylindrical Dark-Iron Flue Pipe Rising at Rear-Right (x=31..38, y=0..9) ---
    for y in range(0, 10):
        c.put(31, y, kuro[0])
        c.put(32, y, steel[2])
        c.put(33, y, steel[4])  # Crisp vertical cylindrical specular highlight
        c.put(34, y, kuro[3])
        c.put(35, y, kuro[2])
        c.put(36, y, kuro[1])
        c.put(37, y, kuro[0])
    # Riveted stovepipe collar seam + brass damper key at y=4..5
    c.hline(31, 37, 4, steel[4])
    c.put(33, 4, steel[6])
    c.hline(38, 39, 4, yel[5])
    c.put(39, 5, cha[5])

    # --- Cast-Iron Backguard Splash & Warming Ledge on Rear-Left (x=5..30, y=4..9) ---
    c.fill_rect(5, 5, 30, 9, kuro[1])
    c.hline(6, 29, 4, kuro[0])
    c.hline(6, 29, 5, steel[4])  # Polished nickel top rail on splashguard
    c.vline(5, 5, 9, kuro[0])
    # Enamel salt & pepper shakers perched on warming shelf (x=8..13, y=2..5)
    c.fill_rect(8, 3, 9, 4, white[6])
    c.put(8, 2, red[3])
    c.fill_rect(11, 3, 12, 4, white[6])
    c.put(11, 2, steel[4])

    # --- 3/4 Cast-Iron Cooktop Deck & Polished Nickel Bullnose Rail (x=2..45, y=9..17) ---
    for y in range(9, 17):
        x0 = 4 if y == 9 else (3 if y == 10 else 2)
        x1 = 43 if y == 9 else (44 if y == 10 else 45)
        c.hline(x0, x1, y, kuro[2] if y < 13 else kuro[1])
        c.put(x0, y, kuro[0])
        c.put(x1, y, kuro[0])
    # Gleaming brushed steel/nickel bullnose trim apron around 3/4 cooktop front (y=16..17)
    c.hline(2, 45, 16, steel[5])
    c.hline(3, 12, 16, steel[6])  # Extra bright top-left specular gleam
    c.hline(2, 45, 17, steel[2])
    c.put(2, 17, kuro[0])
    c.put(45, 17, kuro[0])

    # Subtle glowing iron burner ring seam on rear-right burner (x=35..41, y=11..14)
    c.stroke_rect(36, 11, 41, 14, kuro[0])
    c.put(37, 11, org[3])
    c.put(40, 14, org[3])

    # --- 1) Cast-Iron Skillet with Sunny-Side Egg & Bacon on Left Burner (x=5..19, y=10..15) ---
    # Skillet handle extending front-left (x=4..8, y=13..14)
    c.line(4, 14, 8, 13, kuro[0])
    c.line(4, 13, 8, 12, steel[3])
    # Round seasoned cast-iron pan body (cx=13.5, cy=12.5, rx=5.2, ry=2.6)
    c.fill_ellipse(13.5, 12.5, 5.2, 2.6, kuro[0])
    c.fill_ellipse(13.5, 12.4, 4.2, 1.8, kuro[2])
    c.hline(10, 16, 10, steel[3])  # Pan top rim highlight
    # Sunny-side-up egg + sizzling bacon strip inside skillet!
    c.fill_rect(11, 12, 14, 13, white[6])
    c.put(12, 12, yel[5])
    c.put(13, 12, org[5])
    c.hline(15, 16, 12, red[3])
    c.hline(15, 16, 13, aka[5])

    # --- 2) Plump Polished Copper Kettle with Wisp of Steam on Right Burner (x=21..33, y=3..15) ---
    # Dainty steam puffs rising from spout (x=20..21, y=4..7)
    c.put(20, 6, cwhite[4])
    c.put(19, 4, white[6])
    c.put(21, 3, cwhite[5])
    # Curved wrought-iron kettle handle overhead (x=24..30, y=5..8)
    c.hline(25, 29, 5, kuro[0])
    c.hline(26, 28, 5, steel[4])
    c.vline(24, 6, 8, kuro[0])
    c.vline(30, 6, 8, kuro[0])
    # Angled copper pouring spout on left (x=21..23, y=8..11)
    c.line(21, 8, 23, 11, aka[6])
    c.line(21, 9, 23, 12, aka[3])
    # Rounded copper kettle belly (x=23..32, y=8..14)
    c.fill_ellipse(27.5, 11.5, 4.8, 3.3, dwood_kettle := aka[1])
    c.fill_ellipse(27.5, 11.3, 4.0, 2.6, aka[5])
    c.fill_ellipse(26.8, 10.7, 2.4, 1.6, aka[6])
    c.put(25, 10, white[6])  # Bright specular copper highlight!
    c.put(26, 10, cha[7])
    c.hline(26, 29, 8, yel[5])  # Brass lid knob

    # --- Front Range Body: Left Glowing Ember Grate & Right Baking Oven (x=3..44, y=18..28) ---
    c.fill_rect(3, 18, 44, 27, kuro[1])
    c.vline(3, 18, 28, kuro[0])
    c.vline(44, 18, 28, kuro[0])
    c.hline(3, 44, 28, kuro[0])

    # Left Firebox with Slatted Cast-Iron Grate & Glowing Coals (x=6..21, y=19..26)
    c.stroke_rect(5, 19, 22, 26, steel[3])
    c.fill_rect(6, 20, 21, 25, red[2])
    # Radiant glowing ember core behind iron bars
    for y in range(20, 26):
        for x in range(6, 22):
            if (x - 6) % 3 == 1:
                # Vertical dark cast-iron grate bars!
                c.put(x, y, kuro[0])
            else:
                # Live fire gradient: white-yellow center -> orange -> deep ember red
                dist = abs(x - 13.5) / 4.0 + abs(y - 23.0) / 2.5
                if dist < 0.9:
                    c.put(x, y, yel[5])
                elif dist < 1.6:
                    c.put(x, y, org[5] if (x + y) % 2 == 0 else org[4])
                else:
                    c.put(x, y, red[4] if y > 22 else red[3])
    # Ash-pan draft lip below ember grate (x=6..21, y=27)
    c.hline(6, 21, 27, steel[4])
    c.put(22, 22, steel[5])  # Firebox latch

    # Right Oven Door with Beveled Frame & Enamel Temperature Dial (x=25..42, y=19..27)
    c.stroke_rect(25, 19, 42, 27, kuro[0])
    c.stroke_rect(26, 20, 41, 26, steel[3])
    c.fill_rect(27, 21, 40, 25, kuro[2])
    # Nickel cool-touch spring handle on left of oven door (x=24..26, y=22..24)
    c.vline(25, 22, 24, steel[6])
    # Round white enamel temperature gauge (x=32..36, y=21..25)
    c.fill_rect(32, 21, 36, 25, steel[4])
    c.fill_rect(33, 22, 35, 24, white[6])
    c.put(34, 23, red[3])  # Red thermometer pointer

    # --- Cabriole Cast-Iron Legs (y=28..30) ---
    for lx0, lx1 in ((3, 7), (22, 25), (40, 44)):
        c.fill_rect(lx0, 28, lx1, 30, kuro[1])
        c.vline(lx0, 28, 30, kuro[0])
        c.vline(lx1, 28, 30, kuro[0])
        c.put(lx0 + 1, 28, steel[4])
        c.put(lx0 + 1, 29, steel[3])
        c.hline(lx0, lx1, 30, kuro[0])

    return c


# =============================================================================
# 8. fm-f18-in-farmhouse-sink-pump (48x32, low_furniture)
# =============================================================================


def build_farmhouse_sink_pump(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    cha = pal["cha"]
    fwood = pal["floorwood"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    glass = pal["glass"]
    teal = pal["teal"]
    blue = pal["blue"]
    red = pal["red"]
    pink = pal["pink"]
    yel = pal["yellow"]
    fol = pal["foliage"]

    # Ground shadow (y=30..31)
    draw_ground_shadow(c, 2, 45, 30, pal)

    # --- White Subway-Tile Splashback with Honey-Oak Cap Rail (x=3..44, y=6..9) ---
    c.hline(3, 44, 5, dwood[0])
    c.hline(4, 43, 6, cha[7])
    c.fill_rect(4, 7, 43, 9, white[6])
    c.vline(3, 6, 9, dwood[0])
    c.vline(44, 6, 9, dwood[0])
    for tx in range(8, 42, 5):
        c.vline(tx, 7, 9, cwhite[3])

    # --- 3/4 Countertop Left: Grooved Wooden Drainboard (x=2..21, y=9..17) ---
    for y in range(9, 17):
        c.hline(3, 21, y, cha[6] if y % 2 == 0 else cha[5])
        c.put(2, y, dwood[0])
    # Horizontal recessed water-drainage grooves on drainboard
    for gy in (11, 13, 15):
        c.hline(5, 20, gy, wood[3])
    c.hline(2, 21, 16, cha[7])
    c.hline(2, 21, 17, dwood[0])

    # --- Stacked Porcelain Plates in Wooden Dish Rack on Left Drainboard (x=4..16, y=3..14) ---
    # Slatted oak dish rack rails
    c.hline(4, 16, 13, wood[2])
    c.hline(4, 16, 14, dwood[0])
    c.vline(4, 9, 14, cha[6])
    c.vline(16, 9, 14, wood[2])
    # 4 upright curved blue-and-white porcelain dinner plates leaning neatly!
    for px in (6, 9, 12, 14):
        c.vline(px, 5, 12, white[6])
        c.vline(px + 1, 5, 12, cwhite[3])
        c.put(px, 4, white[6])
        c.put(px, 6, blue[4])   # Cobalt rim accent top
        c.put(px, 11, blue[3])  # Cobalt rim accent bottom
    # Overturned country roseware mug beside rack (x=17..20, y=11..14)
    c.fill_rect(17, 11, 19, 14, red[4])
    c.put(17, 11, pink[5])
    c.hline(17, 19, 14, white[6])

    # --- 3/4 Right: Deep White Ceramic Apron-Front Farmhouse Sink (x=21..45, y=9..21) ---
    # Thick glossy porcelain outer deck & rim (x=21..45, y=9..16)
    c.fill_rect(21, 9, 45, 21, white[6])
    c.vline(21, 9, 21, cwhite[2])
    c.vline(45, 9, 21, cwhite[1])
    c.hline(21, 45, 9, cwhite[2])
    c.hline(22, 44, 10, white[6])

    # Deep recessed sink basin filled with shimmering soapy spring water (x=23..43, y=11..15)
    c.stroke_rect(23, 11, 43, 15, cwhite[3])
    c.hline(24, 42, 11, cwhite[4])  # Porcelain inner north wall above waterline
    for y in range(12, 15):
        for x in range(24, 43):
            if (x - y) in (14, 15, 22):
                c.put(x, y, glass[6])
            else:
                c.put(x, y, glass[5] if y == 12 else teal[4])
    # Fluffy white soap-suds cluster floating in basin
    for sx, sy in ((26, 13), (27, 12), (27, 13), (28, 13), (38, 13), (39, 14)):
        c.put(sx, sy, white[6])

    # Iconic projecting fluted white ceramic apron front (x=21..45, y=16..21)
    c.hline(22, 44, 16, white[6])  # Bright front porcelain lip
    c.fill_rect(22, 17, 44, 20, cwhite[5])
    c.stroke_rect(24, 17, 42, 19, cwhite[3])
    c.hline(25, 41, 18, white[6])  # Raised molded apron highlight
    c.hline(21, 45, 21, cwhite[2])

    # --- Antique Brass Pitcher Hand Pump Behind Basin (x=26..37, y=1..11) ---
    # Vertical brass pump barrel & flanged base at x=29..32, y=2..10
    c.hline(28, 33, 9, cha[5])
    c.hline(28, 33, 10, dwood[1])
    for y in range(2, 9):
        c.put(29, y, dwood[1])
        c.put(30, y, yel[5])  # Gleaming brass highlight
        c.put(31, y, cha[6])
        c.put(32, y, cha[4])
    c.hline(29, 32, 1, dwood[1])
    c.hline(30, 31, 2, white[6])
    # Curved brass pump spout projecting forward-left (x=26..29, y=5..8) + sparkling water droplet!
    c.hline(26, 29, 5, yel[5])
    c.hline(26, 29, 6, cha[5])
    c.put(26, 7, cha[4])
    c.put(26, 9, white[6])   # Falling water drop highlight
    c.put(26, 10, glass[6])  # Water splash into basin
    # Long curved pump handle lever sweeping right (x=32..38, y=2..8)
    c.line(32, 2, 36, 5, yel[5])
    c.line(32, 3, 36, 6, cha[5])
    c.line(36, 6, 38, 8, red[3])  # Turned red-painted wooden handle grip!
    c.put(37, 8, dwood[0])

    # Green herbal bar soap on tiny dish at rear-right of sink rim (x=40..43, y=7..9)
    c.hline(40, 43, 9, cwhite[3])
    c.hline(41, 42, 8, fol[5])

    # --- Honey-Pine Lower Base Cabinetry & Red Gingham Dish Towel (x=3..44, y=18..30) ---
    # Left cabinet under drainboard (x=3..20, y=18..28)
    c.fill_rect(3, 18, 20, 28, cha[5])
    c.vline(3, 18, 30, dwood[0])
    c.stroke_rect(5, 19, 19, 27, wood[2])
    c.put(17, 23, yel[5])  # Brass knob

    # Cheerful red-and-white gingham dish towel hanging on brass bar (x=7..14, y=18..26)
    c.hline(6, 15, 18, yel[5])
    for y in range(19, 27):
        for x in range(7, 15):
            gx = (x - 7) // 2 % 2
            gy = (y - 19) // 2 % 2
            if gx == 0 and gy == 0:
                col = white[6]
            elif gx == 1 and gy == 1:
                col = red[3]
            else:
                col = pink[4]
            c.put(x, y, col)
    c.vline(15, 19, 26, wood[2])  # Towel drop shadow on pine door

    # Right twin lower doors beneath porcelain apron (x=21..44, y=22..28)
    c.fill_rect(21, 22, 44, 28, cha[5])
    c.vline(44, 22, 30, dwood[0])
    c.vline(32, 22, 28, dwood[1])
    c.stroke_rect(23, 23, 31, 27, wood[2])
    c.stroke_rect(34, 23, 42, 27, wood[2])
    c.put(30, 25, yel[5])
    c.put(35, 25, yel[5])

    # Base rail & sturdy corner legs (y=28..30)
    c.hline(3, 44, 28, dwood[0])
    for lx0, lx1 in ((3, 6), (20, 23), (41, 44)):
        c.fill_rect(lx0, 29, lx1, 30, cha[4])
        c.vline(lx0, 29, 30, dwood[0])
        c.vline(lx1, 29, 30, dwood[0])
        c.hline(lx0, lx1, 30, dwood[0])

    return c


# =============================================================================
# 9. fm-f18-in-pie-pantry-hutch (32x48, tall_furniture)
# =============================================================================


def build_pie_pantry_hutch(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 48)
    cha = pal["cha"]
    fwood = pal["floorwood"]
    wood = pal["wood"]
    dwood = pal["darkwood"]
    moss = pal["moss"]
    midori = pal["midori"]
    white = pal["white"]
    cwhite = pal["coolwhite"]
    cream = pal["cream"]
    red = pal["red"]
    pink = pal["pink"]
    org = pal["orange"]
    yel = pal["yellow"]
    blue = pal["blue"]
    navy = pal["navy"]
    green = pal["green"]

    # Ground shadow (y=45..46)
    draw_ground_shadow(c, 2, 29, 45, pal)

    # --- Upper Welsh Dresser Hutch Frame & Scalloped Cornice (x=3..28, y=1..25) ---
    # 3/4 Top board of hutch (x=4..27, y=1..4)
    c.hline(5, 26, 1, dwood[0])
    c.hline(4, 27, 2, cha[6])
    c.put(3, 2, dwood[0])
    c.put(28, 2, dwood[0])
    c.hline(4, 27, 3, cha[5])
    c.stroke_rect(3, 4, 28, 5, dwood[0])
    c.hline(4, 27, 4, cha[7])

    # Soft country sage-green beadboard backing inside upper hutch (x=5..26, y=6..24)
    for y in range(6, 25):
        for x in range(5, 27):
            c.put(x, y, midori[4] if (x - 5) % 3 == 0 else midori[5])
    # Scalloped honey-pine valance overhang at y=6..7
    for x in range(5, 27):
        if (x - 5) % 4 in (0, 1):
            c.put(x, 6, cha[6])
            c.put(x, 7, wood[2])
        else:
            c.put(x, 6, wood[2])

    # Upper hutch pine side stiles (x=3..4 & x=27..28, y=5..25)
    for y in range(5, 26):
        c.put(3, y, dwood[0])
        c.put(4, y, cha[6])
        c.put(27, y, cha[4])
        c.put(28, y, dwood[0])

    # --- Upper Shelf 1 (y=8..14, shelf plank y=15): 4 Jewel-Toned Jam Jars ---
    c.hline(4, 27, 15, cha[7])
    c.hline(4, 27, 16, wood[2])
    jam_specs = [
        (6, [red[2], red[3], red[4]], red[4]),       # Strawberry preserve
        (11, [org[3], org[4], yel[5]], blue[4]),     # Apricot marmalade
        (16, [navy[2], navy[3], blue[3]], red[4]),   # Wild blueberry jam
        (21, [green[2], green[3], green[4]], yel[5]),# Orchard apple jelly
    ]
    for jx, fill_ramp, bonnet_col in jam_specs:
        # Gingham cloth bonnet lid (4px wide, y=9..10)
        c.hline(jx, jx + 3, 9, white[6])
        c.put(jx + 1, 9, bonnet_col)
        c.put(jx + 3, 9, bonnet_col)
        c.hline(jx, jx + 3, 10, cha[6])  # Twine tie
        # Plump glass jam jar body (4x4, y=11..14)
        for y in range(11, 15):
            for dx in range(4):
                col = fill_ramp[min(2, dx)]
                c.put(jx + dx, y, col)
        c.put(jx, 11, white[6])  # Crisp glass glint
        c.put(jx, 12, white[6])
        c.hline(jx + 1, jx + 2, 12, cream[6])  # Tiny pictorial fruit label square (NO text)

    # --- Upper Shelf 2 (y=17..24): Scalloped Porcelain Display Dishes ---
    # Two large round blue-and-white display plates leaning against plate rail (cx=9, cy=20 & cx=16, cy=20)
    for pcx in (9, 16):
        c.fill_ellipse(float(pcx), 20.5, 3.2, 3.2, cwhite[2])
        c.fill_ellipse(float(pcx), 20.5, 2.5, 2.5, white[6])
        c.put(pcx - 1, 19, blue[4])
        c.put(pcx + 1, 19, blue[3])
        c.put(pcx, 22, blue[4])
        c.put(pcx, 20, blue[3])
    # Stacked porcelain bowls / pitcher on right of shelf 2 (x=21..25, y=19..23)
    c.fill_rect(21, 20, 25, 23, white[6])
    c.hline(21, 25, 21, blue[4])
    c.hline(22, 24, 19, cwhite[4])

    # --- Projecting 3/4 Butcher-Block Waist Counter & Golden Berry Lattice Pie (x=2..29, y=24..31) ---
    for y in range(25, 31):
        c.hline(3, 28, y, cha[6] if y < 28 else cha[5])
        c.put(2, y, dwood[0])
        c.put(29, y, dwood[0])
    c.hline(3, 28, 29, cha[7])  # Counter front highlight
    c.hline(2, 29, 30, dwood[0])

    # Hero Freshly Baked Berry Lattice Pie on Right-Center of Counter (x=13..25, y=23..29)
    # Fluted white ceramic pie dish (elliptical 3/4)
    c.fill_ellipse(19.0, 26.8, 6.2, 2.5, cwhite[2])
    c.fill_ellipse(19.0, 26.4, 5.6, 2.1, white[6])
    # Golden lattice pastry dome + bubbling ruby-berry filling!
    for y in range(24, 28):
        for x in range(15, 24):
            if ((x - 19.0) / 4.8) ** 2 + ((y - 25.8) / 1.9) ** 2 <= 1.0:
                if (x + y) % 2 == 0:
                    # Criss-cross golden-brown lattice crust strips
                    c.put(x, y, yel[5] if y == 24 else cha[6])
                else:
                    # Rich ruby-purple berry filling peeking through diamond gaps
                    c.put(x, y, red[3] if (x % 2 == 0) else pink[2])
    # Crimped golden pie crust rim highlight
    c.hline(16, 22, 24, cha[7])

    # Golden honey pot on left of counter beside pie (x=5..10, y=23..28)
    c.hline(7, 8, 23, cha[7])
    c.fill_rect(6, 24, 9, 27, yel[4])
    c.put(6, 25, yel[5])
    c.hline(6, 9, 28, cha[5])

    # --- Lower Pantry Drawers & Twin Paneled Cupboard Doors (x=2..29, y=31..45) ---
    c.fill_rect(2, 31, 29, 43, cha[5])
    c.vline(2, 31, 45, dwood[0])
    c.vline(29, 31, 45, dwood[0])
    # Twin upper cutlery drawers (x=4..14 & x=17..27, y=31..34)
    for dx0, dx1 in ((4, 14), (17, 27)):
        c.stroke_rect(dx0, 31, dx1, 34, wood[2])
        c.hline(dx0 + 1, dx1 - 1, 32, cha[7])
        c.put((dx0 + dx1) // 2, 33, yel[5])
    c.hline(3, 28, 35, dwood[1])

    # Twin lower cupboard doors (x=4..14 & x=17..27, y=36..42)
    c.vline(15, 31, 43, wood[2])
    c.vline(16, 31, 43, dwood[1])
    for dx0, dx1 in ((4, 14), (17, 27)):
        c.stroke_rect(dx0, 36, dx1, 42, wood[2])
        c.hline(dx0 + 1, dx1 - 1, 37, cha[7])
        c.vline(dx0 + 1, 37, 41, cha[6])
    c.put(13, 39, yel[5])
    c.put(18, 39, yel[5])

    # Base apron & bracket feet (y=43..45)
    c.hline(2, 29, 43, dwood[0])
    for fx0, fx1 in ((2, 6), (25, 29)):
        c.fill_rect(fx0 + 1, 44, fx1 - 1, 45, cha[4])
        c.put(fx0 + 1, 44, cha[6])
        c.hline(fx0, fx1, 45, dwood[0])

    return c


# =============================================================================
# 10. fm-f18-in-floral-settee-sofa (48x32, low_furniture)
# =============================================================================


def _put_rose_sprig(c: PixelCanvas, cx: int, cy: int, pal: Palette) -> None:
    """Delicate 3x2 miniature English rose chintz blossom + sage leaf."""
    red = pal["red"]
    pink = pal["pink"]
    fol = pal["foliage"]
    c.put(cx, cy, red[3])
    c.put(cx + 1, cy, pink[4])
    c.put(cx, cy + 1, pink[3])
    c.put(cx - 1, cy + 1, fol[4])
    c.put(cx + 1, cy + 1, fol[5])


def build_floral_settee_sofa(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    cream = pal["cream"]
    kinari = pal["kinari"]
    white = pal["white"]
    red = pal["red"]
    pink = pal["pink"]
    fol = pal["foliage"]
    moss = pal["moss"]
    yel = pal["yellow"]
    cha = pal["cha"]
    wood = pal["wood"]
    fwood = pal["floorwood"]
    dwood = pal["darkwood"]

    # Ground shadow (y=29..30)
    draw_ground_shadow(c, 3, 44, 29, pal)

    # --- Carved Camelback Walnut Crest Rail & Plump 3-Cushion Floral Backrest (x=6..41, y=2..15) ---
    for x in range(6, 42):
        # Gentle triple-arch camelback curve peaking at center (x=23..24) & shoulders (x=12, x=35)
        wave = int(round(1.3 * math.cos((x - 23.5) * math.pi / 9.0)))
        top_y = 3 - max(0, wave)
        if x in (6, 41):
            top_y = 5
        elif x in (7, 40):
            top_y = 4
        # Exposed carved walnut crest rail along upper rim (2px thick)
        c.put(x, top_y, dwood[0])
        c.put(x, top_y + 1, fwood[4] if x < 34 else wood[3])
        # Cream chintz upholstered backrest cushion below crest rail
        for y in range(top_y + 2, 16):
            if y == top_y + 2:
                col = white[6]  # Sunlit top bevel of upholstery!
            elif x in (17, 30):
                col = cream[3]  # Soft vertical cushion channel seam
            elif y >= 14:
                col = cream[4]
            else:
                col = cream[6] if (x + y) % 3 != 0 else kinari[4]
            c.put(x, y, col)
    c.vline(6, 5, 14, wood[1])
    c.vline(41, 5, 14, wood[1])

    # Scatter charming rose chintz sprigs across the 3 backrest cushions
    for rx, ry in ((10, 7), (14, 11), (21, 6), (26, 10), (33, 7), (37, 11)):
        _put_rose_sprig(c, rx, ry, pal)

    # --- 3/4 Seat Cushions with Rose Piping Seam (x=9..38, y=15..22) ---
    for y in range(15, 23):
        for x in range(9, 39):
            in_seam = x in (18, 29)
            if y == 15:
                col = cream[4]
            elif y in (16, 17, 18):
                # Flat 3/4 horizontal seat cushion top plane!
                col = cream[3] if in_seam else (white[6] if y == 16 else cream[6])
            elif y == 19:
                # Contrast rose-pink corded welt piping along front cushion edge!
                col = pink[2] if in_seam else pink[3]
            elif y in (20, 21):
                # Plump front cushion bullnose
                col = cream[3] if in_seam else cream[5]
            else:
                col = cream[2]
            c.put(x, y, col)

    # Rose floral sprigs on visible seat cushions
    for rx, ry in ((21, 16), (25, 17), (32, 16)):
        _put_rose_sprig(c, rx, ry, pal)

    # --- Cozy Cable-Knit Mustard Throw Pillow (Left, x=9..17, y=10..19) ---
    for y in range(11, 19):
        lx = 10 if y in (11, 18) else 9
        rx = 16 if y in (11, 18) else 17
        for x in range(lx, rx + 1):
            if x == lx or y == 11:
                col = yel[5]
            elif x == rx or y == 18:
                col = cha[4]
            else:
                # Textured diagonal cable-knit stitch ribs!
                knit = ((x - 9) + (y - 11)) % 3
                col = yel[5] if knit == 0 else (yel[4] if knit == 1 else cha[6])
            c.put(x, y, col)
    # Corner yarn pom-poms on knit throw pillow
    c.put(9, 11, white[6])
    c.put(17, 11, cream[6])
    c.put(9, 18, cream[5])

    # Soft sage-green quilted accent cushion tucked on right (x=32..38, y=11..18)
    for y in range(12, 19):
        lx = 33 if y in (12, 18) else 32
        rx = 37 if y in (12, 18) else 38
        for x in range(lx, rx + 1):
            if x == lx or y == 12:
                c.put(x, y, moss[5])
            elif x == rx or y == 18:
                c.put(x, y, moss[2])
            else:
                c.put(x, y, moss[4] if (x + y) % 2 == 0 else fol[5])

    # --- Outward-Flared 3/4 Rolled Arms on Left (x=2..9) & Right (x=38..45), y=10..23 ---
    for is_left in (True, False):
        ax0, ax1 = (2, 9) if is_left else (38, 45)
        # Upper receding 3/4 arm cylinder (y=10..15)
        for y in range(10, 16):
            lx = ax0 + (2 if y == 10 else (1 if y == 11 else 0))
            rx = ax1 - (0 if is_left else (2 if y == 10 else (1 if y == 11 else 0)))
            if is_left:
                rx = ax1 - (1 if y == 10 else 0)
            else:
                lx = ax0 + (1 if y == 10 else 0)
            for x in range(lx, rx + 1):
                if y == 10 or x == lx or x == rx:
                    c.put(x, y, cream[2])
                elif y in (11, 12):
                    c.put(x, y, white[6])
                else:
                    c.put(x, y, cream[5])
        # Circular pleated scroll front face of rolled arm (y=15..22)
        scx = 5.5 if is_left else 41.5
        scy = 18.0
        for y in range(15, 23):
            for x in range(ax0, ax1 + 1):
                d = math.hypot((x - scx) / 3.8, (y - scy) / 3.8)
                if d <= 1.08:
                    if d > 0.86:
                        c.put(x, y, cream[2])
                    elif d < 0.34:
                        # Piping button center of scroll arm
                        c.put(x, y, pink[3])
                    else:
                        c.put(x, y, white[6] if y < scy else cream[5])
        # Tiny rose sprig on arm top
        _put_rose_sprig(c, 5 if is_left else 41, 12, pal)

    # --- Box-Pleated Floral Skirt & Turned Walnut Bun Feet (x=4..43, y=23..29) ---
    for y in range(23, 28):
        for x in range(4, 44):
            if x in (4, 43) or y == 27:
                c.put(x, y, cream[2])
            elif x in (13, 23, 34):
                # Crisp box-pleat vertical crease shadow
                c.put(x, y, cream[3])
            else:
                c.put(x, y, cream[5] if y < 26 else cream[4])
    # Dainty rose trim dots along skirt hem (y=25)
    for sx in (8, 17, 28, 38):
        c.put(sx, 25, pink[3])
        c.put(sx + 1, 25, fol[4])

    # Four turned walnut bun feet peeking beneath skirt (y=28..29)
    for fx0, fx1 in ((5, 8), (16, 18), (29, 31), (39, 42)):
        c.hline(fx0, fx1, 28, fwood[3])
        c.hline(fx0, fx1, 29, dwood[0])

    return c


# =============================================================================
# 11. fm-f18-in-sunburst-oval-rug (48x32, low_furniture, place="ground")
# =============================================================================


def build_sunburst_oval_rug(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    aka = pal["aka"]
    cha = pal["cha"]
    org = pal["orange"]
    yel = pal["yellow"]
    straw = pal["straw"]
    cream = pal["cream"]
    moss = pal["moss"]
    midori = pal["midori"]
    dwood = pal["darkwood"]

    # Flat walkable 3/4 oval geometry matching fm-in-braided-hearth-rug.png (NO drop shadow!)
    cx, cy = 23.5, 15.5
    rx, ry = 21.6, 13.4

    for y in range(1, 31):
        for x in range(1, 47):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            if r > 1.0:
                continue

            # Braided cord diagonal stitch phase for authentic hand-plaited wool texture
            angle = math.atan2(y - cy, (x - cx) * 0.65)
            braid = (int(round(angle * 9.0)) + int(round(r * 16.0))) % 2
            top_lit = (dx * -0.35 + dy * -0.65) > -0.1

            if r >= 0.92:
                # Crisp dark terracotta/mahogany yarn binding edge (never #000000)
                col = aka[1] if not top_lit else aka[2]
            elif r >= 0.77:
                # Outer Band 1: Warm Terracotta & Russet Braided Cord
                if braid == 0:
                    col = aka[5] if top_lit else aka[4]
                else:
                    col = org[3] if top_lit else aka[3]
            elif r >= 0.66:
                # Band 2: Oatmeal / Cream Flax Braid Separator
                col = cream[6] if (braid == 0 and top_lit) else (straw[5] if braid == 0 else straw[4])
            elif r >= 0.50:
                # Band 3: Country Sage-Green Braided Band
                if braid == 0:
                    col = midori[6] if top_lit else midori[5]
                else:
                    col = moss[3] if top_lit else midori[3]
            elif r >= 0.30:
                # Band 4: Radiant Sunburst Harvest-Gold Petal Rays!
                ray_idx = int(round((math.atan2(dy, dx) + math.pi) / (math.pi / 6.0))) % 2
                if ray_idx == 0:
                    col = yel[5] if top_lit else yel[4]
                else:
                    col = cha[6] if braid == 0 else org[4]
            elif r >= 0.19:
                # Inner Golden Ring Collar
                col = yel[5] if braid == 0 else cha[7]
            else:
                # Central Roasted Sunflower-Seed Medallion Core (stippled dark earth & amber)
                seed_dot = (x + y) % 2 == 0
                col = cha[4] if seed_dot else aka[2]

            c.put(x, y, col)

    # Charming braided yarn end-tassels at left (x=0..2, y=14..17) & right (x=45..47, y=14..17)
    for ty in (14, 15, 16, 17):
        tcol = straw[5] if ty in (14, 16) else aka[3]
        c.put(1, ty, tcol)
        c.put(46, ty, tcol)
        if ty in (14, 17):
            c.put(0, ty, cha[5])
            c.put(47, ty, cha[5])
        else:
            c.put(2, ty, aka[2])
            c.put(45, ty, aka[2])

    return c


# =============================================================================
# Metadata Specification & Strict Staging Verification Runner
# =============================================================================


SPRITE_SPECS: List[Tuple[str, Tuple[int, int], Callable[[Palette], PixelCanvas], Dict[str, object]]] = [
    (
        "fm-f18-in-canopy-patchwork-bed",
        (48, 48),
        build_canopy_patchwork_bed,
        {
            "id": "fm-f18-in-canopy-patchwork-bed",
            "name": "패치워크 캐노피 시골 침대",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "bedroom",
                "bed",
                "canopy-bed",
                "patchwork",
                "quilt",
                "pine",
            ],
            "description": "선반 세공한 꿀빛 소나무 4기둥 캐노피 프레임에 스캘럽 레이스 밸런스와 자수 베개, 8각 별무늬 패치워크 퀼트 이불을 갖춘 아늑한 시골 침대.",
        },
    ),
    (
        "fm-f18-in-pine-wardrobe",
        (32, 48),
        build_pine_wardrobe,
        {
            "id": "fm-f18-in-pine-wardrobe",
            "name": "소나무 조각 농가 옷장",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "bedroom",
                "wardrobe",
                "armoire",
                "pine",
                "wheat-carving",
                "linen",
            ],
            "description": "황금 밀단 부조 조각을 새긴 아치형 크라운 몰딩과 양문 아치 패널 도어, 하단 대형 리넨 서랍을 갖춘 꿀빛 소나무 농가 옷장.",
        },
    ),
    (
        "fm-f18-in-almanac-bookshelf",
        (48, 48),
        build_almanac_bookshelf,
        {
            "id": "fm-f18-in-almanac-bookshelf",
            "name": "농사력·원예 서재 책장",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "study",
                "bookshelf",
                "almanac",
                "herbs",
                "barometer",
                "oak",
            ],
            "description": "다채로운 가죽 양장 농사력·원예 도감과 코르크 마개 건조 허브 유리병, 원형 황동 기압계 및 늘어진 아이비 화분이 어우러진 참나무 서재 책장.",
        },
    ),
    (
        "fm-f18-in-washstand-pitcher",
        (32, 32),
        build_washstand_pitcher,
        {
            "id": "fm-f18-in-washstand-pitcher",
            "name": "도자기 물주전자 세면대",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "bedroom",
                "washstand",
                "porcelain",
                "pitcher",
                "basin",
                "towel",
            ],
            "description": "청화백자 문양 도자기 세면 수반과 물주전자, 장미 비누, 가지런히 개어 둔 줄무늬 리넨 수건을 갖춘 컨트리 원목 세면대.",
        },
    ),
    (
        "fm-f18-in-grandfather-clock",
        (16, 48),
        build_grandfather_clock,
        {
            "id": "fm-f18-in-grandfather-clock",
            "name": "농가 추시계 괘종시계",
            "type": "tall_furniture",
            "w": 1,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "parlor",
                "clock",
                "grandfather-clock",
                "walnut",
                "pendulum",
                "brass",
            ],
            "description": "스완넥 크라운 호두나무 케이스 상단에 밤하늘 문페이즈 다이얼을 얹고 유리문 너머로 반짝이는 황동 추가 흔들리는 농가 괘종시계.",
        },
    ),
    (
        "fm-f18-in-sunflower-window",
        (32, 32),
        build_sunflower_window,
        {
            "id": "fm-f18-in-sunflower-window",
            "name": "해바라기 화분 격자 창문",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": [
                "farm-valley",
                "indoor",
                "wall-mounted",
                "hanging",
                "window",
                "sunflower",
                "lace-curtain",
                "cottage",
            ],
            "description": "햇살이 스며드는 격자 유리창 양옆으로 리본 묶음 크림 레이스 커튼을 드리우고 테라코타 창틀 화분에 노란 해바라기 세 송이가 만개한 벽걸이 창문.",
        },
    ),
    (
        "fm-f18-in-cast-iron-cookstove",
        (48, 32),
        build_cast_iron_cookstove,
        {
            "id": "fm-f18-in-cast-iron-cookstove",
            "name": "무쇠 장작 조리 스토브",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "kitchen",
                "cookstove",
                "cast-iron",
                "copper-kettle",
                "skillet",
                "hearth",
            ],
            "description": "연통과 니켈 테두리 상판 위에 김이 모락모락 나는 구리 주전자와 달걀 프라이 무쇠 스킬렛을 얹고 화구 격자 사이로 이글거리는 장작 숯불이 비치는 무쇠 조리 스토브.",
        },
    ),
    (
        "fm-f18-in-farmhouse-sink-pump",
        (48, 32),
        build_farmhouse_sink_pump,
        {
            "id": "fm-f18-in-farmhouse-sink-pump",
            "name": "도자기 에이프런 싱크대·펌프",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "kitchen",
                "sink",
                "apron-sink",
                "hand-pump",
                "porcelain",
                "dishes",
            ],
            "description": "비누거품 어린 맑은 물이 담긴 순백 에이프런 도자기 싱크볼과 엔틱 황동 수동 물펌프, 청화 접시꽂이 원목 물받이 상판·깅엄 행주를 갖춘 농가 싱크대.",
        },
    ),
    (
        "fm-f18-in-pie-pantry-hutch",
        (32, 48),
        build_pie_pantry_hutch,
        {
            "id": "fm-f18-in-pie-pantry-hutch",
            "name": "잼·파이 식료품 찬장",
            "type": "tall_furniture",
            "w": 2,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "kitchen",
                "pantry",
                "hutch",
                "welsh-dresser",
                "jam-jars",
                "berry-pie",
            ],
            "description": "세이지 비드보드 상부 선반에 과일 잼 유리병 4종과 청화 도자기 접시를 진열하고 원목 허리 상판 위에 갓 구운 격자 크러스트 베리 파이를 올린 웰시 드레서 찬장.",
        },
    ),
    (
        "fm-f18-in-floral-settee-sofa",
        (48, 32),
        build_floral_settee_sofa,
        {
            "id": "fm-f18-in-floral-settee-sofa",
            "name": "꽃무늬 시골 거실 소파",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "parlor",
                "living-room",
                "sofa",
                "settee",
                "floral",
                "chintz",
            ],
            "description": "호두나무 카멜백 조각 테두리와 둥글게 말린 팔걸이, 크림·로즈 플로럴 친츠 패브릭 위에 머스터드 꽈배기 니트 쿠션을 곁들인 아늑한 시골 거실 소파.",
        },
    ),
    (
        "fm-f18-in-sunburst-oval-rug",
        (48, 32),
        build_sunburst_oval_rug,
        {
            "id": "fm-f18-in-sunburst-oval-rug",
            "name": "해바라기 타원 직조 깔개",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "place": "ground",
            "tags": [
                "farm-valley",
                "indoor",
                "rug",
                "braided-rug",
                "oval-rug",
                "sunflower",
                "harvest-gold",
                "ground",
            ],
            "description": "따뜻한 수확 황금빛 해바라기 방사형 중심 문양을 세이지 그린·오트밀·테라코타 땋은 양모 띠로 감싸 캐릭터가 자유롭게 밟고 지나갈 수 있는 타원형 직조 깔개.",
        },
    ),
]


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V16 farm-valley cottage bedroom, study, kitchen & parlor sprites (11 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v16_farm_cottage_bedroom_in_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )
            staged.append((sprite_id, stage_png, report))
            meta_entries.append(dict(meta_dict))

        for sprite_id, stage_png, _ in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-copy verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
