#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM04 batch gm04_b02.

Slug: gm04_cursed_forest_carriage / Batch: gm04_b02
Title: 검은 장미 덤불·가시 울타리·고딕 미로 생울타리·독버섯 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered organic foliage, thorny brambles,
stone-coped manor hedges, bioluminescent toadstools, ribbed pumpkins, mossy logs, and moonflowers.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "gm04_b02"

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
    """Crisp pixel-art canvas strictly locked to gothic-manor.json RGBA tuples."""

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
# Gothic Shrub & Understory Helpers
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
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
            jag = 0.09 * math.sin(ang * 11.0 + seed) + 0.06 * math.cos(ang * 7.0 + seed * 1.9)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.76 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[0])


def draw_leaf_cluster(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.28,
) -> None:
    """Multi-lobed scalloped gothic shrub foliage tuft (never smooth circles!)."""
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.45) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.83) % 6.28
    p2 = (seed * 3.17) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            scallop = (
                spikiness * 0.54 * abs(math.sin(ang * 4.5 + p1))
                - spikiness * 0.24
                + spikiness * 0.35 * math.cos(ang * 11.0 + p2)
            )
            if math.hypot(dx, dy) <= 1.0 + scallop:
                mask.add((x, y))

    for x, y in mask:
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            if dx + dy < -0.45 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c2)
            elif dx + dy < 0.15:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 29 + gy * 17 + seed * 7) % 15) / 15.0 - 0.5
        crevice = ((x * 13 + y * 23 + seed) % 9 == 0) and dy > -0.15
        illum = -(dx * 0.52 + dy * 0.66) + tuft * 0.38
        if crevice and illum < 0.25:
            col = c1
        elif illum > 0.58:
            col = c5
        elif illum > 0.28:
            col = c4
        elif illum > 0.0:
            col = c3
        elif illum > -0.26:
            col = c2
        else:
            col = c1
        c.px(x, y, col)


def draw_rose_bloom(c: Canvas, rx: int, ry: int, dark_rose: bool = False, large: bool = True) -> None:
    """Crisp swirled gothic rose bloom drawn AFTER shrub outlining so petals shine cleanly."""
    rd = R["red"]
    mp = R["maple"]
    kr = R["kuro"]
    if dark_rose:
        # Velvety ink-black / deep burgundy gothic rose
        if large:
            c.rect(rx - 1, ry - 1, rx + 2, ry + 1, kr[0])
            c.px(rx - 2, ry, kr[0])
            c.px(rx, ry - 2, mp[1])
            c.px(rx + 1, ry - 2, kr[1])
            c.px(rx - 1, ry - 1, mp[2])
            c.px(rx, ry - 1, mp[3])  # swirled velvet center petal
            c.px(rx + 1, ry, mp[1])
            c.px(rx, ry, kr[1])
            c.px(rx - 1, ry + 1, mp[1])
        else:
            c.rect(rx, ry, rx + 1, ry + 1, kr[0])
            c.px(rx, ry, mp[2])
            c.px(rx + 1, ry, mp[1])
    else:
        # Dramatic blood-crimson gothic rose
        if large:
            c.rect(rx - 1, ry - 1, rx + 2, ry + 1, rd[1])
            c.px(rx - 2, ry, rd[0])
            c.px(rx + 2, ry + 1, rd[0])
            c.px(rx, ry - 2, rd[3])
            c.px(rx + 1, ry - 2, rd[2])
            c.px(rx - 1, ry - 1, rd[4])
            c.px(rx, ry - 1, rd[5])  # bright crimson petal swirl highlight
            c.px(rx + 1, ry - 1, rd[2])
            c.px(rx, ry, rd[3])
            c.px(rx + 1, ry, rd[1])
            c.px(rx - 1, ry + 1, rd[2])
        else:
            c.rect(rx, ry, rx + 1, ry + 1, rd[1])
            c.px(rx, ry, rd[4])
            c.px(rx + 1, ry, rd[2])


SHRUB_EMERALD = [
    R["ink"][0],
    R["foliage"][0],
    R["green"][0],
    R["foliage"][2],
    R["foliage"][3],
    R["foliage"][5],
]
SHRUB_HEDGE = [
    R["ink"][0],
    R["navy"][0],
    R["midori"][1],
    R["midori"][2],
    R["midori"][4],
    R["midori"][5],
]
SHRUB_MIDNIGHT = [
    R["ink"][0],
    R["navy"][1],
    R["foliage"][0],
    R["foliage"][1],
    R["foliage"][3],
    R["teal"][3],
]


# ---------------------------------------------------------------------------
# 10 Gothic Shrub, Hedge, Fungi & Understory Generators (gm04_b02)
# ---------------------------------------------------------------------------
def make_flr_ros() -> Canvas:
    """gm-w04-flr-ros (3x2 = 48x32): Lush thorny crimson & ink-black rosebush."""
    c = Canvas(3, 2)
    draw_scalloped_shadow(c, 24.0, 27.0, 19.5, 3.8, seed=11)

    # Gnarled thorny stems at base & jutting twig thorns
    dw = R["darkwood"]
    for sx, sy0, sy1 in [(14, 22, 27), (23, 21, 28), (33, 22, 27)]:
        c.vline(sx, sy0, sy1, dw[1])
        c.vline(sx - 1, sy0 + 1, sy1, dw[3])

    # Multi-lobed scalloped dark-emerald thorny foliage
    lobes = [
        (11.0, 20.5, 7.8, 6.0, 21),
        (37.0, 21.0, 7.8, 6.0, 22),
        (24.0, 22.0, 9.5, 6.5, 23),
        (16.5, 14.0, 8.2, 6.4, 24),
        (31.5, 14.5, 8.2, 6.4, 25),
        (24.0, 11.5, 8.5, 6.2, 26),
    ]
    for lx, ly, rx, ry, sd in lobes:
        draw_leaf_cluster(c, lx, ly, rx, ry, SHRUB_EMERALD, seed=sd, spikiness=0.30)

    # Sharp woody thorns sticking out from perimeter
    for tx, ty, dx, dy in [
        (4, 19, -1, -1), (8, 12, -1, -1), (18, 6, 0, -1),
        (31, 6, 1, -1), (41, 13, 1, -1), (44, 20, 1, 0),
    ]:
        c.px(tx, ty, dw[2])
        c.px(tx + dx, ty + dy, R["cedar"][4])

    # Dramatic blood-crimson AND velvety ink-black roses (drawn AFTER outlining)
    roses = [
        (11, 18, False, True),
        (16, 11, True, True),
        (23, 9, False, True),
        (29, 13, False, True),
        (36, 18, True, True),
        (20, 19, False, True),
        (27, 21, True, False),
        (14, 23, True, False),
        (33, 10, False, False),
        (39, 22, False, False),
    ]
    for rx, ry, is_dark, is_lg in roses:
        draw_rose_bloom(c, rx, ry, dark_rose=is_dark, large=is_lg)

    # Fallen crimson rose petals on ground shadow
    for px_x, px_y in [(8, 28), (19, 29), (35, 28), (40, 27)]:
        c.px(px_x, px_y, R["red"][3])
    return c


def make_flr_thn() -> Canvas:
    """gm-w04-flr-thn (4x2 = 64x32): Wicked tangled dark bramble & thorn barrier wall."""
    c = Canvas(4, 2)
    draw_scalloped_shadow(c, 32.0, 27.5, 28.0, 3.5, seed=21)

    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ink = R["ink"]

    # Deep dark foliage tufts trapped inside bramble thicket
    for lx, ly, rx, ry, sd in [
        (12.0, 21.0, 7.0, 5.2, 31),
        (25.0, 19.5, 7.5, 5.8, 32),
        (39.0, 20.0, 7.5, 5.8, 33),
        (51.5, 21.5, 6.8, 5.0, 34),
    ]:
        draw_leaf_cluster(c, lx, ly, rx, ry, SHRUB_MIDNIGHT, seed=sd, spikiness=0.34)

    # Interlaced thorny bramble arches spanning x=3..60
    arches = [
        (4, 27, 16, 8, 28, 27),
        (14, 27, 27, 6, 40, 27),
        (25, 27, 38, 7, 51, 27),
        (37, 27, 49, 9, 60, 27),
        (8, 25, 22, 13, 35, 26),
        (29, 26, 44, 12, 57, 25),
    ]
    for idx, (x0, y0, xm, ym, x1, y1) in enumerate(arches):
        steps = 36
        for s in range(steps + 1):
            t = s / steps
            mt = 1.0 - t
            bx = int(round(mt * mt * x0 + 2 * mt * t * xm + t * t * x1))
            by = int(round(mt * mt * y0 + 2 * mt * t * ym + t * t * y1))
            # 3px thick gnarled woody vine
            c.px(bx, by + 1, ink[0])
            c.px(bx, by, dw[1] if idx % 2 == 0 else wd[1])
            c.px(bx, by - 1, wd[4] if t < 0.65 else wd[2])
            # Wicked pale-tipped thorns every 4 steps
            if s % 4 == 2:
                tdx = -1 if s < steps // 2 else 1
                tdy = -1 if (s + idx) % 2 == 0 else 1
                c.px(bx + tdx, by + tdy - 1, dw[3])
                c.px(bx + tdx * 2, by + tdy * 2 - 1, cd[5])

    # Cross-lashed horizontal barbed vine runners
    for y_run, ph in [(15, 0.0), (21, 2.2)]:
        for x in range(5, 59):
            yy = y_run + int(round(2.2 * math.sin(x * 0.24 + ph)))
            c.px(x, yy + 1, ink[0])
            c.px(x, yy, dw[2])
            if x % 5 == 0:
                c.px(x, yy - 1, cd[4])
                c.px(x - 1, yy - 2, cd[5])

    # Withered crimson buds & petals caught on thorns
    for wx, wy in [(13, 14), (21, 10), (31, 16), (39, 11), (48, 15), (54, 19), (17, 27), (43, 28)]:
        c.px(wx, wy, R["maple"][3])
        c.px(wx + 1, wy, R["red"][2])
    return c


def make_flr_hed() -> Canvas:
    """gm-w04-flr-hed (4x3 = 64x48): Tall manicured gothic manor hedge wall with stone coping & ivy."""
    c = Canvas(4, 3)
    draw_scalloped_shadow(c, 32.0, 43.0, 29.5, 3.6, seed=31)

    st = R["stone"]
    ink = R["ink"]
    mid = R["midori"]
    fol = R["foliage"]
    nav = R["navy"]

    # 3/4 Orthographic Hedge Body: Top plane (y=9..18) + Front vertical wall (y=19..36)
    # Jagged manicured micro-leaf silhouette along top & side edges
    for y in range(9, 37):
        jag_l = 1 if ((y * 7) % 5 == 0) else 0
        jag_r = 1 if ((y * 11) % 5 == 0) else 0
        x0 = 5 + jag_l
        x1 = 58 - jag_r
        for x in range(x0, x1 + 1):
            if y == 9 and ((x * 5) % 4 == 0):
                continue
            if x == x0 or x == x1 or y == 9:
                c.px(x, y, mid[2] if (y <= 14 and x < 54) else ink[0])
                continue
            gx = x // 2
            gy = y // 2
            h_mix = ((gx * 73) ^ (gy * 149) ^ (gx * gy * 19)) % 17
            tuft = h_mix / 17.0 - 0.5
            if y <= 17:
                # Visible 3/4 flat manicured TOP plane catching cool moonlight
                v_top = (y - 9) / 8.0
                illum = 0.48 - v_top * 0.22 - (x / 64.0) * 0.14 + tuft * 0.42
                if illum > 0.45:
                    col = mid[5]
                elif illum > 0.22:
                    col = mid[4]
                elif illum > 0.02:
                    col = mid[3]
                else:
                    col = mid[2]
            elif y == 18:
                # Crisp front bevel highlight ridge between top plane and front elevation
                col = mid[4] if (h_mix % 3 != 0 and x < 52) else mid[2]
            else:
                # Shaded vertical front elevation with clustered boxwood leaf pockets
                v_fr = (y - 19) / 17.0
                pocket = (((x * 31) ^ (y * 67)) % 11 == 0)
                illum = -0.10 - v_fr * 0.32 - (x / 64.0) * 0.16 + tuft * 0.34
                if pocket:
                    col = nav[0] if v_fr > 0.45 else ink[1]
                elif illum > 0.06:
                    col = mid[3]
                elif illum > -0.18:
                    col = mid[2]
                elif illum > -0.38:
                    col = mid[1]
                else:
                    col = nav[0]
            c.px(x, y, col)

    # Weathered gothic limestone base curb/coping (y=36..43) + carved corner pilasters
    c.rect(4, 36, 59, 43, ink[0])
    c.hline(5, 58, 36, st[4])  # top stone coping lip catching moonlight
    c.hline(5, 58, 37, st[3])
    for y in range(38, 43):
        for x in range(5, 59):
            joint = (x in (18, 32, 46)) or (y == 40 and (x % 14 < 7))
            if joint:
                c.px(x, y, st[1])
            else:
                c.px(x, y, st[2] if y < 41 else st[1])

    # Left & Right carved gothic stone end-pilasters with finial caps
    for px0 in (3, 55):
        c.rect(px0, 32, px0 + 5, 43, ink[0])
        c.hline(px0 + 1, px0 + 4, 31, st[5])  # finial cap highlight
        c.hline(px0, px0 + 5, 32, st[4])
        c.rect(px0 + 1, 33, px0 + 4, 42, st[3])
        c.vline(px0 + 1, 33, 42, st[4])
        c.vline(px0 + 4, 33, 42, st[1])
        c.rect(px0 + 2, 35, px0 + 3, 40, st[2])

    # Trailing dark-emerald ivy tendrils spilling over stone coping
    for ix, iy_end in [(13, 41), (14, 42), (26, 40), (27, 42), (28, 39), (41, 41), (42, 40), (50, 42)]:
        for yy in range(35, iy_end + 1):
            c.px(ix, yy, fol[3] if yy < 38 else fol[1])
            c.px(ix + 1, yy, ink[0])
    return c


def make_flr_top() -> Canvas:
    """gm-w04-flr-top (2x3 = 32x48): Sculpted spiral evergreen topiary in weathered stone urn."""
    c = Canvas(2, 3)
    draw_scalloped_shadow(c, 16.0, 44.0, 10.0, 3.0, seed=41)

    st = R["stone"]
    ink = R["ink"]
    dw = R["darkwood"]

    # Weathered gothic carved stone urn (y=32..44)
    c.rect(9, 42, 22, 44, ink[0])
    c.hline(10, 21, 42, st[3])
    c.hline(10, 21, 43, st[1])
    # Urn pedestal waist
    c.rect(12, 39, 19, 41, ink[0])
    c.rect(13, 39, 18, 41, st[2])
    c.px(13, 39, st[4])
    # Fluted urn bowl & wide rim (y=32..38)
    for y in range(33, 39):
        hw = 7 - (y - 33) // 2
        x0, x1 = 16 - hw, 16 + hw - 1
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            flute = (x % 2 == 0)
            u = (x - x0) / max(1, x1 - x0)
            if u < 0.32:
                c.px(x, y, st[4] if flute else st[3])
            elif u < 0.70:
                c.px(x, y, st[3] if flute else st[2])
            else:
                c.px(x, y, st[1])
    # Urn rim lip & dark soil bed
    c.rect(7, 31, 24, 33, ink[0])
    c.hline(8, 23, 31, st[5])
    c.hline(8, 23, 32, st[3])
    # Moss patch on stone urn
    c.px(11, 35, R["moss"][2])
    c.px(12, 36, R["moss"][3])

    # Central woody stem peeking inside spiral gaps
    c.vline(15, 10, 31, dw[3])
    c.vline(16, 10, 31, dw[1])

    # 3.5-turn Helical Spiral Topiary Cone (y=6..30)
    spiral_lobes = [
        # Turn 1 (bottom widest)
        (12.5, 28.0, 6.2, 3.6, 51),
        (17.5, 26.8, 6.6, 3.8, 52),
        (20.0, 25.2, 5.2, 3.4, 53),
        # Turn 2 (mid)
        (12.5, 21.2, 5.4, 3.4, 54),
        (16.5, 19.8, 5.8, 3.5, 55),
        (19.0, 18.4, 4.6, 3.2, 56),
        # Turn 3 (upper)
        (13.5, 14.4, 4.4, 3.0, 57),
        (16.5, 13.0, 4.6, 3.0, 58),
        # Finial spire tuft
        (15.8, 8.2, 3.2, 3.4, 59),
    ]
    for lx, ly, rx, ry, sd in spiral_lobes:
        draw_leaf_cluster(c, lx, ly, rx, ry, SHRUB_HEDGE, seed=sd, spikiness=0.25)
    c.px(15, 4, R["midori"][4])
    c.px(16, 4, ink[0])
    return c


def make_flr_msh() -> Canvas:
    """gm-w04-flr-msh (2x2 = 32x32): Bioluminescent teal & crimson forest toadstools on rotten bark."""
    c = Canvas(2, 2)
    draw_scalloped_shadow(c, 16.0, 27.0, 12.5, 3.2, seed=51)

    dw = R["darkwood"]
    ms = R["moss"]
    tl = R["teal"]
    rd = R["red"]
    kn = R["kinari"]
    ink = R["ink"]

    # Rotten mossy bark base chunk (x=4..27, y=22..28)
    c.polygon([(4, 26), (8, 22), (23, 22), (27, 26), (24, 28), (7, 28)], ink[0])
    c.polygon([(5, 26), (9, 23), (22, 23), (26, 26), (23, 27), (8, 27)], dw[2])
    for mx, my in [(8, 23), (9, 23), (10, 24), (19, 23), (20, 24), (21, 24), (14, 25)]:
        c.px(mx, my, ms[3] if (mx + my) % 2 == 0 else ms[2])
    # Faint teal bioluminescent reflection on rotten bark
    for gx, gy in [(11, 24), (12, 25), (15, 24), (16, 25)]:
        c.px(gx, gy, tl[2])

    def draw_toadstool(
        sx0: int, sy0: int, sx1: int, sy1: int, cw: int, ch: int, is_teal: bool
    ) -> None:
        # Curved pale stalk
        c.line(sx0 - 1, sy0, sx1 - 1, sy1, kn[3])
        c.line(sx0, sy0, sx1, sy1, kn[2])
        c.line(sx0 + 1, sy0, sx1 + 1, sy1, ink[0])
        # Under-gill shadow / glow
        c.hline(sx1 - cw + 1, sx1 + cw - 1, sy1, tl[3] if is_teal else kn[1])
        # Domed cap
        for dy in range(-ch, 1):
            t = abs(dy) / max(1, ch)
            hw = int(round(cw * math.sqrt(max(0.0, 1.0 - t * t * 0.88))))
            y = sy1 + dy
            for dx in range(-hw, hw + 1):
                x = sx1 + dx
                is_border = (dx == -hw or dx == hw or dy == -ch)
                if is_teal:
                    if is_border:
                        col = tl[1] if dx + dy < 0 else ink[0]
                    elif dx + dy < -cw * 0.35:
                        col = tl[5]
                    elif dx < cw * 0.25:
                        col = tl[4]
                    else:
                        col = tl[2]
                else:
                    if is_border:
                        col = rd[0] if dx + dy < 0 else ink[0]
                    elif dx + dy < -cw * 0.30:
                        col = rd[4]
                    elif dx < cw * 0.30:
                        col = rd[2]
                    else:
                        col = rd[1]
                c.px(x, y, col)
        # Luminous spots / warts AFTER cap outline
        if is_teal:
            c.px(sx1 - cw // 2, sy1 - ch // 2, R["foliage"][6])
            if cw >= 4:
                c.px(sx1 + 1, sy1 - ch + 2, R["foliage"][6])
                c.px(sx1 + cw // 2, sy1 - 1, tl[5])
        else:
            c.px(sx1 - cw // 2, sy1 - ch // 2, kn[5])
            if cw >= 4:
                c.px(sx1 + 1, sy1 - ch + 2, kn[4])
                c.px(sx1 + cw // 2, sy1 - 1, kn[3])

    # Back-to-front cluster of 6 eerie toadstools
    draw_toadstool(10, 23, 8, 15, 4, 4, is_teal=False)   # mid-left crimson cap
    draw_toadstool(22, 23, 24, 14, 5, 4, is_teal=True)   # right glowing teal cap
    draw_toadstool(15, 24, 15, 9, 6, 5, is_teal=True)    # tall hero central teal toadstool
    draw_toadstool(19, 25, 20, 19, 4, 3, is_teal=False)  # front-right crimson toadstool
    draw_toadstool(12, 25, 11, 20, 3, 3, is_teal=True)   # front-left small glowing teal
    draw_toadstool(25, 25, 26, 22, 2, 2, is_teal=False)  # tiny right sprout
    return c


def make_flr_pum() -> Canvas:
    """gm-w04-flr-pum (3x2 = 48x32): Twisted autumn vines with ribbed orange & ghostly pale pumpkins."""
    c = Canvas(3, 2)
    draw_scalloped_shadow(c, 24.0, 26.5, 20.0, 3.8, seed=61)

    ink = R["ink"]
    mid = R["midori"]
    org = R["orange"]
    cw = R["coolwhite"]
    ch = R["cha"]

    # Dead autumn leaves & curling thorny gourd vines on ground
    for lx, ly, rx, ry, sd in [
        (11.0, 21.0, 6.5, 4.2, 62),
        (25.0, 22.0, 8.0, 4.5, 63),
        (37.0, 21.5, 6.5, 4.2, 64),
    ]:
        draw_leaf_cluster(c, lx, ly, rx, ry, SHRUB_HEDGE, seed=sd, spikiness=0.32)

    for fx, fy, fcol in [
        (6, 25, ch[4]), (7, 25, ch[5]), (14, 28, R["maple"][3]), (22, 28, ch[5]),
        (31, 28, org[2]), (41, 25, R["maple"][2]), (42, 26, ch[4]),
    ]:
        c.px(fx, fy, fcol)

    def draw_ribbed_pumpkin(cx: int, cy: int, rx: int, ry: int, cols: list[RGBA], stem_dx: int) -> None:
        # cols: [outline, shadow, mid_dark, mid_lit, bright, highlight]
        p0, p1, p2, p3, p4, p5 = cols
        for y in range(cy - ry - 1, cy + ry + 2):
            for x in range(cx - rx - 1, cx + rx + 2):
                u = (x - cx) / max(1.0, rx)
                v = (y - cy) / max(1.0, ry)
                # Scalloped vertical pumpkin ribs!
                rib_bump = 0.08 * math.cos(u * math.pi * 3.0)
                d = math.hypot(u, v / (1.0 + rib_bump))
                if d <= 1.0:
                    if d >= 0.84:
                        c.px(x, y, p1 if (u + v < -0.3) else p0)
                    else:
                        rib_groove = abs(math.sin(u * math.pi * 2.5)) < 0.24
                        illum = -u * 0.48 - v * 0.55
                        if rib_groove:
                            col = p2 if illum > 0.0 else p1
                        elif illum > 0.42:
                            col = p5
                        elif illum > 0.14:
                            col = p4
                        elif illum > -0.16:
                            col = p3
                        else:
                            col = p2
                        c.px(x, y, col)
        # Curled woody pumpkin stem on top navel
        c.px(cx, cy - ry + 1, p1)
        c.line(cx, cy - ry, cx + stem_dx, cy - ry - 3, ch[3])
        c.px(cx + stem_dx, cy - ry - 3, ch[5])
        c.px(cx + 1, cy - ry, ink[0])

    PUMP_ORANGE = [ink[0], org[0], org[1], org[2], org[3], org[4]]
    PUMP_GHOST = [ink[0], R["stone"][1], cw[1], cw[2], cw[4], cw[5]]
    PUMP_RUST = [ink[0], ch[1], org[0], org[1], org[2], org[3]]

    # Back-right medium rust pumpkin
    draw_ribbed_pumpkin(36, 19, 6, 5, PUMP_RUST, 2)
    # Hero large burnt-orange ribbed gothic pumpkin (center-left)
    draw_ribbed_pumpkin(18, 18, 8, 6, PUMP_ORANGE, -2)
    # Eerie ghostly moon-white pumpkin (front-right)
    draw_ribbed_pumpkin(30, 22, 6, 5, PUMP_GHOST, 1)
    # Small warted gourd (front-left)
    draw_ribbed_pumpkin(9, 23, 4, 3, PUMP_RUST, -1)

    # Curled vine tendrils wrapping over ground
    for vx, vy in [(4, 23), (5, 22), (6, 23), (25, 25), (26, 26), (42, 22), (43, 21), (44, 22)]:
        c.px(vx, vy, mid[3])
    return c


def make_flr_ivy() -> Canvas:
    """gm-w04-flr-ivy (2x2 = 32x32): Cracked grey gothic urn overflowing with dark ivy & violet blooms."""
    c = Canvas(2, 2)
    draw_scalloped_shadow(c, 16.0, 28.0, 10.5, 2.8, seed=71)

    st = R["stone"]
    ink = R["ink"]
    fol = R["foliage"]
    nav = R["navy"]
    pk = R["pink"]

    # Weathered cracked gothic stone urn (x=7..24, y=13..28)
    c.rect(10, 26, 21, 28, ink[0])
    c.hline(11, 20, 26, st[3])
    c.hline(11, 20, 27, st[1])
    c.rect(12, 23, 19, 25, st[2])
    c.vline(12, 23, 25, ink[0])
    c.vline(19, 23, 25, ink[0])
    # Wide sculpted bowl (y=15..22)
    for y in range(15, 23):
        hw = 8 - (y - 15) // 2
        x0, x1 = 16 - hw, 16 + hw - 1
        c.px(x0 - 1, y, ink[0])
        c.px(x1 + 1, y, ink[0])
        for x in range(x0, x1 + 1):
            u = (x - x0) / max(1, x1 - x0)
            c.px(x, y, st[4] if u < 0.28 else (st[3] if u < 0.65 else st[1]))
    # Diagonal dark crack down stone bowl
    for cx_k, cy_k in [(17, 16), (16, 17), (16, 18), (17, 19), (18, 20), (18, 21)]:
        c.px(cx_k, cy_k, ink[0])
        c.px(cx_k - 1, cy_k, st[5])

    # Urn rim (partially covered by cascading ivy)
    c.rect(6, 13, 25, 15, ink[0])
    c.hline(7, 24, 13, st[5])
    c.hline(7, 24, 14, st[2])

    # Lush dark-emerald ivy mound overflowing urn mouth
    draw_leaf_cluster(c, 12.0, 11.0, 6.2, 4.6, SHRUB_EMERALD, seed=72, spikiness=0.30)
    draw_leaf_cluster(c, 20.0, 11.5, 6.0, 4.5, SHRUB_EMERALD, seed=73, spikiness=0.30)
    draw_leaf_cluster(c, 16.0, 8.8, 6.4, 4.4, SHRUB_EMERALD, seed=74, spikiness=0.28)

    # Cascading trailing ivy vines & heart leaves spilling down front & sides
    vines = [
        [(8, 13), (6, 16), (5, 20), (6, 24), (5, 27)],
        [(13, 13), (12, 17), (13, 21), (12, 25)],
        [(21, 13), (22, 17), (23, 21), (22, 25)],
        [(24, 14), (26, 18), (26, 22), (25, 26)],
    ]
    for vpts in vines:
        for i in range(len(vpts) - 1):
            x0, y0 = vpts[i]
            x1, y1 = vpts[i + 1]
            c.line(x0, y0, x1, y1, fol[1])
            c.px(x0 - 1, y0 + 1, fol[3])
            c.px(x0 + 1, y0 + 1, ink[0])
            c.px(x1, y1, fol[4] if x1 < 16 else fol[2])

    # Nocturnal violet-indigo & dusky-rose blooms nestled in ivy (drawn AFTER outlining)
    for bx, by, is_violet in [(11, 9, True), (17, 7, False), (21, 10, True), (7, 18, True), (13, 19, False), (23, 18, True)]:
        if is_violet:
            c.px(bx, by, nav[5])
            c.px(bx + 1, by, nav[3])
            c.px(bx, by + 1, nav[4])
        else:
            c.px(bx, by, pk[4])
            c.px(bx + 1, by, pk[2])
            c.px(bx, by + 1, pk[3])
    return c


def make_flr_frn() -> Canvas:
    """gm-w04-flr-frn (2x2 = 32x32): Dense nocturnal clump of deep blue-green gothic forest ferns."""
    c = Canvas(2, 2)
    draw_scalloped_shadow(c, 16.0, 26.5, 12.0, 3.8, seed=81)

    ink = R["ink"]
    nav = R["navy"]
    fol = R["foliage"]
    tl = R["teal"]

    # Dark core rosette shadow
    c.ellipse(16.0, 21.0, 5.5, 3.8, ink[0])
    c.ellipse(16.0, 21.0, 4.0, 2.5, nav[0])

    def draw_fern_frond(ang_deg: float, length: float, curve: float, bright: bool) -> None:
        rad = math.radians(ang_deg)
        steps = int(length * 1.6)
        px_x, px_y = 16.0, 21.0
        for s in range(1, steps + 1):
            t = s / steps
            # Arching 3/4 droop
            cur_ang = rad + curve * (t * t)
            fx = 16.0 + math.cos(cur_ang) * (length * t)
            fy = 21.0 + math.sin(cur_ang) * (length * t * 0.78) + 2.6 * (t * t)
            ix, iy = int(round(fx)), int(round(fy))
            px_x, px_y = fx, fy
            # Central rachis spine
            spine_col = (tl[4] if t < 0.6 else tl[3]) if bright else (fol[2] if t < 0.5 else fol[1])
            c.px(ix, iy, spine_col)
            c.px(ix, iy + 1, ink[0])
            # Serrated paired pinnae leaflets perpendicular to frond!
            if s % 2 == 0 and 0.14 < t < 0.94:
                pin_len = int(round(3.2 * math.sin(t * math.pi)))
                nx = -math.sin(cur_ang)
                ny = math.cos(cur_ang) * 0.78
                for side in (-1, 1):
                    for p in range(1, pin_len + 1):
                        lx = int(round(fx + side * nx * p))
                        ly = int(round(fy + side * ny * p))
                        if p == pin_len:
                            c.px(lx, ly, ink[0] if (not bright or ly > iy) else tl[2])
                        else:
                            c.px(lx, ly, (tl[5] if side < 0 and t < 0.55 else fol[3]) if bright else nav[1])
        # Tip pixel
        c.px(int(round(px_x)), int(round(px_y)), tl[4] if bright else fol[1])

    # Lower shadow-tier fronds
    for ang, ln, crv in [(-155, 13.5, -0.25), (-115, 12.5, -0.15), (-65, 12.5, 0.15), (-25, 13.5, 0.25), (15, 12.5, 0.20), (165, 12.5, -0.20)]:
        draw_fern_frond(ang, ln, crv, bright=False)

    # Upper moonlit blue-green fronds
    for ang, ln, crv in [(-175, 13.0, -0.22), (-135, 13.5, -0.18), (-90, 12.8, 0.05), (-45, 13.2, 0.20), (35, 11.5, 0.18), (145, 11.5, -0.18)]:
        draw_fern_frond(ang, ln, crv, bright=True)

    # Coiled silver-teal fiddlehead shoots unfurling in center!
    for fx, fy, col in [
        (15, 20, tl[3]), (14, 18, tl[4]), (14, 17, tl[5]), (15, 16, fol[6]), (16, 17, tl[4]),
        (17, 20, tl[3]), (18, 18, tl[4]), (18, 17, tl[5]), (17, 17, fol[5]),
    ]:
        c.px(fx, fy, col)
    return c


def make_flr_log() -> Canvas:
    """gm-w04-flr-log (4x2 = 64x32): Fallen mossy dark-oak trunk with pale shelf fungi & thorns."""
    c = Canvas(4, 2)
    draw_scalloped_shadow(c, 32.0, 26.5, 28.5, 3.8, seed=91)

    ink = R["ink"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    mid = R["midori"]
    cr = R["cream"]
    ch = R["cha"]

    # Cylindrical fallen log slightly angled from (x=7, y=17) to (x=57, y=20), radius ~6.2px
    for x in range(7, 58):
        t = (x - 7) / 50.0
        cy = 17.5 + 2.8 * t + 0.6 * math.sin(t * 7.0)
        rad = 6.2 - 0.7 * t
        # Shattered splinter spikes on right broken tail
        if x > 53 and ((int(cy) + x) % 2 == 0):
            rad -= 1.6
        y0 = int(round(cy - rad))
        y1 = int(round(cy + rad))
        for y in range(y0, y1 + 1):
            v = (y - y0) / max(1, y1 - y0)
            if y == y0 or y == y1 or x == 57:
                c.px(x, y, ink[0])
                continue
            bark_furrow = ((x + y * 2) % 5 == 0)
            # Velvety moss blanket draped across upper-left & mid crown of log!
            moss_zone = (0.12 < t < 0.78) and (v < 0.44 + 0.16 * math.sin(x * 0.35))
            if moss_zone:
                if v < 0.22:
                    col = mid[5] if (x + y) % 3 == 0 else ms[4]
                elif v < 0.34:
                    col = mid[3] if (x % 2 == 0) else ms[2]
                else:
                    col = mid[1]
            else:
                if bark_furrow:
                    col = dw[0] if v > 0.45 else dw[2]
                elif v < 0.28:
                    col = wd[4]
                elif v < 0.56:
                    col = dw[3]
                elif v < 0.80:
                    col = dw[2]
                else:
                    col = dw[1]
            c.px(x, y, col)

    # Broken hollow cross-section opening on left end (x=5..10, y=12..23)
    c.ellipse(8.0, 17.5, 3.4, 5.8, ink[0])
    c.ellipse(8.2, 17.5, 2.5, 4.6, cd[3])  # pale splintered sapwood ring
    c.ellipse(8.0, 17.6, 1.6, 3.2, ink[0])  # hollow dark core
    # Jagged wood splinters jutting left
    for sy, sx_len in [(13, 3), (15, 2), (20, 2), (22, 3)]:
        c.hline(6 - sx_len, 7, sy, cd[4])
        c.hline(6 - sx_len, 7, sy + 1, ink[0])

    # Side broken branch stub sticking up at x=39, y=9..15
    c.polygon([(37, 15), (39, 9), (42, 10), (42, 16)], ink[0])
    c.polygon([(38, 15), (39, 10), (41, 10), (41, 15)], dw[3])
    c.px(40, 10, cd[4])

    # Tiered creamy-pale bracket / shelf polypore fungi on front face of log!
    shelves = [(19, 19, 3), (23, 21, 2), (31, 18, 3), (34, 21, 3), (46, 21, 2)]
    for sx, sy, hw in shelves:
        c.hline(sx - hw, sx + hw, sy + 1, ch[4])  # warm tan underside pores
        c.hline(sx - hw, sx + hw, sy, cr[4])
        c.hline(sx - hw + 1, sx + hw - 1, sy - 1, cr[6])

    # Thorny dark bramble vine wrapping right half of log
    for vx in range(41, 55):
        vy = int(round(19.5 + 4.2 * math.sin((vx - 41) * 0.45)))
        c.px(vx, vy, dw[0])
        c.px(vx, vy - 1, wd[3])
        if vx % 3 == 0:
            c.px(vx + 1, vy - 2, cd[5])  # sharp pale thorn
    return c


def make_flr_flw() -> Canvas:
    """gm-w04-flr-flw (2x2 = 32x32): Luminous pale-white moonflowers amid dark velvety foliage."""
    c = Canvas(2, 2)
    draw_scalloped_shadow(c, 16.0, 27.0, 11.5, 3.2, seed=101)

    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    org = R["orange"]

    # Multi-lobed midnight-velvet leaf cushion
    for lx, ly, rx, ry, sd in [
        (10.5, 21.0, 6.2, 4.8, 111),
        (21.5, 21.5, 6.2, 4.8, 112),
        (16.0, 22.5, 7.0, 4.8, 113),
        (13.0, 15.0, 6.4, 5.0, 114),
        (19.5, 15.5, 6.2, 4.8, 115),
    ]:
        draw_leaf_cluster(c, lx, ly, rx, ry, SHRUB_MIDNIGHT, seed=sd, spikiness=0.30)

    def draw_moonflower(mx: int, my: int, large: bool = True) -> None:
        """5-petal luminous star-trumpet moonflower drawn AFTER leaf outlining."""
        if large:
            # Soft blue-silver outer petal glow shadow
            for ox, oy in [(-2, -1), (2, -1), (-1, -2), (1, -2), (-2, 1), (2, 1), (0, 2), (-1, 1), (1, 1)]:
                c.px(mx + ox, my + oy, cw[2])
            # Bright luminous 5-point star petals
            for px_o, py_o in [(0, -2), (-2, 0), (2, 0), (-1, 2), (1, 2), (-1, -1), (1, -1), (-1, 0), (1, 0), (0, 1)]:
                c.px(mx + px_o, my + py_o, wh[5] if (px_o + py_o <= 0) else cw[4])
            c.px(mx, my - 2, wh[6])
            c.px(mx - 2, my, wh[6])
            # Cool moonlight-blue trumpet throat + golden pollen speck
            c.px(mx, my - 1, gl[5])
            c.px(mx, my, org[5])
        else:
            # Spiraled silver-white unopened moonflower bud
            c.px(mx, my + 1, R["foliage"][3])
            c.px(mx, my, cw[3])
            c.px(mx, my - 1, wh[5])
            c.px(mx - 1, my, cw[4])

    # 5 open luminous moonflowers + 3 spiraled buds
    draw_moonflower(11, 14, large=True)
    draw_moonflower(19, 13, large=True)
    draw_moonflower(15, 20, large=True)
    draw_moonflower(8, 21, large=True)
    draw_moonflower(23, 20, large=True)
    draw_moonflower(15, 10, large=False)
    draw_moonflower(24, 14, large=False)
    draw_moonflower(11, 24, large=False)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w04-flr-ros", 3, 2, "Class B", make_flr_ros),
    ("gm-w04-flr-thn", 4, 2, "Class B", make_flr_thn),
    ("gm-w04-flr-hed", 4, 3, "Class A", make_flr_hed),
    ("gm-w04-flr-top", 2, 3, "Class A", make_flr_top),
    ("gm-w04-flr-msh", 2, 2, "Class B", make_flr_msh),
    ("gm-w04-flr-pum", 3, 2, "Class B", make_flr_pum),
    ("gm-w04-flr-ivy", 2, 2, "Class B", make_flr_ivy),
    ("gm-w04-flr-frn", 2, 2, "Class B", make_flr_frn),
    ("gm-w04-flr-log", 4, 2, "Class B", make_flr_log),
    ("gm-w04-flr-flw", 2, 2, "Class B", make_flr_flw),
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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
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

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM04 Cursed Forest & Carriage - Batch gm04_b02 Rosebush, Thorns, Manor Hedge, Topiary, Fungi & Moonflowers (4x QA)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 31, 44, 255),
            outline=(58, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 56, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(38, 44, 58, 255),
            outline=(90, 100, 124, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(236, 240, 248, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 168, 190, 255))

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
