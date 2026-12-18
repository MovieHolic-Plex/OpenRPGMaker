#!/usr/bin/env python3
"""
1-Pass Pure Pixel Generator for J06 Onsen, Ryokan & Sento — Batch j06_b05
(전통 료칸 旅館 현관·프런트·연회장·가이세키 10종)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - No baked-in people (ryokan-front-desk cleanly empty behind counter for NPC placement)
  - Form-Class 3/4 top-down orthographic RPG perspective (zero trapezoid / isometric side faces)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    pal: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        pal[name] = [hex_to_rgba(h) for h in hex_list]
    return pal


P = load_palette()


class Canvas:
    """Integer-coordinate binary-alpha pixel canvas strictly locked to palette RGBA tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Non-binary alpha {c}"
            if c[3] == 255:
                assert (c[0], c[1], c[2]) != (0, 0, 0), "Pure black forbidden"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        ix0 = int(cx - rx - 1)
        ix1 = int(cx + rx + 1)
        iy0 = int(cy - ry - 1)
        iy1 = int(cy + ry + 1)
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ==============================================================================
# 1. jp-j06-ryokan-front-desk (64x32, 4x2, Class A)
# Refined Japanese ryokan inn cedar reception counter backed by wooden room-key
# cubbies, brass call bell, guestbook, and ikebana vase (no baked-in person)
# ==============================================================================
def gen_ryokan_front_desk() -> None:
    c = Canvas(64, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    yel = P["yellow"]
    wht = P["white"]
    crm = P["cream"]
    nav = P["navy"]
    ink = P["ink"]
    teal = P["teal"]
    fol = P["foliage"]
    red = P["red"]
    pnk = P["pink"]

    # Ground shadow (bottom-right offset, opaque dark slate)
    c.rect(4, 29, 62, 30, kuro[1])
    c.hline(5, 61, 31, kuro[1])
    c.set(62, 28, kuro[1])

    # --- Rear-left Wooden Room-Key Cubby Cabinet (x=4..24, y=1..13) ---
    # Leaves x=25..59 behind the counter cleanly open for map-maker okami/staff NPC!
    # 5px parallel 3/4 top face (y=1..5)
    c.box(4, 1, 24, 5, cedar[4], wood[1])
    c.hline(5, 23, 2, cedar[5])
    c.hline(5, 23, 4, cedar[5])
    c.hline(5, 23, 5, cedar[6])  # bright front bevel
    # Subtle wood grain on cubby top
    c.hline(8, 13, 3, cedar[3])
    c.hline(17, 21, 2, cedar[4])
    # Eave shadow & cubby body (y=6..13)
    c.rect(4, 6, 24, 13, wood[2])
    c.hline(5, 23, 6, dwood[1])
    c.vline(4, 6, 13, wood[0])
    c.vline(24, 6, 13, wood[0])
    # 4x2 recessed key cubbies with crisp 1px cedar vertical dividers & wooden fuda key tags
    cubby_xs = [6, 10, 14, 18]
    for ci, cx in enumerate(cubby_xs):
        # Upper row cubby (3px wide: cx..cx+2, y=7..9)
        c.rect(cx, 7, cx + 2, 9, dwood[0])
        if ci in (0, 2, 3):
            c.set(cx, 8, cedar[5])      # wooden fuda key tag
            c.set(cx, 9, cedar[6])
            c.set(cx + 1, 8, yel[4])    # tiny brass key
        # Divider plank y=10
        c.hline(cx, cx + 2, 10, cedar[3])
        # Lower row cubby (y=11..12)
        c.rect(cx, 11, cx + 2, 12, dwood[0])
        if ci in (0, 1, 3):
            c.set(cx + 1, 11, yel[4])
            c.set(cx + 2, 12, cedar[5])
        # Vertical cedar divider to the right of cubby
        c.vline(cx + 3, 7, 12, wood[3])

    # --- Main Cedar Reception Counter (x=2..61, y=12..29) ---
    # 7px deep parallel rectangular Class A hinoki/cedar plank top (y=12..18)
    c.rect(2, 12, 61, 18, cedar[5])
    c.hline(2, 61, 12, wood[1])   # back edge outline
    c.vline(2, 12, 29, wood[0])   # left vertical edge (strictly vertical!)
    c.vline(61, 12, 29, wood[0])  # right vertical edge (strictly vertical!)
    # Plank seams & warm hinoki wood grain across counter top
    c.hline(3, 60, 13, cedar[4])
    c.hline(3, 60, 15, cedar[4])
    c.hline(9, 20, 14, cedar[6])
    c.hline(32, 46, 16, cedar[6])
    c.hline(14, 24, 17, cedar[4])
    # Bright 1px front counter lip (y=18)
    c.hline(3, 60, 18, cedar[6])
    c.set(3, 18, cedar[5])
    c.set(60, 18, cedar[4])

    # Front vertical face of counter (y=19..29)
    # 2px under-lip overhang shadow (y=19..20)
    c.hline(3, 60, 19, dwood[1])
    c.hline(3, 60, 20, wood[1])
    # Kumiko / shoji-backed cedar slat front panels (y=21..27)
    c.rect(3, 21, 60, 27, cedar[2])
    # 3 recessed panel bays
    bays = [(5, 20), (23, 40), (43, 58)]
    for bx0, bx1 in bays:
        c.box(bx0, 21, bx1, 27, crm[4], wood[2])
        # Warm shoji/kumiko vertical cedar ribs inside each bay
        for rx in range(bx0 + 2, bx1, 2):
            c.vline(rx, 22, 26, cedar[3])
        c.hline(bx0 + 1, bx1 - 1, 24, cedar[4])
    # Center dark-wood crest medallion on front panel (x=29..34, y=22..26)
    c.box(29, 22, 34, 26, dwood[1], wood[0])
    c.set(31, 23, yel[4])
    c.set(32, 23, yel[3])
    c.set(30, 24, yel[4])
    c.set(33, 24, yel[4])
    c.set(31, 25, yel[5])
    c.set(32, 25, yel[4])

    # Recessed dark wood toe-kick plinth (y=28..29)
    c.hline(3, 60, 28, dwood[2])
    c.hline(2, 61, 29, dwood[0])

    # --- Countertop Props ---
    # 1) Open Washi Guestbook (宿帳) & Brush Pen (x=25..36, y=13..17)
    c.rect(25, 13, 35, 17, nav[1])       # indigo cloth cover
    c.rect(26, 13, 29, 16, wht[6])       # left page
    c.rect(31, 13, 34, 16, crm[6])       # right page
    c.vline(30, 13, 17, nav[2])          # center spine
    # Vertical kanji writing strokes in ink
    c.vline(27, 14, 15, ink[1])
    c.set(28, 14, ink[2])
    c.vline(32, 14, 15, ink[1])
    c.set(33, 15, red[3])                # tiny red hanko stamp
    # Ink stone & brush pen beside guestbook (x=37..38, y=14..17)
    c.rect(37, 15, 38, 17, kuro[1])
    c.set(37, 13, cedar[3])
    c.set(37, 14, cedar[4])

    # 2) Gleaming Brass Call Bell (x=41..45, y=13..16)
    c.hline(41, 45, 16, dwood[1])        # dark base ring
    c.hline(41, 45, 15, yel[3])          # lower brass skirt
    c.hline(42, 44, 14, yel[4])          # brass dome
    c.set(42, 14, yel[5])                # specular highlight
    c.set(43, 13, yel[5])                # top tap button

    # 3) Ikebana Ceramic Vase with Pine Bough & Camellia Blossoms (x=49..58, y=5..17)
    # Dark lacquer coaster (x=50..56, y=16..17)
    c.hline(50, 56, 17, dwood[0])
    c.hline(50, 56, 16, red[1])
    # Celadon-teal glazed bulbous vase (x=51..55, y=11..16)
    c.rect(51, 12, 55, 15, teal[3])
    c.vline(51, 12, 15, teal[1])
    c.vline(55, 12, 15, teal[1])
    c.vline(52, 12, 14, teal[4])
    c.set(52, 13, teal[5])
    c.hline(52, 54, 11, teal[4])         # vase neck rim
    c.hline(52, 54, 16, teal[1])
    # Sweeping pine branch & seasonal camellia blooms (y=5..11)
    c.set(53, 10, wood[2])
    c.set(52, 9, wood[2])
    c.set(54, 9, wood[3])
    c.set(55, 8, wood[2])
    # Pine needle clusters
    for px, py, pc in [
        (49, 8, fol[3]), (50, 7, fol[4]), (51, 8, fol[2]), (50, 9, fol[2]),
        (55, 7, fol[3]), (56, 6, fol[4]), (57, 7, fol[3]), (58, 7, fol[2]),
        (52, 6, fol[4]), (53, 5, fol[5]), (54, 6, fol[3]),
    ]:
        c.set(px, py, pc)
    # Red & pink camellia/plum blossoms
    c.set(51, 7, red[4])
    c.set(52, 7, red[5])
    c.set(51, 6, red[3])
    c.set(54, 8, pnk[4])
    c.set(55, 9, pnk[5])
    c.set(53, 8, wht[6])

    c.save("jp-j06-ryokan-front-desk")


# ==============================================================================
# 2. jp-j06-ryokan-shoe-bench (48x32, 3x2, Class A)
# Welcoming ryokan entrance genkan wooden slipper rack neatly displaying pairs
# of woven tatami slippers beside a bamboo shoehorn
# ==============================================================================
def gen_ryokan_shoe_bench() -> None:
    c = Canvas(48, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    straw = P["straw"]
    red = P["red"]
    nav = P["navy"]
    mid = P["midori"]
    yel = P["yellow"]
    fol = P["foliage"]

    # Ground shadow
    c.rect(4, 29, 45, 30, kuro[1])
    c.hline(5, 44, 31, kuro[1])

    # --- Left/Main Wooden Slipper Rack Cabinet (x=3..35, y=4..29) ---
    # 6px deep parallel rectangular Class A cedar top plank (y=4..9)
    c.box(3, 4, 35, 9, cedar[5], wood[1])
    c.hline(4, 34, 5, cedar[4])
    c.hline(8, 19, 6, cedar[6])
    c.hline(22, 31, 7, cedar[4])
    c.hline(4, 34, 9, cedar[6])          # crisp front top highlight edge
    # Small welcoming glazed ceramic moss-bonsai dish at top-left (x=6..11, y=2..7)
    # Leaves x=12..34 of the 6px cedar top completely unobstructed!
    c.hline(7, 10, 7, dwood[1])
    c.hline(6, 11, 6, kuro[2])
    c.hline(7, 10, 5, kuro[3])
    c.hline(7, 10, 4, fol[3])
    c.hline(8, 9, 3, fol[4])
    c.set(8, 2, fol[5])
    c.set(10, 3, red[4])                 # tiny seasonal red berry/bud accent

    # Rack body & 3x2 recessed cubby shelves (x=3..35, y=10..29)
    c.rect(3, 10, 35, 29, cedar[3])
    c.vline(3, 10, 29, wood[0])
    c.vline(35, 10, 29, wood[0])
    c.hline(4, 34, 10, dwood[1])         # eave shadow under top lip
    c.hline(4, 34, 19, cedar[4])         # middle shelf plank
    c.hline(4, 34, 20, wood[2])          # shelf thickness
    c.hline(4, 34, 28, wood[2])          # bottom plinth
    c.hline(3, 35, 29, dwood[0])

    # 3 cubby columns: (5..13), (15..23), (25..33)
    cols = [(5, 13), (15, 23), (25, 33)]
    strap_colors = [
        [red[3], nav[3], mid[3]],        # top row straps: crimson, indigo, matcha
        [nav[3], red[3], yel[3]],        # bottom row straps: indigo, crimson, ochre
    ]
    row_ys = [(11, 18), (21, 27)]

    for ri, (ry0, ry1) in enumerate(row_ys):
        for ci, (cx0, cx1) in enumerate(cols):
            # Recessed dark wood cubby interior
            c.rect(cx0, ry0, cx1, ry1, dwood[0])
            c.hline(cx0, cx1, ry1, dwood[2])  # cubby floor
            strap = strap_colors[ri][ci]
            # Pair of woven tatami slippers inside each cubby (left slipper + right slipper)
            for sx in (cx0 + 1, cx0 + 5):
                sy = ry1 - 4
                # Woven igusa straw slipper sole (3x4 oval-ish)
                c.rect(sx, sy, sx + 2, sy + 3, straw[4])
                c.set(sx + 1, sy, straw[5])
                c.hline(sx, sx + 2, sy + 3, straw[2])
                # Colored velvet toe strap across middle
                c.hline(sx, sx + 2, sy + 1, strap)
                c.set(sx + 1, sy + 2, straw[5])

    # --- Right Side: Bamboo Shoehorn Stand & Low Cedar Step Block (x=36..45, y=5..29) ---
    # Sturdy cedar stand block (x=36..44, y=16..29) with 5px 3/4 top face (y=16..20)
    c.box(36, 16, 44, 20, cedar[4], wood[1])
    c.hline(37, 43, 17, cedar[5])
    c.hline(37, 43, 20, cedar[6])        # front bevel
    c.rect(36, 21, 44, 29, cedar[2])
    c.vline(36, 21, 29, wood[0])
    c.vline(44, 21, 29, wood[0])
    c.hline(37, 43, 21, dwood[1])
    c.box(38, 23, 42, 27, cedar[3], wood[2])
    c.hline(36, 44, 29, dwood[0])

    # Socket hole on stand top (x=39..41, y=18)
    c.hline(39, 41, 18, dwood[0])

    # Tall slender curved golden-bamboo shoehorn (靴べら) rising from stand (x=39..42, y=5..18)
    c.set(40, 5, red[3])                 # hanging cord loop at top
    c.set(41, 5, red[2])
    for sy in range(6, 18):
        bx = 40 if sy < 14 else 39
        c.set(bx, sy, straw[5])
        c.set(bx + 1, sy, yel[3] if sy % 4 != 0 else straw[3])  # bamboo node joints
    # Curved shoehorn spoon tip resting in socket
    c.set(39, 17, straw[5])
    c.set(40, 18, straw[4])

    c.save("jp-j06-ryokan-shoe-bench")


# ==============================================================================
# 3. jp-j06-ryokan-welcome-bd (32x48, 2x3, Class B)
# Classic hospitable Japanese ryokan entrance wooden welcome board framed under
# tiny shingle eaves bearing neat vertical guest-group welcome strips
# ==============================================================================
def gen_ryokan_welcome_bd() -> None:
    c = Canvas(32, 48)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    crm = P["cream"]
    kin = P["kinari"]
    wht = P["white"]
    yel = P["yellow"]
    ink = P["ink"]
    red = P["red"]
    stn = P["stone"]

    # Ground contact shadow
    c.rect(4, 44, 29, 46, kuro[1])
    c.hline(6, 27, 47, kuro[1])

    # --- Heavy Stabilizing Wooden Foot Blocks (Class B lower base: 5px 3/4 top!) ---
    for fx0 in (4, 22):
        fx1 = fx0 + 5
        # 5px 3/4 top face of sleeper foot block (y=38..42)
        c.box(fx0, 38, fx1, 42, cedar[4], wood[0])
        c.hline(fx0 + 1, fx1 - 1, 39, cedar[5])
        c.hline(fx0 + 1, fx1 - 1, 42, cedar[6])
        # Front vertical face of foot block + stone shoe (y=43..45)
        c.rect(fx0, 43, fx1, 44, wood[2])
        c.vline(fx0, 43, 45, wood[0])
        c.vline(fx1, 43, 45, wood[0])
        c.hline(fx0, fx1, 45, stn[2])

    # Lower horizontal tie-beam connecting posts (x=7..24, y=38..41)
    c.rect(7, 38, 24, 39, cedar[4])
    c.hline(7, 24, 38, wood[1])
    c.hline(7, 24, 40, wood[2])
    c.hline(7, 24, 41, dwood[0])

    # --- Upright Hinoki Side Pillars (x=5..7 and x=24..26, y=12..42) ---
    for px0 in (5, 24):
        c.rect(px0, 12, px0 + 2, 42, cedar[3])
        c.vline(px0, 12, 42, wood[0])
        c.vline(px0 + 1, 13, 41, cedar[5])
        c.vline(px0 + 2, 12, 42, wood[1])
        # Brass joint collar plates
        c.hline(px0 + 1, px0 + 1, 20, yel[4])
        c.hline(px0 + 1, px0 + 1, 36, yel[3])

    # --- Framed Signboard Panel (x=8..23, y=13..35) ---
    c.box(8, 13, 23, 35, dwood[2], wood[0])
    c.hline(9, 22, 14, dwood[1])
    c.hline(9, 22, 34, cedar[4])         # bottom frame lip

    # Top horizontal "歓迎" (Welcome) header plaque (x=9..22, y=15..19)
    c.rect(9, 15, 22, 19, crm[5])
    c.hline(9, 22, 15, crm[6])
    # Bold dark-ink calligraphy strokes for "歓迎" + red seal dot
    c.set(11, 16, ink[0]); c.set(12, 16, ink[1]); c.set(11, 17, ink[0]); c.set(13, 17, ink[0]); c.set(12, 18, ink[1])
    c.set(16, 16, ink[0]); c.set(17, 16, ink[0]); c.set(16, 17, ink[1]); c.set(18, 17, ink[0]); c.set(17, 18, ink[0])
    c.set(20, 17, red[3]); c.set(20, 18, red[4])  # vermilion seal

    # Divider bar under header (y=20)
    c.hline(9, 22, 20, wood[2])

    # 3 crisp vertical white wooden guest-group welcome fuda strips (名札)
    # Placed at x=9..12, x=14..17, x=19..22 (y=21..33)
    strip_xs = [(9, 12), (14, 17), (19, 22)]
    for si, (sx0, sx1) in enumerate(strip_xs):
        c.rect(sx0, 21, sx1, 33, wht[6] if si != 1 else kin[5])
        c.vline(sx1, 21, 33, crm[3])     # right bevel edge of wooden tag
        c.set(sx0 + 1, 21, yel[4])       # tiny brass hanging peg
        # Neat vertical guest-name brush strokes ("○○御一行様")
        for ky in (23, 25, 27, 29, 31):
            if (ky + si) % 3 != 0:
                c.set(sx0 + 1, ky, ink[0])
            if (ky + si) % 2 == 0:
                c.set(sx0 + 2, ky, ink[1])
        # Tiny red honorific/seal mark at bottom of strip
        c.set(sx0 + 1, 32, red[3])

    # --- Miniature Shingle Roof Canopy (桧皮葺 / 木賊葺, x=2..29, y=2..13) ---
    # Deep 9px visible 3/4 sloped roof face (y=3..11)
    # Ridge beam at top (x=3..28, y=2..4)
    c.box(3, 2, 28, 4, dwood[2], dwood[0])
    c.hline(4, 27, 3, wood[3])
    # Gleaming brass ridge end-caps (鬼飾り/金具)
    c.rect(3, 2, 4, 4, yel[4])
    c.set(3, 2, yel[5])
    c.rect(27, 2, 28, 4, yel[4])
    c.set(28, 2, yel[5])

    # Sloped dark-cedar shingle courses (x=2..29, y=5..11)
    for ry in range(5, 11):
        tone = wood[3] if ry < 7 else (wood[2] if ry < 9 else dwood[2])
        c.hline(2, 29, ry, tone)
        c.set(2, ry, dwood[0])
        c.set(29, ry, dwood[0])
        # Vertical shingle joint seams staggered per course
        offset = (ry % 2) * 2
        for rx in range(4 + offset, 28, 4):
            c.set(rx, ry, dwood[1])
            if ry in (6, 8) and rx + 1 < 28:
                c.set(rx + 1, ry, cedar[3])

    # Bright hinoki front fascia eave trim (y=11) + 2px deep eave shadow (y=12..13)
    c.hline(2, 29, 11, cedar[5])
    c.set(2, 11, wood[1])
    c.set(29, 11, wood[1])
    c.hline(3, 28, 12, dwood[0])
    c.hline(5, 26, 13, dwood[1])

    c.save("jp-j06-ryokan-welcome-bd")


# ==============================================================================
# 4. jp-j06-ryokan-lantern-lg (32x48, 2x3, Class C)
# Grand stately cream-paper Japanese ryokan entrance standing lantern glowing
# warm amber with bold dark calligraphy crest
# ==============================================================================
def gen_ryokan_lantern_lg() -> None:
    c = Canvas(32, 48)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    kaw = P["kawara"]
    crm = P["cream"]
    yel = P["yellow"]
    org = P["orange"]
    ink = P["ink"]
    red = P["red"]
    stn = P["stone"]

    # Ground shadow + warm amber light glow on ground center
    c.rect(4, 44, 29, 46, kuro[1])
    c.hline(6, 27, 47, kuro[1])

    # --- Weighted Stone & Timber Base Feet (x=3..10 and x=21..28, y=38..45) ---
    for fx0 in (3, 21):
        fx1 = fx0 + 7
        # 4px 3/4 stone weight block + timber sleeper
        c.box(fx0, 39, fx1, 42, stn[4], stn[0])
        c.hline(fx0 + 1, fx1 - 1, 40, stn[5])
        c.hline(fx0 + 1, fx1 - 1, 42, stn[6])
        c.rect(fx0, 43, fx1, 45, stn[2])
        c.vline(fx0, 43, 45, stn[0])
        c.vline(fx1, 43, 45, stn[0])

    # Lower horizontal wooden crossbar reflecting warm lantern glow (x=7..24, y=39..41)
    c.rect(7, 39, 24, 41, wood[2])
    c.hline(7, 24, 39, cedar[4])
    c.hline(11, 20, 39, yel[3])          # warm amber light bounce on crossbar!
    c.hline(7, 24, 41, dwood[0])

    # --- Tall Dark-Lacquer / Cedar Side Frame Posts (x=5..7 and x=24..26, y=10..42) ---
    for px0 in (5, 24):
        c.rect(px0, 10, px0 + 2, 42, dwood[2])
        c.vline(px0, 10, 42, dwood[0])
        c.vline(px0 + 1, 11, 41, wood[3])
        c.vline(px0 + 2, 10, 42, dwood[1])

    # --- Protective Kawara-Tiled Canopy Rooflet (x=2..29, y=2..10) ---
    c.box(4, 2, 27, 3, kaw[2], kaw[0])
    c.hline(5, 26, 2, kaw[5])
    c.set(4, 2, yel[4]); c.set(27, 2, yel[4])  # brass ridge finials
    for ry in range(4, 9):
        c.hline(2, 29, ry, kaw[3] if ry < 7 else kaw[2])
        c.set(2, ry, kaw[0]); c.set(29, ry, kaw[0])
        for rx in range(4, 28, 3):
            c.set(rx, ry, kaw[5] if ry < 6 else kaw[4])  # rounded kawara tile ribs
            c.set(rx + 1, ry, kaw[1])
    c.hline(2, 29, 9, cedar[4])          # wooden eave fascia
    c.hline(4, 27, 10, dwood[0])         # eave shadow

    # Brass suspension chain/hook at center under canopy (x=15..16, y=10..11)
    c.rect(15, 10, 16, 11, yel[4])

    # --- Grand Stately Cream-Paper Chochin Lantern (高張提灯, x=8..23, y=11..37) ---
    # Top black-lacquered oval collar rim (x=11..20, y=11..13)
    c.rect(11, 11, 20, 13, kuro[1])
    c.hline(12, 19, 11, kuro[3])
    c.hline(12, 19, 12, kuro[2])
    c.set(13, 12, yel[4]); c.set(18, 12, yel[4])

    # Barrel-curved glowing cream-paper body (y=14..34)
    for ly in range(14, 35):
        if ly in (14, 34):
            lx0, lx1 = 10, 21
        elif ly in (15, 33):
            lx0, lx1 = 9, 22
        else:
            lx0, lx1 = 8, 23

        is_rib = (ly in (18, 22, 26, 30))
        for lx in range(lx0, lx1 + 1):
            if lx in (lx0, lx1):
                col = wood[2]            # warm dark-brown paper silhouette outline (no #000)
            elif lx in (lx0 + 1, lx1 - 1):
                col = crm[3] if not is_rib else crm[2]
            else:
                # Radial warm amber candle/bulb core glow around center (cx=15.5, cy=24)
                dist2 = ((lx - 15.5) / 5.5) ** 2 + ((ly - 24.0) / 8.5) ** 2
                if is_rib:
                    col = org[4] if dist2 < 0.65 else crm[3]
                else:
                    if dist2 < 0.25:
                        col = yel[5]
                    elif dist2 < 0.60:
                        col = org[5]
                    elif dist2 < 1.05:
                        col = crm[6]
                    else:
                        col = crm[5]
            c.set(lx, ly, col)

    # Bottom black-lacquered collar rim & brass tassel finial (x=11..20, y=35..37)
    c.rect(11, 35, 20, 36, kuro[1])
    c.hline(12, 19, 35, kuro[3])
    c.hline(14, 17, 37, yel[4])

    # Bold Dark Calligraphy Family Crest (家紋) & Ryokan Name on Lantern Front
    # Round mon crest at top (x=14..17, y=15..18)
    c.hline(14, 17, 15, ink[0])
    c.hline(14, 17, 18, ink[0])
    c.vline(14, 15, 18, ink[0])
    c.vline(17, 15, 18, ink[0])
    c.set(15, 16, ink[1]); c.set(16, 17, ink[1])

    # Bold vertical calligraphy strokes ("湯宿" / ryokan crest characters, x=13..18, y=20..32)
    # Character 1 (y=20..25)
    c.hline(14, 17, 20, ink[0])
    c.vline(15, 20, 25, ink[0])
    c.set(13, 21, ink[1]); c.set(13, 23, ink[0])
    c.hline(15, 18, 22, ink[0])
    c.set(17, 24, ink[0]); c.set(14, 25, ink[1])
    # Character 2 (y=27..32)
    c.hline(13, 18, 27, ink[0])
    c.set(15, 26, ink[0])
    c.vline(14, 28, 32, ink[0])
    c.rect(16, 29, 17, 31, ink[0])
    c.set(16, 30, yel[5])                # counter-space inside kanji so it reads as calligraphy!
    # Tiny red vermilion hanko stamp at lower-right of calligraphy (x=19, y=31..32)
    c.set(19, 31, red[3])
    c.set(19, 32, red[4])

    c.save("jp-j06-ryokan-lantern-lg")


# ==============================================================================
# 5. jp-j06-kaiseki-table-lg (48x32, 3x2, Class A)
# Sumptuous Japanese ryokan low lacquered dining table overflowing with sashimi
# boat, miniature sizzling hotpot (konro), tempura, and sake flask
# ==============================================================================
def gen_kaiseki_table_lg() -> None:
    c = Canvas(48, 32)
    dwood = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    red = P["red"]
    mpl = P["maple"]
    yel = P["yellow"]
    org = P["orange"]
    wht = P["white"]
    cwht = P["coolwhite"]
    crm = P["cream"]
    fol = P["foliage"]
    grn = P["green"]
    blu = P["blue"]
    stn = P["stone"]
    gls = P["glass"]

    # Ground contact shadow underneath low banquet table
    c.rect(4, 27, 45, 29, kuro[1])
    c.hline(6, 43, 30, kuro[1])

    # --- Low Vermilion-and-Black Urushi Lacquered Banquet Table (x=2..45, y=6..29) ---
    # 16px deep parallel rectangular 3/4 tabletop (y=6..21)
    c.box(2, 6, 45, 21, dwood[1], dwood[0])
    # Glossy vermilion lacquer gallery border around tabletop
    c.hline(3, 44, 7, red[2])
    c.vline(3, 7, 20, red[2])
    c.vline(44, 7, 20, red[2])
    # Rich deep urushi dark-crimson inner field (makes colorful dishes gleam!)
    c.rect(4, 8, 43, 19, mpl[1])
    c.hline(4, 43, 8, dwood[1])
    # Bright 1px front vermilion lacquer lip + 1px bevel highlight (y=20..21)
    c.hline(3, 44, 20, red[3])
    c.hline(3, 44, 21, red[4])
    c.set(3, 21, red[3]); c.set(44, 21, red[2])

    # Table front apron & gold maki-e accents (y=22..24)
    c.rect(3, 22, 44, 24, mpl[0])
    c.hline(3, 44, 22, dwood[0])
    c.hline(4, 43, 23, red[1])
    # Gold maki-e motifs along front apron
    for gx in (12, 23, 24, 35):
        c.set(gx, 23, yel[4])
    c.hline(3, 44, 24, dwood[0])

    # Curved traditional lacquered legs (left x=4..8, right x=39..43, y=24..29)
    for lx0 in (4, 39):
        c.rect(lx0, 24, lx0 + 4, 28, red[1])
        c.vline(lx0, 24, 29, dwood[0])
        c.vline(lx0 + 4, 24, 29, dwood[0])
        c.vline(lx0 + 1, 25, 28, red[3])
        c.hline(lx0 + 1, lx0 + 3, 29, dwood[0])
    # Rear inner leg hints in shadow
    c.rect(10, 25, 12, 27, dwood[0])
    c.rect(35, 25, 37, 27, dwood[0])

    # --- Feast 1: Wooden Sashimi Boat (舟盛り, x=5..22, y=3..13) ---
    # Hinoki boat hull + curved prow rising at left (x=5..7, y=3..9)
    c.set(5, 4, cedar[6]); c.set(6, 5, cedar[5]); c.set(5, 5, wood[2])
    c.set(6, 6, cedar[6]); c.set(7, 6, cedar[5]); c.set(5, 6, wood[1])
    c.rect(6, 7, 21, 12, cedar[4])
    c.hline(7, 20, 12, cedar[5])
    c.hline(7, 20, 13, wood[1])          # boat base shadow
    c.set(22, 8, cedar[5]); c.set(22, 9, wood[2])  # boat stern tip
    # Crushed ice bed inside boat (x=8..20, y=7..10)
    c.rect(8, 7, 20, 10, cwht[5])
    c.set(9, 10, cwht[3]); c.set(15, 10, cwht[4]); c.set(19, 9, wht[6])
    # Green shiso leaves
    c.rect(9, 7, 11, 9, fol[4]); c.set(10, 6, fol[5])
    c.rect(16, 7, 18, 9, fol[3])
    # Fanned ruby maguro tuna slices
    for mx, my in [(10, 7), (11, 7), (10, 8), (12, 8), (11, 9)]:
        c.set(mx, my, red[3] if (mx + my) % 2 == 0 else red[4])
    # Marbled orange salmon slices
    for sx, sy in [(13, 6), (14, 7), (13, 8), (15, 8), (14, 9)]:
        c.set(sx, sy, org[4] if sx % 2 == 0 else org[5])
    c.set(14, 8, wht[6])                 # salmon marbling stripe
    # Crisp white tai snapper slices + tiny green wasabi dab
    c.rect(17, 7, 19, 8, wht[6])
    c.set(18, 9, pnk_hint := P["pink"][4])
    c.set(19, 10, grn[4])                # wasabi

    # --- Feast 2: Miniature Sizzling Hotpot on Konro Stove (x=25..34, y=4..13) ---
    # Cast-iron konro trivet base (x=26..33, y=10..13)
    c.rect(26, 10, 33, 13, kuro[1])
    c.vline(26, 10, 13, kuro[2]); c.vline(33, 10, 13, kuro[0])
    # Flickering blue-amber solid-fuel flame visible inside stove window (x=28..31, y=11..12)
    c.set(28, 12, gls[5]); c.set(31, 12, gls[4])
    c.set(29, 11, yel[5]); c.set(30, 11, org[5])
    c.set(29, 12, org[4]); c.set(30, 12, yel[5])
    # Earthenware clay nabe pot on top (x=25..34, y=5..10)
    c.rect(25, 6, 34, 9, stn[3])
    c.hline(26, 33, 5, stn[5])           # pot top rim
    c.hline(26, 33, 10, kuro[1])
    # Simmering broth, white tofu, brown shiitake, green negi inside pot
    c.rect(26, 6, 33, 8, crm[5])
    c.rect(27, 6, 28, 7, wht[6])         # tofu cube
    c.rect(30, 6, 31, 7, wood[2])        # shiitake cap
    c.set(30, 6, crm[6])                 # decorative cross cut on shiitake!
    c.set(32, 7, grn[4]); c.set(29, 8, grn[5])
    # Tiny wisp of hot steam pixel above pot
    c.set(28, 3, cwht[5]); c.set(31, 4, wht[6])

    # --- Feast 3: Sake Flask (徳利) & Ochoko Cups (x=36..43, y=7..18) ---
    # White & blue porcelain Tokkuri flask (x=38..41, y=7..14)
    c.hline(39, 40, 7, cwht[5])          # flared lip
    c.hline(39, 40, 8, blu[3])           # blue neck stripe
    c.rect(38, 10, 41, 13, cwht[5])      # bulbous body
    c.vline(38, 10, 13, cwht[4])
    c.set(39, 11, wht[6])                # porcelain highlight
    c.hline(38, 41, 12, blu[4])          # blue wave band
    c.hline(39, 40, 14, cwht[3])
    # Two tiny ochoko sake cups (x=35..37, y=13..15 and x=39..41, y=16..18)
    for cx0, cy0 in [(35, 13), (39, 16)]:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 1, wht[6])
        c.set(cx0 + 1, cy0, cwht[4])
        c.hline(cx0, cx0 + 2, cy0 + 2, blu[3])

    # --- Feast 4: Golden Tempura Platter (front-left, x=6..17, y=14..19) ---
    c.box(6, 14, 17, 19, kuro[1], kuro[0])
    c.hline(7, 16, 18, kuro[2])
    c.rect(13, 15, 15, 17, wht[5])       # folded white tempura paper liner
    # Two crispy golden shrimp ebi-tempura + red tails + green shishito
    c.hline(8, 12, 15, yel[5])
    c.hline(9, 13, 16, yel[4])
    c.hline(10, 14, 17, org[4])
    c.set(7, 15, red[4]); c.set(8, 16, red[4])  # red shrimp tails!
    c.hline(11, 14, 18, fol[4])          # green shishito pepper

    # --- Feast 5: Rice Bowl, Kobachi & Chopsticks (front-center, x=19..33, y=14..19) ---
    # Steaming white rice in red/black bowl (x=20..24, y=14..17)
    c.rect(20, 15, 24, 17, red[3])
    c.hline(20, 24, 14, wht[6])
    c.hline(21, 23, 15, wht[5])
    # Miso soup bowl (x=27..31, y=14..17)
    c.rect(27, 15, 31, 17, dwood[1])
    c.hline(28, 30, 15, org[4])
    c.set(29, 15, grn[4])
    # Bamboo chopsticks on white ceramic hash置き rest (x=21..31, y=18..19)
    c.rect(21, 18, 22, 19, wht[6])
    c.hline(21, 31, 18, cedar[6])
    c.hline(21, 31, 19, cedar[5])

    c.save("jp-j06-kaiseki-table-lg")


# ==============================================================================
# 6. jp-j06-kaiseki-tray-solo (32x32, 2x2, Class A)
# Elegant individual red-lacquered footed Japanese ryokan banquet tray (ozen)
# holding sashimi, tiny flickering solid-fuel nabe pot, and rice bowl
# ==============================================================================
def gen_kaiseki_tray_solo() -> None:
    c = Canvas(32, 32)
    dwood = P["darkwood"]
    cedar = P["cedar"]
    kuro = P["kuro"]
    red = P["red"]
    mpl = P["maple"]
    yel = P["yellow"]
    org = P["orange"]
    wht = P["white"]
    cwht = P["coolwhite"]
    crm = P["cream"]
    fol = P["foliage"]
    grn = P["green"]
    blu = P["blue"]
    stn = P["stone"]
    gls = P["glass"]

    # Ground shadow underneath footed ozen tray
    c.rect(4, 27, 28, 29, kuro[1])
    c.hline(6, 26, 30, kuro[1])

    # --- Red-Lacquered High-Footed Ozen Banquet Tray (御膳, x=3..28, y=7..28) ---
    # 14px deep parallel rectangular 3/4 tray bed with raised vermilion rim (y=7..20)
    c.box(3, 7, 28, 20, mpl[1], dwood[0])
    # Raised outer vermilion lacquer gallery lip
    c.hline(4, 27, 7, red[3])
    c.vline(4, 7, 19, red[3])
    c.vline(27, 7, 19, red[2])
    c.rect(5, 8, 26, 18, dwood[1])       # glossy dark-urushi interior tray bed
    # Crisp front raised rim & bevel highlight (y=19..21)
    c.hline(4, 27, 19, red[3])
    c.hline(3, 28, 20, red[4])
    c.set(3, 20, dwood[0]); c.set(28, 20, dwood[0])

    # Ornate arched ozen front skirt & corner feet (y=21..28)
    c.rect(3, 21, 28, 24, red[2])
    c.vline(3, 21, 28, dwood[0])
    c.vline(28, 21, 28, dwood[0])
    c.hline(4, 27, 21, mpl[2])
    # Gold corner maki-e accents
    c.set(5, 22, yel[4]); c.set(26, 22, yel[4])
    c.set(15, 22, yel[3]); c.set(16, 22, yel[4])
    c.hline(10, 21, 24, dwood[0])        # arched cutout bottom edge in middle

    # Left & right arched bracket feet (x=3..9 and x=22..28, y=24..28)
    for fx0 in (3, 22):
        c.rect(fx0 + 1, 24, fx0 + 5, 27, red[2])
        c.vline(fx0, 24, 28, dwood[0])
        c.vline(fx0 + 6, 24, 28, dwood[0])
        c.vline(fx0 + 1, 24, 27, red[3])
        c.hline(fx0, fx0 + 6, 28, dwood[0])

    # --- Dish 1: Tiny Flickering Solid-Fuel Nabe Pot (top-left, x=5..14, y=4..13) ---
    # Mini black iron konro stove (x=6..13, y=9..12)
    c.rect(6, 9, 13, 12, kuro[1])
    c.set(6, 10, kuro[3])
    # Bright flickering solid-fuel flame in stove cutout (x=8..11, y=10..11)
    c.set(8, 11, gls[5]); c.set(11, 11, gls[5])
    c.set(9, 10, yel[5]); c.set(10, 10, org[5])
    c.set(9, 11, org[4]); c.set(10, 11, yel[5])
    # Round clay nabe bowl atop stove (x=5..14, y=5..9)
    c.rect(5, 6, 14, 8, stn[4])
    c.hline(6, 13, 5, stn[5])
    c.hline(6, 13, 9, kuro[0])
    # Simmering broth, white tofu, green vegetable, mushroom
    c.rect(6, 6, 13, 8, crm[5])
    c.rect(7, 6, 8, 7, wht[6])
    c.set(10, 6, P["wood"][2]); c.set(11, 7, grn[4]); c.set(9, 8, org[4])
    c.set(9, 3, wht[6]); c.set(11, 4, cwht[5])  # tiny steam pixels

    # --- Dish 2: Blue-Porcelain Sashimi Dish (top-right, x=16..26, y=6..12) ---
    c.box(16, 6, 26, 12, cwht[5], blu[2])
    c.hline(17, 25, 11, blu[4])
    # Green shiso leaf + ruby tuna & white snapper sashimi slices + wasabi
    c.rect(17, 7, 20, 9, fol[4])
    c.rect(18, 8, 20, 10, red[3])
    c.set(19, 8, red[4]); c.set(20, 9, red[4])
    c.rect(21, 7, 23, 9, wht[6])
    c.set(22, 9, P["pink"][4])
    c.set(24, 9, grn[4])                 # wasabi dot

    # --- Dish 3: Lacquered Rice Bowl & Miso Soup (bottom row, y=13..18) ---
    # Fluffy white rice bowl with red umeboshi plum center (x=6..13, y=13..17)
    c.rect(6, 15, 13, 17, red[2])
    c.hline(7, 12, 17, dwood[0])
    c.rect(7, 13, 12, 15, wht[6])
    c.hline(6, 13, 14, wht[5])
    c.set(9, 14, red[4])                 # tiny red umeboshi in center of white rice!

    # Warm Miso Soup / Side Bowl (x=17..24, y=13..17)
    c.rect(17, 15, 24, 17, kuro[1])
    c.hline(18, 23, 14, red[3])
    c.hline(18, 23, 15, org[4])          # miso broth
    c.set(19, 15, wht[6])                # tiny tofu cube
    c.set(21, 15, grn[4])                # chopped scallion

    # Wooden chopsticks on white ceramic rest along front rim (x=9..23, y=18)
    c.set(10, 18, wht[6])
    c.hline(9, 23, 18, cedar[6])
    c.set(10, 17, wht[5])

    c.save("jp-j06-kaiseki-tray-solo")


# ==============================================================================
# 7. jp-j06-ryokan-gold-screen (64x32, 4x2, Class B)
# Opulent Japanese ryokan banquet-hall folding gold-leaf byobu screen painted
# with graceful emerald pine boughs and white cranes
# ==============================================================================
def gen_ryokan_gold_screen() -> None:
    c = Canvas(64, 32)
    kuro = P["kuro"]
    yel = P["yellow"]
    crm = P["cream"]
    straw = P["straw"]
    wood = P["wood"]
    dwood = P["darkwood"]
    fol = P["foliage"]
    grn = P["green"]
    mid = P["midori"]
    wht = P["white"]
    cwht = P["coolwhite"]
    red = P["red"]

    # 4 accordion-pleated panels across x=3..58 (14px wide each):
    #   Panel 0: x=3..16  (steps forward: y_top 2 -> 5, slightly burnished gold)
    #   Panel 1: x=17..30 (steps back:    y_top 5 -> 2, bright sunlit gold)
    #   Panel 2: x=31..44 (steps forward: y_top 2 -> 5, slightly burnished gold)
    #   Panel 3: x=45..58 (steps back:    y_top 5 -> 2, bright sunlit gold)
    panel_H = 23  # vertical height of each screen panel

    def panel_ytop(px: int) -> int:
        p_idx = (px - 3) // 14
        lx = (px - 3) % 14  # 0..13
        step = (lx * 3) // 13  # 0..3 integer pleat offset
        if p_idx % 2 == 0:
            return 2 + step
        else:
            return 5 - step

    # 1) Pleated Ground Contact Shadow following zig-zag bottom edge
    for x in range(4, 61):
        px_clamped = min(max(x, 3), 58)
        yb = panel_ytop(px_clamped) + panel_H
        c.vline(x, yb, min(31, yb + 2), kuro[1])

    # 2) Paint 4 Gold-Leaf Panels with 2px 3/4 Top Lacquer Rim, Brocade Silk Mat & Foil Squares
    for p_idx in range(4):
        x0 = 3 + p_idx * 14
        x1 = x0 + 13
        lit = (p_idx % 2 == 1)  # Panels 1 & 3 catch direct top-left light

        for x in range(x0, x1 + 1):
            yt = panel_ytop(x)
            yb = yt + panel_H

            # 2px 3/4 black-lacquer top frame rail (kuro[3] top highlight + kuro[1] front edge)
            c.set(x, yt, kuro[3] if lit else kuro[2])
            c.set(x, yt + 1, kuro[0])

            # Bottom black-lacquer frame rail + small wooden foot blocks at fold vertices
            c.set(x, yb - 1, kuro[0])
            c.set(x, yb, kuro[1])

            # Silk brocade inner border (1px top & bottom inside lacquer frame)
            c.set(x, yt + 2, mid[3] if lit else mid[2])
            c.set(x, yb - 2, mid[3] if lit else mid[2])

            # Gold-leaf foil field (yt+3 .. yb-3) with subtle square gold-foil grid texture
            for y in range(yt + 3, yb - 2):
                foil_edge = ((x - x0) % 5 == 0) or ((y - yt) % 5 == 0)
                if lit:
                    gcol = yel[5] if ((x + y) % 7 == 0) else (yel[3] if foil_edge else yel[4])
                else:
                    gcol = yel[4] if ((x + y) % 6 == 0) else (straw[3] if foil_edge else yel[3])
                c.set(x, y, gcol)

        # Outer perimeter black-lacquer vertical stiles + seamless gold-leaf inner accordion creases (紙蝶番)
        if p_idx == 0:
            yt = panel_ytop(x0)
            yb = yt + panel_H
            c.vline(x0, yt + 1, yb, kuro[0])
            c.vline(x0 + 1, yt + 2, yb - 2, mid[2])  # left silk brocade mat border
            c.set(x0, yt + 2, yel[5]); c.set(x0, (yt + yb) // 2, yel[4]); c.set(x0, yb - 2, yel[4])
        if p_idx == 3:
            yt = panel_ytop(x1)
            yb = yt + panel_H
            c.vline(x1, yt + 1, yb, kuro[0])
            c.vline(x1 - 1, yt + 2, yb - 2, mid[3])  # right silk brocade mat border
            c.set(x1, yt + 2, yel[5]); c.set(x1, (yt + yb) // 2, yel[4]); c.set(x1, yb - 2, yel[4])
        if p_idx < 3:
            # Subtle 1px accordion fold crease on gold leaf + brass top/bottom rail hinge pins
            yt_r = panel_ytop(x1)
            yb_r = yt_r + panel_H
            fold_c = straw[2] if p_idx % 2 == 0 else yel[5]
            c.vline(x1, yt_r + 3, yb_r - 3, fold_c)
            c.set(x1, yt_r + 1, yel[4])
            c.set(x1, yb_r - 1, yel[4])

    def paint_art(x: int, dy: int, col: RGBA) -> None:
        """Paint continuously across all 4 gold-leaf panels (inside outer silk mat)."""
        if 5 <= x <= 56:
            yt = panel_ytop(x)
            y = yt + dy
            if yt + 3 <= y <= yt + panel_H - 3:
                c.set(x, y, col)

    # 3) Sweeping Golden-Cream Mist Clouds (金雲) across lower & upper corners
    for mx in range(5, 57):
        if 17 <= mx <= 33:
            paint_art(mx, 18, crm[5])
            paint_art(mx, 19, crm[6])
        if 37 <= mx <= 55:
            paint_art(mx, 5, crm[5])
            paint_art(mx, 6, crm[6])

    # 4) Gnarled Ancient Pine Trunk & Emerald Boughs (松, spanning Panels 0..1 and Panel 3)
    trunk_pts = [
        (5, 19), (6, 19), (7, 19), (6, 18), (7, 18), (7, 17), (8, 17),
        (8, 16), (9, 16), (9, 15), (10, 14), (11, 13), (12, 12), (13, 12),
        (14, 11), (15, 11), (16, 11), (17, 11), (18, 10), (19, 10), (20, 11),
        (8, 13), (7, 12), (6, 11),
    ]
    for tx, tdy in trunk_pts:
        paint_art(tx, tdy, wood[2] if tx % 2 == 0 else dwood[3])
    paint_art(7, 16, wood[4])
    paint_art(11, 12, wood[4])

    # Right upper overhanging pine branch (Panel 3, x=47..56)
    for tx, tdy in [(56, 12), (55, 11), (54, 10), (53, 10), (52, 9), (51, 9), (49, 10)]:
        paint_art(tx, tdy, wood[2])

    # Layered Japanese emerald pine-needle clouds (松葉)
    pine_clouds = [
        (8, 9, 3), (13, 9, 4), (19, 8, 4),                # left/center pine canopies
        (49, 8, 3), (53, 7, 3),                           # right overhanging pine canopy
    ]
    for cx, cdy, rad in pine_clouds:
        for dx in range(-rad, rad + 1):
            for ddy in range(-1, 2):
                if abs(dx) + abs(ddy) * 2 <= rad + 1:
                    tone = fol[5] if ddy == -1 and dx <= 0 else (fol[4] if ddy <= 0 else fol[2])
                    if ddy == 1 and dx > 0:
                        tone = grn[1]
                    paint_art(cx + dx, cdy + ddy, tone)

    # 5) Two Graceful White Red-Crowned Cranes (丹頂鶴) — continuous & unsplit!
    # Crane 1 (Panel 1, x=20..29): Soaring gracefully over golden clouds with wings outstretched!
    crane1_white = [
        (23, 14), (24, 14), (25, 14), (26, 14), (24, 15), (25, 15),            # body
        (21, 12), (22, 12), (22, 13), (23, 13),                                # left raised wing
        (26, 12), (27, 11), (27, 12), (28, 11), (28, 12),                      # right raised wing
        (26, 13), (27, 13), (28, 13),                                          # slender neck & head
    ]
    for wx, wdy in crane1_white:
        paint_art(wx, wdy, wht[6])
    for bx, bdy in [(21, 13), (22, 14), (26, 11), (28, 10)]:
        paint_art(bx, bdy, kuro[1])      # black flight feathers
    paint_art(28, 12, red[4])            # crimson tancho crown!
    paint_art(29, 13, wood[3])           # pointed dark beak
    paint_art(21, 15, kuro[2]); paint_art(20, 16, kuro[2])  # trailing legs

    # Crane 2 (Panel 2, x=34..43): Poised standing crane looking left toward soaring mate
    crane2_white = [
        (37, 14), (38, 14), (39, 14), (40, 14),
        (37, 15), (38, 15), (39, 15), (40, 15), (41, 15),
        (36, 13), (36, 12), (36, 11), (35, 10),                                # S-curved neck & head
    ]
    for wx, wdy in crane2_white:
        paint_art(wx, wdy, wht[6] if wdy <= 14 else cwht[5])
    paint_art(41, 14, kuro[1]); paint_art(42, 15, kuro[1]); paint_art(41, 16, kuro[1])  # black tail plume
    paint_art(35, 9, red[4])             # crimson tancho crown!
    paint_art(34, 10, wood[3])           # pointed beak
    for ly in (16, 17, 18, 19):
        paint_art(38, ly, kuro[2])
        paint_art(40, ly, kuro[2])

    c.save("jp-j06-ryokan-gold-screen")


# ==============================================================================
# 8. jp-j06-ryokan-yukata-rack (48x32, 3x2, Class A)
# Charming hot-spring inn corridor cabinet neatly displaying folded colorful
# guest yukatas, padded tanzen winter coats, and obi sashes
# ==============================================================================
def gen_ryokan_yukata_rack() -> None:
    c = Canvas(48, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    straw = P["straw"]
    nav = P["navy"]
    blu = P["blue"]
    pnk = P["pink"]
    teal = P["teal"]
    mid = P["midori"]
    red = P["red"]
    mpl = P["maple"]
    yel = P["yellow"]
    wht = P["white"]
    crm = P["cream"]
    ink = P["ink"]

    # Ground shadow
    c.rect(4, 29, 45, 30, kuro[1])
    c.hline(5, 44, 31, kuro[1])

    # --- Warm Hinoki Corridor Yukata Selection Cabinet (x=3..44, y=3..29) ---
    # 6px deep parallel rectangular Class A cedar top face (y=3..8)
    c.box(3, 3, 44, 8, cedar[5], wood[1])
    c.hline(4, 43, 4, cedar[4])
    c.hline(9, 24, 5, cedar[6])
    c.hline(27, 38, 6, cedar[4])
    c.hline(4, 43, 8, cedar[6])          # bright 1px front bevel edge

    # Top accessories sitting neatly at left & right corners (leaving wide clear top plank!)
    # Small wooden "浴衣 S M L" size sign stand at top-left (x=6..11, y=1..6)
    c.box(6, 1, 11, 5, crm[6], wood[1])
    c.hline(6, 11, 6, dwood[1])
    c.set(7, 3, ink[1]); c.set(9, 3, red[3]); c.set(10, 3, nav[3])
    # Woven bamboo bath basket (湯かご) at top-right (x=35..41, y=2..6)
    c.box(35, 3, 41, 6, straw[4], wood[2])
    c.hline(36, 40, 2, straw[5])
    c.hline(36, 40, 4, straw[3])
    c.set(37, 3, wht[6]); c.set(38, 3, wht[5])  # small folded towel peeking out

    # Front Cabinet Body & 3x2 Recessed Cubby Grid (x=3..44, y=9..29)
    c.rect(3, 9, 44, 29, cedar[3])
    c.vline(3, 9, 29, wood[0])
    c.vline(44, 9, 29, wood[0])
    c.hline(4, 43, 9, dwood[1])          # 1px under-top eave shadow
    c.hline(4, 43, 18, cedar[5])         # middle horizontal shelf front edge
    c.hline(4, 43, 19, wood[2])
    c.hline(4, 43, 27, cedar[4])         # lower frame rail
    c.hline(4, 43, 28, dwood[2])         # recessed plinth
    c.hline(3, 44, 29, dwood[0])

    # 3 cubby bays: Left (x=5..16), Center (x=18..29), Right (x=31..42)
    bays = [(5, 16), (18, 29), (31, 42)]

    # --- Upper Row (y=10..17): Stacks of Folded Colorful Guest Yukatas! ---
    # Left Bay: Classic Indigo & White Kasuri Men's Yukatas (2 neat stacks)
    c.rect(5, 10, 16, 17, dwood[0])
    for sy, c_top, c_fold in [(12, blu[4], nav[3]), (14, nav[4], nav[2]), (16, blu[3], nav[2])]:
        c.hline(6, 15, sy, c_top)
        c.hline(6, 15, sy + 1, c_fold)
    # Crisp white geometric yukata pattern dots & white belly band wrap
    for px in (7, 10, 13):
        c.set(px, 12, wht[6]); c.set(px + 1, 14, wht[5])
    c.rect(10, 12, 11, 17, wht[5])       # crisp paper size band ("M")

    # Center Bay: Sakura-Pink & Coral Floral Women's Yukatas
    c.rect(18, 10, 29, 17, dwood[0])
    for sy, c_top, c_fold in [(12, pnk[5], pnk[3]), (14, red[4], red[3]), (16, pnk[4], pnk[2])]:
        c.hline(19, 28, sy, c_top)
        c.hline(19, 28, sy + 1, c_fold)
    for px in (20, 23, 26):
        c.set(px, 12, wht[6]); c.set(px, 14, yel[5]); c.set(px + 1, 16, wht[6])
    c.rect(23, 12, 24, 17, wht[6])       # paper size band ("S")

    # Right Bay: Jade-Matcha & Teal Botanical Yukatas
    c.rect(31, 10, 42, 17, dwood[0])
    for sy, c_top, c_fold in [(12, mid[6], mid[4]), (14, teal[4], teal[2]), (16, mid[5], mid[3])]:
        c.hline(32, 41, sy, c_top)
        c.hline(32, 41, sy + 1, c_fold)
    for px in (33, 36, 39):
        c.set(px, 12, wht[6]); c.set(px + 1, 14, crm[6])
    c.rect(36, 12, 37, 17, wht[5])       # paper size band ("L")

    # --- Lower Row (y=20..26): Padded Winter Tanzen Coats (丹前) & Rolled Obi Sashes ---
    # Left Bay: Plump Thick Quilted Navy Tanzen Winter Coats
    c.rect(5, 20, 16, 26, dwood[0])
    c.rect(6, 21, 15, 23, nav[2])
    c.hline(7, 14, 21, nav[3])
    c.hline(9, 12, 22, kuro[1])          # black velvet collar fold
    c.rect(6, 24, 15, 26, nav[1])
    c.hline(7, 14, 24, nav[3])

    # Center Bay: Plump Quilted Burgundy/Plum Tanzen Winter Coats
    c.rect(18, 20, 29, 26, dwood[0])
    c.rect(19, 21, 28, 23, mpl[3])
    c.hline(20, 27, 21, mpl[4])
    c.hline(22, 25, 22, kuro[1])         # black velvet collar fold
    c.rect(19, 24, 28, 26, mpl[2])
    c.hline(20, 27, 24, red[3])

    # Right Bay: Neatly Rolled Colorful Obi Sashes (帯) in Crimson, Gold & Indigo
    c.rect(31, 20, 42, 26, dwood[0])
    obi_rolls = [
        (32, 21, red[4], red[2]),
        (35, 21, yel[4], yel[2]),
        (38, 21, nav[4], nav[2]),
        (32, 24, yel[5], yel[3]),
        (35, 24, red[3], mpl[2]),
        (38, 24, teal[4], teal[2]),
    ]
    for ox, oy, o_hi, o_lo in obi_rolls:
        c.rect(ox, oy, ox + 2, oy + 1, o_hi)
        c.set(ox + 1, oy + 1, o_lo)
        c.set(ox + 2, oy, o_lo)

    c.save("jp-j06-ryokan-yukata-rack")


# ==============================================================================
# 9. jp-j06-ryokan-souvenir-sh (64x32, 4x2, Class A)
# Nostalgic ryokan lobby souvenir corner displaying gift-wrapped manju boxes,
# kokeshi wooden dolls, bath-salt packets, and local sake
# ==============================================================================
def gen_ryokan_souvenir_sh() -> None:
    c = Canvas(64, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    crm = P["cream"]
    kin = P["kinari"]
    wht = P["white"]
    red = P["red"]
    pnk = P["pink"]
    yel = P["yellow"]
    mid = P["midori"]
    teal = P["teal"]
    fol = P["foliage"]
    grn = P["green"]
    blu = P["blue"]
    nav = P["navy"]
    cha = P["cha"]

    # Ground shadow
    c.rect(3, 29, 62, 30, kuro[1])
    c.hline(5, 61, 31, kuro[1])

    # --- Stepped 2-Zone Nostalgic Cedar Souvenir Display Showcase ---
    # Zone 1: Upper Hutch with unobstructed 5px flat parallel Class A wooden roof slab (x=4..59, y=2..6)
    c.box(4, 2, 59, 6, cedar[5], wood[1])
    c.hline(5, 58, 3, cedar[4])
    c.hline(12, 28, 4, cedar[6])
    c.hline(35, 52, 5, cedar[4])
    c.hline(5, 58, 6, cedar[6])          # crisp 1px front bevel edge of top slab

    # Upper Recessed Display Shelf Bays (x=4..59, y=7..15)
    c.rect(4, 7, 59, 15, cedar[3])
    c.vline(4, 7, 15, wood[0])
    c.vline(59, 7, 15, wood[0])
    c.hline(5, 58, 7, dwood[1])          # under-eave shadow

    # 3 recessed merchandise bays in upper hutch:
    # Bay A (x=6..21, y=8..15): Traditional Kokeshi Wooden Dolls (こけし, 4 dolls!)
    c.rect(6, 8, 21, 15, dwood[0])
    kokeshi_specs = [
        (8, 9, red[3], red[4]),          # tall red floral kokeshi
        (12, 10, yel[4], red[3]),        # medium golden-ochre kokeshi
        (16, 9, pnk[4], red[4]),         # tall plum-pink kokeshi
        (19, 11, mid[4], yel[4]),        # petite green kokeshi
    ]
    for kx, ky_head, body_c, accent_c in kokeshi_specs:
        # Round bobbed dark hair + pale kinari wooden face
        c.hline(kx, kx + 1, ky_head, kuro[1])
        c.hline(kx, kx + 1, ky_head + 1, kin[5])
        # Cylindrical painted wooden kimono body down to y=15
        c.rect(kx, ky_head + 2, kx + 1, 15, body_c)
        c.set(kx, ky_head + 3, accent_c)
        if ky_head <= 9:
            c.set(kx + 1, 13, yel[5])

    # Bay B (x=24..40, y=8..15): Colorful Yunohana Bath-Salt Packets (湯の花 / 入浴剤)
    c.rect(24, 8, 40, 15, dwood[0])
    # Wooden display tray lip at y=15
    c.hline(25, 39, 15, cedar[4])
    packets = [
        (25, teal[4], teal[2]),          # turquoise mineral spring salt
        (29, yel[4], org := P["orange"][3]),  # yuzu citrus bath salt
        (33, pnk[4], pnk[2]),            # sakura bath salt
        (37, grn[4], fol[3]),            # forest hinoki bath salt
    ]
    for px, p_hi, p_lo in packets:
        c.rect(px, 9, px + 2, 14, p_hi)
        c.vline(px + 2, 9, 14, p_lo)
        c.rect(px, 11, px + 1, 12, wht[6])  # tiny white Japanese label square

    # Bay C (x=43..57, y=8..15): Local Jizake Sake Bottles (地酒) & Cedar Masu
    c.rect(43, 8, 57, 15, dwood[0])
    sake_bottles = [
        (45, fol[2], fol[4], wht[6], yel[4]),   # emerald-glass junmai bottle
        (49, cha[2], cha[4], crm[6], red[3]),   # brown-glass ginjo bottle
        (53, blu[2], blu[4], wht[6], cwht := P["coolwhite"][5]),  # cobalt bottle
    ]
    for bx, b_dk, b_hi, lbl_c, cap_c in sake_bottles:
        c.set(bx, 8, cap_c)                     # foil neck cap
        c.set(bx, 9, b_dk)                      # bottle neck
        c.rect(bx, 10, bx + 1, 15, b_dk)        # bottle body
        c.vline(bx, 10, 15, b_hi)
        c.rect(bx, 12, bx + 1, 13, lbl_c)       # paper belly label
    # Tiny square cedar masu cup beside bottles (x=55..56, y=13..15)
    c.rect(55, 13, 56, 15, cedar[5])

    # --- Zone 2: Stepped-Forward Lower Display Counter (x=2..61, y=16..29) ---
    # 6px deep parallel counter shelf top (y=16..21)
    c.rect(2, 16, 61, 21, cedar[4])
    c.hline(2, 61, 16, wood[1])
    c.vline(2, 16, 29, wood[0])
    c.vline(61, 16, 29, wood[0])
    c.hline(3, 60, 21, cedar[6])         # bright front counter edge

    # Stacked Gift-Wrapped Onsen Manju Souvenir Boxes on the lower counter!
    # Stack 1 (x=5..15, y=14..20): Cream & Gold Wrapped Manju Gift Boxes with Red Noshi Ribbon
    c.box(5, 16, 15, 20, crm[5], cha[3])
    c.box(6, 14, 14, 17, crm[6], cha[4])
    c.vline(10, 14, 20, red[3])          # red noshi gift wrap ribbon
    c.set(10, 15, yel[4])                # gold knot

    # Stack 2 (x=17..27, y=15..20): Matcha-Green & Sakura-Pink Wrapped Gift Boxes
    c.box(17, 17, 27, 20, mid[5], mid[2])
    c.hline(18, 26, 18, mid[6])
    c.vline(22, 17, 20, red[3])
    c.box(18, 14, 26, 17, pnk[5], pnk[2])
    c.vline(22, 14, 17, wht[6])
    c.set(22, 15, red[4])

    # Open Sample Tasting Box showing 6 plump brown Onsen Manju buns! (x=29..39, y=15..20)
    c.box(29, 15, 39, 20, cedar[6], wood[2])
    c.rect(30, 16, 38, 19, crm[4])
    for mx in (31, 34, 37):
        c.set(mx, 16, cha[4]); c.set(mx, 17, cha[3])
        c.set(mx, 18, cha[5]); c.set(mx, 19, cha[3])

    # Right Counter Display: Gift-Boxed Local Sake Set & Price Card (x=42..58, y=15..20)
    c.box(42, 15, 50, 20, nav[3], nav[1])
    c.rect(44, 16, 48, 18, wht[6])       # sake gift box label
    c.set(46, 17, ink := P["ink"][0])
    # Small red-and-white price stand & packaged senbei basket (x=52..58, y=16..20)
    c.box(52, 16, 58, 20, P["straw"][4], wood[2])
    c.set(53, 17, yel[4]); c.set(55, 17, org); c.set(56, 18, yel[5])

    # Lower Counter Front Face with Festive Red "名物" Shop Apron Banner (y=22..29)
    c.hline(3, 60, 22, dwood[1])         # overhang shadow
    c.rect(3, 23, 60, 28, cedar[2])
    for sx in range(5, 59, 4):
        c.vline(sx, 23, 27, wood[2])     # vertical cedar boarding seams
    # Crimson souvenir corner noren/apron banner in center (x=21..42, y=22..27)
    c.box(21, 22, 42, 27, red[2], red[0])
    c.hline(22, 41, 23, red[3])
    # Crisp white "おみやげ / 名物" motif characters on red banner
    for wx in (25, 26, 31, 32, 37, 38):
        c.set(wx, 24, wht[6])
        if wx % 2 == 1:
            c.set(wx, 25, wht[5])
    c.hline(22, 41, 27, wht[5])          # white hem trim
    c.hline(3, 60, 28, dwood[2])
    c.hline(2, 61, 29, dwood[0])

    c.save("jp-j06-ryokan-souvenir-sh")


# ==============================================================================
# 10. jp-j06-ryokan-tea-cart (32x32, 2x2, Class A)
# Tidy wooden ryokan hospitality rolling cart carrying a cast-iron tetsubin
# teapot, green tea cups, sweet manju dish, and warm oshibori towels
# ==============================================================================
def gen_ryokan_tea_cart() -> None:
    c = Canvas(32, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]
    yel = P["yellow"]
    wht = P["white"]
    cwht = P["coolwhite"]
    crm = P["cream"]
    mid = P["midori"]
    grn = P["green"]
    red = P["red"]
    cha = P["cha"]

    # Ground shadow underneath 4-wheel cart
    c.rect(5, 28, 28, 29, kuro[1])
    c.hline(6, 27, 30, kuro[1])

    # --- Bent-Wood & Brass Push Handle on Left (x=2..4, y=9..14) ---
    c.hline(2, 4, 9, cedar[5])
    c.vline(2, 9, 13, cedar[4])
    c.set(2, 13, wood[2])
    c.hline(3, 4, 13, yel[4])            # brass handle bracket

    # --- Lower Storage Shelf & Rear Caster Hints (x=5..26, y=18..29) ---
    # Rear posts & rear caster wheels slightly higher in shadow
    c.vline(8, 18, 25, dwood[2])
    c.vline(23, 18, 25, dwood[2])
    c.rect(8, 26, 9, 27, kuro[1])
    c.rect(22, 26, 23, 27, kuro[1])

    # Lower 5px 3/4 wooden shelf (x=6..25, y=20..24)
    c.box(6, 20, 25, 24, cedar[3], wood[1])
    c.hline(7, 24, 21, cedar[4])
    c.hline(7, 24, 24, cedar[5])         # lower shelf front edge
    # Extra tea caddy canister (茶筒) & stacked saucers on lower shelf
    c.rect(10, 19, 13, 22, red[2])
    c.hline(10, 13, 19, yel[4])          # brass lid on crimson tea canister
    c.rect(17, 21, 21, 22, crm[5])       # spare ceramic saucers
    c.hline(17, 21, 20, wht[6])

    # Front vertical corner legs (x=5..6 and x=25..26, y=18..26)
    for lx in (5, 25):
        c.vline(lx, 18, 26, wood[1])
        c.vline(lx + 1, 18, 26, cedar[4])
    # Front swivel caster wheels (x=5..7 and x=24..26, y=26..29)
    for wx in (5, 24):
        c.hline(wx, wx + 1, 26, yel[3])  # brass caster fork
        c.rect(wx, 27, wx + 2, 29, kuro[1])
        c.set(wx + 1, 27, kuro[3])       # wheel hub highlight
        c.set(wx, 29, kuro[0])

    # --- Upper Serving Tray Deck (11px deep 3/4 tray top: x=4..27, y=7..17) ---
    c.box(4, 7, 27, 17, wood[2], wood[0])
    # Raised cedar gallery rails around tray
    c.hline(5, 26, 7, cedar[5])
    c.vline(5, 7, 16, cedar[4])
    c.vline(26, 7, 16, cedar[3])
    c.rect(6, 8, 25, 15, dwood[2])       # dark walnut tray surface
    # Crisp 2px front cedar tray lip & under-shadow (y=16..18)
    c.hline(5, 26, 16, cedar[5])
    c.hline(4, 27, 17, cedar[6])
    c.set(4, 17, wood[0]); c.set(27, 17, wood[0])
    c.hline(5, 26, 18, dwood[0])

    # --- Hospitality Item 1: Cast-Iron Tetsubin Teapot (南部鉄器, x=6..14, y=4..11) ---
    # Curved black iron arch handle (x=8..11, y=4..6)
    c.hline(8, 11, 4, kuro[3])
    c.set(7, 5, kuro[2]); c.set(12, 5, kuro[1])
    # Rounded hobnail cast-iron kettle body
    c.hline(8, 11, 6, kuro[2])           # top shoulder
    c.rect(7, 7, 12, 10, kuro[1])        # round belly
    c.hline(8, 11, 11, kuro[0])          # rounded bottom base
    c.hline(8, 11, 7, kuro[3])           # iron lid rim
    c.set(9, 6, yel[4])                  # tiny brass lid knob
    # Arare hobnail texture highlights
    c.set(8, 8, kuro[4]); c.set(10, 8, kuro[3])
    c.set(9, 9, kuro[3]); c.set(11, 9, kuro[2])
    c.set(13, 8, kuro[2]); c.set(14, 7, kuro[4])  # curved teapot spout on right
    c.set(14, 5, wht[6])                 # tiny hot steam puff

    # --- Hospitality Item 2: Pair of Celadon Green Tea Cups (湯呑み, x=16..24, y=6..11) ---
    for cx0, cy0 in [(16, 7), (21, 7)]:
        c.rect(cx0, cy0, cx0 + 2, cy0 + 3, mid[5])
        c.vline(cx0 + 2, cy0, cy0 + 3, mid[3])
        c.hline(cx0, cx0 + 2, cy0, wht[5])
        c.set(cx0 + 1, cy0 + 1, grn[4])  # luminous green sencha/matcha tea inside!

    # --- Hospitality Item 3: Sweet Onsen Manju Dish (bottom-left, x=7..14, y=12..15) ---
    c.box(7, 12, 14, 15, red[2], dwood[0])
    c.rect(8, 12, 9, 14, cha[5])         # brown sugar manju bun
    c.set(8, 12, cha[6])
    c.rect(11, 12, 12, 14, crm[6])       # white steamed manju bun
    c.set(11, 13, pnk := P["pink"][4])   # tiny sakura stamp on white bun

    # --- Hospitality Item 4: Warm Rolled Oshibori Towels on Bamboo Tray (x=16..24, y=12..15) ---
    c.rect(16, 13, 24, 15, cedar[3])     # bamboo oshibori boat tray
    # Two crisp white rolled hot hand towels
    c.hline(17, 23, 12, wht[6])
    c.hline(17, 23, 13, cwht[4])
    c.hline(17, 23, 14, wht[6])
    c.set(17, 12, cwht[3]); c.set(17, 14, cwht[3])  # spiral towel roll ends

    c.save("jp-j06-ryokan-tea-cart")


# ==============================================================================
# 4x Nearest-Neighbor QA Contact Sheet with Labels & 1x Corner Thumbnails
# ==============================================================================
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-ryokan-front-desk", 4, 2, "A"),
    ("jp-j06-ryokan-shoe-bench", 3, 2, "A"),
    ("jp-j06-ryokan-welcome-bd", 2, 3, "B"),
    ("jp-j06-ryokan-lantern-lg", 2, 3, "C"),
    ("jp-j06-kaiseki-table-lg", 3, 2, "A"),
    ("jp-j06-kaiseki-tray-solo", 2, 2, "A"),
    ("jp-j06-ryokan-gold-screen", 4, 2, "B"),
    ("jp-j06-ryokan-yukata-rack", 3, 2, "A"),
    ("jp-j06-ryokan-souvenir-sh", 4, 2, "A"),
    ("jp-j06-ryokan-tea-cart", 2, 2, "A"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 308
    cell_h = 330
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J06 Onsen, Ryokan & Sento - Batch j06_b05 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 10 + (260 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 86, 62, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 76, 55, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 114, 82, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 114, 82, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j06-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ryokan_front_desk()
    gen_ryokan_shoe_bench()
    gen_ryokan_welcome_bd()
    gen_ryokan_lantern_lg()
    gen_kaiseki_table_lg()
    gen_kaiseki_tray_solo()
    gen_ryokan_gold_screen()
    gen_ryokan_yukata_rack()
    gen_ryokan_souvenir_sh()
    gen_ryokan_tea_cart()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
