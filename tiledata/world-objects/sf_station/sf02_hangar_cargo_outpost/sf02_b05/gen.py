#!/usr/bin/env python3
"""1-Pass Blank-Slate 3/4 pixel-art generator for SF02 batch sf02_b05.

Slug: sf02_hangar_cargo_outpost / Batch: sf02_b05
Title: 외계 행성 지형·발광 수정·고대 외계 유물 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane 25-45% + front elevation, top-left light; Class C flat ground decal)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples (zero anti-aliasing)."""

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, only_empty: bool = False) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    if not only_empty or self.get_a(x, y) == 0:
                        self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        """Scanline-fill polygon with exact binary palette color."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.05
            xs: list[float] = []
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= py < y1) or (y1 <= py < y0):
                    t = (py - y0) / (y1 - y0)
                    xs.append(x0 + t * (x1 - x0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] + 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def poly_outline(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. sf-w02-xno-crystal (3x3 = 48x48, Class B)
# Jagged cluster of translucent luminous cyan alien crystals erupting from
# dark basalt.
# ---------------------------------------------------------------------------
def make_xno_crystal() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(26.0, 40.5, 19.0, 5.2, asp[0])
    c.ellipse(23.0, 39.5, 17.5, 4.8, kur[0])

    # Helper to draw a faceted 3/4 hexagonal crystal spire with top termination,
    # sunlit left prism face, shaded translucent right face, and dark-ramp outline.
    def draw_crystal(
        apex: tuple[int, int],
        sh_l: tuple[int, int],
        crown_f: tuple[int, int],
        sh_r: tuple[int, int],
        base_l: tuple[int, int],
        base_f: tuple[int, int],
        base_r: tuple[int, int],
        bright_core: bool = True,
    ) -> None:
        # 1) Top-left 3/4 termination facet (catching direct top-left sky/sun)
        c.poly([apex, sh_l, crown_f], cwh[5] if bright_core else gls[6])
        # 2) Top-right 3/4 termination facet
        c.poly([apex, crown_f, sh_r], tel[5] if bright_core else gls[5])
        # 3) Front-left prism shaft face (sunlit cyan-teal)
        c.poly([sh_l, crown_f, base_f, base_l], tel[4] if bright_core else tel[3])
        # 4) Front-right prism shaft face (deep translucent glass-cyan)
        c.poly([crown_f, sh_r, base_r, base_f], gls[3] if bright_core else gls[2])

        # Internal refractive planes & glowing root core
        mid_y = (crown_f[1] + base_f[1]) // 2
        c.line(sh_l[0] + 1, sh_l[1] + 2, crown_f[0] - 1, mid_y, gls[6])
        c.line(crown_f[0] + 1, crown_f[1] + 3, sh_r[0] - 1, mid_y + 2, tel[2])
        # Glowing basal energy core rising from basalt
        c.poly(
            [
                ( (sh_l[0] + base_l[0]) // 2 + 1, (crown_f[1] + base_f[1] * 2) // 3 ),
                ( crown_f[0], (crown_f[1] + base_f[1]) // 2 + 2 ),
                base_f,
                ( base_l[0] + 1, base_l[1] - 1 ),
            ],
            tel[5],
        )

        # Material-colored dark-ramp outer contour (teal[0] left, glass[0] right)
        c.line(apex[0], apex[1], sh_l[0], sh_l[1], tel[1])
        c.line(sh_l[0], sh_l[1], base_l[0], base_l[1], tel[0])
        c.line(base_l[0], base_l[1], base_f[0], base_f[1], tel[0])
        c.line(apex[0], apex[1], sh_r[0], sh_r[1], gls[1])
        c.line(sh_r[0], sh_r[1], base_r[0], base_r[1], gls[0])
        c.line(base_r[0], base_r[1], base_f[0], base_f[1], gls[0])

        # Crisp specular crystal facet ridges (whi[6] & cwh[5])
        c.line(apex[0], apex[1] + 1, crown_f[0], crown_f[1], whi[6])
        c.line(sh_l[0] + 1, sh_l[1], crown_f[0], crown_f[1], whi[6])
        c.line(crown_f[0] + 1, crown_f[1], sh_r[0] - 1, sh_r[1], gls[6])
        c.line(crown_f[0], crown_f[1], base_f[0], base_f[1] - 1, whi[6] if bright_core else cwh[5])

    # Back-row basalt chunks behind crystals
    c.poly([(5, 34), (14, 29), (22, 31), (18, 38), (6, 38)], kur[2])
    c.poly([(6, 34), (14, 30), (20, 32), (13, 35)], stn[3])
    c.poly([(26, 31), (36, 29), (43, 34), (41, 38), (28, 38)], kur[1])
    c.poly([(28, 31), (36, 30), (41, 34), (33, 35)], stn[2])

    # Rear-left angled spire
    draw_crystal(
        apex=(8, 9), sh_l=(5, 14), crown_f=(11, 16), sh_r=(15, 13),
        base_l=(10, 35), base_f=(15, 37), base_r=(19, 34),
        bright_core=False,
    )
    # Rear-right angled spire
    draw_crystal(
        apex=(39, 10), sh_l=(32, 14), crown_f=(36, 17), sh_r=(42, 15),
        base_l=(28, 35), base_f=(33, 37), base_r=(38, 35),
        bright_core=False,
    )

    # Dominant central megacrystal spire (y=2..39)
    draw_crystal(
        apex=(23, 2), sh_l=(17, 8), crown_f=(23, 13), sh_r=(29, 8),
        base_l=(17, 37), base_f=(23, 40), base_r=(29, 37),
        bright_core=True,
    )
    # Extra internal cleavage glints on main megacrystal
    c.line(19, 15, 22, 18, whi[6])
    c.line(19, 23, 22, 26, gls[6])
    c.line(25, 19, 27, 22, gls[5])
    c.px(22, 7, whi[6])
    c.px(21, 8, whi[6])

    # Foreground-left crystal shard (3/4 oblique flat-ish table facet)
    draw_crystal(
        apex=(13, 21), sh_l=(9, 25), crown_f=(14, 27), sh_r=(18, 24),
        base_l=(11, 39), base_f=(16, 41), base_r=(20, 39),
        bright_core=True,
    )
    # Foreground-right crystal shard
    draw_crystal(
        apex=(33, 20), sh_l=(28, 24), crown_f=(32, 27), sh_r=(37, 24),
        base_l=(27, 39), base_f=(31, 41), base_r=(36, 39),
        bright_core=True,
    )

    # Front craggy dark basalt eruption collar gripping crystal bases (y=35..44)
    basalt_rocks = [
        # Left rock
        ([(4, 38), (9, 35), (15, 37), (14, 42), (6, 42)], [(5, 38), (9, 36), (14, 37), (10, 39)], stn[3], kur[2]),
        # Center-left rock
        ([(13, 40), (19, 37), (24, 39), (23, 44), (14, 43)], [(14, 40), (19, 38), (23, 39), (19, 41)], gls[2], kur[1]),
        # Center-right rock
        ([(23, 40), (29, 37), (35, 39), (33, 44), (24, 44)], [(24, 40), (29, 38), (34, 39), (28, 41)], stn[2], kur[1]),
        # Far-right rock
        ([(33, 38), (39, 35), (44, 38), (42, 42), (34, 42)], [(34, 38), (39, 36), (42, 38), (38, 39)], stn[2], kur[1]),
    ]
    for body_pts, top_pts, top_col, face_col in basalt_rocks:
        c.poly(body_pts, face_col)
        c.poly_outline(body_pts, kur[0])
        c.poly(top_pts, top_col)

    # Glowing cyan energy seams leaking between basalt fissures & bounce glints
    for gx, gy, gc in [
        (15, 39, tel[5]), (16, 40, gls[6]), (23, 40, whi[6]), (23, 41, tel[5]),
        (24, 41, tel[4]), (30, 39, tel[5]), (31, 40, gls[5]), (10, 37, gls[4]),
        (38, 37, gls[3]), (40, 29, tel[4]), (41, 28, gls[6]), (41, 30, tel[2]),
        (7, 29, tel[4]), (6, 28, gls[6]), (7, 30, tel[2]),
    ]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 2. sf-w02-xno-monolith (2x4 = 32x64, Class A)
# Sleek dark obsidian-alloy alien monolith floating slightly with glowing
# geometric glyphs.
# ---------------------------------------------------------------------------
def make_xno_monolith() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    kur = R["kuro"]
    ink = R["ink"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    stn = R["stone"]
    asp = R["asphalt"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    whi = R["white"]

    # Ground contact shadow under ancient ritual anchor pad
    c.ellipse(17.0, 56.5, 12.5, 5.0, asp[0])

    # Ancient octagonal dark-stone anchor pad on ground (x=4..27, y=50..60)
    pad_top = [(9, 50), (22, 50), (27, 53), (27, 56), (22, 58), (9, 58), (4, 56), (4, 53)]
    pad_riser = [(4, 56), (9, 58), (22, 58), (27, 56), (27, 59), (22, 61), (9, 61), (4, 59)]
    c.poly(pad_riser, kur[1])
    c.poly_outline(pad_riser, kur[0])
    c.poly(pad_top, stn[2])
    c.poly_outline(pad_top, kur[1])
    # Top-left sunlit stone rim & front riser lip
    c.hline(9, 21, 51, stn[4])
    c.line(5, 53, 9, 51, stn[4])
    c.hline(9, 22, 58, stn[4])
    c.hline(9, 22, 59, stn[2])

    # Hover shadow & antigravity cyan energy ring directly on the pad top (y=52..57)
    c.ellipse(15.5, 54.2, 7.2, 2.6, gls[3])
    c.ellipse(15.5, 54.2, 5.5, 1.8, ink[0])
    for rx_px in (9, 10, 21, 22):
        c.px(rx_px, 54, tel[4])
    c.hline(13, 18, 52, gls[4])
    c.hline(13, 18, 56, tel[4])

    # Tiny levitating gravel pebbles lifted by gravity field
    c.rect(5, 46, 6, 47, stn[3])
    c.px(5, 46, stn[5])
    c.rect(25, 44, 26, 45, stn[2])
    c.px(25, 44, stn[4])

    # --- Floating Obsidian-Alloy Monolith (x=7..24, y=2..48; 4px air gap!) ---
    # 1) 3/4 Beveled Top Deck (y=2..12 -> 11px visible top surface!)
    top_outer = [(11, 2), (20, 2), (24, 7), (22, 12), (9, 12), (7, 7)]
    c.poly(top_outer, kaw[3])
    # Top-left sunlit bevel facet on top deck
    c.poly([(11, 2), (16, 2), (15, 7), (9, 12), (7, 7)], ibu[4])
    c.poly([(16, 2), (20, 2), (24, 7), (22, 12), (15, 7)], kaw[2])
    c.poly_outline(top_outer, kur[0])
    # Inner recessed obsidian diamond well on top plane + glowing cyan core
    c.poly([(15, 4), (20, 7), (16, 10), (11, 7)], kur[1])
    c.poly([(15, 5), (18, 7), (15, 9), (13, 7)], tel[4])
    c.rect(15, 6, 16, 8, gls[6])
    c.px(15, 7, whi[6])
    # Crisp front brow lip of 3/4 top plane
    c.hline(10, 21, 12, ibu[5])
    c.hline(13, 18, 12, gls[5])

    # 2) Front Elevation of Monolith (y=13..48) with stepped alien side notches
    body_pts = [
        (7, 8), (9, 13), (22, 13), (24, 8),
        (24, 17), (23, 18), (23, 21), (24, 22),
        (24, 36), (23, 37), (23, 39), (24, 40),
        (22, 44), (16, 48), (15, 48), (9, 44),
        (7, 40), (8, 39), (8, 37), (7, 36),
        (7, 22), (8, 21), (8, 18), (7, 17),
    ]
    c.poly(body_pts, kur[1])

    # Left sunlit chamfered flank (x=8..10)
    c.poly([(8, 9), (10, 13), (10, 44), (8, 41)], kur[3])
    c.vline(9, 13, 43, ibu[3])
    # Central sleek obsidian face (x=11..20)
    c.rect(11, 13, 20, 44, ink[0])
    # Subtle diagonal polished-obsidian sheen bands
    for dy in range(15, 38):
        sx = 11 + ((dy - 15) // 3)
        if 11 <= sx <= 19:
            c.px(sx, dy, ink[2])
            if sx + 1 <= 19:
                c.px(sx + 1, dy, kur[2])
    # Right shaded chamfered flank (x=21..23)
    c.poly([(21, 13), (23, 9), (23, 41), (21, 44)], kur[0])

    # Re-apply crisp outer silhouette with side energy vent notches
    c.poly_outline(body_pts, kur[0])
    for vy in (19, 20, 38):
        c.px(8, vy, tel[4])
        c.px(23, vy, gls[4])

    # Inverted bottom tip antigravity emitter (y=44..48)
    c.line(10, 44, 15, 47, ibu[3])
    c.line(21, 44, 16, 47, kur[1])
    c.rect(14, 45, 17, 46, tel[4])
    c.hline(15, 16, 47, whi[6])
    c.hline(15, 16, 48, tel[5])

    # 3) Glowing Geometric Alien Glyphs inlaid down central face (y=15..42)
    # Soft blue-cyan halo around glyph channel
    c.rect(13, 16, 18, 22, blu[1])
    c.vline(15, 23, 42, blu[1])
    c.vline(16, 23, 42, blu[1])

    # Upper circular solar/eye rune (y=16..22)
    for gx, gy in [
        (14, 16), (15, 16), (16, 16), (17, 16),
        (13, 17), (18, 17), (13, 18), (18, 18),
        (13, 19), (18, 19), (14, 20), (15, 20), (16, 20), (17, 20),
    ]:
        c.px(gx, gy, tel[5])
    c.rect(15, 18, 16, 19, whi[6])

    # Interlocking geometric bar & chevron glyphs along spine (y=23..41)
    c.vline(15, 23, 41, tel[5])
    c.vline(16, 23, 41, gls[6])
    # Horizontal & angled geometric rune arms
    c.hline(12, 19, 25, tel[4])
    c.px(12, 24, gls[6])
    c.px(19, 26, gls[6])

    # Diamond glyph node at y=29..33
    c.poly_outline([(15, 28), (19, 31), (16, 34), (12, 31)], tel[5])
    c.rect(15, 30, 16, 32, whi[6])

    # Lower triad bars (y=36..40)
    c.hline(13, 18, 37, gls[6])
    c.px(13, 38, tel[4])
    c.px(18, 38, tel[4])
    c.hline(14, 17, 40, tel[5])

    return c


# ---------------------------------------------------------------------------
# 3. sf-w02-xno-flora (2x3 = 32x48, Class B)
# Bioluminescent teal-and-violet alien fungal tree with glowing underside gills.
# ---------------------------------------------------------------------------
def make_xno_flora() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    nav = R["navy"]
    pnk = R["pink"]
    brk = R["brick"]
    tel = R["teal"]
    gls = R["glass"]
    fol = R["foliage"]
    whi = R["white"]
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(17.5, 42.5, 11.5, 3.8, asp[0])

    # Rocky moss-covered root mound (x=5..26, y=37..45)
    c.ellipse(15.5, 41.5, 10.5, 3.5, kur[1])
    c.ellipse(15.0, 40.5, 9.5, 2.8, stn[2])
    # Bioluminescent teal moss clusters on base rocks
    for mx, my, mc in [
        (7, 41, fol[3]), (8, 40, fol[4]), (9, 41, tel[3]), (10, 42, fol[2]),
        (13, 42, fol[4]), (14, 43, tel[3]), (18, 42, fol[3]), (19, 41, tel[4]),
        (22, 41, fol[3]), (23, 42, fol[2]), (11, 39, stn[4]), (21, 39, stn[3]),
    ]:
        c.px(mx, my, mc)

    # Organic S-curved fibrous stalk rising from root base (y=21..42)
    for y in range(21, 43):
        # Gentle organic curve + flaring root buttress below y=36
        cx = 15.0 + 1.4 * math.sin((y - 21) * 0.25)
        half_w = 2.3 if y < 34 else 2.3 + (y - 34) * 0.45
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0:
                col = brk[1]
            elif x == x1:
                col = brk[0]
            elif y < 26:
                # Cyan gill underglow bathing upper stalk!
                col = tel[4] if x <= cx else tel[2]
            elif x < cx:
                col = pnk[3] if y < 32 else brk[4]
            elif x <= cx + 0.8:
                col = brk[3]
            else:
                col = brk[2]
            c.px(x, y, col)

    # Glowing bioluminescent ring skirt (annulus) around mid-stalk (y=28..30)
    c.hline(12, 19, 28, pnk[4])
    c.hline(11, 20, 29, tel[5])
    c.hline(12, 19, 30, tel[3])
    c.px(13, 29, whi[6])

    # Secondary side shelf canopy sprouting on right (x=18..29, y=23..31)
    c.ellipse(23.5, 27.0, 5.5, 3.8, nav[0])
    # Glowing cyan underside gills of secondary cap (y=28..30)
    for gx in range(19, 29):
        c.px(gx, 29, tel[5] if gx % 2 == 0 else tel[2])
        c.px(gx, 28, gls[6] if gx % 2 == 0 else tel[3])
    # 3/4 violet-teal upper dome of secondary cap (y=23..28)
    c.ellipse(23.5, 25.8, 4.8, 2.6, nav[3])
    c.ellipse(22.5, 25.2, 3.2, 1.6, pnk[3])
    c.rect(23, 25, 24, 25, tel[5])

    # Two miniature glowing mushroom sprouts at base (left & right)
    # Left sprout (x=6..11, y=34..41)
    c.vline(8, 37, 41, brk[3])
    c.vline(9, 37, 41, brk[1])
    c.ellipse(8.5, 35.8, 2.8, 2.0, nav[1])
    c.ellipse(8.5, 35.3, 2.2, 1.4, pnk[3])
    c.hline(7, 10, 37, tel[4])
    c.px(8, 35, tel[5])

    # Right sprout (x=21..26, y=36..42)
    c.vline(23, 39, 42, brk[3])
    c.vline(24, 39, 42, brk[1])
    c.ellipse(23.5, 37.8, 2.6, 1.8, nav[1])
    c.ellipse(23.3, 37.3, 2.0, 1.3, nav[4])
    c.hline(22, 25, 39, tel[4])
    c.px(23, 37, gls[6])

    # --- Main Giant Bioluminescent Umbrella Canopy (x=2..29, y=3..23) ---
    # 1) Concave Crescent of Glowing Underside Gills (y=16..22)
    c.ellipse(15.5, 17.5, 13.5, 5.2, tel[0])
    for y in range(17, 23):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 17.5) / 4.6
            if dx * dx + dy * dy <= 1.0:
                # Radiating gill ridges from stalk center (15.5, 21)
                ang = math.atan2(y - 21.5, x - 15.5)
                blade = int(round(ang * 11.0)) % 2 == 0
                if blade:
                    c.px(x, y, gls[6] if y <= 19 else tel[5])
                else:
                    c.px(x, y, tel[2] if y <= 19 else nav[1])

    # 2) Broad 3/4 Violet-Indigo & Teal Domed Upper Cap (y=3..18 -> 15px deep top plane!)
    for y in range(3, 19):
        # Dome profile: fuller crown on top, scalloped rim at y=16..18
        ry_up = 10.5
        cy_cap = 13.0
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            if y <= cy_cap:
                dy = (y - cy_cap) / 10.0
            else:
                # Scalloped front umbrella margin
                scallop = 0.45 * math.sin((x - 2) * 0.9)
                dy = (y - (cy_cap + scallop)) / 4.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.87:
                    # Dark material contour (navy[0] top/right, teal[1] front glowing rim)
                    c.px(x, y, tel[3] if y >= 15 else nav[0])
                else:
                    # Directional top-left lighting across violet-teal fungal dome
                    light = -0.55 * dx - 0.65 * ((y - 10.5) / 8.0)
                    # Outer margin shifts iridescent teal
                    if y >= 14 or r2 > 0.68:
                        col = tel[4] if light > 0.1 else (tel[3] if light > -0.2 else nav[2])
                    elif light > 0.32:
                        col = pnk[4]
                    elif light > 0.10:
                        col = pnk[3]
                    elif light > -0.15:
                        col = nav[3]
                    else:
                        col = nav[2] if x < 23 else nav[1]
                    c.px(x, y, col)

    # Luminous cyan-white spore macules (spots) on 3/4 cap dome
    spore_spots = [
        (9, 8, 3, 2, whi[6], tel[5]),
        (15, 6, 3, 2, whi[6], gls[6]),
        (21, 9, 2, 2, gls[6], tel[4]),
        (7, 12, 2, 2, gls[6], tel[5]),
        (13, 11, 3, 2, whi[6], tel[5]),
        (19, 13, 3, 2, gls[6], tel[4]),
        (24, 13, 2, 1, tel[5], tel[4]),
    ]
    for sx, sy, sw, sh, core_c, rim_c in spore_spots:
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, rim_c)
        c.px(sx, sy, core_c)

    # Crisp 2px glowing airborne spore motes drifting near gills
    for mx, my, c1, c2 in [
        (3, 22, tel[5], gls[6]),
        (28, 20, tel[5], pnk[4]),
        (4, 7, pnk[4], tel[4]),
    ]:
        c.px(mx, my, c1)
        c.px(mx + 1, my, c2)

    return c


# ---------------------------------------------------------------------------
# 4. sf-w02-xno-arch (4x4 = 64x64, Class A)
# Weathered metallic-stone ancient alien ring gate pulsing with pale cyan
# energy nodes.
# ---------------------------------------------------------------------------
def make_xno_arch() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    stn = R["stone"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    asp = R["asphalt"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    whi = R["white"]

    # Ground drop shadow shifted bottom-right
    c.poly([(7, 56), (58, 54), (61, 58), (55, 62), (9, 62), (5, 59)], asp[0])

    # --- 1) Stepped Ancient Alien Pedestal Platform (x=4..59, y=44..61) ---
    # Front stepped riser elevation (y=54..60)
    riser_pts = [(4, 53), (10, 56), (53, 56), (59, 53), (59, 57), (53, 60), (10, 60), (4, 57)]
    c.poly(riser_pts, stn[2])
    c.poly([(36, 56), (53, 56), (59, 53), (59, 57), (53, 60), (36, 60)], stn[1])
    c.poly_outline(riser_pts, kur[0])

    # 3/4 Top Platform Deck (y=44..56 -> 12px visible top surface!)
    deck_pts = [(11, 44), (52, 44), (59, 49), (59, 53), (53, 56), (10, 56), (4, 53), (4, 49)]
    c.poly(deck_pts, stn[4])
    # Subtle top-left to bottom-right stone slab shading & flagstone joints
    c.poly([(32, 44), (52, 44), (59, 49), (59, 53), (53, 56), (32, 56)], kaw[4])
    c.poly_outline(deck_pts, kur[1])
    c.hline(11, 52, 45, stn[5])
    c.hline(10, 53, 55, stn[6])  # crisp sunlit front lip of platform
    for jx in (17, 25, 38, 46):
        c.vline(jx, 45, 55, stn[2])
    c.hline(6, 57, 50, stn[3])

    # Recessed central threshold steps & glowing cyan conduit lines on platform
    c.rect(23, 53, 40, 60, kur[1])
    c.rect(24, 53, 39, 55, stn[5])  # upper step tread
    c.hline(24, 39, 56, stn[2])     # upper riser
    c.rect(24, 57, 39, 58, ibu[5])  # lower step tread
    c.hline(24, 39, 59, kur[2])     # lower riser
    # Glowing cyan floor conduits converging toward portal center
    c.hline(18, 45, 49, tel[4])
    c.hline(26, 37, 50, gls[6])
    c.hline(27, 36, 54, tel[4])
    c.hline(27, 36, 58, tel[3])

    # --- 2) Ancient Metallic-Stone Ring Gate (cx=31.5, cy=26.5) ---
    # Render 3/4 extruded back/underside thickness first (+3px in Y), then front-top ring!
    cx, cy = 31.5, 25.5
    rx_out, ry_out = 23.5, 22.0
    rx_in, ry_in = 14.5, 13.5

    # Extruded 3/4 stone depth (+3px Y offset -> visible under upper arch & below bottom sill)
    cy_back = cy + 3.0
    for y in range(2, 53):
        for x in range(6, 58):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_back) / ry_out
            dx_i = (x - cx) / rx_in
            dy_i = (y - cy_back) / ry_in
            ro = dx_o * dx_o + dy_o * dy_o
            ri = dx_i * dx_i + dy_i * dy_i
            if ro <= 1.0 and ri >= 1.0:
                if ro > 0.91 or ri < 1.13:
                    c.px(x, y, kur[0])
                else:
                    c.px(x, y, kur[2] if x < cx else kur[1])

    # Main metallic-stone ring body with 12 radial voussoir joints & top-left 3/4 bevel
    for y in range(2, 50):
        for x in range(6, 58):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            dx_i = (x - cx) / rx_in
            dy_i = (y - cy) / ry_in
            ro = dx_o * dx_o + dy_o * dy_o
            ri = dx_i * dx_i + dy_i * dy_i
            if ro <= 1.0 and ri >= 1.0:
                ang = math.atan2(y - cy, x - cx)  # -pi..pi
                r_norm = (math.sqrt(ro) * rx_out - rx_in) / (rx_out - rx_in)  # 0 inner .. 1 outer

                # Outer & inner dark-stone contour
                if ro > 0.92 or ri < 1.11:
                    c.px(x, y, kur[1] if (dx_o + dy_o) < -0.2 else kur[0])
                    continue

                # 12 radial masonry block joints
                seg_pos = ((ang + math.pi) / (2.0 * math.pi)) * 12.0
                if abs(seg_pos - round(seg_pos)) < 0.042:
                    c.px(x, y, stn[1])
                    continue

                # Circumferential recessed alien circuit groove around mid-ring
                if 0.43 <= r_norm <= 0.54:
                    c.px(x, y, tel[3] if (int(seg_pos * 4) % 2 == 0) else kur[2])
                    continue

                # Top-left 3/4 lighting across stone-alloy ring
                light = -0.58 * dx_o - 0.72 * dy_o
                # Top plane highlight along upper outer crown & lower inner sill!
                is_top_bevel = (dy_o < -0.35 and r_norm > 0.58) or (dy_o > 0.35 and r_norm < 0.38)
                if is_top_bevel and light > -0.1:
                    col = stn[6] if light > 0.35 else ibu[5]
                elif light > 0.42:
                    col = ibu[5]
                elif light > 0.12:
                    col = stn[4]
                elif light > -0.20:
                    col = kaw[4]
                elif light > -0.50:
                    col = stn[2]
                else:
                    col = kaw[2]
                c.px(x, y, col)

    # Weathered ancient battle-chip notch on upper-right outer rim
    for wx, wy in [(47, 10), (48, 10), (48, 11), (13, 13), (13, 14)]:
        c.px(wx, wy, kur[1])
    c.px(47, 11, stn[5])
    c.px(14, 14, stn[5])

    # --- 3) Heavy Anchor Buttress Clamps at Ring Base (left x=7..18, right x=45..56) ---
    for bx0, bx1, is_left in ((7, 18, True), (45, 56, False)):
        # 3/4 sloped metallic-stone top cap (y=37..42)
        c.rect(bx0, 37, bx1, 51, kur[0])
        c.rect(bx0 + 1, 38, bx1 - 1, 41, ibu[5] if is_left else stn[4])
        c.hline(bx0 + 1, bx1 - 1, 42, stn[6] if is_left else ibu[5])
        # Front vertical clamp housing (y=43..50)
        c.rect(bx0 + 1, 43, bx1 - 1, 50, stn[3] if is_left else stn[2])
        c.vline(bx0 + 1, 43, 50, stn[4])
        c.vline(bx1 - 1, 43, 50, kur[2])
        # Glowing cyan vertical power cell in each buttress
        mx = (bx0 + bx1) // 2
        c.rect(mx - 1, 44, mx + 1, 48, kur[1])
        c.vline(mx, 44, 48, tel[5])
        c.px(mx, 45, whi[6])

    # --- 4) 7 Pulsing Pale-Cyan Energy Nodes around Ring + Inner Warp Shimmer ---
    node_angles_deg = [-90, -42, 8, 172, -138, 45, 135]
    for deg in node_angles_deg:
        rad = math.radians(deg)
        nx = int(round(cx + math.cos(rad) * 18.8))
        ny = int(round(cy + math.sin(rad) * 17.6))
        # Dark alloy emitter socket
        c.rect(nx - 2, ny - 2, nx + 2, ny + 2, kur[1])
        c.rect(nx - 1, ny - 2, nx + 1, ny + 2, tel[3])
        c.rect(nx - 2, ny - 1, nx + 2, ny + 1, tel[4])
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, gls[6])
        c.px(nx, ny, whi[6])
        # Inward energy prong toward portal aperture
        px_in = int(round(cx + math.cos(rad) * 14.2))
        py_in = int(round(cy + math.sin(rad) * 13.2))
        c.line(nx, ny, px_in, py_in, gls[6])
        c.px(px_in, py_in, whi[6])

    # Delicate shimmering pale-cyan plasma ring hugging inner aperture wall
    for deg in range(0, 360, 5):
        if (deg // 15) % 3 == 2:
            continue  # pulsing broken arc segments!
        rad = math.radians(deg)
        ix1 = int(round(cx + math.cos(rad) * 13.0))
        iy1 = int(round(cy + math.sin(rad) * 12.1))
        if c.get_a(ix1, iy1) == 0:
            c.px(ix1, iy1, gls[5] if (deg % 10 == 0) else blu[4])

    return c


# ---------------------------------------------------------------------------
# 5. sf-w02-xno-egg (2x2 = 32x32, Class B)
# Leathery organic alien pod cluster glowing faintly amber inside on rocky ground.
# ---------------------------------------------------------------------------
def make_xno_egg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    brk = R["brick"]
    sol = R["soil"]
    stn = R["stone"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(17.5, 25.5, 13.0, 4.8, asp[0])

    # Rocky volcanic basin & dark organic resinous nest bed (x=2..29, y=19..29)
    c.ellipse(15.5, 24.5, 13.2, 4.8, kur[1])
    c.ellipse(15.5, 23.8, 12.0, 4.0, cha[1])
    # Craggy outer basalt stones framing the nest
    for rx, ry, rw, rh, rc in [
        (3, 23, 4, 3, stn[2]), (4, 23, 2, 1, stn[4]),
        (25, 22, 4, 3, stn[1]), (25, 22, 2, 1, stn[3]),
        (7, 26, 4, 3, kur[2]), (21, 26, 5, 3, stn[2]),
    ]:
        c.rect(rx, ry, rx + rw - 1, ry + rh - 1, rc)

    def draw_pod(cx: float, cy: float, rx: float, ry: float) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(31, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(31, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            dy = (y - cy) / ry  # -1 top .. +1 bottom
            # Egg taper: slightly narrower toward crown, fuller belly
            taper = 1.0 - 0.18 * max(0.0, -dy)
            eff_rx = max(1.5, rx * taper)
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / eff_rx
                r2 = dx * dx + dy * dy
                if r2 > 1.0:
                    continue
                if r2 > 0.80:
                    # Material dark-ramp leathery outline
                    c.px(x, y, cha[0] if dx >= 0 else brk[0])
                    continue

                # Top 38% (dy < -0.22): 3/4 leathery 4-lobed closed petal crown
                if dy < -0.22:
                    # Cross petal seam lines
                    if abs(dx) < 0.16 or abs(dy + 0.58) < 0.10:
                        col = cha[1]
                    elif dx < 0:
                        col = aka[4] if dy < -0.5 else cha[4]
                    else:
                        col = cha[3] if dy < -0.5 else cha[2]
                # Middle 48% (-0.22 <= dy <= 0.45): translucent glowing amber sac!
                elif dy <= 0.45:
                    core_d = dx * dx * 1.5 + ((dy - 0.10) / 0.36) ** 2
                    if core_d < 0.22:
                        # Faint curled dark embryo core inside bright amber glow
                        col = org[3] if (x + y) % 2 == 0 else org[5]
                    elif core_d < 0.65:
                        col = org[5] if dx < 0.15 else org[4]
                    elif core_d < 1.05:
                        col = org[3] if dx < 0 else org[2]
                    else:
                        col = cha[3] if dx < 0 else cha[1]
                # Lower 14%: ribbed leathery root attachment
                else:
                    col = cha[2] if (int(x) % 2 == 0 and dx < 0.2) else cha[1]
                c.px(x, y, col)

        # Specular wet organic sheen on top-left shoulder & warm core glint
        c.px(int(round(cx - rx * 0.35)), int(round(cy - ry * 0.48)), aka[6])
        c.px(int(round(cx - rx * 0.15)), int(round(cy + ry * 0.02)), org[5])

    # Render 4 overlapping pods back-to-front
    draw_pod(8.5, 16.5, 4.6, 7.2)    # Left pod
    draw_pod(23.0, 16.0, 4.6, 7.2)   # Right pod
    draw_pod(15.5, 13.2, 5.6, 9.8)   # Tall dominant center pod
    draw_pod(17.0, 21.2, 4.0, 5.6)   # Small foreground pod

    # Organic webbing tendrils & amber bounce light across nest floor
    for tx, ty, tc in [
        (6, 23, cha[2]), (7, 24, sol[2]), (11, 23, cha[3]), (12, 24, org[2]),
        (13, 25, cha[2]), (20, 25, cha[2]), (21, 24, org[2]), (24, 23, cha[2]),
        (15, 27, sol[1]), (16, 27, cha[2]), (18, 27, sol[1]),
    ]:
        c.px(tx, ty, tc)

    return c


# ---------------------------------------------------------------------------
# 6. sf-w02-xno-geyser (3x2 = 48x32, Class B)
# Craggy basalt hydrothermal vent puffing bright pale-cyan mineral steam.
# ---------------------------------------------------------------------------
def make_xno_geyser() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Ground contact shadow
    c.ellipse(25.5, 25.5, 20.5, 5.0, asp[0])

    # Wide craggy volcanic basalt mound base (x=3..44, y=13..29)
    base_pts = [
        (4, 25), (7, 20), (12, 14), (20, 13), (28, 14), (33, 18),
        (38, 17), (43, 21), (44, 26), (39, 29), (26, 30), (11, 29),
    ]
    c.poly(base_pts, kur[1])
    c.poly_outline(base_pts, kur[0])

    # Furrowed basalt front ridges & sunlit left slopes (y=15..28)
    c.poly([(6, 24), (9, 19), (13, 15), (16, 18), (14, 27), (8, 27)], stn[3])
    c.poly([(15, 19), (21, 20), (20, 28), (14, 28)], stn[2])
    c.poly([(22, 20), (29, 18), (31, 27), (22, 29)], kur[2])
    c.poly([(32, 20), (37, 18), (41, 22), (39, 27), (32, 27)], stn[2])
    # Crisp sunlit rock ridge highlights
    c.line(8, 22, 12, 16, stn[4])
    c.line(15, 20, 15, 26, stn[4])
    c.line(33, 21, 36, 19, stn[3])
    # Dark vertical lava crevices
    c.line(13, 20, 12, 28, kur[0])
    c.line(21, 20, 22, 29, kur[0])
    c.line(31, 19, 32, 28, kur[0])

    # --- Main 3/4 Elliptical Hydrothermal Crater Rim (cx=20.0, cy=16.5, rx=9.0, ry=3.8) ---
    # Encrusted with pale-cyan & teal mineral sinter!
    c.ellipse(20.0, 16.5, 9.2, 4.0, stn[4])
    c.ellipse(20.0, 16.5, 8.2, 3.3, tel[3])
    # Concave inner crater mouth: shadowed upper-left wall + glowing cyan pool
    c.ellipse(20.0, 16.6, 6.6, 2.5, tel[0])
    c.ellipse(20.2, 17.2, 5.6, 1.8, tel[5])
    c.hline(17, 23, 17, gls[6])
    c.hline(18, 22, 18, whi[6])
    # Front crater rim lip encrusted with bright mineral deposits
    c.hline(14, 26, 19, tel[4])
    c.hline(15, 25, 20, stn[5])

    # Cyan mineral sinter trickle streaks running down front rock clefts
    for sx, sy, sc in [
        (17, 21, tel[4]), (17, 22, tel[3]), (16, 23, gls[4]), (16, 24, tel[2]),
        (24, 20, tel[4]), (25, 21, tel[3]), (25, 22, tel[2]),
    ]:
        c.px(sx, sy, sc)

    # Secondary smaller fumarole mouth on right spur (cx=37, cy=20)
    c.ellipse(37.0, 20.0, 3.2, 1.6, tel[2])
    c.rect(36, 20, 38, 20, tel[5])
    c.px(37, 20, whi[6])

    # --- Billowing Pale-Cyan Mineral Steam Plume (y=1..17, x=13..41) ---
    # Layered cloud puffs shaded with 3D volumetric top-left light (zero alpha blur!)
    puffs = [
        # (cx, cy, rx, ry)
        (20.0, 13.5, 4.2, 3.5),
        (17.5, 9.5, 5.2, 3.8),
        (23.5, 9.0, 5.5, 4.0),
        (20.5, 5.5, 5.8, 3.6),
        (27.5, 5.0, 4.8, 3.0),
        (32.5, 3.5, 3.2, 2.0),
        # Wisp from secondary right fumarole
        (37.5, 16.5, 2.5, 2.5),
        (39.0, 13.5, 2.8, 2.0),
    ]
    # 1) Soft cool-cyan outer cloud silhouette
    for pcx, pcy, prx, pry in puffs:
        c.ellipse(pcx, pcy, prx, pry, gls[3])
    # 2) Mid-tone luminous cyan-white cloud body
    for pcx, pcy, prx, pry in puffs:
        c.ellipse(pcx - 0.3, pcy - 0.3, prx * 0.84, pry * 0.82, gls[6])
    # 3) Bright sunlit top-left puff crowns
    for pcx, pcy, prx, pry in puffs:
        c.ellipse(pcx - 0.9, pcy - 0.8, prx * 0.56, pry * 0.52, whi[6])
    # 4) Energetic teal-cyan mineral glow near vent throat (y=11..17)
    c.ellipse(20.0, 14.5, 3.5, 2.5, tel[5])
    c.vline(20, 11, 17, whi[6])
    c.vline(19, 12, 16, cwh[5])
    c.px(37, 18, tel[5])
    c.px(37, 17, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. sf-w02-xno-wreck (3x2 = 48x32, Class A)
# Half-buried scorched titanium starship wing wreckage sticking out of
# alien regolith.
# ---------------------------------------------------------------------------
def make_xno_wreck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    kur = R["kuro"]
    stn = R["stone"]
    tar = R["tarmac"]
    asp = R["asphalt"]
    sol = R["soil"]
    org = R["orange"]
    cha = R["cha"]
    tel = R["teal"]
    gls = R["glass"]

    # Ground impact shadow
    c.ellipse(25.0, 25.5, 20.5, 4.8, asp[0])

    # Impact furrow & heaped alien regolith berm (x=3..45, y=19..30)
    c.poly([(3, 25), (12, 21), (36, 19), (45, 24), (42, 29), (18, 30), (6, 28)], tar[1])
    # Dark impact skid trench on left behind wing
    c.poly([(5, 25), (12, 23), (20, 24), (17, 27), (7, 27)], kur[0])

    # --- Tilted Swept Titanium Starship Wing Sticking Out of Regolith (x=5..38, y=2..25) ---
    # 1) Torn 3/4 Structural Cross-Section & Shaded Right Thickness (x=23..38, y=3..23)
    wing_thick = [(25, 3), (29, 4), (38, 17), (35, 21), (20, 25), (18, 22)]
    c.poly(wing_thick, kur[1])
    c.poly_outline(wing_thick, kur[0])
    # Exposed internal titanium honeycomb ribs & severed conduits along jagged break
    for rx, ry in [(27, 6), (29, 9), (31, 12), (33, 15), (35, 18)]:
        c.hline(rx - 1, rx + 1, ry, stl[4])
        c.hline(rx - 1, rx + 1, ry + 1, kur[0])
    # Damaged sparking cyan plasma conduit exposed inside wing fracture!
    c.rect(30, 13, 31, 15, tel[5])
    c.px(31, 14, whi[6])
    c.px(32, 13, gls[5])

    # 2) Broad 3/4 Angled Upper Titanium Wing Surface
    wing_top = [(6, 6), (25, 2), (35, 16), (19, 24)]
    c.poly(wing_top, stl[5])
    # Subtle gradient toward scorched trailing break
    c.poly([(17, 4), (25, 2), (35, 16), (26, 20)], ibu[4])
    c.poly([(22, 3), (25, 2), (35, 16), (31, 18)], stl[3])

    # Swept armored white-titanium leading-edge slat (top-left sunlit!)
    lead_slat = [(6, 6), (25, 2), (26, 4), (8, 9)]
    c.poly(lead_slat, whi[5])
    c.line(7, 6, 24, 2, whi[6])

    # Faded orange expedition hazard stripe across upper wing panel
    stripe_pts = [(10, 11), (13, 10), (22, 20), (19, 22)]
    c.poly(stripe_pts, org[3])
    c.line(11, 11, 20, 21, org[4])

    # Recessed titanium hull panel seams & rivets
    c.line(15, 6, 25, 19, stl[2])
    c.line(16, 6, 26, 19, whi[5])
    c.line(11, 14, 28, 9, stl[3])

    # Heavy crash/reentry carbon scorch streaks & jagged torn notches
    scorch_clusters = [
        (22, 5, 3, 2, kur[1]), (24, 6, 3, 3, kur[2]), (27, 10, 3, 2, cha[1]),
        (29, 12, 3, 3, kur[1]), (20, 14, 3, 2, asp[2]), (23, 15, 3, 2, kur[2]),
        (15, 17, 2, 2, cha[2]), (31, 15, 3, 2, kur[0]),
    ]
    for sx, sy, sw, sh, scol in scorch_clusters:
        c.rect(sx, sy, sx + sw - 1, sy + sh - 1, scol)

    # Outer material dark-ramp wing contour (with jagged notches on torn right edge)
    c.line(6, 6, 25, 2, stl[1])
    c.line(6, 6, 19, 24, stl[0])
    for jx, jy in [(26, 4), (28, 7), (30, 10), (33, 13), (35, 16)]:
        c.px(jx, jy, kur[0])

    # 3) Foreground Heaped Regolith Mound overlapping buried wing root (x=14..44, y=20..29)
    mound_pts = [(13, 25), (18, 21), (26, 20), (35, 20), (43, 24), (40, 29), (19, 29)]
    c.poly(mound_pts, stn[1])
    # 3/4 sunlit regolith ridge crests pushed up by crash
    c.poly([(16, 24), (20, 21), (28, 21), (33, 22), (27, 25), (18, 26)], stn[3])
    c.hline(20, 28, 21, stn[4])
    c.hline(19, 36, 28, kur[0])
    for dx, dy, dc in [
        (22, 24, sol[2]), (25, 23, tar[4]), (30, 24, sol[1]), (35, 23, stn[3]),
        # Scattered torn titanium hull shard lying on regolith at right
        (37, 24, stl[5]), (38, 24, whi[5]), (39, 25, stl[4]), (38, 25, stl[3]), (39, 26, kur[0]),
    ]:
        c.px(dx, dy, dc)

    return c


# ---------------------------------------------------------------------------
# 8. sf-w02-xno-console (2x2 = 32x32, Class A)
# Triangular dark-metal alien pedestal projecting floating geometric light runes.
# ---------------------------------------------------------------------------
def make_xno_console() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    ink = R["ink"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    asp = R["asphalt"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    org = R["orange"]
    whi = R["white"]
    cwh = R["coolwhite"]

    # Ground contact shadow
    c.ellipse(16.5, 27.0, 11.5, 3.5, asp[0])

    # --- 1) Stepped Triangular Base Plinth (x=5..26, y=23..29) ---
    base_l = [(5, 24), (15, 29), (15, 27), (6, 22)]
    base_r = [(26, 24), (16, 29), (16, 27), (25, 22)]
    c.poly(base_l, kur[3])
    c.poly(base_r, kur[1])
    c.line(5, 24, 15, 29, kur[0])
    c.line(26, 24, 16, 29, kur[0])

    # --- 2) Faceted Triangular Dark-Metal Pedestal Body (y=13..28) ---
    # Front-left sloped obsidian-alloy face (sunlit)
    face_l = [(5, 14), (15, 21), (15, 28), (7, 24)]
    c.poly(face_l, kaw[2])
    c.line(6, 15, 8, 24, ibu[3])
    # Front-right sloped obsidian-alloy face (shaded)
    face_r = [(26, 14), (16, 21), (16, 28), (24, 24)]
    c.poly(face_r, ink[0])

    # Inlaid glowing runes on left & right pedestal faces + central prow seam
    c.line(9, 19, 13, 23, tel[4])
    c.px(11, 21, gls[6])
    c.line(22, 19, 18, 23, gls[3])
    c.vline(15, 21, 28, tel[5])
    c.vline(16, 21, 28, gls[4])

    # 3/4 Triangular Delta Top Control Deck (y=13..21 -> 9px visible top plane!)
    top_tri = [(5, 14), (26, 14), (16, 21), (15, 21)]
    c.poly(top_tri, kur[3])
    # Outer brushed titanium bevel on delta deck
    c.line(5, 14, 26, 14, ibu[4])
    c.line(5, 14, 15, 21, ibu[5])
    c.line(26, 14, 16, 21, kur[4])
    # Outer silhouette contour
    c.line(4, 14, 6, 24, kur[0])
    c.line(27, 14, 25, 24, kur[0])

    # Recessed triangular obsidian touch field & central cyan projector lens on deck
    c.poly([(8, 15), (23, 15), (15.5, 19.5)], kur[1])
    c.poly([(12, 16), (19, 16), (15.5, 18.5)], tel[4])
    c.hline(14, 17, 16, gls[6])
    c.hline(15, 16, 17, whi[6])
    # Tiny status touch nodes at rear-left & rear-right corners of deck
    c.px(9, 15, org[4])
    c.px(10, 16, tel[5])
    c.px(21, 16, blu[5])
    c.px(22, 15, tel[4])

    # --- 3) Floating Octahedron Crystal & Geometric Holographic Runes (y=2..14) ---
    # Subtle vertical projection beam pillars from lens
    c.vline(13, 11, 14, gls[3])
    c.vline(18, 11, 14, gls[3])

    # Central levitating 3/4 faceted cyan crystal (x=13..18, y=2..11)
    c.poly([(15, 2), (12, 6), (15, 8)], whi[6])   # top-left pyramid facet
    c.poly([(16, 2), (19, 6), (16, 8)], tel[5])   # top-right pyramid facet
    c.poly([(12, 7), (15, 8), (15, 11)], gls[6])  # bottom-left inverted facet
    c.poly([(19, 7), (16, 8), (16, 11)], gls[4])  # bottom-right inverted facet
    c.vline(15, 3, 10, whi[6])
    # Crisp dark-glass contour on crystal tips so it pops cleanly
    c.px(15, 1, gls[2])
    c.px(16, 1, gls[2])
    c.px(15, 12, tel[3])
    c.px(16, 12, tel[3])

    # Left & Right floating geometric holographic rune brackets (x=6..10 & x=21..25, y=5..12)
    # Left rune bracket + glyph dots
    c.line(9, 5, 6, 8, gls[6])
    c.line(6, 8, 9, 11, tel[5])
    c.px(8, 8, whi[6])
    c.px(10, 10, blu[5])
    # Right rune bracket + glyph dots
    c.line(22, 5, 25, 8, gls[6])
    c.line(25, 8, 22, 11, tel[5])
    c.px(23, 8, whi[6])
    c.px(21, 10, blu[5])

    return c


# ---------------------------------------------------------------------------
# 9. sf-w02-xno-boulder (3x2 = 48x32, Class B)
# Weathered cratered grey-slate alien volcanic rock formation.
# ---------------------------------------------------------------------------
def make_xno_boulder() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    pav = R["pavement"]
    ibu = R["ibushi"]
    kaw = R["kawara"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.ellipse(25.5, 25.5, 20.5, 5.0, asp[0])

    # --- 1) Main Asymmetric Two-Lobe Volcanic Basalt Mass (x=4..44, y=4..29) ---
    # Right secondary spur (x=28..44, y=11..27)
    spur_body = [(28, 13), (35, 11), (42, 13), (44, 19), (42, 26), (34, 28), (27, 26)]
    c.poly(spur_body, stn[1])
    c.poly_outline(spur_body, kur[0])
    # Spur 3/4 top table plane (y=12..18)
    spur_top = [(29, 13), (35, 12), (41, 14), (40, 18), (33, 19), (29, 17)]
    c.poly(spur_top, stn[4])
    c.hline(32, 39, 18, stn[5])  # front brow highlight

    # Main dominant boulder lobe (x=5..34, y=4..28)
    main_body = [
        (6, 16), (8, 8), (15, 4), (25, 5), (32, 9),
        (34, 17), (32, 26), (22, 29), (11, 28), (5, 24),
    ]
    c.poly(main_body, stn[2])
    # Shaded right & lower-right columnar rock face
    c.poly([(22, 14), (32, 9), (34, 17), (32, 26), (22, 29)], stn[1])
    c.poly([(27, 15), (33, 13), (33, 25), (26, 28)], kaw[1])
    # Sunlit front-left vertical rock facets
    c.poly([(6, 16), (14, 14), (16, 27), (11, 28), (6, 24)], stn[3])
    c.poly_outline(main_body, kur[0])

    # Main 3/4 Top Plateau (y=5..15 -> 11px deep flat/stepped volcanic top!)
    main_top = [(9, 9), (15, 5), (25, 6), (31, 9), (29, 14), (20, 15), (11, 14)]
    c.poly(main_top, stn[5])
    c.poly([(20, 6), (25, 6), (31, 9), (29, 14), (20, 15)], pav[4])
    # Crisp sunlit front-top plateau rim
    c.line(11, 14, 20, 15, stn[6])
    c.line(20, 15, 28, 14, ibu[5])
    c.line(10, 8, 15, 5, stn[6])

    # Secondary left stepped mid-terrace shelf (x=7..16, y=13..18)
    shelf_l = [(7, 15), (12, 13), (17, 15), (15, 18), (8, 18)]
    c.poly(shelf_l, pav[4])
    c.hline(9, 15, 18, stn[5])
    c.hline(9, 15, 19, stn[1])

    # Columnar fracture seams down front elevation
    c.line(16, 16, 15, 27, kur[1])
    c.line(17, 16, 16, 27, stn[4])
    c.line(24, 16, 25, 28, kur[0])
    c.line(35, 19, 36, 27, kur[0])

    # --- 2) Porous Vesicular Volcanic Pockmarks / Mini-Craters ---
    # Each pit has dark top-left shadow + bright bottom-right rim!
    craters = [
        (14, 8, 4, 2, True),
        (22, 9, 4, 3, True),
        (18, 12, 3, 2, True),
        (34, 14, 4, 2, True),
        (11, 21, 3, 2, False),
        (20, 21, 3, 3, False),
        (28, 22, 3, 2, False),
        (39, 21, 2, 2, False),
    ]
    for cx0, cy0, cw, ch, on_top in craters:
        c.rect(cx0, cy0, cx0 + cw - 1, cy0 + ch - 1, kur[1] if on_top else kur[0])
        c.px(cx0, cy0, kur[0])
        # Sunlit bottom-right inner lip
        c.hline(cx0 + 1, cx0 + cw - 1, cy0 + ch - 1, stn[6] if on_top else stn[4])
        c.px(cx0 + cw - 1, cy0, stn[5] if on_top else stn[3])

    # Small detached basalt talus cobbles at front-left & front-right
    c.rect(3, 25, 7, 28, kur[0])
    c.rect(4, 25, 6, 26, stn[4])
    c.hline(4, 6, 27, stn[2])

    c.rect(40, 25, 44, 28, kur[0])
    c.rect(41, 25, 43, 26, stn[3])
    c.hline(41, 43, 27, kur[2])

    return c


# ---------------------------------------------------------------------------
# 10. sf-w02-xno-crater-dc (3x2 = 48x32, Class C, decal=True)
# Walkable shallow impact crater decal with radial dust streaks.
# ---------------------------------------------------------------------------
def make_xno_crater_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    kaw = R["kawara"]
    gls = R["glass"]

    cx, cy = 23.5, 15.5

    # 1) Radial ejecta dust streaks radiating flat across ground (foreshortened ~1.7:1)
    ray_angles_deg = [0, 24, 48, 76, 108, 136, 162, 186, 212, 238, 268, 296, 328]
    ray_lengths = [1.05, 0.92, 0.85, 0.96, 0.88, 1.02, 1.08, 0.90, 0.98, 0.86, 0.94, 0.88, 1.00]
    for deg, rlen in zip(ray_angles_deg, ray_lengths):
        rad = math.radians(deg)
        steps = int(19 * rlen)
        for s in range(9, steps + 1):
            px = int(round(cx + math.cos(rad) * s * 1.04))
            py = int(round(cy + math.sin(rad) * s * 0.63))
            col = tar[3] if s < 14 else (tar[2] if (deg % 2 == 0) else asp[2])
            c.px(px, py, col)
            if s < 15:
                c.px(px + (1 if math.cos(rad) >= 0 else -1), py, tar[2])

    # 2) Foreshortened 3/4 Impact Crater Rim & Concave Shallow Bowl
    for y in range(2, 30):
        for x in range(2, 46):
            dx = (x - cx) / 16.5
            dy = (y - cy) / 9.8
            r = math.sqrt(dx * dx + dy * dy)
            ang = math.atan2(dy, dx)
            # Organic jagged lobe modulation on outer ejecta blanket
            wobble = 0.08 * math.sin(ang * 5.0) + 0.05 * math.cos(ang * 8.0)

            if r > 1.02 + wobble:
                continue

            # Outer ejecta apron (0.76 < r <= 1.02)
            if r > 0.76 + wobble * 0.5:
                outer_light = -0.6 * dx - 0.7 * dy
                col = stn[3] if outer_light > 0.18 else (tar[3] if outer_light > -0.18 else tar[1])
                c.px(x, y, col)
            # Raised rocky crater rim crest (0.63 < r <= 0.76)
            elif r > 0.63 + wobble * 0.3:
                outer_light = -0.6 * dx - 0.7 * dy
                col = pav[4] if outer_light > 0.10 else (stn[3] if outer_light > -0.25 else tar[2])
                c.px(x, y, col)
            # Concave inner crater bowl slope (0.28 < r <= 0.63) -> INVERTED top-left shadow!
            elif r > 0.28:
                inner_sun = 0.62 * dx + 0.72 * dy  # positive on bottom-right inner wall!
                if inner_sun < -0.22:
                    col = asp[0]  # top-left inner wall cast shadow
                elif inner_sun < -0.04:
                    col = tar[0]
                elif inner_sun < 0.16:
                    col = tar[2]
                elif inner_sun < 0.34:
                    col = tar[4]
                else:
                    col = stn[3]  # sunlit bottom-right inner crater slope!
                c.px(x, y, col)
            # Central fused impactite floor & meteorite core (r <= 0.28)
            else:
                c.px(x, y, kur[1] if r < 0.16 else kaw[1])

    # Tiny vitrified meteorite core glint & concentric shock cracks inside floor
    c.rect(23, 15, 24, 16, kaw[2])
    c.px(23, 15, gls[2])
    c.px(25, 16, asp[0])
    c.line(19, 15, 21, 14, asp[1])
    c.line(26, 17, 28, 16, tar[3])

    # Small scattered ejecta gravel clusters (2px each, calm walkable contrast)
    for gx, gy, gc1, gc2 in [
        (5, 10, tar[3], asp[1]),
        (40, 9, tar[3], tar[1]),
        (8, 23, stn[3], tar[1]),
        (39, 22, tar[4], asp[1]),
    ]:
        c.px(gx, gy, gc1)
        c.px(gx + 1, gy, gc2)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w02-xno-crystal", 3, 3, "Class B", make_xno_crystal),
    ("sf-w02-xno-monolith", 2, 4, "Class A", make_xno_monolith),
    ("sf-w02-xno-flora", 2, 3, "Class B", make_xno_flora),
    ("sf-w02-xno-arch", 4, 4, "Class A", make_xno_arch),
    ("sf-w02-xno-egg", 2, 2, "Class B", make_xno_egg),
    ("sf-w02-xno-geyser", 3, 2, "Class B", make_xno_geyser),
    ("sf-w02-xno-wreck", 3, 2, "Class A", make_xno_wreck),
    ("sf-w02-xno-console", 2, 2, "Class A", make_xno_console),
    ("sf-w02-xno-boulder", 3, 2, "Class B", make_xno_boulder),
    ("sf-w02-xno-crater-dc", 3, 2, "Class C (decal)", make_xno_crater_dc),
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
    cell_w, cell_h = 320, 356
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 23, 33, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "SF02 Hangar, Cargo & Outpost - Batch sf02_b05 Alien Terrain, Crystals & Relics (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 35, 48, 255), outline=(56, 68, 88, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(50, 59, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 76, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 76, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 98, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 48, 62, 255), outline=(88, 102, 128, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 168, 190, 255))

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
