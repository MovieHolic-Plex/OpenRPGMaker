#!/usr/bin/env python3
"""1-Pass pixel-art generator for MU04 batch mu04_b01.

World: murim_wuxia / Wave: mu04_sword_forge_bamboo_pavilion / Batch: mu04_b01
Title: 명검 주조장·신병기 거치대·비무대회 북·기치·석비 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (top plane + front elevation, top-left daylight)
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
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "murim-wuxia.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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


# ---------------------------------------------------------------------------
# 1. mu-w04-frg-kil (3x3 = 48x48, formClass B)
# Carved dragon-relief stone wuxia master-swordsmith forge blazing fierce amber-and-cyan spirit fire.
# ---------------------------------------------------------------------------
def make_frg_kil() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    sn = R["stone"]
    kw = R["kawara"]
    kr = R["kuro"]
    og = R["orange"]
    ch = R["cha"]
    ak = R["aka"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    st = R["steel"]

    # Stepped octagonal bluestone foundation plinth (x=5..42, y=38..44)
    c.rect(5, 40, 42, 43, sn[2])
    c.rect(6, 38, 41, 40, sn[4])
    c.hline(7, 40, 38, sn[5])
    for jx in (12, 20, 27, 35):
        c.vline(jx, 39, 43, sn[1])

    # Rear青瓦 (blue-grey tile) corbeled flue hood & stone chimney arch behind crucible (x=13..34, y=4..18)
    c.rect(16, 4, 31, 14, kw[3])
    c.rect(17, 4, 30, 6, kw[5])  # 3/4 top flue coping
    c.rect(19, 4, 28, 5, kr[0])  # open chimney throat
    # Flared eaves of forge hood (y=11..15)
    c.poly([(12, 15), (16, 10), (31, 10), (35, 15)], kw[2])
    for rx in range(14, 34, 3):
        c.vline(rx, 11, 14, kw[4])
    c.hline(12, 35, 15, kw[5])

    # Main 3/4 cylindrical/octagonal carved granite forge hearth body (x=7..40, y=15..39)
    for y in range(21, 39):
        for x in range(7, 41):
            nx = (x - 7) / 33.0
            col = sn[4] if nx < 0.24 else (sn[3] if nx < 0.62 else (sn[2] if nx < 0.85 else sn[1]))
            if y in (26, 33) and not (16 <= x <= 31):
                col = sn[1]
            c.px(x, y, col)

    # Wide 3/4 top granite crucible bowl & sunken spirit-coal firebed (cx=23.5, cy=20.0, rx=16.5, ry=5.5)
    c.ellipse(23.5, 20.5, 16.5, 5.5, sn[3])
    c.ellipse(23.2, 19.8, 15.8, 4.8, sn[5])
    c.ellipse(23.5, 20.2, 12.2, 3.4, kr[0])  # sunken dark charcoal basin
    # Unfinished master sword blade resting diagonally across coals! (x=18..31, y=17..21)
    c.line(18, 21, 31, 16, st[5])
    c.line(19, 21, 32, 16, og[4])

    # Sculpted golden-bronze coiled dragon reliefs flanking the arched front stoke-mouth (y=25..38)
    # Left & right dragon relief coils (orange + cha gold-bronze)
    for dx_sign, base_x in ((-1, 12), (1, 35)):
        c.px(base_x, 26, og[4])
        c.px(base_x + dx_sign, 27, ch[6])
        c.px(base_x, 28, ch[5])
        c.px(base_x - dx_sign, 29, og[4])
        c.px(base_x, 30, ch[6])
        c.px(base_x + dx_sign, 31, ch[4])
        c.px(base_x, 32, og[3])
    # Bronze dragon-head keystone arch over front firebox mouth (x=16..31, y=26..39)
    c.rect(16, 28, 31, 38, ch[4])
    c.hline(18, 29, 26, og[4])
    c.hline(17, 30, 27, ch[6])
    c.px(22, 26, og[5])
    c.px(25, 26, og[5])
    # Dark firebox interior
    c.rect(18, 29, 29, 38, kr[0])

    c.shadow_under(6, 43, 44, 45, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Fierce dual-tone cyan-and-amber spirit fire leaping from crucible & firebox!
    # Crucible outer cyan spirit flames (glass/teal) + inner white-gold core (orange/aka/white)
    cyan_tongues = [
        (14, 19), (15, 17), (16, 15), (19, 18), (20, 14), (21, 12),
        (26, 14), (27, 12), (28, 16), (31, 18), (32, 16), (23, 10),
    ]
    for fx, fy in cyan_tongues:
        c.px(fx, fy, gl[5])
        c.px(fx, fy + 1, tl[4])
    amber_core = [
        (17, 19), (18, 18), (21, 19), (22, 17), (23, 15), (24, 16),
        (25, 18), (26, 19), (29, 19), (23, 18), (24, 19),
    ]
    for fx, fy in amber_core:
        c.px(fx, fy, og[5] if fy <= 17 else og[4])
    c.px(23, 17, wh[6])
    c.px(22, 13, gl[6])
    c.px(24, 9, gl[6])   # rising cyan spirit spark
    c.px(22, 3, tl[5])   # flue spark
    # Lower arched stoke-mouth spirit coals & cyan-amber flames
    c.hline(19, 28, 37, og[3])
    c.hline(20, 27, 36, og[5])
    c.px(20, 34, gl[5])
    c.px(22, 33, gl[6])
    c.px(23, 35, wh[6])
    c.px(25, 34, ak[7])
    c.px(27, 34, gl[5])
    return c


# ---------------------------------------------------------------------------
# 2. mu-w04-frg-rck (3x3 = 48x48, formClass B)
# Ornate crimson-and-gold hardwood martial sect weapon rack displaying jian swords, guandao halberd, and spear.
# ---------------------------------------------------------------------------
def make_frg_rck() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    fl = R["foliage"]

    # 3/4 Stepped crimson-and-rosewood weapon rack base & cloud-scroll feet (x=5..42, y=36..44)
    for fx0 in (5, 36):
        c.rect(fx0, 39, fx0 + 6, 43, dw[3])
        c.hline(fx0, fx0 + 6, 39, bk[4])
        c.px(fx0 + 1, 41, og[4])  # gold cloud scroll accent
    # Lower 3/4 socket deck plank holding weapon butts (x=8..39, y=36..40)
    c.rect(8, 36, 39, 39, bk[3])
    c.hline(8, 39, 36, bk[5])
    c.hline(8, 39, 39, dw[2])

    # Upright carved vermilion-lacquered rack pillars & gold dragon-cloud finials (x=7..10 & x=37..40, y=13..40)
    for px0 in (7, 37):
        c.rect(px0, 15, px0 + 3, 40, bk[3])
        c.vline(px0, 15, 39, bk[5])
        c.rect(px0, 12, px0 + 3, 14, og[4])
        c.px(px0 + 1, 12, og[5])

    # Upper notched crimson crossbar rail with gold boss studs (x=6..41, y=20..23)
    c.rect(6, 20, 41, 22, bk[3])
    c.hline(6, 41, 20, bk[5])
    c.px(8, 21, og[5])
    c.px(39, 21, og[5])

    # --- Five Iconic Wuxia Weapons Standing Upright in Rack ---
    # 1) Far-left: Green Dragon Crescent Halberd / Guandao (청룡언월도, x=11..17, y=2..38)
    c.vline(14, 14, 38, sl[3])
    c.vline(13, 14, 38, sl[4])
    c.rect(13, 12, 15, 14, og[4])  # golden dragon-jaw blade collar
    c.px(12, 13, rd[4])            # crimson throat tassel
    c.px(11, 14, rd[3])
    # Heavy curved silver crescent guandao blade (y=2..12)
    c.poly([(14, 12), (11, 8), (12, 3), (16, 2), (16, 11)], st[4])
    c.line(11, 8, 12, 3, wh[6])    # gleaming keen curved edge
    c.line(12, 3, 15, 2, wh[6])
    c.vline(15, 4, 11, st[2])      # thick back spine

    # 2) Center-left: Jade-Guard Master Jian Straight Sword (비취 보검, x=19..22, y=8..38)
    c.vline(20, 9, 13, dw[3])
    c.px(20, 8, og[5])             # gold pommel
    c.hline(18, 22, 14, fl[5])     # jade winged crossguard
    c.px(20, 14, og[4])
    c.vline(20, 15, 37, wh[6])     # diamond silver blade
    c.vline(21, 15, 37, st[4])

    # 3) Center: Imperial Gold-Guard Jian Sword (황금 명검, x=24..27, y=6..38)
    c.vline(25, 7, 11, bk[4])
    c.px(25, 6, og[5])
    c.hline(23, 27, 12, og[5])     # golden dragon-wing guard
    c.vline(25, 13, 37, cw[5])
    c.vline(26, 13, 37, st[3])

    # 4) Center-right: Red-Tasseled Martial Spear (홍영창, x=29..32, y=3..38)
    c.vline(30, 12, 38, ch[6])     # flexible waxwood spear shaft
    c.vline(31, 12, 38, ch[4])
    # Flowing crimson horsehair tassel collar (y=9..12)
    c.poly([(30, 9), (28, 12), (33, 12)], rd[4])
    c.px(29, 11, rd[5])
    # Leaf-shaped gleaming spearhead (y=3..9)
    c.poly([(30, 3), (29, 7), (30, 9), (32, 7)], st[5])
    c.vline(30, 3, 8, wh[6])

    # 5) Right: Nine-Ring Broad Wuxia Dao Saber (구환대도, x=33..37, y=9..38)
    c.vline(35, 10, 14, wd[3])
    c.px(35, 9, og[5])             # gold ring pommel + red silk streamer
    c.px(36, 10, rd[4])
    c.px(37, 11, rd[3])
    c.hline(33, 37, 15, ch[6])     # brass disc guard
    # Broad curved single-edge saber blade (y=16..37)
    for by in range(16, 37):
        w_extra = 1 if 19 <= by <= 28 else 0
        c.px(34 - w_extra, by, wh[6])
        c.px(35 - w_extra, by, st[5])
        c.px(35, by, st[3])
        if by % 4 == 0 and by <= 28:
            c.px(36, by, og[4])    # golden spine rings

    # Re-stamp front lip of notched rack rail over weapon shafts so weapons sit nested in slots!
    for sx in (11, 17, 23, 28, 33, 37):
        c.rect(sx, 20, sx + 1, 22, bk[4])
        c.px(sx, 20, bk[5])

    c.shadow_under(6, 43, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. mu-w04-frg-anv (2x2 = 32x32, formClass B)
# Heavy dark meteoric-iron wuxia anvil set on banded hardwood stump beside steaming quenching trough.
# ---------------------------------------------------------------------------
def make_frg_anv() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kr = R["kuro"]
    kw = R["kawara"]
    st = R["steel"]
    sn = R["stone"]
    sl = R["soil"]
    wd = R["wood"]
    ch = R["cha"]
    og = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    cw = R["coolwhite"]
    wh = R["white"]

    # --- Left: Banded Ancient Hardwood Stump + Meteoric-Iron (현철) Anvil (x=2..18, y=6..28) ---
    # Cylindrical oak stump with 3/4 cut heartwood top & forged iron hoop band (x=4..16, y=15..28)
    for y in range(16, 28):
        for x in range(5, 16):
            col = sl[4] if x <= 7 else (sl[3] if x <= 11 else (wd[3] if x <= 13 else wd[2]))
            if x in (8, 12) and y % 3 != 0:
                col = wd[2]  # vertical bark furrow
            c.px(x, y, col)
    c.ellipse(10.0, 16.0, 5.5, 1.8, ch[6])  # 3/4 cut woodgrain top rim
    c.hline(5, 15, 21, kr[2])               # forged iron binding strap around stump
    c.hline(5, 11, 21, st[3])
    c.px(9, 21, st[5])                      # iron rivet

    # Heavy dark meteoric-iron wuxia anvil (x=2..18, y=8..16)
    # Flared anvil base foot (x=6..14, y=14..16) & narrow waist (x=8..12, y=12..14)
    c.rect(6, 14, 14, 16, kr[2])
    c.hline(6, 12, 14, kw[4])
    c.rect(8, 11, 12, 14, kr[1])
    # Pointed left conical horn (x=2..7, y=9..12) + rectangular heel block (x=7..18, y=8..12)
    c.poly([(2, 10), (7, 8), (7, 12)], kw[3])
    c.line(2, 10, 7, 9, kw[6])
    # 3/4 Flat polished blue-black meteoric-iron striking face (x=7..18, y=8..10)
    c.rect(7, 8, 18, 10, kw[4])
    c.hline(7, 17, 8, kw[6])
    c.rect(7, 11, 18, 12, kr[2])
    c.px(16, 9, kr[0])  # hardy square hole

    # Forging hammer resting diagonally across anvil top! (x=9..15, y=5..9)
    c.line(10, 9, 15, 5, ch[6])   # wooden handle
    c.rect(8, 5, 11, 7, st[4])    # iron hammerhead
    c.px(8, 5, wh[5])

    # --- Right: Chiseled Bluestone Quenching Water Trough (x=18..29, y=14..28) ---
    c.rect(18, 15, 29, 28, sn[2])
    # 3/4 Stone rim framing cold mountain spring water (y=14..19)
    c.rect(18, 14, 29, 19, sn[4])
    c.hline(19, 28, 14, sn[6])
    c.vline(18, 15, 27, sn[5])
    # Front stone wall courses
    c.hline(19, 28, 23, sn[1])
    c.vline(24, 20, 27, sn[1])
    # Cold cyan quenching water inside trough basin (x=20..27, y=15..18)
    c.rect(20, 15, 27, 18, tl[2])
    c.hline(20, 26, 16, gl[4])
    c.px(21, 16, gl[6])
    # Red-hot quenched sword blade tip plunged diagonally into trough water! (x=23..28, y=9..17)
    c.line(28, 9, 24, 16, st[5])
    c.line(27, 9, 23, 16, cw[5])

    c.shadow_under(5, 29, 28, 29, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW & QUENCH STEAM: Glowing orange heat at water contact + white steam!
    c.px(24, 16, og[5])
    c.px(23, 17, og[4])
    c.px(22, 13, cw[4])
    c.px(21, 11, wh[5])
    c.px(22, 10, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. mu-w04-frg-swd (2x3 = 32x48, formClass B)
# Craggy jade-veined mountain rock pedestal pierced upright by a gleaming silver wuxia sword with cyan aura.
# ---------------------------------------------------------------------------
def make_frg_swd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    sn = R["stone"]
    kw = R["kawara"]
    fl = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["steel"]
    og = R["orange"]
    ch = R["cha"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Craggy multi-faceted 3/4 mountain bluestone altar boulder (x=4..27, y=24..43)
    # Angular stone facets (top shelf y=24..30, left sunlit cliff face, right shaded clefts)
    c.poly([(8, 25), (22, 24), (26, 30), (27, 41), (22, 43), (8, 43), (4, 39), (5, 29)], sn[2])
    # Sunlit 3/4 top rock plateau around sword socket (y=24..30)
    c.poly([(8, 25), (21, 24), (24, 29), (10, 30)], sn[5])
    c.poly([(6, 29), (13, 30), (12, 42), (5, 39)], sn[4])   # left sunlit crag facet
    c.poly([(13, 30), (21, 29), (20, 43), (12, 43)], sn[3])  # center cliff face
    c.poly([(21, 29), (26, 30), (27, 41), (20, 43)], kw[2])  # right deep shadow crag
    # Chiseled rock cracks & stepped ledges
    c.line(12, 30, 10, 38, sn[1])
    c.line(20, 29, 22, 39, kw[1])
    c.hline(9, 17, 36, sn[5])

    # Luminous emerald-jade mineral veins snaking organically through boulder facets!
    jade_veins = [
        [(9, 31), (11, 34), (10, 38), (8, 41)],
        [(18, 30), (17, 34), (19, 37), (18, 41)],
        [(13, 27), (11, 28)],
    ]
    for pts in jade_veins:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fl[4])
        c.px(pts[0][0], pts[0][1], fl[6])

    # --- Legendary Divine Wuxia Jian Sword Pierced Vertically into Rock Crown (x=11..21, y=3..28) ---
    # Fluttering twin crimson silk sword-tassels streaming from pommel (x=17..22, y=4..12)
    c.line(16, 4, 20, 7, rd[4])
    c.line(20, 7, 22, 11, rd[3])
    c.line(16, 5, 19, 10, rd[5])

    # Golden cloud pommel & jade-wrapped hilt (x=14..17, y=3..11)
    c.rect(14, 3, 17, 4, og[5])
    c.rect(15, 5, 16, 10, fl[4])
    c.px(15, 6, fl[6])
    c.px(15, 8, fl[6])

    # Winged golden-dragon crossguard (x=11..20, y=11..13)
    c.hline(11, 20, 12, og[4])
    c.px(11, 11, og[5])
    c.px(20, 11, ch[6])
    c.rect(14, 11, 17, 13, og[5])
    c.px(15, 12, fl[5])  # central jade gem in guard

    # Gleaming wide double-edged silver jian blade plunged deep into stone at y=28
    for by in range(14, 28):
        c.px(14, by, cw[5])
        c.px(15, by, wh[6])  # razor central ridge gleam
        c.px(16, by, st[4])
        c.px(17, by, st[3])
    # Cracked stone impact socket around pierced blade base (y=27..29)
    c.hline(13, 18, 28, kw[1])

    c.shadow_under(5, 27, 44, 45, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Spiraling cyan sword-intent qi aura & glowing fissure!
    c.px(14, 27, gl[6])
    c.px(17, 27, gl[5])
    c.px(15, 28, wh[6])
    aura_wisps = [
        (11, 25, gl[5]), (10, 23, gl[6]), (11, 21, tl[4]), (12, 19, gl[5]),
        (20, 24, gl[5]), (21, 22, gl[6]), (20, 20, tl[4]), (19, 17, gl[6]),
        (12, 16, wh[6]), (20, 15, gl[5]), (9, 26, tl[4]), (22, 26, tl[4]),
    ]
    for ax, ay, acol in aura_wisps:
        c.px(ax, ay, acol)
    return c


# ---------------------------------------------------------------------------
# 5. mu-w04-frg-drm (3x3 = 48x48, formClass B)
# Massive crimson-lacquered wuxia tournament war drum painted with a gold dragon on carved timber stand.
# ---------------------------------------------------------------------------
def make_frg_drm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    cr = R["cream"]
    wh = R["white"]

    # Carved dark-rosewood & vermilion tournament drum stand base & pillars (x=5..42, y=14..44)
    for fx0 in (5, 35):
        c.rect(fx0, 40, fx0 + 7, 43, dw[3])
        c.hline(fx0, fx0 + 7, 40, wd[5])
    # Horizontal timber tie-beam under drum belly (x=8..39, y=38..40)
    c.rect(8, 38, 39, 40, dw[2])
    c.hline(8, 39, 38, wd[4])
    # Left & right upright timber cradle posts with golden dragon-ball finials
    for px0 in (7, 37):
        c.rect(px0, 16, px0 + 3, 41, dw[3])
        c.vline(px0, 16, 40, wd[5])
        c.rect(px0, 13, px0 + 3, 15, og[4])
        c.px(px0 + 1, 13, og[5])

    # Massive 3/4 barrel-shaped crimson-lacquered war drum (x=10..37, y=7..36)
    # 1) Curved 3/4 top & right crimson-lacquered barrel shell (showing deep barrel volume!)
    for y in range(7, 36):
        dy = (y - 21.5) / 14.5
        barrel_bulge = int(round(3.2 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        xr = 34 + barrel_bulge
        xl = 13 - barrel_bulge // 2
        col = bk[5] if y <= 11 else (bk[4] if y <= 18 else (bk[3] if y <= 28 else bk[2]))
        c.hline(xl, xr, y, col)
    # Stave seams & golden ring handles on right crimson barrel wall
    for sy in (12, 18, 25, 31):
        c.hline(25, 36, sy, bk[2])
    c.rect(34, 20, 36, 23, og[4])

    # 2) Taut circular parchment/ivory drumhead tilted slightly left-front (cx=21.5, cy=22.0, rx=11.0, ry=12.8)
    cx, cy = 21.5, 22.0
    for y in range(8, 36):
        for x in range(10, 34):
            dx = (x - cx) / 11.0
            dy = (y - cy) / 12.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dist = math.sqrt(d2)
                if dist >= 0.87:
                    # Crimson leather rim studded with golden bronze drum tacks!
                    is_tack = (x + y) % 3 == 0
                    c.px(x, y, og[5] if is_tack else bk[3])
                else:
                    lit = dx + dy
                    col = wh[5] if lit < -0.55 else (cr[6] if lit < 0.15 else (ch[7] if lit < 0.65 else cr[4]))
                    c.px(x, y, col)

    # Bold coiled Golden Dragon & Swirl motif painted on center of tournament drumhead!
    dragon_pts = [
        # Dragon head & horns (upper-left)
        (18, 15, og[5]), (19, 14, og[4]), (20, 15, og[5]), (17, 16, og[4]),
        # S-coiled dragon spine & claws across center
        (21, 16, og[4]), (23, 17, og[5]), (24, 19, og[4]), (23, 21, og[5]),
        (21, 22, og[4]), (19, 23, og[5]), (18, 25, og[4]), (19, 27, og[5]),
        (21, 28, og[4]), (24, 27, ch[5]), (25, 25, og[4]),
        # Flaming pearl in center-left
        (16, 20, rd[4]), (17, 20, og[5]), (16, 21, og[4]),
    ]
    for gx, gy, gcol in dragon_pts:
        c.px(gx, gy, gcol)
        c.px(gx + 1, gy, ch[5] if gcol == og[5] else og[3])

    # Hanging red-silk-padded wooden drum beater mallet on right post (x=39..43, y=22..32)
    c.vline(41, 23, 31, ch[6])
    c.ellipse(41.0, 31.0, 1.8, 1.8, rd[4])
    c.px(41, 30, wh[6])

    c.shadow_under(5, 43, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. mu-w04-frg-bnr (2x4 = 32x64, formClass C)
# Tall jade-finial hardwood banner pole flying a dramatic crimson-and-gold martial sect swallowtail flag.
# ---------------------------------------------------------------------------
def make_frg_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    sn = R["stone"]
    dw = R["darkwood"]
    wd = R["wood"]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    fl = R["foliage"]
    tl = R["teal"]

    # Heavy carved granite drum-pedestal flagpole anchor base on left (x=4..15, y=51..60)
    c.rect(4, 56, 15, 59, sn[2])
    c.hline(5, 14, 56, sn[5])
    c.rect(6, 51, 13, 56, sn[3])
    c.hline(6, 13, 51, sn[5])
    c.vline(7, 52, 55, sn[4])

    # Tall dark-rosewood banner pole with bronze collars & top horizontal yardarm (x=9..11, y=5..52)
    c.rect(9, 6, 11, 52, dw[3])
    c.vline(9, 6, 51, wd[5])
    for cy_ring in (18, 34, 48):
        c.hline(9, 11, cy_ring, og[4])
    # Top carved crossbar arm supporting flag (x=8..27, y=8..9)
    c.hline(7, 27, 8, ch[6])
    c.hline(7, 27, 9, wd[3])
    c.px(27, 8, og[5])

    # Carved emerald-jade spearhead finial & crimson yak-hair tassel at pole apex (x=8..12, y=1..7)
    c.poly([(10, 1), (8, 5), (10, 7), (12, 5)], fl[5])
    c.vline(10, 1, 6, fl[6])
    c.px(11, 5, tl[4])
    c.px(8, 6, rd[4])
    c.px(12, 6, rd[4])

    # Dramatic billowing crimson-and-gold martial sect swallowtail banner (x=12..28, y=10..48)
    for y in range(10, 48):
        wave = int(round(1.4 * math.sin((y - 10) / 4.8)))
        xl = 13 + (wave // 2)
        xr = 26 + wave
        # Twin swallowtail V-notch cut out from y=38..47!
        notch_half = max(0, (y - 37) // 2) if y >= 38 else 0
        mid_x = (xl + xr) // 2
        for x in range(xl, xr + 1):
            if y >= 38 and abs(x - mid_x) <= notch_half:
                continue
            is_border = (x <= xl + 1) or (x >= xr - 1) or (y <= 11) or (y >= 38 and abs(x - mid_x) == notch_half + 1)
            if is_border:
                # Serrated golden flame brocade border
                col = og[5] if (x + y) % 3 == 0 else og[4]
            else:
                # Rich crimson silk folds modulated by wind wave
                shade = (x - xl) + wave
                col = bk[4] if shade < 5 else (rd[3] if shade < 10 else rd[2])
            c.px(x, y, col)

    # Bold golden martial sect crest / sword-and-sun emblem embroidered in banner center (y=17..28)
    cx_b = 20
    c.ellipse_ring(cx_b, 22.0, 3.8, 3.8, og[4], steps=20)
    c.vline(cx_b, 17, 28, og[5])      # central golden sword glyph
    c.hline(cx_b - 2, cx_b + 2, 20, og[5])
    c.hline(cx_b - 2, cx_b + 2, 24, ch[7])
    c.px(cx_b, 22, ch[7])

    c.shadow_under(5, 18, 60, 61, sn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. mu-w04-frg-stl (2x4 = 32x64, formClass C)
# Weathered tall carved granite wuxia sword-intent monument stele etched with glowing gold calligraphy.
# ---------------------------------------------------------------------------
def make_frg_stl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    sn = R["stone"]
    kw = R["kawara"]
    ms = R["moss"]
    fl = R["foliage"]
    og = R["orange"]
    ch = R["cha"]
    ak = R["aka"]

    # Wide stepped granite lotus/tortoise plinth base (x=4..27, y=49..60)
    c.rect(4, 55, 27, 59, sn[2])
    c.hline(5, 26, 55, sn[5])
    c.rect(6, 50, 25, 55, sn[3])
    c.hline(6, 25, 50, sn[5])
    for lx in range(8, 25, 4):
        c.rect(lx, 51, lx + 2, 53, sn[4])  # carved lotus petal reliefs

    # Towering 3/4 weathered granite stele slab (x=8..23, y=6..50)
    # Left 3/4 side thickness plane (x=8..10, lit by top-left daylight!) + front tablet face (x=11..23)
    for y in range(13, 50):
        c.px(8, y, sn[5])
        c.px(9, y, sn[4])
        c.px(10, y, sn[5])
        for x in range(11, 24):
            tex = ((x * 7 + y * 5) % 13)
            col = sn[3] if tex < 8 else (sn[4] if tex == 8 else sn[2])
            c.px(x, y, col)

    # Sculpted arched dragon-crest stele cap (x=7..24, y=4..14) with ancient sword-cleave notch!
    c.ellipse(15.5, 11.0, 8.8, 6.2, sn[3])
    c.ellipse(14.8, 10.2, 7.6, 5.2, sn[5])
    # Carve dramatic diagonal ancient sword-slash cleave out of upper-right crown!
    for cy_cut in range(4, 12):
        cx_cut = 25 - (cy_cut - 4)
        c.hline(cx_cut, 26, cy_cut, None)
        c.px(cx_cut - 1, cy_cut, kw[5])
    # Intertwined dragon-scroll stone carving on stele crown
    c.rect(12, 8, 18, 12, kw[3])
    c.px(13, 9, sn[6])
    c.px(16, 9, sn[6])
    c.hline(8, 23, 13, sn[1])

    # Creeping emerald mountain moss patches clustered at base & weathered edge crevices
    moss_clusters = [
        (7, 48), (8, 49), (9, 49), (10, 48), (11, 49),
        (21, 47), (22, 48), (23, 49), (24, 50),
        (8, 27), (9, 28), (8, 29),
        (22, 21), (23, 22),
    ]
    for mx, my in moss_clusters:
        c.px(mx, my, ms[4] if (mx + my) % 2 == 0 else ms[2])
    c.px(8, 48, fl[5])
    c.px(22, 48, ms[5])

    c.shadow_under(5, 28, 60, 61, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Etched glowing golden sword-intent calligraphy & diagonal qi slash scar!
    # Diagonal golden sword-intent slash across tablet face
    c.line(21, 14, 12, 25, og[4])
    c.px(17, 19, ak[7])
    # Four bold vertical golden Wuxia calligraphy characters ("劍 意 通 神") down stele center (x=15..18)
    glyph_rows = [
        (16, [(15, 16), (17, 16), (16, 17), (15, 18), (18, 18), (16, 19)]),
        (23, [(15, 23), (16, 23), (17, 23), (16, 24), (15, 25), (17, 25), (16, 26)]),
        (31, [(15, 31), (18, 31), (16, 32), (17, 32), (15, 33), (17, 34), (18, 34)]),
        (39, [(16, 39), (15, 40), (17, 40), (16, 41), (15, 42), (18, 42), (16, 43)]),
    ]
    for _gy0, strokes in glyph_rows:
        for gx, gy in strokes:
            c.px(gx, gy, og[5] if (gx + gy) % 2 == 0 else ch[7])
    return c


# ---------------------------------------------------------------------------
# 8. mu-w04-frg-dmy (2x3 = 32x48, formClass B)
# Polished dark-rosewood traditional martial-arts Wing Chun wooden training dummy anchored to cross base.
# ---------------------------------------------------------------------------
def make_frg_dmy() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    ch = R["cha"]
    og = R["orange"]

    # 3/4 H-frame rosewood floor skids & upright suspension posts (x=4..27, y=12..44)
    for fx0 in (4, 23):
        # 3/4 Front-to-back floor skid beams (y=39..43)
        c.poly([(fx0, 42), (fx0 + 3, 38), (fx0 + 5, 38), (fx0 + 2, 43)], dw[3])
        c.line(fx0, 42, fx0 + 3, 38, wd[5])
        # Upright support frame posts (y=12..41)
        c.rect(fx0 + 1, 12, fx0 + 3, 41, dw[3])
        c.vline(fx0 + 1, 12, 40, wd[4])
        c.px(fx0 + 2, 12, ch[6])

    # Two springy horizontal mounting cross-slats passing through dummy trunk (y=15..16 & y=33..34)
    for cy_slat in (15, 33):
        c.hline(4, 27, cy_slat, ch[6])
        c.hline(4, 27, cy_slat + 1, sl[3])
        c.px(4, cy_slat, og[4])
        c.px(27, cy_slat, og[4])

    # Central polished cylindrical dark-rosewood Mok-In-Jang trunk suspended off ground (x=12..19, y=6..38)
    for y in range(7, 39):
        c.px(12, y, sl[3])
        c.px(13, y, sl[5])   # top-left sunlit rosewood sheen
        c.px(14, y, sl[4])
        c.px(15, y, wd[3])
        c.px(16, y, wd[3])
        c.px(17, y, dw[3])
        c.px(18, y, dw[2])
        c.px(19, y, dw[1])
    # 3/4 Circular flat woodgrain crown at top of trunk (y=5..7)
    c.ellipse(15.5, 6.5, 3.8, 1.5, ch[6])
    c.px(15, 6, sl[4])

    # Braided hemp-rope striking pad wrapped tightly around torso chest & mid-section (y=19..24)
    for ry in range(19, 25):
        for rx in range(12, 20):
            col = ch[7] if rx <= 14 else (ch[6] if rx <= 17 else ch[4])
            if (rx + ry) % 2 == 1 and rx >= 15:
                col = ch[5]
            c.px(rx, ry, col)

    # Three tapered wooden Wing Chun striking arms projecting forward in 3/4 perspective!
    # 1) Upper-left high arm: (13, 14) -> (7, 18)
    c.line(13, 14, 7, 18, ch[6])
    c.line(13, 15, 8, 19, sl[4])
    c.px(7, 18, ch[7])
    # 2) Upper-right high arm: (18, 14) -> (24, 18)
    c.line(18, 14, 24, 18, ch[6])
    c.line(18, 15, 23, 19, sl[3])
    c.px(24, 18, ch[7])
    # 3) Middle-center Bong-Sau striking arm: (15, 22) -> (10, 26)
    c.line(15, 22, 10, 26, ch[7])
    c.line(16, 23, 11, 27, sl[4])

    # Lower bent wooden knee/shin sweep leg jutting forward from y=30..40
    c.line(15, 30, 11, 34, sl[5])
    c.line(16, 30, 12, 34, dw[3])
    c.vline(11, 34, 40, ch[6])
    c.vline(12, 34, 40, sl[3])

    c.shadow_under(4, 28, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. mu-w04-frg-med (3x2 = 48x32, formClass B)
# Carved sandalwood martial-clinic table lined with celadon healing gourds, bronze mortar, and scrolls.
# ---------------------------------------------------------------------------
def make_frg_med() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    bk = R["brick"]
    sl = R["soil"]
    md = R["midori"]
    tl = R["teal"]
    fl = R["foliage"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    bl = R["blue"]

    # Lower sandalwood stretcher shelf & folded white clinic bandages underneath (x=7..40, y=23..28)
    c.rect(7, 24, 40, 26, dw[2])
    c.hline(7, 40, 24, wd[4])
    c.rect(12, 22, 19, 24, wh[5])  # folded linen bandages
    c.hline(12, 19, 22, wh[6])
    c.rect(28, 22, 34, 24, ch[5])  # dried herb bundle

    # Four carved red-sandalwood legs & pierced fretwork front apron (x=5..42, y=18..29)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 28, dw[3])
        c.vline(lx, 18, 28, bk[4])
    c.rect(7, 18, 40, 20, bk[2])
    for fx in range(10, 39, 5):
        c.px(fx, 19, og[4])

    # Distinct 3/4 red-sandalwood clinic tabletop (x=3..44, y=10..18)
    c.rect(3, 10, 44, 17, bk[2])
    c.rect(5, 11, 42, 16, sl[3])   # warm inlaid wood panel
    c.hline(4, 43, 10, bk[5])      # sunlit top-back rim
    c.vline(3, 10, 17, bk[4])
    c.hline(3, 44, 17, bk[4])      # crisp front bevel

    # --- Wuxia Martial-Clinic Props on 3/4 Tabletop ---
    # 1) Tall figure-eight celadon healing elixir gourd on left (청자 호리병, x=7..12, y=4..15)
    c.ellipse(9.5, 12.5, 2.8, 2.6, md[4])
    c.ellipse(9.0, 12.0, 1.8, 1.6, md[6])
    c.ellipse(9.5, 7.8, 1.9, 2.0, md[5])
    c.px(9, 7, md[7])              # celadon glaze specular highlight
    c.hline(8, 11, 10, rd[4])      # crimson silk waist cord + talisman ribbon
    c.px(12, 11, rd[3])
    c.rect(9, 4, 10, 5, rd[4])     # red stopper

    # 2) Second smaller jade-green pill gourd (x=14..18, y=7..15)
    c.ellipse(16.0, 13.0, 2.2, 2.0, tl[3])
    c.ellipse(16.0, 9.5, 1.4, 1.5, tl[4])
    c.px(15, 12, tl[5])
    c.px(16, 7, og[5])             # gold wax seal

    # 3) Antique bronze medicine mortar & pestle filled with crushed emerald spirit-herb (x=21..27, y=8..16)
    c.poly([(21, 11), (27, 11), (26, 15), (22, 15)], ch[4])
    c.hline(21, 27, 11, og[4])
    c.hline(22, 26, 12, fl[5])     # crushed spirit-herb inside mortar
    c.line(25, 11, 27, 8, ch[7])   # bronze pestle sticking up-right

    # 4) Blue-and-white porcelain Golden-Sore-Powder jar (금창약 단지, x=29..33, y=10..15)
    c.ellipse(31.0, 13.0, 2.2, 2.0, wh[5])
    c.px(30, 12, wh[6])
    c.hline(30, 32, 13, bl[3])     # cobalt blue wave band
    c.hline(30, 32, 10, rd[4])     # red cloth lid cover

    # 5) Tied acupoint & healing meridian bamboo/silk scrolls on right (x=35..42, y=10..16)
    c.rect(35, 12, 41, 13, ch[6])
    c.hline(35, 41, 12, ch[7])
    c.px(38, 12, rd[4])
    c.rect(36, 14, 42, 15, wh[5])
    c.px(39, 14, bl[3])

    c.shadow_under(5, 43, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. mu-w04-frg-yin (4x3 = 64x48, formClass C, decal=True)
# Flat inlaid marble-and-slate circular taiji yin-yang martial arena floor medallion.
# ---------------------------------------------------------------------------
def make_frg_yin() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    pv = R["pavement"]
    sn = R["stone"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    ch = R["cha"]

    # Flush inlaid 3/4 elliptical stone martial-arena Taiji medallion (decal=True -> NO standing shadow!)
    cx, cy = 31.5, 23.5
    rx_outer, ry_outer = 28.0, 20.5
    rx_taiji, ry_taiji = 19.2, 14.0

    for y in range(2, 46):
        for x in range(2, 62):
            nx = (x - cx) / rx_outer
            ny = (y - cy) / ry_outer
            d_outer = math.hypot(nx, ny)
            if d_outer > 1.0:
                continue

            tx = (x - cx) / rx_taiji
            ty = (y - cy) / ry_taiji
            d_taiji = math.hypot(tx, ty)

            if d_outer >= 0.92:
                # Flush outer granite curb ring with ashlar stone joints
                is_joint = (abs(x - 31) % 10 == 0) or (abs(y - 23) % 8 == 0)
                col = pv[1] if is_joint else (sn[4] if (nx + ny) < 0 else sn[2])
            elif d_taiji >= 1.05:
                # Carved Bagua octagonal/circular slate ring between curb and taiji
                ang = math.atan2(ny, nx)
                is_radial_seam = any(abs(ang - (-math.pi + i * math.pi / 4.0)) < 0.04 for i in range(9))
                col = pv[1] if is_radial_seam else (pv[3] if ((x + y) % 7 == 0) else pv[2])
            elif d_taiji > 0.98:
                # Flush inlaid antique bronze collar ring around Yin-Yang
                col = ch[5] if (nx + ny) < 0 else ch[3]
            else:
                # Exact mathematical S-curve Taiji Yin-Yang mosaic!
                # Upper sub-circle center (0, -0.49), radius 0.49; lower sub-circle center (0, +0.49), radius 0.49
                d_up = math.hypot(tx, ty + 0.49)
                d_dn = math.hypot(tx, ty - 0.49)
                if d_up < 0.16:
                    is_yang = False   # dark Yin eye inside upper Yang lobe
                elif d_dn < 0.16:
                    is_yang = True    # white Yang eye inside lower Yin lobe
                elif d_up < 0.49:
                    is_yang = True    # upper white Yang head
                elif d_dn < 0.49:
                    is_yang = False   # lower dark Yin head
                else:
                    is_yang = (tx < 0.0)  # left side white marble Yang, right side dark slate Yin

                # Subtle stone-slab masonry joint grid across arena floor so it reads as inlaid stone
                is_stone_seam = (x % 8 == 0) or (y % 6 == 0)
                if is_yang:
                    col = cw[2] if is_stone_seam else (wh[4] if (tx + ty) < -0.2 else cw[3])
                else:
                    col = kr[1] if is_stone_seam else (pv[1] if (tx + ty) < 0 else kr[2])
            c.px(x, y, col)

    # Inlay 8 bronze Bagua trigram bars around the Bagua ring (N, S, E, W, NW, NE, SW, SE)
    r_bagua_x, r_bagua_y = 23.6, 17.2
    for i in range(8):
        ang = -math.pi / 2.0 + i * (math.pi / 4.0)
        bx = int(round(cx + r_bagua_x * math.cos(ang)))
        by = int(round(cy + r_bagua_y * math.sin(ang)))
        if i % 2 == 0:
            # Horizontal/vertical 3-bar trigram motif
            if abs(math.cos(ang)) < 0.3:
                c.hline(bx - 2, bx + 2, by - 1, ch[5])
                c.hline(bx - 2, bx + 2, by + 1, ch[4])
                if i == 4:
                    c.px(bx, by + 1, pv[2])  # broken yin bar
            else:
                c.vline(bx - 1, by - 2, by + 2, ch[5])
                c.vline(bx + 1, by - 2, by + 2, ch[4])
                if i == 2:
                    c.px(bx + 1, by, pv[2])
        else:
            c.hline(bx - 1, bx + 1, by - 1, ch[5])
            c.hline(bx - 1, bx + 1, by + 1, ch[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w04-frg-kil", 3, 3, "Class B", make_frg_kil),
    ("mu-w04-frg-rck", 3, 3, "Class B", make_frg_rck),
    ("mu-w04-frg-anv", 2, 2, "Class B", make_frg_anv),
    ("mu-w04-frg-swd", 2, 3, "Class B", make_frg_swd),
    ("mu-w04-frg-drm", 3, 3, "Class B", make_frg_drm),
    ("mu-w04-frg-bnr", 2, 4, "Class C", make_frg_bnr),
    ("mu-w04-frg-stl", 2, 4, "Class C", make_frg_stl),
    ("mu-w04-frg-dmy", 2, 3, "Class B", make_frg_dmy),
    ("mu-w04-frg-med", 3, 2, "Class B", make_frg_med),
    ("mu-w04-frg-yin", 4, 3, "Class C (decal)", make_frg_yin),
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
    cell_w, cell_h = 340, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MU04 Murim Wuxia Sword Forge & Arena - Batch mu04_b01 Spirit Forge, 18-Arms Rack, Divine Jian & Drum (4x QA | murim-wuxia.json)",
        fill=(234, 239, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 33, 46, 255),
            outline=(65, 76, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 280
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 62, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 88, 106, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 88, 106, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(110, 124, 142, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(110, 124, 142, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(234, 239, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(164, 178, 194, 255))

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

    verify_against_catalog("mu04_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
