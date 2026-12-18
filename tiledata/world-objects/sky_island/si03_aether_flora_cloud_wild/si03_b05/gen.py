#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b05.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b05
Title: 하늘섬 절벽 폭포·구름 물웅덩이·무지개 샘·수변 갈대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down sky-island waterfalls, azure pools, rainbow mist
cascades, marsh reeds, and surface decals (wat-stp, wat-lot, wat-cld).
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "si03_b05"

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
    """Crisp pixel-art canvas strictly locked to sky-island.json RGBA tuples."""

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
# Stone, Moss, Cloud-Mist & Azure Water Primitives
# ---------------------------------------------------------------------------
def draw_sky_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 2))
    x_max = min(c.w - 1, int(cx + rx + 2))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 10.0 + seed) + 0.05 * math.cos(ang * 7.0 - seed)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.72 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_pale_stone(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1, mossy: float = 0.0) -> None:
    """3/4 pale sky-limestone rock with optional lush emerald moss blanket."""
    stn = R["stone"]
    crm = R["cream"]
    wht = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            bump = 0.14 * math.sin(ang * 5.0 + seed * 1.9) + 0.08 * math.cos(ang * 9.0 - seed)
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))

    for x, y in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        moss_line = -0.55 + mossy * 0.85 + 0.14 * math.sin(dx * 5.0 + seed)
        is_moss = mossy > 0.0 and dy < moss_line
        if edge:
            if is_moss:
                c.px(x, y, fol[1] if dy < 0 else fol[0])
            else:
                c.px(x, y, stn[2] if dx + dy < -0.2 else stn[0])
            continue
        if is_moss:
            if dx + dy < -0.35:
                col = grn[5]
            elif dx + dy < 0.12:
                col = grn[4]
            else:
                col = fol[4] if ((x + y) % 2 == 0) else fol[3]
        else:
            if dy < -0.15:
                col = wht[6] if dx < 0.1 else crm[5]
            elif dx < -0.2:
                col = crm[5]
            elif dx < 0.28:
                col = crm[3]
            else:
                col = stn[2]
        c.px(x, y, col)


def draw_cloud_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    seed: int = 1,
    soft_edge: bool = True,
) -> None:
    """Billowing cumulus cloud/mist lobe with powder-blue underside & sunlit white top."""
    til = R["tile"]
    cw = R["coolwhite"]
    wht = R["white"]
    mask: set[tuple[int, int]] = set()
    for y in range(max(0, int(cy - ry - 3)), min(c.h, int(cy + ry + 4))):
        for x in range(max(0, int(cx - rx - 3)), min(c.w, int(cx + rx + 4))):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if dy > 0:
                dy *= 1.18
            ang = math.atan2(dy, dx)
            bump = 0.20 * math.sin(ang * 5.0 + seed * 1.7) + 0.12 * math.cos(ang * 9.0 + seed * 3.1)
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))

    for x, y in mask:
        edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            if dy < -0.25:
                c.px(x, y, cw[4] if soft_edge else cw[3])
            elif dy < 0.25:
                c.px(x, y, til[5] if soft_edge else til[3])
            else:
                c.px(x, y, til[3] if soft_edge else til[2])
            continue
        illum = -(dx * 0.40 + dy * 0.78)
        if illum > 0.35:
            col = wht[6]
        elif illum > 0.02:
            col = wht[5]
        elif illum > -0.28:
            col = cw[4]
        else:
            col = til[5]
        c.px(x, y, col)


# ---------------------------------------------------------------------------
# 10 Sky-Island Water, Waterfall & Cloud Generators (si03_b05)
# ---------------------------------------------------------------------------
def gen_wat_fll() -> Canvas:
    """si-w03-wat-fll (3x5 = 48x80): Mossy pale-stone cliff waterfall cascading into billowing white mist."""
    c = Canvas(3, 5)

    # Flanking mossy pale-limestone cliff walls left & right (y=8..62)
    for ry_c in [14, 26, 38, 50]:
        draw_pale_stone(c, 10, ry_c, 6.8, 7.5, seed=ry_c, mossy=0.45 if ry_c <= 26 else 0.2)
        draw_pale_stone(c, 38, ry_c, 6.8, 7.5, seed=ry_c + 5, mossy=0.45 if ry_c <= 26 else 0.2)

    # Upper feed basin above cliff lip (y=7..14)
    c.ellipse(24, 11, 11.5, 4.0, R["stone"][1])
    c.ellipse(24, 11, 10.0, 3.0, R["glass"][4])
    c.ellipse(24, 10.8, 7.5, 2.0, R["glass"][5])
    c.hline(19, 28, 10, R["white"][6])

    # Cascading vertical frothy cyan waterfall curtain (x=15..33, y=12..65)
    gls = R["glass"]
    blu = R["blue"]
    tel = R["teal"]
    wht = R["white"]
    for y in range(12, 66):
        # Slight widening & spray toward bottom
        hw = 8.2 + (y - 12) * 0.05
        x0 = int(round(24 - hw))
        x1 = int(round(24 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.px(x, y, blu[2])
                continue
            # Vertical streaming water columns + frothy white foam crests
            stream = (x * 7 + (y // 3)) % 5
            foam_crest = (y in (12, 13, 14)) or ((y + (x % 3) * 2) % 9 == 0)
            if foam_crest and 17 <= x <= 31:
                col = wht[6] if (x + y) % 2 == 0 else gls[6]
            elif stream == 0:
                col = wht[5]
            elif stream in (1, 2):
                col = gls[5]
            elif stream == 3:
                col = tel[4]
            else:
                col = blu[4]
            c.px(x, y, col)

    # Mid-fall protruding wet rock shelf splitting foam slightly (x=21..26, y=34..37)
    draw_pale_stone(c, 23, 35, 3.5, 2.2, seed=99, mossy=0.3)
    c.hline(20, 26, 37, wht[6])

    # Billowing cumulus white mist clouds where waterfall plunges into the sky abyss (y=57..74)
    for lx, ly, rx, ry, sd in [
        (12, 65, 8.0, 5.5, 11),
        (36, 65, 8.0, 5.5, 12),
        (18, 69, 9.0, 6.0, 13),
        (31, 69, 9.0, 6.0, 14),
        (24, 64, 9.5, 5.8, 15),
        (24, 71, 10.5, 5.5, 16),
    ]:
        draw_cloud_puff(c, lx, ly, rx, ry, seed=sd, soft_edge=True)

    # Flying water spray droplets above mist
    for sx, sy in [(11, 56), (37, 55), (16, 59), (32, 58), (8, 61), (40, 60)]:
        c.px(sx, sy, wht[6])
        c.px(sx, sy + 1, gls[6])
    return c


def gen_wat_pol() -> Canvas:
    """si-w03-wat-pol (4x3 = 64x48): Natural pale-stone sky-spring brimming with azure water & lilies."""
    c = Canvas(4, 3)
    draw_sky_shadow(c, 32, 40, 27, 6.0, seed=21)

    # Outer ring of mossy pale-limestone boulders forming natural spring basin
    rim_rocks = [
        (16, 12, 7.5, 4.8, 0.5),
        (28, 10, 8.5, 4.5, 0.6),
        (41, 11, 8.0, 4.5, 0.5),
        (51, 16, 7.2, 5.2, 0.4),
        (10, 18, 6.8, 5.5, 0.4),
        (54, 25, 6.8, 5.5, 0.3),
        (9, 27, 6.8, 5.5, 0.3),
    ]
    for rx_c, ry_c, rx, ry, ms in rim_rocks:
        draw_pale_stone(c, rx_c, ry_c, rx, ry, seed=int(rx_c), mossy=ms)

    # Luminous clear azure sky-water filling the basin (x=11..53, y=13..36)
    for y in range(13, 37):
        for x in range(11, 54):
            dx = (x - 32.0) / 21.0
            dy = (y - 24.5) / 11.2
            dist = math.hypot(dx, dy)
            if dist <= 1.0:
                # Submerged pale stone shelf rim -> turquoise shallows -> deep azure center + cloud reflection!
                cloud_refl = math.hypot((x - 27.0) / 7.5, (y - 21.0) / 3.5) <= 1.0
                if dist > 0.88:
                    col = R["glass"][2] if dy < 0 else R["glass"][4]
                elif cloud_refl:
                    col = R["white"][5] if (x + y) % 3 != 0 else R["glass"][6]
                elif dist > 0.65:
                    col = R["glass"][5] if dy > 0 else R["glass"][4]
                elif dist > 0.35:
                    col = R["blue"][4]
                else:
                    col = R["blue"][3]
                c.px(x, y, col)

    # Shimmering water surface ripples
    c.hline(19, 25, 18, R["white"][6])
    c.hline(35, 42, 27, R["glass"][6])
    c.hline(24, 30, 30, R["glass"][6])

    # Floating sunlit emerald lily pads & sky-lilies inside the pool
    for px_l, py_l, has_pink in [(20, 24, True), (39, 21, False), (34, 29, True)]:
        c.ellipse(px_l, py_l, 3.6, 2.0, R["foliage"][2])
        c.ellipse(px_l, py_l - 0.3, 2.8, 1.5, R["green"][4])
        c.px(px_l + 2, py_l, R["blue"][4])  # lily pad notch
        if has_pink:
            c.hline(px_l - 1, px_l + 1, py_l - 1, R["pink"][5])
            c.px(px_l, py_l - 2, R["white"][6])
            c.px(px_l, py_l - 1, R["yellow"][5])
        else:
            c.hline(px_l - 1, px_l + 1, py_l - 1, R["white"][6])
            c.px(px_l, py_l - 1, R["orange"][5])

    # Foreground lower stone rim enclosing the front of the spring
    for rx_c, ry_c, rx, ry, ms in [
        (15, 35, 7.5, 4.8, 0.35),
        (26, 38, 8.2, 4.5, 0.45),
        (38, 38, 8.2, 4.5, 0.30),
        (49, 34, 7.2, 4.8, 0.40),
    ]:
        draw_pale_stone(c, rx_c, ry_c, rx, ry, seed=int(rx_c + 40), mossy=ms)
    return c


def gen_wat_rnb() -> Canvas:
    """si-w03-wat-rnb (3x4 = 48x64): Sparkling miniature sky-cascade framed by pastel rainbow mist arc."""
    c = Canvas(3, 4)
    draw_sky_shadow(c, 24, 57, 19, 4.8, seed=31)

    # Tiered pale-limestone cascade rock formation
    draw_pale_stone(c, 23, 14, 11.5, 6.8, seed=32, mossy=0.55)
    draw_pale_stone(c, 13, 30, 8.5, 7.5, seed=33, mossy=0.40)
    draw_pale_stone(c, 35, 31, 8.5, 7.5, seed=34, mossy=0.40)
    draw_pale_stone(c, 12, 47, 7.5, 6.5, seed=35, mossy=0.35)
    draw_pale_stone(c, 36, 47, 7.5, 6.5, seed=36, mossy=0.35)

    # Lower turquoise catch-pool
    c.ellipse(24, 51, 13.5, 5.2, R["stone"][1])
    c.ellipse(24, 51, 12.0, 4.2, R["glass"][4])
    c.ellipse(24, 51, 8.5, 2.8, R["glass"][5])

    # Two-stage sparkling turquoise cascade stream (upper drop y=13..31, mid pool y=31..34, lower drop y=34..51)
    for y in range(13, 52):
        hw = 4.2 if y < 32 else 5.4
        for x in range(int(24 - hw), int(24 + hw) + 1):
            if abs(x - 24) >= hw - 0.5:
                c.px(x, y, R["blue"][3])
            elif y in (13, 14, 31, 32, 34, 50, 51) or ((x + y) % 4 == 0):
                c.px(x, y, R["white"][6])
            elif (x + y) % 2 == 0:
                c.px(x, y, R["glass"][6])
            else:
                c.px(x, y, R["teal"][4])

    # Soft white spray mist puffs at cascade base
    draw_cloud_puff(c, 17, 52, 6.2, 4.0, seed=37, soft_edge=True)
    draw_cloud_puff(c, 31, 52, 6.2, 4.0, seed=38, soft_edge=True)
    draw_cloud_puff(c, 24, 54, 6.8, 3.8, seed=39, soft_edge=True)

    # Delicate pastel rainbow mist arc arching gracefully over the cascade spray! (drawn AFTER rocks/water)
    rainbow_bands = [
        (17.5, 12.5, R["pink"][5]),
        (16.3, 11.5, R["orange"][5]),
        (15.1, 10.5, R["yellow"][5]),
        (13.9, 9.5, R["teal"][5]),
        (12.7, 8.5, R["glass"][6]),
    ]
    for rx_a, ry_a, rcol in rainbow_bands:
        for deg in range(192, 349, 4):
            # Airy mist dither along outer ends so it reads like translucent rainbow spray!
            if (deg < 212 or deg > 328) and (deg % 8 != 0):
                continue
            rad = math.radians(deg)
            ax = int(round(24 + math.cos(rad) * rx_a))
            ay = int(round(47 + math.sin(rad) * ry_a))
            c.px(ax, ay, rcol)

    # Sparkling mist motes
    for mx, my in [(9, 38), (39, 37), (24, 24), (18, 44), (30, 44)]:
        c.px(mx, my, R["white"][6])
    return c


def gen_wat_stp() -> Canvas:
    """si-w03-wat-stp (3x2 = 48x32, decal=True): Four smooth stepping stones across sparkling cyan water."""
    c = Canvas(3, 2)
    # Surface decal: NO dark ground shadow! Shallow sparkling cyan stream ripples around 4 stepping stones.
    stones = [(9, 18, 5.2, 3.4), (19, 13, 5.6, 3.6), (29, 18, 5.6, 3.6), (39, 14, 5.0, 3.3)]

    # Shallow sparkling stream water patch & concentric water-rings around each stone
    for sx, sy, rx, ry in stones:
        c.ellipse(sx, sy + 0.5, rx + 3.4, ry + 2.4, R["glass"][4])
        c.ellipse(sx, sy + 0.5, rx + 2.2, ry + 1.5, R["glass"][5])
        # Crisp bright foam ripple ring hugging stone waterline
        for deg in range(0, 360, 18):
            if deg % 36 == 0:
                rad = math.radians(deg)
                wx = int(round(sx + math.cos(rad) * (rx + 1.6)))
                wy = int(round(sy + 0.5 + math.sin(rad) * (ry + 1.1)))
                c.px(wx, wy, R["white"][6] if deg < 180 else R["glass"][6])

    # Connecting shallow stream sparkle ribbons between stones
    for rx_w, ry_w in [(14, 16), (24, 16), (34, 16)]:
        c.ellipse(rx_w, ry_w, 4.5, 2.8, R["glass"][4])
        c.hline(rx_w - 2, rx_w + 2, ry_w, R["glass"][6])

    # Four smooth sun-bleached flat-topped stepping stones
    for idx, (sx, sy, rx, ry) in enumerate(stones):
        # Wet stone bevel base at waterline
        c.ellipse(sx, sy + 1.0, rx, ry, R["stone"][2])
        c.ellipse(sx, sy + 0.5, rx - 0.4, ry - 0.3, R["cream"][3])
        # Flat sun-bleached cream-white top table
        c.ellipse(sx, sy - 0.6, rx - 0.6, ry - 0.7, R["cream"][5])
        c.ellipse(sx - 0.6, sy - 0.9, rx * 0.65, ry * 0.58, R["white"][6])
        if idx in (1, 2):
            c.px(int(sx + rx * 0.4), int(sy - 0.5), R["foliage"][4])
    return c


def draw_lily_pad(c: Canvas, cx: int, cy: int, rx: float, ry: float, notch_dir: int = 1) -> None:
    """Broad 3/4 emerald waterlily pad with classic V-notch & subtle turquoise water ring."""
    # Water ring decal halo
    c.ellipse(cx, cy + 0.5, rx + 1.5, ry + 1.0, R["glass"][4])
    for wx in [int(cx - rx - 1), int(cx + rx + 1)]:
        c.px(wx, cy + 1, R["glass"][6])

    # Pad body
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            # V-notch cutout on one side
            if notch_dir > 0 and dx > 0.25 and abs(dy) < 0.38 * dx:
                continue
            if notch_dir < 0 and dx < -0.25 and abs(dy) < 0.38 * abs(dx):
                continue
            dist = math.hypot(dx, dy)
            if dist <= 1.0:
                if dist > 0.82:
                    col = R["foliage"][1] if dy > 0 else R["foliage"][3]
                elif dx + dy < -0.25:
                    col = R["green"][5]
                elif (x + y) % 3 == 0:
                    col = R["foliage"][4]
                else:
                    col = R["green"][4]
                c.px(x, y, col)


def draw_lotus_bloom(c: Canvas, cx: int, cy: int, is_pink: bool = True) -> None:
    """Multi-petaled pink or pale-blue celestial lotus blossom."""
    cols = (
        (R["pink"][2], R["pink"][4], R["pink"][5], R["white"][6])
        if is_pink
        else (R["blue"][3], R["glass"][5], R["glass"][6], R["white"][6])
    )
    c_shd, c_mid, c_lit, c_hi = cols
    # Outer lotus petals
    c.ellipse(cx, cy, 3.8, 2.4, c_shd)
    for ox, oy in [(-3, 0), (3, 0), (-2, -1), (2, -1), (0, -2), (-2, 1), (2, 1), (0, 2)]:
        c.px(cx + ox, cy + oy, c_lit if oy <= 0 else c_mid)
    # Inner upright petals + golden lotus seedpod heart
    for ox, oy in [(-1, -1), (1, -1), (0, -2), (-1, 0), (1, 0)]:
        c.px(cx + ox, cy + oy, c_hi)
    c.px(cx, cy, R["yellow"][5])
    c.px(cx, cy + 1, R["orange"][4])


def gen_wat_lot() -> Canvas:
    """si-w03-wat-lot (3x2 = 48x32, decal=True): Emerald waterlily pads with pink & pale-blue lotuses."""
    c = Canvas(3, 2)
    # Surface decal: NO dark ground shadow!
    draw_lily_pad(c, 12, 18, 6.8, 4.2, notch_dir=-1)
    draw_lily_pad(c, 24, 12, 6.2, 3.8, notch_dir=1)
    draw_lily_pad(c, 36, 18, 6.8, 4.2, notch_dir=1)
    draw_lily_pad(c, 22, 22, 5.5, 3.4, notch_dir=-1)
    draw_lily_pad(c, 31, 24, 4.2, 2.6, notch_dir=1)

    # Radiant pink & pale-blue lotus blossoms + 1 pink lotus bud
    draw_lotus_bloom(c, 13, 16, is_pink=True)
    draw_lotus_bloom(c, 24, 11, is_pink=False)
    draw_lotus_bloom(c, 35, 17, is_pink=True)
    # Unopened pink lotus bud on front pad
    c.ellipse(22, 20, 1.6, 2.2, R["pink"][3])
    c.px(22, 19, R["pink"][5])
    c.px(22, 18, R["white"][6])
    return c


def draw_golden_iris(c: Canvas, ix: int, iy: int) -> None:
    """Bright golden-yellow 3-petal sky-iris bloom."""
    # Drooping outer falls
    c.px(ix - 2, iy + 1, R["orange"][4])
    c.px(ix + 2, iy + 1, R["orange"][3])
    c.px(ix, iy + 2, R["orange"][4])
    # Upright sunlit golden standards
    c.px(ix - 1, iy, R["orange"][5])
    c.px(ix + 1, iy, R["orange"][5])
    c.px(ix, iy - 1, R["yellow"][5])
    c.px(ix, iy - 2, R["white"][6])
    c.px(ix, iy, R["yellow"][5])


def gen_wat_red() -> Canvas:
    """si-w03-wat-red (2x3 = 32x48): Slender emerald marsh reeds studded with golden-yellow iris blooms."""
    c = Canvas(2, 3)
    # Shallow turquoise water base puddle + mossy bank
    c.ellipse(16, 42, 11.5, 3.5, R["glass"][3])
    c.ellipse(16, 42, 9.8, 2.5, R["glass"][5])
    c.hline(10, 22, 43, R["white"][6])

    # Slender vertical & swaying emerald marsh reed blades
    reeds = [
        (7, 5, 22), (9, 8, 14), (11, 10, 9), (13, 13, 7), (15, 15, 11),
        (17, 18, 6), (19, 20, 10), (21, 23, 13), (23, 25, 18), (25, 27, 24),
    ]
    for xb, xt, yt in reeds:
        steps = max(1, 42 - yt)
        is_lit = xb < 18
        for s in range(steps + 1):
            t = s / steps
            rx = int(round(xt + (xb - xt) * t))
            ry = yt + s
            c.px(rx, ry, R["green"][4] if is_lit else R["foliage"][4])
            if s > 4:
                c.px(rx + 1, ry, R["foliage"][1])
            if s < 5 and is_lit:
                c.px(rx, ry, R["green"][5])

    # 2 warm golden-brown cattail spikes
    for cx_t, cy_t in [(10, 14), (20, 15)]:
        c.rect(cx_t, cy_t, cx_t + 1, cy_t + 5, R["cha"][4])
        c.vline(cx_t, cy_t, cy_t + 4, R["cha"][6])
        c.vline(cx_t, cy_t - 3, cy_t - 1, R["straw"][5])

    # 4 bright golden-yellow sky-iris blooms!
    for ix, iy in [(13, 13), (18, 10), (8, 21), (24, 19)]:
        draw_golden_iris(c, ix, iy)
    return c


def gen_wat_spg() -> Canvas:
    """si-w03-wat-spg (2x2 = 32x32): Crystal-rimmed limestone spring bubbling with glowing turquoise water."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 26, 12, 3.8, seed=71)

    # Back limestone boulders + cyan crystal points around spring collar
    for rx_c, ry_c in [(9, 15), (16, 13), (23, 15)]:
        draw_pale_stone(c, rx_c, ry_c, 4.8, 3.5, seed=rx_c, mossy=0.35)
    # Glowing cyan crystal points on back rim
    for bx, by, tx, ty in [(11, 13, 9, 8), (21, 13, 23, 8), (16, 11, 16, 6)]:
        c.polygon([(bx - 2, by), (bx + 2, by), (tx, ty)], R["glass"][5])
        c.line(bx, by, tx, ty, R["white"][6])

    # Glowing turquoise bubbling spring basin (x=8..24, y=15..24)
    c.ellipse(16, 19.5, 8.8, 4.6, R["teal"][1])
    c.ellipse(16, 19.5, 7.6, 3.8, R["teal"][3])
    c.ellipse(16, 19.5, 5.4, 2.7, R["teal"][4])
    c.ellipse(16, 19.0, 3.5, 1.8, R["glass"][6])
    # Central active bubbling spring dome
    c.ellipse(16, 18.0, 2.2, 1.5, R["white"][6])

    # Front pale limestone spring lip + side crystal
    for rx_c, ry_c in [(8, 21), (24, 21), (13, 24), (19, 24)]:
        draw_pale_stone(c, rx_c, ry_c, 4.2, 3.0, seed=rx_c + 20, mossy=0.25)

    # Rising turquoise & white water bubbles floating above the spring!
    for bx, by, big in [(14, 14, True), (18, 12, False), (15, 9, False), (19, 16, True)]:
        if big:
            c.rect(bx, by, bx + 1, by + 1, R["glass"][5])
            c.px(bx, by, R["white"][6])
        else:
            c.px(bx, by, R["white"][6])
    return c


def gen_wat_mos() -> Canvas:
    """si-w03-wat-mos (3x2 = 48x32): Glistening pale-stone riverbank rocks blanketed in lush green moss."""
    c = Canvas(3, 2)
    # Wet turquoise riverbank splash puddles around stone bases
    c.ellipse(24, 24, 19.5, 4.8, R["glass"][3])
    c.ellipse(24, 24, 17.5, 3.8, R["glass"][5])

    # 3 glistening pale-stone riverbank boulders heavily blanketed in plush green moss (mossy=0.72)
    draw_pale_stone(c, 15, 17, 9.2, 7.2, seed=81, mossy=0.72)
    draw_pale_stone(c, 33, 18, 8.5, 6.8, seed=82, mossy=0.70)
    draw_pale_stone(c, 24, 21, 7.8, 5.6, seed=83, mossy=0.75)

    # Wet specular water-droplet glints & waterline foam
    c.hline(10, 16, 25, R["white"][6])
    c.hline(29, 36, 26, R["white"][6])
    for gx, gy in [(12, 13), (22, 18), (32, 14), (17, 20), (37, 20)]:
        c.px(gx, gy, R["white"][6])
        c.px(gx + 1, gy, R["glass"][6])
    return c


def gen_wat_log() -> Canvas:
    """si-w03-wat-log (3x2 = 48x32): Fallen pale birch trunk bridging shallow water with mushrooms & flowers."""
    c = Canvas(3, 2)
    # Shallow sparkling cyan stream running diagonally underneath the fallen birch log!
    for y in range(7, 28):
        cx_s = 24 + int((y - 17) * 0.45)
        hw = 7.5
        c.hline(int(cx_s - hw), int(cx_s + hw), y, R["glass"][4])
        c.hline(int(cx_s - hw + 2), int(cx_s + hw - 2), y, R["glass"][5])
        if y % 4 == 0:
            c.hline(cx_s - 3, cx_s + 2, y, R["white"][6])

    # Mossy bank stones anchoring left & right ends of log
    draw_pale_stone(c, 8, 20, 4.8, 3.5, seed=91, mossy=0.6)
    draw_pale_stone(c, 40, 17, 4.8, 3.5, seed=92, mossy=0.6)

    # Fallen cylindrical white-birch trunk bridging left-low (x=6,y=19) -> right-mid (x=41,y=15)
    for x in range(6, 42):
        t = (x - 6) / 35.0
        cy = 18.5 - 3.0 * t
        y0 = int(round(cy - 3.6))
        y1 = int(round(cy + 3.6))
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1:
                c.px(x, y, R["stone"][1])
                continue
            v = (y - y0) / max(1, y1 - y0)
            lenticel = ((x + y) % 6 == 0) and (0.2 < v < 0.75)
            if lenticel:
                col = R["stone"][2]
            elif v < 0.35:
                col = R["white"][6]
            elif v < 0.68:
                col = R["coolwhite"][4]
            else:
                col = R["coolwhite"][2]
            c.px(x, y, col)

    # Hollow dark-wood cut end-ring on right end of birch trunk (x=41, y=15.5)
    c.ellipse(41, 15.5, 2.2, 3.4, R["stone"][1])
    c.ellipse(41, 15.5, 1.5, 2.5, R["wood"][1])

    # Lush emerald moss pads on top of log + tiny golden shelf mushrooms + sky-blue flowers!
    for mx_p, my_p, rx_m in [(14, 14, 4.5), (27, 13, 5.2), (35, 12, 3.5)]:
        c.ellipse(mx_p, my_p, rx_m, 1.8, R["foliage"][2])
        c.ellipse(mx_p, my_p - 0.3, rx_m - 0.7, 1.2, R["green"][4])
    # Tiny golden shelf mushrooms on bark
    for sx, sy in [(19, 17), (21, 18), (32, 16)]:
        c.hline(sx - 1, sx + 1, sy, R["orange"][4])
        c.px(sx, sy - 1, R["yellow"][5])
    # Tiny sky-blue blossoms on moss
    for fx, fy in [(14, 13), (26, 12), (29, 13)]:
        c.px(fx, fy, R["white"][6])
        c.px(fx - 1, fy, R["glass"][6])
        c.px(fx + 1, fy, R["blue"][4])
    return c


def gen_wat_cld() -> Canvas:
    """si-w03-wat-cld (4x2 = 64x32, decal=True): Billowing sunlit white & powder-blue cumulus cloud bank."""
    c = Canvas(4, 2)
    # Surface/cliff-edge decal: NO dark ground drop-shadow!
    # Back/lower powder-blue cumulus base lobes
    for lx, ly, rx, ry, sd in [
        (11, 20, 8.5, 5.8, 101),
        (23, 21, 9.5, 6.0, 102),
        (37, 21, 10.0, 6.0, 103),
        (51, 20, 9.0, 5.8, 104),
    ]:
        draw_cloud_puff(c, lx, ly, rx, ry, seed=sd, soft_edge=True)

    # Upper & foreground sunlit billowing cumulus domes
    for lx, ly, rx, ry, sd in [
        (16, 15, 8.8, 6.5, 105),
        (46, 15, 8.8, 6.5, 106),
        (31, 13, 10.5, 7.5, 107),
        (23, 18, 8.2, 5.5, 108),
        (39, 18, 8.2, 5.5, 109),
    ]:
        draw_cloud_puff(c, lx, ly, rx, ry, seed=sd, soft_edge=True)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-wat-fll", 3, 5, "A", gen_wat_fll),
    ("si-w03-wat-pol", 4, 3, "B", gen_wat_pol),
    ("si-w03-wat-rnb", 3, 4, "A", gen_wat_rnb),
    ("si-w03-wat-stp", 3, 2, "B", gen_wat_stp),
    ("si-w03-wat-lot", 3, 2, "B", gen_wat_lot),
    ("si-w03-wat-red", 2, 3, "A", gen_wat_red),
    ("si-w03-wat-spg", 2, 2, "B", gen_wat_spg),
    ("si-w03-wat-mos", 3, 2, "B", gen_wat_mos),
    ("si-w03-wat-log", 3, 2, "B", gen_wat_log),
    ("si-w03-wat-cld", 4, 2, "B", gen_wat_cld),
]


# ---------------------------------------------------------------------------
# Strict 1-Pass Validation & 4x QA Sheet Renderer
# ---------------------------------------------------------------------------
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
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Aether Flora & Cloud Wild - Batch si03_b05 Sky Waterfalls, Azure Pools, Rainbow Cascade & Cloud Decals (4x QA)",
        fill=(235, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 35, 46, 255),
            outline=(62, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 3:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 48, 60, 255),
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 244, 252, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 196, 255))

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
