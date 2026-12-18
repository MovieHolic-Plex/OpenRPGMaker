#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for sf_station-b01 (10 items).

All 10 sci-fi space station sprites are individually hand-authored with distinct
non-boxy silhouettes, clear 3/4 top-down orthographic geometry, directional
upper-left lighting, grounded contact shadows, and 100% locked hunter-gate.json
palette colors (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b01_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            cols.append((int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255))
        ramps[name] = cols
    return ramps


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def fill(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. sf-3d-printer (32x32)
# 3D 프린터(유리 덮개 상자 + 출력 베드 위 물체 + 윗면 필라멘트 실패)
# ---------------------------------------------------------------------------
def build_sf_3d_printer(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, org, grn = R["glass"], R["teal"], R["orange"], R["green"]

    # Grounded contact shadow (bottom-right biased, stepped around feet)
    hline(img, 4, 9, 31, ink[0])
    hline(img, 22, 29, 31, ink[0])
    hline(img, 9, 22, 30, ink[0])
    vline(img, 30, 26, 30, ink[0])

    # 3/4 Chamfered Top Housing Hood (y=6..11, x=3..28) — drawn first so spool overlaps cleanly
    hline(img, 5, 26, 6, steel[1])
    hline(img, 4, 27, 7, cw[4])
    px(img, 3, 7, steel[1])
    px(img, 28, 7, steel[0])
    for y in range(8, 11):
        px(img, 2, y, steel[1])
        px(img, 29, y, steel[0])
        hline(img, 3, 20, y, cw[4] if y < 10 else cw[5])
        hline(img, 21, 28, y, cw[3])
    # Left top highlight, right panel seam & exhaust louvers
    hline(img, 4, 9, 7, cw[5])
    vline(img, 21, 7, 10, cw[2])
    for vx in (5, 7):
        px(img, vx, 8, steel[2])
        px(img, vx, 9, steel[2])
    # Top recessed extruder feed slot (x=9..14, y=8..9)
    fill(img, 9, 8, 14, 9, kuro[1])
    hline(img, 9, 14, 10, cw[2])
    px(img, 10, 8, teal[5])
    px(img, 11, 8, steel[4])

    # Top-mounted filament spool wheel (x=16..24, y=0..6) breaking top silhouette
    hline(img, 18, 22, 0, kuro[1])
    hline(img, 17, 23, 1, kuro[2])
    hline(img, 18, 22, 1, teal[4])
    for y in range(2, 6):
        px(img, 16, y, kuro[1])
        px(img, 24, y, kuro[0])
        hline(img, 17, 23, y, teal[4] if y < 4 else teal[3])
    px(img, 18, 2, teal[5])
    px(img, 19, 2, teal[5])
    px(img, 17, 3, teal[5])
    fill(img, 19, 3, 21, 4, steel[5])
    px(img, 20, 3, wh[5])
    px(img, 20, 4, kuro[1])
    hline(img, 17, 23, 6, kuro[1])
    # Spool mounting bracket arm (x=14..15, y=3..7)
    vline(img, 15, 3, 7, steel[3])
    vline(img, 14, 4, 7, steel[5])
    px(img, 16, 4, steel[4])

    # PTFE filament feed guide tube arcing into extruder intake
    for pt, col in [
        ((16, 1), cw[5]), ((15, 1), cw[5]), ((14, 1), teal[5]), ((13, 1), cw[5]),
        ((12, 2), cw[4]), ((11, 3), teal[5]), ((10, 4), cw[5]), ((10, 5), cw[4]),
        ((10, 6), teal[4]), ((10, 7), cw[3]),
    ]:
        px(img, pt[0], pt[1], col)

    # Crisp 1px front bevel of top plane & overhang crease
    hline(img, 3, 20, 11, wh[5])
    hline(img, 21, 28, 11, cw[4])
    px(img, 2, 11, steel[1])
    px(img, 29, 11, steel[0])
    hline(img, 3, 28, 12, steel[1])
    px(img, 2, 12, steel[0])
    px(img, 29, 12, steel[0])

    # Main upper chassis pillars & right control tower (y=13..24)
    for y in range(13, 25):
        px(img, 2, y, steel[0])
        px(img, 3, y, cw[4] if y < 21 else cw[3])
        px(img, 4, y, steel[2])
        px(img, 21, y, steel[1])
        hline(img, 22, 27, y, cw[2] if y > 18 else cw[3])
        px(img, 28, y, steel[2])
        px(img, 29, y, steel[0])

    # Transparent Cyan-Tinted Build Chamber (x=5..20, y=13..23)
    fill(img, 5, 13, 20, 23, glass[0])
    hline(img, 5, 20, 13, ink[0])
    vline(img, 8, 14, 20, glass[1])
    vline(img, 17, 14, 20, glass[1])
    vline(img, 13, 14, 19, steel[2])
    # X-gantry rail & extruder print head
    hline(img, 6, 19, 15, steel[3])
    fill(img, 11, 14, 15, 16, kuro[2])
    hline(img, 11, 14, 14, steel[5])
    px(img, 12, 15, teal[5])
    px(img, 14, 15, kuro[0])
    px(img, 13, 17, org[5])  # glowing hot brass nozzle

    # 3/4 Heated Build Bed inside chamber (x=7..19, y=20..22)
    hline(img, 8, 18, 20, steel[3])
    hline(img, 7, 19, 21, steel[4])
    hline(img, 7, 19, 22, org[3])
    px(img, 9, 22, org[4])
    px(img, 13, 22, org[5])
    px(img, 17, 22, org[4])
    px(img, 8, 23, steel[3])
    px(img, 18, 23, steel[3])

    # Printed 3D object on the build bed (faceted cyan energy core)
    hline(img, 10, 15, 20, teal[3])
    hline(img, 11, 15, 19, teal[4])
    px(img, 11, 19, teal[5])
    px(img, 12, 18, glass[6])
    px(img, 13, 18, teal[5])
    px(img, 14, 18, teal[4])

    # Acrylic door border, hinges, handle & diagonal specular glass reflections
    hline(img, 5, 20, 23, glass[2])
    vline(img, 5, 14, 22, glass[2])
    vline(img, 20, 14, 22, glass[1])
    for pt in [(6, 16), (7, 15), (8, 14), (7, 19), (8, 18), (9, 17)]:
        px(img, pt[0], pt[1], glass[5])
    px(img, 7, 15, glass[6])
    px(img, 5, 15, steel[5])
    px(img, 5, 21, steel[5])
    px(img, 19, 18, cw[5])
    px(img, 19, 19, cw[4])

    # Right Control Column Details: OLED Display + Jog Knob + Status LEDs
    fill(img, 23, 14, 27, 18, ink[0])
    hline(img, 23, 27, 19, cw[4])
    hline(img, 24, 26, 15, teal[5])
    px(img, 24, 16, teal[4])
    px(img, 25, 16, wh[5])
    hline(img, 24, 26, 17, org[4])
    fill(img, 25, 20, 26, 21, steel[5])
    px(img, 26, 21, steel[2])
    px(img, 23, 20, grn[5])
    px(img, 23, 22, teal[5])
    px(img, 25, 23, org[4])
    hline(img, 4, 27, 24, steel[2])

    # Stepped Lower Base Chassis & Rubberized Corner Feet (y=25..30)
    hline(img, 3, 28, 25, cw[4])
    px(img, 2, 25, steel[0])
    px(img, 29, 25, steel[0])
    for y in range(26, 29):
        px(img, 2, y, steel[0])
        hline(img, 3, 28, y, steel[2] if y < 28 else steel[1])
        px(img, 29, y, steel[0])
    fill(img, 6, 26, 19, 27, kuro[2])
    hline(img, 11, 14, 26, steel[5])
    for vx in (22, 24, 26):
        px(img, vx, 26, kuro[0])
        px(img, vx, 27, kuro[0])
    fill(img, 3, 29, 8, 30, kuro[1])
    hline(img, 4, 7, 29, steel[3])
    fill(img, 22, 29, 28, 30, kuro[1])
    hline(img, 23, 27, 29, steel[2])
    hline(img, 9, 21, 29, ink[0])

    return img


# ---------------------------------------------------------------------------
# 2. sf-analysis-console (32x16)
# 분석 콘솔(윗면 화면 둘 + 시료병 받침 + 앞 램프 패널)
# ---------------------------------------------------------------------------
def build_sf_analysis_console(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, org, grn, blu, red, tile = (
        R["glass"], R["teal"], R["orange"], R["green"], R["blue"], R["red"], R["tile"]
    )

    # Grounded contact shadow
    hline(img, 2, 9, 15, ink[0])
    hline(img, 22, 30, 15, ink[0])
    hline(img, 9, 22, 14, ink[0])
    px(img, 30, 14, ink[0])

    # 3/4 Brushed Alloy Console Deck (y=5..9, x=1..30) — medium platinum so monitors & vials pop!
    hline(img, 3, 28, 4, steel[1])
    for y in range(5, 9):
        px(img, 1, y, steel[0])
        px(img, 2, y, steel[5])
        hline(img, 3, 19, y, steel[5] if y == 5 else cw[3])
        hline(img, 20, 28, y, steel[4])
        px(img, 29, y, steel[3])
        px(img, 30, y, steel[0])
    # Front 1px bright bevel edge of desk
    px(img, 1, 9, steel[0])
    hline(img, 2, 20, 9, cw[5])
    hline(img, 21, 29, 9, cw[4])
    px(img, 30, 9, steel[0])

    # Dual Angled Monitors on Upper-Left & Center (Class B slim bezels, y=1..6)
    # Monitor 1 (x=3..10, y=1..6)
    hline(img, 4, 9, 1, cw[4])
    px(img, 3, 1, steel[1])
    px(img, 10, 1, steel[1])
    fill(img, 3, 2, 10, 5, kuro[1])
    fill(img, 4, 2, 9, 5, glass[0])
    for pt, c in [
        ((4, 4), teal[4]), ((5, 3), teal[5]), ((6, 2), grn[5]),
        ((7, 4), teal[5]), ((8, 3), teal[4]), ((9, 2), wh[5]),
        ((4, 5), glass[2]), ((8, 5), glass[2]),
    ]:
        px(img, pt[0], pt[1], c)
    hline(img, 5, 8, 6, kuro[2])

    # Monitor 2 (x=12..19, y=1..6)
    hline(img, 13, 18, 1, cw[4])
    px(img, 12, 1, steel[1])
    px(img, 19, 1, steel[1])
    fill(img, 12, 2, 19, 5, kuro[1])
    fill(img, 13, 2, 18, 5, glass[0])
    vline(img, 14, 3, 5, blu[5])
    vline(img, 15, 2, 5, teal[5])
    vline(img, 16, 4, 5, grn[5])
    vline(img, 17, 2, 5, org[5])
    px(img, 18, 4, red[4])
    px(img, 18, 5, red[3])
    hline(img, 14, 17, 6, kuro[2])

    # Recessed tactile keypads on 3/4 deck in front of monitors (y=7..8)
    fill(img, 4, 7, 9, 8, tile[1])
    px(img, 5, 7, teal[5])
    px(img, 7, 7, wh[5])
    px(img, 8, 8, org[4])
    fill(img, 13, 7, 18, 8, tile[1])
    hline(img, 14, 16, 7, tile[4])
    px(img, 17, 8, teal[5])

    # Right Specimen Vial Rack & 3 Protruding Glowing Sample Vials (x=20..28, y=0..8)
    fill(img, 20, 5, 28, 8, kuro[2])
    hline(img, 21, 27, 5, kuro[0])
    hline(img, 20, 28, 8, steel[3])
    vials = [
        (21, teal[5], teal[3]),
        (24, grn[5], grn[3]),
        (27, org[5], org[3]),
    ]
    for vx, hi, lo in vials:
        px(img, vx, 0, cw[4])
        px(img, vx + 1, 0, steel[2])
        px(img, vx, 1, wh[6])
        px(img, vx + 1, 1, glass[5])
        for vy in range(2, 6):
            px(img, vx, vy, hi)
            px(img, vx + 1, vy, lo)
        px(img, vx, 2, wh[6])
        px(img, vx, 6, kuro[1])
        px(img, vx + 1, 6, kuro[0])

    # Front Overhang & Diagnostic Lamp Panel (y=10..14)
    hline(img, 2, 29, 10, steel[0])
    for y in range(11, 14):
        px(img, 2, y, steel[0])
        hline(img, 3, 28, y, steel[2])
        px(img, 29, y, steel[0])
    fill(img, 4, 11, 19, 12, kuro[1])
    for lx, lc in [(5, grn[5]), (7, grn[4]), (9, teal[5]), (11, teal[4]), (14, org[5]), (16, org[4]), (18, red[4])]:
        px(img, lx, 11, lc)
        px(img, lx, 12, kuro[2])
    fill(img, 21, 11, 27, 12, kuro[1])
    hline(img, 22, 25, 11, steel[4])
    px(img, 26, 12, teal[5])

    # Splayed side pedestals & recessed center knee kick (y=13..14)
    fill(img, 9, 13, 21, 13, kuro[1])
    hline(img, 2, 8, 14, kuro[1])
    hline(img, 3, 7, 13, steel[3])
    hline(img, 22, 29, 14, kuro[1])
    hline(img, 23, 28, 13, steel[3])

    return img


# ---------------------------------------------------------------------------
# 3. sf-antenna-mast (32x64)
# 안테나 마스트(세 단 굵은 탑 + 위험 띠 + 꼭대기 경고등)
# ---------------------------------------------------------------------------
def build_sf_antenna_mast(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 64), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    conc, teal, org, red, grn, tile = (
        R["concrete"], R["teal"], R["orange"], R["red"], R["green"], R["tile"]
    )

    # Grounded shadow at base (y=61..63)
    hline(img, 4, 29, 62, ink[0])
    hline(img, 6, 28, 63, ink[0])
    vline(img, 30, 58, 62, ink[0])

    # --- APEX: Prominent Warning Beacon Lamp + Dual Dipole Aerials (y=0..11) ---
    px(img, 8, 1, teal[5])
    vline(img, 8, 2, 9, steel[5])
    px(img, 23, 2, teal[4])
    vline(img, 23, 3, 9, steel[4])

    # Domed crimson-orange aviation warning beacon with connected vertical spike
    px(img, 15, 0, org[5])
    px(img, 16, 0, red[4])
    hline(img, 14, 17, 1, red[3])
    hline(img, 15, 16, 1, org[5])
    for y in range(2, 6):
        px(img, 12, y, red[1] if y > 2 else red[2])
        hline(img, 13, 18, y, red[3] if y == 5 else red[4])
        px(img, 19, y, red[0])
    fill(img, 14, 2, 16, 4, org[5])
    px(img, 14, 2, wh[6])
    px(img, 15, 2, wh[6])
    px(img, 14, 3, wh[6])
    # Beacon lens collar & cross-arm yoke (y=6..11)
    hline(img, 12, 19, 6, cw[4])
    hline(img, 12, 19, 7, steel[2])
    hline(img, 12, 19, 8, steel[4])
    hline(img, 7, 24, 9, cw[5])
    hline(img, 7, 24, 10, steel[3])
    px(img, 6, 9, steel[1])
    px(img, 25, 9, steel[0])
    px(img, 6, 10, steel[0])
    px(img, 25, 10, steel[0])
    for dx, c in [(9, steel[4]), (10, steel[4]), (21, steel[2]), (22, steel[2])]:
        px(img, dx, 11, c)
    hline(img, 11, 20, 11, steel[1])

    # --- TIER 3: True Elliptical 3/4 Column Cap + Cylindrical Core + Dish (y=12..26) ---
    # Elliptical 3/4 cap (5px deep rounded oval top, NOT a flat band!)
    hline(img, 12, 19, 12, steel[1])
    hline(img, 11, 20, 13, cw[4])
    hline(img, 10, 21, 14, cw[4])
    hline(img, 12, 17, 13, cw[5])
    hline(img, 11, 18, 14, cw[5])
    hline(img, 10, 21, 15, cw[3])
    hline(img, 11, 20, 16, wh[5])  # front rounded rim highlight
    px(img, 10, 16, steel[3])
    px(img, 21, 16, steel[2])
    hline(img, 12, 19, 17, steel[1])

    # Tier 3 Thick Cylindrical Core (x=11..20, y=17..26)
    col_ramp = [steel[0], steel[3], steel[5], cw[4], steel[5], steel[4], steel[3], steel[2], steel[1], steel[0]]
    for y in range(17, 27):
        for i, cx in enumerate(range(11, 21)):
            px(img, cx, y, col_ramp[i])
        if y in (17, 21, 25):
            hline(img, 12, 19, y, steel[1])
        else:
            px(img, 15, y, teal[4] if y % 2 == 0 else teal[5])

    # Left Parabolic Microwave Dish (x=3..10, y=16..24)
    vline(img, 9, 17, 23, steel[1])
    vline(img, 8, 16, 24, cw[3])
    vline(img, 7, 16, 24, cw[5])
    vline(img, 6, 17, 23, wh[5])
    vline(img, 5, 18, 22, cw[4])
    px(img, 9, 16, steel[1])
    px(img, 9, 24, steel[0])
    px(img, 10, 19, steel[4])
    px(img, 10, 21, steel[2])
    hline(img, 3, 5, 20, steel[3])
    px(img, 3, 20, org[5])
    px(img, 4, 19, steel[5])

    # Right Phased-Array Telemetry Wing (x=21..27, y=17..23)
    fill(img, 21, 18, 26, 22, tile[2])
    hline(img, 21, 26, 17, cw[4])
    hline(img, 21, 26, 18, steel[4])
    vline(img, 27, 18, 22, steel[0])
    hline(img, 21, 26, 23, steel[0])
    for rx in (22, 24):
        vline(img, rx, 19, 21, tile[5])
    px(img, 25, 20, teal[5])

    # --- TIER 2: Mid Heavy Tower + Shaded 3/4 Deck + Hazard Band (y=27..43) ---
    # 4px 3/4 Stepped Mid Platform Deck (shaded steel top + 1px front bevel!)
    hline(img, 9, 22, 27, steel[1])
    hline(img, 8, 23, 28, steel[4])
    hline(img, 7, 16, 29, cw[3])
    hline(img, 17, 24, 29, steel[4])
    for bx in (9, 15, 22):
        px(img, bx, 28, steel[2])
    hline(img, 7, 19, 30, wh[5])
    hline(img, 20, 24, 30, cw[4])
    for y in (28, 29, 30):
        px(img, 6, y, steel[1])
        px(img, 25, y, steel[0])
    hline(img, 7, 24, 31, steel[1])

    # Mid Tower Body (x=8..23, y=32..43) + External Waveguide Pipes (x=6..7, x=24..25)
    for y in range(32, 44):
        px(img, 6, y, steel[1])
        px(img, 7, y, steel[5] if y % 4 != 0 else steel[2])
        px(img, 24, y, steel[3] if y % 4 != 0 else steel[1])
        px(img, 25, y, steel[0])
        px(img, 8, y, steel[0])
        px(img, 9, y, steel[4])
        hline(img, 10, 16, y, steel[3])
        hline(img, 17, 21, y, steel[2])
        px(img, 22, y, steel[1])
        px(img, 23, y, steel[0])

    # Prominent Yellow-Amber & Dark Diagonal Hazard Band (x=9..22, y=33..39)
    hline(img, 9, 22, 33, kuro[0])
    for y in range(34, 39):
        for x in range(9, 23):
            stripe = ((x + y) // 3) % 2 == 0
            if stripe:
                c = org[5] if (x < 15 and y < 37) else (org[4] if x < 19 else org[3])
            else:
                c = kuro[2] if x < 14 else kuro[1]
            px(img, x, y, c)
    hline(img, 9, 22, 39, kuro[0])

    # Mid-tier recessed truss & telemetry nodes (y=40..43)
    fill(img, 11, 40, 20, 42, kuro[1])
    vline(img, 15, 40, 42, steel[4])
    vline(img, 16, 40, 42, steel[2])
    px(img, 12, 41, teal[5])
    px(img, 13, 41, grn[5])
    px(img, 18, 41, org[4])

    # --- TIER 1: Wide Heavy Base Foundation + Buttress Gussets (y=44..61) ---
    hline(img, 6, 25, 44, steel[1])
    hline(img, 5, 26, 45, conc[3])
    for y in range(46, 49):
        px(img, 3, y, steel[1])
        hline(img, 4, 17, y, conc[4] if y < 48 else conc[5])
        hline(img, 18, 27, y, conc[3])
        px(img, 28, y, steel[0])
    hline(img, 6, 25, 46, conc[2])
    for bx in (6, 15, 16, 25):
        px(img, bx, 47, steel[2])
    px(img, 3, 49, steel[1])
    hline(img, 4, 19, 49, wh[5])
    hline(img, 20, 27, 49, cw[4])
    px(img, 28, 49, steel[0])
    hline(img, 3, 28, 50, steel[0])

    # Tier 1 Front Bulkhead + Splayed Diagonal Gusset Buttresses (y=51..61)
    for y in range(51, 61):
        lx = 3 if y < 54 else 2
        px(img, lx, y, steel[0])
        hline(img, lx + 1, 5, y, steel[4] if y < 58 else steel[3])
        px(img, 6, y, steel[1])
        hline(img, 7, 16, y, steel[3])
        hline(img, 17, 24, y, steel[2])
        rx = 28 if y < 54 else 29
        px(img, 25, y, steel[1])
        hline(img, 26, rx - 1, y, steel[2] if y < 58 else steel[1])
        px(img, rx, y, steel[0])

    # Recessed Base Junction Door & Lower Caution Strip (x=9..22, y=52..59)
    fill(img, 9, 52, 22, 58, kuro[2])
    hline(img, 9, 22, 52, kuro[0])
    vline(img, 16, 53, 57, kuro[1])
    hline(img, 11, 14, 54, teal[5])
    hline(img, 11, 13, 55, teal[3])
    px(img, 18, 54, grn[5])
    px(img, 20, 54, org[5])
    for x in range(10, 22):
        c = org[4] if ((x // 2) % 2 == 0) else kuro[0]
        px(img, x, 58, c)

    # Heavy anchor footpads (y=60..61)
    fill(img, 2, 60, 7, 61, kuro[1])
    hline(img, 3, 6, 60, steel[4])
    fill(img, 8, 60, 23, 61, steel[1])
    hline(img, 9, 22, 61, kuro[0])
    fill(img, 24, 60, 29, 61, kuro[1])
    hline(img, 25, 28, 60, steel[2])

    return img


# ---------------------------------------------------------------------------
# 4. sf-barrier (32x16)
# 위험 차단벽(노랑 윗면 + 노랑·검정 사선 앞면)
# ---------------------------------------------------------------------------
def build_sf_barrier(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, org, cha, wh = (
        R["ink"], R["kuro"], R["steel"], R["orange"], R["cha"], R["white"]
    )

    hline(img, 2, 30, 15, ink[0])
    px(img, 30, 14, ink[0])

    # Deep 5px Yellow-Amber 3/4 Top Plane (y=2..6, x=4..27)
    hline(img, 5, 26, 2, org[1])
    for y in range(3, 6):
        hline(img, 4, 19, y, org[5] if y == 3 else org[4])
        hline(img, 20, 27, y, org[4] if y == 3 else org[3])
    for lx in (9, 10, 21, 22):
        px(img, lx, 4, steel[2])
        px(img, lx, 5, org[5])
    hline(img, 4, 21, 6, cha[7])
    hline(img, 22, 27, 6, org[5])
    px(img, 5, 6, wh[6])
    px(img, 6, 6, wh[6])

    hline(img, 4, 27, 7, kuro[0])

    # Yellow & Dark Charcoal 45-degree Diagonal Hazard Front Face (x=4..27, y=8..12)
    for y in range(8, 13):
        for x in range(4, 28):
            is_yellow = ((x + y) // 3) % 2 == 0
            if is_yellow:
                c = org[5] if y == 8 else (org[4] if y < 11 else org[3])
            else:
                c = kuro[2] if y == 8 else kuro[1]
            px(img, x, y, c)

    # Armored Interlocking End-Caps + Coupler Tabs (x=1..4 & x=27..30)
    hline(img, 3, 4, 2, steel[1])
    fill(img, 2, 3, 4, 13, steel[3])
    vline(img, 2, 3, 13, steel[1])
    vline(img, 3, 4, 12, steel[5])
    px(img, 3, 3, org[5])
    fill(img, 1, 7, 2, 11, steel[4])
    vline(img, 1, 7, 11, steel[0])
    px(img, 2, 7, steel[5])

    hline(img, 27, 28, 2, steel[1])
    fill(img, 27, 3, 29, 13, steel[2])
    vline(img, 29, 3, 13, steel[0])
    vline(img, 28, 4, 12, steel[3])
    px(img, 28, 3, org[4])
    fill(img, 29, 7, 30, 11, steel[2])
    vline(img, 30, 7, 11, steel[0])

    # Heavy Lower Steel Curb & Dual Forklift Slots (y=13..14)
    hline(img, 2, 29, 13, steel[3])
    px(img, 2, 13, steel[0])
    px(img, 29, 13, steel[0])
    hline(img, 2, 29, 14, kuro[1])
    for sx0, sx1 in [(8, 12), (19, 23)]:
        hline(img, sx0, sx1, 13, kuro[1])
        hline(img, sx0, sx1, 14, ink[0])

    return img


# ---------------------------------------------------------------------------
# 5. sf-battery-bank (32x16)
# 축전지 뱅크(윗면 전지 셀 넷 + 전극 + 충전 램프)
# ---------------------------------------------------------------------------
def build_sf_battery_bank(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    teal, grn, org, red, tile = R["teal"], R["green"], R["orange"], R["red"], R["tile"]

    # Grounded shadow
    hline(img, 2, 30, 15, ink[0])
    px(img, 30, 14, ink[0])

    # Side roll-bar handles (x=1..2 & x=29..30, y=5..13)
    for y in range(5, 14):
        px(img, 1, y, steel[0])
        px(img, 2, y, steel[4] if y < 10 else steel[2])
        px(img, 29, y, steel[3] if y < 10 else steel[1])
        px(img, 30, y, steel[0])
    px(img, 2, 5, cw[5])
    px(img, 29, 5, cw[4])

    # Unified 3/4 Battery Bank Top Deck (y=2..6, x=3..28) so 4 cells sit cleanly inside 3/4 plane
    hline(img, 4, 27, 2, steel[1])
    for y in range(3, 6):
        hline(img, 3, 15, y, steel[4])
        hline(img, 16, 28, y, steel[3])
    hline(img, 3, 18, 6, cw[5])
    hline(img, 19, 28, 6, cw[4])

    # 4 Distinct High-Capacity Battery Cells Seated in Top Deck (y=1..5) + Raised Electrodes
    cell_xs = [4, 10, 17, 23]  # each cell 5px wide (cx..cx+4)
    for idx, cx in enumerate(cell_xs):
        # Cell 3/4 top casing rim & glowing core window
        fill(img, cx, 2, cx + 4, 5, kuro[2])
        fill(img, cx + 1, 3, cx + 3, 4, teal[4] if idx < 3 else org[4])
        px(img, cx + 1, 3, teal[5] if idx < 3 else org[5])
        hline(img, cx + 1, cx + 3, 5, tile[5])
        # Protruding + (copper-gold) and - (platinum-white) electrodes breaking top silhouette at y=1!
        px(img, cx + 1, 1, org[5])
        px(img, cx + 1, 2, org[4])
        px(img, cx + 3, 1, wh[6])
        px(img, cx + 3, 2, cw[4])

    # Horizontal copper/alloy busbar linking cell pairs across y=2
    hline(img, 6, 11, 2, org[3])
    hline(img, 19, 24, 2, org[3])
    # Center inverter bridge cap (x=15..16, y=2..6)
    fill(img, 15, 2, 16, 5, steel[2])
    hline(img, 15, 16, 2, cw[4])

    # Heavy Containment Chassis Front (y=7..14, x=3..28)
    hline(img, 3, 28, 7, steel[0])
    for y in range(8, 14):
        hline(img, 3, 14, y, steel[3] if y < 12 else steel[2])
        hline(img, 15, 16, y, kuro[1])
        hline(img, 17, 28, y, steel[2] if y < 13 else steel[1])
    px(img, 15, 9, red[4])
    px(img, 16, 9, red[3])
    px(img, 15, 11, teal[5])

    # 4 Recessed Front Charge-Lamp Panels matching the 4 top cells
    for idx, cx in enumerate(cell_xs):
        fill(img, cx, 8, cx + 4, 12, kuro[1])
        vline(img, cx, 8, 12, kuro[0])
        if idx < 3:
            hline(img, cx + 1, cx + 3, 9, grn[5])
            hline(img, cx + 1, cx + 3, 10, grn[4])
            hline(img, cx + 1, cx + 3, 11, teal[4])
            hline(img, cx + 1, cx + 3, 12, teal[3])
        else:
            hline(img, cx + 1, cx + 3, 9, kuro[0])
            hline(img, cx + 1, cx + 3, 10, org[5])
            hline(img, cx + 1, cx + 3, 11, org[4])
            hline(img, cx + 1, cx + 3, 12, org[3])

    # Heavy skid feet (y=14)
    hline(img, 2, 8, 14, kuro[1])
    hline(img, 13, 18, 14, kuro[1])
    hline(img, 23, 29, 14, kuro[1])
    hline(img, 9, 12, 14, ink[0])
    hline(img, 19, 22, 14, ink[0])

    return img


# ---------------------------------------------------------------------------
# 6. sf-beacon (16x16)
# 착륙 유도등 상자(낮은 상자 + 윗면 주황 렌즈 + 빛)
# ---------------------------------------------------------------------------
def build_sf_beacon(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    org, cha, teal = R["orange"], R["cha"], R["teal"]

    # Grounded contact shadow
    hline(img, 2, 14, 14, ink[0])
    hline(img, 4, 13, 15, ink[0])
    px(img, 14, 13, ink[0])

    # Low Octagonal 3/4 Metallic Box Top Deck (x=2..13, y=5..9)
    hline(img, 4, 11, 4, steel[1])
    for y in range(5, 9):
        px(img, 2, y, steel[1] if y < 7 else steel[0])
        hline(img, 3, 7, y, cw[4])
        hline(img, 8, 12, y, steel[3])
        px(img, 13, y, steel[0])
    # Connected horizontal light-flare beam washing across the metallic top deck!
    hline(img, 2, 13, 6, org[4])
    px(img, 3, 6, cha[7])
    px(img, 12, 6, org[4])
    px(img, 3, 5, cw[5])
    px(img, 12, 5, steel[4])
    # Crisp 1px front bevel of 3/4 box top with warm orange reflection
    px(img, 2, 9, steel[1])
    hline(img, 3, 12, 9, cw[5])
    hline(img, 5, 10, 9, cha[7])
    px(img, 13, 9, steel[0])

    # Connected Vertical Light-Flare Crest + Domed 3/4 Orange Fresnel Lens (x=4..11, y=1..8)
    hline(img, 7, 8, 1, cha[7])   # connected top light beam crest (no detached floating dots!)
    hline(img, 6, 9, 2, org[5])
    hline(img, 7, 8, 2, wh[6])
    for y in range(3, 7):
        px(img, 4, y, org[3] if y < 5 else org[2])
        hline(img, 5, 10, y, org[5] if y < 5 else org[4])
        px(img, 11, y, org[2] if y < 5 else org[1])
    fill(img, 6, 3, 8, 4, wh[6])
    px(img, 9, 4, cha[7])
    hline(img, 6, 9, 5, cha[7])
    hline(img, 5, 10, 7, org[3])
    hline(img, 6, 9, 8, org[2])

    # Low Armored Box Front & Splayed Anchor Flanges (y=10..13)
    hline(img, 2, 13, 10, kuro[0])
    for y in range(11, 14):
        px(img, 2, y, steel[0])
        hline(img, 3, 12, y, steel[2] if y < 13 else kuro[1])
        px(img, 13, y, steel[0])
    # Splayed anchor ears (x=1 & x=14, y=11..13)
    for y in (11, 12):
        px(img, 1, y, steel[4])
        px(img, 14, y, steel[1])
    px(img, 1, 13, kuro[1])
    px(img, 14, 13, kuro[0])
    # Front hazard ticks & cyan sync LED
    px(img, 4, 11, org[4])
    px(img, 5, 11, kuro[1])
    px(img, 10, 11, kuro[1])
    px(img, 11, 11, org[3])
    px(img, 7, 11, teal[5])
    px(img, 8, 11, teal[4])

    return img


# ---------------------------------------------------------------------------
# 7. sf-bed-single (32x16)
# 1인 침대(흰 베개 + 매트리스 + 접힌 남색 담요) — 머리맡은 왼쪽
# ---------------------------------------------------------------------------
def build_sf_bed_single(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    navy, blu, teal, tile = R["navy"], R["blue"], R["teal"], R["tile"]

    # Grounded shadow
    hline(img, 2, 6, 15, ink[0])
    hline(img, 25, 30, 15, ink[0])
    hline(img, 6, 25, 14, ink[0])
    px(img, 30, 14, ink[0])

    # Raised Left Headboard Bulkhead (x=1..5, y=1..14)
    hline(img, 2, 4, 1, steel[1])
    hline(img, 2, 4, 2, cw[5])
    px(img, 1, 2, steel[1])
    px(img, 5, 2, steel[2])
    for y in range(3, 14):
        px(img, 1, y, steel[0])
        px(img, 2, y, cw[4] if y < 9 else steel[4])
        px(img, 3, y, steel[3])
        px(img, 4, y, steel[2])
    vline(img, 4, 4, 6, teal[5])
    hline(img, 1, 5, 14, kuro[1])

    # Right Low Chamfered Footboard (x=28..30, y=4..14)
    hline(img, 28, 29, 4, steel[1])
    hline(img, 28, 29, 5, cw[4])
    px(img, 30, 5, steel[0])
    for y in range(6, 14):
        px(img, 28, y, steel[3])
        px(img, 29, y, steel[2])
        px(img, 30, y, steel[0])
    hline(img, 26, 30, 14, kuro[1])

    # 3/4 Mattress Sheet Top Plane (x=5..16, y=3..8) — cool silver-blue tint so white pillow pops!
    hline(img, 5, 16, 3, steel[2])
    for y in range(4, 8):
        hline(img, 5, 16, y, tile[6] if y < 6 else cw[3])
    hline(img, 5, 16, 8, cw[5])   # front mattress top edge
    hline(img, 5, 16, 9, cw[2])   # front mattress thickness
    hline(img, 5, 16, 10, cw[0])

    # Plump Crisp-White Pillow on Left (x=5..11, y=3..7) with clear contour shadow
    hline(img, 6, 10, 3, cw[1])
    fill(img, 5, 4, 10, 6, wh[5])
    fill(img, 6, 4, 9, 5, wh[6])
    vline(img, 11, 4, 6, tile[4])
    hline(img, 6, 10, 7, tile[4])
    px(img, 5, 7, cw[2])

    # Folded Navy Blanket covering Right Half (x=17..27, y=3..10)
    hline(img, 17, 27, 3, navy[0])
    vline(img, 17, 4, 8, blu[5])
    vline(img, 18, 4, 8, navy[5])
    px(img, 17, 9, navy[4])
    px(img, 18, 9, navy[3])
    px(img, 17, 10, navy[2])
    px(img, 18, 10, navy[1])
    for y in range(4, 9):
        hline(img, 19, 27, y, navy[4] if y < 6 else navy[3])
    vline(img, 22, 4, 8, navy[2])
    vline(img, 25, 4, 8, navy[2])
    hline(img, 19, 27, 8, navy[4])
    hline(img, 19, 27, 9, navy[2])
    hline(img, 19, 27, 10, navy[1])

    # Alloy Bed Frame & Under-Bed Drawers (x=5..27, y=11..13)
    hline(img, 5, 27, 11, steel[4])
    hline(img, 5, 27, 12, steel[2])
    hline(img, 5, 27, 13, steel[1])
    hline(img, 8, 11, 12, kuro[1])
    hline(img, 9, 10, 12, cw[4])
    hline(img, 20, 23, 12, kuro[1])
    hline(img, 21, 22, 12, cw[4])
    px(img, 15, 12, teal[5])
    px(img, 16, 12, teal[4])

    return img


# ---------------------------------------------------------------------------
# 8. sf-bench (32x16)
# 긴 벤치(쿠션 둘 + 금속 받침)
# ---------------------------------------------------------------------------
def build_sf_bench(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, tile, teal = (
        R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["tile"], R["teal"]
    )

    hline(img, 3, 10, 15, ink[0])
    hline(img, 22, 29, 15, ink[0])
    hline(img, 10, 22, 14, ink[0])

    # Side metallic grab brackets (x=1..2 & x=29..30, y=6..10)
    fill(img, 1, 6, 2, 10, steel[3])
    vline(img, 1, 6, 10, steel[0])
    px(img, 2, 6, cw[5])
    fill(img, 29, 6, 30, 10, steel[2])
    vline(img, 30, 6, 10, steel[0])
    px(img, 29, 6, cw[4])

    # Two Distinct Padded Cushions (Left: x=3..15, Right: x=16..28, y=3..9)
    for c_idx, (x0, x1) in enumerate([(3, 15), (16, 28)]):
        hline(img, x0 + 1, x1 - 1, 3, tile[1])
        for y in range(4, 8):
            px(img, x0, y, tile[1])
            px(img, x1, y, tile[0])
            hline(img, x0 + 1, x1 - 1, y, tile[5] if y == 4 else tile[4])
        hline(img, x0 + 1, x0 + 5, 4, tile[6])
        px(img, x0 + 4, 5, tile[2])
        px(img, x0 + 8, 5, tile[2])
        px(img, x0 + 4, 6, tile[5])
        px(img, x0 + 8, 6, tile[5])
        hline(img, x0 + 1, x1 - 1, 7, tile[6] if c_idx == 0 else tile[5])
        px(img, x0, 8, tile[0])
        hline(img, x0 + 1, x1 - 1, 8, tile[2])
        px(img, x1, 8, tile[0])
        px(img, x0, 9, tile[0])
        hline(img, x0 + 1, x1 - 1, 9, tile[1])
        px(img, x1, 9, tile[0])

    # Continuous Brushed Alloy Seat Frame Beam (y=10, x=2..29)
    hline(img, 2, 29, 10, steel[4])
    hline(img, 3, 14, 10, cw[4])
    px(img, 15, 10, steel[2])
    px(img, 16, 10, teal[5])
    hline(img, 3, 28, 11, steel[1])

    # Open 3/4 Metal Cantilever Legs
    fill(img, 8, 11, 9, 13, kuro[1])
    fill(img, 22, 11, 23, 13, kuro[1])
    for lx in (4, 25):
        vline(img, lx, 11, 14, steel[0])
        vline(img, lx + 1, 11, 14, cw[4] if lx == 4 else steel[4])
        vline(img, lx + 2, 11, 14, steel[2])
        vline(img, lx + 3, 11, 14, steel[0])
    hline(img, 3, 8, 14, steel[3])
    px(img, 3, 14, kuro[1])
    px(img, 8, 14, kuro[1])
    hline(img, 23, 28, 14, steel[2])
    px(img, 23, 14, kuro[1])
    px(img, 28, 14, kuro[0])

    return img


# ---------------------------------------------------------------------------
# 9. sf-bunk (32x32)
# 이층 침대(밝은 위 칸 매트 윗면·담요 + 두꺼운 틀 앞면 + 그늘진 아래 칸 + 사다리 + 기둥)
# ---------------------------------------------------------------------------
def build_sf_bunk(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    navy, blu, teal, tile = R["navy"], R["blue"], R["teal"], R["tile"]

    hline(img, 3, 30, 31, ink[0])
    hline(img, 5, 30, 30, ink[0])
    vline(img, 30, 27, 31, ink[0])

    # --- UPPER BUNK: Bright 3/4 Top Mattress + Crisp Pillow + Folded Blanket (y=2..7, x=5..26) ---
    hline(img, 5, 15, 2, steel[2])
    hline(img, 16, 26, 2, navy[1])
    for y in range(3, 8):
        hline(img, 5, 15, y, tile[6] if y < 6 else cw[3])
        hline(img, 16, 26, y, navy[4] if y < 6 else navy[3])
    # Upper white pillow (x=5..10, y=3..6) separated cleanly from cool sheet
    fill(img, 5, 3, 9, 6, wh[5])
    fill(img, 6, 3, 8, 5, wh[6])
    vline(img, 10, 3, 6, tile[4])
    hline(img, 5, 9, 6, tile[4])
    # Upper blanket fold cuff & quilt lines (x=16..26)
    vline(img, 16, 3, 7, blu[5])
    vline(img, 17, 3, 7, navy[5])
    vline(img, 21, 3, 7, navy[2])
    hline(img, 5, 15, 7, cw[5])
    hline(img, 16, 26, 7, navy[5])

    # Sleek low safety guardrail along front edge only (x=11..19, y=6..7)
    hline(img, 11, 19, 6, cw[5])
    px(img, 11, 7, steel[3])
    px(img, 19, 7, steel[3])

    # Thick Upper Bunk Structural Frame Front (y=8..11, x=5..26)
    hline(img, 5, 26, 8, wh[5])
    hline(img, 5, 26, 9, steel[4])
    hline(img, 5, 26, 10, steel[3])
    hline(img, 5, 26, 11, steel[1])
    hline(img, 8, 19, 9, steel[2])
    px(img, 6, 9, teal[5])
    px(img, 7, 9, teal[4])

    # --- SHADED LOWER BUNK INTERIOR (y=12..22, x=5..26) ---
    fill(img, 5, 12, 26, 14, ink[0])
    fill(img, 5, 15, 26, 17, kuro[1])
    px(img, 6, 15, teal[5])
    px(img, 7, 15, teal[3])
    px(img, 6, 16, tile[3])
    # Shaded lower pillow (x=5..10, y=17..21)
    fill(img, 5, 17, 9, 20, wh[2])
    fill(img, 6, 18, 8, 19, wh[3])
    vline(img, 10, 17, 20, tile[2])
    hline(img, 5, 10, 21, wh[0])
    # Shaded lower mattress sheet (x=11..14, y=18..22)
    fill(img, 11, 18, 14, 21, tile[3])
    hline(img, 11, 14, 22, tile[1])
    # Shaded lower folded navy blanket (x=15..26, y=18..22) clearly visible beside ladder!
    fill(img, 15, 18, 26, 21, navy[2])
    vline(img, 15, 18, 22, navy[4])
    vline(img, 16, 18, 22, navy[3])
    hline(img, 17, 26, 22, navy[1])

    # Thick Lower Bunk Frame & Under-Bed Crew Drawers (y=23..28, x=5..26)
    hline(img, 5, 26, 23, steel[4])
    for y in range(24, 28):
        hline(img, 5, 26, y, steel[2])
    hline(img, 5, 26, 28, kuro[0])
    for dx0, dx1 in [(6, 12), (14, 19)]:
        fill(img, dx0, 25, dx1, 27, kuro[1])
        hline(img, dx0 + 2, dx1 - 2, 26, steel[5])

    # --- FOUR STRUCTURAL PILLARS (Left x=2..4, Right x=27..29, y=1..30) ---
    for px0 in (2, 27):
        hline(img, px0, px0 + 2, 1, steel[1])
        px(img, px0, 2, steel[1])
        px(img, px0 + 1, 2, cw[5])
        px(img, px0 + 2, 2, cw[4])
        for y in range(3, 30):
            px(img, px0, y, steel[0])
            px(img, px0 + 1, y, cw[4] if px0 == 2 else steel[4])
            px(img, px0 + 2, y, steel[2] if px0 == 2 else steel[1])
        if px0 == 27:
            vline(img, 29, 2, 30, steel[0])
        fill(img, px0, 29, px0 + 2, 30, kuro[1])
        px(img, px0 + 1, 29, steel[4])

    # --- RIGHT-FRONT VERTICAL LADDER (x=21..25, y=7..30) ---
    px(img, 21, 7, cw[5])
    px(img, 25, 7, cw[5])
    for y in range(8, 30):
        px(img, 20, y, ink[0] if 12 <= y <= 22 else steel[1])
        px(img, 21, y, cw[5] if y % 4 != 0 else steel[4])
        px(img, 25, y, steel[4])
        px(img, 26, y, steel[0])
    for ry in (11, 15, 19, 23, 27):
        hline(img, 22, 24, ry, wh[5])
        hline(img, 22, 24, ry + 1, ink[0])
    px(img, 21, 30, kuro[1])
    px(img, 25, 30, kuro[1])

    return img


# ---------------------------------------------------------------------------
# 10. sf-captain-chair (16x16)
# 함장 의자(높은 등받이 + 주황 쿠션 + 흰 팔걸이)
# ---------------------------------------------------------------------------
def build_sf_captain_chair(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    org, cha, teal = R["orange"], R["cha"], R["teal"]

    # Grounded shadow
    hline(img, 3, 13, 15, ink[0])
    hline(img, 4, 13, 14, ink[0])

    # High Sculpted Command Backrest Shell (x=4..11 top, winged x=3..12 shoulders, y=0..6)
    hline(img, 5, 10, 0, steel[1])
    px(img, 4, 1, steel[1])
    hline(img, 5, 10, 1, wh[6])  # 3/4 top rim of high headrest shell
    px(img, 11, 1, steel[1])
    for y in range(2, 6):
        px(img, 3, y, steel[1] if y < 4 else steel[0])
        px(img, 4, y, wh[5] if y < 4 else cw[3])
        px(img, 11, y, cw[3] if y < 4 else steel[3])
        px(img, 12, y, steel[0])
    # Sculpted Orange Headrest & Backrest Lumbar Cushion (x=5..10, y=2..6)
    hline(img, 5, 10, 2, org[5])
    px(img, 6, 2, cha[7])
    hline(img, 5, 10, 3, org[4])
    hline(img, 5, 10, 4, org[2])  # deep neck recess separating headrest & backrest
    hline(img, 5, 10, 5, org[4])
    px(img, 5, 5, org[3])
    px(img, 10, 5, org[2])
    hline(img, 5, 10, 6, org[2])  # backrest meets seat crease

    # Forward-Projecting White Armrests on Left (x=1..4) & Right (x=11..14), y=6..10
    px(img, 1, 6, steel[1])
    hline(img, 2, 4, 6, wh[6])
    px(img, 1, 7, steel[0])
    px(img, 2, 7, wh[6])
    px(img, 3, 7, org[5])  # command pip on left armrest
    px(img, 4, 7, wh[5])
    for y in (8, 9):
        px(img, 1, y, steel[0])
        hline(img, 2, 3, y, wh[5] if y == 8 else cw[3])
        px(img, 4, y, steel[2])
    hline(img, 2, 4, 10, steel[1])

    hline(img, 11, 13, 6, wh[5])
    px(img, 14, 6, steel[0])
    px(img, 11, 7, wh[5])
    px(img, 12, 7, teal[5])  # glowing cyan tactical stud on right armrest
    px(img, 13, 7, wh[4])
    px(img, 14, 7, steel[0])
    for y in (8, 9):
        px(img, 11, y, steel[2])
        hline(img, 12, 13, y, cw[4] if y == 8 else cw[2])
        px(img, 14, y, steel[0])
    hline(img, 11, 13, 10, steel[1])

    # Forward-Projecting Plump 3/4 Orange Seat Cushion (x=4..11, y=7..10)
    hline(img, 5, 10, 7, org[4])
    hline(img, 4, 11, 8, org[5])
    px(img, 4, 8, org[3])
    px(img, 11, 8, org[3])
    hline(img, 4, 11, 9, cha[7])  # bright 3/4 front seat bolster
    px(img, 4, 9, org[4])
    px(img, 11, 9, org[3])
    hline(img, 4, 11, 10, org[2])  # front cushion drop thickness

    # Under-seat alloy pan & Swivel Pedestal Base (y=11..14)
    hline(img, 4, 11, 11, steel[2])
    for y in (12, 13):
        px(img, 6, y, steel[1])
        px(img, 7, y, cw[4])
        px(img, 8, y, steel[3])
        px(img, 9, y, steel[0])
    hline(img, 4, 6, 13, cw[4])
    hline(img, 9, 11, 13, steel[3])
    px(img, 3, 13, steel[1])
    px(img, 12, 13, steel[0])
    hline(img, 3, 12, 14, kuro[1])
    hline(img, 7, 8, 14, steel[4])

    return img


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    builders = {
        "sf-3d-printer": build_sf_3d_printer,
        "sf-analysis-console": build_sf_analysis_console,
        "sf-antenna-mast": build_sf_antenna_mast,
        "sf-barrier": build_sf_barrier,
        "sf-battery-bank": build_sf_battery_bank,
        "sf-beacon": build_sf_beacon,
        "sf-bed-single": build_sf_bed_single,
        "sf-bench": build_sf_bench,
        "sf-bunk": build_sf_bunk,
        "sf-captain-chair": build_sf_captain_chair,
    }
    for item_id, fn in builders.items():
        img = fn(ramps)
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        print(f"Generated {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
