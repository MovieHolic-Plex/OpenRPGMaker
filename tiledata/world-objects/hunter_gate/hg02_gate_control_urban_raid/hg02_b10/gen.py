#!/usr/bin/env python3
"""1-Pass pixel-art generator for HG02 batch hg02_b10.

World: hunter_gate
Slug: hg02_gate_control_urban_raid / Batch: hg02_b10
Title: 헌터 방송국·미디어 중계 현장 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left key light)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. hg-w02-med-van (4x3, 64x48, Class A)
# 위성 생중계 방송 차량
# ---------------------------------------------------------------------------
def make_med_van() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]

    # Solid road contact shadow beneath wheels & chassis (y=42..45)
    c.shadow_under(5, 60, 42, 45, kur[0])

    # --- Van Body (facing left, x=3..59, 3/4 roof y=16..23, side/nose y=24..41) ---
    # 3/4 White Roof Deck (x=11..58, y=16..23)
    c.outline_rect(11, 16, 58, 23, nav[0])
    for y in range(17, 23):
        c.hline(12, 57, y, wht[6] if y <= 18 else (cwh[5] if y <= 21 else cwh[4]))
    # Roof equipment rack rails & AC pod (x=16..55, y=15..22)
    c.hline(16, 55, 16, stl[4])
    c.hline(16, 55, 22, stl[3])
    # Rooftop microwave transmitter mast on front-roof (x=19..23, y=8..18)
    c.outline_rect(19, 13, 24, 18, kur[0])
    c.rect(20, 14, 23, 17, cwh[4])
    c.vline(21, 7, 13, stl[5])
    c.vline(22, 7, 13, kur[2])
    c.rect(20, 5, 23, 7, red[4])  # red live beacon light
    c.px(20, 5, wht[6])

    # Raised Rooftop Parabolic Satellite Dish Assembly (x=31..51, y=2..18)
    # Motorized azimuth turret base on roof
    c.outline_rect(38, 13, 47, 18, kur[0])
    c.rect(39, 14, 46, 17, stl[3])
    c.hline(39, 46, 14, stl[5])
    # Tilted parabolic dish bowl facing up-left toward satellite (cx=43, cy=8)
    c.ellipse(43, 8, 8.2, 5.8, nav[1])
    c.ellipse(43, 8, 7.2, 4.9, cwh[4])
    c.ellipse(42, 7, 5.2, 3.4, wht[6])
    c.ellipse(44, 9, 3.6, 2.2, cwh[3])
    # LNB feedhorn arm reaching up-left from dish center to focal point (x=33, y=5)
    c.line(43, 10, 34, 5, stl[3])
    c.line(43, 6, 34, 5, stl[5])
    c.outline_rect(32, 4, 35, 6, kur[0])
    c.px(33, 5, tel[5])

    # Sloped Front Cab Nose & Hood on Left (x=3..15, y=20..41)
    for y in range(18, 41):
        x_left = 11 - min(8, max(0, (y - 18) * 8 // 10))
        c.hline(x_left, 15, y, cwh[4] if y < 32 else blu[2])
        c.px(x_left, y, nav[0])
    c.hline(3, 12, 41, kur[0])

    # Main Side Body Elevation (x=12..58, y=23..41)
    c.outline_rect(12, 23, 58, 41, nav[0])
    # Upper white body panel (y=24..32)
    c.rect(13, 24, 57, 32, cwh[5])
    c.hline(13, 57, 24, wht[6])
    # Royal-Blue & Cyan Hunter News Broadcast Livery Band (y=33..39)
    c.rect(5, 33, 57, 39, blu[2])
    c.hline(6, 57, 33, tel[4])   # glowing cyan broadcast stripe
    c.hline(6, 57, 34, blu[4])
    c.hline(4, 58, 40, kur[2])   # dark lower rocker skirt

    # Sloped Cab Windshield & Driver Side Window (x=6..22, y=21..30)
    # Front windshield sliver (x=6..11, y=21..29)
    for wy in range(21, 30):
        wx0 = 11 - (wy - 20) // 2
        c.hline(wx0, 11, wy, gls[3])
        c.px(wx0, wy, kur[0])
        if wy in (23, 24):
            c.px(wx0 + 1, wy, gls[6])
    # Driver cab side window (x=13..22, y=24..30)
    c.outline_rect(13, 24, 22, 30, kur[0])
    c.rect(14, 25, 21, 29, gls[2])
    c.line(15, 25, 19, 29, gls[5])
    c.px(16, 25, gls[6])
    c.vline(23, 24, 39, nav[1])  # cab door seam

    # Broadcast Control Bay Tinted Window + Red "LIVE" Badge + Logo (x=26..55, y=25..37)
    c.outline_rect(26, 25, 39, 30, kur[0])
    c.rect(27, 26, 38, 29, gls[1])
    # Glowing interior edit-suite screens visible inside control window
    c.rect(28, 27, 31, 28, tel[4])
    c.rect(33, 27, 36, 28, blu[4])
    c.line(29, 26, 32, 29, gls[5])

    # Crisp red "LIVE" badge & bold "HBC" broadcast emblem on right panel (x=42..55, y=25..31)
    c.outline_rect(42, 25, 55, 30, red[1])
    c.rect(43, 26, 54, 29, red[3])
    for lx in (44, 46, 48, 49, 51, 53):
        c.vline(lx, 27, 28, wht[6])
    # Signal wave motif on blue lower flank
    for wx in (28, 31, 34, 44, 47, 50):
        c.rect(wx, 35, wx + 1, 37, wht[6])

    # Headlight, amber turn indicator & rear taillight
    c.rect(3, 33, 5, 35, wht[6])
    c.px(4, 36, org[4])
    c.rect(57, 31, 58, 35, red[4])
    # Rear cable-reel access hatch
    c.outline_rect(49, 32, 55, 38, nav[0])

    # Front & Rear Wheel Arches + Alloy Rims (cx=15 and cx=46, cy=40)
    for wcx in (15, 46):
        c.ellipse(wcx, 40, 5.2, 4.5, kur[0])
        c.ellipse(wcx, 41, 4.2, 3.8, kur[1])
        c.ellipse(wcx, 41, 2.3, 2.1, stl[4])
        c.px(wcx - 1, 40, stl[6])
        c.px(wcx, 41, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. hg-w02-med-cam (2x3, 32x48, Class A)
# 삼각대 방송용 카메라 리그
# ---------------------------------------------------------------------------
def make_med_cam() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    org = R["orange"]
    wht = R["white"]
    blu = R["blue"]

    # Ground contact shadow beneath tripod feet
    c.shadow_under(5, 27, 43, 45, kur[0])

    # Heavy Twin-Tube Carbon Fluid-Head Broadcast Tripod (y=24..44)
    # Back-right leg
    c.line(16, 25, 24, 41, kur[1])
    c.line(17, 25, 25, 41, stl[2])
    # Front-left leg
    c.line(14, 25, 6, 44, kur[0])
    c.line(15, 25, 7, 44, stl[4])
    c.line(15, 26, 8, 44, kur[2])
    # Front-right leg
    c.line(17, 25, 24, 44, stl[3])
    c.line(18, 25, 25, 44, kur[0])
    # Mid-level spreader star (y=36)
    c.hline(10, 22, 36, kur[2])
    c.hline(11, 21, 35, stl[3])
    # Rubber horseshoe tripod feet
    for fx, fy in ((5, 43), (23, 43), (23, 40)):
        c.rect(fx, fy, fx + 3, fy + 1, kur[1])
        c.px(fx + 1, fy, stl[4])

    # Fluid Head Bowl & Operator Pan-Bar Handle extending down-right (x=13..26, y=20..28)
    c.outline_rect(13, 20, 19, 25, kur[0])
    c.rect(14, 21, 18, 24, kur[3])
    c.px(15, 22, org[4])  # spirit level bubble / drag knob
    c.line(19, 22, 26, 28, kur[1])
    c.line(19, 21, 26, 27, stl[4])
    c.rect(25, 27, 27, 29, kur[0])  # foam grip

    # Professional ENG Broadcast Camera Body (3/4 angled left-front, x=4..25, y=6..20)
    # Top carry handle & directional shotgun mic (x=11..21, y=5..9)
    c.hline(12, 21, 5, kur[0])
    c.hline(12, 21, 6, stl[4])
    c.vline(12, 6, 9, kur[1])
    c.vline(21, 6, 9, kur[1])
    # Red ON-AIR tally lamp on top-front of handle
    c.rect(11, 4, 13, 6, red[4])
    c.px(11, 4, wht[6])
    # Shotgun microphone extending left (x=6..12, y=6..7)
    c.rect(6, 6, 11, 7, kur[2])
    c.hline(6, 9, 6, kur[4])

    # Main Camera Chassis (3/4 top deck y=9..12, side housing y=13..20, x=11..23)
    c.outline_rect(11, 9, 23, 20, kur[0])
    c.rect(12, 10, 22, 12, ibu[4])
    c.hline(12, 22, 10, stl[6])
    c.rect(12, 13, 22, 19, kur[2])
    # Blue broadcast network badge & REC indicator on side
    c.rect(14, 14, 19, 16, blu[3])
    c.px(15, 15, wht[6])
    c.px(20, 14, red[4])
    # Rear V-Mount Lithium Battery Pack on right (x=23..26, y=11..19)
    c.outline_rect(23, 11, 26, 19, kur[0])
    c.rect(24, 12, 25, 18, kur[3])
    c.px(24, 13, tel[5])  # battery charge LED

    # Large Telephoto Box Lens + Rectangular Matte-Box Sun Hood on Left (x=3..11, y=10..19)
    c.outline_rect(8, 11, 11, 18, kur[0])
    c.rect(9, 12, 10, 17, stl[3])
    # Flared 3/4 Matte-Box Hood (x=3..8, y=9..19)
    c.outline_rect(3, 9, 8, 19, kur[0])
    c.hline(4, 7, 10, kur[4])  # matte-box top plane
    # Coated multi-element front glass lens inside matte-box
    c.rect(4, 11, 7, 18, gls[2])
    c.rect(4, 12, 6, 16, gls[4])
    c.px(4, 12, wht[6])
    c.px(5, 13, tel[5])

    # Flip-out Articulated LCD Viewfinder Monitor facing operator (x=16..24, y=15..21)
    c.outline_rect(17, 15, 24, 20, kur[0])
    c.rect(18, 16, 23, 19, gls[5])
    c.hline(18, 22, 16, tel[5])
    c.px(19, 18, blu[3])

    return c


# ---------------------------------------------------------------------------
# 3. hg-w02-med-dsk (4x2, 64x32, Class B)
# 뉴스 속보 스튜디오 앵커석
# ---------------------------------------------------------------------------
def make_med_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    red = R["red"]
    org = R["orange"]

    # Floor contact shadow following curved studio desk footprint
    c.shadow_under(6, 59, 27, 29, kur[0])

    # Curved 3/4 News Anchor Desk Front Elevation (x=4..59, y=14..28)
    for x in range(4, 60):
        # Gentle forward curve in the center (dx from 31.5)
        dx = abs(x - 31.5) / 27.5
        y_drop = int(round((1.0 - dx * dx) * 2.0))
        y_top = 13 + y_drop
        y_bot = 26 + y_drop
        c.px(x, y_bot, nav[0])
        c.px(x, y_bot - 1, stl[4] if dx < 0.85 else stl[2])  # brushed steel plinth kickplate
        for y in range(y_top, y_bot - 1):
            rel_y = y - y_top
            if x in (4, 59):
                col = nav[0]
            elif rel_y == 0:
                col = kur[1]  # shadow under glass countertop lip
            elif rel_y in (1, 2):
                # Glowing cyan-blue studio LED edge strip
                col = tel[5] if dx < 0.55 else gls[5]
            elif rel_y in (6, 7) and 14 <= x <= 49:
                # Breaking-news crimson/orange illuminated ticker bar in center fascia
                if (x // 3) % 3 == 0:
                    col = wht[6]
                else:
                    col = red[4] if rel_y == 6 else red[3]
            else:
                # Curved backlit royal-blue & navy acrylic panels
                col = blu[3] if x < 24 else (blu[2] if x < 44 else nav[2])
            c.px(x, y, col)

    # Vertical chrome ribs dividing front fascia into 3 curved bays
    for rx in (14, 49):
        c.vline(rx, 15, 26, stl[5])
        c.vline(rx + 1, 15, 26, nav[1])

    # Broad 3/4 Curved Frosted-Glass & Gloss-White Studio Tabletop (x=3..60, y=5..15)
    for x in range(3, 61):
        dx = abs(x - 31.5) / 28.5
        y_front = 12 + int(round((1.0 - dx * dx) * 2.0))
        y_back = 5 + int(round(dx * dx * 2.0))
        for y in range(y_back, y_front + 1):
            if y == y_back or x in (3, 60):
                c.px(x, y, nav[1])
            elif y == y_front:
                c.px(x, y, gls[6])  # gleaming beveled glass bullnose edge!
            elif y == y_back + 1:
                c.px(x, y, wht[6])
            else:
                # Glossy white outer wing + translucent cyan glass center inlay
                if 15 <= x <= 48 and y_back + 2 <= y <= y_front - 2:
                    c.px(x, y, gls[5] if (x + y) % 5 != 0 else gls[6])
                else:
                    c.px(x, y, cwh[5] if x < 34 else cwh[4])

    # Anchor Props on 3/4 Desk Surface:
    # 1) Recessed anchor confidence laptop in center (x=28..35, y=4..10)
    c.outline_rect(28, 4, 35, 9, kur[0])
    c.rect(29, 5, 34, 8, kur[2])
    c.hline(29, 34, 5, stl[5])  # laptop lid back shine
    c.rect(28, 9, 35, 11, stl[3])
    # 2) Crisp white news script stacks & blue mug on left & right stations
    c.outline_rect(14, 8, 21, 12, stl[2])
    c.rect(15, 9, 20, 11, wht[6])
    c.hline(16, 19, 10, blu[3])
    c.outline_rect(41, 8, 48, 12, stl[2])
    c.rect(42, 9, 47, 11, wht[6])
    c.hline(43, 46, 10, red[3])
    # Twin gooseneck broadcast microphones
    for mx in (23, 39):
        c.rect(mx, 10, mx + 1, 11, kur[1])
        c.vline(mx, 7, 9, stl[4])
        c.px(mx + 1, 6, kur[0])
    # Studio network coffee mug at right (x=51..53, y=7..10)
    c.rect(51, 7, 53, 10, blu[4])
    c.hline(51, 53, 7, wht[6])
    c.px(54, 8, cwh[4])

    return c


# ---------------------------------------------------------------------------
# 4. hg-w02-med-lgt (2x3, 32x48, Class A)
# 스튜디오 소프트박스 조명
# ---------------------------------------------------------------------------
def make_med_lgt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]

    # Ground contact shadow beneath light stand
    c.shadow_under(6, 26, 43, 45, kur[0])

    # Studio Black Light-Stand Tripod Base (y=33..44)
    c.line(15, 34, 7, 44, kur[0])
    c.line(16, 34, 8, 44, kur[3])
    c.line(16, 34, 24, 44, kur[2])
    c.line(17, 34, 25, 44, kur[0])
    c.line(16, 34, 22, 39, kur[1])
    c.hline(10, 22, 39, stl[2])
    for fx, fy in ((6, 43), (24, 43)):
        c.rect(fx, fy, fx + 2, fy + 1, kur[1])

    # Vertical telescoping stand column with orange tension knobs (x=15..16, y=21..38)
    c.vline(15, 21, 38, stl[4])
    c.vline(16, 21, 38, kur[1])
    for ky in (26, 33):
        c.rect(14, ky, 17, ky + 1, kur[0])
        c.px(17, ky, org[4])

    # 3/4 Rectangular/Octagonal Studio Softbox Hood (x=5..26, y=3..22)
    # Dark outer fabric shroud top & left depth planes (angled slightly forward-right)
    c.outline_rect(5, 3, 25, 21, kur[0])
    # 3/4 Top fabric plane of softbox (y=4..7)
    c.rect(6, 4, 24, 7, kur[3])
    c.hline(6, 24, 4, stl[4])  # taut reflective silver seam piping along top edge!
    # 3/4 Left side shroud depth (x=6..9, y=7..20)
    c.rect(6, 7, 9, 20, kur[2])
    c.vline(9, 7, 20, stl[3])

    # Luminous Warm-White Diffuser Screen Face (x=10..24, y=7..20)
    c.outline_rect(9, 6, 25, 21, kur[1])
    for y in range(7, 21):
        for x in range(10, 25):
            # Radial warm-white studio key-light glow hotspot centered at (17, 13)
            dx = (x - 17.0) / 7.5
            dy = (y - 13.5) / 7.0
            r2 = dx * dx + dy * dy
            if r2 <= 0.22:
                col = wht[6]
            elif r2 <= 0.52:
                col = aka[7] if (x + y) % 2 == 0 else wht[6]
            elif r2 <= 0.85:
                col = cha[7] if (x + y) % 3 == 0 else crm[6]
            else:
                col = cwh[4]
            c.px(x, y, col)
    # Subtle velcro diffuser grid crosshair seams
    c.hline(10, 24, 13, crm[5])
    c.vline(17, 7, 20, crm[5])
    c.rect(16, 12, 18, 14, wht[6])

    # Coiled power lead & ballast brick clipped to lower pole (x=13..18, y=28..32)
    c.outline_rect(13, 28, 18, 32, kur[0])
    c.rect(14, 29, 17, 31, kur[2])
    c.px(15, 30, R["green"][4])

    return c


# ---------------------------------------------------------------------------
# 5. hg-w02-med-bck (4x3, 64x48, Class A)
# 기자회견 인터뷰 백드롭
# ---------------------------------------------------------------------------
def make_med_bck() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    nav = R["navy"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    wht = R["white"]
    stl = R["steel"]
    kur = R["kuro"]
    gls = R["glass"]
    org = R["orange"]
    red = R["red"]

    # Ground contact shadow beneath wide stabilizer feet & backdrop
    c.shadow_under(3, 61, 42, 45, kur[0])

    # Stabilizer Steel Outrigger Base Feet sticking forward & back in 3/4 (y=39..45)
    for fx in (5, 30, 54):
        c.outline_rect(fx, 39, fx + 4, 45, kur[0])
        c.rect(fx + 1, 40, fx + 3, 44, stl[4])
        c.px(fx + 1, 44, org[4])  # safety toe cap

    # Aluminum Truss Frame Backdrop Structure:
    # 3/4 Top Truss Header Bar (x=4..59, y=5..9) + Side Upright Truss Columns (x=4..7, 56..59)
    c.outline_rect(4, 5, 59, 41, kur[0])
    # Top 3/4 horizontal truss plane (y=6..8)
    c.hline(5, 58, 6, stl[6])
    c.hline(5, 58, 7, stl[4])
    c.hline(5, 58, 8, nav[1])
    # Clip-on gooseneck press spotlights along top truss (x=14, 31, 48, y=1..6)
    for lx in (14, 31, 48):
        c.vline(lx + 1, 3, 5, stl[4])
        c.outline_rect(lx, 1, lx + 3, 3, kur[0])
        c.hline(lx + 1, lx + 2, 2, wht[6])

    # Left & Right Vertical Aluminum Frame Uprights
    c.rect(5, 8, 7, 40, stl[4])
    c.vline(5, 8, 40, stl[6])
    c.rect(56, 8, 58, 40, stl[3])
    c.vline(56, 8, 40, stl[5])

    # Taut Step-and-Repeat Press Conference Banner Wall (x=8..55, y=9..39)
    # Royal-navy header banner ("HUNTER ASSOCIATION PRESS BRIEFING", y=9..14)
    c.rect(8, 9, 55, 14, nav[2])
    c.hline(8, 55, 14, org[4])  # crisp gold divider pinstripe
    # Header emblem + crisp pixel title blocks
    c.rect(11, 10, 14, 13, org[4])
    c.rect(12, 11, 13, 12, wht[6])
    for tx in range(17, 52, 3):
        c.rect(tx, 11, tx + 1, 12, wht[6] if tx < 38 else gls[5])

    # Clean Cool-White Step-and-Repeat Grid Field (x=8..55, y=15..38)
    for y in range(15, 39):
        for x in range(8, 56):
            c.px(x, y, wht[6] if (x + y < 58) else cwh[5])
    c.hline(8, 55, 38, cwh[3])

    # Repeating Staggered Guild & Association Logos across 3 rows x 5 columns!
    rows_y = [17, 24, 31]
    for r_idx, ry in enumerate(rows_y):
        offset = 0 if (r_idx % 2 == 0) else 4
        for col_idx in range(5):
            lx = 10 + offset + col_idx * 9
            if lx + 6 > 54:
                continue
            kind = (r_idx + col_idx) % 3
            if kind == 0:
                # Blue Hunter Association Shield Logo (6x4)
                c.rect(lx, ry, lx + 5, ry + 2, blu[3])
                c.hline(lx + 1, lx + 4, ry + 3, blu[2])
                c.hline(lx + 1, lx + 4, ry + 1, gls[6])
            elif kind == 1:
                # Gold/Orange S-Rank Guild Wing Emblem
                c.hline(lx, lx + 5, ry + 1, org[4])
                c.rect(lx + 2, ry, lx + 3, ry + 3, org[3])
                c.px(lx + 2, ry + 1, wht[6])
            else:
                # Navy & Crimson Broadcast Network Mark
                c.rect(lx, ry, lx + 3, ry + 3, nav[3])
                c.rect(lx + 4, ry + 1, lx + 5, ry + 2, red[4])

    # Lower navy footer ribbon along bottom of banner (y=39..40)
    c.rect(8, 39, 55, 40, nav[2])
    c.hline(8, 55, 39, blu[4])

    return c


# ---------------------------------------------------------------------------
# 6. hg-w02-med-mix (3x2, 48x32, Class B)
# 음향·영상 중계 믹서 콘솔
# ---------------------------------------------------------------------------
def make_med_mix() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    grn = R["green"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]

    # Ground contact shadow
    c.shadow_under(5, 44, 28, 30, kur[0])

    # Folding Steel X-Stand / Flight-Case Legs (y=21..29)
    for lx in (7, 38):
        c.rect(lx, 21, lx + 2, 29, kur[1])
        c.vline(lx, 21, 28, stl[4])
    c.line(9, 22, 20, 28, stl[2])
    c.line(38, 22, 27, 28, stl[2])
    c.hline(9, 38, 26, kur[2])

    # Rugged Aluminum-Trimmed ATA Flight-Case Console Base (x=3..44, y=9..21)
    c.outline_rect(3, 9, 44, 21, kur[0])
    # Gleaming aluminum corner extrusions & front case valence (y=17..20)
    c.rect(4, 17, 43, 20, kur[2])
    c.hline(4, 43, 17, stl[5])  # silver extrusion rail
    c.hline(4, 43, 20, stl[3])
    # Ball corners & recessed silver butterfly latches
    for cx_corner in (4, 43):
        c.vline(cx_corner, 10, 20, stl[5])
    for lx in (13, 33):
        c.rect(lx, 18, lx + 2, 19, stl[5])

    # Twin Flip-Up Broadcast Preview Monitors along rear rim (y=2..10, left x=7..22, right x=25..40)
    for mx0, scene in ((7, 0), (25, 1)):
        c.outline_rect(mx0, 2, mx0 + 15, 10, kur[0])
        c.hline(mx0 + 1, mx0 + 14, 3, stl[4])  # top monitor bezel
        if scene == 0:
            # Program feed: blue gate swirl & multi-view split
            c.rect(mx0 + 1, 4, mx0 + 14, 9, gls[2])
            c.ellipse(mx0 + 5, 6, 2.2, 2.0, tel[5])
            c.px(mx0 + 5, 6, wht[6])
            c.vline(mx0 + 9, 4, 9, kur[1])
            c.rect(mx0 + 10, 5, mx0 + 13, 6, blu[4])
            c.rect(mx0 + 10, 8, mx0 + 13, 8, red[4])
        else:
            # Audio/waveform telemetry & camera 2 preview
            c.rect(mx0 + 1, 4, mx0 + 14, 9, kur[1])
            for wx in range(mx0 + 2, mx0 + 14, 2):
                wh = 5 + ((wx * 3) % 4)
                c.vline(wx, wh, 8, grn[4] if wx < mx0 + 10 else org[4])
            c.hline(mx0 + 2, mx0 + 13, 4, tel[4])

    # 3/4 Sloped Mixing & Video Switcher Control Surface (x=5..42, y=10..16)
    c.rect(5, 10, 42, 16, ibu[2])
    # Left section: 8 motorized audio channel faders (x=6..23, y=11..15)
    fader_pos = [12, 13, 12, 14, 13, 11, 13, 12]
    for i, fy in enumerate(fader_pos):
        fx = 7 + i * 2
        c.vline(fx, 11, 15, kur[0])
        c.px(fx, fy, wht[6] if i < 6 else red[4])
    # Center VU LED bargraph meters (x=25..29, y=11..15)
    c.rect(25, 11, 29, 15, kur[0])
    for vx, top_col in ((26, grn[4]), (27, org[4]), (28, red[4])):
        c.vline(vx, 13, 14, grn[4])
        c.px(vx, 12, top_col)
    # Right section: Illuminated video program/preview switcher buttons & T-bar (x=31..41, y=11..15)
    for bx in range(31, 38):
        c.px(bx, 12, red[4] if bx in (32, 35) else wht[5])
        c.px(bx, 14, grn[4] if bx == 33 else tel[4])
    # Metal video transition T-bar handle at x=39..41
    c.vline(40, 11, 15, kur[0])
    c.hline(39, 41, 13, stl[6])

    return c


# ---------------------------------------------------------------------------
# 7. hg-w02-med-cas (3x2, 48x32, Class C)
# 방송 장비 알루미늄 케이스
# ---------------------------------------------------------------------------
def draw_ata_case(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    top_h: int,
    panel_hi: RGBA,
    panel_lo: RGBA,
    tag_col: RGBA,
) -> None:
    """Draw a 3/4 aluminum-extrusion ATA broadcast road case."""
    kur = R["kuro"]
    stl = R["steel"]
    wht = R["white"]

    c.outline_rect(x0, y0, x1, y1, kur[0])
    # 3/4 Top Lid Plane (y0+1 .. y0+top_h)
    c.rect(x0 + 1, y0 + 1, x1 - 1, y0 + top_h, panel_hi)
    # Aluminum perimeter extrusions & bright ball corners
    c.hline(x0 + 1, x1 - 1, y0 + 1, stl[6])
    c.hline(x0 + 1, x1 - 1, y0 + top_h, stl[5])
    # Front Case Elevation (y0+top_h+1 .. y1-1)
    c.rect(x0 + 1, y0 + top_h + 1, x1 - 1, y1 - 1, panel_lo)
    c.hline(x0 + 1, x1 - 1, y0 + top_h + 2, stl[4])  # lid split extrusion rail
    c.hline(x0 + 1, x1 - 1, y1 - 1, stl[3])
    c.vline(x0 + 1, y0 + 1, y1 - 1, stl[5])
    c.vline(x1 - 1, y0 + 1, y1 - 1, stl[3])
    # Bright steel ball corners
    for cx_pt, cy_pt in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y0 + top_h), (x1 - 1, y0 + top_h)):
        c.px(cx_pt, cy_pt, wht[6])
    # Twin recessed butterfly latches
    w_span = x1 - x0
    for lx in (x0 + max(4, w_span // 4), x1 - max(5, w_span // 4) - 1):
        c.rect(lx, y0 + top_h + 1, lx + 2, y0 + top_h + 3, stl[5])
        c.px(lx + 1, y0 + top_h + 2, kur[1])
    # Press stencil label sticker on front right
    c.rect(x0 + w_span // 2 - 2, y1 - 4, x0 + w_span // 2 + 3, y1 - 2, tag_col)
    c.hline(x0 + w_span // 2 - 1, x0 + w_span // 2 + 2, y1 - 3, wht[6])


def make_med_cas() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]

    # Ground contact shadow
    c.shadow_under(4, 45, 27, 29, kur[0])

    # Bottom Large Wide ATA Lens & Tripod Trunk (x=3..43, y=15..28)
    draw_ata_case(c, 3, 15, 43, 28, top_h=5, panel_hi=kur[3], panel_lo=kur[1], tag_col=red[3])

    # Upper Offset Medium Blue Broadcast Mic/Wireless Case stacked on left-center (x=5..32, y=6..17)
    c.shadow_under(6, 34, 17, 18, kur[0])
    draw_ata_case(c, 5, 6, 32, 17, top_h=4, panel_hi=nav[3], panel_lo=nav[1], tag_col=blu[4])

    # Padded Cylindrical Carbon Boom-Pole Tube resting diagonally/horizontally on right-top (x=18..44, y=11..15)
    c.outline_rect(28, 12, 44, 16, kur[0])
    c.hline(29, 43, 13, kur[4])
    c.hline(29, 43, 14, kur[2])
    c.hline(29, 43, 15, kur[1])
    # Orange strap bands securing boom tube
    for sx in (32, 40):
        c.vline(sx, 12, 16, org[4])
    c.vline(43, 13, 15, stl[5])  # metal end cap

    return c


# ---------------------------------------------------------------------------
# 8. hg-w02-med-mon (3x3, 48x48, Class A)
# 다중 생중계 모니터 랙
# ---------------------------------------------------------------------------
def make_med_mon() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tel = R["teal"]
    blu = R["blue"]
    nav = R["navy"]
    red = R["red"]
    org = R["orange"]
    grn = R["green"]
    wht = R["white"]

    # Ground contact shadow beneath rolling caster base
    c.shadow_under(5, 44, 44, 46, kur[0])

    # Heavy Rolling Steel Caster Base Frame (x=4..43, y=40..45)
    c.outline_rect(4, 39, 43, 42, kur[0])
    c.hline(5, 42, 40, stl[5])
    c.hline(5, 42, 41, kur[2])
    # 4 heavy swivel caster wheels
    for wx in (6, 15, 30, 39):
        c.outline_rect(wx, 42, wx + 3, 45, kur[0])
        c.rect(wx + 1, 43, wx + 2, 44, stl[3])

    # Main 19-Inch Rolling Broadcast Rack Cabinet:
    # 3/4 Ventilated Top Cap Plane (x=5..42, y=3..9) + Front Rack Frame (x=5..42, y=10..39)
    c.outline_rect(5, 3, 42, 39, kur[0])
    # 3/4 Top plane with louvered heat vents
    c.rect(6, 4, 41, 8, ibu[4])
    c.hline(6, 41, 4, stl[6])
    for vy in (5, 7):
        c.hline(10, 21, vy, kur[2])
        c.hline(26, 37, vy, kur[2])
    c.hline(6, 41, 9, stl[3])

    # Rack Side Rails with Mounting Screw Dots
    c.rect(6, 10, 41, 38, kur[1])
    for rx in (6, 41):
        c.vline(rx, 10, 38, stl[3])
        for ry in range(12, 38, 4):
            c.px(rx, ry, stl[6])

    # Top Master Timecode & Tally Bar (x=8..39, y=10..13)
    c.outline_rect(8, 10, 39, 13, kur[0])
    c.rect(9, 11, 38, 12, kur[2])
    # Red digital SMPTE timecode readout + tally lights
    for tx in (11, 12, 14, 15, 18, 19, 22, 23):
        c.px(tx, 11, red[4])
    c.rect(31, 11, 33, 12, grn[4])
    c.rect(35, 11, 37, 12, red[5])

    # 2x2 Quad Array of Live-Feed 16:9 Broadcast Monitors (y=14..32)
    # Screen 1 (Top-Left, x=8..23, y=14..22): Blue Gate Swirling Portal Live Feed
    c.outline_rect(8, 14, 23, 22, kur[0])
    c.rect(9, 15, 22, 21, nav[1])
    c.ellipse(15.5, 18, 3.8, 2.5, blu[4])
    c.ellipse(15.5, 18, 2.2, 1.5, tel[5])
    c.px(15, 18, wht[6])
    c.rect(10, 15, 12, 16, red[4])  # LIVE bug

    # Screen 2 (Top-Right, x=24..39, y=14..22): Breaking News Anchor Studio Feed
    c.outline_rect(24, 14, 39, 22, kur[0])
    c.rect(25, 15, 38, 21, blu[2])
    # Anchor silhouette + lower-third white/red news chyron
    c.rect(30, 16, 32, 17, R["aka"][6])
    c.rect(29, 18, 33, 19, nav[0])
    c.hline(25, 38, 20, wht[6])
    c.hline(25, 29, 20, red[4])

    # Screen 3 (Bottom-Left, x=8..23, y=23..31): Mana Density Spectrum & Map Grid
    c.outline_rect(8, 23, 23, 31, kur[0])
    c.rect(9, 24, 22, 30, gls[1])
    c.line(10, 29, 13, 27, tel[4])
    c.line(13, 27, 16, 25, tel[5])
    c.line(16, 25, 19, 28, org[4])
    c.line(19, 28, 21, 25, red[4])
    c.hline(10, 21, 30, gls[3])

    # Screen 4 (Bottom-Right, x=24..39, y=23..31): Drone Aerial Raid Cam Feed
    c.outline_rect(24, 23, 39, 31, kur[0])
    c.rect(25, 24, 38, 30, gls[2])
    c.outline_rect(29, 26, 34, 29, tel[5])  # HUD targeting reticle
    c.px(31, 27, org[5])
    c.px(26, 25, grn[4])

    # Lower 2U Patch-Bay & SDI Router Drawer (x=8..39, y=33..38)
    c.outline_rect(8, 33, 39, 38, kur[0])
    c.rect(9, 34, 38, 37, ibu[2])
    for px_port in range(10, 30, 2):
        c.px(px_port, 35, tel[4] if px_port % 4 == 0 else stl[6])
        c.px(px_port, 36, blu[4] if px_port % 6 == 0 else kur[0])
    c.rect(33, 35, 36, 36, grn[4])

    return c


# ---------------------------------------------------------------------------
# 9. hg-w02-med-rmp (3x2, 48x32, Class B)
# 황흑 방송 케이블 보호 램프
# ---------------------------------------------------------------------------
def make_med_rmp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    org = R["orange"]
    cha = R["cha"]
    blu = R["blue"]
    tel = R["teal"]
    stl = R["steel"]

    # Bundled Broadcast SDI & Power Cables emerging on Left (x=0..6) & Right (x=41..47)
    cable_rows = [
        (13, kur[1], kur[3]),
        (15, blu[2], blu[4]),
        (17, kur[0], stl[3]),
        (19, tel[1], tel[3]),
    ]
    for cy, c_dark, c_hi in cable_rows:
        c.hline(0, 7, cy, c_hi)
        c.hline(0, 7, cy + 1, c_dark)
        c.hline(40, 47, cy, c_hi)
        c.hline(40, 47, cy + 1, c_dark)

    # Ground contact shadow under heavy molded polyurethane ramp
    c.shadow_under(5, 44, 24, 26, kur[0])

    # Two Interlocked Heavy 5-Channel Cable Protector Ramp Modules (x=5..42, y=8..24)
    c.outline_rect(5, 8, 42, 24, kur[0])

    # Upper sloped black rubber approach apron (y=9..12, sunlit top-left slope)
    for y in range(9, 13):
        col = asp[4] if y <= 10 else asp[3]
        c.hline(6, 41, y, col)
        # Molded diamond tread grip studs
        for tx in range(7 + (y % 2), 41, 3):
            c.px(tx, y, asp[5])

    # Bright Amber-Yellow Hinged Top Lid covering cable channels (y=13..19)
    c.hline(6, 41, 13, cha[7])  # crisp sunlit hinge ridge highlight
    for y in range(14, 19):
        for x in range(6, 42):
            # Diagonal hazard chevron accents & center interlock dog-bone seam at x=23..24
            if x in (23, 24):
                col = kur[1] if ((y in (14, 18)) or x == 23) else org[3]
            elif ((x + y) // 4) % 3 == 0 and y in (15, 16, 17):
                col = org[3]
            else:
                col = org[5] if y <= 16 else org[4]
            c.px(x, y, col)
    c.hline(6, 41, 19, org[2])  # front lip of hinged yellow lid

    # Lower sloped black rubber front exit apron (y=20..23, shaded slope)
    for y in range(20, 24):
        col = kur[2] if y <= 21 else kur[1]
        c.hline(6, 41, y, col)
        for tx in range(7 + (y % 2), 41, 3):
            c.px(tx, y, asp[3])
    # Center module interlock seam across aprons
    c.vline(23, 9, 12, kur[1])
    c.vline(24, 20, 23, kur[0])

    return c


# ---------------------------------------------------------------------------
# 10. hg-w02-med-tap (3x2, 48x32, Class D, decal=true)
# 스튜디오 위치 마킹 테이프
# ---------------------------------------------------------------------------
def make_med_tap() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    asp = R["asphalt"]
    lan = R["lane"]
    tel = R["teal"]
    org = R["orange"]
    blu = R["blue"]

    # Walkable low-contrast dark matte TV studio floor patch (soft organic rounded outline)
    for y in range(3, 29):
        for x in range(3, 45):
            dx = (x - 23.5) / 20.5
            dy = (y - 15.5) / 12.5
            if dx * dx + dy * dy > 1.0:
                continue
            grain = ((x // 3) * 7 + (y // 3) * 11) % 5
            c.px(x, y, tar[1] if grain < 3 else (tar[2] if grain == 3 else asp[1]))

    # Subtle studio floor grid crosshair lines
    for gx in range(7, 41):
        if c.get_a(gx, 16) == 255 and gx % 2 == 0:
            c.px(gx, 16, tar[3])

    # 1) Classic Cyan Gaffer-Tape "T-Mark" for Talent 1 Standing Position (center-left, x=11..19, y=10..17)
    c.rect(11, 10, 19, 11, tel[4])
    c.hline(11, 19, 10, tel[5])
    c.rect(14, 12, 16, 17, tel[4])

    # 2) Amber-Orange Gaffer-Tape "L-Corner" Camera Pedestal Spike Marks (right bay, x=27..38, y=8..19)
    # Top-left L
    c.rect(27, 8, 31, 9, org[4])
    c.rect(27, 10, 28, 12, org[4])
    # Top-right L
    c.rect(34, 8, 38, 9, org[4])
    c.rect(37, 10, 38, 12, org[4])
    # Bottom-left L
    c.rect(27, 18, 31, 19, org[4])
    c.rect(27, 15, 28, 17, org[4])
    # Bottom-right L
    c.rect(34, 18, 38, 19, org[4])
    c.rect(37, 15, 38, 17, org[4])
    # Tiny white/silver "CAM 1" center cross inside box
    c.hline(31, 34, 13, lan[5])
    c.vline(32, 12, 15, lan[5])

    # 3) Taped-down SDI Cable running neatly across lower studio floor (y=22..24, x=7..40)
    c.hline(8, 39, 23, asp[0])
    c.hline(8, 39, 22, blu[2])
    # Crosswise silver-gray gaffer tape strips holding cable flat
    for tx in (12, 23, 34):
        c.rect(tx, 21, tx + 2, 25, lan[4])
        c.vline(tx, 21, 25, lan[5])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("hg-w02-med-van", 4, 3, "Class A", make_med_van),
    ("hg-w02-med-cam", 2, 3, "Class A", make_med_cam),
    ("hg-w02-med-dsk", 4, 2, "Class B", make_med_dsk),
    ("hg-w02-med-lgt", 2, 3, "Class A", make_med_lgt),
    ("hg-w02-med-bck", 4, 3, "Class A", make_med_bck),
    ("hg-w02-med-mix", 3, 2, "Class B", make_med_mix),
    ("hg-w02-med-cas", 3, 2, "Class C", make_med_cas),
    ("hg-w02-med-mon", 3, 3, "Class A", make_med_mon),
    ("hg-w02-med-rmp", 3, 2, "Class B", make_med_rmp),
    ("hg-w02-med-tap", 3, 2, "Class D (decal)", make_med_tap),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 286
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "HG02 Gate Control & Urban Raid - Batch hg02_b10 Broadcast News & Media Crew (4x QA + 1x | hunter-gate.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("hg-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(150, 166, 190, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
