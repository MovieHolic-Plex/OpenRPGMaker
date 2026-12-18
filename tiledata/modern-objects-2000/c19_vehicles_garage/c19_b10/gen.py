#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Modern Objects 2000 — Category 19 (c19_vehicles_garage), Batch c19_b10
(차량 정비·모빌리티 소품 비네트 10종)

Strict rules:
- 100% of opaque pixels locked to harness/object-gen-v2/palettes/fable-city.json (pv=0)
- Binary alpha only: 0 or 255 (av=0)
- ZERO pure black #000000 (0px)
- Form-Class A/B/C 3/4 orthographic perspective with top-left light & bottom-right drop shadow
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    PAL_RAW = json.load(f)["ramps"]

P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in PAL_RAW.items()
}
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must not exist in palette"

TRANSPARENT = (0, 0, 0, 0)
SHADOW = P["asphalt"][0]      # #1c1a2c grounded opaque drop shadow
SHADOW_MID = P["asphalt"][1]  # #2a2838 secondary contact shadow


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px_access = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px_access[x, y] = TRANSPARENT
            else:
                assert c[:3] in ALLOWED_RGB and c[:3] != (0, 0, 0), f"Illegal RGB {c}"
                self.px_access[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0
                ny = (y - cy) / ry if ry > 0 else 0
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] = SHADOW):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.get(x, y)[3] == 0:
                    self.px(x, y, c)

    def save(self, path: Path):
        # Final strict pixel audit
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.px_access[x, y]
                assert a in (0, 255), f"Alpha violation at ({x},{y}): {a}"
                if a == 255:
                    assert (r, g, b) in ALLOWED_RGB, f"Palette violation at ({x},{y}): {(r,g,b)}"
                    assert (r, g, b) != (0, 0, 0), f"Pure black at ({x},{y})"
        self.img.save(path, "PNG")


# ==============================================================================
# 1. mo2k-c19-floor-jack-stands (2x1 = 32x16, Form-Class C)
# Classic crimson hydraulic rolling garage floor jack with long lever handle
# paired with two blue steel axle jack stands.
# ==============================================================================
def gen_floor_jack_stands() -> Canvas:
    c = Canvas(32, 16)
    red = P["red"]
    steel = P["steel"]
    kuro = P["kuro"]
    blue = P["blue"]
    navy = P["navy"]
    yel = P["yellow"]

    # Ground contact shadows
    c.rect(7, 13, 20, 14, SHADOW)
    c.rect(21, 10, 26, 11, SHADOW)
    c.rect(24, 13, 30, 14, SHADOW)

    # --- Long angled pump lever handle (top-left x=1..10, y=1..9) ---
    # Black foam grip + red end cap at top-left
    c.px(1, 1, red[3])
    c.px(2, 1, kuro[2])
    c.px(1, 2, kuro[1])
    c.line(2, 2, 5, 5, kuro[1])
    c.line(3, 2, 5, 4, kuro[3])
    # Chrome lower shaft angling into hydraulic yoke
    c.line(5, 5, 9, 9, steel[5])
    c.line(6, 5, 9, 8, steel[6])
    c.line(5, 6, 8, 9, steel[1])

    #Handle socket yoke
    c.rect(8, 8, 10, 11, steel[2])
    c.px(9, 8, steel[5])
    c.px(9, 9, steel[4])

    # --- Crimson Hydraulic Floor Jack Chassis (x=7..20, y=7..13) ---
    # Rear body housing (tall side plates + hydraulic cylinder visible inside 3/4 top)
    c.rect(7, 8, 13, 12, red[0])
    c.rect(8, 7, 13, 9, red[4])     # 3/4 top flange & cylinder deck
    c.hline(8, 12, 7, red[5])       # top-left lit edge
    c.rect(10, 8, 13, 9, steel[3])  # inner silver hydraulic ram block
    c.px(11, 8, steel[5])
    # Front tapered side-frame arms extending right (x=13..19, y=8..12)
    c.rect(13, 9, 19, 12, red[0])
    c.hline(13, 17, 8, red[4])      # 3/4 upper arm top plane
    c.hline(13, 16, 9, red[5])      # bright front-top bevel
    c.hline(8, 18, 10, red[3])      # crimson side plate upper
    c.hline(8, 18, 11, red[2])      # crimson side plate lower
    c.hline(8, 17, 12, red[1])      # dark bottom skirt
    c.px(12, 10, steel[5])          # pivot bolt
    c.px(15, 10, white_dot := P["white"][5])  # tiny warning label decal

    # Lifting arm & round steel saddle cup at nose (x=16..20, y=7..9)
    c.rect(16, 7, 20, 8, steel[4])
    c.hline(17, 19, 7, steel[6])    # bright saddle rim crown
    c.px(18, 8, steel[1])           # recessed saddle center cup
    c.px(16, 8, steel[1])
    c.px(20, 8, steel[1])

    # Rolling steel wheels (rear caster & large front roller)
    # Rear swivel caster (x=8..9, y=12..14)
    c.rect(8, 12, 9, 14, kuro[0])
    c.px(8, 12, steel[4])
    c.px(8, 13, steel[3])
    # Front steel roller wheel (x=17..19, y=11..14)
    c.rect(17, 11, 19, 14, kuro[0])
    c.rect(17, 12, 18, 13, steel[4])
    c.px(17, 12, steel[6])
    c.px(18, 13, steel[2])

    # --- Pair of Blue Steel Axle Jack Stands (3/4 depth offset: back & front) ---
    def draw_jack_stand(bx: int, by: int, bright: bool):
        # Ratchet saddle column at top (bx+1..bx+3, by..by+2)
        c.px(bx + 1, by, steel[5] if bright else steel[4])
        c.px(bx + 3, by, steel[4] if bright else steel[3])
        c.hline(bx + 1, bx + 3, by + 1, steel[3] if bright else steel[2])
        c.vline(bx + 2, by + 1, by + 3, steel[4] if bright else steel[3])
        c.px(bx + 2, by + 2, steel[1])  # ratchet tooth notch
        # Locking pawl handle
        c.px(bx + 4, by + 3, yel[4] if bright else yel[3])

        # Blue welded pyramid body (5px wide at bottom, 3px wide at neck)
        b_out = navy[0]
        b_dark = blue[1]
        b_mid = blue[3] if bright else blue[2]
        b_lit = blue[4] if bright else blue[3]
        b_hi = blue[5] if bright else blue[4]

        # Neck collar (y = by+3)
        c.hline(bx + 1, bx + 3, by + 3, b_out)
        c.px(bx + 1, by + 3, b_hi)
        c.px(bx + 2, by + 3, b_lit)
        # Upper pyramid (y = by+4..by+5)
        c.rect(bx + 1, by + 4, bx + 3, by + 5, b_mid)
        c.vline(bx + 1, by + 4, by + 5, b_lit)
        c.vline(bx + 3, by + 4, by + 5, b_dark)
        # Splayed 4-leg base (y = by+6..by+8)
        c.rect(bx, by + 6, bx + 4, by + 7, b_mid)
        c.vline(bx, by + 6, by + 8, b_lit)
        c.px(bx + 1, by + 6, b_hi)
        c.vline(bx + 4, by + 6, by + 8, b_out)
        c.px(bx + 3, by + 7, b_dark)
        # Center hollow cutout between front legs at bottom
        c.px(bx + 2, by + 7, b_out)
        c.px(bx + 2, by + 8, SHADOW)
        # Corner foot pads
        c.px(bx, by + 8, b_dark)
        c.px(bx + 1, by + 8, b_mid)
        c.px(bx + 3, by + 8, b_dark)
        c.px(bx + 4, by + 8, b_out)

    # Back stand (higher, slightly shaded for 3/4 depth)
    draw_jack_stand(21, 2, bright=False)
    # Front stand (lower-right, brighter foreground)
    draw_jack_stand(25, 5, bright=True)

    return c


# ==============================================================================
# 2. mo2k-c19-tire-stack-3 (2x2 = 32x32, Form-Class A)
# Neat stack of three chunky rubber car tires resting beside a gleaming silver
# five-spoke alloy rim and cross lug wrench.
# ==============================================================================
def gen_tire_stack_3() -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    asp = P["asphalt"]
    steel = P["steel"]
    cw = P["coolwhite"]
    red = P["red"]

    # Ground drop shadow under stack, upright alloy wheel, and wrench
    c.ellipse(12, 26, 10, 4, SHADOW)
    c.ellipse(23, 26, 7.5, 3.2, SHADOW)
    c.rect(4, 28, 17, 30, SHADOW)

    # Helper to draw one horizontal stacked tire (bottom-to-top painter's order)
    # cx=11, rx=9 (x=2..20, width 19px), top ellipse ry=4.5 (10px tall!), sidewall h=6px
    def draw_flat_tire(top_cy: float, side_h: int, is_top: bool):
        rx = 9.0
        ry = 4.4
        # Sidewall body (extruded down by side_h)
        for dy in range(side_h, -1, -1):
            cy = top_cy + dy
            for y in range(int(cy - ry - 1), int(cy + ry + 2)):
                for x in range(int(11 - rx - 1), int(11 + rx + 2)):
                    nx = (x - 11.0) / rx
                    ny = (y - cy) / ry
                    d2 = nx * nx + ny * ny
                    if d2 <= 1.0:
                        # Outer silhouette outline
                        if d2 > 0.84 or dy == side_h and ny > 0.45:
                            col = kuro[0]
                        else:
                            # Sidewall lighting (left-lit, right-shaded) + chunky vertical tread blocks
                            tread = ((x + (dy // 2)) % 3 == 0)
                            if nx < -0.35:
                                col = kuro[3] if not tread else kuro[2]
                            elif nx < 0.25:
                                col = kuro[2] if not tread else kuro[1]
                            else:
                                col = kuro[1] if not tread else kuro[0]
                        c.px(x, y, col)

        # Seam shadow line under upper tire if not top, or full 3/4 elliptical top plane!
        for y in range(int(top_cy - ry - 1), int(top_cy + ry + 2)):
            for x in range(int(11 - rx - 1), int(11 + rx + 2)):
                nx = (x - 11.0) / rx
                ny = (y - top_cy) / ry
                d2 = nx * nx + ny * ny
                if d2 <= 1.0:
                    if d2 > 0.85:
                        c.px(x, y, kuro[0])
                    elif d2 > 0.26:
                        # Broad 3/4 rubber shoulder top plane!
                        # Top-left bright sheen, bottom-right front bevel highlight
                        if nx + ny < -0.45:
                            col = kuro[5]
                        elif nx + ny < 0.25:
                            col = kuro[4]
                        else:
                            col = kuro[3]
                        # Subtle radial tread grooves on outer shoulder
                        if d2 > 0.65 and ((x + y) % 3 == 0):
                            col = kuro[2] if col == kuro[3] else kuro[3]
                        c.px(x, y, col)
                    else:
                        # Deep inner hollow tire bore (only fully visible on top tire)
                        if is_top:
                            if d2 > 0.18:
                                c.px(x, y, kuro[2])  # inner bead lip
                            elif ny < 0:
                                c.px(x, y, kuro[0])  # deep shadow under upper bead
                            else:
                                c.px(x, y, kuro[1])  # inner cavity bottom

        if is_top:
            # Crisp 1px front-rim rubber highlight separating 3/4 top plane from vertical tread
            for x in range(5, 18):
                fy = int(round(top_cy + ry * math.sqrt(max(0.0, 1.0 - ((x - 11.0) / rx) ** 2)))) - 1
                c.px(x, fy, kuro[5] if x < 13 else kuro[4])

    # Draw 3 stacked tires from bottom to top!
    draw_flat_tire(top_cy=19.5, side_h=6, is_top=False)   # Bottom tire (y~15..28)
    # Dark separation crease + subtle lower-tire upper shoulder highlight between tire 3 and tire 2
    for x in range(3, 20):
        fy = int(round(19.5 + 4.2 * math.sqrt(max(0.0, 1.0 - ((x - 11.0) / 9.0) ** 2))))
        c.px(x, fy, kuro[0])
        if 4 <= x <= 15:
            c.px(x, fy + 1, kuro[4] if x < 11 else kuro[3])

    draw_flat_tire(top_cy=13.5, side_h=5, is_top=False)   # Middle tire (y~9..22)
    for x in range(3, 20):
        fy = int(round(13.5 + 4.2 * math.sqrt(max(0.0, 1.0 - ((x - 11.0) / 9.0) ** 2))))
        c.px(x, fy, kuro[0])
        if 4 <= x <= 15:
            c.px(x, fy + 1, kuro[4] if x < 11 else kuro[3])

    draw_flat_tire(top_cy=7.5, side_h=5, is_top=True)     # Top tire (y=3..17, 9px tall 3/4 top!)

    # --- Upright Leaning 5-Spoke Silver Alloy Rim + Low-Profile Tire (x=15..29, y=11..27) ---
    wcx, wcy = 22.5, 19.5
    # Back/top 3/4 tire tread thickness (shifted -1.5x, -1.5y)
    for y in range(10, 28):
        for x in range(14, 31):
            nx = (x - (wcx - 1.2)) / 6.8
            ny = (y - (wcy - 1.2)) / 7.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.78:
                    c.px(x, y, kuro[0])
                else:
                    c.px(x, y, kuro[4] if (x + y) % 2 == 0 else kuro[3])

    # Front tire face + alloy rim
    for y in range(11, 29):
        for x in range(15, 31):
            nx = (x - wcx) / 6.6
            ny = (y - wcy) / 7.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.80:
                    c.px(x, y, kuro[0])
                elif d2 > 0.50:
                    # Low-profile rubber tire sidewall
                    c.px(x, y, kuro[3] if nx + ny < -0.2 else (kuro[2] if nx + ny < 0.4 else kuro[1]))
                elif d2 > 0.38:
                    # Machined outer alloy rim lip
                    c.px(x, y, cw[5] if nx + ny < 0 else steel[5])
                else:
                    # Dark brake rotor recess behind spokes
                    c.px(x, y, steel[1])

    # 5 crisp gleaming silver star spokes radiating from hub (22.5, 19.5)
    spoke_tips = [
        (22, 15),  # 12 o'clock
        (26, 18),  # 2 o'clock
        (25, 23),  # 5 o'clock
        (20, 23),  # 7 o'clock
        (19, 18),  # 10 o'clock
    ]
    for tx, ty in spoke_tips:
        c.line(22, 19, tx, ty, steel[5])
        c.px(tx, ty, cw[5])
    # Specular spoke highlights + center sport hub cap
    c.px(22, 16, cw[5])
    c.px(20, 18, cw[5])
    c.px(25, 18, cw[4])
    c.rect(21, 18, 23, 20, steel[4])
    c.px(22, 19, red[3])  # Crimson racing center badge!

    # --- Foreground Chrome 4-Way Cross Lug Wrench (x=4..16, y=25..30) ---
    # Diagonal X arms in 3/4 perspective on garage floor
    c.line(5, 26, 15, 29, steel[1])   # underside shadow
    c.line(5, 25, 15, 28, steel[5])   # main bar 1
    c.line(6, 29, 14, 25, steel[1])   # underside shadow 2
    c.line(6, 28, 14, 24, steel[4])   # cross bar 2
    c.px(10, 26, cw[5])               # gleaming center weld
    # Hex socket heads at all 4 tips
    for sx, sy in [(5, 25), (15, 28), (6, 28), (14, 24)]:
        c.px(sx, sy, cw[5])
        c.px(sx, sy + 1, steel[2])
    # Two loose chrome lug nuts beside wrench
    c.px(17, 29, steel[5])
    c.px(19, 28, cw[4])

    return c


# ==============================================================================
# 3. mo2k-c19-mechanic-creeper (2x1 = 32x16, Form-Class C)
# Padded red wheeled mechanic's under-car creeper board beside a glowing yellow
# LED magnetic work light and oil rag.
# ==============================================================================
def gen_mechanic_creeper() -> Canvas:
    c = Canvas(32, 16)
    red = P["red"]
    kuro = P["kuro"]
    steel = P["steel"]
    yel = P["yellow"]
    wh = P["white"]
    tile = P["tile"]

    # Ground drop shadow under creeper & accessories
    c.rect(2, 12, 22, 14, SHADOW)
    c.rect(23, 9, 29, 14, SHADOW)

    # Rear caster brackets peeking along top edge (3/4 depth)
    for cx in (3, 11, 19):
        c.px(cx, 3, steel[3])
        c.px(cx + 1, 3, kuro[1])

    # Outer black tubular steel creeper frame + side handle cutouts (x=1..21, y=4..12)
    c.rect(1, 4, 21, 11, kuro[0])
    c.rect(2, 4, 20, 10, kuro[2])
    c.hline(2, 20, 4, kuro[4])     # top steel rail highlight
    c.hline(2, 20, 11, kuro[1])    # front lower steel frame thickness

    # Front 3 mini swivel caster wheels under the frame (y=12..14)
    for cx in (3, 11, 19):
        c.px(cx, 12, steel[5])
        c.px(cx + 1, 12, steel[2])
        c.px(cx, 13, kuro[2])
        c.px(cx + 1, 13, kuro[0])

    # Padded Crimson Vinyl Headrest Bolster on Left (x=3..7, y=5..10)
    c.rect(3, 5, 7, 9, red[4])
    c.hline(3, 7, 5, red[5])       # soft pillow crown highlight
    c.vline(3, 5, 8, red[5])
    c.hline(3, 7, 9, red[2])       # pillow front bevel
    c.hline(3, 7, 10, red[1])      # thick cushion front edge
    c.vline(7, 5, 10, red[1])      # seam between headrest & body pad

    # Ribbed 3-Channel Padded Crimson Body Deck (x=8..19, y=5..10)
    c.rect(8, 5, 19, 9, red[3])
    c.hline(8, 18, 5, red[5])      # top bolster highlight
    c.hline(8, 19, 7, red[1])      # central stitch channel crease
    c.hline(8, 18, 8, red[4])      # lower rib highlight
    c.hline(8, 19, 9, red[2])      # lower bolster curve
    c.hline(8, 19, 10, red[1])     # front pad thickness
    # End grab-handle slot on right side of creeper (x=20, y=6..9)
    c.vline(20, 6, 9, kuro[3])
    c.vline(21, 6, 9, kuro[1])

    # --- Glowing Yellow LED Magnetic Work Light (x=24..28, y=2..10) ---
    # Soft warm-yellow glow halo tip & black magnetic swivel base
    c.rect(24, 9, 28, 10, kuro[1])
    c.hline(25, 27, 9, kuro[3])    # magnetic base collar
    # Rugged yellow body wand standing slightly tilted (x=25..28, y=2..8)
    c.rect(25, 2, 28, 8, yel[2])
    c.vline(25, 2, 8, yel[4])      # yellow housing left rim
    c.hline(25, 27, 2, yel[4])     # top hook/cap
    c.px(26, 1, steel[4])          # hanging hook ring
    # Bright glowing COB LED emitter strip down the face!
    c.vline(26, 3, 7, wh[6])       # #fcfaf4 crisp white-hot LED bar
    c.vline(27, 3, 7, yel[5])      # #f8eca0 warm yellow LED glow

    # --- Crumpled Blue Shop Oil Rag (x=23..30, y=11..14) ---
    c.rect(24, 11, 29, 13, tile[3])
    c.px(23, 12, tile[2])
    c.px(30, 13, tile[1])
    c.hline(25, 28, 11, tile[5])   # folded cloth top highlight
    c.px(24, 12, tile[4])
    c.px(27, 12, kuro[1])          # dark motor-oil grease smudge
    c.px(28, 12, P["soil"][1])
    c.hline(24, 29, 13, tile[1])

    return c


# ==============================================================================
# 4. mo2k-c19-motor-oil-shelf (2x3 = 32x48, Form-Class A)
# Compact workshop steel display rack lined with vivid golden, royal-blue,
# and crimson synthetic motor-oil jugs and coolant bottles.
# ==============================================================================
def gen_motor_oil_shelf() -> Canvas:
    c = Canvas(32, 48)
    steel = P["steel"]
    kuro = P["kuro"]
    yel = P["yellow"]
    ora = P["orange"]
    blue = P["blue"]
    navy = P["navy"]
    red = P["red"]
    grn = P["green"]
    teal = P["teal"]
    wh = P["white"]

    # Ground drop shadow at base + right side projection
    c.rect(3, 45, 30, 47, SHADOW)
    c.rect(29, 8, 30, 46, SHADOW)

    # --- Main Steel Rack Outer Frame (x=2..28, y=2..45) ---
    # Strictly straight vertical uprights (NO trapezoid!)
    # Form-Class A 3/4 Top Plane (y=2..8 -> 7px deep horizontal top plane!)
    c.rect(2, 2, 28, 9, steel[0])
    c.rect(3, 3, 27, 8, steel[4])      # 3/4 top deck metal surface
    c.hline(3, 27, 3, steel[5])        # rear top bevel
    c.vline(3, 3, 8, steel[5])         # left top rim highlight
    c.rect(4, 4, 26, 7, steel[3])      # slightly recessed top tray pan
    c.hline(3, 27, 8, steel[6])        # crisp 1px bright front edge!
    c.hline(3, 27, 9, navy[2])         # royal-blue workshop header fascia band
    c.hline(9, 21, 9, red[3])          # crimson center brand badge on header
    c.hline(3, 27, 10, steel[0])       # 1px eave shadow below top deck

    # Small workshop props resting ON the 3/4 top deck (proving horizontal top surface!)
    # Yellow oil funnel on top-left (x=6..10, y=2..6)
    c.rect(7, 4, 9, 6, ora[3])
    c.hline(6, 10, 3, yel[4])
    c.hline(7, 9, 2, yel[5])
    c.px(8, 6, ora[2])
    # Two small silver/blue oil filter cans on top-right (x=18..24, y=3..7)
    c.rect(18, 4, 20, 7, blue[3])
    c.hline(18, 20, 3, steel[5])
    c.rect(22, 4, 24, 7, wh[5])
    c.hline(22, 24, 3, steel[6])
    c.px(23, 5, red[3])

    # Interior dark back panel / open workshop rack cavity (x=4..26, y=11..43)
    c.rect(2, 10, 28, 44, steel[0])
    c.rect(4, 11, 26, 43, kuro[1])
    # Rear rack cross-brace struts visible in background shadows
    c.line(5, 12, 25, 42, kuro[2])
    c.line(25, 12, 5, 42, kuro[2])

    # Helper to draw a 3/4 shelf deck + front beam
    def draw_shelf_beam(sy: int):
        # Visible 2px inner shelf floor behind bottles + 2px front steel beam
        c.hline(4, 26, sy - 1, steel[2])
        c.hline(3, 27, sy, steel[5])      # bright top front lip of shelf
        c.hline(3, 27, sy + 1, steel[2])  # vertical beam face
        c.hline(4, 26, sy + 2, kuro[0])   # under-shelf eave shadow

    # Helper to draw an authentic 4L synthetic motor-oil jug (width 6px, height 9px)
    # with angled right pour-handle loop, colored screw cap, 3/4 shoulder, and viscosity label!
    def draw_oil_jug(jx: int, jy: int, ramp: list, cap_col: tuple, label_col: tuple):
        # Screw cap (jx+1..jx+2, jy)
        c.hline(jx + 1, jx + 2, jy, cap_col)
        # 3/4 sloped shoulder + upper handle bridge (jy+1..jy+2)
        c.hline(jx, jx + 4, jy + 1, ramp[4])
        c.px(jx, jy + 1, ramp[5])         # top-left shoulder highlight
        c.rect(jx, jy + 2, jx + 5, jy + 8, ramp[3])
        c.vline(jx, jy + 2, jy + 8, ramp[4])      # left lit edge
        c.px(jx + 1, jy + 2, ramp[5])             # glossy plastic highlight
        c.vline(jx + 5, jy + 2, jy + 8, ramp[1])  # right shaded edge
        # Molded handle hole cutout on right side (jx+4, jy+3..jy+5)
        c.vline(jx + 4, jy + 3, jy + 5, kuro[0])
        c.vline(jx + 5, jy + 3, jy + 5, ramp[3])  # outer handle strap
        # Front viscosity sticker label (jx+1..jx+3, jy+4..jy+7)
        c.rect(jx + 1, jy + 4, jx + 3, jy + 7, kuro[1])
        c.hline(jx + 1, jx + 3, jy + 4, label_col)
        c.hline(jx + 1, jx + 2, jy + 6, wh[5])
        # Bottom contour
        c.hline(jx, jx + 5, jy + 8, ramp[1])

    # --- Shelf 1 (y=12..20): Three Vivid Golden 4L Synthetic Motor-Oil Jugs ---
    draw_shelf_beam(21)
    draw_oil_jug(5, 12, yel, red[4], red[3])
    draw_oil_jug(13, 12, ora, red[4], yel[5])
    draw_oil_jug(20, 12, yel, kuro[2], blue[4])

    # --- Shelf 2 (y=24..32): Royal-Blue & Crimson Racing Synthetic Jugs ---
    draw_shelf_beam(33)
    draw_oil_jug(5, 24, blue, yel[4], yel[4])
    draw_oil_jug(12, 24, blue, red[4], wh[5])
    # Two sleeker 1L crimson racing oil bottles on right (x=19..22, x=23..26)
    for bx in (19, 23):
        c.px(bx + 1, 24, yel[4])                 # gold cap
        c.hline(bx, bx + 2, 25, red[5])          # 3/4 bottle shoulder
        c.rect(bx, 26, bx + 2, 32, red[3])
        c.vline(bx, 26, 32, red[4])
        c.vline(bx + 2, 26, 32, red[1])
        c.rect(bx, 28, bx + 1, 30, wh[5])        # crisp white label
        c.px(bx + 1, 29, kuro[1])

    # --- Shelf 3 (y=36..43): Emerald/Teal Coolant Jugs + Charcoal Gear-Oil Pail ---
    draw_oil_jug(5, 35, grn, wh[6], yel[4])
    draw_oil_jug(12, 35, teal, ora[4], wh[6])
    # Round 5L charcoal steel gear-oil drum on bottom-right (x=19..25, y=35..43)
    c.hline(20, 24, 35, steel[5])                # 3/4 ellipse top lid
    c.hline(19, 25, 36, steel[6])                # front lid rim
    c.px(21, 35, red[3])                         # pour spout bung
    c.rect(19, 37, 25, 43, kuro[2])
    c.vline(19, 37, 43, kuro[4])
    c.vline(25, 37, 43, kuro[0])
    c.hline(19, 25, 39, yel[4])                  # vivid yellow hazard band
    c.hline(20, 23, 40, yel[3])

    # Bottom Base Beam & Straight Vertical Steel Uprights (x=2..3 and x=27..28)
    c.hline(3, 27, 43, steel[4])
    c.hline(2, 28, 44, steel[2])
    # Left upright post (2px wide: dark outer edge, bright steel face, bolt holes)
    c.vline(2, 3, 45, steel[0])
    c.vline(3, 3, 45, steel[5])
    # Right upright post
    c.vline(27, 3, 45, steel[3])
    c.vline(28, 3, 45, steel[0])
    # Slotted rack punch-holes along uprights for authentic steel shelving texture
    for py in range(12, 43, 4):
        c.px(3, py, steel[2])
        c.px(27, py, steel[1])
    # Rubber floor feet
    c.rect(2, 45, 4, 46, kuro[1])
    c.rect(26, 45, 28, 46, kuro[1])

    return c


# ==============================================================================
# 5. mo2k-c19-bike-helmet-lock (2x1 = 32x16, Form-Class C)
# Motorcyclist bench vignette: glossy crimson full-face riding helmet with
# tinted visor, leather gloves, and heavy U-lock.
# ==============================================================================
def gen_bike_helmet_lock() -> Canvas:
    c = Canvas(32, 16)
    red = P["red"]
    kuro = P["kuro"]
    glass = P["glass"]
    wh = P["white"]
    steel = P["steel"]
    yel = P["yellow"]
    dw = P["darkwood"]
    ced = P["cedar"]

    # Ground drop shadows under helmet, gloves, and U-lock
    c.ellipse(8.5, 13.0, 6.2, 2.0, SHADOW)
    c.rect(15, 12, 22, 14, SHADOW)
    c.rect(23, 11, 30, 14, SHADOW)

    # --- Glossy Crimson Full-Face Riding Helmet (x=2..14, y=2..13) ---
    # Sculpted aerodynamic shell facing 3/4 front-right
    for y in range(2, 14):
        for x in range(2, 15):
            nx = (x - 8.0) / 6.2
            ny = (y - 8.0) / 5.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0 and not (x < 4 and y > 11):
                if d2 > 0.78 or y == 13:
                    c.px(x, y, red[0] if y < 13 else kuro[0])
                elif nx + ny < -0.45:
                    c.px(x, y, red[4])
                elif nx + ny < 0.25:
                    c.px(x, y, red[3])
                else:
                    c.px(x, y, red[2])

    # White racing stripe + specular clear-coat crown shine
    c.hline(6, 9, 3, wh[5])
    c.px(5, 4, wh[6])
    c.px(6, 4, red[5])
    c.px(7, 4, red[5])
    c.px(4, 5, red[5])

    # Wrap-around dark-tinted polycarbonate visor (x=6..13, y=6..9)
    c.rect(6, 6, 13, 9, kuro[0])
    c.rect(7, 6, 13, 8, glass[1])
    # Sky reflection streak across visor
    c.px(8, 6, glass[5])
    c.px(9, 6, glass[6])
    c.px(7, 7, glass[4])
    c.px(8, 7, glass[5])
    c.px(11, 8, glass[3])
    c.px(6, 7, steel[4])  # Visor hinge pivot mechanism

    # Sculpted chin bar & front mouth vent + rubber neck gasket
    c.rect(7, 10, 13, 12, red[3])
    c.hline(8, 12, 10, red[4])
    c.px(11, 11, kuro[0])  # Chin air intake vent
    c.px(12, 11, kuro[1])
    c.hline(4, 12, 13, kuro[1])  # Rubber base trim

    # --- Pair of Leather Riding Gloves with Knuckle Guards (x=15..21, y=7..13) ---
    # Back glove (x=15..18, y=6..11)
    c.rect(15, 6, 18, 11, dw[1])
    c.rect(16, 7, 17, 10, dw[3])
    c.hline(16, 17, 8, ced[4])   # tan knuckle armor
    # Front glove overlapping (x=17..21, y=8..13)
    c.rect(17, 8, 21, 12, dw[0])
    c.rect(18, 8, 20, 11, dw[3])
    c.hline(18, 20, 8, dw[4])    # cuff highlight
    c.hline(18, 20, 10, ced[5])  # tan carbon knuckle armor pad
    # Distinct glove fingers at bottom-right (y=12..13)
    c.px(18, 12, dw[2])
    c.px(19, 13, dw[3])
    c.px(20, 12, dw[2])
    c.px(21, 12, dw[1])

    # --- Heavy Hardened-Steel U-Lock (x=22..30, y=5..13) ---
    # Clear transparent interior inside U-shackle loop
    c.rect(26, 8, 28, 10, TRANSPARENT)
    # Thick yellow/black crossbar lock cylinder (x=22..26, y=5..12)
    c.rect(22, 5, 25, 12, kuro[0])
    c.rect(23, 5, 25, 11, yel[4])
    c.hline(23, 25, 5, yel[5])   # bright yellow cylinder top
    c.vline(23, 5, 11, yel[5])
    c.px(22, 6, steel[5])        # keyhole end cap
    c.px(24, 8, kuro[1])         # black brand band on cylinder
    # Heavy silver U-shackle loop extending right in 3/4 view (x=26..30, y=6..12)
    c.hline(26, 29, 6, steel[6])
    c.hline(26, 29, 7, steel[3])
    c.vline(30, 7, 11, steel[5])
    c.vline(29, 8, 10, steel[3])
    c.hline(26, 29, 11, steel[5])
    c.hline(26, 29, 12, steel[2])
    c.rect(26, 8, 28, 10, TRANSPARENT)

    return c


# ==============================================================================
# 6. mo2k-c19-warning-triangle (2x1 = 32x16, Form-Class C)
# Roadside breakdown safety kit: reflective red folding hazard warning triangle
# standing upright beside a neon-yellow vest and road flare.
# ==============================================================================
def gen_warning_triangle() -> Canvas:
    c = Canvas(32, 16)
    red = P["red"]
    ora = P["orange"]
    kuro = P["kuro"]
    yel = P["yellow"]
    fol = P["foliage"]
    wh = P["white"]
    cw = P["coolwhite"]
    pink = P["pink"]

    # Ground shadows
    c.rect(2, 13, 15, 14, SHADOW)
    c.rect(16, 12, 26, 14, SHADOW)
    c.rect(24, 13, 30, 14, SHADOW)

    # --- Upright Reflective Red Folding Warning Triangle (x=2..15, y=1..14) ---
    # Splayed 4-leg black weighted stabilizer feet (3/4 front/back depth)
    c.hline(3, 6, 12, kuro[2])     # rear-left foot
    c.hline(11, 14, 12, kuro[2])   # rear-right foot
    c.hline(2, 15, 13, kuro[1])    # main crossbar base
    c.px(3, 14, kuro[3])           # front-left rubber pad
    c.px(4, 14, kuro[1])
    c.px(13, 14, kuro[3])          # front-right rubber pad
    c.px(14, 14, kuro[1])

    # Triangle outer contour & reflective red/orange bands (apex at x=8..9, y=1)
    # Base bar of triangle (x=3..14, y=11..12)
    c.hline(3, 14, 12, red[1])
    c.hline(4, 13, 11, red[4])
    c.hline(5, 12, 10, ora[4])     # inner fluorescent orange band
    # Left & Right sloped legs rising to apex (y=1..11)
    for step, y in enumerate(range(11, 0, -1)):
        half_w = (11 - y) // 2
        lx = 3 + half_w
        rx = 14 - half_w
        if rx < lx:
            lx, rx = 8, 9
        # Dark outer outline / 3/4 rear edge thickness on right
        c.px(lx, y, red[4] if y < 11 else red[3])
        if lx + 1 <= rx:
            c.px(lx + 1, y, red[5] if y % 2 == 0 else ora[4])  # retro-reflective sparkle!
        c.px(rx, y, red[2])
        if rx + 1 <= 15 and y > 2:
            c.px(rx + 1, y, red[0])  # 1px 3/4 frame thickness on right side!
        if rx - 1 >= lx:
            c.px(rx - 1, y, ora[4] if y > 4 else red[4])

    # Hollow center cutout inside the triangle (x=7..10, y=6..9) MUST remain transparent!
    for hy in range(6, 10):
        hw = (hy - 5) // 2
        for hx in range(8 - hw, 10 + hw):
            c.px(hx, hy, TRANSPARENT)

    # --- Folded High-Vis Neon-Yellow Safety Vest (x=16..24, y=5..13) ---
    # Lime-yellow safety fabric (foliage[6] #a4d468 + yellow[4..5])
    c.rect(16, 5, 24, 12, kuro[0])
    c.rect(17, 5, 23, 11, fol[6])
    c.hline(17, 23, 5, yel[5])       # top shoulder fold highlight
    # V-neck collar cutout at top-center (x=19..21, y=5..6)
    c.px(19, 5, kuro[2])
    c.px(20, 5, TRANSPARENT)
    c.px(21, 5, kuro[2])
    c.px(20, 6, kuro[2])
    # Two crisp horizontal silver retro-reflective stripes!
    c.hline(17, 23, 8, wh[6])
    c.hline(17, 23, 10, cw[4])
    c.px(18, 10, wh[6])
    # 2px folded fabric thickness at front bottom edge
    c.hline(17, 23, 11, fol[5])
    c.hline(17, 23, 12, fol[4])

    # --- Ignited Red Emergency Road Flare in Foreground (x=23..30, y=10..14) ---
    # Black spiked cap on left + crimson flare cylinder angling down-right
    c.px(23, 11, kuro[2])
    c.px(24, 11, red[4])
    c.px(25, 11, red[3])
    c.px(25, 12, red[2])
    c.px(26, 12, red[4])
    c.px(27, 12, red[3])
    c.px(26, 13, red[1])
    c.px(27, 13, red[2])
    # Bright burning magnesium flare spark & flame at tip (x=28..30, y=10..13)
    c.px(28, 12, wh[6])              # white-hot core
    c.px(29, 12, yel[5])
    c.px(28, 11, pink[4])            # pink-red strontium flare glow
    c.px(29, 11, ora[4])
    c.px(30, 12, red[4])
    c.px(29, 13, ora[4])
    c.px(30, 10, cw[4])              # tiny wisp of smoke

    return c


# ==============================================================================
# 7. mo2k-c19-car-roof-box-st (3x2 = 48x32, Form-Class A)
# Sleek aerodynamic glossy-black rooftop car cargo carrier box resting on garage
# sawhorses beside aluminum roof crossbars.
# ==============================================================================
def gen_car_roof_box_st() -> Canvas:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    yel = P["yellow"]
    ora = P["orange"]
    red = P["red"]

    # Ground shadows under both sawhorses and right roof-bar rack
    c.rect(5, 27, 15, 29, SHADOW)
    c.rect(23, 27, 33, 29, SHADOW)
    c.rect(12, 28, 26, 29, SHADOW_MID)  # soft cast shadow of cargo box between sawhorses
    c.rect(36, 26, 46, 29, SHADOW)

    # --- Helper: Garage Yellow-and-Steel A-Frame Sawhorse (3/4 front/back leg depth) ---
    def draw_sawhorse(sx: int):
        # Rear legs (slightly higher & darker for 3/4 depth: y=18..26)
        c.line(sx + 2, 18, sx, 26, steel[1])
        c.line(sx + 5, 18, sx + 7, 26, steel[1])
        c.hline(sx + 1, sx + 6, 23, steel[1])
        # Front legs (brighter & lower: y=19..28)
        c.line(sx + 2, 19, sx, 28, steel[4])
        c.line(sx + 3, 19, sx + 1, 28, steel[2])
        c.line(sx + 6, 19, sx + 8, 28, steel[3])
        c.line(sx + 7, 19, sx + 9, 28, steel[1])
        # Horizontal front A-frame crossbar
        c.hline(sx + 1, sx + 8, 24, yel[3])
        # Heavy yellow top support beam peeking under the roof box (y=18..19)
        c.rect(sx - 1, 18, sx + 9, 19, yel[4])
        c.hline(sx - 1, sx + 9, 18, yel[5])
        c.px(sx - 1, 19, ora[3])
        # Black non-slip rubber feet
        c.rect(sx, 27, sx + 1, 28, kuro[1])
        c.rect(sx + 8, 27, sx + 9, 28, kuro[1])

    draw_sawhorse(6)
    draw_sawhorse(23)

    # --- Form-Class A Sleek Glossy-Black Aerodynamic Rooftop Cargo Box (x=2..35, y=4..18) ---
    # Streamlined profile width 34px, height 15px:
    # - Broad 3/4 sculpted upper top shell: y=4..13 (10px deep 3/4 top surface!)
    # - Bright 3/4 crown highlight ridge: y=13
    # - Clamshell opening lip & lock fascia + lower tub: y=14..18 (5px vertical side!)
    for x in range(2, 36):
        # Streamlined tapered nose on left (x=2..8) and spoiler tail on right (x=30..35)
        if x < 8:
            t = (8 - x) / 6.0
            y_top = int(round(4 + 4.5 * (t ** 1.4)))
            y_ridge = int(round(13 - 1.5 * t))
            y_bot = int(round(18 - 2.5 * t))
        elif x > 29:
            t = (x - 29) / 6.0
            y_top = int(round(4 + 3.0 * (t ** 1.3)))
            y_ridge = int(round(13 - 1.0 * t))
            y_bot = int(round(18 - 2.0 * t))
        else:
            y_top = 4
            y_ridge = 13
            y_bot = 18

        for y in range(y_top, y_bot + 1):
            if y == y_top or x in (2, 35):
                col = kuro[0]
            elif y < y_ridge:
                # Broad 3/4 top shell! Glossy dark charcoal with twin speed ribs & clear-coat reflection
                rel_y = y - y_top
                col = kuro[3] if rel_y < 4 else kuro[2]
                # Two longitudinal aerodynamic speed ribs along top shell
                if y in (7, 10) and 6 <= x <= 32:
                    col = kuro[4]
                # Sweeping diagonal clear-coat sky reflection across glossy black top!
                diag = x + y * 2
                if 24 <= diag <= 28 or 31 <= diag <= 32:
                    col = kuro[6] if 25 <= diag <= 27 else kuro[5]
            elif y == y_ridge:
                # Crisp 1px 3/4 crown edge separating top plane from vertical side!
                col = kuro[5] if 5 <= x <= 32 else kuro[4]
            elif y == y_ridge + 1:
                # Upper clamshell overhang lip
                col = kuro[2]
            elif y == y_ridge + 2:
                # Clamshell horizontal opening seam!
                col = kuro[0]
            elif y < y_bot:
                # Lower cargo tub vertical wall
                col = kuro[1]
            else:
                # Bottom outline
                col = kuro[0]
            c.px(x, y, col)

    # Specular white pinpoint gleams on glossy top ribs + silver brand badge & key lock on side
    c.hline(12, 15, 7, cw[4])
    c.hline(17, 19, 10, kuro[7])
    # Chrome key-lock latch & sporty crimson-silver badge along clamshell side (y=14..15)
    c.rect(18, 14, 20, 15, steel[5])
    c.px(19, 14, cw[5])            # key cylinder gleam
    c.hline(23, 27, 14, red[4])    # sporty crimson touring decal stripe
    c.hline(10, 12, 14, steel[3])  # front latch

    # --- Pair of Silver Anodized-Aluminum Roof Crossbars + Clamp Towers (x=36..46, y=6..28) ---
    # Rubber floor storage mat under the upright crossbars (x=36..46, y=24..28)
    c.rect(36, 24, 46, 28, kuro[1])
    c.hline(36, 46, 24, kuro[3])

    # Two extruded aluminum aero crossbars leaning nearly upright side-by-side
    for bx in (37, 42):
        # Top black clamp foot tower (y=6..9)
        c.rect(bx, 6, bx + 3, 9, kuro[1])
        c.hline(bx, bx + 3, 6, kuro[3])
        c.px(bx + 1, 8, red[3])      # red quick-release lock tab
        # Sleek silver anodized aluminum bar body (y=10..24)
        c.rect(bx, 10, bx + 3, 24, steel[5])
        c.vline(bx, 10, 24, cw[5])   # bright left aluminum edge
        c.vline(bx + 2, 10, 24, kuro[1])  # central black rubber T-track strip!
        c.vline(bx + 3, 10, 24, steel[3])
        # Bottom black clamp foot tower (y=24..27)
        c.rect(bx, 24, bx + 3, 27, kuro[1])
        c.hline(bx, bx + 3, 24, kuro[3])
        c.px(bx + 1, 25, steel[4])

    return c


# ==============================================================================
# 8. mo2k-c19-license-plates-w (3x2 = 48x32, Form-Class B)
# Cool garage-cafe wall collage of colorful vintage metal license plates,
# round enamel oil sign, and crossed chrome spanners.
# ==============================================================================
def gen_license_plates_w() -> Canvas:
    c = Canvas(48, 32)
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    yel = P["yellow"]
    ora = P["orange"]
    red = P["red"]
    blue = P["blue"]
    navy = P["navy"]
    teal = P["teal"]
    grn = P["green"]
    cream = P["cream"]
    dw = P["darkwood"]
    wood = P["wood"]

    # Subtle slatted dark-wood garage mounting rails behind the collage (open silhouette, NOT a solid box!)
    for ry in (7, 16, 24):
        c.rect(4, ry, 43, ry + 2, dw[1])
        c.hline(4, 43, ry, wood[2])
        c.hline(5, 43, ry + 3, SHADOW)

    # Helper: Stamped Vintage Metal License Plate (w=13, h=7) with 1px wall drop shadow,
    # embossed rim, corner bolt holes, header state tag, and crisp pixel numbers!
    def draw_plate(px: int, py: int, bg_hi, bg_mid, border_col, header_col, text_col, pattern: list[int]):
        w, h = 13, 7
        # 1px bottom-right flush wall shadow (Form-Class B thin wall mount!)
        c.hline(px + 1, px + w, py + h, SHADOW)
        c.vline(px + w, py + 1, py + h, SHADOW)
        # Plate body
        c.rect(px, py, px + w - 1, py + h - 1, bg_mid)
        # Embossed perimeter border
        c.hline(px, px + w - 1, py, border_col)
        c.hline(px, px + w - 1, py + h - 1, border_col)
        c.vline(px, py, py + h - 1, border_col)
        c.vline(px + w - 1, py, py + h - 1, border_col)
        # Top-left metallic sheen inside plate
        c.hline(px + 1, px + w - 2, py + 1, bg_hi)
        # Short state header bar at top-center
        c.hline(px + 4, px + 8, py + 1, header_col)
        # Corner mounting rivets
        c.px(px + 1, py + 1, steel[2])
        c.px(px + w - 2, py + 1, steel[2])
        # Stamped license number blocks (y = py+3..py+5)
        for idx, col_mask in enumerate(pattern):
            tx = px + 2 + idx
            if tx < px + w - 2:
                if col_mask & 1:
                    c.px(tx, py + 3, text_col)
                if col_mask & 2:
                    c.px(tx, py + 4, text_col)
                if col_mask & 4:
                    c.px(tx, py + 5, text_col)

    # 1) Top-Left: Golden California-style plate (x=2, y=3)
    draw_plate(2, 3, yel[5], yel[4], yel[2], red[3], navy[1], [7, 5, 0, 7, 2, 0, 5, 7, 4])

    # 2) Mid-Left: Vintage Turquoise/Teal embossed plate (x=1, y=12)
    draw_plate(1, 12, teal[4], teal[3], wh[5], wh[6], wh[6], [7, 1, 0, 6, 5, 0, 7, 5, 7])

    # 3) Bottom-Left: Crisp White & Forest-Green Korean/Heritage plate (x=4, y=21)
    draw_plate(4, 21, wh[6], wh[4], grn[3], grn[3], grn[2], [5, 7, 0, 2, 0, 7, 5, 0, 7])

    # 4) Top-Right: Royal-Blue & Bright-Orange Route plate (x=33, y=3)
    draw_plate(33, 3, blue[4], blue[3], ora[4], wh[5], ora[5], [7, 5, 0, 7, 7, 0, 3, 5, 7])

    # 5) Lower-Center: Checkered Black-and-White Racing Mini-Plate (x=19..30, y=21..28)
    c.rect(20, 22, 31, 29, SHADOW)
    c.rect(19, 21, 30, 28, kuro[1])
    for cy in range(22, 28):
        for cx in range(20, 30):
            chk = ((cx + cy) % 2 == 0)
            c.px(cx, cy, wh[5] if chk else kuro[1])
    # Red racing stripe across middle of checkered flag plate
    c.hline(20, 29, 25, red[4])

    # --- Center Focal Piece: Round Vintage Porcelain-Enamel Motor Oil Sign (cx=23, cy=11, r=8.2) ---
    # Wall cast shadow shifted (+1, +1)
    c.ellipse(24.0, 12.0, 8.2, 8.2, SHADOW)
    for y in range(2, 21):
        for x in range(14, 33):
            nx = (x - 23.0) / 8.2
            ny = (y - 11.0) / 8.2
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 > 0.80:
                    c.px(x, y, red[0] if nx + ny > 0 else red[2])  # outer steel bezel
                elif d2 > 0.56:
                    c.px(x, y, red[5] if nx + ny < -0.3 else red[3])  # glossy crimson enamel ring
                elif d2 > 0.44:
                    c.px(x, y, wh[6])  # crisp white pinstripe ring
                else:
                    c.px(x, y, cream[6] if nx + ny < 0 else cream[4])  # vintage cream center field

    # Bold horizontal navy/crimson wing banner & oil-drop emblem across center of round sign!
    c.rect(15, 9, 31, 13, navy[1])
    c.hline(15, 31, 9, wh[6])
    c.hline(15, 31, 13, red[3])
    # Pixel lettering "OIL" / wing emblem inside navy band (y=10..12)
    for lx in (17, 19, 21, 23, 25, 28):
        c.vline(lx, 10, 12, yel[5])
    c.px(18, 10, yel[5])
    c.px(18, 12, yel[5])
    c.px(26, 12, yel[5])
    # Golden oil drop icon at top-center of cream field (x=23, y=6..7)
    c.px(23, 6, ora[4])
    c.hline(22, 24, 7, yel[4])
    # Glossy porcelain highlight dot on top-left rim
    c.px(18, 5, wh[6])
    c.px(19, 4, wh[6])

    # --- Bottom-Right: Crossed Chrome Open-End Spanner Wrenches (x=32..46, y=13..28) ---
    # 1px wall cast shadow first
    c.line(34, 16, 45, 27, SHADOW)
    c.line(45, 16, 34, 27, SHADOW)
    # Wrench 1 (top-right to bottom-left)
    c.line(44, 15, 34, 25, steel[4])
    c.line(43, 15, 34, 24, steel[5])
    # Wrench 2 (top-left to bottom-right, crossing over top)
    c.line(34, 15, 44, 25, steel[5])
    c.line(35, 15, 44, 24, cw[5])
    c.px(39, 20, wh[6])  # gleaming intersection bolt/pivot
    # 4 C-shaped open spanner jaws at all 4 corners!
    # Top-left jaw (33..35, 13..15)
    c.px(33, 14, cw[5]); c.px(33, 15, steel[4]); c.px(34, 13, cw[5]); c.px(35, 13, steel[5])
    # Top-right jaw (43..45, 13..15)
    c.px(43, 13, cw[5]); c.px(44, 13, steel[5]); c.px(45, 14, steel[4]); c.px(45, 15, steel[3])
    # Bottom-left jaw (33..35, 25..27)
    c.px(33, 25, steel[5]); c.px(33, 26, steel[3]); c.px(34, 27, steel[4]); c.px(35, 27, steel[2])
    # Bottom-right jaw (43..45, 25..27)
    c.px(45, 25, steel[4]); c.px(45, 26, steel[3]); c.px(44, 27, steel[4]); c.px(43, 27, steel[2])
    # Small red wall bracket clip holding the crossed wrenches
    c.rect(38, 19, 40, 21, red[3])
    c.px(39, 20, cw[5])

    return c


# ==============================================================================
# 9. mo2k-c19-car-seat-tuning (2x2 = 32x32, Form-Class C)
# Sporty crimson suede racing bucket seat with black harness slots mounted on
# a showroom display base beside a sport steering wheel.
# ==============================================================================
def gen_car_seat_tuning() -> Canvas:
    c = Canvas(32, 32)
    red = P["red"]
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    yel = P["yellow"]

    # Ground drop shadows under showroom display pedestal & steering wheel stand
    c.rect(4, 27, 21, 30, SHADOW)
    c.ellipse(25.0, 28.0, 5.2, 2.0, SHADOW)

    # --- Showroom Black Steel Display Pedestal & Side-Mount Brackets (x=4..20, y=23..29) ---
    # 3/4 angled steel base plate (4px deep top surface + 1px front bevel!)
    c.rect(4, 25, 20, 29, kuro[0])
    c.rect(5, 25, 19, 27, kuro[2])     # 3/4 horizontal steel platform top
    c.hline(5, 19, 25, kuro[4])        # rear edge highlight
    c.hline(5, 19, 28, steel[3])       # front steel bevel edge
    # Black FIA side-mount L-brackets + silver mounting bolts
    c.rect(5, 22, 7, 26, kuro[1])
    c.rect(17, 22, 19, 26, kuro[1])
    c.px(6, 24, steel[5])
    c.px(18, 24, steel[5])

    # --- Sculpted Crimson Suede FIA Racing Bucket Seat (3/4 front-right view, x=2..21, y=2..24) ---
    # 1) Integrated High Headrest + Winged Halo Ears (x=5..17, y=2..9)
    c.rect(6, 2, 16, 9, red[0])
    c.rect(7, 3, 15, 8, red[3])
    c.hline(7, 14, 2, red[4])          # 3/4 top thickness of headrest crown
    c.hline(7, 13, 3, red[5])          # suede crown highlight
    # Embroidered white/yellow racing brand mark on headrest (x=10..12, y=4)
    c.hline(10, 12, 4, wh[5])
    c.px(13, 4, yel[4])
    # TWO iconic black 4-point racing harness pass-through slots! (y=6..8)
    c.rect(8, 6, 10, 8, kuro[2])       # left harness bezel
    c.px(9, 7, kuro[0])                # dark slot opening
    c.rect(12, 6, 14, 8, kuro[2])      # right harness bezel
    c.px(13, 7, kuro[0])               # dark slot opening

    # 2) Wide Flared Shoulder Wings & Lateral Rib Bolsters (y=9..18)
    # Left flared shoulder wing (x=2..7, y=9..14) — strongly lit from top-left!
    c.rect(2, 10, 7, 14, red[0])
    c.rect(3, 9, 7, 13, red[4])
    c.vline(3, 10, 13, red[5])
    c.px(4, 9, red[5])
    # Right flared shoulder wing (x=15..20, y=9..14) — 3/4 foreshortened & shaded
    c.rect(15, 10, 20, 14, red[0])
    c.rect(15, 9, 19, 13, red[2])
    c.vline(16, 10, 13, red[3])

    # Lower torso bolsters & recessed quilted black/dark-red suede center insert (y=9..19)
    c.rect(4, 14, 18, 19, red[0])
    c.rect(5, 14, 7, 18, red[4])       # left rib bolster
    c.rect(15, 14, 17, 18, red[2])     # right rib bolster
    # Quilted recessed backrest spine cushion (x=8..14, y=9..18)
    c.rect(8, 9, 14, 18, red[2])
    for qy in (10, 12, 14, 16):
        c.hline(9, 13, qy, red[1])     # horizontal suede stitch ribs
        c.hline(9, 13, qy + 1, red[3])
    # Dark black suede center lumbar pad
    c.rect(9, 15, 13, 17, kuro[1])
    c.hline(9, 13, 15, kuro[2])

    # 3) Deep 3/4 Projecting Seat Cushion + Raised Thigh Bolsters (x=4..21, y=18..24)
    # Projecting slightly down-right (+1..2px right offset) for unmistakable 3/4 chair perspective!
    c.rect(4, 18, 21, 23, red[0])
    # Horizontal 3/4 seat pan top plane (5px deep: y=18..22!)
    c.rect(7, 18, 18, 22, red[3])
    c.rect(9, 19, 16, 21, kuro[1])     # black anti-slip suede thigh pads
    c.vline(12, 19, 22, red[3])        # center 5th-point harness split seam
    c.px(12, 20, kuro[0])              # 5th-point sub-strap slot!
    # Raised left thigh bolster (x=5..8, y=18..23)
    c.rect(5, 18, 7, 22, red[4])
    c.hline(5, 7, 18, red[5])          # bright bolster crest
    c.hline(5, 8, 23, red[2])          # front bolster thickness
    # Raised right thigh bolster (x=17..20, y=18..23)
    c.rect(18, 18, 20, 22, red[2])
    c.hline(18, 20, 18, red[3])
    # Front cushion lip (y=22..23)
    c.hline(8, 18, 22, red[4])         # 1px front knee-roll highlight
    c.hline(6, 19, 23, red[1])         # front skirt thickness
    c.hline(6, 19, 24, red[0])

    # --- Sport 3-Spoke Deep-Dish Tuning Steering Wheel on Stand (x=20..30, y=16..28) ---
    # Short angled black display stand base (x=23..27, y=26..28)
    c.rect(23, 27, 27, 28, kuro[2])
    c.px(25, 26, steel[3])

    # Round perforated-leather wheel rim (cx=25, cy=21, r=4.8) with transparent spoke cutouts!
    for y in range(16, 27):
        for x in range(20, 31):
            dx = x - 25.0
            dy = y - 21.0
            dist = math.hypot(dx, dy)
            if 3.4 <= dist <= 5.1:
                if dx + dy < -2.2:
                    c.px(x, y, kuro[4])
                elif dx + dy < 0.8:
                    c.px(x, y, kuro[3])
                else:
                    c.px(x, y, kuro[2])
            elif 5.1 < dist <= 5.6:
                c.px(x, y, kuro[0])

    # Iconic crimson 12-o'clock top-dead-center racing marker!
    c.px(25, 16, red[4])
    c.px(25, 17, red[5])

    # Brushed gunmetal/silver T-spokes (left, right, bottom) + crimson horn button
    c.hline(22, 28, 21, steel[5])
    c.vline(25, 21, 24, steel[4])
    c.rect(24, 20, 26, 22, kuro[2])
    c.px(25, 21, red[4])               # crimson center horn button

    return c


# ==============================================================================
# 10. mo2k-c19-tire-pump-comp (2x1 = 32x16, Form-Class C)
# Compact roadside emergency gear cluster: yellow digital portable tire inflator,
# black lithium jump-starter pack, and coiled cable.
# ==============================================================================
def gen_tire_pump_comp() -> Canvas:
    c = Canvas(32, 16)
    yel = P["yellow"]
    ora = P["orange"]
    kuro = P["kuro"]
    glass = P["glass"]
    red = P["red"]
    grn = P["green"]
    steel = P["steel"]
    wh = P["white"]

    # Ground contact shadows
    c.rect(2, 12, 14, 14, SHADOW)
    c.rect(15, 11, 30, 14, SHADOW)

    # --- Yellow Digital Portable Tire Inflator Compressor (x=2..12, y=3..13) ---
    # Outer rugged black rubberized bumper chassis
    c.rect(2, 3, 12, 13, kuro[0])
    # Top carry handle arch (x=4..10, y=3..4) with 1px gap under handle
    c.hline(4, 10, 3, yel[5])
    c.px(3, 4, kuro[3])
    c.px(11, 4, kuro[2])
    c.hline(5, 9, 4, kuro[1])          # handle grip recess
    # 3/4 Yellow upper compressor body (x=3..11, y=5..12)
    c.rect(3, 5, 11, 12, yel[3])
    c.hline(3, 11, 5, yel[5])          # bright 3/4 top plane highlight
    c.hline(3, 11, 6, yel[4])          # 3/4 top deck
    c.vline(3, 5, 11, yel[4])          # left lit edge
    c.vline(11, 6, 12, ora[3])         # right warm shaded edge
    # Black rubber corner bumpers
    c.rect(2, 11, 3, 13, kuro[2])
    c.rect(11, 11, 12, 13, kuro[1])
    # Glowing Cyan Digital PSI LCD Screen (x=4..9, y=7..9)
    c.rect(4, 7, 9, 9, kuro[1])
    c.rect(5, 7, 8, 8, glass[5])       # #86b8c8 glowing cyan LCD
    c.px(6, 7, glass[6])               # #c4e0e4 crisp digital readout digits
    c.px(7, 8, glass[6])
    # Red power button & cooling vent slats at bottom
    c.px(10, 8, red[4])
    c.hline(5, 9, 11, kuro[1])         # intake louvre vent
    # Braided black air hose + brass valve chuck looping from right side (x=12..14, y=9..13)
    c.px(12, 9, kuro[2])
    c.px(13, 10, kuro[3])
    c.px(13, 11, kuro[1])
    c.px(14, 12, yel[4])               # brass schrader tire valve chuck!
    c.px(14, 13, ora[3])

    # --- Black Lithium Jump-Starter Power Pack (x=15..23, y=4..12) ---
    # Sleek 3/4 flat power-bank brick with crimson side armor bumpers
    c.rect(15, 4, 23, 12, kuro[0])
    c.rect(16, 4, 22, 10, kuro[2])     # 3/4 matte dark top surface
    c.hline(16, 22, 4, kuro[4])        # top bevel highlight
    c.vline(15, 5, 11, red[4])         # crimson left rubber armor bumper
    c.vline(23, 5, 11, red[2])         # crimson right bumper
    c.hline(16, 22, 11, kuro[1])       # front vertical edge thickness
    # Front LED flashlight lens
    c.px(18, 11, wh[6])
    c.px(19, 11, yel[5])
    # 4 glowing emerald-green LED battery status dots + power icon on top deck!
    c.px(17, 6, red[4])                # red boost button
    c.px(17, 8, grn[5])
    c.px(18, 8, grn[5])
    c.px(19, 8, grn[5])
    c.px(20, 8, grn[4])
    c.hline(17, 21, 9, kuro[3])

    # --- Smart Jumper Clamps (Red + / Black -) & Coiled Cable (x=24..30, y=4..13) ---
    # Red positive alligator clamp at top-right (x=24..28, y=4..6)
    c.hline(24, 27, 4, red[5])
    c.hline(24, 28, 5, red[3])
    c.px(28, 5, ora[4])                # copper jaw teeth
    # Black negative alligator clamp below it (x=25..29, y=6..8)
    c.hline(25, 28, 6, kuro[4])
    c.hline(25, 29, 7, kuro[2])
    c.px(29, 7, ora[4])                # copper jaw teeth

    # Neat coiled heavy power cable ring in foreground-right (x=23..30, y=9..13)
    c.ellipse(26.5, 11.0, 3.6, 2.3, kuro[1])
    c.hline(25, 28, 9, kuro[4])        # upper coil highlight
    c.hline(25, 28, 10, red[3])        # red positive lead coiled together
    c.rect(25, 11, 27, 11, SHADOW)     # center hole of coiled cable loop!
    c.hline(24, 29, 12, kuro[2])
    c.px(29, 10, red[4])

    return c


SPRITES = [
    ("mo2k-c19-floor-jack-stands", 2, 1, "C", gen_floor_jack_stands),
    ("mo2k-c19-tire-stack-3",      2, 2, "A", gen_tire_stack_3),
    ("mo2k-c19-mechanic-creeper",  2, 1, "C", gen_mechanic_creeper),
    ("mo2k-c19-motor-oil-shelf",   2, 3, "A", gen_motor_oil_shelf),
    ("mo2k-c19-bike-helmet-lock",  2, 1, "C", gen_bike_helmet_lock),
    ("mo2k-c19-warning-triangle",  2, 1, "C", gen_warning_triangle),
    ("mo2k-c19-car-roof-box-st",   3, 2, "A", gen_car_roof_box_st),
    ("mo2k-c19-license-plates-w",  3, 2, "B", gen_license_plates_w),
    ("mo2k-c19-car-seat-tuning",   2, 2, "C", gen_car_seat_tuning),
    ("mo2k-c19-tire-pump-comp",    2, 1, "C", gen_tire_pump_comp),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]):
    scale = 4
    cols = 4
    rows = math.ceil(len(rendered) / cols)
    cell_w = 240
    cell_h = 250
    pad = 16
    header_h = 44

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c19_b10 (Vehicles & Garage Vignettes, 10/10) | 4x Nearest-Neighbor QA",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (sid, tw, th, fclass, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h

        # Card background
        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(40, 42, 56, 255),
            outline=(72, 74, 92, 255),
        )

        up_w, up_h = img.width * scale, img.height * scale
        ox = cx0 + (cell_w - up_w) // 2
        oy = cy0 + 22 + (cell_h - 62 - up_h) // 2

        # Checkerboard + 16px*4 grid behind sprite
        chk = 8
        for gy in range(0, up_h, chk):
            for gx in range(0, up_w, chk):
                bg_c = (58, 60, 76, 255) if ((gx // chk + gy // chk) % 2 == 0) else (48, 50, 64, 255)
                draw.rectangle([ox + gx, oy + gy, ox + min(gx + chk, up_w) - 1, oy + min(gy + chk, up_h) - 1], fill=bg_c)

        # 16px tile boundary lines
        for tx in range(0, tw + 1):
            lx = ox + tx * 16 * scale
            draw.line([(lx, oy), (lx, oy + up_h)], fill=(92, 98, 120, 255))
        for ty in range(0, th + 1):
            ly = oy + ty * 16 * scale
            draw.line([(ox, ly), (ox + up_w, ly)], fill=(92, 98, 120, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (ox, oy))

        # Labels
        short_id = sid.replace("mo2k-c19-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 36), f"{idx+1}. {short_id}", fill=(238, 242, 242, 255), font=font)
        draw.text(
            (cx0 + 12, cy0 + cell_h - 21),
            f"{tw}x{th} ({img.width}x{img.height}px) | Class {fclass}",
            fill=(164, 172, 190, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH, "PNG")


def main():
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered = []
    for sid, tw, th, fclass, fn in SPRITES:
        canvas = fn()
        assert (canvas.w, canvas.h) == (tw * 16, th * 16), f"Size mismatch for {sid}"
        out_path = PIECES_DIR / f"{sid}.png"
        canvas.save(out_path)
        rendered.append((sid, tw, th, fclass, canvas.img))
        print(f"[OK] {sid}.png ({canvas.w}x{canvas.h}, Class {fclass})")

    build_preview_4x(rendered)
    print(f"[OK] 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
