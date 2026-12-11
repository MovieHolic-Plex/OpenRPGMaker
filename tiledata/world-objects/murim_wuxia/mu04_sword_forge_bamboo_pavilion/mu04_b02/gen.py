#!/usr/bin/env python3
"""1-Pass pixel-art generator for MU04 batch mu04_b02.

World: murim_wuxia / Wave: mu04_sword_forge_bamboo_pavilion / Batch: mu04_b02
Title: 죽림 정자·고금·바둑·비급 서고·폭포 바위·향로 (10)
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
# 1. mu-w04-pav-qng (3x2 = 48x32, formClass B)
# Elegant dark-rosewood scholar table holding a seven-string guqin zither, bronze censer, and celadon cups.
# ---------------------------------------------------------------------------
def make_pav_qng() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    bk = R["brick"]
    ch = R["cha"]
    og = R["orange"]
    rd = R["red"]
    md = R["midori"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Rear recessed rosewood legs & lattice side stretchers (3/4 depth)
    for rlx in (8, 39):
        c.rect(rlx, 19, rlx + 1, 26, dw[2])

    # Carved front dark-rosewood scholar legs & pierced cloud-scroll waist apron (x=5..42, y=18..28)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 28, dw[3])
        c.vline(lx, 18, 27, wd[4])
        c.hline(lx - 1, lx + 3, 25, dw[2])  # Cloud-scroll foot bar
    c.rect(7, 18, 40, 20, dw[2])
    for fx in range(10, 39, 4):
        c.px(fx, 19, wd[4])

    # Elegant 3/4 dark-rosewood scholar table top with upturned scroll wings (x=2..45, y=9..18)
    c.rect(3, 10, 44, 17, dw[3])
    c.rect(5, 11, 42, 16, wd[3])   # warm polished rosewood center panel
    c.hline(4, 43, 10, wd[5])
    c.hline(3, 44, 17, wd[4])      # crisp front tabletop bevel
    # Upturned scroll-ear ends (翹頭案 style) at x=2..4 and x=43..45
    c.rect(2, 8, 4, 11, dw[4])
    c.px(2, 8, wd[5])
    c.rect(43, 8, 45, 11, dw[3])
    c.px(43, 8, wd[5])

    # --- Seven-String Guqin Zither (칠현금) Resting Across Left/Center Tabletop (x=6..31, y=10..16) ---
    # Classic waisted Zhongni-style lacquered guqin body
    c.rect(7, 11, 30, 15, dw[1])
    c.px(15, 11, wd[3])            # subtle upper waist indentation
    c.px(23, 11, wd[3])
    c.px(15, 15, wd[3])            # subtle lower waist indentation
    c.px(23, 15, wd[3])
    c.hline(8, 29, 11, bk[3])      # crimson-black lacquer bevel gleam
    c.vline(29, 11, 15, sl[4])     # rosewood bridge (岳山) on right head
    # Mother-of-pearl Hui pitch inlays along upper edge + fine silk strings!
    for hx in range(10, 28, 3):
        c.px(hx, 11, wh[6])
    c.hline(8, 28, 12, cw[5])
    c.hline(8, 28, 13, cw[4])
    c.hline(8, 28, 14, cw[5])
    # Hanging crimson silk guqin tassel draping over front-left lip (x=6..8, y=15..22)
    c.vline(7, 15, 21, rd[4])
    c.px(6, 21, rd[3])
    c.px(8, 20, rd[5])

    # --- Miniature Bronze Censer + Twin Celadon Teacups on Right Tabletop (x=33..42) ---
    # Mini bronze tripod censer (x=33..36, y=8..13)
    c.rect(33, 9, 36, 12, ch[5])
    c.hline(33, 36, 9, og[4])
    c.px(33, 13, ch[4])
    c.px(36, 13, ch[3])
    # Twin celadon teacups on small tray (x=37..42, y=12..15)
    c.rect(38, 12, 39, 13, md[6])
    c.px(38, 12, wh[6])
    c.rect(40, 14, 41, 15, md[5])
    c.px(40, 14, md[7])

    c.shadow_under(5, 43, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE subtle fragrant white incense wisp rising above mini censer!
    c.px(34, 7, cw[4])
    c.px(35, 6, wh[5])
    c.px(34, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. mu-w04-pav-go (3x2 = 48x32, formClass B)
# Carved pale-stone garden Weiqi go-game table set with inlaid grid, bamboo bowls, and twin stone stools.
# ---------------------------------------------------------------------------
def make_pav_go() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    sn = R["stone"]
    cw = R["coolwhite"]
    wh = R["white"]
    kr = R["kuro"]
    ch = R["cha"]
    og = R["orange"]

    # Twin carved barrel-shaped stone garden drum stools flanking left (x=3..11) & right (x=36..44)
    for sx0 in (3, 36):
        scx = sx0 + 4.0
        # Curved stone drum body (y=16..27)
        for y in range(16, 28):
            bulge = 1 if 19 <= y <= 24 else 0
            for x in range(sx0 + 1 - bulge, sx0 + 8 + bulge):
                nx = x - sx0
                col = sn[5] if nx <= 2 else (sn[4] if nx <= 5 else sn[2])
                if y in (18, 25) and (x % 2 == 0):
                    col = cw[5]  # carved boss studs around stone drum stool
                elif 20 <= y <= 23 and nx in (3, 5):
                    col = sn[1]  # pierced stone window relief
                c.px(x, y, col)
        # 3/4 Circular pale-stone seat top (cy=16.0, rx=4.0, ry=1.8)
        c.ellipse(scx, 16.0, 4.0, 1.8, cw[4])
        c.ellipse(scx - 0.5, 15.7, 2.8, 1.1, wh[6])

    # Central carved pale-stone pedestal Weiqi Go table (x=13..34, y=8..28)
    # Fluted stone pedestal column & stepped lotus base (x=18..29, y=18..28)
    c.rect(17, 26, 30, 28, sn[3])
    c.hline(18, 29, 26, sn[5])
    c.rect(20, 18, 27, 26, sn[3])
    c.vline(21, 19, 25, sn[5])
    c.vline(23, 19, 25, sn[2])
    c.vline(25, 19, 25, sn[4])

    # Thick 3/4 chiseled pale-granite octagonal tabletop (x=13..34, y=8..18)
    c.rect(13, 9, 34, 18, sn[3])
    c.rect(14, 8, 33, 16, cw[4])
    c.hline(15, 32, 8, wh[6])
    c.hline(14, 33, 17, sn[4])
    c.hline(14, 33, 18, sn[2])

    # Inlaid warm-stone / golden-wood 3/4 Weiqi board grid (x=18..29, y=9..15)
    c.rect(18, 9, 29, 15, ch[6])
    for gx in range(19, 29, 2):
        c.vline(gx, 9, 15, ch[4])
    for gy in range(10, 15, 2):
        c.hline(18, 29, gy, ch[4])

    # Mid-game black (kuro[0]) & white (white[6]) Weiqi stones placed across intersections!
    for bx, by in ((19, 10), (21, 10), (23, 12), (25, 12), (25, 14), (20, 13)):
        c.px(bx, by, kr[0])
    for wx, wy in ((21, 12), (23, 10), (27, 11), (22, 14), (26, 13), (24, 11)):
        c.px(wx, wy, wh[6])

    # Twin round golden-bamboo Go-stone bowls resting on opposing corners of tabletop
    c.rect(15, 9, 17, 11, ch[5])
    c.px(15, 9, og[5])
    c.px(16, 9, kr[0])   # open black-stone bowl
    c.rect(30, 13, 32, 15, ch[5])
    c.px(30, 13, og[5])
    c.px(31, 13, wh[6])  # open white-stone bowl

    c.shadow_under(3, 12, 28, 29, sn[1])
    c.shadow_under(16, 31, 28, 29, sn[1])
    c.shadow_under(36, 45, 28, 29, sn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. mu-w04-pav-shf (3x3 = 48x48, formClass B)
# Tall carved red-sandalwood wuxia library scroll cabinet packed with silk-bound martial manuals and scrolls.
# ---------------------------------------------------------------------------
def make_pav_shf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    bl = R["blue"]
    nv = R["navy"]
    fl = R["foliage"]
    md = R["midori"]
    wh = R["white"]

    # Tall 3/4 red-sandalwood Jingge library cabinet outer body & feet (x=5..42, y=3..45)
    c.rect(6, 8, 41, 43, dw[2])
    c.rect(6, 43, 9, 45, bk[3])
    c.rect(38, 43, 41, 45, bk[2])

    # 3/4 Top red-sandalwood cornice deck + carved golden cloud crest & scroll jar on top (x=4..43, y=3..9)
    c.rect(5, 4, 42, 9, bk[3])
    c.hline(6, 41, 4, bk[5])
    c.vline(5, 4, 9, bk[4])
    c.hline(4, 43, 9, bk[4])
    c.hline(4, 43, 10, dw[1])
    # Central carved golden-dragon pediment plaque at crown (x=19..28, y=2..5)
    c.rect(19, 3, 28, 5, bk[4])
    c.hline(20, 27, 2, og[5])
    c.hline(21, 26, 4, og[4])
    # Celadon scroll cylinder jar on top-left corner (x=9..13, y=2..6)
    c.rect(9, 4, 12, 6, md[5])
    c.px(10, 2, ch[7])
    c.px(11, 3, wh[6])

    # Outer carved vermilion-sandalwood stiles & 3 shelf tiers (x=6..41, y=11..35)
    c.rect(8, 11, 39, 34, dw[0])  # deep recessed dark shelf shadow
    c.vline(6, 11, 42, bk[4])
    c.vline(7, 11, 42, bk[3])
    c.vline(40, 11, 42, bk[3])
    c.vline(41, 11, 42, bk[2])
    # Vertical bay dividers (3 bays: left x=8..17, center x=19..28, right x=30..39)
    c.vline(18, 11, 34, bk[3])
    c.vline(29, 11, 34, bk[3])
    # Horizontal shelf planks
    for sy in (18, 26, 34):
        c.hline(8, 39, sy, bk[4])
        c.hline(8, 39, sy + 1, dw[2])

    # --- Tier 1 (y=12..17): Rolled silk & golden-bamboo secret scrolls in honeycomb racks ---
    scroll_cols = [ch[7], og[5], wh[6], md[6], rd[4], ch[6]]
    for idx_s, sx in enumerate((9, 12, 15, 20, 23, 26, 31, 34, 37)):
        for sy_r in (13, 16):
            scol = scroll_cols[(idx_s + sy_r) % len(scroll_cols)]
            c.rect(sx, sy_r, sx + 1, sy_r + 1, scol)
            c.px(sx + 1, sy_r + 1, rd[3] if idx_s % 2 == 0 else og[4])

    # --- Tier 2 (y=20..25): Thread-stitched indigo Wuxia secret manuals + center jade seal box ---
    # Left bay upright indigo manuals with crisp white vertical title strips!
    for mx in (9, 11, 13, 15):
        c.rect(mx, 20, mx + 1, 25, bl[3] if mx % 4 == 1 else nv[3])
        c.vline(mx, 21, 23, wh[6])
    # Center Bogujia display niche: glowing emerald-jade sword-manual casket (x=21..26, y=21..25)
    c.rect(21, 22, 26, 25, fl[4])
    c.hline(21, 26, 22, fl[6])
    c.px(23, 23, og[5])
    # Right bay flat-stacked stitched manuals (x=31..38, y=21..25)
    c.hline(31, 38, 25, bl[3])
    c.hline(31, 38, 24, wh[5])
    c.hline(32, 37, 23, rd[3])
    c.hline(32, 37, 22, wh[6])

    # --- Tier 3 (y=28..33): Upright bamboo slip bundles & silk-wrapped scripture tomes ---
    for bx in (9, 12, 15):
        c.rect(bx, 28, bx + 1, 33, ch[6])
        c.px(bx, 30, rd[4])
    for mx in (20, 22, 24, 26):
        c.rect(mx, 28, mx + 1, 33, bl[4] if mx % 4 == 0 else bk[4])
        c.px(mx, 29, wh[6])
    c.rect(31, 29, 38, 33, ch[5])
    c.hline(31, 38, 29, ch[7])
    c.vline(34, 29, 33, rd[4])

    # Lower double-door carved red-sandalwood cabinet base + round golden brass moon-lock (y=36..42)
    c.rect(8, 36, 23, 42, bk[2])
    c.frame(9, 37, 22, 41, bk[3])
    c.rect(24, 36, 39, 42, bk[2])
    c.frame(25, 37, 38, 41, bk[3])
    c.ellipse(23.5, 39.0, 2.4, 2.4, og[4])
    c.px(23, 38, og[5])
    c.px(23, 39, dw[1])
    c.px(24, 39, dw[1])

    c.shadow_under(6, 42, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. mu-w04-pav-inc (2x3 = 32x48, formClass B)
# Ornate patinated bronze tripod temple incense cauldron curling pale fragrant smoke above carved plinth.
# ---------------------------------------------------------------------------
def make_pav_inc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    sn = R["stone"]
    md = R["midori"]
    ch = R["cha"]
    og = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Octagonal carved bluestone temple plinth (x=5..26, y=38..45)
    c.rect(5, 41, 26, 44, sn[2])
    c.rect(6, 38, 25, 41, sn[4])
    c.hline(7, 24, 38, sn[5])
    for lx in (8, 13, 18, 22):
        c.px(lx, 40, sn[2])

    # Three sculpted bronze lion-leg tripod feet resting on stone plinth (y=30..39)
    # Center rear/front legs: left (x=8..10), center-front (x=15..16), right (x=21..23)
    c.rect(8, 30, 10, 38, md[3])
    c.vline(8, 30, 38, ch[5])
    c.rect(21, 30, 23, 38, md[2])
    c.vline(21, 30, 38, md[4])
    c.rect(15, 31, 16, 39, ch[4])
    c.vline(15, 31, 39, og[4])

    # Twin upright S-curved bronze cauldron ear-handles (x=4..7 & x=24..27, y=17..25)
    c.frame(4, 18, 7, 24, ch[5])
    c.px(4, 18, og[5])
    c.frame(24, 18, 27, 24, ch[4])
    c.px(27, 18, md[5])

    # Globular patinated-bronze cauldron belly with Taotie cloud-scroll & gold bosses (x=7..24, y=19..32)
    for y in range(19, 32):
        dy = (y - 25.0) / 7.0
        hw = int(round(8.8 * math.sqrt(max(0.2, 1.0 - dy * dy * 0.75))))
        for x in range(16 - hw, 16 + hw):
            nx = (x - (16 - hw)) / max(1, 2 * hw)
            # Blend antique bronze (cha) with patinated verdigris celadon (midori)
            if y in (24, 25) and (x % 3 == 0):
                col = og[4] if nx < 0.65 else ch[4]  # embossed golden Taotie band
            else:
                col = md[5] if nx < 0.25 else (md[4] if nx < 0.5 else (ch[4] if nx < 0.75 else md[2]))
            c.px(x, y, col)
    # Rim collar of bronze cauldron (y=19..20)
    c.hline(8, 23, 19, og[4])
    c.hline(7, 24, 20, ch[5])

    # Pierced domed bronze censer lid crowned by a sculpted standing crane finial (x=9..22, y=9..19)
    c.ellipse(15.5, 17.5, 6.8, 3.4, md[4])
    c.ellipse(15.0, 17.0, 5.5, 2.5, ch[5])
    # Sculpted bronze-and-silver crane standing atop censer dome (x=14..18, y=9..14)
    c.vline(15, 11, 14, ch[6])
    c.poly([(14, 12), (17, 10), (18, 12)], wh[5])  # crane wings
    c.px(15, 9, wh[6])                              # crane head
    c.px(16, 9, og[5])                              # golden beak

    c.shadow_under(5, 27, 45, 46, sn[1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW & INCENSE SMOKE: Warm glowing ember slits + S-curling pale fragrant smoke!
    for ex in (12, 15, 19):
        c.px(ex, 17, og[5])
    smoke_pts = [
        (13, 14, cw[3]), (12, 12, cw[4]), (13, 10, wh[5]),
        (16, 7, cw[4]), (17, 5, wh[5]), (15, 4, wh[6]), (14, 2, cw[5]), (16, 1, wh[5]),
        (19, 13, cw[3]), (20, 11, cw[4]), (19, 9, wh[5]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 5. mu-w04-pav-lnt (2x3 = 32x48, formClass B)
# Tall carved rosewood palace floor lantern framed with warm glowing silk panels and red tassels.
# ---------------------------------------------------------------------------
def make_pav_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    ak = R["aka"]
    wh = R["white"]

    # Cross-footed carved rosewood floor pedestal & tall central stand post (x=7..24, y=24..45)
    c.rect(7, 42, 24, 44, dw[3])
    c.hline(8, 23, 42, bk[4])
    c.rect(11, 39, 20, 42, dw[2])
    c.hline(11, 20, 39, wd[4])
    # Diagonal carved spandrel struts bracing lower pole (y=36..41)
    c.line(14, 35, 10, 41, bk[3])
    c.line(17, 35, 21, 41, dw[3])
    # Slender rosewood stand post (x=14..17, y=24..40)
    c.rect(14, 24, 17, 40, dw[3])
    c.vline(14, 24, 39, bk[4])
    c.hline(13, 18, 32, og[4])  # gold mid-ring

    # Long central crimson silk tassel hanging beneath hexagonal lantern box (x=15..16, y=25..31)
    c.px(15, 25, og[5])
    c.vline(15, 26, 30, rd[4])
    c.vline(16, 26, 29, rd[3])

    # Hexagonal carved rosewood palace lantern cage (x=6..25, y=3..25)
    # Lower carved lotus petal tray (x=8..23, y=22..24)
    c.rect(8, 22, 23, 24, bk[3])
    c.hline(7, 24, 22, bk[5])

    # Vertical rosewood corner mullions framing 3 hexagonal 3/4 silk windows (y=10..22)
    c.rect(7, 10, 24, 22, dw[3])
    for vx in (7, 12, 19, 24):
        c.vline(vx, 10, 22, bk[4] if vx < 19 else dw[3])

    # Sweeping upturned hexagonal pagoda lantern roof & golden gourd finial (x=3..28, y=2..10)
    c.poly([(3, 10), (12, 5), (19, 5), (28, 10)], dw[3])
    c.line(4, 9, 13, 5, bk[5])    # sunlit left pagoda ridge
    c.line(15, 5, 15, 9, bk[4])   # center hexagonal roof rib
    c.line(18, 5, 27, 9, bk[3])   # right pagoda ridge
    c.hline(3, 28, 10, og[4])     # gilded eave trim
    # Upturned dragon-horn eave tips at x=3, x=28
    c.px(3, 9, og[5])
    c.px(28, 9, og[5])
    # Top golden gourd spire finial (x=14..17, y=2..5)
    c.rect(14, 3, 17, 5, og[4])
    c.px(15, 2, og[5])

    # Hanging crimson silk tassels dripping from left & right upturned eaves (x=4, x=27, y=11..17)
    for tx in (4, 27):
        c.px(tx, 11, og[5])
        c.vline(tx, 12, 16, rd[4])

    c.shadow_under(7, 25, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Warm golden-silk palace lantern panels illuminated from within!
    # Left 3/4 angled silk panel (x=8..11, y=11..21)
    c.rect(8, 11, 11, 21, ak[6])
    c.vline(9, 12, 20, ch[7])
    # Center main front silk panel (x=13..18, y=11..21) with glowing candle core & red plum-branch motif!
    c.rect(13, 11, 18, 21, ch[7])
    c.rect(14, 13, 17, 19, ak[7])
    c.px(15, 16, wh[6])
    c.px(16, 16, wh[6])
    c.px(14, 14, rd[4])  # delicate red plum blossom painted on silk
    c.px(17, 18, rd[3])
    # Right 3/4 shaded warm silk panel (x=20..23, y=11..21)
    c.rect(20, 11, 23, 21, og[4])
    c.vline(21, 12, 20, ak[6])
    return c


# ---------------------------------------------------------------------------
# 6. mu-w04-pav-bmb (3x5 = 48x80, formClass C)
# CRITICAL FOLIAGE: Tall cluster of slender jointed jade wuxia bamboo culms crowned with
# serrated feathery organic leaf sprays — ZERO smooth ovals!
# ---------------------------------------------------------------------------
def draw_bamboo_spray(
    c: Canvas, ox: int, oy: int, blades: list[tuple[int, int, RGBA, RGBA]]
) -> None:
    """Draw a jagged feathery fan of pointed individual lancet bamboo blades (NO ellipses!)."""
    for dx, dy, col_main, col_tip in blades:
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            t = i / steps
            px_x = int(round(ox + dx * t))
            px_y = int(round(oy + dy * t))
            c.px(px_x, px_y, col_tip if t > 0.68 else col_main)
            # Mid-blade lancet widening (1px tooth at 25%..60% length -> crisp serrated leaf blade)
            if 0.25 <= t <= 0.60:
                if abs(dx) >= abs(dy):
                    c.px(px_x, px_y + 1, col_main)
                else:
                    c.px(px_x + (1 if dx >= 0 else -1), px_y, col_main)


def make_pav_bmb() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    fl = R["foliage"]
    gr = R["green"]
    ms = R["moss"]
    sn = R["stone"]
    kw = R["kawara"]
    ch = R["cha"]

    # Rugged angular cliffside bluestone rocks & mossy earth anchoring bamboo roots (x=7..40, y=67..76)
    c.poly([(8, 75), (12, 69), (20, 68), (25, 72), (22, 76)], sn[3])
    c.poly([(12, 69), (19, 68), (18, 71), (11, 72)], sn[5])  # sunlit rock facet
    c.poly([(24, 74), (30, 68), (38, 70), (40, 75), (27, 76)], kw[3])
    c.poly([(30, 68), (37, 70), (35, 72), (29, 71)], sn[4])
    # Pointed young golden-jade bamboo shoots sprouting beside rocks (x=10..12 & x=36..38, y=67..74)
    c.poly([(10, 74), (11, 67), (13, 74)], ch[6])
    c.px(11, 68, fl[5])
    c.poly([(36, 74), (37, 68), (39, 74)], ch[5])
    c.px(37, 69, fl[5])
    # Moss tufts between roots (individual pixel clusters, no ovals)
    for mx, my in ((15, 73), (16, 74), (23, 73), (24, 74), (32, 74), (33, 73)):
        c.px(mx, my, ms[3] if mx % 2 == 0 else fl[3])

    # --- 1) Deep Background Shadow Bamboo Culms & Feathery Sprays (3 culms) ---
    bg_culms = [
        (16, 14, 71, -0.04),
        (24, 9, 72, 0.02),
        (31, 15, 71, 0.05),
    ]
    for bx0, y_top, y_bot, sway in bg_culms:
        for y in range(y_top, y_bot + 1):
            t = (y_bot - y) / max(1, y_bot - y_top)
            cx_s = int(round(bx0 + sway * (y_bot - y) * t * 1.4))
            is_node = (y - y_bot) % 8 == 0
            c.px(cx_s, y, fl[3] if is_node else fl[2])
            c.px(cx_s + 1, y, fl[1] if is_node else fl[0])

    # Deep background serrated lancet leaf sprays (dark cool jade fl[1..3])
    bg_sprays = [
        (15, 14, [(-7, -3, fl[1], fl[2]), (-8, 2, fl[1], fl[2]), (-5, 5, fl[0], fl[1]), (5, -4, fl[1], fl[2])]),
        (24, 10, [(-6, -5, fl[1], fl[3]), (0, -7, fl[2], fl[3]), (7, -4, fl[1], fl[2]), (8, 2, fl[0], fl[2])]),
        (32, 16, [(7, -3, fl[1], fl[2]), (9, 2, fl[1], fl[2]), (6, 6, fl[0], fl[1]), (-5, -3, fl[1], fl[2])]),
        (17, 29, [(-8, -2, fl[1], fl[2]), (-7, 3, fl[0], fl[2]), (-4, 6, fl[0], fl[1])]),
        (31, 31, [(8, -1, fl[1], fl[2]), (7, 4, fl[0], fl[2]), (4, 6, fl[0], fl[1])]),
    ]
    for ox, oy, bspec in bg_sprays:
        draw_bamboo_spray(c, ox, oy, bspec)

    # --- 2) Foreground Sunlit Jointed Jade Bamboo Culms (4 slender jointed stalks) ---
    fg_culms = [
        (12, 18, 73, -2.5),  # left leaning culm
        (19, 10, 74, -1.0),  # tall center-left culm
        (27, 12, 74, 1.2),   # tall center-right culm
        (34, 20, 73, 2.6),   # right leaning culm
    ]
    for fx0, y_top, y_bot, tip_dx in fg_culms:
        for y in range(y_top, y_bot + 1):
            t = (y_bot - y) / max(1, y_bot - y_top)
            cx_s = int(round(fx0 + tip_dx * (t ** 1.35)))
            is_node = (y - y_bot) % 7 == 0
            if is_node:
                # Crisp projecting bamboo joint ring!
                c.px(cx_s - 1, y, fl[6])
                c.px(cx_s, y, ch[7])
                c.px(cx_s + 1, y, fl[3])
            else:
                c.px(cx_s, y, fl[5] if y < 42 else fl[4])
                c.px(cx_s + 1, y, fl[3] if y < 42 else fl[2])
                if y > 52:
                    c.px(cx_s - 1, y, fl[5])  # slightly thicker basal culm internodes
            # Diagonal fine bamboo twig shooting off select nodes
            if is_node and y_top + 6 <= y <= 52:
                dir_x = -1 if fx0 < 24 else 1
                c.line(cx_s, y, cx_s + dir_x * 4, y - 3, fl[4])

    # --- 3) Foreground & Crown Serrated Feathery Lancet Bamboo Leaf Sprays (fl[3..6], gr[3..5]) ---
    fg_sprays = [
        # High wind-swept crown sprays (y=3..18)
        (18, 9, [(-7, -4, fl[5], fl[6]), (-9, 1, fl[4], fl[6]), (-5, -6, fl[5], gr[5]), (4, -6, fl[4], fl[5]), (-4, 4, fl[3], fl[4])]),
        (25, 8, [(-4, -5, fl[5], fl[6]), (2, -6, fl[5], gr[5]), (8, -3, fl[4], fl[5]), (7, 2, fl[3], fl[5]), (-5, 2, fl[4], fl[5])]),
        (28, 13, [(8, -4, fl[4], fl[6]), (10, 1, fl[4], fl[5]), (6, 5, fl[3], fl[4]), (3, -6, fl[5], fl[6])]),
        (10, 17, [(-7, -3, fl[5], fl[6]), (-8, 2, fl[4], fl[5]), (-5, 6, fl[3], fl[5]), (-2, -6, fl[5], gr[5])]),
        (36, 19, [(8, -3, fl[4], fl[5]), (9, 2, fl[3], fl[5]), (6, 6, fl[3], fl[4]), (3, -5, fl[4], fl[6])]),
        # Mid-canopy layered feathery sprays (y=22..40) — leaving airy gaps so culm joints show through!
        (14, 24, [(-8, -2, fl[5], fl[6]), (-9, 3, fl[4], fl[5]), (-5, 6, fl[3], fl[4]), (4, -3, fl[4], fl[5])]),
        (22, 21, [(-6, 3, fl[4], fl[6]), (5, -2, fl[5], fl[6]), (7, 3, fl[3], fl[5]), (2, 6, fl[3], fl[4])]),
        (33, 27, [(8, -2, fl[4], fl[5]), (9, 3, fl[3], fl[5]), (5, 7, fl[2], fl[4]), (-4, 2, fl[3], fl[4])]),
        (9, 33, [(-6, -2, fl[5], fl[6]), (-7, 3, fl[4], fl[5]), (-4, 6, fl[3], fl[4])]),
        (21, 35, [(-6, -2, fl[4], fl[6]), (-5, 4, fl[3], fl[5]), (5, 3, fl[3], fl[4])]),
        (38, 36, [(7, -1, fl[4], fl[5]), (6, 4, fl[3], fl[4]), (3, 6, fl[2], fl[3])]),
        # Lower node accent sprigs (y=44..54)
        (10, 46, [(-6, 1, fl[4], fl[6]), (-5, 5, fl[3], fl[5]), (-2, -3, fl[5], fl[6])]),
        (37, 48, [(6, 1, fl[3], fl[5]), (5, 5, fl[2], fl[4]), (2, -3, fl[4], fl[5])]),
    ]
    for ox, oy, bspec in fg_sprays:
        draw_bamboo_spray(c, ox, oy, bspec)

    c.shadow_under(8, 41, 76, 77, sn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. mu-w04-pav-pin (4x4 = 64x64, formClass C)
# CRITICAL FOLIAGE: Dramatic twisted cliffside martial-peak pine tree with layered irregular
# dark-needle cloud pads and gnarled roots — ZERO smooth ovals / ZERO ellipse() calls!
# ---------------------------------------------------------------------------
def draw_pine_cloud_pad(
    c: Canvas, cx: int, y_base: int, spikes: list[tuple[int, int, int]]
) -> None:
    """Sculpt an irregular Huangshan pine needle cloud-pad from jagged vertical/diagonal needle tufts.

    `spikes` is a list of `(dx, top_rise, bot_drop)` columns creating serrated needle tips along top/sides
    and notched irregular shadows along the flat-ish cloud-pad underside — NEVER a smooth oval!
    """
    fl = R["foliage"]
    ms = R["moss"]
    gr = R["green"]
    min_dx = min(s[0] for s in spikes)
    max_dx = max(s[0] for s in spikes)
    span = max(1, max_dx - min_dx)

    for dx, top_rise, bot_drop in spikes:
        x = cx + dx
        nx = (dx - min_dx) / span
        y0 = y_base - top_rise
        y1 = y_base + bot_drop
        for y in range(y0, y1 + 1):
            if y == y0:
                # Jagged protruding needle tip!
                col = fl[6] if nx < 0.48 else (fl[5] if nx < 0.78 else ms[4])
            elif y <= y0 + 1:
                col = fl[5] if nx < 0.42 else (gr[3] if nx < 0.72 else fl[3])
            elif y >= y1:
                # Deep cool pine shadow along notched underside
                col = fl[0] if nx > 0.35 else fl[1]
            elif y == y1 - 1:
                col = fl[1] if ((x + y) % 2 == 0) else fl[2]
            else:
                # Textured needle tuft interior
                tuft = (x * 3 + y * 5) % 7
                if nx < 0.35:
                    col = fl[4] if tuft < 3 else (fl[3] if tuft < 6 else ms[3])
                elif nx < 0.70:
                    col = fl[3] if tuft < 4 else (fl[2] if tuft < 6 else fl[4])
                else:
                    col = fl[2] if tuft < 4 else fl[1]
            c.px(x, y, col)

    # Add splayed diagonal side-needle whiskers on left & right fringes so pad edges are bristly!
    lx = cx + min_dx
    rx = cx + max_dx
    c.line(lx, y_base - 1, lx - 2, y_base - 3, fl[5])
    c.line(lx, y_base, lx - 3, y_base, fl[4])
    c.line(rx, y_base - 1, rx + 2, y_base - 3, fl[3])
    c.line(rx, y_base, rx + 3, y_base + 1, fl[2])


def make_pav_pin() -> Canvas:
    c = Canvas(4, 4)  # 64x64 (ZERO ellipse calls!)
    ink = R["ink"][0]
    sn = R["stone"]
    kw = R["kawara"]
    ms = R["moss"]
    dw = R["darkwood"]
    wd = R["wood"]
    sl = R["soil"]
    bk = R["brick"]
    ch = R["cha"]

    # Craggy angular cliffside mountain rock outcrop at base (x=15..56, y=47..60)
    c.poly([(15, 58), (20, 50), (34, 47), (51, 49), (56, 56), (52, 60), (20, 60)], sn[2])
    c.poly([(20, 50), (34, 47), (38, 51), (23, 53)], sn[5])   # sunlit top cliff shelf
    c.poly([(17, 57), (23, 53), (33, 53), (30, 59)], sn[4])   # left angular crag
    c.poly([(38, 51), (51, 49), (55, 56), (40, 59)], kw[2])   # right shaded cliff face
    c.line(33, 52, 31, 59, kw[1])
    c.line(43, 50, 45, 58, kw[1])
    for mx, my in ((24, 52), (25, 52), (36, 49), (37, 50), (47, 51)):
        c.px(mx, my, ms[4])

    # Rear recessed dark pine needle cloud pad behind upper trunk (cx=35, y_base=17)
    rear_pad = [
        (-8, 2, 1), (-7, 4, 1), (-6, 3, 2), (-5, 5, 1), (-4, 4, 1), (-3, 6, 2),
        (-2, 5, 1), (-1, 6, 1), (0, 4, 2), (1, 6, 1), (2, 5, 1), (3, 3, 2),
        (4, 5, 1), (5, 4, 1), (6, 3, 1), (7, 2, 1),
    ]
    draw_pine_cloud_pad(c, 35, 17, rear_pad)

    # --- Gnarled, Twisted Ancient Wuxia Cliff-Pine Trunk, Exposed Roots & Crooked Branches ---
    # Exposed roots gripping cliff rock (x=22..45, y=46..56)
    c.line(35, 47, 25, 53, sl[4])
    c.line(35, 48, 26, 54, wd[3])
    c.line(38, 47, 45, 53, dw[3])
    c.line(37, 48, 36, 55, wd[2])

    # Dramatic S-curving scaly red-bark pine trunk:
    # Sweeps from (36, 48) -> left elbow (23, 36) -> right shoulder (33, 22) -> crown fork (28, 12)
    trunk_centerline = [
        (36, 48, 3), (34, 46, 3), (31, 44, 3), (28, 42, 3), (25, 39, 3),
        (23, 36, 3), (24, 33, 3), (26, 30, 2), (29, 27, 2), (32, 24, 2),
        (33, 21, 2), (31, 18, 2), (29, 15, 2), (27, 12, 1),
    ]
    for tx, ty, hw in trunk_centerline:
        for dx in range(-hw, hw + 1):
            for dy in (-1, 0, 1):
                # Scaly red-pine bark texture (soil + brick + darkwood)
                is_scale = ((tx + dx + ty + dy) % 3 == 0)
                if dx < 0:
                    bcol = sl[4] if is_scale else bk[3]
                elif dx == 0:
                    bcol = wd[3] if is_scale else bk[2]
                else:
                    bcol = dw[2] if is_scale else dw[3]
                c.px(tx + dx, ty + dy, bcol)

    # Exposed crooked pine branches reaching out to support separated cloud pads + bleached deadwood Jin!
    # Left mid-lower bough -> (13, 30)
    c.line(23, 35, 16, 31, sl[4])
    c.line(23, 36, 14, 32, dw[3])
    # Left upper bough -> (15, 20)
    c.line(28, 26, 17, 20, sl[4])
    c.line(28, 27, 17, 21, wd[3])
    # Sweeping cascading cliff-side right bough -> (47, 26) & lower cascade -> (50, 37)
    c.line(33, 22, 46, 25, wd[4])
    c.line(33, 23, 46, 26, dw[3])
    c.line(41, 25, 49, 36, wd[3])
    c.line(40, 26, 48, 37, dw[2])
    # Bleached deadwood Jin snag jutting starkly from bend at (21, 37) -> (17, 40)
    c.line(22, 37, 18, 40, ch[7])
    c.px(17, 41, ch[6])

    # --- 5 Separated Irregular Serrated Needle Cloud Pads (with open sky & trunk showing between!) ---
    # Pad 1: High windswept crown cloud pad (cx=26, y_base=11)
    crown_spikes = [
        (-10, 1, 1), (-9, 3, 1), (-8, 5, 1), (-7, 4, 2), (-6, 6, 1), (-5, 5, 1),
        (-4, 7, 1), (-3, 6, 2), (-2, 8, 1), (-1, 6, 1), (0, 7, 1), (1, 5, 2),
        (2, 6, 1), (3, 5, 1), (4, 7, 1), (5, 4, 2), (6, 5, 1), (7, 3, 1),
        (8, 4, 1), (9, 2, 1), (10, 1, 1),
    ]
    draw_pine_cloud_pad(c, 26, 11, crown_spikes)

    # Pad 2: Upper-left horizontal needle cloud pad (cx=15, y_base=20)
    uleft_spikes = [
        (-8, 1, 1), (-7, 3, 1), (-6, 4, 1), (-5, 3, 2), (-4, 5, 1), (-3, 4, 1),
        (-2, 6, 1), (-1, 4, 2), (0, 5, 1), (1, 4, 1), (2, 3, 1), (3, 4, 2),
        (4, 3, 1), (5, 2, 1), (6, 1, 1),
    ]
    draw_pine_cloud_pad(c, 15, 20, uleft_spikes)

    # Pad 3: Far-right reaching martial-cliff bough pad (cx=47, y_base=25)
    uright_spikes = [
        (-9, 2, 1), (-8, 4, 1), (-7, 3, 2), (-6, 5, 1), (-5, 4, 1), (-4, 6, 1),
        (-3, 5, 2), (-2, 6, 1), (-1, 4, 1), (0, 5, 2), (1, 6, 1), (2, 4, 1),
        (3, 5, 1), (4, 3, 2), (5, 4, 1), (6, 2, 1), (7, 3, 1), (8, 1, 1),
    ]
    draw_pine_cloud_pad(c, 47, 25, uright_spikes)

    # Pad 4: Lower-left projecting cloud pad (cx=12, y_base=31)
    lleft_spikes = [
        (-7, 1, 1), (-6, 3, 1), (-5, 4, 2), (-4, 3, 1), (-3, 5, 1), (-2, 4, 1),
        (-1, 5, 2), (0, 3, 1), (1, 4, 1), (2, 3, 2), (3, 4, 1), (4, 2, 1), (5, 1, 1),
    ]
    draw_pine_cloud_pad(c, 12, 31, lleft_spikes)

    # Pad 5: Lower-right cascading cliffside cloud pad (cx=50, y_base=37)
    lright_spikes = [
        (-7, 1, 1), (-6, 3, 1), (-5, 4, 1), (-4, 3, 2), (-3, 5, 1), (-2, 4, 1),
        (-1, 5, 1), (0, 3, 2), (1, 4, 1), (2, 5, 1), (3, 3, 1), (4, 4, 2),
        (5, 2, 1), (6, 3, 1), (7, 1, 1),
    ]
    draw_pine_cloud_pad(c, 50, 37, lright_spikes)

    # Shadows beneath cliff boulder & overhanging cascading boughs (using hline/px, zero ellipse!)
    c.shadow_under(16, 55, 60, 61, sn[1])
    c.shadow_under(7, 17, 58, 59, sn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. mu-w04-pav-brg (4x2 = 64x32, formClass B)
# Graceful arched vermilion-railed Chinese garden wooden footbridge spanning a misty lotus pond.
# ---------------------------------------------------------------------------
def make_pav_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    bk = R["brick"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sn = R["stone"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    def arch_y(x: int) -> int:
        # Smooth parabolic bridge rise peaking by 6px at x=31.5
        nx = (x - 31.5) / 28.0
        return int(round(6.0 * (nx * nx)))

    # Misty turquoise pond water & ripples beneath bridge arch (x=10..53, y=22..28)
    for y in range(23, 29):
        c.hline(10, 53, y, tl[2] if y >= 26 else gl[3])
    c.hline(17, 25, 25, gl[5])
    c.hline(36, 45, 26, gl[5])
    c.hline(26, 34, 24, wh[5])

    # Carved bluestone bridge abutment piers on left (x=2..10) & right (x=53..61) banks (y=18..28)
    for px0 in (2, 53):
        c.rect(px0, 19, px0 + 8, 28, sn[3])
        c.hline(px0, px0 + 8, 19, sn[5])
        c.hline(px0, px0 + 8, 24, sn[1])

    # 1) Rear vermilion garden railing visible behind 3/4 arched deck (x=5..58)
    for x in range(6, 58):
        ay = 6 + arch_y(x)
        c.px(x, ay, bk[4])
        c.px(x, ay + 1, bk[2])
        if (x - 6) % 4 == 0:
            c.vline(x, ay + 2, ay + 5, bk[2])
    # Rear golden lotus post finials
    for px_r in (6, 18, 31, 45, 57):
        py_r = 4 + arch_y(px_r)
        c.rect(px_r, py_r, px_r + 1, py_r + 6, bk[3])
        c.px(px_r, py_r, og[4])

    # 2) Distinct 3/4 Arched Wooden Plank Walkway Deck (6px visible top width!)
    for x in range(4, 60):
        dy_top = 11 + arch_y(x)
        is_plank_seam = (x % 3 == 0)
        for off in range(6):
            if is_plank_seam:
                pcol = wd[2]
            else:
                pcol = fw[4] if off <= 1 else (fw[3] if off <= 4 else ch[5])
            c.px(x, dy_top + off, pcol)

    # 3) Under-bridge arched timber girder & carved stone arch ring spanning pond (x=9..54)
    for x in range(9, 55):
        by = 18 + arch_y(x)
        c.px(x, by, dw[2])
        c.px(x, by + 1, bk[2])
        c.px(x, by + 2, sn[4] if x < 32 else sn[3])

    # 4) Foreground Arched Vermilion Lattice Balustrade & Golden-Capped Posts!
    for x in range(5, 59):
        fy = 11 + arch_y(x)
        c.px(x, fy, bk[5])       # sunlit vermilion handrail top
        c.px(x, fy + 1, rd[3])
        c.px(x, fy + 6, bk[4])   # lower rail sill
        # Traditional Chinese diamond/cross fretwork lattice between rails
        if (x + fy) % 3 == 0:
            c.px(x, fy + 3, bk[4])
            c.px(x, fy + 4, bk[3])
        elif (x - fy) % 3 == 0:
            c.px(x, fy + 2, bk[4])
            c.px(x, fy + 5, bk[3])

    # Six prominent foreground vermilion bridge posts with golden lotus finials
    for px_f in (5, 16, 27, 36, 47, 58):
        py_f = 9 + arch_y(px_f)
        c.rect(px_f, py_f + 1, px_f + 1, py_f + 9, bk[4])
        c.vline(px_f, py_f + 1, py_f + 9, bk[5])
        c.rect(px_f, py_f - 1, px_f + 1, py_f, og[5])  # golden lotus finial

    c.shadow_under(2, 11, 28, 29, sn[1])
    c.shadow_under(53, 61, 28, 29, sn[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. mu-w04-pav-scr (2x3 = 32x48, formClass B, hang=True)
# Hanging silk scroll painting depicting misty mountain peaks and cranes with jade roller rod.
# ---------------------------------------------------------------------------
def make_pav_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    wh = R["white"]
    cw = R["coolwhite"]
    md = R["midori"]
    kw = R["kawara"]
    kr = R["kuro"]
    fl = R["foliage"]
    tl = R["teal"]
    bk = R["brick"]
    rd = R["red"]
    ch = R["cha"]
    og = R["orange"]
    dw = R["darkwood"]
    gl = R["glass"]

    # Wall-mounted (hang=True -> NO ground shadow!)
    # Top golden-bronze wall peg & braided silk hanging cord triangle (x=10..21, y=2..6)
    c.rect(15, 2, 16, 3, og[5])
    c.line(15, 3, 10, 6, ch[6])
    c.line(16, 3, 21, 6, ch[5])

    # Top wooden stave & celadon-and-gold silk brocade mounting header (x=6..25, y=6..10)
    c.hline(5, 26, 6, dw[3])
    c.rect(6, 7, 25, 10, md[4])
    c.hline(7, 24, 8, ch[6])
    # Hanging decorative silk wind-strips (驚燕) at top header
    c.vline(11, 7, 10, ch[7])
    c.vline(20, 7, 10, ch[7])

    # Celadon silk side borders + bright rice-paper (화선지) Shan-Shui painting canvas (x=6..25, y=11..38)
    c.rect(6, 11, 25, 38, md[5])
    c.rect(8, 11, 23, 37, wh[6])
    c.rect(9, 12, 22, 36, cw[5])
    c.rect(9, 12, 20, 24, wh[6])

    # --- Classical Wuxia Ink-Wash Shan-Shui Mountain, Waterfall & Cranes Painting ---
    # 1) Distant misty blue-grey mountain peak in upper-right background (x=14..22, y=15..24)
    c.poly([(14, 24), (19, 15), (22, 21), (22, 24)], kw[6])
    c.line(19, 15, 16, 21, kw[5])

    # 2) Dramatic foreground dark-ink craggy Wuxia cliff peak on left-center (x=9..18, y=18..36)
    c.poly([(9, 36), (9, 25), (13, 18), (16, 22), (18, 36)], kw[3])
    c.poly([(11, 25), (13, 18), (14, 26), (11, 34)], kr[2])   # bold ink Cun-stroke cliff shadow
    # Tiny windswept ink pine perched off cliff edge at (15..18, 21..23)
    c.line(15, 23, 18, 22, dw[3])
    c.hline(16, 19, 21, fl[2])
    c.px(17, 20, fl[3])

    # 3) Silver waterfall thread cascading down cliff cleft + drifting horizontal mist bands!
    c.vline(14, 23, 33, wh[6])
    c.vline(15, 25, 34, gl[5])
    # Drifting mountain mist bands softening base of peaks
    c.hline(10, 21, 25, wh[6])
    c.hline(12, 22, 26, cw[5])
    c.hline(9, 22, 34, wh[6])
    c.hline(11, 21, 35, cw[5])

    # 4) Two tiny flying ink cranes in upper-left sky + crisp vermilion artist seal chop!
    c.px(11, 14, kr[1])
    c.px(12, 15, kr[2])
    c.px(13, 14, kr[1])
    c.px(15, 13, kr[2])
    c.px(16, 14, kr[2])
    # Vermilion artist chop seal (낙관) at x=20..21, y=13..14
    c.rect(20, 13, 21, 14, rd[4])

    # Lower silk brocade mounting skirt & darkwood roller rod with emerald-jade end knobs! (y=38..46)
    c.rect(6, 38, 25, 40, md[4])
    c.hline(7, 24, 39, ch[6])
    # Heavy bottom darkwood roller stave (x=5..26, y=41..42)
    c.rect(5, 41, 26, 42, dw[3])
    c.hline(6, 25, 41, bk[3])
    # Projecting emerald-jade roller handles on left (x=3..5) & right (x=26..28)
    c.rect(3, 41, 5, 42, fl[5])
    c.px(3, 41, fl[6])
    c.rect(26, 41, 28, 42, fl[4])
    c.px(27, 41, tl[5])
    # Bottom hanging crimson silk tassel (x=15..16, y=43..46)
    c.vline(15, 43, 46, rd[4])
    c.px(16, 45, rd[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. mu-w04-pav-ltx (3x2 = 48x32, formClass B, decal=True)
# Flat floating emerald lotus pads accented with delicate pink wuxia pond lotus blossoms.
# ---------------------------------------------------------------------------
def draw_lotus_pad(
    c: Canvas, cx: float, cy: float, rx: float, ry: float, notch_ang: float
) -> None:
    """Draw a flat floating 3/4 emerald lotus leaf pad with pie cleft notch, radial veins & water ripple."""
    fl = R["foliage"]
    gr = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]

    for y in range(max(0, int(cy - ry - 2)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(c.w, int(cx + rx + 3))):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Angular distance from V-notch cleft
            ang_diff = abs((ang - notch_ang + math.pi) % (2.0 * math.pi) - math.pi)
            if d > 1.15:
                continue
            if 1.0 < d <= 1.14:
                # Subtle water surface ripple ring hugging outer pad edge (only on empty pixels)
                if ang_diff > 0.28 and c.get_alpha(x, y) == 0 and ((x + y) % 2 == 0):
                    c.px(x, y, gl[4] if (dx + dy) < 0 else tl[2])
                continue
            # Carve crisp natural V-pie cleft notch into lotus pad
            if ang_diff < 0.24 and d > 0.18:
                continue

            lit = dx + dy
            if d >= 0.86:
                # Slightly upturned sunlit jade lotus leaf rim
                col = fl[6] if lit < -0.3 else (fl[5] if lit < 0.5 else fl[3])
            else:
                # Radial leaf veins radiating from center stem dimple
                is_vein = any(abs(((ang - (-math.pi + k * math.pi / 3.0) + math.pi) % (2 * math.pi)) - math.pi) < 0.08 for k in range(6))
                if is_vein and d > 0.22:
                    col = fl[5] if lit < 0.2 else fl[4]
                else:
                    col = fl[4] if lit < -0.35 else (fl[3] if lit < 0.35 else gr[1])
            c.px(x, y, col)

    # Central silver dewdrop stem dimple
    c.px(int(round(cx)), int(round(cy)), wh[6])
    c.px(int(round(cx)) + 1, int(round(cy)), gl[5])


def draw_lotus_blossom(c: Canvas, cx: int, cy: int, large: bool = True) -> None:
    """Draw a multi-petaled pink Wuxia pond lotus blossom with golden stamen center."""
    pk = R["pink"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]
    wh = R["white"]
    fl = R["foliage"]

    if large:
        # Green sepal base
        c.hline(cx - 3, cx + 3, cy + 2, fl[2])
        # Outer splayed pink lotus petals
        outer_petals = [
            (-4, 0, pk[3]), (-3, 1, pk[3]), (4, 0, pk[3]), (3, 1, rd[3]),
            (-3, -1, pk[4]), (3, -1, pk[4]), (-2, 2, rd[3]), (2, 2, rd[2]),
            (0, 2, pk[3]), (-1, 2, pk[4]), (1, 2, pk[3]),
        ]
        for dx, dy, pcol in outer_petals:
            c.px(cx + dx, cy + dy, pcol)
        # Inner upright pointed pink & white-tipped petals
        inner_petals = [
            (-2, -2, pk[5]), (-2, -1, pk[4]), (0, -3, wh[6]), (0, -2, pk[5]),
            (2, -2, pk[5]), (2, -1, pk[4]), (-1, -1, pk[5]), (1, -1, pk[4]),
            (-1, 1, pk[5]), (0, 1, wh[6]), (1, 1, pk[4]),
        ]
        for dx, dy, pcol in inner_petals:
            c.px(cx + dx, cy + dy, pcol)
        # Golden lotus seedpod & stamen heart
        c.px(cx, cy, og[5])
        c.px(cx - 1, cy, ch[7])
        c.px(cx + 1, cy, og[4])
    else:
        # Unopened pointed pink lotus bud
        c.px(cx, cy + 2, fl[3])
        c.rect(cx - 1, cy, cx + 1, cy + 1, pk[4])
        c.px(cx, cy - 1, pk[5])
        c.px(cx, cy - 2, wh[6])


def make_pav_ltx() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (decal=True -> flat floating pond cluster, NO drop shadow or black border!)
    # Four overlapping notched emerald lotus pads across the 48x32 water surface
    draw_lotus_pad(c, 24.0, 10.0, 8.0, 4.8, -0.7)
    draw_lotus_pad(c, 13.0, 17.5, 9.5, 5.8, 2.3)
    draw_lotus_pad(c, 34.0, 18.0, 10.2, 6.2, 0.5)
    draw_lotus_pad(c, 23.5, 24.0, 6.8, 4.2, -2.1)

    # Two blooming pink Wuxia lotus blossoms + one pointed pink bud nestled among the pads
    draw_lotus_blossom(c, 20, 15, large=True)
    draw_lotus_blossom(c, 35, 13, large=True)
    draw_lotus_blossom(c, 9, 12, large=False)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w04-pav-qng", 3, 2, "Class B", make_pav_qng),
    ("mu-w04-pav-go", 3, 2, "Class B", make_pav_go),
    ("mu-w04-pav-shf", 3, 3, "Class B", make_pav_shf),
    ("mu-w04-pav-inc", 2, 3, "Class B", make_pav_inc),
    ("mu-w04-pav-lnt", 2, 3, "Class B", make_pav_lnt),
    ("mu-w04-pav-bmb", 3, 5, "Class C", make_pav_bmb),
    ("mu-w04-pav-pin", 4, 4, "Class C", make_pav_pin),
    ("mu-w04-pav-brg", 4, 2, "Class B", make_pav_brg),
    ("mu-w04-pav-scr", 2, 3, "Class B (hang)", make_pav_scr),
    ("mu-w04-pav-ltx", 3, 2, "Class B (decal)", make_pav_ltx),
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
    cell_w, cell_h = 340, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MU04 Murim Wuxia Bamboo Pavilion - Batch mu04_b02 Guqin, Weiqi, Library, Jade Bamboo & Cliff Pine (4x QA | murim-wuxia.json)",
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
        stage_zone_h = 328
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
        iy = y0 + cell_h - sh_px - 10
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

    verify_against_catalog("mu04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
