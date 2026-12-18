#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel-art generator for micro-batch sf_station-b02 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, no #000000).
Craft rule: ZERO generic box templates — every item has bespoke hand-crafted 3/4 geometry,
non-boxy silhouette, directional upper-left lighting, and grounded contact shadows.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b02_out"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramp = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            ramp.append(rgb)
        pal[name] = ramp
    return pal


P = load_palette()


def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, c)


def line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


# ---------------------------------------------------------------------------
# 1. sf-cargo-crate (1x1 = 16x16)
# 화물 상자(주황 판 윗면 + 모서리 보강 + 위험 띠)
# ---------------------------------------------------------------------------
def make_sf_cargo_crate() -> Image.Image:
    img = new_canvas(1, 1)
    org = P["orange"]
    stl = P["steel"]
    kur = P["kuro"]
    tea = P["teal"]
    wht = P["white"]

    # Grounded contact shadow (bottom-right offset, chamfered)
    hline(img, 3, 14, 14, kur[0])
    hline(img, 4, 13, 15, kur[0])
    px(img, 14, 13, kur[0])
    px(img, 15, 13, kur[0])

    # Top plane (y=1..6): chamfered orange lid + 4 protruding steel corner bumpers
    # y=1: upper chamfered edge with corner bumper caps
    hline(img, 2, 4, 1, stl[2])
    hline(img, 5, 10, 1, org[1])
    hline(img, 11, 13, 1, stl[1])

    # y=2..5: 3/4 horizontal top lid surface
    for y in range(2, 6):
        hline(img, 4, 11, y, org[4] if y <= 3 else org[3])
    # Top lid upper-left gleam & recessed tie-down cross channels
    hline(img, 4, 9, 2, org[5])
    hline(img, 5, 10, 4, org[2])  # horizontal tie groove
    vline(img, 7, 2, 5, org[2])   # vertical tie groove
    vline(img, 8, 2, 5, org[1])
    # Central alloy tie-down puck on lid
    px(img, 7, 3, stl[5])
    px(img, 8, 3, stl[4])
    px(img, 7, 4, stl[4])
    px(img, 8, 4, stl[2])

    # Four heavy steel corner reinforcement bumpers on top lid (protruding to x=1 and x=14)
    # Top-left bumper
    for x, y, c in [
        (1, 2, stl[2]), (2, 2, stl[5]), (3, 2, stl[4]),
        (1, 3, stl[3]), (2, 3, wht[5]), (3, 3, stl[2]),
    ]:
        px(img, x, y, c)
    # Top-right bumper
    for x, y, c in [
        (12, 2, stl[4]), (13, 2, stl[3]), (14, 2, stl[1]),
        (12, 3, stl[2]), (13, 3, stl[4]), (14, 3, stl[1]),
    ]:
        px(img, x, y, c)
    # Continuous lid side bevels at y=4 connecting upper & front lid corner bumpers
    px(img, 1, 4, stl[2]); px(img, 2, 4, org[4]); px(img, 3, 4, org[4])
    px(img, 12, 4, org[3]); px(img, 13, 4, org[2]); px(img, 14, 4, stl[1])
    # Front-left lid corner bumper (y=5..6)
    for x, y, c in [
        (1, 5, stl[2]), (2, 5, stl[5]), (3, 5, stl[4]),
        (1, 6, stl[1]), (2, 6, stl[6]), (3, 6, stl[4]),
    ]:
        px(img, x, y, c)
    # Front-right lid corner bumper (y=5..6)
    for x, y, c in [
        (12, 5, stl[3]), (13, 5, stl[4]), (14, 5, stl[1]),
        (12, 6, stl[4]), (13, 6, stl[3]), (14, 6, stl[0]),
    ]:
        px(img, x, y, c)

    # y=6: Crisp front orange lid bullnose lip between corner bumpers
    hline(img, 4, 11, 6, org[5])
    px(img, 10, 6, org[4])
    px(img, 11, 6, org[4])

    # y=7: Deep 1px under-lid eave shadow (waist notched in by 1px at sides -> x=2..13)
    hline(img, 2, 13, 7, org[0])
    px(img, 2, 7, stl[1])
    px(img, 13, 7, stl[0])

    # y=8..10: Front cargo hatch & recessed central latch bay (waist x=2..13, non-boxy side notch)
    for y in range(8, 11):
        px(img, 2, y, stl[2] if y < 10 else stl[1])
        px(img, 3, y, org[3])
        px(img, 4, y, org[2])
        hline(img, 5, 10, y, kur[1])
        px(img, 11, y, org[2])
        px(img, 12, y, org[1])
        px(img, 13, y, stl[0])

    # Central lock bar + glowing cyan RFID tag
    hline(img, 6, 8, 9, stl[5])
    hline(img, 6, 8, 10, stl[2])
    px(img, 10, 8, tea[5])
    px(img, 9, 8, tea[3])

    # y=11..12: Lower protruding bumper cheeks (x=1..14) + high-contrast diagonal hazard stripe band
    for y in (11, 12):
        px(img, 1, y, stl[2])
        px(img, 2, y, stl[4] if y == 11 else stl[3])
        for x in range(3, 13):
            stripe = ((x + y) % 4) < 2
            px(img, x, y, org[4] if stripe else kur[1])
        px(img, 13, y, stl[2])
        px(img, 14, y, stl[0])
    # Highlight top of hazard band slightly on left
    px(img, 3, 11, org[5])
    px(img, 4, 11, org[5])

    # y=13: Heavy steel skid base with center fork clearance notch
    hline(img, 2, 5, 13, stl[3])
    px(img, 2, 13, stl[1])
    hline(img, 6, 9, 13, kur[0])  # forklift center gap
    hline(img, 10, 13, 13, stl[2])
    px(img, 13, 13, stl[0])

    return img


# ---------------------------------------------------------------------------
# 2. sf-centrifuge (1x1 = 16x16)
# 원심분리기(흰 원통 + 윗면 투명 뚜껑 속 회전자 + 램프)
# ---------------------------------------------------------------------------
def make_sf_centrifuge() -> Image.Image:
    img = new_canvas(1, 1)
    wht = P["white"]
    cwh = P["coolwhite"]
    gls = P["glass"]
    stl = P["steel"]
    kur = P["kuro"]
    tea = P["teal"]
    grn = P["green"]
    org = P["orange"]
    red = P["red"]
    blu = P["blue"]

    # Curved contact shadow at base
    hline(img, 4, 13, 14, kur[0])
    hline(img, 5, 12, 15, kur[0])
    px(img, 14, 13, kur[0])

    # Compact rear hinge clasp at top center (y=0)
    px(img, 7, 0, stl[3])
    px(img, 8, 0, stl[2])

    # Cylindrical drum footprint across y=8..13 (x=2..13), curving at y=13..14
    cylinder_cols = {
        2: stl[1],
        3: cwh[3],
        4: wht[5],
        5: wht[6],
        6: wht[5],
        7: wht[4],
        8: wht[4],
        9: cwh[3],
        10: cwh[2],
        11: cwh[1],
        12: wht[0],
        13: stl[1],
    }
    for y in range(6, 14):
        x_min, x_max = (3, 12) if y == 13 else (2, 13)
        for x in range(x_min, x_max + 1):
            c = cylinder_cols[x]
            if y == 13 and x in (3, 12):
                c = stl[1]
            px(img, x, y, c)

    # Rubber shock feet at base
    px(img, 3, 13, kur[1])
    px(img, 4, 14, kur[2])
    px(img, 11, 14, kur[1])
    px(img, 12, 13, kur[1])

    # 3/4 Elliptical Top Dome Lid (y=1..7, 7px tall ellipse!)
    ellipse_rows = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (3, 12),
        7: (5, 10),
    }
    # Curved sub-lid shadow seam on cylinder front
    for x in range(2, 14):
        seam_y = 8 if 5 <= x <= 10 else (7 if 3 <= x <= 12 else 6)
        px(img, x, seam_y, cwh[0] if x < 11 else stl[1])

    # Paint outer white polymer lid rim
    for y, (x0, x1) in ellipse_rows.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y in (1, 7):
                if y == 1:
                    c = stl[2] if x in (5, 10) else wht[5]
                elif y == 7:
                    c = wht[6] if x <= 8 else cwh[4]
                elif x == x0:
                    c = cwh[2] if y <= 2 else wht[5]
                else:
                    c = stl[1] if y >= 4 else cwh[1]
                px(img, x, y, c)
            else:
                px(img, x, y, wht[5] if (x + y) <= 10 else cwh[3])

    # Inner transparent dome viewport (recessed circular glass window showing 4-tube rotor!)
    glass_rows = {
        2: (5, 10),
        3: (4, 11),
        4: (4, 11),
        5: (4, 11),
        6: (5, 10),
    }
    for y, (gx0, gx1) in glass_rows.items():
        for x in range(gx0, gx1 + 1):
            # Darker chamber rim top-left, lighter bounce bottom-right
            px(img, x, y, gls[1] if y <= 3 else gls[2])

    # 4-spoke centrifuge rotor inside glass dome
    hline(img, 5, 10, 4, stl[3])
    vline(img, 7, 2, 6, stl[3])
    vline(img, 8, 2, 6, stl[2])
    # Central silver rotor spindle
    px(img, 7, 4, wht[6])
    px(img, 8, 4, stl[5])
    # Micro sample vials spinning in rotor slots
    px(img, 5, 4, tea[5])   # cyan sample left
    px(img, 10, 4, tea[4])  # cyan sample right
    px(img, 7, 3, org[4])   # amber reagent top
    px(img, 8, 5, blu[5])   # blue sample front
    # Curved glass dome specular highlight (upper-left arc)
    px(img, 5, 2, wht[6])
    px(img, 6, 2, gls[6])
    px(img, 4, 3, gls[6])
    px(img, 9, 6, gls[5])

    # Front curved recessed control panel & status lamps (y=9..12, x=5..10)
    for y in range(9, 13):
        for x in range(5, 11):
            if (x in (5, 10)) and y in (9, 12):
                continue  # rounded panel corners
            px(img, x, y, kur[1] if y < 12 else kur[2])
    # Glowing digital RPM bar + status LEDs
    px(img, 6, 10, tea[5])
    px(img, 7, 10, gls[6])
    px(img, 8, 10, tea[4])
    px(img, 6, 11, stl[4])
    px(img, 7, 11, stl[3])
    px(img, 9, 10, grn[4])  # active green lamp
    px(img, 9, 11, red[3])  # emergency stop button

    return img


# ---------------------------------------------------------------------------
# 3. sf-comms-relay (2x2 = 32x32)
# 통신 중계기(넓은 장비 상자 윗면(환기 격자·안테나 받침) + 위를 향한 작은 접시 + 앞 램프 패널)
# ---------------------------------------------------------------------------
def make_sf_comms_relay() -> Image.Image:
    img = new_canvas(2, 2)
    stl = P["steel"]
    cwh = P["coolwhite"]
    wht = P["white"]
    kur = P["kuro"]
    ink = P["ink"]
    tea = P["teal"]
    gls = P["glass"]
    org = P["orange"]
    grn = P["green"]
    til = P["tile"]

    # Grounded contact shadow under dual skids & hull
    hline(img, 3, 29, 30, kur[0])
    hline(img, 4, 11, 31, kur[0])
    hline(img, 21, 28, 31, kur[0])
    vline(img, 30, 26, 29, kur[0])

    # Heavy anchored base skids (left x=3..10, right x=21..28, y=28..30) — non-boxy under-clearance
    for sx0, sx1 in [(3, 10), (21, 28)]:
        hline(img, sx0, sx1, 28, stl[3])
        hline(img, sx0, sx1, 29, stl[2])
        hline(img, sx0 + 1, sx1 - 1, 30, stl[1])
        px(img, sx0, 28, stl[1])
        px(img, sx1, 28, stl[0])
        px(img, sx0 + 2, 29, stl[5])  # anchor bolt
        px(img, sx1 - 2, 29, stl[4])
    # Recessed dark cable under-tray between skids
    hline(img, 11, 20, 28, kur[1])
    hline(img, 12, 19, 29, kur[0])

    # External side conduits & heat-sink fins (x=1..2 on left, x=29..30 on right, y=15..26)
    for y in range(16, 27):
        # Left armored orange/steel coax conduit pipe
        px(img, 1, y, stl[1])
        px(img, 2, y, org[3] if y in (18, 23) else stl[4])
        # Right radiator cooling fins
        fin = (y % 2 == 0)
        px(img, 29, y, stl[3] if fin else kur[1])
        px(img, 30, y, stl[1] if fin else kur[0])

    # Main Relay Cabinet Hull: 3/4 Top Deck (y=10..17, 8px deep parallel horizontal top surface!)
    for y in range(10, 18):
        x0 = 4 if y in (10, 17) else 3
        x1 = 27 if y in (10, 17) else 28
        for x in range(x0, x1 + 1):
            if y == 10:
                c = stl[1]
            elif x == x0:
                c = stl[2]
            elif x == x1:
                c = stl[0]
            elif y == 17:
                c = wht[5] if x < 20 else cwh[4]  # crisp 1px front bevel
            else:
                # Subtle upper-left to lower-right platinum gradient
                c = cwh[4] if (x + y) < 28 else cwh[3]
            px(img, x, y, c)
    # Deck seam line separating turret side and vent/mast side
    vline(img, 14, 11, 16, stl[3])
    vline(img, 15, 11, 16, cwh[5])

    # Top Deck Feature A: Recessed Ventilation Louver Grate (x=16..22, y=11..15)
    for y in range(11, 16):
        for x in range(16, 23):
            if x in (16, 22) or y in (11, 15):
                px(img, x, y, stl[2] if (x == 16 or y == 11) else stl[4])
            else:
                px(img, x, y, stl[3] if (y % 2 == 1) else kur[0])

    # Top Deck Feature B: Right Antenna Base Socket & Tall Whip Mast (x=23..27, y=1..15)
    for y in range(12, 16):
        for x in range(24, 28):
            px(img, x, y, stl[2] if x in (24, 27) or y == 12 else stl[4])
    # Tall whip antenna mast rising skyward (y=1..13)
    vline(img, 25, 3, 13, stl[5])
    vline(img, 26, 4, 13, stl[2])
    hline(img, 23, 28, 6, stl[4])   # cross dipole bar
    px(img, 23, 5, stl[5])
    px(img, 28, 5, stl[3])
    px(img, 25, 1, tea[5])          # glowing cyan tip beacon
    px(img, 25, 2, org[5])          # amber collar
    px(img, 26, 2, org[3])
    # Secondary short telemetry stub aerial
    vline(img, 20, 7, 11, stl[4])
    px(img, 20, 6, org[4])

    # Top Deck Feature C: Skyward-Aimed Small Parabolic Dish on Left Turret (x=2..14, y=2..15)
    # Turret base collar on top deck (x=6..12, y=12..15)
    hline(img, 6, 12, 15, stl[1])
    hline(img, 6, 12, 14, stl[3])
    hline(img, 7, 11, 13, stl[4])
    px(img, 8, 14, stl[5])
    # Tilted elliptical dish facing upper-right sky (cx=8.5, cy=7.5)
    for y in range(2, 14):
        for x in range(2, 15):
            dx = x - 8.5
            dy = y - 7.5
            # Rotated coordinates: u along (+0.7, -0.7) skyward normal, v along (+0.7, +0.7) rim major axis
            u = (dx - dy) * 0.7071
            v = (dx + dy) * 0.7071
            # Rear steel shell offset slightly down-left
            ub = u + 1.1
            vb = v - 0.3
            in_front = (u / 4.0) ** 2 + (v / 5.6) ** 2 <= 1.0
            in_back = (ub / 3.8) ** 2 + (vb / 5.2) ** 2 <= 1.0
            if in_front:
                rim_dist = (u / 4.0) ** 2 + (v / 5.6) ** 2
                if rim_dist > 0.76:
                    px(img, x, y, stl[2] if u < 0 else wht[6])
                else:
                    # Concave inner bowl: upper-left wall shaded, lower-right wall catches sunlight
                    if u < -0.8:
                        c = cwh[2]
                    elif u < 0.6:
                        c = wht[4]
                    else:
                        c = wht[6]
                    # Subtle cross rib seam inside dish
                    if abs(v) < 0.55:
                        c = cwh[3]
                    px(img, x, y, c)
            elif in_back and u < -0.5:
                px(img, x, y, stl[1] if ub < -2.2 else stl[3])

    # Dish central feed horn stalk pointing toward upper-right focus (12, 4)
    px(img, 8, 8, stl[2])
    line(img, 9, 7, 11, 5, stl[4])
    px(img, 11, 4, org[4])
    px(img, 12, 4, tea[5])
    px(img, 12, 3, wht[6])

    # Front Bulkhead Body (y=18..27, x=3..28)
    hline(img, 3, 28, 18, kur[0])  # deep 1px eave shadow under deck lip
    for y in range(19, 28):
        for x in range(3, 29):
            if x == 3:
                c = stl[2]
            elif x == 28:
                c = stl[0]
            elif y == 27:
                c = stl[1]
            else:
                c = til[2] if x < 18 else stl[3]
            px(img, x, y, c)
    # Center vertical structural divider rib
    vline(img, 17, 19, 27, stl[1])
    vline(img, 18, 19, 27, stl[4])

    # Left Front Bay: Active Lamp & Waveform Telemetry Panel (x=5..16, y=19..26)
    for y in range(19, 25):
        for x in range(5, 17):
            px(img, x, y, ink[0] if (6 <= x <= 12 and 20 <= y <= 23) else kur[1])
    # Glowing cyan carrier-wave readout on screen
    for x, wy in [(6, 22), (7, 21), (8, 20), (9, 22), (10, 23), (11, 21), (12, 20)]:
        px(img, x, wy, tea[5])
        if wy + 1 <= 23:
            px(img, x, wy + 1, gls[3])
    # Lamp matrix column (x=14..15, y=20..23)
    px(img, 14, 20, grn[5]); px(img, 15, 20, grn[3])
    px(img, 14, 21, tea[5]); px(img, 15, 21, tea[4])
    px(img, 14, 22, org[5]); px(img, 15, 22, org[3])
    px(img, 14, 23, tea[4]); px(img, 15, 23, gls[5])
    # Lower coaxial jacks & draped jumper cable
    px(img, 6, 25, stl[5]); px(img, 9, 25, stl[5]); px(img, 12, 25, org[4])
    hline(img, 6, 9, 26, kur[0])

    # Right Front Bay: Armored Service Hatch with Hazard Stripe & Latch (x=19..26, y=19..26)
    hline(img, 19, 26, 19, stl[2])
    vline(img, 19, 19, 26, stl[2])
    vline(img, 26, 19, 26, stl[1])
    # Orange/dark hazard decal bar
    for x in range(20, 26):
        px(img, x, 20, org[4] if (x % 2 == 0) else kur[1])
        px(img, x, 21, org[3] if (x % 2 == 1) else kur[1])
    # Recessed latch handle & lower vent slots
    vline(img, 20, 22, 24, stl[5])
    vline(img, 21, 22, 24, kur[1])
    hline(img, 22, 25, 23, kur[1])
    hline(img, 22, 25, 25, kur[1])

    return img


# ---------------------------------------------------------------------------
# 4. sf-console-big (3x1 = 48x16)
# 함교 주 조종 콘솔(윗면 화면 셋 + 자판 + 앞 패널 램프 줄)
# ---------------------------------------------------------------------------
def make_sf_console_big() -> Image.Image:
    img = new_canvas(3, 1)
    stl = P["steel"]
    cwh = P["coolwhite"]
    wht = P["white"]
    kur = P["kuro"]
    ink = P["ink"]
    nav = P["navy"]
    gls = P["glass"]
    tea = P["teal"]
    org = P["orange"]
    grn = P["green"]
    blu = P["blue"]

    # Grounded contact shadow under 3 sculpted bridge stanchions
    hline(img, 2, 46, 15, kur[0])
    hline(img, 3, 10, 14, kur[0])
    hline(img, 19, 29, 14, kur[0])
    hline(img, 38, 45, 14, kur[0])

    # Sculpted Front Apron & Stanchions (y=10..14) — chamfered wings, recessed knee/conduit bays
    # y=10: Deep 1px under-lip eave shadow across full wrap-around console width (x=2..45)
    hline(img, 2, 45, 10, kur[0])

    for y in range(11, 14):
        x0 = 2 if y < 13 else 3
        x1 = 45 if y < 13 else 44
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = stl[1]
            elif x in (13, 34):
                c = stl[4]  # structural bay ribs
            elif x in (14, 33):
                c = kur[1]
            else:
                c = stl[2] if y == 13 else stl[3]
            px(img, x, y, c)

    # Carve non-boxy under-arch gaps between the 3 floor stanchions at y=13..14
    for x in range(10, 19):
        px(img, x, 13, kur[1])
        px(img, x, 14, kur[0])
    for x in range(29, 38):
        px(img, x, 13, kur[1])
        px(img, x, 14, kur[0])
    # Stanchion anchor pads at y=14
    hline(img, 3, 9, 14, stl[2]); px(img, 4, 14, stl[4])
    hline(img, 19, 28, 14, stl[2]); px(img, 21, 14, stl[4])
    hline(img, 38, 44, 14, stl[1]); px(img, 39, 14, stl[3])

    # Front Panel Continuous Lamp Row (y=11..12) across all 3 bays!
    # Left bay lamp strip (x=4..11)
    hline(img, 4, 11, 11, kur[1])
    for x, lc in [(5, tea[5]), (6, tea[4]), (8, gls[5]), (9, tea[5]), (10, grn[4])]:
        px(img, x, 11, lc)
    # Center helm lamp strip (x=16..31)
    hline(img, 16, 31, 11, kur[0])
    hline(img, 16, 31, 12, kur[1])
    lamp_seq = [tea[5], tea[4], gls[6], tea[5], blu[4], org[5], org[4], blu[4], tea[5], gls[6], tea[4], grn[4]]
    for idx, lc in enumerate(lamp_seq):
        px(img, 18 + idx, 11, lc)
    # Right bay lamp strip (x=36..43)
    hline(img, 36, 43, 11, kur[1])
    for x, lc in [(37, grn[4]), (38, tea[5]), (39, tea[4]), (41, org[4]), (42, org[5])]:
        px(img, x, 11, lc)

    # 3/4 Control Deck Top Plane (y=4..9 = 6px deep visible horizontal top deck!): wrap-around chamfered wings!
    deck_bounds = {
        4: (3, 44),
        5: (2, 45),
        6: (2, 45),
        7: (1, 46),
        8: (1, 46),
        9: (2, 45),
    }
    for y, (x0, x1) in deck_bounds.items():
        for x in range(x0, x1 + 1):
            if y == 4:
                c = stl[2]
            elif x == x0:
                c = stl[2]
            elif x == x1:
                c = stl[0]
            elif y == 9:
                c = wht[6] if x < 30 else cwh[4]  # crisp bullnose front lip
            else:
                c = cwh[4] if x < 28 else cwh[3]
            px(img, x, y, c)
    # Chamfer seam lines separating left wing, center bridge, right wing on deck
    vline(img, 13, 6, 8, stl[3])
    vline(img, 34, 6, 8, stl[3])

    # Tactile Keyboards & Flight Controls on the 3/4 Top Deck (y=6..8)
    # Left wing key cluster (x=4..11, y=6..8)
    for x in range(4, 12):
        px(img, x, 6, kur[1])
        px(img, x, 7, gls[5] if (x % 2 == 0) else kur[2])
    px(img, 5, 8, tea[4]); px(img, 10, 8, org[4])

    # Center helm wide illuminated keyboard + dual thrust sliders (x=15..32, y=6..8)
    for y in (6, 7, 8):
        hline(img, 15, 27, y, kur[1])
    for x in range(16, 27):
        px(img, x, 6, gls[5] if x % 2 == 0 else tea[3])
        px(img, x, 7, wht[5] if x % 3 != 0 else gls[4])
    hline(img, 18, 24, 8, cwh[4])  # spacebar
    # Dual throttle levers & master alert button on center-right (x=28..32)
    vline(img, 29, 6, 8, kur[1]); px(img, 29, 6, stl[6])
    vline(img, 30, 6, 8, kur[1]); px(img, 30, 7, stl[5])
    px(img, 32, 7, org[5]); px(img, 32, 8, org[3])

    # Right wing engineering matrix pad (x=36..43, y=6..8)
    for x in range(36, 44):
        px(img, x, 6, kur[1])
        px(img, x, 7, kur[1])
    px(img, 37, 6, grn[4]); px(img, 38, 6, tea[5]); px(img, 40, 6, blu[4]); px(img, 42, 6, org[4])
    px(img, 37, 7, tea[4]); px(img, 39, 7, gls[5]); px(img, 41, 7, tea[5]); px(img, 42, 7, wht[5])

    # Three Slim-Bezel 3/4 Angled Display Screens Along Rear Crest (Class B: 1px slim top bezel!)
    # Screen 1 (Left Tactical Radar: x=3..12, y=1..5)
    for y in range(1, 6):
        for x in range(3, 13):
            if y == 1:
                px(img, x, y, cwh[5] if 4 <= x <= 11 else stl[2])
            elif x in (3, 12) or y == 5:
                px(img, x, y, stl[2] if x == 3 else stl[1])
            else:
                px(img, x, y, ink[0])
    # Radar sweep graphics
    px(img, 7, 2, tea[4]); px(img, 8, 2, tea[4])
    px(img, 6, 3, tea[3]); px(img, 7, 3, wht[6]); px(img, 8, 3, tea[5]); px(img, 9, 3, tea[4])
    px(img, 7, 4, tea[3]); px(img, 8, 4, tea[4]); px(img, 10, 2, org[5])

    # Screen 2 (Center Raised Wide Astrogation Display: x=14..33, y=0..5 — raised 1px higher!)
    for y in range(0, 6):
        for x in range(14, 34):
            if y == 0:
                if x in (14, 33):
                    continue
                px(img, x, y, wht[5] if x < 26 else cwh[4])
            elif x in (14, 33) or y == 5:
                px(img, x, y, stl[3] if x == 14 else stl[1])
            else:
                px(img, x, y, nav[0] if x < 25 else ink[0])
    # Astrogation trajectory vector, planet & reticle inside center screen
    for x, sy in [(16, 4), (17, 4), (18, 3), (19, 3), (20, 2), (21, 2), (22, 2), (23, 3)]:
        px(img, x, sy, tea[5] if x % 2 == 0 else gls[5])
    # Holographic planet / orbital ring at x=25..27, y=2..3
    px(img, 25, 2, blu[5]); px(img, 26, 2, gls[6]); px(img, 25, 3, blu[3]); px(img, 26, 3, blu[4])
    # Target lock reticle on right side of main screen
    px(img, 29, 2, org[5]); px(img, 31, 2, org[4]); px(img, 30, 3, wht[6]); px(img, 29, 4, org[4]); px(img, 31, 4, org[3])

    # Screen 3 (Right Systems Telemetry Bars: x=35..44, y=1..5)
    for y in range(1, 6):
        for x in range(35, 45):
            if y == 1:
                px(img, x, y, cwh[4] if 36 <= x <= 43 else stl[1])
            elif x in (35, 44) or y == 5:
                px(img, x, y, stl[2] if x == 35 else stl[0])
            else:
                px(img, x, y, ink[0])
    # Vertical telemetry bar charts
    vline(img, 37, 2, 4, grn[4]); px(img, 37, 2, grn[5])
    vline(img, 39, 3, 4, tea[5])
    vline(img, 41, 2, 4, blu[4]); px(img, 41, 2, gls[6])
    vline(img, 43, 3, 4, org[4]); px(img, 43, 2, org[5])

    return img


# ---------------------------------------------------------------------------
# 5. sf-console-desk (2x1 = 32x16)
# 조종 콘솔(윗면 화면 둘 + 자판 줄 + 앞면 눌린 패널)
# ---------------------------------------------------------------------------
def make_sf_console_desk() -> Image.Image:
    img = new_canvas(2, 1)
    stl = P["steel"]
    cwh = P["coolwhite"]
    wht = P["white"]
    kur = P["kuro"]
    ink = P["ink"]
    nav = P["navy"]
    gls = P["glass"]
    tea = P["teal"]
    org = P["orange"]
    grn = P["green"]

    # Grounded contact shadow
    hline(img, 3, 29, 15, kur[0])
    px(img, 29, 14, kur[0])

    # Twin flared leg pillars (x=3..7 and x=24..28, y=10..14) + Sunken Front Panel (x=8..23, y=10..14)
    hline(img, 2, 29, 10, kur[0])  # deep 1px overhang shadow beneath cantilevered desk top

    for y in range(11, 15):
        # Left flared white/alloy leg pillar
        px(img, 3, y, stl[2])
        px(img, 4, y, cwh[4] if y < 14 else stl[3])
        px(img, 5, y, cwh[3] if y < 14 else stl[3])
        px(img, 6, y, cwh[2] if y < 14 else stl[2])
        px(img, 7, y, stl[1])

        # Right flared white/alloy leg pillar
        px(img, 24, y, stl[2])
        px(img, 25, y, cwh[3] if y < 14 else stl[2])
        px(img, 26, y, cwh[2] if y < 14 else stl[2])
        px(img, 27, y, cwh[1] if y < 14 else stl[1])
        px(img, 28, y, stl[0])

    # Sunken / pressed front panel (앞면 눌린 패널: x=8..23, y=11..14)
    hline(img, 8, 23, 11, kur[0])  # recessed inner top shadow
    for x in range(8, 24):
        px(img, x, 12, kur[1])
        px(img, x, 13, kur[2])
        px(img, x, 14, stl[2])     # lower recessed sill lip
    px(img, 8, 12, kur[0]); px(img, 8, 13, kur[0])  # left inner shadow of sunken panel
    # Micro status lamps & louver slots inside sunken panel
    px(img, 10, 12, tea[5])
    px(img, 11, 12, grn[4])
    px(img, 13, 12, org[4])
    hline(img, 16, 21, 12, kur[0])
    hline(img, 16, 21, 13, stl[1])

    # Cantilevered 3/4 Control Surface (y=4..9 = 6px deep horizontal top deck, x=1..30 with angled side bumpers!)
    for y in range(4, 10):
        x0 = 2 if y in (4, 5, 9) else 1
        x1 = 29 if y in (4, 5, 9) else 30
        for x in range(x0, x1 + 1):
            if y == 4:
                c = stl[2]
            elif x == x0:
                c = stl[3] if y in (6, 7) else stl[1]
            elif x == x1:
                c = stl[1] if y in (6, 7) else stl[0]
            elif y == 9:
                c = wht[6] if x < 20 else cwh[4]  # bright front desk bevel
            else:
                c = wht[5] if (x + y) < 22 else cwh[3]
            px(img, x, y, c)
    # Orange bumper accents on cantilevered side cheeks
    px(img, 1, 7, org[4])
    px(img, 30, 7, org[3])

    # Tactile keyboard row + right trackball puck on top surface (y=6..8)
    for x in range(4, 21):
        px(img, x, 6, kur[1])
        px(img, x, 7, gls[5] if (x % 2 == 0) else kur[2])
        px(img, x, 8, wht[4] if (7 <= x <= 17) else kur[1])
    # Right rotary/trackball module (x=22..27, y=6..8)
    for y in range(6, 9):
        hline(img, 22, 27, y, kur[1])
    px(img, 24, 7, org[5]); px(img, 25, 7, org[3])  # amber trackball
    px(img, 23, 6, tea[5]); px(img, 26, 8, grn[4])

    # Dual Top Display Screens (y=1..5: Left x=3..14, Right x=17..28, center spine gap x=15..16)
    # Center cable spine & status jewel
    px(img, 15, 3, stl[3]); px(img, 16, 3, stl[2])
    px(img, 15, 4, tea[5]); px(img, 16, 4, stl[2])

    # Left Screen (x=3..14, y=1..5): Blue/cyan orbital vector map
    for y in range(1, 6):
        for x in range(3, 15):
            if y == 1:
                px(img, x, y, wht[5] if 4 <= x <= 13 else stl[2])
            elif x in (3, 14) or y == 5:
                px(img, x, y, stl[3] if x == 3 else stl[1])
            else:
                px(img, x, y, nav[1])
    hline(img, 5, 12, 3, gls[3])
    vline(img, 8, 2, 4, gls[3])
    px(img, 6, 4, tea[5]); px(img, 7, 3, tea[5]); px(img, 9, 2, gls[6]); px(img, 11, 2, org[4])

    # Right Screen (x=17..28, y=1..5): Dark code/diagnostic readout
    for y in range(1, 6):
        for x in range(17, 29):
            if y == 1:
                px(img, x, y, cwh[4] if 18 <= x <= 27 else stl[1])
            elif x in (17, 28) or y == 5:
                px(img, x, y, stl[2] if x == 17 else stl[0])
            else:
                px(img, x, y, ink[0])
    hline(img, 19, 24, 2, tea[5])
    hline(img, 19, 22, 3, gls[5])
    hline(img, 24, 26, 3, org[4])
    hline(img, 19, 25, 4, tea[3])
    px(img, 26, 2, grn[4])

    return img


# ---------------------------------------------------------------------------
# 6. sf-container (3x2 = 48x32)
# 운송 컨테이너(주름 판 앞면 + 윗면 이음 + 문 잠금대)
# ---------------------------------------------------------------------------
def make_sf_container() -> Image.Image:
    img = new_canvas(3, 2)
    til = P["tile"]
    stl = P["steel"]
    kur = P["kuro"]
    ink = P["ink"]
    org = P["orange"]
    wht = P["white"]
    tea = P["teal"]
    grn = P["green"]

    # Grounded contact shadow (y=30..31, shifted 1px right)
    hline(img, 2, 46, 30, kur[0])
    hline(img, 3, 45, 31, kur[0])
    vline(img, 46, 12, 29, kur[0])

    # 3/4 Top Roof (y=2..11 = 10px deep horizontal roof plane!)
    # Main roof body spans x=2..45, while 4 corner twist-lock castings protrude to x=1..4 and x=43..46!
    for y in range(2, 12):
        for x in range(2, 46):
            if y == 2:
                c = kur[1]
            elif y == 3:
                c = til[5] if x < 30 else til[4]  # crisp rear-top roof edge highlight so roof pops off dark floors
            elif x == 2:
                c = til[3]
            elif x == 45:
                c = til[0]
            elif y == 11:
                c = stl[5] if x < 32 else stl[4]  # front steel roof header beam
            else:
                c = til[4] if (x + y * 2) < 44 else til[3]
            px(img, x, y, c)

    # Transverse roof panel weld seams (윗면 이음) at x=16 and x=31 + pressed ribs
    for sx in (16, 31):
        vline(img, sx, 3, 10, til[1])
        vline(img, sx + 1, 3, 10, til[5])
    for rx in (7, 11, 21, 26, 36, 40):
        vline(img, rx, 4, 9, til[5] if rx < 28 else til[4])
        vline(img, rx + 1, 4, 9, til[2])

    # High-visibility orange diagonal hazard stripe & white stencil ID on left roof bay
    for y in range(4, 10):
        for x in range(5, 14):
            if 11 <= (x + y) <= 13:
                px(img, x, y, org[5] if y < 7 else org[4])
            elif (x + y) == 14:
                px(img, x, y, org[2])
    hline(img, 19, 23, 5, wht[5])
    px(img, 19, 6, wht[4]); px(img, 21, 6, wht[4]); px(img, 23, 6, wht[4])

    # Four Protruding Corner Twist-Lock Castings on Roof (x=1..4 & x=43..46 at y=2..4 and y=9..11)
    def draw_corner_casting(cx0: int, cy0: int, right_side: bool) -> None:
        top_c = stl[4] if right_side else stl[5]
        mid_c = stl[3] if right_side else stl[4]
        edg_c = stl[0] if right_side else stl[1]
        for dy in range(3):
            for dx in range(4):
                px(img, cx0 + dx, cy0 + dy, mid_c)
        hline(img, cx0, cx0 + 3, cy0, stl[1] if cy0 == 2 else top_c)
        if not right_side:
            vline(img, cx0, cy0, cy0 + 2, stl[2])
            px(img, cx0 + 1, cy0 + 1, ink[0])  # crane twist-lock socket
            px(img, cx0 + 2, cy0 + 1, ink[0])
            px(img, cx0 + 1, cy0 + 2, stl[6])
        else:
            vline(img, cx0 + 3, cy0, cy0 + 2, edg_c)
            px(img, cx0 + 1, cy0 + 1, ink[0])
            px(img, cx0 + 2, cy0 + 1, ink[0])
            px(img, cx0 + 1, cy0 + 2, stl[5])

    draw_corner_casting(1, 2, False)
    draw_corner_casting(43, 2, True)
    draw_corner_casting(1, 9, False)
    draw_corner_casting(43, 9, True)

    # y=12: Deep 1px overhang shadow beneath front roof header rail
    hline(img, 2, 45, 12, ink[0])

    # Front Wall Left/Center (x=2..30, y=13..27): Deep Corrugated Steel Ribs (주름 판 앞면)
    for y in range(13, 28):
        px(img, 2, y, stl[3] if y < 26 else stl[2])  # left corner post
        px(img, 3, y, stl[4])
        for x in range(4, 31):
            phase = (x - 4) % 4
            if phase == 0:
                c = til[4] if y > 13 else til[3]  # lit rib crest
            elif phase == 1:
                c = til[3] if y > 13 else til[2]  # rib flat
            elif phase == 2:
                c = til[1]                        # rib shadow slope
            else:
                c = til[0]                        # deep groove
            px(img, x, y, c)
    # Horizontal pressed stiffener belt across corrugation at y=20
    for x in range(4, 31):
        if (x - 4) % 4 in (0, 1):
            px(img, x, 20, til[2])
            px(img, x, 21, til[5])

    # Bolted Cargo Manifest & Orange Hazard Placard on Corrugated Wall (x=7..18, y=16..21)
    for y in range(16, 22):
        for x in range(7, 19):
            px(img, x, y, kur[1] if (7 < x < 18 and 16 < y < 21) else stl[2])
    # Orange cargo block + white barcode + cyan transponder LED
    for y in range(17, 21):
        hline(img, 8, 11, y, org[4] if y < 19 else org[3])
    px(img, 8, 17, org[5]); px(img, 9, 18, kur[1]); px(img, 10, 19, kur[1])
    hline(img, 13, 16, 17, wht[5])
    px(img, 13, 19, wht[4]); px(img, 15, 19, wht[4]); px(img, 17, 18, tea[5])

    # Right Bay: Double Cargo Door + Vertical Locking Bars (문 잠금대: x=31..45, y=13..27)
    vline(img, 31, 13, 27, stl[4])  # intermediate door frame post
    vline(img, 44, 13, 27, stl[2])
    vline(img, 45, 13, 27, stl[0])  # right outer post
    for y in range(13, 28):
        for x in range(32, 44):
            if x == 38:
                c = ink[0]  # rubber center door gasket seam
            elif y == 13:
                c = til[1]
            else:
                c = til[3] if x < 38 else til[2]
            px(img, x, y, c)
    # Recessed horizontal door panels
    for bx0, bx1 in [(33, 37), (39, 43)]:
        hline(img, bx0, bx1, 15, til[1])
        hline(img, bx0, bx1, 25, til[4])

    # Two Full-Height Vertical Silver Locking Bars (x=35 and x=41, y=13..27) + Orange Cam Handles!
    for lx in (35, 41):
        vline(img, lx, 13, 27, stl[6] if lx == 35 else stl[5])
        # Keeper brackets
        for ky in (14, 19, 26):
            px(img, lx - 1, ky, stl[2])
            px(img, lx, ky, wht[6])
        # Cam-lock lever handle at y=21..22
        px(img, lx + 1, 21, org[5])
        px(img, lx + 2, 21, org[4])
        px(img, lx + 1, 22, kur[1])
    # Electronic customs seal LED on door post
    px(img, 31, 18, grn[4])
    px(img, 31, 19, tea[5])

    # Heavy Bottom Chassis Sill, Lower Corner Castings & Forklift Tine Pockets (y=28..29)
    hline(img, 4, 43, 28, stl[2])
    hline(img, 4, 43, 29, stl[1])
    # Bottom corner twist-lock castings protruding to x=1 and x=46
    for cx0, right_s in [(1, False), (43, True)]:
        for dy in (28, 29):
            for dx in range(4):
                px(img, cx0 + dx, dy, stl[2] if right_s else stl[3])
        px(img, cx0 + 1, 28, stl[5] if not right_s else stl[4])
        px(img, cx0 + (3 if right_s else 0), 29, stl[0] if right_s else stl[1])
    # Two dark forklift pockets cut into base rail
    for fx0 in (10, 21):
        hline(img, fx0, fx0 + 4, 28, ink[0])
        hline(img, fx0, fx0 + 4, 29, kur[0])
        px(img, fx0 - 1, 28, stl[4])
        px(img, fx0 + 5, 28, stl[1])

    return img


# ---------------------------------------------------------------------------
# 7. sf-crew-chair (1x1 = 16x16)
# 승무원 의자(흰 셸 + 회청 쿠션)
# ---------------------------------------------------------------------------
def make_sf_crew_chair() -> Image.Image:
    img = new_canvas(1, 1)
    wht = P["white"]
    cwh = P["coolwhite"]
    til = P["tile"]
    stl = P["steel"]
    kur = P["kuro"]
    tea = P["teal"]

    # Grounded contact shadow under 5-star caster base
    hline(img, 4, 12, 14, kur[0])
    hline(img, 5, 12, 15, kur[0])
    px(img, 13, 14, kur[0])

    # 5-Star Swivel Base & Pedestal Column (y=11..14)
    # Rear caster legs (higher & darker for 3/4 depth)
    px(img, 4, 13, stl[2]); px(img, 5, 13, stl[3])
    px(img, 10, 13, stl[2]); px(img, 11, 13, stl[1])
    # Central pneumatic column
    vline(img, 7, 11, 13, stl[5])
    vline(img, 8, 11, 13, stl[2])
    # Front caster legs (lower & brighter for 3/4 depth)
    px(img, 3, 14, kur[1])   # left front wheel
    px(img, 4, 14, stl[5])
    px(img, 5, 13, stl[4]); px(img, 6, 13, stl[5])
    px(img, 9, 13, stl[3]); px(img, 10, 13, stl[3])
    px(img, 11, 14, stl[4])
    px(img, 12, 14, kur[1])  # right front wheel

    # Molded White Bucket Backrest Shell (y=1..7, x=3..12)
    # Top headrest rim (2px visible 3/4 top thickness!)
    hline(img, 5, 10, 1, wht[6])
    px(img, 5, 1, cwh[3]); px(img, 10, 1, cwh[2])
    hline(img, 4, 11, 2, wht[5])
    px(img, 4, 2, cwh[3]); px(img, 11, 2, cwh[1])

    # Backrest outer white wings + slate-blue lumbar cushion (회청 쿠션: y=3..6)
    for y in range(3, 7):
        px(img, 3, y, cwh[2])
        px(img, 4, y, wht[6] if y < 5 else wht[5])  # lit left shell wing
        for x in range(5, 11):
            if y == 3:
                c = til[4] if x < 9 else til[3]
            elif y == 6:
                c = til[1]  # deep lumbar shadow crease separating vertical backrest from horizontal seat!
            else:
                c = til[3] if x < 8 else til[2]
            px(img, x, y, c)
        px(img, 11, y, cwh[3] if y < 5 else cwh[2])  # shaded right shell wing
        px(img, 12, y, cwh[0])

    # Tiny cyan crew-ID pip on left shell shoulder
    px(img, 4, 4, tea[4])

    # Deep 3/4 Seat Cushion (y=7..10 = 4px visible top & front bolster!) + Wrap-around White Armrests
    for y in range(7, 10):
        # Left sculpted white armrest (x=2..4)
        px(img, 2, y, cwh[2] if y == 7 else cwh[1])
        px(img, 3, y, wht[6] if y == 7 else wht[4])
        # Slate-blue padded seat top plane (x=4..11) — noticeably brighter top plane than vertical backrest
        for x in range(4, 12):
            if y == 7:
                c = til[5] if x < 9 else til[4]
            elif y == 8:
                c = til[6] if x < 8 else til[5]
            else:
                c = til[5] if x < 9 else til[4]  # bright front cushion bolster
            px(img, x, y, c)
        # Right sculpted white armrest (x=12..13)
        px(img, 12, y, wht[4] if y == 7 else cwh[2])
        px(img, 13, y, stl[1])

    # y=10: Seat cushion front thickness + white under-seat cradle shell (y=10..11)
    px(img, 3, 10, cwh[2])
    hline(img, 4, 8, 10, til[3])
    hline(img, 9, 11, 10, til[2])
    px(img, 12, 10, cwh[1])

    # y=11: Molded white bottom shell pan cradling the cushion
    hline(img, 4, 8, 11, wht[4])
    hline(img, 9, 11, 11, cwh[2])
    px(img, 4, 11, cwh[1])
    px(img, 11, 11, stl[1])

    return img


# ---------------------------------------------------------------------------
# 8. sf-cryo-bank (3x2 = 48x32)
# 냉동 수면 포드 세 기 묶음(공용 윗판 윗면 + 둥근 뚜껑 셋 + 서리 유리문 + 제어 띠)
# ---------------------------------------------------------------------------
def make_sf_cryo_bank() -> Image.Image:
    img = new_canvas(3, 2)
    wht = P["white"]
    cwh = P["coolwhite"]
    stl = P["steel"]
    kur = P["kuro"]
    ink = P["ink"]
    gls = P["glass"]
    tea = P["teal"]
    grn = P["green"]
    org = P["orange"]
    til = P["tile"]

    pod_ranges = [(4, 14), (19, 29), (34, 44)]

    # Scalloped grounded contact shadow matching the 3 projecting pod plinths
    hline(img, 2, 46, 30, kur[0])
    for px0, px1 in pod_ranges:
        hline(img, px0, px1 + 1, 31, kur[0])

    # External cryo-coolant pipes flanking left (x=1..2) & right (x=45..46) along y=5..27
    for y in range(5, 28):
        rib = (y % 3 == 0)
        px(img, 1, y, stl[1])
        px(img, 2, y, tea[4] if y in (9, 20) else (stl[4] if rib else stl[3]))
        px(img, 45, y, tea[3] if y in (9, 20) else (stl[3] if rib else stl[2]))
        px(img, 46, y, stl[0])

    # Shared Overhead Life-Support Header & 3/4 Top Deck (y=1..8 = 7px deep horizontal top plane!)
    # Rear cylindrical coolant manifold duct (y=1..3, x=4..43)
    hline(img, 5, 42, 1, stl[2])
    hline(img, 4, 43, 2, stl[5])
    hline(img, 3, 44, 3, stl[3])
    for gx in (9, 24, 39):
        px(img, gx, 2, tea[5])
        px(img, gx + 1, 2, gls[6])

    # Shared white/platinum horizontal top deck (y=3..7, x=3..44)
    for y in range(3, 8):
        for x in range(3, 45):
            if x == 3:
                c = stl[2]
            elif x == 44:
                c = stl[1]
            else:
                c = wht[5] if (x + y) < 32 else cwh[4]
            px(img, x, y, c)

    # Top deck recessed exhaust vents between pods (x=15..17 and x=30..32, y=4..6)
    for vx0 in (15, 30):
        for y in (4, 6):
            hline(img, vx0, vx0 + 2, y, kur[1])
        hline(img, vx0, vx0 + 2, 5, stl[3])

    # Three Projecting Rounded Lid Crowns (둥근 뚜껑 셋: y=6..9 over each pod!)
    for idx, (px0, px1) in enumerate(pod_ranges):
        hline(img, px0 + 1, px1 - 1, 6, wht[6])
        hline(img, px0, px1, 7, wht[5] if idx < 2 else cwh[4])
        hline(img, px0, px1, 8, wht[6] if idx < 2 else wht[5])  # gleaming projecting dome lip
        hline(img, px0 + 1, px1 - 1, 9, cwh[3])                 # rounded lower lip
        px(img, px0, 8, cwh[3]); px(img, px1, 8, cwh[2])
        # Overhead status jewel on each rounded lid
        mid = (px0 + px1) // 2
        lamp_c = tea[5] if idx < 2 else org[5]
        px(img, mid, 7, lamp_c)
        px(img, mid + 1, 7, gls[6] if idx < 2 else org[4])

    # Recessed pilaster notches at y=8..9 between the 3 rounded lids
    for vx0 in (15, 30):
        hline(img, vx0, vx0 + 3, 8, stl[2])
        hline(img, vx0, vx0 + 3, 9, kur[0])

    # Continuous Biometry & Cryo Control Ribbon (제어 띠: y=10..12, x=3..44) with structural side cheeks
    for y in range(10, 13):
        for x in range(3, 45):
            if x == 3:
                px(img, x, y, cwh[3])
            elif x == 44:
                px(img, x, y, stl[1])
            elif x in (15, 18, 30, 33):
                px(img, x, y, stl[2])
            else:
                px(img, x, y, kur[0] if y == 10 else kur[1])
    # Per-pod vital readouts on control ribbon (Pods 0 & 1 nominal cyan/green; Pod 2 amber thaw standby)
    for idx, (px0, px1) in enumerate(pod_ranges):
        if idx < 2:
            px(img, px0 + 2, 11, grn[5])
            hline(img, px0 + 4, px0 + 7, 11, tea[5])
            px(img, px0 + 8, 11, gls[6])
        else:
            px(img, px0 + 2, 11, org[5])
            hline(img, px0 + 4, px0 + 7, 11, org[4])
            px(img, px0 + 8, 11, tea[4])
    # Inter-pod pressure Sight-Gauges on ribbon
    px(img, 16, 11, gls[5]); px(img, 31, 11, gls[5])

    # Main Front Bay (y=13..25): 3 Frosted Cryo-Glass Doors separated by recessed alloy pilasters
    for y in range(13, 26):
        px(img, 3, y, cwh[3]); px(img, 44, y, stl[1])
        # Recessed dark pilasters + vertical glowing cryo-fluid tubes at x=15..18 and x=30..33
        for gx0 in (15, 30):
            px(img, gx0, y, stl[1])
            px(img, gx0 + 1, y, gls[4] if (15 <= y <= 23) else stl[2])
            px(img, gx0 + 2, y, stl[3])
            px(img, gx0 + 3, y, kur[1])

    # Paint each of the 3 Pod Doors & Frosted Cryo-Glass Viewports
    for idx, (px0, px1) in enumerate(pod_ranges):
        for y in range(13, 26):
            for x in range(px0, px1 + 1):
                # White capsule door frame
                if x == px0:
                    px(img, x, y, wht[5])
                elif x == px0 + 1:
                    px(img, x, y, wht[4])
                elif x == px1 - 1:
                    px(img, x, y, cwh[2])
                elif x == px1:
                    px(img, x, y, cwh[1])
                elif y == 13:
                    px(img, x, y, cwh[2])
                elif y >= 24:
                    px(img, x, y, wht[4] if y == 24 else cwh[2])
                else:
                    # Frosted glass interior (x = px0+2 .. px1-2, y = 14..23)
                    gx = x - (px0 + 2)
                    gy = y - 14
                    # Chamfer corners of glass window
                    if (gx in (0, 6)) and (gy in (0, 9)):
                        px(img, x, y, cwh[3])
                        continue
                    # Base cryo chamber depth
                    c = gls[2] if gy < 5 else gls[3]
                    # Subtle occupant headrest/shoulder silhouette veiled behind frost
                    if 2 <= gx <= 4 and 2 <= gy <= 3:
                        c = til[3]
                    elif 1 <= gx <= 5 and 4 <= gy <= 7:
                        c = gls[1] if gx == 3 else gls[2]
                    # Crystalline frost rime at edges + diagonal specular glass sheen
                    if (gx + gy) in (3, 4, 11):
                        c = gls[6]
                    elif gx == 0 or gy == 9 or (gx + gy + idx) % 7 == 0:
                        c = gls[5]
                    elif (gx == 1 and gy == 1) or (gx == 5 and gy == 8):
                        c = wht[6]
                    px(img, x, y, c)
        # Door latch pad on right frame of each pod
        px(img, px1 - 1, 19, kur[1])
        px(img, px1 - 1, 20, tea[5] if idx < 2 else org[4])

    # Stepped Lower Plinths (y=26..29) — scalloped 3-pod base silhouette!
    for y in range(26, 30):
        for gx0 in (15, 30):
            hline(img, gx0, gx0 + 3, y, kur[0] if y >= 28 else kur[1])
    for idx, (px0, px1) in enumerate(pod_ranges):
        bx0 = max(2, px0 - 1)
        bx1 = min(45, px1 + 1)
        hline(img, bx0, bx1, 26, stl[5] if idx < 2 else stl[4])
        hline(img, bx0, bx1, 27, stl[3])
        hline(img, bx0, bx1, 28, stl[2])
        hline(img, px0, px1, 29, stl[1])
        # Base status lamp strip & floor intake vents
        lamp = tea[5] if idx < 2 else org[4]
        hline(img, px0 + 3, px1 - 3, 27, lamp)
        hline(img, px0 + 2, px1 - 2, 28, kur[0])

    return img


# ---------------------------------------------------------------------------
# 9. sf-cryo-pod (1x2 = 16x32)
# 냉동 수면 포드(넓은 윗판 윗면 6줄(환기·램프) + 서리 유리 앞문 + 받침 상태 램프)
# ---------------------------------------------------------------------------
def make_sf_cryo_pod() -> Image.Image:
    img = new_canvas(1, 2)
    wht = P["white"]
    cwh = P["coolwhite"]
    stl = P["steel"]
    kur = P["kuro"]
    gls = P["glass"]
    tea = P["teal"]
    grn = P["green"]
    org = P["orange"]
    til = P["tile"]

    # Grounded contact shadow (y=30..31)
    hline(img, 2, 14, 30, kur[0])
    hline(img, 3, 13, 31, kur[0])
    px(img, 14, 29, kur[0])

    # Wide 3/4 Top Plate — explicitly 7 visible top rows (y=1..7) + gleaming rounded front lip (y=8)!
    top_spans = {
        1: (4, 11),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
        7: (2, 13),
        8: (3, 12),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 1:
                c = stl[2]
            elif x == x0:
                c = stl[2] if y < 8 else cwh[3]
            elif x == x1:
                c = stl[1]
            elif y == 8:
                c = wht[6] if x < 10 else wht[4]  # gleaming rounded dome front lip
            else:
                c = wht[5] if (x + y) <= 13 else cwh[4]
            px(img, x, y, c)

    # Top plate ventilation slots (환기: x=4..8, y=3..6)
    hline(img, 4, 8, 3, kur[1])
    hline(img, 4, 8, 4, cwh[5])
    hline(img, 4, 8, 5, kur[1])
    hline(img, 4, 8, 6, cwh[4])
    # Top plate cryo status lamp jewel (램프: x=10..11, y=4..5)
    px(img, 10, 4, tea[5]); px(img, 11, 4, gls[6])
    px(img, 10, 5, tea[3]); px(img, 11, 5, tea[4])

    # y=9..10: Continuous outer capsule side pillars + recessed dark overhang & biometry collar
    px(img, 2, 9, cwh[3]); px(img, 3, 9, cwh[2]); px(img, 12, 9, cwh[1]); px(img, 13, 9, stl[1])
    hline(img, 4, 11, 9, kur[0])
    px(img, 2, 10, wht[4]); px(img, 3, 10, cwh[3]); px(img, 12, 10, cwh[2]); px(img, 13, 10, stl[1])
    hline(img, 4, 11, 10, kur[1])
    px(img, 4, 10, grn[5])
    hline(img, 6, 9, 10, tea[5])
    px(img, 11, 10, org[4])

    # External ribbed cryo-hoses along sides (x=1 and x=14, y=12..24) — distinct capsule waist!
    for y in range(12, 25):
        rib = (y % 2 == 0)
        px(img, 1, y, tea[4] if y == 17 else (stl[4] if rib else stl[2]))
        px(img, 14, y, tea[3] if y == 17 else (stl[3] if rib else stl[1]))

    # Sculpted White Capsule Door & Frosted Glass Viewport (서리 유리 앞문: y=11..24, x=2..13)
    for y in range(11, 25):
        px(img, 2, y, wht[5] if y < 23 else cwh[3])
        px(img, 3, y, wht[4])
        px(img, 12, y, cwh[2])
        px(img, 13, y, stl[1])
        for x in range(4, 12):
            if y == 11:
                px(img, x, y, cwh[2])
            elif y == 24:
                px(img, x, y, wht[5] if x < 9 else cwh[3])
            else:
                gx = x - 4
                gy = y - 12
                if (gx in (0, 7)) and (gy in (0, 11)):
                    px(img, x, y, cwh[3])
                    continue
                # Deep cryo glass + subtle veiled headrest + frost crystals
                c = gls[2] if gy < 6 else gls[3]
                if 2 <= gx <= 5 and 2 <= gy <= 3:
                    c = til[3]
                elif 2 <= gx <= 5 and 4 <= gy <= 8:
                    c = gls[1] if gx in (3, 4) else gls[2]
                # Frost rime & specular diagonal reflections
                if (gx + gy) in (3, 4, 13):
                    c = gls[6]
                elif gx == 0 or gy == 11 or (gx * 3 + gy) % 8 == 0:
                    c = gls[5]
                if (gx == 1 and gy == 1) or (gx == 6 and gy == 10) or (gx == 0 and gy == 2):
                    c = wht[6]
                px(img, x, y, c)

    # Door keypad & release handle on right frame (x=12, y=16..18)
    px(img, 12, 16, kur[1])
    px(img, 12, 17, org[4])
    px(img, 12, 18, tea[5])

    # Flared Heavy Shock-Mount Pedestal & Base Status Lamp (받침 상태 램프: y=25..29)
    hline(img, 2, 13, 25, stl[5])
    hline(img, 1, 14, 26, stl[4])
    px(img, 1, 26, stl[2]); px(img, 14, 26, stl[1])
    for y in (27, 28):
        hline(img, 1, 14, y, stl[2])
        px(img, 1, y, stl[3]); px(img, 14, y, stl[0])
    hline(img, 2, 13, 29, stl[1])
    # Glowing base status lamp bar (y=27, x=5..10) + intake vent (y=28)
    hline(img, 4, 11, 27, kur[1])
    px(img, 5, 27, grn[5])
    hline(img, 6, 10, 27, tea[5])
    hline(img, 4, 11, 28, kur[0])

    return img


# ---------------------------------------------------------------------------
# 10. sf-dish (2x3 = 32x48)
# 안테나 접시(판 받침 + 굵은 기둥 + 기울어진 흰 접시 + 수신기)
# ---------------------------------------------------------------------------
def make_sf_dish() -> Image.Image:
    img = new_canvas(2, 3)
    wht = P["white"]
    cwh = P["coolwhite"]
    stl = P["steel"]
    pav = P["pavement"]
    kur = P["kuro"]
    org = P["orange"]
    tea = P["teal"]
    gls = P["glass"]
    grn = P["green"]

    # 1. Grounded octagonal contact shadow at base (y=44..47)
    for y, (sx0, sx1) in [(44, (5, 28)), (45, (5, 28)), (46, (6, 27)), (47, (8, 25))]:
        hline(img, sx0, sx1, y, kur[0])

    # 2. Octagonal 3/4 Base Plate (판 받침: y=35..45, x=4..27)
    # 7px deep horizontal top deck (y=35..41) + 1px bright bevel (y=42) + 3px thick slab front (y=43..45)
    for y in range(35, 43):
        chamfer = 2 if y in (35, 42) else (1 if y in (36, 41) else 0)
        x0, x1 = 4 + chamfer, 27 - chamfer
        for x in range(x0, x1 + 1):
            if y == 35:
                c = stl[1]
            elif x == x0:
                c = stl[2]
            elif x == x1:
                c = stl[0]
            elif y == 42:
                c = stl[6] if x < 18 else stl[4]  # crisp 1px front bevel
            else:
                c = pav[5] if (x + y) < 55 else pav[4]
            px(img, x, y, c)

    # Corner anchor bolts & orange safety corner markings on base plate top
    for bx, by in [(6, 37), (25, 37), (6, 40), (25, 40)]:
        px(img, bx, by, stl[6])
        px(img, bx + (1 if bx < 16 else -1), by, org[4])

    # Front vertical thickness of base slab (y=43..45) + central telemetry junction box
    for y in range(43, 46):
        chamfer = 1 if y == 45 else 0
        x0, x1 = 4 + chamfer, 27 - chamfer
        for x in range(x0, x1 + 1):
            if x == x0:
                c = stl[1]
            elif x == x1 or y == 45:
                c = stl[0]
            else:
                c = stl[3] if x < 16 else stl[2]
            px(img, x, y, c)
    # Front junction box on slab apron (x=12..19, y=42..45)
    for y in range(42, 45):
        hline(img, 12, 19, y, kur[1])
    hline(img, 12, 19, 42, stl[4])
    px(img, 14, 43, grn[4]); px(img, 16, 43, tea[5]); px(img, 17, 43, org[4])

    # 3. Thick Cylindrical Pedestal Mast & Elevation Yoke (굵은 기둥: y=24..39)
    # Mast base collar ring seated on 3/4 deck (x=10..21, y=37..40)
    hline(img, 11, 20, 40, stl[1])
    hline(img, 10, 21, 39, stl[3])
    hline(img, 10, 21, 38, stl[4])
    px(img, 12, 39, stl[5]); px(img, 13, 39, stl[6])

    # Main 8px-wide cylindrical column (x=12..19, y=27..38)
    mast_shade = {
        12: stl[1],
        13: stl[4],
        14: stl[6],
        15: stl[5],
        16: stl[4],
        17: stl[3],
        18: stl[2],
        19: stl[0],
    }
    for y in range(27, 39):
        for x, mc in mast_shade.items():
            px(img, x, y, mc)
    # Bolted maintenance flange ring at y=33..34
    hline(img, 11, 20, 33, stl[5])
    hline(img, 11, 20, 34, stl[1])
    px(img, 11, 33, stl[2]); px(img, 20, 33, stl[0])
    # Armored power conduit & hydraulic elevation jack on left side of column (x=9..11, y=22..37)
    vline(img, 11, 28, 37, kur[1])
    px(img, 11, 31, org[4]); px(img, 11, 36, org[4])
    # Hydraulic actuator piston supporting tilted dish back
    line(img, 10, 29, 8, 22, org[3])
    line(img, 11, 29, 9, 22, org[4])
    line(img, 8, 21, 8, 18, stl[6])  # gleaming chrome piston rod
    # Heavy U-yoke azimuth mount at y=25..28 (x=10..21)
    hline(img, 10, 21, 27, stl[4])
    hline(img, 11, 20, 28, stl[2])
    vline(img, 20, 24, 27, stl[3])
    vline(img, 21, 24, 27, stl[1])

    # 4. Large Tilted White Parabolic Reflector Dish (기울어진 흰 접시: y=2..26, x=3..27)
    # Dish center (14.2, 14.5), aimed toward upper-right sky!
    # u = along skyward-right dish normal (+0.707, -0.707), v = along rim major axis (+0.707, +0.707)
    cx, cy = 14.2, 14.5
    a_semi = 8.4   # projected minor radius along tilt direction
    b_semi = 12.2  # full major radius of circular dish

    for y in range(2, 28):
        for x in range(2, 28):
            dx = x - cx
            dy = y - cy
            u = (dx - dy) * 0.7071
            v = (dx + dy) * 0.7071

            # Rear structural steel shell & backing ribs shifted down-left (-u)
            ub = u + 2.1
            vb = v - 0.3
            r_front = (u / a_semi) ** 2 + (v / b_semi) ** 2
            r_back = (ub / (a_semi * 0.92)) ** 2 + (vb / (b_semi * 0.92)) ** 2

            if r_front <= 1.0:
                if r_front > 0.85:
                    # Crisp outer dish rim bevel
                    if u < -1.0:
                        c = stl[2] if dy > 0 else cwh[4]
                    else:
                        c = wht[6] if dy < 3 else cwh[3]
                else:
                    # Concave white reflector interior:
                    # Upper-left inner bowl curves away from upper-left sun -> coolwhite shade;
                    # Lower-right inner bowl curves toward upper-left sun -> gleaming white!
                    shade_val = u * 0.65 + dy * 0.22
                    if shade_val < -3.0:
                        c = cwh[1]
                    elif shade_val < -1.0:
                        c = cwh[2]
                    elif shade_val < 1.2:
                        c = cwh[4]
                    elif shade_val < 3.6:
                        c = wht[5]
                    else:
                        c = wht[6]

                    # Subtle radial panel seams & concentric ring seam on reflector
                    angle = math.atan2(v / b_semi, u / a_semi)
                    if 0.38 < r_front < 0.45:
                        c = cwh[2] if shade_val < 1.0 else cwh[4]
                    else:
                        for target_ang in (-2.35, -0.78, 0.78, 2.35):
                            if abs(angle - target_ang) < 0.07 and r_front > 0.12:
                                c = cwh[2] if shade_val < 1.5 else cwh[3]
                px(img, x, y, c)
            elif r_back <= 1.0 and u < -1.5:
                # Visible 3D rear steel backing hull & rib band behind tilted dish!
                if r_back > 0.78:
                    px(img, x, y, stl[1])
                else:
                    rib = (int(round(vb)) % 4 == 0)
                    px(img, x, y, stl[4] if rib else stl[2])

    # Central waveguide hub inside dish vertex (around x=14..15, y=14..15)
    for hy in range(13, 17):
        for hx in range(13, 17):
            if abs(hx - 14.5) + abs(hy - 14.5) < 2.3:
                px(img, hx, hy, stl[2] if hy == 16 else stl[4])
    px(img, 14, 14, stl[5])

    # 5. Tripod Feed-Horn Struts & Receiver Pod (수신기: focal point at upper-right x=22..26, y=4..8)
    line(img, 10, 5, 22, 6, stl[4])    # top-left rim strut to receiver
    line(img, 22, 20, 24, 8, stl[3])   # bottom-right rim strut to receiver
    line(img, 15, 14, 22, 7, stl[5])   # central waveguide feed boom

    # Detailed focal LNB receiver pod at (22..26, 4..8)
    for ry in range(5, 9):
        for rx in range(22, 26):
            px(img, rx, ry, stl[3])
    px(img, 23, 5, stl[6]); px(img, 24, 5, wht[6])
    px(img, 22, 6, org[5]); px(img, 22, 7, org[4])  # orange high-gain collar facing dish
    px(img, 21, 7, tea[5]); px(img, 21, 8, gls[6])  # glowing cyan focal sensor
    px(img, 25, 4, tea[5])                          # upper telemetry beacon pip
    px(img, 25, 8, stl[1])

    return img


GENERATORS = {
    "sf-cargo-crate": (1, 1, make_sf_cargo_crate),
    "sf-centrifuge": (1, 1, make_sf_centrifuge),
    "sf-comms-relay": (2, 2, make_sf_comms_relay),
    "sf-console-big": (3, 1, make_sf_console_big),
    "sf-console-desk": (2, 1, make_sf_console_desk),
    "sf-container": (3, 2, make_sf_container),
    "sf-crew-chair": (1, 1, make_sf_crew_chair),
    "sf-cryo-bank": (3, 2, make_sf_cryo_bank),
    "sf-cryo-pod": (1, 2, make_sf_cryo_pod),
    "sf-dish": (2, 3, make_sf_dish),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for item_id, (wt, ht, fn) in GENERATORS.items():
        img = fn()
        assert img.size == (wt * 16, ht * 16), f"{item_id}: size mismatch {img.size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
