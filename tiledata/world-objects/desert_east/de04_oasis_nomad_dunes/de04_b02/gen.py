#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE04 batch de04_b02.

Slug: de04_oasis_nomad_dunes / Batch: de04_b02
Title: 사막 선인장·알로에·협죽도·오아시스 연못·사암 바위 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view. Respects decal=true on
de-w04-flr-lot and de-w04-flr-stp, and draws water sparkles AFTER outlining.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "de04_b02"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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

    def outline(self, col: RGBA) -> None:
        """Add 1px exterior dark outline around opaque pixels."""
        orig = self.buf[:, :, 3] == 255
        for y in range(self.h):
            for x in range(self.w):
                if orig[y, x]:
                    continue
                if (
                    (x > 0 and orig[y, x - 1])
                    or (x + 1 < self.w and orig[y, x + 1])
                    or (y > 0 and orig[y - 1, x])
                    or (y + 1 < self.h and orig[y + 1, x])
                ):
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.08 * math.sin(ang * 12.0) + 0.05 * math.cos(ang * 7.0)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.76 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_sand_mound(c: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    ced = R["cedar"]
    crm = R["cream"]
    ink = R["ink"]
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            d = math.hypot(dx, dy)
            if d <= 1.0:
                if d > 0.85:
                    c.px(x, y, ink[0] if dy > 0 else ced[2])
                elif dx + dy < -0.2:
                    c.px(x, y, crm[4])
                elif dx + dy < 0.35:
                    c.px(x, y, ced[5])
                else:
                    c.px(x, y, ced[3])


def draw_serrated_puff(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.25,
) -> None:
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.4) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))
    p1 = (seed * 1.73) % 6.28
    p2 = (seed * 2.91) % 6.28
    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            tooth = spikiness * 0.6 * math.sin(ang * 7.0 + p1) + spikiness * 0.4 * math.cos(ang * 13.0 + p2)
            if math.hypot(dx, dy) <= 1.0 + tooth:
                mask.add((x, y))
    for x, y in mask:
        edge = (x - 1, y) not in mask or (x + 1, y) not in mask or (x, y - 1) not in mask or (x, y + 1) not in mask
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            c.px(x, y, c1 if dx + dy < -0.3 else c0)
            continue
        tuft = (((x // 2) * 31 + (y // 2) * 17 + seed) % 13) / 13.0 - 0.5
        illum = -(dx * 0.5 + dy * 0.65) + tuft * 0.35
        if illum > 0.52:
            c.px(x, y, c5)
        elif illum > 0.22:
            c.px(x, y, c4)
        elif illum > -0.05:
            c.px(x, y, c3)
        elif illum > -0.30:
            c.px(x, y, c2)
        else:
            c.px(x, y, c1)


# ---------------------------------------------------------------------------
# 10 Desert Flora, Oasis Pool, Lotus Decal & Sandstone Objects (de04_b02)
# ---------------------------------------------------------------------------
def make_flr_cac() -> Canvas:
    """de-w04-flr-cac (2x4 = 32x64): Tall fluted emerald desert saguaro cactus with twin curved arms."""
    c = Canvas(2, 4)
    grn = R["green"]
    fol = R["foliage"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 58.0, 10.5, 3.2)
    draw_sand_mound(c, 16, 57, 8, 2)

    def fluted_col(x: int, y: int, x0: int, x1: int) -> RGBA:
        if x == x0 or x == x1:
            return ink[0]
        span = max(1, x1 - x0)
        u = (x - x0) / span
        # Fluted vertical ribs with sunlit left crest and dark rib grooves
        rib = (x - x0) % 2 == 0
        if u < 0.32:
            return fol[5] if rib else grn[3]
        elif u < 0.65:
            return grn[3] if rib else grn[1]
        else:
            return grn[2] if rib else grn[0]

    # Left curved arm: exits stem at y=36..40, curves out to cx=6.5, rises vertically to y=19
    for y in range(19, 41):
        if y >= 34:
            t = (y - 34) / 6.0
            cx = 6.5 + 5.5 * (t * t)
            hw = 2.8
        else:
            cx = 6.5
            hw = 2.8 if y > 21 else (2.2 if y == 20 else 1.4)
        xa, xb = int(round(cx - hw)), int(round(cx + hw))
        for x in range(xa, xb + 1):
            col = ink[0] if y == 19 else fluted_col(x, y, xa, xb)
            c.px(x, y, col)
    # Elbow under-curve outline on left arm
    c.hline(7, 12, 41, ink[0])

    # Right curved arm: exits stem at y=41..45, curves out to cx=25.0, rises to y=25
    for y in range(25, 46):
        if y >= 39:
            t = (y - 39) / 6.0
            cx = 25.0 - 5.0 * (t * t)
            hw = 2.6
        else:
            cx = 25.0
            hw = 2.6 if y > 27 else (2.0 if y == 26 else 1.2)
        xa, xb = int(round(cx - hw)), int(round(cx + hw))
        for x in range(xa, xb + 1):
            col = ink[0] if y == 25 else fluted_col(x, y, xa, xb)
            c.px(x, y, col)
    c.hline(20, 25, 46, ink[0])

    # Main central fluted saguaro column (cx=16, y=8..57)
    for y in range(8, 58):
        if y == 8:
            hw = 2.0
        elif y == 9:
            hw = 3.2
        elif y == 10:
            hw = 4.0
        elif y > 53:
            hw = 4.2
        else:
            hw = 4.6
        xa, xb = int(round(16.0 - hw)), int(round(16.0 + hw))
        for x in range(xa, xb + 1):
            if y == 8 or (y == 57 and x != xa and x != xb):
                c.px(x, y, ink[0])
            else:
                c.px(x, y, fluted_col(x, y, xa, xb))

    # Tiny pale saguaro spines along ribs
    for sx, sy in [(11, 16), (11, 26), (21, 18), (21, 31), (14, 22), (18, 36), (14, 48), (4, 25), (27, 31)]:
        c.px(sx, sy, crm[5])

    # Crown of tiny yellow & white-gold saguaro blossoms on the 3 tips (drawn crisp on top)
    for bx, by in [(14, 7), (17, 7), (16, 6), (6, 18), (7, 18), (25, 24)]:
        c.px(bx, by, yel[5])
        c.px(bx, by + 1, org[4])
        c.px(bx - 1, by, yel[3])

    return c


def make_flr_prk() -> Canvas:
    """de-w04-flr-prk (3x2 = 48x32): Clustered spiny green prickly-pear pads studded with crimson pears."""
    c = Canvas(3, 2)
    fol = R["foliage"]
    grn = R["green"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    crm = R["cream"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 27.5, 18.0, 3.2)
    draw_sand_mound(c, 24, 27, 15, 2)

    def draw_pad(cx: float, cy: float, rx: float, ry: float, tilt: float, bright: bool, seed: int) -> None:
        cs, sn = math.cos(tilt), math.sin(tilt)
        mask: set[tuple[int, int]] = set()
        for y in range(max(0, int(cy - ry - 3)), min(c.h, int(cy + ry + 4))):
            for x in range(max(0, int(cx - rx - 3)), min(c.w, int(cx + rx + 4))):
                dx, dy = x - cx, y - cy
                ux = (dx * cs + dy * sn) / rx
                uy = (-dx * sn + dy * cs) / ry
                # Slightly narrower base (paddle/pear pad shape)
                w_mod = 1.0 - 0.18 * uy
                if (ux / max(0.4, w_mod)) ** 2 + uy * uy <= 1.0:
                    mask.add((x, y))
        for x, y in mask:
            edge = (x - 1, y) not in mask or (x + 1, y) not in mask or (x, y - 1) not in mask or (x, y + 1) not in mask
            if edge:
                c.px(x, y, ink[0])
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            # Areole spine dot
            if (x + seed) % 4 == 0 and (y + seed) % 4 == 0:
                c.px(x, y, crm[5])
            elif dx + dy < -0.35:
                c.px(x, y, fol[5] if bright else fol[4])
            elif dx + dy < 0.25:
                c.px(x, y, (fol[4] if bright else grn[2]))
            else:
                c.px(x, y, grn[1] if bright else fol[1])

    # Back tier pads
    draw_pad(15.0, 18.0, 4.8, 5.8, -0.35, False, 1)
    draw_pad(24.0, 16.0, 5.2, 6.2, 0.05, False, 2)
    draw_pad(33.0, 18.5, 4.8, 5.6, 0.35, False, 3)

    # Mid & front overlapping paddle clusters
    draw_pad(10.5, 22.0, 4.5, 4.8, -0.50, True, 4)
    draw_pad(19.5, 22.5, 5.0, 5.2, -0.15, True, 5)
    draw_pad(28.5, 22.5, 5.0, 5.2, 0.18, True, 6)
    draw_pad(37.5, 22.5, 4.4, 4.6, 0.48, True, 7)
    draw_pad(18.0, 12.0, 4.2, 5.0, -0.22, True, 8)
    draw_pad(29.0, 12.5, 4.2, 5.0, 0.25, True, 9)

    # Bright crimson prickly-pear fruits ("tunas") crowning the upper pad rims
    fruits = [(15, 7), (19, 6), (27, 7), (32, 8), (8, 17), (12, 16), (36, 17), (40, 18), (23, 10)]
    for fx, fy in fruits:
        c.px(fx, fy, red[4])
        c.px(fx + 1, fy, red[2])
        c.px(fx, fy + 1, red[3])
        c.px(fx + 1, fy + 1, ink[0])
        c.px(fx, fy - 1, pnk[4])  # sunny ruby crown highlight

    # One bright yellow cactus blossom in center-left
    c.px(21, 16, yel[5])
    c.px(22, 16, yel[4])
    c.px(21, 17, yel[3])

    return c


def make_flr_alo() -> Canvas:
    """de-w04-flr-alo (2x2 = 32x32): Spiky blue-green desert agave/aloe rosette with orange flower stalk."""
    c = Canvas(2, 2)
    tel = R["teal"]
    mid = R["midori"]
    org = R["orange"]
    red = R["red"]
    yel = R["yellow"]
    crm = R["cream"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 27.5, 12.0, 3.0)
    draw_sand_mound(c, 16, 27, 9, 2)

    def draw_agave_blade(ang_deg: float, length: float, width: float, bright: bool) -> None:
        rad = math.radians(ang_deg)
        vx, vy = math.cos(rad), math.sin(rad) * 0.72
        nx, ny = -vy, vx
        cx0, cy0 = 16.0, 24.5
        p_tip = (cx0 + vx * length, cy0 + vy * length - 1.5)
        p_l = (cx0 + nx * width, cy0 + ny * width)
        p_r = (cx0 - nx * width, cy0 - ny * width)
        c.polygon([p_l, p_tip, p_r], tel[4] if bright else tel[2])
        # Mid-shade half of fleshy succulent blade
        c.polygon([(cx0, cy0), p_tip, p_r], tel[2] if bright else tel[1])
        # Pale marginal teeth & sharp terminal spine
        c.line(int(round(p_l[0])), int(round(p_l[1])), int(round(p_tip[0])), int(round(p_tip[1])), mid[6] if bright else tel[3])
        c.px(int(round(p_tip[0])), int(round(p_tip[1])), crm[5])

    # Outer & lower rosette blades
    for ang, ln in [(-165, 12.5), (-135, 12.0), (-45, 12.0), (-15, 12.5), (168, 11.5), (12, 11.5)]:
        draw_agave_blade(ang, ln, 2.4, bright=False)
    # Inner upright sunlit blue-green succulent blades
    for ang, ln in [(-150, 11.5), (-115, 11.0), (-65, 11.0), (-30, 11.5), (145, 9.5), (35, 9.5), (-90, 9.5)]:
        draw_agave_blade(ang, ln, 2.1, bright=True)

    c.outline(ink[0])

    # Tall central aloe flower spike rising to y=2 with glowing coral-orange racemes
    c.vline(16, 4, 23, mid[3])
    c.vline(15, 6, 23, ink[0])
    for sy, hw in [(4, 1), (6, 2), (8, 3), (10, 3), (12, 2), (14, 2)]:
        for dx in range(-hw, hw + 1):
            col = yel[4] if dx < 0 and sy <= 7 else (org[4] if dx <= 0 else red[3])
            c.px(16 + dx, sy, col)
            c.px(16 + dx, sy + 1, red[2] if dx > 0 else org[3])
        c.px(16 - hw - 1, sy + 1, ink[0])
        c.px(16 + hw + 1, sy + 1, ink[0])
    c.px(16, 2, yel[5])
    c.px(16, 3, org[5])

    return c


def make_flr_ole() -> Canvas:
    """de-w04-flr-ole (3x2 = 48x32): Lush oasis oleander bush covered in pink & crimson flower clusters."""
    c = Canvas(3, 2)
    fol = R["foliage"]
    grn = R["green"]
    pnk = R["pink"]
    red = R["red"]
    crm = R["cream"]
    wod = R["wood"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 24.0, 27.5, 18.5, 3.2)
    draw_sand_mound(c, 24, 27, 13, 2)
    for sx, tx in [(21, 14), (24, 24), (27, 34)]:
        c.line(sx, 27, tx, 19, wod[3])

    back_cols = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5]]
    sun_cols = [fol[0], fol[1], grn[2], fol[4], fol[5], fol[6]]

    for cx, cy, rx, ry, sd in [(13.0, 20.0, 8.5, 6.0, 1), (35.0, 20.5, 8.5, 6.0, 2), (24.0, 21.5, 10.0, 6.0, 3)]:
        draw_serrated_puff(c, cx, cy, rx, ry, back_cols, seed=sd, spikiness=0.28)
    for cx, cy, rx, ry, sd in [
        (16.0, 15.5, 8.2, 5.8, 4),
        (32.0, 16.0, 8.2, 5.8, 5),
        (24.0, 13.0, 8.8, 5.8, 6),
        (24.0, 19.5, 8.0, 5.2, 7),
    ]:
        draw_serrated_puff(c, cx, cy, rx, ry, sun_cols, seed=sd, spikiness=0.30)

    # Dense clusters of 5-petal pink & crimson oleander blossoms
    pink_clusters = [(12, 16), (17, 12), (24, 10), (31, 13), (37, 18), (21, 18), (28, 21), (10, 21)]
    for fx, fy in pink_clusters:
        c.px(fx, fy, crm[6])
        for ox, oy, col in [(-1, 0, pnk[4]), (1, 0, pnk[3]), (0, -1, pnk[5]), (0, 1, pnk[2]), (1, 1, pnk[1])]:
            c.px(fx + ox, fy + oy, col)

    crimson_clusters = [(15, 20), (25, 15), (33, 19), (20, 13), (29, 11), (39, 22)]
    for fx, fy in crimson_clusters:
        c.px(fx, fy, pnk[5])
        for ox, oy, col in [(-1, 0, red[4]), (1, 0, red[3]), (0, -1, red[4]), (0, 1, red[2])]:
            c.px(fx + ox, fy + oy, col)

    return c


def make_flr_pol() -> Canvas:
    """de-w04-flr-pol (4x3 = 64x48): Natural sandstone-edged oasis spring brimming with turquoise water & reeds."""
    c = Canvas(4, 3)
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    fol = R["foliage"]
    strw = R["straw"]
    wht = R["white"]
    ink = R["ink"]

    # Outer irregularly sculpted sandstone rock rim silhouette
    for y in range(8, 44):
        for x in range(3, 61):
            dx = (x - 32.0) / 26.5
            dy = (y - 26.5) / 15.5
            ang = math.atan2(dy, dx)
            bump = 0.10 * math.sin(ang * 5.0 + 0.6) + 0.07 * math.cos(ang * 9.0 + 1.4)
            d = math.hypot(dx, dy)
            if d <= 1.0 + bump:
                # Top sunlit sandstone rim vs front vertical weathered sandstone face
                if dy > 0.58 + bump * 0.5:
                    c.px(x, y, sol[1] if (x + y) % 4 == 0 else ced[2])
                elif dx + dy < -0.25:
                    c.px(x, y, crm[4] if (x * 3 + y) % 5 != 0 else ced[5])
                else:
                    c.px(x, y, ced[4] if (x + y) % 3 != 0 else ced[3])

    # Inner oasis basin cutout: north inner rock wall (3/4 depth) + crystal turquoise water
    for y in range(12, 39):
        for x in range(9, 55):
            dx = (x - 32.0) / 21.0
            dy = (y - 25.5) / 11.2
            ang = math.atan2(dy, dx)
            bump = 0.08 * math.sin(ang * 5.0 + 0.6) + 0.05 * math.cos(ang * 8.0 + 1.1)
            d = math.hypot(dx, dy)
            if d <= 1.0 + bump:
                # North vertical submerged sandstone ledge (3px deep 3/4 rim!)
                dy_north = (y - 3 - 25.5) / 11.2
                if math.hypot(dx, dy_north) > 1.0 + bump:
                    c.px(x, y, sol[1] if x > 30 else ced[2])
                elif d > 0.80 + bump:
                    c.px(x, y, tel[4])
                elif d > 0.52 + bump * 0.5:
                    c.px(x, y, tel[3] if (x + y) % 5 != 0 else gls[4])
                elif d > 0.28:
                    c.px(x, y, gls[3])
                else:
                    c.px(x, y, blu[2] if d < 0.16 else gls[2])

    # Sculpted sandstone boulders accented along rim
    for bx, by, rx, ry in [(11, 18, 4.5, 3.2), (51, 19, 5.0, 3.5), (15, 37, 5.5, 3.2), (47, 38, 5.2, 3.0)]:
        c.ellipse(bx, by, rx, ry, ced[3])
        c.ellipse(bx - 0.6, by - 0.6, rx - 1.0, ry - 0.9, crm[4])
        c.hline(int(bx - rx + 1), int(bx + rx - 1), int(by + ry), ink[1])

    # Waterside emerald reed clump on northwest bank
    for rx_b, tx_t, ty_t, col in [
        (14, 11, 5, fol[3]), (15, 14, 3, fol[5]), (17, 17, 4, fol[4]), (18, 20, 7, fol[5]), (13, 9, 8, fol[2]),
    ]:
        c.line(rx_b, 16, tx_t, ty_t, col)
    c.vline(14, 3, 5, strw[4])
    c.vline(17, 4, 6, ced[4])

    # Tiny floating lily pad inside the pool
    c.ellipse(41.0, 24.0, 3.2, 2.0, fol[4])
    c.px(43, 24, tel[3])  # V-notch

    c.outline(ink[0])

    # Sparkling turquoise water ripples & sun glints drawn AFTER outlining
    c.hline(23, 29, 21, gls[6])
    c.hline(34, 38, 28, gls[6])
    c.hline(20, 24, 30, tel[5])
    c.px(25, 20, wht[6])
    c.px(36, 27, wht[6])
    c.px(29, 24, gls[5])

    return c


def make_flr_lot() -> Canvas:
    """de-w04-flr-lot (3x2 = 48x32, decal=True): Floating lily pads with azure-blue & cream Egyptian lotuses."""
    c = Canvas(3, 2)
    fol = R["foliage"]
    grn = R["green"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    crm = R["cream"]
    yel = R["yellow"]

    def draw_lily_pad(cx: float, cy: float, rx: float, ry: float, notch_side: int) -> None:
        # Subtle dark-teal water contact ring (decal-friendly, no dirt shadow)
        c.ellipse(cx, cy + 0.8, rx + 0.8, ry + 0.7, tel[0])
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                # V-shaped slit notch in lily pad
                if notch_side > 0 and dx > 0.15 and abs(dy) < 0.34 * dx:
                    continue
                if notch_side < 0 and dx < -0.15 and abs(dy) < 0.34 * (-dx):
                    continue
                d = math.hypot(dx, dy)
                if d <= 1.0:
                    if d > 0.84:
                        c.px(x, y, fol[1])
                    elif dx + dy < -0.25:
                        c.px(x, y, fol[5])
                    elif (x + y) % 4 == 0:
                        c.px(x, y, grn[3])
                    else:
                        c.px(x, y, fol[4])

    def draw_blue_lotus(lx: int, ly: int, big: bool = True) -> None:
        # Radiant pointed star-petals of Nymphaea caerulea (Egyptian Blue Lotus)
        if big:
            # Connected pointed azure-blue outer lotus petals
            for ox, oy, col in [
                (-4, 0, blu[3]), (-3, 0, blu[4]), (4, 0, blu[3]), (3, 0, blu[4]),
                (-3, -2, blu[4]), (-2, -2, blu[5]), (3, -2, blu[4]), (2, -2, blu[4]),
                (0, -3, blu[5]), (-1, -2, blu[5]), (1, -2, blu[4]),
                (-3, 1, blu[2]), (3, 1, blu[2]), (-2, 2, blu[2]), (2, 2, blu[2]), (0, 2, blu[3]),
                (-2, -1, blu[5]), (2, -1, blu[4]), (-2, 1, blu[3]), (2, 1, blu[3]),
            ]:
                c.px(lx + ox, ly + oy, col)
            # Cream-white inner petal cup + golden sun-yellow stamen heart
            for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1)]:
                c.px(lx + ox, ly + oy, crm[6])
            c.px(lx, ly, yel[4])
            c.px(lx, ly - 1, yel[5])
        else:
            for ox, oy, col in [
                (-2, 0, blu[4]), (2, 0, blu[3]), (0, -2, blu[5]), (-1, -1, blu[5]), (1, -1, blu[4]),
                (-1, 1, blu[2]), (1, 1, blu[2]), (0, 1, blu[3]), (-1, 0, crm[6]), (1, 0, crm[5]), (0, -1, crm[6]),
            ]:
                c.px(lx + ox, ly + oy, col)
            c.px(lx, ly, yel[5])

    # 5 overlapping floating emerald lily pads across 48x32 decal canvas
    draw_lily_pad(11.5, 19.0, 7.2, 4.4, notch_side=-1)
    draw_lily_pad(24.0, 12.5, 7.5, 4.5, notch_side=1)
    draw_lily_pad(36.5, 18.0, 7.5, 4.6, notch_side=1)
    draw_lily_pad(21.5, 23.0, 6.8, 4.2, notch_side=-1)
    draw_lily_pad(32.0, 25.0, 5.2, 3.2, notch_side=1)

    # 3 radiant blue Egyptian lotuses + 1 azure lotus bud
    draw_blue_lotus(14, 16, big=True)
    draw_blue_lotus(34, 15, big=True)
    draw_blue_lotus(23, 21, big=False)
    # Unopened pointed blue lotus bud near top center
    c.px(26, 10, fol[2])
    c.px(26, 9, blu[3])
    c.px(26, 8, blu[5])
    c.px(27, 9, blu[2])

    # Delicate turquoise water glints around lily pads
    for wx, wy in [(6, 13), (7, 13), (41, 24), (42, 24), (15, 27), (29, 8)]:
        c.px(wx, wy, gls[5])

    return c


def make_flr_shr() -> Canvas:
    """de-w04-flr-shr (2x2 = 32x32): Tangled dry olive-ochre desert thorn scrub and windblown tumbleweed."""
    c = Canvas(2, 2)
    mos = R["moss"]
    strw = R["straw"]
    ced = R["cedar"]
    wod = R["wood"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 27.5, 12.5, 3.0)
    draw_sand_mound(c, 15, 27, 10, 2)

    # Left dry olive-ochre desert thorn shrub
    branches = [
        (11, 26, 6, 17), (6, 17, 4, 12), (6, 17, 9, 13),
        (11, 26, 11, 15), (11, 15, 8, 10), (11, 15, 14, 10),
        (12, 26, 16, 18), (16, 18, 19, 13),
    ]
    for x0, y0, x1, y1 in branches:
        c.line(x0, y0, x1, y1, wod[3])
        c.line(x0 - 1, y0, x1 - 1, y1, ink[0])
    # Sparse dry olive thorn tufts
    for tx, ty in [(5, 13), (9, 12), (13, 10), (18, 13), (7, 18), (14, 16)]:
        c.px(tx, ty, mos[3])
        c.px(tx + 1, ty, mos[2])
        c.px(tx, ty - 1, strw[4])
        c.px(tx + 1, ty + 1, ink[0])

    # Right round lattice-woven golden-ochre windblown tumbleweed (cx=21.5, cy=20.5, r=6.5)
    for y in range(13, 28):
        for x in range(14, 29):
            dx = (x - 21.5) / 6.6
            dy = (y - 20.5) / 6.2
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            jag = 0.14 * math.sin(ang * 11.0)
            if d <= 1.0 + jag:
                # Open woven twig lattice (leaves tiny air holes + tangled cross-twigs)
                twig = ((x * 3 + y * 5) % 4 != 0) or (d > 0.82)
                if not twig:
                    continue
                if d > 0.86 + jag:
                    c.px(x, y, ink[0] if dy > -0.2 else ced[2])
                elif dx + dy < -0.25:
                    c.px(x, y, strw[4] if (x + y) % 2 == 0 else ced[5])
                elif dx + dy < 0.35:
                    c.px(x, y, strw[3] if (x + y) % 2 == 0 else ced[3])
                else:
                    c.px(x, y, strw[1])

    return c


def make_flr_grs() -> Canvas:
    """de-w04-flr-grs (2x2 = 32x32): Sunlit oasis waterside clump of tall green sedge and golden-tipped reeds."""
    c = Canvas(2, 2)
    fol = R["foliage"]
    grn = R["green"]
    strw = R["straw"]
    yel = R["yellow"]
    ced = R["cedar"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 28.0, 11.0, 2.8)
    draw_sand_mound(c, 16, 27, 8, 2)

    # Arching green waterside sedge blades
    blades = [
        (12, 27, 6, 17, fol[3]),
        (13, 27, 8, 12, fol[5]),
        (14, 27, 11, 14, grn[3]),
        (18, 27, 22, 14, fol[4]),
        (19, 27, 25, 17, fol[3]),
        (20, 27, 26, 21, fol[2]),
        (11, 27, 5, 22, fol[4]),
    ]
    for bx, by, tx, ty, col in blades:
        steps = 12
        for s in range(steps + 1):
            t = s / steps
            px = int(round(bx + (tx - bx) * t))
            py = int(round(by + (ty - by) * t + 2.5 * (t * t)))
            c.px(px, py, col)
            c.px(px + 1, py + 1, ink[0] if t < 0.7 else fol[1])

    # Tall upright reed stalks crowned with fluffy golden seed plumes
    reeds = [(12, 26, 10, 6), (15, 27, 15, 3), (17, 27, 18, 5), (19, 26, 22, 7)]
    for bx, by, tx, ty in reeds:
        c.line(bx, by, tx, ty + 4, fol[4])
        c.line(bx + 1, by, tx + 1, ty + 4, ink[0])
        # Fluffy golden-wheat reed plume head
        for py in range(ty, ty + 6):
            hw = 1 if (py > ty and py < ty + 5) else 0
            for dx in range(-hw, hw + 1):
                col = yel[5] if dx <= 0 and py <= ty + 2 else (strw[4] if dx <= 0 else ced[4])
                c.px(tx + dx, py, col)
            c.px(tx + hw + 1, py, ink[1])

    return c


def make_flr_ros() -> Canvas:
    """de-w04-flr-ros (2x2 = 32x32): Sculpted crystalline ochre-pink desert rose mineral cluster in sand."""
    c = Canvas(2, 2)
    kin = R["kinari"]
    aka = R["aka"]
    ced = R["cedar"]
    crm = R["cream"]
    ink = R["ink"]

    draw_scalloped_shadow(c, 16.0, 26.5, 12.0, 3.5)
    # Warm rippled desert sand bed
    c.ellipse(16.0, 25.5, 11.5, 3.6, ink[0])
    c.ellipse(16.0, 25.2, 10.5, 2.8, ced[4])
    c.hline(9, 21, 25, crm[4])

    # Interlocking flat lenticular selenite/barite crystal rose blades
    def crystal_petal(cx: float, cy: float, rx: float, ry: float, ang_deg: float, tier: int) -> None:
        rad = math.radians(ang_deg)
        cs, sn = math.cos(rad), math.sin(rad)
        pts: list[tuple[float, float]] = []
        for i in range(10):
            a = 2.0 * math.pi * i / 10.0
            lx, ly = math.cos(a) * rx, math.sin(a) * ry
            pts.append((cx + lx * cs - ly * sn, cy + lx * sn + ly * cs))
        base_col = aka[4] if tier == 0 else (aka[6] if tier == 1 else kin[4])
        c.polygon(pts, base_col)
        # Crisp bright crystalline bevel rim along upper edge
        for i in range(1, 5):
            x_a, y_a = int(round(pts[i][0])), int(round(pts[i][1]))
            x_b, y_b = int(round(pts[i + 1][0])), int(round(pts[i + 1][1]))
            c.line(x_a, y_a, x_b, y_b, kin[5] if tier >= 1 else aka[7])
        # Dark mineral crease along lower base
        for i in range(6, 9):
            x_a, y_a = int(round(pts[i][0])), int(round(pts[i][1]))
            x_b, y_b = int(round(pts[i + 1][0])), int(round(pts[i + 1][1]))
            c.line(x_a, y_a, x_b, y_b, aka[2])

    # Outer basal crystal blades fanning radially like a true mineral desert rose
    for cx, cy, ang in [
        (10.0, 21.5, -24), (22.0, 21.5, 24), (16.0, 23.2, 6),
        (10.8, 17.0, 48), (21.2, 17.0, -48), (13.8, 14.2, 72), (18.2, 14.2, -72),
    ]:
        crystal_petal(cx, cy, 4.8, 1.9, ang, tier=0)

    # Middle interlocking rose-crystal blades
    for cx, cy, ang in [
        (13.0, 18.8, -36), (19.0, 18.8, 36), (16.0, 14.8, 86),
        (13.2, 15.8, 32), (18.8, 15.8, -32), (16.0, 20.8, -12),
    ]:
        crystal_petal(cx, cy, 4.2, 1.7, ang, tier=1)

    # Inner upright sunlit desert-rose crystal heart
    crystal_petal(14.8, 16.5, 3.5, 1.4, 58, tier=2)
    crystal_petal(17.4, 16.5, 3.5, 1.4, -58, tier=2)
    crystal_petal(16.0, 17.8, 3.2, 1.3, 14, tier=2)

    c.outline(ink[0])
    # Mineral specular glints drawn AFTER outlining
    c.px(16, 12, crm[6])
    c.px(13, 14, crm[6])
    c.px(19, 15, crm[6])
    c.px(11, 19, kin[5])

    return c


def make_flr_stp() -> Canvas:
    """de-w04-flr-stp (3x2 = 48x32, decal=True): Four warm flat sandstone stepping blocks across shallows."""
    c = Canvas(3, 2)
    ced = R["cedar"]
    crm = R["cream"]
    sol = R["soil"]
    tel = R["teal"]
    gls = R["glass"]
    wht = R["white"]
    ink = R["ink"]

    blocks = [
        (9.5, 19.5, 5.6, 3.4, 1),
        (20.0, 12.5, 5.8, 3.5, 2),
        (28.5, 20.5, 6.0, 3.5, 3),
        (39.0, 14.0, 5.4, 3.3, 4),
    ]

    for cx, cy, rx, ry, sd in blocks:
        # Turquoise water-contact ripple halo around submerged stone foot (decal on water)
        c.ellipse(cx, cy + 2.4, rx + 2.0, ry + 1.6, tel[2])
        c.ellipse(cx, cy + 2.2, rx + 1.0, ry + 0.9, tel[1])

        # 3px vertical wet sandstone front elevation (3/4 block thickness)
        for dy_elev in (3, 2, 1):
            col_elev = ink[0] if dy_elev == 3 else (sol[1] if dy_elev == 2 else ced[2])
            c.ellipse(cx, cy + dy_elev, rx, ry, col_elev)

        # Flat carved warm sandstone top plane
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d = math.hypot(dx, dy)
                if d <= 1.0:
                    if d > 0.85:
                        c.px(x, y, ink[0] if dy > 0.35 else ced[3])
                    elif dx + dy < -0.25:
                        c.px(x, y, crm[5] if (x + y + sd) % 4 != 0 else crm[4])
                    elif (x * 3 + y + sd) % 7 == 0:
                        c.px(x, y, ced[3])
                    else:
                        c.px(x, y, ced[5])

    # Sparkling turquoise water ripples & glints drawn AFTER block rendering
    for gx, gy, col in [
        (4, 21, tel[5]), (5, 21, gls[6]),
        (15, 15, tel[5]), (25, 15, gls[6]),
        (23, 24, tel[5]), (24, 24, wht[6]),
        (35, 17, gls[6]), (44, 16, tel[5]),
    ]:
        c.px(gx, gy, col)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w04-flr-cac", 2, 4, "Class A", make_flr_cac),
    ("de-w04-flr-prk", 3, 2, "Class B", make_flr_prk),
    ("de-w04-flr-alo", 2, 2, "Class B", make_flr_alo),
    ("de-w04-flr-ole", 3, 2, "Class B", make_flr_ole),
    ("de-w04-flr-pol", 4, 3, "Class B", make_flr_pol),
    ("de-w04-flr-lot", 3, 2, "Class B (decal)", make_flr_lot),
    ("de-w04-flr-shr", 2, 2, "Class B", make_flr_shr),
    ("de-w04-flr-grs", 2, 2, "Class B", make_flr_grs),
    ("de-w04-flr-ros", 2, 2, "Class B", make_flr_ros),
    ("de-w04-flr-stp", 3, 2, "Class B (decal)", make_flr_stp),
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
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE04 Oasis & Nomad Dunes - Batch de04_b02 Saguaro, Prickly Pear, Aloe, Oasis Spring & Lotuses (4x QA)",
        fill=(235, 238, 230, 255),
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
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w04-", "")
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
