#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b07.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b07
Title: 동아리방·만화·보드게임·e스포츠 소품 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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
# 1. mc-w02-clb-tbl (3x2 = 48x32, Class B)
# Clubroom low wooden table spread with a colorful hex board game, dice cups, and card decks.
# ---------------------------------------------------------------------------
def make_clb_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    bl = R["blue"]
    fl = R["foliage"]
    yl = R["yellow"]
    br = R["brick"]
    rd = R["red"]
    wh = R["white"]
    nv = R["navy"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # Recessed back wooden legs (3/4 depth)
    c.rect(7, 21, 9, 25, wd[1])
    c.rect(38, 21, 40, 25, wd[1])

    # Front table apron & sturdy low clubroom legs (y=19..28)
    c.rect(5, 19, 42, 22, wd[2])
    c.hline(5, 42, 19, dw[1])
    for lx in (5, 40):
        c.rect(lx, 20, lx + 2, 28, wd[2])
        c.vline(lx, 20, 27, cd[3])

    # Wide 3/4 birch/cedar table top plane (x=3..44, y=5..18)
    c.rect(3, 5, 44, 18, cd[4])
    c.hline(3, 44, 5, cd[6])
    c.vline(3, 5, 17, cd[5])
    c.hline(3, 44, 18, cd[2])
    # Subtle wood grain lines
    for gx, gy in ((6, 8), (34, 11), (8, 15), (36, 16)):
        c.hline(gx, gx + 5, gy, cd[3])

    # Central Hex-Terrain Tabletop Board Game Map (x=14..33, y=7..16)
    c.rect(14, 7, 33, 16, nv[2])  # ocean frame around island board
    c.frame(14, 7, 33, 16, bl[4])
    # Colorful hex terrain cells (forest, wheat, clay, mountain, pasture)
    hex_cells = [
        (17, 9, fl[4]), (21, 9, yl[4]), (25, 9, br[4]), (29, 9, fl[5]),
        (16, 12, yl[3]), (20, 12, R["stone"][4]), (24, 12, fl[4]), (28, 12, og[3]), (31, 12, yl[4]),
        (18, 14, br[4]), (22, 14, fl[5]), (26, 14, yl[4]), (30, 14, R["stone"][3]),
    ]
    for hx, hy, hcol in hex_cells:
        c.rect(hx, hy, hx + 2, hy + 1, hcol)
    # Tiny painted miniature meeples on board
    c.vline(21, 10, 11, rd[4])
    c.px(21, 9, wh[6])
    c.vline(26, 12, 13, bl[5])
    c.px(24, 10, wh[6])

    # Left side: leather dice cup + two white six-sided dice + rule sheet (x=6..12, y=8..16)
    c.rect(7, 8, 11, 11, wh[5])  # character/score sheet
    c.hline(8, 10, 9, bl[3])
    c.rect(6, 13, 8, 16, wd[3])  # leather dice shaker cup
    c.hline(6, 8, 13, dw[1])
    c.px(10, 14, wh[6])  # die 1
    c.px(12, 15, wh[6])  # die 2

    # Right side: draw & discard card decks + player tokens (x=35..41, y=7..16)
    c.rect(36, 8, 39, 11, og[4])
    c.hline(36, 39, 11, og[2])
    c.rect(36, 13, 39, 16, nv[4])
    c.px(37, 14, wh[6])
    c.px(41, 10, rd[4])
    c.px(41, 12, yl[4])

    c.outline_silhouette(dw[0], 1, 3, 46, 29)
    c.shadow_under(6, 44, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-clb-arc (2x3 = 32x48, Class B)
# Vintage two-player upright arcade cabinet with glowing CRT screen, joysticks, and illuminated marquee.
# ---------------------------------------------------------------------------
def make_clb_arc() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    nv = R["navy"]
    bl = R["blue"]
    ku = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    pk = R["pink"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # 3/4 Top Hood Plane of Arcade Cabinet (x=5..26, y=3..7)
    c.rect(5, 3, 26, 7, nv[3])
    c.hline(5, 26, 3, bl[4])
    c.vline(5, 3, 7, bl[3])
    # Speaker grille slots under overhanging marquee
    c.rect(6, 12, 25, 13, ku[1])

    # Illuminated Overhanging Marquee Box (x=4..27, y=7..11)
    c.rect(4, 7, 27, 11, nv[2])
    c.rect(6, 8, 25, 10, og[4])
    c.hline(7, 24, 9, yl[5])
    # Retro pixel title accent blocks on marquee
    for mx in (9, 12, 16, 19, 22):
        c.px(mx, 9, rd[3])

    # Cabinet Side Cheek Walls (iconic blue/white vinyl stripe arcade side molding, x=4..6 and x=25..27)
    c.rect(4, 11, 6, 44, nv[3])
    c.vline(4, 11, 43, bl[4])
    c.rect(25, 11, 27, 44, nv[1])
    c.vline(26, 11, 43, nv[2])

    # Recessed Angled CRT Monitor Bezel & Curved Screen (x=7..24, y=14..25)
    c.rect(7, 14, 24, 25, ku[1])
    c.rect(9, 15, 22, 24, nv[0])
    c.rect(10, 16, 21, 23, nv[1])

    # Jutting 3/4 Two-Player Control Deck Plane (x=3..28, y=25..30)
    c.rect(3, 25, 28, 29, cw[4])
    c.hline(3, 28, 25, wh[6])
    c.hline(3, 28, 30, nv[2])
    # Decorative 1P / 2P deck stripes
    c.hline(5, 14, 29, rd[3])
    c.hline(17, 26, 29, bl[3])
    # 1P Red ball-top joystick + 3 arcade buttons
    c.vline(7, 26, 27, ku[2])
    c.px(7, 25, rd[4])
    c.px(10, 27, rd[3])
    c.px(12, 26, yl[4])
    c.px(12, 28, rd[4])
    # 2P Blue ball-top joystick + 3 arcade buttons
    c.vline(18, 26, 27, ku[2])
    c.px(18, 25, bl[4])
    c.px(21, 27, tl[4])
    c.px(23, 26, gr[4])
    c.px(23, 28, pk[3])

    # Lower Front Cabinet Kick-Panel & Dual Coin Door (x=7..24, y=31..44)
    c.rect(7, 31, 24, 44, nv[2])
    c.rect(11, 33, 20, 42, ku[1])
    c.frame(11, 33, 20, 42, ku[3])
    c.vline(15, 34, 41, ku[2])

    c.outline_silhouette(nv[0], 2, 2, 29, 45)
    c.shadow_under(5, 28, 44, 46, sh)

    # Glowing CRT pixel fighters/HUD, marquee glints & red coin-return lamps AFTER outline
    c.hline(10, 14, 16, yl[4])   # 1P health bar
    c.hline(17, 21, 16, gr[4])   # 2P health bar
    c.rect(12, 19, 13, 21, pk[4])  # 1P sprite
    c.px(15, 20, tl[5])            # energy blast
    c.px(16, 20, wh[6])
    c.rect(18, 19, 19, 21, tl[4])  # 2P sprite
    c.px(10, 17, wh[6])            # CRT glass glint
    c.px(13, 36, rd[4])            # glowing coin slot 1
    c.px(18, 36, rd[4])            # glowing coin slot 2
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-clb-esp (3x2 = 48x32, Class B)
# Campus esports club gaming station with curved monitor, glowing cyan PC tower, and racing-style chair.
# ---------------------------------------------------------------------------
def make_clb_esp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    nv = R["navy"]
    tl = R["teal"]
    pk = R["pink"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Z-shaped black steel gaming desk legs (y=18..27)
    for lx in (5, 40):
        c.rect(lx, 18, lx + 2, 27, ku[2])
        c.vline(lx, 18, 26, st[3])
        c.hline(lx - 1, lx + 3, 27, ku[3])

    # Matte carbon-fiber 3/4 esports desk top plane (x=3..44, y=12..18)
    c.rect(3, 12, 44, 17, ku[2])
    c.hline(3, 44, 12, ku[4])
    c.vline(3, 12, 17, ku[3])
    c.hline(3, 44, 18, rd[3])  # crimson desk edge trim

    # XXL gaming deskpad + compact RGB tenkeyless keyboard & mouse (x=7..30, y=13..16)
    c.rect(7, 13, 30, 16, ku[1])
    c.frame(7, 13, 30, 16, rd[2])
    c.rect(10, 14, 21, 15, ku[3])  # keyboard chassis
    c.rect(25, 14, 26, 15, ku[4])  # mouse

    # Ultrawide Curved Esports Monitor on V-stand (x=7..28, y=3..12)
    c.hline(15, 20, 12, st[4])
    c.vline(17, 10, 12, ku[3])
    # Slightly curved top/bottom bezel silhouette
    c.rect(7, 4, 28, 10, ku[1])
    c.hline(9, 26, 3, ku[3])
    c.rect(8, 5, 27, 9, nv[1])

    # Tempered-Glass Mid-Tower RGB Gaming PC on right of desk (x=33..42, y=4..15)
    c.rect(33, 4, 42, 15, ku[1])
    c.rect(33, 4, 42, 6, ku[3])  # 3/4 top mesh vent panel
    c.hline(33, 42, 4, ku[5])
    c.rect(34, 7, 39, 14, nv[0])  # tempered glass side window
    c.vline(41, 7, 14, ku[2])     # front mesh intake bezel

    # Racing-Bucket Esports Chair tucked in front of desk (x=13..24, y=13..29)
    # 5-star caster base on floor
    c.hline(14, 23, 28, ku[2])
    c.vline(18, 25, 28, st[4])
    c.px(14, 29, rd[3])
    c.px(23, 29, rd[3])
    # Winged racing seat & bucket backrest (seen from 3/4 back-side with crimson bolsters)
    c.poly([(14, 15), (23, 15), (24, 24), (13, 24)], ku[2])
    c.vline(14, 15, 23, rd[3])
    c.vline(23, 15, 23, rd[2])
    c.rect(15, 13, 22, 15, ku[3])  # headrest pillow & shoulder harness cutouts
    c.hline(16, 21, 13, rd[3])
    c.px(16, 15, ku[0])
    c.px(21, 15, ku[0])

    c.outline_silhouette(ku[0], 1, 2, 46, 30)
    c.shadow_under(5, 44, 28, 29, sh)
    c.shadow_under(13, 25, 29, 30, sh)

    # Glowing cyan/magenta RGB PC internals, curved game screen & RGB keyboard AFTER outline
    # Monitor live MOBA/FPS tactical HUD
    c.rect(10, 6, 18, 8, tl[4])
    c.px(12, 6, wh[6])
    c.rect(20, 6, 25, 8, pk[3])
    c.px(23, 7, yl_col := R["yellow"][4])
    # RGB keyboard underglow
    c.px(12, 15, tl[5])
    c.px(15, 15, pk[4])
    c.px(18, 15, yl_col)
    # PC tower glowing cyan AIO cooler ring, GPU lightbar & front dual RGB fans
    c.rect(36, 8, 37, 9, tl[5])
    c.hline(35, 38, 11, pk[4])
    c.vline(41, 8, 10, tl[5])
    c.vline(41, 12, 13, pk[4])
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-clb-bns (2x2 = 32x32, Class B)
# Plump oversized burnt-orange fabric beanbag lounge chair slumped casually on the clubroom floor.
# ---------------------------------------------------------------------------
def make_clb_bns() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    og = R["orange"]
    br = R["brick"]
    rt = R["rooftile"]
    cr = R["cream"]
    nv = R["navy"]
    sh = R["asphalt"][0]

    # Wide plump base bulge of oversized pear beanbag (cx=16, cy=20, rx=11.5, ry=7.8)
    c.ellipse(16.0, 20.2, 11.4, 7.6, og[1])
    c.ellipse(15.5, 19.5, 10.6, 7.0, og[2])
    c.ellipse(14.6, 18.5, 9.2, 5.8, og[3])

    # Raised slumped backrest lobe on top-left/back (cx=14.0, cy=11.5, rx=7.5, ry=6.0)
    c.ellipse(14.5, 12.0, 7.8, 6.2, og[2])
    c.ellipse(13.8, 11.2, 6.8, 5.2, og[3])
    c.ellipse(12.6, 9.8, 4.6, 3.4, og[4])
    c.hline(11, 14, 7, og[5])  # top fabric gather tuft
    c.px(13, 8, br[2])

    # Sunken 3/4 seat cradle pocket in center-front (x=10..22, y=15..21)
    c.ellipse(16.5, 17.8, 6.2, 3.4, br[2])
    c.ellipse(16.5, 18.2, 4.8, 2.4, og[1])
    # Sunlit front bolster roll below seat pocket
    c.hline(10, 21, 22, og[4])
    c.hline(11, 19, 23, og[3])

    # Radiating fabric slump wrinkles & double-stitched gore seams
    c.line(9, 13, 12, 17, br[2])
    c.line(20, 12, 19, 16, og[1])
    c.line(8, 20, 12, 19, rt[3])
    c.line(23, 21, 19, 19, br[1])

    # Cozy cream-and-navy club throw pillow resting inside the beanbag seat
    c.poly([(13, 15), (19, 14), (20, 19), (14, 20)], cr[4])
    c.hline(14, 18, 15, cr[6])
    c.hline(14, 19, 17, nv[3])  # navy varsity stripe on cushion

    c.outline_silhouette(og[0], 3, 4, 29, 29)
    c.shadow_ellipse(17.0, 25.5, 11.2, 3.2, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-clb-com (2x3 = 32x48, Class B)
# Glass display shelf packed with colorful manga box sets, mecha model kits, and club trophies.
# ---------------------------------------------------------------------------
def make_clb_com() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    bl = R["blue"]
    yl = R["yellow"]
    tl = R["teal"]
    pk = R["pink"]
    og = R["orange"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # 3/4 Birch-Oak Top Plane (x=4..27, y=5..9) + Gold Club Trophy on top!
    c.rect(4, 5, 27, 9, cd[4])
    c.hline(4, 27, 5, cd[6])
    c.vline(4, 5, 9, cd[5])
    c.hline(4, 27, 9, wd[3])
    # Gold trophy cup & framed mini badge atop cabinet
    c.hline(9, 12, 6, yl[3])
    c.vline(10, 4, 5, yl[4])
    c.rect(9, 2, 12, 3, yl[5])
    c.px(8, 2, yl[4])
    c.px(13, 2, yl[3])
    c.rect(19, 4, 23, 7, tl[4])
    c.rect(20, 5, 22, 6, wh[6])

    # Main Vitrine Cabinet Frame & 3 Glass Display Tiers (x=4..27, y=10..44)
    c.rect(4, 10, 27, 44, wd[2])
    c.vline(4, 10, 43, cd[4])
    c.vline(27, 10, 43, wd[1])

    # Backlit cool glass interior (x=6..25, y=11..40)
    c.rect(6, 11, 25, 40, gl[2])
    c.rect(7, 11, 24, 39, gl[3])

    # Shelf dividers at y=20 and y=30
    c.hline(6, 25, 20, cw[4])
    c.hline(6, 25, 30, cw[4])

    # Tier 1 (y=12..19): Heroic White/Blue/Red Mecha Gunpla Kit + Teal Mascot Figure
    # Mecha figure (x=9..15, y=12..19)
    c.px(12, 12, yl[5])           # yellow V-fin antenna
    c.rect(11, 13, 13, 14, wh[6]) # head
    c.rect(10, 15, 14, 17, bl[4]) # blue chest armor
    c.px(12, 16, rd[4])           # red cockpit core
    c.vline(9, 15, 17, wh[5])     # left arm + beam shield
    c.vline(8, 15, 18, rd[3])
    c.vline(15, 14, 17, tl[5])    # beam saber
    c.vline(11, 18, 19, wh[5])    # legs
    c.vline(13, 18, 19, wh[4])
    # Second figure on right (pink/cream idol statue, x=19..22, y=14..19)
    c.rect(19, 14, 21, 15, pk[4])
    c.rect(19, 16, 21, 19, wh[5])
    c.hline(18, 22, 18, pk[3])

    # Tier 2 (y=22..29): Packed colorful spine-out Manga Box Sets
    manga_cols = [rd[3], rd[4], og[4], yl[4], tl[3], tl[4], bl[3], bl[4], pk[3], pk[4], wh[5], rd[3], yl[3], bl[4]]
    for i, mcol in enumerate(manga_cols):
        mx = 8 + i
        top_m = 22 if (i % 4 != 3) else 23
        c.vline(mx, top_m, 29, mcol)
        c.px(mx, 24, wh[6])  # volume number label

    # Tier 3 (y=32..39): Collector Artbooks & Boxed Mecha Kit
    c.rect(8, 32, 14, 39, nv_col := R["navy"][3])
    c.rect(9, 33, 13, 37, og[4])
    c.px(11, 35, wh[6])
    for i, bcol in enumerate((rd[3], yl[4], tl[3], cd[5], pk[3], bl[3])):
        c.vline(17 + i, 33, 39, bcol)

    # Twin glass front door mullion, chrome handles & diagonal glass reflection streaks
    c.vline(15, 11, 40, st[4])
    c.vline(14, 24, 26, wh[6])
    c.vline(17, 24, 26, wh[6])
    c.line(8, 18, 12, 14, gl[6])
    c.line(19, 28, 23, 24, gl[6])

    # Lower wooden base drawer plinth (y=41..44)
    c.rect(5, 41, 26, 44, cd[3])
    c.hline(5, 26, 41, cd[5])
    c.hline(13, 18, 42, st[5])

    c.outline_silhouette(dw[0], 2, 1, 29, 45)
    c.shadow_under(5, 28, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-clb-tea (3x2 = 48x32, Class B)
# Low polished-wood tea club table set with ceramic teapot, four matcha bowls, and bamboo whisk.
# ---------------------------------------------------------------------------
def make_clb_tea() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wd = R["wood"]
    fw = R["floorwood"]
    sw = R["straw"]
    md = R["midori"]
    fl = R["foliage"]
    wh = R["white"]
    kn = R["kinari"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Two woven tatami floor zabuton cushions tucked slightly under left & right sides
    for zx0, zx1 in ((2, 11), (36, 45)):
        c.rect(zx0, 17, zx1, 24, sw[3])
        c.hline(zx0, zx1, 17, sw[4])
        c.frame(zx0, 17, zx1, 24, md[3])

    # Short curved mahogany chabudai legs (y=21..27)
    for lx in (8, 38):
        c.rect(lx, 21, lx + 2, 27, dw[1])
        c.vline(lx, 21, 26, wd[3])
    c.rect(12, 21, 13, 24, dw[0])
    c.rect(34, 21, 35, 24, dw[0])

    # Polished dark walnut 3/4 table top plane (x=6..41, y=7..20)
    c.rect(6, 7, 41, 19, dw[3])
    c.rect(8, 8, 39, 17, wd[2])
    c.hline(6, 41, 7, fw[3])
    c.vline(6, 7, 19, wd[4])
    c.hline(6, 41, 20, dw[1])  # front apron molding
    # Glossy lacquer reflection highlight on wood
    c.line(10, 11, 14, 9, wd[4])

    # Woven bamboo tea tray in center (x=15..32, y=10..16)
    c.rect(15, 10, 32, 16, sw[2])
    c.frame(15, 10, 32, 16, sw[4])

    # Cast-iron / dark celadon kyusu teapot (x=18..23, y=9..14)
    c.ellipse(20.5, 12.2, 3.0, 2.2, md[2])
    c.ellipse(20.2, 11.6, 2.2, 1.5, md[4])
    c.px(20, 10, fw[4])          # wooden lid finial
    c.hline(18, 22, 9, ku[2])    # arched iron handle
    c.px(17, 12, md[3])          # side spout

    # Four ceramic matcha chawan bowls filled with bright green whisked matcha
    bowls = [(11, 14, wh[5]), (26, 11, kn[4]), (29, 14, wh[5]), (35, 12, md[5])]
    for bx, by, bcol in bowls:
        c.rect(bx - 1, by, bx + 1, by + 1, bcol)
        c.hline(bx - 1, bx + 1, by, fl[5])  # vivid green matcha surface

    # Fine tan bamboo chasen tea whisk standing upright at x=25, y=13..15
    c.vline(25, 13, 15, sw[5])
    c.hline(24, 26, 13, sw[4])

    c.outline_silhouette(dw[0], 1, 5, 46, 28)
    c.shadow_under(8, 41, 27, 28, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-clb-tel (2x3 = 32x48, Class B)
# Long white astronomical refractor telescope mounted on an equatorial wooden tripod.
# ---------------------------------------------------------------------------
def make_clb_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wd = R["wood"]
    fw = R["floorwood"]
    dw = R["darkwood"]
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    gl = R["glass"]
    sh = R["asphalt"][0]

    # Three splayed varnished-oak tripod legs (pivot at x=16, y=24 -> feet at y=44)
    # Back-center leg (darker for 3/4 depth)
    c.line(16, 24, 17, 42, wd[2])
    c.px(17, 42, ku[2])
    # Front-left leg
    c.line(15, 24, 6, 44, fw[3])
    c.line(16, 24, 7, 44, wd[3])
    c.rect(5, 43, 7, 44, ku[2])
    # Front-right leg
    c.line(17, 24, 25, 44, fw[2])
    c.line(16, 24, 24, 44, wd[2])
    c.rect(24, 43, 26, 44, ku[2])

    # Chrome triangular eyepiece accessory tray bracing legs at y=33..34
    c.hline(11, 21, 33, st[4])
    c.rect(14, 32, 18, 34, ku[2])
    c.px(15, 32, wh[5])  # spare eyepiece cap

    # German Equatorial Mount Head & Counterweight Rod (x=10..19, y=16..24)
    c.rect(14, 18, 18, 24, ku[2])
    c.vline(14, 18, 23, st[4])
    # Counterweight shaft angling down-left with heavy chrome disc
    c.line(15, 20, 9, 25, st[5])
    c.rect(9, 22, 11, 25, st[3])
    c.vline(9, 22, 24, st[6])

    # Long Glossy White Refractor Optical Tube angled upward toward top-right (x=6..27, y=4..19)
    c.poly([(7, 16), (24, 4), (27, 8), (10, 19)], cw[4])
    c.line(7, 16, 24, 4, wh[6])
    c.line(8, 17, 25, 5, wh[5])
    c.line(10, 19, 27, 8, cw[2])

    # Navy-blue objective dew shield & coated glass lens at upper-right (x=21..27, y=4..9)
    c.poly([(22, 5), (25, 3), (28, 7), (25, 9)], nv[3])
    c.line(22, 5, 25, 3, nv[4])
    c.line(26, 4, 27, 7, gl[5])
    c.px(26, 5, wh[6])  # starlight lens reflection

    # Tube mounting rings at center & small parallel white finder scope above tube
    c.line(14, 11, 17, 15, ku[2])
    c.line(17, 9, 20, 13, ku[2])
    c.line(11, 11, 17, 7, wh[6])
    c.px(11, 11, ku[2])

    # Black rack-and-pinion focuser & 90-degree star-diagonal eyepiece at lower-left (x=4..9, y=16..20)
    c.rect(5, 17, 8, 19, ku[2])
    c.vline(5, 14, 17, ku[3])
    c.px(5, 14, st[6])  # brass/chrome eyepiece rim

    c.outline_silhouette(dw[0], 3, 1, 30, 46)
    c.shadow_under(5, 9, 44, 45, sh)
    c.shadow_under(15, 19, 42, 43, sh)
    c.shadow_under(24, 28, 44, 45, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-clb-drk (3x2 = 48x32, Class B)
# Darkroom developing tray counter with safelight glow and black-and-white photo prints clipped overhead.
# ---------------------------------------------------------------------------
def make_clb_drk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ku = R["kuro"]
    st = R["steel"]
    wd = R["wood"]
    dw = R["darkwood"]
    rd = R["red"]
    mp = R["maple"]
    yl = R["yellow"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    cd = R["cedar"]
    sh = R["asphalt"][0]

    # Lower wooden chemical storage cabinet (x=4..43, y=21..28)
    c.rect(4, 21, 43, 28, wd[2])
    c.hline(4, 43, 21, dw[1])
    for bx0, bx1 in ((6, 17), (19, 29), (31, 41)):
        c.rect(bx0, 22, bx1, 27, dw[2])
        c.hline(bx0 + 4, bx0 + 6, 24, st[4])

    # Slate-grey 3/4 chemical-resistant wet bench top plane (x=3..44, y=14..20)
    c.rect(3, 14, 44, 20, ku[3])
    c.hline(3, 44, 14, ku[4])
    c.vline(3, 14, 20, ku[4])
    c.hline(3, 44, 20, ku[1])

    # Three developing bath trays on bench top (Red=Developer, Yellow=Stop, White=Fixer)
    trays = [
        (6, 14, rd[3], mp[2]),
        (16, 24, yl[4], yl[2]),
        (26, 34, cw[4], st[3]),
    ]
    for tx0, tx1, rim_c, liq_c in trays:
        c.rect(tx0, 15, tx1, 19, liq_c)
        c.frame(tx0, 15, tx1, 19, rim_c)
        # Submerged B&W photo paper sheet inside tray
        c.rect(tx0 + 2, 16, tx1 - 2, 18, wh[5])
        c.px(tx0 + 3, 17, ku[3])

    # Amber chemical reagent jugs on right end of counter (x=36..42, y=12..18)
    c.rect(36, 14, 38, 18, og[2])
    c.vline(36, 14, 17, og[4])
    c.px(37, 13, wh[5])
    c.rect(40, 15, 42, 18, og[1])
    c.px(41, 14, rd[3])

    # Overhead Steel Posts & Taut Photo Drying Line (x=5..42, y=3..14)
    c.vline(5, 3, 14, st[4])
    c.vline(42, 3, 14, st[3])
    c.hline(5, 42, 5, st[5])

    # Four Black-and-White Photographic Prints clipped on line with wooden pins
    for px0 in (13, 20, 27, 34):
        c.vline(px0 + 2, 4, 5, cd[5])  # wooden clothespin
        c.rect(px0, 6, px0 + 4, 11, wh[6])
        # Crisp monochrome silver-gelatin image inside white border
        c.rect(px0 + 1, 7, px0 + 3, 10, st[4])
        c.px(px0 + 2, 8, ku[2])
        c.px(px0 + 1, 10, ku[1])

    # Darkroom Red Safelight Housing mounted on upper-left post (x=6..10, y=2..5)
    c.rect(6, 2, 10, 4, ku[2])

    c.outline_silhouette(dw[0], 1, 1, 46, 29)
    c.shadow_under(5, 44, 28, 29, sh)

    # Glowing crimson darkroom safelight lamp & soft red spill drawn AFTER outline
    c.hline(7, 9, 4, rd[4])
    c.px(8, 4, rd[5])
    c.px(8, 5, rd[3])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-clb-sew (3x2 = 48x32, Class B)
# Sewing club table with electric sewing machine, spools of bright thread, and fabric-draped dress form.
# ---------------------------------------------------------------------------
def make_clb_sew() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    bl = R["blue"]
    nv = R["navy"]
    cr = R["cream"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Craft Table on Left/Center (x=3..32, y=11..28)
    # Recessed & front wooden legs
    c.rect(6, 20, 7, 25, wd[1])
    c.rect(28, 20, 29, 25, wd[1])
    c.rect(4, 19, 31, 21, wd[2])
    c.rect(4, 19, 6, 28, cd[3])
    c.vline(4, 19, 27, cd[5])
    c.rect(29, 19, 31, 28, cd[3])

    # 3/4 Birch Craft Table Top (x=3..32, y=11..18)
    c.rect(3, 11, 32, 18, cd[4])
    c.hline(3, 32, 11, cd[6])
    c.vline(3, 11, 18, cd[5])
    c.hline(3, 32, 18, wd[3])

    # Green/teal self-healing grid cutting mat & tailor shears on left (x=5..15, y=13..17)
    c.rect(5, 13, 15, 17, tl[2])
    c.frame(5, 13, 15, 17, tl[4])
    for gx in (8, 11):
        c.vline(gx, 14, 16, tl[3])
    # Silver fabric scissors
    c.line(8, 15, 12, 15, st[6])
    c.px(7, 14, st[4])
    c.px(7, 16, st[4])

    # Spool rack of colorful sewing threads at back-left (x=6..13, y=8..11)
    for sx, scol in ((6, pk[4]), (8, yl[4]), (10, bl[4]), (12, rd[4])):
        c.vline(sx, 9, 11, scol)
        c.px(sx, 8, wh[5])

    # Compact White Electric Sewing Machine on right of table (x=18..29, y=6..16)
    c.rect(18, 14, 28, 16, cw[4])        # flat sewing bed
    c.rect(26, 7, 28, 15, cw[3])         # right motor pillar
    c.rect(19, 6, 28, 9, wh[6])          # upper bridge arm
    c.rect(19, 7, 21, 11, cw[4])         # needle head
    c.vline(20, 11, 13, st[5])           # presser foot & needle
    c.vline(29, 8, 10, wh[5])            # handwheel on right
    c.px(25, 11, pk[4])                  # stitch dial
    # Flowing crimson-and-gold cosplay fabric draped under needle & over front table lip!
    c.poly([(16, 15), (22, 14), (21, 23), (15, 22)], rd[3])
    c.vline(16, 16, 22, rd[4])
    c.vline(20, 15, 22, yl[4])

    # Dressmaker Tailoring Mannequin Form on wooden tripod stand on Right (x=35..44, y=3..28)
    # Tripod base & pole
    c.vline(39, 17, 26, wd[3])
    c.line(39, 25, 35, 28, wd[3])
    c.line(39, 25, 43, 28, wd[2])
    c.vline(39, 25, 28, dw[2])
    # Linen dress form torso (x=36..42, y=5..17) draped with navy & pink costume bodice
    c.px(39, 3, wd[4])  # neck finial knob
    c.px(39, 4, dw[2])
    c.rect(36, 5, 42, 16, cr[4])
    c.vline(37, 5, 15, cr[6])
    # Pleated navy skirt & pink diagonal ribbon sash on mannequin
    c.rect(36, 11, 42, 17, nv[3])
    c.vline(37, 11, 16, nv[4])
    c.vline(40, 11, 16, nv[1])
    c.line(37, 6, 41, 11, pk[4])
    c.line(37, 7, 41, 12, pk[3])

    c.outline_silhouette(dw[0], 1, 1, 46, 29)
    c.shadow_under(5, 32, 28, 29, sh)
    c.shadow_under(35, 44, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-clb-wht (2x2 = 32x32, Class B, hang=True)
# Wall-mounted clubroom schedule whiteboard covered in colorful sketches and sticky notes.
# ---------------------------------------------------------------------------
def make_clb_wht() -> Canvas:
    c = Canvas(2, 2)  # 32x32, wall-hung (NO ground shadow)
    st = R["steel"]
    ku = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    pk = R["pink"]
    gr = R["green"]

    # Brushed-aluminum outer whiteboard frame (x=2..29, y=4..26)
    c.rect(2, 4, 29, 26, st[4])
    c.hline(2, 29, 4, st[6])   # 3/4 top edge thickness highlight
    c.vline(2, 4, 26, st[5])
    # Dark grey ABS corner protector caps
    for cx0, cy0 in ((2, 4), (28, 4), (2, 25), (28, 25)):
        c.rect(cx0, cy0, cx0 + 1, cy0 + 1, ku[3])

    # Glossy white dry-erase magnetic board surface (x=4..27, y=6..24)
    c.rect(4, 6, 27, 24, wh[6])
    c.hline(4, 27, 6, cw[3])  # subtle recessed top inner bezel shadow
    c.vline(4, 6, 24, cw[4])

    # Left side: Weekly club activity schedule table in blue & slate marker (x=6..15, y=8..18)
    c.hline(6, 15, 8, bl[3])
    c.hline(6, 15, 11, cw[3])
    c.hline(6, 15, 14, cw[3])
    c.hline(6, 15, 17, cw[3])
    c.vline(9, 8, 17, cw[3])
    c.vline(12, 8, 17, cw[3])
    # Checkmarks & event dots inside calendar cells
    c.px(7, 10, rd[3])
    c.px(10, 13, tl[3])
    c.px(13, 10, gr[3])
    c.px(11, 16, rd[4])

    # Right side: Fun club mascot doodle & announcement squiggles (x=18..25, y=8..17)
    c.ellipse_ring(21.0, 11.5, 2.5, 2.5, rd[3], steps=16)  # doodle face
    c.px(20, 11, ku[2])
    c.px(22, 11, ku[2])
    c.hline(18, 25, 16, tl[3])
    c.hline(19, 24, 18, ku[3])

    # Colorful round button magnets & 3 pastel sticky notes along lower edge
    c.px(16, 8, rd[4])
    c.px(25, 8, bl[4])
    # Yellow, pink, and mint sticky notes
    c.rect(6, 20, 9, 23, yl[4])
    c.hline(6, 9, 20, yl[5])
    c.rect(11, 21, 14, 24, pk[4])
    c.hline(11, 14, 21, pk[5])
    c.rect(22, 20, 25, 23, tl[5])

    # Protruding bottom aluminum marker tray holding dry-erase markers & eraser (x=4..27, y=26..27)
    c.rect(4, 26, 27, 27, st[5])
    c.hline(6, 9, 25, rd[3])     # red marker
    c.hline(11, 14, 25, bl[3])   # blue marker
    c.rect(19, 25, 23, 26, ku[2])  # magnetic board eraser

    c.outline_silhouette(ku[1], 1, 3, 30, 28)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-clb-tbl", 3, 2, "Class B", make_clb_tbl),
    ("mc-w02-clb-arc", 2, 3, "Class B", make_clb_arc),
    ("mc-w02-clb-esp", 3, 2, "Class B", make_clb_esp),
    ("mc-w02-clb-bns", 2, 2, "Class B", make_clb_bns),
    ("mc-w02-clb-com", 2, 3, "Class B", make_clb_com),
    ("mc-w02-clb-tea", 3, 2, "Class B", make_clb_tea),
    ("mc-w02-clb-tel", 2, 3, "Class B", make_clb_tel),
    ("mc-w02-clb-drk", 3, 2, "Class B", make_clb_drk),
    ("mc-w02-clb-sew", 3, 2, "Class B", make_clb_sew),
    ("mc-w02-clb-wht", 2, 2, "Class B (hang)", make_clb_wht),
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
    cell_w, cell_h = 360, 390
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b07 Student Clubroom Props (4x QA | fable-city.json)",
        fill=(235, 238, 245, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 31, 42, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 272
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 59, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 42, 56, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 176, 198, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
