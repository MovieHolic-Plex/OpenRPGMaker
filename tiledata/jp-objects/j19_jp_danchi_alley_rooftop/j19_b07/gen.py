#!/usr/bin/env python3
"""1-Pass Blank-Slate 3/4 pixel-art generator for J19 batch j19_b07.

Theme: J19 Danchi, Alley & Rooftop — Rooftop Lounge, Sunset Bench, Urban Garden & Laundry (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (strictly locked, binary alpha, 0 pure black)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"


def _load_ramps(path: Path) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


RAMPS = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    seq = RAMPS[ramp]
    i = 0 if idx < 0 else (len(seq) - 1 if idx >= len(seq) else idx)
    return seq[i]


class Canvas:
    """Strict integer RGBA pixel canvas locked to fable-city.json."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def px_under(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            if xa <= xb:
                self.buf[y, xa : xb + 1] = col

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            if ya <= yb:
                self.buf[ya : yb + 1, x] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.buf[ya : yb + 1, xa : xb + 1] = col

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: tuple[int, int, int, int],
        *,
        under: bool = False,
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    if under:
                        self.px_under(x, y, col)
                    else:
                        self.px(x, y, col)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None = None) -> None:
        sc = col or C("asphalt", 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.px_under(x, y, sc)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


# ============================================================================
# 1. jp-j19-roof-sunset-bn (4x2 = 64x32, Class A)
#    옥상 노을 감상용 나무 슬랫 벤치
# ============================================================================
def gen_roof_sunset_bn() -> Canvas:
    cv = Canvas(4, 2)

    # Ground contact shadow beneath bench and legs (offset down-right from top-left light)
    cv.shadow_rect(6, 26, 60, 30, C("asphalt", 1))
    cv.shadow_rect(5, 25, 11, 29, C("pavement", 0))
    cv.shadow_rect(29, 25, 35, 29, C("pavement", 0))
    cv.shadow_rect(54, 25, 60, 29, C("pavement", 0))

    # Concrete mounting pads under the 3 cast-iron leg frames
    for lx in (5, 30, 55):
        cv.rect(lx - 1, 27, lx + 4, 29, C("concrete", 3))
        cv.hline(lx - 1, lx + 4, 27, C("concrete", 5))
        cv.hline(lx - 1, lx + 4, 29, C("concrete", 1))
        cv.px(lx - 1, 28, C("concrete", 4))
        cv.px(lx + 4, 28, C("concrete", 1))

    # Rear cast-iron legs & vertical spine straps (behind slats, offset up for 3/4 depth)
    for sx in (8, 31, 55):
        cv.rect(sx, 5, sx + 1, 26, C("kuro", 1))
        cv.vline(sx, 5, 25, C("kuro", 2))

    # Backrest cedar slats (2 horizontal thick planks with 3/4 top edge & sunset warmth)
    # Upper backrest slat (y=4..8): 2px top thickness + 3px front face
    cv.rect(6, 4, 57, 8, C("cedar", 4))
    cv.hline(6, 57, 4, C("cedar", 2))       # outer upper wood outline
    cv.hline(7, 56, 5, C("cedar", 6))       # sunlit 3/4 top bevel of upper plank
    cv.hline(7, 56, 6, C("floorwood", 4))   # warm sunset face upper
    cv.hline(7, 56, 7, C("cedar", 3))       # mid wood grain
    cv.hline(6, 57, 8, C("wood", 2))        # bottom edge of upper slat
    cv.vline(6, 4, 8, C("wood", 1))
    cv.vline(57, 4, 8, C("wood", 1))

    # Lower backrest slat (y=10..13)
    cv.rect(6, 10, 57, 13, C("cedar", 3))
    cv.hline(7, 56, 10, C("cedar", 5))      # top highlight catching light through gap
    cv.hline(7, 56, 11, C("floorwood", 3))
    cv.hline(7, 56, 12, C("cedar", 2))
    cv.hline(6, 57, 13, C("wood", 1))
    cv.vline(6, 10, 13, C("wood", 1))
    cv.vline(57, 10, 13, C("wood", 1))

    # Wood grain knots & iron carriage bolts on backrest
    for gx in (13, 21, 38, 47):
        cv.hline(gx, gx + 3, 6, C("cedar", 5))
        cv.px(gx + 1, 7, C("wood", 3))
        cv.hline(gx + 2, gx + 5, 11, C("cedar", 4))
    for bx in (9, 31, 55):
        cv.px(bx, 6, C("steel", 4))
        cv.px(bx, 11, C("steel", 3))

    # Seat 3/4 horizontal top plane (Class A: y=15..20 -> 6px deep parallel rectangular seat!)
    cv.rect(5, 14, 58, 22, C("wood", 1))
    # Back seat slat (y=15..16)
    cv.hline(6, 57, 15, C("cedar", 4))
    cv.hline(6, 57, 16, C("cedar", 3))
    # Middle seat slat (y=17..18) with slat gap shadow
    cv.hline(6, 57, 17, C("floorwood", 4))
    cv.hline(6, 57, 18, C("cedar", 4))
    for gx in range(8, 56, 4):
        cv.px(gx, 16, C("wood", 2))
        cv.px(gx + 2, 18, C("wood", 2))
    # Front seat slat (y=19..20) + crisp 1px front highlight lip
    cv.hline(6, 57, 19, C("cedar", 5))
    cv.hline(6, 57, 20, C("cedar", 6))
    # Front vertical apron thickness (y=21..22) + eave shadow (y=23)
    cv.hline(6, 57, 21, C("cedar", 2))
    cv.hline(6, 57, 22, C("wood", 2))
    cv.hline(6, 57, 23, C("wood", 0))

    # Subtle weathered grain variations across seat top plane
    for gx, gy in ((14, 15), (24, 17), (36, 19), (44, 15), (50, 18), (18, 19)):
        cv.hline(gx, gx + 3, gy, C("floorwood", 5))
    for bx in (9, 31, 55):
        cv.px(bx, 15, C("kuro", 3))
        cv.px(bx, 19, C("kuro", 3))

    # Center cast-iron under-brace & front leg (x=30..33)
    cv.rect(30, 21, 32, 27, C("kuro", 2))
    cv.vline(30, 21, 27, C("kuro", 4))
    cv.vline(32, 21, 27, C("kuro", 0))
    cv.hline(29, 33, 27, C("kuro", 3))

    # Left & Right cast-iron armrests (3px top bar + scrolled front stanchion + front/rear legs)
    for ax in (5, 55):
        # Armrest 3/4 top bar (y=11..13)
        cv.rect(ax, 11, ax + 3, 13, C("kuro", 3))
        cv.hline(ax, ax + 3, 11, C("steel", 4))   # sunlit top of iron armrest
        cv.hline(ax, ax + 3, 12, C("kuro", 4))
        cv.hline(ax, ax + 3, 13, C("kuro", 1))
        cv.px(ax, 12, C("steel", 5))              # front-left scroll knuckle highlight
        # Front armrest post + scrolled brace down to seat & floor (y=14..27)
        cv.rect(ax, 14, ax + 2, 27, C("kuro", 2))
        cv.vline(ax, 14, 27, C("kuro", 4))
        cv.vline(ax + 2, 14, 27, C("kuro", 0))
        # Decorative iron scroll curve beside post
        s_dir = 1 if ax < 30 else -1
        sx = ax + (3 if s_dir == 1 else -1)
        cv.px(sx, 14, C("kuro", 3))
        cv.px(sx, 15, C("kuro", 2))
        cv.px(sx, 22, C("kuro", 2))
        cv.px(sx, 23, C("kuro", 1))
        # Flanged iron foot
        cv.hline(ax - 1, ax + 3, 27, C("kuro", 3))

    # Lived-in rooftop accent: warm canned coffee & folded paperback resting on right end of seat
    # Folded cream booklet (x=45..50, y=16..19)
    cv.rect(45, 16, 50, 19, C("cream", 5))
    cv.hline(45, 50, 16, C("white", 6))
    cv.hline(45, 50, 19, C("cream", 2))
    cv.hline(46, 49, 17, C("blue", 3))
    cv.px(51, 18, C("wood", 1))
    cv.px(51, 19, C("wood", 1))
    # Tiny red/gold hot coffee can standing beside it (x=51..53, y=13..18)
    cv.rect(51, 14, 53, 18, C("red", 3))
    cv.vline(51, 14, 18, C("red", 4))
    cv.vline(53, 14, 18, C("red", 1))
    cv.hline(51, 53, 13, C("steel", 5))
    cv.hline(51, 53, 16, C("yellow", 4))

    return cv


# ============================================================================
# 2. jp-j19-roof-veg-bed (4x2 = 64x32, Class B)
#    옥상 목재 텃밭 상자(가지·토마토)
# ============================================================================
def gen_roof_veg_bed() -> Canvas:
    cv = Canvas(4, 2)

    # Ground contact shadow
    cv.shadow_rect(4, 28, 61, 31, C("asphalt", 1))

    # Raised wooden planter box (x=3..60, top plane y=11..20, front face y=21..29)
    cv.rect(3, 11, 60, 29, C("wood", 1))

    # Back & side timber rim 3/4 top surfaces (2px thick timber walls)
    cv.rect(4, 11, 59, 12, C("cedar", 4))
    cv.hline(4, 59, 11, C("cedar", 5))
    cv.rect(3, 11, 5, 20, C("cedar", 4))
    cv.vline(3, 11, 20, C("wood", 1))
    cv.vline(4, 12, 19, C("cedar", 5))
    cv.rect(58, 11, 60, 20, C("cedar", 3))
    cv.vline(60, 11, 20, C("wood", 0))

    # Rich furrowed potting soil inside planter (x=6..57, y=13..18)
    cv.rect(6, 13, 57, 18, C("soil", 1))
    for sy in (14, 16, 18):
        cv.hline(6, 57, sy, C("soil", 2))
    for sx in range(8, 56, 5):
        cv.px(sx, 15, C("soil", 3))
        cv.px(sx + 2, 17, C("darkwood", 1))
        cv.px(sx + 1, 13, C("soil", 0))

    # Front timber rim top plane (y=19..20) + 1px front lip highlight
    cv.rect(4, 19, 59, 20, C("cedar", 5))
    cv.hline(4, 59, 20, C("cedar", 6))

    # Front elevation: 2 horizontal cedar planks (y=21..24 and y=25..28)
    cv.rect(4, 21, 59, 24, C("cedar", 3))
    cv.hline(4, 59, 21, C("cedar", 4))
    cv.hline(4, 59, 24, C("wood", 1))
    cv.rect(4, 25, 59, 28, C("cedar", 2))
    cv.hline(4, 59, 25, C("cedar", 3))
    cv.hline(4, 59, 28, C("wood", 1))
    # Damp lower moss & wood grain streaks
    for gx in (10, 19, 35, 48):
        cv.hline(gx, gx + 4, 22, C("floorwood", 4))
        cv.hline(gx + 2, gx + 5, 26, C("wood", 3))
    for mx in (12, 13, 26, 27, 44, 45, 46):
        cv.px(mx, 28, C("moss", 2))
        cv.px(mx, 27, C("moss", 1))

    # Galvanized steel corner & center L-brackets + bolts
    for bx in (3, 30, 57):
        cv.rect(bx, 19, bx + 3, 29, C("steel", 3))
        cv.vline(bx, 19, 29, C("steel", 4))
        cv.vline(bx + 3, 19, 29, C("steel", 1))
        cv.hline(bx, bx + 3, 19, C("steel", 5))
        cv.px(bx + 1, 22, C("steel", 5))
        cv.px(bx + 1, 26, C("steel", 5))

    # --- Zone 1 (Left x=7..24): Staked Tomato Vines ---
    # Green bamboo/coated garden stakes (A-frame + cross tie)
    for sx in (10, 16, 22):
        cv.vline(sx, 2, 16, C("straw", 3))
        cv.vline(sx + 1, 2, 16, C("straw", 1))
        cv.px(sx, 2, C("straw", 5))
    cv.hline(9, 23, 5, C("straw", 2))

    # Multi-layered tomato leaf clusters (2..4px clusters, sunlit top-left)
    tomato_clusters = [
        (11, 8, 4, 3), (16, 6, 4, 3), (21, 9, 4, 3),
        (9, 12, 4, 3), (14, 11, 5, 3), (19, 13, 4, 3),
        (12, 5, 3, 2), (18, 4, 3, 2),
    ]
    for cx, cy, rx, ry in tomato_clusters:
        cv.ellipse_fill(cx, cy, rx, ry, C("foliage", 2))
        cv.ellipse_fill(cx - 0.5, cy - 0.5, rx - 1, ry - 0.8, C("foliage", 4))
        cv.px(int(cx - 1), int(cy - 1), C("foliage", 5))
        cv.px(int(cx + 1), int(cy + 1), C("foliage", 1))

    # Ripe red & orange-red tomatoes with 1px gloss
    tomatoes = [(10, 10, True), (14, 8, True), (18, 11, True), (21, 7, False), (13, 14, True), (20, 14, True)]
    for tx, ty, ripe in tomatoes:
        base_r = "red" if ripe else "orange"
        cv.rect(tx, ty, tx + 2, ty + 2, C(base_r, 3))
        cv.px(tx + 2, ty + 2, C(base_r, 1))
        cv.px(tx, ty, C(base_r, 5))
        cv.px(tx + 1, ty - 1, C("foliage", 4))

    # --- Zone 2 (Center x=26..42): Japanese Eggplants (Nasu) ---
    for sx in (29, 38):
        cv.vline(sx, 3, 16, C("straw", 3))
        cv.vline(sx + 1, 3, 16, C("straw", 1))

    eggplant_leaves = [
        (29, 8, 4, 3), (34, 6, 4, 3), (39, 8, 4, 3),
        (27, 12, 3, 2.5), (34, 11, 4.5, 3), (40, 12, 3.5, 2.5),
    ]
    for cx, cy, rx, ry in eggplant_leaves:
        cv.ellipse_fill(cx, cy, rx, ry, C("midori", 2))
        cv.ellipse_fill(cx - 0.5, cy - 0.5, rx - 1, ry - 0.8, C("foliage", 4))
        cv.px(int(cx - 1), int(cy - 1), C("foliage", 5))

    # Glossy deep-purple hanging eggplants (3px x 5px teardrop cylinders)
    for ex, ey in ((28, 11), (33, 9), (38, 11), (35, 14)):
        cv.rect(ex, ey + 1, ex + 2, ey + 4, C("ink", 1))
        cv.vline(ex, ey + 1, ey + 4, C("pink", 1))       # warm purple lit left edge
        cv.vline(ex + 2, ey + 1, ey + 4, C("ink", 0))    # deep purple shadow right
        cv.px(ex + 1, ey + 5, C("ink", 0))
        cv.px(ex, ey + 2, C("pink", 3))                  # glossy highlight speck
        # Purple-green calyx cap
        cv.hline(ex, ex + 2, ey, C("foliage", 3))
        cv.px(ex + 1, ey - 1, C("foliage", 4))

    # --- Zone 3 (Right x=44..56): Crisp Rows of Leafy Greens (Shiso / Komatsuna) ---
    for row_y in (12, 16):
        for gx in (45, 49, 53):
            cv.ellipse_fill(gx + 1, row_y, 2.6, 2.2, C("foliage", 2))
            cv.px(gx, row_y - 1, C("foliage", 5))
            cv.px(gx + 1, row_y - 1, C("green", 4))
            cv.px(gx + 1, row_y, C("foliage", 4))
            cv.px(gx + 2, row_y, C("green", 3))
            cv.px(gx, row_y + 1, C("foliage", 3))
            cv.px(gx + 2, row_y + 1, C("foliage", 1))

    # Tiny white plastic plant label stuck into soil on right
    cv.rect(43, 14, 44, 17, C("white", 5))
    cv.px(43, 14, C("white", 6))

    return cv


# ============================================================================
# 3. jp-j19-roof-deck-chr (3x3 = 48x48, Class A)
#    옥상 접이식 비치체어·줄무늬 파라솔
# ============================================================================
def gen_roof_deck_chr() -> Canvas:
    cv = Canvas(3, 3)

    # Broad ground shadow cast by parasol & lounge chair
    cv.ellipse_fill(25, 41, 19, 5, C("asphalt", 1), under=True)
    cv.shadow_rect(6, 39, 34, 45, C("pavement", 0))

    # Heavy round concrete/cast-iron parasol base stand (x=25..35, y=36..42) — 3/4 cylinder
    cv.ellipse_fill(30, 40, 5.2, 2.5, C("concrete", 1))
    cv.ellipse_fill(30, 38, 5.2, 2.4, C("concrete", 4))
    cv.hline(27, 33, 37, C("concrete", 5))
    cv.rect(29, 35, 31, 38, C("steel", 2))

    # Parasol steel pole (x=29..30, y=19..37)
    cv.vline(29, 19, 37, C("steel", 5))
    cv.vline(30, 19, 37, C("steel", 2))

    # Folding wooden & striped-canvas rooftop lounge chair (x=5..28, y=23..44)
    # Rear legs (darker, offset higher)
    cv.line(8, 33, 6, 41, C("wood", 2))
    cv.line(9, 33, 7, 41, C("cedar", 2))
    cv.line(23, 33, 25, 41, C("wood", 1))

    # Reclined backrest wood frame (x=7..23, y=22..33)
    cv.rect(7, 22, 23, 33, C("wood", 2))
    cv.hline(8, 22, 22, C("cedar", 5))   # top wooden rail of deck chair
    cv.hline(8, 22, 23, C("cedar", 3))
    cv.vline(7, 23, 33, C("cedar", 4))
    cv.vline(8, 23, 33, C("cedar", 5))
    cv.vline(22, 23, 33, C("cedar", 3))
    cv.vline(23, 23, 33, C("wood", 1))

    # Striped cream-and-navy canvas backrest (x=9..21, y=24..33)
    for x in range(9, 22):
        stripe = ((x - 9) // 3) % 2
        for y in range(24, 34):
            shade = 0 if y > 30 else (1 if y > 26 else 2)
            if stripe == 0:
                cv.px(x, y, C("cream", 3 + shade))
            else:
                cv.px(x, y, C("navy", 2 + shade))

    # Horizontal 3/4 seat sling top plane (Class A: y=33..38 -> 6px deep horizontal seat!)
    cv.rect(8, 33, 26, 39, C("wood", 1))
    for x in range(10, 25):
        stripe = ((x - 9) // 3) % 2
        for y in range(33, 39):
            boost = 1 if y in (34, 35, 38) else 0
            if stripe == 0:
                cv.px(x, y, C("cream", 4 + boost))
            else:
                cv.px(x, y, C("navy", 3 + boost))
    # Front wooden seat crossbar & lip (y=38..40)
    cv.hline(8, 26, 38, C("cedar", 5))
    cv.hline(8, 26, 39, C("cedar", 3))
    cv.hline(8, 26, 40, C("wood", 1))

    # Left & Right wooden armrests (3px horizontal top plane y=30..32)
    for ax in (6, 23):
        cv.rect(ax, 30, ax + 3, 32, C("cedar", 4))
        cv.hline(ax, ax + 3, 30, C("cedar", 6))
        cv.hline(ax, ax + 3, 32, C("wood", 2))
        # Front vertical/folding leg descending to y=44
        cv.rect(ax + 1, 33, ax + 2, 44, C("cedar", 3))
        cv.vline(ax + 1, 33, 44, C("cedar", 5))
        cv.vline(ax + 2, 33, 44, C("wood", 1))

    # Small wooden side table / crate on right holding an iced melon-soda glass (x=33..42, y=34..43)
    cv.rect(33, 35, 42, 39, C("cedar", 5))     # 5px 3/4 table top!
    cv.hline(33, 42, 35, C("wood", 2))
    cv.hline(34, 41, 36, C("cedar", 6))
    cv.hline(33, 42, 39, C("cedar", 6))
    cv.hline(33, 42, 40, C("cedar", 2))
    cv.rect(34, 41, 35, 44, C("wood", 2))
    cv.rect(40, 41, 41, 44, C("wood", 1))
    # Iced drink glass on side table (x=37..39, y=32..37)
    cv.rect(37, 33, 39, 37, C("green", 4))
    cv.vline(37, 33, 37, C("glass", 6))
    cv.hline(37, 39, 33, C("white", 6))
    cv.px(39, 31, C("red", 4))                 # tiny red drinking straw
    cv.px(39, 32, C("red", 4))

    # Large 3/4 tilted octagonal Cream-and-Navy Patio Parasol Canopy (x=8..44, y=2..21)
    cx, cy = 27.0, 10.5
    rx, ry = 17.5, 8.5
    apex_x, apex_y = 26.0, 7.5
    for y in range(2, 22):
        for x in range(8, 45):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Slight octagonal facet modulation
            r2 = nx * nx + ny * ny + 0.06 * abs(nx * ny)
            if r2 <= 1.0:
                ang = math.atan2((y - apex_y) * 1.45, x - apex_x)
                sector = int(math.floor((ang + math.pi) / (math.pi / 4.0))) % 8
                # Top-left illumination gradient
                light_dot = -(x - apex_x) * 0.045 - (y - apex_y) * 0.075
                tier = 2 if light_dot > 0.25 else (1 if light_dot > -0.25 else 0)
                if r2 >= 0.87:
                    # Outer outline of canopy
                    cv.px(x, y, C("navy", 0) if sector % 2 == 1 else C("cream", 1))
                else:
                    if sector % 2 == 0:
                        cv.px(x, y, C("cream", 4 + tier))
                    else:
                        cv.px(x, y, C("navy", 2 + tier))

    # Scalloped front valence flaps along lower rim of parasol (y=18..21)
    for x in range(11, 43):
        nx = (x - cx) / rx
        if abs(nx) <= 0.92:
            rim_y = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
            flap_idx = ((x - 11) // 4) % 2
            flap_drop = 2 if ((x - 11) % 4) in (1, 2) else 1
            col_main = C("cream", 4) if flap_idx == 0 else C("navy", 3)
            col_edge = C("cream", 1) if flap_idx == 0 else C("navy", 0)
            for dy in range(1, flap_drop + 1):
                cv.px(x, rim_y + dy - 1, col_main)
            cv.px(x, rim_y + flap_drop, col_edge)

    # Rib seams radiating subtly from finial cap
    for ang_deg in (20, 65, 115, 160, 205, 250, 295, 340):
        rad = math.radians(ang_deg)
        for step in range(2, 15):
            rx_p = int(round(apex_x + math.cos(rad) * step * 1.1))
            ry_p = int(round(apex_y + math.sin(rad) * step * 0.52))
            if 0 <= rx_p < cv.w and 0 <= ry_p < cv.h and cv.get_a(rx_p, ry_p) == 255:
                if step % 3 == 0:
                    cv.px(rx_p, ry_p, C("navy", 1))

    # Wooden/brass finial cap at parasol apex (25..27, 6..8)
    cv.rect(25, 6, 27, 8, C("cedar", 4))
    cv.px(25, 6, C("cedar", 6))
    cv.px(26, 6, C("cedar", 6))
    cv.px(27, 8, C("wood", 1))

    return cv


# ============================================================================
# 4. jp-j19-roof-sheet-ln (4x3 = 64x48, Class A)
#    옥상 바람에 펄럭이는 흰 시트 빨래줄
# ============================================================================
def gen_roof_sheet_ln() -> Canvas:
    cv = Canvas(4, 3)

    # Ground shadows for left/right concrete post blocks, laundry basket, and billowing sheets
    cv.shadow_rect(4, 41, 13, 45, C("asphalt", 1))
    cv.shadow_rect(52, 41, 61, 45, C("asphalt", 1))
    cv.shadow_rect(13, 40, 52, 44, C("asphalt", 1))

    # Helper to draw 3/4 concrete monohoshi anchor block (Class A: 4px top plane + front face)
    def draw_anchor_block(bx: int, by: int) -> None:
        cv.rect(bx, by, bx + 7, by + 8, C("concrete", 1))
        # 4px rectangular 3/4 top plane
        cv.rect(bx + 1, by + 1, bx + 6, by + 3, C("concrete", 5))
        cv.hline(bx + 1, bx + 6, by + 3, C("concrete", 6))
        # Front vertical face
        cv.rect(bx + 1, by + 4, bx + 6, by + 7, C("concrete", 3))
        cv.vline(bx + 1, by + 4, by + 7, C("concrete", 4))
        cv.vline(bx + 6, by + 4, by + 7, C("concrete", 2))

    # Rear left/right post bases (slightly higher for 3/4 depth) & front post bases
    draw_anchor_block(3, 35)
    draw_anchor_block(53, 35)

    # Left & Right galvanized steel dual-upright 3/4 T-frame clothesline posts
    for is_left, bx in ((True, 3), (False, 53)):
        back_x = bx + 2
        front_x = bx + 5
        # Rear upright pole rising to back clothesline (y=6..36, darker steel for depth)
        cv.vline(back_x, 6, 36, C("steel", 3))
        cv.vline(back_x + 1, 6, 36, C("steel", 1))
        # 3/4 angled top steel crossbar connecting back hook (y=6) to front hook (y=12)
        cv.line(back_x, 6, front_x, 12, C("steel", 5))
        cv.line(back_x + 1, 6, front_x + 1, 12, C("steel", 2))
        cv.rect(back_x - 1, 5, back_x + 1, 7, C("steel", 4))
        cv.px(back_x - 1, 5, C("steel", 6))

    # Back clothesline wire (y=7)
    cv.hline(6, 55, 7, C("steel", 3))

    # --- Back Sheet (x=18..49, y=7..31): Cool-white sheet in background depth ---
    for y in range(7, 32):
        # Gentle breeze drift to the right toward bottom
        drift = int(round(((y - 7) / 24.0) ** 1.6 * 4.0))
        x_start = 19 + drift // 2
        x_end = 47 + drift
        for x in range(x_start, x_end + 1):
            wave = math.sin((x - 19) * 0.42 - (y - 7) * 0.14)
            hem_y = 30 + int(round(math.sin(x * 0.35) * 1.2))
            if y > hem_y:
                continue
            if x in (x_start, x_end) or y == hem_y or y == 7:
                cv.px(x, y, C("coolwhite", 0))
            elif y <= 9:
                cv.px(x, y, C("coolwhite", 4))
            else:
                idx = 3 if wave > 0.35 else (2 if wave > -0.35 else 1)
                cv.px(x, y, C("coolwhite", idx))

    # Front clothesline wire (y=13) + front upright steel poles in foreground
    for bx in (3, 53):
        front_x = bx + 5
        cv.vline(front_x - 1, 12, 37, C("steel", 2))
        cv.vline(front_x, 12, 37, C("steel", 5))
        cv.vline(front_x + 1, 12, 37, C("steel", 1))
        cv.rect(front_x - 1, 11, front_x + 1, 13, C("steel", 5))
        cv.px(front_x - 1, 11, C("steel", 6))
    cv.hline(9, 57, 13, C("steel", 4))

    # --- Front Sheet 1 (Wide crisp white bedsheet, x=11..35, y=13..38) ---
    for y in range(13, 39):
        t = (y - 13) / 25.0
        # Billowing forward-right belly curve
        drift = int(round(math.sin(t * math.pi * 0.85) * 3.2 + t * 2.0))
        xs = 11 + (drift // 2)
        xe = 33 + drift
        for x in range(xs, xe + 1):
            hem_y = 36 + int(round(math.sin((x - 11) * 0.38) * 1.5))
            if y > hem_y:
                continue
            fold = math.sin((x - xs) * 0.48 - t * 2.1)
            if x in (xs, xe) or y == hem_y:
                cv.px(x, y, C("white", 1))
            elif y == 13:
                cv.px(x, y, C("white", 6))  # sunlit top fold over wire!
            elif y == 14:
                cv.px(x, y, C("white", 5))
            elif y == 16:
                # Folded-over sheet cuff shadow line
                cv.px(x, y, C("coolwhite", 2))
            else:
                # Sunlit upper-left billow + soft vertical breeze pleats
                sun_bias = 0.35 * (1.0 - t) + 0.2 * (1.0 - (x - xs) / max(1, xe - xs))
                val = fold * 0.65 + sun_bias
                if val > 0.55:
                    cv.px(x, y, C("white", 6))
                elif val > 0.15:
                    cv.px(x, y, C("white", 5))
                elif val > -0.25:
                    cv.px(x, y, C("white", 4))
                else:
                    cv.px(x, y, C("coolwhite", 3))

    # --- Front Sheet 2 (Crisp pillowcase / smaller towel-sheet, x=38..52, y=13..34) ---
    for y in range(13, 35):
        t = (y - 13) / 21.0
        drift = int(round(math.sin(t * math.pi * 0.8) * 2.5 + t * 2.0))
        xs = 38 + (drift // 2)
        xe = 50 + drift
        for x in range(xs, xe + 1):
            hem_y = 32 + int(round(math.cos((x - 38) * 0.45) * 1.4))
            if y > hem_y:
                continue
            fold = math.sin((x - xs) * 0.55 - t * 1.8)
            if x in (xs, xe) or y == hem_y:
                cv.px(x, y, C("white", 1))
            elif y in (13, 14):
                cv.px(x, y, C("white", 6))
            elif y in (29, 30):
                # Subtle pastel blue woven stripe near towel hem
                cv.px(x, y, C("blue", 4) if fold >= 0 else C("blue", 3))
            else:
                if fold > 0.25:
                    cv.px(x, y, C("white", 6))
                elif fold > -0.25:
                    cv.px(x, y, C("white", 5))
                else:
                    cv.px(x, y, C("coolwhite", 3))

    # Colorful Japanese plastic clothespins clipping sheets to front & back lines
    for px_pin, ramp_pin in ((13, "red"), (22, "blue"), (31, "yellow"), (40, "red"), (48, "blue")):
        cv.vline(px_pin, 11, 14, C(ramp_pin, 4))
        cv.px(px_pin, 11, C(ramp_pin, 5))
    for px_pin, ramp_pin in ((21, "teal"), (33, "orange"), (45, "teal")):
        cv.vline(px_pin, 5, 8, C(ramp_pin, 3))

    # Sky-blue plastic laundry basket resting beside left post (x=12..22, y=37..44) — 3/4 rim + mesh body
    cv.shadow_rect(13, 43, 23, 45, C("pavement", 0))
    cv.rect(13, 39, 21, 44, C("blue", 3))
    cv.vline(13, 39, 44, C("blue", 1))
    cv.vline(21, 39, 44, C("blue", 1))
    cv.hline(13, 21, 44, C("blue", 1))
    # Basket mesh holes
    for mx in (15, 17, 19):
        cv.px(mx, 41, C("blue", 1))
        cv.px(mx, 43, C("blue", 2))
    # Folded white towel peeking inside 3/4 basket opening (y=37..39)
    cv.rect(12, 37, 22, 39, C("blue", 4))
    cv.hline(12, 22, 37, C("blue", 5))
    cv.hline(14, 20, 38, C("white", 5))
    cv.hline(12, 22, 39, C("blue", 5))

    return cv


# ============================================================================
# 5. jp-j19-roof-vending-b (2x3 = 32x48, Class A)
#    옥상 휴게코너 빈티지 파란 음료 자판기
# ============================================================================
def gen_roof_vending_b() -> Canvas:
    cv = Canvas(2, 3)

    # Ground contact shadow
    cv.shadow_rect(4, 43, 29, 46, C("asphalt", 1))

    # Strict Class A cabinet (x=4..27, y=3..45) — 100% vertical left/right walls, zero side face!
    cv.rect(4, 3, 27, 44, C("navy", 0))

    # 3/4 Parallel Rectangular Top Roof Plane (y=3..9 -> 7px deep top plane!)
    cv.rect(5, 4, 26, 8, C("blue", 4))
    # Slight rooftop sun-faded weathering patch on top roof
    cv.rect(7, 5, 19, 7, C("blue", 5))
    cv.hline(9, 16, 5, C("coolwhite", 4))
    cv.hline(5, 26, 9, C("coolwhite", 4))    # 1px crisp front roof edge highlight
    cv.hline(5, 26, 10, C("navy", 1))        # 1px eave seam shadow

    # Front cabinet body in nostalgic sun-faded Japanese vending blue (y=11..43)
    cv.rect(5, 11, 26, 43, C("blue", 3))
    cv.vline(5, 11, 43, C("blue", 4))        # lit left bezel
    cv.vline(26, 11, 43, C("blue", 1))       # shaded right bezel
    cv.hline(5, 26, 43, C("blue", 1))

    # Illuminated Glass Sample Display Window (x=7..24, y=12..25)
    cv.box_outline(6, 12, 25, 25, C("steel", 1))
    cv.rect(7, 13, 24, 24, C("cream", 6))    # warm fluorescent backlit interior
    cv.hline(7, 24, 13, C("coolwhite", 4))
    cv.hline(7, 24, 19, C("steel", 4))       # middle shelf divider

    # Tier 1 miniature beverage cans (y=14..17) + hot/cold button bar (y=18)
    tier1_cans = [
        (8, "red", 3),     # cola
        (11, "green", 3),  # green tea
        (14, "orange", 4), # orange juice
        (17, "blue", 4),   # sports drink
        (20, "wood", 4),   # canned coffee
        (23, "white", 5),  # milk tea (1px slim)
    ]
    for cx_can, r_name, r_idx in tier1_cans:
        w_can = 1 if cx_can == 23 else 2
        cv.rect(cx_can, 14, cx_can + w_can - 1, 17, C(r_name, r_idx))
        cv.px(cx_can, 14, C("white", 6))
    # Cold blue ("つめたい") & Hot red ("あたたかい") selection button strip
    cv.hline(7, 17, 18, C("blue", 4))
    cv.hline(18, 24, 18, C("red", 4))

    # Tier 2 miniature beverage cans/bottles (y=20..23) + button bar (y=24)
    tier2_cans = [
        (8, "blue", 4),
        (11, "white", 4),
        (14, "teal", 4),
        (17, "yellow", 4),
        (20, "red", 4),
        (23, "wood", 3),
    ]
    for cx_can, r_name, r_idx in tier2_cans:
        w_can = 1 if cx_can == 23 else 2
        cv.rect(cx_can, 20, cx_can + w_can - 1, 23, C(r_name, r_idx))
        cv.px(cx_can, 20, C("white", 6))
    cv.hline(7, 15, 24, C("blue", 4))
    cv.hline(16, 24, 24, C("red", 4))

    # Subtle diagonal glass reflection streak on display window
    cv.px(8, 13, C("white", 6))
    cv.px(9, 13, C("white", 6))

    # Middle decorative white wave stripe (x=6..16, y=27..33)
    cv.rect(6, 27, 16, 33, C("coolwhite", 5))
    cv.hline(6, 16, 27, C("white", 6))
    cv.hline(7, 15, 30, C("blue", 4))
    cv.hline(8, 16, 31, C("teal", 4))
    cv.hline(6, 16, 33, C("coolwhite", 2))

    # Coin/Bill Validator Control Panel (x=18..25, y=27..35)
    cv.rect(18, 27, 25, 35, C("steel", 2))
    cv.box_outline(18, 27, 25, 35, C("steel", 1))
    cv.rect(19, 28, 21, 29, C("kuro", 0))
    cv.px(20, 28, C("green", 4))             # glowing 7-seg price LED
    cv.hline(22, 24, 30, C("steel", 5))      # bill acceptor slot
    cv.px(20, 31, C("steel", 6))             # silver coin slot
    cv.rect(19, 33, 21, 34, C("kuro", 1))    # coin return cup

    # Lower recessed drink pickup flap (x=7..19, y=36..41)
    cv.box_outline(7, 36, 19, 41, C("navy", 1))
    cv.rect(8, 37, 18, 40, C("kuro", 2))
    cv.hline(8, 18, 37, C("kuro", 0))        # recessed top shadow
    cv.hline(9, 17, 39, C("steel", 3))       # push bar highlight

    # Lower louver vent on right (x=21..24, y=38..41)
    for vy in (38, 40):
        cv.hline(21, 24, vy, C("navy", 1))
        cv.hline(21, 24, vy + 1, C("blue", 4))

    # Heavy rubber leveling feet at y=44..45
    cv.rect(6, 44, 9, 45, C("kuro", 1))
    cv.rect(22, 44, 25, 45, C("kuro", 1))

    return cv


# ============================================================================
# 6. jp-j19-roof-flower-bd (4x2 = 64x32, Class B)
#    옥상 콘크리트 화단(코스모스·메리골드)
# ============================================================================
def gen_roof_flower_bd() -> Canvas:
    cv = Canvas(4, 2)

    # Ground contact shadow
    cv.shadow_rect(4, 28, 61, 31, C("asphalt", 1))

    # Long precast grey concrete rooftop planter box (x=3..60, y=11..29)
    cv.rect(3, 11, 60, 29, C("concrete", 0))

    # Concrete rim 3/4 top ledges (3px side thickness, 2px back/front thickness)
    cv.rect(4, 12, 59, 13, C("concrete", 4))
    cv.hline(4, 59, 11, C("concrete", 5))
    cv.rect(4, 12, 6, 20, C("concrete", 4))
    cv.rect(57, 12, 59, 20, C("concrete", 3))

    # Dark soil bed inside trough (x=7..56, y=14..18)
    cv.rect(7, 14, 56, 18, C("soil", 1))
    cv.hline(7, 56, 15, C("soil", 2))

    # Front concrete ledge top + bright bevel (y=19..20)
    cv.rect(4, 19, 59, 20, C("concrete", 5))
    cv.hline(4, 59, 20, C("concrete", 6))

    # Precast concrete front wall (y=21..28) with panel joints, weep slots & moss
    cv.rect(4, 21, 59, 28, C("concrete", 3))
    cv.hline(4, 59, 21, C("concrete", 2))
    cv.hline(4, 59, 22, C("concrete", 4))
    cv.hline(4, 59, 27, C("concrete", 2))
    cv.hline(4, 59, 28, C("concrete", 1))
    # Precast expansion seams at x=22 and x=41
    for jx in (22, 41):
        cv.vline(jx, 19, 28, C("concrete", 1))
        cv.vline(jx + 1, 21, 28, C("concrete", 4))
    # Weep holes & moss streaks
    for wx in (13, 31, 50):
        cv.rect(wx, 26, wx + 1, 27, C("concrete", 0))
        cv.px(wx, 28, C("moss", 2))
        cv.px(wx + 1, 28, C("moss", 1))

    # --- Lush Layered Foliage Mound + Feathery Cosmos Fern Leaves (y=6..18) ---
    foliage_mounds = [
        (8, 12, 3.8, 3.2), (14, 10, 4.2, 3.6), (20, 11, 4.0, 3.4),
        (26, 12, 4.2, 3.2), (32, 9, 4.4, 3.8), (38, 11, 4.0, 3.4),
        (44, 10, 4.2, 3.5), (50, 11, 4.0, 3.4), (55, 13, 3.6, 3.0),
    ]
    for cx_f, cy_f, rx_f, ry_f in foliage_mounds:
        cv.ellipse_fill(cx_f, cy_f, rx_f, ry_f, C("foliage", 1))
        cv.ellipse_fill(cx_f - 0.5, cy_f - 0.5, rx_f - 0.9, ry_f - 0.8, C("foliage", 3))
        cv.px(int(cx_f - 1), int(cy_f - 1), C("foliage", 5))
        cv.px(int(cx_f + 1), int(cy_f), C("green", 3))

    # Airy cosmos stems & feathery fern leaflets swaying right in rooftop breeze
    cosmos_stems = [(9, 4), (15, 6), (20, 2), (27, 6), (32, 2), (38, 5), (43, 3), (49, 6), (54, 4)]
    for sx, top_y in cosmos_stems:
        cv.line(sx, 13, sx + 2, top_y + 1, C("foliage", 3))
        cv.px(sx - 1, top_y + 3, C("foliage", 4))
        cv.px(sx + 2, top_y + 4, C("green", 4))
        cv.px(sx, top_y + 2, C("foliage", 5))
        cv.px(sx + 3, top_y + 5, C("foliage", 2))

    # Breezy Cosmos Blossoms in natural organic clusters (varied sizes + buds, y=1..12)
    cosmos_blooms = [
        (11, 4, "pink", 4, True), (16, 7, "white", 6, False), (22, 3, "pink", 5, True),
        (28, 7, "pink", 3, False), (34, 3, "white", 6, True), (39, 6, "pink", 4, True),
        (45, 3, "pink", 5, True), (50, 7, "white", 6, False), (55, 4, "pink", 4, True),
        (7, 9, "pink", 5, False), (18, 9, "pink", 4, False), (25, 10, "white", 6, False),
        (35, 8, "pink", 5, False), (43, 9, "white", 5, False), (53, 9, "pink", 3, False),
    ]
    for bx, by, r_name, r_idx, large in cosmos_blooms:
        sh = C("pink", max(2, r_idx - 2)) if r_name == "pink" else C("pink", 3)
        hi = C(r_name, r_idx)
        cv.px(bx - 1, by, hi)
        cv.px(bx, by - 1, hi)
        cv.px(bx + 1, by, sh)
        cv.px(bx, by + 1, sh)
        if large:
            cv.px(bx - 1, by - 1, hi)
            cv.px(bx + 1, by - 1, hi)
            cv.px(bx - 1, by + 1, sh)
            cv.px(bx + 1, by + 1, sh)
        cv.px(bx, by, C("yellow", 4))

    # --- Front/Lower Layer: Dense Bright Orange & Golden Marigolds spilling over front lip ---
    marigolds = [
        (9, 15, "orange", 4), (13, 17, "yellow", 4), (17, 14, "orange", 3),
        (21, 18, "orange", 4), (25, 15, "yellow", 5), (29, 17, "orange", 4),
        (33, 14, "orange", 3), (37, 18, "yellow", 4), (41, 15, "orange", 5),
        (45, 17, "orange", 3), (49, 15, "yellow", 4), (53, 17, "orange", 4),
        (15, 19, "orange", 4), (31, 19, "yellow", 4), (47, 19, "orange", 4),  # spilling onto concrete lip!
    ]
    for mx, my, r_name, r_idx in marigolds:
        # Plump 3x3 ruffled marigold pom-pom
        cv.rect(mx - 1, my - 1, mx + 1, my + 1, C(r_name, max(2, r_idx - 1)))
        cv.px(mx - 1, my - 1, C(r_name, min(5, r_idx + 1)))
        cv.px(mx, my - 1, C(r_name, min(5, r_idx + 1)))
        cv.px(mx - 1, my, C(r_name, r_idx))
        cv.px(mx, my, C("orange", 5) if r_name == "yellow" else C("yellow", 4))
        cv.px(mx + 1, my + 1, C(r_name, max(1, r_idx - 2)))
        # Tiny dark-green leaf tuck underneath
        cv.px(mx - 1, my + 2, C("foliage", 1))
        cv.px(mx + 1, my + 2, C("foliage", 2))

    return cv


# ============================================================================
# 7. jp-j19-roof-locker-cb (3x3 = 48x48, Class A)
#    옥상 공구·청소용 철제 보관 캐비닛
# ============================================================================
def gen_roof_locker_cb() -> Canvas:
    cv = Canvas(3, 3)

    # Ground contact shadow
    cv.shadow_rect(7, 42, 44, 46, C("asphalt", 1))

    # Strict Class A steel locker cabinet (x=6..39, y=4..44) — vertical left/right walls, zero side face
    # Overhanging galvanized-beige roof cap (x=5..40, y=4..11 -> 8px deep parallel rectangular 3/4 top!)
    cv.rect(5, 4, 40, 12, C("stone", 1))
    cv.rect(6, 5, 39, 10, C("cream", 4))
    cv.hline(6, 39, 5, C("cream", 5))
    # Standing-seam ribs across top roof slab
    for rx in (12, 22, 32):
        cv.vline(rx, 5, 10, C("cream", 5))
        cv.vline(rx + 1, 5, 10, C("cream", 2))
    # Subtle weathered rain/rust speck on roof
    cv.hline(27, 30, 7, C("cream", 3))
    cv.px(29, 7, C("cha", 4))
    # 1px bright front roof overhang edge (y=11) + 2px crisp eave shadow (y=12..13)
    cv.hline(6, 39, 11, C("cream", 6))
    cv.rect(6, 12, 40, 42, C("stone", 0))
    cv.rect(7, 12, 38, 13, C("stone", 1))

    # Front cabinet body frame (x=7..38, y=14..41)
    cv.rect(7, 14, 38, 41, C("cream", 3))
    cv.vline(7, 14, 41, C("cream", 4))
    cv.vline(38, 14, 41, C("cream", 1))
    cv.hline(7, 38, 41, C("stone", 2))

    # Left Door (x=9..22, y=15..39) & Right Door (x=23..36, y=15..39)
    for dx0, dx1 in ((9, 21), (24, 36)):
        cv.box_outline(dx0, 15, dx1, 39, C("stone", 2))
        cv.rect(dx0 + 1, 16, dx1 - 1, 38, C("cream", 3))
        cv.vline(dx0 + 1, 16, 38, C("cream", 4))
        cv.hline(dx0 + 1, dx1 - 1, 16, C("cream", 4))
        # Upper stamped louvered vents (y=17..22)
        for ly in (17, 19, 21):
            cv.hline(dx0 + 3, dx1 - 3, ly, C("stone", 1))
            cv.hline(dx0 + 3, dx1 - 3, ly + 1, C("cream", 5))
        # Lower stamped louvered vents (y=34..37)
        for ly in (34, 36):
            cv.hline(dx0 + 3, dx1 - 3, ly, C("stone", 1))
            cv.hline(dx0 + 3, dx1 - 3, ly + 1, C("cream", 5))

    # Center vertical door split seam (x=22..23)
    cv.vline(22, 14, 40, C("stone", 1))
    cv.vline(23, 14, 40, C("cream", 4))

    # Green/white safety first-aid / maintenance decal on left door (x=12..16, y=25..28)
    cv.rect(12, 25, 16, 28, C("white", 5))
    cv.hline(13, 15, 26, C("green", 3))
    cv.vline(14, 25, 27, C("green", 3))

    # Center steel hasp plate + gleaming Brass Padlock (x=20..25, y=25..31)
    cv.rect(20, 26, 25, 28, C("steel", 3))
    cv.hline(20, 25, 26, C("steel", 5))
    # Padlock shackle
    cv.hline(22, 23, 25, C("steel", 5))
    cv.px(22, 26, C("steel", 4))
    cv.px(23, 26, C("steel", 2))
    # Brass padlock body (x=21..24, y=28..31)
    cv.rect(21, 28, 24, 31, C("yellow", 3))
    cv.vline(21, 28, 31, C("yellow", 5))
    cv.hline(21, 24, 28, C("yellow", 5))
    cv.px(23, 29, C("yellow", 1))            # keyhole
    cv.px(23, 30, C("yellow", 1))

    # Subtle weathered rust streak at lower-right cabinet seam
    cv.px(35, 39, C("cha", 3))
    cv.px(35, 40, C("cha", 2))
    cv.px(10, 40, C("cha", 3))

    # Short steel leg blocks elevating cabinet off wet roof slab (y=42..44)
    cv.rect(8, 42, 11, 44, C("steel", 2))
    cv.vline(8, 42, 44, C("steel", 4))
    cv.rect(34, 42, 37, 44, C("steel", 2))
    cv.vline(34, 42, 44, C("steel", 4))

    # Rooftop janitor detail: wooden deck scrub broom leaning neatly in front-right (x=38..43, y=24..45)
    cv.line(41, 24, 39, 42, C("cedar", 5))
    cv.line(42, 24, 40, 42, C("wood", 2))
    # Brush head block + straw bristles at base (x=37..43, y=42..45)
    cv.rect(37, 42, 43, 43, C("cedar", 4))
    cv.hline(37, 43, 42, C("cedar", 6))
    cv.rect(37, 44, 43, 45, C("straw", 4))
    cv.hline(37, 43, 45, C("straw", 2))
    cv.px(38, 44, C("straw", 5))
    cv.px(41, 44, C("straw", 3))

    return cv


# ============================================================================
# 8. jp-j19-roof-picnic-tb (4x2 = 64x32, Class A)
#    옥상 접이식 피크닉 테이블·캔음료
# ============================================================================
def gen_roof_picnic_tb() -> Canvas:
    cv = Canvas(4, 2)

    # Ground contact shadow under table & attached left/right stools
    cv.shadow_rect(5, 25, 16, 29, C("asphalt", 1))
    cv.shadow_rect(18, 25, 46, 29, C("asphalt", 1))
    cv.shadow_rect(48, 25, 59, 29, C("asphalt", 1))

    # Folding aluminum under-frame stretcher bars connecting stools to center table (y=23..24)
    cv.hline(12, 51, 23, C("steel", 3))
    cv.hline(12, 51, 24, C("steel", 1))

    # --- Left & Right Attached Folding Bench Stools (x=4..15 and x=48..59, y=12..27) ---
    for sx0, sx1 in ((4, 15), (48, 59)):
        # Rear tubular aluminum U-legs (higher & darker)
        cv.vline(sx0 + 2, 18, 25, C("steel", 2))
        cv.vline(sx1 - 2, 18, 25, C("steel", 1))
        cv.px(sx0 + 2, 25, C("kuro", 1))
        cv.px(sx1 - 2, 25, C("kuro", 1))
        # Front tubular aluminum U-legs (lower & brighter)
        cv.vline(sx0 + 1, 19, 27, C("steel", 4))
        cv.vline(sx0 + 2, 19, 27, C("steel", 2))
        cv.vline(sx1 - 2, 19, 27, C("steel", 4))
        cv.vline(sx1 - 1, 19, 27, C("steel", 2))
        cv.rect(sx0 + 1, 27, sx0 + 2, 27, C("kuro", 1))
        cv.rect(sx1 - 2, 27, sx1 - 1, 27, C("kuro", 1))

        # Stool 3/4 rectangular seat top plane (Class A: y=12..17 -> 6px deep parallel seat!)
        cv.rect(sx0, 12, sx1, 19, C("steel", 1))
        cv.rect(sx0 + 1, 13, sx1 - 1, 16, C("tile", 5))
        cv.hline(sx0 + 1, sx1 - 1, 13, C("tile", 6))
        cv.hline(sx0 + 1, sx1 - 1, 15, C("tile", 4))     # aluminum slat groove
        cv.hline(sx0 + 1, sx1 - 1, 17, C("coolwhite", 5))# 1px extruded aluminum front rim
        cv.hline(sx0 + 1, sx1 - 1, 18, C("steel", 3))    # front apron skirt

    # --- Center Folding Aluminum Tabletop (x=18..45, y=4..18) ---
    # Rear table legs (y=18..25)
    cv.vline(21, 18, 25, C("steel", 2))
    cv.vline(42, 18, 25, C("steel", 1))
    # Diagonal folding braces
    cv.line(22, 19, 27, 23, C("steel", 2))
    cv.line(41, 19, 36, 23, C("steel", 2))
    # Front table legs (y=18..28)
    for lx in (20, 42):
        cv.vline(lx, 18, 27, C("steel", 5))
        cv.vline(lx + 1, 18, 27, C("steel", 2))
        cv.hline(lx, lx + 1, 28, C("kuro", 1))

    # Tabletop 3/4 parallel rectangular surface (Class A: y=4..15 -> 12px deep top plane!)
    cv.rect(18, 4, 45, 18, C("steel", 1))
    cv.rect(19, 5, 44, 14, C("coolwhite", 3))
    # Extruded horizontal brushed-aluminum slats + center folding hinge line
    for sy_slat in (6, 9, 12):
        cv.hline(20, 43, sy_slat, C("coolwhite", 4))
    for sy_groove in (8, 11):
        cv.hline(20, 43, sy_groove, C("coolwhite", 2))
    cv.box_outline(19, 5, 44, 14, C("coolwhite", 5))
    cv.vline(31, 5, 14, C("steel", 3))
    cv.vline(32, 5, 14, C("coolwhite", 5))
    # 1px bright front bevel (y=15) + 2px aluminum apron (y=16..17) + under-shadow (y=18)
    cv.hline(19, 44, 15, C("white", 6))
    cv.hline(19, 44, 16, C("steel", 4))
    cv.hline(19, 44, 17, C("steel", 2))
    cv.hline(19, 44, 18, C("kuro", 1))

    # --- Tabletop Props: Red Stainless Thermos + Cup + Two Soda Cans ---
    # 1) Upright Thermos Flask (x=22..25, y=2..11) + subtle contact shadow
    cv.hline(25, 26, 11, C("coolwhite", 1))
    cv.rect(22, 4, 25, 11, C("red", 3))
    cv.vline(22, 4, 11, C("red", 4))
    cv.vline(23, 4, 11, C("red", 5))
    cv.vline(25, 4, 11, C("red", 1))
    cv.hline(22, 25, 8, C("steel", 5))                   # stainless band
    # Domed stainless stopper/lid top (y=2..3)
    cv.rect(22, 2, 25, 3, C("steel", 5))
    cv.hline(22, 24, 2, C("white", 6))
    cv.px(25, 3, C("steel", 3))
    # Tiny poured thermos cup beside it (x=27..29, y=8..11)
    cv.rect(27, 8, 29, 11, C("red", 4))
    cv.px(29, 9, C("red", 2))
    cv.px(29, 10, C("red", 2))
    cv.hline(27, 29, 8, C("cream", 6))                   # hot tea inside cup

    # 2) Soda Can 1 — Melon cream soda (x=35..37, y=6..11)
    cv.px(38, 11, C("coolwhite", 1))
    cv.rect(35, 7, 37, 11, C("green", 3))
    cv.vline(35, 7, 11, C("green", 5))
    cv.vline(37, 7, 11, C("green", 1))
    cv.px(36, 9, C("white", 6))                          # label logo dot
    cv.hline(35, 37, 6, C("steel", 6))                   # silver pull-tab top

    # 3) Soda Can 2 — Blue cider / cola can (x=39..41, y=8..13)
    cv.px(42, 13, C("coolwhite", 1))
    cv.rect(39, 9, 41, 13, C("blue", 3))
    cv.vline(39, 9, 13, C("blue", 5))
    cv.vline(41, 9, 13, C("blue", 1))
    cv.px(40, 11, C("white", 6))
    cv.hline(39, 41, 8, C("steel", 6))

    return cv


# ============================================================================
# 9. jp-j19-roof-bbq-grill (3x2 = 48x32, Class A)
#    옥상 소형 바비큐 그릴·숯 양동이
# ============================================================================
def gen_roof_bbq_grill() -> Canvas:
    cv = Canvas(3, 2)

    # Ground contact shadows under BBQ grill stand & charcoal bucket
    cv.shadow_rect(5, 26, 31, 30, C("asphalt", 1))
    cv.shadow_rect(34, 26, 46, 30, C("asphalt", 1))

    # --- Portable Japanese Rooftop Charcoal BBQ Grill Stand (x=4..31, y=4..29) ---
    # Rear angled steel legs (y=19..26)
    cv.line(9, 19, 7, 26, C("steel", 2))
    cv.line(26, 19, 28, 26, C("steel", 1))
    # Lower wire shelf connecting legs (y=24)
    cv.hline(7, 28, 24, C("steel", 3))
    cv.hline(8, 27, 23, C("steel", 2))

    # Front angled tubular steel legs (y=19..29) with red rubber safety tips
    cv.line(7, 19, 5, 28, C("steel", 5))
    cv.line(8, 19, 6, 28, C("steel", 2))
    cv.rect(5, 28, 6, 29, C("red", 3))

    cv.line(27, 19, 29, 28, C("steel", 4))
    cv.line(28, 19, 30, 28, C("steel", 2))
    cv.rect(29, 28, 30, 29, C("red", 2))

    # Side wire carry handles (x=3..4 and x=31..32, y=11..14)
    cv.box_outline(3, 11, 5, 14, C("steel", 4))
    cv.box_outline(30, 11, 32, 14, C("steel", 3))

    # Firebowl 3/4 rectangular top plane (Class A: x=5..30, y=4..13 -> 10px deep rectangular top!)
    cv.rect(5, 4, 30, 20, C("midori", 0))
    # Outer stainless grate bezel
    cv.box_outline(6, 5, 29, 13, C("steel", 5))
    # Dark charcoal bed inside firebowl (x=7..28, y=6..12)
    cv.rect(7, 6, 28, 12, C("kuro", 0))
    for cx_c, cy_c in ((9, 7), (13, 10), (17, 7), (21, 11), (25, 8), (11, 11), (23, 7)):
        cv.rect(cx_c, cy_c, cx_c + 2, cy_c + 1, C("kuro", 2))
    # Glowing orange-red charcoal embers deep under grate
    embers = [
        (10, 8, "red", 3), (11, 8, "red", 4), (12, 9, "orange", 4), (13, 8, "yellow", 5),
        (14, 9, "orange", 5), (15, 7, "red", 4), (16, 10, "orange", 4), (17, 9, "yellow", 4),
        (18, 9, "orange", 5), (19, 10, "yellow", 5), (20, 9, "red", 4), (21, 8, "orange", 3),
        (23, 10, "red", 4), (12, 11, "red", 3), (18, 7, "orange", 4),
    ]
    for ex, ey, r_name, r_idx in embers:
        cv.px(ex, ey, C(r_name, r_idx))

    # Crisp stainless wire grill grate bars spanning firebowl (every 2px, letting ember glow read through)
    for gx in range(8, 28, 2):
        for gy in range(6, 13):
            if (gx, gy) in ((12, 8), (14, 9), (18, 9), (20, 10)):
                col = C("orange", 4)                     # warm ember glow reflecting off wire
            elif gy <= 7 and gx <= 16:
                col = C("steel", 5)
            else:
                col = C("steel", 4)
            cv.px(gx, gy, col)
    cv.hline(7, 28, 9, C("steel", 5))                    # center grate cross-wire

    # 1px front rim highlight (y=13) + enameled dark olive-green firebowl front wall (y=14..19)
    cv.hline(6, 29, 13, C("coolwhite", 5))
    cv.rect(6, 14, 29, 19, C("midori", 2))
    cv.hline(6, 29, 14, C("midori", 1))
    cv.hline(6, 29, 15, C("midori", 4))
    cv.vline(6, 14, 19, C("midori", 3))
    cv.vline(29, 14, 19, C("midori", 1))
    # Sliding silver air-vent damper plate on front wall (x=14..21, y=16..18)
    cv.rect(14, 16, 21, 18, C("steel", 4))
    cv.hline(14, 21, 16, C("steel", 5))
    for vx in (15, 17, 19):
        cv.px(vx, 17, C("kuro", 1))

    # Long stainless BBQ tongs resting diagonally across right edge of grill (x=23..31, y=2..15)
    cv.line(27, 2, 23, 11, C("steel", 6))
    cv.line(29, 3, 25, 11, C("coolwhite", 5))
    cv.rect(27, 2, 29, 3, C("red", 4))                   # red silicone tong hinge grip

    # --- Galvanized Steel Bucket of Charcoal on Right (x=34..45, y=13..28) ---
    # 3/4 cylindrical bucket body (y=17..28)
    cv.rect(35, 17, 44, 27, C("steel", 3))
    cv.vline(34, 16, 26, C("steel", 1))
    cv.vline(45, 16, 26, C("steel", 0))
    cv.vline(35, 17, 27, C("steel", 5))                  # lit left cylinder highlight
    cv.vline(36, 17, 27, C("steel", 4))
    cv.vline(43, 17, 27, C("steel", 2))
    cv.vline(44, 17, 27, C("steel", 1))
    # Ribbed galvanized bands & bottom curve
    cv.hline(35, 44, 21, C("steel", 4))
    cv.hline(35, 44, 22, C("steel", 2))
    cv.hline(35, 44, 27, C("steel", 2))
    cv.hline(36, 43, 28, C("steel", 1))

    # 5px Elliptical 3/4 bucket top rim (y=13..17) heaped with chunky black charcoal
    cv.ellipse_fill(39.5, 15.0, 5.2, 2.3, C("steel", 5))
    cv.ellipse_fill(39.5, 15.0, 4.2, 1.6, C("kuro", 1))
    # Heaped lump charcoal chunks rising out of bucket mouth (y=12..16)
    chunks = [(37, 13, 2), (39, 12, 3), (41, 13, 2), (38, 14, 1), (40, 14, 2)]
    for chx, chy, k_idx in chunks:
        cv.rect(chx, chy, chx + 1, chy + 1, C("kuro", k_idx))
        cv.px(chx, chy, C("kuro", k_idx + 1))
        cv.px(chx + 1, chy + 1, C("kuro", 0))

    # Wire bail handle draping across front of bucket (y=18..24)
    cv.px(34, 17, C("steel", 5))
    cv.px(45, 17, C("steel", 4))
    cv.line(35, 19, 38, 24, C("coolwhite", 4))
    cv.hline(38, 41, 24, C("coolwhite", 5))
    cv.line(41, 24, 44, 19, C("steel", 4))

    return cv


# ============================================================================
# 10. jp-j19-roof-drain-dc (4x1 = 64x16, Class C — flat walkable ground decal)
#     옥상 바닥 배수홈·철제 트렌치(바닥)
# ============================================================================
def gen_roof_drain_dc() -> Canvas:
    cv = Canvas(4, 1)

    # Flush concrete curb apron border with subtle weathered feathered ends (x=1..62, y=2..13)
    cv.rect(2, 2, 61, 13, C("pavement", 3))
    # Feathered left & right concrete tabs so decal sits flush in rooftop slab
    cv.vline(1, 4, 11, C("pavement", 3))
    cv.vline(62, 4, 11, C("pavement", 2))

    # Top & bottom flush concrete curb lips (calm contrast for walkable ground decal)
    cv.hline(2, 61, 2, C("pavement", 2))
    cv.hline(2, 61, 3, C("lane", 4))
    cv.hline(2, 61, 12, C("lane", 3))
    cv.hline(2, 61, 13, C("pavement", 2))

    # Concrete slab expansion joints every 16px + subtle rooftop moss flecks
    for jx in (16, 32, 45):
        cv.vline(jx, 2, 3, C("pavement", 1))
        cv.vline(jx, 12, 13, C("pavement", 1))
    for mx, my in ((5, 3), (6, 12), (28, 3), (44, 12), (60, 3)):
        cv.px(mx, my, C("moss", 2))

    # Recessed drainage trench channel (x=3..44, y=4..11)
    # 2px North recessed 3/4 inner concrete wall (y=4..5) showing recessed depth without protrusion
    cv.rect(3, 4, 44, 5, C("pavement", 1))
    cv.hline(3, 44, 4, C("tarmac", 1))
    # Damp recessed gutter floor (y=6..11) with thin rainwater sheen flowing right
    cv.rect(3, 6, 44, 11, C("tarmac", 2))
    cv.hline(4, 44, 8, C("tile", 2))
    cv.hline(8, 44, 9, C("tile", 3))
    cv.px(21, 8, C("tile", 4))
    cv.px(37, 9, C("tile", 4))

    # Flush cast-iron / galvanized slatted trench grating segments (3 removable grates over x=4..43)
    for gx0, gx1 in ((4, 15), (17, 29), (31, 43)):
        # Outer grate frame rails resting flush in concrete rebate
        cv.hline(gx0, gx1, 4, C("kuro", 3))
        cv.hline(gx0, gx1, 5, C("kuro", 5))
        cv.hline(gx0, gx1, 11, C("kuro", 4))
        # Vertical grate bars every 2px letting dark trench & water glimpse through
        for bx in range(gx0, gx1 + 1, 2):
            cv.vline(bx, 5, 11, C("kuro", 4))
            cv.px(bx, 5, C("kuro", 5))
            cv.px(bx, 8, C("kuro", 5))

    # Right end: Square recessed concrete sump pit + cast-iron Roof-Drain Sump Strainer (x=46..60, y=3..12)
    cv.rect(46, 3, 60, 12, C("pavement", 1))
    cv.hline(46, 60, 3, C("tarmac", 0))
    cv.rect(47, 5, 59, 11, C("tarmac", 1))
    # Wet water pool swirl around drain strainer
    cv.ellipse_fill(53, 8, 5.2, 3.0, C("tile", 2))
    cv.px(49, 7, C("tile", 4))

    # Round cast-iron domed roof-drain strainer (rufu-doren, center 53, 8)
    cv.ellipse_fill(53, 8, 4.2, 2.8, C("kuro", 2))
    cv.ellipse_fill(53, 7.6, 3.3, 2.1, C("kuro", 4))
    # Radial drainage slots & center bolt highlight
    for sx, sy in ((51, 7), (55, 7), (51, 9), (55, 9), (53, 6), (53, 9)):
        cv.px(sx, sy, C("tarmac", 0))
    cv.px(52, 7, C("kuro", 6))
    cv.px(53, 7, C("kuro", 5))
    cv.px(53, 8, C("kuro", 3))

    return cv


ITEMS = [
    ("jp-j19-roof-sunset-bn", "Class A", gen_roof_sunset_bn),
    ("jp-j19-roof-veg-bed", "Class B", gen_roof_veg_bed),
    ("jp-j19-roof-deck-chr", "Class A", gen_roof_deck_chr),
    ("jp-j19-roof-sheet-ln", "Class A", gen_roof_sheet_ln),
    ("jp-j19-roof-vending-b", "Class A", gen_roof_vending_b),
    ("jp-j19-roof-flower-bd", "Class B", gen_roof_flower_bd),
    ("jp-j19-roof-locker-cb", "Class A", gen_roof_locker_cb),
    ("jp-j19-roof-picnic-tb", "Class A", gen_roof_picnic_tb),
    ("jp-j19-roof-bbq-grill", "Class A", gen_roof_bbq_grill),
    ("jp-j19-roof-drain-dc", "Class C", gen_roof_drain_dc),
]


def build_preview_4x(written: Iterable[tuple[str, str, Path]]) -> Path:
    """Render 4x nearest-neighbor + 1x inset QA sheet into preview_4x.png."""
    entries = list(written)
    cols = 5
    rows = (len(entries) + cols - 1) // cols
    cell_w, cell_h = 300, 330
    header_h = 34
    canvas = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (21, 24, 33, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 10),
        "J19 Danchi, Alley & Rooftop - Batch j19_b07 Rooftop Bench, Garden & Laundry (4x QA + 1x | fable-city.json)",
        fill=(218, 224, 236, 255),
    )

    for idx, (item_id, form_cls, path) in enumerate(entries):
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle([x0 + 3, y0 + 3, x0 + cell_w - 4, y0 + cell_h - 4], fill=(27, 31, 42, 255), outline=(55, 63, 82, 255))

        im = Image.open(path).convert("RGBA")
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)

        # Checkerboard stage behind 4x sprite with 16px tile grid lines (= 64px at 4x)
        pad = 12
        st_w, st_h = im4.width + pad * 2, im4.height + pad * 2
        sx = x0 + (cell_w - st_w) // 2
        sy = y0 + 18 + (216 - st_h) // 2
        for cy_chk in range(sy, sy + st_h, 8):
            for cx_chk in range(sx, sx + st_w, 8):
                even = (((cx_chk - sx) // 8) + ((cy_chk - sy) // 8)) % 2 == 0
                col_chk = (46, 52, 68, 255) if even else (38, 43, 56, 255)
                draw.rectangle(
                    [cx_chk, cy_chk, min(sx + st_w - 1, cx_chk + 7), min(sy + st_h - 1, cy_chk + 7)],
                    fill=col_chk,
                )
        # Subtle 16px tile boundary markers
        gx0, gy0 = sx + pad, sy + pad
        for tx in range(0, im4.width + 1, 64):
            draw.line([(gx0 + tx, gy0), (gx0 + tx, gy0 + im4.height)], fill=(65, 74, 96, 255))
        for ty in range(0, im4.height + 1, 64):
            draw.line([(gx0, gy0 + ty), (gx0 + im4.width, gy0 + ty)], fill=(65, 74, 96, 255))
        draw.rectangle([sx, sy, sx + st_w - 1, sy + st_h - 1], outline=(78, 88, 112, 255))
        canvas.alpha_composite(im4, (gx0, gy0))

        # 1x inset box at bottom-right of card
        in_w, in_h = max(44, w + 16), max(44, h + 16)
        ix = x0 + cell_w - in_w - 12
        iy = y0 + cell_h - in_h - 12
        draw.rectangle([ix, iy, ix + in_w - 1, iy + in_h - 1], fill=(38, 43, 56, 255), outline=(82, 92, 116, 255))
        canvas.alpha_composite(im, (ix + (in_w - w) // 2, iy + (in_h - h) // 2))

        short_name = item_id.removeprefix("jp-j19-")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_name}", fill=(230, 235, 245, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 24),
            f"{w // 16}x{h // 16} ({w}x{h}px) | {form_cls}",
            fill=(152, 162, 184, 255),
        )

    out_preview = BATCH_DIR / "preview_4x.png"
    canvas.save(out_preview)
    return out_preview


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str, Path]] = []
    for item_id, form_cls, fn in ITEMS:
        cv = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        written.append((item_id, form_cls, out_path))
        print(f"Generated {out_path.name} ({cv.w}x{cv.h})")
    preview = build_preview_4x(written)
    print(f"Wrote {preview}")


if __name__ == "__main__":
    main()
