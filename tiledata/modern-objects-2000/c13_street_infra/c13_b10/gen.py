#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c13_b10 (도시 골목·보도 디테일 소품 10종)
Blank-slate 1-Pass Carbon Medium (gemini-4-carbon, medium) pixel-art generator.

All opaque pixels are 100% locked to harness/object-gen-v2/palettes/fable-city.json
(pv=0, av=0, pure black #000000 = 0px) with strict Form-Class A/C 3/4 orthographic depth.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    return {name: [hex_to_rgba(c) for c in cols] for name, cols in raw.items()}


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        cx = (x0 + x1) / 2.0
        cy = (y0 + y1) / 2.0
        rx = max(0.5, (x1 - x0) / 2.0 + 0.25)
        ry = max(0.5, (y1 - y0) / 2.0 + 0.25)
        for y in range(int(y0), int(y1) + 1):
            for x in range(int(x0), int(x1) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. mo2k-c13-alley-flower-pot (2x2 = 32x32, Form-Class C)
# 골목길 다육·고추 화분 & 스티로폼 텃밭
# ---------------------------------------------------------------------------
def gen_alley_flower_pot() -> Image.Image:
    c = Canvas(2, 2)
    wh, cw = R["white"], R["coolwhite"]
    so, fo, la = R["soil"], R["foliage"], R["lawn"]
    rd, pk, tl = R["red"], R["pink"], R["teal"]
    rt, br, cd, st = R["rooftile"], R["brick"], R["cedar"], R["straw"]
    pv, yl, bl = R["pavement"], R["yellow"], R["blue"]

    # Ground contact shadows (top-left light -> bottom-right shadow)
    c.rect(3, 28, 20, 29, pv[0])
    c.ellipse(20, 24, 30, 27, pv[0])
    c.ellipse(16, 28, 25, 31, pv[0])

    # --- Rear-Right: Terracotta Geranium Pot (x=20..29, y=13..26) ---
    # Saucer
    c.hline(20, 29, 25, br[1])
    c.hline(21, 28, 26, br[0])
    c.hline(21, 27, 25, rt[4])
    # Tapered terracotta pot body
    for dy, y in enumerate(range(17, 25)):
        inset = 1 if dy >= 4 else 0
        xl, xr = 21 + inset, 28 - inset
        c.set(xl, y, br[1])
        c.set(xr, y, br[0])
        for x in range(xl + 1, xr):
            if x <= xl + 2:
                c.set(x, y, rt[4])
            elif x <= xl + 4:
                c.set(x, y, rt[3])
            else:
                c.set(x, y, br[2])
    # Flared 3/4 rim (y=14..16)
    c.rect(20, 14, 29, 16, br[1])
    c.hline(21, 28, 14, rt[5])
    c.hline(21, 27, 16, rt[4])
    c.set(28, 16, br[2])
    c.hline(22, 27, 15, so[1])
    c.set(23, 15, so[2])

    # Geranium foliage & crimson/pink flower clusters (y=6..14)
    leaf_pts = [
        (21, 11, 2), (22, 10, 4), (23, 11, 5), (24, 9, 4), (25, 10, 3),
        (26, 11, 4), (27, 10, 2), (28, 12, 2), (20, 12, 3), (21, 13, 4),
        (22, 12, 5), (23, 13, 3), (24, 12, 4), (25, 13, 3), (26, 12, 2),
        (27, 13, 1), (22, 8, 4), (23, 9, 5), (26, 9, 3), (24, 11, 3),
    ]
    for lx, ly, li in leaf_pts:
        c.set(lx, ly, fo[li])
    # Geranium blossoms (3 clusters)
    for bx, by, ramp in [(22, 7, rd), (26, 7, pk), (24, 10, rd)]:
        c.set(bx, by, ramp[4])
        c.set(bx - 1, by, ramp[5])
        c.set(bx, by - 1, ramp[5])
        c.set(bx + 1, by, ramp[3])
        c.set(bx, by + 1, ramp[2])

    # --- Left: White Styrofoam Chili-Pepper Planter Box (x=1..19, y=11..28) ---
    # Box outer contour (coolwhite[0] instead of pure black)
    c.rect(1, 11, 19, 28, cw[0])
    # 3/4 Open Top Molded Foam Rim (6px deep: y=11..16, thick 2px foam walls)
    c.rect(2, 11, 18, 12, wh[6])
    c.rect(2, 11, 3, 16, wh[6])
    c.rect(17, 11, 18, 16, cw[3])
    c.vline(18, 12, 16, cw[2])
    c.rect(2, 15, 17, 16, wh[6])
    c.hline(3, 17, 15, wh[5])
    # Inner potting soil bed (x=4..16, y=13..14)
    c.rect(4, 13, 16, 14, so[1])
    for sx, sy, si in [
        (4, 13, 0), (5, 14, 2), (7, 13, 2), (9, 14, 3), (11, 13, 0),
        (13, 14, 2), (15, 13, 3), (16, 14, 0), (8, 13, 1), (12, 14, 1),
    ]:
        c.set(sx, sy, so[si])

    # Under-rim 1px foam shadow lip (y=17) & vertical front body (y=18..27)
    c.hline(2, 18, 17, cw[2])
    c.rect(2, 18, 18, 27, wh[5])
    # Foam molded corner pilasters & shading
    c.rect(2, 18, 3, 27, wh[6])
    c.vline(4, 18, 27, cw[3])
    c.rect(16, 18, 18, 27, cw[3])
    c.vline(18, 18, 27, cw[2])
    c.hline(4, 15, 27, cw[3])
    # Fish-box blue stripe print & drain holes
    c.hline(5, 9, 25, bl[3])
    c.hline(5, 7, 26, bl[4])
    c.set(6, 27, so[0])
    c.set(13, 27, so[0])
    # Authentic Korean alley brown packing tape wrapped around foam box (y=21..22)
    c.hline(1, 19, 21, cd[5])
    c.hline(1, 19, 22, cd[4])
    c.set(1, 21, cd[3])
    c.set(1, 22, cd[2])
    c.rect(16, 21, 18, 22, cd[3])
    c.set(19, 21, cd[1])
    c.set(19, 22, cd[1])

    # Bamboo garden stakes rising out of soil
    c.vline(6, 2, 13, st[4])
    c.vline(14, 3, 13, st[3])
    c.set(6, 2, st[5])
    c.set(14, 3, st[5])

    # Lush Chili Pepper Plant Canopy (x=2..18, y=2..13)
    clusters = [
        (4, 8, 2), (7, 6, 3), (10, 5, 3), (13, 6, 3), (16, 8, 2),
        (5, 11, 2), (9, 10, 3), (13, 10, 2), (8, 3, 2), (12, 4, 2),
    ]
    for cx, cy, rad in clusters:
        for dy in range(-rad, rad + 1):
            for dx in range(-rad, rad + 1):
                if dx * dx + dy * dy <= rad * rad + 1:
                    if dx + dy <= -2:
                        shade = 6
                    elif dx + dy <= -1:
                        shade = 5
                    elif dx + dy == 0:
                        shade = 4
                    elif dx + dy == 1:
                        shade = 3
                    else:
                        shade = 1
                    c.set(cx + dx, cy + dy, fo[shade])
    # Hanging glossy Crimson Korean Chili Peppers (빨간 고추 — crisp 4px curved pods!)
    chilis = [(4, 8), (8, 7), (11, 9), (15, 7)]
    for px0, py0 in chilis:
        c.set(px0, py0, fo[5])         # green calyx cap
        c.set(px0, py0 + 1, rd[5])     # bright coral-red upper highlight on pod
        c.set(px0, py0 + 2, rd[3])     # rich crimson mid pod
        c.set(px0 + 1, py0 + 2, rd[2]) # pod thickness
        c.set(px0 + 1, py0 + 3, rd[3]) # curved crimson tip
    # Tiny cream chili flower buds
    c.set(10, 4, yl[5])
    c.set(6, 5, wh[6])

    # --- Front-Center-Right: Plump Succulent Mini Clay Pot (x=15..24, y=19..30) ---
    # Pot saucer & clay pot
    c.hline(15, 24, 29, br[1])
    c.hline(16, 23, 30, br[0])
    c.rect(16, 24, 23, 29, rt[3])
    c.vline(16, 24, 29, br[1])
    c.vline(23, 24, 29, br[0])
    c.vline(17, 25, 28, rt[5])
    c.vline(18, 25, 28, rt[4])
    c.vline(22, 25, 28, br[2])
    # Pot 3/4 rim
    c.rect(15, 22, 24, 24, br[1])
    c.hline(16, 23, 22, rt[5])
    c.hline(16, 22, 24, rt[4])
    c.hline(17, 22, 23, so[1])

    # Plump Echeveria Succulent Rosette (teal + pink tips)
    rosette = [
        (18, 20, tl[5]), (19, 19, tl[5]), (20, 19, tl[4]), (21, 20, tl[3]),
        (17, 21, tl[5]), (18, 21, tl[4]), (19, 20, tl[5]), (20, 20, tl[3]), (21, 21, tl[2]), (22, 21, tl[2]),
        (16, 22, tl[4]), (17, 22, tl[3]), (18, 22, tl[4]), (19, 21, tl[5]), (20, 21, tl[4]), (21, 22, tl[2]), (22, 22, tl[1]),
        (18, 23, tl[3]), (19, 23, tl[4]), (20, 23, tl[3]), (21, 23, tl[1]),
    ]
    for rx, ry, col in rosette:
        c.set(rx, ry, col)
    # Cute pink succulent tips
    c.set(19, 19, pk[4])
    c.set(16, 21, pk[4])
    c.set(22, 20, pk[3])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c13-parking-no-cone (2x2 = 32x32, Form-Class C)
# 가게 앞 주차금지 물통 & 라바콘
# ---------------------------------------------------------------------------
def gen_parking_no_cone() -> Image.Image:
    c = Canvas(2, 2)
    yl, og, rd = R["yellow"], R["orange"], R["red"]
    wh, cw, nv = R["white"], R["coolwhite"], R["navy"]
    cn, pv, ku, bl = R["concrete"], R["pavement"], R["kuro"], R["blue"]

    # Ground contact shadow
    c.rect(3, 28, 16, 30, pv[0])
    c.rect(16, 28, 30, 30, pv[0])
    c.hline(17, 29, 31, pv[0])

    # --- Left: 20L Yellow Plastic Water Jerrycan (노란 말통, x=1..14, y=10..29) ---
    c.rect(1, 13, 14, 28, yl[0])
    # Molded top handle (x=6..13, y=10..13) with clean hollow grip window
    c.rect(6, 10, 13, 13, yl[0])
    c.hline(7, 12, 10, yl[5])
    c.hline(7, 12, 11, yl[4])
    c.vline(6, 11, 13, yl[4])
    c.vline(13, 11, 13, yl[2])
    c.hline(8, 11, 12, TRANSPARENT)  # clean see-through handle opening!
    # Red screw cap on left spout neck (x=2..5, y=10..13)
    c.rect(2, 10, 5, 12, rd[1])
    c.hline(3, 4, 10, rd[4])
    c.hline(3, 4, 11, rd[3])
    c.hline(3, 4, 12, yl[3])

    # 3/4 Sloped Shoulder Plane (y=13..16, 4px deep top shoulder)
    c.hline(2, 13, 13, yl[5])
    c.hline(2, 13, 14, yl[5])
    c.hline(2, 12, 15, yl[4])
    c.set(13, 15, yl[3])
    c.hline(2, 13, 16, yl[5])  # crisp front shoulder ridge

    # Jerrycan vertical body (y=17..27)
    for y in range(17, 28):
        base = yl[3] if y >= 22 else yl[4]  # subtle water fill level at y=22!
        shade = yl[2] if y >= 22 else yl[3]
        dark = yl[1]
        for x in range(2, 14):
            if x <= 3:
                c.set(x, y, yl[5] if y < 22 else yl[4])
            elif x >= 12:
                c.set(x, y, dark if x == 13 else shade)
            else:
                c.set(x, y, base)
    # Molded vertical rib indents
    c.vline(5, 18, 26, yl[2])
    c.vline(10, 18, 26, yl[2])
    c.hline(2, 13, 28, yl[0])

    # Laminated white "주차금지" sticker taped onto the jerrycan belly (x=4..11, y=18..24)
    c.rect(4, 18, 11, 24, wh[5])
    c.hline(4, 11, 18, wh[6])
    # Red prohibition circle + slash icon on sticker
    c.frame(6, 19, 9, 22, rd[3])
    c.set(7, 20, rd[3])
    c.set(8, 21, rd[3])
    c.hline(5, 10, 23, nv[1])

    # Blue nylon rope draping naturally with catenary sag from jerrycan handle to traffic cone
    for rx, ry, ri in [(13, 12, 4), (14, 13, 4), (15, 14, 3), (16, 15, 3), (17, 15, 3), (18, 15, 2), (19, 14, 2)]:
        c.set(rx, ry, bl[ri])

    # --- Right: Red/Orange Traffic Cone + Cone-Topper "주차금지" Sign (x=15..30, y=2..30) ---
    # 3/4 Square Weighted Rubber Base (x=15..30, y=25..30)
    c.rect(15, 25, 30, 29, ku[1])
    c.rect(16, 25, 29, 27, rd[2])
    c.hline(16, 28, 25, rd[4])
    c.hline(16, 19, 26, rd[3])
    c.hline(16, 29, 28, rd[1])
    c.hline(15, 30, 29, ku[0])

    # Tapered Cone Body (y=10..26) with smooth curved 3/4 reflective white sleeves
    for y in range(10, 27):
        t = (y - 10) / 16.0
        half_w = int(round(1.8 + t * 3.8))
        cx = 22.5
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))
        for x in range(xl, xr + 1):
            is_mid = (xl + 2 <= x <= xr - 2)
            # Smooth 1px downward cylindrical curve in center of each collar band
            collar_here = (y in (14, 20)) or (y in (13, 19) and not is_mid) or (y in (15, 21) and is_mid)
            if x == xl:
                c.set(x, y, cw[1] if collar_here else rd[1])
            elif x == xr:
                c.set(x, y, cw[0] if collar_here else rd[0])
            else:
                rel = (x - xl) / max(1, (xr - xl))
                if collar_here:
                    if rel < 0.35:
                        c.set(x, y, wh[6])
                    elif rel < 0.7:
                        c.set(x, y, wh[5])
                    else:
                        c.set(x, y, cw[3])
                else:
                    if rel < 0.3:
                        c.set(x, y, og[4])
                    elif rel < 0.65:
                        c.set(x, y, rd[3])
                    else:
                        c.set(x, y, rd[2])

    # Clip-on Korean "주차금지" Cone-Topper Sign Plaque (x=17..28, y=2..10)
    c.rect(21, 9, 24, 10, ku[2])  # plastic neck clip
    c.rect(17, 2, 28, 9, rd[2])   # red sign border
    c.hline(18, 27, 2, rd[4])
    c.rect(18, 3, 27, 8, wh[6])   # white sign face
    c.hline(18, 27, 3, rd[3])     # red top header bar
    # Bold red circle-slash + crisp pixel text on right
    c.frame(19, 5, 22, 8, rd[3])
    c.set(20, 6, rd[3])
    c.set(21, 7, rd[3])
    c.hline(24, 26, 5, nv[1])
    c.hline(24, 26, 7, nv[1])

    # Concrete brick chock wedged between jerrycan & cone (x=11..18, y=25..29)
    c.rect(11, 25, 18, 29, cn[0])
    c.rect(12, 25, 17, 26, cn[5])
    c.hline(12, 17, 27, cn[3])
    c.hline(12, 17, 28, cn[2])
    c.set(14, 28, cn[1])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c13-bottle-crates-al (2x2 = 32x32, Form-Class A)
# 식당 뒷골목 소주·맥주 공병 궤짝 (Strict Class A 6-7px rectangular 3/4 tops)
# ---------------------------------------------------------------------------
def gen_bottle_crates_al() -> Image.Image:
    c = Canvas(2, 2)
    yl, rd, gr = R["yellow"], R["red"], R["green"]
    fw, wh, cw = R["floorwood"], R["white"], R["coolwhite"]
    pv, ku, tl, bl = R["pavement"], R["kuro"], R["teal"], R["blue"]

    # Ground contact shadows
    c.rect(2, 28, 18, 30, pv[0])
    c.rect(15, 29, 31, 31, pv[0])

    # --- Left Stack Bottom: Crimson Crate (x=1..17, y=17..28) ---
    c.rect(1, 17, 17, 28, rd[0])
    c.rect(2, 18, 16, 27, rd[2])
    # Corner columns & vertical ribs
    c.rect(2, 18, 3, 27, rd[3])
    c.vline(2, 18, 27, rd[4])
    c.vline(15, 18, 27, rd[1])
    for rx in (6, 9, 12):
        c.vline(rx, 22, 27, rd[1])
        c.vline(rx + 1, 22, 27, rd[3])
    # Slotted carry handle showing green soju bottles inside
    c.rect(6, 19, 12, 20, ku[0])
    c.set(7, 19, gr[3])
    c.set(9, 19, gr[4])
    c.set(11, 19, gr[2])

    # --- Left Stack Top: Yellow Soju Crate (x=1..17, y=3..17) ---
    # Class A: 7px parallel rectangular 3/4 top plane (y=3..9) + 1px front lip (y=10) + 1px shadow (y=11) + vertical front (y=12..17)
    c.rect(1, 3, 17, 17, yl[0])
    # 7px 3/4 Top Grid Frame (y=3..9)
    c.rect(2, 3, 16, 9, yl[2])
    c.hline(2, 16, 3, yl[5])
    c.vline(2, 3, 9, yl[5])
    c.vline(16, 3, 9, yl[3])
    # Inner cell dividers (4x2 visible cells packed with 8 green glass soju bottles)
    for gx in (5, 9, 13):
        c.vline(gx, 4, 9, yl[3])
    c.hline(3, 15, 6, yl[3])
    # Emerald-green glass soju bottles protruding inside dark crate cells
    soju_cells = [
        (3, 4), (6, 4), (10, 4), (14, 4),
        (3, 7), (6, 7), (10, 7), (14, 7),
    ]
    for bx, by in soju_cells:
        c.set(bx, by, gr[4])       # emerald cap/neck top-left
        c.set(bx + 1, by, gr[5])   # bright green twist-cap highlight
        c.set(bx, by + 1, gr[2])   # deep bottle shoulder
        c.set(bx + 1, by + 1, ku[0])  # dark cell recess corner

    # 1px crisp front top edge (y=10) + 1px under-rim shadow (y=11)
    c.hline(2, 16, 10, yl[5])
    c.hline(2, 16, 11, yl[1])

    # Vertical front face of yellow crate (y=12..17)
    c.rect(2, 12, 16, 16, yl[3])
    c.rect(2, 12, 3, 16, yl[4])
    c.vline(2, 12, 16, yl[5])
    c.vline(15, 12, 16, yl[2])
    c.vline(16, 12, 16, yl[1])
    for rx in (6, 9, 12):
        c.vline(rx, 15, 16, yl[2])
        c.vline(rx + 1, 15, 16, yl[4])
    # Handle cutout showing green bottles
    c.rect(6, 13, 12, 14, ku[0])
    for hx in (7, 9, 11):
        c.set(hx, 13, gr[4])
        c.set(hx, 14, gr[2])
    # White brewery stencil mark
    c.hline(4, 5, 14, wh[6])

    # --- Right-Front: Crimson Beer Crate (x=14..30, y=12..30) ---
    # Class A: 7px 3/4 rectangular top plane (y=12..18) + 1px front lip (y=19) + 1px shadow (y=20) + vertical front (y=21..29)
    c.rect(14, 12, 30, 30, rd[0])
    c.rect(15, 12, 29, 18, rd[2])
    c.hline(15, 29, 12, rd[5])
    c.vline(15, 12, 18, rd[4])
    c.vline(29, 12, 18, rd[2])
    for gx in (18, 22, 26):
        c.vline(gx, 13, 18, rd[3])
    c.hline(16, 28, 15, rd[3])

    # Amber glass beer bottles inside crate cells (leave 1 cell empty for realistic restaurant look!)
    beer_cells = [
        (16, 13), (19, 13), (23, 13), (27, 13),
        (16, 16), (19, 16), (23, 16),
    ]
    for bx, by in beer_cells:
        c.set(bx, by, yl[5])       # gold crown cap
        c.set(bx + 1, by, fw[4])   # amber shoulder highlight
        c.set(bx, by + 1, fw[2])   # rich brown beer glass
        c.set(bx + 1, by + 1, ku[0])  # dark cell recess corner
    # 1 empty dark cell at front-right (27..28, 16..17)
    c.rect(27, 16, 28, 17, ku[0])

    # 1px crisp front rim (y=19) + 1px eave shadow (y=20)
    c.hline(15, 29, 19, rd[5])
    c.hline(15, 29, 20, rd[0])

    # Vertical front face of crimson crate (y=21..29)
    c.rect(15, 21, 29, 29, rd[3])
    c.rect(15, 21, 16, 29, rd[4])
    c.rect(28, 21, 29, 29, rd[1])
    for rx in (19, 22, 25):
        c.vline(rx, 25, 29, rd[1])
        c.vline(rx + 1, 25, 29, rd[4])
    # Handle cutout showing amber beer glass inside
    c.rect(19, 22, 25, 23, ku[0])
    for hx in (20, 22, 24):
        c.set(hx, 22, fw[4])
        c.set(hx, 23, fw[2])
    # Crisp white brand label rectangle on crate front
    c.hline(17, 18, 23, wh[5])
    c.hline(26, 27, 23, wh[5])

    # --- Foreground Loose Green Soju Bottles on Pavement (x=9..14, y=21..30) ---
    for sx, sy in [(9, 21), (12, 22)]:
        # Cap & narrow neck
        c.set(sx + 1, sy, bl[5])
        c.set(sx + 1, sy + 1, gr[4])
        c.set(sx + 1, sy + 2, gr[3])
        # Bottle body
        c.rect(sx, sy + 3, sx + 2, sy + 8, gr[1])
        c.vline(sx, sy + 3, sy + 8, gr[3])
        c.set(sx, sy + 3, gr[5])
        c.vline(sx + 1, sy + 3, sy + 8, gr[2])
        # White & mint paper soju label around belly
        c.hline(sx, sx + 1, sy + 5, wh[6])
        c.set(sx + 2, sy + 5, cw[3])
        c.set(sx + 1, sy + 6, tl[4])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c13-folding-stool-al (2x1 = 32x16, Form-Class C)
# 골목길 빨간 플라스틱 의자 & 바가지
# ---------------------------------------------------------------------------
def gen_folding_stool_al() -> Image.Image:
    c = Canvas(2, 1)
    rd, bl, yl = R["red"], R["blue"], R["yellow"]
    gl, st, gr = R["glass"], R["straw"], R["green"]
    pv, wh = R["pavement"], R["white"]

    # Ground contact shadows
    c.hline(2, 12, 14, pv[0])
    c.hline(3, 12, 15, pv[0])
    c.ellipse(14, 12, 25, 15, pv[0])
    c.hline(25, 30, 14, pv[0])

    # --- Left: Stacked Red Plastic Pojangmacha Stools (x=2..12, y=1..14) ---
    # 4px 3/4 Square Molded Top Seat (x=3..11, y=1..4)
    c.rect(2, 1, 12, 5, rd[0])
    c.rect(3, 1, 11, 4, rd[4])
    c.hline(3, 11, 1, rd[5])
    c.vline(3, 1, 4, rd[5])
    c.hline(3, 10, 4, rd[5])
    c.set(11, 4, rd[3])
    # Center oval carry finger-hole in stool top
    c.hline(6, 8, 2, rd[1])
    c.set(7, 2, rd[0])
    # Nested double stool rims (2 stools stacked!)
    c.hline(2, 12, 5, rd[3])
    c.hline(2, 12, 6, rd[1])
    c.hline(2, 12, 7, rd[4])  # 2nd nested stool lip!
    c.hline(3, 11, 8, rd[2])
    # Rear legs (higher & darker, y=9..12)
    c.vline(4, 9, 12, rd[1])
    c.vline(10, 9, 12, rd[0])
    # Horizontal cross-brace under seat
    c.hline(4, 10, 10, rd[1])
    # Front legs (reaching y=14, brighter left-lit)
    c.vline(2, 8, 14, rd[3])
    c.vline(3, 8, 14, rd[4])
    c.vline(11, 8, 14, rd[2])
    c.vline(12, 8, 14, rd[1])
    c.set(2, 14, rd[1])
    c.set(12, 14, rd[0])

    # --- Center: Classic Blue Rubber Wash Tub & Yellow Scoop Gourd (x=13..24, y=5..14) ---
    # Tapered lower tub body (y=9..14)
    for dy, y in enumerate(range(9, 15)):
        ins = 1 if dy >= 3 else 0
        xl, xr = 14 + ins, 23 - ins
        c.set(xl, y, bl[0])
        c.set(xr, y, bl[0])
        for x in range(xl + 1, xr):
            if x <= xl + 2:
                c.set(x, y, bl[4])
            elif x <= xl + 4:
                c.set(x, y, bl[3])
            else:
                c.set(x, y, bl[2] if x < xr - 1 else bl[1])
    c.hline(15, 22, 14, bl[0])

    # 4px 3/4 Elliptical Rim & Water Interior (y=5..9)
    c.ellipse(13, 5, 24, 9, bl[0])
    c.ellipse(14, 5, 23, 9, bl[4])
    c.hline(16, 21, 5, bl[5])
    c.ellipse(15, 6, 22, 8, bl[1])
    # Shimmering water inside tub
    c.hline(16, 21, 7, gl[4])
    c.hline(17, 20, 8, gl[5])
    c.set(17, 7, wh[6])

    # Yellow Plastic Scoop Gourd (노란 바가지) hooked cleanly on left-front tub rim (x=14..21, y=5..8)
    c.ellipse(16, 5, 21, 8, yl[1])
    c.ellipse(17, 5, 20, 7, yl[4])
    c.set(17, 5, yl[5])
    c.set(18, 6, yl[3])
    c.hline(14, 16, 6, yl[5])  # clean gap from red stool (x=12) AND from broom (x=25)!
    c.hline(14, 16, 7, yl[2])

    # --- Right: Leaning Alley Straw Broom (x=25..30, y=1..14) ---
    # Angled green handle leaning top-right to mid
    c.set(29, 1, rd[4])  # red hanging cap
    for step, y in enumerate(range(2, 9)):
        hx = 29 - (step // 3)
        c.set(hx, y, gr[4])
        c.set(hx + 1, y, gr[1])
    # Flared straw bristle fan head (y=8..14)
    c.hline(26, 29, 8, st[3])
    c.hline(26, 29, 9, rd[3])  # red stitched binding cord
    c.set(26, 9, rd[4])
    for y in range(10, 15):
        xl = 25 if y >= 11 else 26
        xr = 30
        for x in range(xl, xr + 1):
            if (x + y) % 2 == 0:
                c.set(x, y, st[4] if x < 28 else st[2])
            else:
                c.set(x, y, st[5] if x <= 26 else st[1])
    c.set(25, 14, TRANSPARENT)

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c13-milk-box-wall (1x2 = 16x32, Form-Class A)
# 대문 앞 우유·신문 배달함 & 초인종 (Strict Class A gate-pier + 3/4 milk box)
# ---------------------------------------------------------------------------
def gen_milk_box_wall() -> Image.Image:
    c = Canvas(1, 2)
    sn, br, cn = R["stone"], R["brick"], R["concrete"]
    wh, cw, bl = R["white"], R["coolwhite"], R["blue"]
    yl, og, nv, cr, pv = R["yellow"], R["orange"], R["navy"], R["cream"], R["pavement"]

    # Ground contact shadow
    c.hline(2, 15, 30, pv[0])
    c.hline(3, 14, 31, pv[0])

    # --- Class A Gate Pillar Structure (x=1..14, y=2..30) ---
    # 5px Parallel Rectangular 3/4 Granite Cap Slab (y=2..6) + 1px front cornice (y=7) + 1px eave shadow (y=8)
    c.rect(1, 2, 14, 7, sn[0])
    c.rect(2, 2, 13, 6, sn[5])
    c.hline(2, 13, 2, sn[6])
    c.vline(2, 2, 6, sn[6])
    c.vline(13, 2, 6, sn[4])
    c.set(5, 4, sn[4])
    c.set(10, 5, sn[4])
    # 1px bright front cornice edge (y=7) + 1px deep eave shadow (y=8)
    c.hline(2, 13, 7, sn[6])
    c.hline(2, 13, 8, br[0])

    # Warm red-brown brick gate pier body (x=2..13, y=9..28)
    c.rect(1, 8, 14, 29, br[0])
    for y in range(9, 29):
        for x in range(2, 14):
            if y % 4 == 0:
                c.set(x, y, sn[2])  # horizontal mortar joint
            elif (x + (2 if (y // 4) % 2 else 0)) % 5 == 0:
                c.set(x, y, sn[2])  # vertical mortar joint
            else:
                c.set(x, y, br[4] if x < 6 else (br[3] if x < 11 else br[2]))
    # Lower granite plinth base (y=28..29)
    c.rect(1, 28, 14, 30, sn[0])
    c.hline(2, 13, 28, cn[5])
    c.hline(2, 13, 29, cn[3])

    # --- Upper Fixtures (y=9..14): Korean Street-Address Plaque & Brass Intercom Bell ---
    # Left: Blue Korean street-number plaque (도로명주소판, x=3..7, y=10..13)
    c.rect(3, 10, 7, 13, nv[1])
    c.rect(3, 10, 7, 12, bl[3])
    c.hline(4, 6, 10, bl[4])
    c.set(4, 11, wh[6])
    c.set(6, 11, wh[6])

    # Right: Polished Brass Intercom Bell (황동 초인종, x=9..13, y=9..14)
    c.rect(9, 9, 13, 14, yl[0])
    c.rect(10, 9, 12, 13, yl[4])
    c.hline(10, 12, 9, yl[5])
    c.set(10, 10, yl[1])  # speaker pinhole
    c.set(12, 10, yl[1])  # speaker pinhole
    # Glowing amber/pearl call button
    c.set(11, 12, wh[6])
    c.set(11, 11, og[4])

    # --- Projecting Insulated White & Blue Milk Delivery Box (x=2..12, y=15..27) ---
    # 1px dark projection shadow cast onto brick pier on right & bottom
    c.vline(13, 16, 27, br[0])
    c.hline(3, 13, 28, sn[1])
    # Own 4px 3/4 Royal-Blue Hinged Top Lid (y=15..18)
    c.rect(2, 15, 12, 27, cw[0])
    c.rect(2, 15, 12, 18, bl[1])
    c.rect(3, 15, 11, 17, bl[4])
    c.hline(3, 11, 15, bl[5])
    c.vline(3, 15, 17, bl[5])
    c.hline(3, 11, 18, bl[5])  # crisp front lid lip
    c.hline(3, 11, 19, cw[2])  # lid under-shadow

    # Clean insulated white front door (y=20..24)
    c.rect(3, 20, 11, 24, wh[5])
    c.vline(3, 20, 24, wh[6])
    c.vline(11, 20, 24, cw[3])
    # Cute blue milk-carton gable emblem & latch handle on door
    c.set(6, 20, bl[4])
    c.rect(5, 21, 7, 23, bl[3])
    c.hline(5, 7, 21, bl[5])
    c.set(6, 22, wh[6])
    c.vline(10, 21, 22, cw[1])  # door finger latch

    # Bottom open newspaper slot holding a rolled morning newspaper (조간신문, y=25..27)
    c.rect(3, 25, 12, 27, cw[1])
    c.hline(4, 12, 25, cr[6])
    c.hline(4, 12, 26, cr[4])
    # Rolled paper spiral end sticking out right at x=12..13
    c.rect(12, 25, 13, 26, cr[5])
    c.set(13, 26, cn[2])
    c.set(6, 26, cn[3])
    c.set(9, 26, cn[3])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c13-delivery-helmet (2x1 = 32x16, Form-Class C)
# 배달존 오토바이 헬멧 & 보온가방
# ---------------------------------------------------------------------------
def gen_delivery_helmet() -> Image.Image:
    c = Canvas(2, 1)
    tl, wh, cw = R["teal"], R["white"], R["coolwhite"]
    gl, ku, st, bl, pv = R["glass"], R["kuro"], R["steel"], R["blue"], R["pavement"]

    # Ground contact shadows
    c.rect(2, 13, 18, 15, pv[0])
    c.ellipse(19, 12, 30, 15, pv[0])

    # --- Left: Mint Insulated Food-Delivery Backpack Cube (배민풍 민트 배달가방, x=1..17, y=1..14) ---
    # Padded black shoulder strap tucked on left
    c.rect(1, 6, 2, 13, ku[1])
    c.vline(1, 7, 12, ku[2])

    # Cube body outline
    c.rect(2, 1, 17, 14, tl[0])
    # Solid Plush 5px 3/4 Mint Top Lid (y=1..5)
    c.rect(3, 1, 16, 5, tl[4])
    c.hline(3, 16, 1, tl[5])
    c.vline(3, 1, 5, tl[5])
    c.rect(4, 2, 12, 4, tl[5])  # bright sunlit mint padded top plane
    c.vline(16, 2, 5, tl[3])
    # Subtle top grab-handle & front lid zipper seam (y=5)
    c.hline(8, 11, 3, ku[2])
    c.hline(4, 15, 5, tl[2])

    # Crisp 1px front lid lip with reflective piping (y=6)
    c.hline(3, 16, 6, wh[6])
    c.set(16, 6, cw[3])

    # Front vertical face (y=7..13)
    for y in range(7, 14):
        for x in range(3, 17):
            if x <= 4:
                c.set(x, y, tl[4])
            elif x <= 13:
                c.set(x, y, tl[3])
            else:
                c.set(x, y, tl[2] if x == 14 else tl[1])

    # High-vis reflective white safety band across front (y=8)
    c.hline(3, 14, 8, wh[6])
    c.hline(15, 16, 8, cw[3])

    # Clear vinyl receipt pocket on front-left (x=4..8, y=10..12)
    c.rect(4, 10, 8, 12, cw[3])
    c.rect(5, 10, 7, 12, wh[6])
    c.set(6, 11, bl[3])  # order slip text dot

    # Black vertical webbing buckle strap on front-right (x=12..13)
    c.vline(12, 7, 13, ku[1])
    c.vline(13, 7, 13, ku[2])
    c.rect(12, 9, 13, 10, st[4])  # clip buckle

    # --- Right: Glossy White Scooter Rider Helmet (x=19..30, y=4..14) ---
    # Dome shell silhouette
    c.ellipse(19, 4, 30, 14, cw[0])
    c.ellipse(20, 4, 29, 13, wh[5])
    # Smooth spherical shading
    for y in range(5, 14):
        for x in range(20, 30):
            if c.px[x, y] != TRANSPARENT and c.px[x, y] != pv[0]:
                if x + y <= 28:
                    c.set(x, y, wh[6])
                elif x >= 28 or y >= 12:
                    c.set(x, y, cw[2])
                elif x >= 26:
                    c.set(x, y, cw[4])
    # Mint aerodynamic crown stripe matching delivery bag
    c.hline(23, 25, 4, tl[4])
    c.hline(22, 24, 5, tl[5])
    # Specular dome gleam
    c.hline(21, 22, 5, wh[6])
    c.set(21, 6, wh[6])

    # Dark tinted polycarbonate flip-down visor shield (x=22..29, y=7..11)
    c.rect(22, 8, 29, 11, gl[1])
    c.hline(23, 28, 7, gl[0])
    c.vline(29, 8, 11, gl[0])
    # Diagonal sky reflection across tinted visor
    c.set(24, 8, gl[5])
    c.set(23, 9, gl[6])
    c.set(25, 9, gl[4])
    c.set(24, 10, gl[5])
    c.hline(26, 28, 10, gl[2])

    # Side visor hinge disc & Bluetooth rider intercom clip
    c.rect(20, 8, 21, 9, st[3])
    c.set(20, 8, st[5])
    c.rect(19, 10, 20, 12, ku[1])
    c.set(19, 11, bl[4])  # tiny blue Bluetooth LED!
    # Black rubber bottom trim rim
    c.hline(20, 29, 13, ku[1])
    c.hline(21, 28, 14, ku[0])

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c13-street-cat-bowl (2x2 = 32x32, Form-Class A)
# 골목 길고양이 급식소 미니하우스 (Strict Class A rectangular 3/4 roof + twin steel bowls)
# ---------------------------------------------------------------------------
def gen_street_cat_bowl() -> Image.Image:
    c = Canvas(2, 2)
    cd, wd, fw = R["cedar"], R["wood"], R["floorwood"]
    ti, st, gl = R["tile"], R["steel"], R["glass"]
    cr, og, rt, fo, pv, wh = R["cream"], R["orange"], R["rooftile"], R["foliage"], R["pavement"], R["white"]

    # Ground contact shadows
    c.rect(3, 28, 26, 30, pv[0])
    c.ellipse(25, 27, 31, 30, pv[0])

    # --- Strict Class A 3/4 Weatherproof Sloped Roof (x=2..25, y=4..13) ---
    # Left & right outer edges are strictly vertical (x=2, x=25) -> ZERO trapezoid!
    c.rect(2, 4, 25, 13, wd[0])
    # Cedar ridge cap beam along back (y=4..5)
    c.hline(3, 24, 4, cd[6])
    c.hline(3, 24, 5, cd[5])
    # 7px deep forward-sloping weatherproof slate-blue shingled roof deck (y=6..12)
    for y in range(6, 13):
        for x in range(4, 24):
            row_band = (y - 6) % 3
            if row_band == 2:
                col = ti[2]  # shingle course overlap shadow
            elif (x + (2 if (y // 3) % 2 else 0)) % 4 == 0:
                col = ti[2]  # shingle vertical joint
            else:
                col = ti[5] if x < 11 and y < 9 else (ti[4] if x < 18 else ti[3])
            c.set(x, y, col)
    # Warm cedar wooden side rake trim boards (x=3 & x=24) + front fascia board (y=13)
    c.vline(3, 5, 12, cd[5])
    c.vline(24, 5, 12, cd[3])
    c.hline(3, 24, 13, cd[5])
    c.hline(19, 24, 13, cd[4])

    # Cute miniature "길고양이 급식소" cat-ear wooden plaque mounted center-front (x=10..17, y=9..13)
    c.set(11, 8, wd[1])  # left cat ear outline
    c.set(16, 8, wd[1])  # right cat ear outline
    c.rect(10, 9, 17, 13, wd[1])
    c.set(11, 9, cr[5])
    c.set(16, 9, cr[5])
    c.rect(11, 10, 16, 12, cr[5])
    c.hline(11, 15, 10, cr[6])
    # Tiny ginger cat face icon on signboard
    c.rect(13, 10, 14, 11, og[3])
    c.set(12, 11, og[4])
    c.set(15, 11, og[3])

    # --- Sheltered Wooden Feeding Alcove & Raised Floor Deck (x=3..24, y=14..29) ---
    c.rect(3, 14, 24, 28, wd[0])
    # 2px deep eave shadow across upper opening (y=14..15)
    c.rect(4, 14, 23, 15, wd[0])

    # Left & right thick cedar side walls (x=4..5 and x=22..23)
    c.rect(4, 15, 5, 24, cd[4])
    c.vline(4, 15, 24, cd[5])
    c.rect(22, 15, 23, 24, cd[2])
    c.vline(22, 15, 24, cd[3])

    # Cozy dark recessed wood back wall (x=6..21, y=16..22)
    c.rect(6, 16, 21, 22, wd[1])
    c.hline(6, 21, 18, wd[0])
    c.hline(6, 21, 20, wd[0])
    for x in range(7, 21):
        c.set(x, 17, wd[2] if x < 15 else wd[1])
        c.set(x, 19, wd[2] if x < 14 else wd[1])
        c.set(x, 21, wd[2])
    # Tiny taped care-notice card inside back wall
    c.rect(8, 17, 10, 19, wh[5])
    c.set(9, 18, ti[3])

    # Raised 3/4 Cedar Feeding Deck Floor (x=4..23, y=23..26) + front apron (y=27) + dry block feet (y=28..29)
    c.rect(4, 23, 23, 26, cd[4])
    c.hline(4, 23, 23, cd[3])
    c.hline(4, 23, 26, cd[5])
    for px_plank in (8, 13, 18):
        c.vline(px_plank, 23, 26, cd[3])
    c.hline(4, 23, 27, cd[2])
    c.hline(3, 24, 28, wd[0])
    # Short raised wooden block feet keeping shelter above wet pavement
    c.rect(4, 28, 6, 29, cd[2])
    c.rect(21, 28, 23, 29, cd[1])

    # --- Twin Brushed Stainless-Steel Cat Bowls on the Deck (y=21..25) ---
    # Left Bowl: Crunchy Brown Cat Kibble (x=7..13, y=21..25)
    c.ellipse(7, 21, 13, 25, st[1])
    c.hline(8, 12, 24, st[4])
    c.set(8, 23, st[5])
    c.set(12, 23, st[2])
    c.ellipse(8, 21, 12, 23, st[5])
    # Heaped cat kibble morsels
    c.hline(9, 11, 21, fw[4])
    c.hline(8, 12, 22, fw[3])
    c.set(9, 22, fw[5])
    c.set(11, 22, fw[2])

    # Right Bowl: Fresh Sparkling Drinking Water (x=15..21, y=21..25)
    c.ellipse(15, 21, 21, 25, st[1])
    c.hline(16, 20, 24, st[4])
    c.set(16, 23, st[5])
    c.set(20, 23, st[2])
    c.ellipse(16, 21, 20, 23, st[5])
    # Sky-blue fresh water + white glint
    c.hline(17, 19, 21, gl[4])
    c.hline(16, 20, 22, gl[5])
    c.set(17, 22, wh[6])

    # --- Right Accent: Potted Fresh Green Cat-Grass (캣그라스, x=25..30, y=19..29) ---
    c.rect(26, 24, 29, 28, rt[2])
    c.vline(26, 24, 28, rt[4])
    c.vline(29, 24, 28, rt[1])
    c.hline(25, 30, 24, rt[4])
    c.hline(26, 29, 29, rt[0])
    # Sprouting cat-grass blades
    grass_pts = [
        (26, 21, 5), (26, 22, 4), (26, 23, 3),
        (27, 19, 6), (27, 20, 5), (27, 21, 4), (27, 22, 3), (27, 23, 2),
        (28, 20, 5), (28, 21, 4), (28, 22, 4), (28, 23, 3),
        (29, 21, 4), (29, 22, 3), (29, 23, 2), (30, 22, 3),
    ]
    for gx, gy, gi in grass_pts:
        c.set(gx, gy, fo[gi])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c13-graffiti-elec-bx (2x2 = 32x32, Form-Class A)
# 스티커·그래피티 도배 거리 배전함 (Strict Class A 7px top + Hongdae street-art)
# ---------------------------------------------------------------------------
def gen_graffiti_elec_bx() -> Image.Image:
    c = Canvas(2, 2)
    kw, md, st, cn = R["kawara"], R["midori"], R["steel"], R["concrete"]
    pk, yl, tl, og, rd = R["pink"], R["yellow"], R["teal"], R["orange"], R["red"]
    wh, bl, ku, pv, gl = R["white"], R["blue"], R["kuro"], R["pavement"], R["glass"]

    # Ground contact shadow
    c.rect(4, 28, 30, 30, pv[0])
    c.hline(5, 29, 31, pv[0])

    # --- Concrete Mounting Plinth (x=3..28, y=26..29) ---
    c.rect(3, 26, 28, 29, cn[0])
    c.hline(4, 27, 26, cn[5])
    c.rect(4, 27, 27, 28, cn[3])
    c.vline(4, 27, 28, cn[4])
    c.vline(27, 27, 28, cn[1])
    # Plinth anchor drain slots
    c.rect(7, 27, 9, 28, ku[1])
    c.rect(22, 27, 24, 28, ku[1])

    # --- Class A Steel Utility Cabinet (x=4..27, y=4..25) ---
    # 7px Parallel Rectangular 3/4 Overhanging Roof Cap (x=3..28, y=4..10) + 1px front lip (y=11) + 1px eave shadow (y=12)
    c.rect(3, 4, 28, 11, ku[0])
    c.rect(4, 4, 27, 10, md[3])
    c.hline(4, 27, 4, md[5])
    c.vline(4, 4, 10, md[5])
    c.vline(27, 4, 10, md[2])
    # Top seam & subtle urban weathering
    c.vline(15, 5, 10, md[2])
    c.vline(16, 5, 10, md[4])
    # Slapped vinyl stickers on front-right of roof plane!
    c.rect(21, 7, 23, 8, yl[4])
    c.set(22, 7, yl[5])
    c.rect(23, 8, 25, 9, pk[4])
    # 1px crisp front overhanging drip lip (y=11) + 1px deep under-eave shadow (y=12)
    c.hline(4, 27, 11, md[5])
    c.hline(21, 27, 11, md[4])
    c.rect(4, 12, 27, 25, ku[0])
    c.hline(4, 27, 12, ku[0])

    # Twin Cabinet Doors Base Metal (x=5..14 and x=17..26, y=13..24)
    c.rect(5, 13, 14, 24, md[2])
    c.vline(5, 13, 24, md[3])
    c.rect(17, 13, 26, 24, md[2])
    c.vline(26, 13, 24, md[1])
    # Center vertical door split (x=15..16)
    c.vline(15, 13, 24, ku[0])
    c.vline(16, 13, 24, md[1])

    # Base cabinet louver vents at bottom before sticker overlap
    for vy in (22, 24):
        c.hline(6, 12, vy, md[0])
        c.hline(19, 25, vy, md[0])

    # --- Hongdae Indie-Band Paste-Ups, Sticker-Bombs & Graffiti Tags ---
    # 1) Left door upper: Hot-pink indie gig mini-poster (x=6..11, y=14..19)
    c.rect(6, 14, 11, 19, pk[3])
    c.hline(6, 11, 14, wh[6])  # poster white headline
    c.hline(7, 10, 15, pk[4])
    c.rect(7, 16, 9, 18, ku[1])  # bold album graphic
    c.set(8, 17, yl[5])

    # 2) Overlapping cyan die-cut sticker & white slap tag (x=10..13, y=17..19)
    c.rect(10, 17, 13, 19, gl[5])
    c.set(10, 17, wh[6])
    c.set(12, 18, ku[1])

    # 3) Left door lower: High-voltage yellow triangle half-covered by orange/red skate stickers
    c.rect(6, 20, 8, 22, yl[4])
    c.set(7, 20, yl[5])
    c.set(7, 21, ku[0])
    c.rect(9, 21, 13, 23, og[4])
    c.hline(10, 12, 22, wh[6])
    c.rect(6, 23, 8, 24, tl[4])

    # 4) Right door upper: Layered sticker-bomb cluster (yellow smiley, blue badge, red supreme-style strip)
    c.rect(18, 14, 22, 16, rd[3])
    c.hline(19, 21, 15, wh[6])  # crisp red/white box logo sticker!
    c.rect(23, 13, 25, 15, yl[5])
    c.set(24, 14, ku[1])
    c.rect(21, 16, 25, 18, bl[4])
    c.hline(22, 24, 17, gl[6])

    # 5) Right door mid-lower: Bold solid bubble-letter Hongdae graffiti throw-up (zero checkerboard!)
    c.rect(18, 19, 25, 23, ku[0])
    # Mint bubble letter 'H' (x=19..21, y=19..22)
    c.vline(19, 19, 22, tl[5])
    c.vline(21, 19, 22, tl[4])
    c.set(20, 20, tl[5])
    c.set(19, 19, wh[6])
    # Yellow/pink bubble letter 'K' (x=22..25, y=19..22)
    c.vline(23, 19, 22, yl[5])
    c.set(24, 19, pk[5])
    c.set(24, 20, yl[4])
    c.set(25, 21, pk[4])
    c.set(25, 22, pk[3])

    # Preserve crisp stainless-steel cabinet latch handles at center (x=14 & x=17, y=18..20)
    c.vline(14, 18, 20, st[5])
    c.set(14, 20, st[3])
    c.vline(17, 18, 20, st[5])
    c.set(17, 20, st[3])

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c13-puddle-cone-wet (2x1 = 32x16, Form-Class C)
# 비온뒤 빗물 웅덩이 & 버려진 투명우산
# ---------------------------------------------------------------------------
def gen_puddle_cone_wet() -> Image.Image:
    c = Canvas(2, 1)
    ap, ti, gl = R["asphalt"], R["tile"], R["glass"]
    wh, cw, kw, st = R["white"], R["coolwhite"], R["kawara"], R["steel"]

    # --- Left-Center: Organic Multi-Lobed Sky-Reflecting Rain Puddle (x=1..22, y=3..14) ---
    puddle_mask: set[tuple[int, int]] = set()
    for y in range(3, 15):
        for x in range(1, 23):
            d1 = ((x - 9.0) / 8.2) ** 2 + ((y - 9.0) / 4.8) ** 2
            d2 = ((x - 16.5) / 5.8) ** 2 + ((y - 10.2) / 3.6) ** 2
            d3 = ((x - 4.5) / 3.8) ** 2 + ((y - 7.0) / 3.0) ** 2
            if min(d1, d2, d3) <= 1.0:
                puddle_mask.add((x, y))

    for (x, y) in puddle_mask:
        is_edge = any((x + dx, y + dy) not in puddle_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            c.set(x, y, ap[1] if y < 9 else ti[1])
        elif (x, y - 1) not in puddle_mask or ((x, y - 2) not in puddle_mask and y <= 6):
            c.set(x, y, ti[2])
        else:
            if 5 <= x <= 11 and 8 <= y <= 11:
                c.set(x, y, gl[6])
            elif y >= 10:
                c.set(x, y, gl[5])
            else:
                c.set(x, y, gl[4] if x < 14 else ti[4])
    # Soft cloud reflection cluster inside puddle
    c.hline(5, 8, 10, wh[6])
    c.hline(6, 9, 11, cw[5])

    # Delicate concentric raindrop ripple oval on left puddle lobe
    for rx, ry, col in [
        (7, 7, gl[6]), (8, 7, wh[6]), (9, 7, gl[6]),
        (6, 8, gl[6]), (10, 8, ti[3]),
        (7, 9, ti[3]), (8, 9, gl[5]), (9, 9, gl[6]),
        (8, 8, ti[3]),
    ]:
        c.set(rx, ry, col)

    # --- Center-Right: Crumpled Clear Vinyl Convenience-Store Umbrella (x=11..30, y=1..14) ---
    # Wet contact shadow beneath crumpled umbrella canopy
    c.hline(19, 29, 13, ap[0])
    c.hline(21, 28, 14, ap[0])

    # Curved white plastic J-hook handle extending bottom-left over puddle edge (x=11..18, y=8..13)
    c.hline(12, 16, 12, ti[1])  # dark water reflection under handle
    c.hline(15, 18, 8, st[4])   # steel central shaft
    c.hline(12, 14, 9, wh[6])   # white J-handle straight shank
    c.set(11, 10, wh[6])        # J-hook curve left
    c.set(11, 11, wh[5])
    c.set(12, 12, wh[6])        # J-hook bottom bend
    c.set(13, 12, cw[4])
    c.set(13, 11, cw[5])        # J-hook upturned tip!

    # Partially splayed, wind-crumpled clear vinyl canopy (smooth gore panels, zero dither dots!)
    for y in range(2, 13):
        for x in range(17, 29):
            dy_top = 4 - (29 - x) * 0.28
            dy_bot = 5 + (29 - x) * 0.68
            if dy_top <= y <= dy_bot:
                if x == 17 and y not in (3, 4, 6, 7, 10):
                    continue
                if x == 18 and y in (1, 12):
                    continue
                # Smooth translucent-look wet slate gore shading from sunlit upper panel to shaded lower panel
                if y <= 4:
                    c.set(x, y, gl[5])
                elif y <= 7:
                    c.set(x, y, gl[4] if x <= 23 else kw[5])
                elif y <= 10:
                    c.set(x, y, kw[4])
                else:
                    c.set(x, y, ti[3])

    # Continuous crisp white vinyl heat-sealed rib seams radiating from crown (28, 4)
    rib_rays = [
        [(28, 4), (26, 3), (25, 3), (23, 2), (22, 2), (20, 2), (18, 2)],
        [(27, 4), (25, 5), (23, 5), (21, 5), (19, 6), (17, 6)],
        [(27, 5), (25, 6), (23, 7), (21, 8), (19, 9), (18, 10)],
        [(28, 5), (26, 7), (25, 8), (23, 10), (22, 11), (21, 12)],
    ]
    for idx_r, ray in enumerate(rib_rays):
        rcol = wh[6] if idx_r < 2 else cw[5]
        for (rx, ry) in ray:
            c.set(rx, ry, rcol)

    # Scalloped clear-vinyl left hem border
    for hx, hy in [(17, 3), (17, 4), (18, 5), (17, 7), (18, 8), (18, 9), (19, 11), (20, 12)]:
        c.set(hx, hy, cw[5])

    # One wind-bent silver wire rib poking out at top-left!
    c.set(19, 1, st[5])
    c.set(20, 1, st[4])

    # Metal ferrule tip pointing upper-right (x=28..30, y=3..4)
    c.set(28, 4, wh[6])
    c.set(29, 4, st[5])
    c.set(30, 3, st[6])
    c.set(29, 5, kw[2])

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c13-street-tree-grt (2x2 = 32x32, Form-Class A)
# 보도 가로수 주철 보호덮개 그레이트 (Granite 3/4 curb thickness + dark-iron grate + central soil pit)
# ---------------------------------------------------------------------------
def gen_street_tree_grt() -> Image.Image:
    c = Canvas(2, 2)
    cn, sn, pv = R["concrete"], R["stone"], R["pavement"]
    ku, ib, st = R["kuro"], R["ibushi"], R["steel"]
    so, fo, yl, og = R["soil"], R["foliage"], R["yellow"], R["orange"]

    # Ground contact shadow beneath raised granite curb
    c.hline(2, 30, 30, pv[0])
    c.hline(3, 30, 31, pv[0])
    c.vline(30, 4, 30, pv[0])

    # --- Outer Raised Granite Sidewalk Curb Frame (x=1..29, y=2..29) ---
    c.rect(1, 2, 29, 29, cn[0])
    # North & side granite curb 3/4 top planes
    c.rect(2, 2, 28, 4, sn[5])
    c.hline(2, 28, 2, sn[6])
    # 1px visible vertical inner south-facing stone step along north curb (y=5) for clear 3/4 step depth!
    c.hline(4, 26, 5, cn[2])
    c.rect(2, 5, 3, 25, sn[5])
    c.vline(2, 2, 25, sn[6])
    c.rect(27, 5, 28, 25, sn[4])
    # Front granite curb 3/4 top plane (y=24..25) + 4px vertical front stone curb wall (y=26..29)!
    c.hline(2, 28, 24, sn[5])
    c.hline(2, 28, 25, sn[6])  # crisp 1px front bevel highlight
    c.hline(2, 28, 26, cn[3])  # vertical front curb upper
    c.hline(2, 28, 27, cn[2])  # vertical front curb mid
    c.hline(2, 28, 28, cn[1])  # vertical front curb lower
    c.hline(1, 29, 29, cn[0])  # base shadow line
    # Mitered stone block joints on curb frame & front vertical face
    c.vline(15, 2, 4, cn[2])
    c.vline(15, 24, 28, cn[1])
    c.vline(8, 26, 28, cn[1])
    c.vline(22, 26, 28, cn[1])
    c.hline(2, 3, 14, cn[2])
    c.hline(27, 28, 14, cn[2])

    # --- Recessed Dark Cast-Iron Geometric Grate (x=4..26, y=6..23) ---
    c.hline(4, 26, 6, ku[0])
    c.vline(4, 6, 23, ku[0])
    c.rect(5, 6, 26, 23, ku[2])

    # Outer iron frame & quadrant split seams (x=15, y=14)
    c.frame(5, 6, 26, 23, ku[3])
    c.vline(15, 6, 23, ku[0])
    c.vline(16, 6, 23, ku[4])
    c.hline(5, 26, 14, ku[0])
    c.hline(5, 26, 15, ku[4])

    # Concentric geometric drainage slots in each of the 4 quadrants
    # Outer rectangular slot ring
    for x in range(7, 25):
        if x not in (14, 15, 16, 17):
            c.set(x, 8, ku[0])
            c.set(x, 9, ku[4])
            c.set(x, 21, ku[0])
            c.set(x, 22, ku[4])
    for y in range(8, 22):
        if y not in (13, 14, 15, 16):
            c.set(7, y, ku[0])
            c.set(8, y, ku[3])
            c.set(23, y, ku[0])
            c.set(24, y, ku[4])

    # Inner radial/rectangular drainage slots around central collar
    for x in (9, 10, 21, 22):
        for y in (10, 12, 17, 19):
            c.set(x, y, ku[0])
            c.set(x, y + 1, ku[3])

    # 8 Stainless hex bolts fastening the 4 grate quadrants
    bolts = [(6, 7), (13, 7), (18, 7), (25, 7), (6, 22), (13, 22), (18, 22), (25, 22)]
    for bx, by in bolts:
        c.set(bx, by, st[5])

    # --- Central Circular/Octagonal Tree-Pit Opening (x=11..20, y=10..19) ---
    # Raised cast-iron inner protective collar ring
    c.ellipse(10, 9, 21, 20, ku[4])
    c.ellipse(11, 10, 20, 19, ku[0])
    # 2px visible vertical north inner iron collar wall (y=10..11) dropping down into recessed soil!
    c.hline(13, 18, 10, ku[2])
    c.hline(12, 19, 11, ku[1])
    # Recessed dark moist tree-pit soil (y=12..18)
    for y in range(12, 19):
        for x in range(12, 20):
            if ((x - 15.5) / 4.2) ** 2 + ((y - 15.0) / 3.8) ** 2 <= 1.0:
                if y == 12:
                    c.set(x, y, so[0])  # collar cast shadow on soil
                elif (x + y) % 3 == 0:
                    c.set(x, y, so[3])
                elif (x * 3 + y) % 4 == 0:
                    c.set(x, y, so[1])
                else:
                    c.set(x, y, so[2])

    # Tiny green clover sprout peeking inside the soil pit!
    c.set(13, 16, fo[5])
    c.set(14, 16, fo[4])
    c.set(13, 17, fo[3])

    # Two fallen golden ginkgo leaves resting on the dark iron grate
    c.set(8, 10, yl[5])
    c.set(9, 10, yl[4])
    c.set(21, 19, yl[5])
    c.set(22, 19, og[4])

    return c.img


GENERATORS = {
    "mo2k-c13-alley-flower-pot": gen_alley_flower_pot,
    "mo2k-c13-parking-no-cone": gen_parking_no_cone,
    "mo2k-c13-bottle-crates-al": gen_bottle_crates_al,
    "mo2k-c13-folding-stool-al": gen_folding_stool_al,
    "mo2k-c13-milk-box-wall": gen_milk_box_wall,
    "mo2k-c13-delivery-helmet": gen_delivery_helmet,
    "mo2k-c13-street-cat-bowl": gen_street_cat_bowl,
    "mo2k-c13-graffiti-elec-bx": gen_graffiti_elec_bx,
    "mo2k-c13-puddle-cone-wet": gen_puddle_cone_wet,
    "mo2k-c13-street-tree-grt": gen_street_tree_grt,
}


def build_preview_4x(items: list[dict]) -> None:
    cols = 5
    rows = 2
    card_w = 220
    card_h = 224
    pad = 16
    header_h = 40

    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg = (30, 32, 42, 255)
    card_bg = (40, 43, 56, 255)
    card_border = (68, 73, 92, 255)
    chk_a = (50, 54, 68, 255)
    chk_b = (44, 48, 61, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad, 13),
        "Modern Objects 2000 - c13_b10 (4x QA Sheet | fable-city | pv=0 av=0 black=0)",
        fill=(230, 232, 240, 255),
    )

    for idx, item in enumerate(items):
        col = idx % cols
        row = idx // cols
        cx = pad + col * (card_w + pad)
        cy = header_h + pad + row * (card_h + pad)
        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=card_bg, outline=card_border)

        sprite = Image.open(PIECES_DIR / f"{item['id']}.png").convert("RGBA")
        up = sprite.resize((sprite.width * 4, sprite.height * 4), Image.Resampling.NEAREST)

        # Center 4x sprite inside upper card area with 16px-tile (64px at 4x) subtle checkerboard
        ox = cx + (card_w - up.width) // 2
        oy = cy + (172 - up.height) // 2
        for ty in range(item["h"]):
            for tx in range(item["w"]):
                cfill = chk_a if (tx + ty) % 2 == 0 else chk_b
                draw.rectangle(
                    [ox + tx * 64, oy + ty * 64, ox + (tx + 1) * 64 - 1, oy + (ty + 1) * 64 - 1],
                    fill=cfill,
                )
        # Left 4px-unit pixel ruler ticks (every 4 source px = 16 sheet px)
        for py in range(0, sprite.height + 1, 4):
            ry = oy + py * 4
            tick_col = (130, 210, 175, 255) if py % 16 == 0 else (110, 118, 140, 255)
            w_tick = 5 if py % 16 == 0 else 3
            draw.line([ox - 6, ry, ox - 6 + w_tick, ry], fill=tick_col)

        sheet.alpha_composite(up, (ox, oy))

        short_id = item["id"].replace("mo2k-c13-", "")
        fc = item["formClass"]
        fc_col = (120, 214, 156, 255) if fc == "A" else ((130, 180, 240, 255) if fc == "B" else (232, 198, 116, 255))
        draw.text((cx + 10, cy + card_h - 38), short_id, fill=(235, 238, 245, 255))
        draw.text(
            (cx + 10, cy + card_h - 21),
            f"{item['w']}x{item['h']} ({sprite.width}x{sprite.height}px)  Class {fc}",
            fill=fc_col,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_items = catalog["batches"]["c13_b10"]["items"]

    for item in batch_items:
        iid = item["id"]
        fn = GENERATORS[iid]
        img = fn()
        expected = (item["w"] * 16, item["h"] * 16)
        assert img.size == expected, f"{iid}: expected {expected}, got {img.size}"
        out_path = PIECES_DIR / f"{iid}.png"
        img.save(out_path)
        print(f"Generated {out_path.name} ({img.width}x{img.height})")

    build_preview_4x(batch_items)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
