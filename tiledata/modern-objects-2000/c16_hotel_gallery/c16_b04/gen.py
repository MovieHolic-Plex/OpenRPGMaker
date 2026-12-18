#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c16_b04 (웨딩홀·채플·야외결혼식 세레모니 10종).

Blank-slate 1-Pass object-gen-v2 pixel art generator.
- Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha: strictly 0 or 255 (av=0)
- Zero pure black (#000000 = 0px)
- Form-Class A / C 3/4 orthographic physical depth
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp = []
        for h in hexes:
            rgb = (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append(rgb)
        out[name] = ramp
    return out


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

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
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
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

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def rose_bud(self, cx: int, cy: int, kind: str = "white", size: int = 2) -> None:
        """Hand-clustered 3D pixel rose blossom (not a flat dot)."""
        if kind == "pink":
            dark, mid, lit, core = R["pink"][2], R["pink"][3], R["pink"][5], R["pink"][1]
        elif kind == "blush":
            dark, mid, lit, core = R["pink"][3], R["pink"][4], R["pink"][5], R["pink"][2]
        elif kind == "cream":
            dark, mid, lit, core = R["cream"][3], R["cream"][5], R["cream"][6], R["yellow"][3]
        elif kind == "red":
            dark, mid, lit, core = R["red"][2], R["red"][3], R["red"][5], R["red"][1]
        elif kind == "yellow":
            dark, mid, lit, core = R["orange"][3], R["yellow"][4], R["yellow"][5], R["orange"][2]
        elif kind == "blue":
            dark, mid, lit, core = R["coolwhite"][2], R["coolwhite"][4], R["coolwhite"][5], R["glass"][4]
        else:  # white
            dark, mid, lit, core = R["white"][3], R["white"][5], R["white"][6], R["cream"][4]

        if size == 1:
            self.set(cx, cy, lit)
            self.set(cx + 1, cy, mid)
            self.set(cx, cy + 1, mid)
            self.set(cx + 1, cy + 1, dark)
            return

        # 3x3 / 4x3 petal cluster with top-left highlight and curled core
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 2:
                    self.set(cx + dx, cy + dy, mid)
        self.set(cx - 1, cy - 1, lit)
        self.set(cx, cy - 1, lit)
        self.set(cx - 1, cy, lit)
        self.set(cx, cy, core)
        self.set(cx + 1, cy + 1, dark)
        self.set(cx, cy + 1, dark)
        if size >= 3:
            self.set(cx - 2, cy, mid)
            self.set(cx + 2, cy, dark)
            self.set(cx, cy - 2, lit)
            self.set(cx + 1, cy - 1, mid)

    def leaf_sprig(self, cx: int, cy: int, dx: int, dy: int, tone: str = "midori") -> None:
        ramp = R[tone]
        self.set(cx, cy, ramp[2])
        self.set(cx + dx, cy + dy, ramp[4])
        self.set(cx + dx * 2, cy + dy, ramp[3])
        self.set(cx + dx, cy, ramp[1])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c16-wedding-arch-fl (4x3 = 64x48, Class C)
#    Romantic white-and-blush rose floral wedding ceremony arch draped with
#    sheer ivory chiffon fabric on slender gold pillars
# ---------------------------------------------------------------------------
def gen_wedding_arch_fl() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sh_d, sh_l = R["pavement"][1], R["pavement"][2]
    g0, g1, g2, g3, g4, g5 = R["yellow"]

    # Ground shadows under left & right plinths + faint arch cast shadow
    c.ellipse_fill(13, 44.5, 8.5, 2.4, sh_d)
    c.ellipse_fill(52, 44.5, 8.5, 2.4, sh_d)
    for x in range(18, 48):
        c.set_if_empty(x, 45, sh_l)

    # Scattered white & blush petals on virgin road floor near pillar bases
    for px, py, col in [
        (6, 45, R["pink"][5]), (19, 44, R["white"][6]), (22, 45, R["pink"][4]),
        (42, 45, R["white"][5]), (45, 43, R["pink"][5]), (58, 45, R["white"][6]),
        (16, 46, R["pink"][5]), (48, 46, R["cream"][5]),
    ]:
        c.set(px, py, col)

    # 3/4 Gold Plinth Bases (Left cx=12, Right cx=51) with elliptical top plates
    for bx in (12, 51):
        # Lower base riser
        c.rect(bx - 6, 42, bx + 6, 44, g1)
        c.hline(bx - 6, bx + 6, 44, g0)
        c.rect(bx - 5, 42, bx + 2, 43, g3)
        # 3/4 Top slab of plinth (3px deep)
        c.rect(bx - 6, 39, bx + 6, 41, g4)
        c.hline(bx - 6, bx + 6, 39, g2)
        c.hline(bx - 5, bx + 4, 40, g5)
        c.hline(bx - 6, bx + 6, 41, g3)
        c.vline(bx - 6, 39, 44, g1)
        c.vline(bx + 6, 39, 44, g0)

    # Dual-rod 3/4 Gold Arch Frame (Back rod offset (dx=-2, dy=-2) darker brass, Front rod bright gold)
    cx_arch, cy_arch = 31.5, 21.0
    rx_o, ry_o = 21.0, 17.5

    # Draw Back arch wire/tube first (gives open-cage 3/4 physical depth!)
    for deg in range(180, 361):
        rad = math.radians(deg)
        bx = int(round(cx_arch - 1.5 + rx_o * math.cos(rad)))
        by = int(round(cy_arch - 1.5 + ry_o * math.sin(rad)))
        c.set(bx, by, g1)
        c.set(bx, by + 1, g2)
        # Inner lattice ring of back arch
        ix = int(round(cx_arch - 1.5 + (rx_o - 2.5) * math.cos(rad)))
        iy = int(round(cy_arch - 1.5 + (ry_o - 2.5) * math.sin(rad)))
        c.set(ix, iy, g1)

    # Back vertical pillars
    for px in (9, 49):
        c.vline(px, 19, 39, g1)
        c.vline(px + 1, 19, 39, g2)

    # Horizontal cross-struts linking back & front pillars (3/4 cage rungs)
    for ry_rung in (22, 28, 34):
        c.hline(9, 13, ry_rung, g2)
        c.hline(49, 53, ry_rung, g2)

    # Sheer Ivory Chiffon Swag Draping across upper right brow & trailing down both pillars
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    k1, k2, k3, k4, k5 = R["kinari"][1:6]

    # Upper catenary chiffon swag from top-center (x=22) gracefully swooping to right shoulder (x=52)
    for x in range(21, 52):
        t = (x - 21) / 30.0
        sag = int(round(4.5 * math.sin(t * math.pi)))
        rad = math.acos(max(-1.0, min(1.0, (x - cx_arch) / rx_o)))
        arch_y = int(round(cy_arch - ry_o * math.sin(rad)))
        y_top = arch_y + 1
        y_bot = arch_y + 5 + sag
        for y in range(y_top, y_bot + 1):
            fold = (y - y_top + x // 3) % 4
            col = w6 if fold == 0 else (w5 if fold == 1 else (k5 if fold == 2 else w3))
            if y == y_bot:
                col = w2
            c.set(x, y, col)

    # Left chiffon swag from left shoulder up toward crown
    for x in range(13, 25):
        t = (x - 13) / 12.0
        sag = int(round(3.0 * math.sin(t * math.pi)))
        y_top = int(round(15 - 8 * t))
        y_bot = y_top + 4 + sag
        for y in range(y_top, y_bot + 1):
            col = w5 if (x + y) % 3 != 0 else k4
            c.set(x, y, col)

    # Front Gold Arch Pillar Tubes (bright 3px cylindrical gold tubing)
    for deg in range(180, 361):
        rad = math.radians(deg)
        fx = int(round(cx_arch + rx_o * math.cos(rad)))
        fy = int(round(cy_arch + ry_o * math.sin(rad)))
        c.set(fx, fy - 1, g2)
        c.set(fx, fy, g5)
        c.set(fx, fy + 1, g3)

    for px in (12, 51):
        c.vline(px - 1, 20, 39, g2)
        c.vline(px, 20, 39, g5)
        c.vline(px + 1, 20, 39, g3)

    # Flowing Chiffon Curtain Drops swagged along outer side of pillars so slender gold pillar tubes stay visible!
    for side, sx_gold, sx_drape in ((-1, 12, 9), (1, 51, 54)):
        for y in range(18, 41):
            waist = 1.3 if 26 <= y <= 28 else (2.4 if y > 28 else 2.2)
            x0 = int(round(sx_drape - waist))
            x1 = int(round(sx_drape + waist))
            for x in range(x0, x1 + 1):
                pleat = (x - x0) % 3
                if x == x0 or x == x1:
                    col = w3
                elif pleat == 0:
                    col = w6
                elif pleat == 1:
                    col = k5
                else:
                    col = w4
                c.set(x, y, col)
        # Re-expose front inner gold arch rod alongside the gathered chiffon!
        c.vline(sx_gold - side, 20, 39, g5 if side == -1 else g4)
        c.vline(sx_gold, 20, 39, g3)
        # Gold silk tie-back sash bow wrapping chiffon to gold pillar at y=27
        bx0 = min(sx_gold, sx_drape) - 1
        bx1 = max(sx_gold, sx_drape) + 1
        c.hline(bx0, bx1, 27, g4)
        c.hline(bx0, bx1, 28, g2)
        c.set(sx_drape, 27, g5)

    # Lush Cascading Floral Garlands (Left shoulder majestic cascade + top arch crest + right accent)
    # 1) Dense dark eucalyptus & ruscus foliage bed first (never flat lollipop!)
    foliage_zones = [
        # Left upper shoulder & cascade
        (11, 19, 5), (13, 14, 5), (16, 10, 5), (20, 7, 5), (25, 5, 5),
        (30, 4, 4), (35, 5, 4), (10, 23, 4), (11, 27, 3),
        # Right shoulder floral bouquet
        (46, 9, 4), (50, 13, 5), (52, 18, 5), (53, 22, 4),
        # Base floral clusters on plinths
        (14, 39, 3), (49, 39, 3),
    ]
    for fx, fy, fr in foliage_zones:
        for dy in range(-fr, fr + 1):
            for dx in range(-fr - 1, fr + 2):
                if dx * dx + dy * dy <= fr * fr + ((dx * 7 + dy * 11) % 3):
                    tone = R["midori"][1] if dy > 0 or dx > 1 else R["midori"][3]
                    if (dx + dy) % 3 == 0:
                        tone = R["foliage"][2]
                    c.set(fx + dx, fy + dy, tone)

    # Trailing eucalyptus & ivy tendrils hanging gracefully inside arch
    for tx, ty_s, length in [(15, 16, 7), (19, 12, 6), (24, 9, 5), (48, 15, 6), (55, 21, 6)]:
        for i in range(length):
            ox = tx + ((i % 2) if tx > 32 else -(i % 2))
            c.set(ox, ty_s + i, R["midori"][3 if i % 2 == 0 else 5])
            if i % 2 == 1:
                c.set(ox + 1, ty_s + i, R["midori"][2])

    # 2) Sculpted Multi-size White, Blush, Pink & Champagne Roses layered on top
    roses = [
        # Crown & Left lush garland
        (29, 4, "white", 3), (24, 5, "blush", 3), (20, 7, "white", 3),
        (16, 10, "pink", 3), (13, 14, "cream", 3), (11, 18, "white", 3),
        (14, 17, "blush", 2), (10, 22, "pink", 2), (12, 25, "white", 2),
        (18, 10, "cream", 2), (22, 6, "white", 2), (27, 6, "pink", 2),
        (33, 4, "cream", 2), (36, 6, "blush", 2), (11, 28, "blush", 1),
        # Right romantic asymmetric bouquet
        (45, 9, "white", 2), (49, 12, "blush", 3), (52, 16, "white", 3),
        (50, 19, "pink", 2), (53, 21, "cream", 2), (52, 24, "white", 1),
        # Plinth base floral accents
        (15, 38, "white", 2), (12, 39, "blush", 2),
        (49, 38, "white", 2), (52, 39, "pink", 2),
    ]
    for rx, ry, kind, sz in roses:
        c.rose_bud(rx, ry, kind, sz)

    # Baby's breath (안개꽃) pearl highlights sparkling around foliage edges
    for bx, by in [
        (8, 16), (7, 20), (16, 5), (21, 3), (31, 2), (38, 4),
        (47, 7), (55, 14), (56, 19), (16, 21), (47, 17),
    ]:
        c.set(bx, by, R["white"][6])

    return c


# ---------------------------------------------------------------------------
# 2. mo2k-c16-wedding-pulpit (2x2 = 32x32, Class A)
#    Elegant white-and-acrylic wedding officiant lectern decorated with a
#    cascading white orchid bouquet and slender gooseneck microphone
# ---------------------------------------------------------------------------
def gen_wedding_pulpit() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    cw1, cw2, cw3, cw4, cw5 = R["coolwhite"][1:6]
    g1, g2, g3, g4, g5 = R["yellow"][1:6]
    gl3, gl4, gl5, gl6 = R["glass"][3:7]

    # Right-bottom opaque ground shadow
    c.rect(7, 29, 27, 30, R["pavement"][1])
    c.rect(25, 27, 28, 29, R["pavement"][2])

    # Stepped Plinth Base (y=24..29, strict horizontal/vertical Class A base)
    # Lower marble/gold step
    c.rect(6, 27, 25, 29, w2)
    c.hline(6, 25, 29, w0)
    c.hline(7, 24, 27, g4)  # gold trim strip
    c.vline(6, 26, 29, w1)
    c.vline(25, 26, 29, w0)
    # 3/4 Top step of plinth (y=24..26 = 3px deep 3/4 top face)
    c.rect(7, 24, 24, 26, w5)
    c.hline(7, 24, 24, w3)
    c.hline(8, 23, 25, w6)
    c.hline(7, 24, 26, w4)

    # Clear-Acrylic & Pearl-White Fluted Pedestal Column (x=9..22, y=12..24)
    # Outer clear acrylic wings (x=9..11 and x=20..22) with refractive glass highlights
    c.rect(9, 12, 11, 24, gl5)
    c.vline(9, 12, 24, cw2)
    c.vline(10, 13, 23, gl6)
    c.vline(11, 12, 24, gl4)

    c.rect(20, 12, 22, 24, gl4)
    c.vline(20, 12, 24, gl5)
    c.vline(21, 13, 23, gl6)
    c.vline(22, 12, 24, cw1)

    # Central satin-white fluted core column (x=12..19, y=12..24) with gold emblem
    c.rect(12, 12, 19, 24, w5)
    c.vline(12, 12, 24, g3)
    c.vline(19, 12, 24, g2)
    c.vline(14, 13, 23, w4)
    c.vline(17, 13, 23, w3)
    c.vline(13, 13, 23, w6)

    # Class-A Lectern Top Reading Box (x=5..26, y=4..12)
    # 7px deep rectangular 3/4 top reading surface (y=4..10) + 1px front lip (y=11) + 1px eave shadow (y=12)
    c.rect(5, 4, 26, 10, w5)
    c.box_outline(5, 4, 26, 10, cw1)
    c.hline(6, 25, 4, g3)      # brushed gold back rail
    c.hline(6, 25, 5, w6)
    c.hline(5, 26, 10, g4)     # 1px gold/white book-stop lip
    # Front vertical fascia of desk box (y=11..12) + under-eave shadow (y=13)
    c.hline(5, 26, 11, w4)
    c.hline(6, 25, 11, w6)
    c.hline(5, 26, 12, cw2)
    c.vline(5, 4, 12, cw1)
    c.vline(26, 4, 12, cw1)
    c.hline(8, 23, 13, cw1)    # crisp 1px eave shadow on column beneath lectern overhang

    # Open Officiant Vow Binder on 3/4 Reading Top (x=8..21, y=5..9)
    c.rect(8, 5, 21, 9, R["kinari"][2])  # leather cover edge
    c.rect(9, 5, 14, 8, w6)              # left page
    c.rect(16, 5, 20, 8, R["cream"][6])  # right page
    c.vline(15, 5, 9, R["kinari"][1])    # spine crease
    # Vow text lines & pink ribbon bookmark
    c.hline(10, 13, 6, cw2)
    c.hline(10, 13, 7, cw3)
    c.hline(17, 19, 6, cw2)
    c.hline(17, 19, 7, cw3)
    c.vline(15, 8, 10, R["pink"][3])

    # Slender Gooseneck Microphone curving up from top-right (x=22..24, y=1..5)
    c.set(22, 5, R["kuro"][2])
    c.vline(23, 2, 4, R["steel"][3])
    c.set(22, 1, R["steel"][4])
    c.set(21, 1, R["kuro"][1])  # mic capsule
    c.set(20, 1, R["kuro"][2])

    # Cascading White Phalaenopsis Orchid Bouquet & Eucalyptus on Front Apron (x=8..23, y=11..23)
    # Lush dark-sage foliage backing
    for fx, fy in [
        (11, 13), (13, 12), (18, 12), (20, 13), (10, 15), (21, 15),
        (12, 16), (19, 16), (14, 18), (17, 18), (15, 20), (16, 22),
    ]:
        c.set(fx, fy, R["midori"][2])
        c.set(fx + 1, fy, R["midori"][4])
        c.set(fx, fy + 1, R["foliage"][2])

    # White Orchid blossoms cascading in graceful V-waterfall (y=11..21)
    orchids = [
        (12, 12), (16, 12), (19, 13),
        (14, 15), (17, 15),
        (15, 18), (16, 20),
    ]
    for ox, oy in orchids:
        c.set(ox - 1, oy, w6)
        c.set(ox + 1, oy, w6)
        c.set(ox, oy - 1, w6)
        c.set(ox, oy + 1, w5)
        c.set(ox, oy, R["pink"][4] if (ox + oy) % 2 == 0 else g4)  # orchid lip

    # Flowing sheer white silk ribbon tail below orchids
    c.vline(14, 18, 22, w5)
    c.vline(17, 18, 21, R["cream"][5])

    return c


# ---------------------------------------------------------------------------
# 3. mo2k-c16-virgin-road-fl (2x2 = 32x32, Class C)
#    Pair of crystal-and-gold aisle pedestals topped with lush white hydrangea
#    globes and glowing glass pillar candles
# ---------------------------------------------------------------------------
def gen_virgin_road_fl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    g0, g1, g2, g3, g4, g5 = R["yellow"]
    w2, w3, w4, w5, w6 = R["white"][2:7]
    gl3, gl4, gl5, gl6 = R["glass"][3:7]

    # Opaque floor shadows (staggered 3/4 pair + floor candles)
    c.rect(3, 27, 15, 29, R["pavement"][1])
    c.rect(16, 29, 30, 30, R["pavement"][1])

    def draw_gold_crystal_stand(x0: int, y_top: int, y_bot: int) -> None:
        """Open 4-pillar Class-C geometric brass stand with 3/4 back/front leg offset & crystal drops."""
        # Back legs & back top/bottom bars (offset +1px up, darker brass)
        c.vline(x0 + 2, y_top - 1, y_bot - 2, g1)
        c.vline(x0 + 8, y_top - 1, y_bot - 2, g1)
        c.hline(x0 + 2, x0 + 8, y_bot - 2, g1)
        # Base plate rim
        c.hline(x0, x0 + 9, y_bot, g2)
        c.hline(x0 + 1, x0 + 8, y_bot - 1, g4)
        # Hanging crystal prism strands inside open frame
        for cx_s, len_s in ((x0 + 3, 5), (x0 + 5, 7), (x0 + 7, 5)):
            for dy in range(1, len_s):
                c.set(cx_s, y_top + dy, gl6 if dy % 2 == 1 else cw_crystal)
        # Front vertical legs & top tray rim (bright polished gold)
        c.vline(x0 + 1, y_top, y_bot, g5)
        c.vline(x0 + 9, y_top, y_bot, g3)
        c.hline(x0, x0 + 9, y_top, g4)
        c.hline(x0 + 1, x0 + 8, y_top + 1, g2)

    cw_crystal = R["coolwhite"][4]

    # Left Pedestal (taller/further back: x=2..11, y=12..27)
    draw_gold_crystal_stand(2, 12, 27)
    # Right Pedestal (staggered 2px forward/lower for 3/4 aisle rhythm: x=17..26, y=14..29)
    draw_gold_crystal_stand(17, 14, 29)

    def draw_hydrangea_globe(cx: int, cy: int, rx: int, ry: int) -> None:
        """Lush 3D hydrangea & white rose floral globe with cascading greenery."""
        # Trailing eucalyptus leaves at collar
        for dx in range(-rx, rx + 1):
            if abs(dx) % 2 == 0:
                c.set(cx + dx, cy + ry, R["midori"][2])
                c.set(cx + dx, cy + ry + 1, R["midori"][4])
        c.set(cx - rx - 1, cy + ry - 1, R["midori"][3])
        c.set(cx + rx + 1, cy + ry - 1, R["midori"][2])

        # Hydrangea dome body
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx * dx) / (rx * rx + 0.5) + (dy * dy) / (ry * ry + 0.5) <= 1.05:
                    # 2x2 floret texture with top-left illumination
                    floret = ((dx * 3 + dy * 5) % 5)
                    if dx + dy < -2:
                        col = w6 if floret != 0 else R["coolwhite"][5]
                    elif dx + dy > 3:
                        col = R["coolwhite"][2] if floret % 2 == 0 else w3
                    else:
                        col = w5 if floret < 3 else (R["pink"][5] if floret == 3 else R["coolwhite"][4])
                    c.set(cx + dx, cy + dy, col)

        # Accent roses nestled in hydrangea globe
        c.rose_bud(cx - 2, cy - 1, "white", 2)
        c.rose_bud(cx + 2, cy + 1, "blush", 2)
        c.rose_bud(cx, cy - 2, "cream", 1)

    draw_hydrangea_globe(7, 7, 5, 5)
    draw_hydrangea_globe(22, 9, 5, 5)

    # Glowing Glass Hurricane Pillar Candles at aisle floor (x=11..15, y=20..29 and x=26..30, y=22..30)
    for hx, hy_b, ch in ((11, 28, 8), (26, 30, 7)):
        hy_t = hy_b - ch
        # Hurricane glass cylinder walls & 3/4 elliptical top rim
        c.rect(hx, hy_t + 1, hx + 4, hy_b, gl4)
        c.vline(hx, hy_t + 1, hy_b, gl5)
        c.vline(hx + 4, hy_t + 1, hy_b, gl3)
        c.hline(hx + 1, hx + 3, hy_t, gl6)      # top back glass rim
        c.hline(hx + 1, hx + 3, hy_t + 1, gl5)  # top front glass rim
        c.hline(hx, hx + 4, hy_b, g3)           # gold candle coaster base
        # Ivory wax pillar inside glass
        c.rect(hx + 1, hy_t + 4, hx + 3, hy_b - 1, R["cream"][5])
        c.vline(hx + 1, hy_t + 4, hy_b - 1, R["cream"][6])
        # Warm glowing flame
        c.set(hx + 2, hy_t + 2, R["yellow"][5])
        c.set(hx + 2, hy_t + 3, R["orange"][4])

    return c


# ---------------------------------------------------------------------------
# 4. mo2k-c16-wedding-cake-5t (2x3 = 32x48, Class C)
#    Tall ornate 5-tier ivory fondant wedding cake trimmed with delicate pastel
#    sugar roses resting on a white-draped cake table
# ---------------------------------------------------------------------------
def gen_wedding_cake_5t() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    cr2, cr3, cr4, cr5, cr6 = R["cream"][2:7]
    k1, k2, k3, k4, k5 = R["kinari"][1:6]
    g2, g3, g4, g5 = R["yellow"][2:6]

    # Ground shadow under circular draped cake table
    c.ellipse_fill(16.0, 45.0, 13.0, 2.5, R["pavement"][1])

    # White-Draped Circular Cake Pedestal Table (y=31..45)
    # Pleated floor-length satin skirt (x=4..27, y=34..45)
    for y in range(34, 46):
        half_w = 11 + (1 if y >= 40 else 0)
        for x in range(16 - half_w, 16 + half_w):
            dx = x - 16
            # Cylindrical shading + soft vertical pleats
            pleat = (x + (y // 5)) % 4
            if dx < -8 or dx > 8:
                col = w1 if dx > 0 else w2
            elif pleat == 0:
                col = w6 if dx <= 2 else w4
            elif pleat == 1:
                col = w5 if dx <= 3 else w3
            elif pleat == 2:
                col = k5 if dx <= 0 else w2
            else:
                col = w4 if dx <= 0 else w1
            # Scalloped bottom hem
            if y == 45 and (x % 3 == 0):
                continue
            if y == 44 and (x % 3 != 0):
                col = w2 if dx <= 0 else w1
            c.set(x, y, col)

    # 3/4 Elliptical Tabletop of Cake Stand (cx=15.5, cy=34.0, rx=12, ry=3.8 -> 7px deep ellipse!)
    c.ellipse_fill(15.5, 34.2, 12.2, 3.8, w2)
    c.ellipse_fill(15.5, 33.6, 11.8, 3.4, w5)
    c.ellipse_fill(15.2, 33.3, 10.5, 2.7, w6)

    # Marble & Brushed-Gold Cake Turntable Plinth (cx=15.5, y=31..35)
    c.ellipse_fill(15.5, 33.4, 9.8, 2.6, g2)
    c.ellipse_fill(15.5, 32.6, 9.8, 2.4, g4)
    c.ellipse_fill(15.5, 32.2, 9.2, 2.1, R["coolwhite"][4])

    # 5 Cylindrical Ivory Fondant Cake Tiers (bottom-up so upper tiers overlap cleanly with 3/4 elliptical tops!)
    # (rx, y_top_center, body_height, ry_ellipse)
    tiers = [
        (8.5, 27.0, 5, 2.2),  # Tier 1 (bottom widest)
        (7.0, 21.5, 5, 1.9),  # Tier 2
        (5.6, 16.5, 4, 1.6),  # Tier 3
        (4.3, 12.0, 4, 1.3),  # Tier 4
        (3.1, 8.0,  3, 1.1),  # Tier 5 (crown tier)
    ]

    for idx, (rx, cy_t, bh, ry) in enumerate(tiers):
        cx = 15.5
        # Cylindrical vertical wall
        x0 = int(math.ceil(cx - rx))
        x1 = int(math.floor(cx + rx))
        for y in range(int(cy_t), int(cy_t + bh) + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 1.0)
                if nx < -0.75:
                    col = cr4
                elif nx < -0.15:
                    col = w6
                elif nx < 0.35:
                    col = cr6
                elif nx < 0.75:
                    col = cr4
                else:
                    col = k2
                c.set(x, y, col)

        # Rounded lower seam + crisp tier-separation shadow & pearl fondant beading
        c.ellipse_fill(cx, cy_t + bh + 0.4, rx + 0.3, ry, k2)
        c.ellipse_fill(cx, cy_t + bh, rx, ry, cr4)
        for deg in range(10, 175, 16):
            rad = math.radians(deg)
            bx = int(round(cx + rx * math.cos(rad)))
            by = int(round(cy_t + bh + ry * math.sin(rad)))
            c.set(bx, by, w6 if bx <= 17 else cr5)
        # Redraw wall interior above bottom curve
        for y in range(int(cy_t), int(cy_t + bh)):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 1.0)
                col = cr4 if nx < -0.75 else (w6 if nx < -0.15 else (cr6 if nx < 0.35 else (cr4 if nx < 0.75 else k2)))
                c.set(x, y, col)
                # Delicate fondant swag/piping detail on mid wall
                if y == int(cy_t + bh // 2) and (x + idx) % 3 == 0 and -0.7 < nx < 0.7:
                    c.set(x, y, w6 if nx < 0.2 else cr3)

        # Crisp 3/4 Elliptical Top Face of this Tier (explicit 3/4 cap with clear gold/ivory rim!)
        c.ellipse_fill(cx, cy_t + 0.3, rx, ry + 0.2, cr3)
        c.ellipse_fill(cx, cy_t, rx - 0.3, ry, w6)
        c.ellipse_fill(cx - 0.2, cy_t - 0.1, max(1.0, rx - 1.3), max(0.6, ry - 0.4), cr6)

    # Golden Ring / Heart Monogram Topper crowning Tier 5 (y=2..7)
    c.set(14, 5, g4)
    c.set(17, 5, g3)
    c.set(13, 4, g5)
    c.set(18, 4, g4)
    c.set(14, 3, g5)
    c.set(17, 3, g4)
    c.set(15, 2, g5)
    c.set(16, 2, g4)
    c.set(15, 6, g4)
    c.set(16, 6, g3)
    c.set(15, 7, g3)

    # Spiraling Cascade of Pastel Sugar Roses & Mint Leaves from Tier 5 down to Tier 1
    cascade = [
        (13, 8, "blush", 1),
        (14, 12, "pink", 2),
        (17, 16, "cream", 2),
        (18, 18, "blush", 1),
        (15, 21, "pink", 2),
        (12, 23, "white", 1),
        (11, 27, "blush", 2),
        (14, 29, "cream", 2),
        (19, 31, "pink", 2),
    ]
    for rx, ry, kind, sz in cascade:
        c.set(rx - 1, ry + 1, R["midori"][4])
        c.set(rx + 1, ry - 1, R["midori"][3])
        c.rose_bud(rx, ry, kind, sz)

    return c


# ---------------------------------------------------------------------------
# 5. mo2k-c16-guestbook-desk (4x2 = 64x32, Class A)
#    Korean wedding reception desk draped in crisp white satin with open
#    guestbook, ribboned envelope box, and groom/bride nameplates
# ---------------------------------------------------------------------------
def gen_guestbook_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    cw1, cw2, cw3, cw4 = R["coolwhite"][1:5]
    k2, k3, k4, k5 = R["kinari"][2:6]
    cr3, cr4, cr5, cr6 = R["cream"][3:7]
    g2, g3, g4, g5 = R["yellow"][2:6]

    # Opaque floor shadow (down-right)
    c.rect(5, 29, 61, 30, R["pavement"][1])
    c.vline(61, 18, 29, R["pavement"][2])

    # Strict 3/4 Orthographic Rectangular Table Body (x=3..60, NO trapezoid!)
    # 1) 9px-deep 3/4 Rectangular Satin Tabletop (y=6..14)
    c.rect(3, 6, 60, 14, w5)
    c.hline(3, 60, 6, cw2)       # back edge contour
    c.hline(4, 59, 7, w6)        # top-left light catch
    # Soft champagne-gold satin table runner across center depth (y=9..12)
    c.rect(4, 9, 59, 11, cr6)
    c.hline(4, 59, 12, cr5)
    # 1px crisp front edge highlight (y=15) + 1px under-lip eave fold shadow (y=16)
    c.hline(3, 60, 15, w6)
    c.hline(3, 60, 16, cw2)

    # 2) Pleated White Satin Front Skirt (x=3..60, y=17..28)
    for y in range(17, 29):
        for x in range(3, 61):
            pleat = (x - 3) % 4
            if x in (3, 60):
                col = cw1
            elif pleat == 0:
                col = w6 if y < 26 else w5
            elif pleat == 1:
                col = w5 if y < 27 else w4
            elif pleat == 2:
                col = w3
            else:
                col = cw2
            if y == 28:
                col = cw1 if pleat in (2, 3) else w2
            c.set(x, y, col)

    # Graceful Double Swagged Ivory/Champagne Satin Bunting on Front Apron (x=5..31 and x=32..58)
    for sx0, sx1 in ((5, 31), (32, 58)):
        span = sx1 - sx0
        for x in range(sx0, sx1 + 1):
            t = (x - sx0) / span
            drop = int(round(5.0 * math.sin(t * math.pi)))
            for dy in range(3):
                yy = 17 + drop + dy
                col = cr6 if dy == 0 else (cr4 if dy == 1 else g3)
                c.set(x, yy, col)
        # Tiny blush rosette pins at swag corners
        c.rose_bud(sx0, 17, "blush", 1)
    c.rose_bud(31, 17, "pink", 2)
    c.rose_bud(58, 17, "blush", 1)

    # Vertical outer border lines keep strict vertical Class-A silhouette
    c.vline(3, 6, 28, cw1)
    c.vline(60, 6, 28, cw1)

    # --- Korean Wedding Reception Tabletop Props (축의금 접수대) ---

    # A) Corner Floral Corsage Vase on far left (x=5..9, y=2..10)
    c.rect(6, 7, 8, 10, R["glass"][5])
    c.set(7, 8, R["glass"][6])
    c.leaf_sprig(6, 5, -1, -1, "midori")
    c.leaf_sprig(8, 5, 1, -1, "midori")
    c.rose_bud(6, 4, "white", 2)
    c.rose_bud(8, 5, "pink", 1)

    # B) Groom Side Nameplate ('신랑측' tent card with navy header, x=10..16, y=10..14)
    c.rect(10, 11, 16, 14, w6)
    c.hline(10, 16, 10, R["navy"][3])
    c.hline(11, 15, 12, R["navy"][2])  # crisp nameplate text bar
    c.hline(10, 16, 14, cw2)

    # C) Open Korean Guestbook ('방명록', x=18..29, y=7..13) + Gold Signing Pen
    c.rect(18, 7, 29, 13, R["navy"][2])  # hardcover binding
    c.rect(19, 7, 23, 12, w6)            # left page
    c.rect(25, 7, 28, 12, w6)            # right page
    c.vline(24, 7, 13, cw2)              # center spine
    for py in (8, 10, 11):
        c.hline(20, 22, py, R["ink"][2])
        c.hline(26, 27, py, R["ink"][2])
    # Gold pen in holder next to guestbook (x=30..31, y=5..11)
    c.set(30, 11, g3)
    c.line(30, 10, 32, 6, g5)

    # D) Ribboned Wedding Envelope Box ('축의금함', Class-A mini chest x=34..43, y=3..12)
    # 3/4 Top of envelope box (y=3..6) with dark envelope insertion slot!
    c.rect(34, 3, 43, 6, w6)
    c.box_outline(34, 3, 43, 6, g3)
    c.hline(36, 41, 4, R["ink"][0])      # envelope slot!
    # Front face of envelope box (y=7..12) with blush-pink satin cross ribbon
    c.rect(34, 7, 43, 12, cr5)
    c.box_outline(34, 7, 43, 12, g2)
    c.vline(38, 3, 12, R["pink"][3])
    c.vline(39, 3, 12, R["pink"][4])
    c.hline(35, 42, 9, R["pink"][4])
    c.set(38, 6, R["pink"][5])           # ribbon bow knot
    c.set(44, 8, cw2)                    # box cast shadow on tablecloth
    c.vline(44, 7, 12, cw3)

    # E) Neat Stack of Crisp White Wedding Envelopes ('축의봉투', x=45..50, y=8..12)
    c.rect(45, 8, 50, 12, cw2)
    c.rect(45, 8, 49, 11, w6)
    c.hline(46, 48, 9, cw3)
    c.set(47, 10, g4)                    # gold seal sticker

    # F) Bride Side Nameplate ('신부측' tent card with blush-pink header, x=51..57, y=10..14)
    c.rect(51, 11, 57, 14, w6)
    c.hline(51, 57, 10, R["pink"][3])
    c.hline(52, 56, 12, R["pink"][2])
    c.hline(51, 57, 14, cw2)

    return c


# ---------------------------------------------------------------------------
# 6. mo2k-c16-wedding-wreath (2x3 = 32x48, Class C)
#    Traditional Korean tall 3-tier celebratory wedding floral wreath stand
#    packed with bright gerbera daisies and dual white ribbon banners (축하 화환)
# ---------------------------------------------------------------------------
def gen_wedding_wreath() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    f0, f1, f2, f3, f4, f5, f6 = R["foliage"]
    w1, w2, w3, w4, w5, w6 = R["white"][1:7]

    # Opaque ground shadow connecting tripod footprint (3/4 depth)
    c.ellipse_fill(16.5, 45.0, 10.5, 2.0, R["pavement"][1])

    # Rear Support Leg of Green Wooden Tripod Easel (higher & darker = unmistakable Class-C 3/4 depth!)
    c.vline(16, 30, 43, f0)
    c.vline(17, 30, 43, f1)

    # Front Slanted Green Easel Frame Legs (left x=6..11, right x=25..20) + horizontal crossbars
    c.line(12, 18, 6, 45, f1)
    c.line(13, 18, 7, 45, f3)
    c.line(19, 18, 25, 45, f1)
    c.line(18, 18, 24, 45, f2)
    c.hline(8, 23, 38, f2)
    c.hline(10, 21, 31, f1)

    # --- Tier 3 (Bottom Floral Spray Bar, x=6..25, y=35..40) ---
    for y in range(35, 41):
        for x in range(6, 26):
            if (x - 15.5) ** 2 / 86.0 + (y - 37.5) ** 2 / 9.0 <= 1.0:
                c.set(x, y, f2 if (x + y) % 2 == 0 else f4)
    for gx, gy, gk in [
        (7, 37, "yellow"), (8, 38, "red"), (15, 38, "red"),
        (23, 38, "yellow"), (24, 37, "pink"),
    ]:
        c.rose_bud(gx, gy, gk, 1)

    # --- Tier 2 (Middle Lush Oval Floral Arrangement, x=4..27, y=26..33) ---
    for y in range(26, 34):
        for x in range(4, 28):
            if (x - 15.5) ** 2 / 138.0 + (y - 29.5) ** 2 / 15.0 <= 1.0:
                c.set(x, y, f1 if y > 30 else (f3 if (x + y) % 2 == 0 else f5))
    for gx, gy, gk in [
        (6, 29, "red"), (25, 29, "red"), (8, 27, "yellow"), (23, 27, "yellow"),
        (15, 29, "pink"), (7, 31, "white"), (24, 31, "white"), (15, 31, "yellow"),
    ]:
        c.rose_bud(gx, gy, gk, 2 if gx in (6, 25, 15) else 1)

    # --- Tier 1 (Grand Top Circular Korean Floral Wreath Ring, cx=15.5, cy=14, outer r=12) ---
    cx, cy = 15.5, 13.5
    # Spiky palm/cycad leaf starburst fringe around outer rim (r=10..13)
    for deg in range(0, 360, 15):
        rad = math.radians(deg)
        for rr in range(9, 14):
            lx = int(round(cx + rr * math.cos(rad)))
            ly = int(round(cy + rr * 0.92 * math.sin(rad)))
            c.set(lx, ly, f4 if rr < 12 else (f5 if deg < 180 else f2))

    # Thick lush foliage wreath torus (r=3.5 .. 10.8)
    for y in range(2, 26):
        for x in range(2, 30):
            dist = math.hypot(x - cx, (y - cy) / 0.92)
            if 3.2 <= dist <= 10.8:
                tone = f1 if dist > 9.5 or y > 20 else (f3 if (x * 3 + y * 5) % 3 != 0 else f4)
                c.set(x, y, tone)
            elif dist < 3.2:
                # Deep dark green hollow/mesh center eye of Korean wreath
                c.set(x, y, f0 if dist < 2.2 else f1)

    # Concentric ring of vibrant Celebratory Gerbera Daisies & Lilies (Red, Yellow/Orange, Pink, White)
    # Outer ring of 12 vivid gerberas
    ring_kinds = ["red", "yellow", "white", "pink", "yellow", "red", "white", "yellow", "pink", "red", "yellow", "white"]
    for idx, kind in enumerate(ring_kinds):
        deg = idx * 30 - 90
        rad = math.radians(deg)
        fx = int(round(cx + 7.4 * math.cos(rad)))
        fy = int(round(cy + 6.8 * math.sin(rad)))
        c.rose_bud(fx, fy, kind, 2)

    # Inner ring of 8 bright white & golden blossoms framing the wreath eye
    inner_kinds = ["white", "yellow", "pink", "white", "yellow", "pink", "white", "yellow"]
    for idx, kind in enumerate(inner_kinds):
        deg = idx * 45 - 65
        rad = math.radians(deg)
        fx = int(round(cx + 4.5 * math.cos(rad)))
        fy = int(round(cy + 4.2 * math.sin(rad)))
        c.rose_bud(fx, fy, kind, 1)

    # --- Iconic Dual Long White Celebratory Ribbon Banners (경축 결혼 / 축하 화환 리본) ---
    # Left ribbon (x=9..13, y=16..42) & Right ribbon (x=18..22, y=16..42)
    # Center red/gold ribbon bow knot at wreath heart (x=13..18, y=14..17)
    c.rect(13, 14, 18, 16, R["red"][3])
    c.set(14, 14, R["red"][5])
    c.set(17, 14, R["red"][4])
    c.hline(14, 17, 15, R["yellow"][4])

    for rx0 in (9, 18):
        rx1 = rx0 + 4
        # Drop shadow on flowers to the right of ribbon
        c.vline(rx1 + 1, 18, 41, f0)
        for y in range(16, 43):
            for x in range(rx0, rx1 + 1):
                col = w6 if x in (rx0 + 1, rx0 + 2) else (w5 if x == rx0 else w3)
                c.set(x, y, col)
        # Gold & red decorative top & bottom fringe bands on ribbons
        c.hline(rx0, rx1, 17, R["red"][3])
        c.hline(rx0, rx1, 18, R["yellow"][4])
        c.hline(rx0, rx1, 41, R["yellow"][4])
        # swallowtail V-notch or gold fringe at y=42
        c.set(rx0, 42, R["yellow"][3])
        c.set(rx0 + 2, 42, R["yellow"][4])
        c.set(rx1, 42, R["yellow"][3])

        # Crisp Vertical Korean/Hanja Brush Calligraphy Strokes (축 결혼 / 회사명·신랑신부)
        ink_d, ink_m = R["ink"][0], R["ink"][2]
        for gy in (20, 23, 26, 29, 32, 35, 38):
            c.set(rx0 + 2, gy, ink_d)
            if gy % 2 == 0:
                c.set(rx0 + 1, gy, ink_m)
                c.set(rx0 + 2, gy + 1, ink_d)
            else:
                c.set(rx0 + 3, gy, ink_m)
                c.set(rx0 + 1, gy + 1, ink_m)
        # Tiny red congratulatory seal stamp near ribbon bottom
        c.set(rx0 + 2, 40, R["red"][3])

    return c


# ---------------------------------------------------------------------------
# 7. mo2k-c16-bride-sofa-thr (3x2 = 48x32, Class A)
#    Dreamy cream velvet scalloped bridal waiting-room loveseat framed by
#    pastel floral garlands and golden side lamps
# ---------------------------------------------------------------------------
def gen_bride_sofa_thr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    w1, w2, w3, w4, w5, w6 = R["white"][1:7]
    cr2, cr3, cr4, cr5, cr6 = R["cream"][2:7]
    k1, k2, k3, k4, k5 = R["kinari"][1:6]
    g1, g2, g3, g4, g5 = R["yellow"][1:6]

    # Floor shadows under side lamp pedestals & central bridal sofa
    c.rect(2, 29, 46, 30, R["pavement"][1])
    c.rect(11, 28, 37, 29, R["pavement"][1])

    # --- Flanking Golden Side Lamps & Floral Pedestals (Left cx=5, Right cx=42) ---
    for lx in (5, 42):
        # Small white/gold pedestal stand (y=19..29) with 3px 3/4 top face
        c.rect(lx - 3, 19, lx + 3, 21, w6)
        c.hline(lx - 3, lx + 3, 19, k3)
        c.hline(lx - 3, lx + 3, 21, g4)
        c.rect(lx - 3, 22, lx + 3, 28, w4)
        c.vline(lx - 2, 22, 28, w6)
        c.vline(lx + 3, 22, 28, k2)
        c.hline(lx - 3, lx + 3, 28, g3)

        # Slender brass lamp stem (y=13..19)
        c.vline(lx, 13, 19, g5)
        c.vline(lx + 1, 13, 19, g2)

        # Warm Glowing Pleated Cream Empire Lampshade (y=6..13)
        for sy in range(6, 14):
            hw = 2 + (sy - 6) // 3
            for sx in range(lx - hw, lx + hw + 1):
                if sy == 6:
                    col = g4
                elif sy == 13:
                    col = g4
                elif sx <= lx:
                    col = g5 if sy >= 10 else cr6
                else:
                    col = cr5 if sy >= 10 else cr4
                c.set(sx, sy, col)
        # Warm golden bulb glow beneath shade
        c.hline(lx - 1, lx + 1, 14, g5)

        # Lush Pastel Floral Cascade draping around the lamp pedestal shoulder (y=15..24)
        c.leaf_sprig(lx - 2, 18, -1, 1, "midori")
        c.leaf_sprig(lx + 2, 18, 1, 1, "midori")
        c.set(lx, 21, R["midori"][3])
        c.rose_bud(lx - 1, 17, "white", 2)
        c.rose_bud(lx + 2, 18, "blush", 2)
        c.rose_bud(lx, 20, "cream", 1)

    # --- Central Scalloped Cream-Velvet Bridal Waiting-Room Loveseat (x=10..37, y=4..29) ---
    # 1) Four Tapered Gold Cabriole Legs (back legs slightly higher/darker, front legs bright gold)
    for bx in (13, 34):
        c.vline(bx, 25, 28, g1)      # back leg hint
    for fx in (11, 36):
        c.vline(fx, 25, 29, g5)      # front cabriole leg
        c.vline(fx + 1, 25, 29, g3)
        c.set(fx, 29, g4)

    # 2) Scalloped Seashell Channel-Tufted Velvet Backrest (x=12..35, y=4..16)
    # 7 vertical velvet shell channels, each 3-4px wide with rounded scalloped top crest AND 3px 3/4 top rim depth!
    channels = [(12, 15, 7), (15, 18, 5), (18, 21, 4), (21, 26, 4), (26, 29, 4), (29, 32, 5), (32, 35, 7)]
    for cx0, cx1, y_crest in channels:
        for y in range(y_crest, 17):
            for x in range(cx0, cx1 + 1):
                if y == y_crest:
                    # Scallop top contour
                    if x in (cx0, cx1) and (cx1 - cx0) >= 3:
                        continue
                    col = k3
                elif y <= y_crest + 2:
                    # 3/4 Upper padded crest thickness catching ceiling light!
                    col = w6 if x < cx1 else cr5
                else:
                    # Vertical plush velvet channel curvature
                    if x == cx0:
                        col = k3
                    elif x == cx1:
                        col = k2
                    elif x == cx0 + 1:
                        col = w6
                    else:
                        col = cr6
                c.set(x, y, col)

    # Delicate floral garland crowning top-center of bridal backrest (x=18..29, y=2..6)
    for gx in range(18, 30, 2):
        c.set(gx, 4, R["midori"][3])
        c.set(gx + 1, 5, R["midori"][4])
    c.rose_bud(20, 4, "white", 1)
    c.rose_bud(23, 3, "blush", 2)
    c.rose_bud(26, 4, "cream", 2)
    c.rose_bud(28, 5, "pink", 1)

    # 3) Class-A Deep 3/4 Velvet Seat Cushion (x=13..34, y=15..21 = 7px deep 3/4 seat top!)
    c.rect(13, 15, 34, 20, cr6)
    c.hline(13, 34, 15, k4)      # backrest-to-seat tuck shadow
    c.rect(14, 16, 33, 19, w6)   # luminous ivory velvet seat plane
    c.vline(23, 16, 20, cr4)     # 2-cushion center seam
    c.vline(24, 16, 20, w5)
    # 1px gold/ivory corded piping at front edge of seat (y=21)
    c.hline(13, 34, 21, cr4)
    c.hline(14, 33, 20, w6)

    # Front vertical seat cushion thickness & carved gold-trimmed apron (y=22..25)
    c.rect(12, 22, 35, 24, cr5)
    c.hline(13, 34, 22, cr4)
    c.vline(23, 22, 24, k3)
    c.hline(11, 36, 25, g4)      # sculpted gilded bridal sofa rail
    c.set(23, 25, g5)            # center gold medallion
    c.set(24, 25, g5)

    # 4) Rolled Velvet Armrests on Left (x=9..13, y=12..24) & Right (x=34..38, y=12..24)
    # Each armrest shows a 5px-deep 3/4 top pad (y=12..16) + scrolled front face (y=17..24)
    for ax0, ax1 in ((9, 13), (34, 38)):
        # 3/4 top surface of armrest
        c.rect(ax0, 12, ax1, 16, w6)
        c.box_outline(ax0, 12, ax1, 16, k3)
        c.rect(ax0 + 1, 13, ax1 - 1, 15, w6)
        # Rolled front scroll of armrest
        c.rect(ax0, 17, ax1, 24, cr5)
        c.vline(ax0, 13, 24, k2)
        c.vline(ax1, 13, 24, k2)
        c.rect(ax0 + 1, 17, ax1 - 1, 19, cr6)
        c.set(ax0 + 2, 19, g4)   # gold button tuft on scroll face

    # 5) Two Romantic Silk Throw Pillows nestled on corners of seat (blush pink & champagne)
    # Left blush pillow (x=14..18, y=13..18)
    c.rect(14, 14, 18, 18, R["pink"][4])
    c.rect(14, 13, 17, 16, R["pink"][5])
    c.hline(14, 18, 18, R["pink"][3])
    # Right champagne pillow (x=29..33, y=13..18)
    c.rect(29, 14, 33, 18, cr4)
    c.rect(30, 13, 33, 16, cr6)
    c.set(31, 15, g4)

    return c


# ---------------------------------------------------------------------------
# 8. mo2k-c16-wedding-photo-tb (3x2 = 48x32, Class A)
#    Ivory-draped wedding gallery photo table arranged with gold-framed couple
#    portraits, fairy candles, and miniature eucalyptus vases
# ---------------------------------------------------------------------------
def gen_wedding_photo_tb() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    w1, w2, w3, w4, w5, w6 = R["white"][1:7]
    cr3, cr4, cr5, cr6 = R["cream"][3:7]
    k2, k3, k4, k5 = R["kinari"][2:6]
    g1, g2, g3, g4, g5 = R["yellow"][1:6]

    # Floor shadow (opaque right-down projection)
    c.rect(4, 29, 46, 30, R["pavement"][1])
    c.vline(45, 18, 29, R["pavement"][2])

    # Strict 3/4 Rectangular Ivory-Draped Gallery Table (x=3..44, vertical sides!)
    # 1) 9px-deep 3/4 Rectangular Tabletop (y=7..15)
    c.rect(3, 7, 44, 15, cr6)
    c.hline(3, 44, 7, k3)
    c.rect(4, 8, 43, 14, w6)
    # Sheer blush-ivory gauze runner across middle of tabletop
    c.rect(5, 10, 42, 13, k5)
    # 1px front tabletop edge (y=16) + 1px under-fold eave shadow (y=17)
    c.hline(3, 44, 16, w6)
    c.hline(3, 44, 17, k3)

    # 2) Romantic Layered Sheer Chiffon Skirt (y=18..28) with warm twinkling fairy lights
    for y in range(18, 29):
        for x in range(3, 45):
            pleat = (x + (y // 6)) % 4
            if x in (3, 44):
                col = k2
            elif pleat == 0:
                col = w6
            elif pleat == 1:
                col = cr6
            elif pleat == 2:
                col = k5
            else:
                col = k3
            if y == 28:
                col = k2 if pleat >= 2 else k4
            c.set(x, y, col)

    # Delicate Golden Fairy-Light String twinkling softly beneath top chiffon layer
    fairy_pts = [
        (7, 19), (11, 21), (15, 22), (19, 20), (24, 19),
        (28, 21), (32, 22), (36, 20), (40, 19),
        (9, 25), (17, 26), (26, 25), (34, 26), (41, 24),
    ]
    for fx, fy in fairy_pts:
        c.set(fx, fy, g5)
        c.set(fx + 1, fy, cr5)

    c.vline(3, 7, 28, k2)
    c.vline(44, 7, 28, k2)

    # --- Gallery Tabletop Portraits, Eucalyptus Vases & Votive Candles ---

    # 1) Main Large Ornate Gold Couple Portrait Frame (x=13..22, y=1..11)
    c.vline(23, 3, 11, k3)             # 3/4 rear easel shadow/thickness
    c.rect(13, 1, 22, 11, g4)          # gold frame
    c.box_outline(13, 1, 22, 11, g2)
    c.hline(14, 21, 1, g5)
    c.vline(13, 1, 10, g5)
    # Mat & Couple Portrait inside (x=15..20, y=3..9): Groom in navy tux + Bride in white dress!
    c.rect(14, 2, 21, 10, w5)          # white mat border
    c.rect(15, 3, 20, 9, R["coolwhite"][4])  # soft sky/studio backdrop
    # Groom (x=16..17)
    c.set(16, 4, R["kuro"][1])         # hair
    c.set(16, 5, R["kinari"][4])       # face
    c.rect(15, 6, 17, 9, R["navy"][1]) # tuxedo
    c.set(16, 6, w6)                   # white shirt V
    # Bride (x=18..19)
    c.set(19, 4, R["wood"][2])         # hair
    c.set(19, 5, R["kinari"][5])       # face
    c.set(20, 4, w6)                   # veil hint
    c.rect(18, 6, 20, 9, w6)           # white wedding gown
    c.set(18, 7, R["pink"][4])         # tiny bouquet

    # 2) Left Petite Gold Landscape Photo Frame (x=5..11, y=5..12)
    c.hline(5, 11, 13, k2)             # contact shadow on tablecloth
    c.rect(5, 5, 11, 12, g3)
    c.hline(5, 11, 5, g5)
    c.rect(6, 6, 10, 11, w6)
    c.rect(7, 7, 9, 10, R["pink"][4])  # romantic sunset couple silhouette
    c.set(8, 8, w6)
    c.hline(13, 22, 12, k2)            # contact shadow under main gold frame

    # 3) Right-Center Silver/White Couple Frame (x=24..30, y=4..11)
    c.hline(24, 30, 12, k2)
    c.rect(24, 4, 30, 11, R["coolwhite"][2])
    c.hline(24, 30, 4, w6)
    c.rect(25, 5, 29, 10, w5)
    c.vline(26, 6, 9, R["navy"][2])
    c.vline(28, 6, 9, w6)
    c.set(27, 7, R["pink"][4])

    # 4) Mini Acrylic/Gold Wedding Date Calendar Card (x=32..36, y=7..13)
    c.hline(32, 36, 14, k2)
    c.box_outline(32, 7, 36, 13, k3)
    c.rect(33, 8, 35, 12, w6)
    c.hline(32, 36, 7, g4)
    c.hline(33, 35, 9, k3)
    c.set(34, 11, R["pink"][3])        # circled heart wedding date!

    # Delicate Eucalyptus Table Runner Sprigs weaving along front of frames
    for ex, ey in [(11, 13), (12, 14), (21, 13), (23, 13), (29, 13), (31, 13), (36, 14)]:
        c.set(ex, ey, R["midori"][3])

    # 5) Tall Ceramic Bud Vase with Eucalyptus & Blush Roses on Right (x=38..43, y=2..12)
    c.rect(39, 8, 41, 12, w5)
    c.vline(39, 8, 12, w6)
    c.vline(41, 8, 12, k3)
    for lx, ly in [(38, 6), (40, 5), (42, 6), (39, 3), (41, 4), (37, 4), (43, 5)]:
        c.set(lx, ly, R["midori"][4 if (lx + ly) % 2 == 0 else 2])
    c.rose_bud(39, 6, "white", 1)
    c.rose_bud(41, 6, "blush", 1)

    # 6) Glowing Fairy Votive Candles along front tabletop edge (y=12..14)
    for vx in (12, 22, 30, 37):
        c.rect(vx, 13, vx + 1, 14, w5)
        c.set(vx, 12, g5)
        c.set(vx + 1, 12, R["orange"][4])

    return c


# ---------------------------------------------------------------------------
# 9. mo2k-c16-banquet-round-8 (4x3 = 64x48, Class A)
#    Formal circular wedding banquet table with floor-length white linen,
#    central tall floral centerpiece, fine china plates, and Chiavari chairs
# ---------------------------------------------------------------------------
def gen_banquet_round_8() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    cw1, cw2, cw3, cw4, cw5 = R["coolwhite"][1:6]
    cr3, cr4, cr5, cr6 = R["cream"][3:7]
    g1, g2, g3, g4, g5 = R["yellow"][1:6]

    cx, cy_top = 31.5, 22.0
    rx_t, ry_t = 18.5, 9.5

    # Ground shadow under circular table & surrounding 8 Chiavari chairs
    c.ellipse_fill(32.0, 39.0, 26.0, 7.0, R["pavement"][1])

    def draw_chiavari_back_chair(x0: int, y0: int) -> None:
        """Back-row champagne-gold Chiavari chair rising behind tabletop (spindle lattice back)."""
        # Outer posts
        c.vline(x0, y0, y0 + 9, g3)
        c.vline(x0 + 6, y0, y0 + 9, g2)
        # Top crest rail & mid horizontal rail with ball finials
        c.set(x0, y0 - 1, g5)
        c.set(x0 + 6, y0 - 1, g4)
        c.hline(x0, x0 + 6, y0, g5)
        c.hline(x0 + 1, x0 + 5, y0 + 3, g4)
        # Vertical Chiavari bamboo spindles
        for sx in (x0 + 2, x0 + 4):
            c.vline(sx, y0 + 1, y0 + 8, g4)

    # 1) Back 4 Chiavari Chairs (arranged radially behind table arc)
    draw_chiavari_back_chair(13, 8)
    draw_chiavari_back_chair(22, 5)
    draw_chiavari_back_chair(35, 5)
    draw_chiavari_back_chair(44, 8)

    # 2) Side 2 Chiavari Chairs (Left x=3..11, Right x=52..60, y=15..36)
    # Visible 5px-deep 3/4 ivory cushion seat + tall spindle backrest + 4 slender legs!
    # Left chair (facing right toward table)
    c.vline(4, 14, 34, g4)       # back outer post
    c.vline(6, 15, 33, g2)       # back inner post
    c.hline(4, 6, 14, g5)
    c.hline(4, 6, 18, g4)
    c.vline(5, 15, 23, g3)       # spindle
    # 3/4 Seat pad (x=5..12, y=24..28 = 5px deep!)
    c.rect(5, 24, 12, 27, w6)
    c.hline(5, 12, 24, cr4)
    c.hline(5, 12, 28, g3)
    c.vline(11, 28, 35, g4)      # front leg

    # Right chair (facing left toward table)
    c.vline(59, 14, 34, g2)
    c.vline(57, 15, 33, g4)
    c.hline(57, 59, 14, g5)
    c.hline(57, 59, 18, g4)
    c.vline(58, 15, 23, g3)
    # 3/4 Seat pad (x=51..58, y=24..28 = 5px deep!)
    c.rect(51, 24, 58, 27, w6)
    c.hline(51, 58, 24, cr4)
    c.hline(51, 58, 28, g3)
    c.vline(52, 28, 35, g4)

    # 3) Circular Banquet Table Floor-Length White Linen Skirt (y=22..42)
    x_left = int(math.ceil(cx - rx_t))
    x_right = int(math.floor(cx + rx_t))
    for y in range(22, 43):
        # Curved bottom hem following 3/4 cylinder ellipse
        for x in range(x_left, x_right + 1):
            nx = (x - cx) / rx_t
            hem_y = int(round(36.5 + 5.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y > hem_y:
                continue
            pleat = (x - x_left) % 4
            if nx < -0.82:
                col = cw2
            elif nx > 0.82:
                col = cw1
            elif pleat == 0:
                col = w6 if nx < 0.35 else w4
            elif pleat == 1:
                col = w5 if nx < 0.4 else w3
            elif pleat == 2:
                col = w3 if nx < 0.3 else cw2
            else:
                col = cw3 if nx < 0.1 else cw1
            if y == hem_y:
                col = cw1 if nx > 0 else cw2
            c.set(x, y, col)

    # 4) Grand 3/4 Elliptical White Damask Tabletop (y=12..31, 19px deep 3/4 top face!)
    c.ellipse_fill(cx, cy_top + 1.3, rx_t, ry_t, cw1)     # crisp front overhang eave shadow
    c.ellipse_fill(cx, cy_top + 0.5, rx_t, ry_t, cw3)     # 1px front lip bevel
    c.ellipse_fill(cx, cy_top, rx_t, ry_t, w5)            # outer damask rim
    c.ellipse_fill(cx - 0.4, cy_top - 0.3, rx_t - 1.1, ry_t - 0.7, w6)
    # Subtle circular champagne-ivory satin overlay runner in center
    c.ellipse_fill(cx, cy_top, 10.2, 5.0, cr5)
    c.ellipse_fill(cx, cy_top, 9.2, 4.4, cr6)

    # 5) 8 Fine China Charger Plates, Folded Blush Napkins, Cutlery & Wine Glasses around Table!
    for idx in range(8):
        deg = idx * 45 + 22.5
        rad = math.radians(deg)
        px = int(round(cx + 13.5 * math.cos(rad)))
        py = int(round(cy_top + 6.7 * math.sin(rad)))
        # Gold-rimmed white porcelain charger plate (5x3 3/4 oval with contact shadow)
        c.hline(px - 2, px + 2, py + 2, cw3)
        c.rect(px - 2, py - 1, px + 2, py + 1, g3)
        c.rect(px - 1, py - 1, px + 1, py, w6)
        # Folded blush rose napkin on plate
        c.set(px, py, R["pink"][3])
        c.set(px - 1, py, R["pink"][4])
        # Silver cutlery glints & crystal wine glass beside plate
        c.set(px - 3, py, R["steel"][4])
        gx = px + 3
        gy = py - 1
        c.set(gx, gy, R["glass"][6])
        c.set(gx, gy + 1, R["glass"][3])

    # 6) Central Tall Gold Candelabra & Lush Floral Centerpiece (cx=31.5, y=3..22)
    # Gold base disk on tabletop center
    c.ellipse_fill(cx, cy_top, 3.2, 1.6, g3)
    c.ellipse_fill(cx, cy_top - 0.3, 2.4, 1.1, g5)
    # Slender open gold dual stem rising above guest sightlines (y=11..21)
    c.vline(31, 11, 21, g5)
    c.vline(32, 11, 21, g3)
    # Two petite glowing side taper candles on gold arms (x=27 and x=36)
    c.hline(27, 36, 15, g3)
    for tx in (27, 36):
        c.vline(tx, 12, 14, w6)
        c.set(tx, 11, g5)

    # Lush Elevated Floral Bouquet Crown (x=25..38, y=2..11)
    for dy in range(-4, 5):
        for dx in range(-6, 7):
            if (dx * dx) / 38.0 + (dy * dy) / 18.0 <= 1.0:
                c.set(31 + dx, 7 + dy, R["midori"][2 if dy > 0 else 4])
    for rx, ry, rk, rsz in [
        (31, 5, "white", 3), (28, 7, "blush", 2), (34, 7, "pink", 2),
        (30, 9, "cream", 2), (33, 5, "white", 2), (26, 8, "white", 1), (36, 8, "blush", 1),
    ]:
        c.rose_bud(rx, ry, rk, rsz)

    # 7) Front 2 Chiavari Banquet Chairs (Front-Left x=14..22, Front-Right x=41..49, y=27..45)
    # Showing open spindle backs facing the table + 3/4 padded seat edge peeking through!
    for fx0 in (14, 41):
        # 3/4 Seat cushion protruding slightly forward toward table (y=33..36)
        c.rect(fx0 + 1, 33, fx0 + 7, 36, w6)
        c.hline(fx0 + 1, fx0 + 7, 36, cr4)
        # Front legs (under table edge) & Rear legs (closest to viewer, y=27..45)
        c.vline(fx0 + 1, 37, 43, g2)
        c.vline(fx0 + 7, 37, 43, g2)
        # Tall open Chiavari ladder/spindle back closest to viewer
        c.vline(fx0, 27, 45, g5)
        c.vline(fx0 + 8, 27, 45, g3)
        c.set(fx0, 26, g5)
        c.set(fx0 + 8, 26, g4)
        c.hline(fx0, fx0 + 8, 27, g5)
        c.hline(fx0 + 1, fx0 + 7, 31, g4)
        c.hline(fx0 + 1, fx0 + 7, 37, g3)
        for sx in (fx0 + 2, fx0 + 4, fx0 + 6):
            c.vline(sx, 28, 36, g4 if sx == fx0 + 2 else g3)

    return c


# ---------------------------------------------------------------------------
# 10. mo2k-c16-wedding-dress-mn (2x3 = 32x48, Class C)
#     Couture white lace ballgown wedding dress with flowing sheer cathedral
#     veil displayed on a velvet boutique mannequin podium
# ---------------------------------------------------------------------------
def gen_wedding_dress_mn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    w0, w1, w2, w3, w4, w5, w6 = R["white"]
    cw1, cw2, cw3, cw4, cw5 = R["coolwhite"][1:6]
    k2, k3, k4, k5 = R["kinari"][2:6]
    g2, g3, g4, g5 = R["yellow"][2:6]

    # Ground shadow under circular boutique podium
    c.ellipse_fill(16.0, 45.0, 13.5, 2.3, R["pavement"][1])

    # --- 3/4 Circular Velvet & Brass Boutique Mannequin Podium (y=36..45) ---
    # Cylindrical brass-trimmed podium riser (y=39..45)
    c.ellipse_fill(15.5, 42.5, 12.2, 3.0, g2)
    c.rect(4, 39, 27, 42, g3)
    c.vline(4, 39, 42, g2)
    c.vline(27, 39, 42, g2)
    for x in range(6, 15):
        c.vline(x, 40, 43, g5 if x < 11 else g4)
    # Plush Blush-Taupe Velvet 3/4 Elliptical Podium Top Deck (7px tall ellipse y=36..42!)
    c.ellipse_fill(15.5, 39.2, 12.2, 3.2, g4)
    c.ellipse_fill(15.5, 39.0, 11.4, 2.8, R["pink"][1])
    c.ellipse_fill(15.2, 38.8, 10.4, 2.4, R["pink"][2])
    c.ellipse_fill(14.8, 38.6, 8.2, 1.8, k3)

    # --- Flowing Sheer Cathedral Veil (back cool-tinted tulle layer behind ivory gown, y=4..37) ---
    for y in range(4, 38):
        t = (y - 4) / 33.0
        half_v = int(round(3.2 + 8.3 * t))
        vcx = 16.0 + 1.4 * t  # sweeps gracefully right into a cathedral train
        x0 = int(round(vcx - half_v))
        x1 = int(round(vcx + half_v))
        for x in range(x0, x1 + 1):
            edge = (x == x0 or x == x1)
            fold = (x + y // 3) % 3
            if edge:
                col = w5 if (y % 2 == 0) else cw3  # delicate pearl-lace veil edging
            elif fold == 0:
                col = cw4
            else:
                col = cw2 if x > 16 else cw3
            c.set(x, y, col)

    # --- Mannequin Neck Finial, Tailored Torso & Couture Lace Corset Bodice ---
    # Velvet mannequin bust/shoulders above sweetheart neckline (x=13..18, y=8..13)
    c.rect(13, 10, 18, 12, k3)
    c.rect(14, 9, 17, 13, k4)
    c.vline(13, 10, 12, k2)
    c.vline(18, 10, 12, k2)
    # Brushed-gold boutique mannequin neck cap & pearl tiara crown holding the veil (y=3..8)
    c.hline(14, 17, 8, g4)
    c.hline(15, 16, 7, g5)
    # Tiara comb crowning the veil at y=3..5
    c.hline(13, 18, 5, g4)
    c.set(14, 4, w6)
    c.set(15, 3, g5)
    c.set(16, 3, w6)
    c.set(17, 4, g5)

    # Sweetheart Lace Corset Bodice (y=12..19, crisp hourglass couture waist framed against veil!)
    for y in range(12, 20):
        hw = 4 if y <= 14 else 3
        xL, xR = 16 - hw, 15 + hw
        # Subtle contour separation between bright ivory bodice & cool sheer veil behind
        c.set(xL - 1, y, cw1)
        c.set(xR + 1, y, cw1)
        for x in range(xL, xR + 1):
            if y == 12 and x in (15, 16):
                c.set(x, y, k3)  # sweetheart neckline dip!
                continue
            col = w6 if x <= 15 else (R["cream"][6] if x <= 17 else w4)
            if (x + y) % 2 == 0 and xL < x < xR:
                col = w6
            c.set(x, y, col)
    # Champagne-gold satin ribbon waist sash with pearl clasp at y=19
    c.hline(13, 18, 19, g4)
    c.set(15, 19, w6)
    c.set(16, 19, g5)

    # --- Voluminous Couture Princess Ballgown Skirt (y=20..41) ---
    # Flares smoothly from waist (x=13..18 at y=20) to grand bell dome (x=6..25 at y=40)
    # Sculpted with 5 deep 3D satin & Chantilly-lace vertical drape flutes!
    for y in range(20, 42):
        t = (y - 20) / 21.0
        # Dome bell profile (fast hip flare + stately full length)
        half_w = 3.2 + 6.8 * (t ** 0.72)
        x0 = int(round(15.5 - half_w))
        x1 = int(round(15.5 + half_w))
        for x in range(x0, x1 + 1):
            u = (x - 15.5) / max(half_w, 1.0)  # -1.0 .. +1.0
            # Scalloped cathedral lace hem along bottom (y >= 39)
            flute_wave = math.cos(u * math.pi * 2.5)
            hem_cut = 40.5 + 1.0 * (flute_wave > 0) - 1.2 * (abs(u) > 0.78)
            if y > hem_cut:
                continue

            # 3D Conical lighting (top-left light) modulated by 5 deep vertical gown pleats
            light = -0.45 * u + 0.35 * flute_wave
            if abs(u) > 0.88:
                col = cw2 if u < 0 else cw1
            elif light > 0.32:
                col = w6
            elif light > 0.05:
                col = w5
            elif light > -0.22:
                col = R["cream"][6] if (x + y) % 3 == 0 else w4
            else:
                col = cw3 if u < 0.5 else cw2

            # Delicate Chantilly lace applique motifs along lower skirt & scalloped border
            if y >= 33 and int(round(y - hem_cut)) in (-3, -1) and (x % 2 == 0):
                col = w6 if u < 0.4 else w4
            elif y in (25, 29) and abs(flute_wave) > 0.65 and (x + y) % 2 == 0:
                col = w6

            c.set(x, y, col)

    # Petite Bridal Posy Accent resting on right front edge of velvet podium (x=22..26, y=37..40)
    c.set(22, 39, R["midori"][3])
    c.set(25, 39, R["midori"][2])
    c.rose_bud(23, 38, "blush", 1)
    c.rose_bud(24, 39, "white", 1)

    return c


# ---------------------------------------------------------------------------
# Catalog spec & 4x QA Preview Sheet Builder
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c16-wedding-arch-fl", "웨딩 플라워 아치", 4, 3, "C", gen_wedding_arch_fl),
    ("mo2k-c16-wedding-pulpit", "주례단상 & 마이크", 2, 2, "A", gen_wedding_pulpit),
    ("mo2k-c16-virgin-road-fl", "버진로드 플라워·캔들", 2, 2, "C", gen_virgin_road_fl),
    ("mo2k-c16-wedding-cake-5t", "5단 웨딩 케이크", 2, 3, "C", gen_wedding_cake_5t),
    ("mo2k-c16-guestbook-desk", "축의금 접수대·방명록", 4, 2, "A", gen_guestbook_desk),
    ("mo2k-c16-wedding-wreath", "결혼 축하 3단 화환", 2, 3, "C", gen_wedding_wreath),
    ("mo2k-c16-bride-sofa-thr", "신부대기실 벨벳 소파", 3, 2, "A", gen_bride_sofa_thr),
    ("mo2k-c16-wedding-photo-tb", "웨딩 포토테이블", 3, 2, "A", gen_wedding_photo_tb),
    ("mo2k-c16-banquet-round-8", "8인 원형 만찬 테이블", 4, 3, "A", gen_banquet_round_8),
    ("mo2k-c16-wedding-dress-mn", "웨딩드레스 마네킹", 2, 3, "C", gen_wedding_dress_mn),
]


def build_preview_4x(rendered: list[tuple[str, str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 256
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c16_b04 (Wedding Hall / Chapel / Ceremony 10) [4x QA Sheet | fable-city]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, name_ko, tw, th, fcls, im) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=(40, 38, 56, 255), outline=(90, 84, 108, 255))

        # Subtle checkerboard behind 4x sprite
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 26 + (cell_h - 54 - up.height) // 2

        chk = 8
        for yy in range(0, up.height, chk):
            for xx in range(0, up.width, chk):
                shade = (54, 52, 72, 255) if ((xx // chk + yy // chk) % 2 == 0) else (46, 44, 62, 255)
                draw.rectangle(
                    [sx + xx, sy + yy, min(sx + up.width - 1, sx + xx + chk - 1), min(sy + up.height - 1, sy + yy + chk - 1)],
                    fill=shade,
                )
        # 16px tile grid outline (4x = 64px)
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(118, 112, 132, 255))

        short_id = item_id.replace("mo2k-c16-", "")
        draw.text((cx0 + 12, cy0 + 10), f"{idx + 1}. {short_id}", fill=(252, 250, 244, 255), font=font)
        badge_col = (164, 220, 192, 255) if fcls == "A" else (248, 236, 160, 255)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 22),
            f"{tw}x{th} ({im.width}x{im.height}px) | Class {fcls}",
            fill=badge_col,
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    rendered = []
    for item_id, name_ko, tw, th, fcls, fn in ITEMS:
        canvas = fn()
        assert canvas.w == tw * 16 and canvas.h == th * 16, f"Size mismatch for {item_id}"
        out = canvas.save(item_id)
        rendered.append((item_id, name_ko, tw, th, fcls, canvas.im))
        print(f"Generated {out.name} ({canvas.w}x{canvas.h}, Class {fcls})")
    build_preview_4x(rendered)
    print(f"Wrote 4x preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
