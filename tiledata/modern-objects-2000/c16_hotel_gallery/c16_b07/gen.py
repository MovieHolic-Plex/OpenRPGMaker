#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b07 (컨벤션·박람회·팝업스토어·행사부스 10종)
Blank-slate 1-Pass object-gen-v2 pixel-art generator.

Palette lock: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
Form-Class 3/4 orthographic physical-depth craft rules (A / B / C).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


with PALETTE_PATH.open("r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]

R: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in cols] for k, cols in RAW_PAL.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in R.values() for c in cols
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if c is not None and 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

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
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int] | None,
        border: tuple[int, int, int, int],
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def glyph(self, x: int, y: int, rows: list[str], c: tuple[int, int, int, int]) -> None:
        for ry, row in enumerate(rows):
            for rx, ch in enumerate(row):
                if ch == "#":
                    self.set(x + rx, y + ry, c)


FONT_3X5: dict[str, list[str]] = {
    "C": ["###", "#..", "#..", "#..", "###"],
    "H": ["#.#", "#.#", "###", "#.#", "#.#"],
    "E": ["###", "#..", "###", "#..", "###"],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "-": ["..", "..", "##", "..", ".."],
    "I": ["###", ".#.", ".#.", ".#.", "###"],
    "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
    "X": ["#.#", "#.#", ".#.", "#.#", "#.#"],
    "P": ["###", "#.#", "###", "#..", "#.."],
    "O": ["###", "#.#", "#.#", "#.#", "###"],
    "U": ["#.#", "#.#", "#.#", "#.#", "###"],
    "L": ["#..", "#..", "#..", "#..", "###"],
    "A": [".#.", "#.#", "###", "#.#", "#.#"],
    "Y": ["#.#", "#.#", ".#.", ".#.", ".#."],
    "S": ["###", "#..", "###", "..#", "###"],
    "W": ["#...#", "#...#", "#.#.#", "##.##", "#...#"],
    "G": ["###", "#..", "#.#", "#.#", "###"],
}


def draw_text_3x5(
    cv: Canvas,
    x: int,
    y: int,
    text: str,
    fg: tuple[int, int, int, int],
    shadow: tuple[int, int, int, int] | None = None,
    spacing: int = 1,
) -> int:
    cx = x
    for ch in text:
        if ch == " ":
            cx += 2
            continue
        rows = FONT_3X5[ch]
        if shadow is not None:
            cv.glyph(cx + 1, y + 1, rows, shadow)
        cv.glyph(cx, y, rows, fg)
        cx += len(rows[0]) + spacing
    return cx


# ---------------------------------------------------------------------------
# 1. mo2k-c16-expo-booth-wall (5x3 = 80x48, Form-Class B)
#    COEX modular aluminum-truss exhibition booth backdrop with illuminated
#    graphic banner, mounted 16:9 demo OLED monitor, shelving & podium cabinet
# ---------------------------------------------------------------------------
def gen_expo_booth_wall() -> Image.Image:
    cv = Canvas(80, 48)
    sl, cw, wh = R["steel"], R["coolwhite"], R["white"]
    kr, nv, bl = R["kuro"], R["navy"], R["blue"]
    tl, gl, yl, og, pk = R["teal"], R["glass"], R["yellow"], R["orange"], R["pink"]
    pv = R["pavement"]

    # Ground contact shadow across full truss span + center demo cabinet
    cv.rect(4, 44, 78, 46, pv[0])
    cv.rect(28, 45, 55, 47, pv[0])

    # --- Weighted Aluminum Truss Baseplates (Left x=2..9, Right x=70..77, y=39..45) ---
    for bx0, bx1 in ((2, 9), (70, 77)):
        # 4px 3/4 steel baseplate top
        cv.box(bx0, 39, bx1, 43, sl[5], sl[1])
        cv.hline(bx0 + 1, bx1 - 1, 40, sl[6])
        # 2px front thickness
        cv.hline(bx0, bx1, 44, sl[3])
        cv.hline(bx0, bx1, 45, sl[0])
        # Anchor bolts
        cv.set(bx0 + 1, 41, sl[2])
        cv.set(bx1 - 1, 41, sl[2])

    # --- Stretched Backlit COEX Graphic Banner Backdrop (x=9..70, y=9..42) ---
    cv.box(9, 9, 70, 42, wh[5], sl[1])
    # Slim 2px top aluminum clamping rail (Class B flat backdrop!)
    cv.hline(9, 70, 9, sl[5])
    cv.hline(9, 70, 10, sl[3])

    # Illuminated crisp geometric COEX convention graphic on backdrop (y=11..41, x=10..69)
    for y in range(11, 42):
        for x in range(10, 70):
            diag = x + (y - 11) * 2
            if diag < 42:
                # Deep cobalt-navy brand hero field on upper-left
                c = bl[2] if (x + y) % 5 != 0 else bl[3]
                if diag > 38:
                    c = tl[4]  # glowing cyan diagonal ribbon
            elif diag < 46:
                c = tl[5] if diag < 44 else bl[4]
            elif x > 54 and y < 24:
                # Subtle soft cool-blue upper-right grid accent
                c = cw[4] if (x % 4 == 0 or y % 4 == 0) else cw[5]
            else:
                # Crisp bright backlit white panel with subtle light gradient
                c = wh[6] if y < 27 else wh[5]
            cv.set(x, y, c)

    # Bottom banner aluminum tension bar
    cv.hline(9, 70, 42, sl[2])

    # Crisp 'EXPO' brand logotype & tech badge on upper-left cobalt zone (x=11..26, y=13..23)
    draw_text_3x5(cv, 11, 13, "EXPO", wh[6], shadow=nv[0], spacing=1)
    cv.hline(11, 23, 20, tl[5])
    cv.hline(11, 19, 22, cw[5])
    # Orange "2026" accent pill
    cv.rect(11, 24, 17, 25, og[4])
    cv.set(12, 24, yl[5])

    # --- Left & Right Vertical Aluminum Lattice Box-Truss Columns (x=3..8 & x=71..76, y=4..42) ---
    for tx0 in (3, 71):
        tx1 = tx0 + 5
        # Dark hollow truss interior so open aluminum lattice reads crisply
        cv.rect(tx0, 7, tx1, 41, nv[0])
        # Front vertical tubular chords + rear chord glimpsed inside
        cv.vline(tx0, 6, 42, sl[2])
        cv.vline(tx0 + 1, 6, 42, sl[6])  # lit front-left aluminum tube
        cv.vline(tx0 + 3, 7, 41, sl[3])  # inner rear chord for 3D box-truss depth
        cv.vline(tx1 - 1, 6, 42, sl[5])  # front-right aluminum tube
        cv.vline(tx1, 6, 42, sl[1])
        # Zig-zag diagonal lattice struts every 6px
        for sy in range(8, 39, 6):
            cv.hline(tx0 + 1, tx1 - 1, sy, sl[4])
            cv.line(tx0 + 1, sy, tx1 - 1, sy + 3, sl[5])
            cv.line(tx1 - 1, sy + 3, tx0 + 1, sy + 6, sl[4])

    # --- Top Horizontal Overhead Aluminum Box-Truss Beam (x=3..76, y=3..9) ---
    # 4px 3/4 top lattice plane (y=3..6) + 3px front lattice chord (y=7..9)
    cv.rect(3, 3, 76, 9, kr[1])
    cv.hline(3, 76, 3, sl[3])
    cv.hline(4, 75, 4, sl[6])  # bright rear-top aluminum tube
    # Top plane diagonal truss cross-webbing (y=5..6)
    for sx in range(5, 73, 6):
        cv.set(sx, 5, sl[4])
        cv.set(sx + 1, 5, sl[5])
        cv.set(sx + 2, 6, sl[5])
        cv.set(sx + 3, 6, sl[4])
        cv.set(sx + 4, 5, sl[4])
    cv.hline(3, 76, 7, cw[5])  # crisp front-top chord highlight
    # Front truss face diagonal bracing (y=8)
    for sx in range(4, 74, 4):
        cv.set(sx, 8, sl[5] if (sx // 4) % 2 == 0 else sl[3])
        cv.set(sx + 1, 8, sl[4])
        cv.set(sx + 2, 8, nv[0])
    cv.hline(3, 76, 9, sl[2])
    # Corner truss cube joints (3x6..8 and 71..76)
    for cx0 in (3, 71):
        cv.box(cx0, 3, cx0 + 5, 9, sl[5], sl[1])
        cv.rect(cx0 + 1, 4, cx0 + 4, 6, cw[5])
        cv.hline(cx0 + 1, cx0 + 4, 8, sl[3])

    # --- 3 Clip-On Exhibition LED Spotlight Arms Protruding Forward (x=18, 39, 60) ---
    for lx in (18, 39, 60):
        cv.vline(lx, 1, 3, sl[3])
        cv.rect(lx - 2, 1, lx + 2, 2, kr[2])
        cv.hline(lx - 1, lx + 1, 1, sl[5])
        cv.hline(lx - 1, lx + 1, 2, yl[5])  # warm exhibition floodlight emitter
        # Subtle warm/bright light cone wash on top of banner (y=11..12)
        cv.hline(lx - 3, lx + 3, 11, wh[6])

    # --- Wall-Mounted 16:9 Widescreen OLED Demo Monitor (x=28..51, y=14..27) ---
    # Subtle 1px drop shadow on banner
    cv.rect(29, 15, 52, 28, cw[2])
    # Slim 1px matte-charcoal bezel (Class B flat screen — no thick boxy CRT forehead!)
    cv.box(28, 14, 51, 27, nv[0], kr[0])
    cv.hline(29, 50, 14, kr[2])  # thin 1px top bezel sheen
    # Live product demo UI inside screen (x=29..50, y=15..26)
    cv.rect(29, 15, 50, 26, nv[1])
    # Top UI header bar
    cv.hline(29, 50, 15, bl[3])
    cv.set(30, 15, pk[4])
    cv.set(32, 15, yl[4])
    cv.set(34, 15, tl[5])
    # Left 3D isometric hologram/product render box on screen
    cv.rect(31, 17, 39, 24, bl[2])
    cv.box(32, 18, 38, 23, tl[4], tl[5])
    cv.rect(33, 19, 36, 21, gl[6])
    # Right live bar chart & KPI metrics on screen
    cv.vline(42, 21, 24, tl[4])
    cv.vline(44, 19, 24, yl[4])
    cv.vline(46, 18, 24, pk[4])
    cv.vline(48, 17, 24, tl[5])
    cv.hline(41, 49, 25, cw[4])
    # Tiny green power LED
    cv.set(50, 27, tl[5])

    # --- Left Cantilevered Display Shelf + Smart Devices (x=11..25, y=29..36) ---
    # 3px 3/4 shelf top + 1px front edge + bracket shadow
    cv.rect(11, 32, 25, 34, cw[5])
    cv.hline(11, 25, 32, wh[6])
    cv.hline(11, 25, 35, sl[3])
    cv.hline(12, 24, 36, cw[2])
    # Smart speaker cylinder & demo box on left shelf (y=28..33)
    cv.box(13, 28, 17, 33, bl[4], bl[1])
    cv.hline(14, 16, 29, wh[6])
    cv.rect(19, 29, 23, 33, kr[2])
    cv.hline(19, 23, 29, tl[5])  # glowing smart hub ring

    # --- Right Two-Tier Exhibition Product Shelving (x=54..68, y=18..37) ---
    for sy, prod_kind in ((22, 0), (33, 1)):
        cv.rect(54, sy, 68, sy + 2, cw[5])
        cv.hline(54, 68, sy, wh[6])
        cv.hline(54, 68, sy + 3, sl[3])
        cv.hline(55, 67, sy + 4, cw[2])
        if prod_kind == 0:
            # Top shelf: award trophy + coral retail box
            cv.vline(57, sy - 4, sy, yl[5])
            cv.hline(56, 58, sy - 4, yl[4])
            cv.hline(56, 58, sy, kr[1])
            cv.box(61, sy - 4, 66, sy, og[4], og[1])
            cv.hline(62, 65, sy - 3, yl[5])
        else:
            # Lower shelf: VR headset / prototype kit + teal box
            cv.box(55, sy - 3, 60, sy, wh[6], sl[2])
            cv.rect(56, sy - 2, 59, sy - 1, kr[1])
            cv.box(62, sy - 4, 67, sy, tl[4], tl[1])
            cv.hline(63, 66, sy - 3, wh[6])

    # --- Center Lower Class-B Storage Podium Credenza (x=27..52, y=32..45) ---
    # 5px deep 3/4 counter top (y=32..36)
    cv.box(27, 32, 52, 36, wh[6], cw[1])
    cv.hline(28, 51, 33, cw[5])
    # 1px crisp front bevel (y=37) + 1px eave shadow (y=38)
    cv.hline(27, 52, 37, wh[6])
    cv.hline(27, 52, 38, cw[2])
    # Props on podium 3/4 top: angled demo tablet (left) + stacked colorful flyers (right)
    cv.box(30, 30, 36, 35, kr[1], kr[0])
    cv.rect(31, 31, 35, 34, gl[5])
    cv.set(32, 32, wh[6])
    cv.rect(41, 33, 45, 35, bl[4])
    cv.hline(41, 45, 33, wh[6])
    cv.rect(46, 33, 50, 35, og[4])
    cv.hline(46, 50, 33, yl[5])
    # Front cabinet doors (y=39..44) with cobalt brand stripe
    cv.box(27, 39, 52, 45, wh[5], cw[0])
    cv.rect(28, 39, 51, 40, bl[3])
    cv.vline(39, 39, 44, cw[2])  # center door split
    cv.set(38, 41, sl[3])
    cv.set(41, 41, sl[3])
    cv.hline(27, 52, 45, sl[2])  # steel kickplate

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c16-expo-reg-counter (4x2 = 64x32, Form-Class A)
#    Sleek white-and-blue COEX convention registration desk with 'CHECK-IN'
#    illuminated fascia, dual barcode badge printers, scanners & lanyard rack
# ---------------------------------------------------------------------------
def gen_expo_reg_counter() -> Image.Image:
    cv = Canvas(64, 32)
    wh, cw, sl = R["white"], R["coolwhite"], R["steel"]
    bl, nv, tl, gl = R["blue"], R["navy"], R["teal"], R["glass"]
    kr, gn, og, yl = R["kuro"], R["green"], R["orange"], R["yellow"]
    pv = R["pavement"]

    # Bottom-right ground contact shadow
    cv.rect(5, 29, 62, 30, pv[0])
    cv.rect(60, 14, 62, 29, pv[0])

    # --- Class A 7px Deep 3/4 Countertop (x=3..60, y=7..13) ---
    # Strictly vertical left/right walls (no trapezoid, no isometric side face!)
    cv.box(3, 7, 60, 13, wh[6], cw[0])
    for y in range(8, 13):
        for x in range(4, 60):
            c = wh[6] if (x + y < 48) else cw[5]
            cv.set(x, y, c)
    # Sleek cobalt-blue inlaid border stripe along rear & sides of countertop
    cv.hline(4, 59, 8, bl[4])
    # 1px crisp front edge highlight (y=14) + 2px under-counter overhang shadow (y=15..16)
    cv.hline(3, 60, 14, wh[6])
    cv.set(3, 14, cw[1])
    cv.set(60, 14, cw[1])
    cv.hline(3, 60, 15, cw[1])
    cv.hline(3, 60, 16, bl[1])

    # --- Front Vertical Fascia (x=3..60, y=16..29) ---
    cv.box(3, 16, 60, 29, wh[5], cw[0])
    # Left & right white modular architectural pilasters (x=4..11 and x=52..59)
    for px0, px1 in ((4, 11), (52, 59)):
        cv.rect(px0, 16, px1, 27, wh[5])
        cv.vline(px0, 16, 27, wh[6])
        cv.vline(px1, 16, 27, cw[3])
        # Subtle horizontal modular panel groove
        cv.hline(px0 + 1, px1 - 1, 21, cw[4])

    # Center recessed glowing cobalt-blue signboard panel (x=12..51, y=16..26)
    cv.box(12, 16, 51, 26, bl[2], nv[1])
    cv.hline(13, 50, 17, bl[4])  # glowing top LED strip inside frame
    cv.hline(13, 50, 25, bl[1])
    # Crisp 1x readable 'CHECK-IN' pixel typography centered at (17, 19..23)
    draw_text_3x5(cv, 17, 19, "CHECK-IN", wh[6], shadow=nv[0], spacing=1)

    # Brushed aluminum kickplate plinth (y=27..29)
    cv.hline(4, 59, 27, sl[5])
    cv.hline(4, 59, 28, sl[3])
    cv.hline(3, 60, 29, sl[0])

    # --- Countertop Props: Dual Thermal Badge Printers + QR Scanners + Tablet ---
    for px in (7, 29):
        # Printer contact shadow on counter
        cv.hline(px + 1, px + 9, 12, cw[3])
        # Sleek two-tone thermal badge printer (8x7 footprint: x=px..px+8, y=5..11)
        cv.box(px, 5, px + 8, 11, kr[2], kr[0])
        # 3px 3/4 printer top cover (y=5..7)
        cv.rect(px + 1, 5, px + 7, 7, cw[5])
        cv.hline(px + 1, px + 7, 5, wh[6])
        # Paper feed slot + freshly printed convention visitor badge sticking up (y=2..6)
        cv.hline(px + 2, px + 6, 6, kr[0])
        cv.rect(px + 2, 2, px + 6, 5, wh[6])
        cv.hline(px + 2, px + 6, 2, bl[4])  # blue VIP header band on printed badge
        cv.set(px + 3, 4, kr[2])  # micro barcode dots
        cv.set(px + 5, 4, kr[2])
        # Printer front face status LED & output mouth (y=8..10)
        cv.set(px + 2, 9, gn[4])
        cv.hline(px + 4, px + 6, 9, sl[4])

        # Handheld QR / Barcode Scanner on gooseneck cradle right beside printer
        sx = px + 11
        cv.rect(sx, 10, sx + 2, 11, kr[1])  # base pad
        cv.vline(sx + 1, 6, 9, kr[2])  # stand neck
        cv.rect(sx, 5, sx + 3, 6, kr[1])  # scanner head
        cv.set(sx + 3, 6, tl[5])  # cyan scan beam glint

    # Center visitor touch check-in tablet pad lying angled on counter (x=22..26, y=8..12)
    cv.box(22, 8, 26, 12, kr[1], kr[0])
    cv.rect(23, 9, 25, 11, gl[5])
    cv.set(23, 9, wh[6])

    # --- Right-Side Chrome T-Bar Lanyard Rack with Hanging Blue & Teal Lanyards (x=46..58) ---
    # Weighted chrome rack foot on countertop (x=50..54, y=11..12)
    cv.rect(50, 11, 54, 12, sl[4])
    cv.set(51, 11, wh[6])
    # Vertical chrome T-post (x=52, y=2..11) + top horizontal crossbar (x=46..58, y=2)
    cv.vline(52, 2, 11, sl[5])
    cv.vline(53, 3, 11, sl[2])
    cv.hline(46, 58, 2, sl[6])
    cv.set(46, 2, wh[6])
    cv.set(58, 2, sl[4])

    # Hanging cobalt-blue straps (left arm x=47..50) & mint-teal straps (right arm x=54..57)
    for lx, col_ramp in ((47, bl), (49, bl), (55, tl), (57, tl)):
        cv.vline(lx, 3, 8, col_ramp[4])
        cv.set(lx, 3, col_ramp[5])
        # Clear plastic badge pouch dangling at bottom (y=8..11)
        cv.rect(lx - 1, 8, lx + 1, 11, wh[6])
        cv.hline(lx - 1, lx + 1, 8, col_ramp[3])
        cv.set(lx, 10, sl[3])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c16-rollup-xbanner (2x3 = 32x48, Form-Class B)
#    Pair of slim portable convention pull-up vertical banner stands:
#    Left = aluminum cassette roll-up banner; Right = tripod X-banner stand
# ---------------------------------------------------------------------------
def gen_rollup_xbanner() -> Image.Image:
    cv = Canvas(32, 48)
    sl, cw, wh = R["steel"], R["coolwhite"], R["white"]
    bl, nv, tl = R["blue"], R["navy"], R["teal"]
    og, pk, yl, rd = R["orange"], R["pink"], R["yellow"], R["red"]
    kr, pv = R["kuro"], R["pavement"]

    # =======================================================================
    # Left Banner: Brushed-Aluminum Roll-Up Retractable Stand (x=2..15, y=4..45)
    # =======================================================================
    # Ground contact shadow
    cv.rect(3, 43, 16, 45, pv[0])

    # Slim 2px top aluminum clamp bar (x=3..14, y=4..5)
    cv.hline(3, 14, 4, sl[6])
    cv.hline(3, 14, 5, sl[3])
    cv.set(3, 4, sl[2])
    cv.set(14, 4, sl[2])

    # Taut vertical vinyl poster (x=3..14, y=6..38) — COEX Tech Keynote Cobalt/Cyan theme
    cv.box(3, 6, 14, 38, bl[2], nv[0])
    for y in range(7, 38):
        for x in range(4, 14):
            if y < 13:
                c = nv[1]
            elif y - x < 12:
                c = bl[3] if (x + y) % 4 != 0 else bl[4]
            elif y - x < 16:
                c = tl[4] if y - x < 14 else tl[5]
            else:
                c = wh[6] if x < 11 else cw[5]
            cv.set(x, y, c)

    # Bold poster graphic elements on left roll-up banner
    cv.rect(5, 8, 8, 10, tl[5])  # cyan brand cube icon
    cv.set(5, 8, wh[6])
    cv.hline(10, 12, 8, wh[6])
    cv.hline(10, 12, 10, yl[4])
    # Bold white headline bars on cobalt mid-zone
    cv.hline(5, 12, 15, wh[6])
    cv.hline(5, 10, 17, wh[6])
    cv.hline(5, 11, 19, tl[5])
    # Bottom dark info lines & QR square on white lower field
    cv.hline(5, 9, 31, nv[1])
    cv.hline(5, 8, 33, bl[3])
    cv.rect(10, 32, 12, 34, kr[1])  # mini QR code block
    cv.set(11, 33, wh[6])

    # Class B Heavy Aluminum Roller Cassette Base (x=2..15, y=38..43)
    # 4px 3/4 rounded metallic cassette top (y=38..41) + 2px front face (y=42..43)
    cv.box(2, 38, 15, 43, sl[4], sl[0])
    cv.hline(3, 14, 38, cw[5])
    cv.hline(3, 14, 39, kr[1])  # dark banner retraction slot
    cv.hline(3, 14, 40, wh[6])  # bright front-top aluminum ridge
    cv.hline(3, 14, 41, sl[5])
    cv.hline(3, 14, 42, sl[3])
    # Twin swivel aluminum stabilizer feet protruding forward (x=4..5 & x=12..13, y=42..45)
    for fx in (4, 12):
        cv.rect(fx, 42, fx + 1, 44, sl[5])
        cv.set(fx, 42, wh[6])
        cv.hline(fx, fx + 1, 45, kr[1])

    # =======================================================================
    # Right Banner: Portable Carbon-Frame X-Banner Stand (x=17..30, y=5..46)
    # =======================================================================
    # Tripod ground shadow connecting rear and front X-legs
    cv.line(23, 42, 18, 46, pv[0])
    cv.line(23, 42, 30, 46, pv[0])
    cv.hline(18, 30, 45, pv[0])

    # Rear support leg (darker & ending higher at y=42 for true 3/4 tripod depth!)
    cv.vline(23, 38, 42, kr[2])
    cv.set(23, 42, kr[0])
    # Front left & right splayed X-frame legs (y=38..45)
    cv.line(22, 38, 18, 45, kr[2])
    cv.line(23, 38, 19, 45, sl[3])
    cv.line(24, 38, 29, 45, sl[3])
    cv.line(25, 38, 30, 45, kr[1])
    cv.rect(18, 44, 19, 45, kr[0])  # rubber tip left
    cv.rect(29, 44, 30, 45, kr[0])  # rubber tip right

    # Upper X-rod tips peeking just above top poster corners (y=5..6)
    cv.set(18, 5, kr[2])
    cv.set(19, 6, sl[3])
    cv.set(29, 5, kr[2])
    cv.set(28, 6, sl[3])

    # Taut Vertical X-Banner Sheet (x=18..29, y=7..39) — Vibrant Coral/Cream Pop-Up Poster
    cv.box(18, 7, 29, 39, wh[6], cw[1])
    for y in range(8, 39):
        for x in range(19, 29):
            c = wh[6] if y < 25 else og[4]
            if y >= 33:
                c = nv[1]
            cv.set(x, y, c)

    # Pop-art coral/pink/yellow arch & sun graphic in upper poster field (y=10..23)
    cv.ellipse(23.5, 16.0, 4.0, 4.2, pk[3])
    cv.ellipse(23.0, 15.5, 2.6, 2.6, og[4])
    cv.rect(22, 14, 24, 16, yl[5])
    # Teal diagonal accent ribbon + bold typography bars
    cv.line(19, 22, 28, 19, tl[4])
    cv.line(19, 23, 28, 20, tl[5])
    cv.hline(20, 27, 27, wh[6])
    cv.hline(20, 25, 29, yl[5])
    cv.hline(20, 27, 35, tl[5])
    cv.hline(20, 24, 37, wh[5])

    # 4 Metal corner grommet eyelets holding the tensioned X-banner
    for gx, gy in ((18, 7), (29, 7), (18, 39), (29, 39)):
        cv.set(gx, gy, sl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c16-indie-game-kiosk (3x3 = 48x48, Form-Class B)
#    Vibrant G-STAR gaming expo demo kiosk stand with glowing neon edge trim,
#    mounted flat monitor, 3/4 control shelf with twin gamepads & hanging headphones
# ---------------------------------------------------------------------------
def gen_indie_game_kiosk() -> Image.Image:
    cv = Canvas(48, 48)
    kr, sl, wh, cw = R["kuro"], R["steel"], R["white"], R["coolwhite"]
    tl, pk, bl, nv = R["teal"], R["pink"], R["blue"], R["navy"]
    yl, og, rd, gn, fg = R["yellow"], R["orange"], R["red"], R["green"], R["foliage"]
    pv = R["pavement"]

    # Ground contact shadow
    cv.rect(7, 45, 43, 47, pv[0])

    # --- Weighted Brushed-Steel Kiosk Baseplate (x=6..39, y=42..45) ---
    cv.box(6, 42, 39, 45, sl[4], kr[0])
    cv.hline(7, 38, 42, sl[5])
    cv.hline(7, 38, 43, sl[3])
    cv.hline(7, 38, 44, kr[2])

    # --- Side Neon Wing Fins (Left x=7..8 Cyan, Right x=37..38 Magenta, y=5..42) ---
    cv.vline(6, 6, 42, kr[0])
    cv.vline(7, 5, 42, tl[5])
    cv.vline(8, 5, 42, tl[3])

    cv.vline(37, 5, 42, pk[3])
    cv.vline(38, 5, 42, pk[5])
    cv.vline(39, 6, 42, kr[0])

    # --- Top Angled 3/4 Marquee Header Canopy (x=8..37, y=2..10) ---
    # 4px 3/4 top cap (y=2..5)
    cv.box(8, 2, 37, 5, kr[3], kr[0])
    cv.hline(9, 36, 3, kr[4])
    cv.hline(9, 22, 2, tl[4])  # dual neon top accent strip
    cv.hline(23, 36, 2, pk[4])
    # Illuminated marquee sign face (y=6..10) with crisp 'PLAY' pixel lettering
    cv.box(8, 6, 37, 10, nv[0], kr[1])
    draw_text_3x5(cv, 15, 6, "PLAY", yl[5], spacing=1)
    # Tiny glowing arcade star pips flanking PLAY
    cv.set(11, 8, tl[5])
    cv.set(12, 8, wh[6])
    cv.set(33, 8, pk[5])
    cv.set(34, 8, wh[6])

    # Dark backboard behind monitor (x=9..36, y=11..25)
    cv.rect(9, 11, 36, 25, kr[1])

    # --- Mounted Flat Widescreen Gaming Monitor (x=10..35, y=12..24, Class B 1px bezel) ---
    cv.box(10, 12, 35, 24, nv[1], kr[0])
    cv.hline(11, 34, 12, kr[3])  # slim 1px top bezel glint (NOT a thick CRT block!)
    # Playable indie pixel-art boss battle scene on screen (x=11..34, y=13..23)
    cv.rect(11, 13, 34, 20, bl[2])  # twilight sky
    cv.hline(11, 34, 19, bl[3])
    cv.rect(11, 21, 34, 23, fg[4])  # grassy battle stage
    cv.hline(11, 34, 21, gn[4])
    # HUD HP bars at top of screen (y=14)
    cv.hline(12, 18, 14, gn[4])
    cv.hline(27, 33, 14, rd[3])
    cv.set(22, 14, yl[5])  # timer
    cv.set(23, 14, yl[5])
    # Tiny pixel hero (left x=14..16, y=17..20) firing cyan energy slash
    cv.rect(14, 18, 15, 20, wh[6])
    cv.set(14, 17, bl[5])
    cv.hline(17, 20, 18, tl[5])
    cv.set(21, 17, wh[6])
    # Tiny pixel boss monster (right x=26..31, y=16..20)
    cv.rect(27, 16, 31, 20, rd[3])
    cv.rect(28, 17, 30, 19, og[4])
    cv.set(27, 17, yl[5])  # glowing boss eye

    # --- Class B Thick Lower 6px 3/4 Gamepad Control Deck (x=7..38, y=25..31) ---
    cv.box(7, 25, 38, 30, kr[3], kr[0])
    for y in range(26, 30):
        cv.hline(8, 37, y, kr[3] if y < 28 else kr[2])
    # Glowing 1px neon-cyan front edge bumper (y=31) + 1px under-deck eave shadow (y=32)
    cv.hline(7, 38, 31, tl[5])
    cv.hline(8, 37, 32, kr[0])

    # Twin Gamepads Resting on the 3/4 Control Shelf (1P White/Cyan left, 2P Red/Blue right)
    # Tether cords curving to back of shelf
    cv.vline(14, 25, 26, kr[1])
    cv.vline(31, 25, 26, kr[1])
    # 1P Controller (x=10..17, y=26..29)
    cv.rect(11, 26, 16, 28, wh[6])
    cv.rect(10, 27, 11, 29, cw[4])  # left grip horn
    cv.rect(16, 27, 17, 29, cw[4])  # right grip horn
    cv.set(11, 27, kr[1])  # D-pad
    cv.set(15, 27, tl[4])  # ABXY
    cv.set(16, 27, pk[4])
    # Center "G-STAR / INDIE" table tent badge card (x=20..25, y=26..29)
    cv.rect(20, 26, 25, 29, wh[6])
    cv.hline(20, 25, 26, pk[4])
    cv.hline(21, 24, 28, nv[2])
    # 2P Controller (x=28..35, y=26..29)
    cv.rect(29, 26, 34, 28, bl[4])
    cv.rect(28, 27, 29, 29, rd[3])  # neon joy-grip left
    cv.rect(34, 27, 35, 29, og[4])  # neon joy-grip right
    cv.set(29, 27, wh[6])
    cv.set(34, 27, yl[5])

    # --- Lower Kiosk Pedestal Front Panel (x=9..36, y=33..42) ---
    cv.rect(9, 33, 36, 42, kr[1])
    cv.vline(9, 33, 42, kr[2])
    cv.vline(36, 33, 42, kr[0])
    # Stylized glowing neon star/gamepad emblem on front pedestal (x=17..28, y=34..40)
    cv.box(17, 34, 28, 40, nv[0], bl[3])
    cv.hline(19, 26, 36, tl[5])
    cv.hline(20, 25, 37, pk[4])
    cv.set(22, 35, yl[5])
    cv.set(23, 35, yl[5])
    cv.set(22, 38, yl[5])
    cv.set(23, 38, yl[5])

    # --- Side Hook & Hanging Over-Ear Gaming Headphones (x=39..45, y=19..33) ---
    # Brushed-metal side hook arm jutting from right wing at y=20
    cv.hline(39, 43, 20, sl[5])
    cv.set(43, 19, sl[6])
    # Crisp silver/white gaming headset headband hanging clearly over hook (x=40..45, y=20..26)
    cv.hline(41, 44, 21, cw[5])
    cv.hline(41, 44, 22, sl[3])
    cv.vline(40, 22, 26, cw[4])
    cv.vline(45, 22, 26, sl[4])
    # Left & right plump over-ear cups (y=26..30) with glowing neon RGB rings
    cv.box(39, 26, 41, 30, kr[2], sl[3])
    cv.vline(40, 27, 29, pk[5])
    cv.box(43, 26, 45, 30, kr[2], sl[3])
    cv.vline(44, 27, 29, tl[5])
    # Coiled cyan-braided headphone cable looping back into kiosk at y=31..33
    cv.line(41, 31, 39, 33, tl[3])

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c16-popup-plinth-set (3x2 = 48x32, Form-Class A)
#    Trendy Seongsu-dong stepped pastel-and-cobalt acrylic pop-up store plinths
#    showcasing limited-edition sneakers and niche perfume/serum bottles
# ---------------------------------------------------------------------------
def gen_popup_plinth_set() -> Image.Image:
    cv = Canvas(48, 32)
    bl, nv, pk, tl, gl = R["blue"], R["navy"], R["pink"], R["teal"], R["glass"]
    wh, cw, yl, og, kr = R["white"], R["coolwhite"], R["yellow"], R["orange"], R["kuro"]
    pv = R["pavement"]

    # Ground contact shadow beneath the 3 stepped acrylic cubes
    cv.rect(4, 29, 46, 30, pv[0])
    cv.rect(17, 30, 33, 31, pv[0])

    # =======================================================================
    # Left Plinth: Tall Cobalt-Blue Translucent Acrylic Cube (x=3..17, y=10..29)
    # =======================================================================
    # Class A 5px 3/4 horizontal top plane (y=10..14)
    cv.box(3, 10, 17, 14, bl[4], bl[1])
    for y in range(11, 14):
        for x in range(4, 17):
            cv.set(x, y, bl[5] if (x + y < 22) else bl[4])
    # 1px glowing acrylic front edge (y=15)
    cv.hline(3, 17, 15, gl[6])
    cv.set(3, 15, bl[2])
    cv.set(17, 15, bl[1])
    # Front vertical cobalt acrylic face (y=16..29) — strict vertical sides!
    cv.box(3, 16, 17, 29, bl[3], bl[0])
    for y in range(16, 29):
        for x in range(4, 17):
            # Translucent internal diagonal acrylic refraction shimmer
            d = x + y
            if d in (24, 25):
                c = bl[5]
            elif d in (26, 31):
                c = bl[4]
            elif y == 28:
                c = bl[4]  # bottom internal acrylic base reflection
            else:
                c = bl[3] if x < 13 else bl[2]
            cv.set(x, y, c)
    # Minimalist Seongsu white brand decal on cobalt front
    cv.rect(7, 20, 13, 22, wh[6])
    cv.hline(8, 12, 21, bl[2])

    # Prop on Left Plinth: Limited-Edition Chunky Hype Sneaker (x=5..15, y=4..12)
    cv.hline(5, 15, 12, bl[2])  # contact shadow on plinth top
    # Sculpted chunky white rubber sole (y=10..11)
    cv.hline(5, 15, 11, wh[6])
    cv.hline(5, 14, 10, cw[5])
    cv.set(7, 11, og[4])  # sole air-unit accent
    # Sneaker leather upper facing right (heel x=5..8, midfoot x=9..11, toebox x=12..15)
    cv.rect(5, 6, 8, 9, og[4])  # coral-orange heel counter
    cv.rect(6, 5, 8, 6, kr[1])  # padded ankle collar
    cv.rect(9, 6, 12, 9, wh[6])  # crisp white quarter panel
    cv.line(8, 9, 11, 7, bl[2])  # bold cobalt swoosh stripe
    cv.vline(10, 5, 6, bl[4])  # tongue + white laces
    cv.set(11, 6, wh[6])
    cv.rect(12, 8, 15, 9, wh[5])  # rounded toebox
    cv.set(14, 8, og[4])

    # =======================================================================
    # Right Plinth: Low Frosted Ice-Mint / Teal Acrylic Cube (x=31..44, y=14..29)
    # (Drawn before center plinth because center plinth steps 1px forward)
    # =======================================================================
    # Class A 5px 3/4 top plane (y=14..18)
    cv.box(31, 14, 44, 18, tl[4], tl[1])
    for y in range(15, 18):
        for x in range(32, 44):
            cv.set(x, y, tl[5] if (x + y < 53) else tl[4])
    # 1px frosted glass-cyan front edge (y=19)
    cv.hline(31, 44, 19, gl[6])
    cv.set(44, 19, tl[1])
    # Front vertical mint-teal acrylic face (y=20..29)
    cv.box(31, 20, 44, 29, tl[3], tl[0])
    for y in range(20, 29):
        for x in range(32, 44):
            d = x + y
            if d in (56, 57):
                c = gl[6]
            elif y == 28:
                c = tl[4]
            else:
                c = tl[3] if x < 40 else tl[2]
            cv.set(x, y, c)

    # Prop on Right Plinth: Pastel Yellow & Cobalt High-Top Sneaker facing left (x=33..43, y=9..16)
    cv.hline(33, 43, 16, tl[2])  # contact shadow
    cv.hline(33, 43, 15, wh[6])  # crisp white rubber sole
    cv.set(40, 15, og[4])        # sole heel accent
    cv.rect(33, 13, 36, 14, wh[6])  # rounded white toe cap pointing left
    cv.set(35, 13, yl[4])
    cv.rect(36, 11, 42, 14, yl[5])  # butter-yellow leather upper
    cv.rect(40, 9, 42, 11, yl[4])   # high-top ankle collar
    cv.hline(40, 41, 9, kr[1])      # dark padded ankle lining
    cv.set(37, 11, wh[6])           # white laces
    cv.set(38, 10, wh[6])
    cv.line(37, 13, 41, 11, bl[3])  # crisp cobalt swoosh/chevron stripe

    # =======================================================================
    # Center Plinth: Medium Blush-Pink Pastel Acrylic Cube (x=17..31, y=12..30)
    # =======================================================================
    # Class A 5px 3/4 top plane (y=12..16)
    cv.box(17, 12, 31, 16, pk[4], pk[1])
    for y in range(13, 16):
        for x in range(18, 31):
            cv.set(x, y, pk[5] if (x + y < 38) else pk[4])
    # 1px crisp glossy acrylic front rim (y=17)
    cv.hline(17, 31, 17, wh[6])
    cv.set(17, 17, pk[2])
    cv.set(31, 17, pk[1])
    # Front vertical pastel-pink acrylic face (y=18..30)
    cv.box(17, 18, 31, 30, pk[3], pk[0])
    for y in range(18, 30):
        for x in range(18, 31):
            d = x + y
            if d in (41, 42):
                c = pk[5]
            elif y == 29:
                c = pk[4]
            else:
                c = pk[3] if x < 27 else pk[2]
            cv.set(x, y, c)
    # Trendy square Seongsu edition sticker on center plinth front (x=22..26, y=22..25)
    cv.rect(22, 22, 26, 25, wh[6])
    cv.hline(23, 25, 23, pk[2])
    cv.set(23, 24, kr[2])

    # Props on Center Plinth: Luxury Seongsu Perfume Bottle & Mint Serum Dropper (y=5..15)
    cv.hline(19, 29, 15, pk[2])  # contact shadow
    # 1) Amber glass eau-de-parfum flacon (x=19..23, y=6..14)
    cv.rect(20, 6, 22, 7, kr[1])  # heavy matte-black cube cap
    cv.set(20, 6, kr[3])
    cv.set(21, 8, yl[5])  # gold atomizer neck
    cv.box(19, 9, 23, 14, yl[4], yl[1])
    cv.vline(20, 9, 13, yl[5])  # glass highlight
    cv.rect(20, 11, 22, 12, wh[6])  # minimalist white apothecary label
    # 2) Frosted glass cosmetic dropper bottle (x=25..28, y=7..14)
    cv.set(26, 7, wh[6])  # rubber dropper pipette bulb
    cv.set(27, 7, cw[4])
    cv.hline(26, 27, 8, kr[2])  # silver/dark collar
    cv.box(25, 9, 28, 14, gl[5], gl[2])
    cv.vline(26, 10, 13, gl[6])
    cv.hline(26, 27, 12, wh[6])

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c16-photozone-neon (4x3 = 64x48, Form-Class B)
#    Instagrammable event photo-wall backdrop with patterned grid, balloon
#    garland accents, glowing pink-cyan 'POP UP' neon sign & red carpet platform
# ---------------------------------------------------------------------------
def gen_photozone_neon() -> Image.Image:
    cv = Canvas(64, 48)
    nv, ik, kr = R["navy"], R["ink"], R["kuro"]
    pk, tl, gl, yl = R["pink"], R["teal"], R["glass"], R["yellow"]
    rd, mp, wh, cw, sl = R["red"], R["maple"], R["white"], R["coolwhite"], R["steel"]
    pv = R["pavement"]

    # Ground contact shadow
    cv.rect(5, 45, 61, 47, pv[0])

    # --- Photo-Zone Backdrop Wall Structure (x=6..57, y=4..36) ---
    # 3px 3/4 top wall cap (y=4..6)
    cv.box(6, 4, 57, 6, cw[5], kr[1])
    cv.hline(7, 56, 5, wh[6])
    # Twin gooseneck stage spotlights clipped to top wall header (x=19 and x=44)
    for lx in (19, 44):
        cv.vline(lx, 2, 4, sl[4])
        cv.rect(lx - 1, 1, lx + 1, 2, sl[5])
        cv.hline(lx - 1, lx + 1, 3, yl[5])

    # Glossy white outer frame around dark designer grid wall (x=6..57, y=7..36)
    cv.box(6, 7, 57, 36, nv[0], cw[4])
    cv.vline(6, 7, 36, cw[5])
    cv.vline(57, 7, 36, cw[2])

    # Midnight-plum / dark-navy Instagram tile grid backdrop (x=7..56, y=8..35)
    for y in range(8, 36):
        for x in range(7, 57):
            gx = (x - 7) % 5 == 0
            gy = (y - 8) % 5 == 0
            if gx or gy:
                c = nv[2] if (x > 16 and x < 47 and y > 10 and y < 28) else nv[1]
            else:
                c = ik[0] if (x + y) % 7 == 0 else nv[0]
            cv.set(x, y, c)

    # --- Glowing Pink-Cyan Neon Sign Frame & 'POP UP' Lettering (x=16..47, y=10..27) ---
    # Soft outer cyan halo on dark grid tiles
    cv.box(16, 10, 47, 27, None, tl[2])
    # Electric-cyan neon tube rounded border (x=17..46, y=11..26)
    cv.hline(18, 45, 11, tl[5])
    cv.hline(20, 32, 11, gl[6])
    cv.hline(18, 45, 26, tl[5])
    cv.vline(17, 12, 25, tl[5])
    cv.vline(46, 12, 25, tl[4])

    # Soft pink neon glow aura behind text (x=19..44, y=14..21)
    for y in range(14, 22):
        for x in range(19, 45):
            if (x + y) % 2 == 0:
                cv.set(x, y, pk[1])

    # Radiant pink neon lettering 'POP UP' + white-hot tube highlights
    draw_text_3x5(cv, 20, 15, "POP UP", pk[5], shadow=pk[2], spacing=1)
    # Hot white core pixels at top of letters so neon genuinely glows
    for hx in (20, 21, 24, 25, 28, 29, 34, 36, 38, 39):
        cv.set(hx, 15, wh[6])
    # Glowing cyan neon underline wave + yellow sparkle stars (y=22..24)
    cv.hline(21, 42, 23, tl[5])
    cv.hline(25, 38, 23, gl[6])
    cv.hline(24, 39, 24, tl[3])
    # Neon heart/star sparkles flanking text
    cv.set(14, 15, yl[5])
    cv.set(49, 13, yl[5])
    cv.set(43, 16, yl[5])
    cv.set(43, 15, wh[6])

    # --- Sculpted Pastel Balloon Garland Clusters (Top-Left & Right Arch Accents) ---
    balloons = [
        (8, 8, 2.6, pk[4], pk[5], pk[2]),
        (12, 7, 2.3, tl[4], tl[5], tl[2]),
        (7, 12, 2.4, yl[4], yl[5], yl[2]),
        (10, 11, 2.0, wh[5], wh[6], cw[3]),
        (7, 16, 2.1, pk[3], pk[5], pk[1]),
        (54, 9, 2.5, pk[4], pk[5], pk[2]),
        (56, 13, 2.4, tl[4], tl[5], tl[2]),
        (53, 15, 2.1, yl[4], yl[5], yl[2]),
        (56, 18, 2.3, pk[3], pk[5], pk[1]),
        (55, 22, 2.0, wh[5], wh[6], cw[3]),
    ]
    for bcx, bcy, br, c_mid, c_hi, c_lo in balloons:
        for yy in range(int(bcy - br - 1), int(bcy + br + 2)):
            for xx in range(int(bcx - br - 1), int(bcx + br + 2)):
                dx = (xx - bcx) / br
                dy = (yy - bcy) / br
                if dx * dx + dy * dy <= 1.0:
                    if dx < -0.2 and dy < -0.2:
                        c = wh[6] if (dx < -0.45 and dy < -0.45) else c_hi
                    elif dx + dy > 0.55:
                        c = c_lo
                    else:
                        c = c_mid
                    cv.set(xx, yy, c)

    # --- Lower 3/4 Red Carpet Platform & 'PHOTO' Spot Floor Decal (x=4..59, y=36..45) ---
    # 8px deep 3/4 crimson carpet surface (y=36..43)
    cv.box(4, 36, 59, 43, rd[2], mp[0])
    for y in range(37, 43):
        for x in range(5, 59):
            c = rd[3] if (x + y) % 3 != 0 else mp[3]
            cv.set(x, y, c)
    # Gold braided VIP trim inset along carpet perimeter
    cv.hline(5, 58, 37, yl[4])
    cv.hline(5, 58, 42, yl[4])
    cv.vline(5, 37, 42, yl[4])
    cv.vline(58, 37, 42, yl[3])
    # 2px front carpet platform step thickness (y=44..45)
    cv.hline(4, 59, 44, mp[2])
    cv.hline(5, 58, 44, yl[3])
    cv.hline(4, 59, 45, mp[0])

    # Crisp circular white/gold 'PHOTO SPOT' floor marker centered at (31.5, 39.5)
    cv.ellipse(31.5, 39.5, 5.8, 2.2, yl[4])
    cv.ellipse(31.5, 39.5, 4.6, 1.6, wh[6])
    # Tiny shoe/footprint icons standing on the photo marker
    cv.hline(29, 30, 39, nv[2])
    cv.hline(33, 34, 39, nv[2])

    # Twin mini chrome photo-zone stanchions at left/right front corners (x=9 and x=54)
    for sx, side in ((9, -1), (54, 1)):
        # Draped pink velvet cord back to wall
        cv.line(sx, 31, sx - side * 2, 29, pk[4])
        # Elliptical chrome base on carpet (y=39..41)
        cv.hline(sx - 2, sx + 2, 40, sl[5])
        cv.hline(sx - 1, sx + 1, 41, sl[2])
        # Chrome post (y=29..39) + ball finial
        cv.vline(sx, 29, 39, sl[6])
        cv.vline(sx + 1, 29, 39, sl[3])
        cv.rect(sx, 27, sx + 1, 28, yl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c16-capsule-prize-wh (2x3 = 32x48, Form-Class C)
#    Colorful 8-slice spinning prize-wheel fortune roulette mounted on a
#    3/4 white tripod event stand with top red pointer clapper flap
# ---------------------------------------------------------------------------
def gen_capsule_prize_wh() -> Image.Image:
    cv = Canvas(32, 48)
    wh, cw, sl, kr = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    rd, yl, bl, gn = R["red"], R["yellow"], R["blue"], R["green"]
    og, pk, tl = R["orange"], R["pink"], R["teal"]
    pv = R["pavement"]

    # =======================================================================
    # Class C White Tripod Event Stand (y=28..46) — True 3/4 Leg Depth Offset
    # =======================================================================
    # Ground contact shadow triangle connecting the 3 tripod feet
    cv.line(7, 45, 25, 45, pv[0])
    cv.line(7, 46, 25, 46, pv[0])
    cv.line(16, 42, 7, 45, pv[0])
    cv.line(16, 42, 25, 45, pv[0])

    # Rear tripod leg (higher & darker coolwhite[1..2], ending at y=42)
    cv.vline(15, 36, 41, cw[2])
    cv.vline(16, 36, 41, cw[1])
    cv.rect(15, 41, 16, 42, kr[1])

    # Central telescoping white tubular column (x=14..17, y=28..38)
    for y in range(28, 39):
        cv.set(14, y, cw[1])
        cv.set(15, y, wh[6])
        cv.set(16, y, wh[5])
        cv.set(17, y, cw[2])
    # Black height-adjustment collar clamp (y=34..35)
    cv.rect(13, 34, 18, 35, kr[1])
    cv.set(14, 34, kr[3])
    cv.set(19, 34, kr[2])  # tension screw knob

    # Horizontal tripod spreader brace (y=40)
    cv.hline(10, 21, 40, cw[2])

    # Front left & front right splayed white tripod legs (y=36..45)
    for step in range(10):
        ly = 36 + step
        lx = 14 - int(round(step * 0.85))
        rx = 17 + int(round(step * 0.85))
        cv.set(lx, ly, wh[6])
        cv.set(lx + 1, ly, cw[3])
        cv.set(rx - 1, ly, wh[5])
        cv.set(rx, ly, cw[2])
    # Non-slip black rubber feet on front legs (y=44..45)
    cv.rect(6, 44, 7, 45, kr[1])
    cv.rect(24, 44, 25, 45, kr[1])

    # =======================================================================
    # Multi-Slice Spinning Prize-Wheel Disc (cx=15.5, cy=17.0, r=11.6)
    # =======================================================================
    cx, cy = 15.5, 17.0
    # 1px 3/4 disc thickness edge shifted +1px right/down so wheel has real physical depth
    for y in range(5, 30):
        for x in range(4, 29):
            dx = x - (cx + 0.9)
            dy = y - (cy + 0.6)
            if dx * dx + dy * dy <= 11.7 * 11.7:
                cv.set(x, y, cw[1])

    # 8 vivid alternating prize wedges: (hi, mid, lo)
    slices = [
        (rd[4], rd[3], rd[2]),
        (yl[5], yl[4], yl[3]),
        (bl[5], bl[4], bl[3]),
        (gn[4], gn[3], gn[2]),
        (og[5], og[4], og[3]),
        (pk[5], pk[4], pk[3]),
        (tl[5], tl[4], tl[3]),
        (yl[5], og[4], yl[3]),
    ]

    for y in range(5, 30):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy
            r2 = dx * dx + dy * dy
            r = math.sqrt(r2)
            if r <= 2.6:
                # Center gold & white spinner boss cap
                c = wh[6] if r <= 1.2 else (yl[5] if dx + dy < 0 else yl[3])
                cv.set(x, y, c)
            elif r <= 9.6:
                ang = math.atan2(dy, dx) + math.pi  # 0..2pi
                idx = int((ang / (2.0 * math.pi)) * 8.0) % 8
                c_hi, c_mid, c_lo = slices[idx]
                if dx + dy < -3.0:
                    c = c_hi
                elif dx + dy > 4.0:
                    c = c_lo
                else:
                    c = c_mid
                cv.set(x, y, c)
            elif r <= 11.6:
                # Crisp white outer wheel bezel with soft 3/4 rim shading
                if r >= 10.9:
                    c = cw[2] if (dx + dy > 0) else cw[0]
                else:
                    c = wh[6] if (dx + dy < 2) else cw[5]
                cv.set(x, y, c)

    # Tiny white prize star/gift pips near mid-radius of each slice + 8 gold rim pegs
    for i in range(8):
        ang_mid = -math.pi + (i + 0.5) * (math.pi / 4.0)
        px = int(round(cx + 6.2 * math.cos(ang_mid)))
        py = int(round(cy + 6.2 * math.sin(ang_mid)))
        cv.set(px, py, wh[6])

        ang_peg = -math.pi + i * (math.pi / 4.0)
        gx = int(round(cx + 10.3 * math.cos(ang_peg)))
        gy = int(round(cy + 10.3 * math.sin(ang_peg)))
        cv.set(gx, gy, yl[5])

    # --- Top Red Pointer Clapper Bracket (x=13..18, y=2..8) ---
    cv.box(13, 2, 18, 4, wh[6], cw[1])
    cv.hline(14, 17, 4, rd[3])
    cv.hline(14, 17, 5, rd[4])
    cv.hline(15, 16, 6, rd[3])
    cv.hline(15, 16, 7, rd[2])
    cv.set(15, 3, sl[4])  # pivot pin

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c16-brochure-rack-ex (1x2 = 16x32, Form-Class C)
#    Slender silver metal zig-zag trade-show literature rack packed with
#    crisp colorful folded event catalogs & brochures
# ---------------------------------------------------------------------------
def gen_brochure_rack_ex() -> Image.Image:
    cv = Canvas(16, 32)
    sl, cw, wh, kr = R["steel"], R["coolwhite"], R["white"], R["kuro"]
    bl, nv, og, yl = R["blue"], R["navy"], R["orange"], R["yellow"]
    tl, pk, cr = R["teal"], R["pink"], R["cream"]
    pv = R["pavement"]

    # Ground contact shadow shifted bottom-right
    cv.rect(3, 27, 14, 30, pv[0])

    # --- Weighted Brushed-Aluminum Baseplate (x=2..13, y=25..29) ---
    # 4px 3/4 rectangular silver deck (y=25..28) + 1px front rim (y=29)
    cv.box(2, 25, 13, 28, sl[5], sl[1])
    cv.hline(3, 11, 26, cw[5])
    cv.hline(3, 12, 27, sl[4])
    cv.hline(2, 13, 29, sl[2])
    cv.set(2, 29, sl[0])
    cv.set(13, 29, sl[0])

    # --- Slender Silver Zig-Zag Accordion Side Struts (x=2..3 and x=12..13, y=4..26) ---
    # Rear dark support diagonals first (3/4 open-frame depth)
    for y0, y1 in ((5, 10), (11, 16), (17, 22), (22, 26)):
        cv.line(3, y0, 2, y1, sl[2])
        cv.line(12, y0, 13, y1, sl[1])

    # --- 4 Cascading Stepped Literature Trays Packed with Colorful Brochures (x=4..11) ---
    pockets = [
        # (y_top, y_lip, ramp_main, accent_col, header_col)
        (2, 7, bl, yl[5], wh[6]),    # Top: Cobalt COEX Keynote Catalog
        (8, 13, og, tl[5], cr[6]),   # 2nd: Coral Pop-Up Exhibition Guide
        (14, 19, tl, yl[4], wh[6]),  # 3rd: Emerald-Teal Floor Map Directory
        (20, 25, pk, nv[2], wh[6]),  # 4th: Blush-Pink Brand Lookbook
    ]
    for y_top, y_lip, rmp, acc, hdr in pockets:
        # Stacked brochure pages inside pocket (x=4..11, y=y_top..y_lip-1)
        cv.rect(4, y_top, 11, y_lip - 1, rmp[3])
        # Crisp white page-edge thickness along top & right of stack
        cv.hline(4, 10, y_top, wh[6])
        cv.vline(11, y_top, y_lip - 1, rmp[2])
        # Printed cover header stripe & vibrant graphic block
        cv.hline(5, 9, y_top + 1, hdr)
        cv.rect(5, y_top + 2, 7, y_top + 3, acc)
        cv.hline(8, 10, y_top + 3, rmp[5])
        # 1px brushed-silver front retaining tray lip + dark underside shadow
        cv.hline(3, 12, y_lip, sl[6])
        cv.set(12, y_lip, sl[4])
        if y_lip < 25:
            cv.hline(4, 11, y_lip + 1, kr[1])

    # Front bright zig-zag silver side arms & pivot joints (x=2..3 and x=12..13)
    zig_pts_l = [(3, 4), (2, 7), (3, 10), (2, 13), (3, 16), (2, 19), (3, 22), (3, 26)]
    zig_pts_r = [(12, 4), (13, 7), (12, 10), (13, 13), (12, 16), (13, 19), (12, 22), (12, 26)]
    for i in range(len(zig_pts_l) - 1):
        x0, y0 = zig_pts_l[i]
        x1, y1 = zig_pts_l[i + 1]
        cv.line(x0, y0, x1, y1, sl[5] if i % 2 == 0 else sl[3])
        rx0, ry0 = zig_pts_r[i]
        rx1, ry1 = zig_pts_r[i + 1]
        cv.line(rx0, ry0, rx1, ry1, sl[4] if i % 2 == 0 else sl[2])
    # Gleaming silver hinge pins at zig-zag vertices
    for py in (7, 13, 19, 25):
        cv.set(2, py, wh[6])
        cv.set(13, py, sl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c16-conference-stage (4x2 = 64x32, Form-Class A)
#    Modern tech-conference presentation setup: illuminated frosted-acrylic
#    keynote lectern (left) + three crisp white molded-shell panelist armchairs
#    (strictly obeying view34-pairs RIGHT lectern & view34-guide seat top 5 + legs)
# ---------------------------------------------------------------------------
def gen_conference_stage() -> Image.Image:
    cv = Canvas(64, 32)
    wh, cw, sl, kr = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    bl, nv, tl, gl = R["blue"], R["navy"], R["teal"], R["glass"]
    pv = R["pavement"]

    # =======================================================================
    # Left: Illuminated Frosted-Acrylic Keynote Lectern (x=3..17, y=3..29)
    # =======================================================================
    # Contact shadow
    cv.rect(4, 28, 19, 30, pv[0])

    # Sturdy 3/4 brushed-steel base plinth (x=3..17, y=25..29)
    cv.box(3, 25, 17, 27, sl[5], sl[1])
    cv.hline(4, 16, 26, cw[5])
    cv.hline(3, 17, 28, sl[3])
    cv.hline(3, 17, 29, sl[0])

    # Translucent backlit acrylic column (x=5..15, y=13..25)
    cv.box(5, 13, 15, 25, gl[4], bl[1])
    for y in range(13, 25):
        for x in range(6, 15):
            if x in (6, 14):
                c = sl[5] if x == 6 else sl[3]  # brushed aluminum vertical side rails
            elif (x + y) in (24, 25):
                c = gl[6]  # diagonal acrylic sheen
            else:
                c = bl[4] if y < 19 else bl[3]
            cv.set(x, y, c)
    # Sleek vertical backlit cyan/white LED architectural accent strip on lectern front
    cv.vline(9, 15, 22, nv[1])
    cv.vline(10, 15, 22, tl[5])
    cv.vline(11, 15, 22, wh[6])
    cv.hline(8, 12, 15, tl[4])
    cv.hline(8, 12, 22, bl[2])

    # Class A 6px Deep 3/4 Slanted Reading Deck (x=3..17, y=6..11) + LED Edge (y=12)
    cv.box(3, 6, 17, 11, wh[6], cw[1])
    for y in range(7, 11):
        cv.hline(4, 16, y, gl[6] if y < 9 else cw[5])
    # Open presenter notes / sleek silver laptop resting on reading deck (x=6..14, y=7..10)
    cv.rect(6, 7, 10, 10, wh[6])
    cv.hline(7, 9, 8, bl[3])
    cv.hline(7, 9, 9, cw[3])
    cv.rect(11, 8, 14, 10, kr[2])
    cv.hline(12, 13, 9, tl[5])
    # Glowing 1px electric-cyan LED edge strip (y=12) + 1px overhang shadow (y=13)
    cv.hline(3, 17, 12, tl[5])
    cv.hline(5, 15, 13, nv[1])

    # Twin slender black gooseneck microphones rising from top corners of lectern
    for mx, tip_dx in ((6, 1), (14, -1)):
        cv.vline(mx, 4, 6, kr[1])
        cv.set(mx + tip_dx, 3, kr[2])
        cv.set(mx + tip_dx * 2, 3, sl[5])  # silver mic capsule

    # =======================================================================
    # Right: Three Crisp White Molded-Shell Panelist Armchairs (x=20, 35, 50)
    # Each chair is 13px wide (x0..x0+12, y=7..29) facing forward in 3/4 view
    # with an explicit 5px 3/4 seat cushion top + 4 depth-offset steel legs!
    # =======================================================================
    for idx, x0 in enumerate((20, 35, 50)):
        x1 = x0 + 12

        # Ground contact shadow connecting chair legs
        cv.rect(x0 + 2, 28, x1, 30, pv[0])

        # Rear tapered steel legs (inset & ending higher at y=27, darker steel[1..2])
        cv.vline(x0 + 3, 23, 27, sl[1])
        cv.vline(x1 - 3, 23, 27, sl[1])

        # Front tapered chrome/steel legs (outer x0+2 & x1-2, reaching y=29, bright steel[5..6])
        for lx in (x0 + 2, x1 - 2):
            cv.vline(lx, 23, 29, sl[5])
            cv.set(lx, 24, wh[6])
            cv.set(lx, 29, kr[1])  # floor glide cap

        # Curved White Molded Outer Shell Backrest (x0+2..x1-2 at top y=8..12, widening into tub arms at y=13)
        cv.hline(x0 + 3, x1 - 3, 8, cw[2])
        cv.hline(x0 + 2, x1 - 2, 9, wh[6])  # bright 3/4 top rim of shell backrest
        for y in range(10, 16):
            lx_b = x0 + 2 if y < 13 else x0 + 1
            rx_b = x1 - 2 if y < 13 else x1 - 1
            cv.set(lx_b, y, cw[1])
            cv.set(rx_b, y, cw[0])
            for x in range(lx_b + 1, rx_b):
                if y == 10:
                    c = wh[6] if x < x0 + 8 else wh[5]
                elif x < x0 + 6:
                    c = wh[5]
                elif x < x0 + 9:
                    c = cw[4]
                else:
                    c = cw[3]
                cv.set(x, y, c)
        # Subtle lumbar cushion seam line across backrest
        cv.hline(x0 + 3, x1 - 3, 13, cw[3])

        # Class A 5px Deep 3/4 Upholstered Cobalt Seat Cushion (x0+2..x1-2, y=16..20)
        for y in range(16, 21):
            for x in range(x0 + 2, x1 - 1):
                if y == 16:
                    c = bl[3]  # recessed crease where seat meets backrest
                elif y == 20:
                    c = bl[5] if x < x0 + 9 else bl[4]  # bright front cushion crown
                else:
                    c = bl[4] if (x + y) % 4 != 0 else bl[5]
                cv.set(x, y, c)
        # 1px front cushion piping (y=21)
        cv.hline(x0 + 2, x1 - 2, 21, bl[2])

        # Sculpted White Shell Side Armrests (2px wide left x0..x0+1 & right x1-1..x1, y=13..22)
        for ay in range(13, 23):
            # Left armrest (3/4 top highlight at y=13..14)
            cv.set(x0, ay, cw[1] if ay > 13 else cw[3])
            cv.set(x0 + 1, ay, wh[6] if ay <= 15 else wh[5])
            # Right armrest
            cv.set(x1 - 1, ay, wh[6] if ay <= 14 else cw[4])
            cv.set(x1, ay, cw[0])

        # 2px Molded White Under-Seat Shell Apron (x0+1..x1-1, y=22..23)
        cv.hline(x0 + 1, x1 - 1, 22, wh[5])
        cv.hline(x0 + 2, x0 + 7, 22, wh[6])
        cv.hline(x0 + 1, x1 - 1, 23, cw[2])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c16-swag-bag-table (3x2 = 48x32, Form-Class A)
#     Black-skirted convention giveaway table neatly lined with canvas tote
#     bags, chilled bottled water bottles, and fanned printed lanyards
# ---------------------------------------------------------------------------
def gen_swag_bag_table() -> Image.Image:
    cv = Canvas(48, 32)
    kr, ap, sl = R["kuro"], R["asphalt"], R["steel"]
    wh, cw, cr, kn = R["white"], R["coolwhite"], R["cream"], R["kinari"]
    bl, nv, tl, gl, og, yl = R["blue"], R["navy"], R["teal"], R["glass"], R["orange"], R["yellow"]
    pv = R["pavement"]

    # Ground contact shadow
    cv.rect(5, 29, 46, 31, pv[0])
    cv.rect(44, 15, 46, 29, pv[0])

    # --- Class A 7px Deep 3/4 Fitted Black-Linen Tabletop (x=3..44, y=9..15) ---
    # Strictly rectangular outer left/right edges (no trapezoid!)
    cv.box(3, 9, 44, 15, kr[2], kr[0])
    for y in range(10, 15):
        for x in range(4, 44):
            cv.set(x, y, kr[3] if (x + y < 38) else kr[2])
    # 1px crisp front tabletop cloth fold highlight (y=16)
    cv.hline(3, 44, 16, kr[4])
    cv.set(3, 16, kr[1])
    cv.set(44, 16, kr[0])

    # --- Tailored Box-Pleated Black Table Skirt Front (x=3..44, y=17..29) ---
    cv.box(3, 17, 44, 29, kr[1], kr[0])
    for y in range(17, 29):
        for x in range(4, 44):
            m = (x - 4) % 4
            if m == 0:
                c = kr[0]  # deep vertical box-pleat shadow crease
            elif m == 1:
                c = kr[2] if y < 25 else ap[1]
            elif m == 2:
                c = ap[2] if y < 23 else kr[2]
            else:
                c = kr[1]
            cv.set(x, y, c)
    # Bottom skirt hem highlight & shadow (y=28..29)
    cv.hline(4, 43, 28, ap[1])
    cv.hline(3, 44, 29, kr[0])

    # --- Overhanging White-and-Cobalt Front Event Table Runner (x=14..33, y=14..25) ---
    # Runner drapes from tabletop edge (y=14..16) down front skirt (y=17..25)
    cv.rect(14, 14, 33, 15, cw[5])
    cv.hline(14, 33, 16, bl[4])
    cv.box(14, 17, 33, 25, wh[6], bl[2])
    cv.hline(15, 32, 24, wh[5])
    # Crisp 'SWAG' pixel lettering with clean 1px white margin all around (x=16..31, y=18..22)
    cv.glyph(16, 18, ["###", "#..", "###", "..#", "###"], bl[2])       # S (16..18)
    cv.glyph(20, 18, ["#..#", "#..#", "#.##", "####", "#..#"], bl[2])  # W (20..23)
    cv.glyph(25, 18, [".#.", "#.#", "###", "#.#", "#.#"], bl[2])       # A (25..27)
    cv.glyph(29, 18, ["###", "#..", "#.#", "#.#", "###"], bl[2])       # G (29..31)

    # --- Prop Group 1 (Left x=5..22, y=3..13): 3 Upright Ecru Canvas Conference Tote Bags ---
    tote_specs = [
        (5, bl[3], yl[5]),
        (11, og[4], wh[6]),
        (17, tl[3], yl[4]),
    ]
    for bx, logo_c, dot_c in tote_specs:
        # Contact shadow on dark cloth
        cv.hline(bx, bx + 5, 13, kr[0])
        # Arched canvas carry handles peeking at top (y=3..4)
        cv.hline(bx + 1, bx + 3, 3, cr[5])
        cv.set(bx + 1, 4, kn[3])
        cv.set(bx + 3, 4, kn[3])
        # Tote bag rectangular canvas body (x=bx..bx+4, y=5..12)
        cv.box(bx, 5, bx + 4, 12, cr[5], kn[1])
        cv.hline(bx + 1, bx + 3, 5, kn[2])  # 3/4 open bag mouth interior
        cv.vline(bx + 1, 6, 11, cr[6])      # sunlit left canvas fold
        cv.vline(bx + 4, 6, 12, kn[2])      # shaded right gusset
        # Screen-printed modern conference graphic square on front of tote
        cv.rect(bx + 1, 8, bx + 3, 10, logo_c)
        cv.set(bx + 2, 9, dot_c)

    # --- Prop Group 2 (Center-Right x=24..33, y=5..14): 2x3 Pack of Chilled Bottled Water ---
    # Back row of 3 bottles (y=5..11)
    for wx in (24, 27, 30):
        cv.set(wx + 1, 5, bl[4])             # blue screw cap
        cv.rect(wx, 6, wx + 2, 11, gl[5])    # clear water bottle
        cv.set(wx, 7, gl[6])
        cv.hline(wx, wx + 2, 8, bl[3])       # blue label band
    # Front row of 3 bottles offset +1px right & +2px down (y=7..13)
    for wx in (25, 28, 31):
        cv.hline(wx, wx + 2, 14, kr[0])      # bottle contact shadow
        cv.set(wx + 1, 7, wh[6])             # crisp white/blue cap glint
        cv.box(wx, 8, wx + 2, 13, gl[5], gl[2])
        cv.vline(wx, 8, 12, gl[6])           # bright water refraction highlight
        cv.hline(wx, wx + 2, 10, bl[4])      # cobalt mineral-water label
        cv.set(wx + 1, 10, wh[6])

    # --- Prop Group 3 (Right x=35..42, y=8..14): Fanned Printed Lanyards & Welcome Kits ---
    # Neat row of 3 welcome badge cards + coiled teal/orange lanyard ribbons on tabletop
    for idx, (lx, lcol) in enumerate(((35, tl[4]), (38, og[4]), (41, bl[4]))):
        # Coiled neck strap loop towards rear of table (y=8..10)
        cv.vline(lx, 8, 10, lcol)
        cv.set(lx + 1, 8, lcol)
        # Crisp white welcome pass card lying flat in 3/4 perspective (y=11..13)
        cv.rect(lx, 11, lx + 1, 13, wh[6])
        cv.hline(lx, lx + 1, 11, lcol)
        cv.hline(lx, lx + 1, 14, kr[0])

    return cv.im


ITEMS = [
    ("mo2k-c16-expo-booth-wall", "B", 5, 3, gen_expo_booth_wall),
    ("mo2k-c16-expo-reg-counter", "A", 4, 2, gen_expo_reg_counter),
    ("mo2k-c16-rollup-xbanner", "B", 2, 3, gen_rollup_xbanner),
    ("mo2k-c16-indie-game-kiosk", "B", 3, 3, gen_indie_game_kiosk),
    ("mo2k-c16-popup-plinth-set", "A", 3, 2, gen_popup_plinth_set),
    ("mo2k-c16-photozone-neon", "B", 4, 3, gen_photozone_neon),
    ("mo2k-c16-capsule-prize-wh", "C", 2, 3, gen_capsule_prize_wh),
    ("mo2k-c16-brochure-rack-ex", "C", 1, 2, gen_brochure_rack_ex),
    ("mo2k-c16-conference-stage", "A", 4, 2, gen_conference_stage),
    ("mo2k-c16-swag-bag-table", "A", 3, 2, gen_swag_bag_table),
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
        "Modern Objects 2000 - c16_b07 (Convention, Expo, Pop-Up Store & Event Booths) | 4x QA Sheet",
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
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
