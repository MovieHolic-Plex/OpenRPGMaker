#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c11_b02:
취조실·유치장·과학수사(CSI) 10종 (Interrogation, Holding Cell & Forensic CSI).

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json` (pv=0, av=0, #000000=0px)
and Form-Class A/B/C 3/4 orthographic perspective rules.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    doc = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hexes in doc["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError("Pure black is forbidden")
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()


class Canvas:
    """Pixel-exact RGBA canvas locked to fable-city.json."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c is None:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                assert c[3] == 255 and (c[0], c[1], c[2]) in ALLOWED_RGB, f"Illegal color {c}"
                self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int] | None) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int] | None) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, c)


# ---------------------------------------------------------------------------
# 1. mo2k-c11-interrog-table (48x32, Class A)
# Stark bolted stainless police interrogation table with 2 metal chairs,
# audio recorder, case folder, and spotlight pool
# ---------------------------------------------------------------------------
def gen_interrog_table() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    cr = R["cream"]
    yl = R["yellow"]
    rd = R["red"]
    nv = R["navy"]

    # Ground contact shadow pool (subtle dark slate under chairs & heavy bolted table)
    cv.rect(7, 25, 42, 29, asph[1])
    cv.hline(9, 40, 30, asph[0])
    cv.set(7, 25, None)
    cv.set(42, 29, None)

    # --- Two rear metal interrogation chairs facing south (strict 3/4 top thickness) ---
    for cx in (10, 28):
        # Outer backrest steel frame (10px wide: cx..cx+9, y=1..8)
        cv.hline(cx + 1, cx + 8, 1, st[1])          # back top outline
        cv.hline(cx + 1, cx + 8, 2, st[5])          # 2px 3/4 top backrest cap (lit)
        cv.hline(cx + 1, cx + 8, 3, st[3])          # front bevel of top rail
        cv.vline(cx, 2, 8, st[0])                   # left outer tube outline
        cv.vline(cx + 1, 2, 8, st[4])               # left steel post lit
        cv.vline(cx + 8, 2, 8, st[2])               # right steel post shaded
        cv.vline(cx + 9, 2, 8, ku[0])               # right outer tube outline
        # Curved dark slate metal backrest panel + vent slot
        cv.rect(cx + 2, 4, cx + 7, 6, ku[3])
        cv.hline(cx + 3, cx + 6, 4, ku[4])
        cv.hline(cx + 3, cx + 6, 6, ku[1])
        # Visible padded vinyl/metal seat peeking in front before table (y=7..8)
        cv.rect(cx + 1, 7, cx + 8, 8, nv[1])
        cv.hline(cx + 2, cx + 7, 7, nv[2])

    # --- Class A Stark Bolted Stainless Interrogation Table (x=5..42, vertical sides) ---
    # Back top edge (y=8)
    cv.hline(6, 41, 8, st[1])
    # Vertical left/right outer edges of entire table box (strictly vertical: x=5 & x=42)
    cv.vline(5, 9, 20, st[0])
    cv.vline(42, 9, 20, ku[0])

    # 9px deep flat rectangular stainless steel top deck (y=9..17)
    cv.rect(6, 9, 41, 17, st[3])
    # Brushed steel horizontal grain + subtle corner shading
    cv.rect(7, 9, 40, 10, st[4])
    cv.vline(6, 9, 17, st[4])
    cv.vline(41, 9, 17, st[2])

    # Dramatic overhead crime-noir spotlight pool across center of stainless tabletop
    for y in range(9, 18):
        dy = (y - 13.0) * 1.4
        for x in range(11, 37):
            dx = (x - 23.0) * 0.72
            d2 = dx * dx + dy * dy
            if d2 <= 20:
                if d2 <= 3.2:
                    cv.set(x, y, cr[6])
                elif d2 <= 6.5:
                    cv.set(x, y, cw[5])
                elif d2 <= 12.5:
                    cv.set(x, y, st[6])
                else:
                    cv.set(x, y, st[5])

    # Corner flush hex bolts on stainless tabletop
    for bx, by in ((7, 10), (40, 10), (7, 16), (40, 16)):
        cv.set(bx, by, st[2])
        cv.set(bx + (1 if bx < 20 else -1), by, st[5])

    # --- Props on Interrogation Table ---
    # 1) Bolted center handcuff anchor ring & gleaming steel handcuffs in spotlight (x=20..25, y=12..16)
    # Left cuff loop
    cv.rect(20, 12, 21, 13, st[4])
    cv.set(20, 12, wh_c := R["white"][6])
    # Chain link to center bolt
    cv.set(22, 14, st[3])
    # Right cuff loop
    cv.rect(23, 12, 24, 13, st[4])
    cv.set(23, 12, wh_c)
    # Center table anchor D-ring bolt
    cv.set(22, 15, st[2])
    cv.set(23, 15, cw[5])
    cv.set(23, 16, ku[1])
    cv.set(24, 16, st[5])

    # 2) Manila suspect case folder + mugshot clip & pen on left (x=9..19, y=10..15)
    cv.rect(10, 11, 19, 15, cr[1])       # folder drop shadow
    cv.rect(9, 10, 18, 14, cr[4])        # manila top cover
    cv.hline(9, 13, 10, cr[5])           # folder top tab
    cv.hline(10, 17, 14, cr[2])          # front thickness edge
    # White paper & red CONFIDENTIAL stamp peeking out
    cv.rect(11, 11, 17, 13, cw[5])
    cv.hline(12, 15, 11, rd[3])          # red stamp bar
    cv.set(16, 12, nv[3])                # tiny clipped mugshot square
    cv.set(16, 13, nv[2])
    cv.hline(12, 14, 13, ku[3])          # text line
    # Silver ballpoint pen beside folder
    cv.hline(11, 16, 16, ku[1])
    cv.set(12, 16, st[6])
    cv.set(15, 16, st[5])

    # 3) Police digital/cassette audio recorder in center-right (x=27..34, y=10..14)
    cv.rect(27, 10, 34, 14, ku[0])
    cv.rect(28, 10, 33, 12, ku[3])       # top face
    cv.hline(28, 33, 13, ku[1])          # front thickness
    # Twin micro-tape reels / silver speaker grille
    cv.set(29, 11, st[5])
    cv.set(31, 11, st[5])
    cv.set(30, 11, ku[1])
    # Glowing red REC indicator LED + mic aimed at suspect
    cv.set(33, 11, rd[4])
    cv.set(33, 10, rd[5])
    cv.set(28, 12, st[4])

    # 4) Stainless water cup on right (x=36..38, y=12..15)
    cv.rect(36, 12, 38, 15, st[2])
    cv.hline(36, 37, 12, cw[5])
    cv.vline(36, 13, 15, st[5])
    cv.set(39, 15, st[2])                # cup cast shadow

    # --- Front Bevel + Eave Shadow + Bolted Steel Apron (y=18..21) ---
    cv.hline(6, 41, 18, st[6])           # 1px crisp front bevel highlight
    cv.hline(17, 30, 18, cw[5])          # extra bright bevel under spotlight
    cv.hline(6, 41, 19, ku[1])           # 1px eave shadow under lip
    cv.rect(6, 20, 41, 21, st[2])        # 2px heavy steel apron
    cv.hline(7, 40, 20, st[3])
    for rx in (8, 16, 23, 24, 31, 39):
        cv.set(rx, 20, st[5])            # structural rivets

    # --- Heavy Floor-Bolted Industrial Legs + Rear Depth Legs (y=22..29) ---
    # Rear inset legs (darker, ending higher at y=26 for 3/4 depth)
    for lx in (12, 34):
        cv.rect(lx, 22, lx + 1, 26, ku[1])
        cv.vline(lx, 22, 25, st[1])
        cv.hline(lx - 1, lx + 2, 26, ku[0])

    # Under-table center handcuff floor-stanchion bar (x=22..25, y=22..27)
    cv.rect(22, 22, 25, 27, ku[1])
    cv.vline(23, 22, 27, st[3])
    cv.vline(24, 22, 27, st[2])
    cv.rect(21, 27, 26, 28, st[2])
    cv.set(21, 27, st[5])
    cv.set(26, 27, st[4])

    # Front heavy square steel legs (x=6..9 and x=38..41, y=22..29)
    for lx in (6, 38):
        cv.vline(lx, 22, 28, st[0])
        cv.vline(lx + 1, 22, 28, st[5])
        cv.vline(lx + 2, 22, 28, st[3])
        cv.vline(lx + 3, 22, 28, ku[1])
        # Wide floor-bolted steel flange plate
        cv.rect(lx - 1, 28, lx + 4, 29, ku[1])
        cv.hline(lx, lx + 3, 28, st[4])
        cv.set(lx, 28, st[6])            # left anchor bolt
        cv.set(lx + 3, 28, st[5])        # right anchor bolt

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c11-mugshot-backdrop (48x48, Class B)
# Classic lined height-chart police booking mugshot wall backdrop paired
# with a tripod camera and number slate
# ---------------------------------------------------------------------------
def gen_mugshot_backdrop() -> Image.Image:
    cv = Canvas(48, 48)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]

    # Ground shadow under backdrop platform & camera tripod
    cv.rect(4, 37, 32, 40, asph[0])
    cv.rect(29, 41, 45, 45, asph[1])
    cv.set(29, 41, None)
    cv.set(45, 41, None)

    # --- Rear-Left Standing Mugshot Height-Chart Backdrop (x=2..30, y=2..39) ---
    # Slim 2px 3/4 top aluminum frame cap (Class B rule: y=2..3)
    cv.hline(3, 29, 2, st[1])
    cv.hline(3, 29, 3, st[5])
    cv.hline(3, 29, 4, ku[1])
    # Strictly vertical left & right aluminum upright posts (x=2..3 and x=29..30)
    cv.vline(2, 3, 33, st[0])
    cv.vline(3, 4, 32, st[4])
    cv.vline(29, 4, 32, st[3])
    cv.vline(30, 3, 33, ku[0])

    # Navy POLICE DEPT top header banner (x=4..28, y=5..9)
    cv.rect(4, 5, 28, 9, nv[1])
    cv.hline(4, 28, 5, nv[2])
    cv.hline(4, 28, 9, nv[0])
    # Gold police star badge on left of banner (x=5..7, y=6..8)
    cv.rect(5, 6, 7, 8, yl[3])
    cv.set(6, 6, yl[5])
    cv.set(6, 7, yl[4])
    cv.set(5, 8, yl[2])
    # Crisp 3x3 pixel micro-lettering spelling "POLICE" (x=9..27, y=6..8)
    # P(9..11), O(13..15), L(17..18), I(20), C(22..23), E(25..27)
    for lx, ly in (
        (9, 6), (10, 6), (11, 6), (9, 7), (10, 7), (11, 7), (9, 8),           # P
        (13, 6), (14, 6), (15, 6), (13, 7), (15, 7), (13, 8), (14, 8), (15, 8), # O
        (17, 6), (17, 7), (17, 8), (18, 8),                                   # L
        (20, 6), (20, 7), (20, 8),                                            # I
        (22, 6), (23, 6), (22, 7), (22, 8), (23, 8),                          # C
        (25, 6), (26, 6), (27, 6), (25, 7), (26, 7), (25, 8), (26, 8), (27, 8), # E
    ):
        cv.set(lx, ly, cw[5] if ly < 8 else cw[4])

    # Height-Chart White Lined Backdrop Wall (x=4..28, y=10..31)
    cv.rect(4, 10, 28, 31, cw[5])
    # Subtle warm-left / cool-right vignette shading
    cv.rect(25, 10, 28, 31, cw[4])
    cv.rect(4, 28, 28, 31, cw[4])
    cv.hline(4, 28, 10, cw[2])           # header cast shadow

    # Horizontal metric height graduation lines every 3px (y=12, 15, 18, 21, 24, 27, 30)
    for idx, hy in enumerate((12, 15, 18, 21, 24, 27, 30)):
        major = (idx % 2 == 0)
        line_c = cw[1] if major else cw[2]
        cv.hline(4, 28, hy, line_c)
        # Left & right bold black/navy measurement tick bars
        cv.hline(4, 6 if major else 5, hy, nv[1])
        cv.hline(25 if major else 26, 28, hy, nv[1])
        # Sub-tick 1px marks between lines
        if hy + 1 < 31:
            cv.set(4, hy + 1, cw[2])
            cv.set(28, hy + 1, cw[2])
        # Tiny height number blocks on right margin (e.g. 190, 180, 170, 160)
        if major and hy <= 27:
            cv.set(22, hy - 1, nv[2])
            cv.set(23, hy - 1, nv[1])
            cv.set(24, hy - 1, nv[2])

    # Subtle head-alignment center crosshair on backdrop (x=16, y=14..18)
    cv.vline(16, 14, 18, cw[2])
    cv.hline(14, 18, 16, cw[2])

    # --- Booking Number Slate ("0419") on Twin-Leg Easel Stand at Left (x=5..13, y=24..36) ---
    # Slate board (black placard with white mugshot ID numbers & red date bar)
    cv.rect(5, 24, 13, 30, ku[0])
    cv.hline(5, 13, 24, st[4])           # top silver clip rail
    cv.set(9, 24, st[6])                 # center bulldog clip
    cv.rect(6, 25, 12, 29, ku[1])
    cv.hline(6, 12, 25, rd[3])           # red precinct/date header strip
    # Crisp white booking ID digits on black slate (y=27..28)
    for dx in (6, 8, 9, 11, 12):
        cv.set(dx, 27, wh[6])
        cv.set(dx, 28, cw[4])
    # Sturdy A-frame easel legs resting on left end of platform (y=31..35)
    cv.vline(6, 31, 35, ku[1])
    cv.vline(7, 31, 35, st[3])
    cv.vline(11, 31, 35, st[3])
    cv.vline(12, 31, 35, ku[0])

    # --- Deep 3/4 Standing Floor Platform Base with Yellow Footprint Stencils (y=32..39) ---
    cv.hline(3, 29, 32, ku[1])           # back crease at wall base
    # 5px deep 3/4 platform top deck (y=33..37, x=2..30)
    cv.rect(3, 33, 29, 37, asph[3])
    cv.hline(3, 29, 33, asph[4])
    cv.vline(2, 33, 39, ku[0])
    cv.vline(30, 33, 39, ku[0])
    # Re-seat easel feet cleanly on platform deck
    cv.rect(6, 33, 7, 35, ku[1])
    cv.set(7, 34, st[3])
    cv.rect(11, 33, 12, 35, ku[1])
    cv.set(11, 34, st[3])
    # Yellow suspect foot-position shoe stencils in center (x=15..16 & x=18..19, y=34..36)
    cv.rect(15, 34, 16, 36, yl[4])
    cv.set(15, 34, yl[5])
    cv.rect(18, 34, 19, 36, yl[4])
    cv.set(18, 34, yl[5])
    # Center yellow T-mark line
    cv.hline(14, 20, 37, yl[3])
    # Front platform edge + hazard riser (y=38..39)
    cv.hline(3, 29, 38, st[4])           # 1px crisp front bevel
    cv.hline(3, 29, 39, ku[1])           # front dark base trim
    for hx in range(4, 29, 4):
        cv.hline(hx, min(hx + 1, 28), 39, yl[3])

    # --- Foreground Right: Police Booking Tripod Camera & Flash Unit (x=28..45, y=15..45) ---
    # Top hot-shoe studio flash strobe unit (x=35..40, y=15..19)
    cv.rect(35, 15, 40, 19, ku[0])
    cv.hline(36, 39, 15, ku[4])          # 3/4 top edge of flash
    cv.rect(35, 16, 38, 18, cw[5])       # bright white flash diffuser aimed left-up
    cv.set(36, 17, wh[6])
    cv.vline(39, 16, 18, ku[2])
    cv.rect(37, 19, 38, 20, st[3])       # hot-shoe mount neck

    # Camera main DSLR/medium-format body (x=32..42, y=21..28)
    cv.rect(32, 21, 42, 28, ku[0])
    # 3px 3/4 top plate of camera body (y=21..23)
    cv.rect(33, 21, 41, 23, ku[4])
    cv.hline(33, 40, 21, ku[5])
    cv.set(35, 21, st[6])                # silver shutter dial
    cv.set(40, 22, rd[4])                # recording/power LED
    # Rear/side camera body + glowing LCD live-view screen (y=24..27)
    cv.rect(33, 24, 41, 27, ku[2])
    cv.rect(36, 24, 40, 26, gl[3])       # live-view LCD screen
    cv.set(37, 24, gl[6])
    cv.set(38, 25, cw[5])                # tiny suspect silhouette on LCD
    cv.set(38, 26, nv[4])

    # Protruding camera telephoto lens barrel aimed toward mugshot backdrop (x=28..32, y=23..27)
    cv.rect(28, 23, 32, 27, ku[0])
    cv.hline(29, 32, 23, st[4])          # silver lens ring top
    cv.rect(29, 24, 32, 26, ku[2])
    cv.vline(31, 23, 27, yl[3])          # gold/amber focus ring stripe
    cv.vline(28, 24, 26, gl[4])          # cyan glass front element
    cv.set(28, 24, gl[6])                # lens specular glint

    # Pan-tilt tripod head & handle (x=35..43, y=28..31)
    cv.rect(35, 28, 39, 30, st[3])
    cv.set(36, 29, st[5])
    cv.hline(40, 43, 29, ku[2])          # pan handle sticking out right
    cv.set(44, 30, ku[1])

    # Three open slender metal tripod legs with 3/4 depth offset (y=31..45)
    # 1) Rear-center leg (shorter, darker, steps back to y=41)
    for i in range(11):
        lx = 36 - (i // 3)
        ly = 31 + i
        cv.set(lx, ly, ku[1])
        cv.set(lx + 1, ly, st[2])
    cv.rect(32, 41, 34, 41, ku[0])       # rear rubber foot

    # 2) Front-left leg (lit steel, extends down-left to x=30, y=45)
    for i in range(15):
        lx = 35 - (i * 5) // 14
        ly = 31 + i
        cv.set(lx, ly, ku[0])
        cv.set(lx + 1, ly, st[5] if i < 9 else st[4])
    cv.rect(29, 44, 31, 45, ku[0])       # front-left rubber foot

    # 3) Front-right leg (lit steel, extends down-right to x=43, y=45)
    for i in range(15):
        lx = 38 + (i * 5) // 14
        ly = 31 + i
        cv.set(lx, ly, st[4])
        cv.set(lx + 1, ly, ku[0])
    cv.rect(43, 44, 44, 45, ku[0])       # front-right rubber foot

    # Center tripod spreader brace at y=36
    cv.hline(34, 40, 36, ku[2])
    cv.vline(37, 31, 37, st[3])

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c11-jail-cell-bars (48x48, Class C)
# Heavy gunmetal-steel police holding-cell vertical bar partition with
# sliding lock door and food-tray slot
# ---------------------------------------------------------------------------
def gen_jail_cell_bars() -> Image.Image:
    cv = Canvas(48, 48)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    yl = R["yellow"]
    rd = R["red"]
    gr = R["green"]
    cw = R["coolwhite"]

    # --- Floor Threshold & Cast Bar Shadows (y=41..46) ---
    # Heavy steel bottom floor channel track (x=1..46, y=41..44)
    cv.rect(1, 41, 46, 44, ku[0])
    cv.hline(2, 45, 41, st[4])           # 2px 3/4 top surface of threshold sill
    cv.hline(2, 45, 42, st[3])
    cv.hline(2, 45, 43, ku[2])           # front face of threshold

    # Cast diagonal bar shadows onto floor below threshold (y=45..46)
    cv.hline(2, 46, 45, asph[1])
    for bx in (4, 8, 12, 16, 20, 24, 28, 32, 36, 40, 44):
        cv.hline(bx, min(bx + 2, 46), 46, asph[0])

    # --- Heavy Gunmetal Overhead Structural Beam & Sliding Roller Track (y=2..8) ---
    cv.rect(1, 2, 46, 8, ku[0])
    # 3px 3/4 top plane of steel header I-beam (y=3..5)
    cv.rect(2, 3, 45, 5, st[4])
    cv.hline(2, 45, 3, st[5])
    # Bolted ceiling mounting plates along top beam
    for mx in (3, 22, 41):
        cv.rect(mx, 2, mx + 3, 4, st[3])
        cv.set(mx + 1, 3, st[6])
        cv.set(mx + 2, 3, ku[1])
    # Front face of header beam + sliding door overhead rail track (y=6..8)
    cv.hline(2, 45, 6, ku[3])
    cv.hline(15, 45, 7, st[5])           # exposed bright steel roller rail
    cv.hline(2, 14, 7, ku[2])

    # --- Left & Right Fixed Heavy Partition Sections (x=2..16 and x=37..45) ---
    # Heavy square outer anchor posts (x=2..4 and x=43..45, y=8..42)
    for px in (2, 43):
        cv.vline(px, 8, 42, ku[0])
        cv.vline(px + 1, 8, 42, st[4])
        cv.vline(px + 2, 8, 42, ku[2])
        # Wall anchor bolt ears
        for wy in (13, 26, 37):
            side_x = 1 if px == 2 else 46
            cv.rect(min(px, side_x), wy, max(px, side_x), wy + 1, st[3])
            cv.set(side_x, wy, st[5])

    # Mid-height horizontal flat steel cross-brace on fixed sections (y=23..25)
    cv.rect(4, 23, 16, 25, ku[1])
    cv.hline(4, 16, 23, st[4])           # 1px 3/4 top edge
    cv.hline(4, 16, 24, ku[3])
    cv.rect(37, 23, 43, 25, ku[1])
    cv.hline(37, 43, 23, st[4])
    cv.hline(37, 43, 24, ku[3])

    # Fixed vertical cylindrical gunmetal bars (2px wide, transparent gaps between!)
    for bx in (7, 11, 15, 39):
        cv.vline(bx, 9, 41, st[3])       # left cylindrical highlight
        cv.vline(bx + 1, 9, 41, ku[1])   # right cylindrical shadow
        # Specular metallic gleam band near upper third
        cv.vline(bx, 12, 17, st[5])
        # Rivet collar where bar passes through mid crossbar
        cv.set(bx, 24, st[5])
        cv.set(bx + 1, 24, ku[0])

    # Lower solid riveted steel kick-plate on fixed left wall (x=4..16, y=36..41)
    cv.rect(4, 36, 16, 41, ku[1])
    cv.hline(4, 16, 36, st[4])
    cv.rect(5, 37, 15, 40, ku[2])
    for rx in (6, 10, 14):
        cv.set(rx, 38, st[4])

    # --- Center/Right Sliding Cell Door (x=17..36, y=6..44, offset forward in 3/4) ---
    # Two overhead steel trolley roller hangers riding on the track (x=19..21 & x=32..34)
    for tx in (19, 32):
        cv.rect(tx, 5, tx + 2, 8, ku[0])
        cv.set(tx + 1, 6, st[6])         # steel roller wheel
        cv.set(tx + 1, 7, st[4])

    # Sliding door top & bottom rails + left/right heavy door stiles
    cv.rect(17, 8, 36, 10, ku[0])
    cv.hline(18, 35, 8, st[5])           # 3/4 top edge of sliding door frame
    cv.hline(18, 35, 9, st[3])
    cv.rect(17, 41, 36, 44, ku[0])
    cv.hline(18, 35, 41, st[5])
    cv.hline(18, 35, 42, st[3])

    # Left & right vertical door stiles (x=17..19 and x=34..36)
    cv.vline(17, 8, 44, ku[0])
    cv.vline(18, 9, 43, st[5])
    cv.vline(19, 9, 43, ku[2])
    cv.vline(34, 9, 43, st[4])
    cv.vline(35, 9, 43, ku[2])
    cv.vline(36, 8, 44, ku[0])

    # Sliding door vertical cell bars (x=22..23, 26..27, 30..31) — open above & below food hatch!
    for bx in (22, 26, 30):
        # Upper segment (y=11..21)
        cv.vline(bx, 11, 21, st[4])
        cv.vline(bx + 1, 11, 21, ku[1])
        cv.vline(bx, 13, 17, st[6])      # bright foreground steel sheen
        # Lower segment (y=31..40)
        cv.vline(bx, 31, 40, st[4])
        cv.vline(bx + 1, 31, 40, ku[1])
        cv.vline(bx, 33, 36, st[5])

    # --- Heavy Prison Deadbolt Lock Box (x=16..22, y=21..29) ---
    cv.rect(16, 21, 22, 29, ku[0])
    cv.hline(17, 21, 21, st[5])          # 2px 3/4 top cap of lock housing
    cv.hline(17, 21, 22, st[4])
    cv.rect(17, 23, 21, 28, st[3])
    # Brass prison key escutcheon plate + keyhole
    cv.rect(18, 24, 20, 27, yl[3])
    cv.set(18, 24, yl[5])
    cv.set(19, 25, ku[0])                # keyhole circle
    cv.set(19, 26, ku[0])                # keyhole slot
    # Red locked status indicator dot + vertical pull handle
    cv.set(21, 23, rd[4])
    cv.vline(21, 18, 20, st[6])          # grab bar above lock

    # --- Food-Tray Pass-Through Slot & Folded-Down Stainless Tray Shelf (x=22..34, y=22..30) ---
    cv.rect(22, 22, 34, 30, ku[0])
    cv.hline(23, 33, 22, st[5])          # top rim of food-slot frame
    # Dark open pass-through slot aperture clearly visible at top (y=23..25)
    cv.rect(23, 23, 33, 25, asph[0])
    cv.hline(23, 33, 23, ku[0])
    # Folded-down 3/4 stainless steel tray shelf protruding forward (y=26..29)
    cv.rect(23, 26, 33, 28, st[5])       # 3px 3/4 shelf top surface
    cv.hline(24, 32, 29, st[3])          # front lip of tray shelf
    # Tiny aluminum meal tray & soup cup resting on the folded-out shelf (y=26..28)
    cv.rect(24, 26, 29, 28, cw[4])
    cv.hline(24, 28, 26, cw[5])
    cv.set(25, 27, yl[4])                # food compartment 1
    cv.set(27, 27, rd[3])                # food compartment 2
    cv.rect(31, 25, 32, 27, st[6])       # metal cup
    cv.set(31, 25, cw[5])

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c11-jail-bunk-bench (48x32, Class A)
# Bolted grey steel holding-cell bench bunk topped with a neatly folded
# olive-grey wool blanket and flat pillow
# ---------------------------------------------------------------------------
def gen_jail_bunk_bench() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    md = R["midori"]
    ms = R["moss"]
    nv = R["navy"]

    # Ground contact shadow under bolted bunk & pedestal legs
    cv.rect(4, 24, 44, 29, asph[1])
    cv.hline(6, 43, 30, asph[0])

    # --- Rear Wall-Bolted Steel Mounting Angle Bracket (x=3..44, y=5..6) ---
    cv.hline(4, 43, 5, st[1])
    cv.hline(4, 43, 6, st[4])
    for bx in range(6, 43, 6):
        cv.set(bx, 6, st[6])             # wall anchor hex bolts
        cv.set(bx + 1, 6, ku[1])

    # --- Class A Holding-Cell Steel Bench Bunk (x=3..44, strictly vertical sides) ---
    cv.vline(3, 6, 21, st[0])
    cv.vline(44, 6, 21, ku[0])

    # 10px deep flat rectangular 3/4 top sleeping deck (y=7..16)
    cv.rect(4, 7, 43, 16, st[3])
    cv.hline(4, 43, 7, st[4])
    cv.vline(4, 7, 16, st[4])
    cv.vline(43, 7, 16, st[2])
    # Subtle stamped longitudinal steel ribs & flush corner rivets in exposed center deck
    for ry in (10, 14):
        cv.hline(17, 25, ry, st[2])
        cv.hline(17, 25, ry + 1, st[4])

    # --- Flat Institutional White Pillow on Left (x=6..16, y=8..15) ---
    cv.hline(7, 16, 15, st[2])           # pillow cast shadow on steel deck
    cv.vline(16, 9, 15, st[2])
    cv.rect(6, 8, 15, 14, cw[1])
    # 4px 3/4 pillow top face (y=8..11) + 2px plump front seam (y=12..13)
    cv.rect(7, 8, 14, 11, cw[4])
    cv.rect(7, 8, 12, 10, cw[5])         # warm top-left highlight
    cv.hline(7, 14, 12, cw[3])           # front rounded thickness
    cv.hline(7, 14, 13, cw[2])           # pillow seam crease
    cv.set(11, 10, cw[3])                # subtle head indent dimple
    cv.set(12, 10, cw[3])

    # --- Neatly Folded Olive-Grey Wool Prison Blanket on Right (x=27..41, y=7..16) ---
    cv.vline(26, 8, 15, st[2])           # subtle shadow on left
    cv.rect(27, 7, 41, 16, md[1])        # dark olive wool outline
    # 6px 3/4 top surface of folded wool blanket (y=8..12)
    cv.rect(28, 8, 40, 12, md[4])
    cv.rect(28, 8, 37, 10, md[5])        # top-left soft wool nap highlight
    # Classic dark institutional stripe woven across wool blanket
    cv.hline(28, 40, 11, md[2])
    cv.hline(28, 39, 10, ms[3])
    # Subtle wool weave texture dots
    for wx in (30, 34, 38):
        cv.set(wx, 9, ms[4])
    # 3px layered front folded edge showing 2 stacked blanket plies (y=13..15)
    cv.hline(28, 40, 13, md[3])          # top ply front roll
    cv.hline(28, 40, 14, md[1])          # fold shadow crease between plies
    cv.hline(28, 40, 15, md[3])          # lower ply front roll
    cv.set(41, 9, md[2])                 # right fold loop
    cv.set(41, 13, md[2])

    # --- Front Rolled Steel Edge + Eave Shadow + Heavy Apron (y=17..21) ---
    cv.hline(4, 43, 17, st[5])           # 1px crisp front bevel
    cv.hline(5, 25, 17, st[6])           # top-left steel sheen
    cv.hline(4, 43, 18, ku[1])           # 1px under-lip eave shadow
    cv.rect(4, 19, 43, 21, st[2])        # 3px heavy structural steel channel apron
    cv.hline(4, 43, 19, st[3])
    for rx in (6, 15, 24, 33, 41):
        cv.set(rx, 20, st[5])
        cv.set(rx + 1, 20, ku[1])

    # --- Heavy Bolted Steel Pedestal Legs & Under-Bunk Prison Slippers (y=22..29) ---
    # Deep recessed shadow immediately beneath bunk apron
    cv.hline(6, 41, 22, asph[0])
    cv.rect(10, 23, 37, 26, asph[1])

    # Three heavy floor-bolted steel stanchion legs (left x=5..9, center x=22..25, right x=38..42)
    for lx, lw in ((5, 5), (22, 4), (38, 5)):
        x1 = lx + lw - 1
        cv.rect(lx, 22, x1, 28, ku[0])
        cv.vline(lx + 1, 22, 27, st[4])
        for cx in range(lx + 2, x1):
            cv.vline(cx, 22, 27, st[2])
        # Bolted floor flange plate (y=28..29)
        cv.rect(lx - 1, 28, x1 + 1, 29, ku[0])
        cv.hline(lx, x1, 28, st[4])
        cv.set(lx, 28, st[6])
        cv.set(x1, 28, st[5])

    # Storytelling detail under left bay: pair of institutional navy rubber slides (x=12..18, y=25..28)
    for sx in (12, 16):
        cv.rect(sx, 25, sx + 2, 28, nv[1])
        cv.hline(sx, sx + 2, 26, nv[4])  # strap across slide
        cv.set(sx + 1, 25, ku[2])        # footbed

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c11-oneway-obs-desk (48x32, Class B)
# Dark observation-room desk under a mirrored glass panel with twin recording
# monitors, audio mixer, and headphones
# ---------------------------------------------------------------------------
def gen_oneway_obs_desk() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    gl = R["glass"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    cw = R["coolwhite"]

    # Ground shadow under console desk
    cv.rect(3, 27, 45, 30, asph[0])

    # --- Upper One-Way Mirrored Glass Observation Window Panel (x=2..45, y=1..14) ---
    # Class B slim 2px 3/4 top aluminum/acoustic frame cap (y=1..2)
    cv.hline(3, 44, 1, ku[1])
    cv.hline(3, 44, 2, ku[5])
    cv.rect(2, 3, 45, 14, ku[0])
    cv.vline(3, 3, 13, ku[3])
    cv.vline(44, 3, 13, ku[2])
    cv.hline(3, 44, 13, st[3])           # stainless window sill ledge

    # Dark reflective crime-noir one-way mirror glass (x=4..43, y=4..12)
    cv.rect(4, 4, 43, 12, gl[0])
    cv.rect(5, 4, 42, 7, gl[1])
    # Dim ghostly hint of lit interrogation room beyond the one-way glass (center-left)
    cv.rect(19, 6, 28, 10, gl[2])
    cv.hline(22, 25, 5, yl[3])           # distant overhead interrogation spotlight
    cv.set(23, 6, yl[5])
    # Crisp diagonal mirror glass reflection streaks across window
    for i in range(9):
        cv.set(7 + i, 4 + i, gl[3])
        cv.set(8 + i, 4 + i, gl[4])
        if 4 + i <= 11:
            cv.set(29 + i, 4 + i, gl[3])
    # Glowing red "REC / ON AIR" tally lamp in upper-right corner of glass frame (x=37..42, y=4..5)
    cv.rect(37, 4, 42, 5, rd[1])
    cv.hline(38, 41, 4, rd[4])
    cv.set(39, 4, rd[5])

    # --- Lower Dark Observation Console Desk (x=3..44, y=15..30, strictly vertical sides) ---
    cv.vline(3, 15, 29, ku[0])
    cv.vline(44, 15, 29, ku[0])
    # 6px deep 3/4 dark slate console tabletop (y=15..20)
    cv.rect(4, 15, 43, 20, ku[2])
    cv.hline(4, 43, 15, ku[3])
    cv.vline(4, 15, 20, ku[4])

    # --- Twin Slim Recording Monitors (Class B: 1px slim top bezel, NO thick CRT brow!) ---
    # Monitor 1 (Left: CCTV Interrogation Quad Feed, x=5..16, y=9..17)
    cv.rect(5, 9, 16, 16, ku[0])
    cv.hline(6, 15, 9, st[4])            # 1px slim top bezel edge
    cv.rect(6, 10, 15, 15, gl[2])        # screen glass
    # CCTV split-screen UI + live camera feed
    cv.vline(11, 10, 15, gl[0])
    cv.hline(11, 15, 12, gl[0])
    cv.rect(7, 11, 10, 14, gl[4])        # main camera feed lit area
    cv.set(8, 12, cw[5])                 # subject head dot
    cv.rect(8, 13, 9, 14, ku[1])         # subject shoulders
    cv.set(14, 10, rd[4])                # REC dot
    cv.hline(12, 14, 14, gr[4])          # timecode bar
    # Monitor 1 slim neck & base on desk
    cv.rect(10, 16, 11, 17, ku[3])
    cv.hline(8, 13, 18, ku[4])

    # Monitor 2 (Center: Dual-Channel Audio Waveform & Timecode, x=18..29, y=9..17)
    cv.rect(18, 9, 29, 16, ku[0])
    cv.hline(19, 28, 9, st[4])           # 1px slim top bezel edge
    cv.rect(19, 10, 28, 15, ku[1])       # dark DAW waveform screen
    # Glowing cyan & green stereo waveform tracks
    for wx, wh_up in enumerate((0, 1, 2, 1, 0, 2, 1, 1)):
        x = 20 + wx
        cv.set(x, 12 - (wh_up // 2), tl[4])
        cv.set(x, 12, tl[5])
        cv.set(x, 14, gr[4] if wx % 2 == 0 else gr[3])
    cv.vline(25, 10, 15, rd[4])          # red playhead cursor line
    cv.rect(23, 16, 24, 17, ku[3])
    cv.hline(21, 26, 18, ku[4])

    # --- Gooseneck Talkback Mic + Multi-Channel Audio Mixer + Studio Headphones ---
    # Gooseneck talkback mic (x=30, y=13..18)
    cv.set(30, 18, ku[4])
    cv.vline(30, 14, 17, st[4])
    cv.set(29, 13, ku[1])
    cv.set(29, 14, rd[4])                # talkback live ring

    # 4-channel Audio Mixing Console (x=32..39, y=15..19)
    cv.rect(32, 15, 39, 19, ku[0])
    cv.hline(32, 39, 15, ku[3])
    cv.rect(33, 16, 38, 18, ku[1])
    # Glowing green/yellow/red VU meter LEDs at top of mixer
    cv.set(33, 15, gr[4])
    cv.set(34, 15, gr[5])
    cv.set(35, 15, yl[4])
    cv.set(37, 15, rd[4])
    # 3 distinct vertical fader channels with crisp slider caps
    for fx, fy in ((33, 17), (35, 16), (37, 17)):
        cv.vline(fx, 16, 18, ku[3])
        cv.set(fx, fy, cw[5])

    # Coiled Studio Monitor Headphones on right end of desk (x=40..43, y=15..19)
    cv.hline(41, 42, 15, st[4])          # silver headband arch
    cv.set(40, 16, ku[4])
    cv.set(43, 16, ku[4])
    cv.rect(40, 17, 41, 18, ku[1])       # left padded earcup
    cv.set(40, 17, st[5])
    cv.rect(42, 17, 43, 18, ku[1])       # right padded earcup
    cv.set(43, 17, st[4])
    cv.set(41, 19, ku[0])                # coiled cord

    # --- Front Desk Bevel + Lower Rack-Mount DVR Bay & Knee Well (y=21..29) ---
    cv.hline(4, 43, 21, st[4])           # 1px crisp front edge bevel
    cv.hline(4, 43, 22, ku[0])           # 1px eave shadow

    # Left side: recessed dark operator knee-well & cable management (x=4..26, y=23..29)
    cv.rect(4, 23, 6, 29, ku[2])         # left desk side pillar
    cv.vline(4, 23, 29, ku[3])
    cv.rect(7, 23, 26, 28, asph[0])      # deep shadow knee-well
    cv.hline(7, 26, 23, ku[1])

    # Right side: 19-inch Rack-Mount Evidence DVR / Timecode Recorders (x=27..43, y=23..29)
    cv.rect(27, 23, 43, 29, ku[2])
    cv.vline(27, 23, 29, ku[3])
    # Two stacked 1U black rack recorder units
    for ry in (24, 27):
        cv.rect(29, ry, 41, ry + 1, ku[0])
        cv.set(28, ry, st[4])            # left rack ear
        cv.set(42, ry, st[4])            # right rack ear
        cv.hline(30, 33, ry, tl[4])      # glowing cyan timecode digits
        cv.set(35, ry, gr[4])            # status LED
        cv.set(37, ry, rd[4] if ry == 24 else yl[4])
        cv.hline(39, 40, ry, st[3])      # disc slot

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c11-fingerprint-kiosk (32x32, Class B)
# Modern police booking station digital fingerprint glass scanner unit with
# glowing cyan platen and slim monitor
# ---------------------------------------------------------------------------
def gen_fingerprint_kiosk() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    gl = R["glass"]
    tl = R["teal"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]

    # Ground contact shadow
    cv.rect(5, 28, 28, 30, asph[1])
    cv.hline(6, 27, 31, asph[0])

    # --- Upper Slim Live-Scan ID Monitor (x=6..25, y=1..11, Class B 1-2px slim bezel) ---
    cv.hline(7, 24, 1, ku[1])
    cv.hline(7, 24, 2, st[5])            # 1px slim 3/4 top edge of flat LCD
    cv.rect(6, 3, 25, 10, ku[0])
    cv.vline(6, 2, 10, ku[3])
    # Screen UI (x=8..23, y=4..9): dark navy biometric screen
    cv.rect(8, 4, 23, 9, nv[0])
    # Left screen pane: concentric glowing cyan fingerprint whorl arches (x=9..14, y=4..9)
    cv.rect(9, 4, 14, 9, tl[0])
    cv.hline(10, 13, 4, tl[4])
    cv.vline(9, 5, 8, tl[3])
    cv.vline(14, 5, 8, tl[3])
    cv.hline(11, 12, 6, tl[5])
    cv.vline(11, 7, 8, wh[6])            # vertical whorl core ridge
    cv.vline(12, 7, 8, tl[4])
    cv.set(10, 9, tl[3])
    cv.set(13, 9, tl[3])
    # Right screen pane: 10-finger roll checklist & green MATCH bar (x=16..22, y=4..9)
    cv.hline(16, 22, 4, cw[4])           # ID header
    for fx in range(16, 21):
        cv.set(fx, 6, gr[4])             # 5 left-hand verified boxes
        cv.set(fx, 7, gr[4] if fx < 20 else yl[4])
    cv.hline(16, 22, 9, gr[4])           # "MATCH OK" status bar
    cv.set(22, 6, rd[4])

    # Monitor mounting neck onto scanner deck (x=14..17, y=11..12)
    cv.rect(14, 11, 17, 12, ku[2])
    cv.vline(15, 11, 12, st[4])

    # --- Middle 6px Deep 3/4 Live-Scan Platen Deck (x=4..27, y=12..17, strictly vertical sides) ---
    cv.vline(4, 12, 29, st[0])
    cv.vline(27, 12, 29, ku[0])
    cv.hline(5, 13, 12, st[2])
    cv.hline(18, 26, 12, st[2])

    # 6px deep 3/4 sloped/flat ergonomic scanner deck (y=13..17)
    cv.rect(5, 13, 26, 17, cw[3])
    cv.hline(5, 26, 13, cw[4])
    cv.vline(5, 13, 17, cw[5])

    # Glowing Cyan Optical Prism Fingerprint Platen on Left-Center (x=7..16, y=13..16)
    cv.rect(7, 13, 16, 16, ku[1])        # dark optical gasket bezel
    cv.rect(8, 14, 15, 15, tl[4])        # glowing cyan platen glass
    cv.hline(8, 13, 14, tl[5])
    cv.set(9, 14, wh[6])                 # bright prism glint
    cv.set(10, 14, gl[6])
    cv.vline(13, 14, 15, rd[4])          # active red laser scan bar across platen!
    # Ergonomic dark wrist rest pad below platen
    cv.hline(8, 15, 17, ku[2])

    # Right side of deck: palm/card reader + status LEDs + sanitizing wipe canister (x=18..25)
    cv.rect(18, 14, 21, 16, ku[2])       # ID card / keypad pad
    cv.set(19, 14, gr[5])                # ready LED
    cv.set(20, 14, yl[4])
    cv.set(19, 15, cw[4])
    cv.set(20, 15, cw[3])
    # Mini cylindrical wipe canister in cup-recess on far right (x=23..25, y=12..16)
    cv.rect(23, 13, 25, 16, cw[5])
    cv.vline(25, 13, 16, cw[2])
    cv.hline(23, 25, 12, nv[3])          # blue dispenser cap
    cv.set(24, 11, wh[6])                # tiny pop-up wipe tip!

    # --- Front Counter Edge + Police Navy Stripe + Steel Pedestal Cabinet (y=18..29) ---
    cv.hline(5, 26, 18, wh[6])           # 1px crisp front edge highlight
    cv.hline(5, 26, 19, nv[2])           # authoritative police navy band
    cv.hline(5, 15, 19, nv[3])
    cv.hline(5, 26, 20, st[1])           # 1px eave shadow

    # Brushed steel cabinet front (y=21..28)
    cv.rect(5, 21, 26, 28, st[3])
    cv.vline(5, 21, 28, st[4])
    cv.vline(26, 21, 28, st[2])
    cv.vline(15, 21, 28, st[1])          # double-door center seam
    cv.vline(16, 21, 28, st[4])

    # Recessed vertical chrome handles
    cv.vline(13, 23, 25, st[5])
    cv.vline(18, 23, 25, st[5])

    # Official gold police badge decal on left door (x=8..10, y=23..25)
    cv.rect(8, 23, 10, 25, yl[3])
    cv.set(9, 23, yl[5])
    cv.set(9, 24, yl[4])

    # Cooling louver vents on right door (x=20..24, y=24..27)
    for vy in (24, 26):
        cv.hline(20, 24, vy, st[1])
        cv.hline(20, 24, vy + 1, st[4])

    # Recessed dark kick-base (y=29..30)
    cv.rect(5, 29, 26, 30, ku[1])
    cv.hline(5, 26, 30, ku[0])

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c11-csi-evidence-kit (32x32, Class C)
# Open aluminum forensic CSI briefcase surrounded by numbered yellow
# crime-scene evidence tents and dusting brush
# ---------------------------------------------------------------------------
def gen_csi_evidence_kit() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    nv = R["navy"]
    wd = R["wood"]
    cr = R["cream"]

    # Ground shadows under open aluminum briefcase & yellow evidence tents
    cv.rect(3, 19, 23, 23, asph[1])
    cv.rect(23, 14, 30, 17, asph[1])
    cv.rect(21, 25, 29, 28, asph[1])

    # --- Open Brushed-Aluminum Forensic CSI Briefcase (x=2..22, y=2..22) ---
    # 1) Upright Open Lid at Rear (x=2..22, y=2..11)
    cv.rect(2, 2, 22, 11, st[1])
    # 2px 3/4 top aluminum rim + chrome corner guards
    cv.hline(3, 21, 2, st[5])
    cv.hline(3, 21, 3, st[4])
    cv.rect(2, 2, 3, 3, cw[5])           # left chrome corner cap
    cv.rect(21, 2, 22, 3, st[5])         # right chrome corner cap
    cv.vline(2, 4, 11, st[4])
    cv.vline(22, 4, 11, st[2])
    # Dark charcoal plucked-foam lid organizer interior (x=4..20, y=4..10)
    cv.rect(4, 4, 20, 10, ku[1])
    # Strapped forensic tools inside lid:
    # - Silver magnifying glass loupe (x=5..8, y=5..9)
    cv.rect(5, 5, 7, 7, st[5])
    cv.set(6, 6, gl[5])
    cv.vline(6, 8, 9, ku[4])
    # - UV forensic blacklight torch (x=10..15, y=5..6)
    cv.hline(10, 14, 5, nv[3])
    cv.set(15, 5, gl[6])
    cv.hline(10, 14, 6, nv[2])
    # - Stainless forceps & scalpel (x=10..15, y=8..9)
    cv.hline(10, 15, 8, st[5])
    cv.hline(11, 15, 9, st[4])
    # - Swab/reagent glass vials with red caps (x=17..19, y=5..9)
    for vx in (17, 19):
        cv.set(vx, 5, rd[4])
        cv.vline(vx, 6, 9, cw[5])

    # Hinge bar between lid & lower tray (y=11)
    cv.hline(3, 21, 11, ku[0])
    cv.set(6, 11, st[5])
    cv.set(18, 11, st[5])

    # 2) Horizontal Open Lower Compartment Tray (x=2..22, y=12..22)
    # 7px deep 3/4 top foam tray (y=12..18)
    cv.vline(2, 12, 21, st[0])
    cv.vline(22, 12, 21, ku[0])
    cv.vline(3, 12, 18, st[5])
    cv.vline(21, 12, 18, st[3])
    cv.rect(4, 12, 20, 18, ku[1])
    cv.vline(11, 12, 18, ku[3])          # foam divider wall
    cv.hline(4, 20, 15, ku[3])           # horizontal foam divider
    # Forensic supplies nestled in lower tray compartments:
    # Top-left slot: white & black latent powder jars (x=5..9, y=13..14)
    cv.rect(5, 13, 6, 14, cw[5])
    cv.hline(5, 6, 13, ku[3])
    cv.rect(8, 13, 9, 14, ku[3])
    cv.hline(8, 9, 13, rd[3])
    # Bottom-left slot: roll of yellow EVIDENCE tape (x=5..9, y=16..17)
    cv.rect(5, 16, 8, 17, yl[4])
    cv.set(6, 16, ku[1])
    cv.set(7, 17, yl[5])
    # Top-right slot: sealed clear evidence baggie with red bio-seal (x=13..19, y=13..14)
    cv.rect(13, 13, 19, 14, gl[5])
    cv.hline(13, 19, 13, rd[4])
    cv.set(16, 14, yl[4])                # brass bullet casing sealed inside baggie!
    # Bottom-right slot: white fingerprint lift cards (x=13..19, y=16..17)
    cv.rect(13, 16, 19, 17, wh[6])
    cv.set(15, 16, ku[3])
    cv.set(17, 17, ku[2])

    # Ribbed Brushed-Aluminum Front Case Wall + Chrome Latches + Carry Handle (y=19..23)
    cv.hline(3, 21, 19, cw[5])           # 1px crisp front aluminum rim
    cv.rect(3, 20, 21, 21, st[4])        # ribbed aluminum front face
    cv.hline(3, 21, 21, st[2])
    # Twin chrome flip latches
    cv.rect(6, 19, 7, 21, wh[6])
    cv.rect(17, 19, 18, 21, cw[5])
    # Black molded carry handle protruding in front center (x=10..14, y=21..23)
    cv.hline(10, 14, 21, ku[0])
    cv.vline(10, 21, 22, ku[2])
    cv.vline(14, 21, 22, ku[2])
    cv.hline(10, 14, 23, ku[1])

    # --- Numbered Yellow Crime-Scene Evidence Tent #1 (Back-Right: x=24..30, y=9..16) ---
    # Classic folded yellow plastic A-frame marker
    cv.hline(25, 29, 9, yl[1])           # top fold ridge outline
    cv.hline(25, 29, 10, yl[5])          # bright top crease
    cv.rect(24, 11, 29, 15, yl[4])       # front sloped yellow face
    cv.vline(24, 10, 15, yl[2])
    # Dark shaded A-frame triangle gap on right side (x=29..30) to show tent profile
    cv.vline(29, 11, 15, yl[2])
    cv.vline(30, 12, 15, yl[0])
    cv.hline(24, 29, 16, yl[1])
    # Crisp dark "1" numeral printed on tent #1 (x=26..27, y=11..14)
    cv.vline(26, 11, 14, ku[0])
    cv.set(25, 12, ku[0])
    cv.hline(25, 27, 14, ku[0])

    # --- Numbered Yellow Crime-Scene Evidence Tent #2 (Front-Right: x=21..28, y=20..27) ---
    cv.hline(22, 27, 20, yl[1])
    cv.hline(22, 27, 21, yl[5])
    cv.rect(21, 22, 27, 26, yl[4])
    cv.vline(21, 21, 26, yl[2])
    cv.vline(27, 22, 26, yl[2])
    cv.vline(28, 23, 26, yl[0])
    cv.hline(21, 27, 27, yl[1])
    # Crisp dark "2" numeral on tent #2 (x=23..25, y=22..25)
    cv.hline(23, 25, 22, ku[0])
    cv.set(25, 23, ku[0])
    cv.hline(23, 25, 24, ku[0])
    cv.set(23, 25, ku[0])
    cv.hline(23, 25, 25, ku[0])
    # Tiny brass shell casing clue right beside tent #2 (x=19..20, y=26)
    cv.set(19, 26, yl[5])
    cv.set(20, 26, yl[2])

    # --- Forensic L-Shaped Black/White Photo Scale Ruler & Dusting Brush (x=3..19, y=24..30) ---
    # Crisp right-angle L-scale ruler with 2px alternating black/white metric bars
    cv.rect(3, 24, 4, 29, ku[0])
    cv.rect(3, 28, 10, 29, ku[0])
    for ry in (24, 26, 28):
        cv.set(3, ry, wh[6])
        cv.set(4, ry, cw[4])
    for rx in (5, 7, 9):
        cv.set(rx, 28, wh[6])
        cv.set(rx, 29, cw[4])
    # Tiny red/yellow forensic target scale dot inside the L-corner (x=6, y=26)
    cv.set(6, 26, rd[4])
    cv.set(7, 26, yl[5])

    # Camel-hair latent fingerprint dusting brush (x=11..19, y=26..30)
    # Turned wooden/lacquered handle (x=11..14, y=27..28)
    cv.hline(11, 14, 27, wd[5])
    cv.hline(11, 14, 28, wd[2])
    cv.set(15, 27, st[5])                # silver ferrule collar
    cv.set(15, 28, st[3])
    # Flared soft cream bristle fan + grey fingerprint dust tip (x=16..19, y=26..29)
    cv.rect(16, 26, 18, 29, cr[5])
    cv.vline(16, 27, 28, cr[6])
    cv.vline(19, 26, 29, st[4])          # subtle grey powder on bristle tips
    cv.set(19, 26, cr[4])

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c11-police-line-tape (48x32, Class C)
# Pair of orange safety cones strung with bright yellow 'POLICE LINE'
# barrier tape beside a flashing amber beacon
# ---------------------------------------------------------------------------
def gen_police_line_tape() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]

    # Ground contact shadows under cones, tripod beacon, and suspended tape!
    cv.rect(2, 25, 13, 29, asph[1])
    cv.rect(25, 25, 36, 29, asph[1])
    cv.rect(36, 25, 46, 29, asph[1])
    # Thin horizontal cast shadow on floor directly beneath the suspended barrier tape
    cv.hline(13, 25, 27, asph[1])

    def draw_safety_cone(cx: int) -> None:
        # Weighted square black rubber 3/4 base (cx-5..cx+5, y=24..28)
        cv.rect(cx - 5, 25, cx + 5, 27, asph[2])
        cv.hline(cx - 4, cx + 4, 24, asph[3])   # 3/4 top rim of rubber base
        cv.hline(cx - 5, cx + 5, 28, asph[0])   # front thick rubber edge
        cv.set(cx - 4, 26, asph[4])
        # Tapered bright orange traffic cone (y=8..25)
        widths = [
            (8, 1), (9, 1),
            (10, 2), (11, 2),
            (12, 2), (13, 2), (14, 3),
            (15, 3), (16, 3),
            (17, 3), (18, 4), (19, 4),
            (20, 4), (21, 4), (22, 5), (23, 5), (24, 5), (25, 5),
        ]
        for y, hw in widths:
            x0, x1 = cx - hw, cx + hw - (1 if hw == 1 else 0)
            reflective = y in (12, 13, 18, 19)
            tape_collar = y in (10, 11)
            for x in range(x0, x1 + 1):
                if x == x0 and hw >= 2:
                    c = cw[2] if reflective else og[0]
                elif x == x1 and hw >= 2:
                    c = cw[0] if reflective else og[0]
                else:
                    rel = x - cx
                    if tape_collar:
                        c = ku[3] if rel <= 0 else ku[1]
                    elif reflective:
                        c = wh[6] if rel < 0 else (cw[5] if rel == 0 else cw[3])
                    else:
                        c = og[4] if rel < 0 else (og[3] if rel <= 1 else og[2])
                cv.set(x, y, c)
        # Rounded bright cone tip
        cv.hline(cx - 1, cx, 8, og[5])

    # Draw Left Cone (center x=7) and Center-Right Cone (center x=30)
    draw_safety_cone(7)
    draw_safety_cone(30)

    # --- Bright Yellow 'POLICE LINE' Barrier Tape Strung Between Cones (x=8..39) ---
    # Sleek 4px taut yellow ribbon with subtle 1px catenary dip in center (x=9..28, y=10..14)
    for x in range(9, 29):
        dip = 1 if 13 <= x <= 24 else 0
        ty = 10 + dip
        cv.set(x, ty, yl[5])             # bright top lit edge of tape
        cv.set(x, ty + 1, yl[4])         # upper yellow ribbon face
        cv.set(x, ty + 2, yl[4])         # lower yellow ribbon face
        cv.set(x, ty + 3, yl[2])         # shaded bottom edge

    # Crisp horizontal dark micro-lettering blocks ("POLICE" + "LINE") inside the 4px yellow ribbon!
    for gx in (10, 11, 13, 15, 16, 18, 21, 22, 24, 26, 27):
        dip = 1 if 13 <= gx <= 24 else 0
        ty = 11 + dip
        cv.set(gx, ty, ku[0])
        if gx in (10, 13, 18, 21, 24, 27):
            cv.set(gx, ty + 1, yl[0])

    # Second lower taut caution ribbon between cones (x=10..27, y=17..19) for unmistakable barricade silhouette
    for x in range(10, 28):
        dip = 1 if 14 <= x <= 23 else 0
        by = 17 + dip
        cv.set(x, by, yl[5])
        cv.set(x, by + 1, ku[0] if (x % 3 == 0) else yl[4])
        cv.set(x, by + 2, yl[1])

    # Secondary flutter tail on left cone (x=3..5, y=11..14) & tie strap to beacon on right (x=32..39)
    cv.set(5, 11, yl[5])
    cv.set(4, 12, yl[4])
    cv.set(4, 13, yl[2])
    cv.set(3, 13, yl[4])

    for x in range(32, 39):
        ty = 11 + ((x - 32) // 3)
        cv.set(x, ty, yl[5])
        cv.set(x, ty + 1, ku[0] if x in (33, 35, 37) else yl[4])
        cv.set(x, ty + 2, yl[2])

    # --- Flashing Amber Warning Beacon on Tripod Stand (x=36..46, y=3..28) ---
    # Folding dark steel tripod legs (y=21..28)
    # Rear leg
    cv.vline(41, 21, 25, ku[2])
    cv.set(41, 26, ku[0])
    # Front-left leg (x=37..40)
    for i in range(7):
        lx = 40 - (i // 2)
        cv.set(lx, 22 + i, ku[0])
        cv.set(lx + 1, 22 + i, st[4])
    # Front-right leg (x=42..45)
    for i in range(7):
        lx = 42 + (i // 2)
        cv.set(lx, 22 + i, st[3])
        cv.set(lx + 1, 22 + i, ku[0])

    # Battery control box on mast (x=38..44, y=15..21)
    cv.rect(38, 15, 44, 21, ku[0])
    cv.hline(39, 43, 15, st[4])          # 3/4 top cap of battery box
    cv.rect(39, 16, 43, 20, ku[2])
    # Yellow/black hazard chevrons across battery box
    for hx in range(39, 44):
        cv.set(hx, 18, yl[4] if hx % 2 == 1 else ku[0])
        cv.set(hx, 19, ku[0] if hx % 2 == 1 else yl[4])
    cv.set(40, 16, og[4])                # power switch LED

    # Chrome beacon base collar (x=39..43, y=13..14)
    cv.rect(39, 13, 43, 14, st[2])
    cv.hline(39, 42, 13, st[5])

    # Glowing Amber Fresnel Strobe Dome (x=39..43, y=7..12)
    cv.rect(39, 8, 43, 12, og[2])
    cv.hline(40, 42, 7, og[4])           # rounded dome top
    cv.rect(40, 8, 42, 11, og[4])
    cv.rect(40, 9, 41, 10, yl[5])        # hot glowing amber filament
    cv.set(40, 9, wh[6])                 # white-hot flash core!
    cv.vline(43, 8, 12, og[1])           # right dome rim

    # Crisp 1-2px flashing light-burst rays radiating from amber strobe!
    cv.vline(41, 3, 5, yl[5])            # top ray
    cv.hline(35, 37, 9, yl[5])           # left ray
    cv.hline(45, 46, 9, yl[4])           # right ray
    cv.set(37, 5, og[5])                 # top-left diagonal ray
    cv.set(38, 6, yl[5])
    cv.set(45, 5, og[5])                 # top-right diagonal ray
    cv.set(44, 6, yl[5])

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c11-polygraph-desk (32x32, Class B)
# Compact forensic examination table holding a multi-channel polygraph
# waveform recorder and sensor cuffs
# ---------------------------------------------------------------------------
def gen_polygraph_desk() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    nv = R["navy"]
    bl = R["blue"]
    rd = R["red"]
    gr = R["green"]
    yl = R["yellow"]

    # Ground contact shadow under 4 examination table legs
    cv.rect(4, 26, 28, 29, asph[1])
    cv.hline(5, 27, 30, asph[0])

    # --- Forensic Examination Table (x=3..28, y=9..29, strictly vertical sides) ---
    cv.vline(3, 10, 22, st[0])
    cv.vline(28, 10, 22, ku[0])
    cv.hline(4, 27, 9, st[2])

    # 8px deep 3/4 clean clinical-grey tabletop (y=10..17)
    cv.rect(4, 10, 27, 17, cw[3])
    cv.hline(4, 27, 10, cw[4])
    cv.vline(4, 10, 17, cw[4])
    cv.vline(27, 10, 17, cw[2])

    # --- Multi-Channel Polygraph Waveform Chart Recorder Unit (x=5..19, y=3..16) ---
    # Console outer dark-steel chassis (x=5..19, y=3..14)
    cv.rect(5, 3, 19, 14, ku[0])
    # 4px 3/4 top control panel with calibration dials & indicator lamps (y=3..6)
    cv.hline(6, 18, 3, st[5])
    cv.rect(6, 4, 18, 6, ku[3])
    # Analog calibration knobs & channel LEDs along top deck
    cv.set(7, 5, st[6])
    cv.set(9, 5, st[5])
    cv.set(11, 4, rd[4])                 # Ch1 Cardio LED
    cv.set(13, 4, bl[4])                 # Ch2 Pneumo LED
    cv.set(15, 4, gr[4])                 # Ch3 GSR LED
    cv.set(17, 5, yl[4])                 # power toggle

    # Scrolling White Polygraph Chart Paper Deck (x=6..18, y=7..14) + front paper curl (y=15..17)
    cv.rect(6, 7, 18, 14, wh[6])
    # Faint chart grid lines
    for gy in (8, 10, 12, 14):
        cv.hline(6, 18, gy, cw[4])
    # Silver stylus ink pens resting across top of chart paper (y=7..8)
    for sx in (8, 12, 16):
        cv.vline(sx, 6, 7, st[5])

    # Three multi-channel ink waveform traces drawn across scrolling paper!
    # Trace 1 (Left: Red Cardio Pulse spike)
    for dy, dx in enumerate((8, 9, 7, 9, 8, 8, 9)):
        cv.set(dx, 8 + dy, rd[3] if dy % 2 else rd[4])
    # Trace 2 (Center: Blue Respiration wave)
    for dy, dx in enumerate((12, 13, 13, 12, 11, 12, 13)):
        cv.set(dx, 8 + dy, bl[3])
    # Trace 3 (Right: Green Galvanic Skin Response trace)
    for dy, dx in enumerate((16, 16, 15, 17, 15, 16, 16)):
        cv.set(dx, 8 + dy, gr[3])

    # Paper strip curling forward over front brass/steel roller onto table edge (y=15..17)
    cv.hline(6, 18, 15, cw[4])
    cv.hline(7, 17, 16, wh[6])
    cv.set(9, 16, rd[4])
    cv.set(12, 16, bl[4])
    cv.set(16, 16, gr[4])
    cv.hline(7, 17, 17, cw[2])

    # --- Pneumatic Blood-Pressure Cuff, Squeeze Bulb & GSR Finger Clips (x=20..26, y=9..16) ---
    # Dark coiled sensor cables connecting into right jack port of polygraph unit
    cv.set(19, 10, ku[2])
    cv.hline(20, 22, 10, ku[1])
    cv.hline(19, 21, 14, ku[1])

    # Rolled Navy Blood-Pressure Arm Cuff + round white aneroid gauge (x=21..26, y=10..13)
    cv.rect(21, 10, 26, 13, nv[1])
    cv.rect(22, 10, 25, 12, nv[3])       # 3/4 top curve of rolled fabric cuff
    cv.set(22, 10, nv[4])
    cv.rect(25, 9, 26, 10, wh[6])        # mini white pressure dial
    cv.set(26, 9, rd[3])                 # needle
    # Black rubber inflation bulb (x=24..26, y=14..15)
    cv.rect(24, 14, 26, 15, ku[1])
    cv.set(25, 14, ku[3])
    # Twin silver/color GSR fingertip clips (x=21..23, y=15..16)
    cv.set(21, 15, st[6])
    cv.set(21, 16, rd[4])
    cv.set(23, 15, st[6])
    cv.set(23, 16, bl[4])

    # --- Table Front Edge + Steel Instrument Drawer Apron + 4 Tubular Legs (y=18..29) ---
    cv.hline(4, 27, 18, cw[5])           # 1px crisp front bevel
    cv.hline(4, 27, 19, st[1])           # 1px eave shadow
    cv.rect(4, 20, 27, 22, st[3])        # steel drawer apron
    cv.rect(9, 20, 22, 21, st[2])        # drawer outline
    cv.hline(14, 17, 21, st[6])          # chrome drawer pull

    # Rear inset legs (darker, y=23..26)
    for rx in (7, 23):
        cv.rect(rx, 23, rx + 1, 26, ku[1])
        cv.vline(rx, 23, 25, st[2])
    # Lower H-stretcher crossbar connecting legs (y=26)
    cv.hline(6, 25, 26, st[2])

    # Front vertical tubular steel legs (x=4..6 and x=25..27, y=23..29)
    for lx in (4, 25):
        cv.vline(lx, 23, 29, st[0])
        cv.vline(lx + 1, 23, 29, st[5])
        cv.vline(lx + 2, 23, 29, ku[1])
        cv.hline(lx, lx + 2, 29, ku[0])  # rubber foot cap

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c11-metal-detector-gt (32x48, Class C)
# Walk-through grey security archway metal detector gate with glowing
# green/red zone indicators and tray table
# ---------------------------------------------------------------------------
def gen_metal_detector_gt() -> Image.Image:
    cv = Canvas(32, 48)
    ib = R["ibushi"]
    st = R["steel"]
    ku = R["kuro"]
    asph = R["asphalt"]
    cw = R["coolwhite"]
    wh = R["white"]
    gr = R["green"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    nv = R["navy"]
    gl = R["glass"]

    # Ground contact shadow under archway rubber mat & side tray table
    cv.rect(2, 43, 30, 46, asph[1])
    cv.hline(3, 29, 47, asph[0])

    # --- Rubber Walk-Through Floor Threshold Mat (x=5..19, y=40..44) ---
    # Placed BEFORE pillars so pillars stand cleanly on either side of the mat
    cv.rect(5, 40, 19, 44, asph[2])
    cv.hline(6, 18, 40, yl[3])           # rear yellow safety bevel
    for rx in range(7, 18, 2):
        cv.hline(rx, rx, 42, asph[3])    # non-slip tread ribs
    cv.hline(5, 19, 44, yl[4])           # front bright yellow safety bevel

    # --- Overhead Security Archway Transom Header Box (x=2..22, y=2..11) ---
    # 4px deep 3/4 rectangular top deck (y=2..5, strictly vertical outer edges x=2 & x=22)
    cv.hline(3, 21, 2, ib[2])
    cv.vline(2, 3, 44, ku[0])            # continuous vertical left outer silhouette
    cv.vline(22, 3, 44, ku[0])           # continuous vertical right archway silhouette
    cv.rect(3, 3, 21, 5, ib[5])
    cv.hline(3, 20, 3, ib[6])            # top-left highlight
    # Top-mounted IR people-counter sensor pod in center of arch roof
    cv.rect(10, 3, 14, 4, ku[2])
    cv.set(12, 3, rd[4])

    # Front face of overhead control transom (y=6..10)
    cv.hline(3, 21, 6, ib[7])            # 1px crisp front bevel
    cv.rect(3, 7, 21, 10, ib[3])
    # Recessed dark LED control display bar (x=5..19, y=7..9)
    cv.rect(5, 7, 19, 9, ku[0])
    # Left: glowing green walk-through READY arrow / Pass bar (x=6..10)
    cv.rect(6, 8, 10, 8, gr[4])
    cv.set(8, 7, gr[5])
    cv.set(8, 9, gr[5])
    cv.set(7, 8, wh[6])
    # Center: cyan digital patron counter "084" (x=12..15)
    cv.set(12, 8, tl[4])
    cv.set(14, 8, tl[5])
    cv.set(15, 8, tl[4])
    # Right: red metal-alarm strobe lamp (x=17..18)
    cv.rect(17, 8, 18, 8, rd[4])
    cv.set(17, 7, rd[3])

    # Underside 3/4 soffit ceiling of walk-through opening (x=7..17, y=11)
    cv.hline(3, 21, 11, ku[1])

    # --- Left & Right Walk-Through Detection Pillars (x=2..6 and x=18..22, y=11..44) ---
    # Open transparent doorway passage in between: x=7..17, y=12..39 remains alpha=0!
    # Left pillar (x=2..6)
    cv.vline(3, 11, 40, ib[5])           # warm lit left outer bevel
    cv.vline(4, 11, 40, ib[4])
    cv.vline(5, 11, 40, ib[3])
    cv.vline(6, 11, 40, ku[2])           # inner doorway jamb edge

    # Right pillar (x=18..22)
    cv.vline(18, 11, 40, ku[2])          # inner shaded doorway jamb (shows 3/4 inner depth!)
    cv.vline(19, 12, 40, ib[2])          # 1px visible inner jamb face
    cv.vline(20, 11, 40, ib[4])
    cv.vline(21, 11, 40, ib[3])

    # Vertical Multi-Zone Green/Red LED Indicator Strips on both pillars (x=4 & x=20, y=13..38)
    for lx in (4, 20):
        cv.vline(lx, 13, 38, ku[0])      # dark recessed LED channel
        # Zone 1 (Head/Shoulder, y=14..18): Green OK
        cv.vline(lx, 14, 17, gr[4])
        cv.set(lx, 15, gr[5])
        # Zone 2 (Chest/Pocket, y=20..24): Green OK
        cv.vline(lx, 20, 23, gr[4])
        # Zone 3 (Waist/Belt Buckle, y=26..30): Glowing Red/Amber Metal Alert!
        cv.vline(lx, 26, 30, rd[4])
        cv.set(lx, 27, rd[5])
        cv.set(lx, 29, og[4])
        # Zone 4 (Ankle/Shoe, y=32..37): Green OK
        cv.vline(lx, 32, 36, gr[4])

    # Heavy dark rubberized base bumper boots on both pillars (y=41..44)
    for bx0, bx1 in ((2, 6), (18, 22)):
        cv.rect(bx0, 41, bx1, 44, ku[0])
        cv.rect(bx0 + 1, 41, bx1 - 1, 43, ku[2])
        cv.hline(bx0 + 1, bx1 - 1, 41, st[3])

    # --- Side Pocket-Items Divesting Tray Table + Coin Tray & Security Wand (x=23..30, y=23..44) ---
    # 6px deep 3/4 chute tabletop attached beside right pillar (x=23..30, y=25..30)
    cv.vline(30, 25, 33, ku[0])
    cv.hline(23, 29, 25, cw[2])
    cv.rect(23, 26, 29, 30, cw[4])
    cv.hline(23, 29, 31, cw[5])          # 1px crisp front edge
    cv.hline(23, 29, 32, st[2])          # table apron
    cv.hline(23, 29, 33, ku[1])

    # Small navy plastic pocket-items security bin sitting on table (x=24..29, y=23..27)
    cv.rect(24, 23, 29, 27, nv[1])
    cv.hline(24, 29, 23, nv[4])          # bin top rim
    cv.rect(25, 24, 28, 26, nv[2])       # bin interior
    cv.set(25, 25, yl[5])                # glinting brass keys
    cv.set(26, 25, yl[4])
    cv.rect(27, 24, 28, 25, gl[5])       # smartphone glass

    # Handheld black security metal-detector wand resting below bin (x=24..29, y=29..30)
    cv.hline(24, 29, 29, ku[1])
    cv.set(25, 29, rd[4])                # wand LED
    cv.set(28, 29, yl[4])                # wrist lanyard loop

    # Slender steel side-table legs with 3/4 depth offset (y=34..44)
    # Rear leg (x=27, y=34..41)
    cv.vline(27, 34, 41, ku[2])
    cv.set(27, 41, ku[0])
    # Front leg (x=28..29, y=34..44)
    cv.vline(28, 34, 44, st[4])
    cv.vline(29, 34, 44, ku[0])
    cv.hline(23, 28, 39, st[2])          # side stretcher brace into pillar

    return cv.im


BATCH_ITEMS = [
    ("mo2k-c11-interrog-table", "Class A (3x2)", "취조실 스틸 테이블 & 의자", gen_interrog_table),
    ("mo2k-c11-mugshot-backdrop", "Class B (3x3)", "머그샷 신장 측정 배경 & 카메라", gen_mugshot_backdrop),
    ("mo2k-c11-jail-cell-bars", "Class C (3x3)", "유치장 철창문 & 배식구 칸막이", gen_jail_cell_bars),
    ("mo2k-c11-jail-bunk-bench", "Class A (3x2)", "유치장 철제 침상 & 담요", gen_jail_bunk_bench),
    ("mo2k-c11-oneway-obs-desk", "Class B (3x2)", "취조실 관찰실 녹화·오디오 콘솔", gen_oneway_obs_desk),
    ("mo2k-c11-fingerprint-kiosk", "Class B (2x2)", "지문 채취 라이브스캐너", gen_fingerprint_kiosk),
    ("mo2k-c11-csi-evidence-kit", "Class C (2x2)", "과학수사대(CSI) 감식 키트 & 마커", gen_csi_evidence_kit),
    ("mo2k-c11-police-line-tape", "Class C (3x2)", "폴리스라인 통제선 & 경광등", gen_police_line_tape),
    ("mo2k-c11-polygraph-desk", "Class B (2x2)", "거짓말탐지기(폴리그래프) 검사대", gen_polygraph_desk),
    ("mo2k-c11-metal-detector-gt", "Class C (2x3)", "청사·법원 문형 금속탐지기", gen_metal_detector_gt),
]


def build_preview_4x(rendered: list[tuple[str, str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    cell_w = 236
    cell_h = 260
    pad = 16
    header_h = 46
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 22, 34, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b02: Interrogation, Holding Cell & Forensic CSI (4x Nearest QA, fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (item_id, cls_tag, ko_name, im) in enumerate(rendered):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + r * cell_h

        dr.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 6, y0 + cell_h - 6], fill=(38, 36, 52, 255), outline=(76, 74, 96, 255))

        # Checkerboard behind 4x sprite to verify binary alpha & clean silhouette
        up = im.resize((im.width * 4, im.height * 4), Image.Resampling.NEAREST)
        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 18 + (192 - up.height) // 2

        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (54, 52, 70, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (44, 42, 58, 255)
                dr.rectangle([sx + cx, sy + cy, min(sx + cx + 7, sx + up.width - 1), min(sy + cy + 7, sy + up.height - 1)], fill=chk)

        sheet.alpha_composite(up, (sx, sy))

        # 1x thumbnail in top-right of card
        sheet.alpha_composite(im, (x0 + cell_w - im.width - 14, y0 + 12))

        short_id = item_id.replace("mo2k-c11-", "")
        dr.text((x0 + 12, y0 + 216), f"{idx + 1}. {short_id}", fill=(246, 234, 216, 255), font=font)
        dr.text((x0 + 12, y0 + 232), f"{cls_tag} | {im.width}x{im.height}px", fill=(164, 220, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)
    print(f"Wrote 4x QA sheet -> {PREVIEW_PATH}")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, str, Image.Image]] = []
    for item_id, cls_tag, ko_name, fn in BATCH_ITEMS:
        im = fn()
        out_p = PIECES_DIR / f"{item_id}.png"
        im.save(out_p)
        rendered.append((item_id, cls_tag, ko_name, im))
        print(f"Saved {out_p.name:34s} ({im.width}x{im.height})")
    build_preview_4x(rendered)


if __name__ == "__main__":
    main()
