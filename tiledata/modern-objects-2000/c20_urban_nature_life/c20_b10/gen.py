#!/usr/bin/env python3
"""
Modern Objects 2000 — Grand Finale Batch #200 of 200
Category 20 (c20_urban_nature_life) · Batch c20_b10
1-Pass Blank-Slate Pixel Art Generator (fable-city.json locked, binary alpha, no #000000)
"""

from __future__ import annotations
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in {name}"
            ramp.append((r, g, b, 255))
        pal[name] = ramp
    return pal


P = load_palette()
T = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), T)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return T

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def save(self, name: str) -> Path:
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c20-fallen-leaves-p (32x16, Form-Class C)
# Poetic autumn sidewalk vignette: heaped mound of golden ginkgo and crimson
# maple leaves beside a rustic bamboo yard broom.
# ---------------------------------------------------------------------------
def make_fallen_leaves() -> Path:
    c = Canvas(32, 16)
    sh_d, sh_m = P["pavement"][1], P["pavement"][2]
    y0, y1, y2, y3, y4, y5 = P["yellow"]
    o1, o2, o3, o4, o5 = P["orange"][1], P["orange"][2], P["orange"][3], P["orange"][4], P["orange"][5]
    m0, m1, m2, m3, m4, m5 = P["maple"]
    r2, r3, r4 = P["red"][2], P["red"][3], P["red"][4]
    st0, st1, st2, st3, st4, st5 = P["straw"]
    w0, w1, w2, w3, w4 = P["wood"][0], P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4]

    # Ground contact shadow under leaf mound & broom head
    c.ellipse_fill(11.5, 12.5, 9.8, 2.6, sh_d)
    c.hline(18, 26, 14, sh_m)
    c.hline(20, 28, 13, sh_d)

    # Base dark autumn leaf bed (3/4 heaped dome silhouette)
    c.ellipse_fill(11.0, 10.5, 9.2, 4.0, m1)
    c.ellipse_fill(10.5, 9.2, 7.6, 3.6, o1)
    c.ellipse_fill(10.2, 8.0, 5.8, 2.8, m2)

    def draw_ginkgo(gx: int, gy: int, bright: bool = True) -> None:
        # Fan-shaped 3x3 / 4x3 golden ginkgo leaf with tiny notch & stem
        hi = y5 if bright else y4
        mid = y4 if bright else y3
        lo = o3 if bright else y2
        c.set(gx, gy, hi)
        c.set(gx + 2, gy, hi)
        c.hline(gx, gx + 2, gy + 1, mid)
        c.set(gx + 1, gy + 2, lo)

    def draw_maple(mx: int, my: int, bright: bool = True) -> None:
        # Star-lobed 3x3 crimson/scarlet maple leaf
        hi = r4 if bright else m4
        core = m3 if bright else m2
        c.set(mx + 1, my, hi)
        c.set(mx, my + 1, hi)
        c.set(mx + 1, my + 1, core)
        c.set(mx + 2, my + 1, m4 if bright else m3)
        c.set(mx, my + 2, core)
        c.set(mx + 2, my + 2, m2)

    # Layer overlapping leaf clusters from back/bottom to sunlit crest
    draw_maple(2, 9, False)
    draw_ginkgo(4, 10, False)
    draw_maple(7, 11, False)
    draw_ginkgo(11, 11, False)
    draw_maple(15, 10, False)
    draw_ginkgo(17, 9, False)

    # Mid-slope rich crimson & amber leaves
    draw_ginkgo(3, 7, True)
    draw_maple(6, 8, True)
    draw_ginkgo(9, 9, True)
    draw_maple(13, 8, True)
    draw_ginkgo(15, 7, True)

    # Sunlit crest of the mound (top-left light)
    draw_ginkgo(6, 5, True)
    draw_maple(9, 5, True)
    draw_ginkgo(11, 6, True)
    c.set(8, 4, y5)
    c.set(9, 4, o4)
    c.set(10, 4, m4)
    c.set(5, 6, y5)
    c.set(12, 5, o5)

    # Crisp dark leaf crevices & warm lower rim accents for 1x readability
    for px_x, px_y, col in [
        (5, 9, m1), (8, 10, m0), (12, 10, o1), (14, 11, m1),
        (3, 12, o3), (6, 13, y3), (10, 13, m3), (13, 13, o2), (16, 12, y2),
    ]:
        c.set(px_x, px_y, col)

    # Stray scattered individual leaves swept toward the mound
    # Stray golden ginkgo leaf at front-right
    c.set(24, 13, y5)
    c.set(25, 13, y4)
    c.set(25, 14, o3)
    # Stray crimson maple leaf at upper-right
    c.set(21, 5, r4)
    c.set(20, 6, m3)
    c.set(21, 6, m4)
    # Stray leaf on far left
    c.set(1, 12, y4)
    c.set(2, 13, o3)

    # Rustic bamboo yard broom leaning diagonally (handle top-right -> bristles center-right)
    # Solid layered bristle fan splayed from binding (22,7) down-left into (16..24, 8..13)
    for by in range(8, 14):
        span_l = max(16, 22 - (by - 6))
        span_r = min(23, 23 - (by - 10) // 2)
        for bx in range(span_l, span_r + 1):
            tone = st4 if (bx + by) % 3 == 0 else (st3 if (bx + by) % 2 == 0 else w3)
            c.set(bx, by, tone)
    # Crisp sunlit top broom-fan fibers & dark twig separation grooves
    c.line(21, 7, 16, 10, st5)
    c.line(22, 8, 17, 12, st4)
    c.set(18, 11, w1)
    c.set(20, 11, w1)
    c.set(21, 12, w2)
    c.set(15, 11, st4)
    c.set(16, 13, st3)
    c.set(18, 13, st2)
    c.set(20, 13, w2)
    c.set(22, 13, w1)

    # Red twine & rattan binding collar around broom neck (21..24, 6..8)
    c.rect(21, 6, 23, 8, w2)
    c.set(21, 6, r4)
    c.set(22, 7, r3)
    c.set(23, 8, r2)
    c.set(22, 6, st4)

    # Bamboo handle shaft from (23,6) up-right to (30,1)
    handle_pts = [(23, 6), (24, 5), (25, 4), (26, 4), (27, 3), (28, 2), (29, 1), (30, 1)]
    for idx, (hx, hy) in enumerate(handle_pts):
        c.set(hx, hy, st5 if idx % 3 != 1 else w2)  # bamboo node rings
        c.set(hx, hy + 1, st2 if idx % 3 != 1 else w0)
    c.set(30, 0, w1)
    c.set(30, 1, r3)  # little red hanging cord loop at tip

    return c.save("mo2k-c20-fallen-leaves-p")


# ---------------------------------------------------------------------------
# 2. mo2k-c20-snow-pile-shovel (32x16, Form-Class C)
# Adorable Korean winter sidewalk vignette: sculpted snow mound lined with
# three tiny cute white snow-ducks (눈오리) and yellow duck maker.
# ---------------------------------------------------------------------------
def make_snow_pile_ducks() -> Path:
    c = Canvas(32, 16)
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]
    wh5, wh6 = P["white"][5], P["white"][6]
    sh_d, sh_m = P["pavement"][1], P["pavement"][2]
    yl1, yl2, yl3, yl4, yl5 = P["yellow"][1], P["yellow"][2], P["yellow"][3], P["yellow"][4], P["yellow"][5]
    or2, or3, or4 = P["orange"][2], P["orange"][3], P["orange"][4]
    ink0, ink1 = P["ink"][0], P["ink"][1]

    # Ground contact shadow
    c.ellipse_fill(12.0, 13.0, 10.5, 2.2, sh_d)
    c.ellipse_fill(25.5, 13.0, 4.8, 2.0, sh_d)

    # Sculpted 3/4 winter snow mound (x=1..22, y=7..14)
    c.ellipse_fill(11.5, 11.2, 10.2, 3.3, cw1)   # outer cool contour
    c.ellipse_fill(11.5, 11.0, 9.5, 2.8, cw3)    # cool shaded lower snow face
    c.ellipse_fill(11.2, 10.2, 8.8, 2.4, cw4)    # mid snow slope
    c.ellipse_fill(10.8, 9.4, 7.8, 1.9, cw5)     # upper snow shelf
    c.hline(4, 17, 9, wh6)                       # crisp sunlit ridge under ducks
    c.hline(5, 15, 10, wh5)
    # Soft snow clumps at front edge
    c.set(3, 12, cw4)
    c.set(4, 12, cw5)
    c.set(18, 12, cw4)
    c.set(8, 13, cw2)
    c.set(13, 13, cw2)

    # Helper for adorable tiny Korean snow-duck (눈오리) facing left
    def draw_snow_duck(dx: int, dy: int) -> None:
        # Contact shadow pocket on snow ridge
        c.hline(dx + 1, dx + 4, dy + 6, cw2)
        # Soft cool outline around head & plump tail body
        c.hline(dx + 1, dx + 2, dy, cw1)
        c.set(dx, dy + 1, cw1)
        c.set(dx + 3, dy + 1, cw1)
        c.set(dx + 4, dy + 3, cw1)
        c.set(dx + 5, dy + 4, cw1)
        c.set(dx, dy + 4, cw1)
        # Head (2x2 pure snow + shaded cheek)
        c.set(dx + 1, dy + 1, wh6)
        c.set(dx + 2, dy + 1, wh6)
        c.set(dx + 1, dy + 2, wh5)
        c.set(dx + 2, dy + 2, cw5)
        # Cute little orange-yellow beak sticking left
        c.set(dx, dy + 2, or4)
        # Tiny dark bead eye
        c.set(dx + 1, dy + 1, ink1)
        c.set(dx + 2, dy + 1, wh6)
        # Plump duck body + upturned tail (dy+3..dy+5)
        c.hline(dx + 1, dx + 3, dy + 3, wh6)
        c.set(dx + 4, dy + 3, wh5)  # cute tail tip!
        c.hline(dx + 1, dx + 4, dy + 4, cw5)
        c.set(dx + 2, dy + 4, wh5)  # wing highlight bump
        c.hline(dx + 1, dx + 4, dy + 5, cw3)

    # Three snow-ducks lined up along the sculpted snow ridge!
    draw_snow_duck(3, 3)
    draw_snow_duck(9, 2)
    draw_snow_duck(15, 3)

    # Small patch of loose snow on right under the yellow duck-maker tongs
    c.ellipse_fill(25.0, 12.2, 4.2, 1.8, cw3)
    c.ellipse_fill(24.8, 11.8, 3.4, 1.3, cw5)

    # Iconic yellow plastic snow-duck maker (눈오리 집게) at x=21..30, y=7..13
    # Round yellow duck-mold scoop ball on left (x=21..25, y=7..11)
    c.rect(22, 7, 24, 10, yl4)
    c.vline(21, 8, 10, yl3)
    c.vline(25, 8, 10, yl3)
    c.hline(22, 24, 7, yl5)       # sunlit yellow dome of mold
    c.set(22, 8, wh6)             # fresh snow peeking in mold seam!
    c.hline(22, 24, 9, or3)       # mold equator split seam
    c.hline(22, 24, 11, yl1)
    # Scissor arms + twin finger-ring loops on right (x=25..30, y=8..13)
    c.set(26, 9, or3)             # hinge pivot
    # Upper handle ring
    c.hline(27, 29, 8, yl5)
    c.set(30, 9, yl4)
    c.hline(27, 29, 10, yl3)
    # Lower handle ring
    c.hline(27, 29, 11, yl4)
    c.set(30, 12, yl3)
    c.hline(27, 29, 13, or2)

    return c.save("mo2k-c20-snow-pile-shovel")


# ---------------------------------------------------------------------------
# 3. mo2k-c20-sakura-petals-b (32x16, Form-Class C)
# Dreamy spring street detail: delicate drift of pastel-pink cherry-blossom
# petals floating on a clear sky-reflecting rain puddle.
# ---------------------------------------------------------------------------
def make_sakura_puddle() -> Path:
    c = Canvas(32, 16)
    tl1, tl2, tl3, tl4, tl5, tl6 = P["tile"][1], P["tile"][2], P["tile"][3], P["tile"][4], P["tile"][5], P["tile"][6]
    gl3, gl4, gl5, gl6 = P["glass"][3], P["glass"][4], P["glass"][5], P["glass"][6]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    pk1, pk2, pk3, pk4, pk5 = P["pink"][1], P["pink"][2], P["pink"][3], P["pink"][4], P["pink"][5]
    wh5, wh6 = P["white"][5], P["white"][6]
    mp3, mp4 = P["maple"][3], P["maple"][4]
    yl5 = P["yellow"][5]

    # Organic 3/4 rain puddle shape (two merged ellipses forming a natural street puddle)
    def in_puddle(x: int, y: int, shrink: float = 0.0) -> bool:
        rx1, ry1 = max(0.5, 10.5 - shrink), max(0.5, 4.6 - shrink * 0.55)
        rx2, ry2 = max(0.5, 7.5 - shrink), max(0.5, 3.8 - shrink * 0.55)
        d1 = ((x - 13.0) / rx1) ** 2 + ((y - 8.5) / ry1) ** 2
        d2 = ((x - 21.5) / rx2) ** 2 + ((y - 9.2) / ry2) ** 2
        return d1 <= 1.0 or d2 <= 1.0

    # Damp dark wet-stone outer edge + crisp top inner rim depth
    for y in range(2, 15):
        for x in range(1, 31):
            if in_puddle(x, y, 0.0):
                if not in_puddle(x, y, 1.0):
                    # Outer wet pavement meniscus
                    c.set(x, y, tl2 if y <= 7 else tl3)
                else:
                    # Clear sky-reflecting puddle interior gradient
                    if y <= 5:
                        c.set(x, y, gl4)
                    elif y <= 8:
                        c.set(x, y, bl5)
                    elif y <= 11:
                        c.set(x, y, gl5)
                    else:
                        c.set(x, y, tl5)

    # Crisp 1px upper- edge reflection depth & diagonal white-cloud sky reflection streaks
    for x in range(6, 19):
        if in_puddle(x, 4, 1.0):
            c.set(x, 4, tl3)
    c.hline(8, 14, 6, gl6)
    c.hline(10, 16, 7, wh6)
    c.hline(19, 24, 9, gl6)
    c.hline(20, 23, 10, wh5)

    # Subtle water ripple ovals around floating blossoms
    c.hline(6, 12, 10, gl6)
    c.set(5, 9, gl6)
    c.set(13, 9, gl6)

    # Drifted crescent bank of pastel-pink sakura petals along left-bottom rim & sweeping right
    # Left petal drift cluster (x=2..9, y=5..13)
    drift_pixels = [
        (2, 7, pk3), (3, 6, pk5), (4, 6, pk4), (3, 7, pk5), (4, 7, pk3),
        (2, 8, pk4), (3, 8, wh6), (5, 8, pk5), (4, 9, pk4), (3, 10, pk5),
        (4, 10, pk3), (5, 11, pk5), (6, 11, pk4), (5, 12, pk2), (6, 12, pk5),
        (7, 12, wh6), (8, 12, pk4), (7, 13, pk3), (9, 13, pk5), (10, 13, pk4),
        (11, 13, pk2),
    ]
    for x, y, col in drift_pixels:
        c.set(x, y, col)

    # Complete 5-petal fallen cherry blossom floating on the clear water (center-left: 8..12, 6..10)
    c.set(10, 6, pk5)   # top petal
    c.set(9, 6, wh6)
    c.set(8, 8, pk5)    # left petal
    c.set(8, 7, wh6)
    c.set(12, 8, pk5)   # right petal
    c.set(12, 7, pk4)
    c.set(9, 10, pk5)   # bottom-left petal
    c.set(9, 9, pk4)
    c.set(11, 10, pk5)  # bottom-right petal
    c.set(11, 9, pk4)
    # Blossom crimson-pink stamen heart
    c.set(10, 8, mp4)
    c.set(10, 7, pk3)
    c.set(11, 8, yl5)

    # Individual 2px/3px floating sakura petals drifting across puddle & dry sidewalk
    petals = [
        # Floating on water with tiny dark reflection dot underneath
        (15, 6, pk5, pk4, gl3),
        (17, 8, wh6, pk5, gl4),
        (15, 10, pk5, pk3, gl4),
        (21, 7, pk5, pk4, gl3),
        (24, 9, wh6, pk4, gl4),
        (22, 11, pk5, pk3, tl4),
        # Scattered dry petals outside right/top edge
        (27, 11, pk5, pk3, pk1),
        (29, 9, pk4, pk3, pk1),
        (26, 5, pk5, pk4, pk2),
        (1, 10, pk5, pk3, pk1),
    ]
    for px_x, px_y, c_hi, c_mid, c_sh in petals:
        c.set(px_x, px_y, c_hi)
        c.set(px_x + 1, px_y, c_mid)
        c.set(px_x + 1, px_y + 1, c_sh)

    return c.save("mo2k-c20-sakura-petals-b")


# ---------------------------------------------------------------------------
# 4. mo2k-c20-pigeon-flock-pk (32x16, Form-Class C)
# Lively city-plaza micro-vignette of three plump grey-and-white urban pigeons
# pecking breadcrumbs beside a kraft bakery bag.
# ---------------------------------------------------------------------------
def make_pigeon_flock() -> Path:
    c = Canvas(32, 16)
    sh_d = P["pavement"][1]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2], P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    w1, w2, w3 = P["wood"][1], P["wood"][2], P["wood"][3]
    st2, st3, st4, st5, st6 = P["steel"][2], P["steel"][3], P["steel"][4], P["steel"][5], P["steel"][6]
    kw2, kw3, kw4, kw5 = P["kawara"][2], P["kawara"][3], P["kawara"][4], P["kawara"][5]
    kr0, kr1, kr2, kr3 = P["kuro"][0], P["kuro"][1], P["kuro"][2], P["kuro"][3]
    wh4, wh5, wh6 = P["white"][4], P["white"][5], P["white"][6]
    tl3, tl4 = P["teal"][3], P["teal"][4]
    pk2, pk3 = P["pink"][2], P["pink"][3]
    rd3, rd4 = P["red"][3], P["red"][4]
    or3, or4 = P["orange"][3], P["orange"][4]
    yl4, yl5 = P["yellow"][4], P["yellow"][5]

    # Ground shadows under bag & 3 pigeons
    c.ellipse_fill(5.0, 13.2, 4.2, 1.6, sh_d)
    c.ellipse_fill(14.5, 13.5, 3.8, 1.4, sh_d)
    c.ellipse_fill(21.0, 11.2, 3.5, 1.3, sh_d)
    c.ellipse_fill(26.5, 13.5, 3.6, 1.4, sh_d)

    # Kraft bakery paper bag (x=1..8, y=5..13), slightly tipped right spilling crumbs
    c.rect(2, 6, 7, 12, cd5)
    c.vline(1, 7, 12, w1)
    c.vline(8, 7, 12, w2)
    c.hline(2, 7, 13, w1)
    # Rolled kraft top cuff (3/4 depth)
    c.hline(2, 6, 5, cd6)
    c.hline(2, 7, 6, cd4)
    c.set(1, 6, w2)
    # Shaded side gusset & crinkle crease + cute red bakery seal sticker
    c.vline(2, 7, 12, cd3)
    c.set(4, 9, rd3)
    c.set(5, 9, rd4)
    c.set(5, 8, wh6)
    # Open mouth corner on lower-right with golden croissant crust peeking out
    c.set(7, 10, w2)
    c.set(8, 10, or4)
    c.set(8, 11, yl5)
    c.set(9, 11, or3)

    # Scattered golden bakery breadcrumbs across plaza
    crumbs = [
        (9, 13, yl5), (10, 12, cd6), (11, 14, or4), (12, 12, yl5),
        (16, 14, yl4), (18, 13, cd6), (20, 14, yl5), (22, 13, or4),
    ]
    for cx, cy, col in crumbs:
        c.set(cx, cy, col)

    # --- PIGEON 1 (center-left x=10..17, y=7..14): Head bowed down pecking a crumb! ---
    # Coral feet
    c.set(13, 13, rd4)
    c.set(15, 13, rd3)
    # Plump grey body tilted down-left + dark tail tip up-right
    c.rect(12, 8, 16, 11, st5)
    c.hline(13, 15, 7, st6)       # sunlit back
    c.hline(12, 15, 12, kw3)      # shaded belly
    c.set(17, 7, kr2)             # upturned tail tip
    c.set(17, 8, kr1)
    c.set(16, 8, st4)
    # Iconic twin charcoal pigeon wing bars
    c.vline(14, 8, 10, kr2)
    c.vline(16, 9, 10, kr2)
    # Iridescent green/purple neck + bowed head & beak touching crumb at (10,12)
    c.set(11, 9, tl3)
    c.set(11, 10, pk2)
    c.rect(10, 10, 11, 11, kw3)
    c.set(10, 9, kw4)
    c.set(10, 10, kr0)            # eye
    c.set(9, 11, kr1)             # pecking beak!

    # --- PIGEON 2 (upper-mid x=18..24, y=2..11): Upright proud pigeon facing left (3/4 depth) ---
    c.set(20, 10, rd4)
    c.set(22, 10, rd3)
    # Upright head & neck (18..20, 2..5)
    c.rect(19, 2, 20, 4, kw3)
    c.set(19, 2, kw4)
    c.set(19, 3, or4)             # bright pigeon eye
    c.set(18, 3, kr1)             # beak facing left
    # Iridescent emerald/magenta collar
    c.set(19, 5, tl4)
    c.set(20, 5, pk3)
    # Puffed chest & wing shield (19..23, 6..9)
    c.rect(19, 6, 23, 8, st5)
    c.set(18, 6, kw4)             # puffed breast
    c.set(18, 7, kw3)
    c.hline(20, 22, 5, st6)
    c.hline(19, 22, 9, kw2)
    # Twin wing bars + dark tail
    c.vline(21, 6, 8, kr2)
    c.vline(23, 6, 8, kr1)
    c.set(24, 8, kr2)
    c.set(24, 9, kr0)

    # --- PIGEON 3 (front-right x=23..30, y=6..14): Plump pied white-and-slate pigeon facing left ---
    c.set(25, 13, rd4)
    c.set(27, 13, rd3)
    # Head (23..25, 6..8) facing left-down
    c.rect(24, 6, 25, 8, wh6)
    c.set(24, 7, kr0)             # dark bead eye
    c.set(23, 7, or3)             # pinkish-tan beak
    c.set(25, 8, pk3)             # soft neck sheen
    # Plump pied white body with slate-grey wing saddle & dark tail
    c.rect(24, 9, 28, 11, wh6)
    c.hline(24, 28, 12, wh4)
    c.rect(26, 9, 28, 10, st4)    # slate wing patch
    c.set(27, 10, kr2)            # wing bar
    c.set(29, 10, st3)
    c.set(29, 11, kr2)
    c.set(30, 11, kr1)            # tail tip

    return c.save("mo2k-c20-pigeon-flock-pk")


# ---------------------------------------------------------------------------
# 5. mo2k-c20-chalk-hopscotch (32x32, Form-Class C)
# Nostalgic pastel sidewalk-chalk hopscotch grid and tiny sun/flower doodles
# drawn on pavement beside a box of colored chalk sticks.
# ---------------------------------------------------------------------------
def make_chalk_hopscotch() -> Path:
    c = Canvas(32, 32)
    edge = P["pavement"][2]       # subtle dusty border so pastel chalk pops on any pavement
    sh_d = P["pavement"][1]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    bl4, bl5 = P["blue"][4], P["blue"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    yl3, yl4, yl5 = P["yellow"][3], P["yellow"][4], P["yellow"][5]
    or3, or4 = P["orange"][3], P["orange"][4]
    tl4, tl5 = P["teal"][4], P["teal"][5]
    wh5, wh6 = P["white"][5], P["white"][6]
    nv2, nv3, nv4 = P["navy"][2], P["navy"][3], P["navy"][4]
    rd3, rd4 = P["red"][3], P["red"][4]

    def chalk_box(x0: int, y0: int, x1: int, y1: int, col_hi: tuple, col_lo: tuple) -> None:
        # Soft dusty contrast shadow 1px below/outer-right + bright chalk stroke
        c.hline(x0, x1, y1 + 1, edge)
        c.hline(x0, x1, y0, col_hi)
        c.hline(x0, x1, y1, col_lo)
        c.vline(x0, y0, y1, col_hi)
        c.vline(x1, y0, y1, col_lo)

    # Classic vertical 3/4-foreshortened Hopscotch course (center-left x=4..21, y=2..29):
    # Top semicircular "SKY" dome (x=8..17, y=2..6)
    c.hline(10, 15, 2, gl6)
    c.hline(9, 16, 3, bl5)
    c.set(8, 4, gl6)
    c.set(17, 4, bl5)
    c.vline(8, 4, 6, gl6)
    c.vline(17, 4, 6, bl5)
    c.hline(8, 17, 6, bl4)
    # Little cloud/star dot inside top dome
    c.hline(11, 14, 4, wh6)
    c.set(12, 3, wh6)

    # Double squares [7 | 8] (x=5..12 and x=13..20, y=6..11)
    chalk_box(5, 6, 12, 11, pk5, pk4)
    chalk_box(13, 6, 20, 11, yl5, yl4)
    # Tiny chalk numbers/dots inside boxes
    c.hline(8, 9, 8, wh6)
    c.set(9, 9, pk5)
    c.rect(16, 8, 17, 9, wh6)

    # Single square [6] (x=9..16, y=11..16)
    chalk_box(9, 11, 16, 16, tl5, tl4)
    c.rect(12, 13, 13, 14, wh6)

    # Double squares [4 | 5] (x=5..12 and x=13..20, y=16..21)
    chalk_box(5, 16, 12, 21, yl5, yl4)
    chalk_box(13, 16, 20, 21, gl6, bl5)
    # Tossed smooth Hopscotch marker stone resting inside square [4]!
    c.set(8, 19, sh_d)
    c.set(9, 19, sh_d)
    c.set(7, 18, rd3)
    c.set(8, 18, rd4)
    c.set(8, 17, pk5)
    # Chalk numeral inside [5]
    c.hline(16, 17, 18, wh6)
    c.set(16, 19, gl6)

    # Single square [2-3 / 1] stacked at bottom:
    # Square [2] (x=9..16, y=21..25)
    chalk_box(9, 21, 16, 25, pk5, pk4)
    c.hline(12, 13, 23, wh6)
    # Square [1] (x=9..16, y=25..29)
    chalk_box(9, 25, 16, 29, gl6, gl5)
    c.vline(12, 26, 28, wh6)

    # Cute chalk SUN doodle at top-left (x=1..6, y=2..7)
    c.rect(2, 4, 4, 5, yl5)
    c.set(3, 3, yl4)
    c.set(3, 6, yl4)
    c.set(1, 4, yl5)
    c.set(5, 5, yl4)
    c.set(1, 2, or4)
    c.set(5, 2, yl5)
    c.set(1, 7, yl4)
    c.set(5, 7, or4)

    # Cute chalk 5-petal FLOWER doodle at mid-right (x=23..28, y=9..14)
    c.set(25, 9, pk5)
    c.set(27, 10, pk5)
    c.set(23, 11, pk5)
    c.set(24, 13, pk4)
    c.set(27, 13, pk4)
    c.rect(25, 11, 26, 12, yl5)
    c.set(26, 10, pk4)
    c.set(24, 10, wh6)

    # Cute little chalk HEART doodle at bottom-left (x=2..6, y=23..26)
    c.set(2, 23, pk5)
    c.set(4, 23, pk5)
    c.hline(2, 4, 24, pk4)
    c.set(3, 25, pk4)

    # 3/4 Cardboard Box of Colored Sidewalk Chalk Sticks (bottom-right x=21..30, y=20..30)
    c.rect(22, 28, 30, 30, sh_d)  # ground contact shadow
    # Colorful chalk sticks protruding from the 3/4 open top of the box (y=19..22)
    c.vline(23, 19, 22, pk5)      # pink chalk stick
    c.set(23, 19, wh6)
    c.vline(25, 18, 22, yl5)      # yellow chalk stick
    c.set(25, 18, wh6)
    c.vline(27, 19, 22, gl6)      # sky-blue chalk stick
    c.set(27, 19, wh6)
    c.vline(28, 20, 22, tl5)      # mint chalk stick
    # Box 3/4 top rim & front carton body (x=22..29, y=22..29)
    c.hline(22, 29, 22, wh6)      # bright front box lip
    c.hline(22, 29, 21, nv2)      # dark back interior lip behind sticks
    c.rect(22, 23, 29, 28, nv4)   # blue carton front
    c.vline(22, 22, 28, nv2)
    c.vline(29, 22, 28, nv2)
    c.hline(22, 29, 29, nv2)
    # Cheerful label stripe on chalk box front
    c.hline(23, 28, 25, wh6)
    c.hline(24, 27, 26, yl4)
    c.set(25, 25, rd4)

    # Two loose chalk sticks lying on the ground beside the box (x=18..21, y=28..30)
    c.hline(18, 20, 28, pk5)
    c.hline(18, 20, 29, sh_d)
    c.hline(19, 21, 30, yl5)

    return c.save("mo2k-c20-chalk-hopscotch")


# ---------------------------------------------------------------------------
# 6. mo2k-c20-skateboard-bag (32x16, Form-Class C)
# Youthful plaza step vignette: graphic skateboard with teal wheels leaning
# beside a canvas backpack and iced drink cup.
# ---------------------------------------------------------------------------
def make_skateboard_bag() -> Path:
    c = Canvas(32, 16)
    sh_d = P["pavement"][1]
    nv0, nv1, nv2, nv3, nv4, nv5 = P["navy"]
    cd3, cd4, cd5, cd6 = P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    w1, w2 = P["wood"][1], P["wood"][2]
    kr0, kr1, kr2, kr3 = P["kuro"][0], P["kuro"][1], P["kuro"][2], P["kuro"][3]
    st3, st4, st5, st6 = P["steel"][3], P["steel"][4], P["steel"][5], P["steel"][6]
    tl1, tl2, tl3, tl4, tl5 = P["teal"][1], P["teal"][2], P["teal"][3], P["teal"][4], P["teal"][5]
    or3, or4, or5 = P["orange"][3], P["orange"][4], P["orange"][5]
    yl4, yl5 = P["yellow"][4], P["yellow"][5]
    rd3, rd4 = P["red"][3], P["red"][4]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    wh5, wh6 = P["white"][5], P["white"][6]

    # Ground contact shadows for backpack, skateboard, and iced drink cup
    c.ellipse_fill(7.0, 13.5, 5.5, 1.5, sh_d)
    c.hline(12, 25, 14, sh_d)
    c.hline(13, 24, 13, sh_d)
    c.ellipse_fill(28.0, 13.5, 2.5, 1.3, sh_d)

    # --- 1. Plump 3/4 Canvas Daypack / Backpack (x=2..12, y=1..14) ---
    # Top grab handle loop
    c.hline(6, 8, 1, w2)
    c.set(5, 2, w1)
    c.set(9, 2, w1)
    # Main backpack dome & body (3/4 top dome y=2..5, front body y=6..12, tan suede base y=12..13)
    c.rect(3, 3, 11, 12, nv3)
    c.hline(4, 10, 2, nv2)
    c.hline(4, 10, 3, nv5)        # sunlit 3/4 top dome of backpack!
    c.hline(3, 11, 4, nv4)
    c.vline(2, 4, 12, nv1)        # left contour
    c.vline(12, 4, 12, nv0)       # right contour
    # Side shoulder strap peeking on left (x=1..2, y=7..12)
    c.vline(1, 8, 12, nv2)
    c.set(1, 12, cd4)
    # Protruding 3/4 front zip pouch (x=4..10, y=7..12)
    c.hline(4, 10, 7, nv5)        # 3/4 top lip of front pocket
    c.hline(4, 10, 8, st5)        # silver zipper track + pull tab
    c.set(9, 8, yl5)
    c.rect(4, 9, 10, 11, nv4)
    # Tan leather/suede bottom trim & cute pin badge on upper flap
    c.hline(3, 11, 12, cd5)
    c.hline(3, 11, 13, w2)
    c.set(5, 5, yl5)              # sunny enamel pin badge
    c.set(8, 5, rd4)              # red pin badge

    # --- 2. Graphic Skateboard with Teal Wheels (x=11..25, y=4..14) ---
    # Angled/leaning in 3/4 plaza view so graphic underside/deck bevel AND 4 teal wheels show clearly!
    # Rear/upper teal wheel pair & silver truck (left-mid x=14, y=7..12 & right-mid x=22, y=6..11)
    # Deck silhouette running diagonally-horizontally (x=11..25, y=6..12) with upturned kicktail & nose
    # Upturned left kicktail (x=11..13, y=6..10)
    c.rect(11, 6, 13, 9, kr1)
    c.set(11, 5, cd5)             # maple ply edge highlight!
    c.set(12, 5, cd6)
    c.set(12, 7, or4)
    # Main graphic deck body (x=13..23, y=6..11) tilted toward viewer
    c.rect(13, 6, 23, 10, kr1)
    c.hline(13, 23, 6, cd6)       # crisp maple wood 7-ply top edge bevel
    # Bold street-art deck graphic (sunset orange + yellow lightning/stripe + hot coral + teal)
    c.hline(14, 22, 7, or4)
    c.hline(15, 21, 8, yl5)
    c.set(17, 7, rd4)
    c.set(18, 7, rd3)
    c.set(18, 8, rd4)
    c.set(19, 8, tl5)
    c.set(20, 7, tl4)
    c.hline(14, 22, 9, or3)
    c.hline(13, 23, 10, kr0)
    # Upturned right nose (x=23..25, y=5..9)
    c.rect(23, 5, 25, 8, kr1)
    c.set(24, 4, cd6)
    c.set(25, 5, cd5)
    c.set(24, 6, tl5)
    c.set(24, 7, or4)

    # Silver aluminum trucks + vibrant TEAL urethane wheels (front & back pairs!)
    # Left truck + teal wheels
    c.vline(15, 9, 11, st5)
    c.rect(13, 11, 15, 13, tl4)   # front-left teal wheel
    c.set(13, 11, tl5)
    c.set(14, 12, st6)            # wheel bearing core
    c.set(15, 13, tl1)
    # Right truck + teal wheels
    c.vline(21, 9, 11, st5)
    c.rect(21, 11, 23, 13, tl4)   # front-right teal wheel
    c.set(21, 11, tl5)
    c.set(22, 12, st6)            # wheel bearing core
    c.set(23, 13, tl1)

    # --- 3. Clear Iced Drink Cup with Straw (x=26..30, y=3..13) ---
    # Teal drinking straw poking through dome lid
    c.set(29, 3, tl5)
    c.set(28, 4, tl4)
    c.set(28, 5, tl4)
    # Clear plastic dome lid (y=5..7)
    c.hline(27, 29, 5, wh6)
    c.hline(26, 30, 6, gl6)
    c.hline(26, 30, 7, wh6)       # crisp cup rim ring
    # Iced citrus-ade / iced tea inside cup (y=8..13)
    c.rect(27, 8, 29, 12, or4)
    c.set(27, 8, wh6)             # floating ice cube
    c.set(28, 9, yl5)
    c.set(29, 9, wh5)             # ice cube
    c.vline(26, 8, 12, gl5)       # cup wall highlight
    c.vline(30, 8, 12, st3)       # cup wall shadow
    c.hline(27, 29, 13, or3)

    return c.save("mo2k-c20-skateboard-bag")


# ---------------------------------------------------------------------------
# 7. mo2k-c20-flower-bouquet-b (32x16, Form-Class C)
# Sweet city-date micro-vignette: kraft-wrapped bouquet of red tulips,
# boutique paper shopping bag, and twin iced-coffee carrier.
# ---------------------------------------------------------------------------
def make_flower_bouquet() -> Path:
    c = Canvas(32, 16)
    sh_d = P["pavement"][1]
    cr2, cr4, cr5, cr6 = P["cream"][2], P["cream"][4], P["cream"][5], P["cream"][6]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2], P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    w1, w2, w3, w4 = P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4]
    rd2, rd3, rd4, rd5 = P["red"][2], P["red"][3], P["red"][4], P["red"][5]
    mp2, mp3, mp4 = P["maple"][2], P["maple"][3], P["maple"][4]
    pk3, pk4, pk5 = P["pink"][3], P["pink"][4], P["pink"][5]
    fl2, fl3, fl4, fl5 = P["foliage"][2], P["foliage"][3], P["foliage"][4], P["foliage"][5]
    gr3, gr4 = P["green"][3], P["green"][4]
    wh5, wh6 = P["white"][5], P["white"][6]
    gl5, gl6 = P["glass"][5], P["glass"][6]

    # Ground shadows
    c.ellipse_fill(6.5, 13.5, 4.8, 1.4, sh_d)
    c.ellipse_fill(15.0, 14.0, 5.5, 1.4, sh_d)
    c.ellipse_fill(25.5, 13.5, 4.6, 1.4, sh_d)

    # --- 1. Boutique Paper Shopping Bag (left x=2..10, y=1..13) ---
    # Arched ribbon cord handles (y=1..3)
    c.hline(5, 7, 1, rd3)
    c.set(4, 2, rd3)
    c.set(8, 2, rd2)
    # 3/4 Open rectangular bag mouth (y=3..4)
    c.hline(3, 9, 3, cr5)
    c.hline(4, 8, 4, w2)          # dark interior shadow inside open bag top
    c.set(6, 3, wh6)              # white tissue paper peeking from boutique bag!
    c.set(7, 3, pk5)
    # Crisp front face + 3/4 right side gusset
    c.rect(3, 5, 8, 12, cr6)      # bright cream front
    c.vline(9, 4, 12, cr4)        # shaded side gusset
    c.vline(2, 4, 12, cr2)        # left contour
    c.vline(10, 4, 12, w2)        # right contour
    c.hline(3, 9, 13, cr2)        # bottom edge
    # Chic boutique rose/crimson emblem & bottom band
    c.hline(4, 7, 8, pk4)
    c.set(5, 7, rd4)
    c.set(6, 7, rd3)
    c.hline(3, 8, 11, pk5)

    # --- 2. Kraft-Wrapped Bouquet of Red Tulips (center x=9..21, y=3..14) ---
    # Diagonal conical kraft paper wrap (narrow tied stem end at bottom-left x=9..12, y=11..14,
    # flaring open toward top-right x=14..21, y=5..11)
    poly_kraft = [
        (10, 13, cd4), (11, 13, cd5), (11, 12, cd6), (12, 12, cd5), (12, 13, cd3),
        (12, 11, cd6), (13, 11, cd5), (14, 11, cd4), (13, 12, cd4), (14, 12, w2),
        (13, 10, cd6), (14, 10, cd5), (15, 10, cd4), (15, 11, w2),
        (14, 9, cd6), (15, 9, cd5), (16, 9, cd5), (17, 10, cd3),
        (14, 8, cd6), (15, 8, wh6), (16, 8, wh5), (17, 9, cd5), (18, 9, cd4),
        (13, 7, cd5), (14, 7, wh6),
    ]
    for px_x, px_y, col in poly_kraft:
        c.set(px_x, px_y, col)
    # Green tulip stems peeking at bottom-left tip (x=9..10, y=13..14)
    c.set(9, 13, fl4)
    c.set(9, 14, fl2)
    c.set(10, 14, w2)
    # Pastel-pink ribbon bow tied around kraft waist (x=12..14, y=10..12)
    c.set(12, 10, pk5)
    c.set(13, 11, pk4)
    c.set(14, 11, pk3)
    c.set(13, 12, pk5)

    # White tissue collar & lush green tulip leaves framing the blooms (x=14..21, y=4..9)
    c.rect(15, 4, 20, 8, fl3)
    for lx, ly, lcol in [
        (14, 5, fl5), (15, 6, fl5), (15, 7, fl4), (16, 7, fl3), (17, 8, fl4), (18, 8, fl5),
        (19, 8, fl3), (16, 4, fl5), (17, 4, fl4), (19, 6, fl5),
    ]:
        c.set(lx, ly, lcol)

    # 5 Plump Cup-Shaped Red Tulip Buds!
    def tulip_bud(tx: int, ty: int) -> None:
        c.set(tx, ty, rd5)        # sunlit petal tip
        c.set(tx + 1, ty, pk5)
        c.set(tx, ty + 1, rd4)
        c.set(tx + 1, ty + 1, rd3)
        c.set(tx + 1, ty + 2, mp2)

    tulip_bud(15, 3)
    tulip_bud(18, 3)
    tulip_bud(17, 5)
    tulip_bud(20, 5)
    tulip_bud(19, 7)

    # --- 3. Twin Iced-Coffee Kraft Carrier (right x=22..30, y=4..13) ---
    # Two green/white straws poking out of twin iced-coffee dome lids
    c.set(23, 4, gr4)
    c.set(24, 5, gr3)
    c.set(29, 4, wh6)
    c.set(28, 5, gr4)
    # Left iced coffee cup (x=22..25, y=6..10)
    c.hline(23, 25, 6, wh6)       # dome lid
    c.hline(22, 25, 7, gl6)
    c.rect(23, 8, 25, 10, w2)     # rich iced americano
    c.set(23, 8, wh5)             # ice cube
    c.set(24, 9, cd5)
    # Right iced latte cup (x=27..30, y=6..10)
    c.hline(27, 29, 6, wh6)       # dome lid
    c.hline(27, 30, 7, gl6)
    c.rect(27, 8, 29, 10, cd5)    # creamy iced latte
    c.set(28, 8, w3)              # espresso swirl top
    c.set(27, 9, wh6)             # ice cube
    # Moulded kraft 2-cup carrier tray around lower half (x=22..30, y=9..13) + center tab
    c.vline(26, 7, 9, cd6)        # central cardboard carrier handle tab
    c.set(26, 6, w3)
    c.rect(22, 10, 30, 12, cd5)
    c.hline(22, 30, 10, cd6)      # 3/4 carrier tray top rim
    c.hline(22, 30, 12, cd3)
    c.hline(23, 29, 13, w2)
    c.vline(22, 10, 12, w2)
    c.vline(30, 10, 12, w2)
    c.vline(26, 10, 12, cd3)      # divider indent between cups

    return c.save("mo2k-c20-flower-bouquet-b")


# ---------------------------------------------------------------------------
# 8. mo2k-c20-lost-umbrella-st (32x32, Form-Class C)
# Cheerful rainy-day entryway vignette: glossy yellow rubber rain boots beside
# a folded sky-blue umbrella and hanging raincoat.
# ---------------------------------------------------------------------------
def make_rainy_entryway() -> Path:
    c = Canvas(32, 32)
    sh_d, sh_m = P["pavement"][1], P["pavement"][2]
    w1, w2, w3, w4, w5 = P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    cd4, cd5, cd6 = P["cedar"][4], P["cedar"][5], P["cedar"][6]
    rd1, rd2, rd3, rd4, rd5 = P["red"][1], P["red"][2], P["red"][3], P["red"][4], P["red"][5]
    mp1, mp2, mp3 = P["maple"][1], P["maple"][2], P["maple"][3]
    yl1, yl2, yl3, yl4, yl5 = P["yellow"][1], P["yellow"][2], P["yellow"][3], P["yellow"][4], P["yellow"][5]
    or2, or3 = P["orange"][2], P["orange"][3]
    bl1, bl2, bl3, bl4, bl5 = P["blue"][1], P["blue"][2], P["blue"][3], P["blue"][4], P["blue"][5]
    gl5, gl6 = P["glass"][5], P["glass"][6]
    st2, st3, st4, st5, st6 = P["steel"][2], P["steel"][3], P["steel"][4], P["steel"][5], P["steel"][6]
    kr1, kr2 = P["kuro"][1], P["kuro"][2]
    wh5, wh6 = P["white"][5], P["white"][6]
    tl3, tl4, tl5 = P["teal"][3], P["teal"][4], P["teal"][5]

    # Ground shadows + neat 3/4 entryway slate drip mat under boots & umbrella (x=11..29, y=24..30)
    c.ellipse_fill(8.5, 26.5, 5.5, 2.0, sh_d)
    c.rect(12, 25, 29, 30, sh_d)
    # Entryway pebble-grey drip tray/mat (3/4 slab: 4px top surface + 1px front lip)
    c.rect(12, 24, 28, 28, st3)
    c.hline(12, 28, 24, st4)
    c.hline(12, 28, 28, st5)
    c.hline(12, 28, 29, st2)
    c.vline(11, 25, 28, kr1)
    c.vline(29, 25, 28, kr1)

    # --- 1. Wooden Entryway Coat-Hook Stand + Hanging Coral-Red Hooded Raincoat (x=3..15, y=1..27) ---
    # 3/4 Round wooden base foot of the coat stand (x=4..12, y=23..26)
    c.ellipse_fill(8.5, 25.0, 4.5, 1.8, w2)
    c.ellipse_fill(8.5, 24.3, 4.0, 1.3, cd5)
    c.vline(8, 19, 24, w4)        # lower wooden post below coat hem
    c.vline(9, 19, 24, w2)
    # Clean horizontal wooden peg-rail crossbar at top (x=4..15, y=1..3) with brass pegs
    c.rect(4, 1, 15, 2, cd5)
    c.hline(4, 15, 1, cd6)        # 3/4 top edge of oak peg rail
    c.hline(4, 15, 3, w2)         # bottom shadow edge of oak peg rail
    c.set(3, 2, w1)
    c.set(16, 2, w1)
    c.set(8, 2, yl5)              # left brass hook holding raincoat
    c.set(13, 2, yl5)             # right spare brass hook!
    c.set(13, 3, yl3)

    # Cheerful Coral-Red Hooded Raincoat hanging naturally from the brass hook (x=3..14, y=3..20)
    # Rounded hood dome draped from hook (x=6..11, y=3..7)
    c.hline(7, 10, 3, rd5)        # sunlit rounded hood crown
    c.rect(6, 4, 11, 7, rd4)
    c.set(6, 3, mp1)
    c.set(11, 3, mp1)
    c.rect(7, 5, 10, 6, mp2)      # cozy inner hood cavity
    c.hline(7, 9, 5, wh5)         # striped cotton hood lining peek!
    c.vline(5, 4, 7, mp1)
    c.vline(12, 4, 7, mp1)
    # Shoulders, draped sleeves, & flared A-line raincoat body (x=3..14, y=7..19)
    c.rect(5, 7, 12, 18, rd4)
    c.hline(5, 12, 7, rd5)        # sunlit shoulder slope
    # Left sleeve (x=3..5, y=8..16)
    c.rect(4, 8, 5, 15, rd4)
    c.vline(3, 9, 15, mp1)
    c.hline(4, 5, 16, rd2)
    # Right sleeve (x=12..13, y=8..15)
    c.rect(12, 8, 13, 15, rd3)
    c.vline(14, 9, 15, mp1)
    # Center placket + cute white wooden toggle buttons!
    c.vline(8, 7, 18, mp3)
    c.hline(8, 9, 9, wh6)
    c.hline(8, 9, 12, wh6)
    c.hline(8, 9, 15, wh6)
    # Pocket flap & raincoat bottom hem
    c.hline(5, 7, 14, mp2)
    c.hline(10, 12, 14, mp2)
    c.hline(5, 12, 19, mp1)
    c.vline(5, 16, 18, rd5)       # glossy slicker highlight

    # --- 2. Folded Sky-Blue Umbrella with Curved J-Hook Handle (x=21..28, y=6..28) ---
    # Leaning neatly on the right side ( resting tip on drip mat at x=24, y=27 )
    # Curved wooden J-hook handle at top (x=23..27, y=6..10)
    c.hline(24, 26, 6, cd6)
    c.set(23, 7, cd5)
    c.set(27, 7, cd5)
    c.set(27, 8, w3)
    c.vline(24, 8, 10, w4)
    c.set(23, 8, w1)
    # Sleek folded sky-blue canopy pleats (x=22..26, y=11..25)
    c.rect(23, 11, 25, 25, bl4)
    c.vline(23, 11, 24, gl6)      # bright sky-blue wet sheen highlight
    c.vline(24, 11, 25, bl5)
    c.vline(25, 11, 25, bl3)
    c.vline(22, 12, 24, bl1)      # left contour
    c.vline(26, 12, 24, bl1)      # right contour
    # Crisp white snap-button wrap strap around middle (y=17)
    c.hline(23, 25, 17, wh6)
    c.set(24, 17, st5)
    # Silver metal ferrule tip + tiny water droplets on drip tray!
    c.vline(24, 26, 27, st6)
    c.set(22, 27, gl6)            # tiny rain puddle drop on tray
    c.set(26, 27, gl5)

    # --- 3. Pair of Glossy Yellow Rubber Rain Boots (x=12..23, y=17..29) ---
    # Staggered in 3/4 depth on the drip tray!
    def draw_rain_boot(bx: int, by: int) -> None:
        # Boot shaft (5px wide x 7px tall) + 3/4 dark oval opening at top + rounded glossy toe pointing right
        # Dark contour
        c.rect(bx, by + 1, bx + 4, by + 7, yl3)
        c.vline(bx - 1, by + 1, by + 8, yl1)
        c.vline(bx + 5, by + 1, by + 5, yl1)
        # 3/4 Oval boot collar opening at top (shows cylinder interior!)
        c.hline(bx, bx + 4, by, yl5)
        c.hline(bx + 1, bx + 3, by + 1, kr2)  # dark inside of boot opening!
        c.hline(bx, bx + 4, by + 2, yl4)
        # Main shaft & glossy rubber toe foot extending right (bx..bx+7, by+5..by+8)
        c.rect(bx, by + 3, bx + 4, by + 7, yl4)
        c.rect(bx + 1, by + 5, bx + 6, by + 7, yl4)
        c.set(bx + 7, by + 6, yl3)
        c.set(bx + 7, by + 7, yl2)
        # Signature glossy specular highlights on shaft & toe dome!
        c.vline(bx + 1, by + 3, by + 6, yl5)
        c.set(bx + 1, by + 4, wh6)
        c.hline(bx + 4, bx + 5, by + 5, yl5)
        c.set(bx + 5, by + 6, wh6)            # gleaming rubber toe specular dot!
        # Thick dark lugged rubber sole at bottom (by+8)
        c.hline(bx, bx + 7, by + 8, kr2)
        c.set(bx + 3, by + 8, kr1)

    # Back left yellow boot (slightly higher/further back)
    draw_rain_boot(12, 17)
    # Front right yellow boot (2px lower & 4px right for unmistakable 3/4 pair!)
    draw_rain_boot(16, 19)

    return c.save("mo2k-c20-lost-umbrella-st")


# ---------------------------------------------------------------------------
# 9. mo2k-c20-picnic-basket-s (32x16, Form-Class C)
# Idyllic woven-wicker picnic hamper peeking out crusty French baguette,
# red-checkered napkin, daisies, and grape bunch.
# ---------------------------------------------------------------------------
def make_picnic_basket() -> Path:
    c = Canvas(32, 16)
    sh_d = P["pavement"][1]
    cd2, cd3, cd4, cd5, cd6 = P["cedar"][2], P["cedar"][3], P["cedar"][4], P["cedar"][5], P["cedar"][6]
    w1, w2, w3, w4, w5 = P["wood"][1], P["wood"][2], P["wood"][3], P["wood"][4], P["wood"][5]
    st3, st4, st5 = P["straw"][3], P["straw"][4], P["straw"][5]
    or2, or3, or4, or5 = P["orange"][2], P["orange"][3], P["orange"][4], P["orange"][5]
    yl4, yl5 = P["yellow"][4], P["yellow"][5]
    rd2, rd3, rd4, rd5 = P["red"][2], P["red"][3], P["red"][4], P["red"][5]
    pk2, pk3, pk4, pk5 = P["pink"][2], P["pink"][3], P["pink"][4], P["pink"][5]
    nv1, nv2, nv3 = P["navy"][1], P["navy"][2], P["navy"][3]
    ink1, ink2 = P["ink"][1], P["ink"][2]
    fl3, fl4, fl5 = P["foliage"][3], P["foliage"][4], P["foliage"][5]
    wh5, wh6 = P["white"][5], P["white"][6]

    # Ground contact shadow
    c.ellipse_fill(15.5, 13.5, 11.5, 1.8, sh_d)
    c.ellipse_fill(26.5, 13.8, 3.0, 1.2, sh_d)

    # --- 1. Woven-Wicker Picnic Hamper Body (x=5..24, y=6..14) ---
    # 2px-block alternating basketweave texture so it looks rich & crisp (not 1px noise!)
    for y in range(8, 14):
        for x in range(6, 24):
            cell = ((x // 2) + (y - 8)) % 2
            if y == 13:
                col = w3 if cell == 0 else w2
            elif x >= 20:
                col = cd4 if cell == 0 else w3
            else:
                col = cd5 if cell == 0 else w4
            c.set(x, y, col)
    # Basket contour & braided rim
    c.vline(5, 7, 13, w1)
    c.vline(24, 7, 13, w1)
    c.hline(6, 23, 14, w1)

    # Left half of split-lid closed in 3/4 top perspective (x=5..14, y=5..8)
    c.rect(6, 5, 14, 7, cd6)
    c.hline(6, 14, 5, st5)        # sunlit top edge of closed left lid
    c.hline(5, 14, 8, cd5)        # front braided lip of closed lid
    c.set(9, 6, cd4)
    c.set(12, 6, cd4)
    # Cute tan leather strap & brass buckle on left lid (x=9..10, y=7..10)
    c.vline(9, 7, 10, w2)
    c.set(9, 9, yl5)

    # Open right half interior dark cavity (x=14..23, y=5..7) before goodies spill out
    c.rect(14, 5, 23, 7, w1)

    # --- 2. Crusty Golden French Baguette jutting diagonally out right (x=19..29, y=1..7) ---
    baguette_pts = [
        (19, 6), (20, 6), (21, 5), (22, 5), (23, 4), (24, 4), (25, 3), (26, 3), (27, 2), (28, 2)
    ]
    for idx, (bx, by) in enumerate(baguette_pts):
        c.set(bx, by - 1, or2 if idx < 9 else w2)           # upper crust contour
        c.set(bx, by, yl5 if idx % 3 == 1 else or4)         # golden crust + pale score slashes!
        c.set(bx, by + 1, cd6 if idx % 3 == 1 else or3)     # lower rounded loaf shading
        c.set(bx, by + 2, w2)
    c.set(29, 2, or4)
    c.set(29, 3, or2)

    # --- 3. Red-and-White Gingham Checkered Napkin draping over center-right rim (x=13..19, y=6..12) ---
    for ny in range(7, 12):
        for nx in range(13, 19):
            if ny == 11 and (nx < 14 or nx > 17):
                continue
            g = (nx + ny) % 2
            if g == 0:
                c.set(nx, ny, wh6 if ny <= 9 else wh5)
            else:
                c.set(nx, ny, rd4 if (nx // 2 + ny) % 2 == 0 else rd3)
    c.hline(14, 17, 12, rd2)      # soft shadow under draped napkin fold

    # --- 4. Plump Purple-Blue Grape Bunch cascading over right rim (x=19..24, y=6..11) ---
    # Fresh green grape leaf at (18..19, 5..6)
    c.set(18, 5, fl5)
    c.set(19, 5, fl4)
    c.set(18, 6, fl3)
    grape_berries = [
        (19, 6), (21, 6), (23, 6),
        (20, 7), (22, 7),
        (19, 8), (21, 8), (23, 8),
        (20, 9), (22, 9),
        (21, 10),
    ]
    for gx, gy in grape_berries:
        c.set(gx, gy, pk4)        # bright glossy berry highlight
        c.set(gx + 1, gy, nv3)
        c.set(gx, gy + 1, ink1)
    c.set(20, 6, wh6)             # crisp specular dot on top grape
    c.set(22, 8, pk5)

    # Small folded napkin corner & two loose berries resting on ground at right (x=25..29, y=12..14)
    c.set(26, 13, wh6)
    c.set(27, 13, rd4)
    c.set(28, 13, wh5)
    c.set(26, 12, pk3)
    c.set(27, 12, nv2)

    # --- 5. Arched Braided Wicker Handle across center (x=12..17, y=1..6) ---
    c.hline(13, 16, 1, cd6)
    c.hline(13, 16, 2, w3)
    c.vline(12, 2, 6, cd6)
    c.vline(13, 3, 6, w3)
    c.vline(17, 2, 5, cd5)
    c.vline(16, 3, 5, w2)

    # --- 6. Cheerful White & Sunny-Yellow Daisies tucked at left corner (x=3..8, y=3..8) ---
    # Green stems/leaves peeking from left lid seam
    c.set(6, 6, fl4)
    c.set(5, 7, fl5)
    c.set(4, 7, fl3)
    # Daisy 1 (x=4..6, y=3..5)
    c.set(5, 3, wh6)
    c.set(4, 4, wh6)
    c.set(6, 4, wh6)
    c.set(5, 5, wh5)
    c.set(5, 4, yl4)              # sunny yellow daisy heart
    # Daisy 2 (x=7..9, y=4..6)
    c.set(8, 4, wh6)
    c.set(7, 5, wh6)
    c.set(9, 5, wh5)
    c.set(8, 6, wh5)
    c.set(8, 5, yl5)

    return c.save("mo2k-c20-picnic-basket-s")


# ---------------------------------------------------------------------------
# 10. mo2k-c20-city-welcome-arc (64x32, Form-Class A — OBJECT #2,000 FINALE!)
# Iconic vibrant monumental city-plaza 3D letter landmark sculpture spelling
# bold colorful 'CITY' + crimson heart emblem standing on a crisp 3/4 white
# granite plinth base.
# Strict Form-Class A orthographic 3/4 top-down:
# - Deep 5px parallel horizontal 3/4 top planes (NO trapezoid, NO iso side faces!)
# - Crisp 1px gleaming front-top bevel edge + vertical front face
# - Grounded 3/4 white granite plinth base + commemorative gold plaque + contact shadow
# ---------------------------------------------------------------------------
def make_city_welcome_monument() -> Path:
    c = Canvas(64, 32)
    sh_d, sh_m = P["pavement"][0], P["pavement"][1]
    cw0, cw1, cw2, cw3, cw4, cw5 = P["coolwhite"]
    wh4, wh5, wh6 = P["white"][4], P["white"][5], P["white"][6]

    or0, or1, or2, or3, or4, or5 = P["orange"]
    yl0, yl1, yl2, yl3, yl4, yl5 = P["yellow"]
    tl0, tl1, tl2, tl3, tl4, tl5 = P["teal"]
    bl0, bl1, bl2, bl3, bl4, bl5 = P["blue"]
    rd0, rd1, rd2, rd3, rd4, rd5 = P["red"]
    mp0, mp1, mp2, mp3, mp4, mp5 = P["maple"]
    pk4, pk5 = P["pink"][4], P["pink"][5]
    st2, st4, st5, st6 = P["steel"][2], P["steel"][4], P["steel"][5], P["steel"][6]
    w1, w2, w3 = P["wood"][1], P["wood"][2], P["wood"][3]

    # --- 1. Ground Contact Shadow (x=3..62, y=28..31) ---
    c.rect(4, 29, 61, 30, sh_d)
    c.hline(5, 60, 31, sh_m)
    c.vline(62, 23, 30, sh_d)
    c.vline(61, 22, 30, sh_d)

    # --- 2. Crisp Form-Class A 3/4 White Granite Plinth Base (x=2..60, y=19..29) ---
    # Parallel horizontal rectangle (strictly vertical left/right walls x=2 and x=60: NO trapezoid!)
    # 5px deep 3/4 top granite slab: y=19..23
    c.rect(3, 20, 59, 23, cw5)
    c.hline(2, 60, 19, cw1)       # back edge contour of granite deck
    c.hline(3, 59, 20, wh5)       # upper-deck sunlit band
    # Subtle dressed-granite slab seam ticks on top deck
    for sx in (15, 24, 36, 47):
        c.vline(sx, 20, 23, cw4)
    # 1px gleaming chamfered front edge at y=24
    c.hline(3, 59, 24, wh6)
    # 1px under-bevel shadow eave at y=25
    c.hline(3, 59, 25, cw2)
    # Vertical granite front face at y=26..28 + dark base contour y=29
    c.rect(3, 26, 59, 28, cw4)
    c.hline(3, 59, 28, cw3)
    for sx in (14, 23, 39, 48):
        c.vline(sx, 26, 28, cw2)  # vertical masonry joints
    c.hline(2, 60, 29, cw0)       # bottom grounded contour
    c.vline(2, 20, 28, cw0)       # strict vertical left wall
    c.vline(60, 20, 28, cw0)      # strict vertical right wall

    # Brushed-bronze / gold commemorative city landmark plaque centered on plinth front (x=25..37, y=26..28)
    c.rect(25, 26, 37, 28, w2)
    c.rect(26, 26, 36, 27, yl3)
    c.hline(27, 35, 26, yl5)
    c.set(29, 27, w1)
    c.set(31, 27, w1)
    c.set(33, 27, w1)

    # Cast shadows of the 5 monumental 3D sculptures onto the granite top deck (y=21..23, shifted +1px right)
    for sx0, sx1 in [(6, 15), (17, 23), (27, 33), (39, 45), (50, 57)]:
        c.rect(sx0, 21, sx1, 23, cw3)

    # Helper to paint a vertical 3D block column/slab in pure orthographic 3/4 (5px top + 1px bevel + front)
    def block_34(
        x0: int, x1: int, y_top: int, y_bot: int,
        c_out: tuple, c_top: tuple, c_bevel: tuple, c_front: tuple, c_shade: tuple,
        top_depth: int = 5,
    ) -> None:
        # Outer dark material contour
        c.rect(x0, y_top, x1, y_bot, c_out)
        # 3/4 sunlit top plane (y_top+1 .. y_top+top_depth-1)
        y_edge = y_top + top_depth
        if x1 - x0 >= 2:
            c.rect(x0 + 1, y_top + 1, x1 - 1, y_edge - 1, c_top)
            # 1px gleaming front-top edge
            c.hline(x0 + 1, x1 - 1, y_edge, c_bevel)
            # 1px under-lip eave accent + lit vertical front face
            if y_edge + 1 <= y_bot - 1:
                c.rect(x0 + 1, y_edge + 1, x1 - 1, y_bot - 1, c_front)
                # Subtle lower gradient shading near base for monumental weight
                if y_bot - 2 > y_edge + 1:
                    c.hline(x0 + 1, x1 - 1, y_bot - 2, c_shade)
                    c.hline(x0 + 1, x1 - 1, y_bot - 1, c_shade)

    # =========================================================================
    # LETTER 1: 'C' (x=5..14, y=2..22) — Vibrant Sunset Coral-Orange
    # =========================================================================
    # Full outer C silhouette block first? Let's build C cleanly so top arch, left spine,
    # AND inner lower jaw shelf all have proper 3/4 top planes!
    # Left spine + full top bar (x=5..14, y=2..22)
    block_34(5, 14, 2, 22, or0, or4, or5, or3, or2, top_depth=5)
    # Carve out the open right mouth of 'C' (x=10..14, y=10..15) so top bar front is y=8..9
    # and bottom jaw has its own 3px 3/4 top shelf at y=16..18 + bevel y=19 + front y=20..21!
    c.hline(9, 14, 10, or0)       # under-chin contour of C's upper jaw
    for ry in range(11, 16):
        for rx in range(10, 15):
            # Reveal background or top deck behind C's mouth (y=11..15 is sky above plinth y=19)
            c.set(rx, ry, T)
    c.vline(9, 10, 16, or0)       # inner vertical wall of C spine
    # Lower jaw of 'C' (x=9..14, y=16..22) with visible 3/4 sunlit inner top shelf!
    c.hline(10, 14, 16, or0)
    c.vline(14, 16, 22, or0)
    c.rect(10, 17, 13, 18, or4)   # sunlit 3/4 inner shelf of C's lower arm!
    c.hline(10, 13, 19, or5)      # gleaming front bevel of lower arm
    c.rect(9, 20, 13, 21, or3)    # seamless front face merging with left spine
    c.hline(6, 13, 21, or2)
    # Rounded outer corners on C for sculptural polish
    c.set(5, 2, T)
    c.set(6, 2, or0)
    c.set(5, 3, or0)
    c.set(5, 22, T)
    c.set(6, 22, or0)

    # =========================================================================
    # LETTER 2: 'I' (x=16..22, y=2..22) — Vibrant Sunny Gold Pillar
    # =========================================================================
    block_34(16, 22, 2, 22, yl0, yl4, yl5, yl3, yl2, top_depth=5)
    # Subtle bright specular highlight down left front edge of pillar
    c.vline(17, 8, 19, yl4)

    # =========================================================================
    # LETTER 3: 'T' (x=24..34, y=2..22) — Vibrant Emerald-Teal
    # =========================================================================
    # Central vertical stem first (x=27..31, y=7..22)
    c.rect(27, 7, 31, 22, tl0)
    c.rect(28, 8, 30, 21, tl3)
    c.hline(28, 30, 20, tl2)
    c.hline(28, 30, 21, tl2)
    # Top crossbar of 'T' (x=24..34, y=2..10) with 5px 3/4 top surface (y=3..6) + bevel (y=7) + front (y=8..9)
    c.rect(24, 2, 34, 10, tl0)
    c.rect(25, 3, 33, 6, tl4)     # 4px inner + contour = 5px deep 3/4 top surface!
    c.hline(25, 33, 3, tl5)       # sunlit back-top highlight
    c.hline(25, 33, 7, tl5)       # gleaming 1px front bevel
    c.rect(25, 8, 33, 9, tl3)     # crossbar front elevation
    # Seamlessly merge crossbar front into central stem (x=28..30, y=10..11)
    c.hline(28, 30, 10, tl2)      # 1px under-crossbar cast shadow on stem!
    c.vline(28, 11, 19, tl4)

    # =========================================================================
    # LETTER 4: 'Y' (x=36..46, y=2..22) — Vibrant Cobalt-Sky Blue
    # =========================================================================
    # Central lower stem (x=39..43, y=12..22)
    c.rect(39, 12, 43, 22, bl0)
    c.rect(40, 13, 42, 21, bl3)
    c.hline(40, 42, 20, bl2)
    c.hline(40, 42, 21, bl2)
    # Sculpted 3/4 V-arms & continuous V-shaped 3/4 top plane (y=2..9):
    # Outer back-top contour with a true V-notch at center x=41
    c.hline(36, 39, 2, bl0)
    c.hline(43, 46, 2, bl0)
    c.set(40, 3, bl0)
    c.set(42, 3, bl0)
    c.set(41, 4, bl0)
    # Vertical outer arm contours (x=36 and x=46, y=2..9)
    c.vline(36, 2, 9, bl0)
    c.vline(46, 2, 9, bl0)
    # Continuous 5px-deep 3/4 sunlit top surface across both arms & V-saddle!
    for y_t, spans in [
        (3, [(37, 39), (43, 45)]),
        (4, [(37, 40), (42, 45)]),
        (5, [(37, 45)]),
        (6, [(37, 45)]),
        (7, [(40, 42)]),
        (8, [(41, 41)]),
    ]:
        for sx0, sx1 in spans:
            c.hline(sx0, sx1, y_t, bl4)
    c.hline(37, 39, 3, bl5)
    c.hline(43, 45, 3, bl5)
    # Gleaming 1px front V-bevel dipping smoothly into the center V-crotch!
    c.hline(37, 39, 7, bl5)
    c.hline(43, 45, 7, bl5)
    c.set(40, 8, bl5)
    c.set(42, 8, bl5)
    c.set(41, 9, bl5)
    # Front elevation of Y arms converging smoothly into central stem (y=8..13)
    for ry, fx0, fx1 in [
        (8, 37, 39), (8, 43, 45),
        (9, 37, 40), (9, 42, 45),
        (10, 38, 44),
        (11, 39, 43),
        (12, 40, 42),
    ]:
        c.hline(fx0, fx1, ry, bl3)
    c.set(37, 10, bl0)
    c.set(45, 10, bl0)
    c.set(38, 11, bl0)
    c.set(44, 11, bl0)
    c.vline(40, 11, 19, bl4)

    # =========================================================================
    # EMBLEM 5: Sculpted 3D Crimson HEART '<3' on Brushed-Steel Pedestal (x=48..58, y=3..22)
    # =========================================================================
    # Brushed steel mounting pedestal block anchoring the heart point onto the plinth (x=50..56, y=19..22)
    c.rect(50, 19, 56, 22, cw0)
    c.hline(51, 55, 19, st6)      # pedestal 3/4 top lip
    c.rect(51, 20, 55, 21, st4)

    # Sculpted 3D Heart (x=48..58, y=3..20):
    # Plump 5px deep 3/4 double-lobed top surface (y=3..7) + gleaming bevel (y=8..9) + bold crimson front!
    heart_rows = [
        (3, [(49, 52), (54, 57)]),
        (4, [(48, 52), (54, 58)]),
        (5, [(48, 58)]),
        (6, [(48, 58)]),
        (7, [(48, 58)]),
        (8, [(48, 58)]),
        (9, [(48, 58)]),
        (10, [(48, 58)]),
        (11, [(48, 58)]),
        (12, [(49, 57)]),
        (13, [(49, 57)]),
        (14, [(50, 56)]),
        (15, [(50, 56)]),
        (16, [(51, 55)]),
        (17, [(51, 55)]),
        (18, [(52, 54)]),
        (19, [(53, 53)]),
    ]
    # Draw outer contour first
    for hy, spans in heart_rows:
        for hx0, hx1 in spans:
            c.hline(hx0, hx1, hy, mp0)
    # Fill 3/4 sunlit double-dome top plane of Heart (y=4..7) with distinct center cleft at (53,5)
    c.hline(49, 51, 4, rd4)
    c.hline(55, 57, 4, rd4)
    for hy in (5, 6, 7):
        c.hline(49, 57, hy, rd4)
    c.set(53, 5, mp0)             # crisp top center cleft between twin heart lobes!
    c.set(53, 6, mp2)
    c.set(50, 5, pk5)             # gleaming specular highlight on left heart dome!
    c.set(51, 5, rd5)
    c.set(55, 5, rd5)
    # Gleaming front-heart rim bevel along y=8 (dipping at center cleft x=53)
    c.hline(49, 52, 8, pk5)
    c.set(53, 8, rd4)
    c.hline(54, 57, 8, rd5)
    c.set(53, 9, pk5)
    # Rich crimson sculpted front face of Heart (y=9..18)
    front_spans = [
        (9, 49, 57, rd3),
        (10, 49, 57, rd3),
        (11, 49, 57, rd3),
        (12, 50, 56, mp4),
        (13, 50, 56, mp3),
        (14, 51, 55, mp3),
        (15, 51, 55, mp3),
        (16, 52, 54, mp2),
        (17, 52, 54, mp2),
        (18, 53, 53, mp2),
    ]
    for hy, fx0, fx1, fcol in front_spans:
        c.hline(fx0, fx1, hy, fcol)
    c.set(53, 9, pk5)             # preserve center cleft bevel sparkle
    # Left front highlight & right edge shade on Heart front
    c.vline(50, 9, 12, rd4)
    c.vline(56, 10, 12, mp2)

    # Warm architectural plaza uplight dots recessed in granite deck in front of each sculpture (y=23)
    for lx in (9, 19, 29, 41, 53):
        c.set(lx, 23, yl5)

    return c.save("mo2k-c20-city-welcome-arc")


# ---------------------------------------------------------------------------
# Labeled 4x Nearest-Neighbor QA Contact Sheet Generator
# ---------------------------------------------------------------------------
SPRITE_SPECS = [
    ("mo2k-c20-fallen-leaves-p", "32x16 (2x1)", "Class C", "Autumn ginkgo/maple mound + bamboo broom"),
    ("mo2k-c20-snow-pile-shovel", "32x16 (2x1)", "Class C", "Snow mound + 3 snow-ducks + yellow duck maker"),
    ("mo2k-c20-sakura-petals-b", "32x16 (2x1)", "Class C", "Sakura petals drifting on sky-reflecting puddle"),
    ("mo2k-c20-pigeon-flock-pk", "32x16 (2x1)", "Class C", "3 urban pigeons pecking crumbs + bakery bag"),
    ("mo2k-c20-chalk-hopscotch", "32x32 (2x2)", "Class C", "Pastel chalk hopscotch + doodles + chalk box"),
    ("mo2k-c20-skateboard-bag", "32x16 (2x1)", "Class C", "Graphic skateboard (teal wheels) + bag + drink"),
    ("mo2k-c20-flower-bouquet-b", "32x16 (2x1)", "Class C", "Red tulip bouquet + boutique bag + 2 coffees"),
    ("mo2k-c20-lost-umbrella-st", "32x32 (2x2)", "Class C", "Yellow rain boots + sky-blue umbrella + coat"),
    ("mo2k-c20-picnic-basket-s", "32x16 (2x1)", "Class C", "Wicker hamper + baguette + gingham + grapes"),
    ("mo2k-c20-city-welcome-arc", "64x32 (4x2)", "Class A", "#2,000 FINALE! 3D 'CITY <3' granite monument"),
]


def build_preview_4x() -> Path:
    cols = 2
    card_w, card_h = 380, 210
    pad = 16
    header_h = 54
    rows = (len(SPRITE_SPECS) + cols - 1) // cols
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 12),
        "MODERN OBJECTS 2000 -- BATCH #200/200 FINALE: c20_urban_nature_life / c20_b10 (4x NN + 1x)",
        fill=(248, 236, 160, 255),
        font=font,
    )
    draw.text(
        (pad, 30),
        "Palette: fable-city.json (pv=0) | Binary Alpha (av=0) | Pure Black #000000: 0px | 10/10 Sprites",
        fill=(164, 220, 192, 255),
        font=font,
    )

    for idx, (name, dim_label, fclass, desc) in enumerate(SPRITE_SPECS):
        r = idx // cols
        col_i = idx % cols
        cx = pad + col_i * (card_w + pad)
        cy = header_h + pad + r * (card_h + pad)

        is_finale = idx == 9
        border_col = (236, 208, 96, 255) if is_finale else (84, 88, 112, 255)
        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(42, 40, 56, 255), outline=border_col, width=2 if is_finale else 1)

        # Dual checker stage (left medium-dark street tone, right medium-light plaza stone tone)
        stage_x, stage_y = cx + 12, cy + 46
        stage_w, stage_h = card_w - 24, 148
        for sy in range(stage_y, stage_y + stage_h, 8):
            for sx in range(stage_x, stage_x + stage_w, 8):
                on_light_side = (sx - stage_x) >= (stage_w - 76)
                even = ((sx // 8) + (sy // 8)) % 2 == 0
                if on_light_side:
                    bg = (158, 152, 160, 255) if even else (142, 136, 146, 255)
                else:
                    bg = (68, 66, 82, 255) if even else (58, 56, 72, 255)
                draw.rectangle([sx, sy, min(sx + 7, stage_x + stage_w), min(sy + 7, stage_y + stage_h)], fill=bg)

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        up4 = sprite.resize((sprite.width * 4, sprite.height * 4), Image.Resampling.NEAREST)

        # Paste 4x sprite centered on left dark stage
        px4 = stage_x + ((stage_w - 76) - up4.width) // 2
        py4 = stage_y + (stage_h - up4.height) // 2
        sheet.alpha_composite(up4, (px4, py4))

        # Paste 1x actual-size sprite centered on right light plaza strip
        px1 = stage_x + (stage_w - 76) + (76 - sprite.width) // 2
        py1 = stage_y + (stage_h - sprite.height) // 2
        sheet.alpha_composite(sprite, (px1, py1))
        draw.text((stage_x + stage_w - 64, stage_y + 4), "1x light", fill=(42, 38, 64, 255), font=font)
        draw.text((stage_x + 6, stage_y + 4), "4x", fill=(180, 176, 190, 255), font=font)

        title_col = (248, 236, 160, 255) if is_finale else (242, 238, 234, 255)
        draw.text((cx + 10, cy + 8), f"#{idx + 1:02d} {name}  [{dim_label} · {fclass}]", fill=title_col, font=font)
        draw.text((cx + 10, cy + 25), desc, fill=(196, 202, 214, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    builders = [
        make_fallen_leaves,
        make_snow_pile_ducks,
        make_sakura_puddle,
        make_pigeon_flock,
        make_chalk_hopscotch,
        make_skateboard_bag,
        make_flower_bouquet,
        make_rainy_entryway,
        make_picnic_basket,
        make_city_welcome_monument,
    ]
    for fn in builders:
        out = fn()
        im = Image.open(out)
        print(f"Generated {out.name}: {im.width}x{im.height}px")
    preview = build_preview_4x()
    print(f"Generated QA sheet: {preview}")


if __name__ == "__main__":
    main()
