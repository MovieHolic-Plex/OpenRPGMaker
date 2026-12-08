#!/usr/bin/env python3
"""
Modern Objects 2000 — Category 20 (c20_urban_nature_life), Batch c20_b06
반려동물(강아지·고양이) 용품·놀이터·하우스 10종
1-Pass Blank-Slate Pixel Art Generator (fable-city.json 100% locked, binary alpha, no #000000)
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    assert rgb != (0, 0, 0), "Pure black #000000 is forbidden"
    return (rgb[0], rgb[1], rgb[2], 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]):
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int], empty_only: bool = False
    ):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    if empty_only:
                        self.set_if_empty(x, y, c)
                    else:
                        self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ---------------------------------------------------------------------------
# 1. mo2k-c20-cat-tower-wood (2x3 = 32x48, Form-Class C)
# Cozy birch-wood multi-level indoor cat tree tower with sisal scratching posts,
# clear acrylic bowl hammock, and plush cream condo cube.
# ---------------------------------------------------------------------------
def gen_cat_tower_wood() -> Image.Image:
    cv = Canvas(32, 48)
    ced = P["cedar"]
    wd = P["wood"]
    cr = P["cream"]
    st = P["straw"]
    gl = P["glass"]
    wh = P["white"]
    pk = P["pink"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(4, 44, 28, 46, sh)
    cv.hline(6, 27, 47, sh)
    cv.ellipse_fill(25.5, 29.0, 4.2, 1.8, sh, empty_only=True)

    # Base birch platform (x=3..26, y=39..45): 4px 3/4 top + 2px front thickness
    cv.rect(4, 39, 25, 43, ced[5])
    cv.hline(4, 25, 39, ced[2])
    cv.vline(3, 40, 44, ced[1])
    cv.vline(26, 40, 44, ced[1])
    for gx, gy in [(6, 41), (7, 41), (18, 40), (19, 40), (21, 42)]:
        cv.set(gx, gy, ced[4])
    cv.hline(4, 25, 42, ced[6])  # bright 3/4 front lip
    cv.hline(4, 25, 43, ced[3])  # front thickness upper
    cv.hline(4, 25, 44, ced[2])  # front thickness lower
    cv.hline(4, 25, 45, ced[0])  # bottom outline

    # Tall right sisal scratching post (x=18..21, y=14..41) cleanly left of acrylic bowl!
    for y in range(14, 42):
        rope_row = y % 2 == 0
        cv.set(18, y, st[1])
        cv.set(19, y, st[5] if rope_row else st[4])
        cv.set(20, y, st[4] if rope_row else st[3])
        cv.set(21, y, st[1] if rope_row else st[0])
    cv.hline(18, 21, 41, ced[3])

    # Level 1 Plush Cream Condo Cube (x=4..17, y=24..41) — volumetric cozy box
    # 5px 3/4 top face (y=24..28)
    cv.rect(5, 25, 16, 28, cr[5])
    cv.hline(5, 16, 24, cr[1])
    for fx, fy in [(6, 26), (9, 25), (12, 27), (14, 26), (7, 27)]:
        cv.set(fx, fy, cr[6])
    cv.hline(5, 16, 28, cr[6])  # front plush top edge
    cv.hline(5, 16, 29, cr[2])  # eave crease
    # Front face of condo cube (y=30..40)
    cv.rect(5, 30, 16, 40, cr[4])
    cv.vline(15, 30, 40, cr[3])
    cv.vline(16, 30, 40, cr[2])
    cv.vline(4, 25, 40, cr[1])
    cv.vline(17, 25, 40, cr[0])
    cv.hline(5, 16, 41, cr[1])
    cv.vline(5, 30, 40, ced[5])
    cv.vline(16, 30, 40, ced[4])

    # Cute cat-ear arched condo doorway (x=8..13, y=32..40)
    cv.rect(8, 33, 13, 40, wd[0])
    cv.hline(9, 12, 32, wd[0])
    cv.set(8, 31, wd[0])
    cv.set(8, 32, wd[0])
    cv.set(9, 31, cr[2])
    cv.set(13, 31, wd[0])
    cv.set(13, 32, wd[0])
    cv.set(12, 31, cr[2])
    # Warm pink plush cushion inside condo doorway
    cv.hline(9, 12, 38, pk[4])
    cv.hline(8, 13, 39, pk[3])
    cv.hline(8, 13, 40, pk[2])
    cv.set(10, 38, pk[5])
    cv.set(11, 38, pk[5])

    # Clear Acrylic Space-Capsule Bowl Hammock cantilevered right from post collar (x=18..30, y=19..28)
    cv.rect(18, 20, 22, 22, ced[5])
    cv.hline(18, 21, 20, ced[6])
    cv.hline(18, 21, 22, ced[3])
    # Acrylic transparent-look hemisphere dome below wooden ring (center x=25.0)
    cv.ellipse_fill(25.0, 23.8, 4.8, 4.0, gl[4])
    cv.ellipse_fill(25.0, 23.5, 3.8, 3.0, gl[5])
    for x in range(20, 31):
        dx = (x - 25.0) / 5.3
        if abs(dx) <= 1.0:
            dy = int(round(1.7 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            cv.set(x, 21 - dy, ced[2])
            cv.set(x, 21 - dy + 1, ced[6])
            cv.set(x, 21 + dy, ced[5])
            cv.set(x, 21 + dy + 1, ced[2])
    cv.hline(22, 28, 21, gl[3])
    cv.hline(23, 27, 22, gl[4])
    cv.set(22, 25, wh[6])
    cv.set(23, 26, wh[6])
    cv.set(24, 26, gl[6])
    cv.set(27, 24, gl[6])
    for bx, by in [
        (21, 24), (21, 25), (22, 26), (23, 27), (24, 28),
        (25, 28), (26, 28), (27, 27), (28, 26), (29, 25), (29, 24)
    ]:
        cv.set(bx, by, gl[2])

    # Mid-right birch step platform above right post (x=16..27, y=9..14)
    cv.rect(17, 10, 26, 12, ced[5])
    cv.hline(17, 26, 9, ced[1])
    cv.hline(17, 26, 12, ced[6])
    cv.hline(17, 26, 13, ced[3])
    cv.hline(17, 26, 14, ced[1])
    cv.vline(16, 10, 13, ced[1])
    cv.vline(27, 10, 13, ced[1])
    cv.hline(18, 25, 11, P["midori"][5])
    cv.hline(19, 24, 10, P["midori"][6])

    # Upper-left sisal scratching post rising from condo cube (x=8..12, y=10..25)
    for y in range(10, 26):
        rope_row = y % 2 == 1
        cv.set(8, y, st[1])
        cv.set(9, y, st[5] if rope_row else st[4])
        cv.set(10, y, st[4] if rope_row else st[3])
        cv.set(11, y, st[3] if rope_row else st[2])
        cv.set(12, y, st[0])

    # Level 3 Top Cozy Birch Lookout Perch with Plush Bolster Bed (x=3..18, y=2..10)
    cv.rect(4, 3, 17, 7, cr[5])
    cv.hline(5, 16, 2, cr[1])
    cv.vline(3, 3, 9, ced[1])
    cv.vline(18, 3, 9, ced[1])
    cv.rect(6, 4, 15, 6, cr[4])
    cv.hline(6, 15, 4, cr[3])
    cv.hline(5, 16, 3, cr[6])
    cv.hline(4, 17, 7, cr[6])
    cv.hline(4, 17, 8, ced[5])
    cv.hline(4, 17, 9, ced[3])
    cv.hline(4, 17, 10, ced[1])

    # Dangling pom-pom string toy under top perch (x=14..16, y=11..18)
    cv.vline(15, 11, 15, st[2])
    cv.rect(14, 16, 16, 18, pk[4])
    cv.set(14, 16, pk[5])
    cv.set(15, 16, wh[6])
    cv.set(16, 18, pk[2])

    # Tiny mouse toy on lower-right base platform (x=22..25, y=39..41)
    cv.rect(22, 40, 24, 41, P["coolwhite"][4])
    cv.set(22, 40, P["coolwhite"][5])
    cv.set(21, 41, pk[4])
    cv.set(25, 41, pk[3])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c20-dog-house-yard (2x2 = 32x32, Form-Class A)
# Charming warm-cedar pitched-roof outdoor doghouse with bone nameplate,
# plush cushion inside, and twin stainless food/water bowls.
# ---------------------------------------------------------------------------
def gen_dog_house_yard() -> Image.Image:
    cv = Canvas(32, 32)
    ced = P["cedar"]
    fw = P["floorwood"]
    dw = P["darkwood"]
    rt = P["rooftile"]
    br = P["brick"]
    cr = P["cream"]
    bl = P["blue"]
    stl = P["steel"]
    gl = P["glass"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(3, 27, 23, 30, sh)
    cv.rect(21, 22, 30, 30, sh)

    # Doghouse wooden deck base plinth (x=2..21, y=26..28)
    cv.rect(3, 26, 20, 27, ced[4])
    cv.hline(3, 20, 26, ced[5])
    cv.hline(2, 21, 28, dw[1])
    cv.vline(2, 26, 28, dw[1])
    cv.vline(21, 26, 28, dw[1])

    # Front warm-cedar plank wall (x=3..20, y=11..26)
    cv.rect(3, 11, 20, 25, ced[4])
    for py in [14, 17, 20, 23]:
        cv.hline(4, 19, py, ced[2])
        cv.hline(4, 19, py + 1, ced[5])
    cv.vline(3, 11, 26, dw[1])
    cv.vline(4, 12, 25, ced[6])
    cv.vline(19, 12, 25, ced[3])
    cv.vline(20, 11, 26, dw[0])

    # Eave shadow directly under overhanging roof
    cv.hline(4, 19, 11, dw[2])
    cv.hline(4, 19, 12, ced[2])

    # Volumetric Class-A 3/4 Pitched Shingle Roof (x=1..22, y=2..11 -> 10px deep 3/4 roof!)
    cv.rect(2, 3, 21, 10, br[4])
    cv.hline(2, 21, 2, br[1])
    cv.hline(2, 21, 3, rt[5])
    cv.hline(2, 21, 4, br[5])
    for sy, off in [(5, 0), (7, 2), (9, 1)]:
        cv.hline(2, 21, sy, br[2])
        for sx in range(3 + off, 21, 4):
            cv.set(sx, sy - 1, br[3])
            cv.set(sx, sy + 1, rt[4])
    cv.vline(1, 3, 10, br[0])
    cv.vline(2, 3, 10, ced[5])
    cv.vline(21, 3, 10, ced[3])
    cv.vline(22, 3, 10, br[0])
    cv.hline(2, 21, 10, ced[6])
    cv.hline(2, 21, 11, br[1])

    # Central front gable pediment framing the nameplate
    for dy, span in enumerate([1, 2, 4, 5, 6]):
        gy = 6 + dy
        gx1 = 11 - span + 1
        gx2 = 12 + span - 1
        if gy <= 10:
            cv.hline(gx1, gx2, gy, ced[4] if dy > 1 else ced[3])
        cv.set(gx1 - 1, gy, ced[6])
        cv.set(gx2 + 1, gy, ced[5])
        cv.set(gx1 - 1, gy - 1, br[1])
        cv.set(gx2 + 1, gy - 1, br[1])

    # Cute Cream Bone Nameplate above doorway (x=8..15, y=11..14)
    cv.rect(9, 12, 14, 13, cr[6])
    for bx in [8, 15]:
        cv.set(bx, 11, cr[6])
        cv.set(bx, 12, cr[5])
        cv.set(bx, 13, cr[5])
        cv.set(bx, 14, cr[4])
    cv.set(11, 12, P["red"][3])
    cv.set(12, 12, P["red"][4])

    # Arched Doghouse Doorway (x=7..16, y=15..26)
    cv.rect(8, 16, 15, 25, dw[0])
    cv.hline(9, 14, 15, dw[0])
    cv.vline(7, 17, 25, ced[5])
    cv.vline(16, 17, 25, ced[3])
    cv.set(8, 15, ced[5])
    cv.set(15, 15, ced[3])
    cv.hline(9, 14, 14, ced[5])

    # Cozy sky-blue & cream plush dog cushion peeking inside doorway (y=21..25)
    cv.rect(8, 22, 15, 25, bl[4])
    cv.hline(9, 14, 21, bl[5])
    cv.hline(9, 14, 23, cr[5])
    cv.hline(8, 15, 25, bl[2])
    cv.set(10, 22, bl[5])
    cv.set(13, 22, bl[5])

    # Twin Round Stainless Food & Water Bowls on teal spill mat (x=22..30, y=19..29)
    cv.rect(22, 20, 29, 28, P["teal"][2])
    cv.hline(23, 28, 19, P["teal"][3])
    cv.hline(22, 29, 29, P["teal"][0])
    cv.vline(30, 20, 28, P["teal"][0])

    # Helper for rounded 3/4 stainless bowl
    def draw_round_bowl(yc: int, is_water: bool):
        cv.hline(24, 27, yc - 2, stl[1])
        cv.hline(24, 27, yc - 1, stl[6])
        cv.vline(23, yc - 1, yc + 1, stl[1])
        cv.vline(28, yc - 1, yc + 1, stl[1])
        cv.hline(24, 27, yc + 1, stl[5])
        cv.hline(24, 27, yc + 2, stl[2])
        if is_water:
            cv.hline(24, 27, yc, gl[5])
            cv.set(25, yc, gl[6])
            cv.set(26, yc, P["white"][6])
        else:
            cv.hline(24, 27, yc, fw[3])
            cv.set(25, yc - 1, fw[4])
            cv.set(26, yc, fw[5])

    draw_round_bowl(20, is_water=False)
    draw_round_bowl(25, is_water=True)

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c20-pet-bed-toys (2x1 = 32x16, Form-Class C)
# Cozy checkered plush round dog bed nestled beside a woven basket
# overflowing with yellow tennis ball, rope bone, and squeaky toy.
# ---------------------------------------------------------------------------
def gen_pet_bed_toys() -> Image.Image:
    cv = Canvas(32, 16)
    nv = P["navy"]
    cr = P["cream"]
    ak = P["aka"]
    st = P["straw"]
    ced = P["cedar"]
    yl = P["yellow"]
    pk = P["pink"]
    wh = P["white"]
    bl = P["blue"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.ellipse_fill(10.5, 11.0, 9.5, 4.2, sh)
    cv.ellipse_fill(25.5, 11.5, 5.2, 3.5, sh)

    # Left: Cozy Round Plush Bolster Dog Bed (x=1..19, y=2..14)
    cv.ellipse_fill(10.0, 8.2, 9.0, 5.8, nv[0])
    cv.ellipse_fill(10.0, 7.8, 8.2, 5.0, nv[3])
    cv.ellipse_fill(9.6, 7.2, 7.6, 4.3, nv[4])

    # Inner checkered gingham sleeping cushion (x=4..16, y=4..10)
    for y in range(4, 11):
        for x in range(4, 17):
            dx = (x - 10.0) / 6.3
            dy = (y - 7.3) / 3.2
            if dx * dx + dy * dy <= 1.0:
                gx = (x // 2) % 2
                gy = (y // 2) % 2
                if gx == 0 and gy == 0:
                    c = cr[6]
                elif gx != gy:
                    c = ak[5]
                else:
                    c = ak[3]
                if y == 4 or (y == 5 and abs(x - 10) > 3):
                    c = cr[3] if (gx == 0 and gy == 0) else ak[2]
                cv.set(x, y, c)

    for x in range(5, 16):
        cv.set(x, 3 if 7 <= x <= 13 else 4, cr[5] if x % 2 == 0 else nv[4])
    for x in range(4, 17):
        if 8 <= x <= 12:
            cv.set(x, 11, cr[5])
            cv.set(x, 12, nv[3])
            cv.set(x, 13, nv[1])
        else:
            cv.set(x, 10, nv[4])
            cv.set(x, 11, nv[3])
            cv.set(x, 12, nv[2])
            cv.set(x, 13, nv[0])

    # Right: Woven Seagrass/Wicker Toy Basket (x=20..30, y=4..14)
    # Dark interior hollow of basket rim (y=4..6)
    cv.rect(21, 5, 29, 6, st[0])
    cv.hline(21, 29, 4, st[1])
    for y in range(7, 14):
        x_pad = 1 if y >= 12 else 0
        for x in range(20 + x_pad, 31 - x_pad):
            if x == 20 + x_pad or x == 30 - x_pad or y == 13:
                cv.set(x, y, st[0])
            else:
                weave = (x + y) % 2 == 0
                shade = 1 if x >= 27 else 0
                base = st[4 - shade] if weave else ced[4 - shade]
                if y == 7:
                    base = st[5]  # bright front braided rim
                cv.set(x, y, base)

    # Overflowing Pet Toys inside & spilling out!
    # 1) Bright Yellow Tennis Ball (x=20..23, y=2..6)
    cv.rect(21, 3, 23, 5, yl[4])
    cv.set(21, 2, yl[2])
    cv.set(22, 2, yl[5])
    cv.set(20, 3, yl[2])
    cv.set(20, 4, yl[4])
    cv.set(23, 4, yl[3])
    cv.set(21, 4, wh[6])
    cv.set(22, 3, wh[6])
    cv.set(22, 5, wh[6])

    # 2) Braided Cotton Rope Bone sticking out top-right (x=26..30, y=1..6)
    cv.set(28, 1, cr[2])
    cv.set(29, 1, cr[6])
    cv.set(28, 2, cr[6])
    cv.set(29, 2, bl[4])
    cv.set(30, 2, cr[5])
    cv.set(27, 3, bl[4])
    cv.set(28, 3, cr[5])
    cv.set(26, 4, cr[6])
    cv.set(27, 4, bl[3])
    cv.set(26, 5, cr[5])
    cv.set(27, 5, cr[4])

    # 3) Coral-Pink Squeaky Toy nestled center of basket (x=23..26, y=4..6)
    cv.rect(23, 4, 25, 6, pk[4])
    cv.set(24, 4, pk[5])
    cv.set(24, 5, P["ink"][0])
    cv.set(25, 5, P["orange"][4])

    # Tiny stray mint chew ball on floor between bed and basket (x=18..19, y=12..13)
    cv.set(18, 12, P["teal"][5])
    cv.set(19, 12, P["teal"][3])
    cv.set(18, 13, P["teal"][2])
    cv.set(19, 13, P["teal"][1])

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c20-cat-litter-cab (2x2 = 32x32, Form-Class A)
# Sleek white globe-style automatic smart cat litter box paired with a
# corrugated cardboard sofa-shaped cat scratcher.
# ---------------------------------------------------------------------------
def gen_cat_litter_cab() -> Image.Image:
    cv = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    tl = P["teal"]
    stl = P["steel"]
    ced = P["cedar"]
    st = P["straw"]
    sh = P["pavement"][1]

    # Grounded drop shadows
    cv.rect(2, 26, 18, 30, sh)
    cv.rect(17, 25, 31, 29, sh)

    # --- Left: Sleek White Globe Automatic Smart Cat Litter Box (x=1..18, y=2..29) ---
    cv.rect(3, 19, 16, 26, wh[5])
    cv.vline(14, 19, 26, cw[4])
    cv.vline(15, 19, 26, cw[3])
    cv.vline(2, 19, 26, cw[1])
    cv.vline(16, 19, 26, cw[0])
    cv.hline(3, 15, 27, cw[0])
    cv.hline(4, 15, 21, cw[2])
    cv.rect(6, 19, 13, 20, kr[2])
    cv.set(7, 19, tl[5])
    cv.set(9, 19, P["green"][4])
    cv.set(11, 19, wh[6])
    cv.hline(7, 12, 24, cw[2])
    cv.hline(7, 12, 25, wh[6])

    # Projecting ribbed gray litter-trapping step mat (x=5..14, y=26..29)
    cv.rect(5, 26, 14, 28, stl[4])
    cv.hline(5, 14, 26, stl[5])
    cv.hline(6, 13, 27, stl[2])
    cv.hline(6, 13, 28, stl[4])
    cv.hline(5, 14, 29, stl[1])
    cv.vline(4, 26, 28, stl[1])
    cv.vline(15, 26, 28, stl[1])

    # Upper Volumetric 3/4 White Globe Drum (center ~ 9.5, 10.8, rx=8.2, ry=8.8)
    for y in range(2, 21):
        for x in range(1, 19):
            dx = (x - 9.5) / 8.2
            dy = (y - 10.8) / 8.8
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.80:
                    c = cw[1] if dx < 0.2 else cw[0]
                else:
                    light = -0.45 * dx - 0.65 * dy
                    if light > 0.32:
                        c = wh[6]
                    elif light > 0.02:
                        c = wh[5]
                    elif light > -0.25:
                        c = cw[4]
                    else:
                        c = cw[3]
                cv.set(x, y, c)

    # 3/4 Top Hood Vent & Seam Contour on top dome (y=4..7) showing 3D curvature!
    cv.hline(7, 12, 4, cw[3])
    cv.hline(6, 13, 6, wh[6])
    for sx, sy in [(3, 7), (4, 6), (5, 5), (14, 5), (15, 6), (16, 7)]:
        if cv.get(sx, sy)[3] == 255:
            cv.set(sx, sy, cw[3])

    # Circular Entry Portal on front-lower 3/4 face (center ~ 9.5, 12.6, rx=4.8, ry=4.5)
    cv.ellipse_fill(9.5, 12.6, 5.0, 4.7, tl[3])
    cv.ellipse_fill(9.5, 12.6, 4.1, 3.8, kr[1])
    for y in range(13, 17):
        for x in range(6, 14):
            dx = (x - 9.5) / 3.9
            dy = (y - 12.6) / 3.6
            if dx * dx + dy * dy <= 0.95:
                c = P["stone"][5] if (x + y) % 3 != 0 else P["stone"][4]
                if y == 13:
                    c = P["stone"][6]
                cv.set(x, y, c)

    # --- Right: Corrugated Cardboard Sofa-Shaped Cat Scratcher (x=18..30, y=16..28) ---
    # 3/4 Raised Backrest (y=16..19) + Rolled Armrests + Dipped U-Curve Lounging Seat!
    cv.rect(19, 16, 29, 19, ced[5])
    cv.hline(19, 29, 16, ced[1])
    cv.hline(19, 29, 17, ced[6])  # 3/4 backrest top
    cv.hline(20, 28, 18, ced[3])  # backrest inner crease
    # Lounging dipped seat deck (x=20..28, y=19..22)
    cv.rect(20, 19, 28, 22, st[4])
    cv.rect(22, 20, 26, 22, st[5])  # smooth center U-dip
    # Rolled left & right sofa armrests (x=18..20 and x=28..30)
    cv.rect(18, 18, 20, 22, ced[6])
    cv.hline(18, 20, 17, ced[2])
    cv.rect(28, 18, 30, 22, ced[5])
    cv.hline(28, 30, 17, ced[2])
    cv.vline(18, 18, 27, ced[1])
    cv.vline(30, 18, 27, ced[0])
    # Sprinkle of green catnip herbs on scratcher seat!
    cv.set(23, 21, P["foliage"][5])
    cv.set(25, 21, P["foliage"][4])

    # Front corrugated cardboard layered face with curved sofa dip (x=19..29, y=22..27)
    for x in range(19, 30):
        lip_y = 23 if 22 <= x <= 26 else 22
        cv.set(x, lip_y, ced[6])
        for y in range(lip_y + 1, 28):
            c = ced[4] if (x + y) % 2 == 0 else ced[2]
            cv.set(x, y, c)
    cv.hline(18, 30, 28, ced[0])
    # Cute white cat-paw emblem on center front
    cv.set(24, 26, wh[6])
    cv.set(23, 25, wh[5])
    cv.set(24, 25, wh[6])
    cv.set(25, 25, wh[5])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c20-pet-feeder-auto (2x2 = 32x32, Form-Class A)
# Clean white-and-mint smart Wi-Fi timed pet kibble dispenser beside a
# glowing bubbling flower-top pet water fountain.
# ---------------------------------------------------------------------------
def gen_pet_feeder_auto() -> Image.Image:
    cv = Canvas(32, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    kr = P["kuro"]
    fw = P["floorwood"]
    stl = P["steel"]
    gl = P["glass"]
    yl = P["yellow"]
    bl = P["blue"]
    sh = P["pavement"][1]

    # Grounded drop shadows
    cv.rect(2, 26, 16, 30, sh)
    cv.rect(17, 25, 30, 30, sh)

    # --- Left: White-and-Mint Smart Wi-Fi Pet Kibble Dispenser (x=2..15, y=2..29) ---
    # Form-Class A 5px 3/4 Top Lid (x=2..15, y=2..7)
    cv.rect(3, 3, 14, 7, tl[5])
    cv.hline(3, 14, 2, tl[1])
    cv.vline(2, 3, 24, cw[1])
    cv.vline(15, 3, 24, cw[0])
    cv.rect(6, 4, 11, 5, wh[6])
    cv.hline(3, 14, 7, tl[5])
    cv.hline(3, 14, 6, wh[6])
    cv.hline(3, 14, 8, tl[2])

    # Smoked translucent kibble hopper window section (x=3..14, y=9..14)
    cv.rect(3, 9, 14, 14, wh[5])
    cv.vline(14, 9, 24, cw[3])
    cv.rect(4, 9, 13, 11, kr[3])
    cv.set(5, 10, cw[4])
    cv.set(6, 9, cw[5])
    for y in range(11, 15):
        for x in range(4, 14):
            if y == 11 and x in (4, 12, 13):
                continue
            c = fw[4] if (x + y) % 2 == 0 else fw[3]
            if (x * 3 + y) % 5 == 0:
                c = fw[5]
            cv.set(x, y, c)
    cv.hline(4, 13, 14, kr[1])

    # Lower Clean White Smart Dispenser Body (x=3..14, y=15..24)
    cv.rect(3, 15, 13, 24, wh[5])
    cv.vline(3, 15, 24, wh[6])
    cv.hline(3, 14, 15, tl[4])
    # Tiny HD pet-cam lens above OLED timer display!
    cv.set(8, 16, kr[0])
    cv.set(9, 16, gl[5])
    # Smart Wi-Fi OLED display (x=6..11, y=18..20)
    cv.rect(6, 18, 11, 20, kr[1])
    cv.set(7, 19, tl[5])
    cv.set(9, 19, wh[6])
    cv.set(10, 19, P["green"][4])
    cv.rect(7, 22, 10, 23, kr[2])

    # Projecting Stainless Kibble Bowl Tray in front (x=3..14, y=24..29)
    cv.rect(3, 24, 14, 28, wh[4])
    cv.vline(2, 25, 28, cw[1])
    cv.vline(15, 25, 28, cw[0])
    cv.hline(3, 14, 29, cw[0])
    cv.rect(4, 24, 13, 27, stl[5])
    cv.hline(5, 12, 24, stl[2])
    cv.hline(5, 12, 25, fw[4])
    cv.hline(6, 11, 26, fw[3])
    cv.set(7, 25, fw[5])
    cv.set(10, 25, fw[5])
    cv.hline(4, 13, 27, stl[6])

    # --- Right: Glowing Bubbling Flower-Top Pet Water Fountain (x=17..30, y=11..29) ---
    # Form-Class A 6px deep 3/4 Top Water Basin (x=17..30, y=12..18)
    cv.rect(18, 12, 29, 18, tl[4])
    cv.hline(18, 29, 11, tl[1])
    cv.vline(17, 12, 27, cw[1])
    cv.vline(30, 12, 27, cw[0])
    # Shimmering circulating cyan water pool on top deck (x=19..28, y=13..17)
    cv.rect(19, 13, 28, 17, gl[5])
    cv.hline(20, 27, 14, gl[6])
    cv.hline(20, 27, 16, tl[5])
    cv.hline(18, 29, 18, wh[6])  # bright 3/4 front rim lip
    cv.hline(18, 29, 19, cw[3])  # eave shadow

    # Adorable Daisy Flower Fountain Spout seated in center of basin (x=21..26, y=11..16)
    cv.vline(23, 14, 16, P["green"][4])
    cv.vline(24, 14, 16, P["green"][3])
    for px, py in [(22, 12), (23, 11), (24, 11), (25, 12), (21, 13), (26, 13), (22, 14), (25, 14)]:
        cv.set(px, py, wh[6])
    cv.rect(23, 12, 24, 13, yl[4])
    cv.set(23, 12, yl[5])
    # Concentric sparkling water ripples around flower stem!
    for rx, ry in [(20, 15), (27, 15), (21, 16), (26, 16), (22, 17), (25, 17)]:
        cv.set(rx, ry, wh[6])

    # Clean White Lower Fountain Tank Body (x=18..29, y=20..27)
    cv.rect(18, 20, 29, 27, wh[5])
    cv.vline(18, 20, 27, wh[6])
    cv.vline(28, 20, 27, cw[4])
    cv.vline(29, 20, 27, cw[3])
    cv.hline(18, 29, 28, cw[0])

    # Glowing Luminous Blue LED Water-Level Window on front face (x=22..25, y=21..26)
    cv.rect(22, 21, 25, 26, bl[2])
    cv.rect(23, 22, 24, 25, bl[5])
    cv.set(23, 22, gl[6])
    cv.set(23, 23, wh[6])
    cv.set(24, 24, gl[5])
    cv.vline(21, 22, 25, cw[4])
    cv.vline(26, 22, 25, cw[4])

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c20-pet-stroller-pk (2x2 = 32x32, Form-Class C)
# Trendy Korean neighborhood cream-and-navy pet stroller buggy (개모차) with
# breathable mesh canopy window and cup-holder handlebar.
# True 3/4 Top-Down Volumetric Buggy: 4 clearly offset wheels, twin parallel
# handlebar tubes + cognac leather crossbar, 5px 3/4 carrier rim + domed mesh hood!
# ---------------------------------------------------------------------------
def gen_pet_stroller_pk() -> Image.Image:
    cv = Canvas(32, 32)
    cr = P["cream"]
    nv = P["navy"]
    kr = P["kuro"]
    stl = P["steel"]
    ced = P["cedar"]
    wh = P["white"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(6, 26, 30, 30, sh)
    cv.hline(8, 28, 31, sh)

    def draw_wheel(cx: int, cy: int, r: int, is_near: bool):
        rim = kr[1] if is_near else kr[0]
        tire = kr[2] if is_near else kr[1]
        hub = stl[6] if is_near else stl[4]
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= r * r + 1:
                    if d2 <= 1:
                        cv.set(x, y, hub)
                    elif d2 <= 3 and is_near:
                        cv.set(x, y, stl[4])
                    else:
                        cv.set(x, y, tire if y < cy + r else rim)

    # Far wheels clearly offset up-right for crisp 3/4 depth!
    draw_wheel(14, 24, 2, is_near=False)
    draw_wheel(28, 24, 2, is_near=False)

    # Far handlebar tube & rear strut
    cv.line(6, 5, 12, 13, stl[3])
    cv.line(12, 20, 14, 24, stl[3])
    cv.line(25, 20, 28, 24, stl[3])

    # Undercarriage navy mesh storage basket (x=11..25, y=22..25)
    cv.rect(11, 22, 25, 25, nv[1])
    for x in range(12, 25, 2):
        cv.set(x, 23, nv[2])
        cv.set(x + 1, 24, nv[2])
    cv.rect(15, 23, 17, 24, P["teal"][4])
    cv.rect(20, 23, 21, 24, P["yellow"][4])

    # Near aluminum chassis struts down to foreground wheels
    cv.line(3, 8, 9, 27, kr[1])
    cv.line(4, 8, 10, 27, stl[5])
    cv.line(20, 21, 23, 27, kr[1])
    cv.line(21, 21, 24, 27, stl[5])
    cv.hline(10, 23, 25, stl[4])

    # --- 3/4 Volumetric Pet Bassinet Carrier Tub (x=8..29, y=12..22) ---
    # 5px deep 3/4 Top Interior Opening visible on right/front half (x=16..28, y=12..16)
    cv.hline(16, 27, 11, nv[0])  # far back rim outline
    cv.hline(16, 28, 12, nv[3])  # far navy padded rail
    cv.rect(16, 13, 28, 15, cr[5])  # plush cream inner liner bed seen from 3/4 above!
    cv.rect(22, 13, 27, 15, cr[6])  # plump cream puppy bolster pillow at nose of tub
    cv.set(19, 14, P["orange"][4])  # tiny safety collar tether clip
    # Near front padded rail of carrier (y=16..17)
    cv.hline(9, 28, 16, cr[6])
    cv.hline(8, 29, 17, nv[4])

    # Carrier lower exterior navy-and-cream quilted tub body (x=8..29, y=18..22)
    cv.rect(9, 18, 28, 21, nv[3])
    cv.hline(9, 28, 21, nv[2])
    cv.hline(10, 27, 22, nv[0])
    cv.vline(8, 15, 21, nv[0])
    cv.vline(29, 13, 21, nv[0])
    cv.vline(28, 14, 21, nv[2])
    # Stylish cream quilted side pocket with brass snap button
    cv.rect(13, 18, 20, 20, cr[5])
    cv.hline(13, 20, 18, cr[6])
    cv.set(16, 19, P["yellow"][4])

    # --- 3/4 Volumetric Cream-and-Navy Domed Canopy Hood (x=8..21, y=4..16) ---
    for y in range(4, 17):
        for x in range(8, 22):
            dx = (x - 13.5) / 7.8
            dy = (y - 14.5) / 10.5
            if dx * dx + dy * dy <= 1.0 and y <= 16:
                if dx * dx + dy * dy >= 0.82:
                    c = cr[1] if y > 6 else cr[2]
                elif y <= 8:
                    c = cr[6]  # wide 3/4 sunlit top plane of canopy!
                elif x <= 13:
                    c = cr[5]
                else:
                    c = cr[4]
                cv.set(x, y, c)

    # Parallel 3/4 canopy rib seam across the dome top + navy front trim arch
    cv.line(11, 5, 14, 7, cr[4])
    for ry in range(6, 16):
        rx = 19 if ry < 8 else (20 if ry < 11 else 21)
        cv.set(rx, ry, nv[3])
        cv.set(rx - 1, ry, nv[4])

    # Breathable Charcoal Mesh Canopy Skylight/Window (x=13..19, y=7..14)
    for y in range(7, 15):
        for x in range(13, 19):
            if cv.get(x, y)[3] == 255:
                if x == 13 or y == 7 or y == 14:
                    cv.set(x, y, nv[2])
                else:
                    cv.set(x, y, kr[3] if (x + y) % 2 == 0 else kr[1])

    # --- 3/4 Cognac-Leather Crossbar Handlebar + Cup-Holder with Iced Coffee ---
    # 3/4 diagonal crossbar connecting near grip (2,8) to far grip (6,5)!
    cv.line(2, 8, 6, 5, ced[5])
    cv.line(2, 9, 6, 6, ced[3])
    cv.set(3, 7, ced[6])
    cv.set(4, 6, ced[6])
    # Clip-on Black Cup-Holder + Iced Takeaway Coffee with Green Straw (x=5..7, y=8..13)
    cv.set(6, 8, P["green"][5])
    cv.set(6, 9, P["green"][4])
    cv.rect(5, 10, 7, 10, wh[6])
    cv.rect(5, 11, 7, 13, kr[2])
    cv.set(6, 11, ced[5])

    # Near foreground wheels (lower y=27, bright alloy hubs!)
    draw_wheel(9, 27, 3, is_near=True)
    draw_wheel(23, 27, 3, is_near=True)

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c20-aquarium-planted (3x3 = 48x48, Form-Class A)
# Luminous rimless planted freshwater aquarium on a minimalist white cabinet
# glowing emerald aquatic plants, driftwood, LED light bar, and tiny neon fish.
# ---------------------------------------------------------------------------
def gen_aquarium_planted() -> Image.Image:
    cv = Canvas(48, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    stl = P["steel"]
    gl = P["glass"]
    tl = P["teal"]
    gr = P["green"]
    fl = P["foliage"]
    wd = P["wood"]
    ced = P["cedar"]
    dw = P["darkwood"]
    stn = P["stone"]
    rd = P["red"]
    kr = P["kuro"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(3, 43, 45, 46, sh)
    cv.hline(5, 44, 47, sh)

    # --- Overhead Minimalist ADA Silver LED Light Bar (x=6..41, y=1..9) ---
    cv.hline(8, 39, 1, stl[2])
    cv.hline(8, 39, 2, stl[6])
    cv.hline(8, 39, 3, stl[4])
    cv.hline(9, 38, 4, wh[6])
    for lx in [6, 41]:
        cv.vline(lx, 2, 9, stl[4])
    cv.hline(6, 8, 2, stl[5])
    cv.hline(39, 41, 2, stl[5])
    cv.rect(5, 7, 7, 9, stl[5])
    cv.rect(40, 7, 42, 9, stl[5])

    # --- Rimless Planted Glass Aquarium Tank (x=4..43, y=7..27) ---
    # Form-Class A 6px deep 3/4 Top Water Surface & Crystal Rim (y=7..12)
    cv.hline(4, 43, 7, gl[5])
    cv.rect(5, 8, 42, 11, gl[4])
    cv.hline(6, 41, 8, tl[4])
    cv.hline(7, 40, 9, gl[5])
    cv.hline(6, 41, 10, tl[5])
    cv.hline(5, 42, 11, gl[6])
    for fx, fy, fc in [
        (8, 9, fl[5]), (9, 9, fl[6]), (10, 10, fl[4]),
        (36, 9, fl[6]), (37, 9, fl[5]), (38, 10, fl[5]),
        (18, 9, wh[6]), (19, 9, wh[6]), (27, 10, wh[6]), (28, 10, wh[6]),
        (24, 9, ced[4]), (25, 8, ced[5]),
    ]:
        cv.set(fx, fy, fc)
    cv.hline(4, 43, 12, wh[6])

    # Luminous Underwater Aquascape Interior (x=5..42, y=13..26)
    # Rich royal-aqua mid-water tone so glowing Neon Tetras sparkle with high contrast!
    for y in range(13, 27):
        for x in range(5, 43):
            depth = (y - 13) / 13.0
            if depth < 0.25:
                c = gl[3] if 15 <= x <= 32 else tl[3]
            elif depth < 0.65:
                c = gl[2] if 15 <= x <= 32 else tl[2]
            else:
                c = gl[1]
            cv.set(x, y, c)

    # Background Emerald Stem Plants on Left (x=6..16) & Right (x=33..41)
    left_stems = [
        (6, 14), (7, 13), (8, 15), (9, 13), (10, 14),
        (11, 13), (12, 15), (13, 14), (14, 16), (15, 15)
    ]
    for sx, top_y in left_stems:
        for y in range(top_y, 24):
            shade = gr[5] if (y == top_y or (sx + y) % 3 == 0) else (gr[4] if y < 18 else gr[2])
            if sx % 2 == 0 and y % 2 == 1:
                shade = fl[5] if y < 17 else fl[3]
            cv.set(sx, y, shade)

    right_stems = [
        (33, 16), (34, 14), (35, 16), (36, 13),
        (37, 14), (38, 13), (39, 15), (40, 14), (41, 15)
    ]
    for sx, top_y in right_stems:
        for y in range(top_y, 24):
            shade = fl[6] if y == top_y else (gr[4] if (sx + y) % 2 == 0 else fl[4])
            if y >= 20:
                shade = gr[2]
            cv.set(sx, y, shade)

    # Vivid Red Rotala / Ludwigia accent bush off-center right (x=28..32, y=15..22)
    for rx, top_y in [(28, 17), (29, 15), (30, 16), (31, 15), (32, 17)]:
        for y in range(top_y, 23):
            c = rd[5] if y == top_y else (rd[4] if (rx + y) % 2 == 0 else rd[3])
            if y >= 21:
                c = rd[2]
            cv.set(rx, y, c)

    # Seiryu Grey Hardscape Rocks framing center river path
    for rx, ry, rc in [
        (13, 21, stn[4]), (14, 20, stn[5]), (15, 20, stn[6]), (16, 21, stn[3]),
        (13, 22, stn[3]), (14, 21, stn[4]), (15, 21, stn[4]), (16, 22, stn[2]), (17, 22, stn[4]),
        (28, 21, stn[5]), (29, 20, stn[6]), (30, 21, stn[4]), (31, 22, stn[3]),
        (28, 22, stn[3]), (29, 21, stn[4]), (30, 22, stn[2]),
    ]:
        cv.set(rx, ry, rc)

    # Sculptural Spiderwood Driftwood Branch sweeping from left-center up-right
    cv.line(15, 23, 20, 19, wd[3])
    cv.line(16, 23, 21, 19, wd[4])
    cv.line(20, 19, 26, 14, ced[4])
    cv.line(21, 19, 27, 15, wd[3])
    cv.line(18, 20, 14, 16, ced[3])
    for mx, my in [(18, 19), (19, 18), (22, 17), (23, 16), (15, 16)]:
        cv.set(mx, my, fl[5] if (mx + my) % 2 == 0 else gr[4])

    # Contoured Aquasoil Hills, Emerald Carpet & Golden Cosmetic Sand Stream (y=23..26)
    for x in range(5, 43):
        if 19 <= x <= 26:
            cv.set(x, 23, P["cream"][5] if x % 2 == 0 else P["cream"][4])
            cv.set(x, 24, P["cream"][4])
            cv.set(x, 25, P["cream"][3])
            cv.set(x, 26, dw[2])
        else:
            cv.set(x, 23, fl[6] if x % 3 == 0 else fl[5])
            cv.set(x, 24, gr[4] if x % 2 == 0 else fl[4])
            cv.set(x, 25, dw[3] if (x % 2 == 0) else P["soil"][1])
            cv.set(x, 26, dw[1])

    # School of Tiny Glowing Neon Tetra Fish (electric cyan stripe + ruby tail!)
    neons = [(17, 14), (21, 15), (24, 13), (18, 17), (23, 19), (32, 19)]
    for nx, ny in neons:
        cv.set(nx, ny, rd[4])
        cv.set(nx + 1, ny, gl[6])
        cv.set(nx + 2, ny, wh[6])
    cv.vline(7, 13, 17, gl[6])
    for bx, by in [(8, 16), (9, 14), (26, 13), (35, 15)]:
        cv.set(bx, by, wh[6])

    # Low-iron ADA green-tinted vertical glass side edges
    cv.vline(4, 7, 26, tl[5])
    cv.vline(43, 7, 26, gl[4])
    cv.line(7, 14, 10, 17, gl[6])

    # 1px dark leveling mat between glass tank and cabinet (y=27)
    cv.hline(4, 43, 27, kr[1])

    # --- Minimalist White ADA Aquarium Cabinet Stand (x=4..43, y=28..45) ---
    cv.rect(5, 28, 42, 43, wh[5])
    cv.hline(5, 42, 28, wh[6])
    cv.vline(4, 28, 44, cw[1])
    cv.vline(5, 29, 43, wh[6])
    cv.vline(41, 29, 43, cw[4])
    cv.vline(42, 28, 43, cw[3])
    cv.vline(43, 28, 44, cw[0])

    cv.vline(23, 28, 42, cw[2])
    cv.vline(24, 28, 42, wh[6])
    cv.rect(21, 30, 26, 31, cw[2])
    cv.hline(21, 26, 32, wh[6])

    cv.hline(5, 42, 43, cw[3])
    cv.hline(5, 42, 44, cw[2])
    cv.hline(4, 43, 45, cw[0])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c20-birdcage-stand (2x3 = 32x48, Form-Class C)
# Elegant white-and-brass domed indoor birdcage on wheeled stand furnished
# with wooden perches, swing ring, and bright green/yellow parakeet silhouette.
# ---------------------------------------------------------------------------
def gen_birdcage_stand() -> Image.Image:
    cv = Canvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    og = P["orange"]
    ced = P["cedar"]
    fl = P["foliage"]
    gr = P["green"]
    tl = P["teal"]
    kr = P["kuro"]
    sh = P["pavement"][1]

    # Grounded drop shadows
    cv.rect(6, 43, 26, 46, sh)
    cv.hline(8, 24, 47, sh)

    # --- Top Brass Finial Loop (x=14..17, y=1..4) ---
    cv.hline(15, 16, 1, yl[3])
    cv.set(14, 2, yl[4])
    cv.set(17, 2, yl[2])
    cv.hline(15, 16, 3, yl[5])
    cv.hline(14, 17, 4, yl[3])

    # --- Domed White-and-Brass Cage Body (x=5..26, y=5..25) ---
    bounds: dict[int, tuple[int, int]] = {}
    for y in range(5, 26):
        if y < 11:
            dy = (11.0 - y) / 6.3
            span = int(round(10.5 * math.sqrt(max(0.0, 1.0 - dy * dy))))
            bounds[y] = (15 - span, 16 + span)
        else:
            bounds[y] = (5, 26)

    # Airy rear vertical wire grid
    for y in range(6, 25):
        x1, x2 = bounds[y]
        for x in range(x1 + 1, x2):
            if (x - 6) % 3 == 1:
                cv.set(x, y, cw[1])

    # Brass Circular Swing Ring hanging cleanly inside open center window (y=11..18)
    for y in range(11, 18):
        for x in range(11, 21):
            dx = x - 15.5
            dy = y - 14.2
            dist = math.sqrt(dx * dx + dy * dy)
            if 3.1 <= dist <= 4.2:
                cv.set(x, y, yl[4] if x < 16 else yl[3])
    cv.vline(15, 5, 10, yl[3])

    # Wooden Dowel Perches & White Porcelain Feed/Water Cups inside cage
    cv.hline(6, 25, 22, ced[5])
    cv.hline(6, 25, 23, ced[3])
    cv.hline(19, 25, 16, ced[5])
    cv.rect(6, 20, 9, 21, wh[6])
    cv.hline(7, 8, 20, yl[4])
    cv.rect(22, 19, 25, 20, wh[6])
    cv.hline(23, 24, 19, P["glass"][5])

    # Bright Green-and-Yellow Parakeet perched unobstructed on brass swing (y=11..21)!
    # Sunny yellow head (x=14..16, y=11..13)
    cv.rect(14, 11, 16, 13, yl[5])
    cv.set(15, 11, yl[4])
    cv.set(14, 12, kr[0])   # crisp bead eye
    cv.set(13, 12, og[4])   # curved orange beak
    # Plump emerald-green chest & wing (x=14..18, y=14..17)
    cv.rect(14, 14, 17, 16, fl[6])
    cv.rect(15, 14, 18, 17, gr[4])
    cv.set(14, 15, fl[5])
    cv.set(16, 15, yl[4])
    cv.set(17, 16, gr[2])
    # Tiny orange feet gripping the brass swing bottom at y=17
    cv.set(15, 17, og[4])
    cv.set(16, 17, og[4])
    # Cobalt-teal tail feather extending below swing (y=18..21)
    cv.set(16, 18, tl[4])
    cv.set(17, 19, tl[3])
    cv.set(17, 20, P["blue"][4])
    cv.set(18, 21, P["blue"][3])

    # Foreground White Vertical Cage Wires & Crisp Dome Arch Contour
    for y in range(5, 26):
        x1, x2 = bounds[y]
        cv.set(x1, y, cw[1])
        cv.set(x1 + 1, y, wh[6])
        cv.set(x2 - 1, y, cw[4])
        cv.set(x2, y, cw[0])
        for bx in [8, 11, 20, 23]:
            if x1 + 1 < bx < x2 - 1:
                cv.set(bx, y, wh[5] if bx < 18 else cw[4])

    # Horizontal White & Brass Structural Hoop Bands at y=10 (above bird) and y=19 (below bird)!
    for hy in [10, 19]:
        cv.hline(5, 26, hy, wh[6])
        cv.set(5, hy, yl[4])
        cv.set(6, hy, yl[5])
        cv.set(25, hy, yl[4])
        cv.set(26, hy, yl[3])
    # Re-ensure tail feather overlaps cleanly or sits behind y=19 bar naturally
    cv.set(11, 22, yl[4])
    cv.set(20, 22, yl[4])

    # --- Molded White 3/4 Pull-Out Base Tray (x=4..27, y=25..29) ---
    cv.hline(4, 27, 25, cw[1])
    cv.hline(5, 26, 26, wh[6])
    cv.rect(5, 27, 26, 28, wh[5])
    cv.vline(4, 26, 28, cw[1])
    cv.vline(27, 26, 28, cw[0])
    cv.hline(4, 27, 29, cw[0])
    cv.rect(15, 27, 16, 28, yl[4])
    cv.set(15, 27, yl[5])

    # --- Wheeled Tubular White-and-Brass Stand (x=5..26, y=30..45) ---
    cv.vline(8, 30, 41, cw[2])
    cv.vline(23, 30, 41, cw[1])
    cv.rect(7, 42, 9, 43, kr[1])
    cv.rect(22, 42, 24, 43, kr[1])

    # 3/4 Lower Slatted Storage Shelf (x=6..25, y=36..39)
    cv.hline(7, 24, 36, cw[2])
    cv.rect(7, 37, 24, 38, wh[4])
    for sx in range(8, 24, 3):
        cv.set(sx, 37, cw[3])
    cv.hline(6, 25, 39, wh[6])
    cv.hline(6, 25, 40, cw[1])

    # Cute Birdseed Tin sitting on the lower storage shelf (x=10..15, y=32..37)
    cv.rect(10, 33, 15, 37, yl[4])
    cv.hline(10, 15, 32, yl[2])
    cv.hline(11, 14, 33, yl[5])
    cv.rect(11, 35, 14, 36, gr[4])
    cv.vline(15, 33, 37, yl[2])

    # Near foreground legs & brass casters
    cv.vline(5, 30, 43, cw[1])
    cv.vline(6, 30, 43, wh[6])
    cv.vline(25, 30, 43, wh[5])
    cv.vline(26, 30, 43, cw[0])
    cv.hline(5, 6, 42, yl[4])
    cv.hline(25, 26, 42, yl[3])
    cv.rect(5, 44, 7, 45, kr[2])
    cv.set(5, 43, yl[4])
    cv.rect(24, 44, 26, 45, kr[2])
    cv.set(25, 43, yl[3])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c20-terrarium-reptil (2x2 = 32x32, Form-Class A)
# Warm amber heat-lamp illuminated glass reptile vivarium furnished with
# desert driftwood branch, moss hideout, and basking stone.
# ---------------------------------------------------------------------------
def gen_terrarium_reptil() -> Image.Image:
    cv = Canvas(32, 32)
    kr = P["kuro"]
    og = P["orange"]
    yl = P["yellow"]
    st = P["straw"]
    ced = P["cedar"]
    wd = P["wood"]
    ms = P["moss"]
    fl = P["foliage"]
    stn = P["stone"]
    er = P["earth"]
    gl = P["glass"]
    wh = P["white"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(2, 28, 30, 31, sh)

    # --- Form-Class A 6px deep 3/4 Top Ventilated Screen Lid (x=2..29, y=4..9) ---
    cv.rect(2, 4, 29, 9, kr[1])
    cv.hline(3, 28, 4, kr[3])
    for y in range(5, 9):
        for x in range(4, 28):
            if x >= 17 and y >= 5:
                cv.set(x, y, og[2] if (x + y) % 2 == 0 else kr[2])
            else:
                cv.set(x, y, kr[3] if (x + y) % 2 == 0 else kr[2])
    cv.hline(2, 29, 9, kr[4])
    cv.hline(3, 28, 10, kr[0])

    # --- Matte-Black Dome Reptile Heat-Lamp Fixture resting on right lid (x=18..27, y=1..7) ---
    cv.rect(21, 1, 24, 2, wh[4])
    cv.set(22, 1, wh[6])
    cv.rect(19, 3, 26, 6, kr[2])
    cv.hline(20, 25, 2, kr[1])
    cv.vline(20, 3, 5, kr[4])
    cv.vline(18, 5, 6, kr[1])
    cv.vline(27, 5, 6, kr[0])
    cv.hline(19, 26, 6, og[4])
    cv.hline(20, 25, 6, yl[5])
    cv.hline(19, 26, 7, og[5])

    # --- Warm Amber-Lit Glass Reptile Vivarium Interior (x=3..28, y=11..24) ---
    for y in range(11, 25):
        for x in range(3, 29):
            dx = abs(x - 22.5)
            dy = y - 10
            cone = dx - 0.55 * dy
            if cone < 2.0 and y < 19:
                c = yl[4] if (y < 14 and dx < 3) else og[4]
            elif cone < 5.0:
                c = og[3] if y < 18 else og[2]
            elif x > 13:
                c = og[1]
            else:
                c = P["soil"][1] if y > 15 else P["soil"][0]
            cv.set(x, y, c)

    # Left: Cozy Moss-Covered Cork/Rock Hideout Cave (x=4..13, y=17..23)
    cv.ellipse_fill(8.5, 20.5, 4.5, 3.5, stn[2])
    for mx, my, mc in [
        (6, 17, ms[4]), (7, 17, ms[5]), (8, 16, fl[5]), (9, 17, ms[4]), (10, 17, ms[3]),
        (5, 18, ms[3]), (6, 18, fl[4]), (7, 18, ms[4]), (10, 18, ms[4]), (11, 18, ms[2]),
        (5, 19, stn[3]), (11, 19, stn[3]), (12, 20, stn[2]),
    ]:
        cv.set(mx, my, mc)
    cv.rect(7, 20, 10, 23, kr[0])
    cv.set(6, 21, kr[0])
    cv.set(6, 22, kr[0])

    # Right: Terraced Desert Sandstone Basking Rock under Heat Lamp (x=18..27, y=19..23)
    cv.rect(18, 20, 27, 23, er[2])
    cv.hline(19, 26, 19, yl[4])
    cv.hline(18, 27, 20, og[4])
    cv.hline(18, 26, 21, er[4])
    cv.hline(19, 27, 22, er[1])

    # Center-to-Right: Gnarled Desert Driftwood Climbing Branch (x=9..24, y=13..22)
    cv.line(10, 22, 16, 17, wd[4])
    cv.line(11, 22, 17, 17, ced[4])
    cv.line(16, 17, 23, 14, ced[5])
    cv.line(17, 17, 24, 15, wd[4])
    cv.line(15, 18, 12, 14, ced[4])
    cv.hline(21, 24, 18, yl[5])
    cv.set(22, 18, og[3])
    cv.set(25, 18, yl[4])
    cv.set(20, 19, yl[3])

    # Warm Golden Desert Sand Substrate along floor (x=3..28, y=23..24)
    for x in range(3, 29):
        c_top = st[5] if x >= 17 else (st[4] if x % 2 == 0 else er[4])
        cv.set(x, 23, c_top)
        cv.set(x, 24, st[3] if x >= 16 else er[2])

    # Crisp Glass Vertical Edges, Sliding Door Seam & Specular Glint
    cv.vline(2, 4, 28, kr[0])
    cv.vline(29, 4, 28, kr[0])
    cv.vline(3, 11, 23, gl[5])
    cv.vline(28, 11, 23, gl[3])
    cv.vline(15, 11, 24, gl[5])
    cv.rect(15, 17, 16, 18, kr[1])
    cv.line(5, 12, 7, 14, wh[6])

    # Black Molded Lower Ventilation Frame & Digital Hygrometer LED (x=2..29, y=25..28)
    cv.rect(3, 25, 28, 28, kr[2])
    cv.hline(3, 28, 25, kr[3])
    for vx in range(5, 23, 2):
        cv.set(vx, 26, kr[0])
    cv.rect(24, 26, 27, 27, kr[0])
    cv.set(25, 26, P["green"][4])
    cv.set(26, 26, og[4])
    cv.hline(2, 29, 28, kr[0])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c20-pet-fence-playp (3x2 = 48x32, Form-Class C)
# Clean white modular indoor puppy playpen fence enclosing a soft pastel mat,
# chew bone, and tiny water dish.
# ---------------------------------------------------------------------------
def gen_pet_fence_playp() -> Image.Image:
    cv = Canvas(48, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    kn = P["kinari"]
    pk = P["pink"]
    tl = P["teal"]
    bl = P["blue"]
    gl = P["glass"]
    ced = P["cedar"]
    yl = P["yellow"]
    sh = P["pavement"][1]

    # Grounded drop shadow
    cv.rect(3, 27, 46, 30, sh)

    # --- Interior Soft Pastel Quilted Mat & Puppy Pee-Pad Zone (x=4..43, y=11..26) ---
    cv.rect(4, 11, 30, 26, cr[6])
    cv.hline(4, 30, 11, pk[4])
    cv.hline(4, 30, 26, pk[3])
    cv.vline(4, 11, 26, pk[4])
    cv.vline(30, 11, 26, pk[4])
    for y in range(12, 26):
        for x in range(5, 30):
            if (x - 5) % 5 == 0 or (y - 12) % 4 == 0:
                cv.set(x, y, kn[4])
            elif (x + y) % 7 == 0:
                cv.set(x, y, cr[5])

    # Right Section: Clean Modular Pee-Pad Tray Zone (x=31..43, y=12..25)
    cv.rect(31, 12, 43, 25, cw[4])
    cv.hline(31, 43, 12, wh[6])
    cv.rect(33, 14, 41, 23, gl[6])
    for y in range(14, 24):
        for x in range(33, 42):
            if (x + y) % 3 == 0:
                cv.set(x, y, bl[5])

    # --- Toys & Dish Inside Playpen on Pastel Mat ---
    # 1) High-contrast Warm Biscuit/Rawhide Chew Bone (x=8..16, y=14..17)
    cv.hline(9, 15, 17, ced[3])
    cv.rect(10, 15, 14, 16, ced[5])
    cv.hline(10, 14, 14, ced[2])
    cv.hline(10, 14, 15, ced[6])
    for bx in [8, 9, 15, 16]:
        cv.set(bx, 13, ced[2])
        cv.set(bx, 14, wh[6] if bx in (9, 15) else ced[6])
        cv.set(bx, 15, ced[5])
        cv.set(bx, 16, ced[4])
        cv.set(bx, 17, ced[2])

    # 2) Tiny Mint-and-White Puppy Water Dish filled with sparkling water (x=21..27, y=14..18)
    cv.rect(22, 15, 26, 18, tl[4])
    cv.hline(22, 26, 14, tl[2])
    cv.vline(21, 15, 17, tl[2])
    cv.vline(27, 15, 17, tl[1])
    cv.hline(22, 26, 18, tl[1])
    cv.rect(22, 15, 26, 16, gl[5])
    cv.set(23, 15, wh[6])
    cv.set(24, 15, gl[6])
    cv.hline(22, 26, 17, tl[5])

    # 3) Sunny-yellow plush ball visible through front left fence bars (x=8..11, y=21..24)
    cv.rect(8, 21, 11, 24, yl[4])
    cv.set(9, 21, yl[5])
    cv.set(10, 24, yl[2])

    # --- Back & Front White Modular HDPE Fence Walls ---
    def draw_fence_panel(x1: int, x2: int, y_top: int, y_bot: int, is_front: bool):
        top_hi = wh[6]
        body_c = wh[5] if is_front else cw[4]
        shade_c = cw[3] if is_front else cw[2]
        out_c = cw[1]

        cv.hline(x1, x2, y_top, out_c)
        cv.hline(x1, x2, y_top + 1, top_hi)
        if not is_front:
            cv.hline(x1, x2, y_top + 2, body_c)
        cv.hline(x1, x2, y_bot - 1, body_c)
        cv.hline(x1, x2, y_bot, out_c)

        cv.vline(x1, y_top + 1, y_bot - 1, body_c)
        cv.vline(x2, y_top + 1, y_bot - 1, shade_c)

        bar_top = y_top + 2 if is_front else y_top + 3
        for bx in range(x1 + 2, x2 - 1, 3):
            cv.vline(bx, bar_top, y_bot - 2, top_hi if is_front else body_c)
            if not is_front:
                cv.vline(bx + 1, bar_top, y_bot - 2, shade_c)

    # 3 Back modular panels
    draw_fence_panel(4, 16, 2, 11, is_front=False)
    draw_fence_panel(18, 29, 2, 11, is_front=False)
    draw_fence_panel(31, 43, 2, 11, is_front=False)
    for hx in [17, 30]:
        cv.vline(hx, 2, 11, cw[3])
        cv.set(hx, 2, wh[6])
        cv.set(hx, 3, tl[4])

    # Left & Right 3/4 Orthographic Vertical Side Fence Walls
    for sx_base, is_left in [(2, True), (43, False)]:
        cv.rect(sx_base, 3, sx_base + 2, 27, wh[5] if is_left else cw[4])
        cv.vline(sx_base if is_left else sx_base + 2, 3, 27, cw[1])
        cv.vline(sx_base + 1, 3, 27, wh[6])
        cv.vline(sx_base + 2 if is_left else sx_base, 4, 27, cw[3])
        for cy in [3, 11, 18]:
            cv.hline(sx_base, sx_base + 2, cy, cw[1])
            cv.set(sx_base + 1, cy + 1, tl[4])

    # Airy Front Fence Panels (slim 1px white bars + 2px open view slots!)
    draw_fence_panel(4, 16, 19, 28, is_front=True)
    draw_fence_panel(31, 43, 19, 28, is_front=True)
    for hx in [17, 30]:
        cv.vline(hx, 18, 28, cw[2])
        cv.set(hx, 18, cw[1])
        cv.set(hx, 19, tl[4])

    # Central Swinging Puppy Gate Panel (x=18..29, y=19..28)
    cv.hline(18, 29, 19, cw[1])
    cv.hline(18, 29, 20, wh[6])
    cv.rect(18, 21, 29, 27, wh[5])
    cv.hline(18, 29, 28, cw[0])
    for gx in [20, 27]:
        for gy in range(22, 27):
            cv.set(gx, gy, cr[5] if gx == 20 else kn[4])
    cv.set(22, 22, pk[4])
    cv.set(23, 23, pk[5])
    cv.set(24, 23, pk[4])
    cv.set(25, 22, pk[4])
    cv.hline(22, 25, 23, pk[4])
    cv.hline(23, 24, 24, pk[4])
    cv.set(23, 25, pk[3])
    cv.rect(27, 20, 29, 21, tl[4])
    cv.set(27, 20, tl[5])

    return cv.img


SPRITES = [
    ("mo2k-c20-cat-tower-wood", 2, 3, "C", gen_cat_tower_wood),
    ("mo2k-c20-dog-house-yard", 2, 2, "A", gen_dog_house_yard),
    ("mo2k-c20-pet-bed-toys", 2, 1, "C", gen_pet_bed_toys),
    ("mo2k-c20-cat-litter-cab", 2, 2, "A", gen_cat_litter_cab),
    ("mo2k-c20-pet-feeder-auto", 2, 2, "A", gen_pet_feeder_auto),
    ("mo2k-c20-pet-stroller-pk", 2, 2, "C", gen_pet_stroller_pk),
    ("mo2k-c20-aquarium-planted", 3, 3, "A", gen_aquarium_planted),
    ("mo2k-c20-birdcage-stand", 2, 3, "C", gen_birdcage_stand),
    ("mo2k-c20-terrarium-reptil", 2, 2, "A", gen_terrarium_reptil),
    ("mo2k-c20-pet-fence-playp", 3, 2, "C", gen_pet_fence_playp),
]


def validate_strict(name: str, img: Image.Image, tw: int, th: int, allowed_rgbs: set[tuple[int, int, int]]):
    assert img.size == (tw * 16, th * 16), f"{name}: wrong size {img.size}"
    px = img.load()
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
            if a == 255:
                opaque += 1
                assert (r, g, b) != (0, 0, 0), f"{name}: pure black #000000 at ({x},{y})"
                assert (r, g, b) in allowed_rgbs, f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})"
    assert opaque > 0, f"{name}: empty image"


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]):
    cols = 5
    rows = 2
    cell_w = 240
    cell_h = 256
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 44, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 | c20_urban_nature_life / c20_b06 (Pet Life & Houses 10) -- 4x Nearest-Neighbor QA",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, tw, th, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx = pad + col * cell_w
        cy = header_h + pad + row * cell_h

        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 5, cy + cell_h - 5], fill=(42, 45, 60, 255), outline=(72, 76, 96, 255))

        up = img.resize((img.width * 4, img.height * 4), resample=Image.Resampling.NEAREST)
        sx = cx + (cell_w - up.width) // 2
        sy = cy + 16 + (192 - up.height) // 2

        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (56, 60, 78, 255) if ((bx // 8 + by // 8) % 2 == 0) else (48, 52, 68, 255)
                draw.rectangle([sx + bx, sy + by, sx + min(bx + 7, up.width - 1), sy + min(by + 7, up.height - 1)], fill=chk)

        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(110, 120, 150, 255))

        short_id = sid.replace("mo2k-c20-", "")
        draw.text((cx + 12, cy + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 234, 255), font=font)
        draw.text(
            (cx + 12, cy + cell_h - 22),
            f"{tw}x{th} ({img.width}x{img.height}px) | Class {fcls}",
            fill=(164, 220, 192, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {(c[0], c[1], c[2]) for ramp in P.values() for c in ramp}

    rendered = []
    for sid, tw, th, fcls, fn in SPRITES:
        img = fn()
        validate_strict(sid, img, tw, th, allowed_rgbs)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, tw, th, fcls, img))
        print(f"Generated {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Saved 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
