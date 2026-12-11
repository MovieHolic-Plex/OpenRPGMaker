#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Occult Zombie batch oz01_b04.

World: occult_zombie / Wave: oz01_shaman_alley_market_subway / Batch: oz01_b04
Title: 지하철역 승강장·개찰구·비상 대피소 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic K-occult / urban zombie RPG top-down (visible top plane + front vertical face)
"""
from __future__ import annotations

import json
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
# 1. oz-w01-sub-gate — 48x32px (3x2, Class A)
# 적색 정지등 켜진 지하철 자동 개찰구 — Row of metallic Seoul-style subway
# turnstiles glowing red with emergency warning light.
# ---------------------------------------------------------------------------
def make_sub_gate() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]
    asp = R["asphalt"]

    # Ground contact shadow pads & floor threshold mats under 3 pedestals + lanes
    c.rect(2, 27, 45, 29, kur[0])
    c.hline(4, 43, 30, ink[1])
    # Rubberized lane floor threshold plates between pedestals
    c.rect(12, 23, 19, 27, asp[1])
    c.hline(12, 19, 24, asp[2])
    c.rect(28, 23, 35, 27, asp[1])
    c.hline(28, 35, 24, asp[2])
    # Faint blood scuff on left lane mat
    c.px(15, 25, mapl[1])
    c.px(16, 26, mapl[2])
    c.px(17, 26, mapl[0])

    # --- Closed / Jammed Emergency Red Acrylic Barrier Flaps across both lanes ---
    # Lane 1 (x=12..19, y=13..23): Twin symmetric locked red-tinted acrylic paddles
    c.rect(12, 13, 15, 23, red[0])
    c.rect(16, 13, 19, 23, red[0])
    c.rect(12, 14, 14, 22, red[2])
    c.rect(17, 14, 19, 22, red[2])
    # Edge glow & diagonal glass sheen on locked paddles
    c.vline(14, 14, 22, red[4])
    c.vline(17, 14, 22, red[4])
    c.hline(12, 14, 14, red[5])
    c.hline(17, 19, 14, red[5])
    c.line(12, 19, 14, 16, gls[5])
    c.line(17, 20, 19, 17, gls[5])

    # Lane 2 (x=28..35, y=13..23): Left flap closed, right flap forced/cracked slightly ajar
    c.rect(28, 13, 31, 23, red[0])
    c.rect(28, 14, 30, 22, red[2])
    c.vline(30, 14, 22, red[4])
    c.hline(28, 30, 14, red[5])
    # Right flap forced back & cracked diagonally
    c.rect(32, 12, 35, 21, red[0])
    c.rect(33, 13, 35, 20, red[1])
    c.vline(33, 13, 20, red[3])
    c.line(33, 14, 35, 18, whi[5])  # stress fracture on acrylic paddle
    c.px(34, 15, gls[6])

    # --- Three Brushed-Stainless Turnstile Island Pedestals (x=3..11, 20..27, 36..44) ---
    pedestals = [(3, 11, False), (20, 27, True), (36, 44, False)]
    for x0, x1, has_blood in pedestals:
        # Outer dark silhouette with rounded front/back corners
        c.rect(x0, 5, x1, 28, ink[0])
        c.px(x0, 5, None)
        c.px(x1, 5, None)
        c.px(x0, 28, None)
        c.px(x1, 28, None)

        # 1) 3/4 Top Stainless Deck Plane (y=6..14)
        c.rect(x0 + 1, 6, x1 - 1, 14, stl[4])
        c.hline(x0 + 1, x1 - 1, 6, cwh[4])   # back-top rim highlight
        c.vline(x0 + 1, 7, 13, stl[6])       # left top-bevel specular edge
        c.vline(x1 - 1, 7, 13, stl[3])       # right top-bevel shade
        c.hline(x0 + 1, x1 - 1, 14, cwh[5])  # crisp front-nose horizon ridge

        # Back-top Emergency Red Warning Beacon Pole/Dome (y=3..7)
        mx = (x0 + x1) // 2
        c.rect(mx - 1, 3, mx + 1, 6, red[0])
        c.rect(mx - 1, 4, mx + 1, 5, red[3])
        c.px(mx, 4, whi[6])       # hot strobe core
        c.px(mx - 1, 4, red[5])
        c.px(mx, 3, red[4])
        # Subtle red emergency bounce-light cast onto steel deck around beacon
        c.hline(mx - 2, mx + 2, 7, red[3])
        c.px(mx, 8, red[4])

        # Slanted T-Money / RFID Card Reader Pad near front of top deck (y=10..13)
        c.rect(x0 + 2, 10, x1 - 2, 13, kur[1])
        c.frame(x0 + 2, 10, x1 - 2, 13, kur[2])
        # Glowing red card-error ring on RFID pad
        c.px(mx - 1, 11, red[4])
        c.px(mx, 11, red[5])
        c.px(mx + 1, 11, red[3])
        c.px(mx, 12, red[4])

        # 2) Front Vertical Rounded Stainless Nose Face (y=15..27)
        for y in range(15, 26):
            c.px(x0 + 1, y, stl[5])
            for xx in range(x0 + 2, x1 - 1):
                c.px(xx, y, stl[3] if xx <= mx else ibu[3])
            c.px(x1 - 1, y, stl[1])

        # Recessed Black Acrylic LED Status Screen (y=16..22) with glowing Red 'X' Stop Cross
        c.rect(x0 + 2, 16, x1 - 2, 22, kur[0])
        # Red LED 'X' stop indicator
        c.px(mx - 1, 18, red[4])
        c.px(mx + 1, 18, red[4])
        c.px(mx, 19, whi[6])
        c.px(mx - 1, 19, red[3])
        c.px(mx + 1, 19, red[3])
        c.px(mx - 1, 20, red[5])
        c.px(mx + 1, 20, red[5])

        # Lower dark recessed stainless kick-plinth (y=26..27)
        c.hline(x0 + 1, x1 - 1, 26, kur[2])
        c.hline(x0 + 1, x1 - 1, 27, kur[1])

        # Smudged bloody handprint & drip on center pedestal
        if has_blood:
            c.px(x1 - 2, 12, mapl[2])
            c.px(x1 - 1, 13, mapl[3])
            c.px(x1 - 1, 14, mapl[2])
            c.px(x1 - 1, 15, mapl[1])
            c.px(x1 - 2, 15, mapl[2])
            c.px(x1 - 1, 16, mapl[1])

    return c


# ---------------------------------------------------------------------------
# 2. oz-w01-sub-tkt — 32x48px (2x3, Class A)
# 지하철 일회용 교통카드 발매·충전기 — Blue-and-steel subway ticket vending
# kiosk with dark cracked touchscreen.
# ---------------------------------------------------------------------------
def make_sub_tkt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    red = R["red"]
    cha = R["cha"]
    mapl = R["maple"]
    tea = R["teal"]

    # Ground contact shadow
    c.rect(3, 43, 28, 45, kur[0])
    c.hline(5, 26, 46, ink[1])

    # Outer kiosk cabinet silhouette (x=4..27, y=4..44)
    c.rect(4, 4, 27, 44, ink[0])
    c.px(4, 4, None)
    c.px(27, 4, None)

    # --- 1) 3/4 Top Steel & Metro-Blue Hood Plane (y=5..10) ---
    c.rect(5, 5, 26, 10, blu[2])
    c.hline(5, 26, 5, blu[4])
    c.rect(7, 6, 24, 8, stl[4])
    c.hline(7, 24, 6, cwh[4])
    # Top ventilation louvers
    for vx in range(9, 23, 3):
        c.hline(vx, vx + 1, 7, stl[2])
    # Front visor lip of hood (y=10)
    c.hline(5, 26, 10, blu[5])

    # --- 2) Upper Seoul Metro Blue Header Fascia (y=11..14) ---
    c.rect(5, 11, 26, 14, blu[1])
    c.hline(6, 25, 11, blu[3])
    # Backlit pixel signage ("1회용 발매·교통카드 충전") + red fault indicator LED
    for tx in (7, 8, 10, 11, 12, 14, 15, 17, 18, 19, 21):
        c.px(tx, 12, whi[6] if tx < 15 else tea[5])
        c.px(tx, 13, cwh[3])
    c.rect(23, 12, 24, 13, red[4])
    c.px(23, 12, whi[6])

    # Side vertical Metro-Blue pilasters framing recessed console (x=5..6 and x=25..26, y=15..42)
    c.rect(5, 15, 6, 42, blu[3])
    c.vline(5, 15, 42, blu[4])
    c.rect(25, 15, 26, 42, blu[1])
    c.vline(25, 15, 42, blu[2])

    # --- 3) Recessed Upper Console & Dark Cracked Touchscreen (x=7..24, y=15..27) ---
    c.rect(7, 15, 24, 27, ibu[2])
    c.hline(7, 24, 15, kur[1])  # hood overhang cast shadow
    # Overhead downlight LED bar flickering on left side
    c.hline(8, 14, 16, cwh[5])
    c.hline(15, 23, 16, ibu[3])

    # Dark Touchscreen Bezel & Glass (x=8..21, y=17..26)
    c.rect(8, 17, 21, 26, kur[0])
    c.rect(9, 18, 20, 25, gls[0])
    # Faint crashed blue UI modal / red error banner on screen
    c.hline(10, 19, 19, blu[2])
    c.rect(11, 21, 18, 23, nav[1])
    c.hline(12, 17, 22, red[3])
    # Jagged spiderweb impact cracks radiating from (16, 21)
    c.px(16, 21, whi[6])
    c.line(16, 21, 11, 18, gls[6])
    c.line(16, 21, 19, 18, gls[5])
    c.line(16, 21, 20, 24, cwh[5])
    c.line(16, 21, 12, 25, gls[5])
    c.px(14, 22, gls[4])

    # Right side receipt slot & metallic call button beside screen (x=22..23)
    c.rect(22, 18, 23, 20, kur[1])
    c.px(22, 19, whi[5])  # jammed receipt paper corner
    c.px(22, 23, red[4])  # emergency intercom button
    c.px(22, 25, stl[4])

    # --- 4) Jutting 3/4 Payment Counter Shelf Ledge (x=5..26, y=28..32) ---
    c.rect(5, 28, 26, 32, ink[0])
    # Visible 3/4 horizontal shelf top (y=29..30)
    c.rect(6, 29, 25, 30, stl[5])
    c.hline(6, 25, 29, cwh[4])
    # Left: Bill acceptor slot with jammed red indicator
    c.hline(8, 11, 29, kur[0])
    c.px(7, 29, red[4])
    # Center: Coin drop slot
    c.px(14, 29, kur[0])
    c.px(14, 30, stl[2])
    # Right: T-Money RFID reload cradle pad (x=17..23, y=29..30)
    c.rect(17, 29, 23, 30, nav[1])
    c.hline(18, 22, 29, tea[4])  # glowing card cradle outline
    # Shelf front edge (y=31)
    c.hline(6, 25, 31, stl[2])

    # --- 5) Lower Brushed-Steel Cabinet & Ticket Return Scoop (x=7..24, y=33..43) ---
    c.rect(7, 33, 24, 42, stl[3])
    c.hline(7, 24, 33, kur[1])  # shadow under jutting shelf
    c.vline(7, 34, 42, stl[4])
    c.vline(24, 34, 42, stl[2])

    # Recessed Dispense / Change Return Trough (x=10..21, y=35..39)
    c.rect(10, 35, 21, 39, kur[0])
    c.hline(10, 21, 39, stl[4])  # lower stainless lip of trough
    c.rect(11, 36, 20, 38, kur[1])
    # Abandoned orange-yellow single-journey card sitting inside scoop
    c.rect(13, 37, 15, 38, cha[6])
    c.px(13, 37, cha[7])

    # Service lock cylinder & blood splatter on lower-left steel panel
    c.px(22, 37, kur[1])
    c.px(8, 39, mapl[2])
    c.px(9, 40, mapl[3])
    c.px(8, 41, mapl[1])
    c.px(10, 41, mapl[1])

    # Dark recessed steel base plinth (y=43)
    c.hline(5, 26, 43, kur[1])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w01-sub-scr — 64x48px (4x3, Class A)
# 금 간 지하철 승강장 스크린도어 벽체 — Partially jammed subway platform
# screen door with cracked tempered glass and hazard tape.
# ---------------------------------------------------------------------------
def make_sub_scr() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    red = R["red"]
    mapl = R["maple"]
    cha = R["cha"]
    aka = R["aka"]
    con = R["concrete"]

    # Ground contact shadow across 4-tile PSD safety curb
    c.rect(1, 44, 62, 45, kur[0])
    c.hline(3, 60, 46, ink[1])

    # Outer structural PSD frame (x=1..62, y=3..44)
    c.rect(1, 3, 62, 44, ink[0])

    # --- 1) 3/4 Top Structural Aluminum Header Beam (x=2..61, y=4..8) ---
    c.rect(2, 4, 61, 7, stl[4])
    c.hline(2, 61, 4, cwh[4])
    c.hline(2, 61, 5, stl[5])
    c.hline(2, 61, 7, cwh[5])  # crisp front-top horizon bevel
    # Expansion seams & top sensor boxes on header roof
    for sx in (17, 31, 46):
        c.vline(sx, 4, 7, stl[2])
    c.rect(28, 3, 35, 5, kur[2])
    c.hline(29, 34, 4, stl[5])

    # --- 2) Front Illuminated Header Transom & Seoul Metro Line 2 Strip (y=8..13) ---
    c.rect(2, 8, 61, 13, kur[1])
    # Iconic Line 2 Green Route Ribbon along y=9..10
    c.hline(2, 61, 9, grn[4])
    c.hline(2, 61, 10, grn[2])
    # Door Number Badge "3-2" on left-center (x=19..25, y=9..11)
    c.rect(19, 9, 25, 11, whi[6])
    c.px(20, 10, grn[2])
    c.px(22, 10, kur[1])
    c.px(24, 10, grn[2])
    # Center Flashing Red Door-Fault Indicator Beacon (x=30..33, y=9..12)
    c.rect(30, 9, 33, 12, red[1])
    c.rect(31, 10, 32, 11, red[4])
    c.px(31, 10, whi[6])
    c.px(29, 10, red[3])
    c.px(34, 10, red[3])
    # Right directional transfer glyph strip
    for tx in range(48, 58, 2):
        c.px(tx, 11, cwh[4])

    # --- 3) Platform Threshold Track Sill (x=2..61, y=41..43) ---
    c.rect(2, 41, 61, 43, con[2])
    c.hline(2, 61, 41, stl[4])
    c.hline(18, 45, 42, kur[0])  # dark sliding door floor groove

    # --- 4) Left & Right Fixed Tempered Glass Screen Panels (x=2..16 and x=47..61, y=14..40) ---
    for px0, px1, is_left in ((2, 16, True), (47, 61, False)):
        # Heavy vertical stainless mullions
        c.rect(px0, 14, px1, 40, stl[3])
        c.vline(px0, 14, 40, stl[5])
        c.vline(px1, 14, 40, stl[1])
        # Tempered dark glass interior window (px0+2 .. px1-2, y=15..39)
        c.rect(px0 + 2, 15, px1 - 2, 39, gls[0])
        c.rect(px0 + 3, 16, px1 - 3, 28, gls[1])
        # Stainless horizontal crash bar across mid-glass (y=29..31)
        c.rect(px0 + 1, 29, px1 - 1, 31, stl[4])
        c.hline(px0 + 1, px1 - 1, 29, cwh[4])
        c.hline(px0 + 1, px1 - 1, 31, stl[2])
        if is_left:
            # Faded backlit safety poster inside left panel + diagonal crack
            c.rect(5, 18, 13, 26, ibu[2])
            c.hline(6, 12, 19, grn[3])
            c.rect(6, 21, 12, 25, cwh[2])
            c.line(4, 16, 11, 24, gls[5])
        else:
            # Warning triangle decal & cracked lower pane on right fixed panel
            c.rect(52, 20, 56, 23, aka[5])
            c.px(54, 21, kur[0])
            c.px(54, 22, kur[0])
            c.line(50, 33, 58, 38, gls[5])
            c.px(54, 35, cwh[5])

    # --- 5) Center Jammed Sliding Double Doors (x=17..46, y=14..40) ---
    # Pitch-dark tunnel void behind jammed 6px center gap (x=29..34, y=14..41)
    c.rect(28, 14, 35, 41, ink[0])
    c.rect(29, 14, 34, 41, kur[0])
    # Eerie distant tunnel emergency rail glint deep inside gap
    c.vline(31, 36, 40, kur[2])
    c.px(32, 20, red[1])

    # Left Sliding Door Leaf (slid slightly left, x=17..28, y=14..40)
    c.rect(17, 14, 28, 40, stl[3])
    c.vline(17, 14, 40, stl[5])
    c.vline(28, 14, 40, kur[1])  # rubber leading-edge bumper seal
    c.rect(19, 16, 26, 38, gls[1])
    # Horizontal stainless waist bar + green manual emergency release handle
    c.rect(18, 29, 27, 31, stl[4])
    c.hline(18, 27, 29, cwh[4])
    c.rect(25, 26, 26, 29, grn[4])
    # Glass cracks on left door
    c.line(20, 18, 26, 25, gls[5])
    c.line(23, 21, 26, 19, cwh[5])

    # Right Sliding Door Leaf (jammed askew, x=35..46, y=14..40)
    c.rect(35, 14, 46, 40, stl[3])
    c.vline(35, 14, 40, kur[1])  # rubber bumper seal
    c.vline(36, 14, 40, stl[5])
    c.vline(46, 14, 40, stl[1])
    c.rect(37, 16, 44, 38, gls[1])
    c.rect(36, 29, 45, 31, stl[4])
    c.hline(36, 45, 29, cwh[4])
    # Heavy spiderweb shatter on right door glass (impact at 40, 22)
    c.px(40, 22, whi[6])
    c.line(40, 22, 37, 17, cwh[5])
    c.line(40, 22, 44, 18, gls[6])
    c.line(40, 22, 44, 27, gls[5])
    c.line(40, 22, 37, 26, gls[6])
    c.line(38, 33, 43, 37, gls[5])

    # Bloody hand-smear & vertical streaks clutching jammed center gap edge
    for bx, by, bcol in [
        (27, 23, mapl[3]), (28, 23, mapl[2]), (28, 24, mapl[3]), (27, 24, mapl[2]),
        (28, 25, mapl[1]), (28, 26, mapl[1]), (35, 25, mapl[3]), (36, 25, mapl[4]),
        (36, 26, mapl[2]), (36, 27, mapl[2]), (36, 28, mapl[1]), (37, 26, red[2]),
    ]:
        c.px(bx, by, bcol)

    # --- 6) Crisscrossing Yellow-and-Black Hazard Caution Tape across Jammed Doors ---
    def draw_hazard_tape(x_a: int, y_a: int, x_b: int, y_b: int) -> None:
        steps = max(abs(x_b - x_a), abs(y_b - y_a))
        for i in range(steps + 1):
            tx = int(round(x_a + (x_b - x_a) * i / steps))
            ty = int(round(y_a + (y_b - y_a) * i / steps))
            stripe_dark = ((tx + ty) // 2) % 2 == 0
            top_col = kur[1] if stripe_dark else cha[7]
            bot_col = ink[0] if stripe_dark else cha[5]
            c.px(tx, ty, top_col)
            c.px(tx, ty + 1, bot_col)

    draw_hazard_tape(16, 21, 47, 34)
    draw_hazard_tape(16, 35, 47, 23)

    return c


# ---------------------------------------------------------------------------
# 4. oz-w01-sub-mask — 32x48px (2x3, Class A)
# 비상 방독면·소화기 보관함(지하철) — Iconic Korean subway green-and-red
# emergency gas mask cabinet with smashed glass.
# ---------------------------------------------------------------------------
def make_sub_mask() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    grn = R["green"]
    tea = R["teal"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]
    cha = R["cha"]

    # Ground contact shadow + glittering broken glass shards in front
    c.rect(4, 43, 27, 45, kur[0])
    c.hline(6, 25, 46, ink[1])

    # Outer cabinet silhouette (x=5..26, y=4..44)
    c.rect(5, 4, 26, 44, ink[0])
    c.px(5, 4, None)
    c.px(26, 4, None)

    # --- 1) 3/4 Top Safety-Green Steel Roof Plane (y=5..9) ---
    c.rect(6, 5, 25, 9, grn[3])
    c.hline(6, 25, 5, grn[5])
    c.vline(6, 6, 9, grn[4])
    c.vline(25, 6, 9, grn[2])
    c.hline(6, 25, 9, tea[5])  # crisp front-top edge highlight
    # Top-right Emergency Red Dome Indicator Light (x=20..23, y=2..6)
    c.rect(20, 3, 23, 6, ink[0])
    c.rect(21, 3, 22, 5, red[4])
    c.px(21, 3, whi[6])
    c.hline(20, 23, 6, stl[4])

    # --- 2) Upper Green Emergency Gas Mask Locker (y=10..28) ---
    c.rect(6, 10, 25, 28, grn[2])
    c.vline(6, 10, 28, grn[4])
    c.vline(25, 10, 28, grn[1])

    # White & Green Korean "비상방독면" Header Strip (x=7..24, y=11..13)
    c.rect(7, 11, 24, 13, whi[5])
    c.rect(8, 11, 10, 13, grn[3])  # green safety cross badge
    c.px(9, 12, whi[6])
    for lx in (12, 13, 15, 16, 18, 19, 21, 22):
        c.px(lx, 12, grn[2])

    # Smashed Front Viewing Window Frame (x=8..23, y=15..26)
    c.frame(8, 15, 23, 26, stl[4])
    c.rect(9, 16, 22, 25, kur[0])  # dark hollow interior
    c.hline(9, 22, 21, stl[2])     # internal metal shelf divider

    # Inside Top Shelf (y=17..20): 2 remaining yellow/silver smoke-hood canister boxes, right slot looted!
    for bx in (10, 14):
        c.rect(bx, 17, bx + 2, 20, cha[6])
        c.hline(bx, bx + 2, 17, cha[7])
        c.px(bx + 1, 19, red[3])
    # Inside Lower Shelf (y=22..25): 1 upright box + 1 toppled silver vacuum pouch hanging out
    c.rect(10, 22, 12, 25, cha[5])
    c.hline(10, 12, 22, cha[7])
    c.rect(15, 23, 20, 25, cwh[3])
    c.hline(16, 19, 23, cwh[5])
    c.px(17, 24, tea[3])

    # Jagged Remaining Broken Glass Teeth clinging to window perimeter!
    glass_shards = [
        (9, 16, gls[6]), (10, 16, cwh[5]), (9, 17, gls[5]), (11, 16, gls[4]),
        (21, 16, gls[5]), (22, 16, gls[6]), (22, 17, cwh[5]), (22, 18, gls[4]),
        (9, 24, gls[4]), (9, 25, gls[6]), (10, 25, gls[5]),
        (20, 25, gls[5]), (21, 25, cwh[5]), (22, 25, gls[6]), (22, 24, gls[4]),
    ]
    for gx, gy, gcol in glass_shards:
        c.px(gx, gy, gcol)
    # Blood nick on broken right window edge + chrome latch
    c.px(23, 20, mapl[3])
    c.px(24, 20, stl[5])
    c.px(24, 21, mapl[2])

    # --- 3) Mid-Cabinet Divider Bar (y=29) ---
    c.hline(6, 25, 29, stl[4])
    c.px(6, 29, cwh[4])

    # --- 4) Lower Crimson-Red Fire Extinguisher Compartment (y=30..42) ---
    c.rect(6, 30, 25, 42, mapl[3])
    c.vline(6, 30, 42, mapl[5])
    c.vline(25, 30, 42, mapl[1])
    c.hline(7, 24, 30, red[4])

    # Inspection Window (x=9..22, y=32..40) showing 2 upright red ABC fire extinguishers
    c.frame(9, 32, 22, 40, stl[3])
    c.rect(10, 33, 21, 39, kur[0])
    for ex in (11, 17):
        # Red cylinder + brass/silver valve gauge + black hose
        c.rect(ex, 35, ex + 2, 39, red[3])
        c.vline(ex, 35, 39, red[4])
        c.px(ex + 1, 34, cwh[5])  # pressure gauge
        c.px(ex, 34, cha[6])
        c.vline(ex + 3, 35, 38, kur[2])  # discharge hose
    # Diagonal intact glass reflection on lower window
    c.line(10, 38, 14, 34, gls[5])

    # --- 5) Dark Plinth Base & Scattered Broken Glass Shards on Floor (y=43..46) ---
    c.hline(6, 25, 43, kur[1])
    for sx, sy, scol in [
        (8, 45, gls[6]), (11, 46, cwh[5]), (15, 45, gls[5]),
        (19, 46, gls[6]), (22, 45, cwh[4]), (14, 44, gls[4]),
    ]:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 5. oz-w01-sub-bnch — 48x16px (3x1, Class A)
# 승강장 스테인리스 벤치·버려진 배낭 — Cold metallic subway waiting bench
# with an abandoned dark backpack and flashlight.
# ---------------------------------------------------------------------------
def make_sub_bnch() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]
    nav = R["navy"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]

    # Ground contact shadow beneath bench legs & support beam
    c.hline(4, 43, 14, kur[0])
    c.hline(6, 41, 15, ink[1])

    # Continuous horizontal tubular steel under-frame beam (x=3..44, y=10..11)
    c.rect(3, 10, 44, 11, ink[0])
    c.hline(4, 43, 10, stl[3])

    # Three Bolted Stainless Pedestal Legs (left x=7..9, center x=23..24, right x=38..40)
    for lx in (7, 23, 38):
        c.rect(lx, 11, lx + 2, 14, ink[0])
        c.vline(lx + 1, 11, 13, stl[4])
        c.hline(lx, lx + 2, 14, stl[3])  # bolted floor flange

    # --- Four Individual Perforated Stainless Seat Shells (3/4 perspective) ---
    seat_xs = [(3, 12), (13, 22), (25, 34), (35, 44)]
    for sx0, sx1 in seat_xs:
        # Outer dark contour
        c.rect(sx0, 2, sx1, 10, ink[0])
        c.px(sx0, 2, None)
        c.px(sx1, 2, None)

        # Low curved stainless backrest rim (y=3..4)
        c.hline(sx0 + 1, sx1 - 1, 3, cwh[4])
        c.hline(sx0 + 1, sx1 - 1, 4, stl[4])

        # 3/4 Perforated Seat Pan (y=5..8)
        for yy in range(5, 9):
            for xx in range(sx0 + 1, sx1):
                base = stl[5] if xx < (sx0 + sx1) // 2 else ibu[5]
                if (xx + yy) % 2 == 0 and sx0 + 1 < xx < sx1 - 1 and 5 < yy < 8:
                    base = stl[2]  # micro-perforation holes
                c.px(xx, yy, base)

        # Curved front rolled thigh-edge of stainless seat (y=9..10)
        c.hline(sx0 + 1, sx1 - 1, 9, cwh[5])
        c.hline(sx0 + 1, sx1 - 1, 10, stl[2])

    # Center stainless armrest loops between seats
    for ax in (12, 23, 24, 34):
        c.vline(ax, 5, 10, kur[1])
        c.px(ax, 6, stl[5])
        c.px(ax, 7, stl[4])

    # --- Prop 1: Abandoned Survivor Backpack slumped on Seat #2 (x=13..22, y=1..13) ---
    c.rect(14, 1, 21, 10, ink[0])
    c.px(14, 1, None)
    c.px(21, 1, None)
    # 3/4 top dome & main cordura pack body
    c.hline(15, 20, 2, asp[4])
    c.rect(15, 3, 20, 9, asp[2])
    c.vline(15, 3, 8, asp[3])
    # Front zippered utility pocket (y=5..8) + high-vis orange survival tag
    c.rect(16, 5, 19, 8, nav[1])
    c.hline(16, 19, 5, stl[4])  # metallic zipper track
    c.px(19, 6, aka[6])         # reflective orange zipper pull
    c.px(16, 8, red[2])         # dried blood stain on pack corner
    # Dangling webbing shoulder strap hanging down over front seat lip (y=9..13)
    c.vline(15, 9, 13, ink[0])
    c.vline(16, 9, 12, asp[3])
    c.px(16, 13, stl[4])        # metal strap buckle

    # --- Prop 2: Dropped Tactical Flashlight on Seat #3-4 casting warm beam right ---
    # Warm flashlight light cone illuminating seat #4 pan (x=35..43, y=5..9)
    for bx in range(35, 43):
        c.px(bx, 7, cha[7] if bx < 39 else cha[6])
        if bx >= 36:
            c.px(bx, 6, cha[6] if bx < 40 else stl[6])
            c.px(bx, 8, cha[6] if bx < 40 else stl[5])
    # Cylindrical metal flashlight body on Seat #3 right edge (x=29..34, y=6..8)
    c.rect(29, 6, 34, 8, ink[0])
    c.hline(30, 33, 7, kur[3])
    c.px(31, 7, stl[5])
    c.px(34, 7, whi[6])  # glowing LED lens head

    return c


# ---------------------------------------------------------------------------
# 6. oz-w01-sub-sign — 48x32px (3x2, Class A)
# 비상등 켜진 지하철 노선도·출구 안내판 — Flickering backlit subway station
# directional sign pointing to exits and shelter.
# ---------------------------------------------------------------------------
def make_sub_sign() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    grn = R["green"]
    blu = R["blue"]
    nav = R["navy"]
    aka = R["aka"]
    cha = R["cha"]
    red = R["red"]
    mapl = R["maple"]
    gls = R["glass"]

    # Ground contact shadow beneath twin freestanding station sign pillars
    c.rect(3, 28, 44, 29, kur[0])
    c.hline(4, 10, 30, ink[1])
    c.hline(37, 43, 30, ink[1])

    # --- Twin Brushed-Steel Uprights & 3/4 Anchor Feet (x=4..7 and x=40..43) ---
    for px0 in (4, 40):
        # Flared 3/4 anchor foot (y=26..29)
        c.rect(px0 - 1, 26, px0 + 4, 29, ink[0])
        c.hline(px0, px0 + 3, 27, stl[5])
        c.hline(px0, px0 + 3, 28, stl[2])
        # Vertical square steel post (y=4..27)
        c.rect(px0, 4, px0 + 3, 27, ink[0])
        c.vline(px0 + 1, 5, 26, stl[5])
        c.vline(px0 + 2, 5, 26, ibu[3])

    # --- Main Sign Lightbox Housing (x=7..40, y=4..26) ---
    c.rect(7, 4, 40, 26, ink[0])

    # 1) 3/4 Top Aluminum Lightbox Canopy Plane (y=4..7)
    c.rect(8, 5, 39, 7, ibu[3])
    c.hline(8, 39, 5, stl[5])
    c.hline(8, 39, 7, cwh[4])  # crisp front-top edge

    # Twin Emergency Battery Backup Lamps mounted on top canopy (y=1..5)
    # Left battery spotlight: bright emergency white-amber glow
    c.rect(10, 1, 15, 5, ink[0])
    c.rect(11, 2, 14, 4, cha[7])
    c.px(12, 2, whi[6])
    c.px(13, 3, whi[6])
    # Right battery beacon: flickering emergency red warning strobe
    c.rect(33, 1, 37, 5, ink[0])
    c.rect(34, 2, 36, 4, red[4])
    c.px(35, 2, whi[6])
    c.px(32, 3, red[3])
    c.px(38, 3, red[3])

    # 2) Upper Black Seoul-Metro Directional Exit & Shelter Fascia (x=8..39, y=8..13)
    c.rect(8, 8, 39, 13, kur[0])
    # Yellow Square Exit Badge "↑ 4 출구" on left (x=9..13, y=9..12)
    c.rect(9, 9, 13, 12, cha[6])
    c.hline(9, 13, 9, cha[7])
    c.px(11, 10, kur[0])
    c.px(11, 11, kur[0])
    # Crisp white station/exit lettering in center
    for wx in (15, 16, 18, 19, 20, 22, 23, 25):
        c.px(wx, 10, whi[6])
        c.px(wx, 11, cwh[3])
    # Glowing Green Civil-Defense / Emergency Shelter Running-Man Sign on right (x=29..38, y=9..12)
    c.rect(29, 9, 38, 12, grn[3])
    c.hline(29, 38, 9, grn[4])
    c.px(31, 10, whi[6])  # running-man icon + arrow
    c.px(32, 11, whi[6])
    c.px(35, 10, grn[5])
    c.px(36, 10, whi[6])
    c.px(36, 11, whi[6])

    # Horizontal steel mullion divider (y=14)
    c.hline(8, 39, 14, stl[3])

    # 3) Lower Backlit Subway Route Map & Exit Area Guide (x=8..39, y=15..25)
    # Left panel (x=9..27, y=15..24): Backlit white route map with 1 flickering dim band
    for yy in range(15, 25):
        for xx in range(9, 28):
            # Flickering dying fluorescent tube shadow band around x=20..23
            bg = cwh[2] if 20 <= xx <= 23 else (whi[5] if xx < 16 else cwh[4])
            c.px(xx, yy, bg)

    # Colorful intersecting Seoul Metro transit lines on map
    # Line 2 Green loop/circle
    c.frame(12, 17, 22, 22, grn[3])
    # Line 1 Dark Blue diagonal/horizontal
    c.hline(10, 26, 19, blu[3])
    # Line 3 Orange diagonal
    c.line(11, 23, 24, 16, aka[5])
    # Transfer white nodes & glowing red "YOU ARE HERE" beacon dot
    for nx, ny in ((12, 19), (22, 19), (19, 19)):
        c.px(nx, ny, whi[6])
    c.rect(16, 18, 17, 19, red[4])
    c.px(16, 18, whi[6])

    # Vertical sub-frame divider at x=28
    c.vline(28, 15, 24, stl[2])

    # Right panel (x=29..38, y=15..24): Dark-mode local shelter/street map + cracked glass
    c.rect(29, 15, 38, 24, nav[0])
    c.hline(30, 37, 18, ibu[4])  # main road grid
    c.vline(33, 16, 23, ibu[4])
    c.rect(34, 19, 36, 21, grn[4])  # shelter zone marker
    # Cracked glass corner & blood smear along lower frame
    c.line(34, 24, 38, 20, gls[6])
    c.px(36, 23, cwh[5])
    c.hline(8, 39, 25, stl[3])
    c.px(25, 24, mapl[2])
    c.px(26, 25, mapl[3])
    c.px(27, 25, mapl[1])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w01-sub-lock — 48x48px (3x3, Class A)
# 지하철역 코인 물품보관함(일부 개방) — Bank of grey-and-yellow metro storage
# lockers with two doors forced ajar.
# ---------------------------------------------------------------------------
def make_sub_lock() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cha = R["cha"]
    yel = R["yellow"]
    gls = R["glass"]
    red = R["red"]
    mapl = R["maple"]
    asp = R["asphalt"]
    blu = R["blue"]

    # Ground contact shadow
    c.rect(2, 43, 45, 45, kur[0])
    c.hline(4, 43, 46, ink[1])

    # Main locker cabinet bank silhouette (x=2..44, y=4..44)
    c.rect(2, 4, 44, 44, ink[0])
    c.px(2, 4, None)
    c.px(44, 4, None)

    # --- 1) 3/4 Top Steel Cabinet Roof Plane (x=3..43, y=5..10) ---
    c.rect(3, 5, 43, 10, ibu[4])
    c.hline(3, 43, 5, ibu[6])
    c.vline(3, 6, 10, ibu[5])
    c.hline(3, 43, 10, cwh[4])  # crisp front-top horizon ridge
    # Column unit seam lines across top roof
    for sx in (13, 22, 33):
        c.vline(sx, 5, 9, ibu[2])
    # Forgotten dusty parcel/newspaper flat on top-left roof
    c.rect(6, 6, 11, 8, yel[3])
    c.hline(6, 10, 6, yel[5])

    # Cabinet outer face frame & dark recessed plinth (y=11..43)
    c.rect(3, 11, 43, 41, kur[2])
    c.rect(3, 42, 43, 43, kur[1])

    def draw_closed_door(x0: int, y0: int, x1: int, y1: int, is_yellow: bool) -> None:
        if is_yellow:
            fill, hi, sh = cha[6], cha[7], cha[4]
        else:
            fill, hi, sh = ibu[5], ibu[6], ibu[3]
        c.rect(x0, y0, x1, y1, fill)
        c.hline(x0, x1, y0, hi)
        c.vline(x0, y0, y1, hi)
        c.hline(x0, x1, y1, sh)
        c.vline(x1, y0, y1, sh)
        # Number tag plate (top-left) + recessed electronic latch handle (right)
        c.rect(x0 + 1, y0 + 1, x0 + 2, y0 + 1, whi[5])
        hy = (y0 + y1) // 2
        c.vline(x1 - 1, hy - 1, hy + 1, kur[1])
        # Louver vents near top
        if (y1 - y0) >= 8:
            c.hline(x0 + 2, x1 - 2, y0 + 3, sh)

    # --- Column 1 (x=4..12): 3 Stacked Small Lockers (Grey / Yellow / Grey) ---
    draw_closed_door(4, 12, 12, 20, is_yellow=False)
    draw_closed_door(4, 22, 12, 30, is_yellow=True)
    draw_closed_door(4, 32, 12, 41, is_yellow=False)

    # --- Column 2 (x=14..21): Master Smart Payment Console + Top/Bottom Lockers ---
    draw_closed_door(14, 12, 21, 18, is_yellow=True)
    # Recessed Digital Touchscreen & Card/Coin Console (y=19..31)
    c.rect(14, 19, 21, 31, kur[0])
    c.rect(15, 20, 20, 22, blu[2])     # Seoul Metro console header
    c.rect(15, 23, 20, 27, gls[2])     # backlit LCD screen
    c.hline(16, 19, 24, gls[5])
    c.px(15, 29, red[4])               # status LED
    c.px(17, 29, stl[5])               # keypad
    c.px(18, 29, stl[4])
    c.px(19, 29, cha[6])               # coin/card reader
    draw_closed_door(14, 32, 21, 41, is_yellow=False)

    # --- Column 3 (x=23..32): 3 Medium Lockers — Middle Yellow Door FORCED AJAR! ---
    draw_closed_door(23, 12, 32, 20, is_yellow=False)
    draw_closed_door(23, 32, 32, 41, is_yellow=True)

    # Open cavity of middle locker (x=23..32, y=21..31)
    c.rect(23, 21, 32, 31, ink[0])
    c.rect(24, 22, 30, 30, kur[0])
    c.hline(24, 30, 30, kur[2])  # interior steel shelf floor
    # White first-aid / emergency ration pouch inside dark cavity
    c.rect(25, 27, 28, 29, whi[5])
    c.px(26, 28, red[4])
    # Pry-bar dent marks on left jamb
    c.px(23, 25, stl[6])
    c.px(23, 26, stl[5])
    # Forced-Ajar Yellow Door Leaf swinging forward-outward on right hinges (x=29..34, y=20..32)
    c.rect(29, 20, 34, 32, ink[0])
    c.rect(30, 21, 33, 31, cha[6])
    c.vline(30, 21, 31, cha[7])  # lit exposed latch edge jutting toward viewer!
    c.vline(33, 21, 31, cha[4])
    c.px(30, 26, stl[5])         # bent steel locking bolt

    # --- Column 4 (x=34..42): 2 Tall Luggage Lockers — Bottom Grey Door FORCED AJAR! ---
    draw_closed_door(34, 12, 42, 26, is_yellow=True)
    # Blood smear on upper yellow locker door
    c.px(38, 17, mapl[3])
    c.px(39, 18, mapl[2])
    c.px(39, 19, mapl[1])
    c.px(39, 20, mapl[1])

    # Open cavity of bottom luggage locker (x=34..42, y=28..41)
    c.rect(34, 28, 42, 41, ink[0])
    c.rect(35, 29, 40, 40, kur[0])
    c.hline(35, 40, 40, kur[2])
    # Dark duffel bag & dangling strap spilling out over bottom sill
    c.rect(36, 36, 39, 39, asp[2])
    c.px(37, 36, asp[4])
    c.vline(37, 40, 43, mapl[2])  # bloodied strap hanging onto plinth

    # Forced-Ajar Tall Grey Door Leaf projecting forward at right edge (x=40..46, y=27..43)
    c.rect(40, 27, 46, 43, ink[0])
    c.rect(41, 28, 45, 42, ibu[5])
    c.vline(41, 28, 42, cwh[4])  # bright jutting front door edge
    c.vline(45, 28, 42, ibu[3])
    c.px(41, 34, stl[6])         # protruding twisted lock tongue

    return c


# ---------------------------------------------------------------------------
# 8. oz-w01-sub-car — 80x48px (5x3, Class A)
# 탈선 정지한 지하철 전동차 출입문 섹션 — Weathered stainless subway train
# side with dark blood-streaked windows and open door.
# ---------------------------------------------------------------------------
def make_sub_car() -> Canvas:
    c = Canvas(5, 3)  # 80x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    blu = R["blue"]
    red = R["red"]
    mapl = R["maple"]
    brk = R["brick"]
    gls = R["glass"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Heavy undercarriage & rail bed shadow across 5-tile footprint
    c.rect(1, 44, 78, 46, kur[0])
    c.hline(3, 76, 47, ink[1])

    # --- 1) Undercarriage Bogie Wheels, Coil Springs & Air-Brake Piping (y=41..45) ---
    c.rect(2, 41, 77, 44, ink[0])
    c.hline(3, 76, 41, kur[2])
    # Left bogie assembly (x=6..24) & Right bogie assembly (x=55..73)
    for bx in (6, 55):
        c.rect(bx, 42, bx + 18, 44, asp[1])
        # Steel wheel rims & suspension coil
        c.rect(bx + 2, 42, bx + 6, 45, stl[2])
        c.hline(bx + 3, bx + 5, 44, stl[4])
        c.rect(bx + 12, 42, bx + 16, 45, stl[2])
        c.hline(bx + 13, bx + 15, 44, stl[4])
        c.rect(bx + 8, 42, bx + 10, 43, cha[3])  # rusty coil spring
    # Center under-chassis battery box & air pipes (x=31..48)
    c.rect(31, 42, 48, 44, kur[1])
    c.hline(33, 46, 43, stl[2])

    # --- 2) Main Train Carbody Silhouette (x=1..78, y=3..41) ---
    c.rect(1, 3, 78, 41, ink[0])
    c.px(1, 3, None)
    c.px(78, 3, None)

    # --- 3) 3/4 Rounded Corrugated Stainless Roof Plane (y=4..12) ---
    roof_rows = [
        (4, ibu[3]),
        (5, stl[4]),
        (6, ibu[2]),   # roof rib groove
        (7, stl[5]),
        (8, ibu[3]),   # roof rib groove
        (9, stl[6]),
        (10, cwh[4]),  # bright 3/4 roof-shoulder specular highlight!
        (11, stl[5]),
        (12, stl[3]),
    ]
    for ry, rcol in roof_rows:
        c.hline(2, 77, ry, rcol)
    # Weathering soot & grime streaks across roof ribs
    for gx in (8, 9, 43, 44, 45, 62, 63, 64):
        c.px(gx, 6, kur[2])
        c.px(gx + 1, 8, ibu[2])

    # Rooftop HVAC Air-Conditioning Pod (x=12..33, y=1..8) in 3/4 view!
    c.rect(12, 1, 33, 8, ink[0])
    c.px(12, 1, None)
    c.px(33, 1, None)
    c.rect(13, 2, 32, 5, ibu[5])
    c.hline(13, 32, 2, cwh[4])
    c.rect(13, 6, 32, 7, ibu[3])  # front vertical face of HVAC pod
    # Twin circular dark exhaust fan grilles on HVAC top plane
    for fx in (16, 25):
        c.rect(fx, 3, fx + 4, 4, kur[1])
        c.px(fx + 2, 3, stl[3])
        c.px(fx + 2, 4, kur[0])

    # --- 4) Upper Cant-Rail & Iconic Seoul Metro Blue/Red Line Stripe (y=13..15) ---
    c.hline(2, 77, 13, blu[4])
    c.hline(2, 77, 14, blu[2])
    c.hline(2, 77, 15, red[3])  # thin red accent pinstripe

    # --- 5) Main Corrugated Stainless Side Wall (y=16..40) ---
    for wy in range(16, 41):
        if wy < 31:
            wcol = stl[4] if wy % 4 != 0 else ibu[4]
        else:
            # Lower carbody horizontal fluting ribs (classic Korean stainless EMU!)
            mod = (wy - 31) % 3
            wcol = cwh[3] if mod == 0 else (stl[4] if mod == 1 else stl[2])
        c.hline(2, 77, wy, wcol)
        c.px(2, wy, stl[5])
        c.px(77, wy, stl[2])

    # Lower Mid-Waist Blue Metro Stripe Band along y=30..31 (interrupted by doorway)
    c.hline(2, 77, 30, blu[3])
    c.hline(2, 77, 31, blu[2])

    # LED Destination Roll-Sign Box above right window (x=55..67, y=16..18)
    c.rect(55, 16, 67, 18, kur[0])
    for lx in (57, 58, 60, 62, 63, 65):
        c.px(lx, 17, cha[7] if lx < 62 else red[4])

    # --- 6) Left & Right Wide Tinted Passenger Windows (x=5..24 and x=55..74, y=18..28) ---
    for wx0, wx1, is_left_win in ((5, 24, True), (55, 74, False)):
        # Rounded black rubber window gasket
        c.rect(wx0, 18, wx1, 28, kur[0])
        c.px(wx0, 18, stl[3])
        c.px(wx1, 18, stl[3])
        c.px(wx0, 28, stl[3])
        c.px(wx1, 28, stl[3])
        # Tinted interior glass + central vertical window divider
        c.rect(wx0 + 1, 19, wx1 - 1, 27, gls[0])
        c.hline(wx0 + 1, wx1 - 1, 19, ink[0])
        c.vline((wx0 + wx1) // 2, 19, 27, stl[2])
        # Subtle hanging subway hand-straps visible inside dark car!
        for hx in (wx0 + 4, wx0 + 8, wx0 + 13, wx0 + 16):
            c.px(hx, 20, ibu[3])
            c.px(hx, 21, cha[5])
        if is_left_win:
            # Smeared bloody handprint & vertical drips inside left passenger window!
            for bx, by, bcol in [
                (10, 21, mapl[3]), (11, 21, red[2]), (12, 21, mapl[3]),
                (10, 22, mapl[4]), (11, 22, mapl[3]), (12, 22, mapl[2]),
                (10, 23, mapl[2]), (11, 24, mapl[2]), (11, 25, mapl[1]),
                (11, 26, mapl[1]), (19, 23, brk[2]), (20, 24, mapl[2]), (20, 25, mapl[1]),
            ]:
                c.px(bx, by, bcol)
            # Diagonal glass reflection
            c.line(6, 26, 9, 22, gls[4])
        else:
            # Shattered impact star & cracks on right passenger window
            c.px(68, 23, whi[6])
            c.line(68, 23, 65, 20, gls[6])
            c.line(68, 23, 72, 20, gls[5])
            c.line(68, 23, 71, 26, cwh[5])
            c.line(68, 23, 66, 26, gls[4])
            c.line(57, 26, 61, 21, gls[3])

    # --- 7) Center Double Sliding Pocket Doors Jammed Half-Open (x=28..51, y=15..40) ---
    # Doorway frame pocket recess
    c.rect(28, 15, 51, 40, kur[0])

    # Left Sliding Door Leaf (partially retracted left: x=29..34, y=16..39)
    c.rect(29, 16, 34, 39, stl[3])
    c.vline(29, 16, 39, stl[5])
    c.vline(34, 16, 39, kur[1])  # rubber door-edge cushion
    c.rect(30, 18, 33, 28, gls[1])  # narrow door window
    c.hline(29, 33, 30, blu[3])
    c.hline(29, 33, 31, blu[2])

    # Right Sliding Door Leaf (jammed partially open right: x=45..50, y=16..39)
    c.rect(45, 16, 50, 39, stl[3])
    c.vline(45, 16, 39, kur[1])  # rubber door-edge cushion
    c.vline(46, 16, 39, stl[5])
    c.vline(50, 16, 39, stl[2])
    c.rect(46, 18, 49, 28, gls[1])  # narrow door window with crack
    c.line(46, 25, 49, 21, gls[5])
    c.hline(46, 50, 30, blu[3])
    c.hline(46, 50, 31, blu[2])

    # Open 10px Dark Train Interior Gap (x=35..44, y=16..39)
    c.rect(35, 16, 44, 39, ink[0])
    c.rect(36, 16, 43, 36, kur[0])
    # Dim vertical stainless center grab-pole & hanging hand-ring inside train car
    c.vline(39, 17, 36, stl[2])
    c.vline(38, 20, 34, stl[3])
    c.px(41, 18, ibu[3])
    c.px(41, 19, cha[6])
    # Interior car floor & grooved aluminum door threshold sill (y=37..40)
    c.rect(35, 37, 44, 38, asp[2])
    c.hline(29, 50, 39, stl[5])
    c.hline(29, 50, 40, stl[3])

    # Bloody drag trail spilling out of open train doorway down the exterior step!
    for dx, dy, dcol in [
        (39, 37, mapl[2]), (40, 37, mapl[3]), (38, 38, mapl[3]), (39, 38, red[2]),
        (38, 39, mapl[3]), (39, 39, mapl[2]), (38, 40, mapl[2]), (40, 40, mapl[1]),
        (37, 41, mapl[1]), (22, 34, mapl[1]), (23, 35, mapl[2]), (53, 36, brk[1]),
    ]:
        c.px(dx, dy, dcol)

    return c


# ---------------------------------------------------------------------------
# 9. oz-w01-sub-hyd — 32x48px (2x3, Class A)
# 지하철 옥내 소화전·비상벨 박스 — Red steel wall fire-hose cabinet with
# flashing emergency alarm strobe.
# ---------------------------------------------------------------------------
def make_sub_hyd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    whi = R["white"]
    red = R["red"]
    mapl = R["maple"]
    crm = R["cream"]
    cha = R["cha"]
    gls = R["glass"]

    # Ground contact shadow
    c.rect(4, 43, 27, 45, kur[0])
    c.hline(6, 25, 46, ink[1])

    # --- 1) Flashing Red Emergency Alarm Strobe Beacon mounted on Top (x=12..19, y=1..7) ---
    # Subtle atmospheric red glow halo pixels around beacon dome (strictly binary alpha!)
    c.rect(12, 2, 19, 7, ink[0])
    c.px(12, 2, None)
    c.px(19, 2, None)
    c.rect(13, 3, 18, 5, red[4])
    c.rect(14, 3, 17, 4, red[5])
    c.px(15, 3, whi[6])  # blinding strobe core
    c.px(16, 3, whi[6])
    c.px(15, 4, whi[5])
    # Chrome mounting collar ring at y=6
    c.hline(13, 18, 6, cwh[4])

    # --- 2) Main Crimson-Red Steel Hydrant Cabinet Silhouette (x=5..26, y=6..44) ---
    c.rect(5, 6, 26, 44, ink[0])
    c.px(5, 6, None)
    c.px(26, 6, None)

    # 3/4 Top Red-Enameled Steel Roof Plane (y=7..10)
    c.rect(6, 7, 25, 10, mapl[4])
    c.hline(6, 25, 7, red[4])
    c.vline(6, 7, 10, red[4])
    # Bright strobe light reflected on cabinet top roof around dome
    c.hline(12, 19, 8, red[5])
    c.hline(6, 25, 10, red[5])  # crisp front-top horizon bevel

    # Outer Red Steel Cabinet Front Body (x=6..25, y=11..42)
    c.rect(6, 11, 25, 42, mapl[3])
    c.vline(6, 11, 42, red[4])   # lit left front edge
    c.vline(25, 11, 42, mapl[1]) # shaded right front edge

    # --- 3) Upper Stainless Fire-Alarm Bell & Transmitter Plate (x=8..23, y=12..19) ---
    c.rect(8, 12, 23, 19, kur[1])
    c.rect(9, 13, 22, 18, stl[4])
    c.hline(9, 22, 13, cwh[4])
    # Left: Round manual break-glass alarm push-button (발신기)
    c.rect(10, 14, 13, 17, red[2])
    c.rect(11, 15, 12, 16, red[4])
    c.px(11, 15, whi[6])
    # Right: Alarm siren speaker grille slits + emergency phone jack
    for sy in (14, 16, 17):
        c.hline(16, 20, sy, kur[1])
    c.px(21, 15, kur[0])

    # Crisp White Korean "소화전" Stencil Label on Red Upper Door Rail (y=21..22)
    for tx in (11, 12, 15, 16, 19, 20):
        c.px(tx, 21, whi[6])
        c.px(tx, 22, cwh[4])

    # --- 4) Lower Hydrant Hose Door & Frosted Viewing Window (x=8..23, y=20..41) ---
    c.frame(8, 20, 23, 41, mapl[1])
    c.vline(8, 20, 40, red[4])

    # Vertical chrome lever door handle on right (x=21..22, y=28..33)
    c.rect(21, 28, 22, 33, stl[2])
    c.vline(21, 28, 32, cwh[5])

    # Tinted Inspection Window (x=10..19, y=24..38) revealing coiled white fire hose & brass nozzle!
    c.frame(10, 24, 19, 38, stl[3])
    c.rect(11, 25, 18, 37, kur[0])
    # Hanging folded/coiled cream-white canvas fire hose loops inside
    for hx in (12, 14, 16):
        c.vline(hx, 26, 35, crm[5])
        c.vline(hx + 1, 27, 35, crm[3])
    # Brass fire-hose jet nozzle & red hydrant angle valve inside right/bottom
    c.vline(17, 29, 34, cha[6])
    c.px(17, 28, cha[7])
    c.rect(12, 35, 14, 36, red[3])
    # Glass diagonal reflection highlight
    c.line(11, 32, 15, 26, gls[5])

    # Apocalypse grime & dark blood splatter on lower-right cabinet face
    c.px(22, 38, mapl[0])
    c.px(23, 39, mapl[1])
    c.px(21, 40, mapl[0])
    c.px(24, 40, mapl[0])

    # Heavy bolted steel plinth base (y=42..43)
    c.rect(6, 42, 25, 43, kur[2])
    c.hline(6, 25, 43, kur[1])
    c.px(8, 42, stl[4])
    c.px(23, 42, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w01-sub-line — 64x16px (4x1, Class C, decal)
# 승강장 노란 점자블록·피 묻은 발자국(바닥) — Walkable yellow subway tactile
# safety strip stained with faint dark tracks.
# ---------------------------------------------------------------------------
def make_sub_line() -> Canvas:
    c = Canvas(4, 1)  # 64x16
    kur = R["kuro"]
    con = R["concrete"]
    cha = R["cha"]
    yel = R["yellow"]
    mapl = R["maple"]
    brk = R["brick"]

    # Flat walkable Class C decal strip spanning x=0..63, y=2..13 (2px transparent floor blend top/bottom)
    # Concrete platform kerb mortared bed border (y=2 and y=13)
    c.hline(0, 63, 2, con[1])
    c.hline(0, 63, 13, con[0])

    # Upper black-and-yellow platform safety edge warning ribbon (y=3)
    for x in range(64):
        c.px(x, 3, kur[1] if (x // 3) % 2 == 0 else cha[7])

    # --- Four 16x9 Square Yellow Tactile Paving Blocks (y=4..12) ---
    for tile_idx in range(4):
        tx0 = tile_idx * 16
        tx1 = tx0 + 15

        # Base safety-yellow ceramic tactile paver fill
        for yy in range(4, 13):
            for xx in range(tx0, tx1 + 1):
                base = cha[6] if (xx + yy) % 5 != 0 else yel[3]
                c.px(xx, yy, base)

        # Top-left paver micro-bevel & right/bottom mortar joint (no tall wall, strictly flat floor relief!)
        c.hline(tx0, tx1 - 1, 4, cha[7])
        c.vline(tx0, 4, 12, cha[7])
        c.vline(tx1, 4, 12, yel[1])     # mortar seam between 16px blocks
        c.hline(tx0, tx1, 12, yel[1])

        # Tiles 0 & 3: Directional Corduroy Bar Blocks (선형 유도블록 — 3 raised horizontal bars)
        if tile_idx in (0, 3):
            for bar_y in (6, 8, 10):
                c.hline(tx0 + 2, tx1 - 2, bar_y, yel[5])
                c.hline(tx0 + 2, tx1 - 2, bar_y + 1, cha[4])
        # Tiles 1 & 2: Boarding-Zone Blister Warning Blocks (점형 경고블록 — 4x3 grid of raised domes)
        else:
            for by in (5, 8, 11):
                for bx in (tx0 + 2, tx0 + 6, tx0 + 9, tx0 + 13):
                    c.px(bx, by, yel[5])
                    if by + 1 <= 11:
                        c.px(bx, by + 1, cha[4])

    # Chipped concrete wear spots & hairline crack on paver #1 and #4
    c.px(9, 11, con[2])
    c.px(10, 12, con[1])
    c.line(53, 4, 56, 8, yel[1])

    # --- Dark Dried-Blood Shoe-Prints & Trailing Droplets stepping across the strip ---
    def draw_blood_footprint(fx: int, fy: int, faint: bool = False) -> None:
        sole_main = brk[2] if faint else mapl[1]
        sole_dark = mapl[2] if faint else mapl[0]
        edge_col = brk[3] if faint else mapl[2]
        # Heel pad (2x2 on left)
        c.rect(fx, fy, fx + 1, fy + 1, sole_main)
        c.px(fx, fy + 1, sole_dark)
        # Forefoot tread (4x3 slightly right)
        c.rect(fx + 3, fy - 1, fx + 6, fy + 1, sole_main)
        c.px(fx + 4, fy, sole_dark)
        c.px(fx + 5, fy, sole_dark)
        c.px(fx + 7, fy, edge_col)

    # Step 1 (left boot on Tile 2 blister block)
    draw_blood_footprint(19, 8, faint=False)
    # Step 2 (right boot stepping forward-right onto Tile 3)
    draw_blood_footprint(33, 6, faint=False)
    # Step 3 (fainter trailing print onto Tile 4)
    draw_blood_footprint(48, 9, faint=True)

    # Tiny dried blood spatter specks alongside footprints
    for sx, sy, scol in [
        (17, 10, mapl[2]), (27, 7, mapl[1]), (29, 9, brk[2]),
        (42, 8, mapl[2]), (45, 7, brk[2]), (57, 8, brk[3]),
    ]:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w01-sub-gate", 3, 2, "Class A", make_sub_gate),
    ("oz-w01-sub-tkt", 2, 3, "Class A", make_sub_tkt),
    ("oz-w01-sub-scr", 4, 3, "Class A", make_sub_scr),
    ("oz-w01-sub-mask", 2, 3, "Class A", make_sub_mask),
    ("oz-w01-sub-bnch", 3, 1, "Class A", make_sub_bnch),
    ("oz-w01-sub-sign", 3, 2, "Class A", make_sub_sign),
    ("oz-w01-sub-lock", 3, 3, "Class A", make_sub_lock),
    ("oz-w01-sub-car", 5, 3, "Class A", make_sub_car),
    ("oz-w01-sub-hyd", 2, 3, "Class A", make_sub_hyd),
    ("oz-w01-sub-line", 4, 1, "Class C (decal)", make_sub_line),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, np.ndarray]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet directly from buffers to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 352, 286
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Occult Zombie oz01_shaman_alley_market_subway - Batch oz01_b04 Subway Platform & Shelter (4x QA + 1x | occult-zombie.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, buf) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(28, 34, 46, 255), outline=(64, 74, 96, 255))

        sp = Image.fromarray(buf, mode="RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(52, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 106, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(40, 46, 60, 255), outline=(96, 108, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 176, 200, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, np.ndarray]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, canvas.buf))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
