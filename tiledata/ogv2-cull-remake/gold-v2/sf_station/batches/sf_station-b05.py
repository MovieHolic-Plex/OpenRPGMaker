#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for sf_station-b05 (10 items).

Every sci-fi space station sprite is individually hand-authored with unique
non-boxy silhouettes, clear 3/4 top-down orthographic geometry, directional
upper-left lighting, grounded contact shadows, and 100% locked hunter-gate.json
palette colors (pv=0, av=0, pure_black=0). Zero shared box templates.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "sf_station-b05_out"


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


def fill(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c: tuple[int, int, int, int],
) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. sf-pipe-cluster (16x32)
# 배관 다발(굵은 구리관 셋, 위에서 보이는 관 끝 원 + 위 고정 판 윗면 + 흰 밸브 바퀴 + 받침 상자)
# ---------------------------------------------------------------------------
def build_sf_pipe_cluster(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    org, cha, teal, red = R["orange"], R["cha"], R["teal"], R["red"]

    # Grounded contact shadow tight to base feet
    hline(img, 2, 14, 30, ink[0])
    hline(img, 3, 15, 31, ink[0])
    px(img, 15, 30, ink[0])

    pipe_specs = [
        (1, 2),   # left copper pipe: x=1..4, top mouth y=2..5
        (6, 1),   # center copper pipe: x=6..9, top mouth y=1..4
        (11, 2),  # right copper pipe: x=11..14, top mouth y=2..5
    ]

    # --- Three Thick Vertical Copper Pipes Lower Shaft (y=9..23) ---
    for x0, _ in pipe_specs:
        for y in range(9, 24):
            if y in (9, 10):
                # Overhang shadow cast by upper mounting plate onto copper pipes
                px(img, x0, y, cha[0])
                px(img, x0 + 1, y, org[2] if y == 9 else org[3])
                px(img, x0 + 2, y, cha[2] if y == 9 else org[2])
                px(img, x0 + 3, y, cha[0])
            else:
                px(img, x0, y, org[2] if x0 < 11 else cha[2])
                px(img, x0 + 1, y, org[5] if x0 <= 6 else org[4])
                px(img, x0 + 2, y, org[3])
                px(img, x0 + 3, y, cha[1])

    # Dark 1px separation gaps between the 3 copper pipes
    vline(img, 5, 10, 21, ink[0])
    vline(img, 10, 10, 21, ink[0])

    # --- Clearly Visible Upper 3/4 Steel Mounting Plate Top Plane (x=1..14, y=5..9) ---
    # Clamps horizontally around all 3 pipes so its silver 3/4 top surface & front lip read clearly!
    hline(img, 2, 13, 4, steel[2])
    for y in range(5, 8):
        px(img, 1, y, steel[2] if y == 5 else steel[1])
        hline(img, 2, 8, y, wh[5] if y == 5 else cw[4])
        hline(img, 9, 13, y, cw[3] if y == 5 else steel[4])
        px(img, 14, y, steel[0])
    # Continuous crisp 1px bright front bevel edge of upper mounting plate (y=8) + shadow (y=9)
    px(img, 1, 8, steel[3])
    hline(img, 2, 11, 8, wh[6])
    hline(img, 12, 13, 8, cw[4])
    px(img, 14, 8, steel[0])
    hline(img, 1, 14, 9, kuro[0])

    # --- Three Copper Pipe Necks & Circular 3/4 Pipe Top Mouths Rising Through Plate (y=1..7) ---
    for x0, top_y in pipe_specs:
        # Short copper neck sitting inside dark grommet socket on the upper plate (y=top_y+3..6)
        hline(img, x0, x0 + 3, 6, kuro[1])  # dark plate socket ring at y=6
        for ny in range(top_y + 3, 6):
            px(img, x0, ny, org[2])
            px(img, x0 + 1, ny, org[5])
            px(img, x0 + 2, ny, org[3])
            px(img, x0 + 3, ny, cha[1])
        # Circular 3/4 Pipe Top Mouth (4x4 rounded copper rim + dark hollow bore)
        hline(img, x0 + 1, x0 + 2, top_y, org[4])
        px(img, x0, top_y + 1, org[3])
        px(img, x0 + 1, top_y + 1, ink[0])
        px(img, x0 + 2, top_y + 1, cha[0])
        px(img, x0 + 3, top_y + 1, cha[2])
        px(img, x0, top_y + 2, org[4])
        px(img, x0 + 1, top_y + 2, cha[0])
        px(img, x0 + 2, top_y + 2, ink[0])
        px(img, x0 + 3, top_y + 2, cha[2])
        hline(img, x0 + 1, x0 + 2, top_y + 3, cha[7])  # bright front rim lip of circular mouth
        px(img, x0, top_y + 3, org[3])
        px(img, x0 + 3, top_y + 3, cha[1])

    # Mid-shaft horizontal steel brace (y=16..17)
    hline(img, 1, 14, 16, steel[4])
    hline(img, 1, 14, 17, steel[1])

    # --- Crisp Round White Handwheel Valve (center=(7,15), 7x7 wheel x=4..10, y=12..18) ---
    hline(img, 6, 10, 19, cha[0])
    vline(img, 11, 14, 18, ink[0])
    hline(img, 6, 8, 12, wh[6])
    px(img, 5, 13, wh[6])
    px(img, 9, 13, cw[4])
    vline(img, 4, 14, 16, wh[6])
    vline(img, 10, 14, 16, cw[3])
    px(img, 5, 17, wh[5])
    px(img, 9, 17, cw[2])
    hline(img, 6, 8, 18, cw[4])
    # Hollow spoke gaps + cross spokes
    for sx, sy in [(6, 13), (8, 13), (5, 14), (6, 14), (8, 14), (9, 14), (5, 16), (6, 16), (8, 16), (9, 16), (6, 17), (8, 17)]:
        px(img, sx, sy, kuro[0])
    vline(img, 7, 13, 17, wh[5])
    hline(img, 5, 9, 15, wh[5])
    px(img, 9, 15, cw[3])
    px(img, 7, 17, cw[3])
    px(img, 7, 15, red[4])  # red valve hub nut

    # --- Lower 3/4 Base Junction Box (x=1..14, y=22..30) ---
    hline(img, 1, 14, 22, steel[3])
    for y in (23, 24):
        px(img, 1, y, steel[1])
        hline(img, 2, 9, y, cw[4])
        hline(img, 10, 13, y, steel[4])
        px(img, 14, y, steel[0])
    # 3 copper pipe flange collars seated into the back of the base top plane (y=22..23)
    for x0, _ in pipe_specs:
        hline(img, x0 + 1, x0 + 2, 22, org[4])
        hline(img, x0, x0 + 3, 23, kuro[1])
    # Crisp 1px bright front bevel (y=25) + 1px overhang shadow (y=26)
    px(img, 1, 25, steel[2])
    hline(img, 2, 10, 25, wh[5])
    hline(img, 11, 13, 25, cw[4])
    px(img, 14, 25, steel[0])
    hline(img, 1, 14, 26, kuro[0])
    # Front base housing with cyan pressure gauge & vents (y=27..30)
    for y in range(27, 30):
        px(img, 1, y, steel[0])
        hline(img, 2, 13, y, steel[3] if y == 27 else steel[2])
        px(img, 14, y, steel[0])
    px(img, 3, 27, teal[5])
    px(img, 4, 27, teal[4])
    px(img, 3, 28, kuro[1])
    px(img, 4, 28, kuro[1])
    for vx in (7, 9, 11):
        vline(img, vx, 27, 28, kuro[0])
    hline(img, 1, 4, 30, kuro[1])
    hline(img, 11, 14, 30, kuro[1])
    px(img, 2, 30, steel[4])
    px(img, 12, 30, steel[3])

    return img


# ---------------------------------------------------------------------------
# 2. sf-planter-box (32x16)
# 재배 상자(금속 테 + 흙 윗면 + 초록 잎 덩이)
# ---------------------------------------------------------------------------
def build_sf_planter_box(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    soil, earth, fol, grn = R["soil"], R["earth"], R["foliage"], R["green"]
    teal, red, org = R["teal"], R["red"], R["orange"]

    # Grounded contact shadow
    hline(img, 2, 30, 14, ink[0])
    hline(img, 3, 29, 15, ink[0])
    px(img, 30, 13, ink[0])

    # --- Chamfered Metallic Trough Top Rim & Rich Moist Soil Top Plane (x=1..29, y=3..8) ---
    hline(img, 3, 27, 3, steel[1])
    px(img, 2, 4, steel[1])
    hline(img, 3, 27, 4, cw[4])
    px(img, 28, 4, steel[1])
    for y in range(5, 8):
        px(img, 1, y, steel[0])
        px(img, 2, y, cw[5] if y < 7 else cw[4])
        px(img, 3, y, steel[2])
        for sx in range(4, 27):
            c = soil[2] if (sx * 3 + y) % 4 == 0 else (soil[1] if y == 5 else earth[1])
            px(img, sx, y, c)
        px(img, 27, y, steel[3])
        px(img, 28, y, steel[4])
        px(img, 29, y, steel[0])

    # Distinct warm soil clods around & in front of foliage so "흙 윗면" reads clearly
    for sx, sy, sc in [
        (4, 6, earth[2]), (5, 7, earth[3]), (6, 7, soil[3]),
        (12, 7, earth[3]), (13, 7, soil[2]), (14, 6, earth[2]),
        (20, 7, earth[2]), (24, 7, earth[3]), (25, 6, earth[2]), (26, 7, soil[2]),
    ]:
        px(img, sx, sy, sc)

    # Front Metallic Rim Lip (y=8) + Overhang Shadow (y=9)
    px(img, 1, 8, steel[1])
    hline(img, 2, 20, 8, wh[5])
    hline(img, 21, 28, 8, cw[4])
    px(img, 29, 8, steel[0])
    px(img, 2, 6, teal[5])
    px(img, 28, 6, teal[4])
    hline(img, 1, 29, 9, kuro[0])

    # --- Sculpted Front Metallic Hull Face (x=1..29, y=10..13) ---
    for y in range(10, 14):
        px(img, 1, y, steel[0])
        hline(img, 2, 28, y, steel[3] if y < 12 else steel[2])
        px(img, 29, y, steel[0])
    vline(img, 2, 10, 13, cw[3])
    vline(img, 9, 10, 12, steel[1])
    vline(img, 21, 10, 12, steel[1])
    vline(img, 28, 10, 13, steel[1])
    fill(img, 11, 10, 19, 12, kuro[1])
    hline(img, 12, 16, 11, teal[5])
    hline(img, 17, 18, 11, teal[3])
    for vx in (5, 7, 23, 25):
        px(img, vx, 11, kuro[1])
    hline(img, 2, 7, 14, kuro[1])
    hline(img, 23, 28, 14, kuro[1])
    px(img, 3, 14, steel[3])
    px(img, 24, 14, steel[2])

    # --- Asymmetric Organic Hydroponic Foliage Clusters (Varied Shapes, Non-Repetitive!) ---
    # 1) Left Broad-Leaf Trailing Shrub (x=5..12, y=1..8 — one small leaf frond drapes onto front rim!)
    hline(img, 7, 9, 1, grn[5])
    hline(img, 6, 10, 2, fol[5])
    px(img, 7, 2, fol[6])
    px(img, 10, 2, fol[3])
    hline(img, 5, 11, 3, fol[4])
    px(img, 6, 3, grn[5])
    px(img, 8, 2, red[4])   # tiny berry accent
    px(img, 11, 3, fol[2])
    hline(img, 6, 11, 4, fol[3])
    px(img, 7, 4, fol[5])
    px(img, 9, 4, fol[1])
    px(img, 10, 4, fol[4])
    hline(img, 7, 11, 5, fol[2])
    px(img, 8, 5, grn[4])
    px(img, 11, 5, soil[0])
    # Trailing vine leaf tip resting over front rim at x=8..9, y=6..8
    px(img, 8, 6, grn[4])
    px(img, 9, 6, fol[3])
    px(img, 8, 7, grn[5])
    px(img, 9, 7, fol[2])
    px(img, 8, 8, fol[4])

    # 2) Right-Center Tall Split-Frond Hero Plant (x=14..23, y=0..6 — multi-lobed botanical crown)
    px(img, 16, 0, grn[5])
    px(img, 19, 0, fol[6])
    hline(img, 15, 20, 1, fol[5])
    px(img, 16, 1, fol[6])
    px(img, 18, 1, fol[2])  # natural notch between fronds
    px(img, 19, 1, grn[5])
    hline(img, 14, 22, 2, fol[4])
    px(img, 15, 2, grn[5])
    px(img, 17, 2, fol[5])
    px(img, 20, 2, fol[6])
    px(img, 22, 2, fol[2])
    hline(img, 14, 23, 3, fol[3])
    px(img, 15, 3, fol[5])
    px(img, 18, 3, fol[1])
    px(img, 20, 3, grn[4])
    px(img, 21, 3, org[5])  # tiny amber flower bud
    px(img, 23, 3, fol[1])
    hline(img, 15, 22, 4, fol[2])
    px(img, 16, 4, fol[4])
    px(img, 19, 4, fol[4])
    px(img, 22, 4, fol[0])
    hline(img, 16, 21, 5, fol[1])
    px(img, 17, 5, fol[3])
    px(img, 18, 6, soil[0])
    px(img, 21, 6, soil[0])

    # 3) Right Small Low Hydroponic Sprout (x=23..26, y=3..6 — balances bed while keeping soil visible)
    px(img, 24, 3, grn[5])
    hline(img, 23, 25, 4, fol[5])
    px(img, 24, 4, fol[6])
    hline(img, 24, 25, 5, fol[3])
    px(img, 25, 6, soil[0])

    return img


# ---------------------------------------------------------------------------
# 3. sf-pod-car (48x32)
# 호버 포드(사다리꼴 지붕 윗면 + 유리 돔 캐노피 + 지붕 짐 받침대 + 짧은 옆판 + 밑 추진 빛 + 그림자)
# 세워 둔 호버 차. 왼쪽이 앞.
# ---------------------------------------------------------------------------
def build_sf_pod_car(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, blu, navy = R["glass"], R["teal"], R["blue"], R["navy"]
    org, red, asph = R["orange"], R["red"], R["asphalt"]

    # --- Grounded Elliptical Hover Drop Shadow on Deck + Reflected Thruster Glow (y=26..29) ---
    hline(img, 8, 42, 26, asph[0])
    hline(img, 5, 44, 27, ink[0])
    hline(img, 6, 43, 28, ink[0])
    hline(img, 11, 39, 29, asph[0])
    # Reflected cyan repulsor light pools directly on deck
    hline(img, 10, 18, 27, teal[1])
    hline(img, 12, 16, 27, teal[2])
    hline(img, 30, 38, 27, teal[1])
    hline(img, 32, 36, 27, teal[2])

    # --- Directly Connected Underneath Repulsor Thruster Emitters & Glow Plumes (y=21..24) ---
    # Attached flush to the pod's lower nacelles at y=21..22 with zero detached dark air gap!
    for tx0, tx1 in [(10, 18), (30, 38)]:
        hline(img, tx0, tx1, 21, kuro[1])
        hline(img, tx0 + 1, tx1 - 1, 22, glass[6])
        hline(img, tx0 + 2, tx1 - 2, 22, wh[6])
        hline(img, tx0 + 1, tx1 - 1, 23, teal[4])
        hline(img, tx0 + 3, tx1 - 3, 23, glass[6])
        hline(img, tx0 + 2, tx1 - 2, 24, teal[2])

    # --- Sleek Streamlined Hover Pod Upper Body & Trapezoidal 3/4 Roof Top (x=21..42, y=6..14) ---
    # Explicit trapezoidal roof top plane ("사다리꼴 지붕 윗면"): back edge x=24..38, front shoulder x=21..41
    hline(img, 24, 38, 6, steel[2])
    for dy, y in enumerate(range(7, 14)):
        lx = 24 - ((dy + 1) // 2)
        rx = 38 + ((dy + 1) // 2)
        hline(img, lx, rx, y, wh[5] if y < 11 else cw[4])
        px(img, rx, y, cw[2])
    hline(img, 20, 41, 14, wh[6])  # crisp 1px roof front shoulder bevel

    # --- Low-Profile Integrated Roof Cargo Rack + Compact Strapped Pod Case (x=25..38, y=4..11) ---
    hline(img, 26, 37, 5, steel[2])
    hline(img, 25, 38, 11, cw[5])
    vline(img, 25, 6, 11, steel[3])
    vline(img, 38, 6, 11, steel[1])
    # Sleek orange expedition cargo case nestled low inside rack (x=27..36, y=4..10)
    hline(img, 28, 35, 4, org[3])
    fill(img, 27, 5, 36, 7, org[4])
    hline(img, 28, 34, 5, org[5])
    hline(img, 27, 36, 8, org[5])
    hline(img, 27, 36, 9, org[3])
    hline(img, 27, 36, 10, kuro[1])
    vline(img, 31, 4, 9, kuro[1])  # cargo tie-down strap
    px(img, 31, 5, cw[5])

    # --- Sweeping Bubble Glass Dome Canopy Flowing into Streamlined Pod Nose (x=3..23, y=7..17) ---
    hline(img, 14, 23, 7, glass[2])
    hline(img, 11, 23, 8, glass[3])
    for y in range(9, 16):
        lx = max(7, 12 - (y - 8))
        rx = 22 if y < 13 else 20
        hline(img, lx, rx, y, glass[2] if y < 13 else glass[1])
        px(img, lx, y, glass[4])
    # Interior cockpit seat headrest + glowing cyan instrument arc
    fill(img, 17, 10, 19, 13, org[3])
    px(img, 17, 10, org[5])
    hline(img, 10, 13, 13, teal[5])
    px(img, 11, 14, teal[4])
    # Sweeping curved bubble-dome specular highlight
    hline(img, 13, 19, 8, glass[6])
    hline(img, 14, 17, 8, wh[6])
    px(img, 11, 9, wh[6])
    px(img, 12, 9, glass[6])
    px(img, 9, 10, glass[6])
    px(img, 8, 11, glass[5])

    # Streamlined Rounded Futuristic Pod Nose on LEFT (x=3..10, y=13..20)
    hline(img, 5, 8, 13, wh[5])
    hline(img, 4, 8, 14, wh[6])
    for y in range(15, 20):
        lx = 3 if 15 <= y <= 18 else 4
        hline(img, lx, 9, y, cw[4] if y < 18 else steel[3])
    # Wrap-around futuristic cyan/white LED nose light-bar
    px(img, 3, 16, wh[6])
    px(img, 4, 16, glass[6])
    px(img, 5, 16, teal[5])
    px(img, 3, 17, org[5])

    # --- Short Sculpted Side Fuselage & Integrated Repulsor Skirts (x=4..45, y=15..21) ---
    hline(img, 19, 44, 15, cw[5])
    hline(img, 8, 44, 16, navy[3])   # cobalt-navy fuselage accent band
    hline(img, 5, 44, 17, blu[4])
    hline(img, 4, 44, 18, cw[4])
    hline(img, 5, 43, 19, steel[3])
    hline(img, 7, 42, 20, steel[2])

    # Protruding sculpted front & rear repulsor skirt pods (x=9..19 & x=29..39, y=18..21)
    for nx0, nx1 in [(9, 19), (29, 39)]:
        hline(img, nx0 + 1, nx1 - 1, 18, wh[5])
        fill(img, nx0, 19, nx1, 20, steel[3])
        px(img, nx0, 19, steel[1])
        px(img, nx1, 19, steel[0])
        hline(img, nx0 + 2, nx1 - 2, 20, kuro[0])
        hline(img, nx0 + 3, nx1 - 3, 20, teal[5])
        hline(img, nx0 + 1, nx1 - 1, 21, kuro[1])

    # Canopy door seam & rear tail thruster fin with ruby light bar (x=41..45, y=12..19)
    vline(img, 20, 15, 20, steel[1])
    fill(img, 41, 12, 44, 14, steel[3])
    hline(img, 41, 43, 12, cw[5])
    vline(img, 45, 14, 19, kuro[0])
    vline(img, 44, 15, 18, red[4])
    px(img, 44, 16, red[5])

    return img


# ---------------------------------------------------------------------------
# Helper for Exact Jewel-Crisp 16x16 Circular Bulkhead Porthole Bezel
# ---------------------------------------------------------------------------
def _draw_porthole_ring(
    img: Image.Image,
    R: dict[str, list[tuple[int, int, int, int]]],
) -> list[tuple[int, int]]:
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    # Exact symmetric pixel spans for a 14px circular bulkhead frame (y=1..14)
    outer_spans = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (1, 14),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (1, 14),
        10: (1, 14),
        11: (2, 13),
        12: (2, 13),
        13: (3, 12),
        14: (5, 10),
    }
    inner_spans = {
        4: (6, 9),
        5: (5, 10),
        6: (4, 11),
        7: (4, 11),
        8: (4, 11),
        9: (4, 11),
        10: (5, 10),
        11: (6, 9),
    }

    # Lower-right wall drop shadow
    hline(img, 6, 11, 15, ink[0])
    px(img, 12, 14, ink[0])
    px(img, 13, 13, ink[0])
    vline(img, 15, 6, 10, ink[0])

    for y, (x0, x1) in outer_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y in (1, 14)
                or (y in (2, 13) and (x <= x0 + 1 or x >= x1 - 1))
            )
            if is_edge:
                c = steel[2] if (x + y < 14) else (steel[1] if x + y < 20 else kuro[0])
            else:
                c = cw[5] if (x + y < 13) else (steel[4] if (x + y < 18) else steel[2])
            px(img, x, y, c)

    # Top inner 3/4 recessed window casing rim at y=3 (x=6..9) and y=4 corners
    hline(img, 6, 9, 3, steel[1])
    px(img, 5, 4, steel[1])
    px(img, 10, 4, steel[1])
    # Lower inner window sill catch-light
    hline(img, 6, 9, 12, cw[5])

    # Carve deep-space viewport pixels and return interior coordinates
    interior: list[tuple[int, int]] = []
    for y, (ix0, ix1) in inner_spans.items():
        for x in range(ix0, ix1 + 1):
            px(img, x, y, ink[0])
            interior.append((x, y))

    # 4 crisp corner bolts on the metal bezel
    px(img, 4, 3, wh[6])
    px(img, 11, 3, cw[4])
    px(img, 4, 12, steel[3])
    px(img, 11, 12, kuro[1])

    return interior


# ---------------------------------------------------------------------------
# 4. sf-porthole-planet (16x16)
# 벽 현창(둥근 금속 테 + 푸른 행성 가장자리)
# ---------------------------------------------------------------------------
def build_sf_porthole_planet(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    wh, blu, navy, teal, glass = R["white"], R["blue"], R["navy"], R["teal"], R["glass"]

    interior = set(_draw_porthole_ring(img, R))

    # Subtle deep-space backdrop star & upper-left curved glass reflection
    px(img, 6, 5, wh[5])     # distant pinpoint star in upper-left dark space
    px(img, 5, 6, glass[4])  # subtle glass specular dot

    # Hand-sculpted CONVEX curved Blue Planet Limb bulging gently toward upper-left
    planet_pixels = [
        (9, 5, blu[5]),   (10, 5, glass[6]),
        (7, 6, blu[5]),   (8, 6, glass[6]), (9, 6, teal[4]),  (10, 6, blu[4]),  (11, 6, blu[4]),
        (7, 7, glass[6]), (8, 7, teal[4]),  (9, 7, teal[4]),  (10, 7, blu[3]),  (11, 7, blu[3]),
        (6, 8, glass[6]), (7, 8, blu[5]),   (8, 8, blu[4]),   (9, 8, teal[3]),  (10, 8, blu[3]),  (11, 8, blu[2]),
        (6, 9, blu[5]),   (7, 9, teal[4]),  (8, 9, blu[3]),   (9, 9, blu[3]),   (10, 9, blu[2]),  (11, 9, navy[2]),
        (6, 10, teal[4]), (7, 10, blu[4]),  (8, 10, blu[3]),  (9, 10, blu[2]),  (10, 10, navy[2]),
        (6, 11, blu[4]),  (7, 11, blu[3]),  (8, 11, blu[2]),  (9, 11, navy[2]),
    ]
    for x, y, c in planet_pixels:
        if (x, y) in interior:
            px(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# 5. sf-porthole-star (16x16)
# 벽 현창(둥근 금속 테 + 별이 보이는 우주)
# ---------------------------------------------------------------------------
def build_sf_porthole_star(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    steel, cw, wh = R["steel"], R["coolwhite"], R["white"]
    blu, navy, glass, org = R["blue"], R["navy"], R["glass"], R["orange"]

    interior = set(_draw_porthole_ring(img, R))
    # Distinct side locking dog-clamps on left & right bezel
    vline(img, 1, 7, 8, cw[5])
    vline(img, 14, 7, 8, steel[3])

    # Deep cosmos subtle indigo nebula diagonal + crisp stars
    nebula_and_stars = [
        (5, 9, navy[1]), (6, 8, navy[2]), (7, 8, navy[1]), (9, 6, navy[2]), (10, 6, navy[1]),
        # Brilliant 4-point cross star centered at (8, 7)
        (8, 7, wh[6]), (8, 6, glass[5]), (8, 8, glass[5]), (7, 7, blu[5]), (9, 7, blu[5]),
        # Companion pinpoint stars
        (6, 5, wh[5]),
        (5, 8, org[5]),
        (10, 9, glass[6]),
        (7, 10, blu[4]),
    ]
    for x, y, c in nebula_and_stars:
        if (x, y) in interior:
            px(img, x, y, c)

    return img


# ---------------------------------------------------------------------------
# 6. sf-power-conduit (32x16)
# 전력 도관 상자(윗면 굵은 케이블 둘 + 번개 경고 램프)
# ---------------------------------------------------------------------------
def build_sf_power_conduit(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    org, cha, teal, glass, red = R["orange"], R["cha"], R["teal"], R["glass"], R["red"]

    # Grounded contact shadow
    hline(img, 2, 30, 14, ink[0])
    hline(img, 5, 28, 15, ink[0])

    # --- Protruding Left & Right Ribbed Conduit Couplings (x=1..4 & x=27..30, y=3..12) ---
    for cx0, is_left in [(1, True), (27, False)]:
        hline(img, cx0, cx0 + 3, 3, steel[1])
        hline(img, cx0, cx0 + 3, 4, cw[4] if is_left else steel[4])
        for y in range(5, 11):
            hline(img, cx0, cx0 + 3, y, steel[3] if y < 9 else steel[2])
        vline(img, cx0 + 1, 4, 11, kuro[1])
        vline(img, cx0 if is_left else cx0 + 3, 3, 12, steel[0])
        px(img, cx0, 5, org[4])
        px(img, cx0, 8, teal[4])
        hline(img, cx0, cx0 + 3, 11, kuro[1])
        hline(img, cx0, cx0 + 3, 12, kuro[0])

    # --- Main Armored Junction Housing 3/4 Top Plane (x=5..26, y=1..7 -> 6px deep!) ---
    hline(img, 6, 25, 1, steel[2])
    for y in range(2, 7):
        px(img, 5, y, cw[4] if y < 5 else steel[4])
        hline(img, 6, 25, y, ink[0])
        px(img, 26, y, steel[2])

    # TWO Clearly Separated Thick High-Voltage Cables Running Across the Top Deck!
    # Cable 1 (upper, y=2..3): thick hazard-orange insulated power trunk
    hline(img, 4, 27, 2, org[5])
    hline(img, 4, 27, 3, org[3])
    # 1px dark recessed channel gap at y=4 so the two cables never merge!
    hline(img, 6, 25, 4, ink[0])
    # Cable 2 (lower, y=5..6): thick cyan-blue plasma power trunk
    hline(img, 4, 27, 5, glass[6])
    hline(img, 4, 27, 6, teal[3])
    # Heavy steel clamping bridges strapping both cables down at x=9..10 and x=21..22
    for bx in (9, 21):
        vline(img, bx, 2, 6, wh[5])
        vline(img, bx + 1, 2, 6, steel[3])
        px(img, bx, 4, steel[2])

    # Crisp 1px bright front bevel of top deck (y=7) + 1px overhang shadow (y=8)
    px(img, 5, 7, steel[3])
    hline(img, 6, 20, 7, cw[5])
    hline(img, 21, 25, 7, steel[4])
    px(img, 26, 7, steel[1])
    hline(img, 5, 26, 8, kuro[0])

    # --- Front Armored Panel with High-Voltage Lightning Badge & Glowing Warning Lamp (y=9..13) ---
    for y in range(9, 14):
        px(img, 5, y, steel[1])
        hline(img, 6, 25, y, steel[3] if y < 11 else steel[2])
        px(img, 26, y, steel[0])

    for vx in (7, 9):
        vline(img, vx, 10, 12, kuro[0])
    px(img, 7, 9, teal[5])
    px(img, 8, 9, teal[4])

    # Central Dark Hazard Plate + Crisp Lightning Bolt Emblem (x=12..18, y=9..13)
    fill(img, 12, 9, 18, 13, kuro[0])
    px(img, 16, 9, cha[7])
    px(img, 15, 10, wh[6])
    px(img, 14, 11, org[5])
    px(img, 15, 11, wh[6])
    px(img, 16, 11, org[5])
    px(img, 15, 12, cha[7])
    px(img, 14, 13, org[4])

    # Glowing Amber-Red Warning Beacon Lamp on Right-Front (x=20..24, y=9..12)
    fill(img, 20, 9, 24, 12, org[2])
    fill(img, 21, 9, 23, 11, org[5])
    px(img, 22, 10, wh[6])
    px(img, 21, 10, cha[7])
    px(img, 23, 11, red[4])
    hline(img, 21, 23, 8, org[4])

    hline(img, 5, 10, 14, kuro[1])
    hline(img, 21, 26, 14, kuro[1])
    px(img, 6, 14, steel[3])
    px(img, 22, 14, steel[2])

    return img


# ---------------------------------------------------------------------------
# 7. sf-radiator-panel (48x32)
# 방열 패널(눕힌 핀 판 윗면 + 받침 상자)
# ---------------------------------------------------------------------------
def build_sf_radiator_panel(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    tile, org, cha, aka, teal = R["tile"], R["orange"], R["cha"], R["aka"], R["teal"]

    # Grounded contact shadow tight to base pedestal (zero stray corner hooks!)
    hline(img, 6, 42, 30, ink[0])
    hline(img, 7, 42, 31, ink[0])
    px(img, 42, 29, ink[0])

    # --- Lower Support Machinery Base Box (x=6..41, y=20..29) ---
    hline(img, 6, 41, 20, steel[4])
    hline(img, 7, 20, 21, cw[4])
    hline(img, 27, 40, 21, steel[4])
    px(img, 6, 21, steel[1])
    px(img, 41, 21, steel[0])
    hline(img, 6, 41, 22, kuro[0])

    for y in range(23, 29):
        px(img, 6, y, steel[0])
        hline(img, 7, 40, y, steel[3] if y < 26 else steel[2])
        px(img, 41, y, steel[0])
    vline(img, 7, 23, 28, cw[3])

    # Twin insulated copper coolant riser pipes feeding from base into radiator deck
    for px0 in (12, 33):
        vline(img, px0, 20, 28, org[2])
        vline(img, px0 + 1, 20, 28, org[5])
        vline(img, px0 + 2, 20, 28, cha[2])
        hline(img, px0, px0 + 2, 24, steel[5])

    # Central hazard chevron service hatch + cyan thermal load gauge (x=18..29, y=23..28)
    fill(img, 18, 23, 29, 27, kuro[1])
    for hx in range(19, 29):
        px(img, hx, 24, org[4] if (hx % 3 != 0) else kuro[0])
        px(img, hx, 25, org[4] if ((hx + 1) % 3 != 0) else kuro[0])
    hline(img, 20, 25, 27, teal[5])
    hline(img, 26, 27, 27, teal[3])

    # Heavy bolted base feet (y=29..30)
    for fx0, fx1 in [(6, 12), (21, 26), (35, 41)]:
        hline(img, fx0, fx1, 29, kuro[2])
        hline(img, fx0, fx1, 30, kuro[1])
        px(img, fx0 + 1, 29, steel[4])

    # --- Laid-Down Horizontal Multi-Fin Radiator Deck Top Plane (x=1..46, y=2..19) ---
    fill(img, 4, 2, 5, 19, steel[3])
    vline(img, 4, 2, 19, steel[1])
    fill(img, 42, 2, 43, 19, steel[2])
    vline(img, 43, 2, 19, steel[0])

    for f_idx, fy in enumerate(range(2, 18, 3)):
        hline(img, 1, 3, fy, cw[5])
        hline(img, 1, 3, fy + 1, tile[3])
        px(img, 1, fy + 1, steel[1])
        hline(img, 44, 46, fy, tile[5])
        hline(img, 44, 46, fy + 1, tile[2])
        px(img, 46, fy + 1, steel[0])

        hline(img, 6, 21, fy, cw[5] if f_idx < 4 else wh[5])
        hline(img, 26, 41, fy, tile[6] if f_idx < 4 else cw[5])
        for x in range(6, 22):
            dist = 21 - x
            c = org[5] if dist <= 2 else (org[3] if dist <= 5 else (aka[3] if dist <= 8 else tile[4]))
            px(img, x, fy + 1, c)
        for x in range(26, 42):
            dist = x - 26
            c = org[5] if dist <= 2 else (org[3] if dist <= 5 else (aka[3] if dist <= 8 else tile[3]))
            px(img, x, fy + 1, c)

        hline(img, 6, 21, fy + 2, ink[0])
        hline(img, 26, 41, fy + 2, ink[0])
        for rx in (10, 15, 32, 37):
            px(img, rx, fy + 2, steel[2])

    hline(img, 4, 21, 18, wh[5])
    hline(img, 26, 43, 18, cw[4])
    hline(img, 4, 43, 19, steel[2])
    px(img, 4, 19, steel[0])
    px(img, 43, 19, steel[0])

    # --- Central Heavy Coolant Spine Manifold (x=22..25, y=1..20) ---
    hline(img, 22, 25, 1, steel[1])
    for y in range(2, 20):
        px(img, 22, y, steel[2])
        px(img, 23, y, org[5] if y % 4 != 0 else cw[5])
        px(img, 24, y, org[3] if y % 4 != 0 else steel[4])
        px(img, 25, y, cha[1])
    fill(img, 22, 2, 25, 3, cw[5])
    px(img, 25, 3, steel[3])
    fill(img, 22, 9, 25, 11, wh[5])
    px(img, 23, 10, org[5])
    px(img, 25, 11, cw[3])

    return img


# ---------------------------------------------------------------------------
# 8. sf-reactor (32x32)
# 소형 반응로(띠 두른 원통 + 윗면 빛나는 코어 + 냉각관)
# ---------------------------------------------------------------------------
def build_sf_reactor(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    teal, glass, org, cha = R["teal"], R["glass"], R["orange"], R["cha"]

    # Grounded elliptical + side manifold contact shadow
    hline(img, 2, 30, 29, ink[0])
    hline(img, 6, 27, 30, ink[0])
    hline(img, 10, 23, 31, ink[0])

    # --- Octagonal Floor Anchor Pedestal under Cylinder (x=5..26, y=25..29) ---
    for y in range(25, 29):
        hline(img, 5, 26, y, steel[2] if y < 27 else kuro[1])
        px(img, 5, y, steel[0])
        px(img, 26, y, steel[0])
    hline(img, 8, 23, 29, kuro[1])
    hline(img, 10, 14, 28, steel[4])

    # --- Main Cylindrical Vessel Body (x=6..25, y=6..27) ---
    for y in range(6, 27):
        for x in range(6, 26):
            if y == 26 and (x <= 7 or x >= 24):
                continue
            if y == 25 and (x == 6 or x == 25):
                px(img, x, y, kuro[0])
                continue
            if x == 6:
                c = steel[0]
            elif x in (7, 8):
                c = steel[3]
            elif x in (9, 10, 11, 12):
                c = cw[4]
            elif x in (13, 14, 15, 16):
                c = steel[4]
            elif x in (17, 18, 19, 20):
                c = steel[3]
            elif x in (21, 22, 23):
                c = steel[2]
            elif x == 24:
                c = steel[1]
            else:
                c = steel[0]
            px(img, x, y, c)

    # Vertical Glowing Plasma Sight-Windows on Cylinder Front (y=11..23)
    for wx in (11, 15, 16, 20):
        for wy in range(11, 24):
            if wx in (15, 16):
                px(img, wx, wy, glass[6] if wx == 15 else teal[4])
            else:
                px(img, wx, wy, teal[4] if wx == 11 else teal[3])
    for wy in range(11, 24):
        px(img, 14, wy, kuro[0])
        px(img, 17, wy, kuro[0])

    # --- TWO Curved 3/4 Elliptical Containment Bands Wrapping Cylinder ---
    for base_y in (12, 19):
        for x in range(6, 26):
            curve = 0 if x in (6, 25) else (1 if x in (7, 8, 23, 24) else 2)
            by = base_y + curve
            top_c = cw[5] if 8 <= x <= 16 else (steel[4] if x < 22 else steel[2])
            mid_c = steel[3] if 8 <= x <= 18 else steel[1]
            if x in (6, 25):
                top_c = steel[1]
                mid_c = steel[0]
            px(img, x, by, top_c)
            px(img, x, by + 1, mid_c)
            px(img, x, by + 2, kuro[0])
        fill(img, 9, base_y + 2, 10, base_y + 3, org[4])
        px(img, 9, base_y + 2, org[5])
        fill(img, 21, base_y + 2, 22, base_y + 3, org[3])

    # --- Jewel-Smooth 3/4 Elliptical Top Cap + Glowing Fusion Core Aperture (y=1..9) ---
    cap_spans = {
        1: (11, 20),
        2: (9, 22),
        3: (7, 24),
        4: (6, 25),
        5: (6, 25),
        6: (6, 25),
        7: (7, 24),
        8: (9, 22),
        9: (11, 20),
    }
    for y, (x0, x1) in cap_spans.items():
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / 9.8
            ny = (y - 5.0) / 4.2
            r2 = nx * nx + ny * ny
            is_outer_edge = (x == x0 or x == x1 or y == 1 or (y == 2 and (x <= 10 or x >= 21)))
            if y == 9 or (y == 8 and (x <= 10 or x >= 21)) or (y == 7 and (x == 7 or x == 24)):
                # Bright front lip of 3/4 elliptical top cap
                c = cw[5] if x < 19 else steel[4]
                px(img, x, y, c)
            elif is_outer_edge:
                px(img, x, y, steel[2] if x < 18 else steel[1])
            elif r2 > 0.56:
                px(img, x, y, cw[4] if (nx + ny < 0.1) else steel[3])
            elif r2 > 0.34:
                px(img, x, y, teal[4])
            elif r2 > 0.14:
                px(img, x, y, glass[6])
            else:
                px(img, x, y, wh[6])

    # Crisp 1px dark eave directly beneath front lip of top ellipse
    for x in range(7, 25):
        ey = 10 if 11 <= x <= 20 else (9 if 9 <= x <= 22 else 8)
        px(img, x, ey, kuro[0])

    # 4 Radial Magnetic Clamping Teeth pinching the glowing core at N, S, W, E
    hline(img, 15, 16, 2, steel[4])
    hline(img, 15, 16, 8, wh[5])
    hline(img, 8, 9, 5, cw[5])
    hline(img, 22, 23, 5, steel[3])

    # --- Prominent Left & Right External Curved Coolant Pipes (x=1..5 & x=26..30, y=7..28) ---
    hline(img, 3, 6, 7, org[4])
    hline(img, 2, 6, 8, org[5])
    hline(img, 2, 5, 9, cha[2])
    for y in range(10, 26):
        px(img, 1, y, steel[1])
        if y % 3 == 0:
            px(img, 2, y, cw[5])
            px(img, 3, y, steel[4])
            px(img, 4, y, steel[1])
        else:
            px(img, 2, y, glass[6])
            px(img, 3, y, teal[4])
            px(img, 4, y, teal[1])
    hline(img, 4, 6, 17, steel[4])
    hline(img, 1, 5, 26, cw[4])
    fill(img, 1, 27, 5, 28, kuro[2])
    px(img, 1, 27, steel[0])

    hline(img, 25, 28, 7, org[3])
    hline(img, 25, 29, 8, org[4])
    hline(img, 26, 29, 9, cha[1])
    for y in range(10, 26):
        if y % 3 == 0:
            px(img, 27, y, steel[4])
            px(img, 28, y, steel[3])
            px(img, 29, y, steel[1])
        else:
            px(img, 27, y, teal[4])
            px(img, 28, y, teal[3])
            px(img, 29, y, teal[1])
        px(img, 30, y, steel[0])
    hline(img, 25, 27, 17, steel[3])
    hline(img, 26, 30, 26, steel[4])
    fill(img, 26, 27, 30, 28, kuro[1])
    px(img, 30, 27, steel[0])

    return img


# ---------------------------------------------------------------------------
# 9. sf-rover (48x32)
# 달 탐사 로버(위에서 내려다본 넓은 흰 지붕 윗면 + 태양 전지판 + 조종석 유리 + 양옆으로 튀어나온 바퀴 넷 윗면 + 짧은 앞면 + 그림자)
# 달 표면 탐사차. 왼쪽이 앞.
# ---------------------------------------------------------------------------
def build_sf_rover(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    glass, teal, blu, navy = R["glass"], R["teal"], R["blue"], R["navy"]
    org, asph, red = R["orange"], R["asphalt"], R["red"]

    # Grounded shadow beneath chassis and all 4 protruding wheels
    hline(img, 5, 44, 28, ink[0])
    hline(img, 8, 43, 29, ink[0])
    hline(img, 10, 19, 30, ink[0])
    hline(img, 29, 38, 30, ink[0])

    # --- TWO Far-Side (Upper) Rounded Protruding Lunar Wheels (x=10..19 & x=29..38, y=2..6) ---
    # Chamfered cylindrical tire shoulders + wide grooved tire top treads
    for wx0 in (10, 29):
        hline(img, wx0 + 2, wx0 + 7, 2, asph[2])
        hline(img, wx0 + 1, wx0 + 8, 3, asph[3])
        for y in range(4, 7):
            px(img, wx0, y, asph[0])
            for tx in range(wx0 + 1, wx0 + 9):
                tread = asph[4] if (tx % 2 == 0) else asph[2]
                px(img, tx, y, tread if y == 4 else asph[1])
            px(img, wx0 + 9, y, asph[0])

    # --- Pressurized Rover Body & Broad White 3/4 Roof Top Plane (x=4..42, y=6..23) ---
    fill(img, 42, 8, 45, 21, steel[3])
    hline(img, 42, 44, 8, cw[5])
    vline(img, 45, 9, 21, steel[0])
    fill(img, 43, 10, 44, 14, org[4])
    px(img, 43, 10, org[5])
    px(img, 45, 16, red[4])

    # Broad White Roof Top Plane (x=11..41, y=6..15 -> 10px deep 3/4 top plane!)
    hline(img, 12, 41, 6, cw[2])
    for y in range(7, 16):
        hline(img, 12, 41, y, wh[5] if y < 12 else cw[4])
        px(img, 41, y, cw[3])
    vline(img, 21, 7, 15, cw[3])
    hline(img, 14, 19, 7, org[4])

    # Photovoltaic Solar Panel Array Mounted Flat on Rear Roof (x=23..39, y=8..14)
    fill(img, 23, 8, 39, 14, steel[2])
    fill(img, 24, 9, 38, 13, navy[2])
    for sx in range(24, 39):
        for sy in range(9, 14):
            if (sx + sy) % 4 == 0:
                px(img, sx, sy, blu[3])
    hline(img, 24, 38, 11, blu[5])
    for gx in (28, 33):
        vline(img, gx, 9, 13, glass[5])
    px(img, 24, 9, wh[6])

    # Roof Comms / Camera Mast Turret above Front Cabin (x=15..18, y=3..8)
    vline(img, 16, 4, 8, cw[5])
    vline(img, 17, 4, 8, steel[3])
    fill(img, 15, 3, 18, 4, wh[6])
    px(img, 15, 4, teal[5])
    px(img, 18, 4, cw[3])

    # --- Faceted Front-Left Cockpit Glass Canopy & Nose Bumper (x=3..13, y=7..22) ---
    hline(img, 9, 12, 7, steel[2])
    for y in range(8, 17):
        lx = max(5, 10 - (y - 7))
        hline(img, lx, 12, y, glass[2] if y < 13 else glass[1])
        px(img, lx, y, glass[4])
    vline(img, 12, 8, 16, cw[4])
    px(img, 9, 9, wh[6])
    px(img, 8, 10, wh[6])
    px(img, 7, 11, glass[6])
    px(img, 9, 13, teal[5])
    px(img, 10, 13, teal[4])
    px(img, 10, 11, org[4])

    hline(img, 12, 41, 16, wh[6])

    # --- Short Front / Near-Side Pressurized Lower Hull (x=3..42, y=17..23) ---
    fill(img, 3, 15, 6, 21, steel[3])
    vline(img, 2, 17, 21, kuro[1])
    px(img, 3, 16, wh[6])
    px(img, 4, 16, org[5])
    px(img, 3, 19, org[4])

    for y in range(17, 23):
        if y == 17:
            hline(img, 6, 41, y, cw[3])
        elif y == 18:
            hline(img, 6, 41, y, org[4])
            hline(img, 7, 19, y, org[5])
        elif y in (19, 20, 21):
            hline(img, 6, 41, y, cw[4] if y == 19 else steel[4])
        else:
            hline(img, 5, 41, y, kuro[1])

    # Side airlock hatch between wheels (x=21..26, y=17..22)
    fill(img, 21, 17, 26, 22, steel[3])
    vline(img, 21, 17, 22, steel[1])
    vline(img, 26, 17, 22, steel[1])
    fill(img, 23, 18, 24, 19, glass[4])
    px(img, 22, 20, teal[5])

    # --- TWO Near-Side (Foreground) Wide Cylindrical Lunar Wheels (x=9..19 & x=28..38, y=20..29) ---
    # Chamfered cylindrical tire silhouette + 4px grooved 3/4 tire top plane (y=20..23) + round hub!
    for wx0 in (9, 28):
        # Fender arch shadow on hull
        hline(img, wx0 + 1, wx0 + 9, 19, steel[2])
        # 4px deep 3/4 Cylindrical Tire Top Tread Plane (y=20..23, rounded corners)
        hline(img, wx0 + 2, wx0 + 8, 20, asph[4])
        for y in range(21, 24):
            px(img, wx0 + 1 if y == 21 else wx0, y, asph[1])
            for tx in range(wx0 + 1, wx0 + 10):
                c = asph[5] if (tx % 2 == 0 and y == 21) else (asph[3] if tx % 2 == 0 else asph[1])
                px(img, tx, y, c)
            px(img, wx0 + 9 if y == 21 else wx0 + 10, y, kuro[0])
        # Rounded Front Tire Sidewall & Planetary Hubcap (y=24..29)
        for y in range(24, 29):
            c_l = wx0 + 1 if y == 28 else wx0
            c_r = wx0 + 9 if y == 28 else wx0 + 10
            hline(img, c_l, c_r, y, asph[1] if y < 28 else kuro[0])
            px(img, c_l, y, kuro[0])
            px(img, c_r, y, kuro[0])
        hline(img, wx0 + 2, wx0 + 8, 29, kuro[0])
        # Circular metallic wheel hub + bright orange planetary axle nut
        hline(img, wx0 + 4, wx0 + 6, 24, wh[5])
        fill(img, wx0 + 3, 25, wx0 + 7, 27, cw[4])
        px(img, wx0 + 7, 27, steel[3])
        hline(img, wx0 + 4, wx0 + 6, 28, steel[3])
        fill(img, wx0 + 4, 25, wx0 + 6, 27, cw[5])
        px(img, wx0 + 5, 26, org[5])

    return img


# ---------------------------------------------------------------------------
# 10. sf-server-rack (16x32)
# 서버 랙(밝은 회색 윗판 윗면·환기 격자 + 어두운 앞면 램프 칸 여섯 + 손잡이)
# ---------------------------------------------------------------------------
def build_sf_server_rack(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    ink, kuro, steel, cw, wh = R["ink"], R["kuro"], R["steel"], R["coolwhite"], R["white"]
    teal, grn, org, red, glass = R["teal"], R["green"], R["orange"], R["red"], R["glass"]

    # Grounded contact shadow tight to bottom feet
    hline(img, 2, 14, 30, ink[0])
    hline(img, 3, 15, 31, ink[0])
    px(img, 15, 30, ink[0])

    # --- Bright Gray 3/4 Top Plate + Crisp Recessed Ventilation Grille (x=1..14, y=1..7 -> 6px deep!) ---
    hline(img, 2, 13, 1, steel[2])
    for y in range(2, 7):
        px(img, 1, y, steel[2] if y == 2 else steel[1])
        hline(img, 2, 8, y, wh[5] if y == 2 else cw[5])
        hline(img, 9, 13, y, cw[4])
        px(img, 14, y, steel[1] if y == 2 else steel[0])

    # Crisp 2x4 Ventilation Grille Matrix on Top Plate (x=4..11, y=2..5)
    for gy in (3, 5):
        for gx in (4, 6, 8, 10):
            px(img, gx, gy, ink[0])
            px(img, gx + 1, gy, kuro[2])
    hline(img, 4, 11, 4, cw[3])
    px(img, 2, 5, teal[5])

    # Crisp 1px bright front bevel edge (y=7) + 1px overhang shadow (y=8)
    px(img, 1, 7, steel[3])
    hline(img, 2, 11, 7, wh[6])
    hline(img, 12, 13, 7, cw[4])
    px(img, 14, 7, steel[0])
    hline(img, 1, 14, 8, kuro[0])

    # --- Left & Right Brushed Alloy Vertical Rack Rails (x=1..2 & x=13..14, y=9..28) ---
    for y in range(9, 29):
        px(img, 1, y, steel[1])
        px(img, 2, y, cw[4] if y < 22 else steel[4])
        px(img, 13, y, steel[3] if y < 22 else steel[2])
        px(img, 14, y, steel[0])

    # --- Dark Recessed Server Bay Front with SIX Distinct Lamp Bays (x=3..12, y=9..27) ---
    fill(img, 3, 9, 12, 27, ink[0])

    bay_configs = [
        (9,  [teal[5], grn[5], teal[4]], glass[5]),
        (12, [grn[5], teal[5], teal[4]], steel[3]),
        (15, [teal[5], org[5], teal[4]], steel[3]),
        (18, [grn[5], grn[4], teal[5]],  glass[4]),
        (21, [red[4], org[5], teal[4]],  steel[3]),
        (24, [teal[5], teal[4], grn[5]], steel[3]),
    ]
    for by, leds, bar_c in bay_configs:
        hline(img, 3, 12, by, kuro[2])
        hline(img, 3, 12, by + 1, kuro[1])
        px(img, 4, by, leds[0])
        px(img, 5, by, leds[1])
        px(img, 6, by, leds[2])
        px(img, 8, by, bar_c)
        px(img, 9, by, kuro[0])
        px(img, 10, by, steel[3])
        px(img, 4, by + 1, steel[1])
        px(img, 7, by + 1, ink[0])

    # --- Crisp Vertical Metallic Door Handle / Swing Latch on Right (x=11..12, y=15..20) ---
    vline(img, 11, 15, 20, kuro[0])
    vline(img, 12, 15, 20, wh[5])
    px(img, 11, 15, cw[4])
    px(img, 11, 20, steel[4])
    px(img, 12, 20, cw[3])

    # Lower Plinth & Sturdy Leveling Feet (y=28..30)
    hline(img, 2, 13, 28, steel[3])
    px(img, 1, 28, steel[0])
    px(img, 14, 28, steel[0])
    fill(img, 1, 29, 4, 30, kuro[2])
    px(img, 2, 29, steel[4])
    px(img, 1, 30, kuro[0])
    fill(img, 11, 29, 14, 30, kuro[1])
    px(img, 12, 29, steel[3])
    px(img, 14, 30, kuro[0])

    return img


BUILDERS = [
    ("sf-pipe-cluster", build_sf_pipe_cluster, (16, 32)),
    ("sf-planter-box", build_sf_planter_box, (32, 16)),
    ("sf-pod-car", build_sf_pod_car, (48, 32)),
    ("sf-porthole-planet", build_sf_porthole_planet, (16, 16)),
    ("sf-porthole-star", build_sf_porthole_star, (16, 16)),
    ("sf-power-conduit", build_sf_power_conduit, (32, 16)),
    ("sf-radiator-panel", build_sf_radiator_panel, (48, 32)),
    ("sf-reactor", build_sf_reactor, (32, 32)),
    ("sf-rover", build_sf_rover, (48, 32)),
    ("sf-server-rack", build_sf_server_rack, (16, 32)),
]


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = load_ramps()
    for item_id, fn, expected_size in BUILDERS:
        img = fn(ramps)
        if img.size != expected_size:
            raise ValueError(f"{item_id}: size {img.size} != expected {expected_size}")
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"wrote {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
