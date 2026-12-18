#!/usr/bin/env python3
"""OGv2 Sky Island Airship Dock & Ancient Wind Shrine Batch 4 (Round 13->14 Batch C).

Pure 1-Pass Carbon Medium procedural pixel-art generator targeting
harness/object-gen-v2/palettes/sky-island.json with:
- Strict 3/4 top-down perspective (25-45% visible top planes, NW light source, SE opaque AO)
- Material-tinted outlines with ZERO #000000 pure black (pb=0)
- 100% locked palette (pv=0) and strict binary alpha 0 or 255 (av=0)
- 16px tile grid alignment, seamless tiling on bridge (E-W) & vertical pier railing (N-S),
  walkable transparent arch opening, and ZERO ASCII/Latin text or numerals.

Outputs:
  tiledata/sky-island/dock-ogv2/pieces/
    1. si-sky-bridge-ew.png        (32x32 px = 2x2 tiles, horizontally seamless x=0 <-> x=31)
    2. si-dock-notice-board.png    (32x32 px = 2x2 tiles)
    3. si-dock-pier-railing-ns.png (16x32 px = 1x2 tiles, vertically seamless y=0 <-> y=31)
    4. si-ruin-broken-arch.png     (64x48 px = 4x3 tiles, center x=18..45, y=24..47 100% transparent)
  tiledata/sky-island/dock-ogv2/sheet_b4_4x.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2" / "src"))
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
OUT_DIR = ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "pieces"
SHEET_PATH = ROOT / "tiledata" / "sky-island" / "dock-ogv2" / "sheet_b4_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = load_ramps()


class Canvas:
    """Strict palette-locked RGBA pixel canvas with binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [
            [(0, 0, 0, 0) for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = (0, 0, 0, 0)

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if 0 <= y < self.h:
            if x0 > x1:
                x0, x1 = x1, x0
            row = self.px[y]
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if 0 <= x < self.w:
            if y0 > y1:
                y0, y1 = y1, y0
            for y in range(max(0, y0), min(self.h, y1 + 1)):
                self.px[y][x] = c

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thick <= 1:
                self.p(x0, y0, c)
            else:
                r = thick // 2
                self.rect(x0 - r, y0 - r, x0 + (thick - 1 - r), y0 + (thick - 1 - r), c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def chamfer_box(self, x0: int, y0: int, x1: int, y1: int, ch: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, ch - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([px for row in self.px for px in row])
        return im

    def save(self, path: Path) -> None:
        im = self.to_image()
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path)


# ==============================================================================
# 1. si-sky-bridge-ew.png (32x32 px = 2x2 tiles, HORIZONTALLY SEAMLESS x=0 <-> x=31!)
#    Floating east-west wooden & brass sky-island footbridge:
#    - Top strip (y=0..7): Ornate timber-and-brass north handrail w/ cyan crystal finials
#    - Middle (y=8..25): Wide sunlit weathered oak bridge deck planks w/ brass trim
#    - Bottom (y=26..31): Timber underside truss & carved stone corbel lip over open sky
# ==============================================================================
def build_sky_bridge_ew() -> Path:
    cv = Canvas(32, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    sn = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]

    # --------------------------------------------------------------------------
    # A) TOP STRIP (y=0..7): Ornate Timber-and-Brass North Handrail + Cyan Finials
    #    Open-sky transparent cutouts above handrail (y=0..1 outside finials) and
    #    between vertical brass balusters (y=4..5) give authentic airy 3/4 depth!
    #    16px repeating architectural module: posts centered at x=6..9 and x=22..25
    #    so x=0 and x=31 meet mid-rail with 100% seamless continuity.
    # --------------------------------------------------------------------------
    # Continuous horizontal upper polished brass & oak handrail bar (y=2..3, x=0..31)
    for x in range(32):
        u = x % 16
        cv.p(x, 2, og[0])
        # Sunlit top bevel of brass top rail
        cv.p(x, 3, yl[5] if u not in (0, 15) else og[5])
        # Warm timber sub-rail under brass cap (y=4)
        cv.p(x, 4, cha[4] if (x % 4) != 0 else cha[3])

    # Vertical brass balusters at y=5 across open sky gap + continuous north oak curb (y=6..7)
    for x in range(32):
        u = x % 16
        # Open sky peeks through at y=5 except at turned brass balusters (u in 1, 4, 11, 14)
        if u in (1, 4, 11, 14):
            cv.p(x, 5, og[4] if u in (1, 11) else yl[4])
            cv.p(x + 1 if x + 1 < 32 else 0, 5, og[1])
        # Continuous 3/4 north bridge stringer curb & brass toe-kick (y=6..7)
        cv.p(x, 6, cd[5] if (x % 8) != 3 else ea[4])
        cv.p(x, 7, dw[2] if (x % 4) != 1 else og[3])

    # Twin Ornate Timber-and-Brass Newel Posts w/ Glowing Cyan Crystal Finials (x=6..9, 22..25)
    for px0 in (6, 22):
        # Post shaft (y=3..7, x=px0..px0+3)
        cv.rect(px0, 3, px0 + 3, 7, dw[0])
        for y in range(4, 7):
            cv.p(px0 + 1, y, cha[6] if y == 4 else cha[5])
            cv.p(px0 + 2, y, ea[3] if y < 6 else sl[2])
        # Gleaming brass collar ring at y=3 & base collar at y=7
        cv.p(px0, 3, og[0])
        cv.p(px0 + 1, 3, wh[6])
        cv.p(px0 + 2, 3, og[5])
        cv.p(px0 + 3, 3, og[1])
        cv.p(px0 + 1, 7, yl[4])
        cv.p(px0 + 2, 7, og[3])

        # Faceted Glowing Cyan Aether Crystal Finial (y=0..2, x=px0..px0+3)
        cv.hline(px0 + 1, px0 + 2, 0, tl[1])
        cv.p(px0 + 1, 0, wh[6])
        cv.p(px0 + 2, 0, fl[6])
        cv.rect(px0, 1, px0 + 3, 2, tl[0])
        cv.p(px0 + 1, 1, wh[6])
        cv.p(px0 + 2, 1, fl[6])
        cv.p(px0 + 1, 2, fl[5])
        cv.p(px0 + 2, 2, gl[5])

    # --------------------------------------------------------------------------
    # B) MIDDLE (y=8..25): Wide Sunlit Weathered Oak Bridge Deck Planks & Brass Trim
    #    8 transverse N-S oak deck planks (4px wide each: x=0..3, 4..7, ..., 28..31)
    #    framed by recessed brass runner strips (y=9 and y=22) and a low 3/4 south
    #    brass-studded safety curb rail (y=23..25).
    # --------------------------------------------------------------------------
    plank_tones = [
        (cd[5], fw[4], ea[4]),
        (fw[5], cd[4], ea[3]),
        (cd[5], ea[5], fw[3]),
        (fw[4], cd[4], ea[3]),
        (cd[6], cd[5], fw[4]),
        (fw[5], ea[4], ea[3]),
        (cd[5], fw[4], cd[3]),
        (fw[4], ea[4], ea[3]),
    ]
    for p_idx in range(8):
        x0 = p_idx * 4
        hi_c, mid_c, sh_c = plank_tones[p_idx]
        for y in range(10, 22):
            # Left plank bevel highlight, 2px sunlit oak body, right plank seam groove
            cv.p(x0, y, hi_c if y < 18 else mid_c)
            cv.p(x0 + 1, y, mid_c)
            cv.p(x0 + 2, y, mid_c if (y + p_idx) % 5 != 0 else sh_c)
            cv.p(x0 + 3, y, wd[2] if y not in (14, 15) else dw[2])

        # Subtle wood grain knots & plank joinery lines so deck feels handcrafted
        gy = 12 + (p_idx * 3) % 7
        cv.p(x0 + 1, gy, sh_c)
        cv.p(x0 + 2, gy, sh_c)
        if p_idx % 2 == 1:
            cv.p(x0 + 1, 16, hi_c)

    # Crisp 1px north handrail shadow cast onto top of oak deck (y=8) + north brass trim (y=9)
    for x in range(32):
        p_idx = x // 4
        in_post_shadow = (x in range(7, 11)) or (x in range(23, 27))
        cv.p(x, 8, dw[1] if in_post_shadow else wd[2])
        # Recessed gleaming north brass deck runner strip w/ rivets every 4px (y=9)
        if x % 4 == 1:
            cv.p(x, 9, yl[5])
        elif x % 4 == 3:
            cv.p(x, 9, og[1])
        else:
            cv.p(x, 9, og[4] if x % 2 == 0 else og[3])

    # Subtle glowing cyan reflection pool on north deck trim below finials
    for cx in (7, 8, 23, 24):
        cv.p(cx, 8, tl[2])
        cv.p(cx, 9, fl[5] if cx in (7, 23) else yl[5])

    # Central inlaid brass expansion seam / sky-compass runner stripe at y=15..16
    for x in range(32):
        if x % 4 == 3:
            cv.p(x, 15, dw[2])
        elif x % 8 in (1, 2):
            cv.p(x, 15, cha[6])
        if (x - 7) % 16 in (0, 1):
            # Subtle brass & cyan aether deck medallion inlay aligned w/ bridge posts
            cv.p(x, 15, og[4])
            cv.p(x, 16, fl[5] if (x - 7) % 16 == 0 else tl[4])

    # South Recessed Brass Deck Trim (y=22) + Low 3/4 South Timber & Brass Curb Rail (y=23..25)
    for x in range(32):
        # Brass runner trim at south edge of walkable planks (y=22)
        if x % 4 == 1:
            cv.p(x, 22, yl[5])
        elif x % 4 == 3:
            cv.p(x, 22, og[1])
        else:
            cv.p(x, 22, og[4])

        # South curb top bevel (y=23, brightest sunlit south lip!)
        u = x % 16
        if u in (6, 7, 8, 9):
            # Brass south stanchion cap aligned with north post
            cv.p(x, 23, wh[6] if u == 7 else (yl[5] if u in (6, 8) else og[4]))
            cv.p(x, 24, og[4] if u in (6, 7) else og[2])
            cv.p(x, 25, og[0])
        else:
            cv.p(x, 23, cd[6] if (x % 4) != 3 else cd[4])
            cv.p(x, 24, cha[4] if (x % 4) != 3 else cha[2])
            cv.p(x, 25, dw[1])

    # --------------------------------------------------------------------------
    # C) BOTTOM (y=26..31): Carved Celeste-Stone Corbel Lip & Timber Underside Truss
    #    - y=26..27: Continuous carved Celeste sky-stone corbel lip w/ cyan rune studs
    #    - y=28..31: Stepped stone corbel brackets (x=5..10, 21..26) + diagonal oak &
    #      iron underside arch truss struts over transparent open-sky arch cutouts!
    # --------------------------------------------------------------------------
    # Continuous carved white/celeste stone corbel cornice lip (y=26..27, x=0..31)
    for x in range(32):
        u = x % 16
        cv.p(x, 26, cw[5] if (x % 8) != 0 else sn[3])
        cv.p(x, 27, sn[3] if u not in (6, 7, 8, 9) else cw[4])

    # Underside dark oak deck soffit beam at y=28 (continuous across x=0..31)
    for x in range(32):
        cv.p(x, 28, dw[1] if (x % 4) != 0 else ink[0])

    # Diagonal timber & iron underside truss struts spanning between stone corbels (y=28..30)
    # Seamless across x=31 <-> x=0:
    #   Corbel brackets occupy u = x % 16 in 5..10 (i.e. x=5..10 and x=21..26).
    #   Truss arch spans u in 11..15 and 0..4 (10px clear arch span across seam & center!).
    truss_arch_rows = {
        11: (28, 30),  # Diagonal oak strut descending from corbel right
        12: (28, 29),
        13: (28, 29),  # Crown of underside arch (y=30..31 open sky!)
        14: (28, 28),  # Highest arch apex (y=29..31 open sky!)
        15: (28, 28),  # <-- SEAM LEFT (x=15, x=31): y=28 solid, y=29..31 open sky!
        0:  (28, 28),  # <-- SEAM RIGHT (x=16, x=0): y=28 solid, y=29..31 open sky!
        1:  (28, 28),
        2:  (28, 29),
        3:  (28, 29),
        4:  (28, 30),  # Diagonal oak strut meeting next corbel left
    }
    for x in range(32):
        u = x % 16
        if u in truss_arch_rows:
            _, y_end = truss_arch_rows[u]
            if y_end >= 29:
                # Diagonal timber truss chord w/ forged iron gusset bolt
                cv.p(x, 28, cha[4] if u in (11, 12, 3, 4) else sl[2])
                cv.p(x, 29, cha[3] if u in (11, 4) else dw[1])
                if y_end >= 30:
                    cv.p(x, 30, dw[0])
            else:
                # Forged iron tie-rod keystone plate at arch crown (u in 14, 15, 0, 1)
                cv.p(x, 28, st[3] if u in (15, 0) else sl[1])
                if u in (15, 0):
                    cv.p(x, 29, kr[0])  # Crisp 2px seamless iron keystone tie across x=31<->0!

    # Carved Stepped Celeste-Stone Corbel Brackets under Bridge Columns (x=5..10, 21..26, y=27..31)
    for cx0 in (5, 21):
        # Upper wide corbel block (x=cx0..cx0+5, y=27..29)
        cv.rect(cx0, 27, cx0 + 5, 29, sn[0])
        cv.hline(cx0 + 1, cx0 + 3, 27, wh[5])
        cv.p(cx0 + 4, 27, cw[3])
        cv.p(cx0 + 1, 28, wh[5])
        cv.p(cx0 + 2, 28, fl[6])  # Glowing cyan sky-stone levitation rune core!
        cv.p(cx0 + 3, 28, tl[4])
        cv.p(cx0 + 4, 28, sn[2])
        cv.hline(cx0 + 1, cx0 + 4, 29, sn[2])
        # Stepped lower pendant tip (x=cx0+1..cx0+4, y=30..31) over open sky
        cv.rect(cx0 + 1, 30, cx0 + 4, 31, sn[0])
        cv.p(cx0 + 2, 30, cw[3])
        cv.p(cx0 + 3, 30, sn[2])
        cv.p(cx0 + 2, 31, sn[1])
        cv.p(cx0 + 3, 31, ink[0])

    out = OUT_DIR / "si-sky-bridge-ew.png"
    cv.save(out)
    return out


# ==============================================================================
# 2. si-dock-notice-board.png (32x32 px = 2x2 tiles)
#    Ornate roofed cedar & bronze Sky Adventurers' Errand Bulletin Board:
#    - Small shingled blue-slate gabled canopy roof (y=0..9) w/ bronze ridge finial
#    - Cedar & bronze bulletin frame (y=9..24) w/ 4 colorful pinned parchment quest
#      sheets & wax seals (abstract pixel bars/dots ONLY — ZERO letters/numerals!)
#    - Mounted on twin heavy timber posts (y=24..30) w/ stone/iron bases & SE shadow
# ==============================================================================
def build_dock_notice_board() -> Path:
    cv = Canvas(32, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    sn = R["stone"]
    rt = R["rooftile"]
    kw = R["kawara"]
    tl_roof = R["tile"]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    rd = R["red"]
    pk = R["pink"]
    bl = R["blue"]
    gr = R["green"]
    tl = R["teal"]
    fl = R["foliage"]

    # 1) SE Ground Contact AO Shadow under Twin Posts & Board Overhang (y=27..31)
    cv.chamfer_box(4, 28, 11, 31, 1, ink[0])
    cv.chamfer_box(22, 28, 29, 31, 1, ink[0])
    cv.hline(10, 23, 29, ink[0])
    cv.hline(11, 24, 30, ink[0])

    # 2) Twin Heavy Cedar Timber Mounting Posts & Iron/Stone Footings (y=23..30)
    for px0 in (4, 23):
        # Stepped stone & forged-iron base shoe (x=px0..px0+4, y=28..30)
        cv.rect(px0, 28, px0 + 4, 30, kr[0])
        cv.p(px0 + 1, 28, st[5])
        cv.p(px0 + 2, 28, st[4])
        cv.p(px0 + 3, 28, st[2])
        cv.p(px0 + 1, 29, sn[3])
        cv.p(px0 + 2, 29, sn[2])
        cv.p(px0 + 3, 29, sn[1])

        # Sturdy vertical cedar timber post shaft (x=px0..px0+4, y=23..27)
        cv.rect(px0, 23, px0 + 4, 27, dw[0])
        for y in range(24, 28):
            cv.p(px0 + 1, y, cha[6] if y == 25 else cd[5])
            cv.p(px0 + 2, y, fw[3])
            cv.p(px0 + 3, y, wd[2])
        # Bronze ring collar around post at y=25
        cv.p(px0 + 1, 25, yl[5])
        cv.p(px0 + 2, 25, og[4])
        cv.p(px0 + 3, 25, og[2])

    # Lower Horizontal Cedar Brace Crossbar & Diagonal Knee Brackets (y=24..26)
    cv.rect(8, 25, 23, 26, dw[0])
    cv.hline(9, 22, 25, fw[3])
    cv.p(9, 26, wd[2])
    cv.p(10, 27, dw[1])
    cv.p(22, 26, wd[1])
    cv.p(21, 27, dw[0])

    # 3) Ornate Molded Cedar & Bronze Bulletin Frame (x=3..28, y=9..24)
    cv.rect(3, 9, 28, 24, dw[0])
    # Outer sunlit cedar bevel & shaded right/bottom frame molding
    cv.hline(4, 27, 9, cd[4])
    cv.vline(4, 10, 23, cd[5])
    cv.vline(27, 10, 23, wd[2])
    cv.hline(4, 27, 23, cha[5])  # Projecting 3/4 bottom chalk/errand ledge!
    cv.hline(4, 27, 24, dw[1])

    # Recessed dark cork/baize pinboard interior (x=5..26, y=10..22)
    for y in range(10, 23):
        for x in range(5, 27):
            if y == 10:
                col = dw[0]  # Deep canopy eave shadow across top of corkboard
            elif x == 5:
                col = dw[1]  # Inner frame rabbet shadow
            else:
                col = sl[1] if (x + y) % 5 != 0 else wd[2]
            cv.p(x, y, col)

    # Four Gleaming Bronze Corner Gusset Plates on Frame Corners
    for bx, by, lit in ((3, 9, True), (27, 9, False), (3, 23, True), (27, 23, False)):
        cv.rect(bx, by, bx + 1, by + 1, og[0])
        cv.p(bx, by, yl[5] if lit else og[4])
        cv.p(bx + 1, by, og[4] if lit else og[2])

    # Small hanging bronze adventurer's bell on right post bracket (x=28..30, y=14..18)
    cv.p(29, 14, kr[0])
    cv.p(30, 14, st[4])
    cv.p(29, 15, yl[5])
    cv.rect(28, 16, 30, 17, og[4])
    cv.p(28, 16, wh[6])
    cv.p(30, 17, og[1])
    cv.p(29, 18, yl[4])

    # 4) Four Colorful Pinned Parchment Quest Sheets & Wax Seals
    #    (STRICTLY abstract horizontal rule lines & seal dots — ZERO text/numerals!)

    # Sheet 1 (Upper-Left): Large Cream Parchment Main Commission Scroll (x=6..13, y=11..17)
    cv.rect(7, 12, 14, 18, dw[0])  # 1px SE drop shadow on corkboard
    cv.rect(6, 11, 13, 17, cr[5])
    cv.hline(6, 12, 11, cr[6])
    cv.vline(6, 11, 16, cr[6])
    cv.vline(13, 12, 17, cr[3])
    cv.hline(7, 13, 17, cr[4])
    # Brass pin tack at top center (9, 11)
    cv.p(9, 11, yl[5])
    cv.p(10, 11, og[2])
    # Neat unbroken horizontal abstract ink bars (zero glyphs!)
    cv.hline(7, 11, 13, wd[3])
    cv.hline(7, 10, 15, cd[2])
    # Vivid crimson wax seal + tiny ribbon at bottom-right (x=11..12, y=15..17)
    cv.rect(11, 15, 12, 16, rd[3])
    cv.p(11, 15, rd[4])
    cv.p(12, 16, rd[1])
    cv.p(11, 17, rd[2])

    # Sheet 2 (Upper-Right): Sky-Blue Airship Guild Notice (x=15..21, y=11..16)
    cv.rect(16, 12, 22, 17, dw[0])
    cv.rect(15, 11, 21, 16, cw[5])
    cv.hline(15, 20, 11, wh[6])
    cv.hline(15, 21, 16, bl[5])
    cv.vline(21, 12, 16, bl[4])
    # Brass tack
    cv.p(18, 11, yl[5])
    # Abstract horizontal header bar & rule line
    cv.hline(16, 19, 13, bl[3])
    cv.hline(16, 18, 14, bl[4])
    # Glowing cyan-teal wax guild seal (x=19..20, y=14..15)
    cv.rect(19, 14, 20, 15, tl[3])
    cv.p(19, 14, fl[6])

    # Sheet 3 (Lower-Left): Warm Golden-Straw Urgent Bounty Slip (x=7..14, y=18..22)
    cv.rect(8, 19, 15, 22, dw[0])
    cv.rect(7, 18, 14, 22, yl[4])
    cv.hline(7, 13, 18, yl[5])
    cv.vline(14, 19, 22, yl[2])
    cv.p(10, 18, og[5])  # Copper pin
    cv.hline(8, 12, 20, ea[1])
    # Deep emerald green wax seal at (12..13, 21)
    cv.p(12, 21, gr[4])
    cv.p(13, 21, gr[2])

    # Sheet 4 (Right / Lower-Right): Pale Rose-Ivory Adventurer Errand Card (x=16..25, y=17..22)
    cv.rect(17, 18, 26, 22, dw[0])
    cv.rect(16, 17, 25, 22, pk[5])
    cv.hline(16, 24, 17, wh[6])
    cv.vline(25, 18, 22, pk[3])
    cv.hline(17, 25, 22, pk[4])
    # Twin brass pins at top corners
    cv.p(17, 17, yl[5])
    cv.p(23, 17, yl[4])
    # Clean horizontal abstract rule bars
    cv.hline(17, 22, 19, pk[2])
    cv.hline(17, 20, 21, pk[2])
    # Scarlet wax seal at (22..23, 20..21)
    cv.rect(22, 20, 23, 21, rd[3])
    cv.p(22, 20, rd[5])
    cv.p(23, 21, rd[1])

    # 5) Small Shingled Blue-Slate Gabled Canopy Roof (y=0..9, x=1..30)
    #    3/4 perspective sloped slate canopy w/ central gable peak & bronze ridge crest!
    roof_spans = {
        2: (5, 26),
        3: (4, 27),
        4: (3, 28),
        5: (2, 29),
        6: (1, 30),
        7: (1, 30),
        8: (2, 29),
    }
    for y, (rx0, rx1) in roof_spans.items():
        for x in range(rx0, rx1 + 1):
            if x in (rx0, rx1):
                cv.p(x, y, rt[0])
                continue
            # NW sunlit left slope (x < 16), SE shaded right slope (x >= 16)
            sunlit = x < 16
            # Scalloped blue-slate shingle courses every 2 rows
            stagger = ((x + (y // 2) * 2) % 4 == 0)
            if y == 2:
                col = og[4] if sunlit else og[3]  # Bronze ridge apron
            elif y in (3, 4):
                if sunlit:
                    col = rt[5] if not stagger else rt[4]
                else:
                    col = rt[4] if not stagger else rt[3]
            elif y in (5, 6):
                if sunlit:
                    col = rt[4] if not stagger else tl_roof[3]
                else:
                    col = rt[3] if not stagger else rt[2]
            elif y == 7:
                # Scalloped slate eave drip edge
                if x % 3 == 0:
                    col = rt[1]
                else:
                    col = tl_roof[4] if sunlit else rt[3]
            else:
                # Warm cedar eave fascia trim bar under slate overhang (y=8)
                col = cha[5] if sunlit else cha[3]
            cv.p(x, y, col)

    # Central Raised Gable Pediment & Gleaming Bronze Winged Finial (x=11..20, y=0..6)
    # Bronze horizontal ridge beam across y=2 (x=5..26)
    cv.hline(5, 26, 2, og[0])
    cv.hline(6, 15, 2, yl[5])
    cv.hline(16, 25, 2, og[4])
    # Central bronze finial crest & glowing cyan wind-jewel at gable apex (x=14..17, y=0..4)
    cv.rect(15, 0, 16, 1, og[0])
    cv.p(15, 0, wh[6])
    cv.p(16, 0, yl[5])
    cv.hline(14, 17, 1, og[0])
    cv.p(15, 1, yl[5])
    cv.p(16, 1, og[4])
    # Triangular front gable bargeboard pediment over center of roof (y=2..7, x=11..20)
    gable_half = {2: 1, 3: 2, 4: 3, 5: 4, 6: 5}
    for gy, hw in gable_half.items():
        gx0 = 15 - hw
        gx1 = 16 + hw
        cv.p(gx0, gy, dw[0])
        cv.p(gx1, gy, dw[0])
        cv.p(gx0 + 1, gy, cha[6] if gy <= 4 else cha[5])
        cv.p(gx1 - 1, gy, cha[3])
        if hw >= 2:
            for ix in range(gx0 + 2, gx1 - 1):
                cv.p(ix, gy, cd[4] if ix <= 15 else wd[3])
    # Glowing cyan sky-guild emblem jewel set inside the gable triangle (x=15..16, y=4..5)
    cv.p(15, 4, wh[6])
    cv.p(16, 4, fl[6])
    cv.p(15, 5, fl[5])
    cv.p(16, 5, tl[3])
    # Crisp 1px eave outline along y=8 outer ends
    cv.p(1, 8, rt[0])
    cv.p(30, 8, rt[0])

    out = OUT_DIR / "si-dock-notice-board.png"
    cv.save(out)
    return out


# ==============================================================================
# 3. si-dock-pier-railing-ns.png (16x32 px = 1x2 tiles, VERTICALLY SEAMLESS y=0 <-> y=31!)
#    Vertical N-S sky-dock timber pier bollards with draped hemp mooring ropes &
#    small glowing cyan brass dock lanterns (matching si-dock-pier-railing.png!)
#    to frame east/west sky-dock pier edges cleanly!
# ==============================================================================
def build_dock_pier_railing_ns() -> Path:
    cv = Canvas(16, 32)
    ink = R["ink"]
    kr = R["kuro"]
    st = R["steel"]
    dw = R["darkwood"]
    sl = R["soil"]
    ea = R["earth"]
    cha = R["cha"]
    cd = R["cedar"]
    sw = R["straw"]
    og = R["orange"]
    yl = R["yellow"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    fl = R["foliage"]

    # Architectural layout for 16x32 N-S vertical 3/4 pier railing (period = 16px in Y):
    # - Continuous N-S 3/4 weathered oak pier sill curb beam: x=3..10, y=0..31
    #   (x=3 dark left edge, x=4..7 sunlit 3/4 top plank surface, x=8..9 eastern beveled
    #    timber side face, x=10 dark wood edge, x=11 opaque ink[0] SE ground shadow!)
    # - Two upright 10px-tall 3/4 brass-capped oak pier bollards at y=1..10 and y=17..26
    #   (x=4..9), each with proud unobstructed beveled gleaming brass crown cap at top
    #   (y=1..3 / 17..19), warm sunlit oak shaft above & below a 2px braided hemp waist
    #   collar (y=5..6 / 21..22), and forged iron base flange (y=9..10 / 25..26)!
    # - Two compact glowing cyan/brass sky-dock lanterns hanging from swan-neck wrought-iron
    #   side bracket arms at x=10..13, y=9..15 and y=25..31 (unobstructed!).
    # - Vertically seamless braided hemp mooring rope draping in a crisp N-S catenary arc
    #   along the west harbor side (x=1..3) from bollard west mooring ring (x=3, y=6) out
    #   to x=1 and back into the next bollard's west mooring ring (x=3, y=21), keeping
    #   every gleaming brass bollard crown 100% clear and upright!

    # 1) Continuous N-S 3/4 Weathered Timber Pier Sill Curb Beam (x=3..11, y=0..31)
    for y in range(32):
        is_joint = y in (15, 16)
        cv.p(3, y, dw[0])
        if is_joint:
            cv.p(4, y, ea[3] if y == 15 else cd[5])
            cv.p(5, y, sl[2] if y == 15 else ea[4])
            cv.p(6, y, sl[2] if y == 15 else ea[4])
            cv.p(7, y, sl[1] if y == 15 else ea[3])
        else:
            cv.p(4, y, cd[5] if (y % 8) not in (3, 4) else ea[5])
            cv.p(5, y, ea[4] if (y % 4) != 2 else cd[4])
            cv.p(6, y, ea[4] if (y % 6) != 1 else ea[3])
            cv.p(7, y, ea[3] if (y % 5) != 0 else sl[3])
        # Eastern vertical side face of 3/4 oak pier curb + SE contact shadow
        cv.p(8, y, sl[2] if not is_joint else sl[1])
        cv.p(9, y, sl[1])
        cv.p(10, y, dw[0])
        cv.p(11, y, ink[0])

    # Forged iron curb bolts along eastern sill face
    for by in (0, 12, 16, 28):
        cv.p(8, by, st[4])

    # 2) Two Small Glowing Cyan/Brass Sky-Dock Lanterns on Wrought-Iron Side Brackets
    #    (x=11..14, y=9..15 and y=25..31 — wholly within each 16px bay, seamless!)
    for ly0 in (9, 25):
        # Overhead wrought-iron swan-neck bracket arm bolted to curb at y=ly0..ly0+1 (x=9..12)
        cv.hline(9, 12, ly0, kr[0])
        cv.p(10, ly0, st[4])
        cv.p(9, ly0 + 1, st[3])
        # Crisp SE ground shadow cast by hanging lantern (y=ly0+6)
        sh_y = (ly0 + 6) % 32
        cv.hline(11, 14, sh_y, ink[0])

        # Subtle cyan lantern light pool cast onto adjacent oak curb (x=7..9, y=ly0+2..ly0+4)
        cv.p(8, ly0 + 2, gl[4])
        cv.p(7, ly0 + 3, gl[5])
        cv.p(8, ly0 + 3, fl[6])
        cv.p(9, ly0 + 3, gl[4])
        cv.p(8, ly0 + 4, gl[4])

        # Pointed Brass Lantern Roof & Top Ring (x=11..14, y=ly0..ly0+1)
        cv.rect(12, ly0, 13, ly0, og[0])
        cv.p(12, ly0, yl[5])
        cv.hline(11, 14, ly0 + 1, og[0])
        cv.p(12, ly0 + 1, wh[6])
        cv.p(13, ly0 + 1, og[5])

        # Faceted Luminous Cyan Aether Lantern Glass (x=11..14, y=ly0+2..ly0+4)
        cv.rect(11, ly0 + 2, 14, ly0 + 4, tl[0])
        cv.p(12, ly0 + 2, wh[6])
        cv.p(13, ly0 + 2, fl[6])
        cv.p(12, ly0 + 3, fl[6])
        cv.p(13, ly0 + 3, wh[6])
        cv.p(12, ly0 + 4, tl[5])
        cv.p(13, ly0 + 4, gl[5])

        # Brass Lantern Bottom Tray (x=11..14, y=ly0+5)
        cv.hline(11, 14, ly0 + 5, og[0])
        cv.p(12, ly0 + 5, og[5])
        cv.p(13, ly0 + 5, og[3])

    # 3) Two Upright 10px-Tall 3/4 Timber & Brass-Capped Pier Bollards (y=1..10 & 17..26, x=4..9)
    for idx, by0 in enumerate((1, 17)):
        # Southward contact shadow cast by bollard onto oak curb (y=by0+10)
        cv.hline(5, 9, by0 + 10, dw[1])
        cv.p(10, by0 + 9, ink[0])
        cv.p(10, by0 + 10, ink[0])

        # Forged iron base flange bolted onto pier sill (x=4..9, y=by0+8..by0+9)
        cv.rect(4, by0 + 8, 9, by0 + 9, kr[0])
        cv.p(5, by0 + 8, st[5])
        cv.p(6, by0 + 8, st[4])
        cv.p(7, by0 + 8, st[3])
        cv.p(8, by0 + 8, st[2])

        # Sturdy vertical warm oak bollard shaft (x=4..9, y=by0+3..by0+7)
        cv.rect(4, by0 + 3, 9, by0 + 7, dw[0])
        for y in range(by0 + 3, by0 + 8):
            cv.p(5, y, cha[6] if idx == 0 or y != by0 + 6 else ea[5])
            cv.p(6, y, cha[5])
            cv.p(7, y, ea[3] if idx == 0 else cha[4])
            cv.p(8, y, sl[2])

        # Double braided hemp waist collar at mid-shaft (x=4..9, y=by0+4..by0+5)
        # leaving clear warm oak shaft visible both above (by0+3) and below (by0+6..7)!
        cv.p(3, by0 + 4, st[5])  # West forged iron mooring ring
        cv.p(3, by0 + 5, kr[0])
        cv.p(10, by0 + 4, st[3]) # East forged iron mooring horn
        cv.p(10, by0 + 5, kr[0])
        for wx in range(5, 9):
            cv.p(wx, by0 + 4, sw[5] if wx % 2 == 1 else sw[4])
            cv.p(wx, by0 + 5, sw[4] if wx % 2 == 0 else sw[2])
        cv.p(8, by0 + 5, sw[1])

        # Proud Beveled 3/4 Gleaming Brass Bollard Crown Cap (x=4..9, y=by0..by0+2)
        cv.chamfer_box(4, by0, 9, by0 + 2, 1, og[0])
        cv.p(5, by0 + 1, wh[6])
        cv.p(6, by0 + 1, yl[5])
        cv.p(7, by0 + 1, og[5])
        cv.p(8, by0 + 1, og[3])
        cv.p(5, by0 + 2, yl[4])
        cv.p(6, by0 + 2, og[5])
        cv.p(7, by0 + 2, og[4])
        cv.p(8, by0 + 2, og[2])

    # 4) Vertically Seamless Draped Braided Hemp Mooring Rope (West Harbor Side x=1..3)
    #    Connects cleanly from Bollard #1 west mooring ring (y=6, x=3) through a
    #    graceful outward catenary curve (x=1..2 across y=9..18) into Bollard #2's
    #    west mooring ring (y=21, x=3), AND seamlessly across y=22..31 -> y=0..5!
    #      y=31 -> u=9  (rx=1)
    #      y=0  -> u=10 (rx=1) <-- 100% seamless vertical match across y=31 <-> y=0!
    rope_catenary_x = {
        0: 2,   # y=6,  y=22 (exits west mooring ring at x=3)
        1: 2,   # y=7,  y=23
        2: 2,   # y=8,  y=24
        3: 1,   # y=9,  y=25
        4: 1,   # y=10, y=26
        5: 1,   # y=11, y=27
        6: 0,   # y=12, y=28 (graceful harbor-side catenary bow apex!)
        7: 0,   # y=13, y=29 (catenary apex)
        8: 1,   # y=14, y=30
        9: 1,   # y=15, y=31 <-- SEAM TOP (rx=1)
        10: 1,  # y=16, y=0  <-- SEAM BOTTOM (rx=1)
        11: 1,  # y=17, y=1  (passes cleanly west of brass bollard cap at x=4..9!)
        12: 2,  # y=18, y=2
        13: 2,  # y=19, y=3
        14: 2,  # y=20, y=4  (curves back into next west mooring ring at y=21 / y=5!)
    }
    for y in range(32):
        u = (y - 6) % 16
        if u in rope_catenary_x:
            rx = rope_catenary_x[u]
            cv.p(rx, y, sw[0])
            cv.p(rx + 1, y, sw[5] if y % 2 == 0 else sw[4])
            cv.p(rx + 2, y, sw[3] if y % 2 == 1 else sw[2])
            if cv.get(rx + 3, y)[3] == 0:
                cv.p(rx + 3, y, sw[0])

    out = OUT_DIR / "si-dock-pier-railing-ns.png"
    cv.save(out)
    return out


# ==============================================================================
# 4. si-ruin-broken-arch.png (64x48 px = 4x3 tiles)
#    Weathered mossy white-marble ancient sky-shrine triumphal arch gate:
#    - Twin fluted marble pillars at left (x=2..17) and right (x=46..61)
#    - Gracefully cracked mossy carved arch lintel (y=0..23) inlaid w/ glowing cyan
#      wind runes, visible 3/4 roof slab, central winged keystone & inner vault soffit
#    - Center opening (x=18..45, y=24..47) is 100% TRANSPARENT so player walks through!
# ==============================================================================
def build_ruin_broken_arch() -> Path:
    cv = Canvas(64, 48)
    ink = R["ink"]
    sn = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    ms = R["moss"]
    tl = R["teal"]
    gl = R["glass"]

    # --------------------------------------------------------------------------
    # A) TWIN FLUTED MARBLE PILLARS (Left: x=2..17, Right: x=46..61, y=18..47)
    #    Strictly keep ALL pixels for y=24..47 outside x=18..45!
    # --------------------------------------------------------------------------
    for side, px0 in (("left", 2), ("right", 46)):
        # 1) Ground Contact AO Shadow (y=45..47, strictly confined outside x=18..45!)
        if side == "left":
            cv.rect(3, 45, 17, 47, ink[0])
            cv.p(2, 45, ink[0])
            cv.p(2, 46, ink[0])
        else:
            cv.rect(47, 45, 62, 47, ink[0])
            cv.rect(61, 43, 63, 46, ink[0])
            cv.p(46, 45, ink[0])
            cv.p(46, 46, ink[0])

        # 2) Stepped 3/4 Classical Celeste-Marble Plinth Base (x=px0..px0+15, y=39..45)
        cv.chamfer_box(px0, 39, px0 + 15, 45, 1, sn[0])
        # Sunlit 3/4 top plinth ledge (y=40..41)
        cv.hline(px0 + 1, px0 + 11, 40, wh[6])
        cv.hline(px0 + 12, px0 + 14, 40, cw[4])
        cv.hline(px0 + 1, px0 + 10, 41, wh[5])
        cv.hline(px0 + 11, px0 + 14, 41, cw[3])
        # Front vertical plinth dado (y=42..44)
        for y in range(42, 45):
            for dx in range(1, 15):
                if dx <= 4:
                    col = wh[5] if y < 44 else cw[4]
                elif dx <= 11:
                    col = cw[4] if y == 42 else cw[3]
                else:
                    col = sn[3] if y < 44 else sn[2]
                cv.p(px0 + dx, y, col)

        # Small recessed glowing cyan wind-rune tablet on each plinth base (dx=5..10, y=42..43)
        cv.rect(px0 + 5, 42, px0 + 10, 43, gl[2])
        cv.p(px0 + 7, 42, wh[6])
        cv.p(px0 + 8, 42, fl[6])
        cv.p(px0 + 6, 43, fl[5])
        cv.p(px0 + 9, 43, tl[4])

        # 3) Molded Torus Column Base Collar (x=px0+1..px0+14, y=37..39)
        cv.rect(px0 + 1, 37, px0 + 14, 39, sn[1])
        cv.hline(px0 + 2, px0 + 10, 37, wh[6])
        cv.hline(px0 + 11, px0 + 13, 37, cw[4])
        cv.hline(px0 + 2, px0 + 10, 38, cw[4])
        cv.hline(px0 + 11, px0 + 13, 38, sn[3])

        # 4) Fluted Cylindrical White-Marble Pillar Shaft (x=px0+2..px0+13, y=22..36)
        cv.rect(px0 + 2, 22, px0 + 13, 36, sn[1])
        # 4 sculpted vertical flutes w/ NW -> SE cylindrical lighting across 10 interior cols
        flute_profile = [
            wh[6],  # dx=3: Bright NW cylinder highlight ridge
            wh[5],  # dx=4: Flute #1 hollow (lit)
            wh[6],  # dx=5: Ridge
            cw[4],  # dx=6: Flute #2 hollow
            wh[5],  # dx=7: Center ridge
            cw[3],  # dx=8: Flute #3 hollow
            cw[4],  # dx=9: Ridge
            sn[3],  # dx=10: Flute #4 hollow (shaded)
            cw[3],  # dx=11: SE reflected rim ridge
            sn[2],  # dx=12: Deep SE cylinder core shadow
        ]
        for y in range(22, 37):
            # Cast arch capital shadow on top 2px of shaft (y=22..23)
            in_cap_shadow = y <= 23
            is_drum_seam = y in (27, 32)
            for idx_f, c_base in enumerate(flute_profile):
                dx = 3 + idx_f
                if in_cap_shadow:
                    col = sn[3] if idx_f < 5 else sn[2]
                elif is_drum_seam:
                    col = cw[3] if idx_f < 4 else sn[2]
                else:
                    col = c_base
                cv.p(px0 + dx, y, col)

        # Weathering hairline stone cracks on pillar drums
        if side == "left":
            cv.p(px0 + 8, 28, sn[2])
            cv.p(px0 + 9, 29, sn[1])
            cv.p(px0 + 9, 30, sn[2])
        else:
            # Chipped weathered notch on right pillar outer edge (x=59, y=29..31)
            cv.p(px0 + 13, 29, (0, 0, 0, 0))
            cv.p(px0 + 12, 29, sn[1])
            cv.p(px0 + 12, 30, sn[1])
            cv.p(px0 + 6, 33, sn[2])
            cv.p(px0 + 7, 34, sn[1])

        # 5) Carved Celeste-Ionic Scroll Capital (x=px0..px0+15, y=18..22)
        cv.chamfer_box(px0, 18, px0 + 15, 22, 1, sn[0])
        cv.hline(px0 + 1, px0 + 11, 19, wh[6])
        cv.hline(px0 + 12, px0 + 14, 19, cw[4])
        cv.hline(px0 + 1, px0 + 14, 20, cw[4])
        # Twin Ionic volute scroll curls at capital corners (dx=1..3 and dx=12..14, y=20..21)
        cv.rect(px0 + 1, 20, px0 + 3, 21, wh[5])
        cv.p(px0 + 2, 21, sn[3])
        cv.rect(px0 + 12, 20, px0 + 14, 21, cw[3])
        cv.p(px0 + 13, 21, sn[2])
        # Glowing cyan gem accent in capital necking
        cv.p(px0 + 7, 20, wh[6])
        cv.p(px0 + 8, 20, fl[6])

    # Fallen chipped marble rubble block at far-right outer base (x=59..63, y=42..45)
    cv.rect(59, 42, 62, 45, sn[0])
    cv.hline(60, 61, 42, wh[5])
    cv.hline(60, 61, 43, cw[3])
    cv.hline(60, 61, 44, sn[2])

    # --------------------------------------------------------------------------
    # B) CRACKED MOSSY CARVED ARCH LINTEL & 3/4 ENTABLATURE (y=0..23, x=1..62)
    # --------------------------------------------------------------------------
    # 1) Upper 3/4 Entablature Roof Slab & Cornice Block (y=2..8, x=1..62)
    #    Shows a deep 5px sunlit 3/4 top roof surface (y=3..6) with a weathered
    #    ancient fracture cleft around x=41..47!
    cv.chamfer_box(1, 2, 62, 8, 1, sn[0])
    for y in range(3, 7):
        for x in range(2, 62):
            if x <= 40:
                col = wh[6] if (y == 3 or x < 18) else wh[5]
            elif x <= 47:
                # Fractured recessed limestone roof break!
                col = cn[4] if y <= 4 else sn[3]
            else:
                col = wh[5] if y == 3 else cw[4]
            # Ashlar stone slab joint lines across 3/4 roof plane
            if x in (13, 23, 52):
                col = cw[3] if y < 6 else sn[3]
            cv.p(x, y, col)

    # Carve out actual sky notch at fractured upper-right roof gap (x=42..46, y=2..3)
    cv.clear_rect(42, 2, 46, 3)
    cv.p(41, 3, sn[1])
    cv.p(47, 3, sn[1])
    cv.hline(42, 46, 4, sn[1])
    cv.p(43, 5, cn[3])
    cv.p(45, 5, sn[2])

    # Projecting 3/4 Classical Cornice Molding Lip (y=7..8)
    for x in range(2, 62):
        if 42 <= x <= 45:
            cv.p(x, 7, sn[3])
            cv.p(x, 8, sn[1])
        else:
            cv.p(x, 7, wh[6] if x < 41 else cw[5])
            cv.p(x, 8, sn[3] if x < 48 else sn[2])

    # Central Stepped Attic Crest Plinth on Top of Arch Center (x=22..39, y=0..4)
    cv.chamfer_box(22, 0, 39, 4, 1, sn[0])
    cv.hline(23, 35, 1, wh[6])
    cv.hline(36, 38, 1, cw[4])
    cv.hline(23, 35, 2, wh[5])
    cv.hline(36, 38, 2, cw[3])
    cv.hline(23, 38, 3, cw[4])
    # Sculpted cyan wind-crest medallion in attic crown (x=29..32, y=2..3)
    cv.rect(29, 2, 32, 3, gl[2])
    cv.p(30, 2, wh[6])
    cv.p(31, 2, fl[6])
    cv.p(30, 3, fl[5])
    cv.p(31, 3, tl[4])

    # 2) Carved Frieze & Arch Spandrel Body (y=9..18, x=2..61)
    cv.rect(2, 9, 61, 18, sn[0])
    for y in range(9, 18):
        for x in range(3, 61):
            if y == 9:
                col = sn[2]  # Crisp cornice overhang shadow
            elif x <= 16:
                col = wh[5] if x <= 10 else cw[4]
            elif x >= 47:
                col = cw[4] if x <= 53 else (cw[3] if x <= 57 else sn[3])
            else:
                col = cw[5] if x <= 34 else cw[4]
            cv.p(x, y, col)

    # Recessed Dark-Azure Frieze Channel Inlaid w/ Glowing Cyan Wind Runes (y=10..14, x=5..58)
    # (STRICTLY geometric wind-diamonds & winged spirals — ZERO letters/numerals!)
    cv.rect(5, 10, 58, 14, sn[2])
    cv.hline(6, 58, 14, wh[5])
    cv.rect(6, 11, 57, 13, gl[1])

    # Left pillar frieze wind-diamond rune (x=8..13, y=11..13)
    for rx, ry, rc in (
        (10, 11, tl[5]), (11, 11, fl[6]),
        (8, 12, fl[5]), (9, 12, wh[6]), (10, 12, wh[6]), (11, 12, fl[6]), (12, 12, tl[5]), (13, 12, gl[5]),
        (10, 13, tl[4]), (11, 13, tl[5]),
    ):
        cv.p(rx, ry, rc)

    # Central-left sweeping wind-wing rune motif (x=17..26, y=11..13)
    for rx, ry, rc in (
        (18, 11, fl[5]), (19, 11, wh[6]), (20, 11, fl[6]), (24, 11, tl[5]), (25, 11, fl[6]),
        (17, 12, tl[4]), (20, 12, fl[6]), (21, 12, wh[6]), (22, 12, fl[5]), (23, 12, tl[4]), (26, 12, wh[6]),
        (18, 13, gl[5]), (22, 13, tl[5]), (23, 13, fl[6]), (24, 13, tl[4]),
    ):
        cv.p(rx, ry, rc)

    # Central-right sweeping wind-wing rune motif (x=37..46, y=11..13)
    for rx, ry, rc in (
        (38, 11, fl[6]), (39, 11, tl[5]), (43, 11, fl[6]), (44, 11, wh[6]), (45, 11, fl[5]),
        (37, 12, wh[6]), (40, 12, tl[4]), (41, 12, fl[5]), (42, 12, wh[6]), (43, 12, fl[6]), (46, 12, tl[4]),
        (39, 13, tl[4]), (40, 13, fl[6]), (41, 13, tl[5]), (45, 13, gl[5]),
    ):
        cv.p(rx, ry, rc)

    # Right pillar frieze wind-diamond rune (x=50..55, y=11..13)
    for rx, ry, rc in (
        (52, 11, tl[5]), (53, 11, fl[6]),
        (50, 12, gl[5]), (51, 12, tl[5]), (52, 12, fl[6]), (53, 12, wh[6]), (54, 12, fl[5]), (55, 12, tl[4]),
        (52, 13, tl[4]), (53, 13, tl[5]),
    ):
        cv.p(rx, ry, rc)

    # 3) Curved Vaulted Arch Span & 3/4 Inner Barrel-Vault Soffit (x=18..45, y=15..23)
    #    Fills masonry spandrels solidly down to arch_ceil_y so there is zero gap
    #    above the radial marble voussoir ring, then carves the open sky vault below!
    cx_arch = 31.5
    for x in range(18, 46):
        dx_norm = (x - cx_arch) / 14.5  # -1.0 .. +1.0
        # Arch intrados ceiling height: y=17 at apex (dx=0), curving down to y=23 at pillars
        arch_ceil_y = int(round(17.0 + 6.5 * (dx_norm * dx_norm)))
        arch_ceil_y = max(17, min(23, arch_ceil_y))

        # Fill solid marble spandrel masonry between frieze bottom (y=18) and arch ring top
        ring_top_y = max(15, arch_ceil_y - 3)
        for y in range(18, ring_top_y):
            cv.p(x, y, cw[5] if x < 32 else cw[4])

        # Clear sky opening below the arch curve (inside y=18..23)
        for y in range(arch_ceil_y + 1, 24):
            cv.clear(x, y)

        # Carved marble voussoir ring & 3/4 inner vault underside soffit
        # Left side of inner arch shows 2px of shaded 3/4 barrel-vault thickness!
        soffit_thick = 2 if x < 31 else 1
        for y in range(ring_top_y, arch_ceil_y + 1):
            if y == arch_ceil_y:
                cv.p(x, y, sn[0])
            elif y >= arch_ceil_y - soffit_thick:
                # 3/4 inner arch vault soffit plane (shaded cool stone underside)
                cv.p(x, y, sn[2] if x < 31 else sn[1])
            else:
                # Front radial marble voussoir arch ring + mortar joints every 4px
                if (x - 18) % 4 == 0:
                    cv.p(x, y, sn[3])
                else:
                    cv.p(x, y, wh[6] if x < 32 else cw[4])

    # Prominent Sculpted Central Arch Keystone w/ Glowing Cyan Aether Jewel (x=28..35, y=10..17)
    cv.chamfer_box(28, 10, 35, 17, 1, sn[0])
    for y in range(11, 17):
        for x in range(29, 35):
            cv.p(x, y, wh[6] if x <= 31 else cw[4])
    cv.rect(30, 12, 33, 15, gl[2])
    cv.p(31, 12, tl[5])
    cv.p(32, 12, tl[5])
    cv.p(31, 13, wh[6])
    cv.p(32, 13, fl[6])
    cv.p(31, 14, fl[6])
    cv.p(32, 14, wh[6])
    cv.p(31, 15, tl[4])
    cv.p(32, 15, gl[5])

    # Dramatic Ancient Structural Fracture Crack Running Down Right Lintel (x=41..44, y=4..18)
    crack_path = [
        (43, 5), (43, 6), (42, 7), (42, 8), (41, 9), (41, 10),
        (42, 11), (42, 12), (41, 13), (41, 14), (40, 15), (40, 16), (39, 17),
    ]
    for kx, ky in crack_path:
        cv.p(kx, ky, sn[0])
        if kx + 1 < 62:
            cv.p(kx + 1, ky, wh[5] if ky < 10 else cw[5])  # Sunlit fractured edge catchlight

    # Secondary hairline crack on left spandrel (x=20..22, y=7..11)
    for kx, ky in ((21, 7), (21, 8), (22, 9), (22, 10)):
        cv.p(kx, ky, sn[2])

    # --------------------------------------------------------------------------
    # C) LUSH CREEPING GREEN RUIN MOSS & HANGING VINES (Strictly outside x=18..45, y=24..47!)
    # --------------------------------------------------------------------------
    # 1) Upper-left cornice & spandrel moss blanket (x=3..14, y=3..11)
    moss_clusters = [
        # Left roof & cornice moss
        (5, 3, gr[4]), (6, 3, gr[5]), (7, 3, gr[4]), (8, 4, fl[4]),
        (4, 4, gr[3]), (5, 4, gr[4]), (6, 4, fl[4]), (7, 4, gr[3]),
        (5, 7, gr[4]), (6, 7, gr[3]), (6, 8, fl[3]), (7, 8, gr[2]), (6, 9, md[3]),
        # Fractured right roof cleft moss & cascading lintel ivy (x=40..54, y=4..22)
        (40, 4, gr[4]), (41, 4, gr[5]), (42, 4, gr[4]), (46, 4, gr[4]), (47, 4, gr[5]), (48, 4, gr[3]),
        (41, 5, gr[3]), (42, 5, fl[4]), (44, 5, gr[3]), (47, 5, fl[4]), (48, 5, gr[4]), (49, 5, md[4]),
        (42, 6, gr[2]), (47, 6, gr[3]), (48, 6, fl[3]), (50, 6, gr[3]),
        (48, 7, gr[4]), (49, 7, gr[3]), (49, 8, fl[3]), (50, 8, gr[2]),
        (49, 9, gr[3]), (50, 9, fl[3]), (50, 10, gr[2]),
        # Right capital & pillar hanging vine (x=54..60, y=18..33)
        (55, 18, gr[4]), (56, 18, gr[5]), (57, 19, gr[4]), (58, 19, gr[3]),
        (56, 19, fl[4]), (57, 20, fl[3]), (58, 20, gr[4]), (58, 21, gr[3]),
        (57, 22, gr[4]), (58, 22, fl[3]), (58, 23, gr[3]), (57, 24, gr[4]),
        (57, 25, fl[3]), (58, 26, gr[3]), (58, 27, gr[2]), (57, 28, md[4]),
        (57, 29, gr[3]), (57, 30, fl[3]),
        # Left pillar lower vine & plinth moss tuft (x=3..9, y=35..43)
        (4, 36, md[4]), (5, 37, gr[4]), (6, 37, gr[3]), (5, 38, fl[3]),
        (3, 40, gr[4]), (4, 40, gr[5]), (5, 40, gr[4]),
        (3, 41, gr[3]), (4, 41, fl[4]), (5, 41, gr[3]), (6, 41, ms[3]),
        (3, 42, fl[3]), (4, 42, gr[2]),
        # Right plinth & fallen rubble moss tuft (x=57..61, y=40..43)
        (58, 40, gr[4]), (59, 41, gr[5]), (60, 41, gr[4]),
        (59, 42, gr[3]), (60, 42, fl[4]), (61, 42, gr[3]),
    ]
    for mx, my, mc in moss_clusters:
        cv.p(mx, my, mc)

    # Short hanging vine tendrils inside y=17..22 under arch lintel (strictly y <= 23!)
    for vx, vy, vc in (
        (23, 19, gr[3]), (23, 20, gr[4]), (23, 21, fl[3]),
        (41, 18, gr[3]), (41, 19, gr[4]), (41, 20, fl[3]), (41, 21, gr[2]),
    ):
        cv.p(vx, vy, vc)

    # HARD INVARIANT ENFORCEMENT: Center walkable opening (x=18..45, y=24..47) MUST be 100% transparent!
    cv.clear_rect(18, 24, 45, 47)
    for ty in range(24, 48):
        for tx in range(18, 46):
            assert cv.get(tx, ty)[3] == 0, f"Arch opening violation at ({tx}, {ty})"

    out = OUT_DIR / "si-ruin-broken-arch.png"
    cv.save(out)
    return out


# ==============================================================================
# 4x Visual QA Preview Sheet Generator (sheet_b4_4x.png)
# ==============================================================================
def build_preview_sheet_4x(paths: list[Path]) -> Path:
    """Render a crisp 4x nearest-neighbor visual QA sheet showing all 4 pieces,
    plus:
      - a 3x-tiled horizontal strip of si-sky-bridge-ew.png (proving x=0 <-> x=31 seamlessness)
      - a 3x-tiled vertical strip of si-dock-pier-railing-ns.png (proving y=0 <-> y=31 seamlessness)
    """
    scale = 4
    pad = 24
    imgs = {p.name: Image.open(p).convert("RGBA") for p in paths}

    # Layout:
    # Left/Main Area:
    #   Row 1: si-sky-bridge-ew (32x32), si-dock-notice-board (32x32), si-ruin-broken-arch (64x48)
    #   Row 2: si-sky-bridge-ew 3x horizontal seamless strip (96x32)
    # Right Column:
    #   si-dock-pier-railing-ns single (16x32) + 3x vertical seamless strip (16x96)
    row1_y = pad
    row2_y = pad + 48 * scale + pad + 8

    left_w = (32 + 32 + 64) * scale + pad * 2 + 24
    right_x = pad + left_w + pad + 12
    sheet_w = right_x + (16 + 16) * scale + pad * 2 + 12
    sheet_h = max(row2_y + 32 * scale + pad, pad + 96 * scale + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (19, 29, 43, 255))
    px_access = sheet.load()

    def draw_card(im: Image.Image, ox: int, oy: int, bg_kind: str) -> None:
        sw_px, sh_px = im.width * scale, im.height * scale
        for fy in range(oy - 4, oy + sh_px + 4):
            for fx in range(ox - 4, ox + sw_px + 4):
                if 0 <= fx < sheet_w and 0 <= fy < sheet_h:
                    px_access[fx, fy] = (64, 76, 90, 255)
        for fy in range(sh_px):
            for fx in range(sw_px):
                tx = (fx // (8 * scale)) % 2
                ty = (fy // (8 * scale)) % 2
                if bg_kind == "marble":
                    c_a = (92, 106, 122, 255)
                    c_b = (108, 122, 138, 255)
                elif bg_kind == "sky":
                    c_a = (38, 66, 96, 255)
                    c_b = (48, 80, 112, 255)
                else:
                    c_a = (96, 68, 56, 255)
                    c_b = (112, 82, 66, 255)
                c = c_a if (tx + ty) % 2 == 0 else c_b
                if fx % (16 * scale) == 0 or fy % (16 * scale) == 0:
                    c = (max(0, c[0] - 10), max(0, c[1] - 10), max(0, c[2] - 10), 255)
                px_access[ox + fx, oy + fy] = c
        up = im.resize((sw_px, sh_px), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (ox, oy))

    # Row 1: Single pieces
    x_cursor = pad
    for name, bg in (
        ("si-sky-bridge-ew.png", "sky"),
        ("si-dock-notice-board.png", "dock"),
        ("si-ruin-broken-arch.png", "marble"),
    ):
        im = imgs[name]
        oy = row1_y + (48 - im.height) * scale // 2
        draw_card(im, x_cursor, oy, bg)
        x_cursor += im.width * scale + pad + 8

    # Row 2: 3x horizontal tiled bridge strip (96x32)
    bridge = imgs["si-sky-bridge-ew.png"]
    bridge_3x = Image.new("RGBA", (bridge.width * 3, bridge.height))
    for i in range(3):
        bridge_3x.paste(bridge, (i * bridge.width, 0))
    draw_card(bridge_3x, pad, row2_y, "sky")

    # Right Column: Vertical Pier Railing single (16x32) + 3x vertical strip (16x96)
    vrail = imgs["si-dock-pier-railing-ns.png"]
    draw_card(vrail, right_x, pad + (96 - 32) * scale // 2, "dock")

    vrail_3x = Image.new("RGBA", (vrail.width, vrail.height * 3))
    for i in range(3):
        vrail_3x.paste(vrail, (0, i * vrail.height))
    draw_card(vrail_3x, right_x + vrail.width * scale + pad, pad, "dock")

    SHEET_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(SHEET_PATH)
    return SHEET_PATH


def main() -> None:
    allowed = load_palette(PALETTE_PATH)
    builders = [
        build_sky_bridge_ew,
        build_dock_notice_board,
        build_dock_pier_railing_ns,
        build_ruin_broken_arch,
    ]
    paths: list[Path] = []
    all_ok = True
    for fn in builders:
        path = fn()
        paths.append(path)
        rep = verify_sprite(path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{status} | {path.name} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels} | colors={rep.unique_colors} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} | "
            f"sha256={rep.pixel_sha256[:16]}"
        )
        if not rep.ok:
            all_ok = False

    sheet_out = build_preview_sheet_4x(paths)
    print(f"SHEET | {sheet_out} | 4x nearest-neighbor visual QA sheet generated")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
