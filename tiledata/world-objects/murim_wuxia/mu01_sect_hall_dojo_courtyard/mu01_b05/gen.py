#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu01_b05.

World: murim_wuxia / Wave: mu01_sect_hall_dojo_courtyard / Batch: mu01_b05
Title: 폐관 수련실·선방·내공 명상실 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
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

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w01-med-mat (2x2 = 32x32, Class A)
# Thick woven golden straw meditation cushion resting on a low lacquered platform.
# ---------------------------------------------------------------------------
def make_med_mat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    mpl = R["maple"]
    red = R["red"]
    cha = R["cha"]
    org = R["orange"]
    asp = R["asphalt"]

    # Ground contact shadow underneath platform feet and skirt
    c.rect(3, 27, 28, 29, asp[0])
    c.hline(5, 26, 30, asp[1])
    c.px(3, 29, None)
    c.px(28, 29, None)

    # --- 1) Low Vermilion-Trimmed Ebony Lacquered Platform (x=2..29, y=10..28) ---
    c.rect(2, 10, 29, 25, dwd[0])
    for cx, cy in ((2, 10), (29, 10), (2, 25), (29, 25)):
        c.px(cx, cy, None)

    # Top lacquered platform surface (x=3..28, y=11..22)
    c.rect(3, 11, 28, 22, dwd[2])
    c.hline(4, 27, 11, mpl[3])     # top crimson-lacquer rim bevel
    c.vline(3, 12, 21, mpl[3])     # left crimson-lacquer rim bevel
    c.vline(28, 12, 21, dwd[1])    # right shaded rim
    c.hline(4, 27, 22, mpl[2])     # front top edge catchlight
    c.frame(4, 12, 27, 21, mpl[1]) # inlaid crimson lacquer border

    # Subtle polished dark wood grain across visible platform corners
    for gx, gy in ((5, 13), (6, 13), (25, 13), (26, 13), (5, 20), (25, 20)):
        c.px(gx, gy, dwd[3])
    # Brass corner mounting studs
    for bx, by in ((4, 12), (27, 12), (4, 21), (27, 21)):
        c.px(bx, by, cha[6])

    # Front 3/4 vertical skirt & corner bracket feet (y=23..28)
    c.hline(3, 28, 23, mpl[2])     # crisp front lip molding
    c.hline(3, 14, 23, mpl[4])     # top-left light on front molding
    c.rect(3, 24, 28, 25, dwd[1])  # recessed dark ebony apron
    # Center brass cloud clasp on front apron
    c.hline(14, 17, 24, cha[5])
    c.hline(15, 16, 25, cha[6])

    # Carved left & right bracket legs (y=25..28) with open shadow under middle
    c.rect(3, 25, 7, 28, dwd[0])
    c.rect(4, 25, 6, 27, dwd[2])
    c.px(4, 25, mpl[2])
    c.px(5, 27, cha[5])

    c.rect(24, 25, 28, 28, dwd[0])
    c.rect(25, 25, 27, 27, dwd[1])
    c.px(25, 25, dwd[3])
    c.px(26, 27, cha[4])

    # Cushion contact shadow cast onto platform top
    c.ellipse(16.0, 17.0, 10.6, 5.6, dwd[0])
    c.ellipse(15.5, 16.5, 10.2, 5.4, dwd[1])

    # --- 2) Thick Round Woven Golden Straw Meditation Cushion (Podan) ---
    # Lower 3/4 cylindrical bolster wall + outline (cx=15.5, cy=15.4, rx=10.2, ry=5.6)
    for y in range(7, 23):
        for x in range(5, 27):
            dx_b = (x - 15.5) / 10.2
            dy_b = (y - 15.4) / 5.6
            dx_t = (x - 15.5) / 10.0
            dy_t = (y - 12.6) / 5.3
            in_bot = (dx_b * dx_b + dy_b * dy_b) <= 1.0
            in_top = (dx_t * dx_t + dy_t * dy_t) <= 1.0
            in_mid = (5.4 <= x <= 25.6) and (12.6 <= y <= 15.4)
            if in_bot or in_top or in_mid:
                c.px(x, y, cha[0])

    # Plump 3/4 vertical braided straw bolster side (y=13..20)
    for y in range(13, 21):
        for x in range(6, 26):
            dx_b = (x - 15.5) / 9.3
            dy_b = (y - 15.1) / 4.8
            if (dx_b * dx_b + dy_b * dy_b) <= 1.0 or (y <= 15 and 6.2 <= x <= 24.8):
                # Directional cylindrical lighting from top-left + braided vertical straw ribs
                rib = (x + (y % 2)) % 3
                if x < 10:
                    col = cha[6] if rib == 0 else cha[5]
                elif x < 16:
                    col = cha[6] if rib == 0 else (cha[5] if rib == 1 else cha[4])
                elif x < 21:
                    col = cha[5] if rib == 0 else (cha[4] if rib == 1 else cha[3])
                else:
                    col = cha[4] if rib == 0 else cha[2]
                if y >= 19:
                    col = cha[2] if x < 17 else cha[1]
                c.px(x, y, col)

    # Top elliptical woven golden straw face (cx=15.5, cy=12.5, rx=9.1, ry=4.5)
    for y in range(8, 18):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.1
            dy = (y - 12.5) / 4.5
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                weave = (x + y) % 2
                # Braided outer piping ring (0.74 < d2 <= 1.0)
                if d2 > 0.74:
                    if dx + dy < -0.2:
                        col = org[5] if weave == 0 else cha[7]
                    elif dx + dy < 0.45:
                        col = cha[7] if weave == 0 else org[4]
                    else:
                        col = cha[5] if weave == 0 else cha[4]
                else:
                    # Inner woven straw surface with radial directional light
                    light = -0.6 * dx - 0.8 * dy
                    if light > 0.35:
                        col = cha[7] if weave == 0 else org[5]
                    elif light > -0.1:
                        col = cha[6] if weave == 0 else cha[7]
                    elif light > -0.45:
                        col = cha[5] if weave == 0 else cha[6]
                    else:
                        col = cha[4] if weave == 0 else cha[5]
                c.px(x, y, col)

    # Subtle radial straw crease stitches around central dimple
    for sx, sy, sc in (
        (12, 11, cha[4]), (13, 12, cha[4]),
        (19, 11, cha[4]), (18, 12, cha[4]),
        (12, 14, cha[4]), (13, 13, cha[3]),
        (19, 14, cha[3]), (18, 13, cha[3]),
    ):
        c.px(sx, sy, sc)

    # Central recessed crimson silk brocade tuft button
    c.rect(14, 12, 17, 13, mpl[1])
    c.px(15, 12, red[4])
    c.px(16, 12, red[3])
    c.px(15, 13, red[2])
    c.px(16, 13, mpl[2])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w01-med-jade (3x2 = 48x32, Class A)
# Smooth translucent pale-jade stone bed radiating subtle cool mist for inner-qi training.
# ---------------------------------------------------------------------------
def make_med_jade() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tea = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    mos = R["moss"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    kaw = R["kawara"]
    ink = R["ink"]

    # Chilled ground contact shadow + icy qi floor aura
    c.rect(3, 26, 44, 28, ink[0])
    c.hline(5, 42, 29, gls[1])
    c.hline(8, 20, 28, gls[2])
    c.hline(27, 39, 28, gls[2])

    # --- 1) Carved Dark-Slate Plinth & Cloud-Scroll Feet (x=4..43, y=21..28) ---
    # Recessed dark shadow channel beneath the jade slab
    c.rect(5, 22, 42, 26, ink[0])
    c.hline(6, 41, 23, gls[1])

    # Three heavy carved slate feet (left x=4..10, center x=21..26, right x=37..43)
    for fx0, fx1 in ((4, 10), (21, 26), (37, 43)):
        c.rect(fx0, 22, fx1, 28, kur[0])
        c.rect(fx0 + 1, 23, fx1 - 1, 27, kaw[2])
        c.hline(fx0 + 1, fx1 - 1, 23, gls[5])  # frost rime on top of stone foot
        c.vline(fx0 + 1, 24, 26, kaw[4])       # left chiseled light
        c.hline(fx0 + 2, fx1 - 2, 25, kur[1])  # carved cloud-scroll recess

    # --- 2) Monolithic Translucent Pale-Jade Stone Bed (x=2..45, y=5..22) ---
    c.rect(2, 5, 45, 22, fol[0])
    for cx, cy in ((2, 5), (45, 5), (2, 22), (45, 22)):
        c.px(cx, cy, None)

    # Top horizontal pale-jade sleeping slab (x=3..44, y=6..15)
    for y in range(6, 16):
        for x in range(3, 45):
            # Smooth icy translucent celadon-jade gradient (top-left bright frost to cool jade)
            t = (x - 3) / 41.0 * 0.55 + (y - 6) / 9.0 * 0.45
            if t < 0.25:
                col = cwh[5]
            elif t < 0.52:
                col = gls[6]
            elif t < 0.78:
                col = tea[5]
            else:
                col = mos[5] if (x + y) % 3 == 0 else tea[4]
            c.px(x, y, col)

    # Crisp crystalline top & left rim specular bevels
    c.hline(4, 38, 6, whi[6])
    c.hline(39, 44, 6, gls[6])
    c.vline(3, 7, 15, whi[6])
    c.vline(44, 7, 15, tea[3])

    # Internal translucent jade mineral veins (flowing diagonal icy & deep-jade ribbons)
    for vx, vy, vc in (
        (16, 7, whi[6]), (17, 8, whi[6]), (18, 8, gls[6]), (19, 9, tea[4]), (20, 10, tea[4]),
        (24, 12, tea[4]), (25, 13, tea[3]), (26, 13, tea[4]), (27, 14, whi[6]),
        (34, 7, gls[5]), (35, 8, tea[4]), (36, 9, whi[6]), (37, 9, whi[6]), (38, 10, gls[6]),
        (40, 12, tea[3]), (41, 13, tea[4]),
    ):
        c.px(vx, vy, vc)

    # Etched inner-qi lotus/meridian circulation seal in center of sleeping slab (cx=28, cy=11)
    c.ellipse(28.0, 11.0, 6.2, 2.8, tea[4])
    c.ellipse(28.0, 11.0, 5.2, 2.1, gls[6])
    c.hline(26, 30, 11, tea[3])
    c.vline(28, 9, 13, tea[3])
    c.px(28, 11, whi[6])
    for px_x in (20, 36):
        c.px(px_x, 11, tea[3])
        c.px(px_x + 1, 11, whi[6])

    # --- 3) Sculpted Cold-Jade Headrest Bolster on Left End (x=5..12, y=4..15) ---
    # Cast cool jade shadow immediately right of bolster
    c.vline(13, 6, 15, tea[3])
    c.vline(14, 7, 15, tea[4])

    c.rect(5, 4, 12, 15, tea[0])
    c.px(5, 4, None)
    c.px(12, 4, None)
    # Bolster curved top face (y=5..11)
    c.rect(6, 5, 11, 11, gls[6])
    c.hline(6, 10, 5, whi[6])
    c.vline(6, 5, 11, whi[6])
    c.vline(11, 6, 11, tea[5])
    c.rect(8, 7, 9, 9, tea[4])   # carved concave neck cradle
    c.px(8, 8, gls[5])
    # Bolster 3/4 front face (y=12..14)
    c.hline(6, 11, 12, whi[6])
    c.rect(6, 13, 11, 14, tea[3])
    c.hline(6, 9, 13, tea[4])

    # --- 4) Thick Chiseled 3/4 Front Vertical Jade Slab Face (x=3..44, y=16..21) ---
    # Front top chamfer highlight separating top plane from front vertical wall
    c.hline(3, 30, 16, whi[6])
    c.hline(31, 44, 16, gls[6])

    # Vertical translucent sea-jade thickness (y=17..21)
    c.rect(3, 17, 44, 21, tea[2])
    c.vline(3, 17, 21, tea[4])
    c.vline(44, 17, 21, tea[1])
    c.hline(3, 44, 21, tea[1])

    # Two recessed carved front panels with translucent icy facet highlights
    for px0, px1 in ((6, 22), (25, 41)):
        c.rect(px0, 18, px1, 20, tea[1])
        c.hline(px0, px1, 18, fol[2])
        c.hline(px0 + 1, px1 - 1, 20, tea[3])
        c.hline(px0 + 2, px0 + 6, 19, tea[4])
        c.px(px0 + 3, 19, gls[5])

    # --- 5) Subtle Cool Mist Wisps Radiating from Cold Jade (strictly binary alpha) ---
    # Upper drifting icy qi wisps
    for mx, my, mc in (
        (8, 2, whi[6]), (9, 2, gls[6]), (10, 3, cwh[4]),
        (19, 3, gls[6]), (20, 2, whi[6]), (21, 2, gls[5]),
        (32, 2, cwh[4]), (33, 1, whi[6]), (34, 2, gls[6]),
        (41, 3, gls[6]), (42, 4, tea[5]),
        # Lower edge chilled vapor wisps sinking beside plinth
        (1, 24, gls[5]), (2, 25, gls[6]),
        (15, 27, gls[6]), (16, 28, gls[5]),
        (31, 28, gls[5]), (32, 27, whi[6]),
        (45, 25, gls[6]), (46, 26, gls[5]),
    ):
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w01-med-inc (1x2 = 16x32, Class A)
# Delicate lotus-shaped bronze censer resting on a small carved wooden pedestal.
# ---------------------------------------------------------------------------
def make_med_inc() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    mid = R["midori"]
    red = R["red"]
    aka = R["aka"]
    crm = R["cream"]
    cwh = R["coolwhite"]
    kaw = R["kawara"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.rect(2, 28, 13, 30, asp[0])
    c.px(2, 30, None)
    c.px(13, 30, None)
    c.hline(4, 11, 30, asp[1])

    # --- 1) Small Carved Wooden High-Stand Pedestal (x=3..12, y=19..29) ---
    # Top stand platform (3/4 top plane y=19..20 + front rim y=21)
    c.rect(3, 19, 12, 22, dwd[0])
    c.hline(4, 11, 19, fwd[4])    # top-left lit wooden table edge
    c.hline(4, 11, 20, wod[4])    # top plane
    c.px(11, 20, wod[2])
    c.hline(4, 11, 21, dwd[2])    # front molding

    # Waisted neck & carved cloud apron (y=22..23)
    c.rect(4, 22, 11, 23, dwd[0])
    c.hline(5, 10, 22, dwd[1])
    c.hline(4, 11, 23, wod[3])
    c.px(7, 23, cha[6])           # tiny brass center inlay
    c.px(8, 23, cha[5])

    # Four slender carved cabriole legs + lower stretcher (y=24..29)
    c.rect(3, 24, 4, 29, dwd[0])
    c.vline(3, 24, 28, wod[3])    # front-left leg highlight
    c.vline(4, 24, 28, dwd[2])

    c.rect(11, 24, 12, 29, dwd[0])
    c.vline(11, 24, 28, dwd[2])   # front-right leg
    c.vline(12, 24, 28, dwd[0])

    # Inner back legs peeking for 3/4 depth
    c.vline(5, 24, 27, dwd[1])
    c.vline(10, 24, 27, dwd[1])
    # Stretcher cross-bar at y=26
    c.hline(4, 11, 26, dwd[0])
    c.hline(5, 10, 26, wod[2])

    # --- 2) Delicate Lotus-Shaped Burnished Bronze Censer (x=2..13, y=9..19) ---
    # Tripod bronze paw feet resting on wooden stand (y=18..19)
    for fx, fc in ((4, cha[5]), (7, cha[6]), (8, cha[4]), (11, cha[3])):
        c.px(fx, 18, cha[1])
        c.px(fx, 19, fc)

    # Outer dark bronze silhouette of lotus bowl (x=2..13, y=11..18)
    c.rect(3, 12, 12, 17, cha[0])
    c.px(2, 13, cha[0])
    c.px(2, 14, cha[0])
    c.px(13, 13, cha[0])
    c.px(13, 14, cha[0])
    c.hline(5, 10, 18, cha[0])

    # Sculpted overlapping bronze lotus petals (fanning left, center-left, center, right)
    # Outer flared side petal tips
    c.px(3, 13, org[5])
    c.px(3, 14, cha[6])
    c.px(12, 13, cha[5])
    c.px(12, 14, cha[3])

    # Left lotus petal (x=4..5, y=12..16)
    c.px(4, 12, org[5])
    c.vline(4, 13, 15, cha[7])
    c.px(4, 16, cha[5])
    c.vline(5, 13, 16, cha[4])
    c.px(5, 17, mid[3])           # subtle antique bronze patina in petal valley

    # Center prominent lotus petal (x=6..9, y=12..17)
    c.hline(7, 8, 12, org[5])
    c.vline(6, 13, 16, cha[5])
    c.vline(7, 13, 16, cha[7])    # bright burnished petal ridge
    c.vline(8, 13, 16, org[4])
    c.vline(9, 13, 16, cha[3])
    c.hline(6, 9, 17, cha[4])

    # Right shaded lotus petal (x=10..11, y=12..16)
    c.px(10, 12, cha[6])
    c.vline(10, 13, 16, cha[4])
    c.px(10, 17, cha[2])
    c.vline(11, 13, 15, cha[3])
    c.px(11, 16, cha[2])

    # Censer mouth rim & white sandalwood ash bed (x=4..11, y=10..11)
    c.hline(4, 11, 11, cha[1])
    c.hline(5, 10, 10, cha[5])
    c.px(5, 10, cha[7])
    c.hline(6, 9, 11, kin[4])     # fine white sandalwood ash

    # Standing sandalwood incense stick + glowing red-amber ember tip (x=7..8, y=8..10)
    c.px(7, 10, cha[4])
    c.px(7, 9, cha[3])
    c.px(7, 8, org[5])            # glowing sandalwood tip
    c.px(8, 8, red[3])

    # --- 3) Graceful Curling Sandalwood Smoke Trail (y=1..7) ---
    for sx, sy, sc in (
        (8, 7, aka[7]),
        (9, 6, crm[6]), (8, 6, crm[4]),
        (9, 5, cwh[5]),
        (8, 4, cwh[5]), (7, 4, cwh[3]),
        (7, 3, cwh[4]),
        (7, 2, kaw[6]), (8, 2, kaw[5]),
        (8, 1, kaw[6]),
    ):
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 4. mu-w01-med-scr (2x3 = 32x48, Class A)
# Standing dark wood frame holding a calligraphy hanging scroll of inner-qi verses.
# ---------------------------------------------------------------------------
def make_med_scr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    cha = R["cha"]
    tea = R["teal"]
    til = R["tile"]
    crm = R["cream"]
    aka = R["aka"]
    ink = R["ink"]
    red = R["red"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath twin trestle feet and lower lattice
    c.rect(2, 43, 29, 45, asp[0])
    c.hline(4, 27, 46, asp[1])
    c.px(2, 45, None)
    c.px(29, 45, None)

    # --- 1) Standing Dark Ebony Wood Frame (x=1..30, y=2..45) ---
    # Twin 3/4 trestle shoe-feet bases (left x=2..8, right x=23..29, y=39..45)
    for fx0, fx1 in ((2, 8), (23, 29)):
        # Rear stabilizer heel (y=39..41)
        c.rect(fx0 + 1, 39, fx1 - 1, 41, dwd[0])
        c.hline(fx0 + 2, fx1 - 2, 40, wod[3])
        # Front projecting carved shoe foot (y=41..45)
        c.rect(fx0, 41, fx1, 45, dwd[0])
        c.px(fx0, 41, None)
        c.px(fx1, 41, None)
        c.hline(fx0 + 1, fx1 - 1, 42, wod[4])
        c.rect(fx0 + 1, 43, fx1 - 1, 44, dwd[2])
        # Brass toe ferrule
        c.hline(fx0 + 2, fx1 - 2, 44, cha[5])
        c.px(fx0 + 2, 44, cha[6])

    # Carved lower horizontal fretwork lattice stretcher (x=6..25, y=38..41)
    c.rect(6, 38, 25, 41, dwd[0])
    c.hline(7, 24, 38, wod[4])    # top rail highlight
    c.hline(7, 24, 41, dwd[1])    # bottom rail
    # Openwork fret teeth along y=39..40
    for lx in range(8, 24):
        if lx % 3 == 1:
            c.px(lx, 39, None)
            c.px(lx, 40, asp[0])
        else:
            c.px(lx, 39, dwd[3])
            c.px(lx, 40, dwd[2])

    # Twin vertical ebony posts (left x=4..6, right x=25..27, y=5..42)
    for px0 in (4, 25):
        c.rect(px0, 5, px0 + 2, 42, dwd[0])
        c.vline(px0 + 1, 6, 41, wod[4] if px0 == 4 else dwd[3])
        # Brass mounting rings around vertical pillars
        for by in (12, 24, 35):
            c.hline(px0, px0 + 2, by, cha[4])
            c.px(px0 + 1, by, cha[6])

    # Classical upturned scholar's top header beam (x=1..30, y=2..7)
    c.rect(2, 4, 29, 7, dwd[0])
    # Upturned cloud-horn ends on left & right
    c.rect(1, 2, 3, 5, dwd[0])
    c.px(1, 5, None)
    c.px(2, 3, wod[5])
    c.px(3, 4, wod[4])

    c.rect(28, 2, 30, 5, dwd[0])
    c.px(30, 5, None)
    c.px(29, 3, wod[3])
    c.px(28, 4, dwd[3])

    # Main top beam planes
    c.hline(3, 27, 4, wod[5])     # 3/4 top edge gleam
    c.hline(3, 28, 5, dwd[3])     # front beam upper
    c.hline(3, 28, 6, dwd[2])     # front beam lower

    # Carved central gold-and-jade sect plaque on header (x=13..18, y=2..6)
    c.rect(13, 2, 18, 6, dwd[0])
    c.frame(14, 3, 17, 5, cha[6])
    c.hline(15, 16, 4, tea[5])

    # Brass hanging hooks & crimson silk hanging cord (y=7..8)
    c.px(15, 7, cha[6])
    c.px(16, 7, cha[5])
    c.line(15, 7, 11, 9, red[2])
    c.line(16, 7, 20, 9, red[2])

    # --- 2) Hanging Calligraphy Scroll of Inner-Qi Verses (x=7..24, y=8..37) ---
    # Top scroll wooden rod + brass end caps (x=7..24, y=8..9)
    c.hline(8, 23, 9, dwd[0])
    c.hline(9, 22, 9, wod[4])
    c.px(8, 9, cha[6])
    c.px(23, 9, cha[5])

    # Outer scroll outline (x=8..23, y=10..35)
    c.rect(8, 10, 23, 35, ink[0])

    # Top & bottom indigo-celadon silk brocade mounting borders
    c.rect(9, 10, 22, 12, til[2])
    c.hline(9, 20, 10, til[4])    # top silk sheen
    for bx in range(10, 22, 3):
        c.px(bx, 11, til[4])      # subtle brocade pattern
    c.hline(9, 22, 13, cha[5])    # thin gold brocade trim strip

    c.rect(9, 33, 22, 34, til[2])
    c.hline(9, 22, 33, cha[4])    # lower gold trim strip
    for bx in range(11, 22, 3):
        c.px(bx, 34, til[3])

    # Vertical silk side borders (x=9 and x=22)
    c.vline(9, 14, 32, til[3])
    c.vline(22, 14, 32, til[2])

    # Main handmade Xuan paper field (x=10..21, y=14..32)
    for y in range(14, 33):
        for x in range(10, 22):
            if x + y < 29:
                col = crm[6]
            elif x + y < 42:
                col = crm[5]
            else:
                col = crm[4]
            c.px(x, y, col)
    # Warm top-left candlelight kiss on paper corner
    c.hline(10, 14, 14, aka[7])
    c.vline(10, 14, 17, aka[7])

    # Crisp vertical columns of Inner-Qi Brush Calligraphy (심법 구결)
    # Column 1 (Rightmost main verse, x=19..20, y=16..30)
    for cy_pos, strokes in (
        (16, ((19, 16, ink[0]), (20, 16, ink[1]), (19, 17, ink[0]), (20, 18, ink[1]))),
        (20, ((19, 20, ink[1]), (20, 20, ink[0]), (19, 21, ink[0]), (20, 21, ink[2]), (19, 22, ink[1]))),
        (24, ((20, 24, ink[0]), (19, 25, ink[0]), (20, 25, ink[1]), (20, 26, ink[0]))),
        (28, ((19, 28, ink[0]), (20, 28, ink[1]), (19, 29, ink[1]), (20, 30, ink[0]))),
    ):
        for sx, sy, sc in strokes:
            c.px(sx, sy, sc)

    # Column 2 (Middle verse, x=16..17, y=16..29)
    for sx, sy, sc in (
        (16, 16, ink[0]), (17, 16, ink[2]), (16, 17, ink[1]), (17, 17, ink[0]),
        (17, 19, ink[0]), (16, 20, ink[0]), (17, 20, ink[1]), (16, 21, ink[2]),
        (16, 23, ink[1]), (17, 23, ink[0]), (16, 24, ink[0]), (17, 25, ink[1]),
        (16, 27, ink[0]), (17, 28, ink[0]), (16, 28, ink[2]),
    ):
        c.px(sx, sy, sc)

    # Left zone (x=11..14): Inner-Qi Meridian Diagram (y=16..24) + Cinnabar Red Sect Seal (y=27..30)
    # Meridian orbit & meditating figure motif
    c.px(12, 16, ink[1])          # head
    c.px(13, 16, red[3])          # upper crown qi point (백회혈)
    c.hline(11, 14, 18, ink[2])   # shoulders
    c.vline(12, 18, 22, ink[1])   # central Ren/Du meridian line
    c.vline(13, 18, 22, ink[2])
    c.px(12, 21, red[3])          # glowing crimson Dantian core (단전)
    c.px(13, 21, red[4])
    c.hline(11, 14, 23, ink[1])   # crossed lotus knees

    # Square cinnabar red sect seal stamp (x=11..13, y=27..29)
    c.rect(11, 27, 13, 29, red[2])
    c.px(11, 27, red[3])
    c.px(12, 28, crm[6])          # crisp negative-space seal glyph stroke
    c.px(13, 29, red[3])

    # Heavy bottom ebony roller dowel + pale-jade end knobs (x=6..25, y=35..36)
    c.rect(8, 35, 23, 36, dwd[0])
    c.hline(9, 22, 35, wod[4])
    c.hline(9, 22, 36, dwd[2])
    # Protruding translucent pale-jade roller knobs on left & right ends
    c.rect(6, 35, 7, 36, tea[4])
    c.px(6, 35, whi[6])
    c.rect(24, 35, 25, 36, tea[4])
    c.px(24, 35, tea[5])
    c.px(25, 36, tea[2])

    # Hanging crimson silk scroll tassel at bottom center (x=15..16, y=37..38)
    c.px(15, 37, cha[6])
    c.px(16, 37, red[3])
    c.px(15, 38, red[3])
    c.px(16, 38, red[2])

    return c


# ---------------------------------------------------------------------------
# 5. mu-w01-med-tea (2x2 = 32x32, Class A)
# Low natural-root wooden tea tray with clay Zisha teapot and tiny porcelain cups.
# ---------------------------------------------------------------------------
def make_med_tea() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    ear = R["earth"]
    cha = R["cha"]
    brk = R["brick"]
    aka = R["aka"]
    tea = R["teal"]
    mid = R["midori"]
    red = R["red"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    ink = R["ink"]
    asp = R["asphalt"]

    # Organic ground contact shadow following gnarled root base
    c.rect(3, 25, 28, 28, asp[0])
    c.hline(6, 25, 29, asp[1])
    for rx, ry in ((3, 25), (3, 28), (28, 25), (28, 28), (16, 28), (17, 28)):
        c.px(rx, ry, None)

    # --- 1) Low Natural-Root Burl Wooden Tea Table (x=2..29, y=8..27) ---
    # Sculptural organic live-edge burl slab silhouette
    for y in range(8, 24):
        for x in range(2, 30):
            # Organic undulating live-edge margins
            left_x = 3 if y in (8, 9, 22, 23) else (2 if 11 <= y <= 19 else 3)
            right_x = 28 if y in (8, 9, 22, 23) else (29 if 12 <= y <= 20 else 28)
            if left_x <= x <= right_x:
                # Natural burl notches along back-right & front-center
                if y == 8 and (x < 5 or x > 25 or 19 <= x <= 21):
                    continue
                if y == 23 and (x < 4 or x > 27 or 15 <= x <= 17):
                    continue
                c.px(x, y, dwd[0])

    # Top organic burl tabletop plane (y=9..19)
    for y in range(9, 20):
        for x in range(3, 29):
            if tuple(c.buf[y, x]) == (0, 0, 0, 0):
                continue
            # Keep 1px outer dark bark contour
            if tuple(c.buf[y - 1, x]) == (0, 0, 0, 0) or tuple(c.buf[y, x - 1]) == (0, 0, 0, 0) or tuple(c.buf[y, x + 1]) == (0, 0, 0, 0):
                continue
            # Golden live-edge sapwood rim on top-left, warm swirling burl wood interior
            if y <= 10 or x <= 5:
                col = cha[6] if (x + y) % 3 == 0 else fwd[4]
            elif x + y < 34:
                col = fwd[3] if (x * 2 + y) % 4 != 0 else ear[3]
            else:
                col = fwd[2] if (x + y) % 3 != 0 else wod[3]
            c.px(x, y, col)

    # Recessed dark ebony/stone slatted drainage tea-sea tray inset (x=7..25, y=11..18)
    c.rect(7, 11, 25, 18, dwd[1])
    c.hline(7, 25, 11, dwd[0])
    c.vline(7, 11, 18, dwd[0])
    c.hline(8, 24, 18, fwd[3])    # bottom inner bevel catching top-left light
    c.vline(25, 12, 18, fwd[2])   # right inner bevel catching top-left light
    for sy in (13, 15, 17):
        c.hline(8, 24, sy, dwd[2])  # drainage slats

    # Gnarled 3/4 front bark apron & twisted root legs (y=20..27)
    for x in range(3, 29):
        if tuple(c.buf[20, x])[3] == 255:
            c.px(x, 20, cha[5] if x < 14 else fwd[3])  # live-edge front lip highlight
        if tuple(c.buf[21, x])[3] == 255:
            c.px(x, 21, wod[2] if x < 18 else dwd[2])
        if tuple(c.buf[22, x])[3] == 255:
            c.px(x, 22, dwd[1])

    # Three twisted root legs (left x=4..8, center-left x=12..14, right x=23..27)
    # Left gnarled root foot
    c.rect(4, 23, 8, 27, dwd[0])
    c.px(4, 27, None)
    c.rect(5, 23, 7, 26, wod[2])
    c.vline(5, 23, 25, ear[2])
    # Center twisted root tendril
    c.rect(12, 23, 14, 26, dwd[0])
    c.vline(13, 23, 25, dwd[2])
    # Right gnarled root foot
    c.rect(23, 23, 27, 27, dwd[0])
    c.px(27, 27, None)
    c.rect(24, 23, 26, 26, dwd[2])
    c.px(24, 23, wod[3])

    # Folded celadon-linen tea cloth draped on front-left corner of burl table (x=4..7, y=17..21)
    c.rect(4, 17, 7, 20, tea[1])
    c.rect(4, 17, 6, 19, tea[4])
    c.px(4, 17, tea[5])
    c.hline(4, 6, 20, tea[3])

    # --- 2) Clay Zisha Teapot (자사호, x=6..16, y=8..16) ---
    # Contact shadow on tray
    c.hline(9, 14, 16, dwd[0])

    # Plump round Yixing purple-red clay body (x=8..14, y=10..15)
    c.rect(8, 10, 14, 15, dwd[0])
    c.px(8, 10, None)
    c.px(14, 10, None)
    c.rect(9, 11, 13, 14, brk[3])
    c.hline(9, 12, 11, brk[5])    # smooth clay shoulder sheen
    c.px(9, 12, aka[6])           # top-left specular highlight
    c.px(10, 12, brk[5])
    c.vline(13, 12, 14, brk[2])   # shaded right belly
    c.hline(9, 13, 14, brk[2])

    # Fitted round clay lid + pearl knob (x=9..13, y=8..10)
    c.hline(9, 13, 10, brk[4])
    c.hline(10, 12, 9, brk[5])
    c.px(11, 8, aka[6])           # pearl finial knob

    # Curved loop ear handle on left (x=6..7, y=11..14)
    c.px(7, 11, brk[4])
    c.px(6, 12, brk[4])
    c.px(6, 13, brk[2])
    c.px(7, 14, brk[2])

    # Short conical pouring spout on right (x=15..16, y=11..13) + delicate hot steam wisp
    c.px(15, 13, brk[2])
    c.px(15, 12, brk[4])
    c.px(16, 11, brk[5])
    c.px(16, 9, whi[6])           # hot tea steam wisp
    c.px(17, 8, crm[4])

    # --- 3) Small Celadon Tea Caddy & Three Tiny Porcelain Teacups (x=18..25, y=8..17) ---
    # Small celadon tea leaf jar at back-right (x=18..21, y=8..12)
    c.rect(18, 9, 21, 12, tea[1])
    c.rect(19, 9, 20, 11, tea[4])
    c.px(19, 10, tea[5])
    c.hline(19, 20, 8, red[3])    # crimson cloth-wrapped stopper

    # Three tiny white porcelain teacups filled with amber-green tea liquor
    for cx_cup, cy_cup in ((22, 11), (18, 14), (22, 15)):
        # 3x3 crisp miniature porcelain cup
        c.rect(cx_cup, cy_cup, cx_cup + 2, cy_cup + 2, ink[1])
        c.px(cx_cup, cy_cup, whi[6])          # bright porcelain rim left
        c.px(cx_cup + 2, cy_cup, cwh[4])      # porcelain rim right
        c.px(cx_cup + 1, cy_cup, mid[5] if cx_cup == 18 else cha[6])  # glowing tea inside
        c.px(cx_cup, cy_cup + 1, whi[6])      # white porcelain belly left
        c.px(cx_cup + 1, cy_cup + 1, cwh[5])  # porcelain belly center
        c.px(cx_cup + 2, cy_cup + 1, cwh[3])  # shaded right curve
        c.px(cx_cup, cy_cup + 2, None)
        c.px(cx_cup + 2, cy_cup + 2, None)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w01-med-qin (3x2 = 48x32, Class A)
# Slender polished table cradling a traditional seven-string guqin zither.
# ---------------------------------------------------------------------------
def make_med_qin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    mpl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    tea = R["teal"]
    whi = R["white"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow under slender scholar table legs
    c.rect(3, 26, 11, 29, asp[0])
    c.rect(36, 26, 44, 29, asp[0])
    c.hline(11, 36, 27, asp[0])
    c.hline(6, 41, 28, asp[1])

    # --- 1) Slender Polished Ebony Guqin Table (x=2..45, y=8..28) ---
    # Upturned Ming scholar scroll ends (*qiaotou*) on left (x=2..3) & right (x=44..45)
    c.rect(2, 8, 4, 18, dwd[0])
    c.px(2, 8, wod[5])
    c.vline(3, 9, 17, wod[4])

    c.rect(43, 8, 45, 18, dwd[0])
    c.px(45, 8, wod[4])
    c.vline(44, 9, 17, dwd[3])

    # Main 3/4 ebony tabletop plane (x=4..43, y=9..18)
    c.rect(4, 9, 43, 18, dwd[0])
    for y in range(10, 18):
        for x in range(5, 43):
            # Mirror-polished dark ebony with diagonal top-left gloss bands
            diag = x + y * 2
            if 18 <= diag <= 23 or 32 <= diag <= 35:
                col = dwd[3]
            elif x + y < 28:
                col = dwd[2]
            else:
                col = dwd[1]
            c.px(x, y, col)
    c.hline(5, 36, 9, wod[4])     # back edge catchlight
    c.hline(5, 42, 17, dwd[3])    # front top bevel

    # Front molding & pierced cloud-scroll apron (x=3..44, y=18..21)
    c.hline(3, 28, 18, wod[4])
    c.hline(29, 44, 18, dwd[4])
    c.rect(3, 19, 44, 20, dwd[0])
    c.hline(4, 43, 19, dwd[2])
    # Subtle gold inlay accents along front apron
    for gx in (9, 23, 24, 38):
        c.px(gx, 19, cha[6])
    # Scalloped cloud apron cutouts along y=20..21
    for sx0, sx1 in ((4, 11), (20, 27), (36, 43)):
        c.hline(sx0, sx1, 20, dwd[1])
        c.hline(sx0, sx1, 21, dwd[0])

    # Slender double-post scholar legs + 3/4 side stretchers (y=21..28)
    # Left front leg pair (x=4..6, y=21..28) & back leg (x=8..9, y=21..26)
    c.rect(4, 21, 6, 28, dwd[0])
    c.vline(5, 21, 27, wod[4])
    c.rect(8, 21, 9, 26, dwd[0])
    c.vline(8, 21, 25, dwd[2])
    c.hline(6, 8, 24, wod[3])     # 3/4 side stretcher bar
    c.px(5, 27, cha[5])           # brass foot cap

    # Right front leg pair (x=41..43, y=21..28) & back leg (x=38..39, y=21..26)
    c.rect(41, 21, 43, 28, dwd[0])
    c.vline(42, 21, 27, dwd[3])
    c.rect(38, 21, 39, 26, dwd[0])
    c.vline(39, 21, 25, dwd[1])
    c.hline(39, 41, 24, dwd[2])   # 3/4 side stretcher bar
    c.px(42, 27, cha[4])          # brass foot cap

    # --- 2) Traditional Seven-String Guqin Zither (칠현금, x=7..41, y=7..16) ---
    # Contact shadow of guqin on polished table
    c.hline(8, 40, 16, dwd[0])

    # Asymmetric sculpted Guqin body (broader head on right x=33..41, waisted mid, slender tail on left x=7..14)
    for x in range(7, 42):
        if x <= 13:
            y_top, y_bot = 9, 14   # slender tail (jiaowei)
        elif x in (18, 19, 20, 28, 29):
            y_top, y_bot = 9, 14   # crescent waist indentations (fengyao)
        elif x <= 32:
            y_top, y_bot = 8, 15   # mid soundboard
        else:
            y_top, y_bot = 7, 15   # broad head (etou)
        c.vline(x, y_top, y_bot, dwd[0])
        for y in range(y_top + 1, y_bot):
            # Rich crimson-black lacquer body shading
            c.px(x, y, mpl[1] if (x + y) % 3 == 0 else dwd[2])
        # Upper soundboard bevel sheen
        c.px(x, y_top, mpl[3] if x < 28 else dwd[4])

    # Hardwood bridge (Yueshan) on right head (x=38..39, y=8..14) & pale-jade tail nut (Longyin, x=8, y=10..13)
    c.vline(38, 8, 14, fwd[4])
    c.vline(39, 8, 14, wod[3])
    c.px(38, 8, cha[7])
    c.vline(8, 10, 13, tea[5])

    # Thirteen mother-of-pearl pitch markers (Hui) dotted along upper soundboard edge (y=9)
    for hx in (11, 13, 15, 17, 19, 21, 23, 25, 27, 29, 31, 33, 35):
        c.px(hx, 9, whi[6] if hx % 4 == 3 else gls[6])

    # Tensioned golden-silk strings spanning from bridge (x=37) to tail nut (x=9)
    # Three crisp luminous string courses + alternating fine darker courses across y=10..14
    for sx in range(9, 38):
        c.px(sx, 10, cha[6] if sx % 2 == 0 else cha[5])
        c.px(sx, 11, mpl[0])
        c.px(sx, 12, aka[6] if sx % 2 == 1 else cha[6])
        c.px(sx, 13, dwd[1])
        c.px(sx, 14, cha[5] if sx % 2 == 0 else cha[4])

    # Crimson silk tuning tassels (*qinsui*) draping gracefully over right front apron (x=38..40, y=16..23)
    c.vline(39, 16, 22, red[3])
    c.px(39, 18, tea[5])          # pale jade bead threaded on tassel
    c.px(38, 21, red[2])
    c.px(38, 22, red[3])
    c.px(40, 22, red[2])
    c.px(39, 23, red[4])

    return c


# ---------------------------------------------------------------------------
# 7. mu-w01-med-braz (2x2 = 32x32, Class A)
# Round burnished brass charcoal brazier filled with glowing ember ash and iron tongs.
# ---------------------------------------------------------------------------
def make_med_braz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    stn = R["stone"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.ellipse(15.5, 27.0, 11.5, 3.0, asp[0])
    c.hline(7, 24, 29, asp[1])

    # --- 1) Circular Dark-Stone Heat Base & Brass Lion-Paw Tripod Feet (y=22..28) ---
    c.ellipse(15.5, 25.5, 9.8, 2.6, kur[0])
    c.ellipse(15.5, 25.0, 8.8, 2.0, kur[2])
    c.hline(9, 18, 24, stn[3])

    # Three heavy burnished brass paw feet (left x=5..8, front x=14..17, right x=23..26)
    for fx0, fx1, fy0, fy1, hi in (
        (5, 8, 22, 26, cha[7]),
        (14, 17, 24, 28, cha[6]),
        (23, 26, 22, 26, cha[5]),
    ):
        c.rect(fx0, fy0, fx1, fy1, cha[0])
        c.rect(fx0 + 1, fy0 + 1, fx1 - 1, fy1 - 1, cha[4])
        c.px(fx0 + 1, fy0 + 1, hi)
        c.px(fx0 + 1, fy1 - 1, cha[6])

    # --- 2) Plump Burnished Brass Cauldron Belly & Side Ring Handles (y=8..25) ---
    # Twin brass beast-lug ring handles on left (x=2..4) and right (x=27..29)
    c.rect(2, 15, 4, 19, cha[0])
    c.px(3, 15, cha[7])
    c.px(2, 17, org[5])
    c.px(3, 17, asp[0])           # open ring hole
    c.px(3, 18, cha[6])

    c.rect(27, 15, 29, 19, cha[0])
    c.px(28, 15, cha[5])
    c.px(29, 17, cha[4])
    c.px(28, 17, asp[0])          # open ring hole
    c.px(28, 18, cha[3])

    # Rounded brass cauldron body (union of rim ellipse cy=12.0 and belly ellipse cy=17.5)
    for y in range(6, 26):
        for x in range(4, 28):
            dx_r = (x - 15.5) / 11.4
            dy_r = (y - 12.0) / 5.4
            dx_b = (x - 15.5) / 11.2
            dy_b = (y - 17.2) / 7.4
            in_rim = (dx_r * dx_r + dy_r * dy_r) <= 1.0
            in_bel = (dx_b * dx_b + dy_b * dy_b) <= 1.0 and y >= 12
            if in_rim or in_bel:
                c.px(x, y, cha[0])

    # Metallic cylindrical-spherical shading across front brass belly (y=13..23)
    for y in range(13, 24):
        for x in range(5, 27):
            if tuple(c.buf[y, x])[3] == 0:
                continue
            # Keep 1px dark bronze outer outline
            if (
                tuple(c.buf[y, x - 1])[3] == 0
                or tuple(c.buf[y, x + 1])[3] == 0
                or tuple(c.buf[y + 1, x])[3] == 0
            ):
                continue
            # Directional top-left burnished brass specular + right bronze core shadow + rim bounce
            nx = (x - 15.5) / 10.5
            ny = (y - 16.5) / 7.0
            if -0.75 <= nx <= -0.25 and ny < 0.45:
                col = org[5] if (-0.6 <= nx <= -0.4 and ny < 0.15) else cha[7]
            elif nx < 0.1:
                col = org[4] if ny < 0.2 else cha[6]
            elif nx < 0.52:
                col = cha[5] if ny < 0.15 else cha[4]
            elif nx < 0.82:
                col = cha[2] if ny > 0.1 else cha[3]
            else:
                col = cha[4]  # subtle right-edge metallic bounce
            c.px(x, y, col)

    # Embossed decorative waist band + brass rivets around y=19..20
    for x in range(6, 26):
        if tuple(c.buf[19, x])[3] == 255 and tuple(c.buf[19, x - 1])[3] == 255 and tuple(c.buf[19, x + 1])[3] == 255:
            c.px(x, 19, cha[3] if x > 14 else cha[4])
            if x % 4 == 1:
                c.px(x, 20, cha[7] if x < 16 else cha[5])

    # --- 3) Wide Rolled Brass Rim & Glowing Charcoal Ember Ash Bed (cy=11.8) ---
    for y in range(7, 18):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.4
            dy = (y - 11.8) / 4.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.66:
                    # Rolled brass rim lip
                    if dx + dy < -0.25:
                        col = org[5]
                    elif dx + dy < 0.35:
                        col = cha[7]
                    else:
                        col = cha[5] if dx < 0.4 else cha[4]
                    c.px(x, y, col)
                elif d2 > 0.52:
                    # Inner brass bowl shadow lip
                    c.px(x, y, cha[1] if dy < 0 else cha[3])
                else:
                    # Fine warm white-grey wood ash bed inside brazier
                    c.px(x, y, kin[4] if (x + y) % 2 == 0 else stn[4])

    # Cracked dark pine charcoal chunks + blazing crimson-orange live embers in center
    c.ellipse(15.5, 11.8, 5.8, 2.3, brk[3])
    for ex, ey, ec in (
        # Dark cracked charcoal pieces
        (11, 11, kur[1]), (12, 11, kur[2]), (14, 10, kur[1]), (15, 10, kur[2]),
        (19, 11, kur[1]), (20, 12, kur[1]), (14, 13, kur[2]), (17, 13, kur[1]),
        # Blazing crimson & orange ember fissures between charcoal lumps
        (12, 12, red[3]), (13, 12, org[4]), (13, 11, org[5]), (14, 11, aka[7]),
        (15, 11, org[4]), (16, 11, red[3]), (16, 12, org[5]), (17, 12, aka[7]),
        (18, 12, org[4]), (18, 11, org[5]), (15, 12, red[4]), (19, 12, red[2]),
    ):
        c.px(ex, ey, ec)

    # --- 4) Forged Iron Fire Tongs Resting Diagonally Across Right Rim (x=17..29, y=5..13) ---
    # Two slender iron prongs dipping into embers up to looped handle overhanging upper-right
    c.line(17, 12, 26, 6, kur[1])
    c.line(19, 13, 27, 7, kur[0])
    # Cool steel highlight along upper tong shaft + warm ember glow at prong tips
    for tx, ty, tc in (
        (17, 12, org[4]), (19, 13, org[3]),
        (19, 11, ibu[4]), (21, 9, ibu[5]), (23, 8, ibu[5]), (25, 7, ibu[6]),
        # Forged ring loop handle at top-right (x=26..29, y=5..7)
        (26, 5, kur[1]), (27, 5, ibu[5]), (28, 5, kur[1]),
        (29, 6, kur[1]), (28, 7, kur[0]), (27, 6, None),
    ):
        if tc is not None:
            c.px(tx, ty, tc)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w01-med-lamp (1x2 = 16x32, Class A)
# Warm timber-framed paper floor lantern casting a soft amber glow.
# ---------------------------------------------------------------------------
def make_med_lamp() -> Canvas:
    c = Canvas(1, 2)  # 16x32
    dwd = R["darkwood"]
    wod = R["wood"]
    fwd = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow + soft warm amber floor spill
    c.rect(2, 28, 13, 30, asp[0])
    c.px(2, 30, None)
    c.px(13, 30, None)
    c.hline(5, 10, 29, cha[1])
    c.hline(6, 9, 29, cha[2])

    # --- 1) Stepped Dark-Timber Base Plinth & Corner Feet (x=2..13, y=25..29) ---
    # Corner block feet (left x=2..4, right x=11..13) with open gap under center
    c.rect(2, 26, 4, 29, dwd[0])
    c.px(3, 27, wod[2])
    c.px(3, 28, dwd[2])

    c.rect(11, 26, 13, 29, dwd[0])
    c.px(12, 27, dwd[2])
    c.px(12, 28, dwd[1])

    # Lower wooden sill catching warm downward lantern glow (x=2..13, y=25..26)
    c.rect(2, 25, 13, 26, dwd[0])
    c.hline(3, 12, 25, cha[5])
    c.hline(5, 10, 25, org[4])    # warm amber bounce on wooden sill
    c.hline(3, 12, 26, dwd[2])

    # --- 2) Timber Corner Posts & Glowing Hanji Paper Panels (x=2..13, y=10..24) ---
    c.rect(2, 10, 13, 24, dwd[0])
    # Left & right vertical dark-wood corner posts (x=2..3 and x=12..13)
    c.vline(3, 10, 24, wod[3])
    c.vline(12, 10, 24, dwd[2])

    # Warm translucent Hanji paper window (x=4..11, y=10..24)
    # Radial oil-wick amber light centered around (7.5, 18.0)
    for y in range(10, 25):
        for x in range(4, 12):
            dist = math.hypot((x - 7.5) * 1.15, (y - 18.0) * 0.78)
            if dist < 1.3:
                col = whi[6] if y == 18 else aka[7]
            elif dist < 2.7:
                col = org[5]
            elif dist < 4.3:
                col = org[4] if (x + y) % 2 == 0 else cha[7]
            elif dist < 6.0:
                col = cha[6]
            else:
                col = cha[5] if y < 14 else org[3]
            c.px(x, y, col)

    # Delicate wooden muntin lattice bars framing the glowing paper
    c.hline(4, 11, 13, wod[3])    # upper horizontal lattice bar
    c.hline(4, 11, 21, wod[3])    # lower horizontal lattice bar
    # Corner wooden fret accents inside paper frame
    for fx, fy in ((4, 10), (11, 10), (4, 14), (11, 14), (4, 20), (11, 20), (4, 24), (11, 24)):
        c.px(fx, fy, wod[2])

    # --- 3) 3/4 Overhanging Wooden Canopy Lid & Handle Bail (x=1..14, y=3..9) ---
    # Top arched wooden/brass carrying bail (x=5..10, y=3..5)
    c.hline(6, 9, 3, dwd[0])
    c.px(7, 3, cha[6])            # brass top ring
    c.px(8, 3, cha[5])
    c.px(5, 4, dwd[0])
    c.px(6, 4, wod[4])
    c.px(9, 4, dwd[2])
    c.px(10, 4, dwd[0])

    # Visible 3/4 square wooden top cap plane (x=2..13, y=5..7)
    c.rect(2, 5, 13, 7, dwd[0])
    c.hline(3, 12, 5, fwd[4])     # top-left lit bevel
    c.rect(3, 6, 12, 7, wod[3])
    c.vline(3, 6, 7, fwd[3])
    c.hline(5, 10, 6, dwd[2])     # recessed top lid panel

    # Projecting front eave lip & crisp underside shadow (x=1..14, y=8..9)
    c.hline(1, 14, 8, dwd[0])
    c.hline(2, 13, 8, wod[4])
    c.px(2, 8, fwd[4])
    c.hline(1, 14, 9, dwd[0])
    c.hline(3, 12, 10, wod[2])    # eave shadow softly lit by paper underneath

    return c


# ---------------------------------------------------------------------------
# 9. mu-w01-med-wtr (2x2 = 32x32, Class A)
# Trickling bamboo spout pouring clear water into a mossy carved granite basin.
# ---------------------------------------------------------------------------
def make_med_wtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    ink = R["ink"]
    mos = R["moss"]
    mid = R["midori"]
    grn = R["green"]
    fol = R["foliage"]
    gls = R["glass"]
    tea = R["teal"]
    cha = R["cha"]
    dwd = R["darkwood"]
    whi = R["white"]

    # --- 1) Damp Stone Apron & River Pebbles Around Base (x=2..29, y=23..30) ---
    c.ellipse(16.0, 26.2, 12.8, 3.6, ink[0])
    c.ellipse(16.0, 25.8, 11.5, 3.0, kur[1])

    # Smooth wet river pebbles clustered at bottom-left & bottom-right
    for px0, py0, pc_hi, pc_mid in (
        (3, 25, stn[4], stn[2]),
        (6, 27, kaw[5], kaw[3]),
        (9, 28, stn[3], stn[1]),
        (23, 28, stn[4], stn[2]),
        (26, 26, kaw[4], kaw[2]),
        (27, 24, mos[3], mos[1]),
    ):
        c.rect(px0, py0, px0 + 2, py0 + 1, ink[0])
        c.px(px0, py0, pc_hi)
        c.px(px0 + 1, py0, pc_mid)
        c.px(px0 + 1, py0 + 1, kur[2])

    # --- 2) Carved Mossy Granite Water Basin (x=5..27, y=11..27) ---
    # Rough-hewn round/octagonal granite block silhouette
    for y in range(11, 28):
        for x in range(5, 28):
            dx_t = (x - 16.0) / 10.8
            dy_t = (y - 15.6) / 4.8
            dx_b = (x - 16.0) / 10.2
            dy_b = (y - 21.8) / 5.4
            in_top = (dx_t * dx_t + dy_t * dy_t) <= 1.0
            in_bot = (dx_b * dx_b + dy_b * dy_b) <= 1.0 and y >= 16
            in_wall = (5.8 <= x <= 26.2) and (15.6 <= y <= 21.8)
            if in_top or in_bot or in_wall:
                c.px(x, y, stn[0])

    # Chiseled 3/4 vertical front granite wall (y=17..26)
    for y in range(17, 27):
        for x in range(6, 27):
            if tuple(c.buf[y, x])[3] == 0:
                continue
            if (
                tuple(c.buf[y, x - 1])[3] == 0
                or tuple(c.buf[y, x + 1])[3] == 0
                or tuple(c.buf[y + 1, x])[3] == 0
            ):
                continue
            # Rough chiseled granite facets lit from top-left
            nx = (x - 16.0) / 10.0
            chisel = (x * 3 + y * 2) % 5
            if nx < -0.35:
                col = stn[4] if chisel == 0 else stn[3]
            elif nx < 0.25:
                col = stn[3] if chisel < 2 else flg[2]
            else:
                col = flg[1] if chisel != 0 else stn[1]
            if y == 21:
                col = stn[1] if nx < 0.2 else stn[0]  # carved horizontal chisel groove
            if y >= 25:
                col = stn[1] if nx < -0.1 else stn[0]
            c.px(x, y, col)

    # Thick carved top granite rim + clear spring water interior (cy=15.4)
    for y in range(11, 21):
        for x in range(6, 27):
            dx = (x - 16.0) / 10.0
            dy = (y - 15.4) / 4.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 > 0.54:
                    # Thick top dressed granite rim
                    if dx + dy < -0.3:
                        col = stn[6] if (x + y) % 3 != 0 else whi[5]
                    elif dx + dy < 0.35:
                        col = stn[5] if (x + y) % 2 == 0 else stn[4]
                    else:
                        col = stn[3] if dx < 0.5 else stn[2]
                    c.px(x, y, col)
                elif d2 > 0.42:
                    # Wet inner stone basin wall
                    c.px(x, y, stn[1] if dy < 0 else tea[2])
                else:
                    # Crystal-clear spring water pool
                    col = gls[3] if dy < -0.1 else (tea[3] if (x + y) % 2 == 0 else gls[4])
                    c.px(x, y, col)

    # Velvety green moss cushions clinging to damp left cheek & right granite rim/wall
    for mx, my, mc in (
        # Left moss pad (x=6..10, y=16..22)
        (6, 16, grn[4]), (7, 16, mid[5]), (8, 17, mid[5]), (7, 17, grn[4]),
        (6, 18, mid[4]), (7, 18, mos[3]), (8, 18, mid[4]), (9, 19, mos[3]),
        (7, 19, mos[2]), (8, 20, mos[2]), (7, 21, mos[1]),
        # Right & lower-right lush moss pad (x=21..26, y=14..24)
        (23, 14, mid[5]), (24, 14, mid[4]), (25, 15, mid[4]), (24, 15, grn[4]),
        (22, 17, mid[5]), (23, 17, mos[4]), (24, 17, mos[3]), (25, 17, mos[2]),
        (21, 18, mid[4]), (22, 18, mos[3]), (23, 18, mos[2]), (24, 19, mos[2]),
        (22, 19, mos[2]), (23, 20, mos[1]), (24, 20, mos[1]), (25, 19, mos[1]),
        (21, 22, mos[2]), (22, 23, mos[1]), (20, 24, mos[2]),
    ):
        c.px(mx, my, mc)

    # Concentric water ripples inside pool centered around splash point (13, 15)
    for rx, ry, rc in (
        (11, 15, gls[5]), (12, 14, gls[6]), (14, 14, gls[6]), (15, 15, gls[6]),
        (12, 16, gls[5]), (13, 16, whi[6]), (14, 16, gls[5]),
        (17, 15, gls[5]), (18, 16, gls[5]), (19, 15, tea[4]),
    ):
        c.px(rx, ry, rc)

    # --- 3) Jointed Green Bamboo Water Spout (대나무 물받이, x=3..14, y=2..15) ---
    # Vertical green bamboo standpipe on back-left (x=4..7, y=2..14)
    c.rect(4, 2, 7, 14, fol[0])
    c.vline(5, 3, 13, grn[4])     # bright bamboo cylinder highlight
    c.vline(6, 3, 13, mid[4])     # mid green bamboo
    # Cut bamboo top pith (y=2) + horizontal bamboo node rings (y=6, 11)
    c.hline(5, 6, 2, cha[6])
    for ny in (6, 11):
        c.hline(4, 7, ny, fol[1])
        c.hline(5, 6, ny - 1, mid[6])

    # Diagonal bamboo spout pipe projecting down-right (x=6..14, y=5..10)
    c.line(6, 5, 13, 8, fol[0])
    c.line(6, 8, 13, 11, fol[0])
    c.line(6, 6, 13, 9, grn[4])   # bright top bamboo ridge
    c.line(6, 7, 13, 10, mid[4])  # shaded bamboo underside
    # Braided dark coir/hemp rope lashing around the bamboo joint (x=5..8, y=5..8)
    c.rect(5, 6, 7, 8, dwd[0])
    c.px(6, 6, cha[3])
    c.px(5, 7, cha[2])
    c.px(7, 7, dwd[2])
    # Oblique bevel-cut bamboo spout mouth (x=13..14, y=9..10)
    c.px(13, 9, cha[7])
    c.px(14, 9, cha[5])
    c.px(14, 10, fol[0])

    # Trickling crystal-clear water stream falling into basin (x=13..14, y=10..15)
    c.vline(13, 10, 15, whi[6])
    c.vline(14, 11, 14, gls[5])
    c.px(12, 15, whi[6])          # tiny splash droplet
    c.px(14, 15, whi[6])

    # Slender bamboo water ladle resting across right granite rim (x=19..29, y=11..14)
    c.rect(19, 12, 21, 14, cha[1])
    c.px(20, 12, cha[7])          # bamboo ladle cup rim
    c.px(20, 13, gls[5])          # water drop inside ladle cup
    c.line(22, 12, 29, 11, cha[6])
    c.line(22, 13, 29, 12, cha[1])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w01-med-flr (3x3 = 48x48, Class C, decal)
# Walkable carved circular slate floor slab etched with crisp eight-trigram Bagua lines.
# ---------------------------------------------------------------------------
def make_med_flr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kaw = R["kawara"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    stn = R["stone"]

    cx, cy = 23.5, 23.5

    # --- 1) Flat Flush Circular Dressed-Slate Floor Medallion (NO vertical extrusion/drop shadow) ---
    for y in range(48):
        for x in range(48):
            dx = x - cx
            dy = y - cy
            r = math.hypot(dx, dy)
            if r > 22.3:
                continue

            if r > 21.3:
                # Flush 1px outer floor mortar seam
                col = kur[1]
            elif r > 19.2:
                # Low-relief beveled stone curb ring flush with chamber floor
                light = (-dx - dy) / max(r, 1.0)
                if light > 0.45:
                    col = stn[5]
                elif light > -0.35:
                    col = stn[3]
                else:
                    col = stn[2]
                # 8 radial stone-mason block joint seams on outer ring
                ang = (math.atan2(dy, dx) + math.pi) / (math.pi / 4.0)
                if abs(ang - round(ang)) < 0.045:
                    col = kur[1]
            elif r > 18.3:
                # Outer recessed intaglio groove ring
                col = kaw[1] if (dx + dy) < 0 else kaw[5]
            elif r > 11.4:
                # Main smooth blue-grey slate Bagua annulus with subtle hand-dressed stone grain
                grain = ((x * 5 + y * 3) ^ (x * 2 - y * 7)) & 15
                if grain == 0:
                    col = kaw[2]
                elif grain == 1:
                    col = ibu[4]
                else:
                    col = kaw[3]
            elif r > 10.4:
                # Inner recessed intaglio groove framing Taiji core
                col = kaw[0] if (dx + dy) < 0 else ibu[5]
            else:
                # --- 2) Central Interlocking Yin-Yang (Taiji) Stone Inlay (r <= 10.4) ---
                d_up = math.hypot(dx, y - 18.3)
                d_dn = math.hypot(dx, y - 28.7)
                if d_up <= 1.65:
                    col = kaw[1]  # dark Yin eye dot inside Yang lobe
                elif d_dn <= 1.65:
                    col = ibu[6]  # pale Yang eye dot inside Yin lobe
                elif d_up <= 5.2:
                    col = ibu[6] if (dx + dy) < -2.0 else ibu[5]
                elif d_dn <= 5.2:
                    col = kaw[1] if (dx + dy) > 2.0 else kaw[2]
                elif dx < 0:
                    # Left Yang half (pale celadon-grey limestone inlay)
                    col = ibu[6] if (dx + dy) < -3.0 else ibu[5]
                else:
                    # Right Yin half (deep polished dark-slate inlay)
                    col = kaw[1] if (dx + dy) > 4.0 else kaw[2]
            c.px(x, y, col)

    # Crisp 1px S-curve intaglio seam separating Yin and Yang halves
    for y in range(14, 34):
        if y < 24:
            sx = int(round(23.5 + math.sqrt(max(0.0, 5.2 * 5.2 - (y - 18.3) ** 2))))
        else:
            sx = int(round(23.5 - math.sqrt(max(0.0, 5.2 * 5.2 - (y - 28.7) ** 2))))
        c.px(sx, y, kaw[0])

    # --- 3) Crisp Eight-Trigram Bagua (팔괘) Intaglio Lines (Fuxi Early-Heaven Arrangement) ---
    # Helper for crisp intaglio bar: dark groove pixel + 1px bottom/right light catch
    groove = kaw[0]
    catch = ibu[6]

    def h_trigram(y_bars: tuple[int, int, int], broken: tuple[bool, bool, bool]) -> None:
        for yb, is_brk in zip(y_bars, broken):
            for x in range(20, 28):
                if is_brk and x in (23, 24):
                    continue
                c.px(x, yb, groove)
                c.px(x, yb + 1, catch)

    def v_trigram(x_bars: tuple[int, int, int], broken: tuple[bool, bool, bool]) -> None:
        for xb, is_brk in zip(x_bars, broken):
            for y in range(20, 28):
                if is_brk and y in (23, 24):
                    continue
                c.px(xb, y, groove)
                c.px(xb + 1, y, catch)

    # North (Top, Qian ☰: 3 unbroken bars, inner->outer)
    h_trigram((9, 7, 5), (False, False, False))
    # South (Bottom, Kun ☷: 3 broken bars, inner->outer)
    h_trigram((38, 40, 42), (True, True, True))
    # West (Left, Li ☲: unbroken, broken, unbroken)
    v_trigram((9, 7, 5), (False, True, False))
    # East (Right, Kan ☵: broken, unbroken, broken)
    v_trigram((38, 40, 42), (True, False, True))

    # Four 45-degree diagonal trigrams (3 parallel 5-px bars spaced by 3 Manhattan units so zero merging!)
    # NW (Dui ☱: inner unbroken, mid unbroken, outer broken) — bars along x + y = 28, 25, 22
    nw_bars = (
        (((12, 16), (13, 15), (14, 14), (15, 13), (16, 12)), False),  # inner
        (((10, 15), (11, 14), (12, 13), (13, 12), (14, 11)), False),  # mid
        (((9, 13), (10, 12), (11, 11), (12, 10), (13, 9)), True),     # outer
    )
    for pts, is_brk in nw_bars:
        for idx_p, (px_x, px_y) in enumerate(pts):
            if is_brk and idx_p == 2:
                continue
            c.px(px_x, px_y, groove)
            c.px(px_x + 1, px_y, catch)

    # NE (Zhen ☳: inner unbroken, mid broken, outer broken) — mirror x -> 47 - x
    ne_bars = (
        tuple((47 - x, y) for x, y in nw_bars[0][0]),
        tuple((47 - x, y) for x, y in nw_bars[1][0]),
        tuple((47 - x, y) for x, y in nw_bars[2][0]),
    )
    for pts, is_brk in zip(ne_bars, (False, True, True)):
        for idx_p, (px_x, px_y) in enumerate(pts):
            if is_brk and idx_p == 2:
                continue
            c.px(px_x, px_y, groove)
            c.px(px_x, px_y + 1, catch)

    # SW (Xun ☴: inner broken, mid unbroken, outer unbroken) — mirror y -> 47 - y
    sw_bars = (
        tuple((x, 47 - y) for x, y in nw_bars[0][0]),
        tuple((x, 47 - y) for x, y in nw_bars[1][0]),
        tuple((x, 47 - y) for x, y in nw_bars[2][0]),
    )
    for pts, is_brk in zip(sw_bars, (True, False, False)):
        for idx_p, (px_x, px_y) in enumerate(pts):
            if is_brk and idx_p == 2:
                continue
            c.px(px_x, px_y, groove)
            c.px(px_x + 1, px_y, catch)

    # SE (Gen ☶: inner broken, mid broken, outer unbroken) — mirror (x, y) -> (47 - x, 47 - y)
    se_bars = (
        tuple((47 - x, 47 - y) for x, y in nw_bars[0][0]),
        tuple((47 - x, 47 - y) for x, y in nw_bars[1][0]),
        tuple((47 - x, 47 - y) for x, y in nw_bars[2][0]),
    )
    for pts, is_brk in zip(se_bars, (True, True, False)):
        for idx_p, (px_x, px_y) in enumerate(pts):
            if is_brk and idx_p == 2:
                continue
            c.px(px_x, px_y, groove)
            c.px(px_x, px_y + 1, catch)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w01-med-mat", 2, 2, "Class A", make_med_mat),
    ("mu-w01-med-jade", 3, 2, "Class A", make_med_jade),
    ("mu-w01-med-inc", 1, 2, "Class A", make_med_inc),
    ("mu-w01-med-scr", 2, 3, "Class A", make_med_scr),
    ("mu-w01-med-tea", 2, 2, "Class A", make_med_tea),
    ("mu-w01-med-qin", 3, 2, "Class A", make_med_qin),
    ("mu-w01-med-braz", 2, 2, "Class A", make_med_braz),
    ("mu-w01-med-lamp", 1, 2, "Class A", make_med_lamp),
    ("mu-w01-med-wtr", 2, 2, "Class A", make_med_wtr),
    ("mu-w01-med-flr", 3, 3, "Class C (decal)", make_med_flr),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu01_sect_hall_dojo_courtyard - Batch mu01_b05 Secluded Meditation & Inner-Qi Chamber (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 32, 42, 255), outline=(64, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 58, 72, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 76, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 76, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(90, 98, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 44, 58, 255), outline=(92, 100, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 170, 194, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
