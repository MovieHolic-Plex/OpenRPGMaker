#!/usr/bin/env python3
"""
J07 Traditional Tatami, Kominka & Japanese Garden (j07_tatami_kominka_garden) — Final Batch j07_b10
고민가·다다미·정원 스토리 마이크로소품 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- No baked-in people (cute napping calico cat is allowed)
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
# 1. jp-j07-katori-buta-pig (32x16, 2x1, C)
# Iconic white ceramic pig-shaped mosquito coil burner with glowing green spiral coil & smoke
# ---------------------------------------------------------------------------
def gen_katori_buta_pig() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]
    w3, w4, w5, w6 = P["white"][3:7]
    fl1, fl2, fl3, fl4, fl5 = P["foliage"][1:6]
    gr2, gr3, gr4 = P["green"][2:5]
    bl2, bl3, bl4 = P["blue"][2:5]
    st2, st4, st5 = P["steel"][2], P["steel"][4], P["steel"][5]

    # Contact shadows (ceramic pig + spare coil on mat/box)
    c.ellipse(12.2, 13.0, 8.2, 2.2, sh)
    c.ellipse(26.0, 12.6, 4.2, 2.0, sh)

    # Stubby ceramic pig feet (y=12..13)
    for fx in (7, 10, 15, 18):
        c.rect(fx, 12, fx + 1, 13, cw0)
        c.set(fx, 12, cw3)

    # Plump white porcelain pig body (x=4..20, y=5..12)
    c.ellipse(12.5, 8.8, 7.6, 4.0, cw0)
    c.ellipse(12.5, 8.5, 6.9, 3.4, w5)
    # Smooth ceramic top-left highlight & curved lower belly shading
    c.hline(8, 16, 6, w6)
    c.hline(9, 15, 5, w6)
    c.hline(7, 18, 11, cw2)
    c.hline(8, 17, 10, cw4)

    # Traditional indigo glaze floral accent painted on pig upper-rear flank
    c.set(17, 7, bl4)
    c.set(18, 7, bl3)
    c.set(18, 8, bl2)

    # Cute curled ceramic tail on right rear (x=20, y=7..8)
    c.set(20, 7, cw2)
    c.set(20, 8, cw0)

    # Flared snout / open mouth cylinder facing left (x=4..8, y=6..11)
    c.ellipse(6.0, 8.6, 2.5, 2.8, cw0)
    c.ellipse(5.8, 8.5, 1.9, 2.2, cw4)
    c.set(5, 6, w6)
    c.set(6, 6, w6)
    # Dark snout opening cavity
    c.rect(5, 8, 6, 9, sh)
    c.set(5, 7, cw1)

    # Two perky ceramic pig ears above brow (x=7..10, y=3..5) separated cleanly from handle
    c.set(7, 3, cw0)
    c.set(7, 4, w6)
    c.set(8, 4, P["pink"][4])
    c.set(9, 3, cw0)
    c.set(9, 4, w6)
    c.set(10, 4, cw2)
    # Glazed dark bead eye on brow
    c.set(8, 6, P["ink"][0])

    # Arched wire carrying handle over the back (x=12..16, y=2..4)
    c.hline(13, 15, 2, st5)
    c.set(12, 3, st4)
    c.set(16, 3, st2)
    c.set(12, 4, cw1)
    c.set(16, 4, cw1)

    # Wide side/top chamber opening showing dark interior + glowing green spiral mosquito coil!
    c.ellipse(13.2, 8.8, 3.6, 2.3, cw1)
    c.ellipse(13.2, 8.9, 3.0, 1.8, sh)
    # Green spiral katori-senko coil peeking inside cavity (x=11..15, y=8..10)
    c.hline(11, 14, 8, gr4)
    c.set(15, 9, gr3)
    c.hline(12, 14, 10, fl4)
    c.set(11, 9, fl3)
    c.set(13, 9, fl5)
    # Tiny glowing ember tip inside coil!
    c.set(12, 9, P["orange"][4])
    c.set(11, 8, P["yellow"][5])

    # Delicate fragrant white smoke wisp drifting up from pig snout (x=2..4, y=1..6)
    c.set(4, 6, cw4)
    c.set(3, 5, w5)
    c.set(2, 4, w6)
    c.set(3, 3, w5)
    c.set(3, 2, cw4)
    c.set(2, 1, cw3)

    # Spare green spiral mosquito coil resting on a tiny brass stand on right (x=22..29, y=8..13)
    c.ellipse(25.8, 10.8, 3.8, 2.2, fl1)
    c.ellipse(25.8, 10.6, 3.2, 1.7, gr4)
    # Spiral groove rings
    c.hline(24, 27, 10, fl2)
    c.set(24, 11, gr3)
    c.hline(25, 27, 11, fl5)
    c.set(26, 10, P["yellow"][4])  # tiny brass center stand tab

    c.save("jp-j07-katori-buta-pig")


# ---------------------------------------------------------------------------
# 2. jp-j07-mikan-basket-sm (32x16, 2x1, C)
# Small woven bamboo basket piled with bright orange mikan tangerines and peeled rind beside it
# ---------------------------------------------------------------------------
def gen_mikan_basket_sm() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    st0, st1, st2, st3, st4, st5 = P["straw"]
    cd2, cd3, cd4, cd5 = P["cedar"][2:6]
    wd0, wd1 = P["wood"][0], P["wood"][1]
    o1, o2, o3, o4, o5 = P["orange"][1:6]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    fl2, fl3, fl4, fl5 = P["foliage"][2:6]
    cr4, cr5, cr6 = P["cream"][4:7]

    # Contact shadows (bamboo basket + peeled mikan rind)
    c.ellipse(10.5, 12.8, 8.5, 2.3, sh)
    c.ellipse(25.5, 12.6, 4.6, 2.2, sh)

    # Woven bamboo basket lower wall (x=2..18, y=6..13)
    c.ellipse(10.2, 9.8, 8.2, 3.8, wd0)
    c.ellipse(10.2, 9.4, 7.5, 3.3, st2)
    for y in range(8, 13):
        for x in range(3, 18):
            if c.get(x, y) == st2:
                if (x + y) % 2 == 0:
                    c.set(x, y, st4 if x < 11 else st3)
                else:
                    c.set(x, y, cd2 if x > 12 else st1)

    # Braided bamboo rim (y=5..9)
    c.ellipse(10.2, 6.7, 8.3, 3.0, wd1)
    c.ellipse(10.2, 6.6, 7.6, 2.4, st4)
    for x in range(4, 17, 2):
        if c.get(x, 4) == st4:
            c.set(x, 4, st5)
    c.ellipse(10.2, 6.7, 6.5, 1.8, st1)

    def draw_mikan(mx: float, my: float, rx: float, ry: float, leaf: bool = False) -> None:
        c.ellipse(mx, my, rx + 0.5, ry + 0.5, o1)
        c.ellipse(mx, my, rx, ry, o4)
        ix, iy = int(round(mx)), int(round(my))
        c.set(ix - 1, iy - 1, y5)
        c.set(ix, iy - 1, o5)
        c.set(ix - 1, iy, o5)
        c.set(ix + 1, iy, o3)
        c.set(ix + 1, iy + 1, o2)
        c.set(ix, iy + 1, o3)
        # Tiny green citrus calyx dot on top
        c.set(ix, iy - int(round(ry)), fl3)
        if leaf:
            c.set(ix + 1, iy - int(round(ry)), fl5)
            c.set(ix + 2, iy - int(round(ry)), fl4)

    # Generous pyramid pile of 6 plump orange mikan tangerines
    draw_mikan(7.2, 5.2, 2.0, 1.6)
    draw_mikan(13.0, 5.2, 2.0, 1.6)
    draw_mikan(10.2, 3.8, 2.1, 1.7, leaf=True)
    draw_mikan(6.4, 6.8, 2.0, 1.5)
    draw_mikan(13.8, 6.8, 2.0, 1.5)
    draw_mikan(10.2, 6.5, 2.2, 1.6)

    # Front braided basket rim overlapping bottom of front mikans
    for x in range(5, 16):
        c.set(x, 8, st4 if x % 2 == 0 else cd4)
        c.set(x, 9, wd1 if x % 3 == 0 else st2)

    # --- Peeled Mikan Rind & Juicy Segments beside basket (x=21..30, y=7..14) ---
    # 4-petal splayed orange peel skin on floor showing white pith inside
    c.ellipse(25.2, 11.6, 4.2, 2.2, o2)
    # Outer orange peel petal tips (left, right, back, front)
    c.rect(21, 11, 22, 12, o3)
    c.rect(28, 11, 29, 12, o3)
    c.rect(24, 9, 26, 10, o4)
    c.rect(24, 13, 26, 13, o2)
    # Pale cream-white inner pith lining of splayed peel
    c.rect(22, 11, 28, 12, cr5)
    c.hline(23, 27, 10, cr6)
    c.set(22, 11, cr6)
    c.set(28, 12, cr4)

    # Plump peeled orange mikan segments resting in/beside the open peel (x=23..27, y=7..11)
    c.ellipse(25.2, 9.4, 2.4, 1.8, o2)
    c.ellipse(25.2, 9.2, 1.9, 1.4, o4)
    c.set(24, 8, o5)
    c.set(25, 8, P["white"][6])  # delicate white citrus pith center thread!
    c.set(26, 9, o3)

    c.save("jp-j07-mikan-basket-sm")


# ---------------------------------------------------------------------------
# 3. jp-j07-uchiwa-tea-set (32x16, 2x1, C)
# Blue wave-patterned round paper uchiwa summer fan next to two chilled amber mugicha glasses
# ---------------------------------------------------------------------------
def gen_uchiwa_tea_set() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    w4, w5, w6 = P["white"][4:7]
    st2, st3, st4, st5 = P["straw"][2:6]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    wd0, wd1 = P["wood"][0], P["wood"][1]
    rt2, rt3, rt4, rt5 = P["rooftile"][2:6]
    o2, o3, o4 = P["orange"][2:5]

    # Contact shadows (uchiwa fan + two coasters)
    c.ellipse(10.8, 9.2, 5.8, 4.0, sh)
    c.rect(17, 8, 24, 12, sh)
    c.rect(23, 11, 30, 15, sh)

    # --- Round Paper Uchiwa Summer Fan (left: x=1..16, y=3..14) ---
    # Flat bamboo handle extending bottom-left (x=2..6, y=10..13)
    for step in range(4):
        hx, hy = 5 - step, 10 + step
        c.set(hx, hy, st5)
        c.set(hx + 1, hy, cd4)
        c.set(hx + 1, hy + 1, sh)
    c.set(1, 13, wd1)

    # Round-oval uchiwa fan blade (x=5..16, y=3..12)
    c.ellipse(10.5, 7.6, 5.6, 4.4, nv1)
    c.ellipse(10.5, 7.4, 4.9, 3.8, w6)
    # Cool blue summer wave (Seigaiha / surf) print across the fan face!
    for y in range(5, 11):
        for x in range(6, 15):
            if c.get(x, y) == w6:
                # Diagonal wave bands
                val = (x + y * 2) % 5
                if val in (0, 1):
                    c.set(x, y, bl4 if y < 8 else bl3)
                elif val == 2:
                    c.set(x, y, nv3 if y >= 8 else bl5)
                elif val == 3:
                    c.set(x, y, gl6)
    # Crisp white foam crest & subtle red sun/seal dot on fan
    c.set(9, 5, P["red"][3])
    c.set(10, 5, P["red"][4])
    # Bamboo fan spine flare at base of fan head (x=6..8, y=9..10)
    c.set(6, 9, st4)
    c.set(7, 9, st5)
    c.set(7, 10, cd3)

    # --- Helper for chilled amber mugicha glass on cedar coaster ---
    def draw_mugicha_glass(cx: int, cy: int) -> None:
        # Square/round 3/4 cedar wood coaster (width 7px: cx-1..cx+5, height 4px: cy+6..cy+9)
        c.rect(cx - 1, cy + 6, cx + 5, cy + 8, wd0)
        c.rect(cx, cy + 6, cx + 4, cy + 7, cd5)
        c.hline(cx, cx + 4, cy + 6, cd6)
        c.hline(cx, cx + 4, cy + 8, cd2)

        # Glass tumbler (width 5px: cx..cx+4, height 8px: cy..cy+7)
        c.rect(cx, cy, cx + 4, cy + 7, P["coolwhite"][0])
        # Icy glass rim (cy..cy+1)
        c.hline(cx + 1, cx + 3, cy, gl6)
        c.set(cx, cy, gl5)
        c.set(cx + 4, cy, gl4)
        c.set(cx + 1, cy + 1, w6)      # floating ice cube specular!
        c.set(cx + 2, cy + 1, gl6)     # floating ice cube
        c.set(cx + 3, cy + 1, rt5)

        # Roasted amber mugicha barley tea body (cy+2..cy+6)
        for yy in range(cy + 2, cy + 7):
            c.set(cx + 1, yy, rt5 if yy < cy + 4 else o4)
            c.set(cx + 2, yy, o3)
            c.set(cx + 3, yy, rt3)
        # Chilled vertical glass highlight down left side
        c.vline(cx + 1, cy + 2, cy + 5, P["yellow"][5])
        c.vline(cx, cy + 1, cy + 6, gl4)
        c.vline(cx + 4, cy + 1, cy + 6, rt2)
        # Thick clear glass bottom base at cy+6..cy+7
        c.hline(cx + 1, cx + 3, cy + 6, gl5)
        c.hline(cx + 1, cx + 3, cy + 7, gl3)

    # Back-left glass (x=18..22, y=2..9) + Front-right glass (x=24..28, y=5..12)
    draw_mugicha_glass(18, 2)
    draw_mugicha_glass(24, 5)

    c.save("jp-j07-uchiwa-tea-set")


# ---------------------------------------------------------------------------
# 4. jp-j07-calico-cat-nap (32x16, 2x1, C)
# Plump calico housecat curled up blissfully asleep atop a crimson square zabuton floor cushion
# ---------------------------------------------------------------------------
def gen_calico_cat_nap() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    mp1, mp2, mp3, mp4 = P["maple"][1:5]
    ak3, ak4, ak5 = P["aka"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    w4, w5, w6 = P["white"][4:7]
    kn2, kn3, kn4, kn5 = P["kinari"][2:6]
    o2, o3, o4, o5 = P["orange"][2:6]
    kr1, kr2, kr3 = P["kuro"][1:4]
    dw1, dw2 = P["darkwood"][1], P["darkwood"][2]

    # Soft shadow under square zabuton floor cushion
    c.rect(4, 7, 29, 15, sh)
    c.set(4, 15, (0, 0, 0, 0))
    c.set(29, 7, (0, 0, 0, 0))

    # --- Crimson Square Zabuton Floor Cushion (3/4 perspective: x=3..28, y=5..14) ---
    # Outer cushion contour with slightly puffed rounded edges
    c.rect(3, 6, 28, 13, mp1)
    c.hline(5, 26, 5, mp1)
    c.hline(5, 26, 14, rd0)
    # Puffy crimson silk/cotton top surface (y=6..11)
    c.rect(4, 6, 27, 11, rd3)
    c.hline(5, 26, 6, rd4)
    c.hline(4, 14, 7, rd4)
    c.set(5, 6, rd5)
    c.set(6, 6, rd5)
    # Subtle woven brocade border line inset 1px on cushion top
    c.hline(6, 25, 7, ak4)
    c.hline(6, 25, 11, mp3)
    # Plump 3/4 front cushion side thickness & center seam (y=12..13)
    c.hline(4, 27, 12, rd2)
    c.hline(4, 27, 13, mp2)
    c.hline(5, 26, 12, ak3)
    c.hline(6, 25, 13, rd1)
    # Four traditional cream-gold corner tassels (房)!
    c.set(3, 6, cr6)
    c.set(4, 5, cr5)
    c.set(28, 6, cr5)
    c.set(27, 5, cr4)
    c.set(3, 13, cr6)
    c.set(4, 14, cr5)
    c.set(28, 13, cr5)
    c.set(27, 14, cr4)

    # Cozy depression shadow under napping cat on crimson cushion
    c.ellipse(15.8, 9.6, 7.6, 2.3, mp1)

    # --- Plump Calico Cat (三毛猫) Curled Blissfully Asleep (x=8..23, y=2..10) ---
    # Curled round cat body (x=9..22, y=4..10)
    c.ellipse(16.0, 7.2, 6.4, 2.9, dw1)
    c.ellipse(16.0, 7.0, 5.7, 2.3, w5)
    c.hline(12, 18, 5, w6)
    c.hline(13, 17, 6, w6)
    c.hline(11, 20, 9, kn3)
    c.hline(12, 19, 8, kn4)

    # Calico patches: bright ginger-orange saddle + dark charcoal rump spot
    c.rect(15, 5, 18, 7, o4)
    c.hline(15, 17, 5, o5)
    c.set(18, 7, o3)
    c.rect(19, 6, 20, 8, kr2)
    c.set(19, 6, kr3)

    # Fluffy calico tail curled snugly forward around right flank (x=19..23, y=7..10)
    c.set(21, 7, o4)
    c.set(22, 8, o3)
    c.set(22, 9, kr2)
    c.set(21, 9, kr1)
    c.set(20, 9, o4)
    c.set(19, 9, w6)

    # Sleeping cat head nestled on front-left (x=8..14, y=2..9)
    c.ellipse(11.0, 6.2, 3.1, 2.6, dw1)
    c.ellipse(11.0, 6.2, 2.4, 2.0, w6)
    # Left ear (charcoal-black patch) & Right ear (ginger-orange patch)
    c.set(9, 2, kr1)
    c.set(9, 3, kr2)
    c.set(10, 3, P["pink"][4])
    c.set(9, 4, kr2)
    c.set(13, 2, o2)
    c.set(13, 3, o4)
    c.set(12, 3, P["pink"][4])
    c.set(12, 4, o4)
    c.set(13, 4, o3)
    # Blissfully closed eyes, tiny pink nose, and tucked white front paw
    c.set(9, 6, dw2)
    c.set(12, 6, dw2)
    c.set(10, 7, P["pink"][3])
    c.set(11, 7, kn4)
    c.set(11, 8, w6)
    c.set(12, 8, w5)

    c.save("jp-j07-calico-cat-nap")


# ---------------------------------------------------------------------------
# 5. jp-j07-origami-cranes-tr (32x16, 2x1, C)
# Small wooden tray holding colorful square origami paper sheets and three red, gold & blue cranes
# ---------------------------------------------------------------------------
def gen_origami_cranes_tr() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cd1, cd2, cd3, cd4, cd5, cd6 = P["cedar"][1:7]
    wd0, wd1, wd2 = P["wood"][0:3]
    gr3, gr4, gr5 = P["green"][3:6]
    pk3, pk4, pk5 = P["pink"][3:6]
    cr4, cr5, cr6 = P["cream"][4:7]
    w5, w6 = P["white"][5], P["white"][6]

    # Contact shadow under wooden tray
    c.rect(3, 5, 30, 15, sh)
    c.set(3, 15, (0, 0, 0, 0))

    # --- Natural Hinoki/Cedar Wooden Tray (x=2..29, y=3..14) ---
    c.rect(2, 3, 29, 14, wd0)
    # Raised outer tray rim (top view y=3..11)
    c.box(2, 3, 29, 11, cd5)
    c.hline(2, 28, 3, cd6)
    c.vline(2, 3, 11, cd6)
    # Inner wooden tray bed (x=3..28, y=4..10)
    c.rect(3, 4, 28, 10, cd3)
    c.hline(3, 28, 4, cd1)  # inner north rim shadow
    c.hline(4, 27, 5, cd4)
    # 3/4 front wooden tray wall (y=12..13)
    c.hline(3, 28, 12, cd4)
    c.hline(3, 28, 13, cd2)
    c.vline(2, 11, 13, cd3)
    c.vline(29, 4, 13, wd0)

    # --- Fanned Stack of Square Origami Chiyogami Sheets (left: x=4..12, y=5..10) ---
    # Bottom emerald-green square sheet (x=4..9, y=6..10)
    c.rect(4, 6, 9, 10, gr3)
    c.rect(4, 6, 8, 9, gr4)
    c.hline(4, 8, 6, gr5)
    # Middle sakura-pink square sheet shifted right-up (x=5..10, y=5..9)
    c.rect(5, 5, 10, 9, pk3)
    c.rect(5, 5, 9, 8, pk4)
    c.hline(5, 9, 5, pk5)
    # Top patterned cream-and-vermilion chiyogami square (x=6..11, y=6..10)
    c.rect(6, 6, 11, 10, wd1)
    c.rect(6, 6, 10, 9, cr6)
    c.set(7, 7, P["red"][4])
    c.set(9, 7, P["yellow"][4])
    c.set(8, 8, P["blue"][4])
    c.set(10, 8, P["red"][3])

    # --- Helper for Crisp 3/4 Folded Origami Paper Crane (Orizuru) ---
    def draw_crane(
        ox: int,
        oy: int,
        c_dark: tuple[int, int, int, int],
        c_mid: tuple[int, int, int, int],
        c_hi: tuple[int, int, int, int],
        c_spec: tuple[int, int, int, int],
    ) -> None:
        # Footprint ~6x6 (ox..ox+5, oy..oy+5)
        # Tray contact shadow under crane belly
        c.hline(ox + 1, ox + 4, oy + 5, cd1)
        # Back wing tip lifting up-left (ox+1..ox+2, oy..oy+2)
        c.set(ox + 2, oy, c_spec)
        c.set(ox + 2, oy + 1, c_hi)
        c.set(ox + 3, oy + 1, c_mid)
        # Slender crane neck & head/beak on left (ox..ox+1, oy+1..oy+3)
        c.set(ox, oy + 1, c_hi)      # beak tip pointing left!
        c.set(ox + 1, oy + 1, c_spec)
        c.set(ox + 1, oy + 2, c_hi)
        c.set(ox + 1, oy + 3, c_mid)
        # Central folded diamond body + white paper reverse crease peek
        c.rect(ox + 2, oy + 2, ox + 3, oy + 4, c_mid)
        c.set(ox + 2, oy + 2, c_spec)
        c.set(ox + 3, oy + 3, w6)    # classic white inner origami fold peek!
        # Upright tail spike on right (ox+4..ox+5, oy+1..oy+3)
        c.set(ox + 5, oy + 1, c_hi)
        c.set(ox + 4, oy + 2, c_mid)
        c.set(ox + 4, oy + 3, c_dark)
        # Front wing sweeping down-forward (ox+2..ox+4, oy+3..oy+4)
        c.set(ox + 2, oy + 4, c_hi)
        c.set(ox + 3, oy + 4, c_dark)

    # 1) Red crane (front-middle: x=13..18, y=5..10)
    draw_crane(13, 5, P["red"][1], P["red"][3], P["red"][4], P["red"][5])
    # 2) Gold crane (upper-middle-right: x=18..23, y=2..7)
    draw_crane(18, 2, P["yellow"][2], P["yellow"][3], P["yellow"][4], P["yellow"][5])
    # 3) Blue crane (front-right: x=22..27, y=5..10)
    draw_crane(22, 5, P["blue"][2], P["blue"][3], P["blue"][4], P["blue"][5])

    c.save("jp-j07-origami-cranes-tr")


# ---------------------------------------------------------------------------
# 6. jp-j07-ramune-watermelon (32x16, 2x1, C)
# Glazed ceramic summer plate holding two crisp red watermelon slices with seeds & bamboo fork
# ---------------------------------------------------------------------------
def gen_ramune_watermelon() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cw1, cw2, cw3, cw4, cw5 = P["coolwhite"][1:6]
    w4, w5, w6 = P["white"][4:7]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    nv1, nv2 = P["navy"][1], P["navy"][2]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:6]
    pk4 = P["pink"][4]
    fl1, fl2, fl3, fl4, fl6 = P["foliage"][1], P["foliage"][2], P["foliage"][3], P["foliage"][4], P["foliage"][6]
    gr2, gr3, gr4 = P["green"][2:5]
    st2, st3, st4, st5 = P["straw"][2:6]
    cd3, cd4 = P["cedar"][3], P["cedar"][4]

    # Contact shadows (ceramic sometsuke plate + bamboo fork rest)
    c.ellipse(13.2, 11.4, 10.6, 3.6, sh)
    c.rect(26, 7, 30, 14, sh)

    # --- Blue-and-White Glazed Ceramic Summer Plate (Sometsuke, x=2..23, y=5..14) ---
    c.ellipse(12.8, 10.2, 10.4, 3.8, nv1)
    c.ellipse(12.8, 9.8, 9.8, 3.4, w5)
    # Cobalt-blue painted rim motifs around ceramic border
    for rx, ry in [(4, 9), (5, 8), (7, 7), (18, 7), (20, 8), (21, 9), (6, 12), (10, 13), (15, 13), (19, 12)]:
        c.set(rx, ry, bl3 if ry >= 10 else bl4)
    # Plate inner recessed well
    c.ellipse(12.8, 9.8, 7.6, 2.4, cw4)
    c.ellipse(12.8, 9.6, 7.0, 2.1, w6)

    # --- Helper for Crisp 3/4 Triangular Watermelon Wedge ---
    # Upright/tilted 3/4 triangular slice with arched green rind base on bottom-right & pointed red tip at top!
    def draw_watermelon_slice(wx: int, wy: int) -> None:
        # Plate shadow beneath wedge
        c.hline(wx + 1, wx + 9, wy + 7, cw2)
        # Green outer rind curve along bottom (wx..wx+9, wy+5..wy+7)
        c.hline(wx + 1, wx + 8, wy + 7, fl1)
        c.hline(wx, wx + 9, wy + 6, gr3)
        c.set(wx, wy + 5, gr4)
        c.set(wx + 9, wy + 5, fl2)
        # Crisp white-pale-green inner rind arc (wy+5..wy+6)
        c.hline(wx + 1, wx + 8, wy + 6, fl6)
        c.set(wx + 1, wy + 5, w6)
        c.set(wx + 8, wy + 5, fl6)

        # Juicy crimson-red triangular watermelon flesh rising to apex at (wx+4..wx+5, wy)
        c.hline(wx + 4, wx + 5, wy, pk4)
        c.hline(wx + 3, wx + 6, wy + 1, rd4)
        c.set(wx + 3, wy + 1, rd5)
        c.hline(wx + 2, wx + 7, wy + 2, rd3)
        c.set(wx + 2, wy + 2, rd4)
        c.hline(wx + 2, wx + 7, wy + 3, rd3)
        c.set(wx + 7, wy + 3, rd2)
        c.hline(wx + 1, wx + 8, wy + 4, rd3)
        c.set(wx + 1, wy + 4, rd4)
        c.set(wx + 8, wy + 4, rd2)
        c.hline(wx + 2, wx + 7, wy + 5, rd2)

        # Crisp dark watermelon seeds dotted on the red flesh!
        c.set(wx + 4, wy + 2, sh)
        c.set(wx + 6, wy + 3, sh)
        c.set(wx + 3, wy + 4, sh)
        c.set(wx + 5, wy + 4, sh)

    # Back-left slice (x=4..13, y=2..9) + Front-right overlapping slice (x=10..19, y=4..11)
    draw_watermelon_slice(4, 2)
    draw_watermelon_slice(10, 4)

    # --- Dainty Two-Pronged Bamboo Fruit Fork on Porcelain Rest (right: x=25..29, y=4..13) ---
    # Tiny blue-and-white ceramic fork rest bar at y=8..9
    c.rect(25, 8, 29, 9, bl2)
    c.hline(25, 28, 8, w6)
    c.set(27, 8, bl4)
    # Two slender bamboo fork tines pointing up (y=4..6)
    c.vline(26, 4, 6, st5)
    c.vline(28, 4, 6, st4)
    # Fork shoulder & bamboo handle extending down (y=7..13)
    c.hline(26, 28, 7, st4)
    c.vline(27, 8, 13, st5)
    c.vline(28, 8, 13, cd3)
    c.set(27, 13, cd4)

    c.save("jp-j07-ramune-watermelon")


# ---------------------------------------------------------------------------
# 7. jp-j07-bamboo-earpick-bx (32x16, 2x1, C)
# Compact wooden Japanese sewing box (haribako) with red pincushion, thread spools & sewing shears
# ---------------------------------------------------------------------------
def gen_bamboo_earpick_bx() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    dw0, dw1, dw2, dw3, dw4 = P["darkwood"][0:5]
    fw1, fw2, fw3, fw4, fw5 = P["floorwood"][1:6]
    cd3, cd4, cd5, cd6 = P["cedar"][3:7]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:6]
    st1, st2, st3, st4, st5, st6 = P["steel"][1:7]
    y3, y4, y5 = P["yellow"][3:6]
    w5, w6 = P["white"][5], P["white"][6]

    # Contact shadows (wooden haribako chest + shears + spare spool)
    c.rect(3, 6, 20, 15, sh)
    c.rect(21, 7, 26, 14, sh)
    c.rect(27, 9, 30, 14, sh)

    # --- Traditional Wooden Haribako Sewing Box (left: x=2..19, y=2..14) ---
    c.rect(2, 4, 19, 14, dw0)
    # Top wooden frame & divider (y=4..8)
    c.box(2, 4, 19, 8, fw4)
    c.hline(2, 18, 4, cd5)
    c.vline(2, 4, 8, cd5)
    c.vline(11, 4, 8, fw3)  # center wooden partition between spool tray & pincushion well

    # Left open top tray holding colorful wooden thread spools (x=3..10, y=5..7)
    c.rect(3, 5, 10, 7, dw1)
    # Spool 1 (indigo blue thread, x=4..5, y=5..7)
    c.set(4, 5, cd5)
    c.set(4, 6, P["blue"][4])
    c.set(5, 6, P["blue"][3])
    c.set(4, 7, cd4)
    # Spool 2 (snow white thread, x=6..7, y=5..7)
    c.set(6, 5, cd5)
    c.set(6, 6, w6)
    c.set(7, 6, w5)
    c.set(6, 7, cd4)
    # Spool 3 (golden yellow thread, x=8..9, y=5..7)
    c.set(8, 5, cd5)
    c.set(8, 6, y5)
    c.set(9, 6, y4)
    c.set(8, 7, cd4)

    # Plump Red Silk Pincushion (針山) rising from right top well (x=12..18, y=3..7)
    c.rect(12, 4, 18, 7, rd1)
    c.rect(12, 3, 17, 6, rd3)
    c.hline(13, 16, 3, rd4)
    c.set(13, 4, rd5)
    c.set(14, 4, rd4)
    # Tiny gleaming sewing pins with colorful glass bead heads stuck in pincushion!
    c.set(13, 1, w6)             # white pearl pinhead
    c.set(13, 2, st5)
    c.set(16, 1, y5)             # yellow glass pinhead
    c.set(16, 2, st5)
    c.set(18, 2, P["glass"][6])  # aqua glass pinhead
    c.set(17, 3, st4)

    # 3/4 Front face of Haribako chest with two small drawers & brass pulls (y=9..13)
    c.rect(3, 9, 18, 13, fw2)
    # Upper drawer (y=9..10) & Lower drawer (y=12..13) separated by wood rail (y=11)
    c.hline(3, 18, 9, fw3)
    c.hline(3, 18, 11, dw2)
    c.hline(3, 18, 12, fw3)
    c.hline(3, 18, 13, fw1)
    # Brass drawer pull knobs
    c.hline(9, 11, 10, y4)
    c.hline(9, 11, 12, y4)

    # --- Traditional Japanese Thread Shears / Nigiribasaki (center-right: x=21..25, y=5..13) ---
    # Gleaming pointed twin steel blades at top (y=5..8)
    c.set(22, 5, st6)
    c.set(24, 5, st5)
    c.set(22, 6, st6)
    c.set(23, 6, sh)
    c.set(24, 6, st5)
    c.set(22, 7, st5)
    c.set(23, 7, st3)
    c.set(24, 7, st4)
    # Dark forged iron spring-loop grip with crisp open inner loop (x=21..25, y=8..13)
    c.vline(21, 8, 12, st3)
    c.vline(25, 8, 12, st2)
    c.set(22, 8, st4)
    c.set(24, 8, st2)
    c.hline(22, 24, 13, st3)
    c.rect(22, 9, 24, 12, sh)
    c.rect(22, 9, 23, 11, (0, 0, 0, 0))

    # --- Upright Extra Spool of Teal/Mint Silk Thread on far right (x=27..29, y=8..12) ---
    c.hline(27, 29, 8, cd6)
    c.rect(27, 9, 29, 11, P["teal"][4])
    c.vline(27, 9, 11, P["teal"][5])
    c.vline(29, 9, 11, P["teal"][2])
    c.hline(27, 29, 12, cd4)

    c.save("jp-j07-bamboo-earpick-bx")


# ---------------------------------------------------------------------------
# 8. jp-j07-wooden-geta-pair (32x16, 2x1, C)
# Pair of traditional two-toothed wooden geta sandals with crimson straps beside woven straw zori
# ---------------------------------------------------------------------------
def gen_wooden_geta_pair() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2:7]
    wd0, wd1, wd2, wd3 = P["wood"][0:4]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1:6]
    st0, st1, st2, st3, st4, st5 = P["straw"]
    nv1, nv2, nv3, nv4 = P["navy"][1:5]
    w5 = P["white"][5]

    def draw_crimson_geta(gx: int, gy: int) -> None:
        # Width 6px (gx..gx+5), top deck gy..gy+9, front thickness + teeth gy+10..gy+11
        c.rect(gx + 1, gy + 2, gx + 6, gy + 12, sh)

        # Rectangular paulownia wooden deck (gx..gx+5, gy..gy+9)
        c.rect(gx, gy, gx + 5, gy + 9, wd0)
        c.rect(gx + 1, gy + 1, gx + 4, gy + 8, cd5)
        c.hline(gx + 1, gx + 4, gy + 1, cd6)
        c.vline(gx + 1, gy + 1, gy + 8, cd6)
        # Natural wood grain streak
        c.vline(gx + 3, gy + 2, gy + 7, cd4)

        # 3/4 front wooden block thickness + visible two-tooth gap along side!
        c.hline(gx + 1, gx + 4, gy + 9, cd3)
        c.rect(gx, gy + 10, gx + 5, gy + 11, wd1)
        c.hline(gx + 1, gx + 4, gy + 10, wd3)
        # Side peek of upper & lower teeth (ha) with hollow gap between them
        c.set(gx + 5, gy + 4, wd2)
        c.set(gx + 5, gy + 6, sh)
        c.set(gx + 5, gy + 7, sh)
        c.set(gx + 5, gy + 9, wd2)

        # Vibrant Crimson Cloth V-Straps (Hanao)
        c.set(gx + 2, gy + 2, w5)    # maetsubo front knot accent
        c.set(gx + 3, gy + 2, rd5)
        c.set(gx + 2, gy + 3, rd4)
        c.set(gx + 3, gy + 3, rd3)
        c.set(gx + 1, gy + 4, rd5)
        c.set(gx + 2, gy + 4, rd3)
        c.set(gx + 3, gy + 4, rd3)
        c.set(gx + 4, gy + 4, rd2)
        c.set(gx + 1, gy + 5, rd4)
        c.set(gx + 4, gy + 5, rd2)
        c.set(gx + 1, gy + 6, rd2)
        c.set(gx + 4, gy + 6, rd1)
        c.hline(gx + 2, gx + 3, gy + 6, cd3)

    def draw_straw_zori(zx: int, zy: int) -> None:
        # Rounded oval woven-straw sandal: width 6px (zx..zx+5), length 11px (zy..zy+10)
        c.rect(zx + 1, zy + 2, zx + 6, zy + 11, sh)
        c.set(zx + 6, zy + 2, (0, 0, 0, 0))
        c.set(zx + 6, zy + 11, (0, 0, 0, 0))

        # Rounded oval straw sole outline (cut 4 corners cleanly!)
        c.rect(zx, zy + 1, zx + 5, zy + 9, st0)
        c.hline(zx + 1, zx + 4, zy, st0)
        c.hline(zx + 1, zx + 4, zy + 10, wd0)

        # Finely braided golden rush-straw footbed (zx+1..zx+4, zy+1..zy+9)
        for yy in range(zy + 1, zy + 10):
            for xx in range(zx + 1, zx + 5):
                tone = st5 if (xx + yy) % 2 == 0 else st4
                if xx == zx + 4:
                    tone = st3
                c.set(xx, yy, tone)
        # Low flat straw sole front bevel
        c.hline(zx + 1, zx + 4, zy + 9, st2)

        # Indigo-navy cloth V-straps with tiny crimson front knot (contrasts cleanly with red geta!)
        c.set(zx + 2, zy + 2, rd4)
        c.set(zx + 3, zy + 2, nv4)
        c.set(zx + 1, zy + 4, nv4)
        c.set(zx + 2, zy + 3, nv4)
        c.set(zx + 3, zy + 3, nv3)
        c.set(zx + 4, zy + 4, nv2)
        c.set(zx + 1, zy + 5, nv3)
        c.set(zx + 4, zy + 5, nv1)
        c.hline(zx + 2, zx + 3, zy + 5, st2)

    # Left pair: Two-toothed wooden geta with crimson straps (x=2..7, x=9..14)
    draw_crimson_geta(2, 2)
    draw_crimson_geta(9, 2)

    # Right pair: Rounded woven-straw zori sandals (x=17..22, x=24..29)
    draw_straw_zori(17, 3)
    draw_straw_zori(24, 3)

    c.save("jp-j07-wooden-geta-pair")


# ---------------------------------------------------------------------------
# 9. jp-j07-incense-holder-sm (32x16, 2x1, C)
# Small ceramic senko incense burner dish with glowing incense stick, smoke & retro matchbox
# ---------------------------------------------------------------------------
def gen_incense_holder_sm() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    tl0, tl1, tl2, tl3, tl4, tl5 = P["teal"]
    md2, md3, md4, md5 = P["midori"][2:6]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    w5, w6 = P["white"][5], P["white"][6]
    cr4, cr5, cr6 = P["cream"][4:7]
    cd3, cd4, cd5 = P["cedar"][3:6]
    rd1, rd2, rd3, rd4 = P["red"][1:5]
    nv1, nv2, nv3 = P["navy"][1:4]
    y3, y4, y5 = P["yellow"][3:6]

    # Contact shadows (ceramic incense dish + retro matchbox)
    c.ellipse(10.0, 12.6, 7.6, 2.3, sh)
    c.rect(20, 8, 30, 14, sh)

    # --- Glazed Celadon-Teal Ceramic Senko Incense Dish (left: x=2..17, y=7..13) ---
    c.ellipse(9.8, 10.8, 7.4, 2.8, tl0)
    c.ellipse(9.8, 10.4, 6.8, 2.3, tl3)
    # Glossy celadon rim highlights
    c.hline(5, 13, 8, tl5)
    c.set(4, 9, tl5)
    c.hline(5, 14, 12, tl1)
    # Soft bed of white incense ash inside dish (x=5..14, y=9..11)
    c.ellipse(9.8, 10.3, 4.8, 1.3, cw4)
    c.hline(7, 12, 10, cw5)

    # Tiny brass lotus-bead incense stand on left of ash bed (x=6..7, y=9..10)
    c.rect(6, 9, 7, 10, y3)
    c.set(6, 9, y5)

    # Slender green senko incense stick angled up-right with glowing ember tip! (x=7..14, y=5..9)
    c.set(8, 9, md3)
    c.set(9, 8, md4)
    c.set(10, 8, md3)
    c.set(11, 7, md4)
    c.set(12, 6, md5)
    c.set(13, 6, P["red"][3])
    c.set(14, 5, P["orange"][4])  # glowing orange-gold ember tip!
    c.set(14, 4, y5)

    # Delicate curling wisp of fragrant smoke rising above ember (x=13..16, y=1..4)
    c.set(15, 4, cw4)
    c.set(15, 3, w6)
    c.set(14, 2, w5)
    c.set(15, 1, cw3)

    # --- Retro Showa Japanese Paper Matchbox (right: x=19..29, y=6..13) ---
    # Slightly open inner drawer sticking out 2px on left (x=19..21, y=8..12)
    c.rect(19, 8, 21, 12, P["wood"][1])
    c.rect(19, 8, 20, 11, cd5)
    # Tiny red-tipped wooden matchsticks peeking inside open drawer!
    c.set(19, 9, rd4)
    c.set(20, 9, cr6)
    c.set(19, 10, rd3)
    c.set(20, 10, cr5)

    # Outer matchbox sleeve (x=21..29, y=6..13)
    c.rect(21, 6, 29, 13, nv1)
    # Retro cream-bordered Showa label on top face (x=21..28, y=6..10)
    c.rect(21, 6, 28, 10, cr6)
    c.box(21, 6, 28, 10, rd3)
    c.hline(21, 28, 6, rd4)
    # Classic retro crimson emblem / swallow graphic in label center
    c.set(24, 8, rd3)
    c.set(25, 8, rd4)
    c.set(26, 8, y4)
    c.set(23, 8, nv3)
    # Dark brown phosphor striker strip along front side wall of matchbox (y=11..12)
    c.hline(21, 28, 11, P["brick"][2])
    c.hline(21, 28, 12, P["brick"][1])
    c.set(23, 11, cd4)  # subtle striker grit speckle
    c.set(26, 11, cd4)

    # One loose wooden matchstick resting diagonally in front gap (x=17..20, y=13..14)
    c.set(17, 14, rd4)
    c.hline(18, 20, 14, cr5)

    c.save("jp-j07-incense-holder-sm")


# ---------------------------------------------------------------------------
# 10. jp-j07-watering-can-trw (32x16, 2x1, C)
# Classic green Japanese long-spout garden watering can, black iron bonsai shears & clay sprout pot
# ---------------------------------------------------------------------------
def gen_watering_can_trw() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    gr0, gr1, gr2, gr3, gr4, gr5 = P["green"]
    fl1, fl2, fl3, fl4, fl5, fl6 = P["foliage"][1:7]
    gl3, gl4, gl5 = P["glass"][3:6]
    y2, y3, y4, y5 = P["yellow"][2:6]
    kr0, kr1, kr2, kr3, kr4 = P["kuro"][0:5]
    st3, st4, st5, st6 = P["steel"][3:7]
    br1, br2, br3, br4, br5, br6 = P["brick"][1:7]
    sl0, sl1, sl2 = P["soil"][0:3]

    # Contact shadows (watering can + bonsai shears + sprout clay pot)
    c.ellipse(11.5, 13.0, 4.8, 2.0, sh)
    c.ellipse(20.0, 12.8, 3.6, 1.8, sh)
    c.ellipse(27.2, 13.2, 3.4, 1.8, sh)

    # --- Classic Green Long-Spout Japanese Watering Can (Jouro, left: x=1..16, y=3..13) ---
    # Top/rear arched carrying handle with clear open finger gap (x=9..16, y=3..11)
    c.hline(10, 13, 3, gr5)
    c.set(9, 4, gr4)
    c.set(14, 4, gr4)
    c.set(15, 6, gr4)
    c.vline(16, 7, 10, gr3)
    c.set(15, 11, gr2)

    # Cylindrical green metal body (x=8..14, y=5..13)
    c.rect(8, 5, 14, 13, gr0)
    c.rect(9, 6, 13, 12, gr3)
    c.vline(9, 6, 12, gr4)
    c.vline(13, 6, 12, gr2)
    c.hline(9, 13, 12, gr2)
    # Top oval opening (half-covered hood + cool water interior glint)
    c.hline(9, 13, 5, gr5)
    c.set(10, 6, gl4)
    c.set(11, 6, gl5)
    c.set(12, 6, gr4)

    # Iconic long slender diagonal spout extending left-up (x=3..8, y=6..11) + cross brace
    c.set(8, 10, gr3)
    c.set(7, 9, gr4)
    c.set(7, 10, gr2)
    c.set(6, 8, gr4)
    c.set(6, 9, gr2)
    c.set(5, 7, gr4)
    c.set(5, 8, gr3)
    c.set(4, 7, gr5)
    c.hline(6, 8, 6, gr2)  # slender horizontal spout stay bar
    # Brass oval shower rose nozzle (hasukuchi) at spout tip (x=1..3, y=5..7)
    c.rect(1, 5, 3, 7, y2)
    c.set(1, 5, y5)
    c.set(2, 5, y4)
    c.set(1, 6, y5)
    c.set(2, 6, y3)

    # --- Black Cast-Iron Butterfly Bonsai Shears (Warabite, center: x=17..23, y=5..13) ---
    # Sharp gleaming steel shear blades meeting at pivot (x=19..21, y=5..8)
    c.set(19, 5, st6)
    c.set(21, 5, st5)
    c.set(19, 6, st6)
    c.set(21, 6, st4)
    c.set(19, 7, st5)
    c.set(20, 7, st4)
    c.set(21, 7, st3)
    c.set(20, 8, y4)  # tiny brass pivot rivet!
    # Iconic wide black-iron twin butterfly handle loops (x=17..23, y=9..12)
    # Left handle loop (x=17..19, y=9..12)
    c.box(17, 9, 19, 12, kr3)
    c.set(17, 9, kr4)
    c.set(18, 10, (0, 0, 0, 0))  # open finger loop hole!
    c.set(18, 11, (0, 0, 0, 0))
    # Right handle loop (x=21..23, y=9..12)
    c.box(21, 9, 23, 12, kr2)
    c.set(21, 9, kr3)
    c.set(22, 10, (0, 0, 0, 0))  # open finger loop hole!
    c.set(22, 11, (0, 0, 0, 0))
    c.set(20, 9, kr3)

    # --- Tiny Terracotta Clay Flowerpot with Fresh Green Sprout (right: x=24..30, y=3..13) ---
    # Tapered unglazed terracotta pot body (x=25..29, y=8..13) + wider rim (x=24..30, y=7..8)
    c.rect(25, 9, 29, 13, br1)
    c.rect(25, 9, 28, 12, br4)
    c.vline(25, 9, 12, br5)
    c.vline(28, 9, 12, br3)
    # Terracotta pot rim & rich dark garden soil
    c.rect(24, 7, 30, 8, br2)
    c.hline(24, 29, 7, br6)
    c.hline(25, 29, 8, br4)
    c.hline(25, 29, 7, sl1)
    c.set(27, 7, sl0)
    c.set(24, 7, br6)
    c.set(30, 7, br3)

    # Crisp twin-leaf green garden seedling sprouting happily from soil (x=25..29, y=3..6)
    c.vline(27, 5, 6, fl4)
    # Left leaf (x=25..26, y=4..5)
    c.set(25, 4, fl6)
    c.set(26, 4, fl5)
    c.set(26, 5, fl4)
    # Right leaf (x=28..29, y=3..4)
    c.set(28, 3, fl6)
    c.set(29, 3, fl5)
    c.set(28, 4, fl4)

    c.save("jp-j07-watering-can-trw")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j07-katori-buta-pig", 2, 1, "C"),
    ("jp-j07-mikan-basket-sm", 2, 1, "C"),
    ("jp-j07-uchiwa-tea-set", 2, 1, "C"),
    ("jp-j07-calico-cat-nap", 2, 1, "C"),
    ("jp-j07-origami-cranes-tr", 2, 1, "C"),
    ("jp-j07-ramune-watermelon", 2, 1, "C"),
    ("jp-j07-bamboo-earpick-bx", 2, 1, "C"),
    ("jp-j07-wooden-geta-pair", 2, 1, "C"),
    ("jp-j07-incense-holder-sm", 2, 1, "C"),
    ("jp-j07-watering-can-trw", 2, 1, "C"),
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
        "J07 Tatami, Kominka & Garden - Final Batch j07_b10 (4x Nearest-Neighbor QA + 1x Thumbnails | fable-city.json)",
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

        short_label = name.replace("jp-j07-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_katori_buta_pig()
    gen_mikan_basket_sm()
    gen_uchiwa_tea_set()
    gen_calico_cat_nap()
    gen_origami_cranes_tr()
    gen_ramune_watermelon()
    gen_bamboo_earpick_bx()
    gen_wooden_geta_pair()
    gen_incense_holder_sm()
    gen_watering_can_trw()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
