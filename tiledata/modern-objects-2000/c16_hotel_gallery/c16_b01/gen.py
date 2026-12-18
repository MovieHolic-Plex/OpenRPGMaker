#!/usr/bin/env python3
"""Modern Objects 2000 — Batch c16_b01 (5성급 호텔 로비·프론트·컨시어지 10종).

Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json:
- 0 palette violations (pv=0)
- Binary alpha {0, 255} (av=0)
- 0 pure-black #000000 pixels
- Strict Form-Class A / B / C 3/4 orthographic physical depth
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
R: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_rgba(c) for c in cols] for name, cols in RAW_PAL["ramps"].items()
}
ALLOWED_RGB = {c[:3] for ramp in R.values() for c in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never be in allowed palette"


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def set_under(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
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

    def rect_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set_under(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        c: tuple[int, int, int, int],
        under: bool = False,
    ) -> None:
        ix0 = int(math.floor(cx - rx - 1))
        ix1 = int(math.ceil(cx + rx + 1))
        iy0 = int(math.floor(cy - ry - 1))
        iy1 = int(math.ceil(cy + ry + 1))
        for y in range(iy0, iy1 + 1):
            for x in range(ix0, ix1 + 1):
                dx = (x - cx) / max(0.001, rx)
                dy = (y - cy) / max(0.001, ry)
                if dx * dx + dy * dy <= 1.0:
                    if under:
                        self.set_under(x, y, c)
                    else:
                        self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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


def paint_ivory_marble(cv: Canvas, x0: int, y0: int, x1: int, y1: int, sunlit_top: bool = True) -> None:
    """Paint Calacatta ivory-white veined luxury marble inside [x0..x1, y0..y1]."""
    wh = R["white"]
    cr = R["cream"]
    st = R["stone"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Subtle top-left to bottom-right sheen
            grad = ((x - x0) / max(1, x1 - x0)) * 0.65 + ((y - y0) / max(1, y1 - y0)) * 0.35
            if sunlit_top and grad < 0.28:
                base = wh[6]
            elif grad < 0.62:
                base = wh[5] if (x + y) % 3 != 0 else cr[5]
            else:
                base = wh[4] if (x * 3 + y) % 4 != 0 else cr[4]
            # Diagonal Calacatta gold & soft grey marble veins
            v1 = (x + y * 2) % 13
            v2 = (x * 2 - y * 3) % 17
            if v1 == 0 and (x + y) % 2 == 0:
                base = cr[3]
            elif v1 == 1 and y % 2 == 1:
                base = wh[3]
            elif v2 == 0 and (x % 3 != 0):
                base = st[5]
            cv.set(x, y, base)


# ---------------------------------------------------------------------------
# 1. mo2k-c16-hotel-front-desk (5x2 = 80x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_hotel_front_desk() -> Image.Image:
    cv = Canvas(80, 32)
    wh, cr, st = R["white"], R["cream"], R["stone"]
    wd, dw, cd = R["wood"], R["darkwood"], R["cedar"]
    yl, sw = R["yellow"], R["straw"]
    kr, gl, tl, pv, ap = R["kuro"], R["glass"], R["teal"], R["pavement"], R["asphalt"]

    # Grounded bottom-right contact shadow
    cv.rect(4, 30, 78, 31, pv[0])
    cv.rect(76, 17, 78, 30, pv[0])
    cv.set(3, 30, pv[1])
    cv.set(78, 31, pv[1])

    # Stepped dark stone & brass kickplate plinth (y=28..30)
    cv.rect(3, 28, 76, 29, ap[0])
    cv.hline(4, 75, 28, yl[2])
    cv.hline(4, 38, 28, yl[3])
    cv.hline(4, 75, 29, ap[1])

    # Main Class A front counter body (x=3..76, y=16..27) — strictly vertical left/right walls!
    cv.rect(3, 16, 76, 27, dw[1])
    cv.vline(3, 15, 28, dw[0])
    cv.vline(76, 15, 28, dw[0])

    # Fluted warm walnut paneling in left bay (x=6..25) and right bay (x=54..73)
    for bx0, bx1 in ((6, 25), (54, 73)):
        for x in range(bx0, bx1 + 1):
            phase = (x - bx0) % 3
            for y in range(17, 27):
                if y == 17:
                    # Warm architectural LED cove wash under counter lip
                    c = cd[5] if phase == 0 else (wd[5] if phase == 1 else dw[2])
                elif phase == 0:
                    c = wd[5] if x < 45 else wd[4]
                elif phase == 1:
                    c = wd[3] if y < 24 else wd[2]
                else:
                    c = dw[1] if y > 18 else dw[0]
                cv.set(x, y, c)
        # Brass inner frame top/bottom strips
        cv.hline(bx0, bx1, 16, dw[0])
        cv.hline(bx0, bx1, 27, yl[1])

    # Center recessed veined dark-stone & walnut crest bay (x=28..51, y=17..27)
    cv.box(28, 17, 51, 27, dw[2], yl[2])
    cv.hline(29, 50, 17, yl[4])
    cv.vline(28, 17, 26, yl[3])
    cv.rect(29, 18, 50, 26, dw[1])
    # Subtle inlaid marble center backing
    for y in range(19, 26):
        for x in range(31, 49):
            cv.set(x, y, ap[1] if (x + y) % 4 != 0 else ap[2])
    # 5-Star golden hotel emblem medallion + 5 gleaming stars
    cv.rect(37, 19, 42, 22, yl[3])
    cv.hline(38, 41, 19, yl[5])
    cv.set(39, 18, yl[5])
    cv.set(40, 18, yl[4])
    cv.set(38, 20, dw[1])
    cv.set(41, 20, dw[1])
    cv.hline(38, 41, 21, yl[4])
    for sx in (33, 36, 39, 43, 46):
        cv.set(sx, 24, yl[5] if sx <= 39 else yl[4])

    # Vertical brushed-brass architectural pilasters (x=4..5, 26..27, 52..53, 74..75)
    for px0 in (4, 26, 52, 74):
        cv.vline(px0, 16, 27, yl[4] if px0 < 60 else yl[3])
        cv.vline(px0 + 1, 16, 27, yl[2] if px0 < 60 else yl[1])
        cv.set(px0, 17, yl[5])

    # Under-counter eave shadow (y=15..16)
    cv.hline(3, 76, 16, dw[0])

    # Class A Grand Veined Ivory Marble Countertop (x=2..77, y=6..15 -> 10px deep 3/4 top + edge!)
    cv.rect(2, 6, 77, 15, st[1])
    paint_ivory_marble(cv, 3, 7, 76, 13, sunlit_top=True)
    # Top/back brass inlay gallery trim
    cv.hline(3, 76, 6, yl[3])
    cv.hline(4, 42, 6, yl[4])
    cv.vline(2, 6, 15, st[1])
    cv.vline(77, 6, 15, st[0])
    # 1px crisp ivory marble front bullnose (y=14) + 1px brushed-brass front molding (y=15)
    cv.hline(3, 76, 14, wh[6])
    cv.hline(52, 76, 14, cr[5])
    cv.hline(3, 76, 15, yl[4])
    cv.hline(56, 76, 15, yl[3])

    # Dual Receptionist POS Stations on top (left x=11..26, right x=53..68)
    for sx in (12, 55):
        # Dark leather guest check-in blotter mat on marble counter (y=10..12)
        cv.rect(sx - 1, 10, sx + 9, 12, dw[2])
        cv.hline(sx, sx + 8, 10, dw[3])
        # Crisp white registration folio sheet + brass pen
        cv.rect(sx + 1, 10, sx + 5, 11, wh[6])
        cv.set(sx + 2, 11, st[3])
        cv.set(sx + 4, 11, st[3])
        cv.set(sx + 7, 10, yl[4])
        cv.set(sx + 7, 11, yl[3])

        # POS terminal monitor (rear/angled 3/4 view rising y=2..9)
        cv.rect(sx, 2, sx + 8, 7, kr[1])
        cv.hline(sx, sx + 8, 2, kr[3])  # 1px slim top bezel
        cv.vline(sx, 2, 7, kr[2])
        cv.vline(sx + 8, 2, 7, kr[0])
        cv.rect(sx + 1, 3, sx + 7, 6, kr[2])
        # Subtle brass hotel logo bar & green status LED on rear of POS
        cv.hline(sx + 2, sx + 5, 4, yl[4])
        cv.set(sx + 6, 4, tl[4])
        # Brass monitor stand neck & base
        cv.rect(sx + 3, 8, sx + 5, 9, yl[3])
        cv.set(sx + 3, 8, yl[4])

        # RFID keycard encoder box beside monitor
        ex = sx + 11 if sx < 40 else sx - 5
        cv.rect(ex, 8, ex + 3, 11, kr[1])
        cv.hline(ex, ex + 3, 8, kr[3])
        cv.set(ex + 1, 9, tl[5])  # glowing cyan/teal ready light
        cv.set(ex + 2, 9, yl[4])  # gold keycard on encoder

    # Center counter accents: Luxury brass table lamp (x=35..40) + white orchid vase (x=42..45) + gold bell (x=30..32)
    # Gold bell
    cv.hline(30, 32, 11, dw[1])
    cv.hline(30, 32, 10, yl[4])
    cv.set(31, 9, yl[5])
    # Brass banker/dome lamp
    cv.hline(36, 39, 11, dw[1])
    cv.rect(36, 9, 39, 10, yl[2])
    cv.hline(36, 39, 9, yl[4])
    cv.vline(37, 6, 8, yl[4])
    cv.vline(38, 6, 8, yl[1])
    cv.rect(35, 2, 40, 5, yl[4])
    cv.hline(36, 39, 1, yl[5])
    cv.hline(35, 40, 5, yl[1])
    cv.set(36, 2, cr[6])
    cv.hline(36, 37, 6, cr[5])  # warm downward glow
    # Petite crystal vase + white orchid blossoms
    cv.rect(43, 8, 45, 11, gl[4])
    cv.set(43, 9, gl[6])
    cv.set(45, 10, gl[2])
    cv.vline(44, 4, 7, R["foliage"][3])
    cv.set(43, 3, wh[6])
    cv.set(44, 2, wh[6])
    cv.set(45, 3, cr[5])
    cv.set(44, 3, yl[4])
    cv.set(46, 5, wh[6])
    cv.set(45, 5, wh[5])

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c16-concierge-podium (2x2 = 32x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_concierge_podium() -> Image.Image:
    cv = Canvas(32, 32)
    wd, dw, cd = R["wood"], R["darkwood"], R["cedar"]
    yl, cr, wh, st = R["yellow"], R["cream"], R["white"], R["stone"]
    mp, rd, bl, tl, pv = R["maple"], R["red"], R["blue"], R["teal"], R["pavement"]

    # Bottom-right contact shadow
    cv.rect(6, 29, 29, 31, pv[0])
    cv.rect(27, 16, 29, 29, pv[0])

    # Stepped walnut & brushed-brass plinth base (x=4..27, y=28..29)
    cv.rect(4, 28, 27, 29, dw[0])
    cv.hline(5, 26, 28, yl[3])
    cv.hline(5, 16, 28, yl[4])
    cv.hline(5, 26, 29, dw[2])

    # Front walnut podium cabinet (x=5..26, y=15..27)
    cv.rect(5, 15, 26, 27, dw[1])
    cv.vline(5, 14, 28, dw[0])
    cv.vline(26, 14, 28, dw[0])

    # Fluted walnut left & right corner pilasters (x=6..7, x=24..25)
    for y in range(16, 28):
        cv.set(6, y, wd[5] if y < 23 else wd[4])
        cv.set(7, y, wd[2])
        cv.set(24, y, wd[3])
        cv.set(25, y, dw[2])

    # Recessed center walnut panel framed in brass (x=8..23, y=16..27)
    cv.box(8, 16, 23, 27, dw[2], yl[2])
    cv.hline(8, 22, 16, yl[4])
    cv.vline(8, 16, 26, yl[3])
    cv.rect(9, 17, 22, 26, dw[1])

    # Golden Crossed-Keys Concierge Emblem ("Les Clefs d'Or") at x=12..19, y=18..25
    # Key 1: top-left bow (12..13,18..19) -> bottom-right bit (18..19,24..25)
    cv.rect(12, 18, 13, 19, yl[5])
    cv.line(14, 20, 18, 24, yl[4])
    cv.set(17, 25, yl[3])
    cv.set(19, 24, yl[4])
    # Key 2: top-right bow (18..19,18..19) -> bottom-left bit (12..13,24..25)
    cv.rect(18, 18, 19, 19, yl[4])
    cv.line(17, 20, 13, 24, yl[5])
    cv.set(12, 24, yl[4])
    cv.set(14, 25, yl[3])

    # Eave shadow under podium lip (y=15)
    cv.hline(5, 26, 15, dw[0])

    # Class A Podium Top (x=4..27, y=5..14 -> 8px deep 3/4 desktop + 2px front molding!)
    cv.rect(4, 5, 27, 14, dw[1])
    cv.rect(5, 6, 26, 12, wd[4])
    for y in range(6, 13):
        for x in range(5, 27):
            if x + y < 22:
                cv.set(x, y, wd[5] if (x + y) % 3 != 0 else cd[4])
            else:
                cv.set(x, y, wd[3] if (x + y) % 2 == 0 else wd[4])

    # 3-sided polished brass gallery rail around top back & sides
    cv.hline(4, 27, 4, yl[4])
    cv.hline(4, 16, 4, yl[5])
    cv.hline(5, 26, 5, yl[2])
    cv.vline(4, 4, 12, yl[4])
    cv.vline(27, 4, 12, yl[2])

    # Front counter molding (y=13 bright brass + walnut edge, y=14 lower lip)
    cv.hline(4, 27, 13, yl[5])
    cv.hline(19, 27, 13, yl[4])
    cv.hline(4, 27, 14, yl[2])
    cv.set(4, 13, yl[3])
    cv.set(27, 14, dw[0])

    # Burgundy leather desk blotter + open guest ledger book (x=6..17, y=6..12)
    cv.rect(6, 7, 17, 12, mp[0])
    # Left & right ivory ledger pages
    cv.rect(7, 7, 11, 11, cr[6])
    cv.rect(12, 7, 16, 11, cr[5])
    cv.vline(11, 7, 11, cr[3])  # book spine crease
    for ly in (8, 10):
        cv.hline(8, 10, ly, st[3])
        cv.hline(13, 15, ly, st[3])
    # Red silk bookmark ribbon draping over front edge
    cv.vline(12, 11, 13, rd[3])
    # Gold fountain pen beside ledger
    cv.vline(17, 8, 11, yl[4])
    cv.set(17, 7, yl[5])

    # Gleaming gold service bell (x=19..21, y=9..12)
    cv.hline(19, 21, 12, dw[1])
    cv.hline(19, 21, 11, yl[3])
    cv.hline(19, 21, 10, yl[5])
    cv.set(20, 9, cr[6])

    # Upright brass city-map & keycard brochure holder (x=22..26, y=2..9)
    cv.box(22, 5, 26, 9, yl[2], yl[1])
    cv.hline(22, 26, 7, yl[4])
    # Folded city guide maps sticking up
    cv.rect(23, 2, 24, 6, bl[4])
    cv.set(23, 2, wh[6])
    cv.rect(25, 3, 25, 6, tl[4])
    cv.set(25, 3, cr[5])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c16-bellboy-cart (2x3 = 32x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_bellboy_cart() -> Image.Image:
    cv = Canvas(32, 48)
    yl, sw, cr, wh = R["yellow"], R["straw"], R["cream"], R["white"]
    mp, rd = R["maple"], R["red"]
    sl, cw, kr = R["steel"], R["coolwhite"], R["kuro"]
    wd, dw, cd = R["wood"], R["darkwood"], R["cedar"]
    ap, pv = R["asphalt"], R["pavement"]

    # Floor contact shadow (y=43..47)
    cv.rect(6, 44, 28, 46, pv[0])
    cv.hline(8, 27, 47, pv[0])
    cv.hline(7, 26, 43, pv[1])

    # Rear depth-offset caster wheels (higher & darker: y=40..43)
    for wx in (8, 21):
        cv.rect(wx, 40, wx + 2, 42, ap[0])
        cv.set(wx + 1, 41, ap[2])

    # Front swivel caster wheels (lower & brighter: y=40..45)
    for wx in (5, 24):
        cv.hline(wx, wx + 2, 40, yl[3])  # brass swivel fork
        cv.set(wx, 41, yl[4])
        cv.rect(wx, 42, wx + 2, 45, ap[0])
        cv.rect(wx + 1, 42, wx + 2, 44, ap[2])
        cv.set(wx + 1, 43, sl[4])  # wheel axle rivet

    # Rear birdcage brass frame uprights & arch (darker brass for 3/4 depth separation!)
    for y in range(11, 35):
        cv.set(8, y, yl[2])
        cv.set(9, y, sw[1])
        cv.set(22, y, sw[1])
        cv.set(23, y, yl[1])
    # Rear dome arch ribs curving from (8,11) and (23,11) to crown (15..16, 4)
    cv.line(8, 11, 11, 6, yl[2])
    cv.line(11, 6, 15, 4, yl[2])
    cv.line(23, 11, 20, 6, yl[1])
    cv.line(20, 6, 16, 4, sw[1])

    # Overhead brass garment hanger crossbar (x=7..24, y=11..12) + two coat hooks
    cv.hline(7, 24, 11, yl[4])
    cv.hline(7, 24, 12, yl[2])
    for hx in (12, 19):
        cv.set(hx, 13, yl[3])
        cv.set(hx, 14, yl[4])

    # Lower 3/4 Burgundy Carpeted Platform Deck (x=4..27, y=33..40 -> 5px deep carpet + 2px brass/bumper rim!)
    cv.rect(4, 33, 27, 40, ap[0])
    for y in range(33, 38):
        for x in range(5, 27):
            c = mp[3] if (x + y) % 3 != 0 else mp[2]
            if y == 33:
                c = mp[4] if x < 18 else mp[3]
            elif y == 37:
                c = rd[2]
            cv.set(x, y, c)
    # Wrap-around gleaming brass deck trim (y=38..39) + dark rubber bumper skirt (y=40)
    cv.hline(4, 27, 38, yl[5])
    cv.hline(18, 27, 38, yl[4])
    cv.hline(4, 27, 39, yl[3])
    cv.hline(5, 26, 40, ap[1])
    cv.set(4, 38, yl[3])
    cv.set(27, 38, yl[2])

    # --- Suitcase 1 (Left, x=7..15, y=19..36): Tall ribbed silver-aluminum luxury trunk ---
    # Telescoping handle grip at top
    cv.hline(10, 13, 17, kr[2])
    cv.vline(10, 17, 19, sl[4])
    cv.vline(13, 17, 19, sl[3])
    # 3/4 top plane of trunk (y=19..22, 4px deep!)
    cv.box(7, 19, 15, 36, sl[4], sl[1])
    cv.rect(8, 20, 14, 21, cw[5])
    cv.hline(8, 14, 22, cw[4])  # front top bevel
    cv.hline(8, 14, 23, sl[2])
    # Vertical aluminum Rimowa-style ribs on front face (y=24..35)
    for y in range(24, 36):
        cv.set(8, y, cw[4])
        cv.set(9, y, sl[4])
        cv.set(10, y, sl[5])
        cv.set(11, y, sl[3])
        cv.set(12, y, sl[5])
        cv.set(13, y, sl[3])
        cv.set(14, y, sl[2])
    # Brass/chrome corner clasps & crimson VIP luggage tag
    cv.set(8, 20, cw[5])
    cv.set(8, 35, cw[5])
    cv.set(14, 35, sl[4])
    cv.rect(13, 24, 14, 26, rd[3])
    cv.set(13, 24, yl[4])

    # --- Suitcase 2 (Right, x=16..25, y=24..37): Cognac leather suitcase with twin straps ---
    # Leather handle on top
    cv.hline(19, 22, 22, dw[2])
    cv.set(19, 23, wd[3])
    cv.set(22, 23, wd[2])
    # 3/4 suitcase body (top plane y=24..27, front y=28..37)
    cv.box(16, 24, 25, 37, wd[4], dw[1])
    cv.rect(17, 25, 24, 26, cd[4])
    cv.hline(17, 24, 27, cd[5])  # 1px sunlit front edge
    cv.hline(17, 24, 28, dw[2])  # 1px lid seam shadow
    for y in range(29, 37):
        for x in range(17, 25):
            cv.set(x, y, wd[4] if x < 21 else wd[3])
    # Twin cream/tan leather buckle straps (x=18, x=23) + gold buckles
    for sx in (18, 23):
        cv.vline(sx, 25, 36, cr[4] if sx == 18 else cr[3])
        cv.set(sx, 27, cr[5])
        cv.set(sx, 31, yl[5])  # brass buckle
    # Brass corner protectors
    for cx, cy in ((16, 24), (25, 24), (16, 37), (25, 37)):
        cv.set(cx, cy, yl[3])

    # Foreground Birdcage Polished-Brass Tubular Frame (drawn OVER suitcases on outer edges for true 3/4 enclosure!)
    # Left & Right front cylindrical brass upright poles (3px shaded tubes: x=4..6 and x=25..27, y=13..38)
    for y in range(13, 38):
        # Left tube
        cv.set(4, y, yl[2])
        cv.set(5, y, yl[5] if y < 28 else yl[4])
        cv.set(6, y, yl[1])
        # Right tube
        cv.set(25, y, yl[4] if y < 28 else yl[3])
        cv.set(26, y, yl[3] if y < 28 else yl[2])
        cv.set(27, y, yl[0])

    # Front sculpted brass arch dome curving smoothly from (4..6, 13) & (25..27, 13) up to finial (14..17, 1..4)
    left_arch = [(5, 12), (5, 11), (5, 10), (6, 9), (6, 8), (7, 7), (8, 6), (9, 5), (10, 5), (11, 4), (12, 4), (14, 4)]
    right_arch = [(26, 12), (26, 11), (26, 10), (25, 9), (25, 8), (24, 7), (23, 6), (22, 5), (21, 5), (20, 4), (19, 4), (17, 4)]
    for ax, ay in left_arch:
        cv.set(ax - 1, ay, yl[2])
        cv.set(ax, ay, yl[5])
        cv.set(ax + 1, ay + 1, yl[1])
    for ax, ay in right_arch:
        cv.set(ax - 1, ay + 1, yl[3])
        cv.set(ax, ay, yl[4])
        cv.set(ax + 1, ay, yl[0])
    # Bridge under finial
    cv.hline(13, 18, 4, yl[4])
    cv.hline(13, 18, 5, yl[2])
    # Top turned-brass finial crown knob (x=14..17, y=1..4)
    cv.rect(14, 1, 17, 3, yl[3])
    cv.set(14, 1, cr[6])
    cv.set(15, 1, yl[5])
    cv.set(14, 2, yl[5])
    cv.set(17, 2, yl[1])
    cv.hline(15, 16, 0, yl[4])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c16-lobby-flower-urn (2x3 = 32x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_lobby_flower_urn() -> Image.Image:
    cv = Canvas(32, 48)
    wh, cr, st, kn = R["white"], R["cream"], R["stone"], R["kinari"]
    yl, fl, gr, md = R["yellow"], R["foliage"], R["green"], R["midori"]
    pk, rd, mp, pv = R["pink"], R["red"], R["maple"], R["pavement"]

    # Grounded contact shadow
    cv.rect(8, 45, 27, 47, pv[0])
    cv.rect(24, 38, 26, 45, pv[0])
    cv.set(7, 46, pv[1])

    # --- Lower Stepped Veined-Marble Pedestal Plinth (x=7..24, y=33..45) ---
    # Stepped base foot (y=43..45)
    cv.box(7, 43, 24, 45, wh[4], st[1])
    cv.hline(8, 23, 43, wh[6])
    cv.hline(16, 23, 44, wh[3])
    # Pedestal square shaft (x=9..22, y=36..42)
    cv.box(9, 36, 22, 42, wh[4], st[1])
    paint_ivory_marble(cv, 10, 37, 21, 41, sunlit_top=False)
    # Recessed brass-trimmed inset plaque on pedestal front
    cv.box(11, 37, 20, 41, wh[3], yl[2])
    cv.hline(11, 19, 37, yl[4])
    cv.rect(12, 38, 19, 40, wh[5])
    cv.hline(14, 17, 39, yl[3])
    # Pedestal 3/4 top ledge (x=8..23, y=33..35, 3px visible ledge!)
    cv.box(8, 33, 23, 35, wh[5], st[1])
    cv.hline(9, 22, 33, wh[6])
    cv.hline(9, 22, 34, cr[5])
    cv.hline(9, 22, 35, yl[3])

    # --- Classical Medici Gadrooned Marble & Brass Urn (x=6..25, y=20..32) ---
    # Turned marble stem & brass collar (y=30..32)
    cv.rect(12, 30, 19, 32, wh[3])
    cv.vline(12, 30, 32, st[1])
    cv.vline(19, 30, 32, st[0])
    cv.vline(13, 30, 32, wh[6])
    cv.hline(11, 20, 31, yl[3])
    cv.set(12, 31, yl[5])

    # Rounded sculpted urn bowl (y=22..29)
    bowl_spans = [
        (22, 7, 24),
        (23, 7, 24),
        (24, 7, 24),
        (25, 8, 23),
        (26, 8, 23),
        (27, 9, 22),
        (28, 10, 21),
        (29, 11, 20),
    ]
    for y, x0, x1 in bowl_spans:
        cv.set(x0, y, st[1])
        cv.set(x1, y, st[0])
        for x in range(x0 + 1, x1):
            t = (x - x0) / max(1, x1 - x0)
            if y >= 26 and (x % 2 == 0):
                # Gadrooned classical fluting ribs on lower bowl
                c = wh[6] if t < 0.35 else (cr[4] if t < 0.7 else wh[2])
            else:
                c = wh[6] if t < 0.25 else (wh[5] if t < 0.55 else (wh[3] if t < 0.8 else wh[2]))
            cv.set(x, y, c)
    # Gilt-brass scrolled side handles (x=5..6 and x=25..26, y=22..26)
    for y in (22, 23, 24, 25):
        cv.set(5, y, yl[4] if y < 24 else yl[3])
        cv.set(6, y, yl[2])
        cv.set(25, y, yl[2])
        cv.set(26, y, yl[3] if y < 24 else yl[1])
    cv.set(5, 22, yl[5])
    cv.set(6, 26, yl[4])
    cv.set(25, 26, yl[2])

    # Elliptical 3/4 urn brass lip rim (x=6..25, y=20..22)
    cv.hline(7, 24, 20, yl[4])
    cv.hline(6, 25, 21, yl[5])
    cv.hline(17, 25, 21, yl[3])
    cv.hline(7, 24, 22, yl[2])

    # --- Monumental Overflowing Floral Arrangement (x=2..29, y=1..27) ---
    # Multi-lobed botanical greenery clusters (NO smooth oval gradient!)
    leaf_clusters = [
        (16, 13, 10, 7, fl[1]),
        (10, 15, 7, 5, fl[1]),
        (22, 15, 7, 5, fl[0]),
        (13, 9, 6, 5, fl[2]),
        (19, 10, 6, 5, fl[1]),
        (7, 17, 5, 4, fl[2]),
        (24, 17, 5, 4, fl[1]),
        (15, 6, 4, 4, fl[2]),
    ]
    for cx, cy, rx, ry, col in leaf_clusters:
        cv.ellipse(cx, cy, rx, ry, col)

    # Sunlit eucalyptus & ruscus leaf tufts
    tufts = [
        (5, 16), (6, 13), (8, 10), (11, 6), (14, 4), (17, 4), (20, 7), (23, 10),
        (26, 14), (27, 17), (10, 18), (15, 19), (21, 19), (13, 13), (18, 14),
    ]
    for tx, ty in tufts:
        c_hi = fl[4] if tx < 18 else fl[3]
        c_lo = md[4] if tx < 16 else fl[2]
        cv.set(tx, ty, c_hi)
        cv.set(tx + 1, ty, c_lo)
        cv.set(tx, ty + 1, fl[2])

    # Trailing ivy vines draping over the urn lip (left, front-left, front-right, right)
    vines = [
        [(5, 19), (4, 21), (3, 23), (4, 25)],
        [(10, 20), (10, 22), (11, 24), (10, 26), (11, 27)],
        [(20, 20), (21, 22), (20, 24), (21, 26)],
        [(26, 19), (27, 21), (28, 23), (27, 25)],
    ]
    for vpath in vines:
        for i, (vx, vy) in enumerate(vpath):
            cv.set(vx, vy, fl[4] if vx < 16 and i % 2 == 0 else fl[3])
            cv.set(vx + 1, vy, fl[1])

    # Tall white larkspur / delphinium spires at crown (y=1..7)
    spires = [
        [(15, 1), (15, 2), (14, 3), (16, 3), (15, 4)],
        [(12, 3), (11, 4), (12, 5)],
        [(19, 2), (19, 3), (20, 4), (18, 5)],
    ]
    for sp in spires:
        for idx, (sx, sy) in enumerate(sp):
            cv.set(sx, sy, wh[6] if idx < 2 else cr[5])

    # Helper for sculpted 4x4 white Casablanca lilies with golden stamens
    def draw_lily(lx: int, ly: int) -> None:
        cv.set(lx, ly - 1, wh[6])
        cv.set(lx - 1, ly, wh[6])
        cv.set(lx + 1, ly, wh[5])
        cv.set(lx, ly + 1, cr[5])
        cv.set(lx - 1, ly - 1, wh[5])
        cv.set(lx + 1, ly + 1, wh[3])
        cv.set(lx, ly, yl[4])  # golden pollen center

    # Helper for plump 3x3 layered garden roses
    def draw_rose(rx: int, ry: int, hi, mid, lo, core) -> None:
        cv.rect(rx - 1, ry - 1, rx + 1, ry + 1, mid)
        cv.set(rx - 1, ry - 1, hi)
        cv.set(rx, ry - 1, hi)
        cv.set(rx - 1, ry, hi)
        cv.set(rx, ry, core)
        cv.set(rx + 1, ry + 1, lo)
        cv.set(rx, ry + 1, lo)

    # Place blush-pink roses, deep crimson accent roses, and star white lilies
    draw_rose(9, 12, pk[5], pk[3], pk[1], pk[2])
    draw_rose(21, 12, pk[4], pk[3], pk[1], pk[2])
    draw_rose(15, 16, pk[5], pk[4], pk[2], pk[2])
    draw_rose(7, 17, kn[5], kn[3], kn[1], pk[3])
    draw_rose(23, 17, pk[4], pk[2], pk[1], pk[1])

    draw_rose(12, 14, rd[4], rd[2], mp[1], mp[2])
    draw_rose(19, 15, rd[3], mp[3], mp[1], mp[0])
    draw_rose(16, 9, rd[4], rd[2], mp[1], rd[1])

    draw_lily(13, 9)
    draw_lily(18, 11)
    draw_lily(10, 16)
    draw_lily(16, 13)
    draw_lily(22, 15)

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c16-lobby-velvet-sofa (4x2 = 64x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_lobby_velvet_sofa() -> Image.Image:
    cv = Canvas(64, 32)
    tl, gr, md = R["teal"], R["green"], R["midori"]
    yl, cr, wh = R["yellow"], R["cream"], R["white"]
    pv = R["pavement"]

    # Grounded floor contact shadow (y=28..31)
    cv.rect(5, 29, 60, 31, pv[0])
    cv.hline(7, 59, 28, pv[1])
    cv.rect(59, 23, 61, 30, pv[0])

    # Depth-offset darker rear brass legs (y=27..28)
    for rx in (9, 53):
        cv.rect(rx, 27, rx + 1, 28, yl[1])

    # Front tapered brushed-brass legs (y=27..30)
    for lx in (6, 22, 40, 56):
        cv.set(lx, 27, yl[5])
        cv.set(lx + 1, 27, yl[3])
        cv.set(lx, 28, yl[4])
        cv.set(lx + 1, 28, yl[2])
        cv.set(lx, 29, yl[4])
        cv.set(lx + 1, 29, yl[1])
        if lx in (6, 56):
            cv.set(lx, 30, yl[3])

    # Continuous gleaming brushed-brass base plinth frame (x=4..59, y=26)
    cv.hline(4, 59, 26, yl[3])
    cv.hline(5, 34, 26, yl[4])
    cv.hline(8, 20, 26, yl[5])
    cv.set(4, 26, yl[2])
    cv.set(59, 26, yl[1])

    # --- Class A Rounded Plush Emerald-Teal Velvet Backrest Top Roll (x=4..59, y=3..9 -> 7px deep 3/4 top!) ---
    for y in range(3, 10):
        x0 = 6 if y == 3 else (4 if y == 4 else 3)
        x1 = 57 if y == 3 else (59 if y == 4 else 60)
        for x in range(x0, x1 + 1):
            if y == 3 or x in (x0, x1):
                c = tl[0]
            elif y == 4:
                c = tl[4] if x < 42 else tl[3]
            elif y in (5, 6):
                c = tl[5] if (x < 28 and y == 5) else (tl[4] if x < 48 else tl[3])
            elif y == 7:
                c = tl[3] if x < 50 else tl[2]
            elif y == 8:
                c = tl[2]
            else:
                c = tl[1]
            cv.set(x, y, c)

    # Diamond-tufted inner vertical backrest face (x=9..54, y=9..15)
    for y in range(9, 16):
        for x in range(9, 55):
            d1 = (x + y) % 6
            d2 = (x - y) % 6
            if d1 == 0 and d2 == 0:
                c = tl[0]  # deep button tuft dimple
            elif d1 == 0 or d2 == 0:
                c = gr[0]  # quilted diamond crease
            elif y <= 11:
                c = tl[3] if (x % 6 in (2, 3)) else tl[2]
            else:
                c = tl[2] if y < 14 else tl[1]
            cv.set(x, y, c)
    # Tiny velvet highlight pips directly above button tufts
    for y in range(10, 15):
        for x in range(10, 54):
            if (x + y) % 6 == 0 and (x - y) % 6 == 0:
                cv.set(x, y - 1, tl[4])

    # --- Class A Deep 3/4 Plush 3-Cushion Seat Deck (x=9..54, y=15..25) ---
    # Seat top plane: y=15..21 (7px deep!), front piping y=21, front cushion & rail apron y=22..25
    cushions = [(9, 23), (24, 39), (40, 54)]
    for cx0, cx1 in cushions:
        for y in range(15, 26):
            for x in range(cx0, cx1 + 1):
                is_seam = x in (cx0, cx1)
                if y == 15:
                    c = tl[0] if is_seam else tl[1]
                elif 16 <= y <= 20:
                    if is_seam:
                        c = tl[1] if y < 19 else tl[0]
                    elif y in (16, 17) and cx0 + 2 <= x <= cx1 - 2:
                        c = tl[4] if x < 44 else tl[3]
                    else:
                        c = tl[3] if y < 20 else tl[2]
                elif y == 21:
                    # 1px crisp front seat piping edge
                    c = tl[1] if is_seam else (tl[5] if x < 38 else tl[4])
                elif y in (22, 23):
                    # Front vertical cushion thickness
                    c = tl[0] if is_seam else (tl[2] if y == 22 else tl[1])
                elif y == 24:
                    c = tl[0]
                else:
                    c = md[0]
                cv.set(x, y, c)

    # --- Left & Right Shelter Rolled Velvet Armrests (x=2..8 and x=55..61, y=7..25) ---
    # Left armrest (x=2..8)
    for y in range(7, 26):
        for x in range(2, 9):
            if x == 2 or x == 8 or y == 7 or y == 25:
                c = tl[0]
            elif y < 19:
                # 3/4 cylindrical armrest top roll running front-to-back
                c = tl[5] if x in (3, 4) else (tl[4] if x == 5 else (tl[3] if x == 6 else tl[2]))
            elif y == 19:
                c = yl[4]  # gold piping ring around front scroll
            else:
                # Front scroll face of left arm
                c = tl[2] if x in (4, 5) and y < 23 else tl[1]
            cv.set(x, y, c)
    cv.set(5, 21, yl[4])  # brass button at scroll center

    # Right armrest (x=55..61)
    for y in range(7, 26):
        for x in range(55, 62):
            if x == 55 or x == 61 or y == 7 or y == 25:
                c = tl[0]
            elif y < 19:
                c = tl[4] if x in (56, 57) else (tl[3] if x in (58, 59) else tl[2])
            elif y == 19:
                c = yl[3]
            else:
                c = tl[2] if x in (57, 58) and y < 23 else tl[1]
            cv.set(x, y, c)
    cv.set(58, 21, yl[3])

    # --- Pair of Plump Cream-Silk & Gold-Piped Throw Pillows (left x=9..16, right x=47..54, y=10..17) ---
    for px0, px1 in ((9, 16), (47, 54)):
        # Soft cast shadow on sofa seat
        cv.hline(px0 + 1, px1 + 1, 18, tl[0])
        for y in range(10, 18):
            for x in range(px0, px1 + 1):
                on_edge = x in (px0, px1) or y in (10, 17)
                if on_edge:
                    if (x == px0 and y == 10) or (x == px1 and y == 10):
                        c = yl[4]  # gold corner tassel
                    else:
                        c = yl[3] if y == 10 or x == px0 else cr[2]
                else:
                    c = cr[6] if (x - px0 + y - 10) < 5 else (cr[5] if y < 15 else cr[4])
                cv.set(x, y, c)

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c16-keycard-kiosk (2x3 = 32x48, Form-Class B)
# ---------------------------------------------------------------------------
def gen_keycard_kiosk() -> Image.Image:
    cv = Canvas(32, 48)
    ch, fg, kr = R["cha"], R["flagstone"], R["kuro"]
    yl, gl, nv, tl, gr = R["yellow"], R["glass"], R["navy"], R["teal"], R["green"]
    wh, cw, cr, pv, ap = R["white"], R["coolwhite"], R["cream"], R["pavement"], R["asphalt"]

    # Grounded floor contact shadow
    cv.rect(5, 45, 29, 47, pv[0])
    cv.rect(27, 30, 29, 45, pv[0])
    cv.set(4, 46, pv[1])

    # Heavy beveled dark-steel & brushed-brass baseplate (x=3..28, y=43..45)
    cv.box(3, 43, 28, 45, ap[2], ap[0])
    cv.hline(4, 27, 43, yl[3])
    cv.hline(4, 16, 43, yl[4])
    cv.hline(4, 27, 44, ap[3])

    # --- Lower Matte-Bronze Architectural Pedestal Body (x=5..26, y=29..42) ---
    cv.box(5, 29, 26, 42, ch[2], ch[0])
    for y in range(31, 42):
        for x in range(6, 26):
            t = (x - 6) / 19.0
            c = ch[3] if t < 0.35 else (fg[2] if t < 0.7 else ch[1])
            cv.set(x, y, c)
    # Brushed brass vertical side accent strips
    cv.vline(6, 31, 42, yl[3])
    cv.vline(25, 31, 42, yl[2])
    # 1px brass front lip (y=29) + 1px under-console shadow (y=30)
    cv.hline(4, 27, 29, yl[4])
    cv.hline(17, 27, 29, yl[3])
    cv.hline(5, 26, 30, ch[0])

    # Thermal receipt slot (x=9..15, y=33..35) with crisp white receipt paper tip
    cv.rect(9, 33, 15, 34, kr[0])
    cv.rect(10, 34, 14, 36, wh[6])
    cv.hline(11, 13, 35, cw[3])
    # Lower maintenance cabinet seam & keyhole
    cv.box(8, 37, 23, 41, ch[1], ch[0])
    cv.rect(9, 38, 22, 40, ch[2])
    cv.set(21, 39, yl[3])

    # --- Class B Protruding Service Console Ledge (x=4..27, y=23..28 -> 6px deep 3/4 top!) ---
    cv.box(4, 23, 27, 28, ch[3], ch[0])
    for y in range(24, 28):
        for x in range(5, 27):
            cv.set(x, y, ch[4] if x < 16 and y < 26 else ch[3])
    cv.hline(5, 26, 28, yl[4])

    # Left: Illuminated Passport / QR Optical Scanner Glass Bed (x=6..13, y=24..27)
    cv.box(6, 24, 13, 27, gl[4], kr[1])
    cv.rect(7, 25, 12, 26, tl[5])
    cv.hline(8, 11, 25, gl[6])  # bright scan beam

    # Center: NFC Contactless Tap Pad (x=15..18, y=25..27)
    cv.rect(15, 25, 18, 27, kr[1])
    cv.set(16, 26, yl[4])
    cv.set(17, 26, yl[3])

    # Right: RFID Keycard Dispenser Slot with gleaming gold VIP keycard emerging (x=20..25, y=24..28)
    cv.rect(20, 25, 25, 26, kr[0])
    cv.set(25, 24, gr[4])  # green dispenser ready LED
    # Gold keycard sticking half out of slot!
    cv.rect(21, 26, 24, 28, yl[5])
    cv.hline(21, 24, 28, cr[6])
    cv.set(22, 27, yl[3])

    # --- Class B Upper Slim Tempered-Glass Touch-Screen Monolith (x=6..25, y=2..23) ---
    # Slim 2px top brushed-brass bezel (y=2..3) — proportional slim flat-panel thickness!
    cv.rect(6, 2, 25, 23, kr[0])
    cv.hline(7, 24, 2, yl[4])
    cv.hline(7, 17, 2, yl[5])
    cv.hline(7, 24, 3, ch[3])
    # Brushed-brass vertical side trim
    cv.vline(6, 3, 22, yl[4])
    cv.vline(25, 3, 22, yl[2])
    # Dark glass inner bezel (x=7..24, y=4..22)
    cv.rect(7, 4, 24, 22, kr[1])
    cv.set(15, 4, cw[4])  # tiny camera lens

    # Glowing Sapphire-Navy Hotel Check-In Touch Screen (x=8..23, y=5..21)
    cv.rect(8, 5, 23, 21, nv[1])
    cv.rect(8, 5, 23, 8, nv[0])
    # Golden hotel crown emblem & header rule
    cv.set(14, 6, yl[4])
    cv.set(15, 5, yl[5])
    cv.set(16, 6, yl[5])
    cv.set(17, 5, yl[4])
    cv.hline(10, 21, 7, yl[4])

    # Diagonal glass specular sheen
    cv.line(9, 10, 14, 5, nv[2])
    cv.line(9, 13, 17, 5, nv[2])

    # Screen UI: Golden room-key illustration (x=9..14, y=10..14) + room info lines (x=16..22)
    cv.box(9, 10, 14, 14, yl[4], yl[2])
    cv.rect(10, 11, 13, 13, yl[5])
    cv.set(10, 12, kr[1])  # chip icon
    cv.hline(16, 22, 10, cw[5])
    cv.hline(16, 21, 12, gl[5])
    cv.hline(16, 20, 14, gl[4])

    # Glowing emerald-gold "CHECK-IN" touch button (x=10..21, y=17..19)
    cv.rect(10, 17, 21, 19, tl[3])
    cv.hline(10, 21, 17, tl[5])
    cv.hline(12, 19, 18, wh[6])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c16-revolving-door (4x3 = 64x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_revolving_door() -> Image.Image:
    cv = Canvas(64, 48)
    yl, sw, ch = R["yellow"], R["straw"], R["cha"]
    gl, nv, kr = R["glass"], R["navy"], R["kuro"]
    mp, rd, cr, wh = R["maple"], R["red"], R["cream"], R["white"]
    pv, ap = R["pavement"], R["asphalt"]

    # Elliptical drum contact shadow (y=38..47)
    cv.ellipse(32.5, 41.0, 26.5, 5.8, pv[0])
    cv.rect(16, 44, 48, 47, pv[0])

    # --- Red Hotel Welcome Carpet Runner through portal & extending forward (x=17..46, y=35..46) ---
    cv.rect(17, 35, 46, 46, mp[1])
    cv.rect(18, 35, 45, 45, mp[3])
    for y in range(36, 45):
        for x in range(20, 44):
            cv.set(x, y, rd[2] if (x + y) % 3 != 0 else mp[3])
    # Woven gold border along left, right, and front runner edge
    cv.vline(19, 36, 44, yl[4])
    cv.vline(44, 36, 44, yl[3])
    cv.hline(19, 44, 44, yl[4])
    cv.hline(18, 45, 46, mp[0])

    # --- Rear Cylindrical Drum Interior Glass & Rear Mullions (x=7..56, y=14..39) ---
    for y in range(14, 39):
        for x in range(7, 57):
            # Inside cylindrical footprint
            dx = (x - 31.5) / 25.0
            if abs(dx) <= 1.0:
                # Top & bottom follow cylinder curve
                y_bot = int(round(36.0 + 4.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
                if y <= y_bot:
                    c = gl[1] if abs(dx) > 0.55 else gl[2]
                    if (x + y) % 11 == 0 and y < 32:
                        c = gl[3]
                    cv.set(x, y, c)

    # Rear curved brass threshold sill along back wall of drum
    for x in range(8, 56):
        dx = (x - 31.5) / 25.0
        yb = int(round(35.0 - 2.5 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        cv.set(x, yb, yl[1])
    # Rear vertical brass drum mullions
    for rx in (15, 24, 39, 48):
        cv.vline(rx, 14, 35, sw[1])

    # --- 4 Revolving Door Wings around Central Brass Rotor Shaft (x=31..32) ---
    # Rear-left wing (x=21..30, y=15..37) & Rear-right wing (x=33..42, y=15..37) - shaded deeper
    cv.box(21, 15, 30, 36, gl[2], yl[1])
    cv.hline(22, 29, 26, yl[2])
    cv.box(33, 15, 42, 36, gl[1], sw[1])
    cv.hline(34, 41, 26, yl[1])

    # Front-left wing (angled forward: x=19..30, y=15..41)
    for y in range(16, 41):
        for x in range(20, 30):
            c = gl[4] if (x + y) % 9 in (0, 1) else gl[3]
            if x + y in (39, 40, 48):
                c = gl[5]  # crisp diagonal glass reflection
            cv.set(x, y, c)
    # Brass wing frame + push bar + dark rubber bottom sweep
    cv.hline(19, 30, 15, yl[4])
    cv.hline(19, 30, 39, yl[3])
    cv.hline(19, 30, 40, yl[2])
    cv.hline(19, 30, 41, ap[0])
    cv.vline(19, 15, 41, yl[5])
    cv.vline(20, 15, 40, yl[3])
    cv.hline(20, 29, 28, yl[5])  # gleaming horizontal brass push-bar
    cv.hline(20, 29, 29, yl[3])

    # Front-right wing (angled forward: x=33..44, y=15..41)
    for y in range(16, 41):
        for x in range(34, 44):
            c = gl[3] if (x + y) % 9 not in (0, 1) else gl[4]
            if x + y in (55, 56, 63):
                c = gl[5]
            cv.set(x, y, c)
    cv.hline(33, 44, 15, yl[3])
    cv.hline(33, 44, 39, yl[3])
    cv.hline(33, 44, 40, yl[2])
    cv.hline(33, 44, 41, ap[0])
    cv.vline(43, 15, 40, yl[3])
    cv.vline(44, 15, 41, yl[4])
    cv.hline(34, 43, 28, yl[4])  # horizontal brass push-bar
    cv.hline(34, 43, 29, yl[2])

    # Central vertical polished-brass rotor column (x=31..32, y=14..42)
    for y in range(14, 43):
        cv.set(31, y, yl[5] if y < 32 else yl[4])
        cv.set(32, y, yl[2] if y < 32 else yl[1])
    cv.rect(30, 41, 33, 42, yl[3])

    # --- Curved Left & Right Outer Cylindrical Glass Drum Enclosure Walls ---
    # Left curved drum wall (x=6..18) & Right curved drum wall (x=45..57)
    for side, (sx0, sx1) in (("L", (6, 16)), ("R", (47, 57))):
        for x in range(sx0, sx1 + 1):
            dx = (x - 31.5) / 25.5
            y_bot = int(round(36.5 + 7.0 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            y_top = 12 if abs(dx) > 0.82 else 14
            for y in range(y_top, y_bot + 1):
                if x in (6, 57):
                    c = yl[3] if side == "L" else yl[1]
                elif x in (7, 56):
                    c = yl[4] if side == "L" else yl[2]
                elif y >= y_bot - 2:
                    # Curved brushed-brass lower kickplate following 3/4 cylinder!
                    c = yl[4] if (side == "L" and y == y_bot - 2) else (yl[3] if side == "L" else yl[2])
                    if y == y_bot:
                        c = yl[1]
                else:
                    # Curved outer glass specular highlight stripe
                    if x in (9, 10) or x in (53, 54):
                        c = gl[6] if y < 28 else gl[5]
                    elif side == "L":
                        c = gl[4] if y < 30 else gl[3]
                    else:
                        c = gl[3] if y < 30 else gl[2]
                cv.set(x, y, c)

    # Sturdy front entrance portal brass jamb columns (x=16..18 and x=45..47, y=14..44)
    for y in range(14, 45):
        cv.set(16, y, yl[3])
        cv.set(17, y, yl[5])
        cv.set(18, y, yl[1])

        cv.set(45, y, yl[2])
        cv.set(46, y, yl[4])
        cv.set(47, y, yl[1])
    cv.rect(16, 43, 18, 44, yl[2])
    cv.rect(45, 43, 47, 44, yl[2])

    # --- Domed Circular Brass & Glass Canopy Roof (x=6..57, y=2..15 -> 9px 3/4 elliptical roof + curved fascia!) ---
    # 1) 3/4 Elliptical skylight dome roof top (center=(31.5, 6.5), rx=25.5, ry=4.8)
    for y in range(1, 13):
        for x in range(6, 58):
            dx = (x - 31.5) / 25.5
            dy = (y - 6.5) / 4.8
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 >= 0.76:
                    # Brushed-brass outer canopy crown ring
                    c = yl[5] if (dx < 0.2 and dy < 0.2) else (yl[4] if dx < 0.4 else yl[2])
                    if r2 >= 0.91 and dy < 0:
                        c = yl[1]
                else:
                    # Tinted skylight dome glass panels
                    c = gl[5] if (dx < -0.15 and dy < 0.1) else (gl[4] if dx < 0.35 else gl[3])
                    if -0.45 < dx < -0.15 and -0.55 < dy < -0.15:
                        c = gl[6]
                cv.set(x, y, c)

    # Radial brass spider ribs on canopy dome + central brass finial boss
    for tx, ty in ((9, 6), (16, 3), (31, 2), (47, 3), (54, 6), (16, 10), (31, 11), (47, 10)):
        cv.line(31, 6, tx, ty, yl[3] if tx <= 35 else yl[2])
    cv.rect(29, 5, 34, 7, yl[4])
    cv.hline(30, 33, 4, yl[5])
    cv.set(31, 4, cr[6])

    # 2) Curved 4px front brass entablature fascia following front half of ellipse
    for x in range(6, 58):
        dx = (x - 31.5) / 25.5
        if abs(dx) <= 1.0:
            y_rim = int(round(6.5 + 4.6 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            t_shade = (x - 6) / 51.0
            c_top = yl[5] if t_shade < 0.45 else (yl[4] if t_shade < 0.78 else yl[3])
            c_mid = ch[2] if t_shade < 0.6 else ch[1]
            c_bot = yl[4] if t_shade < 0.5 else (yl[3] if t_shade < 0.8 else yl[2])
            cv.set(x, y_rim, c_top)
            cv.set(x, y_rim + 1, c_mid)
            cv.set(x, y_rim + 2, c_mid)
            cv.set(x, y_rim + 3, c_bot)
            cv.set(x, y_rim + 4, ch[0])

    # Central Grand Hotel Navy & Gold Marquee Crest Plaque on front canopy (x=23..40, y=10..14)
    cv.box(23, 10, 40, 14, nv[0], yl[4])
    cv.hline(23, 39, 10, yl[5])
    # 5 gleaming gold stars + crown pip inside plaque
    for sx in (26, 29, 32, 35, 38):
        cv.set(sx, 12, yl[5] if sx <= 32 else yl[4])
    cv.hline(31, 33, 11, cr[6])
    # Warm lobby downlight glow under portal header (y=15, x=20..43)
    for x in range(21, 43, 3):
        cv.set(x, 15, cr[5])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c16-world-clock-wall (4x1 = 64x16, Form-Class B)
# ---------------------------------------------------------------------------
def gen_world_clock_wall() -> Image.Image:
    cv = Canvas(64, 16)
    dw, wd, cd = R["darkwood"], R["wood"], R["cedar"]
    yl, cr, wh = R["yellow"], R["cream"], R["white"]
    nv, kr, pv = R["navy"], R["kuro"], R["pavement"]

    # Crisp 1px wall drop shadow at bottom & right (y=15, x=62)
    cv.hline(3, 62, 15, pv[0])
    cv.vline(62, 2, 15, pv[0])

    # Class B Slim Wall-Mounted Panel: 1px 3/4 top walnut/brass depth ledge (y=1) + brass-framed walnut bar (y=2..14)
    cv.hline(2, 61, 1, cd[4])
    cv.hline(2, 35, 1, yl[4])
    cv.box(2, 2, 61, 14, dw[2], yl[3])
    cv.hline(2, 60, 2, yl[5])
    cv.vline(2, 2, 13, yl[4])
    cv.hline(3, 60, 14, yl[2])
    cv.vline(61, 2, 14, yl[1])

    # Rich horizontal walnut grain inside backplate (x=3..60, y=3..13)
    for y in range(3, 14):
        for x in range(3, 61):
            c = dw[2] if (y % 2 == 0) else dw[1]
            if (x + y * 3) % 7 == 0:
                c = wd[2]
            cv.set(x, y, c)

    # Subtle brass vertical divider pips between the 4 time zones
    for dx in (17, 31, 46):
        cv.vline(dx, 5, 11, yl[2])
        cv.set(dx, 8, yl[4])

    # 4 Synchronized Circular Analog World Clocks (Seoul, Tokyo, London, New York)
    # Centers at cx = 10, 24, 39, 53, cy = 7 (9x9 round dial at y=3..11) + brass nameplate at y=12..13
    clocks = [
        # (cx, hour_dx, hour_dy, min_dx, min_dy)
        (10, -2, -1, 2, -2),   # SEOUL ~ 10:10
        (24, 0, -2, 2, 0),     # TOKYO ~ 12:15
        (39, 2, 0, 0, 2),      # LONDON ~ 03:30
        (53, -2, 1, 0, -2),    # NEW YORK ~ 08:00
    ]

    for cx, hdx, hdy, mdx, mdy in clocks:
        cy = 7
        # Carve circular 9x9 clock face (r <= 4.35 -> true pixelated circle!)
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                dist2 = dx * dx + dy * dy
                px, py = cx + dx, cy + dy
                if dist2 <= 10:
                    # Crisp ivory dial face
                    c = wh[6] if (dx + dy <= 1) else cr[5]
                    if dy == -3 and abs(dx) <= 1:
                        c = cr[4]  # subtle inner bezel shadow at top
                    cv.set(px, py, c)
                elif dist2 <= 19:
                    # Brushed-brass circular bezel ring
                    if dx + dy < -1:
                        c = yl[5]
                    elif dx + dy <= 2:
                        c = yl[4]
                    else:
                        c = yl[2]
                    cv.set(px, py, c)

        # Cardinal 12/3/6/9 micro-ticks
        for tx, ty in ((cx, cy - 3), (cx + 3, cy), (cx, cy + 3), (cx - 3, cy)):
            cv.set(tx, ty, cr[3])

        # Synchronized clock hands + brass center pin
        cv.line(cx, cy, cx + mdx, cy + mdy, nv[0])
        cv.line(cx, cy, cx + hdx, cy + hdy, kr[0])
        cv.set(cx, cy, yl[3])

        # Brushed-brass city nameplate plaque directly below dial (y=12..13, x=cx-3..cx+3)
        cv.rect(cx - 3, 12, cx + 3, 13, yl[4])
        cv.hline(cx - 3, cx + 3, 13, yl[3])
        # Micro-engraved city letters pattern
        for lx in (cx - 2, cx, cx + 2):
            cv.set(lx, 12, yl[1])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c16-stanchion-velvet (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_stanchion_velvet() -> Image.Image:
    cv = Canvas(48, 32)
    yl, sw, cr = R["yellow"], R["straw"], R["cream"]
    mp, rd = R["maple"], R["red"]
    ap, pv = R["asphalt"], R["pavement"]

    post_centers = (10, 37)

    # Disconnected catenary floor shadow beneath the hanging velvet rope (3/4 spatial height cue!)
    for x in range(14, 34):
        t = (x - 23.5) / 11.5
        sy = int(round(29.2 - 1.3 * (t * t)))
        cv.set(x, sy, pv[0])
        if abs(t) < 0.65:
            cv.set(x, sy + 1, pv[1])

    # Weighted Domed 3/4 Elliptical Polished-Brass Bases for both stanchion posts
    for cx in post_centers:
        # Contact shadow shifted bottom-right
        cv.ellipse(cx + 1.2, 27.8, 6.0, 2.6, pv[0])
        # Dark rubber floor rim (11x5 ellipse at cy=27)
        cv.ellipse(cx, 27.0, 5.6, 2.4, ap[0])
        # Domed brass base top (cy=26.2)
        for y in range(24, 29):
            for x in range(cx - 5, cx + 6):
                dx = (x - cx) / 4.85
                dy = (y - 26.2) / 2.15
                if dx * dx + dy * dy <= 1.0:
                    if dx < -0.25 and dy < 0.2:
                        c = yl[5]
                    elif dx < 0.25:
                        c = yl[4] if dy < 0 else yl[3]
                    else:
                        c = yl[2] if dx < 0.65 else yl[1]
                    cv.set(x, y, c)
        cv.set(cx - 2, 25, cr[6])  # bright dome specular glint
        # Molded base collar ring where post meets dome (y=23..25)
        cv.hline(cx - 2, cx + 2, 24, yl[3])
        cv.set(cx - 1, 24, yl[5])
        cv.hline(cx - 1, cx + 1, 25, yl[2])

    # Cylindrical Polished-Brass Stanchion Posts (3px wide: cx-1..cx+1, y=8..23) + Finials
    for cx in post_centers:
        for y in range(8, 24):
            cv.set(cx - 1, y, yl[5] if y < 19 else yl[4])
            cv.set(cx, y, yl[3])
            cv.set(cx + 1, y, yl[1])

        # 4-way rope forging collar ring (y=9..10)
        cv.hline(cx - 2, cx + 2, 9, yl[4])
        cv.set(cx - 2, 9, yl[5])
        cv.set(cx + 2, 9, yl[2])
        cv.hline(cx - 2, cx + 2, 10, yl[2])
        cv.set(cx - 1, 10, yl[4])

        # Turned spherical brass ball/crown finial (5x5 round ball at y=3..7)
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if dx * dx + dy * dy <= 5:
                    px, py = cx + dx, 5 + dy
                    if dx <= 0 and dy <= -1:
                        c = cr[6] if (dx == -1 and dy == -1) else yl[5]
                    elif dx + dy <= 1:
                        c = yl[4]
                    else:
                        c = yl[2] if dx < 2 else yl[1]
                    cv.set(px, py, c)
        cv.set(cx, 2, yl[4])  # tiny top finial pip

    # Draped Deep-Crimson Braided Velvet Barrier Rope (x=12..35, catenary sag from y=10 down to y=20)
    # Polished brass snap-hook end caps at x=12..13 and x=34..35
    cv.rect(12, 10, 13, 11, yl[5])
    cv.set(13, 12, yl[3])
    cv.rect(34, 10, 35, 11, yl[4])
    cv.set(34, 12, yl[2])

    for x in range(13, 35):
        t = (x - 23.5) / 10.8
        yc = 20.2 - 9.0 * (t * t)
        y_top = int(round(yc - 1.2))
        y_mid = int(round(yc))
        y_bot = int(round(yc + 1.2))
        # Diagonal braided plush crimson velvet twist shading
        twist = (x + y_mid) % 3
        c_hi = rd[4] if twist == 0 else (mp[4] if twist == 1 else rd[3])
        c_md = mp[3] if twist != 2 else rd[2]
        c_lo = mp[0] if x > 18 else mp[1]
        cv.set(x, y_top, c_hi)
        cv.set(x, y_mid, c_md)
        cv.set(x, y_bot, c_lo)
        # Extra thickness at central sag belly so rope feels heavy and plush
        if 18 <= x <= 29:
            cv.set(x, y_mid - 1, c_hi)
            cv.set(x, y_mid, rd[2] if twist == 0 else mp[3])
            cv.set(x, y_bot, mp[1])
            cv.set(x, y_bot + 1, mp[0])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c16-umbrella-stand-ht (2x2 = 32x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_umbrella_stand_ht() -> Image.Image:
    cv = Canvas(32, 32)
    sl, cw, kr = R["steel"], R["coolwhite"], R["kuro"]
    wh, cr, st = R["white"], R["cream"], R["stone"]
    yl, nv, gl, mp, wd = R["yellow"], R["navy"], R["glass"], R["maple"], R["wood"]
    pv = R["pavement"]

    # Unified bottom-right contact shadow
    cv.rect(4, 29, 30, 31, pv[0])
    cv.rect(15, 25, 18, 29, pv[0])
    cv.rect(28, 23, 30, 29, pv[0])

    # =======================================================================
    # Left Fixture: Stainless-Steel Hotel Automatic Umbrella Wrapper (x=3..16)
    # =======================================================================
    # Small navy/gold back instruction header card (x=5..14, y=2..5)
    cv.box(5, 2, 14, 5, nv[1], yl[3])
    cv.hline(6, 13, 2, yl[4])
    cv.hline(7, 12, 3, wh[6])
    cv.set(9, 4, gl[5])
    cv.set(10, 4, yl[4])

    # Class A 6px deep 3/4 brushed-stainless top deck (x=3..16, y=5..10)
    cv.box(3, 5, 16, 10, sl[5], sl[1])
    for y in range(6, 10):
        for x in range(4, 16):
            cv.set(x, y, cw[5] if (x + y < 16) else sl[5])

    # U-shaped top insertion chute opening forward into vertical pull slot (x=8..11, y=6..10)
    cv.rect(8, 6, 11, 10, kr[0])
    cv.vline(7, 6, 10, gl[4])  # cyan guide trim left
    cv.vline(12, 6, 10, gl[3])  # cyan guide trim right

    # Front brushed-stainless vertical cabinet (x=3..16, y=11..29)
    cv.box(3, 11, 16, 29, sl[4], sl[0])
    # 1px crisp front top bevel (y=11) — split left/right of U-slot!
    cv.hline(4, 7, 11, cw[5])
    cv.hline(12, 15, 11, sl[6])
    for y in range(12, 28):
        for x in range(4, 16):
            t = (x - 4) / 11.0
            c = sl[5] if t < 0.35 else (sl[4] if t < 0.7 else sl[3])
            if y % 4 == 0 and t < 0.5:
                c = cw[4]
            cv.set(x, y, c)

    # Central vertical pull-out channel (x=8..11, y=11..21) showing stacked blue-tinted sleeves
    cv.rect(8, 11, 11, 21, kr[1])
    cv.rect(9, 12, 10, 20, gl[5])
    cv.vline(9, 12, 19, gl[6])
    cv.hline(8, 11, 21, sl[2])

    # Front navy/gold umbrella & raindrop decal plaque (x=6..13, y=23..26)
    cv.box(6, 23, 13, 26, nv[1], yl[2])
    cv.hline(8, 11, 24, gl[5])  # mini umbrella dome icon
    cv.set(9, 25, wh[6])
    cv.set(10, 25, gl[6])

    # Heavy dark-steel plinth base (y=28..29)
    cv.hline(4, 15, 28, sl[2])
    cv.hline(4, 15, 29, sl[0])

    # =======================================================================
    # Right Fixture: Compact Brass-Ringed Marble Umbrella Stand (x=18..29)
    # =======================================================================
    # Veined white-marble cylindrical stand body (x=18..29, y=11..29)
    cv.box(18, 12, 29, 29, wh[4], st[1])
    for y in range(14, 28):
        for x in range(19, 29):
            t = (x - 19) / 9.0
            if t < 0.28:
                c = wh[6]
            elif t < 0.62:
                c = wh[5] if (x + y) % 3 != 0 else cr[5]
            else:
                c = wh[3] if t < 0.85 else wh[2]
            # Marble diagonal vein
            if (x + y * 2) % 9 == 0:
                c = cr[3] if t < 0.6 else st[4]
            cv.set(x, y, c)
    cv.vline(29, 12, 29, st[0])

    # Lower decorative brushed-brass band (y=26..27) + marble foot (y=28..29)
    cv.hline(18, 29, 26, yl[4])
    cv.hline(19, 23, 26, yl[5])
    cv.hline(18, 29, 27, yl[2])
    cv.hline(19, 28, 28, wh[4])
    cv.hline(18, 29, 29, st[1])

    # Elliptical 4px 3/4 brass-rimmed top mouth (x=18..29, y=10..13)
    cv.hline(19, 28, 10, yl[4])
    cv.hline(18, 29, 11, yl[5])
    cv.rect(19, 11, 28, 12, kr[0])  # dark hollow interior opening
    cv.hline(18, 29, 13, yl[4])
    cv.hline(24, 29, 13, yl[3])
    cv.set(18, 12, yl[4])
    cv.set(29, 12, yl[2])

    # --- 3 Folded Luxury Umbrellas Resting Inside the Stand (y=3..12) ---
    # 1) Classic walnut J-crook handle navy hotel umbrella (x=19..22, y=3..12)
    cv.hline(19, 21, 3, wd[5])
    cv.set(19, 4, wd[4])
    cv.set(21, 4, wd[4])
    cv.vline(21, 5, 6, wd[3])
    cv.rect(20, 7, 22, 12, nv[2])
    cv.vline(20, 7, 12, nv[3])
    cv.hline(20, 22, 10, yl[4])  # gold snap band

    # 2) Burgundy umbrella with gleaming brass pommel knob (x=23..25, y=5..12)
    cv.rect(24, 5, 25, 6, yl[5])
    cv.set(25, 6, yl[3])
    cv.rect(23, 7, 25, 12, mp[3])
    cv.vline(23, 7, 12, mp[4])
    cv.vline(25, 7, 12, mp[1])

    # 3) Cream/champagne compact umbrella leaning right (x=26..28, y=7..12)
    cv.set(27, 6, wd[4])
    cv.set(27, 7, yl[4])
    cv.rect(26, 8, 28, 12, cr[5])
    cv.vline(28, 8, 12, cr[3])

    return cv.im


ITEMS = [
    ("mo2k-c16-hotel-front-desk", "A", 5, 2, gen_hotel_front_desk),
    ("mo2k-c16-concierge-podium", "A", 2, 2, gen_concierge_podium),
    ("mo2k-c16-bellboy-cart", "C", 2, 3, gen_bellboy_cart),
    ("mo2k-c16-lobby-flower-urn", "C", 2, 3, gen_lobby_flower_urn),
    ("mo2k-c16-lobby-velvet-sofa", "A", 4, 2, gen_lobby_velvet_sofa),
    ("mo2k-c16-keycard-kiosk", "B", 2, 3, gen_keycard_kiosk),
    ("mo2k-c16-revolving-door", "C", 4, 3, gen_revolving_door),
    ("mo2k-c16-world-clock-wall", "B", 4, 1, gen_world_clock_wall),
    ("mo2k-c16-stanchion-velvet", "C", 3, 2, gen_stanchion_velvet),
    ("mo2k-c16-umbrella-stand-ht", "A", 2, 2, gen_umbrella_stand_ht),
]


def verify_image(item_id: str, im: Image.Image, exp_w: int, exp_h: int) -> None:
    assert im.size == (exp_w, exp_h), f"{item_id}: expected {(exp_w, exp_h)}, got {im.size}"
    px = im.load()
    for y in range(exp_h):
        for x in range(exp_w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id}: non-binary alpha {a} at {(x, y)}"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id}: pure black #000000 at {(x, y)}"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id}: off-palette {(r, g, b)} at {(x, y)}"


def build_preview_4x(generated: list[tuple[str, str, int, int, Image.Image]]) -> None:
    cols, rows = 5, 2
    cell_w, cell_h = 356, 256
    pad_x, pad_top = 16, 40
    sheet_w = pad_x * 2 + cols * cell_w
    sheet_h = pad_top + rows * cell_h + 14
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)

    draw.text(
        (pad_x, 12),
        "Modern Objects 2000 - c16_b01 (5-Star Hotel Lobby, Front Desk & Concierge) | 4x QA Sheet",
        fill=(232, 236, 244, 255),
    )

    for idx, (item_id, fclass, tw, th, im) in enumerate(generated):
        c = idx % cols
        r = idx // cols
        x0 = pad_x + c * cell_w
        y0 = pad_top + r * cell_h

        short_name = item_id.replace("mo2k-c16-", "")
        draw.text((x0 + 6, y0 + 2), f"{idx + 1}. {short_name}", fill=(238, 242, 250, 255))
        draw.text(
            (x0 + 6, y0 + 16),
            f"Class {fclass} | {tw}x{th} ({im.width}x{im.height}px)",
            fill=(152, 164, 186, 255),
        )

        bx0, by0 = x0 + 6, y0 + 34
        bx1, by1 = x0 + cell_w - 10, y0 + cell_h - 10
        # Subtle 16px checkerboard stage for transparent silhouette inspection
        chk = 16
        for cy in range(by0, by1, chk):
            for cx in range(bx0, bx1, chk):
                even = ((cx - bx0) // chk + (cy - by0) // chk) % 2 == 0
                col = (40, 45, 58, 255) if even else (34, 38, 50, 255)
                draw.rectangle([cx, cy, min(bx1, cx + chk - 1), min(by1, cy + chk - 1)], fill=col)
        draw.rectangle([bx0, by0, bx1, by1], outline=(72, 82, 102, 255), width=1)

        im4 = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = bx0 + ((bx1 - bx0) - im4.width) // 2
        py = by0 + ((by1 - by0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, int, int, Image.Image]] = []
    for item_id, fclass, tw, th, fn in ITEMS:
        im = fn()
        verify_image(item_id, im, tw * 16, th * 16)
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        generated.append((item_id, fclass, tw, th, im))
        print(f"Wrote {out_path.name} ({im.width}x{im.height}) [Class {fclass}]")

    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
