#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b08.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b08
Title: 설원 야생 늑대 굴·눈올빼미 둥지·순록 뿔·겨울 덤불 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
                raise ValueError(f"Pure black forbidden in ramp {name}")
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

    def get_alpha(self, x: int, y: int) -> int:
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: float, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_snow_pillow(c: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    wh = R["white"]
    cw = R["coolwhite"]
    c.ellipse(cx, cy + 0.8, rx, ry, cw[3])
    c.ellipse(cx, cy, rx, ry * 0.88, wh[5])
    c.ellipse(cx - rx * 0.2, cy - ry * 0.2, rx * 0.65, ry * 0.6, wh[6])


# ---------------------------------------------------------------------------
# 1. sn-w02-wld-den (4x3 = 64x48, Class A)
# Shadowed snow-covered granite cave den flanked by scattered bones and paw tracks.
# ---------------------------------------------------------------------------
def make_wld_den() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    st = R["stone"]
    sl = R["soil"]
    kn = R["kinari"]
    yl = R["yellow"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow apron & trampled threshold pad in front of wolf den (x=7..56, y=32..43)
    c.ellipse(31.5, 38.0, 24.5, 5.5, cw[4])
    c.ellipse(31.0, 37.5, 22.0, 4.5, wh[5])

    # Faceted northern granite rock mound body (x=5..58, y=12..39)
    c.poly([(11, 13), (51, 13), (58, 25), (55, 38), (8, 38), (5, 25)], st[2])
    # Left sunlit granite boulders
    c.poly([(6, 23), (18, 16), (20, 37), (8, 37)], st[3])
    c.poly([(8, 24), (16, 18), (16, 31), (9, 31)], st[4])
    # Right shadowed granite boulders
    c.poly([(43, 16), (56, 23), (54, 37), (43, 37)], st[1])
    c.line(45, 21, 52, 26, st[3])
    # Arching granite lintel boulders over den mouth
    c.poly([(17, 17), (45, 17), (44, 25), (18, 25)], st[3])
    c.hline(20, 40, 19, st[4])

    # Low shadowed wolf-den cave mouth (x=20..42, y=23..38)
    c.poly([(20, 37), (22, 26), (31, 23), (40, 26), (42, 37)], ik[0])
    c.poly([(22, 37), (24, 28), (31, 25), (38, 28), (40, 37)], ik[0])
    # Scraped frozen earth & trampled snow floor at den mouth
    c.ellipse(31.0, 37.0, 10.5, 2.5, sl[2])
    c.ellipse(31.0, 37.8, 8.5, 1.6, sl[3])

    # Class A thick 3/4 snow-drift blanket & hardy pine scrub over granite mound (y=5..19)
    c.poly([(14, 6), (48, 6), (55, 14), (50, 19), (12, 19), (8, 14)], cw[3])
    c.poly([(15, 5), (47, 5), (53, 13), (48, 17), (14, 17), (10, 13)], wh[5])
    draw_snow_pillow(c, 25, 10.0, 11.5, 4.0)
    draw_snow_pillow(c, 42, 11.5, 8.5, 3.2)

    # Small hardy pine/juniper tuft poking from left rock shoulder
    for cx_f, cy_f, r_f, col_f in ((11, 14, 3.2, fo[1]), (10, 13, 2.3, fo[3]), (14, 15, 2.2, fo[2])):
        c.ellipse(cx_f, cy_f, r_f, r_f * 0.8, col_f)
    c.hline(9, 12, 11, wh[5])

    # Scattered bleached prey bones at front-left of den (x=10..21, y=36..42)
    c.line(11, 38, 17, 40, kn[4])
    c.px(11, 37, kn[5])
    c.px(10, 39, kn[5])
    c.px(18, 40, yl[5])
    c.px(17, 41, kn[4])
    # Curved rib bone fragment
    c.line(15, 36, 19, 36, kn[5])
    c.px(20, 37, kn[3])

    # Recessed wolf paw tracks trailing out toward front-right (x=33..49, y=38..42)
    for px_t, py_t in ((34, 39), (39, 41), (45, 39), (50, 41)):
        c.rect(px_t, py_t, px_t + 1, py_t + 1, cw[2])
        c.px(px_t - 1, py_t - 1, cw[3])
        c.px(px_t + 1, py_t - 1, cw[3])
        c.px(px_t + 2, py_t, wh[6])

    c.outline_silhouette(st[0], 2, 3, 61, 45)
    c.shadow_ellipse(32, 43, 25.0, 2.5, ik[0])

    # Tiny icicles under den brow AFTER outline
    for ix, ilen in ((25, 3), (31, 4), (37, 3)):
        c.vline(ix, 24, 24 + ilen, gl[5])
        c.px(ix, 24, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w02-wld-owl (2x3 = 32x48, Class A)
# Frosted birch snag cradling a warm feather-and-twig snowy owl nest.
# ---------------------------------------------------------------------------
def make_wld_owl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    kn = R["kinari"]
    cr = R["cream"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow-covered buttressed birch root mound at foot (x=6..25, y=38..44)
    c.ellipse(16.0, 41.5, 9.5, 3.0, cw[4])
    c.ellipse(15.5, 41.0, 8.0, 2.2, wh[5])

    # Peeling white-barked silver birch snag trunk (x=12..19, y=17..42)
    for y in range(17, 43):
        flare = max(0, (y - 36) // 2)
        x0, x1 = 12 - flare, 19 + flare
        for x in range(x0, x1 + 1):
            if x <= x0 + 1:
                col = wh[5]
            elif x <= 16:
                col = kn[5]
            elif x <= 18:
                col = kn[3]
            else:
                col = kn[1]
            c.px(x, y, col)
    # Characteristic dark horizontal birch bark lenticel dashes & peeling curl
    for ly, lx0, lx1 in ((22, 13, 15), (26, 15, 18), (30, 12, 14), (34, 16, 19), (38, 13, 16)):
        c.hline(lx0, lx1, ly, dw[2])
    c.vline(15, 39, 42, dw[1])  # basal bark fissure

    # Forked upper birch branches cradling the nest (left x=5..13, right x=19..26, back stub)
    c.thick_line(13, 21, 6, 12, 1.6, kn[4])
    c.line(12, 20, 5, 12, wh[5])
    c.thick_line(18, 21, 25, 13, 1.6, kn[3])
    c.line(18, 20, 24, 12, kn[5])
    c.thick_line(15, 17, 17, 6, 1.4, kn[3])  # back broken birch snag spire
    draw_snow_pillow(c, 17, 5.5, 2.4, 1.3)

    # Woven twig-and-heather snowy owl cup nest (cx=15.5, cy=14.5, rx=8.5, ry=5.0)
    c.ellipse(15.5, 15.5, 8.5, 4.8, wd[2])
    c.ellipse(15.5, 14.5, 8.5, 4.2, ch[3])
    # Criss-cross interlaced birch twigs around outer nest bowl
    for ty in range(13, 19):
        for tx in range(8, 24):
            if c.get_alpha(tx, ty) == 255 and (tx * 3 + ty * 2) % 5 == 0:
                c.px(tx, ty, sw[4] if tx < 17 else wd[4])
            elif c.get_alpha(tx, ty) == 255 and (tx - ty) % 4 == 0:
                c.px(tx, ty, dw[2])

    # 3/4 top nest hollow lined with soft white-and-barred snowy owl down feathers
    c.ellipse(15.5, 13.0, 6.8, 2.8, cr[3])
    c.ellipse(15.5, 13.2, 5.6, 2.1, wh[5])
    # Flecked snowy owl feathers & two warm ivory eggs nestled inside
    c.px(11, 13, kn[2])
    c.px(19, 13, kn[2])
    c.ellipse(14.2, 13.2, 1.6, 1.2, yl[5])
    c.px(14, 13, wh[6])
    c.ellipse(17.2, 13.4, 1.5, 1.2, yl[4])
    c.px(17, 13, yl[5])

    # Frost & snow tufts on nest rim & branch stubs
    c.hline(8, 12, 11, wh[6])
    c.hline(20, 23, 11, cw[4])

    c.outline_silhouette(dw[0], 3, 3, 28, 46)
    c.shadow_ellipse(16, 44, 10.0, 2.0, ik[0])

    # Tiny frost rime icicle under left branch AFTER outline
    c.vline(8, 16, 18, gl[5])
    c.px(8, 16, wh[6])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w02-wld-ant (2x2 = 32x32, Class B)
# Shed weathered ivory reindeer antlers resting partially buried in fresh snow.
# ---------------------------------------------------------------------------
def make_wld_ant() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    kn = R["kinari"]
    yl = R["yellow"]
    sw = R["straw"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Fresh snowdrift mound partially burying antler bases (x=4..27, y=17..28)
    c.ellipse(16.0, 23.0, 11.5, 4.8, cw[3])
    c.ellipse(15.5, 22.2, 10.8, 4.2, cw[4])
    c.ellipse(14.5, 21.5, 9.2, 3.4, wh[5])
    c.ellipse(12.5, 20.8, 5.5, 2.0, wh[6])

    # Cool blue-grey cast shadow of antlers across snowdrift surface
    c.line(11, 22, 15, 24, cw[2])
    c.line(18, 22, 23, 24, cw[2])

    # Left shed palmate reindeer antler sweeping up-left from snow (base (13,22) -> crown (6,7))
    c.thick_line(13, 22, 8, 14, 1.2, sw[3])
    c.thick_line(8, 14, 7, 8, 1.2, yl[4])
    c.line(13, 21, 8, 13, yl[5])
    # Forward brow tine
    c.line(11, 18, 15, 15, yl[4])
    c.px(15, 14, yl[5])
    # Upper palmate fan tines (3 ivory points)
    c.poly([(5, 9), (9, 10), (8, 13), (6, 12)], yl[4])
    for tx, ty in ((4, 6), (7, 4), (10, 6)):
        c.line(7, 9, tx, ty, yl[5])
        c.px(tx, ty, wh[6])

    # Right shed palmate reindeer antler sweeping up-right (base (18,23) -> crown (25,8))
    c.thick_line(18, 23, 23, 15, 1.2, sw[2])
    c.thick_line(23, 15, 24, 9, 1.2, yl[3])
    c.line(18, 22, 23, 14, yl[4])
    # Inner bez tine crossing toward center
    c.line(20, 18, 16, 14, yl[4])
    c.px(16, 13, yl[5])
    # Upper right palmate crown points
    c.poly([(22, 11), (26, 10), (25, 13), (23, 13)], yl[3])
    for tx, ty in ((21, 6), (24, 5), (27, 7)):
        c.line(24, 10, tx, ty, yl[4])
        c.px(tx, ty, yl[5])

    # Overlapping snow puff burying the lower beam bases cleanly
    c.ellipse(15.5, 23.2, 5.5, 2.0, wh[5])
    c.hline(12, 18, 22, wh[6])

    c.outline_silhouette(dw[0], 2, 2, 29, 30)
    c.shadow_ellipse(16, 28, 11.5, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w02-wld-fox (3x2 = 48x32, Class B)
# Cozy hollowed snowbank burrow entrance edged with tiny fox tracks and dry grass.
# ---------------------------------------------------------------------------
def make_wld_fox() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    sl = R["soil"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Golden dry winter grass & sedge blades poking behind & beside snowbank (y=4..16)
    grass_tufts = [
        (11, 14, 8, 6),
        (12, 14, 11, 5),
        (13, 14, 15, 7),
        (34, 14, 32, 6),
        (35, 14, 36, 5),
        (36, 15, 39, 8),
    ]
    for x0, y0, x1, y1 in grass_tufts:
        c.line(x0, y0, x1, y1, ch[5])
        c.px(x1, y1, yl[4])

    # Sculpted 3/4 rounded snowbank mound (x=5..42, y=7..27)
    c.ellipse(23.5, 19.5, 18.5, 8.0, cw[3])
    c.ellipse(23.5, 17.5, 17.5, 8.2, cw[4])
    c.ellipse(23.0, 15.5, 16.0, 7.5, wh[5])
    c.ellipse(20.5, 12.8, 11.5, 4.8, wh[6])

    # Arched recessed burrow entrance mouth (x=18..29, y=15..25)
    # Cool blue recessed snow arch hood
    c.ellipse(23.5, 20.0, 6.5, 5.2, cw[2])
    # Dark cozy hollow interior + warm dry-grass & earth floor
    c.poly([(18, 24), (19, 18), (23.5, 16), (28, 18), (29, 24)], ik[0])
    c.ellipse(23.5, 24.0, 5.5, 1.8, sl[2])
    # Bits of dry golden grass bedding tucked inside burrow lip
    c.hline(19, 22, 24, ch[5])
    c.px(21, 23, yl[4])
    c.px(26, 24, sw[4])

    # Snow apron fan in front of burrow + trail of tiny Arctic fox paw prints
    c.ellipse(26.5, 25.8, 12.0, 2.5, wh[5])
    for fx, fy in ((24, 25), (28, 26), (32, 25), (36, 26), (39, 24)):
        c.px(fx, fy, cw[2])
        c.px(fx + 1, fy, cw[3])
        c.px(fx + 1, fy + 1, wh[6])

    c.outline_silhouette(dw[0], 3, 3, 44, 29)
    c.shadow_ellipse(24, 28, 18.5, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w02-wld-bvr (4x2 = 64x32, Class B)
# Tangled snow-capped beaver lodge and chewed birch dam across icy stream.
# ---------------------------------------------------------------------------
def make_wld_bvr() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kn = R["kinari"]
    sl = R["soil"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Upper/north frozen stream pond water held back behind dam (x=28..59, y=7..14)
    c.poly([(28, 9), (57, 8), (60, 14), (27, 15)], gl[3])
    c.poly([(30, 9), (55, 9), (58, 13), (29, 14)], tl[4])
    c.hline(34, 52, 10, gl[6])

    # Lower frozen trickle below dam (x=33..58, y=24..28)
    c.ellipse(45.5, 26.0, 12.5, 2.4, gl[2])
    c.hline(37, 53, 26, gl[5])

    # Chewed-birch & mud beaver dam spanning right half (x=29..60, y=11..25)
    c.poly([(29, 13), (59, 12), (60, 24), (30, 25)], sl[2])
    # Interlaced pale birch & dark alder sticks with pointed gnawed yellow wood-chip tips!
    sticks = [
        (30, 14, 44, 17, kn[4], True),
        (41, 13, 57, 16, wd[4], True),
        (32, 18, 49, 15, kn[5], False),
        (45, 19, 59, 15, cd[4], True),
        (31, 21, 46, 23, wd[3], True),
        (43, 22, 58, 21, kn[4], True),
        (35, 16, 42, 24, wd[4], False),
        (49, 14, 55, 23, kn[3], True),
    ]
    for x0, y0, x1, y1, scol, gnawed in sticks:
        c.thick_line(x0, y0, x1, y1, 0.9, scol)
        if gnawed:
            c.px(x1, y1, yl[4])
            c.px(x1 - 1, y1, yl[5])

    # Domed mud-and-branch beaver lodge mound on left (x=5..33, y=5..27)
    c.ellipse(19.0, 19.0, 13.8, 8.2, sl[1])
    c.ellipse(19.0, 17.5, 13.0, 8.5, sl[2])
    # Radial woven sticks over lodge dome
    lodge_sticks = [
        (8, 22, 18, 12, wd[4]),
        (11, 25, 21, 13, kn[4]),
        (16, 26, 22, 14, cd[4]),
        (22, 25, 20, 13, wd[3]),
        (27, 24, 21, 12, kn[3]),
        (30, 21, 23, 13, wd[2]),
        (9, 18, 27, 19, cd[5]),
    ]
    for x0, y0, x1, y1, scol in lodge_sticks:
        c.line(x0, y0, x1, y1, scol)

    # Thick 3/4 snow cap blanketing lodge dome & dam crest
    draw_snow_pillow(c, 18.5, 10.5, 10.0, 4.2)
    # Warm air-vent opening at lodge crown
    c.rect(18, 8, 20, 9, sl[1])
    c.px(19, 6, cw[5])
    # Snow tufts along beaver dam crest
    draw_snow_pillow(c, 39.0, 13.0, 5.5, 1.8)
    draw_snow_pillow(c, 52.0, 12.8, 5.0, 1.7)

    c.outline_silhouette(dw[0], 2, 3, 62, 29)
    c.shadow_ellipse(20, 28, 14.5, 2.0, ik[0])

    # Frozen trickle icicles hanging down dam face AFTER outline
    for ix, ilen in ((38, 4), (45, 5), (52, 4)):
        c.vline(ix, 20, 20 + ilen, gl[5])
        c.px(ix, 20, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w02-wld-brr (4x3 = 64x48, Class A)
# Deep dark alpine bear hibernation cave framed by icicles and pine roots.
# ---------------------------------------------------------------------------
def make_wld_brr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    st = R["stone"]
    pv = R["pavement"]
    ch = R["cha"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Massive alpine cliff-and-boulder cave body (x=4..59, y=10..42)
    c.poly([(9, 11), (54, 11), (60, 26), (57, 41), (6, 41), (4, 26)], pv[1])
    # Faceted boulder cheeks left & right
    c.poly([(5, 24), (18, 14), (19, 40), (7, 40)], st[3])
    c.poly([(7, 25), (15, 17), (15, 34), (8, 34)], st[4])
    c.poly([(44, 14), (58, 24), (56, 40), (44, 40)], pv[2])
    c.poly([(16, 13), (47, 13), (45, 22), (18, 22)], st[2])

    # Deep cavernous bear hibernation mouth (x=17..45, y=19..41)
    c.poly([(17, 40), (19, 24), (26, 19), (37, 19), (44, 24), (45, 40)], ik[0])
    # Dry autumn bracken & pine-needle bedding glimpsed at inner threshold
    c.ellipse(31.0, 39.5, 12.0, 2.2, dw[2])
    for bx in range(22, 41, 3):
        c.px(bx, 39, ch[4])
        c.px(bx + 1, 40, ch[3])

    # Class A thick 3/4 snow-packed earth & pine-root crown (x=7..56, y=4..17)
    c.poly([(12, 5), (51, 5), (56, 12), (52, 17), (11, 17), (7, 12)], cw[3])
    c.poly([(13, 4), (50, 4), (54, 11), (50, 15), (13, 15), (9, 11)], wh[5])
    draw_snow_pillow(c, 27, 9.0, 13.0, 3.8)
    draw_snow_pillow(c, 45, 10.0, 8.5, 3.0)

    # Gnarled twisted pine roots gripping the cave brow & flanking rock
    roots = [
        ((15, 13), (12, 22), (9, 31)),
        ((21, 14), (18, 21), (16, 28)),
        ((43, 14), (46, 21), (48, 30)),
        ((49, 13), (52, 20), (54, 27)),
    ]
    for p0, p1, p2 in roots:
        c.thick_line(p0[0], p0[1], p1[0], p1[1], 1.1, wd[3])
        c.line(p1[0], p1[1], p2[0], p2[1], dw[3])
        c.px(p0[0], p0[1], wd[5])

    # Evergreen spruce bough clusters on upper-right & upper-left of cave brow
    for cx_f, cy_f in ((13, 10), (49, 9)):
        c.ellipse(cx_f, cy_f, 4.5, 2.8, fo[1])
        c.ellipse(cx_f - 0.8, cy_f - 0.5, 3.2, 2.0, fo[3])
        c.hline(cx_f - 2, cx_f + 2, cy_f - 2, wh[5])

    # Snow drifts flanking cave entrance base
    draw_snow_pillow(c, 13, 39.5, 6.5, 2.2)
    draw_snow_pillow(c, 50, 39.5, 6.5, 2.2)

    c.outline_silhouette(st[0], 2, 2, 61, 45)
    c.shadow_ellipse(32, 43, 26.5, 2.5, ik[0])

    # Glistening cyan icicle fangs hanging across bear cave brow AFTER outline
    for ix, iy0, ilen in ((22, 21, 5), (26, 19, 7), (31, 19, 4), (35, 19, 8), (40, 21, 5)):
        c.vline(ix, iy0, iy0 + ilen, gl[5])
        c.px(ix, iy0, wh[6])
        c.px(ix, iy0 + ilen, gl[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w02-wld-skl (2x2 = 32x32, Class B)
# Frost-crusted bleached elk skull resting beside frozen heather.
# ---------------------------------------------------------------------------
def make_wld_skl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    kn = R["kinari"]
    cr = R["cream"]
    yl = R["yellow"]
    mp = R["maple"]
    pk = R["pink"]
    ms = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Snow-dusted tundra ground cushion (x=4..27, y=16..28)
    c.ellipse(16.0, 22.5, 11.5, 4.8, cw[4])
    c.ellipse(15.5, 21.8, 10.0, 4.0, wh[5])

    # Frozen Arctic heather & moss shrub cluster at upper-right (x=17..28, y=7..19)
    c.ellipse(22.5, 14.0, 5.2, 4.2, ms[1])
    c.ellipse(22.0, 13.2, 4.4, 3.4, mp[2])
    for hx, hy, hcol in ((20, 11, pk[3]), (23, 10, mp[4]), (25, 12, pk[4]), (21, 14, ms[3]), (24, 15, mp[3])):
        c.rect(hx, hy, hx + 1, hy + 1, hcol)
    # Rime frost tips on heather
    c.px(21, 9, wh[6])
    c.px(24, 10, cw[5])
    c.px(26, 12, wh[5])

    # Broken antler pedicle stubs rising from skull crown
    c.thick_line(14, 11, 11, 6, 1.1, yl[3])
    c.line(11, 6, 8, 5, yl[4])
    c.thick_line(18, 11, 21, 7, 1.1, yl[2])

    # 3/4 Bleached elk cranium angled toward front-left (x=6..21, y=10..25)
    # Upper braincase & broad forehead dome
    c.ellipse(15.5, 14.5, 5.2, 3.8, kn[4])
    c.ellipse(15.0, 13.8, 4.2, 2.8, cr[6])
    # Tapered nasal bridge & premaxilla snout pointing to (7, 23)
    c.poly([(11, 14), (18, 17), (12, 24), (7, 23), (8, 19)], kn[4])
    c.poly([(11, 14), (15, 16), (10, 22), (8, 21)], wh[5])
    # Cheekbone zygomatic arch & upper molars along lower right edge
    c.line(13, 23, 19, 18, kn[2])
    for tx in (12, 14, 16):
        c.px(tx, 23 - (tx - 12) // 2, yl[4])

    # Dark hollow eye orbit & nasal aperture
    c.ellipse(15.5, 16.5, 1.8, 1.5, ik[0])
    c.px(11, 15, ik[1])  # left orbit rim peek
    c.line(9, 21, 11, 19, ik[1])  # nasal slit
    c.line(13, 13, 11, 18, kn[3])  # cranial suture

    c.outline_silhouette(dw[0], 2, 3, 29, 29)
    c.shadow_ellipse(16, 28, 11.5, 2.0, ik[0])

    # Frost crystal glints on cranium brow AFTER outline
    c.px(14, 12, wh[6])
    c.px(17, 13, gl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w02-wld-trp (2x2 = 32x32, Class B)
# Wooden marker stake and iron jaw trap half-hidden in snowdrift.
# ---------------------------------------------------------------------------
def make_wld_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    mt = R["steel"]
    kr = R["kuro"]
    rd = R["red"]
    br = R["brick"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Hollowed snowdrift bed on right & snow base around stake (x=4..28, y=15..28)
    c.ellipse(17.5, 22.0, 11.0, 5.2, cw[3])
    c.ellipse(17.5, 21.2, 10.0, 4.4, cw[4])
    c.ellipse(17.0, 20.5, 8.5, 3.6, wh[5])

    # Angled wooden hunter's marker stake on left (x=6..10, y=5..24)
    c.poly([(6, 6), (9, 6), (10, 23), (7, 23)], wd[3])
    c.vline(6, 6, 22, cd[5])
    c.vline(9, 7, 23, dw[2])
    draw_snow_pillow(c, 7.5, 5.5, 2.4, 1.3)
    # Vivid red cloth marker ribbon tied near top of stake
    c.rect(6, 9, 9, 11, rd[3])
    c.hline(6, 8, 9, rd[4])
    c.line(10, 10, 13, 12, rd[3])
    c.line(10, 11, 12, 13, rd[4])

    # Iron anchor chain linking stake base (9,22) to jaw trap (14,22)
    for cx_ch in range(10, 15):
        c.px(cx_ch, 22 + (cx_ch % 2), mt[2] if cx_ch % 2 == 0 else mt[4])

    # Open circular forged-iron toothed jaw trap half-sunk in snow (cx=19.5, cy=21.0)
    c.ellipse(19.5, 21.0, 5.8, 3.4, kr[2])
    c.ellipse(19.5, 21.0, 4.2, 2.2, cw[3])
    # Compressed V-spring lever sticking out right (x=24..27, y=19..22)
    c.poly([(24, 20), (27, 18), (28, 20), (24, 22)], mt[2])
    c.px(26, 19, mt[5])
    # Serrated steel trap teeth around upper & lower jaws
    for tx in (15, 17, 19, 21, 23):
        c.px(tx, 18, mt[5])
        c.px(tx, 23, mt[4])
    # Central iron trigger pan & frozen red meat bait scrap
    c.ellipse(19.5, 21.0, 2.2, 1.3, mt[3])
    c.rect(19, 20, 20, 21, br[3])
    c.px(19, 20, rd[4])

    # Overhanging powder snow drift partially camouflaging front-right rim of trap
    c.ellipse(22.5, 24.5, 5.0, 1.8, wh[5])
    c.hline(19, 25, 24, wh[6])

    c.outline_silhouette(kr[0], 3, 3, 29, 29)
    c.shadow_ellipse(17, 28, 11.5, 2.0, ik[0])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w02-wld-fdr (2x3 = 32x48, Class A)
# Rustic forest timber post topped with salt block and bundled winter hay.
# ---------------------------------------------------------------------------
def make_wld_fdr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    pk = R["pink"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    ik = R["ink"]

    # Trampled snow pad at base with scattered hay wisps (x=5..26, y=38..44)
    c.ellipse(16.0, 41.5, 10.5, 3.0, cw[4])
    c.ellipse(15.5, 41.0, 8.8, 2.2, wh[5])
    c.px(11, 41, yl[3])
    c.px(19, 42, ch[5])

    # Twin rustic spruce support posts (x=8..10 and x=21..23, y=14..42) + lower crossbar
    for px0 in (8, 21):
        c.rect(px0, 14, px0 + 2, 42, wd[3])
        c.vline(px0, 14, 42, cd[5])
        c.vline(px0 + 2, 14, 42, dw[2])
    c.rect(8, 34, 23, 35, wd[3])
    c.hline(8, 23, 34, wd[5])

    # Side peg shelf holding a crystalline pink-white mineral salt block (x=18..25, y=29..34)
    c.rect(19, 29, 24, 33, pk[3])
    c.rect(19, 29, 24, 30, pk[5])
    c.vline(19, 29, 33, wh[5])
    c.vline(24, 30, 33, pk[2])

    # Bundled golden winter hay & clover mound packed inside V-slat manger (x=7..24, y=15..28)
    c.ellipse(15.5, 21.5, 8.0, 5.5, ch[5])
    c.ellipse(15.5, 20.0, 7.5, 4.5, yl[3])
    for hy in range(17, 27, 2):
        for hx in range(9, 23, 3):
            c.line(hx, hy, hx + 2, hy - 1, yl[4] if (hx + hy) % 2 == 0 else ch[6])
    # Wooden V-slat manger bars in front of hay
    c.hline(7, 24, 17, cd[5])
    c.hline(8, 23, 27, wd[3])
    for sx_bar, tx_bar in ((8, 10), (12, 13), (16, 16), (20, 19), (23, 21)):
        c.line(sx_bar, 17, tx_bar, 27, wd[4])

    # Class A pitched timber shingle rooflet covered in thick 3/4 snow cushion (x=4..27, y=5..16)
    c.poly([(15, 5), (27, 12), (27, 15), (4, 15), (4, 12)], wd[2])
    c.hline(5, 26, 14, cd[4])
    # Thick overhanging snow roof cap (3/4 top slope visible)
    c.poly([(13, 5), (18, 5), (27, 11), (26, 13), (5, 13), (4, 11)], cw[4])
    c.poly([(13, 5), (17, 5), (25, 10), (24, 12), (7, 12), (6, 10)], wh[5])
    c.poly([(12, 6), (16, 6), (15, 11), (7, 11)], wh[6])

    c.outline_silhouette(dw[0], 2, 3, 29, 45)
    c.shadow_ellipse(16, 44, 11.0, 2.0, ik[0])

    # Tiny eave icicles AFTER outline
    c.vline(7, 14, 16, gl[5])
    c.px(7, 14, wh[6])
    c.vline(24, 14, 17, gl[5])
    c.px(24, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w02-wld-clw (2x4 = 32x64, Class A)
# Scarred dark spruce trunk marked with deep claw gouges and snow cap.
# ---------------------------------------------------------------------------
def make_wld_clw() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    fo = R["foliage"]
    wh = R["white"]
    cw = R["coolwhite"]
    ik = R["ink"]

    # Snow-drifted root flare mound at foot (x=4..27, y=51..60)
    c.ellipse(16.0, 56.5, 11.5, 3.5, cw[4])
    c.ellipse(15.5, 55.8, 9.8, 2.6, wh[5])

    # Buttressed dark spruce trunk body (x=9..22, y=10..57)
    for y in range(10, 58):
        flare = max(0, (y - 47) // 2)
        x0, x1 = 10 - flare, 21 + flare
        for x in range(x0, x1 + 1):
            if x <= x0 + 1:
                col = wd[3]
            elif x <= 14:
                col = dw[4]
            elif x <= 18:
                col = dw[3]
            else:
                col = dw[1]
            # Rough scaly spruce bark texture
            if (x * 3 + y) % 7 == 0 and x0 + 1 < x < x1:
                col = dw[2]
            c.px(x, y, col)

    # Surviving snow-laden spruce bough cluster on upper-left (x=4..13, y=17..26)
    c.ellipse(8.5, 22.5, 4.8, 3.2, fo[1])
    c.ellipse(8.0, 21.5, 3.8, 2.4, fo[3])
    draw_snow_pillow(c, 8.2, 19.5, 4.2, 1.8)
    # Broken stub branch on upper-right
    c.poly([(21, 22), (26, 19), (26, 21), (21, 25)], dw[2])
    c.hline(22, 25, 19, wh[5])

    # Jagged broken snag crown & thick Class A 3/4 snow pillow cap (x=9..22, y=6..14)
    c.poly([(10, 12), (13, 8), (16, 11), (19, 7), (21, 12)], ch[5])
    draw_snow_pillow(c, 15.5, 8.5, 6.2, 3.0)

    # Four dramatic diagonal bear claw gouges torn into mid-trunk sapwood (y=28..45)
    claw_marks = [
        (11, 29, 18, 34),
        (11, 33, 19, 38),
        (11, 37, 19, 42),
        (12, 41, 18, 45),
    ]
    for x0, y0, x1, y1 in claw_marks:
        c.line(x0, y0 - 1, x1, y1 - 1, dw[0])  # deep upper bark shadow undercut
        c.line(x0, y0, x1, y1, yl[4])  # raw exposed pale spruce sapwood
        c.line(x0 + 1, y0 + 1, x1 - 1, y1 + 1, ch[6])
    # Frozen golden-amber spruce resin droplets bleeding from claw scars
    c.px(14, 33, og[4])
    c.px(17, 40, og[5])
    c.px(13, 43, og[3])

    # Fresh snow tufts resting on root knuckles
    draw_snow_pillow(c, 10.5, 55.0, 3.5, 1.5)
    draw_snow_pillow(c, 21.0, 55.5, 3.5, 1.5)

    c.outline_silhouette(dw[0], 2, 4, 29, 61)
    c.shadow_ellipse(16, 59, 11.5, 2.2, ik[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-wld-den", 4, 3, "Class A", make_wld_den),
    ("sn-w02-wld-owl", 2, 3, "Class A", make_wld_owl),
    ("sn-w02-wld-ant", 2, 2, "Class B", make_wld_ant),
    ("sn-w02-wld-fox", 3, 2, "Class B", make_wld_fox),
    ("sn-w02-wld-bvr", 4, 2, "Class B", make_wld_bvr),
    ("sn-w02-wld-brr", 4, 3, "Class A", make_wld_brr),
    ("sn-w02-wld-skl", 2, 2, "Class B", make_wld_skl),
    ("sn-w02-wld-trp", 2, 2, "Class B", make_wld_trp),
    ("sn-w02-wld-fdr", 2, 3, "Class A", make_wld_fdr),
    ("sn-w02-wld-clw", 2, 4, "Class A", make_wld_clw),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 456
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 24, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b08 Wild Wolf Den, Snowy Owl Nest & Antlers (4x QA | snow-north.json)",
        fill=(231, 243, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 35, 50, 255),
            outline=(66, 86, 110, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 14
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 52, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 64, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 90, 116, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 90, 116, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 136, 166, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(112, 142, 174, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(231, 243, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(163, 184, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("sn02_b08", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
