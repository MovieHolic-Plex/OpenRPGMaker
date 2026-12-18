#!/usr/bin/env python3
"""
J09 Japanese School Clubs, Swimming Pool, Sports Ground & Cultural Festival
(j09_school_clubs_pool_fest) — Final Batch j09_b10
부활동·수영장·문화제 스토리 마이크로소품 10종 (1-Pass Pure Carbon Medium Authoring)

Strict Rules:
- 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha {0, 255} only (av=0)
- Zero pure black #000000 (0px)
- Zero baked-in people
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

    def line(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, color)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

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
# 1. jp-j09-baseball-glove-bat (32x16, 2x1, C)
# Brown leather baseball catcher mitt, wooden/alloy bat and white red-stitched baseball.
# ---------------------------------------------------------------------------
def gen_baseball_glove_bat() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    dw1, dw2, dw3, dw4 = P["darkwood"][1:5]
    fw2, fw3, fw4, fw5 = P["floorwood"][2:6]
    cd4, cd5, cd6 = P["cedar"][4:7]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    st3, st4, st5, st6 = P["steel"][3:7]
    rd3, rd4 = P["red"][3], P["red"][4]

    # Contact shadows (leather catcher mitt + diagonal bat + white baseball)
    c.ellipse(7.2, 12.2, 5.4, 2.2, sh)
    c.line(14, 13, 29, 6, sh)
    c.line(15, 13, 29, 7, sh)
    c.ellipse(25.2, 12.6, 3.3, 1.6, sh)

    # --- Left: Plump Oiled Tan-Chestnut Leather Catcher's Mitt (x=2..12, y=3..13) ---
    # Thick padded rounded mitt silhouette
    c.ellipse(7.0, 8.0, 5.0, 4.8, dw1)
    c.ellipse(6.8, 7.8, 4.2, 4.0, fw3)
    # Upper-left padded finger/perimeter roll lit from top-left
    c.hline(5, 9, 3, dw2)
    c.hline(4, 9, 4, fw4)
    c.set(5, 4, fw5)
    c.set(6, 4, cd6)  # glossy saddle-leather specular highlight
    c.vline(3, 5, 9, fw4)
    c.set(3, 6, fw5)
    # Padded thumb lobe on right side of mitt (x=10..12, y=6..11)
    c.rect(10, 6, 11, 10, fw3)
    c.set(10, 6, fw4)
    c.vline(11, 7, 10, dw4)
    # Cross-laced H-webbing pocket at top-right notch (x=8..10, y=4..6)
    c.set(9, 4, cd5)
    c.set(10, 5, cr6)
    c.set(9, 5, dw2)
    c.set(8, 5, cr5)
    # Deep darkened catch pocket hollow in center (x=5..8, y=6..9)
    c.rect(5, 6, 8, 9, dw2)
    c.rect(6, 7, 8, 8, dw1)
    c.set(5, 6, dw3)
    # Cream rawhide perimeter lacing dots around catcher mitt cushion!
    for lx, ly in [(4, 5), (4, 8), (5, 11), (7, 11), (9, 11)]:
        c.set(lx, ly, cr6)
    # Lower padded heel & wrist opening cuff (x=4..9, y=10..12)
    c.hline(5, 9, 10, fw4)
    c.hline(5, 9, 12, dw2)

    # --- Center-Right: Diagonal Silver-Alloy & Grip-Taped Baseball Bat (x=13..29, y=2..13) ---
    # Flared pommel knob at bottom-left (x=13..14, y=11..13)
    c.set(13, 12, st5)
    c.set(13, 13, st3)
    c.set(14, 13, st4)
    # Black rubber grip-taped handle rising diagonally (x=14..18, y=9..12)
    c.line(14, 12, 18, 9, kr2)
    c.line(15, 12, 18, 10, kr1)
    c.set(16, 10, kr3)
    c.set(18, 9, kr3)
    # Tapered golden-silver alloy transition & thick polished barrel (x=19..29, y=2..9)
    # Thick 3-4px cylindrical alloy barrel at top-right (x=21..29, y=2..8)
    c.line(19, 8, 27, 2, st6)   # gleaming top-left alloy specular ridge
    c.line(19, 9, 28, 2, w6)    # crisp chrome highlight core
    c.line(20, 9, 29, 3, st5)   # mid metallic body
    c.line(20, 10, 29, 4, st4)  # lower cylinder shading
    c.line(21, 10, 29, 5, st3)  # dark bottom edge of barrel
    # Rounded cupped end-cap of bat at top-right (x=28..29, y=2..4)
    c.set(28, 2, st5)
    c.set(29, 2, st4)
    c.set(29, 3, kr2)
    # Red pro-league brand band ring around sweet spot of barrel (x=23..25, y=4..6)
    c.set(23, 5, rd4)
    c.set(24, 6, rd3)

    # --- Lower-Right: Crisp White Red-Stitched Hardball Baseball (x=22..27, y=8..13) ---
    c.rect(23, 8, 26, 13, cw2)
    c.rect(22, 9, 27, 12, cw2)
    # Bright spherical white horsehide core
    c.rect(23, 9, 26, 12, w5)
    c.hline(23, 25, 8, w6)
    c.vline(22, 9, 11, w6)
    c.set(23, 9, w6)
    c.set(24, 9, w6)
    c.vline(27, 10, 12, cw3)
    c.hline(24, 26, 13, cw3)
    # Iconic twin curved red baseball seams!
    c.set(23, 10, rd4)
    c.set(23, 11, rd3)
    c.set(25, 9, rd4)
    c.set(26, 10, rd4)
    c.set(26, 11, rd3)

    c.save("jp-j09-baseball-glove-bat")


# ---------------------------------------------------------------------------
# 2. jp-j09-soccer-volley-ball (32x16, 2x1, C)
# Cluster of classic black-white soccer ball, blue-yellow volleyball and orange basketball.
# ---------------------------------------------------------------------------
def gen_soccer_volley_ball() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    w4, w5, w6 = P["white"][4:7]
    cw1, cw2, cw3, cw4 = P["coolwhite"][1:5]
    y2, y3, y4, y5 = P["yellow"][2:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    o1, o2, o3, o4, o5 = P["orange"][1:6]
    br1, br2 = P["brick"][1], P["brick"][2]

    # Contact shadows for staggered 3-ball trio
    c.ellipse(15.5, 11.4, 4.8, 1.8, sh)
    c.ellipse(7.0, 13.0, 4.8, 1.8, sh)
    c.ellipse(24.5, 13.0, 4.8, 1.8, sh)

    # --- 1. Center-Back: Classic Japanese School Blue-and-Yellow Mikasa Volleyball (x=11..19, y=2..10) ---
    # 9x9 round sphere centered at (15, 6)
    c.rect(13, 2, 17, 10, bl1)
    c.rect(12, 3, 18, 9, bl2)
    c.rect(11, 4, 19, 8, bl2)
    # Yellow curved upper-left & lower-right panels
    c.hline(13, 16, 2, y5)
    c.rect(12, 3, 15, 5, y4)
    c.set(13, 3, w6)   # bright specular highlight
    c.set(14, 3, y5)
    c.set(12, 4, y5)
    # Sweeping cobalt-blue center swirl panel across ball
    c.hline(11, 14, 6, bl4)
    c.hline(12, 15, 7, bl3)
    c.rect(15, 4, 18, 6, bl4)
    c.set(16, 4, bl5)
    c.vline(18, 5, 7, bl2)
    c.vline(19, 5, 7, bl1)
    # Lower yellow curved panel with spherical bottom shading
    c.rect(14, 7, 17, 9, y3)
    c.set(15, 7, y4)
    c.set(16, 8, y4)
    c.hline(13, 17, 10, y2)

    # --- 2. Front-Left: Classic Black-and-White Pentagon Soccer Ball (x=2..11, y=4..13) ---
    # 10x10 crisp sphere (x=2..11, y=4..13)
    c.rect(4, 4, 9, 13, cw1)
    c.rect(3, 5, 10, 12, cw2)
    c.rect(2, 6, 11, 11, cw2)
    # White hexagon panels lit from top-left
    c.rect(4, 5, 9, 11, w5)
    c.rect(3, 6, 10, 10, w5)
    c.hline(4, 8, 4, w6)
    c.rect(3, 5, 7, 8, w6)
    # Shading on lower-right curve of white ball
    c.vline(10, 7, 11, cw3)
    c.vline(11, 7, 10, cw2)
    c.hline(4, 9, 12, cw3)
    c.hline(5, 8, 13, cw1)
    # Iconic dark charcoal-black pentagon patches!
    # Center-left main pentagon (x=5..6, y=7..8)
    c.rect(5, 7, 6, 8, kr1)
    c.set(5, 7, kr2)
    # Top-right pentagon patch (x=8..9, y=5..6)
    c.set(8, 5, kr2)
    c.set(9, 6, kr1)
    # Bottom-left pentagon edge (x=3, y=10..11)
    c.set(3, 10, kr2)
    c.set(4, 11, kr1)
    # Bottom-right pentagon patch (x=8..9, y=10..11)
    c.set(9, 10, kr1)
    c.set(8, 11, kr1)
    # Subtle grey seam lines linking pentagons
    c.set(7, 6, cw3)
    c.set(7, 9, cw3)
    c.set(4, 9, cw3)

    # --- 3. Front-Right: Vibrant Textured Orange Basketball with Black Seam Ribs (x=20..29, y=4..13) ---
    # 10x10 round sphere (x=20..29, y=4..13)
    c.rect(22, 4, 27, 13, o1)
    c.rect(21, 5, 28, 12, o2)
    c.rect(20, 6, 29, 11, o2)
    # Rich orange pebbled leather body
    c.rect(22, 5, 27, 11, o3)
    c.rect(21, 6, 28, 10, o3)
    # Top-left bright orange highlight zone
    c.hline(22, 26, 4, o4)
    c.rect(21, 5, 25, 8, o4)
    c.rect(22, 5, 23, 6, o5)
    c.set(22, 5, y5)  # warm specular leather glint
    # Lower-right deep orange-brown shadow curve
    c.vline(28, 7, 11, o2)
    c.vline(29, 7, 10, o1)
    c.hline(22, 27, 12, o2)
    # Classic dark curved basketball channel seams (horizontal equator + vertical meridian + side curve)!
    c.hline(21, 28, 8, br1)      # horizontal equator rib
    c.set(22, 8, br2)
    c.vline(25, 5, 12, br1)      # central vertical rib
    c.set(23, 5, br2)            # left curved rib hint
    c.set(22, 6, br2)
    c.set(22, 10, br1)
    c.set(23, 11, br1)

    c.save("jp-j09-soccer-volley-ball")


# ---------------------------------------------------------------------------
# 3. jp-j09-tennis-racket-can (32x16, 2x1, C)
# Two crossed club tennis rackets beside a clear tube of bright yellow-green tennis balls.
# ---------------------------------------------------------------------------
def gen_tennis_racket_can() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3 = P["kuro"][1:4]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    bl2, bl3, bl4, bl5 = P["blue"][2:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    st4, st5, st6 = P["steel"][4:7]
    fl4, fl5, fl6 = P["foliage"][4:7]
    y4, y5 = P["yellow"][4], P["yellow"][5]

    # Contact shadows (crossed rackets + upright clear ball tube + loose ball)
    c.ellipse(11.0, 11.2, 8.2, 2.5, sh)
    c.rect(22, 11, 27, 14, sh)
    c.ellipse(28.8, 12.8, 2.2, 1.2, sh)

    # --- 1. Bottom Racket: Cobalt-Blue Club Racket (head top-right x=10..19, y=2..9; handle bottom-left x=2..7, y=10..13) ---
    # White grip-taped handle pointing bottom-left (x=2..7, y=10..13)
    c.line(2, 13, 6, 10, w6)
    c.line(3, 13, 7, 10, cw3)
    c.set(2, 12, bl4)  # blue butt-cap
    # Blue Y-throat arms connecting handle to oval head (x=7..10, y=7..10)
    c.line(7, 9, 10, 6, bl4)
    c.line(8, 10, 11, 9, bl3)
    # Oval string bed interior (x=11..18, y=3..8) — crisp criss-cross catgut mesh!
    for y in range(3, 9):
        for x in range(11, 19):
            c.set(x, y, w5 if (x + y) % 2 == 0 else cw3)
    # Cobalt-blue oval racket frame rim around (x=10..19, y=2..9)
    c.hline(12, 17, 2, bl5)
    c.hline(12, 17, 9, bl2)
    c.vline(10, 4, 7, bl4)
    c.vline(19, 4, 7, bl2)
    c.set(11, 3, bl5)
    c.set(18, 3, bl4)
    c.set(11, 8, bl3)
    c.set(18, 8, bl2)

    # --- 2. Top Crossed Racket: Crimson-Red & White Club Racket (head top-left x=3..12, y=2..9; handle bottom-right x=14..19, y=10..13) ---
    # Black-taped grip handle pointing bottom-right (x=14..19, y=10..13)
    c.line(14, 10, 18, 13, kr3)
    c.line(15, 10, 19, 13, kr1)
    c.set(19, 12, rd4)  # red butt-cap
    # Red Y-throat arms connecting to oval head (x=11..14, y=7..10)
    c.line(11, 9, 14, 10, rd3)
    c.line(12, 6, 14, 9, rd4)
    # Oval string bed interior (x=4..11, y=3..8) with crisp string mesh + red stencil hint
    for y in range(3, 9):
        for x in range(4, 12):
            c.set(x, y, w6 if (x + y) % 2 == 0 else cw2)
    c.set(7, 5, rd4)
    c.set(8, 6, rd4)
    # Crimson-red & white oval frame rim around (x=3..12, y=2..9)
    c.hline(5, 10, 2, rd5)
    c.set(6, 2, w6)  # white top bumper guard accent
    c.set(7, 2, w6)
    c.hline(5, 10, 9, rd2)
    c.vline(3, 4, 7, rd5)
    c.vline(12, 4, 7, rd3)
    c.set(4, 3, rd5)
    c.set(11, 3, rd4)
    c.set(4, 8, rd3)
    c.set(11, 8, rd2)

    # --- 3. Right: Upright Clear Pressurized Tube Can of 3 Optic Yellow-Green Tennis Balls (x=22..26, y=2..13) ---
    # Blue plastic lid & silver metal rim at top (x=22..26, y=2..3)
    c.hline(23, 25, 2, bl5)
    c.hline(22, 26, 3, st6)
    c.set(26, 3, st4)
    # Clear transparent cylinder wall (x=22..26, y=4..13)
    c.rect(22, 4, 26, 13, gl3)
    # Three stacked bright yellow-green tennis balls visible inside clear tube! (y=4..6, y=7..9, y=10..12)
    for by in (4, 7, 10):
        c.rect(23, by, 25, by + 2, fl6)
        c.set(23, by, y5)       # bright optic-yellow highlight
        c.set(24, by + 1, w6)   # white curved felt seam on ball!
        c.set(25, by + 2, fl4)  # spherical bottom-right shade
    # Clear plastic cylinder vertical specular reflection bar & bottom metal base rim
    c.vline(22, 4, 12, gl6)
    c.vline(26, 4, 12, gl4)
    c.hline(22, 26, 13, st5)

    # One loose optic yellow-green tennis ball resting beside the tube! (x=27..30, y=9..12)
    c.rect(28, 9, 29, 12, fl5)
    c.rect(27, 10, 30, 11, fl5)
    c.set(28, 9, y5)
    c.set(27, 10, fl6)
    c.set(28, 10, w6)   # crisp white curved tennis seam
    c.set(29, 11, fl6)
    c.set(30, 11, fl4)

    c.save("jp-j09-tennis-racket-can")


# ---------------------------------------------------------------------------
# 4. jp-j09-paint-palette-brs (32x16, 2x1, C)
# Colorful wooden artist palette dabbed with primary paints, jam-jar of brushes and spiral sketchbook.
# ---------------------------------------------------------------------------
def gen_paint_palette_brs() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    dw1, dw2, dw3 = P["darkwood"][1:4]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2:7]
    fw3, fw4 = P["floorwood"][3], P["floorwood"][4]
    rd4, rd5 = P["red"][4], P["red"][5]
    y4, y5 = P["yellow"][4], P["yellow"][5]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    gr4, gr5 = P["green"][4], P["green"][5]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    gl3, gl4, gl5, gl6 = P["glass"][3:7]
    st4, st5, st6 = P["steel"][4:7]
    md2, md4 = P["midori"][2], P["midori"][4]
    o4 = P["orange"][4]

    # Contact shadows (wooden artist palette + brush jam-jar + spiral sketchbook)
    c.ellipse(6.8, 11.4, 5.5, 2.8, sh)
    c.ellipse(16.2, 12.6, 3.2, 1.6, sh)
    c.rect(21, 5, 30, 14, sh)

    # --- Left: Oiled Wooden Kidney-Shaped Artist Palette with Primary Paint Dabs (x=1..12, y=4..13) ---
    # 3/4 oval wooden board with kidney notch & 1px dark wood thickness rim below
    c.ellipse(6.5, 9.2, 5.4, 3.6, dw2)
    c.ellipse(6.5, 8.5, 5.4, 3.5, cd5)
    c.ellipse(6.2, 8.2, 4.4, 2.7, cd6)
    # Kidney indentation notch on lower-right edge (x=9..10, y=11..12) + dark thumb hole at (9, 9)
    c.set(10, 12, sh)
    c.rect(9, 9, 10, 10, sh)     # crisp dark thumb-hole cutout!
    c.set(9, 8, cd4)
    # 5 Vivid Primary Paint Dabs arranged cleanly along top/left curve of palette!
    # 1) Crimson Red dab (x=2..3, y=8..9)
    c.set(2, 8, rd5)
    c.set(3, 8, rd4)
    c.set(2, 9, rd4)
    # 2) Sunny Yellow dab (x=3..4, y=6..7)
    c.set(3, 6, w6)
    c.set(4, 6, y5)
    c.set(4, 7, y4)
    # 3) Emerald Green dab (x=6..7, y=5..6)
    c.set(6, 5, gr5)
    c.set(7, 5, gr4)
    # 4) Cobalt Blue dab (x=8..9, y=6..7)
    c.set(8, 6, bl5)
    c.set(9, 6, bl4)
    # 5) Titanium White dab near bottom-left (x=4..5, y=10)
    c.set(4, 10, w6)
    c.set(5, 10, cw4)

    # --- Center: Clear Glass Jam-Jar Filled with Rinse Water & 3 Paintbrushes (x=13..19, y=1..13) ---
    # 3 Wooden-Handle Paintbrushes sticking up out of jar mouth (y=1..6)!
    # Left brush: blue-tipped bristle (x=14, y=2..6)
    c.set(14, 2, bl5)
    c.set(14, 3, st6)  # silver ferrule
    c.vline(14, 4, 6, fw4)
    # Middle tall brush: crimson-red bristle tip (x=16, y=1..6)
    c.set(16, 1, rd5)
    c.set(16, 2, rd4)
    c.set(16, 3, st6)
    c.vline(16, 4, 6, cd5)
    # Right angled brush: golden-yellow bristle tip (x=18, y=2..6)
    c.set(18, 2, y5)
    c.set(18, 3, st5)
    c.vline(18, 4, 6, dw3)

    # Glass jam-jar rim & threaded collar (x=14..18, y=6..7)
    c.hline(14, 18, 6, gl6)
    c.hline(13, 19, 7, gl4)
    c.set(14, 7, w6)
    # Cylindrical glass jar body filled with tinted pastel-aqua rinse water (x=13..19, y=8..13)
    c.rect(13, 8, 19, 12, gl3)
    c.rect(14, 8, 18, 12, gl5)
    # Submerged wooden brush stems visible faintly through water + bright glass specular highlight
    c.vline(15, 9, 11, gl4)
    c.vline(17, 9, 11, gl4)
    c.vline(14, 8, 12, gl6)
    c.set(14, 9, w6)
    c.hline(14, 18, 13, gl4)

    # --- Right: Top-Spiral Art Club Sketchbook with Colorful Landscape Study (x=21..30, y=2..13) ---
    # Dark green hardcover backing board & white stacked page edge at bottom
    c.rect(21, 3, 29, 13, md2)
    c.hline(22, 29, 12, w5)
    c.hline(22, 29, 13, cw3)
    # Top silver wire spiral binding rings (x=22..28, y=2..3)
    for sx in range(22, 29):
        if sx % 2 == 0:
            c.set(sx, 2, st6)
            c.set(sx, 3, st4)
        else:
            c.set(sx, 3, cw3)
    # Crisp white open drawing paper sheet (x=21..29, y=4..11)
    c.rect(21, 4, 29, 11, w6)
    c.vline(29, 4, 11, cw4)
    # Miniature pastel/watercolor painting study on page (blue sky + golden sunflower/hills)!
    c.rect(23, 5, 27, 7, gl6)
    c.set(26, 5, y5)   # little golden sun / flower bloom
    c.set(25, 6, o4)
    c.hline(23, 27, 8, gr5)
    c.hline(23, 26, 9, md4)
    # Tiny dark 2B sketching pencil resting along right edge (x=30, y=5..12)
    c.set(30, 5, rd4)  # pink/red eraser tip
    c.vline(30, 6, 11, kr2)
    c.set(30, 12, cd6) # sharpened wood cone tip

    c.save("jp-j09-paint-palette-brs")


# ---------------------------------------------------------------------------
# 5. jp-j09-guitar-pick-sheet (32x16, 2x1, C)
# Yellow guitar overdrive pedal, coiled patch cable, folded band score and retro demo cassette tape.
# ---------------------------------------------------------------------------
def gen_guitar_pick_sheet() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2, kr3, kr4 = P["kuro"][1:5]
    y2, y3, y4, y5 = P["yellow"][2:6]
    o3, o4 = P["orange"][3], P["orange"][4]
    rd4, rd5 = P["red"][4], P["red"][5]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    st4, st5, st6 = P["steel"][4:7]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    cr5, cr6 = P["cream"][5], P["cream"][6]
    bl4 = P["blue"][4]

    # Contact shadows (yellow overdrive pedal + folded band score + retro demo cassette)
    c.rect(3, 5, 9, 14, sh)
    c.rect(14, 4, 22, 14, sh)
    c.rect(24, 7, 31, 14, sh)

    # --- Left: Classic Yellow Guitar Overdrive Stompbox Pedal + Coiled Patch Cable & Pick (x=1..12, y=2..13) ---
    # Chrome 1/4" side input/output jacks protruding from pedal sides at y=7
    c.set(1, 7, st5)
    c.set(9, 7, st6)
    # Coiled black instrument patch cable looping from right output jack (x=9..12, y=6..12)
    c.set(10, 7, kr2)
    c.set(11, 8, kr3)
    c.set(12, 9, kr2)
    c.set(12, 10, kr1)
    c.set(11, 11, kr3)
    c.set(10, 12, kr2)
    c.set(11, 6, st6)  # second angled chrome plug resting near top of coil!

    # Cute bright sakura-pink celluloid guitar pick resting above coil at (10..11, 3..4)!
    c.set(10, 3, pk5)
    c.set(11, 3, pk4)
    c.set(10, 4, pk4)

    # Boxy 3/4 die-cast yellow overdrive pedal enclosure (x=2..8, y=3..13)
    c.rect(2, 3, 8, 13, o3)
    c.rect(2, 3, 7, 12, y4)
    c.hline(2, 7, 3, y5)
    c.vline(2, 3, 11, y5)
    # Top recessed control panel: 3 black potentiometers + glowing red CHECK LED! (y=4..6)
    c.set(5, 4, rd5)   # bright glowing red LED indicator!
    c.set(3, 5, kr1)   # LEVEL knob
    c.set(5, 6, kr1)   # TONE knob
    c.set(7, 5, kr1)   # DRIVE knob
    # Lower black rubber stomp footswitch pad (x=3..6, y=8..11) + 3/4 yellow front lip (y=12..13)
    c.rect(3, 8, 7, 11, kr1)
    c.rect(3, 8, 6, 10, kr2)
    c.hline(3, 6, 8, kr3)
    c.hline(2, 7, 12, y3)

    # --- Center: Folded High-School Light-Music Club Band TAB Score Sheet (x=13..21, y=2..13) ---
    c.rect(13, 2, 21, 13, cw2)
    # White twin-fold band score sheet with center fold crease at x=17
    c.rect(13, 2, 20, 12, w6)
    c.vline(17, 2, 12, cw3)    # vertical center fold crease
    c.hline(14, 20, 12, cw4)   # stacked page bottom edge
    # Bold song title header & 6-line guitar TAB / musical staff bars across sheet
    c.hline(14, 16, 3, bl4)
    c.hline(14, 19, 5, cw3)
    c.set(15, 5, kr1)
    c.set(18, 5, kr2)
    c.hline(14, 19, 7, cw3)
    c.set(14, 7, kr1)
    c.set(16, 7, kr1)
    c.set(19, 7, kr1)
    c.hline(14, 19, 9, cw3)
    c.set(15, 9, kr2)
    c.set(18, 9, kr1)
    # Red marker rehearsal annotation circle on lower right of score!
    c.set(18, 10, rd4)
    c.set(19, 10, rd5)

    # --- Right: Retro Club Demo Compact Cassette Tape (x=23..30, y=6..13) ---
    # Horizontal 8x7 dark charcoal plastic cassette shell (x=23..30, y=6..12) + 1px 3/4 bottom edge
    c.rect(23, 6, 30, 13, kr1)
    c.rect(23, 6, 29, 12, kr2)
    c.hline(23, 29, 6, kr4)
    # Crisp cream-white paper index label with retro orange stripe across upper shell (x=24..28, y=7..10)
    c.rect(24, 7, 28, 10, cr6)
    c.hline(24, 28, 7, o4)     # classic retro orange cassette label header stripe!
    # Twin white toothed tape-spool hubs & dark center magnetic tape window at y=9!
    c.set(25, 9, w6)           # left reel hub
    c.set(26, 9, sh)           # dark tape window center
    c.set(27, 9, w6)           # right reel hub
    # Trapezoid lower head-shield lip on cassette bottom (x=24..28, y=11..12)
    c.hline(24, 28, 11, kr3)
    c.set(25, 12, kr1)
    c.set(27, 12, kr1)

    c.save("jp-j09-guitar-pick-sheet")


# ---------------------------------------------------------------------------
# 6. jp-j09-swim-goggles-cap (32x16, 2x1, C)
# Poolside gear: blue-tinted swim goggles, white mesh swim cap and striped folded pool towel.
# ---------------------------------------------------------------------------
def gen_swim_goggles_cap() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w4, w5, w6 = P["white"][4:7]
    cw1, cw2, cw3, cw4, cw5 = P["coolwhite"][1:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    nv1, nv2, nv3 = P["navy"][1:4]
    gl4, gl5, gl6 = P["glass"][4:7]
    rd4 = P["red"][4]
    y4, y5 = P["yellow"][4], P["yellow"][5]

    # Contact shadows (swim goggles + white mesh swim cap + folded striped towel)
    c.ellipse(7.5, 6.8, 5.2, 1.8, sh)
    c.ellipse(7.5, 13.2, 5.2, 1.6, sh)
    c.rect(15, 5, 30, 14, sh)

    # --- Top-Left: Blue-Tinted Racing Swim Goggles with Silicone Strap (x=2..12, y=2..7) ---
    # Looped sky-blue/coolwhite silicone head strap arcing behind lenses (x=3..11, y=2..4)
    c.hline(4, 10, 2, cw4)
    c.set(3, 3, cw5)
    c.set(11, 3, cw3)
    c.set(2, 4, bl4)
    c.set(12, 4, bl3)
    # Left oval blue-tinted hydro lens cup (x=3..6, y=4..6)
    c.rect(3, 4, 6, 6, bl2)
    c.rect(4, 4, 5, 5, gl5)
    c.set(4, 4, w6)   # crisp wet lens specular glint!
    c.set(5, 4, gl6)
    # Flexible nose-bridge arch at x=7, y=5
    c.set(7, 5, cw5)
    # Right oval blue-tinted hydro lens cup (x=8..11, y=4..6)
    c.rect(8, 4, 11, 6, bl2)
    c.rect(9, 4, 10, 5, gl5)
    c.set(9, 4, w6)   # crisp wet lens specular glint!
    c.set(10, 4, gl6)

    # --- Bottom-Left: White Japanese School Mesh Swim Cap (x=2..12, y=8..13) ---
    # Rounded dome-shaped white mesh cap laid flat/puffed on poolside deck
    c.hline(5, 9, 8, w6)
    c.hline(4, 10, 9, w6)
    c.rect(3, 10, 11, 12, w5)
    c.vline(3, 10, 11, w6)
    c.vline(11, 10, 12, cw3)
    # Subtle Breathable Mesh Texture Dots + sewn front white name-patch with red grade mark!
    c.set(5, 9, cw3)
    c.set(7, 9, cw3)
    c.set(9, 9, cw3)
    c.set(4, 11, cw3)
    c.set(10, 11, cw2)
    # Small stitched cloth grade/name tag at front center (x=6..8, y=10..11)
    c.rect(6, 10, 8, 11, w6)
    c.set(7, 10, rd4)
    # Elastic navy-blue bottom headband trim along cap rim (x=3..11, y=12..13)
    c.hline(3, 11, 12, nv3)
    c.hline(4, 10, 13, nv1)
    c.set(4, 12, bl4)

    # --- Right: Thick Folded Striped Summer Poolside Towel (x=14..29, y=3..13) ---
    # 3/4 rectangular stacked terrycloth towel block:
    # Top face: x=14..28, y=3..10; thick U-folded front/right layers: y=11..13, x=29
    c.rect(14, 3, 29, 13, bl1)
    # Crisp horizontal resort stripes across top face (sky-blue, snow-white, sunny-yellow!)
    stripe_rows = [
        (3, bl5, bl4),
        (4, bl4, bl3),
        (5, w6, cw4),
        (6, y5, y4),
        (7, w6, cw4),
        (8, bl5, bl4),
        (9, bl4, bl3),
        (10, w6, cw4),
    ]
    for ry, c_lit, c_shd in stripe_rows:
        c.hline(14, 25, ry, c_lit)
        c.hline(26, 28, ry, c_shd)
    # Fluffy 2-layer folded towel front edge thickness (y=11..13) showing U-bend crease on right!
    c.hline(14, 28, 11, cw3)   # upper towel fold edge
    c.hline(15, 28, 12, bl2)   # dark recess crease between folded towel halves!
    c.hline(14, 28, 13, bl4)   # lower towel layer edge
    c.set(28, 11, bl4)
    c.set(29, 11, bl3)
    c.set(29, 12, bl2)

    c.save("jp-j09-swim-goggles-cap")


# ---------------------------------------------------------------------------
# 7. jp-j09-megaphone-baton (32x16, 2x1, C)
# Sports Day cheering red cone megaphone, metallic relay baton and tied white-red hachimaki headband.
# ---------------------------------------------------------------------------
def gen_megaphone_baton() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    mp0, mp1, mp2 = P["maple"][0:3]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4 = P["coolwhite"][2:5]
    st2, st3, st4, st5, st6 = P["steel"][2:7]
    bl3, bl4, bl5 = P["blue"][3:6]
    gl6 = P["glass"][6]
    y5 = P["yellow"][5]

    # Contact shadows (red cone megaphone + metallic relay baton + coiled hachimaki headband)
    c.ellipse(8.2, 11.8, 5.8, 2.3, sh)
    c.line(15, 13, 21, 5, sh)
    c.ellipse(25.5, 12.2, 4.6, 2.0, sh)

    # --- Left: Sports Day Cheering Crimson-Red Plastic Cone Megaphone (x=2..13, y=3..13) ---
    # Angled cone megaphone: narrow white mouthpiece at bottom-left (x=2..4, y=10..12)
    # flaring out solidly toward wide open oval bell at top-right (x=8..13, y=3..9)!
    # Tiny yellow cheering wrist cord loop dangling at bottom-left (x=1..2, y=12..13)
    c.set(1, 12, y5)
    c.set(2, 13, y5)
    # Filled solid conical red plastic body before mouthpiece & bell trim
    cone_rows = [
        (3, 8, 10, rd5),
        (4, 7, 10, rd4),
        (5, 6, 10, rd4),
        (6, 5, 11, rd4),
        (7, 5, 11, rd3),
        (8, 4, 12, rd3),
        (9, 3, 12, rd2),
        (10, 3, 11, rd2),
        (11, 4, 9, rd1),
    ]
    for ry, rx1, rx2, rcol in cone_rows:
        c.hline(rx1, rx2, ry, rcol)
    # Bright top-left upper cone ridge highlight
    c.line(4, 9, 8, 3, rd5)
    c.line(5, 9, 9, 4, rd4)
    # Crisp white mouthpiece ring at narrow tip (x=2..4, y=10..11)
    c.rect(2, 10, 3, 11, w6)
    c.set(4, 11, cw3)
    # Crisp white diagonal team cheering band across mid-cone!
    c.set(6, 7, w6)
    c.set(7, 8, w6)
    c.set(8, 9, cw4)
    c.set(8, 10, cw3)
    # Wide 3/4 oval open bell mouth at top-right (x=9..13, y=3..9) showing dark hollow interior!
    c.ellipse(11.0, 6.0, 2.2, 3.0, rd4)
    c.ellipse(11.3, 6.0, 1.4, 2.1, mp0)  # dark acoustic cone interior!
    c.set(9, 4, w6)                       # glossy rim highlight on bell
    c.set(9, 5, rd5)

    # --- Center: Gleaming Metallic Anodized Relay Baton (x=14..21, y=2..13) ---
    # Sleek cylindrical aluminum relay baton angled from (14,12) up-right to (20,2)
    c.line(14, 11, 19, 2, gl6)   # top-left bright metallic highlight edge
    c.line(14, 12, 20, 2, w6)    # pure specular core along cylinder
    c.line(15, 12, 21, 3, bl4)   # anodized metallic blue-silver body
    c.line(15, 13, 21, 4, bl3)   # shaded lower cylinder wall
    # Chrome silver band ring in middle of baton + dark hollow tube mouth at top-right (20, 3)
    c.set(17, 7, st6)
    c.set(18, 8, st4)
    c.set(20, 3, kr1)            # hollow aluminum baton bore!
    c.set(14, 12, st5)           # rounded bottom rim

    # --- Right: Tied White-and-Red Hinomaru Hachimaki Cheering Headband (x=21..30, y=6..13) ---
    # Coiled white cotton headband ring in 3/4 oval (x=21..29, y=6..11)
    c.ellipse(25.0, 8.8, 3.8, 2.5, cw3)
    c.ellipse(25.0, 8.3, 3.6, 2.2, w6)
    # Open dark center space inside headband loop (x=23..26, y=7..8)
    c.hline(23, 26, 7, cw2)      # inner back cloth wall of headband ring
    c.hline(23, 26, 8, sh)       # floor visible through center of ring
    # Crisp white front band (x=22..28, y=9..10) with bold crimson Hinomaru cheering sun at center!
    c.rect(22, 9, 27, 10, w6)
    c.set(28, 9, cw4)
    c.hline(22, 27, 11, cw3)
    c.rect(24, 9, 25, 10, rd4)   # bold red Hinomaru emblem on front of hachimaki!
    c.set(24, 9, rd5)
    # Tied cloth knot & two fluttering white-and-red-tipped headband tails on right (x=28..30, y=9..13)
    c.rect(28, 10, 29, 11, w5)
    c.set(30, 9, w6)             # upper fluttering tail
    c.set(30, 10, rd4)           # red cheering accent tip on tail
    c.set(29, 12, w6)            # lower fluttering tail
    c.set(30, 13, cw4)

    c.save("jp-j09-megaphone-baton")


# ---------------------------------------------------------------------------
# 8. jp-j09-fest-flyers-tck (32x16, 2x1, C)
# Colorful Bunkasai class event flyers, perforated food ticket stubs and handmade paper garlands.
# ---------------------------------------------------------------------------
def gen_fest_flyers_tck() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    w5, w6 = P["white"][5], P["white"][6]
    cw3, cw4 = P["coolwhite"][3], P["coolwhite"][4]
    cr4, cr5, cr6 = P["cream"][4:7]
    pk3, pk4, pk5 = P["pink"][3:6]
    y3, y4, y5 = P["yellow"][3:6]
    o4, o5 = P["orange"][4], P["orange"][5]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    gr4, gr5 = P["green"][4], P["green"][5]
    rd4, rd5 = P["red"][4], P["red"][5]
    bl4, bl5 = P["blue"][4], P["blue"][5]

    # Contact shadows (fanned Bunkasai flyers + perforated ticket stubs + paper garlands/stars)
    c.rect(3, 5, 13, 14, sh)
    c.rect(15, 5, 22, 14, sh)
    c.ellipse(27.0, 11.8, 3.8, 2.2, sh)

    # --- Left: Fanned Stack of Colorful Bunkasai Class Event Flyers (x=2..12, y=2..13) ---
    # Bottom flyer: Pastel lemon-yellow class music/stage flyer peeking out on left/bottom (x=2..10, y=4..13)
    c.rect(2, 4, 10, 13, y3)
    c.rect(2, 4, 9, 12, y5)
    c.hline(3, 6, 5, bl4)
    # Top flyer: Pastel sakura-pink & cream Class Cafe / Bunkasai poster flyer (x=4..12, y=2..11)
    c.rect(4, 2, 12, 11, pk3)
    c.rect(4, 2, 11, 10, cr6)
    c.vline(4, 2, 10, w6)
    # Cute pink festival banner header across top of flyer (x=5..10, y=3..4)
    c.rect(5, 3, 10, 4, pk4)
    c.set(5, 3, pk5)
    c.set(8, 3, w6)
    # Little hand-drawn crepe/parfait & star graphic in middle of flyer + text lines!
    c.set(6, 6, rd4)
    c.set(7, 6, y5)
    c.set(6, 7, o4)
    c.hline(8, 10, 6, bl4)
    c.hline(5, 10, 8, pk4)
    c.hline(5, 9, 9, cw4)

    # --- Center: Perforated Bunkasai Food Stall Ticket Booklet & Detached Stub (x=14..21, y=3..13) ---
    # Vertical strip of 3 perforated yakisoba/crepe meal coupons bound at top (x=14..20, y=3..13)
    c.rect(14, 3, 20, 13, cr4)
    c.rect(14, 3, 19, 12, cr6)
    # Bright orange-red ticket booklet binding stapled header at top (y=3..4)
    c.rect(14, 3, 19, 4, o4)
    c.hline(14, 18, 3, o5)
    c.set(16, 3, st_col := P["steel"][6])  # tiny silver staple glint!
    # Coupon 1 (y=5..6) with mint-teal stamp dot
    c.set(15, 5, tl4)
    c.hline(17, 18, 5, kr2)
    # Crisp dotted perforation line 1 at y=7!
    for px_x in range(14, 20):
        c.set(px_x, 7, cr4 if px_x % 2 == 0 else w6)
    # Coupon 2 (y=8..9) with pink stamp dot
    c.set(15, 8, pk4)
    c.hline(17, 18, 8, kr2)
    # Crisp dotted perforation line 2 at y=10!
    for px_x in range(14, 20):
        c.set(px_x, 10, cr4 if px_x % 2 == 0 else w6)
    # Coupon 3 at bottom (y=11..12) partially torn/angled
    c.set(15, 11, rd4)
    c.hline(17, 18, 11, kr2)

    # --- Right: Handmade Colorful Paper Ring Garland & Origami Lucky Stars (x=22..30, y=2..13) ---
    # Interlocking festive paper-chain garland curving from top-left (22,3) to bottom-right (30,9)!
    # Link 1: Sky-blue loop (x=22..24, y=2..4)
    c.box(22, 2, 24, 4, gl6)
    c.set(23, 3, sh)
    # Link 2: Sakura-pink loop (x=24..26, y=3..5)
    c.box(24, 3, 26, 5, pk5)
    c.set(25, 4, sh)
    # Link 3: Sunny-yellow loop (x=26..28, y=4..6)
    c.box(26, 4, 28, 6, y5)
    c.set(27, 5, sh)
    # Link 4: Mint-green loop (x=28..30, y=6..8)
    c.box(28, 6, 30, 8, gr5)
    c.set(29, 7, sh)

    # Plump 3D Origami Lucky Paper Stars ('Hoshi') clustered below garland! (x=23..30, y=8..13)
    # Star 1: Golden-yellow 3x3 cross/star at (24..26, 9..11)
    c.hline(23, 25, 10, y5)
    c.vline(24, 9, 11, y5)
    c.set(24, 10, w6)
    c.set(25, 11, y4)
    # Star 2: Pastel-pink origami star at (27..29, 10..12)
    c.hline(27, 29, 11, pk5)
    c.vline(28, 10, 12, pk4)
    c.set(28, 11, w6)
    # Star 3: Aqua-cyan tiny star at (25..26, 12..13)
    c.set(25, 12, gl6)
    c.set(26, 12, tl5)
    c.set(25, 13, tl4)

    c.save("jp-j09-fest-flyers-tck")


# ---------------------------------------------------------------------------
# 9. jp-j09-flask-goggles-lab (32x16, 2x1, C)
# Glass beaker of glowing cyan solution, red flask, protective safety goggles and lab notebook.
# ---------------------------------------------------------------------------
def gen_flask_goggles_lab() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    gl2, gl3, gl4, gl5, gl6 = P["glass"][2:7]
    tl3, tl4, tl5 = P["teal"][3:6]
    rd2, rd3, rd4, rd5 = P["red"][2:6]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    bl3, bl4, bl5 = P["blue"][3:6]
    md2, md3, md4, md5 = P["midori"][2:6]

    # Contact shadows (cyan beaker + red conical flask + goggles & lab notebook)
    c.ellipse(5.2, 12.8, 3.4, 1.5, sh)
    c.ellipse(12.2, 12.8, 3.8, 1.5, sh)
    c.rect(18, 8, 30, 14, sh)

    # --- 1. Left: Clear Glass Beaker of Glowing Cyan Reagent Solution (x=2..8, y=3..13) ---
    # 3/4 oval top glass rim with left pouring spout lip at x=2, y=3..4
    c.hline(2, 7, 3, gl6)
    c.set(2, 3, w6)     # crisp pouring spout glint
    c.hline(3, 8, 4, gl4)
    # Upper empty glass cylinder wall (x=2..8, y=5..6)
    c.rect(2, 5, 8, 6, gl3)
    c.rect(3, 5, 7, 6, gl4)
    # Glowing cyan-aqua chemical solution filling lower two-thirds (x=2..8, y=7..12)!
    c.hline(3, 7, 7, tl5)       # bright glowing liquid meniscus top oval!
    c.set(4, 7, w6)
    c.rect(3, 8, 7, 12, tl4)
    c.vline(3, 8, 11, tl5)
    c.vline(7, 8, 12, tl3)
    # Vertical glass specular highlight & white volume graduation ticks
    c.vline(2, 4, 12, gl6)
    c.vline(8, 4, 12, gl3)
    c.set(6, 6, w6)             # 100ml tick
    c.set(6, 9, w6)             # 50ml tick
    c.hline(3, 7, 13, gl5)

    # --- 2. Center-Left: Conical Erlenmeyer Flask Filled with Ruby-Red Solution (x=9..16, y=2..13) ---
    # Narrow glass flask lip & neck at top (x=11..14, y=2..5)
    c.hline(11, 14, 2, w6)
    c.rect(11, 3, 14, 5, gl4)
    c.vline(11, 3, 5, gl6)
    c.vline(14, 3, 5, gl3)
    # Flared conical glass shoulders (y=6..8) expanding into wide flat base (x=9..16, y=9..13)
    c.hline(10, 15, 6, gl5)
    c.hline(10, 15, 7, gl4)
    # Vibrant ruby-crimson liquid filling conical belly (y=8..12) with bright pink meniscus!
    c.hline(10, 15, 8, pk5)     # glowing pink-red liquid surface meniscus!
    c.rect(9, 9, 16, 12, rd3)
    c.rect(10, 9, 14, 12, rd4)
    c.vline(10, 9, 11, rd5)
    c.set(11, 10, w6)           # crisp curved glass reflection sparkle!
    c.vline(9, 9, 12, gl6)      # outer glass wall left highlight
    c.vline(16, 9, 12, rd2)
    c.hline(10, 15, 13, gl5)

    # --- 3. Top-Right: Protective Polycarbonate Lab Safety Goggles (x=18..29, y=2..6) ---
    # Folded blue temple arms tucked behind clear wrap-around shield (x=19..28, y=2..3)
    c.hline(20, 27, 2, bl4)
    c.set(19, 3, bl5)
    c.set(28, 3, bl3)
    # Wide clear polycarbonate protective visor lens with nose notch at x=23..24 (x=18..29, y=3..6)
    c.rect(18, 3, 29, 6, gl4)
    c.hline(18, 29, 3, cw5)     # top white/grey protective brow guard rim
    c.rect(19, 4, 22, 5, gl6)   # left clear visor lens
    c.set(19, 4, w6)
    c.rect(25, 4, 28, 5, gl6)   # right clear visor lens
    c.set(25, 4, w6)
    c.vline(23, 5, 6, cw4)      # molded center nose bridge
    c.set(23, 6, sh)            # nose notch gap

    # --- 4. Bottom-Right: Science Club Grid Lab Observation Notebook (x=17..29, y=8..13) ---
    c.rect(17, 8, 29, 13, md2)
    # Mint-green cloth spine on left (x=17..18, y=8..13) + crisp white grid page (x=19..28, y=8..12)
    c.vline(17, 8, 12, md5)
    c.vline(18, 8, 12, md4)
    c.rect(19, 8, 28, 12, w6)
    c.hline(19, 28, 12, cw4)    # page block front edge
    c.vline(28, 8, 12, cw3)
    # Plotted reaction curve & data table inside lab notebook!
    c.hline(20, 26, 9, cw3)
    c.set(20, 11, bl4)
    c.set(22, 10, bl4)
    c.set(24, 10, rd4)
    c.set(26, 9, rd5)

    c.save("jp-j09-flask-goggles-lab")


# ---------------------------------------------------------------------------
# 10. jp-j09-sports-drink-twl (32x16, 2x1, C)
# Blue-white Japanese sports drink squeeze bottle, blue pleated ice-pack and folded team sweat towel.
# ---------------------------------------------------------------------------
def gen_sports_drink_twl() -> None:
    c = Canvas(32, 16)
    sh = P["kuro"][0]
    w4, w5, w6 = P["white"][4:7]
    cw2, cw3, cw4, cw5 = P["coolwhite"][2:6]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1:6]
    nv1, nv2 = P["navy"][1], P["navy"][2]
    gl4, gl5, gl6 = P["glass"][4:7]
    rd4, rd5 = P["red"][4], P["red"][5]

    # Contact shadows (squeeze bottle + pleated ice-pack bag + folded sweat towel)
    c.ellipse(5.5, 13.0, 3.5, 1.5, sh)
    c.ellipse(15.0, 12.8, 4.5, 1.8, sh)
    c.rect(22, 6, 30, 14, sh)

    # --- 1. Left: Iconic Blue-and-White Japanese Sports Drink Squeeze Bottle (x=2..8, y=1..13) ---
    # Pull-push white drinking nozzle & wide white screw-lid collar (x=3..7, y=1..4)
    c.set(5, 1, w6)
    c.hline(4, 6, 2, cw4)
    c.rect(3, 3, 7, 4, w6)
    c.vline(7, 3, 4, cw3)
    c.hline(3, 7, 4, cw4)
    # Cylindrical cobalt-blue squeeze bottle with ergonomic waist & crisp white wave graphic! (x=2..8, y=5..13)
    c.rect(2, 5, 8, 12, bl2)
    c.hline(3, 7, 13, bl1)
    # Slightly indented finger-grip waist at y=8 (`x=3..7`)
    c.set(2, 8, sh)
    c.set(8, 8, sh)
    # Left bright highlight & right cobalt shadow
    c.vline(3, 5, 12, bl5)
    c.vline(2, 5, 7, bl4)
    c.vline(2, 9, 12, bl4)
    c.vline(7, 5, 12, bl3)
    # Iconic Pocari-style crisp white wave stripe & brand band across middle (y=6..10)!
    c.hline(3, 7, 6, w6)
    c.hline(3, 6, 7, w6)
    c.set(7, 7, cw4)
    c.set(3, 9, w6)
    c.set(4, 9, gl6)
    c.set(5, 10, w6)
    c.set(6, 10, cw4)

    # --- 2. Center: Blue Pleated Fabric Cold-Compress Ice-Pack Bag ('Hyouno', x=10..19, y=4..13) ---
    # Plump round sky-blue fabric ice bag sitting low & wide (x=10..19, y=7..13)
    c.ellipse(14.5, 10.2, 4.4, 2.8, bl2)
    c.ellipse(14.3, 9.9, 3.8, 2.4, bl4)
    # Gathered radial fabric pleats converging upward toward neck + snowy snowflake motif!
    c.line(12, 11, 14, 7, bl5)
    c.line(14, 12, 14, 7, gl6)
    c.line(17, 11, 15, 7, bl3)
    c.set(12, 9, gl6)
    c.set(13, 10, w6)           # tiny white ice crystal print on fabric!
    c.set(16, 10, w6)
    # Dark blue gathered collar ring at y=6..7 + wide ribbed white plastic ice screw-cap on top (x=12..17, y=4..6)!
    c.hline(13, 16, 6, nv2)
    c.rect(12, 4, 17, 5, w6)
    c.hline(13, 16, 4, w6)
    # Vertical grip ribs on white ice-bag screw cap
    c.set(13, 5, cw3)
    c.set(15, 5, cw3)
    c.set(17, 5, cw2)

    # --- 3. Right: Neatly Folded White Cotton Team Sweat Towel with Blue/Red Stripes (x=21..29, y=4..13) ---
    # 3/4 rectangular folded sports towel stack (x=21..29, y=4..13)
    c.rect(21, 4, 29, 13, cw2)
    # Soft white terrycloth top surface (x=21..28, y=4..10)
    c.rect(21, 4, 28, 10, w6)
    c.vline(28, 4, 10, w5)
    # Subtle woven cotton terry texture dots
    c.set(23, 6, cw4)
    c.set(26, 5, cw4)
    c.set(24, 7, cw4)
    # Bold athletic team end-stripes (cobalt-blue & crimson-red) woven across lower end of towel (y=8..9)!
    c.hline(21, 28, 8, bl4)
    c.set(21, 8, bl5)
    c.hline(21, 28, 9, rd4)
    c.set(21, 9, rd5)
    # Thick 3-layer folded terrycloth front & right edges (y=11..13)
    c.hline(21, 28, 11, cw4)
    c.hline(22, 28, 12, cw2)    # recessed towel fold crease
    c.hline(21, 28, 13, w5)     # bottom folded towel layer

    c.save("jp-j09-sports-drink-twl")


ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j09-baseball-glove-bat", 2, 1, "C"),
    ("jp-j09-soccer-volley-ball", 2, 1, "C"),
    ("jp-j09-tennis-racket-can", 2, 1, "C"),
    ("jp-j09-paint-palette-brs", 2, 1, "C"),
    ("jp-j09-guitar-pick-sheet", 2, 1, "C"),
    ("jp-j09-swim-goggles-cap", 2, 1, "C"),
    ("jp-j09-megaphone-baton", 2, 1, "C"),
    ("jp-j09-fest-flyers-tck", 2, 1, "C"),
    ("jp-j09-flask-goggles-lab", 2, 1, "C"),
    ("jp-j09-sports-drink-twl", 2, 1, "C"),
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
        "J09 Japanese School Clubs, Pool, Sports Ground & Bunkasai - Final Batch j09_b10 (4x QA + 1x | fable-city.json)",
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

        short_label = name.replace("jp-j09-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_baseball_glove_bat()
    gen_soccer_volley_ball()
    gen_tennis_racket_can()
    gen_paint_palette_brs()
    gen_guitar_pick_sheet()
    gen_swim_goggles_cap()
    gen_megaphone_baton()
    gen_fest_flyers_tck()
    gen_flask_goggles_lab()
    gen_sports_drink_twl()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
