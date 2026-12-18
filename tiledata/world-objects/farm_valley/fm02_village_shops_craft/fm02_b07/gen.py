#!/usr/bin/env python3
"""1-Pass pixel-art generator for Farm Valley batch fm02_b07.

World: farm_valley / Wave: fm02_village_shops_craft / Batch: fm02_b07
Title: 계절 장식·봄꽃·여름수영·가을단풍·겨울눈 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left key light)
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def to_image(self) -> Image.Image:
        return Image.fromarray(self.buf, mode="RGBA")

    def save(self, path: Path) -> None:
        self.to_image().save(path)


# ---------------------------------------------------------------------------
# 1. fm-w02-sea-maypole (2x4 = 32x64, Class A)
# Tall festive village wooden pole topped with floral wreath and colorful ribbons.
# ---------------------------------------------------------------------------
def make_sea_maypole() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    stn = R["stone"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    dkw = R["darkwood"]
    soi = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    blu = R["blue"]
    tel = R["teal"]
    aka = R["aka"]
    cha = R["cha"]
    wht = R["white"]

    # 1. Ground contact shadow (shifted bottom-right for top-left key light)
    c.shadow_ellipse(17.0, 58.5, 11.5, 3.6, soi[0])
    c.shadow_ellipse(16.0, 58.0, 9.0, 2.8, dkw[0])

    # 2. Octagonal 3/4 stone village pedestal base (x=6..25, y=49..60)
    # Top stone plane (y=50..54)
    for y in range(50, 55):
        inset = 2 if y in (50, 54) else (1 if y == 51 else 0)
        x0, x1 = 6 + inset, 25 - inset
        for x in range(x0, x1 + 1):
            if y == 50 or x == x0:
                col = stn[6] if x < 18 else stn[5]
            elif y == 54:
                col = stn[4]
            else:
                col = stn[5] if (x + y) < 68 else stn[4]
            c.px(x, y, col)
    # Stone outline & radial joint lines on top plane
    c.hline(8, 23, 49, stn[2])
    c.px(7, 50, stn[2])
    c.px(24, 50, stn[1])
    c.px(6, 51, stn[2])
    c.px(25, 51, stn[1])
    c.vline(15, 50, 54, stn[3])
    c.hline(8, 23, 52, stn[3])

    # Front stone vertical face (y=55..59)
    for y in range(55, 60):
        inset = 1 if y == 59 else 0
        x0, x1 = 6 + inset, 25 - inset
        for x in range(x0, x1 + 1):
            if y == 59:
                col = stn[0]
            elif x <= 8:
                col = stn[4] if y == 55 else stn[3]
            elif x >= 22:
                col = stn[1]
            elif x in (12, 19):
                col = stn[1]  # vertical mortar block seam
            else:
                col = stn[3] if y <= 56 else stn[2]
            c.px(x, y, col)
    c.vline(6, 54, 58, stn[1])
    c.vline(25, 54, 58, stn[0])

    # Carved timber socket collar anchoring pole onto stone plinth (x=12..19, y=48..52)
    c.rect(12, 49, 19, 52, dkw[1])
    c.hline(13, 18, 48, ced[5])
    c.hline(13, 17, 49, ced[6])
    c.px(18, 49, ced[4])
    c.rect(13, 50, 18, 51, flw[3])
    c.px(13, 50, flw[4])
    c.px(18, 50, wod[2])
    c.px(18, 51, wod[1])

    # Spring grass & meadow wildflowers hugging pedestal base
    for gx, gy, gc in [
        (5, 57, fol[3]), (5, 56, grn[4]), (6, 58, fol[4]), (7, 59, grn[3]),
        (8, 58, pnk[5]), (9, 59, mos[3]),
        (24, 59, fol[2]), (25, 58, fol[3]), (26, 57, grn[3]), (26, 58, fol[1]),
        (23, 58, yel[5]), (11, 59, fol[3]), (10, 59, blu[4]),
    ]:
        c.px(gx, gy, gc)

    # 3. Back half of flowing ribbons (drawn behind pole & front wreath!)
    def draw_ribbon(pts: list[tuple[int, int]], rmp: list[RGBA], width: int = 2) -> None:
        for i, (rx, ry) in enumerate(pts):
            # Swallowtail split at last 2 rows
            if i == len(pts) - 1 and width >= 2:
                c.px(rx - 1, ry, rmp[3])
                c.px(rx + 1, ry, rmp[1])
                continue
            c.px(rx, ry, rmp[4] if i % 5 != 4 else rmp[5])
            if width >= 2:
                c.px(rx + 1, ry, rmp[2] if (i // 3) % 2 == 0 else rmp[3])
            c.px_if_empty(rx - 1, ry, rmp[1])

    # Back-left sky-blue ribbon (draping from left-back of wreath x=6, y=13 -> y=42)
    back_left_pts = [
        (6, 13 + dy) if dy < 5 else (
            int(round(5.0 - 1.4 * math.sin((dy - 5) * 0.24))),
            13 + dy,
        )
        for dy in range(30)
    ]
    draw_ribbon(back_left_pts, blu, width=2)

    # Back-right warm tangerine-gold ribbon (x=24, y=13 -> y=43)
    aka_rmp = [aka[1], aka[2], aka[4], aka[5], aka[6], yel[5]]
    back_right_pts = [
        (24, 13 + dy) if dy < 5 else (
            int(round(25.2 + 1.4 * math.sin((dy - 5) * 0.23))),
            13 + dy,
        )
        for dy in range(31)
    ]
    draw_ribbon(back_right_pts, aka_rmp, width=2)

    # 4. Back arc of 3/4 horizontal floral wreath + wooden wheel spokes (y=8..13)
    # Crossed wooden spokes connecting hub (15..16, 13) to wreath ring
    c.line(7, 12, 24, 14, wod[2])
    c.line(7, 13, 24, 13, ced[4])
    c.line(10, 10, 21, 16, wod[3])
    c.line(21, 10, 10, 16, wod[2])

    # Sculpt back wreath arc (angles pi .. 2*pi, i.e. upper/far half y <= 13)
    for deg in range(180, 361, 8):
        rad = math.radians(deg)
        wx = int(round(15.5 + 10.2 * math.cos(rad)))
        wy = int(round(13.2 + 3.8 * math.sin(rad)))
        c.rect(wx - 1, wy - 1, wx + 1, wy + 1, fol[2])
        c.px(wx - 1, wy - 1, grn[4])
        c.px(wx, wy - 1, fol[5])
        c.px(wx + 1, wy + 1, fol[0])
        c.px_if_empty(wx, wy - 2, fol[1])

    # 5. Tall central turned wooden pole wrapped in spiral candy-stripe ribbons (x=14..17, y=10..49)
    spiral_sets = [
        (red[1], red[4], red[3], red[1]),
        (ced[2], ced[6], flw[4], wod[2]),
        (blu[1], blu[5], blu[3], blu[1]),
        (wht[1], wht[6], wht[4], wht[2]),
        (yel[1], yel[5], cha[6], cha[3]),
    ]
    for y in range(10, 49):
        # Under-wreath cast shadow on shaft at y=15..20
        in_shadow = 15 <= y <= 20
        band = ((y + 0) // 3) % len(spiral_sets)
        band_r = ((y + 1) // 3) % len(spiral_sets)
        s_lt = spiral_sets[band]
        s_rt = spiral_sets[band_r]
        if in_shadow:
            c.px(14, y, dkw[1])
            c.px(15, y, wod[3] if band == 1 else s_lt[2])
            c.px(16, y, wod[2] if band_r == 1 else s_rt[3])
            c.px(17, y, dkw[0])
        else:
            c.px(14, y, s_lt[0])
            c.px(15, y, s_lt[1])  # sunlit cylindrical left-center highlight
            c.px(16, y, s_rt[2])  # midtone right-center
            c.px(17, y, dkw[1])   # crisp warm darkwood outline on shaded right

    # 6. Carved golden-wood finial apex rising above the wreath (x=13..18, y=2..11)
    c.vline(15, 2, 4, dkw[2])
    c.vline(16, 2, 4, cha[6])
    # Tiny fluttering spring top pennant flag going right (x=17..21, y=2..4)
    c.hline(17, 20, 2, pnk[5])
    c.hline(17, 21, 3, pnk[3])
    c.px(17, 4, pnk[2])
    # Plump gilded wooden finial sphere (x=13..18, y=5..9)
    c.rect(14, 5, 17, 9, cha[5])
    c.vline(13, 6, 8, cha[3])
    c.vline(18, 6, 8, dkw[1])
    c.hline(14, 17, 4, cha[3])
    c.hline(14, 17, 9, dkw[1])
    c.px(14, 5, wht[6])
    c.px(15, 5, yel[5])
    c.px(14, 6, yel[5])
    c.px(15, 6, cha[7])
    c.px(16, 6, cha[6])
    c.px(17, 7, cha[3])
    c.px(16, 8, cha[4])
    # Wooden collar ring beneath finial (x=13..18, y=10..11)
    c.hline(13, 18, 10, ced[5])
    c.px(13, 10, wod[2])
    c.px(18, 10, dkw[1])
    c.hline(14, 17, 11, wod[2])

    # 7. Front & side flowing ribbons (draping from outer & front rim of wreath!)
    # Mid-left pastel sakura-pink ribbon (x=5..8, y=14..47)
    mid_left_pts = [
        (int(round(6.2 + 1.5 * math.sin(dy * 0.22))), 14 + dy)
        for dy in range(34)
    ]
    draw_ribbon(mid_left_pts, pnk, width=2)

    # Mid-right mint-teal ribbon (x=22..26, y=14..47)
    mid_right_pts = [
        (int(round(23.5 - 1.5 * math.sin(dy * 0.21))), 14 + dy)
        for dy in range(34)
    ]
    draw_ribbon(mid_right_pts, tel, width=2)

    # Front-left sunny yellow ribbon (x=9..12, y=17..45)
    yel_rmp = [cha[2], cha[3], cha[5], cha[6], yel[4], yel[5]]
    front_left_pts = [
        (int(round(10.2 - 1.1 * math.sin(dy * 0.25))), 17 + dy)
        for dy in range(29)
    ]
    draw_ribbon(front_left_pts, yel_rmp, width=2)

    # Front-right crimson festival ribbon (x=19..22, y=17..46)
    front_right_pts = [
        (int(round(19.6 + 1.1 * math.sin(dy * 0.24))), 17 + dy)
        for dy in range(30)
    ]
    draw_ribbon(front_right_pts, red, width=2)

    # 8. Front 3/4 lush floral wreath arc (angles 0 .. 180, overlapping pole & ribbon tops!)
    for deg in range(0, 181, 7):
        rad = math.radians(deg)
        wx = int(round(15.5 + 10.6 * math.cos(rad)))
        wy = int(round(13.6 + 4.2 * math.sin(rad)))
        # Thick 3D leafy garland body: sunlit top leaves + dark front-underside thickness
        c.rect(wx - 1, wy - 1, wx + 1, wy + 1, fol[3])
        c.px(wx - 1, wy - 1, grn[5] if wx < 18 else grn[4])
        c.px(wx, wy - 1, grn[4])
        c.px(wx + 1, wy, fol[2])
        c.hline(wx - 1, wx + 1, wy + 1, fol[1])
        c.px(wx, wy + 2, fol[0])  # crisp dark foliage underside thickness

    # Wreath outer side outlines
    c.px(3, 13, fol[1])
    c.px(3, 14, fol[0])
    c.px(28, 13, fol[0])
    c.px(28, 14, fol[0])

    # Stamp vibrant 5-petal spring blossoms studded around the 3/4 wreath crown
    blooms = [
        (5, 13, pnk[5], wht[6], yel[5]),
        (8, 10, yel[5], wht[6], aka[5]),
        (22, 10, blu[5], wht[6], yel[5]),
        (26, 13, pnk[4], pnk[5], yel[5]),
        (7, 16, blu[4], blu[5], wht[6]),
        (11, 17, pnk[5], wht[6], red[3]),
        (15, 18, yel[5], wht[6], aka[5]),
        (20, 17, red[4], pnk[5], yel[5]),
        (24, 16, yel[4], yel[5], aka[4]),
    ]
    for bx, by, p_main, p_hi, p_ctr in blooms:
        c.px(bx, by, p_ctr)
        c.px(bx - 1, by, p_hi)
        c.px(bx, by - 1, p_hi)
        c.px(bx + 1, by, p_main)
        c.px(bx, by + 1, p_main)

    return c


# ---------------------------------------------------------------------------
# 2. fm-w02-sea-pool (2x2 = 32x32, Class A)
# Round cedar-and-blue backyard splash tub with floating yellow rubber duck.
# ---------------------------------------------------------------------------
def make_sea_pool() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    blu = R["blue"]
    wht = R["white"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    ink = R["ink"]
    soi = R["soil"]
    til = R["tile"]

    cx = 15.5
    cy_top = 12.2
    cy_bot = 21.0
    rx_out = 12.6
    ry_out = 5.8

    # 1. Ground contact shadow & playful summer splash droplets around base
    c.shadow_ellipse(16.8, 22.8, 13.2, 6.2, soi[0])
    for dx_p, dy_p, dc in [
        (3, 25, gls[5]), (4, 25, gls[3]),
        (27, 26, gls[5]), (28, 26, gls[3]),
        (29, 22, gls[6]),
    ]:
        c.px(dx_p, dy_p, dc)

    # 2. Coopered cedar stave front cylinder wall (between cy_top and cy_bot)
    for x in range(3, 29):
        ndx = (x - cx) / rx_out
        if abs(ndx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - ndx * ndx))
        y_start = int(round(cy_top + ry_out * arc)) - 1
        y_end = int(round(cy_bot + (ry_out * 0.96) * arc))

        # Stave index (2-3px wide vertical cedar planks)
        stave_seam = (x in (6, 9, 12, 16, 19, 22, 25))
        is_border = (x == 3 or x == 28)

        # Cylindrical horizontal lighting (bright left-front, mid center, shaded right)
        if x <= 6:
            c_stave = ced[3]
        elif x <= 13:
            c_stave = ced[5] if x % 2 == 0 else flw[4]
        elif x <= 19:
            c_stave = flw[3] if x % 2 == 0 else ced[3]
        elif x <= 24:
            c_stave = wod[3]
        else:
            c_stave = wod[2]

        h_hoop1 = int(round(cy_top + 3.4 + (ry_out * 0.97) * arc))
        h_hoop2 = int(round(cy_top + 6.8 + (ry_out * 0.96) * arc))

        for y in range(y_start, y_end + 1):
            if is_border or y == y_end:
                col = dkw[1] if x < 20 else dkw[0]
            elif y in (h_hoop1, h_hoop2):
                # Curved wrought-iron barrel hoop
                if x in (8, 15, 22):
                    col = stl[6] if x < 18 else stl[4]  # iron rivet glint
                elif x <= 13:
                    col = stl[4]
                elif x <= 20:
                    col = stl[3]
                else:
                    col = kur[2]
            elif y in (h_hoop1 + 1, h_hoop2 + 1) and y < y_end:
                col = dkw[2] if x <= 16 else dkw[1]  # crisp 1px under-hoop shadow
            elif stave_seam:
                col = wod[2] if x <= 15 else dkw[2]
            else:
                col = c_stave
            c.px(x, y, col)

    # 3. 3/4 Elliptical Cedar Top Rim + Sunken Water Basin
    rx_in = 10.6
    ry_in = 4.3
    for y in range(5, 20):
        for x in range(2, 30):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_top) / ry_out
            d_out = dx_o * dx_o + dy_o * dy_o
            if d_out > 1.06:
                continue

            dx_i = (x - cx) / rx_in
            dy_i = (y - (cy_top + 0.2)) / ry_in
            d_in = dx_i * dx_i + dy_i * dy_i

            if d_in > 1.0:
                # 2px flat wooden tub top rim
                if d_out >= 0.88:
                    col = wod[2] if (x + y) < 27 else dkw[1]
                elif d_in <= 1.22 and y < cy_top:
                    col = wod[2]  # inner lip bevel
                else:
                    col = ced[6] if (x < 17 and y <= 13) else (ced[5] if x < 22 else ced[4])
                c.px(x, y, col)
            else:
                # Inside tub opening: visible back inner wooden stave wall above water plane!
                dy_w = (y - (cy_top + 1.3)) / (ry_in * 0.88)
                in_water = (dx_i * dx_i + dy_w * dy_w) <= 1.0 or y >= int(cy_top + 1)
                if not in_water:
                    # Inner back cedar wall shaded by rim
                    if x in (9, 13, 17, 21):
                        col = dkw[2]
                    else:
                        col = wod[3] if x > 16 else wod[2]
                    c.px(x, y, col)
                else:
                    # Sparkling cool summer blue splash water!
                    dist_c = math.sqrt(dx_i * dx_i + dy_w * dy_w)
                    if y <= 9:
                        col = gls[2] if x < 16 else blu[2]  # back rim shadow on water
                    elif 0.72 <= dist_c <= 0.86 and (x + y) % 3 != 0:
                        col = gls[5]  # outer ripple ring
                    elif x + y <= 24:
                        col = gls[5]
                    elif x < 19:
                        col = gls[4] if (x + y) % 4 != 0 else blu[4]
                    else:
                        col = blu[3] if y > 13 else gls[4]
                    c.px(x, y, col)

    # Shimmering white water sparkles & concentric duck ripple ring
    for wx, wy, wc in [
        (9, 11, wht[6]), (10, 11, gls[6]), (11, 14, gls[6]),
        (13, 14, wht[6]), (14, 15, gls[6]), (19, 15, gls[6]), (21, 14, wht[6]),
        (22, 12, gls[5]), (12, 12, gls[5]),
    ]:
        c.px(wx, wy, wc)

    # 4. Cabana-striped blue & white summer towel draped over front-left tub rim (x=4..8, y=13..21)
    for ty in range(13, 21):
        stripe_wht = ((ty - 13) // 2) % 2 == 0
        for tx in range(4, 9):
            if tx == 4 or tx == 8 or ty == 20:
                if ty == 20 and tx in (5, 7):
                    c.px(tx, ty, wht[6])  # cute white towel fringe tassels
                else:
                    c.px(tx, ty, til[1])
            else:
                if stripe_wht:
                    c.px(tx, ty, wht[6] if tx <= 6 else wht[4])
                else:
                    c.px(tx, ty, blu[4] if tx <= 6 else blu[3])
    # Top fold of towel curving over rim at y=12..13
    c.hline(5, 7, 12, wht[6])
    c.px(8, 12, blu[4])

    # 5. Plump Floating Yellow Rubber Duck inside the tub (x=13..21, y=8..14)
    # Orange duck bill pointing left (x=13..14, y=10)
    c.px(13, 10, aka[6])
    c.px(14, 10, aka[5])
    # Round duck head (x=15..17, y=8..11)
    c.rect(15, 8, 17, 10, yel[5])
    c.px(14, 9, cha[4])
    c.px(18, 9, cha[5])
    c.px(17, 10, cha[6])
    c.px(15, 9, ink[0])   # cute dark bead eye
    # Plump floating duck body + upturned tail (x=14..21, y=11..14)
    c.rect(15, 11, 20, 13, cha[7])
    c.px(14, 12, yel[5])
    c.px(15, 11, yel[5])
    c.px(16, 11, yel[5])
    c.px(20, 10, yel[5])  # perky upturned tail tip
    c.px(21, 11, cha[5])
    c.px(20, 11, cha[6])
    # Folded wing detail in center
    c.hline(17, 19, 12, yel[5])
    c.hline(17, 19, 13, cha[5])
    # Waterline underside shading on duck belly
    c.hline(15, 20, 14, cha[4])
    c.px(14, 13, cha[4])
    c.px(21, 12, cha[4])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w02-sea-hammock (4x2 = 64x32, Class A)
# Relaxing woven pastel-striped canvas hammock slung between sturdy timber posts.
# ---------------------------------------------------------------------------
def make_sea_hammock() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    dkw = R["darkwood"]
    stl = R["steel"]
    kur = R["kuro"]
    strw = R["straw"]
    cre = R["cream"]
    wht = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    yel = R["yellow"]
    tel = R["teal"]
    blu = R["blue"]
    til = R["tile"]
    fol = R["foliage"]
    grn = R["green"]
    soi = R["soil"]

    # 1. Ground contact shadows under posts & suspended catenary hammock shadow
    c.shadow_ellipse(8.0, 27.5, 6.0, 2.2, soi[0])
    c.shadow_ellipse(56.5, 27.5, 6.0, 2.2, soi[0])
    c.shadow_ellipse(32.0, 27.8, 17.5, 2.2, soi[0])

    # 2. Helper to draw a sturdy 3/4 notched orchard timber post (7px wide, y=4..27)
    def draw_post(x0: int, ring_side: str) -> None:
        # 3/4 square bevelled end-grain top cap (y=4..6)
        c.rect(x0, 4, x0 + 6, 6, dkw[1])
        c.hline(x0 + 1, x0 + 5, 4, ced[6])
        c.hline(x0 + 1, x0 + 5, 5, ced[5])
        c.px(x0 + 3, 5, flw[3])  # wood heartwood growth ring dot
        c.hline(x0 + 1, x0 + 5, 6, wod[2])

        # Vertical 3/4 timber shaft (y=7..27): sunlit front-left face + shaded right side face
        for y in range(7, 28):
            if y == 27:
                c.hline(x0 + 1, x0 + 5, y, dkw[0])
                continue
            c.px(x0, y, dkw[1])
            c.px(x0 + 1, y, ced[5] if y % 5 != 0 else flw[4])
            c.px(x0 + 2, y, flw[4])
            c.px(x0 + 3, y, flw[3] if y % 4 != 0 else wod[3])
            c.px(x0 + 4, y, wod[3])
            c.px(x0 + 5, y, wod[2])
            c.px(x0 + 6, y, dkw[0])

        # Iron hitch collar & ring bolt at y=9..11
        c.hline(x0, x0 + 6, 9, kur[2])
        c.hline(x0 + 1, x0 + 3, 9, stl[4])
        c.hline(x0, x0 + 6, 10, kur[1])
        c.px(x0 + 2, 10, stl[6])
        rx = x0 + 7 if ring_side == "right" else x0 - 1
        c.px(rx, 9, stl[5])
        c.px(rx, 10, stl[3])
        c.px(rx, 11, kur[1])

        # Grass & tiny orchard clover flowers hugging post base
        c.px(x0 - 1, 26, fol[3])
        c.px(x0, 27, grn[4])
        c.px(x0 + 2, 27, fol[4])
        c.px(x0 + 6, 26, fol[2])
        c.px(x0 + 7, 27, fol[1])
        c.px(x0 + 1, 26, yel[5] if ring_side == "right" else pnk[5])

    draw_post(4, "right")
    draw_post(53, "left")

    # 3. Braided hemp suspension rope clews + angled 3/4 hardwood spreader bars
    # Left ropes fanning from iron ring (11, 10) to left spreader bar (x=15..18, y=8..17)
    c.line(11, 10, 16, 8, strw[4])
    c.line(11, 10, 15, 12, strw[5])
    c.line(11, 11, 15, 16, strw[3])
    c.px(12, 11, wod[2])

    # Right ropes fanning from iron ring (52, 10) to right spreader bar (x=45..48, y=8..17)
    c.line(52, 10, 47, 8, strw[4])
    c.line(52, 10, 48, 12, strw[5])
    c.line(52, 11, 48, 16, strw[3])
    c.px(51, 11, wod[2])

    # 4. Woven Pastel-Striped 3/4 Canvas Hammock Bed (x=16..47)
    # Visible 3/4 open sleeping trough between back rail y_back(x) and front lip y_front(x)
    stripe_ramps = [
        (cre[2], cre[4], cre[5], cre[6]),   # warm cream
        (pnk[2], pnk[3], pnk[4], pnk[5]),   # pastel rose
        (cre[2], cre[4], cre[5], cre[6]),   # warm cream
        (tel[2], tel[3], tel[4], tel[5]),   # summer mint-aqua
        (yel[2], yel[3], yel[4], yel[5]),   # butter yellow
        (pnk[2], pnk[3], pnk[4], pnk[5]),   # pastel rose
    ]

    for x in range(16, 48):
        # Normalized span u in [-1.0 .. +1.0], sag = 1 - u^2 (deepest in middle x=31.5)
        u = (x - 31.5) / 16.0
        sag = max(0.0, 1.0 - u * u)
        y_back = int(round(8.4 + 4.4 * sag))
        y_front = int(round(16.0 + 5.2 * sag))
        span = max(1, y_front - y_back)

        for y in range(y_back, y_front + 1):
            rel = y - y_back
            s_idx = min(len(stripe_ramps) - 1, int((rel / max(1.0, float(span))) * len(stripe_ramps)))
            rmp = stripe_ramps[s_idx]

            if y == y_back:
                # Far/upper canvas hem catching top-left sun
                col = rmp[3] if x < 38 else rmp[2]
                c.px_if_empty(x, y - 1, wod[3] if x < 34 else wod[2])  # crisp warm upper hem outline
            elif rel == 1:
                # Subtle inner concave fold shadow below back rail
                col = rmp[1] if x > 22 else rmp[2]
            elif y == y_front:
                # Rolled front bolster edge
                col = rmp[2] if x < 36 else rmp[1]
            elif y == y_front - 1:
                # Sunlit crown of the curved front bolster!
                col = rmp[3] if x < 40 else rmp[2]
            else:
                # Interior 3/4 woven bed plane with subtle woven cross-stitch texture
                if (x + y) % 6 == 0:
                    col = rmp[2]
                else:
                    col = rmp[3] if x < 35 else rmp[2]
            c.px(x, y, col)

        # Draped macramé knotted fringe valance hanging from front edge (y_front+1 .. y_front+3)
        c.px(x, y_front + 1, wod[2] if x % 2 == 0 else strw[3])
        c.px(x, y_front + 2, cre[5] if x % 2 == 0 else strw[4])
        if x % 2 == 0 and 18 <= x <= 45:
            c.px(x, y_front + 3, cre[6] if x < 34 else cre[4])
            c.px_if_empty(x + 1, y_front + 3, wod[2])

    # Angled 3/4 hardwood spreader bars clamping both ends of the canvas bed
    # Left spreader bar (from (17,8) down-left to (15,16))
    for i, (bx, by) in enumerate([(17, 8), (17, 9), (16, 10), (16, 11), (16, 12), (15, 13), (15, 14), (15, 15), (15, 16)]):
        c.px(bx, by, ced[6] if i < 5 else ced[5])
        c.px(bx + 1, by, flw[3])
        c.px(bx - 1, by, dkw[1])
    # Right spreader bar (from (46,8) down-right to (48,16))
    for i, (bx, by) in enumerate([(46, 8), (46, 9), (47, 10), (47, 11), (47, 12), (47, 13), (48, 14), (48, 15), (48, 16)]):
        c.px(bx, by, ced[5] if i < 5 else flw[3])
        c.px(bx - 1, by, flw[4])
        c.px(bx + 1, by, dkw[1])

    # 5. Plump Quilted Throw Pillow resting against left spreader bar (x=18..24, y=9..15)
    c.rect(18, 10, 23, 14, til[2])
    c.rect(19, 10, 23, 13, wht[6])
    c.px(19, 9, wht[5])
    c.px(20, 9, wht[6])
    c.px(21, 9, cwh[4])
    # Blue gingham stripe across pillow
    c.hline(19, 23, 11, blu[4])
    c.px(19, 11, blu[5])
    c.hline(19, 23, 13, cwh[4])
    c.px(23, 12, cwh[3])
    c.px(24, 12, til[2])
    c.px(24, 13, til[1])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w02-sea-maple (3x4 = 48x64, Class B)
# Vibrant autumn maple tree bursting with layered crimson and golden-orange leaf clusters.
# ---------------------------------------------------------------------------
def stamp_maple_star_tuft(
    c: Canvas,
    tx: int,
    ty: int,
    ramp: list[RGBA],
    ti: int,
    variant: int,
    canopy_mask: np.ndarray,
) -> None:
    """Stamp a serrated 4x4 / 5x4 palmate maple leaf cluster (never smooth round!)."""
    max_i = len(ramp) - 1
    c_hi = ramp[min(max_i, ti + 1)]
    c_md = ramp[max(0, min(max_i, ti))]
    c_dk = ramp[max(1, min(max_i, ti - 1))]
    c_cr = ramp[max(0, min(max_i, ti - 2))]

    def put(dx: int, dy: int, col: RGBA, only_over: bool = False) -> None:
        px_x, px_y = tx + dx, ty + dy
        if 0 <= px_x < c.w and 0 <= px_y < c.h:
            if only_over and not canopy_mask[px_y, px_x]:
                return
            c.buf[px_y, px_x] = col
            canopy_mask[px_y, px_x] = True

    v = variant % 3
    if v == 0:
        # 5-pointed star-maple tuft
        put(0, -2, c_hi)
        put(-2, -1, c_hi)
        put(-1, -1, c_hi)
        put(0, -1, c_md)
        put(2, -1, c_md)
        put(-1, 0, c_hi)
        put(0, 0, c_md)
        put(1, 0, c_md)
        put(-2, 1, c_md)
        put(0, 1, c_dk)
        put(2, 1, c_dk)
        put(1, 1, c_cr, only_over=True)
    elif v == 1:
        # Jagged notched maple fan
        put(-1, -2, c_hi)
        put(1, -2, c_md)
        put(-2, -1, c_hi)
        put(-1, -1, c_hi)
        put(0, -1, c_md)
        put(1, -1, c_md)
        put(-1, 0, c_md)
        put(0, 0, c_md)
        put(1, 0, c_dk)
        put(2, 0, c_dk)
        put(-1, 1, c_dk)
        put(1, 1, c_dk)
        put(0, 1, c_cr, only_over=True)
    else:
        # Pointed layered palmate cluster
        put(0, -1, c_hi)
        put(-2, 0, c_hi)
        put(-1, 0, c_hi)
        put(0, 0, c_md)
        put(1, 0, c_dk)
        put(-1, 1, c_md)
        put(0, 1, c_dk)
        put(2, 0, c_md)
        put(1, 2, c_dk)
        put(1, 1, c_cr, only_over=True)


def render_maple_lobe(
    c: Canvas,
    canopy_mask: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    bias: float,
    ramp: list[RGBA],
    seed: int,
    alt_ramp: list[RGBA] | None = None,
) -> None:
    """Sculpt one jagged multi-tuft autumn maple bough pad."""
    # Deep inter-bough overhang shadow crease on lower foliage
    for y in range(max(0, int(cy + ry * 0.22)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - (cy + 1.5)) / max(ry, 0.5)
            if 0.62 <= dx * dx + dy * dy <= 1.24 and canopy_mask[y, x]:
                c.buf[y, x] = ramp[0] if (x + y) % 3 != 0 else ramp[1]

    anchors: list[tuple[int, int, int]] = []
    row_idx = 0
    for base_y in range(int(cy - ry), int(cy + ry) + 1, 3):
        x_off = (row_idx % 2) * 2
        row_idx += 1
        for base_x in range(int(cx - rx) + x_off, int(cx + rx) + 1, 3):
            hval = (base_x * 79 + base_y * 37 + seed * 23) & 0xFF
            tx = base_x + ((hval % 3) - 1)
            ty = base_y + (((hval >> 3) % 3) - 1)
            ndx = (tx - cx) / max(rx, 0.5)
            ndy = (ty - cy) / max(ry, 0.5)
            # Strong star-harmonic irregular margin so lobe silhouette is richly notched
            ang_mod = 0.12 * (((tx * 17 + ty * 11 + seed) % 5) - 2)
            if ndx * ndx + ndy * ndy <= 0.88 + ang_mod:
                anchors.append((ty, tx, hval))

    anchors.sort(key=lambda item: (-item[0], -item[1]))
    max_i = len(ramp) - 1

    for ty, tx, hval in anchors:
        g_light = -0.52 * ((tx - 23.0) / 19.0) - 0.64 * ((ty - 21.0) / 19.0)
        l_light = -0.44 * ((tx - cx) / max(rx, 1.0)) - 0.56 * ((ty - cy) / max(ry, 1.0))
        val = 0.54 * g_light + 0.46 * l_light + bias
        norm = max(0.0, min(1.0, (val + 0.78) / 1.52))
        ti = 1 + int(round(norm * (max_i - 2)))
        use_ramp = alt_ramp if (alt_ramp is not None and (hval % 3 == 0)) else ramp
        ti_clamped = max(1, min(len(use_ramp) - 2, ti))
        stamp_maple_star_tuft(c, tx, ty, use_ramp, ti_clamped, hval, canopy_mask)


def make_sea_maple() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    mpl = R["maple"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    mos = R["moss"]
    soi = R["soil"]

    # Rich layered autumn maple ramps: deep wine -> crimson -> scarlet -> fiery vermilion -> amber-gold
    crimson_ramp = [mpl[0], mpl[1], mpl[2], mpl[3], red[3], mpl[4], aka[5], aka[6]]
    golden_ramp = [mpl[0], mpl[1], brk[2], mpl[4], aka[4], aka[5], cha[6], yel[5]]
    amber_crest = [mpl[1], mpl[2], mpl[3], aka[4], org[3], cha[6], cha[7], yel[5]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # 1. Back lower crimson skirt boughs
    render_maple_lobe(c, mask, 10.5, 34.0, 8.2, 6.4, -0.24, crimson_ramp, seed=13)
    render_maple_lobe(c, mask, 37.5, 35.0, 8.4, 6.4, -0.32, crimson_ramp, seed=29)

    # 2. Mighty furrowed maple trunk & spreading buttress roots (center_x=24, y=35..59)
    c.shadow_ellipse(26.0, 58.2, 15.0, 4.2, soi[0])
    c.shadow_ellipse(25.0, 57.4, 11.0, 3.0, dkw[0])

    for y in range(35, 57):
        half_w = 4 if y < 43 else (5 if y < 50 else 6)
        x0 = 24 - half_w
        x1 = 24 + half_w - 1
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = wod[1]
            elif rel == span:
                col = dkw[0]
            elif rel == 1:
                col = ced[4]
            elif rel == 2:
                col = wod[5] if (x + y) % 4 != 0 else wod[3]
            elif rel >= span - 1:
                col = wod[1]
            else:
                fur = (x * 2 + (y // 2)) % 4
                col = wod[1] if fur == 0 else (wod[4] if fur == 1 else wod[3])
            if y <= 38:
                col = dkw[1] if rel > 1 else wod[1]
            elif y <= 40 and col in (ced[4], wod[5], wod[4]):
                col = wod[2]
            c.px(x, y, col)

    # Bark hollow & spreading limbs reaching up into airy canopy pockets
    c.px(25, 47, dkw[0])
    c.px(24, 46, wod[4])
    for bx0, by0, bx1, by1, bc in [
        (22, 37, 12, 28, dkw[2]),
        (23, 37, 13, 28, wod[3]),
        (26, 37, 36, 29, dkw[1]),
        (25, 37, 35, 29, wod[2]),
        (24, 35, 20, 23, dkw[2]),
        (25, 35, 30, 23, dkw[1]),
    ]:
        c.line(bx0, by0, bx1, by1, bc)

    # Flaring gnarled surface roots (y=55..60)
    for i, (rx, ry) in enumerate([(18, 55), (16, 56), (14, 57), (12, 58)]):
        c.px(rx, ry, wod[4] if i < 3 else wod[3])
        c.px(rx, ry + 1, wod[2])
        c.px(rx + 1, ry + 1, dkw[1])
    for rx, ry, rc in [
        (22, 56, wod[4]), (23, 56, wod[3]), (22, 57, wod[3]), (21, 58, wod[2]),
        (25, 56, dkw[1]), (26, 57, wod[2]), (27, 58, dkw[1]),
    ]:
        c.px(rx, ry, rc)
    for i, (rx, ry) in enumerate([(29, 55), (31, 56), (33, 57), (35, 58)]):
        c.px(rx, ry, wod[2] if i < 2 else wod[1])
        c.px(rx, ry + 1, dkw[0])

    # Moss tufts & fallen scarlet/gold maple leaves around trunk base
    for fx, fy, fc in [
        (17, 58, mos[3]), (18, 58, mos[4]), (29, 58, mos[2]),
        (10, 58, aka[5]), (11, 58, mpl[3]), (15, 59, yel[5]), (16, 59, cha[5]),
        (20, 60, mpl[4]), (31, 59, aka[5]), (32, 59, mpl[3]), (37, 58, cha[6]),
    ]:
        c.px(fx, fy, fc)

    # 3. Multi-tiered asymmetric 3/4 autumn bough pads (layered wide wings + sunlit golden-crimson dome)
    render_maple_lobe(c, mask, 24.0, 35.5, 9.5, 6.4, -0.16, crimson_ramp, seed=41)
    render_maple_lobe(c, mask, 9.0, 23.0, 8.2, 7.2, 0.08, crimson_ramp, seed=53, alt_ramp=golden_ramp)
    render_maple_lobe(c, mask, 38.5, 24.0, 8.4, 7.2, -0.10, crimson_ramp, seed=67)
    render_maple_lobe(c, mask, 23.5, 24.5, 10.5, 7.8, 0.06, crimson_ramp, seed=79, alt_ramp=golden_ramp)

    # Upper 3/4 sunlit crown tiers (bursting with golden-orange & bright scarlet!)
    render_maple_lobe(c, mask, 32.5, 14.0, 8.8, 6.8, 0.16, crimson_ramp, seed=97, alt_ramp=golden_ramp)
    render_maple_lobe(c, mask, 15.5, 13.0, 9.6, 7.2, 0.34, golden_ramp, seed=109, alt_ramp=amber_crest)
    render_maple_lobe(c, mask, 24.5, 9.0, 9.0, 6.0, 0.32, golden_ramp, seed=127, alt_ramp=amber_crest)

    # 4. Selective warm wine-crimson outline (preserving multi-lobed notches & branch windows)
    edge_updates: list[tuple[int, int, RGBA]] = []
    for y in range(c.h):
        for x in range(c.w):
            if not mask[y, x]:
                continue
            emp_up = y == 0 or c.buf[y - 1, x, 3] == 0
            emp_dn = y == c.h - 1 or c.buf[y + 1, x, 3] == 0
            emp_lt = x == 0 or c.buf[y, x - 1, 3] == 0
            emp_rt = x == c.w - 1 or c.buf[y, x + 1, 3] == 0
            if not (emp_up or emp_dn or emp_lt or emp_rt):
                continue
            if emp_dn and y >= 27:
                edge_updates.append((x, y, mpl[0]))
            elif emp_rt and x >= 31 and y >= 18:
                edge_updates.append((x, y, mpl[0]))
            elif emp_dn or emp_rt:
                edge_updates.append((x, y, mpl[1]))
            elif x <= 25 and y <= 16:
                edge_updates.append((x, y, mpl[2]))
            else:
                edge_updates.append((x, y, mpl[1]))
    for x, y, col in edge_updates:
        c.buf[y, x] = col

    # Crisp golden-sunlit star-leaf tip accents on upper-left boughs + 2 fluttering falling leaves
    for gx, gy, gc in [
        (12, 9, yel[5]), (13, 9, aka[6]), (19, 6, yel[5]), (20, 6, cha[7]),
        (25, 6, aka[6]), (9, 18, yel[5]), (17, 17, cha[7]), (28, 12, aka[6]),
        (7, 43, aka[5]), (8, 43, mpl[3]),   # fluttering leaf left
        (40, 45, cha[6]), (41, 46, mpl[4]), # fluttering leaf right
    ]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 5. fm-w02-sea-cider (3x2 = 48x32, Class A)
# Outdoor autumn harvest table laden with spiced cider dispenser, mugs, and pumpkin pie.
# ---------------------------------------------------------------------------
def make_sea_cider() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    dkw = R["darkwood"]
    soi = R["soil"]
    strw = R["straw"]
    mpl = R["maple"]
    red = R["red"]
    brk = R["brick"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    grn = R["green"]
    cre = R["cream"]
    wht = R["white"]
    cwh = R["coolwhite"]

    # 1. Ground contact shadow under harvest table
    c.rect(5, 27, 43, 29, soi[0])
    c.hline(7, 42, 30, soi[0])
    c.px(4, 28, soi[0])
    c.px(44, 28, soi[0])

    # 2. Recessed back table legs + lower wooden stretcher shelf & harvest apple basket (y=21..27)
    for lx in (9, 36):
        c.rect(lx, 21, lx + 2, 26, dkw[1])
        c.vline(lx + 1, 22, 25, wod[2])
    # Stretcher rail connecting legs (x=8..39, y=25..26)
    c.hline(8, 39, 25, wod[3])
    c.hline(8, 39, 26, dkw[1])

    # Small woven harvest apple basket tucked on lower shelf (x=15..22, y=22..26)
    c.rect(15, 23, 22, 26, wod[1])
    c.rect(16, 23, 21, 25, strw[3])
    c.hline(16, 21, 23, strw[4])
    c.px(17, 24, strw[2])
    c.px(19, 24, strw[2])
    # Red apples peeking inside basket
    c.px(17, 22, red[4])
    c.px(18, 22, red[3])
    c.px(19, 22, yel[4])
    c.px(20, 22, red[4])

    # 3. Front sturdy 3/4 square timber legs (x=5..7 & x=40..42, y=21..29)
    for lx in (5, 40):
        c.rect(lx, 21, lx + 3, 29, dkw[1])
        c.vline(lx + 1, 22, 28, flw[4])
        c.vline(lx + 2, 22, 28, wod[3])
        c.hline(lx + 1, lx + 2, 29, dkw[0])

    # 4. 3/4 Rectangular Oak Harvest Tabletop (x=3..44, y=11..19) + 2px Front Apron (y=20..21)
    c.rect(3, 11, 44, 21, dkw[1])
    for y in range(12, 20):
        for x in range(4, 44):
            if y == 12:
                col = ced[6] if x < 34 else ced[5]
            elif y in (14, 17):
                col = flw[3] if (x + y) % 7 != 0 else wod[3]  # horizontal plank seam
            else:
                col = flw[5] if x < 26 else flw[4]
            c.px(x, y, col)
    # Sunlit left tabletop bevel & front apron thickness
    c.vline(4, 12, 19, ced[6])
    c.hline(4, 43, 20, flw[3])
    c.hline(5, 42, 21, wod[2])

    # 5. Draped Autumn Harvest Table Runner Cloth (x=19..35, y=11..24)
    # Flat top portion across tabletop (y=11..19)
    for y in range(11, 20):
        for x in range(19, 36):
            if x in (19, 35):
                col = yel[4] if y < 18 else cha[4]  # golden woven border
            elif (x + y) % 4 == 0:
                col = mpl[4]
            else:
                col = red[3] if x < 29 else mpl[3]
            c.px(x, y, col)
    # Front hanging drape over table apron (y=20..24) with golden fringe tassels!
    for y in range(20, 24):
        for x in range(19, 36):
            if x in (19, 35):
                col = cha[5] if y < 22 else cha[3]
            elif y == 20:
                col = red[4]  # sunlit fold crease at tabletop edge
            else:
                col = mpl[2] if (x + y) % 3 != 0 else mpl[1]
            c.px(x, y, col)
    for x in range(19, 36, 2):
        c.px(x, 24, yel[5] if x < 30 else cha[5])

    # 6. Tabletop Feast Prop 1 — Tall Spiced Cider Dispenser on Wooden Stand (x=6..15, y=3..17)
    # Wooden stand base (x=6..15, y=14..17)
    c.rect(6, 14, 15, 17, dkw[1])
    c.hline(7, 14, 14, ced[4])
    c.hline(7, 14, 15, wod[3])
    c.px(7, 16, flw[3])
    c.px(14, 16, wod[2])

    # Cylindrical glowing glass cider jar (x=7..14, y=5..14)
    c.rect(7, 5, 14, 14, mpl[1])
    for y in range(6, 14):
        for x in range(8, 14):
            if x == 8:
                col = wht[6] if y <= 11 else yel[5]  # crisp vertical glass reflection
            elif x == 9:
                col = yel[5] if y <= 8 else cha[7]
            elif x <= 11:
                col = aka[6] if y <= 9 else cha[6]
            elif x == 12:
                col = aka[5] if y <= 9 else mpl[4]
            else:
                col = mpl[3]
            c.px(x, y, col)
    # Floating apple slice & dark cinnamon stick visible inside amber cider!
    c.px(10, 8, yel[5])
    c.px(11, 8, red[4])
    c.line(11, 10, 12, 12, dkw[2])
    # Domed copper-and-wood dispenser lid (x=8..13, y=3..5)
    c.hline(8, 13, 5, dkw[1])
    c.hline(8, 13, 4, cha[5])
    c.px(9, 4, yel[5])
    c.px(10, 4, cha[7])
    c.rect(10, 3, 11, 3, dkw[2])  # lid knob
    # Brass spigot tap at front-center (x=11, y=13..15)
    c.px(11, 13, yel[5])
    c.px(11, 14, cha[6])
    c.px(11, 15, yel[5])

    # 7. Tabletop Feast Prop 2 — Two Steaming Stoneware Cider Mugs (x=16..24, y=7..18)
    # Back mug (x=16..19, y=10..15)
    c.rect(16, 11, 19, 15, wod[1])
    c.hline(17, 18, 11, cha[6])  # 3/4 cider top
    c.px(16, 11, cre[6])
    c.rect(17, 12, 18, 14, cre[5])
    c.px(17, 12, cre[6])
    c.hline(17, 18, 14, brk[4])
    c.px(15, 12, cre[4])         # mug handle left
    c.px(15, 13, wod[2])

    # Front mug (x=20..24, y=12..17)
    c.rect(20, 13, 23, 17, wod[1])
    c.hline(21, 22, 13, cha[6])  # 3/4 glowing cider top
    c.px(20, 13, cre[6])
    c.rect(21, 14, 22, 16, cre[5])
    c.px(21, 14, wht[6])
    c.hline(21, 22, 16, brk[4])
    c.px(24, 14, cre[5])         # mug handle right
    c.px(24, 15, wod[2])

    # Delicate rising warm white steam wisps above mugs (y=7..11)
    c.px(17, 9, wht[6])
    c.px(18, 8, cwh[4])
    c.px(22, 11, wht[6])
    c.px(21, 10, cwh[5])
    c.px(22, 9, cwh[4])

    # 8. Tabletop Feast Prop 3 — Whole Golden Autumn Pumpkin Pie (x=26..35, y=12..18)
    # Scalloped white ceramic pie dish + crimped golden pastry rim + spiced pumpkin filling
    c.ellipse(30.5, 15.2, 4.8, 2.8, wod[2])
    c.ellipse(30.5, 14.8, 4.5, 2.5, wht[5])
    c.ellipse(30.5, 14.6, 4.0, 2.1, cha[6])   # golden fluted pie crust
    c.px(27, 14, yel[5])
    c.px(28, 13, yel[5])
    c.px(30, 13, cha[7])
    c.ellipse(30.5, 14.7, 3.0, 1.5, aka[5])   # rich spiced pumpkin custard
    c.px(29, 14, aka[6])
    c.px(32, 15, mpl[4])
    # Sliced wedge line & fluffy whipped-cream dollop in center
    c.px(32, 14, mpl[2])
    c.px(30, 14, wht[6])
    c.px(31, 14, cre[5])

    # 9. Tabletop Feast Prop 4 — Mini Harvest Pumpkin & Glossy Red Apple (x=37..42, y=10..17)
    # Plump ribbed orange pumpkin (x=37..42, y=11..16)
    c.rect(37, 12, 42, 16, mpl[1])
    c.rect(38, 12, 41, 15, aka[5])
    c.vline(38, 12, 15, aka[6])
    c.px(38, 12, yel[5])
    c.vline(39, 12, 15, mpl[4])  # pumpkin rib crease
    c.vline(40, 12, 15, aka[5])
    c.vline(41, 13, 15, mpl[3])
    c.px(39, 10, grn[4])         # curly green pumpkin stem
    c.px(40, 11, grn[2])
    # Glossy red harvest apple in front-left of pumpkin (x=36..38, y=15..17)
    c.rect(36, 15, 38, 17, mpl[1])
    c.px(36, 15, wht[6])
    c.px(37, 15, red[4])
    c.px(36, 16, red[4])
    c.px(37, 16, red[3])

    return c


# ---------------------------------------------------------------------------
# 6. fm-w02-sea-snowm (2x2 = 32x32, Class A)
# Plump cheerful farmyard snowman wearing a knit red scarf, bucket hat, and twig arms.
# ---------------------------------------------------------------------------
def make_sea_snowm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    aka = R["aka"]
    grn = R["green"]
    wod = R["wood"]
    dkw = R["darkwood"]

    # 1. Cool winter ground snow base & bottom-right cast shadow
    c.shadow_ellipse(17.2, 26.8, 11.2, 3.4, til[2])
    c.ellipse(15.5, 26.4, 9.6, 2.8, cwh[3])
    c.ellipse(15.0, 26.1, 8.6, 2.3, wht[5])
    c.hline(8, 18, 25, wht[6])

    # 2. Gnarled Branched Wooden Twig Arms (drawn behind snowball shoulders)
    # Left twig arm reaching up-left (x=3..9, y=14..19)
    c.line(9, 19, 4, 15, wod[3])
    c.line(9, 20, 4, 16, dkw[1])
    c.line(6, 16, 6, 14, wod[4])  # upper twig fork
    c.line(5, 16, 3, 17, wod[2])  # lower twig fork
    c.px(4, 14, wht[6])           # tiny snow tuft perched on twig

    # Right twig arm reaching up-right (x=22..28, y=14..19)
    c.line(22, 19, 27, 15, wod[2])
    c.line(22, 20, 27, 16, dkw[0])
    c.line(25, 16, 25, 14, wod[3])
    c.line(26, 16, 28, 17, dkw[2])
    c.px(26, 14, red[4])          # cheerful red winter berry + holly leaf on twig
    c.px(27, 14, grn[3])

    # 3. Helper for directional 3/4 top-left-lit plump snowball (zero pillow shading!)
    def draw_snowball(cx: float, cy: float, rx: float, ry: float) -> None:
        for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
            for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 > 1.0:
                    continue
                if d2 >= 0.78:
                    # Selective cool-tinted winter outline (lighter top-left, deeper slate bottom-right)
                    if dx < -0.15 and dy < -0.15:
                        col = cwh[2]
                    elif dx > 0.25 or dy > 0.35:
                        col = til[2]
                    else:
                        col = til[3]
                else:
                    # Top-left directional spherical illumination
                    light = -0.58 * dx - 0.62 * dy
                    if light >= 0.22:
                        col = wht[6]
                    elif light >= -0.10:
                        col = wht[5]
                    elif light >= -0.38:
                        col = cwh[4]
                    else:
                        col = cwh[3] if dy < 0.45 else cwh[2]
                c.px(x, y, col)

    # Lower plump body snowball (cx=15.5, cy=21.8, rx=8.2, ry=6.0)
    draw_snowball(15.5, 21.8, 8.2, 6.0)

    # Coal pebble buttons down center-left belly
    for by in (20, 23, 25):
        c.px(14, by, kur[1])
        c.px(15, by, cwh[3])

    # Upper plump head snowball (cx=15.5, cy=13.2, rx=5.8, ry=4.9)
    draw_snowball(15.5, 13.2, 5.8, 4.9)

    # 4. Cozy Knit Red-and-Cream Winter Scarf (neck roll y=16..18 + hanging fringed tail x=17..20, y=18..25)
    for y in range(16, 19):
        for x in range(10, 22):
            if x in (10, 21) or (y == 18 and x < 17):
                col = mpl[1]
            elif y == 16:
                col = red[4] if x < 18 else red[3]
            elif y == 17:
                # Fair-isle cream stitch pattern
                col = wht[5] if x % 3 == 0 else (red[4] if x < 16 else red[3])
            else:
                col = red[2]
            c.px(x, y, col)

    # Hanging scarf tail on front-right chest (x=17..20, y=18..25)
    for y in range(18, 25):
        c.px(17, y, mpl[2])
        c.px(18, y, wht[5] if y == 22 else red[4])
        c.px(19, y, wht[4] if y == 22 else red[3])
        c.px(20, y, mpl[1])
    # Fringe tassels at bottom of scarf tail (y=25)
    c.px(17, 25, wht[5])
    c.px(18, 25, red[3])
    c.px(19, 25, wht[5])
    c.px(20, 25, mpl[2])

    # 5. Cheerful Face + Prominent 3D Orange Carrot Nose!
    c.px(13, 12, kur[1])  # left coal eye
    c.px(17, 12, kur[1])  # right coal eye
    c.px(12, 13, pnk[4])  # rosy winter cheek
    c.px(18, 13, pnk[4])
    # Coal smile dots
    c.px(14, 15, kur[2])
    c.px(15, 15, kur[1])
    c.px(16, 15, kur[2])
    # Tapered 4px bright orange carrot nose jutting forward-left (x=11..15, y=13..14)
    c.px(15, 13, aka[5])
    c.px(14, 13, aka[6])
    c.px(13, 13, aka[6])
    c.px(12, 13, aka[5])
    c.px(11, 13, mpl[4])
    c.px(14, 14, mpl[3])
    c.px(15, 14, mpl[2])

    # 6. Jaunty Upturned Galvanized Tin Bucket Hat tilted slightly right (x=10..21, y=2..10)
    # 3/4 elliptical upturned bucket top face (y=2..4, x=12..19)
    c.rect(12, 3, 19, 4, kur[2])
    c.hline(13, 18, 2, kur[2])
    c.hline(13, 18, 3, ibu[7])
    c.hline(13, 18, 4, ibu[5])
    # Tapered tin bucket sides widening down to rolled rim (y=5..9)
    for y in range(5, 10):
        x0 = 11 if y < 7 else 10
        x1 = 20 if y < 8 else 21
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = kur[2] if x == x0 else kur[1]
            elif y == 9:
                col = stl[5] if x < 16 else kur[2]  # rolled bucket rim sitting on head
            elif x <= 13:
                col = ibu[7] if x == 12 else stl[5]
            elif x <= 17:
                col = stl[4] if y != 7 else ibu[4]  # horizontal tin rib
            else:
                col = ibu[3]
            c.px(x, y, col)
    c.hline(11, 20, 10, til[1])  # crisp hat brim shadow on forehead
    # Looped metal wire bail handle draping across front of bucket + tiny snow tuft on top-left
    c.px(11, 7, stl[6])
    c.hline(12, 17, 8, ibu[6])
    c.px(18, 7, stl[4])
    c.px(12, 2, wht[6])
    c.px(13, 2, wht[6])
    c.px(14, 2, cwh[5])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w02-sea-sled (2x2 = 32x32, Class A)
# Classic red-runner wooden winter sled loaded with tied fireplace logs.
# ---------------------------------------------------------------------------
def make_sea_sled() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    red = R["red"]
    mpl = R["maple"]
    stl = R["steel"]
    kur = R["kuro"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cre = R["cream"]
    cha = R["cha"]
    strw = R["straw"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # 1. Winter ground contact shadow & snow powder spray under runners
    c.rect(5, 26, 28, 28, til[2])
    c.hline(7, 27, 29, til[3])
    for sx, sy, sc in [
        (4, 27, wht[6]), (5, 28, cwh[4]), (12, 28, wht[6]),
        (21, 28, wht[6]), (27, 28, wht[5]), (28, 27, cwh[4]),
    ]:
        c.px(sx, sy, sc)

    # 2. Farther (back-left) red iron runner peeking behind deck (x=5..25, y=19..22)
    c.hline(7, 25, 22, mpl[2])
    c.px(5, 20, red[3])
    c.px(6, 21, red[2])
    for sx in (10, 18, 24):
        c.vline(sx, 20, 21, kur[2])

    # 3. Coiled hemp pull-rope attached to front steering bar (x=2..7, y=19..25)
    for rx, ry, rc in [
        (6, 18, strw[4]), (5, 19, strw[5]), (4, 20, strw[4]),
        (3, 21, strw[5]), (2, 22, strw[4]), (2, 23, strw[3]),
        (3, 24, strw[4]), (4, 24, strw[3]), (5, 23, wod[2]),
    ]:
        c.px(rx, ry, rc)

    # 4. Nearer Crimson-Red Iron Runner + Swan-Neck Front Curl + Vertical Struts (x=3..28, y=17..27)
    # Curved swan-neck front runner sweeping up on left (x=3..8, y=17..26)
    for rx, ry, rc in [
        (5, 17, red[4]), (6, 17, red[5]),
        (4, 18, red[4]), (3, 19, red[4]), (3, 20, red[3]),
        (3, 21, mpl[3]), (4, 22, red[4]), (5, 23, red[4]),
        (6, 24, red[4]), (7, 25, red[3]), (8, 26, red[3]),
    ]:
        c.px(rx, ry, rc)
    # Horizontal runner blade (x=8..28, y=26..27) with gleaming steel bottom skate edge
    c.hline(8, 28, 26, red[3])
    c.hline(9, 22, 26, red[4])
    c.hline(8, 27, 27, stl[4])
    c.px(28, 25, red[2])
    c.px(28, 26, mpl[1])
    # Three vertical wrought-iron runner stanchions (x=10, 18, 25, y=22..25)
    for sx in (10, 18, 25):
        c.vline(sx, 22, 25, kur[1])
        c.vline(sx + 1, 22, 25, stl[3])

    # 5. True 3/4 Slatted Ash-Oak Wooden Sled Deck (x=5..29, y=15..22)
    # Front red steering crossbar at left nose (x=5..9, y=17..20)
    c.line(5, 17, 8, 20, red[4])
    c.line(5, 18, 8, 21, mpl[2])

    # Parallelogram 3/4 wooden deck slats (top plane y=16..20, front thickness y=21)
    c.rect(7, 16, 28, 21, dkw[1])
    # 3 lengthwise deck slats with dark slat gaps
    c.hline(7, 27, 16, ced[6])
    c.hline(7, 27, 17, flw[4])
    c.hline(8, 28, 18, wod[2])   # slat gap 1
    c.hline(8, 28, 19, ced[5])
    c.hline(8, 28, 20, flw[4])
    c.hline(8, 28, 21, wod[2])   # front thickness edge
    c.vline(29, 17, 21, dkw[0])

    # 6. Stacked Bundle of 5 Tied Fireplace Logs on Sled Deck (x=9..27, y=7..19)
    def draw_log(x0: int, y0: int, length: int, birch: bool = False) -> None:
        # Cylindrical bark body extending right from (x0+2 .. x0+length)
        for x in range(x0 + 2, x0 + length + 1):
            is_end = (x == x0 + length)
            if birch:
                c.px(x, y0, wod[2])
                c.px(x, y0 + 1, cre[6] if not is_end else wod[2])
                c.px(x, y0 + 2, kur[2] if (x % 4 == 0 and not is_end) else (cre[5] if not is_end else wod[1]))
                c.px(x, y0 + 3, cre[3] if not is_end else dkw[1])
                c.px(x, y0 + 4, dkw[1])
            else:
                c.px(x, y0, dkw[1])
                c.px(x, y0 + 1, wod[5] if (x + y0) % 3 != 0 and not is_end else wod[3])
                c.px(x, y0 + 2, wod[4] if not is_end else wod[2])
                c.px(x, y0 + 3, wod[2] if not is_end else dkw[1])
                c.px(x, y0 + 4, dkw[0])

        # Crisp 3/4 front-left circular heartwood end-grain face (x0..x0+2, y0..y0+4)
        c.rect(x0, y0 + 1, x0 + 2, y0 + 3, cha[7])
        c.hline(x0 + 1, x0 + 2, y0, wod[2])
        c.hline(x0 + 1, x0 + 2, y0 + 4, dkw[1])
        c.vline(x0, y0 + 1, y0 + 3, wod[3])
        c.px(x0 + 1, y0 + 1, ced[6])   # sunlit cut wood top-left
        c.px(x0 + 2, y0 + 1, cha[6])
        c.px(x0 + 1, y0 + 2, cha[5])   # heartwood center core
        c.px(x0 + 2, y0 + 3, flw[3])

    # Bottom layer of 3 logs (drawn back-to-front so front log overlaps cleanly!)
    draw_log(9, 11, 15, birch=False)   # back-left oak log
    draw_log(10, 13, 16, birch=True)   # middle white birch log
    draw_log(11, 15, 16, birch=False)  # front-right oak log

    # Upper pyramid layer of 2 logs
    draw_log(10, 8, 15, birch=True)    # upper-back white birch log
    draw_log(12, 10, 15, birch=False)  # upper-front split oak log

    # Taut knotted natural hemp binding rope cinching the log bundle (x=18..19, y=8..20)
    for ry in range(8, 20):
        c.px(18, ry, strw[5] if ry < 14 else strw[4])
        c.px(19, ry, strw[3] if ry < 15 else wod[2])
    # Rope knot on top-front (x=17..19, y=9..10)
    c.px(17, 9, strw[5])
    c.px(18, 9, wht[5])

    # Fresh winter snow dusting resting on top of the log stack
    for sx, sy, sc in [
        (12, 8, wht[6]), (13, 8, wht[6]), (14, 8, cwh[5]), (15, 8, wht[6]),
        (20, 8, wht[6]), (21, 8, cwh[5]), (22, 8, wht[5]),
        (14, 10, wht[6]), (15, 10, cwh[5]), (21, 10, wht[6]), (22, 10, cwh[4]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 8. fm-w02-sea-pine (3x4 = 48x64, Class B)
# Snow-dusted evergreen spruce tree sparkling with tiny festive golden ornaments.
# ---------------------------------------------------------------------------
def stamp_pine_needle_tuft(
    c: Canvas,
    tx: int,
    ty: int,
    ramp: list[RGBA],
    ti: int,
    variant: int,
    canopy_mask: np.ndarray,
) -> None:
    """Stamp a drooping spiky 3x4 / 4x4 evergreen spruce needle fan."""
    max_i = len(ramp) - 1
    c_hi = ramp[min(max_i, ti + 1)]
    c_md = ramp[max(0, min(max_i, ti))]
    c_dk = ramp[max(1, min(max_i, ti - 1))]
    c_cr = ramp[max(0, min(max_i, ti - 2))]

    def put(dx: int, dy: int, col: RGBA, only_over: bool = False) -> None:
        px_x, px_y = tx + dx, ty + dy
        if 0 <= px_x < c.w and 0 <= px_y < c.h:
            if only_over and not canopy_mask[px_y, px_x]:
                return
            c.buf[px_y, px_x] = col
            canopy_mask[px_y, px_x] = True

    if variant % 2 == 0:
        put(0, -1, c_hi)
        put(-1, 0, c_hi)
        put(0, 0, c_md)
        put(1, 0, c_md)
        put(-2, 1, c_md)
        put(-1, 1, c_md)
        put(0, 1, c_dk)
        put(1, 1, c_dk)
        put(-1, 2, c_dk)
        put(1, 2, c_dk)
        put(0, 2, c_cr, only_over=True)
    else:
        put(0, -1, c_hi)
        put(-1, 0, c_hi)
        put(0, 0, c_md)
        put(1, 0, c_dk)
        put(-1, 1, c_md)
        put(0, 1, c_md)
        put(1, 1, c_dk)
        put(2, 1, c_dk)
        put(0, 2, c_dk)
        put(1, 2, c_cr, only_over=True)


def render_spruce_finger_bough(
    c: Canvas,
    mask: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    bias: float,
    ramp: list[RGBA],
    seed: int,
    snow_cap: bool = True,
) -> None:
    """Render one drooping 3/4 spruce finger-bough lobe + organic clumped snow mantle."""
    wht = R["white"]
    cwh = R["coolwhite"]
    ink = R["ink"]

    # Carve deep evergreen under-tier shadow beneath bough onto lower whorl
    for y in range(max(0, int(cy + ry * 0.3)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - (cy + 1.8)) / max(ry, 0.5)
            if 0.55 <= dx * dx + dy * dy <= 1.25 and mask[y, x]:
                c.buf[y, x] = ink[0] if (x + y) % 2 == 0 else ramp[0]

    anchors: list[tuple[int, int, int]] = []
    for base_y in range(int(cy - ry), int(cy + ry) + 1, 2):
        for base_x in range(int(cx - rx), int(cx + rx) + 1, 2):
            hval = (base_x * 67 + base_y * 41 + seed * 17) & 0xFF
            tx = base_x + ((hval % 3) - 1)
            ty = base_y + (((hval >> 2) % 2))
            ndx = (tx - cx) / max(rx, 0.5)
            ndy = (ty - cy) / max(ry, 0.5)
            # Teardrop drooping spruce finger shape (wider lower half, scalloped tips)
            widen = 1.12 if ndy > 0 else 0.88
            if (ndx / widen) ** 2 + ndy * ndy <= 0.92:
                anchors.append((ty, tx, hval))

    anchors.sort(key=lambda item: (-item[0], -item[1]))
    max_i = len(ramp) - 1
    for ty, tx, hval in anchors:
        g_light = -0.48 * ((tx - 23.5) / 18.0) - 0.55 * ((ty - 26.0) / 22.0)
        l_light = -0.45 * ((tx - cx) / max(rx, 1.0)) - 0.60 * ((ty - cy) / max(ry, 1.0))
        val = 0.45 * g_light + 0.55 * l_light + bias
        norm = max(0.0, min(1.0, (val + 0.78) / 1.50))
        ti = max(1, min(max_i - 1, 1 + int(round(norm * (max_i - 2)))))
        stamp_pine_needle_tuft(c, tx, ty, ramp, ti, hval, mask)

    # Organic clumped 3/4 snow pillow resting on upper-left/top shelf of the bough!
    if snow_cap:
        scx = cx - 0.5
        scy = cy - ry * 0.34
        srx = max(2.2, rx * 0.72)
        sry = max(1.6, ry * 0.44)
        for y in range(max(1, int(scy - sry - 1)), min(c.h - 1, int(scy + sry + 2))):
            for x in range(max(1, int(scx - srx - 1)), min(c.w - 1, int(scx + srx + 2))):
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                scallop = 0.14 * (((x * 13 + seed) % 3) - 1) if dy > 0.1 else 0.0
                if dx * dx + dy * dy <= 0.92 + scallop and mask[y, x]:
                    if dy > 0.42 or dx > 0.55:
                        scol = cwh[2] if x > 25 else cwh[3]  # cool blue snow shadow lip
                    elif dx < 0.15 and dy < 0.15:
                        scol = wht[6]                        # crisp sunlit snow crust
                    else:
                        scol = wht[5] if x < 26 else cwh[4]
                    c.buf[y, x] = scol


def make_sea_pine() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    tel = R["teal"]
    mid = R["midori"]
    wod = R["wood"]
    dkw = R["darkwood"]
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]
    yel = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    mpl = R["maple"]

    spruce_ramp = [fol[0], tel[0], fol[1], tel[1], fol[2], tel[2], mid[4], tel[4]]
    mask = np.zeros((c.h, c.w), dtype=bool)

    # 1. Winter ground shadow, dark furrowed spruce trunk & snowy root drift (y=47..60)
    c.shadow_ellipse(25.5, 58.2, 15.0, 4.0, til[1])
    c.ellipse(23.5, 57.6, 11.5, 3.0, cwh[3])
    c.ellipse(22.5, 57.2, 9.5, 2.2, wht[5])

    for y in range(45, 58):
        half_w = 3 if y < 51 else (4 if y < 55 else 5)
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(x0, x1 + 1):
            if y <= 49:
                col = dkw[0] if x > 23 else dkw[1]
            elif x == x0:
                col = dkw[1]
            elif x == x1:
                col = dkw[0]
            elif x <= x0 + 2:
                col = wod[3] if y % 2 == 0 else dkw[3]
            else:
                col = dkw[2]
            c.px(x, y, col)
    # Snow pockets settled on flaring roots
    c.hline(17, 21, 57, wht[6])
    c.hline(18, 22, 58, cwh[4])
    c.hline(26, 30, 57, cwh[4])
    c.hline(27, 30, 58, cwh[2])

    # 2. Five Overlapping Multi-Lobed Spruce Whorl Tiers (bottom-to-top, NEVER a flat cone!)
    # Tier 5: Wide sweeping bottom skirt boughs (y=41..52, x=5..42)
    tier5 = [
        (9.5, 46.5, 4.8, 4.2, -0.16, 11),
        (40.0, 46.5, 4.8, 4.2, -0.28, 17),
        (14.5, 48.0, 5.2, 4.5, -0.12, 23),
        (34.5, 48.0, 5.2, 4.5, -0.24, 29),
        (20.0, 49.0, 5.5, 4.6, -0.10, 31),
        (28.5, 49.0, 5.5, 4.6, -0.18, 37),
        (24.0, 49.5, 5.6, 4.5, -0.12, 41),
    ]
    for bx, by, rx, ry, bias, sd in tier5:
        render_spruce_finger_bough(c, mask, bx, by, rx, ry, bias, spruce_ramp, sd)

    # Tier 4: Lower-mid whorl (y=32..43, x=8..39)
    tier4 = [
        (11.5, 37.5, 4.6, 4.2, -0.04, 43),
        (36.5, 37.8, 4.6, 4.2, -0.18, 47),
        (16.5, 39.2, 5.2, 4.4, 0.02, 53),
        (31.5, 39.2, 5.2, 4.4, -0.12, 59),
        (24.0, 40.0, 5.8, 4.6, 0.00, 61),
    ]
    for bx, by, rx, ry, bias, sd in tier4:
        render_spruce_finger_bough(c, mask, bx, by, rx, ry, bias, spruce_ramp, sd)

    # Tier 3: Mid whorl (y=23..34, x=11..36)
    tier3 = [
        (14.0, 28.5, 4.5, 4.0, 0.10, 67),
        (34.0, 28.8, 4.5, 4.0, -0.08, 71),
        (19.0, 30.2, 5.0, 4.3, 0.14, 73),
        (29.0, 30.2, 5.0, 4.3, 0.00, 79),
        (24.0, 30.8, 5.2, 4.4, 0.10, 83),
    ]
    for bx, by, rx, ry, bias, sd in tier3:
        render_spruce_finger_bough(c, mask, bx, by, rx, ry, bias, spruce_ramp, sd)

    # Tier 2: Upper-mid whorl (y=15..25, x=14..33)
    tier2 = [
        (16.8, 20.0, 4.2, 3.8, 0.22, 89),
        (31.2, 20.2, 4.2, 3.8, 0.04, 97),
        (21.0, 21.2, 4.6, 4.0, 0.24, 101),
        (27.2, 21.2, 4.6, 4.0, 0.10, 103),
    ]
    for bx, by, rx, ry, bias, sd in tier2:
        render_spruce_finger_bough(c, mask, bx, by, rx, ry, bias, spruce_ramp, sd)

    # Tier 1: Crown whorl & pointed evergreen leader spire (y=5..16, x=18..29)
    tier1 = [
        (19.8, 12.5, 3.6, 3.5, 0.30, 107),
        (28.2, 12.8, 3.6, 3.5, 0.14, 109),
        (24.0, 13.2, 4.0, 3.6, 0.28, 113),
        (24.0, 8.2, 2.8, 3.2, 0.34, 127),
    ]
    for bx, by, rx, ry, bias, sd in tier1:
        render_spruce_finger_bough(c, mask, bx, by, rx, ry, bias, spruce_ramp, sd)

    # 3. Selective material-matched outer silhouette outline (pine darks on needles, cool slate on snow edges)
    snow_set = {wht[5], wht[6], cwh[2], cwh[3], cwh[4], cwh[5]}
    edge_updates: list[tuple[int, int, RGBA]] = []
    for y in range(c.h):
        for x in range(c.w):
            if not mask[y, x]:
                continue
            emp_up = y == 0 or c.buf[y - 1, x, 3] == 0
            emp_dn = y == c.h - 1 or c.buf[y + 1, x, 3] == 0
            emp_lt = x == 0 or c.buf[y, x - 1, 3] == 0
            emp_rt = x == c.w - 1 or c.buf[y, x + 1, 3] == 0
            if not (emp_up or emp_dn or emp_lt or emp_rt):
                continue
            cur = tuple(int(v) for v in c.buf[y, x])
            if cur in snow_set:
                edge_updates.append((x, y, til[3] if (emp_up and x < 26) else til[2]))
            else:
                if emp_dn or (emp_rt and x >= 28):
                    edge_updates.append((x, y, fol[0]))
                else:
                    edge_updates.append((x, y, tel[0]))
    for x, y, col in edge_updates:
        c.buf[y, x] = col

    # 4. Festive Golden Star/Bell Topper (x=22..25, y=2..5) + Sparkling Golden Bells & Ruby Ornaments!
    c.px(23, 2, yel[5])
    c.px(24, 2, cha[6])
    c.hline(22, 25, 3, yel[5])
    c.px(25, 3, cha[5])
    c.px(23, 4, wht[6])
    c.px(24, 4, cha[7])
    c.px(23, 5, cha[4])
    c.px(24, 5, dkw[1])

    # Tiny festive golden bell ornaments (3px bell cluster with white glint & dark clapper shadow)
    golden_bells = [
        (20, 14), (28, 15),
        (16, 22), (24, 23), (31, 22),
        (13, 31), (21, 33), (29, 32), (35, 31),
        (10, 41), (18, 43), (27, 43), (36, 41),
        (13, 50), (23, 51), (33, 50),
    ]
    for gx, gy in golden_bells:
        c.px(gx, gy - 1, wht[6])      # crisp top specular sparkle
        c.px(gx, gy, yel[5])          # bright gold bell body
        c.px(gx + 1, gy, cha[6])      # shaded gold side
        c.px(gx, gy + 1, cha[5])      # bell flare rim
        c.px(gx + 1, gy + 1, dkw[1])  # tiny bell clapper shadow pocket

    # Tiny ruby-red winter berry/bauble accents for cozy farm-village holiday warmth
    red_baubles = [
        (23, 11), (19, 19), (28, 20), (16, 28), (25, 29),
        (32, 27), (14, 38), (23, 39), (32, 38), (17, 48), (29, 48),
    ]
    for rx, ry in red_baubles:
        c.px(rx, ry, red[5])
        c.px(rx + 1, ry, red[3])
        c.px(rx, ry + 1, mpl[2])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w02-sea-leaf-dc (2x2 = 32x32, Class C, decal=True)
# Walkable crisp autumn decal of scattered orange and golden maple leaves.
# ---------------------------------------------------------------------------
def make_sea_leaf_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mpl = R["maple"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    wod = R["wood"]
    soi = R["soil"]

    # Helper to stamp a discrete flat 4x3 / 5x3 notched palmate maple leaf on walkable ground
    # Strictly leaves >= 2px outer transparent border, calm walkable figure-ground contrast
    def stamp_flat_maple(lx: int, ly: int, c_hi: RGBA, c_md: RGBA, c_dk: RGBA, c_edge: RGBA, orient: int) -> None:
        o = orient % 4
        if o == 0:
            # Star-lobed flat leaf pointing top-left
            c.px(lx + 1, ly, c_hi)
            c.px(lx, ly + 1, c_hi)
            c.px(lx + 1, ly + 1, c_md)
            c.px(lx + 2, ly + 1, c_md)
            c.px(lx + 3, ly, c_md)
            c.px(lx + 1, ly + 2, c_dk)
            c.px(lx + 2, ly + 2, c_dk)
            c.px(lx + 3, ly + 2, c_edge)
        elif o == 1:
            # Pointed maple leaf tilted right
            c.px(lx + 2, ly, c_hi)
            c.px(lx, ly + 1, c_hi)
            c.px(lx + 1, ly + 1, c_md)
            c.px(lx + 2, ly + 1, c_md)
            c.px(lx + 3, ly + 1, c_dk)
            c.px(lx + 1, ly + 2, c_dk)
            c.px(lx + 2, ly + 2, c_edge)
        elif o == 2:
            # Curled crisp autumn leaf
            c.px(lx, ly, c_hi)
            c.px(lx + 1, ly, c_hi)
            c.px(lx + 1, ly + 1, c_md)
            c.px(lx + 2, ly + 1, c_md)
            c.px(lx, ly + 2, c_md)
            c.px(lx + 2, ly + 2, c_dk)
            c.px(lx + 3, ly + 1, c_edge)
        else:
            # Compact 3x3 notched maple leaf
            c.px(lx + 1, ly, c_hi)
            c.px(lx, ly + 1, c_hi)
            c.px(lx + 1, ly + 1, c_md)
            c.px(lx + 2, ly + 1, c_dk)
            c.px(lx + 1, ly + 2, c_dk)
            c.px(lx + 2, ly + 2, c_edge)

    # 1. Tiny fallen maple twigs on ground (drawn under leaves)
    for tx, ty, tc in [
        (9, 17, wod[4]), (10, 17, wod[3]), (11, 18, wod[3]), (12, 18, wod[2]),
        (19, 11, wod[4]), (20, 12, wod[3]), (21, 12, wod[2]),
    ]:
        c.px(tx, ty, tc)

    # 2. Scattered outer autumn leaves (wind-swept diagonal pattern across 32x32 tile)
    pal_gold = (yel[4], cha[6], cha[5], cha[3])
    pal_orange = (aka[6], aka[5], aka[4], mpl[2])
    pal_scarlet = (aka[5], mpl[4], mpl[3], mpl[1])
    pal_amber = (org[4], org[3], cha[4], soi[2])
    pal_crimson = (red[4], mpl[4], mpl[2], mpl[1])

    outer_leaves = [
        (4, 5, pal_gold, 0),
        (14, 3, pal_orange, 3),
        (24, 5, pal_amber, 1),
        (25, 13, pal_gold, 2),
        (3, 14, pal_scarlet, 1),
        (5, 23, pal_amber, 0),
        (13, 26, pal_orange, 2),
        (23, 24, pal_crimson, 3),
    ]
    for lx, ly, (chi, cmd, cdk, cedg), ori in outer_leaves:
        stamp_flat_maple(lx, ly, chi, cmd, cdk, cedg, ori)

    # 3. Cozy wind-gathered central crescent drift of overlapping crisp maple leaves (x=8..23, y=8..23)
    drift_leaves = [
        (9, 10, pal_crimson, 0),
        (13, 9, pal_amber, 1),
        (17, 9, pal_scarlet, 2),
        (8, 13, pal_orange, 2),
        (19, 13, pal_crimson, 0),
        (11, 18, pal_scarlet, 1),
        (16, 19, pal_amber, 3),
        (20, 17, pal_orange, 1),
        # Upper overlapping golden & fiery vermilion leaves on top of drift
        (11, 11, pal_gold, 1),
        (15, 12, pal_orange, 0),
        (13, 15, pal_gold, 2),
        (17, 15, pal_orange, 3),
        (10, 15, pal_crimson, 3),
    ]
    for lx, ly, (chi, cmd, cdk, cedg), ori in drift_leaves:
        stamp_flat_maple(lx, ly, chi, cmd, cdk, cedg, ori)

    # 4. One tiny fallen autumn acorn resting beside the drift (x=21..22, y=21..22)
    c.px(21, 21, wod[2])  # dark cap
    c.px(22, 21, cha[6])  # golden nut
    c.px(22, 22, cha[4])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w02-sea-snow-dc (2x2 = 32x32, Class C, decal=True)
# Walkable crisp white winter snowpatch decal with boot tracks.
# ---------------------------------------------------------------------------
def make_sea_snow_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wht = R["white"]
    cwh = R["coolwhite"]
    til = R["tile"]

    # 1. Organic multi-lobed farmyard snowpatch mask (strictly >= 2px outer clear margin!)
    lobes = [
        (15.5, 16.0, 9.8, 7.6),
        (10.0, 12.5, 6.2, 5.2),
        (21.5, 13.0, 6.0, 5.0),
        (11.5, 20.5, 6.5, 4.8),
        (20.5, 19.8, 6.2, 4.8),
        # Two small detached melting snow islets
        (6.0, 24.5, 2.4, 1.8),
        (25.5, 6.5, 2.5, 1.8),
    ]

    snow_mask = np.zeros((c.h, c.w), dtype=bool)
    for y in range(2, 30):
        for x in range(2, 30):
            inside = False
            for cx, cy, rx, ry in lobes:
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                wobble = 0.07 * (((x * 11 + y * 7) % 5) - 2)
                if dx * dx + dy * dy <= 1.0 + wobble:
                    inside = True
                    break
            snow_mask[y, x] = inside

    # Seal isolated 1px pinholes inside snowpatch
    for y in range(3, 29):
        for x in range(3, 29):
            if not snow_mask[y, x]:
                if snow_mask[y - 1, x] and snow_mask[y + 1, x] and snow_mask[y, x - 1] and snow_mask[y, x + 1]:
                    snow_mask[y, x] = True

    # 2. Shade walkable snowpatch with soft 3/4 top-left winter sun bevel & cool blue lower edge
    for y in range(2, 30):
        for x in range(2, 30):
            if not snow_mask[y, x]:
                continue
            emp_up = not snow_mask[y - 1, x]
            emp_dn = not snow_mask[y + 1, x]
            emp_lt = not snow_mask[y, x - 1]
            emp_rt = not snow_mask[y, x + 1]

            if emp_dn or emp_rt:
                col = cwh[2] if emp_dn else cwh[3]  # soft cool-blue melting thickness rim
            elif emp_up or emp_lt:
                col = wht[6]                        # crisp sunlit snow bevel
            else:
                # Subtle wind-swept powder contour inside snowpatch
                wave = (x + y * 2) % 9
                if x + y < 29:
                    col = wht[6] if wave != 0 else wht[5]
                elif wave in (0, 1):
                    col = cwh[4]
                else:
                    col = wht[5] if x < 19 else cwh[5]
            c.px(x, y, col)

    # 3. Stamp 4 alternating left/right farm-boot tracks stepping diagonally SW -> NE!
    # Each boot print has recessed cool-blue compressed snow (heel + sole separated by 1px arch)
    # and a sunlit pushed-up white snow ridge on its bottom-right lip!
    def stamp_boot_track(bx: int, by: int, right_foot: bool) -> None:
        # Heel indent (2x2 at bottom-left of track)
        c.px(bx, by + 2, til[4])
        c.px(bx + 1, by + 2, cwh[2])
        c.px(bx, by + 3, cwh[2])
        c.px(bx + 1, by + 3, cwh[3])
        # Pushed-up snow ridge below heel
        c.px(bx + 1, by + 4, wht[6])
        c.px(bx + 2, by + 3, wht[6])

        # Arch ridge (1px raised snow bridge at by+1)
        off = 1 if right_foot else 0
        c.px(bx + 1 + off, by + 1, cwh[4])

        # Forefoot sole indent (3x2 at top-right of track)
        fx = bx + 1 + off
        fy = by - 1
        c.px(fx, fy, til[4])
        c.px(fx + 1, fy, til[4])
        c.px(fx + 2, fy, cwh[2])
        c.px(fx, fy + 1, cwh[2])
        c.px(fx + 1, fy + 1, cwh[3])
        c.px(fx + 2, fy + 1, cwh[3])
        # Crisp sunlit snow rim pushed up around bottom-right of sole
        c.px(fx + 3, fy + 1, wht[6])
        c.px(fx + 1, fy + 2, wht[6])
        c.px(fx + 2, fy + 2, wht[6])

    stamp_boot_track(8, 20, right_foot=False)
    stamp_boot_track(13, 18, right_foot=True)
    stamp_boot_track(15, 13, right_foot=False)
    stamp_boot_track(20, 11, right_foot=True)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w02-sea-maypole", 2, 4, "Class A", make_sea_maypole),
    ("fm-w02-sea-pool", 2, 2, "Class A", make_sea_pool),
    ("fm-w02-sea-hammock", 4, 2, "Class A", make_sea_hammock),
    ("fm-w02-sea-maple", 3, 4, "Class B", make_sea_maple),
    ("fm-w02-sea-cider", 3, 2, "Class A", make_sea_cider),
    ("fm-w02-sea-snowm", 2, 2, "Class A", make_sea_snowm),
    ("fm-w02-sea-sled", 2, 2, "Class A", make_sea_sled),
    ("fm-w02-sea-pine", 3, 4, "Class B", make_sea_pine),
    ("fm-w02-sea-leaf-dc", 2, 2, "Class C (decal)", make_sea_leaf_dc),
    ("fm-w02-sea-snow-dc", 2, 2, "Class C (decal)", make_sea_snow_dc),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Image.Image]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png from in-memory sprites."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 344
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "FM02 Farm Valley - Batch fm02_b07 Seasonal Decor: Spring, Summer, Autumn & Winter (4x QA + 1x | farm-valley.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, sp) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Image.Image]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        im = canvas.to_image()
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        generated.append((item_id, wt, ht, fcls, im))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
