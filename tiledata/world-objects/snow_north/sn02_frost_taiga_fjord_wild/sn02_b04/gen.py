#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b04.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b04
Title: 김 오르는 설원 노천 온천·바위 욕조·온천수 도랑 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with luminous teal mineral hot springs,
rising steam wisps (drawn AFTER outlines), honey-cedar tubs/sauna benches, and decal flagstones.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "sn02_b04"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to snow-north.json RGBA tuples."""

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
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Snow Hot-Spring, Cedar Joinery & Steam Helpers
# ---------------------------------------------------------------------------
def draw_snow_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 3)), min(c.w, int(cx + rx + 4))):
            if c.get_a(x, y) != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 11.0 + seed)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.75 + jag:
                c.px(x, y, ink[1])
            elif dist <= 0.96 + jag:
                c.px(x, y, cw[0] if (x + y) % 2 == 0 else wht[0])


def draw_small_snow_mound(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            bump = 0.12 * math.sin(x * 0.75 + seed)
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))
    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            c.px(x, y, ink[1] if dy > 0.2 else (cw[0] if dx > 0.3 else wht[1]))
        elif -dx * 0.4 - dy * 0.7 > 0.20:
            c.px(x, y, wht[6])
        elif -dx * 0.4 - dy * 0.7 > -0.12:
            c.px(x, y, wht[5])
        else:
            c.px(x, y, cw[2])


def draw_steam_wisp(c: Canvas, x_base: int, y_base: int, height: int, phase: int = 0) -> None:
    """Delicate rising S-curved hot-spring steam wisp (MUST be drawn LAST after outlines!)."""
    wht = R["white"]
    cw = R["coolwhite"]
    for i in range(height):
        y = y_base - i
        if y < 1:
            break
        t = i / max(1, height - 1)
        sway = int(round(1.4 * math.sin(i * 0.58 + phase)))
        x = x_base + sway
        # Airy broken steam wisp segments near the top
        if t > 0.78 and (i % 2 == 1):
            continue
        if 0.20 <= t <= 0.65:
            c.px(x, y, wht[6])
            if i % 2 == 0:
                c.px(x + 1, y, cw[4])
        elif t < 0.20:
            c.px(x, y, cw[4])
        else:
            c.px(x, y, wht[5] if i % 2 == 0 else cw[3])


def draw_rim_boulder(c: Canvas, cx: int, cy: int, rx: int, ry: int, snow_top: bool = True, mossy: bool = False) -> None:
    """Faceted wet hot-spring border rock with optional snow cap and warm moss."""
    stn = R["stone"]
    asp = R["asphalt"]
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    ms = R["moss"]

    pts = [
        (cx - rx, cy + 1),
        (cx - rx + 2, cy - ry + 1),
        (cx, cy - ry),
        (cx + rx - 2, cy - ry + 1),
        (cx + rx, cy + 1),
        (cx + rx - 2, cy + ry),
        (cx - rx + 2, cy + ry),
    ]
    c.polygon(pts, ink[0])
    # Wet dark stone base + sunlit upper rock plane
    c.polygon(
        [(cx - rx + 1, cy + 1), (cx - rx + 2, cy - ry + 2), (cx, cy - ry + 1), (cx + 1, cy + ry - 1), (cx - rx + 2, cy + ry - 1)],
        stn[3],
    )
    c.polygon(
        [(cx, cy - ry + 1), (cx + rx - 2, cy - ry + 2), (cx + rx - 1, cy + 1), (cx + rx - 2, cy + ry - 1), (cx, cy + ry - 1)],
        asp[2],
    )
    if mossy:
        c.hline(cx - rx // 2, cx + rx // 3, cy, ms[3])
        c.px(cx - 1, cy - 1, ms[4])
    if snow_top and ry >= 3:
        for sx in range(cx - rx + 2, cx + rx - 1):
            c.px(sx, cy - ry + 1, wht[6] if sx <= cx + 1 else cw[3])
            if abs(sx - cx) <= rx - 3:
                c.px(sx, cy - ry + 2, wht[5] if sx <= cx else cw[2])


# ---------------------------------------------------------------------------
# 10 Generators for sn02_b04
# ---------------------------------------------------------------------------
def make_spa_big() -> Canvas:
    """1. sn-w02-spa-big (5x4 = 80x64): Wide natural stone-rimmed snow hot spring glowing luminous teal."""
    c = Canvas(5, 4)
    tl = R["teal"]
    fol = R["foliage"]
    gl = R["glass"]
    wht = R["white"]
    asp = R["asphalt"]

    draw_snow_ground_shadow(c, 40.0, 56.0, 35.5, 5.5, seed=11)
    # Outer snowbank apron cradling the hot-spring rock basin
    draw_small_snow_mound(c, 19.0, 52.5, 14.5, 5.0, seed=12)
    draw_small_snow_mound(c, 60.0, 52.5, 14.5, 5.0, seed=13)
    draw_small_snow_mound(c, 40.0, 54.5, 18.0, 4.8, seed=14)

    # Back-row larger natural hot-spring boulders (drawn BEFORE water so water sits cleanly in front of back rocks)
    back_rocks = [
        (15, 27, 8, 6, True, False),
        (26, 21, 9, 6, True, True),
        (40, 19, 10, 6, True, False),
        (54, 21, 9, 6, True, True),
        (65, 27, 8, 6, True, False),
        (10, 35, 7, 6, True, True),
        (70, 35, 7, 6, True, False),
    ]
    for rx_c, ry_c, rrx, rry, snw, msy in back_rocks:
        draw_rim_boulder(c, rx_c, ry_c, rrx, rry, snow_top=snw, mossy=msy)

    # Luminous emerald-teal mineral hot-spring pool surface (cx=40, cy=36.5, rx=28.5, ry=13.0)
    for y in range(22, 51):
        for x in range(10, 71):
            dx = (x - 40.0) / 28.0
            dy = (y - 36.5) / 12.6
            ang = math.atan2(dy, dx)
            cove = 0.06 * math.sin(ang * 5.0 + 0.7) + 0.04 * math.cos(ang * 9.0)
            r = math.hypot(dx, dy)
            if r <= 1.0 + cove:
                if r > 0.91 + cove:
                    # Wet dark mineral-stained submerged stone shelf around water edge
                    c.px(x, y, asp[1] if dy < 0 else asp[2])
                elif dy < -0.58:
                    # Deep shaded mineral water under overhanging back boulders
                    c.px(x, y, tl[1] if r > 0.75 else tl[2])
                elif r < 0.34:
                    # Radiant glowing mineral core!
                    c.px(x, y, fol[6] if (x + y) % 5 != 0 else tl[5])
                elif r < 0.62:
                    c.px(x, y, fol[5] if dy > -0.2 else tl[3])
                else:
                    c.px(x, y, tl[3] if dy > 0 else tl[2])

    # Delicate concentric shimmering water ripples on the mineral pool
    for rx_rip, ry_rip, col in ((19.0, 7.6, tl[4]), (11.5, 4.6, gl[6])):
        for deg in range(0, 360, 8):
            if (deg // 24) % 2 == 0:
                rad = math.radians(deg)
                px_x = int(round(40.0 + rx_rip * math.cos(rad)))
                px_y = int(round(37.0 + ry_rip * math.sin(rad)))
                c.px(px_x, px_y, col)
    c.hline(35, 44, 36, wht[5])

    # Front-row low wet & snow-dusted rim rocks overlapping front edge of pool for true 3/4 depth!
    front_rocks = [
        (13, 44, 7, 5, True, True),
        (24, 48, 8, 5, True, False),
        (38, 50, 8, 4, False, True),
        (51, 49, 8, 5, True, False),
        (64, 45, 7, 5, True, True),
    ]
    for rx_c, ry_c, rrx, rry, snw, msy in front_rocks:
        draw_rim_boulder(c, rx_c, ry_c, rrx, rry, snow_top=snw, mossy=msy)

    # Rising white steam wisps drawn LAST so outlines never overwrite them!
    for sx, sy, sh, ph in ((23, 35, 18, 1), (34, 38, 22, 3), (45, 34, 20, 5), (55, 37, 17, 2), (39, 29, 16, 4)):
        draw_steam_wisp(c, sx, sy, sh, phase=ph)
    return c


def make_spa_tub() -> Canvas:
    """2. sn-w02-spa-tub (3x3 = 48x48): Iron-hooped red cedar outdoor hot tub steaming beneath snow rim."""
    c = Canvas(3, 3)
    cha = R["cha"]
    dw = R["darkwood"]
    stl = R["steel"]
    tl = R["teal"]
    fol = R["foliage"]
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    draw_snow_ground_shadow(c, 24.5, 42.0, 19.0, 4.4, seed=21)
    draw_small_snow_mound(c, 24.0, 41.0, 17.5, 3.6, seed=22)

    cx, rx = 24.0, 16.5
    # Cylindrical red-cedar barrel wall (y=16..40) with curved bottom ellipse (ry_bot=5.5)
    for x in range(int(cx - rx), int(cx + rx) + 1):
        u = (x - cx) / rx  # -1 .. +1
        if abs(u) > 1.0:
            continue
        y_top = int(round(16.5 + 6.2 * math.sqrt(max(0.0, 1.0 - u * u)) * 0.15))
        y_bot = int(round(36.0 + 5.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        is_stave_seam = (x - int(cx - rx)) % 4 == 0
        for y in range(17, y_bot + 1):
            if abs(u) > 0.93 or y == y_bot:
                c.px(x, y, dw[0])
                continue
            # Two curved forged-steel barrel hoops following cylinder curvature!
            hoop1_y = int(round(22.5 + 3.8 * math.sqrt(max(0.0, 1.0 - u * u))))
            hoop2_y = int(round(31.0 + 4.4 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y in (hoop1_y, hoop1_y + 1, hoop2_y, hoop2_y + 1):
                if u < -0.25:
                    col = stl[5] if (x % 5 == 0) else stl[4]  # steel highlight + rivets
                elif u < 0.40:
                    col = stl[3]
                else:
                    col = stl[1]
                c.px(x, y, col)
                continue
            if is_stave_seam:
                col = cha[1] if u > 0 else cha[2]
            elif u < -0.35:
                col = cha[6]
            elif u < 0.20:
                col = cha[5]
            elif u < 0.62:
                col = cha[3]
            else:
                col = cha[1]
            c.px(x, y, col)

    # 3/4 Elliptical open cedar rim + glowing hot teal bathwater (cx=24, cy=17, rx=16.5, ry=6.5)
    for y in range(10, 25):
        for x in range(7, 42):
            dx = (x - 24.0) / 16.5
            dy = (y - 17.0) / 6.5
            r = math.hypot(dx, dy)
            if r <= 1.03:
                if r > 0.84:
                    # Thick wooden tub rim
                    c.px(x, y, dw[0] if r > 0.96 else (cha[6] if dx + dy < 0.1 else cha[4]))
                else:
                    # Inner submerged wooden wall at top edge + luminous teal water
                    if dy < -0.48:
                        c.px(x, y, cha[2] if dy < -0.64 else tl[2])
                    elif r < 0.35:
                        c.px(x, y, fol[6])
                    elif r < 0.62:
                        c.px(x, y, fol[5] if dy > -0.1 else tl[4])
                    else:
                        c.px(x, y, tl[3])

    # Floating little cedar sake tray on water + water ripples
    c.rect(27, 16, 31, 18, cha[5])
    c.px(29, 16, wht[6])
    c.hline(17, 23, 18, wht[5])

    # Fresh snow cushion perched on the back-left cedar tub rim
    for sx in range(9, 23):
        sy = int(round(17.0 - 6.2 * math.sqrt(max(0.0, 1.0 - ((sx - 24.0) / 16.5) ** 2))))
        c.px(sx, sy - 1, cw[1])
        c.px(sx, sy, wht[6])
        c.px(sx, sy + 1, wht[5] if sx < 18 else cw[3])

    # Warm rising white steam curls (drawn AFTER all outlines)
    draw_steam_wisp(c, 18, 16, 13, phase=1)
    draw_steam_wisp(c, 24, 15, 14, phase=3)
    draw_steam_wisp(c, 30, 16, 12, phase=5)
    return c


def make_spa_spt() -> Canvas:
    """3. sn-w02-spa-spt (2x3 = 32x48): Carved spruce spout pouring steaming emerald-cyan spring water."""
    c = Canvas(2, 3)
    cha = R["cha"]
    dw = R["darkwood"]
    tl = R["teal"]
    fol = R["foliage"]
    wht = R["white"]
    yel = R["yellow"]

    draw_snow_ground_shadow(c, 16.5, 42.5, 12.5, 3.6, seed=31)
    draw_small_snow_mound(c, 16.0, 41.5, 11.5, 3.0, seed=32)

    # Mossy stone catch-basin at bottom (x=5..27, y=31..42)
    draw_rim_boulder(c, 10, 36, 5, 4, snow_top=True, mossy=True)
    draw_rim_boulder(c, 22, 36, 5, 4, snow_top=True, mossy=True)
    c.ellipse(17.0, 38.0, 7.5, 3.2, tl[2])
    c.ellipse(17.5, 38.0, 5.5, 2.2, fol[5])

    # Vertical carved spruce standpost on left (x=7..13, y=7..38)
    c.rect(7, 8, 13, 37, dw[0])
    c.rect(8, 9, 9, 36, cha[5])
    c.rect(10, 9, 11, 36, cha[3])
    c.vline(12, 9, 36, cha[1])
    # Snow cap on top of vertical spruce post
    c.hline(7, 13, 6, R["coolwhite"][1])
    c.rect(7, 7, 13, 8, wht[6])
    c.hline(8, 13, 9, R["coolwhite"][3])

    # Angled carved wooden flume trough jutting right from post (x=9..23, y=15..22)
    c.polygon([(8, 15), (23, 19), (23, 23), (8, 19)], dw[0])
    c.line(9, 16, 22, 19, tl[4])   # hot water visible inside open wooden trough!
    c.line(9, 17, 22, 20, cha[5])
    c.line(9, 18, 22, 21, cha[3])
    # Hemp rope lashing binding spout to post
    c.rect(9, 15, 12, 19, yel[2])
    c.vline(10, 15, 19, yel[4])

    # Pouring emerald-cyan hot-spring waterfall stream from spout lip (x=21..23, y=21..38)
    for y in range(21, 39):
        c.px(21, y, fol[6] if y % 3 != 0 else wht[6])
        c.px(22, y, fol[5] if y % 2 == 0 else tl[4])
        c.px(23, y, tl[3])
    # Frothy white splash foam at impact in stone basin
    c.hline(19, 24, 38, wht[6])
    c.px(18, 37, wht[5])
    c.px(25, 37, fol[6])

    # Front rim stone & rising steam wisps
    draw_rim_boulder(c, 15, 41, 5, 3, snow_top=False, mossy=True)
    draw_steam_wisp(c, 19, 34, 11, phase=1)
    draw_steam_wisp(c, 25, 35, 14, phase=3)
    return c


def make_spa_scr() -> Canvas:
    """4. sn-w02-spa-scr (4x2 = 64x32): Vertical cedar-plank outdoor windbreak screen hung with towels."""
    c = Canvas(4, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    stn = R["stone"]
    wht = R["white"]
    cw = R["coolwhite"]
    crm = R["cream"]
    blu = R["blue"]

    draw_snow_ground_shadow(c, 32.5, 27.5, 27.5, 3.0, seed=41)

    # Stone footing blocks under left & right end posts
    for px0 in (6, 52):
        c.rect(px0 - 1, 24, px0 + 5, 28, dw[0])
        c.rect(px0, 25, px0 + 4, 27, stn[3])
        c.hline(px0, px0 + 3, 25, stn[5])

    # Vertical honey-cedar plank screen panel (x=10..52, y=7..25)
    c.rect(10, 7, 52, 25, dw[0])
    for x in range(11, 52):
        seam = (x - 11) % 4 == 0
        for y in range(8, 25):
            if seam:
                c.px(x, y, cha[1])
            elif (x - 11) % 4 == 1:
                c.px(x, y, cha[5] if y < 18 else cha[4])
            else:
                c.px(x, y, cha[4] if y < 19 else cha[3])

    # Horizontal cross-brace rail at y=12..13 & y=22..23
    c.hline(11, 51, 12, cha[6])
    c.hline(11, 51, 13, cha[2])
    c.hline(11, 51, 22, cha[5])
    c.hline(11, 51, 23, cha[1])

    # Sturdy 3/4 end timber posts (x=6..10 & x=52..56, y=5..26)
    for px0 in (6, 52):
        c.rect(px0, 5, px0 + 4, 25, dw[0])
        c.vline(px0 + 1, 6, 24, cha[5])
        c.vline(px0 + 2, 6, 24, cha[3])
        c.vline(px0 + 3, 6, 24, cha[1])

    # Snow blanket along the pitched top cap beam (x=5..57, y=3..7)
    for x in range(5, 58):
        c.px(x, 3, cw[1])
        c.px(x, 4, wht[6])
        c.px(x, 5, wht[5] if x < 48 else cw[3])
        if x % 5 != 0:
            c.px(x, 6, cw[2])

    # Two bath towels hung neatly over the upper cross-rail!
    # Towel 1: Fluffy folded warm-white bath towel (x=17..26, y=11..21)
    c.rect(16, 11, 27, 22, cw[0])
    c.rect(17, 12, 26, 20, crm[5])
    c.hline(17, 26, 12, wht[6])
    c.hline(17, 26, 19, blu[3])  # classic Nordic spa stripe near hem
    c.hline(17, 26, 21, crm[3])

    # Towel 2: Folded Nordic ice-blue bath towel (x=34..42, y=11..19)
    c.rect(33, 11, 43, 20, dw[0])
    c.rect(34, 12, 42, 18, blu[4])
    c.hline(34, 42, 12, blu[5])
    c.hline(34, 42, 17, wht[5])
    c.hline(34, 42, 19, blu[2])

    # Snowdrifts banked at base
    draw_small_snow_mound(c, 15.0, 27.5, 8.5, 2.0, seed=44)
    draw_small_snow_mound(c, 47.0, 27.5, 8.5, 2.0, seed=45)
    return c


def make_spa_bkt() -> Canvas:
    """5. sn-w02-spa-bkt (2x2 = 32x32): Low cedar bench holding wooden bath bucket, ladle & white towels."""
    c = Canvas(2, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    stl = R["steel"]
    tl = R["teal"]
    wht = R["white"]
    crm = R["cream"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 13.0, 2.8, seed=51)
    draw_small_snow_mound(c, 16.0, 27.0, 11.5, 2.2, seed=52)

    # Low 3/4 cedar bath bench (top plane x=4..27, y=15..21; legs y=21..27)
    for lx in (6, 23):
        c.rect(lx, 20, lx + 3, 27, dw[0])
        c.vline(lx + 1, 21, 26, cha[4])
        c.vline(lx + 2, 21, 26, cha[2])
    c.polygon([(3, 19), (6, 15), (26, 15), (28, 19), (28, 21), (3, 21)], dw[0])
    c.polygon([(4, 18), (6, 16), (25, 16), (27, 18)], cha[5])
    c.hline(5, 26, 17, cha[3])  # slat gap
    c.hline(4, 27, 20, cha[3])

    # Left on bench: Wooden hinoki bath bucket filled with steaming teal water (x=6..15, y=8..18)
    c.rect(6, 9, 15, 18, dw[0])
    for x in range(7, 15):
        col = cha[6] if x < 10 else (cha[4] if x < 13 else cha[2])
        c.vline(x, 10, 17, col)
    c.hline(7, 14, 12, stl[2])
    c.hline(7, 14, 16, stl[2])
    # Elliptical open bucket top + hot teal water
    c.ellipse(10.5, 9.5, 4.5, 2.0, cha[5])
    c.ellipse(10.5, 9.5, 3.2, 1.2, tl[4])
    c.px(10, 9, tl[5])
    # Wooden dipper ladle resting diagonally across bucket rim!
    c.line(8, 11, 17, 6, cha[6])
    c.line(8, 12, 17, 7, dw[1])
    c.rect(7, 10, 9, 11, cha[7])

    # Right on bench: Stack of two folded fluffy warm-white towels (x=17..26, y=10..18)
    c.rect(17, 11, 26, 18, R["coolwhite"][0])
    c.rect(18, 14, 25, 17, crm[4])
    c.hline(18, 25, 14, wht[5])
    c.rect(18, 11, 25, 13, wht[6])
    c.hline(18, 25, 13, crm[3])

    draw_steam_wisp(c, 10, 7, 5, phase=1)
    return c


def make_spa_sau() -> Canvas:
    """6. sn-w02-spa-sau (2x2 = 32x32): Iron-caged sauna stove piled with glowing heated river stones."""
    c = Canvas(2, 2)
    stl = R["steel"]
    kur = R["kuro"]
    stn = R["stone"]
    org = R["orange"]
    red = R["red"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 11.5, 2.8, seed=61)

    # Forged-iron stone hearth plinth under sauna stove (x=5..26, y=24..28)
    c.polygon([(4, 26), (7, 23), (24, 23), (27, 26), (27, 28), (4, 28)], kur[0])
    c.hline(5, 26, 26, stn[3])
    c.hline(5, 26, 27, stn[1])

    # Cylindrical dark forged-steel kiuas sauna stove body (x=7..24, y=10..26)
    c.rect(7, 11, 24, 26, kur[0])
    for x in range(8, 24):
        u = (x - 8) / 15.0
        col = stl[3] if u < 0.28 else (stl[2] if u < 0.65 else stl[0])
        c.vline(x, 12, 25, col)

    # Glowing amber-red firebox draft grate near lower front (x=12..19, y=20..24)
    c.rect(11, 19, 20, 24, kur[0])
    c.rect(12, 20, 19, 23, red[2])
    c.hline(13, 18, 21, org[4])
    c.hline(14, 17, 22, org[5])
    c.vline(14, 20, 23, kur[1])
    c.vline(17, 20, 23, kur[1])

    # Pile of heated dark river stones heaped in the open upper basket (y=7..14) with glowing ember seams!
    c.ellipse(15.5, 11.5, 8.5, 3.8, red[2])
    c.ellipse(15.5, 11.5, 7.2, 2.8, org[4])
    cobbles = [
        (10, 11, 2, 2), (14, 9, 3, 2), (18, 9, 3, 2), (21, 11, 2, 2),
        (12, 12, 3, 2), (16, 12, 3, 2), (19, 12, 2, 2), (15, 8, 2, 1),
    ]
    for sx, sy, rx, ry in cobbles:
        c.ellipse(sx, sy, rx, ry, kur[1])
        c.px(sx - 1, sy - 1, stn[3])
        c.px(sx, sy + 1, red[3])  # heated underside glow

    # Vertical iron cage ribs gripping the stone basket
    for rx_bar in (8, 11, 15, 19, 23):
        c.vline(rx_bar, 11, 18, stl[4] if rx_bar < 16 else stl[1])
    c.hline(7, 24, 14, stl[3])

    # Pale steam rising off the hot sauna stones (drawn LAST)
    draw_steam_wisp(c, 12, 7, 6, phase=1)
    draw_steam_wisp(c, 16, 6, 5, phase=3)
    draw_steam_wisp(c, 20, 7, 6, phase=5)
    return c


def make_spa_bnc() -> Canvas:
    """7. sn-w02-spa-bnc (3x2 = 48x32): Two-tier warm honey-cedar Nordic sauna bench with birch whisk."""
    c = Canvas(3, 2)
    cha = R["cha"]
    dw = R["darkwood"]
    grn = R["green"]
    mid = R["midori"]
    yel = R["yellow"]

    draw_snow_ground_shadow(c, 24.5, 27.5, 20.5, 3.0, seed=71)

    # Back/upper cedar sauna bench tier (x=5..40, top plane y=6..13, legs down to y=25)
    for lx in (6, 22, 37):
        c.rect(lx, 13, lx + 3, 25, dw[0])
        c.vline(lx + 1, 14, 24, cha[4])
        c.vline(lx + 2, 14, 24, cha[2])

    c.polygon([(5, 11), (9, 6), (41, 6), (38, 11), (38, 14), (5, 14)], dw[0])
    # Slatted 3/4 honey-cedar top planks of upper bench
    for sy, col in ((7, cha[6]), (8, cha[2]), (9, cha[6]), (10, cha[5])):
        shift = (11 - sy) * 3 // 4
        c.hline(6 + shift, 38 + shift, sy, col)
    c.hline(6, 37, 12, cha[5])
    c.hline(6, 37, 13, cha[3])

    # Stepped-forward lower cedar bench tier (x=8..43, top plane y=15..21, legs down to y=27)
    for lx in (9, 25, 40):
        c.rect(lx, 21, lx + 3, 27, dw[0])
        c.vline(lx + 1, 22, 26, cha[5])
        c.vline(lx + 2, 22, 26, cha[2])

    c.polygon([(8, 20), (11, 15), (43, 15), (41, 20), (41, 22), (8, 22)], dw[0])
    for sy, col in ((16, cha[6]), (17, cha[2]), (18, cha[7]), (19, cha[5])):
        shift = (20 - sy) * 2 // 3
        c.hline(9 + shift, 41 + shift, sy, col)
    c.hline(9, 40, 21, cha[4])

    # Leafy green birch-twig sauna whisk (vihta) resting diagonally on upper bench!
    # Handle tied with twine on left (x=17..21, y=9..10) + lush green leaf fan on right (x=21..31, y=6..11)
    c.line(17, 10, 21, 9, cha[2])
    c.px(20, 9, yel[4])
    c.px(20, 10, yel[3])
    c.ellipse(26.0, 8.5, 5.2, 2.4, grn[0])
    c.ellipse(26.0, 8.5, 4.2, 1.7, grn[2])
    for bx, by, bcol in ((23, 8, grn[3]), (25, 7, mid[5]), (27, 8, grn[4]), (29, 8, mid[5]), (26, 9, grn[3])):
        c.px(bx, by, bcol)
    return c


def make_spa_lan() -> Canvas:
    """8. sn-w02-spa-lan (2x3 = 32x48): Carved grey stone lantern glowing soft amber beside hot spring mist."""
    c = Canvas(2, 3)
    stn = R["stone"]
    ink = R["ink"]
    org = R["orange"]
    yel = R["yellow"]
    wht = R["white"]
    cw = R["coolwhite"]
    ms = R["moss"]

    draw_snow_ground_shadow(c, 16.5, 43.0, 11.5, 3.2, seed=81)
    draw_small_snow_mound(c, 16.0, 42.0, 10.5, 2.8, seed=82)

    # Carved granite base pedestal & mossy plinth (y=33..42)
    c.polygon([(7, 41), (9, 36), (23, 36), (25, 41)], ink[0])
    c.polygon([(8, 40), (10, 37), (22, 37), (24, 40)], stn[2])
    c.hline(10, 18, 37, stn[4])
    c.hline(9, 13, 39, ms[3])  # warm moss patch on stone base

    # Stone pillar shaft (x=13..19, y=25..36) + middle platform shelf (x=9..23, y=23..26)
    c.rect(13, 26, 19, 36, ink[0])
    c.vline(14, 26, 35, stn[4])
    c.rect(15, 26, 17, 35, stn[3])
    c.vline(18, 26, 35, stn[1])

    c.rect(9, 23, 23, 26, ink[0])
    c.hline(10, 22, 24, org[3])  # warm amber light spilling onto stone sill!
    c.hline(10, 22, 25, stn[2])

    # Hexagonal stone firebox chamber (x=10..22, y=15..23) glowing soft golden-amber inside!
    c.rect(10, 15, 22, 23, ink[0])
    c.vline(11, 16, 22, stn[3])
    c.vline(21, 16, 22, stn[1])
    # Glowing amber lattice window panes
    c.rect(12, 16, 20, 22, org[3])
    c.rect(13, 17, 19, 21, org[4])
    c.rect(15, 18, 17, 20, yel[5])
    c.vline(16, 16, 22, stn[2])  # carved stone lattice mullion

    # Broad curved granite pagoda roof (x=5..27, y=9..15) crowned with thick fresh snow cap (y=5..12)
    c.polygon([(5, 15), (10, 10), (22, 10), (27, 15)], ink[0])
    c.hline(6, 26, 14, stn[3])
    c.hline(8, 20, 13, stn[4])

    # Plump snow cap on lantern roof + finial knob
    for x in range(6, 27):
        yt = 7 + abs(x - 16) // 3
        c.px(x, yt - 1, cw[1])
        c.px(x, yt, wht[6])
        c.px(x, yt + 1, wht[5] if x < 19 else cw[3])
    c.rect(15, 4, 17, 6, stn[2])
    c.hline(15, 16, 4, wht[6])

    # Tiny icicles & gentle hot-spring mist wisp drifting beside lantern
    c.vline(7, 16, 18, R["glass"][5])
    c.vline(25, 16, 18, R["glass"][5])
    draw_steam_wisp(c, 26, 33, 12, phase=2)
    return c


def make_spa_plg() -> Canvas:
    """9. sn-w02-spa-plg (2x2 = 32x32): Chilled oak cold-plunge barrel with icy blue water & ice cubes."""
    c = Canvas(2, 2)
    wd = R["wood"]
    dw = R["darkwood"]
    stl = R["steel"]
    blu = R["blue"]
    gl = R["glass"]
    wht = R["white"]
    cw = R["coolwhite"]

    draw_snow_ground_shadow(c, 16.5, 27.5, 12.0, 3.0, seed=91)
    draw_small_snow_mound(c, 16.0, 26.8, 11.0, 2.5, seed=92)

    cx, rx = 16.0, 10.5
    # Cool weathered dark-oak cold-plunge barrel cylinder (y=11..26)
    for x in range(int(cx - rx), int(cx + rx) + 1):
        u = (x - cx) / rx
        y_bot = int(round(23.5 + 3.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        seam = (x - int(cx - rx)) % 3 == 0
        for y in range(11, y_bot + 1):
            if abs(u) > 0.91 or y == y_bot:
                c.px(x, y, dw[0])
                continue
            h1 = int(round(14.5 + 2.2 * math.sqrt(max(0.0, 1.0 - u * u))))
            h2 = int(round(20.0 + 2.6 * math.sqrt(max(0.0, 1.0 - u * u))))
            if y in (h1, h2):
                c.px(x, y, stl[5] if u < -0.2 else (stl[3] if u < 0.4 else stl[1]))
            elif seam:
                c.px(x, y, wd[1])
            elif u < -0.30:
                c.px(x, y, wd[5])
            elif u < 0.30:
                c.px(x, y, wd[3])
            else:
                c.px(x, y, wd[1])

    # 3/4 Elliptical barrel opening + icy glacier-blue water (cx=16, cy=10.5, rx=10.5, ry=4.2)
    for y in range(6, 16):
        for x in range(5, 28):
            dx = (x - 16.0) / 10.5
            dy = (y - 10.5) / 4.2
            r = math.hypot(dx, dy)
            if r <= 1.04:
                if r > 0.82:
                    c.px(x, y, dw[0] if r > 0.96 else (cw[4] if dx < 0 else wd[4]))
                elif dy < -0.45:
                    c.px(x, y, blu[1])
                elif r < 0.55:
                    c.px(x, y, gl[4])
                else:
                    c.px(x, y, blu[3])

    # 3 crisp translucent floating ice cubes bobbing in the cold plunge!
    for ix, iy in ((12, 10), (17, 9), (19, 11)):
        c.rect(ix, iy, ix + 2, iy + 1, gl[5])
        c.hline(ix, ix + 1, iy, wht[6])
        c.px(ix + 2, iy + 1, blu[2])

    # Frost & tiny cyan icicles clinging to the chilled barrel rim
    for ix, iy, il in ((8, 13, 3), (13, 15, 4), (21, 14, 3)):
        for k in range(il):
            c.px(ix, iy + k, wht[6] if k == 0 else gl[5])
    return c


def make_spa_stg() -> Canvas:
    """10. sn-w02-spa-stg (3x2 = 48x32, DECAL): Warm wet dark flagstones melted clear of snow."""
    c = Canvas(3, 2)
    asp = R["asphalt"]
    flg = R["flagstone"]
    ms = R["moss"]
    wht = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]

    # DECAL=TRUE: Walkable ground-hugging stepping-stone path! No drop shadow or vertical obstacle height.
    stones = [
        # (cx, cy, rx, ry, seed)
        (11.5, 19.5, 7.2, 4.4, 1),
        (24.0, 12.5, 7.6, 4.6, 2),
        (36.5, 19.0, 7.4, 4.5, 3),
        (23.5, 22.5, 6.4, 3.8, 4),
    ]
    # 1) Soft melted snow/slush rings encircling each warm geothermal stepping stone
    for cx, cy, rx, ry, sd in stones:
        for y in range(max(1, int(cy - ry - 3)), min(c.h - 1, int(cy + ry + 4))):
            for x in range(max(1, int(cx - rx - 3)), min(c.w - 1, int(cx + rx + 4))):
                dx = (x - cx) / (rx + 2.2)
                dy = (y - cy) / (ry + 1.8)
                wob = 0.08 * math.sin(x * 0.8 + sd) + 0.06 * math.cos(y * 0.9 + sd)
                r = math.hypot(dx, dy)
                if 0.72 + wob <= r <= 1.02 + wob:
                    if r > 0.92 + wob:
                        c.px(x, y, cw[1])
                    elif dy < 0:
                        c.px(x, y, wht[6])
                    else:
                        c.px(x, y, cw[3])

    # 2) Flat wet dark geothermal flagstones + warm green moss seams + glossy wet sheen
    for cx, cy, rx, ry, sd in stones:
        for y in range(max(1, int(cy - ry - 1)), min(c.h - 1, int(cy + ry + 2))):
            for x in range(max(1, int(cx - rx - 1)), min(c.w - 1, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                wob = 0.09 * math.sin(x * 0.9 + sd * 2) + 0.07 * math.cos(y * 1.1 + sd)
                r = math.hypot(dx, dy)
                if r <= 1.0 + wob:
                    if r > 0.86 + wob:
                        # 1px flat stone rim + warm green moss pockets
                        is_moss = ((x + y + sd) % 5 == 0) and dy > -0.2
                        c.px(x, y, ms[3] if is_moss else asp[0])
                    elif dy > 0.62:
                        # Subtle 1px stone bevel thickness at front
                        c.px(x, y, asp[1])
                    else:
                        tex = (x * 13 + y * 19 + sd * 7) % 11
                        if tex == 0:
                            c.px(x, y, flg[3])
                        elif dx + dy < -0.35:
                            c.px(x, y, asp[3])
                        else:
                            c.px(x, y, asp[2])
        # Glossy wet water-film highlight streak on each warm stone
        c.hline(int(cx - 3), int(cx), int(cy - 1), gl[5])
        c.px(int(cx - 2), int(cy - 1), wht[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-spa-big", 5, 4, "Class B", make_spa_big),
    ("sn-w02-spa-tub", 3, 3, "Class B", make_spa_tub),
    ("sn-w02-spa-spt", 2, 3, "Class A", make_spa_spt),
    ("sn-w02-spa-scr", 4, 2, "Class B", make_spa_scr),
    ("sn-w02-spa-bkt", 2, 2, "Class B", make_spa_bkt),
    ("sn-w02-spa-sau", 2, 2, "Class B", make_spa_sau),
    ("sn-w02-spa-bnc", 3, 2, "Class B", make_spa_bnc),
    ("sn-w02-spa-lan", 2, 3, "Class A", make_spa_lan),
    ("sn-w02-spa-plg", 2, 2, "Class B", make_spa_plg),
    ("sn-w02-spa-stg", 3, 2, "Class B (decal)", make_spa_stg),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b04 Steaming Snow Hot Springs, Cedar Tub, Sauna Stove, Lantern & Stepping Stones (4x QA)",
        fill=(235, 240, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
