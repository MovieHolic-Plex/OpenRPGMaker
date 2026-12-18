#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b05
건설현장 비계·믹서·발전기·자재·펜스 10종
Blank-slate 1-Pass object-gen-v2 pixel art locked 100% to fable-city.json.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hv = h.lstrip("#")
            rgb = (int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette()


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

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

    def shadow_base(self, x0: int, y0: int, x1: int, y1: int) -> None:
        """Crisp 2-tone opaque contact shadow shifted down-right (light from top-left)."""
        s_outer = P["asphalt"][1]
        s_core = P["asphalt"][0]
        self.rect(x0 + 1, y0, x1 - 1, y1, s_outer)
        self.rect(x0, y0 + 1, x1, y1 - 1, s_outer)
        if y1 - y0 >= 2 and x1 - x0 >= 4:
            self.rect(x0 + 2, y0 + 1, x1 - 1, y1 - 1, s_core)


TINY_FONT_3X5: dict[str, list[str]] = {
    "A": ["010", "101", "111", "101", "101"],
    "C": ["111", "100", "100", "100", "111"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "I": ["1", "1", "1", "1", "1"],
    "O": ["111", "101", "101", "101", "111"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["111", "100", "111", "001", "111"],
    "T": ["111", "010", "010", "010", "010"],
    "Y": ["101", "101", "010", "010", "010"],
    " ": ["00", "00", "00", "00", "00"],
}


def draw_tiny_text(cv: Canvas, x: int, y: int, text: str, col: tuple[int, int, int, int], shadow: tuple[int, int, int, int] | None = None) -> None:
    cx = x
    for ch in text:
        glyph = TINY_FONT_3X5.get(ch, ["000"] * 5)
        gw = len(glyph[0])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    if shadow is not None:
                        cv.set(cx + gx + 1, y + gy + 1, shadow)
                    cv.set(cx + gx, y + gy, col)
        cx += gw + 1


# ==============================================================================
# 1. mo2k-c18-scaffold-frame (4x3 -> 64x48, Class C)
# Two-tier galvanized steel construction scaffolding frame with cross braces,
# perforated metal catwalk planks, and climbing ladder
# ==============================================================================
def gen_scaffold_frame() -> Image.Image:
    cv = Canvas(4, 3)  # 64x48
    st = P["steel"]
    yl = P["yellow"]
    wd = P["cedar"]
    orng = P["orange"]

    # Ground contact shadows under front & back post rows and catwalk projection
    back_xs = [7, 25, 43, 59]
    front_xs = [4, 22, 40, 56]

    # Subtle projected ground grid shadow bars
    cv.rect(4, 44, 60, 46, P["asphalt"][1])
    cv.rect(6, 40, 61, 42, P["asphalt"][1])
    for bx in back_xs:
        cv.rect(bx - 1, 39, bx + 3, 42, P["asphalt"][0])
    for fx in front_xs:
        cv.rect(fx - 1, 43, fx + 3, 46, P["asphalt"][0])

    # --- BACK PLANE (receded higher by 4px & shaded darker for unmistakable 3/4 depth) ---
    # Timber sole boards under back jacks
    for bx in back_xs:
        cv.rect(bx - 2, 39, bx + 2, 41, wd[1])
        cv.hline(bx - 1, bx + 1, 39, wd[3])
        # Back vertical galvanized pipe post (2px wide: st[1] shadow, st[3] body)
        cv.vline(bx, 2, 39, st[1])
        cv.vline(bx + 1, 2, 39, st[3])
        cv.set(bx, 1, st[2])
        cv.set(bx + 1, 1, st[4])

    # Back horizontal ledger pipes (top safety rail y=4, upper deck y=13, mid rail y=21, lower deck y=28)
    for ly in (4, 13, 21, 28):
        cv.hline(back_xs[0], back_xs[-1], ly, st[2])
        cv.hline(back_xs[0], back_xs[-1], ly + 1, st[1])

    # Back diagonal X-braces across bays 0 and 1
    for i in range(3):
        x_a, x_b = back_xs[i] + 2, back_xs[i + 1] - 1
        cv.line(x_a, 14, x_b, 27, st[2])
        cv.line(x_a, 27, x_b, 14, st[2])
        cv.line(x_a, 29, x_b, 38, st[1])
        cv.line(x_a, 38, x_b, 29, st[1])

    # 3/4 depth transom bars connecting back posts (bx, y-4) to front posts (fx, y)
    for fx, bx in zip(front_xs, back_xs):
        for fy in (8, 17, 32):
            cv.line(fx + 1, fy, bx, fy - 4, st[3])
            cv.line(fx + 1, fy + 1, bx, fy - 3, st[1])

    # --- TWO TIERS OF PERFORATED GALVANIZED CATWALK PLANKS (3/4 top deck + front lip!) ---
    # Tier 1 (lower catwalk: back y=28 -> front y=32, 5px 3/4 deck + 1px front lip + 1px shadow)
    # Tier 2 (upper catwalk: back y=13 -> front y=17, with ladder hatch cutout on right bay!)
    for deck_y, has_hatch in ((28, False), (13, True)):
        x_end = 42 if has_hatch else 57
        # 3/4 top plank surface (4px deep: deck_y .. deck_y+3)
        cv.rect(5, deck_y, x_end, deck_y + 3, st[4])
        cv.hline(6, x_end, deck_y, st[2])  # rear edge seam
        cv.hline(5, x_end, deck_y + 2, st[5])  # plank split seam highlight
        cv.hline(5, x_end, deck_y + 1, st[3])  # center gap between twin planks
        # Anti-slip punch perforations along both planks
        for px_x in range(7, x_end - 1, 3):
            cv.set(px_x, deck_y, st[1])
            cv.set(px_x + 1, deck_y + 2, st[2])
        # If upper deck has climbing hatch on right bay (x=43..56), frame the hatch opening
        if has_hatch:
            cv.rect(43, deck_y, 56, deck_y + 1, st[3])
            cv.hline(43, 56, deck_y + 2, st[1])
            # Hatch safety trapdoor propped open slightly on left of hatch
            cv.rect(41, deck_y - 4, 43, deck_y + 2, yl[3])
            cv.vline(42, deck_y - 4, deck_y + 1, yl[4])
        # Crisp 1px bright front lip + 1px dark steel under-channel
        cv.hline(4, 57, deck_y + 4, st[6])
        cv.hline(4, 57, deck_y + 5, st[1])
        # Yellow steel toe-board along front edge of upper & lower catwalks (authentic safety board)
        tb_end = 40 if has_hatch else 55
        cv.hline(6, tb_end, deck_y + 3, yl[3])
        for hx in range(8, tb_end, 6):
            cv.set(hx, deck_y + 3, P["kuro"][1])

    # Small jobsite props resting on catwalks for gritty construction life!
    # Orange tool box on upper deck left (x=10..16, y=10..14)
    cv.rect(10, 11, 16, 14, orng[2])
    cv.hline(10, 16, 10, orng[4])
    cv.box_outline(9, 10, 17, 14, orng[0])
    cv.hline(12, 14, 9, st[4])  # handle
    # Blue water bucket & coiled hose on lower deck center (x=27..33, y=26..31)
    cv.rect(28, 27, 32, 31, P["blue"][3])
    cv.vline(28, 27, 31, P["blue"][4])
    cv.vline(32, 27, 31, P["blue"][1])
    cv.hline(28, 32, 26, P["blue"][5])
    cv.set(29, 27, P["glass"][5])
    cv.set(30, 27, P["glass"][5])

    # --- FRONT PLANE (bright galvanized steel tubes, couplers, X-braces, safety rails, ladder) ---
    # Front diagonal X-braces on bays 0 and 1 (x=5..21, x=23..39)
    for i in range(2):
        xa, xb = front_xs[i] + 2, front_xs[i + 1] - 1
        # Upper bay X-brace
        cv.line(xa, 18, xb, 31, st[5])
        cv.line(xa, 19, xb, 32, st[2])
        cv.line(xa, 31, xb, 18, st[4])
        # Center pivot pin
        mx, my = (xa + xb) // 2, 25
        cv.set(mx, my, yl[4])
        # Lower bay X-brace
        cv.line(xa, 33, xb, 43, st[4])
        cv.line(xa, 43, xb, 33, st[5])

    # Safety yellow top guardrail & mid-rail on upper tier front (y=8 and y=12)
    cv.hline(front_xs[0], front_xs[-1], 8, yl[4])
    cv.hline(front_xs[0], front_xs[-1], 9, yl[2])
    # Green safety debris-mesh netting clipped across middle bay (x=24..39, y=9..16)
    for ny in range(10, 16):
        for nx in range(24, 40):
            if (nx + ny) % 2 == 0:
                cv.set(nx, ny, P["green"][3] if ny < 13 else P["green"][2])
    cv.box_outline(24, 9, 39, 16, P["green"][1])

    # Vertical steel climbing ladder in right bay (x=46..53, y=7..45)
    lx0, lx1 = 46, 52
    # Ladder rails (2px each with specular edge)
    for lx in (lx0, lx1):
        cv.vline(lx, 6, 45, st[5])
        cv.vline(lx + 1, 6, 45, st[1])
    # Curved top safety grab loops above upper deck (y=4..6)
    cv.hline(lx0, lx0 + 1, 5, st[6])
    cv.hline(lx1, lx1 + 1, 5, st[6])
    # Ladder rungs every 4px
    for ry in range(10, 44, 4):
        cv.hline(lx0 + 2, lx1 - 1, ry, st[6])
        cv.hline(lx0 + 2, lx1 - 1, ry + 1, st[2])

    # Front vertical posts (3px tubular shading: dark edge, bright core, mid right edge) + base jacks
    for fx in front_xs:
        # Timber sole block at y=43..45
        cv.rect(fx - 2, 44, fx + 3, 45, wd[2])
        cv.hline(fx - 2, fx + 3, 43, wd[4])
        cv.vline(fx - 2, 43, 45, P["wood"][0])
        cv.vline(fx + 3, 43, 45, P["wood"][0])
        # Base plate & screw jack collar
        cv.hline(fx - 1, fx + 2, 42, st[4])
        cv.hline(fx, fx + 1, 41, yl[3])
        # Vertical 3px cylindrical post (y=5..41)
        cv.vline(fx - 1, 5, 41, st[1])
        cv.vline(fx, 5, 41, st[6])
        cv.vline(fx + 1, 5, 41, st[3])
        # Top post cap
        cv.hline(fx - 1, fx + 1, 4, yl[4])
        # Clamp couplers at deck & rail joints
        for cy in (8, 17, 32):
            cv.rect(fx - 1, cy, fx + 1, cy + 1, yl[3])
            cv.set(fx, cy, yl[5])

    return cv.img


# ==============================================================================
# 2. mo2k-c18-cement-mixer-or (2x2 -> 32x32, Class C)
# Wheeled bright-orange tilted-drum portable construction concrete mixer
# splattered with wet grey mortar beside cement bags
# ==============================================================================
def gen_cement_mixer() -> Image.Image:
    cv = Canvas(2, 2)  # 32x32
    orng = P["orange"]
    st = P["steel"]
    kr = P["kuro"]
    cc = P["concrete"]
    wd = P["wood"]

    # Ground contact shadow under mixer & cement bags
    cv.shadow_base(2, 26, 30, 30)

    # Wet spilled mortar patch on ground under drum mouth (x=15..22, y=25..28)
    cv.ellipse_fill(18, 27, 3.5, 1.5, cc[2])
    cv.hline(17, 19, 27, cc[4])

    # --- RIGHT VIGNETTE: Wooden board + 2 stacked grey Portland cement bags (x=20..30, y=17..28) ---
    # Timber dunnage plank
    cv.rect(20, 26, 30, 28, wd[2])
    cv.hline(20, 30, 26, wd[5])
    cv.box_outline(20, 26, 30, 28, wd[0])

    # Bottom cement bag (y=22..26)
    cv.rect(21, 22, 29, 25, cc[3])
    cv.hline(21, 29, 22, cc[4])
    cv.hline(21, 29, 25, cc[1])
    cv.vline(20, 23, 25, cc[1])
    cv.vline(30, 23, 25, cc[1])
    cv.hline(23, 27, 24, P["red"][3])  # red brand stripe

    # Top cement bag with 3/4 plump top face (y=16..22, 4px top face y=16..19!)
    cv.rect(21, 16, 29, 21, cc[4])
    cv.rect(22, 16, 28, 19, cc[5])  # sunlit 3/4 bag top
    cv.hline(22, 28, 15, cc[1])     # top outline
    cv.vline(20, 17, 21, cc[1])
    cv.vline(30, 17, 21, cc[1])
    cv.hline(21, 29, 20, cc[3])     # front belly
    cv.hline(21, 29, 21, cc[1])     # crease shadow between bags
    # Printed red & blue industrial sack emblem on top face
    cv.hline(23, 27, 17, P["red"][3])
    cv.hline(24, 26, 18, P["blue"][3])

    # --- LEFT/CENTER: Portable Wheeled Tilted-Drum Concrete Mixer ---
    # Rear steel frame leg & rear rubber wheel (receded higher for 3/4 depth)
    cv.ellipse_fill(16, 23, 2.6, 2.6, kr[0])
    cv.set(16, 23, st[3])
    cv.line(9, 15, 16, 23, st[2])  # rear yoke arm

    # Tubular steel A-frame chassis & front axle bar
    cv.rect(4, 24, 18, 25, orng[1])
    cv.hline(4, 18, 23, orng[3])
    # Front stabilizer stand leg on right-center (x=17..19, y=23..29)
    cv.vline(17, 23, 28, st[4])
    cv.vline(18, 23, 28, st[1])
    cv.hline(16, 19, 28, st[2])

    # Electric motor housing box on left of yoke (x=3..8, y=13..22) — crisp mini 3/4 box
    cv.rect(3, 13, 8, 21, orng[2])
    cv.rect(3, 13, 8, 15, orng[4])  # 3px 3/4 motor top lid
    cv.hline(3, 8, 16, orng[1])
    cv.box_outline(2, 12, 8, 22, orng[0])
    # Motor cooling louvers & green start button
    cv.hline(4, 7, 18, kr[1])
    cv.hline(4, 7, 20, kr[1])
    cv.set(4, 16, P["green"][4])
    cv.set(6, 16, P["red"][4])

    # Round black tilting handwheel on far left (x=1..4, y=8..14)
    cv.vline(1, 9, 13, kr[0])
    cv.vline(3, 9, 13, kr[2])
    cv.set(2, 8, kr[1])
    cv.set(2, 14, kr[1])
    cv.set(2, 11, st[4])  # wheel hub
    cv.hline(3, 6, 11, st[3])  # spindle shaft

    # Bulbous tilted orange mixing drum (x=6..20, y=3..20, tilted 40 deg toward top-right!)
    # Draw lower conical base + fat middle belly + upper-right open mouth
    for dy in range(3, 21):
        for dx in range(6, 21):
            # Rotated drum coordinate system centered at (13, 12), axis tilted toward (+0.7, -0.7)
            rx = (dx - 13.0) * 0.72 - (dy - 12.0) * 0.69
            ry = (dx - 13.0) * 0.69 + (dy - 12.0) * 0.72
            # rx is along drum axis (-6 bottom to +6 mouth), ry is across drum radius
            max_r = 6.2 - 0.10 * (rx * rx)
            if rx < -5.8 or rx > 5.8:
                continue
            if abs(ry) <= max_r:
                # Shade across ry (top-left negative ry is sunlit, positive ry is shaded)
                if abs(ry) > max_r - 1.05 or rx < -4.9:
                    col = orng[0]
                elif ry < -2.2:
                    col = orng[5] if rx > -2 else orng[4]
                elif ry < 0.8:
                    col = orng[3]
                elif ry < 3.2:
                    col = orng[2]
                else:
                    col = orng[1]
                # Cast-iron bevel gear ring around waist (rx near -0.5..0.7)
                if -0.7 <= rx <= 0.6 and abs(ry) <= max_r - 0.8:
                    col = kr[1] if int(ry + 10) % 2 == 0 else st[3]
                cv.set(dx, dy, col)

    # Open tilted elliptical drum mouth facing upper-right (center ~(16.5, 7.5))
    for dy in range(3, 13):
        for dx in range(12, 22):
            u = ((dx - 16.5) * 0.70 + (dy - 7.5) * 0.70) / 4.4
            v = (-(dx - 16.5) * 0.70 + (dy - 7.5) * 0.70) / 2.3
            d2 = u * u + v * v
            if d2 <= 1.0:
                if d2 >= 0.64:
                    # Rolled orange/mortar steel lip with crisp dark outer edge
                    cv.set(dx, dy, cc[5] if dy < 7 else (orng[4] if dx < 16 else orng[0]))
                else:
                    # Dark drum interior with churning grey wet concrete at bottom of opening
                    if dy >= 8 and dx >= 15:
                        cv.set(dx, dy, cc[3] if (dx + dy) % 2 == 0 else cc[2])
                    else:
                        cv.set(dx, dy, P["asphalt"][0])

    # Gritty grey mortar splatters & drips down the orange drum belly!
    for sx, sy, sc in [
        (14, 11, cc[4]), (15, 12, cc[3]), (13, 12, cc[5]),
        (16, 13, cc[3]), (12, 15, cc[4]), (17, 11, cc[5]),
        (11, 10, cc[3]), (15, 15, cc[2]),
    ]:
        cv.set(sx, sy, sc)

    # Front U-yoke cradle strap & front rubber tire wheel (x=6..12, y=22..29)
    cv.line(7, 17, 10, 24, st[4])
    cv.line(8, 18, 11, 24, st[1])
    cv.ellipse_fill(8.5, 25.5, 3.3, 3.3, kr[0])
    cv.ellipse_fill(8.5, 25.5, 2.2, 2.2, kr[2])
    cv.rect(8, 25, 9, 26, st[5])  # bright steel wheel hub

    return cv.img


# ==============================================================================
# 3. mo2k-c18-diesel-generator (3x2 -> 48x32, Class A)
# Industrial bright-yellow soundproofed portable construction diesel generator
# box with exhaust stack, louvers, and heavy power cables
# ==============================================================================
def gen_diesel_generator() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    yl = P["yellow"]
    kr = P["kuro"]
    st = P["steel"]
    rd = P["red"]

    # Ground contact shadow
    cv.shadow_base(3, 26, 45, 30)

    # Heavy black steel skid base frame (x=4..41, y=24..28) with forklift pockets
    cv.rect(4, 24, 41, 28, kr[1])
    cv.hline(4, 41, 24, kr[3])
    cv.box_outline(4, 24, 41, 28, kr[0])
    # Forklift pockets (dark rectangular tunnels with steel sill highlight)
    for px0 in (11, 29):
        cv.rect(px0, 25, px0 + 5, 27, kr[0])
        cv.hline(px0, px0 + 5, 27, st[2])
    # Yellow/black corner hazard stripes on skid ends
    for sx in (5, 7, 38, 40):
        cv.vline(sx, 25, 27, yl[3])

    # Main soundproofed bright-yellow canopy box (x=4..41, y=5..24) — strict orthogonal Class A!
    # 1) 3/4 Top roof plane: y=5..11 (7px deep!)
    cv.rect(5, 5, 40, 11, yl[4])
    cv.hline(5, 40, 5, yl[1])       # top rear outline
    cv.hline(5, 39, 6, yl[5])       # upper-left sunlit roof sheen
    cv.vline(4, 6, 24, yl[0])       # left vertical straight edge
    cv.vline(41, 6, 24, yl[0])      # right vertical straight edge
    # Roof recessed panel seams, central crane lifting lug, and radiator cap
    cv.vline(17, 6, 10, yl[3])
    cv.vline(30, 6, 10, yl[3])
    # Central crane lifting eye bracket (x=21..25, y=6..9)
    cv.rect(21, 7, 25, 9, kr[1])
    cv.rect(22, 5, 24, 8, st[4])
    cv.set(23, 6, kr[0])            # eye hole
    # Bolted radiator filler cap (x=34..36, y=7..9)
    cv.rect(34, 7, 36, 9, kr[2])
    cv.set(35, 7, st[5])

    # Vertical steel exhaust muffler stack with rain flap (x=9..12, y=1..9) rising out of roof!
    cv.ellipse_fill(10.5, 8.5, 2.5, 1.3, kr[1])  # roof collar flange
    cv.vline(9, 2, 8, st[2])
    cv.vline(10, 2, 8, st[5])
    cv.vline(11, 2, 8, st[3])
    cv.vline(12, 2, 8, st[1])
    # Tilted rain-cap flap at y=1..2
    cv.hline(8, 12, 1, st[5])
    cv.set(13, 2, st[3])

    # 2) Crisp 1px bright front roof edge (y=11) + 1px dark eave overhang shadow (y=12)
    cv.hline(5, 40, 11, yl[5])
    cv.hline(5, 40, 12, yl[1])

    # 3) Front vertical machinery wall (y=13..23)
    cv.rect(5, 13, 40, 23, yl[3])
    cv.vline(5, 13, 23, yl[4])      # sunlit left corner highlight
    cv.vline(40, 13, 23, yl[2])     # shaded right corner
    cv.hline(5, 40, 23, yl[1])      # bottom seam above skid

    # Left double maintenance doors (x=7..23, y=14..22)
    cv.box_outline(7, 14, 23, 22, yl[1])
    cv.vline(15, 14, 22, yl[1])     # center door split
    # Acoustic intake louver grilles on left door
    for ly in range(15, 21, 2):
        cv.hline(9, 13, ly, kr[1])
        cv.hline(9, 13, ly + 1, yl[2])
    # Black T-handle door latches
    cv.rect(13, 18, 14, 19, kr[0])
    cv.rect(16, 18, 17, 19, kr[0])
    cv.set(14, 18, st[4])
    cv.set(16, 18, st[4])
    # High-voltage warning diamond/triangle & industrial stencil stripe on door 2
    cv.rect(18, 15, 21, 18, yl[5])
    cv.box_outline(18, 15, 21, 18, rd[3])
    cv.set(19, 16, rd[3])
    cv.set(20, 17, rd[3])
    cv.hline(18, 22, 20, kr[2])     # "150kVA" badge strip

    # Center-right recessed PLC control window & emergency stop (x=25..33, y=14..22)
    cv.rect(25, 14, 33, 20, kr[0])
    cv.box_outline(25, 14, 33, 20, st[2])
    # Glowing digital green/cyan LCD screen + 2 round white analog gauges
    cv.rect(26, 15, 29, 17, P["green"][2])
    cv.hline(26, 28, 16, P["green"][5])
    cv.set(31, 15, P["white"][6])
    cv.set(31, 16, P["glass"][5])
    cv.set(32, 15, P["white"][5])
    # Red mushroom E-Stop button below panel
    cv.set(26, 21, yl[5])
    cv.rect(27, 21, 28, 22, rd[3])
    cv.set(27, 21, rd[4])

    # Right acoustic exhaust louver grille + 3-phase power cable gland box (x=35..39)
    for ly in (14, 16, 18):
        cv.hline(35, 39, ly, kr[1])
    # Lower grey breaker terminal box (x=34..39, y=19..23)
    cv.rect(34, 19, 39, 23, st[2])
    cv.hline(34, 39, 19, st[4])
    # Color-coded 3-phase cam-lock sockets (red, yellow, blue)
    cv.set(35, 21, rd[4])
    cv.set(37, 21, yl[4])
    cv.set(38, 21, P["blue"][4])

    # Heavy black rubber high-amp power cables snaking from gland box onto ground (x=35..46, y=22..30)
    cable_pts = [
        (36, 22), (37, 24), (39, 26), (42, 27), (44, 26), (45, 28), (43, 29), (39, 29), (36, 29)
    ]
    for i in range(len(cable_pts) - 1):
        x0, y0 = cable_pts[i]
        x1, y1 = cable_pts[i + 1]
        cv.line(x0, y0, x1, y1, kr[0])
        cv.line(x0, y0 - 1, x1, y1 - 1, kr[2])
    # Yellow industrial inline plug coupler lying on ground at (44, 28)
    cv.rect(44, 27, 46, 29, yl[3])
    cv.set(45, 27, rd[3])

    return cv.img


# ==============================================================================
# 4. mo2k-c18-site-office-box (5x3 -> 80x48, Class A)
# White-and-blue prefabricated construction-site office cabin with aluminum
# window, air-conditioner unit, entrance step, and 'SITE OFFICE' plaque
# ==============================================================================
def gen_site_office_box() -> Image.Image:
    cv = Canvas(5, 3)  # 80x48
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    kr = P["kuro"]

    # Ground contact shadow across full footprint + entrance step
    cv.shadow_base(2, 41, 77, 45)
    cv.shadow_base(47, 44, 61, 47)

    # Concrete leveling pad blocks under corners & center (x=4..9, 37..42, 69..74 at y=41..43)
    for px0 in (4, 37, 69):
        cv.rect(px0, 41, px0 + 5, 43, P["concrete"][2])
        cv.hline(px0, px0 + 5, 41, P["concrete"][4])

    # --- MAIN PREFAB CONTAINER CABIN (x=3..75, y=3..41) — Strict Class A Orthogonal! ---
    # 1) 3/4 Roof Plane: y=3..12 (10px deep!)
    # Blue structural roof perimeter frame
    cv.rect(3, 3, 75, 12, bl[3])
    cv.hline(3, 75, 3, bl[0])        # back roof edge outline
    cv.hline(4, 74, 4, bl[4])        # rear frame inner highlight
    cv.vline(3, 4, 41, bl[0])        # strict vertical left outer outline
    cv.vline(75, 4, 41, bl[0])       # strict vertical right outer outline

    # Recessed corrugated cool-white roof sheet inside blue perimeter (x=6..72, y=5..11)
    cv.rect(6, 5, 72, 11, cw[3])
    cv.hline(6, 72, 5, cw[1])
    for rx in range(8, 72, 4):
        cv.vline(rx, 6, 11, cw[4])
        cv.vline(rx + 1, 6, 11, cw[2])
    # Rooftop ventilator mushroom cap & conduit junction on left-back roof (x=14..19, y=5..8)
    cv.rect(14, 6, 19, 8, st[3])
    cv.hline(15, 18, 5, st[5])
    cv.hline(14, 19, 8, st[1])

    # Four ISO container corner castings (3x3 corner blocks with dark twist-lock apertures)
    for cx0, cy0 in [(3, 3), (73, 3), (3, 11), (73, 11)]:
        cv.rect(cx0, cy0, cx0 + 2, cy0 + 2, bl[2])
        cv.set(cx0 + 1, cy0 + 1, bl[0])
        cv.set(cx0, cy0, bl[4])

    # 2) Crisp 1px bright front fascia lip (y=12) + 2px deep eave shadow (y=13..14)
    cv.hline(4, 74, 12, bl[5])
    cv.hline(4, 74, 13, bl[1])
    cv.hline(6, 72, 14, cw[1])       # cast eave shadow onto top of sandwich wall

    # 3) Front Vertical Sandwich-Panel Wall (y=15..40)
    # Left & right vertical blue structural corner columns (x=4..5 and x=73..74)
    cv.rect(4, 13, 5, 40, bl[3])
    cv.vline(4, 13, 40, bl[4])
    cv.rect(73, 13, 74, 40, bl[2])
    # Off-white insulated corrugated wall panels (x=6..72, y=15..38)
    cv.rect(6, 15, 72, 38, cw[4])
    cv.hline(6, 72, 15, cw[3])
    for wx in range(11, 72, 6):
        cv.vline(wx, 15, 38, cw[2])      # vertical sandwich panel joint
        cv.vline(wx + 1, 15, 38, cw[5])  # sunlit rib bevel
    # Subtle muddy construction splash weathering along lower wall (y=36..38)
    for wx in range(6, 73):
        if (wx * 7) % 5 == 0:
            cv.set(wx, 38, P["concrete"][3])
        if (wx * 11) % 9 == 0:
            cv.set(wx, 37, P["concrete"][4])
    # Bottom blue structural I-beam sill (y=39..40) with forklift slots
    cv.rect(4, 39, 74, 40, bl[2])
    cv.hline(4, 74, 39, bl[3])
    cv.hline(3, 75, 41, bl[0])
    for fx0 in (18, 28):
        cv.rect(fx0, 39, fx0 + 4, 40, kr[0])

    # --- 'SITE OFFICE' PLAQUE SIGNBOARD (x=7..46, y=15..22) ---
    cv.rect(7, 15, 46, 22, bl[1])
    cv.box_outline(7, 15, 46, 22, st[4])
    cv.hline(8, 45, 15, st[5])
    # Readable 3x5 pixel typography: "SITE OFFICE" (completely unobstructed!)
    draw_tiny_text(cv, 8, 16, "SITE OFFICE", wh[6], bl[0])

    # --- ALUMINUM SLIDING DOUBLE WINDOW (x=8..37, y=24..35) ---
    cv.rect(8, 24, 37, 35, st[5])       # outer aluminum frame
    cv.box_outline(7, 23, 38, 36, cw[1])
    cv.hline(8, 37, 35, st[3])          # window sill
    cv.hline(7, 38, 36, cw[2])          # sill under-shadow
    # Left & right glass panes (x=9..22 and x=24..36, y=25..34)
    for gx0, gx1 in [(9, 22), (24, 36)]:
        cv.rect(gx0, 25, gx1, 34, gl[1])
        # Warm lit interior office blinds / desk hint inside glass
        cv.rect(gx0 + 1, 26, gx1 - 1, 28, gl[2])
        for by in (27, 29):
            cv.hline(gx0 + 2, gx1 - 2, by, cw[3])
        # Warm yellow desk lamp glow in right pane
        if gx0 == 24:
            cv.rect(30, 31, 33, 33, P["yellow"][4])
            cv.set(31, 31, P["yellow"][5])
        # Crisp diagonal sky reflection streaks
        cv.line(gx0 + 2, 33, gx0 + 8, 26, gl[5])
        cv.line(gx0 + 3, 33, gx0 + 9, 26, gl[6])
        cv.line(gx0 + 7, 33, gx0 + 10, 30, gl[4])
    # Center sliding sash mullion
    cv.vline(23, 24, 35, st[5])
    cv.vline(22, 25, 34, st[2])

    # Safety bulletin / blueprint board posted between window & door (x=40..45, y=25..33)
    cv.rect(40, 25, 45, 33, P["green"][2])
    cv.box_outline(40, 25, 45, 33, st[2])
    cv.rect(41, 26, 44, 28, wh[5])
    cv.rect(41, 30, 44, 31, P["yellow"][4])

    # --- STEEL PERSONNEL ENTRANCE DOOR & DIAMOND-PLATE STEP (x=49..60, y=18..40) ---
    cv.rect(49, 18, 60, 40, cw[3])
    cv.box_outline(49, 18, 60, 40, bl[1])
    cv.rect(50, 19, 59, 39, cw[5])
    # Door upper vision window (x=52..57, y=21..27)
    cv.rect(52, 21, 57, 27, gl[1])
    cv.box_outline(51, 20, 58, 28, st[3])
    cv.line(53, 26, 56, 22, gl[5])
    # Yellow hardhat-required door decal & lever handle
    cv.rect(54, 30, 56, 32, P["yellow"][4])
    cv.hline(51, 52, 31, st[2])
    cv.set(51, 31, st[5])
    # Overhead rain drip awning above door (x=48..61, y=16..17)
    cv.hline(48, 61, 16, bl[4])
    cv.hline(48, 61, 17, bl[1])

    # Diamond-plate steel entrance step platform (x=48..61, y=41..45) — 3px 3/4 top tread + 2px riser!
    cv.rect(48, 41, 61, 43, st[4])  # 3/4 top tread
    for sx in range(49, 61, 2):
        cv.set(sx, 42, st[6])       # diamond tread glint
    cv.hline(48, 61, 44, st[2])     # front riser
    cv.box_outline(47, 41, 61, 45, st[0])
    # Pair of muddy work boots parked beside step (x=43..45, y=42..44)
    cv.rect(43, 42, 45, 44, P["wood"][2])
    cv.set(43, 42, P["wood"][4])

    # --- WALL-MOUNTED SPLIT AC CONDENSER UNIT (x=63..72, y=21..33) ---
    # Refrigerant insulated pipe conduit curving from upper wall (x=62, y=17) into AC unit
    cv.vline(62, 17, 25, wh[4])
    cv.vline(61, 17, 25, cw[1])
    # Steel L-brackets under AC
    cv.vline(64, 33, 36, st[2])
    cv.vline(70, 33, 36, st[2])
    # AC mini Class-A box: 3px 3/4 top lid (y=21..23) + front face (y=24..32)
    cv.rect(63, 21, 71, 23, wh[5])
    cv.hline(63, 71, 23, wh[6])
    cv.rect(63, 24, 71, 32, cw[4])
    cv.box_outline(62, 20, 72, 33, cw[0])
    # Dark circular condenser fan grille on left of AC (center 66, 28)
    cv.ellipse_fill(66, 28, 2.7, 2.7, kr[1])
    cv.set(66, 28, st[4])
    cv.set(65, 27, st[3])
    cv.set(67, 29, st[3])
    # Service louvers & brand badge on right of AC
    cv.set(70, 25, bl[3])
    cv.hline(70, 71, 28, cw[2])
    cv.hline(70, 71, 30, cw[2])

    return cv.img


# ==============================================================================
# 5. mo2k-c18-portable-toilet (2x3 -> 32x48, Class A)
# Classic royal-blue molded-plastic construction jobsite portable toilet cabin
# with white roof vent pipe and occupancy lock
# ==============================================================================
def gen_portable_toilet() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48
    bl = P["blue"]
    cw = P["coolwhite"]
    wh = P["white"]
    kr = P["kuro"]
    st = P["steel"]

    # Ground contact shadow
    cv.shadow_base(4, 42, 28, 46)

    # Heavy dark timber/HDPE skid base (x=4..27, y=41..44)
    cv.rect(4, 41, 27, 44, kr[2])
    cv.hline(4, 27, 41, kr[3])
    cv.box_outline(4, 41, 27, 44, kr[0])
    # Forklift slots & muddy boot threshold
    cv.rect(7, 42, 10, 43, kr[0])
    cv.rect(21, 42, 24, 43, kr[0])
    cv.hline(12, 19, 41, st[3])  # anti-slip threshold plate

    # --- WHITE PVC ROOF VENT STACK PIPE (back-right corner x=22..25, y=1..8) ---
    cv.vline(22, 2, 8, cw[1])
    cv.vline(23, 2, 8, wh[6])
    cv.vline(24, 2, 8, cw[3])
    cv.vline(25, 2, 8, cw[0])
    # Vent T-cap at y=1..2
    cv.rect(21, 1, 26, 2, cw[4])
    cv.hline(21, 26, 1, wh[6])
    cv.set(21, 2, cw[1])
    cv.set(26, 2, cw[1])

    # --- TRANSLUCENT WHITE MOLDED HDPE 3/4 ROOF CAP (x=5..26, y=5..12, 8px deep!) ---
    cv.rect(6, 5, 25, 12, cw[4])
    cv.hline(6, 25, 5, cw[1])        # rear roof edge
    cv.vline(5, 6, 12, cw[1])        # left roof outline
    cv.vline(26, 6, 12, cw[1])       # right roof outline
    # Sunlit molded dome crown & cross-drainage channels on 3/4 top face
    cv.rect(8, 6, 21, 10, cw[5])
    cv.hline(9, 19, 7, wh[6])
    cv.hline(8, 22, 9, cw[3])        # molded stiffening rib across roof top
    cv.vline(15, 6, 11, cw[3])       # center roof rib
    # Vent pipe collar shadow on roof right
    cv.rect(22, 6, 25, 8, cw[2])
    cv.vline(23, 5, 7, wh[6])
    # Crisp 1px bright front roof overhang rim (y=12) + 1px deep under-eave shadow (y=13)
    cv.hline(5, 26, 12, wh[6])
    cv.hline(5, 26, 13, bl[0])

    # --- ROYAL-BLUE MOLDED PLASTIC CABIN BODY (x=5..26, y=14..40) ---
    cv.rect(6, 14, 25, 40, bl[3])
    cv.vline(5, 13, 40, bl[0])       # strict vertical left outline
    cv.vline(26, 13, 40, bl[0])      # strict vertical right outline
    # Molded rounded corner pillars (left sunlit bl[4..5], right shaded bl[1..2])
    cv.vline(6, 14, 40, bl[4])
    cv.vline(7, 14, 40, bl[3])
    cv.vline(24, 14, 40, bl[2])
    cv.vline(25, 14, 40, bl[1])

    # Upper perimeter ventilation louver band (y=14..16)
    for lx in range(9, 23, 2):
        cv.set(lx, 15, bl[0])
        cv.set(lx, 16, bl[1])

    # Recessed front molded door (x=8..23, y=17..39)
    cv.box_outline(8, 17, 23, 39, bl[0])
    cv.rect(9, 18, 22, 38, bl[3])
    cv.hline(9, 22, 18, bl[4])
    # Heavy black spring hinges on left jamb (x=8, y=21..23 & 33..35)
    cv.rect(8, 21, 9, 23, kr[1])
    cv.rect(8, 33, 9, 35, kr[1])

    # Upper molded recessed door panel with crisp white restroom badge (x=11..20, y=20..27)
    cv.box_outline(11, 20, 20, 27, bl[2])
    cv.rect(14, 21, 17, 26, wh[5])
    cv.set(15, 22, bl[2])            # head
    cv.hline(15, 16, 24, bl[2])      # shoulders
    cv.vline(15, 24, 25, bl[2])      # torso

    # Lower molded vertical ribs on door (y=31..37)
    for rx in (11, 14, 17, 20):
        cv.vline(rx, 31, 37, bl[2])
        cv.vline(rx + 1, 31, 37, bl[4])

    # Rotary red/green occupancy indicator lock & black grab handle (x=19..22, y=28..30)
    cv.rect(19, 28, 22, 30, kr[1])
    cv.set(20, 29, P["red"][4])      # "OCCUPIED" red indicator window
    cv.set(21, 29, st[5])            # chrome latch knob

    # Subtle construction dust / mud splash near bottom of cabin (y=38..40)
    for mx in (7, 10, 15, 19, 23):
        cv.set(mx, 40, P["soil"][2])

    return cv.img


# ==============================================================================
# 6. mo2k-c18-brick-pallet-st (3x2 -> 48x32, Class A)
# Jobsite material staging pallet stacked neatly with terracotta red bricks,
# grey Portland cement sacks, and a metal mortar trough
# ==============================================================================
def gen_brick_pallet() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    br = P["brick"]
    wd = P["cedar"]
    dkw = P["wood"]
    cc = P["concrete"]
    st = P["steel"]
    kr = P["kuro"]

    # Ground shadows under pallet (left-center) and mortar trough (right)
    cv.shadow_base(2, 26, 33, 30)
    cv.shadow_base(33, 25, 46, 29)

    # --- HEAVY PINE SHIPPING PALLET (x=2..32, y=23..28) ---
    # 3/4 pallet deck slats peeking around cargo (y=23..25)
    cv.rect(2, 23, 32, 25, wd[4])
    cv.hline(2, 32, 23, wd[2])
    # Front pallet stringer & blocks + dark fork entry slots (y=25..28)
    cv.rect(2, 25, 32, 28, wd[3])
    cv.hline(2, 32, 25, wd[5])
    cv.box_outline(2, 24, 32, 28, dkw[0])
    # Two dark forklift openings
    cv.rect(7, 26, 14, 27, dkw[0])
    cv.rect(20, 26, 27, 27, dkw[0])

    # --- LEFT STACK: CUBIC TERRACOTTA RED MASONRY BRICK CUBE (x=3..18, y=5..24) ---
    # Class A 3/4 Top Plane of stacked bricks: y=5..11 (7px deep!)
    cv.rect(4, 5, 17, 11, br[5])
    cv.hline(3, 18, 4, br[0])        # rear outline
    cv.vline(3, 5, 24, br[0])        # strict vertical left outline
    cv.vline(18, 5, 24, br[0])       # strict vertical right outline
    # Individual brick top grid + dark core holes ("frogs") on 3/4 top face
    for by in (7, 9):
        cv.hline(4, 17, by, br[2])
    for bx in (8, 13):
        cv.vline(bx, 5, 11, br[2])
    for hx in (5, 7, 10, 12, 15, 16):
        cv.set(hx, 6, br[1])
        cv.set(hx, 8, br[1])
        cv.set(hx, 10, br[6])
    # 1px bright front brick-top edge (y=11)
    cv.hline(4, 17, 11, br[6])

    # Front vertical courses of terracotta bricks (y=12..24, 6 courses of 2px)
    for row, cy in enumerate(range(12, 24, 2)):
        tone = br[4] if row % 2 == 0 else br[3]
        cv.hline(4, 17, cy, tone)
        cv.hline(4, 17, cy + 1, br[2])
        # Staggered vertical brick joints
        offset = 2 if row % 2 == 0 else 0
        for jx in range(6 + offset, 17, 4):
            cv.vline(jx, cy, cy + 1, br[0])
            if jx + 1 <= 17:
                cv.set(jx + 1, cy, br[5])

    # Two taut black PET strapping bands wrapping over top & down front of brick cube (x=7, x=14)
    for sx in (7, 14):
        cv.vline(sx, 5, 24, kr[1])
        cv.set(sx, 11, st[5])        # metal crimp seal buckle at front edge!

    # --- MIDDLE STACK: 4 TIERS OF PLUMP PORTLAND CEMENT SACKS (x=19..31, y=8..24) ---
    # 3/4 Top sack surface (y=8..13, 6px deep!)
    cv.rect(20, 8, 30, 13, cc[5])
    cv.hline(20, 30, 7, cc[0])
    cv.vline(19, 8, 24, cc[0])
    cv.vline(31, 8, 24, cc[0])
    cv.hline(21, 29, 9, cc[6])       # sunlit kraft-grey sack crown
    # Printed red & blue industrial cement bag label on top sack
    cv.rect(22, 10, 28, 12, P["cream"][5])
    cv.hline(22, 28, 10, P["red"][3])
    cv.hline(23, 27, 11, P["blue"][3])
    cv.hline(20, 30, 13, cc[6])      # front pillow edge

    # 4 stacked front sack bellies (y=14..24)
    for sy in (14, 17, 20, 22):
        cv.hline(20, 30, sy, cc[4])
        cv.hline(20, 30, sy + 1, cc[2])
        cv.set(20, sy, P["cream"][3])   # kraft paper gusset corner
        cv.set(30, sy, P["cream"][2])
        cv.hline(23, 27, sy, P["red"][3])  # side label stripe
    cv.hline(20, 30, 24, cc[1])

    # --- RIGHT SIDE: GALVANIZED STEEL MORTAR TROUGH & TROWEL (x=33..46, y=15..28) ---
    # Strict Class-A 3/4 rectangular steel mortar tub:
    # Top open rim: x=33..46, y=15..21 (7px deep 3/4 opening!)
    cv.rect(33, 15, 46, 21, st[4])
    cv.box_outline(33, 15, 46, 21, st[1])
    cv.hline(34, 45, 21, st[6])      # bright front lip of tub
    # Wet rippled grey cement mortar inside trough (x=35..44, y=16..20)
    cv.rect(35, 16, 44, 20, cc[2])
    cv.hline(35, 44, 16, st[1])      # inner rear wall shadow
    cv.hline(36, 42, 18, cc[4])      # wet mortar swirl highlight
    cv.hline(38, 43, 19, cc[3])
    # Front vertical steel tub wall (y=22..27) splattered with mortar
    cv.rect(34, 22, 45, 27, st[2])
    cv.hline(34, 45, 22, st[1])
    cv.vline(34, 22, 27, st[3])
    cv.box_outline(33, 21, 46, 27, st[0])
    cv.set(37, 24, cc[4])
    cv.set(38, 25, cc[3])
    cv.set(42, 23, cc[4])
    # Mason's steel trowel with wooden handle resting across right rim (x=40..46, y=13..18)
    cv.rect(40, 16, 42, 18, st[5])   # triangular trowel blade dipped in mortar
    cv.line(43, 15, 46, 13, wd[4])   # wooden handle sticking out upper-right
    cv.set(46, 13, wd[6])

    return cv.img


# ==============================================================================
# 7. mo2k-c18-rebar-ibeam-stk (4x2 -> 64x32, Class A)
# Heavy construction-yard stack of primer-red structural steel H-beams and
# bundled ribbed rebar rods resting on timber cribbing
# ==============================================================================
def gen_rebar_ibeam_stk() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    br = P["brick"]
    rd = P["red"]
    st = P["steel"]
    wd = P["cedar"]
    dkw = P["wood"]
    yl = P["yellow"]

    # Ground contact shadow across timber cribbing & steel yard stack
    cv.shadow_base(3, 26, 61, 30)

    # --- THREE HEAVY TIMBER CRIBBING SLEEPERS (running front-to-back at x=9, 30, 50) ---
    for tx in (9, 30, 50):
        # Rear protruding sleeper tip above beams (y=4..6) for 3/4 depth anchor
        cv.rect(tx, 5, tx + 3, 6, wd[3])
        # Front protruding sleeper block under rebar & H-beams (y=25..29)
        cv.rect(tx, 25, tx + 4, 29, wd[3])
        cv.hline(tx, tx + 4, 25, wd[5])
        cv.box_outline(tx, 25, tx + 4, 29, dkw[0])
        cv.set(tx + 2, 27, dkw[2])   # wood end-grain pith ring

    def draw_hbeam(x0: int, x1: int, y_top: int) -> None:
        """
        Draws one heavy horizontal structural steel H-beam in strict 3/4 orthographic view:
        - y_top .. y_top+4 (5px): flat 3/4 top flange in red-oxide primer
        - y_top+5: 1px bright front edge of top flange
        - y_top+6 .. y_top+8 (3px): deeply recessed dark web channel
        - y_top+9 .. y_top+10 (2px): protruding lower flange lip + bottom outline
        - Left end (x0..x0+2): crisp machined steel 'I' cross-section profile!
        """
        # 5px 3/4 top flange
        cv.rect(x0, y_top, x1, y_top + 4, br[4])
        cv.hline(x0, x1, y_top, br[0])           # rear outline
        cv.hline(x0 + 1, x1 - 1, y_top + 1, rd[4])  # warm oxide sheen
        # Splice bolt holes near both ends of top flange
        for bx in (x0 + 4, x0 + 6, x1 - 5, x1 - 3):
            cv.set(bx, y_top + 2, br[1])
            cv.set(bx, y_top + 3, br[1])
        # Weathered bare-steel crane sling scrape marks on top flange
        cv.hline(x0 + 18, x0 + 21, y_top + 2, st[4])
        # 1px crisp front edge of top flange
        cv.hline(x0, x1, y_top + 5, br[6])
        # 3px recessed web cavity (dark shadow under upper flange overhang)
        cv.rect(x0 + 1, y_top + 6, x1 - 1, y_top + 8, br[1])
        cv.hline(x0 + 1, x1 - 1, y_top + 8, br[2])
        # Protruding lower flange top step & front edge
        cv.hline(x0, x1, y_top + 9, br[5])
        cv.hline(x0, x1, y_top + 10, br[0])
        # Crisp machined bare-steel 'H/I' cut end profile at left & right vertical edges
        for ex in (x0, x1):
            cv.vline(ex, y_top, y_top + 10, br[0])
        # Left cut-steel I-profile highlight (st[5])
        cv.hline(x0, x0 + 2, y_top + 5, st[5])
        cv.vline(x0 + 1, y_top + 6, y_top + 8, st[4])
        cv.hline(x0, x0 + 2, y_top + 9, st[5])
        # White chalk mill-stencil marks in web ("H-300")
        for sx in range(x0 + 11, x0 + 17, 2):
            cv.set(sx, y_top + 7, P["coolwhite"][4])

    # --- BACK/LOWER H-BEAM (y=12..22) + WOOD DUNNAGE SPACERS + UPPER H-BEAM (y=3..13) ---
    draw_hbeam(3, 57, 12)
    # Timber spacer battens resting on lower H-beam flange under upper H-beam
    for sx in (11, 31, 49):
        cv.rect(sx, 11, sx + 3, 13, wd[4])
        cv.vline(sx, 11, 13, dkw[1])
    # Upper stacked H-beam (x=5..55, y=3..13) — massive combined 3/4 structural steel presence!
    draw_hbeam(5, 55, 3)

    # --- FOREGROUND: BUNDLED RIBBED STEEL REBAR RODS WITH YELLOW SAFETY CAPS (x=6..61, y=19..27) ---
    # 6px-thick multi-rod cylindrical bundle resting on front of timber cribbing
    cv.rect(6, 19, 59, 26, st[1])
    # Individual ribbed rebar strands (alternating gunmetal steel, bright rib flecks, warm rust patina)
    strand_rows = [
        (19, st[0], st[2]),
        (20, st[4], st[5]),   # sunlit top rods
        (21, st[3], P["cha"][4]),
        (22, st[5], st[3]),   # bright front-top rod
        (23, st[2], P["cha"][3]),
        (24, st[3], st[4]),
        (25, st[1], st[2]),
        (26, st[0], st[0]),
    ]
    for ry, c_main, c_rib in strand_rows:
        for rx in range(7, 59):
            cv.set(rx, ry, c_rib if (rx + ry) % 3 == 0 else c_main)
    # Left dark cut rod cluster ends
    for ry in range(20, 26):
        cv.set(6, ry, st[0])
        cv.set(7, ry, st[4] if ry % 2 == 0 else P["cha"][3])

    # Three tight galvanized binding wire wraps around the rebar bundle
    for wx in (16, 36, 52):
        cv.vline(wx, 19, 26, st[6])
        cv.vline(wx + 1, 19, 26, st[2])
        cv.set(wx, 18, st[5])  # twisted wire pigtail knot

    # Waterproof white mill-spec tag dangling from front wire at x=24..27, y=23..27
    cv.rect(24, 23, 27, 27, P["white"][5])
    cv.box_outline(24, 23, 27, 27, st[2])
    cv.hline(25, 26, 25, rd[3])

    # Iconic bright-yellow plastic OSHA rebar mushroom safety end-caps on right tips (x=58..61, y=19..26)!
    for cy in (19, 22, 24):
        cv.rect(59, cy, 61, cy + 1, yl[4])
        cv.set(60, cy, yl[5])
        cv.set(58, cy, yl[2])
        cv.set(61, cy + 1, yl[1])

    return cv.img


# ==============================================================================
# 8. mo2k-c18-site-fence-rpp (4x3 -> 64x48, Class B)
# Tall light-grey ribbed construction perimeter noise-barrier wall panel striped
# with yellow/black base and 'SAFETY FIRST' green banner
# ==============================================================================
def gen_site_fence_rpp() -> Image.Image:
    cv = Canvas(4, 3)  # 64x48
    cw = P["coolwhite"]
    cc = P["concrete"]
    st = P["steel"]
    yl = P["yellow"]
    kr = P["kuro"]
    gr = P["green"]
    wh = P["white"]

    # Ground contact shadow
    cv.shadow_base(2, 43, 62, 47)

    # --- CLASS B HEAVY LOWER BASE: PRECAST CONCRETE JERSEY FOUNDATION (x=2..61, y=35..45) ---
    # 5px deep 3/4 concrete footing top ledge (y=35..39) supporting the thin upper wall!
    cv.rect(2, 35, 61, 39, cc[4])
    cv.hline(2, 61, 35, cc[1])       # rear footing outline
    cv.hline(3, 60, 36, cc[5])       # sunlit top concrete slab
    cv.hline(2, 61, 39, cc[6])       # 1px crisp front bevel edge of concrete base
    # Expansion joint grooves dividing concrete base into 2 heavy precast blocks (x=31)
    cv.vline(31, 35, 45, cc[1])
    cv.vline(32, 36, 44, cc[5])

    # Vertical front face of base (y=40..45) painted in bold diagonal YELLOW / BLACK hazard stripes!
    for y in range(40, 45):
        for x in range(3, 61):
            band = ((x + y) // 3) % 2
            if band == 0:
                cv.set(x, y, yl[4] if y == 40 else yl[3])
            else:
                cv.set(x, y, kr[2] if y == 40 else kr[1])
    cv.box_outline(2, 35, 61, 45, kr[0])
    cv.hline(3, 60, 39, cc[6])       # keep crisp top-front lip bright

    # --- CLASS B THIN UPPER PANEL: TALL LIGHT-GREY RIBBED RPP NOISE-BARRIER WALL (x=4..59, y=5..37) ---
    # Slim 3px galvanized steel C-channel top cap (y=5..7: proportional Class-B thin wall cap, NOT a 8px roof!)
    cv.rect(4, 5, 59, 7, st[4])
    cv.hline(4, 59, 5, st[1])        # rear cap edge
    cv.hline(5, 58, 6, st[6])        # gleaming galvanized top strip
    cv.hline(4, 59, 7, st[5])        # front lip
    cv.hline(4, 59, 8, st[1])        # 1px under-cap shadow onto RPP panels

    # Modular vertical RPP ribbed acoustic plastic panels (y=9..36)
    cv.rect(5, 9, 58, 36, cw[4])
    for px in range(6, 58):
        m = (px - 6) % 4
        if m == 0:
            cv.vline(px, 9, 36, cw[5])   # sunlit vertical rib crest
        elif m == 1:
            cv.vline(px, 9, 36, cw[4])
        elif m == 2:
            cv.vline(px, 9, 36, cw[2])   # rib shadow groove
        else:
            cv.vline(px, 9, 36, cw[3])
    # Horizontal galvanized tie-rail clamp bar across mid-wall (y=29..30) & base channel (y=36..37)
    cv.hline(5, 58, 30, st[4])
    cv.hline(5, 58, 31, cw[1])
    cv.rect(4, 36, 59, 37, st[3])
    cv.hline(4, 59, 37, st[1])

    # Three structural galvanized H-beam uprights (left x=4..6, center x=30..32, right x=57..59)
    for ux in (4, 30, 57):
        cv.vline(ux, 5, 38, st[1])
        cv.vline(ux + 1, 5, 38, st[5])
        cv.vline(ux + 2, 5, 38, st[2])
        # Anchor baseplate bolted onto the 3/4 concrete ledge at y=37..38
        cv.rect(ux - 1, 37, ux + 3, 38, st[3])
        cv.set(ux - 1, 37, st[5])
        cv.set(ux + 3, 37, st[1])

    # Twin solar red/amber construction warning beacon lamps atop left & right posts (y=2..4)
    for bx in (4, 57):
        cv.rect(bx, 4, bx + 2, 5, kr[1])
        cv.rect(bx, 2, bx + 2, 3, P["red"][3])
        cv.set(bx + 1, 2, P["orange"][5])

    # --- GREEN 'SAFETY FIRST' VINYL BANNER (x=9..54, y=11..27) ---
    # Banner drop shadow on ribbed RPP wall
    cv.hline(10, 55, 28, cw[1])
    cv.vline(55, 12, 28, cw[1])
    # Rich safety-green vinyl cloth + crisp white safety border
    cv.rect(9, 11, 54, 27, gr[2])
    cv.rect(10, 12, 53, 19, gr[3])   # slightly brighter upper half
    cv.box_outline(9, 11, 54, 27, gr[0])
    cv.box_outline(10, 12, 53, 26, wh[5])
    # Corner grommet tie ropes clipped to RPP ribs
    for gx, gy in [(10, 12), (53, 12), (10, 26), (53, 26)]:
        cv.set(gx, gy, st[5])

    # White circle + green safety cross emblem on left of banner (x=12..18, y=15..23)
    cv.rect(12, 16, 18, 22, wh[6])
    cv.hline(13, 17, 15, wh[6])
    cv.hline(13, 17, 23, wh[6])
    # Green cross inside white badge
    cv.hline(13, 17, 19, gr[3])
    cv.vline(15, 17, 21, gr[3])

    # Crisp 3x5 pixel lettering: "SAFETY" (y=14..18) and "FIRST" (y=20..24)
    draw_tiny_text(cv, 22, 14, "SAFETY", wh[6], gr[0])
    draw_tiny_text(cv, 24, 20, "FIRST", yl[5], gr[0])

    return cv.img


# ==============================================================================
# 9. mo2k-c18-light-tower-job (2x4 -> 32x64, Class C)
# Wheeled yellow construction-site telescoping floodlight trailer mast beaming
# bright white halogen work lamps downward
# ==============================================================================
def gen_light_tower_job() -> Image.Image:
    cv = Canvas(2, 4)  # 32x64
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Ground contact shadow under trailer & extended outriggers
    cv.shadow_base(2, 57, 29, 62)

    # --- EXTENDED OUTRIGGER STABILIZER JACKS (left x=2..6, right x=25..29, front hitch x=14..17) ---
    # Left & right outrigger arms + vertical screw jacks + foot pads
    cv.hline(3, 7, 54, kr[2])
    cv.hline(24, 28, 54, kr[2])
    for ox in (3, 28):
        cv.vline(ox, 53, 59, st[4])
        cv.vline(ox + (1 if ox < 16 else -1), 53, 59, st[1])
        cv.hline(ox - 1, ox + 1, 59, yl[3])
        cv.hline(ox - 1, ox + 1, 60, kr[0])

    # --- COMPACT YELLOW GENERATOR TRAILER BASE (x=7..24, y=43..56) ---
    # Left & right rubber trailer wheels with yellow steel fenders (x=4..7 & x=24..27, y=49..58)
    for wx0, wx1 in [(4, 6), (25, 27)]:
        cv.hline(wx0, wx1, 48, yl[4])    # fender top
        cv.rect(wx0, 49, wx1, 57, kr[0])
        cv.vline(wx0 + 1, 50, 56, kr[2])
        cv.rect(wx0 + 1, 52, wx0 + 1, 54, st[4])  # wheel hub

    # Yellow engine canopy box (3/4 top lid y=43..47 + front louvered doors y=48..55)
    cv.rect(7, 43, 24, 47, yl[4])
    cv.hline(8, 23, 44, yl[5])
    cv.box_outline(7, 43, 24, 55, yl[0])
    cv.hline(8, 23, 47, yl[5])           # front roof edge
    cv.hline(8, 23, 48, yl[1])           # eave shadow
    cv.rect(8, 49, 23, 54, yl[3])
    # Acoustic louvers + green run LED + red E-stop on trailer body
    for ly in (50, 52):
        cv.hline(9, 14, ly, kr[1])
        cv.hline(18, 22, ly, kr[1])
    cv.set(16, 50, P["green"][4])
    cv.set(16, 52, P["red"][4])
    # Front tow hitch drawbar tongue & tongue jack wheel (x=14..17, y=55..61)
    cv.vline(15, 55, 60, kr[2])
    cv.vline(16, 55, 60, kr[0])
    cv.rect(14, 59, 17, 61, kr[1])
    cv.set(15, 57, yl[4])

    # --- TELESCOPING 3-STAGE GALVANIZED STEEL MAST (x=14..17, y=13..44) ---
    # Mast base socket & hand-winch crank drum (y=36..44)
    cv.rect(13, 39, 18, 44, kr[2])
    cv.vline(14, 39, 44, kr[3])
    # Hand winch drum & orange crank knob on right of mast (x=18..21, y=35..38)
    cv.rect(18, 35, 20, 38, st[3])
    cv.box_outline(18, 35, 20, 38, st[0])
    cv.set(21, 36, P["orange"][4])

    # Stage 1 outer mast (y=26..39, 4px wide)
    cv.vline(14, 26, 39, st[1])
    cv.vline(15, 26, 39, st[5])
    cv.vline(16, 26, 39, st[3])
    cv.vline(17, 26, 39, st[0])
    cv.hline(13, 18, 26, yl[3])      # locking collar

    # Stage 2 inner telescoping mast (y=13..25, 2px core + 1px dark outline)
    cv.vline(14, 13, 25, st[1])
    cv.vline(15, 13, 25, st[6])
    cv.vline(16, 13, 25, st[3])

    # Coiled black rubber power cord spiraling neatly around telescoping mast!
    for cy in range(15, 38, 4):
        cv.set(13, cy, kr[1])
        cv.set(14, cy + 1, kr[0])
        cv.set(17, cy + 2, kr[0])
        cv.set(18, cy + 3, kr[1])

    # --- TOP T-BAR CROSSARM & 4 BLAZING HALOGEN FLOODLIGHT HEADS (y=2..16) ---
    # Horizontal galvanized cross-arm bar (x=4..27, y=12..13)
    cv.hline(4, 27, 12, st[5])
    cv.hline(4, 27, 13, st[1])
    cv.rect(14, 11, 17, 14, yl[4])   # center T-junction bracket

    # Four rectangular die-cast floodlight heads:
    # Upper pair: left (x=5..13, y=2..9), right (x=18..26, y=2..9)
    # Lower outer pair slung under crossarm ends: left (x=2..9, y=14..20), right (x=22..29, y=14..20)
    lamp_specs = [
        (5, 2, 13, 9),
        (18, 2, 26, 9),
        (2, 14, 9, 20),
        (22, 14, 29, 20),
    ]
    for x0, y0, x1, y1 in lamp_specs:
        # 2px 3/4 dark finned die-cast aluminum top housing + outer visor frame
        cv.rect(x0, y0, x1, y1, kr[1])
        cv.hline(x0 + 1, x1 - 1, y0, st[3])      # top cooling fins highlight
        cv.hline(x0 + 1, x1 - 1, y0 + 1, kr[2])  # 3/4 housing depth
        cv.box_outline(x0, y0, x1, y1, kr[0])
        # Blazing white-gold halogen reflector face tilted slightly downward
        cv.rect(x0 + 1, y0 + 2, x1 - 1, y1 - 1, cw[5])
        cv.rect(x0 + 2, y0 + 3, x1 - 2, y1 - 1, wh[6])
        # Warm halogen bulb filament core + golden visor rim reflection
        mx = (x0 + x1) // 2
        my = (y0 + 2 + y1 - 1) // 2
        cv.set(mx, my, yl[5])
        cv.set(mx - 1, my, wh[6])
        cv.hline(x0 + 1, x1 - 1, y1, yl[5])      # bright downward glare on lower visor lip!

    # Mounting brackets linking upper lamps to crossarm
    cv.vline(9, 10, 11, st[3])
    cv.vline(22, 10, 11, st[3])

    return cv.img


# ==============================================================================
# 10. mo2k-c18-cable-spool-big (2x2 -> 32x32, Class C)
# Giant weathered wooden industrial cable drum spool wound thickly with heavy
# black high-voltage underground power cable
# ==============================================================================
def gen_cable_spool_big() -> Image.Image:
    cv = Canvas(2, 2)  # 32x32
    wd = P["cedar"]
    dkw = P["wood"]
    kr = P["kuro"]
    st = P["steel"]
    yl = P["yellow"]

    # Ground contact shadow under wooden reel & unspooled cable tail
    cv.shadow_base(3, 26, 30, 30)

    # --- 3/4 REAR WOODEN FLANGE CRESCENT (center=(14, 11.5), rx=10.5, ry=9.5) ---
    # Shifted up by 7.5px relative to front flange (center=(14, 19.0)) so you clearly see the
    # 7px-deep cylindrical top drum of thick black HV cable windings between the two wooden wheels!
    for y in range(1, 18):
        for x in range(3, 26):
            nx = (x - 14.0) / 10.5
            ny = (y - 11.5) / 9.5
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.78:
                    cv.set(x, y, dkw[0])
                elif x < 14:
                    cv.set(x, y, wd[4])
                else:
                    cv.set(x, y, dkw[2])

    # --- 3/4 CYLINDRICAL DRUM CORE WOUND WITH THICK BLACK HIGH-VOLTAGE CABLE ---
    # Spans between rear flange (cy=11.8) and front flange (cy=18.8), radius (rx=9.2, ry=8.2)
    for y in range(3, 23):
        for x in range(4, 25):
            in_band = False
            for step in range(8):
                cy = 12.0 + step * 1.0
                nx = (x - 14.0) / 9.1
                ny = (y - cy) / 8.2
                if nx * nx + ny * ny <= 1.0:
                    in_band = True
                    break
            if in_band:
                coil_idx = (y + (1 if abs(x - 14) > 5 else 0)) % 2
                if abs(x - 14) >= 8:
                    col = kr[0]
                elif coil_idx == 0:
                    col = kr[0] if x > 15 else kr[1]
                else:
                    if 8 <= x <= 13 and y <= 10:
                        col = st[4]
                    elif x <= 16:
                        col = kr[3]
                    else:
                        col = kr[2]
                cv.set(x, y, col)

    # --- FRONT CIRCULAR WEATHERED WOODEN SPOOL FLANGE (center=(14.0, 19.0), rx=10.5, ry=9.8) ---
    for y in range(9, 30):
        for x in range(3, 26):
            dx = x - 14.0
            dy = y - 19.0
            nx = dx / 10.5
            ny = dy / 9.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.83:
                    # Outer iron-bound / weathered dark timber rim
                    col = dkw[0] if (dy > -2 or dx > 3) else dkw[2]
                elif d2 >= 0.68:
                    # Outer laminated plank ring bevel
                    col = wd[5] if (dx + dy < -2) else (wd[3] if dx < 3 else wd[2])
                else:
                    # Weathered pine radial planks with horizontal plank seams every 3px
                    if y in (13, 16, 21, 24):
                        col = dkw[2]
                    elif dx + dy < -3:
                        col = wd[5]
                    elif dx + dy < 4:
                        col = wd[4]
                    else:
                        col = wd[2]
                cv.set(x, y, col)

    # Cross-batten timber reinforcement planks & 4 steel tie-rod bolts on front wooden disc
    cv.hline(7, 21, 18, wd[3])
    cv.hline(7, 21, 19, dkw[2])
    for bx, by in [(10, 15), (18, 15), (10, 22), (18, 22)]:
        cv.set(bx, by, st[4])
        cv.set(bx, by + 1, kr[0])

    # Red industrial high-voltage stencil mark ("HV") on upper plank of front wheel
    cv.hline(12, 16, 12, P["red"][3])
    cv.set(13, 11, P["red"][3])
    cv.set(15, 11, P["red"][3])

    # Central heavy cast-iron spindle hub & dark axle bore hole (center 14, 18..19)
    cv.ellipse_fill(14.0, 18.5, 2.7, 2.5, st[2])
    cv.set(13, 17, st[5])
    cv.set(14, 17, st[5])
    cv.rect(13, 18, 15, 19, kr[0])   # deep center axle hole

    # Two bright yellow timber wheel-chock wedges under front flange (x=6..9 & x=19..22, y=27..29)
    for cx0 in (6, 19):
        cv.rect(cx0, 27, cx0 + 3, 29, yl[3])
        cv.hline(cx0, cx0 + 3, 27, yl[4])
        cv.box_outline(cx0, 27, cx0 + 3, 29, yl[0])

    # --- HEAVY BLACK HIGH-VOLTAGE CABLE TAIL UNWINDING ONTO GROUND (x=19..30, y=22..29) ---
    tail_pts = [(19, 25), (22, 26), (25, 25), (28, 26), (29, 28), (26, 29), (23, 28)]
    for i in range(len(tail_pts) - 1):
        x0, y0 = tail_pts[i]
        x1, y1 = tail_pts[i + 1]
        cv.line(x0, y0, x1, y1, kr[0])
        cv.line(x0, y0 - 1, x1, y1 - 1, kr[3])
    # Red warning tape collar & exposed copper conductor strands at stripped tip (x=22..23, y=28)
    cv.set(24, 28, P["red"][4])
    cv.set(22, 28, P["orange"][4])
    cv.set(21, 28, P["orange"][5])

    return cv.img


ITEMS = [
    ("mo2k-c18-scaffold-frame", 4, 3, "C", gen_scaffold_frame),
    ("mo2k-c18-cement-mixer-or", 2, 2, "C", gen_cement_mixer),
    ("mo2k-c18-diesel-generator", 3, 2, "A", gen_diesel_generator),
    ("mo2k-c18-site-office-box", 5, 3, "A", gen_site_office_box),
    ("mo2k-c18-portable-toilet", 2, 3, "A", gen_portable_toilet),
    ("mo2k-c18-brick-pallet-st", 3, 2, "A", gen_brick_pallet),
    ("mo2k-c18-rebar-ibeam-stk", 4, 2, "A", gen_rebar_ibeam_stk),
    ("mo2k-c18-site-fence-rpp", 4, 3, "B", gen_site_fence_rpp),
    ("mo2k-c18-light-tower-job", 2, 4, "C", gen_light_tower_job),
    ("mo2k-c18-cable-spool-big", 2, 2, "C", gen_cable_spool_big),
]


def verify_local(name: str, img: Image.Image, w_tiles: int, h_tiles: int) -> None:
    assert img.size == (w_tiles * 16, h_tiles * 16), f"{name}: wrong size {img.size}"
    px = img.load()
    pv = 0
    av = 0
    blk = 0
    opaque = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a != 255:
                av += 1
            opaque += 1
            if (r, g, b) == (0, 0, 0):
                blk += 1
            if (r, g, b) not in ALLOWED_RGB:
                pv += 1
    assert pv == 0 and av == 0 and blk == 0 and opaque > 0, (
        f"{name}: pv={pv}, av={av}, blk={blk}, opaque={opaque}"
    )


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> Path:
    scale = 4
    cols = 4
    cell_w = 5 * 16 * scale + 36  # fits up to 5x4 tiles at 4x comfortably
    cell_h = 4 * 16 * scale + 58
    rows = (len(rendered) + cols - 1) // cols
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 36, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c18_b05 (Construction Site 10 pcs) | 4x QA Preview | fable-city.json locked",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, wt, ht, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card background
        draw.rectangle(
            [cx0, cy0, cx0 + cell_w - 12, cy0 + cell_h - 12],
            fill=(48, 50, 64, 255),
            outline=(84, 88, 108, 255),
            width=1,
        )

        # Scaled sprite area centered in card
        up_w, up_h = img.width * scale, img.height * scale
        sx = cx0 + (cell_w - 12 - up_w) // 2
        sy = cy0 + 26 + (cell_h - 46 - up_h) // 2

        # Checkerboard & 16px tile grid inside sprite footprint
        for ty in range(ht * 2):
            for tx in range(wt * 2):
                c_bg = (62, 64, 78, 255) if (tx + ty) % 2 == 0 else (55, 57, 70, 255)
                bx0 = sx + tx * 8 * scale
                by0 = sy + ty * 8 * scale
                draw.rectangle([bx0, by0, bx0 + 8 * scale - 1, by0 + 8 * scale - 1], fill=c_bg)
        for tx in range(wt + 1):
            gx = sx + tx * 16 * scale
            draw.line([(gx, sy), (gx, sy + up_h)], fill=(92, 96, 118, 255), width=1)
        for ty in range(ht + 1):
            gy = sy + ty * 16 * scale
            draw.line([(sx, gy), (sx + up_w, gy)], fill=(92, 96, 118, 255), width=1)

        up = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (sx, sy))

        label = f"{item_id.replace('mo2k-c18-', '')} ({wt}x{ht} Cls-{fcls})"
        draw.text((cx0 + 8, cy0 + 7), label, fill=(230, 232, 240, 255), font=font)

    out_path = BATCH_DIR / "preview_4x.png"
    sheet.save(out_path)
    return out_path


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        img = fn()
        verify_local(item_id, img, wt, ht)
        out_file = PIECES_DIR / f"{item_id}.png"
        img.save(out_file)
        rendered.append((item_id, wt, ht, fcls, img))
        print(f"OK {item_id}.png ({img.width}x{img.height}, Class {fcls})")

    sheet_path = build_preview_4x(rendered)
    print(f"Saved 4x preview -> {sheet_path}")


if __name__ == "__main__":
    main()
