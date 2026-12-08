#!/usr/bin/env python3
"""
J08 Japanese School Classroom, Getabako, Infirmary & Rooftop (j08_school_classroom_rooftop) — Final Batch j08_b10
일본 학교 스토리 마이크로소품 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- Zero baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class C micro-vignettes, 32x16px; sakura-petals-fl walkable ground decal)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden!"
    return (r, g, b, 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as _f:
    _RAW = json.load(_f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in _RAW.items()
}

ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def box(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.hline(x1, x2, y1, color)
        self.hline(x1, x2, y2, color)
        self.vline(x1, y1, y2, color)
        self.vline(x2, y1, y2, color)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx if rx > 0 else 0.0
                dy = (y - cy) / ry if ry > 0 else 0.0
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px[x, y]
                assert a in (0, 255), f"{name}: non-binary alpha {a} at ({x},{y})"
                if a == 255:
                    assert (r, g, b) != (0, 0, 0), f"{name}: pure black at ({x},{y})"
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r, g, b)} at ({x},{y})"
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j08-randoseru-bag-red (32x16, 2x1, C)
# Classic pair of boxy Japanese elementary school randoseru leather backpacks —
# one glossy crimson-red and one sleek dark navy-black.
# ---------------------------------------------------------------------------
def gen_randoseru_bag_red() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    mp1, mp2, mp3 = P["maple"][1:4]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    kr1, kr2, kr3, kr4, kr5 = P["kuro"][1:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    w5, w6 = P["white"][5], P["white"][6]
    st4, st5, st6 = P["steel"][4:7]
    y4, y5 = P["yellow"][4], P["yellow"][5]

    # Soft ground contact shadows beneath both upright randoseru bags
    c.ellipse(9.5, 13.4, 5.8, 1.8, sh)
    c.ellipse(22.5, 13.4, 5.8, 1.8, sh)

    # --- Left Bag: Glossy Crimson-Red Randoseru (x=3..14, y=2..13) ---
    # Top leather hanging loop & chrome harness mount (x=7..10, y=2..3)
    c.hline(8, 9, 2, rd4)
    c.set(7, 3, st5)
    c.set(10, 3, st4)

    # White padded leather back-cushion & left shoulder strap peeking on left (x=3..5, y=4..12)
    c.rect(3, 5, 4, 12, mp1)
    c.vline(4, 5, 11, cr6)
    c.vline(3, 6, 11, rd3)
    c.set(3, 5, rd4)

    # Main boxy randoseru body & side gusset (x=5..14, y=3..13)
    c.rect(5, 4, 14, 13, rd0)
    c.hline(6, 13, 3, mp2)
    # 3/4 rounded top dome of the kabuse leather cover (y=3..6)
    c.hline(6, 13, 4, rd4)
    c.hline(6, 12, 3, rd3)
    c.hline(6, 10, 4, rd5)
    c.set(7, 4, w6)  # glossy red enamel leather specular glint!
    c.set(8, 4, rd5)

    # Smooth full-length curved kabuse front flap (x=6..13, y=5..12)
    c.rect(6, 5, 12, 11, rd3)
    c.vline(6, 5, 10, rd4)
    c.vline(12, 5, 11, rd2)
    # Right side gusset depth + chrome Nasukan safety hook & yellow safety charm (x=13..14)
    c.vline(13, 5, 12, mp2)
    c.set(14, 7, st5)
    c.set(14, 8, y5)  # yellow elementary traffic-safety tag dangling on side hook
    c.set(14, 9, y4)

    # Decorative stitching & lower metal clasp plate (y=11..13)
    c.hline(7, 11, 10, rd4)
    c.hline(6, 12, 12, mp1)
    c.rect(8, 11, 10, 12, st5)
    c.set(9, 12, st6)  # gleaming silver turn-lock knob
    # Two decorative chrome studs near bottom of flap
    c.set(7, 11, st5)
    c.set(11, 11, st4)

    # --- Right Bag: Sleek Dark Navy-Black Randoseru (x=17..28, y=2..13) ---
    # Top leather loop & metal shoulder mount (x=21..24, y=2..3)
    c.hline(22, 23, 2, nv3)
    c.set(21, 3, st5)
    c.set(24, 3, st4)

    # Cream cushioned back pad & dark strap peeking on left (x=17..19, y=5..12)
    c.rect(17, 5, 18, 12, nv0)
    c.vline(18, 5, 11, cr5)
    c.vline(17, 6, 11, kr2)
    c.set(17, 5, nv3)

    # Main boxy navy-black leather body (x=19..28, y=3..13)
    c.rect(19, 4, 28, 13, sh)
    c.hline(20, 27, 3, nv1)
    # 3/4 rounded top dome with sleek blue-black leather sheen (y=3..5)
    c.hline(20, 26, 4, nv3)
    c.hline(20, 25, 3, nv2)
    c.set(21, 4, nv5)  # glossy leather top-left specular
    c.set(22, 4, nv4)

    # Smooth kabuse front flap in deep navy-kuro with royal-blue edge stitching (x=20..26, y=5..12)
    c.rect(20, 5, 26, 11, kr2)
    c.vline(20, 5, 10, nv3)  # subtle blue-stitch highlight along left flap edge
    c.vline(21, 5, 9, kr3)
    c.vline(26, 5, 11, nv1)
    # Right side gusset + chrome side D-ring
    c.vline(27, 5, 12, kr1)
    c.set(28, 7, st5)

    # Yellow reflective safety stripe across lower flap + chrome bottom lock plate
    c.hline(21, 25, 10, y5)
    c.set(25, 10, y4)
    c.rect(22, 11, 24, 12, st5)
    c.set(23, 12, st6)

    c.save("jp-j08-randoseru-bag-red")


# ---------------------------------------------------------------------------
# 2. jp-j08-uwabaki-shoes-pr (32x16, 2x1, C)
# Crisp pair of white Japanese school uwabaki indoor canvas shoes with blue
# toe bands beside a striped drawstring shoe bag.
# ---------------------------------------------------------------------------
def gen_uwabaki_shoes_pr() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]
    w3, w4, w5, w6 = P["white"][3:7]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    cr4, cr5, cr6 = P["cream"][4:7]
    rd3, rd4 = P["red"][3], P["red"][4]

    def draw_uwabaki(sx: int, sy: int) -> None:
        # Each shoe: width 6px (sx..sx+5), height 11px (sy..sy+10), pointing down-front in 3/4 view!
        c.rect(sx + 1, sy + 2, sx + 5, sy + 11, sh)
        c.set(sx, sy + 10, sh)

        # Outer shoe contour with rounded heel & rounded toe cap
        c.rect(sx, sy + 1, sx + 5, sy + 9, cw1)
        c.hline(sx + 1, sx + 4, sy, cw1)
        c.hline(sx + 1, sx + 4, sy + 10, bl2)  # classic blue-trimmed rubber front toe bumper!

        # White canvas body (sx+1..sx+4, sy+1..sy+9)
        c.rect(sx + 1, sy + 1, sx + 4, sy + 9, w5)
        c.vline(sx + 1, sy + 1, sy + 8, w6)
        c.vline(sx + 4, sy + 2, sy + 8, cw3)

        # Dark recessed foot opening collar at upper half (sx+1..sx+4, sy+1..sy+4)
        c.rect(sx + 1, sy + 1, sx + 4, sy + 4, cw0)
        c.rect(sx + 2, sy + 2, sx + 3, sy + 4, cr5)  # pale cream insole peek
        c.hline(sx + 2, sx + 3, sy + 1, nv1)          # heel shadow inside collar

        # Elastic blue instep band across mid-foot (sy+5)
        c.hline(sx + 1, sx + 4, sy + 5, bl4)
        c.set(sx + 1, sy + 5, bl5)

        # Crisp white canvas vamp (sy+6..sy+7)
        c.hline(sx + 1, sx + 4, sy + 6, w6)
        c.hline(sx + 1, sx + 3, sy + 7, w6)
        c.set(sx + 4, sy + 7, cw4)

        # Iconic Cobalt-Blue Rubber Toe Cap Band! (sy+8..sy+9)
        c.hline(sx + 1, sx + 4, sy + 8, bl4)
        c.set(sx + 1, sy + 8, bl5)
        c.set(sx + 4, sy + 8, bl3)
        c.hline(sx + 1, sx + 4, sy + 9, w6)  # bright white rubber tip below blue toe band

    # Left & Right paired white uwabaki shoes (x=2..7 and x=9..14)
    draw_uwabaki(2, 3)
    draw_uwabaki(9, 3)

    # --- Right: Quilted Striped Cotton Uwabaki Shoe Bag (x=17..29, y=2..14) ---
    c.rect(19, 6, 29, 14, sh)
    c.set(18, 13, sh)

    # Red carry strap loop & silver D-ring clasp at top (x=21..26, y=2..4)
    c.hline(22, 24, 2, rd4)
    c.set(21, 3, rd4)
    c.set(25, 3, rd3)
    c.set(23, 3, P["steel"][5])  # D-ring metal loop

    # Gathered ruffled top fabric collar above drawstring (x=19..27, y=4..5)
    c.hline(20, 26, 4, w6)
    c.set(21, 4, bl4)
    c.set(24, 4, bl4)
    # Red drawstring cord cinch + dangling cord knot on right (y=5..7)
    c.hline(19, 27, 5, rd3)
    c.set(20, 5, rd4)
    c.set(28, 6, rd4)
    c.set(29, 7, rd3)

    # Quilted vertical sky-blue & white striped pouch body (x=18..28, y=6..13)
    c.rect(18, 6, 28, 13, nv1)
    for y in range(6, 11):
        for x in range(19, 28):
            if (x - 19) % 2 == 0:
                c.set(x, y, w6 if x < 24 else w5)
            else:
                c.set(x, y, bl5 if x < 23 else bl4)
    # Reinforced navy-denim lower bottom band of shoe bag (y=11..12)
    c.rect(19, 11, 27, 12, nv3)
    c.hline(19, 23, 11, nv4)
    c.hline(19, 27, 12, nv2)

    # Crisp stitched white cloth name-tag patch on center of bag (x=21..25, y=8..9)
    c.rect(21, 8, 25, 9, w6)
    c.set(22, 8, nv2)  # tiny handwritten name ink dots
    c.set(24, 8, nv2)

    c.save("jp-j08-uwabaki-shoes-pr")


# ---------------------------------------------------------------------------
# 3. jp-j08-bento-yakisoba-br (32x16, 2x1, C)
# School lunch spread: open red bento box, iconic yakisoba-pan noodle bun in
# clear wrapper and small white school milk carton with straw.
# ---------------------------------------------------------------------------
def gen_bento_yakisoba_br() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:6]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    y3, y4, y5 = P["yellow"][3:6]
    fl3, fl4, fl5, fl6 = P["foliage"][3:7]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2:7]
    o3, o4, o5 = P["orange"][3:6]
    dw1, dw2, dw3, dw4 = P["darkwood"][1:5]
    gl4, gl5, gl6 = P["glass"][4:7]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]

    # Contact shadows (bento box + yakisoba-pan + milk carton)
    c.rect(2, 5, 13, 14, sh)
    c.ellipse(19.2, 12.2, 4.8, 2.3, sh)
    c.rect(25, 7, 30, 14, sh)

    # --- Left: Open Red Lacquer Bento Box + Waribashi Chopsticks (x=1..13, y=3..14) ---
    c.rect(1, 3, 12, 12, rd1)
    # Bento top rim & center divider (x=1..12, y=3..10)
    c.box(1, 3, 12, 10, rd4)
    c.hline(1, 11, 3, rd5)
    c.vline(1, 3, 10, rd5)
    c.vline(7, 4, 9, kr1)  # black lacquer inner partition
    # 3/4 red front wall of bento box (y=11..12)
    c.hline(2, 11, 11, rd3)
    c.hline(2, 11, 12, rd2)

    # Left bento compartment (x=2..6, y=4..9): Fluffy white rice + bright red Hinomaru umeboshi!
    c.rect(2, 4, 6, 9, w6)
    c.hline(2, 6, 9, cw4)
    c.set(6, 5, w5)
    c.set(6, 8, cw4)
    # Plump crimson umeboshi plum in center of rice + black sesame dots
    c.rect(4, 6, 5, 7, rd3)
    c.set(4, 6, rd4)
    c.set(3, 5, kr1)
    c.set(5, 8, kr1)

    # Right bento compartment (x=8..11, y=4..9): Golden tamagoyaki + red tako-wiener + green broccoli!
    c.rect(8, 4, 11, 9, kr1)
    # Rolled golden tamagoyaki omelet slices (top-right: x=8..11, y=4..5)
    c.rect(8, 4, 11, 5, y4)
    c.set(8, 4, y5)
    c.set(10, 4, y5)
    c.set(9, 5, o3)
    # Red octopus sausage wiener (bottom-left of side dish bay: x=8..9, y=6..8)
    c.rect(8, 6, 9, 8, rd4)
    c.set(8, 6, rd5)
    c.set(9, 8, rd2)
    # Fresh green broccoli floret (bottom-right: x=10..11, y=6..9)
    c.rect(10, 6, 11, 9, fl4)
    c.set(10, 6, fl6)
    c.set(11, 7, fl5)
    c.set(11, 9, fl3)

    # Wooden disposable waribashi chopsticks in red paper hashibukuro sleeve in front (x=2..12, y=13..14)
    c.rect(2, 13, 5, 14, rd3)   # red paper chopstick sleeve end
    c.set(2, 13, rd4)
    c.set(4, 13, w6)            # white accent band on sleeve
    c.hline(6, 12, 13, cr6)     # twin pale wood chopsticks
    c.hline(6, 12, 14, cd4)

    # --- Center: Iconic Yakisoba-Pan in Clear Crinkly Cellophane Wrapper (x=14..23, y=6..13) ---
    # Clear cellophane wrapper crimped fan ends hugging left & right tips of bun (x=14 and x=23)
    c.vline(14, 8, 10, gl5)
    c.set(14, 8, w6)
    c.vline(23, 8, 10, gl5)
    c.set(23, 9, gl6)

    # Plump golden-brown oblong koppepan hotdog roll (x=15..22, y=6..12)
    c.rect(15, 7, 22, 11, cd2)
    c.hline(16, 21, 6, cd3)
    c.hline(16, 21, 12, gl4)  # crisp clear wrapper bottom edge

    # Upper golden bread roll half (y=6..7)
    c.hline(16, 21, 6, o5)
    c.set(17, 6, cd6)         # warm bakery bread glaze highlight
    c.set(18, 6, w6)          # cellophane specular glint over top of bun!
    c.hline(15, 22, 7, o4)
    c.set(15, 7, o5)

    # Savory dark-sauce Yakisoba noodles stuffed down the center cleft (x=15..22, y=8..9)
    c.rect(15, 8, 22, 9, dw2)
    c.set(16, 8, dw4)
    c.set(17, 9, cd3)
    c.set(20, 8, dw4)
    c.set(21, 9, dw3)
    # Bright red beni-shoga pickled ginger & green aonori seaweed garnish in center!
    c.set(18, 8, rd5)
    c.set(19, 9, rd4)
    c.set(17, 8, fl5)
    c.set(20, 9, fl5)

    # Lower golden bread roll half + white paper/cellophane cradle band (y=10..11)
    c.hline(15, 22, 10, o4)
    c.set(16, 10, o5)
    c.hline(16, 21, 11, gl6)
    c.set(17, 11, w6)
    c.set(20, 11, cw4)

    # --- Right: Classic 200ml Japanese School Milk Carton with Bendy Straw (x=25..30, y=1..13) ---
    # Slender bendy drinking straw poking out top of gable roof (x=27..29, y=1..4)
    c.vline(27, 2, 4, w6)
    c.set(27, 1, rd4)  # red stripe on straw bend
    c.set(28, 1, w6)
    c.set(29, 1, rd4)

    # Peaked gable-top carton roof (x=25..29, y=4..6)
    c.hline(26, 28, 4, cw4)
    c.set(26, 4, w6)
    c.rect(25, 5, 29, 6, w6)
    c.vline(29, 5, 6, cw3)
    c.hline(25, 29, 6, bl4)  # blue gable collar stripe

    # Square white-and-sky-blue 200ml milk carton body (x=25..29, y=7..13)
    c.rect(25, 7, 29, 13, cw3)
    c.rect(25, 7, 28, 12, w6)
    # Classic sky-blue kyushoku milk label band & tiny red seal dot
    c.rect(25, 9, 28, 11, bl4)
    c.vline(25, 9, 11, bl5)
    c.set(27, 10, w6)
    c.set(26, 8, rd4)
    # Shaded right side face of carton (x=29, y=7..12)
    c.vline(29, 7, 12, cw3)
    c.vline(29, 9, 11, bl2)

    c.save("jp-j08-bento-yakisoba-br")


# ---------------------------------------------------------------------------
# 4. jp-j08-chalk-eraser-set (32x16, 2x1, C)
# Small classroom desk set: colorful chalk box, orange-felt blackboard eraser
# and navy cloth-bound class attendance book.
# ---------------------------------------------------------------------------
def gen_chalk_eraser_set() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4 = P["kuro"][1:5]
    gr1, gr2, gr3, gr4, gr5 = P["green"][1:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    w4, w5, w6 = P["white"][4:7]
    cw3, cw4, cw5 = P["coolwhite"][3:6]
    y3, y4, y5 = P["yellow"][3:6]
    pk3, pk4, pk5 = P["pink"][3:6]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    o1, o2, o3, o4, o5 = P["orange"][1:6]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    st4, st5 = P["steel"][4], P["steel"][5]

    # Contact shadows (chalk box + duster eraser + attendance ledger)
    c.rect(3, 6, 11, 13, sh)
    c.rect(13, 8, 19, 14, sh)
    c.rect(21, 4, 30, 14, sh)

    # --- Left: Open Classroom Box of Colorful Chalk + Loose Chalk Sticks (x=2..10, y=4..14) ---
    # Open cardboard box rear rim & inner dark tray (x=2..10, y=4..7)
    c.rect(2, 4, 10, 12, gr1)
    c.rect(3, 4, 9, 7, kr1)
    # Row of colorful pastel chalk sticks standing inside open box (x=3..9, y=4..7)!
    c.vline(3, 4, 7, w6)   # snow-white chalk
    c.vline(4, 5, 7, cw4)
    c.vline(5, 4, 7, y5)   # bright yellow chalk
    c.vline(6, 5, 7, pk4)  # sakura-pink chalk
    c.set(6, 4, pk5)
    c.vline(7, 4, 7, gl6)  # sky-blue chalk
    c.vline(8, 5, 7, w6)   # white chalk
    c.vline(9, 4, 7, o4)   # coral-orange chalk

    # Retro green-and-cream Japanese school chalk box front sleeve (x=2..10, y=7..12)
    c.rect(2, 7, 10, 12, gr2)
    c.rect(2, 7, 9, 11, gr3)
    c.hline(2, 9, 7, y4)   # crisp yellow top border trim on chalk box
    # Cream label band across box front
    c.rect(3, 8, 8, 10, cr6)
    c.hline(4, 7, 9, gr3)
    c.set(4, 9, P["red"][4])

    # Two loose chalk sticks resting diagonally/horizontally in front of box (x=3..10, y=13..14)
    c.hline(3, 6, 14, w6)
    c.set(7, 14, cw4)
    c.hline(7, 10, 13, pk5)
    c.set(10, 13, pk3)

    # --- Center: Iconic Orange-Grip Classroom Blackboard Eraser (Kokuban-keshi, x=12..18, y=6..13) ---
    # Lower dark charcoal-navy corduroy felt pad dusted with white chalk powder (x=12..18, y=10..13)
    c.rect(12, 10, 18, 13, kr1)
    c.rect(12, 10, 17, 12, kr3)
    # White chalk dust residue clinging along bottom edge of felt pad!
    c.set(12, 12, cw5)
    c.set(13, 12, cw4)
    c.set(15, 12, w5)
    c.set(17, 12, cw4)

    # Crisp white sponge cushion middle layer (x=12..18, y=9..10)
    c.hline(12, 17, 9, w6)
    c.set(18, 9, cw3)
    c.hline(12, 17, 10, cw4)

    # Rounded bright orange molded plastic/corduroy top cover with finger groove (x=12..18, y=6..8)
    c.rect(12, 6, 18, 8, o2)
    c.rect(12, 6, 17, 8, o4)
    c.hline(13, 16, 6, o5)
    c.set(13, 6, y5)          # bright top-left specular on orange grip
    c.hline(13, 16, 7, o3)    # molded center grip groove!
    c.hline(12, 17, 8, o5)

    # --- Right: Navy Cloth-Bound Class Attendance Book (Shussekibo, x=20..30, y=2..13) ---
    # Hardcover 3/4 book block with white page edges on bottom & right
    c.rect(20, 2, 29, 13, nv0)
    # White page block thickness along bottom (y=12..13) and right edge (x=29)
    c.hline(21, 28, 12, w6)
    c.hline(21, 28, 13, cw3)
    c.vline(29, 3, 12, cw4)

    # Navy cloth cover face (x=20..28, y=2..11)
    c.rect(20, 2, 28, 11, nv2)
    c.hline(21, 28, 2, nv4)
    # Dark cloth/ring spine along left edge (x=20..21, y=2..12)
    c.vline(20, 2, 12, nv1)
    c.vline(21, 2, 11, nv3)
    for ry in (4, 7, 10):
        c.set(20, ry, st5)  # subtle metal binder rivets/eyelets

    # Crisp vertical white paper title label strip ('出席簿') centered on navy cover (x=24..26, y=4..9)
    c.rect(24, 4, 26, 9, w6)
    c.set(25, 5, kr1)
    c.set(25, 7, kr1)
    c.set(25, 8, nv2)

    # Sticky colored class index tabs peeking out from right page edge (x=29..30)!
    c.set(30, 5, pk4)
    c.set(30, 8, y5)

    c.save("jp-j08-chalk-eraser-set")


# ---------------------------------------------------------------------------
# 5. jp-j08-love-letter-env (32x16, 2x1, C)
# Crisp white folded Japanese school love-letter envelope sealed with a tiny
# red heart sticker beside a pastel memo pad and pen.
# ---------------------------------------------------------------------------
def gen_love_letter_env() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w3, w4, w5, w6 = P["white"][3:7]
    cw1, cw2, cw3, cw4, cw5 = P["coolwhite"][1:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    pk2, pk3, pk4, pk5 = P["pink"][2:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    st4, st5, st6 = P["steel"][4:7]
    bl4 = P["blue"][4]

    # Contact shadows (love-letter envelope + pastel memo pad + gel pen)
    c.rect(3, 6, 17, 14, sh)
    c.rect(19, 5, 27, 14, sh)
    c.rect(28, 4, 30, 14, sh)

    # --- Left: Crisp White Love-Letter Envelope Sealed with Red Heart Sticker (x=2..16, y=4..13) ---
    # Envelope outer silhouette & 1px paper thickness edge at bottom
    c.rect(2, 4, 16, 13, cw1)
    c.rect(2, 4, 15, 12, w6)
    c.hline(3, 15, 12, cw4)  # subtle 3/4 bottom paper edge shading
    c.vline(15, 5, 12, w5)
    # Soft pastel-pink inner lining blush peeking subtly along top fold
    c.hline(3, 14, 4, pk5)
    c.hline(4, 13, 4, w6)

    # Lower back-fold diagonal creases rising from bottom corners toward center
    c.set(3, 11, cw3)
    c.set(4, 10, cw4)
    c.set(5, 9, cw4)
    c.set(14, 11, cw3)
    c.set(13, 10, cw4)
    c.set(12, 9, cw4)

    # Crisp triangular top V-flap crease lines converging from (2,5)/(15,5) down to (9,9)
    c.set(3, 5, cw3)
    c.set(4, 6, cw3)
    c.set(5, 7, cw3)
    c.set(6, 7, cw2)
    c.set(7, 8, cw2)
    c.set(14, 5, cw3)
    c.set(13, 6, cw3)
    c.set(12, 7, cw3)
    c.set(11, 7, cw2)
    c.set(10, 8, cw2)

    # Iconic Plump Crimson-Red Heart Sticker sealing the envelope flap! (x=7..11, y=7..10)
    # Classic 5x4 pixel heart shape:
    #   . R . R .   (x=8, x=10 at y=7)
    #   R R R R R   (x=7..11 at y=8)
    #   . R R R .   (x=8..10 at y=9)
    #   . . R . .   (x=9 at y=10)
    c.set(8, 7, rd5)
    c.set(10, 7, rd4)
    c.hline(7, 11, 8, rd4)
    c.set(7, 8, pk4)  # cute glossy pink-white specular glint on top-left lobe of heart!
    c.set(8, 8, rd5)
    c.set(11, 8, rd3)
    c.hline(8, 10, 9, rd3)
    c.set(8, 9, rd4)
    c.set(9, 10, rd2)

    # --- Right-Center: Pastel Sakura-Pink & Cream Memo Pad (x=18..26, y=3..13) ---
    c.rect(18, 3, 26, 13, pk2)
    # Memo pad stacked paper edge thickness at bottom (y=12..13)
    c.hline(19, 25, 12, cr4)
    # Sakura-pink top glue-bound header bar with tiny decorative corner bow/dot (x=18..25, y=3..4)
    c.rect(18, 3, 25, 4, pk4)
    c.hline(18, 24, 3, pk5)
    c.set(19, 4, rd4)  # tiny cherry/heart motif on memo header

    # Pastel cream-white note page with neat handwritten lines & tiny heart doodle (x=18..25, y=5..11)
    c.rect(18, 5, 25, 11, cr6)
    c.vline(18, 5, 11, w6)
    # Delicate ruled writing lines / handwritten confession draft
    c.hline(19, 23, 6, bl4)
    c.hline(19, 24, 8, pk4)
    c.hline(19, 21, 10, bl4)
    # Tiny red heart doodle at bottom-right of memo sheet!
    c.set(23, 10, rd4)
    c.set(24, 10, pk4)

    # --- Far Right: Cute Sakura-Pink Click Gel Pen (x=28..29, y=2..13) ---
    c.set(28, 2, w6)     # white click plunger button at top
    c.vline(28, 3, 8, pk4)
    c.set(28, 4, pk5)
    c.vline(29, 3, 6, st5)  # silver pocket clip on right side of pen cap!
    c.vline(29, 7, 8, pk3)
    # White rubber comfort grip (y=9..11)
    c.rect(28, 9, 29, 11, w6)
    c.vline(29, 9, 11, cw3)
    # Tapered silver metal cone & fine ink nib tip at bottom (y=12..13)
    c.set(28, 12, st6)
    c.set(29, 12, st4)
    c.set(28, 13, P["navy"][1])

    c.save("jp-j08-love-letter-env")


# ---------------------------------------------------------------------------
# 6. jp-j08-textbook-stack-jp (32x16, 2x1, C)
# Neat stack of colorful Japanese textbooks, open ring notebook and zippered
# canvas pencil case with pens peeking out.
# ---------------------------------------------------------------------------
def gen_textbook_stack_jp() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    gr1, gr2, gr3, gr4 = P["green"][1:5]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    st4, st5, st6 = P["steel"][4:7]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    tl4 = P["teal"][4]

    # Contact shadows (textbook stack + ring notebook + pencil case)
    c.rect(2, 6, 12, 14, sh)
    c.rect(14, 5, 23, 14, sh)
    c.rect(25, 6, 31, 14, sh)

    # --- Left: Neat 3-Layer Stack of Colorful Japanese B5 Textbooks (x=1..11, y=2..13) ---
    # 1) Bottom Textbook: Emerald-Green Science Textbook (x=1..11, y=9..13)
    c.rect(1, 10, 11, 13, gr1)
    c.hline(1, 10, 11, gr3)
    c.hline(2, 10, 12, cr5)  # white/cream page block front edge
    c.vline(10, 10, 12, cw3)
    c.vline(1, 10, 12, gr4)  # green spine on left

    # 2) Middle Textbook: Cobalt-Blue Math Textbook shifted 1px right (x=2..11, y=6..10)
    c.rect(2, 7, 11, 10, bl1)
    c.hline(2, 10, 8, bl4)
    c.hline(3, 10, 9, w6)    # crisp white page block front edge
    c.vline(10, 7, 9, cw4)
    c.vline(2, 7, 9, bl5)    # blue spine on left

    # 3) Top Textbook: Warm Vermilion/Coral Kokugo (Japanese) Textbook (x=1..10, y=2..8)
    c.rect(1, 2, 10, 8, rd2)
    # Front/right white page thickness under top cover (y=7..8)
    c.hline(2, 9, 7, w6)
    c.hline(2, 9, 8, cr4)
    c.vline(10, 3, 7, cw4)
    # Colorful top cover art (x=1..9, y=2..6)
    c.rect(1, 2, 9, 6, rd4)
    c.hline(1, 9, 2, o5)
    c.vline(1, 2, 7, rd5)   # spine highlight
    # Classic white vertical Japanese title rectangle + small teal/gold illustration motif
    c.rect(7, 3, 8, 5, w6)
    c.set(4, 4, y5)
    c.set(3, 5, tl4)
    c.set(4, 5, gl6)

    # --- Center: Spiral Ring B5 Campus Study Notebook (x=13..22, y=3..13) ---
    c.rect(14, 3, 22, 13, cw2)
    # Layered page edge at bottom (y=12..13)
    c.hline(15, 21, 12, cw4)
    # Crisp white open ruled notebook sheet (x=14..21, y=3..11)
    c.rect(14, 3, 21, 11, w6)
    # Pastel sky-blue Campus header strip across top (y=3..4)
    c.hline(15, 21, 3, gl6)
    c.hline(15, 21, 4, gl5)
    # Silver wire spiral binding rings along left spine (x=13..14, y=3..11)!
    for ry in range(4, 12):
        if ry % 2 == 0:
            c.set(13, ry, st6)
            c.set(14, ry, st4)
        else:
            c.set(13, ry, sh)
            c.set(14, ry, cw3)
    # Neat horizontal study notes & red teacher/self-study circle mark!
    c.hline(16, 20, 6, cw3)
    c.set(16, 6, kr2)
    c.set(18, 6, kr2)
    c.hline(16, 19, 8, cw3)
    c.set(17, 8, kr2)
    c.hline(16, 20, 10, cw3)
    # Bright red circle/check mark in lower-right corner of notebook
    c.set(19, 9, rd4)
    c.set(20, 10, rd4)

    # --- Right: Unzipped Two-Tone Canvas Pencil Case with Pens Peeking Out (x=24..30, y=3..13) ---
    # Open dark interior mouth at top (x=25..29, y=4..7) + colorful pens sticking up!
    c.rect(25, 5, 29, 7, nv1)
    # 1) Yellow mechanical pencil with white eraser cap on left (x=25, y=3..6)
    c.set(25, 3, w6)
    c.vline(25, 4, 6, y5)
    # 2) Red grading pen in center (x=27, y=2..6)
    c.set(27, 2, rd5)
    c.vline(27, 3, 6, rd4)
    # 3) Sky-blue highlighter on right (x=28..29, y=4..6)
    c.set(28, 4, bl5)
    c.vline(28, 5, 6, bl4)

    # Plump two-tone cream & navy zippered canvas pouch body (x=24..30, y=7..13)
    c.rect(24, 7, 30, 13, nv1)
    # Silver zipper teeth rim & golden brass zipper pull tab at y=7
    c.hline(25, 29, 7, st5)
    c.set(24, 7, y5)  # brass zipper pull tab on left!
    c.set(24, 8, y4)
    # Upper cream canvas panel (y=8..10) + lower navy denim base (y=11..12)
    c.rect(25, 8, 29, 10, cr6)
    c.vline(29, 8, 10, cr4)
    c.rect(25, 11, 29, 12, nv3)
    c.hline(25, 27, 11, nv4)

    c.save("jp-j08-textbook-stack-jp")


# ---------------------------------------------------------------------------
# 7. jp-j08-school-bag-loafer (32x16, 2x1, C)
# Navy canvas Japanese high-school shoulder bag (sukuba) decorated with cute
# mascot charm beside polished brown school loafers.
# ---------------------------------------------------------------------------
def gen_school_bag_loafer() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    w5, w6 = P["white"][5], P["white"][6]
    cr4, cr5, cr6 = P["cream"][4:7]
    pk3, pk4, pk5 = P["pink"][3:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    st4, st5, st6 = P["steel"][4:7]
    dw0, dw1, dw2, dw3, dw4, dw5 = P["darkwood"]
    wd2, wd3, wd4, wd5 = P["wood"][2:6]
    cd4, cd5 = P["cedar"][4], P["cedar"][5]

    # Contact shadows (navy sukuba bag + pair of brown loafers)
    c.rect(3, 7, 17, 14, sh)
    c.rect(20, 6, 24, 14, sh)
    c.rect(26, 6, 30, 14, sh)

    # --- Left: Classic Navy High-School Shoulder Bag (Sukuba, x=2..18, y=2..13) ---
    # Arched grey-webbing twin shoulder handles rising at top with open gap (x=7..13, y=2..4)
    c.hline(8, 12, 2, cw4)
    c.set(8, 2, cw5)
    c.set(7, 3, cw4)
    c.set(13, 3, cw3)
    c.set(7, 4, cw5)
    c.set(13, 4, cw3)

    # Boxy rectangular 3/4 navy canvas/faux-leather sukuba body (x=2..17, y=4..13)
    c.rect(2, 4, 17, 13, nv0)
    # 3/4 top zippered panel (x=3..16, y=4..6)
    c.rect(3, 4, 16, 6, nv3)
    c.hline(3, 15, 4, nv4)
    c.hline(4, 15, 5, st5)  # top metal zipper line across bag top!
    c.set(5, 5, st6)        # zipper slider

    # Iconic light-grey vinyl piping border around front face of sukuba (x=3..16, y=6..12)
    c.box(3, 6, 15, 12, cw4)
    c.hline(3, 14, 6, cw5)
    c.vline(3, 6, 11, cw5)
    # Shaded right gusset side of bag (x=16..17, y=5..12)
    c.vline(16, 5, 12, nv2)
    c.vline(17, 6, 12, nv1)

    # Navy front face & front zippered organizer pocket (x=4..14, y=7..11)
    c.rect(4, 7, 14, 11, nv2)
    c.hline(5, 13, 8, st4)  # front pocket zipper seam
    # Continues twin handle straps stitched vertically down front face (x=7 and x=12, y=7..11)
    c.vline(7, 7, 11, nv1)
    c.vline(12, 7, 11, nv1)
    # Crisp silver/white school crest emblem printed on front center pocket
    c.set(9, 9, w6)
    c.set(10, 9, cw4)
    c.set(9, 10, y4)

    # Adorable Plump Cream-and-Pink Bunny Plush Keychain Charm dangling from right handle! (x=14..18, y=6..11)
    c.set(13, 6, y5)   # golden ball-chain link attached to right handle base
    # Two cute bunny ears (x=15 & x=17, y=6..7)
    c.set(15, 6, cr6)
    c.set(15, 7, pk4)
    c.set(17, 6, cr5)
    c.set(17, 7, pk4)
    # Plump round cream plush head/body (x=15..18, y=8..11)
    c.rect(15, 8, 17, 11, cr5)
    c.rect(15, 8, 16, 10, cr6)
    c.set(15, 9, kr1)  # tiny bead eye
    c.set(17, 9, kr1)  # tiny bead eye
    c.set(16, 10, pk4) # pink ribbon/nose!
    c.set(18, 9, cr4)

    # --- Right: Pair of Polished Brown Leather High-School Penny Loafers (x=19..30, y=4..13) ---
    fw2, fw3, fw4, fw5 = P["floorwood"][2:6]

    def draw_brown_loafer(lx: int, ly: int) -> None:
        # Width 5px (lx..lx+4), length 10px (ly..ly+9) with rounded heel & toe!
        c.rect(lx, ly + 1, lx + 4, ly + 8, dw1)
        c.hline(lx + 1, lx + 3, ly, dw2)
        c.hline(lx + 1, lx + 3, ly + 9, sh)  # dark rubber sole front tip

        # Rich polished chestnut-mahogany leather upper (lx+1..lx+3, ly+1..ly+8)
        c.rect(lx + 1, ly + 1, lx + 3, ly + 8, fw3)
        c.vline(lx + 1, ly + 2, ly + 7, fw4)
        c.vline(lx + 3, ly + 2, ly + 8, dw4)

        # Dark cushioned heel opening (lx+1..lx+3, ly+1..ly+3)
        c.rect(lx + 1, ly + 1, lx + 3, ly + 3, sh)
        c.set(lx + 2, ly + 2, cd5)  # warm tan leather inner insole peek!
        c.set(lx + 2, ly + 3, cd4)

        # Classic penny-loafer leather saddle strap across instep (ly+4)
        c.hline(lx + 1, lx + 3, ly + 4, dw2)
        c.set(lx + 2, ly + 4, y5)   # gleaming brass penny glint in strap slot!

        # Glossy polished rounded leather toe vamp (ly+5..ly+7) + dark welt sole (ly+8)
        c.set(lx + 1, ly + 5, fw5)
        c.set(lx + 1, ly + 6, cd5)  # crisp polished leather specular glint on toe!
        c.set(lx + 2, ly + 6, fw4)
        c.set(lx + 2, ly + 7, fw3)
        c.hline(lx + 1, lx + 3, ly + 8, kr2)  # dark rubber sole welt

    draw_brown_loafer(19, 4)
    draw_brown_loafer(25, 4)

    c.save("jp-j08-school-bag-loafer")


# ---------------------------------------------------------------------------
# 8. jp-j08-cleaning-bucket-r (32x16, 2x1, C)
# Blue plastic school cleaning bucket filled with soapy water, wrung white
# floor rag draped over rim and small hand brush.
# ---------------------------------------------------------------------------
def gen_cleaning_bucket_r() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    bl0, bl1, bl2, bl3, bl4, bl5 = P["blue"]
    nv1, nv2 = P["navy"][1], P["navy"][2]
    gl4, gl5, gl6 = P["glass"][4:7]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    st3, st4, st5, st6 = P["steel"][3:7]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    rd3, rd4 = P["red"][3], P["red"][4]
    tl1, tl2, tl3, tl4, tl5 = P["teal"][1:6]
    sw1, sw2, sw3, sw4, sw5 = P["straw"][1:6]
    cd3, cd4 = P["cedar"][3], P["cedar"][4]

    # Contact shadows (cleaning bucket + hand-brush & dustpan)
    c.ellipse(10.5, 13.0, 6.2, 2.0, sh)
    c.ellipse(24.5, 12.6, 5.2, 2.1, sh)

    # --- Left-Center: Blue Plastic School Cleaning Bucket with Soapy Water & White Zokin Rag (x=3..17, y=2..13) ---
    # Tapered cylindrical blue plastic bucket body (x=5..15, y=5..13)
    c.rect(5, 6, 15, 12, bl0)
    c.hline(6, 14, 13, nv1)
    # Smooth tapered bucket wall shading (left bright sky-blue -> right deep cobalt)
    for y in range(6, 13):
        inset = 1 if y >= 11 else 0
        for x in range(5 + inset, 16 - inset):
            if x == 5 + inset or x == 15 - inset:
                c.set(x, y, nv1 if x > 10 else bl1)
            elif x <= 8:
                c.set(x, y, bl4)
            elif x <= 12:
                c.set(x, y, bl3)
            else:
                c.set(x, y, bl2)
    # Molded horizontal plastic reinforcement rib below rim (y=7)
    c.hline(5, 15, 7, bl2)
    c.hline(6, 10, 7, bl5)

    # Curved steel wire bail handle arcing behind/right with yellow plastic hand-grip (x=9..17, y=2..8)
    c.hline(10, 13, 2, y5)     # classic yellow plastic roller grip on wire bail!
    c.set(9, 3, st5)
    c.set(14, 3, st6)
    c.set(15, 4, st5)
    c.set(16, 5, st4)
    c.set(16, 6, st3)

    # Wide 3/4 oval blue plastic bucket rim (x=4..16, y=3..6)
    c.ellipse(10.0, 5.0, 6.0, 2.2, bl1)
    c.ellipse(10.0, 4.9, 5.4, 1.8, bl5)
    # Shimmering soapy aqua water + white soap suds bubbles inside bucket! (x=6..14, y=4..6)
    c.ellipse(10.0, 5.1, 4.4, 1.3, gl5)
    c.set(11, 5, gl6)
    c.set(12, 4, w6)   # frothy white soap foam cluster
    c.set(13, 5, w6)
    c.set(10, 4, gl6)
    c.set(9, 5, w6)    # soap bubble glint

    # Wrung White Cotton Zokin Floor Rag draped neatly over front-left bucket rim! (x=4..9, y=5..11)
    c.rect(4, 6, 8, 11, cw2)
    c.rect(5, 5, 8, 10, w5)
    c.vline(5, 5, 10, w6)
    c.hline(5, 8, 5, w6)
    c.vline(8, 6, 10, cw4)
    # Classic Japanese school zokin red X-stitch sewing thread visible on cloth!
    c.set(6, 7, rd4)
    c.set(7, 8, rd3)
    c.set(6, 9, cw3)

    # --- Right: Compact Classroom Teal Dustpan & Straw Hand-Whisk Brush (x=19..30, y=3..13) ---
    # Teal plastic dustpan (chiritori) resting on floor facing left (x=19..27, y=7..13)
    c.rect(19, 8, 26, 13, tl1)
    c.rect(20, 8, 25, 12, tl3)
    # Raised back & side walls of dustpan + short handle on right
    c.hline(20, 25, 8, tl5)
    c.hline(20, 25, 12, tl4)
    c.vline(25, 8, 12, tl2)
    c.hline(26, 28, 10, tl4)  # short dustpan grip handle on right
    c.hline(26, 28, 11, tl2)
    # Pale grey rubber dust-lip along open left front edge of dustpan (x=19, y=8..12)
    c.vline(19, 8, 12, cw5)

    # Small woven straw hand-broom (ko-bouki) resting diagonally over the dustpan (x=21..29, y=3..11)
    # Red-cloth-wrapped short broom handle pointing top-right (x=26..29, y=3..6)
    c.set(29, 3, rd4)
    c.set(28, 4, rd4)
    c.set(29, 4, rd3)
    c.set(27, 5, rd4)
    c.set(28, 5, rd3)
    # Red twine binding collar around straw bundle neck (x=25..27, y=6..7)
    c.set(26, 6, y5)
    c.set(27, 6, rd3)
    c.set(25, 7, rd4)
    # Fanned golden-straw whisk bristles sweeping down-left into dustpan tray (x=21..26, y=7..11)
    c.rect(22, 8, 25, 10, sw4)
    c.hline(21, 24, 9, sw5)
    c.hline(21, 24, 10, sw3)
    c.set(23, 7, sw5)
    c.set(24, 7, sw4)
    c.set(21, 11, sw4)
    c.set(22, 11, cd3)
    c.set(25, 9, cd4)

    c.save("jp-j08-cleaning-bucket-r")


# ---------------------------------------------------------------------------
# 9. jp-j08-sakura-petals-fl (32x16, 2x1, C)
# Delicate walkable ground decal cluster of scattered pastel-pink and cream
# sakura cherry blossom petals drifted on school pavement.
# ---------------------------------------------------------------------------
def gen_sakura_petals_fl() -> None:
    c = Canvas(32, 16)
    # Flat walkable decal: zero tall shadow ellipses; only 1px ultra-soft petal-edge ground contact
    # accents under the thicker drifted crescent so it blends seamlessly onto ANY floor/asphalt tile!
    pv1 = P["pavement"][1]
    pk1, pk2, pk3, pk4, pk5 = P["pink"][1:6]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    kn4, kn5 = P["kinari"][4], P["kinari"][5]
    w5, w6 = P["white"][5], P["white"][6]
    rd3 = P["red"][3]

    # --- 1. Main Wind-Drifted Crescent Bank of Sakura Petals (left-center: x=4..19, y=4..13) ---
    # Subtle 1px contact under-rim on south edge of layered drift
    for sx, sy in [(6, 11), (7, 12), (8, 12), (10, 13), (11, 13), (13, 13), (14, 12), (16, 11), (17, 10)]:
        c.set(sx, sy, pv1)

    # Layered soft rose, sakura-pink, cream & snow-white drifted petal cluster (organic crescent curve)
    drift_pixels = [
        # Upper-left tip of crescent (x=4..8, y=5..8)
        (5, 5, pk5), (6, 5, w6), (4, 6, pk4), (5, 6, pk5), (6, 6, pk3),
        (5, 7, cr6), (6, 7, pk4), (7, 7, pk5), (8, 7, w6),
        # Thick middle belly of drifted petal bank (x=6..16, y=8..12)
        (6, 8, pk3), (7, 8, pk5), (8, 8, pk4), (9, 8, cr6), (10, 8, pk5), (11, 8, pk3),
        (6, 9, pk4), (7, 9, w6), (8, 9, pk3), (9, 9, pk5), (10, 9, pk4), (11, 9, w6), (12, 9, pk5), (13, 9, pk4),
        (6, 10, pk2), (7, 10, pk4), (8, 10, pk5), (9, 10, pk3), (10, 10, cr6), (11, 10, pk4), (12, 10, pk3), (13, 10, pk5), (14, 10, cr5),
        (7, 11, pk3), (8, 11, pk4), (9, 11, w5), (10, 11, pk5), (11, 11, pk3), (12, 11, pk4), (13, 11, kn5), (14, 11, pk3),
        (9, 12, pk3), (10, 12, pk4), (11, 12, pk5), (12, 12, pk2), (13, 12, pk4),
        # Rightward curve lifting gently with the breeze (x=14..18, y=7..10)
        (14, 8, pk5), (15, 8, w6), (16, 8, pk4),
        (14, 9, pk3), (15, 9, pk5), (16, 9, cr6), (17, 9, pk4),
        (15, 10, pk4), (16, 10, pk3),
    ]
    for x, y, col in drift_pixels:
        c.set(x, y, col)

    # Two fallen whole 5-petal tiny Somei-Yoshino sakura blossoms nestled in the drift with crimson stamen centers!
    # Blossom 1 at (8, 9):
    c.set(8, 9, rd3)   # crimson stamen heart
    c.set(8, 8, w6)
    c.set(7, 9, pk5)
    c.set(9, 9, w6)
    c.set(7, 10, pk5)
    c.set(9, 10, pk4)

    # Blossom 2 fallen slightly apart at (18, 6):
    c.set(18, 7, pv1)
    c.set(18, 6, pk2)  # dark pink calyx center
    c.set(18, 5, pk5)
    c.set(17, 6, w6)
    c.set(19, 6, pk5)
    c.set(17, 7, pk4)
    c.set(19, 7, cr6)

    # --- 2. Graceful Wind-Scattered Individual Sakura Petals Trailing Across Pavement (x=2..30, y=2..14) ---
    # Each loose petal is a crisp 2-pixel or 3-pixel L-curve (light petal tip + medium pink base)
    loose_petals = [
        # Stray petals on far left
        [(2, 8, w6), (3, 8, pk4)],
        [(2, 12, pk5), (3, 12, pk3), (3, 13, pv1)],
        [(4, 3, cr6), (5, 3, pk4)],
        # Upper breeze trail sweeping top-center to top-right
        [(10, 4, w6), (11, 4, pk5), (11, 5, pk3)],
        [(14, 3, pk5), (15, 3, pk4)],
        [(21, 3, w6), (22, 3, pk5), (22, 4, pv1)],
        [(26, 2, cr6), (27, 3, pk4)],
        # Middle-right scattered petals
        [(21, 7, pk5), (22, 7, pk4), (21, 8, pk3)],
        [(24, 5, w6), (25, 6, pk5)],
        [(25, 9, pk5), (26, 9, cr6), (26, 10, pk3)],
        [(28, 6, pk5), (29, 7, pk4)],
        [(29, 10, w6), (30, 10, pk4)],
        # Lower-right scattered petals
        [(16, 13, pk5), (17, 13, pk3)],
        [(20, 11, cr6), (21, 12, pk4), (20, 12, pk5)],
        [(23, 13, w6), (24, 13, pk4)],
        [(27, 12, pk5), (28, 13, pk3)],
    ]
    for cluster in loose_petals:
        for px_x, px_y, col in cluster:
            c.set(px_x, px_y, col)

    c.save("jp-j08-sakura-petals-fl")


# ---------------------------------------------------------------------------
# 10. jp-j08-recorder-melodica (32x16, 2x1, C)
# Cream soprano recorder flute, pastel-blue melodica pianica keyboard with
# tube and open school music songbook.
# ---------------------------------------------------------------------------
def gen_recorder_melodica() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    cr2, cr3, cr4, cr5, cr6 = P["cream"][2:7]
    kn3, kn4, kn5 = P["kinari"][3:6]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    tl3, tl4, tl5 = P["teal"][3:6]
    pk4 = P["pink"][4]

    # Contact shadows (open songbook + cream soprano recorder + pastel-blue melodica)
    c.rect(2, 3, 13, 10, sh)
    c.rect(2, 12, 15, 15, sh)
    c.rect(16, 7, 31, 14, sh)

    # --- Top-Left: Open Japanese School Music Songbook ('音楽' Sheet Music, x=1..12, y=2..9) ---
    # Mint-teal & pink cover border peeking around open two-page spread
    c.rect(1, 2, 12, 9, tl3)
    c.hline(1, 12, 9, tl4)
    # Left page (x=2..6, y=2..8) & Right page (x=7..11, y=2..8) with center spine crease at x=6..7
    c.rect(2, 2, 6, 8, w6)
    c.rect(7, 2, 11, 8, cr6)
    c.vline(6, 2, 8, cw3)  # center binding gutter shadow
    c.hline(2, 6, 8, cw4)  # page bottom thickness
    c.hline(7, 11, 8, cr4)

    # Musical staff lines & crisp eighth-note dots across both pages!
    c.hline(3, 5, 3, pk4)  # pastel song title bar on left page
    c.hline(3, 5, 5, cw3)
    c.set(3, 5, kr1)       # music note head
    c.set(5, 4, kr1)       # higher note head
    c.hline(3, 5, 7, cw3)
    c.set(4, 7, kr2)

    c.hline(8, 10, 3, cw3)
    c.set(8, 3, kr1)
    c.set(10, 3, kr2)
    c.hline(8, 10, 5, cw3)
    c.set(9, 5, kr1)
    c.hline(8, 10, 7, cw3)
    c.set(8, 6, kr1)
    c.set(10, 7, kr1)

    # --- Bottom-Left: Cream Ivory Soprano Recorder Flute (x=1..14, y=11..14) ---
    # 14px horizontal ivory-cream Baroque soprano recorder with beak on left & flared foot bell on right!
    # Tapered beak mouthpiece on left (x=1..3, y=12..13)
    c.set(1, 12, cr6)
    c.set(1, 13, cr4)
    c.rect(2, 11, 3, 13, cr5)
    c.set(2, 11, cr6)
    # Labium whistle window slot at x=4
    c.set(4, 11, cr5)
    c.set(4, 12, sh)   # dark whistle window opening!
    c.set(4, 13, cr3)
    # Raised ivory head-joint ring at x=5
    c.vline(5, 11, 13, cr6)
    c.set(5, 13, cr4)
    # Main cylindrical recorder barrel with tiny dark finger holes along top (x=6..12, y=11..13)
    c.hline(6, 12, 11, cr6)
    c.hline(6, 12, 12, cr5)
    c.hline(6, 12, 13, cr3)
    for hx in (7, 9, 11):
        c.set(hx, 12, kr1)  # crisp dark finger holes!
    # Foot-joint ring & slightly flared bell end on right (x=13..14, y=11..13)
    c.vline(13, 11, 13, cr6)
    c.set(13, 13, cr4)
    c.vline(14, 11, 13, cr4)
    c.set(14, 11, cr5)

    # --- Right: Pastel Sky-Blue School Melodica / Pianica with Flexible White Blow-Hose (x=15..30, y=2..13) ---
    # Flexible corrugated white plastic blow-hose curving from left mouthpiece port up & across back (x=15..25, y=2..6)
    c.set(16, 6, w5)
    c.set(15, 5, w6)
    c.set(15, 4, cw3)
    c.set(15, 3, w6)
    c.set(16, 2, cw4)
    c.set(17, 2, w6)
    c.set(18, 2, cw3)
    c.set(19, 2, w6)
    c.set(20, 2, cw4)
    c.set(21, 3, w6)
    c.set(22, 3, cw3)
    c.set(23, 3, w6)
    # Flared white mouthpiece tip at end of hose (x=24..25, y=3..4)
    c.set(24, 3, w6)
    c.set(25, 3, cw4)
    c.set(24, 4, sh)

    # Pastel Sky-Blue Molded Plastic Pianica Casing (x=16..30, y=5..13)
    c.rect(16, 5, 30, 13, bl2)
    c.rect(16, 5, 29, 12, bl4)
    # Top sky-blue rear casing bar above keys (x=16..29, y=5..6)
    c.hline(16, 29, 5, gl6)
    c.hline(17, 28, 6, bl5)
    # Left end cap with silver air-relief button (x=16..17, y=6..12)
    c.vline(16, 6, 11, gl5)
    c.set(17, 9, w6)

    # Crisp Miniature Piano Keyboard Bed recessed into pianica (x=18..28, y=7..11)!
    # White natural piano keys spanning y=7..11 with subtle vertical key gaps
    for kx in range(18, 29):
        is_seam = (kx - 18) % 2 == 1
        c.vline(kx, 7, 10, cw4 if is_seam else w6)
        c.set(kx, 11, cw3 if is_seam else w5)  # 3/4 front lip of white piano keys!

    # Raised dark charcoal/ebony sharp & flat keys along upper half (y=7..8) in classic 2 + 3 grouping!
    for bkx in (19, 21, 24, 26, 28):
        c.set(bkx, 7, kr2)
        c.set(bkx, 8, sh)

    # Lower sky-blue plastic front bevel of pianica casing (y=12..13)
    c.hline(17, 29, 12, bl3)
    c.hline(17, 29, 13, bl1)

    c.save("jp-j08-recorder-melodica")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j08-randoseru-bag-red", 2, 1, "C"),
    ("jp-j08-uwabaki-shoes-pr", 2, 1, "C"),
    ("jp-j08-bento-yakisoba-br", 2, 1, "C"),
    ("jp-j08-chalk-eraser-set", 2, 1, "C"),
    ("jp-j08-love-letter-env", 2, 1, "C"),
    ("jp-j08-textbook-stack-jp", 2, 1, "C"),
    ("jp-j08-school-bag-loafer", 2, 1, "C"),
    ("jp-j08-cleaning-bucket-r", 2, 1, "C"),
    ("jp-j08-sakura-petals-fl", 2, 1, "C"),
    ("jp-j08-recorder-melodica", 2, 1, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 264
    cell_h = 200
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 33, 41, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 14),
        "J08 Japanese School Classroom, Getabako, Infirmary & Rooftop - Final Batch j08_b10 (4x QA + 1x | fable-city.json)",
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
        sy = y0 + 14 + (116 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (68, 76, 88, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (58, 66, 78, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(92, 104, 118, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(92, 104, 118, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 144, 158, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 14
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 112, 124, 255))

        short_label = name.replace("jp-j08-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_randoseru_bag_red()
    gen_uwabaki_shoes_pr()
    gen_bento_yakisoba_br()
    gen_chalk_eraser_set()
    gen_love_letter_env()
    gen_textbook_stack_jp()
    gen_school_bag_loafer()
    gen_cleaning_bucket_r()
    gen_sakura_petals_fl()
    gen_recorder_melodica()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
