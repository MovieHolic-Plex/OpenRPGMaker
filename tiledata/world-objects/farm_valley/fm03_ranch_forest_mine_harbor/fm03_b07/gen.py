#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for FM03 batch fm03_b07.

World: farm_valley (Stardew Valley / Harvest Moon warm 16-bit countryside)
Wave: fm03_ranch_forest_mine_harbor / Batch: fm03_b07
Title: 시골 성당·결혼식장·마을 공원 예식 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct visible top face + front elevation,
             warm top-left key light; Class C aisle runner decal lies flat and walkable).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art RGBA canvas strictly locked to farm-valley palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared material & botanical helpers (warm top-left key light)
# ---------------------------------------------------------------------------
def fill_wood_plane(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cha",
    vertical: bool = False,
    light_bias: int = 0,
    seed: int = 1,
) -> None:
    """Fill a directional top-left-lit warm wood plank plane with subtle grain."""
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, (x1 - x0))
            fy = (y - y0) / max(1, (y1 - y0))
            idx = int(round((n - 2) - (0.7 * fx + 0.8 * fy) * 1.6)) + light_bias
            if vertical:
                if (x - x0) % 4 == 0 and x != x0:
                    idx -= 1
                elif ((y + x * 3 + seed) % 11) == 0:
                    idx += 1
            else:
                if (y - y0) % 3 == 0 and y != y0:
                    idx -= 1
                elif ((x + y * 5 + seed) % 13) == 0:
                    idx += 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


def fill_white_timber(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    vertical: bool = False,
    top_face: bool = False,
) -> None:
    """Fill painted white country-chapel wood with crisp top-left sunlight and plank seams."""
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, (x1 - x0))
            fy = (y - y0) / max(1, (y1 - y0))
            d = 0.55 * fx + 0.55 * fy
            if top_face:
                col = wht[6] if d < 0.52 else (wht[5] if d < 0.82 else crm[5])
            else:
                col = wht[6] if d < 0.30 else (wht[5] if d < 0.62 else (cw[4] if d < 0.85 else cw[3]))
            if vertical and (x - x0) > 0 and (x - x0) % 4 == 0:
                col = cw[3] if top_face else cw[2]
            elif not vertical and (y - y0) > 0 and (y - y0) % 3 == 0:
                col = cw[4] if top_face else cw[3]
            c.px(x, y, col)


def fill_linen_pleats(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    period: int = 4,
    phase: int = 0,
) -> None:
    """Render soft vertical pleated white banquet drapery respecting top-left light."""
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    span = max(1, x1 - x0)
    for y in range(y0, y1 + 1):
        fy = (y - y0) / max(1, y1 - y0)
        for x in range(x0, x1 + 1):
            fx = (x - x0) / span
            p = (x - x0 + phase) % period
            if fx < 0.55:
                if p == 0:
                    col = wht[6]
                elif p == 1:
                    col = wht[5] if fy < 0.75 else crm[5]
                elif p == period - 1:
                    col = cw[3]
                else:
                    col = cw[4]
            else:
                if p == 0:
                    col = wht[5]
                elif p == 1:
                    col = crm[4]
                elif p == period - 1:
                    col = cw[2]
                else:
                    col = cw[3]
            c.px(x, y, col)


def draw_rose(c: Canvas, cx: int, cy: int, kind: str = "pink", size: int = 2) -> None:
    """Draw a layered 2x2 or 3x3 top-left-lit pixel rose blossom."""
    pnk = R["pink"]
    red = R["red"]
    wht = R["white"]
    cw = R["coolwhite"]
    org = R["orange"]
    yel = R["yellow"]

    if kind == "white":
        hi, mid, sh, core = wht[6], wht[5], cw[3], yel[5]
    elif kind == "peach":
        hi, mid, sh, core = org[5], org[4], org[2], pnk[4]
    elif kind == "crimson":
        hi, mid, sh, core = pnk[4], red[4], red[1], red[2]
    else:  # blush pink
        hi, mid, sh, core = pnk[5], pnk[4], pnk[2], red[3]

    if size == 1:
        c.px(cx, cy, hi)
        c.px(cx + 1, cy, mid)
        c.px(cx, cy + 1, mid)
        c.px(cx + 1, cy + 1, sh)
    else:
        c.px(cx, cy - 1, hi)
        c.px(cx - 1, cy, hi)
        c.px(cx, cy, core)
        c.px(cx + 1, cy, mid)
        c.px(cx - 1, cy + 1, mid)
        c.px(cx, cy + 1, sh)
        c.px(cx + 1, cy + 1, sh)
        c.px(cx + 1, cy - 1, mid)


def draw_foliage_cluster(c: Canvas, cx: int, cy: int, radius: int = 2, seed: int = 0) -> None:
    """Stamp crisp leafy greenery behind rose blossoms."""
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            if dx * dx + dy * dy <= radius * radius + (1 if (dx + dy + seed) % 2 == 0 else 0):
                if dx + dy < -1:
                    col = grn[4] if (dx + seed) % 2 == 0 else fol[5]
                elif dx + dy <= 1:
                    col = fol[4] if (dy + seed) % 2 == 0 else mos[3]
                else:
                    col = fol[2] if (dx + dy) % 2 == 0 else fol[1]
                c.px(cx + dx, cy + dy, col)


# ---------------------------------------------------------------------------
# 1. fm-w03-wed-arch.png — 64x48 (4x3, Class A)
# 야외 결혼식 하얀 꽃·천 아치 단상
# ---------------------------------------------------------------------------
def make_wed_arch() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    cnc = R["concrete"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Ground contact shadow beneath dais & front step
    c.shadow_under(4, 59, 44, 46, dw[0])
    c.shadow_under(17, 46, 46, 47, dw[0])

    # --- 3/4 Raised Whitewashed Ceremony Platform / Dais (x=4..59, y=35..45) ---
    c.outline_rect(4, 35, 59, 44, wod[2])
    # Visible 3/4 top plank deck (y=36..41)
    for y in range(36, 42):
        for x in range(5, 59):
            fx = (x - 5) / 53.0
            col = wht[6] if (fx < 0.45 and y < 39) else (crm[6] if fx < 0.78 else crm[4])
            if (x - 5) % 6 == 0:
                col = ced[5]  # subtle vertical deck plank joint
            c.px(x, y, col)
    # Front platform molding & vertical riser (y=42..44)
    c.hline(5, 58, 42, wht[6])
    c.hline(5, 58, 43, cw[3])
    c.hline(5, 58, 44, wod[2])

    # Center ivory-blush ceremony carpet strip laid over dais & front step (x=22..41, y=35..46)
    c.rect(22, 36, 41, 41, crm[6])
    c.vline(22, 36, 45, yel[4])
    c.vline(41, 36, 45, yel[3])
    c.vline(23, 36, 45, pnk[4])
    c.vline(40, 36, 45, pnk[3])
    # Projecting center front step (x=18..45, y=43..46)
    c.outline_rect(18, 43, 45, 46, wod[2])
    c.hline(19, 44, 43, wht[6])
    c.hline(19, 44, 44, crm[5])
    c.hline(19, 44, 45, cw[3])
    # Carpet continuing onto step
    c.rect(23, 43, 40, 44, crm[6])
    c.rect(23, 45, 40, 45, crm[4])
    c.vline(22, 43, 45, yel[4])
    c.vline(41, 43, 45, yel[3])
    # Scattered tiny petals on platform carpet
    for px_x, px_y, pcol in [
        (25, 38, pnk[4]),
        (29, 40, pnk[5]),
        (35, 37, red[4]),
        (38, 40, pnk[3]),
        (27, 44, pnk[4]),
        (36, 43, wht[6]),
    ]:
        c.px(px_x, px_y, pcol)

    # --- Twin White Timber Arch Columns & 3/4 Square Plinth Bases ---
    for col_x0, is_left in [(10, True), (47, False)]:
        col_x1 = col_x0 + 6  # width 7px: 10..16 and 47..53
        # Column shaft (y=10..37)
        c.outline_rect(col_x0, 10, col_x1, 38, cnc[2])
        fill_white_timber(c, col_x0 + 1, 11, col_x1 - 1, 37, vertical=True)
        # Fluted vertical groove in middle of post
        c.vline(col_x0 + 2, 12, 36, wht[6])
        c.vline(col_x0 + 3, 12, 36, cw[3])
        c.vline(col_x0 + 5, 12, 36, cw[2] if not is_left else cw[3])

        # 3/4 Molded Plinth Base (x0-1..x1+1, y=34..40)
        c.outline_rect(col_x0 - 1, 34, col_x1 + 1, 40, cnc[2])
        c.hline(col_x0, col_x1, 35, wht[6])  # visible 3/4 top bevel
        c.hline(col_x0, col_x1, 36, crm[5])
        c.rect(col_x0, 37, col_x1, 39, cw[4] if is_left else cw[3])
        c.vline(col_x0, 35, 39, wht[6])

    # --- Overhead 3/4 Pergola Trellis & Curved Wedding Arch Header (y=2..15) ---
    # Projecting upper pergola cross-beam with rafters (x=5..58, y=5..9)
    c.outline_rect(6, 5, 57, 9, cnc[2])
    c.hline(7, 56, 6, wht[6])  # sunlit 3/4 top face of main crossbeam
    c.hline(7, 56, 7, crm[5])
    c.hline(7, 56, 8, cw[3])
    # Decorative pergola rafter tails sticking out top & sides
    for rx in range(9, 56, 6):
        c.rect(rx, 3, rx + 2, 5, wht[6])
        c.vline(rx - 1, 3, 5, cnc[2])
        c.vline(rx + 3, 3, 5, cnc[2])
        c.hline(rx, rx + 2, 2, cnc[2])
        c.px(rx + 2, 4, cw[3])
    # Side scroll corbels at x=4..6 and x=57..59
    c.rect(4, 6, 6, 8, wht[6])
    c.px(4, 8, cnc[2])
    c.rect(57, 6, 59, 8, cw[4])
    c.px(59, 8, cnc[2])

    # Curved inner wooden arch ribs under crossbeam (x=16..47, y=8..16)
    for x in range(16, 48):
        dx = (x - 31.5) / 16.0
        arch_y = int(round(9 + 5.5 * (dx * dx)))
        c.px(x, arch_y - 1, wht[6])
        c.px(x, arch_y, cw[3])
        c.px(x, arch_y + 1, cnc[2])

    # --- Sheer White Silk Drapery Swags & Golden Ribbon Ties ---
    # Top billowing left & right silk swags looping from center (x=31, y=7) to posts (y=16)
    for x in range(15, 32):
        t = (x - 15) / 16.0
        y_top = int(round(13 - 5 * np.sin(t * np.pi * 0.5)))
        y_bot = y_top + 4 + int(round(2 * np.sin(t * np.pi)))
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = wht[6]
            elif y == y_bot:
                col = cnc[3]
            elif (y - y_top) % 2 == 1:
                col = wht[5]
            else:
                col = cw[4]
            c.px(x, y, col)

    for x in range(32, 49):
        t = (48 - x) / 16.0
        y_top = int(round(13 - 5 * np.sin(t * np.pi * 0.5)))
        y_bot = y_top + 4 + int(round(2 * np.sin(t * np.pi)))
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = wht[6] if x < 40 else wht[5]
            elif y == y_bot:
                col = cnc[2]
            elif (y - y_top) % 2 == 1:
                col = crm[5]
            else:
                col = cw[3]
            c.px(x, y, col)

    # Cascading vertical silk curtains gathered around left (x=11..17) & right (x=46..52) posts
    for gx0, is_l in [(11, True), (46, False)]:
        for y in range(14, 36):
            w_off = 1 if (19 <= y <= 23) else 0  # cinch waist at y=20..22
            lx = gx0 + w_off
            rx = gx0 + 5 - w_off
            for x in range(lx, rx + 1):
                if x == lx:
                    col = wht[6] if is_l else wht[5]
                elif x == rx:
                    col = cw[2]
                elif (x + y) % 3 == 0:
                    col = cw[4] if is_l else cw[3]
                else:
                    col = wht[5] if is_l else crm[5]
                c.px(x, y, col)
        # Golden-champagne ribbon sash & bow tying the curtain at y=20..22
        c.hline(gx0 + 1, gx0 + 4, 20, yel[5])
        c.hline(gx0 + 1, gx0 + 4, 21, yel[3])
        c.px(gx0 + 2, 22, cha[6])
        c.px(gx0 + 3, 23, yel[4])

    # --- Lush Floral Garland Crown & Trailing Ivy Vines ---
    # Leafy garland base across top arch (left shoulder, center crest, right shoulder)
    garland_nodes = [
        (11, 11), (14, 9), (18, 7), (22, 6), (27, 5),
        (31, 5), (35, 5), (40, 6), (45, 7), (49, 9), (52, 11),
        (11, 14), (52, 14),
    ]
    for gx, gy in garland_nodes:
        draw_foliage_cluster(c, gx, gy, radius=2, seed=gx)

    # Trailing ivy vines hanging down inside arch corners
    for vx, vy_end in [(18, 17), (22, 13), (41, 14), (45, 18), (9, 20), (54, 20)]:
        for vy in range(9, vy_end + 1):
            if vy % 2 == 0:
                c.px(vx, vy, grn[4] if vx < 35 else fol[4])
                c.px(vx + (1 if vy % 4 == 0 else -1), vy, fol[2])
            else:
                c.px(vx, vy, fol[3])

    # Pastel Roses (blush pink, pure white, soft peach, crimson accents) along arch crown
    roses = [
        (12, 10, "pink", 2),
        (16, 7, "white", 2),
        (20, 6, "peach", 1),
        (24, 5, "pink", 2),
        (29, 5, "white", 2),
        (32, 6, "crimson", 2),
        (35, 5, "pink", 2),
        (39, 6, "white", 2),
        (43, 6, "peach", 1),
        (47, 8, "pink", 2),
        (51, 10, "white", 2),
        (11, 13, "peach", 1),
        (51, 13, "pink", 1),
    ]
    for rx, ry, rkind, rsz in roses:
        draw_rose(c, rx, ry, kind=rkind, size=rsz)

    # --- Matching Floral Urn Planters Flanking Outer Columns on Dais (y=29..40) ---
    for ux in (5, 53):
        # White ceramic planter pot (5px wide, y=35..40)
        c.outline_rect(ux, 35, ux + 5, 40, cnc[2])
        c.hline(ux + 1, ux + 4, 35, wht[6])
        c.rect(ux + 1, 36, ux + 4, 39, cw[4] if ux < 30 else cw[3])
        c.vline(ux + 1, 36, 39, wht[6])
        # Lush floral dome in planter (y=30..35)
        draw_foliage_cluster(c, ux + 2, 33, radius=2, seed=ux)
        draw_foliage_cluster(c, ux + 3, 33, radius=2, seed=ux + 1)
        draw_rose(c, ux + 2, 32, kind="pink", size=2)
        draw_rose(c, ux + 4, 33, kind="white", size=1)
        c.px(ux, 35, mos[4])
        c.px(ux + 5, 36, fol[3])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w03-wed-pew.png — 48x32 (3x2, Class A)
# 예식장 리본 장식 하얀 원목 긴의자
# ---------------------------------------------------------------------------
def make_wed_pew() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    cha = R["cha"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    cnc = R["concrete"]
    pnk = R["pink"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadow beneath pew legs
    c.shadow_under(4, 43, 28, 30, dw[0])

    # --- High White-Painted Wooden Pew Backrest (x=5..42, y=4..17) ---
    # Sculpted curved top rail with warm ivory-oak molding highlight (y=4..7)
    c.outline_rect(5, 4, 42, 17, cnc[1])
    # Visible 3/4 top cap rail of backrest (y=4..6)
    c.hline(6, 41, 4, cnc[1])
    c.hline(6, 41, 5, wht[6])
    c.hline(6, 41, 6, ced[6])  # warm cream-ash wood polish along top bevel
    c.hline(6, 41, 7, cnc[2])

    # Front vertical wainscot panels of backrest (y=8..16)
    fill_white_timber(c, 6, 8, 41, 16, vertical=True)
    # 4 recessed chapel panels separated by crisp styles
    for px0 in (8, 16, 24, 32):
        px1 = px0 + 6
        c.outline_rect(px0, 9, px1, 15, cw[2])
        c.hline(px0 + 1, px1 - 1, 10, cw[3])
        c.vline(px0 + 1, 10, 14, cw[3])
        c.hline(px0 + 1, px1 - 1, 14, wht[6])
        c.vline(px1 - 1, 10, 14, wht[5])

    # --- Deep 3/4 Visible Horizontal Bench Seat Plane (x=6..41, y=17..22) ---
    c.outline_rect(6, 17, 41, 22, cnc[2])
    fill_white_timber(c, 7, 17, 40, 21, vertical=False, top_face=True)
    # Backrest-to-seat crease shadow at y=17
    c.hline(7, 40, 17, cw[3])
    # Soft blush-ivory quilted seat pad cushion along center of pew (x=9..38, y=18..20)
    c.rect(9, 18, 38, 20, crm[6])
    c.hline(9, 38, 18, pnk[5])
    c.hline(9, 38, 20, pnk[4])
    for tx in range(13, 36, 5):
        c.px(tx, 19, pnk[3])  # tuft buttons
    # Rolled front white wooden seat bullnose edge (y=21..22)
    c.hline(6, 41, 21, wht[6])
    c.hline(6, 41, 22, cw[3])

    # --- Front Seat Apron, Center Support Leg & Under-Bench Depth (y=23..28) ---
    c.rect(7, 23, 40, 24, cw[2])
    c.hline(7, 40, 25, cnc[1])
    # Center wooden support leg (x=22..25, y=25..28)
    c.outline_rect(22, 25, 25, 28, cnc[1])
    c.vline(23, 25, 27, wht[5])
    c.vline(24, 25, 27, cw[2])

    # --- Sculpted Left & Right Pew Side Cheeks / Armrests (y=8..29) ---
    for sx0, is_left in [(3, True), (40, False)]:
        sx1 = sx0 + 4  # 3..7 and 40..44
        # Upper scrolled finial ear (y=8..13)
        c.outline_rect(sx0 + 1, 8, sx1 - 1, 13, cnc[1])
        c.px(sx0 + 2, 9, wht[6] if is_left else wht[5])
        c.vline(sx0 + 2, 10, 13, wht[5] if is_left else cw[4])
        # Projecting 3/4 Armrest & Lower Cheek Panel (y=13..29)
        c.outline_rect(sx0, 13, sx1, 29, cnc[1])
        # Visible 3/4 top armrest cap (y=14..16)
        c.hline(sx0 + 1, sx1 - 1, 14, wht[6])
        c.hline(sx0 + 1, sx1 - 1, 15, crm[5])
        # Side panel front elevation (y=16..28)
        fill_white_timber(c, sx0 + 1, 16, sx1 - 1, 28, vertical=True)
        c.vline(sx0 + 1, 14, 28, wht[6] if is_left else wht[5])
        c.vline(sx1 - 1, 14, 28, cw[2])
        # Recessed groove on leg foot
        c.hline(sx0 + 1, sx1 - 1, 27, cw[3])

    # --- Signature Ceremony Floral Posies & Trailing Satin Ribbons on Both Ends ---
    for bx, is_left in [(5, True), (42, False)]:
        # Long flowing white & blush satin ribbon tails hanging to y=27
        c.vline(bx - 1, 18, 26, pnk[4] if is_left else pnk[3])
        c.vline(bx, 18, 27, wht[6] if is_left else crm[5])
        c.vline(bx + 1, 18, 25, pnk[5] if is_left else pnk[4])
        c.px(bx - 1, 26, pnk[2])
        c.px(bx, 27, cw[3])
        # Golden knot bow at y=17..18
        c.hline(bx - 2, bx + 2, 17, yel[5])
        c.px(bx, 17, cha[6])
        # Eucalyptus & pastel rose posy (y=12..16)
        draw_foliage_cluster(c, bx, 14, radius=2, seed=bx)
        draw_rose(c, bx - 1, 14, kind="pink", size=2)
        draw_rose(c, bx + 1, 13, kind="white", size=1)
        c.px(bx, 11, grn[4])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w03-wed-cake.png — 32x32 (2x2, Class A)
# 야외 피로연 3단 꽃장식 웨딩 케이크대
# ---------------------------------------------------------------------------
def make_wed_cake() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    cnc = R["concrete"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    cha = R["cha"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadow under round banquet tablecloth
    c.ellipse(15.5, 29.0, 12.5, 2.0, dw[0])

    # --- Floor-Length Pleated White Linen Round Table Skirt (x=3..28, y=18..29) ---
    for y in range(18, 30):
        for x in range(3, 29):
            # Curved bottom hem following round table cylinder
            dx = (x - 15.5) / 12.8
            hem_y = int(round(27.4 + 1.8 * np.sqrt(max(0.0, 1.0 - dx * dx))))
            if y > hem_y or abs(dx) > 1.0:
                continue
            if x in (3, 28) or y == hem_y:
                c.px(x, y, cnc[2] if x < 18 else cnc[1])
            else:
                p = (x + 1) % 4
                if x < 16:
                    col = wht[6] if p == 0 else (wht[5] if p == 1 else (cw[4] if p == 2 else cw[3]))
                else:
                    col = wht[5] if p == 0 else (crm[4] if p == 1 else (cw[3] if p == 2 else cw[2]))
                c.px(x, y, col)

    # Scalloped blush-and-gold swag valance draped over upper table edge (y=19..23)
    for x in range(4, 28):
        dx_mod = ((x - 4) % 8) - 3.5
        swag_y = 21 + int(round(1.6 * (1.0 - (dx_mod / 4.0) ** 2)))
        c.px(x, swag_y, yel[4] if x < 18 else yel[3])
        c.px(x, swag_y - 1, wht[6] if x < 17 else crm[5])
        if (x - 4) % 8 == 0 and 5 <= x <= 26:
            c.px(x, 20, pnk[4])
            c.px(x, 21, pnk[3])

    # --- Visible 3/4 Elliptical Linen Tabletop (cx=15.5, cy=17.5, rx=12.5, ry=3.8) ---
    c.ellipse(15.5, 17.5, 12.6, 4.0, cnc[2])
    c.ellipse(15.5, 17.4, 11.6, 3.2, crm[5])
    c.ellipse(14.8, 17.1, 10.2, 2.5, wht[6])

    # Tiny silver cake server & scattered rose petals on tabletop
    c.line(5, 17, 8, 18, stl[6])
    c.px(9, 18, cha[5])
    c.px(23, 17, pnk[4])
    c.px(25, 18, pnk[5])
    c.px(7, 19, pnk[4])

    # --- Gilded Pedestal Cake Stand Foot & Platter (x=7..24, y=15..19) ---
    c.rect(14, 18, 17, 19, yel[3])
    c.hline(12, 19, 19, yel[4])
    c.ellipse(15.5, 16.5, 8.5, 2.3, cha[4])
    c.ellipse(15.5, 16.2, 8.0, 1.9, yel[5])

    # Helper to draw one 3/4 cylindrical white fondant cake tier
    def draw_cake_tier(cx: float, y_top: int, y_bot: int, rx: int) -> None:
        x0, x1 = int(round(cx - rx)), int(round(cx + rx))
        # Side wall cylinder
        for y in range(y_top + 1, y_bot + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(1.0, rx)
                arc_drop = int(round(1.2 * np.sqrt(max(0.0, 1.0 - nx * nx))))
                if y == y_bot and arc_drop == 0:
                    continue
                if x == x0 or x == x1 or y == y_bot:
                    c.px(x, y, cnc[2] if x <= cx else cnc[1])
                else:
                    if nx < -0.25:
                        col = wht[6]
                    elif nx < 0.25:
                        col = crm[6]
                    elif nx < 0.65:
                        col = cw[4]
                    else:
                        col = cw[3]
                    c.px(x, y, col)
        # Piped golden-cream pearl border along bottom of tier
        for x in range(x0 + 1, x1):
            if x % 2 == 0:
                c.px(x, y_bot - 1, yel[5] if x < cx else yel[4])
        # Distinct 3/4 elliptical top fondant plane
        c.ellipse(cx, y_top + 1.0, rx, 1.6, cnc[3])
        c.ellipse(cx, y_top + 1.0, rx - 0.8, 1.1, wht[6])

    # Tier 1 (Bottom: x=8..23, y=11..16, rx=7)
    draw_cake_tier(15.5, 11, 16, 7)
    # Tier 2 (Middle: x=10..21, y=7..12, rx=5)
    draw_cake_tier(15.5, 7, 12, 5)
    # Tier 3 (Top: x=12..19, y=4..8, rx=3)
    draw_cake_tier(15.5, 4, 8, 3)

    # --- cascading Floral Cake Cascade & Golden Ring/Heart Topper ---
    # Bottom-left rose cluster (x=9..13, y=13..16)
    c.px(9, 15, fol[4])
    c.px(13, 15, grn[4])
    draw_rose(c, 11, 14, kind="pink", size=2)
    draw_rose(c, 9, 13, kind="white", size=1)

    # Middle-right rose cluster (x=17..20, y=9..11)
    c.px(20, 10, fol[4])
    draw_rose(c, 18, 10, kind="peach", size=1)
    draw_rose(c, 16, 10, kind="pink", size=1)

    # Top floral & golden ring wedding topper (x=13..18, y=1..5)
    c.px(14, 2, yel[5])
    c.px(15, 1, yel[5])
    c.px(16, 1, yel[4])
    c.px(17, 2, yel[4])
    c.px(14, 3, yel[4])
    c.px(17, 3, cha[5])
    c.px(13, 4, grn[4])
    c.px(18, 4, fol[4])
    draw_rose(c, 15, 3, kind="pink", size=1)
    c.px(15, 2, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w03-wed-table.png — 64x32 (4x2, Class A)
# 피로연 하얀 식탁보 꽃장식 긴식탁
# ---------------------------------------------------------------------------
def make_wed_table() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    cnc = R["concrete"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    gls = R["glass"]
    stl = R["steel"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadow under long banquet table
    c.shadow_under(3, 60, 28, 30, dw[0])

    # Wooden banquet table feet peeking out under white linen skirt
    for lx in (5, 31, 56):
        c.outline_rect(lx, 26, lx + 2, 29, dw[1])
        c.px(lx + 1, 27, cha[5])
        c.px(lx + 1, 28, wod[3])

    # --- Floor-Length Pleated White Linen Under-Skirt (x=3..60, y=18..27) ---
    c.outline_rect(3, 18, 60, 27, cnc[2])
    fill_linen_pleats(c, 4, 19, 59, 26, period=4, phase=1)
    # Golden satin hem trim at y=26
    c.hline(4, 59, 26, yel[4])

    # --- Festooned Front Cloth Swags & Pastel Rose Bows (y=18..23) ---
    swag_spans = [(4, 21), (22, 41), (42, 59)]
    for sx0, sx1 in swag_spans:
        mid = 0.5 * (sx0 + sx1)
        half = 0.5 * (sx1 - sx0)
        for x in range(sx0, sx1 + 1):
            nx = (x - mid) / max(1.0, half)
            bot_y = int(round(22.5 - 2.2 * (nx * nx)))
            for y in range(18, bot_y + 1):
                if y == bot_y:
                    c.px(x, y, cnc[2])
                elif y == bot_y - 1:
                    c.px(x, y, pnk[4] if x < 34 else pnk[3])
                else:
                    c.px(x, y, wht[6] if x < 36 else crm[5])

    # Gather bows & rose clusters at swag junctions (x=4, 22, 41, 59)
    for gx in (5, 22, 41, 58):
        c.px(gx, 20, yel[5])
        c.px(gx, 21, yel[4])
        draw_rose(c, gx, 19, kind="pink", size=1)

    # --- Expansive 3/4 Flat Sunlit White Linen Tabletop (x=2..61, y=7..18) ---
    c.outline_rect(2, 7, 61, 18, cnc[2])
    for y in range(8, 18):
        for x in range(3, 61):
            fx = (x - 3) / 57.0
            fy = (y - 8) / 9.0
            d = 0.6 * fx + 0.4 * fy
            c.px(x, y, wht[6] if d < 0.55 else (crm[6] if d < 0.85 else cw[4]))
    # Crisp front overhang lip highlight at y=18
    c.hline(3, 60, 17, wht[6])
    c.hline(3, 60, 18, cnc[3])

    # Blush-pink & champagne-gold lengthwise satin table runner (x=4..59, y=11..14)
    c.hline(4, 59, 11, yel[5])
    c.rect(4, 12, 59, 13, pnk[5])
    c.hline(34, 59, 13, pnk[4])
    c.hline(4, 59, 14, yel[4])

    # --- Reception Feast Place Settings (4 Porcelain Plates + Blush Napkins) ---
    plate_positions = [(10, 15), (20, 15), (43, 15), (53, 15), (14, 9), (48, 9)]
    for px_c, py_c in plate_positions:
        # Porcelain plate (5x3 3/4 oval)
        c.hline(px_c - 2, px_c + 2, py_c, cw[3])
        c.hline(px_c - 2, px_c + 2, py_c - 1, wht[6])
        c.hline(px_c - 1, px_c + 1, py_c - 2, crm[5])
        # Folded blush napkin on front plates
        if py_c == 15:
            c.hline(px_c - 1, px_c, py_c - 1, pnk[4])
            c.px(px_c + 3, py_c - 1, stl[5])  # silver fork/knife glint

    # --- Sparkling Crystal Champagne Flutes with Golden Bubbly ---
    flutes = [(7, 11), (17, 12), (24, 14), (39, 14), (46, 12), (56, 12)]
    for fx_p, fy_base in flutes:
        c.px(fx_p, fy_base, gls[5])  # glass foot
        c.px(fx_p, fy_base - 1, gls[4])  # stem
        c.px(fx_p, fy_base - 2, yel[4])  # champagne gold liquid
        c.px(fx_p + 1, fy_base - 2, yel[5])
        c.px(fx_p, fy_base - 3, wht[6])  # crystal rim sparkle
        c.px(fx_p + 1, fy_base - 3, gls[6])

    # --- Silver Champagne Bucket & Green Bottle on Right (x=51..56, y=4..11) ---
    c.outline_rect(51, 7, 56, 11, stl[2])
    c.rect(52, 8, 55, 10, stl[5])
    c.vline(52, 8, 10, wht[6])
    # Angled dark-green champagne bottle & gold foil neck sticking out
    c.rect(53, 5, 54, 7, fol[2])
    c.px(53, 4, yel[5])
    c.px(54, 4, yel[4])

    # --- Grand Floral Rose Centerpiece & Twin Golden Taper Candlesticks (x=23..40) ---
    # Twin golden candlesticks at x=24 and x=39 (y=2..12)
    for cx_s in (24, 39):
        c.hline(cx_s - 1, cx_s + 1, 12, cha[5])
        c.vline(cx_s, 8, 11, yel[4])
        c.vline(cx_s, 5, 7, crm[6])  # white taper candle
        c.px(cx_s, 3, yel[5])  # warm candle flame
        c.px(cx_s, 4, org[5])

    # Low gilded compote urn (x=28..35, y=11..13) overflowing with pastel roses (y=5..13)
    c.hline(29, 34, 13, cha[5])
    c.hline(28, 35, 12, yel[5])
    draw_foliage_cluster(c, 28, 10, radius=2, seed=1)
    draw_foliage_cluster(c, 31, 9, radius=3, seed=2)
    draw_foliage_cluster(c, 35, 10, radius=2, seed=3)
    # Trailing eucalyptus tips along runner
    c.hline(25, 27, 11, grn[4])
    c.hline(36, 38, 11, fol[4])
    draw_rose(c, 28, 9, kind="white", size=2)
    draw_rose(c, 31, 8, kind="pink", size=2)
    draw_rose(c, 34, 9, kind="peach", size=2)
    draw_rose(c, 32, 10, kind="crimson", size=1)

    # Secondary petite floral bud vases on left (x=12) and right (x=50)
    c.vline(12, 9, 11, gls[5])
    c.px(11, 8, grn[4])
    draw_rose(c, 12, 7, kind="pink", size=1)

    return c


# ---------------------------------------------------------------------------
# 5. fm-w03-wed-podium.png — 32x32 (2x2, Class A)
# 예식장 주례자 꽃장식 원목 연단
# ---------------------------------------------------------------------------
def make_wed_podium() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    strw = R["straw"]
    cnc = R["concrete"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Ground contact shadow
    c.shadow_under(6, 26, 28, 30, dw[0])

    # --- Stepped 3/4 White Wooden Pedestal Base (x=6..25, y=23..28) ---
    c.outline_rect(6, 24, 25, 28, cnc[1])
    # Visible 3/4 top bevel of plinth
    c.hline(7, 24, 24, wht[6])
    c.hline(7, 24, 25, crm[5])
    # Front base riser
    c.rect(7, 26, 24, 27, cw[3])
    c.vline(7, 25, 27, wht[6])
    # Inner plinth collar (x=8..23, y=22..24)
    c.outline_rect(8, 22, 23, 24, cnc[2])
    c.hline(9, 22, 23, wht[6])

    # --- Fluted White Timber Column Shaft (x=9..22, y=12..22) ---
    c.outline_rect(9, 12, 22, 22, cnc[1])
    fill_white_timber(c, 10, 13, 21, 21, vertical=True)
    # Recessed chapel arch/panel & golden emblem in center of shaft (x=12..19, y=14..20)
    c.outline_rect(12, 14, 19, 20, cw[2])
    c.rect(13, 15, 18, 19, cw[4])
    c.vline(15, 15, 19, yel[4])
    c.vline(16, 15, 19, yel[3])
    c.hline(14, 17, 17, yel[5])

    # --- Slanted 3/4 Wooden Lectern Reading Top (x=5..26, y=4..12) ---
    # Warm golden-ash / white-framed reading desk showing broad 3/4 angled top surface
    c.outline_rect(5, 4, 26, 12, wod[2])
    # Outer white-painted lectern frame with warm cedar/gold lip
    fill_white_timber(c, 6, 5, 25, 10, top_face=True)
    c.hline(6, 25, 11, cha[6])  # polished golden-wood book-stop ledge
    c.hline(6, 25, 12, wod[2])

    # --- Open Parchment Vow Book with Calligraphy & Silk Bookmark Ribbon ---
    # Book cover edge (x=8..23, y=5..10)
    c.outline_rect(8, 5, 23, 10, cha[3])
    # Left sunlit cream page (x=9..15, y=6..9) & right warm ivory page (x=16..22, y=6..9)
    c.rect(9, 6, 15, 9, wht[6])
    c.rect(16, 6, 22, 9, strw[5])
    c.vline(15, 6, 9, crm[4])  # center spine crease
    c.vline(16, 6, 9, strw[3])
    # Tiny faux-calligraphy vow text lines
    for ty in (7, 9):
        c.hline(10, 13, ty, ced[3])
        c.hline(18, 21, ty, ced[2])
    # Trailing crimson-rose & gold silk bookmark ribbon hanging over front ledge (x=15..16, y=9..15)
    c.vline(15, 9, 15, red[4])
    c.vline(16, 10, 14, pnk[4])
    c.px(15, 15, yel[5])

    # --- Soft Asymmetrical Greenery & White/Blush Rose Garland Draped Across Brow ---
    # Draped across y=10..15 with cascade down left side (x=5..11, y=10..18)
    for gx, gy in [(7, 12), (10, 13), (13, 12), (19, 12), (23, 12), (7, 15)]:
        draw_foliage_cluster(c, gx, gy, radius=2, seed=gx + gy)
    # Delicate trailing eucalyptus tendrils
    c.px(6, 17, mos[4])
    c.px(7, 18, grn[4])
    c.px(25, 14, fol[4])
    c.px(24, 15, mos[3])
    # Pastel roses nestled in greenery
    draw_rose(c, 8, 12, kind="pink", size=2)
    draw_rose(c, 12, 12, kind="white", size=2)
    draw_rose(c, 20, 12, kind="white", size=1)
    draw_rose(c, 23, 11, kind="pink", size=2)
    draw_rose(c, 7, 15, kind="peach", size=1)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w03-wed-bell.png — 48x64 (3x4, Class A)
# 시골 예배당 석조 소형 종탑 아치
# ---------------------------------------------------------------------------
def make_wed_bell() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    stn = R["stone"]
    flg = R["flagstone"]
    cnc = R["concrete"]
    ibu = R["ibushi"]
    mos = R["moss"]
    mid = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    strw = R["straw"]
    stl = R["steel"]
    wht = R["white"]
    pnk = R["pink"]

    # Ground contact shadow
    c.shadow_under(3, 44, 60, 62, stn[0])

    # Helper to fill ashlar river-stone masonry with mortar joints & mossy crevices
    def fill_stone_masonry(x0: int, y0: int, x1: int, y1: int, *, top_plane: bool = False, seed: int = 0) -> None:
        for y in range(y0, y1 + 1):
            row = (y - y0) // 4
            is_h_mortar = ((y - y0) % 4 == 0) and (y != y0)
            for x in range(x0, x1 + 1):
                stag = (row % 2) * 3
                is_v_mortar = ((x - x0 + stag) % 6 == 0) and (x not in (x0, x1))
                fx = (x - x0) / max(1, x1 - x0)
                if top_plane:
                    col = cnc[6] if fx < 0.45 else (stn[6] if fx < 0.8 else stn[5])
                    if is_h_mortar or is_v_mortar:
                        col = stn[4]
                else:
                    if is_h_mortar or is_v_mortar:
                        col = mos[2] if ((x + y + seed) % 7 == 0) else stn[2]
                    else:
                        b_hash = (row * 5 + (x - x0 + stag) // 6 + seed) % 4
                        base_idx = 5 if fx < 0.45 else (4 if fx < 0.78 else 3)
                        if b_hash == 0:
                            base_idx = min(6, base_idx + 1)
                        elif b_hash == 3:
                            base_idx = max(2, base_idx - 1)
                        col = stn[base_idx]
                c.px(x, y, col)

    # --- Wide 3/4 Stepped Chapel Stone Plinth Base (x=4..43, y=50..60) ---
    c.outline_rect(4, 50, 43, 60, stn[0])
    # Visible 3/4 top flagstone terrace (y=51..54)
    fill_stone_masonry(5, 51, 42, 54, top_plane=True, seed=1)
    # Front stone riser (y=55..59)
    c.hline(5, 42, 55, stn[6])
    fill_stone_masonry(5, 56, 42, 59, top_plane=False, seed=2)

    # --- Twin Hewn Stone Belfry Piers (x=7..15 and x=32..40, y=19..52) ---
    for px0, is_left in [(7, True), (32, False)]:
        px1 = px0 + 8
        c.outline_rect(px0, 19, px1, 52, stn[0])
        fill_stone_masonry(px0 + 1, 20, px1 - 1, 51, top_plane=False, seed=3 if is_left else 8)
        c.vline(px0 + 1, 20, 51, stn[6] if is_left else stn[5])
        c.vline(px1 - 1, 20, 51, stn[2])

        # Projecting 3/4 Stone Impost Capital Block (px0-1..px1+1, y=17..20)
        c.outline_rect(px0 - 1, 17, px1 + 1, 20, stn[0])
        c.hline(px0, px1, 18, cnc[6] if is_left else stn[6])
        c.hline(px0, px1, 19, stn[4] if is_left else stn[3])

        # Projecting 3/4 Pier Foot Molding (px0-1..px1+1, y=49..52)
        c.outline_rect(px0 - 1, 49, px1 + 1, 52, stn[0])
        c.hline(px0, px1, 50, cnc[6] if is_left else stn[5])
        c.hline(px0, px1, 51, stn[4])

    # --- Gabled 3/4 Stone Belfry Roof & Round Voussoir Arch (y=2..21, x=5..42) ---
    # Fill stone gable triangle + arch spandrels between y=5..20, leaving round arch opening clear
    for y in range(5, 22):
        # Gable roof slopes outward from center x=23.5 at y=5 down to x=5..42 at y=15
        half_w = min(18, 4 + int(round((y - 5) * 1.45)))
        lx = int(round(23.5 - half_w))
        rx = int(round(23.5 + half_w))
        for x in range(lx, rx + 1):
            # Carve open belfry arch (center=(23.5, 21.5), inner rx=8.2, ry=7.5)
            adx = (x - 23.5) / 8.2
            ady = (y - 21.5) / 7.5
            in_arch = (y >= 14) and (adx * adx + ady * ady < 1.0)
            if in_arch:
                continue

            is_border = x in (lx, rx) or (y == 17 and (x < 15 or x > 32))
            if is_border:
                c.px(x, y, stn[0])
                continue

            # Sloped 3/4 pitched stone roof coping (outer 3px band along gable slope)
            roof_edge_dist = (y - 5) * 1.45 + 4 - abs(x - 23.5)
            if y <= 15 and roof_edge_dist < 3.2:
                # Left slope catches warm sun, right slope slightly cooler slate
                if x <= 23:
                    col = cnc[6] if roof_edge_dist < 1.5 else stn[5]
                else:
                    col = stn[5] if roof_edge_dist < 1.5 else ibu[4]
                c.px(x, y, col)
            else:
                # Stone voussoir arch ring around opening
                ring_d = adx * adx + ady * ady
                if y >= 12 and 1.0 <= ring_d <= 1.55:
                    if ring_d < 1.12:
                        col = stn[0]
                    else:
                        ang_seg = int((np.arctan2(ady, adx) + 3.15) * 5) % 2
                        col = stn[5] if (ang_seg == 0 and x < 26) else stn[3]
                    c.px(x, y, col)
                else:
                    col = stn[5] if ((x + y) % 5 != 0 and x < 25) else stn[4]
                    if (y % 3 == 0) and (x % 4 != 0):
                        col = stn[3]
                    c.px(x, y, col)

    # Carved stone finial / chapel cross crest at gable apex (x=22..25, y=1..5)
    c.outline_rect(22, 1, 25, 5, stn[0])
    c.vline(23, 2, 4, cnc[6])
    c.vline(24, 2, 4, stn[4])
    c.hline(21, 26, 3, stn[0])
    c.px(21, 3, cnc[6])
    c.px(22, 3, cnc[6])
    c.px(25, 3, stn[4])

    # --- Heavy Timber Yoke & Gleaming Cast-Bronze Chapel Bell (x=17..30, y=16..37) ---
    # Wrought-iron axle bar spanning arch at y=19
    c.hline(16, 31, 19, stl[2])
    c.hline(16, 31, 18, stl[4])
    # Carved dark-oak bell yoke headstock (x=20..27, y=16..20)
    c.outline_rect(20, 16, 27, 20, dw[0])
    c.rect(21, 17, 26, 19, cha[4])
    c.hline(21, 25, 17, cha[6])
    c.vline(23, 18, 20, stl[5])  # iron strap bolt
    c.vline(24, 18, 20, stl[3])

    # Flared Bronze Bell Body (y=21..34, centered at x=23.5)
    bell_profile = [
        (21, 21, 26),
        (22, 20, 27),
        (23, 20, 27),
        (24, 19, 28),
        (25, 19, 28),
        (26, 19, 28),
        (27, 19, 28),
        (28, 19, 28),
        (29, 18, 29),
        (30, 18, 29),
        (31, 17, 30),
        (32, 16, 31),
        (33, 16, 31),
    ]
    for by, lx, rx in bell_profile:
        for x in range(lx, rx + 1):
            if x in (lx, rx) or by == 21:
                c.px(x, by, cha[1])
            else:
                fx = (x - lx) / max(1, rx - lx)
                if fx < 0.22:
                    col = cha[5]
                elif fx < 0.42:
                    col = yel[5]  # bright specular bronze gleam!
                elif fx < 0.62:
                    col = cha[6]
                elif fx < 0.82:
                    col = org[3]
                else:
                    col = cha[3]
                # Decorative engraved bronze inscription band at y=24 and lip bead at y=31
                if by in (24, 31) and 0.15 < fx < 0.85:
                    col = yel[5] if fx < 0.55 else cha[5]
                c.px(x, by, col)

    # 3/4 Dark Inner Mouth of Bell & Gleaming Bronze Clapper Ball (y=33..36)
    c.hline(16, 31, 34, cha[1])
    c.hline(17, 30, 33, yel[5])
    c.hline(18, 29, 34, cha[0])
    c.hline(19, 28, 35, cha[1])
    # Suspended bronze clapper sphere catching warm light
    c.rect(23, 34, 24, 36, cha[5])
    c.px(23, 35, yel[5])
    c.px(24, 36, cha[2])

    # Braided cream bell pull-rope hanging from yoke wheel down right side (x=29..30, y=18..47)
    c.vline(28, 17, 20, cha[5])  # wooden rope pulley wheel
    for ry in range(20, 47):
        rx_p = 30 if ry > 22 else 29
        c.px(rx_p, ry, strw[5] if ry % 2 == 0 else strw[3])
    # Knotted rope tassel loop at y=46..48
    c.rect(29, 46, 30, 48, strw[4])
    c.px(29, 46, yel[5])

    # --- Charming Moss Patches, Climbing Ivy & Chapel Garden Roses ---
    moss_spots = [
        (8, 18), (9, 18), (11, 27), (12, 27), (8, 38), (9, 39),
        (37, 18), (38, 19), (35, 31), (36, 31), (38, 43), (39, 44),
        (14, 51), (15, 51), (31, 51), (32, 52), (20, 55), (21, 55),
    ]
    for mx, my in moss_spots:
        c.px(mx, my, mos[4] if (mx + my) % 2 == 0 else mid[5])
        c.px(mx, my + 1, mos[2])

    # Climbing ivy & pastel chapel roses on upper-left arch shoulder and plinth corners
    draw_foliage_cluster(c, 10, 14, radius=2, seed=5)
    draw_rose(c, 10, 14, kind="white", size=1)
    draw_rose(c, 12, 12, kind="pink", size=1)

    for gx, r1, r2 in [(6, "pink", "white"), (40, "white", "pink")]:
        draw_foliage_cluster(c, gx + 1, 51, radius=2, seed=gx)
        draw_foliage_cluster(c, gx, 53, radius=2, seed=gx + 2)
        draw_rose(c, gx + 1, 51, kind=r1, size=2)
        draw_rose(c, gx - 1 if gx > 20 else gx + 3, 53, kind=r2, size=1)

    return c


# ---------------------------------------------------------------------------
# 7. fm-w03-wed-pillar.png — 16x32 (1x2, Class A)
# 예식 통로 하얀 꽃바구니 장식 기둥
# ---------------------------------------------------------------------------
def make_wed_pillar() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dw = R["darkwood"]
    cnc = R["concrete"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    strw = R["straw"]
    cha = R["cha"]
    pnk = R["pink"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadow
    c.shadow_under(2, 13, 29, 30, dw[0])

    # --- Square 3/4 Molded White Pedestal Plinth Base (x=2..13, y=25..29) ---
    c.outline_rect(2, 25, 13, 29, cnc[1])
    c.hline(3, 12, 25, cnc[2])
    c.hline(3, 12, 26, wht[6])  # visible 3/4 top bevel of pedestal foot
    c.rect(3, 27, 12, 28, cw[3])
    c.vline(3, 26, 28, wht[6])
    # Stepped collar transition (x=3..12, y=24..25)
    c.hline(3, 12, 24, cnc[2])
    c.hline(4, 11, 25, crm[5])

    # --- Fluted White Wooden Column Shaft (x=4..11, y=14..24) ---
    c.outline_rect(4, 14, 11, 24, cnc[1])
    # Crisp vertical fluting: sunlit left ridges -> shaded right flutes
    flute_cols = [wht[6], cw[4], wht[6], cw[3], wht[5], cw[2]]
    for i, fx in enumerate(range(5, 11)):
        c.vline(fx, 15, 23, flute_cols[i])

    # Dainty blush-pink satin bow & trailing ribbon tied around upper column (y=16..21)
    c.hline(4, 11, 16, pnk[4])
    c.px(5, 16, pnk[5])
    c.px(7, 16, yel[5])  # tiny golden pearl brooch at knot
    c.px(8, 16, pnk[3])
    c.vline(6, 17, 20, pnk[5])
    c.vline(9, 17, 21, pnk[3])

    # --- 3/4 White Capital Tray & Woven Ceremony Basket Urn (x=2..13, y=10..14) ---
    c.outline_rect(2, 12, 13, 14, cnc[1])
    c.hline(3, 12, 12, wht[6])
    c.hline(3, 12, 13, cw[3])
    # Whitewashed woven floral basket bowl (x=3..12, y=9..12)
    c.outline_rect(3, 9, 12, 12, cha[3])
    for x in range(4, 12):
        c.px(x, 10, strw[5] if x % 2 == 0 else cha[6])
        c.px(x, 11, strw[4] if x % 2 == 1 else cha[5])

    # --- Lush Overflowing Dome of White & Blush Roses + Trailing Ivy (x=1..14, y=1..14) ---
    draw_foliage_cluster(c, 5, 7, radius=3, seed=1)
    draw_foliage_cluster(c, 10, 7, radius=3, seed=2)
    draw_foliage_cluster(c, 7, 4, radius=3, seed=3)

    # Trailing emerald ivy leaves spilling over left & right rim of basket
    c.px(2, 10, grn[4])
    c.px(1, 11, fol[4])
    c.px(2, 13, grn[3])
    c.px(13, 10, fol[4])
    c.px(14, 12, fol[3])
    c.px(13, 14, fol[2])

    # Layered white, blush-pink, and soft-peach roses
    draw_rose(c, 5, 7, kind="pink", size=2)
    draw_rose(c, 9, 7, kind="white", size=2)
    draw_rose(c, 7, 4, kind="white", size=2)
    draw_rose(c, 10, 4, kind="pink", size=1)
    draw_rose(c, 4, 4, kind="peach", size=1)
    draw_rose(c, 7, 8, kind="crimson", size=1)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w03-wed-harp.png — 32x48 (2x3, Class A)
# 야외 축하 연주 황금 하프·의자
# ---------------------------------------------------------------------------
def make_wed_harp() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    strw = R["straw"]
    yel = R["yellow"]
    org = R["orange"]
    wht = R["white"]
    crm = R["cream"]
    pnk = R["pink"]
    red = R["red"]
    blu = R["blue"]
    fol = R["foliage"]
    grn = R["green"]

    # Ground contact shadows for concert harp base (left) & musician's stool (right)
    c.shadow_under(2, 18, 43, 45, dw[0])
    c.shadow_under(19, 30, 42, 44, dw[0])

    # =========================================================================
    # A. Musician's Tufted Cushioned Wooden Stool (x=19..29, y=28..43)
    # =========================================================================
    # Turned warm oak / gilt stool legs & horizontal H-stretcher
    for lx in (20, 27):
        c.vline(lx, 34, 43, dw[1])
        c.vline(lx + 1, 34, 43, cha[6] if lx == 20 else cha[4])
    # Rear 3/4 depth legs peeking behind
    c.vline(22, 34, 41, wod[2])
    c.vline(29, 34, 41, dw[1])
    # Horizontal stretcher bar at y=39
    c.hline(21, 27, 39, cha[5])
    c.hline(21, 27, 40, dw[1])

    # Plump 3/4 Tufted Blush-Velvet Cushion & Gilded Frame Apron (x=19..29, y=28..34)
    c.outline_rect(19, 28, 29, 34, dw[1])
    # Visible 3/4 top velvet cushion plane (y=29..31)
    c.rect(20, 29, 28, 31, pnk[4])
    c.hline(20, 27, 29, pnk[5])
    c.px(22, 30, red[3])  # tufted velvet button 1
    c.px(26, 30, red[3])  # tufted velvet button 2
    # Carved gilded wood apron & corner tassels (y=32..33)
    c.hline(20, 28, 32, yel[5])
    c.hline(20, 28, 33, cha[5])
    c.px(19, 34, yel[4])
    c.px(29, 34, cha[4])

    # =========================================================================
    # B. Carved Gold-and-Wood Concert Pedal Harp (x=3..20, y=3..44)
    # =========================================================================
    # --- 1. Harp Strings (drawn before frame edges so frame cleanly anchors ends) ---
    for sx in range(7, 17):
        t = (sx - 7) / 10.0
        y_top = int(round(7 + 6.5 * np.sin(t * np.pi * 0.65)))
        y_bot = int(round(39 - (sx - 7) * 1.45))
        if y_bot <= y_top:
            continue
        # Classic concert harp string coloring: C strings red, F strings blue, others silver-cream
        if (sx - 7) % 7 == 1:
            scol = red[4]
        elif (sx - 7) % 7 == 4:
            scol = blu[4]
        else:
            scol = wht[6] if (sx % 2 == 0) else crm[4]
        c.vline(sx, y_top, y_bot, scol)

    # --- 2. Angled Resonance Soundbox & 3/4 Spruce Soundboard (x=10..20, y=12..41) ---
    for y in range(13, 42):
        fy = (y - 13) / 28.0
        # Soundbox tapers wider & shifts forward toward the pedal base
        lx = int(round(16.5 - fy * 6.5))
        rx = int(round(20.0 - fy * 4.5))
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y in (13, 41):
                c.px(x, y, dw[1])
            elif x == lx + 1:
                # Sunlit cream-spruce 3/4 soundboard face facing the strings
                c.px(x, y, strw[5] if y % 4 != 0 else cha[6])
            elif x == lx + 2 and (rx - lx) >= 4:
                c.px(x, y, cha[7])
            else:
                # Rich warm mahogany/golden-oak 3/4 side body
                c.px(x, y, cha[5] if x < rx - 1 else cha[3])

    # --- 3. Molded 3/4 Gilded Pedal Box Base (x=3..16, y=39..44) ---
    c.outline_rect(3, 39, 16, 44, dw[1])
    # Visible 3/4 top golden platform (y=40..41)
    c.hline(4, 15, 40, yel[5])
    c.hline(4, 15, 41, cha[6])
    # Carved front elevation & gleaming brass foot pedals (y=42..44)
    c.rect(4, 42, 15, 43, cha[5])
    c.px(3, 44, yel[5])  # carved gilded paw foot left
    c.px(4, 44, yel[4])
    c.px(15, 44, yel[4])  # carved gilded paw foot right
    c.px(16, 44, cha[4])
    # Brass concert pedals sticking out at base
    for px_ped in (7, 10, 13):
        c.px(px_ped, 44, yel[5])
        c.px(px_ped, 43, dw[1])

    # --- 4. Tall Fluted Gilded Forepillar Column (x=4..6, y=5..40) ---
    c.vline(3, 6, 39, dw[1])
    c.vline(4, 6, 39, yel[5])  # bright sunlit gold flute
    c.vline(5, 6, 39, cha[6])  # warm gold mid-tone
    c.vline(6, 6, 39, cha[4])  # inner shaded flute
    # Carved scroll crown capital at top of pillar (x=3..8, y=3..7)
    c.outline_rect(3, 3, 7, 7, dw[1])
    c.rect(4, 4, 6, 6, yel[5])
    c.px(6, 5, cha[6])
    c.px(5, 3, yel[5])

    # --- 5. Graceful S-Curved Harmonic Neck Arch (x=7..19, y=4..14) ---
    for x in range(7, 20):
        t = (x - 7) / 12.0
        ny = int(round(5.0 + 7.5 * (t ** 1.35) - 1.4 * np.sin(t * np.pi)))
        c.px(x, ny - 1, dw[1])
        c.px(x, ny, yel[5])      # 3/4 top gilded edge catching sunlight
        c.px(x, ny + 1, cha[6])  # side cheek of harmonic curve
        if x % 2 == 0 and x < 18:
            c.px(x, ny + 1, wht[6])  # silver tuning pin glints!
        c.px(x, ny + 2, dw[1])

    # Festive Wedding Floral Corsage & Trailing White Ribbon on Forepillar (x=2..7, y=10..17)
    c.px(3, 11, grn[4])
    c.px(6, 10, fol[4])
    draw_rose(c, 4, 11, kind="white", size=1)
    draw_rose(c, 5, 12, kind="pink", size=1)
    c.vline(3, 13, 16, wht[6])
    c.vline(4, 14, 17, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w03-wed-sign.png — 32x32 (2x2, Class A)
# 결혼식 환영 꽃화환 이젤 안내판
# ---------------------------------------------------------------------------
def make_wed_sign() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    ced = R["cedar"]
    strw = R["straw"]
    wht = R["white"]
    crm = R["cream"]
    pnk = R["pink"]
    red = R["red"]
    yel = R["yellow"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]

    # Ground contact shadow beneath easel tripod feet
    c.shadow_under(5, 26, 28, 30, dw[0])

    # --- A-Frame Warm Golden-Oak Wooden Easel Tripod ---
    # Rear 3rd support leg angled slightly right-back for authentic 3/4 perspective (x=16..19, y=21..27)
    for step, ry in enumerate(range(21, 28)):
        rx = 16 + (step // 3)
        c.px(rx, ry, dw[1])
        c.px(rx + 1, ry, wod[3])
        c.px(rx + 2, ry, dw[0])

    # Splayed front-left leg (x=7..10, y=21..29) & front-right leg (x=21..24, y=21..29)
    for step, ly in enumerate(range(21, 30)):
        lx = 9 - (step // 3)
        c.px(lx - 1, ly, dw[1])
        c.px(lx, ly, cha[6])
        c.px(lx + 1, ly, cha[4])
        c.px(lx + 2, ly, dw[1])

        rx = 22 + (step // 3)
        c.px(rx - 1, ly, dw[1])
        c.px(rx, ly, cha[5])
        c.px(rx + 1, ly, wod[3])
        c.px(rx + 2, ly, dw[1])

    # Lower horizontal cross-brace tying front easel legs at y=25
    c.hline(9, 22, 25, cha[5])
    c.hline(9, 22, 26, dw[1])

    # Top easel mast crest peeking above signboard (x=14..17, y=1..4)
    c.outline_rect(14, 1, 17, 4, dw[1])
    c.px(15, 2, cha[7])
    c.px(16, 2, cha[5])
    c.px(15, 3, yel[5])  # brass hinge finial

    # --- Framed 3/4 Cream Calligraphy Welcome Signboard (x=6..25, y=4..19) ---
    # Visible 3/4 top edge & right thickness of warm oak/gilt frame
    c.outline_rect(6, 4, 25, 19, dw[1])
    c.hline(7, 24, 4, cha[7])  # 3/4 top frame thickness highlight
    c.hline(7, 24, 5, yel[5])  # inner gilt bevel
    c.vline(7, 5, 18, cha[6])
    c.vline(24, 5, 18, cha[4])
    c.vline(25, 5, 18, dw[1])

    # Sunlit ivory-cream calligraphy board face (x=8..23, y=6..18)
    for y in range(6, 19):
        for x in range(8, 24):
            d = (x - 8) + (y - 6)
            c.px(x, y, wht[6] if d < 9 else (crm[6] if d < 18 else strw[5]))
    # Delicate golden inner hairline border (x=9..22, y=7..17)
    c.outline_rect(9, 7, 22, 17, strw[4])

    # Romantic Blush Heart Emblem & Crisp Faux-Calligraphy Welcome Script
    # Heart at top center (x=14..17, y=8..9)
    c.px(14, 8, pnk[4])
    c.px(17, 8, pnk[3])
    c.hline(14, 17, 9, red[4])
    c.hline(15, 16, 10, red[3])

    # "WELCOME" script line (y=12) + couple initials & date lines (y=14, 16)
    for sx in (11, 12, 14, 15, 17, 19, 20):
        c.px(sx, 12, cha[2])
    c.px(13, 13, cha[3])
    c.px(18, 11, cha[3])
    # Couple script flourish (y=14..15)
    c.hline(12, 14, 14, wod[3])
    c.px(16, 14, yel[4])  # tiny gold '&' ampersand
    c.hline(18, 20, 14, wod[3])
    c.hline(13, 18, 16, ced[3])

    # --- Projecting 3/4 Horizontal Easel Ledge Tray (x=4..27, y=19..21) ---
    c.outline_rect(4, 19, 27, 21, dw[1])
    c.hline(5, 26, 19, cha[7])  # visible 3/4 top shelf lip
    c.hline(5, 26, 20, cha[5])
    # Center wooden peg clamp
    c.rect(14, 18, 17, 20, cha[6])
    c.outline_rect(14, 18, 17, 20, dw[1])
    c.px(15, 19, yel[5])

    # --- Lush Asymmetrical Floral Wreath Accents (Top-Left & Bottom-Right Corners) ---
    # Top-left cascading rose & eucalyptus garland (x=4..13, y=2..9)
    draw_foliage_cluster(c, 7, 5, radius=2, seed=1)
    draw_foliage_cluster(c, 10, 4, radius=2, seed=2)
    c.px(5, 8, grn[4])
    c.px(5, 9, mos[4])
    c.px(13, 4, fol[4])
    draw_rose(c, 7, 5, kind="pink", size=2)
    draw_rose(c, 10, 4, kind="white", size=2)
    draw_rose(c, 6, 7, kind="peach", size=1)

    # Bottom-right floral bouquet & trailing white ribbon on easel ledge (x=20..27, y=16..23)
    draw_foliage_cluster(c, 24, 18, radius=2, seed=4)
    c.px(21, 18, mos[4])
    draw_rose(c, 23, 18, kind="pink", size=2)
    draw_rose(c, 25, 17, kind="white", size=1)
    c.vline(24, 20, 23, wht[6])
    c.vline(25, 21, 23, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w03-wed-aisle.png — 32x64 (2x4, Class C, decal=true)
# 예식장 장미 꽃잎 뿌려진 하얀 카펫(바닥)
# ---------------------------------------------------------------------------
def make_wed_aisle() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    yel = R["yellow"]
    pnk = R["pink"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    mos = R["moss"]
    ced = R["cedar"]

    # Flat walkable Class C floor decal (x=4..27, y=2..61) — zero tall 3D extrusion!
    # Delicate woven golden-ivory fringe tassels at top altar edge (y=1) & bottom entry (y=62)
    for x in range(5, 27):
        if x % 2 == 1:
            c.px(x, 1, strw[5] if x < 18 else strw[4])
            c.px(x, 62, strw[4] if x < 18 else strw[3])
        else:
            c.px(x, 2, yel[5])
            c.px(x, 61, yel[4])

    # 1px ultra-flat fabric edge contact shadow along right/bottom hem only
    c.vline(28, 3, 61, ced[3])
    c.hline(5, 27, 62, ced[3])
    for x in range(5, 27, 2):
        c.px(x, 62, strw[4])  # keep knotted tassel tufts crisp over thin contact line

    # --- Main Woven Cream & Ivory Ceremony Runner Body (x=4..27, y=2..61) ---
    for y in range(2, 62):
        for x in range(4, 28):
            # Left & right outer selvedge binding (x=4, x=27)
            if x == 4:
                col = strw[4] if y % 2 == 0 else crm[4]
            elif x == 27:
                col = strw[3] if y % 2 == 0 else crm[3]
            # Top & bottom woven end bindings (y=2, y=61)
            elif y in (2, 61):
                col = yel[5] if (x + y) % 2 == 0 else strw[4]
            # Golden-champagne jacquard side ribbon borders (x=5..6 and x=25..26)
            elif x in (5, 26):
                col = yel[5] if (y % 3 != 0) else strw[4]
            elif x in (6, 25):
                col = pnk[5] if (y % 4 == 0) else crm[5]
            else:
                # Subtle low-contrast woven damask cream field (x=7..24) so players stand out clearly
                weave = (x + y) % 2
                col = wht[6] if (weave == 0 and x < 19) else (crm[6] if weave == 0 else kin[5])

                # Delicate tone-on-tone diamond damask medallion every 16px down center (x=15..16)
                my = (y - 8) % 16
                dx_c = abs(x - 15.5)
                if abs(dx_c + abs(my - 4) - 3.5) < 0.7:
                    col = strw[5] if x < 16 else kin[4]
            c.px(x, y, col)

    # --- Romantic Scatter of Pink, Blush, Crimson & Pure-White Rose Petals ---
    # Organically drifted petals concentrated along the inner borders + light center trail
    # Tuple format: (x, y, main_col, accent_col_or_None, shape)
    # shape 0: 2x1 horizontal petal, shape 1: 2x2 curled heart petal, shape 2: 1x1 tiny petal fleck
    petals: list[tuple[int, int, RGBA, RGBA | None, int]] = [
        # Upper section (y=4..18)
        (8, 5, pnk[4], pnk[5], 1),
        (11, 7, wht[6], pnk[5], 0),
        (21, 6, pnk[3], pnk[4], 1),
        (23, 9, red[4], pnk[4], 0),
        (7, 11, pnk[5], None, 2),
        (14, 10, pnk[4], None, 2),
        (9, 14, red[3], red[4], 1),
        (19, 13, wht[6], crm[5], 1),
        (22, 16, pnk[4], pnk[5], 0),
        (7, 17, org[5], pnk[5], 0),
        (2, 12, pnk[4], pnk[5], 0),   # stray petal drifted onto lawn/floor left
        (29, 15, pnk[5], None, 2),    # stray petal drifted right
        # Upper-mid section (y=19..32)
        (10, 20, pnk[4], pnk[5], 1),
        (17, 21, pnk[5], None, 2),
        (22, 20, wht[6], pnk[5], 0),
        (8, 24, pnk[3], pnk[4], 0),
        (20, 25, red[4], pnk[4], 1),
        (12, 27, wht[6], None, 2),
        (7, 29, pnk[4], pnk[5], 1),
        (23, 29, org[4], org[5], 0),
        (15, 31, pnk[4], None, 2),
        (29, 27, pnk[3], pnk[4], 0),  # stray petal outside right edge
        # Lower-mid section (y=33..47)
        (9, 34, wht[6], crm[5], 1),
        (21, 34, pnk[4], pnk[5], 1),
        (7, 37, red[4], pnk[4], 0),
        (13, 38, pnk[5], None, 2),
        (23, 39, pnk[3], pnk[4], 0),
        (8, 42, pnk[4], pnk[5], 1),
        (18, 41, wht[6], None, 2),
        (21, 44, red[3], red[4], 1),
        (10, 46, org[5], None, 2),
        (2, 39, pnk[5], None, 2),     # stray petal outside left edge
        # Lower entrance section (y=48..59)
        (7, 49, pnk[4], pnk[5], 0),
        (22, 48, wht[6], pnk[5], 1),
        (12, 51, pnk[3], pnk[4], 0),
        (19, 52, pnk[5], None, 2),
        (8, 54, red[4], pnk[4], 1),
        (23, 55, pnk[4], pnk[5], 1),
        (15, 56, wht[6], None, 2),
        (10, 58, pnk[4], pnk[5], 0),
        (20, 58, org[4], org[5], 0),
        (29, 53, red[4], None, 2),    # stray petal outside right edge
    ]
    for px_x, px_y, mcol, acol, shape in petals:
        if shape == 2:
            c.px(px_x, px_y, mcol)
        elif shape == 0:
            c.px(px_x, px_y, acol or mcol)
            c.px(px_x + 1, px_y, mcol)
        else:
            c.px(px_x, px_y, acol or mcol)
            c.px(px_x + 1, px_y, mcol)
            c.px(px_x, px_y + 1, mcol)

    # A few tiny fallen emerald/sage rose leaves nestled among the border petals
    for lx, ly, lcol in [(8, 15, grn[4]), (22, 24, mos[4]), (9, 43, grn[4]), (22, 54, mos[4])]:
        c.px(lx, ly, lcol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w03-wed-arch", 4, 3, "Class A", make_wed_arch),
    ("fm-w03-wed-pew", 3, 2, "Class A", make_wed_pew),
    ("fm-w03-wed-cake", 2, 2, "Class A", make_wed_cake),
    ("fm-w03-wed-table", 4, 2, "Class A", make_wed_table),
    ("fm-w03-wed-podium", 2, 2, "Class A", make_wed_podium),
    ("fm-w03-wed-bell", 3, 4, "Class A", make_wed_bell),
    ("fm-w03-wed-pillar", 1, 2, "Class A", make_wed_pillar),
    ("fm-w03-wed-harp", 2, 3, "Class A", make_wed_harp),
    ("fm-w03-wed-sign", 2, 2, "Class A", make_wed_sign),
    ("fm-w03-wed-aisle", 2, 4, "Class C (decal)", make_wed_aisle),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 356
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM03 Farm Valley Ranch/Forest/Mine/Harbor - Batch fm03_b07 Country Chapel & Wedding (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
