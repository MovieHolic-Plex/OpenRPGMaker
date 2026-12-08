#!/usr/bin/env python3
"""
J06 Onsen, Ryokan & Sento (j06_onsen_ryokan_sento) — Final Batch j06_b10
온천·센토 스토리텔링 마이크로 소품 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- No baked-in people
- Strict 3/4 top-down RPG perspective (Form-Class C micro-vignettes, 32x16px)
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
                    assert (r, g, b) in ALLOWED_RGB, f"{name}: off-palette RGB {(r,g,b)} at ({x},{y})"
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. jp-j06-kerorin-rubberduck (32x16, 2x1, C)
# Yellow Kerorin washbasin holding folded white towel, pink soap bar, and tiny yellow rubber duck
# ---------------------------------------------------------------------------
def gen_kerorin_rubberduck() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    y0, y1, y2, y3, y4, y5 = P["yellow"]
    o1, o2, o3, o4 = P["orange"][1], P["orange"][2], P["orange"][3], P["orange"][4]
    w1, w2, w3, w4, w5, w6 = P["white"][1], P["white"][2], P["white"][3], P["white"][4], P["white"][5], P["white"][6]
    pk1, pk2, pk3, pk4, pk5 = P["pink"][1], P["pink"][2], P["pink"][3], P["pink"][4], P["pink"][5]
    rd2, rd3 = P["red"][2], P["red"][3]
    bl3, bl4 = P["blue"][3], P["blue"][4]
    gl4, gl5, gl6 = P["glass"][4], P["glass"][5], P["glass"][6]

    # Contact shadows (basin + duck)
    c.ellipse(11.0, 12.2, 8.6, 2.5, sh)
    c.ellipse(25.2, 13.0, 4.2, 1.8, sh)

    # Kerorin washbasin lower body (3/4 cylinder wall, y=7..13)
    c.ellipse(10.5, 9.8, 8.2, 3.8, y0)
    c.ellipse(10.5, 9.3, 7.6, 3.4, y2)
    # Warm shading across front curved plastic wall (bright iconic Kerorin yellow)
    for y in range(8, 14):
        for x in range(3, 19):
            cur = c.get(x, y)
            if cur == y2:
                if x <= 7:
                    c.set(x, y, y4)
                elif x <= 14:
                    c.set(x, y, y3)
                elif x >= 16:
                    c.set(x, y, y1)
    # Subtle red Kerorin logo band detail on front right curve
    c.set(11, 11, rd3)
    c.set(12, 11, rd2)
    # Front bottom contour
    for x in range(6, 16):
        c.set(x, 13, y0)
    c.set(4, 12, y0)
    c.set(5, 12, y0)
    c.set(16, 12, y0)
    c.set(17, 12, y0)

    # Kerorin basin top oval rim (y=2..9)
    c.ellipse(10.5, 6.0, 8.4, 3.8, y0)
    c.ellipse(10.5, 5.8, 7.7, 3.2, y4)
    # Top-left bright rim highlight
    for x in range(5, 13):
        if c.get(x, 3) == y4:
            c.set(x, 3, y5)
    c.set(4, 4, y5)
    c.set(5, 4, y5)

    # Basin interior depression
    c.ellipse(10.5, 6.0, 6.3, 2.3, y2)
    c.ellipse(10.5, 6.4, 5.6, 1.8, y3)
    # Far inner back wall shadow under north rim
    for x in range(6, 16):
        if c.get(x, 4) in (y2, y3):
            c.set(x, 4, o2)
    # Iconic red "ケロリン" stamp visible on inner yellow bottom
    c.set(10, 7, rd2)
    c.set(11, 7, rd3)
    c.set(12, 7, rd2)

    # Folded white sento towel draped over left side of basin (x=3..10, y=3..10)
    c.rect(4, 3, 9, 8, w1)
    c.rect(4, 3, 8, 6, w5)
    c.hline(4, 8, 3, w6)
    c.vline(4, 3, 6, w6)
    # Towel blue sento stripe
    c.hline(5, 8, 5, bl4)
    c.set(8, 5, bl3)
    # Front hanging flap over rim (3/4 drape)
    c.rect(4, 7, 8, 9, w4)
    c.hline(4, 8, 9, w2)
    c.vline(9, 4, 8, w2)
    c.hline(4, 8, 10, y1)  # shadow cast on yellow front wall

    # Pink soap bar nestled in right half of basin (x=12..16, y=4..7)
    c.rect(12, 5, 16, 7, pk1)
    c.rect(12, 4, 15, 6, pk4)
    c.hline(12, 14, 4, pk5)
    c.hline(12, 15, 6, pk3)
    c.vline(15, 5, 6, pk2)
    # Tiny soap bubbles around soap
    c.set(11, 5, w6)
    c.set(16, 4, w6)
    c.set(15, 7, gl6)

    # Tiny yellow rubber duck on bath floor (x=20..29, y=4..13)
    # Body oval (plump tail lifting slightly on right)
    c.ellipse(25.2, 10.5, 3.8, 2.4, y0)
    c.ellipse(25.2, 10.3, 3.1, 1.8, y3)
    c.set(28, 8, y0)
    c.set(28, 9, y4)  # perky tail tip
    c.set(27, 9, y4)
    # Wing detail on duck flank
    c.hline(24, 26, 10, y5)
    c.hline(25, 27, 11, y2)

    # Duck head (x=21..26, y=4..9)
    c.ellipse(23.5, 6.7, 2.5, 2.3, y0)
    c.ellipse(23.5, 6.6, 1.8, 1.7, y4)
    c.set(23, 5, y5)
    c.set(24, 5, y5)
    # Cute dark bead eye
    c.set(23, 6, P["ink"][0])
    # Orange duck bill pointing left
    c.set(20, 7, o4)
    c.set(21, 7, o3)
    c.set(21, 8, o2)

    # Subtle water droplets on bath floor
    c.set(19, 13, gl5)
    c.set(20, 14, gl4)

    c.save("jp-j06-kerorin-rubberduck")


# ---------------------------------------------------------------------------
# 2. jp-j06-milk-bottles-trio (32x16, 2x1, C)
# Three chilled glass milk bottles (white, coffee-brown, peach-yellow) on a wooden coaster
# ---------------------------------------------------------------------------
def gen_milk_bottles_trio() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    wd0, wd1, wd2, wd3 = P["wood"][0], P["wood"][1], P["wood"][2], P["wood"][3]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    gl1, gl2, gl4, gl5, gl6 = P["glass"][1], P["glass"][2], P["glass"][4], P["glass"][5], P["glass"][6]
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]
    w3, w4, w5, w6 = P["white"][3], P["white"][4], P["white"][5], P["white"][6]

    # Contact shadow under wooden coaster
    c.rect(3, 12, 30, 15, sh)
    c.set(3, 15, (0, 0, 0, 0))

    # Wooden hinoki coaster (3/4 slab: top y=9..12, front bevel y=13..14)
    c.rect(2, 9, 29, 14, wd0)
    # Top face (4px physical depth)
    c.rect(3, 9, 28, 12, cd4)
    c.hline(3, 28, 9, cd6)
    c.hline(3, 28, 10, cd5)
    # Subtle wood grain streaks on coaster top
    for gx in (6, 14, 21, 26):
        c.hline(gx, gx + 1, 11, cd3)
    # Front vertical edge (2px)
    c.hline(3, 28, 13, cd2)
    c.hline(3, 28, 14, wd1)
    c.vline(2, 10, 13, wd1)
    c.vline(29, 10, 13, wd0)

    def draw_milk_bottle(
        bx: int,
        fill_hi: tuple[int, int, int, int],
        fill_mid: tuple[int, int, int, int],
        fill_lo: tuple[int, int, int, int],
        cap_hi: tuple[int, int, int, int],
        cap_lo: tuple[int, int, int, int],
        badge: tuple[int, int, int, int],
    ) -> None:
        # Coaster contact shadow directly behind/right of bottle base
        c.hline(bx + 1, bx + 5, 12, cd1)
        c.set(bx + 6, 11, cd2)

        # Bottle silhouette (width 6px: bx..bx+5, height y=1..11)
        # Neck & cap (x=bx+1..bx+4, y=1..3)
        c.rect(bx + 1, 1, bx + 4, 3, cw0)
        # Paper cap / foil hood top (3/4 tiny cylinder cap)
        c.hline(bx + 1, bx + 4, 1, cap_hi)
        c.hline(bx + 1, bx + 4, 2, cap_lo)
        # Clear glass neck showing air space above milk
        c.set(bx + 1, 3, gl2)
        c.set(bx + 2, 3, gl6)
        c.set(bx + 3, 3, gl4)
        c.set(bx + 4, 3, cw0)

        # Tapered shoulder (y=4) + main cylinder body (y=5..11)
        c.rect(bx, 4, bx + 5, 11, cw0)
        c.set(bx, 4, (0, 0, 0, 0))
        c.set(bx + 5, 4, (0, 0, 0, 0))
        c.set(bx + 1, 4, cw0)
        c.set(bx + 4, 4, cw0)
        c.set(bx + 2, 4, gl6)
        c.set(bx + 3, 4, fill_hi)

        # Milk fill inside glass (x=bx+1..bx+4, y=5..10)
        for yy in range(5, 11):
            c.set(bx + 1, yy, fill_hi)
            c.set(bx + 2, yy, fill_mid)
            c.set(bx + 3, yy, fill_mid)
            c.set(bx + 4, yy, fill_lo)

        # Vertical chilled-glass specular highlight on left front
        c.vline(bx + 1, 5, 9, w6)
        # Tiny retro dairy logo dot on front of glass
        c.set(bx + 2, 7, badge)
        c.set(bx + 3, 7, badge)

        # Thick glass base ring at y=10..11
        c.hline(bx + 1, bx + 4, 10, fill_lo)
        c.set(bx + 1, 10, cw4)
        c.hline(bx + 1, bx + 4, 11, gl1)
        c.set(bx + 2, 11, cw2)

    # 1) Left bottle (x=4..9): Classic White Milk (blue paper cap & blue dairy crest)
    draw_milk_bottle(
        4,
        fill_hi=w6,
        fill_mid=w5,
        fill_lo=cw3,
        cap_hi=P["blue"][4],
        cap_lo=P["blue"][2],
        badge=P["blue"][3],
    )

    # 2) Center bottle (x=12..17): Coffee Milk (rich caramel-coffee brown, crimson cap)
    draw_milk_bottle(
        12,
        fill_hi=P["cha"][6],
        fill_mid=P["cha"][4],
        fill_lo=P["cha"][2],
        cap_hi=P["red"][4],
        cap_lo=P["red"][2],
        badge=w5,
    )

    # 3) Right bottle (x=20..25): Fruit / Peach-Yellow Milk (warm creamy yellow-peach, pink-orange cap)
    draw_milk_bottle(
        20,
        fill_hi=P["yellow"][5],
        fill_mid=P["yellow"][4],
        fill_lo=P["orange"][3],
        cap_hi=P["pink"][4],
        cap_lo=P["pink"][2],
        badge=P["orange"][3],
    )

    # Tiny popped round paper milk-cap resting on right corner of coaster (x=26..28, y=10..11)
    c.hline(26, 27, 10, P["blue"][4])
    c.set(27, 11, P["blue"][2])

    c.save("jp-j06-milk-bottles-trio")


# ---------------------------------------------------------------------------
# 3. jp-j06-onsen-eggs-basket (32x16, 2x1, C)
# Tiny woven basket cradling warm speckled onsen eggs beside small soy cruet & salt pinch dish
# ---------------------------------------------------------------------------
def gen_onsen_eggs_basket() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    st0, st1, st2, st3, st4, st5 = P["straw"]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    wd0, wd1 = P["wood"][0], P["wood"][1]
    cr2, cr3, cr4, cr5, cr6 = P["cream"][2:7]
    kn2, kn3, kn4, kn5 = P["kinari"][2:6]
    w4, w5, w6 = P["white"][4], P["white"][5], P["white"][6]

    # Contact shadows (basket + soy bottle + salt dish)
    c.ellipse(10.5, 12.6, 8.5, 2.3, sh)
    c.ellipse(21.5, 11.2, 2.5, 1.5, sh)
    c.ellipse(26.5, 13.0, 4.0, 1.8, sh)

    # Woven bamboo/straw basket lower body (x=2..18, y=6..13)
    c.ellipse(10.0, 9.8, 8.2, 3.8, wd0)
    c.ellipse(10.0, 9.3, 7.5, 3.3, st2)
    # Interlaced woven bamboo basketwork pattern across front wall
    for y in range(8, 13):
        for x in range(3, 18):
            if c.get(x, y) == st2:
                if (x + y) % 2 == 0:
                    c.set(x, y, st4 if x < 11 else st3)
                else:
                    c.set(x, y, cd2 if x > 12 else st1)
    # Basket oval rim (y=4..9)
    c.ellipse(10.0, 6.6, 8.3, 3.1, wd1)
    c.ellipse(10.0, 6.5, 7.6, 2.5, st4)
    # Braided rim highlights
    for x in range(4, 16, 2):
        if c.get(x, 4) == st4:
            c.set(x, 4, st5)
        if c.get(x, 8) == st4:
            c.set(x, 8, st3)
    # Dark straw bed inside basket
    c.ellipse(10.0, 6.5, 6.4, 1.9, st1)

    # 4 plump warm speckled onsen eggs nestled smoothly inside basket!
    # Back-center egg (warm tan-cream speckled, x=8..12, y=2..6)
    c.ellipse(10.0, 4.4, 2.5, 2.0, st0)
    c.ellipse(10.0, 4.4, 1.9, 1.5, cr4)
    c.set(9, 3, cr6)
    c.set(10, 3, cr5)
    c.set(11, 4, cd3)

    # Back-left egg (pale cream speckled, x=5..9, y=3..7)
    c.ellipse(7.0, 5.3, 2.4, 2.0, st0)
    c.ellipse(7.0, 5.3, 1.8, 1.5, cr5)
    c.set(6, 4, cr6)
    c.set(7, 4, cr6)
    c.set(8, 5, cr3)  # speckle

    # Back-right egg (warm brown farm egg, x=11..15, y=3..7)
    c.ellipse(13.0, 5.2, 2.4, 2.0, wd1)
    c.ellipse(13.0, 5.2, 1.8, 1.5, cd5)
    c.set(12, 4, cd6)
    c.set(14, 5, cd3)  # speckle

    # Front-left egg (warm kinari-beige speckled, x=6..11, y=5..8)
    c.ellipse(8.6, 6.6, 2.3, 1.8, st1)
    c.ellipse(8.6, 6.6, 1.8, 1.4, kn4)
    c.set(8, 5, kn5)
    c.set(9, 6, kn2)  # speckle
    c.set(10, 7, kn3)

    # Front-right egg (ivory-white onsen egg, x=11..16, y=5..8)
    c.ellipse(12.8, 6.6, 2.3, 1.8, st1)
    c.ellipse(12.8, 6.6, 1.8, 1.4, w5)
    c.set(12, 5, w6)
    c.set(12, 6, w6)
    c.set(14, 6, cr3)  # speckle

    # Re-kiss front basket rim lip so eggs sit convincingly inside the basket
    for x in range(5, 16):
        c.set(x, 8, st4 if x % 2 == 0 else st3)
        c.set(x, 9, wd1 if x % 3 == 0 else st2)

    # Gentle warm steam wisps above eggs (y=1..2)
    c.set(8, 1, w6)
    c.set(9, 2, w4)
    c.set(13, 1, w5)

    # Tiny red-topped glass soy sauce dispenser behind salt dish (x=19..22, y=4..11)
    c.rect(19, 5, 22, 11, P["darkwood"][0])
    c.hline(20, 21, 4, P["red"][4])
    c.hline(19, 22, 5, P["red"][2])
    c.set(20, 6, P["glass"][5])
    c.set(21, 6, P["glass"][3])
    c.rect(20, 7, 21, 10, P["cha"][1])
    c.set(20, 8, P["cha"][3])  # dark soy glint

    # Small dark indigo-glazed ceramic salt pinch dish (x=23..30, y=9..14)
    c.ellipse(26.5, 11.6, 3.6, 2.2, P["navy"][0])
    c.ellipse(26.5, 11.2, 3.0, 1.6, P["kawara"][2])
    c.set(24, 10, P["kawara"][4])
    c.set(25, 10, P["kawara"][4])
    # Crisp white pyramid pinch of sea salt in dish center
    c.hline(25, 28, 11, P["coolwhite"][4])
    c.hline(25, 27, 10, w5)
    c.set(26, 9, w6)
    c.set(26, 10, w6)

    c.save("jp-j06-onsen-eggs-basket")


# ---------------------------------------------------------------------------
# 4. jp-j06-ryokan-slippers-pr (32x16, 2x1, C)
# Two pairs of neat woven-straw guest house slippers lined up cleanly side by side
# ---------------------------------------------------------------------------
def gen_ryokan_slippers_pr() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    st0, st1, st2, st3, st4, st5 = P["straw"]
    wd0, wd1, wd2 = P["wood"][0], P["wood"][1], P["wood"][2]

    def draw_slipper(
        sx: int,
        sy: int,
        sh_len: int,
        strap_dark: tuple[int, int, int, int],
        strap_mid: tuple[int, int, int, int],
        strap_hi: tuple[int, int, int, int],
        crest: tuple[int, int, int, int],
    ) -> None:
        # Slipper width = 6px (sx..sx+5), height = sh_len (e.g. 11..12px)
        by = sy + sh_len - 1
        # Contact shadow shifted 1px bottom-right
        c.rect(sx + 1, sy + 2, sx + 5, by + 1, sh)
        c.set(sx + 1, by + 1, sh)
        c.set(sx + 5, sy + 2, (0, 0, 0, 0))

        # Outer sole outline with rounded toe & heel
        c.rect(sx, sy + 1, sx + 5, by, wd0)
        c.hline(sx + 1, sx + 4, sy, wd0)
        c.set(sx, by, (0, 0, 0, 0))
        c.set(sx + 5, by, (0, 0, 0, 0))
        c.hline(sx + 1, sx + 4, by, wd0)

        # Woven rush/straw footbed interior (sx+1..sx+4, sy+1..by-1)
        for yy in range(sy + 1, by):
            for xx in range(sx + 1, sx + 5):
                tone = st4 if (xx + yy) % 2 == 0 else st3
                if xx == sx + 4:
                    tone = st2
                c.set(xx, yy, tone)
        # Bright woven heel highlight
        c.set(sx + 1, by - 2, st5)
        c.set(sx + 2, by - 3, st5)

        # 3/4 heel thickness at bottom front (y=by-1..by)
        c.hline(sx + 1, sx + 4, by - 1, wd2)
        c.hline(sx + 1, sx + 4, by, wd0)

        # Closed rounded fabric toe-cover (vamp) over upper half (sy..sy+5)
        c.hline(sx + 1, sx + 4, sy, strap_dark)
        c.rect(sx, sy + 1, sx + 5, sy + 5, strap_dark)
        c.rect(sx + 1, sy + 1, sx + 4, sy + 4, strap_mid)
        c.hline(sx + 1, sx + 3, sy + 1, strap_hi)
        c.set(sx + 1, sy + 2, strap_hi)
        # Tiny gold/cream ryokan crest stitch on toe vamp center
        c.set(sx + 2, sy + 3, crest)
        # Curved vamp arch opening casting shadow onto woven straw heel bed below
        c.hline(sx + 1, sx + 4, sy + 6, st1)
        c.set(sx + 1, sy + 5, strap_dark)
        c.set(sx + 4, sy + 5, strap_dark)
        c.hline(sx + 2, sx + 3, sy + 5, st2)

    # Pair 1 (Left, x=2..14): Taller indigo/navy guest slippers (L & R)
    nv1, nv3, nv4 = P["navy"][1], P["navy"][3], P["navy"][4]
    draw_slipper(2, 2, 12, nv1, nv3, nv4, P["cream"][5])
    draw_slipper(9, 2, 12, nv1, nv3, nv4, P["cream"][5])

    # Pair 2 (Right, x=17..29): Slightly daintier crimson/vermilion guest slippers (L & R)
    ak1, ak3, ak5 = P["aka"][1], P["aka"][3], P["aka"][5]
    draw_slipper(17, 3, 11, ak1, ak3, ak5, P["yellow"][5])
    draw_slipper(24, 3, 11, ak1, ak3, ak5, P["yellow"][5])

    c.save("jp-j06-ryokan-slippers-pr")


# ---------------------------------------------------------------------------
# 5. jp-j06-pingpong-paddles (32x16, 2x1, C)
# Twin crimson-faced wooden ping-pong paddles crossed beside two crisp white balls and towel
# ---------------------------------------------------------------------------
def gen_pingpong_paddles() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2:7]
    wd0, wd1, wd2 = P["wood"][0], P["wood"][1], P["wood"][2]
    w2, w3, w4, w5, w6 = P["white"][2:7]
    cw1, cw3, cw4 = P["coolwhite"][1], P["coolwhite"][3], P["coolwhite"][4]
    gr2, gr3, gr4 = P["green"][2], P["green"][3], P["green"][4]

    # Contact shadows
    c.ellipse(6.5, 8.6, 5.0, 3.6, sh)
    c.ellipse(14.5, 7.8, 5.0, 3.6, sh)
    c.rect(24, 5, 30, 14, sh)

    # --- Paddle 1 (Lower-left, blade at x=2..10, y=3..10; handle pointing down-right x=9..12, y=9..14) ---
    # 3/4 plywood blade edge thickness below
    c.ellipse(6.2, 7.4, 4.4, 3.3, wd0)
    c.ellipse(6.2, 7.0, 4.2, 3.1, cd4)
    # Crimson rubber face
    c.ellipse(6.2, 6.4, 3.8, 2.8, rd1)
    c.ellipse(6.2, 6.3, 3.3, 2.4, rd3)
    c.hline(4, 7, 5, rd4)
    c.set(5, 4, rd5)
    # Wooden handle going down-right (x=8..12, y=9..13)
    for step in range(4):
        hx, hy = 8 + step, 9 + step
        c.set(hx, hy, cd5)
        c.set(hx + 1, hy, cd3)
        c.set(hx - 1, hy + 1, wd1)
        c.set(hx, hy + 1, wd0)

    # --- Paddle 2 (Upper-right crossed over Paddle 1! Blade x=10..18, y=2..9; handle down-left x=7..11, y=8..13) ---
    # Cast shadow onto Paddle 1 overlap
    c.vline(9, 5, 8, rd0)
    # 3/4 plywood blade edge thickness
    c.ellipse(14.2, 6.4, 4.4, 3.3, wd0)
    c.ellipse(14.2, 6.0, 4.2, 3.1, cd5)
    # Bright crimson rubber face
    c.ellipse(14.2, 5.4, 3.8, 2.8, rd1)
    c.ellipse(14.2, 5.3, 3.3, 2.4, rd3)
    c.hline(12, 15, 4, rd4)
    c.set(13, 3, rd5)
    c.set(14, 3, rd5)
    # Wooden handle going down-left (crossing cleanly over Paddle 1 handle!)
    for step in range(5):
        hx, hy = 11 - step, 8 + step
        c.set(hx, hy, cd6 if step != 2 else P["navy"][3])
        c.set(hx + 1, hy, cd4 if step != 2 else P["navy"][2])
        c.set(hx + 1, hy + 1, wd1)
        c.set(hx, hy + 1, wd0)
    c.set(6, 12, wd1)

    # --- Two crisp white ping-pong balls (x=17..22) ---
    # Ball 1 (front, x=17..19, y=11..13)
    c.rect(18, 12, 20, 14, sh)
    c.rect(17, 11, 19, 13, cw4)
    c.set(17, 11, w6)
    c.set(18, 11, w6)
    c.set(17, 12, w5)
    c.set(19, 13, cw1)

    # Ball 2 (back-right, x=20..22, y=7..9)
    c.rect(21, 8, 23, 10, sh)
    c.rect(20, 7, 22, 9, cw4)
    c.set(20, 7, w6)
    c.set(21, 7, w6)
    c.set(20, 8, w5)
    c.set(22, 9, cw1)

    # --- Folded white onsen sport towel on right (x=24..29, y=3..13) ---
    c.rect(24, 3, 29, 13, cw1)
    # Top folded towel surface (y=3..10)
    c.rect(24, 3, 28, 10, w5)
    c.hline(24, 28, 3, w6)
    c.vline(24, 3, 10, w6)
    # Classic green sento stripe near bottom fold
    c.hline(24, 28, 8, gr4)
    c.hline(25, 28, 9, gr3)
    c.set(29, 8, gr2)
    # 3/4 stacked towel fold layers at front (y=11..13)
    c.hline(24, 28, 11, cw3)
    c.hline(24, 28, 12, w4)
    c.hline(24, 29, 13, cw1)

    c.save("jp-j06-pingpong-paddles")


# ---------------------------------------------------------------------------
# 6. jp-j06-ryokan-manju-tea (32x16, 2x1, C)
# Lacquered tray holding warm brown onsen manju sweet buns, ceramic teapot, and celadon tea cups
# ---------------------------------------------------------------------------
def gen_ryokan_manju_tea() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr0, kr1, kr2, kr3 = P["kuro"][0:4]
    ak1, ak2, ak3, ak4 = P["aka"][1:5]
    rd1, rd2 = P["red"][1], P["red"][2]
    cr3, cr4, cr5, cr6 = P["cream"][3:7]
    ch1, ch2, ch3, ch4, ch5, ch6 = P["cha"][1:7]
    ib1, ib2, ib3, ib4, ib5 = P["ibushi"][1:6]
    md2, md3, md4, md5, md6 = P["midori"][2:7]

    # Contact shadow under lacquered obon tray
    c.rect(3, 5, 30, 15, sh)
    c.set(3, 15, (0, 0, 0, 0))

    # Lacquered ryokan tray (x=2..29, y=3..14)
    c.rect(2, 3, 29, 14, kr0)
    # Raised black-lacquer outer rim top (y=3..11) + 2px front tray wall (y=12..13)
    c.box(2, 3, 29, 11, kr2)
    c.hline(2, 28, 3, kr3)
    c.vline(2, 3, 11, kr3)
    # Deep vermilion-red inner lacquer tray bed (x=3..28, y=4..10)
    c.rect(3, 4, 28, 10, rd1)
    c.hline(3, 28, 4, kr0)  # inner north rim shadow
    c.vline(3, 4, 10, rd2)
    c.rect(4, 5, 27, 10, ak2)
    c.hline(4, 16, 5, ak3)
    # Glossy black-and-gold lacquer front wall (y=12..13)
    c.hline(3, 28, 12, kr1)
    c.hline(3, 28, 13, kr0)
    c.hline(13, 18, 12, P["yellow"][3])  # subtle gold maki-e accent line on front

    # --- Small cream porcelain dish + 2 plump brown Onsen Manju buns (left: x=4..13, y=5..10) ---
    c.ellipse(8.5, 8.4, 4.2, 2.2, rd1)
    c.ellipse(8.5, 8.1, 3.8, 1.9, cr4)
    c.ellipse(8.5, 7.9, 3.2, 1.5, cr6)
    # Manju bun 1 (back-left, x=5..8, y=5..7)
    c.rect(5, 5, 8, 7, ch3)
    c.set(5, 5, cr5)
    c.set(8, 5, cr5)
    c.hline(6, 7, 5, ch5)
    c.set(6, 6, ch6)
    c.set(7, 6, ch1)  # tiny hot-iron brand stamp on bun top
    c.hline(5, 8, 7, ch2)
    # Manju bun 2 (front-right, x=8..11, y=6..8)
    c.rect(8, 6, 11, 8, ch3)
    c.set(8, 6, ch5)
    c.set(11, 6, cr4)
    c.hline(9, 10, 6, ch5)
    c.set(9, 7, ch6)
    c.set(10, 7, ch1)  # brand stamp
    c.hline(8, 11, 8, ch2)

    # --- Kyusu ceramic teapot (center: x=13..22, y=2..10) ---
    c.ellipse(17.5, 8.8, 3.5, 1.8, rd1)  # tray contact shadow
    # Round stoneware body (x=14..20, y=3..9)
    c.ellipse(17.2, 6.2, 3.3, 2.8, kr0)
    c.ellipse(17.2, 6.0, 2.7, 2.3, ib3)
    c.set(15, 5, ib5)
    c.set(16, 5, ib4)
    c.set(15, 6, ib4)
    c.set(19, 7, ib1)
    # Spout pointing left (x=13..14, y=5..6)
    c.set(13, 5, ib4)
    c.set(14, 6, ib3)
    c.set(13, 6, kr1)
    # Side wooden kyusu handle pointing right-up (x=20..22, y=4..5)
    c.set(20, 5, P["cedar"][4])
    c.set(21, 4, P["cedar"][5])
    c.set(22, 4, P["cedar"][3])
    c.set(21, 5, P["wood"][1])
    # Teapot lid & tiny wooden knob (y=3..4)
    c.hline(16, 18, 3, ib4)
    c.hline(16, 18, 4, ib2)
    c.set(17, 2, P["cedar"][5])

    # --- Two Celadon green tea cups (yunomi, right: x=22..28, y=3..11) ---
    def draw_teacup(cx: int, cy: int) -> None:
        # 4x4 cup (cx..cx+3, cy..cy+3)
        c.rect(cx, cy + 1, cx + 3, cy + 3, md2)
        c.hline(cx, cx + 3, cy, md5)
        # Glowing green sencha tea inside top opening
        c.set(cx + 1, cy, P["foliage"][5])
        c.set(cx + 2, cy, P["foliage"][4])
        # Celadon cylinder shading
        c.set(cx, cy + 1, md6)
        c.set(cx + 1, cy + 1, md5)
        c.set(cx + 2, cy + 1, md4)
        c.set(cx, cy + 2, md4)
        c.set(cx + 1, cy + 2, md4)
        c.set(cx + 2, cy + 2, md3)
        c.hline(cx + 1, cx + 2, cy + 3, md2)

    draw_teacup(23, 3)  # back cup
    draw_teacup(24, 7)  # front cup

    c.save("jp-j06-ryokan-manju-tea")


# ---------------------------------------------------------------------------
# 7. jp-j06-bath-sandals-geta (32x16, 2x1, C)
# Pair of traditional wooden ryokan geta clogs with navy straps beside crisp white tabi socks
# ---------------------------------------------------------------------------
def gen_bath_sandals_geta() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2:7]
    wd0, wd1, wd2, wd3 = P["wood"][0:4]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    w2, w3, w4, w5, w6 = P["white"][2:7]
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]

    def draw_geta(gx: int, gy: int) -> None:
        # Geta wooden block: width 7px (gx..gx+6), top deck gy..gy+9, front thickness + teeth gy+10..gy+12
        # Ground shadow showing two-tooth silhouette gap!
        c.rect(gx + 1, gy + 3, gx + 7, gy + 12, sh)

        # Top rectangular-rounded paulownia wood deck (gx..gx+6, gy..gy+9)
        c.rect(gx, gy, gx + 6, gy + 9, wd0)
        c.rect(gx + 1, gy + 1, gx + 5, gy + 8, cd5)
        c.hline(gx + 1, gx + 5, gy + 1, cd6)
        c.vline(gx + 1, gy + 1, gy + 8, cd6)
        # Wood grain lines on deck
        c.vline(gx + 3, gy + 2, gy + 7, cd4)
        c.vline(gx + 5, gy + 2, gy + 8, cd4)

        # 3/4 front block edge + wooden geta teeth (ha) underneath (gy+9..gy+11)
        c.hline(gx + 1, gx + 5, gy + 9, cd3)
        # Front vertical face & bottom tooth block (left/right posts of front tooth + gap shadow)
        c.rect(gx, gy + 10, gx + 6, gy + 11, wd1)
        c.hline(gx + 1, gx + 5, gy + 10, wd3)
        # Side profile peek of upper & lower teeth along right edge (gx+6)
        c.set(gx + 6, gy + 4, wd2)
        c.set(gx + 6, gy + 5, wd1)
        c.set(gx + 6, gy + 6, sh)   # hollow gap between front & back geta teeth!
        c.set(gx + 6, gy + 7, sh)
        c.set(gx + 6, gy + 9, wd2)
        c.set(gx + 6, gy + 10, wd1)

        # Traditional thick V-shaped navy hanao strap
        # Front toe anchor knot (maetsubo)
        c.set(gx + 3, gy + 2, P["red"][3])
        c.set(gx + 3, gy + 3, nv4)
        # Left & right diagonal V straps
        c.set(gx + 2, gy + 4, nv4)
        c.set(gx + 4, gy + 4, nv3)
        c.set(gx + 1, gy + 5, nv5)
        c.set(gx + 2, gy + 5, nv3)
        c.set(gx + 4, gy + 5, nv3)
        c.set(gx + 5, gy + 5, nv2)
        c.set(gx + 1, gy + 6, nv3)
        c.set(gx + 5, gy + 6, nv1)
        # Tiny white dot pattern on navy strap
        c.set(gx + 2, gy + 4, w5)
        c.set(gx + 4, gy + 5, w5)
        # Strap shadow on wood deck
        c.hline(gx + 2, gx + 4, gy + 6, cd3)

    # Pair of wooden geta clogs on left (x=2..8 and x=10..16)
    draw_geta(2, 2)
    draw_geta(10, 2)

    # --- Pair of crisp white split-toe Tabi socks laid neatly side by side on right (x=19..29, y=4..13) ---
    def draw_tabi(tx: int, ty: int, big_toe_on_right: bool) -> None:
        # Width 5px (tx..tx+4), length 9px (ty..ty+8)
        c.rect(tx + 1, ty + 2, tx + 5, ty + 9, sh)
        c.rect(tx, ty + 1, tx + 4, ty + 8, cw1)
        # Soft white cotton body
        c.rect(tx + 1, ty + 1, tx + 3, ty + 7, w5)
        c.vline(tx + 1, ty + 1, ty + 6, w6)
        c.vline(tx + 3, ty + 2, ty + 7, cw4)

        # Iconic split-toe (足袋) cleft at top toe tip (ty..ty+2)!
        c.hline(tx, tx + 4, ty, (0, 0, 0, 0))
        if big_toe_on_right:
            # Left foot tabi: 4-toe lobe on left (tx+1..tx+2), cleft at tx+2/3, big toe on right (tx+3)
            c.set(tx + 1, ty, cw2)
            c.set(tx + 1, ty + 1, w6)
            c.set(tx + 2, ty + 1, cw1)  # split-toe notch!
            c.set(tx + 2, ty + 2, cw2)
            c.set(tx + 3, ty, cw2)
            c.set(tx + 3, ty + 1, w5)
        else:
            # Right foot tabi: big toe on left (tx+1), cleft at tx+2, 4-toe lobe on right (tx+3)
            c.set(tx + 1, ty, cw2)
            c.set(tx + 1, ty + 1, w6)
            c.set(tx + 2, ty + 1, cw1)  # split-toe notch!
            c.set(tx + 2, ty + 2, cw2)
            c.set(tx + 3, ty, cw2)
            c.set(tx + 3, ty + 1, w5)

        # Ankle opening cuff fold & kohaze clasp line near bottom (ty+6..ty+7)
        c.hline(tx + 1, tx + 3, ty + 6, cw3)
        c.hline(tx + 1, tx + 3, ty + 7, w6)
        c.hline(tx + 1, tx + 3, ty + 8, cw1)

    draw_tabi(19, 4, big_toe_on_right=True)
    draw_tabi(25, 4, big_toe_on_right=False)

    c.save("jp-j06-bath-sandals-geta")


# ---------------------------------------------------------------------------
# 8. jp-j06-bath-thermometer-fl (32x16, 2x1, C)
# Floating cypress-wood bath thermometer drifting gently beside two bright yellow yuzu fruits
# ---------------------------------------------------------------------------
def gen_bath_thermometer_fl() -> None:
    c = Canvas(32, 16)
    gl2, gl3, gl4, gl5, gl6 = P["glass"][2:7]
    tl2, tl3, tl4, tl5 = P["teal"][2:6]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    wd0, wd1, wd2 = P["wood"][0:3]
    y1, y2, y3, y4, y5 = P["yellow"][1:6]
    o2, o3, o4 = P["orange"][2:5]
    fl1, fl3, fl4, fl5 = P["foliage"][1], P["foliage"][3], P["foliage"][4], P["foliage"][5]

    # Crisp mineral-water surface ripples & submerged shadow rings (binary alpha, zero blur!)
    c.ellipse(10.0, 9.4, 8.4, 4.2, gl3)
    c.ellipse(10.0, 9.4, 7.4, 3.4, tl3)
    c.ellipse(22.4, 10.2, 4.5, 3.0, gl3)
    c.ellipse(26.8, 6.8, 3.8, 2.6, gl3)
    # Cohesive water ripple highlights hugging the floating wood & yuzu
    for rx, ry in [(3, 12), (8, 13), (15, 13), (18, 11), (22, 13), (26, 12), (30, 7)]:
        c.set(rx, ry, gl6)
    for rx, ry in [(4, 12), (9, 13), (16, 12), (21, 13), (27, 11), (29, 8), (19, 7)]:
        c.set(rx, ry, gl5)

    # --- Floating Hinoki Cypress Bath Thermometer (left: x=3..17, y=4..12) ---
    # Submerged wet wood base shadow
    c.rect(4, 6, 16, 12, gl2)
    # Hinoki wooden float body (rounded 13x7 boat slab: top y=4..9, wet 2px front wall y=10..11)
    c.rect(3, 5, 17, 11, wd1)
    c.hline(4, 16, 4, wd1)
    c.hline(4, 16, 12, gl2)
    # Broad 5px hinoki top face (y=5..9)
    c.rect(4, 5, 16, 9, cd5)
    c.hline(4, 16, 5, cd6)
    c.vline(4, 5, 9, cd6)
    # Wet front thickness above waterline (y=10..11)
    c.hline(4, 16, 10, cd3)
    c.hline(4, 16, 11, cd2)
    c.set(3, 10, wd1)
    c.set(17, 10, wd1)

    # Recessed white thermometer scale channel (x=5..15, y=6..8)
    c.rect(5, 6, 15, 8, cd3)
    c.hline(6, 14, 7, P["white"][6])
    c.hline(6, 14, 8, P["coolwhite"][4])
    # Scale tick marks along top of channel
    for tx in (7, 9, 11, 13):
        c.set(tx, 6, wd1)
    # Bright red alcohol thermometer column + round bulb at right (42°C!)
    c.hline(8, 13, 7, P["red"][3])
    c.rect(13, 7, 14, 8, P["red"][2])
    c.set(14, 7, P["red"][4])

    # Tiny floating hemp tether string loop on left end (x=1..3, y=7..8)
    c.set(2, 7, P["straw"][4])
    c.set(1, 8, P["straw"][3])
    c.set(2, 8, gl5)

    # --- Yuzu Fruit 2 (Back-right, smaller bobbing yuzu: x=24..29, y=3..8) ---
    c.ellipse(26.8, 6.0, 2.8, 2.5, y1)
    c.ellipse(26.8, 5.8, 2.2, 2.0, y4)
    c.set(26, 4, y5)
    c.set(25, 5, y5)
    c.set(28, 6, y3)
    c.set(27, 7, o3)
    # Tiny green citrus stem & leaf
    c.set(27, 3, fl3)
    c.set(28, 3, fl5)
    # Waterline meniscus kiss
    c.hline(25, 29, 8, tl5)

    # --- Yuzu Fruit 1 (Front-right, plump dimpled winter yuzu: x=19..25, y=6..12) ---
    c.ellipse(22.2, 9.4, 3.3, 3.0, o2)
    c.ellipse(22.2, 9.1, 2.7, 2.4, y4)
    # Dimpled citrus shading & bright top-left highlight
    c.set(21, 7, y5)
    c.set(22, 7, y5)
    c.set(20, 8, y5)
    c.set(23, 8, y3)  # citrus pore dimple
    c.set(21, 9, y3)
    c.set(24, 9, y2)
    c.hline(21, 23, 10, o4)
    c.hline(21, 24, 11, o3)
    # Crisp green yuzu leaf & stem crown on top (y=5..6)
    c.set(22, 6, fl1)
    c.set(23, 5, fl4)
    c.set(24, 5, fl5)
    c.set(23, 6, fl3)
    # Waterline meniscus kiss around front yuzu base
    c.set(20, 12, gl6)
    c.hline(21, 24, 12, tl5)
    c.set(25, 11, gl5)

    c.save("jp-j06-bath-thermometer-fl")


# ---------------------------------------------------------------------------
# 9. jp-j06-onsen-cat-warm (32x16, 2x1, C)
# Fluffy calico cat curled happily atop a warm steam-heated volcanic paving stone
# ---------------------------------------------------------------------------
def gen_onsen_cat_warm() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    pv0, pv1, pv2, pv3, pv4, pv5 = P["pavement"][0:6]
    ib1, ib2, ib3, ib4, ib5 = P["ibushi"][1:6]
    w3, w4, w5, w6 = P["white"][3:7]
    kn2, kn3, kn4, kn5 = P["kinari"][2:6]
    o2, o3, o4, o5 = P["orange"][2:6]
    dw1, dw2, dw3 = P["darkwood"][1:4]
    cw3, cw4, cw5 = P["coolwhite"][3:6]

    # Ground contact shadow beneath volcanic slab
    c.ellipse(16.0, 13.0, 13.8, 2.5, sh)

    # --- Warm Volcanic Andesite Paving Stone (x=2..29, y=7..14) ---
    # Stone front vertical thickness (y=10..14)
    c.ellipse(15.5, 11.4, 13.2, 3.2, pv0)
    c.ellipse(15.5, 11.0, 12.6, 2.8, pv2)
    # Chiseled stone block facets & warm sulfur-mineral flecks on front edge
    for x in range(5, 27):
        if c.get(x, 13) == pv2:
            c.set(x, 13, pv1)
    c.vline(11, 11, 13, pv0)  # natural volcanic fissure
    c.vline(21, 11, 13, pv0)
    c.set(6, 12, P["yellow"][2])  # subtle sulfur mineral trace near steam vent
    c.set(25, 12, P["rooftile"][3])

    # Broad flat 3/4 volcanic stone top surface (y=6..11)
    c.ellipse(15.5, 9.2, 12.8, 2.8, pv1)
    c.ellipse(15.5, 9.0, 12.0, 2.3, ib3)
    c.hline(7, 23, 7, ib4)
    c.hline(6, 16, 8, ib4)
    c.set(5, 9, ib5)
    c.set(6, 9, ib5)

    # Warm contact shadow under curled cat on the stone top
    c.ellipse(15.5, 9.2, 7.6, 2.1, pv0)

    # --- Fluffy Calico Cat (三毛猫) curled happily on the stone (x=8..23, y=2..10) ---
    # Plump curled body loaf (x=9..22, y=4..10)
    c.ellipse(15.8, 7.2, 6.4, 2.9, dw1)
    c.ellipse(15.8, 7.0, 5.7, 2.3, w5)
    # Top-left soft white fur highlight
    c.hline(12, 18, 5, w6)
    c.hline(13, 17, 6, w6)
    # Lower belly soft shadow
    c.hline(11, 20, 9, kn2)
    c.hline(12, 19, 8, kn4)

    # Calico patches on back & flank:
    # 1) Warm ginger-orange patch across mid-right back (x=15..19, y=5..7)
    c.rect(15, 5, 18, 7, o4)
    c.hline(15, 17, 5, o5)
    c.set(18, 7, o3)
    # 2) Dark charcoal-brown patch near rump (x=19..21, y=6..8)
    c.rect(19, 6, 20, 8, dw2)
    c.set(19, 6, dw3)

    # Fluffy curled tail wrapping around right side to front (x=18..23, y=7..10)
    c.set(21, 7, o4)
    c.set(22, 8, o3)
    c.set(22, 9, dw2)
    c.set(21, 9, dw1)
    c.set(20, 9, o3)
    c.set(19, 9, w5)

    # Cute tucked cat head on left-front (x=8..14, y=3..9)
    c.ellipse(11.0, 6.2, 3.1, 2.6, dw1)
    c.ellipse(11.0, 6.2, 2.4, 2.0, w6)
    # Calico ear & forehead patches!
    # Left ear (x=9, y=2..3): dark charcoal ear
    c.set(9, 2, dw1)
    c.set(9, 3, dw2)
    c.set(10, 3, P["pink"][4])  # inner ear pink
    c.set(9, 4, dw2)
    # Right ear (x=12..13, y=2..3): ginger-orange ear
    c.set(13, 2, o2)
    c.set(13, 3, o4)
    c.set(12, 3, P["pink"][4])  # inner ear pink
    c.set(12, 4, o4)
    c.set(13, 4, o3)
    # Blissful closed sleeping eyes + tiny pink nose + tucked white paw
    c.set(9, 6, P["cha"][1])
    c.set(12, 6, P["cha"][1])
    c.set(10, 7, P["pink"][3])  # cute pink nose
    c.set(11, 7, kn4)
    # Little white front paw tucked under chin
    c.set(11, 8, w6)
    c.set(12, 8, w5)

    # --- Gentle geothermal steam wisps rising from stone fissures on both sides ---
    # Left steam puff (x=4..6, y=2..8)
    c.set(5, 8, cw3)
    c.set(4, 6, cw4)
    c.set(5, 5, w5)
    c.set(5, 4, w6)
    c.set(4, 3, w5)
    c.set(5, 2, cw4)

    # Right steam puff (x=25..27, y=2..8)
    c.set(26, 8, cw3)
    c.set(27, 6, cw4)
    c.set(26, 5, w5)
    c.set(25, 4, w6)
    c.set(26, 3, w5)
    c.set(27, 2, cw4)

    c.save("jp-j06-onsen-cat-warm")


# ---------------------------------------------------------------------------
# 10. jp-j06-yukata-obi-folded (32x16, 2x1, C)
# Neatly folded indigo-and-white guest yukata, crimson obi belt, and rolled '♨' towel in cedar tray
# ---------------------------------------------------------------------------
def gen_yukata_obi_folded() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    wd0, wd1, wd2 = P["wood"][0:3]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    bl3, bl4, bl5 = P["blue"][3:6]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    w3, w4, w5, w6 = P["white"][3:7]
    cw1, cw2, cw3, cw4 = P["coolwhite"][1:5]

    # Contact shadow under cedar midarebako amenity tray
    c.rect(3, 4, 30, 15, sh)
    c.set(3, 15, (0, 0, 0, 0))

    # --- Natural Cedar Wood Amenity Tray (乱れ箱, x=2..29, y=2..14) ---
    c.rect(2, 2, 29, 14, wd0)
    # Raised cedar rim frame (top view y=2..11)
    c.box(2, 2, 29, 11, cd5)
    c.hline(2, 28, 2, cd6)
    c.vline(2, 2, 11, cd6)
    # Tray interior floor (x=3..28, y=3..10)
    c.rect(3, 3, 28, 10, cd2)
    c.hline(3, 28, 3, wd1)  # inner north shadow under back rim
    # 3/4 front cedar wall (y=12..13, 2px solid wood + subtle finger handle cutout)
    c.hline(3, 28, 12, cd4)
    c.hline(3, 28, 13, cd2)
    c.hline(13, 18, 12, wd2)  # traditional curved handle recess on front face
    c.vline(2, 11, 13, cd3)
    c.vline(29, 3, 13, wd0)

    # --- Neatly Folded Indigo-and-White Guest Yukata (left-center: x=4..18, y=3..10) ---
    c.rect(4, 3, 18, 10, nv0)
    # Yukata main folded indigo cloth surface (y=3..9) + 1px front folded cloth thickness (y=10)
    c.rect(4, 3, 17, 9, nv3)
    c.hline(4, 17, 3, nv4)
    c.hline(4, 17, 10, nv1)  # stacked garment fold edge
    # Traditional white-and-light-blue asanoha/diamond pattern across indigo cotton
    for yy in range(4, 9, 2):
        for xx in range(5, 17, 3):
            c.set(xx + (1 if yy == 6 else 0), yy, w6)
            c.set(xx + (1 if yy == 6 else 0) + 1, yy, bl5)
    # Crisp overlapping Y-shaped yukata collar fold at top-left/center (x=7..13, y=3..7)
    c.vline(8, 3, 6, w5)
    c.vline(12, 3, 5, w5)
    c.set(9, 5, nv2)
    c.set(10, 6, nv1)
    c.set(11, 5, nv2)
    c.set(9, 6, w6)  # white under-collar peek
    c.set(10, 4, nv2)

    # --- Crimson Woven Obi Belt neatly banded/folded across right-middle of yukata (x=14..19, y=3..10) ---
    c.vline(13, 3, 10, nv1)  # cast shadow of obi onto yukata
    c.rect(14, 3, 19, 10, rd0)
    c.rect(14, 3, 18, 9, rd3)
    c.vline(14, 3, 9, rd4)
    c.hline(14, 18, 3, rd4)
    c.set(15, 4, rd5)
    # Woven gold/yellow brocade stitch accent down obi center
    for yy in (4, 6, 8):
        c.set(16, yy, P["yellow"][4])
    # Front folded obi thickness at y=10
    c.hline(14, 18, 10, rd1)

    # --- Rolled/Folded White '♨' Bath Towel on right of tray (x=21..27, y=3..10) ---
    c.vline(20, 4, 10, wd1)
    c.rect(21, 3, 27, 10, cw2)
    # Crisp white top face (x=21..27, y=3..8)
    c.rect(21, 3, 27, 8, w6)
    c.vline(27, 3, 8, w4)
    # Rolled towel spiral front end at y=9..10 (3/4 cylinder roll!)
    c.hline(21, 27, 9, cw3)
    c.hline(22, 26, 10, w5)
    c.set(21, 10, cw1)
    c.set(27, 10, cw1)

    # Iconic tiny red '♨' onsen mark printed cleanly on the white towel (x=22..26, y=3..7)
    # Three rising steam ticks (y=3..5)
    c.set(23, 4, rd3)
    c.set(23, 5, rd4)
    c.set(24, 3, rd3)
    c.set(24, 4, rd3)
    c.set(25, 4, rd3)
    c.set(25, 5, rd4)
    # Curved hot-spring basin arc (y=6..7)
    c.set(22, 6, rd3)
    c.set(26, 6, rd3)
    c.hline(23, 25, 7, rd2)

    c.save("jp-j06-yukata-obi-folded")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j06-kerorin-rubberduck", 2, 1, "C"),
    ("jp-j06-milk-bottles-trio", 2, 1, "C"),
    ("jp-j06-onsen-eggs-basket", 2, 1, "C"),
    ("jp-j06-ryokan-slippers-pr", 2, 1, "C"),
    ("jp-j06-pingpong-paddles", 2, 1, "C"),
    ("jp-j06-ryokan-manju-tea", 2, 1, "C"),
    ("jp-j06-bath-sandals-geta", 2, 1, "C"),
    ("jp-j06-bath-thermometer-fl", 2, 1, "C"),
    ("jp-j06-onsen-cat-warm", 2, 1, "C"),
    ("jp-j06-yukata-obi-folded", 2, 1, "C"),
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
        "J06 Onsen, Ryokan & Sento - Final Batch j06_b10 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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
        ty = y0 + cell_h - sprite.height - 14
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
    gen_kerorin_rubberduck()
    gen_milk_bottles_trio()
    gen_onsen_eggs_basket()
    gen_ryokan_slippers_pr()
    gen_pingpong_paddles()
    gen_ryokan_manju_tea()
    gen_bath_sandals_geta()
    gen_bath_thermometer_fl()
    gen_onsen_cat_warm()
    gen_yukata_obi_folded()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
