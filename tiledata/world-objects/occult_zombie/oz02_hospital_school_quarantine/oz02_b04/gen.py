#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz02_b04.

World: occult_zombie / Wave: oz02_hospital_school_quarantine / Batch: oz02_b04
Title: 지구대·경찰서·군 검문소·무기고 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult urban quarantine RPG top-down
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def ellipse_ring(
        self, cx: float, cy: float, rx_out: float, ry_out: float, rx_in: float, ry_in: float, col: RGBA
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dxo = (x - cx) / max(rx_out, 0.1)
                dyo = (y - cy) / max(ry_out, 0.1)
                dxi = (x - cx) / max(rx_in, 0.1)
                dyi = (y - cy) / max(ry_in, 0.1)
                if dxo * dxo + dyo * dyo <= 1.0 and dxi * dxi + dyi * dyi >= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w02-pol-desk — 64x32px (4x2, Class A)
# 경찰 지구대 민원실·무전기 관제 데스크 — Navy-and-grey Korean police box counter
# with emergency radio, monitor, and baton.
# ---------------------------------------------------------------------------
def make_pol_desk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    nav = R["navy"]
    blu = R["blue"]
    con = R["concrete"]
    cwh = R["coolwhite"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    wht = R["white"]
    red = R["red"]
    grn = R["green"]
    tel = R["teal"]
    mapl = R["maple"]

    # Grounded contact shadow beneath full police counter footprint
    c.rect(4, 28, 59, 30, ink[0])
    c.hline(3, 60, 29, ink[0])
    c.hline(6, 57, 30, kur[0])
    c.px(2, 29, kur[0])
    c.px(61, 29, kur[0])

    # --- Main Counter Chassis (x=3..60, y=9..29) ---
    c.rect(3, 9, 60, 29, nav[0])

    # 3/4 Grey Laminate Countertop Surface (x=4..59, y=10..16)
    c.rect(4, 10, 59, 15, con[4])
    c.hline(4, 59, 10, cwh[5])  # top-left bright overcast edge
    c.vline(4, 10, 15, cwh[5])
    c.vline(59, 10, 15, con[3])
    # Subtle speckled desk laminate grain
    for sx in range(7, 57, 5):
        c.px(sx, 12, con[5])
        c.px(sx + 2, 14, con[3])
    # Countertop overhanging front bullnose bevel at y=16
    c.hline(3, 60, 16, ink[0])
    c.hline(4, 59, 15, cwh[4])
    c.hline(4, 59, 16, con[2])
    c.px(3, 15, ink[0])
    c.px(60, 15, ink[0])

    # --- Front Vertical Korean Police Box Face (x=4..59, y=17..28) ---
    c.rect(4, 17, 59, 27, nav[2])
    c.hline(4, 59, 17, nav[1])  # under-lip cast shadow
    c.vline(4, 18, 26, nav[3])  # left chamfer highlight
    c.vline(59, 17, 27, nav[1])
    # Vertical modular desk panel seams
    c.vline(25, 17, 27, nav[0])
    c.vline(26, 18, 26, nav[3])
    c.vline(44, 17, 27, nav[0])
    c.vline(45, 18, 26, nav[3])

    # Iconic Korean Police Dual Livery Stripe Band (yellow-gold + sky-blue)
    c.hline(4, 59, 21, cha[7])
    c.hline(4, 59, 22, blu[4])
    c.hline(5, 24, 21, cha[7])
    c.px(59, 21, cha[5])
    c.px(59, 22, blu[2])

    # Stainless steel recessed toe-kick plinth at bottom (y=27..28)
    c.hline(4, 59, 27, stl[2])
    c.hline(4, 59, 28, stl[1])
    for rx in (8, 22, 30, 41, 49, 56):
        c.px(rx, 27, stl[4])

    # Korean Police Golden-Silver Chamsoe Eagle Crest on left civil front panel (x=12..17, y=19..25)
    c.rect(12, 20, 17, 24, nav[1])
    c.hline(11, 18, 20, cha[6])  # eagle outspread wings
    c.px(11, 19, cha[7])
    c.px(18, 19, cha[7])
    c.hline(12, 17, 21, cha[7])
    c.rect(13, 21, 16, 23, wht[5])  # silver shield
    c.rect(14, 22, 15, 23, blu[3])  # blue Taeguk/scale core
    c.hline(13, 16, 24, cha[6])     # tail feathers

    # Korean "지구대 / POLICE" crisp sign plaque on center panel (x=31..39, y=18..20)
    c.rect(31, 18, 39, 20, nav[1])
    for lx in (32, 34, 36, 38):
        c.px(lx, 19, wht[6])

    # --- Left Civil Complaint Zone: Acrylic Shield, Forms & Stamp (x=5..24, y=3..15) ---
    # Raised front civil transaction ledge (x=5..24, y=13..15)
    c.rect(5, 13, 24, 15, cwh[5])
    c.hline(5, 24, 15, con[3])
    # Acrylic protective partition screen (x=6..23, y=3..13)
    c.vline(6, 3, 13, stl[2])
    c.vline(7, 4, 13, stl[5])
    c.vline(23, 3, 13, stl[2])
    c.vline(22, 4, 13, stl[4])
    c.hline(6, 23, 3, ink[0])
    c.hline(7, 22, 4, gls[6])  # bright top acrylic edge
    c.rect(8, 5, 21, 12, gls[4])
    # Diagonal glass specular reflection streaks
    c.line(9, 6, 12, 9, gls[6])
    c.line(10, 6, 13, 9, wht[6])
    c.line(17, 5, 20, 8, gls[5])
    # Arched document pass-through cutout at bottom of acrylic shield (x=12..17, y=10..13)
    c.rect(12, 10, 17, 12, con[4])
    c.hline(12, 17, 10, gls[6])
    c.vline(12, 10, 12, gls[5])
    c.vline(17, 10, 12, gls[5])

    # Civil incident report clipboard & red stamp pad sliding under slot (x=10..16, y=11..14)
    c.rect(10, 11, 15, 14, wht[6])
    c.hline(11, 14, 12, con[2])
    c.px(14, 13, red[3])  # official red seal stamp
    c.line(16, 12, 18, 14, blu[2])  # ballpoint pen
    # Small desk call bell / red stamp case (x=20..21, y=12..13)
    c.rect(20, 12, 21, 13, mapl[4])
    c.px(20, 12, red[4])

    # --- Center Dispatch LCD Monitor & Keyboard (x=27..41, y=3..15) ---
    # Heavy monitor stand & neck
    c.rect(32, 12, 36, 14, kur[1])
    c.hline(31, 37, 13, kur[2])
    # Angled 3/4 wide dispatch monitor bezel (x=27..41, y=3..12)
    c.rect(27, 3, 41, 12, ink[0])
    c.hline(28, 40, 4, kur[3])  # 3/4 top bezel plane
    c.rect(28, 5, 40, 11, kur[1])
    # Glowing quarantine CCTV / GIS dispatch map screen (x=29..39, y=5..10)
    c.rect(29, 5, 39, 10, gls[1])
    c.rect(29, 5, 34, 8, gls[2])  # split quadrant feed
    c.hline(29, 39, 8, tel[3])    # GIS grid lines
    c.vline(34, 5, 10, tel[3])
    # Quarantine red alert zone pulsing on dispatch screen
    c.rect(35, 6, 37, 7, red[3])
    c.px(36, 6, red[5])
    c.px(31, 6, tel[5])
    c.px(32, 7, gls[5])
    c.px(39, 11, grn[4])  # monitor power LED
    # Dark tactical keyboard in front of monitor (x=28..39, y=14..15)
    c.rect(28, 14, 39, 15, kur[1])
    for kx in range(29, 39, 2):
        c.px(kx, 14, stl[4])

    # --- Right Police Emergency VHF Radio Base, Whip Antenna & Baton (x=43..58, y=1..15) ---
    # Vertical base-station whip antenna rising from radio rear (x=44, y=1..8)
    c.vline(44, 2, 8, stl[4])
    c.vline(45, 3, 8, ink[0])
    c.px(44, 1, red[4])  # red antenna cap
    c.px(44, 4, stl[6])

    # Rugged Emergency Police Base Transceiver (x=43..52, y=7..14)
    c.rect(43, 7, 52, 14, ink[0])
    # 3/4 top metal casing with heatsink ribs (y=8..10)
    c.rect(44, 8, 51, 10, kur[3])
    c.hline(44, 51, 8, stl[4])
    for hx in (45, 47, 49):
        c.vline(hx, 9, 10, kur[1])
    # Front radio control faceplate (y=11..13)
    c.rect(44, 11, 51, 13, kur[1])
    c.rect(45, 11, 48, 12, grn[2])  # backlit frequency LCD
    c.px(45, 11, grn[5])
    c.px(47, 11, grn[4])
    c.px(49, 11, red[4])            # red TX emergency LED
    c.rect(50, 12, 51, 13, stl[5])  # silver squelch/channel dial

    # Coiled black hand-mic cord & PTT microphone on desk (x=51..54, y=12..15)
    c.px(52, 13, kur[0])
    c.px(53, 14, kur[1])
    c.rect(53, 12, 54, 13, kur[2])
    c.px(53, 12, stl[4])

    # Black Korean Police Baton / Tonfa resting diagonally on right counter (x=54..58, y=10..15)
    c.line(54, 10, 58, 14, ink[0])
    c.line(55, 10, 58, 13, kur[2])
    c.px(54, 10, stl[5])  # metallic pommel cap
    c.px(56, 13, kur[1])  # side tonfa grip
    c.px(55, 13, ink[0])

    # Small amber/red emergency desk strobe lamp at back-right corner (x=56..58, y=7..10)
    c.rect(56, 7, 58, 10, ink[0])
    c.px(57, 7, red[5])
    c.px(57, 8, red[3])
    c.px(57, 9, stl[3])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w02-pol-gun — 48x48px (3x3, Class A)
# 잠금장치 철제 총기·진압장비 보관함 — Heavy armored olive-and-slate gun locker
# holding shotguns, riot shields, and vests.
# ---------------------------------------------------------------------------
def make_pol_gun() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    mos = R["moss"]
    nav = R["navy"]
    blu = R["blue"]
    gls = R["glass"]
    ced = R["cedar"]
    wod = R["wood"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    wht = R["white"]
    grn = R["green"]

    # Grounded contact shadow beneath heavy locker + leaning riot shield
    c.rect(4, 42, 44, 45, ink[0])
    c.hline(6, 43, 46, kur[0])
    c.px(3, 43, kur[0])
    c.px(45, 44, kur[0])

    # --- Heavy Double-Bay Armored Steel Gun & Riot Locker (x=4..41, y=5..43) ---
    c.rect(4, 5, 41, 43, ink[0])

    # 3/4 Top Plane of Armored Locker (x=5..40, y=6..11)
    c.rect(5, 6, 40, 11, mid[3])
    c.hline(5, 40, 6, mid[5])   # crisp top-left highlight
    c.vline(5, 6, 11, mid[5])
    c.hline(5, 40, 11, stl[4])  # front roof bevel seam
    # Bolted steel reinforcement ribs & corner gussets on roof
    c.rect(5, 6, 8, 8, stl[4])
    c.rect(37, 6, 40, 8, stl[3])
    c.vline(22, 6, 11, mid[2])
    c.vline(23, 6, 11, stl[4])
    for rx in (7, 15, 29, 38):
        c.px(rx, 9, stl[5])

    # Small olive first-aid / ammo box & red armory alarm beacon on locker roof
    # Olive tactical case on top-left (x=9..17, y=3..8)
    c.rect(9, 3, 17, 8, ink[0])
    c.rect(10, 4, 16, 5, mid[4])
    c.rect(10, 6, 16, 7, mid[2])
    c.px(13, 6, cha[7])  # clasp
    # Red armory security strobe beacon top-center (x=21..25, y=2..6)
    c.rect(21, 2, 25, 6, ink[0])
    c.rect(22, 3, 24, 4, red[4])
    c.px(22, 3, wht[6])
    c.hline(22, 24, 5, stl[3])

    # Outer Slate-Steel Armored Cabinet Frame & Center Mullion (x=5..40, y=12..42)
    c.rect(5, 12, 40, 42, stl[2])
    c.vline(5, 12, 42, stl[4])
    c.vline(40, 12, 42, stl[1])
    c.hline(5, 40, 12, stl[3])
    # Center vertical locking mullion (x=22..24)
    c.rect(22, 12, 24, 41, stl[3])
    c.vline(22, 12, 41, ink[0])
    c.vline(24, 12, 41, ink[0])

    # Bottom yellow-and-black hazard kick-plate sill (x=5..40, y=40..42)
    for x in range(6, 40):
        stripe = ((x // 2) % 2) == 0
        c.px(x, 41, cha[6] if stripe else kur[1])
    c.hline(5, 40, 40, ink[0])
    c.hline(5, 40, 42, stl[1])

    # --- LEFT BAY: Reinforced Armory Rack with 3 Shotguns & Shell Boxes (x=7..21, y=14..39) ---
    c.rect(7, 14, 21, 39, ink[0])
    c.rect(8, 15, 20, 38, kur[0])  # deep dark interior wall

    # Upper ammunition shelf inside left bay (y=19)
    c.hline(7, 21, 19, stl[3])
    c.hline(7, 21, 20, ink[0])
    # Red 12-gauge buckshot boxes & olive slug box on top shelf (y=15..18)
    c.rect(8, 16, 11, 18, mapl[4])
    c.hline(8, 11, 16, red[4])
    c.px(9, 17, cha[7])
    c.rect(13, 15, 16, 18, mid[3])
    c.hline(13, 16, 15, mid[4])
    c.px(14, 17, cha[6])
    c.rect(18, 16, 20, 18, mapl[3])
    c.px(19, 17, wht[5])

    # Notched wooden barrel-rest rack bar across y=26
    c.hline(8, 20, 26, wod[2])

    # 3 Vertical Pump-Action Shotguns / Tactical Carbines (x=9..10, 14..15, 18..19)
    for gx in (9, 14, 18):
        # Gunmetal barrel & magazine tube (y=21..32)
        c.vline(gx, 21, 33, stl[4])
        c.vline(gx + 1, 22, 33, kur[2])
        c.px(gx, 21, stl[6])  # muzzle crown glint
        # Walnut/polymer pump forend (y=27..30)
        c.vline(gx, 27, 30, ced[4])
        c.vline(gx + 1, 27, 30, wod[3])
        # Steel receiver & brass shell carrier (y=31..34)
        c.rect(gx, 31, gx + 1, 34, stl[3])
        c.px(gx, 32, cha[7])  # brass shells on side-saddle
        # Wooden buttstock resting on padded floor (y=35..38)
        c.rect(gx, 35, gx + 1, 38, ced[3])
        c.px(gx, 36, ced[4])
        c.px(gx + 1, 38, wod[1])

    # Subtle armored wire-mesh / glass reflection glints on left door frame
    c.frame(7, 14, 21, 39, stl[3])
    c.px(9, 15, gls[5])
    c.px(10, 16, gls[4])
    c.px(19, 23, gls[4])

    # Heavy Horizontal Steel Security Crossbar + Yellow Padlock & Electronic Keypad
    c.rect(6, 29, 24, 30, stl[4])
    c.hline(6, 24, 31, ink[0])
    # Electronic keypad on center mullion (x=22..24, y=22..26)
    c.rect(22, 22, 24, 26, kur[1])
    c.px(23, 23, grn[4])
    c.px(23, 24, red[4])
    c.px(23, 25, stl[5])
    # Bright brass/yellow heavy padlock locking crossbar at x=21..23, y=30..33
    c.rect(21, 30, 23, 33, ink[0])
    c.rect(21, 31, 22, 32, cha[7])
    c.px(22, 30, stl[5])

    # --- RIGHT BAY: Riot Helmets & Ballistic Tactical Vests (x=26..38, y=14..39) ---
    c.rect(26, 14, 38, 39, ink[0])
    c.rect(27, 15, 37, 38, kur[0])
    c.hline(26, 38, 20, stl[3])  # upper helmet shelf

    # Two black/navy riot helmets with flip-up polycarbonate visors on top shelf (y=15..19)
    for hx in (28, 33):
        c.rect(hx, 15, hx + 3, 19, nav[1])
        c.hline(hx + 1, hx + 2, 15, nav[3])
        c.rect(hx, 16, hx + 2, 17, gls[5])  # clear visor
        c.px(hx + 1, 16, wht[6])

    # Hung dark-navy & olive ballistic tactical plate-carrier vests (y=22..37)
    # Left hanging police ballistic vest (x=27..32, y=22..34)
    c.rect(27, 22, 32, 34, nav[2])
    c.hline(28, 31, 22, nav[3])
    c.rect(28, 24, 31, 25, wht[5])  # white POLICE chest velcro patch
    for my in (27, 29, 31):
        c.hline(28, 31, my, nav[1])  # MOLLE pouch webbing
    # Right olive military plate carrier partially behind shield (x=33..37, y=22..33)
    c.rect(33, 22, 37, 33, mid[2])
    c.hline(34, 36, 23, mid[4])
    c.hline(34, 36, 27, mid[1])

    # --- Foreground Right: Leaning Polycarbonate Korean Police Riot Shield (x=31..44, y=22..44) ---
    c.rect(31, 22, 44, 44, ink[0])
    # Curved 3/4 top edge & translucent polycarbonate body
    c.hline(32, 43, 23, gls[6])
    c.rect(32, 24, 43, 43, gls[3])
    c.vline(32, 24, 43, gls[5])  # bright left chamfer highlight
    c.vline(43, 24, 43, gls[2])  # right curved edge shade
    # Reinforced dark-navy upper & lower impact trims
    c.hline(32, 43, 24, nav[2])
    c.hline(32, 43, 42, nav[2])
    # Clear eye-viewport frame & specular diagonal sheen (x=34..41, y=26..29)
    c.frame(34, 26, 41, 29, nav[1])
    c.rect(35, 27, 40, 28, gls[5])
    c.px(35, 27, wht[6])
    c.px(36, 28, wht[6])
    # Bold Navy + White "경찰 / POLICE" banner across shield middle (y=31..33)
    c.rect(33, 31, 42, 33, nav[2])
    for lx in (34, 36, 38, 40):
        c.px(lx, 32, wht[6])
    # Interior black shock-absorber handle visible faintly through lower polycarbonate
    c.rect(36, 36, 39, 39, gls[2])
    c.line(33, 35, 36, 40, gls[5])  # vertical specular highlight down curved face

    return c


# ---------------------------------------------------------------------------
# 3. oz-w02-pol-sand — 64x32px (4x2, Class A)
# 군 검문소 모래주머니 벙커 방벽 — Stacked tan burlap sandbag firing wall
# reinforced with barbed wire coils.
# ---------------------------------------------------------------------------
def make_pol_sand() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"]
    kur = R["kuro"]
    yel = R["yellow"]
    org = R["orange"]
    cha = R["cha"]
    soi = R["soil"]
    mos = R["moss"]
    mid = R["midori"]
    stl = R["steel"]
    wht = R["white"]
    mapl = R["maple"]

    # Grounded bunker contact shadow across full 64px width
    c.ellipse(31.5, 27.5, 29.5, 3.4, ink[0])
    c.rect(5, 27, 58, 29, ink[0])
    c.hline(8, 55, 30, soi[0])

    def draw_sandbag(x0: int, y0: int, w: int, h: int, top_rows: int = 2, tie_left: bool = False, mud: bool = False) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        # Dark non-black crevice outline with rounded corners
        c.rect(x0, y0, x1, y1, soi[0])
        # Plump 3/4 top burlap plane
        for ty in range(y0 + 1, y0 + 1 + top_rows):
            col = yel[5] if ty == y0 + 1 else yel[4]
            c.hline(x0 + 1, x1 - 1, ty, col)
        # Front shaded burlap belly
        for fy in range(y0 + 1 + top_rows, y1):
            col = yel[3] if fy < y1 - 1 else (soi[2] if mud else yel[2])
            c.hline(x0 + 1, x1 - 1, fy, col)
        # Left top highlight & right rounded shadow
        c.vline(x0 + 1, y0 + 1, y1 - 1, yel[4] if not mud else yel[3])
        c.vline(x1 - 1, y0 + 2, y1 - 1, yel[1])
        # Coarse burlap weave speckles & center sag crease
        c.px(x0 + w // 2, y0 + 1 + top_rows, org[3])
        c.px(x0 + w // 3, y0 + top_rows, yel[3])
        if mud:
            c.px(x0 + 2, y1 - 1, mos[2])
            c.px(x1 - 3, y1 - 1, soi[1])
        # Cinched burlap tie neck on one end
        tx = x0 if tie_left else x1
        c.px(tx, y0 + h // 2, yel[3])
        c.px(tx, y0 + h // 2 - 1, soi[0])

    # --- Back / Inner Layer of 3/4 Double-Thick Sandbag Wall (visible along top y=8..15) ---
    for bx in (4, 15, 38, 49):
        draw_sandbag(bx, 8, 11, 6, top_rows=3, tie_left=(bx % 2 == 0))
    # Center stepped-down firing embrasure back-rest (x=25..38, y=10..16)
    draw_sandbag(25, 10, 13, 6, top_rows=3, tie_left=True)

    # --- Olive Steel Ammo Can / Rifle Rest Tucked in Central Firing Embrasure (x=28..35, y=8..13) ---
    c.rect(28, 8, 35, 13, ink[0])
    c.rect(29, 9, 34, 10, mid[4])
    c.rect(29, 11, 34, 12, mid[2])
    c.px(31, 11, cha[7])  # yellow ordnance stencil

    # --- Front Main Sandbag Courses (4 staggered running-bond courses, y=10..28) ---
    # Course 1 (Bottom grounded row, y=22..28, mud-splattered)
    for idx, bx in enumerate((2, 13, 25, 37, 49)):
        bw = 12 if bx < 49 else 13
        draw_sandbag(bx, 22, bw, 7, top_rows=1, tie_left=(idx % 2 == 1), mud=True)

    # Course 2 (Lower-mid staggered row, y=18..24)
    for idx, bx in enumerate((6, 18, 31, 43)):
        draw_sandbag(bx, 18, 13, 6, top_rows=1, tie_left=(idx % 2 == 0))
    draw_sandbag(2, 18, 6, 6, top_rows=1, tie_left=True)
    draw_sandbag(55, 18, 7, 6, top_rows=1, tie_left=False)

    # Course 3 (Upper-mid row, y=14..20)
    for idx, bx in enumerate((3, 15, 27, 39, 50)):
        bw = 12 if bx < 50 else 11
        draw_sandbag(bx, 14, bw, 6, top_rows=2, tie_left=(idx % 2 == 1))

    # Course 4 (Top parapet crest flanks — leaving central firing notch x=26..37 open! y=10..16)
    draw_sandbag(4, 10, 11, 6, top_rows=2, tie_left=False)
    draw_sandbag(15, 10, 11, 6, top_rows=2, tie_left=True)
    draw_sandbag(37, 10, 11, 6, top_rows=2, tie_left=False)
    draw_sandbag(48, 10, 11, 6, top_rows=2, tie_left=True)

    # Subtle dried crimson quarantine blood splatter on front-right sandbags
    c.px(42, 20, mapl[2])
    c.px(43, 21, mapl[1])
    c.px(41, 21, mapl[3])

    # --- Driven Dark-Steel Picket Stakes & Coiled Barbed / Concertina Wire ---
    # Angled steel screw-pickets anchoring the wire coils
    for px_s in (13, 31, 49):
        c.line(px_s - 1, 5, px_s + 1, 25, ink[0])
        c.line(px_s, 5, px_s + 2, 25, stl[3])
        c.px(px_s, 5, stl[5])

    # Upper crest & lower front concertina barbed-wire coils
    def draw_wire_coil(cx_w: float, cy_w: float, rx_w: float, ry_w: float) -> None:
        c.ellipse_ring(cx_w, cy_w, rx_w, ry_w, rx_w - 1.1, ry_w - 1.1, kur[1])
        c.ellipse_ring(cx_w - 0.5, cy_w - 0.3, rx_w - 0.3, ry_w - 0.3, rx_w - 1.2, ry_w - 1.2, stl[4])
        # Razor barb glints
        c.px(int(cx_w - rx_w + 1), int(cy_w - 1), wht[6])
        c.px(int(cx_w + rx_w - 1), int(cy_w + 1), stl[6])
        c.px(int(cx_w), int(cy_w - ry_w), wht[5])

    # Crest wire coils on left & right wings (y=4..12)
    for wx in (9.0, 15.0, 21.0, 42.0, 48.0, 54.0):
        draw_wire_coil(wx, 8.0, 3.8, 3.6)

    # Continuous horizontal taut barbed strand across center & front apron (y=23..26)
    c.line(4, 24, 59, 24, kur[1])
    c.line(5, 23, 58, 23, stl[3])
    for bx in range(7, 58, 6):
        c.px(bx, 22, wht[6])
        c.px(bx + 1, 24, stl[5])
    for wx in (11.0, 31.0, 51.0):
        draw_wire_coil(wx, 24.5, 4.2, 3.2)

    # Red-and-Yellow Military Quarantine Warning Sign wired to front-left parapet (x=18..24, y=16..21)
    c.rect(18, 16, 24, 21, ink[0])
    c.rect(19, 17, 23, 20, mapl[4])
    c.hline(19, 23, 17, cha[7])
    c.px(21, 19, wht[6])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w02-pol-gate — 48x32px (3x2, Class A)
# 군용 이동식 철조망·적색 정지 차단기 — Military checkpoint red-white barrier
# gate beside coiled concertina wire.
# ---------------------------------------------------------------------------
def make_pol_gate() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    con = R["concrete"]
    mid = R["midori"]
    red = R["red"]
    mapl = R["maple"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]

    # Grounded contact shadows beneath barrier pedestals, traffic cone & concertina rack
    c.ellipse(7.0, 27.5, 5.5, 2.4, ink[0])
    c.ellipse(27.0, 27.5, 6.0, 2.2, ink[0])
    c.ellipse(38.5, 27.0, 7.8, 2.8, ink[0])
    c.hline(6, 43, 27, kur[0])

    # --- Left Weighted Barrier Pivot Stanchion & Red Beacon (x=2..10, y=5..28) ---
    # Concrete ballast base block (x=3..10, y=22..28)
    c.rect(3, 22, 10, 28, ink[0])
    c.rect(4, 23, 9, 24, con[5])  # 3/4 top bevel
    c.rect(4, 25, 9, 27, con[3])
    c.vline(9, 24, 27, con[2])

    # Yellow-and-black hazard steel pivot housing (x=5..9, y=9..23)
    c.rect(5, 9, 9, 23, ink[0])
    for y in range(10, 23):
        for x in range(6, 9):
            stripe = ((x + y) // 2) % 2 == 0
            c.px(x, y, cha[7] if stripe else kur[1])

    # Glowing Red Emergency Checkpoint Strobe Lamp on top of stanchion (x=5..9, y=5..9)
    c.rect(5, 5, 9, 9, ink[0])
    c.rect(6, 6, 8, 7, red[4])
    c.px(6, 6, wht[6])
    c.px(7, 6, red[5])
    c.hline(6, 8, 8, stl[4])

    # Right V-Fork Steel Catch Post (x=28..31, y=15..27)
    c.rect(27, 25, 32, 27, ink[0])
    c.hline(28, 31, 26, con[4])
    c.rect(29, 16, 30, 26, ink[0])
    c.vline(29, 17, 25, stl[4])
    c.px(28, 15, stl[4])
    c.px(31, 15, stl[3])

    # --- Horizontal Red-White Striped Checkpoint Drop-Arm Boom (x=2..33, y=13..17) ---
    # Heavy dark counterweight block on far left (x=1..4, y=12..17)
    c.rect(1, 12, 5, 17, ink[0])
    c.rect(2, 13, 4, 14, mid[3])
    c.rect(2, 15, 4, 16, mid[1])

    # Main 3/4 horizontal boom bar (x=5..32, y=13..17)
    c.rect(5, 13, 32, 17, ink[0])
    for x in range(6, 32):
        # Alternating 3px diagonal red & white reflective stripes
        is_red_top = ((x // 3) % 2) == 0
        is_red_bot = (((x - 1) // 3) % 2) == 0
        c.px(x, 14, red[4] if is_red_top else wht[6])      # 3/4 top edge
        c.px(x, 15, mapl[4] if is_red_bot else wht[5])     # front upper
        c.px(x, 16, mapl[3] if is_red_bot else wht[3])     # front lower
    c.px(7, 15, stl[5])  # pivot axle bolt

    # Hanging reflective red/white skirt tabs under boom (x=11..26, y=18..20)
    for tx in (11, 14, 24, 27):
        c.vline(tx, 17, 19, red[3] if tx % 2 == 1 else wht[5])

    # --- Bold Circular Korean Military "정지 / STOP" Sign Mounted Center-Boom (cx=19.0, cy=15.5) ---
    c.ellipse(19.0, 15.5, 5.4, 5.4, ink[0])
    c.ellipse(19.0, 15.5, 4.4, 4.4, wht[6])
    c.ellipse(19.0, 15.5, 3.5, 3.5, mapl[3])
    c.hline(17, 21, 13, red[4])
    # Crisp white pixel "정지" / STOP glyph inside red disc
    c.hline(16, 18, 15, wht[6])
    c.px(17, 16, wht[6])
    c.px(17, 17, wht[5])
    c.vline(20, 14, 17, wht[6])
    c.px(21, 15, wht[6])

    # --- Right Flank: Portable Olive Steel X-Frame Concertina Razor-Wire Obstacle (x=31..46, y=9..27) ---
    # Rear & front olive-steel crossed "knife-rest" X-frames at x=33..36 and x=42..45
    for fx in (33, 42):
        c.line(fx, 11, fx + 3, 26, ink[0])
        c.line(fx + 3, 11, fx, 26, ink[0])
        c.line(fx, 12, fx + 2, 25, mid[3])
        c.line(fx + 2, 12, fx, 25, mid[2])
    # Horizontal timber/steel spine connecting the X-frames
    c.hline(32, 45, 19, mid[2])
    c.hline(32, 45, 20, ink[0])

    # Dense 3D overlapping loops of silver concertina razor wire (x=31..46, y=9..26)
    for cx_w in (34.0, 37.5, 41.0, 43.8):
        # Back shadow coil
        c.ellipse_ring(cx_w + 0.5, 18.0, 3.2, 7.5, 2.1, 6.2, kur[1])
        # Bright metallic foreground coil
        c.ellipse_ring(cx_w, 17.8, 3.2, 7.5, 2.2, 6.4, stl[4])
        # Specular top-left razor wire sheen & sharp 1px white barbs
        c.px(int(cx_w - 1), 11, stl[6])
        c.px(int(cx_w), 10, wht[6])
        c.px(int(cx_w - 2), 15, wht[6])
        c.px(int(cx_w + 2), 21, stl[5])
        c.px(int(cx_w), 24, wht[5])

    # Foreground Orange-White Reflective Rubber Traffic Cone (x=23..28, y=20..28)
    c.rect(23, 26, 28, 28, ink[0])
    c.hline(24, 27, 27, kur[2])  # dark rubber square base
    c.rect(24, 23, 27, 26, aka[5])
    c.hline(24, 27, 23, wht[6])  # white reflective collar
    c.rect(25, 20, 26, 22, aka[6])
    c.vline(23, 24, 26, ink[0])
    c.vline(28, 24, 26, ink[0])
    c.vline(24, 20, 23, ink[0])
    c.vline(27, 20, 23, ink[0])
    c.hline(25, 26, 19, ink[0])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w02-pol-rad — 48x32px (3x2, Class A)
# 비상 군용 통신 무전기·위성 안테나 테이블 — Olive tactical field table stacked
# with rugged military radio transceivers and map.
# ---------------------------------------------------------------------------
def make_pol_rad() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    mid = R["midori"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    grn = R["green"]
    tel = R["teal"]
    red = R["red"]
    blu = R["blue"]
    wht = R["white"]

    # Grounded contact shadow beneath field table & tripod satellite dish
    c.ellipse(21.0, 27.5, 18.5, 2.8, ink[0])
    c.ellipse(40.5, 27.5, 6.2, 2.4, ink[0])
    c.hline(6, 44, 28, kur[0])

    # --- Under-Table Gear: Folding Steel Legs, Olive Field Battery & Cable Spool ---
    # Scissor/tubular folding steel table legs (x=5..8 & x=34..37, y=20..28)
    for lx in (5, 35):
        c.rect(lx, 20, lx + 2, 28, ink[0])
        c.vline(lx + 1, 20, 27, stl[3])
    c.line(7, 21, 12, 26, stl[2])
    c.line(35, 21, 30, 26, stl[2])

    # Heavy olive military battery pack under table left (x=11..21, y=22..28)
    c.rect(11, 22, 21, 28, ink[0])
    c.rect(12, 23, 20, 24, mid[3])
    c.rect(12, 25, 20, 27, mid[1])
    c.px(14, 25, cha[7])  # high-voltage warning sticker
    c.px(18, 25, red[4])  # terminal cap
    # Black field wire reel under table right (x=24..30, y=22..28)
    c.ellipse(27.0, 25.0, 3.2, 3.0, ink[0])
    c.ellipse(27.0, 25.0, 2.2, 2.0, kur[2])
    c.px(27, 25, stl[4])

    # --- Olive Tactical Folding Field Table (x=3..38, y=11..20) ---
    c.rect(3, 11, 38, 20, ink[0])
    # 3/4 Olive Tabletop Plane (x=4..37, y=12..17)
    c.rect(4, 12, 37, 17, mid[3])
    c.hline(4, 37, 12, mid[5])
    c.vline(4, 12, 17, mid[5])
    # Steel corner guards on tabletop
    for cx_g, cy_g in ((4, 12), (37, 12), (4, 17), (37, 17)):
        c.px(cx_g, cy_g, stl[5])
    # Front vertical table apron (x=4..37, y=18..19)
    c.hline(4, 37, 18, mid[2])
    c.hline(4, 37, 19, mid[1])
    c.px(10, 18, stl[4])  # folding latch
    c.px(31, 18, stl[4])

    # --- Left Tabletop: Stacked Rugged Military HF/UHF Transceivers (x=5..21, y=1..16) ---
    # Tall whip antenna rising from rear transceiver (x=6, y=1..10)
    c.vline(6, 1, 9, stl[4])
    c.vline(7, 2, 9, ink[0])
    c.px(6, 1, cha[7])
    c.rect(6, 8, 7, 10, cha[5])  # brass spring mount

    # Lower heavy AN/PRC base transceiver unit (x=5..20, y=9..16)
    c.rect(5, 9, 20, 16, ink[0])
    c.rect(6, 10, 19, 11, mid[4])  # 3/4 top casing
    c.rect(6, 12, 19, 15, kur[1])  # recessed dark control faceplate
    # Rubberized protective grab handles on left & right sides
    c.vline(6, 12, 15, kur[3])
    c.vline(19, 12, 15, kur[2])
    # Glowing green tactical frequency/oscilloscope display (x=8..12, y=12..14)
    c.rect(8, 12, 12, 14, grn[1])
    c.hline(8, 11, 13, grn[5])
    c.px(10, 12, grn[4])
    # Silver main tuning dial, VU meter & status LEDs
    c.rect(14, 13, 15, 14, stl[5])
    c.px(17, 12, red[4])
    c.px(17, 14, cha[7])
    c.px(14, 12, tel[4])

    # Upper compact encrypted tactical repeater stacked on top (x=8..18, y=5..9)
    c.rect(8, 5, 18, 9, ink[0])
    c.rect(9, 6, 17, 7, mid[5])  # bright 3/4 top lid
    c.hline(9, 17, 8, mid[2])    # front face
    c.px(10, 8, grn[5])
    c.px(12, 8, cha[7])
    c.px(15, 8, stl[5])

    # Coiled H-250 military handset & cord hanging over front table edge (x=18..22, y=14..21)
    c.rect(19, 14, 21, 16, kur[2])
    c.px(20, 14, stl[4])
    c.line(18, 16, 20, 21, ink[0])
    c.px(19, 18, kur[2])
    c.px(20, 20, kur[2])

    # --- Center-Right Tabletop: Unfolded Tactical Quarantine Map (x=22..35, y=12..17) ---
    c.rect(22, 12, 35, 16, ink[0])
    c.rect(23, 13, 34, 16, yel[5])
    c.vline(34, 13, 16, yel[3])
    # Blue river line & red circular quarantine zone drawn on map
    c.line(24, 16, 29, 13, blu[3])
    c.frame(29, 13, 32, 15, red[3])
    c.px(30, 14, red[4])
    c.px(25, 14, cha[6])  # brass map weight / compass

    # --- Right Flank: Tripod Tactical Portable Satellite Dish Antenna (x=36..46, y=3..28) ---
    # Tripod legs & olive mast on right of table (x=38..45, y=14..28)
    c.line(41, 15, 38, 27, ink[0])
    c.line(41, 15, 45, 27, ink[0])
    c.vline(41, 13, 27, stl[3])
    c.line(41, 16, 39, 26, mid[2])
    c.line(42, 16, 44, 26, mid[2])

    # Black coax cable feeding from dish down into radio stack
    c.line(38, 14, 20, 11, kur[0])

    # Angled 3/4 Parabolic Satellite Dish aimed skyward up-right (cx=40.5, cy=9.0)
    c.ellipse(40.5, 9.0, 5.2, 5.4, ink[0])
    c.ellipse(40.5, 9.0, 4.2, 4.4, mid[3])
    c.ellipse(39.8, 8.4, 3.0, 3.2, mid[4])
    c.ellipse(39.2, 7.8, 1.8, 2.0, stl[5])  # concave inner dish sheen
    # Protruding LNB feed-horn arm aimed up-right (x=41..45, y=5..8)
    c.line(40, 9, 45, 5, ink[0])
    c.line(40, 8, 44, 5, stl[5])
    c.rect(44, 4, 46, 6, ink[0])
    c.px(45, 5, cha[7])  # feed-horn sensor tip

    return c


# ---------------------------------------------------------------------------
# 6. oz-w02-pol-ammo — 32x32px (2x2, Class A)
# 국방색 탄약통·비상식량 상자 더미 — Stacked olive-drab steel ammunition cans
# and MRE combat ration cartons.
# ---------------------------------------------------------------------------
def make_pol_ammo() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    mid = R["midori"]
    stl = R["steel"]
    yel = R["yellow"]
    cha = R["cha"]
    aka = R["aka"]
    ced = R["cedar"]
    wod = R["wood"]
    mapl = R["maple"]
    wht = R["white"]

    # Grounded contact shadow beneath wooden pallet
    c.ellipse(15.5, 28.0, 14.5, 2.8, ink[0])
    c.rect(3, 27, 28, 29, ink[0])

    # --- Low Wooden Duckboard Supply Pallet Base (x=2..29, y=24..28) ---
    c.rect(2, 24, 29, 28, wod[0])
    c.hline(3, 28, 25, ced[4])  # 3/4 pallet slat top edge
    for px_s in (4, 11, 18, 25):
        c.rect(px_s, 26, px_s + 2, 27, wod[3])  # pallet runner blocks
        c.px(px_s + 1, 26, stl[4])              # nail head
    for gx in (8, 15, 22):
        c.rect(gx, 26, gx + 1, 27, ink[0])      # pallet fork pockets

    # --- Bottom-Left: Heavy Olive-Drab Military Munitions Crate (x=3..17, y=14..25) ---
    c.rect(3, 14, 17, 25, ink[0])
    # 3/4 Top lid plane (y=15..17)
    c.rect(4, 15, 16, 17, mid[4])
    c.hline(4, 16, 15, mid[5])
    # Steel corner brackets on lid
    c.px(4, 15, stl[4])
    c.px(16, 15, stl[4])
    c.px(4, 17, stl[3])
    c.px(16, 17, stl[3])
    # Front vertical crate face with vertical battens & yellow ordnance stencil (y=18..24)
    c.rect(4, 18, 16, 24, mid[2])
    c.vline(5, 18, 24, mid[3])
    c.vline(15, 18, 24, mid[1])
    # Crisp yellow military stencil + red explosive diamond
    c.hline(7, 11, 20, cha[7])
    c.hline(7, 10, 22, cha[6])
    c.rect(13, 20, 14, 21, mapl[4])
    c.px(13, 20, red_hi := R["red"][4])

    # --- Top-Left: Two Stacked .50 Cal Olive Steel Ammo Cans + Brass Belt (x=4..16, y=5..15) ---
    # Rear/Left tall steel ammo can (x=4..10, y=5..15)
    c.rect(4, 5, 10, 15, ink[0])
    c.rect(5, 6, 9, 8, mid[5])    # 3/4 flat steel lid
    c.hline(6, 8, 6, stl[5])      # fold-flat steel D-handle
    c.rect(5, 9, 9, 14, mid[3])   # front steel body
    c.vline(5, 9, 13, stl[3])     # front cam latch lever
    c.hline(7, 8, 11, cha[7])     # yellow 5.56 / .50 stencil

    # Right slightly forward steel ammo can with gleaming brass cartridge belt (x=10..16, y=7..16)
    c.rect(10, 7, 16, 16, ink[0])
    c.rect(11, 8, 15, 9, mid[4])
    c.hline(12, 14, 8, stl[4])
    c.rect(11, 10, 15, 15, mid[2])
    c.px(12, 12, cha[7])
    c.px(14, 12, cha[7])
    # Gleaming linked brass ammo belt draping out over crate edge (x=14..17, y=10..16)
    for by in range(10, 16):
        c.px(15, by, cha[7] if by % 2 == 0 else cha[5])
        c.px(16, by, aka[5] if by % 2 == 0 else ink[0])  # copper bullet tips

    # --- Right Side: Two Stacked Tan MRE ("전투식량") Combat Ration Cartons (x=17..29, y=8..25) ---
    # Bottom MRE cardboard case (x=17..29, y=16..25)
    c.rect(17, 16, 29, 25, wod[0])
    c.rect(18, 17, 28, 18, yel[4])
    c.rect(18, 19, 28, 24, yel[3])
    c.vline(28, 19, 24, yel[2])
    # Military maroon-brown MRE ration chevron & stencil lines
    c.hline(19, 25, 20, mapl[2])
    c.hline(19, 23, 22, wod[2])
    # Black polypropylene strapping bands around lower MRE carton
    c.vline(20, 17, 24, kur[1])
    c.vline(26, 17, 24, kur[1])

    # Top slightly offset MRE ration carton (x=17..28, y=7..17)
    c.rect(17, 7, 28, 17, wod[0])
    # Bright 3/4 cardboard top plane (x=18..27, y=8..11)
    c.rect(18, 8, 27, 11, yel[5])
    c.hline(18, 27, 9, cha[5])      # brown Kraft packing tape center seam
    c.rect(23, 10, 26, 11, wht[6])  # white military supply shipping label
    # Front carton face (x=18..27, y=12..16)
    c.rect(18, 12, 27, 16, yel[3])
    c.hline(18, 27, 12, yel[4])
    c.vline(27, 12, 16, yel[2])
    c.hline(20, 25, 14, mapl[2])    # bold "MRE / 전투식량" print
    c.px(19, 14, red_hi)
    # Black strapping bands wrapping across 3/4 top & down front
    c.vline(19, 8, 16, kur[1])
    c.vline(25, 8, 16, kur[1])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w02-pol-light — 32x48px (2x3, Class A)
# 군 검문소 야간 발전기·대형 서치라이트 — Field generator tripod raising twin
# dazzling white checkpoint floodlights.
# ---------------------------------------------------------------------------
def make_pol_light() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mid = R["midori"]
    cha = R["cha"]
    yel = R["yellow"]
    red = R["red"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    grn = R["green"]

    # Grounded contact shadow beneath generator & splayed tripod outriggers
    c.ellipse(15.5, 43.0, 13.5, 3.2, ink[0])
    c.hline(5, 26, 45, kur[0])

    # --- Splayed Steel Tripod Stabilizer Outriggers + Sandbag Ballast (y=31..45) ---
    # Left & right splayed steel outrigger legs
    c.line(14, 30, 3, 43, ink[0])
    c.line(14, 31, 4, 43, stl[4])
    c.line(17, 30, 28, 43, ink[0])
    c.line(17, 31, 27, 43, stl[3])
    # Rubber tripod foot pads
    c.rect(2, 42, 5, 44, ink[0])
    c.px(3, 43, cha[7])
    c.rect(26, 42, 29, 44, ink[0])
    c.px(27, 43, cha[6])

    # Tan burlap ballast sandbag draped over left outrigger leg (x=4..10, y=38..43)
    c.rect(4, 38, 10, 43, ink[0])
    c.rect(5, 39, 9, 40, yel[4])
    c.rect(5, 41, 9, 42, yel[2])

    # --- Portable Field Diesel Generator in Yellow Roll-Cage at Base (x=7..24, y=28..43) ---
    c.rect(7, 28, 24, 43, ink[0])
    # 3/4 Olive-drab top fuel tank inside cage (x=9..22, y=29..33)
    c.rect(9, 29, 22, 33, mid[3])
    c.hline(9, 22, 29, mid[5])
    c.rect(11, 30, 12, 31, red[4])  # red fuel filler cap
    c.px(18, 31, stl[5])            # fuel gauge dial

    # Front generator engine block & breaker control panel (x=9..22, y=34..41)
    c.rect(9, 34, 22, 41, kur[1])
    # Left control box: analog white voltmeter, green run LED, red emergency breaker
    c.rect(10, 35, 15, 40, kur[2])
    c.rect(11, 36, 12, 37, wht[6])  # voltmeter
    c.px(14, 36, grn[4])
    c.px(14, 38, red[4])
    # Right engine cylinder fins & exhaust muffler
    c.rect(17, 35, 21, 40, stl[2])
    for fy in (36, 38, 40):
        c.hline(17, 21, fy, stl[4])

    # Tubular yellow protective roll-cage frame surrounding generator
    c.hline(8, 23, 28, cha[7])
    c.hline(8, 23, 33, cha[6])
    c.vline(8, 28, 42, cha[7])
    c.vline(23, 28, 42, cha[5])
    c.hline(8, 23, 42, cha[5])

    # Center front tripod strut foot (x=14..17, y=42..45)
    c.rect(14, 42, 17, 45, ink[0])
    c.rect(15, 43, 16, 44, stl[3])

    # --- Telescoping Vertical Chrome/Steel Mast & Coiled Power Cord (x=14..17, y=13..28) ---
    for y in range(13, 28):
        c.px(14, y, ink[0])
        c.px(15, y, stl[6] if y % 4 != 0 else kur[0])  # spiral black power cord wrap
        c.px(16, y, stl[3] if y % 4 != 1 else kur[1])
        c.px(17, y, ink[0])
    # Yellow height-locking clamp collars at y=19 & y=25
    for cy_c in (19, 25):
        c.rect(13, cy_c, 18, cy_c + 1, ink[0])
        c.hline(14, 17, cy_c, cha[7])

    # --- Top Crossbar Yoke & Twin Dazzling White Checkpoint Floodlights (x=2..29, y=2..14) ---
    # Heavy steel T-bar cross-arm at y=12..14
    c.rect(6, 12, 25, 14, ink[0])
    c.hline(7, 24, 13, stl[4])
    c.px(6, 13, cha[7])   # left tilt-adjustment knob
    c.px(25, 13, cha[7])  # right tilt-adjustment knob

    # Twin Large Rectangular Floodlight Housings: Left (x=2..14, y=2..12), Right (x=17..29, y=2..12)
    for fx in (2, 17):
        fx1 = fx + 12
        c.rect(fx, 2, fx1, 12, ink[0])
        # 3/4 Top cast-aluminum finned hood visor (y=3..5)
        c.rect(fx + 1, 3, fx1 - 1, 5, kur[3])
        c.hline(fx + 1, fx1 - 1, 3, stl[5])  # top bevel highlight
        for rx in range(fx + 2, fx1 - 1, 2):
            c.px(rx, 4, kur[1])              # cooling fins
        # Dazzling halogen/LED floodlight reflector face (y=6..11)
        c.rect(fx + 1, 6, fx1 - 1, 11, gls[5])
        c.rect(fx + 2, 6, fx1 - 2, 10, cwh[5])
        # Blinding pure-white twin bulb core
        c.rect(fx + 3, 7, fx1 - 3, 9, wht[6])
        c.px(fx + 2, 8, wht[6])
        c.px(fx1 - 2, 8, wht[6])
        # Crisp protective wire-guard edge ticks (keeps core dazzling)
        c.px(fx + 6, 6, stl[4])
        c.px(fx + 6, 11, stl[3])

    # Small red aviation/mast beacon perched between twin floodlights (x=15..16, y=9..12)
    c.rect(15, 9, 16, 11, red[4])
    c.px(15, 9, wht[6])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w02-pol-board — 48x48px (3x3, Class A)
# 감염 확산 현황 지도·작전 브리핑 보드 — Magnetic operations map board marked
# with red containment zones and outbreak pins.
# ---------------------------------------------------------------------------
def make_pol_board() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    yel = R["yellow"]
    con = R["concrete"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    mid = R["midori"]
    gls = R["glass"]
    wht = R["white"]

    # Grounded contact shadows under wheeled H-frame legs
    c.ellipse(9.0, 44.0, 5.5, 2.0, ink[0])
    c.ellipse(38.5, 44.0, 5.5, 2.0, ink[0])
    c.hline(8, 39, 44, kur[0])

    # --- Rolling Steel H-Frame Briefing Stand & Marker Tray (x=5..42, y=31..45) ---
    # Left & right vertical dark-steel legs + locking caster wheels
    for lx in (7, 38):
        c.rect(lx, 32, lx + 2, 43, ink[0])
        c.vline(lx + 1, 32, 42, kur[3])
        # Splayed 3/4 caster foot bar (x=lx-2..lx+4, y=42..45)
        c.rect(lx - 2, 42, lx + 4, 44, ink[0])
        c.hline(lx - 1, lx + 3, 43, stl[3])
        c.px(lx - 1, 45, ink[0])
        c.px(lx + 3, 45, ink[0])

    # Lower horizontal steel storage shelf bar (x=9..38, y=38..40)
    c.rect(9, 38, 38, 40, ink[0])
    c.hline(10, 37, 39, stl[3])
    # Rolled backup operational map tube resting on lower shelf (x=15..31, y=36..38)
    c.rect(15, 36, 31, 38, ink[0])
    c.hline(16, 30, 37, yel[4])
    c.px(23, 37, red[3])  # red rubber band around map roll

    # --- Heavy Aluminum-Framed Magnetic Operations Board (x=4..43, y=4..33) ---
    c.rect(4, 4, 43, 33, ink[0])
    # 3/4 Top aluminum frame thickness (y=5..6)
    c.hline(5, 42, 5, stl[6])
    c.hline(5, 42, 6, stl[4])
    # Outer vertical & bottom aluminum bezel
    c.vline(5, 6, 31, stl[5])
    c.vline(42, 6, 31, stl[3])
    # Projecting 3/4 aluminum marker tray at y=31..32
    c.hline(5, 42, 31, stl[5])
    c.hline(5, 42, 32, stl[3])
    # Red & blue markers + dark magnetic eraser sitting in tray
    c.hline(11, 14, 31, red[4])
    c.hline(17, 20, 31, blu[4])
    c.rect(29, 30, 33, 31, kur[1])

    # Top-Mounted "격리 작전 본부 / QUARANTINE OPS" Header Plaque (x=12..35, y=2..6)
    c.rect(12, 2, 35, 6, ink[0])
    c.rect(13, 3, 18, 5, mapl[3])  # red alert classification tag
    c.px(15, 4, wht[6])
    c.rect(19, 3, 34, 5, nav[2])   # Korean police/military navy title bar
    for tx in range(21, 33, 2):
        c.px(tx, 4, wht[6])

    # --- Magnetic Whiteboard Interior Face (x=6..41, y=7..30) ---
    c.rect(6, 7, 41, 30, cwh[5])
    c.hline(6, 41, 7, cwh[3])  # top inner bezel shadow

    # 1) Large Pinned City District Street Map (x=8..28, y=9..28)
    c.rect(8, 9, 28, 28, yel[5])
    c.hline(8, 28, 28, crm[3])
    c.vline(28, 9, 28, crm[3])
    # Urban park sector & street grid lines
    c.rect(9, 10, 13, 14, mid[6])
    c.hline(9, 27, 15, con[4])
    c.hline(9, 27, 22, con[4])
    c.vline(14, 10, 27, con[4])
    c.vline(22, 10, 27, con[4])
    # Winding blue urban river cutting across lower-left to right
    c.line(9, 25, 16, 23, blu[4])
    c.line(16, 23, 27, 26, blu[4])
    c.line(9, 26, 16, 24, blu[3])

    # **Red Outbreak Containment Zone & Ground Zero Pins** (cx=18.5, cy=17.5)
    c.ellipse(18.5, 17.5, 4.5, 4.2, pnk[4])  # shaded red/pink infection zone
    c.ellipse_ring(18.5, 17.5, 5.5, 5.2, 4.2, 3.9, red[3])  # bold red quarantine perimeter
    # Ground-zero dark-crimson hotspot & bright outbreak pins
    c.rect(18, 17, 19, 18, mapl[2])
    c.px(18, 16, red[2])   # red pin
    c.px(20, 18, cha[7])   # yellow pin
    c.px(16, 19, red[3])   # red pin
    c.px(12, 12, blu[3])   # blue checkpoint magnet
    c.px(25, 13, blu[3])   # blue checkpoint magnet
    # Tactical dark blockade arrows pointing toward perimeter
    c.line(11, 17, 13, 17, ink[1])
    c.line(25, 17, 23, 17, ink[1])

    # Four corner magnets holding the district map
    for mx, my, mcol in ((8, 9, blu[3]), (28, 9, blu[3]), (8, 27, red[3]), (28, 27, blu[3])):
        c.px(mx, my, mcol)

    # 2) Right Briefing Column: Biohazard Notice, Infected Photo & Outbreak Chart (x=30..40)
    # Top: Yellow Biohazard Warning Card (x=30..39, y=9..14)
    c.rect(30, 9, 39, 14, cha[7])
    c.hline(30, 39, 9, red[3])
    c.px(34, 11, ink[0])  # biohazard trefoil symbol
    c.px(33, 12, ink[0])
    c.px(35, 12, ink[0])
    c.px(37, 11, ink[1])
    c.px(37, 13, ink[1])

    # Middle: Pinned dark CCTV / Subject Zero Polaroid + pink alert note (y=16..21)
    c.rect(30, 16, 35, 21, wht[6])
    c.rect(31, 17, 34, 19, gls[1])
    c.px(32, 18, gls[4])  # eerie silhouette glint
    c.px(32, 16, red[3])  # red thumbtack
    c.rect(36, 17, 39, 20, pnk[4])
    c.hline(37, 38, 18, red[2])

    # Bottom: Escalating Red Infection Bar Chart (x=30..39, y=23..28)
    c.rect(30, 23, 39, 28, wht[6])
    c.hline(30, 39, 23, nav[3])
    c.px(31, 27, blu[3])
    c.vline(33, 26, 27, cha[6])
    c.vline(35, 25, 27, red[4])
    c.vline(37, 24, 27, mapl[3])  # spiking red outbreak bar!

    return c


# ---------------------------------------------------------------------------
# 9. oz-w02-pol-cell — 48x48px (3x3, Class A)
# 지구대 임시 유치장 철창 칸막이 — Heavy painted steel holding-cell bar
# partition with bolted wooden bench.
# ---------------------------------------------------------------------------
def make_pol_cell() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    con = R["concrete"]
    pav = R["pavement"]
    ced = R["cedar"]
    flw = R["floorwood"]
    wod = R["wood"]
    nav = R["navy"]
    cha = R["cha"]
    mapl = R["maple"]
    wht = R["white"]

    # Grounded contact shadow beneath cell curb & left 3/4 return wall
    c.rect(4, 42, 44, 45, ink[0])
    c.hline(6, 42, 46, kur[0])

    # --- 1) Interior of Holding Cell (drawn FIRST behind the foreground bars!) ---
    # Dark recessed concrete holding-cell floor pad (x=6..42, y=31..40)
    c.rect(6, 31, 42, 40, pav[0])
    c.rect(7, 32, 41, 39, pav[1])
    for fx in range(10, 40, 8):
        c.px(fx, 36, pav[2])

    # Left 3/4 Side-Return Steel Wing Wall giving true architectural depth (x=4..10, y=5..42)
    c.rect(4, 5, 10, 42, ink[0])
    c.rect(5, 6, 9, 39, til[2])
    c.vline(5, 6, 39, til[4])

    # Bolted Wooden Detainee Bench ("유치장 나무 벤치") set back inside cell (x=9..40, y=24..35)
    # Heavy steel L-legs bolted to cell floor (x=13, 25, 36)
    for lx in (13, 25, 36):
        c.rect(lx, 29, lx + 2, 35, ink[0])
        c.vline(lx + 1, 29, 34, stl[2])
    # Cast shadow directly under wooden bench on cell floor
    c.rect(10, 33, 39, 35, ink[0])

    # 3/4 Hardwood Plank Seat Top Plane (x=9..40, y=24..29)
    c.rect(9, 24, 40, 29, wod[0])
    # Rear wooden slat (y=25..26) & front wooden slat (y=27..28)
    c.hline(10, 39, 25, ced[5])
    c.hline(10, 39, 26, flw[4])
    c.hline(10, 39, 27, ced[4])
    c.hline(10, 39, 28, flw[2])  # front plank vertical thickness
    # Wood grain & carriage bolts along bench
    for bx in (14, 26, 37):
        c.px(bx, 25, stl[4])
        c.px(bx, 27, stl[3])
    c.hline(19, 23, 26, flw[3])
    c.hline(30, 35, 26, flw[3])

    # Crumpled grey-blue detainee blanket on left end of bench (x=10..17, y=23..28)
    c.rect(10, 23, 17, 28, ink[0])
    c.rect(11, 24, 16, 26, til[4])
    c.hline(11, 15, 24, til[5])
    c.hline(11, 16, 27, til[2])

    # Subtle K-occult quarantine dread: dark dried crimson stain on right bench & cell floor
    c.rect(32, 27, 34, 28, mapl[2])
    c.px(33, 26, mapl[3])
    c.px(33, 36, mapl[1])
    c.px(34, 37, mapl[2])

    # --- 2) Foreground Heavy Painted Steel Holding-Cell Bar Partition (x=4..43, y=4..43) ---
    # Anchored Concrete & Steel Floor Curb Sill (x=4..43, y=38..43)
    c.rect(4, 38, 43, 43, ink[0])
    c.hline(5, 42, 39, con[5])  # 3/4 top concrete sill
    c.hline(5, 42, 40, con[4])
    c.hline(5, 42, 41, con[2])  # front vertical curb face
    c.hline(5, 42, 42, con[1])
    for ax in (9, 19, 31, 40):
        c.px(ax, 41, stl[4])    # expansion anchor bolts

    # Outer Left & Right Heavy Painted Steel Pillars (x=4..7 & x=40..43, y=4..39)
    for px_p in (4, 40):
        c.rect(px_p, 4, px_p + 3, 39, ink[0])
        c.vline(px_p + 1, 5, 38, til[4])
        c.vline(px_p + 2, 5, 38, til[2])

    # Top Heavy Steel I-Beam Header & Sliding Door Track (x=4..43, y=4..9)
    c.rect(4, 4, 43, 9, ink[0])
    c.hline(5, 42, 5, til[6])  # bright 3/4 top flange plane
    c.hline(5, 42, 6, til[4])
    c.hline(5, 42, 7, til[3])  # front steel beam face
    c.hline(5, 42, 8, til[1])
    # Sliding cell door roller hangers on right half of header (x=27, 38)
    c.rect(27, 6, 28, 8, stl[5])
    c.rect(37, 6, 38, 8, stl[5])
    # Small Navy "보호실 / CELL" ID plate on top header (x=13..21, y=6..8)
    c.rect(13, 6, 21, 8, nav[2])
    for lx in (14, 16, 18, 20):
        c.px(lx, 7, wht[6])

    # Sliding Cell Door Vertical Frame Stile (x=25..26, y=9..39)
    c.vline(25, 9, 38, til[4])
    c.vline(26, 9, 38, ink[0])

    # Vertical Painted Steel Prison Bars (2px crisp bars spaced every 4px -> clear 2px gaps!)
    for bx in (11, 15, 19, 23, 29, 33, 37):
        c.vline(bx, 9, 38, til[4])      # lit left bar edge
        c.vline(bx + 1, 9, 38, ink[0])  # dark shaded right edge
        c.px(bx, 10, til[5])            # upper bar sheen

    # Mid-Height Horizontal Steel Flat Crossbar (x=7..40, y=21..22)
    c.hline(7, 40, 21, til[5])
    c.hline(7, 40, 22, ink[0])

    # Heavy Armored Prison Deadbolt Lock Box & Food/Cuff Hatch (x=23..30, y=19..25)
    c.rect(23, 19, 30, 25, ink[0])
    c.rect(24, 20, 29, 24, stl[3])
    c.hline(24, 29, 20, stl[5])
    # Brass prison deadbolt keyhole escutcheon & heavy drop-handle
    c.rect(25, 21, 26, 23, cha[7])
    c.px(25, 22, ink[0])  # keyhole slot
    c.vline(28, 21, 23, stl[6])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w02-pol-line — 64x16px (4x1, Class C, decal)
# 경찰 폴리스라인·아스팔트 정지선(바닥) — Walkable yellow-and-black painted
# road stop-line with fallen police tape.
# ---------------------------------------------------------------------------
def make_pol_line() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    pav = R["pavement"]
    cha = R["cha"]
    wht = R["white"]
    nav = R["navy"]
    mapl = R["maple"]

    # Organic jagged walkable asphalt road patch silhouette (flat Class C decal, no vertical drop shadow)
    for y in range(2, 14):
        # Irregular chipped left/right edges so decal blends naturally into asphalt tiles
        x_left = 1 + ((y * 3 + 1) % 3)
        x_right = 62 - ((y * 5 + 2) % 3)
        for x in range(x_left, x_right + 1):
            # Top & bottom feathered pixel cutouts
            if y == 2 and (x % 5 in (0, 2)):
                continue
            if y == 13 and (x % 4 == 1):
                continue
            # Textured tarmac/asphalt aggregate noise
            hval = (x * 17 + y * 31) % 11
            if hval == 0:
                col = asp[4]
            elif hval in (1, 2):
                col = tar[3]
            elif hval in (3, 4, 5):
                col = asp[2]
            else:
                col = asp[1]
            c.px(x, y, col)

    # Dark hairline asphalt cracks snaking across road surface
    c.line(15, 3, 21, 8, asp[0])
    c.line(21, 8, 25, 12, ink[0])
    c.line(45, 2, 49, 7, asp[0])
    c.line(49, 7, 47, 12, ink[0])

    # --- Painted Road Stop-Line ("정지선"): Weathered White Stop Bar + Yellow-Black Hazard Strip ---
    # Upper chipped white road-paint stop line (y=4..5, x=4..59)
    for x in range(4, 60):
        # Tire-track wear zones around x=14..18 and x=43..48
        worn = (14 <= x <= 18 and x % 2 == 0) or (43 <= x <= 48 and x % 2 == 1) or (x % 13 == 0)
        if not worn:
            c.px(x, 4, wht[5] if x % 3 != 0 else wht[4])
            c.px(x, 5, wht[4] if x % 4 != 0 else pav[4])

    # Lower painted yellow-and-black diagonal checkpoint hazard road band (y=7..9, x=4..59)
    for y in range(7, 10):
        for x in range(4, 60):
            if (15 <= x <= 17 and y == 8) or (45 <= x <= 47 and y == 8):
                continue  # tire scuff wear showing asphalt underneath
            is_yellow = (((x + (y - 7)) // 4) % 2) == 0
            if is_yellow:
                col = cha[7] if y == 7 else cha[6]
            else:
                col = kur[1] if y < 9 else asp[0]
            c.px(x, y, col)

    # --- Fallen & Torn Yellow Korean "POLICE LINE 출입통제" Plastic Tape Ribbons ---
    # Ribbon 1: Snapped shorter yellow police-tape strip on upper-left asphalt (x=7..23, y=2..5)
    for dx, tx in enumerate(range(7, 24)):
        ty = 2 + (1 if 12 <= tx <= 18 else 0) + (1 if tx >= 20 else 0)
        c.px(tx, ty, cha[7])
        c.px(tx, ty + 1, cha[6] if dx % 2 == 1 else nav[1])  # dark POLICE text ticks
    c.px(6, 3, cha[5])  # curled torn end

    # Ribbon 2: Long crumpled yellow-and-black "POLICE LINE" tape draped diagonally across stop-line
    for x in range(5, 59):
        # Gentle organic wave across y=6..12
        wave = int(round(9.5 + 2.2 * math.sin((x - 5) / 7.5)))
        y0 = max(2, min(12, wave))
        c.px(x, y0, cha[7])
        # Repeating dark "POLICE / 출입통제" lettering & hazard ticks along ribbon center
        if x % 3 != 0:
            c.px(x, y0 + 1, kur[0] if x % 2 == 0 else cha[6])
        else:
            c.px(x, y0 + 1, cha[7])
        # Subtle ribbon fold shadow edge
        if x % 5 in (1, 2) and y0 + 2 <= 13:
            c.px(x, y0 + 2, ink[0])

    # Twisted/fluttering torn tape tail on right (x=58..61, y=7..9)
    c.px(59, 7, cha[7])
    c.px(60, 8, cha[6])
    c.px(61, 8, cha[5])

    # Subtle K-occult quarantine aftermath: dried crimson splatter & spent brass casing on asphalt
    c.px(28, 11, mapl[2])
    c.px(29, 12, mapl[1])
    c.px(30, 11, mapl[3])
    # Spent 5.56mm brass shell casing glint at (37, 12)
    c.px(37, 12, cha[7])
    c.px(38, 12, cha[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w02-pol-desk", 4, 2, "Class A", make_pol_desk),
    ("oz-w02-pol-gun", 3, 3, "Class A", make_pol_gun),
    ("oz-w02-pol-sand", 4, 2, "Class A", make_pol_sand),
    ("oz-w02-pol-gate", 3, 2, "Class A", make_pol_gate),
    ("oz-w02-pol-rad", 3, 2, "Class A", make_pol_rad),
    ("oz-w02-pol-ammo", 2, 2, "Class A", make_pol_ammo),
    ("oz-w02-pol-light", 2, 3, "Class A", make_pol_light),
    ("oz-w02-pol-board", 3, 3, "Class A", make_pol_board),
    ("oz-w02-pol-cell", 3, 3, "Class A", make_pol_cell),
    ("oz-w02-pol-line", 4, 1, "Class C (decal)", make_pol_line),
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
    cell_w, cell_h = 300, 340
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz02_hospital_school_quarantine - Batch oz02_b04 Police & Military Checkpoint (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(27, 32, 43, 255), outline=(62, 72, 92, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 59, 74, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 100, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 100, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(92, 104, 128, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 45, 58, 255), outline=(94, 106, 130, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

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
