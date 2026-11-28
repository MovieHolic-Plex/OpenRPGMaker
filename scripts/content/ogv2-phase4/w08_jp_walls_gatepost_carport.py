#!/usr/bin/env python3
"""OGv2 Phase 4 W08 — Japanese residential walls, gatepost, carport, bike port & park ride.

Generates 6 locked-palette 3/4 top-down pixel-art sprites in pure 1-pass discipline:
1. jp-ogv2-block-wall-sukashi.png (32x32, horizontally tileable)
2. jp-ogv2-block-wall-fence.png   (32x32, horizontally tileable)
3. jp-ogv2-monchu-gatepost.png    (32x32)
4. jp-ogv2-carport-single.png     (48x48)
5. jp-ogv2-bicycle-roof-port.png  (48x32)
6. jp-ogv2-park-animal-spring.png (32x32)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = [c for row in self.px for c in row]
        im.putdata(flat)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. jp-ogv2-block-wall-sukashi.png (32x32, horizontally tileable x=0..31)
# ---------------------------------------------------------------------------
def build_block_wall_sukashi(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(32, 32)
    con = R["concrete"]
    pav = R["pavement"]
    mos = R["moss"]
    stn = R["stone"]

    # 3/4 Top Coping (y=9..12, 4px deep) - horizontally seamless x=0..31
    for x in range(32):
        joint = (x % 8) == 7
        c.set(x, 9, pav[0] if joint else con[0])
        if joint:
            c.set(x, 10, con[3])
            c.set(x, 11, con[2])
        else:
            # Sunlit top surface with subtle aggregate speckle
            top_hi = con[6] if (x % 8 in (1, 2, 4)) else con[5]
            top_mid = pav[5] if ((x * 5) % 7 == 0) else con[4]
            c.set(x, 10, top_hi)
            c.set(x, 11, top_mid)
        c.set(x, 12, con[1] if joint else con[2])

    # Helper to paint a solid CMU course with weathered concrete grain
    def paint_course(y0: int, y1: int, mortar_y: int, joints: set[int], damp: int = 0) -> None:
        for y in range(y0, y1 + 1):
            for x in range(32):
                if x in joints:
                    c.set(x, y, con[1] if damp == 0 else pav[1])
                else:
                    # Subtle top-left bevel inside each block
                    prev_j = ((x - 1) % 32) in joints
                    next_j = ((x + 1) % 32) in joints
                    base_idx = max(1, 3 - damp)
                    col = con[base_idx]
                    if y == y0 and not next_j:
                        col = con[min(5, base_idx + 1)]
                    elif next_j:
                        col = con[max(1, base_idx - 1)]
                    elif prev_j and y == y0:
                        col = con[min(5, base_idx + 1)]
                    elif (x * 3 + y * 7) % 11 == 0:
                        col = pav[max(1, base_idx)]
                    elif (x * 5 + y * 3) % 13 == 0:
                        col = stn[min(5, base_idx + 1)]
                    c.set(x, y, col)
        for x in range(32):
            c.set(x, mortar_y, pav[1] if (x in joints or damp > 0) else con[1])

    joints_even = {7, 15, 23, 31}
    joints_odd = {3, 11, 19, 27}

    # Course 1 (top solid course, shaded directly under coping overhang at y=13)
    paint_course(13, 14, 15, joints_even, damp=0)
    for x in range(32):
        if x not in joints_even:
            c.set(x, 13, con[2] if (x % 4 != 1) else pav[2])

    # Course 2 (y=16..20, mortar y=21): 2 Sukashi perforated breeze blocks + solid spacers
    # Joints at x=2, 12, 18, 28 -> solid blocks at x=13..17 (5px) and x=29..31,0..1 (5px seamless!)
    sukashi_joints = {2, 12, 18, 28}
    paint_course(16, 20, 21, sukashi_joints, damp=0)

    # Sukashi 1 (x=3..11, y=16..20): Classic Diamond cutout (ひし形透かし) with alpha=0 interior
    # Outer frame at y=16 and y=20; 3/4 inner reveal on left/top, sunlit sill at bottom
    c.hline(4, 10, 16, con[3])
    c.set(7, 16, con[2])
    # Row y=17
    c.set(4, 17, con[4])
    c.set(5, 17, con[1])  # 3/4 inner left thickness
    for x in (6, 7, 8):
        c.set(x, 17, CLEAR)
    c.set(9, 17, con[0])  # inner right shadow
    c.set(10, 17, con[2])
    # Row y=18 (widest part of diamond: 5px transparent!)
    c.set(3, 18, con[3])
    c.set(4, 18, con[1])  # 3/4 inner left thickness
    for x in (5, 6, 7, 8, 9):
        c.set(x, 18, CLEAR)
    c.set(10, 18, con[0])
    c.set(11, 18, con[2])
    # Row y=19
    c.set(4, 19, con[3])
    c.set(5, 19, con[4])  # sunlit lower bevel
    for x in (6, 7, 8):
        c.set(x, 19, CLEAR)
    c.set(9, 19, con[4])
    c.set(10, 19, con[2])
    # Row y=20 (sunlit bottom sill)
    c.hline(5, 9, 20, con[5])

    # Sukashi 2 (x=19..27, y=16..20): Classic Seigaiha / Miyama wave-arch cutout (青海波透かし)
    c.hline(20, 26, 16, con[3])
    # Row y=17: arched upper opening (5px alpha=0)
    c.set(19, 17, con[4])
    c.set(20, 17, con[1])  # 3/4 inner depth
    for x in (21, 22, 23, 24, 25):
        c.set(x, 17, CLEAR)
    c.set(26, 17, con[0])
    c.set(27, 17, con[2])
    # Row y=18: central wave peak rising at x=23 with twin alpha=0 side arches
    c.set(19, 18, con[3])
    for x in (20, 21, 22):
        c.set(x, 18, CLEAR)
    c.set(23, 18, con[4])  # wave crest highlight
    for x in (24, 25, 26):
        c.set(x, 18, CLEAR)
    c.set(27, 18, con[2])
    # Row y=19: wider wave arch base at x=22..24 with alpha=0 outer scallops
    c.set(19, 19, con[3])
    c.set(20, 19, CLEAR)
    c.set(21, 19, CLEAR)
    c.set(22, 19, con[4])
    c.set(23, 19, con[2])
    c.set(24, 19, con[3])
    c.set(25, 19, CLEAR)
    c.set(26, 19, CLEAR)
    c.set(27, 19, con[2])
    # Row y=20: sunlit bottom sill
    c.hline(20, 26, 20, con[5])

    # Courses 3, 4, 5, 6 (solid lower CMU courses y=22..30 + grounded base y=31)
    paint_course(22, 23, 24, joints_even, damp=0)
    paint_course(25, 26, 27, joints_odd, damp=0)
    paint_course(28, 29, 30, joints_even, damp=1)

    # Subtle vertical rain-drip weathering beneath sukashi openings
    for wx in (6, 8, 21, 25):
        c.set(wx, 22, pav[2])
        c.set(wx, 23, pav[3])

    # Course 6 lower edge & grounded base contact shadow + weathered moss flecks
    for x in range(32):
        c.set(x, 30, pav[1] if x in joints_odd else pav[2])
        c.set(x, 31, pav[0])

    # Moss clusters creeping along base & lower mortar crevices (seamless across x=0..31)
    moss_pts = [
        (0, 30, 2), (1, 30, 3), (1, 29, 2), (2, 30, 1),
        (6, 30, 2), (7, 30, 3), (7, 29, 4), (8, 30, 2), (8, 28, 2),
        (13, 30, 1), (14, 30, 3), (15, 30, 4), (15, 29, 3), (16, 30, 2),
        (22, 30, 2), (23, 30, 3), (23, 29, 2), (24, 30, 4), (25, 30, 1),
        (29, 30, 2), (30, 30, 3), (31, 30, 3), (31, 29, 2),
    ]
    for mx, my, mi in moss_pts:
        c.set(mx, my, mos[mi])
    for mx in (0, 1, 7, 14, 15, 23, 24, 30, 31):
        c.set(mx, 31, mos[0])

    return c


# ---------------------------------------------------------------------------
# 2. jp-ogv2-block-wall-fence.png (32x32, horizontally tileable x=0..31)
# ---------------------------------------------------------------------------
def build_block_wall_fence(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(32, 32)
    con = R["concrete"]
    pav = R["pavement"]
    kur = R["kuro"]
    ibu = R["ibushi"]
    cha = R["cha"]
    wd = R["wood"]

    # Post positions spaced every 16px for seamless tiling: x=7..8 and x=23..24
    posts = {7, 8, 23, 24}
    post_left = {7, 23}

    # 3/4 Top Aluminum Fence Rail (y=5..7)
    for x in range(32):
        c.set(x, 5, kur[0])
        if x in posts:
            c.set(x, 6, ibu[6] if x in post_left else ibu[5])
            c.set(x, 7, kur[2])
        else:
            c.set(x, 6, ibu[5] if (x % 8 in (2, 3)) else ibu[4])
            c.set(x, 7, wd[1] if (x % 4 == 0) else kur[2])

    # Horizontal Louvered Privacy Fence Slats (y=8..17): dark bronze / charcoal anodized aluminum
    # 4 louver slats (y=8..9, 10..11, 12..13, 14..15) + bottom frame rail (y=16..17)
    for slat_idx, y_top in enumerate((8, 10, 12, 14)):
        y_bot = y_top + 1
        for x in range(32):
            if x in posts:
                # Vertical support stiles visible as crisp structural seams
                c.set(x, y_top, ibu[3] if x in post_left else kur[2])
                c.set(x, y_bot, kur[1] if x in post_left else kur[0])
            else:
                # Warm dark-bronze / charcoal louver upper bevel + deep louver shadow gap
                spec = ((x + slat_idx * 3) % 16) in (2, 3, 4)
                warm = ((x + slat_idx * 5) % 9) == 0
                if spec:
                    c.set(x, y_top, ibu[4])
                elif warm:
                    c.set(x, y_top, cha[2])
                else:
                    c.set(x, y_top, kur[3])
                c.set(x, y_bot, wd[1] if spec else kur[1])

    # Bottom fence rail (y=16..17)
    for x in range(32):
        if x in posts:
            c.set(x, 16, ibu[4] if x in post_left else kur[2])
            c.set(x, 17, kur[1])
        else:
            c.set(x, 16, ibu[3] if (x % 4 != 0) else cha[2])
            c.set(x, 17, kur[0])

    # Authentic Japanese under-fence drainage/wind gap (y=18): alpha=0 except at the 2 posts!
    for px in (7, 23):
        c.set(px, 18, ibu[3])
        c.set(px + 1, 18, kur[1])

    # 3/4 Concrete Block Coping Top (y=19..21)
    for x in range(32):
        joint = (x % 8) == 0
        c.set(x, 19, pav[1] if joint else con[1])
        c.set(x, 20, con[3] if joint else (con[6] if (x % 8 in (2, 3)) else con[5]))
        c.set(x, 21, con[2] if joint else con[3])

    # Post base anchor collars embedded into coping top (x=6..9 and x=22..25)
    for px in (7, 23):
        c.set(px - 1, 20, con[3])
        c.set(px, 19, kur[2])
        c.set(px + 1, 19, kur[0])
        c.set(px, 20, ibu[3])
        c.set(px + 1, 20, kur[1])
        c.set(px + 2, 20, pav[2])

    # 3 Modern Architectural Ribbed Concrete Block Courses (y=22..30) + Ground Shadow (y=31)
    courses = [
        (22, 23, 24, {3, 11, 19, 27}),
        (25, 26, 27, {7, 15, 23, 31}),
        (28, 30, -1, {3, 11, 19, 27}),
    ]
    for idx, (y0, y1, my, joints) in enumerate(courses):
        for y in range(y0, y1 + 1):
            for x in range(32):
                if x in joints:
                    c.set(x, y, con[1] if idx < 2 else pav[1])
                else:
                    # Architectural split-rib vertical micro-fluting every 2px
                    rib_hi = (x % 2) == 0
                    if y == y0 and idx == 0:
                        col = con[4] if rib_hi else con[3]
                    elif y == 30:
                        col = pav[3] if rib_hi else pav[2]
                    else:
                        col = con[4] if (rib_hi and y == y0) else (con[3] if rib_hi else pav[3])
                    c.set(x, y, col)
        if my != -1:
            for x in range(32):
                c.set(x, my, con[1] if x not in joints else pav[1])

    c.hline(0, 31, 31, pav[0])
    return c


# ---------------------------------------------------------------------------
# 3. jp-ogv2-monchu-gatepost.png (32x32)
# ---------------------------------------------------------------------------
def build_monchu_gatepost(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(32, 32)
    kur = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    fwd = R["floorwood"]
    whi = R["white"]
    yel = R["yellow"]
    crm = R["cream"]
    red = R["red"]
    gls = R["glass"]
    grn = R["green"]
    fol = R["foliage"]
    pnk = R["pink"]
    brk = R["brick"]
    soi = R["soil"]
    pav = R["pavement"]
    con = R["concrete"]
    asp = R["asphalt"]

    # Ground threshold stone pad & cast contact shadow (y=26..30, x=4..29)
    c.hline(5, 26, 27, con[3])
    c.hline(4, 27, 28, con[4])
    c.hline(4, 28, 29, pav[2])
    c.hline(5, 29, 30, asp[0])
    # Stone joints & sunlit front edge on threshold pad
    for sx in (6, 7, 8, 12, 13, 14):
        c.set(sx, 28, con[5])
    c.set(11, 28, con[2])
    c.set(19, 28, con[2])
    # Cast shadow to bottom-right
    c.hline(18, 29, 29, pav[0])
    c.hline(8, 28, 30, asp[0])

    # Main Functional Gatepost (機能門柱, x=6..19, y=3..28)
    # 3/4 Top Cap (y=3..5)
    c.hline(6, 19, 3, kur[0])
    c.hline(6, 19, 4, stl[5])
    c.hline(8, 17, 4, ced[5])
    c.set(6, 4, stl[5])
    c.set(7, 4, stl[6])
    c.set(18, 4, stl[4])
    c.set(19, 4, stl[3])
    c.hline(6, 19, 5, kur[2])
    c.hline(8, 17, 5, ced[4])

    # Slim Aluminum Side Stiles (left x=6..7, right x=18..19) + Wood-Grain Center Panel (x=8..17)
    for y in range(6, 29):
        # Left dark-aluminum stile
        c.set(6, y, kur[1] if y > 24 else kur[2])
        c.set(7, y, stl[3] if y < 18 else stl[2])
        # Right dark-aluminum stile (3/4 right edge)
        c.set(18, y, kur[2])
        c.set(19, y, kur[0])
        # Cedar / walnut vertical wood-grain planks (x=8..17)
        for x in range(8, 18):
            plank_seam = x in (11, 14)
            if plank_seam:
                col = fwd[1] if (y % 5 != 0) else ced[1]
            else:
                grain = (x * 3 + y) % 7
                if grain in (0, 1):
                    col = ced[4] if y < 16 else ced[3]
                elif grain in (2, 3):
                    col = fwd[3] if y < 20 else fwd[2]
                else:
                    col = ced[3] if y < 18 else ced[2]
            c.set(x, y, col)

    # Post base anchors at y=28..29
    c.set(6, 29, kur[0])
    c.set(7, 29, kur[1])
    c.set(18, 29, kur[1])
    c.set(19, 29, kur[0])

    # Overhanging LED Porch Light Bar (LED表札灯, x=8..17, y=6..7)
    c.hline(8, 17, 6, stl[4])
    c.set(8, 6, stl[5])
    c.set(17, 6, kur[2])
    c.hline(9, 16, 7, yel[5])
    c.set(8, 7, crm[5])
    c.set(17, 7, yel[3])
    # Warm light wash on wood row y=8
    for x in range(9, 17):
        c.set(x, 8, ced[5])

    # White Stone Nameplate (表札, x=9..16, y=9..11) - zero Latin letters!
    c.rect(9, 9, 16, 11, whi[6])
    c.hline(9, 16, 11, whi[4])
    c.vline(16, 9, 11, whi[3])
    c.hline(10, 16, 12, fwd[0])  # crisp drop shadow on wood
    # Abstract pixel kanji-dot marks (non-alphabetic)
    c.set(11, 10, kur[2])
    c.set(13, 10, kur[1])
    c.set(14, 10, kur[2])

    # Intercom Camera Unit (インターホン, x=9..12, y=14..19)
    c.rect(9, 14, 12, 19, kur[1])
    c.hline(9, 11, 14, stl[3])
    c.vline(9, 14, 18, kur[3])
    # Camera lens glint
    c.set(10, 15, gls[5])
    c.set(11, 15, gls[2])
    # Speaker grille & call button with green status dot
    c.set(10, 17, stl[4])
    c.set(11, 17, grn[4])
    c.hline(10, 11, 18, kur[2])

    # Red & Brushed-Silver Mailbox (郵便ポスト, x=13..20, y=13..21, projecting right in 3/4)
    # 3/4 Brushed-silver stainless top mail-slot lid (y=13..15)
    c.hline(13, 20, 13, kur[1])
    c.hline(13, 19, 14, stl[6])
    c.set(20, 14, stl[3])
    c.hline(13, 19, 15, stl[4])
    c.set(20, 15, stl[2])
    # Mail slot shadow line
    c.hline(14, 18, 15, kur[1])
    # Glossy Post-Red Front & 3/4 Side Body (y=16..21, x=13..20)
    for y in range(16, 22):
        for x in range(13, 21):
            if y == 21 or x == 20:
                col = red[0] if (x == 20 and y == 21) else red[1]
            elif x == 13 and y < 20:
                col = red[4] if y > 16 else red[5]
            elif y == 16:
                col = red[4]
            else:
                col = red[3] if x < 18 else red[2]
            c.set(x, y, col)
    # Silver dial lock on mailbox front
    c.set(18, 18, stl[6])
    c.set(18, 19, stl[3])
    # Mailbox cast shadow onto gatepost below
    c.hline(13, 18, 22, fwd[0])

    # Ceramic Flower Pot & Seasonal Blooms beside Gatepost (x=21..28, y=18..28)
    # Lush rounded green bush (y=18..23, x=21..28)
    bush = [
        (23, 18, 4), (24, 18, 5), (25, 18, 3),
        (22, 19, 5), (23, 19, 6), (24, 19, 4), (25, 19, 5), (26, 19, 3), (27, 19, 2),
        (21, 20, 4), (22, 20, 5), (23, 20, 4), (24, 20, 3), (25, 20, 4), (26, 20, 2), (27, 20, 1),
        (21, 21, 3), (22, 21, 4), (23, 21, 5), (24, 21, 3), (25, 21, 2), (26, 21, 3), (27, 21, 1), (28, 21, 0),
        (21, 22, 2), (22, 22, 3), (23, 22, 2), (24, 22, 3), (25, 22, 2), (26, 22, 1), (27, 22, 0),
        (22, 23, 1), (23, 23, 2), (24, 23, 1), (25, 23, 1), (26, 23, 0),
    ]
    for bx, by, bi in bush:
        c.set(bx, by, fol[bi])
    # Cheerful pink, cream & yellow blossoms
    c.set(23, 19, pnk[5])
    c.set(22, 20, pnk[4])
    c.set(25, 20, yel[4])
    c.set(26, 20, yel[5])
    c.set(23, 21, whi[6])
    c.set(25, 22, pnk[4])

    # 3/4 Glazed Terracotta Ceramic Pot (y=23..28, x=21..27)
    # Elliptical rim + visible dark potting soil at y=23..24
    c.hline(22, 26, 23, brk[5])
    c.set(21, 24, brk[5])
    c.set(22, 24, brk[6])
    c.hline(23, 25, 24, soi[1])
    c.set(26, 24, brk[4])
    c.set(27, 24, brk[2])
    c.hline(21, 27, 25, brk[4])
    c.set(21, 25, brk[5])
    c.set(27, 25, brk[1])
    # Tapered pot body (y=26..28)
    for py, x0, x1 in ((26, 22, 26), (27, 22, 26), (28, 23, 25)):
        for px in range(x0, x1 + 1):
            if px == x0:
                col = brk[5] if py == 26 else brk[4]
            elif px == x1:
                col = brk[1] if py < 28 else brk[0]
            else:
                col = brk[3] if py < 28 else brk[2]
            c.set(px, py, col)

    return c


# ---------------------------------------------------------------------------
# 4. jp-ogv2-carport-single.png (48x48)
# ---------------------------------------------------------------------------
def build_carport_single(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(48, 48)
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]

    # Cantilevered Curved Smoked-Blue Polycarbonate Roof Canopy (y=2..24, x=2..45)
    # Gentle arch drop at left drip edge (x=2..7) and subtle rise over right cantilever (x=38..45)
    def arch_offset(x: int) -> int:
        if x <= 4:
            return 2
        if x <= 8:
            return 1
        if x >= 43:
            return 1
        return 0

    rib_xs = {2, 3, 13, 24, 35, 44, 45}

    for x in range(2, 46):
        dy = arch_offset(x)
        y_top = 2 + dy
        y_bot = 22 + dy  # max y_bot = 24 at left drip edge

        for y in range(y_top, y_bot + 1):
            ry = y - y_top  # 0..20 within canopy depth
            # Outer perimeter dark-aluminum structural frame
            if y == y_top:
                c.set(x, y, kur[0] if x in (2, 45) else kur[1])
                continue
            if y == y_top + 1:
                c.set(x, y, stl[5] if x < 38 else stl[4])
                continue
            if y == y_bot - 1:
                # Front fascia sunlit top bevel
                c.set(x, y, stl[5] if (x % 11 != 0) else stl[3])
                continue
            if y == y_bot:
                # Front fascia & rain-gutter shadow lip
                c.set(x, y, kur[1] if x not in (2, 45) else kur[0])
                continue

            # Left & right perimeter edge rafters + intermediate aluminum arch ribs
            if x in (2, 45):
                c.set(x, y, kur[1] if x == 2 else kur[0])
                continue
            if x in (3, 44):
                c.set(x, y, stl[4] if x == 3 else stl[3])
                continue
            if x in (13, 24, 35):
                c.set(x, y, stl[4] if ry < 10 else stl[3])
                continue

            # Horizontal aluminum purlins (母屋) at ry == 6 and ry == 13
            if ry in (6, 13):
                c.set(x, y, til[4] if (x % 2 == 0) else stl[3])
                continue

            # Heavy right-cantilever support arm silhouettes faintly visible beneath polycarbonate
            if ry in (4, 16) and x >= 16:
                c.set(x, y, gls[2] if x < 30 else gls[1])
                continue

            # Smoked-blue translucent polycarbonate panel shading + -45 deg specular streaks
            diag = (x + y) % 13
            if diag in (0, 1) and 4 <= ry <= 17:
                col = cwh[5] if diag == 0 and ry < 11 else gls[6]
            elif diag == 2 and 3 <= ry <= 18:
                col = gls[5]
            else:
                # Curved roof gradient: brighter sky reflection near upper-crown, deeper smoked blue lower
                if ry <= 5:
                    col = gls[4] if ((x + ry) % 3 != 0) else til[5]
                elif ry <= 11:
                    col = gls[3] if ((x + ry) % 4 != 0) else til[4]
                elif ry <= 16:
                    col = gls[2] if ((x * 3 + ry) % 5 != 0) else til[3]
                else:
                    col = til[2] if (x % 3 != 0) else gls[1]
            c.set(x, y, col)

    # Clean rounded corners at canopy extremes
    c.set(2, 4, CLEAR)
    c.set(45, 3, CLEAR)

    # Cantilevered Haunch Brackets under Right Canopy Edge (x=38..45, y=23..26)
    c.rect(39, 23, 44, 25, kur[1])
    c.hline(38, 43, 23, kur[2])
    c.hline(39, 43, 24, stl[2])

    # 2 Sturdy Dark-Aluminum Posts strictly on the Right Edge (x=40..45)
    # Parking bay underneath (x=0..38, y=25..47) remains 100% clean & transparent!

    # Post 1 (Back/North-Right Cantilever Post: x=40..42, y=24..36, stepped back in 3/4 depth)
    for y in range(24, 36):
        c.set(40, y, stl[3] if y > 25 else kur[1])  # sunlit left bevel
        c.set(41, y, kur[2])                        # anodized charcoal center
        c.set(42, y, kur[0])                        # shaded right edge
    # Back post concrete anchor pad (x=39..43, y=35..37)
    c.hline(39, 42, 35, con[4])
    c.hline(39, 43, 36, pav[2])
    c.hline(40, 44, 37, asp[0])

    # Post 2 (Front/South-Right Cantilever Post: x=42..45, y=23..45, foreground right edge)
    for y in range(23, 45):
        c.set(42, y, kur[0] if y < 25 else stl[3])  # sunlit left face of sturdy H/box column
        c.set(43, y, kur[3] if (y % 4 != 0) else stl[2])
        c.set(44, y, kur[1])
        # Integrated rainwater downspout pipe along x=45 with mounting brackets
        if y in (27, 33, 39, 43):
            c.set(45, y, stl[4])
        else:
            c.set(45, y, kur[0] if y < 25 else stl[1])

    # Front post concrete footing collar & tight ground shadow (x=41..46, y=44..46)
    c.hline(41, 45, 44, con[4])
    c.set(41, 44, con[5])
    c.hline(41, 46, 45, pav[2])
    c.set(46, 45, pav[1])
    c.hline(41, 46, 46, asp[0])

    return c


# ---------------------------------------------------------------------------
# 5. jp-ogv2-bicycle-roof-port.png (48x32)
# ---------------------------------------------------------------------------
def build_bicycle_roof_port(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(48, 32)
    kur = R["kuro"]
    stl = R["steel"]
    gls = R["glass"]
    til = R["tile"]
    cwh = R["coolwhite"]
    con = R["concrete"]
    pav = R["pavement"]
    asp = R["asphalt"]
    tea = R["teal"]
    pnk = R["pink"]
    crm = R["cream"]
    wd = R["wood"]
    red = R["red"]
    yel = R["yellow"]

    # 1. Ground Concrete Pad & Wheel-Rack Strip (y=26..30, x=3..44)
    c.hline(4, 43, 26, con[2])
    c.hline(3, 44, 27, con[4])
    c.hline(3, 44, 28, con[3])
    c.hline(3, 44, 29, pav[2])
    c.hline(4, 45, 30, asp[0])
    # Steel low wheel-stop bar across back of pad
    for x in range(5, 43):
        if x % 4 == 0:
            c.set(x, 26, stl[4])

    # 2. Shelter Support Posts (back & front aluminum legs at left x=3..5 and right x=42..44)
    for y in range(11, 29):
        # Left post pair
        c.set(3, y, stl[3])
        c.set(4, y, kur[2])
        # Right post pair
        c.set(43, y, stl[3])
        c.set(44, y, kur[0])
    for y in range(12, 26):
        c.set(6, y, kur[2])
        c.set(41, y, kur[1])
    # Horizontal back brace bar under roof
    c.hline(5, 42, 13, kur[2])

    # 3. Sloped Aluminum & Polycarbonate Roof Canopy (x=2..45, y=1..11)
    rafter_xs = {2, 3, 13, 24, 34, 44, 45}
    for y in range(1, 12):
        # Slight 3/4 perspective taper at top rows
        x0 = 3 if y <= 2 else 2
        x1 = 44 if y <= 2 else 45
        for x in range(x0, x1 + 1):
            if y == 1:
                c.set(x, y, kur[1])
            elif y == 2:
                c.set(x, y, stl[5] if x < 40 else stl[4])
            elif y == 10:
                c.set(x, y, stl[5] if (x not in (2, 45)) else stl[3])
            elif y == 11:
                c.set(x, y, kur[1] if (x not in (2, 45)) else kur[0])
            elif x in (2, 45):
                c.set(x, y, kur[1] if x == 2 else kur[0])
            elif x in rafter_xs:
                c.set(x, y, stl[4] if y < 6 else stl[3])
            elif y == 6:
                c.set(x, y, til[4] if (x % 2 == 0) else stl[3])
            else:
                diag = (x + y) % 10
                if diag == 0:
                    c.set(x, y, cwh[5])
                elif diag == 1:
                    c.set(x, y, gls[6])
                elif y <= 5:
                    c.set(x, y, gls[4] if (x % 3 != 0) else til[5])
                else:
                    c.set(x, y, gls[3] if (x % 3 != 0) else til[3])

    # Under-eave shadow line at y=12
    for x in range(4, 44):
        if c.get(x, 12) == CLEAR:
            c.set(x, 12, kur[0] if x in (4, 43) else CLEAR)

    # 4. Three Parked Mamachari Commuter Bicycles with Front Wire Baskets!
    def draw_mamachari(bx: int, body_ramp: list[RGBA], saddle_col: RGBA) -> None:
        # bx is center of front wheel/basket assembly; rear of bike recedes +3px right, -2px up in 3/4
        # Rear wheel & fender (bx+2..bx+5, y=19..26)
        c.hline(bx + 2, bx + 4, 19, body_ramp[4])
        c.set(bx + 5, 20, red[3])  # tiny rear reflector!
        for wy in range(20, 26):
            c.set(bx + 2, wy, asp[1])
            c.set(bx + 3, wy, stl[4] if wy in (22, 23) else pav[2])
            c.set(bx + 4, wy, asp[0])
        # Rear chrome luggage carrier (荷台, y=18)
        c.hline(bx + 2, bx + 5, 18, stl[4])

        # Cushioned Saddle (サドル, bx+1..bx+3, y=15..16) + seat post
        c.hline(bx + 1, bx + 3, 15, saddle_col)
        c.set(bx + 2, 16, kur[1])
        c.set(bx + 2, 17, stl[3])

        # Curved Mamachari Step-Through Frame (bx..bx+3, y=17..22)
        c.set(bx, 16, stl[4])          # head tube
        c.set(bx, 17, body_ramp[4])
        c.set(bx + 1, 18, body_ramp[4])
        c.set(bx + 1, 19, body_ramp[3])
        c.set(bx + 2, 20, body_ramp[3])
        c.set(bx + 2, 21, stl[5])      # chain guard highlight

        # Raised Chrome Handlebars & Dark Rubber Grips (y=13..15)
        c.set(bx - 3, 14, kur[0])      # left rubber grip
        c.set(bx - 2, 14, stl[6])
        c.set(bx - 1, 15, stl[5])
        c.set(bx, 15, stl[5])
        c.set(bx + 1, 14, stl[6])
        c.set(bx + 2, 13, yel[4])      # tiny brass/silver bell
        c.set(bx + 2, 14, kur[0])      # right rubber grip

        # Iconic Front Wire Basket (前カゴ, bx-3..bx+1, y=16..20)
        c.hline(bx - 3, bx + 1, 16, stl[5])  # top wire rim
        for ky in range(17, 20):
            c.set(bx - 3, ky, stl[4])
            c.set(bx + 1, ky, kur[2])
            for kx in range(bx - 2, bx + 1):
                # Open wire mesh checkerboard
                mesh = ((kx + ky) % 2) == 0
                c.set(kx, ky, stl[3] if mesh else kur[1])
        c.hline(bx - 3, bx + 1, 20, stl[2])  # basket bottom rim
        c.set(bx + 1, 18, yel[5])            # dynamo front headlight glint!

        # Foreground Front Wheel, Painted Fender & Tire (bx-2..bx+1, y=21..28)
        c.hline(bx - 2, bx, 21, body_ramp[5] if len(body_ramp) > 5 else body_ramp[4])
        c.set(bx + 1, 21, body_ramp[3])
        # Tire oval + bright hub/spokes
        c.hline(bx - 1, bx, 22, asp[0])
        for wy in range(23, 28):
            c.set(bx - 2, wy, asp[0])
            c.set(bx + 1, wy, asp[0])
            c.set(bx - 1, wy, stl[5] if wy in (24, 25) else cwh[3])
            c.set(bx, wy, stl[3] if wy != 25 else stl[6])
        c.hline(bx - 1, bx, 28, kur[0])
        # Kickstand & ground contact shadow
        c.set(bx + 3, 26, kur[1])
        c.set(bx + 4, 27, kur[0])
        c.hline(bx - 2, bx + 2, 29, pav[0])

    # Bike 1 (Left): Pastel Mint-Teal Mamachari
    draw_mamachari(11, tea, wd[2])
    # Bike 2 (Center): Pastel Coral-Pink / Cream Mamachari
    draw_mamachari(23, pnk, wd[3])
    # Bike 3 (Right): Brushed Silver / Cream Mamachari
    draw_mamachari(35, crm, kur[1])

    return c


# ---------------------------------------------------------------------------
# 6. jp-ogv2-park-animal-spring.png (32x32)
# ---------------------------------------------------------------------------
def build_park_animal_spring(R: dict[str, list[RGBA]]) -> Canvas:
    c = Canvas(32, 32)
    kur = R["kuro"]
    whi = R["white"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    blu = R["blue"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    con = R["concrete"]
    pav = R["pavement"]
    ear = R["earth"]
    asp = R["asphalt"]
    law = R["lawn"]

    # --- A. Right/Back: Steel U-Shaped Park Entrance Barrier (車止め, x=19..30, y=5..26) ---
    # Concrete footing collars & cast ground shadows (stepped in 3/4 depth)
    # Left leg footing (x=19..23, y=22..24)
    c.hline(19, 23, 22, con[5])
    c.hline(19, 23, 23, con[3])
    c.hline(20, 24, 24, pav[0])
    # Right leg footing (x=26..30, y=24..26)
    c.hline(26, 30, 24, con[5])
    c.hline(26, 30, 25, con[3])
    c.hline(27, 30, 26, pav[0])

    # U-shaped tubular stainless steel barrier arch
    # Top horizontal curved bar (x=20..29, y=5..8)
    c.hline(21, 28, 5, stl[1])
    c.hline(20, 29, 6, stl[6])
    c.set(20, 6, stl[4])
    c.set(29, 6, stl[3])
    c.hline(20, 29, 7, stl[4])
    c.hline(22, 27, 8, stl[1])

    # Left vertical tube leg (x=20..22, y=7..22)
    for y in range(7, 23):
        if y in (10, 11):
            # Reflective orange-red park safety band
            c.set(20, y, org[4])
            c.set(21, y, red[4] if y == 10 else org[3])
            c.set(22, y, red[2])
        else:
            c.set(20, y, stl[5])
            c.set(21, y, stl[3])
            c.set(22, y, stl[1])

    # Right vertical tube leg (x=27..29, y=8..24)
    for y in range(8, 25):
        if y in (11, 12):
            c.set(27, y, org[4])
            c.set(28, y, red[4] if y == 11 else org[3])
            c.set(29, y, red[2])
        else:
            c.set(27, y, stl[5])
            c.set(28, y, stl[3])
            c.set(29, y, stl[0])

    # Center horizontal safety crossbar (中桟, x=22..27, y=14..15)
    c.hline(22, 27, 14, stl[5])
    c.hline(22, 27, 15, stl[2])

    # --- B. Left/Foreground: Pocket-Park Panda Spring Ride (公園パンダ遊具, x=2..18, y=6..30) ---
    # Worn earth/concrete safety base & cast ground shadow (x=3..18, y=26..30)
    c.hline(5, 15, 26, ear[4])
    c.hline(4, 16, 27, con[4])
    c.hline(4, 17, 28, con[3])
    c.hline(5, 18, 29, pav[1])
    c.hline(6, 17, 30, asp[0])
    # Tiny park grass tufts at edge of base
    c.set(3, 27, law[3])
    c.set(4, 26, law[4])
    c.set(17, 27, law[2])

    # Anchor base flange (x=7..13, y=27)
    c.hline(7, 13, 27, blu[2])
    c.set(8, 27, stl[5])
    c.set(12, 27, stl[4])

    # Heavy Coiled Blue Steel Spring (スプリング, x=7..13, y=21..26)
    c.hline(8, 12, 21, kur[0])
    c.hline(7, 12, 22, blu[4])
    c.set(7, 22, blu[5])
    c.set(12, 22, blu[2])
    c.hline(8, 12, 23, kur[0])
    c.hline(8, 13, 24, blu[4])
    c.set(8, 24, blu[5])
    c.set(13, 24, blu[2])
    c.hline(8, 12, 25, kur[0])
    c.hline(7, 12, 26, blu[3])
    c.set(8, 26, blu[5])

    # Steel under-seat mounting bracket & yellow footrest pegs (y=20..21)
    c.hline(6, 14, 21, stl[2])
    c.hline(12, 14, 20, yel[4])  # footrest peg

    # Panda Body in 3/4 side-front view (facing right-forward: saddle x=3..10, chest/head x=6..16)
    # Chubby white back & rump (x=3..11, y=14..20)
    for y in range(14, 21):
        for x in range(3, 15):
            if (x == 3 and y in (14, 20)) or (x == 14 and y == 20):
                continue
            if y == 14:
                col = whi[6] if x < 10 else whi[5]
            elif y == 20:
                col = whi[1]
            elif x == 3:
                col = whi[2]
            elif x >= 13:
                col = whi[3]
            else:
                col = whi[5] if y < 18 else whi[3]
            c.set(x, y, col)

    # Molded red/yellow child saddle seat on panda's 3/4 top back (x=4..9, y=14..16)
    c.hline(5, 8, 14, red[4])
    c.hline(4, 9, 15, red[3])
    c.set(5, 15, red[5])
    c.hline(5, 8, 16, red[2])

    # Cute round black panda tail bump at back-left (x=2..3, y=16..17)
    c.set(2, 16, kur[2])
    c.set(3, 16, kur[1])
    c.set(2, 17, kur[0])
    c.set(3, 17, kur[1])

    # Black shoulder band, front arm & seated hind leg (kuro[0..3], zero #000000!)
    # Hind leg (x=5..8, y=18..20)
    c.rect(5, 18, 7, 20, kur[1])
    c.set(5, 18, kur[3])
    c.set(7, 20, kur[0])
    # Shoulder band & front arm gripping forward (x=10..15, y=15..20)
    for y in range(15, 21):
        for x in range(10, 15):
            if y == 20 and x == 14:
                continue
            c.set(x, y, kur[2] if (x == 10 and y < 18) else (kur[0] if x == 14 or y == 20 else kur[1]))

    # Glossy White Panda Head in 3/4 Front-Right View (x=6..16, y=7..15)
    # Round Charcoal Panda Ears (left-back ear x=6..8 y=6..8, right-front ear x=13..15 y=6..8)
    for ex0 in (6, 13):
        c.hline(ex0, ex0 + 2, 6, kur[1])
        c.hline(ex0, ex0 + 2, 7, kur[2])
        c.set(ex0 + 1, 7, kur[0])
        c.hline(ex0, ex0 + 2, 8, kur[0])
        c.set(ex0, 6, kur[3])  # glossy FRP specular dot on ear

    # Rounded 3D Head Sphere (x=6..16, y=7..15)
    for y in range(7, 16):
        x0 = 7 if y in (7, 15) else 6
        x1 = 15 if y in (7, 15) else 16
        for x in range(x0, x1 + 1):
            if y == 7:
                col = whi[5] if x < 13 else whi[4]
            elif y == 15:
                col = whi[2]
            elif x == x0:
                col = whi[4] if y < 12 else whi[2]
            elif x == x1:
                col = whi[3] if y < 12 else whi[1]
            elif x <= 11 and y <= 10:
                col = whi[6]  # bright glossy forehead highlight
            else:
                col = whi[5] if y <= 13 else whi[4]
            c.set(x, y, col)

    # Iconic Panda Eye Patches, Gleaming Eyes, Cute Nose & Smile
    # Left eye patch (x=9..10, y=10..12)
    c.rect(9, 10, 10, 12, kur[1])
    c.set(9, 11, kur[0])
    c.set(10, 10, cwh[5])  # eye sparkle!
    # Right eye patch (x=13..14, y=10..12)
    c.rect(13, 10, 14, 12, kur[1])
    c.set(14, 11, kur[0])
    c.set(13, 10, cwh[5])  # eye sparkle!
    # Snout & cheerful red painted mouth
    c.set(12, 12, kur[0])
    c.set(11, 13, red[3])
    c.set(12, 13, red[4])
    # Rosy painted cheek dots
    c.set(8, 12, red[5])
    c.set(15, 12, red[5])

    # Yellow Child Safety Handlebar Grips protruding from sides of head/neck (x=4..5 & x=16..17, y=12..13)
    c.set(4, 12, yel[4])
    c.set(5, 12, yel[3])
    c.set(4, 13, yel[2])
    c.set(17, 12, yel[4])
    c.set(17, 13, yel[2])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)

    builders = [
        ("jp-ogv2-block-wall-sukashi.png", build_block_wall_sukashi),
        ("jp-ogv2-block-wall-fence.png", build_block_wall_fence),
        ("jp-ogv2-monchu-gatepost.png", build_monchu_gatepost),
        ("jp-ogv2-carport-single.png", build_carport_single),
        ("jp-ogv2-bicycle-roof-port.png", build_bicycle_roof_port),
        ("jp-ogv2-park-animal-spring.png", build_park_animal_spring),
    ]

    for filename, fn in builders:
        canvas = fn(ramps)
        out_path = OUT_DIR / filename
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        print(
            f"{filename}: {rep.width}x{rep.height} opaque={rep.opaque_pixels} "
            f"colors={rep.unique_colors} pv={rep.palette_violations} "
            f"av={rep.alpha_violations} pure_black={rep.pure_black_pixels} "
            f"ok={rep.ok} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            raise SystemExit(f"Verification failed for {filename}: {rep.errors}")


if __name__ == "__main__":
    main()
