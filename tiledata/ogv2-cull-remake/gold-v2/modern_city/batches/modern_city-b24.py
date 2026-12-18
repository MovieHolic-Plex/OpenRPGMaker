#!/usr/bin/env python3
"""Bespoke gold-standard pixel-art generator for modern_city-b24 (10 jumbo indoor items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (strict 100% palette lock, binary alpha, 0 pure black).
Craft: Every sprite is authored individually with bespoke non-boxy silhouettes, clear 3/4 top-down
orthographic planes, upper-left directional lighting, rich material texture, and grounded contact shadows.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
BATCH_JSON = Path(__file__).resolve().with_suffix(".json")
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b24_out"
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for k, hexes in raw.items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {k}"
            cols.append(rgb)
        ramps[k] = cols
    return ramps


P = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Thin pixel buffer with basic point/span/curve plotters (no box templates)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hspan(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vspan(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def fill_span_area(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hspan(x0, x1, y, c)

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

    def save(self, path: Path) -> None:
        self.img.save(path)


# ---------------------------------------------------------------------------
# 1. mc-in-r13-jumbo-hosp-mri (64x64)
# 깊은 원통 보어에 파란 LED 링, 덮개 판독창, 보어로 밀려 들어가는 쿠션 환자 침대와 받침.
# ---------------------------------------------------------------------------
def build_hosp_mri() -> Canvas:
    c = Canvas(64, 64)
    ink = P["ink"]
    wht = P["white"]
    cw = P["coolwhite"]
    stl = P["steel"]
    gls = P["glass"]
    blu = P["blue"]
    tl = P["teal"]
    kur = P["kuro"]
    red = P["red"]
    org = P["orange"]

    # Grounded contact shadow under gantry & cantilevered patient bed pedestal
    for y in range(41, 46):
        xr = 57 if y < 44 else 56
        c.hspan(8, xr, y, kur[0])
    c.hspan(10, 55, 46, kur[0])
    for y in range(56, 62):
        pad = 1 if y in (56, 61) else 0
        c.hspan(23 + pad, 43 - pad, y, kur[0])

    # Sculpted cylindrical-arch MRI Gantry (x=6..57, y=3..43)
    # Continuous smooth elliptical arch from y=3..22 + vertical rounded cheeks (y=22..43)
    cx_g = 31.5
    for y in range(3, 44):
        if y < 22:
            dy = (22 - y) / 19.0
            half_w = int(round(25.2 * math.sqrt(max(0.0, 1.0 - 0.62 * (dy ** 2.2)))))
        elif y > 39:
            half_w = 26
        else:
            half_w = 25
        xl = int(round(cx_g - half_w))
        xr = int(round(cx_g + half_w))

        for x in range(xl, xr + 1):
            # Outline
            if x == xl or x == xr or y == 3 or y == 43:
                c.set(x, y, stl[0] if x < 32 and y < 25 else ink[0])
                continue
            nx = (x - cx_g) / max(1.0, half_w)
            # 3/4 Top crown plane (y=4..12 curving slightly down at sides)
            crown_limit = 11 + int(2.8 * (nx * nx))
            if y <= crown_limit:
                if y == 4 or (nx < -0.25 and y <= crown_limit - 2):
                    col = wht[6]
                elif nx < 0.35:
                    col = wht[5]
                elif nx < 0.72:
                    col = wht[4]
                else:
                    col = wht[3]
                c.set(x, y, col)
            elif y == crown_limit + 1:
                # Front upper bevel highlight along curved gantry brow
                c.set(x, y, wht[6] if nx < 0.4 else wht[4])
            elif y >= 40:
                # Heavy rubber/steel floor plinth skirt
                c.set(x, y, stl[2] if nx < -0.2 else (stl[1] if nx < 0.4 else kur[1]))
            else:
                # Curved medical-white front housing shaded left-to-right
                if nx < -0.55:
                    col = wht[5]
                elif nx < -0.15:
                    col = wht[6] if y < 24 else wht[5]
                elif nx < 0.35:
                    col = wht[4]
                elif nx < 0.72:
                    col = wht[3]
                else:
                    col = wht[2] if y < 34 else wht[1]
                c.set(x, y, col)

    # Top shell ventilation grilles, magnetic coil seam & status beacon
    for gx in range(18, 26, 2):
        c.hspan(gx, gx, 6, cw[2])
        c.hspan(gx, gx, 8, cw[1])
    for gx in range(38, 46, 2):
        c.hspan(gx, gx, 6, cw[2])
        c.hspan(gx, gx, 8, cw[1])
    # Top center ready beacon pod
    c.fill_span_area(29, 4, 34, 6, stl[2])
    c.hspan(30, 33, 5, tl[5])
    c.set(31, 5, wht[6])

    # Curved hospital teal side trim bands & panel seams on gantry cheeks
    for y in range(16, 39):
        c.set(10, y, tl[4] if y < 28 else tl[3])
        c.set(11, y, tl[3] if y < 28 else tl[2])
        c.set(52, y, tl[3] if y < 28 else tl[2])
        c.set(53, y, tl[2] if y < 28 else tl[1])
        if y in (23, 33):
            c.hspan(12, 17, y, cw[1])
            c.hspan(46, 51, y, cw[0])

    # Emergency stop button & keypad on left/right cheeks
    c.fill_span_area(13, 25, 15, 27, cw[2])
    c.set(14, 26, red[3])
    c.set(14, 25, red[4])
    c.fill_span_area(48, 25, 50, 28, stl[2])
    c.set(49, 26, gls[5])
    c.set(49, 27, tl[4])

    # Readout display window (덮개 판독창) above the bore (x=23..40, y=12..16)
    c.fill_span_area(23, 12, 40, 16, stl[1])
    c.fill_span_area(24, 13, 39, 15, gls[0])
    c.hspan(24, 39, 16, wht[5])
    # Vitals waveform & angle readout pixels
    c.set(25, 14, tl[5])
    c.set(26, 14, tl[4])
    c.set(27, 13, wht[6])
    c.set(28, 15, tl[4])
    c.set(29, 14, tl[5])
    c.hspan(32, 34, 14, gls[6])
    c.hspan(36, 38, 14, org[4])

    # Deep cylindrical MRI Bore with glowing Blue LED Ring (center ~(31.5, 29.0))
    bcx, bcy = 31.5, 29.0
    for y in range(16, 42):
        for x in range(17, 47):
            dx = x - bcx
            dy = (y - bcy) * 1.04
            r = math.hypot(dx, dy)
            if r <= 13.6:
                if r > 12.3:
                    # Outer recessed plastic bevel
                    c.set(x, y, wht[1] if dx + dy < 0 else wht[5])
                elif r > 10.6:
                    # Glowing Blue/Cyan LED Halo Ring!
                    if dx + dy < -3:
                        c.set(x, y, wht[6])
                    elif dx < 3:
                        c.set(x, y, gls[6])
                    elif dy < 3:
                        c.set(x, y, blu[4])
                    else:
                        c.set(x, y, blu[3])
                elif r > 9.4:
                    # Inner silver bore flange
                    c.set(x, y, stl[3] if dy < 0 else stl[4])
                else:
                    # Deep 3D receding cylindrical bore interior (offset circles looking up-inward)
                    r_mid = math.hypot(dx, (y - (bcy - 1.8)) * 1.08)
                    r_deep = math.hypot(dx, (y - (bcy - 3.4)) * 1.12)
                    if r_deep < 4.6:
                        c.set(x, y, ink[0])
                    elif r_deep < 5.7:
                        c.set(x, y, gls[1])
                    elif r_mid < 7.2:
                        c.set(x, y, gls[2] if abs(dx) > 4 else ink[1])
                    else:
                        # Bore ceiling lighting strip & ribbed tunnel wall
                        if y < bcy - 5 and abs(dx) <= 2:
                            c.set(x, y, gls[5])
                        else:
                            c.set(x, y, stl[1] if int(r_mid) % 2 == 0 else ink[2])

    # Cantilevered Motorized Patient Bed sliding into the bore (x=21..42, y=26..60)
    # 1) Head coil & contoured pillow entering the bore (x=26..37, y=25..32)
    c.fill_span_area(26, 26, 37, 32, cw[3])
    c.fill_span_area(27, 25, 36, 31, wht[5])
    # Head-coil arch cages
    c.vspan(27, 26, 30, gls[4])
    c.vspan(36, 26, 30, stl[3])
    c.hspan(28, 35, 26, wht[6])
    c.fill_span_area(29, 27, 34, 30, cw[4])  # pillow hollow
    c.hspan(30, 33, 28, cw[2])

    # 2) Bed platform chassis & motorized silver rails (x=21..42, y=31..53)
    for y in range(31, 54):
        taper = 1 if y < 33 else 0
        xl, xr = 21 + taper, 42 - taper
        c.set(xl, y, stl[1])
        c.set(xr, y, ink[0])
        c.set(xl + 1, y, stl[5] if y < 49 else stl[3])
        c.set(xr - 1, y, stl[3] if y < 49 else stl[2])
        c.hspan(xl + 2, xr - 2, y, wht[4] if y < 50 else stl[4])

    # Padded Blue Patient Cushion on top of carriage (x=24..39, y=31..49)
    for y in range(31, 50):
        for x in range(24, 40):
            if x in (24, 39) or y == 49:
                c.set(x, y, blu[1])
            elif y == 31 or x == 25:
                c.set(x, y, blu[5])
            elif x < 35 and y < 47:
                c.set(x, y, blu[4] if (y not in (37, 43)) else blu[3])
            else:
                c.set(x, y, blu[3] if y < 47 else blu[2])

    # Patient immobilization strap & contoured ergonomic knee-bolster cushion
    c.hspan(24, 39, 36, cw[4])
    c.set(25, 36, org[4])  # quick-release buckle
    # Contoured cylindrical knee-support bolster roll (y=41..43)
    c.hspan(25, 38, 41, cw[5])
    c.hspan(25, 38, 42, cw[3])
    c.hspan(25, 38, 43, blu[2])
    # Stitched blue foot-end cushion bolster (y=47..48)
    c.hspan(25, 38, 47, blu[5])
    c.hspan(25, 38, 48, blu[2])

    # Chrome patient side grab-handles (x=20, x=43, y=37..45)
    c.vspan(20, 38, 44, stl[4])
    c.set(21, 38, stl[5])
    c.set(21, 44, stl[3])
    c.vspan(43, 38, 44, stl[2])

    # 3) Front thickness apron of patient table (y=50..54)
    c.hspan(22, 41, 50, wht[6])
    c.hspan(22, 41, 51, cw[3])
    c.hspan(22, 41, 52, stl[3])
    c.hspan(22, 41, 53, stl[1])
    c.hspan(28, 35, 52, gls[5])  # table position LED bar

    # 4) Heavy telescopic support pedestal & foot pedals (y=54..60)
    c.fill_span_area(25, 54, 38, 57, stl[2])
    c.fill_span_area(26, 54, 33, 57, cw[2])
    c.vspan(25, 54, 58, stl[0])
    c.vspan(38, 54, 58, ink[0])
    # Flared floor baseplate
    c.fill_span_area(23, 58, 40, 60, stl[2])
    c.hspan(24, 38, 58, stl[5])
    c.hspan(23, 40, 60, ink[0])
    # Foot pedals
    c.fill_span_area(26, 58, 28, 59, blu[4])
    c.fill_span_area(35, 58, 37, 59, org[4])

    return c


# ---------------------------------------------------------------------------
# 2. mc-in-r13-jumbo-konbini-hot-food-island (64x64)
# 매단 가격표 아래 오뎅 냄비(무·달걀·곤약·어묵), 김 서린 찐빵 찜기, 호박색 램프 아래 가라아게 온장고, 집게·냅킨.
# ---------------------------------------------------------------------------
def build_konbini_hot_food_island() -> Canvas:
    c = Canvas(64, 64)
    ink = P["ink"]
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    gls = P["glass"]
    red = P["red"]
    org = P["orange"]
    cha = P["cha"]
    aka = P["aka"]
    ear = P["earth"]
    fol = P["foliage"]
    stn = P["stone"]
    wd = P["wood"]
    pnk = P["pink"]

    # Floor contact shadow (right & bottom)
    c.fill_span_area(7, 58, 60, 61, kur[0])
    c.fill_span_area(58, 41, 60, 59, kur[0])

    # 1) Overhead slim chrome price-tag gantry & hanging menu cards (y=2..11)
    c.hspan(7, 56, 2, stl[5])
    c.hspan(7, 56, 3, stl[2])
    # Slender vertical support poles down to counter
    for px_pole in (8, 55):
        c.vspan(px_pole, 3, 21, stl[4])
        c.vspan(px_pole + 1, 3, 21, stl[1])

    # 4 Colorful hanging Konbini menu price cards (y=4..10)
    cards = [
        (11, 18, red[3], wht[6], org[5]),    # HOT / 오뎅
        (20, 26, wht[6], red[2], cha[5]),    # 어묵 price
        (29, 37, red[2], wht[6], org[5]),    # 찐빵
        (42, 51, org[3], wht[6], red[1]),    # 가라아게
    ]
    for x0, x1, bg, fg, acc in cards:
        c.set(x0 + 1, 3, stl[5])
        c.set(x1 - 1, 3, stl[5])
        c.fill_span_area(x0, 4, x1, 9, bg)
        c.hspan(x0, x1, 10, ink[0])
        c.vspan(x1, 4, 10, ink[0])
        # Clean menu header bar + price tag strip
        c.hspan(x0 + 1, x1 - 2, 5, fg)
        c.hspan(x0 + 1, x0 + 3, 7, fg)
        c.hspan(x1 - 3, x1 - 1, 8, acc)

    # 2) Island Counter 3/4 Overhanging Top Deck (x=3..59, y=20..39 overhanging cabinet x=5..57!)
    c.fill_span_area(3, 20, 59, 39, crm[4])
    c.hspan(3, 59, 20, kur[1])
    c.vspan(3, 20, 39, kur[1])
    c.vspan(59, 20, 39, ink[0])
    c.vspan(5, 40, 58, kur[1])
    c.vspan(57, 40, 58, ink[0])
    c.hspan(4, 58, 21, wht[6])
    c.fill_span_area(4, 35, 58, 38, crm[5])  # front customer service ledge
    c.hspan(4, 58, 39, crm[6])  # crisp 1px overhanging front lip

    # --- LEFT ZONE: Simmering Oden Pot (오뎅 냄비: 무·달걀·곤약·어묵) (x=6..23, y=21..34) ---
    c.fill_span_area(6, 21, 23, 34, stl[2])
    c.hspan(6, 23, 21, stl[5])
    c.vspan(6, 21, 34, stl[5])
    c.fill_span_area(7, 22, 22, 33, cha[2])  # rich dark dashi broth
    # Hinoki wood pot rim & 4-cell partition bars
    c.hspan(7, 22, 22, cha[5])
    c.hspan(7, 22, 27, cha[6])
    c.vspan(14, 22, 33, cha[6])
    c.vspan(15, 22, 33, cha[4])
    # Cell 1 (TL, x=8..13, y=23..26): Daikon radish wheel (무)
    c.fill_span_area(9, 23, 12, 26, cha[7])
    c.set(9, 23, cha[3])
    c.set(12, 26, cha[4])
    c.set(10, 24, crm[6])
    # Cell 2 (TR, x=16..21, y=23..26): Boiled egg (달걀) & konnyaku corner
    c.fill_span_area(17, 23, 20, 25, wht[6])
    c.set(18, 24, org[4])
    c.set(19, 24, org[5])
    c.set(20, 26, cw[3])
    # Cell 3 (BL, x=8..13, y=28..32): Grey triangular Konnyaku (곤약)
    c.line(8, 32, 12, 32, stn[3])
    c.line(9, 31, 12, 31, stn[4])
    c.line(10, 30, 12, 30, stn[4])
    c.set(11, 29, stn[5])
    c.set(10, 31, stn[2])  # konnyaku speckle
    # Cell 4 (BR, x=16..21, y=28..32): Skewered Fishcake / Chikuwa (어묵)
    c.line(16, 32, 21, 28, cha[7])  # bamboo skewer
    c.fill_span_area(17, 29, 20, 31, aka[6])
    c.set(18, 30, cha[5])
    c.set(19, 29, org[5])
    # Silver ladle handle resting on front-left corner
    c.line(7, 34, 5, 36, stl[6])

    # --- CENTER ZONE: Steamy Nikuman Bun Steamer (김 서린 찐빵 찜기) (x=25..39, y=10..34) ---
    # Red 3/4 top cap (5px visible top + front rim)
    c.fill_span_area(25, 11, 39, 15, red[3])
    c.hspan(26, 38, 10, kur[1])
    c.hspan(26, 38, 11, red[4])
    c.fill_span_area(26, 12, 38, 14, red[3])
    c.hspan(25, 39, 15, red[5])  # top front highlight edge
    c.hspan(25, 39, 16, red[1])  # cap overhang shadow
    # Steam vent knob & rising steam puff
    c.hspan(31, 33, 12, stl[5])
    c.set(30, 8, cw[5])
    c.set(34, 9, cw[4])

    # Glass steamer body (y=17..31) with 3 racks of plump buns & foggy condensation
    c.fill_span_area(25, 17, 39, 31, gls[2])
    c.vspan(25, 16, 34, kur[1])
    c.vspan(39, 16, 34, ink[0])
    c.vspan(26, 17, 31, stl[5])  # corner chrome mullions
    c.vspan(38, 17, 31, stl[3])
    c.vspan(32, 17, 31, gls[4])  # front door seam

    for sy, cols in (
        (20, (wht[6], wht[6], pnk[5])),
        (25, (wht[6], org[5], wht[6])),
        (30, (org[5], wht[6], pnk[4])),
    ):
        c.hspan(27, 37, sy + 1, stl[4])  # wire rack
        for bi, bx in enumerate((27, 31, 35)):
            bcol = cols[bi]
            c.hspan(bx, bx + 2, sy - 1, bcol)
            c.hspan(bx, bx + 2, sy, cw[4] if bcol == wht[6] else cha[5])
            c.set(bx + 1, sy - 1, wht[6])
    # Misty steam condensation streaks on glass
    c.line(27, 19, 29, 17, gls[6])
    c.line(34, 24, 37, 21, wht[6])
    c.set(28, 27, gls[6])
    # Stainless warmer base (y=32..34)
    c.fill_span_area(25, 32, 39, 34, stl[3])
    c.hspan(26, 38, 32, stl[5])
    c.set(28, 33, red[4])  # power lamp
    c.set(36, 33, fol[5])

    # --- RIGHT ZONE: Amber-Lit Karaage Warmer Showcase (호박색 램프 아래 가라아게 온장고) (x=41..57, y=13..34) ---
    # 3/4 Dark steel & amber top hood (y=13..18)
    c.hspan(41, 57, 13, kur[1])
    c.fill_span_area(42, 14, 56, 17, kur[3])
    c.hspan(42, 56, 14, kur[5])
    c.hspan(41, 57, 18, org[4])  # glowing amber heat-lamp strip!
    c.hspan(43, 55, 19, org[5])  # brilliant warm lamp bulbs

    # Warm amber-lit showcase interior (y=19..32)
    c.fill_span_area(41, 19, 57, 32, org[0])
    c.vspan(41, 14, 34, kur[1])
    c.vspan(57, 14, 34, ink[0])
    c.vspan(42, 19, 32, stl[4])
    c.vspan(56, 19, 32, stl[2])

    # Upper tray (y=24): Crispy golden karaage nuggets
    c.hspan(43, 55, 25, stl[4])
    for kx, ky, kc in ((44, 23, org[4]), (46, 22, org[5]), (48, 23, cha[5]), (50, 22, org[4]), (52, 23, org[5]), (54, 24, cha[4])):
        c.fill_span_area(kx, ky, kx + 1, 24, kc)
        c.set(kx, ky, org[5])
        c.set(kx + 1, 24, org[2])

    # Lower tray (y=30): More karaage + skewered frankfurters & hash browns
    c.hspan(43, 55, 31, stl[4])
    for kx in (44, 46, 48):
        c.fill_span_area(kx, 28, kx + 1, 30, org[4])
        c.set(kx, 28, cha[7])
    # Red skewered frankfurters / corndogs on right half of lower tray
    for fx in (51, 54):
        c.vspan(fx, 27, 29, red[3])
        c.set(fx, 27, red[4])
        c.set(fx, 30, cha[7])  # stick

    # Glass diagonal reflection streaks & lower stainless frame
    c.line(43, 22, 46, 19, wht[6])
    c.line(51, 28, 54, 25, gls[6])
    c.fill_span_area(41, 32, 57, 34, stl[2])
    c.hspan(42, 56, 32, org[4])

    # --- FRONT SERVICE LEDGE PROPS: Tongs & Napkins (집게·냅킨) (y=34..38) ---
    # Silver tongs cup & tongs (집게) at x=21..24
    c.fill_span_area(21, 35, 23, 38, stl[3])
    c.set(21, 34, stl[6])
    c.set(23, 33, stl[6])
    c.set(22, 34, stl[5])
    # Napkin dispenser (냅킨) at x=37..41
    c.fill_span_area(37, 35, 40, 38, stl[2])
    c.fill_span_area(38, 33, 39, 35, wht[6])  # white tissues popping up
    # Mustard/ketchup packet caddy at x=50..54
    c.fill_span_area(50, 35, 54, 38, wd[3])
    c.set(51, 35, org[5])
    c.set(53, 35, red[3])

    # 3) Lower Konbini Island Cabinet Front (x=5..57, y=40..58, stepped 2px inward under counter lip!)
    c.hspan(5, 57, 40, crm[1])  # deep overhang shadow under counter lip
    # Iconic Konbini tricolor horizontal stripe ribbon (y=41..44)
    c.hspan(6, 56, 41, org[4])
    c.hspan(6, 56, 42, wht[6])
    c.hspan(6, 56, 43, fol[5])
    c.hspan(6, 56, 44, red[3])

    # Cream/white lower storage panels & sliding doors (y=45..55)
    for y in range(45, 56):
        for x in range(6, 57):
            col = crm[4] if x < 24 else (crm[3] if x < 42 else crm[2])
            c.set(x, y, col)
    # 3 Cabinet door frames & recessed steel pulls
    for dx0, dx1 in ((8, 21), (24, 39), (42, 54)):
        c.vspan(dx0, 46, 54, crm[1])
        c.vspan(dx1, 46, 54, crm[5])
        c.hspan(dx0, dx1, 46, crm[1])
        c.hspan(dx0 + 5, dx0 + 8, 49, stl[2])
        c.hspan(dx0 + 5, dx0 + 8, 50, stl[5])

    # Recessed dark stainless kickplate (y=56..58)
    c.fill_span_area(6, 56, 56, 57, kur[2])
    c.hspan(5, 57, 58, ink[0])

    return c


# ---------------------------------------------------------------------------
# 3. mc-in-r13-jumbo-lecture-tiered-desk (64x64)
# 불 켜진 계단 코를 사이에 둔 두 단의 참나무 연속 책상과 파란 접이 의자, 노트·노트북·필통, 좌석 번호판 끝판.
# ---------------------------------------------------------------------------
def build_lecture_tiered_desk() -> Canvas:
    c = Canvas(64, 64)
    ink = P["ink"]
    kur = P["kuro"]
    asp = P["asphalt"]
    stl = P["steel"]
    cha = P["cha"]
    ear = P["earth"]
    wd = P["wood"]
    blu = P["blue"]
    nav = P["navy"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    gls = P["glass"]
    org = P["orange"]
    tl = P["teal"]
    red = P["red"]

    # Contact shadows under stepped tiers & stair block
    c.fill_span_area(4, 59, 61, 61, kur[0])
    c.fill_span_area(59, 18, 61, 60, kur[0])

    # --- LEFT ZONE: Illuminated Stepped Staircase Aisle (불 켜진 계단 코) (x=3..13, y=7..59) ---
    steps = [
        (7, 16, asp[4], asp[1], 5),
        (17, 27, asp[3], asp[1], 4),
        (28, 38, asp[3], asp[0], 4),
        (39, 49, asp[2], asp[0], 3),
        (50, 58, asp[2], ink[0], 3),
    ]
    for sy0, sy1, tread_col, riser_col, xl in steps:
        nosing_y = sy1 - 3
        # 3/4 Horizontal carpet tread plane
        c.fill_span_area(xl, sy0, 13, nosing_y - 1, tread_col)
        # Glowing LED stair nosing corner!
        c.hspan(xl, 13, nosing_y, kur[4])
        for lx in range(xl + 1, 13):
            c.set(lx, nosing_y, org[5] if lx % 2 == 0 else cha[7])
        # Darker 3px vertical stair riser plane below the glowing nosing
        c.fill_span_area(xl, nosing_y + 1, 13, sy1, riser_col)
        c.hspan(xl + 1, 12, nosing_y + 1, org[2])  # warm downward LED spill on riser
        c.vspan(xl, sy0, sy1, kur[1])
        c.vspan(13, sy0, sy1, ink[0])
    c.hspan(3, 13, 59, ink[0])

    # Helper to draw 3 scalloped blue folding auditorium chairs (파란 접이 의자)
    def draw_chair_row(y_top: int) -> None:
        for cx0 in (16, 30, 44):
            cx1 = cx0 + 10
            # Curved padded backrest (y_top .. y_top+8)
            for y in range(y_top, y_top + 9):
                inset = 1 if y == y_top else 0
                for x in range(cx0 + inset, cx1 - inset + 1):
                    if x in (cx0 + inset, cx1 - inset) or y == y_top:
                        c.set(x, y, nav[1])
                    elif y == y_top + 1:
                        c.set(x, y, blu[5])
                    elif x < cx0 + 7:
                        c.set(x, y, blu[4] if y < y_top + 6 else blu[3])
                    else:
                        c.set(x, y, blu[3] if y < y_top + 6 else blu[2])
            # Steel pivot side arms & cushioned seat glimpse
            c.vspan(cx0, y_top + 5, y_top + 10, kur[2])
            c.vspan(cx1, y_top + 5, y_top + 10, kur[1])
            c.hspan(cx0 + 1, cx1 - 1, y_top + 9, blu[2])

    # --- UPPER TIER: Back Row Chairs + Continuous Oak Desk (y=4..32, x=14..59) ---
    # Raised platform floor strip behind lower row
    c.fill_span_area(14, 10, 58, 32, asp[1])
    draw_chair_row(4)

    # Upper continuous Golden-Oak Desk (7px 3/4 top y=13..19 + 1px front lip y=20 + modesty panel y=21..30)
    c.hspan(14, 59, 13, wd[0])
    for y in range(14, 20):
        for x in range(14, 60):
            if x in (14, 59):
                c.set(x, y, wd[1])
            else:
                grain = ((x * 3 + y * 5) % 11 == 0)
                base = cha[6] if x < 38 else cha[5]
                c.set(x, y, ear[3] if grain else base)
    c.hspan(15, 58, 20, cha[7])  # bright oak front bevel
    c.hspan(15, 58, 21, wd[1])   # under-lip eave shadow
    # Modesty oak front panel (y=22..30)
    for y in range(22, 31):
        for x in range(15, 58):
            c.set(x, y, cha[4] if (x % 9 != 0) else ear[2])

    # Upper Desk Props: Open Notebook, Glowing Laptop, Coffee Tumbler
    # Seat 1: Open white spiral notebook
    c.fill_span_area(18, 15, 24, 18, wht[6])
    c.vspan(21, 15, 18, cw[2])
    c.hspan(19, 20, 16, cw[1])
    c.hspan(22, 23, 17, cw[1])
    # Seat 2: Open silver laptop facing student
    c.fill_span_area(32, 12, 39, 16, stl[2])
    c.fill_span_area(33, 13, 38, 15, gls[5])  # glowing screen
    c.set(34, 14, wht[6])
    c.fill_span_area(32, 17, 39, 18, stl[5])  # keyboard base
    # Seat 3: Textbook + stainless tumbler
    c.fill_span_area(46, 15, 51, 18, red[3])
    c.hspan(47, 50, 16, wht[5])
    c.fill_span_area(53, 14, 54, 18, stl[5])
    c.hspan(53, 54, 14, kur[2])

    # Upper Tier Right Aisle End-Panel with Seat Row Number Plaque (좌석 번호판 끝판)
    c.fill_span_area(57, 14, 60, 31, wd[2])
    c.vspan(60, 14, 31, ink[0])
    c.vspan(57, 14, 31, cha[5])
    c.fill_span_area(58, 19, 59, 23, nav[2])
    c.set(58, 20, org[5])
    c.set(59, 22, wht[6])

    # --- LOWER TIER: Stepped Front Row Chairs + Continuous Oak Desk (y=27..59, x=14..60) ---
    draw_chair_row(26)

    # Lower Continuous Golden-Oak Desk (7px 3/4 top y=35..41 + lip y=42 + front oak panel y=43..54 + steel stanchions y=55..59)
    c.hspan(14, 59, 35, wd[0])
    for y in range(36, 42):
        for x in range(14, 60):
            if x in (14, 59):
                c.set(x, y, wd[1])
            else:
                grain = ((x * 5 + y * 7) % 13 == 0)
                base = cha[6] if (x < 34 and y < 40) else cha[5]
                c.set(x, y, ear[3] if grain else base)
    c.hspan(15, 58, 42, cha[7])  # crisp 1px front bevel
    c.hspan(15, 58, 43, wd[0])   # deep eave shadow

    # Front sculpted oak modesty panel (y=44..54) with recessed panel molding
    for y in range(44, 55):
        for x in range(15, 58):
            if y in (44, 54):
                c.set(x, y, wd[2])
            elif x in (29, 43):
                c.set(x, y, wd[1])
            else:
                in_recess = (46 <= y <= 52) and (x not in (15, 16, 28, 30, 42, 44, 56, 57))
                if in_recess:
                    c.set(x, y, cha[3] if x > 40 else cha[4])
                else:
                    c.set(x, y, cha[5] if x < 38 else cha[4])

    # Open under-desk gap with sturdy dark steel stanchion legs & chair feet (non-boxy bottom!)
    c.fill_span_area(15, 55, 57, 58, asp[0])
    for lx in (17, 30, 43, 55):
        c.fill_span_area(lx, 55, lx + 1, 59, kur[2])
        c.hspan(lx - 1, lx + 2, 59, ink[0])
    # Blue chair cushions peeking slightly below modesty panel in legroom
    for cx_foot in (21, 35, 49):
        c.hspan(cx_foot, cx_foot + 3, 56, blu[2])
        c.hspan(cx_foot, cx_foot + 3, 57, kur[1])

    # Lower Desk Props: Laptop, Spiral Notebook, Pencil Case (필통), Pens
    # Seat 1 (x=17..26): Sleek open laptop + wireless mouse
    c.fill_span_area(18, 34, 24, 38, kur[2])
    c.fill_span_area(19, 35, 23, 37, gls[6])
    c.fill_span_area(18, 39, 24, 40, stl[5])
    c.set(26, 39, wht[5])
    # Seat 2 (x=31..42): Open notebook + Teal zippered Pencil Case (필통) & yellow/red pens
    c.fill_span_area(31, 37, 37, 40, wht[6])
    c.vspan(34, 37, 40, cw[2])
    c.hspan(32, 33, 38, blu[4])
    c.hspan(35, 36, 39, cw[1])
    # Zippered pencil pouch (필통)
    c.fill_span_area(38, 38, 42, 40, tl[4])
    c.hspan(38, 42, 38, tl[5])
    c.set(42, 39, org[5])  # zipper pull
    c.line(38, 36, 40, 36, red[4])  # red pen beside notebook
    # Seat 3 (x=46..55): Open textbook + smartphone + highlighter
    c.fill_span_area(46, 37, 52, 40, crm[6])
    c.fill_span_area(47, 38, 48, 39, org[4])  # diagram
    c.fill_span_area(53, 38, 54, 40, kur[1])
    c.set(53, 39, gls[5])

    # Lower Tier Right Aisle End-Panel with Brass/Navy Seat Number Plaque (좌석 번호판 끝판)
    c.fill_span_area(57, 36, 60, 59, wd[2])
    c.vspan(57, 36, 58, cha[5])
    c.vspan(60, 36, 59, ink[0])
    c.hspan(57, 60, 59, ink[0])
    # Number plate plaque & floor aisle courtesy light
    c.fill_span_area(58, 41, 59, 46, nav[1])
    c.hspan(58, 59, 41, org[5])
    c.set(58, 43, wht[6])
    c.set(59, 44, wht[6])
    c.set(58, 56, org[5])  # aisle floor LED

    return c


# ---------------------------------------------------------------------------
# 4. mc-in-r13-jumbo-officetel-studio-bed-desk (64x64)
# 검은 철제 로프트 침대(매트리스·이불·베개·난간) 아래 참나무 책상과 모니터·스탠드·머그, 동쪽 사다리와 책장.
# ---------------------------------------------------------------------------
def build_officetel_studio_bed_desk() -> Canvas:
    c = Canvas(64, 64)
    ink = P["ink"]
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    blu = P["blue"]
    nav = P["navy"]
    cha = P["cha"]
    ear = P["earth"]
    wd = P["wood"]
    gls = P["glass"]
    org = P["orange"]
    red = P["red"]
    fol = P["foliage"]
    crm = P["cream"]

    # Grounded shadows under left drawer unit, desk chair casters, and right bookshelf/ladder
    c.fill_span_area(5, 58, 19, 60, kur[0])
    c.fill_span_area(22, 58, 36, 61, kur[0])
    c.fill_span_area(44, 58, 61, 61, kur[0])

    # Back under-loft recessed shadow backdrop (x=6..45, y=25..44) so study alcove reads deep 3D!
    c.fill_span_area(6, 25, 45, 44, ink[1])
    c.fill_span_area(7, 26, 44, 38, kur[1])

    # --- EAST SIDE: Integrated Bookshelf Tower (동쪽 책장) (x=45..58, y=24..59) ---
    c.fill_span_area(45, 24, 58, 59, wd[1])
    c.vspan(45, 24, 59, kur[1])
    c.vspan(58, 24, 59, ink[0])
    # 3 Bookshelf cubbies (y=26..35, y=37..46, y=48..57)
    shelf_books = [
        (26, 34, [(47, 48, red[3]), (49, 50, blu[4]), (51, 51, wht[5]), (52, 53, cha[6]), (54, 55, fol[4])]),
        (37, 45, [(47, 48, nav[3]), (49, 49, org[4]), (50, 51, crm[5]), (52, 53, red[2]), (54, 56, blu[3])]),
        (48, 56, [(47, 51, crm[4]), (53, 54, cha[5]), (55, 56, tl_col := P["teal"][3])]),
    ]
    for sy0, sy1, spines in shelf_books:
        c.fill_span_area(46, sy0, 57, sy1, wd[0])
        c.hspan(46, 57, sy1 + 1, cha[5])  # oak shelf plank
        for bx0, bx1, bcol in spines:
            top_y = sy0 + (1 if (bx0 % 2 == 0) else 2)
            c.fill_span_area(bx0, top_y, bx1, sy1, bcol)
            c.hspan(bx0, bx1, top_y, wht[5] if bcol == crm[4] else bcol)
            if bcol != crm[4]:
                c.set(bx0, top_y + 1, wht[5])  # spine label dot

    # --- UNDER-LOFT STUDY ALCOVE: Oak Desk + Monitor + Lamp + Mug + Chair (x=6..45, y=27..60) ---
    # Warm light glow cast on back wall by desk lamp
    c.fill_span_area(9, 31, 18, 37, kur[2])
    c.fill_span_area(11, 33, 16, 37, wd[3])

    # Golden-Oak Study Desk (7px 3/4 top surface y=38..44 + 1px front lip y=45)
    c.hspan(6, 45, 37, wd[0])
    for y in range(38, 45):
        for x in range(6, 46):
            # Warm amber lamp light pool on left of desk (x=9..19)
            in_light = (9 <= x <= 19 and 39 <= y <= 43)
            grain = ((x * 3 + y * 5) % 10 == 0)
            if in_light:
                c.set(x, y, cha[7] if not grain else cha[6])
            else:
                c.set(x, y, (cha[6] if x < 30 else cha[5]) if not grain else ear[3])
    c.hspan(6, 45, 45, cha[7])  # bright oak front bevel
    c.hspan(6, 45, 46, wd[1])   # desk apron

    # Articulated Desk Lamp (스탠드) at left (x=9..15, y=28..40)
    c.fill_span_area(9, 39, 12, 40, kur[2])  # weighted base
    c.line(10, 38, 9, 33, kur[4])            # lower arm
    c.line(9, 33, 13, 29, kur[5])            # upper arm
    c.fill_span_area(12, 29, 15, 31, cha[6]) # brass cone shade
    c.hspan(13, 15, 31, org[5])              # glowing warm bulb!
    c.set(14, 32, wht[6])

    # Open notebook under lamp light (x=13..19, y=40..43)
    c.fill_span_area(13, 40, 19, 43, wht[6])
    c.vspan(16, 40, 43, cw[2])

    # Ultrawide LCD Monitor (모니터, Class-B slim 1px top bezel!) (x=21..35, y=28..39)
    c.fill_span_area(26, 37, 30, 39, stl[3])  # stand neck & base
    c.hspan(25, 31, 39, stl[5])
    c.fill_span_area(21, 28, 35, 36, kur[1])  # slim dark bezel
    c.hspan(21, 35, 28, kur[4])               # 1px top edge highlight
    c.fill_span_area(22, 29, 34, 35, gls[1])  # dark IDE screen
    # Code editor & cyan UI preview panes on monitor
    c.fill_span_area(23, 30, 27, 34, gls[2])
    c.hspan(23, 26, 30, gls[6])
    c.hspan(23, 25, 32, org[4])
    c.hspan(23, 27, 33, tl_col)
    c.fill_span_area(29, 30, 33, 34, gls[4])
    c.hspan(30, 32, 31, wht[6])
    # Compact white mechanical keyboard & mouse on desk
    c.fill_span_area(23, 41, 31, 43, wht[5])
    c.hspan(24, 30, 42, cw[2])
    c.fill_span_area(33, 41, 34, 43, wht[5])

    # Red Ceramic Coffee Mug (머그) on right of desk (x=38..41, y=39..43)
    c.fill_span_area(38, 40, 40, 43, red[3])
    c.hspan(38, 40, 39, wht[6])
    c.set(39, 39, wd[2])  # coffee inside
    c.vspan(41, 41, 42, red[4])  # mug handle

    # Under-desk Left Oak Drawer Pedestal (x=6..17, y=47..58)
    c.fill_span_area(6, 47, 17, 58, cha[4])
    c.vspan(17, 47, 58, wd[1])
    for dy in (48, 53):
        c.hspan(8, 15, dy, wd[2])
        c.hspan(10, 13, dy + 2, stl[5])

    # Tucked Ergonomic Rolling Desk Chair in open legroom (x=23..34, y=45..60)
    # Curved navy backrest & seat cushion creating leggy open bottom silhouette
    c.fill_span_area(25, 45, 32, 51, nav[2])
    c.hspan(26, 31, 45, blu[4])
    c.fill_span_area(24, 51, 33, 54, nav[3])
    c.hspan(25, 32, 52, blu[4])
    # Center pneumatic column & 5-star caster legs
    c.vspan(28, 55, 58, kur[2])
    c.vspan(29, 55, 58, stl[4])
    c.hspan(24, 33, 58, kur[3])
    for cx_wheel in (24, 28, 33):
        c.fill_span_area(cx_wheel, 59, cx_wheel + 1, 60, kur[1])

    # --- UPPER LOFT BED: Black Steel Frame + Mattress + Pillows + Duvet + Guardrail (y=2..25) ---
    # 4 Main Vertical Black Steel Corner Posts rising to y=2 as distinct bedpost finials!
    for px_post in (4, 58):
        c.vspan(px_post, 2, 59, ink[0])
        c.vspan(px_post + 1, 2, 59, kur[3])
        c.vspan(px_post + 2, 2, 59, kur[1])
        c.hspan(px_post, px_post + 2, 2, stl[5])  # chrome/steel post cap

    # Headboard arch bar on left (y=3..6) & lower back rail (y=5..6)
    c.vspan(7, 3, 7, kur[3])
    c.hspan(4, 16, 3, kur[4])
    c.hspan(7, 57, 5, kur[3])
    c.hspan(7, 57, 6, kur[1])

    # Deep 3/4 Mattress & Cozy Bedding (x=7..57, y=7..21)
    c.fill_span_area(7, 7, 57, 21, wht[5])
    c.hspan(7, 57, 7, cw[3])

    # Two plump pillows propped on left (베개, x=8..16, y=6..19) peeking above back rail!
    for py0, py1 in ((6, 12), (13, 19)):
        c.fill_span_area(8, py0, 15, py1, wht[6])
        c.hspan(8, 15, py1, cw[3])
        c.vspan(15, py0, py1, cw[4])
        c.set(11, py0 + 2, cw[3])  # soft pillow dimple

    # Crisp folded white top-sheet turn-down strip (x=19..23, y=7..21)
    c.fill_span_area(19, 7, 22, 21, wht[6])
    c.vspan(19, 7, 21, cw[2])

    # Quilted Indigo-Blue Duvet Comforter (이불, x=23..56, y=7..21)
    for y in range(7, 22):
        for x in range(23, 57):
            if y == 7 or x == 56:
                c.set(x, y, blu[2])
            elif y <= 9:
                c.set(x, y, blu[5])
            elif y >= 19:
                c.set(x, y, blu[2])
            else:
                # Quilted baffle seams & fabric folds
                fold = (x in (31, 40, 49))
                c.set(x, y, blu[3] if fold else blu[4])

    # Front Black Steel Safety Guardrail (난간, x=7..46, y=13..21) — open gap at x=47..56 for ladder!
    c.hspan(7, 46, 13, kur[5])
    c.hspan(7, 46, 14, kur[2])
    c.vspan(46, 13, 22, kur[3])  # guardrail end post next to ladder opening
    c.vspan(47, 13, 22, ink[0])
    for gx in range(11, 45, 5):
        c.vspan(gx, 15, 21, kur[2])
        c.vspan(gx + 1, 15, 21, ink[0])

    # Heavy Black Steel Loft Platform Apron Beam (y=22..25)
    c.hspan(4, 60, 22, kur[4])
    c.fill_span_area(4, 23, 60, 24, kur[1])
    c.hspan(4, 60, 25, ink[0])
    # Rivet bolts at corners
    for rx in (5, 46, 59):
        c.set(rx, 23, stl[5])

    # --- EAST CLIMBING LADDER (동쪽 사다리, x=47..56, y=12..60) with arched safety grab-handles ---
    for lx in (47, 55):
        c.vspan(lx, 13, 60, ink[0])
        c.vspan(lx + 1, 13, 60, kur[4])
        # Arched top grab-handle loop hooking into loft entry
        c.hspan(lx + 1, lx + 2, 12, stl[5])
        c.set(lx + 2, 13, kur[2])
    # 6 Grippy oak-and-steel ladder rungs
    for ry in range(25, 58, 6):
        c.hspan(49, 54, ry, stl[5])
        c.hspan(49, 54, ry + 1, cha[5])
        c.hspan(49, 54, ry + 2, ink[0])

    return c


# ---------------------------------------------------------------------------
# 5. mc-in-r13-jumbo-arcade-dance-stage (64x80)
# 네온 마키, 화면 둘과 스피커 탑, 안전 바 아래 발판 둘(화살표 4개씩 점등).
# ---------------------------------------------------------------------------
def build_arcade_dance_stage() -> Canvas:
    c = Canvas(64, 80)
    ink = P["ink"]
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    gls = P["glass"]
    blu = P["blue"]
    nav = P["navy"]
    pnk = P["pink"]
    red = P["red"]
    org = P["orange"]
    fol = P["foliage"]
    tl = P["teal"]

    # Grounded shadows behind cabinet & around twin dance floor stage
    c.fill_span_area(5, 45, 59, 48, kur[0])
    c.fill_span_area(4, 74, 61, 78, kur[0])
    c.fill_span_area(59, 49, 61, 76, kur[0])

    # --- 1. TOP WINGED NEON MARQUEE & SPOTLIGHT HORNS (y=2..16) ---
    # Flanking angled top strobe/horn pods (x=5..10 and x=53..58)
    for sx0, sx1 in ((5, 10), (53, 58)):
        c.fill_span_area(sx0, 6, sx1, 14, kur[2])
        c.hspan(sx0, sx1, 6, kur[5])
        c.vspan(sx0, 6, 14, ink[0])
        c.vspan(sx1, 6, 14, ink[0])
        c.fill_span_area(sx0 + 1, 8, sx1 - 1, 12, gls[5] if sx0 < 30 else pnk[4])
        c.set(sx0 + 2, 9, wht[6])

    # Center sculpted 3/4 Neon Marquee Header (x=10..53, y=2..16)
    c.hspan(12, 51, 2, ink[0])
    # 4px sloped 3/4 top canopy
    c.hspan(12, 51, 3, kur[5])
    c.hspan(11, 52, 4, kur[4])
    c.hspan(10, 53, 5, kur[3])
    c.hspan(10, 53, 6, stl[5])  # chrome marquee upper bezel
    # Blazing Neon Marquee Face (y=7..14)
    c.fill_span_area(10, 7, 53, 14, nav[1])
    c.vspan(10, 5, 15, ink[0])
    c.vspan(53, 5, 15, ink[0])
    c.hspan(11, 52, 7, pnk[4])
    c.hspan(11, 52, 14, gls[5])
    # Vibrant pixel rhythm logo ("DANCE" wave + starbursts)
    c.fill_span_area(13, 9, 16, 12, gls[6])
    c.set(14, 10, nav[1])
    c.fill_span_area(18, 9, 21, 12, pnk[5])
    c.fill_span_area(23, 8, 40, 13, pnk[3])
    for lx in (25, 29, 33, 37):
        c.vspan(lx, 9, 12, wht[6])
        c.set(lx + 1, 9, org[5])
    c.fill_span_area(42, 9, 45, 12, org[5])
    c.fill_span_area(47, 9, 50, 12, gls[6])
    c.hspan(10, 53, 15, ink[0])

    # --- 2. FLANKING SPEAKER TOWERS & DUAL SCREENS CABINET (y=16..45, x=5..58) ---
    # Left (x=5..15) & Right (x=48..58) Speaker Towers (narrower than 60px dance stage below!)
    for tx0, tx1, ring_top, ring_bot in (
        (5, 15, pnk[4], gls[5]),
        (48, 58, gls[5], pnk[4]),
    ):
        # 3/4 top cap of tower (y=15..18)
        c.fill_span_area(tx0, 15, tx1, 18, kur[4])
        c.hspan(tx0, tx1, 15, kur[6])
        c.fill_span_area(tx0, 19, tx1, 45, kur[1])
        c.vspan(tx0, 15, 45, ink[0])
        c.vspan(tx1, 15, 45, ink[0])
        c.vspan(tx0 + 1, 19, 44, kur[3])
        # Circular LED-ringed woofers (2 stacked per tower: cy=25 and cy=36)
        for wcy, rcol in ((25, ring_top), (36, ring_bot)):
            wcx = (tx0 + tx1) / 2.0
            for y in range(wcy - 4, wcy + 5):
                for x in range(tx0 + 2, tx1 - 1):
                    d = math.hypot(x - wcx, y - wcy)
                    if 3.1 <= d <= 4.3:
                        c.set(x, y, rcol)
                    elif d < 3.1:
                        c.set(x, y, kur[4] if d < 1.3 else ink[0])

    # Center Dual-Monitor Bay (화면 둘, x=16..47, y=16..32)
    c.fill_span_area(16, 16, 47, 32, kur[2])
    # Left Screen (1P: x=18..30, y=18..30) & Right Screen (2P: x=33..45, y=18..30)
    for sx0, sx1, theme in ((18, 30, gls), (33, 45, pnk)):
        c.fill_span_area(sx0 - 1, 17, sx1 + 1, 31, ink[0])
        c.fill_span_area(sx0, 18, sx1, 30, nav[0])
        # Top life-gauge HUD bar
        c.hspan(sx0 + 1, sx0 + 5, 19, fol[5])
        c.hspan(sx1 - 4, sx1 - 1, 19, org[5])
        # 4 receptor target columns + scrolling neon rhythm arrows
        for col_i, ax in enumerate(range(sx0 + 1, sx1, 3)):
            c.set(ax, 21, stl[5])  # top receptor
            ay = 23 + ((col_i * 3 + (1 if sx0 > 30 else 0)) % 6)
            acol = pnk[5] if col_i % 2 == 0 else gls[6]
            c.fill_span_area(ax, ay, ax + 1, ay + 1, acol)
            c.set(ax, ay, wht[6])
        # Center combo flash
        c.hspan(sx0 + 4, sx0 + 8, 25, org[5])

    # Sloped 3/4 Control Deck (y=32..38, x=16..47)
    c.hspan(16, 47, 32, stl[5])
    c.fill_span_area(16, 33, 47, 36, kur[4])
    # 1P & 2P glowing start/select button pads & IC card readers
    c.fill_span_area(19, 34, 22, 35, pnk[4])
    c.set(24, 34, fol[5])
    c.fill_span_area(27, 34, 29, 35, gls[5])  # card reader
    c.fill_span_area(34, 34, 36, 35, gls[5])
    c.set(39, 34, fol[5])
    c.fill_span_area(41, 34, 44, 35, pnk[4])
    c.hspan(16, 47, 37, stl[6])  # front chrome deck lip

    # Lower Cabinet Coin Box & Bass Grille (y=38..46, x=16..47)
    c.fill_span_area(16, 38, 47, 45, kur[1])
    c.fill_span_area(28, 39, 35, 44, kur[2])
    c.vspan(30, 40, 43, red[4])  # glowing coin slots
    c.vspan(33, 40, 43, red[4])
    for gy in (40, 42, 44):
        c.hspan(18, 25, gy, kur[3])
        c.hspan(38, 45, gy, kur[3])

    # --- 3. TWIN DANCE FLOOR PADS (4 GLOWING ARROWS EACH) & CHROME SAFETY BARS (y=45..77) ---
    # Heavy elevated steel dance platform stepping wider (x=2..61, y=45..74) than cabinet!
    c.fill_span_area(2, 45, 61, 70, kur[2])
    c.hspan(2, 61, 45, stl[4])
    c.vspan(2, 45, 74, ink[0])
    c.vspan(61, 45, 74, ink[0])
    # Center coupler bridge between 1P & 2P pads (x=30..33)
    c.fill_span_area(30, 46, 33, 70, kur[1])
    c.vspan(31, 47, 69, kur[3])

    # Helper to draw a crisp 3/4 Dance Pad with 4 illuminated acrylic arrow panels
    def draw_dance_pad(px0: int) -> None:
        # Pad bounds: px0 .. px0+23 (width 24), y=46..67 (height 22)
        c.fill_span_area(px0, 46, px0 + 23, 67, stl[3])
        # Corner brushed-steel plates with rivets & center stomp plate
        for cx0, cy0 in ((px0 + 1, 47), (px0 + 16, 47), (px0 + 1, 61), (px0 + 16, 61)):
            c.fill_span_area(cx0, cy0, cx0 + 6, cy0 + 5, stl[4])
            c.set(cx0 + 1, cy0 + 1, stl[6])
            c.set(cx0 + 5, cy0 + 4, kur[2])
        # Center metallic stomp square (x=px0+8..px0+15, y=53..60)
        c.fill_span_area(px0 + 8, 53, px0 + 15, 60, kur[2])
        c.fill_span_area(px0 + 9, 54, px0 + 14, 59, stl[3])
        c.set(px0 + 11, 56, org[4])
        c.set(px0 + 12, 56, org[4])

        # UP Arrow Panel (x=px0+8..px0+15, y=47..52) — Neon Pink/Magenta
        c.fill_span_area(px0 + 8, 47, px0 + 15, 52, pnk[3])
        c.fill_span_area(px0 + 9, 48, px0 + 14, 51, pnk[4])
        c.hspan(px0 + 11, px0 + 12, 48, wht[6])
        c.hspan(px0 + 10, px0 + 13, 49, wht[6])
        c.set(px0 + 9, 50, wht[6]); c.hspan(px0 + 11, px0 + 12, 50, wht[6]); c.set(px0 + 14, 50, wht[6])
        c.hspan(px0 + 11, px0 + 12, 51, pnk[5])

        # DOWN Arrow Panel (x=px0+8..px0+15, y=61..66) — Neon Pink/Magenta
        c.fill_span_area(px0 + 8, 61, px0 + 15, 66, pnk[3])
        c.fill_span_area(px0 + 9, 62, px0 + 14, 65, pnk[4])
        c.hspan(px0 + 11, px0 + 12, 62, pnk[5])
        c.set(px0 + 9, 63, wht[6]); c.hspan(px0 + 11, px0 + 12, 63, wht[6]); c.set(px0 + 14, 63, wht[6])
        c.hspan(px0 + 10, px0 + 13, 64, wht[6])
        c.hspan(px0 + 11, px0 + 12, 65, wht[6])

        # LEFT Arrow Panel (x=px0+1..px0+7, y=53..60) — Electric Cyan-Blue
        c.fill_span_area(px0 + 1, 53, px0 + 7, 60, blu[3])
        c.fill_span_area(px0 + 2, 54, px0 + 6, 59, gls[5])
        c.set(px0 + 2, 56, wht[6])
        c.vspan(px0 + 3, 55, 57, wht[6])
        c.set(px0 + 4, 54, wht[6]); c.set(px0 + 4, 56, wht[6]); c.set(px0 + 4, 58, wht[6])
        c.set(px0 + 5, 56, wht[6])

        # RIGHT Arrow Panel (x=px0+16..px0+22, y=53..60) — Electric Cyan-Blue
        c.fill_span_area(px0 + 16, 53, px0 + 22, 60, blu[3])
        c.fill_span_area(px0 + 17, 54, px0 + 21, 59, gls[5])
        c.set(px0 + 21, 56, wht[6])
        c.vspan(px0 + 20, 55, 57, wht[6])
        c.set(px0 + 19, 54, wht[6]); c.set(px0 + 19, 56, wht[6]); c.set(px0 + 19, 58, wht[6])
        c.set(px0 + 18, 56, wht[6])

    draw_dance_pad(5)   # 1P Left Pad
    draw_dance_pad(35)  # 2P Right Pad

    # Dark rear deck border behind pads (y=68..70) so chrome safety bars read in crisp 3D!
    c.fill_span_area(3, 68, 60, 70, kur[1])

    # Platform 3/4 Front Steel Riser Edge & Caution Corner Bumpers (y=71..74)
    c.hspan(3, 60, 71, stl[5])
    c.fill_span_area(3, 72, 60, 73, kur[2])
    c.hspan(2, 61, 74, ink[0])
    for hx0, hx1 in ((3, 7), (56, 60)):
        c.fill_span_area(hx0, 71, hx1, 73, org[4])
        c.set(hx0 + 1, 72, kur[1])
        c.set(hx0 + 3, 73, kur[1])
    c.hspan(11, 26, 72, gls[5])
    c.hspan(38, 53, 72, pnk[4])

    # Twin Freestanding 3D Chrome U-Shaped Safety Bars (안전 바, y=66..76)
    for bx0, bx1 in ((7, 26), (37, 56)):
        # Angled floor mounting brackets extending to y=76
        for ux in (bx0, bx1):
            c.fill_span_area(ux - 1, 74, ux + 2, 76, kur[3])
            c.hspan(ux - 1, ux + 2, 76, ink[0])
            c.vspan(ux, 67, 75, wht[6])
            c.vspan(ux + 1, 67, 75, stl[4])
            c.vspan(ux + 2, 68, 75, ink[0])
        # Elevated horizontal chrome handrail at y=67..68 (clear dark gap y=69..70 below it!)
        c.hspan(bx0 + 1, bx1, 67, wht[6])
        c.hspan(bx0 + 1, bx1, 68, stl[4])
        # Padded black foam handgrips in center of safety bar
        c.hspan(bx0 + 6, bx1 - 5, 67, kur[3])
        c.hspan(bx0 + 6, bx1 - 5, 68, ink[0])

    return c


# ---------------------------------------------------------------------------
# 6. mc-in-r13-jumbo-dept-perfume-rotunda (64x80)
# 금 테 대리석 원형 카운터와 핑크 래커 앞면, 둘레의 테스터·향수병, 가운데 조명 유리 향수 탑과 금관.
# ---------------------------------------------------------------------------
def build_dept_perfume_rotunda() -> Canvas:
    c = Canvas(64, 80)
    ink = P["ink"]
    kur = P["kuro"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    gls = P["glass"]
    pnk = P["pink"]
    red = P["red"]
    cha = P["cha"]
    org = P["orange"]
    blu = P["blue"]
    fol = P["foliage"]
    wd = P["wood"]

    cx, cy = 31.5, 46.5
    rx_out, ry_out = 27.5, 17.5
    rx_in, ry_in = 13.0, 8.2

    # 1) Elliptical floor contact shadow under circular rotunda
    for y in range(52, 78):
        for x in range(4, 61):
            d = math.hypot((x - (cx + 1.2)) / (rx_out + 1.0), (y - 59.5) / (ry_out + 0.5))
            if d <= 1.0:
                c.set(x, y, kur[0])

    # 2) Curved Pink Lacquer Cylindrical Front & Base Skirt (핑크 래커 앞면)
    # Extrudes vertically down by 12px from the 3/4 counter ellipse (cy=46.5 -> base cy=58.5)
    skirt_h = 12
    for x in range(4, 60):
        nx = (x - cx) / rx_out
        if abs(nx) > 1.0:
            continue
        y_front_rim = int(round(cy + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_bot = y_front_rim + skirt_h
        for y in range(y_front_rim, y_bot + 1):
            if abs(nx) > 0.95 or y == y_bot:
                c.set(x, y, pnk[0] if y < y_bot else ink[0])
            elif y >= y_bot - 2:
                # Brushed Gold Kick-Base Ring
                gcol = org[5] if -0.55 < nx < -0.15 else (cha[6] if nx < 0.35 else cha[4])
                c.set(x, y, gcol if y == y_bot - 2 else cha[3])
            elif y == y_front_rim + 1:
                # Overhang shadow right beneath gold counter rim
                c.set(x, y, pnk[1])
            else:
                # Glossy vertical fluted Pink Lacquer cylinder shading!
                flute = (x % 4 == 0)
                if -0.62 <= nx <= -0.32:
                    col = wht[6] if (not flute and nx > -0.50 and y < y_bot - 5) else pnk[5]
                elif nx < 0.10:
                    col = pnk[3] if flute else pnk[4]
                elif nx < 0.58:
                    col = pnk[2] if flute else pnk[3]
                else:
                    col = pnk[1] if flute else pnk[2]
                c.set(x, y, col)

    # 3) Circular Gold-Trimmed Carrara Marble Counter Ring (금 테 대리석 원형 카운터)
    for y in range(27, 67):
        for x in range(3, 61):
            dx = x - cx
            dy = y - cy
            ro = math.hypot(dx / rx_out, dy / ry_out)
            ri = math.hypot(dx / rx_in, dy / ry_in)
            if ro <= 1.03:
                if ro >= 0.94:
                    # Outer gleaming Gold Trim Rim
                    if dy > 0 and ro > 0.99:
                        c.set(x, y, cha[2])
                    elif dx + dy < -6:
                        c.set(x, y, org[5])
                    elif dx < 8:
                        c.set(x, y, cha[6])
                    else:
                        c.set(x, y, cha[4])
                elif ri <= 0.92:
                    # Inner rotunda center well (dark plush base under glass tower)
                    c.set(x, y, pnk[0] if ri > 0.78 else wd[1])
                elif ri <= 1.02:
                    # Inner gold collar rim
                    c.set(x, y, cha[6] if dx < 0 else cha[4])
                else:
                    # White-veined Carrara Marble top surface (soft connected wisps, zero speckle)
                    vein = ((x + 2 * y) % 17 in (0, 1)) and ((x - y) % 9 < 4)
                    if vein:
                        c.set(x, y, cw[3] if dx > 6 else wht[4])
                    else:
                        c.set(x, y, wht[6] if (dx + dy < 4) else (wht[5] if dx < 12 else wht[4]))

    # 2px 3/4 thickness on front outer gold counter edge
    for x in range(5, 59):
        nx = (x - cx) / rx_out
        if abs(nx) <= 0.97:
            yf = int(round(cy + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.set(x, yf, org[5] if nx < -0.1 else (cha[6] if nx < 0.45 else cha[4]))
            c.set(x, yf + 1, cha[3] if nx < 0.3 else cha[2])

    # 4) Central Illuminated Glass Perfume Tower & Ornate Gold Crown (가운데 조명 유리 향수 탑과 금관)
    # Stepped circular gold pedestal base inside center well (x=21..42, y=44..49)
    for y in range(44, 50):
        hw = 10 if y < 47 else 11
        for x in range(int(cx - hw), int(cx + hw) + 1):
            nx = (x - cx) / hw
            if y == 49:
                c.set(x, y, cha[2])
            else:
                c.set(x, y, org[5] if nx < -0.2 else (cha[6] if nx < 0.4 else cha[3]))

    # Illuminated Cylindrical/Octagonal Glass Perfume Column (x=22..41, y=15..44)
    for y in range(15, 45):
        for x in range(22, 42):
            if x in (22, 41):
                c.set(x, y, cha[3] if x == 41 else cha[5])  # outer gold frame posts
            elif x in (26, 37):
                c.set(x, y, cha[6] if x == 26 else cha[4])  # octagonal gold mullions
            else:
                # Luminous backlit crystal showcase interior
                if x < 26:
                    c.set(x, y, gls[5])
                elif x <= 31:
                    c.set(x, y, wht[6] if (x + y) % 5 != 0 else gls[6])
                elif x <= 36:
                    c.set(x, y, gls[6])
                else:
                    c.set(x, y, gls[4])

    # 3 Internal Glass Shelves inside Tower with Jewel-like Signature Perfume Flacons (y=23, 32, 41)
    tower_shelves = [
        (23, [(24, pnk[4]), (28, org[4]), (32, red[3]), (35, blu[4])]),
        (32, [(24, gls[3]), (28, red[4]), (31, org[5]), (35, pnk[3]), (38, fol[4])]),
        (41, [(24, org[4]), (28, pnk[4]), (32, blu[3]), (35, red[3])]),
    ]
    for sy, bottles in tower_shelves:
        c.hspan(23, 40, sy + 1, gls[3])
        c.hspan(24, 39, sy + 2, cha[5])  # gold shelf rim
        for bx, bcol in bottles:
            c.fill_span_area(bx, sy - 2, bx + 1, sy, bcol)
            c.set(bx, sy - 2, wht[6])    # crystal highlight
            c.set(bx, sy - 3, org[5])    # gold atomizer cap

    # Ornate Sculpted Royal Gold Crown & Illuminated Crystal Dome (금관, y=3..15, x=21..42)
    # Faceted crystal chandelier dome interior (y=6..12) so crown glows luxuriously!
    for y in range(6, 13):
        hw = int(round(8.5 * math.sqrt(max(0.0, 1.0 - ((12.5 - y) / 7.0) ** 2))))
        for x in range(int(cx - hw), int(cx + hw) + 1):
            c.set(x, y, wht[6] if (x + y) % 3 == 0 else (gls[6] if x < cx else gls[5]))
    # Crown base circlet band (y=12..15)
    c.fill_span_area(21, 13, 42, 15, cha[5])
    c.hspan(21, 42, 12, org[5])
    c.hspan(21, 42, 15, cha[2])
    for gx in range(23, 41, 4):
        c.set(gx, 14, wht[6])  # pearl/diamond studs in crown band
    # Sculpted royal gold crown ribs & fleurons converging to finial orb (y=3..11)
    c.line(22, 12, 26, 7, org[5])
    c.line(23, 12, 27, 7, cha[6])
    c.line(27, 12, 29, 6, org[5])
    c.line(36, 12, 34, 6, cha[5])
    c.line(41, 12, 37, 7, cha[4])
    c.line(40, 12, 36, 7, cha[5])
    c.vspan(31, 3, 12, org[5])
    c.vspan(32, 3, 12, cha[6])
    c.hspan(30, 33, 4, org[5])  # royal cross/orb finial
    # Crown jewel points along upper crest
    for px_pt, py_pt in ((21, 10), (26, 6), (31, 2), (32, 2), (37, 6), (42, 10)):
        c.set(px_pt, py_pt, wht[6])
        c.set(px_pt, py_pt + 1, org[5])

    # 5) Testers, Perfume Bottles, Vanity Mirrors & Trays around the Marble Counter Ring (둘레의 테스터·향수병)
    # Back-left & back-right mini testers (partially flanking the tower)
    for bx, by, bcol in ((15, 34, pnk[4]), (18, 32, org[4]), (45, 32, blu[4]), (48, 34, red[3])):
        c.fill_span_area(bx, by, bx + 1, by + 2, bcol)
        c.set(bx, by - 1, org[5])

    # Left & Right wing velvet tester mats + gold-framed oval tabletop vanity mirrors
    c.fill_span_area(8, 41, 14, 46, pnk[2])  # left velvet tray
    c.fill_span_area(9, 38, 11, 41, gls[6])  # standing oval mirror
    c.vspan(8, 38, 41, cha[6])
    c.vspan(12, 38, 41, cha[4])
    c.fill_span_area(13, 42, 14, 44, org[5]) # gold perfume flacon

    c.fill_span_area(49, 41, 55, 46, pnk[2]) # right velvet tray
    c.fill_span_area(52, 38, 54, 41, gls[5]) # standing oval mirror
    c.vspan(51, 38, 41, cha[5])
    c.vspan(55, 38, 41, cha[3])
    c.fill_span_area(49, 42, 50, 44, pnk[4])

    # Front arc testers: lipstick palette, blotter-strip fan, crystal perfume bottles
    front_testers = [
        (14, 52, red[3], org[5]),
        (17, 54, pnk[4], org[5]),
        (23, 56, gls[5], org[5]),
        (26, 57, org[4], wht[6]),
        (36, 57, pnk[5], org[5]),
        (39, 56, blu[4], org[5]),
        (45, 54, red[4], org[5]),
        (48, 52, cha[6], wht[6]),
    ]
    for tx, ty, bcol, ccol in front_testers:
        c.fill_span_area(tx, ty, tx + 1, ty + 2, bcol)
        c.set(tx, ty, wht[6])
        c.set(tx, ty - 1, ccol)
    # Center-front white blotter strip stand & open pink compact mirror (x=30..34, y=55..59)
    c.fill_span_area(30, 56, 31, 58, cha[5])
    c.set(30, 54, wht[6]); c.set(31, 55, wht[6])  # blotter paper strips
    c.fill_span_area(33, 57, 34, 58, pnk[3])
    c.set(33, 56, gls[6])

    return c


# ---------------------------------------------------------------------------
# 7. mc-in-r13-jumbo-council-oval-table (80x64)
# 녹색 가죽 상감 참나무 타원 상판, 명패·서류·구스넥 마이크·물병·노트북.
# ---------------------------------------------------------------------------
def build_council_oval_table() -> Canvas:
    c = Canvas(80, 64)
    ink = P["ink"]
    kur = P["kuro"]
    cha = P["cha"]
    ear = P["earth"]
    wd = P["wood"]
    dwd = P["darkwood"]
    org = P["orange"]
    fol = P["foliage"]
    grn = P["green"]
    wht = P["white"]
    cw = P["coolwhite"]
    stl = P["steel"]
    gls = P["glass"]
    red = P["red"]
    blu = P["blue"]

    cx, cy = 39.5, 24.5
    rx, ry = 35.5, 17.5
    rx_in, ry_in = 27.0, 11.2

    # 1) Grounded shadow & Recessed Twin Carved Oak Pedestals beneath oval overhang (y=43..60)
    c.fill_span_area(16, 57, 65, 60, kur[0])
    for y in range(54, 60):
        c.hspan(20, 61, y, kur[0])

    # Central oak stretcher trestle beam connecting twin pedestals (x=27..52, y=50..54)
    c.fill_span_area(27, 50, 52, 53, dwd[2])
    c.hspan(27, 52, 51, wd[3])
    c.hspan(27, 52, 54, ink[0])

    # Left (x=19..29) & Right (x=50..60) Fluted Carved Oak Pedestals + Splayed Feet
    for px0, px1 in ((19, 29), (50, 60)):
        for y in range(44, 57):
            for x in range(px0, px1 + 1):
                if y < 47:
                    # Deep under-table cast shadow on top of pedestal
                    c.set(x, y, dwd[1])
                else:
                    flute = ((x - px0) in (2, 5, 8))
                    if x == px0 or x == px1:
                        c.set(x, y, ink[0])
                    elif flute:
                        c.set(x, y, wd[1])
                    else:
                        c.set(x, y, cha[4] if (x - px0) < 5 else cha[3])
        # Splayed carved pedestal feet (y=56..59)
        c.fill_span_area(px0 - 3, 56, px1 + 3, 58, wd[3])
        c.hspan(px0 - 2, px1 + 1, 56, cha[5])
        c.hspan(px0 - 3, px1 + 3, 59, ink[0])

    # 2) Thick 3/4 Molded Oak Table Apron Skirt along front half of ellipse (5px deep!)
    apron_h = 5
    for x in range(4, 76):
        nx = (x - cx) / rx
        if abs(nx) > 1.0:
            continue
        yf = int(round(cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for dy_a in range(1, apron_h + 1):
            y = yf + dy_a
            if dy_a == apron_h or abs(nx) > 0.97:
                c.set(x, y, dwd[0])
            elif dy_a == 1:
                # Molded rim groove shadow
                c.set(x, y, wd[2] if nx < 0.2 else wd[1])
            else:
                col = cha[5] if nx < -0.35 else (cha[4] if nx < 0.25 else (cha[3] if nx < 0.68 else wd[2]))
                c.set(x, y, col)

    # 3) Sweeping 3/4 Oval Tabletop: Polished Oak Rim + Brass Pinstripe + Emerald Leather Inlay
    for y in range(6, 44):
        for x in range(3, 77):
            dx = x - cx
            dy = y - cy
            ro = math.hypot(dx / rx, dy / ry)
            ri = math.hypot(dx / rx_in, dy / ry_in)
            if ro <= 1.00:
                if ro >= 0.955:
                    # Crisp smooth outer oak rim outline & front 1px bevel highlight
                    if dy < 1:
                        c.set(x, y, wd[0] if ro >= 0.975 else cha[6])
                    else:
                        c.set(x, y, cha[7] if dx < 12 else cha[5])
                elif ri >= 1.03:
                    # Wide Golden-Oak outer border with subtle wood grain
                    grain = ((x + y * 6) % 14 == 0) and (ro < 0.94)
                    if grain:
                        c.set(x, y, ear[3] if dx < 10 else ear[2])
                    else:
                        if dx + dy * 1.5 < -12:
                            c.set(x, y, cha[7])
                        elif dx < 14:
                            c.set(x, y, cha[6])
                        else:
                            c.set(x, y, cha[5])
                elif ri >= 0.96:
                    # Fine Gold/Brass tooled inlay pinstripe + 1px recessed step shadow on north arc
                    if dy < -2 and ri < 1.00:
                        c.set(x, y, fol[0])
                    else:
                        c.set(x, y, org[5] if dx < 0 else cha[6])
                else:
                    # Rich Emerald-Green Tooled Leather Inlay (녹색 가죽 상감)
                    tex = ((x * 5 + y * 3) % 17 == 0)
                    if dx + dy * 1.8 < -10:
                        c.set(x, y, fol[4] if not tex else grn[3])
                    elif dx + dy * 1.5 < 12:
                        c.set(x, y, fol[3] if not tex else grn[2])
                    else:
                        c.set(x, y, grn[2] if not tex else fol[2])

    # 4) Rich Council Tabletop Props (명패·서류·구스넥 마이크·물병·노트북)
    # West Head Seat (President, x=7..19, y=20..29): Brass Nameplate, Open Laptop, Water Bottle
    # Nameplate (명패)
    c.fill_span_area(7, 23, 8, 26, wht[6])
    c.vspan(9, 23, 26, org[4])
    # Open silver laptop (노트북) angled toward west seat
    c.fill_span_area(14, 21, 18, 27, stl[2])
    c.fill_span_area(15, 22, 17, 26, gls[5])  # glowing screen
    c.set(16, 23, wht[6])
    c.fill_span_area(11, 22, 13, 26, stl[5])  # keyboard
    # Water bottle (물병)
    c.fill_span_area(12, 18, 13, 20, gls[6])
    c.hspan(12, 13, 17, blu[4])

    # East End Seat (Vice-President, x=62..72, y=20..29): Nameplate, Manila Folder & Docs, Mic, Water
    c.fill_span_area(70, 23, 71, 26, wht[6])
    c.vspan(69, 23, 26, cha[5])
    c.fill_span_area(63, 22, 67, 26, wht[6])
    c.hspan(64, 66, 23, cw[2])
    c.set(63, 25, red[3])  # seal/stamp on document
    # Gooseneck mic arching from base
    c.set(62, 20, kur[1])
    c.line(62, 19, 64, 18, kur[3])
    c.set(61, 19, red[4])  # live mic LED

    # 3 North Council Seats (x=23..30, x=37..44, x=51..58)
    north_seats = [
        (24, True),
        (38, False),
        (52, True),
    ]
    for sx, has_bottle in north_seats:
        # Tent Nameplate near north oak rim (y=10..11)
        c.fill_span_area(sx + 1, 10, sx + 5, 11, wht[6])
        c.hspan(sx + 2, sx + 4, 11, cw[2])
        # Document stack (서류, y=14..18)
        c.fill_span_area(sx, 14, sx + 5, 18, wht[5])
        c.fill_span_area(sx + 1, 15, sx + 5, 18, wht[6])
        c.hspan(sx + 2, sx + 4, 16, cw[2])
        c.set(sx + 5, 15, org[4] if has_bottle else blu[4])  # sticky tab
        # Gooseneck Microphone (구스넥 마이크): weighted dark base + gleaming chrome neck + red LED tip
        c.fill_span_area(sx + 6, 17, sx + 7, 18, kur[0])
        c.vspan(sx + 6, 14, 16, stl[5])
        c.set(sx + 5, 13, red[4])
        c.set(sx + 5, 14, red[3])
        # Clear Water Bottle (물병)
        if has_bottle:
            c.fill_span_area(sx - 3, 14, sx - 2, 17, gls[5])
            c.set(sx - 3, 15, wht[6])
            c.hspan(sx - 3, sx - 2, 13, blu[4])

    # 3 South Council Seats (x=22..29, x=36..44, x=50..57)
    south_seats = [
        (23, "docs"),
        (37, "binder"),
        (51, "docs"),
    ]
    for sx, kind in south_seats:
        # Nameplate facing outward on front oak border (y=38..39)
        c.fill_span_area(sx + 1, 38, sx + 5, 39, org[4])
        c.hspan(sx + 1, sx + 5, 39, wht[6])
        # Documents / Folder on green leather inlay (y=31..35)
        if kind == "binder":
            c.fill_span_area(sx - 1, 31, sx + 5, 35, wd[2])
            c.fill_span_area(sx, 32, sx + 4, 34, wht[6])
            c.hspan(sx + 1, sx + 3, 33, red[3])
        else:
            c.fill_span_area(sx, 31, sx + 5, 35, wht[6])
            c.hspan(sx + 1, sx + 4, 32, cw[2])
            c.hspan(sx + 1, sx + 3, 34, cw[2])
            c.line(sx + 6, 32, sx + 6, 35, org[5])  # brass pen
        # Gooseneck Microphone curving toward south seat (gleaming silver stem + red live LED)
        c.fill_span_area(sx - 3, 32, sx - 2, 33, kur[0])
        c.line(sx - 2, 31, sx - 1, 34, stl[5])
        c.set(sx - 2, 30, red[4])  # live mic LED
        # Water bottle & glass tumbler
        c.fill_span_area(sx + 7, 32, sx + 8, 35, gls[6])
        c.hspan(sx + 7, sx + 8, 31, wht[6])
        c.set(sx + 7, 33, gls[4])

    # Center agenda dossier / wireless conference speakerphone hub at (38..41, 23..26)
    c.fill_span_area(38, 23, 41, 26, kur[2])
    c.set(39, 24, gls[6])
    c.set(40, 24, fol[5])

    return c


# ---------------------------------------------------------------------------
# 8. mc-in-r13-jumbo-hosp-nurse-command (80x64)
# 호두나무 접수 턱을 두른 곡면 데스크, 모니터 셋, 차트 꽂이, 호출 표시판, 매단 안내판.
# ---------------------------------------------------------------------------
def build_hosp_nurse_command() -> Canvas:
    c = Canvas(80, 64)
    ink = P["ink"]
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    gls = P["glass"]
    blu = P["blue"]
    nav = P["navy"]
    tl = P["teal"]
    wd = P["wood"]
    fwd = P["floorwood"]
    cha = P["cha"]
    org = P["orange"]
    red = P["red"]
    pnk = P["pink"]
    fol = P["foliage"]

    cx = 39.5

    # 1) Overhead Suspended Hospital Wayfinding Sign (매단 안내판, x=22..57, y=2..12)
    for rx_rod in (27, 52):
        c.vspan(rx_rod, 1, 4, stl[4])
        c.vspan(rx_rod + 1, 1, 4, ink[0])
    # 3/4 Top bezel of suspended sign
    c.hspan(22, 57, 4, stl[5])
    c.hspan(22, 57, 5, wht[6])
    c.fill_span_area(22, 6, 57, 11, blu[2])
    c.vspan(22, 4, 12, ink[0])
    c.vspan(57, 4, 12, ink[0])
    c.hspan(22, 57, 12, nav[0])
    # Medical Cross Icon on left of sign (x=25..29, y=7..10)
    c.fill_span_area(25, 7, 29, 10, wht[6])
    c.hspan(26, 28, 8, tl[4])
    c.vspan(27, 7, 10, tl[4])
    # Crisp pixel lettering blocks ("NURSE STATION") + green status arrow
    for tx in (32, 35, 38, 41, 45, 48):
        c.fill_span_area(tx, 7, tx + 1, 10, wht[6])
    c.fill_span_area(52, 8, 54, 9, tl[5])

    # 2) Back Nurse Console Spine & Patient Call Display Board (호출 표시판, x=25..54, y=14..23)
    c.fill_span_area(24, 14, 55, 24, cw[2])
    c.hspan(24, 55, 14, wht[5])
    c.fill_span_area(26, 15, 53, 21, kur[1])  # dark digital call matrix
    # 2x6 Ward Call Indicator Grid (green/cyan normal + blinking red/orange call alerts!)
    call_cols = [
        [tl[4], tl[4], org[5], tl[4], gls[5], red[4]],
        [gls[5], tl[4], tl[4], org[4], tl[4], tl[4]],
    ]
    for row_i, rcols in enumerate(call_cols):
        ry = 16 + row_i * 3
        for col_i, lcol in enumerate(rcols):
            lx = 28 + col_i * 4
            c.fill_span_area(lx, ry, lx + 2, ry + 1, lcol)

    # 3) Curved Horseshoe Station Geometry (x=4..75)
    # Outer horseshoe ellipse centered at (39.5, 22.0), rx_out=35.5, ry_out=22.0 (front arc reaches y=44)
    # Front skirt extrudes down by 14px (y_bot reaches y=58 at center!)
    cy_arc = 22.0
    rx_o, ry_o = 35.5, 21.5
    rx_ledge_in, ry_ledge_in = 29.5, 16.0
    rx_work_in, ry_work_in = 19.0, 8.5
    skirt_h = 14

    # Curved floor contact shadow
    for x in range(5, 77):
        nx = (x - (cx + 1.0)) / (rx_o + 1.0)
        if abs(nx) <= 1.0:
            yb = int(round(cy_arc + ry_o * math.sqrt(max(0.0, 1.0 - nx * nx)))) + skirt_h
            c.vspan(x, yb - 1, yb + 2, kur[0])

    # Curved Front Clinical-White Facade + Blue LED Cove + Teal Accent Band + Steel Kickplate
    for x in range(4, 76):
        nx = (x - cx) / rx_o
        if abs(nx) > 1.0:
            continue
        yf = int(round(cy_arc + ry_o * math.sqrt(max(0.0, 1.0 - nx * nx))))
        yb = yf + skirt_h
        for y in range(yf, yb + 1):
            dy_s = y - yf
            if abs(nx) > 0.96 or dy_s == skirt_h:
                c.set(x, y, ink[0])
            elif dy_s <= 1:
                # Walnut front edge thickness
                c.set(x, y, fwd[3] if nx < 0.2 else wd[2])
            elif dy_s == 2:
                # Glowing Ice-Blue LED Cove Strip right beneath the walnut overhang!
                c.set(x, y, wht[6] if -0.5 < nx < 0.1 else (gls[6] if nx < 0.5 else blu[4]))
            elif dy_s == 3:
                c.set(x, y, gls[4] if nx < 0.4 else blu[3])
            elif dy_s >= skirt_h - 2:
                # Brushed stainless baseboard
                c.set(x, y, stl[4] if nx < 0 else stl[2])
            elif dy_s == skirt_h - 4:
                # Hospital teal stripe band
                c.set(x, y, tl[4] if nx < 0.3 else tl[3])
            else:
                # Smooth cylinder-shaded clinical white curved panels
                seam = (x in (14, 26, 39, 53, 65))
                if seam:
                    c.set(x, y, cw[2])
                elif nx < -0.35:
                    c.set(x, y, wht[6])
                elif nx < 0.25:
                    c.set(x, y, wht[5])
                elif nx < 0.68:
                    c.set(x, y, wht[4])
                else:
                    c.set(x, y, cw[2])

    # Inner Nurse Work Deck & Raised Walnut Horseshoe Reception Ledge (y=18..45)
    for y in range(18, 45):
        for x in range(4, 76):
            dx = x - cx
            dy = y - cy_arc
            if dy < -3:
                continue
            ro = math.hypot(dx / rx_o, max(0.0, dy) / ry_o) if dy >= 0 else abs(dx) / rx_o
            rl = math.hypot(dx / rx_ledge_in, max(0.0, dy) / ry_ledge_in) if dy >= 0 else abs(dx) / rx_ledge_in
            rw = math.hypot(dx / rx_work_in, max(0.0, dy) / ry_work_in) if dy >= 0 else abs(dx) / rx_work_in

            if ro <= 1.0:
                if rl >= 1.0:
                    # Raised 3/4 Walnut Wood Reception Transaction Ledge (smooth radial grain, zero dot speckle)
                    if ro > 0.96:
                        c.set(x, y, wd[1] if dy < 2 else fwd[5])
                    elif rl < 1.03:
                        c.set(x, y, wd[2])
                    else:
                        ring_band = int(ro * 16) % 3 == 0
                        if dx < -8:
                            c.set(x, y, cha[5] if not ring_band else fwd[4])
                        elif dx < 14:
                            c.set(x, y, fwd[4] if not ring_band else fwd[3])
                        else:
                            c.set(x, y, fwd[3] if not ring_band else wd[3])
                elif rl >= 0.93:
                    # Step-down shadow from raised walnut cap onto inner white work desk
                    c.set(x, y, cw[1])
                elif rw >= 1.0:
                    # Lower Inner Clinical-White Nurse Work Surface
                    c.set(x, y, wht[5] if dx < 12 else cw[4])
                elif y >= 23:
                    # Central nurse standing well floor
                    c.set(x, y, stl[1] if (x + y) % 4 == 0 else kur[2])

    # Back cap outlines on left & right wings of the horseshoe (y=18..20)
    c.hspan(4, 10, 18, wd[1])
    c.hspan(69, 75, 18, wd[1])

    # 4) Three Clinical LCD Monitors (모니터 셋) + Keyboards + Chart Racks (차트 꽂이)
    # Monitor 1: Left Wing Station (x=15..23, y=20..28)
    c.fill_span_area(15, 20, 23, 26, kur[2])
    c.hspan(15, 23, 20, kur[5])  # slim 1px top bezel
    c.fill_span_area(16, 21, 22, 25, gls[1])
    c.hspan(17, 21, 22, tl[5])   # EKG line
    c.hspan(17, 20, 24, gls[6])
    c.fill_span_area(18, 27, 20, 28, stl[4])
    c.fill_span_area(17, 29, 22, 30, cw[2])  # keyboard

    # Monitor 2: Center Command Station (x=35..44, y=24..32)
    c.fill_span_area(35, 24, 44, 30, kur[2])
    c.hspan(35, 44, 24, kur[5])
    c.fill_span_area(36, 25, 43, 29, gls[1])
    c.hspan(37, 42, 26, gls[6])
    c.set(38, 27, fol[5]); c.set(39, 26, wht[6]); c.set(40, 28, fol[5])
    c.fill_span_area(38, 31, 41, 32, stl[4])
    c.fill_span_area(36, 33, 43, 34, cw[2])  # keyboard

    # Monitor 3: Right Wing Station (x=56..64, y=20..28)
    c.fill_span_area(56, 20, 64, 26, kur[2])
    c.hspan(56, 64, 20, kur[5])
    c.fill_span_area(57, 21, 63, 25, gls[1])
    c.fill_span_area(58, 22, 60, 24, gls[5])
    c.vspan(62, 22, 24, org[4])
    c.fill_span_area(59, 27, 61, 28, stl[4])
    c.fill_span_area(57, 29, 62, 30, cw[2])

    # Vertical Multi-Slot Medical Chart Racks (차트 꽂이) at (x=25..31, y=24..31) & (x=48..54, y=24..31)
    for rx0, binders in (
        (25, [blu[4], tl[4], pnk[4], wht[6]]),
        (48, [org[4], blu[4], fol[4], pnk[4]]),
    ):
        c.fill_span_area(rx0, 25, rx0 + 6, 31, stl[2])
        for bi, bcol in enumerate(binders):
            bx = rx0 + 1 + bi
            c.vspan(bx, 24, 30, bcol)
            c.set(bx, 25, wht[6])

    # Desk phone (x=32..34, y=31..33), hand-sanitizer bottle & sign-in clipboard on front walnut ledge
    c.fill_span_area(32, 31, 34, 33, wht[6])
    c.vspan(32, 31, 33, cw[3])
    # Sanitizer pump on left walnut transaction counter (x=21..22, y=35..38)
    c.fill_span_area(21, 36, 22, 38, gls[6])
    c.set(21, 35, wht[6])
    # Patient sign-in clipboard & pen stand on front center walnut ledge (x=37..42, y=39..42)
    c.fill_span_area(37, 39, 41, 42, wht[6])
    c.hspan(38, 40, 39, stl[4])
    c.hspan(38, 40, 41, cw[2])
    c.vspan(43, 39, 41, blu[4])

    return c


# ---------------------------------------------------------------------------
# 9. mc-in-r13-jumbo-izakaya-u-bar (80x64)
# 숯불 그릴 구덩이를 두른 히노키 ㄷ자 카운터, 꼬치·연기·타레 항아리, 자리마다 접시·사케·맥주잔, 위 배기 후드.
# ---------------------------------------------------------------------------
def build_izakaya_u_bar() -> Canvas:
    c = Canvas(80, 64)
    ink = P["ink"]
    kur = P["kuro"]
    ibu = P["ibushi"]
    stl = P["steel"]
    stn = P["stone"]
    cha = P["cha"]
    aka = P["aka"]
    wd = P["wood"]
    dwd = P["darkwood"]
    brk = P["brick"]
    red = P["red"]
    org = P["orange"]
    wht = P["white"]
    cw = P["coolwhite"]
    tl = P["teal"]
    fol = P["foliage"]

    # Floor contact shadow around U-bar
    c.fill_span_area(5, 58, 77, 61, kur[0])
    c.fill_span_area(75, 19, 77, 59, kur[0])

    # 1) Overhead Flared Dark-Steel Izakaya Exhaust Hood (위 배기 후드, x=23..56, y=2..15)
    # Upper chimney duct (x=34..45, y=2..6)
    c.fill_span_area(34, 2, 45, 6, ibu[2])
    c.vspan(34, 2, 6, ink[0])
    c.vspan(45, 2, 6, ink[0])
    c.hspan(35, 44, 2, ibu[5])
    c.vspan(36, 3, 5, ibu[4])
    # Flared 3/4 trapezoidal hood canopy (y=6..15)
    for y in range(6, 15):
        flare = int((y - 6) * 1.4)
        xl = max(23, 33 - flare)
        xr = min(56, 46 + flare)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 6:
                c.set(x, y, ink[0] if x == xr else ibu[0])
            elif x in (31, 48):
                c.set(x, y, ibu[1])  # riveted hood seam
            elif x < 34:
                c.set(x, y, ibu[4] if y < 12 else ibu[5])
            elif x < 46:
                c.set(x, y, ibu[3])
            else:
                c.set(x, y, ibu[2])
    # Hood lower lip & warm firelight reflection along bottom grease rim (y=14..15)
    c.hspan(23, 56, 14, ibu[5])
    c.hspan(23, 56, 15, cha[3])
    for rx_riv in (26, 32, 39, 47, 53):
        c.set(rx_riv, 13, ibu[6])

    # 2) Central Chef Pit & Glowing Binchotan Charcoal Yakitori Grill (숯불 그릴 구덩이, x=20..59, y=16..36)
    c.fill_span_area(20, 16, 59, 36, stn[0])  # dark stone chef pit floor
    # Brick & cast-iron rectangular grill trough (x=24..49, y=20..32)
    c.fill_span_area(24, 20, 49, 32, stn[2])
    c.hspan(24, 49, 20, stn[4])
    c.hspan(24, 49, 32, ink[0])
    # Bed of glowing red-orange Binchotan embers (x=26..47, y=22..30)
    for y in range(22, 31):
        for x in range(26, 48):
            v = (x * 7 + y * 11) % 7
            ecol = org[5] if v == 0 else (org[4] if v in (1, 2) else (red[3] if v in (3, 4) else red[2]))
            c.set(x, y, ecol)
    # Chrome grill support bars across trough
    c.hspan(25, 48, 23, stl[4])
    c.hspan(25, 48, 29, stl[4])

    # Rows of Sizzling Yakitori Skewers (꼬치) across the grill (x=26..46, y=21..32)
    for idx_s, sx in enumerate(range(26, 47, 3)):
        c.vspan(sx, 30, 32, cha[7])  # bamboo skewer handles sticking out front
        # Distinct chunky roasted meat pieces & green negi scallion rings
        c.fill_span_area(sx, 22, sx + 1, 23, aka[5] if idx_s % 2 == 0 else cha[5])
        c.set(sx + 1, 23, dwd[2])  # savory grill char mark
        c.hspan(sx, sx + 1, 25, fol[5] if idx_s % 2 == 0 else aka[6])
        c.fill_span_area(sx, 27, sx + 1, 28, aka[4] if idx_s % 2 == 0 else aka[5])
        c.set(sx, 27, aka[6])

    # Glazed Ceramic Tare Sauce Jars (타레 항아리) & Prep Tray on Chef Counter (x=50..58, y=20..33)
    for jx, jy in ((51, 21), (54, 26)):
        c.fill_span_area(jx, jy + 1, jx + 3, jy + 5, brk[1])
        c.hspan(jx + 1, jx + 2, jy, cha[5])       # wooden lid / rim
        c.set(jx + 1, jy + 2, brk[4])             # glossy ceramic highlight
        c.vspan(jx + 3, jy + 1, jy + 5, dwd[0])
        c.set(jx + 2, jy - 1, cha[7])             # bamboo ladle tip
    # Raw skewer prep tray on left chef ledge (x=21..23, y=23..30)
    c.fill_span_area(21, 23, 23, 30, stl[4])
    c.vspan(22, 24, 29, aka[6])

    # Delicate Opaque Smoke Wisps (연기) curling up from grill toward exhaust hood (y=14..22)
    smoke_pts = [
        (30, 21, cw[4]), (29, 19, cw[5]), (30, 17, cw[4]), (31, 15, stn[4]),
        (37, 20, cw[5]), (38, 18, wht[5]), (37, 16, cw[4]),
        (43, 21, cw[4]), (44, 19, cw[5]), (43, 17, stn[5]),
    ]
    for sx, sy, scol in smoke_pts:
        c.set(sx, sy, scol)

    # 3) U-Shaped (ㄷ자) Silky Hinoki Wood Counter Top (x=4..75, y=16..45)
    # Left wing: x=4..20, y=16..36 | Right wing: x=59..75, y=16..36 | Front bar: x=4..75, y=36..44
    def in_u_top(x: int, y: int) -> bool:
        if 4 <= x <= 75 and 36 <= y <= 44:
            return True
        if (4 <= x <= 20 or 59 <= x <= 75) and 16 <= y <= 36:
            return True
        return False

    for y in range(16, 45):
        for x in range(4, 76):
            if not in_u_top(x, y):
                continue
            # Outer & inner border outlines of the U-counter
            is_outer = (x in (4, 75)) or (y == 16 and (x <= 20 or x >= 59))
            is_inner_well = (y == 36 and 21 <= x <= 58) or (x == 20 and y < 36) or (x == 59 and y < 36)
            if is_outer:
                c.set(x, y, wd[1])
            elif y == 44:
                # Crisp 1px bright hinoki front bevel edge
                c.set(x, y, aka[7] if x < 45 else cha[7])
            elif is_inner_well:
                c.set(x, y, cha[4])
            else:
                # Silky pale-golden Hinoki wood plank grain (longitudinal streaks, zero dot speckle!)
                if x <= 20 or x >= 59:
                    plank = (x in (9, 15, 64, 70)) and (18 <= y <= 34) and (y % 5 != 0)
                else:
                    plank = (y in (39, 42)) and ((x + y * 3) % 7 < 4)
                base = cha[7] if (x < 48 and y < 42) else cha[6]
                c.set(x, y, cha[5] if plank else base)

    # Inner vertical apron inside the U-well (y=35..36 shadow)
    c.vspan(21, 17, 35, wd[0])
    c.vspan(58, 17, 35, wd[0])

    # 4) Place Settings at 8 Counter Seats (자리마다 접시·사케·맥주잔)
    # Left wing seats (y=19..24, y=28..33)
    for sy, drink in ((19, "beer"), (28, "sake")):
        # Ceramic yakitori plate with skewer
        c.fill_span_area(9, sy + 1, 14, sy + 4, wht[5])
        c.fill_span_area(10, sy + 2, 13, sy + 3, cw[3])
        c.hspan(10, 13, sy + 2, aka[5])  # yakitori skewer on plate
        if drink == "beer":
            # Frothy golden draft beer mug (맥주잔)
            c.fill_span_area(16, sy + 1, 17, sy + 3, org[4])
            c.hspan(16, 17, sy, wht[6])
        else:
            # Turquoise ceramic sake flask & tiny cup (사케)
            c.fill_span_area(16, sy + 1, 17, sy + 3, tl[4])
            c.set(16, sy, wht[6])
            c.set(15, sy + 4, wht[6])

    # Right wing seats (y=19..24, y=28..33)
    for sy, drink in ((19, "sake"), (28, "beer")):
        c.fill_span_area(65, sy + 1, 70, sy + 4, wht[5])
        c.hspan(66, 69, sy + 2, aka[5])
        if drink == "beer":
            c.fill_span_area(62, sy + 1, 63, sy + 3, org[4])
            c.hspan(62, 63, sy, wht[6])
        else:
            c.fill_span_area(62, sy + 1, 63, sy + 3, tl[4])
            c.set(62, sy, wht[6])
            c.set(64, sy + 4, wht[6])

    # Front counter 4 seats (x=10, 26, 44, 60; y=37..43)
    front_seats = [
        (10, "beer"),
        (26, "sake"),
        (44, "beer"),
        (60, "sake"),
    ]
    for sx, drink in front_seats:
        # Rectangular ceramic plate with yakitori skewers & green garnish
        c.fill_span_area(sx, 39, sx + 5, 42, wht[6])
        c.fill_span_area(sx + 1, 40, sx + 4, 41, cw[3])
        c.hspan(sx + 1, sx + 3, 40, aka[5])
        c.set(sx + 4, 41, fol[5])
        if drink == "beer":
            # Frothy golden beer mug + handle
            c.fill_span_area(sx + 7, 38, sx + 8, 41, org[4])
            c.hspan(sx + 7, sx + 8, 37, wht[6])
            c.vspan(sx + 9, 39, 40, cw[4])
        else:
            # Tokkuri sake flask + ochoko cup
            c.fill_span_area(sx + 7, 38, sx + 8, 41, tl[4])
            c.set(sx + 7, 37, tl[5])
            c.fill_span_area(sx + 10, 40, sx + 11, 41, wht[6])

    # Red shichimi spice shakers on counter
    c.set(22, 38, red[4]); c.set(22, 39, wd[2])
    c.set(55, 38, red[4]); c.set(55, 39, wd[2])

    # 5) Vertical Hinoki Wood-Slat Lattice Skirt (y=45..58) & Dark Stone Plinth
    c.hspan(4, 75, 45, wd[0])  # deep eave shadow under hinoki counter overhang
    c.hspan(5, 74, 46, cha[4]) # upper rail
    for y in range(47, 56):
        c.set(4, y, wd[0])
        c.set(75, y, ink[0])
        for x in range(5, 75):
            mod = (x - 5) % 3
            if mod == 0:
                c.set(x, y, cha[5] if x < 50 else cha[4])
            elif mod == 1:
                c.set(x, y, cha[4] if x < 50 else cha[3])
            else:
                c.set(x, y, wd[1])  # dark recess groove between hinoki slats
    c.hspan(5, 74, 56, cha[3])
    # Dark granite foot plinth (y=57..58)
    c.fill_span_area(4, 57, 75, 58, stn[1])
    c.hspan(4, 75, 58, ink[0])

    return c


# ---------------------------------------------------------------------------
# 10. mc-in-r13-jumbo-mart-seafood-island (80x64)
# 곡면 유리 덮개 아래 얼음 위 고등어·도미·연어 토막·대게·조개·문어, 빨간 간판과 파란 LED 띠, 펜던트 등.
# ---------------------------------------------------------------------------
def build_mart_seafood_island() -> Canvas:
    c = Canvas(80, 64)
    ink = P["ink"]
    kur = P["kuro"]
    stl = P["steel"]
    til = P["tile"]
    nav = P["navy"]
    blu = P["blue"]
    gls = P["glass"]
    wht = P["white"]
    cw = P["coolwhite"]
    red = P["red"]
    pnk = P["pink"]
    org = P["orange"]
    aka = P["aka"]
    cha = P["cha"]
    crm = P["cream"]
    brk = P["brick"]
    fol = P["foliage"]
    stn = P["stone"]

    # Helper for stadium / rounded-end horizontal x-bounds at row y
    def stadium_span(y: int, y0: int, y1: int, x0: int, x1: int, rad: int) -> tuple[int, int]:
        inset = 0
        if y - y0 < rad:
            dy = rad - (y - y0)
            inset = rad - int(round(math.sqrt(max(0.0, rad * rad - dy * dy))))
        elif y1 - y < rad:
            dy = rad - (y1 - y)
            inset = rad - int(round(math.sqrt(max(0.0, rad * rad - dy * dy))))
        return x0 + inset, x1 - inset

    # 1) Stadium-curved floor contact shadow (y=46..61)
    for y in range(46, 62):
        xl, xr = stadium_span(min(y, 58), 42, 58, 5, 77, 6)
        if y >= 57:
            c.hspan(xl, xr, y, kur[0])
        else:
            c.hspan(xr - 2, xr, y, kur[0])

    # 2) Overhead Twin Pendant Lamps & Bold Red Seafood Market Sign (빨간 간판, 펜던트 등, y=2..18)
    # Twin chrome signboard poles rising from island spine (x=28, x=51)
    for px_pole in (28, 51):
        c.vspan(px_pole, 2, 19, stl[5])
        c.vspan(px_pole + 1, 2, 19, stl[1])

    # Center Bold Red Market Signboard (빨간 간판, x=24..55, y=3..13)
    c.hspan(24, 55, 3, red[4])  # 3/4 top bevel
    c.fill_span_area(24, 4, 55, 12, red[2])
    c.vspan(24, 3, 13, ink[0])
    c.vspan(55, 3, 13, ink[0])
    c.hspan(24, 55, 13, red[0])
    # Crisp white inner border
    c.hspan(25, 54, 4, wht[5])
    c.hspan(25, 54, 12, wht[4])
    # Silver-white pixel Fish Icon on left of sign (x=27..34, y=6..10)
    c.hspan(29, 33, 7, wht[6])
    c.hspan(28, 34, 8, wht[6])
    c.hspan(29, 33, 9, gls[6])
    c.vspan(27, 7, 9, wht[6])  # forked tail
    c.set(33, 8, red[1])       # fish eye
    # Bold white pixel lettering ("수산" / market characters, x=37..52, y=6..10)
    c.hspan(38, 41, 6, wht[6]); c.set(39, 7, wht[6]); c.hspan(37, 42, 9, wht[6]); c.vspan(39, 9, 10, wht[6])
    c.vspan(45, 6, 9, wht[6]); c.set(46, 7, wht[6]); c.vspan(49, 6, 9, wht[6]); c.hspan(45, 50, 10, wht[6])

    # Left (x=11..19) & Right (x=60..68) Conical Enamel Pendant Lamps (펜던트 등, y=1..13)
    for lcx in (15, 64):
        c.vspan(lcx, 1, 6, kur[3])          # suspension cord
        c.hspan(lcx - 1, lcx + 1, 6, stl[4])
        c.hspan(lcx - 2, lcx + 2, 7, til[4])
        c.hspan(lcx - 3, lcx + 3, 8, til[3])
        c.hspan(lcx - 4, lcx + 4, 9, til[2])
        c.hspan(lcx - 4, lcx + 4, 10, stl[5])  # white/chrome shade rim
        c.hspan(lcx - 3, lcx + 3, 11, wht[6])  # bright spotlight bulb!
        c.hspan(lcx - 1, lcx + 1, 12, org[5])

    # 3) Lower Refrigerated Stadium Base & Electric-Blue LED Strip (파란 LED 띠, y=41..58)
    for y in range(41, 59):
        xl, xr = stadium_span(min(y, 55), 39, 55, 4, 75, 6)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 58:
                c.set(x, y, ink[0])
            elif y <= 43:
                # Brushed stainless bumper rub-rail
                c.set(x, y, wht[6] if y == 42 and x < 55 else stl[4])
            elif y in (44, 45):
                # Blazing Electric-Blue LED Strip (파란 LED 띠)!
                if y == 44:
                    c.set(x, y, wht[6] if (14 < x < 64 and x % 5 == 0) else gls[6])
                else:
                    c.set(x, y, blu[4] if x < 58 else blu[3])
            elif y == 46:
                c.set(x, y, blu[2])
            elif y >= 56:
                # Recessed dark kickplate
                c.set(x, y, kur[1])
            else:
                # Curved dark slate-navy insulated refrigeration panels
                nx = (x - 39.5) / 35.5
                seam = (x in (19, 39, 59))
                if seam:
                    c.set(x, y, nav[0])
                elif nx < -0.45:
                    c.set(x, y, til[3])
                elif nx < 0.35:
                    c.set(x, y, til[2])
                else:
                    c.set(x, y, til[1])

    # Refrigeration louver grilles & digital -2C thermometer display on front cabinet
    for gy in (49, 51, 53):
        c.hspan(23, 33, gy, stl[2])
        c.hspan(46, 56, gy, stl[2])
    c.fill_span_area(36, 49, 43, 52, kur[0])
    c.hspan(38, 41, 50, gls[6])  # glowing cyan temp readout

    # 4) Rounded Stadium Crushed-Ice Seafood Bed (얼음 위 수산물, x=4..75, y=19..41)
    for y in range(19, 42):
        xl, xr = stadium_span(y, 19, 41, 4, 75, 6)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 19:
                c.set(x, y, stl[2])
            elif x in (xl + 1, xr - 1) or y in (20, 41):
                # Brushed stainless chilled tub rim
                c.set(x, y, stl[5] if (x + y < 65) else stl[3])
            else:
                # Calm cool-blue Sparkling Crushed-Ice Bed so vivid seafood pops at 1x!
                h = (x * 13 + y * 7) % 13
                icol = cw[5] if h < 6 else (gls[6] if h < 10 else (wht[6] if h == 10 else cw[4]))
                c.set(x, y, icol)

    # Stainless tray dividers across the ice bed
    for dx_div in (19, 30, 41, 53, 62):
        c.vspan(dx_div, 22, 39, stl[3])

    # --- 6 DISTINCT SEAFOOD DISPLAY ZONES ON CRUSHED ICE ---
    # Zone 1 (x=8..18, y=24..38): Whole Silver-Blue Mackerel (고등어, 3 diagonal fish)
    for fy in (24, 29, 34):
        c.hspan(10, 16, fy, blu[3])
        c.hspan(9, 17, fy + 1, stl[6])
        c.set(11, fy, nav[1]); c.set(13, fy, nav[1]); c.set(15, fy, nav[1])  # mackerel stripes
        c.set(9, fy, blu[4])   # forked tail
        c.set(16, fy + 1, wht[6]); c.set(17, fy, ink[0])  # head & eye

    # Zone 2 (x=20..29, y=24..38): Plump Pink-Red Sea Bream (도미, 2 whole tai on shiso leaf)
    c.fill_span_area(21, 25, 28, 37, fol[4])  # green shiso garnish border
    for fy in (25, 32):
        c.fill_span_area(22, fy, 27, fy + 3, pnk[4])
        c.hspan(23, fy, 26, red[3])     # dorsal ridge
        c.hspan(23, fy + 2, 26, pnk[5]) # plump belly sheen
        c.vspan(21, fy, fy + 3, red[3]) # tail fin
        c.set(27, fy + 1, ink[0])       # eye
        c.set(26, fy + 1, wht[6])

    # Zone 3 (x=31..40, y=24..38): Vibrant Coral-Orange Salmon Fillets (연어 토막, 4 marbled steaks)
    for row_y in (24, 32):
        for col_x in (32, 36):
            c.fill_span_area(col_x, row_y, col_x + 3, row_y + 5, aka[5])
            c.hspan(col_x, col_x + 3, row_y, org[4])
            # Crisp white fat marbling stripes & dark silver skin edge
            c.line(col_x, row_y + 2, col_x + 2, row_y + 1, wht[6])
            c.line(col_x + 1, row_y + 4, col_x + 3, row_y + 3, wht[6])
            c.hspan(col_x, col_x + 3, row_y + 5, stl[2])

    # Zone 4 (x=42..52, y=24..38): Whole Red Snow Crab (대게, round carapace + splayed legs & claws!)
    # Carapace body
    c.fill_span_area(45, 28, 49, 32, red[3])
    c.hspan(46, 48, 29, org[4])
    c.set(46, 27, ink[0]); c.set(48, 27, ink[0])  # eyes
    # Splayed jointed crab legs & front claws
    c.line(45, 28, 43, 25, red[4]); c.set(43, 24, org[5])  # left claw
    c.line(49, 28, 51, 25, red[4]); c.set(51, 24, org[5])  # right claw
    for ly_off in (0, 2, 4):
        c.line(44, 29 + ly_off, 42, 31 + ly_off, org[4])
        c.line(50, 29 + ly_off, 52, 31 + ly_off, red[3])
        c.set(42, 31 + ly_off, wht[6])

    # Zone 5 (x=54..61, y=24..38): Clams & Scallops on Kelp (조개)
    c.fill_span_area(55, 25, 60, 37, fol[3])
    clam_spots = [
        (55, 25, cha[6]), (58, 26, crm[6]), (56, 29, stn[4]),
        (59, 30, cha[7]), (55, 33, crm[5]), (58, 34, cha[6]), (56, 36, wht[6]),
    ]
    for cx_s, cy_s, ccol in clam_spots:
        c.fill_span_area(cx_s, cy_s, cx_s + 1, cy_s + 1, ccol)
        c.set(cx_s, cy_s, wht[6])

    # Zone 6 (x=63..72, y=24..38): Curled Boiled Octopus Tentacles (문어, crimson coils + white suckers)
    c.fill_span_area(65, 25, 69, 28, brk[2])  # octopus head/mantle
    c.hspan(66, 68, 25, red[3])
    # Curled tentacles with white suction-cup pixels
    tentacles = [
        [(64, 29), (63, 31), (64, 33), (66, 34)],
        [(67, 29), (67, 32), (66, 35), (65, 37)],
        [(69, 29), (71, 31), (70, 34), (68, 36)],
    ]
    for pts in tentacles:
        for i in range(len(pts) - 1):
            c.line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], brk[3])
        for tx_p, ty_p in pts[1:]:
            c.set(tx_p, ty_p, wht[6])  # white suction cups!

    # Tiny yellow/red market price picks along front ice border (y=38..39)
    for px_tag in (13, 24, 35, 47, 57, 66):
        c.fill_span_area(px_tag, 38, px_tag + 2, 39, org[5])
        c.set(px_tag + 1, 38, red[3])

    # 5) Sleek Curved Glass Canopy Cover (곡면 유리 덮개, y=16..22) arching cleanly over upper ice rim
    c.hspan(10, 69, 16, stl[5])  # top spine rail of curved glass sneeze-guard
    c.hspan(8, 71, 17, gls[5])
    c.hspan(7, 72, 22, gls[6])   # front glass lip of curved sneeze-guard
    # Curved silver glass support ribs
    for rx_rib in (10, 28, 51, 69):
        c.vspan(rx_rib, 17, 22, stl[4])
    # Delicate single-pixel specular glass sheen streaks across canopy
    for gx in (15, 34, 56):
        c.line(gx, 21, gx + 3, 18, wht[6])
        c.line(gx + 3, 21, gx + 6, 18, gls[6])

    return c


BUILDERS = {
    "mc-in-r13-jumbo-hosp-mri": build_hosp_mri,
    "mc-in-r13-jumbo-konbini-hot-food-island": build_konbini_hot_food_island,
    "mc-in-r13-jumbo-lecture-tiered-desk": build_lecture_tiered_desk,
    "mc-in-r13-jumbo-officetel-studio-bed-desk": build_officetel_studio_bed_desk,
    "mc-in-r13-jumbo-arcade-dance-stage": build_arcade_dance_stage,
    "mc-in-r13-jumbo-dept-perfume-rotunda": build_dept_perfume_rotunda,
    "mc-in-r13-jumbo-council-oval-table": build_council_oval_table,
    "mc-in-r13-jumbo-hosp-nurse-command": build_hosp_nurse_command,
    "mc-in-r13-jumbo-izakaya-u-bar": build_izakaya_u_bar,
    "mc-in-r13-jumbo-mart-seafood-island": build_mart_seafood_island,
}


def main() -> None:
    spec = json.loads(BATCH_JSON.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item in spec["items"]:
        iid = item["id"]
        exp_w = item["w"] * 16
        exp_h = item["h"] * 16
        canvas = BUILDERS[iid]()
        assert (canvas.w, canvas.h) == (exp_w, exp_h), (
            f"Size mismatch for {iid}: got {(canvas.w, canvas.h)}, expected {(exp_w, exp_h)}"
        )
        out_path = OUT_DIR / f"{iid}.png"
        canvas.save(out_path)
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
