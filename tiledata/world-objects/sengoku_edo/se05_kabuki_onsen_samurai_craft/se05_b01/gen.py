#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for SE05 batch se05_b01.

World: sengoku_edo
Collection: se05_kabuki_onsen_samurai_craft / Batch: se05_b01
Title: 에도 가부키 극장·노천 온천·목욕탕·화과자 노점 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (strictly locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down view, top-left daylight.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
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
    """Pixel-art canvas locked strictly to palette RGBA tuples."""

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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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


def fill_hinoki(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    tone: str = "cha",
    vertical: bool = False,
    bias: int = 0,
) -> None:
    ramp = R[tone]
    n = len(ramp)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fx = (x - x0) / max(1, x1 - x0)
            fy = (y - y0) / max(1, y1 - y0)
            idx = int(round((n - 2) - (0.55 * fx + 0.8 * fy) * 1.5)) + bias
            if vertical:
                if (x - x0) > 0 and (x - x0) % 3 == 0:
                    idx -= 1
            else:
                if (y - y0) > 0 and (y - y0) % 3 == 0:
                    idx -= 1
            idx = max(1, min(n - 1, idx))
            c.px(x, y, ramp[idx])


# ---------------------------------------------------------------------------
# 1. se-w05-kab-cur (4x3 = 64x48, Class C, hang: true)
# Iconic Edo Kabuki theater pleated stage curtain (Joshikimaku) in emerald, persimmon-orange, & charcoal stripes
# Wall/proscenium hanging curtain (hang: true): overhead lacquered beam + hanging rings, NO floor plinth!
# ---------------------------------------------------------------------------
def make_kab_cur() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    fl = R["foliage"]
    gr = R["green"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    dw = R["darkwood"]
    cd = R["cedar"]

    # Overhead Lacquered Hinoki & Kuro Theater Curtain Track Beam with Brass End Caps (x=2..61, y=2..5)
    c.rect(2, 2, 61, 3, cd[5])
    c.rect(2, 4, 61, 5, dw[3])
    c.rect(2, 2, 4, 5, og[4])   # left gilded brass bracket cap
    c.rect(59, 2, 61, 5, og[4])
    c.px(3, 2, yl[5])
    c.px(60, 2, yl[5])

    # White silk hanging loops / brass rings connecting curtain header to beam (y=5..7)
    for rx in range(5, 60, 4):
        c.vline(rx, 5, 7, wh[5])
        c.px(rx + 1, 6, yl[4])

    # Classic Edo Kabuki Joshikimaku Vertical Stripes:
    # Repeating triad of Charcoal-Black (kuro), Emerald-Green (moegi), Persimmon-Orange (kaki-iro)
    # 14 vertical panels across x=4..59 (4px each), each sculpted with a crisp 3D cloth pleat fold!
    stripe_types = ["kuro", "green", "orange"]
    for x in range(4, 60):
        panel_idx = (x - 4) // 4
        fold_pos = (x - 4) % 4  # 0=lit ridge, 1=mid-lit, 2=mid-shade, 3=deep pleat crease
        kind = stripe_types[panel_idx % 3]
        # Undulating scalloped bottom hem per pleat!
        y_bot = 43 if fold_pos in (0, 1) else 44

        for y in range(7, y_bot + 1):
            # Subtle fabric drape darkening toward bottom hem
            low_bias = -1 if y > 37 else 0
            if kind == "kuro":
                table = [kr[4], kr[3], kr[2], kr[1]]
            elif kind == "green":
                table = [gr[4], fl[4], fl[3], fl[1]]
            else:
                table = [og[4], og[3], og[2], og[1]]
            t_idx = min(3, max(0, fold_pos - low_bias if low_bias == 0 else min(3, fold_pos + 1)))
            col = table[t_idx]
            # Gold brocade header trim band at y=8..9 and bottom hem border at y=y_bot-1
            if y == 8:
                col = yl[5] if fold_pos <= 1 else og[3]
            elif y == y_bot - 1:
                col = yl[4] if fold_pos <= 1 else og[2]
            c.px(x, y, col)

    # White dyed Edo Kabuki Theater Mon (circle crest) centered in upper curtain band (cx=31.5, cy=17.5)
    c.ellipse(31.5, 17.5, 4.2, 4.2, wh[6])
    c.ellipse(31.5, 17.5, 2.8, 2.8, kr[1])
    # stylized white Kabuki fan/gingko crest inside ring
    c.hline(30, 33, 17, wh[6])
    c.vline(31, 16, 19, wh[6])
    c.px(32, 16, wh[5])

    # Braided crimson-and-gold pull-cord tassel hanging on right edge (x=58..60, y=8..33)
    c.vline(59, 8, 28, yl[5])
    c.rect(58, 28, 60, 32, R["maple"][4])
    c.hline(58, 60, 28, yl[5])

    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 2. se-w05-kab-lnt (3x3 = 48x48, Class B)
# Timber Edo theater marquee rack hung with a glowing row of plump crimson-and-white paper chochin lanterns
# Warm lantern inner glow painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_kab_lnt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    kw = R["kawara"]
    kr = R["kuro"]
    st = R["stone"]
    rd = R["red"]
    mp = R["maple"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]

    # Carved granite pillar plinth stones & vertical dark-timber marquee posts (y=10..44)
    for px0 in (5, 40):
        c.rect(px0 - 1, 40, px0 + 3, 44, st[3])
        c.hline(px0 - 1, px0 + 3, 40, st[5])
        c.rect(px0, 11, px0 + 2, 40, dw[3])
        c.vline(px0, 11, 40, wd[4])

    # Lower horizontal wooden tie-rail & theater playbill wooden *maneki* plaques at bottom (y=34..39)
    c.rect(7, 36, 40, 38, dw[3])
    c.hline(7, 40, 36, wd[4])
    for bx in (10, 18, 26, 34):
        c.rect(bx, 33, bx + 4, 39, cd[6])
        c.frame(bx, 33, bx + 4, 39, dw[2])
        c.vline(bx + 2, 34, 37, kr[1])  # vertical sumi calligraphy title

    # 3/4 Ibushi-Kawara Tiled Mini Eave Roof crowning the Theater Lantern Rack (x=2..45, y=3..12)
    c.poly([(6, 3), (41, 3), (45, 10), (2, 10)], kw[2])
    # Fluted kawara roof tile ribs & sunlit left ridge
    for tx in range(4, 44, 3):
        c.line(tx, 4, tx - (1 if tx < 24 else -1), 10, kw[4] if tx < 28 else kw[3])
    c.hline(6, 41, 3, kw[6])
    # Round *gatou* tile end-caps along front eave + cedar lintel beam below eave
    for ex in range(3, 45, 3):
        c.px(ex, 10, kw[6])
    c.rect(4, 11, 43, 13, wd[3])
    c.hline(4, 43, 11, cd[5])

    # Three Plump Edo Theater Chochin Paper Lanterns suspended under eave! (cx = 13, 24, 35; y=14..30)
    lantern_xs = [13, 24, 35]
    for lcx in lantern_xs:
        # Hanging hook + top & bottom black lacquered wooden collars
        c.px(lcx, 13, kr[3])
        c.hline(lcx - 2, lcx + 2, 14, kr[1])
        c.hline(lcx - 2, lcx + 2, 28, kr[1])
        c.px(lcx, 29, og[4])  # bottom gold tassel
        # Plump ribbed oval paper lantern body (crimson top/bottom shoulders, warm cream belly)
        for y in range(15, 28):
            dy = (y - 21.0) / 6.5
            rx = int(round(math.sqrt(max(0.0, 1.0 - dy * dy)) * 4.4))
            for x in range(lcx - rx, lcx + rx + 1):
                is_crimson_band = (y <= 17) or (y >= 25)
                is_rib = (y % 3 == 0)
                if is_crimson_band:
                    lcol = mp[3] if is_rib else (rd[4] if x <= lcx else mp[4])
                else:
                    lcol = og[3] if is_rib else (wh[6] if x <= lcx else yl[4])
                c.px(x, y, lcol)
        # Bold black Kabuki crest / sumi kanji stroke painted on front of lantern belly
        c.vline(lcx, 19, 23, kr[1])
        c.hline(lcx - 1, lcx + 1, 20, kr[1])
        c.px(lcx - 1, 23, kr[2])
        c.px(lcx + 1, 23, kr[2])

    c.shadow_under(4, 43, 44, 46, st[1])
    c.outline_silhouette(kr[0])

    # AFTER outline_silhouette: Radiant warm candle glow inside chochin lanterns & eave light spill!
    for lcx in lantern_xs:
        c.px(lcx - 2, 21, yl[5])
        c.px(lcx + 2, 21, og[5])
        c.px(lcx - 1, 18, og[5])
        c.px(lcx + 1, 24, og[5])
        c.px(lcx, 12, og[4])  # warm upward glow reflected on cedar lintel!

    return c


# ---------------------------------------------------------------------------
# 3. se-w05-kab-drm (2x2 = 32x32, Class B)
# Lacquered crimson-and-gold Japanese taiko festival drum mounted on carved wood stand with drumsticks
# ---------------------------------------------------------------------------
def make_kab_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    wh = R["white"]
    kr = R["kuro"]
    st = R["stone"]

    # Ornate Carved Dark-Wood & Gold X-Cradle Taiko Stand (*Dai*) (x=5..26, y=16..29)
    # Rear stand frame legs
    c.rect(7, 20, 9, 27, dw[2])
    c.rect(22, 20, 24, 27, dw[2])
    # Front carved splayed stand legs with gold lacquer scroll accents
    c.poly([(5, 28), (8, 28), (12, 18), (9, 18)], dw[4])
    c.poly([(26, 28), (23, 28), (19, 18), (22, 18)], dw[3])
    c.rect(8, 24, 23, 26, wd[3])
    c.hline(8, 23, 24, og[4])  # gold lacquer trim bar
    c.px(6, 27, yl[4])
    c.px(25, 27, yl[4])

    # 3/4 Bulging Crimson-Lacquered Keyaki-Wood Taiko Barrel Body receding back-left (y=5..22)
    for d in range(8, 0, -1):
        cx_d = 17.5 - d * 0.65
        cy_d = 14.5 - d * 0.45
        swell = 1.0 + 0.12 * math.sin((d / 8.0) * math.pi)
        c.ellipse(cx_d, cy_d, 6.8 * swell, 7.2 * swell, mp[3] if d < 5 else mp[4])
    # Sunlit crimson-lacquer gleam & forged iron carrying ring (*kan*) on upper-left drum belly!
    c.hline(10, 15, 7, rd[4])
    c.hline(9, 14, 8, rd[5])
    c.frame(10, 11, 12, 13, kr[2])
    c.px(11, 11, og[5])  # gold ring mount boss

    # Stretched Cream Cowhide Front Drumhead (*Kawa*) angled in 3/4 view (cx=18.0, cy=15.0, rx=6.6, ry=7.2)
    cx_h, cy_h = 18.0, 15.0
    c.ellipse(cx_h, cy_h, 6.8, 7.3, cr[3])
    c.ellipse(cx_h, cy_h, 5.8, 6.3, cr[6])
    c.ellipse(cx_h - 0.4, cy_h - 0.4, 4.8, 5.2, wh[6])
    # Double ring of black/brass *byou* tack studs around drumhead perimeter
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        tx = int(round(cx_h + math.cos(rad) * 6.0))
        ty = int(round(cy_h + math.sin(rad) * 6.5))
        c.px(tx, ty, kr[1] if deg % 60 == 0 else yl[4])

    # Classic Black & Gold *Mitsudomoe* Swirl Crest painted in drumhead center!
    c.px(18, 13, kr[1])
    c.px(19, 13, kr[2])
    c.px(16, 16, kr[1])
    c.px(17, 17, kr[2])
    c.px(20, 16, kr[1])
    c.px(19, 15, og[4])

    # Pair of Smooth Hinoki Wooden *Bachi* Drumsticks resting across front stand ledge (x=9..21, y=25..28)
    c.line(9, 27, 18, 25, ch[7])
    c.line(11, 28, 20, 26, ch[6])

    c.shadow_under(5, 26, 28, 30, st[1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 4. se-w05-ons-tub (4x3 = 64x48, Class C)
# Aromatic hinoki-cypress outdoor hot-spring bath tub brimming with steaming sky-blue mineral water & pail
# ---------------------------------------------------------------------------
def make_ons_tub() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    st = R["stone"]
    ms = R["moss"]

    # Wet dark flagstone apron plinth around outdoor rotenburo hinoki tub (x=4..59, y=38..45)
    c.rect(4, 39, 59, 44, st[2])
    c.hline(4, 59, 44, st[1])

    # Aromatic Golden Hinoki-Cypress Front Tub Wall with Box-Joint Corner Timbers (x=6..55, y=25..40)
    fill_hinoki(c, 6, 26, 55, 40, tone="cha", vertical=False, bias=0)
    # Crisp horizontal plank joinery seams & interlocking box-joint corner fingers
    for py in (30, 34, 38):
        c.hline(6, 55, py, wd[3])
        c.hline(7, 54, py + 1, ch[6])
    for cy_j in range(26, 40, 2):
        c.rect(6, cy_j, 8, cy_j, cd[6] if (cy_j // 2) % 2 == 0 else wd[3])
        c.rect(53, cy_j, 55, cy_j, cd[4] if (cy_j // 2) % 2 == 0 else dw[3])

    # Small Hinoki Wooden Stepping Bench (*Fumidai*) placed in front-center of tub! (x=23..38, y=36..44)
    fill_hinoki(c, 23, 37, 38, 39, tone="cedar", bias=1)
    c.rect(23, 40, 38, 43, wd[3])
    c.rect(26, 42, 35, 44, dw[2])  # gap under step bench

    # Wide 3/4 Rectangular Hinoki Coping Rim framing the Hot-Spring Bath Basin (x=5..56, y=9..26)
    fill_hinoki(c, 5, 9, 56, 26, tone="cedar", bias=1)
    c.frame(5, 9, 56, 26, wd[4])
    c.hline(5, 56, 9, ch[7])
    c.hline(5, 56, 26, wd[3])

    # Recessed Inner Hinoki Tub Wall visible along North & West inside rim (3/4 depth! y=12..15)
    c.rect(9, 12, 52, 14, ch[4])
    c.hline(9, 52, 12, dw[3])

    # Steaming Milky Sky-Blue Mineral Onsen Water filling basin (x=9..52, y=14..23)
    for y in range(14, 24):
        for x in range(9, 53):
            edge_dist = min(x - 9, 52 - x, y - 14, 23 - y)
            if y == 14:
                wcol = gl[3]  # north wall shadow in water
            elif edge_dist == 0:
                wcol = tl[4]
            elif (x * 3 + y * 7) % 11 == 0:
                wcol = gl[6]  # mineral shimmer
            elif (x + y * 2) % 5 == 0:
                wcol = tl[4]
            else:
                wcol = gl[5]
            c.px(x, y, wcol)
    # Gentle concentric mineral water ripples
    c.hline(17, 25, 18, cw[5])
    c.hline(34, 43, 20, cw[5])

    # Floating Round Hinoki Sake Tray with White Porcelain Tokkuri Flask & Cup on water! (x=16..23, y=16..20)
    c.ellipse(19.5, 18.5, 3.5, 1.8, ch[6])
    c.rect(19, 16, 20, 18, wh[6])  # tokkuri sake carafe
    c.px(19, 15, R["blue"][3])     # blue neck ring
    c.px(21, 18, wh[6])            # tiny ochoko sake cup

    # Small Coopered Hinoki Bath Pail & Folded White Towel perched on top-right tub rim! (x=47..54, y=6..12)
    c.rect(48, 8, 53, 11, ch[6])
    c.hline(48, 53, 9, dw[3])      # copper hoop
    c.ellipse(50.5, 7.8, 2.6, 1.0, ch[7])
    c.rect(42, 9, 46, 11, wh[6])   # folded white tenugui towel on rim
    c.hline(42, 46, 11, cw[3])

    # Mossy garden accent stone tucked at rear-left corner of tub (x=56..60, y=28..39)
    c.ellipse(58.0, 35.0, 3.0, 4.0, st[3])
    c.px(57, 32, st[5])
    c.px(58, 33, ms[3])

    # Rising Curls of Hot-Spring Steam (*Yuge*) drifting gently above the mineral water! (y=2..16)
    steam_wisps = [
        [(15, 14), (14, 12), (15, 10), (16, 8), (15, 6), (16, 4)],
        [(29, 15), (30, 13), (29, 11), (28, 9), (29, 7), (30, 5), (29, 3)],
        [(41, 14), (42, 12), (41, 10), (40, 8), (41, 6)],
    ]
    for wisp in steam_wisps:
        for idx_s, (sx, sy) in enumerate(wisp):
            scol = wh[6] if idx_s < 3 else cw[4]
            c.px(sx, sy, scol)
            if idx_s in (1, 3):
                c.px(sx + 1, sy, cw[5])

    c.shadow_under(4, 60, 44, 46, st[1])
    c.outline_silhouette(dw[0], 0, 7, 63, 47)
    return c


# ---------------------------------------------------------------------------
# 5. se-w05-ons-bmb (2x2 = 32x32, Class B)
# Mossy hot-spring rocks fitted with a bamboo spout pouring sparkling steaming water into stone basin
# ---------------------------------------------------------------------------
def make_ons_bmb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    fg = R["flagstone"]
    ms = R["moss"]
    md = R["midori"]
    gr = R["green"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]

    # Layered Mossy Volcanic Hot-Spring Rock Mound on upper-left/back (x=3..22, y=6..24)
    rocks = [
        (10, 15, 6, 6),
        (17, 13, 5, 5),
        (7, 20, 4, 4),
    ]
    for rcx, rcy, rrx, rry in rocks:
        for y in range(rcy - rry, rcy + rry + 1):
            for x in range(rcx - rrx, rcx + rrx + 1):
                nd = ((x - rcx) / max(1.0, float(rrx))) ** 2 + ((y - rcy) / max(1.0, float(rry))) ** 2
                if nd <= 1.0:
                    if (x - rcx) + (y - rcy) <= -2:
                        col = st[5]
                    elif (x - rcx) + (y - rcy) >= 3:
                        col = fg[1]
                    else:
                        col = st[3] if (x + y) % 2 == 0 else fg[2]
                    c.px(x, y, col)
    # Lush velvety moss patches blanketing upper boulder shelves!
    for mx, my in ((7, 10), (8, 10), (9, 11), (10, 10), (15, 9), (16, 9), (17, 10), (6, 17), (7, 17)):
        c.px(mx, my, ms[4] if (mx + my) % 2 == 0 else ms[3])

    # Carved Granite Hot-Spring Catch Basin in front-right foreground (x=10..28, y=18..28)
    c.ellipse(19.0, 25.0, 9.0, 3.6, fg[1])
    c.ellipse(19.0, 23.0, 9.0, 3.8, st[3])
    c.ellipse(19.0, 21.5, 9.0, 3.6, st[5])  # 3/4 top chiseled stone rim
    c.ellipse(19.0, 21.8, 7.2, 2.5, tl[3])  # steaming mineral pool inside basin
    c.ellipse(19.0, 21.8, 5.5, 1.8, gl[5])

    # Diagonal Segmented Green Bamboo Hot-Spring Spout bound with black hemp twine (*Shuro-nawa*)!
    c.rect(9, 4, 12, 12, md[4])   # upright bamboo riser pipe
    c.hline(9, 12, 7, md[6])      # bamboo node joint
    # Black twine cross-lashing around bamboo joint
    c.line(9, 8, 12, 10, kr[1])
    c.line(12, 8, 9, 10, kr[1])
    # Projecting angled bamboo pouring spout (x=10..19, y=8..14)
    for step in range(10):
        bx = 10 + step
        by = 9 + step // 2
        c.px(bx, by, gr[5] if step % 4 == 0 else md[5])
        c.px(bx, by + 1, gr[3])
        c.px(bx, by + 2, md[2])
    # Diagonal cut open bamboo mouth at (19, 14)
    c.px(19, 14, md[6])

    # Sparkling Pouring Hot-Spring Stream, White Foam Splash & Rising Steam Curl!
    c.vline(19, 15, 21, gl[6])
    c.vline(20, 15, 21, wh[6])
    c.hline(17, 22, 22, wh[6])  # bubbling splash foam ring
    c.px(16, 21, cw[5])
    c.px(23, 21, cw[5])
    # Steam wisps rising above warm catch basin
    for sx, sy in ((23, 17), (24, 15), (23, 13), (24, 11), (16, 17), (15, 15)):
        c.px(sx, sy, wh[6] if sy >= 15 else cw[4])

    c.shadow_under(5, 28, 28, 30, st[1])
    c.outline_silhouette(st[0], 0, 3, 31, 31)
    return c


# ---------------------------------------------------------------------------
# 6. se-w05-ons-scr (4x3 = 64x48, Class C)
# Four-panel folding gilded Japanese byobu screen painted with pine boughs & drifting gold clouds
# ---------------------------------------------------------------------------
def make_ons_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    kr = R["kuro"]
    mp = R["maple"]
    yl = R["yellow"]
    og = R["orange"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    dw = R["darkwood"]
    cd = R["cedar"]
    st = R["stone"]

    # 4 Accordion-Folded Panels in true 3/4 zigzag perspective:
    # Panel 1 (x=5..18): angled forward-right (y_top: 7 -> 10, height 33) -> sunlit bright gold leaf!
    # Panel 2 (x=19..31): angled back-right   (y_top: 10 -> 6, height 33) -> warm shaded gold leaf!
    # Panel 3 (x=32..45): angled forward-right (y_top: 6 -> 10, height 33) -> sunlit bright gold leaf!
    # Panel 4 (x=46..58): angled back-right   (y_top: 10 -> 7, height 33) -> warm shaded gold leaf!
    panels = [
        (5, 18, 7.0, 10.0, True),
        (19, 31, 10.0, 6.0, False),
        (32, 45, 6.0, 10.0, True),
        (46, 58, 10.0, 7.0, False),
    ]

    def panel_y_top(x: int) -> int:
        for px0, px1, yt0, yt1, _lit in panels:
            if px0 <= x <= px1:
                t = (x - px0) / max(1, px1 - px0)
                return int(round(yt0 + (yt1 - yt0) * t))
        return 8

    # Paint each folding panel's black-lacquer outer frame, crimson silk brocade mat, & gold-leaf paper squares!
    for px0, px1, yt0, yt1, is_lit in panels:
        for x in range(px0, px1 + 1):
            t = (x - px0) / max(1, px1 - px0)
            yt = int(round(yt0 + (yt1 - yt0) * t))
            yb = yt + 33
            for y in range(yt, yb + 1):
                # Outer black-lacquer wooden frame (2px top/bottom, 1px hinge stiles)
                if y in (yt, yt + 1, yb - 1, yb) or x in (px0, px1):
                    col = kr[2] if (is_lit and y == yt) else kr[1]
                # Inner crimson silk brocade mounting border
                elif y == yt + 2 or y == yb - 2 or x in (px0 + 1, px1 - 1):
                    col = mp[4] if is_lit else mp[2]
                else:
                    # Gold-leaf (*Kinpaku*) square foil grid texture!
                    foil_seam = ((x - px0) % 5 == 0) or ((y - yt) % 6 == 0)
                    if is_lit:
                        col = yl[4] if foil_seam else yl[5]
                    else:
                        col = yl[3] if foil_seam else yl[4]
                c.px(x, y, col)
        # Engraved gilded brass hardware corner plates (*Kanagu*) on lacquer frame!
        for gx, gy in ((px0, int(round(yt0))), (px1, int(round(yt1))), (px0, int(round(yt0)) + 33), (px1, int(round(yt1)) + 33)):
            c.px(gx, gy, og[5])

    # Paint Sweeping Drifting Gold/Ochre Clouds (*Kasumi*) across upper & lower panels (clipped strictly inside gold area)
    def paint_inside_gold(x: int, y: int, col: RGBA) -> None:
        for px0, px1, _yt0, _yt1, _lit in panels:
            if px0 + 2 <= x <= px1 - 2:
                yt = panel_y_top(x)
                if yt + 3 <= y <= yt + 30:
                    c.px(x, y, col)
                return

    for cy_cloud, x_start, x_end in ((13, 8, 30), (15, 36, 56), (34, 10, 42)):
        for x in range(x_start, x_end + 1):
            for dy in (-1, 0, 1):
                if dy == -1 and (x % 4 == 0):
                    continue
                paint_inside_gold(x, cy_cloud + dy, og[5] if dy <= 0 else og[4])

    # Paint Majestic Gnarled Japanese Pine Tree (*Matsu*) sweeping continuously across Panels 1 -> 4!
    # Sweeping gnarled trunk & boughs
    trunk_pts = [
        (49, 36), (48, 33), (46, 30), (43, 27), (39, 25), (34, 24),
        (29, 23), (24, 22), (19, 23), (14, 21), (11, 20),
    ]
    for i in range(len(trunk_pts) - 1):
        x1, y1 = trunk_pts[i]
        x2, y2 = trunk_pts[i + 1]
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            bx = int(round(x1 + (x2 - x1) * s / steps))
            by = int(round(y1 + (y2 - y1) * s / steps))
            paint_inside_gold(bx, by, dw[3])
            paint_inside_gold(bx, by + 1, cd[3])
            if bx > 35:
                paint_inside_gold(bx + 1, by + 1, dw[2])

    # Layered Irregular Serrated Pine-Needle Cloud Pads painted across the 4 gilded panels!
    pine_pads = [
        (12, 19, 4, 2), (18, 21, 4, 2), (24, 19, 5, 2),
        (30, 21, 4, 2), (36, 22, 5, 2), (43, 24, 4, 2), (51, 27, 4, 2),
    ]
    for pcx, pcy, prx, pry in pine_pads:
        for dy in range(-pry, pry + 1):
            for dx in range(-prx - (1 if dy == 0 else 0), prx + (2 if dy == 0 else 1)):
                if (dx * dx) / max(1.0, float((prx + 0.5) ** 2)) + (dy * dy) / max(1.0, float((pry + 0.5) ** 2)) <= 1.1:
                    if dy < 0:
                        ncol = gr[4] if (dx + dy) % 2 == 0 else fl[4]
                    elif dy == 0:
                        ncol = fl[3] if dx < 1 else md[3]
                    else:
                        ncol = fl[1]
                    paint_inside_gold(pcx + dx, pcy + dy, ncol)

    # Re-enforce crisp vertical accordion hinge lines between the 4 folding panels!
    for hx in (18, 19, 31, 32, 45, 46):
        yt = panel_y_top(hx)
        c.vline(hx, yt, yt + 33, kr[1] if hx in (18, 32, 45) else kr[2])

    # Zigzag ground contact shadow hugging accordion bottom edge
    for x in range(5, 59):
        yb = panel_y_top(x) + 34
        c.px_if_empty(x, yb, st[1])
        c.px_if_empty(x, yb + 1, st[1])

    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 7. se-w05-ons-fut (2x3 = 32x48, Class B)
# Neatly laid traditional Japanese ryokan cotton futon mattress with patterned indigo quilt & bolster pillow
# ---------------------------------------------------------------------------
def make_ons_fut() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    wh = R["white"]
    cr = R["cream"]
    cw = R["coolwhite"]
    nv = R["navy"]
    bl = R["blue"]
    mp = R["maple"]
    rd = R["red"]
    st = R["stone"]

    # Plump White Cotton *Shikibuton* Under-Mattress (x=4..27, y=5..44) with visible 3/4 side & front thickness!
    # Bottom mattress front/side thickness roll (y=41..44)
    c.rect(5, 41, 26, 44, cr[3])
    c.hline(5, 26, 44, cr[2])
    # Upper exposed white cotton under-mattress head zone (y=5..16)
    c.rect(5, 5, 26, 16, wh[6])
    c.vline(5, 5, 42, wh[5])
    c.vline(26, 5, 42, cr[4])
    c.hline(5, 26, 5, wh[6])

    # Cylindrical Buckwheat-Husk Bolster Pillow (*Makura*) centered at head of futon! (x=10..21, y=7..12)
    c.rect(10, 7, 21, 11, cr[5])
    c.hline(10, 21, 7, wh[6])
    c.hline(10, 21, 11, cr[3])
    # Crimson patterned silk belly band wrapped around center of ryokan pillow!
    c.rect(14, 7, 17, 11, mp[4])
    c.vline(15, 7, 11, rd[4])
    c.px(15, 9, wh[6])

    # Thick Quilted Indigo & Crimson-Bordered *Kakebuton* Comforter Quilt (x=4..27, y=14..42)
    # Crisp folded-back white cotton collar sheet (*Eri-kaba*) across top of quilt (y=14..18)
    c.rect(4, 14, 27, 18, wh[6])
    c.hline(4, 27, 18, cw[3])

    # Rich Indigo Comforter Quilt Body with Traditional Crimson Center Frame & White *Asanoha* Star Pattern!
    for y in range(19, 42):
        is_front_roll = y >= 39
        for x in range(4, 28):
            # Rounded puffy quilt corners at bottom
            if y == 41 and x in (4, 27):
                continue
            # Inner crimson brocade rectangular border frame on quilt top (x in 8..23, y in 22..36)
            in_crimson_ring = (
                (x in (8, 9, 22, 23) and 22 <= y <= 36)
                or (y in (22, 23, 35, 36) and 8 <= x <= 23)
            )
            if is_front_roll:
                col = nv[1] if x > 20 else nv[2]
            elif in_crimson_ring:
                col = rd[3] if (x + y) % 2 == 0 else mp[3]
            else:
                # Indigo cotton quilt with subtle 3/4 puff shading (sunlit top-left -> deeper bottom-right)
                base_nv = nv[4] if (x < 16 and y < 29) else (nv[3] if x < 23 else nv[2])
                # Crisp white Japanese geometric diamond/star (*shippo*) dot motif every 4px!
                if ((x - 5) % 4 == 2) and ((y - 19) % 4 == 2) and (5 < x < 26):
                    col = wh[5]
                elif ((x - 5) % 4 == 2) and ((y - 19) % 4 in (1, 3)) and (10 <= x <= 21) and (24 <= y <= 34):
                    col = bl[5]
                else:
                    col = base_nv
            c.px(x, y, col)

    c.shadow_under(5, 27, 44, 46, st[1])
    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 8. se-w05-ons-dng (3x3 = 48x48, Class B)
# Charming Edo roadside wagashi stall with crimson awning displaying three-color dango skewers & tea bowls
# Small stall chochin lantern glow painted AFTER outline_silhouette!
# ---------------------------------------------------------------------------
def make_ons_dng() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    mp = R["maple"]
    rd = R["red"]
    pk = R["pink"]
    gr = R["green"]
    fl = R["foliage"]
    wh = R["white"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    kr = R["kuro"]
    st = R["stone"]

    # Dark interior recess behind stall counter & bamboo lattice back screen (x=7..40, y=13..28)
    c.rect(7, 13, 40, 28, dw[1])
    for bx in range(9, 39, 3):
        c.vline(bx, 14, 25, wd[2])
    c.hline(8, 39, 19, wd[3])

    # Hinoki timber corner posts supporting crimson cloth roof (x=5..7 and x=40..42, y=12..44)
    fill_hinoki(c, 5, 12, 7, 44, tone="cedar", vertical=True, bias=1)
    fill_hinoki(c, 40, 12, 42, 44, tone="cedar", vertical=True, bias=0)

    # Small hanging paper lantern tucked under left awning corner (x=8..12, y=14..20)
    c.hline(9, 11, 14, kr[1])
    c.rect(8, 15, 12, 19, rd[4])
    c.rect(9, 16, 11, 18, yl[4])
    c.hline(9, 11, 20, kr[1])

    # 3/4 Sloped Crimson-Cloth Edo Teahouse Awning + Crisp White Split Valance Skirt (x=3..44, y=3..14)
    for y in range(3, 12):
        inset = max(0, (10 - y) // 2)
        for x in range(3 + inset, 45 - inset):
            is_rafter = ((x - 3) % 6 == 0)
            if is_rafter:
                col = mp[2]
            elif y < 7 and x < 30:
                col = rd[3]
            else:
                col = mp[4] if x < 34 else mp[3]
            c.px(x, y, col)
    # Hanging split crimson-and-white *noren* valance curtain along front eave (y=11..14)
    for x in range(3, 45):
        if x in (17, 30):
            continue  # split noren slits
        c.px(x, 11, mp[2])
        c.px(x, 12, mp[4])
        c.px(x, 13, wh[6] if (x % 5 in (1, 2, 3)) else mp[4])
        c.px(x, 14, mp[3])

    # Lower Stall Front: Crimson Felt (*Mousen*) Skirt over Woven Bamboo Base Panel (x=6..41, y=29..44)
    fill_hinoki(c, 6, 34, 41, 43, tone="wood", bias=0)
    # Crimson felt cloth draped half-way down front counter with white dango-skewer shop crest!
    c.rect(5, 29, 42, 37, mp[3])
    c.hline(5, 42, 29, rd[4])
    c.hline(5, 42, 37, mp[1])
    # Cute white 3-ball dango emblem dyed onto center crimson cloth!
    for dy_e in (31, 33, 35):
        c.rect(23, dy_e, 24, dy_e, wh[6])
    c.px(23, 36, yl[5])

    # 3/4 Hinoki Display Countertop (x=4..43, y=24..28) stocked with Sanshoku Dango, Jubako & Matcha!
    fill_hinoki(c, 4, 24, 43, 28, tone="cha", bias=1)

    # Left & Center Platters: Iconic Three-Color *Hanami Dango* Skewers (Pink · White · Matcha-Green!)
    # Black lacquer tray 1 (x=8..22, y=24..27)
    c.rect(8, 24, 22, 27, kr[1])
    c.frame(8, 24, 22, 27, mp[3])
    # 3 diagonal three-color dango skewers resting on lacquer tray!
    for sx in (10, 14, 18):
        c.px(sx, 24, pk[4])      # sakura-pink top dumpling
        c.px(sx + 1, 24, pk[5])
        c.px(sx, 25, wh[6])      # snow-white middle dumpling
        c.px(sx + 1, 25, cr[5])
        c.px(sx, 26, gr[4])      # matcha-green bottom dumpling
        c.px(sx + 1, 26, gr[5])
        c.px(sx, 27, ch[7])      # bamboo skewer handle tip!

    # Center plate: Golden sweet soy-glaze *Mitarashi Dango* skewers (x=24..30, y=24..27)
    c.rect(24, 24, 30, 27, wh[5])
    for sx in (25, 28):
        c.vline(sx, 24, 26, og[4])
        c.px(sx, 24, yl[5])
        c.px(sx, 27, ch[6])

    # Right counter: Cast-Iron Tetsubin Tea Kettle + Two Frothy Green Matcha Ceramic Chawan Bowls!
    c.ellipse(34.5, 24.5, 2.5, 2.0, kr[2])
    c.px(34, 23, kr[4])
    c.hline(33, 36, 22, kr[3])  # iron kettle arch handle
    # Matcha bowls (x=38..41)
    for bx, by in ((38, 24), (39, 26)):
        c.rect(bx, by, bx + 2, by + 1, kr[2])
        c.px(bx + 1, by, gr[5])  # bright frothy green matcha tea inside bowl!

    c.shadow_under(5, 43, 44, 46, st[1])
    c.outline_silhouette(kr[0])

    # AFTER outline_silhouette: Warm glowing candle heart inside the stall's hanging chochin!
    c.px(10, 17, yl[5])
    c.px(9, 17, og[5])
    c.px(11, 17, og[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w05-ons-nor (3x2 = 48x32, Class B, hang: true)
# Hanging three-panel indigo Japanese split noren entrance curtain printed with crisp white hot-spring emblem
# Wall-mounted entrance curtain (hang: true): top bamboo rod + wall brackets, 3 split panels, NO ground base!
# ---------------------------------------------------------------------------
def make_ons_nor() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nv = R["navy"]
    bl = R["blue"]
    wh = R["white"]
    cw = R["coolwhite"]
    ch = R["cha"]
    wd = R["wood"]
    kr = R["kuro"]

    # Wall-Mounted Hinoki Brackets & Seasoned Bamboo Noren Cross-Pole at Top (x=2..45, y=2..5)
    c.rect(4, 2, 6, 5, wd[3])
    c.rect(41, 2, 43, 5, wd[3])
    c.hline(2, 45, 3, ch[7])
    c.hline(2, 45, 4, ch[5])
    # Bamboo node rings along rod
    for nx in (9, 24, 38):
        c.vline(nx, 3, 4, wd[4])

    # Three Split Indigo Linen Noren Panels:
    # Left panel: x=5..16 | Center panel: x=18..29 | Right panel: x=31..42
    # (Clean 1px transparent split slits at x=17 and x=30 from y=8..28 so doorway behind shows through!)
    panel_ranges = [(5, 16), (18, 29), (31, 42)]
    for px0, px1 in panel_ranges:
        # Indigo cloth rod-loops (*Chichi*) wrapping over bamboo pole at y=3..6
        for lx in (px0 + 1, px0 + 5, px1 - 2):
            c.vline(lx, 3, 6, nv[3])
            c.px(lx, 3, bl[4])
        # Woven indigo cotton panel body (y=6..28) with subtle vertical weave & gentle bottom sway
        for y in range(6, 29):
            for x in range(px0, px1 + 1):
                rel_x = (x - px0) / max(1, px1 - px0)
                if y == 6:
                    col = bl[3]  # top stitched header seam
                elif y >= 27:
                    col = nv[1]  # weighted bottom hem shadow
                elif rel_x < 0.28:
                    col = bl[3] if (x + y) % 3 == 0 else nv[3]
                elif rel_x < 0.72:
                    col = nv[3] if (x * 3 + y) % 4 != 0 else nv[2]
                else:
                    col = nv[2]
                c.px(x, y, col)
        # Crisp white dyed wave/meander accent line near bottom hem (y=25)
        for wx in range(px0 + 1, px1):
            if (wx + px0) % 2 == 0:
                c.px(wx, 25, cw[4])

    # Center Panel (x=18..29): Crisp White Hot-Spring Onsen Emblem (`♨` = 3 wavy steam plumes + curved bath basin)!
    # Outer white ring crest around center emblem (cx=23.5, cy=16.5, r=4.8)
    for deg in range(0, 360, 12):
        rad = math.radians(deg)
        rx_c = int(round(23.5 + math.cos(rad) * 4.6))
        ry_c = int(round(16.5 + math.sin(rad) * 4.6))
        c.px(rx_c, ry_c, wh[6])
    # Rounded white bath dish arc at bottom of crest (y=18..19)
    c.hline(21, 26, 19, wh[6])
    c.px(20, 18, wh[6])
    c.px(27, 18, wh[6])
    # Three rising wavy steam lines (`♨`) inside ring!
    for sx, h_top in ((22, 14), (24, 13), (26, 14)):
        for sy in range(h_top, 18):
            shift = -1 if (sy % 2 == 0 and sy < 17) else 0
            c.px(sx + shift, sy, wh[6])

    # Left & Right Panels: Crisp minimalist white dyed vertical Edo shop-seal strokes
    for scx in (10, 36):
        c.frame(scx - 1, 13, scx + 2, 19, cw[5])
        c.hline(scx, scx + 1, 16, wh[6])

    c.outline_silhouette(kr[0])
    return c


# ---------------------------------------------------------------------------
# 10. se-w05-ons-bkt (2x1 = 32x16, Class A)
# Small hinoki-wood bath bucket topped with neatly folded white cotton tenugui towel and dipper
# ---------------------------------------------------------------------------
def make_ons_bkt() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ch = R["cha"]
    og = R["orange"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    gl = R["glass"]
    st = R["stone"]

    # Left item: Coopered Round Hinoki-Wood Onsen Wash Bucket (*Yuoke*) (cx=10.5, y=3..13)
    c.ellipse(10.5, 12.2, 5.5, 2.0, wd[3])
    for x in range(5, 17):
        rel = (x - 5) / 11.0
        if (x - 5) % 3 == 0 and 5 < x < 16:
            scol = wd[4]
        elif rel < 0.35:
            scol = ch[7]
        elif rel < 0.72:
            scol = ch[6]
        else:
            scol = ch[4]
        c.vline(x, 5, 12, scol)
    # Gleaming copper/brass binding hoops encircling hinoki bucket
    c.hline(5, 16, 8, og[4])
    c.hline(5, 16, 11, og[3])
    c.px(8, 8, R["yellow"][5])
    # 3/4 Top Rim & Clear Warm Bathwater Inside Bucket
    c.ellipse(10.5, 5.0, 5.6, 2.2, ch[7])
    c.ellipse(10.5, 5.2, 4.4, 1.4, gl[5])

    # Neatly Folded Crisp White Cotton *Tenugui* Bath Towel draped across left side of bucket rim! (x=4..11, y=3..6)
    c.rect(4, 3, 10, 5, wh[6])
    c.hline(4, 10, 5, cw[4])
    c.px(6, 4, bl[4])  # classic indigo dyeing stripe on tenugui!
    c.px(8, 4, bl[4])

    # Right item: Wooden Ladling Dipper (*Hishaku*) + Low Hinoki Bath Soap/Stool Set (x=18..28, y=5..13)
    # Mini hinoki bath stool (*Sukebe-isu*) on right (x=19..28, y=7..13)
    c.rect(19, 10, 21, 13, wd[3])
    c.rect(26, 10, 28, 13, wd[2])
    fill_hinoki(c, 19, 7, 28, 9, tone="cedar", bias=1)
    # Small hinoki dipper cup resting diagonally with long handle extending across bucket & stool!
    c.line(12, 5, 23, 8, ch[7])
    c.ellipse(24.5, 8.0, 2.2, 1.5, ch[6])
    c.px(24, 8, gl[5])

    c.shadow_under(4, 28, 13, 14, st[1])
    c.outline_silhouette(dw[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w05-kab-cur", 4, 3, "Class C (hang)", make_kab_cur),
    ("se-w05-kab-lnt", 3, 3, "Class B", make_kab_lnt),
    ("se-w05-kab-drm", 2, 2, "Class B", make_kab_drm),
    ("se-w05-ons-tub", 4, 3, "Class C", make_ons_tub),
    ("se-w05-ons-bmb", 2, 2, "Class B", make_ons_bmb),
    ("se-w05-ons-scr", 4, 3, "Class C", make_ons_scr),
    ("se-w05-ons-fut", 2, 3, "Class B", make_ons_fut),
    ("se-w05-ons-dng", 3, 3, "Class B", make_ons_dng),
    ("se-w05-ons-nor", 3, 2, "Class B (hang)", make_ons_nor),
    ("se-w05-ons-bkt", 2, 1, "Class A", make_ons_bkt),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 360, 380
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SE05 Kabuki, Onsen & Samurai Craft - Batch se05_b01 Kabuki Theater & Hot-Spring Ryokan (4x QA + 1x | sengoku-edo.json)",
        fill=(242, 236, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 28, 38, 255),
            outline=(76, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 42, 56, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 53, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 74, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 74, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(112, 102, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 38, 52, 255), outline=(112, 102, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w05-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(176, 168, 188, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("se05_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
